"""Steel parts of the station console, star chart and ore exchange (Blender Cycles, CPU), seen from straight above.
python3 art/konsole.py [part ...]     pictures assets/konsole/<part>.webp, 200 px per unit"""
import bpy as b,os,sys,random
from math import pi,cos,sin
from mathutils import Vector
from PIL import Image,ImageFilter,ImageChops
root=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');OUT=os.getenv('OUT',root+'/assets/konsole');os.makedirs(OUT,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True);S=b.context.scene;R=S.render
R.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=int(os.getenv('SAMPLES',72));S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.max_bounces=5
R.film_transparent=True;R.image_settings.file_format='PNG';R.image_settings.color_mode='RGBA';S.view_settings.view_transform='AgX';S.view_settings.look='AgX - High Contrast';S.view_settings.exposure=.15
def link(o):S.collection.objects.link(o);return o
# hall light: a bright strip up left, a cool one low right, darkness elsewhere
W=S.world=b.data.worlds.new('w');W.use_nodes=True;T=W.node_tree;N=T.nodes.new;bg=T.nodes['Background'];tc=N('ShaderNodeTexCoord')
def strip(d,lo,hi,col):
 v=N('ShaderNodeVectorMath');v.operation='DOT_PRODUCT';v.inputs[1].default_value=Vector(d).normalized();T.links.new(tc.outputs['Generated'],v.inputs[0]);r=N('ShaderNodeValToRGB');T.links.new(v.outputs['Value'],r.inputs[0])
 e=r.color_ramp.elements;e[0].position=lo;e[0].color=(0,0,0,1);e[1].position=hi;e[1].color=(*col,1);return r.outputs[0]
def plus(a,c):
 m=N('ShaderNodeMix');m.data_type='RGBA';m.blend_type='ADD';m.inputs[0].default_value=1;T.links.new(a,m.inputs[6]);T.links.new(c,m.inputs[7]);return m.outputs[2]
base=N('ShaderNodeRGB');base.outputs[0].default_value=(.045,.052,.060,1)
T.links.new(plus(plus(base.outputs[0],strip((-.55,.62,.56),.80,.97,(3.4,3.5,3.6))),strip((.7,-.45,.5),.86,.99,(.55,.75,1.0))),bg.inputs['Color'])
for d,p,c,a in [((-.6,.75,1.15),3.0,(1,.97,.92),.10),((.8,-.4,.7),.5,(.7,.85,1),.4)]:
 l=link(b.data.objects.new('l',b.data.lights.new('l','SUN')));l.data.energy=p;l.data.color=c;l.data.angle=a;l.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
cam=link(b.data.objects.new('cam',b.data.cameras.new('c')));S.camera=cam;cam.data.type='ORTHO'
def metal(name,dark,light,wear,rough=.38,metallic=.85,brush=None,stripe=None,scale=1):
 """Used steel: brushed, blotched, bare bright edges, dirt in the corners."""
 m=b.data.materials.new(name);m.use_nodes=True;T=m.node_tree;N=T.nodes.new;L=T.links.new;p=T.nodes['Principled BSDF'];at=N('ShaderNodeTexCoord').outputs['Object']
 def noise(s,stretch=(1,1,1),detail=8,rough_=.62,dist=0):
  q=N('ShaderNodeMapping');q.inputs['Scale'].default_value=stretch;L(at,q.inputs[0]);n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s*scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough_;n.inputs['Distortion'].default_value=dist;L(q.outputs[0],n.inputs['Vector']);return n.outputs[0]
 def ramp(v,*st):
  r=N('ShaderNodeValToRGB');L(v,r.inputs[0]);E=r.color_ramp.elements;E[0].position,E[0].color=st[0][0],(*st[0][1],1);E[1].position,E[1].color=st[-1][0],(*st[-1][1],1)
  for t,c in st[1:-1]:E.new(t).color=(*c,1)
  return r.outputs[0]
 def mix(f,a,c,mode='MIX'):
  x=N('ShaderNodeMix');x.data_type='RGBA';x.blend_type=mode
  for v,i in ((f,0),(a,6),(c,7)):
   if isinstance(v,(int,float)):x.inputs[i].default_value=v
   elif isinstance(v,tuple):x.inputs[i].default_value=(*v,1)
   else:L(v,x.inputs[i])
  return x.outputs[2]
 blot=noise(1.7,detail=10);fine=noise(13,detail=9,rough_=.7);line=noise(5,brush or (1.2,34,1),4,.6);col=ramp(blot,(.30,dark),(.52,tuple((x+y)/2 for x,y in zip(dark,light))),(.70,light))
 if stripe:
  w=N('ShaderNodeTexWave');w.bands_direction='DIAGONAL';w.inputs['Scale'].default_value=stripe;L(at,w.inputs['Vector']);col=mix(ramp(w.outputs[0],(.49,(0,0,0)),(.51,(1,1,1))),(.018,.018,.018),(.78,.40,.022));col=mix(ramp(fine,(.50,(0,0,0)),(.60,(.8,.8,.8))),col,(.10,.095,.09))
 col=mix(.55,col,ramp(line,(.25,(.45,.45,.45)),(.75,(1,1,1))),'MULTIPLY')
 bev=N('ShaderNodeBevel');bev.samples=6;bev.inputs['Radius'].default_value=.028;geo=N('ShaderNodeNewGeometry');dot=N('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';L(bev.outputs[0],dot.inputs[0]);L(geo.outputs['True Normal'],dot.inputs[1])
 edge=mix(1,ramp(dot.outputs['Value'],(.86,(1,1,1)),(.995,(0,0,0))),ramp(fine,(.38,(.1,.1,.1)),(.56,(1,1,1))),'MULTIPLY');col=mix(edge,col,wear)
 ao=N('ShaderNodeAmbientOcclusion');ao.samples=6;ao.inputs['Distance'].default_value=.22;col=mix(ramp(ao.outputs['AO'],(.40,(.95,.95,.95)),(.98,(0,0,0))),col,(.016,.013,.011));L(col,p.inputs['Base Color'])
 p.inputs['Metallic'].default_value=metallic;L(ramp(mix(.5,line,blot),(.3,(rough*.72,)*3),(.72,(min(1,rough*1.7),)*3)),p.inputs['Roughness'])
 u=N('ShaderNodeBump');u.inputs['Strength'].default_value=.22;u.inputs['Distance'].default_value=.02;L(fine,u.inputs['Height']);u2=N('ShaderNodeBump');u2.inputs['Strength'].default_value=.16;u2.inputs['Distance'].default_value=.02;L(line,u2.inputs['Height']);L(u.outputs[0],u2.inputs['Normal']);L(u2.outputs[0],p.inputs['Normal']);return m
def light(name,c,k):
 m=b.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*[x*.4 for x in c],1);p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=k;p.inputs['Roughness'].default_value=.2;return m
