import {shotPower,advanceJobs} from './hangar/profile.js';
export const rounds=e=>e.gear.profile?.useSab?e.gear.profile.sab:e.ammo;
import {createGear,stats,credits,k2,support} from './equipment.js?v=5';
import {spawn} from './flight.js?v=7';
import {protectedAt} from './station.js?v=7';
import {populate,noticePilot,roam,respawnDelay,retaliationTime} from './traffic.js?v=9';

const range=470, cooldown=.65;
export const laserAccuracy=.8;
// Roll once at launch. Both the renderer and damage resolution use this result.
function laser(damage,random){
 const miss=random()>=laserAccuracy;
 return {age:0,miss,damage:miss?0:damage};
}
function pilotState(){
 return {interest:null,previousX:undefined,previousY:undefined,quiet:0,selected:null,attacking:false,cooldown:0,kills:0,
  pilotShield:0,pilotHull:k2.hull,ammo:0};
}
export function encounter(random=Math.random){
 return {...pilotState(),gear:createGear(),mobs:populate(random),random};
}
export function readout(e){
 const shield=stats(e.gear).shield;
 return {shield:shield?Math.ceil(e.pilotShield*100/shield):0,hull:Math.ceil(e.pilotHull*100/k2.hull),
  laser:Math.min(100,Math.ceil(rounds(e)*100/k2.ammo)),experience:e.kills*400+(e.gear.profile?.xp||0),honor:e.kills*2+(e.gear.profile?.honor||0),
  credits:credits(e),iridium:e.kills+(e.gear.profile?.uri||0)};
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
 if(!p.goal&&!e.attacking&&e.pilotHull<k2.hull&&!e.mobs.some(m=>m.provoked))
  e.pilotHull=Math.min(k2.hull,e.pilotHull+support(e.gear).repair*dt/60);
 noticePilot(e,p,dt,safe);
 e.cooldown=Math.max(0,e.cooldown-dt);
 let message;
 for(const m of e.mobs){
  if(safe){m.pulse=m.reply=null;m.provoked=false}
  m.counter=Math.max(0,m.counter-dt);
  if(impacts(m,dt,e)){
   if(e.selected===m)selectTarget(e,null);
   e.kills++;advanceJobs(e,'kill');
   message='+400 EP   +400 Credits   +2 Ehre   +1 Iridium';
  }else roam(m,e,p,dt);
  // Retaliation belongs to the ship that was fired on, even after deselection.
  if(m.provoked&&!m.counter&&Math.hypot(m.x-p.x,m.y-p.y)<=range){
   m.reply=laser(10+Math.floor(random()*11),random);m.counter=1;
   const damage=m.reply.damage,absorb=Math.min(damage*support(e.gear).absorption,e.pilotShield);
   e.pilotShield-=absorb;e.pilotHull=Math.max(0,e.pilotHull-damage+absorb);
   if(!e.pilotHull){
    Object.assign(e,pilotState(),{kills:e.kills,ammo:e.ammo});Object.assign(p,spawn());
    for(const n of e.mobs){n.pulse=n.reply=null;n.pass=null;n.following=n.provoked=false}
    return 'Schiff wiederhergestellt';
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
