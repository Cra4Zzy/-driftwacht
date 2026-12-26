"""Ship 1, Phoenix: worn out scout. Long beak, folded blade feathers instead of wings, two flat slot nozzles. Own design."""
from hart import *
H_=((HELL,.84),(STAHL,.12),(TIEF,.04));S_=((STAHL,.62),(HELL,.18),(TIEF,.20));D_=((TIEF,.7),(STAHL,.3))
def ring(x,top,zt,sh,zs,lo,zl,bo,zb,y=0):return [(x,y+a,z) for a,z in ((top,zt),(sh,zs),(lo,zl),(bo,zb),(-bo,zb),(-lo,zl),(-sh,zs),(-top,zt))]
def feder(h,a,q,c,d,t0,t1,mats,z=0,seed=0,stripe=None,open_=False):
 """Blade: root leading a, root trailing q, tip trailing c, tip leading d. Two skins, spar, hard leading edge."""
 a,q,c,d=[np.array(v,float) for v in (a,q,c,d)];up=np.array([0,0,1.]);R=lambda f,s_:[a+(d-a)*f+up*s_*(t0+(t1-t0)*f),q+(c-q)*f+up*s_*(t0+(t1-t0)*f)*.7]
 lead=lambda f,w:(a+(d-a)*f)*(1-w)+(q+(c-q)*f)*w
 T=lambda f,w,s_:lead(f,w)+up*s_*(t0+(t1-t0)*f)*(1-.35*w)
 top=Patch(T(0,.14,1),T(1,.14,1),T(1,.90,1),T(0,.90,1));top.n=top.n*np.sign(top.n[2]);bot=Patch(T(0,.14,-1),T(1,.14,-1),T(1,.90,-1),T(0,.90,-1));bot.n=bot.n*-np.sign(bot.n[2])
 cells=[(0,.16,0,1,'step',mats[0][0]),(.16,.30,0,.55,'plate',TIEF),(.16,.30,.55,1,'plate',STAHL),(.30,.58,0,.52,'step',mats[0][0]),(.30,.58,.52,1,'hatch',mats[0][0]),(.58,.80,0,1,'step',mats[0][0]),(.80,.87,0,1,'plate',stripe or TIEF),(.87,1,0,1,'plate',mats[0][0])]
 if open_:cells[3]=(.30,.58,0,.52,'step',GELB)
 h.skin(top,cells=cells,d=.016,floor=False);h.skin(bot,S_,d=.016,lo=.25,hi=.7,floor=False)
 h.loft([[T(f,.10,.78),T(f,.94,.70),T(f,.94,-.70),T(f,.10,-.78)] for f in (0,.5,1)],NACHT,.0)
 for f in (.09,.23,.44,.69):x=lead(f,.915);h.box(x+up*(t0+(t1-t0)*f)*.5,.10,.05,.030,TIEF if f<.5 else STAHL,(U(d-a),U(np.cross(up,d-a)),up))
 for w0,w1,M in ((-.02,.12,STAHL),(.91,1.0,TIEF)): # leading edge and trailing edge as solid bars
  h.loft([[T(f,w0 if w0>0 else 0,0)+(lead(f,w0)-lead(f,0)),T(f,w1,.92),T(f,w1,-.92)] if w0<0 else [T(f,w0,.9),T(f,w1,.25),T(f,w1,-.25),T(f,w0,-.9)] for f in (0,.35,.36,.72,.73,1)],M,.008)
 h.box(lead(1,.5)-(0,0,t1*.8),.10+np.linalg.norm(c-d)*.9,.05,t1*1.6,TIEF);return top
