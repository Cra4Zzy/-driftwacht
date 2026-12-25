"""Shields, ammunition, rockets, robots, extras and boosters."""
from teile1 import part,tint,ALL,AMBER,GREEN,RED,ICE,CYAN,VIOLET,SUN
from form import *
up=pi/2
def base(f,z=-1.0,r=.72,n=8,m=IRON):
 with f.at(0,0,z,ry=-pi/2,rz=0):f.turn([(0,r),(.05,r+.06),(.13,r+.06),(.18,r*.92),(.3,r*.74),(.34,r*.62)],m,n=n,phase=pi/n)
 for i in f.ring(n,axis='z',start=pi/n):f.box(r*.86,0,z+.17,.16,.18,.1,STEEL,.02,ALU);f.box(r*.98,0,z+.09,.05,.2,.07,HAZARD if i%4==0 else COAL,.01,STEEL)
 with f.at(0,0,z,ry=-pi/2):f.crust(.20,.36,r*.66,14,1,.09,7,glow=.12)
def stand(f,z=0):
 """Turns the x axis upright: lathe parts stand."""
 return f.at(0,0,z,ry=-pi/2)
# ------------------------------------------------------------------ shields
@part('a01',paint=(.10,.11,.10,0,.35,.45,.4,.45),**tint(GREEN))
def _(f):
 # Dish on a short mast.
 base(f,-1.0,.6)
 with stand(f):f.turn([(-.7,.2),(-.55,.24),(-.35,.16),(-.1,.16)],STEEL)
 with f.at(0,0,.12,ry=-1.05):
  f.turn([(-.18,.16),(-.12,.36),(.02,.68),(.22,.95),(.27,.95),(.1,.66),(-.02,.34),(-.05,.12)],PAINT,closed=True,n=40);f.hoop(.2,.3,.9,1.0,ALU,n=48)
  for i in f.ring(12):f.blade([(-.13,0,.4),(.03,0,.72),(.22,0,.98)],.05,.06,STEEL)
  f.rod(-.05,.55,0,0,.05,ALU);f.turn([(.5,.05),(.58,.14),(.7,.14),(.8,.02)],CORE,n=16);f.hoop(.2,.24,.3,.36,GLOW)
  for i in f.ring(3):f.pipe([(.2,0,.88),(.5,0,.4),(.58,0,.12)],.025,STEEL)
 for s in f.pair():f.pipe([(-.5,.2,-.8),(-.5,.3,-.3),(-.2,.16,.0)],.05,BRASS)
 with stand(f):f.crust(-.66,-.18,.22,8,3,.08,2);f.coil(-.2,.0,.18,.02,BRASS,3)
 with f.at(0,0,.12,ry=-1.05):
  for i in f.ring(12,start=pi/12):f.box(.26,0,.965,.1,.16,.05,(IRON,HAZARD,CIRCUIT)[i%3],.012,ALU);f.box(.02,0,.70,.03,.12,.12,CIRCUIT,.006,STEEL)
  f.band(-.12,.38,.08,IRON,10);f.crust(-.42,-.14,.18,8,2,.08,3)
 for s in f.pair():f.hose([(-.42,.34,-.78),(-.62,.36,-.35),(-.34,.2,.02)],.05,COAL);f.cables([(-.5,.1,-.7),(-.6,.14,-.3),(-.28,.08,.08)],.018,4,.04)
