import {createChart} from './star-chart.js?v=108';
import {createMinimap} from './minimap.js?v=108';
import {ammunition,rockets,npcs,uridium,title} from './daten.js?v=108';

const f=n=>Math.round(n).toLocaleString('de-DE');
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
// Every control of the flight deck: action, key, label. Keys are matched in lower case.
export const keys={' ':'rocket',control:'laser',t:'target',c:'config',j:'jump',h:'hangar',v:'sell',m:'chart',o:'options',i:'help',
 ...Object.fromEntries([...Object.keys(ammunition).map(id=>'round:'+id),...Object.keys(rockets).map(id=>'arm:'+id)].map((a,i)=>[String(i+1),a]))};
const tile=(action,key,label,art,extra='')=>
 `<button data-do="${action}" title="${label} (${key})" aria-label="${label}"><i class="sym" style="background-image:url(assets/module/${art}.webp)"></i><b></b><span>${label}</span><kbd>${key}</kbd>${extra}</button>`;
const icon={
 laser:'<path d="M3 21 15 9m-3-3 6 6m-1-9v4m4 0h-4"/>',rocket:'<path d="M5 19l4-1 9-9c2-2 3-6 3-6s-4 1-6 3l-9 9-1 4zm4-8H5l-2 3 4 1m6 2v4l-3 2-1-4"/>',
 jump:'<ellipse cx="12" cy="12" rx="9" ry="6"/><path d="M8 12h8m-3-3 3 3-3 3"/>',target:'<circle cx="12" cy="12" r="6"/><path d="M12 2v5m0 10v5M2 12h5m10 0h5"/>'
};
const big=(action,key,label)=>`<button class="big" data-do="${action}" title="${label} (${key})" aria-label="${label}"><svg viewBox="0 0 24 24" aria-hidden="true">${icon[action]}</svg><span>${label}</span><kbd>${key}</kbd><u></u></button>`;
export const markup=()=>`
 <section class="konto platte" aria-label="Pilot">
  <div class="name">${esc(title)}</div>
  <dl><div class="lv"><dt>Level</dt><dd data-v="level"></dd><meter-bar data-b="progress"></meter-bar></div>
   <div><dt>Erfahrung</dt><dd data-v="experience"></dd></div><div><dt>Ehre</dt><dd data-v="honor"></dd></div>
   <div><dt>Credits</dt><dd data-v="credits"></dd></div><div><dt>${uridium}</dt><dd data-v="uridium"></dd></div></dl>
 </section>
 <ol class="log" aria-live="polite" aria-label="Meldungen"></ol>
 <section class="ziel platte" hidden aria-label="Ziel"><strong></strong><div class="bar shield"><s></s><em></em></div><div class="bar hull"><s></s><em></em></div></section>
 <p class="toast" hidden role="status"></p>
 <section class="station platte" hidden aria-label="Station"><button data-do="hangar">Hangar <kbd>H</kbd></button><button data-do="sell">Erz verkaufen <kbd>V</kbd></button></section>
 <section class="auftrag platte" aria-label="Aufträge"><button class="kopf" data-do="jobs" aria-expanded="true">Aufträge</button><div class="liste"></div></section>
 <section class="tafel platte" aria-label="Schiff">
  <header><strong data-v="ship"></strong><span class="konf"><button data-do="config:0" aria-label="Konfiguration 1">1</button><button data-do="config:1" aria-label="Konfiguration 2">2</button></span></header>
  <div class="bar shield"><span>Schild</span><s></s><em></em></div><div class="bar hull"><span>Hülle</span><s></s><em></em></div>
  <div class="bar cargo"><span>Laderaum</span><s></s><em></em></div><p class="status"></p>
 </section>
 <section class="leiste platte" aria-label="Waffen">
  <div class="gruppe">${big('target','T','Ziel')}${big('laser','Strg','Laser')}</div>
  <div class="gruppe wahl">${Object.entries(ammunition).map(([id,a],i)=>tile('round:'+id,i+1,a.name,id)).join('')}</div>
  <div class="gruppe">${big('rocket','Leer','Rakete')}</div>
  <div class="gruppe wahl">${Object.entries(rockets).map(([id,r],i)=>tile('arm:'+id,i+1+Object.keys(ammunition).length,r.name,id)).join('')}</div>
  <div class="gruppe">${big('jump','J','Sprung')}</div>
 </section>
 <section class="radar platte" aria-label="Radar"><header><span class="ort"></span><button data-do="chart" title="Sternenkarte (M)" aria-label="Sternenkarte">◇</button></header><button class="schirm"></button></section>
 <nav class="menue platte" aria-label="Menü"><button data-do="options" title="Optionen (O)" aria-label="Optionen">⚙</button><button data-do="help" title="Hilfe (I)" aria-label="Hilfe">?</button><button data-do="exit" title="Flug beenden (Esc)" aria-label="Flug beenden">⏻</button></nav>
 <dialog class="fenster"></dialog>`;
