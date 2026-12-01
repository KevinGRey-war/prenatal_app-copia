const {strict:assert}=require('node:assert');
const {mesh,weights,deform,mount}=require('../prenatal_tutor/surface_motion.js');
const {POSES}=require('../prenatal_tutor/gesture_motion.js');
const grid=mesh();
for(const point of grid.points){
 const {x,y,w}=point;
 assert(w.every(v=>Number.isFinite(v)&&v>=0&&v<=1));
 const neutral=deform(x,y,w,[0,0,0,0,0]);
 assert(Math.abs(neutral[0]-x)<1e-9&&Math.abs(neutral[1]-y)<1e-9);
 for(const pose of Object.values(POSES)){
  for(const t of [0,.25,.5,.75,1]){
   const animated=deform(x,y,w,pose.map((n,i)=>POSES.idle[i]+t*(n-POSES.idle[i])));
   assert(animated.every(Number.isFinite),'All intermediate poses must remain finite');
   if(y>=650)assert.deepEqual(animated,[x,y],'Dress and feet must never bend with the arms');
  }
 }
}
assert(grid.indices.every(i=>i<grid.points.length),'All triangles share valid vertices');
for(const [x,y] of [[420,550],[398,585],[387,610],[610,580],[625,610]]){
 for(const pose of Object.values(POSES))assert.deepEqual(deform(x,y,weights(x,y),pose),[x,y],
  'The upper skirt silhouette must stay intact next to both elbows');
}
const left=deform(140,520,weights(140,520),POSES.idle);
const right=deform(870,520,weights(870,520),POSES.idle);
assert(left[1]>600&&right[1]>600,'Hands rest below the waist');
const support=deform(870,520,weights(870,520),POSES.support);
assert(support[0]<870&&support[1]<500,'Support gesture raises an open palm gently inward');

// Missing graphics support must keep the complete original illustration visible.
let art,loss,frame=0;
class Image{constructor(){art=this;}}
const canvas={getContext:()=>null,addEventListener:(_,fn)=>loss=fn,removeEventListener:()=>{loss=null;}};
const avatar={dataset:{},querySelector:s=>s==='.nia-surface'?canvas:s==='.nia-original'?{getAttribute:()=>'/nia.png'}:{}};
const fallback=mount(avatar,{Image,requestAnimationFrame:()=>++frame,cancelAnimationFrame(){}});
art.onload();assert.equal(avatar.dataset.surface,'fallback');assert.equal(frame,0);
fallback.dispose();assert.equal(art.onload,null);assert.equal(loss,null);
const disposed=mount(avatar,{Image});const pending=art.onload;disposed.dispose();pending();
assert.equal(frame,0,'Unmounting before the artwork loads must not start rendering');
console.log('Nia surface: intact dress, continuous mesh, pose transitions and graphics fallback passed');
