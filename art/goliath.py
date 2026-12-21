"""Orthographic sprite renderer for the supplied merged K2. Blender 4.3."""
import bpy as b, sys, os, numpy as np
from math import pi, cos, sin, sqrt
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:]
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
S.cycles.samples=int(os.getenv("SAMPLES",18))
S.cycles.max_bounces=1
S.cycles.diffuse_bounces=0
S.cycles.glossy_bounces=1
S.cycles.use_denoising=False
S.render.film_transparent=True
S.render.resolution_percentage=100
S.render.resolution_x=S.render.resolution_y=int(os.getenv("SIZE",864))
S.view_settings.view_transform='Standard'
S.view_settings.exposure=-.86
S.world=b.data.worlds.new('space')
S.world.color=(.175,.17,.18)
def link(o):
 S.collection.objects.link(o)
 return o
root=link(b.data.objects.new('ship',None))
def mat(name,rgb,metal=.72,rough=.32,light=0):
 m=b.data.materials.new(name);m.use_nodes=True
 nodes=m.node_tree.nodes
 p=nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*rgb,1)
 p['Metallic'].default_value=metal;p['Roughness'].default_value=rough
 if light:
  p['Emission Color'].default_value=(*rgb,1)
  p['Emission Strength'].default_value=light
 else:
  tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=11
  tex.inputs['Detail'].default_value=3
  coord=nodes.new('ShaderNodeTexCoord')
  L=m.node_tree.links.new
  L(coord.outputs['Object'],tex.inputs['Vector'])
  mix=nodes.new('ShaderNodeMixRGB')
  mix.inputs[1].default_value=(*[c*.36 for c in rgb],1)
  mix.inputs[2].default_value=(*[c*1.52 for c in rgb],1)
  L(tex.outputs['Fac'],mix.inputs[0])
  ao=nodes.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.58;ao.samples=3
  L(mix.outputs[0],ao.inputs['Color']);L(ao.outputs['Color'],p['Base Color'])
  bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.14;bump.inputs['Distance'].default_value=.011
  L(tex.outputs['Fac'],bump.inputs['Height']);L(bump.outputs['Normal'],p['Normal'])
 return m
iron=mat('Gunmetal',(.073,.071,.082),.63,.37)
coal=mat('Recess',(.021,.019,.023),.58,.46)
olive=mat('Field paint',(.156,.151,.105),.31,.59)
drab=mat('Dark olive',(.104,.098,.067),.45,.54)
steel=mat('Steel',(.169,.171,.19),.73,.34)
alu=mat('Alloy',(.51,.505,.556),.71,.265)
rim=mat('Polished edge',(.66,.66,.69),.83,.19)
gold=mat('Fittings',(.42,.33,.15),.62,.31)
glass=mat('Glass',(.029,.026,.025),.73,.19)
light=mat('Navigation light',(1,.955,.81),light=2)
# A fixed reflection card on the inner bevel reproduces the silver sweep
# across the far bow without baking it onto the near bow.
def reflection(name,col,strength,angle):
 m=mat(name,col,.74,.34)
 n=m.node_tree.nodes
 L=m.node_tree.links.new
 d=n.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT'
 d.inputs[1].default_value=Vector((0,-angle,1)).normalized()
 L(n.new('ShaderNodeNewGeometry').outputs['Normal'],d.inputs[0])
 power=n.new('ShaderNodeMath');power.operation='POWER'
 power.inputs[1].default_value=15
 L(d.outputs[1],power.inputs[0])
 p=n.get('Principled BSDF').inputs
 p['Emission Color'].default_value=(strength,strength,strength*1.04,1)
 L(power.outputs[0],p['Emission Strength'])
 return m
