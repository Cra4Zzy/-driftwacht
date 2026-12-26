"""Everything else in the shop: drives, shields, boosters, extras, ammunition and rockets, from single hard parts. Own designs.
python3 art/regal.py blatt out.png size id ...   contact sheet
python3 art/regal.py drehen id ...               turning views and shop picture, afterwards art/dreh-weg.py id ..."""
import ware,laden
from hart import *
from laden import kern,naht,heck,platte,linse,sek,ROT,GLUT,BLAU,GOLD,LILA
W_=((.175,.180,.188),.28,.42,1.);G_=((.066,.070,.078),.55,.38,1.);D_=laden.D_;GRUEN=(.02,.62,.08);EIS=(.03,.42,.85)
hell=lambda c,p=1.5,w=.03:tuple(v*p+w for v in c)
def bogen(h,r0,r1,l0,l1,a0,a1,mat,bev=.010,ax='x',o=(0,0,0),k=4,r1b=None,r0b=None,**q):
 """Piece of a ring, r0 to r1, from l0 to l1 along the axis. r1b, r0b: radii at the far end."""
 t=np.linspace(a0,a1,k+1);P=(lambda r,a,l:(o[0]+l,o[1]+cos(a)*r,o[2]+sin(a)*r)) if ax=='x' else (lambda r,a,l:(o[0]+cos(a)*r,o[1]+sin(a)*r,o[2]+l))
 h.prism([P(r1,a,l0) for a in t]+[P(r0,a,l0) for a in t[::-1]],[P(r1b or r1,a,l1) for a in t]+[P(r0b or r0,a,l1) for a in t[::-1]],mat,bev,**q)
def kranz(h,n,r0,r1,l0,l1,mats,gap=.05,off=0.,**q):
 for i in range(n):a=(i+off)*2*pi/n;bogen(h,r0,r1,l0,l1,a+gap,a+2*pi/n-gap,mats[i%len(mats)],**q)
def reif(h,r0,r1,l0,l1,mat,ax='z',o=(0,0,0),bev=.008,**q):
 for i in range(2):bogen(h,r0,r1,l0,l1,i*pi,(i+1)*pi,mat,bev,ax=ax,o=o,k=18,**q)
def saeule(h,x,y,z0,z1,r,col,bars=6,R=1.7,rings=3,p=1.7,fat=False):
 """Upright burning cell in a cage."""
 h.turn((x,y,z0),(x,y,z1),[(0,r),(1,r)],NACHT,20,.0,slot=3,glow=hell(col,p))
 for k in range(bars):a=(k+.5)*2*pi/bars;c,s=cos(a)*r*R,sin(a)*r*R;h.beam((x+c,y+s,z0-.02),(x+c,y+s,z1+.02),r*.34,r*.40,G_,up=(cos(a),sin(a),0),bev=.005)
 for i in range(rings):
  z=z0+(z1-z0)*(i+1)/(rings+1)
  if fat:reif(h,r*1.1,r*2.0,z-r*.26,z+r*.26,G_,o=(x,y,0));reif(h,r*1.5,r*2.06,z-r*.10,z+r*.10,NACHT,o=(x,y,0),bev=0,slot=3,glow=hell(col,p))
  else:h.turn((x,y,z-r*.2),(x,y,z+r*.2),[(0,r*1.4),(1,r*1.4)],KUPFER if i%2 else BLANK,20,.004)
