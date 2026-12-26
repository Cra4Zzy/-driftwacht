import {ships} from './daten.js?v=117';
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

// Model point [forward, side, up] to screen units, one sixteenth of the K2 cell each.
export const place=({dx,dy},[x,y,z])=>[x*dx-y*dy/projection,x*dy+y*dx*projection-z*elevation];
// Centre of thrust, used as the origin of the wake.
export function tail(id,p){
 if(id==='k2')return nozzle(p.dx,p.dy,0);
 const {nozzles}=ships[id].sprite;
 return place(p,[Math.min(...nozzles.map(n=>n[0])),0,nozzles[0][2]]);
}

// Overlapping cones and compression cells soften the exhaust at low thrust.
function exhaust(ctx,[x,y],dx,dy,time,side,throttle,size=1){
 ctx.save();ctx.translate(x,y);ctx.rotate(Math.atan2(-dy,-dx));
 ctx.globalCompositeOperation='lighter';
 const pulse=1+.034*Math.sin(time*.031+side)+.025*Math.cos(time*.047);
 ctx.scale(size*Math.hypot(dx,dy)*pulse*(.38+.62*throttle),size*(.78+.22*throttle));
 function plume(at,width,height,color,alpha){
  ctx.save();ctx.translate(at,0);ctx.scale(width,height);
  const g=ctx.createRadialGradient(0,0,0,0,0,1);
  g.addColorStop(0,color);g.addColorStop(.38,color+'85');g.addColorStop(1,color+'00');
  ctx.globalAlpha=alpha;ctx.fillStyle=g;ctx.fillRect(-1,-1,2,2);
  ctx.restore();
 }
 plume(1.3,2.8,.74,'#218dce',.41);
 plume(.36,1.1,.42,'#9cebff',.85);
 plume(.18,.58,.23,'#ffffff',1);
 for(let i=0;i<4;i++)plume(.72+i*.58,.64,.19-i*.024,'#befaff',.78-i*.18);
 ctx.restore();
}

// A 222 px cell gives the broadside a visible length of ~188 px at 650 px height.
// Limit its footprint on large screens independently of sector navigation.
export function shipPixels(w,h,zoom,dpr){
 const base=Math.min(h*222/650,w*222/320,256);
 return Math.max(1,Math.min(768,Math.round(base*zoom*dpr)));
}

export function sourceRect(frame,hd,cell=hd?768:256){
 const columns=hd?4:8;
 const index=frame%(columns*columns);
 return [index%columns*cell,Math.floor(index/columns)*cell,cell,cell];
}

// All ships except the K2 use one sheet with 8 × 8 views. Weapons lie in a sheet of their own.
export function loadShip(refresh,id='k2'){
 const guns=new Image();
 guns.onload=refresh;
 guns.src='assets/ships/'+id+'-waffen.webp?v='+(ships[id].sprite.printed?3:1);
 if(id!=='k2'){
  const preview=new Image();
  preview.onload=refresh;
  preview.src='assets/ships/'+id+'.webp?v='+(ships[id].sprite.printed?7:5);
  return {id,preview,guns,pages:[]};
 }
 const preview=new Image(),barrels=new Image(),pages=[];
 barrels.onload=refresh;
 barrels.src='assets/ships/k2-barrels.webp';
 preview.onload=refresh;
 preview.src='assets/ships/k2-bare.webp';
 // Request the starting view first. Keep the compact atlas for slow connections.
 for(const group of [2,1,3,0]){
  const page=new Image();
  page.decoding='async';
  page.fetchPriority=group===2?'auto':'low';
  page.src='assets/ships/k2-bare-'+group+'.webp?v=2';
  page.decode().then(()=>{pages[group]=page;refresh()},()=>{});
 }
 return {id,preview,guns,pages,barrels};
}

export function drawShip(ctx,atlas,pilot,pixels,throttle=1){
 const {frame,dx,dy}=pose(pilot.heading);
 const page=atlas.pages[Math.floor(frame/16)];
 const image=page||atlas.preview;
 if(!image.naturalWidth)return;
 const id=atlas.id||'k2',{span,cell,nozzles}=ships[id].sprite;
 const size=Math.round(pixels*span/16);
 const left=Math.round((ctx.canvas.width-size)/2);
 const top=Math.round((ctx.canvas.height-size)/2);
 ctx.save();
 // Sample once, directly onto whole backing-store pixels, even at fractional DPR.
 ctx.resetTransform();
 ctx.imageSmoothingEnabled=true;
 ctx.imageSmoothingQuality='high';
 // Draw both jets behind the raised tail so its geometry occludes the plumes.
 if(pilot.goal&&throttle>0){
  ctx.save();
  ctx.translate(left+size/2,top+size/2);
  ctx.scale(pixels/16,pixels/16);
  const now=performance.now();
  const jets=nozzles?nozzles.map(n=>[place({dx,dy},n),n[1],n[3]]):[-1,1].map(side=>[nozzle(dx,dy,side),side,1]);
  for(const [point,side,width] of jets)exhaust(ctx,point,dx,dy,now,side,throttle,width);
  ctx.restore();
 }
 ctx.drawImage(image,...sourceRect(frame,!!page,id==='k2'?undefined:cell),left,top,size,size);
 ctx.restore();
}
