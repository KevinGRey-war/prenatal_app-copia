"""Curated patient education, not a diagnostic or generative medical service.

Sources checked 2026-12-14. Keep each answer independently sourced and short
enough to hear in one turn. Local retrieval never sends patient text elsewhere.
"""
import re
import unicodedata

from nia_lessons import LESSONS, SOURCES as LESSON_SOURCES
from nia_language import CONTEXTS, EQUIVALENTS, FILLERS, PARAPHRASES

NHS = 'https://www.nhs.uk/'
SOURCES = {
    **LESSON_SOURCES,
    'controls': NHS+'pregnancy/your-pregnancy-care/your-antenatal-care-and-appointments/',
    'scan': NHS+'pregnancy/your-pregnancy-care/ultrasound-scans/',
    'screen': NHS+'pregnancy/your-pregnancy-care/screening-tests/',
    'diet': NHS+'pregnancy/keeping-well/have-a-healthy-diet/',
    'food': NHS+'pregnancy/keeping-well/foods-to-avoid/',
    'meds': NHS+'pregnancy/keeping-well/medicines/',
    'vaccine': NHS+'pregnancy/keeping-well/vaccinations/',
    'alcohol': NHS+'pregnancy/keeping-well/drinking-alcohol-while-pregnant/',
    'smoke': NHS+'pregnancy/keeping-well/stop-smoking/',
    'exercise': NHS+'pregnancy/keeping-well/exercise/',
    'common': NHS+'pregnancy/common-symptoms/common-health-problems/',
    'nausea': NHS+'pregnancy/common-symptoms/vomiting-and-morning-sickness/',
    'sleep': NHS+'pregnancy/common-symptoms/tiredness/',
    'pressure': NHS+'conditions/pre-eclampsia/',
    'diabetes': NHS+'conditions/gestational-diabetes/',
    'movement': NHS+'pregnancy/keeping-well/your-babys-movements/',
    'labour': NHS+'pregnancy/labour-and-birth/signs-that-labour-has-begun/',
    'plan': NHS+'best-start-in-life/pregnancy/preparing-for-labour-and-birth/what-to-include-in-your-birth-plan/',
    'cesarean': NHS+'tests-and-treatments/caesarean-section/recovery/',
    'postpartum': NHS+'pregnancy/labour-and-birth/your-body/',
    'early': NHS+'pregnancy/labour-and-birth/early-days/',
    'latch': NHS+'baby/breastfeeding-and-bottle-feeding/breastfeeding/positioning-and-attachment/',
    'milk': NHS+'baby/breastfeeding-and-bottle-feeding/breastfeeding-problems/enough-milk/',
    'formula': NHS+'baby/breastfeeding-and-bottle-feeding/bottle-feeding/making-up-baby-formula/',
    'baby_sleep': NHS+'baby/caring-for-a-newborn/helping-your-baby-to-sleep/',
    'baby_urgent': NHS+'baby/health/when-to-get-urgent-medical-help-for-babies-and-children-under-5/',
    'bath': NHS+'baby/caring-for-a-newborn/washing-and-bathing-your-baby/',
    'crying': NHS+'baby/caring-for-a-newborn/soothing-a-crying-baby/',
    'jaundice': NHS+'conditions/jaundice-in-babies/',
    'mental': NHS+'pregnancy/mental-health-in-pregnancy-and-after-the-birth/mental-health/',
    'depression': NHS+'mental-health/conditions/postnatal-depression/',
    'cdc': 'https://www.cdc.gov/hearher/maternal-warning-signs/index.html',
}
FAQS = []


def add(category, rows):
    for ident, title, aliases, source, explanation, example in rows:
        FAQS.append(dict(id=ident, category=category, title=title, aliases=aliases.split('|'),
                         text=explanation+' Por ejemplo: '+example, source=SOURCES[source],
                         urgent=False, refer=False))


