import {quantity,rounds} from './rounds.js';
import {jobs} from './contracts.js';
import {minerals} from './progression.js';
import {icon as dockIcon,url} from './art.js';
import {testFlight} from './hangar.js';
const hudKey=testFlight?'se-hud-test-0919':'se-hud-0919';
let cargoSlots;
export function initHud(){
const $=id=>document.getElementById(id);
const icons={ship:'M12 2 21 20 12 16 3 20Z M12 2V16',radar:'M12 2a10 10 0 1 0 0 20 10 10 0 1 0 0-20 M12 12 19 5 M12 7v10 M7 12h10',target:'M3 9V3h6 M15 3h6v6 M21 15v6h-6 M9 21H3v-6 M12 8v8 M8 12h8',hangar:'M2 9 12 2 22 9v13H2Z M6 22V12h12v10 M6 16h12',laser:'M3 19 16 6l3 3L6 22Z M14 4l6-2 2 2-2 6',rocket:'M8 16 6 22l6-3 M8 16 3 15l3-6 4-1 M8 16l8-2 5-11-11 5Z M15 9l2-2',repair:'M9 3h6v6h6v6h-6v6H9v-6H3V9h6Z',jump:'M5 3h14v18H5Z M9 7l6 5-6 5',reset:'M4 10a8 8 0 1 1 2 8 M4 3v7h7',debug:'M4 4h16v16H4Z M7 8l4 4-4 4 M13 16h4',log:'M4 3h16v18H4Z M7 7h10 M7 11h10 M7 15h7',layout:'M3 3h18v18H3Z M3 9h18 M10 9v12'};
function icon(k){return `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${icons[k]}" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/></svg>`}
let saved={};try{saved=JSON.parse(localStorage.getItem(hudKey))||{}}catch{}const windows={};let z=12;function save(){try{localStorage.setItem(hudKey,JSON.stringify(Object.fromEntries(Object.entries(windows).map(([k,w])=>[k,{left:w.dataset.x,top:w.dataset.y,hidden:w.hidden,collapsed:w.classList.contains('collapsed')}]))))}catch{}}
function panel(k,el,title){const w=document.createElement('section');w.className='hud-window';w.dataset.window=k;const head=document.createElement('div');head.className='hud-title';head.innerHTML=icon(k)+`<span>${title}</span><button aria-label="Minimieren">−</button><button aria-label="Schließen">×</button>`;const body=document.createElement('div');body.className='hud-body';el.before(w);w.append(head,body);body.append(el);windows[k]=w;const [min,close]=head.querySelectorAll('button');min.onclick=()=>{w.classList.toggle('collapsed');clamp();save()};close.onclick=()=>{w.hidden=true;save()};w.addEventListener('pointerdown',()=>w.style.zIndex=++z);head.addEventListener('pointerdown',e=>{if(e.button!==0||e.target.closest('button'))return;const r=w.getBoundingClientRect(),dx=e.clientX-r.left,dy=e.clientY-r.top;head.setPointerCapture(e.pointerId);const move=e=>position(w,e.clientX-dx,e.clientY-dy,true);head.addEventListener('pointermove',move);head.addEventListener('lostpointercapture',()=>{head.removeEventListener('pointermove',move);save()},{once:true})});if(k==='ship'||(k==='log'&&innerWidth<830))w.hidden=true;const s=saved[k];if(s){if(s.left&&s.top){w.dataset.x=s.left;w.dataset.y=s.top}w.hidden=!!s.hidden;w.classList.toggle('collapsed',!!s.collapsed)}return w}
document.body.append($('targetstats'),$('combatlog'));panel('ship',document.querySelector('.ship'),'Schiff');panel('radar',document.querySelector('.radar'),'Minikarte');panel('target',$('targetstats'),'Ziel');panel('log',$('combatlog'),'Bordfunk · Logbuch');
const bar=document.createElement('nav');bar.id='hudnav';document.body.append(bar);function button(k,title,fn){const b=document.createElement('button');b.innerHTML=icon(k);b.title=title;b.setAttribute('aria-label',title);b.onclick=fn;b.dataset.tool=k;bar.append(b)}for(const [k,title] of [['ship','Schiffsstatus'],['radar','Minimap'],['target','Zielstatus'],['log','Kampfprotokoll']])button(k,title,()=>{windows[k].hidden=!windows[k].hidden;bar.querySelector('[data-tool='+k+']')?.setAttribute('aria-pressed',String(!windows[k].hidden));clamp();save()});button('hangar','Hangar [E]',()=>$('equipToggle').click());button('reset','Kamera zurücksetzen [R]',()=>$('reset').click());button('debug','Debug [F2]',()=>$('debug').click());button('layout','HUD zurücksetzen',()=>{for(const w of Object.values(windows)){w.removeAttribute('style');delete w.dataset.x;delete w.dataset.y;w.hidden=false;w.classList.remove('collapsed')}save()});
const actions=document.querySelector('.actions');
const contents=$('economy');
const strip=document.createElement('div');
strip.id='flightModes';
strip.innerHTML='<button id="jobsKey" title="Aufträge [Q]"></button><button id="laserMode" title="Laserzellen wechseln"></button><button id="rocketMode" title="Raketentyp wechseln"></button>';
$('combat').append(strip);
function slotButton(id,k,key,title,art,row){
 const created=!['laser','rocket','repair','jump'].includes(id);
 const b=created?document.createElement('button'):$(id);
 const slot=document.createElement('div');
 if(created)b.id=id;
 const label=title+(key?' ['+key+']':'');
 b.setAttribute('aria-label',label);
 slot.className='hud-slot';
 slot.dataset.label=({laser:'Laser',rocket:'Rakete',repair:'Rep.Bot',botKey:'Drohnen',dockKey:'Hangar',shopKey:'Waffen',mapKey:'Karte',jump:'Sprung'})[id]||'';slot.title=label;
 slot.innerHTML=(art?'<img id="'+id+'Art" alt="" src="'+url(['ore0','ore1','ore2','ore4'].includes(art)?'studio/'+art+'.webp':art==='ore3'?'foundry/salvage.webp':art==='repair0'||art==='rockets'?'foundry/'+art+'.webp':art+'.png')+'">':icons[k]?icon(k):dockIcon(k))+
  (key?'<kbd>'+key+'</kbd>':'')+'<span id="'+id+'Count"></span>';
 slot.append(b);row.append(slot);return slot;
}
for(const [id,k,key,title,art] of [
 ['laser','laser','1','Laser','laser0'],['rocket','rocket','2','Rakete','rockets'],
 ['repair','repair','3','Reparaturroboter','repair0'],['botKey','drones','D','Drohnen','bot1'],
 ['dockKey','berth','E','Ausrüstung','kestrel'],['shopKey','outlet','W','Waffenshop','ammo'],
 ['mapKey','chart','M','Sternenkarte'],['jump','jump','J','Portalsprung']
])slotButton(id,k,key,title,art,actions);
cargoSlots=minerals.map((name,i)=>{
 const slot=slotButton('hold'+i,'','',name+' handeln','ore'+i,contents);
 slot.hidden=true;
 return slot;
});
slotButton('cargoKey','trade','F','Fracht & Veredelung',null,contents);
function position(w,x,y,drag=false){
 const edge=Math.max(bar.getBoundingClientRect().bottom,$('bridge').getBoundingClientRect().bottom+40)+4;
 w.style.left=Math.max(0,Math.min(innerWidth-w.offsetWidth,x))+'px';
 w.style.top=Math.max(edge,Math.min(innerHeight-w.offsetHeight,y))+'px';
 w.style.right=w.style.bottom='auto';
 if(drag){w.dataset.x=w.style.left;w.dataset.y=w.style.top}
}
function clamp(){
 for(const w of Object.values(windows)){
  if(w.hidden||!w.dataset.x)continue;
  position(w,parseFloat(w.dataset.x),parseFloat(w.dataset.y));
 }
}
window.addEventListener('resize',clamp);clamp();
}