def bolzen(h,x,y,z,r,ax=(0,0,1),mat=BLANK):p=np.array([x,y,z],float);h.turn(p,p+np.array(ax)*r*.9,[(0,r),(1,r*.85)],mat,6,.0)
# ---- drives
def turbine(h,y,z,r,c,L=1.,hot=1.):
 """Engine along x: fan in front, open burning chamber in the middle, folding nozzle behind."""
 X=lambda v:v*L;o=(0,y,z)
 h.turn((X(-.62),y,z),(X(.80),y,z),[(0,r*.62),(.3,r*.58),(.36,r*.40),(.62,r*.40),(.68,r*.66),(1,r*.72)],D_,30)
 # intake: lip, blades, spinner
 kranz(h,3,r*.86,r*1.10,X(.70),X(.88),(W_,),gap=.03,ax='x',o=o,k=9,r1b=r*1.0,bev=.014);h.turn((X(.72),y,z),(X(.73),y,z),[(0,r*.86),(1,r*.86)],NACHT,28,.0)
 for k in range(14):
  a=k*2*pi/14;P=lambda q,a,x:np.array([X(x),y+cos(a)*r*q,z+sin(a)*r*q]);h.prism([P(.22,a,.74),P(.86,a,.74),P(.86,a+.30,.82),P(.22,a+.5,.82)],[P(.22,a,.752),P(.86,a,.752),P(.86,a+.30,.832),P(.22,a+.5,.832)],STAHL if k%2 else BLANK,.004)
 h.turn((X(.74),y,z),(X(.96),y,z),[(0,r*.26),(.5,r*.20),(1,r*.03)],W_,22)
 # armour in front, burning chamber, armour behind
 kranz(h,6,r*.70,r*1.12,X(.22),X(.68),(W_,W_,G_),gap=.045,ax='x',o=o,r1b=r*1.08,bev=.014);kranz(h,6,r*.74,r*1.17,X(.36),X(.46),(OXID,G_),gap=.10,ax='x',o=o,bev=.006)
 for k in range(6):a=(k+.5)*pi/3;q=np.array([X(.56),y+cos(a)*r*1.10,z+sin(a)*r*1.10]);h.box(q,.13,.10*r/.5,.035,G_,((np.array([1.,0,0]),np.array([0,-sin(a),cos(a)]),np.array([0,cos(a),sin(a)]))),.008);bolzen(h,X(.28),y+cos(a)*r*1.11,z+sin(a)*r*1.11,.020,(0,cos(a),sin(a)))
 h.turn((X(-.14),y,z),(X(.20),y,z),[(0,r*.60),(1,r*.60)],NACHT,30,.0,slot=3,glow=hell(c,1.5*hot,.02))
 for k in range(10):a=k*pi/5;h.beam((X(-.18),y+cos(a)*r*.86,z+sin(a)*r*.86),(X(.24),y+cos(a)*r*.86,z+sin(a)*r*.86),r*.13,r*.20,G_ if k%5 else W_,up=(0,cos(a),sin(a)),bev=.008)
 for x in (-.03,.09):reif(h,r*.62,r*.76,X(x)-.014,X(x)+.014,KUPFER,ax='x',o=o,bev=.004)
 kranz(h,5,r*.66,r*1.08,X(-.50),X(-.18),(W_,G_,W_),gap=.05,off=.3,ax='x',o=o,r1b=r*1.14,bev=.014)
 # nozzle flaps
 for k in range(9):
  a=k*2*pi/9;P=lambda q,a,x:(X(x),y+cos(a)*r*q,z+sin(a)*r*q);w=.31;h.prism([P(.80,a-w,-.48),P(.80,a+w,-.48),P(.60,a+w*.92,-.86),P(.60,a-w*.92,-.86)],[P(.94,a-w,-.48),P(.94,a+w,-.48),P(.69,a+w*.92,-.86),P(.69,a-w*.92,-.86)],STAHL if k%2 else G_,.007);h.beam(P(1.0,a,-.46),P(.73,a,-.76),r*.10,r*.08,BLANK,up=(0,cos(a),sin(a)),bev=.004)
 h.turn((X(-.66),y,z),(X(-.68),y,z),[(0,r*.66),(1,r*.64)],NACHT,28,.0,slot=3,glow=hell(c,1.3*hot,.02));h.turn((X(-.68),y,z),(X(-.74),y,z),[(0,r*.40),(1,r*.26)],NACHT,24,.0,slot=3,glow=hell(c,2.4*hot,.12))
