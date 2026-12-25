"""Flyable hulls. One unit is one sixteenth of the K2 cell. Own designs."""
from teile1 import part,tint,ICE,CYAN,AMBER
from form import *
def spine(f,x0,x1,n,w,h,z):
 for i in range(n):x=x0+(x1-x0)*(i+.5)/n;f.box(x,0,z,(x1-x0)/n*.55,w,h,STEEL if i%2 else IRON,.02,ALU)
def slit(f,x,y,z,w,h,l):
 """Flat thrust-vectoring outlet: two jaws around a glowing slot."""
 with f.at(x,y,z):
  f.hull([(l,w*.86,h*.9),(l*.55,w,h*1.05),(l*.1,w*.98,h)],IRON);f.box(-.02*l,0,0,l*.3,w*1.7,h*1.15,GLOW,.01,GLOW);f.box(-.2*l,0,0,.03,w*1.5,h*.5,CORE,.005,CORE)
  for d in (1,-1):
   f.blade([(l*.3,0,d*h*.98),(-l*.25,0,d*h*.92),(-l*.75,0,d*h*.62)],[w*2,w*1.95,w*1.7],[h*.3,h*.26,h*.14],PAINT if d>0 else IRON,edge=ALU,curve=2);[f.box(-l*.2,-w*.72+w*1.44*i/6,d*h*1.08,l*.75,w*.07,h*.1,STEEL,.008,ALU) for i in range(7)]
  for s in f.pair():f.blade([(l*.4,w*.98,0),(-l*.1,w*1.0,0),(-l*.6,w*.86,0)],w*.1,h*1.4,STEEL,edge=ALU,curve=2)
def lance(f,x,y,z,r,l,petals=10):
 """Long slim afterburner with a burning slot between the ribs."""
 with f.at(x,y,z):
  f.turn([(l,r*.55),(l*.8,r*.8),(l*.7,r*.8)],IRON);f.rod(-r*.1,l*.72,0,0,r*.62,GLOW,n=24);f.turn([(-r*.5,r*.35),(-r*.2,r*.55)],CORE,n=20)
  for i in f.ring(petals):f.blade([(l*.8,0,r*.82),(l*.3,0,r*.92),(-r*.3,0,r*.88),(-r*.9,0,r*.70)],[r*.34,r*.36,r*.32,r*.16],[r*.18,r*.2,r*.15,r*.07],PAINT if i%2 else IRON,edge=ALU,curve=2)
  f.hoop(l*.42,l*.50,r*.8,r*1.06,STEEL,n=30);f.hoop(l*.12,l*.18,r*.8,r*1.04,MARK,n=30)
