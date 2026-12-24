import {shotPower,advanceJobs} from './hangar/profile.js?v=103';
export const rounds=e=>e.gear.profile?.useSab?e.gear.profile.sab:e.ammo;
import {createGear,stats,credits,hullOf,support} from './equipment.js?v=103';
import {npcs,home,recovery,uridium,startShip} from './daten.js?v=103';
import {spawn} from './flight.js?v=103';
import {protectedAt,atStation} from './station.js?v=103';
import {populate,noticePilot,roam,respawnDelay,retaliationTime} from './traffic.js?v=103';

const range=470, cooldown=.65;
export const laserAccuracy=.8;
// Roll once at launch. Both the renderer and damage resolution use this result.
function laser(damage,random){
 const miss=random()>=laserAccuracy;
 return {age:0,miss,damage:miss?0:damage};
}
function pilotState(){
 return {interest:null,previousX:undefined,previousY:undefined,quiet:0,selected:null,attacking:false,cooldown:0,kills:0,
  pilotShield:0,ammo:0};
}
export const recovered='Schiff geborgen';
export function encounter(random=Math.random,sector=home){
 const gear=createGear();
 return {...pilotState(),pilotHull:hullOf(gear).hull,gear,mobs:populate(random,sector),random};
}
// Another sector has its own traffic. Ship, equipment and earnings stay with the pilot.
export function enterSector(e,sector){
 Object.assign(e,{interest:null,previousX:undefined,previousY:undefined,quiet:0,selected:null,attacking:false,mobs:populate(e.random,sector)});
}
export function rewardText({xp,honor,credits,uri}){
 const f=n=>n.toLocaleString('de-DE');
 return '+'+f(xp)+' EP   +'+f(credits)+' Credits   +'+honor+' Ehre   +'+uri+' '+uridium;
}
export function readout(e){
 const shield=stats(e.gear).shield;
 return {shield:shield?Math.ceil(e.pilotShield*100/shield):0,hull:Math.ceil(e.pilotHull*100/hullOf(e.gear).hull),
  laser:Math.min(100,Math.ceil(rounds(e)*100/hullOf(e.gear).ammo)),experience:e.gear.profile.xp,honor:e.gear.profile.honor,
  credits:credits(e),iridium:e.gear.profile.uri};
}
export function selectTarget(e,m){
 if(e.selected!==m)e.attacking=false;
 e.selected=m;
}
export function toggleAttack(e,p){
 const m=e.selected;
 if(!m?.hp)return 'Zuerst ein Ziel wählen';
 if(e.attacking){e.attacking=false;return 'Angriff beendet'}
 if(protectedAt(p))return 'Zum Angriff die Schutzzone verlassen';
 const load=stats(e.gear);
 if(!load.cost)return 'Kein Laser montiert';
 if(rounds(e)<load.cost)return 'Zu wenig Munition';
 if(Math.hypot(m.x-p.x,m.y-p.y)>range)return 'Ziel außer Reichweite';
 e.attacking=true;
 return 'Laser aktiv';
}

// A shot always belongs to its original target, even after switching targets.
function impacts(m,dt,e){
 if(m.reply&&(m.reply.age+=dt)>1)m.reply=null;
 const shot=m.pulse;
 if(!shot)return false;
 shot.age+=dt;
 if(shot.age>1)m.pulse=null;
 if(shot.landed||shot.age<.16)return false;
 shot.landed=true;
 if(shot.miss)return false;
 if(shot.sab){
  const drain=Math.min(m.shield,shot.damage);
  m.shield-=drain;e.pilotShield=Math.min(stats(e.gear).shield,e.pilotShield+drain);
  return false;
 }
 const absorb=Math.min(m.shield,shot.damage*.5);
 m.shield-=absorb;m.hp=Math.max(0,m.hp-shot.damage+absorb);
 if(m.hp)return false;
 m.respawn=respawnDelay;m.following=m.provoked=false;m.reply=null;
 return true;
}
export function step(e,p,dt,random=Math.random){
 const safe=protectedAt(p);
 if(e.gear.profile?.boost.shield)e.pilotShield=Math.min(e.pilotShield,stats(e.gear).shield);
 if(safe)e.attacking=false;
 if(!p.goal&&!e.attacking&&e.pilotHull<hullOf(e.gear).hull&&!e.mobs.some(m=>m.provoked)){
  const {hull}=hullOf(e.gear),dock=atStation(p)?hull*recovery.station:0;
  e.pilotHull=Math.min(hull,e.pilotHull+(support(e.gear).repair/60+dock)*dt);
 }
 noticePilot(e,p,dt,safe);
 e.cooldown=Math.max(0,e.cooldown-dt);
 let message;
 for(const m of e.mobs){
  if(safe){m.pulse=m.reply=null;m.provoked=false}
  m.counter=Math.max(0,m.counter-dt);
  if(impacts(m,dt,e)){
   if(e.selected===m)selectTarget(e,null);
   const {reward}=npcs[m.type],profile=e.gear.profile;
   e.kills++;
   for(const key of Object.keys(reward))profile[key]+=reward[key];
   advanceJobs(e,m.type==='streuner'?'kill':m.type);
   message=rewardText(reward);
  }else roam(m,e,p,dt);
  // Retaliation belongs to the ship that was fired on, even after deselection.
  if(m.provoked&&!m.counter&&Math.hypot(m.x-p.x,m.y-p.y)<=range){
   const [low,high]=npcs[m.type].damage;
   m.reply=laser(low+Math.floor(random()*(high-low+1)),random);m.counter=1;
   const damage=m.reply.damage,absorb=Math.min(damage*support(e.gear).absorption,e.pilotShield);
   e.pilotShield-=absorb;e.pilotHull=Math.max(0,e.pilotHull-damage+absorb);
   if(!e.pilotHull){
    const {profile}=e.gear,sector=p.sector;
    Object.assign(e,pilotState(),{kills:e.kills,ammo:e.ammo,pilotHull:Math.min(recovery.hull,hullOf(e.gear).hull)});
    if(profile.ship!==startShip)profile.uri-=Math.min(recovery.fee,Math.max(0,profile.uri));
    Object.assign(p,spawn());
    if(sector&&sector!==home)enterSector(e,home);
    for(const n of e.mobs){n.pulse=n.reply=null;n.pass=null;n.following=n.provoked=false}
    return recovered;
   }
  }
 }
 const m=e.selected;
 if(!m)return message;
 const dx=m.x-p.x,dy=m.y-p.y,d=Math.hypot(dx,dy);
 if(d>range){
  if(e.attacking)message='Ziel außer Reichweite';
  e.attacking=false;
  if(d>1300)selectTarget(e,null);
 }
 if(!e.attacking)return message;
 p.heading=Math.atan2(dy,dx);
 if(!e.cooldown){
  const load=stats(e.gear);
  if(!load.cost||rounds(e)<load.cost){e.attacking=false;return 'Laser nicht bereit'}
  e.cooldown=cooldown;
  const sab=!!e.gear.profile?.useSab;
  if(sab)e.gear.profile.sab-=load.cost;else e.ammo-=load.cost;
  m.pulse={...laser(shotPower(e,load),random),sab,heading:p.heading,color:sab?'blue':load.color,slots:[...load.slots]};
  m.disengageAt=m.time+retaliationTime;
  if(!m.provoked){m.provoked=true;m.counter=.4}
  if(rounds(e)<load.cost){e.attacking=false;return 'Munition nachladen'}
 }
 return message;
}
