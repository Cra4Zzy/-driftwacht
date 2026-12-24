import assert from 'node:assert/strict';
import {initialState,layout,drawDeck} from '../deck.js';
import {activate,trayOf,keys} from '../hud.js';
import {ammunition,rockets} from '../daten.js';

const noop=()=>{},ctx=new Proxy({
 createLinearGradient:()=>({addColorStop:noop})
},{get:(target,key)=>target[key]??noop});
// Radar prepares a feathered copy of the sector texture on a separate canvas.
globalThis.document={createElement(type){
 assert.equal(type,"canvas");
 return {getContext:()=>({drawImage:noop,fillRect:noop,createLinearGradient:ctx.createLinearGradient})};
}};
const full={rounds:{ammo:1000,mcb25:0,mcb50:5,sab:0},round:'ammo',rockets:{r310:20,plt26:0,plt21:0},rocket:'r310',repair:'rep2',cloak:true,docked:true};
const tray=kind=>trayOf(kind,full,{values:{music:true,effects:false}},()=>({naturalWidth:1536}));
const sheet={naturalWidth:1412},sky={naturalWidth:100,naturalHeight:100};
const sizes=[[320,568],[375,667],[390,844],[414,896],[568,320],[640,360],[720,400],
 [730,390],[844,390],[932,430],[768,1024],[820,650],[1024,768],[1080,560],[1080,1200],
 [1280,720],[1366,768],[1406,1119],[1536,864],[1916,932],[1920,1080],[2560,1440],[3440,1440],[3840,2160]];
for(const [w,h] of sizes){
 const L=layout(w,h),state=initialState('erde',L.compact);state.slots=tray('laser');
 const zero=()=>assert.ok(Object.values(state.values).every(v=>v===0));
 const check=(initial=false)=>{
  const regions=drawDeck(ctx,sheet,sky,L,state);
  const hits=regions.filter(r=>r.id);
  for(const a of regions){
   const {id,left:x,y,width:rw,height:rh}=a;
   const msg=w+'x'+h+' '+id;
   assert.ok(x>=-.01&&y>=-.01&&rw>0&&rh>0&&x+rw<=w+.01&&y+rh<=h+.01,msg);
   if(initial)assert.ok(x>w/2||y>h/2||x+rw<w/2||y+rh<h/2,msg+' covers pilot');
   if(!id)continue;
   for(const b of hits)if(b!==a){
    assert.ok(x+rw<=b.left+.01||b.left+b.width<=x+.01||y+rh<=b.y+.01||b.y+b.height<=y+.01,msg+' overlaps '+b.id);
   }
  }
  if(state.help)assert.deepEqual(hits.map(b=>b.id),['dismiss']);
  else{
   for(const id of ['help','logout','mission','mode'])assert.ok(hits.some(a=>a.id===id));
   assert.equal(hits.filter(a=>a.id.startsWith('weapon')).length,6);assert.equal(hits.filter(a=>a.id.startsWith('slot')).length,state.slots.length);
  }
  zero();
  return hits;
 };
 let hits=check(true);
 // Station, enemy, open gate, long job list and messages may appear together.
 const label=hits.find(a=>a.id==='weapon4').height;
 Object.assign(state,{docked:true,gate:'A-02',message:'Rakete lädt nach',lines:['Eins','Zwei'],jobs:[1,2,3].map(i=>({name:'Auftrag '+i,steps:[{text:'Prometium sammeln',count:1,total:8,now:true}]}))});
 check();assert.ok(hits.find(a=>a.id==='weapon4').height<=label);
 const opened=drawDeck(ctx,sheet,sky,L,state).find(a=>a.id==='weapon4').height;assert.ok(opened>label*1.5,'gate key unfolds');
 state.target={name:'Boss Lordakia',shield:8000,maxShield:8000,hull:1,maxHull:8000,distance:'470 m'};check();
 for(const kind of ['rocket','extras','laser']){state.tray=kind;state.slots=tray(kind);check()}
 Object.assign(state,{docked:false,gate:'',message:'',jobs:[],target:null});
 const click=id=>{
  const b=hits.find(a=>a.id===id);
  assert.ok(b,'missing '+id);
  activate(state,id,b.label,L.compact);
  hits=check();
 };
 if(L.compact)click('chat');
 click('previous');assert.equal(state.channel,2);click('ch1');assert.equal(state.channel,1);
 click('close');assert.equal(state.chat,false);
 if(L.compact)click('map');
 assert.ok(hits.some(a=>a.id==='config2'));click('foldMap');assert.equal(state.map,false);
 click('mode');assert.ok(state.mission&&state.resources);
 click('mission');assert.equal(state.mission,false);
 activate(state,'tray:rocket','',L.compact);assert.equal(state.tray,'rocket');
 click('help');click('dismiss');
}
console.log('HUD layout, control bounds, pilot clearance and zero values OK across '+sizes.length+' viewports');

// Wide desktop reference. Both gaps beside the action bar must accept flight input.
const wide=layout(1916,932);
assert.ok(wide.top<=82&&wide.side<=330&&wide.radar<=225&&wide.dock<=410);
assert.ok(Math.abs(wide.x+wide.dock/2-wide.w/2)<.01);
assert.deepEqual(tray('laser').map(i=>i.count),['1.000','0','5','0']);assert.equal(tray('laser').filter(i=>i.on).length,1);
assert.equal(tray('extras').length,6);
for(const id of [...Object.keys(ammunition).map(i=>'round:'+i),...Object.keys(rockets).map(i=>'arm:'+i),'laser','rocket','jump','cloak'])assert.ok(Object.values(keys).includes(id),id);
const regions=drawDeck(ctx,sheet,sky,wide,initialState('erde',false));
const covered=(x,y)=>regions.some(r=>r.left<=x&&x<r.left+r.width&&r.y<=y&&y<r.y+r.height);
for(const x of [515,1470]){
 assert.equal(covered(x,wide.h-35),false);
 assert.equal(covered(x,wide.h-2),true);
}
assert.equal(covered(500,100),false);
assert.equal(covered(500,50),true);
