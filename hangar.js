import {items} from './equipment.js';
export const stock={laser:items.laser.map((_,i)=>+(i===0)),shield:items.shield.map((_,i)=>+(i===0))};
export const rookie=new URLSearchParams(globalThis.location?.search).get('pilot')==='rookie';
export const key=rookie?'space-engine-rookie':'space-engine-v06';
export function valid(l){return !!l&&['laser','shield'].every(t=>{const a=l[t+'s'];return Array.isArray(a)&&a.length===2&&a[0]>=0&&a.every(i=>Number.isInteger(i)&&i>=-1&&i<stock[t].length)&&stock[t].every((n,i)=>a.filter(x=>x===i).length<=n)})&&[0,1,2,4,6,8].includes(l.drones)&&[0,1,2].includes(l.formation)}
export function read(){try{return JSON.parse(localStorage.getItem(key))||{}}catch{return {}}}
export function save(data){try{localStorage.setItem(key,JSON.stringify(data));return true}catch{return false}}
