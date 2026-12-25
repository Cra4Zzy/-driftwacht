"""python3 art/tafel.py [bucht tafel schiff auftrag]   steel consoles behind the pages of the hangar: assets/konsole/*.webp
bucht: the hangar bay in which the ship stands. tafel: one large display. schiff: display and bay. auftrag: job board."""
import sys,os
jobs=sys.argv[1:] or ['bucht','tafel','schiff','auftrag'];sys.argv=[sys.argv[0]]
from werft import *
import werft
from PIL import Image
from mathutils import Vector,Matrix
root_=os.path.dirname(os.path.abspath(__file__))+'/../assets/konsole/';b=werft.b
def fresh(samples):
 scene(samples);S=werft.S
 for q in [q for q in S.objects if q.type=='LIGHT']:b.data.objects.remove(q)
 S.render.film_transparent=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';return S
def lamp(at,look,size,power,color,size2=None):
 d=b.data.lights.new('l','AREA');d.size=size;d.energy=power;d.color=color
 if size2:d.shape='RECTANGLE';d.size_y=size2
 q=b.data.objects.new('l',d);werft.S.collection.objects.link(q);q.location=at;q.rotation_euler=(Vector(look)-Vector(at)).to_track_quat('-Z','Y').to_euler()
def read(p):return np.array(Image.open(p).convert('RGB')).astype(np.float32)/255
def bay():
 """Look into a deep hangar: ribbed walls, light strips, gantry, landing platform, gate with cold light behind."""
 S=fresh(70);S.world.node_tree.nodes['Background'].inputs[1].default_value=.10
 def wall(s,M):
  for o in body(s,under=.05):o.matrix_world=M
 # floor: x into the depth, y across
 f=Skin(-7,13,6.2,res=62,seed=3,pad=.6);f.H[:]=0;f.put(np.ones(f.H.shape,bool),ARMOR);full=np.full(f.H.shape,255,np.uint8);f.panels(full,.9,2.4,.03,.04,.008,.16)
 for y in (3.5,3.9):f.trench([(-7,y),(13,y),(13,y+.16),(-7,y+.16)],.12,.03,.8,.8)
 f.slot([(-7,4.4),(13,4.4),(13,4.5),(-7,4.5)],CYAN,1.4,.03)
 m=f.disc(0,0,3.05);d=f.inside(m);w=m>0;f.H[w]=.22*np.clip(d[w]/.12,0,1);f.put(w,PLATE);X,Y=np.meshgrid(np.arange(f.nx)/f.res+f.x0,np.arange(f.ny)/f.res+f.y0,indexing='ij');R,A=np.hypot(X,Y),np.arctan2(Y,X)
 for r0,r1,h in ((2.62,2.70,-.07),(1.55,1.62,-.05),(.55,.62,-.05)):q=(R>r0)&(R<r1);f.H[q]+=h;f.C[q]*=.3
 q=(R>1.62)&(R<2.62)&((A/pi*12)%1<.035);f.H[q]-=.05;f.C[q]*=.3
 q=(R>2.72)&(R<2.95);z=((A/pi*22+R*3)%1)<.5;f.C[q&z]=(.20,.10,.012);f.C[q&~z]=(.012,.012,.012);q=(R>2.44)&(R<2.52)&((A/pi*8)%1<.6);f.G[q]=np.array(CYAN,F)*2.4
 q=(R<.5);f.H[q]-=.06;f.greeble((q*255).astype(np.uint8),.07,.8,.9);f.finish((.1,.1,.1),rust=.6);wall(f,Matrix.Identity(4))
 # side walls: x depth, y height
 for e in (1,-1):
  s=Skin(-7,13,3.6,res=62,seed=11,half=False);s.H[:]=0;s.put(np.ones(s.H.shape,bool),ARMOR);s.panels(np.full(s.H.shape,255,np.uint8),.6,1.8,.03,.05,.03,.3)
  for x in np.arange(-6,13,2.35):
   p=[(x-.34,-3.6),(x-.34,3.6),(x+.34,3.6),(x+.34,-3.6)];k=s.slab(p,.0,.62,.16,PLATE);s.panels(k,.4,1.1,.022,.04,.008,.3);s.slot([(x-.05,-2.2),(x-.05,1.9),(x+.05,1.9),(x+.05,-2.2)],CYAN,2.2,.04);s.hazard([(x-.34,-3.0),(x-.34,-2.6),(x+.34,-2.6),(x+.34,-3.0)],.22)
   s.trench([(x+.55,-1.9),(x+.55,.2),(x+1.8,.2),(x+1.8,-1.9)],.22,.05,1.1,1.5);s.trench([(x+.6,1.0),(x+.6,2.4),(x+1.75,2.4),(x+1.75,1.0)],.14,.04,.6,1.2)
  for y,r,mt in ((.62,.11,COPPER),(.86,.08,STEEL),(-2.35,.13,RUBBER)):s.pipe([(-6.9,y),(-2,y),(4,y),(12.9,y)],r,mt,.6,1.0)
  s.finish((.1,.1,.1),rust=.8);M=Matrix(((1,0,0,0),(0,0,-e,-e*0+e*6.1),(0,-1,0,3.4),(0,0,0,1)));wall(s,M)
 # back wall with gate
 g=Skin(-3.6,3.6,6.4,res=62,seed=21,pad=.6);g.H[:]=0;g.put(np.ones(g.H.shape,bool),ARMOR);g.panels(np.full(g.H.shape,255,np.uint8),.6,1.8,.03,.05,.03,.3);k=g.slab([(2.3,0),(2.3,2.6),(1.5,3.7),(-3.6,3.7),(-3.6,0)],0,.5,.14,PLATE);g.panels(k,.6,1.4,.022,.04,.008,.2);z=g.mask([(1.95,0),(1.95,2.4),(1.25,3.3),(-3.6,3.3),(-3.6,0)])>0;g.H[z]=-.4;g.put(z,DARK);g.G[z]=np.array((.03,.20,.52),F)*.65
 for x in np.arange(-3.4,1.9,.44):q=[(x,-0.),(x,3.25),(x+.10,3.25),(x+.10,0)];o=(g.mask(q)>0)&z;g.H[o]=-.28;g.put(o,DARK)
 for y in (.0,1.1,2.2):o=(g.mask([(-3.6,y),(-3.6,y+.12),(1.95,y+.12),(1.95,y)])>0)&z;g.H[o]=-.24;g.put(o,STEEL)
 g.finish((.1,.1,.1),rust=.5);wall(g,Matrix(((0,0,-1,12.6),(0,1,0,0),(1,0,0,3.0),(0,0,0,1))))
 # gantry and ceiling lamps
 for x in (2.2,6.6):
  s=Skin(-6,6,.42,res=60,seed=31,half=False);s.slab([(-6,-.4),(-6,.4),(6,.4),(6,-.4)],0,.3,.08,DARK);s.trench([(-5.6,-.22),(-5.6,.22),(5.6,.22),(5.6,-.22)],.16,.04,1.,1.);s.finish((.1,.1,.1));o=body(s,under=.3);M=Matrix(((0,0,-1,x),(1,0,0,0),(0,1,0,5.7),(0,0,0,1)))
  for q in o:q.matrix_world=M
  for y in (-2.4,2.4):lamp((x-.4,y,5.4),(x-.6,y*.6,0),1.6,190,(.72,.88,1),.3)
 lamp((-1,0,8.5),(0,0,0),3,520,(1,.95,.88));lamp((11.5,0,2.4),(0,0,.4),5,150,(.22,.52,1),4);lamp((-6,-4.5,3.5),(1,0,0),2.5,160,(1,.60,.30));lamp((-6,4.5,3.5),(1,0,0),2.5,90,(.45,.7,1))
 c=S.camera;c.data.type='PERSP';c.data.lens=30;c.location=(-10.2,0,6.0);c.rotation_euler=(Vector((1.1,0,.75))-Vector(c.location)).to_track_quat('-Z','Y').to_euler();S.render.resolution_x,S.render.resolution_y=927,1143;S.view_settings.exposure=.5;S.render.filepath='/tmp/bucht.png';b.ops.render.render(write_still=True)
 im=read('/tmp/bucht.png');gate=np.zeros((1143,927),np.uint8);cv2.fillPoly(gate,[np.array([(322,402),(322,222),(346,196),(582,196),(606,222),(606,402)],np.int32)],255);G=cv2.GaussianBlur(gate/255.,(0,0),1.2).astype(np.float32);yy=np.arange(1143,dtype=np.float32)[:,None]*np.ones((1,927),np.float32);bars=((yy-196)%26<17)*(.55+.45*((yy-196)%26/17));cols=1-.65*((((np.arange(927)-322)%71)<6)[None]);im+=(G*bars*cols*(.35+.65*np.clip((yy-196)/200,0,1)))[...,None]*np.array((.03,.22,.52),np.float32)*1.25;g=cv2.GaussianBlur(np.clip(im-.55,0,1),(0,0),9)*.8+cv2.GaussianBlur(np.clip(im-.5,0,1),(0,0),40)*.9;y,x=np.mgrid[0:1143,0:927].astype(np.float32);v=1-.55*np.clip(((x/927-.5)/.62)**2+((y/1143-.5)/.66)**2,0,1);haze=np.exp(-(((x-463)/330)**2+((y-430)/170)**2))[...,None]*np.array((.02,.08,.17));im=(im+g+haze)*v[...,None]
 Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(root_+'bucht.webp',quality=88,method=6)
