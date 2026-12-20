// Run from the repository root with Node 24. Uses Babylon's real simulation
// and glTF importer, plus a minimal DOM adapter in place of a GPU/browser.
const fs=require('node:fs'),assert=require('node:assert/strict');
const B=global.BABYLON=require('../vendor/babylon.js');
const loader=fs.readFileSync('vendor/loaders.js','utf8');
new Function('module','exports','require',loader)({exports:{}},{},()=>B);
const engine=global.testEngine=new B.NullEngine({renderWidth:1440,renderHeight:900});
engine.runRenderLoop=fn=>global.frame=fn;engine.getDeltaTime=()=>40;
const getModel=B.SceneLoader.ImportMeshAsync.bind(B.SceneLoader);
const models=[];
B.SceneLoader.ImportMeshAsync=(names,path,file,scene)=>{
 const data='data:model/gltf-binary;base64,'+fs.readFileSync(path+file.split('?')[0]).toString('base64');
 const task=getModel(names,'',data,scene,undefined,'.glb');
 models.push(task);return task;
};
const ctx=new Proxy({getImageData:(x,y,w,h)=>({data:new Uint8ClampedArray(w*h*4)}),createRadialGradient:()=>({addColorStop(){}})}, {get:(t,k)=>t[k]||(()=>{})});
const elements=new Map();
class Elem {
 constructor(){this.style={setProperty(){}};this.dataset={};this.children=[];this.classList={add(){},remove(){},toggle(){},contains(){return false}};this.clientWidth=1440;this.clientHeight=900;this.hidden=false;this.textContent=''}
 set id(i){elements.set(i,this);this._id=i}
 get id(){return this._id}
 getContext(){return ctx}
 set innerHTML(html){
  this.html=html;this.children=[];
  for(const [,id] of html.matchAll(/ id="(\w+)"/g)){const el=new Elem();el.id=id}
  if(html.includes('world-hp'))this.append(...[1,2,3].map(()=>{const e=new Elem();e.firstChild=new Elem();return e}));
 }
 get innerHTML(){return this.html}
 append(...nodes){this.children.push(...nodes);this.lastChild=nodes.at(-1)}
 querySelector(k){if(k==='.berthView'||k==='.preview')return null;if(k==='section')return new Elem();return $(k.slice(1))}
 querySelectorAll(){return [new Elem(),new Elem()]}
 setAttribute(){} addEventListener(k,f){(this.events??={})[k]=f}
 getBoundingClientRect(){return {left:0,top:0,width:1440,height:900}} before(){} remove(){} blur(){} animate(){}
 toDataURL(){return ''} closest(){return this}
 showModal(){this.open=true}close(){this.open=false}click(){this.onclick?.()}
}
function $(id){if(!elements.has(id))throw Error('Missing element '+id);return elements.get(id)}
const fresh=process.argv.includes('--test-flight');
if(fresh)global.location={search:'?pilot=test-0917'};
const body=new Elem();
body.innerHTML=fs.readFileSync('index.html','utf8');
$('equipment').hidden=true;
const classes={ship:new Elem(),radar:new Elem(),actions:new Elem()};
const played=new Set();
const memory=new Map();
if(fresh||process.argv.includes('--legacy')){
 memory.set('space-engine-v06',JSON.stringify({ship:'vanguard',repairTier:3,dockGrant:true,credits:4205,xp:784,cargo:[2,3,4],loadout:{lasers:[0,1],shields:[0,0],drones:4,formation:1}}));
 memory.set('se-fleet','2');
}
Object.assign(global,{window:global,document:{body,documentElement:new Elem(),createElement:()=>new Elem(),getElementById:$,querySelector:k=>k.startsWith('.')?classes[k.slice(1)]:$(k.slice(1)),addEventListener(){}},
 innerHeight:900,innerWidth:1440,addEventListener(){},setInterval(){},
 localStorage:{getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,String(v))},
 Audio:class{constructor(src){this.src=src}play(){assert(fs.existsSync(this.src));played.add(this.src.pathname.split("/").pop());return Promise.resolve()}}, Image:class{set src(key){assert(fs.existsSync(key.split('?')[0]),key);queueMicrotask(()=>this.onload?.())}},
 fetch:async path=>({json:()=>JSON.parse(fs.readFileSync(path.split('?')[0]))})});
