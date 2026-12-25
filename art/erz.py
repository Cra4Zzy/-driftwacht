"""Raw ores as real minerals: dark matrix rock with cloudy, fractured crystal (Blender Cycles, CPU).
python3 art/erz.py bilder [kind ...]     shop pictures assets/module/erz-<n>.webp
python3 art/erz.py hoehle [kind ...]     the ore in its cave, assets/module/hoehle-<n>.webp, for laboratory and chambers
python3 art/erz.py flug <work folder>    48 turning views of three pieces for both kinds found in flight"""
import bpy as b,os,sys,random
import numpy as np
from math import pi,cos,sin
job,args=sys.argv[1],sys.argv[2:]
root=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
b.ops.wm.read_factory_settings(use_empty=True);S=b.context.scene
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=int(os.getenv('SAMPLES',110 if job=='bilder' else 20));S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
S.cycles.max_bounces=6;S.cycles.transmission_bounces=4;S.render.use_persistent_data=True;S.render.film_transparent=True
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - High Contrast';S.view_settings.exposure=.35
S.world=b.data.worlds.new('w');S.world.color=(.02,.022,.027)
def link(o):S.collection.objects.link(o);return o
# mineral: base colour, second colour, share of matrix rock, crystal habit, metallic, roughness, glow from inside
KIND=[((.42,.022,.008),(.16,.006,.004),.42,'knolle',0,.24,.0),   # Prometium: cinnabar in dolomite
      ((.012,.085,.42),(.004,.02,.13),.40,'knolle',0,.30,.0),    # Endurium: azurite
      ((.55,.36,.055),(.30,.13,.02),.36,'wuerfel',.75,.30,0),    # Terbium: pyrite and gold
      ((.40,.028,.12),(.15,.006,.045),.34,'saeule',0,.16,0),        # Prometid: rubellite
      ((.018,.23,.10),(.006,.07,.035),.38,'saeule',0,.22,0),     # Duranium: dioptase
      ((.62,.17,.012),(.28,.035,.004),.30,'knolle',0,.14,.22),   # Promerium: fire opal
      ((.30,.29,.36),(.10,.085,.15),.24,'wuerfel',.9,.22,0)]    # Xenomit: bismuth like metal
def fbm(p,seed,octaves=5,scale=1.0):
 """Value noise on points, sum of octaves."""
 out=np.zeros(len(p));amp=1
 for o in range(octaves):
  q=p*scale*2**o+seed*7.31+o*3.7;i=np.floor(q).astype(np.int64);f=q-i;f=f*f*(3-2*f);v=np.zeros(len(p))
  for dx in (0,1):
   for dy in (0,1):
    for dz in (0,1):
     h=(i[:,0]+dx)*374761393+(i[:,1]+dy)*668265263+(i[:,2]+dz)*2147483647;h=(h^(h>>13))*1274126177;h=(h^(h>>16))&0xffff
     v+=h/65535*np.where(dx,f[:,0],1-f[:,0])*np.where(dy,f[:,1],1-f[:,1])*np.where(dz,f[:,2],1-f[:,2])
  out+=amp*(v-.5);amp*=.5
 return out
ball={}
def sphere(n):
 if n not in ball:
  b.ops.mesh.primitive_ico_sphere_add(subdivisions=n,radius=1);o=b.context.object;m=o.data
  v=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',v);f=np.empty(len(m.polygons)*3,int);m.polygons.foreach_get('vertices',f)
  ball[n]=(v.reshape(-1,3),f.reshape(-1,3));b.data.objects.remove(o)
 return ball[n]
