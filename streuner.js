import {droneTips} from './schwarm.js?v=116';
import {loadout,muzzles,rack} from './fittings.js?v=116';
import {createWake,shot,missile} from './effects.js?v=116';
import {npcPixels,npcPose,projection,createMixer} from './streuner-frames.js?v=116';
import {encounter,enterSector,step,toggleAttack,selectTarget} from './encounter.js?v=116';
import {respawnDelay} from './traffic.js?v=116';
import {npcs} from './daten.js?v=116';
// Only machines leave an engine plume.
const burning=new Set(['streuner']);

function exhaust(c,x,y,u,{dx,dy},t){
 const length=Math.hypot(dx,dy);
 c.save();
 c.translate(x-dx*3.62*u,y-(dy*3.62+1.07*Math.sqrt(1-projection**2))*u);
 c.rotate(Math.atan2(-dy,-dx));c.scale(u*length*(1+.022*Math.sin(t*9)),u);
 c.globalCompositeOperation='lighter';
 const halo=c.createRadialGradient(.5,0,.02,.5,0,1.12);
 halo.addColorStop(0,'#e1fcff');halo.addColorStop(.42,'#55ccff89');halo.addColorStop(1,'#58bdff00');
 c.fillStyle=halo;c.fillRect(-.65,-1.2,2.4,2.4);
 for(const [w,l,a,b] of [[.66,6.6,'#82eaff9c','#49869600'],[.28,3.8,'#ffffff','#42c9ff00']]){
  const g=c.createLinearGradient(0,0,l,0);g.addColorStop(0,a);g.addColorStop(1,b);
  c.fillStyle=g;c.beginPath();c.moveTo(-.12,-w*.46);c.quadraticCurveTo(1,-w,l,0);
  c.quadraticCurveTo(1,w,-.12,w*.46);c.fill();
 }
 c.restore();
}
const blastDuration=1.18;
function explosion(c,atlas,x,y,k,age,id){
 const t=age/blastDuration;
 if(t<0||t>=1)return;
 c.save();
 c.translate(x,y);
 // A fixed orientation per wreck keeps the debris coherent while the camera moves.
 c.rotate((id%7-3)*.17);
 if(atlas.naturalWidth){
  const n=Math.floor(t*40);
  c.imageSmoothingQuality='high';
  c.drawImage(atlas,n%8*320,Math.floor(n/8)*320,320,320,-102*k,-102*k,204*k,204*k);
 }
 // Fast additive flash lights the surrounding space, including during loading.
 const intensity=atlas.naturalWidth?Math.max(0,1-t*6):1-t;
 if(intensity>0){
  const r=(28+60*Math.min(1,5*t))*k;
  c.globalCompositeOperation='lighter';c.globalAlpha=intensity;
  const g=c.createRadialGradient(0,0,0,0,0,r);
  g.addColorStop(0,'#fffde4');g.addColorStop(.33,'#ffb35ba6');g.addColorStop(1,'#ff420000');
  c.fillStyle=g;c.fillRect(-r,-r,r*2,r*2);
 }
 c.restore();
}
export function createStreuner(random=Math.random){
 const blast=new Image();
 blast.src='assets/npc/blast.webp?v=1';
 const sheets=new Map(),hits=[],mixers=new Map();
 let world=encounter(random);
 const wakes=new Map(),shots=[];
 let view={x:0,y:0,scale:1};
 function load(art){
  if(sheets.has(art))return sheets.get(art);
  const preview=new Image(),pages=[],version=art==='streuner'?4:1;
  sheets.set(art,{preview,pages});
  preview.src='assets/npc/'+art+'.webp?v='+version;
  for(const group of [2,3,0,1]){
   const page=new Image();
   page.decoding='async';page.fetchPriority='low';
   page.src='assets/npc/'+art+'-hd-'+group+'.webp?v='+version;
   page.decode().then(()=>{pages[group]=page},()=>{});
  }
  return sheets.get(art);
 }
 function drawOne(c,e,blend,x,y,w,h,dpr,size,k){
   const pose=npcPose(e.visualHeading);
   const kind=npcs[e.type],{pages,preview}=load(kind.art);
   const image=e.hp&&blend(pose,size,pages,preview);
   if(e.hp&&image){
    if(x>=0&&x<=w&&y>=0&&y<=h)hits.push({x,y,m:e,radius:Math.max(22,34*k),distance:(x-w/2)**2+(y-h/2)**2});
    c.save();
    if(e===world.selected){
     c.strokeStyle='#ed4747b8';c.lineWidth=1.2*k;c.setLineDash([6*k,6*k]);
     c.beginPath();c.arc(x,y,43*k,0,2*Math.PI);c.stroke();c.setLineDash([]);
     for(const [offset,value,color] of [[-52,e.hp/kind.hull,'#6ada40'],[-47,e.shield/kind.shield,'#3288e8']]){
      c.fillStyle='#090b0e';c.fillRect(x-21*k,y+offset*k,42*k,4*k);
      c.fillStyle=color;c.fillRect(x-20*k,y+offset*k,40*k*value,3*k);
     }
    }
    if(burning.has(kind.art)&&e.moving&&!(world.attacking&&e===world.selected))exhaust(c,x,y,size/dpr/14,pose,e.time);
    c.save();c.resetTransform();c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';
    c.drawImage(image,x*dpr-size/2,y*dpr-size/2,size,size);
    c.restore();
    c.font='bold '+Math.max(11,Math.round(13*k))+'px Arial';
    c.textAlign='center';c.textBaseline='middle';c.lineWidth=3;
    c.strokeStyle='#000';c.fillStyle='#ed2d27';
    const name='–=[ '+kind.name+' ]=–',baseline=y+45*k;
    c.strokeText(name,x,baseline);c.fillText(name,x,baseline);c.restore();
   }else if(!e.hp){
    explosion(c,blast,x,y,k,respawnDelay-e.respawn,e.id);
   }
   if(e.pulse||e.reply||e.missile)shots.push({e,x,y,k});
 }
 return {
  get state(){return world},
  tick(pilot,dt){return step(world,pilot,dt,random)},
  attack(pilot){return toggleAttack(world,pilot)},
  target(){
   const visible=hits.filter(hit=>hit.m.hp).sort((a,b)=>a.distance-b.distance);
   if(!visible.length)return;
   const index=visible.findIndex(hit=>hit.m===world.selected);
   selectTarget(world,visible[(index+1)%visible.length].m);
  },
  select(x,y){
   let best,nearest=Infinity;
   for(const hit of hits){
    const d=(x-hit.x)**2+(y-hit.y)**2;
    if(hit.m.hp&&d<=hit.radius**2&&d<nearest){best=hit.m;nearest=d}
   }
   if(!best)return false;
   selectTarget(world,best);return true;
  },
  clear(){selectTarget(world,null)},
  enter(sector){enterSector(world,sector);this.forget()},
  forget(){wakes.clear();shots.length=0;mixers.clear();hits.length=0},
  draw(c,{pilot,w,h,dpr,zoom,scale}){
   view={x:pilot.x,y:pilot.y,scale};
   hits.length=0;shots.length=0;
   const base=npcPixels(w,h,zoom,dpr);
   let visible=false;
   for(const m of world.mobs){
    const {art,scale:grown}=npcs[m.type],size=Math.round(base*grown),k=size/(80*dpr),pad=size/dpr;
    const x=w/2+(m.x-pilot.x)*scale,y=h/2+(m.y-pilot.y)*scale;
    const gap=Math.max(-x,x-w,-y,y-h)-(m.hp?pad:102*k);
    if(gap>0||(!m.hp&&m.respawn<=respawnDelay-blastDuration)){
     if(gap<800*scale)load(art);
     mixers.delete(m);wakes.delete(m);
     continue;
    }
    load(art);visible=true;
    // Atlases are shared. Only visible NPCs retain their interpolation buffers.
    if(!mixers.has(m))mixers.set(m,createMixer());
    if(m.hp){
     if(!wakes.has(m))wakes.set(m,createWake());
     const {dx,dy}=npcPose(m.visualHeading);
     const thrust=burning.has(art)&&m.moving&&!(world.attacking&&m===world.selected);
     wakes.get(m)(c,m,pilot,w,h,scale,size/dpr/14,-dx*5.2,-dy*5.2-1.07*Math.sqrt(1-projection**2),m.time,thrust);
    }else wakes.delete(m);
    drawOne(c,m,mixers.get(m),x,y,w,h,dpr,size,k);
   }
   return visible;
  },
  drawShots(c,w,h,pixels){
   for(const {e,x,y,k} of shots){
    if(e.pulse){
     // The visible guns fire in turn. Without any, the drones fire from around the hull.
     const salvos=muzzles(loadout(world.gear),e.pulse.heading,world.gear.profile.ship);
     const own=salvos.length?salvos[e.pulse.salvo%salvos.length].map(p=>p.map(v=>v*pixels/16)):[];
     const all=[...own,...droneTips(world.gear,pixels/16)],tips=all.length?all:undefined;
     shot(c,e.pulse,w/2,h/2,x,y,k,false,tips);
    }
    shot(c,e.reply,x,y,w/2,h/2,k,true);
    if(e.missile){
     const [rx,ry]=rack(e.missile.heading,e.missile.ship,e.missile.rack);
     missile(c,e.missile,{x:w/2+(e.missile.x-view.x)*view.scale+rx*pixels/16,y:h/2+(e.missile.y-view.y)*view.scale+ry*pixels/16},{x,y},k);
    }
   }
  },
  close(){world=encounter(random);this.forget()}
 };
}
