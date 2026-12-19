// Stable ids 0–2 are the founding ports. Each subsequent row is one frontier.
const names=[
 'Orion Frontier','Crimson Expanse','Viridian Rift',
 'Polarbogen','Kupfersee','Flüsterhain',
 'Eisbruch','Rostgürtel','Echo Delta',
 'Atlaswacht','Sonnenfall','Jadepass',
 'Nachtmeer','Schmelztiegel','Lichtbruch',
 'Frostkrone','Aschemond','Ionenstrom',
 'Letztes Licht','Roter Riese','Nullpunkt',
 'Grenzsaum','Trümmersee','Pulsar','Ereignishorizont'
];
const levels=[1,2,4,8,14,24,36,10,18,30,45];
// Repetition gives rarer minerals a smaller share of the ore field.
const veins=[[0],[0,0,1],[0,1,1,4],[1,1,4,4,5],[1,4,4,5,5,2],[4,5,5,2],[5,2,2],
 [0,1,4,5],[1,4,5,2],[4,5,2,2],[5,2,2,2]];
export const galaxy=names.map((name,i)=>{
 const zone=i<21?Math.floor(i/3):i-14,owner=i<21?i%3:(i+1)%3;
 const size=[0,1,2,3,4,5,6,3,4,6,7][zone];
 return {name,code:i<21?'AVN'[owner]+'-0'+(zone+1):'K-0'+(i-20),zone,owner,
  level:levels[zone],ores:veins[zone],links:[],width:2100+size*280,height:1300+size*170,
  npcCount:30+size*6,color:[[.13,.25,.38],[.48,.13,.09],[.08,.38,.27]][owner],
  background:['orion','crimson','viridian'][owner],hue:(zone*49+owner*7)%360};
});
function link(a,b){galaxy[a].links.push(b);galaxy[b].links.push(a)}
link(0,1);link(1,2);link(2,0);
for(let i=0;i<18;i++)link(i,i+3);
for(let i=9;i<21;i++)link(i,21+Math.floor((i-9)/3));
for(let i=21;i<24;i++)link(i,i+1);
export function required(home,i){
 const s=galaxy[i];
 if(!s)return Infinity;
 return i>=21?s.level:Math.max(s.level,[1,3,7][(s.owner-home+3)%3]);
}
export function course(from,to,home,level){
 const paths=new Map([[from,[]]]);
 for(const [id,path] of paths){
  if(id===to)return path;
  for(const n of galaxy[id].links)
   if(!paths.has(n)&&required(home,n)<=level)paths.set(n,[...path,n]);
 }
 return null;
}
export function portalPosition(s,j){
 const [x,z]=[[1,1],[-1,-1],[-1,1],[1,-1],[0,1]][j];
 return [x*(s.width/2-100),z*(s.height/2-100)];
}
export const oreLevel=[1,2,14,Infinity,4,8,24];
const pool=[[0,1,3,4],[3,1,4,2],[1,4,2,5],[4,5,6,2],[5,6,7,2],[6,7,5,8],[6,7,8,5],
 [4,6,5,2],[5,6,7,2],[6,7,5,8],[7,6,5,8]];
export function patrol(s,i,radius){
 if(!s.zone)return {kind:i<3?[0,0,3][i]:radius<.22?3:i%2?1:4,radius:Math.min(radius,.57)};
 const boss=s.level>=24&&i===Math.floor(s.npcCount*.8);
 const types=pool[s.zone].filter(k=>k!==8);
 return {kind:boss?8:types[(i+s.owner)%types.length],radius:s.level>=14 ? .7 : s.level>=4 ? .4 : Math.min(radius,.5)};
}
