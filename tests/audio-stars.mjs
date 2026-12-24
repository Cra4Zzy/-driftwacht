import assert from 'node:assert/strict';
import {starSample,luminosity} from '../stars.js';
import {snapshot,combatSounds,sounds,createSectorAudio} from '../sector-audio.js';
import fs from 'node:fs';
const points=starSample(12,169,1.15);
assert.deepEqual(points,starSample(12,169,1.15));
assert.ok(points.filter(s=>s.twinkle).length<points.length/6);
for(const s of points){
 const values=Array.from({length:80},(_,i)=>luminosity(s,i/10));
 assert.ok(values.every(a=>a>=s.alpha*.51&&a<=s.alpha+1e-9));
 assert.equal(new Set(values).size>1,s.twinkle);
}
for(const file of [...Object.values(sounds),'erde-ambient.ogg']){
 const data=fs.readFileSync(new URL('../assets/audio/'+file,import.meta.url));
 assert.equal(data.subarray(0,4).toString(),'OggS');
}
const m={x:100,y:20,hp:60},distant={x:3000,y:3000,hp:80};
const state={ammo:1000,pilotHull:2000,pilotShield:1000,mobs:[m,distant]},p={x:0,y:0};
let before=snapshot(state);
state.ammo--;m.pulse={landed:false};assert.deepEqual(combatSounds(before,state,p).map(e=>e[0]),['laser']);
before=snapshot(state);m.pulse.landed=true;m.hp=0;distant.hp=0;
assert.deepEqual(combatSounds(before,state,p).map(e=>e[0]),['impact','explosion']);
before=snapshot(state);m.reply={age:0};state.pilotShield-=10;
assert.deepEqual(combatSounds(before,state,p).map(e=>e[0]),['hiss','impact']);
assert.deepEqual(combatSounds(snapshot(state),state,p),[]);
console.log('Stable star positions, staggered twinkle, 11 audio files and combat triggers OK');
// The 4 MB pattern is built once per layer, however long the flight lasts.
import {createStars} from '../stars.js';
{
 const noop=()=>{},drawn=[];let built=0;
 const pen={save:noop,restore:noop,beginPath:noop,fill:noop,arc:(x,y)=>drawn.push([x,y])};
 globalThis.document={createElement:()=>({getContext:()=>pen})};
 const layer=createStars({createPattern:()=>{built++;return {}}},12,118,1.05,.18);
 for(let i=0;i<500;i++)layer.pattern;
 assert.equal(built,1);
 drawn.length=0;layer.twinkle(pen,1,5000,3000,1040,650);const a=[...drawn];
 drawn.length=0;layer.twinkle(pen,1,5010,3000,1040,650);
 assert.ok(a.length>20&&a.every(([x,y])=>x>=-520&&x<520&&y>=-325&&y<325));
 // Ten units of travel shift every star that stays in view by exactly ten.
 assert.ok(a.filter(([x])=>x>-505).every(([x,y])=>drawn.some(([u,v])=>Math.abs(u-x+10)<1e-6&&Math.abs(v-y)<1e-6)));
}
