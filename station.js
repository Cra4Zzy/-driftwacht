// Fixed world coordinates in A-01. The image includes transparent padding.
export const station=Object.freeze({x:9545,y:6476,size:1754,radius:1300});
export function protectedAt(p){
 return Math.hypot(p.x-station.x,p.y-station.y)<=station.radius;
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
// Match Blender's orthographic projection for the approach strips and tower tips.
function projectLight(t,u,v,z){
 const x=u*Math.cos(t)-v*Math.sin(t),y=u*Math.sin(t)+v*Math.cos(t);
 return [.5+x/24,.5-(y*15+z*26)/Math.hypot(26,15)/24];
}
const strips=[-1.34,-2.36].map(t=>Array.from({length:6},(_,j)=>
 [-1,1].map(side=>projectLight(t,5.03+j*.21,side*.59,4.537))));
for(const [t,u,z,h,w] of [[2.8,3.98,5.95,2.88,.63],[2.54,4,5.94,1.59,.48],[.34,4.14,5.95,1.84,.57],[1.54,3.47,6,2.36,.42],[-2.885,5.67,1.85,.94,.46],[-.61,8.48,1.82,.85,.39]]){
 lights.push(projectLight(t,u+w*.26,0,z+h*1.315));
}
export function createStation(refresh){
 let texture,preview=false,hd=false;
 function load(size){
  const img=new Image();
  img.decoding='async';
  img.fetchPriority=size===1536?'high':'auto';
  img.onload=()=>{
   if(!texture||texture.naturalWidth<size){texture=img;refresh()}
  };
  img.src='assets/orion/station-'+size+'.webp?v=3';
 }
 return {
  paint(ctx,p,w,h,s,dpr=1){
   const {x,y,size,visible}=placement(p,w,h,s);
   if(!visible)return;
   if(!preview){preview=true;load(1536)}
   if(!hd&&size*dpr>1536){hd=true;load(4096)}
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
   for(const [bay,strip] of strips.entries()){
    const phase=(time/240+bay*4)%10;
    for(const [j,pair] of strip.entries()){
     const brightness=Math.max(0,1-Math.abs(phase-(6-j))*.76);
     if(!brightness)continue;
     ctx.globalAlpha=brightness*.74;
     for(const [a,b] of pair){
      const cx=x+a*size,cy=y+b*size,r=6*s;
      const g=ctx.createRadialGradient(cx,cy,0,cx,cy,r);
      g.addColorStop(0,'#e1fcff');g.addColorStop(.35,'#41c3ff95');g.addColorStop(1,'#0b82ff00');
      ctx.fillStyle=g;ctx.fillRect(cx-r,cy-r,2*r,2*r);
     }
    }
   }
   ctx.restore();return true;
  }
 };
}
