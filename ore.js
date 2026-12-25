import {collect} from './loot.js?v=111';
import {width,height} from './flight.js?v=111';
import {station} from './station.js?v=111';
import {ships,sectors,ores,home} from './daten.js?v=111';

const names=ores;
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const valid=(p,rocks,sector)=>p.x>65&&p.y>65&&p.x<width-65&&p.y<height-65
 &&(!sectors[sector].station||distance(p,station)>station.radius+65)
 &&rocks.every(r=>distance(r,p)>125);
function site(rocks,random,near,pilot,sector){
 for(let i=0;i<60;i++){
  const p={x:random()*width,y:random()*height};
  if(near&&i<20){
   const angle=random()*Math.PI*2,d=145+random()*150;
   p.x=near.x+d*Math.cos(angle);p.y=near.y+d*Math.sin(angle);
  }
  if(pilot&&distance(p,pilot)<1450)continue;
  if(!valid(p,rocks,sector))continue;
  const neighbors=rocks.filter(r=>distance(r,p)<320);
  if(neighbors.length>1||neighbors.some(r=>rocks.some(q=>q!==r&&distance(q,r)<320)))continue;
  return p;
 }
 return null;
}
export function createField(random=Math.random,ship='k2',sector=home){
 const rocks=[],hold=[0,0];
 function add(p,kind){
  if(p)rocks.push({...p,kind,variant:Math.floor(random()*3),phase:random()*6.28,delay:0});
 }
 // Two finds just outside the western approach, then scattered singles and pairs.
 if(sectors[sector].station){
  add({x:station.x-station.radius-120,y:station.y+536},1);
  add({x:station.x-station.radius-280,y:station.y+676},0);
 }
 for(let i=0;i<360;i++){
  const near=i%5===1?rocks.at(-1):null;
  add(site(rocks,random,near,null,sector),random()<.5?0:1);
 }
 return {rocks,hold,sector,limit:ships[ship].cargo,random,target:null,elapsed:0};
}
export function cargo(f){
 return {cargo:f.hold.slice(0,6).reduce((a,b)=>a+b,0),limit:f.limit,prometium:f.hold[0],endurium:f.hold[1]};
}
export function tickField(f,p,dt){
 for(const r of f.rocks){
  if(!r.delay)continue;
  r.delay-=dt;
  if(r.delay<=0){
   const loc=site(f.rocks,f.random,null,p,f.sector);
   if(loc)Object.assign(r,loc,{delay:0});else r.delay=2;
  }
 }
 const r=f.target;
 if(!r)return;
 if(r.delay){f.target=null;return}
 if(cargo(f).cargo>=f.limit){f.target=null;return 'Laderaum voll'}
 if(!collect(f,p,dt))return;
 f.hold[r.kind]++;
 r.delay=28+f.random()*22;
 return '+1 '+names[r.kind];
}

// Six meshes, four rows of twelve orthographic views per mesh.
export function oreFrame(r,now){
 const cycle=now/(3100+r.variant*310)+r.phase/(2*Math.PI);
 const pose=48*(cycle-Math.floor(cycle));
 const frame=Math.floor(pose);
 return {base:48*(r.kind*3+r.variant),frame,next:(frame+1)%48,weight:pose-frame};
}

function shine(c,x,y,size,kind,alpha,star){
 const g=c.createRadialGradient(x,y,0,x,y,size);
 g.addColorStop(0,star?'#ffffff':kind?'#329cff':'#ff450b');
 g.addColorStop(.33,kind?'#227aff66':'#ff391244');
 g.addColorStop(1,'transparent');
 c.globalCompositeOperation='lighter';c.globalAlpha=alpha;
 c.fillStyle=g;c.fillRect(x-size,y-size,size*2,size*2);
 if(!star)return;
 c.fillStyle='#f8fcff';c.beginPath();
 for(let i=0;i<8;i++){
  const a=i*Math.PI/4,d=size*(i%2?.082:.89);
  c.lineTo(x+Math.cos(a)*d,y+Math.sin(a)*d);
 }
 c.closePath();c.fill();
}

export function createOreView(){
 const atlas=new Image();
 atlas.src='assets/ore/veins.webp?v=2';
 const tile=document.createElement('canvas');
 tile.width=tile.height=128;
 const mix=tile.getContext('2d');
 function view(index,opacity){
  mix.globalAlpha=opacity;
  mix.drawImage(atlas,index%12*128,Math.floor(index/12)*128,128,128,0,0,128,128);
 }
 function rock(ctx,r,size,alpha,now){
    const {base,frame,next,weight}=oreFrame(r,now);
    mix.clearRect(0,0,128,128);
    mix.globalCompositeOperation='lighter';
    view(base+frame,1-weight);view(base+next,weight);
    ctx.save();
    ctx.globalAlpha=alpha;ctx.imageSmoothingQuality='high';
    ctx.drawImage(tile,-size/2,-size/2,size,size);
    const angle=(frame+weight)*Math.PI/24;
    shine(ctx,-.08*size,.19*size,.45*size,r.kind,alpha*(.46+.19*Math.sin(angle*2)),false);
    const flash=Math.max(0,Math.cos(angle-(r.variant+1)*1.1))**28;
    if(flash>.01)shine(ctx,.16*size,-.18*size,.32*size,r.kind,alpha*flash,true);
    ctx.restore();
 }
 const hits=[];
 let mouse;
 function at(x,y){
  let best,d=Infinity;
  for(const h of hits){
   const gap=Math.hypot(h.x-x,h.y-y);
   if(gap<h.radius&&gap<d){best=h.r;d=gap}
  }
  return best;
 }
 return {
  at,
  carried(c,r,s,alpha,now){
   if(atlas.naturalWidth)rock(c,r,Math.max(27/s,39),alpha,now);
  },
  hover(x,y){mouse={x,y};return !!at(x,y)},
  draw(ctx,f,p,w,h,s,now){
   const hovered=mouse&&at(mouse.x,mouse.y);
   hits.length=0;
   ctx.save();
   if(atlas.complete&&atlas.naturalWidth)for(const r of f.rocks){
    if(r.delay)continue;
    const x=w/2+(r.x-p.x)*s,y=h/2+(r.y-p.y)*s;
    const size=Math.max(27,s*39);
    if(x<-size||x>w+size||y<-size||y>h+size)continue;
    if(f.target===r&&!p.goal)continue;
    hits.push({x,y,r,radius:Math.max(20,size*.48)});
    ctx.save();ctx.translate(x,y);rock(ctx,r,size,1,now);ctx.restore();
    if(hovered===r||f.target===r){
     ctx.font='bold 13px Arial';ctx.textAlign='center';ctx.lineWidth=3;
     ctx.strokeStyle='#000';ctx.fillStyle=r.kind?'#b9edff':'#ffb38b';
     ctx.strokeText(names[r.kind],x,y-size*.5-5);ctx.fillText(names[r.kind],x,y-size*.5-5);
    }
   }
   ctx.restore();
   return !!hits.length;
  }
 };
}
