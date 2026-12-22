import assert from 'node:assert/strict';
import {pages,shop,supplyRack} from '../hangar-catalog.js';
import {routes,chart,plot,gates} from '../star-chart.js';
import {createGear} from '../equipment.js';
import {spawn,width,height} from '../flight.js';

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
assert.equal(Object.keys(routes).length,29);
for(const [id,exits] of Object.entries(routes)){
 const view=chart(1,id,0,spawn(),null);
 for(const [to,x,y] of exits){
  assert.ok(routes[to].some(([back])=>back===id));
  assert.ok(view.includes('sector'+to));
  assert.ok(Number.isFinite(x+y));
 }
}
assert.equal(Object.keys(routes).filter(id=>id.startsWith('2-')).length,8);
for(const [i,[name,count]] of gates.entries())assert.ok(chart(2,'2-1',i).includes(name+' · 0 / '+count));
const rect={left:40,top:50,width:420,height:260};
assert.deepEqual(plot(rect,{detail:1,clientX:250,clientY:180}),{x:width/2,y:height/2});
assert.deepEqual(plot(rect,{detail:1,clientX:500,clientY:10}),{x:width,y:0});
assert.match(chart(0,'2-1',0,spawn(),null),/89\/71/);
