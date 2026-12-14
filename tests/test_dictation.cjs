// Exercise the actual search UI and dictation controller without accessing a microphone.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const data = JSON.parse(fs.readFileSync(0, 'utf8'));
const nodes = {}, handlers = {}, timers = new Map(), events = [];
let serial = 0, speaking = true, mic, permissionError = false;
class Engine {
  constructor() { mic = this; }
  start() {
    assert.equal(speaking, false, 'Nia must stop speaking first');
    if (permissionError) throw Object.assign(new Error(), {name:'NotAllowedError'});
    this.onstart();
  }
  stop() { this.stopped = true; }
  abort() { this.aborted = true; }
  say(text, final = false) {
    const row = Object.assign([{transcript:text}], {isFinal:final});
    this.onresult({results:[row]});
  }
}
function element() {
  return {value:'', dataset:{}, classList:{toggle(){}}, append(){}, replaceChildren(){}, setAttribute(){},
    querySelector:() => node('submit'), focus(){ this.onfocus?.(); this.focused = true; }};
}
const node = id => nodes[id] ??= element();
const listen = (type, cb) => {handlers[type] = cb;};
const document = {getElementById:node, createElement:element, querySelector:node, addEventListener:listen};
const window = {
  NiaDictation:require('../prenatal_tutor/dictation.js'), webkitSpeechRecognition:Engine,
  addEventListener:listen, navigator:{languages:['en-US','es-EC']},
  setTimeout(fn,delay){timers.set(++serial,{fn,delay});return serial;}, clearTimeout(id){timers.delete(id);}
};
vm.runInNewContext(fs.readFileSync('prenatal_tutor/advice.js','utf8'),
  {document,window,NiaSuggestions:require('../prenatal_tutor/suggestions.js')});
const init = () => window.NiaAdvice.init(data, value => events.push(value),
  () => {speaking = !speaking;}, () => {speaking = false;});
const tap = () => node('nia-mic').onclick();
const input = node('nia-query');
const submit = () => node('nia-form').onsubmit({preventDefault(){}});
const status = () => node('nia-voice-status').textContent;
const runTimer = () => {
  const [id,{fn}] = [...timers].sort((a,b) => a[1].delay-b[1].delay)[0];
  timers.delete(id);
  fn();
};
init();
assert.equal(mic, undefined, 'no automatic listening on arrival');
tap();
assert.equal(mic.lang,'es-EC');
assert.equal(mic.continuous,false);
assert.equal(input.readOnly,true);
mic.say('cuándo');
submit();
assert.equal(events.length,0);
mic.say('¿Cuándo se sienten las pataditas?', true);
assert.equal(mic.stopped,true);
assert.equal(events.length,0,'wait until the mic has closed');
const end = mic.onend;
end(); end();
assert.equal(events.length,1);
assert.equal(events[0].action,'ask');
assert.equal(events[0].voice,true);
assert.equal(events[0].id,undefined);
assert.equal(events[0].question,'¿Cuándo se sienten las pataditas?');
assert.equal(input.value,'');
assert(input.readOnly);
tap();
assert.equal(events.length,1);
init();

tap();
mic.say('mi guagua ya no patea');
assert.equal(node('nia-hint').dataset.kind,'urgent');
tap(); // explicit stop still accepts a final result
mic.say('Mi guagua ya no patea.',true);
mic.onend();
assert.equal(events[1].question,'Mi guagua ya no patea.');

init();
input.value = 'ácido';
tap();
mic.say('fólico',true);
mic.onend();
assert.equal(events[2].question,'ácido fólico');
assert.equal(events[2].voice,true);

init();
input.value = 'borrador';
for (const reason of ['not-allowed','no-speech','audio-capture','network','language-not-supported']) {
  tap();mic.say('algo');mic.onerror({error:reason});
  assert.equal(input.value,'borrador');
  assert(!input.readOnly && !node('submit').disabled);
  assert(status().length > 10);
}
permissionError = true;
tap();
assert.match(status(),/Permite/);
assert(!node('nia-keyboard').hidden);
node('nia-keyboard').onclick();
input.value='dictado';input.oninput();
handlers.pagehide();
assert.equal(input.value,'borrador');
assert.equal(timers.size,0);
permissionError = false;
for (const cancel of [() => node('nia-cancel').onclick(), () => handlers.keydown({key:'Escape'}),
                      () => {document.hidden = true;handlers.visibilitychange();document.hidden = false;},
                      handlers.pagehide, init]) {
  tap();
  mic.say('provisional');
  const staleResult = mic.onresult, staleEnd = mic.onend;
  cancel();
  assert(mic.aborted);
  staleResult({results:[]}); staleEnd();
  assert.equal(input.value,'borrador');
  assert.equal(events.length,3);
  assert.equal(timers.size,0);
}
input.value = '';
tap();
mic.say('a'.repeat(501),true);mic.onend();
assert.match(status(),/larga/);
tap();
runTimer();runTimer();
assert(mic.aborted);
assert.equal(timers.size,0);
assert.equal(events.length,3);
tap();
node('nia-team').onclick();
assert(mic.aborted);
assert.equal(events[3].action,'contacts');

delete window.webkitSpeechRecognition;
window.SpeechRecognition = Engine;
init();tap();mic.say('¿Qué es el calostro?',true);runTimer();
assert.equal(events[4].question,'¿Qué es el calostro?');
init();tap();mic.say('¿Qué es el calostro?');
mic.onspeechend();runTimer();assert(mic.stopped);
mic.onend();runTimer();
assert.equal(events[5].question,'¿Qué es el calostro?','interim-only mobile result');
init();tap();mic.say('cuándo');
mic.onend();mic.say('¿Cuándo tengo mi primer control?',true);
assert.equal(events[6].question,'¿Cuándo tengo mi primer control?');
init();tap();
const phrase = text => Object.assign([{transcript:text}],{isFinal:false});
mic.onresult({results:[phrase('Cómo'),phrase('Cómo'),phrase('alimentarme')]});
runTimer();runTimer();
assert.equal(events[7].question,'Cómo alimentarme');
init();tap();mic.onend();runTimer();
assert.equal(events.length,8);
assert.match(status(),/No escuché/);
delete window.SpeechRecognition;
init();tap();
assert(input.focused);
assert.match(status(),/teclado/);
input.value = 'Pregunta dictada con el teclado';
input.oninput();runTimer();
assert.equal(events[8].question, 'Pregunta dictada con el teclado');
assert.equal(events[8].voice,true);
init();tap();input.value='Cancelar';input.oninput();node('nia-cancel').onclick();
assert.equal(timers.size,0);
input.value='Pregunta escrita';input.oninput();
assert.equal(timers.size,0,'typing must never start auto-send');
submit();
assert.equal(events.length,10);
assert.equal(events[9].voice,undefined);
assert.equal(timers.size,0);
console.log('Dictation and keyboard fallback passed');
