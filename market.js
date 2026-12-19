import {rank,minerals} from './progression.js';
import {items,repairBots,drones,drives} from './equipment.js';
import {stock} from './hangar.js';

export const offers=[
 ...items.laser.map((a,i)=>['laser',i,a.price,a.level]).sort((a,b)=>a[3]-b[3]),
 ...items.shield.map((a,i)=>['shield',i,a.price,a.level]).sort((a,b)=>a[3]-b[3]),['ammo',500,180],['rockets',20,360,3],
 ...drones.map(({price,level},i)=>['drone',i,price,level]),
 ...repairBots.map(({level,price},i)=>['repair',i,price,level]),
 ...drives.map(({level,price,stage})=>['drive',stage,price,level]),
 ['wing',2,7800,8],['wing',4,34000,18],['wing',6,146000,30],['wing',8,580000,42]
];
export const offerId=(type,n)=>offers.findIndex(([t,i])=>t===type&&(n==null||n===i));
export function product(index,player,cargo){
 const [type,n,cost,gate]=offers[index];
 const item=items[type]?.[n],level=gate??item?.level??1;
 const name=item?.name??({ammo:'Laserzellen',rockets:'Raketen',drone:drones[n]?.name,repair:repairBots[n]?.name,
   drive:drives[n-2]?.name,wing:'Verband × '+n})[type];
 const category=['ammo','rockets'].includes(type)?'supply':type;
 const conditions=[];
 const count=item?stock[type][n]:type==='drone'?+player.bots.includes(n):type==='repair'?+(player.repairTier>=n):
  type==='drive'?player.drives:player[type];
 if(item&&count>=2+(player.wing||0))conditions.push('Lager voll');
 if((['drone','repair'].includes(type)&&count)||(['drive','wing'].includes(type)&&count>=n))conditions.push('Im Besitz');
 if(type==='drive'&&count<n-1)conditions.push('Zuerst Antrieb '+(n-1));
 if(type==='wing'&&!player.bots.length)conditions.push('Drohne erforderlich');
 if(rank(player.xp).level<level)conditions.push('Ab Stufe '+level);
 if(item?.units&&cargo[item.ore]<item.units)conditions.push('Fehlen im Schiff · '+(item.units-cargo[item.ore])+' '+minerals[item.ore]);
 if(player.credits<cost)conditions.push((cost-player.credits).toLocaleString('de-DE')+' CR fehlen');
 return {type,n,cost,item,name,level,category,count,conditions};
}
export function purchase(index,player,cargo,fit){
 const {type,n,cost,item,name,conditions}=product(index,player,cargo);
 if(conditions.length)return conditions[0];
 if(item?.units)cargo[item.ore]-=item.units;
 player.credits-=cost;
 if(item)stock[type][n]++;
 else if(type==='drone'){
  player.bots.push(n);player.role=n;
  fit({...player.loadout,drones:player.wing});
 }else if(type==='wing'){
  player.wing=n;
  if(player.role>=0)fit({...player.loadout,drones:n});
 }else if(type==='repair')player.repairTier=n;
 else if(type==='drive')player.drives=n;
 else player[type]+=n;
 return name+' gekauft'+(item?' · Im Hangar ausrüsten':'');
}
