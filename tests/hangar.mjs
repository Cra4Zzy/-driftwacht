import assert from 'node:assert/strict';
import {pages,shop,supplyRack} from '../hangar-catalog.js';
import {sectors,portals,mapArt} from '../star-chart.js';
import {createGear} from '../equipment.js';

const e={gear:createGear(),ammo:999,kills:0,startCredits:20000};
const frames=[];
for(const [section,list] of Object.entries(pages)){
 list.forEach((item,index)=>{
  if(!item)return;
  if(item.frame!=null)frames.push(item.frame);
  const html=shop(section,index,e);
  assert.equal(html.includes('data-do="buy"'),item.name==='LF-1');
  assert.ok(html.includes(item.name));
 });
}
assert.deepEqual(frames.sort((a,b)=>a-b),Array.from({length:28},(_,i)=>i));
assert.equal(e.gear.inventory.length,0);
assert.match(supplyRack('ammo','Laser',e),/LCB-10 · 999/);
assert.equal(supplyRack('rockets','Raketen',e).match(/<span/g).length,4);
assert.equal(Object.keys(sectors).length,12);
assert.equal(portals.length,16);
const ends=[];
for(const [a,b,path,...pins] of portals){
 assert.ok(sectors[a]&&(!b||sectors[b]));
 assert.match(path,/^M/);
 assert.equal(pins.length,b?2:1);
 ends.push(...pins.map(([id])=>id));
}
assert.deepEqual(ends.sort((a,b)=>a-b),Array.from({length:30},(_,i)=>i+1));
const svg=mapArt();
assert.equal(svg.match(/data-sector=/g).length,12);
assert.equal(svg.match(/>J\d+<\/text>/g).length,30);
