"""A long or spaced name must identify the same participant in both modules."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest
from learning_score import ranking, save_score


class ParticipantIdentityTests(unittest.TestCase):
    def test_long_name_keeps_quiz_and_game_in_one_ranking_entry(self):
        with tempfile.TemporaryDirectory() as folder:
            database = str(Path(folder) / 'identity.db')
            environment = {'RANKING_DB_PATH': database, 'SUPABASE_URL': '', 'SUPABASE_KEY': ''}
            with patch.dict(os.environ, environment), patch('prenatal_tutor.show_tutor', return_value=True):
                app = AppTest.from_file(str(Path('app.py').resolve())).run()
                self.assertEqual(app.text_input[0].max_chars, 60)
                supplied = '  Ana   ' + 'García ' * 12
                expected = ' '.join(supplied[:60].split())[:60]
                # The field truncates input, then the server normalizes spaces.
                app.text_input[0].set_value(supplied)
                next(b for b in app.button if b.label == 'COMENZAR EXPERIENCIA').click().run()
                self.assertEqual(app.session_state['user'], expected)
                self.assertFalse(app.exception)

                # Rebind past removed login widgets, as in the journey test.
                app = AppTest.from_file(str(Path('app.py').resolve()))
                state = dict(user=expected, fase='final', pts=90,
                    trimestre='Primer trimestre', examen=[{}] * 10,
                    answers=[dict(correct=i != 0, question='Pregunta', selected='B' if i == 0 else 'A',
                                  answer='A', feedback='Motivo', example='Ejemplo') for i in range(10)])
                for key, value in state.items():
                    app.session_state[key] = value
                app.run()
                self.assertFalse(app.exception)
                save_score(database, app.session_state['user'], 'game', 100)
                rows = ranking(database)
                self.assertEqual(len(rows), 1)
                self.assertTrue(rows[0]['complete'])
                self.assertEqual(rows[0]['test'], 90)
                self.assertEqual(rows[0]['game'], 100)
                self.assertEqual(rows[0]['puntos'], 95)
