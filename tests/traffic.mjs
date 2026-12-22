import {arm} from './armed.mjs';
import assert from 'node:assert/strict';
import {encounter,step,selectTarget,toggleAttack,readout} from '../encounter.js';
import {clearPath,npcSpeed,population,respawnDelay} from '../traffic.js';
import {station} from '../station.js';
import {spawn,width,height,unit,viewHeight} from '../flight.js';

let seed=1909;
const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const e=arm(encounter(random)),pilot=spawn();
const minDistance=station.radius+16*unit;
assert.equal(clearPath({x:station.x-300,y:station.y+minDistance-1},station.x+300,station.y+minDistance-1),false);
assert.equal(clearPath({x:station.x-300,y:station.y+minDistance+1},station.x+300,station.y+minDistance+1),true);
assert.equal(e.mobs.length,population);
// Stationary camera at 02:56–02:57.5, about 90 px in a 445 px high playfield.
assert.ok(Math.abs(npcSpeed*1.5*445/viewHeight-90)<10);
const snapshot=e.mobs.map(m=>({...m}));
function distribution(){
 const cells=new Set();
 for(const m of e.mobs)cells.add(Math.floor(m.x*4/width)+4*Math.floor(m.y*3/height));
 assert.equal(cells.size,12);
}
distribution();
step(e,pilot,.05);
for(const m of e.mobs)assert.ok(Math.abs(distance(snapshot[m.id],m)-npcSpeed*.05)<1e-7);
for(const m of e.mobs)Object.assign(snapshot[m.id],m);
for(let i=1;i<=3000;i++){
 const angle=i*.009;
 pilot.x=station.x+Math.cos(angle)*(2350+800*Math.sin(i*.02));
 pilot.y=station.y+Math.sin(angle)*(2350+800*Math.sin(i*.02));
 step(e,pilot,.1);

 for(const m of e.mobs){
  assert.ok(m.x>=0&&m.x<=width&&m.y>=0&&m.y<=height);
  assert.ok(distance(m,station)>=minDistance);
  const old=snapshot[m.id];
  assert.ok(distance(old,m)<=npcSpeed*.1+1e-7);
  assert.ok(clearPath(old,m.x,m.y));
  old.x=m.x;old.y=m.y;
  assert.equal(m.following,false);
 }
}
distribution();
assert.equal(e.pilotShield,1000);
assert.equal(e.ammo,1000);

// Two separate kills, shared inventory and independently ticking respawns.
const [a,b]=e.mobs;
Object.assign(pilot,{x:16700,y:3500});
for(const [i,m] of [a,b].entries()){
 Object.assign(m,{x:pilot.x+180*(i?1:-1),y:pilot.y,hp:30,shield:0,following:false});
 selectTarget(e,m);
 assert.equal(toggleAttack(e,pilot),'Laser aktiv');
 for(let n=0;n<30&&m.hp;n++)step(e,pilot,.05,()=>0);
 assert.equal(m.hp,0);
 assert.equal(m.respawn,respawnDelay);
 assert.equal(e.kills,i+1);
}
assert.equal(e.ammo,998);
assert.deepEqual(readout(e),{shield:0,hull:100,laser:4,experience:800,honor:4,credits:800,iridium:2});
assert.ok(a.respawn<b.respawn);
for(let i=0;i<120&&!a.hp;i++)step(e,pilot,.05);
assert.equal(a.hp,800);
assert.equal(b.hp,0);
for(let i=0;i<30;i++)step(e,pilot,.05);
assert.equal(e.mobs.filter(m=>m.hp>0).length,population);
assert.equal(e.kills,2);
assert.ok([a,b].every(m=>m.hp===800&&m.shield===400&&distance(m,station)>=minDistance));
console.log('Population, free flight, buffer, following and staggered respawns OK');

