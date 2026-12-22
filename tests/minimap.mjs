import assert from 'node:assert/strict';
import {width,height,unit,spawn,aim,advance,speed} from '../flight.js';
import {layout,initialState,drawDeck} from '../deck.js';
import {createMinimap,destination,project,coordinates} from '../minimap.js';

import {station} from '../station.js';
let zone;
const noop=()=>{},ctx=new Proxy({ellipse:(...args)=>{zone=args},createLinearGradient:()=>({addColorStop:noop})},
 {get:(target,key)=>target[key]??noop});
const p=spawn();
assert.equal(coordinates(p),'90/70');
for(const [w,h] of [[320,568],[390,844],[568,320],[844,390],[1080,560],[1366,768],[1916,932],[3440,1440]]){
 const layoutNow=layout(w,h),state=initialState('erde',layoutNow.compact);
 const regions=()=>drawDeck(ctx,{}, {},layoutNow,state);
 state.map=false;
 assert.ok(!regions().some(b=>b.id==='navigate'));
 state.map=true;
 const map=regions().find(b=>b.id==='navigate');
 assert.ok(map.width>0&&map.height>0);
 const rect={...map,top:map.y};
 const target=(u,v)=>destination(rect,rect.left+rect.width*u,rect.top+rect.height*v);
 assert.deepEqual(target(0,0),{x:0,y:0});
 assert.deepEqual(target(1,1),{x:width,y:height});
 assert.deepEqual(target(-1,2),{x:0,y:height});
 assert.deepEqual(target(1,0),{x:width,y:0});
 for(const [u,v] of [[.5,.5],[.12,.88],[.8,.13]]){
  const goal=target(u,v),point=project(goal,map.width,map.height);
  assert.ok(Math.abs(point.x-map.width*u)<1e-8&&Math.abs(point.y-map.height*v)<1e-8);
  assert.ok(Math.abs(goal.x-width*u)<1e-8&&Math.abs(goal.y-height*v)<1e-8);
 }
 state.help=true;
 assert.ok(!regions().some(b=>b.id==='navigate'));
}
for(const hz of [30,60,144]){
 const pilot=spawn();
 pilot.goal={x:width,y:0};
 for(let i=0;i<hz;i++)advance(pilot,1/hz);
 assert.ok(Math.abs(Math.hypot(pilot.x-p.x,pilot.y-p.y)-speed)<1e-6);
 pilot.goal={x:0,y:height};
 for(let i=0;i<80*hz&&pilot.goal;i++)advance(pilot,1/hz);
 assert.equal(pilot.goal,null);
 assert.equal(coordinates(pilot),'0/130');
 pilot.goal={x:width,y:0};
 aim(pilot,unit,-unit,1);advance(pilot,1);
 assert.equal(coordinates(pilot),'1/129');
 assert.equal(pilot.goal,null);
}
console.log('Minimap projection, map bounds, rerouting and stops OK');

// Exercise the actual click handler, including fractional CSS offsets and a 2x surface.
const layer={style:{},setAttribute:noop,getContext:()=>ctx};
globalThis.document={createElement:()=>layer};
const pilot=spawn();
const nav=createMinimap({append:noop},target=>{pilot.goal=target});
delete globalThis.document;
const regions=drawDeck(ctx,{}, {},layout(1916,932),initialState('erde',false));
const viewport=regions.find(r=>r.id==='navigate');
const rect={...viewport,left:45.25,top:98.75};
const button={setAttribute(k,v){this[k]=v},getBoundingClientRect:()=>rect};
nav.bind(regions,button,2);
nav.update(pilot);
assert.equal(layer.width,Math.round(viewport.width*2));
assert.match(button['aria-label'],/POS 90\/70/);
nav.select({clientX:rect.left+.8*rect.width,clientY:rect.top+.2*rect.height,detail:1});
assert.match(button['aria-label'],/Ziel 168\/26/);
advance(pilot,1);nav.update(pilot);
assert.match(button['aria-label'],/POS 93\/68/);
nav.bind([],null,2);
assert.ok(layer.hidden);
advance(pilot,1);nav.update(pilot);
nav.bind(regions,button,1);
assert.match(button['aria-label'],/POS 96\/66.*Ziel 168\/26/);
nav.select({clientX:rect.left+rect.width/2,clientY:rect.top+rect.height/2,detail:1});
advance(pilot,3.3);nav.update(pilot);
assert.equal(pilot.goal,null);
assert.match(button['aria-label'],/POS 105\/65 · Flugziel/);
button.onkeydown({key:'ArrowRight',preventDefault:noop});
nav.select({detail:0});
assert.ok(Math.hypot(pilot.goal.x-10600,pilot.goal.y-6500)<1e-8);
const base=project(station,rect.width,rect.height);
assert.deepEqual(zone.slice(0,4),[base.x,base.y,station.radius*rect.width/width,station.radius*rect.height/height]);
nav.select({clientX:rect.left+base.x+1,clientY:rect.top+base.y,detail:1});
assert.deepEqual(pilot.goal,{x:station.x,y:station.y});
nav.close();
console.log('Live coordinates, clicks, keyboard, 2x density and minimization OK');
