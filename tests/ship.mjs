import {pose,nozzle,sourceRect,shipPixels,drawShip} from '../ship.js';
import assert from 'node:assert/strict';
const frames=new Set();
for(let i=0;i<3600;i++){
 const a=i*Math.PI/1800;
 const {frame,dx,dy}=pose(a);
 const error=Math.acos(Math.min(1,(Math.cos(a)*dx+Math.sin(a)*dy)/Math.hypot(dx,dy)));
 assert.ok(error<Math.atan(Math.tan(Math.PI/64)/.7)+1e-8);
 frames.add(frame);
}
assert.equal(frames.size,64);
assert.deepEqual([0,1,2,3].map(i=>pose(i*Math.PI/2).frame),[16,32,48,0]);

const pages=Array.from({length:4},()=>({naturalWidth:3072}));
const preview={naturalWidth:2048};
for(const hd of [true,false]){
 const seen=new Set();
 for(const frame of frames){
  const [x,y,w,h]=sourceRect(frame,hd);
  const group=hd?Math.floor(frame/16):0;
  const dim=hd?3072:2048;
  assert.ok(x>=0&&y>=0&&x+w<=dim&&y+h<=dim);
  seen.add([group,x,y].join(','));
  const pilot={heading:Math.atan2(-Math.cos(frame*Math.PI/32)*.7,Math.sin(frame*Math.PI/32))};
  const ctx={canvas:{width:1363,height:936},save(){},restore(){},resetTransform(){},
   drawImage(image,...coords){
    assert.equal(image,hd?pages[group]:preview);
    assert.deepEqual(coords,[x,y,w,h,562,348,240,240]);
   }};
  drawShip(ctx,{preview,pages:hd?pages:[]},pilot,240);
 }
 assert.equal(seen.size,64);
}
for(const [w,h] of [[500,430],[820,650],[1363,936],[1920,1080],[3840,2160],[390,844]]){
 for(const dpr of [1,1.25,1.5,2,3]){
  for(const z of [.75,1,1.5]){
   const pixels=shipPixels(w,h,z,dpr);
   assert.ok(pixels>0&&pixels<=768&&Number.isInteger(pixels));
  }
 }
}
assert.equal(shipPixels(820,650,1,1),222);
assert.equal(shipPixels(500,430,1,1),147);
assert.equal(shipPixels(1920,1080,1.5,2),768);

// Undo the camera projection. Both jets must be equidistant from the spine
// and behind the pilot throughout a turn.
for(const frame of frames){
 const angle=frame*Math.PI/32, p=.7;
 const dx=Math.sin(angle),dy=-Math.cos(angle)*p;
 for(const side of [-1,1]){
  const [x,y]=nozzle(dx,dy,side);
  const flatY=(y+.53*Math.sqrt(.51))/p;
  assert.ok(Math.abs(x*dx+flatY*dy/p+6.0586)<1e-8);
  assert.ok(Math.abs(flatY*dx-x*dy/p-.34*side)<1e-8);
 }
}
