const {strict:assert}=require('assert');
const {create,phrases,mouthFor}=require('../prenatal_tutor/speech_motion.js');
const {choiceArt}=require('../gestation_game/choice_art.js');
let time=0,id=0,level=128,closed=0,disconnected=0;const frames=new Map();
const avatar={dataset:{},style:{values:{},setProperty(k,v){this.values[k]=v;}},classList:{toggle(){}}};
class AudioContext{
  constructor(){this.destination={};}
  createMediaElementSource(){return {connect(){},disconnect(){disconnected++;}};}
  createAnalyser(){return {connect(){},disconnect(){},getByteTimeDomainData(data){data.fill(level);}};}
  resume(){return Promise.resolve();}close(){closed++;return Promise.resolve();}
}
const env={performance:{now:()=>time},requestAnimationFrame:fn=>{frames.set(++id,fn);return id;},cancelAnimationFrame:id=>frames.delete(id),AudioContext,setTimeout,clearTimeout};
const step=ms=>{time+=ms;for(const [key,fn] of [...frames]){frames.delete(key);fn();}};
const motion=create(avatar,env);
assert.deepEqual(phrases('Hola, aprendemos juntas. ¿Empezamos?'),['Hola,','aprendemos juntas.','¿Empezamos?']);
assert(phrases('palabra '.repeat(80)).every(p=>p.length<=145));
for(const ch of 'mbp ')assert.equal(mouthFor(ch),'closed');
motion.speech('Hola amiga');motion.boundary({name:'word',charIndex:0});step(90);
assert.equal(avatar.dataset.speaking,'true');step(800);
assert.equal(avatar.dataset.mouth,'closed','No word boundary must leave a silent resting mouth');
motion.boundary({name:'word',charIndex:5});step(50);assert.equal(avatar.dataset.speaking,'true');
motion.pause();assert.equal(avatar.dataset.mouth,'closed');assert.equal(frames.size,0);
motion.speech('Hola');step(1200);assert.equal(avatar.dataset.mouth,'closed','Fallback does not speak indefinitely');motion.stop();
(async()=>{
  const audio={paused:false,ended:false};assert.equal(await motion.connectAudio(audio),true);
  motion.playing();assert.equal(avatar.dataset.mouth,'closed','Silent PCM starts resting');
  level=151;step(20);assert.equal(avatar.dataset.speaking,'true');
  level=128;step(130);assert.equal(avatar.dataset.mouth,'closed','Actual silence stops lips');
  level=150;step(20);assert.equal(avatar.dataset.speaking,'true');
  audio.paused=true;step(20);assert.equal(avatar.dataset.mouth,'closed');motion.pause();
  audio.paused=false;motion.playing();assert.equal(avatar.dataset.speaking,'true');
  motion.stop();assert.equal(frames.size,0);assert.equal(closed,1);assert.equal(disconnected,1);
  let failResume;
  class SuspendedContext extends AudioContext{resume(){return new Promise(()=>{});}}
  const suspended=create(avatar,{...env,AudioContext:SuspendedContext,setTimeout:fn=>{failResume=fn;return 1;},clearTimeout(){}});
  const pending=suspended.connectAudio(audio);failResume();assert.equal(await pending,false);
  assert.equal(avatar.dataset.mouth,'closed','Autoplay suspension cannot leave a talking avatar');
  let starts=0,ends=0,contexts=0,bufferNode;
  class MobileContext extends AudioContext{
    constructor(){super();contexts++;this.state='running';}
    async decodeAudioData(bytes){assert.equal(bytes.byteLength,3);return {};}
    createBufferSource(){
      return bufferNode={connect(){},disconnect(){},start(){},stop(){this.stopped=true;}};
    }
  }
  const mobile=create(avatar,{...env,AudioContext:MobileContext,atob});
  mobile.prime();mobile.stop();
  const reply=()=>mobile.playReply('YWJj',()=>{starts++;mobile.playing();},()=>{ends++;mobile.stop();});
  assert(await reply());step(30);assert.equal(avatar.dataset.speaking,'true');
  level=128;step(110);assert.equal(avatar.dataset.mouth,'closed');
  bufferNode.onended();assert.equal(ends,1);
  mobile.prime();assert(await reply());assert.equal(contexts,1);
  const staleEnd=bufferNode.onended;
  mobile.stop();staleEnd();assert(bufferNode.stopped);assert.equal(ends,1);
  const decoding=reply();mobile.stop();assert.equal(await decoding,false);
  assert.equal(starts,2);assert.equal(frames.size,0);mobile.dispose();
  for(let stage=0;stage<5;stage++)for(let action=0;action<9;action++){
    const svg=choiceArt(stage,action);assert(svg.includes(`choices-stage-${stage+1}-v1.png`));
    assert(svg.includes(`viewBox="${action%3*512} ${Math.floor(action/3)*1024/3}`));
  }
  assert.equal(choiceArt(5,0),'');assert.equal(choiceArt(0,9),'');
  console.log('Animation: audio silence, pause/resume, word boundaries, fallback, cleanup and all 45 illustrated choices passed');
})().catch(error=>{console.error(error);process.exitCode=1;});
