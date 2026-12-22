import {loadGear,saveGear,k2,testing,switchSet,stats} from './equipment.js?v=5';
export {atlas};
import {fittings} from './fittings.js?v=4';
import {drawSky,resetSkyTexture} from './sky.js?v=2';
import {drawTractor} from './tractor.js?v=1';
import {createWake} from './effects.js?v=3';
import {createLoot,createLootView,dropLoot,approach,fits,tickLoot} from './loot.js?v=6';
import {createField,createOreView,tickField,cargo} from './ore.js?v=8';
import {createStation,protectedAt} from './station.js?v=16';
import {createStreuner} from './streuner.js?v=27';
import {advanceJobs,missionHUD,level} from './hangar/profile.js';
import {readout,rounds} from './encounter.js?v=23';
import {createHUD} from './hud.js?v=18';
import {pose,nozzle,drawShip,loadShip,shipPixels} from "./ship.js?v=7";
import {spawn,aim,advance,width,height,unit,viewHeight} from './flight.js?v=9';
import {createStars} from './stars.js?v=1';
import {createSectorAudio,snapshot,combatSounds} from './sector-audio.js?v=2';

const sector=document.getElementById('orion');
const canvas=document.createElement('canvas'), ctx=canvas.getContext('2d',{alpha:false});
const sky=new Image();
const atlas=loadShip(()=>{if(!sector.hidden)paint()});
sector.append(canvas);
const port=createStation(()=>{if(!sector.hidden)paint()});
const npc=createStreuner(),ore=createOreView();
let field,loot,trail;
const boxes=createLootView();
const audio=createSectorAudio();
const hud=createHUD(sector,sky,flyTo,fire,equipment);
let throttle=0;
function save(){return saveGear(npc.state,sector.dataset.home)}
let leaveFlight;
function equipment(id){
 const g=npc.state.gear;
 if(id==='hangar'){
  if(!protectedAt(pilot)){syncCombat('Hangar nur in der Schutzzone','A-01');return}
  leaveFlight();return;
 }
 if(!id.startsWith('config')){if(g.profile.sab||g.profile.useSab)g.profile.useSab=!g.profile.useSab;save();syncCombat((g.profile.useSab?'SAB-50':'LCB-10')+' · '+rounds(npc.state)+' Schuss','Ausrüstung');return}
 switchSet(npc.state,Number(id.slice(-1))-1);
 syncCombat('Konfiguration '+(g.active+1)+' · Tempo '+stats(g).speed,'Ausrüstung');
 save();paint();
}
function syncCombat(message,topic){
 hud.updateCombat({...readout(npc.state),level:level(npc.state.kills*400+npc.state.gear.profile.xp),...cargo(field),config:npc.state.gear.active+1,...missionHUD(npc.state.gear.profile),ammo:rounds(npc.state),roundName:npc.state.gear.profile.useSab?'SAB-50':'LCB-10'},npc.state.attacking,message,topic);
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
sky.onload=()=>{resetSkyTexture(sky);if(!sector.hidden)paint()};
const layers=[createStars(ctx,12,118,1.05,.18),createStars(ctx,81,39,1.3,.48),createStars(ctx,23,16,1.46,.86)];
const reduceMotion=typeof matchMedia==='function'?matchMedia('(prefers-reduced-motion: reduce)'):null;
const starTime=()=>reduceMotion?.matches?0:Math.floor(performance.now()/90)*.09;
function drawBackground(s,x,y,t){
 ctx.setTransform(dpr,0,0,dpr,0,0);
 ctx.fillStyle='#020408';ctx.fillRect(0,0,w,h);
 const globe=drawSky(ctx,sky,w,h,x,y,zoom);
 ctx.save();
 if(globe){
  // Stars belong behind the solid planet, including during zoom.
  ctx.beginPath();ctx.rect(0,0,w,h);
  ctx.moveTo(globe.x+globe.radius,globe.y);
  ctx.arc(globe.x,globe.y,globe.radius,0,Math.PI*2);ctx.clip("evenodd");
 }
 ctx.translate(w/2,h/2);
 ctx.scale(s,s);
 for(const layer of layers){
  const {depth}=layer,pattern=layer.update(t);
  pattern.setTransform(new DOMMatrix([.5,0,0,.5,-x*depth,-y*depth]));
  ctx.fillStyle=pattern;
  ctx.fillRect(-w/(2*s),-h/(2*s),w/s,h/s);
 }
 ctx.restore();ctx.save();ctx.translate(w/2,h/2);ctx.scale(s,s);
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
let cached=false,animated=false,cachedTime=-1;
function paint(idle=false){
 const s=scale(),x=pilot.x,y=pilot.y,t=starTime();
 if(idle&&cached&&cachedTime===t){
  ctx.resetTransform();ctx.drawImage(backdrop,0,0);
  ctx.setTransform(dpr,0,0,dpr,0,0);
 }else{
  drawBackground(s,x,y,t);
  cached=false;
  if(!pointer&&!pilot.goal){
   if(backdrop.width!==canvas.width||backdrop.height!==canvas.height){
    backdrop.width=canvas.width;backdrop.height=canvas.height;
   }
   backdrop.getContext('2d',{alpha:false}).drawImage(canvas,0,0);
   cached=true;cachedTime=t;
  }
 }
 const visibleStation=port.beacons(ctx,pilot,w,h,s,performance.now());
 const visibleOre=ore.draw(ctx,field,pilot,w,h,s,performance.now());
 const visibleLoot=boxes.draw(ctx,loot,pilot,w,h,s);
 const visibleCourse=npc.draw(ctx,{pilot,w,h,dpr,zoom,scale:s})||visibleStation;
 animated=visibleCourse||visibleOre||visibleLoot;
 if(pilot.goal){
  const a=w/2+(pilot.goal.x-x)*s,b=h/2+(pilot.goal.y-y)*s;
  ctx.strokeStyle='#a1def5';ctx.lineWidth=1;
  ctx.beginPath();ctx.arc(a,b,9,0,Math.PI*2);ctx.stroke();
 }
 const pixels=shipPixels(w,h,zoom,dpr);
 const orientation=pose(pilot.heading),{dx,dy}=orientation;
 const [nx,ny]=nozzle(dx,dy,0);
 if(trail(ctx,pilot,pilot,w,h,s,pixels/dpr/16,nx-1.6*dx,ny-1.6*dy,performance.now()/1000,throttle>.12&&!!pilot.goal))animated=true;
 if(drawTractor(ctx,field.target?field:loot,pilot,w,h,s,pixels/dpr,orientation,
    field.target?ore:boxes,performance.now(),reduceMotion?.matches))animated=true;
 drawShip(ctx,atlas,pilot,pixels,throttle);
 fittings(ctx,npc.state.gear,pilot.heading,pixels,atlas.barrels);
 npc.drawShots(ctx,w,h,pixels/dpr);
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
 loot.target=null;field.target=null;pilot.goal=target;
 wake();
}
function steer(){
 loot.target=null;field.target=null;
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
 const px=pilot.x,py=pilot.y;
 const {speed}=stats(npc.state.gear);
 advance(pilot,dt,speed);
 throttle=dt&&pilot.goal?Math.min(1,Math.hypot(pilot.x-px,pilot.y-py)/(dt*speed)):0;
 audio.movement(throttle);
 const previous=snapshot(npc.state);
 const {attacking, pilotShield, pilotHull}=npc.state;
 const beforeSab=npc.state.gear.profile.sab,beforeHp=npc.state.pilotHull;
 let message=npc.tick(pilot,dt);

 dropLoot(loot,previous,npc.state.mobs);
 if(beforeSab>npc.state.gear.profile.sab)audio.play("laser",.46);
 if(message==='Schiff wiederhergestellt'){trail=createWake();loot.target=null;field.target=null;field.hold.fill(0);audio.play('death',.72);audio.movement(0)}
 else for(const [key,level] of combatSounds(previous,npc.state,pilot))audio.play(key,level);
 const [red,blue]=field.hold;
 const pickup=tickField(field,pilot,dt);
 if(pickup){syncCombat(pickup,'LADERAUM');if(pickup.startsWith('+1 '))audio.play('signal',.36)}
 if(attacking||message||pilotShield!==npc.state.pilotShield||pilotHull!==npc.state.pilotHull)syncCombat(message);
 if(tickLoot(loot,field,pilot,dt)){
  syncCombat('+10 Prometium   +10 Endurium','LADERAUM');
  audio.play('signal',.36);
 }
 if(field.hold[0]>red)advanceJobs(npc.state,0,field.hold[0]-red);
 if(field.hold[1]>blue)advanceJobs(npc.state,1,field.hold[1]-blue);
 if(field.hold[0]!==red||field.hold[1]!==blue||message||beforeSab!==npc.state.gear.profile.sab||previous.ammo!==npc.state.ammo||pilotShield!==npc.state.pilotShield||beforeHp>npc.state.pilotHull){
  save();syncCombat();
 }
 paint(idle && pilot.x===px && pilot.y===py);
 frame=requestAnimationFrame(tick);
}
function wake(){
 if(frame)return;
 last=performance.now();frame=requestAnimationFrame(tick);
}
canvas.onpointerdown=e=>{
 if(!e.isPrimary||e.button!==0||pointer)return;
 sector.focus({preventScroll:true});
 const box=boxes.at(e.clientX,e.clientY);
 if(box){
  if(!fits(field)){syncCombat('20 freie Plätze benötigt','LADERAUM');return}
  if(loot.target!==box){
   pointer=null;field.target=null;
   pilot.goal=approach(loot,box);wake();
  }
  return;
 }
 const rock=ore.at(e.clientX,e.clientY);
 if(rock){
  if(cargo(field).cargo>=field.limit){syncCombat('Laderaum voll','LADERAUM');return}
  if(field.target!==rock){
   pointer=null;loot.target=null;
   pilot.goal=approach(field,rock);wake();
  }
  return;
 }
 if(npc.select(e.clientX,e.clientY)){audio.play('signal',.20);syncCombat();paint();return}
 canvas.setPointerCapture(e.pointerId);
 pointer={id:e.pointerId,x:e.clientX,y:e.clientY,start:performance.now()};
 steer();wake();
};
canvas.onpointermove=e=>{
 if(!pointer){
  canvas.style.cursor=boxes.at(e.clientX,e.clientY)||ore.hover(e.clientX,e.clientY)?'pointer':'';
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
 audio.movement(0);
 if(field)field.target=null;
 if(loot)loot.target=null;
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
 if(!e.ctrlKey&&!e.metaKey&&!e.altKey&&!e.repeat){
  if(e.key.toLowerCase()==='c')return equipment(npc.state.gear.active?'config1':'config2');
  if(e.key.toLowerCase()==='h')return equipment('hangar');
  if(e.key.toLowerCase()==='l')return equipment('weapon2');
 }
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
let prepared=false;
export function prepareOrion(home){
 if(!prepared){
  sector.dataset.home=home;
  trail=createWake();loot=createLoot();field=createField();field.limit=k2.cargo;
  pilot=spawn();zoom=1;diagnostics=false;
  loadGear(npc.state,home,testing);
  field.hold=npc.state.gear.profile.hold;
  prepared=true;
 }
 return {state:npc.state,hold:cargo(field)};
}
export function openOrion(home,exit){
 prepareOrion(home);
 leaveFlight=exit;throttle=0;
 hud.open(home,exit);
 sector.hidden=false;
 if(!sky.src)sky.src='assets/orion/earth-a01.webp';
 resize();syncCombat();sector.focus();audio.open(home);wake();
}
export function dockOrion(){
 if(sector.hidden)return;
 save();sector.hidden=true;audio.close();halt();npc.clear();hud.close();
 trail=createWake();cached=false;backdrop.width=backdrop.height=1;
}
export function closeOrion(){
 if(!prepared)return;
 dockOrion();save();npc.close();prepared=false;
}
