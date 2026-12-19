import {rank} from './progression.js';
export const rounds={
 ammo:{label:'×1',title:'Standard',level:1,mult:1},
 twin:{label:'×2',title:'Doppelpuls',level:3,mult:2,qty:200,cost:420},
 surge:{label:'×3',title:'Überladung',level:10,mult:3,qty:100,cost:880},
 nova:{label:'×4',title:'Nova',level:24,mult:4,qty:50,cost:1500,ore:6},
 drain:{label:'SOG',title:'Schildentzug',level:7,mult:1,qty:100,cost:540},
 rockets:{label:'R1',title:'Standardrakete',level:1,mult:1},
 heavy:{label:'R2',title:'Schwerlast',level:8,mult:2,qty:10,cost:940},
 torpedo:{label:'R3',title:'Torpedo',level:18,mult:3,qty:5,cost:1280,ore:2}
};
export const families={laser:['ammo','twin','surge','nova','drain'],rocket:['rockets','heavy','torpedo']};
export function magazines(saved,xp){
 const result={};
 for(const [key,r] of Object.entries(rounds)){
  if(r.cost)result[key]=Number.isSafeInteger(saved?.[key])&&saved[key]>=0?saved[key]:0;
 }
 for(const [f,keys] of Object.entries(families)){
  const k=saved?.[f];
  result[f]=keys.includes(k)&&rank(xp).level>=rounds[k].level?k:keys[0];
 }
 return result;
}
export function quantity(p,key){return rounds[key].cost?p.mag[key]:p[key]}
export function consume(p,f){
 const key=p.mag[f];
 if(!quantity(p,key))return false;
 if(rounds[key].cost)p.mag[key]--;else p[key]--;
 return true;
}
export function buy(p,cargo,key){
 const r=rounds[key];
 if(!r?.cost||rank(p.xp).level<r.level||p.credits<r.cost||(r.ore!=null&&!cargo[r.ore]))return false;
 if(r.ore!=null)cargo[r.ore]--;
 p.credits-=r.cost;p.mag[key]+=r.qty;
 return true;
}
export function siphon(p,n,damage){
 const amount=Math.min(n.shield,damage);
 n.shield-=amount;
 p.shield=Math.min(p.maxShield,p.shield+amount);
 return amount;
}
