import {width,height} from './flight.js?v=3';
import {station} from './station.js?v=4';

export const capacity={phoenix:100,k2:1500};
const names=['Prometium','Endurium'];
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const valid=(p,rocks)=>p.x>65&&p.y>65&&p.x<width-65&&p.y<height-65
 &&distance(p,station)>station.radius+65
 &&rocks.every(r=>distance(r,p)>125);
function site(rocks,random,near,pilot){
 for(let i=0;i<60;i++){
  const p={x:random()*width,y:random()*height};
  if(near&&i<20){
   const angle=random()*Math.PI*2,d=145+random()*150;
   p.x=near.x+d*Math.cos(angle);p.y=near.y+d*Math.sin(angle);
  }
  if(pilot&&distance(p,pilot)<1450)continue;
  if(!valid(p,rocks))continue;
  const neighbors=rocks.filter(r=>distance(r,p)<320);
  if(neighbors.length>1||neighbors.some(r=>rocks.some(q=>q!==r&&distance(q,r)<320)))continue;
  return p;
 }
 return null;
}
export function createField(random=Math.random,ship='k2'){
 const rocks=[],hold=[0,0];
 function add(p,kind){
  if(p)rocks.push({...p,kind,variant:Math.floor(random()*6),phase:random()*6.28,delay:0});
 }
 // Two finds just outside the western approach, then scattered singles and pairs.
 add({x:station.x-1120,y:station.y+160},1);
 add({x:station.x-1280,y:station.y+300},0);
 for(let i=0;i<360;i++){
  const near=i%5===1?rocks.at(-1):null;
  add(site(rocks,random,near),random()<.5?0:1);
 }
 return {rocks,hold,limit:capacity[ship],random,target:null,sparks:[]};
}
export function cargo(f){
 return {cargo:f.hold[0]+f.hold[1],limit:f.limit,prometium:f.hold[0],endurium:f.hold[1]};
}
export function tickField(f,p,dt){
 for(const r of f.rocks){
  if(!r.delay)continue;
  r.delay-=dt;
  if(r.delay<=0){
   const loc=site(f.rocks,f.random,null,p);
   if(loc)Object.assign(r,loc,{delay:0});else r.delay=2;
  }
 }
 for(const s of f.sparks)s.age+=dt;
 while(f.sparks[0]?.age>.65)f.sparks.shift();
 const r=f.target;
 if(!r)return;
 if(p.goal&&p.goal!==r){f.target=null;return}
 if(distance(p,r)>3){if(!p.goal)f.target=null;return}
 f.target=null;p.goal=null;
 if(r.delay)return;
 if(cargo(f).cargo>=f.limit)return 'Laderaum voll';
 f.hold[r.kind]++;
 r.delay=28+f.random()*22;
 f.sparks.push({x:r.x,y:r.y,age:0});
 return '+1 '+names[r.kind];
}

export function createOreView(){
 const atlas=new Image();
 atlas.src='assets/ore/veins.webp?v=1';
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
  hover(x,y){mouse={x,y};return !!at(x,y)},
  draw(ctx,f,p,w,h,s,now){
   const hovered=mouse&&at(mouse.x,mouse.y);
   hits.length=0;
   ctx.save();
   if(atlas.naturalWidth)for(const r of f.rocks){
    if(r.delay)continue;
    const x=w/2+(r.x-p.x)*s,y=h/2+(r.y-p.y)*s;
    const size=Math.max(26,s*37);
    if(x<-size||x>w+size||y<-size||y>h+size)continue;
    hits.push({x,y,r,radius:Math.max(20,size*.48)});
    const t=now*.001+r.phase;
    ctx.save();ctx.translate(x,y);ctx.rotate(.18*Math.sin(t*.72)+r.phase);
    ctx.drawImage(atlas,r.variant*192,r.kind*192,192,192,-size/2,-size/2,size,size);
    const flash=Math.max(0,Math.cos(t*2.15))**14;
    if(flash>.01){
     const u=size*.16,v=-size*.15;
     const g=ctx.createRadialGradient(u,v,0,u,v,size*.51);
     g.addColorStop(0,'white');g.addColorStop(.23,r.kind?'#83daffb0':'#ff793ba8');g.addColorStop(1,'transparent');
     ctx.globalCompositeOperation='lighter';ctx.globalAlpha=flash;
     ctx.fillStyle=g;ctx.fillRect(-size,-size,2*size,2*size);
    }
    ctx.restore();
    if(hovered===r||f.target===r){
     ctx.font='bold 13px Arial';ctx.textAlign='center';ctx.lineWidth=3;
     ctx.strokeStyle='#000';ctx.fillStyle=r.kind?'#b9edff':'#ffb38b';
     ctx.strokeText(names[r.kind],x,y-size*.5-5);ctx.fillText(names[r.kind],x,y-size*.5-5);
    }
   }
   ctx.restore();
   return !!hits.length;
  },
  particles(ctx,f,p,w,h,s){
   ctx.save();ctx.globalCompositeOperation='lighter';
   for(const a of f.sparks){
    const t=a.age/.65;
    for(let i=0;i<26;i++){
     const x=w/2+(a.x-p.x+Math.sin(i*17)*(1-t)*17)*s;
     const y=h/2+(a.y-p.y+(42+i%9*3)*(1-t)-t*22)*s;
     ctx.globalAlpha=(1-t)*.85;ctx.fillStyle=i%3?'#49dcff':'white';
     ctx.fillRect(x,y,1.3*s,(2+i%6)*s);
    }
   }
   ctx.restore();
   return !!f.sparks.length;
  }
 };
}