from waffen import saddle,gun,cradle,cannon,turntable,rack
@part('phoenix',paint=(.118,.104,.076,0,.3,.5,.55,.95),mark=(.150,.046,.013,0,.3,.5,.5,1.0),grain=1.6,**tint(AMBER,1.9))
def _(f):
 # Patched up work skiff: thin body, bare frame at the back, two unequal outriggers, tool arm.
 f.segments([(-.9,.2,.2,.05),(-.5,.36,.3,.05),(.7,.4,.32,.02),(1.5,.3,.24,-.03),(2.3,.12,.1,-.1)],[IRON,PAINT,PAINT,IRON,PAINT,MARK],n=6,lift=(0,.035),gap=.06)
 f.hull([(.55,.12,.05,.3),(.8,.24,.17,.3),(1.25,.2,.12,.22),(1.7,.06,.04,.12)],GLASS);f.blade([(.55,0,.42),(.85,0,.5),(1.3,0,.36),(1.75,0,.16)],.06,.05,STEEL)
 for x in (.8,1.1):f.blade([(x,-.27,.24),(x,0,.5-(x-.8)*.3),(x,.27,.24)],.05,.04,STEEL,up=V(1,0,0))
 f.nozzle(-2.15,0,.05,.38,.95,IRON,petals=12);f.coil(-2.0,-1.4,.40,.02,BRASS,5)
 with f.at(0,0,.05):f.crust(-1.72,-1.30,.40,12,2,.07,1,glow=.0)
 for i in f.ring(4,start=pi/4):f.pipe([(-.55,0,.3),(-1.0,0,.46),(-1.5,0,.44),(-1.9,0,.36)],.04,ALU if i%2 else STEEL);f.box(-1.12,0,.47,.12,.1,.1,IRON)
 for s in f.pair():
  f.pipe([(.35,.36,.0),(.15,.95,.08),(-.15,1.5,.0)],.055,STEEL);f.pipe([(-.35,.34,.0),(-.4,.95,.06),(-.5,1.5,.0)],.055,STEEL);f.pipe([(.3,.36,.08),(-.1,.9,.16),(-.45,1.45,.06)],.025,BRASS);f.hose([(-.3,.36,.1),(-.42,.9,.18),(-.7,1.42,.1)],.04,COAL)
  if s>0: # fuel bottle
   f.turn([(-1.4,.06),(-1.3,.20),(.45,.20),(.7,.12),(.86,.04)],PAINT,1.6,0,24)
   for x in (-1.1,-.35,.3):f.hoop(x-.05,x+.05,.19,.235,IRON,1.6,0,24)
   f.box(-.72,1.6,.205,.4,.18,.03,HAZARD,.01)
  else:f.segments([(-1.5,.06,.08,0),(-1.2,.17,.15,0),(.3,.17,.15,0),(.95,.04,.05,-.02)],[IRON,MARK,MARK],y=1.6,n=4,lift=(0,.02),gap=.05);f.vent(-.4,1.6,.17,.4,.2,.05,5)
  f.plate([(-.9,1.76),(-.15,1.76),(-.85,2.35 if s<0 else 2.15),(-1.35,2.35 if s<0 else 2.15)],-.02,.06,PAINT if s>0 else MARK,.02,ALU);f.rod(-1.95,-1.35,1.6,0,.06,STEEL);f.rod(-1.98,-1.93,1.6,0,.055,GLOW)
  f.pipe([(-.2,.2,.33),(-.05,.24,.72)],.014,ALU);f.lamp(-.95,2.2,.05,.04,LAMP if s>0 else GLOW)
 f.box(-.35,.12,.4,.4,.2,.14,IRON);f.box(-.1,-.14,.38,.24,.16,.12,DRAB);f.rod(-.5,-.2,-.15,.42,.07,STEEL);spine(f,-1.9,-.6,6,.14,.1,.3);f.box(.25,-.2,.36,.3,.22,.04,MARK,.015,ALU);f.box(.3,.22,.35,.22,.18,.03,MESH,.01,ALU)
 f.works(-.8,.45,.34,.32,1,.1,.8);f.works(-1.95,-.95,.3,.36,2,.1,.7);
 # Weapon stations
 cradle(f,1.50,-.20,.84,MARK);cannon(f,1.50,-.20,1.85,.84,PAINT);f.box(1.1,0,-.30,.7,.22,.14,IRON,.03,ALU)
 for s in f.pair():
  n='a1' if s>0 else 'b1';f.box(-.10,1.6,.24,.62,.20,.12,IRON,.03,ALU);saddle(f,-.05,1.6,.44,.88,MARK if s<0 else PAINT);gun(f,n,-.05,1.6,.44,2.05,.88,PAINT)
 f.box(-.75,0,.44,.52,.46,.24,IRON,.04,ALU);turntable(f,-.75,0,.62,.27);rack(f,-.72,0,.66,3,.92,.062,1,MARK)
 f.tip('w1',-.22,.12,.86);f.tip('w2',-.22,-.12,.86)
 f.pipe([(.9,-.4,-.05),(1.3,-.72,.05),(1.85,-.62,-.05)],.045,STEEL);f.pipe([(1.85,-.62,-.05),(2.12,-.50,-.08)],.02,RIM);f.pipe([(1.85,-.62,-.05),(2.10,-.70,-.08)],.02,RIM);f.box(1.3,-.72,.06,.12,.12,.12,MARK,.02,ALU)
