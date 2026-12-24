import {ships,home} from './daten.js?v=109';
import {station} from './station.js?v=109';

// Display grid. Origin is the upper left.
export const grid = {width:210,height:130};
export const unit=100, speed=ships.k2.speed, viewHeight=650;
export const width=grid.width*unit, height=grid.height*unit;
export const clamp=(n,max)=>Math.max(0,Math.min(max,n));
export const braking=800, brakeDistance=speed*speed/(2*braking);
export function spawn(){
 return {sector:home,x:station.x-600,y:station.y+580,heading:Math.PI/2,goal:null};
}
export function aim(p,dx,dy,scale){
 p.goal={x:clamp(p.x+dx/scale,width),y:clamp(p.y+dy/scale,height)};
}
// Integrate cruise and constant deceleration exactly, including the frame
// that crosses the braking threshold. Arrival is independent of frame rate.
export function remaining(distance,dt,velocity=speed){
 const brakeDistance=velocity*velocity/(2*braking);
 const cruise=Math.max(0,(distance-brakeDistance)/velocity);
 if(dt<=cruise)return distance-velocity*dt;
 const time=Math.max(0,Math.sqrt(2*Math.min(distance,brakeDistance)/braking)-(dt-cruise));
 return braking*time*time/2;
}
export function advance(p,dt,velocity=speed){
 if(!p.goal)return;
 const dx=p.goal.x-p.x,dy=p.goal.y-p.y,d=Math.hypot(dx,dy);
 if(d>0)p.heading=Math.atan2(dy,dx);
 const left=remaining(d,Math.max(0,dt),velocity);
 if(left<.000001){
  p.x=p.goal.x;p.y=p.goal.y;p.goal=null;
 }else{
  p.x+=dx*(d-left)/d;p.y+=dy*(d-left)/d;
 }
}
