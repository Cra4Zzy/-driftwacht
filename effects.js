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

// Bolts: outer light, body, core. The colour follows cannon and ammunition, see boltColor.
const bolts={red:['#ff1a10','#ff3b2b','#ffd0c4'],blue:['#0f5bff','#3d9bff','#e2f6ff'],green:['#0fc93a','#4dff5e','#eaffdf'],
 white:['#ffe9a0','#fff6d6','#ffffff'],enemy:['#8a2be0','#b45cff','#f0dcff'],ring:['#1687ff','#59c6ff','#e8fbff']};
// One straight, blunt bolt from a to b.
function bolt(c,a,b,width,[glow,body,core],power){
 c.lineCap='butt';
 for(const [w,color,alpha] of [[4.6,glow,.22],[2.5,glow,.55],[1.35,body,1],[.5,core,1]]){
  c.globalAlpha=alpha*power;c.strokeStyle=color;c.lineWidth=w*width;
  c.beginPath();c.moveTo(a,0);c.lineTo(b,0);c.stroke();
 }
}
// Shield drain: circles that travel one behind the other.
function rings(c,head,width,[glow,body,core],power,t){
 for(let i=0;i<4;i++){
  const x=head-i*13;
  if(x<4)continue;
  const r=(4.2+1.6*Math.sin(t*19+i*1.4))*(1-i*.12);
  for(const [w,color,alpha] of [[5,glow,.35],[2.2,body,.95],[.8,core,1]]){
   c.globalAlpha=alpha*power*(1-i*.17);c.strokeStyle=color;c.lineWidth=w;
   c.beginPath();c.ellipse(x,0,r*.62,r*1.25,0,0,2*Math.PI);c.stroke();
  }
 }
}
// Hit: a ball of fire that turns from yellow to orange and leaves brown smoke.
const blaze=[[0,'#fffbe0','#ffe04a'],[.3,'#fff0a0','#ffb62a'],[.55,'#ffb347','#e8620c'],[.78,'#a8480f','#6a2a0c'],[1,'#3a2117','#20130e']];
function impact(c,age,seed){
 const t=age/.42;
 if(t>=1)return;
 const at=blaze.findLast(q=>q[0]<=t),smoke=Math.max(0,(t-.5)*2),r=9+11*Math.sqrt(t);
 c.save();
 for(let i=0;i<9;i++){
  const a=i*2.4+seed,d=r*(.30+.42*((i*7+seed*3)%5)/5),q=r*(.62+.22*Math.sin(i*3.1+seed));
  c.globalCompositeOperation=smoke>.55?'source-over':'lighter';
  light(c,Math.cos(a)*d,Math.sin(a)*d,q,q,at[2],(smoke>.55?.5:.62)*(1-t*t));
 }
 if(t<.5){c.globalCompositeOperation='lighter';light(c,0,0,r*.72,r*.72,at[1],1-t*1.6)}
 c.restore();
}
export function shot(c,a,x,y,X,Y,k,enemy,tips=[[0,0]]){
 if(!a)return;
 const t=a.age/.16,color=enemy?'#be7aff':'#ff2525',tint=bolts[enemy?'enemy':a.color]||bolts.red;
 c.save();
 if(t<1){
  const angle=Math.atan2(Y-y,X-x);
  const offset=a.miss?(enemy?85:55)*k:0;
  const dx=X-x-Math.sin(angle)*offset,dy=Y-y+Math.cos(angle)*offset;
  for(const [ox,oy] of tips){
   const distance=Math.hypot(dx-ox,dy-oy)/k;
   const muzzle=enemy?Math.min(23,distance*.36):0;
   const length=Math.min(enemy?26:38,(distance-muzzle)*.34);
   const head=muzzle+length*.55+(distance-muzzle-length*.55)*t;
   c.save();c.translate(x+ox,y+oy);c.rotate(Math.atan2(dy-oy,dx-ox));c.scale(k,k);
   if(t<.38){c.globalCompositeOperation='lighter';light(c,muzzle,0,11,8,tint[1],.8*(1-t/.38))}
   c.globalCompositeOperation='source-over';
   if(a.color==='ring'&&!enemy)rings(c,head,1,tint,1,a.age);
   else if(length>0)bolt(c,Math.max(muzzle,head-length),head,enemy?1.7:2.3,tint,1);
   c.restore();
  }
 }else{
  const age=a.age-.16;
  c.translate(X,Y);c.scale(k,k);
  if(!a.miss)impact(c,age,(a.damage||1)%7);
  c.globalAlpha=Math.min(1,(1-a.age)*2);
  c.textAlign='center';c.font='bold '+(enemy?20:23)+'px Arial';
  c.shadowColor='#000';c.shadowBlur=4;c.fillStyle=color;
  c.lineWidth=3;c.strokeStyle='#100717';c.lineJoin='round';
  const label=a.miss?'MISS':String(a.damage),top=-(enemy?79:64)-age*55;
  c.strokeText(label,0,top);c.fillText(label,0,top);
 }
 c.restore();
}

// Rocket with a burning tail. It chases the target, so the path bends with it.
export function missile(c,r,from,to,k){
 const t=Math.min(1,r.age/r.time);
 c.save();
 if(!r.landed){
  const side=r.miss?70*k*t:0,ease=t*t*(.55+.45*t)*.6+t*.4;
  const dx=to.x-from.x,dy=to.y-from.y,angle=Math.atan2(dy,dx);
  const x=from.x+dx*ease-Math.sin(angle)*side,y=from.y+dy*ease+Math.cos(angle)*side;
  c.translate(x,y);c.rotate(angle);c.scale(k,k);
  c.globalCompositeOperation='lighter';
  light(c,-17,0,24+4*Math.sin(r.age*70),6,'#ff8a2e',.9);light(c,-10,0,11,3.4,'#fff3cf',1);
  c.globalCompositeOperation='source-over';
  c.fillStyle='#c9d0d4';c.beginPath();c.moveTo(9,0);c.lineTo(4,2.4);c.lineTo(-7,2.4);c.lineTo(-10,5);c.lineTo(-10,-5);c.lineTo(-7,-2.4);c.lineTo(4,-2.4);c.fill();
  c.fillStyle=r.kind==='plt21'?'#3b8dff':r.kind==='plt26'?'#ffc23b':'#e33a24';
  c.beginPath();c.moveTo(9,0);c.lineTo(3.4,2.4);c.lineTo(3.4,-2.4);c.fill();
 }else{
  const age=r.age-r.time;
  c.translate(to.x,to.y);c.scale(k,k);
  if(!r.miss&&age<.34){
   c.globalCompositeOperation='lighter';const power=1-age/.34;
   light(c,0,0,30+70*age,28+66*age,'#ff7a24',power);light(c,0,0,18,17,'#ffffff',power);
   c.globalCompositeOperation='source-over';
  }
  c.globalAlpha=Math.max(0,Math.min(1,(.9-age)*2.4));
  c.textAlign='center';c.font='bold 25px Arial';c.lineWidth=3;c.lineJoin='round';
  c.strokeStyle='#170a02';c.fillStyle='#ffb13d';
  const label=r.miss?'MISS':String(r.damage),top=-92-age*48;
  c.strokeText(label,0,top);c.fillText(label,0,top);
 }
 c.restore();
}
