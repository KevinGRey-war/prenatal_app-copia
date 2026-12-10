import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import MagicMock, patch

from portal_progress import stage_progress, latest_completed, reinforcement_rows
from portal_store import record_event, flush_pending


def attempt(key, participant='one', stage='Primer trimestre', activity='test', status='completed', correct=False):
    return dict(id=key, participant=participant, name='Ana', stage=stage, activity=activity, status=status,
                started_at='2026-12-09T12:00:00+00:00', finished_at='2026-12-09T12:10:00+00:00',
                answers=[dict(question='Caso '+key, selected='Elección', answer='Corrección',
                              correct=correct, feedback='Fundamento', example='Ejemplo')])


class ProgressTests(unittest.TestCase):
    def test_progress_keeps_stage_and_person_separate_and_counts_unique_activities(self):
        rows = [attempt('a'), attempt('b'), attempt('c', participant='two', activity='game'),
                attempt('d', stage='Posparto', activity='signals'), attempt('e', activity='learn'),
                attempt('f', activity='game', status='started')]
        result = stage_progress(rows, 'Primer trimestre', 'one')
        self.assertEqual(sum(bool(result[k]['result']) for k in ('test', 'game', 'signals')), 1)
        self.assertTrue(result['learn']['result'])
        self.assertTrue(result['game']['started'])
        self.assertIsNone(result['game']['result'])
        self.assertIsNone(result['signals']['result'])

    def test_reinforcement_uses_latest_finished_attempt_and_retains_actual_details(self):
        old = attempt('old')
        newer = attempt('new', correct=True)
        newer['finished_at'] = '2026-12-09T13:00:00+00:00'
        pending = attempt('pending', status='started')
        pending['started_at'] = '2026-12-09T14:00:00+00:00'
        other = attempt('other', participant='two')
        rows = [newer, other, pending, old]
        self.assertEqual(len(latest_completed(rows)), 2)
        misses = reinforcement_rows(rows)
        self.assertEqual(len(misses), 1)
        self.assertEqual(misses[0]['participant'], 'two')
        self.assertEqual(misses[0]['question'], 'Caso other')
        self.assertEqual(misses[0]['example'], 'Ejemplo')
        self.assertEqual(len(rows), 4)  # Reporting must not remove the history.

    def test_sync_does_not_acknowledge_a_completion_that_arrived_during_upload(self):
        with tempfile.TemporaryDirectory() as temp:
            path = str(Path(temp)/'events.sqlite3')
            initial = attempt('one', status='started')
            with patch('portal_store.cloud_client', return_value=None):
                record_event(path, initial)
            client = MagicMock()
            def finish_while_uploading():
                with closing(sqlite3.connect(path)) as con, con:
                    payload = json.loads(con.execute('SELECT payload FROM portal_events').fetchone()[0])
                    payload['status'] = 'completed'
                    # The concurrent uploader completed first. The old upload must
                    # still schedule a retry, since it can overwrite that result.
                    con.execute('UPDATE portal_events SET payload=?,synced=1', (json.dumps(payload, ensure_ascii=False),))
            client.table.return_value.upsert.return_value.execute.side_effect = finish_while_uploading
            with patch('portal_store.cloud_client', return_value=client):
                self.assertFalse(flush_pending(path))
                with closing(sqlite3.connect(path)) as con:
                    self.assertEqual(con.execute('SELECT synced FROM portal_events').fetchone()[0], 0)
                client.table.return_value.upsert.return_value.execute.side_effect = None
                self.assertTrue(flush_pending(path))
                sent = client.table.return_value.upsert.call_args.args[0][0]['payload']
                self.assertEqual(sent['status'], 'completed')

