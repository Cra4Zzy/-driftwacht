import {guns,rank} from './equipment.js?v=1';
import {pose} from './ship.js?v=6';
const modules=new Image();
modules.src='assets/hangar/modules.webp';
const mounts=[[2.45,0]];
for(const [x,y] of [[4.1,2.52],[2.7,2.52],[1.3,2.22],[.1,1.66],[-1.42,1.22],[-2.8,1.2],[-4.18,1.2]]){
 mounts.push([x,y],[x,-y]);
}
export function fittings(c,gear,heading,pixels,time){
 const {dx,dy}=pose(heading),level=rank(gear);
 c.save();c.resetTransform();
 c.translate(c.canvas.width/2,c.canvas.height/2);
 c.scale(pixels/16,pixels/16);
 if(level&&modules.naturalWidth){
  const size=2.65+.54*level;
  c.save();
  c.translate(-6.3+Math.sin(time*.001)*.32,-4.27+Math.cos(time*.0016)*.32);
  c.rotate(heading);
  c.drawImage(modules,(level-1)*320,320,320,320,-size/2,-size/2,size,size);
  c.restore();
 }
 gear.sets[gear.active].forEach((id,i)=>{
  const [x,y]=mounts[i];
  c.save();
  c.translate(x*dx-y*dy/.7,x*dy+y*dx*.7-.35);
  c.rotate(heading);
  const length=1.1+id*.11;
  c.fillStyle='#090d12';c.fillRect(-.59,-.19,length,.38);
  c.fillStyle='#8c959f';c.fillRect(-.57,-.16,.5,.28);
  c.fillStyle='#272e35';c.fillRect(-.48,-.09,.21,.19);
  c.fillStyle=guns[id].tint;
  for(let n=0;n<=id;n++)c.fillRect(-.03,(n-id/2)*.14-.045,length-.55,.09);
  c.restore();
 });
 c.restore();
}
