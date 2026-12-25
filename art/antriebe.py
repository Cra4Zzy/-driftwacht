"""Drives and drones. Own designs, built from the small mechanics in form.py."""
from teile1 import part,tint,AMBER,ICE,CYAN,SUN
from munition import skid
from form import *
def bell(f,x,y,z,r,l,petals=14,ring=HAZARD):
 """Nozzle with a cooling jacket, igniters and warning ring."""
 f.nozzle(x,y,z,r,l,IRON,petals=petals)
 with f.at(x,y,z):
  f.coil(l*.08,l*.52,r*.99,r*.05,BRASS,4);f.band(l*.62,r*.92,r*.18,STEEL,8,r*.07)
  for i in f.ring(4,start=.4):f.box(l*.3,0,r*1.06,l*.34,r*.2,r*.16,IRON,.015,ALU);f.pipe([(l*.46,0,r*1.12),(l*.74,r*.1,r*1.08),(l*.92,0,r*.72)],r*.06,ALU,7)
@part('g1010',paint=(.15,.135,.10,0,.25,.5,.45,.65),mark=(.30,.05,.02,0,.2,.45,0,.5),**tint(AMBER))
def _(f):
 # Patched up starter drive: one bell, open pump, dented tank.
 skid(f,-.65,.95,.5,-.95,2,-.42);bell(f,-.62,0,0,.46,.92,12)
 f.turn([(.24,.32),(.28,.46),(.92,.46),(1.10,.36),(1.24,.14)],PAINT,n=28);f.band(.36,.46,.09,IRON,8);f.band(.86,.46,.09,IRON,8);f.box(.60,.0,.46,.34,.5,.05,MARK,.015,ALU);f.box(.62,-.44,.1,.3,.06,.26,HAZARD,.01)
 f.box(.46,0,.56,.5,.34,.16,IRON,.03,ALU)
 with f.at(.46,0,.66,ry=-pi/2):f.turn([(0,.15),(.05,.15),(.07,.11),(.2,.11),(.22,.15),(.27,.15)],STEEL,n=18);[f.hoop(.08+i*.03,.092+i*.03,.1,.14,ALU,n=18) for i in range(4)]
 f.hose([(.66,.0,.66),(.98,.04,.78),(1.26,.02,.5),(1.24,0,.12)],.06,COAL);f.pipe([(.24,.06,.62),(.02,.1,.72),(-.2,.06,.5)],.045,BRASS)
 for s in f.pair():f.pipe([(-.25,.38,.2),(.25,.6,.22),(.8,.55,.05)],.045,ALU);f.cables([(-.1,.4,-.1),(.3,.58,-.22),(.8,.5,-.2)],.018,4,.04);f.box(.1,.36,.32,.2,.14,.12,STEEL,.02,ALU)
 with f.at(1.06,0,.0,rz=0):f.turn([(.16,.07),(.24,.07),(.26,.03)],GLOW,n=12)
@part('g2010',paint=(.085,.105,.13,0,.35,.45,.45,.55),mark=(.33,.32,.28,0,.2,.45,0,.5),**tint(AMBER))
def _(f):
 # Twin bells under a common heat exchanger.
 skid(f,-.5,.95,.72,-1.0,2,-.5)
 for s in f.pair():
  bell(f,-.66,.48,-.1,.38,.95);f.turn([(.28,.30),(.32,.37),(.86,.37),(1.08,.24),(1.16,.10)],PAINT,.48,-.1,26);f.band(.0,.0,.0001,IRON,0,.00001) if False else None
  with f.at(0,.48,-.1):f.band(.40,.37,.08,IRON,8);f.crust(.48,.84,.36,10,2,.07,4,(-.02,.45));f.turn([(1.14,.07),(1.2,.07),(1.22,.03)],GLOW,n=12)
  f.hose([(.92,.48,.22),(1.12,.40,.42),(1.02,.2,.62),(.74,.1,.62)],.07,COAL);f.pipe([(.1,.50,.3),(.12,.36,.52),(.3,.2,.6)],.05,BRASS);f.cables([(-.2,.82,.0),(.3,.92,.02),(.8,.80,-.04)],.018,4,.04)
 f.box(.25,0,.58,1.0,.5,.34,IRON,.05,ALU);[f.box(-.16+i*.1,0,.79,.035,.62,.16,STEEL if i%2 else ALU,.008) for i in range(8)];f.box(.70,0,.80,.18,.4,.1,CIRCUIT,.015,ALU)
 for s in f.pair():f.vent(.25,.262,.58,.7,.02,.02,2) if False else f.box(.25,.27,.60,.7,.04,.18,MESH,.012,ALU);f.lamp(-.2,.18,.76,.045,GLOW)
