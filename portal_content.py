"""Stage-based patient education, FAQ retrieval and recognition challenges.

Editorial content: no diagnoses, prescriptions or generative clinical replies.
Sources checked 2026-12-09. Existing question banks remain unchanged.
"""
import re
import unicodedata
from obstetric_learning import CASES, SOURCE, SCIENTIFIC_REASONS

CDC = SOURCE[1]
WHO = 'https://www.who.int/news/item/07-11-2016-pregnant-women-must-be-able-to-access-the-right-care-at-the-right-time-says-who'
LACTATION = 'https://www.who.int/health-topics/breastfeeding'
POSTPARTUM = 'https://www.who.int/news/item/30-03-2022-who-urges-quality-care-for-women-and-newborns-in-critical-first-weeks-after-childbirth'
STAGES = ['Primer trimestre', 'Segundo trimestre', 'Tercer trimestre', 'Preparación para el parto', 'Posparto']
LABELS = {s: s for s in STAGES} | {'Posparto': 'Posparto y lactancia'}
PERIODS = ['Semanas 1–13', 'Semanas 14–27', 'Desde la semana 28', 'Preparar el nacimiento', 'Tu recuperación y la alimentación del bebé']

# Three short visual learning cards per stage, with concrete daily-life actions.
LESSONS = {
    STAGES[0]: [
        ('calendar', 'Tu primer control', 'El seguimiento comienza pronto',
         'Solicita tu control al conocer el embarazo. Allí revisarán tu salud, antecedentes y necesidades de seguimiento.',
         'Lleva tus preguntas y una lista de medicamentos, vitaminas y hierbas que usas.', WHO),
        ('record', 'Cuidados cotidianos', 'Pequeñas decisiones, cada día',
         'La alimentación variada y los suplementos indicados por tu equipo acompañan el desarrollo. No cambies tratamientos por tu cuenta.',
         'Pregunta por ácido fólico y por la seguridad de lo que tomas.', WHO),
        ('care', 'Reconoce el sangrado', 'Pedir ayuda es cuidarte', CASES[0][5],
         'Cuenta cuándo empezó y si se acompaña de dolor o mareo. No esperes al control programado.', CDC)],
    STAGES[1]: [
        ('calendar', 'Continúa tus controles', 'Cada visita tiene un propósito',
         'Los controles permiten revisar la presión arterial, el crecimiento y los exámenes indicados según tu situación.',
         'Guarda tus resultados y pregunta qué revisión corresponde después.', WHO),
        ('support', 'Comparte tus dudas', 'Tu experiencia importa',
         'Puedes conversar sobre cambios corporales, descanso y actividad física. El cuidado se adapta a tu historia y a cómo te sientes.',
         'Anota una duda entre consultas para no olvidarla.', WHO),
        ('care', 'Dolor de cabeza y visión', 'No lo dejes para mañana', CASES[1][5],
         'Explica si el dolor es intenso y si ves borroso o destellos. No necesitas un tensiómetro para pedir ayuda.', CDC)],
    STAGES[2]: [
        ('message', 'Movimientos de tu bebé', 'Reconoce su patrón habitual', CASES[2][5],
         'Si notas que se mueve menos de lo habitual, comunícalo de inmediato.', CDC),
        ('record', 'Plan para el nacimiento', 'Organiza tu red de apoyo',
         'Preparar el lugar de atención, transporte y acompañamiento ayuda a saber a quién acudir cuando llegue el momento.',
         'Comparte con tu persona de confianza el contacto del centro de salud.', WHO),
        ('care', 'No esperes ante una alarma', 'Las señales pueden aparecer en cualquier etapa',
         'Sangrado, dolor intenso, dificultad para respirar o cambios visuales necesitan atención inmediata.',
         'Di que estás embarazada y qué cambió. Pedir ayuda no exige conocer la causa.', CDC)],
    STAGES[3]: [
        ('support', 'Acompañamiento y decisiones', 'Tu voz cuenta',
         'Conversa con el equipo sobre quién puede acompañarte y sobre tus preferencias. Pide explicaciones comprensibles antes de los procedimientos.',
         'Puedes preguntar: ¿para qué sirve y qué opciones tengo?', WHO),
        ('record', 'Prepara lo importante', 'Una cosa a la vez',
         'Ten a mano los registros de controles y los artículos que solicite tu centro. Organiza también el apoyo al volver a casa.',
         'Preparar documentos ayuda, pero buscarlos no debe retrasar una urgencia.', WHO),
        ('care', 'Respiración y pecho', 'Busca ayuda de emergencia', CASES[3][5],
         'Si te falta el aire y tienes dolor en el pecho, pide ayuda ahora; no lo atribuyas automáticamente al embarazo.', CDC)],
    STAGES[4]: [
        ('support', 'Tu recuperación también importa', 'El cuidado continúa después del parto',
         'Mantén los controles de la madre y del bebé. Comparte cómo estás física y emocionalmente; mereces descanso y apoyo.',
         'Acuerda quién puede ayudarte con las tareas y los desplazamientos.', POSTPARTUM),
        ('message', 'Lactancia con acompañamiento', 'Aprender juntas lleva práctica',
         'La OMS recomienda lactancia materna exclusiva durante los primeros seis meses. Si hay dolor o dificultades, pide apoyo para revisar el agarre y la alimentación.',
         'Si necesitas una alternativa, el equipo puede orientarte sin juzgarte y explicar su preparación segura.', LACTATION),
        ('care', 'Sangrado después del parto', 'Reconoce cuándo pedir ayuda', CASES[4][5],
         'No esperes a recuperar fuerzas con alimentos: comunica el sangrado y busca atención inmediata.', CDC)],
}


