"""Hull studies: bodies with real curved cross sections instead of stacked plates. Own designs.
python3 art/entwurf.py out.png size name@view ..."""
import sys,os
from werft import *
import werft
LIGHT=(.085,.086,.088,.72,.36,1.);GREY=(.044,.045,.048,.70,.38,1.);BLACK=(.022,.023,.026,.55,.36,.6);GLASS=(.008,.010,.014,.2,.07,.1)
def curve(keys,u):
 """Smooth monotone interpolation through (position, values...)."""
 K=np.array(keys,float);x=K[:,0];out=[]
 for j in range(1,K.shape[1]):
  y=K[:,j];h=np.diff(x);d=np.diff(y)/h;m=np.r_[d[0],np.where(d[:-1]*d[1:]>0,2*d[:-1]*d[1:]/np.where(d[:-1]+d[1:]==0,1,d[:-1]+d[1:]),0),d[-1]];i=np.clip(np.searchsorted(x,u)-1,0,len(h)-1);t=(u-x[i])/h[i];out.append((2*t**3-3*t**2+1)*y[i]+(t**3-2*t**2+t)*h[i]*m[i]+(-2*t**3+3*t**2)*y[i+1]+(t**3-t**2)*h[i]*m[i+1])
 return np.array(out)
def cover(s,poly,t,bevel=.05,mat=LIGHT,accent=0,lines=.0,bolts=0):
 """Armour plate over the machinery, with its own flat surface, a shadow gap and a lit edge."""
 m=s.mask(poly);d=s.inside(m);out=cv2.distanceTransform(255-m,cv2.DIST_L2,3)/s.res;g=(out>0)&(out<.05);s.H[g]=np.minimum(s.H[g],.0);s.C[g]*=.35;w=m>0;s.H[w]=t*(.35+.65*np.clip(d[w]/bevel,0,1));s.put(w,mat)
 if accent:s.accent[w&(d>bevel*.5)]=accent
 inner=((d>bevel*1.6)*255).astype(np.uint8)
 if lines and inner.any():s.panels(inner,lines*.6,lines*1.8,.014,.02,.007,.16)
 if bolts:
  P=np.asarray(poly,F);c=P.mean(0)
  for a,b_ in zip(P,np.roll(P,-1,0)):
   L=np.linalg.norm(b_-a)
   for q in (np.arange(int(L/bolts))+.5)/max(1,int(L/bolts)):z=a+(b_-a)*q;z=z+(c-z)/np.linalg.norm(c-z)*(bevel+.05);s.stud(*z,.022,.016)
def skin(L,girth,seed,mat=LIGHT,res=None):
 s=Skin(0,L,girth/2,res=res or 90,seed=seed,half=False);s.H[:]=0;s.put(np.ones(s.H.shape,bool),mat);return s
