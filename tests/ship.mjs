import {pose} from '../ship.js';
import assert from 'node:assert/strict';
const frames=new Set();
for(let i=0;i<3600;i++){
 const a=i*Math.PI/1800;
 const {frame,dx,dy}=pose(a);
 const error=Math.acos(Math.min(1,(Math.cos(a)*dx+Math.sin(a)*dy)/Math.hypot(dx,dy)));
 assert.ok(error<Math.PI/50);
 frames.add(frame);
}
assert.equal(frames.size,64);
assert.deepEqual([0,1,2,3].map(i=>pose(i*Math.PI/2).frame),[16,32,48,0]);
