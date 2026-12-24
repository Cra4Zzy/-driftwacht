// Every name and balance value of the game lives here. Modules read this file
// and never repeat a number. Sources and confidence: daten.md.
// Values marked "own" are tuning decisions without a historical source.

// Ids stay stable in saved games. Rename freely: only `name` is ever shown.
const ship=(name,price,unit,hull,speed,lasers,generators,extras,cargo,ammo,rockets,sprite=null)=>
 Object.freeze({name,price,unit,hull,speed,lasers,generators,extras,cargo,ammo,rockets,drones:8,sprite});
// sprite: cell width in sixteenths of the K2 cell. Points are [forward, side, up].
export const ships=Object.freeze({
 phoenix:ship('Phoenix',0,'Credits',4000,320,1,1,1,100,2000,100,
  {span:8,cell:384,nozzles:[[-2.7,0,.03,.62]],mounts:[[3,0,-.42]]}),
 yamato:ship('Yamato',16000,'Credits',8000,340,2,2,1,200,4000,200),
 defcom:ship('Defcom',32000,'Credits',12000,280,3,5,2,300,8000,400),
 liberator:ship('Liberator',64000,'Credits',16000,300,4,6,2,400,10000,500,
  {span:10,cell:448,nozzles:[[-3.65,2.45,-.05,.55],[-3.5,.5,.05,.55],[-3.5,-.5,.05,.55],[-3.65,-2.45,-.05,.55]],
   mounts:[[3,2.98,-.12],[3,-2.98,-.12]]}),
 piranha:ship('Piranha',80000,'Credits',32000,320,5,7,2,500,12000,600),
 nostromo:ship('Nostromo',100000,'Credits',64000,340,6,8,2,600,14000,700,
  {span:14.5,cell:512,nozzles:[[-4.75,2.35,.12,.66],[-4.85,.62,.1,.58],[-4.85,-.62,.1,.58],[-4.75,-2.35,.12,.66]],
   mounts:[[1.35,2.6,-.1],[1.35,-2.6,-.1],[-.3,5.25,.05],[-.3,-5.25,.05]]}),
 bigboy:ship('Bigboy',200000,'Credits',128000,260,7,15,3,700,18000,900,
  {span:14,cell:512,nozzles:[[-5.6,1.25,.1,.95],[-5.55,0,.5,.75],[-5.6,-1.25,.1,.95]],
   mounts:[[4.4,3.05,.25],[4.4,-3.05,.25],[4.4,1.55,-.35],[4.4,-1.55,-.35]]}),
 leonov:ship('Leonov',9000,'Uridium',64000,360,6,6,1,500,6000,300),
 vengeance:ship('Vengeance',30000,'Uridium',180000,360,10,10,2,1000,16000,800),
 k2:ship('Goliath K2',80000,'Uridium',256000,300,15,15,3,1500,32000,1600,{span:16,cell:768})
});
export const startShip='phoenix', startCredits=20000, startAmmo=1000; // credits, ammo: own

const laser=(name,damage,price,unit)=>({name,label:damage+' Schaden',group:'lasers',damage,sprite:0,price,unit});
const drive=(name,speed,price,unit)=>({name,label:'Antrieb +'+speed,group:'generators',speed,price,unit});
const shield=(name,strength,absorb,price,unit)=>
 ({name,label:'Schild +'+strength.toLocaleString('de-DE'),group:'generators',shield:strength,absorb,price,unit});
const repair=(name,rate,price,unit)=>
 ({name,label:'Reparatur '+rate.toLocaleString('de-DE')+' HP/min',group:'extras',repair:rate,price,unit});
