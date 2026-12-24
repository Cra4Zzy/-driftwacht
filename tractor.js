// The simulation and the drawing pass share one clock. Distances below
// are in map units, with the origin on the underside of the K2.
export const captureSeconds=1;
const tau=2*Math.PI;
function ease(a,b,t){
 const v=Math.max(0,Math.min(1,(t-a)/(b-a)));
 return v*v*(3-2*v);
}
export function lift(elapsed){
 const t=Math.min(1,Math.max(0,elapsed/captureSeconds));
 const travel=ease(.13,.93,t**1.25);
 return {t,travel,scale:1-.79*ease(.32,.94,t),
  alpha:1-ease(.78,.93,t),power:ease(0,.14,t)*(1-ease(.78,1,t))};
}
function glow(c,x,y,rx,ry,colour,alpha){
 c.save();c.translate(x,y);c.scale(rx,ry);
 c.globalAlpha=alpha;
 const g=c.createRadialGradient(0,0,0,0,0,1);
 g.addColorStop(0,colour);g.addColorStop(.38,colour+'65');g.addColorStop(1,colour+'00');
 c.fillStyle=g;c.fillRect(-1,-1,2,2);
 c.restore();
}
function arc(c,y,r,start,length,width,colour,alpha){
 c.strokeStyle=colour;c.lineWidth=width;c.globalAlpha=alpha;
 c.beginPath();c.ellipse(0,y,r,r*.25,0,start,start+length);c.stroke();
}
function column(c,y,r,power,t){
 // A soft volume behind the load. The bright edge filaments converge
 // at the emitter and are dimmer than the light scattered by the cargo.
 const gradient=c.createLinearGradient(0,0,0,y);
 gradient.addColorStop(0,'#b3fbff');gradient.addColorStop(.32,'#55d8ff');
 gradient.addColorStop(.82,'#357dff');gradient.addColorStop(1,'#30dcff22');
 c.fillStyle=gradient;
 for(let i=1;i<=9;i++){
  const a=2+i*.68,b=r*i/8;
  c.globalAlpha=power*(.041+.029*(1-i/9));
  c.beginPath();c.moveTo(-a,0);c.lineTo(a,0);
  c.lineTo(b,y);c.quadraticCurveTo(0,y+r*.46,-b,y);c.fill();
 }
 for(let i=0;i<16;i++){
  const k=Math.cos(i*2.4+t*2.2);
  c.strokeStyle=gradient;c.lineWidth=i%4?.42:.85;
  c.globalAlpha=power*(i%4?.13:.31);
  c.beginPath();c.moveTo(k*5,0);
  c.quadraticCurveTo(k*r*.51,y*.56,k*r,y);c.stroke();
 }
}
function stream(c,t,y,r,power,front,accent){
 // Project points on a tapered helix. The rear half is occluded by the load.
 for(let i=0;i<62;i++){
  const phase=i*2.0657+t*4.2;
  const z=Math.sin(phase);
  if((z>0)!==front)continue;
  const v=1-((i*.618034+t*(1.45+(i%7)*.18))%1);
  const a=Math.cos(phase)*(.46+.62*((i*17)%19)/19);
  const x=a*(4+(r-4)*v),py=y*v+z*r*v*.22;
  const intensity=power*4*v*(1-v);
  c.globalAlpha=intensity*(front?.92:.6);
  c.strokeStyle=i%5===0?accent:i%3?'#98ecff':'#ffffff';
  c.lineWidth=.48+(i%5)*.24;
  c.beginPath();c.moveTo(x,py);
  const length=(.012+.006*(i%6))*y;
  c.lineTo(x+a*length*.2,py+length);c.stroke();
  if(i%4===0)glow(c,x,py,2.4,4,'#57bbff',intensity*.65);
 }
}
export function drawTractor(c,state,p,w,h,s,shipSize,pose,view,now,reduced=false){
 const target=state.target;
 if(!target||p.goal)return false;
 const {t,travel,scale,alpha,power}=lift(state.elapsed);
 const box=target.kind===undefined;
 const accent=box?'#ffbf57':target.kind?'#59cdff':'#ff6234';
 const unit=shipSize/(16*s);
 // The K2's solid central spine is just aft of its pivot. Avoid the open bow.
 const spine=pose.spine??1.05;
 const x=-spine*pose.dx*unit,y=(.48-spine*pose.dy)*unit;
 const vx=target.x-p.x-x,vy=target.y-p.y-y;
 const distance=Math.hypot(vx,vy),angle=Math.atan2(-vx,vy);
 const reach=distance*(1-travel);
 const radius=(box?34:23)*scale;
 c.save();c.translate(w/2+x*s,h/2+y*s);c.scale(s,s);c.rotate(angle);
 c.save();c.globalCompositeOperation='lighter';
 const scan=ease(0,.16,t)*(1-ease(.16,.42,t));
 const lock=(box?36:24)*(1.33-.33*ease(0,.2,t));
 if(scan&&!reduced){
  glow(c,0,distance,lock*1.6,lock*.55,'#1ea8ff',scan*.44);
  for(let i=0;i<3;i++)arc(c,distance,lock,i*tau/3+t*2,1.8,.94,'#82eaff',scan*.93);
 }
 const extent=Math.max(1,reach)*ease(0,.13,t);
 if(extent>1){
  column(c,extent,radius,power,t);
  if(!reduced){
   stream(c,t,extent,radius,power,false,accent);
   for(let i=0;i<3;i++){
    const v=1-((2.1*t+i/3)%1);
    arc(c,extent*v,4+(radius-4)*v,0,tau,.74,'#6be1ff',power*.46*Math.sin(v*Math.PI));
   }
  }
 }
 glow(c,0,reach,radius*1.65,radius*1.45,accent,power*.26);
 arc(c,reach,radius,Math.PI,Math.PI,1,'#50aaff',power*.74);
 c.restore();
 // Counter-rotate the actual sprite so it never jumps at beam acquisition.
 if(alpha){
  c.save();c.translate(0,reach);c.rotate(-angle);c.scale(scale,scale);
  view.carried(c,target,s,alpha,now);
  c.restore();
 }
 c.globalCompositeOperation='lighter';
 if(!reduced)stream(c,t,extent,radius,power,true,accent);
 arc(c,reach,radius,0,Math.PI,1.18,'#92f3ff',power*.72);
 glow(c,0,reach+radius*.24,radius*1.38,3.8,'#49cfff',power*.39);
 const seal=ease(.59,.86,t)*(1-ease(.86,1,t));
 glow(c,0,3,33+seal*12,32,'#218aff',power*.83);
 glow(c,0,6,13,20,'#69eeff',power);
 glow(c,0,6,30,2.3,'#daffff',power*.55);
 glow(c,0,4,36,22,accent,seal*.72);
 c.restore();
 return true;
}
