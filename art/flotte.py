"""Own ship, alien and gate models for the sector (Blender 5.3, Cycles, CPU).
python3 art/flotte.py <model> <out dir> [frame ...]
Nose along +x, one unit equals one sixteenth of the K2 cell. SPAN is the cell width in units."""
import bpy as b, sys, os, random
from math import pi, cos, sin, sqrt
from mathutils import Vector
name,out=sys.argv[1],os.path.abspath(sys.argv[2])
only=list(map(int,sys.argv[3:]))
#        span  frames projection cell
SPEC={'phoenix':(8,64,.7,384),'liberator':(10,64,.7,448),'nostromo':(14.5,64,.7,512),'bigboy':(14,64,.7,512),
      'lordakia':(16,128,.78,512),'tor':(16,1,.7,1536)}
# Shop items: model function and its arguments. Lower camera, 24 views each.
AMBER,GREEN,RED,ICE,CYAN,VIOLET,GOLD=(1,.45,.08),(.2,1,.35),(1,.12,.05),(.32,.62,1),(.1,.75,1),(.6,.25,1),(1,.8,.25)
ITEMS={'lf1':('kanone',0,AMBER),'mp1':('kanone',1,GREEN),'lf2':('kanone',2,RED),'lf3':('kanone',3,ICE),
 **{n:('antrieb',i,c) for i,(n,c) in enumerate([('g1010',AMBER),('g2010',AMBER),('g3210',GOLD),('g3310',GOLD),('g6900',CYAN),('engine',ICE)])},
 **{n:('schild',i,c) for i,(n,c) in enumerate([('a01',GREEN),('a02',CYAN),('a03',GOLD),('b01',VIOLET),('shield',ICE)])},
 'repair':('roboter',0,GREEN),'rep2':('roboter',1,AMBER),'rep3':('roboter',2,CYAN),
 'ammo':('zellen',0,AMBER),'mcb25':('zellen',1,GREEN),'mcb50':('zellen',2,RED),'sab':('zellen',3,CYAN),
 'r310':('rakete',0,RED),'plt26':('rakete',1,GOLD),'plt21':('rakete',2,ICE),'flax':('drohne',1,CYAN),'iris':('drohne',2,AMBER),
 'rok':('rechner',0,RED),'tarn':('rechner',1,VIOLET),'b-schaden':('kapsel',0,RED),'b-schild':('kapsel',1,CYAN),'b-ep':('kapsel',2,GREEN),'b-ehre':('kapsel',3,GOLD)}
if name in ITEMS:SPEC[name]=(4,24,.5,256)
SPAN,FRAMES,PROJ,CELL=SPEC[name]
# Large showroom views: BUEHNE=1 gives 24 views from a lower camera.
if os.getenv('BUEHNE'):SPAN,FRAMES,PROJ,CELL=SPAN*{'phoenix':.84,'liberator':.96,'nostromo':.95,'bigboy':.9}[name],24,.5,640
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES';S.cycles.device='CPU'
S.cycles.samples=int(os.getenv('SAMPLES',24))
S.render.use_persistent_data=True
S.cycles.max_bounces=3;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=3
HULL=name in ('phoenix','liberator','nostromo','bigboy','tor')
S.cycles.use_denoising=HULL;S.cycles.denoiser='OPENIMAGEDENOISE'
S.render.film_transparent=True
S.render.resolution_x=S.render.resolution_y=int(os.getenv('SIZE',CELL))
S.view_settings.view_transform='Standard'
S.view_settings.exposure=.1 if name in ITEMS else -.5
S.world=b.data.worlds.new('space');S.world.color=(.13,.135,.15)
if HULL:
 # A dock ceiling with light strips. Bare metal needs something to reflect.
 S.view_settings.exposure=.12
 S.world.use_nodes=True;W=S.world.node_tree;wn=W.nodes.new;wl=W.links.new
 tc=wn('ShaderNodeTexCoord');sp=wn('ShaderNodeSeparateXYZ');wl(tc.outputs['Generated'],sp.inputs[0])
 cr=wn('ShaderNodeValToRGB');wl(sp.outputs[2],cr.inputs[0]);cr.color_ramp.interpolation='EASE'
 E=cr.color_ramp.elements;E[0].position=0;E[0].color=(.012,.013,.016,1);E[1].position=1;E[1].color=(.2,.22,.26,1)
 for at,v in [(.12,(.05,.045,.04)),(.2,(.4,.37,.33)),(.27,(.05,.055,.065)),(.5,(.07,.08,.1)),(.56,(.62,.66,.72)),(.63,(.08,.09,.11)),(.84,(.1,.11,.13)),(.9,(.75,.78,.82))]:
  e=E.new(at);e.color=(*v,1)
 wl(cr.outputs[0],W.nodes['Background'].inputs[0]);W.nodes['Background'].inputs[1].default_value=.75
rnd=random.Random(name)
def link(o):S.collection.objects.link(o);return o
root=link(b.data.objects.new('root',None))
ship=link(b.data.objects.new('ship',None));ship.parent=root;ship.rotation_euler.z=pi/2

def mat(title,rgb,metal=.6,rough=.4,glow=0,panel=0,clear=0):
 """Painted plating: seams and tone per panel, grime, fine bump."""
 m=b.data.materials.new(title);m.use_nodes=True
 N=m.node_tree.nodes;L=m.node_tree.links.new
 p=N.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*rgb,1);p['Metallic'].default_value=metal;p['Roughness'].default_value=rough
 p['Coat Weight'].default_value=clear
 if glow:
  p['Emission Color'].default_value=(*rgb,1);p['Emission Strength'].default_value=glow
  return m
 at=N.new('ShaderNodeTexCoord').outputs['Object']
 grime=N.new('ShaderNodeTexNoise');grime.inputs['Scale'].default_value=2.6;grime.inputs['Detail'].default_value=6
 L(at,grime.inputs['Vector'])
 ramp=N.new('ShaderNodeMapRange');ramp.inputs['From Min'].default_value=.3;ramp.inputs['From Max'].default_value=.7
 ramp.inputs['To Min'].default_value=.55;ramp.inputs['To Max'].default_value=1.25
 L(grime.outputs[0],ramp.inputs['Value'])
 tone=N.new('ShaderNodeVectorMath');tone.operation='SCALE';L(ramp.outputs[0],tone.inputs['Scale'])
 bump=N.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.35;bump.inputs['Distance'].default_value=.02
 if panel:
  brick=N.new('ShaderNodeTexBrick');brick.offset=.31;brick.offset_frequency=3;brick.squash=.62;brick.squash_frequency=2
  brick.inputs['Scale'].default_value=1/panel
  brick.inputs['Mortar Size'].default_value=.011;brick.inputs['Mortar Smooth'].default_value=.2
  brick.inputs['Brick Width'].default_value=1.9;brick.inputs['Row Height'].default_value=.86
  brick.inputs['Color1'].default_value=(*[c*1.08 for c in rgb],1)
  brick.inputs['Color2'].default_value=(*[c*.86 for c in rgb],1)
  brick.inputs['Mortar'].default_value=(*[c*.34 for c in rgb],1)
  L(at,brick.inputs['Vector']);L(brick.outputs['Color'],tone.inputs[0])
  inv=N.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;L(brick.outputs['Fac'],inv.inputs[1])
  L(inv.outputs[0],bump.inputs['Height'])
 else:
  tone.inputs[0].default_value=rgb;L(grime.outputs[0],bump.inputs['Height'])
 ao=N.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.6;ao.samples=4
 L(tone.outputs[0],ao.inputs['Color']);L(ao.outputs['Color'],p['Base Color'])
 L(bump.outputs[0],p['Normal'])
 return m