add('Controles y exámenes', [
 ('primer-control','¿Cuándo comienzo los controles?','primer control|iniciar controles|primera cita','controls','Solicita atención al conocer el embarazo. Los controles permiten revisar antecedentes y planificar cuidados desde el inicio; no hace falta esperar a sentir molestias.','pide una cita y lleva la fecha de tu última menstruación.'),
 ('preguntar-control','¿Qué puedo preguntar en mis controles?','controles|consulta prenatal|preguntas control','controls','Tus dudas son parte del control. Puedes hablar de cambios físicos, emociones, tratamientos y resultados; pide que te expliquen lo que no entiendas.','lleva tres preguntas anotadas y tu lista de medicamentos.'),
 ('presion-control','¿Por qué revisan mi presión arterial?','presion arterial|medir presion','pressure','La presión alta puede no producir molestias. Medirla ayuda a detectar problemas que requieren seguimiento; una aplicación no puede interpretar tu situación clínica.','lleva tus registros al control, sin cambiar tratamientos por tu cuenta.'),
 ('orina-control','¿Para qué sirve el examen de orina?','examen orina|analisis orina','controls','Puede ayudar a identificar infección o proteínas que requieren estudio. El resultado se interpreta junto con tu presión, síntomas y otros datos.','consulta qué significa tu informe y si necesitas otra muestra.'),
 ('ecografia','¿Qué muestra una ecografía?','ecografia|ultrasonido|eco embarazo','scan','La ecografía utiliza ondas sonoras para observar el embarazo y el desarrollo del bebé. Cada estudio tiene un propósito y no detecta todos los problemas.','pregunta qué se revisará en la ecografía que te indicaron.'),
 ('fecha-parto','¿La fecha probable de parto es exacta?','fecha probable parto|fecha nacimiento|calcular semanas','scan','Es una estimación, no una cita fija. La historia menstrual y la ecografía ayudan al equipo a calcular la edad gestacional y organizar el seguimiento.','usa la fecha registrada en tus controles al planificar el nacimiento.'),
 ('tamizaje','¿Un tamizaje confirma una enfermedad?','tamizaje|screening|prueba deteccion','screen','El tamizaje estima la posibilidad de algunas condiciones; no siempre confirma un diagnóstico. Un hallazgo puede requerir otra prueba y una conversación sobre opciones.','pide que te expliquen qué confirma y qué no confirma tu examen.'),
 ('examenes-decision','¿Puedo preguntar antes de aceptar un examen?','aceptar examen|consentimiento examen|rechazar examen','screen','Sí. Puedes conocer para qué sirve, sus límites y las alternativas. Algunas pruebas tienen un momento recomendado, así que conversa tus dudas oportunamente.','pregunta cómo cambiarían los cuidados según el resultado.'),
])
add('Alimentación segura', [
 ('comer-dos','¿Debo comer por dos?','comer por dos|doble comida','diet','No necesitas duplicar las porciones. Una alimentación variada aporta energía y nutrientes; tus necesidades se ajustan según tu salud y evolución.','combina verduras, un cereal y una fuente de proteína.'),
 ('proteinas','¿Qué alimentos aportan proteínas?','proteinas|alimentos proteina','diet','Legumbres, huevos bien cocidos, carnes y pescado cocidos aportan proteínas para los tejidos. Puedes combinar opciones según tus preferencias y posibilidades.','incluye lentejas en una comida y huevo bien cocido en otra.'),
 ('fibra','¿Por qué son importantes las frutas y verduras?','frutas verduras|fibra alimentos','diet','Aportan vitaminas y fibra, que favorece el tránsito intestinal. La variedad ayuda a cubrir distintas necesidades; lava bien los productos antes de consumirlos.','elige frutas de temporada y verduras de varios colores.'),
 ('calcio','¿Dónde encuentro calcio?','calcio|lacteos embarazo','diet','Los lácteos y algunas alternativas fortificadas aportan calcio. Revisa que sean apropiados para ti y que los productos lácteos sean pasteurizados.','lee la etiqueta de una bebida vegetal para comprobar si contiene calcio.'),
 ('pasteurizados','¿Por qué elegir lácteos pasteurizados?','pasteurizados|leche cruda|queso fresco','food','La pasteurización reduce microorganismos que pueden causar infecciones. Conserva los productos refrigerados y respeta su fecha de consumo.','comprueba la etiqueta del yogur y su cadena de frío.'),
 ('crudos','¿Puedo comer carne o huevos poco cocidos?','carne cruda|huevo crudo|alimentos crudos','food','Para reducir infecciones alimentarias, elige carne y huevos completamente cocidos. Separa utensilios de alimentos crudos y preparados.','comprueba que el pollo esté bien cocido también por dentro.'),
 ('pescado','¿Puedo comer pescado durante el embarazo?','pescado|atun|mariscos','food','El pescado cocido puede formar parte de una alimentación variada. Algunas especies acumulan mercurio; consulta cuáles conviene elegir y limitar en tu localidad.','prefiere pescado bien cocido y pregunta por las especies disponibles.'),
 ('cafe','¿Cómo cuido mi consumo de cafeína?','cafe|cafeina|bebidas energeticas','food','La cafeína también está en té, chocolate y algunas bebidas. Revisa el consumo total con tu equipo y evita usar bebidas energéticas para compensar el cansancio.','anota lo que bebes durante un día para comentarlo en consulta.'),
])
add('Medicamentos y hábitos', [
 ('medicamentos','¿Puedo tomar medicamentos por mi cuenta?','medicamentos|automedicarme|medicinas','meds','Consulta antes de iniciar medicamentos, incluso los de venta libre. La seguridad depende del producto y de tu situación; Nia no indica dosis.','muestra el envase al profesional antes de tomarlo.'),
 ('suspender','¿Debo suspender un tratamiento al embarazarme?','suspender tratamiento|dejar medicamentos','meds','No suspendas tratamientos prescritos por tu cuenta. Algunas enfermedades necesitan control continuo; tu profesional valorará si hay que hacer ajustes.','informa del embarazo a quien te indicó el tratamiento.'),
 ('hierbas','¿Las hierbas son siempre seguras?','hierbas|infusiones|remedios naturales','meds','Natural no significa seguro. Las hierbas pueden tener efectos o interacciones y algunas no cuentan con información suficiente en embarazo o lactancia.','consulta antes de usar una mezcla recomendada en redes sociales.'),
 ('suplementos','¿Puedo combinar vitaminas y suplementos?','vitaminas|suplementos|multivitaminicos','meds','Combinar productos puede duplicar ingredientes. Revisa con tu equipo qué necesitas y evita añadir suplementos a los ya indicados.','lleva las etiquetas de todos tus productos al control.'),
 ('vacunas','¿Cómo sé qué vacunas necesito?','vacunas|vacunacion','vaccine','Algunas vacunas protegen a mamá y al bebé durante el embarazo. La indicación depende del tipo de vacuna, la etapa y el programa local.','lleva tu carné para revisar qué corresponde y cuándo.'),
 ('alcohol','¿Es recomendable beber alcohol?','alcohol|cerveza|vino','alcohol','La opción más segura durante el embarazo es no beber alcohol. Si consumiste antes de saberlo, coméntalo sin culpa y busca apoyo si te cuesta dejarlo.','pide ayuda al equipo para planear alternativas sin alcohol.'),
 ('tabaco','¿Importa el humo de otras personas?','tabaco|fumar|humo cigarrillo','smoke','Sí. El humo ajeno también afecta al embarazo y al bebé. Dejar de fumar puede ser difícil; pedir acompañamiento mejora las posibilidades de lograrlo.','acuerden que casa y automóvil sean espacios sin humo.'),
 ('ejercicio','¿Puedo hacer actividad física?','ejercicio|caminar|actividad fisica','exercise','En muchos embarazos, moverse de forma moderada favorece el bienestar. Empieza gradualmente y adapta la actividad con tu equipo si tienes una condición médica.','una caminata cómoda puede ser una opción; evita golpes y caídas.'),
])
add('Cambios y molestias frecuentes', [
 ('nauseas','¿Qué puede ayudar con las náuseas leves?','nauseas|mareo comida','nausea','Comer porciones pequeñas y evitar olores desencadenantes puede ayudar. Los cambios hormonales influyen, pero no todas las molestias se deben al embarazo.','prueba comidas sencillas y sorbos frecuentes de agua.'),
 ('vomitos','¿Cuándo necesitan valoración los vómitos?','vomitos|vomitar mucho','nausea','Si no logras retener líquidos, orinas poco o te debilitas, necesitas valoración pronta. La deshidratación puede requerir tratamiento; no tienes que soportarlo sola.','explica desde cuándo vomitas y si puedes beber.'),
 ('estrenimiento','¿Cómo puedo prevenir el estreñimiento?','estrenimiento|ir al bano','common','La fibra, el agua y el movimiento suave pueden ayudar al intestino. Si persiste, consulta antes de tomar laxantes o dejar suplementos indicados.','añade legumbres y frutas a tus comidas habituales.'),
 ('calambres','¿Qué puedo saber sobre los calambres?','calambres|calambre nocturno','common','Pueden aparecer en las piernas durante el embarazo. El movimiento suave de tobillos ayuda; una pierna roja, caliente o hinchada necesita valoración, no asumir que es un calambre.','comenta cuándo aparecen y si afectan siempre al mismo lado.'),
 ('orina-escapes','¿Qué pasa si tengo escapes de orina?','escapes orina|incontinencia','common','Los músculos del suelo pélvico cambian durante el embarazo. Los escapes merecen atención y pueden mejorar con ejercicios orientados por un profesional.','pide que te enseñen la técnica en vez de practicar sin guía.'),
 ('cansancio','¿Por qué aumenta el cansancio?','cansancio|fatiga embarazo','sleep','Los cambios hormonales y las demandas del embarazo pueden aumentar el cansancio. Organiza descansos; si es intenso o afecta tus actividades, coméntalo para valorar otras causas.','acepta ayuda con tareas y reserva momentos para descansar.'),
 ('dormir','¿Cómo puedo dormir más cómoda?','dormir|sueno embarazo|posicion dormir','sleep','En el embarazo avanzado se recomienda iniciar el sueño de lado. Si despiertas boca arriba, vuelve a colocarte de lado sin culparte.','una almohada entre las rodillas puede mejorar tu comodidad.'),
 ('diabetes','¿Qué es la diabetes gestacional?','diabetes gestacional|glucosa embarazo','diabetes','Es una elevación de la glucosa que aparece durante el embarazo y puede no causar síntomas. Detectarla permite organizar alimentación, controles y, cuando corresponde, tratamiento.','pregunta cuándo te corresponde la prueba y cómo prepararte.'),
])
add('Señales de alarma', [
 ('sangrado','¿Qué hago ante sangrado abundante?','sangrado abundante|hemorragia','cdc','Busca atención inmediata. Durante el embarazo o después del parto, un sangrado importante puede indicar una complicación. No esperes a que la comida o el reposo lo resuelvan.','pide acompañamiento para acudir al servicio de urgencias.'),
 ('respirar','¿Qué hago si me cuesta respirar?','dificultad respirar|falta aire','cdc','La falta de aire marcada o el dolor de pecho requieren atención inmediata. No es posible identificar la causa por chat.','solicita ayuda de emergencia sin esperar a terminar la explicación.'),
 ('fiebre','¿Qué importancia tiene la fiebre?','fiebre|temperatura alta','cdc','Una temperatura de 38 grados o más durante el embarazo o posparto es una señal de alarma. Busca valoración inmediata.','informa la temperatura medida y otros cambios que notes.'),
 ('pedir-ayuda','¿Cómo comunico una urgencia?','pedir ayuda|urgencia|emergencia','cdc','Explica tus síntomas, cuándo comenzaron y si estás embarazada o en posparto. No necesitas conocer el diagnóstico para pedir atención.','di tu etapa y qué cambió; no esperes una respuesta de WhatsApp.'),
 ('preeclampsia','¿Qué es la preeclampsia?','preeclampsia','pressure','Es una complicación relacionada con presión alta que puede afectar órganos. Puede aparecer también después del nacimiento; los controles ayudan a detectarla.','pregunta por tu presión y el seguimiento que necesitas.'),
 ('vision','¿Por qué importan el dolor de cabeza intenso y la visión borrosa?','dolor cabeza vision|vision borrosa','pressure','Estos cambios pueden aparecer en complicaciones como la preeclampsia. Si están ocurriendo, busca atención inmediata; no confirmes el diagnóstico en casa.','pide acompañamiento e informa cuándo comenzaron los síntomas.'),
 ('movimientos','¿Qué hago si mi bebé se mueve menos?','menos movimientos|movimientos bebe','movement','Una disminución respecto a su patrón habitual requiere contacto inmediato con maternidad. No esperes hasta mañana ni uses un dispositivo casero para tranquilizarte.','describe cómo se movía habitualmente y qué cambio notaste.'),
 ('liquido','¿Qué hago si pierdo líquido por la vagina?','perdida liquido|romper fuente|romper aguas','labour','Contacta de inmediato con maternidad: puede ser líquido amniótico y necesita valoración. No esperes a tener contracciones.','recuerda la hora y el aspecto del líquido para explicarlo al equipo.'),
])
add('Preparación para el parto', [
 ('plan-parto','¿Para qué sirve un plan de parto?','plan parto|preparar parto','plan','Ayuda a comunicar tus preferencias y dudas. Puede cambiar por necesidades de salud, pero mereces explicaciones y participar en las decisiones.','conversa sobre acompañamiento, posiciones y alivio del dolor.'),
 ('acompanante','¿Puedo elegir acompañante?','acompanante|compania parto|acompanamiento parto','plan','Puedes conversar sobre la persona que deseas a tu lado y las posibilidades del servicio. El apoyo emocional puede ayudarte a sentir seguridad.','explica quién te brinda tranquilidad y qué apoyo necesitas.'),
 ('dolor-parto','¿Puedo preguntar por alivio del dolor en el parto?','alivio dolor parto|analgesia parto|epidural','plan','Sí. Revisa las opciones disponibles, sus beneficios y límites con el equipo. Tus preferencias pueden cambiar durante el proceso.','pregunta qué opciones ofrece tu centro y cuándo pueden utilizarse.'),
 ('decidir-parto','¿Qué pasa si el nacimiento no sigue mi plan?','cambiar plan parto|parto diferente','plan','A veces cambian las necesidades de mamá o del bebé. Eso no significa que hayas fallado; pide que te expliquen qué ocurre y las alternativas.','puedes preguntar por qué recomiendan una intervención.'),
 ('contracciones','¿Cómo suelen cambiar las contracciones de parto?','contracciones|inicio parto','labour','Las contracciones de parto suelen hacerse más regulares, largas e intensas. Si crees que comenzó, contacta a maternidad para recibir indicaciones según tu situación.','comenta su frecuencia y tus semanas de embarazo.'),
 ('prematuro','¿Y si creo que el parto empieza antes de tiempo?','parto prematuro|contracciones antes tiempo','labour','Si estás antes de las 37 semanas y sospechas trabajo de parto, contacta urgentemente con maternidad. No esperes al siguiente control.','informa tus semanas y si hay contracciones o pérdida de líquido.'),
 ('cesarea-apoyo','¿Cómo organizo apoyo después de una cesárea?','apoyo cesarea|recuperacion cesarea','cesarean','La cesárea es una cirugía y la recuperación necesita tiempo. Organiza ayuda con traslados y tareas, siguiendo las indicaciones del alta.','acuerda quién puede acompañarte y evitarte esfuerzos al volver a casa.'),
 ('piel-piel','¿Para qué sirve el contacto piel con piel?','piel con piel|primer contacto','early','Favorece el vínculo y puede ayudar al inicio de la lactancia cuando mamá y bebé están estables. El equipo orienta cómo hacerlo de forma segura.','pide ayuda para colocar al bebé y mantener su vía aérea libre.'),
])
add('Recuperación después del parto', [
 ('controles-posparto','¿Siguen siendo importantes mis controles después del parto?','controles posparto|recuperacion posparto|puerperio','early','Sí. Tu recuperación física y emocional también necesita seguimiento, además de los controles del bebé. Comunica cualquier cambio que te preocupe.','antes del alta, confirma tus citas y el contacto de tu servicio.'),
 ('puntos','¿Cómo cuido los puntos después del parto?','puntos parto|episiotomia|desgarro','postpartum','Sigue las instrucciones del alta, limpia con suavidad y seca sin frotar. Si aumenta el dolor, aparece mal olor o la herida se abre, solicita revisión.','pregunta cómo realizar tu higiene antes de volver a casa.'),
 ('loquios','¿Qué son los loquios?','loquios|sangrado posparto normal','postpartum','Es el sangrado y flujo de la recuperación uterina tras el nacimiento. Debe valorarse si aumenta mucho o se acompaña de malestar; no todo sangrado es normal.','si empapas una toalla en una hora, busca atención inmediata.'),
 ('piso-pelvico','¿Puedo pedir ayuda por escapes después del parto?','suelo pelvico|piso pelvico|escapes posparto','postpartum','Sí. Los escapes pueden relacionarse con cambios del suelo pélvico, y merecen atención. Una evaluación permite orientar ejercicios o fisioterapia.','comenta si ocurre al toser, moverte o hacer esfuerzo.'),
 ('anticoncepcion','¿Puedo embarazarme antes de que vuelva la menstruación?','anticoncepcion|embarazo sin menstruacion|planificacion familiar','postpartum','Sí, la ovulación puede regresar antes de la primera menstruación. Conversa sobre un método compatible con tu salud y lactancia.','incluye la anticoncepción entre tus preguntas antes del alta.'),
 ('herida-cesarea','¿Cómo cuido la herida de cesárea?','herida cesarea|cicatriz cesarea','cesarean','Mantén la herida limpia y seca según las indicaciones del equipo. Si aparece enrojecimiento creciente, secreción o dolor que empeora, solicita valoración.','revisa la herida con buena luz y pregunta cuándo será tu control.'),
 ('actividad-posparto','¿Cuándo retomo mis actividades después de una cesárea?','actividad cesarea|cargar peso cesarea','cesarean','La recuperación es gradual. Moverte suavemente puede ayudar, pero evita esfuerzos y consulta cuándo retomar conducción, ejercicio o cargas.','pide ayuda con las compras mientras recuperas movilidad.'),
 ('visitas','¿Cómo organizo ayuda en los primeros días?','ayuda casa|visitas posparto|organizar descanso','early','Tú también necesitas descanso y cuidados. Organiza apoyo práctico y comunica tus límites a las visitas.','pide a alguien que prepare comida o haga una tarea mientras descansas.'),
])
add('Lactancia y alimentación del bebé', [
 ('lactancia','¿Cómo busco apoyo con la lactancia?','lactancia|ayuda lactancia|amamantar','latch','Pide que observen una toma para revisar posición y agarre. Aprender puede tomar tiempo; no tienes que resolverlo todo sola.','explica qué te resulta difícil y solicita ayuda práctica.'),
 ('agarre','¿Qué favorece un buen agarre?','agarre|posicion amamantar','latch','El bebé necesita estar bien sostenido, cercano y alineado para tomar el pecho. Un profesional puede ayudarte a ajustar la postura y observar la deglución.','pide que revisen una toma completa contigo.'),
 ('suficiente-leche','¿Cómo sé si recibe suficiente leche?','suficiente leche|toma suficiente|poca leche','milk','Se valoran las tomas, los pañales y la evolución del peso; el llanto por sí solo no confirma falta de leche. Consulta pronto si tienes dudas.','anota tomas y pañales para mostrarlos en el control.'),
 ('produccion','¿Qué influye en la producción de leche?','produccion leche|aumentar leche','milk','La extracción efectiva y la frecuencia de las tomas influyen en la producción. Antes de usar productos para aumentarla, busca ayuda para revisar cómo se alimenta tu bebé.','solicita apoyo si no escuchas tragar o las tomas son difíciles.'),
 ('dolor-pezon','¿Debo aguantar dolor al amamantar?','dolor pezon|pezones lastimados','latch','No tienes que soportar dolor persistente. Puede ser necesario revisar el agarre u otras causas; pide ayuda para cuidarte y mantener una alimentación adecuada.','explica cuándo duele y si hay lesiones visibles.'),
 ('alimentacion-decision','¿Puedo recibir apoyo si uso fórmula o alimentación mixta?','alimentacion mixta|usar formula|no amamantar','early','Sí. Mereces apoyo respetuoso para alimentar a tu bebé y cuidar tu salud. El equipo puede revisar necesidades y enseñarte una preparación segura.','pregunta cómo organizar las tomas y seguir el crecimiento.'),
 ('preparar-formula','¿Cómo se prepara la fórmula en polvo con seguridad?','preparar formula|preparar biberon','formula','El polvo no es estéril. Lava manos, limpia y esteriliza el material; usa agua segura recién hervida aún a 70 grados o más, respetando las medidas del envase. Enfría antes de alimentar.','pide una demostración completa y nunca añadas polvo extra.'),
 ('sobras-formula','¿Puedo guardar lo que quedó en el biberón?','sobras biberon|guardar formula','formula','Desecha lo que queda después de una toma. La saliva y el tiempo favorecen la multiplicación de bacterias; preparar cada toma con higiene reduce riesgos.','prepara la cantidad indicada y no reutilices las sobras.'),
])
add('Cuidados del recién nacido', [
 ('sueno-bebe','¿Cómo organizo el descanso de mi bebé?','sueno bebe|rutina dormir bebe','baby_sleep','Los recién nacidos tienen ritmos de sueño distintos. Compararlos puede añadir presión; una rutina tranquila ayuda a reconocer sus necesidades.','por la noche, usa luz tenue y un ambiente calmado.'),
 ('dormir-seguro','¿Dónde debe dormir el bebé?','dormir seguro|cuna|sueno seguro','baby_sleep','Comparte la habitación, con el bebé en su propia superficie firme y plana para dormir, boca arriba y sin almohadas ni objetos sueltos.','prepara su cuna junto a tu cama antes del nacimiento.'),
 ('alarma-bebe','¿Qué cambios del bebé requieren ayuda urgente?','alarma bebe|bebe enfermo','baby_urgent','Dificultad para respirar, color azulado o dificultad para despertarlo requieren ayuda inmediata. No esperes a que aparezcan varios signos.','busca urgencias si notas uno de estos cambios.'),
 ('fiebre-bebe','¿Qué hago si un recién nacido tiene fiebre?','fiebre bebe|temperatura recien nacido','baby_urgent','En menores de tres meses, una temperatura de 38 grados o más necesita atención inmediata. No retrases la valoración para probar remedios.','informa la edad del bebé y la temperatura medida.'),
 ('ictericia','¿Qué significa que el bebé se vea amarillo?','ictericia|bebe amarillo','jaundice','Puede relacionarse con acumulación de bilirrubina y necesita valoración según la edad y evolución. No lo trates exponiéndolo al sol.','avisa al equipo si notas piel u ojos amarillos.'),
 ('ombligo','¿Cómo cuido el cordón umbilical?','cordon umbilical|ombligo bebe','bath','Mantén el área limpia y seca, siguiendo las indicaciones del servicio. Si se ensucia, limpia suavemente; no apliques remedios caseros.','consulta si hay mal olor, secreción o enrojecimiento alrededor.'),
 ('bano-bebe','¿Cómo hago seguro el baño del bebé?','banar bebe|bano recien nacido','bath','Prepara todo antes, comprueba que el agua esté tibia y sostén al bebé. Nunca lo dejes solo, ni por un momento.','si necesitas salir, lleva al bebé contigo envuelto en una toalla.'),
 ('llanto','¿Qué puedo hacer cuando llora mucho?','llanto|bebe llora','crying','Revisa hambre, pañal, temperatura y necesidad de contacto. Si te sientes desbordada, ponlo seguro en su cuna y pide relevo. Nunca lo sacudas.','habla suavemente y busca valoración si el llanto es inusual.'),
])
add('Bienestar emocional y apoyo', [
 ('ansiedad','¿Puedo hablar de ansiedad en mis controles?','ansiedad|preocupacion embarazo','mental','Sí. La salud emocional forma parte del cuidado prenatal. Si la preocupación afecta tu descanso o tu día, pedir apoyo puede ayudarte.','cuenta cuánto tiempo llevas así y qué tareas se dificultan.'),
 ('emociones','¿Es válido no sentirme feliz todo el tiempo?','emociones|no estoy feliz|sentimientos embarazo','mental','Puedes tener emociones mezcladas. No tienes que fingir bienestar; hablar con alguien de confianza y con tu equipo permite buscar el apoyo que necesitas.','di con tus propias palabras cómo te has sentido esta semana.'),
 ('tratamiento-mental','¿Puedo continuar atención de salud mental durante el embarazo?','salud mental tratamiento|psicoterapia embarazo','mental','Sí. Hay opciones de apoyo psicológico y tratamientos que se adaptan a cada situación. No suspendas medicación prescrita sin consultar.','coordina tu seguimiento de salud mental con el equipo prenatal.'),
 ('tristeza-posparto','¿Cuándo consultar por tristeza después del nacimiento?','tristeza posparto|depresion posparto','depression','Si la tristeza persiste, empeora o te cuesta afrontar el día, busca ayuda. La depresión posparto es tratable y no significa que seas una mala madre.','cuenta cómo duermes, comes y te sientes, sin minimizarlo.'),
 ('vinculo','¿Qué pasa si el vínculo con mi bebé no aparece enseguida?','vinculo bebe|no siento vinculo','depression','El vínculo no siempre se siente inmediato. Si esto te angustia o se acompaña de tristeza, puedes pedir ayuda sin culpa.','conversa con el equipo sobre cómo estás viviendo estos primeros días.'),
 ('pareja-apoyo','¿Cómo puede ayudar mi pareja o mi familia?','pareja apoyo|familia apoyo','depression','El apoyo práctico y escuchar sin juzgar pueden aliviar la carga. La atención profesional sigue siendo importante cuando hay malestar emocional persistente.','repartan tareas concretas para que puedas descansar y acudir a consulta.'),
 ('calma','¿Una actividad agradable puede ayudarme a sentirme mejor?','relajarme|bienestar emocional|sentirme mejor','mental','Reservar momentos agradables, conversar y mantener actividad adaptada puede apoyar tu bienestar. Estas medidas acompañan, pero no reemplazan, la atención si la necesitas.','elige una actividad breve que disfrutes y puedas realizar cómodamente.'),
 ('desborde','¿Qué hago si estoy agotada con el llanto?','agotada llanto|desbordada bebe','crying','Pedir relevo es una forma de cuidar. Si necesitas calmarte, deja al bebé seguro en su cuna y busca ayuda de una persona de confianza. Nunca lo sacudas.','acuerden quién puede acompañarte cuando te sientas sobrepasada.'),
])

