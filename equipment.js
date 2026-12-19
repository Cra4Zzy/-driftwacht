export const items={laser:[
 {name:'Pulslaser MK I',damage:15},
 {name:'Strahllaser MK II',damage:24,level:3},
 {name:'Doppellaser MK III',damage:38,level:7},
 {name:'Korona L4',damage:58,level:12,ore:3,units:6},
 {name:'Polarlicht L5',damage:88,level:20,ore:4,units:10},
 {name:'Umbra L6',damage:135,level:32,ore:6,units:5}],
 shield:[{name:'Aegis S1',capacity:100},{name:'Aegis S2',capacity:235,level:4},{name:'Titan S3',capacity:490,level:15}]};
export const formations=['Ring','Pfeil','Eskorte'];
export const repairBots=[
 {name:'Niet R1',seconds:60,level:1},
 {name:'Lot R2',seconds:36,level:4},
 {name:'Argon R3',seconds:20,level:14},
 {name:'Helix R4',seconds:10,level:28}
];
export const roles=[['Meißel','Bergbau','2 statt 1 Einheit je Fund'],['Sieb','Sammlung','Doppelte Sammelreichweite'],['Spektral','Aufklärung','+50 % EP für Bergung']];
export const velocity=(h,drives,fleet)=>Math.round(h.tempo*(10+drives*2)*fleet.speed/24);
export function calculate(loadout){
 return {damage:loadout.lasers.reduce((s,i)=>s+(items.laser[i]?.damage||0),0),
  shield:loadout.shields.reduce((s,i)=>s+(items.shield[i]?.capacity||0),0),
  droneDamage:loadout.drones*6*(loadout.formation===1?1.25:1),absorb:loadout.drones&&loadout.formation===2?.9:.8};
}
export function shot(damage,random=Math.random){
 const spread=Math.round(damage/3);
 return damage-spread+Math.floor(random()*(2*spread+1));
}
