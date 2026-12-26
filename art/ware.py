"""Goods of the shop and the drones, in the steel of the ships: compact, heavy, nearly black, one light each. Own designs.
python3 art/ware.py blatt out.png size id ...      contact sheet
python3 art/ware.py drehen [id ...]                64 turning views each, assets/dreh/<id>.webp, picture assets/module/<id>.webp
The things themselves live in art/laden.py (lasers, drones) and art/regal.py (all the rest)."""
import sys,os
from entwurf import *
import werft
IRON2=(.088,.090,.096,.78,.34,1.);DEEP=(.040,.041,.045,.72,.36,.8)
ICE,FIRE,SIGNAL,GRASS,GOLD_=(.02,.34,1.),(1.,.20,.012),(1.,.018,.008),(.02,.75,.10),(1.,.42,.02)
VIOLET=(.22,.06,1.)
WARE={}
def ware(*ids,**kw):
 def d(f):
  for i,q in enumerate(ids):WARE[q]=(f,i,kw)
  return f
 return d
# ---- pictures
def frame(ids):
 """Common size for a family: largest distance from the turning axis."""
 r=0
 for o in werft.S.objects:
  if o.type=='MESH':n=len(o.data.vertices);v=np.empty(n*3,F);o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);r=max(r,float(np.hypot(v[:,0],v[:,1]).max()));lo,hi=v[:,2].min(),v[:,2].max();ids.append((lo,hi))
 return r,min(a for a,_ in ids),max(b_ for _,b_ in ids)
def setup(id,samples=24,tilt=.5):
 f,i,kw=WARE[id];rig=scene(samples);kw.get('studio') and __import__('guss').studio(rig);f(i);r,lo,hi=frame([]);S=werft.S;cam=S.camera;el=asin(tilt if not kw.get('drone') else .7);z=(lo+hi)/2;D=60;cam.location=(-cos(el)*D,0,sin(el)*D+z);cam.rotation_euler=(pi/2-el,0,-pi/2)
 need=max(2*r,2*(r*sin(el)+(hi-lo)/2*cos(el)));cam.data.ortho_scale=3.35 if kw.get('drone') else need*1.04;S.view_settings.exposure=.55 if kw.get('studio') else 1.0;return rig