def antrieb(i):
 h=Hart(100+i);c=GLUT if i<4 else BLAU if i==5 else GOLD
 T=[[(0,0,.52)],[(0,0,.56)],[(.47,0,.42),(-.47,0,.42)],[(.50,0,.46),(-.50,0,.46)],[(.46,-.24,.41),(-.46,-.24,.41),(0,.52,.41)],[(.44,-.42,.40),(-.44,-.42,.40),(.44,.42,.40),(-.44,.42,.40)]][i];L=(1.05,1.2,1.15,1.3,1.25,1.35)[i]
 for y,z,r in T:turbine(h,y,z,r,c,L,(.9,1.,1.,1.1,1.1,1.2)[i])
 if i<2:
  h.box((.05,0,.52+.06*i),.62,.26,.15,W_,bev=.022);h.box((.05,0,.67+.06*i),.40,.14,.05,G_,bev=.010);naht(h,(-.10,0,.735+.06*i),(.20,0,.735+.06*i),.03,c,1.5)
  for e in (1,-1):
   h.e=e;h.pipe([(.55,.36,.36),(.35,.56,.40),(-.1,.60,.36),(-.45,.46,.30)],.034,KUPFER);h.pipe([(.5,.44,.22),(.2,.64,.24),(-.3,.60,.20),(-.5,.48,.16)],.022,BLANK)
   if i==1:h.turn((-.62,.76,-.02),(.52,.76,-.02),[(0,.09),(.10,.15),(.85,.15),(1,.06)],W_,22);h.turn((-.30,.76,-.02),(.10,.76,-.02),[(0,.154),(1,.154)],NACHT,22,.0,slot=3,glow=hell(c,1.2));[h.turn((x-.025,.76,-.02),(x+.025,.76,-.02),[(0,.175),(1,.175)],G_,22,.006) for x in (-.36,-.17,.0,.14)];h.box((.0,.62,-.08),.30,.14,.12,D_)
  h.e=1
 else:
  ys=max(abs(q[0]) for q in T);z0=min(q[1] for q in T);z1=max(q[1] for q in T)
  if i<4:h.box((.05,0,-.17),.90,.24,.34,D_,bev=.02);h.box((.05,0,.17),.70,.30,.14,W_,bev=.022);h.box((.05,0,.31),.44,.18,.05,G_,bev=.010);naht(h,(-.12,0,.37),(.22,0,.37),.032,c,1.5)
  if i==3:
   for e in (1,-1):h.e=e;platte(h,[(.55,1.0,.20),(-.30,1.0,.20),(-.62,1.02,-.06),(-.30,1.0,-.26),(.55,1.0,-.26)],(0,.08,0),W_,.016);h.box((.10,1.045,-.10),.42,.02,.12,NACHT,slot=3,glow=hell(c,1.1),bev=0);[h.box((-.04+.13*k,1.05,-.12),.035,.05,.16,G_) for k in range(4)]
   h.e=1;h.pipe([(.5,-.3,.38),(.3,0,.50),(-.2,0,.50),(-.45,.25,.36)],.036,KUPFER)
  if i>=4:
   zc=(z0+z1)/2;h.turn((-.50,0,zc),(.60,0,zc),[(0,.12),(.08,.17),(.92,.17),(1,.10)],D_,24);h.turn((-.36,0,zc),(.44,0,zc),[(0,.185),(1,.185)],NACHT,24,.0,slot=3,glow=hell(c,1.3));[h.turn((x-.03,0,zc),(x+.03,0,zc),[(0,.215),(1,.215)],G_,24,.006) for x in (-.30,-.12,.06,.24,.42)]
   for y,z,r in T:
    d=np.array([0,-y,zc-z]);n=np.linalg.norm(d);d=d/(n+1e-9);a=np.array([0,y,z])+d*r*1.02;q=np.array([0,0,zc])-d*.18
    for x in (-.30,.42):h.beam(a+(x,0,0),q+(x,0,0),.12,.14,W_,up=(1,0,0),bev=.014)
   for e in (1,-1):h.e=e;platte(h,[(.42,ys+.42,z0+.24),(-.36,ys+.42,z0+.24),(-.50,ys+.42,z0-.18),(.30,ys+.42,z0-.18)],(0,.07,0),W_,.016);naht(h,(-.26,ys+.465,z0+.04),(.24,ys+.465,z0+.04),.040,c,1.4);h.pipe([(.5,ys-.05,z0+.40),(.2,ys+.34,z0+.46),(-.2,ys+.34,z0+.44),(-.5,ys,z0+.36)],.030,KUPFER)
   h.e=1;h.box((.05,0,z1+(.40 if i==4 else .0)),.60,.30,.10,W_,bev=.02) if i==4 else [h.beam((x,-.44,.86),(x,.44,.86),.14,.09,W_,bev=.016) for x in (-.28,.44)]
 h.flush()
