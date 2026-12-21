import assert from 'node:assert/strict';
import {patrol,encounter,toggleAttack,step,readout} from '../encounter.js';
import {createStreuner} from '../streuner.js';
import {createMixer,npcPose,npcPixels,npcRect} from '../streuner-frames.js';
import {spawn} from '../flight.js';
import {station} from '../station.js';
const near={x:patrol(0).x-240,y:station.y};
const frames=new Set();
for(let i=0;i<2800;i++){
 const a=patrol(i/100),b=patrol(i/100+.001);
 const {frame,dx,dy}=npcPose(a.heading);
 frames.add(frame);
 const distance=Math.hypot(b.x-a.x,b.y-a.y);
 assert.ok(((b.x-a.x)*dx+(b.y-a.y)*dy)/distance/Math.hypot(dx,dy)>Math.cos(.02*Math.PI/180));
 for(const hd of [true,false]){
  const [x,y,w,h]=npcRect(frame,hd);
  assert.ok(x+w<=(hd?4096:2560)&&y+h<=(hd?2048:1280));
 }
}
assert.equal(frames.size,128);
assert.ok(Math.hypot(patrol(28).x-patrol(0).x,patrol(28).y-patrol(0).y)<1e-8);
assert.deepEqual([0,1,2,3].map(i=>npcPose(i*Math.PI/2).frame),[32,64,96,0]);
globalThis.Image=class {complete=true;naturalWidth=2560;async decode(){}};
const npc=createStreuner(),pilot=spawn(),view={pilot,w:900,h:650,zoom:1,dpr:1,scale:1};
const draws=[],names=[],tiles=[];
globalThis.document={createElement(){
 const canvas={};
 canvas.getContext=()=>({canvas,clearRect(){},drawImage(source,...args){
  if(source.src)tiles.push(args);
 }});
 return canvas;
}};
const ctx=new Proxy({
 createRadialGradient(){return {addColorStop(){}}},
 createLinearGradient(){return {addColorStop(){}}},
 drawImage(img,...args){draws.push([img.src,...args])},
 fillText(t){names.push(t)}
},{get:(target,key)=>target[key]||(()=>{})});
assert.equal(npc.draw(ctx,view),false);
assert.equal(npc.draw(ctx,{...view,w:1912,h:944,scale:944/650,pilot:{x:10700,y:6300}}),false);
assert.equal(draws.length,0);
Object.assign(pilot,near);
assert.equal(npc.draw(ctx,view),true);
assert.equal(tiles[0][2],160);
await Promise.resolve();
assert.equal(npc.draw(ctx,view),true);
assert.equal(tiles.at(-1)[2],512);
assert.equal(draws[1][3],80);
assert.match(names[0],/Streuner/);
assert.equal(npc.select(0,0),false);
assert.equal(npc.select(450+npc.state.x-pilot.x,325+npc.state.y-pilot.y),true);
assert.match(npc.attack(spawn()),/Schutzzone/);
pilot.x+=100;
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
Object.assign(p,{x:near.x+100,y:near.y});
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

// Subpixel movement must advance on each display refresh, regardless of frequency.
for(const fps of [30,60,90,120,144]){
 const unit=createStreuner(),pilot={...spawn(),...near};
 let last=patrol(0);
 for(let i=1;i<=fps*3;i++){
  unit.tick(pilot,1/fps);
  unit.draw(ctx,{...view,pilot});
  const [_,left,top]=draws.at(-1),expected=patrol(i/fps);
  assert.ok(Math.abs(left+40-450+pilot.x-expected.x)<1e-7);
  assert.ok(Math.abs(top+40-325+pilot.y-expected.y)<1e-7);
  assert.ok(Math.hypot(expected.x-last.x,expected.y-last.y)>33/fps);
  last=expected;
 }
}
for(const angle of [1e-7,-1e-7]){
 const pose=npcPose(-Math.PI/2+angle);
 assert.ok(pose.frame===0||pose.next===0);
}
assert.equal(npcPixels(1916,944,1.5,1),138);
const ship=encounter(),target=spawn();
Object.assign(target,{x:near.x+100,y:near.y});
ship.selected=true;
toggleAttack(ship,target);
let old=ship.visualHeading;
for(let i=0;i<60;i++){
 step(ship,target,1/60);
 assert.ok(Math.abs(old-ship.visualHeading)<=7/60+1e-8);
 old=ship.visualHeading;
}
assert.ok(Math.cos(ship.visualHeading-ship.heading)>.999);

const cold=createMixer();
assert.equal(cold(npcPose(0),92,[],{complete:false,naturalWidth:2560}),null);
assert.equal(cold(npcPose(0),92,[],{complete:true,naturalWidth:0}),null);
