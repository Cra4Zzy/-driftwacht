import { hullOf, available, stats, support, credits } from '../equipment.js?v=108'
import { ships, modules, ammunition, rockets, orePrices, uridium, title, level as levelOf } from '../daten.js?v=108'
import { rounds } from '../encounter.js?v=108'
import { catalogue, maximum, isAmmo } from '../hangar-catalog.js?v=108'
import { jobs, ores, recipes, capacity, stepText } from './profile.js?v=108'
export const fmt = (n) => Math.round(n).toLocaleString('de-DE')
export const pages = { werft: 'Werft', auftraege: 'Aufträge', handel: 'Handel', labor: 'Labor', hilfe: 'Hilfe' }
// Shipyard sections with their shelf in the catalogue.
export const sections = {
  uebersicht: ['Übersicht'],
  ausruestung: ['Ausrüstung'],
  schiffe: ['Schiffe', 'Ships'],
  drohnen: ['Drohnen', 'Drones'],
  waffen: ['Laser', 'Weapons'],
  munition: ['Munition', 'Ammunition'],
  generatoren: ['Generatoren', 'Engines'],
  extras: ['Extras', 'Extras'],
}
const money = (item, n = 1) =>
  item.price ? (item.price * n).toLocaleString('de-DE') + ' ' + (item.unit === 'Credits' ? 'Credits' : uridium) : 'kostenlos'
const art = (id) => `<i class="sym" style="background-image:url(assets/module/${id}.webp)"></i>`
const model = (id, size = 640) => `<canvas width="${size}" height="${size}" data-model="${id}"></canvas>`
const bar = (label, value, max, note = fmt(value), was) =>
  `<div class="wert"><span>${label}</span><s style="--w:${Math.min(100, (100 * value) / max)}%${was === undefined ? '' : `;--m:${Math.min(100, (100 * was) / max)}%`}"${was === undefined ? '' : ' class="mit"'}></s><b>${note}</b></div>`
export const products = (e, section) => catalogue(e)[sections[section][1]]

