import {sectors,home,gateRadius} from './daten.js?v=113';
// Fixed world coordinates in A-01. The image includes transparent padding.
export const station=Object.freeze({x:9545,y:6476,size:2280.2,radius:1690});
export const sectorOf=p=>sectors[p.sector||home];
export const atStation=p=>sectorOf(p).station&&Math.hypot(p.x-station.x,p.y-station.y)<=station.radius;
export const gateAt=(p,range=gateRadius)=>sectorOf(p).gates.find(g=>Math.hypot(p.x-g.x,p.y-g.y)<=range);
export const protectedAt=p=>atStation(p)||!!gateAt(p);
export function placement(p,w,h,s){
 const size=station.size*s;
 const x=w/2+(station.x-p.x)*s-size/2,y=h/2+(station.y-p.y)*s-size/2;
 return {x,y,size,visible:x+size>0&&x<w&&y+size>0&&y<h};
}

// Coordinates in the 1536 x 1024 reference. Keep the same world anchor at all resolutions.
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
 const images=new Map();
 function request(id){
  if(images.has(id))return images.get(id);
  const img=new Image();
  images.set(id,null);
  img.decoding='async';
  img.fetchPriority=id===1536?'high':'auto';
  img.onload=()=>{images.set(id,img);refresh()};
  img.onerror=()=>{if(id===1536)request(4096)};
  img.src='assets/orion/v8/'+id+'.webp'+(typeof id==='number'||id==='tile-11'?'?v=2':'');
  return images.get(id);
 }
 return {
  paint(ctx,p,w,h,s,dpr=1){
   const {x,y,size,visible}=placement(p,w,h,s);
   if(!visible)return;
   const u=size/1650,pixels=1536*u*dpr,left=x+57*u,top=y+286*u;
   if(left>=w||top>=h||left+1536*u<=0||top+1024*u<=0)return;
   const small=request(1536);
   const texture=(pixels>1536&&request(4096))||small;
   ctx.save();
   ctx.imageSmoothingEnabled=true;
   ctx.imageSmoothingQuality='high';
   if(pixels<=4096){
    if(texture)ctx.drawImage(texture,left,top,1536*u,1024*u);
   }else{
    // Round shared boundaries once in device pixels. Each region is
    // drawn exactly once, including while its high-detail tile is loading.
    const edge=(start,i)=>Math.round((start+i*512*u)*dpr)/dpr;
    for(let j=0;j<2;j++)for(let i=0;i<3;i++){
     const l=edge(left,i),t=edge(top,j),r=edge(left,i+1),b=edge(top,j+1);
     if(l>=w||t>=h||r<=0||b<=0)continue;
     const tile=request('tile-'+i+j);
     if(tile)ctx.drawImage(tile,l,t,r-l,b-t);
     else if(texture){
      const sw=texture.naturalWidth/3,sh=texture.naturalHeight/2;
      ctx.drawImage(texture,i*sw,j*sh,sw,sh,l,t,r-l,b-t);
     }
    }
   }
   ctx.restore();
  },
  beacons(ctx,p,w,h,s,time){
   if(!images.get(1536)&&!images.get(4096))return false;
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
