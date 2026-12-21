const lifetime=120, duration=.8, range=96, amount=10;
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
 const crate=new Image(),beam=new Image(),hits=[];
 crate.src='assets/loot/crate.webp';beam.src='assets/loot/tractor.webp';
 function drawBox(c,b,x,y,size){
  const n=Math.floor(b.age*24)%120;
  if(crate.naturalWidth)c.drawImage(crate,n%12*160,Math.floor(n/12)*160,160,160,x-size/2,y-size/2,size,size);
  else {c.fillStyle='#ffae52';c.fillRect(x-size/4,y-size/4,size/2,size/2)}
 }
 return {
  at(x,y){return hits.find(h=>Math.hypot(x-h.x,y-h.y)<=h.r)?.box},
  draw(c,loot,p,w,h,s){
   hits.length=0;
   for(const box of loot.boxes){
    if(box===loot.target&&!p.goal)continue;
    const x=w/2+(box.x-p.x)*s,y=h/2+(box.y-p.y)*s;
    const r=Math.max(16,19*s);
    if(x<-r||y<-r||x>w+r||y>h+r)continue;
    hits.push({x,y,r,box});
    drawBox(c,box,x,y,36*s);
   }
   return hits.length>0;
  },
  capture(c,loot,p,w,h,s){
   const b=loot.target;
   if(!b||p.goal)return false;
   const t=loot.elapsed/duration,n=Math.min(31,Math.floor(t*32));
   const dx=b.x-p.x,dy=b.y-p.y,d=Math.hypot(dx,dy);
   const pull=Math.min(1,Math.max(0,(t-.22)/.58))**2;
   c.save();c.translate(w/2,h/2);c.scale(s,s);
   if(beam.naturalWidth){
    c.save();c.rotate(Math.atan2(dy,dx));c.scale(Math.max(.35,d/range),1);
    c.globalCompositeOperation='lighter';
    c.drawImage(beam,n%4*384,Math.floor(n/4)*192,384,192,-42,-48,192,96);
    c.restore();
   }
   if(pull<1)drawBox(c,b,dx*(1-pull),dy*(1-pull),36*(1-pull));
   c.restore();return true;
  }
 };
}
