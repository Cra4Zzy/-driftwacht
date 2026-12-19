import {buildRaiders} from './raiders.js';
import {rank} from './progression.js';
import {salvage} from './salvage.js';
let refinery;
import {station,docks,colors} from './stations.js';
import {market} from './market.js';
import {laserSound,updateThrust} from './audio.js';
import {stock,valid,read,save} from './hangar.js';
import {fleet,bindFleet,paused} from './factions.js';
function calculate(l){
 const stats=baseStats(l);
 stats.damage=Math.round(stats.damage*fleet.laser);
 stats.shield=Math.round(stats.shield*fleet.shield);
 return stats;
}
import {items,calculate as baseStats} from './equipment.js';
const B=globalThis.BABYLON;
if(!B){document.querySelector('#error').textContent='Babylon.js konnte nicht geladen werden. Internetverbindung prüfen.';throw Error('Babylon unavailable')}
const canvas=document.querySelector('#game'), engine=new B.Engine(canvas,true,{alpha:true,stencil:true},true), scene=new B.Scene(engine);scene.clearColor=new B.Color4(.008,.015,.035,1);
const V=(x=0,y=0,z=0)=>new B.Vector3(x,y,z), C=(r,g,b)=>new B.Color3(r,g,b);
const camera=new B.FreeCamera('flight',V(0,100,-47),scene);camera.mode=B.Camera.ORTHOGRAPHIC_CAMERA;camera.minZ=.1;camera.maxZ=3000;let zoom=53;function resize(){engine.resize();const a=engine.getRenderWidth()/engine.getRenderHeight();camera.orthoTop=zoom;camera.orthoBottom=-zoom;camera.orthoLeft=-zoom*a;camera.orthoRight=zoom*a}resize();window.addEventListener('resize',resize);
new B.HemisphericLight('ambient',V(0,1,0),scene).intensity=.85;const sun=new B.DirectionalLight('sun',V(-.6,-1,.4),scene);sun.intensity=2.2;sun.diffuse=C(.78,.88,1);const rim=new B.DirectionalLight('rim',V(1,-.2,-1),scene);rim.diffuse=C(1,.66,.42);rim.intensity=1.55;
function mat(n,color,metal=.6,rough=.35,em=null){const m=new B.PBRMaterial(n,scene);m.albedoColor=color;m.metallic=metal;m.roughness=rough;if(em)m.emissiveColor=em;return m}
const steel=mat('titanium',C(.36,.44,.53)), dark=mat('carbon',C(.055,.075,.1)), trim=mat('ceramic',C(.72,.76,.78),.35), blue=mat('ion',C(.08,.4,.7),.1,.2,C(.1,.8,1)), gold=mat('markings',C(.75,.35,.08));
const ship=new B.TransformNode('VX01',scene);function box(n,x,y,z,w,h,d,m,rot=0){const o=B.MeshBuilder.CreateBox(n,{width:w,height:h,depth:d},scene);o.parent=ship;o.position=V(x,y,z);o.rotation.y=rot;o.material=m;return o}
function hull(n,outline,y,h,m){const verts=[],idx=[];for(const yy of [y-h/2,y+h/2])for(const [x,z] of outline)verts.push(x,yy,z);const k=outline.length;for(let i=1;i<k-1;i++){idx.push(0,i+1,i,k,k+i,k+i+1)}for(let i=0;i<k;i++){let j=(i+1)%k;idx.push(i,j,k+j,i,k+j,k+i)}const mesh=new B.Mesh(n,scene), data=new B.VertexData();data.positions=verts;data.indices=idx;data.normals=[];B.VertexData.ComputeNormals(verts,idx,data.normals);data.applyToMesh(mesh);mesh.parent=ship;mesh.material=m;m.backFaceCulling=false;return mesh}
hull('central hull',[[0,5],[-1.3,2],[-1.5,-3],[0,-4],[1.5,-3],[1.3,2]],.2,1.3,steel);hull('upper armor',[[0,4],[-.8,1],[-.9,-2],[.9,-2],[.8,1]],1, .5,trim);hull('cockpit',[[0,3],[-.55,1.6],[-.45,.2],[.45,.2],[.55,1.6]],1.35,.35,blue);
for(const s of [-1,1]){hull('wing '+s,[[s*1,2],[s*4.5,-.4],[s*4.1,-3.6],[s*2.2,-2.8],[s*1,-3]],0,.65,steel);box('engine housing',s*2.3,.25,-2.4,1.2,1.1,3,dark);box('armor rail',s*2.3,.95,-2.3,.85,.25,2.4,trim);box('engine core',s*2.3,.25,-4,.8,.7,.25,blue);box('cannon',s*3.6,.45,.2,.4,.45,2.8,dark);box('muzzle',s*3.6,.45,1.7,.3,.3,.3,blue);for(let i=0;i<4;i++)box('vent',s*2.3,1.1,-1.5-i*.45,.55,.08,.15,dark);box('stripe',s*3.3,.4,-1.4,.15,.1,1.8,gold)}
const fallback=ship.getChildMeshes().slice();
const glow=new B.GlowLayer('glow',scene);glow.intensity=.55;const light=new B.PointLight('engine light',V(0,0,-4),scene);light.parent=ship;light.diffuse=C(.1,.6,1);light.intensity=4;light.range=12;
const trails=[];for(const s of [-1,1]){const p=B.MeshBuilder.CreateCylinder('exhaust',{height:3,diameterTop:.08,diameterBottom:.82,tessellation:12},scene);p.parent=ship;p.position=V(s*2.3,.25,-5.5);p.rotation.x=-Math.PI/2;p.material=blue;p.isPickable=false;
 const jet=B.MeshBuilder.CreateCylinder('exhaust filament',{height:2.1,diameterTop:.025,diameterBottom:.46,tessellation:12},scene);
 jet.parent=p;jet.position.y=-.46;jet.material=mat('plasma filament',C(.72,.93,1),0,.15,C(1.7,2,2));jet.isPickable=false;
 trails.push(p)}