def phoenix():
 h=Hart(7)
 # --- fuselage: beak, neck, spine
 X=[(-2.25,.24,.34,.44,.16,.44,-.10,.28,-.24),(-1.35,.30,.47,.54,.20,.54,-.14,.34,-.34),(-.25,.30,.50,.52,.20,.54,-.15,.36,-.38),(.55,.25,.40,.44,.15,.47,-.14,.32,-.37),(1.45,.19,.22,.35,.06,.37,-.13,.24,-.31),(2.35,.11,.05,.22,-.03,.23,-.13,.15,-.24),(3.05,.05,-.06,.11,-.09,.11,-.14,.07,-.18)]
 R=[ring(*q) for q in X];plan={}
 for i in range(8):
  low=i in(2,3,4);plan[i]=dict(mats=D_ if i==3 else S_ if low else H_,lo=.20,hi=.62)
 plan[(0,7)]=dict(cells=[(0,1,.0,.22,'plate',HELL),(0,1,.78,1,'plate',HELL),(0,.5,.22,.78,'ribs',STAHL),(.5,1,.22,.78,'bay',STAHL)],d=.10)
 plan[(1,7)]=dict(cells=[(0,1,.0,.20,'plate',HELL),(0,1,.80,1,'plate',HELL),(0,.30,.20,.80,'bay',STAHL),(.30,.72,.20,.80,'plate',TIEF),(.72,1,.20,.80,'bay',STAHL)],d=.10)
 plan[(2,7)]=dict(cells=[(0,.45,0,1,'vent',HELL),(.45,1,0,1,'plate',HELL)])
 plan[(3,7)]=None
 for e in (0,6):
  plan[(2,e)]=dict(cells=[(0,.42,0,1,'step',HELL),(.42,.50,0,1,'plate',OXID),(.50,1,0,1,'hatch',HELL)]);plan[(4,e)]=dict(cells=[(0,.30,0,1,'plate',HELL),(.30,.42,0,1,'plate',OXID),(.42,1,0,1,'step',HELL)]);plan[(3,e)]=dict(cells=[(0,.35,0,1,'plate',STAHL),(.35,.7,0,1,'plate',HELL),(.7,1,0,1,'plate',TIEF)])
 for e in (1,5):plan[(3,e)]=dict(cells=[(0,.5,0,1,'bay',STAHL),(.5,1,0,1,'plate',HELL)],d=.09);plan[(4,e)]=dict(cells=[(0,.62,0,1,'vent',STAHL),(.62,1,0,1,'plate',HELL)])
 plan[(4,7)]=dict(cells=[(0,.12,0,1,'plate',TIEF),(.12,.45,0,1,'step',HELL),(.45,.72,0,1,'plate',HELL),(.72,1,0,1,'hatch',STAHL)]);plan[(5,7)]=dict(cells=[(0,.45,0,1,'step',HELL),(.45,.58,0,1,'plate',OXID),(.58,1,0,1,'plate',TIEF)])
 h.hull(R,plan,d=.06)
 # sensor beak and pitots
 h.loft([[(3.05,y*.10,-.12+z*.05) for y,z in ((1,1),(-1,1),(-1,-1),(1,-1))],[(3.22,y*.06,-.13+z*.035) for y,z in ((1,1),(-1,1),(-1,-1),(1,-1))]],TIEF,.01);h.box((3.225,0,-.145),.02,.07,.03,NACHT,slot=3,glow=(.9*2.4,1.*2.4,1.1*2.4))
 for e in (1,-1):h.e=e;h.rod((2.75,.17,-.12),(3.55,.17,-.13),.012,BLANK,8);h.turn((2.6,.16,-.12),(2.85,.17,-.12),[(0,.02),(.3,.035),(1,.022)],TIEF,10)
 h.e=1
 # --- canopy: faceted glass with frames
 A,B,C,D,E=[(-.02,.13,.52),(.55,.17,.62),(1.0,.155,.54),(1.42,.10,.27),(1.62,.06,.20)][:5]
 K=[(-.15,.17,.60,.29,.40),(.42,.17,.66,.30,.34),(.92,.145,.54,.265,.27),(1.50,.09,.23,.19,.17)]
 sec=[[(x,w,z),(x,b_,q),(x,-b_,q),(x,-w,z)] for x,w,z,b_,q in K]
 for j in range(3):
  m=(np.mean(sec[j],0)+np.mean(sec[j+1],0))/2-(0,0,.1)
  for i in (0,2,3):
   p=Patch(sec[j][i],sec[j+1][i],sec[j+1][(i+1)%4],sec[j][(i+1)%4],m)
   if j==0:h.skin(p,cells=[(0,.55,0,1,'step',HELL),(.55,1,0,1,'plate',TIEF)] if i==3 else [(0,1,0,1,'plate',HELL)],d=.05)
   else:h.slab(p,[(.01,.01),(p.lu-.01,.01),(p.lu-.01,p.lv-.01),(.01,p.lv-.01)],-.05,-.012,GLAS,.004,slot=2)
 for j in (1,2,3):
  q=[np.array(v,float) for v in sec[j]];[h.beam(q[i],q[i+1],.045,.05,TIEF,up=(1,0,.3),bev=.008) for i in (0,2)];h.beam(q[3],q[0],.045,.05,TIEF,up=(1,0,.3),bev=.008)
 for j in (1,2):
  for i in (0,1,2,3):h.beam(sec[j][i],sec[j+1][i],.034,.04,HELL if i in(0,3) else STAHL,bev=.007)
 # --- spine: raised machinery behind the canopy, launcher ring on it
 for e in (1,-1):h.e=e;h.pipe([(-.18,.12,.60),(-.45,.13,.60),(-.70,.20,.56),(-1.1,.20,.54),(-1.5,.17,.50),(-2.1,.15,.40)],.026,KUPFER if e>0 else TIEF);h.pipe([(-.18,.20,.52),(-.6,.27,.53),(-1.2,.27,.50),(-1.9,.24,.42)],.016,BLANK)
 h.e=1;h.turn((-.72,0,.46),(-.72,0,.53),[(0,.23),(.6,.23),(.62,.19),(1,.19)],STAHL,32);h.turn((-.72,0,.52),(-.72,0,.545),[(0,.13),(1,.13)],TIEF,24)
 for k in range(8):a=k*pi/4;h.box((-.72+.205*cos(a),.205*sin(a),.50),.03,.03,.022,BLANK)
 for i in range(6):h.box((-1.62-.085*i,0,.42-.012*i),.030,.30,.12,TIEF if i%2 else STAHL)
 # --- shoulders: intake boxes running back into slot nozzles
 for e in (1,-1):
  h.e=e;r=lambda x,yi,yo,z0,z1,c=.07:[(x,yi,z1),(x,yo-c*1.6,z1),(x,yo,z1-c*1.5),(x,yo,z0+c),(x,yo-c,z0),(x,yi,z0)]
  Q=[r(-2.35,.50,.90,-.10,.20,.05),r(-1.75,.50,1.02,-.17,.31),r(-.55,.52,1.04,-.20,.35),r(.12,.54,.98,-.17,.31)]
  h.hull(Q,{0:dict(mats=H_),(2,0):dict(cells=[(0,.4,0,1,'step',HELL),(.4,.5,0,1,'plate',STAHL),(.5,1,0,1,'step',HELL)]),(1,0):dict(cells=[(0,.34,0,1,'plate',HELL),(.34,.70,0,1,'vent',HELL),(.70,1,0,1,'step',HELL if e>0 else STAHL)]),(1,1):dict(mats=H_),(2,1):dict(mats=H_),(1,2):dict(cells=[(0,1,0,1,'bay',STAHL)],d=.09),5:None},ends=False,mats=S_,lo=.20,hi=.60)
  # intake: raked lips, dark throat, vanes
  a=Q[-1];tip=[(.34,.56,.30),(.40,.86,.30),(.33,.98,.20),(.10,.98,-.10),(.04,.91,-.17),(.02,.56,-.17)]
  for i in range(6):
   p,q=np.array(a[i]),np.array(a[(i+1)%6]);u,v=np.array(tip[i]),np.array(tip[(i+1)%6]);m=np.array([0,.76,.06]);s=lambda w,f=.80:np.array([w[0],m[1]+(w[1]-m[1])*f,m[2]+(w[2]-m[2])*f]);o=[p-(.05,0,0),q-(.05,0,0),v,u];h.prism([s(w) for w in o],o,HELL if i in(0,1) else STAHL,.012)
  h.prism([(-.18,.60,-.12),(-.18,.93,-.12),(-.18,.93,.26),(-.18,.60,.26)],[(-.14,.60,-.12),(-.14,.93,-.12),(-.14,.93,.26),(-.14,.60,.26)],NACHT,.0)
  for i in range(5):z=-.09+.075*i;h.prism([(-.12,.60,z),(.10+.02*i,.60,z+.01),(.10+.02*i,.93,z+.01),(-.12,.93,z)],[(-.12,.60,z+.014),(.10+.02*i,.60,z+.022),(.10+.02*i,.93,z+.022),(-.12,.93,z+.014)],TIEF,.004)
  # slot nozzle: four flaps, glowing gap, ribs
  y0,y1,z0,z1=.52,.90,-.08,.18;f=lambda x,k,zk:(x,(y0+y1)/2+(y1-y0)/2*k,.05+zk)
  for i in range(3): # short flaps above, a long scorched ramp below
   a_,c_=-1+2/3*i+.015,-1/3+2/3*i-.015;m=(a_+c_)/2
   h.prism([f(-2.28,a_,.115),f(-2.28,c_,.115),f(-2.52,c_*.96,.085),f(-2.52,a_*.96,.085)],[f(-2.28,a_,.165),f(-2.28,c_,.165),f(-2.52,c_*.96,.115),f(-2.52,a_*.96,.115)],HELL if i!=1 else STAHL,.008);h.beam(f(-2.30,m,.180),f(-2.48,m,.135),.05,.035,TIEF,bev=.006);h.piston(f(-2.16,m-.22,.17),f(-2.44,m-.22,.135),.011)
   h.prism([f(-2.28,a_,-.165),f(-2.28,c_,-.165),f(-2.84,c_*.90,-.120),f(-2.84,a_*.90,-.120)],[f(-2.28,a_,-.105),f(-2.28,c_,-.105),f(-2.84,c_*.90,-.095),f(-2.84,a_*.90,-.095)],STAHL if i!=1 else TIEF,.008)
   for k in range(5):h.box(f(-2.56-.055*k,m*.94,-.102),.018,.10,.012,KUPFER if k%2 else TIEF,bev=.003)
  for sg in (1,-1):h.prism([f(-2.28,sg*1.08,.165),f(-2.28,sg*1.08,-.165),f(-2.78,sg*1.0,-.12),f(-2.60,sg*1.02,.06)],[f(-2.28,sg*.96,.165),f(-2.28,sg*.96,-.165),f(-2.78,sg*.91,-.12),f(-2.60,sg*.92,.06)],HELL,.010)
  for x,k,g in ((-2.40,1.,(1.6,6.5,13.)),):h.prism([f(x,-.93,-.10),f(x,.93,-.10),f(x,.93,.10),f(x,-.93,.10)],[f(x-.02,-.93,-.10),f(x-.02,.93,-.10),f(x-.02,.93,.10),f(x-.02,-.93,.10)],NACHT,.0,slot=3,glow=g)
  h.prism([f(-2.42,-.86,-.103),f(-2.42,.86,-.103),f(-2.56,.80,-.101),f(-2.56,-.80,-.101)],[f(-2.42,-.86,-.099),f(-2.42,.86,-.099),f(-2.56,.80,-.097),f(-2.56,-.80,-.097)],NACHT,.0,slot=3,glow=(.10,.75,2.2))
  for k in (-.66,-.33,0,.33,.66):h.box(f(-2.45,k,-.10),.07,.014,.19,TIEF,bev=.003)
  # lines between fuselage and shoulder
  for k,(z,M,q) in enumerate(((.30,KUPFER,.022),(.25,TIEF,.030),(.33,BLANK,.014))):h.pipe([(-2.0+.1*k,.44,z-.06),(-1.5,.50+.02*k,z+.02),(-.9+.12*k,.50+.02*k,z+.03),(-.5,.46,z)],q,M)
  # feather joint: gear block with hinge drums and pistons
  h.box((-.62,1.06,-.10),1.55,.14,.24,TIEF,bev=.015)
  for x in (-.02,-.62,-1.18):
   h.turn((x-.13,1.14,.06),(x+.13,1.14,.06),[(0,.09),(.08,.115),(.30,.115),(.32,.095),(.68,.095),(.70,.115),(.92,.115),(1,.09)],STAHL,22);h.turn((x-.15,1.14,.06),(x+.15,1.14,.06),[(0,.05),(1,.05)],BLANK,14)
  h.piston((-.30,1.10,.20),(-.62,1.62,.14),.032);h.piston((-.88,1.10,.18),(-1.12,1.54,.10),.028);h.piston((-1.40,1.08,.16),(-1.62,1.42,.10),.024)
  # feathers
  one=((HELL,1),);pat=((STAHL,1),)
  feder(h,(.34,1.12,.09),(-.52,1.12,.09),(-1.86,2.84,-.15),(-1.20,2.94,-.15),.066,.030,one,stripe=OXID)
  feder(h,(-.40,1.12,.02),(-1.10,1.12,.02),(-2.30,2.40,-.10),(-1.74,2.52,-.10),.055,.028,pat if e<0 else one,stripe=OXID if e>0 else None,open_=e<0)
  feder(h,(-1.00,1.10,-.05),(-1.58,1.10,-.05),(-2.62,1.94,-.05),(-2.18,2.06,-.05),.048,.026,pat if e>0 else one)
  h.beam((-1.02,2.94,-.15),(-2.10,2.86,-.15),.055,.085,STAHL,w2=.03);h.rod((-1.1,2.93,-.15),(-.66,2.95,-.145),.012,BLANK,8);h.box((-1.10,2.94,-.11),.06,.045,.03,NACHT,slot=3,glow=(3.,.10,.05) if e<0 else (.1,2.4,.5))
  # canted tail blade
  lo=[(-1.55,.86,.28),(-2.28,.84,.22),(-2.62,1.16,.94),(-2.30,1.17,.96)];n=U(np.cross(np.array(lo[1])-lo[0],np.array(lo[3])-lo[0]));n=n*(1 if n[1]>0 else -1)
  for sg in (1,-1):
   p=Patch(*[np.array(v)+n*sg*t for v,t in zip(lo,(.045,.04,.022,.022))]);p.n=n*sg;h.skin(p,cells=[(0,.35,0,.62,'step',HELL),(.35,1,0,.40,'plate',STAHL),(.35,1,.40,.62,'plate',HELL),(0,.5,.62,.90,'plate',HELL),(.5,1,.62,.90,'hatch',STAHL),(0,1,.90,1,'plate',OXID)],d=.014,floor=False)
  q=[np.array(v) for v in lo];m=sum(q)/4;q=[v+(m-v)*.04 for v in q];h.prism([v-n*w for v,w in zip(q,(.034,.030,.012,.012))],[v+n*w for v,w in zip(q,(.034,.030,.012,.012))],NACHT,.0);h.beam(lo[0],lo[3],.05,.07,STAHL,up=n);h.box((-1.95,.85,.24),.60,.12,.07,TIEF,bev=.012)
  # gun ring on the shoulder
  h.turn((-.18,.80,.33),(-.18,.80,.385),[(0,.17),(.6,.17),(.62,.14),(1,.14)],STAHL,28);h.turn((-.18,.80,.38),(-.18,.80,.40),[(0,.09),(1,.09)],TIEF,20)
 h.e=1
 # belly: keel, tank, sensor drum
 h.box((-.2,0,-.52),2.6,.26,.18,TIEF,bev=.03);h.turn((-1.3,.0,-.52),(-.1,0,-.52),[(0,.05),(.06,.15),(.94,.15),(1,.05)],HELL,24);[h.turn((x-.03,0,-.52),(x+.03,0,-.52),[(0,.165),(1,.165)],TIEF,24) for x in (-1.0,-.4)]
 p=Patch((-2.26,-.40,-.18),(-2.26,.40,-.18),(-2.26,.36,.20),(-2.26,-.36,.20),(-1,0,0));h.skin(p,cells=[(0,.28,0,1,'bay',STAHL),(.28,.72,0,.30,'vent',STAHL),(.28,.72,.30,1,'plate',TIEF),(.72,1,0,1,'bay',STAHL)],d=.07)
 for r0,x1,M in ((.135,-2.46,STAHL),(.115,-2.44,TIEF)):h.turn((-2.24,0,.06),(x1,0,.06),[(0,r0*.8),(.3,r0),(1,r0*.92)],M,24)
 h.turn((-2.455,0,.06),(-2.47,0,.06),[(0,.085),(1,.085)],NACHT,24,.0,slot=3,glow=(.5,2.2,5.));[h.pipe([(-2.27,.30*sg,.12),(-2.36,.24*sg,.14),(-2.36,.12*sg,.10)],.016,KUPFER) for sg in (1,-1)]
 # antennas, a patched box on one side only: this ship has seen repairs
 h.rod((-1.9,.10,.38),(-2.25,.12,1.02),.011,TIEF,8);h.rod((-1.75,-.12,.40),(-1.98,-.13,.82),.011,TIEF,8);h.box((-2.25,.12,1.01),.035,.035,.035,NACHT,slot=3,glow=(3.,.12,.05))
 h.box((-1.15,-.42,.36),.42,.22,.16,GELB,bev=.014);[h.box((-1.28+.13*i,-.42,.52),.05,.17,.02,TIEF) for i in range(3)];h.pipe([(-.95,-.42,.46),(-.8,-.40,.50),(-.6,-.34,.46)],.018,TIEF)
 h.flush()
