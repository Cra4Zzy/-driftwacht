"""Lasers and drones of the shop, built like the ships from single hard parts (hart.py). Own designs.
python3 art/laden.py blatt out.png size id ...   contact sheet
python3 art/laden.py drehen id ...               turning views and shop picture"""
import sys,ware
from hart import *
from schiff1 import feder
# Lighter than the ships: small things have to stand out against black space.
W_=((.46,.465,.455),.20,.40,.8);G_=((.21,.22,.235),.55,.36,.9);D_=((.060,.063,.070),.65,.38,.6)
ROT,GLUT,BLAU,GOLD,LILA=(.85,.010,.006),(1.,.19,.010),(.015,.30,1.),(1.,.48,.02),(.32,.06,1.)
def sek(x,w,h,z=0,c=.32,y=0):return [(x,y+a,z+q) for a,q in ((w*(1-c),h),(w,h*(1-c)),(w,-h*(1-c)),(w*(1-c),-h),(-w*(1-c),-h),(-w,-h*(1-c)),(-w,h*(1-c)),(-w*(1-c),h))]
gl=lambda c,p:tuple(v*min(.85,p*.28) for v in c)
def linse(h,x,y,z,r,col,p=6.,d=1):
 """Lens in a stepped collar, looking along x."""
 h.turn((x-.9*r*d,y,z),(x,y,z),[(0,r*1.05),(.35,r*1.35),(1,r*1.30)],D_,28);h.turn((x-.02*d,y,z),(x+.16*r*d,y,z),[(0,r*1.18),(1,r*1.10)],BLANK,28,.004);h.turn((x+.10*r*d,y,z),(x+.20*r*d,y,z),[(0,r*.95),(1,r*.95)],NACHT,24,.0,slot=3,glow=tuple(c*.55 for c in col));h.turn((x+.18*r*d,y,z),(x+.34*r*d,y,z),[(0,r*.62),(1,r*.40)],NACHT,20,.0,slot=3,glow=tuple(c*1.9+.10 for c in col))
def duese(h,x,y,z,r,col,p=4.):
 h.turn((x,y,z),(x-r*1.5,y,z),[(0,r*1.1),(.45,r*1.22),(.5,r*1.02),(1,r*.92)],G_,24);[h.beam((x-r*.75,y+cos(a)*r*1.05,z+sin(a)*r*1.05),(x-r*1.6,y+cos(a)*r*.93,z+sin(a)*r*.93),r*.30,r*.10,D_,up=(0,cos(a),sin(a)),bev=.004) for a in np.arange(8)*pi/4];h.turn((x-r*1.49,y,z),(x-r*1.54,y,z),[(0,r*.74),(1,r*.74)],NACHT,22,.0,slot=3,glow=gl(col,p))
def lauf(h,x0,x1,y,z,r,col,rings=7,head=1.7,mat=G_):
 """Emitter: sleeve with cooling rings, bare tube, claw head around a burning lens."""
 L=x1-x0;a=x0+L*.58;b_=x1-r*2.6;h.turn((x0,y,z),(x0+L*.10,y,z),[(0,r*1.7),(.6,r*1.7),(1,r*1.35)],D_,22);h.turn((x0,y,z),(a,y,z),[(0,r*1.05),(1,r*1.0)],D_,20)
 for i in range(rings):x=x0+L*.13+(a-x0-L*.15)*i/max(1,rings-1);h.turn((x-r*.17,y,z),(x+r*.17,y,z),[(0,r*1.42),(1,r*1.42)],KUPFER if i%3==1 else mat,22,.005)
 h.rod((a-.02,y,z),(b_,y,z),r*.72,BLANK,18);h.turn((b_-r*.8,y,z),(b_+r*.5,y,z),[(0,r*1.0),(.3,r*head*.86),(1,r*head*.86)],D_,22)
 for k in range(4):t=pi/4+k*pi/2;c,s=cos(t),sin(t);h.beam((b_,y+c*r*head*.80,z+s*r*head*.80),(x1,y+c*r*head*.66,z+s*r*head*.66),r*.85,r*.46,W_,up=(0,c,s),w2=r*.5,h2=r*.32,bev=.008)
 h.turn((b_+r*.45,y,z),(b_+r*1.2,y,z),[(0,r*.85),(.6,r*.80),(1,r*.40)],NACHT,20,.0,slot=3,glow=tuple(c*1.7+.06 for c in col))
