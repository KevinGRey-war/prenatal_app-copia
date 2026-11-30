/* Expressive visemes, driven by audio energy or browser word boundaries.
   SpeechSynthesis exposes no PCM: its fallback is deliberately approximate. */
(function(root){
  'use strict';
  function phrases(text){
    const result=[];
    for(const clause of (text.match(/[^,;:.!?]+[,;:.!?]?/g)||[])){
      let line='';
      for(const word of clause.trim().split(/\s+/)){
        if(line.length+word.length>145){result.push(line);line='';}
        line+=(line?' ':'')+word;
      }
      if(line)result.push(line);
    }
    return result;
  }
  function mouthFor(letter){
    if(/[mbp\s.,;:!?]/i.test(letter))return 'closed';
    if(/[oóuú]/i.test(letter))return 'round';
    if(/[eéií]/i.test(letter))return 'wide';
    return 'open';
  }
  function create(avatar,env=root,gestures=null){
    let frame=0,mode='',text='',position=0,word='',until=0,start=0,nextAt=0,boundaries=false;
    let analyser=null,source=null,context=null,samples=null,audio=null,voiceAt=-Infinity;
    const now=()=>env.performance.now();
    function paint(shape='closed',energy=0,voiced=false){
      const talking=shape!=='closed';
      avatar.classList.toggle('talking',talking);
      avatar.dataset.mouth=shape;
      avatar.dataset.speaking=String(talking);
      avatar.style.setProperty('--mouth-open',String(Math.max(.25,Math.min(1,energy))));
      gestures?.voice(voiced,now());
    }
    function rest(){if(frame)env.cancelAnimationFrame(frame);frame=0;mode='';paint();gestures?.rest();}
    function stop(){
      rest();
      if(source){try{source.disconnect();analyser.disconnect();}catch(_){}}
      if(context)context.close().catch(()=>{});
      source=analyser=context=samples=audio=null;
    }
    function setWord(offset){
      position=offset;
      word=text.slice(offset).match(/^\S+/)?.[0]||'';
      start=now();until=start+Math.min(690,Math.max(150,word.length*64));
      nextAt=until+65;
    }
    function tick(){
      frame=0;
      if(!mode)return;
      const time=now();
      if(mode==='audio'){
        if(!audio||audio.paused||audio.ended){paint();return;}
        analyser.getByteTimeDomainData(samples);
        let total=0;for(const value of samples)total+=((value-128)/128)**2;
        const rms=Math.sqrt(total/samples.length);
        if(rms>.012)voiceAt=time;
        const voiced=time-voiceAt<85;
        paint(voiced?['open','wide','round'][Math.floor(time/120)%3]:'closed',rms*9,voiced);
      }else{
        if(!boundaries&&time>=nextAt){
          const remaining=text.slice(position+word.length),space=remaining.match(/^\s*/)[0].length;
          setWord(position+word.length+space);
        }
        if(word&&time<until){
          const fraction=(time-start)/Math.max(1,until-start);
          const character=word[Math.min(word.length-1,Math.floor(fraction*word.length))];
          paint(mouthFor(character),.55+.25*Math.sin(time/75),true);
        }else paint();
      }
      frame=env.requestAnimationFrame(tick);
    }
    function speech(value,offset=0){rest();text=value;boundaries=false;mode='speech';setWord(offset);tick();}
    function boundary(event){
      if(mode!=='speech'||event.name==='sentence'||!Number.isFinite(event.charIndex))return;
      boundaries=true;setWord(event.charIndex);
    }
    async function connectAudio(media){
      stop();const AudioContext=env.AudioContext||env.webkitAudioContext;
      if(!AudioContext)return false;
      let candidate=null,timeout=0;
      try{
        candidate=context=new AudioContext();source=context.createMediaElementSource(media);
        analyser=context.createAnalyser();analyser.fftSize=512;
        samples=new Uint8Array(analyser.fftSize);source.connect(analyser);analyser.connect(context.destination);
        audio=media;
        // A browser can leave resume pending when autoplay is restricted.
        const ready=await Promise.race([candidate.resume().then(()=>true),new Promise(resolve=>{timeout=env.setTimeout(()=>resolve(false),2200);})]);
        if(candidate!==context)return false;
        if(!ready){stop();return false;}
        return true;
      }catch(_){if(candidate===context)stop();return false;}
      finally{env.clearTimeout(timeout);}
    }
    function playing(){if(!audio||!analyser)return;rest();voiceAt=-Infinity;mode='audio';tick();}
    return {speech,boundary,connectAudio,playing,pause:rest,stop};
  }
  const api={phrases,mouthFor,create};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  else root.NiaMotion=api;
})(typeof window!=='undefined'?window:globalThis);