def seite(h,akz=OXID,y=.80,z=.54):
 """Side gun of the family, on the ring at (-.18, .80, .385). Use h.T to move it."""
 h.turn((-.18,y,.385),(-.18,y,.46),[(0,.125),(1,.105)],TIEF,20);r=lambda x,w,a,c:[(x,y-w,c-.03),(x,y-w+.03,c),(x,y+w-.03,c),(x,y+w,c-.03),(x,y+w,a+.03),(x,y+w-.03,a),(x,y-w+.03,a),(x,y-w,a+.03)]
 Q=[r(-.62,.09,.46,.62),r(-.50,.14,.44,.66),r(.12,.14,.44,.66),r(.30,.11,.47,.62)];h.loft(Q,TIEF,.012)
 h.hull([Q[1],Q[2]],{1:dict(cells=[(0,.45,0,1,'vent',HELL),(.45,.56,0,1,'plate',akz),(.56,1,0,1,'plate',HELL)]),3:dict(cells=[(0,.6,0,1,'plate',HELL),(.6,1,0,1,'plate',STAHL)]),7:dict(cells=[(0,.4,0,1,'plate',HELL),(.4,1,0,1,'plate',STAHL)]),0:None,2:None,4:None,5:None,6:None},ends=False,d=.02)
 h.pipe([(-.55,y+.10,.50),(-.35,y+.19,.52),(-.05,y+.18,.52),(.12,y+.12,.52)],.022,KUPFER)
 for s in (-.065,.065):
  h.rod((.25,y+s,z),(1.40,y+s,z),.026,BLANK,14);h.turn((.28,y+s,z),(.80,y+s,z),[(0,.05),(.9,.05),(1,.038)],TIEF,14);[h.turn((.36+.09*i,y+s,z),(.39+.09*i,y+s,z),[(0,.058),(1,.058)],STAHL,14,.004) for i in range(5)];h.box((1.32,y+s,z-.045),.18,.075,.09,STAHL,bev=.010);[h.box((1.27+.06*i,y+s,z+.044),.022,.05,.006,NACHT,bev=0) for i in range(3)]
 h.box((.90,y,z-.03),.05,.18,.06,TIEF)
