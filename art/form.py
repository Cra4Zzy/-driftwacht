"""Modelling kit for ships, modules and the gate. Pure geometry, no renderer.
Axes: x forward, y side, z up. Every part is a small solid with chamfered edges."""
import json,gzip,struct,random
import numpy as np
from math import pi,cos,sin,sqrt,atan2
from contextlib import contextmanager
IRON,COAL,OLIVE,DRAB,STEEL,ALU,RIM,GOLD,GLASS,PAINT,MARK,GLOW,CORE,LAMP,BRASS,SKIN,HAZARD,CIRCUIT,MESH=range(19)
#        r    g    b   light  metal rough plate wear
LOOK={IRON:(.060,.060,.070,0,.72,.38,.42,.35),COAL:(.018,.017,.020,0,.55,.52,0,.1),
 OLIVE:(.125,.122,.082,0,.18,.58,.62,.45),DRAB:(.075,.072,.050,0,.3,.55,.5,.4),
 STEEL:(.17,.172,.19,0,.88,.31,0,.25),ALU:(.46,.46,.50,0,.94,.25,0,.12),RIM:(.68,.68,.71,0,.96,.17,0,0),
 GOLD:(.50,.33,.12,0,.92,.27,0,.12),GLASS:(.012,.016,.022,0,.4,.09,0,0),
 PAINT:(.12,.118,.09,0,.2,.52,.6,.5),MARK:(.22,.035,.02,0,.1,.5,.5,.6),
 GLOW:(.1,.5,1,1.7,0,1,0,0),CORE:(.55,.85,1,3.2,0,1,0,0),LAMP:(1,.93,.78,2.2,0,1,0,0),
 BRASS:(.30,.17,.07,0,.9,.33,0,.2),SKIN:(.10,.10,.112,0,.6,.42,.9,.4),
 HAZARD:(.30,.15,.014,0,.3,.45,0,.8),CIRCUIT:(.016,.02,.026,0,.5,.32,0,.1),MESH:(.10,.10,.11,0,.85,.35,0,.2)}
V=lambda *p:np.array(p,float)
def flow(P,k=4):
 """Catmull-Rom through the points, k steps per span."""
 P=np.asarray(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);out=[]
 for i in range(1,len(Q)-2):
  a,b,c,d=Q[i-1:i+3]
  for t in np.arange(k)/k:out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
 return np.array(out+[Q[-2]])
