import assert from 'node:assert/strict';
import {encounter,step,recovered} from '../encounter.js';
import {createGear,stats,loadGear,saveGear,repairDrone,modules,credits} from '../equipment.js';
import {purchase,maximum,catalogue} from '../hangar-catalog.js';
import {gain,wearDown,levelOf,fleet,kitPrice,bonus} from '../drohnen.js';
import {droneLevels,drones,npcs} from '../daten.js';
import {spots,follow} from '../schwarm.js';
const store=new Map();globalThis.localStorage={getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v)};
assert.deepEqual([0,99,100,399,400,1600].map(levelOf),[1,1,2,3,4,6]);
assert.deepEqual([bonus(1600).damage,bonus(1600).shield].map(n=>Math.round(n*100)),[10,20]);
const e=encounter(()=>.5);loadGear(e,'erde');const g=e.gear,p=g.profile;p.credits=5e7;p.uri=9e6;
// The ninth drone waits for the first eight.
assert.equal(maximum(e,catalogue(e).Drones[2]),0);
for(let i=0;i<8;i++)assert.ok(purchase(e,i<2?'flax':'iris',1),'drone '+i);
assert.ok(!purchase(e,'iris',1));
p.parts.apis=9;assert.equal(kitPrice(p,'apis'),880000);
assert.ok(purchase(e,'apis',1));assert.equal(p.parts.apis,0);assert.ok(!purchase(e,'apis',1));
p.parts.zeus=50;const uri=p.uri;assert.ok(purchase(e,'zeus',1));assert.equal(p.uri,uri);assert.equal(p.parts.zeus,5);
assert.deepEqual(fleet(g).map(d=>d.kind),['flax','flax','iris','iris','iris','iris','iris','iris','apis','zeus']);
// Level bonus for laser and shield, only for what sits in that drone.
const put=(bay,j,type)=>{const it={type,id:g.inventory.length,...modules[type]};g.inventory.push(it);g.sets[0].drones[bay][j]=it};
const base=stats(g);put(2,0,'lf3');put(3,0,'shield');
assert.equal(stats(g).damage-base.damage,150);assert.equal(stats(g).shield-base.shield,10000);
p.fleet[2].points=p.fleet[3].points=1600;assert.equal(stats(g).damage-base.damage,165);assert.equal(stats(g).shield-base.shield,12000);
// Points only for drones that carry something.
p.fleet[2].points=99;p.fleet[3].points=1599;assert.deepEqual(gain(g,2),['Iris 3 steigt auf Stufe 2','Iris 4 steigt auf Stufe 6']);
assert.equal(p.fleet[3].points,1600);assert.equal(p.fleet[4].points,0);
// Damage, repair for a level, loss.
wearDown(g,()=>0);assert.deepEqual([0,2,8,9].map(i=>p.fleet[i].wear),[2,1,1,1]);wearDown(g,()=>.99);assert.deepEqual([0,2,8,9].map(i=>p.fleet[i].wear),[5,3,2,2]);
const before=p.uri,money=credits(e);assert.ok(repairDrone(e,3));assert.deepEqual(p.fleet[3],{points:800,wear:0});assert.equal(p.uri,before-500);assert.ok(!repairDrone(e,3));
assert.ok(repairDrone(e,0));assert.equal(credits(e),money-10000);assert.deepEqual(p.fleet[0],{points:0,wear:0});
p.fleet[2].wear=99;assert.deepEqual(wearDown(g,()=>0),['Iris 3 ist zerstört']);assert.equal(g.sets[0].drones[2],null);assert.equal(g.sets[1].drones[2],null);
// Saved and read again, old saves with eight bays stay readable.
g.sets[0].charge=e.pilotShield=0;assert.ok(saveGear(e,'erde'));const b=encounter();assert.ok(loadGear(b,'erde'));assert.deepEqual(b.gear.profile.fleet,p.fleet);assert.equal(b.gear.sets[0].drones.length,10);
const [key,text]=[...store][0],old=JSON.parse(text);old.bays.length=8;for(const s of old.sets){delete s.slots.bay8;delete s.slots.bay9}delete old.profile.fleet;delete old.profile.parts;store.set(key,JSON.stringify(old));
const c=encounter();assert.ok(loadGear(c,'erde'));assert.ok(!c.storageError);assert.equal(fleet(c.gear).length,7);assert.equal(c.gear.profile.fleet[3].points,0);
// Kill of a boss: points and a part. Being shot down wears the drones.
const f=encounter(()=>.99);f.gear.sets.forEach(s=>s.drones[0]=[null]);f.gear.sets[0].drones[0][0]={type:'lf1',id:0,...modules.lf1};
const m=f.mobs[0];f.mobs=[m];m.type='boss-streuner';m.hp=1;m.shield=0;m.pulse={age:.2,damage:50};const at={x:m.x+300,y:m.y,goal:null};
const text2=step(f,at,.02);assert.match(text2,/Bauteil Apis 1 \/ 45/);assert.equal(f.gear.profile.fleet[0].points,npcs['boss-streuner'].drone);
// Formation: everyone has a place of their own, clear of the hull.
follow(0,0);const s=spots(g,0);assert.equal(s.length,9);for(const q of s)assert.ok(Math.hypot(q.x,q.y/.7)>8);
console.log('Drohnen OK');