def glass(name,c,rough=.09):
 m=b.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Coat Weight'].default_value=.6;return m
STEEL=metal('steel',(.10,.112,.125),(.27,.29,.31),(.72,.74,.76));PALE=metal('pale',(.30,.32,.34),(.56,.59,.62),(.9,.92,.94),.27);DARK=metal('dark',(.026,.030,.035),(.085,.095,.108),(.42,.44,.46),.42);IRON=metal('iron',(.012,.013,.015),(.04,.044,.05),(.26,.27,.28),.5)
RUBBER=metal('rubber',(.014,.014,.015),(.035,.036,.038),(.10,.10,.10),.46,.1);BRASS=metal('brass',(.26,.13,.035),(.62,.36,.10),(.95,.74,.38),.3);HAZARD=metal('hazard',(.1,.1,.1),(.2,.2,.2),(.45,.42,.36),.5,.25,stripe=2.4);BLACK=glass('black',(.004,.006,.008))
AMBER=light('amber',(1,.20,.0),1.15);CYAN=light('cyan',(.0,.38,1),1.25);RED=light('red',(1,.012,.004),.42);WHITE=light('white',(.04,.52,1),1.3)
# geometry kit: z is towards the viewer, y up
def mesh(v,f,m,bevel=.02,seg=3,smooth=True):
 d=b.data.meshes.new('m');d.from_pydata(v,[],f);d.materials.append(m);d.update();o=link(b.data.objects.new('m',d))
 if bevel:
  q=o.modifiers.new('b','BEVEL');q.width=bevel;q.segments=seg;q.limit_method='ANGLE';q.angle_limit=.6
 if smooth:
  for p in d.polygons:p.use_smooth=True
  o.modifiers.new('w','WEIGHTED_NORMAL').keep_sharp=True
 return o