def kabel(h,P,r,m=KUPFER):
 for e in (1,-1):h.e=e;h.pipe(P,r,m)
 h.e=1
def kern(h,x0,x1,r,col,y=0,z=0,bars=6,R=1.9,wins=3,p=1.):
 """Open energy core: burning tube in a cage of bars, with field rings."""
 h.turn((x0,y,z),(x1,y,z),[(0,r),(1,r)],NACHT,20,.0,slot=3,glow=tuple(c*2.4*p+.05 for c in col))
 for k in range(bars):a=(k+.5)*2*pi/bars;c,s=cos(a)*r*R,sin(a)*r*R;h.beam((x0-.03,y+c,z+s),(x1+.03,y+c,z+s),r*.42,r*.34,G_,up=(0,cos(a),sin(a)),bev=.006)
 for i in range(wins):x=x0+(x1-x0)*(i+1)/(wins+1);h.turn((x-r*.22,y,z),(x+r*.22,y,z),[(0,r*1.45),(1,r*1.45)],BLANK if i%2 else KUPFER,22,.004)
def naht(h,p,q,w,col,k=.9):h.beam(p,q,w,w,NACHT,slot=3,glow=tuple(c*k for c in col),bev=0)
def heck(h,x,r,col,z=0,y=0):
 """Rear cap: stepped ring with a burning slot and short claws."""
 h.turn((x+r*.9,y,z),(x-r*.5,y,z),[(0,r*1.0),(.3,r*1.12),(.55,r*1.12),(.58,r*.92),(1,r*.80)],G_,28);h.turn((x-r*.02,y,z),(x-r*.20,y,z),[(0,r*.955),(1,r*.93)],NACHT,28,.0,slot=3,glow=tuple(c*1.3 for c in col));h.turn((x-r*.49,y,z),(x-r*.54,y,z),[(0,r*.46),(1,r*.40)],NACHT,22,.0,slot=3,glow=tuple(c*2.+.05 for c in col))
 for k in range(6):a=k*pi/3+pi/6;h.beam((x+r*.5,y+cos(a)*r*1.12,z+sin(a)*r*1.12),(x-r*.85,y+cos(a)*r*.96,z+sin(a)*r*.96),r*.34,r*.16,W_,up=(0,cos(a),sin(a)),w2=r*.18,bev=.008)
def platte(h,P,q,mat,bev=.012):
 """Armour blade: outline P, thickness vector q."""
 P=[np.array(v,float) for v in P];q=np.array(q,float)/2;h.prism([v-q for v in P],[v+q for v in P],mat,bev)
