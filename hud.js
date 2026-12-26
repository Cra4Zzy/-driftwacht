import {createChart} from './star-chart.js?v=117';
import {createMinimap} from './minimap.js?v=117';
import {drawDeck,layout,initialState,number} from './deck.js?v=117';
import {ammunition,rockets,npcs} from './daten.js?v=117';

// Every key of the flight deck. Keys are matched in lower case.
export const keys={' ':'rocket',control:'laser',t:'target',c:'config',j:'jump',h:'hangar',v:'station',x:'cloak',m:'chart',i:'help',
 ...Object.fromEntries([...Object.keys(ammunition).map(id=>'round:'+id),...Object.keys(rockets).map(id=>'arm:'+id)].map((a,i)=>[String(i+1),a]))};
// Buttons of the painted deck and the order they give.
const orders={weapon0:'laser',weapon1:'rocket',weapon2:'tray:laser',weapon3:'tray:rocket',weapon4:'jump',weapon5:'tray:extras',
 config1:'config:0',config2:'config:1',portals:'chart',logout:'exit',hangar:'hangar',sell:'station',jump:'jump'};

// What stays inside the cockpit: panels, chat tabs and the help sheet.
export function activate(state,id,label,compact){
 state.message='';
 if(['chat','map','mission','mode'].includes(id)){
  const panel=id==='mode'?'mission':id;
  if(id==='mode')state.resources=!state.resources;
  state[panel]=id==='mode'||!state[panel];
  if(compact&&state[panel]){
   for(const p of ['chat','map','mission'])if(p!==panel)state[p]=false;
  }
 }else if(id==='help'||id==='dismiss')state.help=id==='help';
 else if(id==='foldMap')state.map=false;
 else if(id==='hide'||id==='close')state.chat=false;
 else if(id==='set')state.dim=!state.dim;
 else if(id==='previous'||id==='next')state.channel=(state.channel+(id==='next'?1:2))%3;
 else if(/^ch\d$/.test(id))state.channel=Number(id.slice(-1));
 else if(id.startsWith('tray:'))state.tray=id.slice(5);
}
// The six keys above the well decide what lies in the well.
export function trayOf(kind,s,options,image){
 const art=id=>({image:image(id)});
 if(kind==='laser')return Object.entries(ammunition).map(([id,a],i)=>({action:'round:'+id,label:a.name,title:a.name+' laden ('+(i+1)+')',count:number(s.rounds[id]),on:s.round===id,off:!s.rounds[id],toggle:true,...art(id)}));
 if(kind==='rocket')return Object.entries(rockets).map(([id,r],i)=>({action:'arm:'+id,label:r.name,title:r.name+' wählen ('+(i+5)+')',count:number(s.rockets[id]),on:s.rocket===id,off:!s.rockets[id],toggle:true,...art(id)}));
 return [
  {action:'repair',label:'REP',title:'Reparaturroboter',count:s.repair?s.repairing?'aktiv':'bereit':'fehlt',on:s.repairing,off:!s.repair,...art(s.repair||'repair')},
  {action:'cloak',label:'TARN',title:'Tarnung (X)',count:s.cloak?s.cloaked?'aktiv':s.cloakWait?s.cloakWait+' s':'bereit':'fehlt',on:s.cloaked,off:!s.cloak,toggle:true,...art('tarn')},
  {action:'target',label:'ZIEL',title:'Nächstes Ziel (T)',count:'T',glyph:'ziel'},
  {action:'station',label:'ERZ',title:'Station öffnen, Erz verkaufen (V)',count:s.docked?'V':'Station',off:!s.docked,glyph:'erz'},
  {action:'option:music',label:'MUSIK',title:'Musik an oder aus',count:options.values.music?'an':'aus',on:options.values.music,toggle:true,glyph:'musik'},
  {action:'option:effects',label:'TÖNE',title:'Geräusche an oder aus',count:options.values.effects?'an':'aus',on:options.values.effects,toggle:true,glyph:'ton'}
 ];
}
const names={previous:'Voriger Kanal',next:'Nächster Kanal',set:'Transparenz umschalten',
 hide:'Fenster minimieren',close:'Fenster schließen',dismiss:'Hilfe schließen',
 config1:'Konfiguration 1',config2:'Konfiguration 2',weapon0:'Laserangriff (Strg)',weapon1:'Raketenangriff (Leertaste)',weapon4:'Torsprung (J)'};
