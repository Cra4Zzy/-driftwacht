// Fixed world coordinates in A-01. The image includes transparent padding.
export const station=Object.freeze({x:9545,y:6476,size:2280.2,radius:1690});
export function protectedAt(p){
 return Math.hypot(p.x-station.x,p.y-station.y)<=station.radius;
}
export function placement(p,w,h,s){
 const size=station.size*s;
 const x=w/2+(station.x-p.x)*s-size/2,y=h/2+(station.y-p.y)*s-size/2;
 return {x,y,size,visible:x+size>0&&x<w&&y+size>0&&y<h};
}

// Coordinates match the 24-unit orthographic camera in art/station.py.
function projectLight(t,u,v,z){
 // The camera sits just to starboard of the centreline.
 t+=Math.atan2(-1.33,25.966);
 const x=u*Math.cos(t)-v*Math.sin(t),y=u*Math.sin(t)+v*Math.cos(t);
 const depth=Math.hypot(-1.33,25.966);
 return [.5+x/24,.5-(y*12.62+z*depth)/Math.hypot(depth,12.62)/24];
}
const lights=[projectLight(0,.59,2.07,7.49)];
const strips=[],doorLamps=[];
for(const side of [-1,1]){
 for(const i of [1,5,9,14]){
  lights.push(projectLight(Math.PI/2+side*(i+.5)*.13,9.19,0,i===1?2.83:2.35));
 }
 for(const i of [3,7,10,13,16]){
  lights.push(projectLight(Math.PI/2+side*(i+.5)*.13,10.035,0,2.63));
 }
 for(const k of [-1,1]){
  const arc=k<0 ? .635 : .487;
  lights.push(projectLight(Math.PI/2+side*(2.21+arc*1.012),10.103,0,k*1.059));
 }
 for(const edge of [-1,1]){
  doorLamps.push(projectLight(-side*.487,side*6.09+edge*1.512*1.25,2.74-.749*1.29,.543));
 }
 strips.push(Array.from({length:8},(_,j)=>[-1,1].map(edge=>
  projectLight(-side*.487,side*6.09+edge*1.568*1.25,2.74+(-2.433+j*.32)*1.29,-.883))));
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
  img.src='assets/orion/station-'+size+'.webp?v=8';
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
   for(const [i,[a,b]] of doorLamps.entries()){
    const cx=x+a*size,cy=y+b*size,r=26*s;
    if(cx<-r||cy<-r||cx>w+r||cy>h+r)continue;
    ctx.globalAlpha=.24+.055*Math.sin(time*.0017+Math.floor(i/2)*Math.PI);
    const g=ctx.createRadialGradient(cx,cy,0,cx,cy,r);
    g.addColorStop(0,'#a2edff');g.addColorStop(.31,'#4fc4f587');g.addColorStop(1,'#166cbc00');
    ctx.fillStyle=g;ctx.fillRect(cx-r,cy-r,r*2,r*2);
   }
   for(const [bay,strip] of strips.entries()){
    const phase=(time/190+bay*5)%12;
    for(const [j,pair] of strip.entries()){
     const brightness=Math.max(0,1-Math.abs(phase-(j+1))*.76);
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
