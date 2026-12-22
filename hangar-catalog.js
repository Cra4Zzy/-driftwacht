import {lf1,credits,available} from './equipment.js?v=4';

// Indices address the 4 × 7 contact sheet cropped from the supplied hangar views.
// A catalog entry grants neither ownership nor permission to buy.
export const ammunition={
 rockets:['R-310','PLT-2026','PLT-2021',null],
 ammo:['LCB-10','MCB-25','MCB-50','UCB-100','SAB-50']
};
const entries=(names,frames=[])=>names.map((name,i)=>name&&({name,frame:frames[i]}));
export const pages={
 Schiffe:entries(['Liberator','Piranha','Nostromo','Vengeance','Bigboy','Goliath','Phoenix','Yamato','Leonov','Defcom'],[22,23,24,25,26,27]),
 Drohnen:entries(['Flax','Iris']),
 Waffen:entries([lf1.name,'MP-1','LF-2','LF-3'],[0,1,2,3]),
 Munition:entries([ammunition.rockets[0],ammunition.ammo[0],ammunition.rockets[1],ammunition.ammo[1],
   ammunition.rockets[2],ammunition.ammo[2],null,ammunition.ammo[3],null,ammunition.ammo[4]],[10,11,12,13,14,15]),
 Generatoren:entries(['G3N-1010','SG3N-A01','G3N-2010','SG3N-A02','G3N-3210','SG3N-B01','G3N-3310','SG3N-A03','G3N-6900','SG3N-B02','G3N-7900'],[4,5,6,7,8,9]),
 Extras:entries(['REP I','REP II','REP III','Fastreload','NC-RRB CPU','Tarnmodul A'],[16,17,18,19,20,21]),
 Booster:[]
};
const views={'LF-1':'lf1-front','G3N-1010':'g3n1010','REP I':'rep1','R-310':'r310'};
const headings={Generatoren:['Antriebe','Schilde'],Munition:['Raketen','Lasermunition']};
const format=n=>n.toLocaleString('de-DE');
function icon(frame){
 if(frame==null)return '<i class="vacant"></i>';
 return '<i class="product" style="background-position:'+((frame%4)*100/3)+'% '+(Math.floor(frame/4)*100/6)+'%"></i>';
}
export function supplyRack(key,title,state){
 const cells=ammunition[key].map((name,i)=>{
  if(!name)return '<span aria-label="Frei"></span>';
  const amount=name==='LCB-10'?state.ammo:0;
  const entry=pages.Munition.find(item=>item?.name===name);
  return '<span title="'+name+' · '+amount+'" aria-label="'+name+' · '+amount+'">'+
   (amount?icon(entry.frame)+'<small>'+format(amount)+'</small>':'')+'</span>';
 });
 return '<section class="rack supplies"><h3>'+title+'</h3><div class="cells" style="--cols:5">'+cells.join('')+'</div></section>';
}
export function shop(section,index,e){
 const list=pages[section],item=list[index],name=item?.name,front=views[name];
 const sale=name===lf1.name,affordable=credits(e)>=lf1.price;
 const cards=list.map((entry,i)=>entry?
  '<button data-do="product'+i+'" aria-pressed="'+(i===index)+'">'+entry.name+icon(entry.frame)+'</button>':'<span></span>');
 while(cards.length<6)cards.push('<span></span>');
 const preview=front?'<img src="assets/hangar/'+front+'.webp" alt="'+name+'">':
  '<strong>'+(name||section)+'</strong>'+(item?.frame!=null?icon(item.frame):'');
 const detail=sale?
  `<b>LF-1 · ${lf1.damage} Schaden pro Schuss</b>
   <button data-do="buy" ${affordable?'':'disabled'}>Kaufen · ${format(lf1.price)} Credits</button>
   <div role="status" class="receipt">${affordable?'Einbau unter Ausrüstung':'Zu wenig Credits'}</div>`:
  item?'<b>'+name+'</b>Vorschau · Noch nicht kaufbar':'Noch keine Artikel verfügbar';
 return `<div class="catalog">
  <div class="shelf"><div>${(headings[section]||[section]).map(c=>'<b>'+c+'</b>').join('')}</div>
   <div class="goods">${cards.join('')}</div>
   <button data-do="page1">Zum Lager${sale?' · '+available(e.gear).filter(m=>m.type==='lf1').length+' LF-1 frei':''}</button>
  </div>
  <div class="scanner">${preview}</div><div class="plate" aria-live="polite">${detail}</div>
 </div>`;
}
