import {width,height,unit} from './flight.js?v=114';
import {station} from './station.js?v=114';
import {sectors,npcs,home as start} from './daten.js?v=114';

// The population and detection distances are A-01 tuning values.
export const population=120, npcSpeed=96, respawnDelay=6;
const margin=75, exclusion=station.radius+16*unit, tau=2*Math.PI;
const distance2=(a,b)=>(a.x-b.x)**2+(a.y-b.y)**2;
function insideMap(x,y){
 return x>=margin&&y>=margin&&x<=width-margin&&y<=height-margin;
}

// Test the closest point on the entire segment, including chords across the buffer.
export function clearPath(from,x,y,zone=station){
 if(!insideMap(x,y))return false;
 if(!zone)return true;
 const dx=x-from.x,dy=y-from.y,ax=from.x-zone.x,ay=from.y-zone.y;
 const t=Math.max(0,Math.min(1,-(ax*dx+ay*dy)/(dx*dx+dy*dy||1)));
 return (ax+t*dx)**2+(ay+t*dy)**2>=exclusion**2;
}

// A-01 tuning: four pairs, four trios, four groups of four, 12 long-range scouts.
const groupSizes=[2,3,4,2,3,4,2,3,4,2,3,4],scouts=12;
function around(center,radius,angle){
 return {x:center.x+radius*Math.cos(angle),y:center.y+radius*Math.sin(angle)};
}
function available(p,m,others,pilot){
 return (!pilot||(distance2(p,pilot)>=1300**2&&distance2(p,m)>=900**2))
  && !others.some(n=>n.hp&&distance2(p,n)<95**2);
}

function spawnPoint(m,others,pilot,random){
 const clearance=m.kind==='center'?exclusion+300:exclusion;
 // Replacements can rejoin a busy group from outside the pilot's view.
 if(m.kind==='group'){
  const angle=random()*tau;
  for(let i=0;i<60;i++){
   const p=around(m.home,i<30?100+random()*150:1800,angle+i*2.39996323);
   if(clearPath(m.home,p.x,p.y,m.zone)&&available(p,m,others,pilot))return p;
  }
 }
 // Sample directly so that open space and chance encounters both occur.
 for(let i=0;i<48;i++){
  const p={x:margin+random()*(width-2*margin),y:margin+random()*(height-2*margin)};
  if((!m.zone||distance2(p,station)>=clearance**2)&&available(p,m,others,pilot))return p;
 }
 for(let y=500;y<height;y+=900)for(let x=500;x<width;x+=900){
  const p={x,y};
  if((!m.zone||distance2(p,station)>=clearance**2)&&available(p,m,others,pilot))return p;
 }
}

function place(m,others,pilot,random){
 const best=spawnPoint(m,others,pilot,random);
 if(m.kind==='local')m.home=best;
 Object.assign(m,best,{hp:npcs[m.type].hull,shield:npcs[m.type].shield,respawn:0,pulse:null,reply:null,missile:null,counter:0,
  time:random()*10,provoked:false,following:false,pass:null,disengageAt:0,
  nearby:false,rest:0,moving:true,heading:random()*tau});
 course(m,random);
 m.visualHeading=m.heading;
}

function course(m,random){
 if(m.home){
  const angle=random()*tau;
  for(let i=0;i<16;i++){
   const p=around(m.home,m.radius*Math.sqrt(random()),angle+i*2.39996323);
   if(distance2(m,p)<100**2||!clearPath(m,p.x,p.y,m.zone))continue;
   m.goal=p;m.heading=Math.atan2(p.y-m.y,p.x-m.x);return;
  }
  // Recover from a chase around the protected circle without crossing it.
  if(clearPath(m,m.home.x,m.home.y,m.zone)){
   m.goal=m.home;return;
  }
 }
 const distance=700+random()*1700;
 const angle=m.heading+(random()-.5)*3.6;
 // Try other bearings at the sector edge or near the protected circle.
 for(let i=0;i<24;i++){
  const a=angle+i*2.39996323;
  const dx=Math.cos(a),dy=Math.sin(a);
  // Allow shorter legs up to a boundary so the rim and corners stay populated.
  const leg=i<12?distance:240;
  const x=m.x+leg*dx,y=m.y+leg*dy;
  if(clearPath(m,x,y,m.zone)){
   m.goal={x,y};m.heading=a;return;
   }
 }
 m.goal=null;
}

