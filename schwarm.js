import {fleet} from './drohnen.js?v=115';
// The escort drones around the ship: two wings of four, Apis and Zeus behind. Pictures: art/ware.py drohnen.
// Places are [forward, side, up] in sixteenths of the ship cell.
const places=[[4.5,8.6,.4],[4.5,-8.6,.4],[1.6,10.6,.2],[1.6,-10.6,.2],[-2.2,11.4,0],[-2.2,-11.4,0],[-6,10,.2],[-6,-10,.2],[-10.2,3.6,.5],[-10.2,-3.6,.5]];
const row={flax:0,iris:6,apis:12,zeus:18}, cell=96, views=32, projection=.7, lift=Math.sqrt(1-projection**2), tau=2*Math.PI;
const sheet=typeof Image==='undefined'?null:new Image();
let yaw,seen=0;
export function loadSwarm(refresh){
 if(!sheet||sheet.src)return;
 sheet.onload=refresh;sheet.src='assets/ships/drohnen.webp?v=1';
}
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
 if(!sheet?.naturalWidth)return true;
 const unit=pixels/16,size=4.5*unit,frame=((Math.round(yaw*views/tau)%views)+views)%views;
 ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
 for(const d of all.sort((a,b)=>a.y-b.y))ctx.drawImage(sheet,frame*cell,(row[d.kind]+d.level-1)*cell,cell,cell,w/2+d.x*unit-size/2,h/2+d.y*unit-size/2,size,size);
 return turning;
}
// Drones that carry a laser fire along with every salvo.
export const droneTips=(gear,unit)=>spots(gear,typeof performance==='undefined'?0:performance.now()).filter(d=>d.row.some(i=>i?.damage)).map(d=>[d.x*unit,d.y*unit]);
