// Streaming music and a small shared Web Audio mixer for uploaded effects.
// No audio event can alter simulation state.
const root='assets/audio/';
export const sounds={
 laser:'01_Laser.ogg',hiss:'02_Zischen.ogg',boost:'03_Energieschub.ogg',
 impact:'04_Einschlag.ogg',signal:'05_Signal.ogg',explosion:'06_Explosion_reduziert.ogg',
 death:'07_Explosion_mit_Einschlag.ogg',flight:'08_Flug.ogg',engine:'09_Flug_Loop.ogg',
 salvo:'10_Laser_Salve.ogg'
};
const audible=(m,p)=>Math.max(0,1-Math.hypot(m.x-p.x,m.y-p.y)/850);
export function combatSounds(before,state,p){
 const events=[];
 if(state.ammo<before.ammo)events.push(['laser',.46]);
 for(const m of state.mobs){
  const old=before.mobs.get(m),level=audible(m,p);
  if(!old||!level)continue;
  if(m.reply&&m.reply!==old.reply)events.push(['hiss',level*.36]);
  if(m.pulse?.landed&&!m.pulse.miss&&!old.landed)events.push(['impact',level*.4]);
  if(m.missile&&m.missile!==old.missile)events.push(['boost',.55]);
  if(old.hp&&!m.hp)events.push(['explosion',level*.6]);
 }
 if(state.pilotShield<before.shield||state.pilotHull<before.hull)events.push(['impact',.42]);
 return events;
}
export function snapshot(state){
 return {ammo:state.ammo,hull:state.pilotHull,shield:state.pilotShield,
  mobs:new Map(state.mobs.map(m=>[m,{hp:m.hp,reply:m.reply,missile:m.missile,landed:!!m.pulse?.landed}]))};
}
export function createSectorAudio(options={music:true,effects:true}){
 let active=false,earth=false,context,bus,engineGain,engine,loading,music,fade,ratio=0;
 const buffers=new Map(),voices=new Set();
 function ramp(param,target,seconds=.15){
  param.cancelScheduledValues(context.currentTime);
  param.setTargetAtTime(target,context.currentTime,seconds);
 }
 function syncMusic(){
  if(!music)return;
  clearInterval(fade);
  const target=active&&earth&&options.music&&!document.hidden ? .23 : 0;
  if(document.hidden){music.pause();music.volume=0;return}
  if(target)music.play().catch(()=>{});
  fade=setInterval(()=>{
   const delta=target-music.volume;
   music.volume=Math.max(0,Math.min(1,music.volume+Math.sign(delta)*Math.min(.016,Math.abs(delta))));
   if(Math.abs(delta)<.002){clearInterval(fade);if(!target)music.pause()}
  },45);
 }
 function stopVoices(){
  for(const s of voices){try{s.stop()}catch{}}
  voices.clear();
  engine=null;
 }
 function sync(){
  syncMusic();
  if(!context)return;
  const live=active&&!document.hidden;
  if(live){context.resume().catch(()=>{});ramp(bus.gain,.78)}
  else{ramp(bus.gain,0,.04);ramp(engineGain.gain,0,.04);stopVoices();ratio=0}
 }
 function unlock(){
  if(!active||document.hidden)return;
  try{
   if(!context){
    const AudioAPI=globalThis.AudioContext||globalThis.webkitAudioContext;
    if(!AudioAPI)return;
    context=new AudioAPI();
    bus=context.createGain();bus.gain.value=0;bus.connect(context.destination);
    engineGain=context.createGain();engineGain.gain.value=0;engineGain.connect(bus);
   }
   if(!loading)loading=Promise.all(Object.entries(sounds).map(async([key,file])=>{
    try{const response=await fetch(root+file);if(response.ok)buffers.set(key,await context.decodeAudioData(await response.arrayBuffer()))}catch{}
   }));
   sync();
  }catch{}
 }
 function voice(key,level,loop=false,target=bus){
  if(!options.effects||!active||document.hidden||context?.state!=='running'||!buffers.has(key)||voices.size>=16)return;
  const s=context.createBufferSource(),g=context.createGain();
  s.buffer=buffers.get(key);s.loop=loop;g.gain.value=level;
  s.connect(g);g.connect(target);
  voices.add(s);s.onended=()=>{voices.delete(s);s.disconnect();g.disconnect()};
  s.start();return s;
 }
 function play(key,level=.4){voice(key,level)}
 function movement(value){
  if(!options.effects)value=0;
  if(!active||document.hidden||context?.state!=='running')return;
  value=Math.max(0,Math.min(1,value));
  if(value>.025){
   if(ratio<=.025){play('boost',.20);voice('flight',.25,false,engineGain)}
   if(!engine)engine=voice('engine',.56,true,engineGain);
  }
  ramp(engineGain.gain,value*.38,value<ratio ? .11 : .19);
  ratio=value;
  // A silent looping source can remain ready until the sector closes.
 }
 if(typeof document.addEventListener==='function'){
  document.addEventListener('visibilitychange',sync);
  for(const event of ['pointerdown','keydown','pointerup'])window.addEventListener(event,unlock,true);
  window.addEventListener('pagehide',()=>{active=false;sync()});
 }
 return {open(home){
  active=true;earth=home==='erde';
  if(earth&&typeof Audio==='function'){
   if(!music){music=new Audio(root+'erde-ambient.ogg');music.loop=true;music.preload='auto';music.volume=0}
   music.currentTime=0;
  }
  unlock();sync();
 },refresh:sync,close(){active=false;sync()},play,movement};
}