chrome=reflection('Reflector',(.32,.33,.365),1.54,.84)
bright=reflection('Burnished',(.5,.485,.52),1.89,.84)
b.ops.wm.stl_import(filepath=os.path.abspath(os.environ['GOLIATH_STL']))
ship=b.context.object
assert len(ship.data.polygons)==1468406
ship.parent=root
ship.rotation_euler.z=pi/2
ship.location=(0,.5314,-.4)
mesh=ship.data
# Retain the merged hull. Reprofile the swept tips, tail, outriggers and
# the underslung gun in the original coordinate system (+X forward).
v=np.empty(len(mesh.vertices)*3,dtype=np.float32)
mesh.vertices.foreach_get('co',v)
x,y,z=v.reshape(-1,3).T
a=np.abs(y)
def ramp(t):return np.clip(t,0,1)
aft=ramp((-x-1.6)*2)*ramp((a-1)*1.3)
y*=1+.24*aft
z[:]-=aft*(z-.82)*.53
z[:]-=ramp((-x-2)/2)*np.maximum(0,z-1.21)*.78
nose=ramp((x-3.23)/2.93)*ramp(a*1.8)
# Reduce the merged dorsal cap to fit between the open aft outriggers.
tail=ramp((-x-5.22)/.86)*ramp((1.3-a)*3)
y*=1-tail*.73
z[:]-=tail*.26
y*=1-.09*nose
# Narrow the extremities as the two blades converge.
t=ramp((x-4.37)/1.84)
y[:]=y*(1-t*.37)+np.sign(y)*t*.37*(2.5-1.78*t)
x[:]+=nose*.07
wing=ramp((a-3.12)*1.2)*ramp((x-.4)*2)
x[:]-=wing*1.27
y[:]+=np.sign(y)*wing*.64
gun=(z<-.41)&(x>-.92)&(a<.74)
z[gun]+=ramp((-z[gun]-.41)*2.1)*.86
mesh.vertices.foreach_set('co',v)
mesh.update()
for m in [iron,coal,olive,drab,steel,alu,rim,gold,glass]:mesh.materials.append(m)
centres=np.empty(len(mesh.polygons)*3,dtype=np.float32)
mesh.polygons.foreach_get('center',centres)
X,Y,Z=centres.reshape(-1,3).T
Y=np.abs(Y)
mats=np.zeros(len(X),dtype=np.int32)
def paint(where,idx):mats[where]=idx
paint((X<-1.65)&(Y>1.17),2)
paint((X<-1.65)&(Y>3.1),3)
paint((X<-1.55)&(Y<1.17)&(Z>.5),4)
paint((X<-1.9)&(Y<.66)&(Z>1.14),1)
paint((X<-5.12)&(Y<.76),1)
paint((X>-1.9)&(X<-.45)&(Y<.92),3)
paint((X>-.36)&(Y<.66),3)
paint((X>.1)&(Y>3.06),2)
paint((X>1.5)&(X<3.6)&(Y>2.42)&(Z>.34),3)
paint((X>-.35)&(Y>.7)&(Y<3.12)&(Z<-.14),1)
mesh.polygons.foreach_set('material_index',mats)
b.ops.object.shade_smooth_by_angle(angle=.47)

# Fabricate the missing separate pieces in model space. Joining by material
# makes the turntable inexpensive to update even with hundreds of ribs.
parts={}
def solid(rows,material,caps=True):
 verts,faces=parts.setdefault(material,([],[]))
 n=len(rows[0]);k=len(verts)
 for row in rows:verts.extend(row)
 if caps:faces.append(tuple(range(k+n-1,k-1,-1)))
 for row in rows[1:]:
  for j in range(n):
   a=k+j;c=k+(j+1)%n
   faces.append((a,c,c+n,a+n))
  k+=n
 if caps:faces.append(tuple(range(k,k+n)))
def pipe(p,q,r,m,n=10,r2=None):
 d=(Vector(q)-Vector(p)).normalized()
 u=d.orthogonal().normalized();w=d.cross(u)
 ring=[cos(2*pi*j/n)*u+sin(2*pi*j/n)*w for j in range(n)]
 solid([[Vector(pt)+t*rad for t in ring] for pt,rad in [(p,r),(q,r if r2 is None else r2)]],m)
def rod(x0,x1,y,z,r,m,r2=None,n=10):
 pipe((x0,y,z),(x1,y,z),r,m,n,r2)
