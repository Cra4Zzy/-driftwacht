import {rank,minerals} from './progression.js';
import {items,repairBots,roles} from './equipment.js';
import {stock} from './hangar.js';

export const offers=[
 ['laser',0,520,2],['laser',1,1420],['laser',2,4800],['laser',3,12600],
 ['laser',4,36400],['laser',5,128000],['shield',1,1800],
 ['shield',2,16800],['ammo',500,180],['rockets',20,360,3],
 ['drone',0,2600,3],['drone',1,3300,4],['drone',2,6400,7],
 ...repairBots.map(({level},i)=>['repair',i,[0,1850,14800,69500][i],level]),
 ['drive',3,2050,4],['drive',4,6600,9],['drive',5,21400,17],['drive',6,73500,26],
 ['wing',2,7800,8],['wing',4,34000,18],['wing',6,146000,30],['wing',8,580000,42]
];
export function product(index,player,cargo){
 const [type,n,cost,gate]=offers[index];
 const item=items[type]?.[n],level=gate??item?.level??1;
 const name=item?.name??({ammo:'Laserzellen',rockets:'Raketen',drone:roles[n]?.[0],repair:repairBots[n]?.name,
   drive:'Ionenantrieb '+n,wing:'Verband × '+n})[type];
 const category=['ammo','rockets'].includes(type)?'supply':type==='wing'?'drone':type;
 const conditions=[];
 const count=item?stock[type][n]:type==='drone'?+player.bots.includes(n):type==='repair'?+(player.repairTier>=n):
  type==='drive'?player.drives:player[type];
 if(item&&count>=2)conditions.push('Lager voll');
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
