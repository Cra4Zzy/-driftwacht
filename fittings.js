import {pose} from './ship.js?v=6';

// LF-1 unlocks the lateral mounts only. Additional units contribute to
// the volley without extending the hull with a row of fifteen barrels.
export function mounts(count,heading){
 if(!count)return [];
 const {dx,dy}=pose(heading);
 return (count===1?[-1]:[-1,1]).map(side=>{
  const x=2.05*dx-side*4.5*dy/.7,y=2.05*dy+side*4.5*dx*.7-.09;
  return {x,y,dx,dy,tipX:x+2.55*dx,tipY:y+2.55*dy};
 });
}
function sleeve(c,x,length,radius,colors){
 const g=c.createLinearGradient(0,-radius,0,radius);
 colors.forEach((v,i)=>g.addColorStop(i/(colors.length-1),v));
 c.fillStyle=g;
 c.fillRect(x,-radius,length,2*radius);
}
function cannon(c){
 const steel=['#393537','#c9c4a8','#847e6c','#353334','#161518','#544c44'];
 const band=['#171418','#716b61','#211f1d','#080709','#322e29'];
 const red=['#460909','#f06d46','#98201c','#4a0909','#190702'];
 c.fillStyle='#060607aa';c.fillRect(-.85,-.37,1.82,.94);
 sleeve(c,.8,1.75,.066,['#fcdd9a','#977041','#1a1616']);
 sleeve(c,2.38,.17,.086,steel);
 sleeve(c,-.81,1.67,.39,band);
 sleeve(c,-.9,.26,.45,steel);
 sleeve(c,-.65,.17,.43,red);
 sleeve(c,-.46,1.09,.39,steel);
 for(let i=0;i<4;i++)sleeve(c,-.36+i*.1,.037,.31,band);
 sleeve(c,.53,.26,.34,band);
 sleeve(c,.78,.08,.28,red);
 sleeve(c,.86,.27,.22,steel);
 sleeve(c,1.13,.14,.14,band);
}
export function fittings(ctx,gear,heading,pixels){
 const guns=gear.sets[gear.active].lasers.filter(item=>item?.type==='lf1');
 for(const {x,y,dx,dy} of mounts(guns.length,heading)){
  ctx.save();ctx.resetTransform();
  ctx.translate(ctx.canvas.width/2,ctx.canvas.height/2);
  ctx.scale(pixels/16,pixels/16);ctx.translate(x,y);
  ctx.rotate(Math.atan2(dy,dx));ctx.scale(Math.hypot(dx,dy),1);
  cannon(ctx);ctx.restore();
 }
}
