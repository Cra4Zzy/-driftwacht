import {rank,minerals} from './progression.js';
import {items} from './equipment.js';
import {stock} from './hangar.js';

export const offers=[
 ['laser',0,320],['laser',1,900],['laser',2,2400],['laser',3,3600],
 ['laser',4,6800],['laser',5,10500],['shield',1,950],
 ['shield',2,2600],['ammo',500,180],['rockets',20,360]
];
export function product(index,player,cargo){
 const [type,n,cost]=offers[index];
 const item=items[type]?.[n];
 const name=item?item.name:type==='ammo'?'Laserzellen':'Raketen';
 const conditions=[];
 if(item&&stock[type][n]>=2)conditions.push('Lager voll');
 if(item?.level&&rank(player.xp).level<item.level)conditions.push('Ab Stufe '+item.level);
 if(item?.units&&cargo[item.ore]<item.units)conditions.push('Fehlen im Schiff · '+(item.units-cargo[item.ore])+' '+minerals[item.ore]);
 if(player.credits<cost)conditions.push((cost-player.credits)+' CR fehlen');
 return {type,n,cost,item,name,conditions};
}
export function purchase(index,player,cargo){
 const {type,n,cost,item,name,conditions}=product(index,player,cargo);
 if(conditions.length)return conditions[0];
 if(item?.units)cargo[item.ore]-=item.units;
 player.credits-=cost;
 if(item)stock[type][n]++;else player[type]+=n;
 return name+' gekauft';
}
