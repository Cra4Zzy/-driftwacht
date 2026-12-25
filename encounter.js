import {shotPower,advanceJobs,factor,boosted} from './hangar/profile.js?v=114';
// Laser rounds of one kind, by default of the selected one.
export const rounds=(e,id=e.gear.profile?.round||'ammo')=>id==='ammo'?e.ammo:e.gear.profile[id];
export const allRounds=e=>Object.keys(ammunition).reduce((sum,id)=>sum+rounds(e,id),0);
import {createGear,stats,credits,hullOf,support} from './equipment.js?v=114';
import {armament,npcs,drones,droneKit,home,recovery,uridium,startShip,ammunition,rockets,rocketReload,rocketSpeed,cloakPause} from './daten.js?v=114';
import {spawn} from './flight.js?v=114';
import {protectedAt,atStation} from './station.js?v=114';
import {populate,noticePilot,roam,respawnDelay,retaliationTime} from './traffic.js?v=114';

const range=470, cooldown=.65;
export const laserAccuracy=.8;
// Roll once at launch. Both the renderer and damage resolution use this result.
function laser(damage,random){
 const miss=random()>=laserAccuracy;
 return {age:0,miss,damage:miss?0:damage};
}
function pilotState(){
 return {interest:null,previousX:undefined,previousY:undefined,quiet:0,selected:null,attacking:false,cooldown:0,reload:0,cloaked:false,cloakWait:0,kills:0,
  pilotShield:0,ammo:0};
}
import {gain,wearDown} from './drohnen.js?v=114';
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
// Every laser slot of the ship holds an LF-3. The drones do not count.
export const fullyArmed=g=>g.sets[g.active].lasers.every(i=>i?.type===armament.heavyType);
export function readout(e){
 const shield=stats(e.gear).shield;
 return {shield:shield?Math.ceil(e.pilotShield*100/shield):0,hull:Math.ceil(e.pilotHull*100/hullOf(e.gear).hull),
  laser:Math.min(100,Math.ceil(allRounds(e)*100/hullOf(e.gear).ammo)),experience:e.gear.profile.xp,honor:e.gear.profile.honor,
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
 e.attacking=true;e.cloaked=false;
 return 'Laser aktiv';
}
// Hostile ships lose a cloaked pilot. The first shot ends the cloak.
export function cloak(e){
 if(!support(e.gear).cloak)return 'Kein Tarnmodul montiert';
 if(e.cloaked){e.cloaked=false;return 'Tarnung beendet'}
 if(e.attacking)return 'Keine Tarnung während des Angriffs';
 if(e.cloakWait>0)return 'Tarnung lädt noch '+Math.ceil(e.cloakWait)+' s';
 e.cloaked=true;e.cloakWait=cloakPause;e.interest=null;
 for(const m of e.mobs)m.provoked=false;
 return 'Tarnung aktiv';
}

export function selectRound(e,id){
 const p=e.gear.profile;
 if(!ammunition[id])return;
 p.round=id;
 return ammunition[id].name+' geladen';
}
export function selectRocket(e,id){
 if(!rockets[id])return;
 e.gear.profile.rocket=id;
 return rockets[id].name+' gewählt';
}
// One rocket per order. Launch, flight and hit belong to the chosen target.
export function launch(e,p,random=e.random){
 const m=e.selected,profile=e.gear.profile,type=rockets[profile.rocket];
 if(!m?.hp)return 'Zuerst ein Ziel wählen';
 if(protectedAt(p))return 'Zum Angriff die Schutzzone verlassen';
 if(!profile.rockets[profile.rocket])return 'Keine '+type.name+' an Bord';
 if(e.reload>0)return 'Rakete lädt nach';
 const distance=Math.hypot(m.x-p.x,m.y-p.y);
 if(distance>type.range)return 'Ziel außer Reichweite';
 const [low,high]=type.damage,boost=profile.boost.rocket;
 const power=(low+random()*(high-low))*factor(profile,'rocket')*boosted(profile,'b-schaden');
 if(boost?.left>0)boost.left--;
 profile.rockets[profile.rocket]--;
 e.reload=e.reloadTime=rocketReload*support(e.gear).reload;e.cloaked=false;
 m.missile={...laser(Math.round(power),random),kind:profile.rocket,x:p.x,y:p.y,heading:p.heading||0,ship:profile.ship,rack:e.launches=(e.launches||0)+1,time:Math.max(.12,distance/rocketSpeed)};
 m.disengageAt=m.time+retaliationTime;
 if(!m.provoked){m.provoked=true;m.counter=.4}
 return type.name+' gestartet';
}
function hurt(m,damage){
 if(!m.hp)return false;
 const absorb=Math.min(m.shield,damage*.5);
 m.shield-=absorb;m.hp=Math.max(0,m.hp-damage+absorb);
 if(m.hp)return false;
 m.respawn=respawnDelay;m.following=m.provoked=false;m.reply=m.missile=null;
 return true;
}
function strike(m,dt){
 const r=m.missile;
 if(!r)return false;
 r.age+=dt;
 if(!r.landed&&r.age>=r.time){r.landed=true;if(!r.miss&&hurt(m,r.damage))return true}
 if(r.age>r.time+.9)m.missile=null;
 return false;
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
 return hurt(m,shot.damage);
}
export function step(e,p,dt,random=Math.random){
 const safe=protectedAt(p);
 if(e.gear.profile?.boost.shield)e.pilotShield=Math.min(e.pilotShield,stats(e.gear).shield);
 if(safe)e.attacking=false;
 if(!p.goal&&!e.attacking&&e.pilotHull<hullOf(e.gear).hull&&!e.mobs.some(m=>m.provoked)){
  const {hull}=hullOf(e.gear),dock=atStation(p)?hull*recovery.station:0;
  e.pilotHull=Math.min(hull,e.pilotHull+(support(e.gear).repair/60+dock)*dt);
 }
 noticePilot(e,p,dt,safe||e.cloaked);
 if(!e.cloaked)e.cloakWait=Math.max(0,(e.cloakWait||0)-dt);
 e.cooldown=Math.max(0,e.cooldown-dt);e.reload=Math.max(0,(e.reload||0)-dt);
 let message=e.news;e.news=undefined;
 for(const m of e.mobs){
  if(safe){m.pulse=m.reply=m.missile=null;m.provoked=false}
  m.counter=Math.max(0,m.counter-dt);
  const hp=m.hp;
  if(impacts(m,dt,e)|strike(m,dt)&&hp){
   if(e.selected===m)selectTarget(e,null);
   const {profile}=e.gear,reward={...npcs[m.type].reward};
   reward.xp=Math.round(reward.xp*boosted(profile,'b-ep'));reward.honor=Math.round(reward.honor*boosted(profile,'b-ehre'));
   e.kills++;
   for(const key of Object.keys(reward))profile[key]+=reward[key];
   const done=advanceJobs(e,m.type==='streuner'?'kill':m.type);
   const grown=gain(e.gear,npcs[m.type].drone);
   // Parts of the building plans for the ninth and tenth drone.
   const plan=['apis','zeus'].find(id=>drones[id].from===m.type);
   if(plan)profile.parts[plan]++;
   message=rewardText(reward)+done.map(name=>'   Auftrag erledigt: '+name).join('')+grown.map(t=>'   '+t).join('')+(plan?'   Bauteil '+drones[plan].name+' '+profile.parts[plan]+' / '+droneKit:'');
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
    const lost=wearDown(e.gear,random);if(lost.length)e.news='Drohne verloren: '+lost.join(', ');
    e.pilotShield=Math.min(e.pilotShield||0,stats(e.gear).shield);
    Object.assign(p,spawn());
    if(sector&&sector!==home)enterSector(e,home);
    for(const n of e.mobs){n.pulse=n.reply=n.missile=null;n.pass=null;n.following=n.provoked=false}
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
  const {round}=e.gear.profile,kind=ammunition[round],sab=!!kind.leech;
  if(round==='ammo')e.ammo-=load.cost;else e.gear.profile[round]-=load.cost;
  m.pulse={...laser(shotPower(e,load),random),sab,heading:p.heading,color:fullyArmed(e.gear)?kind.full:kind.color,slots:[...load.slots],salvo:e.salvos=(e.salvos||0)+1};
  m.disengageAt=m.time+retaliationTime;
  if(!m.provoked){m.provoked=true;m.counter=.4}
  if(rounds(e)<load.cost){e.attacking=false;return 'Munition nachladen'}
 }
 return message;
}
