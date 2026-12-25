"""Ship modules with flat armour and hard edges: hull blocks, cockpits, nacelles, tanks, coolers, guns. Own designs.
Coordinates: x forward, y starboard, z up."""
from entwurf import *
import werft
#        r    g    b   metal rough grime
WHITE=(.235,.238,.238,.30,.42,1.);GRAU=(.125,.128,.134,.45,.40,1.);DUNKEL=(.050,.052,.057,.55,.42,.7);SCHWARZ=(.018,.019,.022,.50,.38,.5);BLANK=(.17,.17,.18,.95,.30,.8);KUPFER=(.26,.125,.045,.95,.34,.8);SCHEIBE=(.006,.009,.014,.1,.06,.1)
LICHT=(.75,.90,1.);AMPEL=(1.,.05,.02);GLUT=(.06,.36,1.)
def octo(c=.38,d=.38,top=None):
 """Eight sided section, c cut of the sides, d of roof and floor. top narrows the roof."""
 t=1-c if top is None else top
 return [(1,-1+d),(1,1-d),(t,1),(-t,1),(-1,1-d),(-1,-1+d),(-(1-c),-1),(1-c,-1)]
def trap(top=.62,belly=.75,waist=-.15):return [(1,waist),(top,1),(-top,1),(-1,waist),(-belly,-1),(belly,-1)]
QUADER=[(1,-.92),(1,.92),(.92,1),(-.92,1),(-1,.92),(-1,-.92),(-.92,-1),(.92,-1)]
class Block:
 """Hull block. keys: (x, y, z, half width, half height), straight between them. sec: section, or a list per key.
 Details are placed on facets: number of the edge of the section, f runs 0..1 along it, x along the ship."""
 def __init__(b,keys,sec=None,mat=GRAU,seed=1,res=70,axis='x'):
  b.K=np.array(keys,float);b.secs=[np.array(q,float) for q in (sec if sec and np.ndim(sec[0])==2 else [sec or octo()]*len(keys))];b.x0,b.x1=min(b.K[0,0],b.K[-1,0]),max(b.K[0,0],b.K[-1,0])
  if b.K[0,0]>b.K[-1,0]:b.K=b.K[::-1];b.secs=b.secs[::-1]
  m=b.K[:,3:].max(0);P=np.max([np.linalg.norm((np.roll(q,-1,0)-q)*m,axis=1) for q in b.secs],0);b.P=P;b.off=np.r_[0,np.cumsum(P)];b.G=b.off[-1];b.n=len(P)
  b.s=Skin(b.x0,b.x1,b.G/2,res=res,seed=seed,half=False);b.s.H[:]=0;b.s.put(np.ones(b.s.H.shape,bool),mat);b.seed=seed
 def A(b,x0,x1,e,f0=0,f1=1,cut=0):
  y0,y1=b.off[e]+b.P[e]*f0-b.G/2,b.off[e]+b.P[e]*f1-b.G/2;k=cut
  return [(x0+k,y0),(x0,y0+k),(x0,y1-k),(x0+k,y1),(x1-k,y1),(x1,y1-k),(x1,y0+k),(x1-k,y0)] if k else [(x0,y0),(x0,y1),(x1,y1),(x1,y0)]
 def paint(b,mat,edges,x0=None,x1=None,f0=0,f1=1):
  for e in np.atleast_1d(edges):b.s.put(b.s.mask(b.A(b.x0 if x0 is None else x0,b.x1 if x1 is None else x1,e,f0,f1))>0,mat)
  return b
 def color(b,edges,x0,x1,f0=0,f1=1,k=.95):
  for e in np.atleast_1d(edges):b.s.accent[b.s.mask(b.A(x0,x1,e,f0,f1))>0]=k
  return b
 def seams(b,lo=.45,hi=1.3,busy=.10,edges=None):
  for e in (range(b.n) if edges is None else edges):
   m=b.s.mask(b.A(b.x0,b.x1,e))
   if m.any():b.s.panels(m,lo,hi,.013,.020,.003,busy);j=int((b.off[e]-b.G/2-b.s.y0)*b.s.res);b.s.H[:,max(0,j-1):j+1]-=.012
  return b
 def plate(b,x0,x1,e,f0=.08,f1=.92,t=.045,mat=None,accent=0,cut=.08,bolts=.28):
  s=b.s;q=b.A(x0,x1,e,f0,f1,min(cut,(x1-x0)*.3,b.P[e]*(f1-f0)*.3));m=s.mask(q);d=s.inside(m);w=m>0
  if not w.any():return b
  g=(cv2.dilate(m,np.ones((3,3),np.uint8))>0)&~w;s.C[g]*=.4;s.H[w]=np.maximum(s.H[w],0)+t*np.clip(d[w]/.022,0,1)
  if mat:s.put(w,mat)
  if accent:s.accent[w&(d>.015)]=accent
  if bolts and min(x1-x0,b.P[e]*(f1-f0))>.22:
   P=np.array(q);c=P.mean(0)
   for u,v in ((x0,0),(x1,0),(x0,1),(x1,1)):y=b.off[e]+b.P[e]*(f0 if v==0 else f1)-b.G/2;z=np.array((u,y));z=z+(c-z)/np.linalg.norm(c-z)*.075;s.stud(*z,.016,.012)
  return b
 def tech(b,x0,x1,e,f0=.15,f1=.85,depth=.10,scale=.8):b.s.trench(b.A(x0,x1,e,f0,f1),depth,.012,1.1,scale,SCHWARZ);return b
 def vent(b,x0,x1,e,f0=.2,f1=.8,n=6):
  s=b.s;m=s.mask(b.A(x0,x1,e,f0,f1))>0;s.H[m]-=.05;s.put(m,SCHWARZ);X=(np.arange(s.nx)/s.res+s.x0-x0)/(x1-x0)*n;q=(X%1)<.55;w=m&q[:,None];s.H[w]+=(.05*(X%1/.55))[:,None].repeat(s.ny,1)[w];s.put(w,DUNKEL);return b
 def glass(b,x0,x1,e,f0=.1,f1=.9,cut=.05):
  s=b.s;q=b.A(x0,x1,e,f0,f1,cut);m=s.mask(q);k=cv2.dilate(m,np.ones((2*int(.028*s.res)+1,)*2,np.uint8))>0;s.H[k]+=.018;s.put(k,DUNKEL);w=m>0;s.H[w]-=.045;s.put(w,SCHEIBE);return b
 def lamp(b,x,e,f=.5,l=.07,w=.03,col=LICHT,pw=1.6):
  s=b.s;y=b.off[e]+b.P[e]*f-b.G/2;m=s.mask([(x-l/2,y-w/2),(x-l/2,y+w/2),(x+l/2,y+w/2),(x+l/2,y-w/2)])>0
  if not m.any():m[min(s.nx-1,max(0,int((x-s.x0)*s.res))),min(s.ny-1,max(0,int((y-s.y0)*s.res)))]=True
  s.G[m]=np.array(col,F)*pw;s.H[m]+=.012;return b
 def marks(b,n=30,edges=None):
  """Service hatches, labels and small fittings."""
  s,r=b.s,b.s.r
  for _ in range(n):
   e=r.choice(list(edges) if edges is not None else range(b.n));l,w=r.choice(((.10,.035),(.05,.05),(.16,.022),(.035,.09),(.07,.07)));x=r.uniform(b.x0+.12,b.x1-.12);f=r.uniform(.12,.88)
   if b.P[e]<.16:continue
   y=b.off[e]+b.P[e]*f-b.G/2;m=s.mask([(x-l/2,y-w/2),(x-l/2,y+w/2),(x+l/2,y+w/2),(x+l/2,y-w/2)])>0;k=r.random()
   if s.G[m].any() or not m.any():continue
   if k<.45:s.C[m]*=.35;s.H[m]-=.012
   elif k<.75:s.C[m]=np.array((.36,.36,.35));s.H[m]+=.012
   elif k<.88:s.H[m]+=.035;s.put(m,DUNKEL)
   else:s.C[m]=np.array((.34,.17,.02))
  return b
 def label(b,t,x,e,f,h,color=(.02,.02,.02)):b.s.text(t,x,b.off[e]+b.P[e]*f-b.G/2,h,color);return b
 def build(b,sides=(1,),tint=(.1,.1,.1),wear=.75,rust=.75,part='',caps=True,cloud=.85):
  s=b.s;s.finish(tint,wear=wear,rust=rust,cloud=cloud);x=np.arange(s.nx)/s.res+s.x0;x[-1]=b.x1;c=np.array([np.interp(x,b.K[:,0],b.K[:,j]) for j in range(1,5)]);u=(np.arange(s.ny-1)/(s.ny-1))*b.G
  e=np.clip(np.searchsorted(b.off,u,'right')-1,0,b.n-1);f=((u-b.off[e])/b.P[e])[:,None];rows=np.array([(q[e]*(1-f)+q[(e+1)%b.n]*f) for q in b.secs]);nr=np.array([(lambda d:np.c_[d[:,1],-d[:,0]])(np.roll(q,-1,0)-q)[e] for q in b.secs])
  k=np.clip(np.searchsorted(b.K[:,0],x,'right')-1,0,len(b.K)-2);t=((x-b.K[k,0])/np.maximum(b.K[k+1,0]-b.K[k,0],1e-9))[:,None,None];Q=rows[k]*(1-t)+rows[k+1]*t;N=nr[k]*(1-t)+nr[k+1]*t
  wh=np.stack([c[2],c[3]],-1)[:,None];Q=Q*wh;N=N*np.stack([c[3],c[2]],-1)[:,None];N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9;Q=Q+N*s.H[:,:-1,None]
  V=np.stack([np.broadcast_to(x[:,None],Q.shape[:2]),Q[...,0]+c[0][:,None],Q[...,1]+c[1][:,None]],-1);S4=lambda X:X[:,:-1].reshape(s.nx,s.ny-1,-1);n_=s.nx
  if caps:
   R=[];S5=S4
   for w,i in ((V[:1],0),(V[-1:],1)):m=w.mean(1,keepdims=True);R.append([w*(1-z)+m*z for z in ((.999,.06,0) if i==0 else (0,.06,.999))])
   V=np.concatenate(R[0]+[V]+R[1]);n_+=6;S4=lambda X:np.concatenate([S5(X)[:1]]*3+[S5(X)]+[S5(X)[-1:]]*3)
  q=grid(n_,s.ny-1,True);S3=lambda X:S4(X).reshape(n_*(s.ny-1),-1)
  for z in sides:mesh('block',V.reshape(-1,3)*np.array([1,z,1]),q if z>0 else q[:,::-1],S3(s.C),np.c_[S3(s.M),S3(s.R),S3(s.M)*0],S3(s.G),part)
  return b
