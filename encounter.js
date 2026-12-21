import {spawn} from './flight.js?v=4';
import {protectedAt} from './station.js?v=5';
import {populate,noticePilot,roam,respawnDelay,retaliationTime} from './traffic.js?v=7';

const range=470, cooldown=.65;
export const laserAccuracy=.8;
// Roll once at launch. Both the renderer and damage resolution use this result.
function laser(damage,random){
 const miss=random()>=laserAccuracy;
 return {age:0,miss,damage:miss?0:damage};
}
function pilotState(){
 return {interest:null,previousX:undefined,previousY:undefined,quiet:0,selected:null,attacking:false,cooldown:0,kills:0,
  pilotShield:1000,pilotHull:2000,ammo:1000};
}
export function encounter(random=Math.random){
 return {...pilotState(),mobs:populate(random),random};
}
export function readout(e){
 return {shield:Math.ceil(e.pilotShield/10),hull:Math.ceil(e.pilotHull/20),
  laser:Math.ceil(e.ammo/10),experience:e.kills*400,honor:e.kills*2,
  credits:e.kills*400,iridium:e.kills};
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
 if(!e.ammo)return 'Laser leer';
 if(Math.hypot(m.x-p.x,m.y-p.y)>range)return 'Ziel außer Reichweite';
 e.attacking=true;
 return 'Laser aktiv';
}

// A shot always belongs to its original target, even after switching targets.
function impacts(m,dt){
 if(m.reply&&(m.reply.age+=dt)>1)m.reply=null;
 const shot=m.pulse;
 if(!shot)return false;
 shot.age+=dt;
 if(shot.age>1)m.pulse=null;
 if(shot.landed||shot.age<.16)return false;
 shot.landed=true;
 if(shot.miss)return false;
 const absorb=Math.min(m.shield,shot.damage*.5);
 m.shield-=absorb;m.hp=Math.max(0,m.hp-shot.damage+absorb);
 if(m.hp)return false;
 m.respawn=respawnDelay;m.following=m.provoked=false;m.reply=null;
 return true;
}
export function step(e,p,dt,random=Math.random){
 const safe=protectedAt(p);
 if(safe)e.attacking=false;
 noticePilot(e,p,dt,safe);
 e.cooldown=Math.max(0,e.cooldown-dt);
 let message;
 for(const m of e.mobs){
  if(safe){m.pulse=m.reply=null;m.provoked=false}
  m.counter=Math.max(0,m.counter-dt);
  if(impacts(m,dt)){
   if(e.selected===m)selectTarget(e,null);
   e.kills++;
   message='+400 EP   +400 Credits   +2 Ehre   +1 Iridium';
  }else roam(m,e,p,dt);
  // Retaliation belongs to the ship that was fired on, even after deselection.
  if(m.provoked&&!m.counter&&Math.hypot(m.x-p.x,m.y-p.y)<=range){
   m.reply=laser(10+Math.floor(random()*11),random);m.counter=1;
   const damage=m.reply.damage,absorb=Math.min(damage,e.pilotShield);
   e.pilotShield-=absorb;e.pilotHull=Math.max(0,e.pilotHull-damage+absorb);
   if(!e.pilotHull){
    Object.assign(e,pilotState());Object.assign(p,spawn());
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
  e.cooldown=cooldown;e.ammo--;
  m.pulse=laser(60,random);
  m.disengageAt=m.time+retaliationTime;
  if(!m.provoked){m.provoked=true;m.counter=.4}
  if(!e.ammo){e.attacking=false;return 'Laser leer'}
 }
 return message;
}
