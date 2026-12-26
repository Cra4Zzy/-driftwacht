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
def lafette(h,x,z,R,w,top):
 """Mount: bolted turntable, yoke arms with pivots up to the gun."""
 h.turn((x,0,z),(x,0,z+.10),[(0,R*1.12),(.55,R*1.12),(.6,R),(1,R)],G_,40,.012);h.turn((x,0,z+.09),(x,0,z+.17),[(0,R*.74),(1,R*.66)],D_,36)
 for k in range(12):a=k*pi/6;c=(x+cos(a)*R*1.05,sin(a)*R*1.05,z+.055);h.turn(c,(c[0],c[1],z+.085),[(0,.030),(1,.026)],BLANK,6,.0)
 for e in (1,-1):
  h.e=e;h.prism([(x-.26,w,z+.12),(x+.26,w,z+.12),(x+.13,w,top+.10),(x-.13,w,top+.10)],[(x-.24,w+.12,z+.12),(x+.24,w+.12,z+.12),(x+.12,w+.11,top+.10),(x-.12,w+.11,top+.10)],W_,.014);h.turn((x,w-.04,top),(x,w+.17,top),[(0,.13),(.8,.13),(.82,.10),(1,.10)],G_,22);h.turn((x,w+.16,top),(x,w+.19,top),[(0,.05),(1,.05)],BLANK,6);h.piston((x-.42,w*.5,z+.18),(x-.60,w*.55,top-.05),.040)
 h.e=1
def kabel(h,P,r,m=KUPFER):
 for e in (1,-1):h.e=e;h.pipe(P,r,m)
 h.e=1
def lf1():
 """Light single gun."""
 h=Hart(31);one=((W_,.75),(G_,.25));R=[sek(-1.05,.24,.22,.02),sek(-.80,.34,.32,.02),sek(.10,.36,.33,.02),sek(.42,.24,.22,.0)]
 h.hull(R,{(1,7):dict(cells=[(0,.24,0,1,'plate',W_),(.24,.62,0,1,'vent',G_),(.62,.74,0,1,'plate',OXID),(.74,1,0,1,'plate',W_)]),(1,1):dict(cells=[(0,.46,0,1,'bay',G_),(.46,1,0,1,'step',W_)],d=.08),(1,5):dict(cells=[(0,.46,0,1,'bay',G_),(.46,1,0,1,'step',W_)],d=.08),(1,0):dict(cells=[(0,.5,0,1,'plate',W_),(.5,1,0,1,'hatch',W_)]),(1,6):dict(cells=[(0,.5,0,1,'plate',W_),(.5,1,0,1,'hatch',W_)])},mats=one,lo=.18,hi=.5,d=.05)
 lauf(h,.40,1.62,0,.0,.115,ROT,7)
 h.turn((-1.0,0,.02),(-1.38,0,.02),[(0,.17),(.2,.20),(.75,.20),(1,.13)],G_,26);h.turn((-1.13,0,.02),(-1.22,0,.02),[(0,.208),(1,.208)],NACHT,26,.0,slot=3,glow=gl(ROT,2.6));[h.beam((-1.04,cos(a)*.215,.02+sin(a)*.215),(-1.32,cos(a)*.205,.02+sin(a)*.205),.05,.03,D_,up=(0,cos(a),sin(a))) for a in np.arange(6)*pi/3+.3]
 h.box((-.28,0,.35),.44,.13,.05,D_,bev=.010);h.turn((-.46,0,.44),(-.02,0,.44),[(0,.045),(.1,.055),(.9,.055),(1,.06)],G_,16);h.turn((-.03,0,.44),(-.01,0,.44),[(0,.04),(1,.04)],NACHT,14,.0,slot=3,glow=gl(ROT,3))
 kabel(h,[(-1.0,.18,-.14),(-.7,.40,-.20),(-.1,.42,-.16),(.3,.26,-.10),(.52,.12,-.05)],.026);lafette(h,-.30,-.74,.40,.38,-.02);h.flush()
