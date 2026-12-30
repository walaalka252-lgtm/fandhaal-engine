// Small CPU renderer for the look-dev clip: accumulation rasteriser with depth of field, motion blur,
// soft shadows, sky occlusion, height fog and lamp cones in haze.
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <vector>
#include <thread>
#include <algorithm>
#include <mutex>
#include <memory>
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
static inline float p5(float x){float a=x*x;return a*a*x;}
static inline float sat(float x){return x<0?0:(x>1?1:x);}
static inline float sstep(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3-2*t);}
static inline V3 mix(V3 a,V3 b,float t){return a*(1-t)+b*t;}

struct Mat{float alb[3],rough,f0,em[3];int type,ntex;float p[4];};
struct Light{int type;float pos[3],dir[3],col[3],cosIn,cosOut,radius,ortho,vol;int res,shadow;float bias,reach2;};
struct Sprite{float pos[3],col[3],size,pad;};
struct Params{
  int W,H,N,T;
  int nv,nvS,nt,ntS;
  const float*pos,*pos2,*nrm,*uv; const int*tri,*tmat;
  int nm; const Mat*mats;
  int nl; const Light*lights;
  int ntex; const unsigned char*const*tex; const int*texwh;
  float cam[3],right[3],up[3],fwd[3],cam2[3],right2[3],up2[3],fwd2[3];
  float tanY,lens,focus;
  float skyTop[3],skyHor[3],skyGnd[3],skyCenter[3],skyHalf; int skyRes; float skyBias;
  float fogCol[3],fogTop[3],fogDen,fogK,fogY0,fogMax;
  float volDen,volK,volY0; int volSteps,volSamples;
  int ns; const Sprite*spr;
  float time,wave,waveScale; int KL,cacheKey;
  float wake[4]; float volTint[3];
  float cloud,cloudScale,sunGlow,sunPow; float sunDir[3]; float skyDirn; float fgDist; float*fg;
  float sunTint[3],volG,volMax,shipR,shipX,shipZ;   // warm glow around the sun, sun shafts, ship mirrored in damp stone
};

// ---------- noise ----------
static inline float h2(int x,int y){uint32_t n=(uint32_t)x*374761393u+(uint32_t)y*668265263u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777215.f;}
static inline float vn(float x,float y){float fx=std::floor(x),fy=std::floor(y);int ix=(int)fx,iy=(int)fy;float u=x-fx,v=y-fy;u=u*u*(3-2*u);v=v*v*(3-2*v);
  return (h2(ix,iy)*(1-u)+h2(ix+1,iy)*u)*(1-v)+(h2(ix,iy+1)*(1-u)+h2(ix+1,iy+1)*u)*v;}
static inline float fbm(float x,float y,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*vn(x,y);x=x*2.03f+17.1f;y=y*2.01f+9.7f;a*=.5f;}return s;}
static float radinv(int b,uint32_t n){float f=1,r=0;while(n){f/=b;r+=f*(n%b);n/=b;}return r;}

// ---------- rasteriser ----------
struct Vtx{float x,y,w,k;};
struct Buf{int W,H;std::vector<float>z;std::vector<int>id;
  void init(int w,int h,bool ids){W=w;H=h;z.resize((size_t)w*h);if(ids)id.resize((size_t)w*h);}
  void clear(){std::fill(z.begin(),z.end(),0.f);if(!id.empty())std::fill(id.begin(),id.end(),-1);} };
static const float NEARW=0.05f;
static inline void rasterTri(Buf&B,const Vtx&a,const Vtx&b,const Vtx&c,int id){
  if(a.w<NEARW&&b.w<NEARW&&c.w<NEARW)return;
  int W=B.W,H=B.H;int x0,x1,y0,y1;
  if(a.w>=NEARW&&b.w>=NEARW&&c.w>=NEARW){
    float ia=1/a.w,ib=1/b.w,ic=1/c.w;
    float ax=a.x*ia,ay=a.y*ia,bx=b.x*ib,by=b.y*ib,cx=c.x*ic,cy=c.y*ic;
    float mnx=min(ax,min(bx,cx)),mxx=max(ax,max(bx,cx)),mny=min(ay,min(by,cy)),mxy=max(ay,max(by,cy));
    if(mxx<0||mxy<0||mnx>W||mny>H)return;
    x0=max(0,(int)std::ceil(mnx-.5f));x1=min(W-1,(int)std::floor(mxx-.5f));
    y0=max(0,(int)std::ceil(mny-.5f));y1=min(H-1,(int)std::floor(mxy-.5f));
    if(x0>x1||y0>y1)return;
  }else{ // clip against the near plane only to find the screen bounds
    const Vtx*q[3]={&a,&b,&c};float mnx=1e30f,mxx=-1e30f,mny=1e30f,mxy=-1e30f;auto add=[&](float x,float y,float w){float iw=1/w,X=x*iw,Y=y*iw;mnx=min(mnx,X);mxx=max(mxx,X);mny=min(mny,Y);mxy=max(mxy,Y);};
    for(int i=0;i<3;i++){const Vtx&p=*q[i],&r=*q[(i+1)%3];if(p.w>=NEARW)add(p.x,p.y,p.w);if((p.w>=NEARW)!=(r.w>=NEARW)){float t=(NEARW-p.w)/(r.w-p.w);add(p.x+(r.x-p.x)*t,p.y+(r.y-p.y)*t,NEARW);}}
    if(mxx<0||mxy<0||mnx>W||mny>H)return;
    x0=(int)max(0.f,std::ceil(max(mnx,-1.f)-.5f));x1=(int)min((float)W-1,std::floor(min(mxx,W+1.f)-.5f));y0=(int)max(0.f,std::ceil(max(mny,-1.f)-.5f));y1=(int)min((float)H-1,std::floor(min(mxy,H+1.f)-.5f));
    if(x0>x1||y0>y1)return;
  }
  double a0=(double)b.y*c.w-(double)c.y*b.w,b0=(double)c.x*b.w-(double)b.x*c.w,c0=(double)b.x*c.y-(double)c.x*b.y;
  double a1=(double)c.y*a.w-(double)a.y*c.w,b1=(double)a.x*c.w-(double)c.x*a.w,c1=(double)c.x*a.y-(double)a.x*c.y;
  double a2=(double)a.y*b.w-(double)b.y*a.w,b2=(double)b.x*a.w-(double)a.x*b.w,c2=(double)a.x*b.y-(double)b.x*a.y;
  double det=a.x*a0+a.y*b0+a.w*c0; if(std::fabs(det)<1e-12)return; double s=1/det;
  double X=x0+.5,Y=y0+.5;
  double e0=(a0*X+b0*Y+c0)*s,e1=(a1*X+b1*Y+c1)*s,e2=(a2*X+b2*Y+c2)*s;
  float dx0=a0*s,dx1=a1*s,dx2=a2*s; double dy0=b0*s,dy1=b1*s,dy2=b2*s;
  float ka=a.k,kb=b.k,kc=c.k,dzx=dx0*ka+dx1*kb+dx2*kc;
  int n=x1-x0+1;
  for(int y=y0;y<=y1;y++,e0+=dy0,e1+=dy1,e2+=dy2){
    int lo=0,hi=n-1;
    if(n>12){const double E[3]={e0,e1,e2};const float D[3]={dx0,dx1,dx2};bool empty=false;
      for(int q=0;q<3;q++){if(D[q]>0){double t=-E[q]/D[q];if(t>lo)lo=(int)min(t,(double)n);}else if(D[q]<0){double t=-E[q]/D[q];if(t<hi)hi=t<0?-1:(int)t+1;}else if(E[q]<0)empty=true;}
      if(hi>n-1)hi=n-1;if(empty||lo>hi)continue;}
    float f0=e0+dx0*(double)lo,f1=e1+dx1*(double)lo,f2=e2+dx2*(double)lo,fz=(float)((e0+dx0*(double)lo)*ka+(e1+dx1*(double)lo)*kb+(e2+dx2*(double)lo)*kc);
    const int nn=hi-lo+1;
    float*__restrict z=&B.z[(size_t)y*W+x0+lo];
    if(!B.id.empty()){int*__restrict di=&B.id[(size_t)y*W+x0+lo];
      #pragma GCC ivdep
      for(int i=0;i<nn;i++){float g0=f0+dx0*i,g1=f1+dx1*i,g2=f2+dx2*i,zz=fz+dzx*i;bool in=(g0>=0)&(g1>=0)&(g2>=0)&(zz>z[i]);z[i]=in?zz:z[i];di[i]=in?id:di[i];}
    }else{
      #pragma GCC ivdep
      for(int i=0;i<nn;i++){float g0=f0+dx0*i,g1=f1+dx1*i,g2=f2+dx2*i,zz=fz+dzx*i;bool in=(g0>=0)&(g1>=0)&(g2>=0)&(zz>z[i]);z[i]=in?zz:z[i];}
    }
  }
}
static void drawRange(Buf&B,const std::vector<Vtx>&vt,const int*tri,const int*tmat,const Mat*m,int t0,int t1,bool shadow){
  for(int t=t0;t<t1;t++){ int ty=m[tmat[t]].type; if(shadow){if(ty==9||ty==3)continue;}else if(ty==10)continue;   // type 10: casts shadows, not seen by the camera
    rasterTri(B,vt[tri[3*t]],vt[tri[3*t+1]],vt[tri[3*t+2]],t);} }

