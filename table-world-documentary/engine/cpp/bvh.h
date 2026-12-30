// bvh.h - rays against triangles: an eight-wide tree, built with binned areas. Vector types of the compiler, no hand-written machine code.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
#include <thread>
#if defined(__AVX__)
#include <immintrin.h>
#endif
typedef float f8 __attribute__((vector_size(32)));
typedef int32_t i8 __attribute__((vector_size(32)));
static inline f8 sp(float x){return f8{x,x,x,x,x,x,x,x};}
static inline f8 vmin(f8 a,f8 b){
#if defined(__AVX__)
  return (f8)_mm256_min_ps((__m256)a,(__m256)b);
#else
  f8 r;for(int i=0;i<8;i++)r[i]=a[i]<b[i]?a[i]:b[i];return r;
#endif
}
static inline f8 vmax(f8 a,f8 b){
#if defined(__AVX__)
  return (f8)_mm256_max_ps((__m256)a,(__m256)b);
#else
  f8 r;for(int i=0;i<8;i++)r[i]=a[i]>b[i]?a[i]:b[i];return r;
#endif
}
static inline int mask8(i8 m){
#if defined(__AVX__)
  return _mm256_movemask_ps((__m256)m);
#else
  int r=0;for(int i=0;i<8;i++)r|=(m[i]<0)<<i;return r;
#endif
}
struct Box{float lo[3],hi[3];void none(){for(int k=0;k<3;k++){lo[k]=1e30f;hi[k]=-1e30f;}}
  void add(const Box&b){for(int k=0;k<3;k++){lo[k]=std::min(lo[k],b.lo[k]);hi[k]=std::max(hi[k],b.hi[k]);}}
  void add(const float*p){for(int k=0;k<3;k++){lo[k]=std::min(lo[k],p[k]);hi[k]=std::max(hi[k],p[k]);}}
  float area()const{float x=hi[0]-lo[0],y=hi[1]-lo[1],z=hi[2]-lo[2];return x<0?0:x*y+y*z+z*x;}};