def mp1():
 """Pulse gun: a revolving drum of charge cells feeds one short thick muzzle."""
 h=Hart(37);R=[sek(-1.05,.28,.26,.0),sek(-.85,.38,.34,.0),sek(-.42,.38,.34,.0)]
 h.hull(R,{(1,7):dict(cells=[(0,.6,0,1,'vent',G_),(.6,1,0,1,'plate',GELB)]),(1,1):dict(cells=[(0,1,0,1,'step',W_)]),(1,5):dict(cells=[(0,1,0,1,'step',W_)])},mats=((W_,.8),(G_,.2)),d=.05)
 h.rod((-.5,0,0),(.45,0,0),.13,D_,20)
 for x in (-.36,.0,.36):h.turn((x-.045,0,0),(x+.045,0,0),[(0,.40),(.2,.43),(.8,.43),(1,.40)],W_ if x else G_,36,.010)
 for k in range(8):
  a=k*pi/4+pi/8;c,s=cos(a)*.335,sin(a)*.335;h.turn((-.33,c,s),(.33,c,s),[(0,.085),(.08,.105),(.92,.105),(1,.085)],D_,16);[h.turn((x-.055,c,s),(x+.055,c,s),[(0,.109),(1,.109)],NACHT,16,.0,slot=3,glow=gl(GLUT,2.4)) for x in (-.18,.18)]
 h.loft([sek(.40,.36,.32),sek(.52,.40,.36),sek(.80,.34,.30),sek(.92,.24,.22)],G_,.014);[h.box((.64,y,.335),.22,.10,.05,W_,bev=.010) for y in (-.13,.13)]
 lauf(h,.88,1.66,0,0,.17,GLUT,4,1.55)
 for e in (1,-1):h.e=e;h.beam((-.62,.42,.20),(.62,.42,.20),.07,.10,W_,bev=.012);h.box((-.62,.42,.13),.16,.12,.16,G_,bev=.012);h.box((.60,.42,.13),.16,.12,.16,G_,bev=.012)
 h.e=1;kabel(h,[(-1.0,.20,-.18),(-.7,.45,-.24),(.2,.50,-.28),(.7,.36,-.18),(.98,.20,-.10)],.030);h.turn((-1.0,0,0),(-1.26,0,0),[(0,.20),(.7,.18),(1,.12)],D_,24);lafette(h,-.10,-.82,.42,.48,-.04);h.flush()
def lf2():
 """Heavy twin gun between two banks of heat sinks."""
 h=Hart(43);R=[sek(-1.20,.36,.24,.03),sek(-.92,.50,.36,.03),sek(-.05,.52,.36,.03),sek(.32,.44,.24,.0)]
 h.hull(R,{(1,7):dict(cells=[(0,.30,0,.5,'step',W_),(0,.30,.5,1,'step',W_),(.30,.66,.10,.90,'vent',G_),(.66,.78,0,1,'plate',OXID),(.78,1,0,1,'plate',W_)]),(2,7):dict(cells=[(0,1,0,.5,'plate',W_),(0,1,.5,1,'plate',W_)])},mats=((W_,.8),(G_,.2)),lo=.2,hi=.55,d=.05)
 for y in (-.23,.23):lauf(h,.28,1.90,y,.0,.115,ROT,9)
 for x in (.86,1.18):h.box((x,0,-.045),.07,.34,.09,W_,bev=.012)
 h.rod((.30,0,.0),(1.2,0,.0),.035,KUPFER,12)
 for e in (1,-1):
  h.e=e;h.box((-.46,.66,-.24),.96,.10,.50,D_,bev=.014)
  for i in range(9):h.box((-.88+.105*i,.74,-.22),.040,.26,.46,W_ if i in(0,8) else G_,bev=.008)
  h.beam((-.94,.86,.12),(.02,.86,.12),.04,.06,D_);h.box((-.46,.875,.105),.70,.012,.03,NACHT,slot=3,glow=gl(ROT,2.4),bev=0);h.pipe([(-1.0,.40,-.12),(-1.05,.62,-.05),(-.92,.72,.02)],.030,KUPFER);h.turn((-1.12,.20,.03),(-1.44,.20,.03),[(0,.14),(.2,.165),(.75,.165),(1,.10)],G_,22);h.turn((-1.24,.20,.03),(-1.31,.20,.03),[(0,.172),(1,.172)],NACHT,22,.0,slot=3,glow=gl(ROT,2.4))
 h.e=1;h.box((-.30,0,.38),.50,.16,.06,D_,bev=.012);h.turn((-.52,0,.49),(-.02,0,.49),[(0,.05),(.1,.065),(.9,.065),(1,.075)],G_,18);h.turn((-.03,0,.49),(.0,0,.49),[(0,.05),(1,.05)],NACHT,14,.0,slot=3,glow=gl(ROT,3.));lafette(h,-.34,-.82,.50,.40,-.16);h.flush()
