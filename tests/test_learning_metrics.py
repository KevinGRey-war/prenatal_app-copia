import json
import shutil
import subprocess
import unittest

from gestation_game import STAGES, game_stages
from learning_metrics import game_accuracy, game_risk, format_percentage
from learning_score import validated_game_score


class LearningMetricTests(unittest.TestCase):
    def test_percentage_boundaries_and_no_result_before_playing(self):
        self.assertIsNone(game_accuracy(0, 0))
        self.assertEqual(game_risk(None), 'Por evaluar')
        for percentage, label in [(0, 'alto'), (60, 'alto'), (69.99, 'alto'),
                                  (70, 'leve'), (89.99, 'leve'), (90, 'Sin'), (100, 'Sin')]:
            self.assertIn(label, game_risk(percentage))
        for good, total in [(-1, 2), (2, 1), (True, 1)]:
            with self.assertRaises(ValueError):
                game_accuracy(good, total)
        for value in [-1, 101, float('nan')]:
            with self.assertRaises(ValueError):
                game_risk(value)

    def test_every_possible_completed_stage_uses_the_confirmed_metric(self):
        for stage in STAGES:
            selected = game_stages(stage['name'])
            correct = [dict(stage=0, index=i) for i, a in enumerate(stage['foods']) if a['good']]
            wrong = [dict(stage=0, index=i) for i, a in enumerate(stage['foods']) if not a['good']]
            for errors, expected, label in [(0, 100, 'Sin'), (1, 83.33, 'leve'),
                                            (2, 71.43, 'leve'), (3, 62.5, 'alto'), (4, 55.56, 'alto')]:
                score = validated_game_score({'history': wrong[:errors] + correct, 'score': 100}, selected)
                self.assertEqual(score, expected)
                self.assertIn(label, game_risk(score))
        self.assertEqual(format_percentage(83.33), '83,33 %')

    @unittest.skipUnless(shutil.which('node'), 'Node required for browser metric parity')
    def test_browser_and_server_agree_on_all_counts_and_boundaries(self):
        counts = [(good, total) for total in range(46) for good in range(total + 1)]
        boundaries = [None, 0, 69.99, 70, 89.99, 90, 100]
        script = '''const E=require('./gestation_game/engine.js');
const {counts,boundaries}=JSON.parse(require('fs').readFileSync(0,'utf8'));
console.log(JSON.stringify({counts:counts.map(([g,t])=>{const p=E.accuracy(g,t);return [p,E.risk(p)];}),
boundaries:boundaries.map(p=>E.risk(p))}));'''
        result = json.loads(subprocess.check_output(['node', '-e', script],
            input=json.dumps(dict(counts=counts, boundaries=boundaries)).encode()))
        self.assertEqual(result['counts'], [[game_accuracy(g, t), game_risk(game_accuracy(g, t))] for g, t in counts])
        self.assertEqual(result['boundaries'], [game_risk(p) for p in boundaries])