def licht_nur(path):
 """Second print with every lamp off: only what burns by itself, in pure colours."""
 S=werft.S;L=[o for o in S.objects if o.type=='LIGHT' and not o.hide_render];bg=S.world.node_tree.nodes['Background'];v=S.view_settings;old=(bg.inputs[1].default_value,v.view_transform,v.look,v.exposure,S.cycles.samples,S.render.filepath)
 for o in L:o.hide_render=True
 bg.inputs[1].default_value=0;v.view_transform='Standard';v.look='None';v.exposure=0;S.cycles.samples=max(6,old[4]//2);S.render.filepath=path;S.render.resolution_percentage=50;werft.b.ops.render.render(write_still=True);S.render.resolution_percentage=100
 for o in L:o.hide_render=False
 bg.inputs[1].default_value,v.view_transform,v.look,v.exposure,S.cycles.samples,S.render.filepath=old
def leuchten(im,g,cell=None,k=1.9):
 """Real glow: the burning parts keep their colour and spill soft light around them, also past the outline."""
 import cv2
 from PIL import Image
 A=np.array(im).astype(np.float32)/255;B=np.array(g.convert('RGBA').resize(im.size,Image.BICUBIC)).astype(np.float32)/255;B=(B[...,:3]*B[...,3:])**1.6;c=cell or A.shape[0];O=np.empty_like(A)
 for y in range(0,A.shape[0],c):
  for x in range(0,A.shape[1],c):
   a=A[y:y+c,x:x+c];e=B[y:y+c,x:x+c];h=sum(w*cv2.GaussianBlur(e,(0,0),c*s) for s,w in ((.006,.55),(.018,.65),(.045,.75)))*k
   m=a[...,3:];p=a[...,:3]*m;burn=np.clip(e.max(2,keepdims=True)*1.5,0,1);p=p*(1-burn*.72)+e*burn*.95;p=1-(1-np.clip(p,0,1))*(1-np.clip(h,0,1));al=np.maximum(m,np.clip(h.max(2,keepdims=True)*1.15,0,1));f=np.clip(np.minimum.reduce([np.arange(c)[:,None].repeat(c,1),np.arange(c)[None].repeat(c,0),c-1-np.arange(c)[:,None].repeat(c,1),c-1-np.arange(c)[None].repeat(c,0)])/(c*.04),0,1)[...,None];al=np.where(m>0,al,al*f);p=np.where(m>0,p,p*f)
   O[y:y+c,x:x+c]=np.dstack([np.clip(p/np.maximum(al,1e-3),0,1),al])
 return Image.fromarray((O*255+.5).astype('uint8'))
def kachel(im,size=512):
 """Shop tile: cut close to the thing so that it fills its field."""
 from PIL import Image
 x0,y0,x1,y1=im.getchannel('A').point(lambda v:255*(v>40)).getbbox();s=max(x1-x0,y1-y0)*1.10;a,c=(x0+x1)/2,(y0+y1)/2;return im.crop((round(a-s/2),round(c-s/2),round(a+s/2),round(c+s/2))).resize((size,size),Image.LANCZOS)
def main():
 import time
 from PIL import Image
 job=sys.argv[1];t0=time.time();root=here_+'/../assets'
 if job=='blatt':
  out,size,ids=sys.argv[2],int(sys.argv[3]),sys.argv[4:];c=int(os.getenv('COLS',6));ims=[]
  for id in ids:
   rig=setup(id);turn(rig,float(os.getenv('VIEW',25)));shoot(size,'/tmp/w.png');im=Image.open('/tmp/w.png').convert('RGBA')
   if WARE[id][2].get('glow'):licht_nur('/tmp/wg.png');im=leuchten(im,Image.open('/tmp/wg.png'),None,1.9 if WARE[id][2]['glow']==1 else WARE[id][2]['glow'])
   ims.append(im);print(id,round(time.time()-t0),flush=True)
  o=Image.new('RGBA',(size*c,size*((len(ims)+c-1)//c)),(33,39,46,255));[o.alpha_composite(im,(i%c*size,i//c*size)) for i,im in enumerate(ims)];o.convert('RGB').save(out)
 if job=='drehen':views(sys.argv[2:] or list(WARE))
def views(ids,cell=256):
 """Turning sheets. All views of a thing stand far apart in one scene and are printed in one go, light and camera stay."""
 import time
 from mathutils import Vector,Euler
 root=here_+'/../assets';os.makedirs(root+'/dreh',exist_ok=True);t0=time.time();b=werft.b
 from PIL import Image
 for id in ids:
  cell=WARE[id][2].get('cell',256);n=32 if WARE[id][2].get('drone') else 64;rig=setup(id,14);S=werft.S;cam=S.camera;w=cam.data.ortho_scale;q=[o for o in S.objects if o.type=='MESH'];b.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in q];b.context.view_layer.objects.active=q[0];b.ops.object.join();body=b.context.view_layer.objects.active;turn(rig,0)
  for o in [o for o in S.objects if o.type=='LIGHT']: # the same light for every view: parallel, with the old strength and softness
   d=o.location.length;L=b.data.lights.new(o.name,'SUN');L.energy=o.data.energy/(pi*d*d);L.angle=o.data.size/d;L.color=o.data.color;o2=b.data.objects.new(o.name,L);o2.rotation_euler=o.rotation_euler;S.collection.objects.link(o2);b.data.objects.remove(o)
  M=Euler(cam.rotation_euler).to_matrix();right,up,back=M.col[0],M.col[1],M.col[2]
  cols,rows=8,n//8
  def place_(o,i,c,r):o.rotation_euler=(0,0,-i*2*pi/n);o.location=right*((i%c-(c-1)/2)*w)+up*(((r-1)/2-i//c)*w)-back*(140*((i*7)%64))
  for i in range(n):
   o=body if i==0 else b.data.objects.new('v',body.data)
   if i:S.collection.objects.link(o)
   place_(o,i,cols,rows)
  cam.data.ortho_scale=w*cols;cam.data.clip_end=20000;S.render.resolution_x,S.render.resolution_y=cols*cell,rows*cell;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath='/tmp/%s.png'%id;b.ops.render.render(write_still=True)
  from flotte10 import scharf
  im=scharf(Image.open('/tmp/%s.png'%id).convert('RGBA'),.55)
  if WARE[id][2].get('glow'):licht_nur('/tmp/%s-g.png'%id);im=leuchten(im,Image.open('/tmp/%s-g.png'%id),cell,1.9 if WARE[id][2]['glow']==1 else WARE[id][2]['glow'])
  im.save(root+'/dreh/'+id+'.webp',quality=86,alpha_quality=85,method=5)
  for o in S.objects:o.hide_render=o.type=='MESH' and o!=body
  body.location=(0,0,0);body.rotation_euler=(0,0,-.39*2*pi);cam.data.ortho_scale=w;shoot(512,'/tmp/b.png');im=Image.open('/tmp/b.png').convert('RGBA')
  if WARE[id][2].get('glow'):licht_nur('/tmp/bg.png');im=kachel(leuchten(im,Image.open('/tmp/bg.png'),None,1.9 if WARE[id][2]['glow']==1 else WARE[id][2]['glow']))
  im.save(root+'/module/'+id+'.webp',quality=90,method=6);print(id,'fertig',round(time.time()-t0),'s',flush=True)
here_=os.path.dirname(os.path.abspath(__file__))
if __name__=='__main__':main()