def tube(P,r,mat=BLANK,n=14,sides=(1,),part='',seed=3):
 """Smooth pipe through points."""
 K=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))];C=curve([(a,*p) for a,p in zip(t,K)],np.linspace(0,t[-1],max(6,int(t[-1]/.05)))).T if len(K)>2 else np.linspace(K[0],K[1],max(4,int(t[-1]/.08)));d=np.gradient(C,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;u=np.cross(d,(.01,.02,1.));u/=np.linalg.norm(u,axis=1)[:,None]+1e-9;w=np.cross(d,u);a=np.arange(n)/n*2*pi;V=(C[:,None]+r*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*w[:,None])).reshape(-1,3);N=noise((len(C),n),10,seed,4).reshape(-1);A=np.array(mat[:3],F)[None]*(.5+N[:,None])
 for e in sides:q=grid(len(C),n,True);mesh('rohr',V*np.array([1,e,1]),q[:,::-1] if e>0 else q,A,np.tile([mat[3],mat[4],0],(len(V),1)),np.zeros((len(V),3)),part)
def ball(x,y,z,r,mat=BLANK,glow=None,power=1.,sides=(1,),part='',squash=1.):
 a=np.linspace(-pi/2,pi/2,13)
 for e in sides:lathe([(sin(q)*r*squash,max(.002,cos(q)*r)) for q in a],mat,part,at=(x,y*e,z),n=24,glow=tuple(c*power for c in glow) if glow else None)
