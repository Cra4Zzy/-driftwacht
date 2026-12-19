let ctx,bus;
const music=new Audio(new URL('./assets/audio/ambient.mp3',import.meta.url));music.loop=true;music.preload='none';
const voices=Array.from({length:6},()=>{const a=new Audio(new URL('./assets/audio/laser.mp3',import.meta.url));a.preload='auto';return a});let cursor=0;
const thrust=new Audio(new URL("./assets/audio/thrust.ogg",import.meta.url));thrust.loop=true;thrust.preload="auto";thrust.volume=0;let thrustLevel=0,unlocked=false,thrustPending=false;
let prefs={music:.22,sfx:.55,engine:.40,muted:false};try{Object.assign(prefs,JSON.parse(localStorage.getItem('space-audio')||'{}'))}catch{}
function sync(){if(bus)bus.gain.value=prefs.muted?0:prefs.sfx;music.volume=prefs.muted?0:prefs.music;for(const a of voices)a.volume=prefs.muted?0:prefs.sfx;try{localStorage.setItem('space-audio',JSON.stringify(prefs))}catch{}}
export function laserSound(id=0){if(prefs.muted||!prefs.sfx)return;const a=voices[cursor++%voices.length];a.preservesPitch=false;a.playbackRate=[1,1.24,.82,.72,1.4,.62,1.67,.88,1.12,1.52,.76,.55][id]??1;a.currentTime=0;a.play().catch(()=>{});}
const panel=document.createElement('div');panel.id='audioControls';panel.innerHTML='<button id="audioToggle" title="Audio-Einstellungen">♫ AUDIO</button><div id="audioOptions" hidden><label>Musik <input id="musicVolume" type="range" min="0" max="100"></label><label>Effekte <input id="sfxVolume" type="range" min="0" max="100"></label><label>Triebwerk <input id="engineVolume" type="range" min="0" max="100"></label><button id="audioMute">TON AUS</button></div>';document.body.append(panel);
const q=id=>document.getElementById(id);q('engineVolume').value=prefs.engine*100;q('engineVolume').oninput=e=>{prefs.engine=+e.target.value/100;refresh()};q('musicVolume').value=prefs.music*100;q('sfxVolume').value=prefs.sfx*100;function refresh(){sync();q('audioMute').textContent=prefs.muted?'TON AN':'TON AUS';}q('audioToggle').onclick=()=>q('audioOptions').hidden=!q('audioOptions').hidden;q('musicVolume').oninput=e=>{prefs.music=+e.target.value/100;refresh()};q('sfxVolume').oninput=e=>{prefs.sfx=+e.target.value/100;refresh()};q('audioMute').onclick=()=>{prefs.muted=!prefs.muted;refresh()};refresh();
function ensureThrust(){
 if(!unlocked||!thrust.paused||thrustPending)return;
 thrustPending=true;thrust.play().catch(()=>{}).finally(()=>{thrustPending=false});
}
function start(){
 if(globalThis.AudioContext&&!ctx){
  try{ctx=new AudioContext();bus=ctx.createGain();bus.connect(ctx.destination)}catch{}
 }
 if(ctx?.state==='suspended')ctx.resume().catch(()=>{});
 unlocked=true;ensureThrust();if(music.paused)music.play().catch(()=>{});}
document.addEventListener('pointerdown',start);document.addEventListener('keydown',start);
export function updateThrust(speed,dt,dead=false){
 const ratio=dead||document.hidden?0:Math.max(0,Math.min(1,speed/24));
 const target=prefs.muted?0:prefs.engine*Math.pow(ratio,.65);
 thrustLevel+=(target-thrustLevel)*(1-Math.exp(-dt*(target>thrustLevel?4:6)));
 if(target===0&&thrustLevel<.002)thrustLevel=0;
 thrust.volume=Math.max(0,Math.min(1,thrustLevel));
 ensureThrust();
}
document.addEventListener('visibilitychange',()=>{if(document.hidden){thrustLevel=0;thrust.volume=0;}else ensureThrust();});

// Short synth envelopes, no extra downloads. Limit overlapping hits.
const cues={
 lock:[[0,830,960,.055,.085,'sine'],[.075,1250,1250,.07,.07,'sine']],
 shield:[[0,640,125,.19,.09,'triangle'],[0,950,255,.23,.05,'sine']],
 jump:[[0,62,490,1.42,.12,'triangle'],[.15,95,740,1.27,.075,'sine'],[1.33,190,34,.45,.24,'sine']],
 rocket:[[0,130,38,.36,.19,'triangle'],[0,870,82,.29,.034,'sawtooth']],
 kill:[[0,120,31,.64,.27,'sine'],[0,255,37,.32,.073,'sawtooth'],[.07,97,26,.42,.12,'triangle']]
};
const lastCue={};
export function cue(key){
 if(!bus||ctx.state!=='running'||prefs.muted||!prefs.sfx||document.hidden)return;
 const now=ctx.currentTime;
 if(now-lastCue[key]<.12)return;
 lastCue[key]=now;
 bus.gain.value=prefs.sfx;
 for(const [delay,from,to,duration,level,wave] of cues[key]){
  const tone=ctx.createOscillator(),gain=ctx.createGain(),t=now+delay;
  tone.type=wave;
  tone.frequency.setValueAtTime(from,t);
  tone.frequency.exponentialRampToValueAtTime(to,t+duration);
  gain.gain.setValueAtTime(0,t);
  gain.gain.linearRampToValueAtTime(level,t+Math.min(.01,duration*.1));
  gain.gain.exponentialRampToValueAtTime(.0001,t+duration);
  tone.connect(gain);gain.connect(bus);
  tone.start(t);tone.stop(t+duration);
 }
}
