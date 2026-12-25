import {ores,orePrices} from './daten.js?v=111';
// Station window inside the flight view: ore counter and ways into the hangar.
const ways=[['Hangar:Ships','Schiffe','liberator'],['Hangar:Weapons','Laser','lf3'],['Hangar:Ammunition','Munition','mcb50'],['Hangar:Engines','Generatoren','engine'],['Hangar:Drones','Drohnen','flax'],['Hangar:Extras','Extras','rep2'],['Lab:Refining','Labor','erz-5'],['Quests:Overview','Aufträge','b-ehre']];
const fmt=n=>Math.round(n).toLocaleString('de-DE');
export function dockMarkup({profile,credits,load}){
 const total=profile.hold.reduce((sum,n,i)=>sum+n*orePrices[i],0);
 return '<header>Station<button data-close aria-label="Schließen">×</button></header><div class="stand"><section><h3>Erzankauf</h3>'+
  ores.map((name,i)=>orePrices[i]?'<div class="erz"><img src="assets/module/erz-'+i+'.webp?v=3" alt=""><b>'+name+'</b><span>'+fmt(profile.hold[i])+' × '+fmt(orePrices[i])+'</span><button data-sell="'+i+'"'+(profile.hold[i]?'':' disabled')+'>'+(profile.hold[i]?'+'+fmt(profile.hold[i]*orePrices[i]):'Verkaufen')+'</button></div>':'').join('')+
  '<p><span>Laderaum '+fmt(load.cargo)+' / '+fmt(load.limit)+'</span><span>Credits '+fmt(credits)+'</span></p><button class="alles" data-sell="alle"'+(total?'':' disabled')+'>Alles verkaufen'+(total?' · '+fmt(total)+' Credits':'')+'</button></section><section><h3>Zum Hangar</h3><div class="wege">'+
  ways.map(([to,name,id])=>'<button data-go="'+to+'"><img src="assets/module/'+id+'.webp?v=3" alt="">'+name+'</button>').join('')+'</div></section></div>';
}
export function createDock(root,{state,sell,go}){
 const dialog=document.createElement('dialog');
 dialog.className='portal-map station';
 dialog.setAttribute('aria-label','Station');
 root.append(dialog);
 const close=()=>{if(dialog.open)dialog.close()};
 // Redrawing replaces the buttons. Keep the keyboard inside the window.
 const draw=()=>{dialog.innerHTML=dockMarkup(state());if(dialog.open)(dialog.querySelector('.alles:enabled')||dialog.querySelector('[data-close]')).focus({preventScroll:true})};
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