def loft(keys,mat=LIGHT,seed=1,detail=None,sides=(1,),n=2.4,tint=(.1,.1,.1),res=None,paint=(),dark=(),part='',up=None,wear=.8,lines=True,plates=None,t=.10,cut=.16,lit=(),caps=True):
 """Body along a path. keys: (t, x, y, z, half width, half height); detail areas in (t, turn 0..1).
 turn 0 is the side, .25 the top, .5 the other side, .75 the belly."""
 T0=np.linspace(0,1,200);P=curve(keys,T0);d=np.linalg.norm(np.diff(P[:3],axis=1),axis=0);L=d.sum();G=pi*(P[3].max()+P[4].max());s=skin(L,G,seed,mat,res or min(95,int(190/max(L,1.2))+30));T=np.arange(s.nx)/(s.nx-1);W=s.ny
 A=lambda a,b_,c,e:[(a*L,(c-.5)*G),(a*L,(e-.5)*G),(b_*L,(e-.5)*G),(b_*L,(c-.5)*G)]
 full=np.full(s.H.shape,255,np.uint8)
 if P[3:5].max()<.10:lines=False
 if plates is not None:
  g_=min(1.,float(P[3:5].max())*2.2);s.H[:]=-.10*g_;s.greeble(full,.13*g_,.9,1.0)
  for q in plates:
   a,b_,c,e=q[:4];x0,x1,y0,y1=a*L,b_*L,(c-.5)*G,(e-.5)*G;k=min(cut*min(x1-x0,y1-y0)*2,.45*(y1-y0));cover(s,[(x0,y0),(x0,y1),(x1-k,y1),(x1,y1-k),(x1,y0+k),(x1-k,y0)],t*(q[5] if len(q)>5 else 1),.05,GREY if len(q)>4 and q[4]==2 else mat,.95 if len(q)>4 and q[4]==1 else 0,.5,.35)
 elif lines:s.panels(full,.55*G/6,1.5*G/6,.016,.022,.006,.10)
 for a,b_,c,e in paint:m=s.mask(A(a,b_,c,e))>0;s.accent[m]=.95
 for a,b_,c,e in dark:s.trench(A(a,b_,c,e),.05+.02*G/6,.025,.9,.75)
 for a,b_,c,e,col,pw in lit:
  m=s.mask(A(a,b_,c,e));k=cv2.dilate(m,np.ones((2*int(.035*s.res)+1,)*2,np.uint8))>0;s.H[k]=np.minimum(s.H[k],0)-.02;s.put(k,BLACK);s.G[m>0]=np.array(col,F)*pw*.36;s.H[m>0]+=.012
 if detail:detail(s,A,L,G)
 s.finish(tint,wear=wear,rust=.35);c=curve(keys,T);x,y,z,w,h=c;tx,ty,tz=[np.gradient(q) for q in (x,y,z)];q=np.sqrt(tx**2+ty**2+tz**2)+1e-9;tan=np.stack([tx/q,ty/q,tz/q],1)
 U=np.array(up if up is not None else (0,0,1),float);side=np.cross(tan,U);side/=np.linalg.norm(side,axis=1)[:,None]+1e-9;top=np.cross(side,tan);f=lambda v:np.sign(v)*np.abs(v)**(2/n);wm,hm=w.mean(),h.mean();a=np.arange(W-1)/(W-1)*2*pi
 if n>2.2:
  z_=np.linspace(0,2*pi,20001);X_,Y_=wm*f(np.cos(z_)),hm*f(np.sin(z_));l_=np.r_[0,np.cumsum(np.hypot(np.diff(X_),np.diff(Y_)))];a=np.interp(np.arange(W-1)/(W-1)*l_[-1],l_,z_)
 ca,sa=np.cos(a),np.sin(a)
 H=np.where(s.H>-8,s.H,0)[:,:-1];C=np.stack([x,y,z],1)
 V=C[:,None]+side[:,None]*((np.maximum(w[:,None]+H,.004))*f(ca)[None])[...,None]+top[:,None]*((np.maximum(h[:,None]+H,.004))*f(sa)[None])[...,None]
 S4=lambda X:X[:,:-1].reshape(s.nx,W-1,-1);n_=s.nx
 if caps:
  V=np.concatenate([V[:1]*.001+V[:1].mean(1,keepdims=True)*.999,V,V[-1:]*.001+V[-1:].mean(1,keepdims=True)*.999]);n_+=2;S4=(lambda f:(lambda X:np.concatenate([f(X)[:1],f(X),f(X)[-1:]])))(S4)
 q=grid(n_,W-1,True);S3=lambda X:S4(X).reshape(n_*(W-1),-1)
 for e in sides:mesh('rumpf',V.reshape(-1,3)*np.array([1,e,1]),q if e>0 else q[:,::-1],S3(s.C),np.c_[S3(s.M),S3(s.R),S3(s.M)*0],S3(s.G),part)
