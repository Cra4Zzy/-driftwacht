import {ores,orePrices} from './daten.js?v=119';
// Ore chamber of the station console and the ore exchange. The steel is a picture, everything readable lies on top.
const fmt=n=>Math.round(n).toLocaleString('de-DE');
export const glow=['#ff3a12','#1f86ff','#ffc21f','#ff2f8a','#19e07a','#ff9a12','#aebcff'];
export function chamber(i,amount){
 const price=orePrices[i];
 return '<div class="kammer'+(amount?' voll':'')+'" style="--erz:'+glow[i]+'"><i style="background-image:url(assets/module/hoehle-'+i+'.webp?v=1)"></i><em>'+fmt(amount)+'</em><b>'+ores[i]+'</b><small>'+(price?fmt(price)+' C.':'')+'</small>'+
  (price?'<button class="taste" data-sell="'+i+'"'+(amount?'':' disabled')+' aria-label="'+ores[i]+' verkaufen">'+(amount?'+'+fmt(amount*price):'Leer')+'</button>':'<span>Fürs Labor</span>')+'</div>';
}
export const nameplate=name=>'<div class="schild"><b>'+name+'</b></div>';
