import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';
import {cloak,encounter,step,launch,selectTarget,selectRound,selectRocket,toggleAttack,rounds} from '../encounter.js';
import {createGear,setShip} from '../equipment.js';
import {mission,advanceJobs,journal,visit,waypoint,upgrade,restore} from '../hangar/profile.js';
import {catalogue,maximum,purchase} from '../hangar-catalog.js';
import {ammunition,rockets,rocketReload,jobs,modules,boosters,cloakPause,drones,npcs,sectors,level} from '../daten.js';
import {spawn} from '../flight.js';
import {keys} from '../hud.js';
const fresh=()=>{const e=encounter(()=>.5);e.gear.sets[0].lasers[0]={sprite:0,damage:40,group:'lasers'};e.ammo=100;
 const m=e.mobs[0],p={sector:'A-01',x:15000,y:4000,goal:null};e.mobs=[m];Object.assign(m,{x:p.x+300,y:p.y,shield:400,hp:800});return {e,m,p,profile:e.gear.profile}};
// Laser rounds multiply damage and are counted on their own.
for(const [id,kind] of Object.entries(ammunition)){
 const {e,m,p,profile}=fresh();if(id!=='ammo')profile[id]=50;
 assert.match(selectRound(e,id),new RegExp(kind.name));const before=rounds(e);
 selectTarget(e,m);assert.equal(toggleAttack(e,p),'Laser aktiv');step(e,p,.01,()=>.1);
 assert.equal(m.pulse.damage,40*kind.factor);assert.equal(rounds(e),before-1);
 step(e,p,.17,()=>.1);
 assert.equal(m.shield,400-(kind.leech?80:20*kind.factor));assert.equal(m.hp,kind.leech?800:800-20*kind.factor);
}
{const {e}=fresh();assert.equal(selectRound(e,'nope'),undefined);assert.equal(e.gear.profile.round,'ammo')}
// Rockets: stock, range, reload, flight, hit, miss, safe zone.
{
 const {e,m,p,profile}=fresh();
 assert.match(launch(e,p),/Ziel wählen/);selectTarget(e,m);
 assert.match(launch(e,p),/an Bord/);profile.rockets.r310=3;
 assert.match(launch(e,{...spawn()}),/Schutzzone/);
 m.x=p.x+471;assert.match(launch(e,p),/Reichweite/);
 profile.rockets.plt26=1;selectRocket(e,'plt26');assert.match(launch(e,p,()=>0),/gestartet/);assert.equal(profile.rockets.plt26,0);
 assert.match(launch(e,p),/an Bord/);selectRocket(e,'r310');assert.match(launch(e,p),/lädt nach/);
 assert.equal(m.missile.damage,1000);assert.ok(m.provoked);
 let t=0;while(m.hp===800&&t<2){step(e,p,.02,()=>.99);t+=.02}
 assert.ok(t>.6&&t<.9);assert.deepEqual([m.shield,m.hp],[0,200]);
 while(e.reload>0){step(e,p,.02,()=>.99);t+=.02}assert.ok(Math.abs(t-rocketReload)<.05);
 Object.assign(m,{x:p.x+200,y:p.y});selectTarget(e,m);launch(e,p,()=>.95);assert.ok(m.missile.miss);
 for(let i=0;i<120;i++)step(e,p,.02,()=>.99);assert.equal(m.hp,200);assert.equal(m.missile,null);
 Object.assign(m,{x:p.x+200,y:p.y});selectTarget(e,m);launch(e,p,()=>0);let text;
 for(let i=0;i<60&&!e.kills;i++)text=step(e,p,.02,()=>.99);
 assert.equal(e.kills,1);assert.match(text,/\+400 EP/);assert.equal(profile.credits,400);
 profile.hold[3]=1;assert.ok(upgrade(profile,3,'rocket',1));profile.rockets.r310=1;
 Object.assign(m,{hp:800,shield:0,respawn:0,x:p.x+200,y:p.y,missile:null});e.reload=0;selectTarget(e,m);launch(e,p,()=>0);
 assert.equal(m.missile.damage,575);assert.equal(profile.boost.rocket.left,9);
}
// Shop: magazines are shared per kind, half prices only in even amounts.
{
 const {e,profile}=fresh();setShip(e,'phoenix');profile.uri=301;profile.credits=100000;
 const item=id=>catalogue(e).Ammunition.find(i=>i.id===id);
 assert.equal(maximum(e,item('mcb25')),602);assert.equal(purchase(e,'mcb25',3),false);assert.ok(purchase(e,'mcb25',602));assert.equal(profile.uri,0);
 assert.equal(maximum(e,item('ammo')),2000-100-602);
 assert.equal(maximum(e,item('r310')),100);assert.ok(purchase(e,'r310',100));assert.equal(maximum(e,item('plt26')),0);
}
// Jobs: order of steps, level, waypoints, repetition.
{
 const {e,profile:p}=fresh();
 for(const [i,j] of jobs.entries()){
  assert.ok(j.level>=1&&j.steps.length&&Object.keys(j.reward).length,j.name);
  for(const [kind,n] of j.steps){assert.ok(n>0);assert.ok(kind==='kill'||kind==='visit'||Number.isInteger(kind)||npcs[kind],j.name);if(kind==='visit')assert.ok(sectors[j.sector]&&j.points.length===n)}
 }
 assert.equal(mission(p,5),false);p.xp=10000;assert.equal(level(p.xp),2);assert.ok(mission(p,5));
 assert.deepEqual(advanceJobs(e,'lordakia',10),['Fremde Signale']);assert.ok(p.done.includes(5));
 assert.ok(mission(p,4));const [x,y]=waypoint(p,'A-01');assert.equal(waypoint(p,'A-02'),undefined);
 assert.deepEqual(visit(e,{sector:'A-02',x:x*100,y:y*100},100),[]);assert.deepEqual(visit(e,{sector:'A-01',x:x*100,y:y*100},100),['107/71']);
 assert.deepEqual(waypoint(p,'A-01'),[14,71]);assert.equal(journal(p)[0].steps[0].count,1);
 for(const q of [[14,71],[14,39]])visit(e,{sector:'A-01',x:q[0]*100,y:q[1]*100},100);
 assert.deepEqual(visit(e,{sector:'A-01',x:10700,y:7100},100),['Navigator','107/71']);
 for(let i=0;i<2;i++){assert.ok(mission(p,9));assert.equal(advanceJobs(e,'kill',10).length,1)}assert.ok(!p.done.includes(9));
}
// Profiles of the previous release gain the new fields.
{const p=createGear().profile;for(const k of ['mcb25','mcb50','round','rockets','rocket'])delete p[k];p.useSab=true;restore(p);
 assert.deepEqual([p.mcb25,p.round,p.rockets.r310,p.rocket,'useSab' in p],[0,'sab',0,'r310',false])}
