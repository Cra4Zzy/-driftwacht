import { k2, available, stats, support, credits } from '../equipment.js?v=5'
import { catalogue } from '../hangar-catalog.js?v=2'
import { jobs, ores, recipes, level } from './profile.js'
export const fmt = (n) => Math.round(n).toLocaleString('de-DE')
export const tabs = ['Home', 'Hangar', 'Trade', 'Lab', 'Clan', 'Credits', 'Quests', 'Help']
export const side = [
  'Overview',
  'Equipment',
  'Ships',
  'Drones',
  'Weapons',
  'Ammunition',
  'Engines',
  'Extras',
  'Booster',
]
const icons = [
  'M29 2H36L39 6H34V26L39 29V33H34V40H43V37H47V44H34V49H44V47H48V53H18V49H29V44H10V39H14V40H29V33H23V28H29V7H25Z M17 33H21V39H17Z',
  'M6 4Q13 7 19 14L34 33L40 37L43 44L38 44L35 48L29 46L25 39L9 16Z M3 25L9 28L23 45L25 52L22 54L16 51L5 33Z M38 16L32 6Q24 10 24 16Z M42 16L49 6Q57 11 56 16Z M39 21L33 31Q40 35 47 31L41 21Z M37 18A3 3 0 1 1 43 18A3 3 0 1 1 37 18',
  'M4 16L29 5v7h26v9H29v7zM56 42L30 30v7H5v10h25v7z',
  'M36 2l6 4-4 5 2 2-14 17-3-2-4 4-4-3 16-21 2 1zM31 22Q51 33 37 47h9v5H11v-4h14q18-6 2-20zM8 34h17v4H8z',
  'M10 19l9-4 7 12-4 3 9 10 13-9 5 7-5 12-23 4-9-13zM21 13l7-4 8 12-7 5zM30 8l7-4 8 11-7 5zM40 4l6-3 9 12-7 4zM25 31l24-14 4 8-19 12z',
  'M27 4h11v5h15v9H20v6h27l6 6v11l-7 6h-8v6H26v-6H9V37h32v-5H15l-6-6V15l6-6h12z',
  'M30 4L36 15L49 17L40 27L42 40L30 33L18 40L20 27L11 17L24 15Z M2 13l5 4 1 6-5-3zM2 23l7 3 2 6-6-2zM5 33l7 1 4 6-7-1zM11 42l7-1 5 5-7 1zM58 13l-5 4-1 6 5-3zM58 23l-7 3-2 6 6-2zM55 33l-7 1-4 6 7-1zM49 42l-7-1-5 5 7 1z M18 50L30 44L42 50L39 54L30 49L21 54Z',
  'M24 7h13v17h17v12H37v17H24V36H7V24h17z',
]
const model = (id) => '<canvas width="640" height="640" data-model="' + id + '"></canvas>'
const lights = '<i class="lamps"></i>'
export const button = (key, value, label, on = false) =>
  '<button data-' + key + '="' + value + '" aria-pressed="' + on + '">' + label + '</button>'
