const assert=require('node:assert/strict');
const E=require('../gestation_game/engine.js');
const stages=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
const {foodIcon,careIcon}=require('../gestation_game/icons.js');
for(const stage of stages)for(const food of stage.foods){const icon=careIcon(food.icon);assert(icon.includes('<svg'));assert(!icon.includes('<script'));}
let state=E.fresh();
assert.equal(E.choose(state,stages,0),state,'Must start before choosing');
state.started=true;
assert.equal(E.next(state,stages),state,'Cannot skip an unfinished stage');
assert.equal(E.choose(state,stages,-1),state);
for(let stage=0;stage<5;stage++){
  assert.equal(state.stage,stage);
  for(let i=0;i<stages[stage].foods.length;i++){
    state=E.choose(state,stages,i);
    assert.equal(E.choose(state,stages,i),state,'Duplicate choice cannot change score');
    assert.deepEqual(E.restore(JSON.stringify(state),stages),state,'Progress must restore');
  }
  assert.equal(E.stats(state,stages).ready,true);
  state=E.next(state,stages);
  assert.deepEqual(E.restore(JSON.stringify(state),stages),state,'Stage transition must restore');
}
assert.equal(state.done,true);
assert.equal(E.stats(state,stages).good,25);
assert.equal(E.stats(state,stages).errors,20);
assert.equal(E.choose(state,stages,0),state,'Finished games cannot score');
assert.equal(E.risk(null),'Por evaluar');
for(const [percentage,label]of [[0,'alto'],[60,'alto'],[69.99,'alto'],[70,'leve'],[89.99,'leve'],[90,'Sin'],[100,'Sin']])assert(E.risk(percentage).includes(label));
assert.equal(E.stats(E.fresh(),stages).accuracy,null);
assert.deepEqual(E.restore('{bad json',stages),E.fresh());
assert.deepEqual(E.restore(JSON.stringify({history:[{stage:4,index:0}],started:true}),stages),E.fresh());
let perfect={...E.fresh(),started:true};
for(const stage of stages){stage.foods.forEach((f,i)=>{if(f.good)perfect=E.choose(perfect,stages,i);});perfect=E.next(perfect,stages);}
assert.equal(perfect.done,true);assert.equal(E.stats(perfect,stages).errors,0);
for(const stage of stages){
  const selected=[stage];let practice={...E.fresh(),started:true};
  assert.equal(E.next(practice,selected),practice,'Selected stage cannot be skipped');
  stage.foods.forEach((f,i)=>{if(f.good)practice=E.choose(practice,selected,i);});
  assert.equal(E.stats(practice,selected).good,5);
  assert.equal(E.stats(practice,selected).accuracy,100);
  practice=E.next(practice,selected);
  assert.equal(practice.done,true,'Every selected stage finishes without visiting another stage');
  assert.equal(practice.stage,0);
  assert.deepEqual(E.restore(JSON.stringify(practice),selected),practice);
  assert.equal(E.choose(practice,selected,5),practice,'Finished selected stage cannot add errors');
}
console.log('Five stage-specific routes, full catalogue, persistence and risk boundaries passed.');
