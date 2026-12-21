import assert from 'node:assert/strict';
import {createSectorAudio} from '../sector-audio.js';
const listeners={},started=[],stopped=[],requests=[],music=[];
const noop=()=>{},gain=()=>({value:0,cancelScheduledValues:noop,setTargetAtTime(v){this.value=v}});
globalThis.document={hidden:false,addEventListener(key,fn){listeners[key]=fn}};
globalThis.window={addEventListener(key,fn){listeners[key]=fn}};
globalThis.Audio=class{
 constructor(url){this.url=url;this.paused=true;music.push(this)}
 async play(){this.paused=false}
 pause(){this.paused=true}
};
globalThis.AudioContext=class{
 state='running';currentTime=0;destination={};
 createGain(){return {gain:gain(),connect:noop,disconnect:noop}}
 createBufferSource(){return {connect:noop,disconnect:noop,start(){started.push(this)},stop(){stopped.push(this);this.onended?.()}}}
 async resume(){}
 async decodeAudioData(buf){return buf}
};
globalThis.fetch=async url=>{requests.push(url);return {ok:true,arrayBuffer:async()=>url}};
const audio=createSectorAudio();
audio.open('erde');await new Promise(r=>setTimeout(r,40));
assert.equal(music.length,1);assert.equal(music[0].paused,false);
assert.equal(music[0].loop,true);assert.equal(requests.length,10);
audio.movement(1);
assert.deepEqual(started.map(s=>s.buffer.split('/').at(-1)),['03_Energieschub.ogg','08_Flug.ogg','09_Flug_Loop.ogg']);
assert.equal(started[2].loop,true);
audio.movement(.7);assert.equal(started.length,3);
audio.play('laser');assert.match(started[3].buffer,/01_Laser/);
document.hidden=true;listeners.visibilitychange();
assert.equal(music[0].paused,true);assert.equal(stopped.length,4);
audio.play('laser');audio.movement(1);assert.equal(started.length,4);
document.hidden=false;listeners.visibilitychange();await new Promise(r=>setTimeout(r,40));
assert.equal(music[0].paused,false);
audio.close();await new Promise(r=>setTimeout(r,1600));
assert.equal(music[0].paused,true);assert.equal(music[0].volume,0);
audio.open('mars');await new Promise(r=>setTimeout(r,60));
assert.equal(music[0].paused,true);
audio.close();
console.log('Audio unlock and preload, engine loop, combat playback, visibility and menu lifecycle OK');
