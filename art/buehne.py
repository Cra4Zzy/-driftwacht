"""python3 art/buehne.py   blue projection room behind the turning models: assets/konsole/buehne.webp"""
import numpy as np,cv2,os
from PIL import Image
W,H,S=546,504,3;w,h=W*S,H*S;hy,cx=.40*h,w/2;r=np.random.default_rng(5)
line=np.zeros((h,w),np.float32)
def draw(im,P,k,t):cv2.polylines(im,[np.round(np.array(P)*16).astype(np.int32)],False,float(k),t,cv2.LINE_AA,4)
# room: floor and ceiling grids that sag towards the middle, meeting at a soft horizon
def at(x,z,up=0):
 d=np.exp(-((x/2.6)**2+((z-3.4)/2.0)**2));y=(1.0+.55*d) if not up else -(1.05+.25*d);return cx+x/z*w*.62,hy+y/z*h*.98
for up in (0,1):
 for i in range(-22,23):
  P=[at(i*.5,z,up) for z in np.geomspace(1.0,14,70)];draw(line,P,1.0 if i%4==0 else .52,4 if i%4==0 else 2)
 for j,z in enumerate(np.arange(1.0,14,.5)):P=[at(x,z,up) for x in np.linspace(-14,14,120)];draw(line,P,1.0 if j%4==0 else .52,4 if j%4==0 else 2)
y,x=np.mgrid[0:h,0:w].astype(np.float32);u=(x-cx)/w;v=(y-hy)/h
depth=np.clip(np.abs(v)/.42,0,1)**.8;line*=(.10+.75*depth)*np.where(v<0,.42,1)
small=lambda im,q:cv2.resize(cv2.GaussianBlur(cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),q),(w,h))
glow=small(line,3)*1.5+small(line,12)*1.7
# light platform under the model
ring=np.zeros((h,w),np.float32);py=.70*h
for a,k,t in ((.36,1,6),(.335,.5,2),(.27,.6,3),(.40,.35,2)):cv2.ellipse(ring,(int(cx),int(py)),(int(a*w),int(a*w*.30)),0,0,360,float(k),t,cv2.LINE_AA)
for i in range(72):
 c,s=np.cos(i*np.pi/36),np.sin(i*np.pi/36);q=.345 if i%6 else .30;cv2.line(ring,(int(cx+q*w*c),int(py+q*w*.30*s)),(int(cx+.36*w*c),int(py+.36*w*.30*s)),.8 if i%6==0 else .4,3 if i%6==0 else 2,cv2.LINE_AA)
rg=small(ring,3)*1.6+small(ring,14)*2.4;beam=np.exp(-(u/.24)**2)*np.clip((py-y)/(py-.05*h),0,1)*np.clip((y-.02*h)/(.4*h),0,1)*.16*(y<py)
haze=np.exp(-((u/.55)**2+(v/.20)**2))*.55+np.exp(-((u/.42)**2+((y-py)/(.16*h))**2))*.34
stars=np.zeros((h,w),np.float32)
for _ in range(120):cv2.circle(stars,(int(r.uniform(0,w)),int(r.uniform(0,h))),int(r.uniform(1,4)),float(r.uniform(.1,.7)),-1,cv2.LINE_AA)
stars=small(stars,1.2)*.8+stars*.35
C=lambda r_,g,b:np.array([r_,g,b],np.float32)
im=C(.006,.018,.040)+(haze[...,None])*C(.02,.17,.42)+line[...,None]*C(.10,.52,.95)+glow[...,None]*C(.01,.24,.62)+(ring*.9)[...,None]*C(.45,.90,1)+rg[...,None]*C(.02,.36,.80)+beam[...,None]*C(.12,.55,1)+stars[...,None]*C(.4,.8,1)
im*=(1-.62*np.clip((u/.62)**2+(((y/h)-.5)/.62)**2,0,1))[...,None];im=1-np.exp(-im*1.5)
Image.fromarray((np.clip(im,0,1)**(1/1.12)*255).astype(np.uint8)).resize((W*2,H*2),Image.LANCZOS).save(os.path.dirname(os.path.abspath(__file__))+'/../assets/konsole/buehne.webp',quality=86,method=6)