for category, lessons in LESSONS.items():
    add(category, lessons)

BY_ID = {item['id']: item for item in FAQS}
CATEGORIES = list(dict.fromkeys(item['category'] for item in FAQS))
INTRO = dict(title='Hola, soy Nia', text='Soy Nia, tu asistente de inteligencia artificial para aprender sobre embarazo, nacimiento y cuidados después del parto. Elige una pregunta o escribe tu duda. Te explicaré una respuesta a la vez. Si necesitas una valoración personal, te ayudaré a contactar con tu equipo de salud.', source=None, urgent=False, refer=False)
UNKNOWN = dict(title='Vamos a consultarlo con tu equipo', text='Gracias por preguntar. No tengo una respuesta revisada y suficientemente precisa para esa consulta. Prefiero que la valore un profesional que conozca tu historia. Aquí tienes los contactos de tu equipo; pueden orientarte y, si hace falta, derivarte al especialista adecuado.', source=None, urgent=False, refer=True)
PERSONAL = dict(title='Tu consulta necesita atención personal', text='Entiendo que quieras una respuesta clara. Para valorar síntomas, interpretar exámenes o indicar un tratamiento hace falta conocer tu historia y, a veces, examinarte. No puedo hacerlo por este chat. Contacta con tu equipo de salud para una valoración. Si el malestar es intenso, empeora o aparece una señal de alarma, busca atención inmediata.', source=SOURCES['meds'], urgent=False, refer=True)
URGENT = dict(title='Busca atención inmediata', text='Si esto está ocurriendo ahora, solicita atención médica inmediata. No puedo valorar la causa por chat. No esperes la narración ni una respuesta de WhatsApp. Pide acompañamiento e informa qué cambió y desde cuándo.', source=SOURCES['cdc'], urgent=True, refer=True)
CRISIS = dict(title='No tienes que pasar por esto sola', text='Siento que estés pasando por este momento. Si piensas hacerte daño o hacer daño a tu bebé, busca ayuda de emergencia ahora y pide a una persona de confianza que se quede contigo. No esperes una respuesta de este chat o de WhatsApp. Mereces apoyo y atención inmediata.', source=SOURCES['depression'], urgent=True, refer=True)