def plate(points,z,h,m,bevel=.024):
 # Raised chamfered lip on both wings.
 if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))<0:points=points[::-1]
 cx,cy=np.mean(points,axis=0)
 solid([[(cx+(x-cx)*s,cy+(y-cy)*s,H) for x,y in points] for s,H in [(1,z),(1,z+h-bevel),(.91,z+h)]],m)
def block(x,y,z,l,w,h,m):
 plate([(x-l/2,y-w/2),(x+l/2,y-w/2),(x+l/2,y+w/2),(x-l/2,y+w/2)],z-h/2,h,m,min(.025,h*.33))

for s in [-1,1]:
 def panel(shape,z,h,m):plate([(x,s*y) for x,y in shape],z,h,m)
 # Twin swept rear planes and long, stepped wingtip barrels.
 panel([(-5.46,3.2),(-5.03,3.45),(-4.14,3.42),(-3.51,2.77),(-2.26,1.14),(-3.93,1.16),(-4.52,2.23)],.79,.24,olive)
 panel([(-5.1,3.18),(-4.07,3.21),(-3.64,2.81),(-4.59,2.81)],1.017,.055,drab)
 panel([(-4.19,1.94),(-3.76,1.96),(-2.81,1.8),(-2.15,1.09),(-3.84,1.1)],.85,.32,olive)
 for u,v,r,m in [(-5.64,-4.26,.084,steel),(-4.26,-1.92,.048,alu),(-1.92,-.76,.08,iron),(-1.86,-1.69,.097,steel),(-.95,-.81,.092,steel),(-.81,-.72,.094,coal)]:
  rod(u,v,s*3.25,1.09,r,m)
 for x0 in [-4.94,-4.41]:
  block(x0,s*3.23,1.036,.15,.25,.16,iron)
 for i in range(4):
  rod(-3.91+.26*i,-3.69+.26*i,1.49*s,1.172,.108,drab if i%2 else olive)
  rod(-3.91+.26*i,-3.88+.26*i,1.49*s,1.172,.112,iron)
 # Forward fins with a darker inset and separate guide rods.
 panel([(.28,4.52),(.93,4.87),(1.72,4.77),(3.39,3.23),(2.67,2.81),(.96,3.37)],.035,.162,olive)
 panel([(.38,4.51),(.98,4.73),(1.62,4.63),(2.24,4.08),(1.71,4.18),(.76,4.21)],.189,.068,drab)
 panel([(1.48,3.85),(2.64,3.41),(3.27,3.02),(2.28,3.21)],.19,.084,iron)
 rod(.25,3.25,s*4.53,.28,.041,steel)
 rod(3.2,4.75,s*4.53,.28,.058,iron)
 rod(4.5,4.78,s*4.53,.28,.069,steel)
 for x0 in [.92,1.35]:
  block(x0,s*4.52,.252,.14,.17,.162,iron)
 # Engine shoulders, cooling fins and paired exhaust bells.
 for y0,r,m in [(.69,.31,alu),(1.04,.086,iron),(.38,.083,steel)]:
  rod(-4.41,-1.97,s*y0,.90,r,bright if y0==.69 else m,n=8)
 rod(-4.73,-3.93,s*.65,.82,.238,steel,.31)
 for i in range(7):
  rod(-3.83+i*.145,-3.78+i*.145,s*.69,.90,.324,steel if i%3 else iron,n=8)
 for x0,x1,r,m in [(-2.58,-2.53,.33,iron),(-2.18,-2.14,.33,steel),(-2.03,-1.95,.35,coal)]:
  rod(x0,x1,s*.69,.90,r,m,n=8)
 rod(-5.93,-4.12,s*.34,.93,.334,iron)
 rod(-6.51,-5.7,s*.34,.93,.317,steel,.26)
 for x0 in [-6.55,-6.41,-6.11,-5.88,-5.56,-5.14,-4.89]:
  rod(x0,x0+.065,s*.34,.93,.347,iron if x0>-6.3 else rim)
 rod(-6.59,-6.54,s*.34,.93,.267,coal)
 for j in [-1,1]:
  rod(-7.12,-5.38,s*.87,.91+j*.29,.051,steel)
  rod(-6.97,-6.81,s*.87,.91+j*.29,.064,alu)
  pipe((-5.38,s*.87,.91+j*.29),(-4.57,s*.47,.88),.068,iron)
  rod(-6.73,-6.1,s*.55,.95+j*.36,.036,rim)
 for xx in [-6.91,-6.49,-5.77]:
  pipe((xx,s*.87,.62),(xx+.12,s*.87,1.2),.034,steel)
  pipe((xx,s*.87,1.2),(xx+.33,s*.3,1.21),.029,rim)
  block(xx+.11,s*.86,1.2,.063,.078,.073,light)
 for j in range(4):
  rod(-5.39+j*.24,-5.21+j*.24,s*.64,1.27,.152,iron if j%2 else steel)
 pipe((-5.52,s*.58,1.03),(-4.12,s*.76,1.27),.091,steel)
 pipe((-4.33,s*.94,.76),(-3.83,s*.78,1.29),.076,rim)
 pipe((-5.73,s*.8,.32),(-4.84,s*1.04,.76),.082,iron)
 panel([(-6.72,.8),(-5.65,1.19),(-4.91,1.03),(-4.39,.51),(-5.83,.41)],.094,.12,iron)
 rod(-4.79,-4.21,s*.69,.88,.254,steel,.31,n=8)
 for j in range(3):
  pipe((-4.55+j*.16,s*.93,.83),(-4.1+j*.16,s*.31,1.51),.052,steel if j!=1 else alu)
 for j in range(3):
  block(-3.64+.41*j,s*.345,1.492,.33,.173,.089,steel)
  rod(-3.64+.41*j,-3.39+.41*j,s*.367,1.54,.044,iron)
 # Dorsal machinery.
 rod(-5.68,-2.35,s*.211,1.344,.119,iron)
 for i in range(8):
  block(-5.35+.37*i,s*.211,1.46,.246,.216,.117,iron if i%3==0 else coal)
 pipe((-4.34,s*.4,1.13),(-3.63,s*.44,1.52),.054,alu)
 panel([(-2.02,.92),(-1.87,1.56),(-1.45,1.42),(-.7,.78),(-.91,.54)],.56,.42,drab)
 rod(-1.86,-.61,s*.78,.92,.17,olive,.10,n=7)
 block(-1.76,s*.91,1.03,.095,.102,.079,light)
 rod(-1.91,-1.19,s*.76,1.12,.154,drab,.072)
 pipe((-1.86,s*.83,1.12),(-2.29,s*.56,1.28),.059,rim)
 # Forward knuckles.
 panel([(-1.12,1.84),(-.57,2.55),(-.22,2.32),(-.06,1.69),(-.77,1.32)],.18,.245,iron)
 panel([(-.96,1.88),(-.55,2.36),(-.33,2.21),(-.19,1.78),(-.71,1.53)],.411,.092,drab)
 rod(-.79,-.56,s*1.96,.513,.046,rim)
 # Segmented steel arch, with a bright inner strip and transverse ribs.
 def arch(x):
  t=(x-2.67)/3.96
  return 2.67*sqrt(max(.02,1-t*t))*(1-.1*max(0,x-3.4)/2.8)
 def band(a,b,profile,m):
  rows=[]
  for x0 in (a,(a+b)*.5,b):
   f=min(1,(6.36-x0)*1.56)
   row=[(x0,s*(arch(x0)+dy*f),z0*f) for dy,z0 in profile]
   rows.append(row if s>0 else row[::-1])
  solid(rows,m)
 for i in range(23):
  a=-.37+i*.286;end=a+.28
  band(a,end,[(-.54,-.174),(.49,-.16),(.5,.128),(.346,.286),(-.183,.344),(-.49,.18)],iron if i%4 else steel)
  band(a+.006,end-.003,[(-.56,-.11),(-.471,.115),(-.16,.332),(-.19,.36),(-.54,.195)],(bright if i%4==0 else chrome) if 5<=i<=14 else steel)
  band(a,a+.025,[(-.562,-.16),(.51,-.14),(.517,.165),(.35,.312),(-.21,.377),(-.55,.215)],coal)
  band(a+.025,a+.041,[(-.55,-.16),(.51,-.14),(.51,.16),(.35,.309),(-.21,.37),(-.54,.21)],rim if i%3==0 else steel)
  if 5<=i<=14:
   band(a+.006,end-.003,[(-.493,.19),(-.425,.209),(-.418,.256),(-.484,.224)],steel)
   band(a+.076,a+.098,[(-.563,-.05),(-.17,.348),(-.193,.38),(-.563,.218)],iron)
  if 8<=i<=20:
   band(a+.095,a+.136,[(.41,.2),(.498,-.102),(.531,-.081),(.46,.22)],alu if i%2 else steel)
  if i>13:
   band(a+.026,end-.053,[(-.07,.338),(.067,.321),(.075,.35),(-.072,.365)],rim if i in (15,19,21) else steel)
   band(a+.06,end-.015,[(.25,.303),(.45,.22),(.445,.247),(.238,.322)],steel)
  if i in (0,1,3,7,9,10,12,15,17,19):
   block(a+.15,s*(arch(a+.15)-.05),.35,.122,.083,.045,steel)
 # Small barrel assembly bridging the central void.
 rod(-.54,1.82,s*.31,-.02,.14,drab)
 rod(.43,2.49,s*.225,.043,.144,iron,.076)
 for xx in [.27,.63,.88,1.04,1.63,1.76]:
  rod(xx,xx+.045,s*.37,.04,.113,steel)