@part('liberator',paint=(.040,.076,.118,0,.45,.4,1.0,.62),mark=(.225,.23,.225,0,.25,.45,.9,.7),grain=1.3,**tint(ICE,2.1))
def _(f):
 # Forward swept interceptor: smooth blue shell, white stripes, flat outlets.
 f.segments([(-3.0,.34,.26,.05),(-2.3,.60,.40,.08),(-.6,.52,.42,.08),(1.0,.34,.32,.02),(2.6,.2,.18,-.05),(3.9,.05,.05,-.12)],[IRON,PAINT,PAINT,PAINT,MARK,PAINT,STEEL],n=7,lift=(0,.03),gap=.05)
 f.hull([(.5,.14,.06,.34),(.85,.27,.24,.34),(1.6,.22,.17,.24),(2.3,.06,.05,.1)],GLASS);f.blade([(.45,0,.5),(.95,0,.63),(1.7,0,.42),(2.4,0,.15)],.07,.05,STEEL)
 for x,h in ((.9,.62),(1.3,.53),(1.7,.42)):f.blade([(x,-.3,.26),(x,0,h),(x,.3,.26)],.05,.05,STEEL,up=V(1,0,0))
 f.blade([(.2,0,.50),(-.9,0,.60),(-2.2,0,.56),(-3.1,0,.40)],[.10,.22,.24,.08],[.10,.14,.14,.06],MARK,edge=ALU);[f.box(-.5-i*.5,0,.68,.26,.10,.03,CIRCUIT,.01,STEEL) for i in range(4)]
 for s in f.pair():
  # Wing: one broad blue panel, white tip and stripe, glowing seam
  f.plate([(-2.6,.5),(-.5,.5),(.7,2.2),(2.0,3.9),(2.55,4.3),(1.75,4.35),(.2,3.1),(-1.5,1.7)],.02,.12,COAL,.04,STEEL)
  for q,m in (([(-2.35,.62),(-.62,.62),(.42,2.10),(.05,2.62),(-1.35,1.62)],PAINT),([(.18,2.68),(.52,2.20),(.78,2.55),(.42,2.88)],MARK),([(.50,2.94),(.86,2.62),(1.92,4.02),(1.66,4.12)],PAINT)):f.plate(q,.12,.08,m,.025,ALU)
  f.pipe([(-.45,.52,.12),(.72,2.2,.12),(2.0,3.88,.1),(2.5,4.28,.08)],.045,ALU);f.pipe([(-1.9,.95,.215),(-.9,1.72,.215),(.0,2.44,.215)],.028,GLOW)
  f.vent(-1.25,1.05,.20,.62,.42,.05,6);f.box(-.30,1.62,.21,.42,.26,.04,MESH,.015,ALU);f.box(-.1,2.12,.21,.30,.20,.03,CIRCUIT,.01,STEEL)
  for x,y in ((-2.1,.72),(-.75,.74),(.28,2.1),(1.7,3.98),(.6,2.96),(-1.2,1.62)):f.rod(0,0.001,0,0,.001,RIM,n=3) if False else f.box(x,y,.205,.05,.05,.03,RIM,.01,RIM)
  f.segments([(.2,.1,.1,0),(.7,.2,.19,0),(2.3,.18,.17,0),(2.9,.09,.09,0)],[IRON,MARK,PAINT],y=4.32,z=.05,n=3,lift=(0,.02));f.lamp(1.0,4.32,.27,.05,LAMP if s>0 else GLOW)
  # Intake and flat engine block
  f.hull([(-.35,.30,.20),(-.5,.36,.27),(-1.4,.40,.30),(-2.6,.46,.26),(-3.05,.44,.22)],PAINT,1.12,.12);f.box(-.33,1.12,.12,.06,.46,.26,COAL,.01,ALU);[f.box(-.30,1.12-.17+i*.085,.12,.05,.02,.25,ALU,.004) for i in range(5)]
  f.blade([(-.6,1.12,.44),(-1.6,1.12,.50),(-2.9,1.12,.38)],[.10,.34,.40],[.06,.08,.06],MARK,edge=ALU);f.box(-2.05,1.12,.54,.5,.18,.04,CIRCUIT,.01,STEEL);slit(f,-3.42,1.12,.12,.40,.17,.55)
  f.plate([(-3.0,.34),(-2.2,.36),(-3.2,1.0),(-3.7,1.0)],.5,.05,PAINT,.02,ALU);f.blade([(-1.9,.62,.42),(-2.7,.70,.86),(-3.35,.78,1.16)],[.62,.42,.22],.05,MARK,up=V(0,1,0),edge=ALU) if False else f.blade([(-1.8,.62,.45),(-2.6,.68,.80),(-3.3,.76,1.08)],[.05,.05,.04],[.46,.42,.26],PAINT,edge=ALU)
 # Weapon stations: wing tips, mid wing, chin, back
 cradle(f,2.35,-.12,1.36,MARK);cannon(f,2.35,-.12,3.0,1.36,PAINT);f.box(1.9,0,-.30,1.3,.40,.22,IRON,.05,ALU)
 for s in f.pair():
  a,b=('a1','a2') if s>0 else ('b1','b2')
  f.box(2.15,4.32,.24,.80,.26,.14,IRON,.03,ALU);saddle(f,2.15,4.32,.50,1.38,MARK);gun(f,a,2.15,4.32,.50,2.5,1.38,PAINT)
  f.blade([(.75,2.62,.18),(1.25,2.62,.30),(1.75,2.62,.20)],.34,.16,PAINT,edge=ALU);saddle(f,1.25,2.62,.55,1.32,MARK);gun(f,b,1.25,2.62,.55,2.7,1.32,PAINT)
 f.box(-1.45,0,.66,1.1,.62,.20,PAINT,.06,ALU);turntable(f,-1.45,0,.86,.42)
 for s in f.pair():rack(f,-1.38,.36,.92,3,1.35,.075,1,PAINT)
 f.tip('w1',-.66,.36,1.24);f.tip('w2',-.66,-.36,1.24)
 f.works(-3.0,-.9,.34,.40,4,.07,.8)
 for s in f.pair():f.works(.0,.001,.1,.1,1) if False else f.cables([(-.4,.55,.30),(-1.2,.66,.46),(-2.2,.66,.46),(-3.0,.60,.36)],.03,5,.05);f.hose([(.6,.36,.10),(.0,.56,.20),(-.5,.80,.18)],.055,COAL);f.box(.35,.36,.20,.5,.06,.12,MESH,.01,ALU)
