export const minerals=['Azurit','Solarkern','Prismat','Ferron','Glazion','Dunkelglas','Sternlegierung'];
const thresholds=[0,400,1200,2400,4200,6500,9000];
export function rank(xp){
 const next=thresholds.findIndex(limit=>xp<limit);
 return next<0?{level:thresholds.length,next:null}:{level:next,next:thresholds[next]};
}
