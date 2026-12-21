import {pose,shipPixels,sourceRect} from './ship.js?v=5';
import {width,height} from './flight.js?v=1';

// Fixed course in world space. A pan moves both ships relative to each other.
export function patrol(seconds){
 const t=seconds*2*Math.PI/19+Math.PI*.73;
 return {x:width/2+228*Math.cos(t),y:height/2-154*Math.sin(t),
         heading:Math.atan2(-154*Math.cos(t),-228*Math.sin(t))};
}

export function plumeOrigin(dx,dy,side,rear){
 const y=side*(rear?2.77:2.67),z=rear?1.04:-.62;
 const x=(rear?-3.07:2.24)-1.65-.32;
 return [dx*x+dy*y/.7,dy*x-dx*y*.7-z*Math.sqrt(.51)];
}
function plumes(c,dx,dy,seconds){
 for(const rear of [true,false])for(const side of [-1,1]){
  const [x,y]=plumeOrigin(dx,dy,side,rear);
  c.save();
  c.translate(x,y);
  c.rotate(Math.atan2(-dy,-dx));
  c.scale(Math.hypot(dx,dy)*(1+.045*Math.sin(seconds*28+side)),1);
  const glow=c.createLinearGradient(0,0,2.4,0);
  glow.addColorStop(0,'#fff5cd');glow.addColorStop(.24,'#ffb465db');
  glow.addColorStop(1,'#e2371800');
  c.fillStyle=glow;
  c.beginPath();c.moveTo(-.06,.23);c.quadraticCurveTo(.8,.32,2.4,0);
  c.quadraticCurveTo(.8,-.32,-.06,-.23);c.fill();
  c.restore();
 }
}

// Small transparent layer below the existing HUD. No hit targets or second flight loop.
export function createStreuner(sector){
 const layer=document.createElement('canvas'), c=layer.getContext('2d');
 layer.setAttribute('aria-hidden','true');
 layer.style.cssText='position:absolute;top:0;left:0;pointer-events:none';
 sector.append(layer);
 const preview=new Image(),pages=[];
 let camera,started,raf=0,previous=-Infinity,previousFrame=-1,previousImage;
 function refresh(){
  previousImage=null;
  if(camera)wake();
 }
 function load(){
  if(preview.src)return;
  preview.onload=refresh;
  preview.src='assets/npc/streuner.webp';
  for(const group of [2,3,0,1]){
   const page=new Image();
   page.decoding='async';page.fetchPriority='low';
   page.src='assets/npc/streuner-hd-'+group+'.webp';
   page.decode().then(()=>{pages[group]=page;refresh()},()=>{});
  }
 }
 function wake(){
  if(!raf)raf=requestAnimationFrame(render);
 }
 function render(now){
  raf=0;
  if(!camera||sector.hidden)return;
  const {pilot,w,h,dpr,zoom,scale}=camera;
  const seconds=(now-started)/1000;
  const npc=patrol(seconds);
  const size=Math.round(shipPixels(w,h,zoom,dpr)*.61);
  const pad=Math.ceil(size*.2), area=size+pad*2;
  const x=Math.round((w/2+(npc.x-pilot.x)*scale)*dpr-area/2);
  const y=Math.round((h/2+(npc.y-pilot.y)*scale)*dpr-area/2);
  layer.hidden=x+area<0||y+area<0||x>w*dpr||y>h*dpr;
  if(layer.hidden){
   // A stationary camera outside the entire course needs no frame callbacks.
   if(Math.abs(pilot.x-width/2)<228+(w+area/dpr)/(2*scale)&&
      Math.abs(pilot.y-height/2)<154+(h+area/dpr)/(2*scale))wake();
   return;
  }
  layer.style.transform='translate3d('+x/dpr+'px,'+y/dpr+'px,0)';
  layer.style.width=layer.style.height=area/dpr+'px';
  const {frame,dx,dy}=pose(npc.heading);
  const page=pages[Math.floor(frame/16)],image=page||preview;
  if(image.naturalWidth&&(image!==previousImage||frame!==previousFrame||
     area!==layer.width||now-previous>33)){
   if(layer.width!==area)layer.width=layer.height=area;
   c.clearRect(0,0,area,area);
   c.save();c.translate(area/2,area/2);c.scale(size/14,size/14);
   plumes(c,dx,dy,seconds);c.restore();
   c.imageSmoothingQuality='high';
   c.drawImage(image,...sourceRect(frame,!!page),pad,pad,size,size);
   previous=now;previousFrame=frame;previousImage=image;
  }
  wake();
 }
 return {
  update(view){
   if(!camera){started=performance.now();load()}
   camera=view;wake();
  },
  close(){
   cancelAnimationFrame(raf);raf=0;camera=null;layer.hidden=true;
  }
 };
}