export function populate(random,sector=start){
 const mobs=[],mix=sectors[sector],zone=mix.station?station:null;
 const pick=(list,i)=>list[i%list.length];
 function add(kind,type,home=null){
  const radius=kind==='group'?260:kind==='local'?300+random()*250:0;
  const m={id:mobs.length,kind,type,zone,home,radius,speed:npcSpeed*npcs[type].speed/npcs.streuner.speed};
  place(m,mobs,null,random);
  mobs.push(m);
 }
 const singles=population-scouts-groupSizes.reduce((a,b)=>a+b,0);
 for(let i=0;i<singles;i++)add('local',pick(mix.singles,i));
 for(let i=0;i<scouts;i++)add('scout',pick(mix.scouts,i));
 for(const [n,size] of groupSizes.entries()){
  const center=spawnPoint({kind:'center',zone},mobs,null,random);
  for(let i=0;i<size;i++)add('group',pick(mix.groups,n),center);
 }
 return mobs;
}

// Commit to a world-space pass. A pilot turning mid-pass cannot tow the NPC.
export const retaliationTime=4;
function combatPass(m,p,random){
 const dx=p.x-m.x,dy=p.y-m.y,d=Math.hypot(dx,dy);
 const ux=d?dx/d:Math.cos(m.heading),uy=d?dy/d:Math.sin(m.heading);
 const offset=(random()<.5?-1:1)*(90+random()*80);
 for(const side of [offset,-offset,0]){
  const x=p.x+260*ux-side*uy,y=p.y+260*uy+side*ux;
  if(clearPath(m,x,y,m.zone))return {x,y};
 }
 // At a boundary, turn back at the pilot if there is a clear approach.
 return d>100&&clearPath(m,p.x,p.y,m.zone)?{x:p.x,y:p.y}:null;
}

function move(m,x,y,dt){
 const dx=x-m.x,dy=y-m.y,d=Math.hypot(dx,dy);
 const travel=Math.min(d,(m.speed||npcSpeed)*dt);
 m.moving=travel>0;
 if(d){
  m.heading=Math.atan2(dy,dx);
  m.x+=dx*travel/d;m.y+=dy*travel/d;
 }
 return travel===d;
}

// Only roll when a moving pilot enters the neighborhood. Never arm retaliation.
export function noticePilot(e,p,dt,safe){
 const moving=e.previousX!==undefined&&Math.hypot(p.x-e.previousX,p.y-e.previousY)>.01;
 e.previousX=p.x;e.previousY=p.y;
 e.quiet=Math.max(0,(e.quiet||0)-dt);
 const blocked=safe||e.attacking||!moving||e.mobs.some(m=>m.provoked);
 let candidate,nearest=360**2;
 for(const m of e.mobs){
  const d=distance2(m,p);
  if(d>460**2)m.nearby=false;
  if(!m.hp||m.nearby||d>360**2)continue;
  m.nearby=true;
  if(d<nearest){candidate=m;nearest=d}
 }
 if(e.interest){
  const a=e.interest;
  a.left-=dt;
  if(blocked||!a.m.hp||a.left<=0||distance2(a.m,p)>590**2)e.interest=null;
 }
 if(!blocked&&!e.interest&&!e.quiet&&candidate&&e.random()<.58){
  e.interest={m:candidate,left:1.2+e.random()*1.1};
  e.quiet=7;
 }
}

export function roam(m,e,p,dt){
 if(!m.hp){
  m.respawn-=dt;
  if(m.respawn<=1e-9)place(m,e.mobs,p,e.random);
  return;
 }
 m.time+=dt;
 if(m.provoked&&(m.time>=m.disengageAt||distance2(m,p)>900**2))m.provoked=false;
 if(m.provoked){
  m.pass??=combatPass(m,p,e.random);
  if(!m.pass)m.provoked=false;
 }
 if(m.following&&!m.provoked)m.heading=Math.atan2(m.y-p.y,m.x-p.x);
 m.following=m.provoked;
 if(m.provoked){
  m.goal=null;m.rest=0;
  if(move(m,m.pass.x,m.pass.y,dt))m.pass=null;
  m.heading=Math.atan2(p.y-m.y,p.x-m.x);
 }else{
  m.pass=null;
  if(e.interest?.m===m){
   const dx=p.x-m.x,dy=p.y-m.y,d=Math.hypot(dx,dy);
   const k=Math.max(0,1-110/(d||1));
   const x=m.x+dx*k,y=m.y+dy*k;
   m.rest=0;m.goal=null;m.moving=false;
   if(clearPath(m,x,y,m.zone)){
    move(m,x,y,dt);
    m.heading=Math.atan2(dy,dx);
   }else e.interest=null;
  }else if(m.rest>0){
   m.rest-=dt;m.moving=false;
  }else{
   if(!m.goal)course(m,e.random);
   if(m.goal&&move(m,m.goal.x,m.goal.y,dt)){
    m.goal=null;
    if(m.home&&distance2(m,m.home)<=m.radius**2)m.rest=1+e.random()*5;
   }
  }
 }
 const delta=m.heading-m.visualHeading;
 const arc=Math.atan2(Math.sin(delta),Math.cos(delta));
 m.visualHeading+=Math.max(-7*dt,Math.min(7*dt,arc));
}
