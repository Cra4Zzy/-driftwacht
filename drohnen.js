import {droneLevels,droneBonus,droneWear,droneRepair,droneKit,drones} from './daten.js?v=117';
// Escort drones: they gain points with every kill, grow through six levels and wear out with the ship.
// A drone is known by its bay. Bays 0 to 7 hold Flax and Iris, bay 8 the Apis, bay 9 the Zeus.
export const bayCount=10, normalBays=8;
export const kindOf=(row,bay)=>bay===8?'apis':bay===9?'zeus':row.length===2?'iris':'flax';
export const freshFleet=()=>Array.from({length:bayCount},()=>({points:0,wear:0}));
export const levelOf=points=>droneLevels.filter(n=>points>=n).length;
export const nextLevel=points=>droneLevels[levelOf(points)]??null;
export const bonus=points=>({damage:(levelOf(points)-1)*droneBonus.damage,shield:(levelOf(points)-1)*droneBonus.shield});
// All drones a pilot owns, in bay order.
export const fleet=g=>g.sets[g.active].drones.flatMap((row,bay)=>row?[{bay,row,kind:kindOf(row,bay),...g.profile.fleet[bay],level:levelOf(g.profile.fleet[bay].points)}]:[]);
// Points go to drones that carry something in the active configuration.
export function gain(g,points){
 const news=[];
 for(const d of fleet(g)){
  if(!d.row.some(Boolean))continue;
  const own=g.profile.fleet[d.bay];
  own.points=Math.min(droneLevels.at(-1),own.points+points);
  if(levelOf(own.points)>d.level)news.push(drones[d.kind].name+' '+(d.bay+1)+' steigt auf Stufe '+levelOf(own.points));
 }
 return news;
}
// The ship was shot down: every drone takes damage. At 100 % it is lost, its modules return to the store.
export function wearDown(g,random=Math.random){
 const lost=[];
 for(const d of fleet(g)){
  const [low,high]=droneWear[d.kind],own=g.profile.fleet[d.bay];
  own.wear=Math.min(100,own.wear+low+Math.floor(random()*(high-low+1)));
  if(own.wear<100)continue;
  for(const set of g.sets)set.drones[d.bay]=null;
  g.profile.fleet[d.bay]={points:0,wear:0};
  lost.push(drones[d.kind].name+' '+(d.bay+1)+' ist zerstört');
 }
 return lost;
}
// Repair clears the damage and costs one level.
export const repairPrice=kind=>droneRepair[kind==='flax'?'flax':'other'];
export function repaired(own){
 const level=levelOf(own.points);
 return {points:level>1?droneLevels[level-2]:0,wear:0};
}
// Building plans for the ninth and tenth drone. Every part lowers the price.
export const kitPrice=(p,kind)=>Math.round(drones[kind].price*(1-Math.min(droneKit,p.parts[kind])/droneKit));
export const kitReady=g=>g.sets[0].drones.slice(0,normalBays).every(Boolean);