@part('a02',paint=(.07,.09,.115,0,.45,.4,.4,.4),**tint(CYAN))
def _(f):
 # Two coil columns with a light bridge.
 f.plate([(-.55,-1.0),(.55,-1.0),(.75,-.7),(.75,.7),(.55,1.0),(-.55,1.0),(-.75,.7),(-.75,-.7)],-1.0,.2,IRON,.05)
 for s in f.pair():
  with f.at(0,.62,0,ry=-pi/2):
   f.turn([(-.8,.4),(-.7,.44),(-.55,.36)],STEEL);f.rod(-.6,.6,0,0,.17,GLOW)
   for i in range(6):f.hoop(-.52+i*.18,-.42+i*.18,.2,.36,BRASS if i%2 else GOLD)
   f.turn([(.52,.3),(.6,.4),(.72,.4),(.9,.18),(.96,.08)],PAINT,n=16)
   for i in f.ring(4,start=pi/4):f.blade([(-.72,0,.42),(.62,0,.42)],.08,.06,STEEL)
 f.pipe([(0,-.5,.9),(0,-.25,1.12),(0,.25,1.12),(0,.5,.9)],.07,IRON);f.pipe([(0,-.42,-.35),(0,0,-.2),(0,.42,-.35)],.05,CORE);f.box(0,0,-.72,.6,.42,.3,PAINT);f.box(.31,0,-.7,.03,.26,.1,GLOW,.01,GLOW)
 for y in (-.2,0,.2):f.rod(-.45,-.3,y,-.68,.06,ALU)
 for s in f.pair():
  with f.at(0,.62,0,ry=-pi/2):f.crust(.54,.70,.38,12,1,.06,1,glow=.15);f.band(-.62,.40,.09,IRON,10);f.band(.50,.34,.07,IRON,10);f.turn([(.94,.08),(1.02,.08),(1.04,.03)],GLOW,n=16)
  f.hose([(.42,.62,-.62),(.56,.40,-.3),(.42,.12,-.55)],.05,COAL);f.hose([(-.42,.62,-.62),(-.56,.40,-.2),(-.3,.1,-.55)],.05,COAL);f.box(.62,.0,-.79,.12,.5,.04,HAZARD,.01);f.box(-.1,.62,-.77,.95,.80,.04,MESH,.01,STEEL)
 f.box(.30,0,-.86,.2,.36,.06,CIRCUIT,.01,ALU);f.cables([(0,-.4,.84),(.1,-.2,1.0),(.1,.2,1.0),(0,.4,.84)],.018,5,.05)
@part('a03',paint=(.16,.105,.04,0,.45,.36,.4,.35),**tint(SUN,2))
def _(f):
 # Stacked discs, light between the plates.
 base(f,-1.1,.78,10)
 with stand(f):
  f.rod(-.85,.75,0,0,.42,GLOW)
  for i,r in enumerate((.86,.8,.72,.62,.5)):
   x=-.72+i*.31;f.turn([(x,r*.7),(x+.04,r),(x+.13,r),(x+.19,r*.74)],PAINT if i%2==0 else IRON,n=40);f.hoop(x+.05,x+.12,r-.02,r+.035,ALU,n=48)
  f.turn([(.75,.34),(.85,.3),(1.0,.12),(1.15,.05)],STEEL)
  for i in f.ring(3,start=.2):f.blade([(-.85,0,.92),(-.2,0,.9),(.4,0,.7),(.85,0,.34)],[.16,.14,.12,.08],.08,IRON)
 with stand(f):
  for i,r in enumerate((.86,.8,.72,.62,.5)):x=-.72+i*.31;f.crust(x+.17,x+.27,r*.62,16,1,.07,i,glow=.0)
  for i in f.ring(3,start=.2+pi/3):f.hose([(-.8,0,.84),(-.1,.06,.90),(.5,0,.60),(.78,0,.30)],.04,COAL)
  for i in f.ring(3,start=.2):f.box(-.5,0,1.0,.4,.09,.05,CIRCUIT,.01,ALU);f.box(.05,0,.92,.3,.08,.05,HAZARD,.01,ALU)
  f.band(.80,.33,.08,IRON,10);f.turn([(1.1,.09),(1.2,.07),(1.24,.02)],GLOW,n=16)
@part('b01',paint=(.05,.045,.07,0,.55,.36,.35,.35),**tint(VIOLET,2))
def _(f):
 # Standing ring with a floating crystal.
 base(f,-1.18,.55,6)
 path=[(0,cos(a),sin(a)) for a in np.linspace(-1.25,pi+1.25,15)];f.scales(path,[.22]*15,[.3]*15,[PAINT,PAINT,IRON],16,up=V(1,0,0),edge=STEEL)
 f.pipe([(.17,.84*cos(a),.84*sin(a)) for a in np.linspace(-1.2,pi+1.2,24)],.03,GOLD)
 with stand(f):
  f.turn([(-.62,.01),(-.1,.3),(.05,.3),(.68,.01)],GLOW,n=6);f.turn([(-.4,.01),(0,.14),(.45,.01)],CORE,n=6)
 for a in (-.2,pi/2,pi+.2):f.pipe([(0,.86*cos(a),.86*sin(a)),(0,.5*cos(a),.5*sin(a))],.05,ALU,r2=.012)
 for s in f.pair():f.pipe([(0,.34,-1.0),(.18,.5,-.85),(.1,.6,-.66)],.05,BRASS)
 for i,a in enumerate(np.linspace(-1.0,pi+1.0,9)):
  with f.at(0,cos(a),sin(a),rx=a-pi/2):f.box(0,0,.18,.2,.16,.08,(IRON,CIRCUIT,HAZARD)[i%3],.015,ALU);f.box(.17,0,.0,.05,.18,.14,CIRCUIT if i%2 else STEEL,.01,ALU)
 for s in f.pair():f.hose([(-.1,.42,-1.0),(-.28,.86,-.86),(-.2,1.16,-.3)],.05,COAL);f.cables([(.1,.3,-.95),(.26,.6,-.85),(.2,.85,-.5)],.018,4,.04)
 with stand(f):f.crust(-.98,-.74,.16,8,1,.08,3,glow=.2)
