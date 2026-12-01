/* Nia uses one continuous textured surface. Shared mesh vertices bend the
   illustration without cutting elbows, duplicating skin or masking the dress. */
(function(root,factory){
 const api=factory();
 if(typeof module==='object'&&module.exports)module.exports=api;
 else {root.NiaSurface=api;const avatar=root.document.getElementById('avatar');
  if(avatar){const surface=api.mount(avatar,root);root.addEventListener('pagehide',()=>surface.dispose(),{once:true});}}
})(typeof window==='undefined'?globalThis:window,function(){
 'use strict';
 const W=1024,H=1536,DEG=Math.PI/180;
 const smooth=(a,b,v)=>{const t=Math.max(0,Math.min(1,(v-a)/(b-a)));return t*t*(3-2*t);};
 function weights(x,y){
  const bottom=smooth(430,475,y)*(1-smooth(600,625,y));
  // Follow the gap between each arm and the widening skirt. The fabric is
  // outside the deformation field, including triangles along its silhouette.
  const inset=50*smooth(500,615,y);
  const left=(1-smooth(387-inset,405-inset,x))*Math.max(smooth(447,515,y),1-smooth(287,337,x))*bottom;
  const right=smooth(610+inset,628+inset,x)*Math.max(smooth(447,515,y),smooth(687,737,x))*bottom;
  // Spread the bend along the arm rather than rotating across a sharp elbow line.
  const lt=((x-350)*-27+(y-493)*64)/(27*27+64*64);
  const rt=((x-653)*34+(y-493)*64)/(34*34+64*64);
  const le=Math.max(smooth(.2,1.8,lt),1-smooth(255,305,x));
  const re=Math.max(smooth(.2,1.8,rt),smooth(715,765,x));
  const head=(1-smooth(265,358,y))*smooth(225,270,x)*(1-smooth(700,745,x));
  return [left,right,le,re,head];
 }
 function rotate(x,y,cx,cy,angle){const c=Math.cos(angle),s=Math.sin(angle);return [cx+(x-cx)*c-(y-cy)*s,cy+(x-cx)*s+(y-cy)*c];}
 function deform(x,y,w,pose){
  let p=[x,y];
  if(w[0]>0){p=rotate(x,y,323,557,pose[2]*DEG*w[2]*w[0]);p=rotate(p[0],p[1],350,493,pose[0]*DEG*w[0]);}
  else if(w[1]>0){p=rotate(x,y,687,557,pose[3]*DEG*w[3]*w[1]);p=rotate(p[0],p[1],653,493,pose[1]*DEG*w[1]);}
  if(w[4]>0)p=rotate(p[0],p[1],507,294,pose[4]*DEG*w[4]);
  return p;
 }
 function mesh(step=16){
  const cols=Math.ceil(W/step),rows=Math.ceil(H/step),points=[],uv=[],indices=[];
  for(let r=0;r<=rows;r++)for(let c=0;c<=cols;c++){
   const x=c*W/cols,y=r*H/rows;points.push({x,y,w:weights(x,y)});uv.push(x/W,y/H);
  }
  for(let r=0;r<rows;r++)for(let c=0;c<cols;c++){
   const a=r*(cols+1)+c,b=a+1,d=a+cols+1;indices.push(a,b,d,b,d+1,d);
  }
  return {points,uv:new Float32Array(uv),indices:new Uint16Array(indices)};
 }
 function renderer(canvas,art){
  const gl=canvas.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:true});
  if(!gl)throw Error('WebGL unavailable');
  const shader=(type,source)=>{const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);
   if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;};
  const vert=shader(gl.VERTEX_SHADER,'attribute vec2 position;attribute vec2 uv;varying vec2 tex;void main(){tex=uv;gl_Position=vec4(position.x/512.0-1.0,1.0-position.y/768.0,0.0,1.0);}');
  const frag=shader(gl.FRAGMENT_SHADER,'precision mediump float;varying vec2 tex;uniform sampler2D art;void main(){gl_FragColor=texture2D(art,tex);}');
  const program=gl.createProgram();gl.attachShader(program,vert);gl.attachShader(program,frag);gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  const grid=mesh(),positions=new Float32Array(grid.points.length*2),buffers=[];
  function attribute(name,data,usage){const b=gl.createBuffer();buffers.push(b);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,data,usage);
   const location=gl.getAttribLocation(program,name);gl.enableVertexAttribArray(location);gl.vertexAttribPointer(location,2,gl.FLOAT,false,0,0);return b;}
  const position=attribute('position',positions,gl.DYNAMIC_DRAW);attribute('uv',grid.uv,gl.STATIC_DRAW);
  const elements=gl.createBuffer();buffers.push(elements);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,elements);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,grid.indices,gl.STATIC_DRAW);
  const texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,texture);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,art);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.viewport(0,0,W,H);
  return {
   draw(pose){grid.points.forEach((p,i)=>{const v=deform(p.x,p.y,p.w,pose);positions[i*2]=v[0];positions[i*2+1]=v[1];});
    gl.bindBuffer(gl.ARRAY_BUFFER,position);gl.bufferSubData(gl.ARRAY_BUFFER,0,positions);gl.clear(gl.COLOR_BUFFER_BIT);gl.drawElements(gl.TRIANGLES,grid.indices.length,gl.UNSIGNED_SHORT,0);},
   dispose(){buffers.forEach(b=>gl.deleteBuffer(b));gl.deleteTexture(texture);gl.deleteProgram(program);gl.deleteShader(vert);gl.deleteShader(frag);}
  };
 }
 function mount(avatar,env){
  const canvas=avatar.querySelector('.nia-surface'),artNode=avatar.querySelector('.nia-original');
  let frame=0,paint=null,disposed=false,last='';
  if(!canvas||!artNode)return {dispose(){}};
  const drivers=['left-shoulder','right-shoulder','left-elbow','right-elbow','head'].map(n=>avatar.querySelector('.nia-'+n));
  const angle=node=>{const transform=env.getComputedStyle(node).transform;if(transform==='none')return 0;
   const m=new env.DOMMatrixReadOnly(transform);return Math.atan2(m.b,m.a)/DEG;};
  function fallback(){avatar.dataset.surface='fallback';last='';if(frame)env.cancelAnimationFrame(frame);frame=0;}
  function tick(){
   if(disposed)return;
   if(!env.document.hidden){const pose=drivers.map(angle),key=pose.map(n=>n.toFixed(3)).join(',');
    if(key!==last){paint.draw(pose);last=key;}}
   frame=env.requestAnimationFrame(tick);
  }
  const art=new env.Image();art.onload=()=>{
   if(disposed)return;
   try{canvas.width=W;canvas.height=H;paint=renderer(canvas,art);avatar.dataset.surface='ready';tick();}catch(_){fallback();}
  };
  art.onerror=fallback;art.src=artNode.getAttribute('href');
  const lost=event=>{event.preventDefault();fallback();};canvas.addEventListener('webglcontextlost',lost);
  return {dispose(){disposed=true;if(frame)env.cancelAnimationFrame(frame);art.onload=art.onerror=null;canvas.removeEventListener('webglcontextlost',lost);if(paint)paint.dispose();}};
 }
 return {mesh,weights,deform,mount};
});
