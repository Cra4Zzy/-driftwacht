import {journal,record} from './contracts.js';
import {magazines,rounds,families,quantity,consume,siphon} from './rounds.js';
import {galaxy,portalPosition,patrol,course} from './galaxy.js';
import {url as skyUrl} from './art.js';
import {boosts,timers,factor,accessible,gateLevel} from './upgrades.js';
import {blocks,dockPoint,onRadar,radarRange} from './space.js';
import {paintHull,guns,modelFile,renderShowroom} from './fleet3d.js';
import {url,hullFile} from './art.js';
import {buildRaiders} from './raiders.js';
import {salvage} from './salvage.js';
let refinery;
import {station,docks,colors} from './stations.js';
import {terminal,gauges} from './dock.js';
import {surface} from './surfaces.js';
import {minerals,rank,encounter} from './progression.js';
import {initHud,flightHud,oreHud} from './hud.js';
initHud();
import {cue,laserSound,updateThrust} from './audio.js';
import {stock,valid,read,save,rookie,testFlight} from './hangar.js';
import {fleet,bindFleet,paused} from './factions.js';
function calculate(l){
 const stats=baseStats(l,player.role);
 stats.damage=Math.round(stats.damage*fleet.laser);
 stats.shield=Math.round(stats.shield*fleet.shield);
 return stats;
}
import {calculate as baseStats,drones as designs,velocity,pulseDamage,items,repairBots,engineFor} from './equipment.js';
const B=globalThis.BABYLON;
if(!B){document.querySelector('#error').textContent='Babylon.js konnte nicht geladen werden. Internetverbindung prüfen.';throw Error('Babylon unavailable')}
const canvas=document.querySelector('#game'), engine=new B.Engine(canvas,true,{alpha:true,stencil:true},true), scene=new B.Scene(engine);scene.clearColor=new B.Color4(.008,.015,.035,1);
const V=(x=0,y=0,z=0)=>new B.Vector3(x,y,z), C=(r,g,b)=>new B.Color3(r,g,b);
const camera=new B.FreeCamera('flight',V(0,100,-47),scene);camera.mode=B.Camera.ORTHOGRAPHIC_CAMERA;camera.minZ=.1;camera.maxZ=3000;let zoom=62;function resize(){engine.resize();const a=engine.getRenderWidth()/engine.getRenderHeight();camera.orthoTop=zoom;camera.orthoBottom=-zoom;camera.orthoLeft=-zoom*a;camera.orthoRight=zoom*a}resize();window.addEventListener('resize',resize);
new B.HemisphericLight('ambient',V(0,1,0),scene).intensity=.55;const sun=new B.DirectionalLight('sun',V(-.6,-1,.4),scene);sun.intensity=1.48;sun.diffuse=C(.78,.88,1);const rim=new B.DirectionalLight('rim',V(1,-.2,-1),scene);rim.diffuse=C(1,.66,.42);rim.intensity=.93;
function mat(n,color,metal=.6,rough=.35,em=null){const m=new B.PBRMaterial(n,scene);m.albedoColor=color;m.metallic=metal;m.roughness=rough;if(em)m.emissiveColor=em;return m}
const steel=mat('titanium',C(.36,.44,.53)), dark=mat('carbon',C(.055,.075,.1)), trim=mat('ceramic',C(.72,.76,.78),.35), blue=mat('ion',C(.08,.4,.7),.1,.2,C(.1,.8,1)), gold=mat('markings',C(.75,.35,.08));
const ship=new B.TransformNode('VX01',scene);function box(n,x,y,z,w,h,d,m,rot=0){const o=B.MeshBuilder.CreateBox(n,{width:w,height:h,depth:d},scene);o.parent=ship;o.position=V(x,y,z);o.rotation.y=rot;o.material=m;return o}
function hull(n,outline,y,h,m){const verts=[],idx=[];for(const yy of [y-h/2,y+h/2])for(const [x,z] of outline)verts.push(x,yy,z);const k=outline.length;for(let i=1;i<k-1;i++){idx.push(0,i+1,i,k,k+i,k+i+1)}for(let i=0;i<k;i++){let j=(i+1)%k;idx.push(i,j,k+j,i,k+j,k+i)}const mesh=new B.Mesh(n,scene), data=new B.VertexData();data.positions=verts;data.indices=idx;data.normals=[];B.VertexData.ComputeNormals(verts,idx,data.normals);data.applyToMesh(mesh);mesh.parent=ship;mesh.material=m;m.backFaceCulling=false;return mesh}
hull('central hull',[[0,5],[-1.3,2],[-1.5,-3],[0,-4],[1.5,-3],[1.3,2]],.2,1.3,steel);hull('upper armor',[[0,4],[-.8,1],[-.9,-2],[.9,-2],[.8,1]],1, .5,trim);hull('cockpit',[[0,3],[-.55,1.6],[-.45,.2],[.45,.2],[.55,1.6]],1.35,.35,blue);
for(const s of [-1,1]){hull('wing '+s,[[s*1,2],[s*4.5,-.4],[s*4.1,-3.6],[s*2.2,-2.8],[s*1,-3]],0,.65,steel);box('engine housing',s*2.3,.25,-2.4,1.2,1.1,3,dark);box('armor rail',s*2.3,.95,-2.3,.85,.25,2.4,trim);box('engine core',s*2.3,.25,-4,.8,.7,.25,blue);box('cannon',s*3.6,.45,.2,.4,.45,2.8,dark);box('muzzle',s*3.6,.45,1.7,.3,.3,.3,blue);for(let i=0;i<4;i++)box('vent',s*2.3,1.1,-1.5-i*.45,.55,.08,.15,dark);box('stripe',s*3.3,.4,-1.4,.15,.1,1.8,gold)}
const fallback=ship.getChildMeshes().slice();
const glow=new B.GlowLayer('glow',scene);glow.intensity=.22;const light=new B.PointLight('engine light',V(0,0,-4),scene);light.parent=ship;light.diffuse=C(.1,.6,1);light.intensity=4;light.range=12;
const trails=[];for(const s of [-1,1,0]){const p=B.MeshBuilder.CreateCylinder('exhaust',{height:3,diameterTop:.08,diameterBottom:.82,tessellation:12},scene);p.parent=ship;p.position=V(s*2.3,.25,-5.5);p.rotation.x=-Math.PI/2;p.material=blue;p.isPickable=false;
 const jet=B.MeshBuilder.CreateCylinder('exhaust filament',{height:2.1,diameterTop:.025,diameterBottom:.46,tessellation:12},scene);
 jet.parent=p;jet.position.y=-.46;jet.material=mat('plasma filament',C(.72,.93,1),0,.15,C(1.7,2,2));jet.isPickable=false;
 glow.addIncludedOnlyMesh(p);glow.addIncludedOnlyMesh(jet);
 p.setEnabled(s!==0);trails.push(p)}
// Procedural distant sky, no external art assets.
const sky=B.MeshBuilder.CreateSphere('sky',{diameter:1800,segments:24},scene);const skyMat=new B.StandardMaterial('sky material',scene);skyMat.backFaceCulling=false;skyMat.disableLighting=true;const tex=new B.DynamicTexture('starfield',{width:2048,height:1024},scene,false);const ctx=tex.getContext();ctx.fillStyle='#030712';ctx.fillRect(0,0,2048,1024);let seed=12345;function rand(){seed=(seed*1664525+1013904223)>>>0;return seed/4294967296}for(let i=0;i<40;i++){const x=rand()*2048,y=rand()*1024,r=80+rand()*240,g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,i%2?'rgba(33,75,120,.12)':'rgba(75,35,100,.10)');g.addColorStop(1,'transparent');ctx.fillStyle=g;ctx.fillRect(x-r,y-r,r*2,r*2)}for(let i=0;i<4500;i++){ctx.fillStyle=`rgba(190,220,255,${rand()*.8+.1})`;ctx.fillRect(rand()*2048,rand()*1024,rand()*1.7+.3,rand()*1.7+.3)}tex.update();skyMat.emissiveTexture=tex;sky.material=skyMat;sky.isPickable=false;sky.infiniteDistance=true;
const planet=B.MeshBuilder.CreateSphere('planet',{diameter:120,segments:48},scene);planet.position=V(135,-95,90);const pm=mat('planet',C(.13,.25,.38),0,.9);const pt=new B.DynamicTexture('planet surface',{width:1024,height:512},scene,false);const pc=pt.getContext();pc.fillStyle='#263f55';pc.fillRect(0,0,1024,512);for(let i=0;i<3500;i++){pc.fillStyle=i%2?'#45647b22':'#091c3822';pc.fillRect(rand()*1024,rand()*512,10+rand()*130,2+rand()*16)}pt.update();pm.albedoTexture=pt;planet.material=pm;planet.isPickable=false;
const marker=B.MeshBuilder.CreateTorus('destination',{diameter:3,thickness:.12,tessellation:48},scene);marker.material=blue;marker.position.y=.1;marker.isVisible=false;marker.isPickable=false;
let target=V(),speed=0,heading=1.16,flightHeading=1.16,debug=false;let halfW=1050,halfH=650;const mapW=260;let mapH=161;function destination(x,z){endRepair();refinery?.cancel();target=V(B.Scalar.Clamp(x,-halfW,halfW),0,B.Scalar.Clamp(z,-halfH,halfH));marker.position=target.add(V(0,.1,0));marker.isVisible=true}
// Hold-to-steer: screen coordinates are projected every frame, even when the mouse is stationary.
let flightPointer=null, cursorX=0,cursorY=0;
let overSpace=false;
canvas.addEventListener('pointerleave',()=>overSpace=false);
function flightAllowed(){return !!refinery&&!paused()&&!player.dead && jumpTime<=0 && document.querySelector('#equipment').hidden;}
function cursorWorld(){const r=canvas.getBoundingClientRect();const x=(cursorX-r.left)*canvas.clientWidth/r.width,y=(cursorY-r.top)*canvas.clientHeight/r.height;const ray=scene.createPickingRay(x,y,B.Matrix.Identity(),camera);if(Math.abs(ray.direction.y)<.00001)return null;const t=-ray.origin.y/ray.direction.y;return t>0?ray.origin.add(ray.direction.scale(t)):null;}
function steer(){const p=cursorWorld();if(p)destination(p.x,p.z);}
function releaseFlight(){const id=flightPointer;flightPointer=null;if(id!==null&&canvas.hasPointerCapture(id))canvas.releasePointerCapture(id);}
canvas.addEventListener('pointerdown',e=>{if(e.button!==0||flightPointer!==null||!flightAllowed())return;cursorX=e.clientX;cursorY=e.clientY;const p=cursorWorld();if(!p||worldClick(p))return;e.preventDefault();flightPointer=e.pointerId;canvas.setPointerCapture(e.pointerId);destination(p.x,p.z);});
canvas.addEventListener('pointermove',e=>{
 if(flightPointer===null){
  overSpace=e.pointerType!=='touch';cursorX=e.clientX;cursorY=e.clientY;return;
 }
 if(e.pointerId!==flightPointer)return;if(!(e.buttons&1)){releaseFlight();return;}cursorX=e.clientX;cursorY=e.clientY;});
