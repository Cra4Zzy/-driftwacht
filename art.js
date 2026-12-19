// The supplied concept sheets double as texture atlases. Coordinates use
// half resolution to keep the crop table readable. UI text is always live.
export const url=key=>window.pack?.[key]||'assets/'+key;
export const sheet=i=>url('art/'+String(i).padStart(2,'0')+'.png');
for(let i=1;i<=10;i++) document.documentElement.style.setProperty('--sheet'+i,'url("'+sheet(i)+'")');
export function art(i,x,y,w,h,cls=''){
 const W=i===4?835.5:836,H=470.5;
 return `<span aria-hidden="true" class="art ${cls}" style="aspect-ratio:${w}/${h};background-image:var(--sheet${i});background-size:${100*W/w}% ${100*H/h}%;background-position:${100*x/(W-w)}% ${100*y/(H-h)}%"></span>`;
}
export const picture=key=>'<img alt="" draggable="false" src="'+url(key)+'">';
export const crest=i=>art(1,[89,349,611][i],293,[34,46,35][i],32,'crest');
export const shipArt=(id,bay=false)=>{
 if(id==='kestrel')return bay?art(4,1,77,598,320):art(5,22,92,330,228);
 if(id==='lastkahn'&&bay)return art(6,197,110,395,214);
 return picture((bay&&['vanguard','spectre','leviathan'].includes(id)?'bay-'+id+'.jpg':id+'.png'));
};
export const rock=i=>i<4?art(10,...[[36,312,114,72],[174,216,119,67],[325,198,236,140],[172,313,120,67]][i]):picture('ore'+i+'.png');
export const robot=i=>art(7,24,136+66*i,76,51);
export function moduleArt(t,n=0,big=false){
 if(t==='laser'&&n===0&&big)return art(8,237,126,343,170);
 if(t==='laser'&&n<4)return art(8,26+106*(n%2),147+86*Math.floor(n/2),91,49);
 if(t==='shield'&&!n)return art(5,653,168,45,43);
 if(t==='drive')return art(5,594,169,49,41);
 if(t==='drone')return robot(n);
 if(t==='ammo')return art(8,32,313,79,41);
 if(t==='rockets')return art(8,605,405,83,31);
 return picture(t+n+'.png');
}
const paths={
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
