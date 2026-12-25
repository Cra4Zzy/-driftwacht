"""Ammunition. Own designs, built from the small mechanics in form.py."""
from teile1 import part,tint,AMBER,GREEN,RED,CYAN
from teile2 import stand
from form import *
def skid(f,x0,x1,w,z,legs=2,top=-.5):
 """Transport cradle: two rails, damped legs, saddle."""
 for s in f.pair():
  f.blade([(x0-.18,w,z+.06),(x0,w,z),(x1,w,z),(x1+.18,w,z+.06)],.15,.1,IRON);[f.box(x0+.12+i*(x1-x0-.24)/4,w,z+.06,.07,.1,.03,HAZARD if i in(0,4) else STEEL,.008) for i in range(5)]
 for i in range(legs):
  x=x0+.18+(x1-x0-.36)*i/(legs-1);f.blade([(x,-w,z+.05),(x,-w*.72,(z+top)/2+.06),(x,0,top-.05),(x,w*.72,(z+top)/2+.06),(x,w,z+.05)],.16,.1,IRON,up=V(1,0,0))
  for s in f.pair():f.pipe([(x+.1,w,z+.08),(x+.1,w*.52,top+.08)],.045,STEEL);f.pipe([(x+.1,w*.76,(z+top)/2+.06),(x+.1,w*.45,top+.14)],.028,RIM);f.box(x,w*.98,z+.1,.2,.18,.08,STEEL,.02,ALU)
@part('ammo',paint=(.12,.115,.09,0,.3,.5,0,.5),mark=(.30,.05,.02,0,.2,.45,0,.5),**tint(AMBER))
def _(f):
 # Belt of charged cells hanging out of its feed box.
 f.plate([(-.98,-1.35),(.72,-1.35),(.9,-1.2),(.9,-.62),(-.98,-.62)],-.62,.92,PAINT,.05,ALU);f.plate([(-.86,-1.28),(.66,-1.28),(.8,-1.14),(.8,-.68),(-.86,-.68)],.3,.09,IRON,.03,ALU)
 f.vent(-.4,-.98,.41,.5,.4,.05,6);f.box(.3,-1.0,.42,.42,.3,.05,CIRCUIT,.012,STEEL);f.lamp(.66,-1.0,.41,.06,GLOW)
 for x in (-.8,-.1,.6):f.box(x,-1.37,-.15,.1,.06,.8,STEEL,.02,ALU);f.box(x,-1.41,.18,.16,.06,.16,IRON,.02,ALU)
 f.box(-.45,-1.37,-.2,.5,.03,.3,HAZARD,.01);f.box(.25,-1.37,-.2,.5,.03,.4,CIRCUIT,.01,STEEL)
 for i in range(7):
  y=-.55+i*.29;z=.10*sin(i*.95+.4)-.06*i*(i>3)*.5
  f.turn([(-.95,.09),(-.93,.135),(-.89,.135),(-.87,.105),(-.84,.105),(-.82,.13),(-.42,.13),(-.40,.115),(-.36,.115),(-.34,.13),(.16,.13),(.18,.115),(.21,.115),(.23,.13),(.36,.125),(.4,.1)],BRASS if i%2 else GOLD,y,z,22)
  f.rod(-.97,-.94,y,z,.05,MARK);f.rod(.38,.66,y,z,.085,GLOW);[f.hoop(.42+k*.075,.445+k*.075,.08,.118,STEEL,y,z,18) for k in range(3)];f.turn([(.64,.1),(.67,.128),(.76,.128),(.78,.115),(.98,.07),(1.08,.02)],ALU,y,z,22);f.hoop(-.06,.02,.128,.137,MARK,y,z,22)
  for x in (-.62,.28):
   f.hoop(x-.08,x+.08,.128,.165,IRON,y,z,18);f.box(x,y,z+.17,.09,.08,.03,STEEL,.008,ALU)
   if i<6:z2=.10*sin((i+1)*.95+.4)-.06*(i+1)*(i+1>3)*.5;f.blade([(x,y+.1,z-.07),(x,y+.19,z2-.07)],.13,.07,STEEL);f.rod(x-.1,x+.1,y+.145,(z+z2)/2-.07,.028,RIM,n=8)