@part('g3210',paint=(.24,.135,.035,0,.3,.42,.42,.55),mark=(.33,.32,.28,0,.2,.45,0,.5),**tint(SUN))
def _(f):
 # Ring turbine: two bladed wheels in a duct full of ancillaries.
 skid(f,-.5,.5,.66,-1.3,2,-1.0);f.hoop(-.68,-.54,.78,1.0,ALU,n=48);f.hoop(-.54,.42,.86,1.0,PAINT,n=48);f.hoop(.42,.58,.76,1.02,STEEL,n=48);f.hoop(.58,.64,.82,.96,HAZARD,n=48)
 f.crust(-.48,.38,.99,26,4,.10,1,glow=.06);f.band(-.60,1.0,.1,IRON,20,.04);f.band(.50,1.02,.1,IRON,20,.04);f.hoop(-.46,-.36,.70,.86,GLOW,n=48)
 for x,n,t in ((-.2,20,.65),(.22,16,-.6)):
  for i in f.ring(n):
   with f.at(x,0,.54,rz=t):f.box(0,0,0,.035,.19,.60,STEEL if n==20 else ALU,.01,ALU)
 f.turn([(-.86,.05),(-.68,.18),(-.4,.27),(.2,.30),(.56,.26),(.76,.15),(.92,.03)],IRON,n=28);f.turn([(-.92,.03),(-.82,.10)],CORE,n=12);f.coil(-.5,-.1,.29,.022,GOLD,4);f.turn([(.80,.12),(.86,.09)],GLOW,n=16)
 for i in f.ring(5,start=.5):f.blade([(.56,0,.22),(.68,0,.5),(.58,0,.90)],.13,.09,IRON,edge=ALU);f.pipe([(.64,.07,.26),(.78,.07,.55),(.68,.07,.86)],.025,BRASS)
 for s in f.pair():f.hose([(-.3,1.02,.3),(-.1,1.22,.0),(.2,1.18,-.4),(.36,.98,-.52)],.07,COAL)
 f.box(-.05,0,1.12,.6,.46,.16,IRON,.04,ALU);f.box(-.18,0,1.22,.24,.3,.05,CIRCUIT,.012,ALU);f.vent(.12,0,1.20,.2,.36,.06,4)
@part('g3310',paint=(.075,.075,.082,0,.5,.42,.42,.5),mark=(.36,.20,.03,0,.25,.45,0,.5),**tint(SUN))
def _(f):
 # Three bells in a welded frame around a central tank.
 skid(f,-.4,1.0,.66,-1.12,2,-.72)
 for i in f.ring(3):
  bell(f,-.74,0,.54,.35,.98);f.hose([(.24,0,.58),(.62,.06,.66),(.98,.0,.46),(1.1,0,.24)],.06,COAL)
  f.blade([(-.12,0,1.0),(.62,0,.96),(1.06,0,.42)],.15,.1,MARK,edge=ALU);f.box(.2,0,1.06,.36,.11,.05,CIRCUIT,.01,STEEL)
 for x in (-.12,.42):
  for i in f.ring(3,start=pi/3):f.box(x,0,.46,.13,1.0,.08,IRON,.02,ALU);[f.box(x,y,.51,.07,.07,.04,RIM,.01,RIM) for y in (-.36,.36)];f.pipe([(-.12,.40,.44),(.42,-.40,.44)],.03,STEEL)
 f.turn([(-.2,.14),(-.1,.24),(.5,.24),(.62,.34),(1.0,.34),(1.18,.26),(1.3,.1)],PAINT,n=28);f.crust(.64,.98,.34,12,2,.08,2,glow=.1);f.band(1.06,.31,.07,STEEL,8);f.turn([(1.28,.08),(1.36,.08),(1.38,.03)],GLOW,n=12);f.coil(-.08,.48,.26,.024,GOLD,5)
