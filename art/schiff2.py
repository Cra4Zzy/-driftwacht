"""Ship 2, Yamato: interceptor with a split bow, the main gun lies between the prongs, wings swept forward. Own design."""
from schiff1 import *
STREIF=((.030,.082,.165),.20,.48,1.);H2=((HELL,.80),(STAHL,.15),(TIEF,.05))
GLUTB=(1.6,6.5,13.)
def blatt(h,a,q,c,d,t0,t1,cells,under=S_,le=STAHL,flaps=True,rear=.9):
 """Wing with a worked surface: leading edge bar, plates by plan, flap strip behind."""
 a,q,c,d=[np.array(v,float) for v in (a,q,c,d)];up=np.array([0,0,1.]);lead=lambda f,w:(a+(d-a)*f)*(1-w)+(q+(c-q)*f)*w;T=lambda f,w,s_:lead(f,w)+up*s_*(t0+(t1-t0)*f)*(1-.40*w)
 for sg in (1,-1):p=Patch(T(0,.08,sg),T(1,.08,sg),T(1,rear,sg),T(0,rear,sg));p.n*=np.sign(p.n[2])*sg;h.skin(p,**(dict(cells=cells) if sg>0 else dict(mats=under,lo=.3,hi=.8)),d=.022,floor=False)
 h.loft([[T(f,.06,.74),T(f,.95,.66),T(f,.95,-.66),T(f,.06,-.74)] for f in (0,.5,1)],NACHT,.0)
 h.loft([[lead(f,-.03),T(f,.07,.92),T(f,.07,-.92)] for f in (0,.33,.34,.67,.68,1)],le,.010)
 if flaps:
  for f0,f1 in ((.02,.34),(.36,.68),(.70,.98)):h.prism([T(f0,rear+.01,-.8),T(f1,rear+.01,-.8),T(f1,1.02,-.25),T(f0,1.02,-.25)],[T(f0,rear+.01,.8),T(f1,rear+.01,.8),T(f1,1.02,.25),T(f0,1.02,.25)],TIEF,.008);[h.beam(T(f,rear-.05,1.)+up*.01,T(f,rear+.05,.8)+up*.01,.035,.03,BLANK,bev=.005) for f in ((f0*3+f1)/4,(f0+f1*3)/4)]
 return T
def schlitz(h,x,yc,zc,w,hh,L=.50,n=3,mat=HELL,glow=GLUTB):
 """Flat slot nozzle: short flaps above, long scorched ramp below, burning gap between."""
 f=lambda dx,k,zk:(x+dx*L,yc+w*k,zc+hh*zk)
 for i in range(n):
  a_,c_=-1+2/n*i+.015,-1+2/n*(i+1)-.015;m=(a_+c_)/2
  h.prism([f(.05,a_,.90),f(.05,c_,.90),f(-.45,c_*.96,.66),f(-.45,a_*.96,.66)],[f(.05,a_,1.28),f(.05,c_,1.28),f(-.45,c_*.96,.90),f(-.45,a_*.96,.90)],mat if i%2==0 else STAHL,.008);h.beam(f(.0,m,1.38),f(-.36,m,1.04),.05,.035,TIEF,bev=.006);h.piston(f(.28,m-.18/n,1.32),f(-.28,m-.18/n,1.05),.011)
  h.prism([f(.05,a_,-1.28),f(.05,c_,-1.28),f(-1.05,c_*.90,-.94),f(-1.05,a_*.90,-.94)],[f(.05,a_,-.82),f(.05,c_,-.82),f(-1.05,c_*.90,-.74),f(-1.05,a_*.90,-.74)],STAHL if i%2==0 else TIEF,.008);[h.box(f(-.52-.11*k,m*.94,-.79),.018,w*1.5/n,.012,KUPFER if k%2 else TIEF,bev=.003) for k in range(5)]
 for s in (1,-1):h.prism([f(.05,s*1.10,1.28),f(.05,s*1.10,-1.28),f(-.95,s*1.0,-.94),f(-.60,s*1.02,.5)],[f(.05,s*.97,1.28),f(.05,s*.97,-1.28),f(-.95,s*.90,-.94),f(-.60,s*.92,.5)],mat,.010)
 h.prism([f(-.18,-.94,-.80),f(-.18,.94,-.80),f(-.18,.94,.80),f(-.18,-.94,.80)],[f(-.22,-.94,-.80),f(-.22,.94,-.80),f(-.22,.94,.80),f(-.22,-.94,.80)],NACHT,.0,slot=3,glow=glow)
 h.prism([f(-.24,-.86,-.80),f(-.24,.86,-.80),f(-.52,.80,-.77),f(-.52,-.80,-.77)],[f(-.24,-.86,-.77),f(-.24,.86,-.77),f(-.52,.80,-.74),f(-.52,-.80,-.74)],NACHT,.0,slot=3,glow=tuple(v*.1 for v in glow));[h.box(f(-.30,k,-.78),.07,.014,hh*1.5,TIEF,bev=.003) for k in np.linspace(-.72,.72,n*2)]
