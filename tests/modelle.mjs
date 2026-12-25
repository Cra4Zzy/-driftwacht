import {readFileSync,existsSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
import {ships,modules,ammunition,rockets,drones,boosters,droneLevels} from '../daten.js';
// Hulls have a readable model, every article its turning sheet, every drone all six levels.
const root=new URL('../',import.meta.url),hulls=Object.keys(ships).filter(id=>ships[id].sprite&&id!=='k2'),has=f=>assert.ok(existsSync(new URL(f,root)),f);
const size=f=>{const d=readFileSync(new URL(f,root)),k=d.toString('latin1',12,16);return k==='VP8X'?[1+d.readUIntLE(24,3),1+d.readUIntLE(27,3)]:k==='VP8L'?[1+(d.readUInt16LE(21)&0x3fff),1+((d.readUInt32LE(21)>>14)&0x3fff)]:[d.readUInt16LE(26)&0x3fff,d.readUInt16LE(28)&0x3fff]};
const goods=[modules,ammunition,rockets,boosters].flatMap(o=>Object.keys(o));
for(const id of goods){has('assets/module/'+id+'.webp');assert.deepEqual(size('assets/dreh/'+id+'.webp'),[2048,2048],id);assert.deepEqual(size('assets/dreh/'+id+'-weg.webp'),[384,384],id)}
for(const id of Object.keys(drones)){has('assets/module/'+id+'.webp');for(let n=1;n<=droneLevels.length;n++){has('assets/module/'+id+'-'+n+'.webp');assert.deepEqual(size('assets/dreh/'+id+'-'+n+'.webp'),[2048,1024],id+n)}}
assert.deepEqual(size('assets/ships/drohnen.webp'),[32*96,24*96]);
for(const id of hulls){
 has('assets/module/'+id+'.webp');
 // New ships are printed: hull sheet, weapon parts and the ways for smooth turning.
 if(ships[id].sprite.printed){assert.deepEqual(size('assets/ships/'+id+'.webp'),[4096,4096],id);assert.deepEqual(size('assets/ships/'+id+'-weg.webp'),[512,512],id);continue}
 const raw=gunzipSync(readFileSync(new URL('assets/modelle/'+id+'.bin',root))),n=raw.readUInt32LE(0),head=JSON.parse(raw.toString('utf8',4,4+n));
 const wide=head.wide?4:2,start=4+n+head.vertices*16;
 assert.equal((4+n)%4,0,id);assert.equal(raw.length,start+head.indices*wide,id);assert.equal(head.base.length,76);assert.equal(head.kind.length,76);
 for(let i=start;i<raw.length;i+=wide)assert.ok((wide===4?raw.readUInt32LE(i):raw.readUInt16LE(i))<head.vertices,id);
}
// Muzzles and jets sit inside the printed flight view, and where the models have them.
for(const id of [...hulls,'k2']){
 const {span,nozzles=[],sides=[],centre,racks}=ships[id].sprite;for(const [x,y] of [...nozzles,...sides,centre,racks])assert.ok(Math.hypot(x,y)<span/2,id);
 if(ships[id].sprite.printed)continue;
 const raw=gunzipSync(readFileSync(new URL('assets/modelle/'+(id==='k2'?'k2-waffen':id)+'.bin',root))),head=JSON.parse(raw.toString('utf8',4,4+raw.readUInt32LE(0)));
 const want={m:centre,w1:racks,...Object.fromEntries(sides.flatMap((p,i)=>[['a'+(i+1),p],['b'+(i+1),p]]))};
 for(const [name,point] of Object.entries(want))assert.deepEqual(head.tips[name],point,id+' '+name);
 assert.equal(Object.values(head.groups).reduce((n,g)=>n+g[1],0),head.indices,id);
}
console.log('Modelle,',hulls.length,'Schiffe,',goods.length,'Teile OK');
