"""Shipyard: renders ships, guns and launchers with real light (Blender Cycles, CPU). Own designs.
python3 art/werft.py bild out.png size id@view@parts ...   stills for judging, parts like a1+b1+m or alle
python3 art/werft.py druck id [from to]                     64 views of the bare hull into the work folder
python3 art/werft.py waffen id [from to]                    64 views of every weapon part, hidden where the hull covers it
WERK=<work folder>"""
import bpy as b,os,sys,numpy as np
from math import pi,cos,sin,sqrt,asin
here=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,here)
from haut import *
S=None
def scene(samples=28):
 global S
 b.ops.wm.read_factory_settings(use_empty=True);S=b.context.scene;S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=int(os.getenv('SAMPLES',samples));c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=3;c.diffuse_bounces=2;c.glossy_bounces=2;c.sample_clamp_indirect=3
 c.use_adaptive_sampling=True;c.adaptive_threshold=.03;S.render.use_persistent_data=True;S.render.film_transparent=True;S.render.threads_mode='AUTO';c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.2
 S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Very High Contrast';S.view_settings.exposure=.85
 w=S.world=b.data.worlds.new('w');w.use_nodes=True;T=w.node_tree;N,L=T.nodes.new,T.links.new;co=N('ShaderNodeTexCoord');mp=N('ShaderNodeMapping');mp.name='dreh';sp=N('ShaderNodeSeparateXYZ');r=N('ShaderNodeValToRGB');bg=T.nodes['Background']
 L(co.outputs['Generated'],mp.inputs[0]);L(mp.outputs[0],sp.inputs[0]);ma=N('ShaderNodeMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=.5;ma.inputs[2].default_value=.5;L(sp.outputs[2],ma.inputs[0]);L(ma.outputs[0],r.inputs[0])
 E=r.color_ramp.elements;E[0].position=.40;E[0].color=(.010,.011,.013,1);E[1].position=1;E[1].color=(.10,.115,.14,1)
 for t,q in ((.52,(.09,.10,.12)),(.62,(.36,.40,.46)),(.70,(.09,.10,.125)),(.86,(.05,.06,.075))):E.new(t).color=(*q,1)
 L(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1.05
 rig=b.data.objects.new('rig',None);S.collection.objects.link(rig)
 def light(name,at,size,power,color,look=(0,0,0)):
  d=b.data.lights.new(name,'AREA');d.size=size;d.energy=power;d.color=color;o=b.data.objects.new(name,d);S.collection.objects.link(o);o.location=at;from mathutils import Vector;o.rotation_euler=(Vector(look)-Vector(at)).to_track_quat('-Z','Y').to_euler();o.parent=rig;return o
 # rig space: +x is up on the screen, -y is right
 light('key',(4,11,13),5,3300,(1,.93,.84));light('rim',(15,-7,6),6,2600,(.48,.74,1));light('low',(-12,-9,2.5),9,1500,(.55,.72,1));light('front',(-9,12,1.5),9,700,(1,.80,.62));light('back',(9,13,2.5),5,900,(.70,.85,1))
 cam=b.data.cameras.new('c');cam.type='ORTHO';o=b.data.objects.new('c',cam);S.collection.objects.link(o);el=asin(.7);D=60;o.location=(-cos(el)*D,0,sin(el)*D);o.rotation_euler=(pi/2-el,0,-pi/2);o.parent=rig;cam.clip_end=200;S.camera=o
 return rig
def turn(rig,view,n=64):
 a=view*2*pi/n;rig.rotation_euler=(0,0,a);S.world.node_tree.nodes['dreh'].inputs['Rotation'].default_value=(0,0,-a)
mat_=None
def material():
 global mat_
 if mat_ and mat_[0] is S.world:return mat_[1]
 m=b.data.materials.new('haut');m.use_nodes=True;T=m.node_tree;N,L=T.nodes.new,T.links.new;p=T.nodes['Principled BSDF']
 def at(n):q=N('ShaderNodeAttribute');q.attribute_name=n;return q
 L(at('col').outputs['Color'],p.inputs['Base Color']);s=N('ShaderNodeSeparateColor');L(at('mrg').outputs['Color'],s.inputs[0]);L(s.outputs[0],p.inputs['Metallic']);L(s.outputs[1],p.inputs['Roughness']);L(at('glow').outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=1
 mat_=(S.world,m);return m
def mesh(name,V,Q,C,MR,G,part='',flat=False):
 V=np.asarray(V,F)*np.array([1,-1,1],F);Q=np.asarray(Q,np.int32)[:,::-1];m=b.data.meshes.new(name);n=len(Q);m.vertices.add(len(V));m.vertices.foreach_set('co',V.ravel());m.loops.add(n*4);m.loops.foreach_set('vertex_index',Q.ravel());m.polygons.add(n);m.polygons.foreach_set('loop_start',np.arange(n)*4);m.update(calc_edges=True)
 for k,A in (('col',C),('mrg',MR),('glow',G)):a=m.attributes.new(k,'FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[A,np.ones(len(A),F)].astype(F).ravel())
 m.materials.append(material());m.polygons.foreach_set('use_smooth',np.full(n,not flat));o=b.data.objects.new(name,m);S.collection.objects.link(o);o['part']=part;return o
def grid(a,c,wrap=False):
 i=np.arange(a*c).reshape(a,c);A=i[:-1];B=i[1:]
 if wrap:return np.stack([A,B,np.roll(B,-1,1),np.roll(A,-1,1)],-1).reshape(-1,4)
 return np.stack([A[:,:-1],B[:,:-1],B[:,1:],A[:,1:]],-1).reshape(-1,4)
def body(s,part='',at=(0,0,0),under=.35,flip=False,deep=.12):
 """Turns a finished flat skin into a closed hull: the skin above, a coarser belly below."""
 ok=s.H>-8;x=np.arange(s.nx)/s.res+s.x0;y=np.arange(s.ny)/s.res+s.y0
 X,Y=np.meshgrid(x,y,indexing='ij');idx=np.full(ok.shape,-1);q=grid(s.nx,s.ny);keep=ok.ravel()[q].all(1);q=q[keep]
 use=np.zeros(ok.size,bool);use[q.ravel()]=True;new=np.cumsum(use)-1;sel=lambda A:A.reshape(ok.size,-1)[use]
 V=np.c_[sel(X),sel(Y),sel(s.H)]+np.array(at,F);o=[mesh('haut',V,new[q],sel(s.C),np.c_[sel(s.M),sel(s.R),sel(s.M)*0],sel(s.G),part)]
 # belly
 k=max(2,int(s.res*.04));u=use.reshape(ok.shape)[::k,::k];Zs=np.where(ok,s.H,0)[::k,::k];Xb,Yb=X[::k,::k],Y[::k,::k];e=cv2.distanceTransform(np.pad(u,1).astype(np.uint8),cv2.DIST_L2,3)[1:-1,1:-1]*k/s.res;base=np.where(e<=k/s.res*1.5,Zs,0);lo=float(np.median(Zs[(e>0)&(e<=k/s.res*1.5)])) if (e>0).any() else 0
 Zb=np.where(e<=k/s.res*1.2,Zs-.01,lo-deep-under*np.sqrt(np.clip(e/1.2,0,1)));q=grid(*u.shape);q=q[u.ravel()[q].all(1)][:,::-1];n=u.size
 o.append(mesh('bauch',np.c_[Xb.ravel(),Yb.ravel(),Zb.ravel()]+np.array(at,F),q,np.full((n,3),.03,F),np.tile([.6,.5,0],(n,1)),np.zeros((n,3),F),part));return o
def drum(s,radius,part='',at=(0,0,0),roll=0,pitch=0,yaw=0):
 """Wraps a finished skin around the x axis. radius(x) is the body below it."""
 x=np.arange(s.nx)/s.res+s.x0;n=s.ny-1;a=np.arange(n)/n*2*pi+roll;H=np.where(s.H>-8,s.H,0)[:,:n];r=np.maximum(np.array([radius(v) for v in x],F)[:,None]+H,.001);P=np.stack([np.broadcast_to(x[:,None],r.shape),r*np.cos(a),r*np.sin(a)],-1).reshape(-1,3)
 return mesh('trommel',place(P,at,pitch,yaw),grid(s.nx,n,True),s.C[:,:n].reshape(-1,3),np.c_[s.M[:,:n].ravel(),s.R[:,:n].ravel(),s.M[:,:n].ravel()*0],s.G[:,:n].reshape(-1,3),part)
def place(P,at,pitch=0,yaw=0):
 P=np.asarray(P,float)
 if pitch:c,d=cos(pitch),sin(pitch);P=np.c_[P[:,0]*c-P[:,2]*d,P[:,1],P[:,0]*d+P[:,2]*c]
 if yaw:c,d=cos(yaw),sin(yaw);P=np.c_[P[:,0]*c-P[:,1]*d,P[:,0]*d+P[:,1]*c,P[:,2]]
 return P+np.array(at)
def lathe(prof,mat=STEEL,part='',at=(0,0,0),n=40,glow=None,ribs=0,rib=.0,pitch=0,yaw=0,tone=None,seed=3):
 """Turned part: profile of (x, r). ribs cut slots around it."""
 P=np.array(prof,F);X=[P[0]]
 for p,q in zip(P[:-1],P[1:]):
  k=max(1,int(np.linalg.norm(q-p)/.05))
  for t in range(1,k+1):X.append(p+(q-p)*t/k)
 X=np.array(X);n=max(n,ribs*6);a=np.arange(n)/n*2*pi;r=X[:,1][:,None]*np.ones(n);
 if ribs:r=r*(1-rib*((a/(2*pi)*ribs)%1<.42))
 V=np.stack([np.broadcast_to(X[:,0][:,None],r.shape),r*np.cos(a),r*np.sin(a)],-1).reshape(-1,3);N=noise((len(X),n) if len(X)>1 else (2,n),12,seed+len(X),4).reshape(-1);C=np.array(mat[:3],F)[None]*(.35+1.3*N[:,None]);G=np.tile(np.array(glow or (0,0,0),F),(len(V),1))
 return mesh('dreh',place(V,at,pitch,yaw),grid(len(X),n,True),C,np.tile([mat[3],mat[4],0],(len(V),1)),G,part)
# ---- shared machinery
POINTS={}
def note(kind,*v):POINTS.setdefault(kind,[]).append([round(float(q),2) for q in v])
def engine(x,y,z,r,L,seed=1,glow=(.16,.62,1.),power=9,sides=(1,),burnt=1.):
 """Main drive: greebled combustion drum, ringed bell, petals, white hot core. Nozzle mouth at x."""
 s=Skin(x+.42*r,x+L,2*pi*r/2,res=max(70,int(95/max(r,.5)*.8)),seed=seed,half=False);s.H[:]=0;s.put(np.ones(s.H.shape,bool),ARMOR,.8);w=np.full(s.H.shape,255,np.uint8);n=s.nx;W=s.ny
 s.panels(w,.30*r,1.1*r,.03*r,.05*r,.03*r,0)
 def band(a,c,h,mat,lamel=0):
  i,j=int(a*n),max(int(a*n)+3,int(c*n));s.H[i:j]=h*r;s.put((slice(i,j),slice(None)),mat)
  if lamel:q=(np.arange(W)/W*lamel)%1<.34;s.H[i:j,q]-=.10*r;s.C[i:j,q]*=.25
 band(.00,.05,.10,STEEL);band(.05,.23,.03,DARK,30);band(.23,.28,.11,STEEL);band(.56,.60,.09,STEEL);band(.60,.66,.0,DARK);band(.66,.70,.09,STEEL);band(.93,.99,.06,DARK)
 for q in np.arange(6)/6: # armour shells and feed lines along the drum
  j=int((q+.02)*W);k=int(.105*W);A=np.zeros((n,W),np.uint8);A[int(.30*n):int(.54*n),j:j+k]=255;d=np.clip(s.inside(A)/(.06*r),0,1);o=A>0;s.H[o]+=.10*r*d[o];s.put(o,PLATE)
  j=int((q+.145)*W);s.H[int(.28*n):int(.93*n),j:j+max(3,int(.07*r*s.res))]=.09*r;s.put((slice(int(.28*n),int(.93*n)),slice(j,j+max(3,int(.07*r*s.res)))),COPPER if int(q*6)%2 else STEEL)
 s.G[int(.62*n):int(.62*n)+max(2,int(.05*r*s.res)),::]=np.array(glow,F)*1.6;s.finish(rust=.8)
 for e in sides:
  y_=y*e;f=lambda v:r*(.86+.12*min(1,(v-x)/(L*.4)))*(1 if v<x+L*.82 else sqrt(max(.02,1-((v-x-L*.82)/(L*.19))**2)))
  drum(s,f,at=(0,y_,z));q=(.085,.066,.055,.95,.34,1)
  lathe([(x+.60*r,.80*r),(x+.42*r,.98*r),(x+.30*r,.98*r),(x+.26*r,.90*r),(x+.12*r,1.0*r),(x,1.03*r),(x-.02*r,1.0*r),(x+.0*r,.93*r)],STEEL,at=(0,y_,z),ribs=22,rib=.07)
  lathe([(x+.0*r,.93*r),(x+.20*r,.80*r),(x+.42*r,.62*r)],q,at=(0,y_,z),ribs=26,rib=.05,glow=tuple(c*power*.030 for c in glow));lathe([(x+.42*r,.62*r),(x+.50*r,.40*r)],DARK,at=(0,y_,z),glow=tuple(c*power*.12 for c in glow));lathe([(x+.50*r,.42*r),(x+.52*r,.002)],DARK,at=(0,y_,z),glow=tuple(.10*power+c*power*.42 for c in glow))
  for k in range(5):a=k*2*pi/5;lathe([(x+.12*r,.03*r),(x+.5*r,.05*r)],DARK,at=(0,y_+.40*r*cos(a),z+.40*r*sin(a)),n=8)
def shell(L,W,h,seed,part,at,tint,cut=None,front=.75,pitch=0,k=1.,slotted=True,res=170):
 """Armoured gun housing, closed above and below."""
 s=Skin(-L/2,L/2,W/2+.02,res=res,seed=seed,pad=.2);P=[(-L*.5,0),(-L*.5,W*.34),(-L*.40,W*.5),(L*.22,W*.5),(L*.5,W*.5*front),(L*.5,0)];s.slab(P,0,h*.62,W*.16,ARMOR);s.slab([(-L*.44,0),(-L*.44,W*.24),(L*.16,W*.30),(L*.34,W*.18),(L*.34,0)],h*.5,h,W*.10,ARMOR);s.panels(s.mask(P),.10*k,.30*k,.012,.018,.012,.5)
 s.armor([(-L*.30,W*.08),(-L*.30,W*.26),(L*.10,W*.28),(L*.20,W*.08)],.03*k,.02,PLATE,accent=.75);s.trench([(-L*.42,W*.33),(-L*.42,W*.46),(L*.16,W*.46),(L*.16,W*.36)],.05*k,.012,1.4,.42)
 if slotted:s.slot([(L*.20,W*.10),(L*.20,W*.16),(L*.33,W*.13),(L*.33,W*.08)],CYAN,3.2,.02)
 s.finish(tint);body(s,part,at,under=h*.5,deep=h*.25);return s
def barrel(x,L,r,y,z,part,seed=5,claws=True,glow=True,core=.40):
 """Laser barrel of the common family: jacket with slots, coil rings, square muzzle block."""
 at=(0,y,z);lathe([(x,r*.9),(x+L*.30,r*.9)],DARK,part,at,24);lathe([(x+L*.02,r*1.25),(x+L*.28,r*1.18)],STEEL,part,at,ribs=10,rib=.20)
 lathe([(x+L*.28,r*.66),(x+L*.96,r*.60)],DARK,part,at,20)
 for i in range(6):
  q=x+L*(.31+.075*i);lathe([(q,r*.66),(q,r*1.06),(q+L*.035,r*1.06),(q+L*.035,r*.66)],COPPER if i%2 else STEEL,part,at,22)
 if glow:lathe([(x+L*.755,r*.72),(x+L*.785,r*.72)],DARK,part,at,18,glow=tuple(c*4.5 for c in CYAN))
 lathe([(x+L*.79,r*.6),(x+L*.80,r*1.22),(x+L*.97,r*1.12),(x+L,r*.92),(x+L,r*core)],STEEL,part,at,ribs=8,rib=.24);lathe([(x+L,r*core),(x+L*.93,r*core*.8),(x+L*.90,.001)],DARK,part,at,16,glow=tuple(c*.9 for c in CYAN))
def sidegun(name,x,y,z,L,k,tint,twin=True,seed=11):
 """Heavy twin laser: armoured breech on its mount, two thick barrels. Muzzle at x+L."""
 shell(1.25*k,.62*k,.34*k,seed,name,(x,y,z-.10*k),tint,k=k)
 for e in ((-1,1) if twin else (0,)):barrel(x+.50*k,L-.50*k,.088*k if twin else .13*k,y+e*.135*k,z+.02*k,name)
def pair(i,x,y,z,L,k,tint,twin=True):
 for e,n in ((1,'a'),(-1,'b')):sidegun(n+str(i),x,y*e,z,L,k,tint,twin)
def saddle(s,x,y,k,lift=.02):
 """Empty mount on the hull: slewing ring, clamps, power socket."""
 z=s.height(x,y)+lift
 for e in (1,-1):
  at=(x,y*e,z);prof=[(-.3*k,.42*k),(-.02*k,.37*k),(.0,.37*k),(.0,.31*k),(.07*k,.30*k),(.09*k,.27*k),(.09*k,.19*k),(.03*k,.18*k),(.03*k,.07*k),(.03*k,.001)];P=np.array(prof);n=36;a=np.arange(n)/n*2*pi;V=np.stack([P[:,1][:,None]*np.cos(a),P[:,1][:,None]*np.sin(a),np.broadcast_to(P[:,0][:,None],(len(P),n))],-1).reshape(-1,3)+np.array(at);C=np.tile(np.array(STEEL[:3],F)*1.2,(len(V),1));C[np.arange(len(V))//n%2==1]*=.6;g=np.zeros((len(V),3),F);g[-2*n:]=np.array(CYAN)*1.5;mesh('ring',V,grid(len(P),n,True)[:,::-1],C,np.tile([.9,.36,0],(len(V),1)),g,flat=True)
 return z
def heavy(x,z,L,k,tint,part='m',y=0):
 """Centre gun: big armoured breech, shrouded barrel with rails, claw muzzle. Muzzle at x+L."""
 shell(1.9*k,1.0*k,.55*k,31,part,(x,y,z-.16*k),tint,k=1.4*k);a,b_=x+.7*k,x+L;barrel(a,b_-a,.21*k,y,z+.04*k,part,core=.46)
 for i in range(4):
  c,d=cos(pi/4+i*pi/2),sin(pi/4+i*pi/2);lathe([(a,.001),(a,.05*k),(a+(b_-a)*.70,.045*k),(a+(b_-a)*.74,.001)],ARMOR,part,(0,y+c*.25*k,z+.04*k+d*.25*k),n=6)
def launcher(x,y,z,n,k,tint,part='w',sides=(1,-1),rows=1):
 """Armoured rocket box: open rails with rockets, blast shield, hinge block."""
 r=.095*k;W=n*2.5*r+.22*k;L=1.45*k;s=Skin(-L/2,L/2,W/2,res=int(150/k**.5),seed=77,half=False);P=[(-L/2,-W/2),(-L/2,W/2),(L*.42,W/2),(L/2,W*.42),(L/2,-W*.42),(L*.42,-W/2)];s.slab(P,0,.34*k,.05*k,ARMOR);s.panels(s.mask(P),.12,.34,.012,.02,.012,.4)
 q=[(-L*.30,-W/2+.11*k),(-L*.30,W/2-.11*k),(L*.52,W/2-.11*k),(L*.52,-W/2+.11*k)];s.trench(q,.17*k,.012,0)
 for i in range(n):
  c=(i-(n-1)/2)*2.5*r;a=(-L*.26,c);e=(L*.47,c);s.pipe([a,(0,c),e],r,(.20,.20,.205,.6,.4,1),lift=.1,clamps=0,soft=.2)
  m=s.mask([(L*.28,c-r),(L*.28,c+r),(L*.5,c+r),(L*.5,c-r)])>0;s.C[m&(s.C[...,0]>.15)]=(.24,.018,.012);m=s.mask([(-L*.12,c-r),(-L*.12,c+r),(-L*.08,c+r),(-L*.08,c-r)])>0;s.C[m]=(.02,.02,.02)
 for t in (-.10,.18):s.block(L*t,0,.10*k,W*.98,.05*k,STEEL)
 s.hazard([(-L*.42,-W*.36),(-L*.42,W*.36),(-L*.36,W*.36),(-L*.36,-W*.36)],.10*k);s.finish(tint)
 for e in sides:body(s,part,(x,y*e,z),under=.05,deep=.14*k)
# ---- run
def build(id,arms=True):
 import schmiede;rig=scene();spec=schmiede.SHIPS[id];spec['hull']()
 if arms:spec['arms']()
 return rig,spec
def show(names,hold=False):
 for o in S.objects:
  if o.type!='MESH':continue
  p=o.get('part','');o.hide_render=not((p=='' ) or names is None or p in names)
  if hold:o.is_holdout=p==''
def shoot(size,path):S.render.resolution_x=S.render.resolution_y=size;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath=path;b.ops.render.render(write_still=True)
def main():
 import time;job=sys.argv[1];werk=os.getenv('WERK','/tmp/werft');os.makedirs(werk,exist_ok=True);t0=time.time()
 if job=='bild':
  from PIL import Image
  out,size,ims=sys.argv[2],int(sys.argv[3]),[];last=None
  for q in sys.argv[4:]:
   id,v,parts=(q.split('@')+['14','alle'])[:3] if q.count('@')<2 else q.split('@')
   if id!=last:rig,spec=build(id);last=id;print(id,'gebaut',round(time.time()-t0),'s',sum(len(o.data.polygons) for o in S.objects if o.type=='MESH'),flush=True)
   S.camera.data.ortho_scale=spec['span'];turn(rig,float(v));show(None if parts=='alle' else parts.split('+'));f=werk+'/still.png';shoot(size,f);ims.append(Image.open(f).convert('RGBA'));print(q,round(time.time()-t0),'s',flush=True)
  n=len(ims);c=min(n,int(os.getenv('COLS',3)));o=Image.new('RGBA',(size*c,size*((n+c-1)//c)),(14,19,25,255))
  for i,im in enumerate(ims):o.alpha_composite(im,(i%c*size,i//c*size))
  o.convert('RGB').save(out)
if __name__=='__main__':
 import werft;werft.main()
