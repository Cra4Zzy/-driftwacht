import {fresh,restore,factor} from './hangar/profile.js';
export const k2=Object.freeze({
 name:'Goliath K2',hull:256000,speed:300,cargo:1500,ammo:32000,rockets:1600,
 lasers:15,generators:15,extras:3,drones:8
});
export const testing=typeof location!=='undefined'&&new URLSearchParams(location.search).get('test')==='hangar';
export const lf1=Object.freeze({name:'LF-1',label:'40 Schaden',group:'lasers',damage:40,sprite:0,price:10000});
export const modules={
 lf1,
 engine:{name:'G3N-7900',label:'Antrieb +10',group:'generators',speed:10},
 shield:{name:'SG3N-B02',label:'Schild +10.000',group:'generators',shield:10000,absorb:.8},
 repair:{name:'REP I',label:'Reparatur 5.000 HP/min',group:'extras',repair:5000}
};
// The test hangar has its own save. No test assets enter the pilot's inventory.
const sample=['engine','engine','engine','shield','shield','repair'];
function configuration(bays){
 const set={charge:0};
 for(const key of ['lasers','generators','extras','drones'])set[key]=Array(k2[key]).fill(null);
 bays.forEach((size,i)=>set.drones[i]=size?Array(size).fill(null):null);
 return set;
}
export function createGear(test=false){
 const inventory=(test?sample:[]).map((type,id)=>({id,type,...modules[type]}));
 const bays=test?[1,2]:[];
 const profile=fresh();
 if(test){
  profile.hold=[233,352,304,46,42,14,1];
  profile.uri=30000;
 }
 return {profile,sets:[configuration(bays),configuration(bays)],active:0,inventory,test};
}
function rows(set){
 const map={lasers:set.lasers,generators:set.generators,extras:set.extras};
 set.drones.forEach((slots,i)=>{if(slots)map['bay'+i]=slots});
 return map;
}
export function available(g){
 const used=new Set(Object.values(rows(g.sets[g.active])).flat());
 return g.inventory.filter(item=>!used.has(item));
}
function valid(set){
 const used=new Set(),extras=new Set();
 for(const [key,row] of Object.entries(rows(set))){
  for(const item of row){
   if(!item)continue;
   if(used.has(item))return false;
   used.add(item);
   if(key.startsWith('bay')?!!item.speed:key!==item.group)return false;
   if(item.group==='extras'){
    if(extras.has(item.type))return false;
    extras.add(item.type);
   }
  }
 }
 return true;
}
export function stats(g){
 const config=g.sets[g.active];
 const weapons=config.lasers.filter(Boolean);
 let speed=k2.speed,shield=0;
 for(const item of config.generators){
  if(item){speed+=item.speed||0;shield+=item.shield||0}
 }
 for(const bay of config.drones)if(bay)for(const item of bay){
  shield+=item?.shield||0;
  if(item?.damage)weapons.push(item);
 }
 return {slots:weapons.map(w=>w.sprite),cost:weapons.length,
  damage:weapons.reduce((sum,w)=>sum+w.damage,0),color:'red',speed:Math.round(speed*factor(g.profile,'speed')),shield:Math.round(shield*factor(g.profile,'shield'))};
}
export function support(g){
 const items=Object.values(rows(g.sets[g.active])).flat().filter(Boolean);
 const shields=items.filter(i=>i.shield);
 return {repair:items.find(i=>i.repair)?.repair||0,
  absorption:shields.length?shields.reduce((s,i)=>s+i.absorb,0)/shields.length:1};
}
export function switchSet(e,index){
 if(index!==0&&index!==1)return false;
 const g=e.gear;
 g.sets[g.active].charge=e.pilotShield;
 g.active=index;
 e.pilotShield=g.sets[index].charge;
 return true;
}
// Addresses are "group:index". The store holds all owned items. Only the
// unassigned subset may be picked up, independently for each configuration.
export function move(e,from,to){
 const g=e.gear,set=g.sets[g.active],map=rows(set),before=stats(g).shield;
 const locate=address=>{
  const [key,n]=address.split(':');
  const row=Object.hasOwn(map,key)?map[key]:null;
  return row&&Number.isInteger(+n)&&+n>=0&&+n<row.length?[row,+n]:null;
 };
 const src=locate(from);
 const item=src?src[0][src[1]]:available(g).find(i=>'store:'+i.id===from);
 if(!item||from===to)return false;
 const dst=locate(to);
 if(!dst&&!(src&&to==='store'))return false;
 const other=dst?dst[0][dst[1]]:null;
 if(src)src[0][src[1]]=other;
 if(dst)dst[0][dst[1]]=item;
 if(!valid(set)){
  if(src)src[0][src[1]]=item;
  if(dst)dst[0][dst[1]]=other;
  return false;
 }
 const max=stats(g).shield;
 e.pilotShield=set.charge=Math.min(max,e.pilotShield+Math.max(0,max-before));
 return true;
}
export function clearSet(e){
 const g=e.gear;
 for(const row of Object.values(rows(g.sets[g.active])))row.fill(null);
 e.pilotShield=g.sets[g.active].charge=0;
}
export function credits(e){return (e.startCredits||0)+e.kills*400-(e.spent||0)+(e.gear?.profile?.credits||0)}
export function buyLF1(e,home){
 const stock=e.gear.inventory;
 if(credits(e)<lf1.price)return 'Zu wenig Credits';
 if(stock.length>=256)return 'Lager voll';
 stock.push({type:'lf1',id:stock.length,...lf1});
 e.spent=(e.spent||0)+lf1.price;
 if(!saveGear(e,home)){
  stock.pop();e.spent-=lf1.price;
  return 'Kauf fehlgeschlagen · Speicher prüfen';
 }
 return 'LF-1 ins Lager gelegt';
}
const key=(home,test)=>'driftwacht.k2.'+(test?'test.':'v3.')+home;
export function saveGear(e,home){
 if(e.storageError)return false;
 try{
  const g=e.gear;
  g.sets[g.active].charge=e.pilotShield;
  const sets=g.sets.map(set=>({charge:set.charge,slots:Object.fromEntries(
   Object.entries(rows(set)).map(([k,row])=>[k,row.map(i=>i?.id??null)]))}));
  localStorage.setItem(key(home,g.test),JSON.stringify({active:g.active,ammo:e.ammo,kills:e.kills,spent:e.spent||0,
   profile:g.profile,hull:e.pilotHull,bays:g.sets[0].drones.map(b=>b?.length||0),
   inventory:g.inventory.map(i=>i.type),sets}));
  return true;
 }catch{return false}
}
export function loadGear(e,home,test=false){
 // Fixed opening balance, never compounded when a profile is reopened.
 Object.assign(e,{storageError:false,gear:createGear(test),pilotHull:k2.hull,startCredits:20000,ammo:1000,kills:0,spent:0,pilotShield:0});
 try{
  const raw=localStorage.getItem(key(home,test));
  const current=raw??(!test?localStorage.getItem('driftwacht.k2.v2.'+home):null);
  const serialized=current??(!test?localStorage.getItem('driftwacht.k2.v1.'+home):null);
  if(serialized==null)return false;
  e.storageError=true;
  const data=JSON.parse(serialized);
  if(!data)return false;
  const profile=restore(data.profile);
  const {kills}=data,spent=current?data.spent:data.gear?.spent;
  if(!Number.isSafeInteger(kills)||kills<0||kills>1e9||
     !Number.isSafeInteger(spent)||spent<0||spent>kills*400+e.startCredits+profile.credits)return false;
  const g=createGear(test);
  g.profile=profile;
  if(raw){
   if(data.bays){
    if(data.bays.length!==8||!data.bays.every(n=>[0,1,2].includes(n)))return false;
    g.sets=[configuration(data.bays),configuration(data.bays)];
   }
   if(!Array.isArray(data.inventory)||data.inventory.length>256||data.sets.length!==2)return false;
   g.inventory=data.inventory.map((type,id)=>{
    if(!Object.hasOwn(modules,type))throw Error('Unknown module');
    return {type,id,...modules[type]};
   });
   for(const [i,set] of g.sets.entries()){
    const {slots,charge}=data.sets[i];
    for(const [k,row] of Object.entries(rows(set))){
     if(!Array.isArray(slots[k])||slots[k].length!==row.length)return false;
     for(const [j,id] of slots[k].entries()){
      if(id===null)continue;
      if(!Number.isInteger(id)||!g.inventory[id])return false;
      row[j]=g.inventory[id];
     }
    }
    g.active=i;
    if(!valid(set)||!Number.isFinite(charge)||charge<0||charge>Math.round(stats(g).shield*1.2))return false;
    set.charge=Math.min(charge,stats(g).shield);
   }
  }
  g.active=current&&data.active===1?1:0;
  const ammo=raw&&Number.isInteger(data.ammo)&&data.ammo>=0&&data.ammo<=k2.ammo+400?data.ammo:1000;
  Object.assign(e,{storageError:false,gear:g,kills,spent,ammo,pilotHull:data.hull>0&&data.hull<=k2.hull?Number(data.hull):k2.hull,pilotShield:g.sets[g.active].charge});return true;
 }catch{e.storageError=true;return false}
}
