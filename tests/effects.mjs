import assert from 'node:assert/strict';
import {createWake,shot} from '../effects.js';
const lights=[],labels=[],noop=()=>{};
const c={
 save:noop,restore:noop,translate:noop,rotate:noop,scale:noop,
 fillRect:noop,strokeText:noop,
 createRadialGradient(x,y){lights.push([x,y]);return {addColorStop:noop}},
 fillText(text){labels.push([text,this.fillStyle])}
};
const wake=createWake(),p={x:1000,y:500};
const emit=(t,on,dx,dy)=>wake(c,p,p,800,600,1,10,dx,dy,t,on);
assert.equal(emit(0,false,0,0),false);
emit(.1,true,-7,0);
p.x+=16;
lights.length=0;
emit(.15,true,0,-7);
assert.deepEqual(lights,[[314,300],[400,230]]);
lights.length=0;
assert.ok(emit(.3,false,0,0));
assert.equal(lights.length,2);
assert.equal(emit(.58,false,0,0),false);
for(const enemy of [false,true]){
 for(const miss of [false,true]){
  const fire=age=>shot(c,{age,damage:60,miss},0,0,310,0,1,enemy);
  lights.length=0;
  fire(.1);
  assert.equal(lights.length,6);
  lights.length=0;
  fire(.18);
  assert.equal(lights.length,miss?0:2);
  assert.deepEqual(labels.at(-1),[miss?'MISS':'60',enemy?'#be7aff':'#ff2525']);
 }
}
console.log('Exhaust history, fading, laser echoes, hits, misses and damage colors OK');