def worn(title,rgb,metal=.35,rough=.5,panel=.5,rust=.3,chips=.4):
 """Used hull paint: two seam grids, rivets, bare metal on chips, rust, streaks along the hull."""
 m=b.data.materials.new(title);m.use_nodes=True;T=m.node_tree;N=T.nodes.new;L=T.links.new
 p=T.nodes.get('Principled BSDF').inputs;at=N('ShaderNodeTexCoord').outputs['Object']
 def noise(scale,detail=5,stretch=None,rough=.6):
  n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough
  if stretch:
   k=N('ShaderNodeMapping');k.inputs['Scale'].default_value=stretch;L(at,k.inputs['Vector']);L(k.outputs[0],n.inputs['Vector'])
  else:L(at,n.inputs['Vector'])
  return n.outputs[0]
 def band(v,a,c,lo=0,hi=1):
  r=N('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP'
  for k,x in zip(('From Min','From Max','To Min','To Max'),(a,c,lo,hi)):r.inputs[k].default_value=x
  L(v,r.inputs['Value']);return r.outputs[0]
 def mix(fac,a,c,mode='MIX'):
  x=N('ShaderNodeMix');x.data_type='RGBA';x.blend_type=mode
  if isinstance(fac,(int,float)):x.inputs[0].default_value=fac
  else:L(fac,x.inputs[0])
  for i,v in ((6,a),(7,c)):
   if isinstance(v,tuple):x.inputs[i].default_value=(*v,1)
   else:L(v,x.inputs[i])
  return x.outputs[2]
 def calc(op,a,c):
  x=N('ShaderNodeMath');x.operation=op
  for i,v in enumerate((a,c)):
   if isinstance(v,(int,float)):x.inputs[i].default_value=v
   else:L(v,x.inputs[i])
  return x.outputs[0]
 def seams(size,mortar,off,spread):
  q=N('ShaderNodeTexBrick');q.offset=off;q.offset_frequency=2;q.squash=.6;q.squash_frequency=3
  for k,v in {'Scale':1/size,'Mortar Size':mortar,'Mortar Smooth':.1,'Brick Width':1.7,'Row Height':.8}.items():q.inputs[k].default_value=v
  q.inputs['Color1'].default_value=(1+spread,)*3+(1,);q.inputs['Color2'].default_value=(1-spread,)*3+(1,);q.inputs['Mortar'].default_value=(.2,.19,.18,1)
  L(at,q.inputs['Vector']);return q
 big,fine=seams(panel,.014,.37,.13),seams(panel*.43,.012,.21,.07)
 col=mix(1,tuple(rgb),big.outputs['Color'],'MULTIPLY');col=mix(.62,col,fine.outputs['Color'],'MULTIPLY')
 col=mix(band(noise(1.7,7),.3,.72,0,.55),col,tuple(c*.42 for c in rgb))
 streak=band(noise(2.2,4,(.35,4.5,4.5)),.52,.75,0,.6);col=mix(streak,col,(.035,.03,.026))
 corr=band(noise(3.3,9,rough=.72),.66-.22*rust,.76-.18*rust,0,.9);col=mix(corr,col,mix(noise(14,4),(.09,.032,.012),(.26,.1,.035)))
 bare=band(noise(7.5,10,(.8,1.6,1.6),.78),.7-.15*chips,.725-.15*chips);col=mix(bare,col,(.36,.36,.37))
 ao=N('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.45;ao.samples=6
 dirt=band(ao.outputs['AO'],.35,.95,.0,1);col=mix(dirt,(.018,.016,.015),col)
 L(col,p['Base Color']);L(calc('MULTIPLY',bare,.55),p['Metallic']);p['Metallic'].default_value=metal
 L(calc('ADD',calc('ADD',rough,calc('MULTIPLY',corr,.3)),calc('MULTIPLY',bare,-.22)),p['Roughness'])
 dots=N('ShaderNodeTexVoronoi');dots.inputs['Scale'].default_value=1/.085;dots.inputs['Randomness'].default_value=0;L(at,dots.inputs['Vector'])
 h=calc('ADD',calc('MULTIPLY',big.outputs['Fac'],-1),calc('MULTIPLY',fine.outputs['Fac'],-.6))
 h=calc('ADD',h,calc('MULTIPLY',band(dots.outputs['Distance'],.12,.26,1,0),.16));h=calc('ADD',h,calc('MULTIPLY',bare,-.22));h=calc('ADD',h,calc('MULTIPLY',noise(26,3),.16))
 bump=N('ShaderNodeBump');bump.inputs['Strength'].default_value=.55;bump.inputs['Distance'].default_value=.02;L(h,bump.inputs['Height']);L(bump.outputs[0],p['Normal'])
 return m
steel=mat('steel',(.19,.2,.225),.8,.33,panel=.5)
dark=mat('gunmetal',(.055,.058,.068),.7,.4,panel=.42)
void=mat('recess',(.012,.012,.016),.5,.6)
edge=mat('edge',(.27,.275,.29),.85,.34)
alloy=mat('alloy',(.42,.43,.47),.8,.28)
glass=mat('canopy',(.01,.02,.035),.2,.06,clear=1)
warm=mat('warm lamp',(1,.62,.25),glow=5)
white=mat('white lamp',(1,.96,.85),glow=4)
blue=mat('throat',(.05,.3,.9),glow=1.5)
if HULL:
 steel=worn('steel',(.2,.2,.21),panel=.4,rust=.25,chips=.6);dark=worn('gunmetal',(.055,.056,.062),panel=.34,rust=.15,chips=.45)
 edge=mat('edge',(.3,.295,.29),.8,.42);alloy=mat('alloy',(.4,.39,.38),.85,.36);burnt=worn('burnt',(.12,.085,.06),panel=.3,rust=.7,chips=.5)
 hot=mat('plasma',(.55,.85,1),glow=7);halo=mat('halo',(.04,.28,1),glow=1.1);brass=mat('brass',(.36,.2,.07),.85,.4)

def mesh(verts,faces,m,bevel=.022,trim=True,smooth=.6):
 d=b.data.meshes.new('part');d.from_pydata([tuple(v) for v in verts],[],faces);d.update()
 for q in d.polygons:q.use_smooth=True
 d.set_sharp_from_angle(angle=smooth)
 o=link(b.data.objects.new('part',d));o.parent=ship
 d.materials.append(m);d.materials.append(edge if trim else m)
 if bevel:
  k=o.modifiers.new('bevel','BEVEL');k.width=bevel;k.segments=2;k.limit_method='ANGLE';k.angle_limit=.6
  k.material=1 if trim else -1;k.harden_normals=True
 return o
def loft(rings,m,**k):
 n=len(rings[0]);v=[p for r in rings for p in r];f=[tuple(range(n-1,-1,-1))]
 for i in range(len(rings)-1):
  for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
 f.append(tuple(range((len(rings)-1)*n,len(rings)*n)))
 return mesh(v,f,m,**k)
def ring(x,w,h,z=0,y=0,p=.8,n=28):
 f=lambda t:(1 if t>=0 else -1)*abs(t)**p
 return [(x,y+w*f(cos(2*pi*j/n)),z+h*f(sin(2*pi*j/n))) for j in range(n)]
def body(rows,m,y=0,p=.8,n=28,**k):
 """rows: x, half width, half height, z. Interpolated smoothly."""
 fine=[]
 for a,c in zip(rows,rows[1:]):
  for i in range(4):
   t=i/4;fine.append([(1-t)*u+t*v for u,v in zip(a,c)])
 fine.append(rows[-1])
 return loft([ring(x,w,h,z,y,p,n) for x,w,h,z in fine],m,bevel=0,**k)
def plate(pts,z,h,m,sides=(1,),lift=0,bevel=.028,**k):
 """Extruded outline. lift raises the outer edge per unit of y."""
 for s in sides:
  q=[(x,y*s) for x,y in pts]
  if sum(a[0]*c[1]-a[1]*c[0] for a,c in zip(q,q[1:]+q[:1]))<0:q=q[::-1]
  loft([[(x,y,z+abs(y)*lift) for x,y in q],[(x,y,z+h+abs(y)*lift) for x,y in q]],m,bevel=bevel,**k)
def box(x,y,z,l,w,h,m,**k):
 k.setdefault('bevel',min(.035,h*.3,w*.3,l*.3))
 plate([(x-l/2,y-w/2),(x+l/2,y-w/2),(x+l/2,y+w/2),(x-l/2,y+w/2)],z-h/2,h,m,**k)
def tube(x0,x1,y,z,r,m,r1=None,n=32,**k):
 k.setdefault('bevel',min(.03,r*.2))
 r1=r if r1 is None else r1
 loft([[(x,y+q*cos(2*pi*j/n),z+q*sin(2*pi*j/n)) for j in range(n)] for x,q in [(x0,r),(x1,r1)]],m,**k)
def pipe(pts,r,m):
 c=b.data.curves.new('pipe','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4
 s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
 for q,xyz in zip(s.bezier_points,pts):q.co=xyz;q.handle_left_type=q.handle_right_type='AUTO'
 o=link(b.data.objects.new('pipe',c));o.parent=ship;c.materials.append(m)
def bunch(parts,m):
 """Many small solids in one mesh."""
 v,f=[],[]
 for a,c in parts:
  k=len(v);v+=a;f+=[tuple(i+k for i in q) for q in c]
 if v:mesh(v,f,m,bevel=0,trim=False,smooth=.5)
CUBE=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def solid(o,u,v,n,l,w,h,taper=.86):
 """Box on a surface point o with tangents u, v and normal n."""
 q=[(-l,-w),(l,-w),(l,w),(-l,w)]
 return ([tuple(o+u*a/2+v*c/2-n*.03) for a,c in q]+[tuple(o+u*a/2*taper+v*c/2*taper+n*h) for a,c in q],CUBE)
def armour(rows,paints,y=0,p=.8,nx=9,na=14,gap=.035,high=.055,x0=None,x1=None,skip=.08):
 """Real plates over a body: every panel has its own height, tone and gaps."""
 lo,hi=rows[0][0] if x0 is None else x0,rows[-1][0] if x1 is None else x1
 g=lambda t:(1 if t>=0 else -1)*abs(t)**p
 def at(x,a,h):
  for q,r in zip(rows,rows[1:]):
   if x<=r[0]+1e-9:break
  t=max(0,min(1,(x-q[0])/(r[0]-q[0])));_,w,d,z=[(1-t)*u+t*v for u,v in zip(q,r)]
  return (x,y+(w+h)*g(cos(a)),z+(d+h)*g(sin(a)))
 out={}
 x=lo
 while x<hi-.05:
  dx=min((hi-lo)/nx*rnd.uniform(.6,1.45),hi-x);j=0
  while j<na//2:
   span=min(rnd.choice([1,1,1,2]),na//2-j);lift=rnd.uniform(.012,high);m=rnd.choices(range(len(paints)),[8,2,1][:len(paints)])[0]
   if rnd.random()>skip:
    for s in (1,-1):
     # Panels run from the crown down both flanks.
     a0,a1=pi/2-s*(j*2*pi/na+gap),pi/2-s*((j+span)*2*pi/na-gap)
     V=[];K=5
     for h in (lift,-.05):
      for i in range(K):
       for k in range(K):V.append(at(x+gap*.8+(dx-gap*1.6)*i/(K-1),a0+(a1-a0)*k/(K-1),h))
     F=[(i*K+k,(i+1)*K+k,(i+1)*K+k+1,i*K+k+1) for i in range(K-1) for k in range(K-1)]
     rim=[k for k in range(K)]+[i*K+K-1 for i in range(1,K)]+[(K-1)*K+k for k in range(K-2,-1,-1)]+[i*K for i in range(K-2,0,-1)]
     F+=[(c,a,a+K*K,c+K*K) for a,c in zip(rim,rim[1:]+rim[:1])]
     if s<0:F=[q[::-1] for q in F]
     out.setdefault(m,[]).append((V,F))
   j+=span
  x+=dx
 for m,parts in out.items():bunch(parts,paints[m])
def dress(count,paint,seed=1,size=1,area=None,mirror=True):
 """Hatches, vents, boxes and ribs, set on the finished hull by ray casting."""
 from mathutils.bvhtree import BVHTree
 r=random.Random(name+str(seed));b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();V,F,ok=[],[],[]
 inv=ship.matrix_world.inverted()
 for o in S.objects:
  if o.type!='MESH':continue
  e=o.evaluated_get(dg);d=e.to_mesh();k=len(V);M=inv@o.matrix_world
  V+=[M@v.co for v in d.vertices]
  for q in d.polygons:F.append([i+k for i in q.vertices]);ok.append(d.materials[q.material_index].name.split('.')[0] in ('paint','mark','steel','patch'))
  e.to_mesh_clear()
 tree=BVHTree.FromPolygons(V,F);X=[v.x for v in V];Y=[v.y for v in V]
 x0,x1,y1=min(X),max(X),max(Y)
 if area:x0,x1,y1=area
 out={}
 def put(m,part):out.setdefault(m,[]).append(part)
 made=tries=0
 while made<count and tries<count*12:
  tries+=1;x,y=r.uniform(x0,x1),r.uniform(0,y1);way=r.random();kind=r.random();q=[r.random() for _ in range(6)];some=False
  for s in (1,-1) if mirror else (r.choice((1,-1)),):
   if way<.72:o,d=Vector((x,y*s,20)),Vector((0,0,-1))
   else:
    zz=r.uniform(-.3,1.2) if s==1 or not mirror else zz
    o,d=Vector((x,20*s,zz)),Vector((0,-s,0))
   hit,n,i,_=tree.ray_cast(o,d)
   if hit is None or not ok[i]:continue
   u=(Vector((1,0,0))-n*n.x)
   if u.length<.5:continue
   u.normalize();v=n.cross(u)*s;some=True
   L,W=size*(.12+.32*q[0]),size*(.08+.2*q[1])
   if kind<.3: # hatch: frame, lid, handle
    put('dark',solid(hit,u,v,n,L*1.16,W*1.2,.02));put('paint',solid(hit,u,v,n,L,W,.045,.94));put('alloy',solid(hit+u*L*.22,u,v,n,.03,W*.4,.07))
   elif kind<.52: # vent with slats
    put('steel',solid(hit,u,v,n,L*1.1,W*1.25,.03,.95));c=3+int(q[2]*4)
    for k in range(c):put('dark' if k%2 else 'alloy',solid(hit+u*L*((k+.5)/c-.5),u,v,n,L/c*.62,W,.055))
   elif kind<.74: # equipment stack
    put('dark',solid(hit,u,v,n,L*.8,W,.05+.06*q[2]));put('steel',solid(hit+u*L*.15+v*W*.1,u,v,n,L*.35,W*.5,.1+.12*q[3]));put('alloy',solid(hit-u*L*.25,u,v,n,.05,.05,.12+.08*q[4]))
   elif kind<.9: # conduit along the hull
    for k in (-1,0,1)[:1+int(q[2]*3)]:put('alloy' if k else 'brass',solid(hit+v*k*.05,u,v,n,L*1.5,.028,.035,.99))
    for e in (-.5,.5):put('dark',solid(hit+u*L*1.5*e,u,v,n,.07,.19,.06))
   else: # bolt row
    for k in range(5):put('alloy',solid(hit+u*(k-2)*.07,u,v,n,.028,.028,.035))
  made+=some
 look={'dark':dark,'steel':steel,'alloy':alloy,'brass':brass,'paint':paint}
 for m,parts in out.items():bunch(parts,look[m])
def cone(x0,x1,y,z,r0,r1,m,n=36):
 """Open double-walled ring, so one can look inside."""
 f=lambda x,r:[(x,y+r*cos(2*pi*j/n),z+r*sin(2*pi*j/n)) for j in range(n)]
 rings=[f(x0,r0),f(x1,r1),f(x1,r1*.88),f(x0,r0*.88)];v=[p for q in rings for p in q]
 mesh(v,[(i*n+j,((i+1)%4)*n+j,((i+1)%4)*n+(j+1)%n,i*n+(j+1)%n) for i in range(4) for j in range(n)],m,bevel=0,trim=False)
def thruster(x,y,z,r,l,shell):
 tube(x+r*.25,x+l,y,z,r,shell,r*.84)
 for i in range(4):cone(x+l*(.26+i*.19),x+l*(.31+i*.19),y,z,r*1.09,r*1.05,alloy if i%2 else steel)
 cone(x-r*.95,x+r*.3,y,z,r*.86,r*1.04,burnt);cone(x-r*.55,x-r*.42,y,z,r*1.0,r*1.02,alloy);cone(x-r*.2,x-r*.08,y,z,r*1.1,r*1.11,steel)
 tube(x-r*.02,x+r*.3,y,z,r*.86,void,bevel=0)
 tube(x-r*.05,x,y,z,r*.62,halo,bevel=0,trim=False);tube(x-r*.09,x-r*.03,y,z,r*.3,hot,bevel=0,trim=False)
 blades,petals,ram=[],[],[]
 for j in range(14):
  a=2*pi*j/14;e=Vector((0,cos(a),sin(a)));t=Vector((0,-sin(a),cos(a)));X=Vector((1,0,0));c=Vector((x,y,z))
  blades.append(solid(c+e*r*.52-X*r*.1,e,t,-X,r*.52,.05*r,.03,1))
  petals.append(solid(c+e*r*.93-X*r*.62,X,t,e,r*.62,r*.27,.055*r,.9))
  if j%2:ram.append(solid(c+e*r*1.02+X*r*.05,X,t,e,r*.75,r*.07,.11*r,1))
 bunch(blades,void);bunch(petals,burnt);bunch(ram,alloy)
def engine(x,y,z,r,l,shell):
 if HULL:return thruster(x,y,z,r,l,shell)
 tube(x,x+l,y,z,r,shell,r*.86)
 for i in range(3):tube(x+l*(.12+i*.27),x+l*(.18+i*.27),y,z,r*1.06,alloy)
 tube(x-r*.75,x+.02,y,z,r*.7,dark,r*.94)
 tube(x-r*.8,x-r*.72,y,z,r*.58,blue,bevel=0,trim=False)
 for j in range(10):
  a=2*pi*j/10;box(x-r*.38,y+r*.86*cos(a),z+r*.86*sin(a),r*.7,.05+.05*r,.05+.05*r,steel)
def gun(x,y,z,l,r=.09):
 box(x,y,z,.7,r*4.4,r*3.6,dark);tube(x+.3,x+l,y,z,r,alloy);tube(x+l-.12,x+l+.16,y,z,r*1.5,dark)
def greebles(x0,x1,y0,y1,z,count,size=.2,sides=(1,-1)):
 """Small service equipment, mirrored so the vessel reads as engineered."""
 for _ in range(count):
  x,y=rnd.uniform(x0,x1),rnd.uniform(y0,y1)
  l,w,h=(size*rnd.uniform(.5,1.7),size*rnd.uniform(.4,1),size*rnd.uniform(.3,.8))
  for s in sides:box(x,y*s,z+h/2,l,w,h,rnd.choice([steel,dark,alloy]),bevel=.02)
def lamp(x,y,z,m=white,r=.07):
 for s in ((1,-1) if y else (1,)):box(x,y*s,z,r*2,r*2,r*1.4,m,trim=False,bevel=.01)
def canopy(rows,ribs):
 body(rows,glass,p=.95)
 for x,w,h,z in ribs:loft([ring(x+d,w,h,z,p=.95) for d in (-.045,.045)],edge,bevel=0)

def phoenix():
 # A patched work boat: blunt cabin, one tired engine, a tank on one side and crates on the other.
 paint=worn('paint',(.23,.215,.17),panel=.5,rust=.85,chips=.75);mark=worn('mark',(.34,.2,.045),panel=.45,rust=.7,chips=.9);patch=worn('patch',(.2,.075,.045),panel=.4,rust=.6,chips=.5)
 hull=[(-2.0,.62,.5,0),(-1.5,.82,.6,.03),(.7,.82,.6,.03),(1.5,.72,.5,-.04),(2.15,.52,.34,-.14),(2.35,.4,.22,-.18)]
 body(hull,dark,p=.42);armour(hull,[paint,patch,mark],p=.42,nx=8,na=16,high=.06,x0=-1.95,x1=2.2,skip=.1)
 plate([(.55,-.5),(1.45,-.42),(1.45,.42),(.55,.5)],.55,.34,paint);plate([(.62,-.42),(1.32,-.35),(1.32,.35),(.62,.42)],.87,.08,mark)
 for y in (-.27,0,.27):box(1.47,y,.73,.04,.2,.2,glass,bevel=.01,trim=False)
 for s in (1,-1):
  for x in (.8,1.12):box(x,.475*s,.72,.22,.05,.18,glass,bevel=.01,trim=False)
  plate([(.25,.8),(-.35,1.95),(-1.25,1.95),(-1.5,.8)],-.16,.12,paint,(s,));plate([(-.1,.95),(-.45,1.75),(-.75,1.75),(-.75,.95)],-.03,.05,mark if s>0 else patch,(s,))
  plate([(-.5,1.9),(-.35,2.02),(-1.25,2.02),(-1.35,1.9)],-.3,.42,steel,(s,));box(-1.6,1.45*s,-.08,.5,.3,.1,steel)
  pipe([(-1.75,.5*s,.62),(-1.0,.68*s,.7),(.1,.6*s,.68),(.5,.5*s,.62)],.05,alloy);pipe([(-1.8,.36*s,.66),(-.9,.5*s,.75),(0,.42*s,.72)],.035,brass)
  tube(-.9,1.0,.5*s,-.62,.07,steel)
 body([(-1.05,.05,.05,.08),(-.95,.27,.27,.08),(.55,.27,.27,.08),(.68,.05,.05,.08)],worn('patch',(.3,.29,.26),rust=.8,chips=.6),y=1.12,p=.95)
 for x in (-.7,-.2,.3):cone(x,x+.09,1.12,.08,.3,.3,steel)
 for x,l,h in ((-.75,.5,.34),(-.2,.42,.26),(.25,.36,.38)):box(x,-1.08,h/2-.05,l,.42,h,patch if h>.35 else dark);box(x,-1.08,h-.03,l*.9,.06,.05,alloy)
 box(-.65,0,.68,1.0,.5,.16,steel);box(-.8,.02,.8,.42,.3,.14,dark);tube(-.35,-.2,-.05,.82,.15,alloy)
 tube(-1.5,-1.35,.38,.72,.12,burnt);pipe([(-1.2,-.3,.7),(-1.22,-.31,1.25)],.018,alloy);pipe([(-1.35,-.2,.7),(-1.38,-.2,1.0)],.018,alloy)
 engine(-2.3,0,.02,.56,.95,steel);lamp(2.2,.3,.06);lamp(-1.2,1.98,.14,warm)
 gun(1.2,0,-.52,1.5,.075);dress(70,paint,size=.8,mirror=False)

def liberator():
 paint=worn('paint',(.27,.25,.17),panel=.62,rust=.45,chips=.6);mark=worn('mark',(.03,.09,.19),panel=.6,rust=.3,chips=.6);patch=worn('patch',(.17,.165,.14),panel=.5,rust=.5,chips=.5)
 hull=[(-2.9,.95,.5,0),(-1.8,1.25,.72,.05),(.4,1.2,.72,.05),(1.7,.92,.6,0),(2.9,.62,.42,-.08),(3.5,.38,.22,-.14)]
 body(hull,dark,p=.5);armour(hull,[paint,patch,mark],p=.5,nx=10,na=16,x1=3.3)
 plate([(-2.4,-.55),(.5,-.55),(1.0,-.3),(1.0,.3),(.5,.55),(-2.4,.55)],.74,.2,mark);plate([(-2.0,-.32),(-.3,-.32),(-.3,.32),(-2.0,.32)],.94,.2,steel)
 for k in range(6):box(-1.85+k*.28,0,1.17,.14,.5,.08,dark)
 canopy([(1.0,.15,.08,.62),(1.35,.45,.33,.5),(2.1,.42,.31,.36),(2.75,.22,.17,.24)],[(1.4,.465,.345,.5),(1.75,.455,.335,.43),(2.1,.435,.325,.36),(2.45,.33,.25,.3)])
 for s in (1,-1):
  pod=[(-3.0,.36,.36,-.05),(-2.2,.52,.5,-.05),(.6,.5,.48,-.05),(1.9,.32,.34,-.08),(2.5,.12,.14,-.1)]
  body(pod,dark,y=2.45*s,p=.55);armour(pod,[paint,patch,mark],y=2.45*s,p=.55,nx=8,na=12,x1=2.2)
  box(-.8,2.45*s,.5,2.0,.42,.1,mark);box(-1.95,2.45*s,.5,.5,.6,.2,dark)
  for x in (-1.7,.35):
   box(x,1.75*s,0,.75,1.2,.34,dark);box(x,1.75*s,.2,.5,1.0,.08,steel)
   for k in (-.2,0,.2):pipe([(x+k,1.05*s,.3),(x+k,1.75*s,.38),(x+k,2.2*s,.3)],.04,alloy if k else brass)
  engine(-3.3,2.45*s,-.05,.44,.8,steel);engine(-3.15,.5*s,.05,.44,.7,steel)
  gun(1.1,2.98*s,-.12,1.9,.08);pipe([(-2.5,.95*s,.6),(-1.2,1.15*s,.75),(.5,1.02*s,.72)],.06,alloy);pipe([(-2.5,.82*s,.66),(-1.2,.98*s,.8),(.4,.9*s,.77)],.035,brass)
  plate([(-1.2,2.9),(-2.0,3.75),(-2.6,3.75),(-2.3,2.9)],-.05,.12,paint,(s,));plate([(-1.6,3.0),(-2.05,3.5),(-2.3,3.5),(-2.15,3.0)],.07,.04,mark,(s,))
 dress(130,paint);lamp(2.95,0,.3);lamp(-2.4,3.72,.1,warm)

def nostromo():
 paint=worn('paint',(.13,.137,.15),panel=.66,rust=.25,chips=.6);mark=worn('mark',(.21,.02,.018),panel=.6,rust=.3,chips=.65);patch=worn('patch',(.19,.19,.195),panel=.5,rust=.35,chips=.6)
 hull=[(-4.2,.75,.5,0),(-3.0,1.15,.75,.05),(-.8,.95,.7,.05),(1.6,.62,.5,.02),(3.0,.6,.45,0),(3.6,.5,.36,-.03)]
 body(hull,dark,p=.55);armour(hull,[paint,patch,mark],p=.55,nx=9,na=16,x1=-.3)
 plate([(3.1,-1.55),(4.3,-1.2),(4.95,-.5),(4.95,.5),(4.3,1.2),(3.1,1.55),(2.55,.7),(2.55,-.7)],-.28,.42,paint);plate([(3.25,-1.15),(4.15,-.9),(4.6,-.35),(4.6,.35),(4.15,.9),(3.25,1.15)],.14,.12,mark)
 canopy([(3.15,.2,.08,.3),(3.45,.48,.3,.24),(4.1,.4,.26,.2),(4.6,.16,.12,.14)],[(3.5,.495,.315,.24),(3.8,.465,.295,.22),(4.05,.42,.275,.2),(4.35,.29,.2,.17)])
 for s in (1,-1):
  plate([(-.2,.8),(-1.3,3.6),(-2.2,5.1),(-3.6,5.3),(-3.4,3.4),(-3.6,.9)],-.1,.2,dark,(s,),lift=.03)
  for k in range(5):
   # Overlapping wing armour, one strake behind the other.
   y0,y1=1.0+k*.82,1.0+k*.82+.76;x=lambda y,t:(-.35-.42*(y-.8))*(1-t)+(-3.45-.02*y)*t
   for i in range(4):
    t0,t1=i/4+.012,(i+1)/4-.012;q=[(x(y0,t0),y0),(x(y1,t0),y1),(x(y1,t1),y1),(x(y0,t1),y0)]
    plate(q,.1,rnd.uniform(.03,.1),mark if i==0 and k in (1,2) else rnd.choice([paint,paint,patch]),(s,),lift=.03)
  tube(-4.0,-1.4,5.25*s,.05,.24,steel,.18);tube(-1.45,-.3,5.25*s,.05,.07,alloy)
  for x in (-3.4,-2.8,-2.2):cone(x,x+.14,5.25*s,.05,.29,.28,alloy)
  engine(-4.3,2.35*s,.14,.56,1.6,steel);engine(-4.45,.62*s,.1,.48,.9,steel)
  gun(-1.0,2.6*s,-.1,2.3,.1);pipe([(-3.4,.75*s,.78),(-1.4,.72*s,.82),(1.4,.42*s,.56)],.07,alloy);pipe([(-3.4,.9*s,.7),(-1.4,.85*s,.72),(1.0,.55*s,.55)],.04,brass)
 for i in range(8):x=-.35+i*.36;loft([ring(x+d,.98-.11*x,.76-.09*x,.03,p=.6) for d in (0,.14)],steel if i%2 else dark,bevel=.02)
 plate([(-3.8,-.45),(-1.0,-.38),(-.6,0),(-1.0,.38),(-3.8,.45)],.75,.3,mark);plate([(-3.4,-.07),(-2.0,-.05),(-2.9,.05),(-3.4,.07)],1.0,.55,dark)
 dress(170,paint,size=1.15);lamp(4.6,.62,.2);lamp(-2.9,5.2,.35,warm)

def bigboy():
 paint=worn('paint',(.3,.225,.085),panel=.72,rust=.55,chips=.7);mark=worn('mark',(.095,.097,.1),panel=.7,rust=.4,chips=.7);patch=worn('patch',(.2,.17,.11),panel=.6,rust=.6,chips=.6)
 hull=[(-4.6,1.7,.8,0),(-3.0,2.35,1.05,.05),(.6,2.3,1.05,.05),(2.6,1.7,.85,0),(4.2,1.0,.5,-.1),(4.9,.6,.25,-.18)]
 body(hull,dark,p=.42);armour(hull,[paint,patch,mark],p=.42,nx=11,na=20,high=.09,gap=.045,x1=4.6)
 plate([(-4.0,-1.25),(1.2,-1.25),(2.3,-.7),(2.3,.7),(1.2,1.25),(-4.0,1.25)],1.04,.28,mark);plate([(-3.5,-.85),(-.5,-.85),(0,-.45),(0,.45),(-.5,.85),(-3.5,.85)],1.32,.3,paint);plate([(-3.1,-.5),(-1.5,-.5),(-1.5,.5),(-3.1,.5)],1.62,.28,steel)
 canopy([(1.9,.25,.1,.98),(2.25,.62,.4,.82),(3.2,.55,.36,.55),(3.95,.25,.2,.36)],[(2.3,.64,.415,.82),(2.75,.615,.395,.68),(3.2,.565,.375,.55),(3.55,.42,.3,.45)])
 for s in (1,-1):
  for i,x in enumerate((-3.0,-1.1,.8)):
   pod=[(x-.85,.7,.7,-.1),(x-.7,.84,.84,-.1),(x+.7,.84,.84,-.1),(x+.85,.7,.7,-.1)]
   body(pod,dark,y=3.2*s,p=.45);armour(pod,[mark,patch,paint] if i==1 else [paint,patch,mark],y=3.2*s,p=.45,nx=3,na=14,high=.08)
   box(x,3.2*s,.8,.9,.5,.16,dark);box(x,3.2*s,.9,.5,.22,.1,alloy)
   for k in (-.3,.3):pipe([(x+k,2.2*s,.95),(x+k,2.6*s,1.0),(x+k,3.0*s,.86)],.06,alloy)
  box(-1.1,2.45*s,-.1,5.0,.4,.6,steel);box(-1.1,4.02*s,-.1,5.0,.16,.5,dark);plate([(1.65,2.6),(3.1,2.75),(3.1,3.3),(1.65,3.95)],-.5,.75,paint,(s,))
  engine(-5.0,1.25*s,.1,.8,1.0,steel);gun(2.4,3.05*s,.25,2.0,.12);gun(2.6,1.55*s,-.35,1.8,.1)
  pipe([(-4.0,1.5*s,1.15),(-1.5,1.9*s,1.2),(.8,1.7*s,1.15)],.1,alloy);pipe([(-4.0,1.34*s,1.2),(-1.5,1.68*s,1.24),(.8,1.5*s,1.18)],.05,brass)
 engine(-5.05,0,.5,.64,1.0,steel)
 for x in (-2.8,-2.3,-1.8):tube(x,x+.2,0,1.96,.2,alloy)
 dress(200,paint,size=1.3);lamp(4.1,.55,.3,white,.09);lamp(-3.6,4.02,.3,warm,.09)

def lordakia():
 # A grown vessel: ribbed carapace, three pairs of curved feelers, a lit core.
 shell=mat('carapace',(.008,.075,.15),.45,.24,clear=.9);soft=mat('membrane',(.012,.17,.26),.1,.3,clear=1)
 bone=mat('ribs',(.13,.21,.25),.5,.28);core=mat('core',(.15,.95,1),glow=5)
 body([(-3.4,.12,.1,.1),(-2.6,.75,.45,.15),(-1.1,1.6,.95,.2),(.6,1.95,1.05,.15),(1.9,1.5,.8,0),(2.7,.8,.45,-.1),(3.0,.35,.2,-.15)],soft,p=1)
 for i in range(6):
  x=-2.5+i*.82;w=[.95,1.5,1.85,2.05,1.9,1.35][i];h=[.55,.95,1.15,1.2,1.02,.7][i]
  loft([ring(x+.75*t,w*(1-.2*t),h*(1-.16*t)+.04,.17,p=1,n=40) for t in (0,.33,.66,1)],shell,bevel=0)
  loft([ring(x+d,w+.03,h+.07,.17,p=1,n=40) for d in (-.05,.05)],bone,bevel=0)
 for s in (1,-1):
  for k,(x,r,a,l) in enumerate([(1.4,.3,.5,5.2),(-.1,.33,-.15,5.0),(-1.6,.26,-.75,4.8)]):
   base=Vector((x,1.5*s,.1));last=None
   for i in range(15):
    t=i/14;ang=a-t*(.25+.55*k)+(1.35 if k==0 else .25)*t*t
    pt=base+Vector((sin(ang)*l*t*(1.05 if k==0 else .8),s*cos(ang)*l*t*.82,.55*sin(pi*t)-.2*t))
    if last is not None:
     q=r*(1-.86*t)
     d=(pt-last).normalized();u=d.orthogonal().normalized();v=d.cross(u)
     f=lambda c,m:[c+(u*cos(2*pi*j/14)+v*sin(2*pi*j/14))*m for j in range(14)]
     loft([f(last,q*1.12),f(last.lerp(pt,.6),q),f(pt,q*.8)],shell if i%2 else bone,bevel=0)
    last=pt
   box(*last,.12,.12,.12,core,trim=False,bevel=.02)
  for j,(x,y) in enumerate([(2.35,.52),(1.95,.95)]):
   body([(x-.2,.05,.05,.33),(x,.17,.12,.4),(x+.2,.05,.05,.3)],core,y=y*s,p=1)
 for i in range(5):body([(-2.1+i*.82-.16,.03,.03,1.02+.12*sin(i)),(-2.1+i*.82,.13,.1,[.8,1.17,1.36,1.38,1.2][i]),(-2.1+i*.82+.16,.03,.03,1.0+.12*sin(i))],core,p=1)
 tube(-3.75,-3.1,0,.1,.24,bone,.42);tube(-3.8,-3.74,0,.1,.2,core,bevel=0,trim=False)

def tor():
 # Standing ring, open side up. The game draws the energy field inside.
 paint=worn('paint',(.16,.165,.175),panel=.7,rust=.45,chips=.65);mark=worn('mark',(.42,.21,.04),panel=.6,rust=.6,chips=.85);patch=worn('patch',(.1,.1,.108),panel=.5,rust=.4,chips=.5)
 n=24
 for k,r in enumerate((5.0,5.42,5.9)):pipe([(r*cos(2*pi*j/36),r*sin(2*pi*j/36),.62) for j in range(37)],(.07,.05,.09)[k],(alloy,brass,steel)[k])
 for i in range(n):
  a=2*pi*i/n;w=pi/n*.93
  def seg(r0,r1,z,h,m,k=1,**q):
   p=[(r*cos(a+t*w*k),r*sin(a+t*w*k)) for r,t in [(r0,-1),(r1,-1),(r1,1),(r0,1)]]
   plate(p,z,h,m,bevel=.05,**q)
  seg(4.7,6.2,-.5,.9,paint);seg(4.45,4.75,-.3,.62,steel)
  seg(5.05,5.8,.4,.22,mark if i%6==0 else patch,.8)
  if i%2==0:seg(6.15,6.55,-.3,.55,steel,.7)
  r=5.42;box(r*cos(a),r*sin(a),.68,.28,.28,.14,alloy)
  q=4.5;box(q*cos(a),q*sin(a),.36,.13,.13,.1,blue,trim=False,bevel=.01)
 for i in range(4):
  a=pi/4+i*pi/2;c,s=cos(a),sin(a)
  for r,l,h,m in [(6.3,1.9,1.3,paint),(6.9,1.0,1.7,dark),(5.9,.5,1.75,mark)]:
   p=[(r*c+u*c-v*s,r*s+u*s+v*c) for u,v in [(-l/2,-.75),(l/2,-.55),(l/2,.55),(-l/2,.75)]]
   plate(p,-.65,h,m,bevel=.07)
  box(7.05*c,7.05*s,1.12,.22,.22,.16,warm,trim=False)
 dress(420,paint,size=1.5)
def leucht(rgb,k=3.2):return mat('glow',rgb,glow=k)
def kanone(n,rgb):
 paint=mat('paint',[(.2,.21,.2),(.17,.2,.16),(.2,.13,.1),(.14,.16,.21)][n],.5,.38,panel=.5);hot=leucht(rgb)
 # Twin rails with the charge between them, on a yoke.
 plate([(-1.5,-.34),(-1.15,-.46),(.1,-.46),(.45,-.3),(.45,.3),(.1,.46),(-1.15,.46),(-1.5,.34)],-.22,.5,paint)
 box(-.55,0,.36,1.0,.42,.2,dark);box(-.95,0,.47,.3,.24,.12,alloy)
 for s in (1,-1):
  box(1.02,.19*s,.05,1.35,.12,.34,steel);box(1.62,.19*s,.05,.16,.17,.42,alloy)
  for k in range(3+n):box(-1.0+k*.24,.5*s,.05,.09,.14,.36,alloy)
  if n>1:tube(-.75,.45,.62*s,-.1,.11,dark);tube(.45,.55,.62*s,-.1,.085,hot,trim=False,bevel=0)
 box(1.0,0,.05,1.2,.13,.1,hot,trim=False,bevel=.01)
 for k in range(2+n):box(.62+k*.26,0,.2,.06,.42,.07,steel)
 box(-.55,0,-.42,.5,.3,.45,dark);loft([[(-.55+r*cos(2*pi*j/24),r*sin(2*pi*j/24),z) for j in range(24)] for r,z in [(.62,-.82),(.56,-.62)]],steel)
 if n==3:plate([(-1.3,-.1),(-.1,-.06),(-.1,.06),(-1.3,.1)],.52,.3,paint)
def antrieb(n,rgb):
 paint=mat('paint',[(.24,.23,.2),(.2,.22,.2),(.25,.2,.12),(.24,.15,.09),(.12,.17,.2),(.2,.22,.25)][n],.45,.4,panel=.45);hot=leucht(rgb,2.6)
 r=.52+.035*n
 tube(-1.05,.55,0,.12,r,paint);tube(.5,1.0,0,.12,r*1.12,steel,r*.95);tube(.9,1.03,0,.12,r*.78,void)
 for j in range(12):
  a=2*pi*j/12;box(.99,.44*r*1.2*cos(a),.12+.44*r*1.2*sin(a),.07,.05,.2,alloy)
 tube(.95,1.22,0,.12,.17,alloy,.05)
 tube(-1.45,-1.0,0,.12,r*.62,dark,r*.95);tube(-1.47,-1.4,0,.12,r*.54,hot,trim=False,bevel=0)
 for k in range(2+n//2):tube(-.85+k*.36,-.72+k*.36,0,.12,r*1.09,alloy)
 for s in (1,-1):
  for x in (-.7,.3):box(x,.42*s,-.52,.18,.2,.7,dark)
  if n>=2:tube(-.9,.4,(r+.2)*s,.02,.15,dark);tube(-1.0,-.9,(r+.2)*s,.02,.11,hot,trim=False,bevel=0)
  if n>=4:pipe([(-.6,.3*s,.12+r),(0,.38*s,.3+r),(.55,.28*s,.14+r)],.05,alloy)
 plate([(-1.1,-.62),(.7,-.62),(.7,.62),(-1.1,.62)],-.95,.14,steel)
 if n==5:plate([(-.8,-.1),(.35,-.1),(.35,.1),(-.8,.1)],.12+r,.2,paint)
def schild(n,rgb):
 paint=mat('paint',[(.16,.2,.17),(.13,.18,.22),(.25,.2,.1),(.18,.13,.22),(.2,.22,.26)][n],.5,.38,panel=.45);hot=leucht(rgb,2.4)
 hexa=lambda r,o=0:[(r*cos(pi*i/3+o),r*sin(pi*i/3+o)) for i in range(6)]
 plate(hexa(1.35),-.95,.24,paint);plate(hexa(1.1),-.71,.14,steel);plate(hexa(.62),-.57,.16,dark)
 body([(-.5,.05,.05,.12),(-.36,.36,.36,.12),(0,.5,.5,.12),(.36,.36,.36,.12),(.5,.05,.05,.12)],hot,p=1)
 m=3 if n<3 else 4
 for i in range(m):
  a=2*pi*i/m+pi/6;c,s=cos(a),sin(a)
  pts=[(c*q,s*q,z) for q,z in [(1.0,-.7),(1.2,-.1),(1.05,.55),(.55,.95),(.2,1.02)]]
  pipe(pts,.11,steel);pipe([(x*1.1,y*1.1,z+.04) for x,y,z in pts[:4]],.045,alloy)
  box(c*1.17,s*1.17,.05,.3,.3,.34,paint);box(c*1.33,s*1.33,.05,.08,.08,.2,hot,trim=False,bevel=.01)
 tube(-.13,.13,0,1.04,.0001,dark) if 0 else box(0,0,1.03,.46,.46,.16,dark);box(0,0,1.13,.2,.2,.08,hot,trim=False,bevel=.01)
 if n in (2,4):
  for r,z in [(.86,.12)]:
   pipe([(r*cos(2*pi*j/12),r*sin(2*pi*j/12),z) for j in range(13)],.04,alloy)
def roboter(n,rgb):
 paint=mat('paint',[(.27,.27,.25),(.34,.24,.07),(.2,.24,.28)][n],.4,.42,panel=.5);hot=leucht(rgb)
 plate([(-.75,-.45),(.55,-.55),(.85,-.25),(.85,.25),(.55,.55),(-.75,.45)],-.35,.62,paint)
 plate([(-.6,-.3),(.3,-.36),(.3,.36),(-.6,.3)],.27,.2,steel)
 box(.86,0,.0,.08,.34,.16,hot,trim=False,bevel=.01);tube(-.35,-.05,0,.56,.13,dark);box(-.02,0,.56,.06,.16,.16,hot,trim=False,bevel=.01)
 for s in (1,-1):
  box(0,.68*s,-.5,1.5,.26,.36,dark)
  for x in (-.55,-.18,.18,.55):box(x,.68*s,-.5,.2,.32,.42,steel)
  for k in range(1+n):
   x=.35-k*.5;pipe([(x,.5*s,.2),(x+.25,.95*s,.62),(x+.75,.85*s,.55),(x+1.0,.5*s,.05)],.065,alloy)
   box(x+.25,.95*s,.62,.2,.2,.2,dark);box(x+1.0,.5*s,.0,.14,.14,.2,steel)
   box(x+1.03,.5*s,-.12,.06,.06,.08,hot,trim=False,bevel=.01)
def zellen(n,rgb):
 paint=mat('paint',(.13,.14,.15),.5,.42,panel=.5);hot=leucht(rgb,2.2)
 box(0,0,-.62,2.1,1.5,.3,paint)
 for s in (1,-1):box(0,.72*s,-.2,2.1,.1,.62,paint);box(1.0*s,0,-.2,.1,1.5,.62,paint);box(1.02*s,.7,-.1,.2,.2,.95,steel);box(1.02*s,-.7,-.1,.2,.2,.95,steel)
 for i in range(3):
  for j in (-1,1):
   x,y=-.6+i*.6,.32*j
   ringz=lambda r,z:[(x+r*cos(2*pi*k/20),y+r*sin(2*pi*k/20),z) for k in range(20)]
   loft([ringz(.24,-.5),ringz(.24,.1)],dark);loft([ringz(.2,.1),ringz(.2,.62)],hot,bevel=0,trim=False)
   loft([ringz(.25,.58),ringz(.25,.72),ringz(.12,.82)],alloy)
   if n>1:loft([ringz(.215,.3),ringz(.215,.4)],steel)
def rakete(n,rgb):
 paint=mat('paint',[(.5,.5,.48),(.2,.23,.17),(.13,.14,.17)][n],.35,.36);mark=mat('mark',[(.5,.03,.02),(.55,.36,.03),(.05,.2,.5)][n],.35,.4);hot=leucht(rgb)
 l,r=[(1.25,.2),(1.45,.25),(1.6,.23)][n]
 tube(-l,l*.45,0,0,r,paint);body([(l*.45,r,r,0),(l*.75,r*.82,r*.82,0),(l*.95,r*.4,r*.4,0),(l*1.05,.02,.02,0)],mark,p=1)
 for x in (-l*.55,.1*l):tube(x,x+.1,0,0,r*1.08,mark)
 tube(-l-.18,-l,0,0,r*.6,dark,r*.9);tube(-l-.2,-l-.15,0,0,r*.5,hot,trim=False,bevel=0)
 for k in range(3 if n==0 else 4):
  a=2*pi*k/(3 if n==0 else 4)+.4;c,s=cos(a),sin(a)
  for x0,x1,h in [(-l,-l*.55,.38)]+([(-.1,.25,.24)] if n else []):
   q=[(x0,r*.9),(x1,r*.9),(x0+.12,r+h),(x0-.08,r+h)]
   side=[(-s*.03,c*.03),(s*.03,-c*.03)]
   loft([[(x,c*t+u,s*t+v) for x,t in q] for u,v in side],steel,bevel=.01)
 if n==2:
  for s in (1,-1):tube(-l*.9,.1,s*(r+.13),0,.1,dark);tube(.1,.3,s*(r+.13),0,.1,mark,.02)
def rechner(n,rgb):
 paint=mat('paint',[(.23,.12,.08),(.13,.12,.18)][n],.5,.4,panel=.45);glow=leucht(rgb,2.4)
 box(0,0,-.55,2.2,1.5,.34,dark);box(0,0,-.3,1.9,1.25,.2,paint)
 for k in range(9):box(-.72+k*.18,0,.02,.07,1.05,.5,steel if k%3 else alloy)
 for s in (1,-1):
  box(0,.74*s,-.35,1.7,.12,.5,paint);box(.95*s,.45,-.1,.16,.2,.8,steel);box(.95*s,-.45,-.1,.16,.2,.8,steel)
  pipe([(-.8,.62*s,-.2),(-.3,.7*s,.42),(.3,.7*s,.42),(.8,.62*s,-.2)],.055,alloy)
 if n:
  for k in range(3):tube(-.5+k*.45,-.3+k*.45,0,.5,.36,dark);tube(-.3+k*.45,-.06+k*.45,0,.5,.27,glow,trim=False,bevel=0)
 else:box(0,0,.36,.9,.62,.18,dark);box(0,0,.47,.5,.3,.07,glow,trim=False,bevel=.01);[box(-.3+k*.3,.42*s,.36,.12,.16,.12,alloy) for k in range(3) for s in (1,-1)]
def kapsel(n,rgb):
 paint=mat('paint',[(.27,.09,.06),(.09,.17,.22),(.11,.2,.1),(.27,.2,.07)][n],.45,.42,panel=.4);glow=leucht(rgb,2.2)
 z=lambda r,h:[(r*cos(2*pi*k/28),r*sin(2*pi*k/28),h) for k in range(28)]
 loft([z(.95,-1.15),z(.95,-.85)],dark);loft([z(.8,-.85),z(.8,-.6)],paint);loft([z(.42,-.6),z(.42,.62)],glow,trim=False,bevel=0)
 for k in range(5):loft([z(.56,-.5+k*.24),z(.56,-.41+k*.24)],alloy)
 loft([z(.8,.6),z(.84,.85),z(.5,1.08)],paint);loft([z(.28,1.05),z(.28,1.25)],dark)
 for k in range(4):
  a=pi/4+k*pi/2;c,s=cos(a),sin(a);box(.74*c,.74*s,0,.2,.2,1.5,steel);box(.88*c,.88*s,-1.0,.3,.3,.32,dark)
 pipe([(.3,.2,1.1),(.8,.35,.95),(.92,.3,.2),(.85,.25,-.7)],.06,alloy)
def drohne(n,rgb):
 paint=mat('paint',(.24,.26,.28) if n==1 else (.26,.2,.12),.45,.38,panel=.5);hot=leucht(rgb)
 plate([(-.9,-.3),(.3,-.42),(1.1,-.12),(1.1,.12),(.3,.42),(-.9,.3)],-.12,.34,paint);box(.55,0,.27,.5,.3,.14,dark);box(1.1,0,.03,.06,.2,.1,hot,trim=False,bevel=.01)
 tube(-1.2,-.85,0,.05,.2,steel);tube(-1.24,-1.18,0,.05,.16,hot,trim=False,bevel=0)
 for s in (1,-1):
  if n==2:
   plate([(-.3,.4),(.3,.4),(.2,1.0),(-.45,1.0)],-.05,.14,steel,(s,));body([(-.9,.14,.14,.02),(-.6,.26,.26,.02),(.4,.26,.26,.02),(.95,.1,.1,.02)],paint,y=1.15*s,p=.7);box(-.1,1.15*s,.3,.6,.2,.1,hot,trim=False,bevel=.01)
  else:plate([(-.8,.3),(.05,.38),(-.55,1.15),(-.95,1.15)],-.02,.12,paint,(s,),lift=.15);box(-.72,1.15*s,.22,.5,.08,.14,steel)
if name in ITEMS:
 kind,*args=ITEMS[name];globals()[kind](*args)
else:globals()[name]()
b.context.view_layer.update()
cam=link(b.data.objects.new('camera',b.data.cameras.new('ortho')))
S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=SPAN
cam.location=(0,-40*sqrt(1-PROJ**2),40*PROJ);cam.data.clip_end=100
cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
k=SPAN/14
for pos,power,size,col in [((-5,3,8),1500,2.4,(1,.965,.9)),((1,-7,4),330,2.2,(.93,.97,1)),((5,6,2.5),620,1.5,(.62,.8,1)),((0,-2,9),420,2,(1,1,1))]:
 l=link(b.data.objects.new('softbox',b.data.lights.new('key','AREA')))
 l.location=[c*k*1.3 for c in pos];l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
 l.data.energy=power*(k*1.3)**2;l.data.size=size*k*1.3;l.data.color=col
os.makedirs(out,exist_ok=True)
for i in only or range(FRAMES):
 root.rotation_euler.z=-2*pi*i/FRAMES
 S.render.filepath=os.path.join(out,'%03d.png'%i)
 b.ops.render.render(write_still=True)
