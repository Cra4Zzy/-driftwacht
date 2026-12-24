import {pose,place} from './ship.js?v=109';
import {ships} from './daten.js?v=109';

// Same pivot, height, and orthographic projection as art/goliath.py.
// The front and rear turntables are centered on their respective barrels.
const rails=[
 {center:2.515,tip:4.78,span:4.53,z:.28},
 {center:-3.18,tip:-.72,span:3.25,z:1.09}
];
export function mounts(count,heading,ship='k2'){
 if(!count)return [];
 if(ship!=='k2'){
  const facing=pose(heading);
  return ships[ship].sprite.mounts.slice(0,count).map(m=>{
   const [tipX,tipY]=place(facing,m);return {tipX,tipY};
  });
 }
 const {frame,dx,dy}=pose(heading);
 const result=[];
 for(let i=0;i<Math.min(count,4);i++){
  const row=i>>1,{center,tip,span,z}=rails[row];
  const side=i%2?span:-span;
  const x=(center+.5314)*dx-side*dy/.7;
  const y=(center+.5314)*dy+side*dx*.7-(z-.4)*Math.sqrt(.51);
  result.push({frame,row,x,y,tipX:x+(tip-center)*dx,tipY:y+(tip-center)*dy});
 }
 return result;
}
export function fittings(ctx,gear,heading,pixels,barrels){
 if((gear.profile?.ship||'k2')!=='k2')return; // other hulls carry fixed barrels
 const guns=gear.sets[gear.active].lasers.filter(item=>item?.group==='lasers'||item?.type==='lf1');
 if(!guns.length||!barrels?.naturalWidth)return;
 const left=Math.round((ctx.canvas.width-pixels)/2);
 const top=Math.round((ctx.canvas.height-pixels)/2);
 const size=pixels/3;
 ctx.save();ctx.resetTransform();
 ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
 for(const {frame,row,x,y} of mounts(guns.length,heading)){
  ctx.drawImage(barrels,frame%8*256,(Math.floor(frame/8)+8*row)*256,256,256,
   left+pixels/2+x*pixels/16-size/2,top+pixels/2+y*pixels/16-size/2,size,size);
 }
 ctx.restore();
}
