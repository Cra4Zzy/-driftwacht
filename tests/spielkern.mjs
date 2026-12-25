import assert from 'node:assert/strict';
import {readFileSync,readdirSync,existsSync} from 'node:fs';
import {ships,modules,npcs,sectors,recovery,orePrices} from '../daten.js';
import {loadGear,saveGear,setShip,credits,move,stats,available} from '../equipment.js';
import {catalogue,maximum,purchase} from '../hangar-catalog.js';
import {sell} from '../hangar/profile.js';
import {encounter,enterSector,step,selectTarget,toggleAttack,recovered,rewardText} from '../encounter.js';
import {createLoot,dropLoot,approach,tickLoot,fits} from '../loot.js';
import {createField} from '../ore.js';
import {snapshot} from '../sector-audio.js';
import {protectedAt,atStation,gateAt,station} from '../station.js';
import {spawn} from '../flight.js';
import {chassis} from '../hangar/views.js';
const bare=e=>{e.gear.inventory=[];for(const s of e.gear.sets)for(const k of ['lasers','generators','extras'])s[k].fill(null);e.pilotShield=0};
const root=new URL('../',import.meta.url),store=new Map();
globalThis.localStorage={getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v)};
const shop=(e,id)=>Object.values(catalogue(e)).flat().find(i=>i.id===id);

// A new pilot starts small and climbs by selling ore.
const e=encounter();assert.equal(loadGear(e,'erde'),false);
assert.equal(e.gear.profile.ship,'phoenix');
assert.equal(maximum(e,shop(e,'ammo')),1000);
// Opening state documented in overview and equipment screens of a new account.
assert.deepEqual([e.ammo,e.gear.profile.rockets.r310,e.gear.profile.uri,credits(e)],[1000,20,2000,20000]);
assert.deepEqual(e.gear.inventory.map(i=>i.type),['lf1','a01','repair']);
assert.deepEqual([stats(e.gear).damage,stats(e.gear).shield,e.pilotShield],[40,1000,1000]);
bare(e);e.gear.profile.uri=0;
assert.equal(maximum(e,shop(e,'phoenix')),0);
assert.equal(purchase(e,'liberator',1),false);
const p=e.gear.profile;p.hold=[10,10,4,0,0,0,3];
assert.equal(sell(p,0,11),false);assert.equal(sell(p,6,1),false);assert.equal(sell(p,0,1.5),false);
assert.ok(sell(p,0,10)&&sell(p,1,10)&&sell(p,2,4));
assert.equal(credits(e),20350);assert.deepEqual(p.hold,[0,0,0,0,0,0,3]);
p.credits+=100000;
for(let i=0;i<2;i++)assert.ok(purchase(e,'lf1',1));
assert.ok(purchase(e,'engine',1)===false);
assert.ok(purchase(e,'g1010',1));
assert.ok(move(e,'store:0','lasers:0')&&move(e,'store:2','generators:0'));
assert.equal(stats(e.gear).speed,322);
assert.equal(purchase(e,'piranha',1),false); // no model yet
assert.ok(purchase(e,'liberator',1));
assert.deepEqual([e.pilotHull,e.gear.sets[0].lasers.length,stats(e.gear).speed,stats(e.gear).damage],[16000,4,302,40]);
assert.ok(move(e,'store:1','lasers:3'));
assert.ok(saveGear(e,'erde'));
const again={};assert.ok(loadGear(again,'erde'));
assert.deepEqual(again.gear,e.gear);assert.equal(credits(again),credits(e));
// Downgrade: surplus modules return to the store, nothing is lost.
setShip(e,'phoenix');
assert.equal(e.gear.sets[0].lasers.length,1);assert.equal(available(e.gear).length,1);assert.equal(e.gear.inventory.length,3);
for(const id of Object.keys(ships)){
 setShip(e,id);assert.equal(e.pilotHull,ships[id].hull);
 assert.doesNotMatch(chassis(e,{page:'Hangar',section:'Overview',mode:'schiff',index:0,job:0,amount:100},'erde'),/undefined|NaN/);
}

// Earnings of the previous format are converted once.
store.set('driftwacht.k2.v3.venus',JSON.stringify({active:0,ammo:500,kills:7,spent:0,profile:{hold:[1,0,0,0,0,0,0],active:{},done:[],xp:5,credits:100,honor:1,uri:-2,sab:0,boost:{}},
 hull:9999,inventory:[],sets:[0,1].map(()=>({charge:0,slots:{lasers:Array(15).fill(null),generators:Array(15).fill(null),extras:Array(3).fill(null)}}))}));
const old={};assert.ok(loadGear(old,'venus'));
const q=old.gear.profile;
assert.deepEqual([q.ship,credits(old),q.xp,q.honor,q.uri,old.pilotHull],['k2',22900,2805,15,5,9999]);
assert.ok(saveGear(old,'venus'));assert.ok(loadGear(old,'venus'));assert.equal(credits(old),22900);

