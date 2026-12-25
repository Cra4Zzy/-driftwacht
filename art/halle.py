"""python3 art/halle.py   steel hall behind the turning models: assets/konsole/halle.webp (behind goods and ships)
A wall of battle steel with cables and vents around a recessed projection field, in which the blue grid stands."""
import sys,os
sys.argv=[sys.argv[0]]
from werft import *
import werft
from PIL import Image
here_=os.path.dirname(os.path.abspath(__file__))
rig=scene(40);S=werft.S;W,H=5.46,5.04
s=Skin(-H/2-.2,H/2+.2,W/2+.2,res=230,seed=5,half=True,pad=.6);s.H[:]=0;s.put(np.ones(s.H.shape,bool),ARMOR);full=np.full(s.H.shape,255,np.uint8)
s.panels(full,.45,1.3,.022,.05,.03,.30)
# heavy frame: stepped, bolted plates to the field
f=[(2.02,0),(2.02,1.62),(1.62,2.10),(-1.40,2.10),(-1.92,1.70),(-1.92,0)];g=[(1.80,0),(1.80,1.48),(1.46,1.86),(-1.24,1.86),(-1.70,1.50),(-1.70,0)]
o=[(2.32,0),(2.32,1.82),(1.80,2.42),(-1.52,2.42),(-2.22,1.90),(-2.22,0)]
m=s.slab(o,.0,.26,.10,PLATE);s.panels(m,.5,1.2,.02,.045,.01,.12)
for y in (.5,1.1):
 for x in (2.17,-2.07):s.armor([(x-.09,y-.24),(x-.09,y+.24),(x+.09,y+.24),(x+.09,y-.24)],.06,.03,ARMOR,bolts=.14)
for x in (1.0,.3,-.4,-1.05):s.armor([(x-.28,2.17),(x-.28,2.36),(x+.28,2.36),(x+.28,2.17)],.06,.03,ARMOR,bolts=.14)
k=s.mask(f)>0;s.H[k]=.10;s.put(k,DARK);k=s.mask(g)>0;s.H[k]=-.34;s.put(k,(.010,.012,.016,.4,.5,.2))
for p in ([(1.92,.35),(1.92,1.3),(1.89,1.3),(1.89,.35)],[(-1.82,.35),(-1.82,1.3),(-1.79,1.3),(-1.79,.35)]):s.slot(p,CYAN,1.6,.02)
for x in (.9,.0,-.9):s.slot([(x+.16,1.97),(x+.16,2.0),(x-.16,2.0),(x-.16,1.97)],CYAN,1.3,.02)
s.trench([(1.5,2.46),(1.5,2.70),(-1.4,2.70),(-1.4,2.46)],.16,.03,1.2,.8);s.trench([(2.38,.2),(2.62,.2),(2.62,1.5),(2.38,1.5)],.16,.03,1.2,.8);s.trench([(-2.28,.2),(-2.62,.2),(-2.62,1.7),(-2.28,1.7)],.16,.03,1.2,.8)
s.pipe([(2.6,1.7),(2.2,2.2),(1.7,2.55),(.4,2.60),(-1.6,2.56),(-2.5,2.2)],.07,STEEL,.6,.4);s.pipe([(2.6,1.95),(2.0,2.5),(1.4,2.70),(-1.5,2.70)],.05,COPPER,.6,.4);s.pipe([(-2.42,.0),(-2.42,.9),(-2.5,1.8)],.06,RUBBER,.6,.4)
s.hazard([(2.27,1.45),(2.27,1.75),(2.20,1.75),(2.20,1.45)],.09);s.finish((.05,.05,.05),rust=.7);s.G*=.8
body(s)
for q in [q for q in S.objects if q.type=='LIGHT']:b.data.objects.remove(q)
from mathutils import Vector
def lamp(at,look,size,power,color):d=b.data.lights.new('l','AREA');d.size=size;d.energy=power;d.color=color;q=b.data.objects.new('l',d);S.collection.objects.link(q);q.location=at;q.rotation_euler=(Vector(look)-Vector(at)).to_track_quat('-Z','Y').to_euler()
lamp((4.2,2.6,2.6),(0,0,0),1.2,170,(1,.94,.86));lamp((-3.6,-2.8,1.6),(0,0,0),1.6,60,(.40,.70,1));lamp((0,0,2.4),(0,0,-.3),1.8,26,(.25,.6,1));S.world.node_tree.nodes['Background'].inputs[1].default_value=.30
c=S.camera;c.location=(0,0,30);c.rotation_euler=(0,0,-pi/2);c.data.ortho_scale=W;S.render.resolution_x,S.render.resolution_y=1092,1008;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.film_transparent=False;S.render.filepath='/tmp/halle.png';S.view_settings.exposure=.55;b.ops.render.render(write_still=True)
im=np.array(Image.open('/tmp/halle.png').convert('RGB')).astype(np.float32)/255;grid_=cv2.resize(np.array(Image.open(here_+'/../assets/konsole/buehne.webp').convert('RGB')),(1092,1008),interpolation=cv2.INTER_AREA).astype(np.float32)/255
P=lambda q:np.array([[546+y*200,504-x*200] for x,y in q]+[[546-y*200,504-x*200] for x,y in reversed(q)],np.float32);m=np.zeros((1008,1092),np.uint8);cv2.fillPoly(m,[np.round(P(g)*16).astype(np.int32)],255,cv2.LINE_AA,4);d=np.clip(cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5)/70,0,1)[...,None]
im=im*(1-.75*d)+grid_*(.25+.75*d)*(m[...,None]/255)*.85 # projection inside, light of it on the frame
halo=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),26)[...,None]*(1-m[...,None]/255.);im+=halo*np.array((.01,.10,.20))*.7
Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(here_+'/../assets/konsole/halle.webp',quality=86,method=6)
