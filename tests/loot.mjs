import assert from 'node:assert/strict';
import {createLootView,createLoot,dropLoot,approach,fits,tickLoot} from '../loot.js';
import {encounter,step,readout} from '../encounter.js';
import {snapshot} from '../sector-audio.js';
import {advance} from '../flight.js';

const p={x:12800,y:4480},e=encounter(),loot=createLoot();
const field={hold:[0,0],limit:1500};
const m=e.mobs[0];
e.mobs=[m];
Object.assign(m,{x:p.x+300,y:p.y,hp:1,shield:0,pulse:{age:.14,damage:60}});
const before=snapshot(e);
step(e,p,.04);
dropLoot(loot,before,e.mobs);
dropLoot(loot,snapshot(e),e.mobs);
assert.equal(loot.boxes.length,1);
assert.deepEqual(field.hold,[0,0]);
const r=readout(e);
assert.deepEqual([r.credits,r.experience,r.honor,r.iridium],[400,400,2,1]);
const b=loot.boxes[0];
m.x+=500;
assert.equal(b.x,p.x+300);
p.goal=approach(loot,b);
advance(p,.1);
assert.equal(tickLoot(loot,field,p,.1),false);
loot.target=null;
p.goal=null;
assert.equal(tickLoot(loot,field,p,1),false);
p.goal=approach(loot,b);
advance(p,2);
assert.equal(p.goal,null);
assert.equal(tickLoot(loot,field,p,.59),false);
assert.deepEqual(field.hold,[0,0]);
field.hold=[1490,10];
assert.equal(fits(field),false);
field.hold=[1481,0];
assert.equal(fits(field),false);
assert.equal(tickLoot(loot,field,p,.02),false);
assert.equal(loot.boxes.length,1);
field.hold=[1480,0];
assert.ok(fits(field));
p.goal=approach(loot,b);
advance(p,.1);
for(let i=0;i<36;i++)assert.equal(tickLoot(loot,field,p,1/60),i===35);
assert.equal(tickLoot(loot,field,p,1),false);
assert.deepEqual(field.hold,[1490,10]);
assert.equal(loot.boxes.length,0);
dropLoot(loot,before,e.mobs);
tickLoot(loot,field,p,120);
assert.equal(loot.boxes.length,0);
console.log('Drop, rewards, rerouting, cargo limits, single pickup and expiry OK');

// The pods stay at the drop point while fading, then only dust remains.
globalThis.Image=class {naturalWidth=1536};
const view=createLootView(),images=[],positions=[];
const noop=()=>{};
let angle;
const ctx={save:noop,restore:noop,rotate:a=>{angle=a},scale:noop,fillRect:noop,
 translate:(x,y)=>positions.push([x,y]),drawImage:image=>images.push(image.src),
 createRadialGradient:()=>({addColorStop:noop})};
const box={x:0,y:88,age:1};
const drops={boxes:[box],target:null,elapsed:0};
const ship={x:0,y:0};
view.draw(ctx,drops,ship,800,600,1);
assert.equal(view.at(400,388),box);
drops.target=box;
for(const elapsed of [.15,.45]){
 drops.elapsed=elapsed;
 images.length=0;positions.length=0;
 view.draw(ctx,drops,ship,800,600,1);
 assert.equal(view.at(400,388),undefined);
 assert.ok(view.capture(ctx,drops,ship,800,600,1));
 assert.equal(angle,Math.PI/2);
 assert.equal(images.length,elapsed===.15?2:1);
 if(elapsed===.15)assert.deepEqual(positions[0],[400,388]);
 assert.match(images.at(-1),/tractor/);
}

// Even a click from alongside or directly below ends in a vertical pickup.
for(const y of [75,4500]){
 for(const [dx,dy] of [[-300,0],[300,0],[0,-75],[0,300],[0,0]]){
  const cargo={x:1000,y,age:0};
  const state=createLoot();
  state.boxes.push(cargo);
  const player={x:1000+dx,y:y+dy,goal:approach(state,cargo)};
  const hold={hold:[0,0],limit:20};
  advance(player,3);
  assert.equal(player.x,cargo.x);
  assert.equal(player.y,Math.max(0,y-88));
  assert.ok(player.y<cargo.y);
  assert.equal(tickLoot(state,hold,player,.6),true);
  assert.deepEqual(hold.hold,[10,10]);
 }
}
