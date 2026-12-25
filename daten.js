// Every name and balance value of the game lives here. Modules read this file
// and never repeat a number. Sources and confidence: daten.md.
// Values marked "own" are tuning decisions without a historical source.

// Ids stay stable in saved games. Rename freely: only `name` is ever shown.
const ship=(name,price,unit,hull,speed,lasers,generators,extras,cargo,ammo,rockets,sprite=null)=>
 Object.freeze({name,price,unit,hull,speed,lasers,generators,extras,cargo,ammo,rockets,drones:8,sprite});
// sprite: cell width in sixteenths of the K2 cell. printed: rendered by art/flotte10.py, the hangar turns the prints. Points are [forward, side, up].
// sides: muzzles of the side guns, one entry per pair. centre: muzzle of the heavy gun. racks: where rockets leave.
export const ships=Object.freeze({
 phoenix:ship('Phoenix',0,'Credits',4000,320,1,1,1,100,2000,100,
  {span:7.3,cell:512,printed:true,nozzles:[[-2.85,0,.05,.66],[-1.95,1.62,.02,.2],[-1.95,-1.62,.02,.2]],
   sides:[[1.83,1.62,.39]],centre:[3.3,0,-.62],racks:[.32,0,.82]}),
 yamato:ship('Yamato',16000,'Credits',8000,340,2,2,1,200,4000,200,
  {span:8.6,cell:512,printed:true,nozzles:[[-3.05,1.32,.02,.46],[-3.05,-1.32,.02,.46],[-2.55,0,.05,.28]],
   sides:[[1.6,1.32,.64]],centre:[3.7,0,-.52],racks:[-1.15,0,.85]}),
 defcom:ship('Defcom',32000,'Credits',12000,280,3,5,2,300,8000,400,
  {span:9.6,cell:512,printed:true,nozzles:[[-3.2,2.25,.04,.55],[-3.25,.56,.08,.55],[-3.25,-.56,.08,.55],[-3.2,-2.25,.04,.55]],
   sides:[[2.65,2.25,.8],[.65,2.25,.86]],centre:[4.2,0,-.66],racks:[-1.07,0,.86]}),
 liberator:ship('Liberator',64000,'Credits',16000,300,4,6,2,400,10000,500,
  {span:13.6,cell:512,nozzles:[[-3.72,1.12,.12,.42],[-3.72,-1.12,.12,.42]],
   sides:[[4.65,4.32,.5],[3.95,2.62,.55]],centre:[5.35,0,-.12],racks:[-.66,.36,1.24]}),
 piranha:ship('Piranha',80000,'Credits',32000,320,5,7,2,500,12000,600),
 nostromo:ship('Nostromo',100000,'Credits',64000,340,6,8,2,600,14000,700,
  {span:14.5,cell:512,nozzles:[[-5.02,3.75,.02,.52],[-5.24,.42,.15,.46],[-5.24,-.42,.15,.46],[-5.02,-3.75,.02,.52]],
   sides:[[4.3,2.55,.48],[3.3,1.2,.68]],centre:[6.5,0,-.16],racks:[-1.1,1.12,1.42]}),
 bigboy:ship('Bigboy',200000,'Credits',128000,260,7,15,3,700,18000,900,
  {span:15,cell:512,nozzles:[[-3.98,3.55,.3,.72],[-5.5,2.35,.05,.6],[-4.3,0,.15,.78],[-5.5,-2.35,.05,.6],[-3.98,-3.55,.3,.72]],
   sides:[[5.3,3.05,.62],[5.85,1.42,.62]],centre:[5.95,0,.98],racks:[-1,1.66,1.5]}),
 leonov:ship('Leonov',9000,'Uridium',64000,360,6,6,1,500,6000,300),
 vengeance:ship('Vengeance',30000,'Uridium',180000,360,10,10,2,1000,16000,800),
 k2:ship('Goliath K2',80000,'Uridium',256000,300,15,15,3,1500,32000,1600,{span:16,cell:768,centre:[3.8,0,.52],racks:[-1.6,.46,2.25]})
});
// Visible weapons, after the three looks of the classic: bare, armed, fully armed.
// The first laser brings one pair of side guns. The second pair needs `second` of the laser
// slots (and at least three lasers), the heavy centre gun `heavy` of the slots filled with LF-3.
// Rockets on board bring the launcher. The exact classic limits are unknown, these are own.
export const armament=Object.freeze({second:.5,least:3,heavy:.5,heavyType:'lf3'});
// Opening state as shown in overview and equipment screens of a new account.
export const startShip='phoenix', startCredits=20000, startAmmo=1000, startUridium=2000;
export const startRockets={r310:20}, startModules=['lf1','a01','repair'];
export const title='Driftwacht';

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
 rep3:repair('REP-3',50000,5000,'Uridium'),
 rok:{name:'ROK-T01',label:'Raketen laden doppelt so schnell',group:'extras',reload:.5,price:10000,unit:'Uridium'},
 tarn:{name:'Tarnmodul',label:'Gegner verlieren dich, bis du schießt',group:'extras',cloak:true,price:500,unit:'Uridium'}
};
export const cloakPause=30; // seconds until the next use, own value
// Time runs in real hours, also while docked. Several purchases add up.
export const boosterHours=10;
export const boosters={
 'b-schaden':{name:'Schaden-Booster',text:'Laser und Raketen machen 10 % mehr Schaden.',factor:1.1,price:10000,unit:'Uridium'},
 'b-schild':{name:'Schild-Booster',text:'25 % mehr Schildstärke.',factor:1.25,price:10000,unit:'Uridium'},
 'b-ep':{name:'EP-Booster',text:'10 % mehr Erfahrung für jeden Abschuss.',factor:1.1,price:10000,unit:'Uridium'},
 'b-ehre':{name:'Ehre-Booster',text:'10 % mehr Ehre für jeden Abschuss.',factor:1.1,price:10000,unit:'Uridium'}
};
// color: colour of the shot. full: colour once every laser slot of the ship holds an LF-3, as in the classic.
// factor: damage per laser. leech: drains the shield instead of the hull.
export const ammunition={
 ammo:{name:'LCB-10',factor:1,price:10,unit:'Credits',color:'red',full:'blue'},
 mcb25:{name:'MCB-25',factor:2,price:.5,unit:'Uridium',color:'red',full:'blue'},
 mcb50:{name:'MCB-50',factor:3,price:1,unit:'Uridium',color:'red',full:'green'},
 sab:{name:'SAB-50',factor:2,leech:true,price:1,unit:'Uridium',color:'ring',full:'ring'}
};
// Upper damage and price are documented, as is the order of the ranges.
// Lower damage, range in units and reload time are own values.
export const rockets={
 r310:{name:'R-310',damage:[500,1000],range:470,price:100,unit:'Credits'},
 plt26:{name:'PLT-2026',damage:[1000,2000],range:600,price:500,unit:'Credits'},
 plt21:{name:'PLT-2021',damage:[2000,4000],range:760,price:5,unit:'Uridium'}
};
export const rocketReload=2, rocketSpeed=620;
export const drones={
 flax:{name:'Flax',slots:1,unit:'Credits',prices:[1,2,4,8,16,32,64,128].map(n=>n*100000)},
 iris:{name:'Iris',slots:2,unit:'Uridium',prices:[15,24,42,60,84,96,126,200].map(n=>n*1000)},
 // Ninth and tenth drone. Parts for them drop from the named enemies, each one lowers the price.
 apis:{name:'Apis',slots:2,unit:'Uridium',price:1100000,from:'boss-streuner'},
 zeus:{name:'Zeus',slots:2,unit:'Uridium',price:1500000,from:'boss-lordakia'}
};
// Points for level 1 to 6. Each level adds to what the drone carries: 2 % laser damage, 4 % shield.
export const droneLevels=[0,100,200,400,800,1600];
export const droneBonus={damage:.02,shield:.04};
export const droneKit=45; // parts of a building plan
// Damage in percent when the ship is lost, lowest and highest. At 100 the drone is gone.
export const droneWear={flax:[2,3],iris:[1,2],apis:[1,1],zeus:[1,1]};
export const droneRepair={flax:{price:10000,unit:'Credits'},other:{price:500,unit:'Uridium'}};

