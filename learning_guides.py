"""Short patient lessons based on WHO, CDC and NHS educational sources.

Source URLs checked 2026-12-10. This is education, not a diagnostic system.

Each module has an explanation, an action and an illustrative (not diagnostic)
example. The existing test and game banks are deliberately independent.
"""
from portal_content import STAGES, LESSONS, RISK_GUIDES, CDC, POSTPARTUM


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


def _module(title, sub, reason, practice, example, source):
    return dict(title=title, sub=sub, reason=reason, practice=practice, example=example, source=source)


NHS_VOMITING = 'https://www.nhs.uk/pregnancy/complications/severe-vomiting/'
NHS_URINARY = 'https://www.nhs.uk/pregnancy/common-symptoms/common-health-problems/'
NHS_EXAMS = 'https://www.nhs.uk/pregnancy/your-pregnancy-care/your-antenatal-care-and-appointments/'
NHS_EXERCISE = 'https://www.nhs.uk/best-start-in-life/pregnancy/exercising-in-pregnancy/'
NHS_LABOUR = 'https://www.nhs.uk/pregnancy/labour-and-birth/signs-that-labour-has-begun/'
NHS_PRETERM = 'https://www.nhs.uk/pregnancy/labour-and-birth/premature-labour-and-birth/'
NHS_MENTAL = 'https://www.nhs.uk/mental-health/conditions/postnatal-depression/'
WHO_NEWBORN = 'https://www.who.int/tools/your-life-your-health/life-phase/pregnancy--birth-and-after-childbirth/getting-the-health-services-you-need-after-childbirth'
WHO_FIRST_HOURS = 'https://www.who.int/news-room/questions-and-answers/item/early-essential-newborn-care'

