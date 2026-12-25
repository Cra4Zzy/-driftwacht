"""Alien models for the sector. Ships, modules and gate: art/modelle.py (Blender 5.3, Cycles, CPU).
python3 art/flotte.py <model> <out dir> [frame ...]
Nose along +x, one unit equals one sixteenth of the K2 cell. SPAN is the cell width in units."""
import bpy as b, sys, os, random
from math import pi, cos, sin, sqrt
from mathutils import Vector
name,out=sys.argv[1],os.path.abspath(sys.argv[2])
only=list(map(int,sys.argv[3:]))
#        span  frames projection cell
SPEC={'lordakia':(16,128,.78,512)}
SPAN,FRAMES,PROJ,CELL=SPEC[name]
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES';S.cycles.device='CPU'
S.cycles.samples=int(os.getenv('SAMPLES',24))
S.render.use_persistent_data=True
S.cycles.max_bounces=3;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=3
S.cycles.use_denoising=False
S.render.film_transparent=True
S.render.resolution_x=S.render.resolution_y=int(os.getenv('SIZE',CELL))
S.view_settings.view_transform='Standard'
S.view_settings.exposure=-.5
S.world=b.data.worlds.new('space');S.world.color=(.13,.135,.15)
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
steel=mat('steel',(.19,.2,.225),.8,.33,panel=.5)
dark=mat('gunmetal',(.055,.058,.068),.7,.4,panel=.42)
void=mat('recess',(.012,.012,.016),.5,.6)
edge=mat('edge',(.27,.275,.29),.85,.34)
alloy=mat('alloy',(.42,.43,.47),.8,.28)
glass=mat('canopy',(.01,.02,.035),.2,.06,clear=1)
warm=mat('warm lamp',(1,.62,.25),glow=5)
white=mat('white lamp',(1,.96,.85),glow=4)
blue=mat('throat',(.05,.3,.9),glow=1.5)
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
def lamp(x,y,z,m=white,r=.07):
 for s in ((1,-1) if y else (1,)):box(x,y*s,z,r*2,r*2,r*1.4,m,trim=False,bevel=.01)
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

lordakia()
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