def solid(planes,mat,at=(0,0,0),rough=.02,seed=0,detail=7,pit=0,smooth=False):
 """Broken lump: the volume inside all planes (normal, distance), its surface roughened."""
 u,f=sphere(detail);N=np.array([p[0] for p in planes],float);N/=np.linalg.norm(N,axis=1)[:,None];D=np.array([p[1] for p in planes])
 r=np.min(np.where(u@N.T>1e-3,D/np.maximum(u@N.T,1e-3),9),axis=1);p=u*r[:,None]
 w=fbm(p,seed,6,2.2);p+=u*(rough*w*2)[:,None]
 if pit:p-=u*(pit*np.clip(np.abs(fbm(p,seed+3,3,3.1))*-6+.55,0,1))[:,None]
 m=b.data.meshes.new('lump');m.from_pydata((p+np.array(at)).tolist(),[],f.tolist());m.materials.append(mat);m.update();o=link(b.data.objects.new('lump',m));o.parent=stone
 for q in m.polygons:q.use_smooth=False if not smooth else True
 return o
def tree(title):
 m=b.data.materials.new(title);m.use_nodes=True;T=m.node_tree;N=T.nodes.new;L=T.links.new;p=T.nodes.get('Principled BSDF');at=N('ShaderNodeTexCoord').outputs['Object']
 def tex(kind,**v):
  n=N('ShaderNodeTex'+kind);L(at,n.inputs['Vector'])
  for k,x in v.items():
   k=k.replace('_',' ')
   if hasattr(n,k.lower()) and isinstance(x,str):setattr(n,k.lower(),x)
   else:n.inputs[k].default_value=x
  return n
 def ramp(v,stops):
  r=N('ShaderNodeValToRGB');L(v,r.inputs[0]);E=r.color_ramp.elements;E[0].position,E[0].color=stops[0][0],(*stops[0][1],1);E[1].position,E[1].color=stops[-1][0],(*stops[-1][1],1)
  for t,c in stops[1:-1]:E.new(t).color=(*c,1)
  return r.outputs[0]
 def bump(h,strength,dist,prev=None):
  n=N('ShaderNodeBump');n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=dist;L(h,n.inputs['Height'])
  if prev:L(prev,n.inputs['Normal'])
  return n.outputs[0]
 return m,N,L,p,tex,ramp,bump
def matrix(tint):
 """Host rock: grey brown, dusty, with stained patches of the ore."""
 m,N,L,p,tex,ramp,bump=tree('rock');g=tex('Noise',Scale=3.2,Detail=12,Roughness=.68);s=tex('Noise',Scale=1.5,Detail=5);f=tex('Noise',Scale=22,Detail=8,Roughness=.75);c=tex('Voronoi',Scale=5.5,feature='DISTANCE_TO_EDGE')
 rock=ramp(g.outputs[0],[(.28,(.018,.016,.015)),(.45,(.075,.066,.058)),(.60,(.17,.152,.135)),(.78,(.33,.31,.285))]);mx=N('ShaderNodeMix');mx.data_type='RGBA'
 L(ramp(s.outputs[0],[(.52,(0,0,0)),(.68,(.75,.75,.75))]),mx.inputs[0]);L(rock,mx.inputs[6]);mx.inputs[7].default_value=(*[c*.55+.02 for c in tint],1);L(mx.outputs[2],p.inputs['Base Color'])
 p.inputs['Roughness'].default_value=.88;p.inputs['Specular IOR Level'].default_value=.3
 n=bump(ramp(c.outputs[0],[(0,(0,0,0)),(.09,(1,1,1))]),.5,.05);n=bump(g.outputs[0],.9,.09,n);n=bump(f.outputs[0],.8,.03,n);L(n,p.inputs['Normal']);return m