@part('nostromo',paint=(.034,.034,.040,0,.65,.33,.95,.35),mark=(.135,.009,.008,0,.4,.36,.8,.7),grain=1.05,**tint((1,.10,.03),2.2,.45))
def _(f):
 # Trident: black prongs held by ribbed arches, blood red blades and fins, lance burners.
 f.segments([(-4.6,.35,.35,.15),(-3.8,.75,.6,.15),(-2.0,.8,.62,.15),(.4,.46,.42,.1),(3.2,.32,.28,0),(5.4,.07,.06,-.1)],[IRON,PAINT,PAINT,IRON,PAINT,PAINT],n=18,lift=(0,.06),gap=.08)
 f.hull([(2.5,.14,.06,.24),(2.9,.3,.26,.24),(3.7,.24,.18,.14),(4.5,.06,.05,.02)],GLASS);f.blade([(2.45,0,.42),(3.0,0,.56),(3.8,0,.35),(4.6,0,.08)],.07,.06,STEEL)
 for x,h in ((2.95,.55),(3.35,.47),(3.8,.35)):f.blade([(x,-.32,.2),(x,0,h),(x,.32,.2)],.06,.05,STEEL,up=V(1,0,0))
 # Red crest with burning ribs along the back
 f.blade([(2.2,0,.42),(.8,0,.72),(-1.4,0,1.10),(-3.2,0,1.30),(-4.7,0,1.05)],[.05,.10,.14,.12,.04],[.10,.26,.46,.52,.12],MARK,edge=ALU);f.works(-4.2,-1.2,.74,.66,2,.12,1.1)
 for i in range(8):
  x=1.4-i*.62;f.blade([(x,-.42-.03*i,.40+.03*i),(x-.18,0,.62+.035*i),(x,.42+.03*i,.40+.03*i)],.10,.08,STEEL,up=V(1,0,0),edge=ALU);f.box(x-.3,.0,.58+.03*i,.16,.44,.04,GLOW,.01,GLOW)
 for s in f.pair():
  # Arch from the hull to the side prong.
  f.scales([(-1.2,.55,.15),(-1.1,1.6,.32),(-1.7,2.7,.3),(-2.6,3.4,.12)],[1.15,1.0,.95,.9],[.34,.36,.34,.3],[PAINT,PAINT,IRON],11,edge=STEEL,gap=.2)
  f.pipe([(-1.0,.7,.42),(-.95,1.6,.55),(-1.55,2.65,.52),(-2.4,3.3,.34)],.045,GLOW);f.blade([(-.55,.62,.30),(-.45,1.65,.44),(-1.15,2.8,.40),(-2.0,3.5,.22)],[.05,.20,.20,.05],[.06,.10,.10,.05],MARK,edge=ALU)
  f.scales([(-3.3,.6,.1),(-3.5,1.6,.24),(-3.7,2.6,.2),(-3.6,3.3,.08)],[.7,.6,.6,.7],[.26,.26,.26,.26],[IRON,PAINT],9,edge=STEEL,gap=.2)
  f.segments([(-4.4,.22,.24,0),(-3.7,.46,.42,.02),(-1.6,.48,.42,.02),(.6,.34,.3,0),(3.0,.18,.17,-.04),(4.1,.04,.05,-.08)],[PAINT,PAINT,IRON],y=3.75,n=13,lift=(0,.05),gap=.08)
  # Outer blade and standing fin
  f.blade([(-3.9,4.30,.1),(-1.6,4.62,.1),(1.2,4.32,.06),(3.3,3.95,0)],[.10,.52,.34,.04],[.1,.12,.1,.04],MARK,edge=ALU);f.blade([(.9,3.75,.36),(-1.2,3.75,.62),(-3.4,3.80,.98),(-4.7,3.86,1.10)],[.05,.09,.08,.03],[.08,.30,.44,.10],MARK,edge=ALU)
  with f.at(0,3.75,0):f.works(-3.6,-.4,.42,.36,3,.07,.9);[f.box(-.9-i*.55,.40,.22,.3,.06,.08,GLOW,.01,GLOW) for i in range(4)]
  lance(f,-4.75,3.75,.02,.42,1.1);lance(f,-5.0,.42,.15,.38,1.1)
  f.hose([(-4.0,.66,.5),(-2.4,.86,.62),(-.8,.72,.52),(.8,.4,.42)],.06,COAL);f.cables([(-3.3,1.0,.42),(-2.4,1.7,.5),(-2.3,2.6,.46),(-2.7,3.3,.36)],.03,5,.07)
  g=('a1','a2') if s>0 else ('b1','b2');f.box(.45,2.55,.10,1.1,.34,.26,IRON,.05,ALU);saddle(f,.55,2.55,.48,1.6,MARK);gun(f,g[0],.55,2.55,.48,3.75,1.6,PAINT)
  f.blade([(-.75,1.18,.36),(-.1,1.22,.38),(.55,1.20,.26)],[.30,.42,.24],.20,IRON,edge=ALU);f.pipe([(-.1,1.2,.34),(-.2,.8,.40),(-.4,.45,.44)],.07,STEEL);saddle(f,.0,1.20,.68,1.45,MARK);gun(f,g[1],.0,1.20,.68,3.3,1.45,PAINT)
  f.scales([(-1.3,.62,.62),(-1.75,.95,.78),(-2.3,1.22,.80)],[.5,.62,.5],.16,[IRON,PAINT],3,edge=STEEL);turntable(f,-1.95,1.12,.98,.42);rack(f,-1.88,1.12,1.03,3,1.45,.085,1,MARK);f.pipe([(.35,2.65,.05),(.1,3.1,.1),(.0,3.45,.1)],.07,STEEL);f.pipe([(.2,2.5,.1),(-.4,2.45,.2),(-1.0,2.3,.3)],.07,STEEL)
  f.pipe([(-3.9,3.75,.4),(-4.3,3.8,1.3)],.02,ALU)
 cradle(f,2.9,-.16,1.7,MARK);cannon(f,2.9,-.16,3.6,1.7,PAINT);f.box(2.3,0,-.34,1.5,.56,.26,IRON,.06,ALU)
 f.tip('w1',-1.1,1.12,1.42);f.tip('w2',-1.1,-1.12,1.42)
