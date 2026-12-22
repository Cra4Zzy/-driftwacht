import assert from 'node:assert/strict';
import {spawn,aim,advance,speed,width,height} from '../flight.js';
const start=spawn();
for(const hz of [30,60,144]){
 const p=spawn();
 aim(p,300,400,1);
 for(let i=0;i<hz;i++)advance(p,1/hz);
 assert.ok(Math.abs(Math.hypot(p.x-start.x,p.y-start.y)-speed)<1e-7);
 assert.ok(Math.abs(p.heading-Math.atan2(4,3))<1e-7);
 advance(p,1);
 assert.deepEqual([p.x,p.y,p.goal],[start.x+300,start.y+400,null]);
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
 assert.ok(p.x<start.x+160);
 advance(p,.3);
 assert.equal(p.x,start.x+160);
 assert.equal(p.goal,null);
}

// Braking starts at the same distance at every frame rate, and the final
// coordinate is reached without overshoot or a residual goal.
import {remaining,brakeDistance,braking} from '../flight.js';
assert.equal(speed,300);
assert.equal(brakeDistance,56.25);
for(const hz of [30,60,144]){
 const p=spawn(),goal={x:p.x+640,y:p.y};
 p.goal=goal;
 let elapsed=0,previous=Infinity,previousSpeed=speed;
 while(p.goal){
  const before=p.x;
  advance(p,1/hz);
  elapsed+=1/hz;
  const left=goal.x-p.x,v=(p.x-before)*hz;
  assert.ok(left>=0&&left<=previous);
  assert.ok(v<=previousSpeed+1e-6);
  previous=left;previousSpeed=v;
 }
 assert.equal(p.x,goal.x);
 assert.ok(Math.abs(elapsed-(640/speed+speed/(2*braking)))<=1/hz+1e-8);
}
for(const distance of [.01,1,16,64,100,1000]){
 const a=remaining(distance,.1),b=remaining(remaining(distance,.04),.06);
 assert.ok(Math.abs(a-b)<1e-8);
 assert.ok(a>=0&&a<=distance);
}
