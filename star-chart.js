// Display coordinates in the supplied 800 × 652 reference. No jump commands.
export const sectors={
 '1-1':[92,287],'1-2':[198,287],'1-3':[292,239],'1-4':[292,335],
 '2-1':[588,106],'2-2':[492,143],'2-3':[389,191],'2-4':[588,201],
 '3-1':[588,472],'3-2':[492,425],'3-3':[588,294],'3-4':[389,383]
};
// Each end of a route has its own J number. J25 and J26 terminate in spirals.
export const portals=[
 ['1-1','1-2','M167 330H183V291H201', [1,160,343],[2,191,300]],
 ['1-2','1-3','M267 292V281H298',[3,260,285],[4,297,296]],
 ['1-2','1-4','M267 330V342H294',[5,260,343],[6,286,350]],
 ['1-3','2-3','M357 244V233H394',[7,351,237],[8,393,248]],
 ['2-3','2-2','M458 194V182H495',[9,451,189],[10,485,181]],
 ['1-4','3-4','M359 379V390H394',[11,348,392],[12,381,398]],
 ['3-4','3-2','M458 425V434H496',[13,453,439],[14,485,443]],
 ['2-2','2-1','M565 157H597V151',[15,561,141],[16,606,164]],
 ['2-2','2-4','M565 179H597V204',[17,576,188],[18,579,210]],
 ['2-4','3-3','M597 246V298',[19,579,247],[20,579,302]],
 ['3-3','3-2','M657 339V434H564',[21,665,350],[22,577,433]],
 ['3-2','3-1','M561 469V479H592',[23,554,480],[24,581,488]],
 ['2-3',null,'M460 232H506',[25,458,247]],
 ['2-4',null,'M661 211H700',[26,675,220]],
 ['1-3','1-4','M357 282V340',[27,366,296],[28,366,333]],
 ['3-4','3-3','M461 389H597V338',[29,473,398],[30,579,350]]
];
export function mapArt(){
 const lines=portals.map(([a,b,path,...pins])=>
  `<g data-route="${a} ${b||''}"><path d="${path}"/>${pins.map(([n,x,y])=>
   `<text x="${x}" y="${y}" text-anchor="middle">J${n}</text>`).join('')}</g>`).join('');
 const nodes=Object.entries(sectors).map(([id,[x,y]])=>{
  const exits=portals.flatMap(([a,b,,from,to])=>a===id?[from]:b===id?[to]:[]);
  return `<g tabindex="0" role="button" aria-label="Karte ${id} · ${exits.map(p=>'J'+p[0]).join(', ')}" data-sector="${id}">
   <text x="${x}" y="${y-3}">${id}</text><rect x="${x}" y="${y}" width="76" height="48"/></g>`;
 }).join('');
 return `<svg viewBox="35 95 731 436" xmlns="http://www.w3.org/2000/svg" aria-label="Star System Portals">
  <image href="assets/hud/portals.webp" x="35" y="95" width="731" height="436"/>${lines}${nodes}</svg>
  <button type="button" aria-label="Sternensystem schließen" title="Schließen (Esc)"></button>`;
}
export function createChart(sector){
 const dialog=document.createElement('dialog');
 dialog.className='portal-map';
 dialog.setAttribute('aria-label','Sternensystem · Sprungportale');
 dialog.innerHTML=mapArt();
 sector.append(dialog);
 const close=()=>{if(dialog.open)dialog.close()};
 function highlight(id){
  for(const node of dialog.querySelectorAll('[data-sector],[data-route]')){
   node.classList.toggle('lit',!!id&&(node.dataset.sector===id||node.dataset.route?.split(' ').includes(id)));
  }
 }
 dialog.onclick=e=>{
  if(e.target===dialog||e.target.closest('button'))return close();
  highlight(e.target.closest('[data-sector]')?.dataset.sector);
 };
 dialog.onfocusin=e=>highlight(e.target.dataset.sector);
 dialog.onkeydown=e=>{
  e.stopPropagation();
  if(e.key==='Escape'){e.preventDefault();close()}
  if(e.key==='Enter'||e.key===' ')highlight(e.target.dataset.sector);
 };
 return {show(){highlight(null);dialog.showModal();dialog.querySelector('button').focus()},close};
}
