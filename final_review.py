"""Personalized educational recap using only recorded answers and choices."""
from feedback_examples import test_risk
from learning_metrics import game_accuracy, game_risk, format_percentage, GAME_METRIC_EXPLANATION


def test_error_cards(answers):
    return [{'title': f'Test · Pregunta {n}',
             'details': {'question': row['question'], 'choice': row['selected'],
                         'answer': row['answer'], 'reason': row['feedback'],
                         'example': row.get('example', '')},
             'text': f"Vamos a repasarlo juntas, paso a paso. {row['question']}\nElegiste: {row['selected']}.\nLa respuesta correcta es: {row['answer']}.\nTe explico por qué: {row['feedback']}\n{row.get('example', '')}"}
            for n, row in enumerate(answers, 1) if not row['correct']]


def survey_cards(answers):
    if len(answers) != 10:
        return []
    errors = test_error_cards(answers)
    if not errors:
        return [{'title': '¡Muy bien! No hay errores que repasar', 'text': 'Completaste el test sin errores. Ahora podrás aplicar lo aprendido en el juego.'}]
    return [{'title': 'Hola, soy Nia · Tu asistente de IA', 'text': 'Soy Nia, la asistente de inteligencia artificial de esta aplicación. El test está para enseñarte. Repasemos juntas las respuestas que podemos reforzar, una por una, con explicaciones y ejemplos para tu vida diaria. Después practicarás lo aprendido en el juego.'}] + errors


def review_cards(answers, actions):
    if len(answers) != 10 or not actions:
        return []
    wrong_answers = [(n, row) for n, row in enumerate(answers, 1) if not row['correct']]
    wrong_actions = [row for row in actions if not row['good']]
    cards = [{'title': 'Hola, soy Nia · Tu asistente de IA',
              'text': 'Hola, soy Nia, la asistente de inteligencia artificial de esta aplicación prenatal. En el test aprendiste y en el juego practicaste cómo cuidarte. Ahora repasaremos con calma solo las respuestas y decisiones que necesitan refuerzo. Equivocarte aquí es una oportunidad para aprender. Te explicaré qué puedes hacer y por qué, con ejemplos. Esta orientación educativa acompaña la atención de tu equipo de salud.'}]
    cards.extend(test_error_cards(answers))
    for row in wrong_actions:
        reason = row.get('recap') or row.get('why', row['explanation'])
        recommended = row.get('recommended_action', '')
        example = row.get('practice', '')
        next_action = f'\nLa acción indicada es: {recommended}.' if recommended else ''
        cards.append({'title': 'Juego · ' + row['stage'],
                      'details': {'question': row.get('situation', row['stage']), 'choice': row['name'],
                                  'answer': recommended,
                                  'reason': reason,
                                  'example': example},
                      'text': f"Elegiste: {row['name']}.\nQuédate con esta idea: {reason}{next_action}\n{example}",
                      'source': row.get('source', 'CDC · Señales de alarma materna'),
                      'source_url': row.get('source_url', 'https://www.cdc.gov/hearher/maternal-warning-signs/index.html')})
    if not wrong_answers and not wrong_actions:
        cards.append({'title': '¡Sin errores en las dos actividades!', 'text': 'No hay respuestas equivocadas que repasar. Gracias por practicar cómo cuidarte y buscar ayuda.'})
    count = len(wrong_actions)
    correct = len(actions) - count
    percentage = game_accuracy(correct, len(actions))
    classification = game_risk(percentage).lower()
    cards.append({'title': 'Tu aprendizaje · Un paso más para cuidarte',
                  'text': f"En el test lograste {10-len(wrong_answers)} de 10 aciertos: {test_risk(10-len(wrong_answers))}. En el juego acertaste {correct} de {len(actions)} elecciones realizadas: {format_percentage(percentage)} de aciertos, {classification}. Registraste {count} {"decisión" if count == 1 else "decisiones"} por reforzar.\n\n{GAME_METRIC_EXPLANATION}\n\nEstas categorías miden aprendizaje, no riesgo clínico. Gracias por completar las dos actividades. Pedir ayuda y comunicar tus dudas también es cuidarte. Ya puedes consultar tu puntaje conjunto."})
    return cards

