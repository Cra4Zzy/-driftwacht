const assert=require('node:assert/strict');
const {shot,velocity,repairBots}=require('../equipment.js');
const {thresholds,rank,levelCost,encounter}=require('../progression.js');
const {product,purchase}=require('../market.js');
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
const p={xp:0,credits:500000,repairTier:0,drives:2,bots:[]};
assert(product(1,p,[]).conditions.length);
purchase(14,p,[]);assert.equal(p.repairTier,0);assert.equal(p.credits,500000);
p.xp=thresholds[30];purchase(16,p,[]);assert.equal(p.repairTier,3);
const funds=p.credits;purchase(14,p,[]);assert.equal(p.credits,funds);
for(let i=1;i<4;i++)assert(repairBots[i].seconds<repairBots[i-1].seconds);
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
