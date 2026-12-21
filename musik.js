// Music exists only during faction selection. One decoded loop, one gain control.
const button=document.getElementById('music');
const stage=document.getElementById('wahl');
const key='driftwacht.heimat.musik';
let enabled=true, speaking=false, present=true;
let context, volume, source, loading, silence;
try { enabled=localStorage.getItem(key)!=='off' } catch {}

function update(){
 const live=enabled && present && !document.hidden && context?.state==='running' && !!source;
 button.setAttribute('aria-pressed',String(!!live));
 button.title=live?'Musik ausschalten':'Musik starten';
 button.setAttribute('aria-label',button.title);
 if(!volume)return;
 const target=live?(speaking ? .095 : .4):0;
 clearTimeout(silence);
 if(!live && context.state==="running" && (!enabled||!present||document.hidden)){
  silence=setTimeout(()=>context.suspend().catch(()=>{}),480);
 }
 const gain=volume.gain;
 gain.cancelScheduledValues(context.currentTime);
 gain.setTargetAtTime(target,context.currentTime,live?(speaking ? .044 : .38):.067);
}
async function load(){
 const response=await fetch('assets/heimat/signal.mp3');
 if(!response.ok)throw Error('Musik nicht verfügbar');
 const buffer=await context.decodeAudioData(await response.arrayBuffer());
 source=context.createBufferSource();
 source.buffer=buffer;
 source.loop=true;
 source.loopEnd=Math.min(96,buffer.duration);
 source.connect(volume);
 source.start();
 update();
}
function start(gesture=false){
 if(!enabled || !present || document.hidden)return;
 try{
  if(!context){
   context=new AudioContext();
   volume=context.createGain();
   volume.gain.value=0;
   volume.connect(context.destination);
   context.onstatechange=update;
  }
  if((gesture||silence) && context.state!=='running')context.resume().catch(update);
  if(!loading)loading=load().catch(()=>{
   loading=null;
   button.title='Musik erneut laden';
   button.setAttribute('aria-label',button.title);
  });
  update();
 }catch{button.hidden=true}
}
button.onclick=()=>{
 enabled=button.getAttribute('aria-pressed')!=='true' && !(enabled && loading && !source && context?.state==='running');
 try {localStorage.setItem(key,enabled?'on':'off')}catch{}
 if(enabled)start(true);else update();
};
function unlock(e){
 if(!enabled||e.target.closest?.('#music')||!present)return;
 if(context?.state!=='running'||!loading)start(true);
}
stage.addEventListener('click',unlock,true);
stage.addEventListener('keydown',unlock,true);
document.addEventListener('visibilitychange',()=>document.hidden?update():start());
window.addEventListener('pagehide',()=>{present=false;update()});
window.addEventListener('pageshow',()=>{present=!stage.hidden;start()});
export function radio(active){speaking=active;update()}
export function menu(active){
 present=active;
 if(active)start(true);
 else update();
}
start();