window.addEventListener('pointerup',e=>{if(e.pointerId!==flightPointer)return;cursorX=e.clientX;cursorY=e.clientY;if(flightAllowed())steer();releaseFlight();});
canvas.addEventListener('pointercancel',releaseFlight);canvas.addEventListener('lostpointercapture',releaseFlight);window.addEventListener('blur',releaseFlight);document.addEventListener('visibilitychange',()=>{if(document.hidden)releaseFlight();});
window.addEventListener('keydown',e=>{if(e.key==='Escape')releaseFlight();});
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom=B.Scalar.Clamp(zoom+e.deltaY*.035,24,119);resize()},{passive:false});
const map=document.querySelector('#map'),mc=map.getContext('2d');map.addEventListener('pointerdown',e=>{if(e.button!==0||!flightAllowed())return;releaseFlight();const r=map.getBoundingClientRect();const p=V(((e.clientX-r.left)/r.width*2-1)*halfW,0,(1-(e.clientY-r.top)/r.height*2)*halfH);if(!worldClick(p,true))destination(p.x,p.z)});function reset(){zoom=62;resize()}function toggle(){debug=!debug;document.querySelector('#stats').style.display=debug?'block':'none'}document.querySelector('#reset').onclick=reset;document.querySelector('#debug').onclick=toggle;window.addEventListener('keydown',e=>{if(e.key.toLowerCase()==='r')reset();if(e.key==='F2'){e.preventDefault();toggle()}});
function catalogShipLength(){return ({vanguard:1,spectre:.85,leviathan:1.4,ragnar:1.3})[document.querySelector("#shipselect").value]||1;}
const backdrop=document.querySelector("#spaceBackdrop");
// Draw small stars once, then move the two depth planes with the camera.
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
// Billowed gas and eclipsed planets, generated once per arrival behind the parallax layers.
const skyLayer=document.createElement('canvas');
skyLayer.width=1280;skyLayer.height=800;skyLayer.className='orbitSky';backdrop.append(skyLayer);
function horizon(id,x,y){
 const c=skyLayer.getContext('2d');
 c.clearRect(0,0,1280,800);
 let seed=7717+id;
 const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
 const hue=[205,24,164][galaxy[id].owner];
 for(let j=0;j<320;j++){
  const u=rand()*1500-100,v=400+260*Math.sin(u/470+id)+rand()*210-105,r=30+rand()*185;
  const g=c.createRadialGradient(u,v,0,u,v,r);
  g.addColorStop(0,'hsla('+hue+',75%,65%,.038)');g.addColorStop(1,'transparent');
  c.fillStyle=g;c.fillRect(u-r,v-r,2*r,2*r);
 }
 if(id<3)return;
 for(let j=0;j<1+id%3;j++){
  const u=j?rand()*1280:100+x*11,v=j?rand()*800:y*7+40,r=j?12+rand()*33:74+rand()*212;
  c.save();c.beginPath();c.arc(u,v,r,0,Math.PI*2);c.clip();
  const g=c.createRadialGradient(u+r*.27,v+r*.36,r*.28,u+r*.13,v+r*.19,r*1.24);
  for(const [t,col] of [[0,'#000207'],[.76,'#020611'],[.91,'hsl('+hue+',46%,17%)'],[.985,'hsl('+hue+',70%,60%)'],[1,'#c8eeff']])g.addColorStop(t,col);
  c.fillStyle=g;c.fillRect(u-r,v-r,r*2,r*2);
  for(let k=0;k<110;k++){
   c.fillStyle='rgba(190,207,230,'+rand()*.028+')';c.fillRect(u-r,v-r+rand()*r*2,2*r,rand()*r*.06);
  }
  c.restore();
 }
}
const distantStars=starSheet(719,144),nearStars=starSheet(503,45);
function drift(x,z){
 distantStars.style.backgroundPosition=(-x*.27)+'px '+(z*.27)+'px';
 nearStars.style.backgroundPosition=(-x*1.1)+'px '+(z*1.1)+'px';
}

let follow=V();const radarX=p=>mapW/2+p.x/halfW*mapW/2,radarY=p=>mapH/2-p.z/halfH*mapH/2;
function radar(){mc.clearRect(0,0,mapW,mapH);mc.strokeStyle='#15303a88';for(let i=0;i<=10;i++){mc.beginPath();mc.moveTo(i*mapW/10,0);mc.lineTo(i*mapW/10,mapH);mc.stroke();mc.beginPath();mc.moveTo(0,i*mapH/10);mc.lineTo(mapW,i*mapH/10);mc.stroke()}const x=radarX,y=radarY;const w=zoom*engine.getAspectRatio(camera)/halfW*mapW/2,h=zoom/Math.sin(Math.atan2(100,47))/halfH*mapH/2;mc.strokeStyle='#6b9db6';mc.strokeRect(x(follow)-w,y(follow)-h,2*w,2*h);mc.fillStyle='#75e4ff';mc.beginPath();mc.arc(x(ship.position),y(ship.position),3,0,Math.PI*2);mc.fill();if(marker.isVisible){mc.strokeStyle='#d8ac65';mc.setLineDash([3,3]);mc.beginPath();mc.moveTo(x(ship.position),y(ship.position));mc.lineTo(x(target),y(target));mc.stroke();mc.setLineDash([]);mc.strokeRect(x(target)-3,y(target)-3,6,6)}}
let worldTick=()=>{},worldRadar=()=>{},worldClick=()=>false;

// External original GLB assets and sector catalog.
const catalog=await fetch('./assets/catalog.json?v=0919').then(r=>r.json());
catalog.sectors=galaxy;
let imported=null, request=0, activeHull, exhaustDepth=4.38;
// Local bow bearings in degrees clockwise from north. Keep 3D as a fallback
// until the transparent ship portrait has decoded, and in the rotating showroom.
const portraits={kestrel:[11,110],lastkahn:[13,112],nadel:[12,116],vanguard:[15,113],
 spectre:[15,112],leviathan:[17,59],manta:[16,115],ragnar:[20,106]};
let silhouette=null;
const flipButton=document.createElement('button');
flipButton.id='orientation';
document.querySelector('.ship').append(flipButton);
function orientHull(){
 if(!imported)return;
 const flipped=localStorage.getItem('se-bow-'+activeHull.id)==='flipped';
 imported.rotation.y=flipped?Math.PI:0;
 if(silhouette)silhouette.rotation.y=imported.rotation.y-portraits[activeHull.id][1]*Math.PI/180;
 const front=activeHull.id==='vanguard'?4.09:1.8;
 exhaustDepth=flipped?front:(activeHull.id==='vanguard'?4.38:activeHull.length*4);
 for(const [i,p] of trails.entries()){
  p.position.x=(i===0?-1:1)*(flipped?2.5:2.35*activeHull.width);
  p.position.y=flipped?.68:.15;
 }
 if(activeHull.nozzle){
  exhaustDepth=flipped?4:activeHull.stern;
  trails.forEach((p,j)=>{p.position.x=(j?1:-1)*activeHull.nozzle;p.position.y=.18});
 }
 trails[2].setEnabled(activeHull.id==='leviathan'&&!flipped);
 trails[2].position.x=0;
 light.position.z=-exhaustDepth;
 flipButton.textContent='Flugrichtung drehen [F8]';
}
flipButton.onclick=()=>{
 if(!imported)return;
 localStorage.setItem('se-bow-'+activeHull.id,imported.rotation.y===0?'flipped':'original');
 orientHull();
};
window.addEventListener('keydown',e=>{
 if(e.key==='F8'&&!e.repeat&&!paused()){e.preventDefault();flipButton.click()}
},true);

async function loadShip(id){const token=++request;try{const entry=catalog.ships.find(s=>s.id===id);const result=await B.SceneLoader.ImportMeshAsync('', './assets/',modelFile(id),scene,undefined,'.glb');const root=result.meshes[0];if(token!==request){root.dispose(false,true);return;}if(imported)imported.dispose(false,true);silhouette?.dispose();
 imported=root;root.parent=ship;
 silhouette=surface(scene,'pilot-'+id,portraits[id][0],ship,null,()=>{
  if(request===token)for(const mesh of root.getChildMeshes())mesh.isVisible=false;
 });
 silhouette.position.y=.7;silhouette.alphaIndex=1;
 root.rotationQuaternion=null;paintHull(root,id);activeHull=entry;orientHull();fallback.forEach(m=>m.setEnabled(false));document.querySelector('#shipname').textContent=entry.name;document.querySelector('#error').textContent='';}catch(e){document.querySelector('#error').textContent='GLB konnte nicht geladen werden: '+e.message;}}

