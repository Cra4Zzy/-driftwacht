import {rank,minerals} from './progression.js';

const offers=[
 ['laser',1,900],['laser',2,2400],['laser',3,3600],
 ['laser',4,6800],['laser',5,10500],['shield',1,950],
 ['shield',2,2600],['ammo',500,180],['rockets',20,360]
];
const el=id=>document.getElementById(id);
const fmt=n=>n.toLocaleString('de-DE');
export function market(player,stock,items,persist,inventory,hold,refreshCargo){
 let selected=0;
 function product(index){
  const [type,n,cost]=offers[index];
  const item=items[type]?.[n];
  const name=item?item.name:type==='ammo'?'Laserzellen':'Raketen';
  const power=item?(item.damage?fmt(item.damage)+' Schaden pro Salve':fmt(item.capacity)+' Schildpunkte'):fmt(n)+' Stück';
  const conditions=[];
  if(item&&stock[type][n]>=2)conditions.push('Lager voll');
  if(item?.level&&rank(player.xp).level<item.level)conditions.push('Ab Stufe '+item.level);
  if(item?.units&&hold()[item.ore]<item.units)conditions.push('Es fehlen '+(item.units-hold()[item.ore])+' '+minerals[item.ore]);
  if(player.credits<cost)conditions.push(fmt(cost-player.credits)+' CR fehlen');
  return {type,n,cost,item,name,power,conditions};
 }
 function inspect(index){
  selected=index;
  const {name,power,cost,item,conditions}=product(index);
  const buttons=el('shop').children;
  for(let i=0;i<buttons.length;i++)buttons[i].setAttribute('aria-pressed',String(i===index));
  el('productPic').src=buttons[index].querySelector('img').src;
  el('productName').textContent=name;
  el('productInfo').textContent=[power,...conditions].join('\n');
  el('productCost').textContent=fmt(cost)+' CR'+(item?.units?' + '+item.units+' '+minerals[item.ore]:'');
  el('buy').disabled=conditions.length>0;
 }
 function draw(){
  el('wallet').textContent=fmt(player.credits)+' CR';
  const pilot=rank(player.xp);
  el('pilotRank').textContent='Stufe '+pilot.level;
  el('pilotXP').textContent=fmt(player.xp)+' XP'+(pilot.next?' / '+fmt(pilot.next):' · Max.');
  const shop=el('shop');
  shop.replaceChildren();
  offers.forEach((offer,index)=>{
   const {type,n,item,name,cost}=product(index);
   const button=document.createElement('button');
   button.innerHTML='<b>'+name+'</b><img alt="" src="assets/'+type+(item?n:'')+'.png"><strong>'+fmt(cost)+' CR</strong>';
   if(item?.level){
    const tag=document.createElement('small');tag.textContent='Lv. '+item.level;button.append(tag);
   }
   button.onclick=()=>{inspect(index);el('eqMessage').textContent=''};
   shop.append(button);
  });
  inspect(selected);
 }
 el('buy').onclick=()=>{
  const {item,cost,type,n,name,conditions}=product(selected);
  if(conditions.length)return;
  if(item?.units)hold()[item.ore]-=item.units;
  player.credits-=cost;
  if(item)stock[type][n]++;else player[type]+=n;
  inventory();refreshCargo();persist();draw();
  el('eqMessage').textContent=name+' gekauft.';
 };
 return draw;
}
