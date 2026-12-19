// Numeric laser ids 0–5 are stable across old saves. Sort by level only in the shop.
export const items={laser:[
 {name:'Pulslaser MK I',damage:15,period:.65,range:52,tint:'#36d8ff',price:520,level:2},
 {name:'Strahllaser MK II',damage:24,period:.76,range:59,tint:'#3f81ff',price:1420,level:3},
 {name:'Doppellaser MK III',damage:38,period:.68,range:49,tint:'#ffc334',price:4800,level:7},
 {name:'Korona L4',damage:58,period:.69,range:52,tint:'#ff6221',price:12600,level:12,ore:3,units:6},
 {name:'Polarlicht L5',damage:88,period:.76,range:64,tint:'#36ffd1',price:36400,level:20,ore:4,units:10},
 {name:'Umbra L6',damage:135,period:.65,range:52,tint:'#af61ff',price:128000,level:32,ore:6,units:5},
 {name:'Funke',damage:22,period:.32,range:36,tint:'#ffa339',price:8100,level:10},
 {name:'Spalter',damage:96,period:1.04,range:46,tint:'#46edf7',price:21500,level:16,bonus:'shield'},
 {name:'Morgenrot',damage:158,period:1.04,range:72,tint:'#ff67b0',price:72000,level:25,ore:5,units:8},
 {name:'Sturmkranz',damage:113,period:.44,range:42,tint:'#77baff',price:234000,level:37,bonus:'shield'},
 {name:'Lanzenpaar',damage:317,period:1.08,range:76,tint:'#ff3636',price:572000,level:43,bonus:'hull',ore:2,units:9},
 {name:'Sonnenkern',damage:188,period:.48,range:54,tint:'#ffcf52',price:1150000,level:50,ore:6,units:12}],
 shield:[{name:'Aegis S1',capacity:100},{name:'Aegis S2',capacity:235,level:4},{name:'Titan S3',capacity:490,level:15}]};
export const formations=['Ring','Pfeil','Eskorte'];
export const repairBots=[
 ['Niet',1,60,5,0],['Lot',4,36,5,1850],['Kobalt',8,30,4.5,5200],['Klammer',11,25,4,9600],
 ['Argon',14,20,4,14800],['Spinne',18,17,3.8,24300],['Panzer',23,14,3.5,42100],['Helix',28,10,3,69500],
 ['Orbit',33,8.5,2.8,128000],['Krake',38,7,2.5,239000],['Phönix',44,6,2,465000],['Seraph',50,5,1.5,915000]
].map(([label,level,seconds,delay,price],i)=>({name:label+' R'+(i+1),level,seconds,delay,price}));
export const drives=[
 ['Ion',1,0,14,35,0],['Vektor',4,2050,16,39,0],['Zwilling',9,6600,18,44,1.5],
 ['Wirbel',17,21400,20,49,2],['Dreizack',26,73500,22,54,2.5],['Magnetar',31,135000,24,61,3],
 ['Pulsar',36,259000,26,68,3.5],['Supernova',42,475000,28,76,4],['Horizont',48,870000,31,86,5]
].map(([name,level,price,speed,accel,boost],i)=>({name,level,price,speed,accel,boost,stage:i+2}));
export const engineFor=stage=>drives[stage-2];
export const dps=(lasers,power=1)=>Math.round(lasers.reduce((sum,id)=>{
 const a=items.laser[id];return a?sum+a.damage/a.period:sum;
},0)*power);
export function pulseDamage(gun,shield,power,random=Math.random){
 const bonus=gun.bonus===(shield>0?'shield':'hull')?1.35:1;
 return shot(Math.round(gun.damage*power*bonus),random);
}
export const roles=[['Meißel','Bergbau','2 statt 1 Einheit je Fund'],['Sieb','Sammlung','Doppelte Sammelreichweite'],['Spektral','Aufklärung','+50 % EP für Bergung']];
export const velocity=(h,drives,fleet)=>Math.round(h.tempo*engineFor(drives).speed*fleet.speed/24);
export function calculate(loadout){
 return {damage:loadout.lasers.reduce((s,i)=>s+(items.laser[i]?.damage||0),0),
  shield:loadout.shields.reduce((s,i)=>s+(items.shield[i]?.capacity||0),0),
  droneDamage:loadout.drones*6*(loadout.formation===1?1.25:1),absorb:loadout.drones&&loadout.formation===2?.9:.8};
}
export function shot(damage,random=Math.random){
 const spread=Math.round(damage/3);
 return damage-spread+Math.floor(random()*(2*spread+1));
}