const landmarks=[];const rockMat=mat('asteroid',C(.24,.22,.21),.05,.95);for(let i=0;i<90;i++){const rock=B.MeshBuilder.CreatePolyhedron('asteroid'+i,{type:2,size:1+rand()*4},scene);rock.position=V((rand()-.5)*450,-3-rand()*8,(rand()-.5)*450);rock.rotation=V(rand()*6,rand()*6,rand()*6);rock.material=rockMat;rock.isPickable=false;landmarks.push(rock);
 const frame=new B.TransformNode('asteroid image',scene);frame.position=rock.position;rock.metadata={frame};
 surface(scene,'rock',rock.getBoundingInfo().boundingSphere.radius*2,frame,rock);}
function sector(i){releaseFlight();const d=catalog.sectors[i];halfW=d.width/2;halfH=d.height/2;mapH=Math.round(mapW*d.height/d.width);map.width=mapW;map.height=mapH;document.querySelector("#mapDimensions").textContent=`${d.width.toLocaleString("de-DE")} × ${d.height.toLocaleString("de-DE")} u`;const art=true;const texture=skyUrl('backgrounds/'+d.background+'.webp');
 const x=(i*37+9)%100,y=(i*61+13)%100;
 backdrop.style.backgroundImage='url("'+texture+'")';
 backdrop.style.backgroundPosition=x+'% '+y+'%';
 backdrop.style.backgroundSize=d.zone&&window.innerWidth>window.innerHeight*1.6?120+i%4*13+'% auto':'cover';
 backdrop.style.filter='hue-rotate('+d.hue+'deg)';
 horizon(i,x,y);
 backdrop.dataset.sector=i;map.style.setProperty('--chart',backdrop.style.backgroundImage);backdrop.hidden=!art;sky.setEnabled(!art);planet.setEnabled(!art);document.querySelector('#sectorname').textContent=d.name.toUpperCase();pm.albedoColor=C(...d.color);scene.clearColor=art?new B.Color4(0,0,0,0):new B.Color4(...d.color.map(x=>x*.08),1);skyMat.emissiveColor=C(...d.color.map(x=>.45+x));planet.position=V(i===1?-130:135,-95,i===2?-100:90);for(let j=0;j<landmarks.length;j++){const r=landmarks[j];r.position.x=Math.sin(j*12.7+i*2)*(halfW-70);r.position.z=Math.cos(j*7.3+i)*(halfH-70);const visible=blocks(r.position,dockPoint,d)>=1;r.setEnabled(visible);r.metadata.frame.setEnabled(visible);}ship.position.set(0,0,0);target=V();speed=0;marker.isVisible=false;}

// Sector simulation: independent NPC state, portal graph and targeting.
const npcTypes=[{name:'Plünderer',speed:13,color:C(.95,.18,.12),scale:.63},{name:'Corsair Hunter',speed:10,color:C(1,.48,.12),scale:.72},{name:'Sentinel Heavy',speed:6,color:C(.8,.15,.65),scale:1.05},
 {name:'Splitter',speed:16,color:C(.98,.71,.18),scale:.53,interval:1.25},
 {name:'Sichel',speed:14,color:C(.23,.94,.85),scale:.76,interval:1.35},
 {name:'Bastion',speed:6,color:C(.89,.38,.1),scale:1.13,interval:2.2},
 {name:'Phantom',speed:15,color:C(.49,.38,1),scale:.82,interval:1.22},
 {name:'Brecher',speed:9,color:C(.95,.12,.32),scale:1.14,interval:1.8},
 {name:'Archon',boss:true,speed:5,color:C(1,.74,.27),scale:1.48,interval:2.5}];
const npcs=[], gates=[];let current=0,selected=null,pending=null,jumpTime=0,clock=0;
const status=document.querySelector('#worldstatus'), contacts=document.querySelector('#contacts'), jump=document.querySelector('#jump');
function makeGate(to,x,z){
 const root=new B.TransformNode('gate '+to,scene);
 root.position=V(x,0,z);
 const k=galaxy[to].owner,tint=[C(.13,.51,1),C(1,.17,.055),C(.02,.93,.74)][k];
 const disc=B.MeshBuilder.CreateDisc('gate field',{radius:8.3,tessellation:64},scene);
 disc.parent=root;disc.rotation.x=Math.PI/2;disc.position.y=-.35;disc.isPickable=false;
 const m=new B.StandardMaterial('field',scene);
 m.disableLighting=true;m.emissiveColor=tint;m.alpha=.16;m.backFaceCulling=false;disc.material=m;
 // Permanent inner beacon remains visible during texture loading.
 const beacon=B.MeshBuilder.CreateTorus('jump aperture',{diameter:16.5,thickness:.21,tessellation:72},scene);
 beacon.material=m;beacon.parent=root;beacon.isPickable=false;
 const casing=surface(scene,'aperture',44,root);
 gates.push({root,to,core:disc,casing,beacon});
}
const raiders=buildRaiders(scene,npcTypes);
function spawn(i){
 const count=catalog.sectors[current].npcCount,cols=Math.ceil(Math.sqrt(count*halfW/halfH)),rows=Math.ceil(count/cols);const home=V(((i%cols+.5)/cols*2-1)*(halfW-100)+(rand()-.5)*60,0,((Math.floor(i/cols)+.5)/rows*2-1)*(halfH-100)+(rand()-.5)*60);const region=catalog.sectors[current];
 // Three separated patrols outside the launch corridor.
 if(i<3){
  const a=[.12,2.52,4.7][i];
  home.set(dockPoint.x+Math.cos(a)*region.width*.135,0,dockPoint.z+Math.sin(a)*region.height*.135);
 }
 for(let attempt=0;attempt<90;attempt++){
  if(blocks(home,dockPoint,region)>1.24&&npcs.every(n=>B.Vector3.Distance(n.home,home)>132))break;
  home.set((rand()*2-1)*(halfW-90),0,(rand()*2-1)*(halfH-90));
 }
const radius=blocks(home,dockPoint,region)<1.85 ? .2 : Math.max(Math.abs(home.x)/halfW,Math.abs(home.z)/halfH);
 const spec=patrol(region,i,radius),kind=spec.kind;
 const type={kind,...npcTypes[kind],...encounter(kind,spec.radius)},root=new B.TransformNode('npc '+i,scene);
 const difficulty=1+Math.max(0,region.level-4)/13;
 type.hp=Math.round(type.hp*difficulty);
 type.attack=Math.round(type.attack*Math.sqrt(difficulty));
 type.xp=Math.round(type.xp*difficulty);
 type.credits=Math.round(type.credits*Math.sqrt(difficulty));
 const proxy=new B.TransformNode('patrol proxy',scene);proxy.parent=root;
 raiders[kind](proxy);
 surface(scene,'patrol'+kind,11.7,root,null,()=>proxy.dispose());
 root.scaling.setAll(type.scale);
 type.name+=['',' · Veteran',' · Elite'][type.band];
 root.position.copyFrom(home);npcs.push({root,type,home,hp:type.hp,shield:Math.round(type.hp*.45),attackCD:0,phase:i*1.7,state:'PATROL',respawn:0});}
const corners=[];
for(const u of [-1,1])for(const v of [-1,1]){
 corners.push([V(u*3.6,0,v*6),V(u*6,0,v*6),V(u*6,0,v*3.6)]);
}
const selection=B.MeshBuilder.CreateLineSystem('target lock',{lines:corners},scene);
selection.color=C(1,.32,.14);selection.isVisible=false;
const ports=colors.map((_,i)=>station(scene,i));
const bases=galaxy.map(s=>ports[s.owner]);
const portName=i=>galaxy[i].code+' · '+docks[galaxy[i].owner];
let onward=null;
function enter(i,from=-1){
 ports.forEach((base,j)=>base.setEnabled(galaxy[i].owner===j));onward=null;
 follow=V();refinery?.reset(i);for(const n of npcs)n.root.dispose(false,false);for(const g of gates){g.core.material.dispose();g.root.dispose(false,false);}npcs.length=0;gates.length=0;selected=null;pending=null;jumpTime=0;current=i;sector(i);document.querySelector('#sectorselect').value=String(i);galaxy[i].links.forEach((to,j)=>makeGate(to,...portalPosition(galaxy[i],j)));for(let j=0;j<catalog.sectors[i].npcCount;j++)spawn(j);if(from>=0){const g=gates.find(g=>g.to===from);ship.position.copyFrom(g.root.position.add(V(0,0,15)));target=ship.position.clone();follow=ship.position.clone();}status.textContent=portName(i);document.querySelector('#dockName').textContent=portName(i);}