struct Basis{V3 o,x,y,z;float s;/*tan or 1/half*/bool persp;float D;};
static Basis basisDir(V3 o,V3 z){V3 u=std::fabs(z.y)<.95f?V3{0,1,0}:V3{1,0,0};V3 x=norm(cross(z,u)),y=cross(x,z);return {o,x,y,z,1,true,0};}
static inline Vtx projL(const Basis&b,V3 p,int R){V3 d=p-b.o;float X=dot(d,b.x),Y=dot(d,b.y),Z=dot(d,b.z);
  if(b.persp){float h=R*.5f;return {h*(X/b.s+Z),h*(Y/b.s+Z),Z,1.f};}
  float h=R*.5f;return {h*(X/b.s+1),h*(Y/b.s+1),1.f,b.D-Z};}

struct Cache{int key=-1;std::vector<std::vector<float>>sky,lt;};
static Cache G;

struct Chunk{int a,b;V3 c;float r;};
static void chunks(const Params&P,const std::vector<V3>&wp,int t0,int t1,std::vector<Chunk>&o){o.clear();for(int a=t0;a<t1;a+=256){int b=min(t1,a+256);V3 mn{1e9,1e9,1e9},mx{-1e9,-1e9,-1e9};for(int t=a;t<b;t++)for(int k=0;k<3;k++){V3 p=wp[P.tri[3*t+k]];mn={min(mn.x,p.x),min(mn.y,p.y),min(mn.z,p.z)};mx={max(mx.x,p.x),max(mx.y,p.y),max(mx.z,p.z)};}V3 c=(mn+mx)*.5f,h=(mx-mn)*.5f;o.push_back({a,b,c,std::sqrt(dot(h,h))});}}
static void drawChunks(Buf&B,const std::vector<Vtx>&vt,const Params&P,const std::vector<Chunk>&ch,const Basis&b){
  for(auto&c:ch){if(b.persp){V3 d=c.c-b.o;float z=dot(d,b.z);if(z<-c.r)continue;float lat=std::sqrt(max(0.f,dot(d,d)-z*z));if(lat>max(0.f,z)*b.s*1.42f+c.r*(1+b.s))continue;}
    else{V3 d=c.c-b.o;if(std::fabs(dot(d,b.x))>b.s+c.r||std::fabs(dot(d,b.y))>b.s+c.r)continue;}
    drawRange(B,vt,P.tri,P.tmat,P.mats,c.a,c.b,true);}}
struct Cam{V3 o,r,u,f;};
static inline V3 lerp3(const float*a,const float*b,float t){return {a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t};}

static inline V3 glow(const Params&P,V3 d){float s=dot(d,v3(P.sunDir));if(s<=0||(P.sunTint[0]+P.sunTint[1]+P.sunTint[2])<=0)return {0,0,0};float a=s*s;a=a*s;float b=a*a*a*a;b=b*b;return v3(P.sunTint)*((.42f*a+.95f*b)*std::exp(-1.1f*max(0.f,d.y)));}
static inline V3 envs(const Params&P,V3 d){float t=sat(d.y*1.6f+.05f);V3 c=mix(v3(P.fogCol),v3(P.fogTop),sstep(0,1,t)); if(d.y<0)c=mix(c,v3(P.skyGnd),sat(-d.y*3)); if(P.sunGlow>0){float s=dot(d,v3(P.sunDir));if(s>0)c=c*(1+P.sunGlow*s*s*s);}return c+glow(P,d);}
static inline V3 envc(const Params&P,V3 d){float t=sat(d.y*1.6f+.05f);V3 c=mix(v3(P.fogCol),v3(P.fogTop),sstep(0,1,t)); if(d.y<0)c=mix(c,v3(P.skyGnd),sat(-d.y*3));
  if(P.sunGlow>0){float s=dot(d,v3(P.sunDir));if(s>0)c=c*(1+P.sunGlow*std::pow(s,P.sunPow));}   // the brighter side of an overcast sky
  if(P.cloud>0&&d.y>.005f){float k=P.cloudScale/(d.y+.10f);float a=fbm(d.x*k+P.time*.003f+11,d.z*k*.55f+5,5);c=c*(1+P.cloud*2*(a-.48f)*sstep(0,.16f,d.y));V3 g=glow(P,d);return c+g*(1+P.cloud*1.6f*(a-.48f)*sstep(0,.16f,d.y));}
  return c+glow(P,d);}

static inline float fogT(const Params&P,V3 a,V3 b,float&d){V3 v=b-a;d=std::sqrt(dot(v,v));float ya=a.y-P.fogY0,yb=b.y-P.fogY0;float k=P.fogK,I;
  float dy=yb-ya; if(k<1e-5f)I=1;else{ya=max(ya,-20.f);yb=max(yb,-20.f);float ea=std::exp(-k*ya),eb=std::exp(-k*yb);I=std::fabs(dy*k)<1e-3f?ea:(ea-eb)/(k*dy);if(I<0)I=-I;I=min(I,4.f);}
  float od=P.fogDen*d*I;return std::exp(-od);}

struct Work{Buf main,sky;std::vector<Buf>lm;std::vector<Basis>lb;std::vector<Vtx>vt,vs;std::vector<float>acc,vol;std::vector<float>dep; std::vector<float>fg;std::vector<V3>sky1;std::vector<uint8_t>has; };

