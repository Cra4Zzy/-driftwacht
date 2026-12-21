// node art/tractor.cjs with @napi-rs/canvas. The ship is at x=0, cargo at x=80.
const {createCanvas}=require('@napi-rs/canvas');
const sheet=createCanvas(384*4,192*8),c=sheet.getContext('2d');
const clamp=x=>Math.min(1,Math.max(0,x));
let seed=241;
const random=()=>((seed=seed*16807%2147483647)/2147483647);
const dust=Array.from({length:155},()=>({
 start:random()*.51,life:.32+random()*.16,
 angle:random()*Math.PI*2,radius:Math.sqrt(random())*17,size:.45+random()*1.35
}));
function glow(x,y,r,center,edge){
 const g=c.createRadialGradient(x,y,0,x,y,r);
 g.addColorStop(0,center);g.addColorStop(1,edge);
 c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);
}
for(let i=0;i<32;i++){
 const t=i/31;
 c.save();c.translate(i%4*384+84,Math.floor(i/4)*192+96);c.scale(2,2);
 c.globalCompositeOperation='lighter';
 c.globalAlpha=clamp(t*10)*clamp((.69-t)*2.5);
 glow(80,0,24,'#7dfcdacd','#44dfbc00');
 for(const p of dust){
  const u=(t-p.start)/p.life;
  if(u<0||u>1)continue;
  const r=p.radius*(1-u*.68),angle=p.angle+u*1.6;
  const x=(80+r*Math.cos(angle))*(1-u),y=r*Math.sin(angle);
  c.globalAlpha=Math.sin(Math.PI*u)**.65;
  glow(x,y,p.size*3.4,'#46ffe53c','#36d6ce00');
  glow(x,y,p.size,'#f3ffff','#8bf9eb00');
 }
 c.restore();
}
require('fs').writeFileSync('assets/loot/tractor.webp',sheet.toBuffer('image/webp',94));
