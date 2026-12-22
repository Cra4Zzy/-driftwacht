const fs = require('fs')
let defs = '',
  body = ''
const add = (x) => (body += x)
function grad(id, palette, axis = 'x') {
  let a = palette.split(' '),
    rad = axis === 'r',
    tag = rad ? 'radialGradient' : 'linearGradient'
  defs +=
    '<' +
    tag +
    ' id="' +
    id +
    '" ' +
    (rad ? '' : axis === 'y' ? 'x2="0" y2="1"' : axis === 'd' ? 'x2="1" y2=".6"' : '') +
    '>' +
    a
      .map((p, i) => {
        const [col, at] = p.split(':')
        return (
          '<stop offset="' + (at || +(i / (a.length - 1)).toFixed(4)) + '" stop-color="#' + col + '"/>'
        )
      })
      .join('') +
    '</' +
    tag +
    '>\n'
}
const tube =
  '111217 63646a:.065 ffffff:.165 dee3e9:.21 989a9e:.32 484a4e:.43 24262b:.57 35373f:.78 121219:.9 07080a'
const alloy =
  '141418 65676a:.05 ffffff:.086 84868c:.118 282b31:.22 383940:.34 969799:.51 45484e:.64 17191e:.83 282930:.93 08090c'
for (const [id, p] of [
  ['tube', tube],
  ['alloy', alloy],
  ['rim', '030303 656970 fefeff a7acb3 434448 0a0a0f 383940 080809'],
  ['black', '08090b 282a2d 50535a 18191c 101116 050506'],
  ['amber', 'a74d00 ffa31d fff1a4 ffffff ffd576 e07700'],
]) {
  grad(id, p)
  grad(id + 'V', p, 'y')
}
grad('face', '040509 36393e 15171b 2c2f34 0c0f17 20222b 0b0c11', 'd')
grad('silver', '15171c 585960 26272d c2c3c4 61636a 2b2c31 686970 121319', 'd')
grad('dock', '18191b 9e9fa2:.05 46474b:.09 26272b:.18 111216:.48 212328:.85 424345:.94 0c0d0f', 'y')
grad('tank', '121216 eef0f3 bbbcc0 4c4e51 26272d 16181d 111116 303136')
grad('lens', 'ffffff c1ffff 68d6fa 225396 0b1014', 'r')
grad('blue', '101728 6d91be bdd6fc 283651 0d1117')
grad('bolt', 'ffffff a4a6a8 45464b 202125 0a0b0d', 'r')
defs +=
  '<pattern id="grid" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="#404149"/><path d="M0 5L5 0" stroke="#96999d" stroke-width=".7"/><circle cx="2.5" cy="2.5" r="1.85" fill="#060709" stroke="#111" stroke-width=".35"/></pattern><pattern id="brush" width="3" height="15" patternUnits="userSpaceOnUse"><path d="M0 1H3M0 4H3M0 6H3M0 11H3" stroke="#fff" opacity=".14" stroke-width=".35"/><path d="M0 2H3M0 6.5H3M0 10H3M0 13H3" stroke="#000" opacity=".25" stroke-width=".55"/></pattern>'
for (const [id, c] of [
  ['sun', 'ff990e'],
  ['ice', '7ceaff'],
  ['dark', '000000'],
  ['white', 'ffffff'],
])
  defs +=
    '<radialGradient id="' +
    id +
    '"><stop stop-color="#' +
    c +
    '"/><stop offset="1" stop-color="#' +
    c +
    '" stop-opacity="0"/></radialGradient>'
const f = (c) => (c[0] === '#' ? c : 'url(#' + c + ')')
const r = (x, y, w, h, c, b = 0, a = 1) =>
  add(
    '<rect x="' +
      x +
      '" y="' +
      y +
      '" width="' +
      w +
      '" height="' +
      h +
      '" rx="' +
      b +
      '" fill="' +
      f(c) +
      '" opacity="' +
      a +
      '"/>\n',
  )
const oval = (x, y, w, h, c, a = 1) =>
  add(
    '<ellipse cx="' +
      x +
      '" cy="' +
      y +
      '" rx="' +
      w +
      '" ry="' +
      h +
      '" fill="' +
      f(c) +
      '" opacity="' +
      a +
      '"/>',
  )