def mineral(k):
 """Cloudy crystal: colour zones, milky veins, inner fractures, dull and polished patches."""
 a,d,_,habit,metal,rough,glow=k;m,N,L,p,tex,ramp,bump=tree('ore')
 z=tex('Noise',Scale=2.1,Detail=9,Roughness=.62,Distortion=.8);v=tex('Noise',Scale=1.7,Detail=6,Distortion=2.6);c=tex('Noise',Scale=2.9,Detail=7,Roughness=.58,Distortion=1.9);f=tex('Noise',Scale=19,Detail=9,Roughness=.72)
 pale=tuple(min(1,x*1.15+.16) for x in a);col=ramp(z.outputs[0],[(.30,tuple(x*.35 for x in d)),(.44,d),(.56,a),(.74,tuple(min(1,x*1.5+.015) for x in a))])
 mx=N('ShaderNodeMix');mx.data_type='RGBA';L(ramp(v.outputs[0],[(.485,(0,0,0)),(.5,(.42,.42,.42)),(.515,(0,0,0))]),mx.inputs[0]);L(col,mx.inputs[6]);mx.inputs[7].default_value=(*pale,1)
 mu=N('ShaderNodeMix');mu.data_type='RGBA';mu.blend_type='MULTIPLY';mu.inputs[0].default_value=1;L(mx.outputs[2],mu.inputs[6]);L(ramp(c.outputs[0],[(.36,(.16,.14,.13)),(.44,(.7,.68,.66)),(.487,(1,1,1)),(.5,(.34,.31,.29)),(.513,(1,1,1))]),mu.inputs[7]);L(mu.outputs[2],p.inputs['Base Color'])
 p.inputs['Metallic'].default_value=metal
 L(ramp(f.outputs[0],[(.32,(rough*.7,)*3),(.55,(rough*1.5,)*3),(.72,(min(1,rough*3.2),)*3)]),p.inputs['Roughness'])
 if not metal:
  p.inputs['Subsurface Weight'].default_value=.75;p.inputs['Subsurface Radius'].default_value=[.12+x*1.1 for x in a];p.inputs['Subsurface Scale'].default_value=.32
  p.inputs['Transmission Weight'].default_value=.12;p.inputs['IOR'].default_value=1.6
 if glow:L(col,p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=glow
 n=bump(ramp(c.outputs[0],[(.485,(1,1,1)),(.5,(0,0,0)),(.515,(1,1,1))]),.5,.03);n=bump(z.outputs[0],.35,.05,n);n=bump(f.outputs[0],.33,.012,n);L(n,p.inputs['Normal']);return m
def rays(r,n,lo,hi,squash=(1,1,1)):
 out=[]
 for i in range(n):
  h=1-2*(i+.5)/n;a=i*2.39996+r.uniform(-.35,.35);q=np.array([cos(a)*(1-h*h)**.5,sin(a)*(1-h*h)**.5,h])+np.array([r.gauss(0,.16) for _ in range(3)]);q/=np.linalg.norm(q);out.append((q,r.uniform(lo,hi)*float(np.linalg.norm(q*np.array(squash)))))
 return out
def turn(planes,R):return [(R@np.array(n),d) for n,d in planes]
def spin(r,axis=None,tilt=pi):
 a=np.array([r.gauss(0,1) for _ in range(3)]);a/=np.linalg.norm(a);t=r.uniform(-tilt,tilt);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+sin(t)*K+(1-cos(t))*K@K
def upright(n):
 z=np.array([0,0,1.]);v=np.cross(z,n);c=float(z@n);
 if c<-.999:return np.diag([1,-1,-1.])
 K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def build(i,seed,detail=7,flight=False):
 global stone
 r=random.Random('erz%d-%d'%(i,seed));k=KIND[i];stone=link(b.data.objects.new('stone',None));rock,ore=matrix(k[0]),mineral(k)
 if flight: # a loose piece: ore on every side, rock showing in between
  solid(rays(r,14,.62,.80),rock,(0,0,0),.06,seed,detail,.05)
  for j in range(11):
   h=1-2*(j+.5)/11;a=j*2.4+r.uniform(-.3,.3);d=np.array([cos(a)*(1-h*h)**.5,sin(a)*(1-h*h)**.5,h]);q=r.uniform(.36,.60)
   solid(rays(r,r.randint(10,15),q*.72,q),ore,d*r.uniform(.44,.62),.02,seed+j,detail,.025)
  return stone
 solid(rays(r,16,.72,1.0,(1.12,1.0,.72)),rock,(0,0,-.18),.075,seed+i*9,detail,.05)
 for j in range(3):
  a=r.uniform(0,2*pi);solid(rays(r,12,.26,.44),rock,(.72*cos(a),.72*sin(a),-.42+r.uniform(0,.2)),.05,seed+j+31,detail-1,.03)
 if k[3]=='knolle':
  for j in range(7):
   d=np.array([r.gauss(0,1),r.gauss(0,1),abs(r.gauss(.5,.6))]);d/=np.linalg.norm(d);s=r.uniform(.34,.62) if j else .82
   solid(rays(r,r.randint(11,17),s*.72,s,(1,r.uniform(.7,1),r.uniform(.75,1.1))),ore,d*(.52 if j else .2)+np.array([0,0,.06]),.022,seed+j,detail,.028)
 else:
  for j in range(24):
   d=np.array([r.gauss(0,.8),r.gauss(-.25,.8),abs(r.gauss(.75,.4))]);d/=np.linalg.norm(d);R=upright(d)@spin(r,tilt=.25)
   if k[3]=='saeule':
    w=r.uniform(.09,.19)*(1.5 if j<4 else 1);h=r.uniform(.42,.95) if j>2 else r.uniform(.9,1.15);q=r.uniform(0,1);sides=[((cos(q+a*pi/3),sin(q+a*pi/3),0),w*r.uniform(.82,1.12)) for a in range(6)]
    top=[((cos(q+a*2*pi/3+.4),sin(q+a*2*pi/3+.4),1.5),h*r.uniform(.42,.6)) for a in range(3)]+[((r.gauss(0,.35),r.gauss(0,.35),1),h*r.uniform(.44,.62))];pl=sides+top+[((0,0,-1),h*.5)]
    solid(turn(pl,R),ore,d*(.42+h*.32),.010,seed+j,detail-1,.010)
   else:
    w=r.uniform(.16,.34)*(1.3 if j<3 else 1);R=spin(r) if j%2 else R;pl=[(n,w*r.uniform(.8,1.15)) for n in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]+[((x,y,z),w*r.uniform(1.42,1.62)) for x in (-1,1) for y in (-1,1) for z in (-1,1)]
    solid(turn(pl,R),ore,d*r.uniform(.5,.78),.010,seed+j,detail-1,.012)
 for j in range(10):
  a=r.uniform(0,2*pi);q=r.uniform(.55,1.0);solid(rays(r,9,.05,.13),rock if j%3 else ore,(q*cos(a),q*sin(a),r.uniform(-.35,.25)),.02,seed+j,4)
 return stone
def gem(k,clear=.6,own=.22):
 """Fresh crystal for the cave pictures: clearer, smoother, lit from inside."""
 m=mineral(k);p=m.node_tree.nodes['Principled BSDF'];L=m.node_tree.links
 if not k[4]:
  p.inputs['Transmission Weight'].default_value=clear;p.inputs['Subsurface Weight'].default_value=.45;p.inputs['Coat Weight'].default_value=.6;p.inputs['Coat Roughness'].default_value=.05
  L.new(p.inputs['Base Color'].links[0].from_socket,p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=own
 for l in list(p.inputs['Roughness'].links):L.remove(l)
 p.inputs['Roughness'].default_value=.10 if not k[4] else .2
 for n in m.node_tree.nodes:
  if n.type=='BUMP':n.inputs['Strength'].default_value*=.38
 return m
def facet(planes,mat,at,bevel=.012):
 """Exact crystal from its faces, edges slightly worn."""
 from scipy.spatial import HalfspaceIntersection,ConvexHull
 N=np.array([p[0] for p in planes],float);N/=np.linalg.norm(N,axis=1)[:,None];D=np.array([p[1] for p in planes]);P=HalfspaceIntersection(np.c_[N,-D],np.zeros(3)).intersections;P=P[np.unique(np.round(P,5),axis=0,return_index=True)[1]];F=[]
 for n,d in zip(N,D):
  q=np.where(np.abs(P@n-d)<1e-4)[0]
  if len(q)<3:continue
  c=P[q].mean(0);u=P[q[0]]-c;u/=np.linalg.norm(u)+1e-9;v=np.cross(n,u);F.append(q[np.argsort(np.arctan2((P[q]-c)@v,(P[q]-c)@u))].tolist())
 m=b.data.meshes.new('gem');m.from_pydata((P+np.array(at)).tolist(),[],F);m.materials.append(mat);m.update();o=link(b.data.objects.new('gem',m));o.parent=stone;w=o.modifiers.new('b','BEVEL');w.width=bevel;w.segments=2;w.limit_method='ANGLE';w.angle_limit=.3
HERO=['block','nadel','wuerfel','klinge','saeule','tropfen','splitter']
def cluster(i,r,seed,ore,at=(0,0,0),k=1,n=22,detail=6):
 """Crystals growing out of one spot, every kind with a habit of its own."""
 h=HERO[i]
 for j in range(n):
  big=j<4;d=np.array([r.gauss(0,.75),r.gauss(-.1,.55),abs(r.gauss(.95,.35))]) if not j==0 else np.array([.08,-.05,1.]);d/=np.linalg.norm(d);R=upright(d)@spin(r,tilt=.18);foot=np.array([r.gauss(0,.42),r.gauss(0,.34),0])*(0 if j==0 else 1)
  def prism(w,l,sides,tip,flat=1,skew=.0):
   q=r.uniform(0,3);pl=[((cos(q+a*2*pi/sides),sin(q+a*2*pi/sides)/flat,0),w*r.uniform(.86,1.1)) for a in range(sides)]+[((cos(q+a*2*pi/tip+.3)*1.0,sin(q+a*2*pi/tip+.3),r.uniform(.8,1.5)),l*r.uniform(.52,.66)) for a in range(tip)]+[((0,0,-1),l*.4)];return pl,l
  if h=='block':pl,l=prism(r.uniform(.15,.27)*(1.35 if big else 1),r.uniform(.6,1.0)*(1.35 if big else 1),5,3)
  elif h=='nadel':pl,l=prism(r.uniform(.07,.13)*(1.5 if big else 1),r.uniform(.8,1.3)*(1.35 if big else 1),6,6)
  elif h=='saeule':pl,l=prism(r.uniform(.13,.21)*(1.4 if big else 1),r.uniform(.55,1.0)*(1.4 if big else 1),6,1)
  elif h=='klinge':pl,l=prism(r.uniform(.13,.21)*(1.3 if big else 1),r.uniform(1.0,1.5)*(1.3 if big else 1),4,2,2.4)
  elif h=='splitter':pl,l=prism(r.uniform(.13,.24)*(1.4 if big else 1),r.uniform(.6,1.2)*(1.3 if big else 1),3,2,1.4)
  elif h=='wuerfel':
   w=r.uniform(.15,.30)*(1.45 if big else 1);R=spin(r);pl=[(q,w*r.uniform(.9,1.1)) for q in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))];l=.5
  else:
   w=r.uniform(.2,.38)*(1.35 if big else 1);pl=rays(r,13,w*.8,w,(1,1,1.25));l=.55
  turn_=turn([(q,e*k) for q,e in pl],R);facet(turn_,ore,np.array(at)+k*(foot+d*l*(.42 if h not in('wuerfel','tropfen') else r.uniform(.4,1.3))),(.012 if h!='tropfen' else .03)*k)
