"""Goods of the shop and the drones, in the steel of the ships: compact, heavy, nearly black, one light each. Own designs.
python3 art/ware.py blatt out.png size id ...      contact sheet
python3 art/ware.py drehen [id ...]                64 turning views each, assets/dreh/<id>.webp, picture assets/module/<id>.webp
python3 art/ware.py drohnen                        the drones as seen in flight, assets/ships/drohnen.webp"""
import sys,os
from entwurf import *
import werft
IRON2=(.088,.090,.096,.78,.34,1.);DEEP=(.040,.041,.045,.72,.36,.8)
ICE,FIRE,SIGNAL,GRASS,GOLD_=(.02,.34,1.),(1.,.20,.012),(1.,.018,.008),(.02,.75,.10),(1.,.42,.02)
VIOLET=(.22,.06,1.)
WARE={}
def ware(*ids,**kw):
 def d(f):
  for i,q in enumerate(ids):WARE[q]=(f,i,kw)
  return f
 return d
def box(x0,x1,y,z,w,h,mat=IRON2,seed=1,n=14,sides=(1,),plates=None,lit=(),t=.035,**k):
 """Armoured block with chamfered ends."""
 c=min(w,h)*.12;L=x1-x0;c=min(c/L,.2);loft([(0,x0,y,z,w-.06*min(w,h),h-.06*min(w,h)),(c,x0+L*c,y,z,w,h),(1-c,x1-L*c,y,z,w,h),(1,x1,y,z,w-.06*min(w,h),h-.06*min(w,h))],mat,seed,n=n,sides=sides,plates=plates,lit=lit,t=t,**k)
def post(x,y,z0,z1,w,h,mat=IRON2,seed=1,n=12,sides=(1,),plates=None,lit=(),t=.035,**k):
 L=z1-z0;c=min(.12*min(w,h)/L,.2);loft([(0,x,y,z0,w*.94,h*.94),(c,x,y,z0+L*c,w,h),(1-c,x,y,z1-L*c,w,h),(1,x,y,z1,w*.94,h*.94)],mat,seed,n=n,sides=sides,plates=plates,lit=lit,t=t,up=(1,0,0),**k)
def torus(z,R,r,h,mat=IRON2,seed=1,n=5,plates=None,lit=(),t=.05,a0=0,a1=2*pi,**k):
 N=25;loft([(i/(N-1),R*cos(a0+(a1-a0)*i/(N-1)),R*sin(a0+(a1-a0)*i/(N-1)),z,r,h) for i in range(N)],mat,seed,n=n,plates=plates,lit=lit,t=t,caps=a1-a0<6.2,**k)
def orb(x,y,z,r,glow=None,power=2.,mat=BLACK,sides=(1,),squash=1.):
 a=np.linspace(-pi/2,pi/2,15);[lathe([(sin(q)*r*squash,max(.002,cos(q)*r)) for q in a],mat,at=(x,y*e,z),n=32,glow=tuple(c*power for c in glow) if glow else None) for e in sides]
def eye(x,y,z,r,col,power=5.,sides=(1,),face=1):
 """Sensor or lamp looking along x: deep collar, glass, burning pupil."""
 for e in sides:
  at=(x,y*e,z);s=face;L=lambda P,m,**k:lathe([(s*a,b_) for a,b_ in (P if s>0 else P)],m,at=at,**k)
  L([(-.5*r,1.15*r),(.0,1.22*r),(.18*r,1.18*r),(.20*r,1.0*r),(.02*r,.90*r)],GREY,n=36);L([(.02*r,.92*r),(-.02*r,.60*r)],BLACK,n=32,glow=tuple(c*power*.05 for c in col));L([(-.0*r,.64*r),(.12*r,.52*r),(.18*r,.30*r),(.20*r,.002)],BLACK,n=28,glow=tuple(c*power+.02*power for c in col))
SIDE=[(.04,.30,.03,.22),(.04,.30,.28,.47),(.34,.66,.03,.22),(.34,.66,.28,.47),(.70,.96,.03,.22),(.70,.96,.28,.47),(.04,.48,.53,.72),(.04,.48,.78,.97),(.52,.96,.53,.72),(.52,.96,.78,.97)]
def sled(L=1.0,W=.42,z=-.62):
 """Low foot on which heavy goods stand."""
 box(-L,L,0,z,W,.09,DEEP,3)
 for x in (-L*.6,L*.6):box(x-.13,x+.13,0,z+.12,W*1.12,.10,IRON2,4)
