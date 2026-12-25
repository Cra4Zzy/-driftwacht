import {width,height,viewHeight} from './flight.js?v=113';
import {sectors,home} from './daten.js?v=113';

// The same projection is used for the cockpit and the radar. All positions are
// sector coordinates, independent of resolution, aspect ratio and zoom.
// In the reference flight the planet travels ~580px in 84 grid cells
// on a ~610px high playfield. This is a visual calibration, not client data.
export const depth=.076;
const span=1250/depth,plateHeight=span*941/1672;
// Where a sector's picture lies and which disc hides the stars behind it.
const scene=(sector=home)=>{
 const {left,top,x,y,radius}=sectors[sector].scene;
 return {left,top,globe:{x:left+span*x/1672,y:top+span*y/1672,radius:span*radius/1672}};
};
export const earthPlate=Object.freeze({x:scene().left,y:scene().top,width:span,height:plateHeight});
export const earth=Object.freeze(scene().globe);
export function projectSky(w,h,x,y,zoom,sector){
 const {left,top}=scene(sector);
 const k=h/viewHeight*depth*(1+(zoom-1)*.28);
 return {x:w/2+(left-x)*k,y:h/2+(top-y)*k,width:span*k,height:plateHeight*k,k};
}

// Feather the four edges once, in texture space. Empty space outside the
// artwork remains a continuous star field even on ultrawide displays.
const cache=new WeakMap();
// Dimensions can be available before the first drawable frame.
export function resetSkyTexture(sky){cache.delete(sky)}
function plate(sky){
 if(cache.has(sky))return cache.get(sky);
 const tile=document.createElement('canvas'),w=tile.width=sky.naturalWidth,h=tile.height=sky.naturalHeight;
 const c=tile.getContext('2d');
 c.drawImage(sky,0,0);
 c.globalCompositeOperation='destination-in';
 for(const [x,y,a,b] of [[w,0,.065,.09],[0,h,.14,.12]]){
  const g=c.createLinearGradient(0,0,x,y);
  for(const [at,value] of [[0,0],[.25,.14],[.5,.5],[.75,.86],[1,1]]){
   g.addColorStop(a*at,'rgba(0,0,0,'+value+')');
   g.addColorStop(1-b*at,'rgba(0,0,0,'+value+')');
  }
  c.fillStyle=g;c.fillRect(0,0,w,h);
 }
 cache.set(sky,tile);
 return tile;
}
export function drawSky(c,sky,w,h,x,y,zoom,sector){
 if(sky.complete===false||!sky.naturalWidth||!sky.naturalHeight)return;
 const rect=projectSky(w,h,x,y,zoom,sector),{globe}=scene(sector);
 if(rect.x>=w||rect.y>=h||rect.x+rect.width<=0||rect.y+rect.height<=0)return;
 c.save();
 c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';
 c.drawImage(plate(sky),rect.x,rect.y,rect.width,rect.height);
 c.restore();
 return {x:w/2+(globe.x-x)*rect.k,y:h/2+(globe.y-y)*rect.k,radius:globe.radius*rect.k};
}
export function drawRadarSky(c,sky,x,y,w,h,sector){
 if(sky.complete===false||!sky.naturalWidth||!sky.naturalHeight)return;
 const {left,top}=scene(sector);
 c.drawImage(plate(sky),x+w*left/width,y+h*top/height,w*span/width,h*plateHeight/height);
}
