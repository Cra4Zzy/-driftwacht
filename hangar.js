import {items} from './equipment.js';
export const stock={laser:items.laser.map((_,i)=>+(i===0)),shield:items.shield.map((_,i)=>+(i===0))};
const pilot=new URLSearchParams(globalThis.location?.search).get('pilot');
export const rookie=pilot==='rookie';
export const testFlight=pilot==='test-0917'||documentIsTest();
function documentIsTest(){return globalThis.document?.documentElement?.dataset?.testFlight==='0917'}
export const key=testFlight?'space-engine-test-0917':rookie?'space-engine-rookie':'space-engine-v06';
export function available(l,t,i){
 const ship=l[t+'s'].filter(x=>x===i).length;
 const reserved=(l.slots||[]).filter(x=>x?.type===t&&x.id===i).length;
 return stock[t][i]-ship-reserved;
}
export function valid(l){
 if(!l)return false;
 if(l.slots!==undefined&&(!Array.isArray(l.slots)||l.slots.length>8||l.slots.some(m=>m!==null&&
  (!['laser','shield'].includes(m?.type)||!Number.isInteger(m.id)||!items[m.type][m.id]))))return false;
 return ['laser','shield'].every(t=>{const a=l[t+'s'];return Array.isArray(a)&&a.length===2&&a[0]>=0&&a.every(i=>Number.isInteger(i)&&i>=-1&&i<stock[t].length)&&stock[t].every((n,i)=>available(l,t,i)>=0)})&&[0,1,2,4,6,8].includes(l.drones)&&[0,1,2].includes(l.formation)}
export function read(){try{return JSON.parse(localStorage.getItem(key))||{}}catch{return {}}}
export function save(data){try{localStorage.setItem(key,JSON.stringify(data));return true}catch{return false}}
