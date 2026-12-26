import {sectorOf} from './station.js?v=119';
import {gateRadius,gateStyle} from './daten.js?v=119';
// Standing gates. The ring lies flatter than the ships, seen from almost straight above. The body is a picture, its light is live.
// `over` holds the parts that ships pass below.
export const gateSize=590, gateSpan=21.5; // width of the pictures in model units
const styles={ring:{angle:.06,proj:.93,image:'tor-ring',light:'#ff5a3a'},klaue:{angle:.12,image:'tor-klaue',light:'#6affc8'},bahn:{angle:.32,image:'tor-bahn',over:'tor-bahn-oben',light:'#ffb45e'}};
// Model point to picture units, the counterpart of render() in hangar/modell.js.
export function spot([x,y,z],angle,proj=.7){
 const a=Math.PI/2-angle*2*Math.PI,c=Math.cos(a),s=Math.sin(a);
 return [(c*x-s*y)/gateSpan,-((s*x+c*y)*proj+z*Math.sqrt(1-proj*proj))/gateSpan];
}
export function createGates(refresh,style=gateStyle){
 const {angle,proj=.7,image,over,light}=styles[style],body=new Image(),roof=over?new Image():null;
 body.onload=refresh;if(roof)roof.onload=refresh;
 const path=(...points)=>points.map(p=>spot(p,angle,proj));
 const jaws=[0,1,2].map(i=>{const a=Math.PI/2+i*2*Math.PI/3+1.36,r=2.75;return spot([r*Math.cos(a),r*Math.sin(a),1.1],angle,proj)});
 const rails=[2.38,-2.38].map(y=>path([-6.2,y,.25],[6.6,y*1.15,.35]));
 const rim=Array.from({length:48},(_,i)=>spot([5.15*Math.cos(i*Math.PI/24),5.15*Math.sin(i*Math.PI/24),.5],angle,proj));
 const centre=spot([0,0,.6],angle,proj),mouth=spot([5.6,0,1.2],angle,proj);
 const glow=(c,x,y,r,color,alpha)=>{
  const g=c.createRadialGradient(x,y,0,x,y,r);
  g.addColorStop(0,'#ffffff');g.addColorStop(.22,color);g.addColorStop(1,color+'00');
  c.globalAlpha=Math.min(1,alpha);c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);
 };
 // Calls paint(x, y, size, gate, near) for every gate on screen.
 function each(p,w,h,s,run){
  let visible=false;
  for(const gate of sectorOf(p).gates){
   const x=w/2+(gate.x-p.x)*s,y=h/2+(gate.y-p.y)*s,size=gateSize*s;
   if(x<-size||y<-size||x>w+size||y>h+size)continue;
   visible=true;run(x,y,size,gate,Math.hypot(gate.x-p.x,gate.y-p.y)<gateRadius);
  }
  return visible;
 }
 return {
  // charge runs from 0 to 1 while the pilot's ship is being sent through.
  draw(c,p,w,h,s,time,charge=0){
   if(!body.src){body.src='assets/orion/'+image+'.webp?v=3';if(roof)roof.src='assets/orion/'+over+'.webp?v=3'}
   const t=time/1000;
   return each(p,w,h,s,(x,y,size,gate,near)=>{
    c.save();c.translate(x,y);c.imageSmoothingQuality='high';
    if(body.naturalWidth)c.drawImage(body,-size/2,-size/2,size,size);
    c.globalCompositeOperation='lighter';
    const power=(near?.75:.3)+charge;
    if(style==='bahn')for(const [[ax,ay],[bx,by]] of rails)for(let i=0;i<7;i++){
     // Lamps run towards the exit and speed up with the charge.
     const u=(i/7+t*(.13+charge*.9))%1,q=Math.sin(u*Math.PI);
     glow(c,(ax+(bx-ax)*u)*size,(ay+(by-ay)*u)*size,size*(.016+.02*charge),light,power*q);
    }
    else if(style==='ring'){
     // The field stretches across the wheel only while a ship is being sent through.
     if(charge>.02){
      c.save();c.beginPath();rim.forEach(([a,b],i)=>c[i?'lineTo':'moveTo'](a*size,b*size));c.clip();
      const [a,b]=centre,r=size*.3,g=c.createRadialGradient(a*size,b*size,r*(1-charge)*.9,a*size,b*size,r);
      g.addColorStop(0,'#ffffff'+Math.round(200*charge).toString(16).padStart(2,'0'));g.addColorStop(.35,'#ff9a6a66');g.addColorStop(1,light);
      c.globalAlpha=charge;c.fillStyle=g;c.fillRect(-size/2,-size/2,size,size);c.restore();
     }
     // Three sparks chase each other along the inner rail.
     for(let k=0;k<3;k++)for(let j=0;j<7;j++){
      const u=((t*(.09+charge*.7)+k/3-j*.011)%1+1)%1*48,i=Math.floor(u),q=u-i,[ax,ay]=rim[i%48],[bx,by]=rim[(i+1)%48];
      glow(c,(ax+(bx-ax)*q)*size,(ay+(by-ay)*q)*size,size*(.03-.003*j),light,power*(1-j/7));
     }
    }
    else{
     for(const [i,[a,b]] of jaws.entries())glow(c,a*size,b*size,size*(.045+.03*charge),light,power*(.5+.25*Math.sin(t*3+i*2)));
     if(near||charge)for(let i=0;i<3;i++){
      // Short discharges from tip to tip.
      const [ax,ay]=jaws[i],[bx,by]=jaws[(i+1)%3],k=Math.floor(t*14)+i*31;
      if(!charge&&(k*7919)%5>1)continue;
      c.globalAlpha=.55+.45*charge;c.strokeStyle=light;c.lineWidth=Math.max(1,size*.0035);c.beginPath();
      for(let j=0;j<=9;j++){
       const u=j/9,n=j%9?(((k*31+j*97)*7919%1000)/1000-.5)*.05:0;
       c[j?'lineTo':'moveTo']((ax+(bx-ax)*u-(by-ay)*n*4)*size,(ay+(by-ay)*u+(bx-ax)*n*4)*size);
      }
      c.stroke();
     }
    }
    if(charge>.05){const [a,b]=style==='bahn'?mouth:centre;glow(c,a*size,b*size,size*.3*charge,light,charge*.7)}
    c.globalCompositeOperation='source-over';c.globalAlpha=1;
    if(!near){ // close by, the plate under the bar shows the destination
      c.font='600 '+Math.max(12,15*s)+'px "Chakra Petch", Arial, sans-serif';
      c.textAlign='center';c.textBaseline='middle';
      const label='SPRUNGTOR  '+gate.to;
      c.lineWidth=3;c.strokeStyle='#020508';c.strokeText(label,0,size*.4);
      c.fillStyle=near?'#ffd46c':'#bfe9ff';c.fillText(label,0,size*.4);
    }
    c.restore();
   });
  },
  // Drawn after the pilot's ship.
  over(c,p,w,h,s){
   if(roof?.naturalWidth)each(p,w,h,s,(x,y,size)=>c.drawImage(roof,x-size/2,y-size/2,size,size));
  }
 };
}