def lf1():
 """Light lance: slim body, one open core, long emitter."""
 h=Hart(31);c=ROT;R=[sek(-1.28,.20,.19),sek(-1.06,.30,.28),sek(-.38,.28,.26),sek(-.14,.19,.18)]
 h.hull(R,{(1,7):dict(cells=[(0,.30,0,1,'step',W_),(.30,.62,0,1,'vent',G_),(.62,.74,0,1,'plate',OXID),(.74,1,0,1,'plate',W_)]),(1,1):dict(cells=[(0,.55,0,1,'step',W_),(.55,1,0,1,'bay',G_)],d=.07),(1,5):dict(cells=[(0,.55,0,1,'step',W_),(.55,1,0,1,'bay',G_)],d=.07)},mats=((W_,.75),(G_,.25)),lo=.16,hi=.45,d=.045)
 kern(h,-.14,.44,.085,c);h.turn((.42,0,0),(.62,0,0),[(0,.17),(.25,.21),(.75,.21),(1,.13)],G_,26);[h.box((.52,cos(a)*.20,sin(a)*.20),.14,.07,.035,W_,((np.array([1,0,0]),np.array([0,-sin(a),cos(a)]),np.array([0,cos(a),sin(a)]))),bev=.008) for a in np.arange(6)*pi/3]
 lauf(h,.60,1.72,0,0,.078,c,7,1.9);heck(h,-1.30,.20,c)
 h.box((-.70,0,.25),.72,.12,.05,D_,bev=.010);h.beam((-1.08,0,.335),(-.30,0,.335),.075,.06,W_,bev=.012);h.beam((-.98,0,.372),(-.78,0,.372),.05,.02,OXID);naht(h,(-.66,0,.368),(-.36,0,.368),.022,c,1.3)
 for e in (1,-1):
  h.e=e;h.turn((-1.0,.37,-.02),(-.44,.37,-.02),[(0,.05),(.08,.085),(.92,.085),(1,.05)],G_,18);h.turn((-.86,.37,-.02),(-.58,.37,-.02),[(0,.089),(1,.089)],NACHT,18,.0,slot=3,glow=tuple(v*1.2 for v in c));[h.turn((x-.02,.37,-.02),(x+.02,.37,-.02),[(0,.105),(1,.105)],W_,18,.005) for x in (-.90,-.72,-.54)];h.beam((-.36,.20,.13),(.56,.19,.10),.045,.05,W_,bev=.010)
 h.e=1;kabel(h,[(-.95,.18,-.24),(-.55,.27,-.27),(-.1,.24,-.20),(.30,.21,-.14),(.52,.16,-.10)],.022);platte(h,[(-.95,0,-.25),(-.45,0,-.24),(-.60,0,-.50),(-.88,0,-.50)],(0,.13,0),G_,.016);h.box((-.74,0,-.545),.26,.15,.05,W_,bev=.012);h.flush()
def mp1():
 """Pulse gun: a drum of burning charge cells feeds a long cone."""
 h=Hart(37);c=GLUT;R=[sek(-1.42,.24,.23),sek(-1.18,.35,.33),sek(-.76,.35,.33)]
 h.hull(R,{(1,7):dict(cells=[(0,.6,0,1,'vent',G_),(.6,1,0,1,'plate',GELB)]),(1,1):dict(cells=[(0,1,0,1,'step',W_)]),(1,5):dict(cells=[(0,1,0,1,'step',W_)])},mats=((W_,.8),(G_,.2)),d=.05);heck(h,-1.44,.24,c)
 h.rod((-.82,0,0),(.20,0,0),.12,D_,20)
 for x in (-.70,-.28,.14):h.turn((x-.045,0,0),(x+.045,0,0),[(0,.40),(.2,.43),(.8,.43),(1,.40)],W_ if x!=-.28 else G_,36,.010)
 for k in range(7):a=k*2*pi/7+pi/2;y,z=cos(a)*.31,sin(a)*.31;h.turn((-.66,y,z),(.10,y,z),[(0,.080),(1,.080)],NACHT,18,.0,slot=3,glow=tuple(v*1.5+.02 for v in c));[h.turn((x-.035,y,z),(x+.035,y,z),[(0,.105),(1,.105)],D_ if i%2 else G_,18,.005) for i,x in enumerate((-.62,-.49,-.36,-.20,-.07,.06))]
 h.loft([sek(.16,.36,.34),sek(.28,.40,.38),sek(.62,.30,.28),sek(.80,.19,.18)],G_,.014)
 for a in np.arange(8)*pi/4:u=np.array([0,cos(a),sin(a)]);platte(h,[(.26,*(u[1:]*.40)),(.40,*(u[1:]*.44)),(.86,*(u[1:]*.24)),(.80,*(u[1:]*.17))],np.array([0,-sin(a),cos(a)])*.05,W_ if int(round(a/(pi/4)))%2 else OXID,.008)
 lauf(h,.76,1.70,0,0,.125,c,5,1.7)
 for e in (1,-1):h.e=e;h.beam((-1.0,.42,.17),(.34,.42,.17),.06,.09,W_,bev=.012);h.beam((-1.0,.42,-.17),(.34,.42,-.17),.06,.09,W_,bev=.012);[h.box((x,.42,-.24),.12,.10,.48,G_,bev=.014) for x in (-.98,.30)]
 h.e=1;kabel(h,[(-1.3,.16,-.22),(-1.0,.30,-.42),(-.3,.34,-.48),(.35,.24,-.42),(.75,.10,-.20)],.028);h.flush()