const path = (d, c) => add('<path d="' + d + '" fill="' + f(c) + '"/>')
function frame(x, y, w, h, t = 5) {
  r(x - 1, y - 1, w + 3, h + 4, '#050608', 3)
  r(x, y, w, h, 'alloyV', 2)
  r(x, y, t, h, 'tube', 2)
  r(x + w - t, y, t, h, 'rim', 2)
  r(x + t, y + t, w - t * 2, h - t * 2, '#0c0e11')
  path('M' + x + ' ' + y + 'h' + w + 'l-' + t + ' ' + t + 'H' + (x + t) + 'Z', 'tubeV')
  path('M' + x + ' ' + (y + h) + 'h' + w + 'l-' + t + ' -' + t + 'H' + (x + t) + 'Z', 'rimV')
}
// Orthographic metal fittings. Coordinates are in the 860 × 667 console grid.
grad(
  'steel',
  '0a0c11 373c42:.045 a9aeb3:.11 f9fbff:.17 c7c9cd:.235 5d6267:.37 363940:.47 25262b:.51 111317:.56 34373b:.74 535760:.84 23252c:.93 0c0c10',
  'y',
)
grad(
  'chrome',
  '000106 282b31:.035 ffffff:.115 f6f9ff:.19 868890:.255 5c5d61:.28 464b4f:.36 292b30:.52 101216:.61 1b1d22:.82 858891:.93 3a3b42:.96 131417',
)
grad(
  'lever',
  '323439 ffffff:.08 f8fcff:.21 898f96:.42 454950:.54 23262b:.69 08080b:.86 35373f:.94 0e1013',
)
grad('shade', '000006 252730 54545a 2d2f35 14151b 262830 0c0e13')
grad('disc', 'eff4fa 46474d a1a6ae 3c4047 13151b 0b0c11', 'r')
grad('lit', 'ff7800 ffc242 ffeeb3 ffffff fffdec ffe5aa ff9e0a 823100')
grad('tubeLight', '477380 a6ecff ecffff c4fbff 76d4fd 275163')
grad('elbow', '0a0b0f 61656a:.03 eef1f6:.13 91989e:.22 1b1b20:.43 15161b:.58 414249:.83 090a0d')
grad('shell', '06090f 55575d:.12 1f2227:.35 131720:.67 0c0d13', 'd')
grad('reflect', '303332 46484f 707174 b7b6b8 898a90 57595f 2b2d31 494b50 1f2025', 'd')
const group = (x, y) => add('<g transform="translate(' + x + ' ' + y + ')">')
const end = () => add('</g>\n')
const stroke = (d, c, w, a = 1) =>
  add(
    '<path d="' +
      d +
      '" stroke="' +
      f(c) +
      '" fill="none" stroke-width="' +
      w +
      '" opacity="' +
      a +
      '" stroke-linecap="round"/>',
  )
