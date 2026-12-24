import { hullOf, available, stats, support, credits } from '../equipment.js?v=103'
import { ships, modules, orePrices, uridium, npcs } from '../daten.js?v=103'
import { catalogue } from '../hangar-catalog.js?v=103'
import { jobs, ores, recipes, level } from './profile.js?v=103'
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
const model = (id) => '<canvas width="640" height="640" data-model="' + id + '"></canvas>'
const lights = '<i class="lamps"></i>'
export const button = (key, value, label, on = false) =>
  '<button data-' + key + '="' + value + '" aria-pressed="' + on + '">' + label + '</button>'
const bar = (key, names, active) => names.map((n) => button(key, n, lights + n, n === active)).join('')
export function chassis(e, s, home) {
  const p = e.gear.profile,
    xp = p.xp
  const data = [
    ['User ID', '—'],
    ['Experience', fmt(xp)],
    ['Level', level(xp)],
    ['Honor', fmt(p.honor)],
    ['Credits', fmt(credits(e))],
    [uridium, fmt(p.uri)],
  ]

  const rail =
    s.page === 'Hangar'
      ? '<nav class="watchRail">' +
        side.map((n) => button('section', n, n, s.section === n)).join('') +
        '</nav>'
      : '<div class="blankRail">' +
        (s.page === 'Lab'
          ? '<div class="rail">' + bar('section', ['Refining', 'Update'], s.section) + '</div>'
          : '') +
        '</div>'
  return (
    '<div class="shell"><div class="watchHead" aria-label="Driftwatch"><div class="balances">' +
    data.map(([k, v]) => '<span aria-label="' + k + '">' + v + '</span>').join('') +
    '</div><button data-logout>Logout</button><button disabled>Discord</button><nav>' +
    tabs.map((t) => button('page', t, t, s.page === t)).join('') +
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
  if (s.page === 'Hangar') {
    if (s.section === 'Equipment') return panel(equipment(e, s))
    if (s.section !== 'Overview') return shop(e, s)
    return overview(e, s)
  }
  const pages = {
    Home:
      '<h2>' +
      hullOf(e.gear).name +
      '</h2>' +
      bar('page', ['Hangar', 'Quests', 'Lab'], null) +
      '<h3>Active jobs</h3>' +
      Object.keys(p.active)
        .map((i) => jobs[i].name)
        .join('<br>') +
      '<h3>Kills</h3>' +
      fmt(e.kills),
    Trade: trade(p),
    Clan: '<h2>Clan</h2>Clan service offline',
    Credits:
      '<h2>Credits</h2><p>Opening balance<b>' +
      fmt(e.startCredits) +
      '</b></p><p>Earned<b>' +
      fmt(p.credits) +
      '</b></p><p>Purchases<b>−' +
      fmt(e.spent) +
      '</b></p><hr><p>Balance<b>' +
      fmt(credits(e)) +
      '</b></p>',
    Help: '<h2>Flight controls</h2><p>Select a target · Ctrl to fire</p><p>C · Switch configuration</p><p>L · Switch laser ammunition</p><p>J · Use a jump gate</p><p>H · Return to hangar inside the safe zone</p><h3>Equipment</h3>Drag modules between slots or click to install and remove.',
  }
  return panel('<div class="info">' + pages[s.page] + '</div>')
}
function trade(p) {
  const worth = p.hold.reduce((sum, n, i) => sum + n * orePrices[i], 0)
  return (
    '<h2>Ore exchange</h2>' +
    ores
      .map(
        (name, i) =>
          '<div class="deal"><span>' + name + '</span><span>' + fmt(p.hold[i]) + '</span><span>' +
          (orePrices[i] ? fmt(orePrices[i]) + ' C.' : '–') +
          '</span>' +
          (orePrices[i]
            ? '<button data-sell="' + i + '"' + (p.hold[i] ? '' : ' disabled') + '>Sell</button>'
            : '<span></span>') +
          '</div>',
      )
      .join('') +
    '<div class="deal total"><span>Total</span><span></span><span>' + fmt(worth) + ' C.</span><button data-sell="all"' +
    (worth ? '' : ' disabled') +
    '>Sell all</button></div>'
  )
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

  // Only the K2 has a painted plate. Other hulls use the live turntable.
  if (p.ship !== 'k2')
    return panel(
      '<div class="hull"><div>' +
        bar('mode', ['Ship', 'Drones'], s.mode) +
        '<h2>' + hullOf(g).name + '</h2>' +
        rows.map(([k, v]) => '<p>' + k.replace('<br>', ' ') + '<b>' + v + '</b></p>').join('') +
        '<p>Drones<b>' + b.length + '/' + hullOf(g).drones + '</b></p></div>' +
        model(p.ship) +
        '</div>',
    )
  const y = [186, 231, 274, 316, 357, 424, 467, 507, 550]
  const drones = s.mode === 'Drones'
  return (
    '<div class="watchOverview" aria-label="Goliath Battlecruiser"><nav>' +
    ['Ship', 'Drones'].map((n) => button('mode', n, n, s.mode === n)).join('') +
    '</nav>' +
    (drones
      ? '<div class="droneRows">' +
        rows.map(([k, v]) => '<p>' + k + '<b>' + v + '</b></p>').join('') +
        '</div>'
      : rows
          .map(
            ([k, v], i) =>
              '<span class="reading" aria-label="' +
              k.replace('<br>', ' ') +
              '" style="top:' +
              (100 * y[i]) / 613 +
              '%">' +
              v +
              '</span>',
          )
          .join('')) +
    '<div class="droneCount">Drones · Flax/Iris<b>' +
    b.length +
    '/' +
    hullOf(g).drones +
    '</b></div></div>'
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

// Art-only entries are never sent to the game's purchase catalogue.
const examples = [
  ['rok', 'ROK-T01', 10000, 'Rocket CPU'],
  ['rrb', 'NC-RRB CPU', 10000, 'Repair Bot CPU'],
  ['cloak', 'Cloak Mod', 500, 'Cloaking module'],
  [
    'smb',
    'SMB-01',
    50000,
    'Creates an instant bomb out of 10 mines and 100 Xenomit which explodes like a mine, but doesn’t cause any damage to your ship.',
  ],
].map(([id, name, price, description]) => ({
  id,
  name,
  price,
  description,
  unit: 'Uridium',
  preview: true,
}))
export function products(e, section) {
  const list = catalogue(e)[section]
  return section === 'Extras' ? list.concat(examples) : list
}
function shop(e, s) {
  const items = products(e, s.section),
    it = items[s.index]
  const art = it?.id === 'repair' ? 'bot' : it?.id === 'smb' ? 'bomb' : ''
  const cost = (i, compact = false) =>
    i.owned ? 'In use' : i.preview && i.ship ? 'In development' : i.ship && !i.price ? 'Free' : i.price ? fmt(i.price) + ' ' + (compact ? i.unit[0] + '.' : i.unit) : ''
  return (
    '<div class="shop"><div class="products">' +
    Array.from({ length: Math.max(6, items.length) }, (_, i) =>
      s.section === 'Extras' && i < 6
        ? '<button data-product="' +
          i +
          '" aria-pressed="' +
          (s.index === i) +
          '" class="card" style="background-position:' +
          (i % 2) * 100 +
          '% ' +
          Math.floor(i / 2) * 50 +
          '%" title="' +
          items[i].name +
          '" aria-label="' +
          items[i].name +
          '"></button>'
        : items[i]
          ? button(
              'product',
              i,
              items[i].name + '<small>' + cost(items[i], true) + '</small>',
              s.index === i,
            )
          : '<button disabled></button>',
    ).join('') +
    '</div>' +
    (items.length > 6
      ? '<button class="moreCards" data-scroll aria-label="Scroll products">↕</button>'
      : '') +
    '<div class="scanner">' +
    (art
      ? '<button data-buy class="plate ' + art + '" aria-label="Buy ' + it.name + '"></button>'
      : it
        ? '<h2>' +
          it.name +
          '</h2><small>' +
          ({
            ...Object.fromEntries(Object.keys(ships).map((id) => [id, 'Hull ' + fmt(ships[id].hull)])),
            ...Object.fromEntries(
              Object.entries(modules).map(([id, m]) => [
                id,
                m.damage ? 'Laser cannon' : m.speed ? 'Speed generator' : m.shield ? 'Shield generator' : 'Repair bot',
              ]),
            ),
            repair: 'Repair bot 1',
            ammo: 'Low capacity battery',
            sab: 'Shield leech battery',
            flax: 'Drone',
            iris: 'Drone',
          }[it.id] || '') +
          '</small>' +
          (s.section === 'Extras'
            ? '<div class="card sample" style="background-position:' +
              (s.index % 2) * 100 +
              '% ' +
              Math.floor(s.index / 2) * 50 +
              '%"></div>'
            : model(it.id)) +
          '<b>' +
          cost(it) +
          '</b>'
        : '') +
    '</div><div class="description">' +
    (it
      ? (art === 'bot' ? 'Repair Bot 1' : it.name) +
        '<p>' +
        it.description +
        '</p>' +
        ((it.price || it.ship) && !it.owned && !it.preview && !art ? '<button data-buy>Buy</button>' : '')
      : '') +
    '</div></div>'
  )
}
function quests(p, s) {
  const j = jobs[s.job],
    q = p.active[s.job],
    done = p.done.includes(s.job)
  return (
    '<div class="missions"><div class="jobList"><video poster="assets/watch/monitor.webp" muted playsinline loop autoplay ' +
    (j.video ? 'src="' + j.video + '"' : '') +
    '></video>' +
    jobs
      .map((it, i) =>
        button(
          'job',
          i,
          '<i aria-hidden="true">' +
            (p.done.includes(i) ? '✓' : p.active[i] ? '◆' : ['✧', '⌖', '◇'][i % 3]) +
            '</i>' +
            it.name,
          i === s.job,
        ),
      )
      .join('') +
    '</div><div class="orders"><section>' +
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
          (ores[kind] ? 'Collect ' + ores[kind] : 'Destroy ' + npcs.streuner.name + 's') +
          ' · ' +
          (done || q?.stage > i ? n : q?.stage === i ? q.count : 0) +
          ' / ' +
          n +
          '</p>',
      )
      .join('') +
    '</section><section>' +
    Object.entries(j.reward)
      .map(([k, v]) => fmt(v) + ' ' + ({ xp: 'EP', uri: uridium, ammo: 'LCB-10' }[k] || k))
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
