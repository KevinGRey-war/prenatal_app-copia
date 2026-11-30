const {strict:assert}=require('assert'),vm=require('vm'),fs=require('fs');
const nodes={},messages=[],listeners={},utterances=[],timers=new Map(),frames=new Map();let serial=0,time=0;
const node=id=>nodes[id]??={textContent:'',dataset:{},style:{setProperty(){}},classList:{values:new Set(),add(value){this.values.add(value);},remove(value){this.values.delete(value);},toggle(value,enabled){if(enabled)this.values.add(value);else this.values.delete(value);}},getBoundingClientRect:()=>({height:500})};
const parent={postMessage:m=>messages.push(m)};
const context={parent,document:{getElementById:node,querySelector:()=>node('panel'),documentElement:{scrollHeight:500}},
  window:{parent,addEventListener:(type,fn)=>listeners[type]=fn,performance:{now:()=>time},requestAnimationFrame:fn=>{frames.set(++serial,fn);return serial;},cancelAnimationFrame:id=>frames.delete(id)},Audio:class{},SpeechSynthesisUtterance:class{constructor(text){this.text=text;}},
  setTimeout:fn=>{timers.set(++serial,fn);return serial;},clearTimeout:id=>timers.delete(id),
  ResizeObserver:class{observe(){}},speechSynthesis:{cancel(){},getVoices:()=>[],speak:u=>utterances.push(u)}};
context.window.speechSynthesis=context.speechSynthesis;
context.NiaMotion=require('../prenatal_tutor/speech_motion.js');
const gestures=require('../prenatal_tutor/gesture_motion.js');
context.NiaGestures={...gestures,create:avatar=>gestures.create(avatar,context.window)};
const realMotion=context.NiaMotion;
context.NiaMotion={...realMotion,create:(avatar,env,gestures)=>realMotion.create(avatar,context.window,gestures)};
vm.createContext(context);vm.runInContext(fs.readFileSync('prenatal_tutor/tutor.js','utf8'),context);
const render=()=>listeners.message({source:parent,data:{type:'streamlit:render',args:{token:'attempt',cards:[{title:'Uno',text:'Primera explicación.'},{title:'Dos',text:'Segunda explicación.'}]}}});
const completed=()=>messages.filter(m=>m.type==='streamlit:setComponentValue');
render();assert.equal(nodes.title.textContent,'Uno');assert.equal(completed().length,0);
utterances.at(-1).onstart();time+=75;for(const [id,fn] of [...frames]){frames.delete(id);fn();}assert(nodes.avatar.classList.values.has('talking'));
utterances.at(-1).onpause();assert(!nodes.avatar.classList.values.has('talking'));
assert.equal(nodes.avatar.dataset.gesture,'pause');
utterances.at(-1).onresume();time+=75;for(const [id,fn] of [...frames]){frames.delete(id);fn();}assert(nodes.avatar.classList.values.has('talking'));
utterances.at(-1).onerror();assert(!nodes.avatar.classList.values.has('talking'));assert.equal(completed().length,0);assert.match(nodes.status.textContent,/bloqueado/);
assert.equal(nodes.avatar.dataset.gesture,'idle');
nodes.avatar.onclick();utterances.at(-1).onend();assert.equal(nodes.title.textContent,'Dos');assert.equal(completed().length,0);
render();assert.equal(nodes.title.textContent,'Dos');
utterances.at(-1).onend();assert.equal(completed().length,1);assert.equal(completed()[0].value.completed,2);
assert.equal(nodes.avatar.dataset.gesture,'close');
render();assert.equal(completed().length,1);
listeners.message({source:parent,data:{type:'streamlit:render',args:{token:'pauses',cards:[{title:'Pausas',text:'Hola, aprendemos juntas. Vamos paso a paso.'}]}}});
const first=utterances.at(-1);assert.equal(first.text,'Hola,');first.onstart();first.onend();
assert(!nodes.avatar.classList.values.has('talking'));assert.equal(completed().length,1);assert.equal(timers.size,1);
const flush=()=>{for(const [id,fn] of [...timers]){timers.delete(id);fn();}};
flush();assert.equal(utterances.at(-1).text,'aprendemos juntas.');utterances.at(-1).onend();
assert.equal(completed().length,1);flush();utterances.at(-1).onend();assert.equal(completed().length,2);
listeners.pagehide();first.onend();assert.equal(timers.size,0);assert(!nodes.avatar.classList.values.has('talking'));
console.log('Tutor: sequential narration, silent clause pauses, stale callbacks, error retry and completion gating passed');
