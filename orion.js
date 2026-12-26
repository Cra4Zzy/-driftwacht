import {loadGear,saveGear,hullOf,testing,switchSet,stats,support,credits} from './equipment.js?v=116';
import {sectors,ores,orePrices,jumpSeconds,rocketReload,ships} from './daten.js?v=116';
import {createGates} from './gates.js?v=116';
export {atlas};
import {fittings,loadout} from './fittings.js?v=116';
import {drawSky,resetSkyTexture} from './sky.js?v=116';
import {drawTractor} from './tractor.js?v=116';
import {createWake} from './effects.js?v=116';
import {createLoot,createLootView,dropLoot,approach,fits,tickLoot} from './loot.js?v=116';
import {createField,createOreView,tickField,cargo} from './ore.js?v=116';
import {createStation,protectedAt,atStation,gateAt,sectorOf} from './station.js?v=116';
import {createStreuner} from './streuner.js?v=116';
import {advanceJobs,journal,visit,waypoint,level,sell} from './hangar/profile.js?v=116';
import {loadSwarm,drawSwarm} from './schwarm.js?v=116';
import {rounds,recovered,launch,selectRound,selectRocket,cloak} from './encounter.js?v=116';
import {createDock} from './dock.js?v=116';
import {createHUD} from './hud.js?v=116';
import {pose,tail,drawShip,loadShip,shipPixels} from "./ship.js?v=116";
import {spawn,aim,advance,width,height,unit,viewHeight} from './flight.js?v=116';
import {createStars} from './stars.js?v=116';
import {createSectorAudio,snapshot,combatSounds} from './sector-audio.js?v=116';

