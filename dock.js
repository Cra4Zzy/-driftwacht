import {jobs,claim,eligible} from './contracts.js';
import {rounds,families,quantity,buy} from './rounds.js';
import {course,oreLevel} from './galaxy.js';
import {boosts,activate,gateLevel,accessible} from './upgrades.js';
import {showroom} from './fleet3d.js';
import {rank,minerals} from './progression.js';
import {fleet} from './factions.js';
import {values,buyPrices} from './salvage.js';
import {stock,valid,available} from './hangar.js';
import {items,formations,drones,wingStats,calculate,velocity,repairBots,dps,engineFor} from './equipment.js';
import {picture,icon,moduleArt,shipArt,robot,rock} from './art.js';
import {offers,product,purchase,offerId} from './market.js';

const $=id=>document.getElementById(id);
const fmt=n=>Math.ceil(n).toLocaleString('de-DE');
const cr=n=>fmt(n)+' CR';
const sum=a=>a.reduce((x,y)=>x+y,0);
const areas={archive:'Modellarchiv',jobs:'Aufträge',arsenal:'Munitionslager',overview:'Übersicht',fitting:'Ausrüstung',fleet:'Schiffe',drones:'Drohnen',outlet:'Shop',trade:'Handel',chart:'Karte'};
const row=(k,v)=>`<div class="line"><span>${k}</span><b>${v}</b></div>`;
const rack=(title,body,cls='')=>`<section class="rack ${cls}"><h3>${title}</h3>${body}</section>`;
const grid=(...parts)=>parts.join('');
const meter=(v,max)=>`<div class="meter"><i style="width:${100*v/max}%"></i></div>`;
let lastSummary;
export function gauges(p){
 const state=[p.credits,p.xp,Math.ceil(p.hp),p.maxHP,Math.ceil(p.shield),p.maxShield].join('/');
 if(lastSummary===state)return;
 lastSummary=state;
 const {level,next,progress}=rank(p.xp);
 $('hpRatio').textContent=Math.round(100*p.hp/p.maxHP)+'%';
 $('spRatio').textContent=Math.round(100*p.shield/p.maxShield)+'%';
 $('pilotRank').textContent='Stufe '+String(level).padStart(2,'0');
 $('pilotXP').textContent=fmt(p.xp)+(next?' / '+fmt(next)+' EP':' EP · Max');
 $('xpbar').style.width=(100*progress)+'%';
 $('wallet').textContent=cr(p.credits);
 $('bridgeHp').textContent=fmt(p.hp)+' / '+fmt(p.maxHP);
 $('bridgeShield').textContent=fmt(p.shield)+' / '+fmt(p.maxShield);
 $('hullFill').style.width=p.hp/p.maxHP*100+'%';
 $('shieldFill').style.width=p.shield/p.maxShield*100+'%';
}
export function terminal({npcTypes,player:p,refinery:r,catalog,save,fit,select,route,current,close,repair:service}){
 const speedOf=(h,n=p.drives)=>velocity(h,n,fleet,rank(p.xp).level);
 const host=$('workspace'),cargo=r.cargo,bank=p.bank;
 const ships=catalog.ships,active=()=>ships.find(s=>s.id===p.ship);
 let tab='fitting',hull=ships.findIndex(s=>s.id===p.ship),role=Math.max(0,p.role),item=0,ore=2,qty=1,sector=current(),pick=['laser',0],slot=1,shieldSlot=0;
 let actions=[],focusJob=0;
 function btn(label,fn,cls='',off=false,pressed=false,attr=''){
  return `<button type="button" class="${cls}" data-run="${actions.push(fn)-1}" ${off?'disabled':''} aria-pressed="${pressed}" ${attr}>${label}</button>`;
 }
 function go(k,mineral){if(k==="trade"&&minerals[mineral])ore=mineral;if(k==='jobs')focusJob=p.journal.active<0?3+2*current():p.journal.active;tab=k==='berth'?'fitting':k;if(tab==='drones'&&p.role>=0)role=p.role;if(tab==='chart')sector=current();if(tab==='trade')qty=1;if(tab==='fleet')hull=ships.indexOf(active());render()}
 function done(msg){save();render(msg)}
 const store=()=>{
  if(sum(bank)+sum(cargo)>180)return render('Zu wenig Platz im Lager');
  cargo.forEach((v,i)=>{bank[i]+=v;cargo[i]=0});done('Fracht eingelagert');
 };
 const deposit=()=>btn(icon('trade')+' Fracht einlagern',store,'ice',!sum(cargo)||sum(bank)+sum(cargo)>180);
 function overview(){
  const h=active(),l=p.loadout,level=rank(p.xp).level;
  const next=ships.filter(x=>!p.owned.includes(x.id)).sort((a,b)=>a.level-b.level)[0];
  return '<div class="berthView"><h2>'+h.name.split(' //')[0]+'<small>'+h.role+'</small></h2>'+
   '<div class="bayLight"></div>'+shipArt(h.id)+
   '<div class="manifest">'+row('Laser',l.lasers.filter(x=>x>=0).length+' / 2')+row('Zellen',fmt(p.ammo))+row('Raketen',fmt(p.rockets))+row('Drohnen',l.drones)+'</div>'+
   '<div class="spec">'+row('Hülle',fmt(p.hp)+' / '+fmt(p.maxHP))+row('Schild',fmt(p.shield)+' / '+fmt(p.maxShield))+row('Tempo',speedOf(h,p.drives)+' u/s')+row('Antriebe',p.drives+' / 10')+row('Fracht',r.total()+' / '+h.cargo)+'</div>'+
   '<div class="bayControls">'+btn('Ausrüsten',()=>go('fitting'),'ice')+btn('Schiffe',()=>go('fleet'),'ice')+
   btn('Testflug',()=>{save();const u=new URL(location.href);u.searchParams.set('pilot','test-0917');location.assign(u)},'ice',false,false,'title="Separaten Testpiloten starten oder fortsetzen"')+'</div></div>'+
   '<div class="nextHull">'+(next?(level>=next.level?'Kaufbereit ab Stufe ':'Nächste Freigabe · Stufe ')+next.level+'　'+next.name.split(' ')[0]+'　'+cr(next.price):'Flotte vollständig')+'</div>';
 }
 function shipyard(){
  const h=ships[hull],a=active(),owned=p.owned.includes(h.id),enough=p.credits>=h.price,locked=!owned&&rank(p.xp).level<h.level;
  const compare=(key,x,y)=>row(key,(h===a?'':fmt(x)+'　→　')+'<em class="'+(y>x?'gain':y<x?'loss':'')+'">'+fmt(y)+'</em>');
  return grid(
   '<section class="fleet-grid"><div class="fleet-heading"><strong>Schiffshalle</strong><span>'+p.owned.length+' / '+ships.length+' im Besitz</span></div><div class="chooserList">'+ships.map((s,i)=>{
    const mine=p.owned.includes(s.id);
    const status=s===a?'Aktiv':mine?'Im Besitz':'Lv. '+s.level+' · '+cr(s.price);
    return btn('<span>'+s.name.split(' ')[0]+'</span>'+shipArt(s.id)+'<small>'+(mine?'✓ ':'')+status+'</small>',()=>{hull=i;render()},'tile'+(!mine&&s.level>rank(p.xp).level?' gated':'')+(mine?' owned':'')+(s===a?' flying':''),false,hull===i);
   }).join('')+'</div><div class="fleet-caption">'+shipArt(a.id)+'<span>Im Flug<strong>'+a.name.split(' //')[0]+'</strong></span>'+btn('Ausrüstung',()=>go('fitting'),'ice')+'</div></section>',
   rack(h.name.split(' //')[0],
    '<div class="preview">'+shipArt(h.id)+'<small>'+h.role+'</small></div>'+
    row('Freigabe',owned?'Im Hangar':'Stufe '+h.level)+compare('Hülle',a.hp+p.stats.hp,h.hp+p.stats.hp)+compare('Laderaum',a.cargo,h.cargo)+compare('Tempo',speedOf(a,p.drives),speedOf(h,p.drives))+
    compare('Laser / Sek.',dps(p.loadout.lasers,a.power),dps(p.loadout.lasers,h.power))+row('Preis',owned?'Im Besitz':cr(h.price))+
    btn(h===a?'Aktiv':owned?'Auswählen':locked?'Ab Stufe '+h.level:enough?'Kaufen & wählen':cr(h.price-p.credits)+' fehlen',()=>{
     if(!owned&&(rank(p.xp).level<h.level||p.credits<h.price))return;
     if(r.total()>h.cargo)return render('Zuerst Fracht einlagern');
     if(!owned){p.credits-=h.price;p.owned.push(h.id)}
     select(h);done(h.name+' aktiviert');
    },'ice',a===h||locked||(!owned&&!enough)))
  );
 }

 function install(type,n,j){
  const next=structuredClone(p.loadout);
  next[type+'s'][j]=n;
  if(next[type+'s'][0]<0)next[type+'s'].reverse();
  if(!valid(next))return render('Kein weiteres Exemplar verfügbar');
  fit(next);if(type==='laser')slot=next.lasers[1]===-1?1:j;else shieldSlot=j;done('Ausrüstung übernommen');
 }
 const mark=(t,i)=>{pick=[t,i];render()};
 function fitting(){
  const l=p.loadout,[type,n]=pick,a=items[type][n],s=active();
  const bot=repairBots[p.repairTier];
  const target=type==='shield'?shieldSlot:slot;
  const equipped=l[type+'s'][target]===n;
  const slotButton=(t,i,j)=>{
   const label=items[t][i]?.name||(t==='laser'?'Freier Laserplatz':'Freier Schildplatz');
   return btn((i<0?'<i>+</i>':moduleArt(t,i))+'<span><small>'+ (t==='laser'?'Laser 0':'Schild 0')+(j+1)+'</small>'+label+'</span>',()=>{
    if(t==='laser')slot=j;else shieldSlot=j;
    mark(t,i<0?0:i);
   },'mount',false,t===type&&j===target,`data-slot="${t}:${j}" title="${label}"`);
  };
  const group=t=>l[t+'s'].map((i,j)=>slotButton(t,i,j)).join('');
  const tiles=t=>items[t].map((item,i)=>{
   if(!stock[t][i])return '';
   const free=available(l,t,i);
   const caption=item.damage?item.damage+' DMG':fmt(item.capacity)+' SP';
   return btn(moduleArt(t,i)+'<b>'+free+'</b><small>'+caption+'</small>',()=>{
    const j=t==='laser'?slot:shieldSlot;
    if(free&&l[t+'s'][j]!==i){pick=[t,i];install(t,i,j)}
    else if(!free){
     const used=l[t+'s'].indexOf(i);if(used<0)return render('Modul ist einer Drohne zugewiesen');
     if(t==='laser')slot=used;else shieldSlot=used;
     mark(t,i);
    }else mark(t,i);
   },'part'+(!free?' assigned':''),false,type===t&&n===i,`draggable="${!!free}" data-part="${t}:${i}" title="${item.name} · ${free} frei"`);
  }).join('');
  const repair=btn('Reparieren · '+Math.ceil((1-p.hp/p.maxHP)*bot.seconds)+' s',service,'ice',p.hp>=p.maxHP);
  const charge=btn('Roboter',()=>{item=offerId('repair',p.repairTier);go('outlet')},'ice');
  const ship=rack(s.name.split(' ')[0],'<div class="preview">'+shipArt(s.id)+'<small>'+s.role+'</small></div>'+
   row('Hülle',fmt(p.hp)+' / '+fmt(p.maxHP))+meter(p.hp,p.maxHP)+
   row('Schild',fmt(p.shield)+' / '+fmt(p.maxShield))+meter(p.shield,p.maxShield)+
   row('Laser / Sek.',fmt(dps(p.loadout.lasers,s.power)))+row('Tempo',speedOf(s)+' u/s')+
   row('Frachtraum',r.total()+' / '+p.cargoLimit)+'<div class="service">'+repair+charge+'</div>','craft');
  const fitted=rack('Ausrüstung',group('laser')+group('shield')+
   btn(moduleArt('drive',p.drives)+'<span><small>Antriebe · '+p.drives+' / 10</small>'+engineFor(p.drives).name+' · '+speedOf(s,p.drives)+' u/s</span>',()=>{item=offerId('drive',Math.min(10,p.drives+1));go('outlet')},'mount')+
   btn(moduleArt('repair',p.repairTier)+'<span><small>Reparatur · '+bot.seconds+' s</small>'+bot.name+'</span>',()=>{item=offerId('repair',p.repairTier);go('outlet')},'mount')+
   btn((l.drones?robot(Math.max(0,p.role)):'<i>+</i>')+'<span><small>Drohne 01</small>'+(l.drones?drones[p.role]?.name||'Verband':'Zur Werkstatt')+'</span>',()=>go('drones'),'mount'),'slots');
  const inventory=rack('Inventar · frei','<h4>Laser</h4><div class="parts">'+tiles('laser')+'</div><h4>Schilde</h4><div class="parts">'+tiles('shield')+
   '</div><h4>Munition</h4><div class="stock">'+[['ammo','Zellen',p.ammo,offerId('ammo')],['rockets','Raketen',p.rockets,offerId('rockets')]].map(([t,name,v,index])=>
    btn(moduleArt(t)+name+'<b>'+fmt(v)+'</b>',()=>{item=index;go('outlet')})).join('')+'</div>','inventory');
  const action=equipped&&l[type+'s'][1]>=0?btn('Entfernen',()=>{pick=[type,0];install(type,-1,target)},'ice'):btn(equipped?'Eingebaut':'Ausrüsten',()=>install(type,n,target),'ice',equipped);
  return grid(ship,fitted,inventory,`<div class="detail">${moduleArt(type,n)}<strong>${a.name}</strong>${a.damage?a.damage+' DMG · '+a.range+' u':fmt(a.capacity)+' SP · '+a.block+' % · '+a.charge+' s'}<span>Platz ${target+1}</span>${action}</div>`);
 }

 function profile(id,count){
  const d=drones[id],w=wingStats(id,count,p.loadout.formation);
  return row(d.job,'Stufe '+d.level)+(d.perk?row('Effekt',d.perk):'')+
   (w.droneDamage?row('Salve · '+count+'×',w.droneDamage+' DMG / '+String(w.period).replace('.',',')+' s')+row('Reichweite',w.range+' u'):'')+
   (w.hp?row('Hülle','+'+w.hp+' HP'):'')+(w.sp?row('Schild','+'+w.sp+' SP'):'');
 }
 let selectedSlot=0;
 function sockets(){
  const l=p.loadout;
  const change=m=>{
   const slots=Array.from({length:p.wing},(_,i)=>l.slots[i]??null);
   slots[selectedSlot]=m;
   const next={...l,slots};
   if(!valid(next))return render('Modul bereits belegt');
   fit(next);done(m?'Drohnenmodul montiert':'Modul zurück im Inventar');
  };
  const mounted=l.slots[selectedSlot];
  const options=['laser','shield'].flatMap(t=>items[t].map((item,i)=>available(l,t,i)>0?
   btn(moduleArt(t,i)+item.name,()=>change({type:t,id:i}),'ice'):'')).join('');
  return '<div class="sockets"><h4>Drohnenplätze · Verband</h4><div class="slotTabs">'+
   Array.from({length:p.wing},(_,i)=>btn(String(i+1)+(l.slots[i]?' ●':''),()=>{selectedSlot=i;render()},'ice',false,i===selectedSlot)).join('')+
   '</div>'+row('Platz '+(selectedSlot+1),mounted?items[mounted.type][mounted.id].name:'Frei')+
   (mounted?btn('Modul lösen',()=>change(null),'ice'):'')+
   (options||'<p>Freie Laser und Schilde aus dem Hangar erscheinen hier.</p>')+'</div>';
 }
 function workshop(){
  const built=p.bots.includes(role),l=p.loadout,d=drones[role],locked=rank(p.xp).level<d.level;
  const need=[[3,6],[2,3]],ready=need.every(([i,n])=>cargo[i]>=n);
  const enabled=p.role===role&&l.drones>0;
  const shop=()=>{item=offerId('drone',role);go('outlet')};
  const action=built||role<3?btn(enabled?'Einlagern':built?'Aktivieren':locked?'Ab Stufe '+d.level:'Fertigen',()=>{
    if(!built){if(locked||!ready||role>=3)return;need.forEach(([i,n])=>cargo[i]-=n);p.bots.push(role)}
    p.role=enabled?-1:role;
    fit({...l,drones:enabled?0:p.wing});done(enabled?'Drohne eingelagert':d.name+' aktiv');
   },'ice',!built&&(locked||!ready)):'';
  return grid(
   '<div class="showcase well">'+(role===0?picture('studio/detail.webp'):robot(role))+'<div class="caption"><small>'+d.job+'</small>'+d.name+'</div></div>',
   '<div class="robots">'+drones.map(({name,level,job},i)=>btn('<span>'+name+'</span>'+robot(i)+'<small>'+(p.role===i&&l.drones?'Aktiv':p.bots.includes(i)?'Lager':'Lv. '+level)+'</small>',()=>{role=i;render()},'tile'+(level>rank(p.xp).level&&!p.bots.includes(i)?' gated':''),false,i===role,'title="'+job+'"')).join('')+'</div>',
   rack(d.name,profile(role,p.wing)+row('Verband',p.wing+' × '+d.name)+
     (built?row('Status',enabled?'Aktiv':'Im Lager'):role<3?need.map(([i,n])=>row(rock(i)+minerals[i],cargo[i]+' / '+n)).join(''):row('Preis',cr(d.price)))+
     action+(!built?btn('Im Shop ansehen',shop,'ice'):'')+btn('Verband erweitern',()=>{item=offerId('wing');go('outlet')},'ice')+
     (role<3&&!built?btn('Zum Handel',()=>go('trade'),'ice'):'')+(enabled?sockets():'')),
   '<div class="detail well"><strong>Formation</strong>'+formations.map((name,i)=>btn(name,()=>{fit({...l,formation:i});done('Formation geändert')},'ice',false,l.formation===i)).join('')+
   '<span>'+['Ohne Bonus','+25 % Drohnenschaden','+5 Pkt. Absorption · max. 96 %'][l.formation]+'</span></div>'
  );
 }
 function weapons(){
  const {type,name,n,item:a,cost,conditions,count,category}=product(item,p,cargo);
  const tabs=[['Laser',0],['Schilde',offerId('shield')],['Munition',offerId('ammo')],['Drohnen',offerId('drone')],['Verband',offerId('wing')],['Roboter',offerId('repair')],['Antriebe',offerId('drive',Math.min(10,p.drives+1))]];
  const art=(t,j)=>t==='wing'?robot(Math.max(0,p.role)):moduleArt(t,j);
  const secs=x=>String(x).replace('.',',')+' s';
  const swap=(old,val,unit)=>old===val?val+unit:old+' → '+val+unit;
  const h=active(),power=h.power;
  const gunSlot=p.loadout.lasers[1]<0?1:slot;
  const next=p.loadout.lasers.slice();next[gunSlot]=n;
  const shieldStats=()=>{
   const ids=p.loadout.shields.slice(),slot=ids[1]===-1?1:shieldSlot;
   ids[slot]=n;
   const projected=calculate({...p.loadout,shields:ids},p.role);
   return row('Kapazität','+'+fmt(a.capacity)+' SP')+row('Absorption',a.block+' %')+
    row('Vollladung',secs(a.charge))+row('Gesamt · Platz '+(slot+1),swap(p.maxShield,Math.round(projected.shield*fleet.shield),' SP'));
  };
  const info={
   laser:()=>row('Schaden · Takt',a.damage+' · '+secs(a.period))+row('Reichweite',a.range+' u')+
    row('Laser / Sek. · Platz '+(gunSlot+1),swap(dps(p.loadout.lasers,power),dps(next,power),''))+
    row('Treffer',a.bonus==='shield'?'+35 % gegen Schild':a.bonus==='hull'?'+35 % ohne Schild':a.range>=59?'Distanzfeuer':a.period<.5?'Schnellfeuer':'Standard'),
   shield:shieldStats,
   repair:()=>row('Volle Reparatur',swap(repairBots[p.repairTier].seconds,repairBots[n].seconds,' s'))+
    row('Nach Treffer',secs(repairBots[n].delay))+row('Einsatz','Im Stand · Taste 3'),
   drive:()=>row('Antrieb',n+' / 10')+row('Tempo · '+h.name.split(' ')[0],swap(speedOf(h,p.drives),speedOf(h,n),' u/s'))+
    row('Beschleunigung',engineFor(n).accel+' u/s²')+row('Schub [Shift]',engineFor(n).boost?Math.round(speedOf(h,n)*1.55)+' u/s · '+secs(engineFor(n).boost):'Ab Antrieb 4'),
   drone:()=>profile(n,p.wing)+row('Beim Kauf','Sofort aktiv'),
   wing:()=>row('Verband',n+' Drohnen')+(p.role>=0?profile(p.role,n):row('Pro Typ','Ein Modell aktiv'))
  };
  return grid(
   '<div class="subnav">'+tabs.map(([k,j])=>btn(k,()=>{item=j;render()},'ice',false,product(j,p,cargo).category===category)).join('')+'</div>',
   '<div class="weapons cat-'+category+'">'+offers.map(([t,index],i)=>{
    const o=product(i,p,cargo);
    if(o.category!==category)return '';
    const equipped=t==='drive'?p.drives===index:t==='repair'?p.repairTier===index:t==='laser'?p.loadout.lasers.includes(index):t==='shield'?p.loadout.shields.includes(index):t==='wing'?p.wing===index:t==='drone'&&p.role===index;
    const badge=equipped?'Aktiv':o.conditions.includes('Im Besitz')?'Inklusive':o.level>1?'Lv. '+o.level:'';
    const metric=t==='drive'?speedOf(h,index)+' u/s':t==='repair'?secs(repairBots[index].seconds):t==='laser'?dps([index],power)+'/s':t==='shield'?items.shield[index].capacity+' SP':t==='drone'?drones[index].job:'';
    return btn('<span>'+o.name+'</span>'+art(t,index)+'<small>'+cr(o.cost)+'</small><em>'+badge+'</em><i>'+metric+'</i>',()=>{item=i;render()},'tile'+(o.level>rank(p.xp).level?' gated':'')+(equipped?' installed':''),false,i===item,'title="'+o.name+' · Stufe '+o.level+'"');
   }).join('')+'</div>',
   rack(name,'<div class="preview">'+art(type,n)+'</div>'+(info[type]?.()??row('Menge',n))+row('Preis',cr(cost))+(a?.units?row(minerals[a.ore],a.units):'')+
    (['repair','drive'].includes(type)?'':row('Bestand',fmt(count)))+'<p>'+conditions.join(' · ')+'</p>'+
    (category==='supply'?btn('Spezialmunition',()=>go('arsenal'),'ice'):'')+
    '<div class="purchase">'+btn('Kaufen',()=>done(purchase(item,p,cargo,fit)),'ice',!!conditions.length)+
    (type==='drone'&&count&&p.role!==n?btn('Aktivieren',()=>{p.role=n;fit({...p.loadout,drones:p.wing});done(name+' aktiv')},'ice'):'')+
    (a&&available(p.loadout,type,n)>0?
     [0,1].map(j=>btn('Platz '+(j+1),()=>{pick=[type,n];install(type,n,j)},'ice',p.loadout[type+'s'][j]===n)).join(''):'')+'</div>')
  );
 }
 function trade(){
  const level=rank(p.xp).level;
  const sale=Math.floor(values[ore]*fleet.sale),price=buyPrices[ore];
  const available=cargo[ore]+bank[ore],space=p.cargoLimit-r.total();
  const recipe=(label,need,output,xp)=>btn(label,()=>{
   need.forEach(([i,v])=>cargo[i]-=v);
   if(output!==null)cargo[output]++;else p.credits+=155;
   p.xp+=xp;done('Auftrag erfüllt · +'+xp+' EP');
  },'ice',need.some(([i,v])=>cargo[i]<v));
  return grid(
   '<section class="market-grid">'+minerals.map((name,i)=>{
    const unit=Math.floor(values[i]*fleet.sale);
    return btn('<span>'+name+'</span>'+rock(i)+'<b>'+cargo[i]+' + '+bank[i]+'</b><small>'+(i===3?'NPC-Beute':level<oreLevel[i]?'Lv. '+oreLevel[i]:cr(unit))+'</small>',()=>{ore=i;qty=1;render()},level<oreLevel[i]&&!cargo[i]&&!bank[i]?'tile gated':'tile',false,i===ore,'title="'+name+' · Verkaufspreis pro Stück"');
   }).join('')+'</section>',
   rack('Laderaum',row('Schiff',r.total()+' / '+p.cargoLimit)+meter(r.total(),p.cargoLimit)+row('Lager',sum(bank)+' / 180')+meter(sum(bank),180)+deposit()+
    btn('Auslagern × '+qty,()=>{bank[ore]-=qty;cargo[ore]+=qty;done('Fracht in den Laderaum geladen')},'ice',qty>bank[ore]||space<qty)),
   rack('Handel · '+minerals[ore],row('Verfügbar',available+' Stück')+
    '<div class="amount">'+btn('−',()=>{qty--;render()},'ice',qty<=1)+'<strong>'+qty+'</strong>'+btn('+',()=>{qty++;render()},'ice',qty>=260)+btn('Alle',()=>{qty=available||1;render()},'ice')+'</div>'+
    (ore===3?'<p>Nur durch Abschüsse · direkt in die Fracht</p>':btn(level<oreLevel[ore]?'Kauf ab Stufe '+oreLevel[ore]:'Kaufen · '+cr(qty*price),()=>{if(ore===3||level<oreLevel[ore])return;p.credits-=qty*price;cargo[ore]+=qty;done('Ware im Laderaum')},'ice',level<oreLevel[ore]||p.credits<qty*price||space<qty))+
    btn('Verkaufen · '+cr(qty*sale),()=>{const v=Math.min(qty,cargo[ore]);cargo[ore]-=v;bank[ore]-=qty-v;p.credits+=qty*sale;qty=1;done('Ware verkauft')},'ice',available<qty)),
   rack('Veredelung',recipe(rock(5)+'1 Glazion + 2 Gold → Dunkelglas',[[4,1],[1,2]],5,12)+recipe(picture('studio/gem2.webp')+'2 Platin + 2 Gold → Iridium',[[0,2],[1,2]],2,16)+recipe(rock(6)+'1 Iridium + 2 Dunkelglas → Legierung',[[2,1],[5,2]],6,32)+recipe(rock(3)+'4 Schrott + 2 Glazion → 155 CR',[[3,4],[4,2]],null,36)+
    '<div class="infusion"><h4>Erzverstärkung · 120 s Flugzeit</h4>'+Object.entries(boosts).map(([k,b])=>
     btn(b.title+' +'+b.bonus+' % · '+(p.boosts[k]?Math.ceil(p.boosts[k])+' s':'1 '+minerals[b.ore]),()=>{
      if(activate(p,cargo,k))done(b.title+' verstärkt');
     },'ice',!!p.boosts[k]||cargo[b.ore]<1)).join('')+'</div>','recipes')

  );
 }
 function chart(){
  const maps=catalog.sectors,s=maps[sector],level=rank(p.xp).level;
  const path=course(current(),sector,fleet.home,level);
  const preview=m=>'<div style="filter:hue-rotate('+m.hue+'deg)">'+picture('backgrounds/'+m.background+'.webp')+'</div>';
  const entries=maps.map((m,i)=>{
   const need=gateLevel(fleet.home,i);
   return btn(preview(m)+'<b>'+m.code+'</b><small>'+(i===current()?'Hier':'Lv. '+need)+'</small>',
    ()=>{sector=i;render()},'starNode'+(need>level?' gated':'')+(i===current()?' here':''),false,i===sector,'title="'+m.name+'"');
  });
  const lanes=['Aegis','Vantar','Nexus','Kampfzone'].map((name,k)=>
   '<section><h4>'+name+'</h4>'+entries.filter((_,i)=>i>=21?k===3:i%3===k).join('')+'</section>');
  return grid('<div class="starLanes well">'+lanes.join('')+'</div>',
   rack(s.code+' · '+s.name,preview(s)+row('Sektor',s.width+' × '+s.height)+row('Patrouillen',s.npcCount)+
    '<h4>Erzvorkommen</h4><p>'+[...new Set(s.ores)].map(i=>minerals[i]).join(' · ')+'</p>'+
    '<h4>Direkte Portale</h4><p>'+s.links.map(i=>maps[i].code).join(' · ')+'</p>'+
    (path?.length?'<p>'+[current(),...path].map(i=>maps[i].code).join(' → ')+'</p>':'')+
    btn(!path?'Ab Stufe '+gateLevel(fleet.home,sector):sector===current()?'Zum Dock fliegen':'Kurs zum Portal',()=>{close();route(sector)},'ice',!path),'atlasDetail'));
 }
 function contracts(){
  const l=p.journal,j=jobs[focusJob],i=focusJob;
  const complete=l.counts[i]===j.goal,locked=!eligible(p,i,fleet.home);
  const target=catalog.sectors[j.map];
  const order=jobs.map((_,k)=>k).sort((a,b)=>weight(a)-weight(b));
  function weight(k){
   if(l.paid[k])return 5;
   if(l.active===k)return 0;
   if(!eligible(p,k,fleet.home))return 4;
   if(k<3)return 1;
   return jobs[k].map===current()?2:3;
  }
  return grid(rack('Aufträge · '+l.paid.filter(Boolean).length+' / '+jobs.length,order.map(k=>{
   const job=jobs[k],open=eligible(p,k,fleet.home);
   const tag=l.paid[k]?'Erledigt':l.counts[k]===job.goal?'Abholen':l.active===k?'Aktiv':open?l.counts[k]+' / '+job.goal:k<3?'Einführung':'Lv. '+gateLevel(fleet.home,job.map);
   return btn('<b>'+job.title+'</b><small>'+tag+'</small><span>'+job.text+'</span>',()=>{focusJob=k;render()},'jobCard'+(!open?' gated':''),false,k===i);
  }).join(''),'jobList'),
  rack(j.title,(target?picture('backgrounds/'+target.background+'.webp'):'')+
   '<h4>'+(target?target.name:'Flugschule')+'</h4><p>'+j.text+'</p>'+
   row('Fortschritt',l.counts[i]+' / '+j.goal)+meter(l.counts[i],j.goal)+row('Erfahrung',fmt(j.xp)+' EP')+row('Prämie',cr(j.cr))+
   (l.paid[i]?'<p>Prämie erhalten</p>':complete?btn('Belohnung abholen',()=>{
    if(!claim(p,i))return;
    if(l.active>=0)focusJob=l.active;
    done('+'+j.xp+' EP · +'+cr(j.cr));
   },'ice'):btn(locked?(target?'Ab Stufe '+gateLevel(fleet.home,j.map):'Vorigen Auftrag abschließen'):l.active===i?'Aktiv':'Auftrag annehmen',()=>{
    if(!eligible(p,i,fleet.home))return;
    l.active=i;done('Auftrag aktiv · '+j.text);
   },'ice',locked||l.active===i))+
   (target&&j.map!==current()&&accessible(p,fleet.home,j.map)?btn('Kurs setzen',()=>{close();route(j.map)},'ice'):'')+
   '<p>Beim Wechsel bleibt dein Fortschritt erhalten. Nur der aktive Auftrag zählt.</p>','jobInfo'));
 }
 function arsenal(){
  return Object.entries(families).map(([family,keys])=>rack(family==='laser'?'Laserzellen':'Raketen',keys.map(k=>{
   const r=rounds[k],stock=quantity(p,k),active=p.mag[family]===k,locked=rank(p.xp).level<r.level;
   return '<section class="roundItem'+(locked?' gated':'')+'">'+(family==='rocket'?picture('foundry/'+k+'.webp'):'')+row(r.title+' · '+r.label,fmt(stock))+
    '<small>'+(k==='drain'?'Überträgt Schildenergie, kein Hüllenschaden':r.mult+'× Schaden')+'</small>'+
    (r.cost?btn(locked?'Ab Stufe '+r.level:r.qty+' Stück · '+cr(r.cost)+(r.ore?' + 1 '+minerals[r.ore]:''),()=>{
     if(buy(p,cargo,k))done(r.title+' gekauft');
    },'ice',locked||p.credits<r.cost||!!r.ore&&!cargo[r.ore]):btn('Zum Shop',()=>{item=offerId(k);go('outlet')},'ice'))+
    btn(active?'Aktiv':'Laden',()=>{p.mag[family]=k;done(r.title+' geladen')},'ice',active||locked||!stock)+'</section>';
  }).join(''))).join('');
 }
 let page=0,focus=0;
 const groups=[
  ['Schiffe',ships.map(h=>[h.id,h.name.split(' //')[0],h.role+' · Stufe '+h.level])],
  ['Gegner',npcTypes.map((n,i)=>['hunter'+i,n.name,(n.boss?'Kommandoschiff':'Patrouille')+' · '+n.speed+' u/s'])],
  ['Portale',['Orion','Crimson','Viridian'].map((name,i)=>['gate'+i,name,'Sprungtor · '+['A','V','N'][i]+'-Sektoren'])],
  ['Raketen',families.rocket.map(k=>[k,rounds[k].title,rounds[k].label+' · '+rounds[k].mult+'× Schaden'])],
  ['Roboter',repairBots.map((b,i)=>['repair'+i,b.name,'Volle Reparatur · '+b.seconds+' s'])],
  ['Bergung',[['salvage','Schrottbehälter','Nach dem Abschuss anklicken · 1 Schrott']]]
 ];
 function archive(){
  const [label,list]=groups[page], [id,title,sub]=list[focus];
  const art=id=>picture('foundry/'+id+'.webp');
  const move=delta=>{focus=(focus+delta+list.length)%list.length;render()};
  return '<div class="subnav">'+groups.map(([name],i)=>btn(name,()=>{page=i;focus=0;render()},'ice',false,page===i)).join('')+'</div>'+
   '<div class="catalogue" style="--cols:'+Math.min(3,list.length)+';--rows:'+Math.ceil(list.length/3)+'">'+
   list.map(([key,name],i)=>btn(art(key)+'<span>'+name+'</span>',()=>{focus=i;render()},'tile',false,i===focus)).join('')+'</div>'+
   '<div class="modelStage"><h3>'+title+'</h3><span>'+sub+'</span>'+art(id)+
   '<div>'+btn('‹',()=>move(-1),'ice',list.length===1,false,'aria-label="Voriges Modell"')+
   '<b>'+label+'　'+(focus+1)+' / '+list.length+'</b>'+
   btn('›',()=>move(1),'ice',list.length===1,false,'aria-label="Nächstes Modell"')+'</div></div>';
 }
 $('archiveKey').onclick=()=>go('archive');
 const views={archive,jobs:contracts,arsenal,overview,fleet:shipyard,fitting,trade,drones:workshop,outlet:weapons,chart};
 const nav=$('dockNav');
 const quick=$('dockTools');
 const links=[['Aufträge','jobs'],['Übersicht','overview'],['Hangar','fitting'],['Handel','trade'],['Drohnen','drones'],['Shop','outlet'],['Karte','chart']];
 quick.innerHTML=links.map(([name,k])=>'<button data-tab="'+k+'">'+icon(k==='overview'?'berth':k)+name+'</button>').join('');
 const sections=[['Schiffe','fleet'],['Ausrüstung','fitting'],['Drohnen','drones'],['Laser','laser',0],['Munition','supply',offerId('ammo')],['Schilde','shield',offerId('shield')],['Antriebe','drive',offerId('drive',3)],['Roboter','repair',offerId('repair')],['Veredelung','trade']];
 nav.innerHTML=sections.map(([name,k,j])=>'<button class="tab" data-tab="'+k+'" '+(j!=null?'data-offer="'+j+'"':'')+'>'+name+'</button>').join('');
 quick.onclick=nav.onclick=e=>{
  const b=e.target.closest('[data-tab]');if(!b)return;
  if(b.dataset.offer!=null){item=b.dataset.tab==='drive'?offerId('drive',Math.min(10,p.drives+1)):+b.dataset.offer;go('outlet')}else go(b.dataset.tab);
 };
 host.onclick=e=>{const b=e.target.closest('[data-run]');if(b&&!b.disabled)actions[+b.dataset.run]?.()};
 host.ondragstart=e=>{const b=e.target.closest('[data-part]');if(b)e.dataTransfer.setData('text/plain',b.dataset.part)};
 host.ondragover=e=>{if(e.target.closest('[data-slot]'))e.preventDefault()};
 host.ondrop=e=>{
  e.preventDefault();const dest=e.target.closest('[data-slot]');if(!dest)return;
  const [type,j]=dest.dataset.slot.split(':'),[t,i]=e.dataTransfer.getData('text/plain').split(':');
  if(type===t&&items[t]?.[+i]){pick=[t,+i];install(t,+i,+j)}
 };
 function render(msg=''){
  gauges(p);actions=[];
  $('sectionName').textContent=areas[tab];
  $('eqMessage').textContent=msg||({archive:'Modellarchiv · Alle Baureihen ansehen, auch vor der Freischaltung.',jobs:'Auftrag wählen · Mit Q im Flug öffnen',arsenal:'Klicke im Flug auf Laser oder Raketentyp, um zwischen gefüllten Vorräten zu wechseln.',overview:'Aktives Schiff · '+repairBots[p.repairTier].name+' an Bord',fitting:'Platz wählen und freies Modul anklicken oder hineinziehen.',fleet:'Vergleich mit deinem aktiven Schiff',trade:'Schiff + Lager · Verkaufspreis pro Stück · Veredelung nutzt die Fracht im Schiff',chart:'Sektor auswählen und Kurs setzen',outlet:product(item,p,cargo).category==='shield'?'Zwei Generatoren teilen sich Absorption und Ladezeit im Mittel. Die Ladung beginnt 5 s nach dem letzten Treffer.':'Laser und Schilde im Hangar einbauen. Drohnen, Antriebe und Roboter werden automatisch aktiviert.',drones:'Ein Modell pro Verband · Die ersten drei Modelle kannst du auch aus Erz fertigen.'}[tab]);
  for(const b of quick.children)b.setAttribute('aria-pressed',String(b.dataset.tab===tab));
  const area=tab==='outlet'?product(item,p,cargo).category:tab;
  for(const b of nav.children)b.setAttribute('aria-pressed',String(b.dataset.tab===area));
  const old=host.className==='jobs'?host.firstElementChild?.scrollTop:0;
  host.className=tab;host.innerHTML=views[tab]();
  if(tab==='jobs'&&old)host.firstElementChild.scrollTop=old;
  if(['overview','fitting','fleet'].includes(tab)){
   const h=tab==='fleet'?ships[hull]:active();
   const panel=host.querySelector(tab==='overview'?'.berthView':'.preview');
   showroom(panel,h.id,p.loadout.lasers);
  }
 }
 return go;
}
