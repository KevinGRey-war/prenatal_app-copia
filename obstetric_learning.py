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
    """Apply the same learning objectives in new situations, with stable scoring."""
    from obstetric_practice import PRACTICE_CASES

    for stage, taught, practice in zip(stages, CASES, PRACTICE_CASES, strict=True):
        if practice['topic'] != taught[0]:
            raise ValueError('Practice must match its taught obstetric topic')
        stage['learning_topic'] = taught[0]
        stage['learning_answer'] = taught[2]
        stage['emergency'] = dict(title=practice['title'], situation=practice['situation'])
        stage['focus'] = practice['title']
        stage['prompt'] = practice['prompt']
        stage['lesson'] = practice['lesson'] + ' En una situación real, pide ayuda primero; no esperes a completar las tarjetas del juego.'
        stage['foods'] = [dict(
            **choice,
            explanation=choice['why'] + ' En este caso: ' + choice['practice'],
            recipient='Mamá', kind='obstetric',
            recommended_action=practice['recommended'], situation=practice['situation'],
            source=practice['source'][0], source_url=practice['source'][1],
        ) for choice in practice['actions']]
    return stages
