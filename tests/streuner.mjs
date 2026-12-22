import {arm} from './armed.mjs';
import assert from 'node:assert/strict';
import {encounter,toggleAttack,step,readout,selectTarget} from '../encounter.js';
import {createStreuner} from '../streuner.js';
import {createMixer,npcPose,npcPixels,npcRect} from '../streuner-frames.js';
import {spawn} from '../flight.js';

const near={x:14800,y:5600};
const frames=new Set();
for(let i=0;i<2800;i++){
 const heading=i*Math.PI/1400;
 const {frame,dx,dy}=npcPose(heading);
 frames.add(frame);
 assert.ok((Math.cos(heading)*dx+Math.sin(heading)*dy)/Math.hypot(dx,dy)>Math.cos(.02*Math.PI/180));
 for(const hd of [true,false]){
  const [x,y,w,h]=npcRect(frame,hd);
  assert.ok(x+w<=(hd?4096:2560)&&y+h<=(hd?2048:1280));
 }
}
assert.equal(frames.size,128);
assert.deepEqual([0,1,2,3].map(i=>npcPose(i*Math.PI/2).frame),[32,64,96,0]);
globalThis.Image=class {complete=true;naturalWidth=2560;async decode(){}};
let roll=0;
const npc=createStreuner(()=>roll),pilot=spawn(),view={pilot,w:900,h:650,zoom:1,dpr:1,scale:1};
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
arm(npc.state);
const [a,b]=npc.state.mobs;
npc.state.mobs=[a,b];
Object.assign(pilot,near);
Object.assign(a,{x:pilot.x+150,y:pilot.y});
Object.assign(b,{x:pilot.x-260,y:pilot.y});
assert.equal(npc.draw(ctx,view),true);
assert.equal(tiles[0][2],160);
await Promise.resolve();
assert.equal(npc.draw(ctx,view),true);
assert.equal(tiles.at(-1)[2],512);
assert.equal(draws[1][3],80);
assert.match(names[0],/Streuner/);
assert.equal(npc.select(0,0),false);
assert.equal(draws.length,4);
npc.target();
assert.equal(npc.state.selected,a);
npc.target();
assert.equal(npc.state.selected,b);
assert.equal(npc.select(600,325),true);
assert.equal(npc.state.selected,a);
assert.match(npc.attack(spawn()),/Schutzzone/);
assert.equal(npc.attack(pilot),'Laser aktiv');
npc.tick(pilot,.033);
assert.equal(a.shield,400);
assert.ok(npc.select(190,325));
assert.equal(npc.state.attacking,false);
assert.equal(npc.state.selected,b);
for(let i=0;i<5;i++)npc.tick(pilot,.033);
assert.equal(a.shield,370);
assert.equal(b.shield,400);
npc.clear();
assert.equal(npc.state.selected,null);
pilot.x=0;
assert.equal(npc.draw(ctx,view),false);
assert.equal(draws.length,4);
npc.close();
assert.equal(npc.select(190,325),false);

const e=arm(encounter()),p={...spawn(),...near},m=e.mobs[0];
Object.assign(m,{x:p.x+300,y:p.y,goal:{x:p.x-1500,y:p.y}});
assert.equal(toggleAttack(e,p),'Zuerst ein Ziel wählen');
for(let i=0;i<80;i++)step(e,p,.05);
assert.equal(e.pilotShield,1000);
assert.equal(m.following,false);
assert.ok(m.x<p.x);
selectTarget(e,m);
assert.equal(toggleAttack(e,p),'Laser aktiv');
const rolls=[0,.9999,0];
for(let i=0;i<10;i++)step(e,p,.05,()=>rolls.shift()??0);
assert.equal(e.pilotShield,980);
assert.equal(m.hp+m.shield,1140);
assert.equal(p.heading,Math.atan2(m.y-p.y,m.x-p.x));
for(let i=0;i<300&&m.hp;i++)step(e,p,.05,()=>0);
assert.equal(m.hp,0);
assert.equal(e.ammo,980);
assert.equal(e.selected,null);
assert.equal(e.attacking,false);
assert.equal(readout(e).credits,400);
for(let i=0;i<119;i++)step(e,p,.05);
assert.equal(m.hp,0);
step(e,p,.05);
assert.equal(m.hp,800);
assert.equal(m.shield,400);
assert.ok(Math.hypot(m.x-p.x,m.y-p.y)>=1300);
assert.equal(e.kills,1);
selectTarget(e,m);
Object.assign(p,{x:m.x,y:m.y});
toggleAttack(e,p);
p.x=m.x+1500;
assert.match(step(e,p,.01),/Reichweite/);
assert.equal(e.attacking,false);

