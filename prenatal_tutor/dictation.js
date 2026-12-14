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
      const engine = session.engine;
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
      ui.idle(session.draft, errors[reason] || 'No pude escuchar la pregunta. Prueba el dictado del teclado o escribe tu duda.');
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
      } else if (!session.final || session.draft.trim()) {
        ui.idle(combined, 'Revisa el texto y toca la flecha para preguntar.');
      } else {
        ui.idle(text, '');
        ui.submit();
      }
    }

    function stop() {
      const session = current;
      if (!session || session.stopping) return;
      session.stopping = true;
      ui.listening('finishing');
      env.clearTimeout(session.timer);
      // Some mobile engines fail to fire end after stop. Never submit partial speech.
      session.timer = env.setTimeout(() => finish(session, true), 4000);
      try { session.engine.stop(); } catch { finish(session, true); }
    }

    function start(draft) {
      if (current || !supported) return;
      ui.silence();
      let engine;
      try { engine = new Engine(); } catch {
        ui.idle(draft, errors['service-not-allowed']);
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
      engine.onresult = event => {
        if (current !== session) return;
        // Rebuild from the current list. Interim results replace earlier words.
        const results = Array.from(event.results);
        session.transcript = results.map(row => row[0]?.transcript || '').join(' ').replace(/\s+/g,' ').trim();
        session.final = results.length > 0 && results.every(row => row.isFinal);
        ui.preview([draft.trim(), session.transcript].filter(Boolean).join(' '));
        if (session.final) stop();
      };
      engine.onerror = event => fail(session, event.error);
      engine.onnomatch = () => fail(session, 'no-speech');
      engine.onend = () => finish(session);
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
