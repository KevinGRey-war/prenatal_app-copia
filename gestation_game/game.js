'use strict';
const $=id=>document.getElementById(id), E=GameEngine;
const percent=value=>value===null?'—':value.toLocaleString('es-EC',{maximumFractionDigits:2})+' %';
let stages=[],state=E.fresh(),session='',paused=false,emotionTimer,lastHeight=0,voiceGeneration=0;
let artworkReady=false,lastPublished='',voiceBusy=false,lastFeedback='';
let muted=false,voiceClips=[],narrator=null,lastIndex=-1;
let rate=1;
try{rate=Number(sessionStorage.getItem('vida-nia-rate'));}catch(_){}
if(![1,1.25,1.5].includes(rate))rate=1;
$('clipRate').value=String(rate);
$('clipRate').onchange=()=>{
  rate=Number($('clipRate').value);
  try{sessionStorage.setItem('vida-nia-rate',String(rate));}catch(_){}
  if(narrator)narrator.playbackRate=rate;
  else if(voiceBusy&&!paused)speak(lastFeedback);
};
function clipControls(){
  $('clipTools').hidden=muted||!lastFeedback||state.done;
  $('clipToggle').textContent=voiceBusy?'Detener audio':'Escuchar';
}
$('clipToggle').onclick=()=>{
  if(paused||muted||!lastFeedback||state.done)return;
  if(!voiceBusy){speak(lastFeedback);return;}
  stopVoice();voiceBusy=false;clipControls();
};
const artworkUrls=[];
function loadArtwork(artwork){
  if(artworkReady||!artwork?.characters||!artwork?.foods)return;
  const makeUrl=data=>{
    const raw=atob(data),bytes=Uint8Array.from(raw,c=>c.charCodeAt(0));
    const url=URL.createObjectURL(new Blob([bytes],{type:'image/png'}));
    artworkUrls.push(url);return url;
  };
  $('game').style.setProperty('--character-art',`url("${makeUrl(artwork.characters)}")`);
  setFoodArtwork(makeUrl(artwork.foods));artworkReady=true;
}
function post(type,extra={}){window.parent.postMessage({isStreamlitMessage:true,type,...extra},'*');}
function publishFinal(){
  if(!state.done)return;
  const value={history:state.history.map(h=>({stage:h.stage,index:h.index}))};
  const signature=session+JSON.stringify(value);
  if(signature===lastPublished)return;
  lastPublished=signature;
  post('streamlit:setComponentValue',{value,dataType:'json'});
}
function fitDesktop(){
  let height=window.innerHeight;
  try{height=window.parent.innerHeight-(window.frameElement?.getBoundingClientRect().top||0)-16;}catch(_){}
  $('game').style.setProperty('--board-height',Math.max(600,Math.floor(height))+'px');
}
window.addEventListener('resize',()=>{fitDesktop();resize();});
try{window.parent.addEventListener('resize',fitDesktop);}catch(_){}
window.addEventListener('pagehide',()=>{try{window.parent.removeEventListener('resize',fitDesktop);}catch(_){}});
fitDesktop();
function resize(){const h=Math.ceil($('game').getBoundingClientRect().height)+4;if(h!==lastHeight){lastHeight=h;post('streamlit:setFrameHeight',{height:h});}}
new ResizeObserver(resize).observe($('game'));
function save(){try{sessionStorage.setItem('vida-game-'+session,JSON.stringify(state));}catch(_){}}
function stopVoice(){
  voiceGeneration++;
  if(narrator){narrator.onended=narrator.onerror=null;narrator.pause();narrator=null;}
  if('speechSynthesis'in window)window.speechSynthesis.cancel();
  Music.duck(false);
}
function setMuted(value){
  muted=value;
  $('niaVoice').textContent=muted?'Activar voz de Nia':'Silenciar a Nia';
  if(muted&&voiceBusy){stopVoice();voiceBusy=false;}
}
$('niaVoice').onclick=()=>{
  setMuted(!muted);
  if(!muted&&lastFeedback&&!paused&&!state.done)speak(lastFeedback);
  else render();
  post('streamlit:setComponentValue',{value:{action:'nia_voice',muted},dataType:'json'});
};
function speak(text,index=lastIndex){
  stopVoice();lastFeedback=text;lastIndex=index;voiceBusy=!muted;clipControls();
  if(muted)return;
  const generation=voiceGeneration,parts=text.match(/[^.!?]+[.!?]?/g)||[text];let i=0;
  Music.duck(true);
  function ended(){
    if(generation!==voiceGeneration)return;
    narrator=null;Music.duck(false);voiceBusy=false;clipControls();
  }
  function next(){if(generation!==voiceGeneration)return;if(i>=parts.length){ended();return;}
    if(!('speechSynthesis'in window)){voiceFailure();return;}
    const utterance=new SpeechSynthesisUtterance(parts[i++]);utterance.lang='es-ES';utterance.rate=.93*rate;utterance.pitch=.92;utterance.volume=.9;
    const voices=speechSynthesis.getVoices().filter(v=>v.lang.startsWith('es'));
    const voice=voices.find(v=>/Andrea|Elvira|Dalia|Laura|Paulina|Mónica/i.test(v.name))||voices[0];
    if(voice){utterance.voice=voice;utterance.lang=voice.lang;}
    utterance.onend=next;utterance.onerror=()=>{if(generation===voiceGeneration)voiceFailure();};speechSynthesis.speak(utterance);
  }
  if(!voiceClips[index]){next();return;}
  const audio=narrator=new Audio('data:audio/mpeg;base64,'+voiceClips[index]);
  audio.preservesPitch=true;audio.playbackRate=rate;
  const fallback=()=>{
    if(generation!==voiceGeneration||narrator!==audio)return;
    audio.onerror=audio.onended=null;audio.pause();narrator=null;next();
  };
  audio.onended=ended;audio.onerror=fallback;
  audio.play().catch(fallback);
}
function voiceFailure(){
  stopVoice();voiceBusy=false;clipControls();
  $('hint').textContent='Puedes seguir leyendo o tocar «Escuchar» para reintentar el audio.';resize();
}
function musicLabel(){$('music').textContent=Music.playing?'♫ Pausar música':'♫ Música';$('music').setAttribute('aria-pressed',String(Music.playing));}
function art(stage){
  return `<span class="character stage-${stage}" aria-hidden="true"></span>`;
}
function render(){
  if(!stages.length)return;
  clipControls();
  $('introText').textContent=stages.length===1?`Elegiste ${stages[0].name.toLowerCase()}. Practica con un caso de esta etapa: elige qué harías para cuidarte y pedir ayuda.`:'Aplica lo aprendido: elige acciones para cuidarte y pedir ayuda durante el embarazo y el posparto.';
  $('intro').hidden=state.started;$('board').hidden=!state.started||state.done;$('summary').hidden=!state.done;
  $('pause').disabled=!state.started||state.done;
  if(!state.started){resize();return;}
  const s=stages[state.stage],stats=E.stats(state,stages);
  const artIndex=s.art_index??state.stage;
  $('correct').textContent=`${stats.good}/${stats.attempts} · ${percent(stats.accuracy)}`;
  $('correct').parentElement.title='Aciertos entre elecciones realizadas';
  $('errors').textContent=stats.errors;$('risk').textContent=E.risk(stats.accuracy);
  $('risk').title='Resultado provisional: se actualiza con cada elección. Mide aprendizaje, no riesgo clínico.';
  $('timeline').replaceChildren(...stages.map((stage,i)=>{const li=document.createElement('li');li.className=i===state.stage?'active':i<state.stage?'complete':'';
    const icon=document.createElement('b');icon.textContent=i<state.stage?'✓':stage.icon;li.append(icon,document.createTextNode(stage.name));if(i===state.stage)li.setAttribute('aria-current','step');return li;}));
  $('timeline').style.gridTemplateColumns=`repeat(${stages.length},minmax(0,1fr))`;
  $('weeks').textContent=s.weeks;$('stageTitle').textContent=s.name;$('focus').textContent=s.prompt||s.focus;
  $('illustration').innerHTML=art(artIndex);$('illustration').setAttribute('aria-label',s.short+'; ilustración educativa');
  $('illustration').style.transform=`scale(${.88+.12*stats.stageGood/stats.target})`;
  $('figureLabel').textContent=s.short;$('growth').max=stats.target;$('growth').value=stats.stageGood;
  $('progressLabel').textContent=`Aprendizaje de la etapa: ${stats.stageGood} de ${stats.target} elecciones adecuadas`;
  $('recipientHint').textContent='Practica lo que tú puedes hacer para cuidarte. Los puntos representan aprendizaje.';
  $('eventTitle').textContent=s.emergency.title;
  $('eventSituation').textContent=s.emergency.situation;
  $('decisionQuestion').textContent=s.prompt||'¿Qué harías tú?';
  const order=s.foods.map((_,i)=>i).sort((a,b)=>((a*7+artIndex*3)%9)-((b*7+artIndex*3)%9));
  $('foods').replaceChildren(...order.map(i=>{const f=s.foods[i],used=state.chosen.includes(`${state.stage}:${i}`),button=document.createElement('button');
    button.type='button';button.className='food'+(used?' chosen '+(f.good?'good':'bad'):'');button.disabled=used;button.draggable=!used;
    button.setAttribute('aria-label',`${f.name}. ${f.detail}. Para ${f.recipient}${used?'. Ya elegida':''}`);
    const icon=document.createElement('span');icon.className='emoji';icon.innerHTML=choiceArt(artIndex,i)||careIcon(f.icon);button.append(icon);
    for(const [tag,cls,text] of [['b','',f.name],['small','',f.detail],['span','recipient','Para '+f.recipient]]){const el=document.createElement(tag);el.className=cls;el.textContent=text;button.append(el);}
    if(used){const mark=document.createElement('span');mark.className='check';mark.textContent=f.good?'✓':'✕';button.append(mark);}
    button.onclick=()=>choose(i);button.ondragstart=e=>{e.dataTransfer.setData('text/plain',String(i));e.dataTransfer.effectAllowed='copy';};return button;}));
  $('next').disabled=!stats.ready;$('next').textContent=state.stage===stages.length-1?'FINALIZAR Y REPASAR →':'SIGUIENTE ETAPA →';
  const remaining=stats.target-stats.stageGood;
  $('hint').textContent=stats.ready?'¡Etapa completada! Puedes avanzar.':`Elige ${remaining} ${remaining===1?'acción adecuada':'acciones adecuadas'} más. Puedes seguir sin esperar el audio.`;
  if(state.done)renderSummary(stats);resize();
}
function choose(index){
  if(paused)return;const before=state;state=E.choose(state,stages,index);if(before===state)return;
  const f=stages[state.stage].foods[index];save();render();
  $('feedback').className='feedback '+(f.good?'good':'bad');$('feedback').replaceChildren();
  const title=document.createElement('strong');title.textContent=(f.good?'✓ Buena elección: ':'✕ Revisemos esta elección: ')+f.name;
  $('feedback').append(title);
  const teaching=document.createElement('div');teaching.className='teaching';
  for(const [label,text] of [['Fundamento clínico: ',f.why||f.explanation],['En este caso: ',f.practice||'Busca ayuda sin retrasar la atención.']]){
    const p=document.createElement('p'),b=document.createElement('b');b.textContent=label;p.append(b,document.createTextNode(text));teaching.append(p);
  }
  $('feedback').append(teaching);
  $('reaction').textContent=f.good?'¡Muy bien! ★':'Repasemos juntas';
  clearTimeout(emotionTimer);$('dropzone').classList.remove('error','success');$('dropzone').classList.add(f.good?'success':'error');
  emotionTimer=setTimeout(()=>$('dropzone').classList.remove('error','success'),1800);
  Music.effect(f.good);speak((f.good?'Bien aplicado. ':'Revisemos esta decisión. ')+f.explanation,index);resize();

}
function renderSummary(stats){
  const last=stages[stages.length-1];
  $('completionArt').innerHTML=art(last.art_index??stages.length-1);$('completionArt').setAttribute('aria-label',last.short);
  $('completionTitle').textContent='¡Completaste tu práctica!';
  $('finalScore').textContent=`Práctica completada · ${stages.length===1?last.name:stages.length+' etapas recorridas'}`;
  $('finalRisk').textContent=E.risk(stats.accuracy)+'. Esta categoría mide aprendizaje, no riesgo clínico.';
  const mistakes=state.history.filter(h=>!h.good);$('review').replaceChildren();
  if(!mistakes.length){const p=document.createElement('p');p.textContent='¡Sin errores! Reconociste decisiones que ayudan a buscar atención oportuna en esta etapa.';$('review').append(p);}
  for(const h of mistakes){const f=stages[h.stage].foods[h.index],d=document.createElement('details'),s=document.createElement('summary'),p=document.createElement('p');
    s.textContent=stages[h.stage].name+' · '+f.name;p.textContent=f.explanation;d.append(s,p);d.open=true;$('review').append(d);}
  const recap=document.createElement('details'),heading=document.createElement('summary');heading.textContent=stages.length===1?'Repasar '+last.name.toLowerCase():'Repasar las etapas';recap.append(heading);
  for(const s of stages){const p=document.createElement('p');p.textContent=s.name+': '+s.lesson;recap.append(p);}$('review').append(recap);
}
$('start').onclick=async()=>{state.started=true;save();render();await Music.start();musicLabel();};
$('music').onclick=async()=>{await Music.toggle();musicLabel();};
$('pause').onclick=()=>{paused=true;$('board').inert=true;$('pausePanel').hidden=false;Music.stop();stopVoice();$('resume').focus();};
$('resume').onclick=async()=>{paused=false;$('board').inert=false;$('pausePanel').hidden=true;await Music.start();musicLabel();$('pause').focus();if(voiceBusy&&lastFeedback)speak(lastFeedback);};
$('learn').onclick=()=>{const s=stages[state.stage];$('lessonTitle').textContent=s.name;$('lessonText').textContent=s.lesson+' '+$('metricGuide').textContent;$('lesson').showModal();stopVoice();};
$('closeLesson').onclick=()=>{$('lesson').close();if(voiceBusy&&lastFeedback)speak(lastFeedback);};
$('next').onclick=()=>{if(paused)return;const previous=state;state=E.next(state,stages);if(previous===state)return;stopVoice();voiceBusy=false;lastFeedback='';save();
  $('feedback').className='feedback';$('feedback').textContent='Piensa en lo aprendido: ¿qué harías para cuidarte en esta situación?';render();
  if(state.done){const stats=E.stats(state,stages);Music.stop();musicLabel();
    publishFinal();
  }

  else{$('dropzone').classList.remove('error','success');const scene=document.querySelector('.scene-layout');scene.classList.remove('entering');void scene.offsetWidth;scene.classList.add('entering');Music.effect(true);$('stageTitle').setAttribute('tabindex','-1');$('stageTitle').focus();}
};
$('restart').onclick=()=>{stopVoice();lastPublished='';state={...E.fresh(),started:true};save();post('streamlit:setComponentValue',{value:null,dataType:'json'});$('feedback').className='feedback';$('feedback').textContent='Comienza un nuevo recorrido y aplica lo aprendido.';render();Music.start().then(musicLabel);};
$('dropzone').ondragover=e=>{e.preventDefault();if(!paused)$('dropzone').classList.add('drop-ready');};
$('dropzone').ondragleave=()=>$('dropzone').classList.remove('drop-ready');
$('dropzone').ondrop=e=>{e.preventDefault();$('dropzone').classList.remove('drop-ready');const raw=e.dataTransfer.getData('text/plain');if(/^\d+$/.test(raw))choose(Number(raw));};
window.addEventListener('pagehide',stopVoice);
window.addEventListener('pagehide',()=>artworkUrls.forEach(url=>URL.revokeObjectURL(url)));
document.addEventListener('visibilitychange',()=>{if(document.hidden){stopVoice();if(state.started&&!state.done){paused=true;$('board').inert=true;$('pausePanel').hidden=false;}}});
window.addEventListener('message',event=>{
  if(event.source!==window.parent||event.data?.type!=='streamlit:render')return;
  const args=event.data.args;if(!Array.isArray(args.stages)||!args.session)return;
  if(args.palette)$('vida-palette').textContent=args.palette;
  voiceClips=args.voiceClips||[];
  setMuted(Boolean(args.muted));
  loadArtwork(args.artwork);
  $('metricGuide').textContent=args.metric_guide||'';
  stages=args.stages;if(session!==args.session){session=args.session;let saved=null;try{saved=sessionStorage.getItem('vida-game-'+session);}catch(_){}state=saved?E.restore(saved,stages):E.fresh();}
  $('sources').replaceChildren(...(args.sources||[]).map(([title,url])=>{const a=document.createElement('a');a.textContent=title;a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a;}));
  render();musicLabel();publishFinal();
});
post('streamlit:componentReady',{apiVersion:1});resize();