def normalize(text):
    text = ''.join(c for c in unicodedata.normalize('NFKD', text.lower()) if not unicodedata.combining(c))
    return ' '.join(re.findall(r'\w+', text))


# The browser uses these same terms for suggestions. Only the server selects
# an answer, and it always checks the original message before an offered title.
STOP = set('que como cuando donde cual cuales por para de del la las el los un una unos unas y o en durante embarazo embarazada puedo puede me mi mis es son se al con sobre tengo saber quiero quisiera necesito ayuda informacion acerca mas hay hace hacer si muy hola nia favor explicame cuentame significa aprender entiendo porque duda dudas pregunta preguntas'.split())
SHORTHAND = {'q': 'que', 'k': 'que', 'ke': 'que', 'xq': 'porque', 'bb': 'bebe',
             'beba': 'bebe', 'bby': 'bebe', 'postparto': 'posparto',
             'preclamsia': 'preeclampsia', 'preclampsia': 'preeclampsia',
             'gestasional': 'gestacional', 'jestasional': 'gestacional',
             'sangrao': 'sangrado', 'sangrndo': 'sangrando', 'tngo': 'tengo',
             'sangrdo': 'sangrado', 'sangrndo': 'sangrando', 'muebe': 'mueve',
             'guagua': 'bebe', 'wawa': 'bebe', 'bebito': 'bebe', 'bebita': 'bebe',
             'x': 'por', 'cmo': 'como', 'xfa': 'porfa',
             'diabetis': 'diabetes', 'ecogrfia': 'ecografia', 'acidofolico': 'folato',
             'folicoo': 'folico', 'pataditas': 'patadas', 'patee': 'patea'}
