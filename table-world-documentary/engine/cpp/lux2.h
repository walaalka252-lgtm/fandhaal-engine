// lux2.h - light that bounces: once for every shot a light map of all that stands still, and a net of probes for all that moves
#pragma once
#include "lux1.h"
struct Scene{
  int nv=0,nt=0;std::vector<uint32_t>off;std::vector<uint16_t>R;std::vector<int8_t>ori;std::vector<float>ind,tot;   // per triangle a small lattice of light values
  float p0[3]={0,0,0},st[3]={1,1,1};int n[3]={0,0,0};std::vector<float>sh;std::vector<uint8_t>ok;                     // probes: 9 values a colour
  std::vector<uint8_t>mk;Bvh bvh;
};
static inline int latn(int R){return (R+1)*(R+2)/2;}
static inline int lati(int R,int i,int j){return j*(R+1)-j*(j-1)/2+i;}
struct Lat{int a,b,c;float wa,wb,wc;};
static inline Lat latw(int R,float b1,float b2){Lat q;if(R<=1){q.a=0;q.b=1;q.c=2;q.wa=1-b1-b2;q.wb=b1;q.wc=b2;return q;}
  float u=b1*R,v=b2*R;int i=(int)u,j=(int)v;i=max(0,min(i,R-1));j=max(0,min(j,R-1));while(i+j>R-1){if(i>j)i--;else j--;}float f=u-i,g=v-j;
  if(f+g<=1||i+j+2>R){q.a=lati(R,i,j);q.b=lati(R,i+1,j);q.c=lati(R,i,j+1);q.wa=1-f-g;q.wb=f;q.wc=g;}
  else{q.a=lati(R,i+1,j+1);q.b=lati(R,i+1,j);q.c=lati(R,i,j+1);q.wa=f+g-1;q.wb=1-g;q.wc=1-f;}return q;}
static inline V3 latv(const std::vector<float>&L,uint32_t off,const Lat&q){const float*a=&L[3*(size_t)(off+q.a)],*b=&L[3*(size_t)(off+q.b)],*c=&L[3*(size_t)(off+q.c)];return {a[0]*q.wa+b[0]*q.wb+c[0]*q.wc,a[1]*q.wa+b[1]*q.wb+c[1]*q.wc,a[2]*q.wa+b[2]*q.wb+c[2]*q.wc};}
static inline void uvAt(const Params&P,int t,float b1,float b2,float&u,float&v){const int*T=P.tri+3*(size_t)t;const float*a=P.uv+2*(size_t)T[0],*b=P.uv+2*(size_t)T[1],*c=P.uv+2*(size_t)T[2];float b0=1-b1-b2;u=a[0]*b0+b[0]*b1+c[0]*b2;v=a[1]*b0+b[1]*b1+c[1]*b2;}
// colour of a surface as other surfaces see it; fine: how many halvings from the smallest one are kept away
static inline V3 farCol(const Params&P,const std::vector<Tx>&X,int t,float b1,float b2,int fine){const Mat&m=P.mats[P.tmat[t]];V3 a=v3(m.alb);int ti=(m.type==11||m.type==12)?(int)(m.p[0]+.5f):m.atex;
  if(ti>=0&&ti<(int)X.size()){float u,v;uvAt(P,t,b1,b2,u,v);const Tx&T=X[ti];int l=T.n-1-fine;return a*texc(T,l,u*m.su,v*m.sv);}
  switch(m.type){case 1:return a*.72f;case 2:return a*.80f;case 6:return a*.72f;case 5:case 4:return a*.95f;case 3:return {.02f,.025f,.03f};}return a;}
