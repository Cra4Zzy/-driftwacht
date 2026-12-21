import assert from 'node:assert/strict';
import {createField,cargo,tickField} from '../ore.js';
import {spawn,advance} from '../flight.js';
import {protectedAt} from '../station.js';
let seed=101;
const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const f=createField(random),p=spawn();
assert.equal(f.limit,1500);
assert.equal(createField(random,'phoenix').limit,100);
assert.equal(f.rocks.length,362);
for(const a of f.rocks){
 assert.ok(!protectedAt(a));
 assert.ok(f.rocks.filter(b=>Math.hypot(a.x-b.x,a.y-b.y)<320).length<=2);
}
const [a,b]=f.rocks;
f.target=p.goal=a;
advance(p,.1);
assert.equal(tickField(f,p,.1),undefined);
p.goal=b;tickField(f,p,.1);
assert.equal(f.target,null);
f.target=p.goal=a;
for(let i=0;i<100&&p.goal;i++){
 advance(p,.05);
 const msg=tickField(f,p,.05);
 if(msg)assert.equal(msg,'+1 Endurium');
}
assert.equal(cargo(f).endurium,1);
assert.ok(a.delay>0);
tickField(f,p,55);
assert.ok(!a.delay&&Math.hypot(a.x-p.x,a.y-p.y)>=1450);
f.hold[0]=1499;
f.target=p.goal=b;
Object.assign(p,{x:b.x,y:b.y});
assert.equal(tickField(f,p,0),'Laderaum voll');
assert.equal(b.delay,0);
assert.equal(cargo(f).cargo,1500);

import {oreFrame} from '../ore.js';
const frames=new Set();
for(const kind of [0,1])for(const variant of [0,1,2]){
 const rock={kind,variant,phase:0},period=3100+310*variant;
 for(let i=0;i<48;i++){
  const {base,frame,next,weight}=oreFrame(rock,(i+.5)*period/48);
  frames.add(base+frame);
  assert.equal(frame,i);
  assert.equal(next,(i+1)%48);
  assert.ok(Math.abs(weight-.5)<1e-8);
 }
 assert.deepEqual(oreFrame(rock,period),oreFrame(rock,0));
}
assert.equal(frames.size,288);