EXTRA_TERMS = {
    'primer-control': ['primer control prenatal', 'primera consulta prenatal', 'primera visita', 'empezar controles', 'empezar control prenatal'],
    'ecografia': ['para que sirve la ecografia', 'ecografias', 'eco', 'ultrasonidos'],
    'fecha-parto': ['fecha de parto', 'cuantas semanas llevo', 'cuando nacera mi bebe'],
    'diabetes': ['azucar en la sangre durante el embarazo', 'azucar alta embarazo', 'diabetes del embarazo', 'diabetes'],
    'preeclampsia': ['pre eclampsia', 'presion alta en el embarazo', 'hipertension en el embarazo'],
    'ejercicio': ['deporte', 'ejercicios', 'puedo hacer deporte', 'salir a caminar'],
    'nauseas': ['aliviar nauseas', 'calmar nauseas', 'ganas de vomitar', 'nauseas matutinas'],
    'estrenimiento': ['evitar estrenimiento', 'estrenida'],
    'dormir': ['de que lado dormir', 'como debo dormir', 'dormir de lado'],
    'plan-parto': ['prepararme para el parto', 'preparacion parto'],
    'contracciones': ['como reconocer contracciones', 'como saber si estoy de parto', 'senales de parto'],
    'acompanante': ['quien puede acompanarme en el parto', 'ir acompanada al parto'],
    'lactancia': ['dar el pecho', 'dar de lactar', 'lactancia materna', 'como amamantar a mi bebe'],
    'agarre': ['buen agarre', 'agarre lactancia', 'como colocar al bebe al pecho'],
    'produccion': ['producir mas leche', 'como aumentar la produccion de leche materna', 'subir la leche'],
    'suficiente-leche': ['como saber si mi bebe toma suficiente leche', 'como saber si mi bebe se llena'],
    'dormir-seguro': ['como debe dormir mi bebe', 'posicion para dormir del bebe', 'sueno seguro del bebe'],
    'herida-cesarea': ['cuidar cicatriz de cesarea', 'cuidados de la herida de cesarea'],
    'ombligo': ['cuidar cordon umbilical', 'limpiar ombligo bebe', 'cuidar ombligo bebe'],
    'bano-bebe': ['como banar a mi recien nacido', 'banar a mi bebe'],
    'tristeza-posparto': ['depresion despues del parto', 'tristeza despues del parto'],
    'ansiedad': ['ansiedad en el embarazo', 'preocupaciones'],
    'pareja-apoyo': ['ayuda de mi pareja', 'apoyo familiar'],
    'pedir-ayuda': ['pedir ayuda medica'],
}
for ident, terms in EXTRA_TERMS.items():
    BY_ID[ident]['aliases'].extend(terms)
