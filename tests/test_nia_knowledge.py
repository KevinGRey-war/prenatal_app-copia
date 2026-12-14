import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import unittest
from nia_knowledge import FAQS, CATEGORIES, BY_ID, faq_response, narration_card, all_narrations, suggestion_data


PARAPHRASE_CASES = {
    'primeras-patadas': [
        '¿Cuándo se sienten las pataditas?', '¿Desde qué semana se mueve mi bebé?',
        'Nia a los cuantos meses empiezo a sentir a mi guagua en la barriga',
        '¿Cuándo voy a notar los primeros movimientos de mi bb?',
    ],
    'contar-patadas': ['¿Cuántas veces debe patear mi bebé?', 'contar las pataditas'],
    'acidez': ['¿Qué hago para calmar las agruras?', '¿Cómo puedo aliviar el reflujo?',
               'Nia, ¿cómo quitar el ardor en el estómago?'],
    'acido-folico': ['¿Por qué se debe tomar ácido fólico?', 'para q sirve el acido folco', 'vitamina B9'],
    'primer-control': ['¿Cuándo tengo que ir a mi primer control prenatal?', 'cuándo empezar mis chequeos'],
    'lactancia': ['Nia, por fa, ¿me podrías explicar cómo darle de lactar a mi guagua?', 'dar el seno'],
    'alimentacion-decision': ['no quiero dar el pecho', 'cómo alimentar a mi bebé si no quiero dar el pecho'],
    'produccion': ['¿Cómo puedo incrementar mi producción de leche?', 'que hago para que salga mas leche materna'],
    'suficiente-leche': ['¿Cómo sé si a mi bebé le alcanza la leche?', 'mi bebé está tomando suficiente leche'],
    'guardar-leche': ['¿Cómo se guarda la leche del pecho?', 'conservar leche extraída'],
    'duracion-leche': ['¿Cuánto tiempo se puede guardar la leche materna?', 'cuanto dura la leche materna en la refri'],
    'curva': ['¿Para qué hacen la curva de glucosa?', 'en qué consiste la curva de azúcar'],
    'curva-cuando': ['¿Cuándo se hace la prueba de glucosa?', 'a las cuantas semanas hacen la curva de azucar'],
    'solidos': ['cuantos meses debe tener mi bb para empezar a comer', 'cuándo iniciar la alimentación complementaria'],
    'bano-diario': ['¿Cada cuánto bañar a mi bebé?', 'baño diario del bebé'],
    'cambiador': ['¿Dónde puedo cambiar el pañal?'],
    'panal': ['¿Cuándo tengo que cambiar el pañal?'],
    'comida': ['¿Qué puedo comer en el embarazo?', '¿Qué alimentos son buenos para el embarazo?'],
    'ceviche': ['puedo comer cebiche', '¿Puedo comer sushi si estoy embarazada?'],
}

WARNINGS = [
    'mi guagua dejó de moverse', 'mi bb ya no da pataditas', 'no he sentido a mi bebé desde ayer',
    'se me rompió la fuente', 'me está saliendo sangre', 'mi bebé se mueve menos de lo normal',
    'quiero saber sobre lactancia y mi guagua ya no patea', 'mi bb no se ha movido',
]


class NiaKnowledgeTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('node'), 'Node required for browser dictation tests')
    def test_voice_queries_use_the_same_search_and_safety_rules(self):
        data = dict(suggestion_data(), featured=['primer-control', 'ecografia', 'nauseas'])
        result = subprocess.run(['node', 'tests/test_dictation.cjs'], input=json.dumps(data),
                                text=True, capture_output=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipUnless(shutil.which('node'), 'Node required for live suggestions')
    def test_live_predictions_use_the_catalogue_and_prioritize_warnings(self):
        data = dict(suggestion_data(), featured=['primer-control', 'ecografia', 'nauseas'],
                    examples=PARAPHRASE_CASES, warnings=WARNINGS)
        result = subprocess.run(['node', 'tests/test_suggestions.cjs'], input=json.dumps(data),
                                text=True, capture_output=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_catalogue_has_distinct_sourced_spoken_answers(self):
        self.assertGreaterEqual(len(FAQS), 170)
        self.assertGreaterEqual(len(CATEGORIES), 21)
        self.assertEqual(len(BY_ID), len(FAQS))
        self.assertEqual(len({q['title'] for q in FAQS}), len(FAQS))
        self.assertEqual(len({q['text'] for q in FAQS}), len(FAQS))
        for q in FAQS:
            self.assertTrue(q['source'].startswith('https://'))
            self.assertIn('Por ejemplo:', q['text'])
            self.assertIn(narration_card(q)['text'], all_narrations())

    def test_every_explanation_has_its_own_audio(self):
        assets = Path(__file__).resolve().parents[1] / 'voice_assets'
        manifest = json.loads((assets/'manifest.json').read_text(encoding='utf-8'))
        for text in all_narrations():
            key = hashlib.sha256(text.encode()).hexdigest()
            self.assertGreater(manifest[key]['seconds'], 1)
            self.assertEqual(manifest[key]['bytes'], (assets/(key + '.mp3')).stat().st_size)

    def test_paraphrasing_keeps_the_intent(self):
        for ident, queries in PARAPHRASE_CASES.items():
            for query in queries:
                with self.subTest(query=query):
                    self.assertEqual(faq_response(query).get('id'), ident)

    def test_no_catalogue_phrase_maps_to_an_unrelated_answer(self):
        for item in FAQS:
            for phrase in [item['title'], *item['aliases']]:
                response = faq_response(phrase)
                if response['refer']:
                    self.assertTrue(response['urgent'] or response['title'] == 'Tu consulta necesita atención personal', phrase)
                else:
                    self.assertEqual(response['id'], item['id'], phrase)

    def test_conversational_warnings_take_priority_even_on_selection(self):
        for phrase in WARNINGS:
            self.assertTrue(faq_response(phrase, 'primeras-patadas')['urgent'], phrase)
        for phrase in ['cuánto hierro debo tomar', 'dosis de acido folico', 'puedo tomar café e ibuprofeno']:
            self.assertTrue(faq_response(phrase, 'acido-folico')['refer'], phrase)
        for phrase in ['no quiero tomar hierro', 'ácido fólico y glucosa', 'pañal', 'tomar 3 de hierro']:
            self.assertTrue(faq_response(phrase)['refer'], phrase)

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