// Four nearby ships keep their own routes through two pilot turns.
function fly(mode){
 const world=arm(encounter(random)),p={x:14800,y:5600};
 world.mobs.length=4;
 for(const [i,m] of world.mobs.entries()){
  const x=p.x+(i%2?300:-300),y=p.y+(i<2?150:-150);
  Object.assign(m,{x,y,goal:{x:x+2000,y}});
 }
 const first=world.mobs[0];
 if(mode!=='pass')selectTarget(world,first);
 if(mode==='fire')toggleAttack(world,p);
 for(let i=0;i<360;i++){
  if(i>=120&&i<240)p.y+=3;
  if(i>=240)p.x+=3;
  step(world,p,1/60,()=>0);
  if(i===2&&mode==='fire')selectTarget(world,world.mobs[1]);
  for(const m of world.mobs){
   if(mode==='fire'&&m===first)continue;
   assert.equal(m.following,false);
   assert.ok(Math.abs(m.x-(14800+(m.id%2?300:-300)+(i+1)*npcSpeed/60))<1e-7);
  }
  if(mode==='fire'&&i===60){
   assert.ok(first.following);
   assert.equal(world.pilotShield,990);
  }
 }
 assert.equal(first.following,false);
 assert.equal(first.provoked,false);
 assert.equal(world.ammo,mode==='fire'?999:1000);
}
for(const mode of ['pass','select','fire'])fly(mode);
console.log('Independent flybys, targeting, retaliation and disengagement OK');

// A combat pass must not cut across the station buffer or follow into safety.
for(const reason of ['safe','range','buffer']){
 const world=arm(encounter(random)),m=world.mobs[0];
 world.mobs=[m];
 const p={x:station.x+minDistance+(reason==='buffer'?-100:400),y:station.y};
 Object.assign(m,{x:p.x+250,y:p.y,goal:{x:p.x+600,y:p.y}});
 selectTarget(world,m);
 assert.equal(toggleAttack(world,p),'Laser aktiv');
 step(world,p,.01);
 step(world,p,.01);
 assert.equal(m.following,reason!=='buffer');
 assert.ok(distance(m,station)>=minDistance);
 if(reason==='safe')Object.assign(p,spawn());
 if(reason==='range')p.x+=1500;
 step(world,p,.05);
 assert.equal(m.following,false);
 assert.equal(m.pass,null);
 assert.equal(world.attacking,reason==='buffer');
}

// Ten minutes with the pilot parked at the station.
const field=arm(encounter(random)),parked=spawn();
const groups=new Map(),origins=field.mobs.map(m=>({...m})),far=new Set(),paused=new Set();
for(const m of field.mobs){
 if(m.kind==='group')groups.set(m.home,(groups.get(m.home)||0)+1);
}
assert.deepEqual([...groups.values()].sort(),[2,2,2,2,3,3,3,3,4,4,4,4]);
assert.equal(field.mobs.filter(m=>m.kind==='local').length,72);
for(let i=0;i<6000;i++){
 step(field,parked,.1);
 for(const m of field.mobs){
  assert.ok(distance(m,station)>=minDistance);
  if(m.home){
   assert.ok(distance(m,m.home)<=m.radius+1e-6);
   if(!m.moving)paused.add(m.id);
  }else if(distance(m,origins[m.id])>3000)far.add(m.id);
 }
}
assert.equal(far.size,12);
assert.equal(paused.size,108);
console.log('10 min: 108 local/group ships paused and stayed in range, 12 scouts crossed 3000 units');

// A replacement returns to its group without appearing on top of a pilot.
const member=field.mobs.find(m=>m.kind==='group'),home=member.home;
member.hp=0;member.respawn=.05;
step(field,{...home},.05);
assert.equal(member.hp,800);
assert.equal(member.home,home);
assert.ok(distance(member,home)>=1300);
for(let i=0;i<250;i++)step(field,parked,.1);
assert.ok(distance(member,home)<=member.radius);

// A passing pilot can draw one curious ship, even from a full group.
for(const roll of [.1,.95]){
 const world=arm(encounter(random)),p={x:14000,y:4000};
 world.random=()=>roll;
 world.mobs.length=4;
 for(const m of world.mobs)Object.assign(m,{x:14400,y:4000+m.id*10,rest:5,goal:null});
 step(world,p,.05);
 for(let i=0;i<5;i++){p.x+=16;step(world,p,.05)}
 assert.equal(!!world.interest,roll===.1);
 if(world.interest)assert.ok(world.interest.m.x<14400);
 assert.equal(world.mobs.filter(m=>m.moving).length,roll===.1?1:0);
 for(let i=0;i<50;i++){p.x+=16;step(world,p,.05)}
 assert.ok(!world.interest);
 assert.equal(world.pilotShield,1000);
 assert.ok(world.mobs.every(m=>!m.provoked&&!m.reply));
}
