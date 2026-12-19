const assert=require('node:assert/strict');
const {shot,velocity,repairBots,items,pulseDamage,drives}=require('../equipment.js');
const {thresholds,rank,levelCost,encounter}=require('../progression.js');
const {product,purchase,offerId}=require('../market.js');
const {ships}=require('../assets/catalog.json');
assert.equal(thresholds.length,50);
for(let l=1;l<50;l++){
 assert.equal(rank(thresholds[l]-1).level,l);
 assert.equal(rank(thresholds[l]).level,l+1);
 if(l>1)assert(levelCost(l)>levelCost(l-1));
}
assert.equal(rank(Number.MAX_SAFE_INTEGER).level,50);
assert.equal(levelCost(40)/(60*180+150*36+30*60),24);
assert.equal(shot(15,()=>0),10);assert.equal(shot(15,()=>.999999),20);
assert.equal(velocity(ships[0],2,{speed:24}),14);
for(let level=2;level<=50;level++)assert(velocity(ships[0],2,{speed:24},level)>velocity(ships[0],2,{speed:24},level-1));
const p={xp:0,credits:500000,repairTier:0,drives:2,bots:[]};
assert(product(1,p,[]).conditions.length);
purchase(offerId('repair',1),p,[]);assert.equal(p.repairTier,0);assert.equal(p.credits,500000);
p.xp=thresholds[30];purchase(offerId('repair',7),p,[]);assert.equal(p.repairTier,7);
const funds=p.credits;purchase(offerId('repair',1),p,[]);assert.equal(p.credits,funds);
for(let i=1;i<12;i++)assert(repairBots[i].seconds<repairBots[i-1].seconds);
for(const s of ships.slice(1))assert(s.level>1&&s.price>0);
const {key}=require("../hangar.js");assert.equal(key,"space-engine-v06");
let seed=123,seconds=0;
function random(){return (seed=(1664525*seed+1013904223)>>>0)/4294967296}
for(let n=0;n<10000;n++){
 const mob=encounter(0,.01);let hp=mob.hp,shield=Math.round(hp*.45),hits=0;
 while(hp>0){const dmg=shot(15,random),blocked=Math.min(shield,Math.round(dmg*.8));shield-=blocked;hp-=dmg-blocked;hits++}
 seconds+=(hits-1)*.65;
}
assert(seconds/10000>3&&seconds/10000<4);
console.log('PASS 50 ranks, 40→41 budget, purchase guards, starter TTK '+(seconds/10000).toFixed(2)+'s (10,000 fights, first shot at t=0)');
assert.equal(offerId('repair',11)>0,true);
assert.equal(items.laser.length,12);
assert.equal(drives.length,9);
assert.equal(pulseDamage(items.laser[7],20,1,()=>.5),130);
assert.equal(pulseDamage(items.laser[7],0,1,()=>.5),96);
p.credits=5000000;p.xp=thresholds[49];
purchase(offerId('drive',10),p,[]);assert.equal(p.drives,2);
for(const engine of drives.slice(1)){
 purchase(offerId('drive',engine.stage),p,[]);
 assert.equal(p.drives,engine.stage);
 assert(velocity(ships[0],p.drives,{speed:24})>velocity(ships[0],p.drives-1,{speed:24}));
}
purchase(offerId('repair',11),p,[]);assert.equal(p.repairTier,11);
console.log('PASS 12 laser types, bonus damage, 12 repair bots, 9 drive stages');
const {wingStats,drones,calculate,salvageReward}=require('../equipment.js');
assert.equal(drones.length,12);assert.equal(items.shield.length,10);
for(let id=0;id<12;id++){
 const pilot={...p,xp:thresholds[drones[id].level-1]-1};
 assert(product(offerId('drone',id),pilot,[]).conditions.includes('Ab Stufe '+drones[id].level));
}
const miner={role:0},scanner={role:2};
let sum=0;
for(let i=1;i<=100;i++){
 assert.equal(salvageReward(miner,10).amount,i%5===0?2:1);
 sum+=salvageReward(scanner,1).xp;
}
assert.equal(sum,824);assert.equal(scanner.epCarry,0);
for(let i=0;i<4;i++)assert.equal(wingStats(i,8,1).droneDamage,0);
assert.equal(wingStats(4,2,0).droneDamage,10);
const mixed=calculate({shields:[1,3],lasers:[0,-1],drones:2,formation:0},5);
assert.equal(mixed.charge,15);assert.equal(mixed.shield,600);assert.equal(mixed.absorb,.79);
assert.equal(calculate({shields:[8,8],lasers:[],drones:8,formation:2},10).absorb,.96);
console.log('PASS 12 chassis, mining yields, XP carry, rank gates and 10 shield models');
