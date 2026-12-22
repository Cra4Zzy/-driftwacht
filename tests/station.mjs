import {arm} from './armed.mjs';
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
const e=arm(encounter()),mob=e.mobs[0];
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
const duel=arm(encounter()),victim={...outside,goal:{x:1,y:2}};
Object.assign(duel.mobs[0],{x:12835,y:6476,goal:null});
selectTarget(duel,duel.mobs[0]);
Object.assign(duel,{pilotShield:0,pilotHull:1,attacking:true});
for(let i=0;i<11;i++)step(duel,victim,.05,()=>0);
assert.deepEqual(victim,spawn());
const sources=[],drawn=[];
globalThis.Image=class {constructor(){sources.push(this)}};
const port=createStation(()=>{});
const ctx={translate(){},scale(){},beginPath(){},moveTo(){},lineTo(){},stroke(){},fillRect(){},save(){},restore(){},drawImage(img){drawn.push(img)}};
port.paint(ctx,p,1280,720,1);
assert.equal(sources.length,2);
assert.match(sources[0].src,/1536/);
assert.match(sources[1].src,/4096/);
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

// Check the painted asset and its beacons in source pixels.
const projected=[];
const beacons={save(){},restore(){},fillRect(){},createRadialGradient(x,y){
 projected.push([x,y]);return {addColorStop(){}};
}};
for(const time of [190,570,1520])port.beacons(beacons,station,2280.2,2280.2,1,time);
let rect;
port.paint({...ctx,drawImage(img,...xywh){rect=xywh}},station,2280.2,2280.2,1);
const [x,y,w,h]=rect;
assert.equal(w/h,1.5);
for(const [u,v] of [[838,9],[211,449],[426,408],[1124,432],[1354,486],[312,579],[1063,540]]){
 assert.ok(projected.some(([a,b])=>Math.hypot(a-x-(u+.5)*w/1536,b-y-(v+.5)*h/1024)<.1));
}

// Verify the shipped texture's WebP canvas, including its transparency flag.
const {readFileSync}=await import('node:fs');
const hd=readFileSync(new URL('../'+sources[1].src.split('?')[0],import.meta.url));
assert.equal(hd.toString('ascii',8,16),'WEBPVP8X');
assert.ok(hd[20]&0x10);
assert.equal(hd.readUIntLE(24,3)+1,4096);
assert.equal(hd.readUIntLE(27,3)+1,2731);

for(const [width,height,density] of [[1920,1080,1],[1920,1080,2],[3840,2160,1]]){
 const large=createStation(()=>{}),regions=[];
 const draw=()=>large.paint({...ctx,drawImage(...args){regions.push(args)}},station,width,height,height/650,density);
 const old=sources.length;
 draw();
 const [low,medium,...tiles]=sources.slice(old);
 assert.match(medium.src,/4096/);
 assert.ok(low.src.endsWith("?v=2")&&medium.src.endsWith("?v=2"));
 medium.naturalWidth=4096;medium.naturalHeight=2731;medium.onload();low.onload();
 draw();
 assert.ok(regions.every(r=>r[0]===medium));
 if(density*height===1080){assert.equal(tiles.length,0);continue}
 assert.equal(tiles.length,6);
 assert.equal(tiles.filter(t=>t.src.endsWith("tile-11.webp?v=2")).length,1);
 for(const tile of tiles){
  const file=readFileSync(new URL('../'+tile.src,import.meta.url));
  assert.equal(file.readUIntLE(24,3)+1,3072);
  assert.equal(file.readUIntLE(27,3)+1,3072);
  tile.onload();
 }
 regions.length=0;draw();
 assert.equal(regions.length,6);
 assert.equal(regions[0][1]+regions[0][3],regions[1][1]);
 assert.equal(regions[0][2]+regions[0][4],regions[3][2]);
 assert.equal(sources.length,old+8);
}
const edge=createStation(()=>{}),count=sources.length;
edge.paint(ctx,p,1920,1080,1080/650,2);
assert.ok(sources.length-count>2&&sources.length-count<8);
