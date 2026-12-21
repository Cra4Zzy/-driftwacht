import {shipPixels,sourceRect} from './ship.js?v=5';
import {width,height} from './flight.js?v=1';

// Fixed course in world space. A pan moves both ships relative to each other.
export function patrol(seconds){
 const t=seconds*2*Math.PI/19+Math.PI*.73;
 return {x:width/2+228*Math.cos(t),y:height/2-154*Math.sin(t),
         heading:Math.atan2(-154*Math.cos(t),-228*Math.sin(t))};
}

// Orthographic elevation arcsin(0.4). Keep independent of the K2 camera.
export const projection=.4;
export function npcPose(heading){
 const yaw=Math.atan2(Math.cos(heading),-Math.sin(heading)/projection);
 const frame=(Math.round(yaw*32/Math.PI)+64)%64;
 const angle=frame*Math.PI/32;
 return {frame,dx:Math.sin(angle),dy:-Math.cos(angle)*projection};
}

export function createStreuner(){
 const preview=new Image(),pages=[];
 let started;
 function load(){
  if(preview.src)return;
  preview.src='assets/npc/streuner.webp?v=2';
  for(const group of [2,3,0,1]){
   const page=new Image();
   page.decoding='async';page.fetchPriority='low';
   page.src='assets/npc/streuner-hd-'+group+'.webp?v=2';
   page.decode().then(()=>{pages[group]=page},()=>{});
  }
 }
 return {
  // Draw on the sector canvas after the stars and before the player.
  draw(ctx,{pilot,w,h,dpr,zoom,scale}){
   const now=performance.now();
   if(started===undefined){started=now;load()}
   const size=Math.round(shipPixels(w,h,zoom,dpr)*.68);
   if(Math.abs(pilot.x-width/2)>228+(w+size/dpr)/(2*scale)||
      Math.abs(pilot.y-height/2)>154+(h+size/dpr)/(2*scale))return false;
   const npc=patrol((now-started)/1000);
   const x=Math.round((w/2+(npc.x-pilot.x)*scale)*dpr-size/2);
   const y=Math.round((h/2+(npc.y-pilot.y)*scale)*dpr-size/2);
   if(x+size<0||y+size<0||x>w*dpr||y>h*dpr)return true;
   const {frame}=npcPose(npc.heading);
   const page=pages[Math.floor(frame/16)],image=page||preview;
   if(image.naturalWidth){
    ctx.save();
    ctx.resetTransform();
    ctx.imageSmoothingEnabled=true;
    ctx.imageSmoothingQuality='high';
    ctx.drawImage(image,...sourceRect(frame,!!page),x,y,size,size);
    ctx.restore();
   }
   return true;
  },
  close(){started=undefined}
 };
}