@part('g6900',paint=(.04,.055,.07,0,.5,.36,.4,.45),mark=(.34,.34,.33,0,.25,.42,0,.4),**tint(CYAN,2.1))
def _(f):
 # Ion drive: naked light column between field coils, wired by hand.
 skid(f,-.95,1.05,.58,-1.0,3,-.62);f.rod(-1.3,1.0,0,0,.49,GLOW,n=36);f.turn([(-1.42,.2),(-1.3,.34)],CORE,n=24);f.coil(-1.15,.9,.51,.018,RIM,5)
 for i in range(5):
  x=-.98+i*.44;f.hoop(x-.08,x+.08,.46,.57,GOLD if i%2 else BRASS,n=36);[f.hoop(x-.06+k*.05,x-.04+k*.05,.56,.582,COAL,n=30) for k in range(3)];f.hoop(x+.09,x+.12,.46,.60,ALU,n=30);f.hoop(x-.12,x-.09,.46,.60,ALU,n=30)
 for i in f.ring(4,start=pi/4):
  f.scales([(-1.42,0,.70),(-.6,0,.68),(.3,0,.68),(1.05,0,.66)],[.14,.17,.17,.16],.13,[PAINT,IRON],7,edge=ALU,gap=.1)
  for x in (-1.0,-.35,.3):f.box(x,0,.765,.3,.11,.04,CIRCUIT,.01,ALU);f.box(x+.3,0,.77,.09,.14,.06,STEEL,.015,ALU)
  f.cables([(-1.2,.12,.60),(-.4,.2,.60),(.4,.16,.60),(1.0,.12,.62)],.018,4,.04)
 for i in f.ring(5,start=.4):f.box(-.98+.44*i,0,.62,.2,.16,.1,IRON,.02,ALU)
 f.hoop(-1.52,-1.30,.34,.74,IRON,n=40);f.hoop(-1.60,-1.50,.42,.64,ALU,n=40);f.band(-1.40,.75,.16,STEEL,14,.04)
 for i in f.ring(12):f.box(-1.55,0,.53,.14,.05,.16,GLOW if i%3==0 else COAL,.01,STEEL)
 f.turn([(.92,.58),(.98,.70),(1.30,.66),(1.52,.46),(1.62,.24)],PAINT,n=32);f.crust(1.0,1.30,.66,18,2,.09,3,glow=.12);f.hoop(1.32,1.38,.56,.66,HAZARD);f.turn([(1.60,.2),(1.7,.18),(1.72,.1)],GLOW,n=20)
 for i in f.ring(3,start=.5):f.hose([(1.28,0,.74),(1.62,.05,.70),(1.74,0,.4),(1.64,0,.16)],.055,COAL)
