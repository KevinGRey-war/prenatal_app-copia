const {strict:assert}=require('assert');
const {create,intentFor,POSES}=require('../prenatal_tutor/gesture_motion.js');
const {create:createSpeech}=require('../prenatal_tutor/speech_motion.js');
let time=0,change,removed=false,id=0;const frames=new Map();
const avatar={dataset:{},style:{values:{},setProperty(key,value){this.values[key]=value;}},classList:{toggle(){}}};
const env={performance:{now:()=>time},matchMedia:()=>({matches:false,addEventListener:(_,fn)=>{change=fn;},removeEventListener:()=>{removed=true;}}),requestAnimationFrame:fn=>{frames.set(++id,fn);return id;},cancelAnimationFrame:key=>frames.delete(key)};
const gestures=create(avatar,env),speech=createSpeech(avatar,env,gestures);
assert.equal(avatar.dataset.gesture,'idle');
const expectations=[['Hola, soy Nia','welcome'],['Vamos a repasarlo juntas','support'],['Elegiste esperar, pero podemos buscar ayuda','compare'],['Por ejemplo, puedes decir','steps'],['La explicación de esta idea','explain'],['Gracias por completar las actividades','close']];
for(const [text,expected] of expectations)assert.equal(intentFor(text),expected);
for(const name of Object.keys(POSES).filter(n=>!['idle','pause'].includes(n))){
  gestures.setIntent(name);gestures.voice(true,time);assert.equal(avatar.dataset.gesture,name);
  time+=80;gestures.voice(false,time);assert.equal(avatar.dataset.gesture,name,'Tiny silence should hold the gesture');
  time+=300;gestures.voice(false,time);assert.equal(avatar.dataset.gesture,'pause');
}
gestures.setIntent('explain');speech.speech('Mamá aprende');
assert.equal(avatar.dataset.mouth,'closed','M has closed lips');
assert.equal(avatar.dataset.gesture,'explain','Closed lips during speech must not stop the hands');
speech.pause();assert.equal(avatar.dataset.gesture,'pause');assert.equal(avatar.dataset.mouth,'closed');
gestures.setIntent('welcome');gestures.voice(true);change({matches:true});
assert.equal(avatar.dataset.gesture,'idle');gestures.voice(true);assert.equal(avatar.dataset.gesture,'idle');
change({matches:false});gestures.voice(true);assert.equal(avatar.dataset.gesture,'welcome');
gestures.finish();assert.equal(avatar.dataset.gesture,'close');gestures.dispose();assert(removed);assert.equal(avatar.dataset.gesture,'idle');
console.log('Natural gestures: meaning, short gaps, closed-mouth consonants, pause, completion and reduced motion passed');
