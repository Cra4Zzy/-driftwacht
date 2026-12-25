"""Flyable hulls. One unit is one sixteenth of the K2 cell. Own designs."""
from teile1 import part,tint,ICE,CYAN,AMBER
from form import *
def spine(f,x0,x1,n,w,h,z):
 for i in range(n):x=x0+(x1-x0)*(i+.5)/n;f.box(x,0,z,(x1-x0)/n*.55,w,h,STEEL if i%2 else IRON,.02,ALU)
@part('phoenix',paint=(.095,.092,.072,0,.3,.5,.62,.75),mark=(.075,.030,.017,0,.25,.5,.6,.85),grain=1.6,**tint(AMBER,1.8))
def _(f):
 # Narrow work skiff: thin body, bare frame at the back, two outriggers.
 f.segments([(-.9,.2,.2,.05),(-.5,.36,.3,.05),(.7,.4,.32,.02),(1.5,.3,.24,-.03),(2.3,.12,.1,-.1)],[IRON,PAINT,PAINT,IRON,PAINT,MARK],n=6,lift=(0,.035),gap=.06)
 f.hull([(.55,.12,.05,.3),(.8,.24,.17,.3),(1.25,.2,.12,.22),(1.7,.06,.04,.12)],GLASS);f.blade([(.55,0,.42),(.85,0,.5),(1.3,0,.36),(1.75,0,.16)],.06,.05,STEEL)
 for x in (.8,1.1):f.blade([(x,-.27,.24),(x,0,.5-(x-.8)*.3),(x,.27,.24)],.05,.04,STEEL,up=V(1,0,0))
 f.nozzle(-2.15,0,.05,.38,.95,IRON,petals=12)
 for i in f.ring(4,start=pi/4):f.pipe([(-.55,0,.3),(-1.0,0,.46),(-1.5,0,.44),(-1.9,0,.36)],.04,ALU if i%2 else STEEL);f.box(-1.12,0,.47,.12,.1,.1,IRON)
 for s in f.pair():
  f.pipe([(.35,.36,.0),(.15,.95,.08),(-.15,1.5,.0)],.055,STEEL);f.pipe([(-.35,.34,.0),(-.4,.95,.06),(-.5,1.5,.0)],.055,STEEL);f.pipe([(.3,.36,.08),(-.1,.9,.16),(-.45,1.45,.06)],.025,BRASS)
  f.segments([(-1.5,.06,.08,0),(-1.2,.15,.14,0),(.3,.15,.14,0),(.95,.04,.05,-.02)],[IRON,PAINT if s>0 else MARK,IRON],y=1.6,n=4,lift=(0,.02),gap=.05)
  f.plate([(-.9,1.72),(-.15,1.72),(-.85,2.35),(-1.35,2.35)],-.02,.06,PAINT if s>0 else MARK,.02,ALU);f.rod(-1.95,-1.45,1.6,0,.06,STEEL);f.rod(-1.97,-1.95,1.6,0,.05,GLOW)
  f.pipe([(-.2,.2,.33),(-.05,.24,.72)],.014,ALU);f.lamp(-.95,2.3,.05,.04,LAMP if s>0 else GLOW)
 f.box(-.35,.12,.4,.4,.2,.14,IRON);f.box(-.1,-.14,.38,.24,.16,.12,DRAB);f.rod(-.5,-.2,-.15,.42,.07,STEEL);spine(f,-1.9,-.6,6,.14,.1,.3)
 f.works(-.8,.45,.34,.32,1,.1,.8);f.works(-1.95,-.95,.3,.36,2,.1,.7);f.barrel(1.0,2.95,0,-.28,.06);f.box(1.0,0,-.26,.4,.18,.14,IRON)
