"""Recognition and help-seeking scenarios, not clinical diagnosis or treatment."""

SOURCE = ('CDC · Señales de alarma materna',
          'https://www.cdc.gov/hearher/maternal-warning-signs/index.html')

SCIENTIFIC_REASONS = {
    'Sangrado durante el embarazo': 'Un sangrado parecido a una menstruación puede indicar una complicación del embarazo; para conocer la causa necesitas una valoración.',
    'Dolor de cabeza y visión': 'El dolor de cabeza intenso con visión borrosa puede aparecer en la preeclampsia, una complicación relacionada con la presión arterial alta.',
    'Cambios en los movimientos': 'Una disminución respecto a los movimientos habituales de tu bebé es una señal que necesita valoración para comprobar cómo se encuentra.',
    'Dificultad para respirar': 'La falta de aire junto con dolor en el pecho puede indicar un problema serio del corazón o de los pulmones.',
    'Sangrado después del nacimiento': 'Empapar una toalla higiénica en una hora puede ser una hemorragia posparto, es decir, una pérdida excesiva de sangre.',
}

CASES = [
    ('Sangrado durante el embarazo',
     'Tienes sangrado vaginal parecido a una menstruación.',
     'Buscar atención médica inmediata', 'Esperar al próximo control', 'Intentar resolverlo con alimentos',
     SCIENTIFIC_REASONS['Sangrado durante el embarazo'] + ' Busca atención médica inmediata. No necesitas saber la causa para pedir ayuda; el equipo está para orientarte.'),
    ('Dolor de cabeza y visión',
     'Tienes dolor de cabeza intenso y visión borrosa.',
     'Buscar atención médica inmediata', 'Dormir y esperar hasta mañana', 'Cambiar la dieta y esperar',
     SCIENTIFIC_REASONS['Dolor de cabeza y visión'] + ' Busca atención inmediata. No tienes que confirmar un diagnóstico en casa; mereces que escuchen tus síntomas.'),
    ('Cambios en los movimientos',
     'Tu bebé se mueve menos de lo habitual.',
     'Buscar valoración médica inmediata', 'Esperar al día siguiente', 'Comer algo dulce y posponer la consulta',
     SCIENTIFIC_REASONS['Cambios en los movimientos'] + ' Contacta al servicio de salud de inmediato. Conocer su patrón habitual te ayuda a reconocer cambios; comer algo dulce no debe retrasar la consulta.'),
    ('Dificultad para respirar',
     'Te cuesta respirar y tienes dolor en el pecho.',
     'Pedir ayuda médica de emergencia', 'Continuar las actividades', 'Tomar una bebida y esperar',
     SCIENTIFIC_REASONS['Dificultad para respirar'] + ' Pide ayuda médica de emergencia ahora. No necesitas conocer el diagnóstico para solicitarla.'),
    ('Sangrado después del nacimiento',
     'Después del parto empapas una toalla higiénica en una hora.',
     'Buscar atención médica inmediata', 'Esperar varios días', 'Comer alimentos con hierro y esperar',
     SCIENTIFIC_REASONS['Sangrado después del nacimiento'] + ' Busca atención inmediata. Los alimentos con hierro no detienen el sangrado; tu recuperación también merece cuidado.'),
]


