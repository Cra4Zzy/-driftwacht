export const minerals=['Platin','Gold','Iridium','Schrott','Glazion','Dunkelglas','Sternlegierung'];
// Cost from level L to L+1. At 18k XP/h, 40 -> 41 is a day of play.
export function levelCost(l){
 if(l>=50)return 0;
 if(l<6)return [0,80,160,260,400,600][l];
 if(l<28)return Math.round(850*Math.pow(1.158,l-6)/10)*10;
 return Math.round(432000*Math.pow(l<40?1.27:1.115,l-40)/100)*100;
}
export const thresholds=[0];
for(let l=1;l<50;l++)thresholds.push(thresholds[l-1]+levelCost(l));
export function rank(xp){
 const next=thresholds.findIndex(limit=>xp<limit);
 const level=next<0?50:Math.max(1,next),start=thresholds[level-1];
 return {level,start,next:thresholds[level]??null,progress:level===50?1:(xp-start)/levelCost(level)};
}
// Enemies have fixed strength by region, independent of the pilot.
export function encounter(kind,radius){
 const band=radius<.22?0:radius<.58?1:2;
 const specialist=[
  [115,23,23,34], [455,54,121,124], [890,89,174,184],
  [1650,126,207,238], [3100,188,295,347], [6200,258,480,570]
 ][kind-3];
 const [hp,attack,xp,credits]=specialist??[
  [[62,19,12,24],[138,31,24,44],[345,53,48,85]],
  [[240,41,95,89],[560,72,148,150],[1200,115,208,225]],
  [[810,103,145,192],[1950,154,224,276],[3850,225,330,430]]
 ][band][kind];
 return {hp,attack,xp,credits,band};
}
