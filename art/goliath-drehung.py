"""python3 art/goliath-drehung.py   smooth turning of the Goliath in the hangar
The ship exists only as 64 printed views. This finds out where every point moves from one view to the next.
Writes assets/ships/k2-weg.webp: 8 x 8 cells of 96 px, red and green hold what is left of the way after
the plain turn on the ground plane, 128 is zero, one step is 1/6 px of a 768 px cell."""
import cv2,sys,numpy as np
from PIL import Image
N,C,STEP=64,768,6;pages=[np.array(Image.open('assets/ships/k2-bare-%d.webp'%g).convert('RGBA')) for g in range(4)]
def view(i):i%=N;q=i%16;return pages[i//16][q//4*C:q//4*C+C,q%4*C:q%4*C+C]
y,x=np.mgrid[0:C,0:C].astype(np.float32);x=x-C/2+.5;y=(y-C/2+.5)/.7
def turned(im,a):
 """The view turned clockwise by a on the ground plane."""
 c,s=np.cos(a),np.sin(a);return cv2.remap(im,(c*x+s*y+C/2-.5).astype(np.float32),((-s*x+c*y)*.7+C/2-.5).astype(np.float32),cv2.INTER_LINEAR)
def flat(im):
 a=im[...,3:].astype(np.float32)/255;g=cv2.cvtColor((im[...,:3]*a+90*(1-a)).astype(np.uint8),cv2.COLOR_RGB2GRAY);return cv2.createCLAHE(3,(8,8)).apply(cv2.GaussianBlur(g,(0,0),1.1))
flow=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);flow.setFinestScale(1);flow.setVariationalRefinementAlpha(40)
half=np.pi/N;out=np.full((768,768,3),128,np.uint8);err=[]
for i in range(N):
 A,B=turned(view(i),half),turned(view(i+1),-half);f=flow.calc(flat(A),flat(B),None)
 solid=((A[...,3]>40)|(B[...,3]>40)).astype(np.float32);k=lambda v:cv2.GaussianBlur(v,(0,0),5);w=k(solid)+1e-3;f=np.dstack([k(f[...,j]*solid)/w for j in (0,1)])
 r=np.clip(np.round(cv2.resize(f,(96,96),interpolation=cv2.INTER_AREA)*STEP+128),0,255).astype(np.uint8);out[i//8*96:i//8*96+96,i%8*96:i%8*96+96,:2]=r
 if i%8==0:
  F=cv2.resize((r.astype(np.float32)-128)/STEP,(C,C));px,py=x+C/2-.5,y*.7+C/2-.5;a=cv2.remap(A,px-F[...,0]/2,py-F[...,1]/2,1);b=cv2.remap(B,px+F[...,0]/2,py+F[...,1]/2,1)
  d=lambda p,q:np.abs(p[...,:3].astype(int)-q[...,:3])[(p[...,3]>200)&(q[...,3]>200)].mean();err.append((round(d(view(i),view(i+1)),1),round(d(A,B),1),round(d(a,b),1),round(float(np.abs(f).max()),1)))
  if i==8:Image.fromarray(np.hstack([((view(i).astype(int)+view(i+1))//2).astype(np.uint8)[150:620,120:660],((a.astype(int)+b)//2).astype(np.uint8)[150:620,120:660]])).save('/home/claude/dw/weg.png')
print('difference overlaid / turned / moved, longest way:',*err,sep='\n');Image.fromarray(out).save('assets/ships/k2-weg.webp',lossless=True,method=6)
if 'rein' in sys.argv: # once: clear the grain of the prints with the help of their neighbours
 rest=lambda i:cv2.resize((out[i%N//8*96:i%N//8*96+96,i%N%8*96:i%N%8*96+96,:2].astype(np.float32)-128)/STEP,(C,C));clean=[g.copy() for g in pages];ax,ay=x+C/2-.5,y*.7+C/2-.5
 def bring(i,j):
  """View j moved onto view i, one step away."""
  d=1 if j>i else -1;mid=turned(view(j),-d*half);F=rest(min(i,j))*d;mid=cv2.remap(mid,ax+F[...,0],ay+F[...,1],cv2.INTER_CUBIC);return turned(mid,-d*half)
 for i in range(N):
  base=view(i).astype(np.float32);soft=cv2.GaussianBlur(base,(0,0),1.6);s,w=base.copy(),np.ones((C,C,1),np.float32)
  for j in (i-1,i+1):
   q=bring(i,j).astype(np.float32);d=np.abs(cv2.GaussianBlur(q,(0,0),1.6)-soft).max(2,keepdims=True);k=np.exp(-(d/20)**2);s+=q*k;w+=k
  s/=w;s[...,:3]+=.55*(s[...,:3]-cv2.GaussianBlur(s[...,:3],(0,0),1.2));s[...,3]=base[...,3];q=i%16;clean[i//16][q//4*C:q//4*C+C,q%4*C:q%4*C+C]=np.clip(s,0,255)
 for g in range(4):Image.fromarray(clean[g]).save('assets/ships/k2-bare-%d.webp'%g,quality=90,method=5)
 Image.fromarray(np.hstack([pages[0][170:470,150:620],clean[0][170:470,150:620]])).save('/home/claude/dw/rein.png')
