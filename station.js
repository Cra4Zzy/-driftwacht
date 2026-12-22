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
// Fine features live in reference coordinates. Draw after texture sampling so
// the crane hardware, guide rails and mullions stay thin even at full zoom.
function trim(c,u){
 const fade=Math.min(1,(u-1.45)/1.45);
 if(fade<=0)return;
 c.globalAlpha=.48*fade;
 function line(color,width,...points){
  c.strokeStyle=color;c.lineWidth=width;c.beginPath();c.moveTo(points[0],points[1]);
  for(let i=2;i<points.length;i+=2)c.lineTo(points[i],points[i+1]);
  c.stroke();
 }
 const shadow='#0b1016',steel='#92aab2',gold='#ffd691',light='#ddffff';
 function bay(x,y,left){
  c.save();c.translate(x,y);c.scale(.5,.5);
  const a=left?172:163,b=left?136:66,end=left?384:536,dy=left?-48:92;
  const rail=t=>b+(t-a)*dy/(end-a);
  for(const off of [1,13]){
   line(shadow,1.8,a,b+off,end,b+dy+off);
   line(gold,.64,a,b+off-1,end,b+dy+off-1);
  }
  for(let t=a;t<end-10;t+=12){
   line('#491f08',1.25,t,rail(t)+2,t,rail(t)+12,t+11,rail(t+11)+2);
   line('#ffb655',.65,t+1,rail(t)+2,t+1,rail(t)+10);
  }
  for(const [t,h] of left?[[228,235],[366,151]]:[[184,139],[360,203],[399,212]]){
   const start=rail(t)+19;
   line(shadow,2.4,t,start,t,h);
   line(gold,.86,t-1,start,t-1,h);
   line('#d38933',1.3,t-4,start-5,t+4,start-5,t+4,start,t-4,start,t-4,start-5);
  }
  for(const [tx,ty,ex,ey] of left?[[472,106,472,209],[44,187,44,208],[45,260,45,286]]:[[86,91,85,154],[84,168,84,205],[549,192,548,216]]){
   line('#318ea7',2.2,tx,ty,ex,ey);
   for(let j=0;j<1;j+=.25)line(light,1.3,tx+j*(ex-tx),ty+j*(ey-ty),tx+(j+.18)*(ex-tx),ty+(j+.18)*(ey-ty));
  }
  for(const pts of left?[[254,269,385,325,157,411],[292,248,454,314],[165,270,275,318]]:[[48,314,204,243],[126,329,275,255],[234,338,376,269]]){
   line(steel,.68,...pts);
  }
  c.restore();
 }
 bay(190,350,true);bay(1080,380,false);
 c.translate(598,350);c.scale(.5,.5);
 for(const [x,y,w,h,n] of [[214,172,184,13,24],[232,88,125,10,19]]){
  line(shadow,2,x,y,x+w,y);
  line('#caa178',.8,x,y+h+1,x+w,y+h+1);
  for(let i=1;i<n;i++){
   const px=x+i*w/n;
   line(shadow,i%3?1.2:3,px,y,px,y+h);
  }
 }
 for(const [x,y,ex,ey] of [[97,133,174,157],[175,156,412,157],[310,263,310,385],[417,260,417,384],[313,355,414,355],[346,396,346,595],[390,393,390,595]]){
  line(shadow,2,x,y,ex,ey);
  line('#b29a82',.72,x+1,y-1,ex+1,ey-1);
 }
 for(let x=317;x<409;x+=14)for(const y of [269,349,381]){
  c.fillStyle=shadow;c.fillRect(x,y,2,2);
  c.fillStyle='#ddc3a2';c.fillRect(x,y,1,.75);
 }
}
export function createStation(refresh){
 let texture;
 const requested=new Set();
 function load(size){
  if(requested.has(size)||texture?.naturalWidth>=size)return;
  requested.add(size);
  const img=new Image();
  img.onerror=()=>{if(size===6144)load(4096)};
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
   const u=size/1650,pixels=1536*u*dpr;
   load(1536);
   if(pixels>1536)load(pixels>3000?6144:4096);
   if(!texture)return;
   ctx.save();
   ctx.imageSmoothingEnabled=true;
   ctx.imageSmoothingQuality='high';
   ctx.drawImage(texture,x+57*u,y+286*u,1536*u,1024*u);
   if(u*dpr>1.45){
    ctx.translate(x+57*u,y+286*u);
    ctx.scale(u,u);
    trim(ctx,u*dpr);
   }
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