# ---- shields
def schild(i):
 """Field generator: armoured ring, burning core in a cage, claws that hold the field."""
 h=Hart(120+i);n=(3,4,5,6,8)[i];c=EIS if i<3 else BLAU;R=(.86,.90,.94,.98,1.02)[i];r=.30+.025*i
 kranz(h,n*2,R*.66,R,-.44,-.20,(W_,G_),gap=.035,ax='z',bev=.016,r1b=R*.97);kranz(h,n,R*.70,R*.93,-.20,-.13,(G_,),gap=.12,ax='z',bev=.008);reif(h,R*.60,R*.68,-.40,-.14,D_);reif(h,R*.62,R*.665,-.145,-.115,NACHT,bev=0,slot=3,glow=hell(c,1.5))
 h.turn((0,0,-.52),(0,0,-.30),[(0,.30),(.3,.44),(1,.40)],D_,36);[h.beam((cos(a)*.34,sin(a)*.34,-.36),(cos(a)*R*.68,sin(a)*R*.68,-.33),.10,.09,G_,bev=.010) for a in np.arange(n)*2*pi/n+pi/n]
 # core
 t=np.linspace(-pi/2,pi/2,15);z=.04;h.turn((0,0,z-r),(0,0,z+r),[((sin(q)+1)/2,max(.004,cos(q)*r)) for q in t],NACHT,30,.0,slot=3,glow=hell(c,.34+.05*i,.012))
 h.turn((0,0,-.34),(0,0,-.16),[(0,.26),(.6,.22),(1,.16)],W_,30)
 for k in range(6):
  a=k*pi/3+pi/6;P=[(cos(a)*cos(q)*r*1.10,sin(a)*cos(q)*r*1.10,z+sin(q)*r*1.10) for q in np.linspace(-1.35,1.35,11)];h.pipe(P,.018+.002*i,BLANK if k%2 else KUPFER)
 reif(h,r*1.04,r*1.22,z-.03,z+.03,G_);h.turn((0,0,z+r*1.02),(0,0,z+r*1.28),[(0,.12),(.5,.12),(1,.05)],W_,22)
 # claws
 H=(.34,.42,.50,.58,.66)[i]
 for k in range(n):
  a=k*2*pi/n;u=np.array([cos(a),sin(a),0]);v=np.array([-sin(a),cos(a),0]);w=.105 if n<8 else .085;Q=lambda q,z,b_:[u*q-v*b_+(0,0,z),u*q+v*b_+(0,0,z)]
  def arm(A,mat,bev=.014):h.loft([[*Q(q0,z0,b_),*Q(q1,z1,b_)[::-1]] for q0,z0,q1,z1,b_ in A],mat,bev)
  arm([(R*1.10,-.42,R*.80,-.42,w*1.25),(R*1.14,-.10,R*.86,-.10,w*1.1),(R*1.02,H*.55,R*.80,H*.42,w*.9),(R*.70,H,R*.58,H*.82,w*.6)],W_)
  h.box(u*R*1.115+(0,0,-.30),.05,w*1.4,.26,G_,(u,v,np.array([0,0,1.])),.010);h.box(u*R*1.145+(0,0,-.24),.02,w*.6,.14,NACHT,(u,v,np.array([0,0,1.])),0,slot=3,glow=hell(c,1.4))
  q=u*R*.62+(0,0,H*.90);d=U(np.array([0,0,z])-q);h.turn(q,q+d*.10,[(0,.05),(.5,.055),(1,.03)],D_,14);h.turn(q+d*.09,q+d*.15,[(0,.036),(1,.012)],NACHT,14,.0,slot=3,glow=hell(c,2.4,.15))
  h.pipe([u*R*.95+v*w*1.6+(0,0,-.16),u*R*1.0+v*w*1.5+(0,0,.06),u*R*.92+v*w*1.1+(0,0,H*.45)],.020,KUPFER)
  if i>=2:h.beam(u*R*1.06+(0,0,.02),u*R*.93+(0,0,H*.46),w*.9,.05,OXID if k%2 else G_,up=u,bev=.008)
 if i>=3:kranz(h,n,R*.80,R*.94,.10,.20,(G_,W_),gap=.16,off=.0,ax='z',bev=.010);reif(h,R*.835,R*.90,.135,.165,NACHT,bev=0,slot=3,glow=hell(c,1.3))
 h.flush()
# ---- boosters
def zeichen(h,p,i,c,s=.21):
 """Burning sign on a side: cross hairs, shield, chevrons, star."""
 q=hell(c,1.9,.05);cx,cy=p.lu/2,p.lv/2;S=lambda P:h.slab(p,[(cx+a*s,cy+b_*s) for a,b_ in P],-.05,.012,NACHT,.0,slot=3,glow=q)
 if i==0:
  for k in range(4):a=np.linspace(k*pi/2+.22,(k+1)*pi/2-.22,7);S([(cos(t)*.86,sin(t)*.86) for t in a]+[(cos(t)*.64,sin(t)*.64) for t in a[::-1]]);t=k*pi/2;u,v=np.array([cos(t),sin(t)]),np.array([-sin(t),cos(t)]);S([tuple(u*.42-v*.07),tuple(u*1.12-v*.07),tuple(u*1.12+v*.07),tuple(u*.42+v*.07)])
  S([(.13*cos(t),.13*sin(t)) for t in np.arange(8)*pi/4])
 if i==1:
  O=np.array([(-.78,.80),(0,1.0),(.78,.80),(.74,-.05),(.42,-.62),(0,-.98),(-.42,-.62),(-.74,-.05)]);I=O*.72;[S([tuple(O[k]),tuple(O[(k+1)%8]),tuple(I[(k+1)%8]),tuple(I[k])]) for k in range(8)];S([(-.08,-.45),(.08,-.45),(.08,.45),(-.08,.45)]);S([(-.32,.06),(.32,.06),(.32,.22),(-.32,.22)])
 if i==2:[S([(-.80,y-.36),(0,y+.22),(.80,y-.36),(.80,y),(0,y+.58),(-.80,y)]) for y in (-.52,.16)]
 if i==3:S([(cos(pi/2+k*pi/5)*(1.0 if k%2==0 else .42),sin(pi/2+k*pi/5)*(1.0 if k%2==0 else .42)) for k in range(10)])