function choose(n){if(n&&n!==selected)cue("lock");selected=n;pending=null;}
let lastMob,clickAt=0;
canvas.addEventListener('dblclick',e=>{if(e.button===0&&flightAllowed()&&lastMob&&lastMob===selected&&selected.respawn<=0)firing=true;});
function findOre(p){
 return p&&refinery.pick(p,Math.max(2.65,Math.min(7,14*zoom*2/canvas.clientHeight)));
}
function stopMining(){
 if(!refinery?.active)return;
 refinery.cancel();target=ship.position.clone();marker.isVisible=false;speed=0;
}
worldClick=(p,fromMap=false)=>{
 onward=null;
 const n=npcs.find(n=>n.respawn<=0&&B.Vector3.Distance(n.root.position,p)<5*n.type.scale+2);
 const ore=!n&&!fromMap&&findOre(p);
 if(ore){
  endRepair();pending=null;lastMob=null;
  const pos=refinery.request(ore);
  if(pos){target=pos;marker.isVisible=false}
  return true;
 }
 stopMining();
 if(n){
 const now=performance.now();
 if(n!==selected)firing=false;
 choose(n);
 if(n===lastMob&&now-clickAt<450){firing=true;lastMob=null;}
 else {lastMob=n;clickAt=now;}
 return true;
}
lastMob=null;
if(B.Vector3.Distance(p,bases[current].position)<13){toggleEquipment();return true;}const g=gates.find(g=>B.Vector3.Distance(g.root.position,p)<18);if(g){if(!accessible(player,fleet.home,g.to)){log("Ab Stufe "+gateLevel(fleet.home,g.to));return true}pending=g;destination(g.root.position.x,g.root.position.z);return true}pending=null;return false};
function nearestGate(){return gates.find(g=>B.Vector3.Distance(g.root.position,ship.position)<13)}
function startJump(){const g=nearestGate();if(g){
 if(!accessible(player,fleet.home,g.to)){pending=null;log('Sektor gesperrt · ab Stufe '+gateLevel(fleet.home,g.to));return;}endRepair();stopMining();releaseFlight();pending=g;jumpTime=1.5;cue("jump");target=ship.position.clone();}else status.textContent='PORTAL AUSSER REICHWEITE';}
jump.onclick=startJump;window.addEventListener('keydown',e=>{if(e.key.toLowerCase()==='j')startJump();if(e.key==='Escape'){endRepair();stopMining();selected=null;pending=null;jumpTime=0;}});
worldTick=dt=>{clock+=dt;bases[current].rotor.rotation.y=clock*.14;for(const n of npcs){if(n.respawn>0){n.respawn-=dt;if(n.respawn<=0){n.respawn=0;n.attackCD=0;n.pursue=0;n.state='PATROL';n.hp=n.type.hp;n.shield=Math.round(n.type.hp*.45);n.root.position.copyFrom(n.home);n.root.setEnabled(true)}continue}const distance=B.Vector3.Distance(n.root.position,ship.position);const leash=B.Vector3.Distance(n.root.position,n.home);const retreat=n.state==='RETURN'&&leash>3;
const hostile=n.type.band>0;
if(hostile&&distance<34)n.pursue=clock+4;
const chase=hostile&&distance<34||(clock<n.pursue&&distance<76);
n.state=retreat||leash>80||B.Vector3.Distance(ship.position,bases[current].position)<16&&leash>24?'RETURN':
 B.Vector3.Distance(ship.position,bases[current].position)>=16&&chase?'TRACKING':n.state==='TRACKING'?'RETURN':'PATROL';const goal=n.state==='TRACKING'?ship.position:n.state==='RETURN'?n.home:n.home.add(V(Math.sin(clock*.16+n.phase)*(n.phase===0?6:22),0,Math.cos(clock*.16+n.phase)*(n.phase===0?6:22)));const d=goal.subtract(n.root.position),len=d.length();if(len>(n.state==='TRACKING'?12:1)){n.root.position.addInPlace(d.scale(Math.min(len,n.type.speed*dt)/len));const a=Math.atan2(d.x,d.z),diff=Math.atan2(Math.sin(a-n.root.rotation.y),Math.cos(a-n.root.rotation.y));n.root.rotation.y+=diff*Math.min(1,dt*5)}}for(const g of gates){const spool=pending===g&&jumpTime>0?1-jumpTime/1.5:0;
 g.casing.rotation.y=spool*.08*Math.sin(clock*4);
 g.core.scaling.setAll(.92+.047*Math.sin(clock*3)+spool*.27);
 g.core.material.alpha=.06+.035*Math.sin(clock*3)+spool*.64;
 g.beacon.scaling.setAll(1-.12*Math.sin(clock*2)**2);}if(pending&&jumpTime===0&&nearestGate()===pending)startJump();if(jumpTime>0){jumpTime-=dt;status.textContent='JUMP DRIVE '+Math.max(0,jumpTime).toFixed(1)+'s';if(jumpTime<=0&&pending){const to=pending.to,goal=onward;enter(to,current);record(player,"jump",to);persist();if(goal!=null&&goal!==to)route(goal);}}else status.textContent=nearestGate()?galaxy[nearestGate().to].code+' · Portal [J]':pending?'Kurs · '+catalog.sectors[pending.to].name:portName(current);const near=nearestGate(),locked=near&&!accessible(player,fleet.home,near.to);
 if(locked)status.textContent='Gesperrt · Stufe '+gateLevel(fleet.home,near.to);
 jump.disabled=!near||!!locked||jumpTime>0;selection.isVisible=!!selected;if(selected){selection.position.copyFrom(selected.root.position);selection.position.y=.2;selection.scaling.setAll(selected.type.scale+.18);contacts.textContent=selected.type.name+' | '+selected.state+' | HP '+selected.hp+' / '+selected.type.hp+' | '+B.Vector3.Distance(selected.root.position,ship.position).toFixed(0)+' u';}else contacts.textContent=npcs.filter(n=>onRadar(n,ship.position)).length+' NPC-KONTAKTE · Kein Ziel';};
worldRadar=()=>{
 const x=radarX,y=radarY;
 mc.save();
 mc.strokeStyle=colors[galaxy[current].owner];
 mc.strokeRect(x(dockPoint)-4,y(dockPoint)-4,8,8);
 for(const g of gates){
  mc.strokeStyle='#55e8ff';mc.lineWidth=2;mc.beginPath();
  mc.arc(x(g.root.position),y(g.root.position),5,0,Math.PI*2);mc.stroke();
 }
 const cx=x(ship.position),cy=y(ship.position);
 mc.beginPath();mc.strokeStyle='#71cfff80';mc.lineWidth=1;
 mc.ellipse(cx,cy,radarRange*mapW/(2*halfW),radarRange*mapH/(2*halfH),0,0,Math.PI*2);mc.stroke();
 for(const n of npcs){
  if(!onRadar(n,ship.position))continue;
  const p=n.root.position;
  mc.beginPath();mc.arc(x(p),y(p),n===selected?4:3.2,0,Math.PI*2);
  mc.lineWidth=1.5;mc.strokeStyle=n===selected?'#fff':'#170000';
  mc.fillStyle='#ff3039';mc.fill();mc.stroke();
 }
 mc.restore();
};
document.querySelector('#sectorselect').innerHTML=galaxy.map((s,i)=>'<option value="'+i+'">'+s.code+' · '+s.name+'</option>').join('');
document.querySelector('#sectorselect').disabled=true;enter(fleet.home);

// Combat simulation. Local authoritative state for this prototype.
const $=id=>document.getElementById(id);
const player={hp:420,maxHP:420,shield:100,maxShield:100,credits:0,xp:0,ammo:500,rockets:0,repairTier:0,drives:2,repairing:false,dead:false,lastHit:0};
const laserCD=[0,0];
let firing=false,rocketCD=0,repairCD=0,combatClock=0,lastSector=current;
const effects=[],projectiles=[],floaters=[];
const laserMat=mat('laser pulse',C(.2,.8,1),0,.2,C(.3,1,1));const enemyMat=mat('enemy pulse',C(1,.12,.08),0,.2,C(1,.12,.04));const rocketMat=mat('rocket exhaust',C(1,.5,.1),0,.2,C(1,.5,.1));
const flightEvents=[];
function log(s){
 flightEvents.unshift(s);flightEvents.length=Math.min(5,flightEvents.length);
 $('combatlog').textContent=flightEvents.join('\n');
 if($('combatlog').closest('.hud-window').hidden){
  $('receipt').textContent=s;
  $('receipt').animate([{opacity:1},{opacity:1,offset:.72},{opacity:0}],1800);
 }
}
function floatDamage(pos,amount,enemy=false){const el=document.createElement('span');el.textContent=String(amount);el.className=enemy?'incoming':'outgoing';$('floaters').append(el);floaters.push({el,pos:pos.clone(),life:1.1});}
// A shared additive lens for short, world-space muzzle and impact flashes.
const flareMap=new B.DynamicTexture('spark falloff',128,scene,false);
const brush=flareMap.getContext();
const radial=brush.createRadialGradient(64,64,0,64,64,64);
for(const [r,a] of [[0,1],[.12,.84],[.28,.35],[.6,.08],[1,0]])radial.addColorStop(r,'rgba(255,255,255,'+a+')');
brush.fillStyle=radial;brush.fillRect(0,0,128,128);flareMap.hasAlpha=true;flareMap.update();
const lenses=new Map();
function flashAt(pos,light,size,duration){
 if(!lenses.has(light)){
  const lens=new B.StandardMaterial('Impact halo',scene);
  lens.disableLighting=true;lens.opacityTexture=flareMap;
  lens.alphaMode=B.Engine.ALPHA_ADD;lens.disableDepthWrite=true;
  lenses.set(light,lens);
 }
 const lens=lenses.get(light);lens.emissiveColor=light.emissiveColor;
 const mesh=B.MeshBuilder.CreatePlane('Halo',{size},scene);
 mesh.material=lens;mesh.billboardMode=B.Mesh.BILLBOARDMODE_ALL;mesh.isPickable=false;
 mesh.position.copyFrom(pos);mesh.position.y+=1.8;
 effects.push({mesh,life:duration,flare:duration});
}
const arcCore=mat('white-hot plasma',C(.93,.98,1),0,.22,C(2,2,2));
function beam(a,b,m,gun){
 const ray=b.subtract(a), distance=ray.length();
 if(distance<.01)return;
 flashAt(a,m,4.2,.115);
 const length=Math.min(gun?gun.period*12:8,distance*.50), fraction=length/(2*distance);
 const mesh=B.MeshBuilder.CreateSphere('plasma bolt',{diameter:1,segments:6},scene);
 mesh.position.copyFrom(a);mesh.lookAt(b);const w=gun?.bonus ? .45 : gun?.period<.5 ? .22 : .29;mesh.scaling.set(w,w,length);
 mesh.material=m;mesh.isPickable=false;
 glow.addIncludedOnlyMesh(mesh);
 mesh.onDisposeObservable.addOnce(()=>glow.removeIncludedOnlyMesh(mesh));
 const core=B.MeshBuilder.CreateSphere('hot tip',{diameter:1,segments:6},scene);
 core.parent=mesh;core.position.z=.19;core.scaling.set(.73,.73,.77);
 core.material=arcCore;core.isPickable=false;
 const flash=B.MeshBuilder.CreateSphere('ignition',{diameter:.9,segments:5},scene);
 flash.position.copyFrom(a);flash.material=m;flash.isPickable=false;
 effects.push({mesh:flash,life:.065});
 effects.push({mesh,life:.19,ray,origin:a,fraction,end:b,impactMaterial:m});
}
function impact(pos,material){
 flashAt(pos,material,8,.21);
 const ring=B.MeshBuilder.CreateTorus('ion ripple',{diameter:1,thickness:.13,tessellation:24},scene);
 ring.material=material;ring.position.copyFrom(pos);ring.isPickable=false;
 effects.push({mesh:ring,life:.16,ripple:true});
 for(let j=0;j<3;j++){
  const angle=Math.random()*Math.PI*2;
  const spark=B.MeshBuilder.CreateSphere('impact spark',{diameter:.26,segments:4},scene);
  spark.position.copyFrom(pos);spark.material=arcCore;spark.isPickable=false;
  effects.push({mesh:spark,life:.12+Math.random()*.09,velocity:V(Math.cos(angle)*9,3,Math.sin(angle)*9)});
 }
}
function burst(pos){
 const fragments=surface(scene,'fire',19,null);
 fragments.position.copyFrom(pos);fragments.position.y+=1;
 effects.push({mesh:fragments,life:.45,flare:.45});
 flashAt(pos,rocketMat,24,.46);
 flashAt(pos,arcCore,12,.19);
 const ring=B.MeshBuilder.CreateTorus('blast',{diameter:2,thickness:.14,tessellation:40},scene);
 ring.position.copyFrom(pos);ring.material=rocketMat;ring.isPickable=false;
 effects.push({mesh:ring,life:.43,shock:true});
 for(let i=0;i<24;i++){const mesh=B.MeshBuilder.CreateSphere('debris',{diameter:.35+rand()*.5,segments:5},scene);mesh.position=pos.clone();mesh.material=rocketMat;mesh.isPickable=false;effects.push({mesh,life:.35+rand()*.45,velocity:V((rand()-.5)*24,rand()*8,(rand()-.5)*24)});}}
