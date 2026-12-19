"""Driftwacht display capitals. Coordinates on a 10 unit cap grid."""
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from pathlib import Path
forms={
'B':'00 0A 8A A8 A6 95 A4 A2 80 / 32 72 74 34 / 36 76 78 38',
'C':'02 08 2A AA A8 38 32 A2 A0 20',
'D':'00 0A 7A A7 A3 70 / 32 62 73 77 68 38',
'E':'00 0A AA A8 38 36 96 94 34 32 A2 A0',
'F':'00 0A AA A8 38 36 86 84 34 30',
'G':'02 08 2A AA A8 38 32 72 74 54 56 A6 A0 20',
'H':'00 0A 3A 36 76 7A AA A0 70 74 34 30',
'I':'00 0A 3A 30',
'J':'02 72 7A AA A2 80 00',
'K':'00 0A 3A 36 46 7A AA 65 A0 70 44 34 30',
'L':'00 0A 3A 32 92 90',
'M':'00 0A 3A 66 9A CA C0 90 96 62 36 30',
'N':'00 0A 3A 74 7A AA A0 70 36 30',
'O':'02 08 2A 8A A8 A2 80 20 / 32 72 78 38',
'P':'00 0A 8A A8 A5 83 33 30 / 35 75 78 38',
'Q':'02 08 2A 8A A8 A3 92 B0 20 / 32 62 44 74 78 38',
'R':'00 0A 8A A8 A5 83 A0 70 53 33 30 / 35 75 78 38',
'S':'00 02 72 74 24 06 08 2A AA A8 38 36 86 A4 A2 80',
'T':'0A BA B8 78 70 40 48 08',
'U':'02 0A 3A 32 72 7A AA A2 80 20',
'V':'0A 3A 63 9A CA 80 40',
'W':'0A 3A 34 68 94 9A CA C0 90 64 30 00',
'X':'0A 4A 67 8A CA 85 C0 80 63 40 00 45',
'Y':'0A 4A 67 8A CA 74 70 50 54',
'Z':'08 0A AA A8 42 A2 A0 00 02 68',
'1':'06 4A 7A 70 40 47 24',
'2':'00 05 16 76 78 08 0A 8A A8 A5 84 34 32 A2 A0',
'3':'00 02 72 74 24 26 76 78 08 0A 8A A8 A6 95 A4 A2 80',
'4':'03 0A 3A 35 65 6A 9A 95 A5 A3 93 90 60 63',
'5':'00 02 72 74 04 0A AA A8 38 36 86 A4 A2 80',
'6':'02 08 2A AA A8 38 36 86 A4 A2 80 20 / 32 72 74 34',
'7':'0A AA A8 50 20 78 08',
'8':'02 04 15 06 08 2A 8A A8 A6 95 A4 A2 80 20 / 32 72 74 34 / 36 76 78 38',
'9':'00 02 72 74 24 06 08 2A 8A A8 A2 80 / 36 76 78 38',
'-':'04 06 76 74'
}
forms['A']='00 08 2A 8A A8 A0 70 73 33 30 / 35 75 78 38'
forms['0']=forms['O']
for l in 'AOU':forms[l+'e']=forms[l]+' / 2B 2D 4D 4B / 6B 6D 8D 8B'
forms['space']=forms['.notdef']=''
glyphs={};metrics={};widths={}
for k,s in forms.items():
 pen=TTGlyphPen(None);width=280
 for part in s.split(' / ') if s else []:
  pts=[(int(a,16)*65+37,int(b,16)*70) for a,b in part.split()]
  width=max(width,max(x for x,y in pts))
  pen.moveTo(pts[0])
  for p in pts[1:]:pen.lineTo(p)
  pen.closePath()
 glyphs[k]=pen.glyph();metrics[k]=(width+70,37 if s else 0);widths[k]=width+70
fb=FontBuilder(1000,isTTF=True);fb.setupGlyphOrder(['.notdef']+[k for k in glyphs if k!='.notdef'])
fb.setupCharacterMap({**{ord(k):k for k in forms if len(k)==1},32:'space',196:'Ae',214:'Oe',220:'Ue'})
fb.setupGlyf(glyphs);fb.setupHorizontalMetrics(metrics);fb.setupHorizontalHeader(ascent=930,descent=-130)
fb.setupNameTable({'familyName':'Werft','styleName':'Bold','psName':'Werft-Bold','fullName':'Werft Bold'})
fb.setupOS2(sTypoAscender=930,sTypoDescender=-130,usWinAscent=930,usWinDescent=130,usWeightClass=700)
fb.setupPost();fb.font.flavor='woff';fb.save('assets/werft.woff')
pen=SVGPathPen(None);x=0
for k in 'DRIFTWACHT':
 glyphs[k].draw(TransformPen(pen,(1,0,.24,-1,x,750)),fb.font['glyf']);x+=widths[k]
Path('assets/insignia.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-840 -50 {x+1100} 950">
<defs><linearGradient id="t" x2="0" y2="1">
<stop stop-color="#ffffff"/><stop offset=".18" stop-color="#eceff3"/><stop offset=".46" stop-color="#9aa7ad"/><stop offset=".49" stop-color="#576067"/><stop offset=".55" stop-color="#b2bfc8"/><stop offset=".81" stop-color="#ffffff"/><stop offset="1" stop-color="#757b80"/>
</linearGradient><path id="letters" d="{pen.getCommands()}"/></defs>
<use href="#letters" transform="translate(0 60)" stroke="#040507" stroke-width="65"/>
<use href="#letters" fill="url(#t)" stroke="#ddd" stroke-width="11"/>
<path fill="#f1b553" d="M-830 750L-335 50H-80L-565 750ZM-460 750L-156 324H-40L-142 750Z"/></svg>''')
