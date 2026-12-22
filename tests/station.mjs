import assert from 'node:assert/strict';
import {placement,protectedAt,station,createStation} from '../station.js';
import {spawn,unit} from '../flight.js';
import {step,encounter,toggleAttack,selectTarget} from '../encounter.js';
import {project} from '../minimap.js';
const p=spawn();
assert.deepEqual(station,{x:9545,y:6476,size:2280.2,radius:1690});
assert.deepEqual([p.x,p.y],[8945,7056]);
for(const sx of [-1,1])for(const sy of [-1,1]){
 const inside=(dx,dy)=>protectedAt({x:station.x+sx*dx,y:station.y+sy*dy});
 assert.ok(inside(1690,0)&&inside(0,1690)&&inside(650,1560)&&inside(800,800));
 assert.ok(!inside(1691,0)&&!inside(0,1691)&&!inside(651,1560));
}
assert.equal(protectedAt(p),true);
assert.equal(protectedAt(station),true);
for(const s of [.75,1,1.5,2.1]){
 const a=placement(p,1280,720,s),b=placement({...p,x:p.x+24},1280,720,s);
 assert.ok(Math.abs(a.x-b.x-24*s)<1e-8);
 assert.equal(a.visible,true);
 assert.ok(Math.abs(a.size-1754*1.30*s)<1e-8);
 assert.equal(placement({x:0,y:0},1280,720,s).visible,false);
}
const base=project(station,250,130),start=project(p,250,130);
assert.ok(start.x<base.x&&start.y>base.y);
const clearance=m=>Math.hypot(m.x-station.x,m.y-station.y)-station.radius;
const e=encounter(),mob=e.mobs[0];
assert.ok(e.mobs.every(m=>clearance(m)>=16*unit));
selectTarget(e,mob);
assert.match(toggleAttack(e,p),/Schutzzone/);
// Even the closest legal NPC position is out of range at the old encounter point.
Object.assign(mob,{x:12835,y:6476,goal:null});
assert.match(toggleAttack(e,{...p,x:11135,y:6476}),/Schutzzone/);
assert.match(toggleAttack(e,{...p,x:11236,y:6476}),/Reichweite/);
const outside={...p,x:mob.x+120,y:mob.y};
assert.equal(toggleAttack(e,outside),'Laser aktiv');
step(e,outside,.05);
assert.ok(mob.pulse);
step(e,{...p,x:11235,y:6476},.05);
assert.equal(e.attacking,false);
assert.equal(mob.pulse,null);
assert.equal(mob.shield,400);
assert.equal(e.pilotShield,1000);
const duel=encounter(),victim={...outside,goal:{x:1,y:2}};
Object.assign(duel.mobs[0],{x:12835,y:6476,goal:null});
selectTarget(duel,duel.mobs[0]);
Object.assign(duel,{pilotShield:0,pilotHull:1,attacking:true});
for(let i=0;i<11;i++)step(duel,victim,.05,()=>0);
assert.deepEqual(victim,spawn());
const sources=[],drawn=[];
globalThis.Image=class {constructor(){sources.push(this)}};
const port=createStation(()=>{});
const ctx={save(){},restore(){},drawImage(img){drawn.push(img)}};
port.paint(ctx,p,1280,720,1);
assert.equal(sources.length,2);
assert.match(sources[0].src,/station-1536/);
assert.match(sources[1].src,/station-4096/);
sources[1].naturalWidth=4096;
sources[1].onload();sources[0].onload();
port.paint(ctx,p,1280,720,1);
assert.deepEqual(drawn,[sources[1]]);

const compact=createStation(()=>{});
compact.paint(ctx,p,844,390,.6,1);
assert.equal(sources.length,3);
sources[2].naturalWidth=1536;
sources[2].onload();
compact.paint(ctx,p,844,390,.6,2);
assert.equal(sources.length,4);
assert.equal(drawn.at(-1),sources[2]);
sources[3].naturalWidth=4096;
sources[3].onload();
compact.paint(ctx,p,844,390,.6,2);
assert.equal(drawn.at(-1),sources[3]);
assert.equal(sources.length,4);

// Independently sampled with Blender's world_to_camera_view on Meridian V6.
const projected=[];
const beacons={save(){},restore(){},fillRect(){},createRadialGradient(x,y){
 projected.push([x,y]);return {addColorStop(){}};
}};
for(const time of [190,1520])port.beacons(beacons,station,2280.2,2280.2,1,time);
for(const [u,v] of [
 [0.55107886, 0.17679733],
 [0.19237196, 0.59455654],
 [0.65236825, 0.58416176],
 [0.15447347, 0.506046],
 [0.29325765, 0.48067415],
 [0.70603889, 0.50146103],
 [0.83830863, 0.54048264]
]){
 assert.ok(projected.some(([x,y])=>Math.hypot(x-u*station.size,y-v*station.size)<.1));
}