function hitNPC(n,amount){if(n.respawn>0)return;n.pursue=clock+4;const absorbed=Math.min(n.shield,Math.round(amount*.8));n.shield-=absorbed;n.hp=Math.max(0,n.hp-(amount-absorbed));floatDamage(n.root.position,amount);if(n.hp===0){cue("kill");burst(n.root.position);refinery.loot(n.root.position);n.root.setEnabled(false);n.respawn=12;
 const payout=n.type.band===0&&rank(player.xp).level>=7 ? .5 : 1;
 const credits=Math.round(n.type.credits*payout),xp=Math.round(n.type.xp*payout);
 player.credits+=credits;player.xp+=xp;
 record(player,'kill',current,n.type.kind);
 log(n.type.name+' · +'+credits+' CR · +'+xp+' EP'+ ' · Schrottbehälter anklicken');persist();if(selected===n){selected=null;firing=false;}}}
function hitPlayer(amount){if(player.dead)return;endRepair();const absorbed=Math.min(player.shield,Math.round(amount*equipmentStats.absorb));if(absorbed)shieldFlash();player.shield=Math.max(0,player.shield-absorbed/factor(player,"shield"));player.hp=Math.max(0,player.hp-amount+absorbed);player.lastHit=combatClock;floatDamage(ship.position,amount,true);if(!player.hp){player.dead=true;stopMining();releaseFlight();firing=false;pending=null;jumpTime=0;target=ship.position.clone();burst(ship.position);ship.setEnabled(false);$('death').hidden=false;}}
function validTarget(range=52){return selected&&selected.respawn<=0&&B.Vector3.Distance(ship.position,selected.root.position)<=range&&!player.dead;}
function fireRocket(){if(!validTarget()||rocketCD>0||!consume(player,'rocket'))return;endRepair();rocketCD=2.5;const mesh=new B.TransformNode('missile',scene);
 mesh.position=ship.position.add(V(0,1,0));
 const mode=player.mag.rocket,heavy=mode==='heavy',ion=mode==='torpedo';
 const diameter=heavy?.88:ion?.7:.54;
 for(const [z,h,base,tip,m] of [[0,2.4,diameter,diameter,ion?arcCore:heavy?steel:trim],
  [1.57,.8,diameter,heavy?.49:.03,heavy?trim:gold],[-1.17,.41,diameter*1.13,diameter*1.13,dark],
  [-3.02,3.56,.01,diameter,ion?laserMat:rocketMat],[-2.16,1.85,.02,.37,arcCore],
  [.88,.22,diameter*1.14,diameter*1.14,ion?laserMat:rocketMat]]){
  const piece=B.MeshBuilder.CreateCylinder('warhead',{height:h,diameterBottom:base,diameterTop:tip,tessellation:9},scene);
  piece.rotation.x=Math.PI/2;piece.position.z=z;piece.material=m;piece.isPickable=false;piece.parent=mesh;
 }
 for(const side of [-1,1]){
  const fin=B.MeshBuilder.CreateBox('missile stabilizer',{width:.21,height:.17,depth:1.55},scene);
  fin.parent=mesh;fin.position=V(side*diameter,0,-.96);fin.rotation.y=-side*.44;
  fin.material=ion?laserMat:heavy?steel:trim;fin.isPickable=false;
 }
 cue("rocket");mesh.lookAt(selected.root.position);projectiles.push({mesh,trail:ion?laserMat:rocketMat,n:selected,life:4,damage:Math.round(Math.max(32,equipmentStats.damage*.8)*factor(player,"rocket")*rounds[player.mag.rocket].mult)});log('Rakete gestartet');}
