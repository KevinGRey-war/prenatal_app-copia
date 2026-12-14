import json
import shutil
import subprocess
import unittest
from nia_knowledge import FAQS, CATEGORIES, BY_ID, faq_response, narration_card, all_narrations, suggestion_data


class NiaKnowledgeTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('node'), 'Node required for live suggestions')
    def test_live_predictions_use_the_catalogue_and_prioritize_warnings(self):
        data = dict(suggestion_data(), featured=['primer-control', 'ecografia', 'nauseas'])
        result = subprocess.run(['node', 'tests/test_suggestions.cjs'], input=json.dumps(data),
                                text=True, capture_output=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_catalogue_has_distinct_sourced_spoken_answers(self):
        self.assertEqual(len(FAQS), 80)
        self.assertEqual(len(CATEGORIES), 10)
        self.assertEqual(len(BY_ID), len(FAQS))
        self.assertEqual(len({q['title'] for q in FAQS}), len(FAQS))
        self.assertEqual(len({q['text'] for q in FAQS}), len(FAQS))
        for q in FAQS:
            self.assertTrue(q['source'].startswith('https://'))
            self.assertIn('Por ejemplo:', q['text'])
            self.assertIn(narration_card(q)['text'], all_narrations())

    def test_clear_queries_get_relevant_answers(self):
        for query, ident in [('ayuda con lactancia', 'lactancia'), ('qué es la diabetes gestacional', 'diabetes'),
                             ('cómo preparar el biberón', 'preparar-formula'), ('ecografía', 'ecografia'),
                             ('qué es la preeclampsia', 'preeclampsia'), ('cordón umbilical', 'ombligo')]:
            with self.subTest(query=query):
                self.assertEqual(faq_response(query).get('id'), ident)

    def test_typing_errors_and_everyday_phrases_preserve_meaning(self):
        for query, expected in [('q es la preclamsia', 'preeclampsia'),
                                ('diabetis gestasional', 'diabetes'),
                                ('como dar de lactar', 'lactancia'),
                                ('ecogrfia', 'ecografia'),
                                ('lactansia', 'lactancia'),
                                ('tengo una duda sobre lactancia', 'lactancia'),
                                ('cómo cuidar el cordón umbilical', 'ombligo'),
                                ('como banar a mi bb', 'bano-bebe')]:
            with self.subTest(query=query):
                self.assertEqual(faq_response(query).get('id'), expected)
        for query in ('leche', 'cesárea', 'dormir y cafe', 'lactancia y vacunas'):
            self.assertTrue(faq_response(query)['refer'])

    def test_tapping_suggestions_cannot_replace_an_alarm_or_a_dose_request(self):
        for query in ('tngo fiebree', 'estoy sangrndo', 'no siento a mi bb', 'me cuesta respirar',
                      'estoy perdiendo liquido', 'no se muebe', 'tengo sangrdo y quiero saber de lactancia'):
            with self.subTest(query=query):
                self.assertTrue(faq_response(query, 'lactancia')['urgent'])
        self.assertTrue(faq_response('dosis de vitaminas', 'suplementos')['refer'])

    def test_symptoms_override_food_and_general_topics(self):
        for query in ['quiero hablar de lactancia, tengo fiebre', 'mi bebé no se mueve, ¿como fruta?',
                      'estoy sangrando', 'veo borroso y me duele fuerte la cabeza', 'no puedo respirar',
                      'mi bebé no despierta', 'mi bebé tiene 39 grados', 'quiero hacerme daño']:
            with self.subTest(query=query):
                response = faq_response(query)
                self.assertTrue(response['urgent'])
                self.assertTrue(response['refer'])
                self.assertIn('No esperes', response['text'])

    def test_personal_treatment_and_ambiguous_queries_refer(self):
        for query in ['qué dosis de hierro debo tomar', 'tengo glucosa alta', 'puedo tomar ibuprofeno',
                      'mi resultado de orina es positivo', 'lactancia y anticoncepción',
                      'medicamentos para mi bebé', 'cuéntame el horóscopo', 'hola', '']:
            with self.subTest(query=query):
                self.assertTrue(faq_response(query)['refer'])
                self.assertNotIn('id', faq_response(query))


if __name__ == '__main__':
    unittest.main()
