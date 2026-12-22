import {station} from './station.js?v=7';
import {project,coordinates} from './minimap.js?v=8';
import {width,height} from './flight.js?v=9';

// Reference topology only. Source: MuffinMario/Old-Darkorbit-Project-2009-Cpp,
// 66e31ab7, database/olddorps.sql, maps.Portals. Coordinates in display units.
export const routes={
 '1-1':[["1-2",185,115]],
 '1-2':[["1-1",20,20],["1-4",185,115],["1-3",185,20]],
 '1-3':[["1-2",20,115],["1-4",185,115],["2-3",185,20]],
 '1-4':[["1-2",20,20],["1-3",185,20],["3-4",185,115],["4-1",195,70]],
 '2-1':[["2-2",20,115]],
 '2-2':[["2-4",185,115],["2-1",185,20],["2-3",20,115]],
 '2-3':[["2-2",185,20],["1-3",20,115],["2-4",185,115]],
 '2-4':[["2-2",20,20],["3-3",20,115],["4-2",100,120],["2-3",185,20]],
 '3-1':[["3-2",20,20]],
 '3-2':[["3-1",185,115],["3-3",185,20],["3-4",20,20]],
 '3-3':[["3-2",185,115],["2-4",20,20],["3-4",20,115]],
 '3-4':[["4-3",100,12],["3-3",185,20],["1-4",20,20],["3-2",185,115]],
 '4-1':[["1-4",20,70],["4-4",107,70],["4-2",185,20],["4-3",185,115]],
 '4-2':[["4-1",20,115],["4-3",185,115],["4-4",107,70],["2-4",107,12]],
 '4-3':[["4-4",107,70],["3-4",195,70],["4-1",20,115],["4-2",20,20]],
 '4-4':[["4-1",190,150],["4-3",238,150],["4-2",214,110],["1-5",50,150],["3-5",320,240],["2-5",320,24]],
 '1-5':[["1-7",20,115],["4-4",185,60],["1-6",20,20],["4-5",105,120]],
 '1-6':[["1-8",20,115],["1-5",185,115]],
 '1-7':[["1-8",20,20],["1-5",185,20]],
 '1-8':[["1-6",185,20],["1-7",185,115]],
 '2-5':[["2-6",20,20],["2-7",185,20],["4-4",20,115],["4-5",185,115]],
 '2-6':[["2-8",185,20],["2-5",20,115]],
 '2-7':[["2-8",185,20],["2-5",20,115]],
 '2-8':[["2-7",185,115],["2-6",20,115]],
 '3-5':[["3-6",20,115],["3-7",185,115],["4-4",20,20],["4-5",185,20]],
 '3-6':[["3-8",185,115],["3-5",20,20]],
 '3-7':[["3-8",185,115],["3-5",20,115]],
 '3-8':[["3-7",20,20],["3-6",20,115]],
 '4-5':[["1-5",55,135],["2-5",250,20],["3-5",250,250]]
};
export const gates=[['Alpha',34,'α'],['Beta',48,'β'],['Gamma',82,'γ']];
const worlds=['','Mars','Erde','Venus','Kampfzone'];
function button(action,name,active=false){
 return `<button data-do="${action}" aria-pressed="${active}">${name}</button>`;
}
function marker(p,cls){
 const {x,y}=project(p,100,100);
 return `<i class="${cls}" style="left:${x}%;top:${y}%"></i>`;
}
function local(pilot,goal){
 return `<div class="radar" aria-label="A-01 · Flugziel wählen">
   <div class="field" style="--diameter:${200*station.radius/width}%">${marker(station,'zone')}${marker(pilot,'ship-dot')}${goal?marker(goal,'waypoint'):''}</div>
   <button data-do="plot" aria-label="Kurs setzen mit Klick oder Pfeiltasten"></button></div>
   <div class="readout"><b>A-01 · Goliath ${coordinates(pilot)}</b>
    <span>Station ${coordinates(station)} · Kreis = Schutzzone</span>
    <span aria-live="polite">${goal?'Kurs '+coordinates(goal):'Ziel auf der Karte wählen'}</span>
    ${goal?button('launch','Kurs starten')+button('reset','Löschen'):''}</div>`;
}
function network(id){
 const group=id[0];
 const nearby=Object.keys(routes).filter(key=>key[0]===group);
 const lines=[],nodes=[];
 routes[id].forEach(([to,x,y],i)=>{
  const angle=i*Math.PI*2/routes[id].length;
  const left=50+34*Math.cos(angle),top=50+36*Math.sin(angle);
  lines.push(`<line x1="50" y1="50" x2="${left}" y2="${top}"/>`);
  nodes.push(`<div style="left:${left}%;top:${top}%">${button('sector'+to,to+'<small>'+x+'/'+y+'</small>')}</div>`);
 });
 return `<div class="systems">${worlds.slice(1).map((w,i)=>button('sector'+(i+1)+'-1',w,i+1===+group)).join('')}</div>
  <div class="sectors">${nearby.map(n=>button('sector'+n,n,n===id)).join('')}</div>
  <div class="junction"><svg aria-hidden="true" viewBox="0 0 100 100" preserveAspectRatio="none">${lines.join("")}</svg><strong>${id}</strong>${nodes.join("")}</div>
  <div class="readout"><b>${worlds[group]} · ${id} · ${routes[id].length} Portale</b>
  <span>Zielkarte · Portalposition X/Y</span><span>Routenvorschau · Sprung gesperrt</span></div>`;
}
function gateView(index){
 const [name,total,symbol]=gates[index];
 return `<div class="systems">${gates.map(([label],i)=>button('gate'+i,label,i===index)).join('')}</div>
 <div class="gate-ring" style="--step:${360/total}deg">${symbol}</div>
 <div class="readout"><b>${name} · 0 / ${total} Teile</b><span>Bauplan · Aufbau noch nicht verfügbar</span></div>`;
}
export function chart(mode,id,index,pilot,goal){
 return '<div class="chart"><div class="chart-tabs">'+['A-01','Sternenkarte','Galaxy Gates'].map((name,i)=>button('chart'+i,name,mode===i)).join('')+'</div>'+
 (mode===0?local(pilot,goal):mode===1?network(id):gateView(index))+'</div>';
}
export function plot(rect,event,pilot){
 const axis=(value,limit)=>Math.max(0,Math.min(value,limit));
 if(!event.detail&&!event.pointerType)return {x:pilot.x,y:pilot.y};
 return {x:axis((event.clientX-rect.left)/rect.width*width,width),y:axis((event.clientY-rect.top)/rect.height*height,height)};
}