@part('bigboy',paint=(.175,.088,.013,0,.3,.46,1.0,.9),mark=(.095,.097,.10,0,.55,.44,.95,.65),grain=1,**tint(AMBER,2))
def _(f):
 # Siege hauler: striped bow shield, bare reactor behind it, freight boxes, four big burners.
 for z,w,m0 in ((.16,1.0,[PAINT,PAINT,HAZARD,PAINT,IRON]),(-.42,.86,[MARK,IRON])):
  A=np.linspace(-1.12,1.12,15);f.scales([(-1.9+5.6*cos(a)*w,5.3*sin(a)*w,z) for a in A],[.7+.75*cos(a*1.25) for a in A],[.4+.16*cos(a) for a in A],m0,15 if z>0 else 23,edge=ALU if z>0 else STEEL,gap=.09)
 for i,a in enumerate(np.linspace(-.95,.95,9)):
  x,y=-1.9+5.6*cos(a),5.3*sin(a)
  with f.at(x-.1,y,.5,rz=a):f.box(0,0,.08,.52,.44,.14,IRON,.04,ALU);f.box(0,0,.17,.34,.28,.04,(CIRCUIT,MESH,STEEL)[i%3],.01,ALU);f.hose([(-.2,.1,.1),(-.7,.1,.2),(-1.1,.0,-.1)],.05,COAL)
 # Weapon stations: four on the shield, one over the bow, two racks on the arms
 for s in f.pair():
  for (y,x,z),g in (((3.05,2.35,.62),'1'),((1.42,3.15,.62),'2')):
   n=('a' if s>0 else 'b')+g;f.box(x-.05,y,z-.34,1.15,.62,.24,MARK,.06,ALU);f.box(x-.45,y,z-.18,.30,.46,.10,HAZARD,.02,ALU);saddle(f,x,y,z,1.45,PAINT);gun(f,n,x,y,z,2.95 if g=='1' else 2.7,1.45,PAINT)
  f.box(-1.9,1.66,.62,1.15,.80,.36,MARK,.06,ALU);turntable(f,-1.9,1.66,.86,.50);rack(f,-1.82,1.66,.92,4,1.55,.095,2,PAINT)
 f.box(3.0,0,.44,1.5,.86,.30,MARK,.07,ALU);cradle(f,3.05,.98,1.5,PAINT);cannon(f,3.05,.98,2.9,1.5,PAINT)
 f.tip('w1',-1.0,1.66,1.50);f.tip('w2',-1.0,-1.66,1.50)
 # Core
 f.segments([(-3.4,.7,.6,.1),(-2.7,1.15,.85,.12),(-.4,1.15,.85,.12),(.9,.8,.62,.05),(2.9,.62,.42,0)],[MARK,MARK,PAINT,MARK,IRON],n=9,lift=(0,.07),gap=.1)
 f.hull([(.5,.2,.08,.68),(.95,.44,.36,.6),(1.7,.36,.28,.42),(2.3,.1,.08,.28)],GLASS);f.blade([(.45,0,.9),(1.0,0,1.06),(1.8,0,.74),(2.4,0,.38)],.09,.07,STEEL)
 for x,h in ((1.0,1.04),(1.4,.92),(1.8,.74)):f.blade([(x,-.47,.5),(x,0,h),(x,.47,.5)],.07,.06,STEEL,up=V(1,0,0))
 with f.at(-1.55,0,.95,ry=-pi/2):
  f.turn([(-.3,.72),(-.1,.86),(.1,.86),(.18,.7)],IRON,n=40);f.crust(-.06,.1,.85,22,1,.1,3,glow=.1);f.turn([(.1,.52),(.2,.5),(.3,.34),(.34,.05)],GLOW,n=32);f.hoop(.14,.24,.52,.68,HAZARD,n=40)
  for i in f.ring(8):f.blade([(.0,0,.88),(.26,0,.76),(.40,0,.40)],.1,.08,STEEL)
 for s in f.pair():
  for x0,x1,y1,z in ((-.6,-1.2,3.1,.3),(-2.6,-3.6,2.5,.1)):f.scales([(x0,1.0,.15),(x0-.1,1.7,z+.15),((x0+x1)/2-.2,2.4,z+.1),(x1,y1,z)],[.75,.7,.62,.6],.36,[MARK,IRON],6,edge=STEEL);f.hose([(x0+.1,1.0,.5),(x0,1.8,z+.45),(x1+.2,y1,z+.35)],.08,COAL);f.pipe([(x0-.2,1.0,.45),(x0-.3,1.8,z+.4),(x1,y1-.1,z+.33)],.045,ALU)
  f.segments([(-3.0,.4,.4,0),(-2.4,.66,.60,0),(-.9,.64,.57,0),(-.1,.3,.28,0)],[MARK,PAINT,HAZARD,PAINT,MARK],y=3.55,z=.3,n=5,lift=(0,.05));f.nozzle(-3.6,3.55,.3,.58,.95,IRON,petals=18)
  f.segments([(-4.7,.36,.36,0),(-4.2,.52,.5,0),(-3.1,.5,.46,0)],[MARK,PAINT],y=2.35,z=.05,n=2,lift=(0,.04));f.nozzle(-5.2,2.35,.05,.46,.85,IRON,petals=16)
  for x,z in ((-3.55,.3),(-4.62,.05)):
   with f.at(0,3.55 if z>.1 else 2.35,z):f.hoop(x+.38,x+.54,.4,.64 if z>.1 else .54,HAZARD,n=36)
  f.scales([(-.2,3.7,.3),(1.0,3.9,.25),(2.0,3.85,.2)],[.5,.44,.4],.3,[IRON,PAINT],5,edge=STEEL)
  # Freight boxes on the arms
  for x,y,m in ((-1.95,2.52,MARK),(-2.62,3.0,MARK)):
   with f.at(x,y,.72,rz=.12):f.box(0,0,0,1.0 if y<3 else .6,.62 if y<3 else .4,.42,m,.05,ALU);[f.box(-.38+i*.19,0,.22,.06,.54 if y<3 else .36,.05,IRON,.01,STEEL) for i in range(5 if y<3 else 0)];f.box(.0,.315 if y<3 else .2,.0,.5,.03,.2,HAZARD if m==MARK else MESH,.008,ALU)
  with f.at(0,3.55,.3):f.works(-2.7,-.6,.5,.56,4,.1,1.2)
  f.lamp(-1.0,3.55,1.0,.08);f.pipe([(-.5,.9,.75),(.9,1.6,.7),(2.0,2.4,.6)],.08,STEEL)
 f.works(-3.2,-.4,1.0,.86,1,.16,1.4);f.nozzle(-3.9,0,.15,.62,.8,IRON,petals=20)