const help=[['Klick, Halten','Fliegen'],['Klick auf Erz oder Kiste','Einsammeln'],['Klick auf Gegner, T','Ziel wählen'],['Strg','Laser an oder aus'],['Leertaste','Rakete abfeuern'],
 ['1 bis 4','Lasermunition'],['5 bis 7','Raketentyp'],['C','Konfiguration wechseln'],['J','Durch das Sprungtor springen'],['H, V','An der Station: Hangar, Erz verkaufen'],['M','Sternenkarte'],['Mausrad, 0','Zoom'],['Esc','Ziel abwählen, Flug beenden']];

export function createHUD(sector,sky,flyTo,act,options){
 const root=document.createElement('div');
 root.className='hud';root.innerHTML=markup();
 sector.append(root);
 const $=s=>root.querySelector(s),$$=s=>[...root.querySelectorAll(s)];
 const chart=createChart(sector),radar=createMinimap($('.schirm'),$('.ort'),sky,flyTo);
 const dialog=$('.fenster');
 const last=new Map(),lines=[];
 let toast,density=1,here;
 // Write to the page only when something changed. The flight loop calls this often.
 const put=(key,value,write)=>{if(last.get(key)!==value){last.set(key,value);write(value)}};
 const text=(s,value)=>put(s,value,v=>{$(s).textContent=v});
 const bar=(s,value,max,label)=>{
  put(s+'w',max?Math.round(1000*Math.max(0,Math.min(1,value/max)))/10:0,v=>$(s+' s').style.setProperty('--w',v+'%'));
  text(s+' em',label??f(value)+' / '+f(max));
 };
 function open(kind){
  dialog.innerHTML=kind==='help'
   ?'<header>Steuerung<button data-close aria-label="Schließen">×</button></header><dl>'+help.map(([a,b])=>`<div><dt>${a}</dt><dd>${b}</dd></div>`).join('')+'</dl>'
   :'<header>Optionen<button data-close aria-label="Schließen">×</button></header>'+[['music','Musik'],['effects','Geräusche'],['names','Schadenszahlen']].filter(([k])=>k in options.values).map(([k,l])=>`<label><input type="checkbox" id="opt-${k}" data-opt="${k}" ${options.values[k]?'checked':''}>${l}</label>`).join('');
  dialog.showModal();
 }
 dialog.onchange=e=>{const k=e.target.dataset.opt;if(k)options.set(k,e.target.checked)};
 dialog.onclick=e=>{if(e.target===dialog||'close' in e.target.dataset)dialog.close()};
 dialog.onkeydown=e=>{e.stopPropagation()};
 function run(action){
  if(action==='chart')return chart.show(here);
  if(action==='help'||action==='options')return open(action);
  if(action==='jobs'){const box=$('.auftrag'),shut=box.classList.toggle('zu');$('.kopf').setAttribute('aria-expanded',String(!shut));return}
  act(action);
 }
 root.onclick=e=>{
  const action=e.target.closest('[data-do]')?.dataset.do;
  // Keep the keyboard on the ship after a pointer click on the radar.
  if(!action){if(e.detail&&e.target.closest('.schirm'))sector.focus({preventScroll:true});return}
  run(action);
  if(!dialog.open)sector.focus({preventScroll:true});
 };
 sky.addEventListener('load',()=>radar.refresh());
 return {
  log(message,important){
   if(!message)return;
   lines.push({message,time:Date.now()});if(lines.length>6)lines.shift();
   $('.log').innerHTML=lines.map(l=>'<li>'+esc(l.message)+'</li>').join('');
   if(!important)return;
   clearTimeout(toast);
   const el=$('.toast');el.textContent=message;el.hidden=false;
   toast=setTimeout(()=>{el.hidden=true},2200);
  },
  // state: plain numbers and names, prepared by the scene.
  show(state){
   here=state.sector;
   for(const key of ['experience','honor','credits','uridium'])text(`[data-v=${key}]`,f(state[key]));
   text('[data-v=level]',String(state.level));text('[data-v=ship]',state.ship);
   put('progress',Math.round(state.progress*100),v=>$('[data-b=progress]').style.setProperty('--w',v+'%'));
   bar('.tafel .shield',state.shield,state.maxShield,state.maxShield?undefined:'kein Schild');
   bar('.tafel .hull',state.hull,state.maxHull);bar('.tafel .cargo',state.cargo,state.maxCargo);
   text('.status',state.status);
   for(const b of $$('.wahl [data-do]')){
    const [kind,id]=b.dataset.do.split(':'),count=kind==='round'?state.rounds[id]:state.rockets[id];
    put(b.dataset.do,count+'|'+(id===(kind==='round'?state.round:state.rocket)),()=>{
     b.querySelector('b').textContent=f(count);
     b.setAttribute('aria-pressed',String(id===(kind==='round'?state.round:state.rocket)));
     b.classList.toggle('leer',!count);
    });
   }
   put('laser',state.attacking,v=>$('[data-do=laser]').setAttribute('aria-pressed',String(v)));
   put('jump',state.gate,v=>$('[data-do=jump]').classList.toggle('bereit',!!v));
   put('station',state.docked,v=>{$('.station').hidden=!v});
   put('config',state.config,v=>$$('.konf button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===v))));
   put('reload',Math.round(state.reload*20)/20,v=>$('[data-do=rocket] u').style.setProperty('--w',v*100+'%'));
   put('jobs',JSON.stringify(state.jobs),()=>{
    $('.liste').innerHTML=state.jobs.length?state.jobs.map(j=>'<h4>'+esc(j.name)+'</h4><ul>'+j.steps.map(s=>
     `<li class="${s.count>=s.total?'fertig':s.now?'jetzt':''}">${esc(s.text)}<b>${s.count}/${s.total}</b></li>`).join('')+'</ul>').join(''):'<p>Keine aktiven Aufträge. Neue gibt es im Hangar.</p>';
   });
   const m=state.target;
   put('target',m?.type+'|'+m?.id,()=>{$('.ziel').hidden=!m;if(m)$('.ziel strong').textContent=npcs[m.type].name});
   if(m){bar('.ziel .shield',m.shield,npcs[m.type].shield);bar('.ziel .hull',m.hp,npcs[m.type].hull)}
  },
  track(pilot,more){radar.update(pilot,more)},
  resize(w,h,dpr){density=dpr;radar.resize(density)},
  open(){
   // Small screens start with the job list folded.
   const small=innerWidth<1000||innerHeight<520;$('.auftrag').classList.toggle('zu',small);$('.kopf').setAttribute('aria-expanded',String(!small));
   last.clear();lines.length=0;$('.log').innerHTML=''},
  // Returns true when the key belonged to the cockpit.
  keydown(e){
   if(e.repeat||e.altKey||e.metaKey||(e.ctrlKey&&e.key!=='Control'))return false;
   const action=keys[e.key.toLowerCase()];
   if(!action)return false;
   if(e.key===' ')e.preventDefault();
   run(action);return true;
  },
  close(){clearTimeout(toast);if(dialog.open)dialog.close();chart.close();radar.close()}
 };
}