function bolt(x, y, z = 2.2) {
  oval(x + 0.4, y + 0.6, z + 0.6, z + 0.6, '#090a0e')
  oval(x, y, z, z, 'steel')
  oval(x, y, z * 0.45, z * 0.45, '#13151a')
  stroke('M' + (x - z * 0.49) + ' ' + (y + z * 0.32) + 'l' + z + ' -' + z * 0.65, '#090b0e', 0.7)
}
function pipe(x, y, w, h) {
  group(x, y)
  r(0, 3, w + 2, h + 4, '#050609', h / 2, 0.67)
  r(0, 0, w, h, 'steel', h / 2)
  const band = (i, s = 4) => {
    r(i - 1, -1, s + 2, h + 2, '#0c0c10', 1)
    r(i, -1, s, h + 2, 'steel', 1)
    r(i, -0.6, 0.65, h + 1, '#e5eafa', 0, 0.66)
    r(i + s - 1, 0, 1, h, '#000', 0, 0.75)
  }
  for (let i = 18; i < w - 13; i += 16) {
    stroke('M' + i + ' 0q-4 ' + h / 2 + ' 0 ' + h, '#0d0e11', 1.8)
    stroke('M' + (i + 0.8) + ' 0q-4 ' + h / 2 + ' 0 ' + h, '#f4fcff', 0.7, 0.64)
  }
  band(6, 7)
  band(w - 13, 7)
  band(Math.floor(w * 0.55), 9)
  r(Math.floor(w * 0.55) + 3, -1, 1.6, h + 2, '#090a0c', 0, 0.64)
  oval(w * 0.27, h * 0.17, w * 0.24, 1.6, 'white', 0.87)
  oval(w * 0.77, h * 0.15, w * 0.13, h * 0.29, 'white', 0.59)
  end()
}
function light(x, y, w, h) {
  group(x, y)
  r(-6, -6, w + 12, h + 12, 'blackV', 2)
  r(-4, -4, w + 8, h + 8, 'rim', 2)
  r(-2, -2, w + 4, h + 4, '#1c1205', 2)
  oval(w / 2, h / 2, w * 3.35, h * 1.75, 'sun', 0.72)
  r(0, 0, w, h, 'lit', 1)
  for (const i of [1, h - 2]) r(0, i, w, 1, '#c57512', 0, 0.87)
  r(w * 0.19, 0, w * 0.1, h, '#eb8724', 0, 0.42)
  r(w * 0.4, 1, w * 0.26, h - 2, '#fff')
  oval(w / 2, h / 2, w * 0.91, h * 0.85, 'white', 0.86)
  oval(w / 2, h / 2, w * 3.1, h * 0.14, 'sun', 0.44)
  oval(w / 2, h / 2, w * 2.35, h * 0.045, 'white', 0.45)
  for (const i of [-5, h + 2]) r(-3, i, w + 6, 3, 'steel', 0.8, 0.94)
  end()
}
function handle(x, y) {
  group(x, y)
  for (const i of [0, 112]) {
    r(-5, i - 2, 22, 18, 'blackV', 6)
    r(-4, i, 16, 14, 'steel', 4)
    r(-2, i + 1, 2.4, 11, 'rim')
  }
  const d = 'M1 7H9Q16 7 17 20Q22 61 17 105Q16 119 9 119H1'
  stroke('M3 11H10Q20 11 21 24Q26 65 21 109Q20 124 11 124H3', '#05060a', 17, 0.66)
  stroke(d, 'lever', 15)
  stroke('M11 7Q16 10 17 20Q22 61 17 105Q16 116 11 119', '#bbc2c8', 6, 0.65)
  stroke('M12 9Q14 11 15 20Q20 61 15 105Q14 116 12 117', '#ffffff', 2.4, 0.85)
  stroke('M0 4H9Q13 4 14 19Q18 61 14 105Q13 116 8 116H0', '#fff', 1.5, 0.92)
  stroke('M1 11H7Q11 11 12 21Q16 60 12 104Q11 122 6 123H1', '#838388', 0.9, 0.65)
  for (const i of [8, 118]) oval(6, i, 15, 7, 'white', 0.77)
  oval(14, 61, 6, 40, 'white', 0.25)
  end()
}
function grille(x, y, w, h) {
  r(x - 2, y - 2, w + 4, h + 4, 'rimV', 2)
  r(x, y, w, h, 'grid')
  r(x, y, w, 2, '#000', 0, 0.7)
}
function save(name, w, h) {
  const svg =
    '<svg xmlns="http://www.w3.org/2000/svg" width="' +
    w +
    '" height="' +
    h +
    '" viewBox="0 0 ' +
    w +
    ' ' +
    h +
    '"><defs>' +
    defs +
    '</defs>\n' +
    body +
    '</svg>'
  fs.writeFileSync('assets/ui/' + name + '.svg', svg.replace(/(\d+\.\d{3})\d+/g, '$1'))
  body = ''
}
// Reflected light in brushed panels
function rings(x, y, n) {
  group(x, y)
  for (let i = 3; i < n; i += 2.41) ovalRing(i)
  function ovalRing(i) {
    add(
      '<circle r="' +
        i +
        '" stroke="#bce2ef" fill="none" stroke-width=".58" opacity="' +
        (0.045 + 0.03 * Math.sin(i)) +
        '"/>',
    )
  }
  end()
}
r(29, 12, 808, 215, 'shell', 5)
rings(352, 120, 105)
for (const x of [30, 822]) {
  r(x, 27, 19, 170, 'rim', 10)
  r(x + 6, 21, 10, 182, 'chrome', 5)
  for (let i of [49, 171]) r(x + 4, i, 15, 6, 'steel', 1)
}
r(53, 12, 246, 214, 'reflect')
r(53, 12, 246, 214, 'brush', 0, 0.48)
oval(215, 140, 110, 66, 'white', 0.42)
for (let x of [54, 109, 180, 295, 428, 596, 817]) r(x, 12, 3, 214, 'rim', 1, 0.65)
r(55, 214, 244, 12, 'alloyV')
r(57, 18, 22, 44, 'rim', 2)
grille(61, 22, 13, 35)
for (let x of [83, 98, 113, 128, 143, 158, 173, 188, 203, 220, 245, 270]) {
  r(x, 46, 12, 72, 'chrome', 4)
  r(x - 1, 96, 14, 4, 'steel')
  oval(x + 6, 116, 12, 13, 'dark')
  oval(x + 6, 115, 9, 10, 'chrome')
  oval(x + 6, 116, 7, 9, 'steel', 0.52)
  bolt(x + 6, 115, 4)
}
r(52, 102, 90, 77, 'blackV', 12)
for (let i = 0; i < 6; i++) r(60 + i * 13, 110, 12, 62, 'chrome', 2)
for (let y of [98, 150]) {
  r(51, y, 96, 23, 'steel', 6)
  r(54, y + 1, 81, 20, 'tank', 4, 0.48)
  r(64, y, 9, 22, 'chrome', 2)
  r(85, y, 6, 22, 'chrome', 2)
  pipe(95, y + 4, 116, 13)
  r(187, y - 1, 14, 23, 'steel', 3)
  r(190, y - 1, 2, 23, '#000', 0, 0.41)
  oval(207, y + 10, 14, 14, 'disc')
  bolt(207, y + 10, 7)
  oval(203, y + 5, 9, 6, 'white', 0.5)
}
r(52, 111, 12, 49, 'chrome', 3)
oval(239, 197, 72, 37, 'dark')
oval(239, 177, 41, 17, 'tank')
oval(239, 209, 40, 15, 'blue')
r(198, 177, 82, 35, 'tank')
r(199, 209, 80, 5, 'blackV')
r(200, 177, 78, 32, 'brush', 0, 0.37)
oval(217, 172, 26, 10, 'white', 0.33)
for (let x of [186, 271])
  for (let y of [178, 197]) {
    r(x - 2, y - 2, 24, 14, 'blackV', 7)
    r(x, y, 21, 10, 'steel', 5)
    r(x + 8, y, 2, 10, 'chrome')
    bolt(x + 15, y + 5, 2)
  }
