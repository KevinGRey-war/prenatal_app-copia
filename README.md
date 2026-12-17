## Voz de Nia

La narración se inicia activada. Para leer sin audio, desactiva **Voz de Nia** antes de entrar o pulsa **Silenciar a Nia** en el menú o en una explicación. La elección dura toda la sesión y se puede cambiar en cualquier momento. La música, los efectos del juego y el micrófono se controlan por separado.

En el test y en **Reconoce la señal**, la recomendación aparece por escrito al verificar la respuesta. Puedes pulsar **Continuar** aunque Nia esté hablando. En **Cuidar una vida** puedes elegir la siguiente tarjeta mientras suena la explicación anterior. El juego sigue requiriendo las cinco acciones adecuadas y mantiene la misma puntuación.

**Detener audio** interrumpe solo la explicación actual. **Escuchar** la reproduce desde el principio. Puedes elegir la velocidad de las actividades entre 1×, 1,25× y 1,5×. En las guías y los repasos puedes avanzar con **Siguiente paso**. En los cierres también puedes **Omitir repaso** sin cambiar el resultado.

## Contactar a un profesional

Desde el menú puedes abrir el directorio sin hacer una consulta a Nia. También está disponible en la pantalla de Nia, en sus respuestas, al terminar las actividades, en el progreso y en el ranking. En el ranking aparece desplegado. Cada enlace abre el canal configurado del profesional. La aplicación no adjunta la consulta ni los resultados y la paciente decide si envía un mensaje. Ante una urgencia, busca atención inmediata sin esperar una respuesta por WhatsApp.

