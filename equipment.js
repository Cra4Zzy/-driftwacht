export const guns=[
 {name:'LF-1',damage:60,cost:400,tint:'#ff5343'},
 {name:'LF-2',damage:100,cost:1200,tint:'#ffb346'},
 {name:'LF-3',damage:150,cost:3200,tint:'#5edbff'}
];
export const rounds=['LCB-10','MCB-25','MCB-50'];
export const droneCost=800, milestones=[0,3,10];
export function createGear(){
 return {owned:[2,0,0],sets:[[0],[0]],active:0,round:0,spent:0,droneXP:null};
}
export function rank(g){
 return g.droneXP===null?0:milestones.filter(n=>g.droneXP>=n).length;
}
export function stats(g){
 const slots=g.sets[g.active],level=rank(g),full=slots.length===15&&slots.every(i=>i===2);
 const cost=slots.length*(g.round+1);
 const damage=Math.round(slots.reduce((sum,id)=>sum+guns[id].damage,0)*(g.round+1)*(1+level*.05));
 return {slots,cost,damage,level,color:!full?'red':g.round===2?'green':'blue'};
}
export function credits(e){return e.kills*400-e.gear.spent}
export function change(e,op,id){
 const g=e.gear,slots=g.sets[g.active];
 if(op==='set'&&[0,1].includes(id))g.active=id;
 else if(op==='round'&&rounds[id])g.round=id;
 else if(op==='buy'&&guns[id]&&g.owned[id]<15&&credits(e)>=guns[id].cost){
  g.spent+=guns[id].cost;g.owned[id]++;
 }else if(op==='mount'&&guns[id]&&slots.length<15&&slots.filter(i=>i===id).length<g.owned[id]){
  slots.push(id);
 }else if(op==='remove'&&Number.isInteger(id)&&id>=0&&id<slots.length)slots.splice(id,1);
 else if(op==='drone'&&g.droneXP===null&&credits(e)>=droneCost){
  g.spent+=droneCost;g.droneXP=0;
 }else if(op==='refill')e.ammo=1000;
 else return false;
 return true;
}
const key=home=>'driftwacht.k2.v1.'+home;
export function saveGear(e,home){
 try{
  localStorage.setItem(key(home),JSON.stringify({gear:e.gear,kills:e.kills,ammo:e.ammo}));
  return true;
 }catch{return false}
}
export function loadGear(e,home){
 try{
  const {gear:g,kills,ammo}=JSON.parse(localStorage.getItem(key(home)));
  const count=(n,max)=>Number.isSafeInteger(n)&&n>=0&&n<=max;
  if(!count(kills,1e9)||!count(ammo,1000)||!count(g.active,1)||!count(g.round,2)||
    !(g.droneXP===null||count(g.droneXP,kills))||!count(g.spent,kills*400)||
    !Array.isArray(g.owned)||g.owned.length!==3||!g.owned.every(n=>count(n,15))||g.owned[0]<2||
    !Array.isArray(g.sets)||g.sets.length!==2||!g.sets.every(set=>Array.isArray(set)&&set.length<=15&&
      set.every(i=>count(i,2))&&guns.every((_,i)=>set.filter(n=>n===i).length<=g.owned[i])))return false;
  const spent=g.owned.reduce((sum,n,i)=>sum+(n-(i===0?2:0))*guns[i].cost,g.droneXP===null?0:droneCost);
  if(g.spent!==spent)return false;
  Object.assign(e,{gear:g,kills,ammo});return true;
 }catch{return false}
}
