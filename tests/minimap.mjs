import assert from 'node:assert/strict';
import {width,height,unit,spawn,aim,advance,speed} from '../flight.js';
import {createMinimap,destination,project,coordinates,snap} from '../minimap.js';
import {station} from '../station.js';
let zone;
const noop=()=>{},ctx=new Proxy({ellipse:(...args)=>{zone=args},createLinearGradient:()=>({addColorStop:noop})},
 {get:(target,key)=>target[key]??noop});
const p=spawn();
assert.equal(coordinates(p),'89/71');
for(const [w,h] of [[150,92],[240,149],[323,200],[500,310]]){
 const rect={left:10.5,top:20.25,width:w,height:h};
 const target=(u,v)=>destination(rect,rect.left+w*u,rect.top+h*v);
 assert.deepEqual(target(0,0),{x:0,y:0});assert.deepEqual(target(1,1),{x:width,y:height});
 assert.deepEqual(target(-1,2),{x:0,y:height});assert.deepEqual(target(1,0),{x:width,y:0});
 for(const [u,v] of [[.5,.5],[.12,.88],[.8,.13]]){
  const goal=target(u,v),point=project(goal,w,h);
  assert.ok(Math.abs(point.x-w*u)<1e-8&&Math.abs(point.y-h*v)<1e-8);
 }
 // Markers attract nearby clicks, but only in their own sector.
 const at=project(station,w,h),near=target((at.x+1)/w,at.y/h);
 assert.deepEqual(snap(near,{sector:'A-01'},w,h),{x:station.x,y:station.y});
 assert.deepEqual(snap(near,{sector:'A-02'},w,h),near);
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

// Exercise the actual click and key handlers, including fractional CSS offsets and a 2x surface.
const layer={style:{},setAttribute:noop,getContext:()=>ctx,getBoundingClientRect:()=>rect};
globalThis.document={createElement:()=>layer};
const pilot=spawn(),label={},rect={left:45.25,top:98.75,width:323,height:200};
const button={append:noop,clientWidth:323,clientHeight:200,setAttribute(k,v){this[k]=v},getBoundingClientRect:()=>rect};
const nav=createMinimap(button,label,{},target=>{pilot.goal=target});
nav.update(pilot);nav.resize(2);
assert.equal(layer.width,646);
assert.equal(label.textContent,'A-01  ·  89/71');
button.onclick({clientX:rect.left+.8*rect.width,clientY:rect.top+.2*rect.height,detail:1});
assert.match(button['aria-label'],/Ziel 168\/26/);
advance(pilot,1);nav.update(pilot);
assert.match(button['aria-label'],/Position 92\/69/);
button.onclick({clientX:rect.left+rect.width/2,clientY:rect.top+rect.height/2,detail:1});
advance(pilot,6);nav.update(pilot);
assert.equal(pilot.goal,null);
button.onkeydown({key:'ArrowRight',preventDefault:noop});button.onclick({detail:0});
assert.ok(Math.hypot(pilot.goal.x-10600,pilot.goal.y-6500)<1e-8);
const base=project(station,rect.width,rect.height);
assert.deepEqual(zone.slice(0,4),[base.x,base.y,station.radius*rect.width/width,station.radius*rect.height/height]);
nav.close();delete globalThis.document;
console.log('Live coordinates, clicks, keyboard, marker snapping and 2x density OK');