# ---- lasers: the very guns the ships carry
@ware('lf1','mp1','lf2','lf3')
def laser(i):
 T=(.05,.05,.05)
 if i==0:sidegun('',-.30,0,.0,1.45,1.0,T,False);box(-.75,.10,0,-.40,.20,.10,DEEP,5)
 if i==1:
  sidegun('',-.45,0,.0,1.7,1.2,T,False);post(-.45,0,.10,.62,.22,.22,IRON2,8,n=2,plates=[(.1,.45,a,a+.18) for a in (.03,.28,.53,.78)],lit=[(.62,.80,0,1,FIRE,1.6)]);box(-.95,.10,0,-.42,.26,.10,DEEP,5)
 if i==2:sidegun('',-.55,0,.0,2.15,1.45,T,True);[box(-1.15,-.20,e*.56,-.02,.13,.24,IRON2,7+e,plates=[(.06,.46,.04,.96),(.54,.94,.04,.96)],lit=[(.35,.65,.06,.12,SIGNAL,2.)]) for e in (1,-1)];box(-1.1,.10,0,-.44,.36,.12,DEEP,5)
 if i==3:heavy(-.75,.0,2.7,1.05,T);[box(-1.55,-.10,e*.66,.0,.16,.34,IRON2,7+e,plates=[(.05,.30,.04,.96),(.36,.62,.04,.96),(.68,.95,.04,.96)],lit=[(.08,.90,.05,.09,SIGNAL,2.)]) or barrel(-.10,1.75,.10,e*.52,-.16,'') for e in (1,-1)];box(-1.4,.15,0,-.52,.60,.14,DEEP,5)
# ---- drives: squat turbines, more thrust means more bells
@ware('g1010','g2010','g3210','g3310','g6900','engine')
def drive(i):
 bells=[[(0,0,.62)],[(0,.02,.72)],[(.46,0,.46),(-.46,0,.46)],[(.52,0,.54),(-.52,0,.54)],[(.50,-.20,.46),(-.50,-.20,.46),(0,.52,.46)],[(.50,-.34,.46),(-.50,-.34,.46),(.50,.50,.46),(-.50,.50,.46)]][i];col=FIRE
 for k,(y,z,r) in enumerate(bells):
  loft([(0,-.45,y,z,r*1.02,r*1.02),(.12,-.35,y,z,r*1.18,r*1.18),(.55,.35,y,z,r*1.20,r*1.20),(.85,.85,y,z,r*1.0,r*1.0),(1,1.02,y,z,r*.80,r*.80)],IRON2,10+k,n=2.6,plates=[(.14,.46,a,a+.13) for a in (.01,.18,.35,.52,.69,.86)]+[(.62,.90,a,a+.20,2) for a in (.02,.27,.52,.77)],t=.07*r/.5,lit=[(.50,.545,0,1,col,1.6+.3*i)])
  jet(-1.0,y,z,r,L=.75,glow=col,power=6);lathe([(1.0,r*.82),(1.08,r*.80),(1.08,r*.66),(.96,r*.60)],GREY,at=(0,y,z));lathe([(.97,r*.62),(.94,.002)],BLACK,at=(0,y,z))
  for b_ in range(9):a=b_*2*pi/9;wing([(0,1.03,y+.12*r*cos(a),z+.12*r*sin(a),.99,y+.12*r*cos(a+.5),z+.12*r*sin(a+.5),.012),(1,1.03,y+.62*r*cos(a),z+.62*r*sin(a),.97,y+.62*r*cos(a+.55),z+.62*r*sin(a+.55),.010)],GREY,40,core=False)
  orb(1.04,y,z,.15*r,mat=GREY)
 if i in (1,3,5):
  for y in (.0,) if i==1 else (.0,):box(-.15,.75,y,1.02 if i!=5 else .10,.20,.16,DEEP,22,plates=[(.1,.9,.05,.45)],lit=[(.3,.7,.22,.28,col,2)])
 if i>=2:box(-.25,.55,0,-.02,.28,.34,DEEP,23)
 zf=min(z-r*1.2 for y,z,r in bells)-.12;w=max(abs(y)+r*.75 for y,z,r in bells);box(-.45,.75,0,zf,w,.10,DEEP,24);[box(x-.1,x+.1,0,zf+.12,w*1.02,.12,IRON2,25) for x in (-.2,.55)]
