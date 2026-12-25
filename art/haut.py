"""Skins: closed armour as a height field with its own material per point. Own designs, no renderer.
Grid axes: x forward, y to the side, height up. Ships are drawn on one half and mirrored.
A skin can also be wrapped around an axis (engines, barrels, drums)."""
import numpy as np,cv2,random
from math import pi,cos,sin,sqrt
F=np.float32
#            r    g    b  metal rough  grime
STEEL =(.105,.108,.115,.90,.34,.8)
DARK  =(.030,.031,.035,.75,.42,.6)
ARMOR =(.060,.062,.066,.45,.44,1.)
PLATE =(.092,.093,.094,.55,.42,1.)
COPPER=(.200,.100,.045,.95,.36,.9)
RUBBER=(.012,.012,.013,.0,.62,.4)
CYAN,AMBER,RED=(.10,.62,1.),(1.,.36,.05),(1.,.05,.02)
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def noise(shape,cells,seed,octaves=5,gain=.55,stretch=(1,1)):
 r=np.random.default_rng(seed);out=np.zeros(shape,F);amp=1.;tot=0
 for o in range(octaves):
  n=(max(2,int(cells*2**o*shape[0]/max(shape)/stretch[0])+2),max(2,int(cells*2**o*shape[1]/max(shape)/stretch[1])+2))
  out+=amp*cv2.resize(r.random(n,F),(shape[1],shape[0]),interpolation=cv2.INTER_CUBIC);tot+=amp;amp*=gain
 return out/tot
