import { hullOf, available, stats, support, credits } from '../equipment.js?v=111'
import { ships, modules, ammunition, rockets, orePrices, uridium, title, boosters } from '../daten.js?v=111'
import { allRounds } from '../encounter.js?v=111'
import { catalogue } from '../hangar-catalog.js?v=111'
import { jobs, ores, recipes, level, stepText, boosterLeft } from './profile.js?v=111'
export const fmt = (n) => Math.round(n).toLocaleString('de-DE')
// Page and section ids stay fixed, only the labels are shown.
export const tabs = { Home: 'Start', Hangar: 'Hangar', Trade: 'Handel', Lab: 'Labor', Clan: 'Clan', Credits: 'Konto', Quests: 'Aufträge', Help: 'Hilfe' }
export const side = {
  Overview: 'Übersicht',
  Equipment: 'Ausrüstung',
  Ships: 'Schiffe',
  Drones: 'Drohnen',
  Weapons: 'Laser',
  Ammunition: 'Munition',
  Engines: 'Generatoren',
  Extras: 'Extras',
  Booster: 'Booster',
}
// Still view of a rendered module. Ships have their own sheets.
export const art = (id) =>
  id === 'k2' ? '<i class="sym k2sym" style="background-image:url(assets/ships/k2-bare-2.webp)"></i>' :
  '<i class="sym' + (ships[id] ? ' hullsym' : '') + '" style="background-image:url(assets/module/' + id + '.webp?v=3)"></i>'
const model = (id) => '<canvas width="96" height="96" data-model="' + id + '"></canvas>'
const lights = '<i class="lamps"></i>'
export const button = (key, value, label, on = false) =>
  '<button data-' + key + '="' + value + '" aria-pressed="' + on + '">' + label + '</button>'