def lf2():
 """Heavy twin: two lances, burning seam between them, swept radiators."""
 h=Hart(43);c=ROT;R=[sek(-1.40,.30,.20),sek(-1.15,.44,.31),sek(-.45,.46,.31),sek(-.12,.40,.22)]
 h.hull(R,{(1,7):dict(cells=[(0,.34,0,.36,'step',W_),(0,.34,.64,1,'step',W_),(0,1,.38,.62,'ribs',G_),(.34,.52,0,.36,'plate',OXID),(.34,.52,.64,1,'plate',OXID),(.52,1,0,.36,'step',W_),(.52,1,.64,1,'step',W_)],d=.07)},mats=((W_,.8),(G_,.2)),lo=.2,hi=.55,d=.05)
 naht(h,(-1.08,0,.285),(-.48,0,.285),.055,c,1.5)
 for y in (-.21,.21):kern(h,-.14,.34,.075,c,y=y,wins=2);h.turn((.32,y,0),(.48,y,0),[(0,.15),(.25,.18),(.75,.18),(1,.12)],G_,24);lauf(h,.46,1.78,y,0,.076,c,8,1.8)
 for x in (.40,.84):h.box((x,0,-.05),.08,.30,.10,W_,bev=.014)
 heck(h,-1.42,.17,c,y=.18);heck(h,-1.42,.17,c,y=-.18)
 for e in (1,-1):
  h.e=e
  for i in range(7):x=-.42-.115*i;platte(h,[(x,.42,.02),(x-.075,.42,.02),(x-.36,.92-.035*i,.20),(x-.30,.94-.035*i,.20)],(0,-.06,.20),W_ if i in(0,6) else G_,.007)
  naht(h,(-.50,.47,.045),(-1.18,.47,.045),.035,c,1.4);h.beam((-.68,.93,.21),(-1.44,.73,.21),.05,.05,W_,bev=.010);h.beam((-.16,.40,.12),(.40,.36,.08),.05,.06,W_,bev=.010)
 h.e=1;kabel(h,[(-1.2,.30,-.24),(-.7,.46,-.32),(-.1,.42,-.26),(.36,.30,-.14)],.028);platte(h,[(-1.05,0,-.29),(-.45,0,-.29),(-.62,0,-.50),(-.98,0,-.50)],(0,.22,0),G_,.018);h.flush()
