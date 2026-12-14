/* UI only. The clinical routing and every answer live in nia_knowledge.py. */
window.NiaAdvice = (() => {
  const el = id => document.getElementById(id);
  const input = el('nia-query'), browse = el('nia-browse');
  const library = el('nia-library'), suggestions = el('nia-suggestions');
  const hint = el('nia-hint');
  const panel = document.querySelector('.panel');

  let dictation = null;
  function cancelVoice() { dictation?.cancel(); }
  window.addEventListener('pagehide', cancelVoice);
  document.addEventListener('visibilitychange', () => { if (document.hidden) cancelVoice(); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') cancelVoice(); });

  function init(data, send, toggleVoice, silence) {
    cancelVoice();
    dictation = null;
    panel.classList.toggle('welcome', Boolean(data));
    el('nia-home').hidden = el('nia-nav').hidden = !data;
    document.querySelector('.nia-scenery').hidden = false;
    el('nia-listen').hidden = false;
    el('nia-listen').onclick = el('avatar').onclick = () => { cancelVoice(); toggleVoice(); };
    if (!data) return;

    const predict = NiaSuggestions.create(data);
    const topics = [...new Set(data.questions.map(q => q.category))];
    const voice = el('nia-voice'), mic = el('nia-mic'), cancel = el('nia-cancel');
    const voiceStatus = el('nia-voice-status'), micLabel = el('nia-mic-label');
    const submit = el('nia-form').querySelector('button[type="submit"]');
    const title = input.placeholder;
    const quiet = () => {
      if (silence) silence();
      else if (el('nia-listen').dataset.playing === 'true') toggleVoice();
    };
    function instructions() {
      if (!dictation?.supported) return 'Usa el micrófono del teclado y toca la flecha para enviar.';
      return input.value.trim()
        ? 'Revisa el dictado antes de enviar. El navegador puede procesar tu voz en línea.'
        : 'Al terminar, se enviará tu pregunta a Nia. El navegador puede procesar tu voz en línea.';
    }
    function preview(text) {
      input.value = text;
      input.scrollLeft = input.scrollWidth;
      render();
    }
    function voiceMode(mode, message) {
      const active = mode !== 'idle';
      voice.dataset.mode = mode;
      cancel.hidden = !active;
      input.readOnly = submit.disabled = browse.disabled = active;
      suggestions.inert = active;
      input.placeholder = active ? 'Tu voz aparecerá aquí' : title;
      mic.disabled = mode === 'finishing' || mode === 'starting';
      micLabel.textContent = active ? ({
        starting:'Conectando…', listening:'Terminar', finishing:'Procesando…'
      })[mode] : dictation?.supported ? 'Preguntar por voz' : 'Dictar con el teclado';
      voiceStatus.textContent = active ? ({
        starting:'Permite el acceso al micrófono si se solicita.',
        listening:'Te escucho. Haz una pausa cuando termines.',
        finishing:'Estoy leyendo tu pregunta.'
      })[mode] : message || instructions();
    }
    dictation = window.NiaDictation?.create(window, {
      silence:quiet, preview, listening:voiceMode, submit:() => ask(),
      idle(text, message) { preview(text); voiceMode('idle', message); }
    });
    voice.hidden = false;
    voiceMode('idle');
    mic.onclick = () => {
      if (!dictation?.supported) {
        quiet();
        input.focus();
        voiceStatus.textContent = instructions();
      } else if (dictation.active) {
        dictation.stop();
      } else {
        render();
        dictation.start(input.value);
      }
    };
    cancel.onclick = () => { cancelVoice(); mic.focus(); };
    function ask(item) {
      if (dictation?.active) return;
      const question = input.value.trim();
      if (!question && !item) {
        input.focus();
        hint.textContent = 'Escribe una duda o elige una opción';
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
    input.onfocus = () => { if (!dictation?.active) quiet(); };
    input.oninput = () => {
      voiceStatus.textContent = instructions();
      render();
    };
    el('nia-form').onsubmit = event => { event.preventDefault(); ask(); };
    el('nia-back').onclick = () => { cancelVoice(); send({action:'menu'}); };
    el('nia-team').onclick = () => { cancelVoice(); send({action:'contacts'}); };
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
    el('nia-listen-label').textContent = enabled ? 'Silenciar' : 'Escuchar';
    el('nia-listen').dataset.playing = String(enabled);
    el('avatar').setAttribute('aria-label', enabled ? 'Silenciar a Nia' : 'Escuchar a Nia');
  }
  return {init, describe, playing};
})();
