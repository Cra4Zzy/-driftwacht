import {readFileSync,existsSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
import {ships,modules,ammunition,rockets,drones,boosters} from '../daten.js';
// Every article and hull has a readable model and a printed picture.
const root=new URL('../',import.meta.url),hulls=Object.keys(ships).filter(id=>ships[id].sprite&&id!=='k2');
const ids=[...hulls,...[modules,ammunition,rockets,drones,boosters].flatMap(o=>Object.keys(o))];
const shapes=new Set();
for(const id of ids){
 assert.ok(existsSync(new URL('assets/module/'+id+'.webp',root)),id);
 const raw=gunzipSync(readFileSync(new URL('assets/modelle/'+id+'.bin',root))),n=raw.readUInt32LE(0),head=JSON.parse(raw.toString('utf8',4,4+n));
 const size=head.wide?4:2,start=4+n+head.vertices*16;
 assert.equal((4+n)%4,0,id);assert.equal(raw.length,start+head.indices*size,id);assert.equal(head.base.length,76);assert.equal(head.kind.length,76);
 for(let i=start;i<raw.length;i+=size)assert.ok((size===4?raw.readUInt32LE(i):raw.readUInt16LE(i))<head.vertices,id);
 shapes.add(head.vertices+'/'+head.indices);
}
assert.equal(shapes.size,ids.length,'no article is a recoloured copy');
// Muzzles and jets sit inside the printed flight view, and where the models have them.
for(const id of [...hulls,'k2']){
 const {span,nozzles=[],sides=[],centre,racks}=ships[id].sprite;for(const [x,y] of [...nozzles,...sides,centre,racks])assert.ok(Math.hypot(x,y)<span/2,id);
 const raw=gunzipSync(readFileSync(new URL('assets/modelle/'+(id==='k2'?'k2-waffen':id)+'.bin',root))),head=JSON.parse(raw.toString('utf8',4,4+raw.readUInt32LE(0)));
 const want={m:centre,w1:racks,...Object.fromEntries(sides.flatMap((p,i)=>[['a'+(i+1),p],['b'+(i+1),p]]))};
 for(const [name,point] of Object.entries(want))assert.deepEqual(head.tips[name],point,id+' '+name);
 assert.equal(Object.values(head.groups).reduce((n,g)=>n+g[1],0),head.indices,id);
}
console.log('Modelle,',ids.length,'Teile OK');
