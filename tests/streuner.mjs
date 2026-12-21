import assert from 'node:assert/strict';
import {patrol,npcPose,createStreuner} from '../streuner.js';
import {sourceRect} from '../ship.js';
import {spawn} from '../flight.js';
const frames=new Set();
for(let i=0;i<1900;i++){
 const a=patrol(i/100),b=patrol(i/100+.001);
 const {frame,dx,dy}=npcPose(a.heading);
 frames.add(frame);
 const distance=Math.hypot(b.x-a.x,b.y-a.y);
 assert.ok(((b.x-a.x)*dx+(b.y-a.y)*dy)/distance/Math.hypot(dx,dy)>Math.cos(7.1*Math.PI/180));
 for(const hd of [true,false]){
  const [x,y,w,h]=sourceRect(frame,hd);
  assert.ok(Math.max(x+w,y+h)<=(hd?3072:2048));
 }
}
assert.equal(frames.size,64);
assert.ok(Math.hypot(patrol(19).x-patrol(0).x,patrol(19).y-patrol(0).y)<1e-8);
assert.deepEqual([0,1,2,3].map(i=>npcPose(i*Math.PI/2).frame),[16,32,48,0]);
globalThis.Image=class {naturalWidth=2048;async decode(){}};
const npc=createStreuner(),pilot=spawn(),view={pilot,w:900,h:650,zoom:1,dpr:1,scale:1};
const draws=[],ctx={save(){},resetTransform(){},restore(){},drawImage(img,...args){draws.push([img.src,...args])}};
assert.equal(npc.draw(ctx,view),true);
assert.equal(draws[0][3],256);
await Promise.resolve();
assert.equal(npc.draw(ctx,view),true);
assert.equal(draws[1][3],768);
assert.equal(draws[1][7],151);
pilot.x=0;
assert.equal(npc.draw(ctx,view),false);
assert.equal(draws.length,2);
npc.close();
