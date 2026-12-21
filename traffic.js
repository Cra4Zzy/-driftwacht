import {width,height,unit} from './flight.js?v=3';
import {station} from './station.js?v=4';

// The population and detection distances are A-01 tuning values.
export const population=144, npcSpeed=270, respawnDelay=6;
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
  time:random()*10,provoked:false,slot:-1,followUntil:0,roamUntil:0,moving:true,heading:random()*tau});
 course(m,random);
 m.visualHeading=m.heading;
}

function course(m,random){
 const distance=700+random()*1700;
 const angle=m.heading+(random()-.5)*3.6;
 // Try other bearings at the sector edge or near the protected circle.
 for(let i=0;i<12;i++){
  const a=angle+i*2.39996323;
  const dx=Math.cos(a),dy=Math.sin(a);
  // Allow shorter legs up to a boundary so the rim and corners stay populated.
  for(let leg=distance;leg>=180;leg*=.55){
   const x=m.x+leg*dx,y=m.y+leg*dy;
   if(clearPath(m,x,y)){
    m.goal={x,y};m.heading=a;return;
   }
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

// Approach a nearby pilot from different sides. Recheck the position whenever
// the pilot moves so no follower cuts through the exclusion circle.
const slots=Array.from({length:8},(_,i)=>{
 const angle=i*tau/8+.12,r=[239,174,207,265,186,248,172,221][i];
 return {x:r*Math.cos(angle),y:r*Math.sin(angle)};
});
function offset(m,slot){
 const phase=m.time*.51+m.id;
 return {x:slots[slot].x+24*Math.sin(phase),y:slots[slot].y+21*Math.cos(phase*.79)};
}
function follow(m,p,e){
 const engaged=e.attacking&&e.selected===m;
 // Idle followers peel away individually instead of parking around a stopped pilot.
 if(!engaged&&m.slot>=0&&m.time>=m.followUntil){
  m.roamUntil=m.time+9+e.random()*8;
  m.heading=Math.atan2(m.y-p.y,m.x-p.x);
 }
 if(!engaged&&m.time<m.roamUntil)return null;
 if(distance2(m,p)>(m.slot<0?1050:1300)**2)return null;
 if(m.slot>=0){
  const s=offset(m,m.slot);
  if(clearPath(m,p.x+s.x,p.y+s.y))return s;
 }
 let best=Infinity,index=-1;
 for(let i=0;i<slots.length;i++){
  const x=p.x+slots[i].x,y=p.y+slots[i].y,d=(x-m.x)**2+(y-m.y)**2;
  if(d<best&&clearPath(m,x,y)&&!e.mobs.some(n=>n.hp&&n.slot===i)){
   best=d;index=i;
  }
 }
 if(index<0)return null;
 m.goal=null;m.slot=index;m.followUntil=m.time+10+e.random()*14;
 return slots[index];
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
 const s=follow(m,p,e);
 if(s){
  if(move(m,p.x+s.x,p.y+s.y,dt)){m.heading=Math.atan2(-s.y,-s.x);m.moving=false}
 }else{
  m.slot=-1;
  if(!m.goal)course(m,e.random);
  if(m.goal&&move(m,m.goal.x,m.goal.y,dt))m.goal=null;
 }
 if(e.attacking&&e.selected===m)m.heading=Math.atan2(p.y-m.y,p.x-m.x);
 const delta=m.heading-m.visualHeading;
 const arc=Math.atan2(Math.sin(delta),Math.cos(delta));
 m.visualHeading+=Math.max(-7*dt,Math.min(7*dt,arc));
}
