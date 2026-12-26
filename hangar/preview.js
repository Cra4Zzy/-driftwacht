import { loadShip, drawShip } from '../ship.js?v=117'
import { fittings, loadout, everything, parts } from '../fittings.js?v=117'
import { ships } from '../daten.js?v=117'
import { turntable } from './drehbild.js?v=117'
import { model, paint as paintModel } from './modell.js?v=117'
// Turntables of the hangar. Every canvas[data-model] shows a live model that turns
// evenly and follows the pointer. Goods, drones and the new ships are printed views.
const turn = 15 // seconds per round
// Goods and drones are printed from all sides by art/ware.py. Drones have 32 views, everything else 64.
const goods = (id) => !ships[id]
const printedShip = (id) => id === 'k2' || !!ships[id]?.sprite?.printed
const sheets = new Map()
function sheet(id) {
  if (sheets.has(id)) return sheets.get(id)
  const small = /-\d$/.test(id), image = new Image(), ways = new Image(), cell = document.createElement('canvas'), c = cell.getContext('2d')
  image.onload = ways.onload = () => redraw?.()
  image.src = 'assets/dreh/' + id + '.webp?v=4'
  if (!small) ways.src = 'assets/dreh/' + id + '-weg.webp?v=4'
  const view = (i) => {
    // Eight views in a row, whatever their size.
    const n = image.naturalWidth / 8
    if (cell.width !== n) cell.width = cell.height = n
    else c.clearRect(0, 0, n, n)
    c.drawImage(image, (i % 8) * n, Math.floor(i / 8) * n, n, n, 0, 0, n, n)
    return cell
  }
  const q = { image, ways, draw: small ? (ctx, angle, size) => ctx.drawImage(view(Math.round(angle * 32) % 32), 0, 0, size, size) : turntable(view, ways, 64, 0.5) }
  sheets.set(id, q)
  return q
}
export function previews(root, gear) {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches
  let frame,
    last = 0,
    slow = 0,
    over = 1.5
  const views = Array.from(root.querySelectorAll('canvas[data-model]'), (canvas) => {
    const id = canvas.dataset.model
    if (ships[id] && !ships[id].sprite) return
    const v = { id, canvas, ctx: canvas.getContext('2d'), angle: 0.41, spin: !canvas.closest('button') && !reduced, speed: 0 }
    if (goods(id)) v.goods = sheet(id)
    else if (!printedShip(id)) v.model = model(id, () => paint(v))
    // Your own ship shows what is fitted. The others stand there fully armed.
    if (ships[id]) v.look = gear.profile.ship === id ? loadout(gear) : everything
    if (!canvas.closest('button')) {
      canvas.onpointerdown = (e) => {
        v.held = e.clientX
        v.speed = 0
        canvas.setPointerCapture?.(e.pointerId)
      }
      canvas.onpointermove = (e) => {
        if (v.held === undefined) return
        v.speed = (e.clientX - v.held) / 420
        v.angle = (v.angle - v.speed + 10) % 1
        v.held = e.clientX
        paint(v)
      }
      canvas.onpointerup = canvas.onpointercancel = () => (v.held = undefined)
    }
    return v
  }).filter(Boolean)
  function paint(v) {
    const { id, ctx, canvas, angle } = v,
      box = canvas.clientWidth || 256,
      // Backing store in real pixels, so nothing is stretched.
      size = Math.min(900, Math.max(96, Math.round(box * Math.min(2, window.devicePixelRatio || 1) * scaleOf(canvas))))
    if (canvas.width !== size) canvas.width = canvas.height = size
    else ctx.clearRect(0, 0, size, size)
    if (v.goods) {
      if (v.goods.image.naturalWidth) v.goods.draw(ctx, angle, size, id)
      return
    }
    if (!printedShip(id)) {
      if (v.model?.vertexData) return void paintModel(ctx, v.model, size, { angle, proj: 0.5, over, expo: 1.4, show: v.look && parts(v.look) })
      // Without WebGL 2 the printed picture stands in.
      if (v.model === null || v.model?.failed) {
        v.still ||= Object.assign(new Image(), { onload: () => paint(v), src: 'assets/module/' + id + '.webp?v=6' })
        if (v.still.naturalWidth) ctx.drawImage(v.still, 0, 0, size, size)
      }
      return
    }
    v.turn ||= turntable(printed(id, v.look), Object.assign(new Image(), { onload: () => redraw?.(), src: 'assets/ships/' + id + '-weg.webp?v=' + (id === 'k2' ? 1 : 3) }))
    const atlas = atlasOf(id)
    if (id !== 'k2' && !atlas.preview.naturalWidth) return
    v.turn(ctx, angle, size, atlas.pages.filter(Boolean).length + ' ' + !!atlas.barrels?.naturalWidth + !!atlas.guns.naturalWidth)
  }
  function rotate(t) {
    const dt = Math.min(0.1, (t - last) / 1000 || 0)
    last = t
    for (const v of views)
      if (v.spin && v.held === undefined) {
        v.angle = (v.angle + dt / (v.goods ? 9 : turn) - v.speed + 1) % 1
        v.speed *= Math.exp(-dt * 5)
        paint(v)
      }
    // Weak graphics: fewer samples instead of a jerky turn.
    slow = slow * 0.9 + dt * 0.1
    if (slow > 0.03 && over > 0.75) {
      over -= 0.25
      slow = 0.016
    }
    frame = requestAnimationFrame(rotate)
  }
  const refresh = () => views.forEach(paint)
  redraw = refresh
  refresh()
  if (views.some((v) => v.spin)) frame = requestAnimationFrame(rotate)
  return () => {
    cancelAnimationFrame(frame)
    redraw = null
    for (const v of views) v.model?.waiting?.clear()
  }
}
// The hangar is zoomed as a whole. clientWidth does not contain that factor.
const scaleOf = (el) => {
  const w = el.getBoundingClientRect?.().width
  return w && el.clientWidth ? Math.max(0.5, w / el.clientWidth) : 1
}
// One of the 64 printed views with its guns, drawn on a canvas of its own.
const printed = (id, look) => {
  const canvas = Object.assign(document.createElement('canvas'), { width: 768, height: 768 }),
    ctx = canvas.getContext('2d')
  return (i) => {
    // pose() foreshortens the course, so feed it the matching screen direction.
    const a = (i / 64) * 2 * Math.PI,
      heading = Math.atan2(-Math.cos(a) * 0.7, Math.sin(a)),
      atlas = atlasOf(id),
      // Smaller hulls fill the picture like the big ones.
      px = Math.round((768 * 16) / ships[id].sprite.span)
    ctx.clearRect(0, 0, 768, 768)
    drawShip(ctx, atlas, { heading }, px, 0)
    fittings(ctx, look, heading, px, atlas)
    return canvas
  }
}
const cache = new Map()
function atlasOf(id) {
  if (!cache.has(id)) cache.set(id, loadShip(() => redraw?.(), id))
  return cache.get(id)
}
let redraw