@part('k2-waffen',paint=(.062,.064,.040,0,.25,.5,.6,.6),mark=(.075,.077,.08,0,.5,.42,.6,.5),grain=1,**tint(CYAN,2))
def _(f):
 # Stations for the printed Goliath: cradle on the neck, rocket ring on the engine cover.
 with f.group('h'):cradle(f,.30,.52,1.3,PAINT);f.box(-.25,0,.34,1.2,.62,.20,MARK,.05,ALU);turntable(f,-2.55,0,1.72,.52,MARK)
 cannon(f,.30,.52,3.5,1.3,PAINT)
 for s in f.pair():rack(f,-2.45,.46,1.78,3,1.6,.095,2,PAINT)
 f.tip('w1',-1.6,.46,2.25);f.tip('w2',-1.6,-.46,2.25)
# ------------------------------------------------------------------ gates
@part('tor-klaue',paint=(.052,.054,.062,0,.65,.4,.95,.45),mark=(.085,.082,.062,0,.4,.48,.9,.6),grain=.8,**tint((.2,1,.72),2.2,.45))
def _(f):
 # Three long jaws, each reaching behind the next. The charge jumps between their tips.
 for i in f.ring(3,axis='z',start=pi/2):
  A=np.linspace(-.75,1.3,12);r=lambda a:6.3-1.55*(a+.75)
  P=[(r(a)*cos(a),r(a)*sin(a),.1+.5*max(0,a)) for a in A]
  f.scales(P,[1.0,1.9,2.2,2.1,1.9,1.7,1.5,1.3,1.1,.85,.6,.25],[.7,1.2,1.4,1.35,1.2,1.1,1.0,.85,.7,.55,.4,.2],[PAINT,IRON,PAINT,STEEL],19,edge=STEEL,gap=.12)
  O=lambda k,z:[((r(a)+k*(1.35-.45*(a+.75)))*cos(a),(r(a)+k*(1.35-.45*(a+.75)))*sin(a),p[2]+z) for a,p in zip(A[1:10],P[1:10])]
  f.blade(O(.82,.12),[.1,.6,.8,.75,.6,.5,.4,.25,.06],[.2,.34,.4,.36,.3,.26,.2,.16,.08],MARK,edge=ALU)
  f.pipe(O(-.45,.55),.1,ALU);f.pipe(O(-.72,.36),.07,BRASS)
  for a in np.linspace(-.35,.95,7):f.box((r(a)-.98+.3*(a+.35))*cos(a),(r(a)-.98+.3*(a+.35))*sin(a),.3+.4*max(0,a),.22,.22,.14,GLOW,.03,STEEL)
  with f.at(6.35*cos(-.55),6.35*sin(-.55),.1,rz=-.55+pi/2):
   f.segments([(-1.6,.6,.6,0),(-.9,1.1,.95,0),(.9,1.05,.9,0),(1.7,.6,.6,0)],[IRON,PAINT,STEEL,MARK],n=7,lift=(0,.07),gap=.09);f.works(-1.1,1.1,.9,.92,1,.16,1.6)
   f.pipe([(-.3,0,1.0),(-.35,.1,2.6)],.06,ALU,r2=.02);f.box(-.35,.1,2.6,.12,.12,.12,GLOW,.02,GLOW);f.lamp(1.3,0,.85,.12,GLOW)
   for x in (-.7,.2,.9):f.blade([(x,-.9,.1),(x-.15,-1.6,.05),(x-.35,-2.2,0)],[.5,.36,.06],[.22,.18,.06],PAINT,edge=ALU)
  t=P[-1]
  with f.at(*t,rz=2.75):f.turn([(-.25,.12),(.0,.22),(.35,.16),(.85,.01)],CORE,n=6);f.hoop(-.2,.0,.16,.36,ALU,n=20)
