import {sectorOf} from './station.js?v=109';
import {gateRadius} from './daten.js?v=109';
// The ring is a rendered sprite, sixteen model units wide. The field inside is drawn live.
export const ringSize=620;
const inner=4.45/16,flat=.7;
export function createGates(refresh){
 const image=new Image();
 image.onload=refresh;
 return {
  // charge runs from 0 to 1 while the pilot's ship is being sent through.
  draw(c,p,w,h,s,time,charge=0){
   if(!image.src)image.src='assets/orion/tor.webp?v=2';
   let visible=false;
   for(const gate of sectorOf(p).gates){
    const x=w/2+(gate.x-p.x)*s,y=h/2+(gate.y-p.y)*s,size=ringSize*s;
    if(x<-size||y<-size||x>w+size||y>h+size)continue;
    visible=true;
    const near=Math.hypot(gate.x-p.x,gate.y-p.y)<gateRadius,r=size*inner,t=time/1000;
    c.save();c.translate(x,y);
    c.save();c.scale(1,flat);c.beginPath();c.arc(0,0,r,0,7);c.clip();
    const g=c.createRadialGradient(0,0,0,0,0,r);
    g.addColorStop(0,'#cdf6ff');g.addColorStop(.18,'#3aa9f2');g.addColorStop(.62,'#0c3f86');g.addColorStop(1,'#04122c');
    c.globalAlpha=(near?.72:.5)+.28*charge;c.fillStyle=g;c.fillRect(-r,-r,2*r,2*r);
    c.globalCompositeOperation='lighter';c.lineCap='round';
    for(let arm=0;arm<9;arm++){
     c.beginPath();
     for(let i=0;i<=22;i++){
      const u=i/22,a=arm*Math.PI*2/9+u*3.4-t*(.55+charge*3),q=r*(1-u)*(1+.03*Math.sin(t*3+arm*2+u*9));
      c[i?'lineTo':'moveTo'](q*Math.cos(a),q*Math.sin(a));
     }
     c.globalAlpha=.16+.12*Math.sin(t*1.7+arm*2.1)**2+.4*charge;
     c.strokeStyle=arm%3?'#4fb9ff':'#d6f8ff';c.lineWidth=r*(arm%3?.05:.022);c.stroke();
    }
    c.restore();
    if(image.naturalWidth){
     c.imageSmoothingQuality='high';
     c.drawImage(image,-size/2,-size/2,size,size);
    }
    c.font='600 '+Math.max(12,15*s)+'px "Chakra Petch", Arial, sans-serif';
    c.textAlign='center';c.textBaseline='middle';
    const label='SPRUNGTOR  '+gate.to+(near?'   ·   J':'');
    c.lineWidth=3;c.strokeStyle='#020508';c.strokeText(label,0,-size*.36);
    c.fillStyle=near?'#ffd46c':'#bfe9ff';c.fillText(label,0,-size*.36);
    c.restore();
   }
   return visible;
  }
 };
}
