import {fleet} from './drohnen.js?v=118';
// The escort drones around the ship: two wings of four, Apis and Zeus behind. Pictures: art/ware.py drohnen.
// Places are [forward, side, up] in sixteenths of the ship cell.
const places=[[4.5,8.6,.4],[4.5,-8.6,.4],[1.6,10.6,.2],[1.6,-10.6,.2],[-2.2,11.4,0],[-2.2,-11.4,0],[-6,10,.2],[-6,-10,.2],[-10.2,3.6,.5],[-10.2,-3.6,.5]];
const views=32, projection=.7, lift=Math.sqrt(1-projection**2), tau=2*Math.PI;
// Every kind and level has its own large sheet (8 x 4 views). It is scaled once to the size on the screen,
// so the drones stay sharp, and only the drones that fly along are loaded.
const sheets=new Map();let changed;
function sheet(name){
 let s=sheets.get(name);
 if(!s){s={image:new Image()};sheets.set(name,s);
  // Only a completely loaded picture may be scaled and kept. A failed one is tried again later.
  s.image.onload=()=>{s.ready=true;changed?.()};s.image.onerror=()=>setTimeout(()=>sheets.delete(name),4000);
  s.image.src='assets/dreh/'+name+'.webp?v=3'}
 return s.ready?s:null;
}
function print(s,size){
 if(s.size===size)return s.canvas;
 const w=size*8,h=size*4;let from=s.image,fw=from.naturalWidth,fh=from.naturalHeight;
 // Halving first keeps the fine lines when the sheet is much larger than needed.
 while(fw>=w*2){const c=Object.assign(document.createElement('canvas'),{width:fw/2|0,height:fh/2|0}),q=c.getContext('2d');q.imageSmoothingQuality='high';q.drawImage(from,0,0,c.width,c.height);from=c;fw=c.width;fh=c.height}
 s.canvas=Object.assign(document.createElement('canvas'),{width:w,height:h});const q=s.canvas.getContext('2d');q.imageSmoothingEnabled=true;q.imageSmoothingQuality='high';q.drawImage(from,0,0,w,h);s.size=size;return s.canvas;
}
let yaw,seen=0;
export const loadSwarm=refresh=>{changed=refresh};
// Course on the ground, without the steps of the printed views.
const course=heading=>Math.atan2(Math.cos(heading),-Math.sin(heading)/projection);
// Drones follow a turn a moment later than the ship.
export function follow(heading,now){
 const want=course(heading),dt=Math.min(.1,Math.max(0,(now-seen)/1000));seen=now;
 if(yaw===undefined)yaw=want;
 const gap=((want-yaw+3*Math.PI)%tau+tau)%tau-Math.PI;
 yaw+=gap*(1-Math.exp(-dt*5));
 return Math.abs(gap)>.004;
}
export function spots(gear,now){
 const s=Math.sin(yaw??0),c=Math.cos(yaw??0);
 return fleet(gear).map(d=>{
  const [x,y,z]=places[d.bay],bob=.14*Math.sin(now/900+d.bay*1.9);
  return {...d,x:x*s+y*c,y:(-x*c+y*s)*projection-(z+bob)*lift};
 });
}
export function drawSwarm(ctx,gear,heading,w,h,pixels,now=performance.now()){
 const turning=follow(heading,now),all=spots(gear,now);
 if(!all.length)return false;
 const m=ctx.getTransform?.()||{a:1,e:0,f:0},k=m.a,unit=pixels/16,size=Math.max(8,Math.round(4.9*unit*k)),frame=((Math.round(yaw*views/tau)%views)+views)%views;
 let waiting=false;
 ctx.save();ctx.setTransform?.(1,0,0,1,0,0);
 for(const d of all.sort((a,b)=>a.y-b.y)){
  const s=sheet(d.kind+'-'+d.level);if(!s){waiting=true;continue}
  // Whole pixels, one to one from the scaled sheet: nothing is smeared.
  ctx.drawImage(print(s,size),frame%8*size,(frame>>3)*size,size,size,Math.round((w/2+d.x*unit)*k+m.e-size/2),Math.round((h/2+d.y*unit)*k+m.f-size/2),size,size);
 }
 ctx.restore();
 if(waiting)return true;
 return turning;
}
// Drones that carry a laser fire along with every salvo.
export const droneTips=(gear,unit)=>spots(gear,typeof performance==='undefined'?0:performance.now()).filter(d=>d.row.some(i=>i?.damage)).map(d=>[d.x*unit,d.y*unit]);