const bar = (key, names, active) => Object.entries(names).map(([id, n]) => button(key, id, lights + n, id === active)).join('')
export function chassis(e, s, home) {
  const p = e.gear.profile,
    xp = p.xp
  const data = [
    ['Schiff', hullOf(e.gear).name],
    ['Erfahrung', fmt(xp)],
    ['Level', level(xp)],
    ['Ehre', fmt(p.honor)],
    ['Credits', fmt(credits(e))],
    [uridium, fmt(p.uri)],
  ]

  const rail =
    s.page === 'Hangar'
      ? '<nav class="watchRail">' +
        Object.entries(side).map(([id, n]) => button('section', id, '<span>' + n + '</span>', s.section === id)).join('') +
        '</nav>'
      : '<div class="blankRail">' +
        (s.page === 'Lab'
          ? '<div class="rail">' + bar('section', { Refining: 'Raffinerie', Update: 'Veredeln' }, s.section) + '</div>'
          : '') +
        '</div>'
  return (
    '<div class="shell"><div class="watchHead" aria-label="' + title + '"><div class="balances">' +
    data.map(([k, v]) => '<span><i>' + k + '</i><b>' + v + '</b></span>').join('') +
    '</div><button data-logout>Abmelden</button><button data-full>Vollbild</button><nav>' +
    Object.entries(tabs).map(([id, t]) => button('page', id, '<span>' + t + '</span>', s.page === id)).join('') +
    '</nav><button data-start title="' +
    hullOf(e.gear).name +
    ' · ' +
    home +
    '">Start</button></div><div class="deckBody">' +
    rail +
    view(e, s) +
    '</div></div><dialog></dialog>'
  )
}
const panel = (html) => '<div class="pane">' + html + '</div>'
function view(e, s) {
  const p = e.gear.profile
  if (s.page === 'Lab') return panel(lab(p, s))
  if (s.page === 'Quests') return quests(p, s)
  if (s.page === 'Home') return panel(home(e))
  if (s.page === 'Hangar') {
    if (s.section === 'Equipment') return panel(equipment(e, s))
    if (s.section !== 'Overview') return shop(e, s)
    return overview(e, s)
  }
  const pages = {
    Trade: trade(p),
    Clan: '<h2>Clan</h2><p>Clans brauchen einen gemeinsamen Spielserver. Solange jeder für sich fliegt, bleibt dieser Bereich geschlossen.</p>',
    Credits:
      '<h2>Kontoauszug</h2>' +
      [
        ['Startguthaben', fmt(e.startCredits)],
        ['Verdient', '+' + fmt(p.credits)],
        ['Ausgegeben', '−' + fmt(e.spent)],
        ['Kontostand', fmt(credits(e)) + ' Credits'],
        [uridium, fmt(p.uri)],
      ]
        .map(([k, v]) => '<div class="deal konto"><span>' + k + '</span><span>' + v + '</span></div>')
        .join(''),
    Help:
      '<h2>Flugsteuerung</h2><dl class="tasten">' +
      [
        ['Klick, Halten', 'Fliegen, Erz und Kisten einsammeln'],
        ['Klick auf Gegner, T', 'Ziel wählen'],
        ['Strg', 'Laserangriff an und aus'],
        ['Leertaste', 'Rakete abfeuern'],
        ['1 bis 4', 'Lasermunition'],
        ['5 bis 7', 'Raketentyp'],
        ['C', 'Konfiguration wechseln'],
        ['J', 'Torsprung'],
        ['X', 'Tarnung'],
        ['H, V', 'An der Station: Hangar, Erz verkaufen'],
      ]
        .map(([k, v]) => '<div><dt>' + k + '</dt><dd>' + v + '</dd></div>')
        .join('') +
      '</dl><h2>Ausrüstung</h2><p>Klicke ein Teil an oder ziehe es in einen Platz. Jede Konfiguration wird einzeln bestückt.</p>',
  }
  return panel('<div class="info">' + pages[s.page] + '</div>')
}
function trade(p) {
  const worth = p.hold.reduce((sum, n, i) => sum + n * orePrices[i], 0)
  return (
    '<h2>Erzbörse</h2>' +
    ores
      .map(
        (name, i) =>
          '<div class="deal"><span>' + art('erz-' + i) + name + '</span><span>' + fmt(p.hold[i]) + '</span><span>' +
          (orePrices[i] ? fmt(orePrices[i]) + ' C.' : '–') +
          '</span>' +
          (orePrices[i]
            ? '<button data-sell="' + i + '"' + (p.hold[i] ? '' : ' disabled') + '>Verkaufen</button>'
            : '<span></span>') +
          '</div>',
      )
      .join('') +
    '<div class="deal total"><span>Gesamt</span><span></span><span>' + fmt(worth) + ' C.</span><button data-sell="all"' +
    (worth ? '' : ' disabled') +
    '>Alles verkaufen</button></div>'
  )
}
const boosterList = (p) =>
  Object.keys(boosters)
    .filter((id) => boosterLeft(p, id))
    .map((id) => '<p>' + boosters[id].name + '<b>noch ' + Math.ceil(boosterLeft(p, id) / 3600000) + ' h</b></p>')
    .join('')
const jobRows = (p) =>
  Object.entries(p.active)
    .map(([id, q]) => '<p><b>' + fmt(q.count) + ' / ' + fmt(jobs[id].steps[q.stage][1]) + '</b>' + jobs[id].name + '<small>' + stepText(jobs[id].steps[q.stage], jobs[id]) + '</small></p>')
    .join('')
