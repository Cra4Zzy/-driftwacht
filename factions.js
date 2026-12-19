import {rookie,testFlight} from './hangar.js';
const fleetKey=testFlight?'se-fleet-test-0917':rookie?'se-fleet-rookie':'se-fleet';
import {art,crest} from './art.js';
const fleets=[
 ['Vantar','#ffae57','Handel und Bergbau','+10 % Verkaufserlös'],
 ['Aegis','#77bbff','Schutz und Eskorte','+15 % Schild'],
 ['Nexus','#43f4eb','Forschung und Aufklärung','+10 % Tempo']
];
const modal=document.createElement('dialog');
modal.id='alliance';
modal.innerHTML='<div class="chooser"><h1>Wähle deine Heimat</h1><section></section><button id="leaveFleet">Zurück</button></div>';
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
 tag.onclick=()=>{
  if(!open())return;
  back.hidden=active<0;
  modal.querySelector('section').innerHTML=fleets.map(([name,color,role,bonus],i)=>
   `<article class="chrome" style="--tone:${color}"><div>${art(1,37+i*262,91,239,196)}
    <h2>${crest(i)}<span>${name}</span></h2><p>${role}</p><strong>${bonus}</strong>
    <button class="ice" data-join="${i}">${i===active?'Aktiv':'Beitreten'}</button></div></article>`).join('');
  modal.showModal();
 };
 modal.oncancel=e=>{if(active<0)e.preventDefault()};
 modal.onclick=e=>{
  const b=e.target.closest('[data-join]');if(!b)return;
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