# ---- shields: a heavy ring of emitters around a captive field
@ware('a01','a02','a03','b01','shield')
def field(i):
 n=(3,4,6,6,8)[i];R=(.86,.90,.94,.98,1.0)[i];col=ICE
 torus(-.30,R,.26,.24,IRON2,30+i,n=5,plates=[(k/n+.012,(k+1)/n-.012,a,b_) for k in range(n) for a,b_ in ((.04,.22),(.28,.47),(.53,.72),(.78,.97))],t=.055)
 if i>=2:torus(.42,R*.72,.15,.13,DEEP,36,n=5,plates=[(k/n+.02,(k+1)/n-.02,a,b_) for k in range(n) for a,b_ in ((.04,.46),(.54,.96))],t=.04)
 orb(0,0,.0 if i<2 else .06,.40+.03*i,col,.20+.03*i,squash=.94);torus(-.02,.46+.03*i,.03,.05,GREY,38,lines=False)
 for k in range(n):
  a=(k+.5)*2*pi/n;c,s=cos(a),sin(a);top=.36+.07*i
  wing([(0,c*(R+.20),s*(R+.20),-.34,c*(R-.12),s*(R-.12),-.34,.15),(.55,c*(R+.10),s*(R+.10),top*.55,c*(R-.20),s*(R-.20),top*.5,.13),(1,c*(R-.16),s*(R-.16),top+.12,c*(R-.44),s*(R-.44),top-.02,.05)],IRON2,50+k,plates=[(.05,.50,.06,.92),(.55,.95,.08,.90,2)],t=.03);orb(c*(R-.40),s*(R-.40),top+.02,.055,col,3.)
 torus(-.60,R*.62,.34,.09,DEEP,39,n=6,lines=False)
 if i>=3:
  for k in range(n):a=k*2*pi/n;orb(cos(a)*(R+.20),sin(a)*(R+.20),-.28,.05,col,2.5)
# ---- boosters: sealed charge in a clamp, the tool on top tells what it boosts
@ware('b-schaden','b-schild','b-ep','b-ehre')
def booster(i):
 col=(SIGNAL,ICE,FIRE,GOLD_)[i]
 post(0,0,-.72,.40,.60,.60,DEEP,60+i,n=7,plates=[(.04,.22,a,a+.20) for a in (.025,.275,.525,.775)]+[(.80,.97,a,a+.20) for a in (.025,.275,.525,.775)],t=.05)
 for a in range(4):
  c,s_=cos(a*pi/2),sin(a*pi/2);[lathe([(0,.075),(.52,.075)],BLACK,at=(c*.60-s_*u,s_*.60+c*u,-.42),pitch=pi/2,n=16,glow=tuple(q*.42 for q in col)) for u in (-.24,0,.24)]
 for a in range(4):
  c,s_=cos(a*pi/2+pi/4),sin(a*pi/2+pi/4);post(c*.80,s_*.80,-.86,.52,.17,.17,IRON2,64+a,n=6,plates=[(.05,.30,.02,.98),(.36,.66,.02,.98),(.72,.96,.02,.98)],t=.035)
 post(0,0,-.98,-.76,.84,.84,IRON2,66,n=8,plates=[(.1,.9,a,a+.2) for a in (.025,.275,.525,.775)]);post(0,0,.36,.50,.72,.72,IRON2,67,n=8)
 if i==0:barrel(-.30,1.35,.17,0,.62,'');box(-.62,-.12,0,.62,.26,.22,IRON2,67,plates=[(.1,.9,.04,.46)])
 if i==1:torus(.62,.46,.12,.11,IRON2,68,plates=[(k/6+.02,(k+1)/6-.02,.05,.45) for k in range(6)]);orb(0,0,.62,.24,col,.3)
 if i==2:
  lathe([(0,.10),(.12,.34),(.30,.62),(.36,.66),(.33,.60),(.20,.34),(.12,.02)],GREY,at=(0,0,.40),pitch=1.15,n=48);orb(.16,0,.78,.08,col,4.)
 if i==3:
  for e in (1,-1):
   for k in range(3):wing([(0,.12,e*.08,.36,-.14,e*.08,.36,.06),(.6,.10,e*(.34+.10*k),.86-.18*k,-.10,e*(.32+.10*k),.84-.18*k,.05),(1,.0,e*(.62+.06*k),1.26-.34*k,-.04,e*(.60+.06*k),1.24-.34*k,.01)],LIGHT,70+k,plates=[(.05,.9,.06,.90)],t=.02)
  orb(.10,0,.62,.17,col,1.2)