static inline void smp(const Params&P,int ti,float u,float v,float*o){const unsigned char*t=P.tex[ti];int w=P.texwh[2*ti],h=P.texwh[2*ti+1];u-=std::floor(u);v-=std::floor(v);float x=u*w-.5f,y=(1-v)*h-.5f;int ix=(int)std::floor(x),iy=(int)std::floor(y);float fx=x-ix,fy=y-iy;
  int x0=ix<0?ix+w:(ix>=w?ix-w:ix),x1=ix+1>=w?ix+1-w:ix+1,y0=iy<0?iy+h:(iy>=h?iy-h:iy),y1=iy+1>=h?iy+1-h:iy+1;const unsigned char*a=t+3*((size_t)y0*w+x0),*b=t+3*((size_t)y0*w+x1),*c=t+3*((size_t)y1*w+x0),*d=t+3*((size_t)y1*w+x1);
  float k=1/255.f,wa=(1-fx)*(1-fy)*k,wb=fx*(1-fy)*k,wc=(1-fx)*fy*k,wd=fx*fy*k;for(int q=0;q<3;q++)o[q]=a[q]*wa+b[q]*wb+c[q]*wc+d[q]*wd;}
struct Gam{float t[1026];Gam(){for(int i=0;i<1026;i++)t[i]=std::pow(i/1024.f,2.2f);}inline float operator()(float x)const{x=(x<0?0:x>1?1:x)*1024.f;int i=(int)x;return t[i]+(t[i+1]-t[i])*(x-i);}};static const Gam gam;

