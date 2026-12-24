import assert from 'node:assert/strict';
import {encounter,selectTarget,toggleAttack,step} from '../encounter.js';
import {loadGear,saveGear,move,credits,switchSet,stats,available,setShip} from '../equipment.js';
import {purchase} from '../hangar-catalog.js';
const clear=e=>{e.gear.inventory=[];for(const s of e.gear.sets)for(const k of ['lasers','generators','extras'])s[k].fill(null);e.pilotShield=0};
const buyLF1=e=>purchase(e,'lf1',1);
import {mounts,fittings} from '../fittings.js';
const db=new Map();
globalThis.localStorage={getItem:k=>db.get(k)??null,setItem:(k,v)=>db.set(k,v)};
const e=encounter(),p={x:14800,y:5600},m=e.mobs[0];
e.mobs=[m];Object.assign(m,{x:p.x+260,y:p.y});
loadGear(e,'erde');setShip(e,'k2');clear(e);
selectTarget(e,m);
assert.equal(credits(e),20000);
buyLF1(e,'erde');
assert.equal(credits(e),10000);
assert.equal(available(e.gear).length,1);
assert.equal(toggleAttack(e,p),'Kein Laser montiert');
assert.ok(move(e,'store:0','lasers:14'));
assert.equal(toggleAttack(e,p),'Laser aktiv');
step(e,p,.01,()=>.1);
assert.equal(m.pulse.damage,40);
assert.equal(e.ammo,999);
switchSet(e,1);
assert.equal(stats(e.gear).damage,0);
assert.ok(move(e,'store:0','lasers:0'));
buyLF1(e,'erde');
assert.ok(move(e,'store:1','lasers:1'));
assert.equal(buyLF1(e,'erde'),false);
assert.equal(stats(e.gear).damage,80);
assert.equal(stats(e.gear).cost,2);
assert.ok(saveGear(e,'erde'));
const b=encounter();
assert.ok(loadGear(b,'erde'));
assert.equal(credits(b),0);
assert.equal(b.ammo,999);
assert.equal(stats(b.gear).damage,80);
switchSet(b,0);
assert.equal(stats(b.gear).damage,40);
assert.ok(move(b,'lasers:14','store'));
assert.equal(stats(b.gear).damage,0);
for(let f=0;f<64;f++){
 const angle=f*Math.PI/32;
 for(const n of [0,1,2,15]){
  const tips=mounts(n,angle);
  assert.equal(tips.length,Math.min(n,4));
  for(const {tipX,tipY} of tips)assert.ok(Math.hypot(tipX,tipY)<8);
 }
}
localStorage.setItem=()=>{throw Error('quota')};
assert.equal(saveGear(b,'erde'),false);
console.log('LF-1 purchase, firing, persistence, rollback, sets and mounts OK');

// Inventory alone must never draw a barrel, even during the preview fallback.
const calls=[],ctx={canvas:{width:768,height:768},save(){},restore(){},resetTransform(){},drawImage(...args){calls.push(args)}};
const barrels={naturalWidth:2048};
const gear={active:0,sets:[{lasers:[]},{lasers:[]}]};
for(let n=0;n<=5;n++){
 gear.sets[0].lasers=Array(n).fill({type:'lf1'});
 const frames=new Set();
 for(let i=0;i<64;i++){
  const heading=Math.atan2(-.7*Math.cos(i*Math.PI/32),Math.sin(i*Math.PI/32));
  calls.length=0;
  fittings(ctx,gear,heading,768,barrels);
  assert.equal(calls.length,Math.min(n,4));
  for(const [j,[image,sx,sy,w,h,x,y]] of calls.entries()){
   assert.equal(image,barrels);
   assert.equal(w,256);assert.equal(h,256);
   assert.equal(sx,i%8*256);assert.equal(sy,(Math.floor(i/8)+(j>=2?8:0))*256);
   const mount=mounts(n,heading)[j];
   assert.ok(Math.abs((x+128)-(384+48*mount.x))<1e-6);
   assert.ok(Math.abs((y+128)-(384+48*mount.y))<1e-6);
   frames.add(sx+':'+sy);
  }
 }
 assert.equal(frames.size,n===0?0:n<=2?64:128);
}
gear.active=1;calls.length=0;fittings(ctx,gear,0,768,barrels);assert.equal(calls.length,0);
