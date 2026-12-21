const lifetime=120, duration=.6, range=80, amount=10;
export const createLoot=()=>({boxes:[],target:null,elapsed:0});
export function dropLoot(loot,before,mobs){
 for(const m of mobs){
  if(before.mobs.get(m)?.hp&&!m.hp)loot.boxes.push({x:m.x,y:m.y,age:0});
 }
}
export function fits(field){
 return field.limit-field.hold[0]-field.hold[1]>=2*amount;
}
export function approach(loot,box,p){
 const dx=p.x-box.x,dy=p.y-box.y;
 const k=range/Math.max(range,Math.hypot(dx,dy));
 loot.target=box;loot.elapsed=0;
 return {x:box.x+dx*k,y:box.y+dy*k};
}
export function tickLoot(loot,field,p,dt){
 for(let i=loot.boxes.length-1;i>=0;i--){
  const b=loot.boxes[i];
  b.age+=dt;
  if(b.age>=lifetime&&b!==loot.target)loot.boxes.splice(i,1);
 }
 const b=loot.target;
 if(!b||p.goal)return false;
 if(Math.hypot(p.x-b.x,p.y-b.y)>range+.01||!fits(field)){
  loot.target=null;return false;
 }
 loot.elapsed+=dt;
 if(loot.elapsed+1e-9<duration)return false;
 loot.target=null;
 loot.boxes.splice(loot.boxes.indexOf(b),1);
 field.hold[0]+=amount;field.hold[1]+=amount;
 return true;
}

export function createLootView(){
 const pods=new Image(),dust=new Image(),hits=[];
 pods.src='assets/loot/crate.webp?v=2';
 dust.src='assets/loot/tractor.webp?v=2';
 function drawDrop(c,b,x,y,s,opacity){
  c.save();
  c.translate(x,y);c.scale(s,s);
  const frame=Math.floor(b.age*30)%120;
  const radius=32+1.4*Math.sin(b.age*7);
  const core=c.createRadialGradient(0,0,0,0,0,radius);
  core.addColorStop(0,'#fff78c');
  core.addColorStop(.18,'#ffde47');
  core.addColorStop(.4,'#ff9416ee');
  core.addColorStop(.61,'#ef5d0c66');
  core.addColorStop(.82,'#e84b001b');
  core.addColorStop(1,'#e84b0000');
  c.globalAlpha=opacity;
  c.fillStyle=core;c.fillRect(-34,-34,68,68);
  if(pods.naturalWidth){
   c.drawImage(pods,frame%12*160,Math.floor(frame/12)*160,160,160,-34,-34,68,68);
   // Warm spill across the inner faces of the rotating pods.
   c.globalCompositeOperation='lighter';c.globalAlpha=.31*opacity;
   c.fillRect(-34,-34,68,68);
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
     const opacity=1-loot.elapsed/(duration*.56);
     if(opacity>0)drawDrop(c,box,x,y,s,opacity);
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
   const dx=b.x-p.x,dy=b.y-p.y,d=Math.hypot(dx,dy);
   // The cargo dissolves in place. Only the motes travel to the hull.
   if(dust.naturalWidth){
    c.save();c.translate(w/2,h/2);c.rotate(Math.atan2(dy,dx));
    c.scale(s,s);c.globalCompositeOperation='lighter';
    const stretch=Math.max(.35,d/range);
    c.drawImage(dust,n%4*384,Math.floor(n/4)*192,384,192,d-122*stretch,-48,192*stretch,96);
    c.restore();
   }
   return true;
  }
 };
}