def board(name,W,H,holes,seed,extra=None,bay_=None):
 """Steel wall W x H (page units) with recessed displays (left, top, width, height)."""
 u=100.;S=fresh(48);w,h=W/u,H/u;P=lambda x,y:(h/2-y/u,x/u-w/2) # grid: x up, y right
 s=Skin(-h/2-.1,h/2+.1,w/2+.1,res=210,seed=seed,half=False);s.H[:]=0;s.put(np.ones(s.H.shape,bool),ARMOR);s.panels(np.full(s.H.shape,255,np.uint8),.5,1.5,.016,.035,.018,.22)
 oct_=lambda l,t,a,c,g,k:[P(l-g+k,t-g),P(l+a+g-k,t-g),P(l+a+g,t-g+k),P(l+a+g,t+c+g-k),P(l+a+g-k,t+c+g),P(l-g+k,t+c+g),P(l-g,t+c+g-k),P(l-g,t-g+k)]
 masks=[]
 for i,(l,t,a,c) in enumerate(holes):
  m=s.slab(oct_(l,t,a,c,9,12),0,.13,.045,PLATE);s.panels(m,.5,1.3,.012,.03,.004,.0);k=s.mask(oct_(l,t,a,c,3,8))>0;s.H[k]=.03;s.put(k,DARK);k=s.mask(oct_(l,t,a,c,0,7))>0;s.H[k]=-.16;s.put(k,(.006,.008,.011,.3,.3,.1))
  if a>120 and c>80:
   for x in (l+a*.2,l+a*.8):s.slot([P(x-14,t-7.2),P(x+14,t-7.2),P(x+14,t-5.6),P(x-14,t-5.6)],CYAN,1.6,.01)
  for x,y in ((l-5,t+16),(l+a+5,t+16),(l-5,t+c-16),(l+a+5,t+c-16)):s.stud(*P(x,y),.03,.03)
 if extra:extra(s,P)
 s.finish((.06,.06,.06),rust=.55,cloud=.35);body(s)
 lamp((3.6,-2.4,3.4),(0,0,0),1.6,330,(1,.95,.88));lamp((-2.8,3.2,2.0),(0,0,0),2,110,(.40,.70,1));S.world.node_tree.nodes['Background'].inputs[1].default_value=.42
 c=S.camera;c.location=(0,0,30);c.rotation_euler=(0,0,-pi/2);c.data.ortho_scale=max(w,h);S.render.resolution_x,S.render.resolution_y=W*2,H*2;S.view_settings.exposure=.75;S.render.filepath='/tmp/t.png';b.ops.render.render(write_still=True);im=read('/tmp/t.png');yy,xx=np.mgrid[0:H*2,0:W*2].astype(np.float32)/2
 for i,(l,t,a,c) in enumerate(holes):
  k=7;p=np.array([(l+k,t),(l+a-k,t),(l+a,t+k),(l+a,t+c-k),(l+a-k,t+c),(l+k,t+c),(l,t+c-k),(l,t+k)],np.float32)*2;m=np.zeros((H*2,W*2),np.uint8);cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],255,cv2.LINE_AA,4);M=(m/255.)[...,None];d=np.clip(cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5)/26,0,1)[...,None]
  if bay_==i:q=cv2.resize(read(root_+'bucht.webp'),(int(a*2),int(c*2)),interpolation=cv2.INTER_AREA);z=np.zeros_like(im);z[int(t*2):int(t*2)+q.shape[0],int(l*2):int(l*2)+q.shape[1]]=q;im=im*(1-M)+z*M*(.45+.55*d)
  else: # dark glass, fine raster, light from above
   base=np.array((.030,.068,.100))*(1.30-.75*((yy-t)/c))[...,None];line=((yy*2)%4<1.)[...,None]*np.array((.008,.024,.036));grid_=(((xx-l)%32<.6)|((yy-t)%32<.6))[...,None]*np.array((.012,.050,.078));im=im*(1-M)+(base+line+grid_)*M*(.35+.65*d)
  g=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),10)[...,None]*(1-M)*np.array((.01,.07,.13));im=im+g
 Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(root_+name+'.webp',quality=87,method=6);print(name,flush=True)
if 'bucht' in jobs:bay()
if 'tafel' in jobs:board('tafel',598,420,[(26,24,546,372)],41)
if 'schiff' in jobs:board('tafel-schiff',598,420,[(16,18,240,384),(276,18,306,384)],42,bay_=1)
if 'auftrag' in jobs:board('tafel-auftrag',656,420,[(22,54,196,112),(22,176,196,230),(236,54,392,104),(236,184,392,168),(236,382,284,28)],43)