// Capture subpixel movement for the full range of frame rates.
for(const fps of [30,60,90,120,144]){
 const unit=createStreuner(),pilot={...spawn(),...near};
 const enemy=unit.state.mobs[0];
 unit.state.mobs=[enemy];
 Object.assign(enemy,{x:pilot.x+410,y:pilot.y,goal:{x:pilot.x-500,y:pilot.y}});
 let last=enemy.x;
 for(let i=1;i<=fps/2;i++){
  unit.tick(pilot,1/fps);
  unit.draw(ctx,{...view,pilot});
  const [_,left,top]=draws.at(-1);
  assert.ok(Math.abs(left+40-450+pilot.x-enemy.x)<1e-7);
  assert.ok(Math.abs(top+40-325+pilot.y-enemy.y)<1e-7);
  assert.ok(Math.abs(last-enemy.x-96/fps)<1e-7);
  last=enemy.x;
 }
}
for(const angle of [1e-7,-1e-7]){
 const pose=npcPose(-Math.PI/2+angle);
 assert.ok(pose.frame===0||pose.next===0);
}
assert.equal(npcPixels(1916,944,1.5,1),138);
const ship=arm(encounter()),target={...spawn(),...near},enemy=ship.mobs[0];
Object.assign(enemy,{x:target.x+200,y:target.y});
selectTarget(ship,enemy);
toggleAttack(ship,target);
let old=enemy.visualHeading;
for(let i=0;i<60;i++){
 step(ship,target,1/60);
 assert.ok(Math.abs(old-enemy.visualHeading)<=7/60+1e-8);
 old=enemy.visualHeading;
}
assert.ok(Math.cos(enemy.visualHeading-enemy.heading)>.999);
const cold=createMixer();
assert.equal(cold(npcPose(0),92,[],{complete:false,naturalWidth:2560}),null);
assert.equal(cold(npcPose(0),92,[],{complete:true,naturalWidth:0}),null);

// Resolve the roll once at launch, even when the target changes.
import {snapshot,combatSounds} from '../sector-audio.js';
const fight=createStreuner(()=>roll);
const world=arm(fight.state),foe=world.mobs[0],player={...near};
world.mobs=[foe];
Object.assign(foe,{x:player.x+180,y:player.y});
selectTarget(world,foe);
fight.attack(player);
roll=.8;
let prev=snapshot(world);
fight.tick(player,.01);
assert.ok(foe.pulse.miss);
assert.equal(world.ammo,999);
assert.deepEqual(combatSounds(prev,world,player).map(a=>a[0]),['laser']);
fight.clear();
prev=snapshot(world);
roll=0;
for(let i=0;i<4;i++)fight.tick(player,.05);
assert.deepEqual(combatSounds(prev,world,player),[]);
assert.equal(foe.hp+foe.shield,1200);
assert.equal(world.kills,0);
const screen={...view,pilot:player};
fight.draw(ctx,screen);
fight.drawShots(ctx,screen.w,screen.h);
assert.ok(names.includes('MISS'));
roll=.99;
prev=snapshot(world);
for(let i=0;i<9;i++)fight.tick(player,.05);
assert.ok(foe.reply.miss);
assert.equal(world.pilotShield,1000);
assert.equal(world.pilotHull,256000);
assert.deepEqual(combatSounds(prev,world,player).map(a=>a[0]),['hiss']);
names.length=0;
fight.draw(ctx,screen);
fight.drawShots(ctx,screen.w,screen.h);
assert.equal(names.filter(n=>n==='MISS').length,2);
roll=.79999;
selectTarget(world,foe);
fight.attack(player);
fight.tick(player,.05);
assert.equal(foe.pulse.miss,false);