@part('shield',paint=(.055,.06,.075,0,.55,.34,.4,.3),**tint(ICE,2.2,.75))
def _(f):
 # Caged star: two crossing rings and four claws.
 base(f,-1.25,.8,8)
 with stand(f):f.turn([(-.34,.12),(-.24,.27),(0,.36),(.24,.27),(.34,.12)],CORE,n=10)
 with stand(f):f.turn([(-.5,.14),(-.33,.36),(0,.5),(.33,.36),(.5,.14)],GLOW,n=8)
 for t in (.42,-.42):
  with f.at(rx=t,rz=.3+t):f.scales([(.92*cos(a),.92*sin(a),0) for a in np.linspace(0,2*pi,17)],.1,.17,[PAINT,IRON],20,edge=ALU)
 for i in f.ring(4,axis='z',start=pi/4):f.blade([(.55,0,-1.0),(.98,0,-.72),(1.14,0,-.15),(1.0,0,.42),(.66,0,.8)],[.26,.26,.22,.16,.05],[.16,.16,.13,.1,.04],PAINT,edge=ALU);f.box(1.1,0,-.45,.12,.1,.34,GOLD,.02)
 for i in f.ring(4,axis='z',start=pi/4):f.hose([(.62,.12,-1.0),(1.0,.14,-.62),(1.06,.12,-.1)],.045,COAL);f.box(1.215,0,-.2,.05,.13,.4,CIRCUIT,.01,ALU);f.box(1.13,0,.22,.1,.24,.1,STEEL,.02,ALU);f.box(.66,0,.80,.07,.07,.07,GLOW,.01,GLOW)
 for i in f.ring(4,axis='z'):f.pipe([(.5,0,-1.0),(.42,0,-.7),(.12,0,-.45)],.045,BRASS);f.box(.62,0,-.97,.26,.2,.12,IRON,.03,ALU)
# ------------------------------------------------------------------ ammunition
def _(f):
 # Belt of slim cells.
 for i in range(7):
  y=-.96+i*.32;z=.16*sin(i*.9)
  f.turn([(-.95,.1),(-.92,.14),(-.5,.14),(-.47,.12),(-.44,.14),(.35,.14),(.4,.115)],BRASS if i%2 else GOLD,y,z,20);f.rod(.38,.62,y,z,.1,GLOW);f.turn([(.6,.115),(.66,.13),(.8,.13),(1.0,.05)],ALU,y,z,20)
  for x in (-.68,.12):f.hoop(x-.09,x+.09,.13,.175,IRON,y,z,16)
  if i<6:
   z2=.16*sin((i+1)*.9)
   for x in (-.68,.12):f.blade([(x,y+.1,z-.1),(x,y+.22,z2-.1)],.12,.06,STEEL)
def _(f):
 # Hexagonal battery with a carrying frame.
 with stand(f):
  f.turn([(-.95,.62),(-.88,.72),(-.62,.72),(-.56,.62)],IRON,n=6);f.rod(-.6,.55,0,0,.5,GLOW,n=6);f.turn([(.5,.62),(.56,.72),(.78,.72),(.92,.5)],IRON,n=6);f.hoop(-.06,.08,.5,.66,STEEL,n=6)
  for i in f.ring(6):f.box(-.03,0,.63,1.2,.16,.12,PAINT,.03,ALU)
  for i in f.ring(6,start=pi/6):f.box(-.3,0,.56,.34,.34,.06,COAL,.02);f.box(.27,0,.56,.34,.34,.06,COAL,.02)
  f.turn([(.9,.3),(1.0,.3),(1.04,.22)],BRASS,n=20)
 for s in f.pair():f.pipe([(0,.62,.72),(0,.66,1.12),(0,.3,1.24),(0,-.02,1.24)],.055,ALU)