def lf3():
 """The big one: a naked beam between two armoured rails, caged reactor behind."""
 h=Hart(47);c=BLAU;R=[sek(-1.05,.36,.32),sek(-.86,.50,.42),sek(-.30,.50,.40),sek(-.02,.42,.28)]
 h.hull(R,{(1,7):dict(cells=[(0,.45,0,.34,'step',W_),(0,.45,.66,1,'step',W_),(0,1,.36,.64,'ribs',G_),(.45,.6,0,.34,'plate',OXID),(.45,.6,.66,1,'plate',OXID),(.6,1,0,.34,'step',W_),(.6,1,.66,1,'step',W_)],d=.08)},mats=((W_,.8),(G_,.2)),lo=.2,hi=.55,d=.05);naht(h,(-.80,0,.375),(-.34,0,.36),.07,c,1.6)
 # caged reactor
 kern(h,-1.52,-1.02,.20,c,bars=8,R=1.62,wins=3,p=.8);h.turn((-1.12,0,0),(-1.00,0,0),[(0,.36),(1,.36)],G_,32);heck(h,-1.62,.30,c)
 # beam, coils, rails
 h.rod((-.05,0,0),(1.72,0,0),.055,NACHT,18,slot=3,glow=tuple(v*2.6+.10 for v in c));[h.turn((x-.026,0,0),(x+.026,0,0),[(0,.105),(1,.105)],KUPFER if i%2 else BLANK,24,.006) for i,x in enumerate(np.linspace(.08,1.50,8))]
 for e in (1,-1):
  h.e=e;h.loft([[(x,y0,z1),(x,y1-.05,z1),(x,y1,z1-.07),(x,y1,-z1+.07),(x,y1-.05,-z1),(x,y0,-z1)] for x,y0,y1,z1 in ((-.10,.19,.42,.25),(1.05,.19,.36,.19),(1.50,.17,.29,.13),(1.92,.07,.13,.05))],G_,.014)
  p=Patch((-.05,.427,.16),(1.03,.367,.11),(1.03,.367,-.11),(-.05,.427,-.16),(.4,0,0));h.skin(p,cells=[(0,.30,0,1,'step',W_),(.30,.42,0,1,'vent',G_),(.42,.80,0,1,'step',W_),(.80,.88,0,1,'plate',OXID),(.88,1,0,1,'plate',W_)],d=.02,floor=False)
  p=Patch((-.05,.20,.249),(1.03,.20,.192),(1.03,.31,.192),(-.05,.36,.249),(.4,0,0));h.skin(p,cells=[(0,.36,0,1,'step',W_),(.36,.62,0,1,'plate',W_),(.62,1,0,1,'step',W_)],d=.02,floor=False)
  naht(h,(-.02,.196,.20),(1.40,.182,.10),.022,c,1.2);[h.box((x,.155,-.05),.05,.09,.10,BLANK,bev=.008) for x in (.18,.58,.98,1.34)]
  for z in (.13,-.13): # two charge cells on each flank
   h.turn((-.96,.62,z),(-.20,.62,z),[(0,.07),(.06,.115),(.94,.115),(1,.07)],G_,22);h.turn((-.82,.62,z),(-.34,.62,z),[(0,.119),(1,.119)],NACHT,22,.0,slot=3,glow=tuple(v*1.4 for v in c));[h.turn((x-.024,.62,z),(x+.024,.62,z),[(0,.138),(1,.138)],W_ if i%2 else KUPFER,22,.006) for i,x in enumerate((-.86,-.72,-.58,-.44,-.30))]
  h.beam((-.98,.735,0),(-.18,.735,0),.05,.16,W_,bev=.012);h.beam((-.70,.752,0),(-.46,.752,0),.03,.10,OXID);[h.box((x,.56,-.10),.10,.20,.20,D_,bev=.012) for x in (-.92,-.24)]
  h.pipe([(-1.0,.40,-.20),(-.5,.54,-.28),(.1,.48,-.24),(.6,.36,-.16)],.036,KUPFER);h.piston((-.40,.44,-.20),(.42,.36,-.17),.034)
 h.e=1;h.turn((1.70,0,0),(1.86,0,0),[(0,.075),(1,.02)],NACHT,18,.0,slot=3,glow=(.5,1.8,3.4));platte(h,[(-.80,0,-.39),(-.28,0,-.38),(-.42,0,-.60),(-.74,0,-.60)],(0,.26,0),G_,.018);h.flush()
# ---- drones: bright armour, one colour each, six levels
PL=((W_,.85),(G_,.15))
def rumpf(h,R,v,**k):h.hull([sek(*q) for q in R],{3:dict(mats=((G_,1),))},mats=PL if v>1 else ((G_,1),),lo=.16,hi=.50 if v>1 else .8,kinds=(.50,.24,.10,.04,.12) if v>1 else (1,0,0,0,0),d=.04,**k)
def rohr(h,x,y,z,L,r,col):lauf(h,x,x+L,y,z,r,col,5,1.6)
def flax(v):
 """Scout: blunt armoured wedge with one big eye."""
 h=Hart(60+v);c=GLUT;rumpf(h,[(-.72,.32,.26),(-.45,.48,.38,.02),(.25,.46,.36),(.62,.32,.26,-.02)],v);linse(h,.76,0,-.02,.22,c,5+v*.5);duese(h,-.72,0,0,.22,c)
 h.turn((-.12,0,.36),(-.12,0,.43),[(0,.17),(.6,.17),(1,.13)],G_,24)
 for e in (1,-1):
  h.e=e
  if v>=2:h.box((-.10,.50,-.10),.72,.10,.20,W_,bev=.016);h.box((-.10,.555,-.03),.46,.012,.06,NACHT,slot=3,glow=gl(c,1.6),bev=0)
  if v>=3:h.hull([sek(-.62,.10,.12,-.05,y=.70),sek(-.45,.15,.17,-.05,y=.70),sek(.22,.15,.17,-.05,y=.70),sek(.40,.09,.11,-.05,y=.70)],mats=PL,lo=.2,hi=.5,d=.03);duese(h,-.62,.70,-.05,.10,c);h.pipe([(-.38,.24,.42),(-.55,.36,.62),(-.66,.42,.92)],.020,BLANK);h.box((-.66,.42,.90),.05,.05,.05,NACHT,slot=3,glow=gl(c,4))
  if v>=4:rohr(h,.34,.70,-.07,.74,.058,c)
  if v>=5:feder(h,(.16,.52,.20),(-.44,.52,.20),(-.98,1.30,.52),(-.56,1.36,.52),.055,.025,PL,stripe=OXID)
  if v>=6:h.loft([[(x,y-w,z+t),(x,y+w,z+t),(x,y+w,z-t),(x,y-w,z-t)] for x,y,z,w,t in ((-.20,.60,-.24,.07,.07),(.40,.98,-.30,.10,.07),(.86,.92,-.32,.08,.05),(1.32,.62,-.32,.018,.015))],W_,.014);h.beam((.36,1.09,-.30),(.84,1.02,-.32),.03,.05,OXID)
 h.e=1
 if v>=6:h.loft([[(x0,-w,z),(x1,-w,z),(x1,w,z),(x0,w,z)] for x0,x1,z,w in ((.02,-.60,.36,.05),(-.32,-.74,.72,.04),(-.70,-.90,1.06,.015))],W_,.012)
 h.flush()
