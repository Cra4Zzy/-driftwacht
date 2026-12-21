// Stars stay attached to their own depth planes. Only a sparse subset
// pulsates, seeded independently so the starfield never flashes in unison.
export const starPeriod=1024;
export function starSample(seed,count,size){
 function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
 return Array.from({length:count},(_,i)=>{
  const r=(.35+rand()**5)*size,x=rand()*1012+6,y=rand()*1012+6,alpha=.35+rand()*.65;
  return {r,x,y,alpha,color:i%8?'#d8ecff':'#ffe0b6',twinkle:i%9===0,
   phase:(i*2.399963+seed/4294967296)%6.283185,period:3.8+(i%7)*.91};
 });
}
export function luminosity(star,t){
 return star.twinkle?star.alpha*(.76+.24*Math.cos(t*2*Math.PI/star.period+star.phase)):star.alpha;
}
export function createStars(ctx,seed,count,size,depth){
 const tile=document.createElement('canvas');
 tile.width=tile.height=starPeriod;
 const fixed=document.createElement('canvas');fixed.width=fixed.height=starPeriod;
 const c=tile.getContext('2d'),base=fixed.getContext('2d'),stars=starSample(seed,count,size);
 const still=stars.filter(s=>!s.twinkle),pulses=stars.filter(s=>s.twinkle);
 function dot(s,alpha,c){
  c.fillStyle=s.color;c.globalAlpha=alpha;
  if(s.r>1.3){c.shadowColor='#88c3ff';c.shadowBlur=4}
  c.beginPath();c.arc(s.x,s.y,s.r,0,Math.PI*2);c.fill();
  c.shadowBlur=0;
 }
 for(const s of still)dot(s,s.alpha,base);
 let previous=-Infinity,pattern;
 return {depth,update(t){
  if(t===previous)return pattern;
  previous=t;
  c.clearRect(0,0,starPeriod,starPeriod);
  c.globalAlpha=1;c.drawImage(fixed,0,0);
  for(const s of pulses)dot(s,luminosity(s,t),c);
  pattern=ctx.createPattern(tile,'repeat');
  return pattern;
 }};
}