def fluegel(P,z,t,mat=GRAU,sides=(1,),tint=(.1,.1,.1),seed=40,color=None,dihedral=0,tech=None,res=64):
 """Flat wing. P: stations (x, inner y, outer y) along the ship; details as in Block, facet 2 is the upper side."""
 b=Block([(x,(i+o)/2,z,(o-i)/2,t*q) for x,i,o,q in [(p+(1,))[:4] if len(p)==3 else p for p in P]],octo(.10,.55),mat,seed,res);b.seams(.45,1.3,.10)
 if tech:[b.tech(*q) for q in tech]
 if color:[b.color(2,*q) for q in color]
 b.marks(14,(2,));b.build(sides,tint);return b
def tank(x0,x1,y,z,r,mat=WHITE,sides=(1,),bands=3,band=DUNKEL):
 """Pressure tank with domed ends and clamps."""
 L=x1-x0;c=r*.6
 for e in sides:
  lathe([(x0,.004),(x0+c*.12,r*.45),(x0+c*.5,r*.84),(x0+c,r),(x1-c,r),(x1-c*.5,r*.84),(x1-c*.12,r*.45),(x1,.004)],mat,at=(0,y*e,z),n=36)
  for k in range(bands):q=x0+c+(L-2*c)*(k+.5)/bands;lathe([(q-.045,r),(q-.045,r*1.09),(q+.045,r*1.09),(q+.045,r)],band,at=(0,y*e,z),n=36)