// Cloak: hostile ships lose the pilot, the first shot ends it, then it recharges.
{
 const {e,m,p}=fresh();assert.match(cloak(e),/Kein Tarnmodul/);
 e.gear.sets[0].extras[0]={...modules.tarn,type:'tarn'};m.provoked=true;assert.match(cloak(e),/aktiv/);assert.ok(e.cloaked&&!m.provoked);
 for(let i=0;i<50;i++)step(e,p,.1,()=>.1);assert.equal(e.interest,null);assert.ok(e.cloaked);
 Object.assign(m,{x:p.x+200,y:p.y});selectTarget(e,m);assert.equal(toggleAttack(e,p),'Laser aktiv');assert.ok(!e.cloaked);
 toggleAttack(e,p);assert.match(cloak(e),/lädt noch/);m.provoked=false;for(let i=0;i<cloakPause*10+5;i++)step(e,p,.1,()=>.99);assert.match(cloak(e),/aktiv/);
}
// The rocket turbo halves the reload time.
{const {e,m,p,profile}=fresh();e.gear.sets[0].extras[0]={...modules.rok,type:'rok'};profile.rockets.r310=1;selectTarget(e,m);assert.match(launch(e,p),/gestartet/);assert.equal(e.reload,rocketReload/2)}
// Every item has its picture.
for(const id of [...Object.keys(modules),...Object.keys(ammunition),...Object.keys(rockets),...Object.keys(drones),...Object.keys(boosters)])assert.ok(existsSync(new URL('../assets/module/'+id+'.webp',import.meta.url)),id);
console.log('Rounds, rockets, magazines, jobs, waypoints, migration and cockpit keys OK');
