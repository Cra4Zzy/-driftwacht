import {createField,createOreView,tickField,cargo} from './ore.js?v=3';
import {createStation,protectedAt} from './station.js?v=5';
import {createStreuner} from './streuner.js?v=16';
import {readout} from './encounter.js?v=15';
import {createHUD} from './hud.js?v=10';
import {drawShip,loadShip,shipPixels} from "./ship.js?v=5";
import {spawn,aim,advance,width,height,unit,viewHeight} from './flight.js?v=4';

const sector=document.getElementById('orion');
const canvas=document.createElement('canvas'), ctx=canvas.getContext('2d',{alpha:false});
const sky=new Image();
const atlas=loadShip(()=>{if(!sector.hidden)paint()});
sector.append(canvas);
const port=createStation(()=>{if(!sector.hidden)paint()});
const npc=createStreuner(),ore=createOreView();
let field;
const hud=createHUD(sector,sky,flyTo,fire);
function syncCombat(message,topic){
 hud.updateCombat({...readout(npc.state),...cargo(field)},npc.state.attacking,message,topic);
}
function fire(){
 syncCombat(npc.attack(pilot));
 wake();
}
let pilot, pointer, last, frame, w,h,dpr,zoom,diagnostics;
const scale=()=>h/viewHeight*zoom;
function resize(){
 if(sector.hidden)return;
 w=sector.clientWidth;h=sector.clientHeight;
 const maxDensity=Math.max(2,Math.min(3,Math.sqrt(6000000/(w*h))));
 dpr=Math.min(devicePixelRatio,maxDensity);
 canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);
 hud.resize(w,h,dpr);
 paint();
}
new ResizeObserver(resize).observe(sector);
sky.onload=()=>{if(!sector.hidden)paint()};
function stars(seed,count,size,depth){
 const tile=document.createElement('canvas');
 tile.width=tile.height=1024;
 const c=tile.getContext('2d');
 function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
 for(let i=0;i<count;i++){
  const r=(.35+rand()**5)*size;
  const x=rand()*1012+6,y=rand()*1012+6;
  c.fillStyle=i%8?'#d8ecff':'#ffe0b6';
  c.globalAlpha=.35+rand()*.65;
  if(r>1.3){c.shadowColor='#88c3ff';c.shadowBlur=4}
  c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill();
  c.shadowBlur=0;
 }
 return {pattern:ctx.createPattern(tile,'repeat'),depth};
}
const layers=[stars(12,169,1.15,.18),stars(81,52,1.44,.55),stars(23,21,1.6,1)];
function drawBackground(s,x,y){
 ctx.setTransform(dpr,0,0,dpr,0,0);
 ctx.fillStyle='#020408';ctx.fillRect(0,0,w,h);
 if(sky.naturalWidth){
  const k=Math.max(w/sky.naturalWidth,h/sky.naturalHeight)*(1.21+.14*(zoom-1));
  const bw=k*sky.naturalWidth,bh=k*sky.naturalHeight;
  const focus=w<h?.81:.5;
  ctx.drawImage(sky,(w-bw)*(focus+(x/width-.5)*.36),(h-bh)*y/height,bw,bh);
 }
 ctx.save();
 ctx.translate(w/2,h/2);
 ctx.scale(s,s);
 for(const {pattern,depth} of layers){
  pattern.setTransform(new DOMMatrix([.5,0,0,.5,-x*depth,-y*depth]));
  ctx.fillStyle=pattern;
  ctx.fillRect(-w/(2*s),-h/(2*s),w/s,h/s);
 }
 // Delimit the flight area without detaching the camera from the pilot.
 ctx.translate(-x,-y);
 ctx.beginPath();ctx.rect(-w/s,-h/s,width+2*w/s,height+2*h/s);
 ctx.rect(0,0,width,height);
 ctx.fillStyle='rgba(125,24,12,.27)';ctx.fill('evenodd');
 ctx.lineWidth=1/s;ctx.strokeStyle='#df785c';ctx.setLineDash([8,6]);
 ctx.strokeRect(0,0,width,height);
 ctx.restore();
 port.paint(ctx,pilot,w,h,s,dpr);
}
// When only the NPC moves, reuse the static starfield at native density.
const backdrop=document.createElement('canvas');
let cached=false,animated=false;
function paint(idle=false){
 const s=scale(),x=pilot.x,y=pilot.y;
 if(idle&&cached){
  ctx.resetTransform();ctx.drawImage(backdrop,0,0);
  ctx.setTransform(dpr,0,0,dpr,0,0);
 }else{
  drawBackground(s,x,y);
  cached=false;
  if(!pointer&&!pilot.goal){
   if(backdrop.width!==canvas.width||backdrop.height!==canvas.height){
    backdrop.width=canvas.width;backdrop.height=canvas.height;
   }
   backdrop.getContext('2d',{alpha:false}).drawImage(canvas,0,0);
   cached=true;
  }
 }
 const visibleStation=port.beacons(ctx,pilot,w,h,s,performance.now());
 const visibleOre=ore.draw(ctx,field,pilot,w,h,s,performance.now());
 const visibleCourse=npc.draw(ctx,{pilot,w,h,dpr,zoom,scale:s})||visibleStation;
 animated=visibleCourse||visibleOre;
 if(pilot.goal){
  const a=w/2+(pilot.goal.x-x)*s,b=h/2+(pilot.goal.y-y)*s;
  ctx.strokeStyle='#a1def5';ctx.lineWidth=1;
  ctx.beginPath();ctx.arc(a,b,9,0,Math.PI*2);ctx.stroke();
 }
 drawShip(ctx,atlas,pilot,shipPixels(w,h,zoom,dpr));
 if(ore.particles(ctx,field,pilot,w,h,s))animated=true;
 if(!idle)hud.track(pilot,protectedAt(pilot));
 if(diagnostics){
  ctx.fillStyle='#cff';ctx.font='14px monospace';
  ctx.fillText('A-01   '+(x/unit).toFixed(2)+' / '+(y/unit).toFixed(2)+'   '+Math.round(zoom*100)+'%',12,hud.diagnosticsY);
 }
 return visibleCourse;
}
function flyTo(target){
 // One goal and one flight loop for both navigation modes.
 pointer=null;
 field.target=null;pilot.goal=target;
 wake();
}
function steer(){
 aim(pilot,pointer.x-w/2,pointer.y-h/2,scale());
}
function tick(now){
 const idle=!npc.state.attacking&&!pointer&&!pilot.goal;
 // Keep roaming and respawn timers alive even when the viewport is empty.
 // In empty space, run the simulation at 10 Hz instead of repainting every frame.
 if(idle&&!animated&&now-last<99){frame=requestAnimationFrame(tick);return}
 const dt=Math.max(0,Math.min(.1,(now-last)/1000));
 last=now;
 if(pointer && now-pointer.start>=150)steer();
 advance(pilot,dt);
 const {attacking, pilotShield, pilotHull}=npc.state;
 const message=npc.tick(pilot,dt);
 if(message==='Schiff wiederhergestellt'){field.target=null;field.hold.fill(0)}
 const pickup=tickField(field,pilot,dt);
 if(pickup)syncCombat(pickup,'LADERAUM');
 if(attacking||message||pilotShield!==npc.state.pilotShield||pilotHull!==npc.state.pilotHull)syncCombat(message);
 paint(idle);
 frame=requestAnimationFrame(tick);
}
function wake(){
 if(frame)return;
 last=performance.now();frame=requestAnimationFrame(tick);
}
canvas.onpointerdown=e=>{
 if(!e.isPrimary||e.button!==0||pointer)return;
 sector.focus({preventScroll:true});
 const rock=ore.at(e.clientX,e.clientY);
 if(rock){
  if(cargo(field).cargo>=field.limit){syncCombat('Laderaum voll','LADERAUM');return}
  flyTo(rock);field.target=rock;return;
 }
 if(npc.select(e.clientX,e.clientY)){syncCombat();paint();return}
 canvas.setPointerCapture(e.pointerId);
 pointer={id:e.pointerId,x:e.clientX,y:e.clientY,start:performance.now()};
 steer();wake();
};
canvas.onpointermove=e=>{
 if(!pointer){
  canvas.style.cursor=ore.hover(e.clientX,e.clientY)?'pointer':'';
  return;
 }
 if(pointer.id!==e.pointerId)return;
 pointer.x=e.clientX;pointer.y=e.clientY;
 steer();
};
canvas.onpointerleave=()=>{ore.hover(-999,-999);canvas.style.cursor=''};
canvas.onpointerup=e=>{if(pointer?.id===e.pointerId)pointer=null};
function halt(){
 cancelAnimationFrame(frame);frame=0;pointer=null;
 if(pilot)pilot.goal=null;
 if(field)field.target=null;
 if(!sector.hidden){paint();wake()}
}
canvas.onlostpointercapture=e=>{if(pointer?.id===e.pointerId)halt()};
canvas.onpointercancel=halt;
window.addEventListener('blur',halt);
canvas.onwheel=e=>{
 if(e.ctrlKey||!e.deltaY)return;
 e.preventDefault();
 zoom=Math.min(1.5,Math.max(.75,zoom*Math.pow(1.1,-Math.sign(e.deltaY))));
 paint();
};
sector.onkeydown=e=>{
 if(hud.keydown(e))return;
 if(e.key==='Escape'&&npc.state.selected){
  e.stopPropagation();npc.clear();syncCombat();paint();return;
 }
 if(e.key.toLowerCase()==='t'&&!e.ctrlKey&&!e.metaKey){npc.target();syncCombat();paint();return}
 if(e.key==='Control'&&!e.repeat&&npc.state.selected){fire();return}
 if(e.key==='0')zoom=1;
 else if(e.key.toLowerCase()==='k')diagnostics=!diagnostics;
 else return;
 paint();
};
export function openOrion(home,exit){
 field=createField();pilot=spawn();zoom=1;diagnostics=false;
 hud.open(home,exit);
 sector.dataset.home=home;sector.hidden=false;
 if(!sky.src)sky.src='assets/orion/a01.png';
 resize();syncCombat();sector.focus();wake();
}
export function closeOrion(){
 sector.hidden=true;halt();npc.close();hud.close();cached=false;backdrop.width=backdrop.height=1;
}
