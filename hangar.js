import { loadGear, saveGear, move, switchSet, available, testing, stats } from './equipment.js?v=103'
import { purchase, isAmmo, maximum } from './hangar-catalog.js?v=103'
import { mission, capacity, refine, sell, upgrade, ores } from './hangar/profile.js?v=103'
import { orePrices } from './daten.js?v=103'
import { chassis, products, fmt, formula } from './hangar/views.js?v=103'
import { previews } from './hangar/preview.js?v=103'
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
    if (e.storageError) error('Profile unreadable. Saving disabled.')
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
      '<button aria-label="Close">×</button></div><article>' +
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
      if (!lock) return error('Return to the hangar before editing.')
      read()
      if (JSON.stringify(e) !== before) {
        render()
        return error('Profile changed. Please try again.')
      }
      const valid = change(e)
      const saved = valid && saveGear(e, home)
      read()
      render()
      if (!valid) error('Action unavailable. Check your resources and slot type.')
      else if (!saved) error('Could not save your profile.')
      else if (ok) success(ok)
    })
  }
  function quantity(max, ammo) {
    const values = (ammo ? [100, 200, 500, 1000, 2000, 5000, 10000] : [1, 5, 10]).filter((n) => n < max)
    return (
      '<select aria-label="Quantity">' +
      values.map((n) => '<option>' + n + '</option>').join('') +
      '<option value="' +
      max +
      '">Max (' +
      max +
      ')</option></select>'
    )
  }
  function buy() {
    const it = products(e, s.section)[s.index],
      max = it.preview ? 0 : maximum(e, it)
    if (it.owned) return
    if (!max && !it.preview) return error('Insufficient funds or storage capacity.')
    const ammo = isAmmo(it.id)
    modal(
      'Buy',
      '<b>' +
        it.name +
        '</b><p>' +
        it.description +
        '</p>' +
        (ammo
          ? 'How much ' + it.name + ' do you want to buy?'
          : it.ship
            ? 'It replaces your current ship. Modules that no longer fit go to the store. Price:'
          : 'Do you really want to buy ' +
            (s.section === 'Extras' ? 'the extra ' : '') +
            '(Type: ' +
            it.name +
            ') for') +
        '<p class="total"></p>' +
        (ammo ? quantity(max, true) : ''),
      'Buy now',
      (n) =>
        transact((v) => purchase(v, it.id, n), '<b>' + s.section + '</b><p>' + it.name + ' bought</p>'),
      'buy',
    )
    if (it.preview) {
      dialog.querySelector('.confirm').disabled = true
      dialog
        .querySelector('article')
        .insertAdjacentHTML('beforeend', '<small>Preview only · Unavailable</small>')
    }
    const select = dialog.querySelector('select')
    const update = () => {
      const n = Number(select?.value || 1)
      dialog.querySelector('.total').innerText =
        (ammo ? n + ' laser rounds\n= ' : '') + fmt(n * it.price) + ' ' + it.unit
    }
    if (select) select.onchange = update
    update()
  }
  function apply(id, key) {
    const n = e.gear.profile.hold[id]
    if (!n) return error('Select an available resource.')
    modal('Update', ores[id] + ' → ' + key + quantity(n, false), 'Update', (count) =>
      transact((v) => {
        const old = stats(v.gear).shield
        if (!upgrade(v.gear.profile, id, key, count)) return false
        if (old) v.pilotShield *= stats(v.gear).shield / old
        return true
      }),
    )
  }
  function launch() {
    if (e.storageError) return error('Profile unreadable.')
    if (flight && !flight.closed) return flight.focus()
    flight = window.open('./flight.html?home=' + home + (testing ? '&test=hangar' : ''), '_blank')
    if (!flight) return error('Allow pop-ups to launch the flight window.')
    clearInterval(watch)
    watch = setInterval(() => {
      if (flight.closed) {
        clearInterval(watch)
        if (!root.hidden) {
          read()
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
    if (d.page || d.section) {
      s.page = d.page || s.page
      s.section = d.section || (s.page === 'Lab' ? 'Refining' : 'Overview')
      s.mode = s.section === 'Equipment' ? 'Spaceship' : 'Ship'
      s.index = 0
      s.ore = null
    } else if (d.mode) s.mode = d.mode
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
      if (products(e, s.section)[s.index].id === 'smb') buy()
      return
    } else if ('buy' in d) return buy()
    else if (d.job) s.job = +d.job
    else if ('accept' in d) return transact((v) => mission(v.gear.profile, s.job))
    else if (d.sell) {
      const p = e.gear.profile
      if (d.sell === 'all') {
        const worth = p.hold.reduce((sum, n, i) => sum + n * orePrices[i], 0)
        return modal('Sell all', 'Sell all ore for ' + fmt(worth) + ' Credits?', 'Sell', () =>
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
        'Sell ' + ores[id],
        fmt(orePrices[id]) + ' Credits per unit<br>' + quantity(max, false),
        'Sell',
        (n) => transact((v) => sell(v.gear.profile, id, n)),
      )
    } else if (d.info)
      return modal(ores[d.info], d.info === '6' ? formula(5) : formula(d.info === '2' ? 4 : 3))
    else if (d.produce) {
      const id = +d.produce,
        max = capacity(e.gear.profile, id)
      if (!max) return modal('Required · ' + ores[id], formula(id))
      return modal('Produce ' + ores[id], quantity(max, false), 'Produce', (n) =>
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
    if (src.ore && dst.target && dst.target !== 'rocket') return apply(+src.ore, dst.target)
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