static inline V3 lampRad(const Mat&m,float top){V3 e=v3(m.em);float k=mx3(e);if(k<=0)return {0,0,0};if(m.type==9&&m.p[0]<0)e=e*.45f;return k>4.f?(top>0?e*(min(k,top)/k):V3{0,0,0}):e;}
// nearest thing in the way; the back of an unseen lamp (type 23) lets the ray through
static inline bool seeRay(const Params&P,const Scene&S,V3 p,V3 d,float t0,Hit&h){float add=0;for(int k=0;k<4;k++){h={1e30f,0,0,-1};if(!S.bvh.trace<false>(&p.x,&d.x,t0,h,1))return false;if(P.mats[P.tmat[h.id]].type==23&&dot(v3(P.nrm+3*(size_t)P.tri[3*(size_t)h.id]),d)>0){p=p+d*(h.t+.002f);add+=h.t;continue;}h.t+=add;return true;}return false;}
static inline V3 sh9(const float*c,V3 n){const float b[9]={.282095f,.488603f*n.y,.488603f*n.z,.488603f*n.x,1.092548f*n.x*n.y,1.092548f*n.y*n.z,.315392f*(3*n.z*n.z-1),1.092548f*n.x*n.z,.546274f*(n.x*n.x-n.y*n.y)};V3 r{0,0,0};for(int i=0;i<9;i++){r.x+=c[3*i]*b[i];r.y+=c[3*i+1]*b[i];r.z+=c[3*i+2]*b[i];}return r;}
struct Baker{
  const Params&P;Scene&S;std::vector<Tx>X;std::vector<V3>sp,sn;std::vector<uint32_t>sx;std::vector<float>dir,cur;float unit=1;
  Baker(const Params&p,Scene&s):P(p),S(s){setTex(p,X);}
  inline V3 V(int i)const{return v3(P.pos+3*(size_t)i);}
  V3 fnorm(int t)const{const int*T=P.tri+3*(size_t)t;V3 a=V(T[0]);return norm(cross(V(T[1])-a,V(T[2])-a));}
  inline V3 rad(const Hit&h,V3 d,const std::vector<float>&L)const{const Mat&m=P.mats[P.tmat[h.id]];V3 e=lampRad(m,0);if(m.type==3)return d.y>0?skyl(P,d)*.8f:skyl(P,{d.x,-d.y,d.z})*.10f;if(m.type==9)return e;   // water: light falls through it from above
    Lat q=latw(S.R[h.id],h.u,h.v);const uint32_t*s=&sx[S.off[h.id]];const float*a=&L[3*(size_t)s[q.a]],*b=&L[3*(size_t)s[q.b]],*c=&L[3*(size_t)s[q.c]];V3 E{a[0]*q.wa+b[0]*q.wb+c[0]*q.wc,a[1]*q.wa+b[1]*q.wb+c[1]*q.wc,a[2]*q.wa+b[2]*q.wb+c[2]*q.wc};return farCol(P,X,h.id,h.u,h.v,4)*E+e;}
  V3 direct(V3 p,V3 n,Rng&r,int ns)const{V3 o{0,0,0};for(int l=0;l<P.nl;l++){const Light&L=P.lights[l];if(L.type==1&&L.cosOut>7.5f)continue;V3 lp=v3(L.pos),ld=norm(v3(L.dir)),bx=norm(cross(ld,std::fabs(ld.y)<.95f?V3{0,1,0}:V3{1,0,0})),by=cross(bx,ld);V3 s{0,0,0};
      for(int k=0;k<ns;k++){float a=6.2832f*r(),q=std::sqrt((k+r())/ns)*L.radius;V3 w;float at,di;if(L.type==1){w=norm(ld*-1.f+bx*(q*std::cos(a))+by*(q*std::sin(a)));at=1;di=1e4f;}
        else{V3 d=lp+bx*(q*std::cos(a))+by*(q*std::sin(a))-p;float d2=dot(d,d);if(d2>L.reach2)break;di=std::sqrt(d2);w=d*(1/di);float c=-dot(w,ld),cs=L.type==2?1.f:sstep(L.cosOut,L.cosIn,c);if(cs<=0)continue;at=cs/(d2+.05f);}
        float nl=dot(n,w);if(nl<=0)continue;if(L.shadow){Hit h{di-.01f,0,0,-1};if(S.bvh.trace<true>(&p.x,&w.x,.002f,h,2))continue;}s=s+v3(L.col)*(at*nl*.3183f);}
      o=o+s*(1.f/ns);}return o;}
  // light arriving at p from everything round it (over pi); back: part of the rays that see the inside of something
  V3 gather(V3 p,V3 n,int M,Rng&r,const std::vector<float>&L,float&back)const{V3 bx=norm(cross(n,std::fabs(n.y)<.9f?V3{0,1,0}:V3{1,0,0})),by=cross(n,bx);V3 s{0,0,0};float a0=r(),u0=r();int nb=0,cl=0;
    for(int k=0;k<M;k++){float u=(k+u0)/M,q=std::sqrt(u),a=6.2831853f*(a0+k*.61803399f);V3 d=bx*(q*std::cos(a))+by*(q*std::sin(a))+n*std::sqrt(max(0.f,1-u));Hit h;
      if(!seeRay(P,S,p,d,.0015f,h)){s=s+skyl(P,d);continue;}if(P.mats[P.tmat[h.id]].type==23){s=s+v3(P.mats[P.tmat[h.id]].em);continue;}
      V3 gn=fnorm(h.id)*(float)S.ori[h.id];if(dot(gn,d)>0&&h.t<(P.mats[P.tmat[h.id]].type==9?.09f:1.2f)){nb++;continue;}
      if(h.t<.02f)cl++;s=s+rad(h,d,L);}
    back=max((float)nb,cl*.6f)/M;return s*(1.f/max(1,M-nb));}   // very near things all round: a place that lies inside a joint
  void orient(const float*cams,int nc){S.ori.assign(P.nt,1);std::vector<int8_t>dec(P.nt,0);   // which side of a thin wall is the room? the one a camera sees; else that of the neighbours; else the open one
    static const float SP[6][3]={{.333f,.333f,.334f},{.6f,.2f,.2f},{.2f,.6f,.2f},{.2f,.2f,.6f},{.90f,.05f,.05f},{.05f,.05f,.90f}};
    par(P.T,P.nt,512,[&](int a,int b,int){for(int t=a;t<b;t++){if(!S.mk[t])continue;const int*T=P.tri+3*(size_t)t;V3 A=V(T[0]),B=V(T[1]),C=V(T[2]),n=fnorm(t);
        for(int k=0;k<nc&&!dec[t];k++)for(int q=0;q<6&&!dec[t];q++){V3 o=A*SP[q][0]+B*SP[q][1]+C*SP[q][2];V3 d=v3(cams+3*k)-o;float di=std::sqrt(dot(d,d));d=d*(1/di);float nd=dot(n,d);if(std::fabs(nd)<.02f)continue;V3 g=n*(nd>0?1.f:-1.f);o=o+g*.002f;Hit h{di,0,0,-1};if(!S.bvh.trace<true>(&o.x,&d.x,.001f,h,1)){S.ori[t]=nd>0?1:-1;dec[t]=1;}}}});
    std::vector<int>vote(P.nv,0);auto sgn=[&](int t){return dot(fnorm(t),v3(P.nrm+3*(size_t)P.tri[3*(size_t)t]))>=0?1:-1;};std::vector<int8_t>sg(P.nt);par(P.T,P.nt,4096,[&](int a,int b,int){for(int t=a;t<b;t++)sg[t]=sgn(t);});
    for(int t=0;t<P.nt;t++)if(dec[t])for(int k=0;k<3;k++)vote[P.tri[3*(size_t)t+k]]+=S.ori[t]*sg[t];
    for(int it=0;it<60;it++){int n=0;for(int t=0;t<P.nt;t++)if(S.mk[t]&&!dec[t]){int v=0;for(int k=0;k<3;k++){int q=vote[P.tri[3*(size_t)t+k]];v+=(q>0)-(q<0);}if(v){S.ori[t]=(v>0?1:-1)*sg[t];dec[t]=2;n++;}}if(!n)break;for(int t=0;t<P.nt;t++)if(dec[t]==2){for(int k=0;k<3;k++)vote[P.tri[3*(size_t)t+k]]+=S.ori[t]*sg[t];dec[t]=3;}}
    par(P.T,P.nt,512,[&](int a,int b,int){for(int t=a;t<b;t++){if(!S.mk[t]||dec[t])continue;const int*T=P.tri+3*(size_t)t;V3 c=(V(T[0])+V(T[1])+V(T[2]))*(1/3.f),n=fnorm(t);float op[2]={0,0};Rng r(t+77);for(int sd=0;sd<2;sd++){V3 g=n*(sd?-1.f:1.f),bx=norm(cross(g,std::fabs(g.y)<.9f?V3{0,1,0}:V3{1,0,0})),by=cross(g,bx),o=c+g*.002f;for(int k=0;k<6;k++){float u=(k+.5f)/6,q=std::sqrt(u),an=6.2832f*(r()+k*.618f);V3 d=bx*(q*std::cos(an))+by*(q*std::sin(an))+g*std::sqrt(1-u);Hit h{3.f,0,0,-1};S.bvh.trace<false>(&o.x,&d.x,.001f,h,1);op[sd]+=h.t;}}
        V3 vn_=v3(P.nrm+3*(size_t)T[0]);float bias=dot(vn_,n)>=0?3.f:.333f;S.ori[t]=op[0]*bias>=op[1]?1:-1;}});}
  void lattice(const float*cams,int nc,float px,int cap){S.R.assign(P.nt,1);S.off.assign(P.nt+1,0);
    std::vector<float>hh(P.nt);par(P.T,P.nt,4096,[&](int a,int b,int){for(int t=a;t<b;t++){const int*T=P.tri+3*(size_t)t;V3 A=V(T[0]),B=V(T[1]),C=V(T[2]);float dm=1e30f;for(int k=0;k<nc;k++){V3 e=v3(cams+3*k);V3 lo{min(A.x,min(B.x,C.x)),min(A.y,min(B.y,C.y)),min(A.z,min(B.z,C.z))},hi{max(A.x,max(B.x,C.x)),max(A.y,max(B.y,C.y)),max(A.z,max(B.z,C.z))};V3 d{max(0.f,max(lo.x-e.x,e.x-hi.x)),max(0.f,max(lo.y-e.y,e.y-hi.y)),max(0.f,max(lo.z-e.z,e.z-hi.z))};dm=min(dm,dot(d,d));}hh[t]=max(.022f,px*std::sqrt(dm));}});
    for(int it=0;it<18;it++){size_t tot=0;for(int t=0;t<P.nt;t++){int R=1;const int ty=P.mats[P.tmat[t]].type;if((S.mk[t]&1)&&ty!=9&&ty!=23&&ty!=3){const int*T=P.tri+3*(size_t)t;V3 A=V(T[0]),B=V(T[1]),C=V(T[2]);float e=std::sqrt(max(dot(B-A,B-A),max(dot(C-B,C-B),dot(A-C,A-C)))),ar=std::sqrt(std::sqrt(dot(cross(B-A,C-A),cross(B-A,C-A)))),h=hh[t]*unit;R=(int)(max(ar/h*.95f,e/(h*4))+.32f);R=max(1,min(R,220));}S.R[t]=(uint16_t)R;S.off[t]=(uint32_t)tot;tot+=latn(R);}S.off[P.nt]=(uint32_t)tot;
      size_t big=0;for(int t=0;t<P.nt;t++)if(S.R[t]>1)big+=(size_t)S.R[t]*S.R[t]/2;if(big<=(size_t)cap)break;unit*=1.12f;}
    // equal places share one value
    sx.assign(S.off[P.nt],0);std::unordered_map<uint64_t,uint32_t>H;H.reserve(S.off[P.nt]/2+16);sp.clear();sn.clear();
    for(int t=0;t<P.nt;t++){int R=S.R[t];const int*T=P.tri+3*(size_t)t;if(!(S.mk[t]&1)){for(int k=0;k<latn(R);k++)sx[S.off[t]+k]=0;continue;}V3 A=V(T[0]),B=V(T[1]),C=V(T[2]),gn=fnorm(t)*(float)S.ori[t],nA=v3(P.nrm+3*(size_t)T[0]),nB=v3(P.nrm+3*(size_t)T[1]),nC=v3(P.nrm+3*(size_t)T[2]);V3 G=(A+B+C)*(1/3.f);
      float cell=R>1?.0015f:max(.0015f,min(hh[t]*unit*.45f,.6f)),ic=1/cell;
      for(int j=0;j<=R;j++)for(int i=0;i+j<=R;i++){float b1=(float)i/R,b2=(float)j/R,b0=1-b1-b2;V3 p=A*b0+B*b1+C*b2,n=nA*b0+nB*b1+nC*b2;if(dot(n,n)<1e-6f)n=gn;n=norm(n);float g=dot(n,gn);if(g<0){n=n*-1.f;g=-g;}if(g<.2f)n=norm(n+gn*.5f);
        int64_t kx=(int64_t)std::floor(p.x*ic+.5f),ky=(int64_t)std::floor(p.y*ic+.5f),kz=(int64_t)std::floor(p.z*ic+.5f);int nx=(int)std::floor(n.x*5+.5f),ny=(int)std::floor(n.y*5+.5f),nz=(int)std::floor(n.z*5+.5f);
        uint64_t k=(uint64_t)kx*0x9E3779B97F4A7C15ull;k^=(k>>29);k+=(uint64_t)ky*0xC2B2AE3D27D4EB4Full;k^=(k>>31);k+=(uint64_t)kz*0x165667B19E3779F9ull;k^=(k>>27);k=k*0x9FB21C651E98DF25ull+(uint64_t)((nx+8)*400+(ny+8)*20+(nz+8));k^=(k>>32);
        auto it=H.find(k);uint32_t id;if(it==H.end()){id=(uint32_t)sp.size();H.emplace(k,id);V3 q=p+(G-p)*min(.04f,.0015f/(std::sqrt(dot(G-p,G-p))+1e-6f))+n*.0025f;sp.push_back(q);sn.push_back(n);}else id=it->second;sx[S.off[t]+lati(R,i,j)]=id;}}}
  void light(const int*M,int nM,bool talk){size_t ns=sp.size();dir.assign(ns*3,0);cur.assign(ns*3,0);std::vector<float>val(ns*3),bk(ns);
    // order of work: near places after each other
    std::vector<uint32_t>ord(ns);{std::vector<uint64_t>key(ns);V3 lo{1e30f,1e30f,1e30f},hi{-1e30f,-1e30f,-1e30f};for(auto&p:sp){lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)};hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)};}auto sprd=[](uint64_t x){x&=0x1fffff;x=(x|x<<32)&0x1f00000000ffffull;x=(x|x<<16)&0x1f0000ff0000ffull;x=(x|x<<8)&0x100f00f00f00f00full;x=(x|x<<4)&0x10c30c30c30c30c3ull;x=(x|x<<2)&0x1249249249249249ull;return x;};float e=max(hi.x-lo.x,max(hi.y-lo.y,hi.z-lo.z))+1e-6f,s=2097151.f/e;for(size_t i=0;i<ns;i++){ord[i]=(uint32_t)i;key[i]=sprd((uint64_t)((sp[i].x-lo.x)*s))|sprd((uint64_t)((sp[i].y-lo.y)*s))<<1|sprd((uint64_t)((sp[i].z-lo.z)*s))<<2;}std::sort(ord.begin(),ord.end(),[&](uint32_t a,uint32_t b){return key[a]<key[b];});}
    par(P.T,(int)ns,1024,[&](int a,int b,int){for(int q=a;q<b;q++){uint32_t i=ord[q];Rng r(i);V3 e=direct(sp[i],sn[i],r,2);dir[3*(size_t)i]=e.x;dir[3*(size_t)i+1]=e.y;dir[3*(size_t)i+2]=e.z;}});
    std::vector<float>L=dir;
    for(int k=0;k<nM;k++){par(P.T,(int)ns,256,[&](int a,int b,int){for(int q=a;q<b;q++){uint32_t i=ord[q];Rng r(i*7+k*131+5);float bf;V3 e=gather(sp[i],sn[i],M[k],r,L,bf);float*o=&val[3*(size_t)i];o[0]=e.x;o[1]=e.y;o[2]=e.z;bk[i]=bf;}});
      fill(val,bk);if(k==nM-1){smooth(val);smooth(val);}
      for(size_t i=0;i<ns*3;i++)L[i]=dir[i]+val[i];}
    cur=val;size_t nl=S.off[P.nt];S.ind.resize(nl*3);S.tot.resize(nl*3);for(size_t i=0;i<nl;i++)for(int c=0;c<3;c++){S.ind[3*i+c]=val[3*(size_t)sx[i]+c];S.tot[3*i+c]=L[3*(size_t)sx[i]+c];}
    if(talk)fprintf(stderr,"light map: %zu places, %d triangles, patch x %.2f\n",ns,P.nt,unit);}
  // places inside other things take the light of their neighbours
  void fill(std::vector<float>&v,std::vector<float>&bk){size_t ns=sp.size();std::vector<uint8_t>bad(ns);size_t nb=0;for(size_t i=0;i<ns;i++){bad[i]=bk[i]>.28f;nb+=bad[i];}if(!nb)return;
    for(int it=0;it<24&&nb;it++){std::vector<float>s(ns*3,0.f),w(ns,0.f);nbr([&](uint32_t a,uint32_t b){if(bad[a]&&!bad[b]){w[a]+=1;for(int c=0;c<3;c++)s[3*(size_t)a+c]+=v[3*(size_t)b+c];}});size_t left=0;for(size_t i=0;i<ns;i++)if(bad[i]){if(w[i]>0){for(int c=0;c<3;c++)v[3*i+c]=s[3*i+c]/w[i];bad[i]=0;}else left++;}if(left==nb)break;nb=left;}}
  template<class F> void nbr(F f){for(int t=0;t<P.nt;t++){if(!(S.mk[t]&1))continue;int R=S.R[t];const uint32_t*s=&sx[S.off[t]];for(int j=0;j<=R;j++)for(int i=0;i+j<=R;i++){uint32_t a=s[lati(R,i,j)];if(i+j<R){uint32_t b=s[lati(R,i+1,j)],c=s[lati(R,i,j+1)];f(a,b);f(b,a);f(a,c);f(c,a);f(b,c);f(c,b);}}}}
  void smooth(std::vector<float>&v){size_t ns=sp.size();std::vector<float>s(v),w(ns,1.f);auto lm=[&](uint32_t i){return .3f*v[3*(size_t)i]+.6f*v[3*(size_t)i+1]+.1f*v[3*(size_t)i+2];};
    for(int t=0;t<P.nt;t++){if(!(S.mk[t]&1)||S.R[t]<3)continue;int R=S.R[t];const uint32_t*q=&sx[S.off[t]];auto one=[&](uint32_t a,uint32_t b){float la=lm(a),lb=lm(b),d=std::fabs(la-lb)/(.5f*(la+lb)+1e-5f),k=.5f*sat(1.5f-d*3);if(k<=0)return;w[a]+=k;w[b]+=k;for(int c=0;c<3;c++){s[3*(size_t)a+c]+=k*v[3*(size_t)b+c];s[3*(size_t)b+c]+=k*v[3*(size_t)a+c];}};
      for(int j=0;j<=R;j++)for(int i=0;i+j<R;i++){uint32_t a=q[lati(R,i,j)],b=q[lati(R,i+1,j)],c=q[lati(R,i,j+1)];one(a,b);one(a,c);one(b,c);}}
    for(size_t i=0;i<ns;i++)for(int c=0;c<3;c++)v[3*i+c]=s[3*i+c]/w[i];}
  void probes(const float*box,float step,int M){for(int k=0;k<3;k++){float e=max(.1f,box[3+k]-box[k]);int m=max(2,min(k==1?9:26,(int)std::ceil(e/(step*(k==1?1.2f:1.f)))+1));S.n[k]=m;S.p0[k]=box[k];S.st[k]=e/(m-1);}
    int N=S.n[0]*S.n[1]*S.n[2];S.sh.assign((size_t)N*27,0.f);S.ok.assign(N,1);std::vector<float>L(sp.size()*3);for(size_t i=0;i<L.size();i++)L[i]=dir[i]+cur[i];
    par(P.T,N,8,[&](int a,int b,int){for(int q=a;q<b;q++){int ix=q%S.n[0],iy=(q/S.n[0])%S.n[1],iz=q/(S.n[0]*S.n[1]);V3 p{S.p0[0]+ix*S.st[0],S.p0[1]+iy*S.st[1],S.p0[2]+iz*S.st[2]};Rng r(q+999);float a0=r();float*c=&S.sh[(size_t)q*27];int nb=0;
        for(int k=0;k<M;k++){float z=1-2*(k+r())/M,s=std::sqrt(max(0.f,1-z*z)),an=6.2831853f*(a0+k*.61803399f);V3 d{s*std::cos(an),z,s*std::sin(an)};Hit h;V3 e;if(!seeRay(P,S,p,d,.0005f,h))e=skyl(P,d);else if(P.mats[P.tmat[h.id]].type==23)e=v3(P.mats[P.tmat[h.id]].em);else{V3 gn=fnorm(h.id)*(float)S.ori[h.id];if(dot(gn,d)>0&&P.mats[P.tmat[h.id]].type!=9&&h.t<1.5f){nb++;continue;}e=rad(h,d,L);}
          const float bs[9]={.282095f,.488603f*d.y,.488603f*d.z,.488603f*d.x,1.092548f*d.x*d.y,1.092548f*d.y*d.z,.315392f*(3*d.z*d.z-1),1.092548f*d.x*d.z,.546274f*(d.x*d.x-d.y*d.y)};static const float cv[9]={1.f,.6666667f,.6666667f,.6666667f,.25f,.25f,.25f,.25f,.25f};for(int i=0;i<9;i++){float w=bs[i]*cv[i];c[3*i]+=e.x*w;c[3*i+1]+=e.y*w;c[3*i+2]+=e.z*w;}}
        float f=12.5663706f/max(1,M-nb);for(int i=0;i<27;i++)c[i]*=f;S.ok[q]=nb<M*.18f;}});
    // probes inside things take the light of their neighbours
    for(int it=0;it<8;it++){std::vector<uint8_t>o2=S.ok;bool any=false;for(int q=0;q<N;q++)if(!S.ok[q]){int x=q%S.n[0],y=(q/S.n[0])%S.n[1],z=q/(S.n[0]*S.n[1]);float w=0;float c[27]={0};for(int d=0;d<6;d++){int X=x+(d==0)-(d==1),Y=y+(d==2)-(d==3),Z=z+(d==4)-(d==5);if(X<0||Y<0||Z<0||X>=S.n[0]||Y>=S.n[1]||Z>=S.n[2])continue;int k=(Z*S.n[1]+Y)*S.n[0]+X;if(!S.ok[k])continue;w++;for(int i=0;i<27;i++)c[i]+=S.sh[(size_t)k*27+i];}if(w>0){for(int i=0;i<27;i++)S.sh[(size_t)q*27+i]=c[i]/w;o2[q]=1;any=true;}}S.ok=o2;if(!any)break;}}
};
static V3 probeE(const Scene&S,V3 p,V3 n){if(!S.n[0])return {0,0,0};float f[3];int i0[3];const float q[3]={p.x,p.y,p.z};for(int k=0;k<3;k++){float x=(q[k]-S.p0[k])/S.st[k];x=max(0.f,min(x,(float)S.n[k]-1.001f));i0[k]=(int)x;f[k]=x-i0[k];}
  float c[27]={0};for(int d=0;d<8;d++){int x=i0[0]+(d&1),y=i0[1]+((d>>1)&1),z=i0[2]+(d>>2);float w=((d&1)?f[0]:1-f[0])*(((d>>1)&1)?f[1]:1-f[1])*((d>>2)?f[2]:1-f[2]);if(w<=0)continue;const float*s=&S.sh[(size_t)((z*S.n[1]+y)*S.n[0]+x)*27];for(int i=0;i<27;i++)c[i]+=w*s[i];}
  V3 e=sh9(c,n);return {max(0.f,e.x),max(0.f,e.y),max(0.f,e.z)};}
