"""D-09 textured orbital hub. Orthographic, with shadows baked at sprite scale."""
from pathlib import Path
src=Path('build-catalog.py').read_text()
exec(src[:src.index('for id in (sys.argv')].replace('10,7,8 if id in ships else 6','-5,-14,9').replace('720 if id in ships else 520','960').replace('samples=16','samples=24'))
op.wm.read_factory_settings(use_empty=True)
exec('if True:\n'+src[src.index(" dark=mat('Gunmetal'"):src.index(' tint=[')])
cyan=mat('Ice',(.04,.67,1),.1,3)
gold=mat('Clearance',(1,.34,.023),.1,2.4)
def ring(radius,width,z,h,metal,count,start=0,gap=.015):
 for j in range(count):
  a=start+j*2*m.pi/count
  arc=m.pi/count-gap
  pts=[(r*m.cos(t),r*m.sin(t)) for r,t in [(radius-width,a-arc),(radius,a-arc),(radius,a+arc),(radius-width,a+arc)]]
  plate(pts,z,h,metal[j%len(metal)],min(h*.15,.045))
def radial(x,z,l,w,h,material,a,t=0):
 box(x*m.cos(a)-t*m.sin(a),x*m.sin(a)+t*m.cos(a),z,l,w,h,material)
 b.context.object.rotation_euler.z=a
for r,z,h,a in [(1.4,-1.7,1,dark),(1.54,-1.34,.14,silver),(1.75,-.3,1.9,steel),(1.96,.6,.28,ceramic),(1.78,.79,.13,black),(1.68,.92,.16,brass),(1.55,1.13,.23,steel),(1.1,1.3,.28,dark),(.88,1.53,.22,silver),(.72,1.68,.12,black),(.61,1.81,.16,ceramic),(.24,2.23,.9,steel),(.4,2.48,.1,silver),(.12,2.86,.75,brass),(.046,3.55,.71,silver),(.059,3.92,.1,gold)]:disk(0,0,z,r,h,a,24)
ring(1.65,.13,.8,.075,[cyan,black,cyan],48)
ring(4.22,1.13,-.1,.71,[dark],32,gap=.001)
ring(4.24,.15,-.21,.17,[steel,steel,brass,steel],32)
ring(4.25,.13,.085,.068,[cyan,black,black,gold],32)
ring(4.27,1.25,.33,.2,[silver,steel,ceramic,steel],32)
ring(3.92,.48,.448,.095,[dark,steel],32)
ring(4.22,.13,.45,.07,[brass,silver,ceramic,silver],32)
for j in range(8):
 a=m.pi*j/4
 radial(2.59,.05,2,.75,.66,dark,a)
 radial(2.57,.42,2,.54,.11,steel,a)
 for s in [-1,1]:radial(2.35,.49,1.44,.062,.07,brass,a,s*.29)
 radial(3.72,.44,1.75,.72,.56,steel,a)
 radial(3.72,.77,1.35,.58,.21,ceramic,a)
 for u in range(5):radial(3.32+u*.16,.89,.075,.36,.065,dark,a)
 radial(4.57,.41,.13,.58,.32,black,a);radial(4.65,.41,.06,.36,.08,gold,a)
 if j%2==0:
  radial(4.73,-.28,1.82,.64,.56,dark,a)
  radial(5.6,-.11,.76,1.46,.92,steel,a)
  radial(5.69,.42,.49,1.16,.22,ceramic,a)
  for s in [-1,1]:
   radial(5.7,.04,.68,.29,1.52,brass,a,s*.77)
   radial(5.7,.86,.54,.17,.08,cyan,a,s*.77)
   radial(5.7,1.27,.05,.05,.86,silver,a,s*.77)
for i in [-1,1]:
 for j in range(3):disk(i*.83,.52-j*.4,1.78,.051,.77+j*.36,silver,10)
for j in range(12):
 a=j*m.pi/6
 radial(1.77,-.44,.3,.49,1.49,steel,a)
 for q in range(3):radial(1.93,-.75+.27*q,.03,.24,.055,cyan,a)
render('d09')