def wing(keys,mat=LIGHT,seed=1,sides=(1,),tint=(.1,.1,.1),plates=(),wear=.8,t=.055,core=True):
 """Blade along a curve. keys: (u, front x y z, back x y z, thickness); plates in (u, chord 0 front .. 1 back)."""
 U=np.linspace(0,1,200);K=curve(keys,U);mid=(K[0:3]+K[3:6])/2;span=np.linalg.norm(np.diff(mid,axis=1),axis=0).sum();ch=np.linalg.norm(K[0:3]-K[3:6],axis=0).max();res=min(80,int(200/max(span,ch)));res=max(res,46)
 for face in (1,-1):
  s=Skin(0,span,ch/2,res=res,seed=seed+(face<0),half=False);s.H[:]=0;s.put(np.ones(s.H.shape,bool),GREY);A=lambda p,q,r,e:[(p*span,(r-.5)*ch),(p*span,(e-.5)*ch),(q*span,(e-.5)*ch),(q*span,(r-.5)*ch)]
  if core:s.H[:]=-.05;s.greeble(np.full(s.H.shape,255,np.uint8),.08,.9,.9)
  for q in plates:
   p0,p1,r,e=q[:4];x0,x1,y0,y1=p0*span,p1*span,(r-.5)*ch,(e-.5)*ch;k=.22*min(x1-x0,y1-y0);cover(s,[(x0+k,y0),(x0,y0+k),(x0,y1),(x1-k,y1),(x1,y1-k),(x1,y0)],t,.04,GREY if len(q)>4 and q[4]==2 else mat,.95 if len(q)>4 and q[4]==1 else 0,.55,.35)
  s.finish(tint,wear=wear,rust=.35);u=np.linspace(0,1,s.nx);v=np.linspace(0,1,s.ny)[None];k=curve(keys,u);Fr,Bk,th=k[0:3].T,k[3:6].T,k[6][:,None];P=Fr[:,None]+(Bk-Fr)[:,None]*v[...,None];du=np.gradient((Fr+Bk)/2,axis=0);nr=np.cross(Bk-Fr,du);nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-9;nr*=(-1 if nr[len(nr)//3][2]+.3*nr[len(nr)//3][1]<0 else 1)
  e=np.clip(np.minimum(v,1-v)/.05,0,1);h=th*np.sqrt(np.clip(np.minimum(v/.16,(1-v)/.5),0,1))+s.H*e;P=P+nr[:,None]*(face*np.maximum(h,.002))[...,None];q=grid(s.nx,s.ny);i,j=s.nx//3,s.ny//2
  if np.dot(np.cross(P[i+1,j]-P[i,j],P[i,j+1]-P[i,j]),nr[i]*face)<0:q=q[:,::-1]
  for e in sides:mesh('fluegel',P.reshape(-1,3)*np.array([1,e,1]),q if e>0 else q[:,::-1],s.C.reshape(-1,3),np.c_[s.M.ravel(),s.R.ravel(),s.M.ravel()*0],s.G.reshape(-1,3))
def jet(x,y,z,r,L=.9,sides=(1,),glow=(1.,.42,.12),power=5,lip=GREY):
 """Clean drive nozzle: lip, dark bell, white hot core."""
 for e in sides:
  at=(0,y*e,z);lathe([(x+L,r*.80),(x+L*.55,r*1.0),(x+L*.50,r*1.06),(x+L*.36,r*1.06),(x+L*.32,r*.98)],GREY,at=at,n=56);lathe([(x+L*.32,r*.98),(x+.10*r,r*.96),(x,r*.90),(x+.02*r,r*.80)],lip,at=at,ribs=16,rib=.04);lathe([(x+.02*r,r*.80),(x+.75*r,r*.55)],BLACK,at=at,n=48,glow=tuple(c*power*.02 for c in glow));lathe([(x+.75*r,r*.55),(x+.85*r,r*.36)],BLACK,at=at,glow=tuple(c*power*.07 for c in glow));lathe([(x+.85*r,r*.36),(x+.87*r,.002)],BLACK,at=at,glow=tuple(power*.03+c*power*.42 for c in glow))
def cable(P,r,mat=BLACK,sides=(1,),rings=0):
 K=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))];t/=t[-1];loft([(a,*p,r,r) for a,p in zip(t,K)],mat,3,sides=sides,n=2,lines=False,res=70)
