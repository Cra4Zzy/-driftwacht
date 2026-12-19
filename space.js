import {portalPosition} from './galaxy.js';
// Distances are in radar cells. The ten columns and ten rows have different world scales.
export const dockPoint={x:-34,z:13};
export function blocks(a,b,sector){
 return Math.hypot((a.x-b.x)*10/sector.width,(a.z-b.z)*10/sector.height);
}
// Contact range stays fixed even in the outer sectors.
export const radarRange=190;
export function onRadar(n,ship){
 const p=n.root.position;
 return n.respawn<=0&&Math.hypot(p.x-ship.x,p.z-ship.z)<=radarRange;
}
export function oreField(index,sector,types){
 let seed=783+index;
 const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
 const hw=sector.width/2,hh=sector.height/2;
 const sites=[];
 // One site per cell of a jittered survey grid. Keep the two portal approaches clear.
 const cols=9+Math.floor((sector.width-2100)/280),rows=Math.round(cols*.65),total=cols*rows;
 for(let col=0;col<cols;col++)for(let row=0;row<rows;row++){
  const x=(col+.23+.54*random())*sector.width/cols-hw;
  const z=(row+.23+.54*random())*sector.height/rows-hh;
  const pos={x,z};
  if(blocks(pos,dockPoint,sector)<1.07||(sector.links||[0,1]).some((_,j)=>{const [u,v]=portalPosition(sector,j);return Math.hypot(x-u,z-v)<45}))continue;
  sites.push([x,z,types[Math.floor(random()*types.length)]]);
 }
 // Replace rejected cells near the edge of the quiet zone.
 for(let i=0;sites.length<total&&i<128;i++){
  const a=i*2.4+.22;
  const radius=.116+Math.floor(i/16)*.04;
  const x=dockPoint.x+Math.cos(a)*sector.width*radius,z=dockPoint.z+Math.sin(a)*sector.height*radius;
  if(sites.every(([u,v])=>Math.hypot(u-x,v-z)>78))sites.push([x,z,types[i%types.length]]);
 }
 while(sites.length>total)sites.splice(Math.floor(random()*sites.length),1);
 return sites;
}