const bar = (key, names, active) => names.map((n) => button(key, n, lights + n, n === active)).join('')
export function chassis(e, s, home) {
  const p = e.gear.profile,
    xp = e.kills * 400 + p.xp
  const data = [
    ['User ID', '—'],
    ['Experience', fmt(xp)],
    ['Level', level(xp)],
    ['Honor', fmt(e.kills * 2 + p.honor)],
    ['Credits', fmt(credits(e))],
    ['Uridium', fmt(e.kills + p.uri)],
  ]
  const menu = s.page === 'Hangar' ? side : s.page === 'Lab' ? ['Refining', 'Update'] : []
  return (
    '<div class="shell"><div class="bridge"><img class="badge" src="assets/ui/badge.svg" alt="Driftwacht"><div class="lcd">' +
    data.map(([k, v]) => '<span>' + k + '</span><b>' + v + '</b>').join('') +
    '</div><div class="links"><button data-logout>Logout</button><button disabled>Discord</button></div><div class="mainbar">' +
    tabs
      .map((t, i) =>
        button(
          'page',
          t,
          '<svg viewBox="0 0 60 60"><path d="' + icons[i] + '"/></svg>' + t,
          s.page === t,
        ),
      )
      .join('') +
    '</div><strong>DRIFTWACHT · ' +
    (e.gear.test ? 'TEST · ' : '') +
    home.toUpperCase() +
    '</strong><button data-start>' +
    model(p.ship) +
    'Start</button></div><div class="console"><div class="rail">' +
    bar('section', menu, s.section) +
    '</div>' +
    view(e, s) +
    '</div></div><dialog></dialog>'
  )
}
const panel = (html) => '<div class="pane">' + html + '</div>'
function view(e, s) {
  const p = e.gear.profile
  if (s.page === 'Lab') return panel(lab(p, s))
  if (s.page === 'Quests') return panel(quests(p, s))
  if (s.page === 'Hangar') {
    if (s.section === 'Equipment') return panel(equipment(e, s))
    if (s.section !== 'Overview') return shop(e, s)
    return overview(e, s)
  }
  const cargo = ores.map((name, i) => '<p>' + name + '<b>' + fmt(p.hold[i]) + '</b></p>').join('')
  const pages = {
    Home:
      '<h2>' +
      k2.name +
      '</h2>' +
      bar('page', ['Hangar', 'Quests', 'Lab'], null) +
      '<h3>Active jobs</h3>' +
      Object.keys(p.active)
        .map((i) => jobs[i].name)
        .join('<br>') +
      '<h3>Streuner</h3>' +
      fmt(e.kills),
    Trade: '<h2>Cargo</h2>' + cargo + '<hr>Auction service offline',
    Clan: '<h2>Clan</h2>Clan service offline',
    Credits:
      '<h2>Credits</h2><p>Opening balance<b>' +
      fmt(e.startCredits) +
      '</b></p><p>Combat<b>' +
      fmt(e.kills * 400) +
      '</b></p><p>Jobs<b>' +
      fmt(p.credits) +
      '</b></p><p>Purchases<b>−' +
      fmt(e.spent) +
      '</b></p><hr><p>Balance<b>' +
      fmt(credits(e)) +
      '</b></p>',
    Help: '<h2>Flight controls</h2><p>Select a target · Ctrl to fire</p><p>C · Switch configuration</p><p>L · Switch laser ammunition</p><p>H · Return to hangar inside the safe zone</p><h3>Equipment</h3>Drag modules between slots or click to install and remove.',
  }
  return panel('<div class="info">' + pages[s.page] + '</div>')
}
function overview(e, s) {
  const g = e.gear,
    set = g.sets[g.active],
    p = g.profile,
    a = stats(g),
    b = set.drones.filter(Boolean)
  const absorb = a.shield ? Math.round(support(g).absorption * 100) : 0
  const rows =
    s.mode === 'Drones'
      ? b.map((d, i) => [
          i + 1 + ' · ' + (d.length === 1 ? 'Flax' : 'Iris'),
          d.filter(Boolean).length + '/' + d.length,
        ])
      : [
          ['Hitpoints', fmt(e.pilotHull)],
          ['Lasers', a.cost],
          ['Laser ammo', fmt(e.ammo + p.sab)],
          ['Rockets', 0],
          ['Repair credits', 0],
          ['Speed generators', set.generators.filter((i) => i?.speed).length],
          ['Max. speed', a.speed],
          ['Shield generators', set.generators.concat(b.flat()).filter((i) => i?.shield).length],
          ['Damage distribution<br>Shield/hull', absorb + '/' + (100 - absorb)],
        ]
  rows.push(['Drones · Flax/Iris', b.length + '/' + k2.drones])
  return (
    '<div class="overview"><h2>' +
    k2.name +
    '<small>Battlecruiser</small></h2>' +
    model(p.ship) +
    '<div class="tele">' +
    bar('mode', ['Ship', 'Drones'], s.mode) +
    rows.map(([k, v]) => '<p>' + k + '<b>' + v + '</b></p>').join('') +
    '</div></div>'
  )
}
function slot(address, item) {
  return (
    '<button data-slot="' +
    address +
    '" draggable="' +
    !!item +
    '" title="' +
    (item?.name || address) +
    '" aria-label="' +
    (item?.name || address) +
    '">' +
    (item?.name || '') +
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
    lasers: 'Lasers',
    generators: 'Engines',
    extras: 'Extras',
  })) {
    left += rack(key, set[key], title)
    const list = stock.filter((it) => it.group === key)
    while (!list.length || list.length % 5) list.push(null)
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
              '</div><div><span>Level 1</span><span>Upgrade 0% / 0%</span><span>Drone damage 0%</span></div></div></section>'
            : '',
        )
        .join('') || '<section>Drones · 0 / 8</section>'
  return (
    '<div class="configs">' +
    [0, 1]
      .map((i) => button('config', i, lights + 'Configuration ' + (i + 1), g.active === i))
      .join('') +
    '</div><div class="equipment"><div><div class="switch">' +
    bar('mode', ['Spaceship', 'Drones'], s.mode) +
    '</div><div class="racks">' +
    left +
    '</div></div><div class="store" data-store>' +
    right +
    '</div></div>'
  )
}
function shop(e, s) {
  const items = catalogue(e)[s.section],
    it = items[s.index]
  const cost = (i, compact=false) => (i.price ? fmt(i.price) + ' ' + (compact ? i.unit[0]+'.' : i.unit) : '')
  return (
    '<div class="shop"><div class="products">' +
    Array.from({ length: Math.max(6, items.length) }, (_, i) =>
      items[i]
        ? button('product', i, items[i].name + '<small>' + cost(items[i],true) + '</small>', s.index === i)
        : '<button disabled></button>',
    ).join('') +
    '</div><div class="scanner">' +
    (it
      ? '<h2>' +
        it.name +
        '</h2><small>' +
        ({
          repair: 'Repair bot 1',
          ammo: 'Low capacity battery',
          sab: 'Shield leech battery',
          lf1: 'Laser cannon',
          engine: 'Speed generator',
          shield: 'Shield generator',
          k2: 'Battlecruiser',
          flax: 'Drone',
          iris: 'Drone',
        }[it.id] || '') +
        '</small>' +
        model(it.id) +
        '<b>' +
        cost(it) +
        '</b>'
      : '') +
    '</div><div class="description">' +
    (it
      ? it.name + '<p>' + it.description + '</p>' + (it.price ? '<button data-buy>Buy</button>' : '')
      : '') +
    '</div></div>'
  )
}
function quests(p, s) {
  const j = jobs[s.job],
    q = p.active[s.job],
    done = p.done.includes(s.job)
  return (
    '<div class="quests"><div>Jobs<video muted playsinline loop autoplay ' +
    (j.video ? 'src="' + j.video + '"' : '') +
    '></video>' +
    jobs
      .map((it, i) =>
        button(
          'job',
          i,
          '<i aria-hidden="true">' +
            (p.done.includes(i) ? '✓' : p.active[i] ? '◆' : ['✧', '⌖', '◇'][i]) +
            '</i>' +
            it.name,
          i === s.job,
        ),
      )
      .join('') +
    '</div><div>Overview<section>' +
    '<b>' +
    j.name +
    '</b><br>' +
    [
      'Collect red ore, then engage the Streuners.',
      'Clear the patrol route around the station.',
      'Collect blue ore in your home sector.',
    ][s.job] +
    '</section><section>' +
    j.steps
      .map(
        ([kind, n], i) =>
          '<p>' +
          (i + 1) +
          '. ' +
          (ores[kind] ? 'Collect ' + ores[kind] : 'Destroy Streuners') +
          ' · ' +
          (done || q?.stage > i ? n : q?.stage === i ? q.count : 0) +
          ' / ' +
          n +
          '</p>',
      )
      .join('') +
    '</section>Reward<section>' +
    Object.entries(j.reward)
      .map(([k, v]) => fmt(v) + ' ' + ({ xp: 'EP', uri: 'Uridium', ammo: 'LCB-10' }[k] || k))
      .join(' · ') +
    '</section>' +
    (done ? 'Completed' : '<button data-accept>' + (q ? 'Cancel' : 'Accept') + '</button>') +
    '</div></div>'
  )
}
function lab(p, s) {
  const tile = (i) =>
    '<div class="ore">' +
    ores[i] +
    (recipes[i] ? '<small>' + formula(i) + '</small>' : '') +
    '<b>[' +
    fmt(p.hold[i]) +
    ']</b>' +
    (recipes[i] ? button('produce', i, 'Produce') : button('info', i, 'Information')) +
    '</div>'
  if (s.section === 'Update')
    return (
      '<div class="update"><div>Resources<p>Drag a resource onto an item.</p></div>' +
      [3, 4, 5]
        .map(
          (i) =>
            '<button draggable="true" data-ore="' +
            i +
            '" aria-pressed="' +
            (s.ore === i) +
            '">' +
            ores[i] +
            '<p>' +
            p.hold[i] +
            '</p></button>',
        )
        .join('') +
      '</div><h3>Equip items</h3><div class="targets">' +
      ['laser', 'rocket', 'speed', 'shield']
        .map((key) => {
          const b = p.boost[key],
            timed = ['speed', 'shield'].includes(key)
          return (
            '<button data-target="' +
            key +
            '" ' +
            (key === 'rocket' ? 'disabled' : '') +
            '>' +
            (timed
              ? Math.max(0, Math.ceil(((b?.left || 0) - Date.now()) / 60000)) + ' MIN.'
              : (b?.left || 0) + ' PCS.') +
            '<strong>↧</strong><small>' +
            key +
            '</small></button>'
          )
        })
        .join('') +
      '</div><footer>Prometid +15% · Duranium +10% · Promerium +30% / +20%</footer>'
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
          ['Firepower +15%', 'Generators +10%', 'Firepower +30%<br>Generators +20%'][i - 3] +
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