# Two additional modules per stage keep broader information in short lessons.
MORE_MODULES = {
    STAGES[0]: [
        _module('Náuseas e hidratación', 'Reconoce cuándo dejan de ser una molestia habitual',
            'Las náuseas son frecuentes, pero vomitar repetidamente y no poder retener líquidos '
            'puede causar deshidratación. Orinar muy poco, tener la orina oscura o sentir mareo '
            'son motivos para buscar valoración pronto; no necesitas soportarlo sola.',
            'Si los vómitos te impiden beber o comer, contacta al servicio de salud cuanto antes. '
            'Cuenta desde cuándo ocurre y si puedes retener tus medicamentos. No cambies un tratamiento por tu cuenta.',
            'Por ejemplo: he vomitado varias veces, casi no puedo beber y estoy orinando menos. '
            '¿Dónde pueden valorarme? No esperes a tu control programado si no logras hidratarte.', NHS_VOMITING),
        _module('Molestias al orinar', 'Consultar a tiempo puede evitar complicaciones',
            'El ardor al orinar o la sangre en la orina pueden relacionarse con una infección '
            'urinaria. Durante el embarazo necesitan valoración y, si corresponde, tratamiento indicado por el equipo.',
            'Solicita una consulta el mismo día si tienes estas molestias. No uses antibióticos '
            'sobrantes ni remedios como sustituto de la valoración. Informa que estás embarazada.',
            'Por ejemplo: desde esta mañana me arde al orinar y estoy embarazada. ¿Cómo puedo '
            'recibir atención hoy? Describe también cualquier dolor nuevo u otro síntoma; tu equipo decidirá qué revisar.', NHS_URINARY)
    ],
    STAGES[1]: [
        _module('Comprende tus exámenes', 'Un resultado se interpreta con tu historia',
            'Los análisis y las ecografías responden a preguntas diferentes. La sangre puede '
            'ayudar a revisar anemia y otros aspectos; la prueba de glucosa busca alteraciones '
            'del azúcar. Tu equipo indica cuáles corresponden según tus antecedentes y el protocolo local.',
            'Pregunta para qué sirve cada examen, cómo prepararte y quién revisará el resultado. '
            'Lleva informes anteriores y evita interpretar un valor aislado sin orientación.',
            'Por ejemplo: me indicaron una prueba de glucosa. ¿Necesito alguna preparación y '
            'cuándo revisaremos el resultado? Anota las instrucciones y pregunta si algo no quedó claro.', NHS_EXAMS),
        _module('Movimiento y descanso', 'Cuidados que se adaptan a ti',
            'La actividad física suave puede ayudarte a sentirte mejor durante el embarazo. '
            'La intensidad y el tipo de actividad deben adaptarse a cómo te encuentras y a cualquier '
            'indicación individual de tu equipo.',
            'Elige una actividad cómoda, evita sobrecalentarte y detente si te sientes mal. '
            'Si tienes dudas o una condición de salud, consulta antes de cambiar tu rutina.',
            'Por ejemplo: quiero caminar, pero estos días me siento incómoda. ¿Qué actividad '
            'es adecuada para mí? Cuidarte también incluye ajustar el ritmo y descansar cuando lo necesitas.', NHS_EXERCISE)
    ],
    STAGES[2]: [
        _module('Contracciones y pérdida de líquido', 'No siempre hay que esperar al dolor',
            'El trabajo de parto puede empezar con contracciones que se vuelven regulares. '
            'Una salida de líquido por la vagina puede ser rotura de membranas, incluso sin contracciones; '
            'necesita que contactes de inmediato a tu servicio de maternidad.',
            'Comunica tus semanas, cuándo empezó y el color del líquido. Antes de las 37 semanas, '
            'contracciones regulares o pérdida de líquido también requieren consulta inmediata. No esperes hasta mañana.',
            'Por ejemplo: estoy de treinta y cuatro semanas y siento contracciones repetidas. '
            'O bien: sale líquido y no sé si es orina. Llama al servicio de salud para que te indiquen dónde valorarte.', NHS_PRETERM),
        _module('Prepara el regreso a casa', 'Tu recuperación también necesita un plan',
            'Después del nacimiento, tanto tú como tu bebé necesitan seguimiento. Preparar '
            'apoyo para descansar, alimentarte y acudir a los controles facilita el cuidado en los primeros días.',
            'Acuerda ayuda con tareas concretas. Antes del alta, pide las indicaciones de cuidado, '
            'las citas y el contacto para dudas. Pregunta también qué cambios requieren atención inmediata.',
            'Por ejemplo: ¿quién puede ayudarme con la comida o acompañarme al control? '
            'Puedes repartir pequeñas tareas; no tienes que resolver todo sola.', POSTPARTUM)
    ],
    STAGES[3]: [
        _module('Cuándo acudir al centro', 'Ten claro tu siguiente paso',
            'Si crees que comenzó el trabajo de parto, contacta a tu servicio de maternidad '
            'para recibir indicaciones. Si se rompe la bolsa de aguas, hay sangrado o notas '
            'menos movimientos, consulta de inmediato, incluso durante la noche.',
            'Ten disponible el contacto del centro y una alternativa de traslado. Las indicaciones '
            'de tu equipo deben considerar tu embarazo; no esperes a cumplir una regla de tiempo si aparece una alarma.',
            'Por ejemplo: tengo contracciones y quiero saber dónde debo acudir. Puedes contar '
            'cada cuánto aparecen, tus semanas y cualquier otro cambio. Si sale líquido, comunícalo aunque no haya dolor.', NHS_LABOUR),
        _module('Las primeras horas juntas', 'Acompañamiento para ti y tu bebé',
            'Tras el nacimiento, el equipo revisa tu recuperación y la adaptación de tu bebé. '
            'Cuando las condiciones de salud lo permiten, el contacto piel con piel y el apoyo '
            'para iniciar la alimentación forman parte del cuidado.',
            'Pide ayuda con una toma y con las dudas sobre tu recuperación. Antes de salir, '
            'confirma cómo serán los controles de ambos y dónde pedir atención si algo cambia.',
            'Por ejemplo: ¿pueden acompañarme mientras intento alimentar a mi bebé y explicarme '
            'qué observar al volver a casa? Aprender con apoyo es parte del cuidado, no un examen que debas superar.', WHO_FIRST_HOURS)
    ],
    STAGES[4]: [
        _module('Tu bienestar emocional', 'Pedir apoyo también es cuidarte',
            'La tristeza persistente, la ansiedad intensa o perder el interés por lo que antes '
            'disfrutabas pueden necesitar apoyo profesional después del parto. La depresión posparto '
            'es tratable; no es falta de amor por tu bebé ni una falla tuya.',
            'Habla con tu equipo si te cuesta afrontar el día a día o sientes que no mejoras. '
            'Si piensas en hacerte daño o dañar a tu bebé, busca ayuda de emergencia de inmediato '
            'y pide a alguien de confianza que te acompañe.',
            'Por ejemplo: me siento muy triste y me está costando cuidar de mí. Necesito ayuda. '
            'No tienes que explicarlo perfectamente para que te escuchen; mereces una atención respetuosa.', NHS_MENTAL),
        _module('Cuidados del recién nacido', 'Aprende a reconocer cambios importantes',
            'Tu bebé necesita controles aunque parezca estar bien. Si no se alimenta bien, '
            'respira con dificultad o presenta fiebre, busca atención inmediata. Estas señales '
            'no deben esperar a la siguiente cita.',
            'Pide que te enseñen a observar cómo se alimenta y respira, y confirma sus controles. '
            'Si notas un cambio que te preocupa, comunica cuándo empezó y qué ha cambiado.',
            'Por ejemplo: mi bebé está comiendo mucho menos y respira de una forma distinta. '
            'Necesito que lo revisen. No uses remedios caseros para retrasar la consulta.', WHO_NEWBORN)
    ],
}

MODULES = {
    stage: [_module(title, sub, reason, practice, EXAMPLES[stage][i], source)
            for i, (_, title, sub, reason, practice, source) in enumerate(LESSONS[stage])]
           + MORE_MODULES[stage]
    for stage in STAGES
}


def guide_cards(stage, index):
    """One module, three narrated cards; the browser reveals one at a time."""
    module = MODULES[stage][index]
    return [
        dict(title='Comprende el porqué', text=(INTRO if index == 0 else '') + module['reason']),
        dict(title='Llévalo a tu día a día', text='Ahora, una acción para cuidarte. ' + module['practice']),
        dict(title='Imagina esta situación', text=module['example']),
    ]