static void worker(const Params&P,int tid,Work&K){
  int W=P.W,H=P.H,N=P.N;float tanX=P.tanY*W/H;
  K.main.init(W,H,true);K.sky.init(P.skyRes,P.skyRes,false);K.lm.resize(P.nl);K.lb.resize(P.nl);
  for(int l=0;l<P.nl;l++)if(P.lights[l].shadow)K.lm[l].init(P.lights[l].res,P.lights[l].res,false);
  K.vt.resize(P.nv);K.vs.resize(P.nv);K.acc.assign((size_t)W*H*3,0.f);K.dep.assign((size_t)W*H,0.f);K.fg.assign(P.fg?(size_t)W*H:0,0.f);K.sky1.resize((size_t)W*H);K.has.assign((size_t)W*H,0);
  int j0=N*tid/P.T,j1=N*(tid+1)/P.T;int KL=max(1,P.KL);int lastk=-1;
  int volEvery=max(1,N/max(1,P.volSamples));float volW=(float)N/((N+volEvery-1)/volEvery);
  std::vector<V3> wp(P.nv);std::vector<Chunk>chS,chD;
  memcpy(&wp[0],P.pos,sizeof(float)*3*P.nv);chunks(P,wp,0,P.ntS,chS);chunks(P,wp,P.ntS,P.nt,chD);std::vector<float>Dd((size_t)W*H);std::vector<V3>Dv((size_t)W*H);
  for(int j=j0;j<j1;j++){
    float jx=radinv(2,j+1)-.5f,jy=radinv(3,j+1)-.5f;
    float lr=std::sqrt((j+.5f)/N),la=j*2.39996323f;float lx=P.lens*lr*std::cos(la),ly=P.lens*lr*std::sin(la);
    float tau=radinv(5,j+1);
    Cam C{lerp3(P.cam,P.cam2,tau),norm(lerp3(P.right,P.right2,tau)),norm(lerp3(P.up,P.up2,tau)),norm(lerp3(P.fwd,P.fwd2,tau))};
    // world positions (dynamic part is motion blurred)
    memcpy(&wp[0],P.pos,sizeof(float)*3*P.nvS);
    for(int i=P.nvS;i<P.nv;i++)wp[i]=lerp3(P.pos+3*i,P.pos2+3*i,tau);
    // ---- sky occlusion map
    float a1=(j+.5f)/N,a2=radinv(2,j+3)*6.2831853f;float cy=1-a1*.93f,sy=std::sqrt(max(0.f,1-cy*cy));V3 sd{sy*std::cos(a2),cy,sy*std::sin(a2)};
    Basis sb=basisDir(v3(P.skyCenter),sd*-1.f);sb.persp=false;sb.s=P.skyHalf;sb.D=4000;
    bool nosky=P.skyRes<=8;if(nosky){if(j==j0)K.sky.clear();}
    else if(P.cacheKey>=0&&G.key==P.cacheKey){memcpy(&K.sky.z[0],&G.sky[j][0],K.sky.z.size()*4);}
    else{K.sky.clear();for(int i=0;i<P.nvS;i++)K.vs[i]=projL(sb,wp[i],P.skyRes);drawChunks(K.sky,K.vs,P,chS,sb);
      if(P.cacheKey>=0)G.sky[j]=K.sky.z;}
    if(!nosky){for(int i=P.nvS;i<P.nv;i++)K.vs[i]=projL(sb,wp[i],P.skyRes);
    drawChunks(K.sky,K.vs,P,chD,sb);}
    // ---- light shadow maps
    int k=j*KL/N;
    if(k!=lastk){lastk=k;
      for(int l=0;l<P.nl;l++){const Light&L=P.lights[l];V3 lp=v3(L.pos),ld=norm(v3(L.dir));
        float r=std::sqrt((k+.5f)/KL)*L.radius,a=k*2.39996323f+l;Basis b=basisDir(lp,ld);
        if(L.type==1){V3 nd=norm(ld+b.x*(r*std::cos(a))+b.y*(r*std::sin(a)));b=basisDir(lp,nd);b.persp=false;b.s=L.ortho;b.D=4000;}
        else{b.o=lp+b.x*(r*std::cos(a))+b.y*(r*std::sin(a));b.s=std::tan(min(1.45f,std::acos(L.cosOut)+.04f));}
        K.lb[l]=b; if(!L.shadow)continue; Buf&B=K.lm[l];int ci=l*KL+k;
        if(P.cacheKey>=0&&G.key==P.cacheKey)memcpy(&B.z[0],&G.lt[ci][0],B.z.size()*4);
        else{B.clear();for(int i=0;i<P.nvS;i++)K.vs[i]=projL(b,wp[i],L.res);drawChunks(B,K.vs,P,chS,b);if(P.cacheKey>=0)G.lt[ci]=B.z;}
        for(int i=P.nvS;i<P.nv;i++)K.vs[i]=projL(b,wp[i],L.res);
        drawChunks(B,K.vs,P,chD,b);
      }}
    // ---- camera pass
    K.main.clear();
    {float hx=W*.5f/tanX,hy=H*.5f/P.tanY,hw=W*.5f,hh=H*.5f,fi=1/P.focus;
     #pragma GCC ivdep
     for(int i=0;i<P.nv;i++){float dx=wp[i].x-C.o.x,dy=wp[i].y-C.o.y,dz=wp[i].z-C.o.z;
       float w=dx*C.f.x+dy*C.f.y+dz*C.f.z,x=dx*C.r.x+dy*C.r.y+dz*C.r.z-lx*(1-w*fi),y=dx*C.u.x+dy*C.u.y+dz*C.u.z-ly*(1-w*fi);
       K.vt[i].x=hx*x+(hw+jx)*w;K.vt[i].y=(hh+jy)*w-hy*y;K.vt[i].w=w;K.vt[i].k=1.f;}}
    drawRange(K.main,K.vt,P.tri,P.tmat,P.mats,0,P.nt,false);
    V3 eye=C.o+C.r*lx+C.u*ly;bool dov=(j%volEvery)==0;
    // ---- shade
    V3 sc=mix(v3(P.skyHor),v3(P.skyTop),sat(sd.y*1.2f));if(P.skyDirn>0){float g=dot(sd,v3(P.sunDir));sc=sc*((1-P.skyDirn*.45f)+P.skyDirn*2.2f*std::pow(max(0.f,g),2.5f));}
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t pi=(size_t)y*W+x;int t=K.main.id[pi];
      float X=(x+.5f-jx-W*.5f)*tanX/(W*.5f),Y=-(y+.5f-jy-H*.5f)*P.tanY/(H*.5f);
      // point at focus plane for the pinhole ray, then from the lens point
      V3 fp=C.o+(C.f+C.r*X+C.u*Y)*P.focus;V3 rd=fp-eye;float wf=P.focus;
      V3 col;float dist;V3 Pp;V3 dirn=norm(rd);
      if(t<0){if(!K.has[pi]){K.sky1[pi]=envc(P,dirn);K.has[pi]=1;}col=K.sky1[pi];dist=3000;Pp=eye+dirn*3000.f;}
      else{
        float w=1.f/K.main.z[pi];Pp=eye+rd*(w/wf);dist=std::sqrt(dot(Pp-eye,Pp-eye));
        const int*T=P.tri+3*t;const Mat&M=P.mats[P.tmat[t]];V3 A=wp[T[0]],E1=wp[T[1]]-A,E2=wp[T[2]]-A,gn=cross(E1,E2);float g2=dot(gn,gn)+1e-20f;V3 q=Pp-A;
        float b1=dot(cross(q,E2),gn)/g2,b2=dot(cross(E1,q),gn)/g2;b1=sat(b1);b2=sat(b2);if(b1+b2>1){float s=1/(b1+b2);b1*=s;b2*=s;}float b0=1-b1-b2;
        V3 n=v3(P.nrm+3*T[0])*b0+v3(P.nrm+3*T[1])*b1+v3(P.nrm+3*T[2])*b2;V3 gnn=gn*(1/std::sqrt(g2));if(dot(n,n)<1e-6f)n=gnn;n=norm(n);
        V3 al=v3(M.alb),em=v3(M.em);float ro=M.rough,f0=M.f0,wet=0;bool baked=false;V3 bk{0,0,0};
        if(M.type!=3){V3 d1=v3(P.nrm+3*T[1])-v3(P.nrm+3*T[0]),d2=v3(P.nrm+3*T[2])-v3(P.nrm+3*T[0]);float px=dist*2*P.tanY/H,k2=(dot(d1,d1)+dot(d2,d2))/(dot(E1,E1)+dot(E2,E2)+1e-9f)*px*px;float a4=ro*ro*ro*ro+min(.9f*k2,.55f);ro=min(1.f,std::sqrt(std::sqrt(a4)));}
        if(M.ntex>=0){const float*u0=P.uv+2*T[0],*u1=P.uv+2*T[1],*u2=P.uv+2*T[2];float du1=u1[0]-u0[0],dv1=u1[1]-u0[1],du2=u2[0]-u0[0],dv2=u2[1]-u0[1];float dt=du1*dv2-du2*dv1;
          if(std::fabs(dt)>1e-12f){V3 Tn=(E1*dv2-E2*dv1)*(1/dt),Bn=(E2*du1-E1*du2)*(1/dt);float o[3];smp(P,M.ntex,u0[0]*b0+u1[0]*b1+u2[0]*b2,u0[1]*b0+u1[1]*b1+u2[1]*b2,o);
            Tn=norm(Tn-n*dot(n,Tn));Bn=norm(Bn-n*dot(n,Bn));float sx=(o[0]*2-1)*M.p[0],sy=(o[1]*2-1)*M.p[1],sz=o[2]*2-1;n=norm(Tn*sx+Bn*sy+n*max(sz,.15f));}}
        if(dot(n,rd)>0&&M.type!=3){ if(dot(gnn,rd)*dot(gnn,n)>0) n=n*-1.f; else { n=norm(n-dirn*(dot(n,dirn)*1.02f)); } }
        switch(M.type){
          case 1:{ // stone paving: worn setts with stains, hairline cracks and damp patches
            float s=M.p[0];float u=Pp.x*s,v=Pp.z*s*1.7f;int r=(int)std::floor(v);u+=(r&1)*.5f;float fu=u-std::floor(u),fv=v-std::floor(v);float ed=min(min(fu,1-fu)*1.7f,min(fv,1-fv));float jn=sstep(.0f,.07f,ed);
            const bool nr=dist<40;float st_=fbm(Pp.x*.21f+31,Pp.z*.26f+4,4),st=(st_-.46f);float tone=.80f+.34f*h2((int)std::floor(u),r)+.45f*(fbm(Pp.x*1.3f,Pp.z*1.3f,nr?5:dist<90?3:1)-(nr?.48f:dist<90?.43f:.27f))+M.p[2]*1.5f*st;
            if(nr){float g=vn(Pp.x*46,Pp.z*46)-.5f+.6f*(vn(Pp.x*110,Pp.z*110)-.5f);tone+=g*.30f*(1-dist/40);float cx=Pp.x*.9f+1.7f*fbm(Pp.x*.7f,Pp.z*.7f+9,3),cz=Pp.z*.9f+1.7f*fbm(Pp.x*.7f+50,Pp.z*.7f,3);float c1=std::fabs(vn(cx*.8f,cz*.8f)-.5f),wd=.010f+.0006f*dist;tone*=1-.55f*(1-sstep(wd*.4f,wd,c1))*(1-dist/40)*sstep(.42f,.55f,vn(Pp.x*.17f,Pp.z*.17f+3));}
            al=al*(max(.12f,tone)*(.42f+.58f*jn));ro=M.rough-.12f*fbm(Pp.x*.35f+3,Pp.z*.35f,2);
            if(M.p[1]>0){wet=M.p[1]*sstep(.36f,.66f,fbm(Pp.x*.13f+7,Pp.z*.21f+2,3)+.05f*(vn(Pp.x*2.1f,Pp.z*2.1f)-.5f));al=al*(1-.50f*wet);ro=ro+(.22f-ro)*wet;}
            if(nr){float nx=vn(Pp.x*9,Pp.z*9)-.5f,nz=vn(Pp.x*9+40,Pp.z*9+7)-.5f;float q=(.13f*(1-dist/40))*(1-.8f*wet);n=norm(n+V3{nx*q,0,nz*q});}break;}
          case 2:{ // planks (p0 plank width, p1 axis 0=x 1=z)
            float a=M.p[1]>.5f?Pp.z:Pp.x,b=M.p[1]>.5f?Pp.x:(std::fabs(n.y)>.5f?Pp.z:Pp.y);float r=b/M.p[0];int ri=(int)std::floor(r);float fr=r-ri;float ed=min(fr,1-fr);
            float g=fbm(a*.9f+ri*7.3f,b*26.f,3);al=al*((.75f+.3f*h2(ri,5)+.5f*(g-.45f))*(.45f+.55f*sstep(0,.06f,ed)));break;}
          case 4:{ // painted steel: faint plate seams
            float u=Pp.x/7.f,v=Pp.y/1.9f;int r=(int)std::floor(v);u+=(r&1)*.5f;float fu=u-std::floor(u),fv=v-std::floor(v);float ed=min(min(fu,1-fu)*3.6f,min(fv,1-fv));al=al*(.86f+.14f*sstep(0,.035f,ed)+.12f*(fbm(Pp.x*.25f,Pp.y*.4f,2)-.42f));break;}
          case 9:{ if(M.p[0]<0){ // a lit cabin window: painted frame, panes, curtains, a lamp inside
            const float*u0=P.uv+2*T[0],*u1=P.uv+2*T[1],*u2=P.uv+2*T[2];float u=u0[0]*b0+u1[0]*b1+u2[0]*b2,v=u0[1]*b0+u1[1]*b1+u2[1]*b2;float du1=u1[0]-u0[0],dv1=u1[1]-u0[1],du2=u2[0]-u0[0],dv2=u2[1]-u0[1],dt=du1*dv2-du2*dv1;V3 Cc=Pp;
            if(std::fabs(dt)>1e-12f){V3 Tn=(E1*dv2-E2*dv1)*(1/dt),Bn=(E2*du1-E1*du2)*(1/dt);Cc=Pp-Tn*(u-.5f)-Bn*(v-.5f);}
            int hx=(int)std::floor(Cc.x*8+.5f),hy=(int)std::floor(Cc.y*8+.5f)*57+(int)std::floor(Cc.z*8+.5f)*131;float a=h2(hx,hy),b=h2(hx+17,hy+5),c=h2(hx+41,hy+23),d=h2(hx+3,hy+61);float eu=min(u,1-u),ev=min(v,1-v);
            if(eu<.050f||ev<.040f||std::fabs(u-.5f)<.020f||std::fabs(v-.66f)<.017f){al={.36f,.33f,.27f};em={0,0,0};}
            else{float lx=(u-(.32f+.36f*c)),ly=(v-.80f)*1.25f;float lamp=std::exp(-(lx*lx+ly*ly)/.016f)+.45f*std::exp(-(lx*lx+ly*ly)/.09f);float room=(.34f+.62f*v*v)*(.55f+.70f*b);V3 w=V3{1.f,.88f,.70f}*room+V3{1.f,.92f,.76f}*(lamp*1.25f*(d>.35f?1.f:.15f));
              float top=.17f+.11f*vn(u*5+a*40,a*9)+(std::fabs(u-.2f-.6f*b)<.10f?.13f:0.f);w=w*(.30f+.70f*sstep(top-.012f,top+.012f,v));   // the dark shapes of furniture
              float cw=(.15f+.42f*a)*(1-.28f*sstep(.55f,.25f,v)+.10f*sstep(.3f,.05f,v));float cu=eu*2;if(cu<cw){float f=.60f+.40f*std::sin(u*74+7*a);w=V3{.92f,.66f,.38f}*((.26f+.36f*b)*(.45f+.75f*f)*(.75f+.45f*v));}
              if(c>.70f&&v>.42f+.22f*d)w=V3{1.f,.80f,.52f}*(.52f+.20f*b)*(.92f+.08f*std::sin(v*150));
              em=em*w*1.25f;al=al*.3f;}}
            break;}
          case 5:{ al=al*(.9f+.35f*(fbm(Pp.x*.8f+Pp.z*.7f,Pp.y*.9f,4)-.45f));break;} // plaster
          case 12:   // the same, with the lamp light looked up from a map baked once from above (em: left edge, far edge, width; p1 light picture, p3 its scale)
          case 11:{ // a picture on the surface: p0 = picture number, p1 = relief taken from its own light and dark
            const float*u0=P.uv+2*T[0],*u1=P.uv+2*T[1],*u2=P.uv+2*T[2];float u=u0[0]*b0+u1[0]*b1+u2[0]*b2,v=u0[1]*b0+u1[1]*b1+u2[1]*b2;int ti=(int)(M.p[0]+.5f);float o[3];smp(P,ti,u,v,o);
            if(M.type==11&&M.p[1]>0){float du1=u1[0]-u0[0],dv1=u1[1]-u0[1],du2=u2[0]-u0[0],dv2=u2[1]-u0[1],dt=du1*dv2-du2*dv1;if(std::fabs(dt)>1e-12f){V3 Tn=norm((E1*dv2-E2*dv1)*(1/dt)),Bn=norm((E2*du1-E1*du2)*(1/dt));float e=1.3f/P.texwh[2*ti],f=1.3f/P.texwh[2*ti+1],a_[3],b_[3];smp(P,ti,u+e,v,a_);smp(P,ti,u,v+f,b_);float h=o[0]+o[1]+o[2],hx=a_[0]+a_[1]+a_[2]-h,hy=b_[0]+b_[1]+b_[2]-h;n=norm(n-(Tn*hx+Bn*hy)*M.p[1]);}}
            al=al*V3{gam(o[0]),gam(o[1]),gam(o[2])};
            if(M.type==12){int li=(int)(M.p[1]+.5f);float q[3],sz=M.em[2]*P.texwh[2*li+1]/P.texwh[2*li];smp(P,li,min(.9995f,max(.0005f,(Pp.x-M.em[0])/M.em[2])),min(.9995f,max(.0005f,1-(Pp.z-M.em[1])/sz)),q);float rl=1;if(M.p[2]>0){float a_[3],b_[3],e=1.3f/P.texwh[2*ti];smp(P,ti,u-e,v+e,a_);smp(P,ti,u+e,v-e,b_);rl=max(.35f,1+M.p[2]*(b_[0]+b_[1]-a_[0]-a_[1]));}bk=al*V3{q[0]*q[0],q[1]*q[1],q[2]*q[2]}*(M.p[3]*rl);em={0,0,0};baked=true;}break;}
          case 6:{ // roof slates / shingles
            float a=M.p[1]>.5f?Pp.z:Pp.x;float v=Pp.y/M.p[0];int r=(int)std::floor(v);float u=a/(M.p[0]*1.4f)+(r&1)*.5f;float fv=v-r,fu=u-std::floor(u);al=al*((.8f+.3f*h2((int)std::floor(u),r))*(.6f+.4f*sstep(0,.12f,fv))*(.75f+.25f*sstep(0,.06f,min(fu,1-fu))));break;}
          case 7:{ // paper with text-like lines
            const float*u0=P.uv+2*T[0],*u1=P.uv+2*T[1],*u2=P.uv+2*T[2];float u=u0[0]*b0+u1[0]*b1+u2[0]*b2,v=u0[1]*b0+u1[1]*b1+u2[1]*b2;float ln=v*M.p[0];int r=(int)std::floor(ln);float f=ln-r;bool in=u>.1f&&u<.9f&&v>.08f&&v<.92f&&f>.3f&&f<.62f&&h2((int)(u*46),r)>.22f&&u<.62f+.28f*h2(r,3);if(in)al=al*.35f;break;}
        }
        float nv=max(.02f,-dot(n,dirn));
        if(M.type==3){ // water
          float s=P.waveScale,tm=P.time;float hx=0,hz=0;float am=P.wave;
          static const struct WK{float ca[7],sa[7],f[7],sq[7],a[7];WK(){for(int o=0;o<7;o++){float an=.55f+o*1.13f;ca[o]=std::cos(an);sa[o]=std::sin(an);f[o]=.05f*std::pow(1.72f,(float)o);sq[o]=std::sqrt(f[o]*9.8f*6.28f)*.8f;a[o]=.9f/(1+o*.35f);}}}WV;float rs=std::sqrt(s);
          for(int o=0;o<7;o++){float ca=WV.ca[o],sa=WV.sa[o],f=s*WV.f[o];float ph=(Pp.x*ca+Pp.z*sa)*f*6.28f+tm*WV.sq[o]*rs+5*vn(Pp.x*f*1.7f+o*3,Pp.z*f*1.7f);float c=std::cos(ph)*am*WV.a[o];hx+=c*ca;hz+=c*sa;}
          float dd=1/(1+dist*.0016f);hx*=dd;hz*=dd;n=norm(V3{-hx,1,-hz});nv=max(.03f,-dot(n,dirn));float fr=.02f+.98f*std::pow(1-nv,5.f);V3 rf=dirn-n*(2*dot(dirn,n));rf.y=std::fabs(rf.y);
          float cap=fbm(Pp.x*s*.6f+tm*.2f,Pp.z*s*.6f,4);col=al*(.65f+.9f*cap)*v3(P.skyTop)*1.f+envc(P,rf)*fr*1.15f;
          // wake: p[0..3] of params = bow x, stern x, half beam, strength (ship frame along +x, centre z=0)
          if(P.wake[3]>0){float sx=P.wake[1]-Pp.x,bx=P.wake[0]-Pp.x,az=std::fabs(Pp.z),bw=P.wake[2],m0=0,m1=0,m2=0;   // masks first, noise only where foam can be
            if(sx>-8){float hw=bw*.75f+max(0.f,sx)*.075f;float e=std::exp(-max(0.f,sx)/150.f);m0=e*sstep(hw,hw*.35f,az)*sstep(-8,10,sx);}
            if(bx>-3){float arm=4+bx*.23f;float w2=2.f+bx*.035f;m1=std::exp(-bx/115.f)*sstep(w2,0,std::fabs(az-arm))*sstep(-3,12,bx);}
            if(bx>0&&sx<0){float bl=bw*(.18f+.82f*std::sqrt(sat(bx/75.f)))*(.35f+.65f*std::sqrt(sat(-sx/38.f)));m2=.55f*sstep(bl+5.5f,bl+.5f,az)*sstep(0,34,bx)*sstep(0,30,-sx);}
            if(m0+m1+m2>.002f){float nz=fbm(Pp.x*.22f+tm*1.2f,Pp.z*.3f,5);
              float foam=m0*(.25f+1.3f*sat(nz*2.2f-.75f))+m1*(.2f+1.4f*sat(nz*2.3f-.8f))+m2*sat(nz*2.6f-.9f);
              foam=sat(foam*P.wake[3]);V3 fc=v3(P.skyTop)*.9f+V3{1.f,.95f,.88f}*((P.sunTint[0]+P.sunTint[1]+P.sunTint[2])*.27f)+V3{.004f,.0045f,.005f};col=mix(col,fc,foam*.75f);}}
          al={0,0,0};f0=.02f;ro=.12f+.1f*sat(dist/300);
        }else col=bk;
        // sky light with occlusion
        if(M.type!=3&&!baked){float nd=dot(n,sd);
          float vis=1;if(nd>0&&!nosky){V3 pb=Pp+n*(P.skyBias*1.5f);Vtx s=projL(sb,pb,P.skyRes);int sx=(int)std::floor(s.x),sy2=(int)std::floor(s.y);if(sx>=0&&sy2>=0&&sx<P.skyRes&&sy2<P.skyRes&&K.sky.z[(size_t)sy2*P.skyRes+sx]>s.k+P.skyBias)vis=0;}
          if(nd>0)col=col+al*sc*(2*nd*vis);
          col=col+al*v3(P.skyGnd)*(.5f-.5f*n.y);
          // soft reflection of the haze
          float fr=f0+(1-f0)*p5(1-nv)*(1-ro);V3 rf=dirn-n*(2*dot(dirn,n));
          if(wet>0&&P.shipR>0){V3 e=envs(P,{rf.x,max(rf.y,.01f),rf.z});if(rf.z<-1e-4f){float tt=(P.shipZ+14.f-Pp.z)/rf.z;if(tt>0){float hx=Pp.x+rf.x*tt-P.shipX,hy=Pp.y+rf.y*tt;if(std::fabs(hx)<128){if(hy<14)e=v3(P.skyHor)*.05f;else if(hy<20.6f)e=v3(P.skyHor)*.5f+v3(P.sunTint)*P.shipR*.9f;else if(hy<43&&std::fabs(std::fmod(hx+58+300,30.f)-0.f)<3.6f)e=v3(P.skyHor)*.25f+v3(P.sunTint)*V3{.5f,.3f,.12f}*P.shipR;}}}
            col=col+e*((fr*(1-.6f*ro))*(.35f+.65f*vis));}
          else col=col+envs(P,rf)*(fr*(1-.6f*ro)*vis);
        }
        // lights
        bool inNear=false;
        for(int l=0;l<P.nl&&!baked;l++){const Light&L=P.lights[l];const Basis&b=K.lb[l];V3 ld;float at;
          if(L.type==1){ld=b.z*-1.f;at=1;if(L.cosOut>7.5f){if(inNear)continue;}else if(L.cosOut>6.5f){V3 d=Pp-b.o;if(std::fabs(dot(d,b.x))>b.s*.96f||std::fabs(dot(d,b.y))>b.s*.96f)continue;inNear=true;}}
          else{V3 d=b.o-Pp;float d2=dot(d,d);float di=std::sqrt(d2);ld=d*(1/di);float c=-dot(ld,b.z);if(d2>L.reach2)continue;float cs=L.type==2?1.f:sstep(L.cosOut,L.cosIn,c);if(cs<=0)continue;at=cs/(d2+.05f);}
          float nl=dot(n,ld);float wrap=M.type==8?.25f:0.f;float nlw=(nl+wrap)/(1+wrap);if(nlw<=0)continue;
          if(L.shadow){V3 pb=Pp+n*L.bias;Vtx s=projL(b,pb,L.res);if(s.w>0||!b.persp){float iw=1/s.w;if(b.persp){float fx=s.x*iw-.5f,fy=s.y*iw-.5f;int sx=(int)std::floor(fx),sy2=(int)std::floor(fy);if(sx>=0&&sy2>=0&&sx<L.res-1&&sy2<L.res-1){float ax=fx-sx,ay=fy-sy2;const float*q=&K.lm[l].z[(size_t)sy2*L.res+sx];const float lim=s.w-L.bias;auto lt=[&](float z){return (z>0&&1/z<lim)?0.f:1.f;};float li=(lt(q[0])*(1-ax)+lt(q[1])*ax)*(1-ay)+(lt(q[L.res])*(1-ax)+lt(q[L.res+1])*ax)*ay;if(li<=0)continue;at*=li;}}
              else{int sx=(int)std::floor(s.x*iw),sy2=(int)std::floor(s.y*iw);if(sx>=0&&sy2>=0&&sx<L.res&&sy2<L.res){float z=K.lm[l].z[(size_t)sy2*L.res+sx];if(z>s.k+L.bias)continue;}}}}
          V3 lc=v3(L.col)*at;col=col+al*lc*(nlw*.3183f);
          if(nl>0){V3 h=norm(ld-dirn);float nh=max(0.f,dot(n,h)),vh=max(0.f,-dot(h,dirn));float a=ro*ro,a2_=a*a;float dn=nh*nh*(a2_-1)+1;float D=a2_/(3.1416f*dn*dn+1e-9f);float kk=(ro+1)*(ro+1)*.125f;float G1=1/((nl*(1-kk)+kk)*(nv*(1-kk)+kk));float F=f0+(1-f0)*p5(1-vh);col=col+lc*(min(D*F*G1*.25f*nl,2.6f));}
        }
        if(M.type==9&&M.p[0]>0){ // lit window: warm, uneven
          float g=.55f+.9f*h2((int)std::floor(Pp.x*M.p[0]),(int)std::floor(Pp.y*.9f)+(int)std::floor(Pp.z*.37f)*31);em=em*g;}
        col=col+em;
        float dd;float Tt=max(fogT(P,eye,Pp,dd),1-P.fogMax);V3 fc=mix(v3(P.fogCol),v3(P.fogTop),sstep(.0f,.75f,sat(dirn.y*1.6f+.05f)))+glow(P,{dirn.x,max(0.f,dirn.y),dirn.z});col=col*Tt+fc*(1-Tt);
      }
      if(dov){Dd[pi]=dist;Dv[pi]=dirn;}
      if(P.fg&&dist<P.fgDist)K.fg[pi]+=1;
      float*o=&K.acc[pi*3];o[0]+=col.x;o[1]+=col.y;o[2]+=col.z;K.dep[pi]+=dist;
    }
    if(dov&&P.volDen>0){auto haze=[&](V3 dirn,float dist,float jit)->V3{V3 vs{0,0,0};for(int l=0;l<P.nl;l++){const Light&L=P.lights[l];if(L.vol<=0)continue;
          if(L.type==1){const Basis&b=K.lb[l];float tm=min(dist,P.volMax);int S=P.volSteps;float xi=radinv(7,j/volEvery+1);float cs=-dot(dirn,b.z),g=P.volG,ph=(1-g*g)/std::pow(1+g*g-2*g*cs,1.5f),sum=0;
            for(int s=0;s<S;s++){float u0=(s+xi)/S,t=tm*u0*u0,dt=2*tm*u0/S;V3 p=eye+dirn*t;float den=std::exp(-P.volK*max(0.f,p.y-P.volY0)-P.fogDen*.7f*t);if(L.shadow){Vtx q=projL(b,p,L.res);int sx=(int)std::floor(q.x),sy2=(int)std::floor(q.y);if(sx>=0&&sy2>=0&&sx<L.res&&sy2<L.res&&K.lm[l].z[(size_t)sy2*L.res+sx]>q.k+L.bias)continue;}sum+=den*dt;}
            vs=vs+v3(L.col)*(sum*L.vol*ph);continue;}const Basis&b=K.lb[l];V3 lo=v3(L.pos);V3 oa=lo-eye;float tb=dot(oa,dirn);float hh2=max(dot(oa,oa)-tb*tb,1e-4f);float hh=std::sqrt(hh2);float mx=max(L.col[0],max(L.col[1],L.col[2]))*L.vol*P.volDen*.25f;if(mx<hh*.00035f)continue;
          float tmax=min(dist,tb+60.f);if(tmax<=0)continue;float ta=max(0.f,tb-60.f);if(ta>=tmax)continue;
          float th0=std::atan((ta-tb)/hh),th1=std::atan((tmax-tb)/hh);int S=P.volSteps;float xi=radinv(7,j/volEvery+1);float sum=0;
          for(int s=0;s<S;s++){float th=th0+(th1-th0)*((s+xi)/S);float t=tb+hh*std::tan(th);V3 p=eye+dirn*t;V3 d=p-lo;float dl=std::sqrt(dot(d,d))+1e-4f;float c=dot(d,b.z)/dl;float cs=sstep(L.cosOut,L.cosIn*.6f+L.cosOut*.4f,c);if(cs<=0)continue;
            if(L.shadow){Vtx q=projL(b,p,L.res);if(q.w>0){float iw=1/q.w;int sx=(int)(q.x*iw),sy2=(int)(q.y*iw);if(sx>=0&&sy2>=0&&sx<L.res&&sy2<L.res){float z=K.lm[l].z[(size_t)sy2*L.res+sx];if(z>0&&1/z<q.w-.05f)continue;}}}
            float den=std::exp(-P.volK*max(0.f,p.y-P.volY0)-P.fogDen*.5f*t-dl*.035f);sum+=cs*den;}
          float I=sum*(th1-th0)/(S*hh);vs=vs+v3(L.col)*(I*L.vol);}
        return vs*v3(P.volTint)*(P.volDen*volW*.0796f);};
      for(int y=0;y<H;y+=2)for(int x=0;x<W;x+=2){float mn=1e9f,mx=0;for(int q=0;q<4;q++){int X=min(W-1,x+(q&1)),Y=min(H-1,y+(q>>1));float d=Dd[(size_t)Y*W+X];mn=min(mn,d);mx=max(mx,d);}
        if(mx<mn*1.12f+.05f){float jt=52.9829189f*(.06711056f*(x>>1)+.00583715f*(y>>1)+.31f*(j/volEvery));jt-=std::floor(jt);V3 v=haze(norm(Dv[(size_t)y*W+x]+Dv[(size_t)min(H-1,y+1)*W+min(W-1,x+1)]),(mn+mx)*.5f,jt);for(int q=0;q<4;q++){int X=x+(q&1),Y=y+(q>>1);if(X>=W||Y>=H)continue;float*o=&K.acc[((size_t)Y*W+X)*3];o[0]+=v.x;o[1]+=v.y;o[2]+=v.z;}}
        else for(int q=0;q<4;q++){int X=x+(q&1),Y=y+(q>>1);if(X>=W||Y>=H)continue;size_t i=(size_t)Y*W+X;float jt=52.9829189f*(.06711056f*(x>>1)+.00583715f*(y>>1)+.31f*(j/volEvery));jt-=std::floor(jt);V3 v=haze(Dv[i],Dd[i],jt);float*o=&K.acc[i*3];o[0]+=v.x;o[1]+=v.y;o[2]+=v.z;}}
    }
    // ---- lamp heads as round glints (fills the bokeh between lens samples)
    for(int s=0;s<P.ns;s++){V3 d=v3(P.spr[s].pos)-C.o;float w=dot(d,C.f);if(w<.2f)continue;float sx=dot(d,C.r)-lx*(1-w/P.focus),sy=dot(d,C.u)-ly*(1-w/P.focus);
      float X=W*.5f+jx+sx/(w*tanX)*W*.5f,Y=H*.5f+jy-sy/(w*P.tanY)*H*.5f;float coc=P.lens*std::fabs(1-w/P.focus)/(w*P.tanY)*H*.5f;float r=P.spr[s].size/(w*P.tanY)*H*.5f;float rr=std::sqrt(r*r+coc*coc*5.f/N)+.6f;float gain=(r*r+.2f)/(rr*rr);
      int cx=(int)X,cy2=(int)Y;if(cx<-60||cy2<-60||cx>W+60||cy2>H+60)continue;if(cx>=0&&cy2>=0&&cx<W&&cy2<H){float z=K.main.z[(size_t)cy2*W+cx];if(z>0&&1/z<w-.35f)continue;}
      V3 e=v3(P.spr[s].pos);float dd;float Tt=fogT(P,eye,e,dd);int R=(int)rr+2;
      for(int yy=max(0,cy2-R);yy<=min(H-1,cy2+R);yy++)for(int xx=max(0,cx-R);xx<=min(W-1,cx+R);xx++){float q=std::hypot(xx+.5f-X,yy+.5f-Y);float a=sat(rr-q+.5f);if(a<=0)continue;float*o=&K.acc[((size_t)yy*W+xx)*3];for(int c=0;c<3;c++)o[c]+=P.spr[s].col[c]*a*gain*Tt;}}
  }
}
extern "C" void render(const Params*Pp,float*out,float*depth){
  const Params&P=*Pp;if(P.cacheKey>=0&&G.key!=P.cacheKey){G.key=-1;G.sky.assign(P.N,{});G.lt.assign((size_t)max(1,P.nl)*max(1,P.KL),{});}
  std::vector<Work>K(P.T);std::vector<std::thread>th;for(int t=0;t<P.T;t++)th.emplace_back([&,t]{worker(P,t,K[t]);});for(auto&t:th)t.join();
  if(P.cacheKey>=0)G.key=P.cacheKey;
  size_t n=(size_t)P.W*P.H;float s=1.f/P.N;for(size_t i=0;i<n*3;i++){float a=0;for(auto&k:K)a+=k.acc[i];out[i]=a*s;}if(depth)for(size_t i=0;i<n;i++){float a=0;for(auto&k:K)a+=k.dep[i];depth[i]=a*s;}
  if(P.fg)for(size_t i=0;i<n;i++){float a=0;for(auto&k:K)a+=k.fg[i];P.fg[i]=a*s;}
}
// ---- steam and smoke: soft noisy puffs laid over the finished picture, hidden behind solid things with the depth map
struct Puff{float pos[3],r,dens,seed,col[3],sh;};
extern "C" void smoke(const Params*Pp,float*img,const float*dep,const Puff*pf,int n){
  const Params&P=*Pp;int W=P.W,H=P.H;V3 o=v3(P.cam),r=v3(P.right),u=v3(P.up),f=v3(P.fwd),sd=v3(P.sunDir);float tx=P.tanY*W/H;std::vector<std::pair<float,int>>ord;
  for(int i=0;i<n;i++){float w=dot(v3(pf[i].pos)-o,f);if(w>.5f)ord.push_back({-w,i});}std::sort(ord.begin(),ord.end());
  auto band=[&](int ya,int yb){for(auto&q:ord){const Puff&p=pf[q.second];V3 d=v3(p.pos)-o;float w=-q.first,X=W*.5f+dot(d,r)/(w*tx)*W*.5f,Y=H*.5f-dot(d,u)/(w*P.tanY)*H*.5f,R=p.r/(w*P.tanY)*H*.5f;if(X+R*1.4f<0||X-R*1.4f>W||Y+R*1.4f<ya||Y-R*1.4f>yb)continue;
      float dist=std::sqrt(dot(d,d));float dd;float T=max(fogT(P,o,v3(p.pos),dd),1-P.fogMax);V3 dn=norm(d);V3 fc=mix(v3(P.fogCol),v3(P.fogTop),sstep(.0f,.75f,sat(dn.y*1.6f+.05f)))+glow(P,dn);float lx=dot(sd,r),ly=dot(sd,u);
      int x0=max(0,(int)(X-R*1.4f)),x1=min(W-1,(int)(X+R*1.4f)),y0=max(ya,(int)(Y-R*1.4f)),y1=min(yb-1,(int)(Y+R*1.4f));
      for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float a=(x+.5f-X)/R,b=-(y+.5f-Y)/R,rr=std::sqrt(a*a+b*b);if(rr>1.35f)continue;float nz=fbm(a*1.5f+p.seed*7.1f,b*1.5f+p.seed*3.7f,5);float al=p.dens*sstep(1.05f,.15f,rr+(nz-.48f)*1.5f);if(al<.002f)continue;
        float z=dep[(size_t)y*W+x];al*=sat((z-dist)/(p.r*.8f)+.5f);if(al<=0)continue;float sh=.72f+p.sh*(a*lx+b*ly)+.45f*(nz-.48f);V3 c=v3(p.col)*max(.12f,sh);c=c*T+fc*(1-T);float*q2=img+3*((size_t)y*W+x);q2[0]=q2[0]*(1-al)+c.x*al;q2[1]=q2[1]*(1-al)+c.y*al;q2[2]=q2[2]*(1-al)+c.z*al;}}};
  int T=max(1,P.T);std::vector<std::thread>th;for(int t=0;t<T;t++)th.emplace_back(band,H*t/T,H*(t+1)/T);for(auto&t:th)t.join();
}
extern "C" int sizes(int w){return w==0?sizeof(Mat):w==1?sizeof(Light):w==2?sizeof(Sprite):sizeof(Params);}

