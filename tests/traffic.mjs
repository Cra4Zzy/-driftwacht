import assert from 'node:assert/strict';
import {encounter,step,selectTarget,toggleAttack,readout} from '../encounter.js';
import {clearPath,npcSpeed,population,respawnDelay} from '../traffic.js';
import {station} from '../station.js';
import {spawn,width,height,unit} from '../flight.js';

let seed=1909;
const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const e=encounter(random),pilot=spawn();
const minDistance=station.radius+16*unit;
assert.equal(clearPath({x:station.x-300,y:station.y+2599},station.x+300,station.y+2599),false);
assert.equal(clearPath({x:station.x-300,y:station.y+2601},station.x+300,station.y+2601),true);
assert.equal(e.mobs.length,population);
assert.equal(npcSpeed,270);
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
 let followers=0;
 for(const m of e.mobs){
  assert.ok(m.x>=0&&m.x<=width&&m.y>=0&&m.y<=height);
  assert.ok(distance(m,station)>=minDistance);
  const old=snapshot[m.id];
  assert.ok(distance(old,m)<=npcSpeed*.1+1e-7);
  assert.ok(clearPath(old,m.x,m.y));
  old.x=m.x;old.y=m.y;
  if(m.following)assert.ok(++followers<=2);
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
 for(let n=0;n<30&&m.hp;n++)step(e,pilot,.05,random);
 assert.equal(m.hp,0);
 assert.equal(m.respawn,respawnDelay);
 assert.equal(e.kills,i+1);
}
assert.equal(e.ammo,998);
assert.deepEqual(readout(e),{shield:100,hull:100,laser:100,experience:800,honor:4,credits:800,iridium:2});
assert.ok(a.respawn<b.respawn);
for(let i=0;i<120&&!a.hp;i++)step(e,pilot,.05);
assert.equal(a.hp,800);
assert.equal(b.hp,0);
for(let i=0;i<30;i++)step(e,pilot,.05);
assert.equal(e.mobs.filter(m=>m.hp>0).length,population);
assert.equal(e.kills,2);
assert.ok([a,b].every(m=>m.hp===800&&m.shield===400&&distance(m,station)>=minDistance));
console.log('Population, free flight, buffer, following and staggered respawns OK');

// Followers resume independent courses even while the player remains stationary.
const wander=encounter(random),traveler=wander.mobs[0];
wander.mobs=[traveler];
Object.assign(traveler,{x:pilot.x+350,y:pilot.y});
step(wander,pilot,.1);
assert.ok(traveler.following);
for(let i=0;i<250&&traveler.following;i++)step(wander,pilot,.1);
assert.ok(!traveler.following&&traveler.goal);
assert.equal(wander.pilotShield,1000);

// A crowd of nearby ships must not form a ring. Distant ships keep roaming.
const crowd=encounter(random);
crowd.mobs.length=9;
for(const m of crowd.mobs){
 const angle=m.id*Math.PI/4,r=m.id===8?800:350;
 Object.assign(m,{x:pilot.x+r*Math.cos(angle),y:pilot.y+r*Math.sin(angle),goal:null});
}
step(crowd,pilot,.05);
assert.equal(crowd.mobs.filter(m=>m.following).length,2);
assert.equal(crowd.mobs[8].following,false);
const first=crowd.mobs[0];
selectTarget(crowd,first);
assert.equal(toggleAttack(crowd,pilot),'Laser aktiv');
step(crowd,pilot,.05);
selectTarget(crowd,crowd.mobs[4]);
for(let i=0;i<12;i++)step(crowd,pilot,.05,()=>0);
assert.equal(crowd.pilotShield,990);
assert.equal(crowd.mobs.filter(m=>m.provoked).length,1);
pilot.x-=1100;
step(crowd,pilot,.05);
assert.equal(first.provoked,false);
assert.equal(first.following,false);
assert.equal(crowd.ammo,999);
