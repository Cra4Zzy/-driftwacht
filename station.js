import {width,height} from './flight.js?v=1';

// Fixed in sector coordinates. All three starting factions use the same A-01.
export const station=Object.freeze({x:width/2-465,y:height/2-24,size:850,rx:510,ry:360});
export function protectedAt(p){
 return ((p.x-station.x)/station.rx)**2+((p.y-station.y)/station.ry)**2<=1;
}
export function placement(p,w,h,s){
 const size=station.size*s;
 const x=w/2+(station.x-p.x)*s-size/2,y=h/2+(station.y-p.y)*s-size/2;
 return {x,y,size,visible:x+size>0&&x<w&&y+size>0&&y<h};
}

// Project the actual antenna tips and mast from the orthographic Blender camera.
const lights=[[.5,.18]];
for(const [angle,r] of [[-2.885,11.46],[-.61,11.37]]){
 for(const side of [-1,0,1]){
  const u=r-(side?.53:.07),v=side*3.03,z=1.57-(side?.09:0);
  const x=u*Math.cos(angle)-v*Math.sin(angle),y=u*Math.sin(angle)+v*Math.cos(angle);
  lights.push([.5+x/24,.5-(y*15+z*26)/Math.hypot(26,15)/24]);
 }
}
export function createStation(refresh){
 let texture,requested=false;
 function load(){
  requested=true;
  for(const size of [768,2304]){
   const img=new Image();
   img.decoding='async';
   if(size>768)img.fetchPriority='low';
   img.onload=()=>{
    if(!texture||texture.naturalWidth<size){texture=img;refresh()}
   };
   img.src='assets/orion/station-'+size+'.webp?v=1';
  }
 }
 return {
  paint(ctx,p,w,h,s){
   const {x,y,size,visible}=placement(p,w,h,s);
   if(!visible)return;
   if(!requested)load();
   if(!texture)return;
   ctx.save();ctx.imageSmoothingQuality='high';
   ctx.drawImage(texture,x,y,size,size);
   ctx.restore();
  },
  beacons(ctx,p,w,h,s,time){
   if(!texture)return false;
   const {x,y,size,visible}=placement(p,w,h,s);
   if(!visible)return false;
   ctx.save();
   ctx.globalCompositeOperation='lighter';
   for(const [i,[a,b]] of lights.entries()){
    const cx=x+a*size,cy=y+b*size,r=8*s;
    const pulse=(.5+.5*Math.cos(time*.0034+i*.52))**6;
    ctx.globalAlpha=.16+.84*pulse;
    const g=ctx.createRadialGradient(cx,cy,0,cx,cy,r);
    g.addColorStop(0,'#fff5ce');g.addColorStop(.21,'#ff4323');g.addColorStop(1,'#ff170000');
    ctx.fillStyle=g;ctx.fillRect(cx-r,cy-r,r*2,r*2);
   }
   ctx.restore();return true;
  }
 };
}
