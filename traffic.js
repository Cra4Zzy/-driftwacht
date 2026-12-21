import {width,height,unit} from './flight.js?v=3';
import {station} from './station.js?v=4';

// The population and detection distances are A-01 tuning values.
export const population=120, npcSpeed=270, respawnDelay=6;
const margin=75, exclusion=station.radius+16*unit, tau=2*Math.PI;
const distance2=(a,b)=>(a.x-b.x)**2+(a.y-b.y)**2;
function insideMap(x,y){
 return x>=margin&&y>=margin&&x<=width-margin&&y<=height-margin;
}

// Test the closest point on the entire segment, including chords across the buffer.
export function clearPath(from,x,y){
 if(!insideMap(x,y))return false;
 const dx=x-from.x,dy=y-from.y,ax=from.x-station.x,ay=from.y-station.y;
 const t=Math.max(0,Math.min(1,-(ax*dx+ay*dy)/(dx*dx+dy*dy||1)));
 return (ax+t*dx)**2+(ay+t*dy)**2>=exclusion**2;
}

// Pick the emptiest of several valid random positions, without assigning territories.
// A replacement appears away from the pilot and from its previous wreck.
function place(m,others,pilot,random){
 let best,score=-1;
 for(let i=0;i<16;i++){
  const p={x:margin+random()*(width-2*margin),y:margin+random()*(height-2*margin)};
  if(distance2(p,station)<exclusion**2)continue;
  if(pilot&&(distance2(p,pilot)<1300**2||distance2(p,m)<900**2))continue;
  let gap=Infinity;
  for(const other of others)if(other.hp)gap=Math.min(gap,distance2(p,other));
  if(gap>score){best=p;score=gap}
 }
 if(!best){
  // A bounded fallback also works with a constant random source.
  best=[{x:500,y:500},{x:width-500,y:500},{x:500,y:height-500},{x:width-500,y:height-500}]
   .find(p=>!pilot||(distance2(p,pilot)>1300**2&&distance2(p,m)>900**2));
 }
 Object.assign(m,best,{hp:800,shield:400,respawn:0,pulse:null,reply:null,counter:0,
  time:random()*10,provoked:false,following:false,pass:null,disengageAt:0,moving:true,heading:random()*tau});
 course(m,random);
 m.visualHeading=m.heading;
}

function course(m,random){
 const distance=700+random()*1700;
 const angle=m.heading+(random()-.5)*3.6;
 // Try other bearings at the sector edge or near the protected circle.
 for(let i=0;i<24;i++){
  const a=angle+i*2.39996323;
  const dx=Math.cos(a),dy=Math.sin(a);
  // Allow shorter legs up to a boundary so the rim and corners stay populated.
  const leg=i<12?distance:240;
  const x=m.x+leg*dx,y=m.y+leg*dy;
  if(clearPath(m,x,y)){
   m.goal={x,y};m.heading=a;return;
   }
 }
 m.goal=null;
}

export function populate(random){
 const mobs=[];
 for(let id=0;id<population;id++){
  const m={id};
  place(m,mobs,null,random);
  mobs.push(m);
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
  if(clearPath(m,x,y))return {x,y};
 }
 // At a boundary, turn back at the pilot if there is a clear approach.
 return d>100&&clearPath(m,p.x,p.y)?{x:p.x,y:p.y}:null;
}

function move(m,x,y,dt){
 const dx=x-m.x,dy=y-m.y,d=Math.hypot(dx,dy);
 const travel=Math.min(d,npcSpeed*dt);
 m.moving=travel>0;
 if(d){
  m.heading=Math.atan2(dy,dx);
  m.x+=dx*travel/d;m.y+=dy*travel/d;
 }
 return travel===d;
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
  m.goal=null;
  if(move(m,m.pass.x,m.pass.y,dt))m.pass=null;
  m.heading=Math.atan2(p.y-m.y,p.x-m.x);
 }else{
  m.pass=null;
  if(!m.goal)course(m,e.random);
  if(m.goal&&move(m,m.goal.x,m.goal.y,dt))m.goal=null;
 }
 const delta=m.heading-m.visualHeading;
 const arc=Math.atan2(Math.sin(delta),Math.cos(delta));
 m.visualHeading+=Math.max(-7*dt,Math.min(7*dt,arc));
}
