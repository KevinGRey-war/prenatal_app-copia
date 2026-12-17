'use strict';
const $=id=>document.getElementById(id);
let token='',cards=[],index=0,generation=0,active=null,busy=false,complete=false,guided=false,advice=false;
const gestures=NiaGestures.create($('avatar'));
const motion=NiaMotion.create($('avatar'),window,gestures);
let pauseTimer=0,voiceReply=false,muted=false,overlay=false,compact=false;
let rate=1;
try{rate=Number(sessionStorage.getItem('vida-nia-rate'));}catch(_){}
if(![1,1.25,1.5].includes(rate))rate=1;
$('voice-rate').value=String(rate);
$('voice-rate').onchange=()=>{
  rate=Number($('voice-rate').value);
  try{sessionStorage.setItem('vida-nia-rate',String(rate));}catch(_){}
  if(active instanceof Audio)active.playbackRate=rate;
  else if(busy)restartCard();
};
function post(type,extra={}){parent.postMessage({isStreamlitMessage:true,type,...extra},'*');}
function resize(){post('streamlit:setFrameHeight',{height:Math.ceil(document.querySelector('.panel').getBoundingClientRect().height)+4});}
new ResizeObserver(resize).observe(document.querySelector('.panel'));
function stop(){generation++;clearTimeout(pauseTimer);motion.stop();gestures.stop();if(active instanceof Audio){active.onplaying=active.onpause=active.onwaiting=active.onended=active.onerror=null;active.pause();active.src='';}if('speechSynthesis'in window)speechSynthesis.cancel();active=null;busy=false;}
function blocked(){
  stop();
  if(advice)window.NiaAdvice?.playing(false);
  $('one-clip').textContent='Escuchar';
  $('status').textContent=advice?'Toca a Nia para escuchar. Los contactos están disponibles sin esperar.':'El audio está bloqueado. Puedes leer y avanzar o tocar «Escuchar».';
  resize();
}
function paintVoice(){
  const label=muted?'Activar voz de Nia':'Silenciar a Nia';
  document.querySelector('.panel').classList.toggle('reading',muted);
  $('voice-mode').textContent=label;
  $('nia-listen-label').textContent=muted?'Activar voz':'Silenciar';
  $('nia-listen').title=label;
  $('nia-listen').setAttribute?.('aria-label',label);
  $('avatar').disabled=muted;
  $('voice-rate').hidden=$('one-clip').hidden=muted;
}
function restartCard(){
  stop();
  index=Math.min(index,cards.length-1);
  complete=false;
  play();
}
$('one-clip').onclick=()=>{
  if(muted||advice||!cards.length)return;
  if(!busy){restartCard();return;}
  stop();
  $('one-clip').textContent='Escuchar';
  $('status').textContent='Puedes seguir leyendo o volver a escuchar esta explicación.';
  resize();
};
function changeVoice(value,notify=false){
  if(value===muted)return;
  stop();
  muted=value;
  paintVoice();
  index=Math.min(index,cards.length-1);
  complete=false;
  play(true);
  // Transfer the preference and completion together so a rerun cannot drop either.
  if(notify)post('streamlit:setComponentValue',{value:{action:'nia_voice',muted,token,completed:complete?cards.length:0},dataType:'json'});
}
$('voice-mode').onclick=()=>changeVoice(!muted,true);
function finishCards(){
  complete=true;
  $('read-next').hidden=true;
  $('skip-review').hidden=true;
  $('one-clip').textContent='Escuchar';
  $('progress').value=cards.length;
  $('status').textContent='Explicación terminada. Ya puedes continuar.';
  if(!compact)post('streamlit:setComponentValue',{value:{token,completed:cards.length},dataType:'json'});
  resize();
}
$('read-next').onclick=()=>{
  if(complete||advice||compact||!cards.length)return;
  stop();
  if(index+1<cards.length){index++;play();}
  else finishCards();
};
$('skip-review').onclick=()=>{
  if(!overlay||complete)return;
  stop();
  complete=true;
  $('skip-review').hidden=$('read-next').hidden=true;
  post('streamlit:setComponentValue',{value:{action:'skip_review',token},dataType:'json'});
};
function silence(){
  stop();
  window.NiaAdvice?.playing(false);
  $('status').textContent='Puedes volver a escuchar la explicación.';
}
function toggleAdviceVoice(){
  if(muted)return;
  if(busy){silence();return;}
  if(voiceReply)motion.prime();
  index=0;complete=false;play();
}
function sendConsultation(value){
  silence();
  const nonce=crypto.getRandomValues(new Uint32Array(4)).join('-');
  post('streamlit:setComponentValue',{value:{...value,nonce},dataType:'json'});
}
function play(changingVoice=false){
  if(busy||complete||!cards.length)return;
  stop();busy=true;const own=generation,card=cards[index];
  const last=index+1===cards.length;
  $('one-clip').textContent='Detener audio';
  $('skip-review').hidden=!overlay||last;
  const canAdvance=overlay||(guided&&(!last||!muted));
  $('read-next').hidden=!canAdvance;
  $('read-next').textContent=last?(overlay?'Terminar repaso':'Terminar explicación'):'Siguiente paso →';
  $('title').textContent=card.title;$('text').textContent=card.text;
  if(advice){
    window.NiaAdvice?.describe(card);
    window.NiaAdvice?.playing(!muted);
  }
  const details=card.details;
  $('details').hidden=!details;
  $('narrative').hidden=Boolean(details||card.textShown);
  for(const name of ['question','choice','answer','reason','example']){
    $(name).textContent=details?.[name]||'';
    if(name!=='question')$(name+'-box').hidden=!details?.[name];
  }
  $('details').classList.remove('reveal');
  void $('details').getBoundingClientRect();
  $('details').classList.add('reveal');
  $('step').textContent=`${String(index+1).padStart(2,'0')} / ${String(cards.length).padStart(2,'0')}`;
  $('text').classList.remove('reveal');
  void $('text').getBoundingClientRect();
  $('text').classList.add('reveal');
  $('source').hidden=!card.source_url;
  $('source').textContent=card.source||'';
  $('source').href=card.source_url||'';
  $('progress').max=cards.length;$('progress').value=index;
  if(muted){
    busy=false;
    $('progress').value=index+1;
    $('status').textContent=last?'Voz desactivada. Lee a tu ritmo.':`Paso ${index+1} de ${cards.length} · Lee a tu ritmo.`;
    if(!advice&&last&&!overlay){
      complete=true;
      if(!compact&&!changingVoice)post('streamlit:setComponentValue',{value:{token,completed:cards.length},dataType:'json'});
    }
    resize();return;
  }
  $('status').textContent=advice?'Nia está hablando.':compact?'Puedes continuar sin esperar a que termine el audio.':`Paso ${index+1} de ${cards.length} · Puedes avanzar mientras Nia habla.`;
  const ended=()=>{if(own!==generation)return;busy=false;motion.stop();index++;$('progress').value=index;
    if(index===cards.length){
      complete=true;gestures.finish();
      if(advice){
        window.NiaAdvice?.playing(false);
        $('status').textContent='Explicación terminada.';
      }else{
        finishCards();
      }
      resize();
    }else play();};
  function spoken(){
    if(!('speechSynthesis'in window)){blocked();return;}
    const parts=NiaMotion.phrases(card.text);
    let part=0;
    function next(){if(own!==generation)return;if(part===parts.length){ended();return;}
      const phrase=parts[part++];let offset=0;
      active=new SpeechSynthesisUtterance(phrase);active.lang='es-ES';active.rate=.93*(advice?1:rate);active.pitch=.92;active.volume=.9;
      const voices=speechSynthesis.getVoices().filter(v=>v.lang.startsWith('es'));
      const voice=voices.find(v=>/Andrea|Elvira|Dalia|Laura|Paulina|Mónica/i.test(v.name))||voices[0];
      if(voice){active.voice=voice;active.lang=voice.lang;}
      active.onstart=()=>{if(own===generation){gestures.setIntent(NiaGestures.intentFor(phrase,card));motion.speech(phrase);}};
      active.onboundary=event=>{if(own===generation){if(Number.isFinite(event.charIndex))offset=event.charIndex;motion.boundary(event);}};
      active.onresume=()=>{if(own===generation)motion.speech(phrase,offset);};
      active.onpause=()=>{if(own===generation)motion.pause();};
      active.onend=()=>{if(own!==generation)return;motion.pause();
        if(part===parts.length){next();return;}
        pauseTimer=setTimeout(next,/[.!?]$/.test(phrase)?360:180);
      };active.onerror=()=>{if(own===generation)blocked();};speechSynthesis.speak(active);
    }next();
  }
  const started=()=>{if(own===generation){gestures.setIntent(NiaGestures.intentFor(card.text,card));motion.playing();}};
  function mediaPlayback(){
    const audio=active=new Audio('data:audio/mpeg;base64,'+card.audio);let fellBack=false;
    if(!advice){audio.preservesPitch=true;audio.playbackRate=rate;}
    const fallback=()=>{if(own!==generation||fellBack)return;fellBack=true;
      audio.onplaying=audio.onpause=audio.onwaiting=audio.onended=audio.onerror=null;
      audio.pause();motion.stop();spoken();
    };
    audio.onplaying=started;
    audio.onpause=audio.onwaiting=()=>{if(own===generation)motion.pause();};
    audio.onended=ended;audio.onerror=fallback;
    motion.connectAudio(audio).then(ready=>{
      if(own!==generation||fellBack)return;
      if(!ready){fallback();return;}
      audio.play().catch(fallback);
    });
  }
  if(!card.audio)spoken();
  else if(voiceReply){
    motion.playReply(card.audio,started,ended).then(ok=>{
      if(!ok && own===generation)mediaPlayback();
    });
  }else mediaPlayback();
  resize();
}
$('avatar').onclick=()=>{if(!busy&&!muted)play();};
window.addEventListener('message',event=>{if(event.source!==parent||event.data?.type!=='streamlit:render')return;
  const args=event.data.args;
  if(args.palette)$('vida-palette').textContent=args.palette;
  if(!args.token||!Array.isArray(args.cards)||!args.cards.length)return;
  if(args.token===token){changeVoice(Boolean(args.muted));return;}
  muted=Boolean(args.muted);
  overlay=Boolean(args.overlay);
  compact=Boolean(args.compact);
  paintVoice();
  document.querySelector('.panel').classList.toggle('compact',compact);
  guided=Boolean(args.guided);
  advice=Boolean(args.advice);
  document.querySelector('.panel').classList.toggle('advice',advice);
  document.querySelector('.panel').classList.toggle('guided',guided);
  const returning=voiceReply && args.discovery;
  voiceReply=Boolean(args.voiceReply);
  if(advice)window.NiaAdvice?.init(args.discovery,sendConsultation,toggleAdviceVoice,silence,motion.prime,args.voiceReply,$('voice-mode').onclick);
  $('mode-label').textContent=advice?'NIA RESPONDE A TU DUDA':guided?'APRENDE CON NIA':'TU REPASO PERSONALIZADO';
  stop();token=args.token;cards=args.cards;index=0;complete=false;
  if(returning){window.NiaAdvice?.playing(false);resize();}
  else play();
});
window.addEventListener('pagehide',()=>{stop();motion.dispose();gestures.dispose();});
post('streamlit:componentReady',{apiVersion:1});resize();