def unit(v):return v/max(1e-9,np.linalg.norm(v))
class Form:
 def __init__(s,id,look={},grain=1):
  s.id,s.look,s.grain=id,{**LOOK,**look},grain;s.P,s.F,s.M=[],[],[];s.m=np.eye(4);s.r=random.Random(id)
 # ---- placement
 @contextmanager
 def at(s,x=0,y=0,z=0,rx=0,ry=0,rz=0,k=1,flip=False):
  old=s.m;T=np.eye(4);c,d=cos(rz),sin(rz);A=np.array([[c,-d,0],[d,c,0],[0,0,1]])
  c,d=cos(ry),sin(ry);A=A@np.array([[c,0,d],[0,1,0],[-d,0,c]]);c,d=cos(rx),sin(rx);A=A@np.array([[1,0,0],[0,c,-d],[0,d,c]])
  if flip:A=A@np.diag([1,-1,1])
  T[:3,:3]=A*(k if np.isscalar(k) else np.diag(k));T[:3,3]=x,y,z;s.m=old@T
  try:yield s
  finally:s.m=old
 def ring(s,n,axis='x',start=0,**kw):
  """Runs the body n times, turned around an axis: for a in f.ring(4): ..."""
  for i in range(n):
   with s.at(**{'r'+axis:start+2*pi*i/n},**kw):yield i
 def pair(s,**kw):
  for d in (False,True):
   with s.at(flip=d,**kw):yield -1 if d else 1
 def add(s,v,f,m):
  v=np.asarray(v,float)@s.m[:3,:3].T+s.m[:3,3];k=len(s.P)
  if np.linalg.det(s.m[:3,:3])<0:f=[q[::-1] for q in f]
  s.P.append(v);base=sum(map(len,s.P[:-1])) if k<2 else s.n;s.n=base+len(v)
  for i,q in enumerate(f):s.F.append(tuple(base+j for j in q));s.M.append(m if np.isscalar(m) else m[i])
 # ---- solids
 def loft(s,rows,m,caps=True,edge=None):
  rows=[np.asarray(r,float) for r in rows];n=len(rows[0]);v=np.concatenate(rows);f,ms=[],[]
  c=v.mean(0);
  if caps:f+=[tuple(range(n-1,-1,-1)),tuple(range((len(rows)-1)*n,len(rows)*n))];ms+=[m if edge is None else edge]*2
  for i in range(len(rows)-1):
   for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j));ms.append(m[i] if isinstance(m,(list,tuple)) else m)
  ms=[x if np.isscalar(x) else x[0] for x in ms]
  # Turn the shell outward.
  vol=0
  for q in f:
   a=v[q[0]]-c
   for j in range(1,len(q)-1):vol+=np.dot(a,np.cross(v[q[j]]-c,v[q[j+1]]-c))
  if vol<0:f=[q[::-1] for q in f]
  s.add(v,f,ms)
 def plate(s,pts,z,h,m,lip=.03,edge=STEEL,top=None):
  """Flat plate over an outline, with a chamfered rim of its own material."""
  p=np.asarray(pts,float);A=np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))
  if A<0:p=p[::-1]
  lip=min(lip,abs(h)*.45);q=s.inset(p,lip if top is None else top)
  row=lambda o,Z:np.c_[o,np.full(len(o),Z)]
  if h>0:rows,ms=[row(q,z),row(p,z+lip),row(p,z+h-lip),row(q,z+h)],[edge,m,edge]
  else:rows,ms=[row(p,z),row(p,z+h)],[m]
  n=len(p);v=np.concatenate(rows);f=[tuple(range(n-1,-1,-1)),tuple(range((len(rows)-1)*n,len(rows)*n))];M=[m,m]
  for i in range(len(rows)-1):
   for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j));M.append(ms[i])
  s.add(v,f,M)
 @staticmethod
 def inset(p,d):
  a=np.roll(p,1,0);b=np.roll(p,-1,0);u=p-a;w=b-p;u/=np.linalg.norm(u,axis=1)[:,None]+1e-9;w/=np.linalg.norm(w,axis=1)[:,None]+1e-9
  n1=np.c_[-u[:,1],u[:,0]];n2=np.c_[-w[:,1],w[:,0]];k=np.clip(1+np.sum(n1*n2,1),.35,2);return p+(n1+n2)/k[:,None]*d
 def box(s,x,y,z,l,w,h,m,lip=.025,edge=STEEL):
  l,w=l/2,w/2;s.plate([(x-l,y-w),(x+l,y-w),(x+l,y+w),(x-l,y+w)],z-h/2,h,m,min(lip,l*.5,w*.5),edge)
 def turn(s,prof,m,y=0,z=0,n=32,closed=False,phase=0,squash=1):
  """Lathe around x. prof: [(x,r[,material of the band before it])]."""
  rows,ms=[],[]
  for q in prof:
   rows.append([(q[0],y+q[1]*cos(2*pi*j/n+phase),z+q[1]*squash*sin(2*pi*j/n+phase)) for j in range(n)]);ms.append(q[2] if len(q)>2 else m)
  if closed:rows.append(rows[0]);ms.append(ms[0])
  s.loft(rows,ms[1:],caps=not closed,edge=ms[0])
 def rod(s,x0,x1,y,z,r,m,r2=None,n=20):s.turn([(x0,r),(x1,r if r2 is None else r2)],m,y,z,n)
 def hoop(s,x0,x1,r0,r1,m,y=0,z=0,n=40):
  """Hollow ring around x, outer radius r1, inner r0."""
  c=min(.02,(x1-x0)*.25,(r1-r0)*.3);s.turn([(x0,r0),(x0,r1-c),(x0+c,r1),(x1-c,r1),(x1,r1-c),(x1,r0)],m,y,z,n,closed=True)
 def pipe(s,pts,r,m,n=12,r2=None):
  P=list(flow(pts)) if len(pts)>2 else [np.asarray(p,float) for p in pts];rows=[];u=None
  for i,p in enumerate(P):
   d=unit((P[min(i+1,len(P)-1)]-P[max(i-1,0)]));
   if u is None:u=unit(np.cross(d,V(0,0,1) if abs(d[2])<.9 else V(0,1,0)))
   u=unit(u-d*np.dot(u,d));w=np.cross(d,u);R=r if r2 is None else r+(r2-r)*i/(len(P)-1)
   rows.append([p+R*(u*cos(2*pi*j/n)+w*sin(2*pi*j/n)) for j in range(n)])
  s.loft(rows,m)
 def blade(s,path,w,h,m,up=V(0,0,1),edge=STEEL,curve=4):
  """Bar with a chamfered section along a path. w and h may change along it."""
  n=len(path);W=w if hasattr(w,'__len__') else [w]*n;H=h if hasattr(h,'__len__') else [h]*n;rows=[]
  if n>2 and curve:Z=flow(np.c_[np.asarray(path,float),W,H],curve);P,W,H=list(Z[:,:3]),np.maximum(Z[:,3],.004),np.maximum(Z[:,4],.004);n=len(P)
  else:P=[np.asarray(p,float) for p in path]
  for i,p in enumerate(P):
   d=unit(P[min(i+1,n-1)]-P[max(i-1,0)]);side=unit(np.cross(up,d));t=np.cross(d,side);a,b=W[i]/2,H[i]/2;c=min(a,b)*.38
   rows.append([p+side*q[0]+t*q[1] for q in [(-a,-b+c),(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c)]])
  k=len(rows[0]);v=np.concatenate(rows);f=[tuple(range(k-1,-1,-1)),tuple(range((n-1)*k,n*k))];M=[edge,edge]
  for i in range(n-1):
   for j in range(k):f.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j));M.append(edge if j%2==0 else m)
  s.solidface(v,f,M)
 def scales(s,path,w,h,ms,n=12,up=V(0,0,1),gap=.12,rib=COAL,edge=STEEL,over=.0):
  """Armoured curve: a dark core with separate chamfered links around it."""
  k=len(path);W=w if hasattr(w,'__len__') else [w]*k;H=h if hasattr(h,'__len__') else [h]*k
  Z=flow(np.c_[np.asarray(path,float),W,H],24);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Z[:,:3],axis=0),axis=1))];get=lambda t:np.array([np.interp(t*L[-1],L,Z[:,j]) for j in range(5)])
  core=[get(t) for t in np.linspace(0,1,n*2+1)];s.blade([c[:3] for c in core],[max(.004,c[3]*.72) for c in core],[max(.004,c[4]*.72) for c in core],rib,up,rib,0)
  for i in range(n):
   q=[get((i+gap/2+(1-gap+over)*t)/n) for t in (0,.12,.5,.88,1)];lift=1+s.r.uniform(0,.08)
   s.blade([c[:3] for c in q],[max(.004,c[3]*lift*(.9 if j in(0,4) else 1)) for j,c in enumerate(q)],[max(.004,c[4]*lift*(.86 if j in(0,4) else 1)) for j,c in enumerate(q)],ms[i%len(ms)],up,edge,0)
 def solidface(s,v,f,M):
  c=v.mean(0);vol=0
  for q in f:
   for j in range(1,len(q)-1):vol+=np.dot(v[q[0]]-c,np.cross(v[q[j]]-c,v[q[j+1]]-c))
  s.add(v,[q[::-1] for q in f] if vol<0 else f,M)
 # Longitudinal armour: flat crown, sloping cheeks, keel.
 FACE=[(-.62,-1),(.62,-1),(1,-.45),(1,.30),(.70,.86),(.34,1),(-.34,1),(-.70,.86),(-1,.30),(-1,-.45)]
 def hull(s,rows,m,y=0,z=0,face=None):
  face=face or s.FACE;s.loft([[(q[0],y+a*q[1],z+(q[3] if len(q)>3 else 0)+b*q[2]) for a,b in face] for q in rows],m)
 def segments(s,rows,ms,y=0,z=0,gap=.05,n=8,face=None,lift=(0,.05),rib=COAL):
  """The same body cut into armour rings of slightly different height."""
  X=[r[0] for r in rows];get=lambda x:[np.interp(x,X,[r[i] if len(r)>i else 0 for r in rows]) for i in (1,2,3)]
  s.hull([(r[0],r[1]*.93,r[2]*.93,r[3] if len(r)>3 else 0) for r in rows],rib,y,z,face)
  cut=np.linspace(X[0],X[-1],n+1)
  for i in range(n):
   a,b=cut[i]+gap/2,cut[i+1]-gap/2;l=s.r.uniform(*lift);knots=[a]+[x for x in X if a<x<b]+[b];c=.035
   R=[]
   for j,x in enumerate(knots):
    w,h,z0=get(x);R.append((x,w+l,h+l,z0))
   w,h,z0=get(a);w2,h2,z2=get(b)
   s.hull([(a-.0,w+l-c,h+l-c,z0),(a+c,*R[0][1:])]+R[1:-1]+[(b-c,*R[-1][1:]),(b,w2+l-c,h2+l-c,z2)],ms[i%len(ms)],y,z,face)
 # ---- recurring parts
 def nozzle(s,x,y,z,r,l,shell=IRON,glow=GLOW,core=CORE,petals=14):
  """Bell pointing to -x with a deep throat, ribs, petals and feed lines."""
  with s.at(x,y,z):
   s.turn([(l,r*.62),(l*.86,r*.8),(l*.55,r*.92),(l*.5,r*.92),(l*.2,r*.8),(0,r*.74)],shell)
   for k,q in enumerate((.9,.72,.54,.36,.18)):s.hoop(l*q-.03,l*q+.03,r*.6,r*(.97 if k%2 else 1.02),(STEEL,ALU)[k%2])
   s.turn([(.05,r*.66),(-r*.35,r*.8),(-r*.95,r*.94),(-r*1.02,r*.92),(-r*1.0,r*.86),(-r*.4,r*.7),(.03,r*.5)],[BRASS,STEEL,BRASS][0],closed=True,n=32)
   s.hoop(-r*.98,-r*.9,r*.84,r*.98,ALU,n=32)
   s.turn([(-r*.12,r*.62),(-r*.05,r*.62)],COAL);s.turn([(-r*.2,r*.5),(-r*.12,r*.5)],glow,n=20);s.turn([(-r*.3,r*.2),(-r*.19,r*.3)],core,n=16)
   for i in s.ring(petals):s.box(-r*.52,0,r*.93,r*.72,r*.2,r*.07,STEEL if i%2 else IRON,.012,ALU)
   for i in s.ring(6,start=.3):s.pipe([(l*.9,0,r*.78),(l*.5,0,r*1.06),(l*.1,0,r*1.0),(-r*.25,0,r*.95)],r*.045,ALU if i%2 else STEEL,8)
 def barrel(s,x0,x1,y,z,r=.07,tip=None):
  L=x1-x0
  for a,b,q,m in [(0,.24,1.45,IRON),(.22,.27,1.75,STEEL),(.27,.7,.72,ALU),(.68,.72,1.1,STEEL),(.72,.94,.98,IRON),(.93,1,1.3,STEEL)]:s.turn([(x0+a*L,r*q*.9),(x0+a*L+.02,r*q),(x0+b*L-.02,r*q),(x0+b*L,r*q*.9)],m,y,z,14)
  s.rod(x1-.01,x1+.012,y,z,r*.62,tip or COAL)
 def works(s,x0,x1,w,z,seed=1,rise=.12,k=1):
  """Exposed machinery on both sides of the keel: feed lines, housings, clips and cross links."""
  r=random.Random(s.id+str(seed));L=x1-x0
  for d in s.pair():
   q=random.Random(s.id+str(seed))
   for i in range(4):
    y=w*(.18+.24*i);h=z+rise*(1-(y/w)**2);a,b=sorted((q.uniform(0,.35),q.uniform(.62,1)));R=q.uniform(.02,.045)*k
    s.pipe([(x0+L*a,y,h),(x0+L*(a+b)/2,y+q.uniform(-.05,.05)*w,h+R*q.uniform(0,1.5)),(x0+L*b,y,h)],R,[STEEL,ALU,IRON,BRASS][i%4],8)
   n=max(3,int(L/(.24*k)))
   for i in range(n):
    x=x0+L*(i+.5)/n;y=w*q.uniform(.1,.8);h=z+rise*(1-(y/w)**2);l=L/n
    s.box(x,y,h+.03*k,l*q.uniform(.45,.95),w*q.uniform(.12,.34),q.uniform(.08,.2)*k,q.choice([IRON,IRON,STEEL,DRAB,COAL]),.018*k,q.choice([STEEL,ALU]))
    if i%2:s.pipe([(x,w*.06,h+.08*k),(x+.02,y,h+.13*k),(x+.03*k,w*.96,z-.02)],.018*k,ALU if i%4==1 else STEEL,7)
    if i%3==0:s.box(x,w*q.uniform(.75,.95),z+.03*k,.05*k,.06*k,.07*k,RIM,.01*k,RIM)
 def lamp(s,x,y,z,k=.05,m=LAMP):s.box(x,y,z,k*1.9,k*1.9,k*.8,COAL,.01);s.box(x,y,z+k*.5,k,k,k*.5,m,.008,m)
 # ---- small mechanics
 def hose(s,pts,r,m=COAL,step=None):
  """Corrugated hose with cuffs at both ends."""
  Z=flow(pts,24);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Z,axis=0),axis=1))];n=max(6,int(L[-1]/(step or r*.62)))*2;P=[np.array([np.interp(t*L[-1],L,Z[:,j]) for j in range(3)]) for t in np.linspace(0,1,n+1)];rows=[];u=None
  for i,p in enumerate(P):
   d=unit(P[min(i+1,n)]-P[max(i-1,0)])
   if u is None:u=unit(np.cross(d,V(0,0,1) if abs(d[2])<.9 else V(0,1,0)))
   u=unit(u-d*np.dot(u,d));w=np.cross(d,u);R=r if i%2 else r*.72;rows.append([p+R*(u*cos(2*pi*j/10)+w*sin(2*pi*j/10)) for j in range(10)])
  s.loft(rows,m)
  for a,b in ((0,3),(n,n-3)):s.pipe([P[a],P[b]],r*1.28,STEEL,10)
 def cables(s,pts,r=.02,n=5,spread=.05,ms=(COAL,BRASS,STEEL,MARK,COAL)):
  """Loose bundle: every strand sags a little differently."""
  for k in range(n):
   o=np.array([s.r.uniform(-1,1) for _ in range(3)])*spread;s.pipe([np.asarray(p,float)+o*(.35 if i in(0,len(pts)-1) else 1)+np.array([0,0,-spread*s.r.random()*(0<i<len(pts)-1)]) for i,p in enumerate(pts)],r*s.r.uniform(.7,1.2),ms[k%len(ms)],7)
 def band(s,x,r,w=.1,m=IRON,n=8,t=.045,bolt=ALU,start=0):
  """Bolted ring around the x axis."""
  s.hoop(x-w/2,x+w/2,r-t,r+t,m,n=36)
  for i in s.ring(n,start=start):s.box(x,0,r+t+.008,w*.42,w*.42,.03,bolt,.008,bolt)
 def coil(s,x0,x1,r,t,m=BRASS,turns=6,phase=0):s.pipe([(x0+(x1-x0)*i/(turns*8),r*cos(phase+i*pi/4),r*sin(phase+i*pi/4)) for i in range(turns*8+1)],t,m,7)
 def vent(s,x,y,z,l,w,h=.06,n=5,m=IRON):
  s.box(x,y,z,l,w,h,m,.018,ALU);s.box(x,y,z+h*.5,l*.84,w*.8,.012,COAL,.003,COAL)
  for i in range(n):s.box(x-l*.36+l*.72*i/(n-1),y,z+h*.62,l*.055,w*.78,.03,STEEL,.006)
 def crust(s,x0,x1,r,n=12,rows=5,rise=.1,seed=1,arc=(0,1),fill=.82,k=1,glow=.05):
  """Dense machinery around a drum: housings, plates, vents, pipes, lamps. arc in turns."""
  q=random.Random(s.id+'c%s'%seed);L=(x1-x0)/rows
  for j in range(n):
   a=2*pi*(arc[0]+(arc[1]-arc[0])*(j+.5)/n);W=2*pi*(arc[1]-arc[0])*r/n;i=0
   with s.at(rx=a):
    while i<rows:
     c=min(rows-i,q.choice((1,1,2,3)));x=x0+L*(i+c/2);l=L*c*.86;h=rise*q.uniform(.35,1.15);i+=c;t=q.random()
     if t>fill:s.pipe([(x-l*.5,0,r+rise*.3),(x,W*.1,r+rise*.75),(x+l*.5,0,r+rise*.3)],.022*k,q.choice((ALU,BRASS,COAL,STEEL)),7);continue
     m=q.choice((IRON,IRON,STEEL,PAINT,COAL,PAINT));w=W*q.uniform(.55,.92);s.box(x,0,r+h/2-.02,l,w,h+.04,m,.016*k,q.choice((STEEL,ALU,STEEL)))
     t=q.random();z=r+h+.005
     if t<.2:[s.box(x-l*.3+l*.6*e/3,0,z,l*.07,w*.7,.025*k,COAL if m!=COAL else STEEL,.005) for e in range(4)]
     elif t<.38:s.box(x,0,z,l*.55,w*.5,.03*k,CIRCUIT,.006,STEEL)
     elif t<.38+glow:s.box(x,0,z,min(l*.4,.08*k),min(w*.4,.05*k),.03*k,GLOW,.006,GLOW)
     elif t<.62:
      for e in (-1,1):s.box(x+e*l*.34,e*w*.28,z,.035*k,.035*k,.025*k,RIM,.006,RIM)
     elif t<.8:s.pipe([(x-l*.42,-w*.2,z+.01),(x+l*.42,-w*.2,z+.01)],.018*k,q.choice((ALU,BRASS)),7)
 # ---- parts that can be shown on their own, and the points where shots leave
 def group(s,name):
  from contextlib import contextmanager
  @contextmanager
  def g():
   a=len(s.F);yield;s.__dict__.setdefault('groups',[]).append((name,a,len(s.F)))
  return g()
 def tip(s,name,x,y,z):s.__dict__.setdefault('tips',{})[name]=[round(v,3) for v in (x,y,z)]
 # ---- export
 def save(s,folder,rays=28,reach=.35):
  from mathutils.bvhtree import BVHTree
  from mathutils import Vector
  P=np.concatenate(s.P);tri,mt,of=[],[],[];names=['']+sorted({g[0] for g in getattr(s,'groups',[])});belongs=np.zeros(len(s.F),int)
  for name,a,b in getattr(s,'groups',[]):belongs[a:b]=names.index(name)
  for i in np.argsort(belongs,kind='stable'): # the bare hull first, then part by part
   q=s.F[i]
   for j in range(1,len(q)-1):tri.append((q[0],q[j],q[j+1]));mt.append(s.M[i]);of.append(belongs[i])
  T=np.array(tri);mt=np.array(mt);of=np.array(of);A=P[T[:,0]];N=np.cross(P[T[:,1]]-A,P[T[:,2]]-A);area=np.linalg.norm(N,axis=1);ok=area>1e-9;T,mt,of,N,area=T[ok],mt[ok],of[ok],N[ok],area[ok];U=N/area[:,None]
  # Smooth only across shallow angles.
  use=[[] for _ in P]
  for i,t in enumerate(T):
   for a in t:use[a].append(i)
  key,out,idx={}, [],np.zeros(T.shape,int)
  for i,t in enumerate(T):
   for j,a in enumerate(t):
    o=np.array(use[a]);near=o[U[o]@U[i]>.78];n=unit(N[near].sum(0));k=(a,mt[i],*np.round(n*60).astype(int))
    if k not in key:key[k]=len(out);out.append((P[a],n,mt[i]))
    idx[i,j]=key[k]
  Q=np.array([o[0] for o in out]);NN=np.array([o[1] for o in out]);MM=np.array([o[2] for o in out])
  Q[np.abs(Q)<1e-6]=0;rad=float(np.linalg.norm(Q,axis=1).max());flat=float(np.hypot(Q[:,0],Q[:,1]).max());lo,hi=Q[:,2].min(),Q[:,2].max()
  # Openness of every corner: short rays against the finished model.
  solid=lambda q:BVHTree.FromPolygons([tuple(p) for p in P],[tuple(map(int,t)) for t in q]);tree=solid(T);bare=solid(T[of==0]) if of.any() and (of==0).any() else tree;home=np.zeros(len(Q),int);home[idx.ravel()]=np.repeat(of,3);g=np.random.default_rng(3).normal(size=(rays,3));g/=np.linalg.norm(g,axis=1)[:,None]
  far=rad*reach;ao=np.zeros(len(Q))
  for i in range(len(Q)):
   p=Vector(Q[i]+NN[i]*rad*.004);n=NN[i];sm=0
   for d in g:
    e=d+n*1.02;e/=np.linalg.norm(e)+1e-9;h=(tree if home[i] else bare).ray_cast(p,Vector(e),far)[3]
    sm+=1 if h is None else min(1,(h/far))**.7*.8
   ao[i]=sm/rays
  scale=float(np.abs(Q).max())*1.0001;v=np.zeros(len(Q),dtype=[('p','<i2',4),('n','i1',4),('i','u1',4)])
  v['p'][:,:3]=np.round(Q/scale*32767);v['n'][:,:3]=np.round(NN*127);v['i'][:,0]=MM;v['i'][:,1]=np.clip(ao*255,0,255)
  wide=len(Q)>65535;look=[s.look[i] for i in range(len(LOOK))]
  head=dict(vertices=len(Q),indices=int(T.size),wide=wide,unit=scale,radius=rad,flat=flat,low=float(lo),high=float(hi),span=2.05*rad,grain=s.grain,
   base=[c for l in look for c in l[:4]],kind=[c for l in look for c in l[4:]],glows=bool(np.isin(mt,[GLOW,CORE,LAMP]).any()))
  if len(names)>1:head['groups']={n:[int(3*np.argmax(of==i)),int(3*(of==i).sum())] for i,n in enumerate(names) if (of==i).any()};head['tips']=getattr(s,'tips',{})
  h=json.dumps(head).encode();h+=b' '*(-len(h)%4)
  raw=struct.pack('<I',len(h))+h+v.tobytes()+idx.astype('<u4' if wide else '<u2').tobytes()
  with open(folder+'/'+s.id+'.bin','wb') as f:f.write(gzip.compress(raw,9,mtime=0))
  print(s.id,len(Q),'Ecken',len(T),'Dreiecke',round(len(gzip.compress(raw,9))/1024),'KB')