class Skin:
 def __init__(s,x0,x1,y1,res=100,seed=1,half=True,pad=1.0):
  s.x0,s.x1,s.res,s.half,s.seed=x0,x1,res,half,seed;s.y0=-pad if half else -y1;s.y1=y1
  s.nx,s.ny=int((x1-x0)*res)+1,int((s.y1-s.y0)*res)+1;S=(s.nx,s.ny)
  s.H=np.full(S,-9,F);s.C=np.zeros(S+(3,),F);s.M=np.zeros(S,F);s.R=np.full(S,.5,F);s.D=np.ones(S,F);s.G=np.zeros(S+(3,),F)
  s.accent=np.zeros(S,F);s.r=random.Random(seed)
 # ---- masks
 def px(s,p):return np.array([[(q[1]-s.y0)*s.res,(q[0]-s.x0)*s.res] for q in p],F)
 def mask(s,*polys):
  m=np.zeros((s.nx,s.ny),np.uint8)
  for p in polys:
   p=np.asarray(p,F);both=[p]+([p*[1,-1]] if s.half else [])
   for q in both:cv2.fillPoly(m,[np.round(s.px(q)*16).astype(np.int32)],255,cv2.LINE_8,4)
  return m
 def disc(s,x,y,r):
  m=np.zeros((s.nx,s.ny),np.uint8)
  for e in ((1,-1) if s.half else (1,)):cv2.circle(m,tuple(int(round(v)) for v in s.px([(x,y*e)])[0]),int(r*s.res),255,-1)
  return m
 def inside(s,m):return cv2.distanceTransform(m,cv2.DIST_L2,5)/s.res
 def box(s,m):
  a=np.flatnonzero(m.any(1));b=np.flatnonzero(m.any(0));return a[0],a[-1]+1,b[0],b[-1]+1
 def put(s,where,mat,k=1.):
  """Material on a boolean mask."""
  c=np.array(mat[:3],F)*k;s.C[where]=c;s.M[where],s.R[where],s.D[where]=mat[3:6];s.accent[where]=0;s.G[where]=0
 def height(s,x,y):
  return float(s.H[int((x-s.x0)*s.res),int((y-s.y0)*s.res)])
 # ---- bodies
 def slab(s,poly,z0,z1,r,mat=ARMOR,round_=False,tilt=(0,0),ref=(0,0)):
  """Solid body over an outline. The shoulder of width r is straight or rounded."""
  m=s.mask(poly) if not isinstance(poly,np.ndarray) or poly.ndim==2 and poly.shape!=(s.nx,s.ny) else poly
  d=np.clip(s.inside(m)/r,0,1);f=np.sqrt(1-(1-d)**2) if round_ else d;z=z0+(z1-z0)*f
  if tilt!=(0,0):z=z+((np.arange(s.nx,dtype=F)/s.res+s.x0-ref[0])*tilt[0])[:,None]*f+((np.abs(np.arange(s.ny,dtype=F)/s.res+s.y0)-ref[1])*tilt[1])[None]*f
  w=(m>0)&(z>s.H);s.H[w]=z[w].astype(F);s.put(w,mat);return m
 def armor(s,poly,t=.07,bevel=.05,mat=PLATE,accent=0,bolts=.0,gap=.03,on=None):
  """Armour plate that follows the body below, with a shadow gap around it and bolts along its edge."""
  m=s.mask(poly);d=s.inside(m);out=cv2.distanceTransform(255-m,cv2.DIST_L2,3)/s.res;body=s.H>-8
  g=body&(out>0)&(out<gap);s.H[g]-=.05*(1-out[g]/gap)**.5;s.C[g]*=.35
  w=(m>0)&body;z=t*np.clip(d/bevel,0,1);s.H[w]+=z[w];s.put(w,mat)
  if accent:s.accent[w&(d>bevel*.6)]=accent
  if bolts:
   P=np.asarray(poly,F);n=len(P);c=P.mean(0)
   for i in range(n):
    a,b=P[i],P[(i+1)%n];L=np.linalg.norm(b-a);k=max(1,int(L/bolts))
    u=(b-a)/max(L,1e-6);nrm=np.array([-u[1],u[0]]);nrm*=np.sign(np.dot(c-a,nrm)) or 1
    for j in range(k):q=a+(b-a)*(j+.5)/k+nrm*(bevel+.045);s.stud(*q,.022,.016)
  return m
 def stud(s,x,y,r,h,mat=STEEL):
  for e in ((1,-1) if s.half else (1,)):
   cx,cy=(x-s.x0)*s.res,(y*e-s.y0)*s.res;n=int(r*s.res)+1;i,j=int(round(cx)),int(round(cy))
   if i-n<0 or j-n<0 or i+n>=s.nx or j+n>=s.ny:continue
   yy,xx=np.mgrid[-n:n+1,-n:n+1];q=np.sqrt(np.clip(1-(xx**2+yy**2)/max(1,(r*s.res)**2),0,1));A=s.H[i-n:i+n+1,j-n:j+n+1]
   if A.min()<-8:continue
   A+=h*q
 def trench(s,poly,depth=.16,bevel=.04,fill=1.,scale=1.,mat=DARK):
  """Cut into the armour and fill the floor with machinery."""
  m=s.mask(poly) if not isinstance(poly,np.ndarray) else poly;d=s.inside(m);w=(m>0)&(s.H>-8);s.H[w]-=(depth*np.clip(d/bevel,0,1))[w];s.put(w,mat)
  if fill:s.greeble(((d>bevel*1.3)&w).astype(np.uint8)*255,depth*.95,fill,scale)
 def rects(s,m,lo,hi,tries):
  a,b,c,d=s.box(m) if m.any() else (0,1,0,1);I=cv2.integral((m>0).astype(np.uint8));used=np.zeros((s.nx,s.ny),np.uint8)
  for _ in range(tries):
   k=s.r.random()**1.8;L=(lo+(hi-lo)*k)*s.res;q=s.r.choice((1,1,1.6,2.4,3.6));h,w=(L,L/q) if s.r.random()<.55 else (L/q,L);h,w=max(3,int(h)),max(3,int(w))
   if b-a<=h or d-c<=w:continue
   i,j=s.r.randrange(a,b-h),s.r.randrange(c,d-w)
   if I[i+h,j+w]-I[i,j+w]-I[i+h,j]+I[i,j]<h*w or used[i:i+h,j:j+w].any():continue
   used[max(0,i-1):i+h+1,max(0,j-1):j+w+1]=1;yield i,j,h,w
 def greeble(s,m,top,fill=1.,scale=1.):
  """Machinery: blocks, lying cylinders, coolers, fans, contacts."""
  area=(m>0).sum()/s.res**2;n=int(area*420*fill/scale**2)
  for i,j,h,w in s.rects(m,.045*scale,.34*scale,min(n,9000)):
   A=s.H[i:i+h,j:j+w];base=float(np.median(A));yy=(np.arange(h,dtype=F)+.5)/h;xx=(np.arange(w,dtype=F)+.5)/w;z=top*s.r.uniform(.25,1.);kind=s.r.random();mat=s.r.choice((DARK,DARK,STEEL,STEEL,ARMOR,PLATE,COPPER)) if s.r.random()<.75 else DARK
   e=np.minimum(np.minimum(np.arange(h),np.arange(h)[::-1])[:,None],np.minimum(np.arange(w),np.arange(w)[::-1])[None]).astype(F);ed=np.clip((e+1)/(.018*s.res+1),0,1)
   mat=DARK if min(h,w)<.05*s.res else mat
   if kind<.34:q=z*ed
   elif kind<.60: # cylinder with clamps
    t=xx[None] if h>=w else yy[:,None];u=yy[:,None] if h>=w else xx[None];q=np.minimum(z,max(h,w)/s.res)*np.sqrt(np.clip(1-(2*t-1)**2,0,1))*np.where((u*max(3,int(max(h,w)/(.07*s.res))))%1<.28,1.12,.92);q=np.broadcast_to(q,(h,w))
   elif kind<.82: # cooling fins
    u=yy[:,None] if h>=w else xx[None];k=max(2,int(max(h,w)/(.042*s.res)));q=np.broadcast_to(z*np.where((u*k)%1<.5,1.,.35),(h,w))*ed
   elif min(h,w)>.10*s.res: # fan
    rr=np.hypot(yy[:,None]-.5,(xx[None]-.5)*1.)*2;an=np.arctan2(yy[:,None]-.5,xx[None]-.5);q=z*np.where(rr>1,0.,np.where(rr>.82,1.,np.where(rr<.25,.8,.35+.35*((an/pi*4+rr)%1))))
   else:q=z*ed*.7
   s.H[i:i+h,j:j+w]=base+q;s.put((slice(i,i+h),slice(j,j+w)),mat,s.r.uniform(.7,1.25))
   if s.r.random()<.022 and min(h,w)>5:
    c=s.r.choice((CYAN,CYAN,CYAN,AMBER));k=max(1,min(h,w)//4);s.G[i+k:i+k+max(2,k),j+k:j+w-k]=np.array(c)*2.2
 def panels(s,m,lo=.25,hi=.8,groove=.022,depth=.03,relief=.022,busy=.30,angle=0):
  """Splits an area into panels: seams, small steps, hatches, louvres, sockets."""
  if not m.any():return
  a,b,c,d=s.box(m);todo=[(a,b,c,d)];g=max(1,int(round(groove*s.res)));R=s.r;ok=(m>0)&(s.H>-8)
  while todo:
   a,b,c,d=todo.pop();h,w=(b-a)/s.res,(d-c)/s.res
   if max(h,w)>hi or (max(h,w)>lo*1.6 and R.random()<.72):
    if min(h,w)<lo*.5 and max(h,w)<lo*2:pass
    else:
     t=R.uniform(.32,.68)
     if h>w*R.uniform(.8,1.3):q=int(a+(b-a)*t);todo+=[(a,q,c,d),(q,b,c,d)]
     else:q=int(c+(d-c)*t);todo+=[(a,b,c,q),(a,b,q,d)]
     continue
   o=ok[a:b,c:d]
   if not o.any():continue
   H,C=s.H[a:b,c:d],s.C[a:b,c:d];dz=R.uniform(-relief,relief);H[o]+=dz;C[o]*=R.uniform(.72,1.28)
   for sl in ((slice(0,g),slice(None)),(slice(None),slice(0,g))):q=o[sl];H[sl][q]-=depth;C[sl][q]*=.3
   if not o.all() or min(b-a,d-c)<.16*s.res or R.random()>busy:continue
   k=max(2,int(.05*s.res));A=H[k:-k,k:-k];CC=C[k:-k,k:-k];n,p=A.shape
   if n<5 or p<5:continue
   t=R.random()
   if t<.36: # louvres
    long=n>p;u=np.arange(n if long else p)/s.res;q=((u/.055)%1).astype(F);A+=(-.045+.04*q)[:,None] if long else (-.045+.04*q)[None];CC*=np.where(q<.35,.25,.8)[:,None,None] if long else np.where(q<.35,.25,.8)[None,:,None]
   elif t<.62: # hatch
    e=np.minimum(np.minimum(np.arange(n),np.arange(n)[::-1])[:,None],np.minimum(np.arange(p),np.arange(p)[::-1])[None]);A-=np.where(e<2,.035,0);A+=np.where(e>=3,.014,0);CC[e<2]*=.3
    for y,x in ((4,4),(4,p-5),(n-5,4),(n-5,p-5)):
     if 0<y<n-1 and 0<x<p-1:A[y-1:y+1,x-1:x+1]+=.02
   elif t<.86: # open machinery
    z=np.zeros((s.nx,s.ny),np.uint8);z[a+k:b-k,c+k:d-k]=255;s.trench(z,.09,.02,1.2,.62)
   else:
    f=R.choice((.4,1.7));CC*=f
 def pipe(s,pts,r=.05,mat=STEEL,lift=.3,clamps=.4,soft=.12):
  """Pipe lying on the body, with clamps."""
  P=[np.asarray(p,F) for p in pts];Q=[]
  P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]
  for i in range(1,len(P)-2):
   a,b,c,d=P[i-1:i+3]
   for t in np.arange(10)/10:Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
  Q.append(P[-2]);Q=np.array(Q)
  for e in ((1,-1) if s.half else (1,)):
   l=np.full((s.nx,s.ny),255,np.uint8);cv2.polylines(l,[np.round(s.px(Q*[1,e])*16).astype(np.int32)],False,0,1,cv2.LINE_8,4);w=l==0
   if not w.any():continue
   a,b,c,d=s.box(w);n=int(r*s.res)+3;a,b,c,d=max(0,a-n),min(s.nx,b+n),max(0,c-n),min(s.ny,d+n)
   q=cv2.distanceTransform(l[a:b,c:d],cv2.DIST_L2,5)/s.res;H=s.H[a:b,c:d];base=cv2.GaussianBlur(np.maximum(H,-1),(0,0),soft*s.res);z=base+np.sqrt(np.clip(r*r-q*q,0,None))+r*lift;o=(q<r)&(H>-8);H[o]=np.maximum(H[o],z[o]);W=np.zeros((s.nx,s.ny),bool);W[a:b,c:d]=o;s.put(W,mat)
  if clamps:
   L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
   for t in np.arange(clamps*.5,L[-1],clamps):
    x,y=np.interp(t,L,Q[:,0]),np.interp(t,L,Q[:,1]);s.block(x,y,.05,r*2.7,.03,DARK)
 def block(s,x,y,l,w,h,mat=STEEL,glow=None,bevel=.02):
  """Small box on top of what is there."""
  for e in ((1,-1) if s.half else (1,)):
   i,j=int((x-l/2-s.x0)*s.res),int((y*e-w/2-s.y0)*s.res);a,b=max(2,int(l*s.res)),max(2,int(w*s.res))
   if i<0 or j<0 or i+a>=s.nx or j+b>=s.ny:continue
   A=s.H[i:i+a,j:j+b]
   if A.min()<-8:continue
   ed=np.minimum(np.minimum(np.arange(a),np.arange(a)[::-1])[:,None],np.minimum(np.arange(b),np.arange(b)[::-1])[None]);A[:]=np.maximum(A,np.percentile(A,70)+h*np.clip((ed+1)/(bevel*s.res+1),0,1));z=(slice(i,i+a),slice(j,j+b));s.put(z,mat)
   if glow is not None:s.G[z]=np.array(glow,F)
 def slot(s,poly,color=CYAN,power=3.,depth=.05):
  """Recessed light."""
  m=s.mask(poly);k=cv2.dilate(m,np.ones((5,5),np.uint8))>0;s.H[k&(s.H>-8)]-=depth;s.C[k]*=.2;w=(m>0)&(s.H>-8);s.G[w]=np.array(color,F)*power
 def hazard(s,poly,pitch=.16):
  m=s.mask(poly)>0;x=np.arange(s.nx)[:,None]+np.arange(s.ny)[None];q=((x/s.res/pitch)%1)<.5;s.C[m&q]=(.21,.105,.014);s.C[m&~q]=(.012,.012,.012);s.M[m]=.1;s.R[m]=.5;s.accent[m]=0
 def text(s,t,x,y,h,color=(.30,.30,.29)):
  """Stencil on the armour, readable from starboard."""
  im=np.zeros((int(h*s.res*2),int(h*s.res*1.1*len(t))+8),np.uint8);k=h*s.res/22;cv2.putText(im,t,(2,int(h*s.res*1.4)),cv2.FONT_HERSHEY_DUPLEX,k,255,max(1,int(k*2.4)),cv2.LINE_AA);im=im[::-1].T if 0 else im
  im=cv2.rotate(im,cv2.ROTATE_90_CLOCKWISE)[:, ::-1][::-1][:, ::1];i,j=int((x-s.x0)*s.res),int((y-s.y0)*s.res);a,b=im.shape
  if i<0 or j<0 or i+a>s.nx or j+b>s.ny:return
  q=(im/255.)[...,None]*.8;A=s.C[i:i+a,j:j+b];A[:]=A*(1-q)+np.array(color,F)*q
 # ---- ageing
 def finish(s,tint=(.10,.10,.10),wear=1.,rust=1.,cloud=1.):
  """Mirror, then age: chipped edges, dirt in the seams, soot streaks, rust."""
  if s.half:
   k=int(round(-s.y0*s.res));f=lambda A:np.concatenate([A[:,k+1:][:,::-1],A[:,k:]],1)
   s.H,s.C,s.M,s.R,s.D,s.G,s.accent=map(f,(s.H,s.C,s.M,s.R,s.D,s.G,s.accent));s.y0=-(s.H.shape[1]-1)/2/s.res;s.ny=s.H.shape[1];s.half=False
  S=(s.nx,s.ny);body=s.H>-8;Z=np.where(body,s.H,0);w=body.astype(F);bl=lambda A,q:cv2.GaussianBlur(A,(0,0),q*s.res)
  def rel(q):return (Z-bl(Z,q)/np.maximum(bl(w,q),1e-3))*body
  fine,mid=rel(.022),rel(.11);n1=noise(S,26,s.seed,6);n2=noise(S,9,s.seed+1,6);n3=noise(S,60,s.seed+2,4);st=noise(S,46,s.seed+3,5,.6,stretch=(9,1))
  ac=(s.accent*smooth((n1*.6+n3*.4-.375-.12*np.clip(fine*30,0,1))/.03+.5))[...,None];s.C=s.C*(1-ac)+np.array(tint,F)*ac*(.75+.5*n2[...,None])
  dirt=np.clip(-mid*9-fine*14,0,1)*s.D;s.C*=(1-.80*dirt)[...,None]
  soot=smooth((st-.50)/.22)*smooth((n2-.36)/.3)*s.D;s.C*=(1-.42*cloud*soot)[...,None];s.R+=.12*soot
  s.C*=(1-.26*cloud+.52*cloud*n2)[...,None]
  ru=smooth((n1*.6+n3*.4-.545)/.07)*np.clip(.30+dirt*1.2,0,1)*rust*s.D*.75;c=np.array((.115,.048,.018),F)*(.6+.8*n3[...,None]);s.C=s.C*(1-ru[...,None])+c*ru[...,None];s.M*=1-.8*ru;s.R+=.25*ru
  e=smooth((fine*26-.42+(n3-.5)*1.9+(n2-.5)*1.2)/.40)*wear*.70*(s.D>.5);s.C=s.C*(1-e[...,None])+np.array((.27,.268,.265),F)*(.75+.5*n1[...,None])*e[...,None];s.M=s.M*(1-e)+.95*e;s.R=s.R*(1-e)+.30*e
  scr=(noise(S,300,s.seed+5,2,.5,stretch=(14,1))>.80)*(n1>.5);scr&=s.D>.3;s.C[scr]=s.C[scr]*.5+.10
  s.R=np.clip(s.R+(n3-.5)*.22*(.4+.6*cloud),.16,.9);s.Z=np.where(body,s.H,0);s.H=s.H+((n3-.5)*.006*body+(n1-.5)*.012*body)*cloud;return s
