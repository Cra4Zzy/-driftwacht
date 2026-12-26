"""Hard surface workshop. Every armour plate, louvre, bolt and pipe is a solid of its own with chamfered edges.
Coordinates: x forward, y starboard, z up. Own designs."""
import bpy as b,numpy as np,werft
from math import pi,cos,sin
F=np.float32
#      colour          metal rough wear
HELL=((.205,.208,.206),.30,.44,1.);STAHL=((.095,.100,.108),.55,.40,1.);TIEF=((.045,.047,.052),.6,.42,.7);NACHT=((.012,.013,.015),.4,.5,.3)
BLANK=((.30,.30,.30),.95,.28,.5);KUPFER=((.30,.135,.045),.95,.32,.6);OXID=((.27,.085,.016),.1,.55,1.);GELB=((.20,.125,.03),.1,.5,1.);GLAS=((.010,.014,.020),.0,.06,0.)
U=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-12)
class Patch:
 """Four sided face a(0,0) b(1,0) c(1,1) d(0,1) with outer normal. Details lie on it in real lengths."""
 def __init__(p,a,q,c,d,mid=None):
  p.P=np.array([a,q,c,d],float);p.lu=(np.linalg.norm(p.P[1]-p.P[0])+np.linalg.norm(p.P[2]-p.P[3]))/2;p.lv=(np.linalg.norm(p.P[3]-p.P[0])+np.linalg.norm(p.P[2]-p.P[1]))/2
  p.n=U(np.cross(p.P[2]-p.P[0],p.P[3]-p.P[1]))
  if mid is not None and np.dot(p.n,p.P.mean(0)-np.array(mid))<0:p.n=-p.n
  p.u=U(p.P[1]-p.P[0]+p.P[2]-p.P[3]);p.v=U(np.cross(p.n,p.u));p.v*=np.sign(np.dot(p.v,p.P[3]-p.P[0]+p.P[2]-p.P[1])) or 1
 def at(p,u,v,h=0):
  u,v=np.asarray(u,float)[...,None],np.asarray(v,float)[...,None];return p.P[0]*(1-u)*(1-v)+p.P[1]*u*(1-v)+p.P[2]*u*v+p.P[3]*(1-u)*v+p.n*np.asarray(h,float)[...,None]