def _(f):
 # Single large plasma shell in a lifting cradle.
 f.turn([(-1.35,.2),(-1.28,.38),(-.95,.5),(-.85,.5)],PAINT,n=36);f.rod(-.9,.5,0,0,.36,GLOW,n=36);f.rod(-.9,.5,0,0,.2,CORE)
 for x in (-.88,-.52,-.16,.2,.5):f.hoop(x,x+.12,.37,.54,IRON,n=36);f.hoop(x+.03,x+.09,.52,.575,ALU,n=36)
 for i in f.ring(6):f.blade([(-.85,0,.46),(.58,0,.46)],.09,.08,STEEL)
 f.turn([(.6,.5),(.75,.48),(1.1,.3),(1.38,.08),(1.4,.02)],PAINT,n=36);f.hoop(.82,.88,.4,.47,GOLD,n=36)
 for x in (-.55,.25):f.blade([(x,-.75,-.72),(x,-.55,-.45),(x,0,-.6),(x,.55,-.45),(x,.75,-.72)],.14,.1,IRON,up=V(1,0,0))
 for s in f.pair():f.blade([(-.95,.75,-.78),(.65,.75,-.78)],.14,.1,IRON)
def _(f):
 # Siphon: crystal shard between two forks.
 f.segments([(-1.35,.26,.2,0),(-1.1,.44,.32,0),(-.6,.44,.32,0),(-.4,.3,.24,0)],[PAINT,IRON],n=3);[f.hoop(-1.12+i*.14,-1.07+i*.14,.3,.5,STEEL,n=10) for i in range(4)]
 with f.at(rx=.4):f.turn([(-.4,.08),(-.1,.24),(.35,.28),(1.05,.02)],GLOW,n=5);f.turn([(-.3,.04),(.2,.13),(.95,.01)],CORE,n=5)
 with f.at(-.1,.0,.0,rz=.45,rx=.9):f.turn([(0,.03),(.2,.13),(.62,.01)],GLOW,n=5)
 for s in f.pair():f.blade([(-.7,.36,0),(-.2,.62,.02),(.4,.66,.02),(.95,.5,0),(1.35,.26,0)],[.16,.2,.18,.13,.04],[.34,.4,.34,.24,.06],PAINT,edge=ALU);f.box(.1,.55,.0,.3,.1,.14,GOLD);f.pipe([(-.9,.4,.25),(-.3,.55,.35),(.3,.6,.28)],.035,BRASS)
# ------------------------------------------------------------------ rockets
def fins(f,n,x0,x1,r,h,sweep,m,start=0,t=.035):
 for i in f.ring(n,start=start):
  with f.at(rx=pi/2):f.plate([(x0,r),(x1,r),(x1-sweep-.12,r+h),(x0-.05,r+h)],-t/2,t,m,.012,ALU)
@part('r310',paint=(.30,.30,.30,0,.2,.4,0,.45),mark=(.30,.02,.012,0,.2,.35,0,.4),**tint(AMBER))
def _(f):
 # Slim standard rocket.
 f.turn([(-1.7,.1),(-1.66,.14),(-1.5,.15)],STEEL);f.turn([(-1.72,.08),(-1.69,.08)],CORE);f.turn([(-1.5,.15),(-1.46,.17),(.7,.17)],PAINT);f.hoop(-.95,-.89,.15,.185,STEEL);f.hoop(.0,.05,.15,.18,STEEL);f.hoop(.68,.76,.15,.185,ALU)
 f.turn([(.76,.17),(1.1,.15),(1.45,.08),(1.62,.015)],MARK);f.turn([(.3,.172),(.31,.176),(.5,.176),(.51,.172)],MARK)
 fins(f,4,-1.6,-1.0,.16,.36,.3,MARK,pi/4);fins(f,4,.12,.4,.16,.16,.12,STEEL,pi/4);f.box(-.45,0,.18,.6,.07,.05,IRON)