export function createHUD(sector,sky,flyTo,act,options){
 const root=document.createElement('div'),surface=document.createElement('canvas');
 const ctx=surface.getContext('2d'),sheet=new Image();
 root.className='hud';
 surface.setAttribute('aria-hidden','true');
 root.append(surface);
 const spoken=document.createElement('p');
 spoken.className='sr';spoken.setAttribute('aria-live','polite');root.append(spoken);
 sector.append(root);
 const chart=createChart(sector);
 const navigation=createMinimap(root,flyTo);
 const images=new Map(),controls=new Map();
 let current,state,timer,later,density,latest,seen='',painted=0;
 function image(id){
  if(!images.has(id)){const i=new Image();i.onload=soon;i.src='assets/module/'+id+'.webp?v=10';images.set(id,i)}
  return images.get(id);
 }
 function refresh(){
  clearTimeout(later);later=0;
  if(!state||!current)return;
  painted=performance.now();
  if(latest)state.slots=trayOf(state.tray,latest,options,image);
  const regions=drawDeck(ctx,sheet,sky,current,state);
  // Preserve focus and pointer targets across image loads and redraws.
  let index=0;
  const visible=new Set();
  for(const {id,label,left,y,width,height,pressed} of regions){
   const key=id||'block'+index++;
   visible.add(key);
   let el=controls.get(key);
   if(!el){
    el=document.createElement(id?'button':'div');
    if(id){el.type='button';el.dataset.action=id}
    controls.set(key,el);
   }
   const place=[left,y,width,height].join();
   if(el.place!==place){el.place=place;Object.assign(el.style,{left:left+'px',top:y+'px',width:width+'px',height:height+'px'})}
   if(id){
    const text=names[id]||label;
    if(el.text!==text){el.text=text;el.setAttribute('aria-label',text);if(id!=='navigate')el.title=text}
    if(pressed!==undefined)el.setAttribute('aria-pressed',String(pressed));else el.removeAttribute?.('aria-pressed');
   }
   if(!el.parentNode)root.append(el);
  }
  for(const [key,el] of controls)if(!visible.has(key))el.remove();
  navigation.bind(regions,controls.get('navigate'),density);
 }
 // The flight loop reports often. Repaint the plates at most 15 times a second.
 function soon(){
  if(later||!state)return;
  const wait=66-(performance.now()-painted);
  if(wait<=0)refresh();else later=setTimeout(refresh,wait);
 }
 function run(id,label){
  const slot=/^slot(\d)$/.exec(id);
  const order=slot?state.slots[slot[1]]?.action:orders[id]||id;
  if(!order)return;
  if(order==='chart')return chart.show(state.sector);
  if(order.startsWith('option:')){const key=order.slice(7);options.set(key,!options.values[key]);return refresh()}
  if(slot||orders[id]&&!order.startsWith('tray:'))return act(order);
  activate(state,order,label,current.compact);
  refresh();
  if(id==='help')controls.get('dismiss').focus({preventScroll:true});
  if(id==='dismiss')controls.get('help').focus({preventScroll:true});
  if(document.activeElement===document.body)sector.focus({preventScroll:true});
 }
 root.onclick=e=>{
  const id=e.target.dataset.action;
  if(id==='navigate')navigation.select(e);
  else if(id)run(id,e.target.getAttribute('aria-label'));
  // Keep the keyboard on the ship after a pointer click.
  if(id&&e.detail&&!state?.help&&!document.querySelector('dialog[open]'))sector.focus({preventScroll:true});
 };
 sheet.onload=refresh;
 // Canvas text needs a redraw when the local cockpit font becomes available.
 document.fonts?.load('600 14px "Chakra Petch"').then(refresh,refresh);
 sky.addEventListener('load',refresh);
 return {
  track(pilot,extra){navigation.update(pilot,extra)},
  log(message){
   if(!message||!state)return;
   // Repeated answers do not flood the log.
   if(state.lines.at(-1)!==message)state.lines.push(message);
   if(state.lines.length>40)state.lines.shift();
   state.message=message;spoken.textContent=message;
   clearTimeout(timer);timer=setTimeout(()=>{if(state){state.message='';refresh()}},2600);
   refresh();
  },
  // s: plain numbers and names, prepared by the scene.
  show(s){
   latest=s;
   if(!state)return;
   const m=s.target,sum=o=>Object.values(o).reduce((a,b)=>a+b,0);
   const next={sector:s.sector,ship:s.ship,jobs:s.jobs,hold:s.hold,gate:s.gate,docked:s.docked,attacking:s.attacking,status:s.status,config:s.config+1,
    target:m?{name:npcs[m.type].name,shield:m.shield,hull:m.hp,maxShield:npcs[m.type].shield,maxHull:npcs[m.type].hull,distance:Math.round(m.distance/10)*10+' m'}:null,
    values:{experience:s.experience,level:s.level,honor:s.honor,credits:s.credits,uridium:s.uridium,cargo:s.cargo,maxCargo:s.maxCargo,speed:s.speed,
     reload:Math.ceil(s.reload*16)/16,shield:Math.round(s.shield),maxShield:s.maxShield,hull:Math.round(s.hull),maxHull:s.maxHull,
     laser:sum(s.rounds),maxLaser:s.maxAmmo,rockets:sum(s.rockets),maxRockets:s.maxRockets}};
   const print=JSON.stringify([next,s.rounds,s.round,s.rockets,s.rocket,s.repair,s.repairing,s.cloak,s.cloaked,s.cloakWait]);
   if(print===seen)return;
   seen=print;Object.assign(state,next);soon();
  },
  open(){
   seen='';if(!sheet.src)sheet.src='assets/hud/deck.webp?v=1';
  },
  resize(w,h,dpr){
   if(!w||!h)return;
   const next=layout(w,h);
   if(!state){state=initialState(sector.dataset.home,next.compact);seen='';if(latest)this.show(latest)}
   else if(next.compact!==current.compact)state.chat=state.map=state.mission=!next.compact;
   current=next;density=dpr;
   surface.width=Math.round(w*dpr);surface.height=Math.round(h*dpr);
   ctx.setTransform(dpr,0,0,dpr,0,0);
   refresh();
  },
  // Returns true when the key belonged to the cockpit.
  keydown(e){
   if(state?.help){
    if(e.key==='Escape'){e.stopPropagation();run('dismiss')}
    if(e.key==='Tab'){e.preventDefault();controls.get('dismiss').focus()}
    return true;
   }
   if(e.repeat||e.altKey||e.metaKey||(e.ctrlKey&&e.key!=='Control'))return false;
   const order=keys[e.key.toLowerCase()];
   if(!order)return false;
   if(e.key===' ')e.preventDefault();
   if(order==='chart'||order==='help')run(order);
   else{
    // Choosing a round by key also opens its tray.
    if(state&&/^(round|arm):/.test(order))state.tray=order.startsWith('round')?'laser':'rocket';
    act(order);
   }
   return true;
  },
  close(){
   clearTimeout(timer);clearTimeout(later);later=0;
   chart.close();navigation.close();
   current=state=null;
   surface.width=surface.height=1;
  }
 };
}