// Procedural distant sky, no external art assets.
const sky=B.MeshBuilder.CreateSphere('sky',{diameter:1800,segments:24},scene);const skyMat=new B.StandardMaterial('sky material',scene);skyMat.backFaceCulling=false;skyMat.disableLighting=true;const tex=new B.DynamicTexture('starfield',{width:2048,height:1024},scene,false);const ctx=tex.getContext();ctx.fillStyle='#030712';ctx.fillRect(0,0,2048,1024);let seed=12345;function rand(){seed=(seed*1664525+1013904223)>>>0;return seed/4294967296}for(let i=0;i<40;i++){const x=rand()*2048,y=rand()*1024,r=80+rand()*240,g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,i%2?'rgba(33,75,120,.12)':'rgba(75,35,100,.10)');g.addColorStop(1,'transparent');ctx.fillStyle=g;ctx.fillRect(x-r,y-r,r*2,r*2)}for(let i=0;i<4500;i++){ctx.fillStyle=`rgba(190,220,255,${rand()*.8+.1})`;ctx.fillRect(rand()*2048,rand()*1024,rand()*1.7+.3,rand()*1.7+.3)}tex.update();skyMat.emissiveTexture=tex;sky.material=skyMat;sky.isPickable=false;sky.infiniteDistance=true;
const planet=B.MeshBuilder.CreateSphere('planet',{diameter:120,segments:48},scene);planet.position=V(135,-95,90);const pm=mat('planet',C(.13,.25,.38),0,.9);const pt=new B.DynamicTexture('planet surface',{width:1024,height:512},scene,false);const pc=pt.getContext();pc.fillStyle='#263f55';pc.fillRect(0,0,1024,512);for(let i=0;i<3500;i++){pc.fillStyle=i%2?'#45647b22':'#091c3822';pc.fillRect(rand()*1024,rand()*512,10+rand()*130,2+rand()*16)}pt.update();pm.albedoTexture=pt;planet.material=pm;planet.isPickable=false;
const marker=B.MeshBuilder.CreateTorus('destination',{diameter:3,thickness:.12,tessellation:48},scene);marker.material=blue;marker.position.y=.1;marker.isVisible=false;marker.isPickable=false;
let target=V(),speed=0,heading=0,flightHeading=0,debug=false;let halfW=1050,halfH=650;const mapW=260;let mapH=161;function destination(x,z){target=V(B.Scalar.Clamp(x,-halfW,halfW),0,B.Scalar.Clamp(z,-halfH,halfH));marker.position=target.add(V(0,.1,0));marker.isVisible=true}
// Hold-to-steer: screen coordinates are projected every frame, even when the mouse is stationary.
let flightPointer=null, cursorX=0,cursorY=0;
function flightAllowed(){return !player.dead && jumpTime<=0 && document.querySelector('#equipment').hidden;}
function cursorWorld(){const r=canvas.getBoundingClientRect();const x=(cursorX-r.left)*canvas.clientWidth/r.width,y=(cursorY-r.top)*canvas.clientHeight/r.height;const ray=scene.createPickingRay(x,y,B.Matrix.Identity(),camera);if(Math.abs(ray.direction.y)<.00001)return null;const t=-ray.origin.y/ray.direction.y;return t>0?ray.origin.add(ray.direction.scale(t)):null;}
function steer(){const p=cursorWorld();if(p)destination(p.x,p.z);}
function releaseFlight(){const id=flightPointer;flightPointer=null;if(id!==null&&canvas.hasPointerCapture(id))canvas.releasePointerCapture(id);}
canvas.addEventListener('pointerdown',e=>{if(e.button!==0||flightPointer!==null||!flightAllowed())return;cursorX=e.clientX;cursorY=e.clientY;const p=cursorWorld();if(!p||worldClick(p))return;e.preventDefault();flightPointer=e.pointerId;canvas.setPointerCapture(e.pointerId);destination(p.x,p.z);});
canvas.addEventListener('pointermove',e=>{if(e.pointerId!==flightPointer)return;if(!(e.buttons&1)){releaseFlight();return;}cursorX=e.clientX;cursorY=e.clientY;});
window.addEventListener('pointerup',e=>{if(e.pointerId!==flightPointer)return;cursorX=e.clientX;cursorY=e.clientY;if(flightAllowed())steer();releaseFlight();});
canvas.addEventListener('pointercancel',releaseFlight);canvas.addEventListener('lostpointercapture',releaseFlight);window.addEventListener('blur',releaseFlight);document.addEventListener('visibilitychange',()=>{if(document.hidden)releaseFlight();});
window.addEventListener('keydown',e=>{if(e.key==='Escape')releaseFlight();});
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom=B.Scalar.Clamp(zoom+e.deltaY*.035,24,119);resize()},{passive:false});
const map=document.querySelector('#map'),mc=map.getContext('2d');map.addEventListener('pointerdown',e=>{if(e.button!==0||!flightAllowed())return;releaseFlight();const r=map.getBoundingClientRect();const p=V(((e.clientX-r.left)/r.width*2-1)*halfW,0,(1-(e.clientY-r.top)/r.height*2)*halfH);if(!worldClick(p))destination(p.x,p.z)});function reset(){zoom=53;resize()}function toggle(){debug=!debug;document.querySelector('#stats').style.display=debug?'block':'none'}document.querySelector('#reset').onclick=reset;document.querySelector('#debug').onclick=toggle;window.addEventListener('keydown',e=>{if(e.key.toLowerCase()==='r')reset();if(e.key==='F2'){e.preventDefault();toggle()}});
function catalogShipLength(){return ({vanguard:1,spectre:.85,leviathan:1.4})[document.querySelector("#shipselect").value]||1;}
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
const distantStars=starSheet(719,144),nearStars=starSheet(503,45);
function drift(x,z){
 distantStars.style.backgroundPosition=(-x*.27)+'px '+(z*.27)+'px';
 nearStars.style.backgroundPosition=(-x*1.1)+'px '+(z*1.1)+'px';
}

let follow=V();const radarX=p=>mapW/2+p.x/halfW*mapW/2,radarY=p=>mapH/2-p.z/halfH*mapH/2;
function radar(){mc.clearRect(0,0,mapW,mapH);mc.strokeStyle='#173c48';for(let i=0;i<=10;i++){mc.beginPath();mc.moveTo(i*mapW/10,0);mc.lineTo(i*mapW/10,mapH);mc.stroke();mc.beginPath();mc.moveTo(0,i*mapH/10);mc.lineTo(mapW,i*mapH/10);mc.stroke()}const x=radarX,y=radarY;const w=zoom*engine.getAspectRatio(camera)/halfW*mapW/2,h=zoom/Math.sin(Math.atan2(100,47))/halfH*mapH/2;mc.strokeStyle='#6b9db6';mc.strokeRect(x(follow)-w,y(follow)-h,2*w,2*h);mc.fillStyle='#75e4ff';mc.beginPath();mc.arc(x(ship.position),y(ship.position),3,0,Math.PI*2);mc.fill();if(marker.isVisible){mc.strokeStyle='#d8ac65';mc.setLineDash([3,3]);mc.beginPath();mc.moveTo(x(ship.position),y(ship.position));mc.lineTo(x(target),y(target));mc.stroke();mc.setLineDash([]);mc.strokeRect(x(target)-3,y(target)-3,6,6)}}
let worldTick=()=>{},worldRadar=()=>{},worldClick=()=>false;

