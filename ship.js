const count=64;
const projection=.7, elevation=Math.sqrt(1-projection**2);
const tau=2*Math.PI;

// Invert the foreshortening of the Blender camera so the prow points at the target.
export function pose(heading){
 const yaw=Math.atan2(Math.cos(heading),-Math.sin(heading)/projection);
 const frame=(Math.round(yaw*count/tau)+count)%count;
 const angle=frame*tau/count;
 return {frame,dx:Math.sin(angle),dy:-Math.cos(angle)*projection};
}

// Classic nozzle centres (-6.59, ±0.34, 0.93), corrected for the model pivot.
export function nozzle(dx,dy,side){
 const offset=side*.34;
 return [-6.0586*dx-offset*dy/projection,-6.0586*dy+offset*dx*projection-.53*elevation];
}

function exhaust(ctx,dx,dy,time,side){
 const length=Math.hypot(dx,dy);
 const thrust=1+.048*Math.sin(time*.039)+.032*Math.sin(time*.073);
 ctx.save();
 const [x,y]=nozzle(dx,dy,side);
 ctx.translate(x,y);
 ctx.rotate(Math.atan2(-dy,-dx));
 ctx.globalCompositeOperation='lighter';
 const halo=ctx.createRadialGradient(.1,0,0,.1,0,.82);
 halo.addColorStop(0,'#e1fcff');halo.addColorStop(.31,'#afc6db99');
 halo.addColorStop(1,'#8795b500');
 ctx.fillStyle=halo;ctx.fillRect(-1,-1.1,2.2,2.2);
 ctx.scale(length*thrust*1.04,.8);
 for(const [w,l,c] of [[.42,2.57,'#7686a2'],[.3,1.94,'#c0d5e6'],[.21,1.29,'#ffffff']]){
  const plume=ctx.createLinearGradient(0,0,l,0);
  plume.addColorStop(0,c);plume.addColorStop(.46,c+'bf');plume.addColorStop(1,c+'00');
  ctx.fillStyle=plume;ctx.beginPath();ctx.moveTo(0,-w);
  ctx.bezierCurveTo(l*.43,-w,l*.72,-w*.22,l,0);
  ctx.bezierCurveTo(l*.72,w*.22,l*.43,w,0,w);
  ctx.fill();
 }
 ctx.restore();
}

// A 222 px cell gives the broadside a visible length of ~188 px at 650 px height.
// Limit its footprint on large screens independently of sector navigation.
export function shipPixels(w,h,zoom,dpr){
 const base=Math.min(h*222/650,w*222/320,256);
 return Math.max(1,Math.min(768,Math.round(base*zoom*dpr)));
}

export function sourceRect(frame,hd){
 const columns=hd?4:8,cell=hd?768:256;
 const index=frame%(columns*columns);
 return [index%columns*cell,Math.floor(index/columns)*cell,cell,cell];
}

export function loadShip(refresh){
 const preview=new Image(),pages=[];
 preview.onload=refresh;
 preview.src='assets/ships/goliath.webp?k2=2009a';
 // Request the starting view first. Keep the compact atlas for slow connections.
 for(const group of [2,1,3,0]){
  const page=new Image();
  page.decoding='async';
  page.fetchPriority=group===2?'auto':'low';
  page.src='assets/ships/goliath-hd-'+group+'.webp?k2=2009a';
  page.decode().then(()=>{pages[group]=page;refresh()},()=>{});
 }
 return {preview,pages};
}

export function drawShip(ctx,atlas,pilot,pixels){
 const {frame,dx,dy}=pose(pilot.heading);
 const page=atlas.pages[Math.floor(frame/16)];
 const image=page||atlas.preview;
 if(!image.naturalWidth)return;
 const left=Math.round((ctx.canvas.width-pixels)/2);
 const top=Math.round((ctx.canvas.height-pixels)/2);
 ctx.save();
 // Sample once, directly onto whole backing-store pixels, even at fractional DPR.
 ctx.resetTransform();
 ctx.imageSmoothingEnabled=true;
 ctx.imageSmoothingQuality='high';
 // Draw both jets behind the raised tail so its geometry occludes the plumes.
 if(pilot.goal){
  ctx.save();
  ctx.translate(left+pixels/2,top+pixels/2);
  ctx.scale(pixels/16,pixels/16);
  const now=performance.now();
  for(const side of [-1,1])exhaust(ctx,dx,dy,now,side);
  ctx.restore();
 }
 ctx.drawImage(image,...sourceRect(frame,!!page),left,top,pixels,pixels);
 ctx.restore();
}