def iris(v):
 """War drone: round armoured body around a burning ring, blades all around it."""
 h=Hart(70+v);c=BLAU;R=.56
 h.turn((0,0,-.24),(0,0,.24),[(0,R*.62),(.14,R*.92),(.35,R*1.04),(.65,R*1.04),(.86,R*.90),(1,R*.66)],G_,32,.016)
 n=8
 for k in range(n):
  a=k*2*pi/n+pi/n;U_=lambda r,t,z:(cos(a+t)*r,sin(a+t)*r,z);m=W_ if v>1 or k%2 else G_
  h.prism([U_(R*.50,-.33,.20),U_(R*.50,.33,.20),U_(R*.98,.345,.14),U_(R*.98,-.345,.14)],[U_(R*.52,-.30,.30),U_(R*.52,.30,.30),U_(R*.98,.33,.225),U_(R*.98,-.33,.225)],m,.012)
  if v>1:
   h.prism([U_(R*.60,-.20,.27),U_(R*.60,.20,.27),U_(R*.90,.23,.235),U_(R*.90,-.23,.235)],[U_(R*.62,-.18,.315),U_(R*.62,.18,.315),U_(R*.89,.21,.270),U_(R*.89,-.21,.270)],(W_,G_,OXID,G_)[k%4] if k%2 else W_,.008);[h.turn(U_(r,s,.23),U_(r,s,.27+(.04 if r<.4 else 0)),[(0,.018),(1,.014)],BLANK,6,.0) for r,s in ((R*.93,-.29),(R*.93,.29))]
   if k%2:[h.prism([U_(R*1.12,-.20,z),U_(R*1.12,.20,z),U_(R*1.12,.20,z+.022),U_(R*1.12,-.20,z+.022)],[U_(R*1.20,-.18,z),U_(R*1.20,.18,z),U_(R*1.20,.18,z+.022),U_(R*1.20,-.18,z+.022)],D_,.003) for z in (-.06,-.015,.03)]
   else:h.prism([U_(R*1.14,-.18,-.05),U_(R*1.14,.18,-.05),U_(R*1.14,.18,.06),U_(R*1.14,-.18,.06)],[U_(R*1.21,-.15,-.04),U_(R*1.21,.15,-.04),U_(R*1.21,.15,.05),U_(R*1.21,-.15,.05)],W_,.008)
  h.prism([U_(R*1.0,-.33,-.11),U_(R*1.0,.33,-.11),U_(R*1.0,.33,.12),U_(R*1.0,-.33,.12)],[U_(R*1.16,-.29,-.09),U_(R*1.16,.29,-.09),U_(R*1.16,.29,.10),U_(R*1.16,-.29,.10)],m,.014)
 h.turn((0,0,.22),(0,0,.31),[(0,.30),(1,.27)],D_,30);h.turn((0,0,.30),(0,0,.33),[(0,.235),(1,.235)],NACHT,30,.0,slot=3,glow=gl(c,2.2));h.turn((0,0,.29),(0,0,.37),[(0,.15),(.6,.15),(1,.10)],W_,24)
 for e in (1,-1):h.e=e;linse(h,.70,.20,-.02,.105,c,6);duese(h,-.60,.22,0,.125,c)
 h.e=1;h.box((.60,0,-.10),.22,.30,.20,D_,bev=.014)
 for e in (1,-1):
  h.e=e
  if v>=3:h.hull([sek(-.40,.09,.10,0,y=.80),sek(-.20,.13,.14,0,y=.82),sek(.30,.13,.14,0,y=.80),sek(.62,.05,.06,0,y=.74)],mats=PL,lo=.2,hi=.5,d=.03);h.box((-.05,.70,-.05),.24,.20,.10,D_)
  if v>=4:feder(h,(.02,.88,.0),(-.42,.88,.0),(-1.10,1.34,-.16),(-.78,1.44,-.16),.055,.025,PL,stripe=OXID)
  if v>=5:feder(h,(.40,.86,.06),(.04,.88,.06),(-.30,1.52,.24),(-.02,1.54,.24),.050,.022,PL)
  if v>=6:h.loft([[(x,y-w,z+t),(x,y+w,z+t),(x,y+w,z-t),(x,y-w,z-t)] for x,y,z,w,t in ((.40,.62,.04,.06,.06),(.86,.66,.08,.07,.055),(1.36,.34,.04,.015,.014))],W_,.012);feder(h,(-.12,.20,.24),(-.46,.20,.24),(-.96,.46,.84),(-.74,.48,.86),.040,.018,PL,stripe=OXID)
 h.e=1
 if v>=6:rohr(h,.50,0,-.20,.92,.075,c)
 h.flush()
