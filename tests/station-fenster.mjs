import assert from 'node:assert/strict';
import {dockMarkup} from '../dock.js';
import {spot,createGates,gateSpan} from '../gates.js';
import {ores,orePrices} from '../daten.js';
const hold=[40,25,12,3,2,0,7],html=dockMarkup({profile:{hold},credits:8920000,load:{cargo:82,limit:600}});
const total=hold.reduce((s,n,i)=>s+n*orePrices[i],0);
assert.ok(html.includes('Alles verkaufen · '+total.toLocaleString('de-DE')));
assert.equal((html.match(/data-sell="\d"/g)||[]).length,orePrices.filter(Boolean).length,'Xenomit is not for sale');
assert.ok(!html.includes(ores[6]));assert.match(html,/data-sell="5" disabled/);assert.equal((html.match(/kammer voll/g)||[]).length,5);
assert.match(dockMarkup({profile:{hold:hold.map(()=>0)},credits:0,load:{cargo:0,limit:100}}),/class="hebel" data-sell="alle" disabled/);
// Live lights sit on the printed body: forward at a quarter turn points right, up points up.
const near=(a,b)=>a.forEach((v,i)=>assert.ok(Math.abs(v-b[i])<1e-9));
near(spot([1,0,0],.25),[1/gateSpan,0]);near(spot([1,0,0],0),[0,-.7/gateSpan]);near(spot([1,0,0],0,.93),[0,-.93/gateSpan]);assert.ok(spot([0,0,1],.3)[1]<0);
globalThis.Image=class{naturalWidth=1536};
for(const style of ['ring','klaue','bahn']){
 let images=0;const c=new Proxy({},{get:(o,k)=>k==='drawImage'?()=>images++:k==='createRadialGradient'?()=>({addColorStop(){}}):()=>{},set:()=>true});
 const g=createGates(()=>{},style),p={sector:'A-01',x:18900,y:11300};
 assert.ok(g.draw(c,p,1440,900,1,1234,.5));g.over(c,p,1440,900,1);assert.equal(images,style==='bahn'?2:1);
 assert.ok(!g.draw(c,{...p,x:0,y:0},1440,900,1,0));
}
console.log('Stationsfenster und Sprungtore OK');
