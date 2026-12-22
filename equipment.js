// The same empty K2 is used by the hangar, HUD, renderer and encounter.
// Slot positions are stable even when no module is fitted.
export const k2=Object.freeze({
 name:'Goliath K2',hull:256000,speed:300,cargo:1500,ammo:32000,rockets:1600,
 lasers:15,generators:15,extras:3,drones:8
});
function configuration(){
 return Object.fromEntries(['lasers','generators','extras','drones'].map(key=>[key,Array(k2[key]).fill(null)]));
}
export function createGear(){
 return {sets:[configuration(),configuration()],active:0,inventory:[]};
}
export function stats(g){
 const config=g.sets[g.active];
 const weapons=config.lasers.filter(Boolean);
 return {slots:weapons.map(w=>w.sprite),cost:weapons.length,
  damage:weapons.reduce((sum,w)=>sum+w.damage,0),color:'red',
  speed:k2.speed,shield:0};
}
export function credits(e){return e.kills*400-(e.spent||0)}
const key=home=>'driftwacht.k2.v2.'+home;
export function saveGear(e,home){
 try{
  localStorage.setItem(key(home),JSON.stringify({active:e.gear.active,kills:e.kills,spent:e.spent||0}));
  return true;
 }catch{return false}
}
export function loadGear(e,home){
 // Retain earned currencies. Never import prototype equipment into empty slots
 // or overwrite the v1 save, including its original inventory and Scout XP.
 try{
  const current=localStorage.getItem(key(home));
  const data=JSON.parse(current??localStorage.getItem('driftwacht.k2.v1.'+home));
  if(!data)return false;
  const {kills}=data,spent=current?data.spent:data.gear?.spent;
  if(!Number.isSafeInteger(kills)||kills<0||kills>1e9||
     !Number.isSafeInteger(spent)||spent<0||spent>kills*400)return false;
  e.kills=kills;e.spent=spent;e.gear.active=current&&data.active===1?1:0;
  return true;
 }catch{return false}
}