def einlass(h,a,tip,mitte,mats=(HELL,STAHL)):
 """Raked intake in front of a box: a is its last section, tip the lip points."""
 n=len(a);m=np.array(mitte,float);s=lambda w,f=.80:np.array([w[0],m[1]+(w[1]-m[1])*f,m[2]+(w[2]-m[2])*f])
 for i in range(n):p,q,u,v=[np.array(k,float) for k in (a[i],a[(i+1)%n],tip[i],tip[(i+1)%n])];o=[p-(.05,0,0),q-(.05,0,0),v,u];h.prism([s(w) for w in o],o,mats[0] if i in(0,1) else mats[1],.012)
 y0,y1=min(w[1] for w in a),max(w[1] for w in a);z0,z1=min(w[2] for w in a),max(w[2] for w in a);x=a[0][0];d=.08;h.box((x-.24,(y0+y1)/2,z0+d*.8),.05,(y1-y0)*.86,(z1-z0)*.80,NACHT,bev=0)
 for i in range(4):z=z0+(z1-z0)*(.24+.17*i);h.box((x-.05,(y0+y1)/2,z),.26,(y1-y0)*.78,.014,TIEF,bev=.004)
def yamato():
 h=Hart(17)
 # --- main hull
 X=[(-2.55,.36,.38,.62,.16,.62,-.12,.40,-.28),(-1.50,.44,.56,.80,.22,.80,-.16,.52,-.40),(-.10,.42,.58,.80,.20,.80,-.17,.50,-.42),(.85,.36,.40,.72,.12,.72,-.16,.44,-.38),(1.30,.30,.24,.66,.06,.66,-.15,.38,-.32)]
 R=[ring(*q) for q in X];plan={i:dict(mats=D_ if i==3 else S_ if i in(2,4) else H2,lo=.20,hi=.62) for i in range(8)}
 plan[(0,7)]=dict(cells=[(0,1,0,.20,'plate',HELL),(0,1,.80,1,'plate',HELL),(0,.30,.20,.80,'vent',STAHL),(.30,.62,.20,.80,'ribs',STAHL),(.62,1,.20,.80,'bay',STAHL)],d=.10)
 plan[(1,7)]=dict(cells=[(0,1,0,.18,'step',HELL),(0,1,.82,1,'step',HELL),(0,.34,.18,.82,'plate',TIEF),(.34,.62,.18,.82,'bay',STAHL),(.62,.80,.18,.82,'ribs',STAHL),(.80,1,.18,.82,'plate',HELL)],d=.10);plan[(2,7)]=None
 for e in (0,6):plan[(0,e)]=dict(cells=[(0,.5,0,1,'step',HELL),(.5,.62,0,1,'plate',STREIF),(.62,1,0,1,'step',HELL)]);plan[(1,e)]=dict(cells=[(0,.28,0,1,'vent',HELL),(.28,.60,0,1,'step',HELL),(.60,.80,0,1,'hatch',HELL),(.80,1,0,1,'plate',STAHL)]);plan[(2,e)]=dict(cells=[(0,.45,0,1,'step',HELL),(.45,.56,0,1,'plate',STREIF),(.56,1,0,1,'hatch',HELL)])
 plan[(3,7)]=dict(cells=[(0,1,0,.30,'plate',HELL),(0,1,.70,1,'plate',HELL),(0,1,.30,.70,'vent',STAHL)]);h.hull(R,plan,d=.06)
 # --- prongs with the gun bed between them
 for e in (1,-1):
  h.e=e;P=[ring(.95,.20,.30,.36,.09,.36,-.15,.24,-.34,.50),ring(1.95,.16,.23,.30,.06,.30,-.14,.19,-.29,.56),ring(2.85,.11,.11,.21,.01,.21,-.12,.13,-.22,.55),ring(3.45,.05,.0,.10,-.04,.10,-.10,.06,-.14,.48)]
  q={(0,7):dict(cells=[(0,.30,0,1,'step',HELL),(.30,.62,0,1,'hatch',HELL),(.62,.72,0,1,'plate',STREIF),(.72,1,0,1,'plate',HELL)]),(1,7):dict(cells=[(0,.42,0,1,'step',HELL),(.42,.60,0,1,'vent',STAHL),(.60,1,0,1,'step',HELL)]),(2,7):dict(cells=[(0,.55,0,1,'plate',HELL),(.55,1,0,1,'plate',TIEF)]),
   (0,0):dict(cells=[(0,.5,0,1,'step',HELL),(.5,1,0,1,'plate',HELL)]),(1,0):dict(cells=[(0,.35,0,1,'plate',STREIF),(.35,1,0,1,'step',HELL)]),(0,1):dict(cells=[(0,.55,0,1,'bay',STAHL),(.55,1,0,1,'plate',HELL)],d=.08),(1,1):dict(cells=[(0,.5,0,1,'plate',HELL),(.5,1,0,1,'vent',STAHL)]),
   (0,5):dict(cells=[(0,.5,0,1,'ribs',STAHL),(.5,1,0,1,'bay',STAHL)],d=.07),(1,5):dict(cells=[(0,.6,0,1,'bay',STAHL),(.6,1,0,1,'plate',STAHL)],d=.07)}
  h.hull(P,q,mats=H2,lo=.18,hi=.55,d=.05);h.box((3.46,.48,-.095),.05,.10,.05,TIEF,bev=.008);h.box((3.485,.48,-.085),.02,.06,.03,NACHT,slot=3,glow=(2.2,2.5,2.8),bev=0);h.rod((3.0,.70,-.08),(3.85,.68,-.09),.012,BLANK,8);h.turn((2.86,.70,-.08),(3.08,.70,-.08),[(0,.02),(.3,.034),(1,.02)],TIEF,10)
  h.pipe([(.70,.40,.30),(1.05,.26,.20),(1.55,.24,.12),(2.1,.30,.02)],.026,KUPFER);h.pipe([(.75,.30,.26),(1.10,.18,.12),(1.6,.18,.04),(2.0,.26,-.04)],.016,BLANK)
 h.e=1;h.box((1.45,0,-.30),1.05,.46,.10,TIEF,bev=.02);p=Patch((1.0,-.22,-.19),(1.95,-.22,-.19),(1.95,.22,-.19),(1.0,.22,-.19),(1.4,0,-1));h.greeble(p,.02,.92,.02,.42,.02,.10,1.4)
 h.beam((1.86,-.34,-.12),(1.86,.34,-.12),.12,.12,STAHL,bev=.014);h.beam((2.55,-.38,-.09),(2.55,.38,-.09),.09,.09,TIEF,bev=.012)
 # --- canopy, low and wide, centre frame
 K=[(-.32,.24,.62,.40,.44),(.18,.25,.72,.42,.40),(.72,.20,.60,.36,.30),(1.28,.11,.27,.24,.18)];S=[[(x,w,z),(x,b_,q),(x,-b_,q),(x,-w,z)] for x,w,z,b_,q in K]
 for j in range(3):
  m=(np.mean(S[j],0)+np.mean(S[j+1],0))/2-(0,0,.1)
  for i in (0,2,3):
   p=Patch(S[j][i],S[j+1][i],S[j+1][(i+1)%4],S[j][(i+1)%4],m)
   if j==0:h.skin(p,cells=[(0,.6,0,1,'step',HELL),(.6,1,0,1,'plate',TIEF)] if i==3 else [(0,1,0,1,'step',HELL)],d=.05)
   else:h.slab(p,[(.01,.01),(p.lu-.01,.01),(p.lu-.01,p.lv-.01),(.01,p.lv-.01)],-.05,-.012,GLAS,.004,slot=2)
 for j in (1,2,3):q=[np.array(v,float) for v in S[j]];[h.beam(q[i],q[(i+1)%4],.048,.052,TIEF,up=(1,0,.3),bev=.008) for i in (0,2,3)]
 for j in (1,2):[h.beam(S[j][i],S[j+1][i],.036,.044,HELL if i in(0,3) else STAHL,bev=.007) for i in range(4)];h.beam(np.array(S[j][0])*(1,0,1),np.array(S[j+1][0])*(1,0,1),.026,.036,STAHL,bev=.006)
 # --- spine
 h.turn((-1.18,0,.52),(-1.18,0,.60),[(0,.26),(.6,.26),(.62,.21),(1,.21)],STAHL,32);h.turn((-1.18,0,.59),(-1.18,0,.615),[(0,.15),(1,.15)],TIEF,24);[h.box((-1.18+.235*cos(a),.235*sin(a),.57),.03,.03,.022,BLANK) for a in np.arange(8)*pi/4]
 for e in (1,-1):h.e=e;h.pipe([(-.36,.18,.62),(-.62,.30,.60),(-1.1,.34,.58),(-1.7,.30,.54),(-2.4,.28,.40)],.028,KUPFER);h.pipe([(-.36,.28,.56),(-.8,.40,.56),(-1.6,.38,.54),(-2.3,.34,.42)],.016,BLANK)
 h.e=1;h.rod((-2.0,.0,.46),(-2.35,.0,1.08),.012,TIEF,8);h.box((-2.35,0,1.07),.035,.035,.035,NACHT,slot=3,glow=(3.,.12,.05))
 # --- shoulders with intakes and slot drives
 for e in (1,-1):
  h.e=e;r=lambda x,yi,yo,z0,z1,c=.08:[(x,yi,z1),(x,yo-c*1.6,z1),(x,yo,z1-c*1.5),(x,yo,z0+c),(x,yo-c,z0),(x,yi,z0)]
  Q=[r(-2.75,.78,1.36,-.14,.24,.06),r(-2.05,.76,1.50,-.24,.38),r(-.75,.76,1.50,-.26,.40),r(-.05,.78,1.40,-.20,.34)]
  h.hull(Q,{0:dict(mats=H2),(0,0):dict(cells=[(0,.4,0,1,'vent',HELL),(.4,1,0,1,'step',HELL)]),(1,0):dict(cells=[(0,.30,0,.5,'step',HELL),(0,.30,.5,1,'step',HELL),(.30,.40,0,1,'plate',STREIF),(.40,.66,0,1,'vent',HELL),(.66,1,0,1,'step',HELL)]),(2,0):dict(cells=[(0,.55,0,1,'plate',HELL),(.55,1,0,1,'step',HELL)]),(1,1):dict(mats=H2),(2,1):dict(mats=H2),(1,2):dict(cells=[(0,.5,0,1,'bay',STAHL),(.5,1,0,1,'bay',STAHL)],d=.09),(0,2):dict(cells=[(0,1,0,1,'step',HELL)]),5:None},ends=False,mats=S_,lo=.20,hi=.60)
  einlass(h,Q[-1],[(.22,.80,.33),(.30,1.22,.33),(.22,1.33,.22),(-.02,1.33,-.13),(-.10,1.24,-.20),(-.12,.80,-.20)],(0,1.08,.06))
  schlitz(h,-2.72,1.07,.05,.27,.155,.56)
  h.box((-2.35,1.08,.30),.40,.42,.05,TIEF,bev=.012);[h.box((-2.50+.10*i,1.08,.35),.04,.36,.045,STAHL if i%2 else TIEF,bev=.006) for i in range(4)]
  for k,(z,M,q) in enumerate(((.36,KUPFER,.024),(.30,TIEF,.032),(.40,BLANK,.015))):h.pipe([(-2.3+.1*k,.72,z-.06),(-1.7,.78+.02*k,z+.03),(-1.0+.12*k,.78+.02*k,z+.04),(-.55,.74,z)],q,M)
  h.turn((-.42,1.12,.38),(-.42,1.12,.435),[(0,.19),(.6,.19),(.62,.155),(1,.155)],STAHL,28);h.turn((-.42,1.12,.43),(-.42,1.12,.45),[(0,.10),(1,.10)],TIEF,20)
  # wing root: gear block, hinge drums, pistons
  h.box((-1.35,1.54,-.12),1.75,.16,.26,TIEF,bev=.016)
  for x in (-.72,-1.35,-1.98):h.turn((x-.15,1.64,.03),(x+.15,1.64,.03),[(0,.09),(.08,.125),(.30,.125),(.32,.10),(.68,.10),(.70,.125),(.92,.125),(1,.09)],STAHL,22);h.turn((x-.17,1.64,.03),(x+.17,1.64,.03),[(0,.05),(1,.05)],BLANK,14)
  h.piston((-1.05,1.56,.22),(-.62,2.10,.12),.034);h.piston((-1.75,1.56,.20),(-1.25,2.05,.11),.030)
  # wing swept forward, slightly bent down
  c=[(0,.13,0,.50,'step',HELL),(0,.13,.50,1,'vent',STAHL),(.13,.24,0,1,'plate',TIEF),(.24,.46,0,.36,'step',HELL),(.24,.46,.36,.70,'step',HELL),(.24,.46,.70,1,'hatch',STAHL),(.46,.53,0,1,'plate',STREIF),(.53,.76,0,.48,'step',HELL),(.53,.76,.48,1,'plate',HELL),(.76,.90,0,1,'step',HELL),(.90,1,0,1,'plate',TIEF)]
  if e<0:c[6]=(.46,.53,0,1,'plate',HELL);c[5]=(.24,.46,.70,1,'step',GELB)
  T=blatt(h,(-.42,1.66,.03),(-2.18,1.66,.03),(-.42,3.42,-.17),(.52,3.42,-.17),.105,.045,c)
  # small canard-like fin behind, layered under the wing
  feder(h,(-1.72,1.62,-.08),(-2.30,1.62,-.08),(-2.62,2.50,-.16),(-2.16,2.58,-.16),.055,.028,((STAHL,1),),stripe=STREIF if e>0 else None)
  # tip pod with rail and lamp
  h.hull([sek2(-.70,3.50,-.17,.05,.06),sek2(-.45,3.50,-.17,.085,.10),sek2(.50,3.50,-.17,.085,.10),sek2(.95,3.50,-.17,.035,.04)],mats=H2,lo=.2,hi=.5,d=.03);h.rod((.90,3.50,-.17),(1.42,3.50,-.17),.013,BLANK,8);h.box((.62,3.50,-.075),.07,.05,.03,NACHT,slot=3,glow=(3.,.10,.05) if e<0 else (.1,2.4,.5))
  # upright tail blade on the shoulder
  lo=[(-1.95,1.34,.34),(-2.68,1.34,.22),(-3.02,1.50,.92),(-2.70,1.50,.96)];n=U(np.cross(np.array(lo[1])-lo[0],np.array(lo[3])-lo[0]));n=n*(1 if n[1]>0 else -1)
  q=[np.array(v) for v in lo];m=sum(q)/4;q=[v+(m-v)*.04 for v in q];h.prism([v-n*w for v,w in zip(q,(.036,.032,.014,.014))],[v+n*w for v,w in zip(q,(.036,.032,.014,.014))],NACHT,.0)
  for sg in (1,-1):p=Patch(*[np.array(v)+n*sg*t for v,t in zip(lo,(.048,.042,.024,.024))]);p.n=n*sg;h.skin(p,cells=[(0,.38,0,.60,'step',HELL),(.38,1,0,.40,'plate',STAHL),(.38,1,.40,.60,'plate',HELL),(0,1,.60,.74,'plate',STREIF),(0,1,.74,1,'step',HELL)],d=.014,floor=False)
  h.beam(lo[0],lo[3],.05,.08,STAHL,up=n);h.box((-2.30,1.34,.26),.66,.13,.08,TIEF,bev=.012)
 h.e=1
 # stern of the hull with the middle drive, belly
 p=Patch((-2.56,-.58,-.20),(-2.56,.58,-.20),(-2.56,.52,.24),(-2.56,-.52,.24),(-1,0,0));h.skin(p,cells=[(0,.24,0,1,'bay',STAHL),(.24,.76,0,1,'plate',TIEF),(.76,1,0,1,'bay',STAHL)],d=.07);schlitz(h,-2.56,0,.06,.24,.13,.42,2,STAHL)
 h.box((-.5,0,-.58),3.0,.34,.20,TIEF,bev=.03)
 for e in (1,-1):h.e=e;h.turn((-1.6,.36,-.50),(-.2,.36,-.50),[(0,.05),(.06,.13),(.94,.13),(1,.05)],HELL,22);[h.turn((x-.03,.36,-.50),(x+.03,.36,-.50),[(0,.145),(1,.145)],TIEF,22) for x in (-1.3,-.5)]
 h.e=1;h.flush()