def cave(i):
 """Hero cluster on a rock floor, more of it out of focus behind, coloured light and dust."""
 global stone
 k=KIND[i];r=random.Random('hoehle%d'%i);stone=link(b.data.objects.new('stone',None));rock,ore=matrix(tuple(c*.35 for c in k[0])),gem(k)
 n=200;g=np.linspace(-7,7,n);X,Y=np.meshgrid(g,g);P=np.c_[X.ravel(),Y.ravel(),np.zeros(n*n)];z=fbm(P,i+3,7,.55)*1.25+np.abs(fbm(P,i+9,5,1.3))*.5+np.maximum(0,P[:,1]-1.6)**1.35*.52-np.exp(-(P[:,0]**2+P[:,1]**2)/2.2)*.1;P[:,2]=z-z[np.argmin(P[:,0]**2+P[:,1]**2)]-.12
 f=[(a*n+c,a*n+c+1,(a+1)*n+c+1,(a+1)*n+c) for a in range(n-1) for c in range(n-1)];m=b.data.meshes.new('g');m.from_pydata(P.tolist(),[],f);m.materials.append(rock);o=link(b.data.objects.new('ground',m));o.parent=stone
 h=lambda x,y:P[np.argmin((P[:,0]-x)**2+(P[:,1]-y)**2),2]
 cluster(i,r,i*50,ore,(0,0,0),1.05,24,6)
 for j in range(16):
  a=r.uniform(0,2*pi);q=r.uniform(.8,1.5);x,y=q*cos(a),q*sin(a)*.8;solid(rays(r,12,.10,.26),rock if j%4 else ore,(x,y,h(x,y)+.05),.03,j,5,.02)
 for x,y,s in ((-2.5,1.7,.6),(2.7,1.5,.55),(-1.3,3.2,.6),(1.9,3.5,.7),(-3.9,3.0,.8),(4.0,3.2,.8),(-1.75,-1.0,.30),(1.65,-.9,.26)):cluster(i,r,int(x*70+900),ore,(x,y,h(x,y)),s,9,5)
 col=tuple(min(1,c*1.5+.03) for c in k[0]) if i!=6 else (.35,.42,1);e=max(col);col=tuple(c/e for c in col)
 for pos,power,size,c in [((-2.6,-3.2,5.2),520,.8,(1,.95,.88)),((3.6,2.4,2.6),460,1.0,tuple(.45+.55*x for x in col)),((0,3.4,1.0),170,2.2,col),((-3.8,1.0,1.4),90,1.0,col),((.6,-3.2,.5),60,1.5,tuple(.5+.5*x for x in col))]:
  l=link(b.data.objects.new('l',b.data.lights.new('l','AREA')));l.location=pos;l.rotation_euler=(Vector((0,0,.3))-Vector(pos)).to_track_quat('-Z','Y').to_euler();l.data.energy=power;l.data.size=size;l.data.color=c;l.parent=stone
 for j in range(13): # drifting sparks
  m=b.data.materials.get('spark%d'%i) or b.data.materials.new('spark%d'%i);m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Emission Color'].default_value=(*[.3+.7*c for c in col],1);q.inputs['Emission Strength'].default_value=14
  b.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=r.uniform(.005,.012),location=(r.uniform(-2.6,2.6),r.uniform(-1.6,3),r.uniform(.1,2.3)));o=b.context.object;o.data.materials.append(m);o.parent=stone
 return col
