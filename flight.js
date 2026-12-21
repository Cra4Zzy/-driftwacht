import {station} from './station.js?v=4';

// Display grid. Origin is the upper left.
export const grid = {width:210,height:130};
// Driftwacht tuning, not measured Flash constants.
export const unit=100, speed=320, viewHeight=650;
export const width=grid.width*unit, height=grid.height*unit;
export const clamp=(n,max)=>Math.max(0,Math.min(max,n));
export function spawn(){
 // Clearance below the western docking arm, including its lower antenna.
 return {x:station.x-545,y:station.y+204,heading:Math.PI/2,goal:null};
}
export function aim(p,dx,dy,scale){
 p.goal={x:clamp(p.x+dx/scale,width),y:clamp(p.y+dy/scale,height)};
}
export function advance(p,dt){
 if(!p.goal)return;
 const dx=p.goal.x-p.x,dy=p.goal.y-p.y,d=Math.hypot(dx,dy);
 if(d>0)p.heading=Math.atan2(dy,dx);
 const step=dt*speed;
 if(d<=step){
  p.x=p.goal.x;p.y=p.goal.y;p.goal=null;
 }else{
  p.x+=dx*step/d;p.y+=dy*step/d;
 }
}
