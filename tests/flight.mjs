import assert from 'node:assert/strict';
import {spawn,aim,advance,speed,width,height} from '../flight.js';
for(const hz of [30,60,144]){
 const p=spawn();
 aim(p,300,400,1);
 for(let i=0;i<hz;i++)advance(p,1/hz);
 assert.ok(Math.abs(Math.hypot(p.x-width/2,p.y-height/2)-speed)<1e-7);
 assert.ok(Math.abs(p.heading-Math.atan2(4,3))<1e-7);
 advance(p,1);
 assert.deepEqual([p.x,p.y,p.goal],[10800,6900,null]);
}
for(const dx of [-1,1])for(const dy of [-1,1]){
 const p=spawn();
 for(let i=0;i<4000;i++){
  aim(p,dx*300,dy*300,1);
  advance(p,1/60);
  assert.ok(p.x>=0&&p.x<=width&&p.y>=0&&p.y<=height);
 }
 assert.deepEqual([p.x,p.y],[dx>0?width:0,dy>0?height:0]);
}
for(const scale of [.75,1,1.5,2]){
 const p=spawn();
 aim(p,160*scale,0,scale);
 advance(p,.5);
 assert.equal(p.x,10660);
 assert.equal(p.goal,null);
}