export const ores=['Prometium','Endurium','Terbium','Prometid','Duranium','Promerium','Xenomit'];
export const orePrices=[10,15,25,200,200,500,0]; // Credits per unit. Xenomit is not traded.
export const recipes={3:{0:20,1:10},4:{1:10,2:20},5:{3:10,4:10,6:1}};

// drone: points for the escort drones.
// speed: catalogue value. traffic.js converts it to the calmer pace of this game.
const npc=(name,art,scale,hull,shield,damage,speed,xp,honor,credits,uri,drone,cargo)=>
 Object.freeze({name,art,scale,hull,shield,damage,speed,reward:{xp,honor,credits,uri},drone,cargo});
export const npcs=Object.freeze({
 streuner:npc('Streuner','streuner',1,800,400,[10,20],270,400,2,400,1,1,[10,10]),
 lordakia:npc('Lordakia','lordakia',1.23,2000,2000,[60,80],320,800,4,800,2,2,[20,20,20]),
 'boss-streuner':npc('Boss Streuner','streuner',1.45,3200,1600,[60,80],270,1600,8,1600,4,4,[40,40,10]),
 'boss-lordakia':npc('Boss Lordakia','lordakia',1.77,8000,8000,[260,350],320,3200,16,3200,8,8,[80,80,80,10,0,0,1])
});
export const uridium='Uridium';

