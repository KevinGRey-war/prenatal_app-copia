"""Short, sequential patient lessons. Content reviewed against WHO and CDC.

Each module has an explanation, an action and an illustrative (not diagnostic)
example. The existing test and game banks are deliberately independent.
"""
from portal_content import STAGES, LESSONS, RISK_GUIDES


INTRO = ('Hola, soy Nia, tu asistente de inteligencia artificial. '
         'Vamos a aprender juntas: primero el porqué, después cómo cuidarte y, al final, un ejemplo. ')

# Examples model what a patient can say or arrange, without prescribing care.
EXAMPLES = {
    STAGES[0]: [
        'Por ejemplo, al solicitar tu cita puedes decir: acabo de saber que estoy embarazada; '
        'quiero iniciar mis controles y revisar los medicamentos que uso. Si ya pasó tiempo, '
        'puedes comenzar ahora: mereces acompañamiento en cualquier momento.',
        'Por ejemplo, si alguien te recomienda una vitamina o una hierba, lleva el nombre '
        'o una foto del envase a tu consulta. Puedes preguntar: ¿es segura para mí y cómo se '
        'combina con lo que ya tomo? No suspendas tratamientos prescritos por tu cuenta.',
        'Por ejemplo, puedes decir: estoy embarazada y tengo un sangrado parecido a una menstruación. '
        'Comenzó hace un rato y también siento mareo. Busca atención inmediata; '
        'describirlo ayuda, pero no necesitas conocer la causa para pedir ayuda.'
    ],
    STAGES[1]: [
        'Por ejemplo, antes de salir del control pregunta: ¿qué revisamos hoy, qué resultados '
        'debo recoger y cuándo regreso? Anótalo en tu teléfono o en una libreta. '
        'Si algo no quedó claro, puedes pedir que te lo expliquen de otra forma.',
        'Por ejemplo, puedes decir: me cuesta descansar y quiero saber qué actividad puedo '
        'hacer según mi embarazo. Comparte cómo te sientes y acuerda con tu equipo un plan '
        'que se adapte a ti. Una señal de alarma no debe esperar a esa conversación programada.',
        'Por ejemplo, si aparece un dolor de cabeza muy intenso y ves borroso, puedes decir: '
        'estoy embarazada, el dolor empezó hoy y mi visión cambió. Busca atención inmediata. '
        'No esperes a dormir ni a conseguir un aparato para medir la presión.'
    ],
    STAGES[2]: [
        'Por ejemplo, si hoy notas que tu bebé se mueve menos de lo habitual, contacta '
        'de inmediato al servicio de salud y explica el cambio. No esperes hasta mañana '
        'ni uses algo dulce como prueba para decidir si consultas.',
        'Por ejemplo, guarda el contacto del centro y conversa con alguien de confianza '
        'sobre cómo llegar. Puedes decir: si necesito atención, este es el lugar y esta '
        'es la alternativa de transporte. Si hay una alarma, no retrases la atención por esperar compañía.',
        'Por ejemplo, al pedir ayuda puedes decir: estoy embarazada de treinta semanas '
        'y desde hace unos minutos me cuesta respirar. Di qué sientes y desde cuándo. '
        'Si no recuerdas tus semanas, dilo; eso no debe impedir que recibas ayuda.'
    ],
    STAGES[3]: [
        'Por ejemplo, puedes decir: quiero que me acompañe esta persona y me gustaría '
        'entender qué van a hacer. ¿Para qué sirve este procedimiento y qué opciones tengo? '
        'Tus preguntas ayudan a que participes en las decisiones sobre tu cuidado.',
        'Por ejemplo, deja tus registros en un lugar fácil de encontrar y acuerda quién '
        'puede apoyarte al regresar a casa. Si aparece una urgencia, pide atención de inmediato: '
        'tener listo el bolso o los documentos no es un requisito para buscar ayuda.',
        'Por ejemplo, si de pronto te falta el aire y duele el pecho, pide ayuda de emergencia '
        'y di que estás embarazada. No necesitas decidir cuál es la causa. Una persona '
        'de confianza puede ayudarte a comunicar lo que sientes mientras buscas atención.'
    ],
    STAGES[4]: [
        'Por ejemplo, puedes pedir: necesito que me ayudes con una tarea para poder descansar '
        'y asistir a mi control. En la consulta comparte también cómo está tu ánimo. '
        'Cuidarte a ti forma parte del cuidado de tu bebé.',
        'Por ejemplo, si amamantar te duele, puedes decir: necesito que observen una toma '
        'y me ayuden con la posición y el agarre. Pedir apoyo no significa que lo estés '
        'haciendo mal. Mereces orientación respetuosa sobre la alimentación de tu bebé.',
        'Por ejemplo, puedes decir: di a luz hace unos días y estoy empapando una toalla '
        'higiénica en una hora. Busca atención inmediata, aunque no tengas dolor. '
        'No esperes a recuperar fuerzas comiendo: el sangrado necesita valoración.'
    ],
}


def guide_cards(stage, index):
    """One module, three narrated cards; the browser reveals one at a time."""
    _, _, _, reason, practice, _ = LESSONS[stage][index]
    return [
        dict(title='Comprende el porqué', text=(INTRO if index == 0 else '') + reason),
        dict(title='Llévalo a tu día a día', text='Ahora, una acción para cuidarte. ' + practice),
        dict(title='Imagina esta situación', text=EXAMPLES[stage][index]),
    ]


def warning_cards(stage):
    """Urgent advice is also displayed outside the player, without any gate."""
    guide = RISK_GUIDES[stage]
    return [
        dict(title='Reconoce la señal', text='Si te está pasando ahora, busca atención inmediata. '
             'No esperes a terminar esta explicación. ' + guide['signal'] + ' ' + guide['reason']),
        dict(title='Qué hacer ahora', text=guide['action'] + ' ' + guide['avoid']),
        dict(title='Así puedes pedir ayuda', text='Puedes explicarlo así: ' + guide['example'] +
             ' Tus síntomas merecen ser escuchados. No necesitas confirmar un diagnóstico para pedir ayuda.'),
    ]


def all_narrations():
    for stage in STAGES:
        for index in range(len(LESSONS[stage])):
            yield from (card['text'] for card in guide_cards(stage, index))
        yield from (card['text'] for card in warning_cards(stage))