RED_,OCH,TEAL=(.16,.020,.014),(.20,.10,.018),(.05,.075,.09)
RED_,OCH,TEAL=(.11,.012,.009),(.14,.066,.010),(.030,.045,.055)
TOP=[(.04,.30,.05,.19),(.04,.30,.31,.45),(.33,.62,.03,.21,1),(.33,.62,.29,.47,1),(.65,.93,.06,.44),(.05,.45,.53,.72,2),(.05,.45,.78,.97,2),(.48,.93,.54,.96,2)]
def rabe():
 """Fighter: armoured beak, hunched back, wings made of overlapping steel feathers."""
 T=RED_
 loft([(0,-3.3,0,.30,.80,.60),(.12,-2.7,0,.38,1.10,.86),(.35,-1.1,0,.48,1.12,.92),(.55,.5,0,.36,.86,.74),(.75,2.2,0,.12,.58,.50),(.92,3.7,0,-.14,.34,.26),(1,4.5,0,-.36,.08,.05)],LIGHT,5,tint=T,n=2.9,plates=[(.03,.24,.05,.20),(.03,.24,.30,.45),(.26,.46,.04,.21,1),(.26,.46,.29,.46,1),(.48,.68,.0,.17),(.48,.68,.33,.5),(.71,.97,.02,.48,2),(.05,.5,.52,.98,2),(.53,.95,.53,.97,2)],t=.12)
 loft([(0,-.1,0,1.02,.20,.10),(.35,.5,0,1.06,.36,.24),(.7,1.5,0,.78,.34,.24),(1,2.4,0,.40,.14,.06)],GLASS,6,lines=False,n=2.2,wear=0)
 for x,w in ((.15,.42),(.75,.46),(1.35,.44)):loft([(0,x-.05,0,.98-(x-.15)*.20,w,.30),(1,x+.06,0,.96-(x-.15)*.20,w*.97,.28)],GREY,9,lines=False,n=2.2)
 loft([(0,-3.3,1.30,.30,.62,.60),(.25,-2.5,1.36,.34,.74,.74),(.6,-.7,1.32,.32,.70,.68),(.9,.7,1.10,.24,.52,.48),(1,1.0,1.05,.22,.44,.40)],LIGHT,8,sides=(1,-1),tint=T,n=3.2,plates=[(.05,.36,.06,.23,2),(.05,.36,.27,.45),(.40,.70,.02,.24),(.40,.70,.28,.48,1),(.74,.98,.04,.46),(.1,.9,.55,.95,2)],t=.11)
 loft([(0,.95,1.06,.22,.40,.35),(1,1.05,1.05,.22,.36,.31)],BLACK,9,sides=(1,-1),lines=False);jet(-3.7,1.32,.30,.62,sides=(1,-1));jet(-3.75,0,.30,.50)
 # feathers, longest outside, each lower and further back than the one before
 for i,(y,tipx,tipy,z) in enumerate(((1.6,-1.4,5.6,.62),(1.55,-3.1,5.2,.44),(1.5,-4.4,4.3,.26),(1.4,-5.0,3.0,.10))):
  x=.55-i*.80;wing([(0,x+.55,y,z,x-.75,y,z,.17),(.45,x+.55-i*.22,y+(tipy-y)*.42,z+.42,x-.95-i*.25,y+(tipy-y)*.36,z+.42,.14),(.8,(x+tipx)/2+.45,y+(tipy-y)*.80,z+.15,(x+tipx)/2-.55,y+(tipy-y)*.70,z+.18,.09),(1,tipx,tipy,z-.55,tipx-.12,tipy-.10,z-.52,.02)],LIGHT if i%2==0 else GREY,10+i*2,(1,-1),T,plates=[(.02,.30,.04,.46,2),(.32,.62,.03,.44,1 if i<2 else 0),(.64,.94,.04,.50),(.03,.40,.52,.90),(.43,.80,.50,.92,2)])
 loft([(0,-1.6,1.62,.74,.30,.18),(.5,-.4,1.68,.86,.42,.28),(1,.9,1.60,.66,.26,.14)],GREY,30,sides=(1,-1),plates=[(.05,.95,.10,.40)],n=3)
 for y in (.95,1.08):cable([(-2.4,y*.75,1.12),(-1.0,y*.8,1.22),(.2,y*.82,.98)],.05,COPPER if y<1 else BLACK,(1,-1))