# ---- repair robots, loader, cloak
@ware('repair','rep2','rep3')
def robot(i):
 legs=(4,6,6)[i];k=(.9,1.,1.08)[i]
 loft([(0,-.70*k,0,.05,.30,.22),(.3,-.35*k,0,.12,.52,.36),(.7,.35*k,0,.10,.48,.34),(1,.72*k,0,.0,.26,.20)],IRON2,80+i,n=3.2,plates=SIDE,t=.06);eye(.74*k,0,.0,.17,ICE)
 for j in range(legs):
  e=1 if j%2 else -1;x=((j//2)-(legs//2-1)/2)*.46;P=[(x,e*.42,.05),(x*1.35,e*.82,.42),(x*1.7,e*1.12,-.55)]
  for a,b_ in zip(P,P[1:]):loft([(0,*a,.075,.075),(.5,*[(u+v)/2 for u,v in zip(a,b_)],.095,.085),(1,*b_,.05,.05)],DEEP if a is P[0] else IRON2,83+j,n=3,plates=[(.15,.85,.05,.45)],t=.03)
  orb(*P[1],.10,mat=GREY)
 if i>0:
  for y in (.24,-.24):loft([(0,-.1,y,.46,.09,.09),(.5,.35,y*1.4,.80,.08,.08),(1,.95,y*.8,.52,.05,.05)],GREY,90,n=3);orb(.98,y*.8,.50,.06,FIRE,4.)
 if i>1:box(-.62,.05,0,.56,.30,.16,DEEP,91,plates=[(.1,.9,.05,.45)],lit=[(.25,.75,.21,.29,ICE,2.2)]);jet(-.98,.22,.10,.17,L=.3,sides=(1,-1),glow=ICE)
@ware('rok')
def loader(i):
 launcher(.0,0,-.05,5,1.35,(.05,.05,.05),'',(1,));box(-1.05,1.0,0,-.25,.78,.16,DEEP,92);box(-1.25,-.75,0,.10,.50,.34,IRON2,93,plates=SIDE[:6],lit=[(.35,.65,.20,.30,FIRE,2.4)]);sled(1.1,.6,-.55)
@ware('tarn')
def cloak(i):
 post(0,0,-.70,.62,.46,.62,DEEP,94,n=5,plates=[(.05,.46,.02,.23),(.05,.46,.27,.48),(.05,.46,.52,.73),(.05,.46,.77,.98),(.54,.95,.02,.23),(.54,.95,.27,.48),(.54,.95,.52,.73),(.54,.95,.77,.98)],t=.08,lit=[(.485,.515,0,1,VIOLET,2.6)])
 for a in range(4):
  c,s=cos(a*pi/2),sin(a*pi/2);wing([(0,c*.70,s*.86,-.72,c*.5,s*.62,-.72,.08),(.6,c*.74,s*.90,.30,c*.54,s*.66,.30,.07),(1,c*.52,s*.62,.98,c*.40,s*.48,.92,.02)],IRON2,95+a,plates=[(.04,.46,.06,.92),(.50,.95,.06,.92,2)],t=.03)
 post(0,0,-.92,-.70,.70,.84,DEEP,99,n=5);orb(0,0,.70,.16,VIOLET,2.)
# ---- ammunition: magazines, the light has the colour of the shot
@ware('ammo','mcb25','mcb50','sab')
def magazine(i):
 col=(SIGNAL,(.012,.09,1.),GRASS,(.10,.62,1.))[i];n=(2,3,3,4)[i];h=(.95,1.05,1.40,1.20)[i];W=n*.25+.10
 for k in range(n):
  y=(k-(n-1)/2)*.50
  lathe([(0,.19),(h,.19)],BLACK,at=(0,y,-.42),pitch=pi/2,n=30,glow=tuple(q*.40 for q in col));lathe([(h*.92,.22),(h*1.02,.22),(h*1.10,.13),(h*1.18,.13),(h*1.18,.002)],GREY,at=(0,y,-.42),pitch=pi/2,n=30)
  for q in np.linspace(.12,.80,5 if i<2 else 7):lathe([(h*q-.03,.19),(h*q-.03,.235),(h*q+.03,.235),(h*q+.03,.19)],GREY,at=(0,y,-.42),pitch=pi/2,n=30)
 box(-.42,.42,0,-.52,W,.13,IRON2,110,plates=[(.06,.94,.03,.47)]);box(-.32,.32,0,-.42+h*.90,W-.02,.09,IRON2,111,plates=[(.08,.92,.04,.46)])
 for e in (1,-1):
  box(-.20,.20,e*(W+.03),-.42+h*.40,.08,h*.56,IRON2,112,plates=[(.1,.9,.04,.96)])
  for x in (.30,-.30):post(x,e*(W-.06),-.46,-.42+h*.94,.06,.06,DEEP,114,n=8)
 for k in range(n-1):
  y=(k+.5-(n-1)/2)*.50;[post(x,y,-.46,-.42+h*.94,.035,.035,GREY,115,n=8,lines=False) for x in (.24,-.24)]
@ware('r310','plt26','plt21')
def missile_(i):
 L=(1.25,1.45,1.6)[i];r=(.20,.24,.28)[i];z=.05;red=(.13,.012,.010)
 loft([(0,-L,0,z,r*.82,r*.82),(.06,-L*.9,0,z,r,r),(.62,L*.22,0,z,r,r),(.80,L*.58,0,z,r*.86,r*.86),(.94,L*.90,0,z,r*.36,r*.36),(1,L,0,z,.02,.02)],LIGHT,120+i,n=2,tint=red,plates=[(.05,.24,a,a+.22,2) for a in (.01,.26,.51,.76)]+[(.27,.50,a,a+.22) for a in (.01,.26,.51,.76)]+[(.67,.985,a,a+.23,1) for a in (.01,.26,.51,.76)],t=.03,lit=[(.53,.55,0,1,FIRE,1.6)]*(1 if i else 0));jet(-L-.12,0,z,r*.8,L=.3)
 for m in range(4):
  a=pi/4+m*pi/2;c,s=cos(a),sin(a);wing([(0,-L*.45,c*r,z+s*r,-L*.98,c*r,z+s*r,.05),(1,-L*.80,c*r*2.6,z+s*r*2.6,-L*1.08,c*r*2.6,z+s*r*2.6,.02)],IRON2,124+m,plates=[(.08,.92,.08,.90)],t=.02)
  if i:wing([(0,L*.30,c*r,z+s*r,L*.06,c*r,z+s*r,.035),(1,L*.12,c*r*1.9,z+s*r*1.9,L*.0,c*r*1.9,z+s*r*1.9,.012)],IRON2,128+m)
 if i==2:[loft([(0,-L*.85,e*r*1.35,z,.09,.09),(.8,L*.05,e*r*1.35,z,.09,.09),(1,L*.2,e*r*1.2,z,.02,.02)],DEEP,132,n=2) for e in (1,-1)]
# ---- drones. Every level bolts something on.
def flax(v):
 """Scout drone: a riveted hex wedge with one eye."""
 T=(.05,.05,.05);c=FIRE
 loft([(0,-.62,0,0,.26,.24),(.25,-.38,0,.02,.42,.36),(.65,.25,0,.0,.40,.34),(1,.62,0,-.02,.26,.23)],DEEP if v<2 else IRON2,140,n=3.4,plates=None if v<2 else SIDE,t=.06);eye(.62,0,-.02,.20,c,4+v*.4);jet(-.80,0,0,.20,L=.3,glow=c)
 if v>=3:[box(-.45,.30,e*.50,-.05,.10,.13,DEEP,141,plates=[(.1,.9,.05,.45)]) or jet(-.62,e*.50,-.05,.10,L=.2,glow=c) for e in (1,-1)]
 if v>=3: # sensor masts and a raised back
  box(-.42,.10,0,.42,.15,.12,IRON2,142,plates=[(.1,.9,.05,.45)],lit=[(.25,.75,.21,.29,c,2.2)]);[loft([(0,-.30,e*.10,.48,.040,.040),(.6,-.62,e*.26,.92,.028,.028),(1,-.78,e*.34,1.16,.012,.012)],LIGHT,148,n=2,lines=False) or orb(-.79,e*.345,1.18,.045,c,3.) for e in (1,-1)]
 if v>=4:[barrel(.05,.95,.055,e*.50,-.06,'') for e in (1,-1)]
 if v>=5:[wing([(0,.30,e*.40,.18,-.40,e*.40,.18,.07),(.6,.10,e*.86,.42,-.50,e*.80,.42,.05),(1,-.35,e*1.15,.52,-.62,e*1.12,.52,.015)],IRON2,143,plates=[(.05,.52,.06,.92),(.58,.95,.08,.90,2)],t=.03) for e in (1,-1)]
 if v>=6:
  [wing([(0,.15,e*.36,-.20,-.35,e*.36,-.20,.07),(.55,.45,e*.95,-.38,-.05,e*.86,-.38,.06),(1,1.25,e*.80,-.42,1.10,e*.74,-.42,.012)],LIGHT,145,plates=[(.04,.46,.06,.92),(.52,.96,.08,.90,2)],t=.03) for e in (1,-1)];wing([(0,-.05,0,.32,-.55,0,.32,.05),(1,-.55,0,.95,-.80,0,.95,.012)],IRON2,147,plates=[(.06,.94,.08,.90)],t=.02)
def iris(v):
 """War drone: flat split disc, two eyes, blades that unfold."""
 c=ICE;m=DEEP if v<2 else IRON2
 for e in (1,-1):loft([(0,-.66,e*.24,0,.16,.16),(.3,-.35,e*.32,.02,.30,.27),(.7,.30,e*.30,.0,.28,.24),(1,.66,e*.20,-.03,.15,.14)],m,150,n=3,plates=None if v<2 else SIDE,t=.05);eye(.66,e*.20,-.03,.12,c,5+v*.4);jet(-.82,e*.24,0,.14,L=.25,glow=c)
 orb(-.05,0,.10,.20,c,.18+.05*v,squash=1.5);torus(.05,.33,.05,.06,GREY,151,lines=False)
 if v>=3:[loft([(0,-.45,e*.62,.0,.06,.10),(.5,-.05,e*.72,.02,.10,.15),(1,.40,e*.60,.0,.04,.06)],DEEP,152,n=3,plates=[(.1,.9,.05,.45)],t=.03) for e in (1,-1)]
 if v>=3:[loft([(0,.45,e*.44,.12,.05,.05),(.5,.86,e*.58,.20,.045,.045),(1,1.20,e*.44,.10,.012,.012)],LIGHT,158,n=2.4,lines=False) or orb(1.20,e*.44,.10,.04,c,3.) for e in (1,-1)];box(-.40,.16,0,.36,.13,.09,IRON2,159,plates=[(.1,.9,.05,.45)],lit=[(.2,.8,.21,.29,c,2.2)])
 if v>=4:[wing([(0,.05,e*.55,.02,-.50,e*.55,.02,.07),(.6,-.30,e*1.0,-.12,-.75,e*.92,-.12,.05),(1,-.90,e*1.28,-.24,-1.05,e*1.24,-.24,.012)],IRON2,153,plates=[(.05,.50,.06,.92),(.56,.95,.08,.90,2)],t=.03) for e in (1,-1)]
 if v>=5:[wing([(0,.35,e*.52,.08,-.10,e*.52,.08,.06),(.6,.35,e*1.0,.26,-.05,e*.92,.26,.05),(1,.05,e*1.35,.34,-.10,e*1.31,.34,.012)],LIGHT,155,plates=[(.05,.50,.06,.92),(.56,.95,.08,.90)],t=.03) for e in (1,-1)]
 if v>=6:
  barrel(.10,1.15,.085,0,-.12,'');[wing([(0,-.10,e*.18,.30,-.55,e*.18,.30,.05),(1,-.75,e*.50,.92,-.95,e*.48,.92,.012)],IRON2,157,plates=[(.05,.48,.06,.92),(.54,.95,.08,.90,2)],t=.025) for e in (1,-1)]
def apis(v):
 """Ninth drone, a steel wasp: head, waist, ringed abdomen with the gun as its sting."""
 c=GOLD_;m=DEEP if v<2 else IRON2
 loft([(0,.12,0,.05,.12,.12),(.4,.42,0,.08,.34,.30),(1,.80,0,.0,.18,.17)],m,160,n=3,plates=None if v<2 else [(.25,.62,.03,.23),(.25,.62,.27,.47),(.68,.96,.05,.45)],t=.05);eye(.78,0,.0,.15,c,5)
 loft([(0,-.92,0,-.10,.10,.10),(.3,-.70,0,-.04,.32,.30),(.65,-.32,0,.05,.40,.37),(1,.10,0,.05,.14,.14)],m,161,n=2.4,plates=None if v<2 else [(a,a+.17,p,q) for a in (.10,.32,.54,.76) for p,q in ((.02,.23),(.27,.48),(.52,.98))],t=.05,lit=[(a,a+.03,0,.5,c,1.5) for a in ((.285,.505,.725) if v>=2 else (.505,))]);jet(-1.05,0,-.10,.12,L=.22,glow=c)
 if v>=3:[loft([(0,x,e*.25,-.12,.045,.045),(.5,x+.05,e*.58,.02,.05,.05),(1,x+.10,e*.72,-.42,.02,.02)],GREY,162,n=3) for e in (1,-1) for x in (-.05,.22,.45)]
 if v>=4:[wing([(0,.25,e*.10,.34,-.05,e*.10,.34,.04),(.6,.0,e*.95,.66,-.50,e*.80,.62,.03),(1,-.45,e*1.45,.72,-.75,e*1.34,.70,.010)],LIGHT,164,plates=[(.05,.50,.06,.92),(.55,.95,.08,.90)],t=.02) for e in (1,-1)]
 if v>=5:[wing([(0,.0,e*.10,.32,-.26,e*.10,.32,.035),(.6,-.48,e*.75,.52,-.90,e*.58,.50,.028),(1,-1.05,e*1.02,.56,-1.25,e*.92,.54,.010)],IRON2,166,plates=[(.05,.50,.06,.92),(.55,.95,.08,.90,2)],t=.02) for e in (1,-1)]
 if v>=6:barrel(-.05,1.35,.075,0,-.34,'');box(-.50,.10,0,-.36,.14,.12,DEEP,168);[wing([(0,.74,e*.12,.05,.62,e*.20,.05,.03),(.6,1.05,e*.30,.0,.95,e*.34,.0,.03),(1,1.32,e*.10,-.05,1.27,e*.13,-.05,.008)],GREY,169,core=False) for e in (1,-1)]
def zeus(v):
 """Tenth drone: storm anvil, three prongs, sparks between them."""
 c=VIOLET;m=DEEP if v<2 else IRON2
 box(-.60,.35,0,0,.38,.34,m,170,n=4,plates=None if v<2 else SIDE,t=.06);eye(.36,0,.0,.22,c,4);[jet(-.76,e*.18,0,.15,L=.25,glow=c) for e in (1,-1)]
 if v>=3:[box(-.50,.15,e*.52,.0,.13,.22,DEEP,171,plates=[(.1,.9,.05,.45)],lit=[(.35,.65,.22,.28,c,2.)]) for e in (1,-1)]
 if v>=4:[wing([(0,.20,e*.52,.0,-.35,e*.52,.0,.09),(.5,.75,e*.78,.02,.25,e*.66,.02,.07),(1,1.30,e*.50,.0,1.15,e*.46,.0,.015)],LIGHT,172,plates=[(.05,.46,.06,.92),(.52,.95,.08,.90,2)],t=.03) for e in (1,-1)]
 if v>=5:wing([(0,.10,0,.30,-.50,0,.30,.09),(.5,.45,0,.72,-.05,0,.62,.07),(1,1.05,0,.80,.90,0,.76,.015)],LIGHT,174,plates=[(.05,.46,.06,.92),(.52,.95,.08,.90,2)],t=.03);[orb(1.18,e*.47,.02,.05,c,4) for e in (1,-1)];orb(.93,0,.78,.05,c,4)
 if v>=6:[wing([(0,-.10,e*.60,.10,-.50,e*.60,.10,.06),(.6,-.50,e*1.05,.42,-.90,e*.98,.42,.045),(1,-1.0,e*1.22,.86,-1.15,e*1.20,.86,.012)],IRON2,176,plates=[(.05,.50,.06,.92),(.56,.95,.08,.90)],t=.03) for e in (1,-1)];barrel(.30,1.05,.08,0,-.26,'')
for f in (flax,iris,apis,zeus):
 for v in range(1,7):WARE[f.__name__+'-'+str(v)]=((lambda g:lambda i:g(i+1))(f),v-1,dict(drone=1))
# ---- pictures
def frame(ids):
 """Common size for a family: largest distance from the turning axis."""
 r=0
 for o in werft.S.objects:
  if o.type=='MESH':n=len(o.data.vertices);v=np.empty(n*3,F);o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);r=max(r,float(np.hypot(v[:,0],v[:,1]).max()));lo,hi=v[:,2].min(),v[:,2].max();ids.append((lo,hi))
 return r,min(a for a,_ in ids),max(b_ for _,b_ in ids)
def setup(id,samples=24,tilt=.5):
 f,i,kw=WARE[id];rig=scene(samples);f(i);r,lo,hi=frame([]);S=werft.S;cam=S.camera;el=asin(tilt if not kw.get('drone') else .7);z=(lo+hi)/2;D=60;cam.location=(-cos(el)*D,0,sin(el)*D+z);cam.rotation_euler=(pi/2-el,0,-pi/2)
 need=max(2*r,2*(r*sin(el)+(hi-lo)/2*cos(el)));cam.data.ortho_scale=3.35 if kw.get('drone') else need*1.04;S.view_settings.exposure=1.0;return rig
def main():
 import time
 from PIL import Image
 job=sys.argv[1];t0=time.time();root=here_+'/../assets'
 if job=='blatt':
  out,size,ids=sys.argv[2],int(sys.argv[3]),sys.argv[4:];c=int(os.getenv('COLS',6));ims=[]
  for id in ids:rig=setup(id);turn(rig,float(os.getenv('VIEW',25)));shoot(size,'/tmp/w.png');ims.append(Image.open('/tmp/w.png').convert('RGBA'));print(id,round(time.time()-t0),flush=True)
  o=Image.new('RGBA',(size*c,size*((len(ims)+c-1)//c)),(33,39,46,255));[o.alpha_composite(im,(i%c*size,i//c*size)) for i,im in enumerate(ims)];o.convert('RGB').save(out)
 if job=='drehen':views(sys.argv[2:] or list(WARE))
 if job=='drohnen':swarm()
def views(ids,cell=256):
 """Turning sheets. All views of a thing stand far apart in one scene and are printed in one go, light and camera stay."""
 import time
 from mathutils import Vector,Euler
 root=here_+'/../assets';os.makedirs(root+'/dreh',exist_ok=True);t0=time.time();b=werft.b
 from PIL import Image
 for id in ids:
  n=32 if WARE[id][2].get('drone') else 64;rig=setup(id,14);S=werft.S;cam=S.camera;w=cam.data.ortho_scale;q=[o for o in S.objects if o.type=='MESH'];b.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in q];b.context.view_layer.objects.active=q[0];b.ops.object.join();body=b.context.view_layer.objects.active;turn(rig,0)
  for o in [o for o in S.objects if o.type=='LIGHT']: # the same light for every view: parallel, with the old strength and softness
   d=o.location.length;L=b.data.lights.new(o.name,'SUN');L.energy=o.data.energy/(pi*d*d);L.angle=o.data.size/d;L.color=o.data.color;o2=b.data.objects.new(o.name,L);o2.rotation_euler=o.rotation_euler;S.collection.objects.link(o2);b.data.objects.remove(o)
  M=Euler(cam.rotation_euler).to_matrix();right,up,back=M.col[0],M.col[1],M.col[2]
  cols,rows=8,n//8
  def place_(o,i,c,r):o.rotation_euler=(0,0,-i*2*pi/n);o.location=right*((i%c-(c-1)/2)*w)+up*(((r-1)/2-i//c)*w)-back*(140*((i*7)%64))
  for i in range(n):
   o=body if i==0 else b.data.objects.new('v',body.data)
   if i:S.collection.objects.link(o)
   place_(o,i,cols,rows)
  cam.data.ortho_scale=w*cols;cam.data.clip_end=20000;S.render.resolution_x,S.render.resolution_y=cols*cell,rows*cell;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath='/tmp/%s.png'%id;b.ops.render.render(write_still=True)
  Image.open('/tmp/%s.png'%id).save(root+'/dreh/'+id+'.webp',quality=82,alpha_quality=80,method=5)
  for o in S.objects:o.hide_render=o.type=='MESH' and o!=body
  body.location=(0,0,0);body.rotation_euler=(0,0,-.39*2*pi);cam.data.ortho_scale=w;shoot(384,'/tmp/b.png');Image.open('/tmp/b.png').convert('RGBA').save(root+'/module/'+id+'.webp',quality=90,method=6);print(id,'fertig',round(time.time()-t0),'s',flush=True)
def swarm(cell=96,n=32):
 """All drones for the flight view: one row per kind and level."""
 from PIL import Image
 root=here_+'/../assets/dreh/';sh={};view=lambda id,v:(sh.get(id) or sh.setdefault(id,Image.open(root+id+'.webp').convert('RGBA'))).crop((v%8*256,v//8*256,v%8*256+256,v//8*256+256));ids=[k for k in WARE if WARE[k][2].get('drone')];o=Image.new('RGBA',(n*cell,len(ids)*cell))
 for r,id in enumerate(ids):
  for v in range(n):o.paste(view(id,v).resize((cell,cell),Image.LANCZOS),(v*cell,r*cell))
 o.save(here_+'/../assets/ships/drohnen.webp',quality=86,method=6);print(ids)
here_=os.path.dirname(os.path.abspath(__file__))
if __name__=='__main__':main()
