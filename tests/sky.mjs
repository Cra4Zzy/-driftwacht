import assert from 'node:assert/strict';
import {resetSkyTexture,projectSky,earth,earthPlate,depth,drawSky,drawRadarSky} from '../sky.js';
import {spawn,width,height,viewHeight,speed} from '../flight.js';
import {project} from '../minimap.js';
const start=spawn(),noop=()=>{};
let builds=0,painted;
globalThis.document={createElement(){
 builds++;
 return {getContext:()=>({drawImage:noop,fillRect:noop,createLinearGradient:()=>({addColorStop:noop})})};
}};
const c={save:noop,restore:noop,drawImage:(sky,...args)=>painted=args};
const sky={naturalWidth:1672,naturalHeight:941};
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-7,a+' != '+b);
for(const [w,h] of [[390,844],[844,390],[1920,1080],[3440,1440],[3840,2160]]){
 for(const z of [.75,1,1.5]){
  const pos=(x,y)=>projectSky(w,h,x,y,z);
  const a=pos(start.x,start.y),b=pos(start.x+speed,start.y+speed);
  near(a.x-b.x,speed*a.k);near(a.y-b.y,speed*a.k);
  assert.ok(a.k>0&&a.k<h/viewHeight*z*.18);
  near(a.width/a.height,1672/941);
  for(const x of [0,width,earth.x,start.x])for(const y of [0,height,earth.y,start.y]){
   const rect=pos(x,y);
   near(rect.x+rect.width*354/1672,w/2+(earth.x-x)*rect.k);
   near(rect.y+rect.height*459/941,h/2+(earth.y-y)*rect.k);
  }
  assert.deepEqual(pos(start.x,start.y),a);
  const centre=drawSky(c,sky,w,h,earth.x,earth.y,z);
  near(centre.x,w/2);near(centre.y,h/2);
  if(w/h<=2.4)assert.ok(w/2+(earth.x+earth.radius-width)*a.k<0);
 }
}
near(projectSky(890,610,6500,8300,1).x-projectSky(890,610,14900,9900,1).x,8400*depth*610/650);
drawRadarSky(c,sky,0,0,269,175);
const [x,y,w,h]=painted,radar=project(earth,269,175);
near(x+w*354/1672,radar.x);near(y+h*459/941,radar.y);
assert.ok(x>=0&&y>=0&&x+w<=269&&y+h<=175);
assert.equal(builds,1);
assert.ok(earthPlate.width<width&&earthPlate.height<height);
console.log('A-01 projection, radar alignment, zoom, edge flight and shared texture OK');
const loading={...sky,complete:false};
assert.equal(drawSky(c,loading,800,600,earth.x,earth.y,1),undefined);
drawRadarSky(c,loading,0,0,269,175);
assert.equal(builds,1);
loading.complete=true;
drawSky(c,loading,800,600,earth.x,earth.y,1);
assert.equal(builds,2);
resetSkyTexture(loading);
drawSky(c,loading,800,600,earth.x,earth.y,1);
drawRadarSky(c,loading,0,0,269,175);
assert.equal(builds,3);