@part('tor-bahn',paint=(.070,.066,.055,0,.5,.44,1.0,.55),mark=(.115,.03,.018,0,.25,.48,.9,.65),grain=.8,**tint((1,.62,.28),1.9,.55))
def _(f):
 # Launch lane: two rails, five frames growing along the way.
 for s in f.pair():
  f.segments([(-7.0,.35,.4,0),(-6.0,.75,.7,0),(3.5,.62,.6,0),(7.4,.16,.2,.15)],[PAINT,IRON,PAINT,MARK,STEEL],y=3.0,n=19,lift=(0,.07),gap=.09)
  with f.at(0,3.0,0):f.works(-5.8,-2.6,.6,.66,1,.12,1.4);f.works(-.6,2.6,.55,.6,2,.12,1.3)
  f.blade([(-6.2,2.35,.1),(3.0,2.42,.1),(6.8,2.85,.2)],[.12,.12,.05],.16,CORE,edge=GLOW);f.pipe([(-6.4,3.6,.3),(-1,3.8,.42),(4.5,3.5,.3)],.09,BRASS);f.pipe([(-6.4,3.75,.1),(-1,3.95,.2),(4.5,3.6,.15)],.07,ALU)
  f.plate([(-6.6,3.6),(-3.6,3.6),(-4.6,5.6),(-6.6,5.9)],-.15,.3,PAINT,.06,ALU);f.plate([(-6.2,3.8),(-4.4,3.8),(-5.0,5.2),(-6.2,5.4)],.15,.1,MARK,.03,STEEL);f.lamp(-5.6,5.6,.3,.12)
@part('tor-bahn-oben',paint=(.070,.066,.055,0,.5,.44,1.0,.55),mark=(.115,.03,.018,0,.25,.48,.9,.65),grain=.8,**tint((1,.62,.28),1.9,.55))
def _(f):
 # The arches are a layer of their own: ships pass below them.
 for i,x in enumerate((-5.4,-2.9,-.4,2.1,4.4)):
  h=1.7+.32*i;P=[(x,-3.0,.5),(x+.15,-2.75,h*.75),(x+.25,-1.5,h+.35),(x+.25,1.5,h+.35),(x+.15,2.75,h*.75),(x,3.0,.5)]
  f.blade(P,[.75,.6,.45,.45,.6,.75],[.42,.4,.34,.34,.4,.42],PAINT if i%2 else IRON,up=V(1,0,0),edge=ALU,curve=5);f.pipe([(p[0]-.3,p[1]*.96,p[2]+.02) for p in P],.05,STEEL)
  f.box(x+.25,0,h+.62,.5,1.1,.2,MARK,.05,ALU)
  for y in (-1.6,-.55,.55,1.6):f.box(x+.1,y,h+.08,.12,.4,.1,GLOW,.02,GLOW)
