const count=64, columns=8, cell=256;
const projection=9/Math.hypot(6,9);
const tau=2*Math.PI;

// Invert the foreshortening of the Blender camera so the prow points at the target.
export function pose(heading){
 const yaw=Math.atan2(Math.cos(heading),-Math.sin(heading)/projection);
 const frame=(Math.round(yaw*count/tau)+count)%count;
 const angle=frame*tau/count;
 return {frame,dx:Math.sin(angle),dy:-Math.cos(angle)*projection};
}

function exhaust(ctx,dx,dy,time){
 const length=Math.hypot(dx,dy);
 const thrust=1+.048*Math.sin(time*.039)+.032*Math.sin(time*.073);
 ctx.save();
 // Nozzle is at local y = -4.44 in an 11.6-unit square.
 ctx.translate(-dx*4.44,-dy*4.44);
 ctx.rotate(Math.atan2(-dy,-dx));
 ctx.globalCompositeOperation='lighter';
 const halo=ctx.createRadialGradient(.1,0,0,.1,0,1.08);
 halo.addColorStop(0,'#e1fcff');halo.addColorStop(.31,'#70ccffbb');
 halo.addColorStop(1,'#1170ff00');
 ctx.fillStyle=halo;ctx.fillRect(-1,-1.1,2.2,2.2);
 ctx.scale(length*thrust,1);
 for(const [w,l,c] of [[.42,2.57,'#319cff'],[.3,1.94,'#82eaff'],[.21,1.29,'#ffffff']]){
  const plume=ctx.createLinearGradient(0,0,l,0);
  plume.addColorStop(0,c);plume.addColorStop(.46,c+'bf');plume.addColorStop(1,c+'00');
  ctx.fillStyle=plume;ctx.beginPath();ctx.moveTo(0,-w);
  ctx.bezierCurveTo(l*.43,-w,l*.72,-w*.22,l,0);
  ctx.bezierCurveTo(l*.72,w*.22,l*.43,w,0,w);
  ctx.fill();
 }
 ctx.restore();
}

export function drawShip(ctx,atlas,pilot,x,y,scale){
 if(!atlas.naturalWidth)return;
 const {frame,dx,dy}=pose(pilot.heading);
 const size=182*scale;
 ctx.save();
 ctx.translate(x,y);
 ctx.imageSmoothingQuality='high';
 ctx.drawImage(atlas,frame%columns*cell,Math.floor(frame/columns)*cell,cell,cell,-size/2,-size/2,size,size);
 if(pilot.goal){
  ctx.scale(size/11.6,size/11.6);
  exhaust(ctx,dx,dy,performance.now());
 }
 ctx.restore();
}
