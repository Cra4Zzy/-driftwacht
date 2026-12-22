import {approach} from '../loot.js';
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
p.goal=approach(f,a);
advance(p,.1);
assert.equal(tickField(f,p,.1),undefined);
p.goal=b;tickField(f,p,.1);
assert.equal(f.target,null);
p.goal=approach(f,a);
for(let i=0;i<110&&f.target;i++){
 advance(p,.05);
 const msg=tickField(f,p,.05);
 if(msg)assert.equal(msg,'+1 Endurium');
}
assert.equal(cargo(f).endurium,1);
assert.ok(a.delay>0);
tickField(f,p,55);
assert.ok(!a.delay&&Math.hypot(a.x-p.x,a.y-p.y)>=1450);
f.hold[0]=1499;
p.goal=approach(f,b);
advance(p,3);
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

// Both minerals must use the same vertical intake and delayed credit as cargo.
for(const kind of [0,1]){
 for(const [dx,dy] of [[-300,0],[300,0],[0,-300],[0,300],[0,0]]){
  const rock={kind,x:750,y:800,delay:0};
  const field={rocks:[rock],hold:[0,0],limit:1,random};
  const pilot={x:rock.x+dx,y:rock.y+dy,goal:approach(field,rock)};
  advance(pilot,3);
  assert.equal(pilot.x,rock.x);
  assert.equal(pilot.y,rock.y-124);
  tickField(field,pilot,.99);
  assert.equal(cargo(field).cargo,0);
  assert.equal(rock.delay,0);
  pilot.goal={x:0,y:0};
  tickField(field,pilot,.02);
  assert.equal(field.target,null);
  assert.equal(cargo(field).cargo,0);
  pilot.goal=approach(field,rock);
  advance(pilot,.1);
  for(let i=0;i<60;i++)tickField(field,pilot,1/60);
  assert.equal(field.hold[kind],1);
  assert.ok(rock.delay>0);
  tickField(field,pilot,1);
  assert.equal(cargo(field).cargo,1);
 }
}
