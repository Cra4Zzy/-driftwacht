import assert from 'node:assert/strict';
import {patrol,plumeOrigin} from '../streuner.js';
import {pose,sourceRect} from '../ship.js';
const frames=new Set();
for(let i=0;i<1900;i++){
 const a=patrol(i/100),b=patrol(i/100+.001);
 const {frame,dx,dy}=pose(a.heading);
 frames.add(frame);
 const distance=Math.hypot(b.x-a.x,b.y-a.y);
 assert.ok(((b.x-a.x)*dx+(b.y-a.y)*dy)/distance/Math.hypot(dx,dy)>.997);
 for(const side of [-1,1])for(const rear of [false,true]){
  const [x,y]=plumeOrigin(dx,dy,side,rear);
  assert.ok(Math.hypot(x,y)<7);
  const z=rear?1.04:-.62;
  const forward=x*dx+(y+z*Math.sqrt(.51))*dy/.49;
  assert.ok(Math.abs(forward-(rear?-5.04:.27))<1e-8);
 }
 for(const hd of [true,false]){
  const [x,y,w,h]=sourceRect(frame,hd);
  assert.ok(Math.max(x+w,y+h)<=(hd?3072:2048));
 }
}
assert.equal(frames.size,64);
assert.ok(Math.hypot(patrol(19).x-patrol(0).x,patrol(19).y-patrol(0).y)<1e-8);
