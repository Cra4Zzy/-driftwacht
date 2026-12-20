import {rookie,testFlight} from './hangar.js';
const fleetKey=testFlight?'se-fleet-test-0917':rookie?'se-fleet-rookie':'se-fleet';
import {crest,url} from './art.js';
const fleets=[
 ['Mars','#ffae57','Handel und Bergbau','+10 % Verkaufserlös'],
 ['Erde','#77bbff','Schutz und Eskorte','+15 % Schild'],
 ['Venus','#43f4eb','Forschung und Aufklärung','+10 % Tempo']
];
const modal=document.createElement('dialog');
modal.id='alliance';
const commands=['Rote Werft','Orbitalkommando','Wolkenkonsortium'];
modal.innerHTML=`<div class="homes" aria-label="Wähle deine Heimat">
 <div class="worlds">${fleets.map(([n],i)=>`<button data-world="${i}" aria-label="${n}"><span>${n}</span></button>`).join('')}</div>
 <div class="signal"><strong id="command"></strong><p id="specialty"></p>
 <div><button id="listen">▶ Funksignal</button><button id="joinWorld" data-join="1">Fraktion wählen</button></div></div>
 <button id="leaveFleet">Zurück</button></div>`;
document.body.append(modal);
let active=-1;
try{active=Number(localStorage.getItem(fleetKey)??-1)}catch{}
if(!fleets[active])active=-1;
export const fleet={};
const tag=document.createElement('button');
tag.id='fleetTag';
function apply(i){
 const [name,color]=fleets[i];
 Object.assign(fleet,{name,color,home:[1,0,2][i],speed:i===2?26.4:24,laser:1,shield:i===1?1.15:1,sale:i===0?1.1:1});
 document.documentElement.style.setProperty('--ion',color);
 tag.innerHTML=crest(i)+name;
}
apply(active<0?1:active);
export function bindFleet(open,change){
 document.querySelector('#hudnav').append(tag);
 tag.title='Fraktion wechseln';
 const back=modal.querySelector('#leaveFleet');
 back.onclick=()=>modal.close();
 const get=id=>document.getElementById(id);
 let voice,focus=1;
 function stop(){
  voice?.pause();voice=null;get('listen').textContent='▶ Funksignal';
 }
 function preview(i){
  stop();focus=i;
  const [name,,role,bonus]=fleets[i];
  get('command').textContent=name+'  /  '+commands[i];
  get('specialty').textContent=role+'  ·  '+bonus;
  get('joinWorld').dataset.join=i;
  get('joinWorld').textContent=i===active?'Zum Flug':name+' wählen';
  modal.querySelectorAll('[data-world]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.world===i)));
 }
 get('listen').onclick=()=>{
  if(voice)return stop();
  voice=new Audio(url('classic/'+fleets[focus][0].toLowerCase()+'.mp3'));
  const current=voice;
  voice.onended=()=>{if(current===voice)stop()};
  get('listen').textContent='■ Stopp';
  voice.play().catch(()=>{if(current===voice){stop();get('listen').textContent='Erneut abspielen'}});
 };
 modal.addEventListener('close',stop);
 tag.onclick=()=>{
  if(!open())return;
  back.hidden=active<0;
  preview(active<0?1:active);
  modal.showModal();
 };
 modal.oncancel=e=>{if(active<0)e.preventDefault()};
 modal.onclick=e=>{
  const b=e.target.closest('[data-join]');if(!b){const world=e.target.closest('[data-world]');if(world)preview(+world.dataset.world);return;}
  const i=+b.dataset.join;
  if(i!==active){
   active=i;apply(i);
   try{localStorage.setItem(fleetKey,i)}catch{}
   change();
  }
  modal.close();tag.blur();
 };
 if(active<0)tag.click();
}
window.addEventListener('keydown',e=>{if(modal.open)e.stopImmediatePropagation()},true);
export const paused=()=>modal.open;
