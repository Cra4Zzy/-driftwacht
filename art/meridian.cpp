// Build the 4x game texture from straight RGBA (1536 x 1024, 8 bit).
// convert assets/orion/meridian-1536.webp -depth 8 rgba:- | ./meridian | convert -size 6144x4096 -depth 8 rgba:- -quality 94 assets/orion/meridian-6144.webp
#include <algorithm>
#include <cmath>
#include <cstdio>
using namespace std;
constexpr int W=1536,H=1024,R=4;
using Byte=unsigned char;
Byte src[H][W][4],row[W*R][4];
float l[H][W],grad[H][W][2];
float weight(float x){
 x=abs(x);
 return x<1?1+x*x*(1.55f*x-2.55f):-.55f*(x-1)*(x-2)*(x-2);
}
int main(){
 if(fread(src,1,sizeof(src),stdin)!=sizeof(src))return 1;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  auto p=src[y][x];
  l[y][x]=(.25f*p[0]+.625f*p[1]+.125f*p[2])*p[3]/255;
 }
 for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){
  grad[y][x][0]=l[y][x+1]-l[y][x-1];
  grad[y][x][1]=l[y+1][x]-l[y-1][x];
 }
 for(int j=0;j<H*R;j++){
  float v=(j+.5f)/R-.5f;
  int b=floor(v);
  for(int i=0;i<W*R;i++){
   float u=(i+.5f)/R-.5f;
   int a=floor(u);
   float xx=0,xy=0,yy=0,k=0,m=0,lo=255,hi=0;
   // Estimate the dominant edge direction, reducing sharpening at corners.
   for(int q=b-1;q<=b+2;q++)for(int p=a-1;p<=a+2;p++){
    int x=clamp(p,0,W-1),y=clamp(q,0,H-1);
    float dx=p-u,dy=q-v,t=1/(.4f+dx*dx+dy*dy);t*=t;
    float gx=grad[y][x][0],gy=grad[y][x][1];
    xx+=t*gx*gx;xy+=t*gx*gy;yy+=t*gy*gy;
    m+=l[y][x]*t;k+=t;
    lo=min(lo,l[y][x]);hi=max(hi,l[y][x]);
   }
   float d=hypotf(xx-yy,2*xy),strength=d/(xx+yy+180);
   float nx=(1+(xx-yy)/(d+.01f))*.5f,ny=1-nx,nxy=xy/(d+.01f);
   float val[4]={},sum=0;
   for(int q=b-1;q<=b+2;q++)for(int p=a-1;p<=a+2;p++){
    auto c=src[clamp(q,0,H-1)][clamp(p,0,W-1)];
    float dx=p-u,dy=q-v;
    float t=weight(dx)*weight(dy);
    float n=dx*dx*nx+dy*dy*ny+2*nxy*dx*dy;
    float r2=1.09f*(dx*dx+dy*dy)+5.2f*n;
    float curve=expf(-r2);
    t+=strength*(curve-t);
    sum+=t;
    val[3]+=c[3]*t;
    for(int z=0;z<3;z++)val[z]+=c[z]*c[3]*t;
   }
   auto out=row[i];
   float alpha=clamp(val[3]/sum,0.f,255.f);
   out[3]=roundf(alpha);
   if(!out[3]){out[0]=out[1]=out[2]=0;continue;}
   float light=(.25f*val[0]+.625f*val[1]+.125f*val[2])/val[3];
   float boost=clamp((light-m/k)*.68f,-13.f,16.f);
   float change=(clamp(light+boost,lo-2,hi+3)-light)*alpha/255;
   for(int z=0;z<3;z++)out[z]=roundf(clamp(val[z]/val[3]+change,0.f,255.f));
  }
  if(fwrite(row,1,sizeof(row),stdout)!=sizeof(row))return 2;
 }
}
