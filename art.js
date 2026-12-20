// The supplied concept sheets double as texture atlases. Coordinates use
// half resolution to keep the crop table readable. UI text is always live.
export const url=key=>window.pack?.[key]||'assets/'+key+'?v=0919';
export const sheet=i=>url('art/'+String(i).padStart(2,'0')+'.png');
for(let i=1;i<=10;i++) document.documentElement.style.setProperty('--sheet'+i,'url("'+sheet(i)+'")');
export function art(i,x,y,w,h,cls=''){
 const W=i===4?835.5:836,H=470.5;
 return `<span aria-hidden="true" class="art ${cls}" style="aspect-ratio:${w}/${h};background-image:var(--sheet${i});background-size:${100*W/w}% ${100*H/h}%;background-position:${100*x/(W-w)}% ${100*y/(H-h)}%"></span>`;
}
export const picture=key=>'<img alt="" draggable="false" src="'+url(key)+'">';
export const crest=i=>art(1,[89,349,611][i],293,[34,46,35][i],32,'crest');
// Span in world units, clockwise bow angle from north, nozzle centres in 256-unit artwork.
export const hulls={
 kestrel:[11,239,[[165,72],[219,93]]],
 lastkahn:[12,135,[[27,90],[163,70]]],
 nadel:[11,235,[[174,73],[212,96]]],
 vanguard:[13,124,[[69,96],[109,76]]],
 spectre:[13.5,124,[[73,70],[91,66]]],
 leviathan:[16,56,[[29,149],[81,180],[53,165]]],
 ragnar:[19,232,[[187,72],[216,100]]]
};
export const hullFile=id=>'foundry/'+id+'.webp';
export const shipArt=id=>picture(hullFile(id));
export const rock=i=>picture(i===3?'foundry/salvage.webp':[0,1,2,4].includes(i)?'studio/ore'+i+'.webp':'ore'+i+'.png');
export const robot=i=>picture('studio/bot'+i+'.webp');
export function moduleArt(t,n=0){
 if(t==='drone')return robot(n);
 if(t==='laser')return picture('studio/laser'+n+'.webp');
 if(t==='repair')return picture('foundry/repair'+n+'.webp');
 if(t==='rockets')return picture('foundry/rockets.webp');
 if(t==='drive')return picture(n>2?'drive'+n+'.png':'drive.png');
 return picture(t+(['laser','shield','repair'].includes(t)?n:'')+'.png');
}
const paths={
 jobs:'M5 4H19V22H5Z M9 2H15V6H9Z M8 12L11 15 16 9 M8 18H16',
 berth:'M2 12 12 8 22 12 12 15Z M6 16H18 M10 19h4 M12 2V8 M12 16V22',
 fitting:'M4 3l5 4-2 2-4-5Zm4 5 13 13 M3 21l12-12M15 9c-2-5 2-7 5-7l-3 4 2 2 3-3c0 3-2 7-7 4',
 fleet:'M1 14 9 10 11 5h2l2 5 8 4-1 2-7-1-3 4-3-4-7 1Z',
 drones:'M7 9 4 6m13 3 3-3M7 15l-3 3m13-3 3 3M7 8h10v8H7ZM1 3h6v3H1Zm16 0h6v3h-6ZM1 18h6v3H1Zm16 0h6v3h-6Z',
 outlet:'M2 20 9 8 19 2l3 3-6 10-12 7ZM9 8l7 7M7 13l4 4',
 trade:'M3 7l9-5 9 5v11l-9 4-9-4ZM3 7l9 5 9-5M12 12v10M8 5l9 5v5',
 chart:'M2 20l5-12h3M14 8h3l5 12ZM6 14h12M12 10c-9-10 9-10 0 0Zm0 4v6',
 exit:'M3 4l8 8-8 8M12 4l8 8-8 8',
 shield:'M12 2 3 5q0 12 9 17 9-5 9-17Z',
 laser:'M2 12h20M12 2v20M5 5l14 14m0-14L5 19M12 5a7 7 0 1 0 .1 0'
};
export const icon=k=>`<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" d="${paths[k]}"/></svg>`;

// One framing for the flight deck, navigation chart and mission briefs.
const fields=[4,0,8,7,3,5,6,1,9,10,2,11,5,11,7,1,9,10,2,6,3,11,3,5,2];
export function panorama(i){
 const cell=fields[i]??4;
 return 'url("'+url('classic/stars.png')+'") '+(cell%4*100/3)+'% '+(Math.floor(cell/4)*50)+'% / 400% 300% no-repeat';
}
export const sectorView=i=>`<div class="sectorView" style='background:${panorama(i)}'></div>`;
