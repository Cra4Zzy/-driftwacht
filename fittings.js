import {pose,place} from './ship.js?v=119';
import {ships,armament} from './daten.js?v=119';
import {plan} from './waffenplan.js?v=119';

// What the hull carries on the outside, read from the active configuration and the hold.
export const everything=Object.freeze({pairs:2,centre:true,rockets:true});
export function loadout(gear){
 const lasers=gear.sets[gear.active].lasers,guns=lasers.filter(item=>item?.group==='lasers'||item?.type==='lf1');
 const heavy=guns.filter(item=>item.type===armament.heavyType).length,slots=lasers.length;
 return {
  pairs:!guns.length?0:guns.length>=Math.max(armament.least,slots*armament.second)?2:1,
  centre:heavy>0&&heavy>=slots*armament.heavy,
  rockets:Object.values(gear.profile?.rockets||{}).some(n=>n>0)
 };
}
// Names of the drawn parts: a side guns starboard, b port, m centre gun, w launcher.
export const parts=({pairs,centre,rockets})=>[...Array.from({length:pairs},(_,i)=>['a'+(i+1),'b'+(i+1)]).flat(),...(centre?['m']:[]),...(rockets?['w']:[])];

// Same pivot, height, and orthographic projection as art/goliath.py.
// The front and rear turntables are centered on their respective barrels.
const rails=[
 {center:2.515,tip:4.78,span:4.53,z:.28},
 {center:-3.18,tip:-.72,span:3.25,z:1.09}
];
// The four wing guns of the Goliath, count 0, 2 or 4.
export function mounts(count,heading){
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
// Muzzles in screen units, one list per salvo: first pair, second pair, centre gun.
export function muzzles(look,heading,ship='k2'){
 const facing=pose(heading),{sides,centre}=ships[ship].sprite,salvos=[];
 if(ship==='k2'){
  const tips=mounts(look.pairs*2,heading).map(m=>[m.tipX,m.tipY]);
  for(let i=0;i<tips.length;i+=2)salvos.push(tips.slice(i,i+2));
 }else for(const [x,y,z] of sides.slice(0,look.pairs))salvos.push([place(facing,[x,y,z]),place(facing,[x,-y,z])]);
 if(look.centre)salvos.push([place(facing,centre)]);
 return salvos;
}
// Rockets leave the racks in turn.
export function rack(heading,ship,turn=0){
 const [x,y,z]=ships[ship].sprite.racks;
 return place(pose(heading),[x,turn%2?-y:y,z]);
}
// Draws the weapons over the printed hull. What the hull covers is already cut away.
export function fittings(ctx,look,heading,pixels,atlas){
 const ship=atlas?.id||'k2',{span,sides,centre,racks}=ships[ship].sprite,sheet=atlas?.guns,own=plan[ship];
 const {width,height}=ctx.canvas;
 ctx.save();ctx.resetTransform();
 ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
 if(ship==='k2'&&atlas?.barrels?.naturalWidth){
  const left=Math.round((width-pixels)/2),top=Math.round((height-pixels)/2),size=pixels/3;
  for(const {frame,row,x,y} of mounts(look.pairs*2,heading))
   ctx.drawImage(atlas.barrels,frame%8*256,(Math.floor(frame/8)+8*row)*256,256,256,
    left+pixels/2+x*pixels/16-size/2,top+pixels/2+y*pixels/16-size/2,size,size);
 }
 if(sheet?.naturalWidth&&own){
  const facing=pose(heading),size=Math.round(pixels*span/16),k=size/own.cell;
  const left=Math.round((width-size)/2),top=Math.round((height-size)/2);
  // Parts further away first.
  const depth=name=>{
   if(name==='h')return -99;
   const [x,y]=name==='m'?centre:name==='w'?racks:sides[name[1]-1];
   return place(facing,name==='m'?[x-2,0,0]:name==='w'?[x,0,0]:[x-2,name[0]==='a'?y:-y,0])[1];
  };
  const names=(ship==='k2'?['h',...parts({...look,pairs:0})]:parts(look)).filter(n=>own.parts[n]);
  for(const name of names.sort((a,b)=>depth(a)-depth(b))){
   const [x,y,w,h,l,t]=own.parts[name].slice(facing.frame*6,facing.frame*6+6);
   ctx.drawImage(sheet,x,y,w,h,left+l*k,top+t*k,w*k,h*k);
  }
 }
 ctx.restore();
}
