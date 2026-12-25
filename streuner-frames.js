import {shipPixels} from './ship.js?v=111';

export const projection=.78, count=128;
const tau=2*Math.PI;

// Compare visible silhouettes rather than the transparent margins in the atlases.
export function npcPixels(w,h,zoom,dpr){
 return Math.max(1,Math.round(.36*shipPixels(w,h,zoom,dpr)));
}
export function npcPose(heading){
 const yaw=Math.atan2(Math.cos(heading),-Math.sin(heading)/projection);
 const index=(yaw*count/tau+count)%count;
 const first=Math.floor(index);
 return {frame:first,next:(first+1)%count,weight:index-first,
         dx:Math.sin(yaw),dy:-Math.cos(yaw)*projection};
}
export function npcRect(frame,hd){
 const columns=hd?8:16,cell=hd?512:160;
 const index=hd?frame%32:frame;
 return [index%columns*cell,Math.floor(index/columns)*cell,cell,cell];
}

// Interpolate premultiplied RGBA in an isolated transparent buffer.
// Scaling once per source frame avoids repeatedly downsampling the HD texture.
export function createMixer(){
 const cache=new Map();
 function surface(size){
  const c=document.createElement('canvas');
  c.width=c.height=size;
  return c.getContext('2d');
 }
 let mix,previous;
 function tile(frame,size,source,hd){
  const entry=cache.get(frame);
  if(entry?.source===source&&entry.size===size)return entry.canvas;
  const c=surface(size);
  c.imageSmoothingQuality='high';
  c.drawImage(source,...npcRect(frame,hd),0,0,size,size);
  if(cache.size>=4)cache.delete(cache.keys().next().value);
  cache.set(frame,{source,size,canvas:c.canvas});
  return c.canvas;
 }
 return function blend(pose,pixels,pages,preview){
  const {frame,next,weight}=pose;
  const a=pages[frame>>5],b=pages[next>>5];
  const hd=!!(a&&b);
  // naturalWidth is available before all WebP pixels are decoded.
  const ready=preview.complete&&preview.naturalWidth>0;
  if(!hd&&!ready&&!a)return null;
  const size=Math.min(512,pixels*2);
  if(!mix||mix.canvas.width!==size){mix=surface(size);previous=null}
  const useA=hd||!ready?a:preview;
  const useB=hd?b:ready?preview:useA;
  if(previous?.index===frame+weight&&previous.source===useA&&previous.second===useB)return mix.canvas;
  previous={index:frame+weight,source:useA,second:useB};
  mix.clearRect(0,0,size,size);
  mix.globalCompositeOperation='lighter';
  mix.globalAlpha=1-weight;
  mix.drawImage(tile(frame,size,useA,useA!==preview),0,0);
  mix.globalAlpha=weight;
  mix.drawImage(tile(!hd&&useB!==preview?frame:next,size,useB,useB!==preview),0,0);
  return mix.canvas;
 };
}