const base=require('node:url').pathToFileURL(process.cwd()+'/').href;
const source=fs.readFileSync('main.js','utf8').replaceAll("from './","from '"+base)
 .replace('new B.Engine(canvas,true,{alpha:true,stencil:true},true)','globalThis.testEngine')
 +'\nexport {selected,glow,imported,enter,scene,player,npcs,toggleEquipment,show,refinery,choose,toggleLaser,fireRocket,ship,current,route,pending,worldTick,gates,projectiles,worldClick,screen,boost,boostLeft,speed,destination,fireLasers,laserCD,stopMining,hitPlayer,repair,repairTick,loadout,stock};';
async function run(){
 const app=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
 const {player:p,refinery:r,show}=app;
 await Promise.all(models);
 assert.equal($('error').textContent,'');
 if(fresh){
  assert.equal(p.ship,'kestrel');assert.equal(p.xp,0);assert.equal(p.credits,0);
  assert.deepEqual(p.loadout.lasers,[0,-1]);assert.equal(p.loadout.drones,0);assert.equal(p.ammo,500);
  assert.equal(r.total(),0);assert(p.bank.every(v=>v===0));assert(p.owned.length===1);
  assert.equal(JSON.parse(memory.get('space-engine-v06')).credits,4205);
  assert.equal(JSON.parse(memory.get('space-engine-test-0917')).credits,0);
  assert($('alliance').open);assert.equal(memory.get('se-fleet'),'2');
  console.log('PASS isolated test flight and untouched prior save');return;
 }
 const cockpit=app.imported.getChildMeshes().find(m=>['Canopy','Glass'].includes(m.material?.name));
 cockpit.computeWorldMatrix(true);
 assert.ok(cockpit.getBoundingInfo().boundingBox.centerWorld.z>0,'cockpit points forward');
 if(process.argv.includes('--legacy')){
  assert.equal(p.repairTier,7);assert.equal(p.ship,'vanguard');assert.equal(p.credits,4205);assert.equal(p.loadout.drones,4);assert.equal(p.stats.shield,200);assert.equal(r.total(),9);
  assert.equal(app.current,2);frame();console.log('PASS legacy load');return;
 }
 assert.ok(app.scene.meshes.find(m=>m.parent?.name==='D-09'&&m.material?.name==='dock'&&m.isVisible));assert.equal(p.ship,'kestrel');assert.equal(p.stats.damage,15);assert.equal(p.credits,100);
 assert.equal(r.depositCount,54);
 assert.equal(app.npcs[1].type.hp,app.npcs[0].type.hp);
 assert(app.npcs[2].type.hp>app.npcs[1].type.hp);
 assert(app.ship.getChildMeshes().some(m=>m.name==='laser-0'));
 const modal=$('alliance');assert.ok(modal.open);
 assert.equal($('joinWorld').dataset.join,1);
 modal.onclick({target:{closest:q=>q==='[data-world]'?{dataset:{world:'2'}}:null}});
 assert.match($('command').textContent,/Venus/);
 assert.equal($('joinWorld').dataset.join,2);
 modal.onclick({target:{closest:()=>({dataset:{join:'1'}})}});
 assert.equal(p.maxShield,115);
 frame();
 const point=(x,z)=>new B.Vector3(x,0,z);
 const {oreField,blocks,dockPoint,onRadar}=require('../space.js');
 const {galaxy:sectors,course,required}=require('../galaxy.js');
 assert.equal(sectors.length,25);
 const nearby=app.npcs.filter(n=>onRadar(n,app.ship.position));
 assert(nearby.length>0&&nearby.length<=3);
 assert($('economy').children.slice(0,7).every(s=>s.hidden));
 const sites=oreField(0,sectors[0],sectors[0].ores);
 const [x,z]=sites.find(([x,z,i])=>i===0&&Math.hypot(x,z)<200);
 const at=point(x,z),near=point(x+1,z);
 for(const [i,s] of sectors.entries()){
  const field=oreField(i,s,s.ores);
  assert(field.length>=54&&field.every(t=>t[2]!==3&&s.ores.includes(t[2])));
  if(i<3)assert(field.every(t=>t[2]===0));
  for(const n of s.links)assert(sectors[n].links.includes(i));
  for(let home=0;home<3;home++){
   const level=required(home,i);
   assert(course(home,i,home,level));
   if(level>1)assert.equal(course(home,i,home,level-1),null);
  }
  assert(field.every(([x,z])=>blocks({x,z},dockPoint,s)>1));
  const n={respawn:0,root:{position:point(190,0)}};
  assert(onRadar(n,point(0,0),s));n.root.position.z=2;
  assert(!onRadar(n,point(0,0),s));
  assert(onRadar(n,point(190,2),s));
  n.respawn=1;assert(!onRadar(n,point(190,2),s));
  n.respawn=0;n.root.position=point(135,135);assert(!onRadar(n,point(0,0),s));
 }
 assert(app.npcs.every(n=>blocks(n.home,dockPoint,sectors[0])>1.24));
 assert(!r.pick(point(20,17)));
 const {values,buyPrices}=require("../salvage.js");
 assert(values.every((v,i)=>v*1.1<buyPrices[i]));
 assert(2*(buyPrices[0]+buyPrices[1])>values[2]*1.1);
 assert(buyPrices[2]+2*buyPrices[5]>values[6]*1.1);
 assert(4*buyPrices[3]+2*buyPrices[4]>155);
 console.log('PASS station clearance and 190-unit radar boundary');
 const fly=frames=>{for(let i=0;i<frames;i++)frame()};
 // The unselected item is next to the first one and also within tractor range.
 r.drop(near,1);app.ship.position.copyFrom(at);r.tick(2);
 assert.equal(r.total(),0);assert.equal(p.xp,0);
 assert.equal(r.pick(near).i,1);
 app.ship.position.copyFrom(point(x-20,z-17));app.destination(x-20,z-17);for(let i=0;i<32;i++)frame();
 const [clientX,clientY]=app.screen(at);
 $('game').events.pointerdown({button:0,clientX,clientY});
 assert.equal(r.active.i,0);
 fly(10);assert.equal(r.total(),0);assert.equal(r.progress,0);
 fly(43);assert(r.progress>0&&r.progress<1);assert.equal(r.total(),0);
 assert.equal(app.worldClick(point(4,4)),false);fly(31);
 assert.equal(r.total(),0);assert.equal(r.active,null);
 assert(!app.worldClick(at,true),'minimap does not select a nugget');
 app.worldClick(at);fly(46);
 assert.equal(r.cargo[0],1);assert.equal(r.total(),1);assert.equal(p.xp,8);
 assert.equal(r.active,null);assert.equal(r.pick(at,.2),null);assert(r.pick(near));
 assert.equal($('hold0Count').textContent,'1');
 assert.equal($('economy').children[0].hidden,false);
 assert.equal(JSON.parse(memory.get('space-engine-v06')).cargo[0],1);
 r.cargo[0]=p.cargoLimit;app.worldClick(near);assert.equal(r.active,null);assert(r.pick(near));
 r.cargo[0]--;app.worldClick(near);fly(52);
 assert.equal(r.total(),p.cargoLimit);assert.equal(r.cargo[1],1);assert.equal(r.pick(near,.1),null);
 r.tick(91);assert(r.pick(at,.1));assert.equal(r.pick(near,.1),null);
 r.cargo.fill(0);app.worldClick(at);app.toggleEquipment();
 assert.equal(r.active,null);app.toggleEquipment();
 $('hold4').click();assert.match($('workspace').innerHTML,/Handel · Glazion/);app.toggleEquipment();
 p.role=1;app.ship.position.copyFrom(at.add(point(8,0)));
 app.worldClick(at);r.tick(.6);assert(r.progress>0);
 app.enter(0);assert(!r.active);r.tick(2);assert.equal(r.total(),0);
 p.role=-1;p.xp=0;frame();assert.equal($('economy').children[0].hidden,true);
 console.log('PASS manual pointer, approach, cancel, cargo cap, NPC loot, timed respawn, HUD, trade, drone range and sector reset');
 app.toggleEquipment();
 const host=$('workspace');
 assert.equal(host.className,'overview');
 assert.deepEqual(p.owned,['kestrel']);assert.deepEqual(app.stock.laser,[1,...Array(11).fill(0)]);assert.equal(p.drives,2);
 assert.deepEqual(p.loadout.lasers,[0,-1]);assert.equal(app.ship.scaling.x,.68);
 app.toggleEquipment();p.lastHit=0;p.hp=210;app.repair();app.repairTick(15);assert.equal(p.hp,315);
 app.hitPlayer(15);assert(!p.repairing);app.repair();assert(!p.repairing);
 app.worldTick(5.1);app.repair();app.repairTick(60);assert.equal(p.hp,p.maxHP);
 assert(!p.repairing);app.toggleEquipment();

 await new Promise(resolve=>setImmediate(resolve));
 for(const surface of app.scene.meshes.filter(m=>/^(dock|ore[0-6]|rock)$/.test(m.name)&&m.material?.unlit)){
  assert.equal(app.glow.hasMesh(surface),false);
  assert(surface.material.albedoTexture?.hasAlpha);
 }
 assert(app.scene.meshes.some(m=>m.parent?.name==='traffic ring'&&m.isVisible));
 function press(rx){
  const buttons=[...host.innerHTML.matchAll(/<button [^>]+>.*?<\/button>/gs)].map(x=>x[0]);
  const b=buttons.find(b=>rx.test(b));
  assert.ok(b,'Expected '+rx);assert(!b.includes(' disabled'),'Unavailable: '+rx);
  host.onclick({target:{closest:()=>({dataset:{run:b.match(/data-run="(\d+)"/)[1]}})}});
 }
 for(const k of ['archive','jobs','arsenal','fleet','fitting','drones','outlet','trade','chart']){
  show(k);assert.ok(host.innerHTML.length>100);assert(!/undefined|NaN/.test(host.innerHTML),k);
 }
 show('archive');
 for(const [name,count] of [['Schiffe',8],['Gegner',9],['Portale',3],['Raketen',3],['Roboter',12],['Bergung',1]]){
  press(new RegExp('>'+name+'<'));assert.equal((host.innerHTML.match(/class="tile"/g)||[]).length,count);
  for(const [,url] of host.innerHTML.matchAll(/src="([^"]+)"/g))assert(fs.existsSync(url.split('?')[0]),url);
 }
 show("chart");press(/V-01/);assert.match(host.innerHTML,/Ab Stufe 3/);
 r.cargo[2]=1;show("trade");press(/Laser .20/);assert.equal(p.boosts.laser,120);assert.equal(r.cargo[2],0);
 assert.equal(require("../upgrades.js").factor(p,"laser"),1.2);p.boosts.laser=0;
 p.credits=50000;show('fleet');press(/Lastkahn/);assert.match(host.innerHTML,/disabled[^>]*>Ab Stufe 4/);
 const {thresholds}=require('../progression.js');p.xp=thresholds[6];
 show('outlet');press(/Roboter/);press(/Lot R2/);press(/Kaufen/);assert.equal(p.repairTier,1);
 press(/Antriebe/);press(/Kaufen/);assert.equal(p.drives,3);
 press(/Drohnen/);press(/Sieb/);press(/Kaufen/);assert.equal(p.role,1);assert.equal(p.loadout.drones,1);
 assert.equal(JSON.parse(memory.get('space-engine-v06')).repairTier,1);
 press(/>Laser</);press(/Kaufen/);press(/Strahllaser/);press(/Kaufen/);
 show("drones");press(/Pulslaser MK I/);assert.equal(p.loadout.slots[0].id,0);press(/Modul lösen/);assert.equal(p.loadout.slots[0],null);
 show('fitting');press(/data-part="laser:1"/);assert.equal(p.stats.damage,39);
 press(/Entfernen/);assert.equal(p.stats.damage,15);
 press(/data-part="laser:0"/);assert.equal(p.stats.damage,30);
 for(const k of ['archive','jobs','arsenal','fleet','fitting','drones','outlet','trade','chart']){
  show(k);assert(!host.innerHTML.includes('--sheet'));
  for(const [,url] of host.innerHTML.matchAll(/src="([^"]+)"/g))assert(fs.existsSync(url.split('?')[0]),url);
 }
 show('outlet');press(/Munition/);press(/Kaufen/);assert.equal(p.ammo,1000);press(/>Raketen</);press(/Kaufen/);
 show('trade',2);r.cargo[2]=3;r.cargo[3]=6;show('trade');press(/Fracht einlagern/);assert.equal(r.total(),0);press(/Auslagern/);assert.equal(r.cargo[2],1);assert.match(host.innerHTML,/Kauf ab Stufe 14/);
 show('trade',3);assert.match(host.innerHTML,/Nur durch Abschüsse/);assert(!host.innerHTML.includes('Kaufen ·'));
 show('trade',2);
 r.cargo[2]=3;r.cargo[3]=6;show('drones');press(/Meißel/);press(/Fertigen/);assert.equal(p.loadout.drones,1);assert.equal(r.total(),0);
 p.credits=12000;show('fleet');press(/Schwerer Frachter|Lastkahn/);press(/Kaufen & wählen/);assert.equal(p.cargoLimit,80);
 press(/Nadel/);press(/Kaufen & wählen/);assert.equal(p.ship,'nadel');
 await Promise.all(models);
 p.credits=5000000;p.xp=thresholds[49];
 const hp0=p.maxHP,sp0=p.maxShield;p.hp=hp0/2;p.shield=sp0/2;
 show('outlet');press(/>Drohnen</);press(/>Schildkröte</);press(/Kaufen/);
 assert.equal(p.maxHP,hp0+36);assert.equal(p.hp,p.maxHP/2);
 press(/>Nimbus</);press(/Kaufen/);assert.equal(p.maxHP,hp0);assert(p.maxShield>sp0);assert.equal(p.shield,p.maxShield/2);
 press(/>Wespe</);press(/Kaufen/);assert.equal(p.maxShield,sp0);
 press(/>Verband</);press(/>Verband × 2</);press(/Kaufen/);assert.equal(p.stats.droneDamage,10);
 press(/>Schilde</);press(/>Relais</);press(/Kaufen/);press(/>Platz 2</);
 assert.deepEqual(p.loadout.shields,[0,3]);assert.equal(p.stats.charge,15);
 assert.equal(p.shield,p.maxShield/2);
 show('drones');press(/>Einlagern</);assert.equal(p.stats.droneDamage,0);press(/>Aktivieren</);
 assert.equal(p.role,4);assert.equal(JSON.parse(memory.get('space-engine-v06')).role,4);
 assert.equal(app.scene.meshes.filter(m=>m.name==='flight4').length,2);
 console.log('PASS drone purchase, formation size, deployment, fractional HP and shield swap');

 for(const id of ['spectre','leviathan','manta','ragnar','nadel']){
  const path='foundry/'+id+'.webp';
  show('fleet');press(new RegExp('assets/'+path));press(/Kaufen & wählen|Auswählen/);
  await Promise.all(models);assert.equal(p.ship,id);assert.equal($('error').textContent,'');assert.equal(app.imported.name,'__root__');
  await new Promise(resolve=>setImmediate(resolve));
  assert(app.imported.isEnabled());
  assert(app.scene.getMeshByName('pilot-'+id)?.isVisible);
  assert(app.imported.getChildMeshes().every(m=>!m.isVisible));
  assert.equal(app.scene.getMeshByName(id),null);
  assert($('dockKeyArt').src.includes(path));
 }
 show('trade');assert.equal((host.innerHTML.match(/class="tile"/g)||[]).length,7);
 r.cargo[0]=2;r.cargo[1]=2;show('trade');press(/2 Platin/);assert.equal(r.cargo[2],1);
 show('chart');press(/V-01/);press(/Kurs zum Portal/);assert.equal(app.pending.to,1);
 app.ship.position.copyFrom(app.pending.root.position);for(let n=0;n<42;n++)frame();
 assert.equal(app.current,1);
 app.enter(0);app.ship.position.copyFrom(app.npcs[0].home);app.ship.position.x-=25;app.destination(app.ship.position.x,app.ship.position.z);frame();app.choose(app.npcs[0]);app.toggleLaser();app.fireRocket();frame();
 assert.equal(p.rockets,19);assert.equal(p.ammo,998);
 for(let n=0;n<220;n++)app.worldTick(.04);
 const victim=app.npcs[0];
 assert(victim.respawn>0);
 const loot=r.pick(victim.root.position,.1),before=r.cargo[3],ep=p.xp;
 assert.equal(loot.i,3);assert.equal(loot.face.name,'salvage');
 r.tick(2);assert.equal(r.cargo[3],before);
 const shipPos=app.ship.position.clone();
 app.ship.position.copyFrom(loot.origin);r.request(loot);r.tick(.6);assert(r.progress>0);r.cancel();
 assert.equal(r.cargo[3],before);assert.equal(r.pick(loot.origin,.1),loot);
 assert(app.worldClick(loot.origin));r.tick(1.46);assert.equal(r.cargo[3],before+1);
 assert.equal(p.xp,ep);assert.equal(r.pick(loot.origin,.1),null);
 app.ship.position.copyFrom(shipPos);
 app.worldTick(victim.respawn+.011);
 assert.equal(victim.respawn,0);
 assert(app.worldClick(victim.root.position));assert.equal(app.selected,victim);
 const life=victim.hp+victim.shield;
 app.toggleLaser();app.fireLasers(.04);
 assert(victim.hp+victim.shield<life);
 for(const key of ['lock','ore','rocket','kill','jump'])assert(played.has(key+'.mp3'),key);
 console.log('PASS first shot after respawn, audio triggers and manual scrap pickup');
 assert.ok(p.xp>0);assert.equal(JSON.parse(memory.get('space-engine-v06')).ship,'nadel');
 app.enter(0);app.toggleEquipment('outlet');
 press(/Antriebe/);press(/Kaufen/);assert.equal(p.drives,4);
 press(/>Laser</);press(/>Funke</);press(/Kaufen/);press(/>Platz 1</);
 press(/>Morgenrot</);r.cargo[5]=8;show('outlet');press(/Kaufen/);press(/>Platz 2</);
 assert.deepEqual(p.loadout.lasers,[6,8]);
 const barrels=app.ship.getChildMeshes().filter(m=>m.name.startsWith('laser-'));
 assert.equal(barrels.filter(m=>m.name==='laser-6').length,8);
 assert.equal(barrels.filter(m=>m.name==='laser-8').length,4);
 assert(!barrels.some(m=>m.name==='laser-0'));
 app.toggleEquipment();app.destination(0,-150);fly(19);
 const normal=app.speed;app.boost();fly(12);
 assert(app.boostLeft>0&&app.speed>normal*1.45);
 fly(40);assert.equal(app.boostLeft,0);app.boost();assert.equal(app.boostLeft,0);
 app.enter(6);const elite=app.npcs.find(n=>n.hp>500);elite.root.position.set(65,0,0);
 app.choose(elite);app.toggleLaser();const ammo=p.ammo;
 app.fireLasers(.04);assert.equal(p.ammo,ammo-1);
 elite.root.position.set(29,0,0);app.fireLasers(.04);assert.equal(p.ammo,ammo-2);
 app.fireLasers(.34);assert.equal(p.ammo,ammo-3);
 app.enter(0);for(let i=0;i<32;i++)app.worldTick(.04);app.laserCD.fill(1);const npc=app.npcs[0];npc.root.position.copyFrom(app.ship.position);npc.root.position.x+=40;
 app.choose(npc);app.toggleLaser();
 const total=npc.hp+npc.shield;
 app.worldTick(.04);
 assert.equal(npc.hp+npc.shield,total-10);
 console.log('PASS combat drone salvo');
 const yard=await import(base+'fleet3d.js');
 const panel={isConnected:true,classList:{add(){},toggle(){}},append(c){
  this.canvas=c;c.parentElement=this;c.isConnected=true;c.clientHeight=320;
 }};
 let viewer;
 class Inspect extends B.NullEngine{constructor(){super({renderWidth:640,renderHeight:320});viewer=this}}
 for(const id of ['kestrel','leviathan','ragnar']){
  yard.showroom(panel,id,[0,2],Inspect);
  await Promise.all(models);await new Promise(resolve=>setImmediate(resolve));
  yard.renderShowroom(.04);
  assert.equal(panel.canvas.style.visibility,'visible');
  assert.equal(viewer.scenes.length,1);
  const scene=viewer.scenes[0],cam=scene.activeCamera;
  assert(scene.meshes.some(m=>m.name===id||m.name.startsWith(id+'_')));
  assert.equal(scene.transformNodes.filter(m=>m.name==='muzzle').length,3);
  assert(cam.orthoTop>0&&Number.isFinite(cam.orthoTop));
  const before=cam.alpha;
  panel.canvas.setPointerCapture=()=>{};
  panel.canvas.onpointerdown({pointerId:1,clientX:0,clientY:0});
  panel.canvas.onpointermove({clientX:60,clientY:15});
  assert.notEqual(before,cam.alpha);
 }
 console.log('PASS 3D preview, ship switching, mounted weapons and drag rotation');
 app.enter(0);
 const starter=app.npcs[0];
 app.ship.position.copyFrom(starter.home);
 app.worldTick(.04);
 assert.equal(starter.state,'PATROL');
 app.choose(starter);app.toggleLaser();app.laserCD.fill(0);app.fireLasers(.04);
 if(!starter.respawn){app.worldTick(.04);assert.equal(starter.state,'TRACKING')}
 const {jobs,claim,journal,record}=require('../contracts.js');
 assert.equal(jobs.length,53);assert.equal(p.journal.counts[0],1);
 show('jobs');const prior=p.credits;press(/Belohnung abholen/);
 assert.equal(p.credits,prior+45);assert.equal(p.journal.active,1);
 assert(!claim(p,0));assert.equal(p.credits,prior+45);
 assert.deepEqual(journal(JSON.parse(memory.get('space-engine-v06')).journal),p.journal);
 assert(!record(p,'mine',0,1));assert(record(p,'mine',0,0,3));assert(claim(p,1));
 const seen=new Set();
 for(const [i,s] of sectors.entries()){
  app.enter(i);assert.equal(app.npcs.length,s.npcCount);
  assert.equal(app.npcs.filter(n=>n.type.boss).length,s.level>=24?1:0);
  assert(app.npcs.some(n=>n.type.kind===jobs[3+i*2].target));
  assert(oreField(i,s,s.ores).some(v=>v[2]===jobs[4+i*2].target));
  for(const n of app.npcs)seen.add(n.type.name.split(" · ")[0]);
 }
 app.enter(0);app.route(24);
 for(let step=0;step<12&&app.current!==24;step++){
  assert(app.pending);app.ship.position.copyFrom(app.pending.root.position);
  for(let n=0;n<40;n++)app.worldTick(.04);
 }
 assert.equal(app.current,24);assert.equal(p.journal.counts[2],1);assert(claim(p,2));
 show('jobs');press(/K-04 · Bergbau/);press(/Auftrag annehmen/);
 assert(!record(p,'mine',23,2));assert(record(p,'mine',24,2,2));assert.equal(p.journal.counts[52],2);
 const {buy,consume,siphon,magazines}=require('../rounds.js');
 const balance=p.credits,standard=p.ammo;
 show('arsenal');press(/200 Stück/);assert.equal(p.mag.twin,200);
 assert.equal(p.credits,balance-420);
 $('laserMode').onclick();assert.equal(p.mag.laser,'twin');
 assert(consume(p,'laser'));assert.equal(p.ammo,standard);assert.equal(p.mag.twin,199);
 assert.deepEqual(magazines(JSON.parse(JSON.stringify(p.mag)),p.xp),p.mag);
 assert(!buy(p,Array(7).fill(0),'nova'));
 const foe={shield:40,hp:500};p.shield=p.maxShield-10;
 assert.equal(siphon(p,foe,80),40);assert.equal(foe.shield,0);assert.equal(foe.hp,500);assert.equal(p.shield,p.maxShield);
 console.log('PASS 53 contracts, sector targets, rewards, ammo purchase, switching and shield drain');
 assert.equal(seen.size,9);console.log("PASS nine NPC types, sector populations and Archon");
 console.log('PASS 54 starter deposits and passive home patrol');
 console.log('PASS direct laser installation, independent fire rates, distance checks and Shift boost');
 console.log('PASS 10 hangar views, workshop upgrades, timed repair, ship gates, flight, storage, faction, ship purchase, workshop, equipment, portal & combat');
}
run().then(()=>process.exit(0)).catch(e=>{console.error(e.stack.replace(/data:text\/javascript;base64,[a-zA-Z0-9+/=]+/g,'main.js').slice(0,1200));process.exit(1)});