def drive(x,y,z,r,L=1.,sides=(1,),glow=GLUT,power=4.5,shroud=GRAU):
 """Drive bell: mounting ring, copper bell with cooling pipes, deep glowing throat. Mouth at x."""
 for e in sides:
  at=(0,y*e,z);lathe([(x+L,r*.62),(x+L*.80,r*.66),(x+L*.80,r*.94),(x+L*.62,r*.94),(x+L*.62,r*.78)],shroud,at=at,n=48);lathe([(x+L*.70,r*.60),(x+L*.45,r*.70),(x+L*.2,r*.88),(x,r*1.0),(x-.02*r,r*.97),(x+.02*r,r*.92)],KUPFER,at=at,ribs=30,rib=.03)
  for k in (.12,.30,.48):lathe([(x+L*k-.02*r,r*(1.02-.55*k)),(x+L*k-.02*r,r*(1.09-.55*k)),(x+L*k+.05*r,r*(1.07-.55*k)),(x+L*k+.05*r,r*(1.0-.55*k))],DUNKEL,at=at,n=48)
  g=lambda k:tuple(c*power*k for c in glow);D=max(L*.62,r*.9);W=[(0,.92,.0),(.10,.90,.002),(.22,.85,.006),(.36,.77,.016),(.50,.67,.045),(.64,.56,.12),(.78,.44,.30)]
  for p,q in zip(W,W[1:]):lathe([(x+.02*r+D*p[0],r*p[1]),(x+.02*r+D*q[0],r*q[1])],SCHWARZ,at=at,n=48,glow=g((p[2]+q[2])/2),ribs=24,rib=.03)
  lathe([(x+.02*r+D*.78,r*.44),(x+.02*r+D*.80,r*.20)],SCHWARZ,at=at,glow=g(.55));lathe([(x+.02*r+D*.80,r*.22),(x+.02*r+D*.81,.002)],SCHWARZ,at=at,glow=tuple(power*.22+c*power*.5 for c in glow))