@part('engine',paint=(.075,.10,.15,0,.42,.38,.42,.45),mark=(.38,.38,.38,0,.25,.4,0,.4),**tint(ICE,2.3,.8))
def _(f):
 # Vector drive: big bell, four steered vanes, four trim jets, open gear train.
 skid(f,-.35,1.25,.66,-1.2,2,-.66);f.nozzle(-.86,0,0,.66,1.35,IRON,petals=22);f.coil(-.7,-.1,.665,.03,GOLD,4)
 for i in f.ring(4,start=pi/4):
  f.blade([(1.05,0,.60),(.5,0,.96),(-.4,0,1.08),(-1.2,0,1.02),(-1.95,0,.74)],[.30,.44,.50,.42,.14],[.12,.15,.13,.09,.05],PAINT,edge=ALU)
  f.box(-.55,0,1.15,.66,.24,.05,CIRCUIT,.012,ALU);f.box(-1.22,.0,1.09,.34,.26,.04,MARK,.01,ALU);f.box(.12,0,1.14,.24,.32,.08,HAZARD,.015,ALU)
  for s in f.pair():f.pipe([(-.9,.14,1.10),(-.2,.17,1.17),(.4,.13,1.08)],.02,BRASS,7);f.box(-.95,.16,1.08,.07,.05,.05,RIM,.01,RIM)
  f.rod(-.45,.45,0,.82,.045,RIM);f.rod(.05,.62,0,.82,.085,STEEL);f.hoop(.05,.12,.08,.115,ALU,0,.82,16);f.hose([(.6,0,.82),(.86,.1,.86),(1.02,.1,.66)],.045,COAL)
 for i in f.ring(4):f.nozzle(-.32,0,.88,.17,.62,STEEL,petals=8);f.pipe([(.3,0,.88),(.72,0,.84),(1.0,0,.58)],.055,BRASS);f.lamp(.5,.16,.74,.045,GLOW)
 oct=[(cos(a*pi/4+pi/8),sin(a*pi/4+pi/8)) for a in range(8)];f.segments([(.5,.60,.60,0),(1.15,.66,.66,0),(1.6,.42,.42,0)],[IRON,PAINT,IRON],n=4,face=oct);f.crust(.62,1.1,.62,16,3,.10,2,glow=.1)
 f.turn([(1.58,.32),(1.66,.36),(1.76,.34),(1.8,.24)],ALU);f.turn([(1.78,.22),(1.86,.2),(1.9,.1)],GLOW,n=24)
 for i in f.ring(6):f.hose([(1.3,0,.60),(1.62,.03,.58),(1.72,0,.40)],.04,COAL)
# ------------------------------------------------------------------ drones
@part('flax',paint=(.17,.18,.20,0,.35,.42,.42,.5),mark=(.34,.10,.015,0,.25,.45,0,.55),**tint(CYAN,2))
def _(f):
 # Hunter: armoured eye, two jointed scythe wings, sensor crown, four small jets.
 f.turn([(-.86,.14),(-.74,.32),(-.3,.44),(.22,.44),(.5,.34)],IRON,n=20);f.crust(-.66,.18,.43,16,4,.09,1,glow=.08);f.band(.30,.42,.09,STEEL,10)
 f.turn([(.46,.27),(.58,.27),(.70,.19),(.76,.05)],GLOW,n=28);f.hoop(.42,.62,.26,.38,ALU,n=32);f.hoop(.36,.44,.36,.44,MARK,n=32);f.turn([(.74,.08),(.80,.05),(.81,.01)],CORE,n=16)
 for i in f.ring(6):f.blade([(.36,0,.42),(.62,0,.36),(.80,0,.22)],.07,.05,STEEL,edge=ALU)
 f.box(-.22,0,.53,.5,.3,.12,PAINT,.04,ALU);f.box(-.16,0,.60,.24,.18,.03,CIRCUIT,.008,ALU)
 for y,l in ((-.08,.62),(.02,.9),(.1,.5)):f.pipe([(-.4,y,.56),(-.52-l*.3,y*1.4,.62+l*.55)],.014,RIM,6);f.box(-.52-l*.3,y*1.4,.62+l*.55,.04,.04,.04,GLOW,.008,GLOW)
 for s in f.pair():
  with f.at(-.12,.60,.02):f.box(0,0,0,.42,.26,.26,IRON,.05,ALU);f.box(0,0,.14,.26,.16,.04,HAZARD,.01,ALU)
  f.scales([(-.05,.72,.04),(.2,1.02,.08),(.3,1.25,.08)],[.34,.32,.3],[.16,.15,.13],[PAINT,IRON],4,edge=ALU)
  # Scythe: three overlapping plates with a hot cutting edge
  f.blade([(1.72,.70,-.08),(1.35,1.14,.0),(.7,1.44,.06),(-.1,1.46,.07),(-.9,1.16,.03),(-1.55,.62,-.06)],[.03,.20,.36,.40,.26,.05],[.03,.07,.11,.11,.07,.03],PAINT,edge=ALU)
  f.blade([(1.05,1.30,.10),(.45,1.42,.14),(-.2,1.40,.14),(-.8,1.16,.10)],[.06,.18,.20,.06],.06,MARK,edge=STEEL);f.pipe([(1.45,1.16,.0),(.75,1.58,.05),(-.1,1.63,.06),(-.95,1.30,.02)],.018,GLOW,7)
  for x in (.62,.28,-.06,-.40):f.box(x,1.32-abs(x)*.05,.19,.18,.12,.05,CIRCUIT if x in(.28,-.4) else IRON,.012,ALU)
  f.hose([(-.4,.38,.16),(-.5,.8,.22),(-.42,1.18,.14)],.045,COAL);f.pipe([(.2,.40,.10),(.42,.80,.14),(.6,1.24,.10)],.03,STEEL);f.cables([(-.1,.45,.3),(.05,.85,.24),(.1,1.2,.18)],.014,4,.03)
  f.nozzle(-1.0,.26,.14,.13,.36,STEEL,petals=8);f.nozzle(-1.0,.24,-.18,.13,.36,STEEL,petals=8);f.barrel(.35,1.75,.52,-.22,.05);f.box(.32,.50,-.2,.34,.14,.16,IRON,.03,ALU)
