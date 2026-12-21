import {spawn,unit} from './flight.js?v=3';
import {protectedAt,station} from './station.js?v=4';

// Start at the western tangent of the patrol, well beyond the station view.
const rx=165, clearance=16*unit;
export const route=Object.freeze({x:station.x+station.radius+clearance+rx,y:station.y,rx,ry:154});
const range=470, cooldown=.65;
export function patrol(seconds){
 const t=seconds*2*Math.PI/28;
 return {x:route.x-route.rx*Math.cos(t),y:route.y+route.ry*Math.sin(t),
         heading:Math.atan2(route.ry*Math.cos(t),route.rx*Math.sin(t))};
}

export function encounter(){
 return {time:0,visualHeading:patrol(0).heading,...patrol(0),hp:800,shield:400,selected:false,attacking:false,
  cooldown:0,counter:0,respawn:0,pulse:null,reply:null,kills:0,
  pilotShield:1000,pilotHull:2000,ammo:1000};
}

export function readout(e){
 return {shield:Math.ceil(e.pilotShield/10),hull:Math.ceil(e.pilotHull/20),
  laser:Math.ceil(e.ammo/10),experience:e.kills*400,honor:e.kills*2,
  credits:e.kills*400,iridium:e.kills};
}

export function toggleAttack(e,p){
 if(!e.selected||!e.hp)return 'Zuerst ein Ziel wählen';
 if(e.attacking){e.attacking=false;return 'Angriff beendet'}
 if(protectedAt(p))return 'Zum Angriff die Schutzzone verlassen';
 if(!e.ammo)return 'Laser leer';
 if(Math.hypot(e.x-p.x,e.y-p.y)>range)return 'Ziel außer Reichweite';
 e.attacking=true;e.counter=Math.max(e.counter,.4);
 return 'Laser aktiv';
}

// Times in seconds. The encounter belongs to the current flight.
export function step(e,p,dt,random=Math.random){
 const alive=e.hp>0;
 const message=advanceEncounter(e,p,dt,random);
 // Turn by the shortest arc, including at the wrap and on target acquisition.
 const delta=e.heading-e.visualHeading;
 const arc=Math.atan2(Math.sin(delta),Math.cos(delta));
 const limit=dt*7;
 e.visualHeading=alive?e.visualHeading+Math.max(-limit,Math.min(limit,arc)):e.heading;
 return message;
}
function advanceEncounter(e,p,dt,random){
 if(protectedAt(p)&&(e.attacking||e.pulse||e.reply)){
  e.attacking=false;e.pulse=e.reply=null;
 }
 e.cooldown=Math.max(0,e.cooldown-dt);
 e.counter=Math.max(0,e.counter-dt);
 for(const key of ['pulse','reply']){
  if(e[key]&&(e[key].age+=dt)>1)e[key]=null;
 }
 // Apply damage once, when a bolt reaches its target.
 if(e.pulse&&!e.pulse.landed&&e.pulse.age>=.16){
  e.pulse.landed=true;
  const damage=e.pulse.damage,absorb=Math.min(e.shield,damage*.5);
  e.shield-=absorb;e.hp=Math.max(0,e.hp-damage+absorb);
  if(!e.hp){
   e.attacking=e.selected=false;e.kills++;e.respawn=6;e.reply=null;
   return '+400 EP   +400 Credits   +2 Ehre   +1 Iridium';
  }
 }
 if(!e.hp){
  e.respawn-=dt;
  if(e.respawn<=0)Object.assign(e,patrol(0),{time:0,hp:800,shield:400,respawn:0});
  return;
 }
 if(!e.attacking){
  e.time+=dt;
  Object.assign(e,patrol(e.time));
  return;
 }
 const dx=e.x-p.x,dy=e.y-p.y;
 if(Math.hypot(dx,dy)>range){e.attacking=false;return 'Ziel außer Reichweite'}
 p.heading=Math.atan2(dy,dx);
 e.heading=p.heading+Math.PI;
 if(!e.cooldown){
  e.cooldown=cooldown;e.ammo--;
  e.pulse={age:0,damage:60};
  if(!e.ammo){e.attacking=false;return 'Laser leer'}
 }
 if(!e.counter){
  const damage=10+Math.floor(random()*11),absorb=Math.min(damage,e.pilotShield);
  e.pilotShield-=absorb;e.pilotHull=Math.max(0,e.pilotHull-damage+absorb);
  e.reply={age:0,damage};e.counter=1;
  if(!e.pilotHull){
   Object.assign(e,encounter());Object.assign(p,spawn());
   return 'Schiff wiederhergestellt';
  }
 }
}