for ident, terms in PARAPHRASES.items():
    BY_ID[ident]['aliases'].extend(terms.split('|'))

STOP.update(FILLERS)
# Longest first so that "prueba de embarazo" and "prueba de glucosa"
# retain their subject. Replacements are search terms, never medical flags.
REWRITES = {}
for meaning, variants in EQUIVALENTS.items():
    for variant in variants.split('|'):
        words = normalize(variant).split()
        REWRITES.setdefault(words[0], []).append((words, meaning.split()))
for rules in REWRITES.values():
    rules.sort(key=lambda rule: -len(rule[0]))


def tokens(text):
    words = [SHORTHAND.get(w, w) for w in normalize(text).split()]
    terms = set()
    i = 0
    while i < len(words):
        for source, target in REWRITES.get(words[i], ()):
            if words[i:i+len(source)] == source:
                terms.update(target)
                i += len(source)
                break
        else:
            terms.add(words[i])
            i += 1
    return terms - STOP


INDEX = [(item, [terms for phrase in (item['title'], *item['aliases']) if (terms := tokens(phrase))])
         for item in FAQS]
CONTEXT_RULES = [
    dict(id=ident, required=anchor.split(), optional=optional.split())
    for ident, (anchors, optional) in CONTEXTS.items() for anchor in anchors.split('|')
]
# Only correct towards a known word, never a dose, a negation or an arbitrary
# closest sentence. Ambiguous spellings are left for the patient to clarify.
GUARD_WORDS = set('fiebre sangrando sangrado hemorragia respirar respiro pecho fuerte dolor cabeza borrosa mueve movimientos despierta retener liquido liquidos fuente pastillas dosis tomar tengo siento desmayo convulsiones falta cuesta hacerme lastimarme'.split())
GUARD_WORDS.update('sangre sangro patadas patea dolor intensa hinchazon repente ahogo respirar retengo fiebre'.split())
VOCABULARY = GUARD_WORDS | STOP | {
    word for item in FAQS for phrase in (item['title'], *item['aliases']) for word in normalize(phrase).split()
} | {word for rules in REWRITES.values() for source, target in rules for word in source + target}