struct alignas(32) Node8{f8 lo[3],hi[3];int32_t ch[8];int32_t n,p0,p1,p2,q0,q1,q2,q3;};      // ch: >=0 node, <0 leaf ~(first block)<<0, count in q
struct alignas(32) Tri8{f8 v[3],a[3],b[3];int32_t id[8],mk[8];};
struct Hit{float t,u,v;int id;};
struct Bvh{
  std::vector<Node8>N;std::vector<Tri8>B;bool ok=false;
  struct Bin{Box b;int n;};struct Tmp{Box b;int l,r,a,n;};
  // pos: xyz of all corners; tri: three corners each; mk: 1 is seen by the eye rays, 2 throws shadow
  void build(const float*pos,const int*tri,int nt,const uint8_t*mk,int id0=0,int bins=16){
    N.clear();B.clear();ok=false;std::vector<Box>tb;std::vector<int>ix;std::vector<float>cc;tb.reserve(nt);ix.reserve(nt);cc.reserve((size_t)nt*3);
    std::vector<int>src;for(int t=0;t<nt;t++){if(!mk[t])continue;Box b;b.none();for(int k=0;k<3;k++)b.add(pos+3*tri[3*t+k]);if(!(b.area()>=0)||b.hi[0]>1e29f)continue;ix.push_back((int)src.size());src.push_back(t);tb.push_back(b);for(int k=0;k<3;k++)cc.push_back((b.lo[k]+b.hi[k])*.5f);}
    int n=(int)src.size();if(!n)return;std::vector<Tmp>T;T.reserve(n/2+16);T.push_back({});struct Job{int node,a,n;};std::vector<Job>st;st.push_back({0,0,n});
    while(!st.empty()){Job j=st.back();st.pop_back();Box bb,cb;bb.none();cb.none();for(int i=j.a;i<j.a+j.n;i++){bb.add(tb[ix[i]]);cb.add(&cc[3*(size_t)ix[i]]);}
      T[j.node].b=bb;T[j.node].a=j.a;T[j.node].n=j.n;T[j.node].l=T[j.node].r=-1;if(j.n<=4)continue;
      float best=1e30f;int ax=-1,cut=0;Bin bn[3][32];
      for(int k=0;k<3;k++){float w=cb.hi[k]-cb.lo[k];if(w<1e-7f)continue;for(int q=0;q<bins;q++){bn[k][q].b.none();bn[k][q].n=0;}float s=bins*.9999f/w;
        for(int i=j.a;i<j.a+j.n;i++){int q=(int)((cc[3*(size_t)ix[i]+k]-cb.lo[k])*s);bn[k][q].n++;bn[k][q].b.add(tb[ix[i]]);}
        float ra[32];int rn[32];Box b;b.none();int c=0;for(int q=bins-1;q>0;q--){b.add(bn[k][q].b);c+=bn[k][q].n;ra[q]=b.area();rn[q]=c;}b.none();c=0;
        for(int q=0;q<bins-1;q++){b.add(bn[k][q].b);c+=bn[k][q].n;if(!c||!rn[q+1])continue;float co=b.area()*(float)((c+7)/8)+ra[q+1]*(float)((rn[q+1]+7)/8);if(co<best){best=co;ax=k;cut=q;}}}
      int m;if(ax<0)m=j.a+j.n/2;else{float w=cb.hi[ax]-cb.lo[ax],s=bins*.9999f/w,lo=cb.lo[ax];
        if(j.n<=8&&best>=bb.area()*.62f)continue;
        m=(int)(std::partition(ix.begin()+j.a,ix.begin()+j.a+j.n,[&](int i){return (int)((cc[3*(size_t)i+ax]-lo)*s)<=cut;})-ix.begin());if(m==j.a||m==j.a+j.n)m=j.a+j.n/2;}
      int l=(int)T.size();T.push_back({});T.push_back({});T[j.node].l=l;T[j.node].r=l+1;st.push_back({l,j.a,m-j.a});st.push_back({l+1,m,j.a+j.n-m});}
    // eight children for every node
    struct Q{int tmp,node;};std::vector<Q>qs;N.reserve(T.size()/4+4);N.push_back({});qs.push_back({0,0});
    auto leaf=[&](int a,int c){int first=(int)B.size();for(int i=0;i<c;i+=8){Tri8 t;memset(&t,0,sizeof t);for(int q=0;q<8;q++){t.id[q]=-1;t.mk[q]=0;}for(int q=0;q<8&&i+q<c;q++){int s=src[ix[a+i+q]];const float*p=pos+3*tri[3*s],*r=pos+3*tri[3*s+1],*w=pos+3*tri[3*s+2];for(int k=0;k<3;k++){t.v[k][q]=p[k];t.a[k][q]=r[k]-p[k];t.b[k][q]=w[k]-p[k];}t.id[q]=s+id0;t.mk[q]=mk[s];}B.push_back(t);}return first;};
    while(!qs.empty()){Q q=qs.back();qs.pop_back();int c[8],n=0;if(T[q.tmp].l<0)c[n++]=q.tmp;else{c[n++]=T[q.tmp].l;c[n++]=T[q.tmp].r;
        while(n<8){int b=-1;float ba=-1;for(int i=0;i<n;i++)if(T[c[i]].l>=0&&T[c[i]].b.area()>ba){ba=T[c[i]].b.area();b=i;}if(b<0)break;int x=c[b];c[b]=T[x].l;c[n++]=T[x].r;}}
      Node8 nd;memset(&nd,0,sizeof nd);for(int k=0;k<3;k++){nd.lo[k]=sp(1e30f);nd.hi[k]=sp(-1e30f);}for(int i=0;i<8;i++)nd.ch[i]=0x7fffffff;
      for(int i=0;i<n;i++){const Tmp&t=T[c[i]];for(int k=0;k<3;k++){nd.lo[k][i]=t.b.lo[k];nd.hi[k][i]=t.b.hi[k];}
        if(t.l<0){int f=leaf(t.a,t.n);nd.ch[i]=-1-(f*4+(t.n+7)/8-1);}else{int id=(int)N.size();N.push_back({});nd.ch[i]=id;qs.push_back({c[i],id});}}
      nd.n=n;N[q.node]=nd;}
    ok=true;}
  // nearest hit (any=false) or just whether something is in the way (any=true); mk: which triangles count
  template<bool any> bool trace(const float*o,const float*d,float tmin,Hit&h,int mk)const{
    if(!ok)return false;float inv[3];for(int k=0;k<3;k++){float x=d[k];inv[k]=1/(std::fabs(x)<1e-12f?(x<0?-1e-12f:1e-12f):x);}
    f8 ox=sp(o[0]),oy=sp(o[1]),oz=sp(o[2]),ix=sp(inv[0]),iy=sp(inv[1]),iz=sp(inv[2]),dx=sp(d[0]),dy=sp(d[1]),dz=sp(d[2]);const bool sx=inv[0]<0,sy=inv[1]<0,sz=inv[2]<0;
    struct S{int c;float t;}st[96];int n=0;st[n++]={0,0};bool got=false;
    while(n){S s=st[--n];if(s.t>h.t)continue;
      if(s.c>=0){const Node8&nd=N[s.c];f8 ax=((sx?nd.hi[0]:nd.lo[0])-ox)*ix,bx=((sx?nd.lo[0]:nd.hi[0])-ox)*ix,ay=((sy?nd.hi[1]:nd.lo[1])-oy)*iy,by=((sy?nd.lo[1]:nd.hi[1])-oy)*iy,az=((sz?nd.hi[2]:nd.lo[2])-oz)*iz,bz=((sz?nd.lo[2]:nd.hi[2])-oz)*iz;
        f8 t0=vmax(vmax(ax,ay),vmax(az,sp(tmin))),t1=vmin(vmin(bx,by),vmin(bz,sp(h.t)));int m=mask8((i8)(t0<=t1))&((1<<nd.n)-1);if(!m)continue;
        alignas(32) float te[8];memcpy(te,&t0,32);if(!(m&(m-1))){int i=__builtin_ctz(m);st[n++]={nd.ch[i],te[i]};continue;}
        int k0=n;while(m){int i=__builtin_ctz(m);m&=m-1;S e={nd.ch[i],te[i]};int k=n++;if(!any)while(k>k0&&st[k-1].t<e.t){st[k]=st[k-1];k--;}st[k]=e;}
      }else{int c=-1-s.c,f=c>>2,m=(c&3)+1;
        for(int b=f;b<f+m;b++){const Tri8&t=B[b];f8 px=dy*t.b[2]-dz*t.b[1],py=dz*t.b[0]-dx*t.b[2],pz=dx*t.b[1]-dy*t.b[0],det=t.a[0]*px+t.a[1]*py+t.a[2]*pz;
          f8 tx=ox-t.v[0],ty=oy-t.v[1],tz=oz-t.v[2],q=sp(1.f)/det,u=(tx*px+ty*py+tz*pz)*q,qx=ty*t.a[2]-tz*t.a[1],qy=tz*t.a[0]-tx*t.a[2],qz=tx*t.a[1]-ty*t.a[0],v=(dx*qx+dy*qy+dz*qz)*q,tt=(t.b[0]*qx+t.b[1]*qy+t.b[2]*qz)*q;
          int hm=mask8((i8)(u>=sp(0.f))&(i8)(v>=sp(0.f))&(i8)(u+v<=sp(1.f))&(i8)(tt>sp(tmin))&(i8)(tt<sp(h.t))&(i8)(det*det>sp(1e-24f)));
          while(hm){int i=__builtin_ctz(hm);hm&=hm-1;if(!(t.mk[i]&mk)||!(tt[i]<h.t))continue;if(any)return true;h.t=tt[i];h.u=u[i];h.v=v[i];h.id=t.id[i];got=true;}}}}
    return got;}
};