rod(-2.02,-.88,0,1.15,.237,glass)
block(-1.856,0,1.208,.182,1.68,.22,olive)
for xx in [-1.66,-1.28,-.96]:
 pipe((xx,-.275,1.38),(xx,.275,1.38),.036,steel)
rod(-.71,.28,0,.03,.29,drab,.406,n=8)
rod(.21,1.43,0,.08,.44,iron,.35,n=8)
rod(1.38,2.67,0,.067,.322,drab,.118,n=8)
rod(2.38,3.99,0,.064,.075,steel,.015)
for xx in [.19,.33,.43,.84,1.33,1.46,1.76,2.1]:
 rod(xx,xx+.065,0,.065,.445 if xx<1.45 else .312-(xx-1.45)*.13,coal if xx<1.3 else steel,n=8)
rod(.22,1.28,0,.386,.216,drab,.169,n=7)
rod(.36,.64,0,.535,.225,olive,.326,n=7)
rod(.64,1.02,0,.535,.326,olive,.273,n=7)
rod(1.02,1.33,0,.535,.273,drab,.135,n=7)
for side in [-1,1]:
 pipe((.54,side*.26,.48),(.82,side*.47,.075),.056,drab)
 pipe((.87,side*.26,.48),(1.4,side*.32,.056),.067,iron)
 block(.72,side*.246,.55,.061,.061,.065,gold)
for m,(verts,faces) in parts.items():
 data=b.data.meshes.new(m.name)
 data.from_pydata(verts,[],faces)
 data.update()
 obj=link(b.data.objects.new(m.name,data))
 obj.parent=ship;data.materials.append(m)
cam=link(b.data.objects.new('camera',b.data.cameras.new('ortho')))
S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=16
cam.location=(0,-sqrt(51),7);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-5,3,8),465,3,(1,.968,.905)),((1,-7,4),440,3,(.88,.89,1)),((3,7,2),340,2,(1,.97,.925)),((0,-2,8),180,2,(1,1,1))]:
 l=link(b.data.objects.new('softbox',b.data.lights.new('key','AREA')))
 l.location=pos;l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
 l.data.energy=power;l.data.size=size;l.data.color=col
if os.getenv('BLEND_OUT'):b.ops.wm.save_as_mainfile(filepath=os.environ['BLEND_OUT'],compress=True)
for i in list(map(int,args[1:])) or range(64):
 root.rotation_euler.z=-2*pi*i/64
 S.render.filepath=os.path.join(os.path.abspath(args[0]),'%02d.png'%i)
 b.ops.render.render(write_still=True)
