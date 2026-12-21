"""Streuner turntable with the K2 orthographic light rig (Blender 4.3)."""
import bpy as b, sys, os, numpy as np
from math import pi, cos, sin, sqrt
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:]
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
S.cycles.samples=int(os.getenv("SAMPLES",16))
S.render.use_persistent_data=True
S.cycles.max_bounces=1
S.cycles.diffuse_bounces=0
S.cycles.glossy_bounces=1
S.cycles.use_denoising=False
S.render.film_transparent=True
S.render.resolution_percentage=100
S.render.resolution_x=S.render.resolution_y=int(os.getenv("SIZE",512))
S.view_settings.view_transform='Standard'
S.view_settings.exposure=-.41
S.world=b.data.worlds.new('space')
S.world.color=(.105,.103,.108)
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
  bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.084;bump.inputs['Distance'].default_value=.011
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
glass=mat('Glass',(.012,.012,.014),.54,.315)
light=mat('Navigation light',(1,.955,.81),light=2)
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

ship=link(b.data.objects.new('Streuner',None))
ship.parent=root
ship.rotation_euler.z=pi/2
ship.location.y=0
red=mat('Oxide red',(.105,.005,.01),.7,.218)
wine=mat('Lacquered piping',(.078,.005,.01),.74,.22)
sand=mat('Titanium olive',(.371,.348,.262),.64,.302)
edge=mat('Buffed lips',(.561,.542,.457),.74,.255)
void=mat('Intake',(.006,.006,.008),.32,.56)
hot=mat('Throat',(.19,.012,.004),light=.42)
def section(x,w,h,z,n=32,p=.73):
 def power(v):return np.sign(v)*abs(v)**p
 return [(x,w*power(cos(j*2*pi/n)),z+h*power(sin(j*2*pi/n))) for j in range(n)]
def body(rows,m,p=.73):
 solid([section(*row,p=p) for row in rows],m)
def skin(rows,a,c,m):
 solid([section(*row)[a:c+1] for row in rows],m,False)
def ring(a,c,y,z,r,m,end=None):
 rod(a,c,y,z,r,m,r if end is None else end,n=96)
# Loft the two decks independently. Dimensions in approximately intake radii.
def loft(keys,m,p=.78,panels=None):
 rows=[]
 for a,c in zip(keys,keys[1:]):
  for t in (0,.5):
   rows.append(section(*[(1-t)*u+t*v for u,v in zip(a,c)],n=64,p=p))
 rows.append(section(*keys[-1],n=64,p=p))
 solid(rows,m)
 if panels:
  for a,c,material in panels:
   solid([[(x,y*1.007,z+.008) for x,y,z in row[a:c+1]] for row in rows],material,False)
def hose(points,r,m):
 curve=b.data.curves.new('Bent tube','CURVE');curve.dimensions='3D'
 curve.bevel_depth=r;curve.bevel_resolution=4
 path=curve.splines.new('BEZIER');path.bezier_points.add(len(points)-1)
 for pt,xyz in zip(path.bezier_points,points):
  pt.co=xyz;pt.handle_left_type=pt.handle_right_type='AUTO'
 obj=link(b.data.objects.new('Manifold',curve));obj.parent=ship;curve.materials.append(m)
loft([(-1.28,.92,.4,-.78),(-.98,1.31,.6,-.77),(-.33,1.48,.69,-.74),(.7,1.43,.67,-.74),(1.6,1.18,.63,-.74),(2.34,1,.54,-.74)],iron,.54)
loft([(-2.87,.71,.24,1.04),(-2.52,1.18,.37,1),(-1.18,1.28,.7,.76),(.73,1.19,.66,.54),(2.44,1,.59,.22)],iron)
dome=[(-2.96,.28,.1,1.25),(-2.61,.91,.35,1.21),(-2.12,1.23,.57,1.11),(-1.45,1.36,.703,1.026),(-.45,1.41,.767,.964),(.36,1.38,.79,.91),(.94,1.31,.75,.83),(1.43,1.21,.67,.72),(1.83,1.08,.54,.595),(2.1,.94,.41,.459),(2.26,.78,.28,.35)]
loft(dome,sand,.86,[(11,21,glass),(10,11,iron),(21,22,iron)])
nose=[(1.95,1.04,.91,-.61),(2.75,1.05,.915,-.61),(3.36,1.05,.905,-.62),(3.79,1.046,.855,-.67),(4.16,1.04,.763,-.76),(4.45,1.028,.642,-.881),(4.66,1,.48,-1.043),(4.82,.964,.388,-1.135),(4.904,.866,.292,-1.231),(4.932,.78,.203,-1.27)]
loft(nose,red,.47)
loft([(-1.48,.78,.85,.08),(-.32,1,.92,-.016),(1.22,.92,.82,-.046),(2.32,.87,.72,-.119)],sand,.59)
# Narrow metal straps continue down the curved windscreen.
for a,c in [(15,17),(4,5),(27,28)]:
 solid([[(x,y*(.24 if a==15 else 1.014),z+.017) for x,y,z in section(*k,n=128,p=.47)[a*2+int(a==15):c*2+1-int(a==15)]] for k in nose],edge,False)