# Short visual anchors for each guide. These summarize LESSONS, not new tests.
LESSON_MAPS = {
    STAGES[0]: [
        [('calendar', 'Agenda tu control'), ('record', 'Comparte tus antecedentes'), ('message', 'Lleva tus preguntas')],
        [('learn', 'Alimentación variada'), ('record', 'Suplementos indicados'), ('help', 'Consulta antes de cambiar')],
        [('care', 'Atención inmediata'), ('message', 'Explica el sangrado'), ('support', 'Pide acompañamiento')]],
    STAGES[1]: [
        [('calendar', 'Asiste a tus controles'), ('record', 'Conserva tus resultados'), ('message', 'Pregunta qué sigue')],
        [('message', 'Cuenta cómo te sientes'), ('record', 'Anota tus dudas'), ('support', 'Acuerda tus cuidados')],
        [('care', 'Atención inmediata'), ('message', 'Cuenta el dolor y la visión'), ('support', 'Busca apoyo')]],
    STAGES[2]: [
        [('learn', 'Conoce su patrón'), ('message', 'Comunica si cambia'), ('care', 'Menos movimientos: consulta ya')],
        [('care', 'Lugar de atención'), ('calendar', 'Transporte previsto'), ('support', 'Persona de confianza')],
        [('care', 'Busca ayuda ahora'), ('calendar', 'Di tu etapa'), ('message', 'Explica qué cambió')]],
    STAGES[3]: [
        [('message', 'Expresa tus preferencias'), ('help', 'Pide explicaciones'), ('support', 'Elige acompañamiento')],
        [('record', 'Organiza tus registros'), ('calendar', 'Prepara el traslado'), ('support', 'Acuerda apoyo en casa')],
        [('care', 'Ayuda de emergencia'), ('message', 'Cuenta lo que sientes'), ('support', 'Pide apoyo sin esperar')]],
    STAGES[4]: [
        [('calendar', 'Controles para ambos'), ('support', 'Ayuda con las tareas'), ('message', 'Comparte tus emociones')],
        [('learn', 'Lactancia exclusiva: 6 meses'), ('help', 'Apoyo con posición y agarre'), ('message', 'Consulta tus dificultades')],
        [('care', 'Atención inmediata'), ('message', 'Comunica cuánto sangras'), ('calendar', 'Di cuándo fue el parto')]],
}


