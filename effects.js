// Store world positions and projected nozzle offsets separately so camera
// motion and zoom never drag already emitted exhaust around with the ship.
export function createWake(){
 const life=.42,interval=.032;
 const puffs=[];
 let last=-Infinity;
 return function wake(c,ship,pilot,w,h,scale,unit,ox,oy,time,moving){
  if(time<last)puffs.length=0;
  while(puffs.length&&time-puffs[0].time>=life)puffs.shift();
  if(moving&&(!puffs.length||time-last>=interval-1e-6)){
   last=time;
   puffs.push({x:ship.x,y:ship.y,ox,oy,time});
  }
  if(!puffs.length)return false;
  c.save();
  c.globalCompositeOperation='lighter';
  for(const a of puffs){
   const t=(time-a.time)/life;
   const x=w/2+(a.x-pilot.x)*scale+a.ox*unit;
   const y=h/2+(a.y-pilot.y)*scale+a.oy*unit;
   const r=unit*(.68+.13*Math.sin(a.time*39)+.56*t);
   const g=c.createRadialGradient(x,y,0,x,y,r);
   g.addColorStop(0,'#bcfaff');g.addColorStop(.4,'#67d6ec92');g.addColorStop(1,'#398db200');
   c.globalAlpha=.29*(1-t)**1.55;
   c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);
  }
  c.restore();
  return true;
 };
}

// Soft longitudinal falloff, with a fainter delayed image of the same bolt.
function light(c,x,y,rx,ry,color,opacity){
 c.save();c.translate(x,y);c.scale(rx,ry);
 c.globalAlpha=opacity;
 const g=c.createRadialGradient(0,0,0,0,0,1);
 g.addColorStop(0,color);g.addColorStop(.48,color+'a0');g.addColorStop(1,color+'00');
 c.fillStyle=g;c.fillRect(-1,-1,2,2);
 c.restore();
}

export function shot(c,a,x,y,X,Y,k,enemy){
 if(!a)return;
 const t=a.age/.16,color=enemy?'#be7aff':'#ff2525';
 const [glow,core]=enemy?['#368bff','#8deaff']:a.color==='blue'?['#164fff','#74dfff']:
  a.color==='green'?['#14de47','#afff83']:['#fa0018','#ff2a20'];
 c.save();
 if(t<1){
  const angle=Math.atan2(Y-y,X-x);
  const offset=a.miss?(enemy?85:55)*k:0;
  const dx=X-x-Math.sin(angle)*offset,dy=Y-y+Math.cos(angle)*offset;
  const distance=Math.hypot(dx,dy)/k;
  c.translate(x,y);c.rotate(Math.atan2(dy,dx));c.scale(k,k);
  c.globalCompositeOperation='lighter';
  const count=a.slots?.length||1;
  for(let i=0;i<count;i++){
   const tier=a.slots?.[i]||0;
   const lane=i?Math.ceil(i/2)*(i%2?1:-1):0;
   const muzzle=Math.min(enemy?23:i?33:60,distance*.36);
   const length=Math.min(32,(distance-muzzle)*.28);
   const head=muzzle+(distance-muzzle)*t;
   const width=(1+.2*tier)/Math.pow(count,.32);
   const lateral=lane*Math.min(11,39/Math.max(1,Math.ceil((count-1)/2)));
   c.save();c.translate(0,lateral);
   c.rotate(Math.atan2(-lateral,Math.max(1,distance)));
   c.scale(1,width);
   if(t<.38)light(c,muzzle,0,14,9,core,.7*(1-t/.38));
   for(const echo of [1,0]){
    const at=head-echo*length*1.94;
    const strength=(echo?.45:1)*Math.min(1,(at-muzzle)/Math.max(1,length)+.4);
    if(strength<=0||!length)continue;
    light(c,at,0,length*1.2,8,glow,.47*strength);
    light(c,at,0,length,3.8,glow,strength);
    light(c,at+length*.16,0,length*.75,1.65,core,.88*strength);
   }
   c.restore();
  }
 }else{
  const age=a.age-.16;
  c.translate(X,Y);c.scale(k,k);
  if(!a.miss&&age<.13){
   c.save();c.globalCompositeOperation='lighter';
   const power=1-age/.13;
   light(c,0,0,22,20,enemy?'#97cfff':'#ffb07a',power);
   light(c,0,0,12,11,'#ffffff',power);
   c.restore();
  }
  c.globalAlpha=Math.min(1,(1-a.age)*2);
  c.textAlign='center';c.font='bold '+(enemy?20:23)+'px Arial';
  c.shadowColor='#000';c.shadowBlur=4;c.fillStyle=color;
  c.lineWidth=3;c.strokeStyle='#100717';c.lineJoin='round';
  const label=a.miss?'MISS':String(a.damage),top=-(enemy?79:64)-age*55;
  c.strokeText(label,0,top);c.fillText(label,0,top);
 }
 c.restore();
}