@part('plt26',paint=(.135,.13,.075,0,.2,.5,.4,.5),mark=(.42,.24,.03,0,.2,.4,0,.5),**tint(SUN))
def _(f):
 # Heavy bunker breaker with grid fins.
 f.turn([(-1.45,.26),(-1.4,.32),(-1.2,.34)],STEEL);f.hoop(-1.52,-1.42,.2,.3,BRASS);f.turn([(-1.47,.2),(-1.42,.2)],CORE);f.turn([(-1.2,.34),(-1.15,.38),(.55,.38)],PAINT,n=40)
 for x in (-1.12,-.35,.5):f.hoop(x,x+.1,.35,.42,IRON,n=40)
 f.turn([(.6,.38),(.75,.36),(.98,.24),(1.05,.12),(1.45,.09),(1.5,.03)],MARK,n=40);f.hoop(.98,1.04,.1,.2,ALU)
 for i in f.ring(4,start=pi/4):
  for x in (-1.12,-.98,-.84):f.box(x,0,.62,.03,.36,.44,STEEL,.006)
  for y in (-.16,0,.16):f.box(-.98,y,.62,.32,.025,.44,STEEL,.006)
  f.box(-.98,0,.84,.36,.4,.03,IRON,.008)
 for i in f.ring(4):f.box(-.38,0,.4,.6,.12,.08,IRON);f.pipe([(-1.0,.12,.36),(-.4,.2,.38),(.3,.12,.39)],.025,BRASS)
@part('plt21',paint=(.045,.065,.115,0,.4,.36,.4,.4),mark=(.33,.34,.36,0,.3,.4,0,.3),**tint(ICE,2.2,.8))
def _(f):
 # Two stage hunter with strap-on motors and a seeker eye.
 f.nozzle(-1.6,0,0,.2,.35,STEEL,petals=8);f.turn([(-1.3,.2),(-1.25,.23),(-.1,.23),(.02,.17)],MARK);f.turn([(.02,.17),(.08,.17),(.9,.17),(1.35,.12),(1.62,.06)],PAINT);f.turn([(1.6,.06),(1.68,.05),(1.72,.01)],CORE)
 for x in (-1.2,-.55,-.05,.5):f.hoop(x,x+.05,.15,.25 if x<0 else .195,ALU if x<0 else GOLD)
 for i in f.ring(4,start=pi/4):
  f.turn([(-1.55,.05),(-1.5,.1),(-.55,.1),(-.3,.02)],PAINT,0,.35,16);f.turn([(-1.6,.06),(-1.54,.06)],GLOW,0,.35);f.hoop(-1.36,-1.3,.09,.125,STEEL,0,.35)
 fins(f,4,-1.2,-.55,.22,.52,.42,MARK,0);fins(f,4,.35,.95,.16,.3,.4,STEEL,0)
# ------------------------------------------------------------------ robots
def arm(f,pts,r=.06):
 f.pipe(pts,r,STEEL,n=10) if False else None
 for a,b in zip(pts,pts[1:]):f.pipe([a,b],r,IRON,r2=r*.8);f.pipe([(a[0],a[1],a[2]+r*1.2),(b[0],b[1],b[2]+r*1.2)],r*.35,ALU)
 for p in pts[1:-1]:
  with f.at(*p,rz=pi/2):f.turn([(-r*1.5,r*1.2),(-r*1.2,r*1.7),(r*1.2,r*1.7),(r*1.5,r*1.2)],STEEL,n=16)
@part('repair',paint=(.13,.135,.12,0,.3,.45,.4,.5),**tint(GREEN))
def _(f):
 # Beetle on four legs with a welding arm.
 f.segments([(-.75,.3,.14,.1),(-.45,.5,.26,.1),(.3,.46,.25,.1),(.7,.24,.12,.05)],[PAINT,IRON,PAINT],n=3);f.box(-.3,0,.42,.4,.34,.12,IRON);f.box(.62,0,.14,.12,.24,.09,GLOW,.02,STEEL)
 for s in f.pair():
  for x,e in ((.4,.7),(-.45,-.75)):arm(f,[(x,.4,.05),(x+e*.3,.85,.35),(x+e*.7,1.1,-.55)],.06);f.box(x+e*.7,1.1,-.58,.2,.16,.08,STEEL)
 arm(f,[(-.3,0,.45),(-.5,0,1.0),(.25,0,1.3),(.95,0,.85)],.065);f.turn([(0,.07),(.12,.1),(.2,.03)],CORE) if False else None
 with f.at(.95,0,.85,ry=.7):f.rod(-.05,.2,0,0,.08,STEEL);f.turn([(.2,.05),(.3,.055),(.42,.01)],CORE,n=12)
 f.pipe([(-.6,.1,.3),(-.75,.12,.85),(-.45,.08,1.08)],.03,BRASS)