for x,w in [(2.11,.366),(2.94,.09),(3.41,.138)]:
 loft([(t,1.074,.934,-.626) for t in (x,x+w)],sand,.47)
loft([(4.59,1.04,.096,-.976),(4.86,.992,.097,-.986),(4.939,.858,.096,-.999)],sand,.54)
for s in [-1,1]:
 for z in [-.88,.45]:
  y=s*(1.34 if z<0 else .87)
  for a,c,r,t,m in [(-.61,-.35,.27,.39,iron),(-.35,.04,.39,.45,wine),(.04,.31,.45,.426,red),(.31,.56,.426,.357,wine),(.56,1.55,.357,.43,wine),(1.55,1.93,.43,.473,red),(1.93,2.25,.473,.44,wine)]:
   ring(a,c,y,z,r,m,t)
  for a,r in [(-.29,.43),(.05,.46),(.48,.408),(1.53,.45),(2.19,.468)]:
   ring(a,a+.066,y,z,r,iron);ring(a+.005,a+.024,y,z,r+.016,edge)
  ring(2.25,2.31,y,z,.431,wine);ring(2.31,2.32,y,z,.34,coal)
  ring(2.32,2.39,y,z,.12,steel,.086)
  for i in range(10):
   t=2*pi*i/10
   ring(2.32,2.35,y+.277*cos(t),z+.277*sin(t),.029,edge)
 hose([(-.41,s*1.02,.47),(-1.49,s*1.39,.47),(-1.88,s*1.39,.68),(-2.04,s*1.39,1.29),(-2.66,s*1.38,1.53)],.148,coal)
 hose([(-2.67,0,2.05),(-2.67,s*1.58,1.91),(-2.67,s*2.35,1.72),(-2.67,s*2.85,1.36)],.086,red)
 for off in (0,.42):
  hose([(-2.78+off,s*.56,1.12),(-2.78+off,s*.61,1.64),(-2.78+off,s*.28,2.08)],.089,iron)
 for i,(a,c,h,k) in enumerate([(0,.71,2.56,2.51),(.71,1.84,2.51,2.31),(1.84,2.55,2.31,2.12),(2.55,3.01,2.12,1.83)]):
  h-=.46;k-=.46
  solid([[(-2.94,s*u,v),(-2.45,s*u,v),(-2.49,s*u,v+.095),(-2.91,s*u,v+.095)] for u,v in [(a,h),(c,k)]],wine if i%2 else red)
  block(-2.68,s*c,k+.093,.55,.065,.052,steel)
 for back in [False,True]:
  x,y,z=(-2.58,3.15*s,1.00) if back else (2.31,3.15*s,-.68)
  pipe((x-.48,0,z+.41*(not back)),(x-.48,y,z),.232,iron)
  pipe((x-.84,0,z+.41*(not back)),(x-.84,y,z),.128,wine)
  if not back:
   pipe((x-.48,0,-.96),(x-.48,y,-1.55),.283,steel)
  # Flat mounting saddle and two pressure lines between nacelle and hull.
  block(x-.38,y*.58,z+.16,.91,2.0,.22,iron)
  for off in (-.68,-.08):
   pipe((x+off,0,z+.31),(x+off,y,z+.31),.075,edge,16)
  # Four barrel housings with ribbed jackets and a recessed grille.
  ring(x-1.42,x-1.25,y,z,.92,iron,1.08)
  ring(x-1.25,x+1.12,y,z,1.08,sand,1.13)
  for a,r,m in [(-1.24,1.104,edge),(-1.15,1.12,steel),(-.79,1.11,olive),(.58,1.136,olive),(.9,1.15,iron),(1,1.152,edge)]:
   ring(x+a,x+a+.068,y,z,r,m)
  for j in range(24):
   t=2*pi*j/24
   def band(start,end,r,m,arc=.235):
    solid([[(x+i,y+v*cos(t+d),z+v*sin(t+d)) for d,v in [(0,r-.04),(0,r),(arc,r),(arc,r-.04)]] for i in [start,end]],m)
   band(1.066,1.18,1.158,rim if j%3 else sand)
   band(-1.34,-1.23,1.068,steel)
   band(-.78,-.31,1.129,sand if j%5 else edge,.253)
   band(-.285,.56,1.132,sand if j%7 else edge,.255)
   band(-.325,-.282,1.137,iron,.259)
   if j%3==0:
    band(-.65,.43,1.145,edge,.035)
    for d in (-.62,.39):
     rod(d+x,d+x+.06,y+1.14*cos(t),z+1.14*sin(t),.037,steel,n=12)
   band(.65,.89,1.14,edge if j%3 else sand,.25)
   band(-1.14,-.83,1.128,edge if j%4 else steel,.251)
  # Radial armour shoes, inset service ports, fasteners and ribbed thrust cap.
  for j in range(16):
   t=2*pi*j/16
   def sector(a,b,r,depth,arc,material):
    rows=[]
    for i,rr in [(a,r),(a+.025,r+depth),(b-.025,r+depth),(b,r)]:
     points=[(x+i,y+rr*cos(t+d),z+rr*sin(t+d)) for d in np.linspace(-arc,arc,7)]
     points += [(x+i,y+(r-.04)*cos(t+d),z+(r-.04)*sin(t+d)) for d in np.linspace(arc,-arc,7)]
     rows.append(points)
    solid(rows,material)
   sector(-1.22,-.92,1.108,.066,.175,edge if j%3 else steel)
   sector(.63,.98,1.128,.074,.178,edge if j%4 else sand)
   sector(-.24,.49,1.112,.045,.171,sand if j%4 else olive)
   sector(-.18,.39,1.153,.016,.119,olive if j%4==0 else edge)
   for i in [-1.06,.806]:
    pipe((x+i,y+1.15*cos(t),z+1.15*sin(t)),(x+i,y+1.226*cos(t),z+1.226*sin(t)),.055,iron,12)
   rod(x-1.6,x-1.49,y+.69*cos(t),z+.69*sin(t),.056,edge,n=16)
   rod(x+1.17,x+1.21,y+1.069*cos(t),z+1.069*sin(t),.039,alu,n=12)
  for i in range(3):
   ring(x-1.5+.067*i,x-1.47+.067*i,y,z,.926+.042*i,edge)
  for i in (-1,1):
   a=x+i*.81
   block(a,y,z+1.18,.32,.54,.105,steel)
   block(a,y,z+1.236,.25,.461,.062,edge)
   block(a,y,z+1.276,.08,.29,.035,iron)
  for j in range(5):
   block(x-.61+.25*j,y,z+1.126,.196,.48,.065,edge if j in [1,4] else drab)
   block(x-.61+.25*j,y,z+1.163,.111,.405,.022,sand)
  ring(x+1.12,x+1.187,y,z,1.053,steel)
  ring(x+1.187,x+1.19,y,z,.98,void)
  for i in range(-4,5):
   u=i*.203
   h=sqrt(.94**2-u*u)
   block(x+1.21,y+u,z,.09,.058,h*2,coal)
   if i<=0:block(x+1.244,y,z+u,.09,h*2,.04,iron)
  ring(x-1.51,x-1.4,y,z,.85,steel)
  ring(x-1.56,x-1.51,y,z,.76,coal)
  ring(x-1.6,x-1.55,y,z,.63,wine)
  ring(x-1.62,x-1.6,y,z,.53,iron)
  ring(x-1.64,x-1.62,y,z,.31,hot)
  ring(x-1.65,x-1.64,y,z,.234,coal)
  plate([(x-1.08,y+.86*s),(x-.6,y+1.64*s),(x+.16,y+1.67*s),(x+.99,y+.92*s)],z-.1,.22,drab)