function toggleLaser(){if(player.dead)return;if(!selected){log('Zuerst Gegner auswählen');return;}firing=!firing;if(firing)endRepair();}
function endRepair(message='Reparatur unterbrochen'){
 if(!player.repairing)return;
 player.repairing=false;repairCD=0;$('serviceBot').hidden=true;
 log(message);persist();
}
function repair(){
 if(player.repairing){endRepair();return}
 if(!flightAllowed())return;
 if(player.hp>=player.maxHP){log('Hülle intakt');return}
 if(firing||projectiles.length||(player.lastHit>0&&combatClock-player.lastHit<repairBots[player.repairTier].delay)){
  log('Reparatur erst '+repairBots[player.repairTier].delay+' s nach dem Kampf');return;
 }
 stopMining();releaseFlight();pending=null;target=ship.position.clone();marker.isVisible=false;speed=0;
 player.repairing=true;
 const bot=repairBots[player.repairTier];
 $('serviceArt').src=url('foundry/repair'+player.repairTier+'.webp');
 $('serviceBot').hidden=false;log(bot.name+' · Reparatur gestartet');
}
function repairTick(dt){
 if(!player.repairing)return;
 if(firing||player.dead||speed>0||jumpTime>0){endRepair();return}
 const bot=repairBots[player.repairTier];
 player.hp=Math.min(player.maxHP,player.hp+dt*player.maxHP/bot.seconds);
 repairCD=(1-player.hp/player.maxHP)*bot.seconds;
 $('serviceTime').textContent=bot.name+' · '+Math.ceil(repairCD)+' s';
 if(repairCD<.00001){player.hp=player.maxHP;endRepair('Hülle vollständig repariert')}
}
$('laser').onclick=toggleLaser;$('rocket').onclick=fireRocket;$('repair').onclick=repair;
$('revive').onclick=()=>{player.hp=player.maxHP;player.shield=player.maxShield;player.dead=false;ship.setEnabled(true);enter(fleet.home);$('death').hidden=true;player.lastHit=combatClock;};
window.addEventListener('keydown',e=>{if(e.repeat||e.target.tagName==='SELECT'||!flightAllowed())return;if(e.key==='Control'||e.key==='1'||e.code==='Space'){e.preventDefault();toggleLaser();}if(e.key==='2')fireRocket();if(e.key==='3')repair();if(e.key==='Escape')firing=false;});
const advancedPulses=['#ff7737','#57ffd1','#ab66ff'].map((hex,i)=>{
 const tint=B.Color3.FromHexString(hex);
 return mat('advanced pulse '+i,tint,0,.2,tint.scale(1.7));
});
const pulses=items.laser.map(({tint},i)=>{
 const c=B.Color3.FromHexString(tint);
 return mat('emitter '+i,c,0,.2,c.scale(1.65));
});
const enhanced={twin:advancedPulses[0],surge:advancedPulses[2],drain:advancedPulses[1],nova:arcCore};
function pulseHit(gun,power){
 const key=player.mag.laser;
 const damage=pulseDamage(gun,selected.shield,power*factor(player,'laser'),rand);
 if(key==='drain'){
  const stolen=siphon(player,selected,damage);
  selected.pursue=clock+4;
  floatDamage(selected.root.position,stolen);
 }else hitNPC(selected,damage*rounds[key].mult);
}
function canPulse(){
 return quantity(player,player.mag.laser)>0&&(player.mag.laser!=='drain'||selected?.shield>0);
}
function fireLasers(dt){
 const heard=new Set();
 for(let slot=0;slot<2;slot++){
  const id=loadout.lasers[slot],gun=items.laser[id];
  const remaining=laserCD[slot]-dt;
  laserCD[slot]=Math.max(0,remaining);
  if(!gun||!firing||!canPulse()||laserCD[slot]>0||!validTarget(gun.range))continue;
  laserCD[slot]=gun.period+(remaining>-dt?remaining:0);
  consume(player,'laser');
  const b=selected.root.position.add(V(0,.6,0));
  if(!heard.has(id)){laserSound(id);heard.add(id)}
  for(const tip of mounts[slot].tips){
   tip.computeWorldMatrix(true);
   const a=tip.getAbsolutePosition().clone();
   if(gun.level>=32)scatter(a,pulses[id]);
   beam(a,b,enhanced[player.mag.laser]||pulses[id],gun);
  }
  pulseHit(gun,player.power);
 }
}
const baseTick=worldTick;worldTick=dt=>{combatClock+=dt;rocketCD=Math.max(0,rocketCD-dt);if(!player.dead)baseTick(dt);if(lastSector!==current){lastSector=current;firing=false;for(const p of projectiles)p.mesh.dispose();projectiles.length=0;}if(!selected)firing=false;fireLasers(dt);if(firing&&!canPulse()){
 firing=false;log(quantity(player,player.mag.laser)?'Zielschild leer · Munition wechseln':'Laserzellen leer · Munition wechseln');
}
if(!player.dead){for(const n of npcs){if(n.respawn>0)continue;n.attackCD=Math.max(0,n.attackCD-dt);if(n.state==='TRACKING'&&B.Vector3.Distance(n.root.position,ship.position)<30&&n.attackCD===0){n.attackCD=(n.type.interval??1.6)+rand()*.7;beam(n.root.position.add(V(0,.6,0)),ship.position.add(V(0,.7,0)),enemyMat);hitPlayer(n.type.attack);}}if(combatClock-player.lastHit>5)player.shield=Math.min(player.maxShield,player.shield+dt*player.maxShield/equipmentStats.charge);}
for(let i=projectiles.length-1;i>=0;i--){const p=projectiles[i];p.life-=dt;const d=p.n.root.position.subtract(p.mesh.position),len=d.length();if(p.life<=0||p.n.respawn>0||player.dead||!npcs.includes(p.n)){p.mesh.dispose();projectiles.splice(i,1);continue;}if(len<2){burst(p.mesh.position);hitNPC(p.n,p.damage);p.mesh.dispose();projectiles.splice(i,1);}else {
 p.mesh.lookAt(p.n.root.position);
 if((p.smoke=(p.smoke||0)-dt)<=0){p.smoke=.045;smokeAt(p.mesh.position)}
 p.mesh.position.addInPlace(d.scale(Math.min(len,dt*70)/len));
 p.since=(p.since||0)+dt;
 if(p.since>.035){
  flashAt(p.mesh.position.subtract(d.normalize().scale(1.7)),p.trail,2.4,.15);
  p.since=0;
 }
}}
for(let i=effects.length-1;i>=0;i--){const e=effects[i];e.life-=dt;
 if(e.flare){
  const fade=Math.max(0,e.life/e.flare);
  e.mesh.visibility=fade*fade;e.mesh.scaling.setAll(1.7-.85*fade);
 }
 if(e.ray){
  const progress=Math.min(1,1-e.life/.19);
  e.mesh.position=e.origin.add(e.ray.scale(e.fraction+(1-2*e.fraction)*progress));
  if(e.life<=0)impact(e.end,e.impactMaterial);
 }
 if(e.ripple){const r=1+(.16-e.life)*19;e.mesh.scaling.set(r,1,r);e.mesh.visibility=Math.max(0,e.life/.16)}
 if(e.shock){const r=1+(.43-e.life)*16;e.mesh.scaling.set(r,1,r)}
 if(e.velocity)e.mesh.scaling.setAll(Math.min(1,Math.max(0,e.life*3)));
 if(e.velocity)e.mesh.position.addInPlace(e.velocity.scale(dt));if(e.life<=0){e.mesh.dispose();effects.splice(i,1);}}
for(let i=floaters.length-1;i>=0;i--){const f=floaters[i];f.life-=dt;if(f.life<=0){f.el.remove();floaters.splice(i,1);continue;}const p=B.Vector3.Project(f.pos,B.Matrix.Identity(),scene.getTransformMatrix(),camera.viewport.toGlobal(engine.getRenderWidth(),engine.getRenderHeight()));f.el.style.left=(p.x/engine.getRenderWidth()*canvas.clientWidth)+'px';f.el.style.top=(p.y/engine.getRenderHeight()*canvas.clientHeight-(1.1-f.life)*40)+'px';f.el.style.opacity=Math.min(1,f.life*2);}
remainingField=Math.max(0,remainingField-dt);

repairTick(dt);gauges(player);$('hptext').textContent=Math.ceil(player.hp)+' / '+player.maxHP;$('shieldtext').textContent=Math.ceil(player.shield)+' / '+player.maxShield;$('hpbar').style.width=100*player.hp/player.maxHP+'%';$('shieldbar').style.width=100*player.shield/player.maxShield+'%';
$('sectorXY').textContent=galaxy[current].code+'   '+Math.round(ship.position.x)+' / '+Math.round(ship.position.z);
$('targetstats').textContent=selected?`ZIEL: ${selected.type.name} | HP ${selected.hp} | SCHILD ${selected.shield} | ${(loadout.lasers.some(i=>items.laser[i]&&validTarget(items.laser[i].range))||(equipmentStats.droneDamage&&validTarget(equipmentStats.range)))?'IN REICHWEITE':'AUSSER REICHWEITE'}`:'KEIN ZIEL';$('targetstats').closest('.hud-window').classList.toggle('idle',!selected);$('laser').classList.toggle('active',firing);$('rocket').disabled=!validTarget()||rocketCD>0||!player.rockets;$('rocket').textContent=rocketCD>0?'RAKETE '+rocketCD.toFixed(1)+'s':'RAKETE [2]';$('repair').classList.toggle('active',player.repairing);
 $('repair').disabled=player.dead||(!player.repairing&&(player.hp>=player.maxHP||(player.lastHit>0&&combatClock-player.lastHit<repairBots[player.repairTier].delay)||firing));};
// Equipment and drone wing: separate state, shared combat damage pipeline.
let loadout={lasers:[0,-1],shields:[0,-1],drones:0,formation:0};
let equipmentStats=calculate(loadout), droneCD=0;
const drones=[];

const driveColors=['#45beff','#4d7aff','#31facc','#ff9b37','#af65ff','#ff5555','#fb70bb','#fff299','#d7ffff'].map(hex=>{
 const c=B.Color3.FromHexString(hex);
 return mat('ion '+hex,c,0,.2,c.scale(1.7));
});
const vapor=mat('rocket vapor',C(.51,.58,.64),0,1,C(.16,.18,.2));
vapor.alpha=.38;
function smokeAt(pos){
 const mesh=B.MeshBuilder.CreateSphere('vapor',{diameter:1.15,segments:4},scene);
 mesh.position.copyFrom(pos);mesh.material=vapor;mesh.isPickable=false;
 effects.push({mesh,life:.42,flare:.42});
}
let remainingField=0;
function shieldFlash(){cue("shield");
 field.emissiveColor=driveColors[Math.min(8,Math.max(...loadout.shields,0))].emissiveColor;
 remainingField=.36;
}
function scatter(pos,material){
 for(let i=0;i<6;i++){
  const mesh=B.MeshBuilder.CreateSphere('elite spark',{diameter:.27,segments:3},scene);
  mesh.position.copyFrom(pos);mesh.material=material;mesh.isPickable=false;
  effects.push({mesh,life:.34,velocity:V(9*Math.cos(i*1.047),2,9*Math.sin(i*1.047))});
 }
}
let mounts=[];
function mountGuns(){
 for(const mesh of mounts)mesh?.dispose();
 mounts=player.ship?guns(ship,player.ship,loadout.lasers):[];
}
function rebuildDrones(){
 mountGuns();
 for(const d of drones)d.dispose();
 drones.length=0;
 for(let i=0;i<loadout.drones;i++){
  const root=new B.TransformNode('escort-'+i,scene);
  root.parent=ship;
  surface(scene,'flight'+player.role,4.9,root);
  root.cooldown=0;
  const mod=loadout.slots?.[i];
  if(mod){
   const emitter=B.MeshBuilder.CreateSphere('wing socket',{diameter:.67,segments:8},scene);
   emitter.parent=root;emitter.position.set(0,.35,1.08);emitter.isPickable=false;
   emitter.material=mod.type==='laser'?pulses[mod.id]:blue;
  }
  drones.push(root);
 }
}
// Preserve the 0.8 inventory and original hulls, with a Kestrel for new pilots.
const stored=read();
player.boosts=timers(stored.boosts);
player.journal=journal(stored.journal);
if(testFlight)$('pilotName').textContent='Testflug';
if(rookie)$('pilotName').textContent='Pilot Echo';
// 0.9.3 included extra stock even on profiles that had no stock field.
if(stored.loadout&&!stored.stock){
 stock.laser.splice(0,3,2,1,1);stock.shield.splice(0,3,2,1,1);
}
if(Number.isInteger(stored.drives)&&stored.drives>=2&&engineFor(stored.drives))player.drives=stored.drives;
const tier=stored.workshop===1?stored.repairTier:[0,1,4,7][stored.repairTier];
if(Number.isInteger(tier)&&repairBots[tier])player.repairTier=tier;

