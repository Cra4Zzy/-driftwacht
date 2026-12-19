const sounds={
 lock:[new URL('./assets/audio/lock.mp3',import.meta.url),'Ziel'],
 shield:[new URL('./assets/audio/shield.mp3',import.meta.url),'Schild'],
 rocket:[new URL('./assets/audio/rocket.mp3',import.meta.url),'Rakete'],
 kill:[new URL('./assets/audio/kill.mp3',import.meta.url),'Explosion'],
 jump:[new URL('./assets/audio/jump.mp3',import.meta.url),'Sprung'],
 ore:[new URL('./assets/audio/ore.mp3',import.meta.url),'Erz'],
 level:[new URL('./assets/audio/level.mp3',import.meta.url),'Stufe']
};
const effects=Object.entries(sounds).map(([key,[src,label]])=>{
 const audio=new Audio(src);audio.preload='auto';
 return {key,label,audio};
});
const music=new Audio(new URL('./assets/audio/ambient.mp3',import.meta.url));music.loop=true;music.preload='none';
const voices=Array.from({length:6},()=>{const a=new Audio(new URL('./assets/audio/laser.mp3',import.meta.url));a.preload='auto';return a});let cursor=0;
const thrust=new Audio(new URL("./assets/audio/thrust.ogg",import.meta.url));thrust.loop=true;thrust.preload="auto";thrust.volume=0;let thrustLevel=0,unlocked=false,thrustPending=false;
let prefs={music:.22,sfx:.55,engine:.40,muted:false};try{Object.assign(prefs,JSON.parse(localStorage.getItem('space-audio')||'{}'))}catch{}
function sync(){for(const {audio} of effects)audio.volume=prefs.muted?0:prefs.sfx;music.volume=prefs.muted?0:prefs.music;for(const a of voices)a.volume=prefs.muted?0:prefs.sfx;try{localStorage.setItem('space-audio',JSON.stringify(prefs))}catch{}}
export function laserSound(id=0){if(prefs.muted||!prefs.sfx)return;const a=voices[cursor++%voices.length];a.preservesPitch=false;a.playbackRate=[1,1.24,.82,.72,1.4,.62,1.67,.88,1.12,1.52,.76,.55][id]??1;a.currentTime=0;a.play().catch(()=>{});}
const panel=document.createElement('div');panel.id='audioControls';panel.innerHTML='<button id="audioToggle" title="Audio-Einstellungen">♫ AUDIO</button><div id="audioOptions" hidden><label>Musik <input id="musicVolume" type="range" min="0" max="100"></label><label>Effekte <input id="sfxVolume" type="range" min="0" max="100"></label><label>Triebwerk <input id="engineVolume" type="range" min="0" max="100"></label><div id="listen"></div><small id="soundStatus"></small><button id="audioMute">TON AUS</button></div>';document.body.append(panel);
const q=id=>document.getElementById(id);q('engineVolume').value=prefs.engine*100;q('engineVolume').oninput=e=>{prefs.engine=+e.target.value/100;refresh()};q('musicVolume').value=prefs.music*100;q('sfxVolume').value=prefs.sfx*100;function refresh(){sync();q('audioMute').textContent=prefs.muted?'TON AN':'TON AUS';}q('audioToggle').onclick=()=>q('audioOptions').hidden=!q('audioOptions').hidden;q('musicVolume').oninput=e=>{prefs.music=+e.target.value/100;refresh()};q('sfxVolume').oninput=e=>{prefs.sfx=+e.target.value/100;refresh()};q('audioMute').onclick=()=>{prefs.muted=!prefs.muted;refresh()};refresh();
function ensureThrust(){
 if(!unlocked||!thrust.paused||thrustPending)return;
 thrustPending=true;thrust.play().catch(()=>{}).finally(()=>{thrustPending=false});
}
function start(){
 unlocked=true;ensureThrust();if(music.paused)music.play().catch(()=>{});}
document.addEventListener('pointerdown',start,true);document.addEventListener('keydown',start,true);
export function updateThrust(speed,dt,dead=false){
 const ratio=dead||document.hidden?0:Math.max(0,Math.min(1,speed/24));
 const target=prefs.muted?0:prefs.engine*Math.pow(ratio,.65);
 thrustLevel+=(target-thrustLevel)*(1-Math.exp(-dt*(target>thrustLevel?4:6)));
 if(target===0&&thrustLevel<.002)thrustLevel=0;
 thrust.volume=Math.max(0,Math.min(1,thrustLevel));
 ensureThrust();
}
document.addEventListener('visibilitychange',()=>{if(document.hidden){thrustLevel=0;thrust.volume=0;}else ensureThrust();});

function play(effect,preview=false){
 const status=q('soundStatus');
 if(prefs.muted||!prefs.sfx){
  if(preview)status.textContent=prefs.muted?'Ton ist aus':'Effekte auf 0 %';
  return;
 }
 if(document.hidden)return;
 const {audio,label}=effect;
 audio.currentTime=0;
 if(preview)status.textContent='Hörprobe · '+label;
 audio.play().catch(e=>{if(e.name!=='AbortError')status.textContent=label+' · '+e.name});
}
for(const effect of effects){
 const btn=document.createElement('button');
 btn.textContent='▶ '+effect.label;
 btn.onclick=()=>play(effect,true);
 q('listen').append(btn);
}
export function cue(key){
 const effect=effects.find(e=>e.key===key);
 if(effect)play(effect);
}
