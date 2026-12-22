// Build from repo root:
// g++ -O3 -ffast-math -fopenmp -std=c++17 art/blast.cpp -o /tmp/blast
// /tmp/blast | ffmpeg -f rawvideo -pix_fmt rgba -s 2560x1600 -i - -frames:v 1 -c:v libwebp -quality 91 assets/npc/blast.webp
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <random>
using namespace std;
constexpr int sizePx=320, cols=8, frames=40;
unsigned char atlas[frames*sizePx*sizePx*4];
float field[64*64*64];
float sat(float v){return clamp(v,0.f,1.f);}
float smooth(float v){v=sat(v);return v*v*(3-2*v);}
float mix(float a,float b,float w){return a+(b-a)*w;}
float noise(float x,float y,float z){
 int i=floorf(x),j=floorf(y),k=floorf(z);
 float u=smooth(x-i),v=smooth(y-j),w=smooth(z-k);
 auto row=[&](int a,int b){
  int base=((b&63)*64+(a&63))*64;
  return mix(field[base+(i&63)],field[base+((i+1)&63)],u);
 };
 return mix(mix(row(j,k),row(j+1,k),v),mix(row(j,k+1),row(j+1,k+1),v),w);
}
float turbulence(float x,float y,float z){
 float sum=0,amp=.58;
 for(int i=0;i<5;i++){
  sum+=amp*noise(x,y,z);
  float old=x;
  x=y*2.08+17;y=z*2.08+5;z=old*2.08;
  amp*=.57;
 }
 return sum;
}
struct Cloud {float x,y,z,r,fire;};
struct Pixel {
 float r=0,g=0,b=0,a=0;
 void add(float R,float G,float B,float alpha){
  r+=R*alpha;g+=G*alpha;b+=B*alpha;a+=sat(alpha)*(1-a);
 }
};
float sq(float x){return x*x;}
void render(int f){
 mt19937 rng(1701);
 auto rnd=[&](){return float(rng())/rng.max();};
 const float t=(f+.45f)/frames,expansion=.055f+.945f*(1-expf(-4.3f*t));
 const float cool=smooth((t-.35f)/.44f),fade=1-smooth((t-.58f)/.42f);
 Pixel pixels[sizePx][sizePx];
 // Orthographic volume. Outer pockets stay incandescent after the core cools.
 const Cloud lobes[]={{0,0,.1,.49,.13},{-.39,.04,0,.31,1},{.39,-.09,.03,.29,1},
  {.07,.42,.01,.31,.98},{-.21,-.37,-.1,.26,.81},{.08,-.28,.2,.24,.15},
  {-.2,.24,-.19,.25,.6},{.31,.24,.1,.23,.78}};
 for(int j=0;j<sizePx;j++)for(int i=0;i<sizePx;i++){
  auto &p=pixels[j][i];
  float x=(i-159.5f)/160,y=(j-159.5f)/160;
  float u=x/expansion,v=(y+.075f*t*t)/expansion;
  float rad=hypotf(u,v);
  if(rad>1.16f)continue;
  for(int iz=25;iz>=-25&&p.a<.993f;iz--){
   float z=iz*.025f;
   float d=-10,heat=0;
   for(auto l:lobes){
    float q=1-(sq(u-l.x)+sq(v-l.y)+sq(z-l.z))/sq(l.r);
    if(q>d){d=q;heat=l.fire;}
   }
   if(d<-.94f)continue;
   float n=turbulence(7*u+2*t,7*v+3*t,7*z-t);
   float density=sat((d+n*1.35f)*1.25f);
   if(!density)continue;
   float ash=turbulence(14*u-2*t,14*v+4*t,14*z+6*t);
   float hot=sat(.26f+.71f*heat+.73f*n+ash*.52f+.6f*expf(-9*t)-cool*1.12f-.19f*sat(t*4));
   float a=(1-p.a)*density*(.24f+.15f*hot);
   float smoke=.075f+.068f*(ash+.6f)+.036f*z;
   p.r+=a*(smoke+1.32f*smooth((hot-.05f)*2.1f));
   p.g+=a*(smoke*.78f+1.14f*powf(hot,1.66f));
   p.b+=a*(smoke*.68f+powf(hot,3.8f));
   p.a+=a;
  }
  p.a*=fade;p.r*=fade;p.g*=fade;p.b*=fade;
  float bloom=expf(-rad*rad*3.4f)*(.086f+.74f*expf(-t*13))*(1-cool);
  p.add(1,.46,.12,bloom);
 }
 // Ejecta retain hot tips as the trails cool and contract.
 for(int i=0;i<310;i++){
  float angle=rnd()*6.283185f,start=rnd()*.16f;
  float life=.67f+.32f*rnd(),age=sat((t-start)/life);
  float speed=(i<165?.68f+.28f*rnd():.12f+.55f*rnd());
  float dist=151*speed*(1-expf(-3.7f*age));
  float len=(i<165?6+27*rnd():2+7*rnd())*smooth(age*6)*(1-smooth((age-.41f)*3));
  float radius=.55f+1.92f*rnd(),shine=.5f+.5f*rnd();
  float dx=cosf(angle),dy=sinf(angle);
  if(t<=start||age>=1)continue;
  float power=shine*(1-smooth((age-.72f)/.28f))*(1+1.15f*smooth((age-.5f)*4));
  for(float l=0;l<=len;l+=1.25f){
   float X=160+(dist-l)*dx,Y=160+(dist-l)*dy;
   float tail=1-l/(len+1);
   for(int y=int(Y)-5;y<=int(Y)+5;y++)for(int x=int(X)-5;x<=int(X)+5;x++){
    float q=(sq(X-x)+sq(Y-y))/sq(radius);
    float bright=(expf(-q)+.08f*expf(-q*.19f))*power*tail*tail*(i<165?.59f:.33f);
    pixels[y][x].add(1,.48f+.28f*tail,.23f+.29f*tail,bright);
   }
  }
 }
 for(int j=0;j<sizePx;j++)for(int i=0;i<sizePx;i++){
  auto p=pixels[j][i];
  int offset=4*((f/cols*sizePx+j)*cols*sizePx+f%cols*sizePx+i);
  float k=255/max(.0001f,p.a);
  atlas[offset]=min(255.f,k*p.r);atlas[offset+1]=min(255.f,k*p.g);
  atlas[offset+2]=min(255.f,k*p.b);atlas[offset+3]=255*sat(p.a);
 }
}
int main(){
 mt19937 rng(815);
 for(float &v:field)v=2.f*rng()/rng.max()-1;
 #pragma omp parallel for schedule(dynamic)
 for(int f=0;f<frames;f++)render(f);
 fwrite(atlas,1,sizeof atlas,stdout);
}