for(const t of ['laser','shield'])for(let j=0;j<stock[t].length;j++){
 const owned=stored.stock?.[t]?.[j];
 if(Number.isInteger(owned)&&owned>=stock[t][j]&&owned<=10)stock[t][j]=owned;
}
for(const k of ['credits','xp','ammo','rockets']){
 if(Number.isSafeInteger(stored[k])&&stored[k]>=0)player[k]=stored[k];
}
player.mag=magazines(stored.mag,player.xp);
if(!testFlight&&!stored.dockGrant)player.credits+=100;
player.bank=Array.from({length:7},(_,i)=>Number.isSafeInteger(stored.bank?.[i])&&stored.bank[i]>=0?stored.bank[i]:0);
player.owned=catalog.ships.filter(s=>!s.price||stored.owned?.includes(s.id)||(!stored.owned&&stored.ship===s.id)).map(s=>s.id);
player.epCarry=Number.isInteger(stored.epCarry)&&stored.epCarry>=0&&stored.epCarry<100?stored.epCarry:0;
player.harvest=[0,1,2,3,4].includes(stored.harvest)?stored.harvest:0;
player.bots=designs.map((_,i)=>i).filter(i=>stored.bots?.includes(i));
player.role=player.bots.includes(stored.role)?stored.role:-1;
if(valid(stored.loadout))loadout=stored.loadout;
loadout.slots??=[];
player.wing=Math.max(1,loadout.drones,[1,2,4,6,8].includes(stored.wing)?stored.wing:1);
if(loadout.drones&&!player.bots.length){
 player.bots=[1];player.role=1;
}
player.role=loadout.drones?(player.role<0?player.bots[0]:player.role):-1;
function setHull(base){
 const ratio=player.hp/player.maxHP;
 player.maxHP=base+equipmentStats.hp;
 player.hp=ratio*player.maxHP;
}
function fit(next){
 const fraction=player.shield/player.maxShield;
 player.loadout=loadout=next;
 $('laserArt').src=url('studio/laser'+loadout.lasers[0]+'.webp');
 player.stats=equipmentStats=calculate(loadout);
 if(player.ship)setHull(catalog.ships.find(h=>h.id===player.ship).hp);
 player.maxShield=equipmentStats.shield;
 player.shield=Math.min(player.maxShield,player.maxShield*fraction);
 rebuildDrones();
}
function select(h){
 ship.scaling.setAll(h.id==='kestrel'?.68:1);
 player.ship=h.id;mountGuns();
 $('dockKeyArt').src=url(hullFile(h.id));
 setHull(h.hp);
 player.cargoLimit=h.cargo;player.tempo=h.tempo;player.power=h.power;
 $('shipselect').value=h.id;
 $('shipname').textContent=h.name;
 loadShip(h.id);
}
function persist(){
 const {bank,owned,bots,wing,role,ship,credits,xp,ammo,rockets}=player;
 const ok=save({journal:player.journal,mag:player.mag,boosts:player.boosts,epCarry:player.epCarry,harvest:player.harvest,cargo:refinery.cargo,bank,stock,owned,bots,wing,role,loadout,ship,credits,xp,ammo,rockets,workshop:1,drives:player.drives,repairTier:player.repairTier,hull:player.dead?1:player.hp/player.maxHP,shieldRatio:player.dead?1:player.shield/player.maxShield,dockGrant:true});
 $('saveStatus').textContent=ok?'● Lokal gespeichert':'Speicherung nicht verfügbar';
}
fit(loadout);
select(catalog.ships.find(h=>h.id===stored.ship&&player.owned.includes(h.id))||catalog.ships[0]);
if(stored.hull>0&&stored.hull<=1)player.hp=stored.hull*player.maxHP;
if(stored.shieldRatio>=0&&stored.shieldRatio<=1)player.shield=stored.shieldRatio*player.maxShield;
$('shipselect').disabled=true;
refinery=salvage(scene,ship,player,stored,persist,current,log,catalog.sectors);
log('Aufträge [Q] · Erz zum Sammeln anklicken');
$('jobsKey').onclick=()=>toggleEquipment('jobs');
for(const [family,keys] of Object.entries(families)){
 $(family+'Mode').onclick=()=>{
  const ready=keys.filter(k=>quantity(player,k)>0&&rounds[k].level<=rank(player.xp).level);
  if(!ready.length||ready.length===1&&ready[0]===player.mag[family]){
   toggleEquipment('arsenal');return;
  }
  player.mag[family]=ready[(ready.indexOf(player.mag[family])+1)%ready.length];
  log(rounds[player.mag[family]].title);persist();
 };
}
persist();
setInterval(persist,3000);window.addEventListener('pagehide',persist);
function route(i){
 if(!accessible(player,fleet.home,i)||jumpTime>0)return;
 const path=course(current,i,fleet.home,rank(player.xp).level);
 if(!path)return;
 onward=path.length>1?i:null;
 const gate=gates.find(g=>g.to===path[0]);
 const pos=gate?gate.root.position:bases[current].position;
 pending=gate||null;destination(pos.x,pos.z);
 log('Kurs · '+(gate?catalog.sectors[i].name:'D-09'));
}
const show=terminal({npcTypes,player,refinery,catalog,save:persist,fit,select,route,current:()=>current,close:()=>toggleEquipment(),repair:()=>{toggleEquipment();repair()}});
function toggleEquipment(area='overview',mineral){
 if(player.dead||paused()||jumpTime>0)return;
 endRepair();stopMining();releaseFlight();firing=false;pending=null;target=ship.position.clone();marker.isVisible=false;
 $('equipment').hidden=!$('equipment').hidden;
 if(!$('equipment').hidden)show(area,mineral);
}
$('equipToggle').onclick=$('equipClose').onclick=()=>toggleEquipment();
minerals.forEach((_,i)=>$('hold'+i).onclick=()=>toggleEquipment('trade',i));
for(const [id,area] of [['botKey','drones'],['shopKey','outlet'],['cargoKey','trade'],['dockKey','fitting'],['mapKey','chart']]){
 $(id).onclick=()=>toggleEquipment(area);
}
window.addEventListener('keydown',e=>{
 if(e.repeat||e.target.tagName==='SELECT')return;
 const view={g:'archive',q:'jobs',e:'overview',m:'chart',f:'trade',w:'outlet',h:'fleet',d:'drones'}[e.key.toLowerCase()];
 if(view)toggleEquipment(view);
});

const combatTick=worldTick;
worldTick=dt=>{
 combatTick(dt);
 droneCD=Math.max(0,droneCD-dt);
 const radius=player.ship==='ragnar'?15:10*catalogShipLength(),count=drones.length;
 for(let i=0;i<count;i++){
  const d=drones[i],side=i%2?1:-1,row=Math.floor(i/2);
  // Counter-rotate the orbit so a turn does not swing the whole wing around.
  const a=i*Math.PI*2/count+combatClock*.36+heading;
  let goal=V(Math.cos(a)*radius,.6,Math.sin(a)*radius);
  if(loadout.formation===1)goal=V(side*(5+row*2.7),.6,-4-row*3);
  if(loadout.formation===2)goal=V(side*(radius+1),.6,(row-(Math.ceil(count/2)-1)/2)*4);
  goal.z-=Math.min(3,speed*.09);
  goal.y+=.32*Math.sin(combatClock*2+i);
  d.position=B.Vector3.Lerp(d.position,goal,1-Math.exp(-7*dt));
  d.computeWorldMatrix(true);
  d.cooldown=Math.max(0,d.cooldown-dt);
  const mod=loadout.slots[i];
  const gun=mod?.type==='laser'&&items.laser[mod.id];
  if(gun&&firing&&canPulse()&&!d.cooldown&&validTarget(gun.range)){
   const source=d.getAbsolutePosition().clone();
   if(B.Vector3.Distance(source,selected.root.position)<=gun.range){
    d.cooldown=gun.period;consume(player,'laser');
    beam(source,selected.root.position.add(V(0,.6,0)),enhanced[player.mag.laser]||pulses[mod.id],gun);
    pulseHit(gun,1);
   }
  }
  const aim=firing&&selected?selected.root.position.subtract(d.getAbsolutePosition()):null;
  const angle=aim?Math.atan2(aim.x,aim.z)-heading:flightHeading-heading;
  const delta=angle-d.rotation.y;
  d.rotation.y+=Math.atan2(Math.sin(delta),Math.cos(delta))*(1-Math.exp(-14*dt));
 }
 if(firing&&equipmentStats.droneDamage&&validTarget(equipmentStats.range)&&canPulse()&&droneCD===0){
  droneCD=equipmentStats.period;const n=selected;for(const d of drones){d.computeWorldMatrix(true);beam(d.getAbsolutePosition().clone(),n.root.position.add(V(0,.6,0)),advancedPulses[player.role%3]);}hitNPC(n,Math.round(equipmentStats.droneDamage));} };