// External original GLB assets and sector catalog.
const catalog=await fetch('./assets/catalog.json').then(r=>r.json());
let imported=null, request=0, activeHull, exhaustDepth=4.38;
const flipButton=document.createElement('button');
flipButton.id='orientation';
document.querySelector('#fleet').after(flipButton);
function orientHull(){
 if(!imported)return;
 const flipped=localStorage.getItem('se-bow-'+activeHull.id)!=='original';
 imported.rotation.y=flipped?Math.PI:0;
 const front=activeHull.id==='vanguard'?4.09:1.8;
 exhaustDepth=flipped?front:(activeHull.id==='vanguard'?4.38:activeHull.length*4);
 for(const [i,p] of trails.entries()){
  p.position.x=(i===0?-1:1)*(flipped?2.5:2.35*activeHull.width);
  p.position.y=flipped?.68:.15;
 }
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

async function loadShip(id){const token=++request;try{const entry=catalog.ships.find(s=>s.id===id);const result=await B.SceneLoader.ImportMeshAsync('', './assets/',id+'.glb',scene);const root=result.meshes[0];if(token!==request){root.dispose(false,true);return;}if(imported)imported.dispose(false,true);imported=root;root.parent=ship;root.rotationQuaternion=null;activeHull=entry;orientHull();fallback.forEach(m=>m.setEnabled(false));document.querySelector('#shipname').textContent=entry.name;document.querySelector('#error').textContent='';}catch(e){document.querySelector('#error').textContent='GLB konnte nicht geladen werden: '+e.message;}}
document.querySelector('#shipselect').onchange=e=>loadShip(e.target.value);loadShip('vanguard');
const landmarks=[];const rockMat=mat('asteroid',C(.24,.22,.21),.05,.95);for(let i=0;i<90;i++){const rock=B.MeshBuilder.CreatePolyhedron('asteroid'+i,{type:2,size:1+rand()*4},scene);rock.position=V((rand()-.5)*450,-3-rand()*8,(rand()-.5)*450);rock.rotation=V(rand()*6,rand()*6,rand()*6);rock.material=rockMat;rock.isPickable=false;landmarks.push(rock);}
function sector(i){releaseFlight();const d=catalog.sectors[i];halfW=d.width/2;halfH=d.height/2;mapH=Math.round(mapW*d.height/d.width);map.width=mapW;map.height=mapH;document.querySelector("#mapDimensions").textContent=`${d.width.toLocaleString("de-DE")} × ${d.height.toLocaleString("de-DE")} u`;const art=true;backdrop.style.backgroundImage=art?`url("assets/backgrounds/${i===0?"orion":i===1?"crimson":"viridian"}.webp")`:"none";map.style.setProperty('--chart',backdrop.style.backgroundImage);backdrop.hidden=!art;sky.setEnabled(!art);planet.setEnabled(!art);document.querySelector('#sectorname').textContent=d.name.toUpperCase();pm.albedoColor=C(...d.color);scene.clearColor=art?new B.Color4(0,0,0,0):new B.Color4(...d.color.map(x=>x*.08),1);skyMat.emissiveColor=C(...d.color.map(x=>.45+x));planet.position=V(i===1?-130:135,-95,i===2?-100:90);for(let j=0;j<landmarks.length;j++){const r=landmarks[j];r.position.x=Math.sin(j*12.7+i*2)*(halfW-70);r.position.z=Math.cos(j*7.3+i)*(halfH-70);r.setEnabled(true);}ship.position.set(0,0,0);target=V();speed=0;marker.isVisible=false;}

// Sector simulation: independent NPC state, portal graph and targeting.
const npcTypes=[{name:'Ravager Scout',hp:1800,speed:13,color:C(.95,.18,.12),scale:.48},{name:'Corsair Hunter',hp:4200,speed:10,color:C(1,.48,.12),scale:.72},{name:'Sentinel Heavy',hp:9600,speed:6,color:C(.8,.15,.65),scale:1.05}];
const npcs=[], gates=[];let current=0,selected=null,pending=null,jumpTime=0,clock=0;
const status=document.querySelector('#worldstatus'), contacts=document.querySelector('#contacts'), jump=document.querySelector('#jump');
const ringMat=mat('portal alloy',C(.25,.36,.48),.8,.28), portalMat=mat('portal energy',C(.12,.65,1),.1,.2,C(.1,.8,1));
function makeGate(to,x,z){const root=new B.TransformNode('gate '+to,scene);root.position=V(x,0,z);for(let i=0;i<2;i++){const ring=B.MeshBuilder.CreateTorus('gate ring',{diameter:15+i*3,thickness:i?.45:1.3,tessellation:64},scene);ring.parent=root;ring.position.y=i*.4;ring.material=i?portalMat:ringMat;}for(let i=0;i<8;i++){const a=i*Math.PI/4,m=B.MeshBuilder.CreateBox('gate segment',{width:2.5,height:1.8,depth:3},scene);m.parent=root;m.position=V(Math.sin(a)*8,0,Math.cos(a)*8);m.rotation.y=a;m.material=ringMat;}const core=B.MeshBuilder.CreateDisc('gate field',{radius:6.5,tessellation:64},scene);core.parent=root;core.rotation.x=Math.PI/2;core.position.y=.2;const m=new B.StandardMaterial('field',scene);m.emissiveColor=C(.08,.55,.95);m.alpha=.22;m.backFaceCulling=false;core.material=m;gates.push({root,to,core});}
const raiders=buildRaiders(scene,npcTypes);
function spawn(i){
 const type=npcTypes[i%3],root=new B.TransformNode('npc '+i,scene);
 raiders[i%3](root);
 root.scaling.setAll(type.scale);const count=catalog.sectors[current].npcCount,cols=Math.ceil(Math.sqrt(count*halfW/halfH)),rows=Math.ceil(count/cols);const home=V(((i%cols+.5)/cols*2-1)*(halfW-100)+(rand()-.5)*60,0,((Math.floor(i/cols)+.5)/rows*2-1)*(halfH-100)+(rand()-.5)*60);if(i===0)home.set(40,0,-8);else if(i===1)home.set(-72,0,-23);else if(i===2)home.set(68,0,45);
else if(home.length()<105)home.z+=home.z<0?-110:110;
root.position.copyFrom(home);npcs.push({root,type,home,hp:type.hp,shield:Math.round(type.hp*.45),attackCD:0,phase:i*1.7,state:'PATROL',respawn:0});}
const selection=B.MeshBuilder.CreateTorus('target lock',{diameter:10,thickness:.15,tessellation:48},scene);selection.material=mat('target red',C(1,.15,.1),0,.3,C(1,.1,.05));selection.isVisible=false;
const bases=colors.map((_,i)=>station(scene,i));
function enter(i,from=-1){
 bases.forEach((base,j)=>base.setEnabled(i===j));
 follow=V();refinery?.reset(i);for(const n of npcs)n.root.dispose(false,false);for(const g of gates){g.core.material.dispose();g.root.dispose(false,false);}npcs.length=0;gates.length=0;selected=null;pending=null;jumpTime=0;current=i;sector(i);document.querySelector('#sectorselect').value=String(i);makeGate((i+1)%3,halfW-100,halfH-100);makeGate((i+2)%3,-halfW+100,-halfH+100);for(let j=0;j<catalog.sectors[i].npcCount;j++)spawn(j);if(from>=0){const g=gates.find(g=>g.to===from);ship.position.copyFrom(g.root.position.add(V(0,0,15)));target=ship.position.clone();follow=ship.position.clone();}status.textContent=docks[i];document.querySelector('#dockName').textContent=docks[i];}
function choose(n){selected=n;pending=null;}
let lastMob,clickAt=0;
canvas.addEventListener('dblclick',e=>{if(e.button===0&&flightAllowed()&&lastMob&&lastMob===selected&&selected.respawn<=0)firing=true;});
worldClick=p=>{const n=npcs.find(n=>!n.respawn&&B.Vector3.Distance(n.root.position,p)<5*n.type.scale+2);if(n){
 const now=performance.now();
 if(n!==selected)firing=false;
 choose(n);
 if(n===lastMob&&now-clickAt<450){firing=true;lastMob=null;}
 else {lastMob=n;clickAt=now;}
 return true;
}
lastMob=null;
if(B.Vector3.Distance(p,bases[current].position)<13){toggleEquipment();return true;}const g=gates.find(g=>B.Vector3.Distance(g.root.position,p)<11);if(g){pending=g;destination(g.root.position.x,g.root.position.z);return true}pending=null;return false};
function nearestGate(){return gates.find(g=>B.Vector3.Distance(g.root.position,ship.position)<13)}
function startJump(){const g=nearestGate();if(g){releaseFlight();pending=g;jumpTime=1.5;target=ship.position.clone();}else status.textContent='PORTAL AUSSER REICHWEITE';}
jump.onclick=startJump;window.addEventListener('keydown',e=>{if(e.key.toLowerCase()==='j')startJump();if(e.key==='Escape'){selected=null;pending=null;jumpTime=0;}});
worldTick=dt=>{clock+=dt;for(const n of npcs){if(n.respawn>0){n.respawn-=dt;if(n.respawn<=0){n.hp=n.type.hp;n.shield=Math.round(n.type.hp*.45);n.root.position.copyFrom(n.home);n.root.setEnabled(true)}continue}const distance=B.Vector3.Distance(n.root.position,ship.position);const leash=B.Vector3.Distance(n.root.position,n.home);const retreat=n.state==='RETURN'&&leash>3;
if(distance<34)n.pursue=clock+4;
const chase=distance<34||(clock<n.pursue&&distance<76);
n.state=retreat||leash>80||B.Vector3.Distance(ship.position,bases[current].position)<16&&leash>24?'RETURN':
 B.Vector3.Distance(ship.position,bases[current].position)>=16&&chase?'TRACKING':n.state==='TRACKING'?'RETURN':'PATROL';const goal=n.state==='TRACKING'?ship.position:n.state==='RETURN'?n.home:n.home.add(V(Math.sin(clock*.16+n.phase)*(n.phase===0?6:22),0,Math.cos(clock*.16+n.phase)*(n.phase===0?6:22)));const d=goal.subtract(n.root.position),len=d.length();if(len>(n.state==='TRACKING'?12:1)){n.root.position.addInPlace(d.scale(Math.min(len,n.type.speed*dt)/len));const a=Math.atan2(d.x,d.z),diff=Math.atan2(Math.sin(a-n.root.rotation.y),Math.cos(a-n.root.rotation.y));n.root.rotation.y+=diff*Math.min(1,dt*5)}}for(const g of gates){g.core.scaling.setAll(1+.05*Math.sin(clock*3));}if(pending&&jumpTime===0&&nearestGate()===pending)startJump();if(jumpTime>0){jumpTime-=dt;status.textContent='JUMP DRIVE '+Math.max(0,jumpTime).toFixed(1)+'s';if(jumpTime<=0&&pending){const to=pending.to;enter(to,current);}}else if(nearestGate())status.textContent='PORTAL BEREIT [J]';jump.disabled=!nearestGate()||jumpTime>0;selection.isVisible=!!selected;if(selected){selection.position.copyFrom(selected.root.position);selection.position.y=.2;selection.scaling.setAll(selected.type.scale);contacts.textContent=selected.type.name+' | '+selected.state+' | HP '+selected.hp+' / '+selected.type.hp+' | '+B.Vector3.Distance(selected.root.position,ship.position).toFixed(0)+' u';}else contacts.textContent=npcs.length+' NPC-KONTAKTE · Kein Ziel';};
worldRadar=()=>{const x=radarX,y=radarY;
mc.strokeStyle=colors[current];mc.strokeRect(x(bases[current].position)-4,y(bases[current].position)-4,8,8);for(const n of npcs){if(n.respawn>0)continue;mc.fillStyle=n===selected?'#fff':'#ef735e';mc.fillRect(x(n.root.position)-2,y(n.root.position)-2,4,4)}for(const g of gates){mc.strokeStyle='#55e8ff';mc.lineWidth=2;mc.beginPath();mc.arc(x(g.root.position),y(g.root.position),5,0,Math.PI*2);mc.stroke();mc.lineWidth=1;}};
document.querySelector('#sectorselect').disabled=true;enter(fleet.home);

// Combat simulation. Local authoritative state for this prototype.
const $=id=>document.getElementById(id);
const player={hp:12000,maxHP:12000,shield:8000,maxShield:8000,credits:0,xp:0,ammo:2500,rockets:80,dead:false,lastHit:0};
let firing=false,laserCD=0,rocketCD=0,repairCD=0,combatClock=0,lastSector=current;
const effects=[],projectiles=[],floaters=[];
const laserMat=mat('laser pulse',C(.2,.8,1),0,.2,C(.3,1,1));const enemyMat=mat('enemy pulse',C(1,.12,.08),0,.2,C(1,.12,.04));const rocketMat=mat('rocket exhaust',C(1,.5,.1),0,.2,C(1,.5,.1));
function log(s){$('combatlog').textContent=s;}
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
function beam(a,b,m){
 const ray=b.subtract(a), distance=ray.length();
 if(distance<.01)return;
 flashAt(a,m,4.2,.115);
 const length=Math.min(8,distance*.50), fraction=length/(2*distance);
 const mesh=B.MeshBuilder.CreateSphere('plasma bolt',{diameter:1,segments:6},scene);
 mesh.position.copyFrom(a);mesh.lookAt(b);mesh.scaling.set(.46,.46,length);
 mesh.material=m;mesh.isPickable=false;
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
 flashAt(pos,rocketMat,24,.46);
 flashAt(pos,arcCore,12,.19);
 const ring=B.MeshBuilder.CreateTorus('blast',{diameter:2,thickness:.14,tessellation:40},scene);
 ring.position.copyFrom(pos);ring.material=rocketMat;ring.isPickable=false;
 effects.push({mesh:ring,life:.43,shock:true});
 for(let i=0;i<24;i++){const mesh=B.MeshBuilder.CreateSphere('debris',{diameter:.35+rand()*.5,segments:5},scene);mesh.position=pos.clone();mesh.material=rocketMat;mesh.isPickable=false;effects.push({mesh,life:.35+rand()*.45,velocity:V((rand()-.5)*24,rand()*8,(rand()-.5)*24)});}}
function hitNPC(n,amount){if(n.respawn>0)return;n.pursue=clock+4;const absorbed=Math.min(n.shield,Math.round(amount*.8));n.shield-=absorbed;n.hp=Math.max(0,n.hp-(amount-absorbed));floatDamage(n.root.position,amount);if(n.hp===0){burst(n.root.position);refinery.drop(n.root.position,refinery.loot());n.root.setEnabled(false);n.respawn=12;player.credits+=Math.round(n.type.hp*.6);player.xp+=Math.round(n.type.hp*.2);log(n.type.name+' zerstört · Belohnung erhalten');if(selected===n){selected=null;firing=false;}}}
function hitPlayer(amount){if(player.dead)return;const absorbed=Math.min(player.shield,Math.round(amount*equipmentStats.absorb));player.shield-=absorbed;player.hp=Math.max(0,player.hp-amount+absorbed);player.lastHit=combatClock;floatDamage(ship.position,amount,true);if(!player.hp){player.dead=true;releaseFlight();firing=false;pending=null;jumpTime=0;target=ship.position.clone();burst(ship.position);ship.setEnabled(false);$('death').hidden=false;}}
function validTarget(){return selected&&selected.respawn<=0&&B.Vector3.Distance(ship.position,selected.root.position)<=52&&!player.dead;}
function fireRocket(){if(!validTarget()||rocketCD>0||player.rockets<=0)return;player.rockets--;rocketCD=2.5;const mesh=B.MeshBuilder.CreateSphere('missile',{diameter:.7,segments:8},scene);mesh.position=ship.position.add(V(0,1,0));mesh.material=rocketMat;mesh.isPickable=false;projectiles.push({mesh,n:selected,life:4});log('Rakete gestartet');}
function toggleLaser(){if(player.dead)return;if(!selected){log('Zuerst Gegner auswählen');return;}firing=!firing;}
function repair(){if(player.dead||repairCD>0||(player.lastHit>0&&combatClock-player.lastHit<5&&$('equipment').hidden)||firing){log('Reparatur nur außerhalb des Kampfes');return;}player.hp=Math.min(player.maxHP,player.hp+3000);repairCD=12;log('Hülle repariert');}
$('laser').onclick=toggleLaser;$('rocket').onclick=fireRocket;$('repair').onclick=repair;
$('revive').onclick=()=>{player.hp=player.maxHP;player.shield=player.maxShield;player.dead=false;ship.setEnabled(true);enter(fleet.home);$('death').hidden=true;player.lastHit=combatClock;};
window.addEventListener('keydown',e=>{if(e.repeat||e.target.tagName==='SELECT')return;if(e.key==='1'||e.code==='Space'){e.preventDefault();toggleLaser();}if(e.key==='2')fireRocket();if(e.key==='3')repair();if(e.key==='Escape')firing=false;});
const advancedPulses=['#ff7737','#57ffd1','#ab66ff'].map((hex,i)=>{
 const tint=B.Color3.FromHexString(hex);
 return mat('advanced pulse '+i,tint,0,.2,tint.scale(1.7));
});
const baseTick=worldTick;worldTick=dt=>{combatClock+=dt;laserCD=Math.max(0,laserCD-dt);rocketCD=Math.max(0,rocketCD-dt);repairCD=Math.max(0,repairCD-dt);if(!player.dead)baseTick(dt);if(lastSector!==current){lastSector=current;firing=false;for(const p of projectiles)p.mesh.dispose();projectiles.length=0;}if(!selected)firing=false;if(firing&&validTarget()&&laserCD===0&&player.ammo>0){player.ammo--;laserCD=.65;laserSound();const n=selected;for(const side of [-1,1]){const a=B.Vector3.TransformCoordinates(V(...(document.querySelector("#shipselect").value==="vanguard"?[side*2.5,.68,4.09]:[side*2.5,.7,1.8])),ship.computeWorldMatrix(true));beam(a,n.root.position.add(V(0,.6,0)),advancedPulses[loadout.lasers[side<0?0:1]-3]||laserMat);}hitNPC(n,equipmentStats.damage+Math.floor(rand()*100));}if(!player.ammo)firing=false;
if(!player.dead){for(const n of npcs){if(n.respawn>0)continue;n.attackCD=Math.max(0,n.attackCD-dt);if(n.state==='TRACKING'&&B.Vector3.Distance(n.root.position,ship.position)<30&&n.attackCD===0){n.attackCD=1.6+rand()*.7;beam(n.root.position.add(V(0,.6,0)),ship.position.add(V(0,.7,0)),enemyMat);hitPlayer(Math.round(n.type.hp*.065));}}if(combatClock-player.lastHit>5)player.shield=Math.min(player.maxShield,player.shield+dt*320);}
for(let i=projectiles.length-1;i>=0;i--){const p=projectiles[i];p.life-=dt;const d=p.n.root.position.subtract(p.mesh.position),len=d.length();if(p.life<=0||p.n.respawn>0||player.dead||!npcs.includes(p.n)){p.mesh.dispose();projectiles.splice(i,1);continue;}if(len<2){burst(p.mesh.position);hitNPC(p.n,1150);p.mesh.dispose();projectiles.splice(i,1);}else p.mesh.position.addInPlace(d.scale(Math.min(len,dt*70)/len));}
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
$('hptext').textContent=Math.ceil(player.hp)+' / '+player.maxHP;$('shieldtext').textContent=Math.ceil(player.shield)+' / '+player.maxShield;$('hpbar').style.width=100*player.hp/player.maxHP+'%';$('shieldbar').style.width=100*player.shield/player.maxShield+'%';$('economy').textContent=`CREDITS ${player.credits}  ·  XP ${player.xp}  ·  LASER ${player.ammo}  ·  RAKETEN ${player.rockets}`;$('targetstats').textContent=selected?`ZIEL: ${selected.type.name} | HP ${selected.hp} | SCHILD ${selected.shield} | ${validTarget()?'IN REICHWEITE':'AUSSER REICHWEITE'}`:'KEIN ZIEL';$('laser').classList.toggle('active',firing);$('rocket').disabled=!validTarget()||rocketCD>0||!player.rockets;$('rocket').textContent=rocketCD>0?'RAKETE '+rocketCD.toFixed(1)+'s':'RAKETE [2]';$('repair').disabled=player.dead||repairCD>0||(player.lastHit>0&&combatClock-player.lastHit<5&&$('equipment').hidden)||firing;};
// Equipment and drone wing: separate state, shared combat damage pipeline.
let loadout={lasers:[0,0],shields:[0,0],drones:4,formation:0};
let equipmentStats=calculate(loadout), droneCD=0;
const drones=[];
const droneArmor=mat('drone armor',C(.24,.32,.4),.7,.3), droneCore=mat('drone core',C(.05,.6,.8),.2,.25,C(.1,.8,1));
function rebuildDrones(){for(const d of drones)d.dispose();drones.length=0;for(let i=0;i<loadout.drones;i++){const root=new B.TransformNode('escort-'+i,scene);root.parent=ship;function part(name,w,h,d,x,y,z,m){const mesh=B.MeshBuilder.CreateBox(name,{width:w,height:h,depth:d},scene);mesh.parent=root;mesh.position=V(x,y,z);mesh.material=m;mesh.isPickable=false;return mesh;}const body=B.MeshBuilder.CreatePolyhedron('drone hull',{type:1,size:1.15},scene);body.parent=root;body.scaling=V(.85,.45,1.5);body.material=droneArmor;body.isPickable=false;for(const side of [-1,1]){const wing=part('armor fin',.48,.24,1.7,side*.8,0,-.2,steel);wing.rotation.y=side*.28;part('ion drive',.34,.3,.45,side*.65,0,-1.15,droneCore);part('weapon',.16,.2,.9,side*.8,.12,.65,dark);}part('sensor',.4,.15,.55,0,.4,.4,droneCore);drones.push(root);}}
function previewLoadout(){return {lasers:[+$('laserSlot0').value,+$('laserSlot1').value],shields:[+$('shieldSlot0').value,+$('shieldSlot1').value],drones:+$('droneCount').value,formation:$('formation').selectedIndex};}
for(const type of ['laser','shield'])for(let i=0;i<2;i++){const label=document.createElement('label');label.textContent=(type==='laser'?'Laser ':'Schild ')+(i+1);const select=document.createElement('select');select.id=type+'Slot'+i;items[type].forEach((item,j)=>select.add(new Option(item.name+' · '+(item.damage||item.capacity),j)));label.append(select);$('slots').append(label);}
$('droneCount').value='4';function preview(){const s=calculate(previewLoadout());$('eqStats').textContent=`LASER ${s.damage} + DROHNEN ${Math.round(s.droneDamage)} / SCHILD ${s.shield} / ABSORPTION ${Math.round(s.absorb*100)}%`;}
$('equipment').addEventListener('change',()=>{preview();renderInventory()});function toggleEquipment(){
 if(player.dead||paused()||jumpTime>0)return;
 releaseFlight();firing=false;target=ship.position.clone();marker.isVisible=false;
 $('eqMessage').textContent='';drawShop();$('equipment').hidden=!$('equipment').hidden;if(!$('equipment').hidden){syncSlots();renderInventory();inspectHull();}preview();}$('equipToggle').onclick=toggleEquipment;$('equipClose').onclick=toggleEquipment;window.addEventListener('keydown',e=>{if(e.key.toLowerCase()==='e'&&!e.repeat&&e.target.tagName!=='SELECT')toggleEquipment();});
$('equipApply').onclick=()=>{if(!valid(previewLoadout())){$('eqMessage').textContent='Nicht genügend Gegenstände im Inventar.';return;}if(player.dead||firing||(player.lastHit>0&&combatClock-player.lastHit<5&&$('equipment').hidden)){$('eqMessage').textContent='Nur außerhalb des Kampfes verfügbar.';return;}const ratio=player.shield/player.maxShield;loadout=previewLoadout();equipmentStats=calculate(loadout);player.maxShield=equipmentStats.shield;player.shield=Math.min(player.maxShield,ratio*player.maxShield);rebuildDrones();$('eqMessage').textContent='Konfiguration aktiv.';persist();renderInventory();inspectHull();};
rebuildDrones();preview();const combatTick=worldTick;worldTick=dt=>{combatTick(dt);droneCD=Math.max(0,droneCD-dt);for(let i=0;i<drones.length;i++){const d=drones[i],a=i*Math.PI*2/drones.length+combatClock*.25,r=8*catalogShipLength();let goal;if(loadout.formation===0)goal=V(Math.cos(a)*r,.6,Math.sin(a)*r);else if(loadout.formation===1)goal=V((i%2?1:-1)*(4+Math.floor(i/2)*2.5),.6,-4-Math.floor(i/2)*3);else goal=V((i%2?1:-1)*(r+2),.6,(Math.floor(i/2)-(drones.length/2-1)/2)*3);goal.z-=speed*.18;goal.y+=.36*Math.sin(combatClock*2+i);d.position=B.Vector3.Lerp(d.position,goal,Math.min(1,dt*(speed>2?3:5)));d.rotation.y=0;}if(firing&&validTarget()&&player.ammo>0&&droneCD===0&&drones.length){droneCD=.9;const n=selected;for(const d of drones){d.computeWorldMatrix(true);beam(d.getAbsolutePosition(),n.root.position.add(V(0,.6,0)),laserMat);}hitNPC(n,Math.round(equipmentStats.droneDamage));} };
// Hangar: finite inventory, drag/drop, fleet selection and local persistence.
const stored=read();
for(const t of ['laser','shield'])for(let j=1;j<stock[t].length;j++){
 const owned=stored.stock?.[t]?.[j];
 if(Number.isInteger(owned)&&owned>=stock[t][j]&&owned<=2)stock[t][j]=owned;
}
if(!stored.dockGrant)player.credits=1200;
const drawShop=market(player,stock,items,persist,renderInventory,()=>refinery.cargo,()=>refinery.draw());
refinery=salvage(scene,ship,player,stored,persist,drawShop,current);
const tabs=[...document.querySelectorAll('[data-tab]')];
for(const tab of tabs)tab.onclick=()=>{
 for(const t of tabs){
  $(t.dataset.tab).hidden=t!==tab;
  t.setAttribute('aria-pressed',String(t===tab));
 }
 if(tab.dataset.tab==='berth')inspectHull();
 $('eqMessage').textContent='';
};
function syncSlots(){for(const t of ['laser','shield'])loadout[t+'s'].forEach((v,i)=>{$(t+'Slot'+i).value=String(v)});$('droneCount').value=String(loadout.drones);$('formation').selectedIndex=loadout.formation;}
function persist(){const ok=save({cargo:refinery.cargo,stock,dockGrant:true,loadout,ship:$('shipselect').value,credits:player.credits,xp:player.xp,ammo:player.ammo,rockets:player.rockets});$('saveStatus').textContent=ok?'● LOKAL GESPEICHERT':'Speicherung nicht verfügbar';}
function renderInventory(){for(const type of ['laser','shield'])for(let slot=0;slot<2;slot++){
 const input=$(type+'Slot'+slot);
 let previewImage=input.parentElement.querySelector('img');
 if(!previewImage){
  previewImage=new Image();previewImage.alt='';input.parentElement.prepend(previewImage);
 }
 const index=input.selectedIndex;previewImage.src='assets/'+type+index+'.png';
 const options=input.options;for(let i=0;i<options.length;i++)options[i].disabled=stock[type][i]===0;
}const draft=previewLoadout(),panel=$('inventory');panel.replaceChildren();for(const t of ['laser','shield'])items[t].forEach((item,i)=>{const free=stock[t][i]-draft[t+'s'].filter(x=>x===i).length;const card=document.createElement('button');card.className='inventoryItem';card.draggable=free>0;const title=document.createElement('strong');title.textContent=item.name;
const detail=document.createElement('span');detail.textContent=(item.damage?item.damage+' Schaden':item.capacity+' Schild')+' · '+free+'/'+stock[t][i]+' frei';
card.append(title,detail);const pic=new Image();pic.src='assets/'+t+i+'.png';pic.alt='';pic.draggable=false;card.prepend(pic);card.disabled=free<=0;card.addEventListener('dragstart',e=>e.dataTransfer.setData('text/plain',JSON.stringify({t,i})));card.onclick=()=>{const slot=draft[t+'s'].findIndex(x=>x!==i);if(slot>=0){$(t+'Slot'+slot).value=String(i);preview();renderInventory();}};panel.append(card);});}
for(const t of ['laser','shield'])for(let i=0;i<2;i++){const slot=$(t+'Slot'+i);slot.parentElement.addEventListener('dragover',e=>e.preventDefault());slot.parentElement.addEventListener('drop',e=>{e.preventDefault();try{const d=JSON.parse(e.dataTransfer.getData('text/plain'));if(d.t!==t||!Number.isInteger(d.i)||d.i<0||d.i>=items[t].length)return;const old=slot.value;slot.value=String(d.i);if(!valid(previewLoadout()))slot.value=old;preview();renderInventory();}catch{}});}
if(valid(stored.loadout)){loadout=stored.loadout;equipmentStats=calculate(loadout);player.maxShield=equipmentStats.shield;player.shield=player.maxShield;rebuildDrones();}
for(const k of ['credits','xp','ammo','rockets'])if(Number.isSafeInteger(stored[k])&&stored[k]>=0)player[k]=stored[k]+(k==='credits'&&!stored.dockGrant?1200:0);
const ships=['vanguard','spectre','leviathan'];function chooseShip(id){if(player.dead||firing||(player.lastHit>0&&combatClock-player.lastHit<5&&$('equipment').hidden)){$('eqMessage').textContent='Schiffswechsel nur außerhalb des Kampfes.';return;} $('shipselect').value=id;loadShip(id);persist();renderFleet();}
$('manageRack').onclick=()=>document.querySelector('[data-tab="fitting"]').click();
function inspectHull(){
 const rack=$('installedModules');rack.replaceChildren();
 for(const type of ['laser','shield'])for(const [slot,index] of loadout[type+'s'].entries()){
  const row=document.createElement('div'),image=new Image(),label=document.createElement('span');
  image.src='assets/'+type+index+'.png';image.alt='';
  label.textContent=items[type][index].name;
  const code=document.createElement('small');code.textContent=(type==='laser'?'EMITTER ':'SCHILD ')+(slot+1);label.prepend(code);
  row.append(image,label);rack.append(row);
 }
 const id=$('shipselect').value;
 $('inspectionHull').src='assets/bay-'+id+'.jpg';
 $('installedHp').textContent=Math.ceil(player.hp).toLocaleString('de-DE')+' / '+player.maxHP.toLocaleString('de-DE');
 $('installedFormation').textContent=$('formation').options[loadout.formation].textContent;
 $('installedCargo').textContent=refinery.cargo.reduce((sum,n)=>sum+n,0)+' / 40';
 $('inspectionName').textContent=catalog.ships.find(h=>h.id===id).name.split(' //')[0];
 $('installedLaser').textContent=equipmentStats.damage.toLocaleString('de-DE');
 $('installedShield').textContent=equipmentStats.shield.toLocaleString('de-DE');
 $('installedWing').textContent=loadout.drones;
}
function renderFleet(){$('fleet').replaceChildren();for(const id of ships){const b=document.createElement('button');b.innerHTML='<img alt="" src="assets/'+id+'.png">'+id.toUpperCase()+($('shipselect').value===id?' · AKTIV':'');b.className='fleetItem';b.setAttribute('aria-pressed',String($('shipselect').value===id));b.onclick=()=>chooseShip(id);$('fleet').append(b);}inspectHull();}
if(ships.includes(stored.ship)){$('shipselect').value=stored.ship;loadShip(stored.ship);}
$('shipselect').disabled=true;syncSlots();renderInventory();renderFleet();preview();persist();setInterval(persist,3000);window.addEventListener('pagehide',persist);
// Screen-space contact telemetry; no picking or input interception.
const labelLayer=document.createElement('div');labelLayer.id='contactLabels';document.body.append(labelLayer);const labelPool=new Map();const ownBars=document.createElement('div');
ownBars.className='world-label pilot-bars';
ownBars.innerHTML='<div class="world-hp"><i></i></div><div class="world-shield"><i></i></div>';
labelLayer.append(ownBars);
const ownLabel=document.createElement('div');ownLabel.className='world-label own';labelLayer.append(ownLabel);
function placeLabel(el,pos){const p=B.Vector3.Project(pos,B.Matrix.Identity(),scene.getTransformMatrix(),camera.viewport.toGlobal(engine.getRenderWidth(),engine.getRenderHeight()));const x=p.x/engine.getRenderWidth()*canvas.clientWidth,y=p.y/engine.getRenderHeight()*canvas.clientHeight;el.hidden=p.z<0||p.z>1||x<0||x>canvas.clientWidth||y<0||y>canvas.clientHeight;el.style.transform=`translate(${x}px,${y}px) translate(-50%,-100%)`;}
scene.onAfterRenderObservable.add(()=>{for(const [n,el] of labelPool)if(!npcs.includes(n)){el.remove();labelPool.delete(n)}for(const n of npcs){let el=labelPool.get(n);if(!el){el=document.createElement('div');el.className='world-label';el.innerHTML='<div class="world-hp"><i></i></div><div class="world-shield"><i></i></div><span></span>';el.lastChild.textContent=n.type.name;labelLayer.append(el);labelPool.set(n,el)}if(n.respawn>0){el.hidden=true;continue}placeLabel(el,n.root.position.add(V(0,0,6*n.type.scale)));el.classList.toggle('selected',n===selected);el.children[0].firstChild.style.width=100*n.hp/n.type.hp+'%';el.children[1].firstChild.style.width=100*n.shield/Math.round(n.type.hp*.45)+'%'}placeLabel(ownBars,ship.position.add(V(0,0,7.3)));
ownBars.children[0].firstChild.style.width=100*player.hp/player.maxHP+'%';
ownBars.children[1].firstChild.style.width=100*player.shield/player.maxShield+'%';
if(player.dead)ownBars.hidden=true;
ownLabel.textContent="Lv. " +rank(player.xp).level+" · "+fleet.name+" / "+$('shipname').textContent;placeLabel(ownLabel,ship.position.add(V(0,0,-10)));if(player.dead)ownLabel.hidden=true;});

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
 equipmentStats=calculate(loadout);
 player.maxShield=equipmentStats.shield;
 player.shield=Math.round(player.maxShield*ratio);
 const tint=B.Color3.FromHexString(fleet.color);
 field.emissiveColor=tint;
 laserMat.emissiveColor=blue.emissiveColor=tint.scale(1.6);
 preview();
}
window.addEventListener('keydown',e=>{
 if(!$('equipment').hidden){
  e.stopImmediatePropagation();
  if(!e.repeat&&(e.key==='Escape'||e.key.toLowerCase()==='e'&&e.target.tagName!=='SELECT'))toggleEquipment();
 }
},true);
refreshFleet();
bindFleet(()=>{
 if(player.dead||!$('equipment').hidden)return false;
 firing=false;
 releaseFlight();return true;
},()=>{
 for(const p of projectiles)p.mesh.dispose();
 projectiles.length=0;enter(fleet.home);refreshFleet();
});
engine.runRenderLoop(()=>{
 if(paused()||!$('equipment').hidden){updateThrust(0,.05,true);return;}
 field.alpha=player.lastHit>0&&player.shield>0?Math.max(0,.38-(combatClock-player.lastHit)):0;
 bubble.isVisible=field.alpha>0;
const dt=Math.min(engine.getDeltaTime()/1000,.05);if(flightPointer!==null){if(flightAllowed())steer();else releaseFlight();}
const delta=target.subtract(ship.position),dist=delta.length();if(dist>.12){flightHeading=Math.atan2(delta.x,delta.z);const desiredSpeed=Math.min(fleet.speed,Math.sqrt(2*35*dist));speed+=B.Scalar.Clamp(desiredSpeed-speed,-55*dt,35*dt);ship.position.addInPlace(delta.scale(Math.min(dist,speed*dt)/dist));}else{speed=0;marker.isVisible=false}const aim=(!player.dead&&selected&&selected.respawn<=0&&npcs.includes(selected)&&(firing||projectiles.some(p=>p.n===selected)))?selected.root.position.subtract(ship.position):null;const desired=aim&&aim.lengthSquared()>.0001?Math.atan2(aim.x,aim.z):flightHeading;const turn=Math.atan2(Math.sin(desired-heading),Math.cos(desired-heading));heading+=turn*(1-Math.exp(-(aim?22:12)*dt));ship.rotation.y=heading;for(const p of trails){p.scaling.y=.25+speed/fleet.speed*1.65+Math.sin(performance.now()*.025)*.07;p.position.z=-exhaustDepth-1.5*p.scaling.y}light.intensity=1+speed/8;follow=B.Vector3.Lerp(follow,ship.position,1-Math.exp(-9*dt));camera.position=follow.add(V(0,100,-47));camera.setTarget(follow);backdrop.style.transform=`translate(${-follow.x/halfW*window.innerWidth*.025}px,${follow.z/halfH*window.innerHeight*.025}px) scale(1.06)`;drift(follow.x,follow.z);worldTick(dt);if(!player.dead)refinery.tick(dt);updateThrust(speed,dt,player.dead);scene.render();radar();worldRadar();document.querySelector("#flightSpeed").textContent=String(Math.round(speed)).padStart(3,"0");document.querySelector("#speedFill").style.width=Math.min(100,speed/fleet.speed*100)+"%";if(debug)document.querySelector('#stats').textContent=`FPS     ${engine.getFps().toFixed(0)}\nX       ${ship.position.x.toFixed(2)}\nZ       ${ship.position.z.toFixed(2)}\nSPEED   ${speed.toFixed(1)} u/s\nHEADING ${((heading*180/Math.PI)%360+360)%360|0}°\nMESHES  ${scene.getActiveMeshes().length}`});
