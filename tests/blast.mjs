import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createStreuner} from '../streuner.js';
import {respawnDelay} from '../traffic.js';

const file=readFileSync(new URL('../assets/npc/blast.webp',import.meta.url));
assert.equal(file.toString('ascii',12,16),'VP8X');
assert.equal(file.readUIntLE(24,3)+1,8*320);
assert.equal(file.readUIntLE(27,3)+1,5*320);
globalThis.Image=class {naturalWidth=2560;async decode(){}};
globalThis.document={createElement:()=>({getContext:()=>({})})};
const npc=createStreuner(),m=npc.state.mobs[0];
npc.state.mobs=[m];
Object.assign(m,{x:14800,y:5600,hp:0});
const view={pilot:{x:m.x,y:m.y},w:900,h:650,dpr:1,zoom:1,scale:1};
const noop=()=>{},frames=[];
const ctx={save:noop,restore:noop,translate:noop,rotate:noop,fillRect:noop,
 createRadialGradient:()=>({addColorStop:noop}),
 drawImage(img,x,y,w,h){
  assert.match(img.src,/blast\.webp/);
  assert.equal(w,320);assert.equal(h,320);
  frames.push(y/320*8+x/320);
 }};
for(let i=0;i<40;i++){
 m.respawn=respawnDelay-(i+.5)*1.18/40;
 assert.ok(npc.draw(ctx,view));
 assert.equal(npc.select(450,325),false);
}
assert.deepEqual(frames,Array.from({length:40},(_,i)=>i));
m.respawn=respawnDelay-1.19;
assert.equal(npc.draw(ctx,view),false);
assert.equal(frames.length,40);
m.respawn=respawnDelay-.57;
view.pilot.x=m.x+541;
assert.ok(npc.draw(ctx,view));
console.log('Explosion atlas, 40 frames, viewport edge, expiry and targeting OK');
