import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest
from gestation_game import game_stages
from learning_attempts import save_test_attempt, save_game_attempt, read_attempts
from learning_score import save_score


class LearningAttemptTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.db = str(Path(self.folder.name) / 'attempts.db')
        self.stage = 'Posparto'
        self.answers = [dict(correct=i != 0, question=f'Pregunta {i}', selected='B' if i == 0 else 'A',
                             answer='A', feedback='Fundamento del test', example='Ejemplo') for i in range(10)]
        choices = game_stages(self.stage)[0]['foods']
        self.actions = [dict(stage=self.stage, **a) for a in choices[:6]]

    def test_attempt_is_persistent_idempotent_and_keeps_repeat_attempts(self):
        for _ in range(2):
            save_test_attempt(self.db, 'first', 'Ana', self.stage, self.answers)
            save_game_attempt(self.db, 'first', 'Ana', self.stage, self.actions)
        rows = read_attempts(self.db)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual((row['test_correct'], row['test_errors']), (9, 1))
        self.assertEqual((row['game_correct'], row['game_errors'], row['game_score']), (5, 1, 83.33))
        self.assertEqual(row['game_risk'], 'Riesgo educativo leve')
        self.assertEqual(row['combined'], 86.7)
        self.assertTrue(row['test_finished_at'] and row['game_finished_at'])
        self.assertEqual(row['answers'][0]['selected'], 'B')
        self.assertEqual(row['actions'][-1]['why'], self.actions[-1]['why'])
        save_test_attempt(self.db, 'second', 'Ana', self.stage, self.answers)
        self.assertEqual(len(read_attempts(self.db)), 2)
        self.assertEqual(read_attempts(self.db)[0]['game_risk'], 'Por evaluar')

    def test_no_orphan_game_wrong_person_wrong_stage_or_duplicate_actions(self):
        with self.assertRaises(ValueError):
            save_game_attempt(self.db, 'missing', 'Ana', self.stage, self.actions)
        save_test_attempt(self.db, 'first', 'Ana', self.stage, self.answers)
        with self.assertRaises(ValueError):
            save_game_attempt(self.db, 'first', 'Bea', self.stage, self.actions)
        with self.assertRaises(ValueError):
            save_test_attempt(self.db, 'first', 'Ana', 'Primer trimestre', self.answers)
        with self.assertRaises(ValueError):
            save_game_attempt(self.db, 'first', 'Ana', self.stage, self.actions + [self.actions[-1]])
        self.assertEqual(read_attempts(self.db)[0]['game_risk'], 'Por evaluar')

    def test_old_scores_do_not_invent_answers(self):
        save_score(self.db, 'Histórico', 'test', 90)
        save_score(self.db, 'Histórico', 'game', 100)
        self.assertEqual(read_attempts(self.db), [])

    def test_patient_ranking_has_risk_without_answer_counts_or_percentages(self):
        save_score(self.db, 'Ana', 'test', 90)
        save_score(self.db, 'Ana', 'game', 100)
        script = f'''from learning_score import show_learning_ranking
show_learning_ranking({self.db!r}, 'Ana', current_test=90, current_game=62.5)
'''
        app = AppTest.from_string(script).run()
        self.assertFalse(app.exception)
        self.assertIn('riesgo educativo alto', app.error[0].value)
        table = app.dataframe[0].value
        self.assertIn('Riesgo educativo del juego', table.columns)
        self.assertEqual(table.iloc[0]['Riesgo educativo del juego'], 'Sin riesgo educativo')
        self.assertFalse(any('acierto' in c.lower() or '%' in c for c in table.columns))
        public_text = ' '.join(x.value for group in [app.caption, app.markdown] for x in group)
        self.assertNotIn('62,5', public_text)
        self.assertNotIn('aciertos', public_text.lower())

    def test_patient_closing_shows_only_risk_and_keeps_voice_gate(self):
        script = '''import streamlit as st
from journey_completion import show_game_review
st.button('Ver ranking', disabled=not show_game_review())
'''
        app = AppTest.from_string(script)
        app.session_state['answers'] = self.answers
        app.session_state['game_review'] = self.actions
        with patch('journey_completion.show_tutor', return_value=False):
            app.run()
        self.assertTrue(app.button[0].disabled)
        with patch('journey_completion.show_tutor', return_value=True):
            app.run()
        self.assertFalse(app.button[0].disabled)
        self.assertIn('riesgo educativo leve', app.warning[0].value)
        self.assertNotIn('aciertos', ' '.join(m.value for m in app.markdown))

    def test_admin_requires_login_and_exposes_attempt_details_after_auth(self):
        save_test_attempt(self.db, 'first', 'Ana', self.stage, self.answers)
        save_game_attempt(self.db, 'first', 'Ana', self.stage, self.actions)
        save_score(self.db, 'Ana', 'test', 90)
        save_score(self.db, 'Ana', 'game', 83.33)
        with patch.dict(os.environ, {'RANKING_DB_PATH': self.db, 'ADMIN_EMBEDDED': '0'}):
            app = AppTest.from_file(str(Path('admin_reportes.py').resolve())).run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.dataframe), 0)
            app.session_state['admin_autenticado'] = True  # Isolated test session only.
            app.run()
            self.assertFalse(app.exception)
            summary = next(d.value for d in app.dataframe if 'Juego: aciertos' in d.value.columns)
            self.assertEqual(summary.iloc[0]['Juego: aciertos'], 5)
            self.assertEqual(summary.iloc[0]['Juego: errores'], 1)
            self.assertEqual(summary.iloc[0]['Riesgo juego'], 'Riesgo educativo leve')
            details = next(d.value for d in app.dataframe if 'Resultado' in d.value.columns)
            self.assertEqual(set(details['Actividad']), {'Test', 'Juego'})
            self.assertTrue(all(details['Resultado'] == 'Por reforzar'))
            self.assertEqual(next(d.value for d in app.dataframe if 'Total /100' in d.value.columns and 'Estado' not in d.value.columns).iloc[0]['Riesgo test'], 'Sin riesgo educativo')
            app.radio[0].set_value('Aciertos').run()
            self.assertEqual(len(next(d.value for d in app.dataframe if 'Resultado' in d.value.columns)), 14)
            next(b for b in app.button if b.label == 'CERRAR SESIÓN').click().run()
            self.assertEqual(len(app.dataframe), 0)
