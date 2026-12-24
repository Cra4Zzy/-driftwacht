import {station,sectorOf} from './station.js?v=108';
import {width,height,unit,clamp} from './flight.js?v=108';
import {drawRadarSky} from './sky.js?v=108';

// The map spans the whole sector. Neither flight zoom nor pixel density enters
// the conversion between a click in CSS pixels and an absolute destination.
export function destination(rect,clientX,clientY){
 const fraction=(p,length)=>p<=1?0:p>=length-1?1:p/length;
 return {x:fraction(clientX-rect.left,rect.width)*width,
         y:fraction(clientY-rect.top,rect.height)*height};
}
export function project(pos,w,h){
 return {x:w*pos.x/width,y:h*pos.y/height};
}
export const coordinates=p=>Math.round(p.x/unit)+'/'+Math.round(p.y/unit);
export const scanRange=2600; // own value: hostile echoes around the ship

// A click on a marker means the marker, not the pixel next to it.
export function snap(target,pilot,w,h){
 const dest=project(target,w,h),{gates,station:port}=sectorOf(pilot);
 const marker=[...port?[station]:[],...gates].find(m=>{
  const at=project(m,w,h);
  return Math.hypot(at.x-dest.x,at.y-dest.y)<(m===station?3.5:6);
 });
 return marker?{x:marker.x,y:marker.y}:target;
}
function marker(c,{x,y},size,color){
 c.beginPath();
 c.moveTo(x,y-size);c.lineTo(x+size,y);c.lineTo(x,y+size);c.lineTo(x-size,y);c.closePath();
 c.strokeStyle='#120e0a';c.lineWidth=3.5;c.stroke();
 c.strokeStyle=color;c.lineWidth=1.6;c.stroke();
 c.fillStyle=color;c.fillRect(x-1,y-1,2,2);
}
// button is the radar screen. label receives sector and position.
export function createMinimap(button,label,sky,flyTo){
 const canvas=document.createElement('canvas'),c=canvas.getContext('2d');
 canvas.setAttribute('aria-hidden','true');
 button.append(canvas);
 let w=0,h=0,pilot,cursor,extra={},backdrop,shown='';
 function base(){
  backdrop=document.createElement('canvas');backdrop.width=canvas.width;backdrop.height=canvas.height;
  const b=backdrop.getContext('2d');b.setTransform(canvas.width/w,0,0,canvas.height/h,0,0);
  b.fillStyle='#03070b';b.fillRect(0,0,w,h);
  b.globalAlpha=.85;drawRadarSky(b,sky,0,0,w,h,pilot.sector);b.globalAlpha=1;
  b.strokeStyle='#8fd6ff17';b.lineWidth=1;b.beginPath();
  for(let i=1;i<7;i++){b.moveTo(w*i/7,0);b.lineTo(w*i/7,h)}
  for(let i=1;i<5;i++){b.moveTo(0,h*i/5);b.lineTo(w,h*i/5)}
  b.stroke();
 }
 function draw(){
  if(!w||!pilot)return;
  if(!backdrop)base();
  const text=(pilot.sector||'A-01')+'  ·  '+coordinates(pilot);
  if(text!==shown){label.textContent=shown=text}
  const aim=cursor?' · Auswahl '+coordinates(cursor):pilot.goal?' · Ziel '+coordinates(pilot.goal):'';
  const spoken='Karte '+(pilot.sector||'A-01')+', Position '+coordinates(pilot)+aim+'. Flugziel wählen, Pfeiltasten und Eingabe';
  if(button.spoken!==spoken){button.spoken=spoken;button.setAttribute('aria-label',spoken)}
  c.setTransform(1,0,0,1,0,0);c.drawImage(backdrop,0,0);
  c.setTransform(canvas.width/w,0,0,canvas.height/h,0,0);
  const {x,y}=project(pilot,w,h);
  c.beginPath();c.moveTo(0,y);c.lineTo(w,y);c.moveTo(x,0);c.lineTo(x,h);
  c.lineWidth=1;c.strokeStyle='#aff0ff55';c.stroke();
  for(const gate of sectorOf(pilot).gates){
   const g=project(gate,w,h);
   c.beginPath();c.arc(g.x,g.y,4.6,0,Math.PI*2);
   c.strokeStyle='#04101c';c.lineWidth=4;c.stroke();c.strokeStyle='#7fd2ff';c.lineWidth=1.8;c.stroke();
   c.fillStyle='#7fd2ff';c.fillRect(g.x-1,g.y-1,2,2);
  }
  if(sectorOf(pilot).station){
   const at=project(station,w,h);
   // Project the same world circle on maps whose aspect ratio varies by device.
   c.beginPath();c.ellipse(at.x,at.y,station.radius*w/width,station.radius*h/height,0,0,Math.PI*2);
   c.fillStyle='#ff9a3f1c';c.fill();c.strokeStyle='#ff9a3f';c.lineWidth=1.4;c.stroke();
   c.fillRect(at.x-1.6,at.y-1.6,3.2,3.2);
  }
  c.fillStyle='#ff5546';
  for(const m of extra.mobs||[])if(m.hp&&Math.hypot(m.x-pilot.x,m.y-pilot.y)<scanRange){
   const q=project(m,w,h),r=m===extra.selected?2.6:1.5;c.fillRect(q.x-r,q.y-r,2*r,2*r);
  }
  if(extra.waypoint)marker(c,project({x:extra.waypoint[0]*unit,y:extra.waypoint[1]*unit},w,h),6,'#9dff7a');
  if(pilot.goal){
   const goal=project(pilot.goal,w,h);
   c.beginPath();c.moveTo(x,y);c.lineTo(goal.x,goal.y);
   c.setLineDash([4,3]);c.strokeStyle='#ffd273';c.lineWidth=1.35;c.stroke();c.setLineDash([]);
   marker(c,goal,5,'#ffca55');
  }
  c.beginPath();c.arc(x,y,4.4,0,Math.PI*2);
  c.fillStyle='#03111b';c.fill();c.lineWidth=1.7;c.strokeStyle='#49edff';c.stroke();
  c.beginPath();c.arc(x,y,1.7,0,Math.PI*2);c.fillStyle='#fff';c.fill();
  if(cursor)marker(c,project(cursor,w,h),7,'#fff');
 }
 button.onblur=()=>{if(cursor){cursor=null;draw()}};
 button.onkeydown=e=>{
  const delta={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
  if(!delta||!pilot)return;
  e.preventDefault();
  const step=unit*(e.shiftKey?10:1),from=cursor||pilot;
  cursor={x:clamp(from.x+step*delta[0],width),y:clamp(from.y+step*delta[1],height)};
  draw();
 };
 button.onclick=e=>{
  if(!pilot)return;
  const keyboard=e.detail===0&&!e.clientX&&!e.clientY;
  if(keyboard&&!cursor){cursor={x:pilot.x,y:pilot.y};return draw()}
  const target=keyboard?cursor:destination(canvas.getBoundingClientRect(),e.clientX,e.clientY);
  cursor=null;
  flyTo(keyboard?target:snap(target,pilot,w,h));
  draw();
 };
 return {
  resize(dpr){
   const box=button.getBoundingClientRect();
   w=button.clientWidth;h=button.clientHeight;
   if(!w||!h||!box.width)return;
   canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);
   backdrop=null;draw();
  },
  refresh(){backdrop=null;draw()},
  update(p,more){pilot=p;extra=more||{};draw()},
  close(){pilot=cursor=null;extra={}}
 };
}