@part('iris',paint=(.22,.125,.03,0,.35,.4,.42,.55),mark=(.35,.34,.30,0,.25,.42,0,.4),**tint(SUN,2))
def _(f):
 # Aperture: nested lens in a ring of eight hinged petals, gears showing underneath.
 with f.at(ry=-pi/2):
  f.turn([(-.62,.16),(-.50,.42),(-.28,.62),(.04,.60)],IRON,n=28);f.crust(-.30,.02,.60,22,2,.10,1,glow=.1);f.hoop(.0,.14,.42,.62,STEEL,n=48);f.band(.07,.63,.1,IRON,16,.035);f.hoop(.12,.22,.30,.46,ALU,n=40);f.hoop(.10,.13,.46,.56,CIRCUIT,n=40)
  f.turn([(.06,.32),(.18,.28),(.28,.17),(.32,.03)],GLOW,n=32);f.turn([(.24,.10),(.33,.07),(.35,.01)],CORE,n=16)
  for i in f.ring(24):f.box(.17,0,.44,.05,.06,.05,GOLD,.01,GOLD)
  for i in f.ring(8):
   # Hinge with piston, broad petal in two layers, live lane along its spine
   f.box(-.04,0,.70,.2,.30,.14,STEEL,.03,ALU);f.rod(-.14,.10,.0,.70,.07,RIM,n=12);m=PAINT if i%2 else IRON
   f.blade([(.00,.00,.68),(.03,.14,.96),(.0,.44,1.24),(-.07,.86,1.36),(-.16,1.26,1.22)],[.30,.46,.44,.28,.05],[.09,.09,.08,.06,.03],m,up=V(1,0,0),edge=ALU)
   f.blade([(.08,.12,.92),(.06,.44,1.20),(.0,.80,1.31)],[.26,.28,.12],[.05,.05,.04],IRON if i%2 else MARK,up=V(1,0,0),edge=STEEL);f.blade([(.115,.18,.98),(.095,.44,1.20),(.045,.68,1.28)],[.10,.11,.06],.03,CIRCUIT,up=V(1,0,0),edge=ALU)
   f.pipe([(.06,-.12,.86),(.07,.20,1.20),(.02,.60,1.44),(-.08,1.0,1.46)],.02,GLOW if i%2 else BRASS,7)
   for y,z in ((.10,1.10),(.34,1.02),(.56,1.42)):f.box(.075,y,z,.05,.06,.06,RIM,.012,RIM)
   f.hose([(-.12,-.10,.62),(-.16,.14,.84),(-.06,.34,1.00)],.035,COAL);f.box(-.15,1.24,1.22,.06,.07,.07,GLOW,.01,GLOW)
  for i in f.ring(4,start=.2):f.nozzle(-.66,0,.36,.13,.32,STEEL,petals=8);f.hose([(-.5,.1,.46),(-.44,.3,.62),(-.26,.38,.62)],.04,COAL)
 for i in f.ring(3,axis='z',start=.4):f.barrel(.72,1.9,0,-.22,.055);f.box(.70,0,-.2,.34,.2,.18,IRON,.03,ALU);f.box(.70,0,-.09,.2,.12,.03,HAZARD,.008,ALU)