const get=id=>document.getElementById(id);
function write(id,value){
 const el=get(id),label=String(value);
 if(el.textContent!==label)el.textContent=label;
}
let lastRole,lastRepair,lastRocket;
export function flightHud(player,refinery,rocketCD,repairCD){
 const l=player.journal,i=l.active,j=jobs[i],m=player.mag;
 write('jobsKey',!j?'[Q] Aufträge':l.counts[i]>=j.goal?'[Q] Belohnung abholen':'[Q] '+(j.map!=null?j.title.split(' · ')[0]+' ':'')+j.text+' · '+l.counts[i]+'/'+j.goal);
 write('laserMode','Laser '+rounds[m.laser].label);
 write('rocketMode',rounds[m.rocket].label);
 write('laserCount',quantity(player,m.laser));
 write('headerAmmo',quantity(player,m.laser));write('headerRockets',quantity(player,m.rocket));write('headerFreight',refinery.total()+' / '+player.cargoLimit);
 if(lastRepair!==player.repairTier){lastRepair=player.repairTier;get('repairArt').src=url('foundry/repair'+lastRepair+'.webp')}
 if(lastRocket!==m.rocket){lastRocket=m.rocket;get('rocketArt').src=url('foundry/'+lastRocket+'.webp')}
 write('rocketCount',rocketCD>0?rocketCD.toFixed(1)+'s':quantity(player,m.rocket));
 write('repairCount',repairCD>0?Math.ceil(repairCD)+'s':'');
 write('botKeyCount',player.loadout.drones);
 if(player.role!==lastRole){
  get('botKeyArt').src=url('bot'+(player.role<0?1:player.role)+'.png');
  lastRole=player.role;
 }
 refinery.cargo.forEach((v,i)=>{
  if(cargoSlots[i].hidden!==(v===0))cargoSlots[i].hidden=v===0;
  if(v)write('hold'+i+'Count',v);
 });
 write('cargoKeyCount',refinery.total()+'/'+player.cargoLimit);
}

// Screen overlays track the projection, including camera lag and wheel zoom.
export function oreHud(d,progress,project,ship,scale,full){
 const aim=get('oreAim'),beam=get('tractor');
 aim.hidden=!d;beam.hidden=!d||!progress;
 if(!d)return;
 const [x,y]=project(d.root.position);
 const radius=Math.max(16,scale*2.85);aim.style.setProperty('--grab',progress||0);
 aim.style.left=x+'px';aim.style.top=y+'px';
 aim.style.width=aim.style.height=radius*2+'px';
 aim.dataset.state=progress?'collect':progress===0?'course':'hover';
 const name=d.i===3?'Schrottbehälter':minerals[d.i];
 write('oreName',full?'Frachtraum voll':progress?name+' · '+Math.floor(progress*100)+' %':progress===0?'Anflug · '+name:name+' · Einsammeln');
 get('oreFill').style.width=(progress||0)*100+'%';
 if(progress){
  const [u,v]=project(ship);
  beam.style.left=x+'px';beam.style.top=y+'px';
  beam.style.width=Math.hypot(u-x,v-y)+'px';
  beam.style.transform='rotate('+Math.atan2(v-y,u-x)+'rad)';
 }
}
