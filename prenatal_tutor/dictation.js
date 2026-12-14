/* One tap, one question. The browser owns audio capture. Only text enters Nia. */
(function (root) {
  'use strict';

  const errors = {
    'not-allowed': 'Permite el micrófono en tu navegador o usa el dictado del teclado.',
    'service-not-allowed': 'Tu navegador no permite el dictado aquí. Prueba el micrófono del teclado.',
    'audio-capture': 'No pude acceder al micrófono. Comprueba si otra aplicación lo está usando.',
    'no-speech': 'No escuché la pregunta. Toca el micrófono para volver a intentarlo.',
    'network': 'El servicio de voz no se conectó. Revisa tu conexión o usa el dictado del teclado.',
    'language-not-supported': 'El dictado en español no está disponible aquí. Prueba el micrófono del teclado.',
    'aborted': 'El dictado se interrumpió. Puedes volver a intentarlo.',
  };

  function create(env, ui) {
    const Engine = env.SpeechRecognition || env.webkitSpeechRecognition;
    const supported = Boolean(Engine) && env.isSecureContext !== false;
    const languages = env.navigator?.languages || [env.navigator?.language];
    const spanish = languages.find(lang => /^es-[a-z]{2}$/i.test(lang)) || 'es-EC';
    let current = null;

    function release(session, abort) {
      current = null;
      env.clearTimeout(session.timer);
      env.clearTimeout(session.quiet);
      const engine = session.engine;
      engine.onspeechend = engine.onspeechstart = engine.onaudioend = null;
      engine.onresult = engine.onend = engine.onstart = engine.onnomatch = engine.onerror = null;
      if (abort) {
        try { engine.abort(); } catch { /* Already closed by the browser. */ }
      }
    }

    function cancel() {
      if (!current) return;
      const session = current;
      release(session, true);
      ui.idle(session.draft, 'Dictado cancelado.');
    }

    function fail(session, reason) {
      if (session !== current) return;
      release(session, true);
      ui.idle(session.draft, errors[reason] || 'No pude escuchar la pregunta. Prueba el dictado del teclado o escribe tu duda.', true);
    }

    function finish(session, abort = false) {
      if (session !== current) return;
      release(session, abort);
      const text = session.transcript;
      if (!text) return ui.idle(session.draft, errors['no-speech']);
      const combined = [session.draft.trim(), text].filter(Boolean).join(' ');
      if (combined.length > 500) {
        // Don't truncate away a possible warning at the end of a question.
        ui.idle(session.draft, 'La pregunta es muy larga. Prueba con una frase más corta.');
      } else {
        ui.idle(combined, '');
        ui.submit();
      }
    }

    function stop() {
      const session = current;
      if (!session || session.stopping || session.ended) return;
      session.stopping = true;
      ui.listening('finishing');
      env.clearTimeout(session.timer);
      env.clearTimeout(session.quiet);
      // Allow a last correction even on engines that never deliver "end".
      session.timer = env.setTimeout(() => finish(session, true), session.final ? 650 : 1800);
      try { session.engine.stop(); } catch { finish(session, true); }
    }

    function afterSilence(session, delay) {
      if (current !== session || session.stopping || session.ended) return;
      env.clearTimeout(session.quiet);
      session.quiet = env.setTimeout(() => {
        if (session === current) stop();
      }, delay);
    }

    function start(draft) {
      if (current || !supported) return;
      ui.silence();
      let engine;
      try { engine = new Engine(); } catch {
        ui.idle(draft, errors['service-not-allowed'], true);
        return;
      }
      const session = current = {engine, draft, transcript:'', final:false, stopping:false};
      engine.lang = spanish;
      engine.continuous = false;
      engine.interimResults = true;
      engine.maxAlternatives = 1;
      engine.onstart = () => {
        if (current !== session || session.stopping) return;
        ui.listening('listening');
        env.clearTimeout(session.timer);
        session.timer = env.setTimeout(() => {
          if (current === session) stop();
        }, 30000);
      };
      engine.onspeechstart = () => env.clearTimeout(session.quiet);
      engine.onspeechend = () => afterSilence(session, 650);
      engine.onaudioend = () => afterSilence(session, 350);
      engine.onresult = event => {
        if (current !== session) return;
        // Rebuild from the current list. Interim results replace earlier words.
        const results = Array.from(event.results);
        const pieces = [];
        for (const row of results) {
          const phrase = (row[0]?.transcript || '').replace(/\s+/g,' ').trim();
          // Some phones repeat the preceding final segment as a new interim one.
          if (phrase && phrase !== pieces.at(-1)) pieces.push(phrase);
        }
        session.transcript = pieces.join(' ');
        session.final = results.length > 0 && results.every(row => row.isFinal);
        ui.preview([draft.trim(), session.transcript].filter(Boolean).join(' '));
        if (session.ended && session.final) finish(session);
        else if (session.final) stop();
        else if (session.transcript) afterSilence(session, 1900);
      };
      engine.onerror = event => fail(session, event.error);
      engine.onnomatch = () => fail(session, 'no-speech');
      engine.onend = () => {
        if (current !== session || session.ended) return;
        if (session.final) return finish(session);
        session.ended = true;
        ui.listening('finishing');
        env.clearTimeout(session.timer);
        env.clearTimeout(session.quiet);
        // A few engines dispatch the corrected result just after "end".
        session.timer = env.setTimeout(() => finish(session), 400);
      };
      ui.listening('starting');
      session.timer = env.setTimeout(() => fail(session, 'audio-capture'), 20000);
      try { engine.start(); } catch (error) {
        fail(session, ['NotAllowedError','SecurityError'].includes(error.name) ? 'not-allowed' : 'audio-capture');
      }
    }
    return {supported, start, cancel, stop, get active() { return current !== null; }};
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = {create};
  else root.NiaDictation = {create};
})(typeof window !== 'undefined' ? window : globalThis);