def one_typo(a, b):
    """One missing, extra, substituted or transposed letter."""
    if len(a) > len(b):
        a, b = b, a
    if len(b) - len(a) > 1:
        return False
    i = next((i for i, ch in enumerate(a) if ch != b[i]), len(a))
    if len(a) < len(b):
        return a[i:] == b[i+1:]
    return a[i+1:] == b[i+1:] or (a[i:i+2] == b[i:i+2][::-1] and a[i+2:] == b[i+2:])


def correct_word(word):
    if word in SHORTHAND:
        return SHORTHAND[word]
    if word in VOCABULARY or len(word) < 5 or not word.isalpha():
        return word
    near = [v for v in VOCABULARY if len(v) >= 5 and one_typo(word, v)]
    return near[0] if len(near) == 1 else word


CRISIS_PATTERN = r'suicid|hacerme dano|matarme|morirme|no quiero vivir|lastimarme|danarme|danar (?:a )?mi bebe|lastimar (?:a )?mi bebe|hacer(?:le)? dano (?:a )?(?:mi |el )?bebe'
ALARM_PATTERN = (
    r'\b(?:sangro|sangra|sangre vaginal|manchando sangre|me ahogo|se ahoga|se atraganto|se puso morado|labios azules)\b|'
    r'(?:sale|saliendo|pierdo|perdi|botando|boto|expulso) (?:mucha |un poco de )?(?:sangre|agua por la vagina|liquido)|'
    r'(?:botando|boto|pierdo|perdi) agua|(?:no se mueve|no patea|menos activo|casi no se mueve)|'
    r'(?:se me|me) (?:hincharon|hincho) (?:las manos|la cara|una pierna)|'
    r'(?:dejo de |no (?:se |me )?|ya no |apenas )(?:patear|patea|da patadas|moverse|se mueve)|'
    r'(?:no se (?:ha )?movido|no he sentido (?:que )?(?:se mueva|mover)|no se (?:esta )?moviendo|ya no siento (?:que )?se muev)|'
    r'(?:no|apenas) (?:he )?(?:notado|sentido|noto|siento) (?:las |sus |los )?(?:patadas|movimientos)|'
    r'(?:no puedo|no logro) respirar|(?:me |le )?falta (?:el )?aire|se me nubla la vista|veo lucecitas|'
    r'no (?:he |lo he |la he )?(?:sentido|notado) (?:a |al )?(?:mi |el )?(?:bebe|movimiento|patada)|'
    r'(?:menos patadas|patea menos|ya no lo siento|ya no la siento|no lo siento moverse|no la siento moverse)|'
    r'(?:hincha|hincho|hinchazon|hinchada|hinchados).{0,25}(?:de repente|repentina|de golpe|cara|una pierna)|'
    r'(?:me pican|picazon|comezon).{0,30}(?:palmas|plantas|intensa)|'
    r'(?:rompi|rompio|revento) (?:la |las )?(?:fuente|aguas|bolsa)|'
    r'(?:no puedo|no logro) (?:mantener|retener|pasar) (?:ni |nada|alimentos|comida)|'
    r'fiebre|sangrando|sangrado|hemorrag|desmay|convuls|no (?:puedo |puede )?respir|falta (?:el )?aire|'
    r'(?:dificultad|cuesta) (?:para )?respir|(?:dolor|duele|presion) (?:en )?(?:el )?pecho|vision borrosa|'
    r'veo (?:borroso|luces|doble)|(?:dolor|duele).{0,25}(?:intenso|fuerte|insoportable|no se quita)|'
    r'(?:intenso|fuerte) dolor|no se mueve|mueve (?:mucho |cada vez )?menos|menos movimientos|'
    r'no (?:lo |la )?(?:siento|noto) (?:a |al )?(?:mi |el )?(?:bebe|movimientos|patadas)|dejo de moverse|'
    r'no (?:se )?despierta|no (?:puedo |logro )?retener (?:agua|liquidos)|'
    r'(?:pierdo|perdiendo|perdida de|sale) liquido|rompi (?:fuente|aguas)|'
    r'\b(?:38|39|40|41)(?: \d)? ?(?:grados|c)\b|bebe no (?:come|mama|toma|quiere comer|quiere mamar)'
)
PERSONAL_PATTERN = (
    r'\b(?:tengo(?! (?:una |varias )?(?:dudas?|preguntas?|que ir|que hacerme|que empezar|que cambiar el panal)\b)|siento|me duele|me salio|mi resultado|mi examen|diagnostico|dosis|miligramos|'
    r'recetame|recetar|cuantas pastillas|puedo tomar(?! (?:un |una )?(?:cafe|cafecito|cerveza|alcohol)(?: si estoy embarazada| en el embarazo| durante el embarazo)?$)|debo tomar|que tomo|que le doy|que medicamento|'
    r'me esta doliendo|estoy con dolor|me salieron|que pastilla|me recetaron|me mandaron|cuanto tomar|puedo tomarme|'
    r'cuanto le doy|darle medicamentos|me dieron|que puedo darle|puedo darle medicamentos|tiene dolor|mi presion es)\b|\d+\s*(?:mg|mcg|mmhg)'
)