@part('rep2',paint=(.20,.115,.02,0,.25,.45,.4,.6),**tint(AMBER))
def _(f):
 # Tracked workshop with crane and gripper.
 for s in f.pair():
  f.scales([(.75,.62,-.5),(.98,.62,-.72),(.75,.62,-.94),(-.75,.62,-.94),(-.98,.62,-.72),(-.75,.62,-.5),(0,.62,-.48),(.72,.62,-.5)],.32,.09,[IRON],22,up=V(0,1,0)) if False else None
  P=[(.7+.24*sin(a),.62,-.72+.24*cos(a)) for a in np.linspace(0,pi,6)]+[(-.7-.24*sin(a),.62,-.72-.24*cos(a)) for a in np.linspace(0,pi,6)]
  n=len(P);Z=np.array(P+[P[0]]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Z,axis=0),axis=1))]
  for t in np.arange(26)/26*L[-1]:
   p=[np.interp(t,L,Z[:,j]) for j in range(3)];q=[np.interp((t+.02)%L[-1],L,Z[:,j]) for j in range(3)]
   with f.at(*p,ry=-atan2(q[2]-p[2],q[0]-p[0])):f.box(0,0,0,.13,.36,.07,IRON if True else STEEL,.015,STEEL)
  for x in (-.68,-.23,.23,.68):
   with f.at(x,.62,-.72,rz=pi/2):f.turn([(-.15,.12),(-.13,.17),(.13,.17),(.15,.12),(.2,.06)],STEEL,n=18)
 f.segments([(-.95,.42,.2,-.35),(-.8,.5,.3,-.35),(.6,.5,.3,-.35),(.9,.36,.18,-.42)],[PAINT,PAINT,IRON],n=3);f.box(.3,0,.02,.5,.6,.22,GLASS,.05,PAINT);f.box(-.5,0,.0,.5,.62,.16,IRON)
 arm(f,[(-.5,.0,.05),(-.75,0,.75),(.15,0,1.15),(.95,0,.7)],.085);
 for s in f.pair():f.blade([(.92,.05,.72),(1.12,.2,.55),(1.15,.06,.32)],.07,.09,ALU);arm(f,[(.45,.5,-.2),(.95,.68,.0),(1.3,.4,-.3)],.05);f.lamp(.62,.3,.0,.05)
 f.turn([(0,0.01),(.01,.02)],COAL)
@part('rep3',paint=(.32,.33,.35,0,.3,.32,.4,.25),**tint(CYAN,2.1))
def _(f):
 # Hovering sphere with a ring and four folding arms.
 with stand(f):
  f.turn([(-.55,.1),(-.46,.32),(-.2,.52),(-.05,.56)],IRON,n=40);f.rod(-.05,.05,0,0,.53,GLOW,n=40);f.turn([(.05,.56),(.2,.52),(.42,.34),(.52,.16)],PAINT,n=40);f.turn([(.5,.18),(.62,.14),(.66,.08)],STEEL);f.turn([(-.72,.06),(-.6,.2),(-.52,.24)],CORE)
  f.hoop(-.07,.07,.78,.9,PAINT,n=48);f.hoop(-.03,.03,.9,.94,GOLD,n=48)
 for i in f.ring(4,axis='z',start=pi/4):f.box(.68,0,0,.28,.1,.08,STEEL);arm(f,[(.88,0,.02),(1.25,0,.38),(1.45,0,-.25),(1.12,0,-.72)],.05);f.turn([(0,.001),(.001,.002)],COAL)
 for i in f.ring(4,axis='z',start=pi/4):
  for s in f.pair():f.blade([(1.12,.03,-.72),(1.02,.1,-.86),(.93,.03,-.98)],.045,.05,ALU)
 with f.at(.45,0,.12,ry=-.25):f.turn([(0,.17),(.1,.17),(.13,.12)],COAL);f.turn([(.1,.12),(.16,.09),(.18,.02)],CORE,n=20)