# Axial exhaust embedded in an inset stern. Angled flank armour along the cockpit.
for a,c,r,t,material in [(-2.50,-3.04,.73,.68,iron),(-3.04,-3.25,.68,.59,steel),(-3.25,-3.52,.59,.63,iron),(-3.52,-3.57,.63,.61,edge),(-3.57,-3.60,.55,.49,coal),(-3.60,-3.62,.36,.33,light)]:
 ring(a,c,0,1.07,r,material,t)
for s in [-1,1]:
 for j in range(7):
  x=-1.52+j*.404
  y=s*(1.135-.115*max(0,x))
  z=1.38-max(0,x)*.135
  plate([(x-.19,y-.192*s),(x+.165,y-.192*s),(x+.125,y+.165*s),(x-.24,y+.165*s)],z-.28,.285,edge if j in (0,5) else sand)
  pipe((x-.12,y,z+.005),(x+.09,y,z+.005),.025,steel,12)
 for j in range(5):
  block(-1.63+j*.16,s*.51,1.637,.084,.32,.115,iron)
block(-2.69,0,2.21,.74,.52,.112,red)
# Recessed spine, dorsal fairing and access hatches above the two pressure lines.
for s in (-1,1):
 hose([(-2.41,.55*s,1.52),(-1.39,.69*s,1.72),(-.21,.70*s,1.718),(.91,.67*s,1.56),(1.72,.52*s,1.23),(2.14,.36*s,.79)],.05,edge)
 hose([(-2.21,1.11*s,1.18),(-1.27,1.26*s,1.33),(.62,1.26*s,1.22),(1.52,1.13*s,.95)],.062,iron)
 for i in range(10):
  x=-1.73+.328*i
  y=s*(.914-.077*max(0,x))
  h=1.61-.112*x*x-.064*x
  block(x,y,h,.30,.40,.122,edge if i in (0,4,8) else sand)
  if i in (2,3,6,7):
   for j in range(3):
    block(x-.087+j*.087,y,h+.068,.047,.30,.038,iron)
  else:
   block(x,y,h+.067,.22,.33,.041,olive)
   block(x,y,h+.095,.158,.24,.02,sand)
 for i in range(6):
  block(-2.48, s*(.97+i*.213),2.06-.04*i,.30,.132,.107,steel)
 for a in (-1.71,1.39):
  pipe((a,1.23*s,.4),(a,2.69*s,.79 if a<0 else -.28),.18,steel,24)
  pipe((a,1.58*s,.51 if a<0 else .24),(a,1.74*s,.565 if a<0 else .165),.227,edge,24)
