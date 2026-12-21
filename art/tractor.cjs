// Run with node art/tractor.cjs and @napi-rs/canvas. Local X runs from ship to crate.
const {createCanvas}=require('@napi-rs/canvas');
const sheet=createCanvas(384*4,192*8),c=sheet.getContext('2d');
const clamp=x=>Math.min(1,Math.max(0,x));
function glow(x,y,r,color){
 const g=c.createRadialGradient(x,y,0,x,y,r);
 g.addColorStop(0,'#eaffff');g.addColorStop(.21,color);g.addColorStop(1,'#057dff00');
 c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);
}
function ring(x,w,h,alpha){
 c.save();c.globalAlpha=clamp(alpha);c.beginPath();c.ellipse(x,0,w,h,0,0,Math.PI*2);
 c.shadowBlur=6;c.shadowColor='#12adff';c.strokeStyle='#8feaff';c.lineWidth=1.35;c.stroke();c.restore();
}
for(let i=0;i<32;i++){
 const t=i/31,reach=clamp(t*6),pull=clamp((t-.22)/.58);
 const length=96*reach*(1-pull*pull),fade=clamp((.82-t)*7)*reach;
 c.save();c.translate(i%4*384+84,Math.floor(i/4)*192+96);c.scale(2,2);
 c.globalCompositeOperation='lighter';c.globalAlpha=fade;
 const beam=c.createLinearGradient(0,-18,0,18);
 for(const [u,color] of [[0,'#1b91ff00'],[.15,'#2cbaff60'],[.48,'#45bdff18'],[.85,'#2cbaff60'],[1,'#1b91ff00']])beam.addColorStop(u,color);
 c.fillStyle=beam;c.beginPath();c.moveTo(0,-3);c.lineTo(length,-18);c.lineTo(length,18);c.lineTo(0,3);c.fill();
 for(let j=0;j<39;j++){
  const u=(j*.618+3-t*2.15)%1,a=j*8+t*10;
  glow(length*u,(3+u*14)*Math.sin(a),j%3?1.1:2.2,'#44ceff');
 }
 for(let j=0;j<3;j++){
  const u=(j/3+3-t*2.1)%1;
  ring(length*u,2+4*u,4+14*u,fade*Math.sin(Math.PI*u)*.64);
 }
 ring(length,7,18,fade);glow(0,0,14,'#039bff');
 const pulse=clamp((t-.67)/.33);
 c.globalAlpha=Math.sin(pulse*Math.PI);glow(0,0,26,'#35beff');
 ring(0,4+34*pulse,3+25*pulse,Math.sin(pulse*Math.PI)*.8);
 c.restore();
}
require('fs').writeFileSync('assets/loot/tractor.webp',sheet.toBuffer('image/webp',94));
