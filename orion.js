// A-01 · Orion Frontier. Original sector limits and two star layers.
const sector = document.getElementById('orion');
const backdrop = document.createElement('div');
backdrop.id = 'himmel';
const width = 2100, height = 1300;
let x = 0, z = 0, drag = null;

function starSheet(size,count){
 const sheet=document.createElement('canvas');
 sheet.width=sheet.height=size;
 const context=sheet.getContext('2d');
 for(let i=0;i<count;i++){
  const radius=.28+Math.random()**5*.96;
  context.fillStyle=i%5===0?'#ffe9c2':'#cfedff';
  context.globalAlpha=.25+Math.random()*.61;
  context.beginPath();
  context.arc(Math.random()*size,Math.random()*size,radius,0,Math.PI*2);
  context.fill();
 }
 const plane=document.createElement('div');
 plane.className='starSheet';
 plane.style.backgroundImage='url('+sheet.toDataURL()+')';
 backdrop.append(plane);
 return plane;
}
const distantStars=starSheet(719,144),nearStars=starSheet(503,45);
function drift(x,z){
 distantStars.style.backgroundPosition=(-x*.27)+'px '+(z*.27)+'px';
 nearStars.style.backgroundPosition=(-x*1.1)+'px '+(z*1.1)+'px';
}

export function openOrion(home) {
  if (!backdrop.isConnected) sector.append(backdrop);
  sector.dataset.home = home;
  sector.hidden = false;
  sector.focus();
  x = z = 0;
  drag = null;
  pan();
}
function pan() {
  backdrop.style.transform = 'translate(' + (-x / width * 5) + '%, ' + (z / height * 5) + '%) scale(1.06)';
  drift(x,z);
}
sector.onpointerdown = e => {
  if (!e.isPrimary || e.button !== 0) return;
  sector.setPointerCapture(e.pointerId);
  drag = {id:e.pointerId,x:e.clientX,z:e.clientY};
};
sector.onpointermove = e => {
  if (!drag || drag.id !== e.pointerId) return;
  const scale = 124 / sector.clientHeight;
  x = Math.max(-width/2, Math.min(width/2, x + (drag.x - e.clientX)*scale));
  z = Math.max(-height/2, Math.min(height/2, z + (e.clientY - drag.z)*scale));
  drag.x = e.clientX;
  drag.z = e.clientY;
  pan();
};
sector.onlostpointercapture = () => { drag = null; };