// Second sector: own traffic, own pace, no station, a safe gate.
const w=encounter();loadGear(w,'mars');bare(w);w.gear.profile.uri=0;
enterSector(w,'A-02');
const kinds=Object.groupBy(w.mobs,m=>m.type);
assert.equal(w.mobs.length,120);
for(const type of Object.keys(npcs))assert.ok(kinds[type]?.length,type);
for(const m of w.mobs)assert.deepEqual([m.hp,m.shield],[npcs[m.type].hull,npcs[m.type].shield]);
assert.ok(kinds.lordakia[0].speed>kinds.streuner[0].speed);
for(const [id,s] of Object.entries(sectors))for(const g of s.gates){
 assert.ok(sectors[g.to].gates.some(b=>b.to===id),'gate back from '+g.to);
 assert.ok(protectedAt({sector:id,x:g.x,y:g.y}));assert.equal(gateAt({sector:id,x:g.x,y:g.y}).to,g.to);
 if(s.station)assert.ok(Math.hypot(g.x-station.x,g.y-station.y)>station.radius+1000);
}
assert.ok(atStation(spawn()));assert.ok(!atStation({...spawn(),sector:'A-02'}));
assert.ok(createField(Math.random,'phoenix','A-02').rocks.some(r=>Math.hypot(r.x-station.x,r.y-station.y)<station.radius));

// Reward, cargo and damage follow the type.
const foe=kinds.lordakia[0],me={sector:'A-02',x:12000,y:9000,goal:null};
w.mobs=[foe];Object.assign(foe,{x:me.x+200,y:me.y,hp:1,shield:0});
w.gear.sets[0].lasers[0]={sprite:0,damage:40,group:'lasers'};
selectTarget(w,foe);assert.equal(toggleAttack(w,me),'Laser aktiv');
const before=snapshot(w);let text;
for(let i=0;i<30&&!w.kills;i++)text=step(w,me,.02,()=>0)||text;
assert.equal(text,rewardText(npcs.lordakia.reward));
assert.deepEqual([w.gear.profile.xp,w.gear.profile.credits,w.gear.profile.honor,w.gear.profile.uri],[800,800,4,2]);
const loot=createLoot(),field=createField(Math.random,'phoenix','A-02');field.hold=[70,0,0,0,0,0,0];
dropLoot(loot,before,w.mobs);assert.deepEqual(loot.boxes[0].cargo,[20,20,20]);
me.goal=approach(loot,loot.boxes[0]);Object.assign(me,{x:me.goal.x,y:me.goal.y,goal:null});
assert.ok(tickLoot(loot,field,me,1));
assert.deepEqual(loot.got,[0,10,20]);assert.deepEqual(field.hold.slice(0,3),[70,10,20]);assert.ok(!fits(field));

// Loss: little hull, towing fee, back at the first station. The dock repairs.
for(const [ship,uri,left] of [['phoenix',900,900],['k2',900,400],['k2',120,0]]){
 const v=encounter();v.gear.profile.uri=uri;setShip(v,ship);enterSector(v,'A-02');
 const pilot={sector:'A-02',x:12000,y:9000,goal:null},m=v.mobs[0];v.mobs=[m];
 Object.assign(m,{x:pilot.x+100,y:pilot.y,provoked:true,disengageAt:1e9,counter:0});v.pilotHull=1;
 assert.equal(step(v,pilot,.05,()=>0),recovered);
 assert.deepEqual([v.pilotHull,v.gear.profile.uri,pilot.sector],[recovery.hull,left,'A-01']);
 assert.ok(v.mobs.every(n=>n.type==='streuner'));
 v.mobs=[];step(v,pilot,1);assert.ok(v.pilotHull>recovery.hull);
}

// Shipped files and import versions.
for(const [id,{sprite}] of Object.entries(ships))if(sprite&&id!=='k2'){
 const file=readFileSync(new URL('assets/ships/'+id+'.webp',root));
 assert.equal(file.readUIntLE(24,3)+1,sprite.cell*8,id);
 assert.ok(existsSync(new URL(sprite.printed?'assets/ships/'+id+'-weg.webp':'assets/modelle/'+id+'.bin',root)),id);
}
for(const {art} of Object.values(npcs))for(const f of [art,...[0,1,2,3].map(i=>art+'-hd-'+i)])assert.ok(existsSync(new URL('assets/npc/'+f+'.webp',root)),f);
for(const s of Object.values(sectors))assert.ok(existsSync(new URL(s.sky,root)));
const versions=new Set();
for(const f of [...readdirSync(root).filter(f=>/\.(js|html)$/.test(f)),...readdirSync(new URL('hangar/',root)).map(f=>'hangar/'+f)])
 for(const [,path,v] of readFileSync(new URL(f,root),'utf8').matchAll(/from\s*['"](\.{1,2}\/[\w/-]+\.js)(?:\?v=(\d+))?/g)){assert.ok(v,f+' '+path);versions.add(v)}
assert.equal(versions.size,1);
assert.equal(orePrices.length,7);assert.ok(Object.values(modules).every(m=>m.price>0));
console.log('Start ship, trade, hulls, sectors, rewards, recovery and migration OK');