def cooler(x0,x1,y,z,w,h,n=9,mat=KUPFER,sides=(1,)):
 """Radiator: a pack of thin fins across the ship."""
 for k in range(n):q=x0+(x1-x0)*k/(n-1);Block([(q-.018,y,z,w,h),(q+.018,y,z,w,h)],QUADER,mat,200+k,60).build(sides,wear=.3)
def mast(x,y,z,h,sides=(1,),lean=-.25,tip=AMPEL):
 for e in sides:tube([(x,y*e,z),(x+lean*h,y*e*1.02,z+h)],.016,DUNKEL,8);ball(x+lean*h,y*e*1.02,z+h,.03,SCHWARZ,tip,3.)
def fin(x0,x1,y,z0,h,sweep=.6,lean=.0,t=.05,mat=GRAU,sides=(1,),tint=(.1,.1,.1),tip=.0,seed=60):
 """Upright fin, built lying and set up: a thin block whose length runs upwards."""
 b=Block([(0,0,0,(x1-x0)/2,t),(h,0,0,(x1-x0)/2*.52,t*.6)],QUADER,mat,seed,80);b.seams(.3,.9,.05)
 if tip:b.color(range(8),h*(1-tip),h)
 s=b.s;keep=[];old=werft.mesh
 # lay the block on its foot: x -> up, y -> back, z -> side
 def put(name,V,q,*a,**k):
  V=np.asarray(V,float);x,y_,z_=V[:,0],V[:,1],V[:,2]
  for e in sides:W=np.c_[(x0+x1)/2-sweep*x+y_,e*(y+z_+lean*x),z0+x];old(name,W,q if e<0 else np.asarray(q)[:,::-1],*a,**k)
 g=globals();m=g['mesh'];g['mesh']=put
 try:b.build((1,),tint)
 finally:g['mesh']=m
def geschuetz(name,x,y,z,L,k,tint=(.1,.1,.1),twin=True):
 """Side gun: slab sided housing on a turning ring, long square barrels with cooling jackets."""
 b=Block([(x-.55*k,y,z,.20*k,.13*k),(x-.42*k,y,z,.30*k,.19*k),(x+.28*k,y,z,.28*k,.18*k),(x+.52*k,y,z-.02*k,.20*k,.11*k)],octo(.35,.5),GRAU,71,110);b.seams(.2,.5,.0).vent(x-.30*k,x+.05*k,2,.25,.75,5).plate(x+.08*k,x+.40*k,2,.15,.85,.02,accent=.9,bolts=0);b.build(tint=tint,part=name)
 for e in ((-1,1) if twin else (0,)):
  w=y+e*.115*k;Block([(x+.45*k,w,z,.062*k,.062*k),(x+.45*k+(L-.45*k)*.42,w,z,.062*k,.062*k)],QUADER,DUNKEL,72,90).vent(x+.55*k,x+.45*k+(L-.45*k)*.38,2,.2,.8,7).build(part=name);tube([(x+.45*k,w,z),(x+L-.05*k,w,z)],.034*k,BLANK,12,part=name)
  Block([(x+L-.26*k,w,z,.055*k,.055*k),(x+L,w,z,.05*k,.05*k)],QUADER,DUNKEL,73,110).vent(x+L-.22*k,x+L-.05*k,2,.2,.8,3).build(part=name)
def paar(i,x,y,z,L,k,tint,twin=True):
 werft.note('sides',x+L,y,z)
 for e,n in ((1,'a'),(-1,'b')):geschuetz(n+str(i),x,y*e,z,L,k,tint,twin)
