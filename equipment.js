import {fresh,restore,factor,boosted} from './hangar/profile.js?v=115';
import {bonus,bayCount,repairPrice,repaired,kindOf} from './drohnen.js?v=115';
import {ships,modules,startShip,startCredits,startAmmo,startUridium,startRockets,startModules} from './daten.js?v=115';
export {modules};
export const k2=ships.k2, lf1=modules.lf1;
export const hullOf=g=>ships[g.profile.ship];
export const testing=typeof location!=='undefined'&&new URLSearchParams(location.search).get('test')==='hangar';
// The test hangar has its own save. No test assets enter the pilot's inventory.
const sample=['engine','engine','engine','shield','shield','repair'];
function configuration(bays,hull=k2){
 const set={charge:0};
 for(const key of ['lasers','generators','extras'])set[key]=Array(hull[key]).fill(null);
 set.drones=Array(bayCount).fill(null);
 bays.forEach((size,i)=>set.drones[i]=size?Array(size).fill(null):null);
 return set;
}
export function createGear(test=false,ship='k2'){
 const inventory=(test?sample:[]).map((type,id)=>({id,type,...modules[type]}));
 const bays=test?[1,2]:[];
 const profile=fresh(ship),hull=ships[ship];
 if(test){
  profile.hold=[233,352,304,46,42,14,1];
  profile.uri=30000;
 }
 return {profile,sets:[configuration(bays,hull),configuration(bays,hull)],active:0,inventory,test};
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
 let speed=hullOf(g).speed,shield=0;
 for(const item of config.generators){
  if(item){speed+=item.speed||0;shield+=item.shield||0}
 }
 config.drones.forEach((bay,i)=>{
  if(!bay)return;
  // Drones of a higher level get more out of what they carry.
  const more=bonus(g.profile.fleet[i].points);
  for(const item of bay){
   shield+=(item?.shield||0)*(1+more.shield);
   if(item?.damage)weapons.push({...item,damage:item.damage*(1+more.damage)});
  }
 });
 return {slots:weapons.map(w=>w.sprite),cost:weapons.length,
  damage:Math.round(weapons.reduce((sum,w)=>sum+w.damage,0)),color:'red',speed:Math.round(speed*factor(g.profile,'speed')),shield:Math.round(shield*factor(g.profile,'shield')*boosted(g.profile,'b-schild'))};
}
export function support(g){
 const items=Object.values(rows(g.sets[g.active])).flat().filter(Boolean);
 const shields=items.filter(i=>i.shield);
 return {repair:items.find(i=>i.repair)?.repair||0,repairType:items.find(i=>i.repair)?.type,
  reload:items.find(i=>i.reload)?.reload||1,cloak:items.some(i=>i.cloak),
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
// Change the hull. Modules that no longer fit return to the store.
export function setShip(e,id){
 const g=e.gear,hull=ships[id];
 if(!hull)return false;
 g.profile.ship=id;
 g.sets=g.sets.map(old=>{
  const set=configuration([],hull);
  for(const key of ['lasers','generators','extras'])
   old[key].filter(Boolean).slice(0,hull[key]).forEach((item,i)=>set[key][i]=item);
  set.drones=old.drones;set.charge=old.charge;
  return set;
 });
 const active=g.active;
 for(const i of [0,1]){g.active=i;g.sets[i].charge=Math.min(g.sets[i].charge,stats(g).shield)}
 g.active=active;
 e.pilotShield=Math.min(e.pilotShield||0,stats(g).shield);
 e.pilotHull=hull.hull;
 e.ammo=Math.min(e.ammo,hull.ammo);
 return true;
}
export function repairDrone(e,bay){
 const g=e.gear,own=g.profile.fleet[bay],row=g.sets[0].drones[bay];
 if(!row||!own?.wear)return false;
 const {price,unit}=repairPrice(kindOf(row,bay));
 if((unit==='Credits'?credits(e):g.profile.uri)<price)return false;
 if(unit==='Credits')e.spent+=price;else g.profile.uri-=price;
 g.profile.fleet[bay]=repaired(own);
 const active=g.active;
 for(const i of [0,1]){g.active=i;g.sets[i].charge=Math.min(i===active?e.pilotShield:g.sets[i].charge,stats(g).shield)}
 g.active=active;e.pilotShield=g.sets[active].charge;
 return true;
}
export const credits=e=>(e.startCredits||0)-(e.spent||0)+(e.gear?.profile?.credits||0);
// v4 keeps all earnings in the profile. Older saves are read once and left untouched.
const key=(home,test)=>'driftwacht.'+(test?'test.':'v4.')+home;
const older=home=>['v3','v2','v1'].map(v=>'driftwacht.k2.'+v+'.'+home);
function upgradeSave(profile,kills){
 profile.credits+=kills*400;profile.xp+=kills*400;profile.honor+=kills*2;profile.uri+=kills;
}
export function saveGear(e,home){
 if(e.storageError)return false;
 try{
  const g=e.gear;
  g.sets[g.active].charge=e.pilotShield;
  const sets=g.sets.map(set=>({charge:set.charge,slots:Object.fromEntries(
   Object.entries(rows(set)).map(([k,row])=>[k,row.map(i=>i?.id??null)]))}));
  localStorage.setItem(key(home,g.test),JSON.stringify({format:4,active:g.active,ammo:e.ammo,kills:e.kills,spent:e.spent||0,
   profile:g.profile,hull:e.pilotHull,bays:g.sets[0].drones.map(b=>b?.length||0),
   inventory:g.inventory.map(i=>i.type),sets}));
  return true;
 }catch{return false}
}
// A new account flies out ready for a first fight, in both configurations.
function outfit(e){
 const g=e.gear;
 g.profile.uri=startUridium;Object.assign(g.profile.rockets,startRockets);
 g.inventory=startModules.map((type,id)=>({type,id,...modules[type]}));
 for(const set of g.sets)for(const item of g.inventory)set[item.group][0]=item;
 for(const set of g.sets)set.charge=stats(g).shield;
 e.pilotShield=stats(g).shield;
}
export function loadGear(e,home,test=false){
 // Fixed opening balance, never compounded when a profile is reopened.
 const ship=test?'k2':startShip;
 Object.assign(e,{storageError:false,gear:createGear(test,ship),pilotHull:ships[ship].hull,startCredits,ammo:startAmmo,kills:0,spent:0,pilotShield:0});
 try{
  const stored=[key(home,test),...test?[]:older(home)].map(k=>localStorage.getItem(k)??null);
  const index=stored.findIndex(v=>v!==null);
  if(index<0){if(!test)outfit(e);return false}
  e.storageError=true;
  const data=JSON.parse(stored[index]);
  if(!data)return false;
  const complete=index<2,first=index===3; // v1 and v2 had no inventory
  const profile=restore(data.profile);
  const {kills}=data,spent=first?data.gear?.spent:data.spent;
  if(!Number.isSafeInteger(kills)||kills<0||kills>1e9)return false;
  if(data.format!==4)upgradeSave(profile,kills);
  if(!Number.isSafeInteger(spent)||spent<0||spent>startCredits+profile.credits)return false;
  const hull=ships[profile.ship],g=createGear(test,profile.ship);
  g.profile=profile;
  if(complete){
   if(data.bays){
    if(![8,bayCount].includes(data.bays.length)||!data.bays.every(n=>[0,1,2].includes(n)))return false;
    g.sets=[configuration(data.bays,hull),configuration(data.bays,hull)];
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
    if(!valid(set)||!Number.isFinite(charge)||charge<0||charge>Math.round(stats(g).shield*1.5))return false;
    set.charge=Math.min(charge,stats(g).shield);
   }
  }
  g.active=!first&&data.active===1?1:0;
  const ammo=complete&&Number.isInteger(data.ammo)&&data.ammo>=0&&data.ammo<=hull.ammo+400?data.ammo:startAmmo;
  Object.assign(e,{storageError:false,gear:g,kills,spent,ammo,
   pilotHull:data.hull>0&&data.hull<=hull.hull?Number(data.hull):hull.hull,pilotShield:g.sets[g.active].charge});
  return true;
 }catch{e.storageError=true;return false}
}