@part('tor-ring',paint=(.058,.060,.066,0,.65,.4,1.0,.45),mark=(.090,.086,.062,0,.35,.48,.95,.65),grain=.8,**tint((1,.13,.06),2.2,.45))
def _(f):
 # Round gate: eight armoured blocks on a double rail, clamped by hydraulic bridges, four drive piers.
 n=8;R=6.1
 for q,z,r,m in ((5.15,.35,.13,RIM),(5.15,-.25,.13,STEEL),(6.9,.25,.12,BRASS),(6.05,-.45,.3,COAL)):f.pipe([(q*cos(a),q*sin(a),z) for a in np.linspace(0,2*pi,65)],r,m,n=8)
 for i in f.ring(n,axis='z'):
  A=np.linspace(-.29,.29,7);arc=lambda k,z:[(k*cos(a),k*sin(a),z) for a in A]
  f.scales(arc(R,0),[1.35,1.75,1.9,1.95,1.9,1.75,1.35],[.9,1.2,1.3,1.35,1.3,1.2,.9],[PAINT,IRON,PAINT],5,edge=STEEL,gap=.05)
  f.blade(arc(R+.35,.78),[.3,.62,.7,.7,.7,.62,.3],.3,MARK if i%2==0 else IRON,edge=ALU)
  f.blade(arc(R+1.15,.1),[.2,.55,.7,.75,.7,.55,.2],[.4,.7,.8,.8,.8,.7,.4],IRON if i%2==0 else PAINT,edge=STEEL)
  for a in (-.17,0,.17):
   with f.at((R-.55)*cos(a),(R-.55)*sin(a),.72,rz=a):f.box(0,0,0,.5,.42,.16,IRON,.04,ALU);f.box(-.06,0,.1,.24,.2,.06,GLOW,.02,GLOW)
  # Fine work on every block: vents, hatches, bolts, a cable loom, warning lamps, masts.
  for a in np.linspace(-.25,.25,9):
   with f.at(rz=a):
    f.box(R+.98,0,.74,.46,.06,.12,COAL,.01,STEEL);f.box(R+1.33-.35*abs(a),0,.42,.16,.2,.2,STEEL,.02,ALU);f.box(R-.18,0,.88,.10,.10,.10,RIM,.02,RIM)
  for a,l in ((-.21,.5),(-.07,.36),(.08,.62),(.22,.34)):
   with f.at(rz=a):
    f.box(R+.34,0,1.12,.42,l,.05,PAINT if i%2 else IRON,.02,ALU);f.box(R+.34,l*.28,1.16,.2,.07,.05,COAL,.01,ALU)
    for y in (-l*.42,l*.42):
     for x in (.19,.49):f.box(R+x,y,1.16,.045,.045,.04,RIM,.008,RIM)
  for k,z,q,m in ((R-.86,.60,.035,BRASS),(R-.78,.66,.03,ALU),(R-.93,.52,.03,COAL)):f.pipe([(k*cos(a)+.02*sin(40*a),k*sin(a),z) for a in np.linspace(-.3,.3,15)],q,m,n=7)
  for a in (-.24,-.12,.12,.24):
   with f.at(rz=a):f.box(R-.84,0,.62,.24,.07,.17,STEEL,.02,ALU)
  for a in (-.285,.285):
   with f.at(rz=a):f.lamp(R+.36,0,1.04,.075,LAMP);f.lamp(R+1.3,0,.72,.06,GLOW)
  if i%2==0:
   with f.at(rz=.13):f.rod(R+1.2,R+2.75,0,.42,.05,STEEL,.02);f.rod(R+2.7,R+3.15,0,.42,.018,RIM,.01);f.box(R+1.7,0,.42,.22,.26,.26,IRON,.03,ALU);f.box(R+2.3,0,.42,.05,.6,.03,ALU,.01,ALU);f.box(R+2.6,0,.42,.05,.4,.03,ALU,.01,ALU);f.lamp(R+3.15,0,.40,.045,GLOW)
   with f.at(rz=-.13):f.rod(R+1.1,R+1.7,0,.5,.07,STEEL);f.turn([(R+1.5,.10),(R+1.75,.14),(R+1.8,.42),(R+1.92,.52),(R+1.9,.46),(R+1.82,.1)],ALU,0,.5,n=24);f.rod(R+1.8,R+2.15,0,.5,.03,RIM,.015)
  # Bridge between two blocks: pistons and cables in the open gap.
  with f.at(rz=pi/n):
   for k,z in ((R-.45,.42),(R+.05,.55),(R+.55,.4)):
    f.pipe([(k,-.75,z),(k,-.2,z)],.15,STEEL);f.pipe([(k,-.3,z),(k,.75,z)],.085,RIM);f.box(k,-.72,z,.34,.16,.34,IRON,.04,ALU);f.box(k,.72,z,.34,.16,.34,IRON,.04,ALU)
   f.pipe([(R+.9,-.8,.3),(R+1.15,0,.75),(R+.9,.8,.3)],.06,BRASS);f.pipe([(R+1.05,-.8,.2),(R+1.35,0,.6),(R+1.05,.8,.2)],.05,ALU);f.pipe([(R-.8,-.8,.2),(R-.75,0,.62),(R-.8,.8,.2)],.05,ALU)
   f.box(R+.05,0,.08,2.1,.5,.12,COAL,.03,STEEL);f.box(R+.05,0,.86,.5,.34,.10,MARK,.03,ALU);f.lamp(R+.05,0,.94,.07,LAMP)
   for y in (-.36,-.12,.12,.36):f.pipe([(R-.9,y,.26),(R-.2,y*.8,.34),(R+.9,y,.24)],.035,(BRASS,COAL,STEEL,BRASS)[int((y+.4)*4)%4],n=7)
 for i in f.ring(4,axis='z',start=pi/4):
  # Piers push the wheel against the pull of the field.
  with f.at(R+2.0,0,.05,rz=pi):
   f.segments([(-1.5,.42,.42,0),(-.9,.72,.66,0),(.7,.78,.72,0),(1.2,.5,.5,0)],[MARK,IRON,PAINT],n=5,lift=(0,.07),gap=.09);f.works(-.9,.8,.6,.68,1,.12,1.3);f.box(1.15,0,.42,.5,1.5,.14,MARK,.04,ALU)
   for y in np.linspace(-.62,.62,7):f.box(1.15,y,.5,.4,.07,.04,COAL,.01,COAL)
   for s in f.pair():
    f.turn([(-1.0,.05),(-.95,.17),(-.2,.19),(-.1,.06)],BRASS,.84,.28,n=18);f.hoop(-.75,-.7,.16,.22,ALU,.84,.28,n=18);f.hoop(-.4,-.35,.16,.22,ALU,.84,.28,n=18)
    f.pipe([(-.1,.84,.28),(.5,.95,.5),(1.4,1.25,.5),(1.7,1.5,.35)],.06,COAL,n=9);f.pipe([(.2,.5,.72),(.9,.75,.75),(1.6,.95,.55)],.045,ALU,n=9)
   f.nozzle(-1.75,0,0,.5,.6,IRON,petals=16)
   for s in f.pair():f.blade([(.5,.6,.0),(-.4,1.25,-.05),(-1.5,1.6,-.1)],[.7,.5,.06],[.2,.16,.05],PAINT,edge=ALU);f.lamp(-.6,1.15,.1,.09)