def apis(v):
 """Ninth drone, a steel wasp: head, waist, striped abdomen, plated wings."""
 h=Hart(80+v);c=GOLD;gelb=((.50,.30,.03),.15,.42,.8)
 rumpf(h,[(.18,.16,.16,.05),(.36,.34,.30,.06),(.62,.32,.28,.03),(.84,.18,.17,-.02)],v)
 for e in (1,-1):h.e=e;linse(h,.84,.13,.04,.095,c,6);h.pipe([(.74,.12,.24),(.98,.20,.42),(1.16,.30,.40)],.018,BLANK)
 h.e=1;h.rod((-.10,0,.03),(.24,0,.05),.13,D_,18);S=[(.02,.20,.18,.04),(-.14,.38,.34,.04),(-.36,.44,.39,.02),(-.58,.40,.35,-.02),(-.78,.31,.27,-.07),(-.95,.19,.17,-.12)]
 for j in range(5):
  q=[np.array(sek(*S[j])),np.array(sek(*S[j+1]))];mid=(q[0].mean(0)+q[1].mean(0))/2;f=lambda A,t,k:A+(np.array([mid[0],A[0,1]*0,A[:,2].mean()])-A)*np.array([t,0,0])+(A-A.mean(0))*np.array([0,k,k]);h.loft([f(q[0],.10,0),f(q[1],.10,0)],(gelb if j%2 else W_) if v>1 else (gelb if j%2 else G_),.016);h.loft([f(q[0],-.2,-.10),f(q[1],-.2,-.10)],D_,.0)
 duese(h,-.94,0,-.12,.13,c)
 for e in (1,-1):
  h.e=e
  if v>=2:h.box((.44,.36,-.06),.26,.10,.20,W_,bev=.014)
  if v>=3:[(h.beam((x,.22,-.10),(x+.06,.58,.02),.05,.05,G_),h.beam((x+.06,.58,.02),(x+.14,.74,-.40),.04,.04,W_,w2=.015,h2=.015),h.turn((x+.02,.58,.02),(x+.10,.58,.02),[(0,.045),(1,.045)],D_,14)) for x in (-.05,.18,.42)]
  if v>=4:h.turn((.06,.20,.30),(.06,.28,.40),[(0,.10),(1,.08)],D_,18);feder(h,(.30,.24,.38),(-.06,.24,.38),(-.62,1.42,.66),(-.20,1.54,.68),.036,.018,PL,stripe=gelb)
  if v>=5:feder(h,(-.10,.24,.34),(-.40,.24,.34),(-1.18,1.02,.54),(-.84,1.16,.56),.034,.018,PL)
  if v>=6:h.loft([[(x,y-w,z+w),(x,y+w,z+w),(x,y+w,z-w),(x,y-w,z-w)] for x,y,z,w in ((.70,.18,-.10,.05),(1.02,.36,-.12,.05),(1.34,.12,-.14,.012))],gelb,.010)
 h.e=1
 if v>=6:h.box((-.40,0,-.52),.60,.22,.16,G_,bev=.02);rohr(h,-.10,0,-.42,1.35,.070,c)
 h.flush()
