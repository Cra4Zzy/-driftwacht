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
 shield:[
  ['Aegis S1',100,1,680,80,18],['Aegis S2',235,4,1800,80,18],['Titan S3',490,15,16800,85,21],
  ['Relais',290,8,5600,78,12],['Bollwerk',395,11,10100,87,23],
  ['Flux',545,20,33800,81,11],['Festung',775,26,80500,89,22],
  ['Gezeiten',840,32,158000,84,10],['Zitadelle',1110,40,399000,92,19],
  ['Aurora',1280,48,965000,90,12]
 ].map(([name,capacity,level,price,block,charge])=>({name,capacity,level,price,block,charge}))};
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
// One active chassis per wing. Support perks do not multiply by wing size.
export const drones=[
 ['Meißel','Bergbau',3,2600,{perk:'Jeder 5. Fund +1 Erz'}],
 ['Sieb','Bergung',4,3300,{perk:'Sammelradius 10 u'}],
 ['Spektral','Scanner',7,6400,{perk:'+3 % Bergungs-EP'}],
 ['Schildkröte','Panzerung',9,8600,{hp:36}],
 ['Wespe','Abfangjäger',12,13200,{shot:5,period:1.2,range:42}],
 ['Nimbus','Projektor',16,22800,{sp:65}],
 ['Falkenauge','Distanzjäger',20,42000,{shot:15,period:1.6,range:72}],
 ['Gürteltier','Panzerung',25,75500,{hp:125,sp:54}],
 ['Hornisse','Sturmjäger',30,136000,{shot:11,period:.7,range:38}],
 ['Klinge','Begleitjäger',36,268000,{shot:18,period:1,range:56,hp:64}],
 ['Halo','Projektor',42,510000,{sp:255,hp:80}],
 ['Chimäre','Schwerer Jäger',49,1040000,{shot:34,period:1.15,range:62,sp:110}]
].map(([name,job,level,price,stats])=>({name,job,level,price,...stats}));
export function wingStats(role,count,formation){
 const d=count&&drones[role]||{};
 const scale=1+Math.max(0,count-1)*.15;
 return {hp:Math.round((d.hp||0)*scale),sp:Math.round((d.sp||0)*scale),
  droneDamage:Math.round((d.shot||0)*count*(formation===1?1.25:1)),period:d.period,range:d.range};
}
export function salvageReward(p,space){
 if(p.role===0)p.harvest=((p.harvest||0)+1)%5;
 const amount=Math.min(space,p.role===0&&!p.harvest?2:1);
 const cents=(p.epCarry||0)+(p.role===2?24*amount:0);
 p.epCarry=cents%100;
 return {amount,xp:amount*8+Math.floor(cents/100)};
}
export const velocity=(h,drives,fleet,level=1)=>{
 const base=h.tempo*engineFor(drives).speed*fleet.speed/24;
 return Math.round(base*(1+.005*(level-1))*100)/100;
};
export function calculate(loadout,role=-1){
 const wing=wingStats(role,loadout.drones,loadout.formation);
 const extra=(loadout.slots||[]).slice(0,loadout.drones).filter(m=>m?.type==='shield').map(m=>m.id);
 const shields=loadout.shields.concat(extra).map(i=>items.shield[i]).filter(Boolean);
 const avg=k=>shields.reduce((s,i)=>s+i[k],0)/shields.length;
 return {...wing,damage:loadout.lasers.reduce((s,i)=>s+(items.laser[i]?.damage||0),0),
  shield:shields.reduce((s,i)=>s+i.capacity,wing.sp),charge:avg('charge'),
  absorb:Math.min(.96,(avg('block')+(loadout.drones&&loadout.formation===2?5:0))/100)};
}
export function shot(damage,random=Math.random){
 const spread=Math.round(damage/3);
 return damage-spread+Math.floor(random()*(2*spread+1));
}