export const modules={
 lf1:laser('LF-1',40,10000,'Credits'),
 mp1:laser('MP-1',60,40000,'Credits'),
 lf2:laser('LF-2',100,5000,'Uridium'),
 lf3:laser('LF-3',150,10000,'Uridium'),
 g1010:drive('G3N-1010',2,2000,'Credits'),
 g2010:drive('G3N-2010',3,4000,'Credits'),
 g3210:drive('G3N-3210',4,8000,'Credits'),
 g3310:drive('G3N-3310',5,16000,'Credits'),
 g6900:drive('G3N-6900',7,1000,'Uridium'),
 engine:drive('G3N-7900',10,2000,'Uridium'),
 a01:shield('SG3N-A01',1000,.4,8000,'Credits'),
 a02:shield('SG3N-A02',2000,.5,16000,'Credits'),
 a03:shield('SG3N-A03',5000,.6,256000,'Credits'),
 b01:shield('SG3N-B01',4000,.7,2500,'Uridium'),
 shield:shield('SG3N-B02',10000,.8,10000,'Uridium'),
 repair:repair('REP-1',5000,10000,'Credits'),
 rep2:repair('REP-2',20000,2000,'Uridium'),
 rep3:repair('REP-3',50000,5000,'Uridium')
};
export const ammunition={ammo:{name:'LCB-10',price:10,unit:'Credits'},sab:{name:'SAB-50',price:1,unit:'Uridium'}};
export const drones={
 flax:{name:'Flax',slots:1,unit:'Credits',prices:[1,2,4,8,16,32,64,128].map(n=>n*100000)},
 iris:{name:'Iris',slots:2,unit:'Uridium',prices:[15,24,42,60,84,96,126,200].map(n=>n*1000)}
};

export const ores=['Prometium','Endurium','Terbium','Prometid','Duranium','Promerium','Xenomit'];
export const orePrices=[10,15,25,200,200,500,0]; // Credits per unit. Xenomit is not traded.
export const recipes={3:{0:20,1:10},4:{1:10,2:20},5:{3:10,4:10,6:1}};

// speed: catalogue value. traffic.js converts it to the calmer pace of this game.
const npc=(name,art,scale,hull,shield,damage,speed,xp,honor,credits,uri,cargo)=>
 Object.freeze({name,art,scale,hull,shield,damage,speed,reward:{xp,honor,credits,uri},cargo});
export const npcs=Object.freeze({
 streuner:npc('Streuner','streuner',1,800,400,[10,20],270,400,2,400,1,[10,10]),
 lordakia:npc('Lordakia','lordakia',1.08,2000,2000,[60,80],320,800,4,800,2,[20,20,20]),
 'boss-streuner':npc('Boss Streuner','streuner',1.45,3200,1600,[60,80],270,1600,8,1600,4,[40,40,10]),
 'boss-lordakia':npc('Boss Lordakia','lordakia',1.55,8000,8000,[260,350],320,3200,16,3200,8,[80,80,80,10,0,0,1])
});
export const uridium='Uridium';

// Gate positions, safe radius, sector mix and jump time are own values.
export const gateRadius=420, jumpSeconds=1.6;
export const sectors=Object.freeze({
 'A-01':{level:1,station:true,sky:'assets/orion/earth-a01.webp',scene:{left:1810,top:2440,x:354,y:459,radius:240},
  gates:[{x:18900,y:11300,to:'A-02'}],singles:['streuner'],scouts:['streuner'],groups:['streuner']},
 'A-02':{level:1,station:false,sky:'assets/orion/a02.webp',scene:{left:-2500,top:-1500,x:1210,y:400,radius:205},
  gates:[{x:3200,y:2600,to:'A-01'}],singles:['lordakia','streuner','lordakia'],
  scouts:['boss-streuner','lordakia','boss-lordakia'],groups:['lordakia','streuner']}
});
export const home='A-01';

// Destroyed ships return with little hull. The start ship is towed for free.
export const recovery={hull:1000,fee:500,station:.04}; // station: share of hull per second, own

export const jobs=[
 {name:'First assignment',text:'Collect red ore, then engage the '+npcs.streuner.name+'s.',steps:[[0,8],['kill',6]],reward:{xp:4000,honor:400,credits:4000,uri:10,ammo:400}},
 {name:npcs.streuner.name+' patrol',text:'Clear the patrol route around the station.',steps:[['kill',5]],reward:{credits:4000,uri:10,xp:2000}},
 {name:'Ore wanted now!',text:'Collect blue ore in your home sector.',steps:[[1,30]],reward:{credits:4000,uri:10,xp:4000}},
 {name:'Emergency supply',text:'Collect red ore. You may sell it afterwards.',steps:[[0,20]],reward:{credits:2000,xp:4000}}
];
// Level 2 at 10,000 experience, then the requirement doubles.
export const level=xp=>Math.max(1,2+Math.floor(Math.log2(xp/10000)));
