import {sectorOf} from './station.js?v=110';
import {gateRadius} from './daten.js?v=110';
// A flat gate, seen straight from above: fixed wheel, turning rotor, energy field.
// All three layers are pictures. Nothing here is foreshortened.
export const ringSize=400;
const inner=4.95/16;
function swirl(){
 // One picture of the field, drawn twice at different speeds.
 const n=384,c=document.createElement('canvas');c.width=c.height=n;
 const g=c.getContext('2d'),px=g.createImageData?.(n,n);
 if(!px?.data)return c;
 for(let y=0,k=0;y<n;y++)for(let x=0;x<n;x++,k+=4){
  const u=(x+.5)/n*2-1,v=(y+.5)/n*2-1,r=Math.hypot(u,v);
  if(r>1)continue;
  const a=Math.atan2(v,u),l=Math.log(r+.045);
  let s=0,w=1;
  for(const [arms,twist,shift] of [[3,3.1,0],[5,4.6,1.7],[8,6.2,.6],[13,8.8,2.9],[21,12.5,4.1]]){s+=w*Math.sin(arms*a+twist*l*arms**.55+shift+1.4*Math.sin(2*a+l*5+shift));w*=.72}
  const f=Math.max(0,.5+s*.24)**2.1,edge=Math.min(1,(1-r)*9),core=.8*Math.exp(-r*r*34),t=Math.min(1,f*(.35+.75*(1-r))+core);
  px.data[k]=30+225*t**2.4;px.data[k+1]=90+165*t**1.15;px.data[k+2]=205+50*t;px.data[k+3]=255*Math.min(1,t*1.15)*edge;
 }
 g.putImageData(px,0,0);
 return c;
}
export function createGates(refresh){
 const wheel=new Image(),rotor=new Image();
 let field;
 wheel.onload=rotor.onload=refresh;
 return {
  // charge runs from 0 to 1 while the pilot's ship is being sent through.
  draw(c,p,w,h,s,time,charge=0){
   if(!wheel.src){wheel.src='assets/orion/tor.webp?v=3';rotor.src='assets/orion/tor-rotor.webp?v=3'}
   let visible=false;
   for(const gate of sectorOf(p).gates){
    const x=w/2+(gate.x-p.x)*s,y=h/2+(gate.y-p.y)*s,size=ringSize*s;
    if(x<-size||y<-size||x>w+size||y>h+size)continue;
    visible=true;field||=swirl();
    const near=Math.hypot(gate.x-p.x,gate.y-p.y)<gateRadius,r=size*inner,t=time/1000;
    const layer=(image,angle,half)=>{c.save();c.rotate(angle);c.drawImage(image,-half,-half,2*half,2*half);c.restore()};
    c.save();c.translate(x,y);c.imageSmoothingQuality='high';
    const g=c.createRadialGradient(0,0,0,0,0,r);
    g.addColorStop(0,'#0d4f9a');g.addColorStop(.7,'#06224f');g.addColorStop(1,'#020a18');
    c.globalAlpha=.88;c.fillStyle=g;c.beginPath();c.arc(0,0,r,0,7);c.fill();
    c.globalCompositeOperation='lighter';
    c.globalAlpha=(near?.85:.55)+.15*charge;layer(field,-t*(.32+charge*2.4),r);
    c.globalAlpha=(near?.5:.3)+.5*charge;layer(field,-t*(.75+charge*4)+2,r*.78);
    c.globalAlpha=(near?.3:.14)+.7*charge;
    const halo=c.createRadialGradient(0,0,r*.2,0,0,size*.58);
    halo.addColorStop(0,'#59c8ff');halo.addColorStop(.55,'#1668b044');halo.addColorStop(1,'#1668b000');
    c.fillStyle=halo;c.beginPath();c.arc(0,0,size*.58,0,7);c.fill();
    c.globalCompositeOperation='source-over';c.globalAlpha=1;
    if(rotor.naturalWidth)layer(rotor,t*(near?.3:.1)+charge*charge*7,size/2);
    if(wheel.naturalWidth)layer(wheel,0,size/2);
    c.font='600 '+Math.max(12,15*s)+'px "Chakra Petch", Arial, sans-serif';
    c.textAlign='center';c.textBaseline='middle';
    const label='SPRUNGTOR  '+gate.to+(near?'   ·   J':'');
    c.lineWidth=3;c.strokeStyle='#020508';c.strokeText(label,0,-size*.54);
    c.fillStyle=near?'#ffd46c':'#bfe9ff';c.fillText(label,0,-size*.54);
    c.restore();
   }
   return visible;
  }
 };
}