@part('mcb25',paint=(.045,.085,.05,0,.4,.42,.35,.45),mark=(.34,.33,.28,0,.2,.45,0,.5),**tint(GREEN))
def _(f):
 # Portable reactor cell: glass column between six ribs, valve head, cooling loop.
 with stand(f):
  f.turn([(-1.05,.66),(-1.0,.80),(-.80,.80),(-.72,.70),(-.62,.66)],IRON,n=12);f.band(-.88,.80,.12,STEEL,12);f.rod(-.62,.52,0,0,.40,GLOW,n=30);f.rod(-.6,.5,0,0,.2,CORE);f.coil(-.58,.5,.44,.026,RIM,5)
  for x in (-.6,-.05,.48):f.band(x,.55,.09,IRON,6,.08,start=pi/6)
  for i in f.ring(6):
   f.blade([(-.8,0,.70),(-.55,0,.62),(.42,0,.62),(.66,0,.66)],[.22,.17,.17,.22],[.12,.14,.14,.12],PAINT,edge=ALU)
   for x in (-.34,.22):f.box(x,0,.70,.26,.10,.06,CIRCUIT if i%2 else COAL,.012,STEEL)
   f.pipe([(-.62,.13,.60),(0,.16,.66),(.55,.13,.60)],.02,(BRASS,ALU)[i%2],7);f.box(-.9,0,.86,.2,.26,.07,HAZARD if i%3==0 else STEEL,.02,ALU)
  f.turn([(.5,.60),(.56,.76),(.78,.76),(.90,.60),(.96,.44)],PAINT,n=12);f.band(.66,.755,.1,IRON,12);f.crust(.86,.98,.40,8,1,.12,3);f.turn([(.94,.30),(1.0,.34),(1.10,.34),(1.14,.26)],BRASS);f.turn([(1.12,.16),(1.2,.16),(1.22,.1)],GLOW)
  for i in f.ring(8):f.rod(.98,1.13,0,.29,.03,RIM,n=6)
 for s in f.pair():f.hose([(0,.56,.92),(.1,.86,.92),(.14,.94,.3),(.1,.9,-.5),(.02,.74,-.82)],.075,COAL);f.blade([(-.12,.66,.70),(-.12,.74,1.18),(-.12,.45,1.36),(-.12,0,1.38)],.1,.09,STEEL,up=V(1,0,0));f.box(-.12,.70,.78,.2,.16,.2,IRON,.03,ALU)
 with f.at(-.12,0,1.38,rz=pi/2):f.rod(-.3,.3,0,0,.085,COAL);[f.hoop(-.24+i*.11,-.20+i*.11,.08,.1,STEEL,n=16) for i in range(5)]
@part('mcb50',paint=(.15,.028,.018,0,.35,.4,.32,.5),mark=(.34,.33,.30,0,.2,.45,0,.5),**tint(RED,2.2))
def _(f):
 # Plasma shell: burning core in a clamped coil cage, armoured nose, pressure bottles.
 skid(f,-1.05,.75,.78,-.86,2,-.5);f.rod(-.95,.62,0,0,.43,GLOW,n=36);f.coil(-.84,.52,.45,.026,GOLD,5)
 for x in (-.80,-.14,.52):f.band(x,.51,.12,IRON,10,.06);f.hoop(x-.09,x-.065,.44,.54,ALU);f.hoop(x+.065,x+.09,.44,.54,ALU)
 for i in f.ring(4,start=.25):
  f.blade([(-.9,0,.55),(.62,0,.55)],.13,.09,PAINT if i%2==0 else IRON,edge=ALU)
  for x in (-.58,-.14,.30):f.box(x,0,.61,.27,.12,.05,(CIRCUIT,STEEL,CIRCUIT)[i%3],.012,ALU)
  f.pipe([(-.86,.10,.56),(-.3,.11,.60),(.2,.11,.58),(.6,.12,.56)],.022,BRASS if i%2 else ALU,7)
 # Tail: pump head with crusted machinery
 f.turn([(-1.62,.14),(-1.58,.24),(-1.42,.28),(-1.38,.42),(-1.12,.52),(-.88,.52)],PAINT,n=36);f.crust(-1.36,-.98,.47,14,2,.12,1);f.band(-1.42,.30,.1,STEEL,8);f.turn([(-1.70,.10),(-1.62,.12)],GLOW);f.hoop(-1.72,-1.6,.12,.17,ALU)
 # Nose: riveted cone, warning ring, fuse with needles
 f.turn([(.60,.54),(.68,.56),(.80,.54),(.96,.47)],PAINT,n=36);f.hoop(.80,.96,.44,.545,HAZARD);f.turn([(.96,.46),(1.18,.35),(1.36,.21),(1.42,.14)],PAINT,n=36);f.band(1.08,.41,.045,GOLD,0);f.turn([(1.36,.17),(1.44,.17),(1.56,.15),(1.60,.08),(1.86,.02)],STEEL,n=20)
 for i in f.ring(6):f.blade([(.98,0,.48),(1.2,0,.365),(1.40,0,.21)],.055,.05,STEEL);f.rod(1.5,1.74,0,.12,.012,RIM,n=6);f.box(.70,0,.575,.1,.07,.03,RIM,.01,RIM)
 for s in f.pair():
  f.turn([(-.82,.05),(-.76,.12),(-.1,.12),(-.04,.05)],MARK,.62,-.20,20);f.hoop(-.6,-.54,.11,.14,IRON,.62,-.20,18);f.hoop(-.3,-.24,.11,.14,IRON,.62,-.20,18);f.box(-.45,.745,-.20,.18,.02,.1,CIRCUIT,.004)
  f.hose([(-.02,.62,-.20),(.22,.70,-.16),(.42,.66,.02),(.5,.52,.16)],.055,COAL);f.hose([(-.84,.60,-.20),(-1.06,.62,-.12),(-1.26,.44,.02)],.05,COAL)
 f.cables([(-1.3,.24,.42),(-.9,.36,.58),(-.2,.38,.55),(.62,.34,.50)],.018,4,.03)
