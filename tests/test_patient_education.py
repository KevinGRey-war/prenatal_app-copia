import unittest
from patient_education import answer_feedback, learning_guide, teaching_reason
from obstetric_questions import EVENTS
from gestation_game import STAGES
from final_review import review_cards


class PatientEducationTests(unittest.TestCase):
    def test_patient_learns_every_game_situation_before_practice(self):
        guide = learning_guide()
        self.assertEqual(len(guide), 5)
        for stage in STAGES:
            point = next(p for p in guide if p['title'] == stage['learning_topic'])
            care = next(a for a in stage['foods'] if a['icon'] == 'care')
            self.assertEqual(point['answer'], stage['learning_answer'])
            self.assertNotEqual(point['situation'], stage['emergency']['situation'])
            self.assertNotIn(point['reason'], care['explanation'])

    def test_both_quiz_outcomes_teach_with_the_same_reason_and_example(self):
        for questions in EVENTS.values():
            for q in questions:
                for selected in q['opts']:
                    spoken = answer_feedback(q, selected)
                    self.assertIn(teaching_reason(q), spoken)
                    self.assertIn(q['example'], spoken)
                    if selected != q['corr']:
                        self.assertIn(selected, spoken)
                        self.assertIn(q['corr'], spoken)
                        self.assertIn('repasarla juntas', spoken)
                    self.assertNotIn(q['q'], spoken, 'No automatic question reading')

    def test_game_recap_keeps_reason_recommended_action_and_practice_together(self):
        answers = [dict(correct=True) for _ in range(10)]
        for stage in STAGES:
            for action in (a for a in stage['foods'] if not a['good']):
                row = dict(stage=stage['name'], **action)
                cards = review_cards(answers, [row])
                details = cards[1]['details']
                self.assertEqual(details['question'], stage['emergency']['situation'])
                self.assertEqual(details['answer'], action['recommended_action'])
                self.assertEqual(details['reason'], action['recap'])
                self.assertNotEqual(details['reason'], action['why'])
                self.assertEqual(details['example'], action['practice'])
                self.assertIn(action['recap'], cards[1]['text'])
                self.assertIn(action['recommended_action'], cards[1]['text'])
                self.assertEqual(cards[1]['source_url'], action['source_url'])
