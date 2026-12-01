# Nia: continuidad con el juego materno

## Gestos naturales, versión 3 · 30 de noviembre de 2026

El usuario aprobó implementar los bocetos de gestos y pausas. La nueva base transparente `nia-natural-v3.png` se generó con ImageGen integrado usando Nia v2 y la lámina aprobada como referencias. El PNG original se copia sin editar sus píxeles; el prompt final se conserva en `nia-natural-v3.prompt.txt`.

`nia_rig.svg` es la fuente de la escena, incluida directamente en `index.html`. Desde la corrección del 30 de noviembre, `surface_motion.js` anima el PNG completo sobre una malla continua con vértices compartidos. Los brazos se doblan sin recortes independientes y la falda queda fuera de la zona de deformación. Se moderaron los giros para conservar el contorno de los codos. `natural_motion.css` interpola los gestos con aceleración y frenado suaves, añade respiración sutil y parpadeo, y conserva una postura estable con movimiento reducido. Si WebGL no está disponible o se pierde, permanece visible la ilustración completa; la narración y su avance siguen funcionando.

`gesture_motion.js` elige reposo, bienvenida, explicación, pasos/ejemplos, comparación, acompañamiento, pausa y cierre según el texto narrado. Las consonantes con labios cerrados y las pausas muy breves no reinician los brazos; los silencios prolongados y los eventos de pausa/error sí los llevan al descanso. Los labios siguen el control de voz de v2 y el texto educativo permanece igual. El controlador de gestos no completa actividades ni modifica puntos, riesgo o ranking. La sincronización fonética sigue siendo aproximada.

Verificación: pruebas de continuidad de la malla, contorno inmóvil de la falda, posiciones intermedias, respaldo gráfico, intención de gestos, silencios, consonantes, movimiento reducido, liberación de eventos y bloqueo del avance. Revisión visual de las ocho posturas, codos ampliados y encuadre en escritorio y móvil; narración real con boca cerrada en pausas y avance habilitado al terminar. Las vistas de inspección se guardan solo en `.test-data/`, fuera del flujo de pacientes.

## Nia hablando, versión 2 · 29 de noviembre de 2026

`nia-speaking-v2.png` es la nueva ilustración aprobada, generada con ImageGen integrado. Se conserva completa y sin modificaciones raster. El prompt final está en `nia-speaking-v2.prompt.txt`. Los bocetos de boca y gestos sirven de referencia; la narración mantiene su texto y las reglas de avance.

El SVG presenta el cuerpo completo en escritorio y encuadra de cintura hacia arriba en móvil. Separa el brazo con una máscara y dibuja tres aperturas expresivas sobre la boca cerrada. `speech_motion.js` detecta actividad y silencios del audio con Web Audio; para la voz del navegador utiliza eventos de palabras y, si no existen, tiempos aproximados por palabra. Las frases se separan en pausas naturales. Los labios y el brazo descansan en silencios, pausa, interrupción, error y fin de voz. No es sincronización fonética exacta. Se conserva el modo de movimiento reducido.

Las ilustraciones no requieren un servicio externo durante su uso. El repaso continúa mostrando una sola respuesta a la vez y no habilita el avance hasta terminar toda la narración.

## Versión anterior conservada

`nia-maternal-v1.png` es una ilustración RGBA creada con la herramienta integrada de generación de imágenes. Referencia visual: `gestation_game/assets/maternal-stages-v3.png`. El original generado se conserva fuera del repositorio. La copia del proyecto contiene el recurso completo; no depende de servicios externos para mostrarlo.

La ilustración mantiene el cabello ondulado castaño, los tonos de piel cálidos, el vestido morado y el acabado pintado del personaje del juego. Nia continúa identificada como asistente de IA. No representa a una profesional clínica ni cambia las recomendaciones educativas.

El SVG de `index.html` separa el brazo de presentación mediante una máscara. CSS anima ese brazo, la respiración, el parpadeo y la boca. Los gestos de explicación dependen de la clase `talking`, activada por los eventos reales de reproducción de voz. Los movimientos de boca son una animación expresiva, no sincronización fonética. Se respeta `prefers-reduced-motion`.

## Prompt usado (herramienta integrada)

Use case: illustration-story. Create ONE full-body character asset for an animated educational assistant, on a truly transparent background. The input is a STYLE AND CHARACTER reference only: match exactly the friendly hand-painted storybook treatment, adult Latina woman with warm medium tan skin, large brown eyes, long wavy chestnut hair, gold hoop earrings, textured plum/mauve dress with short puff sleeves, embroidered square neckline, softly shaded pleated mid-calf skirt, brown flat shoes. Depict the SAME woman as the provided mother in a calm explanation pose, face front-facing with a small CLOSED-LIP warm smile, eyes open, body almost front-facing. No pregnant-belly illustration, no fetus, no baby, no equipment or medical costume. Her left arm (on viewer's right) extends gently outward from the short sleeve, elbow bent, with palm facing upwards presenting the explanation. That forearm and hand must be clearly separated from torso with transparent space so it can be rigged for animation. Her other arm rests naturally near her waist. Full body from hair to soles, no cropping, ample 10% transparent margins. Single character only, high-quality polished 2D hand-painted game art with rich but soft shading, same proportions and sophisticated softness as reference, not flat vector, not 3D. No text, no logos, no border, no drop shadow backdrop, no visible checkerboard, no background glow. Intended use: rig with gentle arm and mouth movements in a prenatal education app.