def hauptgeschuetz(x,y,z,L,k,tint=(.1,.1,.1),part='m'):
 """Centre gun: long rail cannon, two rails around a burning channel."""
 werft.note('centre',x+L,y,z);b=Block([(x-.9*k,y,z,.26*k,.20*k),(x-.7*k,y,z,.40*k,.28*k),(x+.35*k,y,z,.38*k,.27*k),(x+.70*k,y,z,.26*k,.18*k)],octo(.35,.5),GRAU,81,100);b.seams(.25,.6,.0).vent(x-.60*k,x-.1*k,2,.22,.78,7).plate(x+.0*k,x+.32*k,2,.1,.9,.03,accent=.9);b.tech(x-.6*k,x+.3*k,0,.2,.8,.05,.5).tech(x-.6*k,x+.3*k,4,.2,.8,.05,.5);b.build(tint=tint,part=part)
 a,c=x+.6*k,x+L
 for e in (1,-1):
  r=Block([(a,y+e*.13*k,z,.065*k,.12*k),(a+(c-a)*.75,y+e*.13*k,z,.06*k,.10*k),(c,y+e*.12*k,z,.045*k,.06*k)],QUADER,DUNKEL,82,90);r.seams(.2,.5,.0)
  for q in range(5):t=a+(c-a)*(.10+.15*q);r.plate(t,t+.09*(c-a),2,.0,1.,.03*k,BLANK,bolts=0)
  r.build(part=part)
 tube([(a,y,z),(c-.12*k,y,z)],.045*k,SCHWARZ,10,part=part);ball(c-.12*k,y,z,.05*k,SCHWARZ,(.25,.75,1.),2.4,part=part)
def werfer(x,y,z,k,tint=(.1,.1,.1),part='w',sides=(1,-1),cols=3,rows=2):
 """Rocket box: square tubes with red tips, tilted up a little."""
 werft.note('racks',x+.6*k,y,z+.22*k);W=cols*.115*k+.03*k;H=rows*.115*k+.03*k;zz=z+H+.05*k
 for e in sides:
  b=Block([(x-.62*k,y*e,zz-.06*k,W,H),(x+.5*k,y*e,zz+.06*k,W,H)],QUADER,DUNKEL,91,90);b.seams(.25,.6,.0).plate(x-.5*k,x-.1*k,2,.1,.9,.02,GRAU).plate(x+.0*k,x+.35*k,2,.1,.9,.02,GRAU,accent=.9);b.build(tint=tint,part=part)
  for i in range(cols):
   for j in range(rows):
    w,h=y*e+(i-(cols-1)/2)*.225*k,zz+.06*k+(j-(rows-1)/2)*.225*k;lathe([(x+.40*k,.095*k),(x+.54*k,.095*k),(x+.54*k,.078*k),(x+.44*k,.074*k)],GRAU,part,(0,w,h),16);lathe([(x+.44*k,.066*k),(x+.50*k,.060*k),(x+.60*k,.030*k),(x+.63*k,.002)],(.30,.020,.012,.2,.4,1),part,(0,w,h),14)
  Block([(x-.25*k,y*e,z+.0*k,.16*k,.07*k),(x+.2*k,y*e,z+.0*k,.16*k,.07*k)],QUADER,DUNKEL,92,70).build(part=part)
def sockel(x,y,z,k,part='',sides=(1,-1)):
 """Empty gun station: flat turning ring with four bolts and a contact light."""
 for e in sides:
  P=[(-.10*k,.27*k),(.0,.27*k),(.0,.22*k),(.035*k,.215*k),(.05*k,.19*k),(.05*k,.12*k),(.01*k,.11*k),(.01*k,.002)];n=40;a=np.arange(n)/n*2*pi;Q=np.array(P);V=np.stack([Q[:,1][:,None]*np.cos(a)+x,Q[:,1][:,None]*np.sin(a)+y*e,np.broadcast_to(Q[:,0][:,None],(len(Q),n))+z],-1).reshape(-1,3);C=np.tile(np.array(DUNKEL[:3],F),(len(V),1));C[3*n:5*n]=BLANK[:3];g=np.zeros((len(V),3),F);g[-n:]=np.array((.25,.75,1.))*1.2;mesh('ring',V,grid(len(Q),n,True)[:,::-1],C,np.tile([.8,.36,0],(len(V),1)),g,part,flat=True)