def booster(i):
 h=Hart(140+i);c=(ROT,EIS,GRUEN,GOLD)[i];B=.50;z0,z1=-.52,.46
 h.box((0,0,z0),B*1.7,B*1.7,z1-z0,D_,bev=.03)
 for k in range(4):
  a=k*pi/2;u=np.array([cos(a),sin(a),0]);v=np.array([-sin(a),cos(a),0]);P=lambda x,z,d=B*.90:u*d+v*x+(0,0,z)
  p=Patch(P(-B*.62,z0+.12),P(B*.62,z0+.12),P(B*.62,z1-.12),P(-B*.62,z1-.12),(0,0,0));h.slab(p,[(0,0),(p.lu,0),(p.lu,p.lv),(0,p.lv)],-.06,-.012,NACHT,.0)
  zeichen(h,p,i,c);[h.slab(p,q,-.03,.030,G_,.007) for q in ([(0,0),(p.lu,0),(p.lu-.05,.05),(.05,.05)],[(0,p.lv),(.05,p.lv-.05),(p.lu-.05,p.lv-.05),(p.lu,p.lv)],[(0,0),(.05,.05),(.05,p.lv-.05),(0,p.lv)],[(p.lu,0),(p.lu,p.lv),(p.lu-.05,p.lv-.05),(p.lu-.05,.05)])]
  w=u*B*.88+v*B*.88;n=U(u+v);h.box(w*1.0+(0,0,z0-.04),.24,.24,z1-z0+.08,W_,(U(u),U(v),np.array([0,0,1.])),.030);[h.box(w+n*.10+(0,0,z),.10,.20,.10,OXID if j==1 else G_,(n,U(np.cross((0,0,1),n)),np.array([0,0,1.])),.010) for j,z in enumerate((z0+.10,-.08,z1-.20))]
  for z in (z0+.02,z1-.02):h.beam(u*B*.94+v*B*.74+(0,0,z),u*B*.94-v*B*.74+(0,0,z),.11,.12,W_ if z>0 else G_,bev=.014)
 # cap: burning cell looks out, clamps, handle
 h.box((0,0,z1),B*1.5,B*1.5,.08,G_,bev=.02);kranz(h,4,.22,.36,z1+.08,z1+.20,(W_,),gap=.10,off=.5,ax='z',bev=.012);h.turn((0,0,z1+.06),(0,0,z1+.26),[(0,.17),(.75,.17),(1,.11)],NACHT,26,.0,slot=3,glow=hell(c,1.7,.04));[h.beam((cos(a)*.34,sin(a)*.34,z1+.16),(cos(a)*.08,sin(a)*.08,z1+.31),.06,.05,W_,bev=.008) for a in np.arange(4)*pi/2+pi/4];h.turn((0,0,z1+.28),(0,0,z1+.35),[(0,.10),(1,.07)],W_,18)
 for e in (1,-1):h.e=e;h.pipe([(.30,.30,z1+.05),(.46,.30,z1+.12),(.62,.44,z1-.02),(.60,.52,z1-.30)],.026,KUPFER)
 h.e=1;h.flush()
