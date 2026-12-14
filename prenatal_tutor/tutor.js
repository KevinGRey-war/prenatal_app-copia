'use strict';
const $=id=>document.getElementById(id);
let token='',cards=[],index=0,generation=0,active=null,busy=false,complete=false,guided=false,advice=false;
const gestures=NiaGestures.create($('avatar'));
const motion=NiaMotion.create($('avatar'),window,gestures);
let pauseTimer=0,voiceReply=false;
function post(type,extra={}){parent.postMessage({isStreamlitMessage:true,type,...extra},'*');}
function resize(){post('streamlit:setFrameHeight',{height:Math.ceil(document.querySelector('.panel').getBoundingClientRect().height)+4});}
new ResizeObserver(resize).observe(document.querySelector('.panel'));
function stop(){generation++;clearTimeout(pauseTimer);motion.stop();gestures.stop();if(active instanceof Audio){active.onplaying=active.onpause=active.onwaiting=active.onended=active.onerror=null;active.pause();active.src='';}if('speechSynthesis'in window)speechSynthesis.cancel();active=null;busy=false;}
function blocked(){stop();if(advice)window.NiaAdvice?.playing(false);$('retry').hidden=advice;$('status').textContent=advice?'Pulsa Escuchar para activar la voz. Los contactos están disponibles sin esperar.':'La voz no pudo continuar. Activa la explicación de voz para reintentar. El avance permanece bloqueado.';resize();}
function silence(){
  stop();
  window.NiaAdvice?.playing(false);
  $('status').textContent='Puedes volver a escuchar la explicación.';
}
function toggleAdviceVoice(){
  if(busy){silence();return;}
  if(voiceReply)motion.prime();
  index=0;complete=false;play();
}
function sendConsultation(value){
  silence();
  const nonce=crypto.getRandomValues(new Uint32Array(4)).join('-');
  post('streamlit:setComponentValue',{value:{...value,nonce},dataType:'json'});
}
function play(){
  if(busy||complete||!cards.length)return;
  stop();$('retry').hidden=true;busy=true;const own=generation,card=cards[index];
  $('title').textContent=card.title;$('text').textContent=card.text;
  if(advice){
    window.NiaAdvice?.describe(card);
    window.NiaAdvice?.playing(true);
  }
  const details=card.details;
  $('details').hidden=!details;
  $('narrative').hidden=Boolean(details);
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
  $('status').textContent=advice?'Nia está hablando.':guided?`Nia te explica · Paso ${index+1} de ${cards.length}. El siguiente paso aparecerá automáticamente.`:`Escucha el repaso ${index+1} de ${cards.length}. Podrás continuar cuando termine.`;
  const ended=()=>{if(own!==generation)return;busy=false;motion.stop();index++;$('progress').value=index;
    if(index===cards.length){
      complete=true;gestures.finish();
      if(advice){
        window.NiaAdvice?.playing(false);
        $('status').textContent='Explicación terminada.';
      }else{
        $('status').textContent=guided?'Explicación terminada. Ya puedes continuar con tu aprendizaje.':'Retroalimentación terminada. Ya puedes continuar.';
        post('streamlit:setComponentValue',{value:{token,completed:index},dataType:'json'});
      }
      resize();
    }else play();};
  function spoken(){
    if(!('speechSynthesis'in window)){blocked();return;}
    const parts=NiaMotion.phrases(card.text);
    let part=0;
    function next(){if(own!==generation)return;if(part===parts.length){ended();return;}
      const phrase=parts[part++];let offset=0;
      active=new SpeechSynthesisUtterance(phrase);active.lang='es-ES';active.rate=.96;
      const voice=speechSynthesis.getVoices().find(v=>v.lang.startsWith('es'));if(voice)active.voice=voice;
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
$('avatar').onclick=()=>{if(!busy)play();};
$('retry').onclick=()=>{if(!busy)play();};
window.addEventListener('message',event=>{if(event.source!==parent||event.data?.type!=='streamlit:render')return;
  const args=event.data.args;
  if(args.palette)$('vida-palette').textContent=args.palette;
  if(!args.token||!Array.isArray(args.cards)||!args.cards.length||args.token===token)return;
  document.querySelector('.panel').classList.toggle('compact',Boolean(args.compact));
  guided=Boolean(args.guided);
  advice=Boolean(args.advice);
  document.querySelector('.panel').classList.toggle('advice',advice);
  document.querySelector('.panel').classList.toggle('guided',guided);
  const returning=voiceReply && args.discovery;
  voiceReply=Boolean(args.voiceReply);
  if(advice)window.NiaAdvice?.init(args.discovery,sendConsultation,toggleAdviceVoice,silence,motion.prime,args.voiceReply);
  $('mode-label').textContent=advice?'NIA RESPONDE A TU DUDA':guided?'APRENDE CON NIA':'TU REPASO PERSONALIZADO';
  stop();token=args.token;cards=args.cards;index=0;complete=false;
  if(returning){window.NiaAdvice?.playing(false);resize();}
  else play();
});
window.addEventListener('pagehide',()=>{stop();motion.dispose();gestures.dispose();});
post('streamlit:componentReady',{apiVersion:1});resize();