def panzer():
 """Heavy carrier: a wedge of stacked armour, split ram bow, gun shoulders, four drives in one block."""
 T=OCH;Q=[(.02,.20,.02,.235),(.02,.20,.265,.48),(.22,.46,.02,.235,1),(.22,.46,.265,.48,1),(.48,.72,.02,.235),(.48,.72,.265,.48),(.74,.97,.02,.235,2),(.74,.97,.265,.48,2),(.04,.5,.52,.98,2),(.52,.96,.52,.98,2)]
 # low broad hull and stepped decks, sharp corners
 loft([(0,-4.3,0,.0,3.6,.95),(.2,-3.0,0,.0,4.0,1.05),(.5,-.4,0,-.05,3.9,1.0),(.78,2.0,0,-.12,2.9,.80),(1,3.6,0,-.25,1.7,.45)],LIGHT,20,n=6,tint=T,plates=Q,t=.12)
 loft([(0,-4.2,0,.95,2.2,.60),(.25,-3.2,0,1.05,2.4,.72),(.6,-.6,0,.92,2.1,.66),(1,1.9,0,.52,1.2,.30)],LIGHT,21,n=5,tint=T,plates=[(.03,.30,.05,.24),(.03,.30,.26,.45),(.33,.62,.05,.24,2),(.33,.62,.26,.45,2),(.66,.96,.05,.45,1)],t=.11)
 loft([(0,-3.6,0,1.75,.95,.36),(.3,-2.8,0,1.95,1.10,.52),(.7,-1.3,0,1.85,.95,.46),(1,-.3,0,1.45,.62,.20)],GREY,22,n=4.5,tint=T,plates=[(.05,.45,.06,.44),(.50,.95,.06,.44)],t=.09)
 loft([(0,-1.0,0,1.85,.70,.10),(.6,-.45,0,1.68,.66,.10),(1,-.2,0,1.52,.55,.05)],(.02,.02,.02,.2,.08,.1),23,n=4,lines=False,wear=0)
 # split bow
 loft([(0,1.0,2.1,-.05,1.05,.80),(.35,2.9,2.15,-.12,1.0,.74),(.7,4.6,1.85,-.24,.72,.52),(1,6.0,1.25,-.42,.20,.12)],LIGHT,24,sides=(1,-1),n=4.5,tint=T,plates=[(.02,.26,.02,.235),(.02,.26,.265,.48),(.29,.55,.02,.235,1),(.29,.55,.265,.48,1),(.58,.80,.03,.235),(.58,.80,.265,.47),(.82,.99,.05,.45,2),(.05,.95,.53,.97,2)],t=.12)
 # gun shoulders
 loft([(0,-3.9,4.1,.25,.75,.62),(.2,-3.1,4.3,.30,1.05,.90),(.6,-.6,4.3,.25,1.0,.84),(.85,1.2,4.0,.12,.80,.62),(1,2.2,3.7,.0,.40,.26)],LIGHT,25,sides=(1,-1),n=4,tint=T,plates=[(.03,.26,.02,.235),(.03,.26,.265,.48),(.29,.56,.02,.235,1),(.29,.56,.265,.48),(.59,.80,.02,.235),(.59,.80,.265,.48,1),(.83,.98,.05,.45,2),(.05,.95,.53,.97,2)],t=.13)
 for y,z,r in ((4.15,.25,.74),(2.35,.10,.86),(.72,.35,.70)):loft([(0,-4.75,y,z,r*1.02,r*1.02),(1,-3.7,y,z,r*1.18,r*1.12)],GREY,26,sides=(1,-1),n=3,plates=[(.1,.9,.05,.235),(.1,.9,.265,.45)]);jet(-5.15,y,z,r,sides=(1,-1))
 wing([(0,-2.2,2.1,1.35,-4.3,2.1,1.35,.13),(.6,-3.2,2.5,2.4,-4.6,2.5,2.4,.10),(1,-4.4,2.75,3.2,-5.0,2.75,3.2,.04)],LIGHT,32,(1,-1),T,plates=[(.03,.48,.05,.92),(.52,.96,.06,.92,1)])
 for y in (1.30,1.48):cable([(-3.6,y,1.74),(-2,y+.05,1.80),(-.4,y+.1,1.62),(1.2,y-.2,1.1)],.06,COPPER if y<1.4 else BLACK,(1,-1))
