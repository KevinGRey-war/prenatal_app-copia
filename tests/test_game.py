import json
import shutil
import subprocess
import unittest

from gestation_game import STAGES, game_stages


class GameTests(unittest.TestCase):
    def test_review_preserves_errors_after_component_completion(self):
        from unittest.mock import patch
        from streamlit.testing.v1 import AppTest
        from pathlib import Path
        import tempfile
        import os
        selected = game_stages('Posparto')
        history = [dict(stage=s, index=i) for s, stage in enumerate(selected)
                   for i, food in enumerate(stage['foods']) if food['good'] or i == next(j for j, f in enumerate(stage['foods']) if not f['good'])]
        with tempfile.TemporaryDirectory() as folder:
            os.environ['RANKING_DB_PATH'] = str(Path(folder) / 'review.db')
            app = AppTest.from_file(str(Path('app.py').resolve())).run()
            for key, value in dict(fase='juego', user='Review test', test_completed=True, journey_test_score=80, trimestre='Posparto').items():
                app.session_state[key] = value
            with patch('gestation_game.components.declare_component', return_value=lambda **kwargs: {'history': history}):
                app.run()
            self.assertFalse(app.exception)
            self.assertEqual(app.session_state['fase'], 'repaso_juego')
            self.assertEqual(len(app.session_state['game_review']), 6)
            self.assertEqual(sum(not row['good'] for row in app.session_state['game_review']), 1)
            self.assertEqual({row['stage'] for row in app.session_state['game_review']}, {'Posparto'})
            self.assertEqual(app.session_state['journey_game_score'], 83.33)
            self.assertTrue(next(b for b in app.button if b.label == 'VER RANKING').disabled)

    def test_stage_content_and_recipients(self):
        self.assertEqual([s['name'] for s in STAGES], ["Primer trimestre", "Segundo trimestre", "Tercer trimestre", "Preparación para el parto", "Posparto"])
        for stage in STAGES:
            self.assertTrue(stage['emergency']['situation'])
            self.assertEqual(len(stage['foods']), 9)
            self.assertEqual(sum(f['good'] for f in stage['foods']), 5)
            self.assertTrue(all(f['kind'] == 'obstetric' for f in stage['foods']))
            self.assertTrue(all(f['explanation'] and f['detail'] for f in stage['foods']))
            self.assertTrue(all(f['why'] and f['practice'] for f in stage['foods']))
            self.assertEqual(len({f['explanation'] for f in stage['foods']}), 9)
            self.assertFalse(next(f for f in stage['foods'] if f['icon'] == 'fruit')['good'])
            self.assertFalse(next(f for f in stage['foods'] if f['icon'] == 'tea')['good'])
        html = __import__('pathlib').Path('gestation_game/index.html').read_text(encoding='utf-8')
        self.assertNotIn('emergencyChoices', html)
        self.assertIn('eventSituation', html)

    @unittest.skipUnless(shutil.which('node'), 'Node required for browser game logic tests')
    def test_game_state_transitions(self):
        result = subprocess.run(['node', 'tests/test_game.cjs'], input=json.dumps(STAGES), text=True,
                                encoding='utf-8', capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_applied_practice_has_distinct_feedback_and_preserves_saved_choices(self):
        actions = [a for stage in STAGES for a in stage['foods']]
        self.assertEqual(len({a['why'] for a in actions}), 45)
        self.assertEqual(len({a['practice'] for a in actions}), 45)
        self.assertEqual(len({a['recap'] for a in actions if not a['good']}), 20)
        # Stored histories identify cards by index. Keep their skill and polarity.
        for stage in STAGES:
            self.assertEqual([a['icon'] for a in stage['foods']],
                             ['care', 'support', 'message', 'calendar', 'record',
                              'clock', 'ignore', 'fruit', 'tea'])
            self.assertEqual([a['good'] for a in stage['foods']], [True]*5 + [False]*4)
            self.assertTrue(all(a['source_url'].startswith('https://') for a in stage['foods']))

    def test_each_quiz_selection_limits_game_and_preserves_illustration(self):
        from learning_score import validated_game_score
        for index, stage in enumerate(STAGES):
            with self.subTest(stage=stage['name']):
                selected = game_stages(stage['name'])
                self.assertEqual(len(selected), 1)
                self.assertEqual(selected[0]['name'], stage['name'])
                self.assertEqual(selected[0]['art_index'], index)
                self.assertNotIn('art_index', stage, 'The catalogue must remain unchanged')
                history = [dict(stage=0, index=i) for i, a in enumerate(selected[0]['foods']) if a['good']]
                self.assertEqual(validated_game_score({'history': history}, selected), 100)
                self.assertIsNone(validated_game_score({'history': history[:-1]}, selected))
                self.assertIsNone(validated_game_score({'history': history + [dict(stage=1, index=0)]}, selected))
        with self.assertRaises(ValueError):
            game_stages('Etapa inexistente')

    def test_changing_quiz_stage_resets_only_game_progress(self):
        from unittest.mock import patch
        from streamlit.testing.v1 import AppTest
        script = '''import streamlit as st
from gestation_game import show_game
st.session_state.setdefault('trimestre', 'Primer trimestre')
show_game(stage_name=st.session_state.trimestre)
'''
        with patch('gestation_game.components.declare_component') as component:
            component.return_value.return_value = None
            app = AppTest.from_string(script).run()
            previous_session = app.session_state['nutrition_session']
            app.run()
            self.assertEqual(app.session_state['nutrition_session'], previous_session)
            for stage in STAGES[1:]:
                app.session_state['trimestre'] = stage['name']
                app.session_state['game_review'] = ['previous stage']
                app.session_state['game_completed'] = True
                app.session_state['journey_game_score'] = 100
                app.session_state['journey_test_score'] = 90
                app.run()
                self.assertFalse(app.exception)
                args = component.return_value.call_args.kwargs
                self.assertEqual([s['name'] for s in args['stages']], [stage['name']])
                self.assertNotEqual(args['session'], previous_session)
                self.assertFalse(app.session_state['game_completed'])
                self.assertEqual(app.session_state['journey_test_score'], 90)
                with self.assertRaises(KeyError):
                    app.session_state['game_review']
                with self.assertRaises(KeyError):
                    app.session_state['journey_game_score']
                previous_session = args['session']
