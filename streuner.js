import {shipPixels,sourceRect} from './ship.js?v=5';
import {width,height} from './flight.js?v=1';
import {encounter,step,toggleAttack} from './encounter.js?v=3';

export const projection=.78;
export function npcPose(heading){
 const yaw=Math.atan2(Math.cos(heading),-Math.sin(heading)/projection);
 const frame=(Math.round(yaw*32/Math.PI)+64)%64;
 const angle=frame*Math.PI/32;
 return {frame,dx:Math.sin(angle),dy:-Math.cos(angle)*projection};
}

function exhaust(c,x,y,u,{dx,dy},t){
 const length=Math.hypot(dx,dy);
 c.save();
 c.translate(x-dx*3.62*u,y-(dy*3.62+1.07*Math.sqrt(1-projection**2))*u);
 c.rotate(Math.atan2(-dy,-dx));c.scale(u*length*(1+.07*Math.sin(t*31)),u);
 c.globalCompositeOperation='lighter';
 for(const [w,l,a,b] of [[.66,6.6,'#82eaff9c','#49869600'],[.28,3.8,'#ffffff','#42c9ff00']]){
  const g=c.createLinearGradient(0,0,l,0);g.addColorStop(0,a);g.addColorStop(1,b);
  c.fillStyle=g;c.beginPath();c.moveTo(-.12,-w*.46);c.quadraticCurveTo(1,-w,l,0);
  c.quadraticCurveTo(1,w,-.12,w*.46);c.fill();
 }
 c.restore();
}
function shot(c,a,x,y,X,Y,k,enemy){
 if(!a)return;
 const t=Math.min(1,a.age/.16);
 c.save();
 if(t<1){
  const dx=X-x,dy=Y-y;
  c.translate(x+dx*t,y+dy*t);c.rotate(Math.atan2(dy,dx));c.scale(k,k);
  c.shadowBlur=10;c.shadowColor=c.strokeStyle=enemy?'#68ceff':'#ff1717';
  c.lineWidth=4;c.beginPath();c.moveTo(-25,0);c.lineTo(25,0);c.stroke();
  c.lineWidth=1.3;c.strokeStyle=enemy?'white':'#ff9983';c.stroke();
 }else{
  c.globalAlpha=Math.min(1,(1-a.age)*2);
  c.textAlign='center';c.font='bold '+Math.round((enemy?16:23)*k)+'px Arial';
  c.shadowColor='#000';c.shadowBlur=4;c.fillStyle='#ff3535';
  c.fillText(a.damage,X,Y-(75+44*a.age)*k);
 }
 c.restore();
}
export function createStreuner(){
 const preview=new Image(),pages=[];
 let e=encounter(),hit;
 function load(){
  if(preview.src)return;
  preview.src='assets/npc/streuner.webp?v=3';
  for(const group of [2,3,0,1]){
   const page=new Image();
   page.decoding='async';page.fetchPriority='low';
   page.src='assets/npc/streuner-hd-'+group+'.webp?v=3';
   page.decode().then(()=>{pages[group]=page},()=>{});
  }
 }
 return {
  get state(){return e},
  tick(pilot,dt){return step(e,pilot,dt)},
  attack(pilot){return toggleAttack(e,pilot)},
  target(){
   if(hit&&e.hp)e.selected=true;
  },
  select(x,y){
   if(!hit||!e.hp||Math.hypot(x-hit.x,y-hit.y)>hit.radius)return false;
   e.selected=true;return true;
  },
  clear(){e.selected=e.attacking=false},
  draw(c,{pilot,w,h,dpr,zoom,scale}){
   load();hit=null;
   const size=Math.round(shipPixels(w,h,zoom,dpr)*.57),k=size/(127*dpr);
   const x=w/2+(e.x-pilot.x)*scale,y=h/2+(e.y-pilot.y)*scale;
   if(Math.abs(pilot.x-width/2)>228+(w+2*size/dpr)/(2*scale)||
      Math.abs(pilot.y-height/2)>154+(h+2*size/dpr)/(2*scale)){
    e.selected=e.attacking=false;
    return e.respawn>0||!!(e.pulse&&!e.pulse.landed);
   }
   if(x<-size/dpr||y<-size/dpr||x>w+size/dpr||y>h+size/dpr)return true;
   const pose=npcPose(e.heading),frame=pose.frame;
   const page=pages[Math.floor(frame/16)],image=page||preview;
   if(e.hp&&image.naturalWidth){
    hit={x,y,radius:Math.max(24,49*k)};
    c.save();
    if(e.selected){
     c.strokeStyle='#ed4747b8';c.lineWidth=1.2*k;c.setLineDash([6*k,6*k]);
     c.beginPath();c.arc(x,y,61*k,0,2*Math.PI);c.stroke();c.setLineDash([]);
     for(const [offset,value,color] of [[-69,e.hp/800,'#6ada40'],[-64,e.shield/400,'#3288e8']]){
      c.fillStyle='#090b0e';c.fillRect(x-21*k,y+offset*k,42*k,4*k);
      c.fillStyle=color;c.fillRect(x-20*k,y+offset*k,40*k*value,3*k);
     }
    }
    if(!e.attacking)exhaust(c,x,y,size/dpr/14,pose,e.time);
    c.save();c.resetTransform();c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';
    c.drawImage(image,...sourceRect(frame,!!page),Math.round(x*dpr-size/2),Math.round(y*dpr-size/2),size,size);
    c.restore();
    c.font='bold '+Math.max(11,Math.round(13*k))+'px Arial';
    c.textAlign='center';c.textBaseline='middle';c.lineWidth=3;
    c.strokeStyle='#000';c.fillStyle='#ed2d27';
    const name='–=[ Streuner ]=–',baseline=Math.round(y+58*k);
    c.strokeText(name,x,baseline);c.fillText(name,x,baseline);c.restore();
   }else if(!e.hp&&e.respawn>5.5){
    const t=(6-e.respawn)*2,r=(10+45*t)*k;
    c.save();c.globalAlpha=1-t;
    const g=c.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,'white');g.addColorStop(.4,'#ffb545');g.addColorStop(1,'#fb360000');
    c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);c.restore();
   }
   shot(c,e.pulse,w/2,h/2,x,y,k,false);shot(c,e.reply,x,y,w/2,h/2,k,true);
   return true;
  },
  close(){e=encounter();hit=null}
 };
}