@part('liberator',paint=(.115,.105,.068,0,.25,.5,.8,.55),mark=(.040,.045,.058,0,.5,.42,.75,.4),grain=1.3,**tint(ICE,2))
def _(f):
 # Forward swept interceptor: needle body, thin wings that reach ahead of the nose.
 f.segments([(-3.0,.3,.28,.05),(-2.3,.55,.42,.08),(-.6,.5,.42,.08),(1.0,.34,.32,.02),(2.6,.2,.18,-.05),(3.9,.05,.05,-.12)],[IRON,IRON,MARK,PAINT,PAINT,PAINT,IRON,PAINT,PAINT,IRON,STEEL],n=11,lift=(0,.045),gap=.07)
 f.hull([(.5,.14,.06,.34),(.85,.27,.24,.34),(1.6,.22,.17,.24),(2.3,.06,.05,.1)],GLASS);f.blade([(.45,0,.5),(.95,0,.63),(1.7,0,.42),(2.4,0,.15)],.07,.05,STEEL)
 for x,h in ((.9,.62),(1.3,.53),(1.7,.42)):f.blade([(x,-.3,.26),(x,0,h),(x,.3,.26)],.05,.05,STEEL,up=V(1,0,0))
 spine(f,-2.7,.3,13,.2,.12,.56);f.works(-2.8,.2,.46,.46,1,.08)
 for s in f.pair():
  # Three staggered planes per wing.
  f.plate([(-2.6,.5),(-.5,.5),(.7,2.2),(2.0,3.9),(2.55,4.3),(1.75,4.35),(.2,3.1),(-1.5,1.7)],.02,.12,COAL,.04,STEEL)
  for q,m in (([(-2.35,.6),(-1.2,.6),(-.35,1.75),(-1.35,1.62)],PAINT),([(-1.1,.6),(-.55,.6),(.55,2.12),(1.0,2.75),(.5,2.75),(-.25,1.75)],MARK),([(-1.2,1.75),(-.35,1.88),(.42,2.85),(.15,2.95)],PAINT),([(.55,2.88),(1.1,2.88),(1.9,3.95),(1.7,4.12)],PAINT)):f.plate(q,.12,.07,m,.025,ALU)
  f.pipe([(-.45,.52,.12),(.72,2.2,.12),(2.0,3.88,.1),(2.5,4.28,.08)],.045,ALU);f.pipe([(-2.3,.75,.24),(-1.2,1.75,.24),(.1,2.98,.2)],.05,BRASS)
  for k in range(5):f.box(-.2+k*.34,1.35+k*.5,.23,.2,.16,.08,IRON,.02,ALU)
  f.segments([(.2,.1,.1,0),(.7,.2,.19,0),(2.3,.18,.17,0),(2.9,.09,.09,0)],[IRON,MARK,IRON],y=4.32,z=.05,n=4,lift=(0,.02));f.barrel(2.7,4.6,4.32,.05,.075);f.lamp(1.4,4.32,.27,.05,LAMP if s>0 else GLOW)
  f.segments([(-3.05,.26,.26,0),(-2.5,.36,.36,0),(-1.2,.34,.33,0),(-.6,.14,.14,0)],[MARK,IRON,PAINT],y=1.12,z=.12,n=4,lift=(0,.03));f.nozzle(-3.5,1.12,.12,.33,.75,IRON)
  f.pipe([(-2.8,.75,.3),(-2.0,.66,.55),(-.9,.58,.5),(.2,.46,.4)],.04,STEEL);f.plate([(-3.0,.34),(-2.2,.36),(-3.2,1.0),(-3.7,1.0)],.5,.05,MARK,.02,ALU)
 for y in (-.18,.18):f.barrel(2.2,4.2,y,-.2,.045)