def _warning(title, signal, reason, action, avoid, example, source=CDC):
    return dict(title=title, signal=signal, reason=reason, action=action, avoid=avoid,
                example=example, source=source)


COMMON_WARNINGS = {
    'fever': _warning('Fiebre', 'Temperatura de 38 °C o más.',
        'La fiebre puede acompañar una infección y requiere valoración.',
        'Busca atención médica inmediata.', 'No esperes al próximo control.',
        'Tengo fiebre y estoy embarazada o he dado a luz recientemente.'),
    'fainting': _warning('Mareo persistente o desmayo', 'Te desmayas o tienes mareo que persiste.',
        'Necesitas que un profesional valore la causa.',
        'Busca atención médica inmediata.', 'Pide acompañamiento para acudir de forma segura.',
        'Me desmayé y estoy embarazada o he dado a luz recientemente.'),
    'abdominal': _warning('Dolor abdominal intenso', 'Tienes dolor fuerte en el abdomen que no desaparece.',
        'Puede ser una señal de complicación.',
        'Busca atención médica inmediata.', 'No lo atribuyas automáticamente a cambios normales del embarazo.',
        'Tengo un dolor abdominal intenso que no cede; empezó hace un rato.'),
    'leg': _warning('Dolor e hinchazón en una pierna', 'Una pierna está hinchada, dolorosa o enrojecida.',
        'Estos cambios necesitan valoración para descartar un coágulo.',
        'Busca atención médica inmediata.', 'No esperes a que desaparezca solo.',
        'Una pierna está más hinchada y me duele; necesito que la valoren.'),
    'vomiting': _warning('Vómitos que impiden beber', 'Vomitas repetidamente y no puedes retener líquidos.',
        'Puedes deshidratarte, especialmente si orinas poco o sientes mareo.',
        'Contacta al servicio de salud cuanto antes.', 'No esperes al control programado.',
        'No consigo retener lo que bebo y estoy orinando menos.', NHS_VOMITING),
    'emotional': _warning('Necesito ayuda emocional urgente', 'Tienes pensamientos de hacerte daño o de dañar a tu bebé.',
        'Tu seguridad y la de tu bebé requieren apoyo inmediato; no es culpa tuya.',
        'Busca ayuda de emergencia ahora.', 'Pide a una persona de confianza que te acompañe mientras recibes ayuda.',
        'No me siento segura y necesito ayuda ahora. Por favor, acompáñame.', NHS_MENTAL),
}


def warning_catalog(stage):
    """Stage emphasis never hides shared warning signs or blocks urgent advice."""
    catalog = {'stage': RISK_GUIDES[stage]}
    relevant = STAGES[:4] if stage != 'Posparto' else [STAGES[1], STAGES[3]]
    for i, other in enumerate(relevant):
        if other != stage:
            guide = dict(RISK_GUIDES[other])
            if stage == 'Posparto':
                guide['example'] = guide['example'].replace('Estoy embarazada', 'Di a luz recientemente')
            if other == 'Tercer trimestre':
                guide['signal'] = 'Si ya reconoces sus movimientos habituales, notas que tu bebé se mueve menos que de costumbre.'
            catalog['related-'+str(i)] = guide
    catalog.update(COMMON_WARNINGS)
    if stage == 'Posparto':
        catalog['vomiting'] = dict(COMMON_WARNINGS['vomiting'], source=CDC)
    if stage != 'Posparto':
        catalog['fluid'] = _warning('Pérdida de líquido o parto antes de tiempo',
            'Sale líquido por la vagina, o tienes contracciones regulares antes de las 37 semanas.',
            'Necesitas valoración para saber si se rompieron las membranas o comenzó el parto.',
            'Contacta de inmediato a tu servicio de maternidad.', 'No esperes hasta mañana, aunque no tengas dolor.',
            'Estoy embarazada y sale líquido; no sé si es orina. Necesito orientación para acudir.', NHS_LABOUR)
    return catalog


def warning_cards(stage, topic='stage'):
    """Urgent advice is also displayed outside the player, without any gate."""
    guide = warning_catalog(stage)[topic]
    return [
        dict(title='Reconoce la señal', text='Si te está pasando ahora, busca atención inmediata. '
             'No esperes a terminar esta explicación. ' + guide['signal'] + ' ' + guide['reason']),
        dict(title='Qué hacer ahora', text=guide['action'] + ' ' + guide['avoid']),
        dict(title='Así puedes pedir ayuda', text='Puedes explicarlo así: ' + guide['example'] +
             ' Tus síntomas merecen ser escuchados. No necesitas confirmar un diagnóstico para pedir ayuda.'),
    ]


def all_narrations():
    for stage in STAGES:
        for index in range(len(MODULES[stage])):
            yield from (card['text'] for card in guide_cards(stage, index))
        for topic in warning_catalog(stage):
            yield from (card['text'] for card in warning_cards(stage, topic))