export function chassis(e, s, home) {
  const p = e.gear.profile
  const data = [
    ['Level', levelOf(p.xp)],
    ['Erfahrung', fmt(p.xp)],
    ['Ehre', fmt(p.honor)],
    ['Credits', fmt(credits(e))],
    [uridium, fmt(p.uri)],
  ]
  return `<div class="halle">
  <header class="platte kopfleiste">
   <div class="marke">${title}<small>Werft ${{ mars: 'Mars', erde: 'Erde', venus: 'Venus' }[home] || ''}</small></div>
   <nav aria-label="Bereiche">${Object.entries(pages)
     .map(([id, label]) => `<button data-page="${id}" aria-pressed="${s.page === id}"><i></i>${label}</button>`)
     .join('')}</nav>
   <dl>${data.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>
   <div class="ab"><button data-start class="start">Starten</button><button data-logout class="still">Abmelden</button></div>
  </header>
  <main class="flur ${s.page}">${
    s.page === 'werft'
      ? `<nav class="platte regal" aria-label="Werft">${Object.entries(sections)
          .map(([id, [label]]) => `<button data-section="${id}" aria-pressed="${s.section === id}"><i></i>${label}</button>`)
          .join('')}</nav>`
      : ''
  }${view(e, s)}</main></div><dialog></dialog>`
}
function view(e, s) {
  if (s.page === 'auftraege') return quests(e, s)
  if (s.page === 'handel') return trade(e)
  if (s.page === 'labor') return lab(e, s)
  if (s.page === 'hilfe') return help()
  if (s.section === 'uebersicht') return overview(e)
  if (s.section === 'ausruestung') return equipment(e, s)
  return shop(e, s)
}
function overview(e) {
  const g = e.gear,
    p = g.profile,
    hull = hullOf(g),
    a = stats(g),
    absorb = a.shield ? Math.round(support(g).absorption * 100) : 0,
    bays = g.sets[g.active].drones.filter(Boolean)
  const active = Object.entries(p.active)
  return `<section class="platte buehne gross"><h1>${hull.name}</h1>${model(p.ship, 1024)}</section>
  <section class="platte daten"><h2>Zustand</h2>
   ${bar('Hülle', e.pilotHull, hull.hull, fmt(e.pilotHull) + ' / ' + fmt(hull.hull))}
   ${bar('Schild', e.pilotShield, a.shield || 1, a.shield ? fmt(e.pilotShield) + ' / ' + fmt(a.shield) : 'keiner')}
   ${bar('Laderaum', p.hold.slice(0, 6).reduce((x, y) => x + y, 0), hull.cargo, fmt(p.hold.slice(0, 6).reduce((x, y) => x + y, 0)) + ' / ' + fmt(hull.cargo))}
   ${bar('Munition', Object.keys(ammunition).reduce((n, id) => n + rounds(e, id), 0), hull.ammo, fmt(Object.keys(ammunition).reduce((n, id) => n + rounds(e, id), 0)) + ' / ' + fmt(hull.ammo))}
   ${bar('Raketen', Object.values(p.rockets).reduce((x, y) => x + y, 0), hull.rockets, fmt(Object.values(p.rockets).reduce((x, y) => x + y, 0)) + ' / ' + fmt(hull.rockets))}
   <h2>Konfiguration ${g.active + 1}</h2>
   <dl class="liste"><div><dt>Laser</dt><dd>${a.cost} von ${hull.lasers}</dd></div><div><dt>Schaden pro Schuss</dt><dd>${fmt(a.damage)}</dd></div>
   <div><dt>Tempo</dt><dd>${a.speed}</dd></div><div><dt>Treffer auf Schild / Hülle</dt><dd>${absorb} / ${100 - absorb} %</dd></div>
   <div><dt>Drohnen</dt><dd>${bays.length} von ${hull.drones}</dd></div><div><dt>Abschüsse</dt><dd>${fmt(e.kills)}</dd></div></dl>
   <h2>Aufträge</h2>${
     active.length
       ? `<ul class="kurz">${active.map(([id, q]) => `<li>${jobs[id].name}<b>${q.count}/${jobs[id].steps[q.stage][1]}</b></li>`).join('')}</ul>`
       : '<p>Kein Auftrag aktiv.</p><button data-page="auftraege" class="still">Aufträge ansehen</button>'
   }</section>`
}
function slot(address, item) {
  const name = item?.name || (address.startsWith('store') ? 'Leerer Lagerplatz' : 'Freier Platz')
  return `<button class="platz${item ? ' voll' : ''}" data-slot="${address}" draggable="${!!item}" title="${name}${item ? ' · ' + item.label : ''}" aria-label="${name}">${item ? art(item.type) + `<span>${item.name}</span>` : ''}</button>`
}
const groups = { lasers: 'Laser', generators: 'Generatoren', extras: 'Extras' }
function equipment(e, s) {
  const g = e.gear,
    set = g.sets[g.active],
    stock = available(g),
    a = stats(g)
  const row = (key, list) => `<div class="plaetze">${list.map((it, i) => slot(key + ':' + i, it)).join('')}</div>`
  const fitted =
    s.mode === 'drohnen'
      ? set.drones
          .map((d, i) =>
            d
              ? `<section class="bucht">${art(d.length === 2 ? 'iris' : 'flax')}<div><h3>Drohne ${i + 1}</h3>${row('bay' + i, d)}</div></section>`
              : '',
          )
          .join('') || '<p>Du hast noch keine Drohnen. Im Regal „Drohnen“ gibt es welche.</p>'
      : Object.entries(groups)
          .map(([key, label]) => `<h3>${label}<small>${set[key].filter(Boolean).length} von ${set[key].length}</small></h3>${row(key, set[key])}`)
          .join('')
  const shelf = Object.entries(groups)
    .map(([key, label]) => {
      const list = stock.filter((it) => it.group === key)
      return `<h3>${label}<small>${list.length}</small></h3><div class="plaetze">${list.map((it) => slot('store:' + it.id, it)).join('') || slot('store', null)}</div>`
    })
    .join('')
  return `<section class="platte bord"><header class="schalter"><div>${[0, 1]
    .map((i) => `<button data-config="${i}" aria-pressed="${g.active === i}">Konfiguration ${i + 1}</button>`)
    .join('')}</div><div>${[
    ['schiff', hullOf(g).name],
    ['drohnen', 'Drohnen'],
  ]
    .map(([id, l]) => `<button data-mode="${id}" aria-pressed="${s.mode === id}">${l}</button>`)
    .join('')}</div></header>${fitted}
   <footer class="summe"><span>Schaden <b>${fmt(a.damage)}</b></span><span>Schild <b>${fmt(a.shield)}</b></span><span>Tempo <b>${a.speed}</b></span></footer></section>
  <section class="platte lager" data-store><h2>Lager</h2>${shelf}<p>Klicke oder ziehe ein Teil, um es ein- oder auszubauen.</p></section>`
}
const best = (key) => Math.max(...Object.values(ships).map((s) => s[key]))
function details(e, it) {
  if (it.ship) {
    const n = ships[it.id],
      o = hullOf(e.gear)
    return [['Hülle', 'hull'], ['Tempo', 'speed'], ['Laser', 'lasers'], ['Generatoren', 'generators'], ['Extras', 'extras'], ['Laderaum', 'cargo'], ['Raketen', 'rockets']]
      .map(([l, k]) => bar(l, n[k], best(k), fmt(n[k]), o[k]))
      .join('') + '<p class="legende">Der Strich zeigt dein jetziges Schiff.</p>'
  }
  const peer = (key) => Math.max(...Object.values(modules).map((m) => m[key] || 0)),
    m = modules[it.id]
  if (m?.damage) return bar('Schaden', m.damage, peer('damage'))
  if (m?.speed) return bar('Tempo', m.speed, peer('speed'), '+' + m.speed)
  if (m?.shield) return bar('Schild', m.shield, peer('shield')) + bar('Fängt ab', m.absorb * 100, 100, m.absorb * 100 + ' %')
  if (m?.repair) return bar('HP pro Minute', m.repair, peer('repair'))
  if (rockets[it.id]) return bar('Schaden bis', rockets[it.id].damage[1], 4000) + bar('Reichweite', rockets[it.id].range, 760)
  if (ammunition[it.id]) return bar(ammunition[it.id].leech ? 'Schildraub' : 'Schaden', ammunition[it.id].factor, 3, '× ' + ammunition[it.id].factor)
  return ''
}
// Say what is missing instead of only refusing.
function lack(e, it) {
  const wallet = it.unit === 'Credits' ? credits(e) : e.gear.profile.uri
  if (wallet < it.price) return 'Dir fehlen ' + (it.price - wallet).toLocaleString('de-DE') + ' ' + (it.unit === 'Credits' ? 'Credits' : uridium)
  return isAmmo(it.id) ? 'Magazin ist voll' : 'Kein Platz mehr'
}
const owned = (e, it) =>
  it.ship ? '' : isAmmo(it.id) ? (it.rocket ? e.gear.profile.rockets[it.id] : rounds(e, it.id)) : modules[it.id] ? e.gear.inventory.filter((m) => m.type === it.id).length : e.gear.sets[0].drones.filter((d) => d?.length === (it.id === 'iris' ? 2 : 1)).length
