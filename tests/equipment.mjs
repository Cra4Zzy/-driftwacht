import assert from 'node:assert/strict';
import {encounter,selectTarget,toggleAttack,step,readout} from '../encounter.js';
import {k2,stats,credits,loadGear,saveGear} from '../equipment.js';
import {loadout} from '../fittings.js';
import {arm} from './armed.mjs';
const store=new Map();
globalThis.localStorage={getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v)};
const old='driftwacht.k2.v1.erde';
const legacy=JSON.stringify({kills:10,gear:{owned:[2,0,1],sets:[[2],[0]],spent:3200,droneXP:5},ammo:777});
store.set(old,legacy);
const e=encounter();
assert.ok(loadGear(e,'erde'));
assert.equal(credits(e),20800);
assert.equal(e.pilotHull,256000);
assert.equal(e.gear.profile.ship,'k2'); // pilots of the first version keep their ship
assert.equal(e.pilotShield,0);
assert.equal(e.ammo,1000);
assert.deepEqual(e.gear.inventory,[]);
assert.equal(e.gear.sets.length,2);
const p={x:14800,y:5600},m=e.mobs[0];
e.mobs=[m];Object.assign(m,{x:p.x+260,y:p.y});
selectTarget(e,m);
for(const [i,set] of e.gear.sets.entries()){
 e.gear.active=i;
 for(const [key,n] of Object.entries({lasers:15,generators:15,extras:3,drones:10})){
  assert.deepEqual(set[key],Array(n).fill(null));
  assert.notEqual(set[key],e.gear.sets[1-i][key]);
 }
 assert.deepEqual(stats(e.gear),{slots:[],damage:0,cost:0,color:'red',speed:300,shield:0});
 assert.equal(toggleAttack(e,p),'Kein Laser montiert');
 step(e,p,.02);assert.ok(!m.pulse);
 assert.equal(loadout(e.gear).pairs,0);
}
assert.equal(readout(e).hull,100);
assert.ok(saveGear(e,'erde'));
assert.equal(store.get(old),legacy);
const restored=encounter();
assert.ok(!loadGear(restored,'mars'));
assert.equal(restored.gear.profile.ship,'phoenix');
assert.deepEqual([restored.pilotHull,restored.gear.sets[0].lasers.length,credits(restored)],[4000,1,20000]);
assert.ok(loadGear(restored,'erde'));
assert.deepEqual(restored.gear,e.gear);
assert.equal(credits(restored),20800);
assert.equal(k2.cargo,1500);
e.gear.active=0;arm(e);
assert.equal(toggleAttack(e,p),'Laser aktiv');
step(e,p,.01,()=>.1);
e.gear.active=1;
assert.equal(m.pulse.damage,60);
assert.equal(stats(e.gear).damage,0);
console.log('Empty K2, unarmed attacks, isolated configurations, legacy save and shot snapshot OK');
