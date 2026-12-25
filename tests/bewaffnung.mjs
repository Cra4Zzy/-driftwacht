import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {ships,modules} from '../daten.js';
import {loadout,parts,muzzles,rack,fittings,everything} from '../fittings.js';
import {plan} from '../waffenplan.js';
const gear=(ship,types,rockets=0)=>({active:0,profile:{ship,rockets:{r310:rockets,plt26:0}},
 sets:[{lasers:Array(ships[ship].lasers).fill(null).map((_,i)=>types[i]?{type:types[i],...modules[types[i]]}:null)}]});
const look=(...a)=>{const l=loadout(gear(...a));return [l.pairs,l.centre,l.rockets]};
const many=(type,n)=>Array(n).fill(type);
// Bare, first pair, second pair from half of the slots, heavy gun with enough LF-3.
assert.deepEqual(look('phoenix',[]),[0,false,false]);
assert.deepEqual(look('phoenix',['lf1'],20),[1,false,true]);
assert.deepEqual(look('phoenix',['lf3']),[1,true,false]);
assert.deepEqual(look('liberator',many('lf1',2)),[1,false,false]);
assert.deepEqual(look('liberator',many('lf1',3)),[2,false,false]);
assert.deepEqual(look('liberator',['lf3','lf3','lf1']),[2,true,false]);
assert.deepEqual(look('nostromo',many('lf2',3)),[2,false,false]);
assert.deepEqual(look('bigboy',many('lf1',3)),[1,false,false]);
assert.deepEqual(look('bigboy',many('lf3',4)),[2,true,false]);
assert.deepEqual(look('k2',many('lf1',15)),[2,false,false]);
assert.deepEqual(look('k2',many('lf3',7)),[1,false,false]);
assert.deepEqual(look('k2',many('lf3',8),1),[2,true,true]);
// Every part of every hull is printed in 64 views inside its sheet. Shots leave from visible guns only.
const calls=[],ctx={canvas:{width:512,height:512},save(){},restore(){},resetTransform(){},drawImage(...a){calls.push(a)}};
for(const [id,ship] of Object.entries(ships))if(ship.sprite){
 const names=Object.keys(plan[id].parts).sort(),pairs=ship.sprite.sides?.length||0;
 assert.deepEqual(names,(id==='k2'?['h','m','w']:parts({pairs,centre:true,rockets:true})).sort(),id);
 const sheet=readFileSync(new URL('../assets/ships/'+id+'-waffen.webp',import.meta.url));assert.equal(sheet.toString('latin1',8,12),'WEBP',id);
 for(const name of names){
  assert.equal(plan[id].parts[name].length,384,id+name);
  for(let i=0;i<384;i+=6){const [x,y,w,h,l,t]=plan[id].parts[name].slice(i,i+6);assert.ok(x>=0&&y>=0&&x+w<=2048&&l+w<=plan[id].cell&&t+h<=plan[id].cell&&(name[0]==='h'||w>2),id+name+i/6);
   // Nothing is cut off at the edge of the view.
   if(w>2)assert.ok(l>0&&t>0&&l+w<plan[id].cell&&t+h<plan[id].cell,id+name+' Rand')}
 }
 const atlas={id,guns:{naturalWidth:2048},barrels:{naturalWidth:2048}};
 for(let i=0;i<64;i++){
  const heading=i*Math.PI/32;calls.length=0;fittings(ctx,everything,heading,256,atlas);assert.equal(calls.length,id==='k2'?7:pairs*2+2,id);
  assert.equal(muzzles({pairs:0,centre:false},heading,id).length,0);
  const all=muzzles(everything,heading,id);assert.equal(all.length,(id==='k2'?2:pairs)+1);
  for(const p of [...all.flat(),rack(heading,id,0),rack(heading,id,1)])assert.ok(p.every(Number.isFinite)&&Math.hypot(...p)<ship.sprite.span/2,id);
 }
}
console.log('Sichtbare Waffen OK');