def hammer():
 """Cruiser: armoured hammer head, long plated neck, reactor block with two broad drive shoulders."""
 T=TEAL
 loft([(0,-4.6,0,.35,1.20,.95),(.15,-3.7,0,.42,1.70,1.25),(.35,-1.9,0,.42,1.62,1.18),(.52,-.2,0,.30,1.06,.88),(.8,2.7,0,.16,.82,.66),(1,4.6,0,.06,.80,.54)],LIGHT,40,tint=T,n=3.1,plates=[(.03,.17,.05,.23),(.03,.17,.27,.45),(.19,.36,.02,.235,1),(.19,.36,.265,.48,1),(.39,.53,.03,.47,2),(.56,.70,.06,.235),(.56,.70,.265,.44),(.72,.84,.06,.235,1),(.72,.84,.265,.44,1),(.86,.98,.05,.45),(.05,.95,.54,.96,2)],t=.13)
 loft([(0,3.6,0,.05,.95,.52),(.45,4.9,0,.0,1.25,.54),(.85,5.8,0,-.16,.98,.34),(1,6.1,0,-.24,.72,.12)],LIGHT,41,tint=T,n=3.4,plates=[(.1,.5,.03,.20),(.1,.5,.30,.47),(.55,.97,.04,.24,1),(.55,.97,.26,.46,1),(.1,.9,.54,.96,2)],t=.12)
 wing([(0,5.5,.8,.0,3.7,.8,.0,.34),(.5,5.35,2.1,.05,3.6,2.0,.05,.28),(.85,5.6,3.0,-.15,4.0,2.9,-.15,.18),(1,5.9,3.4,-.40,4.6,3.3,-.40,.05)],LIGHT,42,(1,-1),T,plates=[(.02,.34,.04,.46),(.36,.70,.04,.48,1),(.73,.97,.06,.90,2),(.04,.36,.52,.93,2),(.39,.70,.54,.93)],t=.07)
 for y in (.5,):loft([(0,4.5,y,.46,.36,.12),(.6,5.2,y,.32,.36,.10),(1,5.4,y,.24,.28,.05)],(.02,.02,.02,.2,.1,.1),43,sides=(1,-1),lines=False,wear=0)
 loft([(0,-4.0,0,1.35,.62,.30),(.35,-2.6,0,1.55,.80,.50),(.7,-1.1,0,1.30,.62,.34),(1,.1,0,1.0,.24,.10)],LIGHT,45,tint=T,n=3.2,plates=[(.06,.42,.05,.21),(.06,.42,.29,.45),(.47,.94,.05,.45,1)],t=.11)
 # shoulders grow out of the reactor block into the drives
 wing([(0,.0,1.2,.35,-4.2,1.2,.35,.62),(.5,-.6,2.5,.60,-4.2,2.5,.60,.50),(1,-.9,3.6,.45,-4.2,3.6,.45,.46)],GREY,46,(1,-1),T,plates=[(.05,.48,.05,.34),(.52,.95,.05,.34,1),(.05,.95,.62,.92,2)],t=.09)
 loft([(0,-4.6,3.75,.40,.72,.72),(.2,-3.7,3.8,.44,.98,.94),(.6,-1.4,3.78,.40,.90,.84),(.88,.5,3.6,.26,.70,.60),(1,1.1,3.5,.18,.46,.34)],LIGHT,47,sides=(1,-1),tint=T,n=3.2,plates=[(.04,.24,.03,.235),(.04,.24,.265,.47),(.29,.55,.02,.235,1),(.29,.55,.265,.48),(.60,.80,.04,.46,2),(.83,.98,.05,.45,1),(.1,.9,.54,.96,2)],t=.14)
 loft([(0,1.0,3.52,.18,.38,.27),(1,1.14,3.5,.17,.34,.23)],BLACK,49,sides=(1,-1),lines=False);jet(-5.0,3.75,.40,.78,sides=(1,-1));jet(-5.0,.62,.32,.62,sides=(1,-1))
 wing([(0,-2.3,3.85,1.15,-4.3,3.85,1.15,.12),(.6,-3.3,4.35,2.1,-4.6,4.35,2.1,.09),(1,-4.4,4.7,2.8,-4.95,4.7,2.8,.03)],LIGHT,48,(1,-1),T,plates=[(.03,.46,.05,.92),(.50,.96,.06,.92,1)])
 for y in (.45,.60):cable([(-1.0,y,1.45),(.6,y*.8,1.22),(2.4,y*.75,.92),(3.8,y*.7,.68)],.055,COPPER if y<.5 else BLACK,(1,-1))
ALL=dict(rabe=(rabe,13.4),panzer=(panzer,13.8),hammer=(hammer,14.6))
if __name__=='__main__':
 from PIL import Image
 out,size=sys.argv[1],int(sys.argv[2]);ims=[];last=None
 for q in sys.argv[3:]:
  id,v=q.split('@')
  if id!=last:rig=scene(40);ALL[id][0]();last=id;print(id,sum(len(o.data.polygons) for o in werft.S.objects if o.type=='MESH'),flush=True)
  werft.S.camera.data.ortho_scale=ALL[id][1];turn(rig,float(v));shoot(size,'/tmp/e.png');ims.append(Image.open('/tmp/e.png').convert('RGBA'))
 c=int(os.getenv('COLS',3));o=Image.new('RGBA',(size*c,size*((len(ims)+c-1)//c)),(26,31,37,255))
 for i,im in enumerate(ims):o.alpha_composite(im,(i%c*size,i//c*size))
 o.convert('RGB').save(out)