# ---- extras
def bot(i):
 """Repair robot: armoured beetle on jointed legs, welding tools in front."""
 h=Hart(160+i);c=GRUEN;b_=((W_,.8),(G_,.2));n=(2,3,3)[i]
 h.hull([sek(-.72,.24,.16,.10),sek(-.48,.42,.28,.10),sek(.10,.44,.30,.10),sek(.42,.32,.22,.06),sek(.60,.20,.15,.03)],{(1,7):dict(cells=[(0,.45,0,.45,'step',W_),(0,.45,.55,1,'step',W_),(.45,.62,0,1,'plate',OXID),(.62,1,0,1,'vent',G_)])},mats=b_,lo=.16,hi=.42,d=.045);linse(h,.64,0,.03,.13,c,6)
 h.turn((-.18,0,.40),(-.18,0,.47),[(0,.20),(.6,.20),(1,.15)],G_,26);h.turn((-.18,0,.46),(-.18,0,.50),[(0,.115),(1,.09)],NACHT,22,.0,slot=3,glow=hell(c,1.7))
 for e in (1,-1):
  h.e=e
  for k in range(n):
   x=(.26,-.40)[k] if n==2 else (.30,-.08,-.46)[k];f=(.30,-.34)[k] if n==2 else (.36,-.04,-.42)[k];a,q,s,t=np.array([x,.36,.06]),np.array([x+f*.4,.74,.36]),np.array([x+f*.8,1.0,-.08]),np.array([x+f,1.08,-.62])
   h.turn(a-(.10,0,0),a+(.10,0,0),[(0,.10),(1,.10)],D_,18);h.beam(a,q,.12,.10,W_,w2=.09,bev=.012);h.beam(q,s,.10,.09,W_,w2=.08,bev=.012);h.beam(s,t,.08,.08,G_,w2=.03,h2=.03,bev=.008);[h.turn(j-(.075,0,0),j+(.075,0,0),[(0,.075),(.2,.09),(.8,.09),(1,.075)],G_,18) for j in (q,s)];[h.turn(j+(.07,0,0),j+(.085,0,0),[(0,.045),(1,.045)],BLANK,6) for j in (q,s)];h.piston(a+(0,.08,-.08),(a+q)/2+(0,.10,-.10),.022);naht(h,q*.75+s*.25+(0,.045,.03),q*.35+s*.65+(0,.045,.03),.020,c,1.2)
  if i>=1:P=[(.36,.22,.24),(.62,.34,.42),(.92,.24,.26)];h.beam(P[0],P[1],.07,.07,G_);h.beam(P[1],P[2],.06,.06,W_,w2=.04,bev=.008);h.turn(np.array(P[1])-(0,.05,0),np.array(P[1])+(0,.05,0),[(0,.06),(1,.06)],BLANK,16);h.turn(P[2],(1.02,.21,.17),[(0,.035),(1,.012)],NACHT,14,.0,slot=3,glow=hell(c,2.6,.25))
  if i>=2:h.box((-.50,.22,.32),.40,.16,.24,W_,bev=.018);h.box((-.50,.22,.56),.28,.09,.02,NACHT,slot=3,glow=hell(c,1.5),bev=0);h.turn((-.62,.42,.24),(-.16,.42,.24),[(0,.05),(.1,.085),(.9,.085),(1,.05)],G_,18);h.turn((-.50,.42,.24),(-.28,.42,.24),[(0,.089),(1,.089)],NACHT,18,.0,slot=3,glow=hell(c,1.4))
 h.e=1;h.flush()
def rakete(h,x,y,z,L,r,kopf,c,fins=4,seg=True):
 """Rocket along x, tail at x."""
 X=lambda t:x+L*t;h.turn((X(.04),y,z),(X(.70),y,z),[(0,r*.94),(1,r*.94)],D_,24)
 if seg:
  for a,q,m in ((.10,.30,(W_,)),(.33,.47,(W_,G_)),(.50,.66,(W_,))):kranz(h,4,r*.90,r*1.08,X(a),X(q),m,gap=.06,off=.5,ax='x',o=(0,y,z),bev=min(.010,r*.08))
  reif(h,r*.9,r*1.02,X(.475),X(.495),NACHT,ax='x',o=(0,y,z),bev=0,slot=3,glow=hell(c,1.6))
 h.turn((X(.67),y,z),(X(.70),y,z),[(0,r*1.12),(1,r*1.12)],BLANK,24);h.turn((X(.70),y,z),(X(1),y,z),[(0,r*1.04),(.35,r*.96),(.65,r*.66),(.88,r*.28),(1,r*.05)],kopf,26,.006)
 h.turn((X(.08),y,z),(X(-.03),y,z),[(0,r*.80),(.3,r*.62),(1,r*.88)],STAHL,22);h.turn((X(-.02),y,z),(X(-.035),y,z),[(0,r*.72),(1,r*.60)],NACHT,20,.0,slot=3,glow=hell(c,2.2,.08))
 for k in range(fins):a=k*2*pi/fins+pi/4;u=np.array([0,cos(a),sin(a)]);o=np.array([0,y,z]);platte(h,[(X(.28),*(o+u*r)[1:]),(X(.06),*(o+u*r)[1:]),(X(-.04),*(o+u*r*2.5)[1:]),(X(.07),*(o+u*r*2.6)[1:])],np.array([0,-sin(a),cos(a)])*r*.20,W_ if k%2 else G_,min(.010,r*.08))