function home(e) {
  const p = e.gear.profile,
    now = level(p.xp),
    from = now > 1 ? 10000 * 2 ** (now - 2) : 0,
    to = 10000 * 2 ** (now - 1)
  return (
    '<div class="hull"><div><h2>Willkommen zurück</h2><p>Level ' + now + '<b>' + fmt(p.xp) + ' / ' + fmt(to) + ' EP</b><s class="balken" style="--w:' +
    (100 * (p.xp - from)) / (to - from) + '%"></s></p><p>Abschüsse<b>' + fmt(e.kills) + '</b></p><h3>Aktive Aufträge</h3>' +
    (jobRows(p) || '<p>Keine</p>') +
    '<button data-page="Quests">Aufträge ansehen</button><h3>Booster</h3>' +
    (boosterList(p) || '<p>Keine aktiv</p>') +
    '</div><div class="stage">' + model(p.ship) + '<strong>' + hullOf(e.gear).name + '</strong></div></div>'
  )
}
function overview(e, s) {
  const g = e.gear,
    set = g.sets[g.active],
    p = g.profile,
    a = stats(g),
    hull = hullOf(g),
    b = set.drones.filter(Boolean),
    absorb = a.shield ? Math.round(support(g).absorption * 100) : 0,
    of = (n, max) => fmt(n) + ' / ' + fmt(max),
    sum = (o) => Object.values(o).reduce((x, y) => x + y, 0)
  const gauge = (k, n, max, tint) =>
    '<p>' + k + '<b>' + of(n, max) + '</b><s class="balken ' + tint + '" style="--w:' + (max ? Math.min(100, (100 * n) / max) : 0) + '%"></s></p>'
  const rows =
    s.mode === 'Drones'
      ? b
          .map((d, i) => '<p class="mitbild">' + art(d.length === 1 ? 'flax' : 'iris') + (d.length === 1 ? 'Flax' : 'Iris') + ' ' + (i + 1) + '<b>' + d.filter(Boolean).length + ' / ' + d.length + '</b></p>')
          .join('') || '<p>Noch keine Drohnen</p><button data-section="Drones">Drohnen kaufen</button>'
      : gauge('Hülle', e.pilotHull, hull.hull, 'gruen') +
        gauge('Schild', e.pilotShield, a.shield, 'blau') +
        gauge('Lasermunition', allRounds(e), hull.ammo, 'rot') +
        gauge('Raketen', sum(p.rockets), hull.rockets, 'gelb') +
        gauge('Laderaum', sum(p.hold.slice(0, 6)), hull.cargo, 'gelb') +
        [
          ['Laser', set.lasers.filter(Boolean).length + ' / ' + hull.lasers],
          ['Schaden pro Schuss', fmt(a.damage)],
          ['Tempo', a.speed],
          ['Generatoren', set.generators.filter(Boolean).length + ' / ' + hull.generators],
          ['Treffer Schild / Hülle', absorb + ' / ' + (100 - absorb) + ' %'],
          ['Drohnen', b.length + ' / ' + hull.drones],
        ]
          .map(([k, v]) => '<p>' + k + '<b>' + v + '</b></p>')
          .join('') +
        boosterList(p)
  return panel(
    '<div class="hull"><div>' +
      bar('mode', { Ship: 'Schiff', Drones: 'Drohnen' }, s.mode) +
      rows +
      '</div><div class="stage"><strong>' + hull.name + '</strong>' + model(p.ship) + '</div></div>',
  )
}
function slot(address, item) {
  return (
    '<button data-slot="' +
    address +
    '" draggable="' +
    !!item +
    '" title="' +
    (item ? item.name + ' · ' + item.label : 'Freier Platz') +
    '" aria-label="' +
    (item?.name || 'Freier Platz') +
    '">' +
    (item ? art(item.type) + '<span>' + item.name + '</span>' : '') +
    '</button>'
  )
}
function equipment(e, s) {
  const g = e.gear,
    set = g.sets[g.active],
    stock = available(g)
  const rack = (key, list, title) =>
    '<section>' +
    title +
    '<div class="sockets">' +
    list
      .map((i, n) => slot(key === 'store' ? (i ? 'store:' + i.id : 'store') : key + ':' + n, i))
      .join('') +
    '</div></section>'
  let left = '',
    right = ''
  for (const [key, title] of Object.entries({
    lasers: 'Laser',
    generators: 'Generatoren',
    extras: 'Extras',
  })) {
    left += rack(key, set[key], title + ' ' + set[key].filter(Boolean).length + ' / ' + set[key].length)
    const list = stock.filter((it) => it.group === key)
    while (!list.length || list.length % 3) list.push(null)
    right += rack('store', list, title)
  }
  if (s.mode === 'Drones')
    left =
      set.drones
        .map((d, i) =>
          d
            ? '<section>' +
              (i + 1) +
              ' · ' +
              (d.length === 2 ? 'Iris' : 'Flax') +
              '<div class="drone">' +
              model(d.length === 2 ? 'iris' : 'flax') +
              '<div>' +
              d.map((it, j) => slot('bay' + i + ':' + j, it)).join('') +
              '</div><div><span>Schaden ' +
              fmt(d.reduce((n, it) => n + (it?.damage || 0), 0)) +
              '</span><span>Schild ' +
              fmt(d.reduce((n, it) => n + (it?.shield || 0), 0)) +
              '</span></div></div></section>'
            : '',
        )
        .join('') || '<section>Drohnen 0 / 8<br><button data-section="Drones">Drohnen kaufen</button></section>'
  return (
    '<div class="configs">' +
    [0, 1]
      .map((i) => button('config', i, lights + 'Konfiguration ' + (i + 1), g.active === i))
      .join('') +
    '</div><div class="equipment"><div><div class="switch">' +
    bar('mode', { Spaceship: 'Schiff', Drones: 'Drohnen' }, s.mode) +
    '</div><div class="racks">' +
    left +
    '</div></div><div class="store" data-store>' +
    right +
    '</div></div><div class="summe"><span>Schaden <b>' + fmt(stats(g).damage) + '</b></span><span>Schild <b>' + fmt(stats(g).shield) +
    '</b></span><span>Tempo <b>' + stats(g).speed + '</b></span></div>'
  )
}