const sector=document.getElementById('orion');
const canvas=document.createElement('canvas'), ctx=canvas.getContext('2d',{alpha:false});
const sky=new Image();
let atlas=loadShip(()=>{if(!sector.hidden)paint()});
sector.append(canvas);
const port=createStation(()=>{if(!sector.hidden)paint()});
const gates=createGates(()=>{if(!sector.hidden)paint()});
const npc=createStreuner(),ore=createOreView();
let jump=null,flash=0;
let field,loot,trail;
const boxes=createLootView();
// Settings belong to the browser, not to a pilot.
const options={values:{music:true,effects:true},set(key,on){
 this.values[key]=on;
 try{localStorage.setItem('driftwacht.optionen',JSON.stringify(this.values))}catch{}
 audio.refresh();
}};
try{const saved=JSON.parse(localStorage.getItem('driftwacht.optionen'));for(const k of Object.keys(options.values))if(typeof saved?.[k]==='boolean')options.values[k]=saved[k]}catch{}
const audio=createSectorAudio(options.values);
const dock=createDock(sector,{
 state:()=>({profile:npc.state.gear.profile,credits:credits(npc.state),load:cargo(field)}),
 sell(id){act('sell'+(id===undefined?'':':'+id))},
 go(target){try{localStorage.setItem('driftwacht.ziel',target)}catch{}leaveFlight()}
});
const hud=createHUD(sector,sky,flyTo,act,options);
let throttle=0;
function save(){return saveGear(npc.state,sector.dataset.home)}
let leaveFlight;
// All cockpit controls end here, from the pointer and from the keyboard.
function act(action){
 const [name,id]=action.split(':'),e=npc.state,g=e.gear;
 if(name==='exit')return leaveFlight();
 if(name==='jump')return startJump();
 if(name==='cloak'){sync(cloak(e));return paint()}
 if(name==='repair'){
  if(!support(g).repair)return sync('Kein Reparaturroboter montiert');
  if(e.pilotHull>=hullOf(g).hull)return sync('Die Hülle ist unbeschädigt');
  if(e.attacking||e.mobs.some(m=>m.provoked))return sync('Keine Reparatur im Gefecht');
  pointer=null;pilot.goal=null;loot.target=null;field.target=null;
  sync('Roboter repariert, solange das Schiff steht');return paint();
 }
 if(name==='target'){npc.target();sync();return paint()}
 if(name==='laser')return fire();
 if(name==='rocket'){sync(launch(e,pilot));save();return wake()}
 if(name==='round'){sync(selectRound(e,id));return save()}
 if(name==='arm'){sync(selectRocket(e,id));return save()}
 if(name==='config'){
  const next=id===undefined?1-g.active:+id;
  if(next!==g.active)switchSet(e,next);
  sync('Konfiguration '+(g.active+1)+', Tempo '+stats(g).speed);save();return paint();
 }
 if(name==='hangar'){
  if(!atStation(pilot))return sync('Der Hangar ist nur an der Station erreichbar');
  return leaveFlight();
 }
 if(name==='station'){
  if(!atStation(pilot))return sync('Die Station ist zu weit weg');
  return dock.show();
 }
 if(name==='sell'){
  if(!atStation(pilot))return sync('Erz kannst du nur an der Station verkaufen');
  const before=credits(e);
  g.profile.hold.forEach((n,i)=>{if(orePrices[i]&&(id===undefined||i===+id))sell(g.profile,i,n)});
  const earned=credits(e)-before;
  sync(earned?'Erz verkauft: +'+earned.toLocaleString('de-DE')+' Credits':'Kein Erz zum Verkaufen',true);
  if(earned){audio.play('signal',.4);save()}
 }
}
// Rounds that are not counted by the standard battery.
const elite=()=>{const p=npc.state.gear.profile;return p.sab+p.mcb25+p.mcb50};
const mending=()=>{const e=npc.state;return e.pilotHull<hullOf(e.gear).hull&&!pilot.goal&&!e.attacking&&!e.mobs.some(m=>m.provoked)};
function status(){
 if(npc.state.cloaked)return 'Getarnt';
 const e=npc.state,{hull}=hullOf(e.gear);
 if(e.attacking)return 'Im Gefecht';
 if(atStation(pilot))return e.pilotHull<hull?'Station repariert':'Schutzzone';
 if(protectedAt(pilot))return 'Schutzzone';
 if(e.pilotHull<hull&&support(e.gear).repair&&!pilot.goal&&!e.mobs.some(m=>m.provoked))return 'Roboter repariert';
 return 'Tempo '+stats(e.gear).speed;
}
// Hand the current state to the display. message goes to the log, important ones to the centre too.
function sync(message,important=false){
 const e=npc.state,g=e.gear,p=g.profile,kit=support(g),hull=hullOf(g),now=level(p.xp),load=cargo(field);
 const floor=now>1?10000*2**(now-2):0,next=10000*2**(now-1);
 hud.show({sector:pilot.sector,level:now,progress:(p.xp-floor)/(next-floor),experience:p.xp,honor:p.honor,credits:credits(e),uridium:p.uri,
  ship:hull.name,speed:stats(g).speed,hold:[...field.hold],shield:e.pilotShield,maxShield:stats(g).shield,hull:e.pilotHull,maxHull:hull.hull,maxAmmo:hull.ammo,maxRockets:hull.rockets,cargo:load.cargo,maxCargo:load.limit,
  rounds:{ammo:e.ammo,mcb25:p.mcb25,mcb50:p.mcb50,sab:p.sab},round:p.round,rockets:p.rockets,rocket:p.rocket,reload:e.reload/(e.reloadTime||rocketReload),
  attacking:e.attacking,gate:gateAt(pilot)?.to||'',docked:atStation(pilot),config:g.active,jobs:journal(p),status:status(),
  target:e.selected&&{type:e.selected.type,shield:e.selected.shield,hp:e.selected.hp,distance:Math.hypot(e.selected.x-pilot.x,e.selected.y-pilot.y)},
  repair:kit.repairType,repairing:!!kit.repair&&mending(),cloak:kit.cloak,cloaked:!!e.cloaked,cloakWait:Math.ceil(e.cloakWait||0)});
 hud.log(message,important);
}
function startJump(){
 if(jump)return;
 const gate=gateAt(pilot);
 if(!gate){sync('Kein Sprungtor in Reichweite');return}
 if(npc.state.attacking){sync('Kein Sprung im Kampf');return}
 const need=sectors[gate.to].level;
 if(level(npc.state.gear.profile.xp)<need){sync('Sprung erst ab Level '+need);return}
 pointer=null;loot.target=null;field.target=null;
 pilot.goal={x:gate.x,y:gate.y};
 jump={gate,time:0};
 sync('Sprung nach '+gate.to,true);
 audio.play('boost',.5);
 wake();
}
function enter(id,at){
 pilot.sector=id;pilot.goal=null;
 if(at)Object.assign(pilot,{x:at.x,y:at.y});
 const {hold,limit}=field;
 field=createField(Math.random,npc.state.gear.profile.ship,id);
 Object.assign(field,{hold,limit});
 loot=createLoot();trail=createWake();npc.forget();cached=false;
 sky.src=sectors[id].sky;
}
function fire(){
 sync(npc.attack(pilot));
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
 const globe=drawSky(ctx,sky,w,h,x,y,zoom,pilot.sector);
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
  const {depth,pattern}=layer;
  pattern.setTransform(new DOMMatrix([.5,0,0,.5,-x*depth,-y*depth]));
  ctx.fillStyle=pattern;
  ctx.fillRect(-w/(2*s),-h/(2*s),w/s,h/s);
  layer.twinkle(ctx,t,x*depth,y*depth,w/s,h/s);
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
 if(sectorOf(pilot).station)port.paint(ctx,pilot,w,h,s,dpr);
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
 const visibleGate=gates.draw(ctx,pilot,w,h,s,performance.now(),jump?jump.time/jumpSeconds:0);
 const visibleStation=sectorOf(pilot).station&&port.beacons(ctx,pilot,w,h,s,performance.now());
 const visibleOre=ore.draw(ctx,field,pilot,w,h,s,performance.now());
 const visibleLoot=boxes.draw(ctx,loot,pilot,w,h,s);
 const visibleCourse=npc.draw(ctx,{pilot,w,h,dpr,zoom,scale:s})||visibleStation;
 animated=visibleCourse||visibleOre||visibleLoot||visibleGate||flash>0;
 if(pilot.goal){
  const a=w/2+(pilot.goal.x-x)*s,b=h/2+(pilot.goal.y-y)*s;
  ctx.strokeStyle='#a1def5';ctx.lineWidth=1;
  ctx.beginPath();ctx.arc(a,b,9,0,Math.PI*2);ctx.stroke();
 }
 const pixels=shipPixels(w,h,zoom,dpr);
 const orientation=pose(pilot.heading),{dx,dy}=orientation;
 const hull=npc.state.gear.profile.ship;
 if(hull!=='k2')orientation.spine=0;
 const [nx,ny]=tail(hull,orientation);
 if(trail(ctx,pilot,pilot,w,h,s,pixels/dpr/16,nx-1.6*dx,ny-1.6*dy,performance.now()/1000,throttle>.12&&!!pilot.goal))animated=true;
 if(drawTractor(ctx,field.target?field:loot,pilot,w,h,s,pixels/dpr,orientation,
    field.target?ore:boxes,performance.now(),reduceMotion?.matches))animated=true;
 ctx.save();if(npc.state.cloaked)ctx.globalAlpha=.32;
 if(npc.state.gear.sets[0].drones.some(Boolean)){loadSwarm(wake);if(drawSwarm(ctx,npc.state.gear,pilot.heading,w,h,pixels/dpr))animated=true}
 drawShip(ctx,atlas,pilot,pixels,throttle);
 fittings(ctx,loadout(npc.state.gear),pilot.heading,pixels,atlas);
 ctx.restore();
 gates.over(ctx,pilot,w,h,s,jump?jump.time/jumpSeconds:0);
 npc.drawShots(ctx,w,h,pixels/dpr);
 if(flash>0||jump){
  const power=jump?Math.max(0,(jump.time/jumpSeconds-.55)/.45):flash;
  const g=ctx.createRadialGradient(w/2,h/2,0,w/2,h/2,Math.max(w,h)*.7);
  g.addColorStop(0,'#f2fdff');g.addColorStop(.3,'#79ccff');g.addColorStop(1,'#0b3c86');
  ctx.save();ctx.globalAlpha=Math.min(reduceMotion?.matches?.35:.9,power);ctx.fillStyle=g;ctx.fillRect(0,0,w,h);ctx.restore();
 }
 if(!idle)hud.track(pilot,{mobs:npc.state.mobs,selected:npc.state.selected,waypoint:waypoint(npc.state.gear.profile,pilot.sector)});
 if(diagnostics){
  ctx.fillStyle='#cff';ctx.font='14px monospace';
  ctx.fillText(pilot.sector+'   '+(x/unit).toFixed(2)+' / '+(y/unit).toFixed(2)+'   '+Math.round(zoom*100)+'%',12,h*.5);
 }
 return visibleCourse;
}
function flyTo(target){
 jump=null;
 // One goal and one flight loop for both navigation modes.
 pointer=null;
 loot.target=null;field.target=null;pilot.goal=target;
 wake();
}
function steer(){
 jump=null;
 loot.target=null;field.target=null;
 aim(pilot,pointer.x-w/2,pointer.y-h/2,scale());
}
let shown=0;
function tick(now){
 const idle=!npc.state.attacking&&!pointer&&!pilot.goal&&!jump&&flash<=0;
 // Keep roaming and respawn timers alive even when the viewport is empty.
 // In empty space, run the simulation at 10 Hz instead of repainting every frame.
 if(idle&&!animated&&now-last<99){frame=requestAnimationFrame(tick);return}
 const dt=Math.max(0,Math.min(.1,(now-last)/1000));
 last=now;
 if(pointer && now-pointer.start>=150)steer();
 flash=Math.max(0,flash-dt*1.4);
 const px=pilot.x,py=pilot.y;
 const {speed}=stats(npc.state.gear);
 advance(pilot,dt,speed);
 throttle=dt&&pilot.goal?Math.min(1,Math.hypot(pilot.x-px,pilot.y-py)/(dt*speed)):0;
 audio.movement(throttle);
 const previous=snapshot(npc.state);
 const {attacking, pilotShield, pilotHull}=npc.state;
 const beforeSab=elite(),beforeHp=npc.state.pilotHull;
 const from=pilot.sector;let arrived;
 let message=npc.tick(pilot,dt);
 if(jump&&(jump.time+=dt)>=jumpSeconds){
  const {to}=jump.gate,back=sectors[to].gates.find(g=>g.to===from)||sectors[to].gates[0];
  jump=null;flash=1;
  npc.enter(to);enter(to,back);
  arrived='Willkommen in '+to;audio.play('signal',.5);save();
 }

 dropLoot(loot,previous,npc.state.mobs);
 if(beforeSab>elite())audio.play("laser",.46);
 if(message===recovered){sync('Dein Schiff wurde zerstört und geborgen',true);message='';jump=null;enter(pilot.sector);field.hold.fill(0);audio.play('death',.72);audio.movement(0)}
 else for(const [key,level] of combatSounds(previous,npc.state,pilot))audio.play(key,level);
 const held=[...field.hold];
 const pickup=tickField(field,pilot,dt);
 if(pickup){sync(pickup);if(pickup.startsWith('+1 '))audio.play('signal',.36)}
 for(const text of visit(npc.state,pilot,unit))sync(/^\d+\/\d+$/.test(text)?'Wegpunkt '+text+' erreicht':'Auftrag erledigt: '+text,true);
 if(attacking||message||npc.state.reload||npc.state.cloaked||npc.state.selected||pilotShield!==npc.state.pilotShield||pilotHull!==npc.state.pilotHull)sync(message,/^\+/.test(message||''));
 else if(now-shown>250){shown=now;sync()}
 if(tickLoot(loot,field,pilot,dt)){
  sync(loot.got.map((n,i)=>n?'+'+n+' '+ores[i]:'').filter(Boolean).join('   '));
  audio.play('signal',.36);
 }
 let stowed=false;
 field.hold.forEach((n,i)=>{
  if(n===held[i])return;
  stowed=true;
  if(n>held[i])for(const name of advanceJobs(npc.state,i,n-held[i]))sync('Auftrag erledigt: '+name,true);
 });
 if(stowed||message||beforeSab!==elite()||previous.ammo!==npc.state.ammo||pilotShield!==npc.state.pilotShield||beforeHp>npc.state.pilotHull){
  save();sync();
 }
 if(arrived)sync(arrived,true);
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
  if(!fits(field)){sync('Laderaum voll');return}
  if(loot.target!==box){
   pointer=null;field.target=null;
   pilot.goal=approach(loot,box);wake();
  }
  return;
 }
 const rock=ore.at(e.clientX,e.clientY);
 if(rock){
  if(cargo(field).cargo>=field.limit){sync('Laderaum voll');return}
  if(field.target!==rock){
   pointer=null;loot.target=null;
   pilot.goal=approach(field,rock);wake();
  }
  return;
 }
 if(npc.select(e.clientX,e.clientY)){audio.play('signal',.20);sync();paint();return}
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
 if(e.key==='Escape'&&npc.state.selected){
  e.stopPropagation();npc.clear();sync();paint();return;
 }
 if(e.key==='Escape')return leaveFlight();
 if(hud.keydown(e))return;
 if(e.key==='0')zoom=1;
 else if(e.key.toLowerCase()==='k')diagnostics=!diagnostics;
 else return;
 paint();
};
let prepared=false;
export function prepareOrion(home){
 if(!prepared){
  sector.dataset.home=home;
  trail=createWake();loot=createLoot();jump=null;flash=0;
  pilot=spawn();zoom=1;diagnostics=false;
  loadGear(npc.state,home,testing);
  const {profile}=npc.state.gear;
  field=createField(Math.random,profile.ship,pilot.sector);
  field.hold=profile.hold;
  if(atlas.id!==profile.ship)atlas=loadShip(()=>{if(!sector.hidden)paint()},profile.ship);
  prepared=true;
 }
 return {state:npc.state,hold:cargo(field)};
}
export function openOrion(home,exit){
 prepareOrion(home);
 leaveFlight=exit;throttle=0;
 hud.open();
 sector.hidden=false;
 sky.src=sectors[pilot.sector].sky;
 resize();sync();sector.focus();audio.open(home);wake();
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