def lader(i):
 """Autoloader: open rack, six rockets, feed screw."""
 h=Hart(170);h.box((0,0,-.40),1.7,1.24,.16,G_,bev=.03)
 for e in (1,-1):
  h.e=e;h.box((-.05,.68,-.40),1.8,.16,.62,W_,bev=.03);p=Patch((-.90,.765,-.34),(.80,.765,-.34),(.80,.765,.18),(-.90,.765,.18),(0,0,0));h.skin(p,cells=[(0,.28,0,1,'vent',G_),(.28,.62,0,1,'step',W_),(.62,.72,0,1,'plate',OXID),(.72,1,0,1,'step',W_)],d=.02,floor=False);naht(h,(-.80,.68,.235),(.70,.68,.235),.045,GLUT,1.5);h.piston((.55,.56,-.10),(.98,.46,.10),.036)
 h.e=1
 for k in range(3):
  y=-.40+.40*k
  for z in (-.10,.26):rakete(h,-.74,y,z,1.62,.125,OXID,GLUT,fins=0)
  h.box((-.40,y,.05),.10,.30,.06,D_);h.box((.30,y,.05),.10,.30,.06,D_)
 for x in (-.52,.14):h.beam((x,-.72,.44),(x,.72,.44),.14,.09,W_,bev=.016);h.beam((x,-.40,.50),(x,.40,.50),.06,.03,OXID)
 h.box((-.92,0,-.36),.20,1.30,.86,G_,bev=.03);p=Patch((-1.025,-.55,-.28),(-1.025,.55,-.28),(-1.025,.55,.42),(-1.025,-.55,.42),(0,0,0));h.skin(p,cells=[(0,.35,0,1,'vent',G_),(.35,.65,0,.5,'step',W_),(.35,.65,.5,1,'ribs',G_),(.65,1,0,1,'vent',G_)],d=.03,floor=False);h.box((-.92,0,.50),.14,.60,.10,W_,bev=.014);naht(h,(-.92,-.2,.61),(-.92,.2,.61),.04,GLUT,1.6);h.flush()
def tarnung(i):
 """Cloak: a burning violet cell between four closing blades."""
 h=Hart(180);c=LILA;h.turn((0,0,-.62),(0,0,-.44),[(0,.50),(.5,.56),(1,.48)],G_,8,.02);kranz(h,8,.36,.54,-.46,-.34,(W_,G_),gap=.05,ax='z',bev=.012);saeule(h,0,0,-.40,.48,.15,c,bars=4,R=1.75,rings=5,p=1.9);h.turn((0,0,.48),(0,0,.62),[(0,.24),(.5,.22),(1,.08)],W_,8,.014)
 for k in range(4):
  a=k*pi/2+pi/4;u=np.array([cos(a),sin(a),0]);v=np.array([-sin(a),cos(a),0]);A=[(.56,-.44,.40,.20),(.66,-.05,.52,.19),(.58,.42,.46,.15),(.36,.80,.29,.09),(.12,1.02,.08,.02)];h.loft([[u*q-v*w+(0,0,z),u*q+v*w+(0,0,z),u*s+v*w*.7+(0,0,z),u*s-v*w*.7+(0,0,z)] for q,z,s,w in A],W_,.016)
  P=lambda t,o=.0,s=0:(lambda j,f:u*(A[j][0]*(1-f)+A[j+1][0]*f+o)+v*s+(0,0,A[j][1]*(1-f)+A[j+1][1]*f))(int(t),t-int(t));naht(h,P(.5,.008),P(1.0,.008),.050,c,1.7);naht(h,P(1.05,.008),P(1.9,.008),.050,c,1.7);[h.beam(P(t,.012,-.15),P(t,.012,.15),.05,.03,G_,up=u,bev=.006) for t in (.25,1.02,1.95)];h.piston(u*.30+(0,0,-.34),u*.44+(0,0,.05),.030)
  h.pipe([u*.42+v*.20+(0,0,-.40),u*.50+v*.30+(0,0,-.10),u*.36+v*.20+(0,0,.30)],.018,KUPFER)
 h.flush()
