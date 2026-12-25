import { loadGear, saveGear, move, switchSet, available, testing, stats, repairDrone } from './equipment.js?v=114'
import { purchase, isAmmo, maximum } from './hangar-catalog.js?v=114'
import { mission, capacity, refine, sell, upgrade, ores } from './hangar/profile.js?v=114'
import { fleet, repairPrice } from './drohnen.js?v=114'
import { orePrices, drones, ships } from './daten.js?v=114'
import { chassis, products, fmt, formula, art } from './hangar/views.js?v=114'
import { previews } from './hangar/preview.js?v=114'
export function createHangar(root, logout) {
  let home, e, s, stop, flight, watch, drag, dialog
  const read = () => {
    e = {}
    loadGear(e, home, testing)
  }
  function render() {
    stop?.()
    root.innerHTML = chassis(e, s, home)
    dialog = root.querySelector('dialog')
    stop = previews(root, e.gear)
    resize()
    if (e.storageError) error('Spielstand nicht lesbar. Speichern ist ausgeschaltet.')
  }
  function resize() {
    if (!root.hidden)
      root.firstElementChild.style.zoom = Math.min(
        1.55,
        Math.max(0.65, innerWidth / 860),
        Math.max(0.65, innerHeight / 667),
      )
  }
  window.addEventListener('resize', resize)
  function modal(title, body, action = 'OK', confirm, kind = '') {
    dialog.className = kind
    dialog.innerHTML =
      '<div class="dockTitle">' +
      title +
      '<button aria-label="Schließen">×</button></div><article>' +
      body +
      '</article><button class="confirm">' +
      action +
      '</button>'
    dialog.querySelector('.dockTitle button').onclick = () => dialog.close()
    dialog.querySelector('.confirm').onclick = () => {
      const n = Number(dialog.querySelector('select')?.value || 1)
      dialog.close()
      confirm?.(n)
    }
    dialog.showModal()
  }
  const error = (text) => modal('System', text)
  const success = (text) => modal('System', '<i>✓</i>' + text, 'OK', null, 'success')
  function transact(change, ok) {
    const before = JSON.stringify(e)
    navigator.locks.request('flight-' + home + testing, { ifAvailable: true }, (lock) => {
      if (!lock) return error('Kehre erst mit dem Schiff in den Hangar zurück.')
      read()
      if (JSON.stringify(e) !== before) {
        render()
        return error('Der Spielstand hat sich geändert. Bitte noch einmal versuchen.')
      }
      const valid = change(e)
      const saved = valid && saveGear(e, home)
      read()
      render()
      if (!valid) error('Das geht gerade nicht. Prüfe Guthaben, Platz und Art des Teils.')
      else if (!saved) error('Der Spielstand konnte nicht gespeichert werden.')
      else if (ok) success(ok)
    })
  }
  function quantity(max, ammo) {
    const values = (ammo ? [10, 50, 100, 500, 1000, 5000, 10000] : [1, 5, 10]).filter((n) => n < max)
    return (
      '<select aria-label="Menge">' +
      values.map((n) => '<option value="' + n + '">' + fmt(n) + '</option>').join('') +
      '<option value="' +
      max +
      '">Maximum (' +
      fmt(max) +
      ')</option></select>'
    )
  }
  // Old and new hull side by side.
  const compare = (id) => {
    const now = ships[e.gear.profile.ship],
      next = ships[id]
    return (
      '<table class="vergleich">' +
      Object.entries({ hull: 'Hülle', speed: 'Tempo', lasers: 'Laser', generators: 'Generatoren', extras: 'Extras', cargo: 'Laderaum', rockets: 'Raketen' })
        .map(([k, n]) => '<tr><td>' + n + '<td>' + fmt(now[k]) + '<td class="' + (next[k] > now[k] ? 'mehr' : next[k] < now[k] ? 'weniger' : '') + '">' + fmt(next[k]))
        .join('') +
      '</table>'
    )
  }
  // Repairing costs a level, so it is asked for first.
  function repairBay(bay) {
    const d = fleet(e.gear).find((q) => q.bay === bay)
    if (!d?.wear) return
    const { price, unit } = repairPrice(d.kind)
    modal(
      'Drohne reparieren',
      art(d.kind + '-' + d.level) + '<b>' + drones[d.kind].name + ' ' + (bay + 1) + '</b><p>' + d.wear + ' % Schaden</p><p>' +
        (d.level > 1 ? 'Die Drohne fällt dabei auf Stufe ' + (d.level - 1) + ' zurück.' : 'Die gesammelten Punkte gehen verloren.') +
        '</p><p class="total">' + fmt(price) + ' ' + unit + '</p>',
      'Reparieren',
      () => transact((v) => repairDrone(v, bay), '<b>' + drones[d.kind].name + ' ' + (bay + 1) + '</b><p>repariert</p>'),
      'buy fix',
    )
  }
  function buy() {
    const it = products(e, s.section)[s.index],
      max = it.preview ? 0 : maximum(e, it)
    if (it.owned || it.preview) return
    if (!max && it.kit && !it.ready) return error('Zuerst brauchst du acht Drohnen.')
    if (!max) return error('Dafür reicht dein Guthaben oder der Platz nicht.')
    const ammo = isAmmo(it.id)
    modal(
      'Kaufen',
      art(it.id) +
        '<b>' +
        it.name +
        '</b>' +
        (it.ship ? compare(it.id) : '<p>' + it.description + '</p>') +
        (ammo
          ? 'Wie viele Stück?'
          : it.ship
            ? 'Ersetzt dein jetziges Schiff. Teile ohne Platz kommen ins Lager.'
          : 'Preis:') +
        '<p class="total"></p>' +
        (ammo ? quantity(max, true) : ''),
      'Kaufen',
      (n) =>
        transact((v) => purchase(v, it.id, n), '<b>' + it.name + '</b><p>gekauft</p>'),
      'buy',
    )
    const select = dialog.querySelector('select')
    const update = () => {
      const n = Number(select?.value || 1)
      dialog.querySelector('.total').innerText =
        (n * it.price).toLocaleString('de-DE') + ' ' + it.unit
    }
    if (select) select.onchange = update
    update()
  }
  function apply(id, key) {
    const n = e.gear.profile.hold[id]
    if (!n) return error('Wähle zuerst einen Rohstoff, den du besitzt.')
    modal('Veredeln', ores[id] + ' → ' + { laser: 'Laser', rocket: 'Raketen', speed: 'Antrieb', shield: 'Schild' }[key] + quantity(n, false), 'Veredeln', (count) =>
      transact((v) => {
        const old = stats(v.gear).shield
        if (!upgrade(v.gear.profile, id, key, count)) return false
        if (old) v.pilotShield *= stats(v.gear).shield / old
        return true
      }),
    )
  }
  function launch() {
    if (e.storageError) return error('Spielstand nicht lesbar.')
    if (flight && !flight.closed) return flight.focus()
    flight = window.open('./flight.html?home=' + home + (testing ? '&test=hangar' : ''), '_blank')
    if (!flight) return error('Erlaube Pop-ups für diese Seite, damit das Flugfenster aufgeht.')
    clearInterval(watch)
    watch = setInterval(() => {
      if (flight.closed) {
        clearInterval(watch)
        if (!root.hidden) {
          read()
          // The station window in flight may ask for a certain page.
          try {
            const [page, section] = (localStorage.getItem('driftwacht.ziel') || '').split(':')
            localStorage.removeItem('driftwacht.ziel')
            if (page) s = { page, section, mode: 'Ship', job: 0, index: 0 }
          } catch {}
          render()
        }
      }
    }, 400)
  }
  root.onclick = (event) => {
    const b = event.target.closest('button')
    if (!b || b.disabled || b.closest('dialog')) return
    const d = b.dataset
    if ('scroll' in d) {
      const list = root.querySelector('.products')
      list.scrollTop = list.scrollTop ? 0 : list.scrollHeight
      return
    }
    if ('start' in d) return launch()
    if ('logout' in d) return logout()
    if ('full' in d) return document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen?.()
    if (d.page || d.section) {
      s.page = d.page || s.page
      s.section = d.section || (s.page === 'Lab' ? 'Refining' : 'Overview')
      s.mode = s.section === 'Equipment' ? 'Spaceship' : 'Ship'
      s.index = 0
      s.ore = null
    } else if (d.mode) s.mode = d.mode
    else if (d.stufe) s.stufe = +d.stufe
    else if (d.repair) return repairBay(+d.repair)
    else if (d.config) return transact((v) => switchSet(v, +d.config))
    else if (d.slot) {
      if (!b.draggable) return
      return transact((v) => {
        if (!d.slot.startsWith('store:')) return move(v, d.slot, 'store')
        const item = available(v.gear).find((it) => it.id === +d.slot.split(':')[1])
        if (!item) return false
        const set = v.gear.sets[v.gear.active]
        if (s.mode === 'Drones')
          return set.drones.some(
            (bay, i) =>
              bay && bay.includes(null) && move(v, d.slot, 'bay' + i + ':' + bay.indexOf(null)),
          )
        return move(v, d.slot, item.group + ':' + set[item.group].indexOf(null))
      })
    } else if (d.product) {
      if (s.index === +d.product && products(e, s.section)[s.index].price && !products(e, s.section)[s.index].ship) return buy()
      s.index = +d.product
      const offset = root.querySelector('.products').scrollTop
      render()
      root.querySelector('.products').scrollTop = offset
      return
    } else if ('buy' in d) return buy()
    else if (d.job) s.job = +d.job
    else if ('accept' in d) return transact((v) => mission(v.gear.profile, s.job))
    else if (d.sell) {
      const p = e.gear.profile
      if (d.sell === 'all') {
        const worth = p.hold.reduce((sum, n, i) => sum + n * orePrices[i], 0)
        return modal('Alles verkaufen', 'Das ganze Erz für ' + fmt(worth) + ' Credits verkaufen?', 'Verkaufen', () =>
          transact((v) => {
            v.gear.profile.hold.forEach((n, i) => sell(v.gear.profile, i, n))
            return true
          }),
        )
      }
      const id = +d.sell,
        max = p.hold[id]
      if (!max) return
      return modal(
        ores[id] + ' verkaufen',
        fmt(orePrices[id]) + ' Credits pro Stück<br>' + quantity(max, false),
        'Verkaufen',
        (n) => transact((v) => sell(v.gear.profile, id, n)),
      )
    } else if (d.info)
      return modal(ores[d.info], d.info === '6' ? formula(5) : formula(d.info === '2' ? 4 : 3))
    else if (d.produce) {
      const id = +d.produce,
        max = capacity(e.gear.profile, id)
      if (!max) return modal('Du brauchst für ' + ores[id], formula(id))
      return modal(ores[id] + ' herstellen', quantity(max, false), 'Herstellen', (n) =>
        transact((v) => refine(v.gear.profile, id, n)),
      )
    } else if (d.ore) s.ore = +d.ore
    else if (d.target) return apply(s.ore, d.target)
    else return
    render()
  }
  root.ondragstart = (event) => {
    drag = event.target.dataset
    event.dataTransfer.setData('text/plain', drag.slot || drag.ore || '')
  }
  root.ondragend = () => (drag = null)
  root.ondragover = (event) => {
    if (drag) event.preventDefault()
  }
  root.ondrop = (event) => {
    event.preventDefault()
    const dst = event.target.closest('[data-slot],[data-target],[data-store]')?.dataset,
      src = drag
    drag = null
    if (!dst || !src) return
    if (src.ore && dst.target) return apply(+src.ore, dst.target)
    if (src.slot && !dst.target)
      return transact((v) =>
        move(v, src.slot, dst.slot?.startsWith('store') || !dst.slot ? 'store' : dst.slot),
      )
  }
  window.addEventListener('storage', (event) => {
    if (!root.hidden && (!flight || flight.closed) && event.key?.endsWith('.' + home) && !dialog.open) {
      read()
      render()
    }
  })
  return {
    show(key) {
      home = key
      s = { page: 'Hangar', section: 'Overview', mode: 'Ship', job: 0, index: 0 }
      read()
      root.hidden = false
      render()
    },
    hide() {
      clearInterval(watch)
      stop?.()
      root.hidden = true
      root.replaceChildren()
    },
  }
}
