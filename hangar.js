import {chart,plot,routes} from './star-chart.js';
import {width,height,unit,clamp} from './flight.js?v=9';
import {pages,shop,supplyRack} from './hangar-catalog.js';
import {fittings} from './fittings.js?v=4';
import {k2,lf1,buyLF1,stats,credits,saveGear,move,available,switchSet,clearSet} from './equipment.js?v=4';
import {drawShip} from './ship.js?v=7';

const sections=['Übersicht','Ausrüstung','Schiffe','Drohnen','Waffen','Munition','Generatoren','Extras','Booster'];
const main=['Home','Hangar','Handel','Labor','Clan','Credits','Quests','Hilfe'];
const groups={lasers:'Laser',generators:'Generatoren',extras:'Extras',ammo:'Lasermunition',rockets:'Raketen'};
const number=n=>n.toLocaleString('de-DE');
function control(action,label,active=false){
 return '<button type="button" data-do="'+action+'" aria-pressed="'+active+'">'+label+'</button>';
}
function cell(key,i,item,store=false){
 const address=store?(item?'store:'+item.id:'store'):key+':'+i;
 const name=item?item.name+' · '+item.label:(groups[key]||'Drohne')+' · Platz '+(i+1)+' frei';
 return '<button class="socket '+(item?.type||'')+'" data-slot="'+address+'" draggable="'+!!item+'" title="'+name+'" aria-label="'+(store?'Lager · ':'')+name+'">'+
 (item?'<i></i><small>'+({lf1:'LF-1',engine:'+10',shield:'10K',repair:'REP'})[item.type]+'</small>':'')+'</button>';
}
function grid(key,slots,cols,store=false){
 return '<section class="rack"><h3>'+groups[key]+'</h3><div class="cells" style="--cols:'+cols+'">'+
 slots.map((item,i)=>cell(key,i,item,store)).join('')+'</div></section>';
}
function storage(state){
 const g=state.gear;
 const stock=available(g);
 return '<div class="storage" aria-label="Lager">'+Object.keys(groups).map(key=>{
  if(key==='ammo'||key==='rockets')return supplyRack(key,groups[key],state);
  const items=stock.filter(i=>i.group===key);
  while(items.length<5)items.push(null);
  return grid(key,items,5,true);
 }).join('')+'</div>';
}
function equipment(state,drones){
 const g=state.gear,set=g.sets[g.active],fit=stats(g);
 const tabs='<div class="configs">'+g.sets.map((_,i)=>control('config'+i,'Konfiguration '+(i+1),g.active===i)).join('')+
 control('empty','Ausbauen')+'</div>'+
 '<div class="subtabs">'+control('ship','Raumschiff',!drones)+control('drones','Drohnen',drones)+'</div>';
 const ship=['lasers','generators','extras'].map(key=>grid(key,set[key],8)).join('');
 const berths='<div class="berths">'+set.drones.map((bay,i)=>'<div><b>0'+(i+1)+'</b>'+
 (bay?bay.map((item,j)=>cell('bay'+i,j,item)).join(''):'Frei')+'</div>').join('')+'</div>';
 const details='<div class="fitline">'+(g.test?'TEST · ':'')+'Tempo '+fit.speed+' · Schild '+number(state.pilotShield)+' / '+number(fit.shield)+'</div>';
 return tabs+'<div class="layout"><div class="mounted">'+(drones?berths:ship)+details+
 '<div class="feedback" role="status">Klick zum Ein- oder Ausbau · Ziehen zum Verschieben</div></div>'+storage(state)+'</div>';
}
function overview(e,hold,home){
 const fit=stats(e.gear),count=key=>e.gear.sets[e.gear.active][key].filter(Boolean).length;
 const data=[['Hitpoints',e.pilotHull],['Schild',e.pilotShield],['Geschwindigkeit',fit.speed],
 ['Laser',fit.slots.length+' / '+k2.lasers],['Generatoren',count('generators')+' / '+k2.generators],['Extras',count('extras')+' / '+k2.extras],
 ['Drohnen',count('drones')+' / '+k2.drones],['Laderaum',hold.cargo+' / '+number(k2.cargo)],
 ['Lasermunition',e.ammo+' / '+number(k2.ammo)],['Raketen','0 / '+number(k2.rockets)]];
 return '<div class="shipview"><div class="shipname">'+k2.name+'<small>'+home+' · A-01</small></div>'+
 '<canvas width="680" height="580" aria-label="Goliath K2"></canvas>'+
 '<dl>'+data.map(([name,value])=>'<div><dt>'+name+'</dt><dd>'+(typeof value==='number'?number(value):value)+'</dd></div>').join('')+'</dl>'+
 '<div class="rotate">'+control('prev','‹')+control('next','›')+'</div></div>';
}
export function createHangar(root,atlas,start,logout){
 let mode=1,sector="2-1",gate=0,course=null;
 let session,home,page,drones,heading,product=0;
 root.innerHTML=`
 <div class="chassis">
  <div class="bridge">
   <div class="emblem" role="img" aria-label="Driftwacht"></div>
   <div class="account"></div>
   <button data-do="logout">Logout</button><button data-do="forum">Forum</button>
   <nav aria-label="Hauptnavigation">${main.map((name,i)=>control('main'+i,name)).join('')}</nav>
   <button data-do="chart1">Sternenkarte</button><button data-do="chart2">Galaxy Gates</button>
   <button data-do="start">Start</button>
  </div>
  <div class="console">
   <nav aria-label="Hangarmenü">${sections.map((name,i)=>control('page'+i,name)).join('')}</nav>
   <div class="panel"></div>
  </div>
 </div>`;
 const chassis=root.querySelector('.chassis'),panel=root.querySelector('.panel');
 function resize(){
  if(root.hidden)return;
  const scale=Math.min(1.7,root.clientWidth/869,Math.max(.82,(root.clientHeight-12)/670));
  chassis.style.zoom=root.clientWidth<720?'1':String(scale);
 }
 new ResizeObserver(resize).observe(root);
 function preview(){
  const canvas=panel.querySelector('canvas');
  if(!canvas)return;
  const ctx=canvas.getContext('2d');
  ctx.clearRect(0,0,canvas.width,canvas.height);
  drawShip(ctx,atlas,{heading},690);
  fittings(ctx,session.state.gear,heading,690,atlas.barrels);
 }
 atlas.preview.addEventListener('load',preview);
 atlas.barrels.addEventListener("load",preview);
 function render(){
  target=null;dragging=null;
  const {state:e,hold}=session;
  const account=[['Heimat',home],['EP',number(e.kills*400)],['Ehre',number(e.kills*2)],
   ['Schiff','Goliath K2'],['Credits',number(credits(e))],['Uridium',number(e.kills)],['Konfig.',e.gear.active+1]];
  root.querySelector('.account').innerHTML=account.map(([key,value])=>'<span>'+key+'<b>'+value+'</b></span>').join('');
  root.querySelectorAll('nav button').forEach(button=>{
   const action=button.dataset.do;
   const active=action==='page'+page||(action==='main1'&&page>=0)||(action==='main0'&&page===-1)||(action==='main7'&&page===-2);
   button.setAttribute('aria-pressed',String(active));
  });
  root.querySelectorAll('.bridge [data-do^="chart"]').forEach(b=>b.setAttribute('aria-pressed',String(page===-3&&b.dataset.do==='chart'+mode)));
  if(page===-3)panel.innerHTML=chart(mode,sector,gate,session.pilot,course);
  else if(page===1)panel.innerHTML=equipment(e,drones);
  else if(page===0||page===-1)panel.innerHTML=overview(e,hold,home);
  else if(page===-2)panel.innerHTML='<div class="manual"><h2>Flugsteuerung</h2><p>START öffnet die Karte A-01.</p><p>Klick oder Tippen · Fliegen und Erze sammeln</p><p>C · Konfiguration wechseln</p><p>H · In der Schutzzone zum Hangar</p><p>Esc · Zurück</p></div>';
  else if(page<0)panel.innerHTML='<div class="manual"><h2>'+main[-page-10]+'</h2><p>Dieser Bereich ist noch nicht verfügbar.</p>'+control('main1','Zum Hangar')+'</div>';
  else panel.innerHTML=shop(sections[page],product,e);
  preview();
 }
 let dragging=null,target=null;
 function message(text){
  const line=panel.querySelector('.feedback');
  if(line)line.textContent=text;
 }
 function changed(text){
  const scroll=panel.querySelector('.storage')?.scrollTop||0;
  render();
  panel.querySelector('.storage').scrollTop=scroll;
  message(saveGear(session.state,session.home)?text:'Speichern im Browser fehlgeschlagen');
 }
 function place(from,to){
  const state=session.state;
  if(!move(state,from,to)){
   message('Platz ungeeignet oder Modul bereits verbaut');return;
  }
  changed(to==='store'?'Modul im Lager':'Ausrüstung aktualisiert');
 }
 panel.ondragstart=event=>{
  dragging=event.target.closest('[data-slot]')?.dataset.slot;
  if(!dragging)return;
  event.dataTransfer.setData('text/plain',dragging);
  event.dataTransfer.effectAllowed='move';
 };
 panel.ondragover=event=>{
  if(!dragging)return;
  event.preventDefault();
  panel.querySelector('.aim')?.classList.remove('aim');
  event.target.closest('[data-slot]')?.classList.add('aim');
 };
 panel.ondragend=()=>{dragging=null;panel.querySelector('.aim')?.classList.remove('aim')};
 panel.ondrop=event=>{
  if(!dragging)return;
  event.preventDefault();
  const addr=event.target.closest('.supplies')?null:event.target.closest('.storage')?'store':event.target.closest('[data-slot]')?.dataset.slot;
  const from=dragging;panel.ondragend();
  if(addr&&addr!==from)place(from,addr);
 };
 function tap(button){
  const addr=button.dataset.slot,g=session.state.gear;
  if(addr==='store'){message('Lagerplatz frei');return}
  if(!button.draggable){
   panel.querySelector('.selected')?.classList.remove('selected');
   target=addr;button.classList.add('selected');
   message('Jetzt ein passendes Modul wählen');return;
  }
  if(target){const to=target;target=null;panel.querySelector('.selected')?.classList.remove('selected');place(addr,to);return}
  if(!addr.startsWith('store:'))return place(addr,'store');
  const item=g.inventory[Number(addr.split(':')[1])];
  if(drones&&item.speed){message('Antriebe gehören ins Raumschiff');return}
  const dest=[...panel.querySelectorAll('.mounted .socket[draggable=false]')].find(el=>
   drones||el.dataset.slot.startsWith(item.group+':'));
  if(dest)place(addr,dest.dataset.slot);
  else message('Kein passender Platz frei');
 }
 function updateChart(action){
  page=-3;render();
  panel.querySelector('[data-do="'+action+'"]')?.focus({preventScroll:true});
 }
 panel.onkeydown=event=>{
  if(event.target.dataset.do!=='plot')return;
  const direction={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0]}[event.key];
  if(!direction)return;
  event.preventDefault();event.stopPropagation();
  const p=course||session.pilot,step=unit*(event.shiftKey?10:1);
  course={x:clamp(p.x+step*direction[0],width),y:clamp(p.y+step*direction[1],height)};
  updateChart('plot');
 };
 root.onclick=event=>{
  const button=event.target.closest('button');
  if(!button||!session)return;
  if(button.dataset.slot)return tap(button);
  const action=button.dataset.do;
  if(action.startsWith('chart')){mode=Number(action.slice(-1));return updateChart(action)}
  if(action.startsWith('sector')&&routes[action.slice(6)]){sector=action.slice(6);return updateChart(action)}
  if(action.startsWith('gate')){gate=Number(action.slice(-1));return updateChart(action)}
  if(action==='plot'||action==='reset'){
   course=action==='reset'?null:plot(button.getBoundingClientRect(),event,course||session.pilot);
   return updateChart('plot');
  }
  if(action==='launch'&&course)return start(course);
  if(action.startsWith('product')){
   const index=Number(action.slice(7));
   if(!pages[sections[page]]?.[index])return;
   const scroll=panel.querySelector('.goods').scrollTop;
   product=index;render();
   panel.querySelector('.goods').scrollTop=scroll;
   panel.querySelector('[data-do="'+action+'"]').focus({preventScroll:true});return;
  }
  if(action==='buy'&&page===4&&pages.Waffen[product]?.name===lf1.name){
   const receipt=buyLF1(session.state,session.home);
   render();panel.querySelector('.receipt').textContent=receipt;return;
  }
  if(action==='empty'){clearSet(session.state);return changed('Aktive Konfiguration geleert')}
  if(action==='logout')return logout();
  if(action==='start')return start();
  if(action==='prev'||action==='next'){heading+=(action==='prev'?-1:1)*Math.PI/8;preview();return}
  if(action==='forum'){panel.innerHTML='<div class="manual"><h2>Forum</h2><p>Noch nicht verfügbar.</p>'+control('main1','Zum Hangar')+'</div>';return}
  if(action.startsWith('page')){product=0;page=Number(action.slice(4));drones=false}
  if(action.startsWith('main')){
   const i=Number(action.slice(4));
   page=i===0?-1:i===1?1:i===7?-2:-10-i;drones=false;
  }
  if(action.startsWith('config')){
   switchSet(session.state,Number(action.slice(-1)));
   changed('Konfiguration '+(session.state.gear.active+1)+' aktiv');return;
  }
  if(action==='drones'||action==='ship')drones=action==='drones';
  render();
  root.querySelector('[data-do="'+action+'"]')?.focus({preventScroll:true});
 };
 return {
  show(key,model){
   session={...model,home:key};home={erde:'Erde',mars:'Mars',venus:'Venus'}[key];
   // No ammunition shop yet. Ensure even a full K2 can fire after docking.
   if(session.state.ammo<k2.lasers){session.state.ammo=1000;saveGear(session.state,key)}
   course=null;sector=({erde:'2-1',mars:'1-1',venus:'3-1'})[key];gate=0;
   page=1;drones=false;heading=-Math.PI/8;
   root.hidden=false;resize();render();root.scrollTop=0;root.focus({preventScroll:true});
  },
  hide(){root.hidden=true;session=null;panel.replaceChildren()}
 };
}
