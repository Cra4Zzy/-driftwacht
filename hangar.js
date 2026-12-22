import {k2,stats,credits,saveGear} from './equipment.js?v=2';
import {drawShip} from './ship.js?v=6';

const sections=['Übersicht','Ausrüstung','Schiffe','Drohnen','Waffen','Munition','Generatoren','Extras','Booster'];
const main=['Home','Hangar','Handel','Labor','Clan','Credits','Quests','Hilfe'];
const groups={lasers:'Laser',generators:'Generatoren',extras:'Extras',ammo:'Lasermunition',rockets:'Raketen'};
const number=n=>n.toLocaleString('de-DE');
function control(action,label,active=false){
 return '<button type="button" data-do="'+action+'" aria-pressed="'+active+'">'+label+'</button>';
}
function grid(key,slots,cols){
 return '<section class="rack"><h3>'+groups[key]+'</h3><div class="cells" style="--cols:'+cols+'">'+
 slots.map((_,i)=>'<span title="'+groups[key]+' · Platz '+(i+1)+' frei"></span>').join('')+'</div></section>';
}
function storage(){
 return '<div class="storage" aria-label="Lager">'+Object.keys(groups).map(key=>grid(key,Array(key==='rockets'?4:5).fill(null),5)).join('')+'</div>';
}
function equipment(state,drones){
 const g=state.gear,set=g.sets[g.active];
 const tabs='<div class="configs">'+g.sets.map((_,i)=>control('config'+i,'Konfiguration '+(i+1),g.active===i)).join('')+'</div>'+
 '<div class="subtabs">'+control('ship','Raumschiff',!drones)+control('drones','Drohnen',drones)+'</div>';
 const ship=['lasers','generators','extras'].map(key=>grid(key,set[key],8)).join('');
 const berths='<div class="berths">'+set.drones.map((_,i)=>'<div><b>0'+(i+1)+'</b>Frei</div>').join('')+'</div>';
 return tabs+'<div class="layout"><div class="mounted">'+(drones?berths:ship)+'</div>'+storage()+'</div>';
}
function overview(e,hold,home){
 const fit=stats(e.gear);
 const data=[['Hitpoints',e.pilotHull],['Schild',e.pilotShield],['Geschwindigkeit',fit.speed],
 ['Laser',fit.slots.length+' / '+k2.lasers],['Generatoren','0 / '+k2.generators],['Extras','0 / '+k2.extras],
 ['Drohnen','0 / '+k2.drones],['Laderaum',hold.cargo+' / '+number(k2.cargo)],
 ['Lasermunition',e.ammo+' / '+number(k2.ammo)],['Raketen','0 / '+number(k2.rockets)]];
 return '<div class="shipview"><div class="shipname">'+k2.name+'<small>'+home+' · A-01</small></div>'+
 '<canvas width="680" height="580" aria-label="Goliath K2"></canvas>'+
 '<dl>'+data.map(([name,value])=>'<div><dt>'+name+'</dt><dd>'+(typeof value==='number'?number(value):value)+'</dd></div>').join('')+'</dl>'+
 '<div class="rotate">'+control('prev','‹')+control('next','›')+'</div></div>';
}
function emptyShop(page){
 const columns=page==='Generatoren'?['Antriebe','Schilde']:page==='Munition'?['Raketen','Lasermunition']:[page];
 return '<div class="catalog"><div class="shelf"><div>'+columns.map(c=>'<b>'+c+'</b>').join('')+'</div>'+
 '<div class="goods">'+Array(6).fill('<span></span>').join('')+'</div></div><div class="scanner"><strong>'+page+'</strong></div>'+
 '<div class="plate">Noch keine Artikel verfügbar</div></div>';
}
export function createHangar(root,atlas,start,logout){
 let session,home,page,drones,heading;
 root.innerHTML=`
 <div class="chassis">
  <div class="bridge">
   <div class="emblem" role="img" aria-label="Driftwacht"></div>
   <div class="account"></div>
   <button data-do="logout">Logout</button><button data-do="forum">Forum</button>
   <nav aria-label="Hauptnavigation">${main.map((name,i)=>control('main'+i,name)).join('')}</nav>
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
 }
 atlas.preview.addEventListener('load',preview);
 function render(){
  const {state:e,hold}=session;
  const account=[['Heimat',home],['EP',number(e.kills*400)],['Ehre',number(e.kills*2)],
   ['Schiff','Goliath K2'],['Credits',number(credits(e))],['Uridium',number(e.kills)],['Konfig.',e.gear.active+1]];
  root.querySelector('.account').innerHTML=account.map(([key,value])=>'<span>'+key+'<b>'+value+'</b></span>').join('');
  root.querySelectorAll('nav button').forEach(button=>{
   const action=button.dataset.do;
   const active=action==='page'+page||(action==='main1'&&page>=0)||(action==='main0'&&page===-1)||(action==='main7'&&page===-2);
   button.setAttribute('aria-pressed',String(active));
  });
  if(page===1)panel.innerHTML=equipment(e,drones);
  else if(page===0||page===2||page===-1)panel.innerHTML=overview(e,hold,home);
  else if(page===-2)panel.innerHTML='<div class="manual"><h2>Flugsteuerung</h2><p>START öffnet die Karte A-01.</p><p>Klick oder Tippen · Fliegen und Erze sammeln</p><p>C · Konfiguration wechseln</p><p>H · In der Schutzzone zum Hangar</p><p>Esc · Zurück</p></div>';
  else if(page<0)panel.innerHTML='<div class="manual"><h2>'+main[-page-10]+'</h2><p>Dieser Bereich ist noch nicht verfügbar.</p>'+control('main1','Zum Hangar')+'</div>';
  else panel.innerHTML=emptyShop(sections[page]);
  preview();
 }
 root.onclick=event=>{
  const button=event.target.closest('button');
  if(!button||!session)return;
  const action=button.dataset.do;
  if(action==='logout')return logout();
  if(action==='start')return start();
  if(action==='prev'||action==='next'){heading+=(action==='prev'?-1:1)*Math.PI/8;preview();return}
  if(action==='forum'){panel.innerHTML='<div class="manual"><h2>Forum</h2><p>Noch nicht verfügbar.</p>'+control('main1','Zum Hangar')+'</div>';return}
  if(action.startsWith('page')){page=Number(action.slice(4));drones=false}
  if(action.startsWith('main')){
   const i=Number(action.slice(4));
   page=i===0?-1:i===1?1:i===7?-2:-10-i;drones=false;
  }
  if(action.startsWith('config')){
   session.state.gear.active=Number(action.slice(-1));
   saveGear(session.state,session.home);
  }
  if(action==='drones'||action==='ship')drones=action==='drones';
  render();
  root.querySelector('[data-do="'+action+'"]')?.focus({preventScroll:true});
 };
 return {
  show(key,model){
   session={...model,home:key};home={erde:'Erde',mars:'Mars',venus:'Venus'}[key];
   page=1;drones=false;heading=-Math.PI/8;
   root.hidden=false;resize();render();root.scrollTop=0;root.focus({preventScroll:true});
  },
  hide(){root.hidden=true;session=null;panel.replaceChildren()}
 };
}