// ---- lens blur laid over a sharp frame: every sample spreads over its own blur circle; things behind never spread over things in front
extern "C" void dof(int W,int H,const float*im,const float*dep,float*out,float lens,float focus,float tanY,float rmax,int T){
  std::vector<float>coc((size_t)W*H);for(size_t i=0;i<coc.size();i++){float d=max(dep[i],.05f);coc[i]=min(rmax,std::fabs(1-d/focus)*lens/(d*tanY)*H*.5f);}
  const int S=16;int tw=(W+S-1)/S,th=(H+S-1)/S;std::vector<float>tm((size_t)tw*th,0.f),td=tm;for(int y=0;y<H;y++)for(int x=0;x<W;x++){float&q=tm[(size_t)(y/S)*tw+x/S];q=max(q,coc[(size_t)y*W+x]);}
  for(int y=0;y<th;y++)for(int x=0;x<tw;x++){float q=0;for(int b=-1;b<=1;b++)for(int a=-1;a<=1;a++){int X=x+a,Y=y+b;if(X>=0&&Y>=0&&X<tw&&Y<th)q=max(q,tm[(size_t)Y*tw+X]);}td[(size_t)y*tw+x]=q;}
  auto band=[&](int ya,int yb){float ox[96],oy[96],rr[96];for(int ty=ya/S;ty*S<yb;ty++)for(int tx=0;tx<tw;tx++){float R=td[(size_t)ty*tw+tx];int n=R<.6f?0:min(90,max(10,(int)(3.1416f*R*R*.42f)));for(int k=0;k<n;k++){float r=R*std::sqrt((k+.5f)/n),a=k*2.39996323f;ox[k]=r*std::cos(a);oy[k]=r*std::sin(a);rr[k]=r;}float sp=n?R*std::sqrt(3.1416f/n)*.5f:0;
      for(int y=max(ya,ty*S);y<min(yb,ty*S+S);y++)for(int x=tx*S;x<min(W,tx*S+S);x++){size_t i=(size_t)y*W+x;float ci=coc[i],di=dep[i];float w0=1/(ci*ci*3.1416f/max(1.f,3.1416f*R*R/max(n,1))+1.f);float c0=im[3*i]*w0,c1=im[3*i+1]*w0,c2=im[3*i+2]*w0,sw=w0;
        for(int k=0;k<n;k++){float fx=x+ox[k],fy=y+oy[k];fx=fx<0?0:fx>W-1.001f?W-1.001f:fx;fy=fy<0?0:fy>H-1.001f?H-1.001f:fy;int X=(int)fx,Y=(int)fy;float ax=fx-X,ay=fy-Y;size_t q=(size_t)Y*W+X,qn=(size_t)(int)(fy+.5f)*W+(int)(fx+.5f);float cj=coc[qn];if(dep[qn]>di*1.02f)cj=min(cj,ci);
          float w=cj+sp+.35f-rr[k];if(w<=0)continue;w=min(1.f,w)/(cj*cj*3.1416f/max(1.f,3.1416f*R*R/n)+1.f);const float*a=im+3*q,*b=a+3,*c=a+3*W,*d=c+3;float wa=(1-ax)*(1-ay)*w,wb=ax*(1-ay)*w,wc=(1-ax)*ay*w,wd=ax*ay*w;c0+=a[0]*wa+b[0]*wb+c[0]*wc+d[0]*wd;c1+=a[1]*wa+b[1]*wb+c[1]*wc+d[1]*wd;c2+=a[2]*wa+b[2]*wb+c[2]*wc+d[2]*wd;sw+=w;}
        float f=1/sw;out[3*i]=c0*f;out[3*i+1]=c1*f;out[3*i+2]=c2*f;}}};
  std::vector<std::thread>th2;for(int t=0;t<T;t++)th2.emplace_back(band,(H*t/T)/S*S,t==T-1?H:(H*(t+1)/T)/S*S);for(auto&t:th2)t.join();
}