r(299, 14, 522, 209, 'brush', 0, 0.31)
frame(403, 25, 362, 49, 6)
for (let x of [498, 519, 540]) {
  frame(x, 184, 22, 31, 2)
  for (let y = 187; y < 214; y += 7) r(x + 2, y, 18, 6, 'blackV')
}
for (let x of [306, 601, 809]) for (let y of [20, 217]) bolt(x, y)
r(45, 223, 792, 4, 'blackV')
r(35, 227, 805, 439, 'face')
r(43, 227, 142, 438, 'dock')
r(44, 227, 140, 432, 'brush', 0, 0.46)
for (let x of [31, 178, 823]) r(x, 227, 13, 437, 'chrome')
r(184, 227, 54, 437, 'shade')
r(185, 227, 53, 437, 'brush', 0, 0.45)
r(188, 227, 47, 437, 'dock', 0, 0.52)
for (let i = 0; i < 10; i++) r(48 + i * 14, 554, 1, 99, '#aaa', 0, 0.12)
r(57, 616, 108, 27, 'blackV')
oval(146, 628, 70, 43, 'white', 0.5)
r(61, 620, 103, 16, 'amber', 0, 0.55)
r(54, 638, 114, 4, 'rimV')
oval(145, 631, 34, 32, 'white', 0.68)
r(190, 398, 45, 2, 'rimV')
light(195, 303, 18, 22)
for (let y of [249, 486]) handle(206, y)
oval(211, 439, 36, 68, 'ice', 0.42)
for (let x of [203, 212])
  for (let y of [405, 433, 461]) {
    r(x - 1, y - 2, 9, 28, 'black', 4)
    r(x, y, 7, 24, 'tubeLight', 3)
    r(x + 2, y + 2, 2, 19, '#fff', 1, 0.9)
    oval(x + 3, y + 10, 12, 24, 'ice', 0.57)
  }
for (let y of [242, 385, 478, 625, 647]) for (let x of [192, 232]) bolt(x, y)
frame(238, 227, 583, 432, 10)
r(249, 239, 560, 408, 'black', 1)
for (let x of [331, 689])
  for (let y of [237, 648])
    for (let i = 0; i < 3; i++) {
      r(x + 21 * i, y, 17, 6, 'tubeLight', 3)
      oval(x + 21 * i + 9, y + 3, 17, 11, 'ice', 0.55)
    }
for (let x of [250, 798]) for (let y of [250, 352, 454, 556]) grille(x, y, 9, 82)
save('hull', 860, 667)
r(0, 0, 600, 410, 'face')
r(0, 0, 597, 410, 'brush', 0, 0.5)
for (let y of [45, 68, 92, 115, 232, 255, 318, 348, 380]) r(246, y, 173, 19, 'blackV')
for (let y of [81, 138, 327]) pipe(238, y, 130, 10)
for (let x of [413, 449]) {
  r(x, 200, 34, 90, 'chrome')
  for (let y of [221, 249, 258]) r(x - 1, y, 36, 5, 'steel')
}
frame(1, 0, 260, 347, 7)
r(9, 8, 244, 330, '#383d43')
for (let x of [22, 149]) grille(x, 354, 96, 15)
pipe(21, 381, 215, 22)
pipe(256, 228, 145, 16)
frame(312, 0, 273, 218, 6)
frame(318, 267, 257, 139, 7)
light(277, 174, 23, 37)
light(498, 232, 20, 20)
light(268, 375, 18, 22)
for (let x of [527, 554])
  for (let y of [233, 245]) {
    r(x - 1, y - 1, 23, 8, 'blackV', 3)
    r(x, y, 21, 6, 'amberV', 3)
    oval(x + 11, y + 3, 24, 12, 'sun', 0.55)
  }
for (let x of [8, 243, 302, 591]) for (let y of [360, 399]) bolt(x, y)
save('bay', 610, 410)
