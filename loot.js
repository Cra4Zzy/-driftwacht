const lifetime=120, duration=.6, range=88, amount=10;
export const createLoot=()=>({boxes:[],target:null,elapsed:0});
export function dropLoot(loot,before,mobs){
 for(const m of mobs){
  if(before.mobs.get(m)?.hp&&!m.hp)loot.boxes.push({x:m.x,y:m.y,age:0});
 }
}
export function fits(field){
 return field.limit-field.hold[0]-field.hold[1]>=2*amount;
}
// Screen north is negative world Y. The intake stays above the cargo.
const intakeY=box=>Math.max(0,box.y-range);
export function approach(state,item){
 state.target=item;state.elapsed=0;
 state.destination={x:item.x,y:intakeY(item)};
 return state.destination;
}
export function opacity(state){
 return Math.max(0,1-state.elapsed/(duration*.56));
}
export function collect(state,p,dt){
 const item=state.target;
 if(!item)return false;
 if(p.goal){
  if(p.goal!==state.destination)state.target=null;
  return false;
 }
 if(Math.hypot(p.x-item.x,p.y-intakeY(item))>.01){
  state.target=null;return false;
 }
 state.elapsed+=dt;
 if(state.elapsed+1e-9<duration)return false;
 state.target=null;
 return true;
}
export function tickLoot(loot,field,p,dt){
 for(let i=loot.boxes.length-1;i>=0;i--){
  const b=loot.boxes[i];
  b.age+=dt;
  if(b.age>=lifetime&&b!==loot.target)loot.boxes.splice(i,1);
 }
 const b=loot.target;
 if(!fits(field)){loot.target=null;return false}
 if(!collect(loot,p,dt))return false;
 loot.boxes.splice(loot.boxes.indexOf(b),1);
 field.hold[0]+=amount;field.hold[1]+=amount;
 return true;
}

export function createLootView(){
 const pods=new Image(),dust=new Image(),hits=[];
 pods.src='assets/loot/crate.webp?v=3';
 dust.src='assets/loot/tractor.webp?v=2';
 function drawDrop(c,b,x,y,s,opacity){
  c.save();
  c.translate(x,y);c.scale(s,s);
  const frame=Math.floor(b.age*30)%120;
  const radius=33+1.6*Math.sin(b.age*5);
  const core=c.createRadialGradient(0,0,0,0,0,radius);
  core.addColorStop(0,'#ffec80');
  core.addColorStop(.24,'#ffae22da');
  core.addColorStop(.45,'#ff7b1170');
  core.addColorStop(.74,'#fa570819');
  core.addColorStop(1,'#e84b0000');
  c.globalAlpha=opacity;
  c.fillStyle=core;c.fillRect(-36,-36,72,72);
  if(pods.naturalWidth){
   c.imageSmoothingQuality='high';
   c.drawImage(pods,frame%12*224,Math.floor(frame/12)*224,224,224,-36,-36,72,72);
   c.globalCompositeOperation='lighter';c.globalAlpha=.24*opacity;
   c.fillRect(-36,-36,72,72);
   // Short glints on the rotating facets, like the ore glints.
   const phase=b.age*Math.PI/2;
   const flash=Math.max(0,Math.cos(phase*3))**20;
   if(flash>.01){
    c.globalAlpha=flash*opacity;
    c.translate(6*Math.cos(phase),-5);
    const g=c.createRadialGradient(0,0,0,0,0,9);
    g.addColorStop(0,'#fff');g.addColorStop(1,'#ffdfaa00');
    c.fillStyle=g;
    c.fillRect(-9,-.55,18,1.1);c.fillRect(-.55,-9,1.1,18);
   }
  }
  c.restore();
 }
 return {
  at(x,y){return hits.find(h=>Math.hypot(x-h.x,y-h.y)<=h.r)?.box},
  draw(c,loot,p,w,h,s){
   hits.length=0;
   for(const box of loot.boxes){
    const x=w/2+(box.x-p.x)*s,y=h/2+(box.y-p.y)*s;
    const r=Math.max(16,28*s);
    if(x<-r||y<-r||x>w+r||y>h+r)continue;
    if(box===loot.target&&!p.goal){
     const alpha=opacity(loot);
     if(alpha>0)drawDrop(c,box,x,y,s,alpha);
     continue;
    }
    hits.push({x,y,r,box});
    drawDrop(c,box,x,y,s,1);
   }
   return hits.length>0;
  },
  capture(c,loot,p,w,h,s){
   const b=loot.target;
   if(!b||p.goal)return false;
   const t=loot.elapsed/duration,n=Math.min(31,Math.floor(t*32));
   const d=b.y-p.y;
   // The cargo dissolves in place. Only the motes travel to the hull.
   if(dust.naturalWidth){
    c.save();c.translate(w/2,h/2);c.rotate(Math.PI/2);
    c.scale(s,s);c.globalCompositeOperation='lighter';
    const stretch=d/80;
    c.drawImage(dust,n%4*384,Math.floor(n/4)*192,384,192,d-122*stretch,-48,192*stretch,96);
    c.restore();
   }
   return true;
  }
 };
}
