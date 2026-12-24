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
// The resting stars become one repeating pattern, created once. A pattern holds
// a 4 MB copy of its tile, so it must never be rebuilt for the pulsating stars.
// Those are few and are drawn one by one on top.
export function createStars(ctx,seed,count,size,depth){
 const fixed=document.createElement('canvas');fixed.width=fixed.height=starPeriod;
 const base=fixed.getContext('2d'),stars=starSample(seed,count,size);
 const pulses=stars.filter(s=>s.twinkle),period=starPeriod/2;
 function dot(s,alpha,c,x,y,r){
  c.fillStyle=s.color;c.globalAlpha=alpha;
  if(s.r>1.3){c.shadowColor='#88c3ff';c.shadowBlur=4}
  c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill();
  c.shadowBlur=0;
 }
 for(const s of stars)if(!s.twinkle)dot(s,s.alpha,base,s.x,s.y,s.r);
 let pattern;
 return {depth,
  get pattern(){return pattern??=ctx.createPattern(fixed,'repeat')},
  // Origin is the centre of the view, ox/oy the parallax offset, w/h the view size.
  twinkle(c,t,ox,oy,w,h){
   c.save();
   for(const s of pulses){
    const alpha=luminosity(s,t),r=s.r/2;
    const first=(p,o,size)=>{const a=p/2-o+size/2;return a-Math.floor(a/period)*period-size/2};
    for(let y=first(s.y,oy,h);y<h/2;y+=period)for(let x=first(s.x,ox,w);x<w/2;x+=period)dot(s,alpha,c,x,y,r);
   }
   c.restore();
  }
 };
}