def zeus(v):
 """Tenth drone: storm anvil with three prongs."""
 h=Hart(90+v);c=LILA;rumpf(h,[(-.62,.34,.28),(-.42,.48,.38),(.22,.50,.40),(.44,.36,.28)],v);linse(h,.58,0,0,.20,c,6)
 for e in (1,-1):h.e=e;duese(h,-.62,.18,0,.145,c)
 h.e=1;h.box((-.12,0,.38),.46,.24,.07,D_,bev=.012);[h.box((-.28+.11*i,0,.44),.05,.20,.05,NACHT,slot=3,glow=gl(c,1.8),bev=0) for i in range(4)]
 for e in (1,-1):
  h.e=e
  if v>=2:h.box((-.10,.52,-.16),.60,.10,.32,W_,bev=.018)
  if v>=3:h.hull([sek(-.58,.12,.18,0,y=.72),sek(-.40,.17,.25,0,y=.72),sek(.16,.17,.25,0,y=.72),sek(.32,.11,.17,0,y=.72)],mats=PL,lo=.2,hi=.55,d=.035)
  if v>=4:h.loft([[(x,y-w,z+t),(x,y+w,z+t),(x,y+w,z-t),(x,y-w,z-t)] for x,y,z,w,t in ((.18,.74,0,.10,.12),(.72,.86,.02,.13,.10),(1.06,.74,.02,.09,.07),(1.40,.46,.0,.018,.015))],W_,.016);h.box((.70,.86,.12),.34,.10,.03,G_);h.box((.70,.86,.145),.24,.03,.02,NACHT,slot=3,glow=gl(c,2.6),bev=0)
  if v>=5:h.box((1.36,.47,-.04),.07,.07,.08,NACHT,slot=3,glow=gl(c,5.),bev=.01)
  if v>=6:feder(h,(.05,.86,.12),(-.42,.86,.12),(-1.02,1.34,.62),(-.66,1.40,.64),.050,.022,PL,stripe=OXID)
 h.e=1
 if v>=5:h.loft([[(x,-w,z+t),(x,w,z+t),(x,w,z-t),(x,-w,z-t)] for x,z,w,t in ((-.34,.44,.10,.10),(.10,.76,.12,.10),(.52,.86,.09,.07),(.96,.80,.016,.014))],W_,.016);h.box((.94,0,.77),.07,.06,.07,NACHT,slot=3,glow=gl(c,5.),bev=.01)
 if v>=6:rohr(h,.36,0,-.28,.86,.075,c)
 h.flush()
def farbe(w,g):
 """Armour colours: guns dark and dirty, drones bright enough for black space."""
 globals().update(W_=(w,.28,.42,1.),G_=(g,.55,.38,1.));globals()['PL']=((W_,.82),(G_,.18))
def kanone(g):return lambda i:(farbe((.165,.170,.178),(.062,.066,.074)),g())
def drohne(g):return lambda i:(farbe((.40,.41,.405),(.135,.142,.155)),g(i+1))
for q,f in (('lf1',lf1),('mp1',mp1),('lf2',lf2),('lf3',lf3)):ware.WARE[q]=(kanone(f),0,dict(cell=384,glow=1))
for f in (flax,iris,apis,zeus):
 for v in range(1,7):ware.WARE[f.__name__+'-'+str(v)]=(drohne(f),v-1,dict(drone=1,cell=320))
if __name__=='__main__':ware.main()
