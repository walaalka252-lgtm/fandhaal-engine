// ras.h - triangles into depth pictures (camera and lamps)
#pragma once
#include "lux1.h"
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
static void drawRange(Buf&B,const std::vector<Vtx>&vt,const int*tri,const int*tmat,const Mat*m,int t0,int t1,bool shadow,bool glass=false,bool strands=true){
  for(int t=t0;t<t1;t++){ int ty=m[tmat[t]].type; if(shadow){if((ty==20&&!strands)||ty==9||ty==3||ty==21||ty==23)continue;}else if(ty==10||ty==23||(ty==21&&!glass))continue;   // 10: throws shadow, is not seen; 21: glass, only in some samples
    rasterTri(B,vt[tri[3*t]],vt[tri[3*t+1]],vt[tri[3*t+2]],t);} }

struct Basis{V3 o,x,y,z;float s;/*tan or 1/half*/bool persp;float D;};
static Basis basisDir(V3 o,V3 z){V3 u=std::fabs(z.y)<.95f?V3{0,1,0}:V3{1,0,0};V3 x=norm(cross(z,u)),y=cross(x,z);return {o,x,y,z,1,true,0};}
static inline Vtx projL(const Basis&b,V3 p,int R){V3 d=p-b.o;float X=dot(d,b.x),Y=dot(d,b.y),Z=dot(d,b.z);
  if(b.persp){float h=R*.5f;return {h*(X/b.s+Z),h*(Y/b.s+Z),Z,1.f};}
  float h=R*.5f;return {h*(X/b.s+1),h*(Y/b.s+1),1.f,b.D-Z};}

struct Chunk{int a,b;V3 c;float r;};
static void chunks(const Params&P,const std::vector<V3>&wp,int t0,int t1,std::vector<Chunk>&o){o.clear();for(int a=t0;a<t1;a+=256){int b=min(t1,a+256);V3 mn{1e9,1e9,1e9},mx{-1e9,-1e9,-1e9};for(int t=a;t<b;t++)for(int k=0;k<3;k++){V3 p=wp[P.tri[3*t+k]];mn={min(mn.x,p.x),min(mn.y,p.y),min(mn.z,p.z)};mx={max(mx.x,p.x),max(mx.y,p.y),max(mx.z,p.z)};}V3 c=(mn+mx)*.5f,h=(mx-mn)*.5f;o.push_back({a,b,c,std::sqrt(dot(h,h))});}}
static void drawChunks(Buf&B,const std::vector<Vtx>&vt,const Params&P,const std::vector<Chunk>&ch,const Basis&b,bool strands=true){
  for(auto&c:ch){if(b.persp){V3 d=c.c-b.o;float z=dot(d,b.z);if(z<-c.r)continue;float lat=std::sqrt(max(0.f,dot(d,d)-z*z));if(lat>max(0.f,z)*b.s*1.42f+c.r*(1+b.s))continue;}
    else{V3 d=c.c-b.o;if(std::fabs(dot(d,b.x))>b.s+c.r||std::fabs(dot(d,b.y))>b.s+c.r)continue;}
    drawRange(B,vt,P.tri,P.tmat,P.mats,c.a,c.b,true,false,strands);}}
