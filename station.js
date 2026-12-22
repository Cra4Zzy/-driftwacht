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

// Coordinates in the 1536 x 1024 reference. Keep the same world anchor at both resolutions.
function uv([x,y]){return [(57+x+.5)/1650,(286+y+.5)/1650]}
const lights=[
 [838,9],[740,75],[501,121],[261,185],[1110,137],[1434,231],
 [176,356],[1456,343],[331,597],[419,669],[376,774],[379,822],
 [1094,690],[1037,822],[1012,885]
].map(uv);
const doorLamps=[[211,449],[426,408],[1124,432],[1354,486]].map(uv);
const strips=[
 [[312,579],[321,571],[344,560],[369,549],[391,539],[410,531],[426,524],[449,515]],
 [[1178,620],[1174,599],[1158,590],[1139,580],[1119,570],[1099,560],[1082,552],[1063,540]]
].map(row=>row.map(uv));
export function createStation(refresh){
 let texture,preview=false,hd=false;
 function load(size){
  const img=new Image();
  img.decoding='async';
  img.fetchPriority=size===1536?'high':'auto';
  img.onload=()=>{
   if(!texture||texture.naturalWidth<size){texture=img;refresh()}
  };
  img.src='assets/orion/meridian-'+size+'.webp?v=1';
 }
 return {
  paint(ctx,p,w,h,s,dpr=1){
   const {x,y,size,visible}=placement(p,w,h,s);
   if(!visible)return;
   if(!preview){preview=true;load(1536)}
   if(!hd&&size*dpr>1536){hd=true;load(3072)}
   if(!texture)return;
   ctx.save();ctx.imageSmoothingQuality='high';
   const u=size/1650;
   ctx.drawImage(texture,x+57*u,y+286*u,1536*u,1024*u);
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
    for(const [j,[a,b]] of strip.entries()){
     const brightness=Math.max(0,1-Math.abs(phase-(j+1))*.76);
     if(!brightness)continue;
     ctx.globalAlpha=brightness*.74;
     {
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