def sek2(x,y,z,w,t):c=.35;return [(x,y+a,z+q) for a,q in ((w*(1-c),t),(w,t*(1-c)),(w,-t*(1-c)),(w*(1-c),-t),(-w*(1-c),-t),(-w,-t*(1-c)),(-w,t*(1-c)),(-w*(1-c),t))]
def waffen():
 import werft
 h=Hart(27);k=1.12;o=(-.42+.18*k,1.12-.80*k,.435-.385*k);w=lambda v:tuple(a*k+b_ for a,b_ in zip(v,o));werft.note('sides',*w((1.42,.80,.56)));werft.note('centre',3.42,0,-.05);werft.note('racks',-.80,0,.84)
 for e,n in ((1,'a1'),(-1,'b1')):h.e=e;h.part=n;h.T=(k,o);seite(h,STREIF)
 h.e=1;h.T=(1.15,(-1.18+.72*1.15,0,.60-.545*1.15));h.part='w';werfer(h,STREIF);h.T=None
 # main gun in the bed between the prongs: breech, two rails, burning coils
 h.part='m';y,z=0,-.05;r=lambda x,w,a,c:[(x,-w*.6,c),(x,w*.6,c),(x,w,c-.07),(x,w,a+.07),(x,w*.6,a),(x,-w*.6,a),(x,-w,a+.07),(x,-w,c-.07)]
 Q=[r(1.02,.13,-.17,.07),r(1.14,.19,-.20,.13),r(1.66,.18,-.20,.11),r(1.80,.13,-.17,.05)];h.loft(Q,TIEF,.014);h.hull([Q[1],Q[2]],{0:dict(cells=[(0,.45,0,1,'vent',STAHL),(.45,.62,0,1,'plate',STREIF),(.62,1,0,1,'step',HELL)]),1:dict(cells=[(0,1,0,1,'plate',HELL)]),7:dict(cells=[(0,1,0,1,'plate',HELL)]),2:dict(cells=[(0,1,0,1,'plate',STAHL)]),6:dict(cells=[(0,1,0,1,'plate',STAHL)]),3:None,4:None,5:None},ends=False,d=.02)
 for e in (1,-1):h.e=e;h.beam((1.74,.088,z),(3.30,.070,z),.050,.15,STAHL,w2=.040,h2=.10,bev=.008);h.beam((1.80,.120,z+.02),(2.70,.108,z+.02),.03,.09,HELL,bev=.008);h.pipe([(1.3,.16,-.12),(1.8,.16,-.15),(2.3,.10,-.13)],.016,KUPFER);h.beam((3.20,.075,z),(3.42,.050,z),.05,.13,HELL,w2=.03,h2=.07,bev=.010)
 h.e=1;h.rod((1.76,0,z),(3.24,0,z),.030,NACHT,12,slot=3,glow=(.10,.75,2.2));[h.turn((1.86+.135*i,0,z),(1.91+.135*i,0,z),[(0,.058),(1,.058)],KUPFER if i%2 else BLANK,14,.003) for i in range(10)];h.turn((3.24,0,z),(3.34,0,z),[(0,.036),(1,.015)],NACHT,12,.0,slot=3,glow=(.9,3.2,6.));h.part='';h.flush()
