// lux1.h - numbers, noise, textures, materials: the ground floor of lux.cpp
#pragma once
#include "bvh.h"
#include <cstdio>
#include <atomic>
#include <memory>
#include <unordered_map>
using std::min; using std::max;
struct V3{float x,y,z;};
static inline V3 v3(const float*p){return {p[0],p[1],p[2]};}
static inline V3 operator+(V3 a,V3 b){return {a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V3 operator-(V3 a,V3 b){return {a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V3 operator*(V3 a,float s){return {a.x*s,a.y*s,a.z*s};}
static inline V3 operator*(V3 a,V3 b){return {a.x*b.x,a.y*b.y,a.z*b.z};}
static inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V3 cross(V3 a,V3 b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline V3 norm(V3 a){float l=std::sqrt(dot(a,a))+1e-20f;return a*(1.f/l);}
static inline float mx3(V3 a){return max(a.x,max(a.y,a.z));}
static inline float lum(V3 a){return .2126f*a.x+.7152f*a.y+.0722f*a.z;}
static inline float p5(float x){float a=x*x;return a*a*x;}
static inline float sat(float x){return x<0?0:(x>1?1:x);}
static inline float sstep(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3-2*t);}
static inline V3 mix(V3 a,V3 b,float t){return a*(1-t)+b*t;}
// flags of a material: 1 mirror rays, 4 gives and takes no bounced light, 16 gets wet at the edge of the sea
struct Mat{float alb[3],rough,f0,em[3];int type,ntex;float p[4];int atex,rtex,flags,pad;float su,sv,bump,sheen,coat,crough,trans,sss;};
struct Light{int type;float pos[3],dir[3],col[3],cosIn,cosOut,radius,ortho,vol;int res,shadow;float bias,reach2;};
struct Sprite{float pos[3],col[3],size,pad;};
struct Params{
  int W,H,N,T;
  int nv,nvS,nt,ntS;
  const float*pos,*pos2,*nrm,*uv; const int*tri,*tmat;
  int nm; const Mat*mats;
  int nl; const Light*lights;
  int ntex; const unsigned char*const*tex; const int*texwh;      // w, h, number of halvings that follow in the same block
  float cam[3],right[3],up[3],fwd[3],cam2[3],right2[3],up2[3],fwd2[3];
  float tanY,lens,focus;
  float skyTop[3],skyHor[3],skyGnd[3],aoC[3],aoHalf; int aoRes; float aoBias,aoFar;
  float fogCol[3],fogTop[3],fogDen,fogK,fogY0,fogMax;
  float volDen,volK,volY0; int volSteps,volSamples;
  int ns; const Sprite*spr;
  float time,wave,waveScale; int KL,cacheKey;
  float wake[4]; float volTint[3];
  float cloud,cloudScale,sunGlow,sunPow; float sunDir[3]; float skyDirn; float fgDist; float*fg;
  float sunTint[3],volG,volMax,shipR,shipX,shipZ;
  void*bake; int refl; float ambK; int glassK; const float*back; int backW,backH; float adapt; int shoreTex; float shore[4],seaY;   // baked light; mirror rays every so many samples; a picture far behind everything; heights of the land beside the sea (picture, x0 z0 width depth)
};
// ---------- noise ----------
static inline float h2(int x,int y){uint32_t n=(uint32_t)x*374761393u+(uint32_t)y*668265263u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777215.f;}
static inline float vn(float x,float y){float fx=std::floor(x),fy=std::floor(y);int ix=(int)fx,iy=(int)fy;float u=x-fx,v=y-fy;u=u*u*(3-2*u);v=v*v*(3-2*v);
  return (h2(ix,iy)*(1-u)+h2(ix+1,iy)*u)*(1-v)+(h2(ix,iy+1)*(1-u)+h2(ix+1,iy+1)*u)*v;}
static inline float fbm(float x,float y,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*vn(x,y);x=x*2.03f+17.1f;y=y*2.01f+9.7f;a*=.5f;}return s;}
static inline float radinv(int b,uint32_t n){float f=1,r=0;while(n){f/=b;r+=f*(n%b);n/=b;}return r;}
struct Rng{uint32_t s;Rng(uint32_t a){s=a*2654435761u+0x9e3779b9u;s^=s>>15;s*=2246822519u;s^=s>>13;if(!s)s=1;}inline float operator()(){s^=s<<13;s^=s>>17;s^=s<<5;return (s>>8)*(1.f/16777216.f);}};
struct Gam{float t[1026];Gam(){for(int i=0;i<1026;i++)t[i]=std::pow(i/1024.f,2.2f);}inline float operator()(float x)const{x=(x<0?0:x>1?1:x)*1024.f;int i=(int)x;return t[i]+(t[i+1]-t[i])*(x-i);}};static const Gam gam;
// ---------- textures with halvings ----------
typedef float f4 __attribute__((vector_size(16)));typedef uint8_t u84 __attribute__((vector_size(4)));
static inline f4 rd4(const unsigned char*p){u84 a;memcpy(&a,p,4);return __builtin_convertvector(a,f4);}
struct Tx{const unsigned char*lv[12];int w[12],h[12],n;};
static void setTex(const Params&P,std::vector<Tx>&o){o.resize(P.ntex);for(int i=0;i<P.ntex;i++){Tx&t=o[i];int w=P.texwh[3*i],h=P.texwh[3*i+1];t.n=min(12,P.texwh[3*i+2]+1);const unsigned char*p=P.tex[i];for(int k=0;k<t.n;k++){t.lv[k]=p;t.w[k]=w;t.h[k]=h;p+=(size_t)w*h*4;w=max(1,w/2);h=max(1,h/2);}}}
struct Sp{size_t a,b,c,d;float wa,wb,wc,wd;};   // where to read and how much of each: the same for all pictures of one stuff
static inline float ffl(float x){int i=(int)x;return (float)(i-(x<i));}
static inline Sp spot(const Tx&T,int l,float u,float v){const int w=T.w[l],h=T.h[l];u-=ffl(u);v-=ffl(v);float x=u*w-.5f,y=(1-v)*h-.5f;int ix=(int)(x+1)-1,iy=(int)(y+1)-1;float fx=x-ix,fy=y-iy;int x0=ix<0?ix+w:(ix>=w?ix-w:ix),x1=ix+1>=w?ix+1-w:ix+1,y0=iy<0?iy+h:(iy>=h?iy-h:iy),y1=iy+1>=h?iy+1-h:iy+1;const float k=1/255.f;return {4*((size_t)y0*w+x0),4*((size_t)y0*w+x1),4*((size_t)y1*w+x0),4*((size_t)y1*w+x1),(1-fx)*(1-fy)*k,fx*(1-fy)*k,(1-fx)*fy*k,fx*fy*k};}
static inline f4 rdt(const Tx&T,int l,const Sp&s){const unsigned char*t=T.lv[l];return rd4(t+s.a)*s.wa+rd4(t+s.b)*s.wb+rd4(t+s.c)*s.wc+rd4(t+s.d)*s.wd;}
static inline int lim(const Tx&T,int l){return l<0?0:l>=T.n?T.n-1:l;}
static inline f4 lin4(f4 x){return x*(x*(x*.305306011f+.682171111f)+.012522878f);}   // screen value to light
static inline void smp(const Tx&T,int l,float u,float v,float*o){l=lim(T,l);f4 q=rdt(T,l,spot(T,l,u,v));o[0]=q[0];o[1]=q[1];o[2]=q[2];}
static inline float fexp(float x){x=max(x*1.44269504f,-120.f);float f=ffl(x),r=x-f;int32_t e=((int32_t)f+127)<<23;float p;memcpy(&p,&e,4);return p*((((.0136976f*r+.0516903f)*r+.2416384f)*r+.6929665f)*r+1.f);}
static inline float flog2(float x){uint32_t i;memcpy(&i,&x,4);int e=(int)(i>>23)-127;i=(i&0x7fffff)|0x3f800000;float m;memcpy(&m,&i,4);return e+(-.33582878f*m+2.f)*m-1.65871022f;}
static inline V3 texc(const Tx&T,int l,float u,float v){l=lim(T,l);f4 q=lin4(rdt(T,l,spot(T,l,u,v)));return {q[0],q[1],q[2]};}
// ---------- the sky that is seen, and the sky that lights ----------
static inline V3 glow(const Params&P,V3 d){float s=dot(d,v3(P.sunDir));if(s<=0||(P.sunTint[0]+P.sunTint[1]+P.sunTint[2])<=0)return {0,0,0};float a=s*s;a=a*s;float b=a*a*a*a;b=b*b;return v3(P.sunTint)*((.42f*a+.95f*b)*fexp(-1.1f*max(0.f,d.y)));}
static inline V3 envs(const Params&P,V3 d){float t=sat(d.y*1.6f+.05f);V3 c=mix(v3(P.fogCol),v3(P.fogTop),sstep(0,1,t)); if(d.y<0)c=mix(c,v3(P.skyGnd),sat(-d.y*3)); if(P.sunGlow>0){float s=dot(d,v3(P.sunDir));if(s>0)c=c*(1+P.sunGlow*s*s*s);}return c+glow(P,d);}
static inline V3 backpic(const Params&P,V3 d){float u=std::atan2(d.x,-d.z)*.1591549f+.5f,v=.5f-std::asin(max(-1.f,min(1.f,d.y)))*.3183099f;float x=u*P.backW-.5f,y=v*P.backH-.5f;int ix=(int)std::floor(x),iy=(int)std::floor(y);float fx=x-ix,fy=y-iy;auto g=[&](int a,int b){a=(a%P.backW+P.backW)%P.backW;b=max(0,min(P.backH-1,b));return v3(P.back+3*((size_t)b*P.backW+a));};return (g(ix,iy)*(1-fx)+g(ix+1,iy)*fx)*(1-fy)+(g(ix,iy+1)*(1-fx)+g(ix+1,iy+1)*fx)*fy;}
static inline V3 envc(const Params&P,V3 d){if(P.back)return backpic(P,d);float t=sat(d.y*1.6f+.05f);V3 c=mix(v3(P.fogCol),v3(P.fogTop),sstep(0,1,t)); if(d.y<0)c=mix(c,v3(P.skyGnd),sat(-d.y*3));
  if(P.sunGlow>0){float s=dot(d,v3(P.sunDir));if(s>0)c=c*(1+P.sunGlow*std::pow(s,P.sunPow));}
  if(P.cloud>0&&d.y>.005f){float k=P.cloudScale/(d.y+.10f);float a=fbm(d.x*k+P.time*.003f+11,d.z*k*.55f+5,5);c=c*(1+P.cloud*2*(a-.48f)*sstep(0,.16f,d.y));V3 g=glow(P,d);return c+g*(1+P.cloud*1.6f*(a-.48f)*sstep(0,.16f,d.y));}
  return c+glow(P,d);}
static inline V3 skyl(const Params&P,V3 d){if(d.y<0)return v3(P.skyGnd);V3 c=mix(v3(P.skyHor),v3(P.skyTop),sat(d.y*1.2f));if(P.skyDirn>0){float g=dot(d,v3(P.sunDir));c=c*((1-P.skyDirn*.45f)+P.skyDirn*2.2f*(g>0?g*g*std::sqrt(g):0.f));}return c;}
static inline float fogT(const Params&P,V3 a,V3 b,float&d){V3 v=b-a;d=std::sqrt(dot(v,v));float ya=a.y-P.fogY0,yb=b.y-P.fogY0;float k=P.fogK,I;
  float dy=yb-ya; if(k<1e-5f)I=1;else{ya=max(ya,-20.f);yb=max(yb,-20.f);float ea=fexp(-k*ya),eb=fexp(-k*yb);I=std::fabs(dy*k)<1e-3f?ea:(ea-eb)/(k*dy);if(I<0)I=-I;I=min(I,4.f);}
  float od=P.fogDen*d*I;return fexp(-od);}
template<class F> static void par(int T,int n,int chunk,F f){std::atomic<int>q(0);auto w=[&](int t){for(;;){int a=q.fetch_add(chunk);if(a>=n)break;f(a,min(n,a+chunk),t);}};if(T<=1){w(0);return;}std::vector<std::thread>th;for(int t=0;t<T;t++)th.emplace_back(w,t);for(auto&t:th)t.join();}
