import {createChart} from './star-chart.js?v=104';
import {createMinimap} from './minimap.js?v=104';
import {drawDeck,layout,initialState} from './deck.js?v=104';

// Control changes stay local to the cockpit until gameplay is connected.
export function activate(state,id,label,compact){
 state.message='';state.combatNotice=false;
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
 else if(id.startsWith('ch'))state.channel=Number(id.slice(-1));
 else if(id.startsWith('config'))state.config=Number(id.slice(-1));
 else if(id.startsWith('weapon')||id.startsWith('slot'))state.message=label;
}

const names={previous:'Voriger Kanal',next:'Nächster Kanal',set:'Chat-Transparenz umschalten',
 hide:'Chat minimieren',close:'Chat schließen',dismiss:'Hilfe schließen',
 config1:'Konfiguration 1',config2:'Konfiguration 2'};
export function createHUD(sector,sky,flyTo,fire,equipment){
 const root=document.createElement('div'),surface=document.createElement('canvas');
 const ctx=surface.getContext('2d'),sheet=new Image();
 root.className='hud';
 surface.setAttribute('aria-hidden','true');
 root.append(surface);sector.append(root);
 const chart=createChart(sector);
 const navigation=createMinimap(root,flyTo);
 let current,state,exit,timer,home,density;
 const controls=new Map();
 function refresh(){
  if(!state||!current)return;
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
   Object.assign(el.style,{left:left+'px',top:y+'px',width:width+'px',height:height+'px'});
   if(id){
    el.setAttribute('aria-label',names[id]||label);
    if(id==='portals'){el.title=label;el.setAttribute('aria-haspopup','dialog')}
    if(pressed!==undefined)el.setAttribute('aria-pressed',String(pressed));
   }
   if(!el.parentNode)root.append(el);
  }
  for(const [key,el] of controls)if(!visible.has(key))el.remove();
  navigation.bind(regions,controls.get('navigate'),density);
 }
 function run(id,label){
  if(['hangar','weapon2','weapon4','slot0','config1','config2'].includes(id))return equipment(id);
  if(id==='portals')return chart.show();
  if(id==='weapon0')return fire();
  if(id==='logout')return exit();
  clearTimeout(timer);
  activate(state,id,label,current.compact);
  refresh();
  if(id==='help')controls.get('dismiss').focus({preventScroll:true});
  if(id==='dismiss')controls.get('help').focus({preventScroll:true});
  if(document.activeElement===document.body)sector.focus({preventScroll:true});
  if(state.message)timer=setTimeout(()=>{state.message='';refresh()},1350);
 }
 root.onclick=e=>{
  const id=e.target.dataset.action;
  if(id==='navigate')return navigation.select(e);
  if(id)run(id,e.target.getAttribute('aria-label'));
 };
 sheet.onload=refresh;
 // Canvas text needs a redraw when the local cockpit font becomes available.
 document.fonts?.load('600 14px "Chakra Petch"').then(refresh,refresh);
 sky.addEventListener('load',refresh);
 return {
  track(pilot,safe){
   navigation.update(pilot);
   if(!state)return;
   const sector=pilot.sector;
   if(state.safe!==safe||state.sector!==sector){state.safe=safe;state.sector=sector;refresh()}
  },
  updateCombat(values,active,message,topic){
   if(!state)return;
   const laser=controls.get('weapon0');
   if(laser&&laser.ariaPressed!==String(active))laser.ariaPressed=String(active);
   const changed=Object.keys(values).some(key=>state.values[key]!==values[key]);
   if(!message&&!changed)return;
   Object.assign(state.values,values);
   if(values.config)state.config=values.config;
   if(message){
    clearTimeout(timer);
    state.combatNotice=topic||"KAMPF";state.message=message;
    timer=setTimeout(()=>{if(state){state.message='';refresh()}},1650);
   }
   refresh();
  },
  open(planet,onExit){
   home=planet;exit=onExit;
   if(!sheet.src)sheet.src='assets/hud/deck.webp?v=1';
  },
  resize(w,h,dpr){
   if(!w||!h)return;
   const next=layout(w,h);
   if(!state)state=initialState(home,next.compact);
   else if(next.compact!==current.compact)state.chat=state.map=state.mission=!next.compact;
   current=next;density=dpr;
   surface.width=Math.round(w*dpr);surface.height=Math.round(h*dpr);
   ctx.setTransform(dpr,0,0,dpr,0,0);
   refresh();
  },
  get diagnosticsY(){return current?current.top+(current.narrow?51:22):28},
  keydown(e){
   if(!state?.help)return false;
   if(e.key==='Escape'){e.stopPropagation();run('dismiss')}
   if(e.key==='Tab'){e.preventDefault();controls.get('dismiss').focus()}
   return true;
  },
  close(){
   clearTimeout(timer);
   chart.close();navigation.close();
   current=state=exit=null;
   surface.width=surface.height=1;
  }
 };
}