@part('sab',paint=(.055,.085,.115,0,.45,.38,.32,.45),mark=(.30,.31,.33,0,.3,.42,0,.4),**tint(CYAN,2.1))
def _(f):
 # Siphon: two jointed jaws draw power out of a cracked crystal.
 f.segments([(-1.62,.30,.24,0),(-1.36,.52,.42,0),(-.72,.54,.44,0),(-.48,.36,.32,0)],[PAINT,IRON,PAINT],n=4,lift=(0,.03));f.nozzle(-1.86,0,0,.20,.34,STEEL,petals=8)
 with f.at(-1.02,0,.46):f.crust(-.42,.36,.02,1,4,.09,5) if False else None
 f.box(-1.18,0,.50,.36,.50,.1,CIRCUIT,.02,ALU);f.vent(-.80,0,.49,.28,.46,.08,5);[f.box(-1.44+i*.62,s*.40,.42,.1,.1,.08,HAZARD,.02,STEEL) for i in range(2) for s in (-1,1)]
 # Drum that holds the crystal
 f.crust(-.52,-.26,.34,14,1,.1,2,glow=.2);f.turn([(-.46,.16),(-.26,.30),(-.20,.36),(-.12,.36),(-.10,.26)],IRON,n=16);f.band(-.18,.37,.08,ALU,10,.04)
 with f.at(rx=.4):f.turn([(-.25,.12),(.0,.25),(.42,.29),(.80,.17),(1.22,.01)],GLOW,n=6);f.turn([(-.2,.06),(.3,.14),(1.1,.01)],CORE,n=6)
 for a,x,t,l,r in ((.3,-.02,.55,.62,.10),(1.5,.02,.5,.55,.09),(2.6,-.04,.62,.5,.11),(3.9,.0,.5,.64,.09),(5.2,-.02,.58,.52,.1)):
  with f.at(x,0,0,rx=a):
   with f.at(0,0,.14,ry=-t):f.turn([(0,r*.6),(l*.45,r),(l,.008)],GLOW,n=5)
 for s in f.pair():
  # Jaw: shoulder, upper arm, claw
  with f.at(-.62,.60,0):f.turn([(-.0,.0)]*1+[(.001,.001)],IRON) if False else f.box(0,0,0,.36,.26,.40,IRON,.05,ALU)
  f.scales([(-.60,.62,0),(-.18,.86,.02),(.32,.90,.02),(.62,.84,0)],[.20,.24,.22,.18],[.36,.42,.38,.32],[PAINT,IRON,PAINT],7,edge=ALU,gap=.14)
  f.blade([(.60,.84,0),(.98,.70,0),(1.32,.44,0),(1.52,.20,0)],[.2,.19,.12,.03],[.36,.30,.18,.04],PAINT,edge=ALU);f.blade([(.70,.93,0),(1.02,.79,0),(1.34,.52,0)],[.05,.06,.03],[.14,.13,.06],GOLD)
  for x,y in ((.12,.76),(.40,.74),(.66,.66),(.92,.55)): # collector needles towards the crystal
   f.box(x,y,0,.12,.10,.24,STEEL,.02,ALU);f.pipe([(x,y-.04,0),(x+.03,y-.26,0)],.035,BRASS,8,.008)
  with f.at(.62,.86,0,ry=-pi/2):f.turn([(-.25,.10),(-.22,.14),(.22,.14),(.25,.10)],STEEL,n=18);f.rod(-.28,.28,0,0,.06,GLOW)
  f.pipe([(-.52,.40,.24),(-.05,.62,.27)],.05,STEEL);f.pipe([(-.2,.55,.26),(.22,.76,.24)],.03,RIM);f.hose([(-1.1,.50,.2),(-.75,.74,.34),(-.25,.98,.28),(.3,1.02,.22),(.58,.92,.18)],.05,COAL)
  f.box(-.02,.99,.02,.34,.03,.2,CIRCUIT,.006,STEEL);f.box(-1.08,.545,.02,.42,.05,.24,MESH,.012,ALU);f.cables([(-1.2,.46,.32),(-.7,.6,.42),(-.2,.5,.42),(-.22,.34,.22)],.018,4,.04)
