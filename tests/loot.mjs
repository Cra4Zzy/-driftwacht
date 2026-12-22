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
assert.equal(tickLoot(loot,field,p,.99),false);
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
for(let i=0;i<60;i++)assert.equal(tickLoot(loot,field,p,1/60),i===59);
assert.equal(tickLoot(loot,field,p,1),false);
assert.deepEqual(field.hold,[1490,10]);
assert.equal(loot.boxes.length,0);
dropLoot(loot,before,e.mobs);
tickLoot(loot,field,p,120);
assert.equal(loot.boxes.length,0);
console.log('Drop, rewards, rerouting, cargo limits, single pickup and expiry OK');

import {drawTractor,lift} from '../tractor.js';
import {pose} from '../ship.js';
globalThis.Image=class {naturalWidth=1536};
const noop=()=>{},gradient=()=>({addColorStop:noop});
const images=[],view=createLootView();
const ctx=new Proxy({drawImage:image=>images.push(image.src),createRadialGradient:gradient,
 createLinearGradient:gradient},{get:(target,k)=>target[k]??noop});
const box={x:0,y:124,age:1};
const drops={boxes:[box],target:null,elapsed:0};
const ship={x:0,y:0};
view.draw(ctx,drops,ship,800,600,1);
assert.equal(view.at(400,424),box);
drops.target=box;
for(const elapsed of [.15,.45,.72,.98]){
 drops.elapsed=elapsed;
 images.length=0;
 view.draw(ctx,drops,ship,800,600,1);
 assert.equal(view.at(400,424),undefined);
 assert.equal(images.length,0);
 assert.ok(drawTractor(ctx,drops,ship,800,600,1,210,pose(0),view,1000));
 assert.equal(images.length,elapsed<.93?1:0);
 if(images.length)assert.match(images[0],/crate/);
 assert.equal(box.y,124);
}
for(const fps of [30,60,144]){
 const state=createLoot(),hold={hold:[0,0],limit:20};
 state.boxes.push(box);
 approach(state,box);
 let prev=lift(0);
 for(let i=1;i<=fps;i++){
  const next=lift(i/fps);
  assert.ok(next.travel>=prev.travel&&next.scale<=prev.scale);
  assert.equal(tickLoot(state,hold,ship,1/fps),i===fps);
  prev=next;
 }
 assert.equal(prev.power,0);
 assert.equal(prev.travel,1);
 assert.equal(prev.alpha,0);
 assert.deepEqual(hold.hold,[10,10]);
}
assert.equal(drawTractor(ctx,drops,{goal:{}},800,600,1,210,pose(0),view,0),false);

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
  assert.equal(player.y,Math.max(0,y-124));
  assert.ok(player.y<cargo.y);
  assert.equal(tickLoot(state,hold,player,1),true);
  assert.deepEqual(hold.hold,[10,10]);
 }
}

// Exercise the projected attachment point and actual cargo path in all K2 poses.
for(let frame=0;frame<64;frame++){
 const a=frame*Math.PI/32,orientation=pose(Math.atan2(-.7*Math.cos(a),Math.sin(a)));
 for(const s of [.75,1,1.5,2160/650]){
  let last=Infinity;
  for(const elapsed of [0,.28,.48,.68,.85]){
   let x=0,y=0,rotation=0,scale=1,seen=false;
   const stack=[];
   const transform=Object.create(ctx);
   Object.assign(transform,{
    save(){stack.push([x,y,rotation,scale])},
    restore(){[x,y,rotation,scale]=stack.pop()},
    translate(u,v){
     x+=scale*(u*Math.cos(rotation)-v*Math.sin(rotation));
     y+=scale*(u*Math.sin(rotation)+v*Math.cos(rotation));
    },
    scale(k){scale*=k},rotate(r){rotation+=r}
   });
   const material={carried(){
    seen=true;
    if(!elapsed)assert.ok(Math.hypot(x-400,y-300-124*s)<1e-6);
    assert.ok(y<last);
    last=y;
   }};
   drawTractor(transform,{target:box,elapsed},ship,800,600,s,Math.min(256,222*s),orientation,material,0,true);
   assert.ok(seen);
   assert.equal(stack.length,0);
  }
 }
}