# ------------------------------------------------------------------ extras
@part('rok',paint=(.05,.06,.05,0,.3,.45,.3,.4),**tint(RED))
def _(f):
 # Targeting computer: stacked boards, cooler, three launch keys.
 f.plate([(-1.05,-.75),(.85,-.75),(1.05,-.5),(1.05,.5),(.85,.75),(-1.05,.75)],-.6,.2,IRON,.05)
 for i in range(3):f.plate([(-.9,-.62),(.8,-.62),(.8,.62),(-.9,.62)],-.32+i*.24,.05,PAINT,.012,GOLD);[f.rod(0,.0001,0,0,.0001,COAL,n=3) for _ in ()]
 for s in f.pair():
  for x in (-.8,.7):
   with f.at(x,.54,-.45,ry=-pi/2):f.rod(0,.8,0,0,.05,ALU)
 r=f.r
 for i in range(3):
  for k in range(9):x,y=r.uniform(-.75,.6),r.choice((-.52,.52))*r.uniform(.75,1);f.box(x,y,-.23+i*.24,r.uniform(.08,.2),r.uniform(.06,.12),.09,r.choice((COAL,STEEL,BRASS)),.01)
 for i in range(9):f.box(-.82+i*.1,0,.42,.04,.7,.34,ALU if i%2 else STEEL,.01)
 for i,y in enumerate((-.4,0,.4)):
  f.box(.48,y,.3,.46,.32,.14,IRON,.03,STEEL)
  with f.at(.5,y,.42,ry=-pi/2):f.turn([(0,.13),(.05,.13),(.09,.1)],GLOW,n=24)
 for s in f.pair():f.pipe([(-.95,.4,-.4),(-1.2,.4,-.2),(-1.15,.35,.2),(-.85,.3,.3)],.05,BRASS)
@part('tarn',paint=(.045,.04,.06,0,.6,.32,.4,.3),**tint(VIOLET,2))
def _(f):
 # Folded light: prism held by three swept fins.
 base(f,-1.15,.6,6)
 with stand(f):f.turn([(-.55,.02),(-.4,.42),(.45,.42),(.62,.02)],GLASS,n=3);f.rod(-.42,.46,0,0,.12,CORE,n=3);f.hoop(-.46,-.36,.3,.5,GOLD,n=3);f.hoop(.4,.5,.3,.5,GOLD,n=3)
 for i in f.ring(3,axis='z',start=pi/3):f.blade([(.4,0,-.98),(.86,.05,-.6),(.98,.12,0),(.82,.22,.6),(.4,.3,1.1)],[.3,.36,.34,.24,.04],[.1,.1,.09,.07,.03],PAINT,edge=ALU);f.box(.92,.08,-.1,.03,.05,.7,GLOW,.01,GLOW)
# ------------------------------------------------------------------ boosters
@part('b-schaden',paint=(.12,.03,.022,0,.45,.38,.4,.4),**tint(RED,2.2))
def _(f):
 # Burning thorn between hooked blades.
 base(f,-1.15,.62,8)
 with stand(f):f.turn([(-.75,.05),(-.3,.36),(.1,.33),(1.05,.01)],GLOW,n=6);f.turn([(-.6,.04),(-.2,.2),(.9,.01)],CORE,n=6)
 for i in f.ring(4,axis='z',start=pi/4):f.blade([(.4,0,-1.0),(.92,0,-.62),(.86,0,.0),(.66,0,.42),(.86,0,.95)],[.24,.26,.2,.15,.03],[.2,.2,.14,.12,.03],PAINT,edge=STEEL);f.box(.98,0,-.5,.1,.1,.3,GOLD)
 for i in f.ring(4,axis='z'):f.blade([(.45,0,-.95),(.68,0,-.55),(.5,0,-.2)],[.12,.12,.03],.1,IRON)
@part('b-schild',paint=(.05,.075,.10,0,.5,.36,.4,.35),**tint(ICE,1.5,.7))
def _(f):
 # Domed core under ribs.
 base(f,-.95,.95,12)
 with stand(f):
  f.turn([(-.6,.9),(-.5,1.0),(-.36,1.0),(-.3,.92)],PAINT,n=48);f.turn([(-.3,.74),(.0,.7),(.28,.56),(.48,.34),(.56,.05)],GLOW,n=32);f.hoop(-.34,-.28,.76,.9,GOLD,n=48)
 for i in f.ring(8,axis='z'):f.blade([(.92,0,-.32),(.9,0,.05),(.7,0,.42),(.36,0,.68),(.08,0,.74)],.09,[.12,.12,.1,.1,.08],STEEL,edge=ALU)
 with stand(f):f.turn([(.66,.2),(.74,.2),(.86,.12),(.9,.03)],IRON,n=16)
 for i in f.ring(4,axis='z',start=pi/8):f.box(1.02,0,-.42,.12,.3,.26,IRON,.04,ALU);f.box(1.09,0,-.42,.02,.16,.08,CORE,.005,CORE)
