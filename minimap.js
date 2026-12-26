import {station,sectorOf} from './station.js?v=115';
import {width,height,unit,clamp} from './flight.js?v=115';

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
export const scanRange=2600; // own value: hostile echoes around the ship
export const coordinates=p=>Math.round(p.x/unit)+'/'+Math.round(p.y/unit);

function marker(c,point,size,color){
 const {x,y}=point;
 c.beginPath();
 c.moveTo(x,y-size);c.lineTo(x+size,y);c.lineTo(x,y+size);
 c.lineTo(x-size,y);c.closePath();
 c.strokeStyle='#120e0a';c.lineWidth=3.5;c.stroke();
 c.strokeStyle=color;c.lineWidth=1.6;c.stroke();
 c.fillStyle=color;c.fillRect(x-1,y-1,2,2);
}

// Only the overlay moves. The metal frame, stars, HUD and controls stay cached.
export function createMinimap(root,flyTo){
 const layer=document.createElement('canvas'),c=layer.getContext('2d');
 layer.setAttribute('aria-hidden','true');
 layer.style.position='absolute';
 root.append(layer);
 let area,bar,pilot,cursor,button,lastLabel,extra={};
 function draw(){
  if(!area||!pilot)return;
  const {width:w,height:h}=area,dy=area.y-bar.y;
  const center=project(pilot,w,h);
  const label='KARTE  '+(pilot.sector||'A-01')+'  /  POS '+coordinates(pilot);
  const accessible=label+(cursor?' · Auswahl '+coordinates(cursor):pilot.goal?' · Ziel '+coordinates(pilot.goal):'');
  if(lastLabel!==accessible){
   button.setAttribute('aria-label',accessible+' · Flugziel wählen, Pfeiltasten und Eingabe');
   lastLabel=accessible;
  }
  c.clearRect(0,0,w,h+dy);
  c.save();
  c.font='600 '+Math.max(11,16*w/269)+'px "Chakra Petch", Arial, sans-serif';
  c.textAlign='center';c.textBaseline='middle';
  const tx=bar.left+bar.width/2-area.left,ty=bar.height*.52;
  c.fillStyle='#020508';c.fillText(label,tx,ty+1,bar.width*.94);
  c.fillStyle='#f0f7ff';c.fillText(label,tx,ty,bar.width*.94);
  c.translate(0,dy);
  c.beginPath();c.rect(0,0,w,h);c.clip();
  const {x,y}=center;
  c.beginPath();c.moveTo(0,y);c.lineTo(w,y);c.moveTo(x,0);c.lineTo(x,h);
  c.lineWidth=1;c.strokeStyle='#aff0ff9c';c.stroke();
  for(const gate of sectorOf(pilot).gates){
   const g=project(gate,w,h);
   c.beginPath();c.arc(g.x,g.y,4.6,0,Math.PI*2);
   c.strokeStyle='#04101c';c.lineWidth=4;c.stroke();c.strokeStyle='#7fd2ff';c.lineWidth=1.8;c.stroke();
   c.fillStyle='#7fd2ff';c.fillRect(g.x-1,g.y-1,2,2);
  }
  const base=project(station,w,h);
  if(sectorOf(pilot).station){
  // Project the same world circle on maps whose aspect ratio varies by device.
  c.beginPath();c.ellipse(base.x,base.y,station.radius*w/width,station.radius*h/height,0,0,Math.PI*2);
  c.fillStyle='#ffbe541a';c.fill();
  c.strokeStyle='#171209';c.lineWidth=4;c.stroke();
  c.strokeStyle='#ffbe54';c.lineWidth=1.5;c.stroke();
  c.fillStyle='#ffbe54';c.fillRect(base.x-1.6,base.y-1.6,3.2,3.2);
  }
  c.fillStyle='#ff5546';
  for(const m of extra.mobs||[])if(m.hp&&Math.hypot(m.x-pilot.x,m.y-pilot.y)<scanRange){
   const q=project(m,w,h),r=m===extra.selected?2.6:1.5;c.fillRect(q.x-r,q.y-r,2*r,2*r);
  }
  if(extra.waypoint)marker(c,project({x:extra.waypoint[0]*unit,y:extra.waypoint[1]*unit},w,h),6,'#9dff7a');
  if(pilot.goal){
   const goal=project(pilot.goal,w,h);
   c.beginPath();c.moveTo(x,y);c.lineTo(goal.x,goal.y);
   c.setLineDash([4,3]);c.strokeStyle='#ffd273';c.lineWidth=1.35;c.stroke();
   c.setLineDash([]);
   marker(c,goal,5,'#ffca55');
  }
  c.beginPath();c.arc(x,y,4.7,0,Math.PI*2);
  c.fillStyle='#03111b';c.fill();
  c.lineWidth=1.7;c.strokeStyle='#49edff';c.stroke();
  c.beginPath();c.arc(x,y,1.8,0,Math.PI*2);c.fillStyle='#fff';c.fill();
  if(cursor)marker(c,project(cursor,w,h),7,'#fff');
  c.restore();
 }
 function bind(regions,control,dpr){
  area=regions.find(r=>r.id==='navigate');
  layer.hidden=!area;
  if(!area){cursor=null;return}
  button=control;lastLabel='';
  bar=regions.find(r=>r.id==='foldMap');
  const w=area.width,h=area.y+area.height-bar.y;
  Object.assign(layer.style,{left:area.left+'px',top:bar.y+'px',width:w+'px',height:h+'px'});
  layer.width=Math.round(w*dpr);layer.height=Math.round(h*dpr);
  c.setTransform(layer.width/w,0,0,layer.height/h,0,0);
  button.onblur=()=>{if(cursor){cursor=null;draw()}};
  button.onkeydown=e=>{
   const delta={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
   if(!delta)return;
   e.preventDefault();
   const step=unit*(e.shiftKey?10:1),from=cursor||pilot;
   cursor={x:clamp(from.x+step*delta[0],width),y:clamp(from.y+step*delta[1],height)};
   draw();
  };
  draw();
 }
 function select(e){
  if(!area||!pilot)return;
  const keyboard=e.detail===0&&!e.clientX&&!e.clientY;
  if(keyboard&&!cursor){cursor={x:pilot.x,y:pilot.y};draw();return}
  const target=keyboard?cursor:destination(button.getBoundingClientRect(),e.clientX,e.clientY);
  cursor=null;
  // A click on a marker means the marker, not the pixel next to it.
  const dest=project(target,area.width,area.height),{gates,station:port}=sectorOf(pilot);
  const marker=!keyboard&&[...port?[station]:[],...gates].find(m=>{
   const at=project(m,area.width,area.height);
   return Math.hypot(at.x-dest.x,at.y-dest.y)<(m===station?3.5:6);
  });
  flyTo(marker?{x:marker.x,y:marker.y}:target);
  draw();
 }
 return {bind,select,update(p,more={}){pilot=p;extra=more;draw()},close(){area=pilot=cursor=null;layer.hidden=true}};
}
