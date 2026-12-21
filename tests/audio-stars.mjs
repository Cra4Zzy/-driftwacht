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
