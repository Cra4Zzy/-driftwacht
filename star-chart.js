import {sectors} from './daten.js?v=116';
import {edges} from './dock.js?v=116';
import {nameplate} from './kammer.js?v=116';
// The chart is drawn from the sector data. New maps and gates appear by themselves.
export const routes=()=>Object.entries(sectors).flatMap(([from,s])=>s.gates.filter(g=>from<g.to).map(g=>[from,g.to]));
export function mapArt(here){
 const at=id=>sectors[id].chart;
 const lines=routes().map(([a,b])=>`<line x1="${at(a)[0]}" y1="${at(a)[1]}" x2="${at(b)[0]}" y2="${at(b)[1]}"/>`).join('');
 const nodes=Object.entries(sectors).map(([id,s])=>{
  const [x,y]=s.chart;
  return `<g class="${id===here?'here':''}" transform="translate(${x} ${y})"><path d="M-62-30h108l16 16v44h-108l-16-16z"/>
   <text y="-2">${id}</text><text class="sub" y="17">${s.station?'Station':'Freiraum'} · ab Level ${s.level}</text>
   ${id===here?'<text class="mark" y="-42">Du bist hier</text>':''}</g>`;
 }).join('');
 return `<svg viewBox="0 0 800 460" role="img" aria-label="Sternenkarte. Du bist auf ${here}.">${lines}${nodes}</svg>`;
}
export function createChart(root){
 const dialog=document.createElement('dialog');
 dialog.className='portal-map';
 dialog.setAttribute('aria-label','Sternenkarte');
 root.append(dialog);
 const close=()=>{if(dialog.open)dialog.close()};
 dialog.onclick=e=>{if(e.target===dialog||e.target.closest('button'))close()};
 dialog.onkeydown=e=>{e.stopPropagation();if(e.key==='Escape'){e.preventDefault();close()}};
 return {show(here){
  dialog.innerHTML=edges+nameplate('Sternenkarte')+mapArt(here);
  dialog.showModal();
 },close};
}