def werfer(h,akz=OXID):
 """Rocket box of the family, on the ring at (-.72, 0, .545)."""
 h.turn((-.72,0,.545),(-.72,0,.60),[(0,.12),(1,.12)],TIEF,20);c=lambda x,y,z:(-.72+x,y,.66+z+x*.10)
 for x0,x1,M in ((-.34,-.20,STAHL),(.22,.28,STAHL)):h.prism([c(x0,-.25,-.07),c(x0,.25,-.07),c(x0,.25,.17),c(x0,-.25,.17)],[c(x1,-.25,-.07),c(x1,.25,-.07),c(x1,.25,.17),c(x1,-.25,.17)],M,.012)
 h.prism([c(-.32,-.23,-.05),c(-.32,.23,-.05),c(-.32,.23,.15),c(-.32,-.23,.15)],[c(.24,-.23,-.05),c(.24,.23,-.05),c(.24,.23,.15),c(.24,-.23,.15)],NACHT,.0)
 p=Patch(c(-.20,-.25,.17),c(.22,-.25,.17),c(.22,.25,.17),c(-.20,.25,.17),c(0,0,0));h.skin(p,cells=[(0,.55,0,.5,'step',HELL),(0,.55,.5,1,'plate',HELL),(.55,.70,0,1,'plate',akz),(.70,1,0,1,'plate',HELL)],d=.03)
 for e in (1,-1):p=Patch(c(-.20,.25*e,-.07),c(.22,.25*e,-.07),c(.22,.25*e,.17),c(-.20,.25*e,.17),c(0,0,0));h.skin(p,cells=[(0,.5,0,1,'vent',STAHL),(.5,1,0,1,'plate',HELL)],d=.03)
 for i in range(4):
  for j in range(2):y,z=-.18+.12*i,.0+.10*j;h.turn(c(.18,y,z),c(.30,y,z),[(0,.052),(1,.052)],TIEF,16,.004);h.turn(c(.20,y,z),c(.36,y,z),[(0,.040),(.68,.040),(.9,.018),(1,.004)],akz,14,.0)