# ---- ammunition
def munition(i):
 """Magazine of burning cells in the colour of the shot. More cells, more damage."""
 h=Hart(190+i);c=(ROT,BLAU,GRUEN,(.38,.80,1.))[i];n=(2,3,4,3)[i];s=.34;W=n*s/2;r=.088
 for k in range(n):x=(k-(n-1)/2)*s;saeule(h,x,0,-.36,.36,r if i<3 else .070,c,bars=4,rings=3 if i<3 else 4,p=1.8,fat=i==3)
 for z,q in ((-.50,1),(.36,-1)):
  h.box((0,0,z),W*2+.20,.40,.15,W_,bev=.026)
  for e in (1,-1):h.e=e;h.beam((-W+.02,.205,z+.075),(W-.02,.205,z+.075),.03,.06,G_,bev=.008);[bolzen(h,(k-(n-1)/2)*s,.215,z+.075,.026,(0,1,0)) for k in range(n)]
  h.e=1
 for e in (1,-1):
  x=e*(W+.13);h.box((x,0,-.54),.15,.46,1.06,G_,bev=.026);h.box((x+e*.06,0,-.30),.08,.30,.58,W_,bev=.018);naht(h,(x+e*.103,0,-.20),(x+e*.103,0,.18),.05,c,1.6);h.box((x,0,.02),.17,.48,.07,OXID,bev=.010)
 for k in range(n):x=(k-(n-1)/2)*s;h.turn((x,0,.50),(x,0,.66),[(0,.10),(.45,.10),(.5,.07),(1,.06)],STAHL,20);h.turn((x,0,.655),(x,0,.69),[(0,.05),(1,.035)],NACHT,16,.0,slot=3,glow=hell(c,1.8,.06))
 h.pipe([(-W,.10,.52),(-W*.5,.13,.60),(W*.5,.13,.60),(W,.10,.52)],.024,KUPFER)
 for x in (-1,1):h.beam((x*W*.55,0,-.52),(x*W*.55,0,-.60),.20,.30,D_,up=(1,0,0),bev=.012)
 h.flush()
def flugkoerper(i):
 h=Hart(200+i)
 if i==0:rakete(h,-1.05,0,0,2.1,.17,OXID,GLUT)
 if i==1:
  rakete(h,-1.1,0,0,2.2,.20,GELB,GOLD)
  for e in (1,-1):h.e=e;h.turn((-.95,.31,0),(.10,.31,0),[(0,.06),(.06,.095),(.80,.095),(1,.02)],W_,18);h.turn((-.94,.31,0),(-.99,.31,0),[(0,.07),(1,.05)],NACHT,16,.0,slot=3,glow=hell(GOLD,2.,.05));h.turn((-.50,.31,0),(-.30,.31,0),[(0,.099),(1,.099)],OXID,18);h.box((-.45,.24,-.03),.30,.10,.06,D_);platte(h,[(.42,.20,0),(.22,.20,0),(.10,.46,0),(.20,.47,0)],(0,0,.03),W_,.008)
 if i==2:
  c=BLAU;rakete(h,-1.15,0,0,1.70,.23,G_,c)
  for a in np.arange(4)*pi/2:u=np.array([0,cos(a),sin(a)]);q=u*.34;h.turn((-1.05,*q[1:]),(-.05,*q[1:]),[(0,.07),(.06,.105),(.78,.105),(1,.02)],W_,18);h.turn((-1.04,*q[1:]),(-1.09,*q[1:]),[(0,.08),(1,.055)],NACHT,16,.0,slot=3,glow=hell(c,2.2,.08));h.turn((-.62,*q[1:]),(-.40,*q[1:]),[(0,.109),(1,.109)],NACHT,18,.0,slot=3,glow=hell(c,1.4));[h.turn((x-.02,*q[1:]),(x+.02,*q[1:]),[(0,.125),(1,.125)],G_,18,.005) for x in (-.62,-.51,-.40)]
  # split warhead around a burning core
  h.turn((.02,0,0),(1.02,0,0),[(0,.17),(.4,.16),(.8,.08),(1,.02)],NACHT,24,.0,slot=3,glow=hell(c,1.9,.06))
  for k in range(4):a=k*pi/2+pi/4;[bogen(h,q0,q1,x0,x1,a-.52*w,a+.52*w,W_ if j else G_,.010,'x',(0,0,0),4,r1b=q3,r0b=q2) for j,(q0,q1,q2,q3,x0,x1,w) in enumerate(((.18,.26,.17,.25,.04,.36,1.),(.17,.25,.08,.13,.37,.92,.95)))]
  h.turn((.90,0,0),(1.12,0,0),[(0,.10),(.4,.08),(1,.01)],W_,18)
 h.flush()
P_=[('g1010 g2010 g3210 g3310 g6900 engine',antrieb),('a01 a02 a03 b01 shield',schild),('b-schaden b-schild b-ep b-ehre',booster),('repair rep2 rep3',bot),('rok',lader),('tarn',tarnung),('ammo mcb25 mcb50 sab',munition),('r310 plt26 plt21',flugkoerper)]
def dunkel(f):return lambda i:(laden.farbe(W_[0],G_[0]),f(i))
ALLE=[]
for ids,f in P_:
 for i,q in enumerate(ids.split()):ware.WARE[q]=(dunkel(f),i,dict(cell=320,glow=1.2));ALLE.append(q)
if __name__=='__main__':
 import sys
 if sys.argv[-1]=='alle':sys.argv[-1:]=ALLE
 ware.main()
