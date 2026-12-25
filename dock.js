import {orePrices} from './daten.js?v=112';
import {chamber,nameplate} from './kammer.js?v=112';
// Station console inside the flight view: ore chambers and ways into the hangar.
const ways=[['Hangar:Ships','Schiffe','liberator'],['Hangar:Weapons','Laser','lf3'],['Hangar:Ammunition','Munition','mcb50'],['Hangar:Engines','Generatoren','engine'],['Hangar:Drones','Drohnen','flax'],['Hangar:Extras','Extras','rep2'],['Lab:Refining','Labor','erz-5'],['Quests:Overview','Aufträge','b-ehre']];
const fmt=n=>Math.round(n).toLocaleString('de-DE');
export const edges='<div class="kante o"></div><div class="kante u"></div><div class="kante l"></div><div class="kante r"></div><button class="zu" data-close aria-label="Schließen">×</button>';
export function dockMarkup({profile,credits,load}){
 const total=profile.hold.reduce((sum,n,i)=>sum+n*orePrices[i],0);
 return edges+nameplate('Station')+'<div class="stand"><section><div class="kammern">'+
  profile.hold.map((n,i)=>orePrices[i]?chamber(i,n):'').join('')+
  '</div><div class="rohr"><i style="transform:scaleX('+Math.min(1,load.cargo/load.limit).toFixed(3)+')"></i><span>Laderaum '+fmt(load.cargo)+' / '+fmt(load.limit)+'</span></div></section><section><div class="wege">'+
  ways.map(([to,name,id])=>'<button data-go="'+to+'"><i style="background-image:url(assets/module/'+id+'.webp?v='+(id.startsWith('erz')?4:3)+')"></i><b>'+name+'</b></button>').join('')+
  '</div><p class="konto">Credits<b>'+fmt(credits)+'</b></p><button class="hebel" data-sell="alle"'+(total?'':' disabled')+'>'+(total?'Alles verkaufen · '+fmt(total)+' C.':'Laderaum leer')+'</button></section></div>';
}
export function createDock(root,{state,sell,go}){
 const dialog=document.createElement('dialog');
 dialog.className='portal-map station';
 dialog.setAttribute('aria-label','Station');
 root.append(dialog);
 const close=()=>{if(dialog.open)dialog.close()};
 // Redrawing replaces the buttons. Keep the keyboard inside the window.
 const draw=()=>{dialog.innerHTML=dockMarkup(state());if(dialog.open)(dialog.querySelector('.hebel:enabled')||dialog.querySelector('[data-close]')).focus({preventScroll:true})};
 dialog.onclose=()=>root.focus({preventScroll:true});
 dialog.onclick=e=>{
  const b=e.target.closest('button');
  if(e.target===dialog||b&&'close' in b.dataset)return close();
  if(!b)return;
  if(b.dataset.sell){sell(b.dataset.sell==='alle'?undefined:b.dataset.sell);return draw()}
  if(b.dataset.go){close();go(b.dataset.go)}
 };
 dialog.onkeydown=e=>{e.stopPropagation();if(e.key==='Escape'||e.key.toLowerCase()==='v'){e.preventDefault();close()}};
 return {show(){draw();dialog.showModal()},close};
}
