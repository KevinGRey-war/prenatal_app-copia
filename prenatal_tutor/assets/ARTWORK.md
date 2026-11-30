# Nia: continuidad con el juego materno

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