def slab(pts,z0,z1,m,bevel=.02,taper=0):
 """Plate with a free outline (counter clockwise); taper pulls the top inwards."""
 n=len(pts);c=Vector((sum(p[0] for p in pts)/n,sum(p[1] for p in pts)/n));top=[]
 for i,p in enumerate(pts):
  a,q,e=Vector(pts[i-1]),Vector(p),Vector(pts[(i+1)%n]);u,v=(q-a).normalized(),(e-q).normalized();nn=Vector((-u.y-v.y,u.x+v.x));k=nn.length;nn=nn/k if k>1e-6 else Vector((-u.y,u.x));top.append(q+nn*taper/max(.35,k/2))
 return mesh([(*p,z0) for p in pts]+[(*p,z1) for p in top],[list(range(n))[::-1],list(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,bevel)
def box(x,y,w,h,z0,z1,m,bevel=.02,cut=0,taper=0):
 """Rectangle from the corner x,y; cut chamfers its corners."""
 c=cut;p=[(x+c,y),(x+w-c,y),(x+w,y+c),(x+w,y+h-c),(x+w-c,y+h),(x+c,y+h),(x,y+h-c),(x,y+c)] if c else [(x,y),(x+w,y),(x+w,y+h),(x,y+h)];return slab(p,z0,z1,m,bevel,taper)
def frame(x,y,w,h,t,z0,z1,m,bevel=.018,cut=0):
 """Rectangular ring of width t."""
 def o(x,y,w,h,c):return [(x+c,y),(x+w-c,y),(x+w,y+c),(x+w,y+h-c),(x+w-c,y+h),(x+c,y+h),(x,y+h-c),(x,y+c)]
 A=o(x,y,w,h,max(cut,.001));B=o(x+t,y+t,w-2*t,h-2*t,max(cut*.72,.001));v=[(*p,z) for z in (z0,z1) for q in (A,B) for p in q];f=[]
 for i in range(8):
  j=(i+1)%8;f+=[(16+i,16+j,24+j,24+i),(i,j,16+j,16+i),(8+j,8+i,24+i,24+j)]
 return mesh(v,f,m,bevel)
def disc(x,y,prof,m,n=64,bevel=0):
 """Lathe about z: list of (radius,z)."""
 k=len(prof);v=[(x+r*cos(a*2*pi/n),y+r*sin(a*2*pi/n),z) for r,z in prof for a in range(n)];f=[(i*n+a,i*n+(a+1)%n,(i+1)*n+(a+1)%n,(i+1)*n+a) for i in range(k-1) for a in range(n)]
 if prof[-1][0]>1e-4:f.append([(k-1)*n+a for a in range(n)])
 o=mesh(v,f,m,0,smooth=False)
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 o.data.set_sharp_from_angle(angle=.7);return o
def pipe(pts,r,m,bend=.25,ribs=None,res=10):
 """Tube along points with round bends; ribs makes a corrugated hose."""
 P=[Vector(p) for p in pts];path=[P[0]]
 for i in range(1,len(P)-1):
  a,q,e=P[i-1],P[i],P[i+1];d=min(bend,(q-a).length*.49,(e-q).length*.49);s,t=q+(a-q).normalized()*d,q+(e-q).normalized()*d
  for j in range(res+1):
   u=j/res;path.append(s*(1-u)**2+q*2*u*(1-u)+t*u*u)
 path.append(P[-1]);cu=b.data.curves.new('p','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=6;sp=cu.splines.new('POLY');sp.points.add(len(path)-1)
 for q,p in zip(sp.points,path):q.co=(*p,1)
 cu.materials.append(m);sp.use_smooth=True;link(b.data.objects.new('p',cu))
 if ribs:
  run=0;nxt=0
  for a,c in zip(path,path[1:]):
   l=(c-a).length
   while nxt<=run+l:
    b.ops.mesh.primitive_torus_add(location=a+(c-a)*((nxt-run)/l),major_radius=r,minor_radius=ribs*.36,major_segments=28,minor_segments=8,rotation=(c-a).to_track_quat('Z','Y').to_euler());o=b.context.object;o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    nxt+=ribs
   run+=l
def bolt(x,y,z,r=.045,m=PALE,turn=.3):
 disc(x,y,[(r*1.45,z),(r*1.45,z+r*.35),(r*1.3,z+r*.45)],DARK,24);slab([(x+r*cos(turn+i*pi/3),y+r*sin(turn+i*pi/3)) for i in range(6)],z+r*.3,z+r*1.2,m,r*.14)
def clamp(x,y,w,z,m=STEEL,along='x',t=.13):
 """Bracket across a pipe bundle, bolted at both ends."""
 if along=='x':box(x-t/2,y-w/2,t,w,0,z,m,.025);bolt(x,y-w/2+.055,z,.026);bolt(x,y+w/2-.055,z,.026)
 else:box(x-w/2,y-t/2,w,t,0,z,m,.025);bolt(x-w/2+.055,y,z,.026);bolt(x+w/2-.055,y,z,.026)
def lamp(x,y,w,h,z,m,case=DARK):
 frame(x-w/2-.035,y-h/2-.035,w+.07,h+.07,.035,0,z+.05,case,.01);box(x-w/2,y-h/2,w,h,z-.06,z+.022,m,.015)
def clear():
 for o in [o for o in S.objects if o.type in ('MESH','CURVE')]:b.data.objects.remove(o)
def shot(name,w,h,x=0,y=0,px=200):
 """Picture of the area from x,y (bottom left), w by h."""
 R.resolution_x,R.resolution_y=round(w*px),round(h*px);cam.data.ortho_scale=max(w,h);cam.location=(x+w/2,y+h/2,12);R.filepath='/tmp/konsole-%s.png'%name;b.ops.render.render(write_still=True);im=Image.open(R.filepath).convert('RGBA')
 # second pass with the hall dark: only the lamps and what they light up, laid over as a halo
 suns=[o for o in S.objects if o.type=='LIGHT'];n=S.cycles.samples
 for o in suns:o.hide_render=True
 bg.inputs['Strength'].default_value=0;S.cycles.samples=24;R.filepath='/tmp/konsole-%s-licht.png'%name;b.ops.render.render(write_still=True)
 for o in suns:o.hide_render=False
 bg.inputs['Strength'].default_value=1;S.cycles.samples=n;g=Image.new('RGB',im.size);q=Image.open(R.filepath).convert('RGBA');g.paste(q,mask=q.split()[3]);c=im.convert('RGB')
 for r,k in ((3,.75),(11,1.5)):c=ImageChops.screen(c,g.filter(ImageFilter.GaussianBlur(r)).point(lambda x:min(255,int(x*k))))
 c.putalpha(im.split()[3]);return c
def keep(im,name,q=88):im.save('%s/%s.webp'%(OUT,name),quality=q,method=6);print(name,im.size,flush=True)
def rahmen():
 """Window frame: 8 pictures, corners 1.5 square, edges 1.8 long and repeating, .46 thick."""
 C,P=1.5,1.8;w=h=2*C+P;t=.46
 frame(0,0,w,h,t,0,.10,DARK,.03,.32);frame(.035,.035,w-.07,h-.07,.075,.05,.25,PALE,.025,.30);frame(t-.085,t-.085,w-2*t+.17,h-2*t+.17,.07,.05,.22,STEEL,.02,.13)
 a,c=.17,.29 # two pipes all round, broken off at the corner blocks
 for q,r,m in ((a+.005,.052,BRASS),(c+.01,.062,STEEL)):
  for p in ([(.6,h-q,.16),(w-.6,h-q,.16)],[(.6,q,.16),(w-.6,q,.16)],[(q,.6,.16),(q,h-.6,.16)],[(w-q,.6,.16),(w-q,h-.6,.16)]):pipe(p,r,m)
 for e in (C+.12,C+P+.12,C+P*.5+.12):
  for y in (.235,h-.235):clamp(e if e<w-C-.01 or 1 else e,y,.30,.27)
  for x in (.235,w-.235):clamp(x,e,.30,.27,along='y')
 for y in (.235,h-.235):lamp(C+P*.75,y,.30,.085,.24,AMBER)
 for x in (.235,w-.235):lamp(x,C+P*.75,.085,.30,.24,CYAN)
 for fx in (0,1):
  for fy in (0,1):
   X=lambda x:w-x if fx else x
   Y=lambda y:h-y if fy else y
   order=lambda p:[(X(x),Y(y)) for x,y in p][::-1 if fx!=fy else 1]
   slab(order([(.05,.36),(.36,.05),(1.22,.05),(1.06,.44),(.66,.52),(.52,.66),(.44,1.06),(.05,1.22)]),.05,.30,STEEL,.035,.035)
   slab(order([(.20,.47),(.47,.20),(.86,.20),(.74,.37),(.56,.42),(.42,.56),(.37,.74),(.20,.86)]),.28,.37,DARK,.02,.03)
   pipe([(X(.98),Y(.30),.34),(X(.62),Y(.34),.44),(X(.34),Y(.62),.44),(X(.30),Y(.98),.34)],.066,RUBBER,.3,.05)
   for q in ((1.0,.30,0),(.30,1.0,1)):box(X(q[0])-.075,Y(q[1])-.095,.15,.19,.2,.43,PALE,.03) if not q[2] else box(X(q[0])-.095,Y(q[1])-.075,.19,.15,.2,.43,PALE,.03)
   for q in ((.28,.28),(1.10,.14),(.14,1.10)):bolt(X(q[0]),Y(q[1]),.30 if q[0]!=.28 else .35,.04)
 im=shot('rahmen',w,h);k=200;c,p,s=round(C*k),round(P*k),round(w*k)
 for n,q in dict(lo=(0,0,c,c),ro=(s-c,0,s,c),lu=(0,s-c,c,s),ru=(s-c,s-c,s,s),o=(c,0,c+p,100),u=(c,s-100,c+p,s),l=(0,c,100,c+p),r=(s-100,c,s,c+p)).items():keep(im.crop(q),'rahmen-'+n)
def boden():
 """Inner floor: riveted plates, repeats every 2.4."""
 r=random.Random(4)
 for ox in (-2.4,0,2.4):
  for oy in (-2.4,0,2.4):
   for x,y,w,h,z in ((0,0,1.5,1.0,.05),(1.5,0,.9,1.6,.07),(0,1.0,.8,1.4,.06),(.8,1.0,.7,1.4,.045),(1.5,1.6,.9,.8,.055)):
    box(ox+x+.012,oy+y+.012,w-.024,h-.024,0,z,DARK if (x+y)%1.6 else IRON,.012)
    for bx in (x+.09,x+w-.09):
     for by in (y+.09,y+h-.09):disc(ox+bx,oy+by,[(.026,z),(.024,z+.012),(.012,z+.018)],STEEL,16)
   for i in range(5):box(ox+1.66,oy+.34+i*.17,.58,.075,.05,.075,BLACK,.02)
 im=shot('boden',2.4+.3,2.4+.3,0,0);n,e=480,60;w=im.crop((0,0,n,n)) # cross-fade the far strip so that the dirt meets
 for ax in (0,1):
  src=im.crop((n,0,n+e,n)) if ax==0 else im.crop((0,e,n,2*e)) if 0 else im.crop((0,0,n,e))
  if ax==0:
   m=Image.linear_gradient('L').rotate(90).resize((e,n)).transpose(Image.FLIP_LEFT_RIGHT);w.paste(Image.composite(src,w.crop((0,0,e,n)),m),(0,0))
 keep(w.convert('RGB'),'boden',82)
def kammer():
 """Ore chamber 2.0 x 2.5: lit port on top, dark readout, slot for the key. Pipes run on into the neighbour."""
 w,h=2.0,2.5;cx,cy,r=1.0,1.60,.70
 for y,q,m in ((1.60,.085,STEEL),(1.40,.05,BRASS),(1.80,.05,RUBBER)):pipe([(-.3,y,.10),(.25,y,.10)],q,m);pipe([(1.75,y,.10),(2.3,y,.10)],q,m)
 for x in (.03,1.97):box(x-.055,1.28,.11,.64,0,.24,PALE,.025)
 X=[(.10,.20),(.22,.05),(1.78,.05),(1.90,.20),(1.90,2.22),(1.68,2.45),(.32,2.45),(.10,2.22)];o=slab(X,0,.24,STEEL,.03,.03)
 cut=disc(cx,cy,[(.0001,-1),(r,-1),(r,1),(.0001,1)],DARK,96);o.modifiers.new('c','BOOLEAN').object=cut;o.modifiers.move(2,0);cut.hide_render=True;cut.hide_set(True)
 disc(cx,cy,[(r+.09,.22),(r+.09,.31),(r+.06,.34),(r+.01,.34),(r-.02,.30),(r-.03,.10),(r-.05,.10),(r-.06,-.30)],PALE,96)
 disc(cx,cy,[(r,-.34),(r*.75,-.40),(r*.72,-.36),(r*.55,-.36),(r*.52,-.40),(.12,-.42),(.0,-.42)],IRON,72);disc(cx,cy,[(r*.80,-.34),(r*.80,-.30),(r*.76,-.30),(r*.76,-.34)],STEEL,72)
 for i in range(8):a=i*pi/4+pi/8;bolt(cx+(r+.05)*cos(a),cy+(r+.05)*sin(a),.33,.026,STEEL,a)
 for i in range(4):
  a=i*pi/2+pi/4;q=[(cx+(r-.13)*cos(a+s*.10),cy+(r-.13)*sin(a+s*.10)) for s in (-1,1)]+[(cx+(r+.0)*cos(a+s*.08),cy+(r+.0)*sin(a+s*.08)) for s in (1,-1)];slab(q[::-1] if 0 else [q[0],q[3],q[2],q[1]],-.2,.14,DARK,.015)
 frame(.20,.50,1.60,.36,.045,.2,.29,DARK,.014,.05);box(.23,.53,1.54,.30,.2,.246,BLACK,.0)
 frame(.20,.12,1.60,.35,.03,.2,.27,DARK,.012,.03);box(.22,.14,1.56,.31,.2,.243,IRON,0)
 for x in (.24,1.76):bolt(x,2.20,.24,.036)
 lamp(1.0,2.395,.34,.05,.24,WHITE);keep(shot('kammer',w,h),'kammer')
def taste():
 """Key 1.6 x .46 (stretches between .3 wide ends), and the big one with hazard ends 4 x .74."""
 box(0.02,.02,1.56,.42,0,.05,IRON,.012,.05);box(.05,.05,1.50,.36,.03,.17,STEEL,.03,.05,.03);box(.11,.105,1.38,.25,.15,.185,DARK,.012,.03)
 for x in (.045,1.555):box(x-.02,.13,.04,.20,.0,.19,AMBER,.01)
 im=shot('taste',1.6,.46);keep(im,'taste');clear()
 w,h=4.0,.74;box(.02,.02,w-.04,h-.04,0,.10,DARK,.03,.12);box(.06,.06,.50,h-.12,.05,.17,HAZARD,.02,.09);box(w-.56,.06,.50,h-.12,.05,.17,HAZARD,.02,.09)
 box(.60,.06,w-1.2,h-.12,.05,.24,STEEL,.035,.05,.03);frame(.68,.12,w-1.36,h-.24,.03,.2,.27,BRASS,.01,.05);box(.71,.15,w-1.42,h-.30,.2,.25,DARK,.012,.04)
 for x in (.18,w-.18):
  for y in (.17,h-.17):bolt(x,y,.17,.034)
 for x in (.46,w-.46):box(x-.035,.16,.07,h-.32,.10,.20,AMBER,.012)
 keep(shot('hebel',w,h),'hebel')
def bucht():
 """Way into the hangar 2.4 x .92: lit bay for the part, plate for the name, signal lamp."""
 w,h=2.4,.92;box(.02,.02,w-.04,h-.04,0,.06,IRON,.015,.10);slab([(.95,.05),(2.24,.05),(2.35,.16),(2.35,.76),(2.24,.87),(.95,.87),(.87,.79),(.87,.13)],.03,.20,STEEL,.03,.03)
 frame(.05,.05,.84,.82,.07,.03,.24,PALE,.022,.10);box(.10,.10,.74,.72,-.2,-.12,IRON,0);[box(.12,.16+i*.105,.70,.03,-.12,-.09,DARK,.008) for i in range(7)]
 box(1.02,.24,1.18,.44,.19,.215,DARK,.012,.04);lamp(1.61,.785,.62,.04,.20,CYAN);[bolt(x,y,.20,.026) for x,y in ((1.0,.13),(2.25,.17),(2.25,.75),(1.0,.79))]
 pipe([(1.12,.135,.2),(2.12,.135,.2)],.028,BRASS);[box(x-.03,.085,.06,.1,.15,.26,PALE,.01) for x in (1.14,1.62,2.10)]
 keep(shot('bucht',w,h),'bucht')
def schild():
 """Name plate 4.2 x .8 for the top edge, close key .62 square."""
 w,h=4.2,.80
 for y,m in ((.24,RUBBER),(.40,BRASS),(.56,RUBBER)):pipe([(0,y,.08),(w,y,.08)],.055,m,ribs=.045 if m is RUBBER else None)
 slab([(.30,.40),(.62,.03),(w-.62,.03),(w-.30,.40),(w-.55,.77),(.55,.77)],.03,.30,STEEL,.04,.04);slab([(.60,.40),(.80,.15),(w-.80,.15),(w-.60,.40),(w-.76,.65),(.76,.65)],.28,.33,BLACK,.01)
 for x in (.10,w-.10):box(x-.07,.08,.14,.64,0,.24,PALE,.03)
 for x in (.52,w-.52):lamp(x,.40,.05,.20,.30,AMBER)
 for x in (.74,w-.74):
  for y in (.085,.715):bolt(x,y,.28,.024)
 keep(shot('schild',w,h),'schild');clear()
 box(.02,.02,.58,.58,0,.12,DARK,.03,.12);frame(.05,.05,.52,.52,.06,.05,.22,PALE,.02,.10);box(.12,.12,.38,.38,.05,.17,RED,.04,.05,.02);keep(shot('zu',.62,.62),'zu')
def rohr():
 """Gauge tube 4.8 x .5 with an empty dark middle for the filling."""
 w,h=4.8,.50;box(.05,.06,w-.1,.38,0,.05,IRON,.01,.06);box(.30,.12,w-.6,.26,.04,.06,BLACK,0)
 for x,d in ((.0,1),(w,-1)):box(min(x,x+d*.30),.03,.30,.44,0,.27,STEEL,.03,.06);box(min(x+d*.27,x+d*.36),.07,.09,.36,0,.24,PALE,.02);bolt(x+d*.14,.25,.27,.04)
 frame(.30,.075,w-.6,.35,.04,.04,.14,STEEL,.012)
 for i in range(1,8):box(.36+i*(w-.72)/8-.012,.10,.024,.30,.05,.155,PALE,.006)
 keep(shot('rohr',w,h),'rohr')
def halle(kind):
 """Machine hall behind laboratory and workshop: z towards the viewer, seen in perspective, deep and out of focus."""
 r=random.Random(kind);hot=kind=='raffinerie';glow=AMBER if hot else CYAN;other=CYAN if hot else AMBER
 lava=light('lava',(1,.13,.004) if hot else (.0,.20,1),.85 if hot else 1.1);suns=[o for o in S.objects if o.type=='LIGHT']
 for o in suns:o.hide_render=True
 bg.inputs['Strength'].default_value=.42
 for ix in range(-7,8): # back wall
  for iy in range(-3,5):
   z=r.choice((-6,-6,-5.8,-5.6));box(ix*1.2+.02,iy*1.2+.02,1.16,1.16,z-.3,z,r.choice((DARK,IRON,DARK,STEEL)),.03,.08)
   if r.random()<.4:[box(ix*1.2+.2,iy*1.2+.2+k*.13,.8,.06,z,z+.05,IRON,.01) for k in range(6)]
   if r.random()<.13:box(ix*1.2+.3,iy*1.2+.55,.6,.09,z,z+.05,r.choice((glow,other)),.01)
 for x in (-6.4,-4.7,4.7,6.4): # upright tanks with hoops and hoses
  tank=r.uniform(.55,.72);z=-3.6;pipe([(x,-4,z),(x,3.2,z)],tank,r.choice((STEEL,DARK)))
  for y in (-2.6,-1.4,-.2,1.0,2.2):pipe([(x-tank*1.12*cos(a*pi/10),y,z+tank*1.12*sin(a*pi/10)) for a in range(11)],.06,PALE,.05);[bolt(x+q*tank*.6,y,z+tank*.92,.05) for q in (-1,1)]
  box(x-.10,-1.2,.2,1.6,z+tank*.7,z+tank*1.03,glow,.03)
 for y,z,q,m in ((2.7,-3.0,.22,STEEL),(3.1,-3.6,.14,BRASS),(2.25,-3.4,.10,RUBBER),(-2.3,-3.2,.18,DARK),(-2.7,-2.8,.26,STEEL)):
  pipe([(-9,y,z),(9,y,z)],q,m,ribs=.12 if m is RUBBER else None)
  for x in range(-8,9,2):box(x-.12,y-q*1.35,.24,q*2.7,z-q,z+q*1.15,PALE if m is STEEL else IRON,.03)
 for i in range(9):x=r.uniform(-7,7);pipe([(x,4,-4.4),(x,r.uniform(.6,2),-4.4),(x+r.choice((-1,1))*r.uniform(.6,1.6),r.uniform(-.4,.5),-4.2),(x+r.choice((-1,1))*r.uniform(.4,1),-4,-4.2)],r.uniform(.05,.11),r.choice((RUBBER,BRASS,STEEL)),.5)
 # centre piece: smelter or forming ring
 n=72;disc(0,.15,[(2.35,-5.2),(2.35,-4.3),(2.2,-4.1),(1.86,-4.1),(1.78,-4.3),(1.74,-5.0)],STEEL,n);disc(0,.15,[(1.76,-5.0),(1.2,-4.95),(.0,-4.9)],lava,n);disc(0,.15,[(1.80,-4.02),(1.80,-3.86),(1.62,-3.80),(1.52,-3.86),(1.50,-4.1)],BRASS if hot else PALE,n)
 for i in range(16):
  a=i*pi/8;bolt(2.03*cos(a),.15+2.03*sin(a),-4.1,.07);c,q=cos(a+.2),sin(a+.2)
  if i%4==0:slab([(2.5*c-.16*q,.15+2.5*q+.16*c),(1.45*c-.08*q,.15+1.45*q+.08*c),(1.45*c+.08*q,.15+1.45*q-.08*c),(2.5*c+.16*q,.15+2.5*q-.16*c)],-4.1,-3.7,HAZARD if i%4==0 else DARK,.03)
 if hot:
  for k in range(26):a=r.uniform(0,6.3);q=r.uniform(0,1.5);x,y=q*cos(a),.15+q*sin(a);w=r.uniform(.12,.42);slab([(x+w*cos(e*pi/3+a)*r.uniform(.6,1.1),y+w*sin(e*pi/3+a)*r.uniform(.6,1.1)) for e in range(6)],-4.94,-4.84,IRON,.02)
 else:
  for i in range(3): # manipulators reaching into the ring
   a=i*2*pi/3+.5;p=[(3.1*cos(a),.15+3.1*sin(a),-3.4),(2.3*cos(a+.35),.15+2.3*sin(a+.35),-2.9),(1.1*cos(a+.1),.15+1.1*sin(a+.1),-3.2),(.55*cos(a),.15+.55*sin(a),-3.9)]
   for (u,v),q in zip(zip(p,p[1:]),(.22,.16,.09)):pipe([u,v],q,PALE if q>.2 else STEEL);disc(v[0],v[1],[(q*1.6,v[2]-q),(q*1.6,v[2]+q*1.1),(q*1.1,v[2]+q*1.4)],HAZARD if q>.1 else DARK,30)
 pipe([(-9,-2.0,-1.5),(9,-2.0,-1.5)],.05,PALE);pipe([(-9,-2.45,-1.5),(9,-2.45,-1.5)],.04,PALE);[pipe([(x,-3.6,-1.5),(x,-2.0,-1.5)],.05,PALE) for x in (-7,-4.6,-2.3,0,2.3,4.6,7)];box(-9,-3.7,18,.35,-3,-1.3,DARK,.03);[box(-9+i*.62,-3.33,.3,.1,-1.34,-1.28,HAZARD,.005) for i in range(30)]
 b.ops.mesh.primitive_plane_add(size=40,location=(0,0,-7));b.context.object.data.materials.append(IRON);col=(1,.42,.12) if hot else (.25,.6,1)
 def area(p,at,power,size,c):
  l=link(b.data.objects.new('hl',b.data.lights.new('hl','AREA')));l.location=p;l.rotation_euler=(Vector(at)-Vector(p)).to_track_quat('-Z','Y').to_euler();l.data.energy=power;l.data.size=size;l.data.color=c
 area((0,.1,-3.4),(0,.1,-9),14,2.2,col);area((0,.15,-4.6),(0,.15,5),420,2.6,col);area((-5,6,2),(-1,0,-5),1500,1.6,(.78,.88,1));area((7,3,0),(2,0,-5),900,1.2,(1,.75,.5) if not hot else (.45,.7,1));area((0,-5,-1),(0,0,-5),70,3,col)
 cam.data.type='PERSP';cam.data.lens=34;cam.location=(0,.1,5.4);cam.rotation_euler=(0,0,0);cam.data.dof.use_dof=True;cam.data.dof.focus_distance=9.6;cam.data.dof.aperture_fstop=.25
 k=float(os.getenv('KLEIN',1));R.resolution_x,R.resolution_y=round(1196*k),round(840*k);R.filepath='/tmp/halle.png';b.ops.render.render(write_still=True);im=Image.open(R.filepath).convert('RGB')
 g=im.point(lambda x:max(0,x-120)*2);
 for q,e in ((8,.5),(40,.75)):im=ImageChops.screen(im,g.filter(ImageFilter.GaussianBlur(q*k)).point(lambda x:int(x*e)))
 keep(im,'halle-'+kind,82)
 for o in [o for o in S.objects if o.name.startswith('hl')]:b.data.objects.remove(o)
 for o in suns:o.hide_render=False
 cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.dof.use_dof=False;bg.inputs['Strength'].default_value=1
def zelle():
 """Steel surround for the pictures of the laboratory, 9 slices, corners .3."""
 w=1.6;frame(.01,.01,w-.02,w-.02,.10,0,.14,STEEL,.022,.13);frame(.085,.085,w-.17,w-.17,.035,.0,.09,DARK,.01,.10)
 for x in (.12,w-.12):
  for y in (.12,w-.12):box(x-.10,y-.10,.2,.2,.04,.20,PALE,.022,.05);bolt(x,y,.20,.034)
 for p in (.8,):lamp(p,.055,.26,.035,.14,AMBER);lamp(p,w-.055,.26,.035,.14,CYAN)
 keep(shot('zelle',w,w),'zelle')
def bay():
 """Work bay 1.5 x 2.2 for the parts to be refined: clamps, pit, gauge slot, readout."""
 w,h=1.5,2.2;box(.02,.02,w-.04,h-.04,0,.05,IRON,.02,.14);frame(.03,.03,w-.06,h-.06,.09,0,.20,STEEL,.028,.14);frame(.14,.72,1.22,1.34,.05,.0,.13,DARK,.015,.14)
 [box(.22,.84+i*.19,1.06,.07,-.22,-.16,DARK,.012) for i in range(6)]
 for x,d in ((.12,1),(1.38,-1)):
  for y in (1.02,1.72):box(min(x,x+d*.26),y-.08,.26,.16,.05,.24,HAZARD,.025);box(min(x+d*.22,x+d*.34),y-.05,.12,.10,.08,.20,PALE,.02);bolt(x+d*.08,y,.24,.03)
 box(.14,.44,1.22,.22,.02,.07,BLACK,0);frame(.11,.41,1.28,.28,.035,.0,.13,PALE,.012,.04);[box(.14+i*1.22/10-.006,.44,.012,.22,.06,.10,DARK,.003) for i in range(1,10)]
 slab([(.16,.12),(1.34,.12),(1.40,.20),(1.40,.36),(.10,.36),(.10,.20)],.02,.15,DARK,.02,.02);lamp(.75,2.10,.42,.045,.20,CYAN);pipe([(.10,.05,.12),(1.4,.05,.12)],.03,BRASS)
 for x in (.16,1.34):bolt(x,2.06,.20,.032)
 keep(shot('bay',w,h),'bay')
parts=dict(rahmen=rahmen,boden=boden,kammer=kammer,taste=taste,bucht=bucht,schild=schild,rohr=rohr,zelle=zelle,bay=bay,raffinerie=lambda:halle('raffinerie'),veredeln=lambda:halle('veredeln'))
for n in sys.argv[1:] or parts:clear();parts[n]()