// Screen-space contact telemetry; no picking or input interception.
const labelLayer=document.createElement('div');labelLayer.id='contactLabels';document.body.append(labelLayer);const labelPool=new Map();const ownBars=document.createElement('div');
const baseLabel=document.createElement('div');
baseLabel.className='world-label dockLabel';baseLabel.textContent='D-09   /   Sicherheitszone';labelLayer.append(baseLabel);
ownBars.className='world-label pilot-bars';
ownBars.innerHTML='<div class="world-hp"><i></i></div><div class="world-shield"><i></i></div>';
labelLayer.append(ownBars);
const ownLabel=document.createElement('div');ownLabel.className='world-label own';labelLayer.append(ownLabel);
function screen(pos){const p=B.Vector3.Project(pos,B.Matrix.Identity(),scene.getTransformMatrix(),camera.viewport.toGlobal(engine.getRenderWidth(),engine.getRenderHeight()));const x=p.x/engine.getRenderWidth()*canvas.clientWidth,y=p.y/engine.getRenderHeight()*canvas.clientHeight;return [x,y,p.z]}
function placeLabel(el,pos){const [x,y,z]=screen(pos);el.hidden=z<0||z>1||x<0||x>canvas.clientWidth||y<0||y>canvas.clientHeight;el.style.transform=`translate(${x}px,${y}px) translate(-50%,-100%)`;}
scene.onAfterRenderObservable.add(()=>{
 const hover=overSpace&&flightPointer===null&&flightAllowed()?findOre(cursorWorld()):null;
 canvas.style.cursor=hover?'pointer':'crosshair';
 if(player.repairing){
  const [x,y]=screen(ship.position),a=combatClock*1.35;
  const r=Math.max(44,canvas.clientHeight*4/zoom);
  $('serviceBot').style.transform='translate('+(x+Math.cos(a)*r)+'px,'+(y+Math.sin(a)*r*.74)+'px)';
 }
 const job=refinery.active;
 oreHud(job||hover,job?refinery.progress:null,screen,ship.position,canvas.clientHeight/(2*zoom),refinery.total()>=player.cargoLimit);
 for(const [n,el] of labelPool)if(!npcs.includes(n)){el.remove();labelPool.delete(n)}for(const n of npcs){let el=labelPool.get(n);if(!el){el=document.createElement('div');el.className='world-label';el.innerHTML='<div class="world-hp"><i></i></div><div class="world-shield"><i></i></div><span></span>';el.lastChild.textContent=n.type.name;labelLayer.append(el);labelPool.set(n,el)}if(n.respawn>0){el.hidden=true;continue}placeLabel(el,n.root.position.add(V(0,0,8*n.type.scale+2)));el.classList.toggle('selected',n===selected);el.children[0].firstChild.style.width=100*n.hp/n.type.hp+'%';el.children[1].firstChild.style.width=100*n.shield/Math.round(n.type.hp*.45)+'%'}placeLabel(ownBars,ship.position.add(V(0,0,7.3)));
ownBars.children[0].firstChild.style.width=100*player.hp/player.maxHP+'%';
ownBars.children[1].firstChild.style.width=100*player.shield/player.maxShield+'%';
if(player.dead)ownBars.hidden=true;
placeLabel(baseLabel,bases[current].position.add(V(0,0,-15)));
ownLabel.textContent='['+fleet.name.slice(0,3).toUpperCase()+'] '+(rookie?'Echo':'Nova')+'  ·  '+$('shipname').textContent.split(' ')[0];placeLabel(ownLabel,ship.position.add(V(0,0,-(portraits[player.ship][0]*.52+zoom*32/canvas.clientHeight))));if(player.dead)ownLabel.hidden=true;});

// Start rendering only after all asynchronous initialization and game state setup.

const bubble=B.MeshBuilder.CreateSphere('impact',{diameter:12,segments:18},scene);
bubble.parent=ship;bubble.isPickable=false;
const field=new B.StandardMaterial('shieldFlash',scene);
field.disableLighting=true;field.disableDepthWrite=true;field.alphaMode=B.Engine.ALPHA_ADD;
field.opacityFresnelParameters=new B.FresnelParameters();
field.opacityFresnelParameters.leftColor=C(1,1,1);
field.opacityFresnelParameters.rightColor=C(.04,.04,.04);
field.opacityFresnelParameters.power=1.6;
bubble.material=field;
function refreshFleet(){
 const ratio=player.maxShield?player.shield/player.maxShield:0;
 player.stats=equipmentStats=calculate(loadout);
 if(player.ship)setHull(catalog.ships.find(h=>h.id===player.ship).hp);
 player.maxShield=equipmentStats.shield;
 player.shield=Math.round(player.maxShield*ratio);
 const tint=B.Color3.FromHexString(fleet.color);
 field.emissiveColor=tint;
 laserMat.emissiveColor=blue.emissiveColor=C(.035,1.24,1.65);
 gauges(player);
}
window.addEventListener('keydown',e=>{
 if(!$('equipment').hidden){
  e.stopImmediatePropagation();
  if(e.repeat||e.target.tagName==='SELECT')return;
  const key=e.key.toLowerCase();
  if(key==='escape'||key==='e')toggleEquipment();
  else if(key==='q')toggleEquipment();
  else if(['h','f','w','m','d','g'].includes(key))show(({d:'drones',g:'archive',h:'fleet',f:'trade',w:'outlet',m:'chart'})[key]);
 }
},true);
refreshFleet();
bindFleet(()=>{
 if(player.dead||!$('equipment').hidden)return false;
 endRepair();stopMining();firing=false;
 releaseFlight();return true;
},()=>{
 for(const p of projectiles)p.mesh.dispose();
 projectiles.length=0;enter(fleet.home);refreshFleet();
});
const boostKey=$('afterburner');
let boostLeft=0,recharge=0;
function boost(){
 const drive=engineFor(player.drives);
 if(!flightAllowed()||!drive.boost||recharge>0||boostLeft>0||speed<1||player.repairing)return;
 boostLeft=drive.boost;recharge=drive.boost+12;
}
boostKey.onclick=boost;
window.addEventListener('keydown',e=>{if(!e.repeat&&e.key==='Shift')boost()});
const torch=mat('afterburner',C(.93,.29,.02),.2,.3,C(2.4,.62,.08));
function thrustTick(dt,dist){
 const drive=engineFor(player.drives);
 boostLeft=player.dead||dist<.12||jumpTime>0?0:Math.max(0,boostLeft-dt);
 recharge=Math.max(0,recharge-dt);
 boostKey.hidden=!drive.boost;
 boostKey.disabled=recharge>0||speed<1;
 boostKey.classList.toggle('burning',boostLeft>0);
 const max=velocity(player,player.drives,fleet,rank(player.xp).level)*factor(player,"drive");
 const label=boostLeft>0?'Schub · '+boostLeft.toFixed(1)+' s':recharge>0?'Laden · '+Math.ceil(recharge)+' s':'Schub [Shift]';
 const txt=Math.round(speed)+' u/s　'+label;
 if(boostKey.textContent!==txt)boostKey.textContent=txt;
 for(const trail of trails)trail.material=boostLeft>0?torch:driveColors[player.drives-2];
 return boostLeft>0?Math.round(max*1.55):max;
}
let lastRank=rank(player.xp).level;
window.flightReady?.();
engine.runRenderLoop(()=>{
 if(paused()||!$('equipment').hidden){if(!$('equipment').hidden)renderShowroom(Math.min(.05,engine.getDeltaTime()/1000));updateThrust(0,.05,true);return;}
 field.alpha=player.dead?0:remainingField*1.6;
 bubble.isVisible=field.alpha>0;
const dt=Math.min(engine.getDeltaTime()/1000,.05);
 if(!player.dead){
  const readout=$('boostReadout'),active=[];
  for(const [k,b] of Object.entries(boosts)){
   const time=player.boosts[k]=Math.max(0,player.boosts[k]-dt);
   if(time)active.push(b.title+' +'+b.bonus+'% · '+Math.ceil(time)+'s');
  }
  const label=active.join('　');
  if(readout.textContent!==label)readout.textContent=label;
  readout.hidden=!label;
 }if(flightPointer!==null){if(flightAllowed())steer();else releaseFlight();}
const delta=target.subtract(ship.position),dist=delta.length(),limit=thrustTick(dt,dist);if(dist>.12){flightHeading=Math.atan2(delta.x,delta.z);const desiredSpeed=Math.min(limit,Math.sqrt(2*55*dist));speed+=B.Scalar.Clamp(desiredSpeed-speed,-55*dt,engineFor(player.drives).accel*dt);ship.position.addInPlace(delta.scale(Math.min(dist,speed*dt)/dist));}else{speed=0;marker.isVisible=false}const aim=(!player.dead&&selected&&selected.respawn<=0&&npcs.includes(selected)&&(firing||projectiles.some(p=>p.n===selected)))?selected.root.position.subtract(ship.position):null;const desired=aim&&aim.lengthSquared()>.0001?Math.atan2(aim.x,aim.z):flightHeading;const turn=Math.atan2(Math.sin(desired-heading),Math.cos(desired-heading));heading+=turn*(1-Math.exp(-(aim?22:12)*dt));ship.rotation.y=heading;for(const p of trails){p.scaling.y=.31+speed/fleet.speed*1.32+Math.sin(performance.now()*.025)*.07;p.position.z=-exhaustDepth-1.5*p.scaling.y}light.intensity=1+speed/8;follow=B.Vector3.Lerp(follow,ship.position,1-Math.exp(-9*dt));camera.position=follow.add(V(0,100,-47));camera.setTarget(follow);backdrop.style.transform=`translate(${-follow.x/halfW*window.innerWidth*.025}px,${follow.z/halfH*window.innerHeight*.025}px) scale(1.06)`;drift(follow.x,follow.z);worldTick(dt);if(!player.dead){refinery.tick(dt);
 const level=rank(player.xp).level;
 if(level>lastRank){
  cue('level');
  const hull=catalog.ships.find(h=>h.level>lastRank&&h.level<=level);
  lastRank=level;log('Stufe '+level+(hull?' · '+hull.name.split(' ')[0]+' verfügbar [H]':' erreicht'));
 }
 flightHud(player,refinery,rocketCD,repairCD);}updateThrust(speed,dt,player.dead);scene.render();radar();worldRadar();document.querySelector("#flightSpeed").textContent=String(Math.round(speed)).padStart(3,"0");document.querySelector("#speedFill").style.width=Math.min(100,speed/limit*100)+"%";if(debug)document.querySelector('#stats').textContent=`FPS     ${engine.getFps().toFixed(0)}\nX       ${ship.position.x.toFixed(2)}\nZ       ${ship.position.z.toFixed(2)}\nSPEED   ${speed.toFixed(1)} u/s\nHEADING ${((heading*180/Math.PI)%360+360)%360|0}°\nMESHES  ${scene.getActiveMeshes().length}`});

if(new URLSearchParams(globalThis.location?.search).get('ansicht')==='modelle'){
 const openArchive=()=>toggleEquipment('archive');
 if(paused())$('alliance').addEventListener('close',openArchive,{once:true});
 else openArchive();
}
