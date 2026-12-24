import { loadGear, saveGear, move, switchSet, available, testing, stats } from './equipment.js?v=108'
import { purchase, maximum, isAmmo } from './hangar-catalog.js?v=108'
import { mission, refine, sell, upgrade, ores } from './hangar/profile.js?v=108'
import { chassis, products, amounts, fmt } from './hangar/views.js?v=108'
import { previews } from './hangar/preview.js?v=108'
export function createHangar(root, logout) {
  let home, e, s, stop, flight, watch, drag, dialog, note
  const read = () => {
    e = {}
    loadGear(e, home, testing)
  }
  function render() {
    // Keep the reading position of every scrolling area.
    const at = [...root.querySelectorAll('.platte')].map((el) => el.scrollTop),
      same = root.dataset.view === s.page + s.section
    stop?.()
    root.innerHTML = chassis(e, s, home)
    root.dataset.view = s.page + s.section
    if (same) root.querySelectorAll('.platte').forEach((el, i) => (el.scrollTop = at[i] || 0))
    dialog = root.querySelector('dialog')
    stop = previews(root, e.gear)
    if (e.storageError) say('Spielstand nicht lesbar. Es wird nichts gespeichert.')
  }
  function say(text) {
    clearTimeout(note)
    root.querySelector('.hinweis')?.remove()
    const el = document.createElement('p')
    el.className = 'hinweis'
    el.setAttribute('role', 'status')
    el.textContent = text
    root.append(el)
    note = setTimeout(() => el.remove(), 3200)
  }
  function ask(title, text, action, yes) {
    dialog.innerHTML = `<h2>${title}</h2><p>${text}</p><div><button class="still">Abbrechen</button><button class="start">${action}</button></div>`
    const [no, go] = dialog.querySelectorAll('button')
    no.onclick = () => dialog.close()
    go.onclick = () => {
      dialog.close()
      yes()
    }
    dialog.showModal()
  }
  function transact(change, ok) {
    const before = JSON.stringify(e)
    navigator.locks.request('flight-' + home + testing, { ifAvailable: true }, (lock) => {
      if (!lock) return say('Dein Schiff ist gerade im Flug. Kehre erst zurück.')
      read()
      if (JSON.stringify(e) !== before) {
        render()
        return say('Der Spielstand hat sich geändert. Bitte noch einmal.')
      }
      const valid = change(e),
        saved = valid && saveGear(e, home)
      read()
      render()
      if (!valid) say('Das geht gerade nicht. Prüfe Platz und Guthaben.')
      else if (!saved) say('Speichern fehlgeschlagen.')
      else if (ok) say(ok)
    })
  }
  function buy() {
    const list = products(e, s.section),
      it = list[Math.min(s.index, list.length - 1)],
      max = maximum(e, it)
    if (!max || it.owned || it.preview) return
    const n = isAmmo(it.id) ? Math.min(s.amount || 100, max) : 1
    const done = () => transact((v) => purchase(v, it.id, n), (n > 1 ? fmt(n) + ' × ' : '') + it.name + ' gekauft')
    if (it.ship) ask(it.name + ' kaufen?', it.name + ' ersetzt dein jetziges Schiff. Teile ohne Platz kommen ins Lager.', 'Kaufen', done)
    else done()
  }
  function boost(ore, key) {
    transact((v) => {
      const old = stats(v.gear).shield
      if (!upgrade(v.gear.profile, ore, key, 1)) return false
      if (old) v.pilotShield *= stats(v.gear).shield / old
      return true
    }, ores[ore] + ' eingesetzt')
  }
  function install(v, address) {
    const item = available(v.gear).find((it) => 'store:' + it.id === address)
    if (!item) return false
    const set = v.gear.sets[v.gear.active]
    if (s.mode === 'drohnen') return set.drones.some((bay, i) => bay?.includes(null) && move(v, address, 'bay' + i + ':' + bay.indexOf(null)))
    return move(v, address, item.group + ':' + set[item.group].indexOf(null))
  }
  function launch() {
    if (e.storageError) return say('Spielstand nicht lesbar.')
    if (flight && !flight.closed) return flight.focus()
    flight = window.open('./flight.html?home=' + home + (testing ? '&test=hangar' : ''), '_blank')
    if (!flight) return say('Bitte erlaube Pop-ups, damit sich das Flugfenster öffnen kann.')
    clearInterval(watch)
    watch = setInterval(() => {
      if (!flight.closed) return
      clearInterval(watch)
      if (!root.hidden) {
        read()
        render()
      }
    }, 400)
  }
  root.onclick = (event) => {
    const b = event.target.closest('button')
    if (!b || b.disabled || b.closest('dialog')) return
    const d = b.dataset
    if ('start' in d) return launch()
    if ('logout' in d) return logout()
    if ('buy' in d) return buy()
    if ('accept' in d) return transact((v) => mission(v.gear.profile, s.job))
    if (d.config) return transact((v) => switchSet(v, +d.config))
    if (d.slot) {
      if (b.draggable) transact((v) => (d.slot.startsWith('store:') ? install(v, d.slot) : move(v, d.slot, 'store')))
      return
    }
    if (d.sell === 'all')
      return transact((v) => {
        v.gear.profile.hold.forEach((n, i) => sell(v.gear.profile, i, n))
        return true
      }, 'Alles verkauft')
    if (d.sell) return transact((v) => sell(v.gear.profile, +d.sell, v.gear.profile.hold[d.sell]), ores[d.sell] + ' verkauft')
    if (d.produce) {
      const [id, n] = d.produce.split(':').map(Number)
      return transact((v) => refine(v.gear.profile, id, n), fmt(n) + ' × ' + ores[id] + ' hergestellt')
    }
    if (d.boost) return boost(+d.boost.split(':')[0], d.boost.split(':')[1])
    if (d.page) s.page = d.page
    else if (d.section) Object.assign(s, { section: d.section, index: 0 })
    else if (d.mode) s.mode = d.mode
    else if (d.product) s.index = +d.product
    else if (d.amount) s.amount = +d.amount
    else if (d.job) s.job = +d.job
    else return
    render()
    root.querySelector(Object.entries(d).map(([k, v]) => `[data-${k}="${v}"]`)[0])?.focus({ preventScroll: true })
    // On phones the details sit below the shelf.
    if ((d.product || d.job) && innerWidth <= 820) root.querySelector('.pruefstand, .befehl').scrollIntoView({ block: 'start' })
  }
  root.ondragstart = (event) => {
    drag = event.target.closest?.('[data-slot]')?.dataset.slot
    event.dataTransfer.setData('text/plain', drag || '')
  }
  root.ondragend = () => (drag = null)
  root.ondragover = (event) => {
    if (drag) event.preventDefault()
  }
  root.ondrop = (event) => {
    event.preventDefault()
    const from = drag,
      to = event.target.closest('[data-slot],[data-store]')?.dataset
    drag = null
    if (from && to) transact((v) => move(v, from, to.slot && !to.slot.startsWith('store') ? to.slot : 'store'))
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
      s = { page: 'werft', section: 'uebersicht', mode: 'schiff', job: 0, index: 0, amount: 100 }
      read()
      root.hidden = false
      render()
    },
    hide() {
      clearInterval(watch)
      clearTimeout(note)
      stop?.()
      root.hidden = true
      root.replaceChildren()
    },
  }
}
