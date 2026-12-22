import {guns,rounds,rank,stats,credits,change,droneCost,milestones} from './equipment.js?v=1';
import {drawShip} from './ship.js?v=6';
import {fittings} from './fittings.js?v=1';

const number=n=>n.toLocaleString('de-DE');
const icon=i=>'<i class="module" style="background-position:'+i%3*50+'% '+(i>=3?100:0)+'%"></i>';
function button(op,id,label,disabled=false,selected=false){
 return '<button data-op="'+op+'" data-id="'+id+'" '+(disabled?'disabled ':'')+(selected?'class="chosen"':'')+'>'+label+'</button>';
}
export function showHangar(e,atlas,update){
 const g=e.gear,dialog=document.createElement('dialog');
 dialog.id='hangar';dialog.setAttribute('aria-label','Hangar A-01');
 document.body.append(dialog);
 let heading=0,frame,status='Ausrüstung wird lokal in diesem Browser gespeichert.';
 function render(){
  const {slots,damage,cost,level,color}=stats(g);
  const balance=credits(e);
  const next=milestones[level];
  const drone=level?'Stufe '+level+' · +'+level*5+' % Schaden':'Begleitdrohne';
  dialog.innerHTML=`
   <div class="bar"><strong>HANGAR <small>/ A-01</small></strong><span>${number(balance)} CR</span><button data-op="close" aria-label="Schließen">✕</button></div>
   <div class="bay">
    <section>
     <div class="baytitle"><b>Goliath K2</b><div>Konfiguration ${[0,1].map(n=>button('set',n,n+1,false,g.active===n)).join('')}</div></div>
     <div class="stage">
      <canvas width="840" height="470"></canvas>
      ${button('turn',-1,'‹')}${button('turn',1,'›')}
      <span class="${color}">${{red:'Rot',blue:'Blau',green:'Grün'}[color]} · ${rounds[g.round]}</span>
     </div>
     <div class="meters"><span>Schaden / Salve<b>${number(damage)}</b></span><span>Verbrauch<b>${cost}</b></span><span>Munition<b>${number(e.ammo)}</b></span></div>
     <h3>Laserplätze <em>${slots.length} / 15</em></h3>
     <div class="sockets">${Array.from({length:15},(_,i)=>i<slots.length?
       button('remove',i,icon(slots[i])+guns[slots[i]].name):'<span>'+String(i+1).padStart(2,'0')+'</span>').join('')}</div>
     <p>Zum Ausbauen auf einen belegten Platz klicken.</p>
    </section>
    <section>
     <h3>Waffenkammer <em>CR</em></h3>
     ${guns.map((gun,i)=>{
      const free=g.owned[i]-slots.filter(id=>id===i).length;
      return `<div class="item">${icon(i)}<div><b>${gun.name}</b><small>${gun.damage} Schaden · ${free} frei</small></div>
      ${button('buy',i,'+ '+number(gun.cost),balance<gun.cost||g.owned[i]>=15)}
      ${button('mount',i,'Einbauen',!free||slots.length===15)}</div>`;
     }).join('')}
     <h3>Munition <em>${button('refill',0,'Gratis auffüllen',e.ammo===1000)}</em></h3>
     <div class="rounds">${rounds.map((r,i)=>button('round',i,r+' ×'+(i+1),false,i===g.round)).join('')}</div>
     <p>Der Faktor gilt für Schaden und Verbrauch. Mit 15 LF-3 wird ×1 und ×2 blau, ×3 grün.</p>
     <h3>Drohne <em>01</em></h3>
     <div class="item">${icon(2+(level||1))}<div><b>Scout · ${drone}</b><small>${level?(next?g.droneXP+' / '+next+' Abschüsse bis Stufe '+(level+1):'Maximale Stufe'):'Entwickelt sich nach 3 und 10 Abschüssen'}</small></div>
      ${level?'':button('drone',0,'+ '+droneCost+' CR',balance<droneCost)}</div>
    </section>
   </div>
   <div class="bottom"><span role="status">${status}</span><button data-op="close">Zum Schiff ›</button></div>`;
  for(const el of dialog.querySelectorAll('[data-op]')){
   const op=el.dataset.op,i=Number(el.dataset.id);
   if(op==='remove')el.title=guns[slots[i]].name+' ausbauen';
   if(op==='turn')el.title='Schiff drehen';
   if(op==='buy')el.title=guns[i].name+' kaufen';
  }
 }
 function preview(){
  const canvas=dialog.querySelector('canvas'),c=canvas.getContext('2d');
  c.clearRect(0,0,840,470);
  const pixels=(rank(g)?540:660)-(rank(g)?75:195)*Math.abs(Math.sin(heading));
  drawShip(c,atlas,{heading},pixels);
  fittings(c,g,heading,pixels,performance.now());
  frame=requestAnimationFrame(preview);
 }
 dialog.onclick=event=>{
  const el=event.target.closest('button');
  if(!el)return;
  const op=el.dataset.op,id=Number(el.dataset.id);
  if(op==='close')return dialog.close();
  if(op==='turn'){heading+=id*Math.PI/8;return}
  if(!change(e,op,id))return;
  status=update()?({buy:guns[id]?.name+' gekauft',remove:'Laser ins Lager gelegt',mount:'Laser eingebaut',set:'Konfiguration gewechselt',round:'Munition gewechselt',drone:'Scout aktiviert',refill:'Munition aufgefüllt'})[op]:'Lokales Speichern nicht möglich.';
  render();
  dialog.querySelector('[data-op="'+op+'"][data-id="'+id+'"]')?.focus({preventScroll:true});
 };
 dialog.onkeydown=event=>{
  event.stopPropagation();
  if(event.key==='Escape'||event.key.toLowerCase()==='h'){event.preventDefault();dialog.close()}
 };
 dialog.onclose=()=>{cancelAnimationFrame(frame);dialog.remove()};
 render();dialog.showModal();preview();
}