@part('nostromo',paint=(.058,.060,.070,0,.62,.4,.95,.35),mark=(.078,.012,.011,0,.3,.42,.8,.5),grain=1.05,**tint(ICE,2.1))
def _(f):
 # Trident: long command prong, two side prongs held by armoured arches.
 f.segments([(-4.6,.35,.35,.15),(-3.8,.75,.6,.15),(-2.0,.8,.62,.15),(.4,.46,.42,.1),(3.2,.32,.28,0),(5.4,.07,.06,-.1)],[IRON,STEEL,PAINT,IRON,PAINT,PAINT],n=18,lift=(0,.06),gap=.08)
 f.hull([(2.5,.14,.06,.24),(2.9,.3,.26,.24),(3.7,.24,.18,.14),(4.5,.06,.05,.02)],GLASS);f.blade([(2.45,0,.42),(3.0,0,.56),(3.8,0,.35),(4.6,0,.08)],.07,.06,STEEL)
 for x,h in ((2.95,.55),(3.35,.47),(3.8,.35)):f.blade([(x,-.32,.2),(x,0,h),(x,.32,.2)],.06,.05,STEEL,up=V(1,0,0))
 spine(f,-1.6,1.6,14,.3,.16,.62);f.works(-1.7,1.9,.5,.52,1,.1,1.1);f.works(-4.2,-1.6,.74,.7,2,.14,1.2);f.plate([(-3.9,-.3),(-2.2,-.36),(-1.7,0),(-2.2,.36),(-3.9,.3)],.94,.2,MARK,.05,ALU);f.box(-3.0,0,1.22,.9,.26,.18,IRON)
 for s in f.pair():
  # Arch from the hull to the side prong.
  f.scales([(-1.2,.55,.15),(-1.1,1.6,.32),(-1.7,2.7,.3),(-2.6,3.4,.12)],[1.15,1.0,.95,.9],[.34,.36,.34,.3],[PAINT,IRON,STEEL],15,edge=STEEL)
  f.scales([(-3.3,.6,.1),(-3.5,1.6,.24),(-3.7,2.6,.2),(-3.6,3.3,.08)],[.7,.6,.6,.7],[.26,.26,.26,.26],[IRON,PAINT],12,edge=STEEL)
  f.segments([(-4.4,.22,.24,0),(-3.7,.46,.42,.02),(-1.6,.48,.42,.02),(.6,.34,.3,0),(3.0,.18,.17,-.04),(4.1,.04,.05,-.08)],[PAINT,IRON,PAINT,STEEL,PAINT],y=3.75,n=17,lift=(0,.05),gap=.07)
  f.blade([(-2.8,4.2,.1),(-1.0,4.45,.1),(1.2,4.2,.06),(2.6,3.95,0)],[.1,.34,.24,.04],[.1,.12,.1,.04],MARK,edge=ALU)
  with f.at(0,3.75,0):f.works(-3.6,-.4,.42,.4,3,.08,1.0)
  for k in range(0):f.box(-3.4+k*.36,3.75,.47,.18,.34,.1,STEEL if k%2 else IRON,.02,ALU)
  f.nozzle(-4.75,3.75,.02,.4,.8,IRON);f.nozzle(-5.0,.42,.15,.36,.9,IRON)
  f.pipe([(-4.0,.66,.5),(-2.4,.8,.62),(-.8,.68,.52),(.8,.4,.42)],.055,ALU);f.pipe([(-3.3,1.0,.42),(-2.4,1.7,.5),(-2.3,2.6,.46),(-2.7,3.3,.36)],.05,BRASS);f.pipe([(-3.1,1.0,.36),(-2.2,1.75,.44),(-2.1,2.7,.42),(-2.5,3.35,.32)],.035,STEEL)
  f.barrel(.6,3.9,2.55,.02,.09);f.box(.4,2.55,.02,.7,.24,.22,IRON,.04,ALU);f.pipe([(.35,2.65,.05),(.1,3.1,.1),(.0,3.45,.1)],.07,STEEL);f.pipe([(.2,2.5,.1),(-.4,2.45,.2),(-1.0,2.3,.3)],.07,STEEL)
  f.barrel(1.6,5.0,3.42,-.18,.07);f.lamp(-3.8,3.75,.46,.06,GLOW if s>0 else LAMP);f.pipe([(-3.9,3.75,.4),(-4.3,3.8,1.3)],.02,ALU)