export const products = (e, section) => catalogue(e)[section]
const kind = (it) => {
  const m = modules[it.id]
  if (it.ship) return 'Hülle ' + fmt(ships[it.id].hull)
  if (ammunition[it.id]) return 'Laserbatterie'
  if (rockets[it.id]) return 'Rakete'
  if (it.booster) return 'Booster'
  if (!m) return 'Drohne'
  return m.damage ? 'Laserkanone' : m.speed ? 'Antrieb' : m.shield ? 'Schildgenerator' : m.repair ? 'Reparaturroboter' : 'Modul'
}
function owned(e, it) {
  const p = e.gear.profile
  if (it.ship || it.booster) return ''
  const n = it.id === 'ammo' ? e.ammo : ammunition[it.id] ? p[it.id] : rockets[it.id] ? p.rockets[it.id]
    : modules[it.id] ? e.gear.inventory.filter((i) => i.type === it.id).length
    : e.gear.sets[0].drones.filter((d) => d?.length === (it.id === 'iris' ? 2 : 1)).length
  return n ? '<em>' + fmt(n) + '</em>' : ''
}
function shop(e, s) {
  const items = products(e, s.section),
    it = items[s.index]
  const cost = (i, compact = false) =>
    i.owned ? 'Im Einsatz' : i.preview ? 'In Arbeit' : i.price ? i.price.toLocaleString('de-DE') + ' ' + (compact ? i.unit[0] + '.' : i.unit) : 'Kostenlos'
  return (
    '<div class="shop"><div class="products">' +
    Array.from({ length: Math.max(6, items.length + (items.length % 2)) }, (_, i) =>
      items[i]
        ? button(
            'product',
            i,
            '<span>' + items[i].name + '</span>' + (items[i].preview ? '' : art(items[i].id)) + owned(e, items[i]) + '<small>' + cost(items[i], true) + '</small>',
            s.index === i,
          )
        : '<button disabled></button>',
    ).join('') +
    '</div>' +
    (s.section === 'Weapons' ? '<button class="zurmunition" data-section="Ammunition">' + art('mcb25') + 'Munition ›</button>' : '') +
    (items.length > 6 ? '<button class="moreCards" data-scroll aria-label="Weitere Artikel">↕</button>' : '') +
    '<div class="scanner">' +
    (it ? '<h2>' + it.name + '</h2><small>' + kind(it) + '</small>' + model(it.id) + '<b>' + cost(it) + '</b>' : '') +
    '</div><div class="description">' +
    (it
      ? '<p>' + it.description + '</p>' + (!it.owned && !it.preview ? '<button data-buy>Kaufen</button>' : '')
      : '') +
    '</div></div>'
  )
}
function quests(p, s) {
  const j = jobs[s.job],
    q = p.active[s.job],
    done = p.done.includes(s.job),
    locked = level(p.xp) < j.level
  return (
    '<div class="missions"><h3>Aufträge</h3><h3>Übersicht</h3><h3>Belohnung</h3><div class="jobList"><img src="assets/watch/monitor.webp" alt=""><div>' +
    jobs
      .map((it, i) =>
        button(
          'job',
          i,
          '<i aria-hidden="true">' +
            (p.done.includes(i) ? '✓' : level(p.xp) < it.level ? '·' : p.active[i] ? '◆' : ['✧', '⌖', '◇'][i % 3]) +
            '</i>' +
            it.name,
          i === s.job,
        ),
      )
      .join('') +
    '</div></div><div class="orders"><section>' +
    '<b>' +
    j.name +
    '</b><br>' +
    j.text +
    '</section><section>' +
    j.steps
      .map(
        ([kind, n], i) =>
          '<p>' +
          (i + 1) +
          '. ' +
          stepText([kind, n], j) +
          '<b class="zahl">' +
          (done || q?.stage > i ? n : q?.stage === i ? q.count : 0) +
          ' / ' +
          n +
          '</b></p>',
      )
      .join('') +
    '</section><section>' +
    Object.entries(j.reward)
      .map(([k, v]) => fmt(v) + ' ' + ({ xp: 'EP', uri: uridium, ammo: ammunition.ammo.name, honor: 'Ehre', credits: 'Credits' }[k] || k))
      .join(' · ') +
    '</section>' +
    (done
      ? '<button data-accept disabled>Erledigt</button>'
      : locked
        ? '<button data-accept disabled>Ab Level ' + j.level + '</button>'
        : '<button data-accept>' + (q ? 'Abbrechen' : 'Annehmen') + '</button>') +
    '</div></div>'
  )
}
function lab(p, s) {
  const tile = (i) =>
    '<div class="ore">' +
    art('erz-' + i) +
    ores[i] +
    (recipes[i] ? '<small>' + formula(i) + '</small>' : '') +
    '<b>[' +
    fmt(p.hold[i]) +
    ']</b>' +
    (recipes[i] ? button('produce', i, 'Herstellen') : button('info', i, 'Verwendung')) +
    '</div>'
  if (s.section === 'Update')
    return (
      '<div class="update"><div>Rohstoffe<p>Wähle einen Rohstoff und klicke auf ein Teil.</p></div>' +
      [3, 4, 5]
        .map(
          (i) =>
            '<button draggable="true" data-ore="' +
            i +
            '" aria-pressed="' +
            (s.ore === i) +
            '">' +
            art('erz-' + i) +
            ores[i] +
            '<p>' +
            p.hold[i] +
            '</p></button>',
        )
        .join('') +
      '</div><h3>Ausrüstung veredeln</h3><div class="targets">' +
      Object.entries({ laser: 'Laser', rocket: 'Raketen', speed: 'Antrieb', shield: 'Schild' })
        .map(([key, label]) => {
          const b = p.boost[key],
            timed = ['speed', 'shield'].includes(key)
          return (
            '<button data-target="' +
            key +
            '">' +
            (timed
              ? Math.max(0, Math.ceil(((b?.left || 0) - Date.now()) / 60000)) + ' Min.'
              : (b?.left || 0) + ' Schuss') +
            '<strong>↧</strong><small>' +
            label +
            '</small></button>'
          )
        })
        .join('') +
      '</div><footer>Prometid +15 % · Duranium +10 % · Promerium +30 % / +20 %</footer>'
    )
  return (
    '<div class="lab"><div class="ores">' +
    ores.map((_, i) => tile(i)).join('') +
    '</div><div>' +
    [3, 4, 5]
      .map(
        (i) =>
          '<section>' +
          ores[i] +
          '<p>' +
          formula(i) +
          '</p>' +
          ['Feuerkraft +15 %', 'Generatoren +10 %', 'Feuerkraft +30 %<br>Generatoren +20 %'][i - 3] +
          '</section>',
      )
      .join('') +
    '</div></div>'
  )
}
export function formula(i) {
  return Object.entries(recipes[i])
    .map(([id, n]) => ores[id] + ' × ' + n)
    .join('<br>')
}