for x,z,w in [(-1.12,1.74,.61),(.47,1.692,.595),(1.36,1.425,.49)]:
 hose([(x,-w,z-.076),(x,0,z+.023),(x,w,z-.076)],.032,steel)
for j in range(8):
 t=pi*j/4
 rod(-3.64,-3.19,.56*cos(t),1.07+.56*sin(t),.057,steel,n=24)
for m,(verts,faces) in parts.items():
 data=b.data.meshes.new(m.name)
 # Shorten the nose beyond the front housings for the in-flight silhouette.
 data.from_pydata([(x-.54*max(0,x-3.66),y,z) for x,y,z in verts],[],faces)
 data.update()
 for poly in data.polygons:poly.use_smooth=True
 data.set_sharp_from_angle(angle=.52)
 obj=link(b.data.objects.new(m.name,data))
 obj.parent=ship;data.materials.append(m)
b.context.view_layer.update()
deps=b.context.evaluated_depsgraph_get()
print('Mesh triangles',sum(len(o.evaluated_get(deps).data.loop_triangles) for o in S.objects if o.type=='MESH'))
cam=link(b.data.objects.new('camera',b.data.cameras.new('ortho')))
S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=14
cam.location=(0,-sqrt(39.16),7.8);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-5,3,8),1160,2.4,(1,.968,.905)),((1,-7,4),195,2,(1,.978,.966)),((3,7,2),345,1.5,(1,.97,.925)),((0,-2,8),350,1.65,(1,1,1))]:
 l=link(b.data.objects.new('softbox',b.data.lights.new('key','AREA')))
 l.location=pos;l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
 l.data.energy=power;l.data.size=size;l.data.color=col
if os.getenv('BLEND_OUT'):
 root.rotation_euler.z=-2*pi*37/64
 S.render.filepath='//Streuner.png'
 b.ops.wm.save_as_mainfile(filepath=os.environ['BLEND_OUT'],compress=True)
for i in list(map(int,args[1:])) or range(128):
 root.rotation_euler.z=-2*pi*i/128
 S.render.filepath=os.path.join(os.path.abspath(args[0]),'%03d.png'%i)
 b.ops.render.render(write_still=True)