def add_obstetric_cases(stages):
    for stage, case in zip(stages, CASES):
        title, situation, correct, wrong1, wrong2, explanation = case
        stage['emergency'] = dict(title=title, situation=situation)
        stage['focus'] = title
        stage['lesson'] = 'Recuerda lo aprendido en el test: ' + situation + ' ' + explanation + ' En una situación real, pide ayuda primero; no esperes a completar las tarjetas del juego.'
        actions = [
            (correct, 'Atención sin demora', 'care', explanation, True),
            ('Pedir compañía', 'Una persona de tu confianza', 'support',
             'Pide apoyo mientras buscas atención. Si nadie puede acompañarte, no retrases la ayuda.', True),
            ('Contar mis síntomas', 'Qué sientes y desde cuándo', 'message',
             'Describe al equipo lo que sientes y cuándo comenzó. En este evento: ' + situation, True),
            ('Decir mi etapa', 'Semanas de embarazo o tiempo desde el parto', 'calendar',
             'Informa que estás embarazada o que has dado a luz recientemente.', True),
            ('Contar mis antecedentes', 'Alergias, medicamentos y problemas de salud', 'record',
             'Cuenta tus antecedentes y medicamentos al equipo. No demores la atención por buscar documentos.', True),
            (wrong1, 'Posponer la atención', 'clock', explanation, False),
            ('Ignorar lo que siento', 'Seguir sin pedir ayuda', 'ignore', explanation, False),
            ('Comer fruta y esperar', 'Posponer la atención para ver si mejora', 'fruit',
             'La fruta puede formar parte de la alimentación habitual, pero no resuelve esta señal de alarma. ' + explanation, False),
            ('Tomar una infusión y esperar', 'Sustituir la atención por una bebida', 'tea',
             'Una infusión no sustituye la atención de este evento. ' + explanation, False),
        ]
        stage['foods'] = [dict(name=name, detail=detail, icon=icon, explanation=feedback,
                               good=good, recipient='Mamá', kind='obstetric')
                          for name, detail, icon, feedback, good in actions]
        spoken_situation = situation.replace('Tienes ', 'Tengo ').replace('Tu bebé se mueve', 'Mi bebé se mueve').replace('Te cuesta respirar y tienes', 'Me cuesta respirar y tengo').replace('empapas ', 'empapo ')
        examples = {
            'care': (explanation,
                     'Di: «' + spoken_situation + ' Necesito atención».'),
            'support': ('Pedir compañía es una forma de cuidarte. Una persona de confianza puede apoyarte para comunicar tus necesidades al equipo.',
                        'Di: «Necesito atención ahora. ¿Puedes acompañarme?». Si nadie puede, no esperes.'),
            'message': ('Tú conoces tu cuerpo. Contar qué cambió y cuándo comenzó ayuda al equipo a valorar lo que necesitas; no hace falta usar palabras médicas.',
                        'Di: «' + spoken_situation + '». Añade cuándo comenzó, sin inventar datos.'),
            'calendar': ('El embarazo y el posparto cambian los problemas de salud que el equipo debe considerar. Por eso es importante contarles en qué momento estás.',
                         'Indica tus semanas de embarazo o hace cuánto diste a luz. Si no lo recuerdas, dilo.'),
            'record': ('Tus alergias, enfermedades y medicamentos ayudan al equipo a elegir una atención adecuada para ti. Puedes contar lo que recuerdes.',
                       'Cuenta lo que recuerdes. No retrases la atención por buscar papeles.'),
            'clock': (SCIENTIFIC_REASONS[title] + ' Esperar al siguiente control retrasa esa valoración.',
                      'Cambia la espera por una acción: ' + correct.lower() + '.'),
            'ignore': (SCIENTIFIC_REASONS[title] + ' Aunque puedas seguir con tus actividades, no ignores este cambio.',
                       'Reconoce el cambio, comunícalo y pide ayuda médica ahora.'),
            'fruit': (SCIENTIFIC_REASONS[title] + ' La fruta forma parte de tu alimentación, pero no permite descartar ni resolver esta señal de alarma.',
                      'Elige atención médica inmediata; no esperes a ver si mejora después de comer.'),
            'tea': (SCIENTIFIC_REASONS[title] + ' Que una infusión sea natural no significa que pueda tratar esta situación.',
                    'En lugar de probar una infusión y esperar, pide ayuda médica inmediata.'),
        }
        for action in stage['foods']:
            action['why'], action['practice'] = examples[action['icon']]
            action['explanation'] = action['why'] + ' Ponlo en práctica: ' + action['practice']
            action['recommended_action'] = correct
            action['situation'] = situation
    return stages
