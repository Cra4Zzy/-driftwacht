export const items={laser:[{name:'Pulslaser MK I',damage:210},{name:'Strahllaser MK II',damage:340},{name:'Doppellaser MK III',damage:520},
 {name:'Korona L4',damage:730,level:3,ore:3,units:4},
 {name:'Polarlicht L5',damage:980,level:5,ore:4,units:6},
 {name:'Umbra L6',damage:1320,level:7,ore:6,units:2}],shield:[{name:'Aegis S1',capacity:4000},{name:'Aegis S2',capacity:6500},{name:'Titan S3',capacity:9500}]};
export const formations=['Ring','Pfeil','Eskorte'];
export function calculate(loadout){return {damage:loadout.lasers.reduce((s,i)=>s+(items.laser[i]?.damage||0),0),shield:loadout.shields.reduce((s,i)=>s+(items.shield[i]?.capacity||0),0),droneDamage:loadout.drones*65*(loadout.formation===1?1.25:1),absorb:loadout.formation===2?.9:.8};}
