// node art/bild.cjs sheet out.png 420 id ...      contact sheet for judging the models
// node art/bild.cjs items                          pictures assets/module/<id>.webp (384 px)
// node art/bild.cjs ships id ...                   flight sheets and card pictures
// node art/bild.cjs waffen id ...                  weapon parts per view, trimmed: assets/ships/<id>-waffen.webp, waffenplan.js
// node art/bild.cjs gate                           gate pictures of the flight view
// Uses headless Chrome and the same renderer as the hangar.
const { chromium } = require(process.env.PLAYWRIGHT || '/opt/npm-tools/node_modules/playwright')
const http = require('http'), fs = require('fs'), path = require('path')
const root = path.join(__dirname, '..')
const [job, ...args] = process.argv.slice(2)
const types = { '.js': 'text/javascript', '.html': 'text/html', '.bin': 'application/octet-stream' }
const server = http.createServer((q, r) => {
  const f = path.join(root, decodeURIComponent(q.url.split('?')[0]))
  if (q.url === '/leer') return r.writeHead(200, { 'content-type': 'text/html' }).end('<canvas id=c></canvas>')
  fs.readFile(f, (e, d) => (e ? r.writeHead(404).end() : r.writeHead(200, { 'content-type': types[path.extname(f)] || 'text/plain' }).end(d)))
})
;(async () => {
  await new Promise((r) => server.listen(0, '127.0.0.1', r))
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] })
  const page = await browser.newPage()
  page.on('pageerror', (e) => console.log('FEHLER', e.message))
  page.on('console', (m) => /error/i.test(m.type()) && !/404/.test(m.text()) && console.log(m.text()))
  await page.goto('http://127.0.0.1:' + server.address().port + '/leer')
  const draw = (list) =>
    page.evaluate(async ({ list }) => {
      const { model, paint } = await import('/hangar/modell.js')
      const c = document.getElementById('c'), g = c.getContext('2d')
      c.width = list.width; c.height = list.height
      if (list.back) { g.fillStyle = list.back; g.fillRect(0, 0, c.width, c.height) }
      const part = document.createElement('canvas')
      for (const v of list.views) {
        const m = model(v.id)
        for (let i = 0; !m.vertexData && !m.failed && i < 400; i++) await new Promise((r) => setTimeout(r, 20))
        if (m.failed) throw Error('Modell ' + v.id)
        part.width = part.height = v.size
        paint(part.getContext('2d'), m, v.size, v)
        g.drawImage(part, v.x, v.y)
      }
      return c.toDataURL(list.type || 'image/png', list.quality || 0.92)
    }, { list })
  const save = async (file, list) => fs.writeFileSync(file, Buffer.from((await draw(list)).split(',')[1], 'base64'))
  if (job === 'sheet') {
    const [out, s, ...ids] = args, size = +s, cols = Math.min(+process.env.COLS || 4, ids.length)
    const proj = +process.env.PROJ || 0.5, angle = process.env.ANGLE ? +process.env.ANGLE : 0.41
    await save(out, { width: size * cols, height: size * Math.ceil(ids.length / cols), back: process.env.BACK || '#3a4149',
      views: ids.map((q, i) => { const [id, a, span, show] = q.split('@'); return { id, show: show === undefined ? undefined : show.split('+'), size, x: (i % cols) * size, y: Math.floor(i / cols) * size, angle: a ? +a : angle, proj, over: 2, span: span ? +span : undefined } }) })
  }
  if (job === 'items') {
    const ids = args.length ? args : fs.readdirSync(root + '/assets/modelle').map((f) => f.slice(0, -4)).filter((id) => !/^(tor|erz)/.test(id))
    for (const id of ids) await save(root + '/assets/module/' + id + '.webp', { width: 384, height: 384, type: 'image/webp', quality: 0.93, views: [{ id, size: 384, x: 0, y: 0, angle: 0.41, proj: 0.5, over: 3, expo: 1.4 }] })
    console.log(ids.length, 'Bilder')
  }
  if (job === 'gate') // standing gates; the ring is seen from almost straight above
    for (const [id, angle, proj, size] of [['tor-ring', 0.06, 0.93, 2048], ['tor-klaue', 0.12, 0.7, 1536], ['tor-bahn', 0.32, 0.7, 1536], ['tor-bahn-oben', 0.32, 0.7, 1536]].filter(([id]) => !args.length || args.includes(id))) await save(root + '/assets/orion/' + id + '.webp', { width: size, height: size, type: 'image/webp', quality: 0.9, views: [{ id, size, x: 0, y: 0, angle, proj, over: 2.6, span: 21.5, expo: id === 'tor-ring' ? 1.12 : 0.9 }] })
  if (job === 'ships') {
    const { ships } = await import('file://' + root + '/daten.js')
    for (const id of args) {
      const { span, cell } = ships[id].sprite
      await save(root + '/assets/ships/' + id + '.webp', { width: cell * 8, height: cell * 8, type: 'image/webp', quality: 0.86,
        views: Array.from({ length: 64 }, (_, i) => ({ id, size: cell, x: (i % 8) * cell, y: Math.floor(i / 8) * cell, angle: i / 64, proj: 0.7, over: 3, span, expo: 0.84, show: [] })) })
      await save(root + '/assets/module/' + id + '.webp', { width: 384, height: 384, type: 'image/webp', quality: 0.93, views: [{ id, size: 384, x: 0, y: 0, angle: 0.41, proj: 0.5, over: 3, expo: 1.4 }] })
      console.log(id)
    }
  }
  if (job === 'waffen') {
    const { ships } = await import('file://' + root + '/daten.js'), file = root + '/waffenplan.js'
    const plans = fs.existsSync(file) ? { ...(await import('file://' + file)).plan } : {}
    for (const id of args) {
      const { span, cell } = ships[id].sprite, size = Math.min(cell, 512)
      const r = await page.evaluate(async ({ id, span, size, k2 }) => {
        const { model, paint } = await import('/hangar/modell.js'), m = model(k2 ? 'k2-waffen' : id)
        for (let i = 0; !m.vertexData && !m.failed && i < 400; i++) await new Promise((r) => setTimeout(r, 20))
        const c = Object.assign(document.createElement('canvas'), { width: size, height: size }), g = c.getContext('2d', { willReadFrequently: true })
        const cuts = []
        for (const name of Object.keys(m.groups).filter(Boolean).sort())
          for (let i = 0; i < 64; i++) {
            g.clearRect(0, 0, size, size)
            paint(g, m, size, { angle: i / 64, proj: 0.7, over: 3, span, expo: k2 ? 0.62 : 0.84, only: [name] })
            const d = g.getImageData(0, 0, size, size).data
            let l = size, t = size, r = -1, b = -1
            for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) if (d[(y * size + x) * 4 + 3] > 6) { if (x < l) l = x; if (x > r) r = x; if (y < t) t = y; if (y > b) b = y }
            if (r < 0) { l = t = 0; r = b = 0 }
            const w = r - l + 1, h = b - t + 1, k = Object.assign(document.createElement('canvas'), { width: w, height: h })
            k.getContext('2d').drawImage(c, -l, -t)
            cuts.push({ name, i, l, t, w, h, k })
          }
        // Shelves, tall cuts first, two pixels of air.
        const W = 2048; let x = 0, y = 0, high = 0
        const plan = {}
        for (const q of [...cuts].sort((a, b) => b.h - a.h)) {
          if (x + q.w > W) { x = 0; y += high + 2; high = 0 }
          q.x = x; q.y = y; x += q.w + 2; high = Math.max(high, q.h)
        }
        const o = Object.assign(document.createElement('canvas'), { width: W, height: y + high }), og = o.getContext('2d')
        for (const q of cuts) { og.drawImage(q.k, q.x, q.y); (plan[q.name] ||= [])[q.i] = [q.x, q.y, q.w, q.h, q.l, q.t] }
        return { plan, image: o.toDataURL('image/webp', 0.9), high: o.height }
      }, { id, span, size, k2: id === 'k2' })
      fs.writeFileSync(root + '/assets/ships/' + id + '-waffen.webp', Buffer.from(r.image.split(',')[1], 'base64'))
      plans[id] = { cell: size, parts: Object.fromEntries(Object.entries(r.plan).map(([k, v]) => [k, v.flat()])) }
      console.log(id, '2048 x', r.high)
    }
    fs.writeFileSync(file, '// Made by art/bild.cjs waffen. Per part 64 views: x, y, w, h in the sheet, left, top in the cell.\nexport const plan=' + JSON.stringify(plans) + ';\n')
  }
  await browser.close()
  server.close()
})().catch((e) => { console.log(e); process.exit(1) })
