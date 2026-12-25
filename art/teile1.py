"""Lasers, drives and drones."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy # provides mathutils
from form import *
ALL={}
def part(id,**look):
 grain=look.pop('grain',1)
 def wrap(fn):ALL[id]=lambda:(lambda f:(fn(f),f)[1])(Form(id,{globals()[k.upper()]:v for k,v in look.items()},grain));return fn
 return wrap
def tint(c,k=1.8,white=.35):return dict(glow=(*c,k,0,1,0,0),core=(*[x+(1-x)*white for x in c],k*1.7,0,1,0,0))
AMBER,GREEN,RED,ICE,CYAN,VIOLET,SUN=(1,.42,.05),(.15,1,.3),(1,.09,.03),(.22,.5,1),(.05,.7,1),(.55,.18,1),(1,.72,.16)

# ------------------------------------------------------------------ lasers
def clamp(f,x=-.6,w=.5):
 f.plate([(x-.42,-w/2),(x+.42,-w/2),(x+.3,w/2),(x-.3,w/2)],-1.02,.14,IRON);f.box(x,0,-.78,.34,.3,.42,COAL)
 for s in f.pair():f.pipe([(x-.3,.2,-.9),(x-.1,.23,-.62),(x+.2,.2,-.5)],.035,ALU);f.rod(x-.12,x+.12,.21,-.74,.07,STEEL)
@part('lf1',paint=(0.108,0.108,0.1116,0,.35,.45,.5,.5),**tint(AMBER))
def _(f):
 # Single long barrel on a slim receiver.
 clamp(f,-.75);f.segments([(-1.75,.2,.22,0),(-1.5,.34,.36,0),(-.3,.34,.36,0),(.25,.2,.24,0)],[PAINT,IRON,PAINT],n=4)
 f.box(-.85,0,.42,1.2,.2,.14,IRON);[f.box(-1.3+i*.15,0,.51,.07,.26,.07,STEEL,.012) for i in range(7)]
 f.barrel(.1,2.35,0,.02,.13);f.rod(-.2,1.1,0,-.24,.05,STEEL);f.hoop(.95,1.05,.1,.2,ALU,0,.0);f.box(1.0,0,-.16,.09,.08,.2,STEEL)
 for s in f.pair():f.pipe([(-1.6,.26,.1),(-1.2,.42,.2),(-.5,.42,.16),(.0,.28,.06)],.045,BRASS);[f.box(-1.25+i*.2,.36,-.1,.11,.06,.22,COAL,.012) for i in range(4)];f.box(-.2,.345,.12,.26,.03,.07,GLOW,.01,GLOW)
 f.turn([(-1.95,.12),(-1.92,.2),(-1.72,.22)],STEEL)
@part('mp1',paint=(0.0936,0.0936,0.054,0,.15,.56,.45,.55),**tint(GREEN))
def _(f):
 # Twin short barrels with perforated jackets and side drums.
 clamp(f,-.5,.7);f.segments([(-1.4,.4,.2,0),(-1.15,.56,.3,0),(-.1,.56,.3,0),(.2,.48,.22,0)],[PAINT,PAINT,IRON],n=3)
 f.box(-.65,0,.36,.7,.5,.14,IRON);f.box(-.65,0,.45,.44,.24,.08,GLOW,.02,STEEL)
 for s in f.pair():
  f.rod(.1,1.75,.27,.03,.075,ALU);[f.hoop(.22+i*.16,.31+i*.16,.1,.165,IRON if i%2 else STEEL,.27,.03,18) for i in range(8)]
  f.turn([(1.5,.1),(1.54,.2),(1.78,.2),(1.86,.15),(1.86,.09)],IRON,.27,.03,18);f.rod(1.84,1.87,.27,.03,.07,COAL)
  with f.at(-.62,.62,-.02,rz=pi/2):
   f.turn([(0,.3),(.05,.36),(.3,.36),(.36,.3)],STEEL,n=20);f.turn([(.36,.2),(.4,.2)],COAL,n=20)
   for i in f.ring(6):f.rod(.35,.42,0,.24,.05,BRASS,n=8)
  f.pipe([(-1.3,.3,.24),(-.9,.34,.42),(-.3,.3,.4),(.15,.27,.2)],.04,STEEL)
@part('lf2',paint=(0.1152,0.036,0.0252,0,.2,.48,.5,.5),**tint(RED,2))
def _(f):
 # Open cage: three rails guide a burning rod.
 clamp(f,-1.05);f.turn([(-1.95,.18),(-1.9,.3),(-1.62,.44),(-.85,.44),(-.62,.3)],IRON,n=10)
 for i in f.ring(10):f.box(-1.25,0,.47,.62,.05,.16,STEEL if i%2 else PAINT,.012)
 f.rod(-.65,1.72,0,0,.07,CORE);f.rod(-.6,1.62,0,0,.105,GLOW,n=12)
 for i in f.ring(3,start=pi/6):
  f.blade([(-.8,0,.4),(-.4,0,.46),(.6,0,.36),(1.6,0,.25),(2.25,0,.2)],[.2,.24,.2,.15,.08],[.14,.16,.13,.11,.06],PAINT);f.pipe([(-.7,.08,.52),(.6,.08,.46),(1.5,.06,.33)],.025,ALU)
 for x,r in ((-.35,.42),(.1,.38),(.55,.34),(1.0,.3),(1.45,.26)):f.hoop(x,x+.09,r-.09,r,ALU if x>.9 else STEEL,n=20)
 f.pipe([(-1.7,0,.42),(-1.2,0,.68),(-.7,0,.56),(-.35,0,.42)],.05,BRASS);f.turn([(-2.05,.1),(-1.95,.22)],ALU)
@part('lf3',paint=(0.0324,0.03384,0.04176,0,.5,.38,.4,.3),**tint(ICE,2.2,.7))
def _(f):
 # Heavy emitter: four claws close around a crystal.
 clamp(f,-1.0,.8);f.segments([(-2.0,.3,.3,0),(-1.7,.5,.48,0),(-.8,.54,.5,0),(-.35,.42,.4,0)],[PAINT,IRON,PAINT,PAINT],n=4,lift=(0,.03))
 for i in range(8):f.hoop(-1.72+i*.115,-1.68+i*.115,.4,.64,GOLD if i in(0,7) else STEEL,n=10)
 for i in f.ring(4,start=pi/4):
  f.blade([(-.75,0,.42),(-.25,0,.66),(.4,0,.7),(1.05,0,.54),(1.65,0,.28),(2.1,0,.1)],[.26,.3,.26,.2,.13,.04],[.16,.2,.2,.16,.11,.04],PAINT)
  f.blade([(-.2,0,.79),(.4,0,.83),(1.0,0,.67)],[.1,.12,.08],.05,GOLD);f.pipe([(-.5,.1,.45),(.3,.1,.54),(1.0,.07,.42),(1.5,.04,.24)],.024,ALU);f.box(.1,0,.55,.16,.2,.1,STEEL)
 f.turn([(-.35,.1),(-.1,.26),(.35,.3),(.8,.17),(1.25,.02)],GLOW,n=6);f.turn([(-.4,.3),(-.36,.36),(-.2,.36),(-.16,.28)],GOLD);f.turn([(-.2,.12),(.4,.17),(1.28,.015)],CORE,n=6)
 f.hoop(1.32,1.42,.2,.32,ALU,n=24)
 for s in f.pair():f.pipe([(-1.9,.3,.2),(-1.2,.66,.3),(-.6,.6,.34),(-.2,.5,.4)],.05,BRASS);f.lamp(-1.1,.0,.66,.07,GLOW)
# ------------------------------------------------------------------ drives
def cradle(f,x0,x1,w=.5,z=-.95):
 for s in f.pair():f.blade([(x0-.15,w,z),(x1+.15,w,z)],.13,.1,IRON)
 for x in (x0,x1):
  f.box(x,0,z,.14,w*2,.08,STEEL)
  for s in f.pair():f.blade([(x,w,z),(x,w*.72,z+.34)],.1,.08,IRON,up=V(1,0,0))
@part('g1010',paint=(0.108,0.1008,0.0828,0,.25,.5,.5,.6),**tint(AMBER))
def _(f):
 # One small bell, a pump and a tank.
 cradle(f,-.4,.75,.42);f.nozzle(-.55,0,0,.46,.85);f.turn([(.25,.3),(.3,.44),(.95,.44),(1.1,.32),(1.25,.1)],PAINT,n=12)
 f.box(.55,0,.5,.5,.34,.2,IRON);f.rod(.35,.75,0,.66,.11,STEEL);f.pipe([(.8,0,.6),(1.2,0,.52),(1.24,0,.1)],.06,BRASS)
 for s in f.pair():f.pipe([(-.2,.36,.2),(.3,.56,.22),(.8,.5,.05)],.05,ALU)
@part('g2010',paint=(0.072,0.0828,0.0936,0,.35,.45,.5,.5),**tint(AMBER))
def _(f):
 # Two bells under one manifold.
 cradle(f,-.3,.7,.62)
 for s in f.pair():f.nozzle(-.6,.48,-.08,.4,.95);f.pipe([(.2,.48,.3),(.45,.3,.55),(.7,.1,.6)],.07,BRASS);f.turn([(.3,.3),(.34,.36),(.9,.36),(1.15,.14)],PAINT,.48,-.08,12)
 f.turn([(-.25,.12),(-.18,.26),(.95,.26),(1.05,.12)],IRON,0,.52,14);[f.hoop(x,x+.05,.2,.3,ALU,0,.52,18) for x in (-.05,.35,.75)];f.lamp(.2,0,.82,.05,GLOW)
@part('g3210',paint=(0.1224,0.0828,0.036,0,.3,.42,.5,.45),**tint(SUN))
def _(f):
 # Ring turbine: wide duct with a bladed wheel.
 cradle(f,-.35,.4,.62,-1.18);f.hoop(-.62,-.5,.8,1.0,ALU,n=40);f.hoop(-.52,.4,.86,1.06,PAINT,n=40);f.hoop(.38,.5,.78,1.0,STEEL,n=40)
 f.hoop(-.4,-.3,.62,.88,GLOW,n=40)
 for i in f.ring(18):
  with f.at(-.18,0,.55,rz=.6):f.box(0,0,0,.05,.2,.62,STEEL,.012,ALU)
 for i in f.ring(12,start=.1):f.box(-.05,0,1.09,.62,.16,.09,IRON if i%3 else STEEL,.02)
 f.turn([(-.75,.05),(-.55,.18),(-.3,.27),(.2,.3),(.6,.22),(.85,.08)],IRON,n=20);f.turn([(-.8,.03),(-.74,.09)],CORE,n=12);f.hoop(-.12,-.05,.2,.31,GOLD)
 for i in f.ring(3,start=.5):f.pipe([(.55,0,.24),(.75,0,.6),(.45,0,.98)],.06,BRASS)
@part('g3310',paint=(0.0612,0.0612,0.0648,0,.5,.42,.45,.4),**tint(SUN))
def _(f):
 # Three bells in a truss.
 cradle(f,-.2,.75,.6,-1.0)
 for i in f.ring(3,start=0):f.nozzle(-.7,0,.52,.37,.95,PAINT);f.pipe([(.25,0,.55),(.7,0,.4),(1.0,0,.12)],.075,BRASS);f.blade([(.05,0,.98),(.7,0,.86),(1.05,0,.35)],.14,.1,GOLD)
 f.turn([(-.2,.12),(-.1,.2),(.6,.2),(.95,.3),(1.2,.26),(1.3,.12)],IRON,n=12)
 for x in (-.1,.45):
  for i in f.ring(3,start=pi/3):f.box(x,0,.42,.12,.9,.07,STEEL)
@part('g6900',paint=(0.0288,0.036,0.0468,0,.5,.36,.4,.3),**tint(CYAN,2.1))
def _(f):
 # Ion drive: coils around a bare light column.
 cradle(f,-.8,.95,.46,-.92);f.rod(-1.25,1.0,0,0,.14,CORE);f.rod(-1.15,.95,0,0,.2,GLOW,n=16)
 for i in range(7):x=-.98+i*.3;f.hoop(x,x+.13,.3,.52+.05*(i%2),GOLD if i%2 else BRASS,n=32);f.hoop(x+.03,x+.1,.5,.6,STEEL,n=32) if i%2 else 0
 for i in f.ring(4,start=pi/4):f.blade([(-1.35,0,.62),(-.9,0,.68),(.8,0,.68),(1.15,0,.52)],[.1,.16,.16,.12],.1,PAINT)
 f.hoop(-1.42,-1.24,.36,.72,IRON,n=32);f.hoop(-1.47,-1.4,.42,.62,ALU,n=32);f.turn([(.95,.62),(1.0,.68),(1.3,.6),(1.5,.36),(1.62,.2)],IRON,n=16)
 for i in f.ring(8):f.box(1.18,0,.64,.24,.08,.07,STEEL)
@part('engine',paint=(0.054,0.0576,0.07056,0,.45,.4,.45,.3),**tint(ICE,2.3,.8))
def _(f):
 # Vector drive: large bell between four moving vanes, four small jets.
 cradle(f,-.1,1.0,.6,-1.12);f.nozzle(-.8,0,0,.66,1.3,PAINT,petals=20)
 for i in f.ring(4,start=pi/4):
  f.blade([(.95,0,.55),(.45,0,.92),(-.4,0,1.04),(-1.2,0,.98),(-1.85,0,.72)],[.3,.38,.42,.36,.14],[.12,.14,.12,.09,.05],PAINT,edge=ALU);f.box(-.65,0,1.09,.8,.16,.05,GOLD);f.rod(-.35,.5,0,.8,.055,RIM);f.rod(.1,.62,0,.8,.09,STEEL)
 for i in f.ring(4):f.nozzle(-.25,0,.86,.17,.6,STEEL,petals=8);f.pipe([(.35,0,.86),(.75,0,.8),(1.0,0,.5)],.06,BRASS)
 f.segments([(.55,.62,.6,0),(1.2,.66,.62,0),(1.6,.42,.4,0)],[IRON,PAINT],n=3,face=[(cos(a*pi/4+pi/8),sin(a*pi/4+pi/8)) for a in range(8)]);f.turn([(1.6,.3),(1.75,.3),(1.8,.2)],ALU)
# ------------------------------------------------------------------ drones
@part('flax',paint=(0.1224,0.1224,0.1296,0,.4,.42,.45,.35),**tint(CYAN,2))
def _(f):
 # Hunter's eye between two crescent blades.
 f.turn([(-.7,.12),(-.55,.3),(-.1,.42),(.3,.4),(.55,.28)],IRON,n=12);f.turn([(.5,.27),(.62,.25),(.72,.16),(.76,.05)],GLOW,n=20);f.hoop(.42,.56,.24,.36,ALU,n=24)
 f.box(-.15,0,.42,.6,.24,.12,PAINT);f.pipe([(-.4,0,.44),(-.7,0,.8),(-1.2,0,1.0)],.022,ALU)
 for s in f.pair():
  f.blade([(1.35,.62,-.05),(1.0,.98,.02),(.4,1.18,.06),(-.3,1.14,.06),(-.95,.86,.02),(-1.4,.45,-.05)],[.05,.2,.32,.34,.22,.05],[.03,.08,.12,.12,.08,.03],PAINT,edge=ALU)
  f.blade([(.75,1.06,.12),(.1,1.17,.15),(-.55,1.02,.12)],[.06,.12,.06],.05,STEEL)
  for x in (.25,-.2):f.pipe([(x,.3,.05),(x-.02,.7,.14),(x,1.05,.06)],.05,STEEL)
  f.nozzle(-.6,.3,-.05,.13,.4,STEEL,petals=8);f.barrel(.4,1.6,.46,-.14,.045)
@part('iris',paint=(0.1224,0.0828,0.0252,0,.35,.4,.5,.45),**tint(SUN,2))
def _(f):
 # Aperture of eight overlapping blades around a lens.
 with f.at(ry=-pi/2+.0):pass
 f.hoop(-.16,-.04,.98,1.12,STEEL,n=48) if False else None
 with f.at(ry=-pi/2):
  f.turn([(-.42,.2),(-.34,.5),(-.12,.62),(.1,.56)],IRON,n=24);f.hoop(.04,.16,.32,.5,ALU,n=32);f.turn([(.02,.34),(.14,.3),(.24,.18),(.28,.04)],GLOW,n=24)
  for i in f.ring(8):
   with f.at(.02,0,0,rx=.25):f.blade([(.1,-.1,.5),(.07,.14,.82),(.0,.5,1.12),(-.1,.98,1.22),(-.2,1.3,1.05)],[.1,.09,.08,.06,.03],[.34,.46,.42,.28,.05],PAINT if i%2 else IRON,up=V(1,0,0),edge=ALU)
  for i in f.ring(4,start=.2):f.nozzle(-.42,0,.42,.12,.3,STEEL,petals=8)
 for i in f.ring(3,axis='z',start=.4):f.barrel(1.1,1.75,0,.0,.04);f.box(1.05,0,0,.26,.16,.13,STEEL)