cam=link(b.data.objects.new('cam',b.data.cameras.new('c')));S.camera=cam;cam.data.type='ORTHO'
from mathutils import Vector
def look(pos,scale):cam.location=pos;cam.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
for pos,power,size,col in [((-3.4,-3.0,5.6),420,1.5,(1,.96,.9)),((4.6,2.8,2.6),330,1.3,(.72,.84,1)),((2.6,-5,1.2),70,3,(1,.88,.76)),((-4.5,3.6,.6),150,1.2,(.8,.88,1))]:
 l=link(b.data.objects.new('l',b.data.lights.new('l','AREA')));l.location=pos;l.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler();l.data.energy=power;l.data.size=size;l.data.color=col
def clear():
 for o in [o for o in S.objects if o.type in ('MESH','EMPTY')]:b.data.objects.remove(o)
if job=='hoehle':
 for o in [o for o in S.objects if o.type=='LIGHT']:b.data.objects.remove(o)
 S.cycles.samples=int(os.getenv('SAMPLES',72));S.cycles.max_bounces=8;S.cycles.transmission_bounces=8;S.render.film_transparent=True;S.render.resolution_x,S.render.resolution_y=640,480;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
 cam.data.type='PERSP';cam.data.lens=62;cam.location=(0,-6.6,2.5);cam.rotation_euler=(Vector((0,0,.62))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(Vector((0,-.35,.6))-cam.location).length;cam.data.dof.aperture_fstop=.16;S.view_settings.exposure=.6
 from PIL import Image
 for i in map(int,args or range(7)):
  for o in list(S.objects):
   if o!=cam:b.data.objects.remove(o)
  c=cave(i);S.render.filepath='/tmp/hoehle-%d.png'%i;b.ops.render.render(write_still=True);im=np.asarray(Image.open(S.render.filepath).convert('RGBA')).astype(np.float32)/255;H,Wd=im.shape[:2];y,x=np.mgrid[0:H,0:Wd]
  far=np.exp(-(((x-Wd/2)/(Wd*.42))**2+((y-H*.18)/(H*.5))**2))[...,None]*np.array(c)*.62+np.array([.012,.014,.018]);out=im[...,:3]*im[...,3:]+far*(1-im[...,3:]);out+=(1-out)*np.exp(-(((x-Wd/2)/(Wd*.55))**2+((y-H*.40)/(H*.22))**2))[...,None]*np.array(c)*.10
  out*=1-.55*(((x-Wd/2)/(Wd*.72))**2+((y-H/2)/(H*.72))**2)[...,None].clip(0,1);grey=out.mean(2,keepdims=True);out=(grey+(out-grey)*1.22).clip(0,1);out=(out*out*(3-2*out))*.62+out*.30;Image.fromarray((out.clip(0,1)*255).astype(np.uint8)).save(os.getenv('OUT',root+'/assets/module')+'/hoehle-%d.webp'%i,quality=88,method=6);print('Bild',i,flush=True)
 sys.exit()
if job=='bilder':
 S.render.resolution_x=S.render.resolution_y=384;S.render.image_settings.file_format='WEBP';S.render.image_settings.quality=94;S.render.image_settings.color_mode='RGBA'
 look((0,-7.4,5.4),2.95)
 for i in map(int,args or range(7)):
  clear();o=build(i,int(os.getenv('SEED',2)));o.rotation_euler.z=.4;S.render.filepath=os.getenv('OUT',root+'/assets/module')+'/erz-%d.webp'%i;b.ops.render.render(write_still=True)
else:
 S.render.resolution_x=S.render.resolution_y=128;S.render.image_settings.color_mode='RGBA';look((0,0,10),2.75)
 for i in (0,1):
  for v in range(3):
   clear();o=build(i,10+v,6,True);tilt=b.data.objects.new('axis',None);link(tilt);o.parent=tilt;o.rotation_euler=(.9+v*.5,.4*v,0)
   for q in range(48):
    from mathutils import Quaternion
    tilt.rotation_mode='QUATERNION';tilt.rotation_quaternion=Quaternion(Vector((.35,1,.25+.2*v)).normalized(),2*pi*q/48);S.render.filepath='%s/%03d.png'%(args[0],i*144+v*48+q);b.ops.render.render(write_still=True)

from PIL import Image
if job=='bilder': # centre every picture and fill the frame
 for i in map(int,args or range(7)):
  f=os.getenv('OUT',root+'/assets/module')+'/erz-%d.webp'%i;im=Image.open(f).convert('RGBA');im=im.crop(im.split()[3].point(lambda x:255*(x>40)).getbbox());k=300/max(im.size)
  im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS);t=Image.new('RGBA',(320,320));t.paste(im,((320-im.width)//2,(320-im.height)//2));t.save(f,quality=90,method=6)
else:
 a=Image.new('RGBA',(1536,3072))
 for n in range(288):a.paste(Image.open('%s/%03d.png'%(args[0],n)),(n%12*128,n//12*128))
 a.save(os.getenv('OUT',root+'/assets/ore')+'/veins.webp',quality=90,method=6)