La aplicación incluye los MP3 en `voice_assets`. Para actualizar los textos educativos, instala `piper-tts==1.9.2`, `lameenc==1.9.0` y NumPy en el entorno de desarrollo. Descarga el [modelo de Piper y su configuración](https://huggingface.co/rhasspy/piper-voices/tree/main/es/es_ES/sharvard/medium) en la misma carpeta y ejecuta `python scripts/build_nia_voice.py ruta/es_ES-sharvard-medium.onnx`. El generador omite los archivos ya actualizados. El servidor en producción sirve los MP3 y el navegador puede usar una voz local de respaldo.

Las grabaciones usan [Piper Sharvard medium](https://huggingface.co/rhasspy/piper-voices/blob/main/es/es_ES/sharvard/medium/MODEL_CARD), locutora 1, con ajustes de tono, ritmo y pausas. Créditos del [corpus Sharvard](https://datashare.ed.ac.uk/handle/10283/574) bajo [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) a [Vincent Aubanel, María Luisa García Lecumberri y Martin Cooke](https://pubmed.ncbi.nlm.nih.gov/24863133/).

## Pregúntale a Nia · diciembre de 2026

El apartado de asesoría incluye 170 preguntas en 21 temas. Abarca las primeras dudas sobre el embarazo, los controles, el parto, el posparto, la lactancia, el cuidado del recién nacido y el inicio de la alimentación complementaria. Cada explicación tiene audio, ejemplo y fuente educativa. Nia utiliza una biblioteca local. Ante una consulta personal, ambigua o sin cobertura, ofrece contacto con el equipo de salud. Las señales de alarma reconocidas tienen prioridad.

La pantalla comienza con Nia de cuerpo entero, el buscador y tres preguntas de la etapa seleccionada. «Ver temas» abre el catálogo completo. Mientras se escribe, el navegador propone hasta tres preguntas por palabras, prefijos, abreviaturas y variantes ortográficas. La sugerencia se elige con un toque o con las flechas y Enter. Al enviar una consulta se revisa el texto original aunque se haya elegido una sugerencia. Este reconocimiento tiene límites y no identifica todas las situaciones clínicas.

Las preguntas escritas abren una ventana con Nia, su explicación hablada y el ejemplo destacado. Las preguntas por voz se responden en la misma pantalla para conservar el audio activado al tocar el micrófono. Los contactos del equipo de salud se abren sin esperar a la voz. Las consultas sin coincidencia clara muestran también los enlaces para pedir orientación. WhatsApp solo se abre cuando la paciente elige un contacto y no se envía la consulta automáticamente.

En «Preguntar por voz», el micrófono se activa solo al tocar el botón y dar permiso. Nia deja de hablar mientras escucha. Al terminar la frase, se envía una sola consulta con el borrador y el dictado. Si el navegador termina sin marcar el texto como definitivo, se espera una última corrección y se utiliza la transcripción disponible. Comprueba la frase que aparece junto a «Escuché». Puedes tocar «Hacer otra pregunta» para repetirla. «Cancelar» restaura el borrador. Al salir o cambiar de pestaña se cancela la escucha.

El dictado usa el [reconocimiento de voz del navegador](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition) en español. Puede requerir conexión y procesar la voz en línea. La aplicación recibe el texto y no guarda grabaciones de pacientes. Si el navegador no admite el reconocimiento, toca «Dictar con el teclado» y usa el micrófono de tu teclado si está disponible. Ese modo envía la pregunta tras tres segundos sin cambios. La escritura normal conserva el envío manual. Si el navegador bloquea la reproducción automática, toca la ilustración de Nia en la respuesta o elige leer sin voz.

La consulta conserva hasta seis intercambios en la sesión y los elimina al salir. No genera participaciones, resultados de ranking ni informes clínicos. Al abandonar el apartado se desmonta el reproductor.

`nia_knowledge.py` reúne las respuestas y revisa los avisos de seguridad antes de buscar coincidencias. Añade las nuevas fichas en `nia_lessons.py` y genera su voz con `scripts/build_nia_voice.py`. En `nia_language.py` se mantienen las expresiones equivalentes, los ejemplos de preguntas y las palabras de contexto que pueden variar según el tema. El servidor y el buscador usan las mismas reglas. «¿Desde qué semana se mueve mi bebé?» y «¿Cuándo empiezo a sentir las pataditas?» llevan a la misma explicación. «Mi bebé dejó de moverse» activa el aviso de atención inmediata.

# Vida Nueva - Cuidado Prenatal Inteligente

## Probar la aplicación en línea

**[Abrir prenatal_app-copia](https://prenatal-app-copia.streamlit.app/)**

Enlace público para compartir y probar la aplicación desde computadora o celular, sin una cuenta de GitHub o Streamlit. Desplegado el 1 de diciembre de 2026 desde `KevinGRey-war/prenatal_app-copia`, rama `main`, archivo `app.py`, con Python 3.13. El proyecto y el despliegue originales se conservan por separado.

El recorrido actual es nombre / acceso profesional → etapa → menú de Puntos clave, Actividades y Asesoría. Las actividades se eligen libremente. La publicación de pruebas usa registros separados mediante `RANKING_DB_PATH`; sin configurar almacenamiento remoto pueden perderse si se recrea el servidor. Los cambios confirmados en `main` se actualizan en este despliegue.

## Menú por etapas · diciembre de 2026

- **Revisión del audio (9 de diciembre):** menú con las ilustraciones aprobadas de mamá y Nia, movimiento suave y control de pausa, colores del inicio y del juego. Las imágenes cambian con la etapa; se respetan las preferencias de movimiento reducido.
- **Guías visuales:** 15 mapas breves (tres por etapa) y una pestaña de señales de alarma que distingue qué observar, por qué importa, qué hacer y cómo comunicarlo. Fuentes CDC/OMS revisadas. No se presenta el puntaje educativo como riesgo clínico.
- **Seguimiento mejorado:** progreso por etapa y actividad, sin contar repeticiones como actividades distintas. El profesional ve el último intento completado de cada actividad, errores reales, correcciones y ejemplos, con exportación del plan de refuerzo. El historial completo se conserva.
- **Puntos clave:** tres tarjetas ilustradas por etapa, con ejemplos y fuentes OMS/CDC. Se conserva preparación para el parto; posparto se presenta como **Posparto y lactancia**.
- **Actividades:** test educativo original (10 preguntas), Cuidar una vida (el juego ilustrado de decisiones) y Reconoce la señal (8 escenas para distinguir una alarma de un cuidado cotidiano). Cada actividad usa la etapa elegida.
- **Retroalimentación:** se conserva la voz automática y Nia al cierre. Solo se repasan errores reales; el avance se habilita al terminar la explicación. Se incluyen 64 nuevas grabaciones españolas. Si el navegador bloquea el audio permite reintentarlo; no simula que terminó.
- **Asesoría:** conversación de preguntas frecuentes con respuestas editoriales y fuentes, sin diagnósticos ni respuestas clínicas generadas. Incluye los tres contactos de WhatsApp indicados por el responsable del proyecto; abrirlos no envía mensajes.
- **Profesionales:** acceso protegido, historial por actividad y etapa, iniciadas/completadas, porcentaje, aciertos, errores, respuestas y exportación CSV. Cada sesión de paciente tiene un identificador independiente del nombre. Volver a ingresar genera otro identificador: no es una cuenta clínica ni una identidad verificada.

Se conservan los porcentajes aprobados: menos del 70 % alto; 70 % a menos del 90 % leve; 90–100 % sin riesgo **educativo**. En el test equivalen a 0–6, 7–8 y 9–10 aciertos. Las guías leídas no reciben puntaje. El ranking histórico conserva 50 % test y 50 % Cuidar una vida; Reconoce la señal tiene un resultado independiente y no cambia ese cálculo. Las actividades pueden completarse en cualquier orden; para el resultado del recorrido deben corresponder a la misma etapa. El ranking histórico de mejores resultados sigue agrupando por nombre, a diferencia del nuevo registro detallado por sesión.

### Registro persistente para la revisión

El historial nuevo funciona localmente desde el primer uso. Para conservarlo entre reinicios de Streamlit Cloud:

1. Ejecuta [migrations/portal_participations.sql](migrations/portal_participations.sql) en el proyecto Supabase del centro. La tabla tiene RLS y no permite acceso público ni de usuarios anónimos.
2. Configura `SUPABASE_URL` y `SUPABASE_SERVICE_ROLE_KEY` únicamente en los secretos del servidor. No incluyas la clave en GitHub ni en componentes del navegador.
3. Entra como profesional y utiliza **Contacto y almacenamiento → Reintentar sincronización**. Comprueba el historial tras un reinicio antes de usarlo como evidencia definitiva.

Cada participación tiene un ID y se sincroniza de forma idempotente. Si falla la conexión, queda localmente pendiente; el panel permite reintentar o exportar. Sin esas credenciales no se afirma que exista persistencia remota. Los reportes históricos del test y el ranking anterior siguen usando su almacenamiento existente.

Si una actividad termina mientras se está enviando su registro de inicio, la finalización permanece pendiente hasta sincronizar su contenido actualizado. Una subida anterior nunca marca como enviado un resultado que aún no llegó al servidor.

Los contactos iniciales están en [professional_contacts.json](professional_contacts.json). El administrador puede editar la lista; esos cambios locales pueden conservarse de forma duradera mediante `PROFESSIONAL_CONTACTS_JSON` en los secretos. No se guardan las conversaciones de Nia en los reportes.

### Validación de esta ampliación

**Puntos clave con voz (10 de diciembre):** cada etapa tiene cinco módulos. Nia
presenta una explicación, una acción y un ejemplo, uno por uno, con grabaciones
en español. El siguiente módulo se habilita únicamente al finalizar los tres
audios; abrir una tarjeta no registra el módulo como escuchado. Volver al menú o
consultar señales de alarma sigue disponible durante la narración. La selección
de sección desmonta la voz anterior para evitar explicaciones simultáneas. Las
instrucciones urgentes permanecen visibles sin esperar al audio. El recorrido
educativo no asigna un riesgo clínico ni modifica los puntajes del test o juego.

La ampliación incluye náuseas e hidratación, molestias urinarias, exámenes,
actividad y descanso, contracciones y pérdida de líquido, preparación del regreso
a casa, primeras horas tras el nacimiento, bienestar emocional y cuidado del
recién nacido. Las fuentes de OMS, CDC y NHS están enlazadas en cada módulo.
El selector de alarmas reúne señales de la etapa y situaciones compartidas,
incluidas fiebre, desmayo, dolor intenso y necesidad de ayuda emocional urgente.
No pretende cubrir todas las complicaciones ni sustituir la valoración médica.

El menú conserva las ilustraciones originales, reducidas a 56 px de ancho en
escritorio y 44 px en móvil. Cada tarjeta y su botón forman un módulo con
separación propia; se corrige el margen negativo del contenedor de Markdown de
Streamlit para impedir que se toquen. Verificado a 390 px y en escritorio.

Ejecuta `python -m unittest discover -s tests -p "test_*.py"` y las pruebas Node de `tests/test_tutor.cjs`, `test_test_music.cjs`, `test_motion.cjs`, `test_gestures.cjs` y `test_surface.cjs`. Las pruebas cubren las tres actividades, navegación libre, etapas, voz bloqueante, errores reales, porcentajes, acceso profesional, exportación, duplicados y reintentos de sincronización simulados. La conexión real a Supabase requiere la configuración anterior.

La revisión del 9 de diciembre contrasta el audio `necesidades.ogg` con el menú por etapa, las tres actividades, orientación y contactos, y el seguimiento profesional. Se conservan los umbrales porcentuales confirmados posteriormente por el usuario; las cifras de errores sugeridas en el audio no sustituyen esa decisión. Se verificaron menú y guías a 390 px y en escritorio, sin desbordamiento horizontal ni texto recortado en las tarjetas.

Aplicación educativa en Streamlit con preguntas por trimestre, retroalimentación inmediata, ranking local y panel administrativo protegido.

## Ejecutar localmente

1. Crea y activa un entorno virtual de Python.
2. Instala las dependencias con `pip install -r requirements.txt`.
3. En Windows, ejecuta `run_app.bat`. El acceso administrativo usa el secreto
   `ADMIN_PASSWORD` cuando existe o el verificador seguro de respaldo.

La aplicación se abre en `http://127.0.0.1:8501`.

## Panel administrativo

El botón **Entrar al panel administrativo** aparece en la pantalla inicial y abre
la verificación en la misma pestaña. Después de validar la contraseña, el panel
permite consultar registros, revisar el ranking y descargar reportes en Excel,
CSV compatible con Excel y PDF. El panel usa la variable o secreto
`ADMIN_PASSWORD` cuando está configurada.

Para un despliegue en Streamlit, configura `ADMIN_PASSWORD` como secreto del servicio. No guardes contraseñas, bases de datos de participantes ni claves de Supabase en GitHub.

Puedes usar `.streamlit/secrets.toml.example` como guía de configuración, reemplazando todos los valores de ejemplo en el administrador de secretos del despliegue.

Mientras el secreto del despliegue no exista, el panel utiliza un verificador PBKDF2 de respaldo sin almacenar la contraseña original. Al configurar `ADMIN_PASSWORD`, el secreto de Streamlit reemplaza automáticamente ese acceso de respaldo.


## Historial de cambios anteriores

Las secciones siguientes documentan revisiones anteriores. El menú, las métricas y el flujo vigentes se describen arriba; las referencias antiguas a recorridos obligatorios o intervalos por número de errores no se aplican a la versión actual.

### Ampliación de la encuesta en prenatal_app-copia

El inicio solicita únicamente el nombre de la persona. Después se abre un menú con dos tarjetas: Test de conocimientos sobre gestación y Cuidar una vida, paso a paso. La selección de etapa aparece al entrar al test; al volver al menú se conserva el nombre y cada nuevo test reinicia su puntaje y respuestas. Al seleccionar una respuesta y pulsar **VERIFICAR**, se marca la respuesta y se reproduce la corrección automáticamente, sin recuadro de explicación escrito; **CONTINUAR** avanza sin leer la siguiente pregunta; al terminar reproduce el repaso final. Al finalizar, todos los errores quedan desplegados con explicación y ejemplo, junto al repaso hablado completo.

El juego de `gestation_game/` recorre cinco etapas con eventos obstétricos: sangrado durante el embarazo, cefalea con visión borrosa, disminución de movimientos fetales, dificultad respiratoria con dolor torácico y sangrado posparto. No contiene un segundo cuestionario: se toca o arrastra una de nueve tarjetas hacia mamá. En cada etapa hay cinco acciones adecuadas y cuatro inadecuadas, con explicación automática por voz y repaso final. Los alimentos/bebidas se contextualizan como distracciones que no sustituyen la atención médica. Las señales no son exclusivas de la etapa donde aparecen. La ilustración muestra a mamá durante la gestación y con el bebé en brazos al finalizar, sin asociar complicaciones a culpa ni a puntajes. Las fuentes clínicas están enlazadas en el juego. Se mantienen pausa, música, teclado, persistencia, reinicio y los intervalos educativos: 0–4 errores sin riesgo educativo, 5–10 leve y 11 o más alto. El test independiente conserva su interfaz y preguntas.


Para comprobar también la lógica JavaScript del juego, instala Node.js y ejecuta las mismas pruebas Python; sin Node se omite esa prueba de desarrollo. El despliegue del juego no necesita Node ni servicios externos.

Se conserva el diseño original de la encuesta: logo, fondo, tarjetas, colores de respuesta, indicadores y navegación. El selector incorpora **Preparación para el parto** y **Posparto**, con diez preguntas cada uno, además de los tres trimestres originales. El nombre visible pasa a Cuidado Materno Infantil.

Cada error incluye explicación hablada y un ejemplo. Al terminar, se ofrece el repaso hablado de las diez preguntas y tarjetas desplegables con respuestas y ejemplos. Los audios MP3 en español están incluidos en `voice_assets/`; se insertan directamente en el reproductor para evitar fallos de la ruta `/media/` y no necesitan un servicio externo de voz. La voz se reproduce automáticamente al verificar, sin reproductor ni controles visibles; no se narran preguntas al iniciar o avanzar.

Las categorías aprobadas para el aprendizaje son 0–6 aciertos: riesgo educativo alto; 7–8: leve; 9–10: sin riesgo educativo. No son categorías clínicas ni descartan problemas de salud.

Validación: `python -m unittest discover -s tests -v`. Las pruebas comprueban conservación exacta de estilos y preguntas originales, cinco etapas, diez preguntas en cada sección nueva, explicaciones con ejemplos y audios completos.

La generación actual se explica en «Voz de Nia». El generador de Windows queda como referencia histórica.

Esta ampliación se publica únicamente en `KevinGRey-war/prenatal_app-copia`. No modifica el repositorio ni el despliegue originales.


## Puntaje conjunto y nueva identidad visual

El menú y el juego usan la paleta de la pantalla de inicio y emblemas propios. Los personajes y alimentos ilustrados están en `gestation_game/assets/`, generados con la herramienta integrada ImageGen (procedencia y especificaciones en `ARTWORK.md`). Se conserva la transparencia y se animan mediante CSS; no se requieren servicios de generación durante el uso.

El ranking conjunto local guarda el mejor test (hasta 50 puntos) y la mejor precisión del juego (hasta 50 puntos). La precisión del juego es `100 × aciertos / elecciones realizadas`. Solo entran al ranking quienes completan ambas actividades; los resultados parciales se muestran al participante. Se incorporan los resultados locales anteriores del test sin borrarlos. El total no sustituye las categorías educativas: test 0–6 alto, 7–8 leve, 9–10 sin riesgo; juego 0–4 errores sin riesgo, 5–10 leve, 11+ alto. La tabla conjunta reside en la misma base SQLite; no se sincroniza con Supabase. Como el sistema existente, identifica al participante por nombre, por lo que personas con el mismo nombre comparten registro.

Al finalizar el juego se envía el historial al servidor, que comprueba etapas, duplicados y finalización y recalcula el puntaje. Las explicaciones de todos los errores se incluyen en el repaso visual y hablado. El test conserva sus preguntas, formato y audio automático originales.

### Recorrido obligatorio

Nombre → menú → test de 10 preguntas de la etapa elegida → repaso del test con voz → «CONTINUAR AL JUEGO» → cinco etapas del juego → repaso de errores con voz y ranking conjunto. La segunda tarjeta queda bloqueada hasta completar el test. El ranking no se presenta antes de terminar el juego. El resultado del recorrido actual se distingue del mejor resultado histórico del ranking. Cambiar de participante o iniciar otro test restablece el progreso del juego para evitar mezclar personas o intentos.

Ilustraciones maternas: `gestation_game/assets/maternal-stages-v3.png`; prompt y procedencia en `MATERNAL_ARTWORK.md`. Verificación de esta versión: 15 pruebas automatizadas, recorrido completo en navegador, clic/arrastre/teclado, repaso de cinco errores y puntaje conjunto; vista móvil de 390 píxeles sin desbordamiento horizontal.

## Test y juego complementarios
El menú distingue «Aprende y evalúa» y «Practica jugando», con contraste de colores, animación suave y adaptación móvil. Cada test mantiene diez preguntas: siete del banco original de la etapa seleccionada y tres obligatorias de eventos obstétricos (el evento de esa etapa, comunicación de síntomas y acompañamiento). `obstetric_questions.py` comparte los casos de `obstetric_learning.py`; una prueba comprueba que situación, respuesta y explicación coinciden con el juego. El banco original no se modifica. Antes de comenzar se ofrece una introducción breve con fuente clínica; se conserva la voz automática de corrección y repaso, con grabaciones incluidas para todas las nuevas respuestas. El juego continúa separado, sin cuestionario interno, después del test.

Verificación de esta revisión: 17 pruebas únicas aprobadas (suite de 16 más prueba de correspondencia añadida); audios completos, cuota 7+3, recorrido y puntajes. Menú revisado a 1280 y 390 píxeles, sin desbordamiento horizontal en móvil.


## Recorrido y presentación

Se restauraron los colores, botones, fondo y presentación del repaso del test anteriores al 22 de noviembre. Se conserva la corrección de contraste del encabezado desplegable. No se muestran las tarjetas ni el avatar añadidos ese día.

El flujo sigue siendo nombre → test → repaso → juego → repaso → ranking conjunto. La voz es automática y el avance permanece bloqueado hasta que termine. Los cambios visuales no alteran las preguntas, reglas educativas ni puntajes.

Validación: `python -m unittest discover -s tests -p "test_*.py"` y `node tests/test_tutor.cjs`.

## Ajuste del juego para escritorio y música del test

El tablero de escritorio usa dos columnas (animación y nueve tarjetas) y adapta su altura al espacio de la ventana; la distribución móvil anterior se conserva. Los encabezados de las tarjetas siguen disponibles mediante sus etiquetas accesibles. Las reglas educativas se consultan desde «Aprender sobre esta etapa» y las fuentes permanecen desplegables. En ventanas de muy poca altura o con ampliación del navegador puede ser necesario desplazarse para conservar la legibilidad.

El juego explica «Por qué» y «Ponlo en práctica» para cada acción, manteniendo la búsqueda de atención como prioridad. Sus iconos y logo materno utilizan ilustraciones SVG propias, con colores cálidos y trazos redondeados. Las preguntas del test no se cambian.

El test incorpora la melodía original «Jardín de vida», con preferencia independiente para silenciarla y pausa automática durante la retroalimentación. Si el navegador bloquea el sonido automático, aparece «Activar música».

Verificación de esta revisión: 19 pruebas Python y pruebas JavaScript de narración y música aprobadas. La revisión visual de escritorio y celular está pendiente: la apertura del navegador de pruebas quedó bloqueada por el límite de uso del sistema de aprobación automática. No se ha confirmado visualmente la ausencia de desplazamiento en esta revisión.

## Avatar del repaso conjunto final

Nia aparece únicamente después de completar el test y el juego, antes del ranking. Es un avatar femenino ilustrado de cuerpo completo, identificado como asistente de inteligencia artificial. El repaso usa las respuestas registradas: pregunta, elección, respuesta correcta, explicación y ejemplo del test; después, decisiones inadecuadas del juego. Si no hay errores, reconoce los aciertos sin inventar fallos.

La boca y los brazos acompañan los eventos de inicio, pausa y fin de la narración; los movimientos son ilustrativos y no constituyen sincronización fonética. Hay gestos suaves, parpadeo y respeto por la preferencia de movimiento reducido. La voz se inicia automáticamente y el ranking sigue bloqueado hasta terminar. La presentación del test y el tablero del juego permanecen iguales.

Verificación: 22 pruebas Python y pruebas JavaScript de narración y música aprobadas. La evaluación visual de la fluidez en el navegador sigue pendiente por el bloqueo de uso informado anteriormente.

## Repaso animado superpuesto (27 de noviembre)

Este comportamiento reemplaza las listas y desplegables de repaso descritos anteriormente. Al finalizar el test, Nia explica únicamente las respuestas incorrectas, una por una, con corrección, motivo y ejemplo. Después del juego, repasa los errores registrados en ambas actividades. Si no existen errores, ofrece una felicitación breve. El personaje ilustrado conserva los gestos de brazos y boca ligados al estado de la narración; no es sincronización fonética exacta.

El panel aparece sobre la pantalla y se retira al finalizar la narración. El avance permanece bloqueado hasta recibir la finalización de todas las explicaciones. Los puntajes y preguntas no cambian. Si el navegador bloquea el audio, aparece la opción de activarlo; no se simula una narración completada.

Verificado con 25 pruebas Python, la prueba JavaScript de narración secuencial y una vista aislada con datos ficticios en escritorio y 390 × 844. Las explicaciones de señales de alarma enlazan a CDC. Las capturas locales de la revisión están en `.test-data/repaso-animado.jpg` y `.test-data/repaso-movil.jpg` (no se publican datos de prueba).