@part('b-ep',paint=(.05,.085,.045,0,.4,.4,.4,.4),**tint(GREEN,1.9))
def _(f):
 # Double helix around a data column.
 base(f,-1.25,.6,6)
 with stand(f):
  f.rod(-.9,.85,0,0,.12,CORE)
  for p,m in ((0,ALU),(pi,GOLD)):f.pipe([(-.88+1.72*t,.42*cos(p+t*10),.42*sin(p+t*10)) for t in np.linspace(0,1,34)],.065,m,n=10)
  for i in range(12):
   a=(i+.5)/12*10;x=-.88+1.72*(i+.5)/12;f.pipe([(x,.4*cos(a),.4*sin(a)),(x,-.4*cos(a),-.4*sin(a))],.035,GLOW,n=8)
  f.turn([(.82,.62),(.9,.68),(1.05,.6),(1.22,.3),(1.28,.1)],PAINT,n=6)
 for i in f.ring(3,axis='z',start=pi/6):f.blade([(.6,0,-.95),(.74,0,0),(.6,0,.95)],.1,.1,IRON)
@part('b-ehre',paint=(.36,.21,.05,0,.85,.28,0,.15),**tint(SUN,2.1))
def _(f):
 # Order: star with a burning centre between two laurel arcs.
 base(f,-1.3,.55,8)
 with f.at(0,0,.12,ry=-pi/2,rz=0):
  pass
 with f.at(.0,0,.1,ry=pi/2,rx=0):
  star=lambda a,b:[((a if k%2==0 else b)*cos(k*pi/5+pi),(a if k%2==0 else b)*sin(k*pi/5+pi)) for k in range(10)]
  f.plate(star(.98,.42),-.1,.2,PAINT,.05,RIM,.09);f.plate(star(.66,.3),.1,.06,GOLD,.02,RIM);f.plate(star(.66,.3),-.16,.06,GOLD,.02,RIM)
 f.turn([(-.24,.05),(-.2,.17),(.2,.17),(.24,.05)],CORE,0,.1,24)
 for s in f.pair():
  for k in range(7):
   a=-1.0+k*.36;p=V(0,1.12*cos(a),.1+1.12*sin(a));t=V(0,-sin(a),cos(a));o=V(0,cos(a),sin(a))
   for q in (1,-1):f.blade([p,p+t*.2+q*o*.12,p+t*.38+q*o*.1],[.06,.15,.02],[.05,.05,.02],PAINT,up=V(1,0,0),edge=RIM)
  f.pipe([(0,1.12*cos(a),.1+1.12*sin(a)) for a in np.linspace(-1.35,1.25,12)],.035,STEEL)
 with stand(f):f.turn([(-1.0,.2),(-.8,.12),(-.6,.1)],STEEL)
# ------------------------------------------------------------------ ores
for _i,(_c,_n) in enumerate([((.55,.05,.02),5),((.05,.22,.62),6),((.62,.42,.02),7),((.62,.10,.34),5),((.04,.42,.20),6),((.70,.24,.02),8),((.30,.34,.42),6)]):
 def _make(f,n=_n,i=_i):
  # Raw crystal druse on a piece of rock.
  r=f.r;f.turn([(-.0,.01),(.001,.011)],COAL)
  with stand(f):f.turn([(-.8,.35),(-.72,.7),(-.5,.86),(-.36,.6),(-.3,.2)],IRON,n=9)
  for k in range(n+5):
   a=2*pi*k/(n+5)+r.uniform(-.2,.2);lean=0 if k==0 else r.uniform(.25,.95);l=r.uniform(.8,1.15)*(1.7 if k==0 else 1.35-lean*.6);w=r.uniform(.16,.27)*(1.35 if k==0 else 1)
   with f.at(.28*cos(a)*bool(k),.28*sin(a)*bool(k),-.55,rz=a):
    with f.at(ry=-pi/2+lean):f.turn([(0,w*.8),(.12,w),(l-.3,w*.92),(l,w*.05)],PAINT if k%3 else MARK,n=6,phase=r.uniform(0,1))
 part('erz-%d'%_i,paint=(*_c,0,.35,.12,0,.05),mark=(*[min(1,x*1.7+.04) for x in _c],0,.25,.10,0,0))(_make)
