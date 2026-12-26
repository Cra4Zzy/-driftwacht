"""python3 art/dreh-weg.py [id ...]   smooth turning of the goods in the hangar
python3 art/dreh-weg.py schiff id ...   the same for ships: assets/ships/<id>.webp, ground foreshortened by .7
Finds out where every point moves between two neighbouring views of assets/dreh/<id>.webp (64 views, ground foreshortened by .5).
Writes assets/dreh/<id>-weg.webp in the units that hangar/drehbild.js reads: 1/6 px of a 768 px cell, 128 is zero."""
import cv2,sys,glob,os,numpy as np
from PIL import Image
here=os.path.dirname(os.path.abspath(__file__))+'/../assets/dreh/';N,C,W,P=64,256,48,.5
if 'schiff' in sys.argv:sys.argv.remove('schiff');here+='../ships/';C,W,P=512,64,.7
def raster():
 global x,y
 y,x=np.mgrid[0:C,0:C].astype(np.float32);x=x-C/2+.5;y=(y-C/2+.5)/P
raster()
def turned(im,a):c,s=np.cos(a),np.sin(a);return cv2.remap(im,(c*x+s*y+C/2-.5).astype(np.float32),((-s*x+c*y)*P+C/2-.5).astype(np.float32),cv2.INTER_LINEAR)
def flat(im):a=im[...,3:].astype(np.float32)/255;g=cv2.cvtColor((im[...,:3]*a+90*(1-a)).astype(np.uint8),cv2.COLOR_RGB2GRAY);return cv2.createCLAHE(3,(6,6)).apply(g)
flow=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);flow.setFinestScale(0);flow.setVariationalRefinementAlpha(30);half=np.pi/N
for f in ([here+q+'.webp' for q in sys.argv[1:]] or [q for q in sorted(glob.glob(here+'*.webp')) if '-weg' not in q]):
 sheet=np.array(Image.open(f).convert('RGBA'))
 if sheet.shape[0]!=sheet.shape[1]:continue
 if sheet.shape[0]!=8*C:C=sheet.shape[0]//8;raster()
 view=lambda i:sheet[i%N//8*C:i%N//8*C+C,i%8*C:i%8*C+C];out=np.full((8*W,8*W,3),128,np.uint8);err=[]
 for i in range(N):
  A,B=turned(view(i),half),turned(view(i+1),-half);v=flow.calc(flat(A),flat(B),None);solid=((A[...,3]>40)|(B[...,3]>40)).astype(np.float32);k=lambda q:cv2.GaussianBlur(q,(0,0),2.2);w=k(solid)+1e-3
  v=np.dstack([k(v[...,j]*solid)/w for j in (0,1)]);r=np.clip(np.round(cv2.resize(v,(W,W),interpolation=cv2.INTER_AREA)*768/C*6+128),0,255).astype(np.uint8);out[i//8*W:i//8*W+W,i%8*W:i%8*W+W,:2]=r
  if i%16==3:
   F=cv2.resize((r.astype(np.float32)-128)/6*C/768,(C,C));px,py=x+C/2-.5,y*P+C/2-.5;a=cv2.remap(A,px-F[...,0]/2,py-F[...,1]/2,1);b=cv2.remap(B,px+F[...,0]/2,py+F[...,1]/2,1);d=lambda p,q:np.abs(p[...,:3].astype(int)-q[...,:3])[(p[...,3]>200)&(q[...,3]>200)].mean();err.append((round(d(view(i),view(i+1)),1),round(d(a,b),1)))
 Image.fromarray(out).save(f[:-5]+'-weg.webp',lossless=True,method=6);print(os.path.basename(f),err,os.path.getsize(f[:-5]+'-weg.webp')//1024,'KB')