export const amounts = (max, step) => [...new Set([...[10, 100, 500, 1000, 5000].filter((n) => n < max && n % step === 0), max])].filter((n) => n > 0)
function shop(e, s) {
  const items = products(e, s.section),
    it = items[Math.min(s.index, items.length - 1)],
    max = maximum(e, it),
    ammo = isAmmo(it.id),
    n = ammo ? Math.min(s.amount || 100, max) || 0 : 1
  const have = owned(e, it)
  const label = it.owned ? 'Dein Schiff' : it.preview ? 'In Entwicklung' : !max ? lack(e, it) : 'Kaufen für ' + money(it, n)
  return `<section class="platte auslage"><div class="karten">${items
    .map(
      (x, i) =>
        `<button class="karteikarte${x.preview ? ' bald' : ''}" data-product="${i}" aria-pressed="${x === it}"><strong>${x.name}</strong>${x.ship ? (x.preview ? '<em>?</em>' : model(x.id, 256)) : art(x.id)}<span>${x.owned ? 'Dein Schiff' : x.preview ? 'In Entwicklung' : money(x)}</span></button>`,
    )
    .join('')}</div></section>
  <section class="platte pruefstand"><h1>${it.name}</h1><div class="buehne">${it.preview ? '<em>?</em>' : model(it.id)}</div>
   <p>${it.ship ? (it.preview ? 'Dieses Schiff bekommt gerade noch sein Modell.' : 'Ersetzt dein jetziges Schiff. Was nicht mehr passt, kommt ins Lager.') : it.description}</p>${details(e, it)}
   ${have !== '' ? `<p class="besitz">Im Besitz: <b>${fmt(have)}</b></p>` : ''}
   ${ammo && max ? `<div class="menge" role="group" aria-label="Menge">${amounts(max, it.price % 1 ? 2 : 1).map((v) => `<button data-amount="${v}" aria-pressed="${v === n}">${v === max ? 'Max. ' : ''}${fmt(v)}</button>`).join('')}</div>` : ''}
   <button data-buy class="start"${max && !it.owned && !it.preview ? '' : ' disabled'}>${label}</button></section>`
}
const rewardLabel = { xp: 'EP', honor: 'Ehre', credits: 'Credits', uri: uridium, ammo: 'Schuss ' + ammunition.ammo.name }
function quests(e, s) {
  const p = e.gear.profile,
    now = levelOf(p.xp),
    j = jobs[s.job],
    q = p.active[s.job],
    done = p.done.includes(s.job),
    locked = now < j.level,
    full = !q && Object.keys(p.active).length >= 3
  return `<section class="platte auslage"><h2>Aufträge<small>${Object.keys(p.active).length} von 3 aktiv</small></h2><div class="akten">${jobs
    .map((x, i) => {
      const state = p.done.includes(i) ? 'erledigt' : p.active[i] ? 'aktiv' : now < x.level ? 'ab Level ' + x.level : x.repeat ? 'wiederholbar' : 'offen'
      return `<button data-job="${i}" aria-pressed="${i === s.job}" class="${state.startsWith('ab ') ? 'gesperrt' : state}"><i></i>${x.name}<small>${state}</small></button>`
    })
    .join('')}</div></section>
  <section class="platte befehl"><h1>${j.name}</h1><p>${j.text}</p><h2>Ziele</h2><ol>${j.steps
    .map((st, i) => {
      const count = done || q?.stage > i ? st[1] : q?.stage === i ? q.count : 0
      return `<li class="${count >= st[1] ? 'fertig' : q?.stage === i ? 'jetzt' : ''}">${stepText(st, j)}<b>${count} / ${st[1]}</b></li>`
    })
    .join('')}</ol><h2>Belohnung</h2><ul class="lohn">${Object.entries(j.reward)
    .map(([k, v]) => `<li><b>${fmt(v)}</b>${rewardLabel[k]}</li>`)
    .join('')}</ul>
   <button data-accept class="start"${done || locked || full ? ' disabled' : ''}>${done ? 'Erledigt' : locked ? 'Ab Level ' + j.level : q ? 'Auftrag abbrechen' : full ? 'Höchstens drei zugleich' : 'Annehmen'}</button></section>`
}
const stone = (i) => `<i class="erz e${i}"></i>`
function trade(e) {
  const p = e.gear.profile,
    worth = p.hold.reduce((sum, n, i) => sum + n * orePrices[i], 0)
  return `<section class="platte breit"><h1>Erzbörse</h1><p>Verkaufe, was in deinem Laderaum liegt. Im Flug geht das auch direkt an der Station.</p><table><thead><tr><th>Erz</th><th>Im Laderaum</th><th>Preis pro Stück</th><th>Wert</th><th></th></tr></thead><tbody>${ores
    .map(
      (name, i) =>
        `<tr><td>${stone(i)}${name}</td><td>${fmt(p.hold[i])}</td><td>${orePrices[i] ? fmt(orePrices[i]) + ' Credits' : 'nicht handelbar'}</td><td>${orePrices[i] ? fmt(p.hold[i] * orePrices[i]) : '–'}</td><td><button data-sell="${i}" class="still"${p.hold[i] && orePrices[i] ? '' : ' disabled'}>Verkaufen</button></td></tr>`,
    )
    .join('')}</tbody></table><button data-sell="all" class="start"${worth ? '' : ' disabled'}>${worth ? 'Alles verkaufen für ' + fmt(worth) + ' Credits' : 'Laderaum ist leer'}</button></section>`
}
const uses = { laser: 'Laser', rocket: 'Raketen', speed: 'Antrieb', shield: 'Schilde' }
export const effect = (ore, key) => (['laser', 'rocket'].includes(key) ? { 3: 15, 5: 30 } : { 4: 10, 5: 20 })[ore]
function lab(e, s) {
  const p = e.gear.profile
  const left = (key) => {
    const b = p.boost[key]
    if (!b) return 'nicht verstärkt'
    const n = ['laser', 'rocket'].includes(key) ? b.left : Math.ceil((b.left - Date.now()) / 60000)
    return n > 0 ? `+${effect(b.ore, key)} % für ${fmt(n)} ${['laser', 'rocket'].includes(key) ? 'Schuss' : 'Minuten'}` : 'nicht verstärkt'
  }
  return `<section class="platte raffinerie"><h1>Raffinerie</h1><div class="rohstoff">${[0, 1, 2, 6].map((i) => `<span>${stone(i)}${ores[i]}<b>${fmt(p.hold[i])}</b></span>`).join('')}</div>${[3, 4, 5]
    .map((i) => {
      const max = capacity(p, i)
      return `<article>${stone(i)}<div><h3>${ores[i]}<small>${fmt(p.hold[i])} vorhanden</small></h3><p>${Object.entries(recipes[i])
        .map(([id, n]) => `<span class="${p.hold[id] >= n ? '' : 'fehlt'}">${n} ${ores[id]}</span>`)
        .join(' + ')}</p></div><button data-produce="${i}:1" class="still"${max ? '' : ' disabled'}>1 herstellen</button><button data-produce="${i}:${max}" class="still"${max > 1 ? '' : ' disabled'}>Alle (${fmt(max)})</button></article>`
    })
    .join('')}</section>
  <section class="platte tuning"><h1>Verstärken</h1><p>Eine Einheit reicht für 10 Schuss oder 10 Minuten.</p>${Object.entries(uses)
    .map(
      ([key, label]) =>
        `<article><div><h3>${label}</h3><p>${left(key)}</p></div>${[3, 4, 5]
          .filter((i) => effect(i, key))
          .map((i) => `<button data-boost="${i}:${key}" class="still"${p.hold[i] ? '' : ' disabled'}>${stone(i)}+${effect(i, key)} %</button>`)
          .join('')}</article>`,
    )
    .join('')}</section>`
}
function help() {
  return `<section class="platte breit"><h1>So kommst du voran</h1><ol class="weg"><li><b>Auftrag annehmen.</b> Unter „Aufträge“ warten Credits und ${uridium}.</li><li><b>Starten und kämpfen.</b> Verlasse den Schutzkreis der Station, wähle mit T ein Ziel und schieße mit Strg. Die Leertaste feuert Raketen.</li><li><b>Fracht einsammeln.</b> Klicke auf Kisten und Erz. Volle Laderäume leerst du an der Station mit V.</li><li><b>Aufrüsten.</b> Mehr Laser brauchen ein größeres Schiff. Der Liberator ist der erste große Schritt.</li><li><b>Weiter hinaus.</b> Das Sprungtor unten rechts auf A-01 führt zu stärkeren Gegnern und wertvollerer Fracht.</li></ol></section>`
}
