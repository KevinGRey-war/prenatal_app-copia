/* A small articulated performance: meaningful poses, eased joints and quiet holds.
   Gesture timing never unlocks a lesson; the narration owns that responsibility. */
(function(root){
  'use strict';
  const POSES={
    idle:    [-10,10,-64,64, 0,0],
    welcome: [-10,-4,-58,-18, -1.8,-.35],
    explain: [-5,5,18,-12, 1.1,.3],
    steps:   [-8,1,-42,-30, -1.2,-.15],
    compare: [-3,6,8,25, 1.7,.35],
    support: [-8,5,-38,-112, -2,-.45],
    pause:   [-10,10,-59,59, .7,0],
    close:   [-9,8,-38,52, -1,-.1],
  };
  const KEYS=['left-shoulder','right-shoulder','left-elbow','right-elbow','head-turn','body-lean'];
  function intentFor(text,card={}){
    const value=text.toLocaleLowerCase('es');
    if(/hola|soy nia|asistente de inteligencia/.test(value))return 'welcome';
    if(/gracias|ya puedes|completaste|felicita|sin errores/.test(value))return 'close';
    if(/por ejemplo|imagina|puedes decir|en este caso/.test(value)||(card.details?.example&&value.includes(card.details.example.toLocaleLowerCase('es'))))return 'steps';
    if(/elegiste|en cambio|pero |mientras que|respuesta correcta/.test(value))return 'compare';
    if(/juntas|con calma|equivocar|oportunidad|acompañ/.test(value))return 'support';
    if(/paso a paso|primero|después|luego/.test(value))return 'steps';
    return 'explain';
  }
  function create(avatar,env=root){
    let intent='explain',lastVoice=-Infinity,lastPose='',lastBeat=-1,phrase=0,reduced=false;
    const media=env.matchMedia?.('(prefers-reduced-motion: reduce)');
    reduced=Boolean(media?.matches);
    const now=()=>env.performance.now();
    function apply(name,beat=0){
      if(reduced)name='idle';
      if(name===lastPose&&beat===lastBeat)return;
      lastPose=name;lastBeat=beat;avatar.dataset.gesture=name;
      const pose=POSES[name]||POSES.idle;
      KEYS.forEach((key,i)=>{
        // Only a small secondary emphasis, never repeated large arm swings.
        const emphasis=(name==='steps'&&i===3)?beat*3:(i===4&&name!=='idle'&&name!=='pause'?beat*.55:0);
        avatar.style.setProperty('--'+key,(pose[i]+emphasis)+'deg');
      });
      avatar.dataset.gestureActive=String(!['idle','pause'].includes(name));
    }
    function setIntent(value){intent=POSES[value]?value:'explain';phrase=now();}
    function voice(active,time=now()){
      if(active)lastVoice=time;
      // Closed lips for M/B/P and tiny word gaps must not reset the arms.
      if(time-lastVoice<230){
        const beat=Math.sin((time-phrase)/850)>.55?1:0;
        apply(intent,beat);
      }else apply('pause');
    }
    function rest(){lastVoice=-Infinity;apply('pause');}
    function finish(){lastVoice=-Infinity;apply('close');}
    function stop(){lastVoice=-Infinity;apply('idle');}
    const change=event=>{reduced=event.matches;lastPose='';stop();};
    media?.addEventListener?.('change',change);
    function dispose(){stop();media?.removeEventListener?.('change',change);}
    stop();return {setIntent,voice,rest,finish,stop,dispose};
  }
  const api={create,intentFor,POSES};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NiaGestures=api;
})(typeof window!=='undefined'?window:globalThis);
