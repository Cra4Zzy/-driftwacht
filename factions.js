const fleets=[
 ['KRYON','#ff5366','Sturmflotte','+20 % Laserschaden','M10 15L44 36V55L21 43ZM90 15L56 36V55L79 43ZM25 54L50 68L75 54L50 94Z'],
 ['NEXUS','#42eaff','Schildwache','+30 % Schildkapazität','M50 5L89 25V58L50 95L11 58V25ZM50 16L21 31V54L50 81L79 54V31ZM50 26L69 37V50L50 69L31 50V37Z'],
 ['VOID','#bf89ff','Abfangjäger','+25 % Flugtempo','M3 19L36 34L50 65L64 34L97 19L50 95ZM50 6L61 23L50 47L39 23Z']
];
const modal=document.createElement('dialog');
modal.id='alliance';
modal.innerHTML='<small>SPACE ENGINE　 /　 HEIMATSEKTOR</small><h1>Wähle deine Fraktion</h1><section></section><p id="brief"></p><button id="enlist">SEKTOR BETRETEN　 ↗</button>';
document.body.append(modal);
let active=Number(localStorage.getItem('se-fleet')??-1), choice;
if(!fleets[active])active=-1;
export const fleet={};
const tag=document.createElement('button');
tag.id='fleetTag';
function apply(i){

 const [name,color]=fleets[i];
 Object.assign(fleet,{name,color,home:[1,0,2][i],speed:i===2?30:24,laser:i===0?1.2:1,shield:i===1?1.3:1});
 document.documentElement.style.setProperty('--ion',color);
 tag.textContent='◈ '+name;
}
apply(active<0?1:active);
function pick(i){
 choice=i;
 modal.style.setProperty('--tone',fleets[i][1]);
 cards.forEach((c,j)=>c.setAttribute('aria-pressed',j===i));
 document.querySelector('#brief').textContent=['Crimson Expanse · Basis Hochofen','Orion Frontier · Basis Helix','Viridian Rift · Basis Umbra'][i];
}
const cards=fleets.map(([name,color,role,bonus,path],i)=>{
 const b=document.createElement('button');
 b.style.setProperty('--c',color);
 b.innerHTML='<small>0'+(i+1)+' / '+role+'</small><svg viewBox="0 0 100 100"><path fill-rule="evenodd" d="'+path+'"/></svg><strong>'+name+'</strong>'+bonus;
 b.onclick=()=>pick(i);
 modal.querySelector('section').append(b);
 return b;
});
export function bindFleet(open,change){
 document.querySelector('#hudnav').append(tag);
 tag.title='Fraktion wechseln';
 tag.onclick=()=>{
 if(!open())return;
 pick(active<0?1:active);modal.showModal();
 };
 modal.oncancel=e=>{if(active<0)e.preventDefault()};
 modal.querySelector('#enlist').onclick=()=>{
 active=choice;apply(choice);localStorage.setItem('se-fleet',choice);change();modal.close();tag.blur();
 };
 if(active<0)tag.click();
}
window.addEventListener('keydown',e=>{if(modal.open)e.stopImmediatePropagation()},true);
export const paused=()=>modal.open;