def faq_response(text, selected_id=None):
    """Handle safety before either a typed match or a tapped completion."""
    normalized = normalize(text)
    corrected = ' '.join(correct_word(w) for w in normalized.split())
    for pattern, response in ((CRISIS_PATTERN, CRISIS), (ALARM_PATTERN, URGENT), (PERSONAL_PATTERN, PERSONAL)):
        if re.search(pattern, normalized) or re.search(pattern, corrected):
            return dict(response)
    if selected_id in BY_ID:
        return dict(BY_ID[selected_id])
    query = tokens(corrected)
    if not query:
        return dict(UNKNOWN)
    # Allow a single answer only when the whole query is explained. Extra
    # subjects, numbers, unknown words or negations can't be ignored by a hit.
    ids = {item['id'] for item, candidates in INDEX if query in candidates}
    if not ids:
        ids = {rule['id'] for rule in CONTEXT_RULES
               if set(rule['required']) <= query <= set(rule['required'] + rule['optional'])}
    if len(ids) == 1:
        return dict(BY_ID[ids.pop()])
    return dict(UNKNOWN)


def suggestion_data():
    """Only public question labels, keywords and safety patterns go to the search box."""
    return dict(questions=[{key: item[key] for key in ('id', 'title', 'aliases', 'category')} for item in FAQS],
                stop=sorted(STOP), shorthand=SHORTHAND, guards=sorted(GUARD_WORDS),
                rewrites=REWRITES, contexts=CONTEXT_RULES,
                alarms=[CRISIS_PATTERN, ALARM_PATTERN], personal=PERSONAL_PATTERN)


def narration_card(response):
    return dict(title=response['title'], text=response['text'], source_url=response.get('source'),
                source='Consultar fuente educativa' if response.get('source') else '')


def all_narrations():
    return [item['text'] for item in [INTRO, UNKNOWN, PERSONAL, URGENT, CRISIS, *FAQS]]