@part('bigboy',paint=(.105,.072,.024,0,.3,.48,.9,.6),mark=(.062,.062,.068,0,.6,.42,.85,.4),grain=1,**tint(AMBER,2))
def _(f):
 # Siege ship: curved bow shield, bare reactor behind it, four drive arms.
 for z,w,m0 in ((.16,1.0,[MARK,PAINT,MARK,IRON]),(-.42,.86,[MARK,IRON])):
  A=np.linspace(-1.12,1.12,15);f.scales([(-1.9+5.6*cos(a)*w,5.3*sin(a)*w,z) for a in A],[.7+.75*cos(a*1.25) for a in A],[.4+.16*cos(a) for a in A],m0,23,edge=ALU if z>0 else STEEL,gap=.09)
 for a in np.linspace(-.95,.95,9):x,y=-1.9+5.6*cos(a),5.3*sin(a);f.box(x-.1,y,.62,.34,.34,.14,IRON,.04,ALU)
 for a in (-.55,-.2,.2,.55):x,y=-1.9+6.0*cos(a),5.6*sin(a);f.barrel(x-.7,x+1.25,y,-.08,.1)
 # Core
 f.segments([(-3.4,.7,.6,.1),(-2.7,1.15,.85,.12),(-.4,1.15,.85,.12),(.9,.8,.62,.05),(2.9,.62,.42,0)],[MARK,IRON,MARK,STEEL,MARK],n=13,lift=(0,.07),gap=.1)
 f.hull([(.5,.2,.08,.68),(.95,.44,.36,.6),(1.7,.36,.28,.42),(2.3,.1,.08,.28)],GLASS);f.blade([(.45,0,.9),(1.0,0,1.06),(1.8,0,.74),(2.4,0,.38)],.09,.07,STEEL)
 for x,h in ((1.0,1.04),(1.4,.92),(1.8,.74)):f.blade([(x,-.47,.5),(x,0,h),(x,.47,.5)],.07,.06,STEEL,up=V(1,0,0))
 with f.at(-1.55,0,.95,ry=-pi/2):
  f.turn([(-.3,.62),(-.1,.74),(.1,.74),(.18,.6)],IRON,n=40);f.turn([(.1,.42),(.2,.4),(.3,.28),(.34,.05)],GLOW,n=32);f.hoop(.14,.24,.42,.58,GOLD,n=40)
  for i in f.ring(8):f.blade([(.0,0,.76),(.26,0,.66),(.38,0,.36)],.1,.08,STEEL)
 for s in f.pair():
  for x0,x1,y1,z in ((-.6,-1.2,3.1,.3),(-2.6,-3.6,2.5,.1)):f.scales([(x0,1.0,.15),(x0-.1,1.7,z+.15),((x0+x1)/2-.2,2.4,z+.1),(x1,y1,z)],[.75,.7,.62,.6],.36,[PAINT,IRON],6,edge=STEEL);f.pipe([(x0+.1,1.0,.5),(x0,1.8,z+.45),(x1+.2,y1,z+.35)],.06,BRASS);f.pipe([(x0-.2,1.0,.45),(x0-.3,1.8,z+.4),(x1,y1-.1,z+.33)],.045,ALU)
  f.segments([(-3.0,.4,.4,0),(-2.4,.62,.58,0),(-.9,.6,.55,0),(-.1,.3,.28,0)],[MARK,PAINT,MARK,IRON],y=3.55,z=.3,n=7,lift=(0,.05));f.nozzle(-3.6,3.55,.3,.55,.95,IRON,petals=18)
  f.segments([(-4.7,.36,.36,0),(-4.2,.52,.5,0),(-3.1,.5,.46,0)],[MARK,PAINT],y=2.35,z=.05,n=3,lift=(0,.04));f.nozzle(-5.2,2.35,.05,.46,.85,IRON,petals=16)
  f.scales([(-.2,3.7,.3),(1.0,3.9,.25),(2.0,3.85,.2)],[.5,.44,.4],.3,[IRON,PAINT],5,edge=STEEL)
  with f.at(0,3.55,.3):f.works(-2.7,-.6,.5,.56,4,.1,1.2)
  f.lamp(-1.0,3.55,.95,.07);f.pipe([(-.5,.9,.75),(.9,1.6,.7),(2.0,2.4,.6)],.08,STEEL)
 f.works(-3.2,-.4,1.0,.86,1,.18,1.5);f.works(-.3,.6,.7,.7,2,.1,1.1)
 f.nozzle(-3.9,0,.15,.62,.8,IRON,petals=20)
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
