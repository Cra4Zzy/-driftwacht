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
  time:random()*10,provoked:false,following:false,followUntil:0,roamUntil:0,moving:true,heading:random()*tau});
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

// A passing pilot can attract two curious ships. Keep their approach bearings
// independent and leave room for ships already following from that direction.
function follow(m,p,e){
 const d2=distance2(m,p);
 if(m.provoked&&d2>900**2)m.provoked=false;
 if(!m.provoked){
  if(m.time<m.roamUntil||d2>(m.following?660:420)**2)return null;
  if(m.following&&m.time>=m.followUntil)return null;
 }
 if(!m.following){
  const a=Math.atan2(m.y-p.y,m.x-p.x),r=180+e.random()*80;
  const dx=r*Math.cos(a),dy=r*Math.sin(a);
  if(!m.provoked){
   let count=0;
   for(const n of e.mobs){
    if(!n.hp||!n.following)continue;
    if(++count>=2||(dx-n.dx)**2+(dy-n.dy)**2<145**2)return null;
   }
  }
  m.dx=dx;m.dy=dy;m.followUntil=m.time+6+e.random()*5;
 }
 const x=p.x+m.dx,y=p.y+m.dy;
 return clearPath(m,x,y)?{x,y}:null;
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
  m.following=true;m.goal=null;
  if(move(m,s.x,s.y,dt)){m.heading=Math.atan2(-m.dy,-m.dx);m.moving=false}
 }else{
  if(m.following){
   m.following=false;m.roamUntil=m.time+12+e.random()*8;
   m.heading=Math.atan2(m.y-p.y,m.x-p.x);
  }
  if(!m.goal)course(m,e.random);
  if(m.goal&&move(m,m.goal.x,m.goal.y,dt))m.goal=null;
 }
 if(m.provoked)m.heading=Math.atan2(p.y-m.y,p.x-m.x);
 const delta=m.heading-m.visualHeading;
 const arc=Math.atan2(Math.sin(delta),Math.cos(delta));
 m.visualHeading+=Math.max(-7*dt,Math.min(7*dt,arc));
}