def lf3():
 """The big one: split rails, coils burning between them, a reactor at the back."""
 h=Hart(47);R=[sek(-1.55,.40,.34,.04),sek(-1.25,.56,.46,.04),sek(-.35,.58,.46,.04),sek(.10,.46,.34,.02)]
 h.hull(R,{(1,7):dict(cells=[(0,.22,0,1,'step',W_),(.22,.58,0,.32,'plate',W_),(.22,.58,.68,1,'plate',W_),(.22,.58,.32,.68,'ribs',G_),(.58,.68,0,1,'plate',OXID),(.68,1,0,.5,'step',W_),(.68,1,.5,1,'step',W_)],d=.08),(2,7):dict(cells=[(0,1,0,1,'step',W_)]),(1,1):dict(cells=[(0,.4,0,1,'vent',G_),(.4,1,0,1,'step',W_)],d=.07),(1,5):dict(cells=[(0,.4,0,1,'vent',G_),(.4,1,0,1,'step',W_)],d=.07)},mats=((W_,.8),(G_,.2)),lo=.22,hi=.6,d=.06)
 # rails with armoured outer shells
 for e in (1,-1):
  h.e=e;h.loft([[(x,.13,z1),(x,y1-.06,z1),(x,y1,z1-.08),(x,y1,-z1+.08),(x,y1-.06,-z1),(x,.13,-z1)] for x,y1,z1 in ((.05,.42,.27),(1.55,.36,.22),(1.98,.27,.14))],G_,.016)
  p=Patch((.12,.425,.17),(1.52,.365,.13),(1.52,.365,-.13),(.12,.425,-.17),(.8,0,0));h.skin(p,cells=[(0,.30,0,1,'step',W_),(.30,.46,0,1,'vent',G_),(.46,.76,0,1,'step',W_),(.76,.83,0,1,'plate',OXID),(.83,1,0,1,'plate',W_)],d=.02,floor=False)
  p=Patch((.12,.15,.268),(1.52,.15,.222),(1.52,.30,.222),(.12,.35,.268),(.8,0,0));h.skin(p,cells=[(0,.40,0,1,'step',W_),(.40,.70,0,1,'plate',W_),(.70,1,0,1,'step',W_)],d=.02,floor=False)
  h.beam((1.62,.28,.0),(2.16,.19,.0),.14,.20,W_,w2=.07,h2=.12,bev=.014)
  h.pipe([(-1.3,.50,-.18),(-.8,.70,-.24),(-.1,.66,-.24),(.45,.46,-.20)],.040,KUPFER);h.pipe([(-1.2,.52,-.08),(-.7,.68,-.12),(-.1,.63,-.12),(.4,.46,-.10)],.024,BLANK);h.piston((-.30,.52,.30),(.52,.36,.26),.040)
 h.e=1;h.rod((.0,0,.0),(1.92,0,.0),.05,NACHT,16,slot=3,glow=gl(BLAU,3.4))
 for i in range(12):x=.16+.135*i;h.turn((x-.024,0,.0),(x+.024,0,.0),[(0,.125),(1,.125)],KUPFER if i%2 else BLANK,24,.006)
 h.turn((1.90,0,0),(2.02,0,0),[(0,.10),(1,.05)],NACHT,20,.0,slot=3,glow=(.30,1.5,3.2))
 # reactor
 h.turn((-1.48,0,.04),(-2.02,0,.04),[(0,.30),(.12,.36),(.30,.36),(.32,.31),(.62,.31),(.64,.36),(.85,.36),(1,.24)],G_,36);h.turn((-1.665,0,.04),(-1.80,0,.04),[(0,.325),(1,.325)],NACHT,36,.0,slot=3,glow=gl(BLAU,2.6));[h.beam((-1.60,cos(a)*.375,.04+sin(a)*.375),(-1.88,cos(a)*.375,.04+sin(a)*.375),.07,.04,W_,up=(0,cos(a),sin(a)),bev=.010) for a in np.arange(8)*pi/4]
 lafette(h,-.50,-1.0,.62,.60,-.12);[h.piston((-.02,y,-.84),(.50,y*.8,-.24),.055) for y in (-.18,.18)];h.flush()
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
def kanone(g):return lambda i:(farbe((.235,.240,.240),(.105,.110,.120)),g())
def drohne(g):return lambda i:(farbe((.40,.41,.405),(.135,.142,.155)),g(i+1))
for q,f in (('lf1',lf1),('mp1',mp1),('lf2',lf2),('lf3',lf3)):ware.WARE[q]=(kanone(f),0,dict(cell=384))
for f in (flax,iris,apis,zeus):
 for v in range(1,7):ware.WARE[f.__name__+'-'+str(v)]=(drohne(f),v-1,dict(drone=1,cell=320))
if __name__=='__main__':ware.main()