// Gate positions, safe radius, sector mix and jump time are own values.
// Look of the gates: 'ring' (round), 'klaue' (three jaws) or 'bahn' (launch lane). Pictures: art/schiffe.py.
export const gateStyle='ring';
export const gateRadius=420, jumpSeconds=1.6;
export const sectors=Object.freeze({
 'A-01':{level:1,station:true,sky:'assets/orion/earth-a01.webp',scene:{left:1810,top:2440,x:354,y:459,radius:240},
  chart:[250,300],gates:[{x:18900,y:11300,to:'A-02'}],singles:['streuner'],scouts:['streuner'],groups:['streuner']},
 'A-02':{level:1,station:false,sky:'assets/orion/a02.webp',scene:{left:-2500,top:-1500,x:1210,y:400,radius:205},
  chart:[560,190],gates:[{x:3200,y:2600,to:'A-01'}],singles:['lordakia','streuner','lordakia'],
  scouts:['boss-streuner','lordakia','boss-lordakia'],groups:['lordakia','streuner']}
});
export const home='A-01';

// Destroyed ships return with little hull. The start ship is towed for free.
export const recovery={hull:1000,fee:500,station:.04}; // station: share of hull per second, own

// Steps run in order: [ore id | npc id | 'kill' (start npc) | 'visit', amount].
// The first four ids are stored in saved games. Append new jobs at the end.
export const jobs=[
 {name:'Erster Auftrag',level:1,text:'Sammle rotes Erz und stelle dich danach den Plünderern im Sektor.',
  steps:[[0,8],['kill',6]],reward:{xp:4000,honor:400,credits:4000,uri:10,ammo:400}},
 {name:'Zeig, was du kannst',level:1,text:'Die Route rund um die Station ist unsicher. Räum dort auf.',
  steps:[['kill',5]],reward:{xp:2000,credits:4000,uri:10}},
 {name:'Rohstoffe gesucht',level:1,text:'Die Werft braucht blaues Erz. Du findest es auf beiden Karten.',
  steps:[[1,30]],reward:{xp:4000,credits:4000,uri:10}},
 {name:'Notversorgung',level:1,text:'Sammle rotes Erz. Du darfst es danach selbst verkaufen.',
  steps:[[0,20]],reward:{xp:4000,credits:2000}},
 {name:'Navigator',level:1,text:'Fliege die Wegpunkte auf A-01 der Reihe nach ab.',
  steps:[['visit',4]],sector:'A-01',points:[[107,71],[14,71],[14,39],[107,71]],reward:{xp:4000,honor:40,credits:4000}},
 {name:'Fremde Signale',level:2,text:'Hinter dem Sprungtor lebt etwas. Dünne den Schwarm aus.',
  steps:[['lordakia',10]],reward:{xp:4000,credits:8000,uri:20}},
 {name:'Fremde Signale II',level:2,text:'Der Schwarm sammelt sich wieder. Schlag noch einmal zu.',
  steps:[['lordakia',20]],reward:{xp:8000,credits:16000,uri:40}},
 {name:'Fremde Signale III',level:3,text:'Brich den Schwarm auf A-02 endgültig.',
  steps:[['lordakia',40]],reward:{xp:16000,credits:32000,uri:80}},
 {name:'Kopf der Bande',level:3,text:'Stelle den Anführer der Plünderer und sichere seine Ladung.',
  steps:[['boss-streuner',2],[1,40]],reward:{xp:12000,honor:60,credits:20000,uri:60}},
 {name:'Dauerauftrag Patrouille',level:1,repeat:true,text:'Kann beliebig oft angenommen werden.',
  steps:[['kill',10]],reward:{xp:1500,credits:2000,uri:5}},
 {name:'Dauerauftrag Fracht',level:1,repeat:true,text:'Kann beliebig oft angenommen werden.',
  steps:[[0,25],[1,25]],reward:{xp:1200,credits:1500,uri:5}}
];
// Level 2 at 10,000 experience, then the requirement doubles.
export const level=xp=>Math.max(1,2+Math.floor(Math.log2(xp/10000)));
