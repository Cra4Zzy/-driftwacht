import {required} from './galaxy.js';
import {rank} from './progression.js';
export const boosts={
 laser:{title:'Laser',ore:2,bonus:20},
 rocket:{title:'Raketen',ore:2,bonus:25},
 shield:{title:'Schild',ore:6,bonus:20},
 drive:{title:'Antrieb',ore:6,bonus:15}
};
export function timers(saved){
 return Object.fromEntries(Object.keys(boosts).map(k=>[k,Number.isFinite(saved?.[k])?Math.min(120,Math.max(0,saved[k])):0]));
}
export function activate(p,cargo,k){
 const b=boosts[k];
 if(!b||!(cargo[b.ore]>=1)||p.boosts[k]>0)return false;
 cargo[b.ore]--;
 p.boosts[k]=120;
 return true;
}
export function factor(p,k){
 return p.boosts?.[k]>0?1+boosts[k].bonus/100:1;
}
export function gateLevel(home,to){return required(home,to)}
export function accessible(player,home,to){
 return rank(player.xp).level>=gateLevel(home,to);
}