def waffen():
 import werft
 h=Hart(21);werft.note('sides',1.42,.80,.56);werft.note('centre',3.15,0,-.13);werft.note('racks',-.40,0,.72)
 # side guns: receiver, feed, twin barrels with sleeves and square brakes
 for e,n in ((1,'a1'),(-1,'b1')):
  h.e=e;h.part=n;y=.80;z=.54
  seite(h)
 h.e=1
 # centre gun: two charged rails along both sides of the beak, seen from every side
 h.part='m'
 for e in (1,-1):
  h.e=e;r=lambda x,y,w,a,c:[(x,y-w,c),(x,y+w*.6,c),(x,y+w,c-.05),(x,y+w,a+.04),(x,y+w*.6,a),(x,y-w,a)]
  Q=[r(.34,.52,.07,-.24,-.02),r(.46,.54,.12,-.28,.05),r(1.12,.50,.12,-.28,.03),r(1.32,.46,.08,-.24,-.03)];h.loft(Q,TIEF,.012);h.hull([Q[1],Q[2]],{0:dict(cells=[(0,.55,0,1,'vent',HELL),(.55,.72,0,1,'plate',OXID),(.72,1,0,1,'plate',HELL)]),1:dict(cells=[(0,1,0,1,'plate',HELL)]),2:dict(cells=[(0,.5,0,1,'step',HELL),(.5,1,0,1,'vent',STAHL)]),3:None,4:None,5:None},ends=False,d=.02)
  A,Z=(1.22,.47,-.10),(3.02,.285,-.13);L=lambda f,dz=0,dy=0:tuple(np.array(A)+(np.array(Z)-A)*f+(0,dy,dz))
  h.beam(L(0,.045),L(1,.035),.075,.035,STAHL,w2=.05,bev=.007);h.beam(L(0,-.045),L(1,-.035),.075,.035,STAHL,w2=.05,bev=.007);h.rod(L(0),L(.97),.022,KUPFER,12)
  for i in range(9):f=.07+.092*i;h.box(L(f,-.07),.045,.095-.003*i,.14,TIEF if i%2 else STAHL,bev=.007)
  for f in (.14,.44,.72):x=L(f);h.beam(x,(x[0]-.10,x[1]-.16,x[2]+.01),.05,.05,TIEF,up=(1,0,0))
  h.box(L(.955,-.052),.11,.075,.104,STAHL,bev=.010);h.box(L(.995,-.022),.03,.034,.044,NACHT,slot=3,glow=(.5,1.9,3.6),bev=0);h.pipe([(.50,.62,-.12),(.85,.67,-.10),(1.2,.60,-.10),(1.45,.50,-.09)],.018,KUPFER)
 h.e=1
 h.part='w';werfer(h)
 h.part='';h.flush()