class Hart:
 def __init__(s,seed=1):s.r=np.random.default_rng(seed);s.B={};s.part='';s.e=1;s.T=None # T: (scale, offset) for parts taken from another ship
 def add(s,V,Q,mat,bev=.009,slot=0,tone=None,glow=None):
  k=(s.part,bev);B=s.B.setdefault(k,dict(V=[],Q=[],C=[],M=[],S=[],n=0));V=np.asarray(V,float);V=V if s.T is None else V*s.T[0]+np.array(s.T[1]);V=V*np.array([1,s.e,1]);n=len(V);t=s.r.uniform(.82,1.16) if tone is None else tone
  B['V'].append(V);B['Q']+=[tuple(int(i)+B['n'] for i in q) for q in Q];B['C'].append(np.tile(np.array(glow if glow else mat[0])*(1 if glow else t),(n,1)));B['M'].append(np.tile(mat[1:],(n,1)));B['S']+=[slot]*len(Q);B['n']+=n
 def prism(s,lo,hi,mat,bev=.009,**k):
  n=len(lo);s.add(np.r_[lo,hi],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,bev,**k)
 def loft(s,R,mat,bev=.02,**k):
  m,n=len(R),len(R[0]);s.add(np.concatenate(R),[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))]+[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)],mat,bev,**k)
 def box(s,c,l,w,h,mat,ax=None,bev=.008,taper=1.,**k):
  """Box standing on c. ax: length, width, up."""
  a,d,u=(np.eye(3) if ax is None else ax);c=np.asarray(c,float);q=[(-1,-1),(1,-1),(1,1),(-1,1)];s.prism([c+a*l/2*i+d*w/2*j for i,j in q],[c+u*h+a*l/2*i*taper+d*w/2*j*taper for i,j in q],mat,bev,**k)
 def beam(s,p,q,w,h,mat,up=(0,0,1),bev=.008,w2=None,h2=None,**k):
  p,q=np.asarray(p,float),np.asarray(q,float);a=U(q-p);d=U(np.cross(up,a));u=np.cross(a,d);R=lambda c,w,h:[c+d*w/2*i+u*h/2*j for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))];s.prism(R(p,w,h),R(q,w2 or w,h2 or h),mat,bev,**k)
 def turn(s,p,q,prof,mat,n=20,bev=.006,**k):
  """Turned part along p-q, profile of (share of the way, radius)."""
  p,q=np.asarray(p,float),np.asarray(q,float);a=U(q-p);d=U(np.cross(a,(.03,.05,1.) if abs(a[2])<.9 else (1.,0,0)));u=np.cross(a,d);t=np.arange(n)/n*2*pi;s.loft([p+(q-p)*f+r*(np.cos(t)[:,None]*d+np.sin(t)[:,None]*u) for f,r in prof],mat,bev,**k)
 def rod(s,p,q,r,mat,n=14,**k):s.turn(p,q,[(0,r),(1,r)],mat,n,**k)
 def pipe(s,P,r,mat,n=10,step=.05,**k):
  P=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];m=max(5,int(t[-1]/step));X=np.linspace(0,t[-1],m);C=np.stack([np.interp(X,t,P[:,i]) for i in range(3)],1)
  for _ in range(3):C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
  D=np.gradient(C,axis=0);D/=np.linalg.norm(D,axis=1)[:,None];d=np.cross(D,(.02,.03,1.));d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;u=np.cross(D,d);a=np.arange(n)/n*2*pi;s.loft([C[i]+r*(np.cos(a)[:,None]*d[i]+np.sin(a)[:,None]*u[i]) for i in range(m)],mat,.004,**k)
 def piston(s,p,q,r):
  p,q=np.asarray(p,float),np.asarray(q,float);m=p+(q-p)*.55;s.turn(p,m,[(0,r*.7),(.05,r),(.9,r),(.92,r*1.2),(1,r*1.2)],TIEF,16);s.rod(m,q,r*.55,BLANK,12);[s.turn(c-(0,r*1.3,0),c+(0,r*1.3,0),[(0,r*1.2),(1,r*1.2)],STAHL,14) for c in (p,q)]
 # ---- things lying on a patch, sizes in ship units
 def slab(s,p,q,lo,hi,mat,bev=.009,**k):
  q=np.asarray(q,float);u,v=q[:,0]/p.lu,q[:,1]/p.lv;s.prism(p.at(u,v,np.full(len(q),lo)),p.at(u,v,np.full(len(q),hi)),mat,bev,**k)
 def outline(s,x0,x1,y0,y1,c=0,kind=None):
  """Rectangle with cut corners or a notch."""
  w,h=x1-x0,y1-y0;c=min(c,w*.33,h*.33);P=[];hit=s.r.random(4)<.22 if kind is None else kind
  for i,(x,y,a,d) in enumerate(((x0,y0,1,1),(x1,y0,-1,1),(x1,y1,-1,-1),(x0,y1,1,-1))):
   if c and hit[i]:q=[(x,y+d*c),(x+a*c,y)];P+=q if i%2==0 else q[::-1]
   else:P.append((x,y))
  return P
 def bolts(s,p,x0,x1,y0,y1,h,r=.011):
  for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)):q=p.at(x/p.lu,y/p.lv,h-.004);s.turn(q,q+p.n*.014,[(0,r),(1,r*.8)],BLANK,6,.0)
 def greeble(s,p,x0,x1,y0,y1,d,top=.0,dens=1.):
  """Machinery in a bay whose floor is d deep."""
  w,h=x1-x0,y1-y0;ax=(p.u,p.v,p.n);r=s.r
  for _ in range(int(w*h*150*dens)+2):
   l=min(w*.6,r.choice((.05,.08,.12,.18))*r.uniform(.7,1.3));m=min(h*.6,r.choice((.035,.05,.08,.11))*r.uniform(.7,1.3));x,y=r.uniform(x0+l/2,x1-l/2),r.uniform(y0+m/2,y1-m/2);z=r.uniform(.25,1.)*(d+top);c=p.at(x/p.lu,y/p.lv,-d);k=r.random();M=(TIEF,STAHL,TIEF,STAHL,KUPFER,BLANK)[r.integers(6)]
   if k<.62:
    s.box(c,l,m,z,M,ax,.006,r.choice((1.,1.,.85)))
    if k<.25 and l>.06:[s.box(c+p.u*l*(i-1)*.28+p.n*z,l*.12,m*.8,.012,BLANK if i%2 else TIEF,ax,.003) for i in range(3)]
   elif k<.80:q=min(l,m)*.5;s.turn(c,c+p.n*z*.9,[(0,q),(.7,q),(.72,q*.7),(1,q*.7)],M,12,.004)
   else:s.rod(c+p.n*z*.5-p.u*l*.7,c+p.n*z*.5+p.u*l*.7,m*.24,M,10)
  for _ in range(int(1+h*7*dens)):
   y=r.uniform(y0+.02,y1-.02);z=r.uniform(-d*.4,top);q=r.uniform(.009,.018);y2=np.clip(y+r.choice((0,0,.05,-.05)),y0+.02,y1-.02);X=(x0,x0+w*.4,x0+w*.5,x1);s.pipe([p.at(a/p.lu,c/p.lv,z) for a,c in zip(X,(y,y,y2,y2))],q,(KUPFER,BLANK,TIEF)[r.integers(3)],8)
 def louvre(s,p,x0,x1,y0,y1,d,mat=STAHL,step=.055,along=False):
  ax=(p.u,p.v,p.n);L,W=(y1-y0,x1-x0) if along else (x1-x0,y1-y0);n=max(2,int(L/step))
  for i in range(n):
   t=(i+.5)/n*L;x,y=((x0+x1)/2,y0+t) if along else (x0+t,(y0+y1)/2);a,w=(p.v,p.u) if along else (p.u,p.v);c=p.at(x/p.lu,y/p.lv,-d*.55);u=U(p.n+a*.55);s.box(c,step*.34,W,d*.62,mat,(U(np.cross(w,u))*(1 if np.dot(np.cross(w,u),a)>0 else -1),w,u),.004)
 def cell(s,p,x0,x1,y0,y1,kind,mat,d,g=.0055,c=.03):
  """One field of the armour: plate, step, vent, bay, hatch, ribs."""
  r=s.r;x0+=g;x1-=g;y0+=g;y1-=g;w,h=x1-x0,y1-y0
  if min(w,h)<.02:return
  t=r.choice((0,.004,.010,.016))
  if kind=='leer':return
  if kind in('vent','bay','ribs'):
   k=min(.028,h*.14,w*.14);[s.slab(p,q,-d,t+.004,mat,.006) for q in ([(x0,y0),(x1,y0),(x1,y0+k),(x0,y0+k)],[(x0,y1-k),(x1,y1-k),(x1,y1),(x0,y1)],[(x0,y0+k),(x0+k,y0+k),(x0+k,y1-k),(x0,y1-k)],[(x1-k,y0+k),(x1,y0+k),(x1,y1-k),(x1-k,y1-k)])];q=(x0+k,x1-k,y0+k,y1-k)
   if kind=='vent':s.louvre(p,*q,d,along=h>w*1.6)
   elif kind=='bay':s.greeble(p,*q,d)
   else:n=max(3,int((q[1]-q[0])/.075));[s.slab(p,[(a-.014,q[2]),(a+.014,q[2]),(a+.014,q[3]),(a-.014,q[3])],-d,.012,KUPFER,.005) for a in np.linspace(q[0]+.03,q[1]-.03,n)]
   return
  s.slab(p,s.outline(x0,x1,y0,y1,c),-d,t,mat,.0075 if min(w,h)>.12 else .005)
  if kind=='step' and min(w,h)>.12:
   k=min(w,h)*.16;s.slab(p,s.outline(x0+k,x1-k,y0+k,y1-k,c),t-.01,t+.026,mat,.009)
   if min(w,h)>.2:s.bolts(p,x0+k*1.7,x1-k*1.7,y0+k*1.7,y1-k*1.7,t+.026)
  elif kind=='hatch' and min(w,h)>.10:
   l,m=min(w*.6,.22),min(h*.55,.14);a,c_=r.uniform(x0+l*.6,max(x0+l*.6,x1-l*.6)),r.uniform(y0+m*.7,max(y0+m*.7,y1-m*.7));s.slab(p,s.outline(a-l/2,a+l/2,c_-m/2,c_+m/2,.03,(1,1,1,1)),t-.01,t+.014,TIEF,.004);s.slab(p,s.outline(a-l*.4,a+l*.4,c_-m*.38,c_+m*.38,.025,(1,1,1,1)),t,t+.022,mat,.006);s.slab(p,[(a+l*.12,c_-.012),(a+l*.3,c_-.012),(a+l*.3,c_+.012),(a+l*.12,c_+.012)],t,t+.032,BLANK,.004)
  elif min(w,h)>.17 and r.random()<.6:s.bolts(p,x0+.045,x1-.045,y0+.045,y1-.045,t)
  if kind=='plate' and min(w,h)>.14 and r.random()<.5: # small fitting or a cut line
   if r.random()<.5:a=r.uniform(x0+.05,x1-.05);l=r.uniform(.04,.09);s.slab(p,[(a-l/2,y0+h*.3),(a+l/2,y0+h*.3),(a+l/2,y0+h*.3+.03),(a-l/2,y0+h*.3+.03)],t-.01,t+.020,TIEF if r.random()<.6 else BLANK,.004)
   else:a=y0+h*r.uniform(.3,.7);s.slab(p,[(x0+w*.12,a-.006),(x1-w*.12,a-.006),(x1-w*.12,a+.006),(x0+w*.12,a+.006)],t-.01,t+.002,NACHT,.0)
  if kind=='plate' and w>.24 and h>.10: # rivet row along the edge
   for a in np.arange(x0+.04,x1-.03,.055):q=p.at(a/p.lu,(y1-.022)/p.lv,t-.003);s.turn(q,q+p.n*.010,[(0,.0075),(1,.005)],STAHL,6,.0)
 def skin(s,p,mats=((STAHL,.5),(HELL,.35),(TIEF,.15)),lo=.16,hi=.42,d=.06,kinds=(.50,.17,.10,.11,.12),cells=None,floor=True,c=.03,rect=None):
  """Covers a patch: explicit cells (x0,x1,y0,y1 as shares, kind, material) or random fields."""
  r=s.r
  if floor:s.prism(p.at([0,1,1,0],[0,0,1,1],[-d-.05]*4),p.at([0,1,1,0],[0,0,1,1],[-d]*4),NACHT,.0)
  if cells is not None:
   for q in cells:
    x0,x1,y0,y1=q[0]*p.lu,q[1]*p.lu,q[2]*p.lv,q[3]*p.lv
    if q[4]=='auto':s.skin(p,q[5] if len(q)>5 else mats,lo,hi,d,kinds,floor=False,c=c,rect=(x0,x1,y0,y1))
    else:s.cell(p,x0,x1,y0,y1,q[4],q[5] if len(q)>5 else STAHL,d,c=c)
   return
  W=np.array([q[1] for q in mats]);W=W/W.sum();K=np.array(kinds)/sum(kinds)
  def cut(x0,x1,y0,y1,k):
   w,h=x1-x0,y1-y0;big=max(w,h*1.25)
   if big>hi or (k<1 and big>lo*2.2) or (big>lo*1.8 and r.random()<.45):
    f=r.choice((.34,.5,.5,.62))
    if w>h*1.25:m=x0+w*f;cut(x0,m,y0,y1,k+1);cut(m,x1,y0,y1,k+1)
    else:m=y0+h*f;cut(x0,x1,y0,m,k+1);cut(x0,x1,m,y1,k+1)
    return
   kind=('plate','step','vent','bay','hatch')[r.choice(5,p=K)]
   if min(w,h)<.13 and kind in('vent','bay','hatch'):kind='plate'
   s.cell(p,x0,x1,y0,y1,kind,mats[r.choice(len(mats),p=W)][0],d,c=c)
  cut(*(rect or (0,p.lu,0,p.lv)),0)
 def hull(s,R,plan=None,ends=True,**k):
  """Armoured body through sections R (lists of points, same count). plan: {(step, edge): options for skin, or None}."""
  R=[np.array(q,float) for q in R];n=len(R[0])
  for j in range(len(R)-1):
   mid=(R[j].mean(0)+R[j+1].mean(0))/2
   for i in range(n):
    o=(plan or {}).get((j,i),(plan or {}).get(i,{}))
    if o is None:continue
    p=Patch(R[j][i],R[j+1][i],R[j+1][(i+1)%n],R[j][(i+1)%n],mid)
    if min(p.lu,p.lv)>.03:s.skin(p,**{**k,**o})
  if ends:
   for q,o in ((R[0],R[1]),(R[-1],R[-2])):m=q.mean(0);a=U(m-o.mean(0));s.prism(m+(q-m)*.97-a*.06,m+(q-m)*.93+a*.0,TIEF,.012)
 # ---- finish
 def flush(s):
  import bmesh
  for (part,bev),B in s.B.items():
   m=b.data.meshes.new('hart');V=np.concatenate(B['V'])*np.array([1,-1,1]);m.from_pydata(V.tolist(),[],B['Q']);C,M=np.concatenate(B['C']),np.concatenate(B['M'])
   for k,A in (('farbe',C),('art',M)):a=m.attributes.new(k,'FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[A,np.ones(len(A))].astype(F).ravel())
   [m.materials.append(q) for q in stoffe()];m.polygons.foreach_set('material_index',B['S']);h=bmesh.new();h.from_mesh(m);bmesh.ops.recalc_face_normals(h,faces=h.faces);h.to_mesh(m);h.free();o=b.data.objects.new('hart',m);werft.S.collection.objects.link(o);o['part']=part
   if bev:
    q=o.modifiers.new('fase','BEVEL');q.width=bev;q.segments=2;q.limit_method='ANGLE';q.angle_limit=.62;q.material=1;q.use_clamp_overlap=True;q.harden_normals=False
    D=b.context.evaluated_depsgraph_get();w=b.data.meshes.new_from_object(o.evaluated_get(D));o.modifiers.clear();o.data=w
   o.data.polygons.foreach_set('use_smooth',np.zeros(len(o.data.polygons),bool))
  s.B={}
_s=None
def stoffe():
 """Paint, worn edges, glass and light. Dirt, chips, rust and streaks are worked out per pixel, so they stay sharp."""
 global _s
 if _s and _s[0]==werft.S.world.as_pointer():return _s[1]
 def paint(edge):
  m=b.data.materials.new('kante' if edge else 'lack');m.use_nodes=True;T=m.node_tree;L=T.links.new;p=T.nodes['Principled BSDF']
  def N(k,**q):
   n=T.nodes.new('ShaderNode'+k)
   for a,v in q.items():setattr(n,a,v)
   return n
  def noise(sc,det=4,scale=(1,1,1)):q=N('Mapping');q.inputs['Scale'].default_value=scale;L(co.outputs['Object'],q.inputs[0]);n=N('TexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;L(q.outputs[0],n.inputs['Vector']);return n.outputs[0]
  def ramp(x,lo,hi,a=0.,z=1.):q=N('MapRange');q.interpolation_type='SMOOTHSTEP';L(x,q.inputs[0]);[setattr(q.inputs[i+1],'default_value',v) for i,v in enumerate((lo,hi,a,z))];return q.outputs[0]
  def math(op,x,y):
   q=N('Math',operation=op)
   for i,v in enumerate((x,y)):
    if isinstance(v,(int,float)):q.inputs[i].default_value=v
    else:L(v,q.inputs[i])
   return q.outputs[0]
  def mix(f,x,y,mode='MIX'):
   q=N('Mix',data_type='RGBA',blend_type=mode)
   for i,v in ((0,f),(6,x),(7,y)):
    if isinstance(v,(int,float)):q.inputs[i].default_value=v
    elif isinstance(v,tuple):q.inputs[i].default_value=(*v,1)
    else:L(v,q.inputs[i])
   return q.outputs[2]
  co=N('TexCoord');A=N('Attribute',attribute_name='farbe');Q=N('Attribute',attribute_name='art');X=N('SeparateColor');L(Q.outputs['Color'],X.inputs[0]);wear=X.outputs[2]
  big,mid,fine,streak=noise(1.3,5),noise(7,6),noise(34,4),noise(5,5,(.55,7,7));col=A.outputs['Color']
  tone=math('MULTIPLY',ramp(mid,.25,.75,.68,1.22),ramp(streak,.30,.68,.62,1.10));g=N('CombineColor');[L(tone,g.inputs[i]) for i in range(3)];col=mix(1.,col,g.outputs[0],'MULTIPLY')
  rust=math('MULTIPLY',math('MULTIPLY',ramp(big,.56,.66),ramp(mid,.44,.60)),wear);col=mix(math('MULTIPLY',rust,.75),col,(.085,.030,.011))
  chip=math('MULTIPLY',math('MULTIPLY',ramp(fine,.57,.62),ramp(mid,.52,.60)),wear)
  if edge:chip=math('MAXIMUM',chip,math('MULTIPLY',ramp(math('ADD',math('MULTIPLY',mid,.6),math('MULTIPLY',fine,.4)),.40,.56,.10,.95),math('ADD',math('MULTIPLY',wear,.7),.1)))
  col=mix(chip,col,(.40,.385,.36));ao=N('AmbientOcclusion');ao.samples=5;ao.inputs['Distance'].default_value=.16;d=ramp(ao.outputs['AO'],.25,.95,.22,1.);g=N('CombineColor');[L(d,g.inputs[i]) for i in range(3)];col=mix(1.,col,g.outputs[0],'MULTIPLY')
  L(col,p.inputs['Base Color']);me=N('Mix');L(chip,me.inputs[0]);L(X.outputs[0],me.inputs[2]);me.inputs[3].default_value=.9;L(me.outputs[0],p.inputs['Metallic']);L(math('ADD',X.outputs[1],math('ADD',math('MULTIPLY',ramp(mid,.3,.7,-.08,.14),1.),math('MULTIPLY',rust,.3))),p.inputs['Roughness']);return m
 g=b.data.materials.new('glas');g.use_nodes=True;p=g.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.010,.016,.024,1);p.inputs['Roughness'].default_value=.12;p.inputs['Specular IOR Level'].default_value=.32;p.inputs['Metallic'].default_value=.0;p.inputs['Coat Weight'].default_value=.35;p.inputs['Coat Roughness'].default_value=.03
 l=b.data.materials.new('licht');l.use_nodes=True;T=l.node_tree;e=T.nodes.new('ShaderNodeEmission');a=T.nodes.new('ShaderNodeAttribute');a.attribute_name='farbe';T.links.new(a.outputs['Color'],e.inputs[0]);T.links.new(e.outputs[0],T.nodes['Material Output'].inputs[0])
 _s=(werft.S.world.as_pointer(),[paint(False),paint(True),g,l]);return _s[1]
