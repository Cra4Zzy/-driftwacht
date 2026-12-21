import {menu,radio} from "./musik.js?v=1";
import {openOrion} from './orion.js?v=1';

const worlds = {
 mars: ['Mars',24,'Aus Staub und Stahl bauten wir unsere Werften. Heute verteidigt unsere Flotte den Mars.'],
 erde: ['Erde',21,'Wir halten die Sprungrouten offen und schützen die Heimat der Menschheit.'],
 venus: ['Venus',20,'Über den Wolken der Venus empfangen wir ein Signal aus einem unbekannten Sektor.']
};
const byId=id=>document.getElementById(id);
const choice=byId('wahl'), buttons=[...document.querySelectorAll('.home')];
const play=byId('play'), time=byId('dauer'), label=byId('label'), wave=byId('wave');
const decision=byId('decision'), join=byId('beitritt');
let selected='erde', sound=null, leaving=false;
const seconds=n=>'0:'+String(Math.ceil(n)).padStart(2,'0');
const bars=Array.from({length:39},(_,i)=>{
 const bar=document.createElement('i');
 bar.style.height=15+75*Math.abs(Math.sin(i*1.71)*Math.sin(i*.22+.4))+'%';
 bar.style.animationDelay=-i*.13+'s';
 wave.append(bar);
 return bar;
});
function stop(){
 sound?.pause();
 sound=null;
 radio(false);
 play.classList.remove('playing');
 label.textContent='Funksignal';
 play.setAttribute('aria-label','Funksignal abspielen');
 time.textContent=seconds(worlds[selected][1]);
 bars.forEach(b=>b.classList.remove('heard'));
}
function select(key){
 selected=key;
 stop();
 choice.dataset.home=key;
 decision.dataset.group=buttons.find(b=>b.dataset.planet===key).querySelector('small').textContent;
 const [name,,description]=worlds[key];
 for(const b of buttons)b.setAttribute('aria-pressed',String(b.dataset.planet===key));
 byId('text').textContent=description;
 join.querySelector('span').textContent=name+' wählen';
 if(!paused)decision.animate([{opacity:0,translate:'0 10px'},{opacity:1,translate:'0 0'}],{duration:380,easing:'ease-out'});
}
for(const b of buttons)b.onclick=()=>{if(selected!==b.dataset.planet)select(b.dataset.planet)};
play.onclick=async()=>{
 if(sound)return stop();
 const track=sound=new Audio('assets/classic/'+selected+'.mp3');
 radio(true);
 play.classList.add('playing');
 play.setAttribute('aria-label','Funksignal stoppen');
 label.textContent='Stopp';
 track.ontimeupdate=()=>{
  if(sound!==track||!Number.isFinite(track.duration)||!track.duration)return;
  bars.forEach((b,i)=>b.classList.toggle('heard',i<track.currentTime/track.duration*bars.length));
  time.textContent=seconds(track.duration-track.currentTime);
 };
 track.onended=()=>{if(track===sound)stop()};
 try{await track.play()}catch{
  if(track!==sound)return;
  stop();label.textContent='Erneut versuchen';
 }
};

const motion=byId('motion'), full=byId('full');
let paused=matchMedia('(prefers-reduced-motion: reduce)').matches;
function syncMotion(){
 choice.classList.toggle('still',paused);
 motion.setAttribute('aria-pressed',String(paused));
 motion.title=paused?'Bewegung starten':'Bewegung pausieren';
 motion.setAttribute('aria-label',motion.title);
 if(paused)center();
}
motion.onclick=()=>{paused=!paused;syncMotion()};
full.hidden=!document.fullscreenEnabled;
full.onclick=async()=>{
 try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}
 catch{full.title='Vollbild mit F11 öffnen'}
};
document.addEventListener('fullscreenchange',()=>{
 full.title=document.fullscreenElement?'Vollbild verlassen':'Vollbild';
 full.setAttribute('aria-label',full.title);
});
join.onclick=async()=>{
 if(leaving)return;
 leaving=true;
 menu(false);
 stop();
 choice.inert=true;
 if(!paused)await choice.animate([{opacity:1},{opacity:0}],{duration:320}).finished;
 choice.hidden=true;
 choice.inert=false;
 openOrion(selected);
 leaving=false;
};
window.addEventListener('keydown',e=>{
 if(leaving)return;
 if(e.key==='Escape'){
  stop();
  byId('orion').hidden=true;
  choice.hidden=false;
  menu(true);
  buttons.find(b=>b.dataset.planet===selected).focus({preventScroll:true});
  return;
 }
 if(choice.hidden||!['ArrowLeft','ArrowRight'].includes(e.key))return;
 e.preventDefault();
 const index=buttons.findIndex(b=>b.dataset.planet===selected);
 const next=buttons[(index+(e.key==='ArrowRight'?1:2))%3];
 select(next.dataset.planet);
 next.focus({preventScroll:true});
});
window.addEventListener('pagehide',stop);
function center(){
 choice.style.setProperty('--dx','0px');
 choice.style.setProperty('--dy','0px');
}
choice.onpointermove=e=>{
 if(paused||e.pointerType!=='mouse')return;
 choice.style.setProperty('--dx',(e.clientX/innerWidth-.5)*14+'px');
 choice.style.setProperty('--dy',(e.clientY/innerHeight-.5)*10+'px');
};
choice.onpointerleave=center;
syncMotion();
select(selected);

// Embers, ice crystals and suspended dust share one transparent layer.
const canvas=byId('dust'),ctx=canvas.getContext('2d');
const specks=Array.from({length:210},()=>({
 x:Math.random(),y:Math.random(),speed:.013+Math.random()*.06,
 size:.45+Math.random()**3*1.9,phase:Math.random()*6.28
}));
function resize(){
 canvas.width=choice.clientWidth||innerWidth;
 canvas.height=choice.clientHeight||innerHeight;
}
new ResizeObserver(resize).observe(choice);
resize();
let last=0,t=0;
const colors=['#ff965a','#bfeaff','#89ffcf'];
function draw(now){
 requestAnimationFrame(draw);
 if(now-last<30)return;
 const dt=Math.min(.06,(now-last)/1000);
 last=now;
 if(choice.hidden||paused)return;
 t+=dt;
 const w=canvas.width,h=canvas.height;
 ctx.clearRect(0,0,w,h);
 const mobile=matchMedia('(max-aspect-ratio: 1/1), (max-width: 720px)').matches;
 const idx=buttons.findIndex(b=>b.dataset.planet===selected);
 for(const p of specks){
  const k=mobile?idx:p.x<.32?0:p.x>.68?2:1;
  const x=p.x*w+Math.sin(t*.66+p.phase)*10;
  const y=(1-(p.y+t*p.speed*(k===0?1:.55))%1)*h;
  const fade=Math.min(1,y/(h*.18),(.78-y/h)*5);
  if(fade<=0)continue;
  ctx.globalAlpha=fade*(.46+.33*Math.sin(t*2+p.phase))*(k===idx?1:.64);
  ctx.fillStyle=colors[k];
  ctx.beginPath();ctx.ellipse(x,y,p.size*.63,p.size*(k===0?1.6:.74),.38,0,Math.PI*2);ctx.fill();
 }
}
requestAnimationFrame(draw);
