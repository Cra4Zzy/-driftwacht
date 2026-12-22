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

// Texture coordinates exported by art/check-station.py from the saved Blender camera.
const lights=[
 [0.55107886,0.17679733],
 [0.5934391,0.25246823],
 [0.76575482,0.31450504],
 [0.86942679,0.38573229],
 [0.86209375,0.48440731],
 [0.70251578,0.26562184],
 [0.85885602,0.33058554],
 [0.91589665,0.3938899],
 [0.91103756,0.45927471],
 [0.84500843,0.51692033],
 [0.64335608,0.70390663],
 [0.70550692,0.61817855],
 [0.44527107,0.2450068],
 [0.26442197,0.28925884],
 [0.14746237,0.34937555],
 [0.13485713,0.44778502],
 [0.3355723,0.24714327],
 [0.16773926,0.29578221],
 [0.09853324,0.35272902],
 [0.09018064,0.41793787],
 [0.14393592,0.4816156],
 [0.32169122,0.68770817],
 [0.26814434,0.5961538]
];
const doorLamps=[
 [0.15447347,0.506046],
 [0.29325765,0.48067415],
 [0.70603889,0.50146103],
 [0.83830863,0.54048264]
];
const strips=[
 [[[0.19237196,0.59455654],[0.33629626,0.56824496]],[[0.18426467,0.58814424],[0.32818899,0.5618327]],[[0.1761574,0.58173198],[0.32008168,0.5554204]],[[0.1680501,0.57531971],[0.31197441,0.54900813]],[[0.15994282,0.56890741],[0.3038671,0.54259586]],[[0.15183552,0.56249514],[0.29575983,0.53618357]],[[0.14372821,0.55608284],[0.28765255,0.5297713]],[[0.13562095,0.54967058],[0.27954522,0.523359]]],
 [[[0.65236825,0.58416176],[0.78953683,0.62462863]],[[0.66168416,0.57862687],[0.7988528,0.61909375]],[[0.67100012,0.57309201],[0.80816871,0.61355889]],[[0.68031609,0.56755713],[0.81748468,0.608024]],[[0.689632,0.56202224],[0.82680058,0.60248911]],[[0.69894797,0.55648738],[0.83611649,0.59695423]],[[0.70826387,0.55095249],[0.84543252,0.59141937]],[[0.71757984,0.54541761],[0.85474843,0.58588448]]]
];
export function createStation(refresh){
 let texture,preview=false,hd=false;
 function load(size){
  const img=new Image();
  img.decoding='async';
  img.fetchPriority=size===1536?'high':'auto';
  img.onload=()=>{
   if(!texture||texture.naturalWidth<size){texture=img;refresh()}
  };
  img.src='assets/orion/station-'+size+'.webp?v=9';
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
