import {galaxy,required} from './galaxy.js';
import {rank,minerals} from './progression.js';

const targets=['Plünderer','Corsair Hunter','Sentinel Heavy','Splitter','Sichel','Bastion','Phantom','Brecher','Archon'];
// Intro jobs can be completed in any faction. Sector jobs have stable numeric IDs.
export const jobs=[
 {title:'Erster Abschuss',action:'kill',goal:1,text:'Einen Gegner zerstören',xp:32,cr:45},
 {title:'Erste Fracht',action:'mine',target:0,goal:3,text:'3 Platin abbauen',xp:40,cr:55},
 {title:'Sprungfreigabe',action:'jump',goal:1,text:'Durch ein Portal fliegen',xp:60,cr:75}
];
for(const [map,s] of galaxy.entries()){
 const kind=[0,3,4,5,6,8,7,4,7,8,8][s.zone];
 const goal=kind===8?1:4+2*s.zone;
 const ore=s.ores.at(-1),units=Math.min(20,5+2*s.zone);
 jobs.push({map,title:s.code+' · Jagd',action:'kill',target:kind,goal,text:goal+' × '+targets[kind]+' zerstören',xp:75+s.level*120,cr:60+s.level*18},
 {map,title:s.code+' · Bergbau',action:'mine',target:ore,goal:units,text:units+' '+minerals[ore]+' abbauen',xp:60+s.level*45,cr:45+s.level*10});
}
export function journal(saved){
 const counts=jobs.map((j,i)=>Number.isSafeInteger(saved?.counts?.[i])?Math.min(j.goal,Math.max(0,saved.counts[i])):0);
 const paid=jobs.map((j,i)=>saved?.paid?.[i]===true&&counts[i]===j.goal);
 const active=Number.isInteger(saved?.active)&&jobs[saved.active]&&!paid[saved.active]?saved.active:saved?-1:0;
 return {counts,paid,active};
}
export function eligible(p,i,home){
 const j=jobs[i];
 if(!j||p.journal.paid[i])return false;
 if(i<3)return i===0||p.journal.paid[i-1];
 return required(home,j.map)<=rank(p.xp).level;
}
export function record(p,action,map,target,amount=1){
 const l=p.journal,i=l.active,j=jobs[i];
 if(!j||j.action!==action||j.map!=null&&j.map!==map||j.target!=null&&j.target!==target||l.counts[i]>=j.goal)return false;
 l.counts[i]=Math.min(j.goal,l.counts[i]+amount);
 return true;
}
export function claim(p,i){
 const l=p.journal,j=jobs[i];
 if(!j||l.paid[i]||l.counts[i]!==j.goal)return false;
 l.paid[i]=true;p.xp+=j.xp;p.credits+=j.cr;
 if(l.active===i)l.active=i<2?i+1:-1;
 return true;
}