RISK_GUIDES = {
    stage: dict(title=case[0], signal=case[1], reason=SCIENTIFIC_REASONS[case[0]],
                action=case[2], avoid=avoid, example=example, source=CDC)
    for stage, case, avoid, example in zip(STAGES, CASES, [
        'No esperes a la próxima cita ni intentes resolver el sangrado con alimentos o remedios.',
        'No esperes a que pase al dormir ni a medir tu presión para pedir ayuda.',
        'No esperes hasta mañana ni uses comida dulce como prueba para retrasar la consulta.',
        'No continúes tus actividades ni lo atribuyas automáticamente al embarazo.',
        'No esperes a recuperar fuerzas con alimentos: el sangrado necesita valoración.'
    ], [
        'Estoy embarazada. Empecé a sangrar hace un rato; necesito que me valoren.',
        'Estoy embarazada y tengo un dolor de cabeza muy intenso con visión borrosa.',
        'Mi bebé se está moviendo menos de lo habitual. Quiero que revisen cómo está.',
        'Estoy embarazada, me cuesta respirar y tengo dolor en el pecho. Necesito ayuda ahora.',
        'Di a luz hace unos días y estoy empapando una toalla higiénica en una hora.'
    ], strict=True)
}


def recognition_cards(stage):
    """Eight scenario cards: identify urgency, rather than repeat the survey."""
    i = STAGES.index(stage)
    case = CASES[i]
    primary = (case[1], True, case[5], case[0])
    common = [
        ('De repente me cuesta respirar y siento dolor en el pecho.', True, CASES[3][5], 'Respiración y pecho'),
        ('Tengo un dolor de cabeza muy intenso y veo borroso.', True, CASES[1][5], 'Dolor de cabeza y visión'),
        ('Tengo fiebre de 38 °C o más durante el embarazo o después del parto.', True,
         'La fiebre de 38 °C o más es una señal de alarma materna. Contacta a un servicio de salud de inmediato para valorar su causa.', 'Fiebre'),
        ('Me encuentro bien y preparo una lista de dudas para mi próximo control.', False,
         'Preparar tus preguntas ayuda a aprovechar la consulta. Esta escena describe un cuidado cotidiano, sin una señal de alarma.', 'Preparación del control'),
        ('Me encuentro bien y organizo quién puede acompañarme a una consulta.', False,
         'Tener una red de apoyo facilita el cuidado. Si aparece una alarma, no demores la atención por esperar compañía.', 'Red de apoyo'),
        ('Sin síntomas nuevos, guardo los resultados de mis controles en una carpeta.', False,
         'Organizar tus resultados ayuda a compartir tu historia con el equipo. Ante una urgencia, no retrases la atención por buscar documentos.', 'Continuidad del cuidado'),
    ]
    if i in (1, 3):
        # Avoid repeating the stage's primary alarm in the same round.
        common[1 if i == 1 else 0] = ('He tenido un desmayo durante el embarazo o después del parto.', True,
                         'Un desmayo es una señal de alarma materna. Busca atención inmediata aunque después te sientas mejor.', 'Desmayo')
    daily = ('Sin dolor ni otros síntomas, pido orientación para mejorar la posición al amamantar.' if i == 4 else
             'Me encuentro bien y anoto la fecha de mi siguiente control prenatal.')
    entries = [primary, *common, (daily, False,
               'Pedir orientación forma parte del cuidado cotidiano. Si además aparece una señal de alarma, requiere atención inmediata.', 'Orientación y seguimiento')]
    return [dict(id=f'{i}-{n}', situation=text, urgent=urgent, topic=topic, reason=reason,
                 answer='Pedir ayuda ahora' if urgent else 'Cuidado cotidiano',
                 source=CDC if urgent else (LACTATION if i == 4 else WHO))
            for n, (text, urgent, reason, topic) in enumerate(entries)]


