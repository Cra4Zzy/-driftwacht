import assert from 'node:assert/strict';
import {patrol,encounter,toggleAttack,step,readout} from '../encounter.js';
import {npcPose,createStreuner} from '../streuner.js';
import {sourceRect} from '../ship.js';
import {spawn} from '../flight.js';
const frames=new Set();
for(let i=0;i<2800;i++){
 const a=patrol(i/100),b=patrol(i/100+.001);
 const {frame,dx,dy}=npcPose(a.heading);
 frames.add(frame);
 const distance=Math.hypot(b.x-a.x,b.y-a.y);
 assert.ok(((b.x-a.x)*dx+(b.y-a.y)*dy)/distance/Math.hypot(dx,dy)>Math.cos(3.7*Math.PI/180));
 for(const hd of [true,false]){
  const [x,y,w,h]=sourceRect(frame,hd);
  assert.ok(Math.max(x+w,y+h)<=(hd?3072:2048));
 }
}
assert.equal(frames.size,64);
assert.ok(Math.hypot(patrol(28).x-patrol(0).x,patrol(28).y-patrol(0).y)<1e-8);
assert.deepEqual([0,1,2,3].map(i=>npcPose(i*Math.PI/2).frame),[16,32,48,0]);
globalThis.Image=class {naturalWidth=2048;async decode(){}};
const npc=createStreuner(),pilot=spawn(),view={pilot,w:900,h:650,zoom:1,dpr:1,scale:1};
const draws=[],names=[];
const ctx=new Proxy({
 createLinearGradient(){return {addColorStop(){}}},
 drawImage(img,...args){draws.push([img.src,...args])},
 fillText(t){names.push(t)}
},{get:(target,key)=>target[key]||(()=>{})});
assert.equal(npc.draw(ctx,view),true);
assert.equal(draws[0][3],256);
await Promise.resolve();
assert.equal(npc.draw(ctx,view),true);
assert.equal(draws[1][3],768);
assert.equal(draws[1][7],127);
assert.match(names[0],/Streuner/);
assert.equal(npc.select(0,0),false);
assert.equal(npc.select(450+npc.state.x-pilot.x,325+npc.state.y-pilot.y),true);
assert.equal(npc.attack(pilot),'Laser aktiv');
npc.tick(pilot,.033);
assert.equal(npc.state.shield,400);
for(let i=0;i<5;i++)npc.tick(pilot,.033);
assert.equal(npc.state.shield,370);
npc.clear();
assert.equal(npc.state.attacking,false);
pilot.x=0;
assert.equal(npc.draw(ctx,view),false);
assert.equal(draws.length,2);
npc.close();
const e=encounter(),p=spawn();
assert.equal(toggleAttack(e,p),'Zuerst ein Ziel wählen');
for(let i=0;i<100;i++)step(e,p,.05);
assert.equal(e.pilotShield,1000);
e.selected=true;
toggleAttack(e,p);
for(let i=0;i<10;i++)step(e,p,.05,()=>.9999);
assert.equal(e.pilotShield,980);
assert.equal(e.hp+e.shield,1140);
assert.equal(p.heading,Math.atan2(e.y-p.y,e.x-p.x));
for(let i=0;i<300&&e.hp;i++)step(e,p,.05,()=>0);
assert.equal(e.hp,0);
assert.equal(e.ammo,980);
assert.equal(e.selected,false);
assert.equal(e.attacking,false);
assert.equal(readout(e).credits,400);
for(let i=0;i<125;i++)step(e,p,.05);
assert.equal(e.hp,800);
assert.equal(e.shield,400);
assert.equal(e.kills,1);
e.selected=true;
toggleAttack(e,p);
p.x=0;
assert.match(step(e,p,.01),/Reichweite/);
assert.equal(e.attacking,false);
