/* UI only. The clinical routing and every answer live in nia_knowledge.py. */
window.NiaAdvice = (() => {
  const el = id => document.getElementById(id);
  const input = el('nia-query'), browse = el('nia-browse');
  const library = el('nia-library'), suggestions = el('nia-suggestions');
  const hint = el('nia-hint');
  const panel = document.querySelector('.panel');
  const title = input.placeholder;

  let dictation = null, cancelKeyboard = null;
  function cancelVoice() { dictation?.cancel(); cancelKeyboard?.(); }
  window.addEventListener('pagehide', cancelVoice);
  document.addEventListener('visibilitychange', () => { if (document.hidden) cancelVoice(); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') cancelVoice(); });

  function init(data, send, toggleVoice, silence, prime, reply, changeVoice=toggleVoice) {
    cancelVoice();
    dictation = null;
    cancelKeyboard = null;
    panel.classList.toggle('welcome', Boolean(data));
    panel.classList.toggle('voice-reply', Boolean(reply));
    el('nia-home').hidden = !data;
    el('nia-nav').hidden = !data && !reply;
    el('nia-again').hidden = el('nia-heard').hidden = !reply;
    el('nia-urgent').hidden = !reply?.urgent;
    el('nia-heard').textContent = reply ? 'Escuché «' + reply.question + '»' : '';
    el('nia-again').onclick = () => send({action:'again'});
    el('nia-back').onclick = () => { cancelVoice(); send({action:'menu'}); };
    el('nia-team').onclick = () => { cancelVoice(); send({action:'contacts'}); };
    document.querySelector('.nia-scenery').hidden = false;
    el('nia-listen').hidden = false;
    el('nia-listen').onclick = () => { cancelVoice(); changeVoice(); };
    el('avatar').onclick = () => { cancelVoice(); toggleVoice(); };
    if (!data) return;

    const predict = NiaSuggestions.create(data);
    const topics = [...new Set(data.questions.map(q => q.category))];
    const voice = el('nia-voice'), mic = el('nia-mic'), cancel = el('nia-cancel');
    const voiceStatus = el('nia-voice-status'), micLabel = el('nia-mic-label');
    const keyboard = el('nia-keyboard');
    const submit = el('nia-form').querySelector('button[type="submit"]');
    let keyboardDraft = null, keyboardTimer, pending = false;
    const quiet = () => {
      if (silence) silence();
      else if (el('nia-listen').dataset.playing === 'true') toggleVoice();
    };
    function instructions() {
      if (!dictation?.supported) return 'Toca «Dictar con el teclado» y usa su micrófono. Te responderé al terminar.';
      return input.value.trim()
        ? 'Al terminar, enviaré el texto y tu dictado juntos. El navegador puede procesar tu voz en línea.'
        : 'Habla y haz una pausa. Te responderé al terminar. El navegador puede procesar tu voz en línea.';
    }
    function preview(text) {
      input.value = text;
      input.scrollLeft = input.scrollWidth;
      render();
    }
    function voiceMode(mode, message) {
      const active = mode !== 'idle';
      voice.dataset.mode = mode;
      keyboard.hidden = true;
      cancel.hidden = !active || mode === 'sending';
      input.readOnly = active && mode !== 'keyboard';
      submit.disabled = browse.disabled = active;
      suggestions.inert = active;
      input.placeholder = active ? 'Tu voz aparecerá aquí' : title;
      mic.disabled = ['finishing','starting','sending','keyboard'].includes(mode);
      micLabel.textContent = active ? ({
        starting:'Conectando…', listening:'Terminar', finishing:'Procesando…',
        sending:'Preparando respuesta…', keyboard:'Dictado del teclado'
      })[mode] : dictation?.supported ? 'Preguntar por voz' : 'Dictar con el teclado';
      voiceStatus.textContent = active ? ({
        starting:'Permite el acceso al micrófono si se solicita.',
        listening:'Te escucho. Haz una pausa cuando termines.',
        finishing:'Estoy leyendo tu pregunta.',
        sending:'Enseguida te respondo.',
        keyboard:'Usa el micrófono del teclado. Enviaré la pregunta tras 3 segundos sin cambios.'
      })[mode] : message || instructions();
    }
    dictation = window.NiaDictation?.create(window, {
      silence:() => { quiet(); prime?.(); }, preview, listening:voiceMode, submit:() => ask(null, true),
      idle(text, message, offerKeyboard) {
        preview(text);
        voiceMode('idle', message);
        keyboard.hidden = !offerKeyboard;
      }
    });
    voice.hidden = false;
    voiceMode('idle');
    cancelKeyboard = () => {
      if (keyboardDraft === null) return;
      window.clearTimeout(keyboardTimer);
      preview(keyboardDraft);
      keyboardDraft = null;
      voiceMode('idle', 'Dictado cancelado.');
    };
    keyboard.onclick = () => {
      quiet();
      prime?.();
      keyboardDraft = input.value;
      voiceMode('keyboard');
      input.focus();
    };
    mic.onclick = () => {
      if (pending || mic.disabled) return;
      if (!dictation?.supported) return keyboard.onclick();
      if (dictation.active) {
        dictation.stop();
      } else {
        render();
        dictation.start(input.value);
      }
    };
    cancel.onclick = () => { cancelVoice(); mic.focus(); };
    function ask(item, spoken = false) {
      if (dictation?.active || pending || keyboardDraft !== null) return;
      const question = input.value.trim();
      if (!question && !item) {
        input.focus();
        hint.textContent = 'Escribe una duda o elige una opción';
        return;
      }
      if (spoken) {
        pending = true;
        voiceMode('sending');
        input.blur?.();
        send({action:'ask', question, voice:true});
        input.value = '';
        return;
      }
      send({action:'ask', question, id:item?.id});
      input.value = '';
      voiceMode('idle');
      render();
    }
    function option(item) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'nia-question';
      const label = document.createElement('span');
      label.textContent = item.title;
      button.append(label);
      button.onclick = () => ask(item);
      return button;
    }
    function render() {
      const current = predict(input.value);
      library.hidden = true;
      suggestions.hidden = false;
      browse.setAttribute('aria-expanded', 'false');
      browse.textContent = 'Ver temas';
      const headings = {
        featured:'Para ti · ' + data.stage,
        matches:'¿Te refieres a…?',
        none:'No encuentro una pregunta parecida',
        personal:'Tu consulta puede necesitar una valoración',
        urgent:'Busca atención inmediata si te ocurre ahora'
      };
      hint.textContent = headings[current.kind];
      hint.dataset.kind = current.kind;
      suggestions.replaceChildren(...current.items.map(option));
      if (!current.items.length) {
        const message = document.createElement('p');
        message.className = 'nia-tip';
        message.textContent = current.kind === 'urgent' ?
          'No esperes una respuesta por chat o WhatsApp.' :
          'Puedes reformular tu duda o pulsar Preguntar para recibir orientación y contactar con tu equipo de salud.';
        suggestions.append(message);
      }
    }
    library.replaceChildren();
    for (const topic of topics) {
      const group = document.createElement('details');
      group.name = 'questions';
      const summary = document.createElement('summary');
      summary.textContent = topic;
      group.append(summary, ...data.questions.filter(q => q.category === topic).map(option));
      library.append(group);
    }
    browse.onclick = () => {
      if (!library.hidden) return render();
      hint.textContent = data.questions.length + ' preguntas · ' + topics.length + ' temas';
      hint.dataset.kind = 'library';
      browse.textContent = 'Volver';
      browse.setAttribute('aria-expanded', 'true');
      suggestions.hidden = true;
      library.hidden = false;
    };
    input.onfocus = () => { if (!dictation?.active && keyboardDraft === null) quiet(); };
    input.oninput = input.oncompositionend = event => {
      if (keyboardDraft !== null) {
        window.clearTimeout(keyboardTimer);
        if (!event?.isComposing && input.value.trim() && input.value !== keyboardDraft) {
          keyboardTimer = window.setTimeout(() => {
            keyboardDraft = null;
            ask(null, true);
          }, 3000);
        }
      } else voiceStatus.textContent = instructions();
      render();
    };
    el('nia-form').onsubmit = event => { event.preventDefault(); ask(); };
    // Suggestions are real buttons. Enter in the search field submits the
    // user's own words, never a completion they haven't selected.
    input.onkeydown = event => {
      if (event.key === 'ArrowDown' && !suggestions.hidden && suggestions.querySelector('button')) {
        event.preventDefault();
        suggestions.querySelector('button').focus();
      }
    };
    suggestions.onkeydown = event => {
      const row = event.target.closest('button');
      if (!row) return;
      if (event.key === 'ArrowUp' || event.key === 'ArrowDown' || event.key === 'Escape') {
        event.preventDefault();
        const target = event.key === 'ArrowDown' ? row.nextElementSibling || row :
          event.key === 'ArrowUp' ? row.previousElementSibling || input : input;
        target.focus();
      }
    };
    render();
  }
  function describe(card) {
    const [text, sample] = card.text.split(' Por ejemplo: ');
    el('text').textContent = text;
    el('nia-practice').hidden = !sample;
    el('nia-example').textContent = sample ? sample[0].toUpperCase() + sample.slice(1) : '';
  }
  function playing(enabled) {
    el('nia-listen').dataset.playing = String(enabled);
    el('avatar').setAttribute('aria-label', enabled ? 'Detener esta explicación' : 'Repetir esta explicación');
  }
  return {init, describe, playing};
})();