FAQS = [
    dict(title='¿Qué puedo preguntar en mis controles?', terms='control consulta cita examen seguimiento ecografia',
         text='Puedes preguntar por tus exámenes, medicamentos, cambios del cuerpo y bienestar emocional. Lleva tus dudas escritas. Tu equipo adaptará los cuidados a tu situación.', source=WHO),
    dict(title='¿Cómo pido ayuda ante una señal de alarma?', terms='alarma urgencia emergencia señal',
         text='Contacta de inmediato a un servicio de salud. Explica qué sientes, desde cuándo y si estás embarazada o hace cuánto diste a luz. No necesitas conocer el diagnóstico para pedir ayuda.', source=CDC),
    dict(title='¿Cómo puedo prepararme para el parto?', terms='parto nacimiento bolso bolsa preparar acompañante transporte',
         text='Conversa sobre el lugar de atención, el transporte, tu acompañante y tus preferencias. Ten los controles a mano y organiza apoyo para el regreso a casa. Tus dudas y decisiones merecen ser escuchadas.', source=WHO),
    dict(title='¿Qué hago si tengo dificultades con la lactancia?', terms='lactancia amamantar pecho leche agarre pezón formula',
         text='Pide apoyo para revisar la posición, el agarre y cómo se alimenta tu bebé. No tienes que soportar dolor persistente en silencio. Si necesitas una alternativa, solicita orientación sobre una alimentación y preparación seguras.', source=LACTATION),
    dict(title='¿Los cuidados terminan cuando nace el bebé?', terms='posparto postparto puerperio recuperacion despues nacer descanso',
         text='Tu recuperación también necesita seguimiento. Mantén los controles y comparte cómo te sientes, tanto física como emocionalmente. Busca ayuda inmediata ante señales de alarma, también después del nacimiento.', source=POSTPARTUM),
    dict(title='¿Puedo tomar medicamentos o hierbas por mi cuenta?', terms='medicamento medicina pastilla hierba infusion remedio suplemento vitamina',
         text='Consulta antes de iniciar o cambiar medicamentos, hierbas o suplementos. Natural no significa seguro. Comparte con tu equipo lo que utilizas y no suspendas tratamientos prescritos por tu cuenta.', source=WHO),
]


def normalize(text):
    return ''.join(c for c in unicodedata.normalize('NFKD', text.lower()) if not unicodedata.combining(c))


def faq_response(text):
    normalized = normalize(text)
    # Route symptom language before FAQ matching; never reassure from a keyword match.
    if re.search(r'sangr|desmay|convuls|respir|falta.{0,10}aire|dolor|fiebre|borros|destell|no se mueve|menos.{0,15}movi|suicid|hacerme dano|lastim', normalized):
        return dict(title='Tu bienestar es primero', source=CDC, urgent=True,
                    text='No puedo valorar síntomas por este chat. Si esto te está pasando ahora y tienes una señal de alarma —como sangrado abundante, desmayo, dificultad para respirar, dolor intenso, fiebre o cambios visuales— busca atención médica inmediata. Si dudas sobre un síntoma nuevo, comunícalo a tu equipo de salud. No esperes una respuesta del chat para pedir ayuda.')
    tokens = set(re.findall(r'\w+', normalized))
    ranked = [(len(tokens & set(normalize(f['terms']).split())), f) for f in FAQS]
    score, result = max(ranked, key=lambda pair: pair[0])
    if score:
        return dict(result, urgent=False)
    return dict(title='Lo vemos juntas', urgent=False, source=WHO,
                text='Puedo orientarte con información general sobre controles, preparación para el parto, señales de alarma, posparto y lactancia. No tengo una respuesta revisada para esa consulta. Puedes elegir un tema de abajo o contactar a tu profesional para una orientación personal.')
