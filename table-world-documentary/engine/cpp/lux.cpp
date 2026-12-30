// lux.cpp - the picture maker of the 3D parts. Many thin samples for a picture (edges, lens, motion, size of the lamps) with shadow maps;
// light that bounces comes from a light map and probes made once for every shot (lux2.h); mirror rays for glossy things; cloth, porcelain, hair, glass.
#include "lux1.h"
#include "ras.h"
#include "lux2.h"
#ifdef LUXTIME
#include <chrono>
static double TM[8];static inline double nowt(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
#define TT(k) {double t_=nowt();TM[k]+=t_-t0_;t0_=t_;}
#define TB double t0_=nowt();
#else
#define TT(k)
#define TB
#endif
struct Cam{V3 o,r,u,f;};
static inline V3 lerp3(const float*a,const float*b,float t){return {a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t};}
struct Cache{int key=-1;std::vector<std::vector<float>>lt;};
static Cache G;
struct Dyn{std::vector<float>amb,tot;Bvh bvh;bool lit=false;};
static inline V3 octd(float a,float b){float x=a*2-1,y=b*2-1,z=1-std::fabs(x)-std::fabs(y),t=max(-z,0.f);x+=x>=0?-t:t;y+=y>=0?-t:t;return norm({x,y,z});}
// how much of an even light round it a surface throws back as shine
static inline float envk(float f0,float ro,float nv){float r0=1-ro,r1=.0425f-.0275f*ro,r2=1.04f-.572f*ro,r3=.022f*ro-.04f,a=min(r0*r0,std::exp2(-9.28f*nv))*r0+r1;return max(0.f,f0*(-1.04f*a+r2)+(1.04f*a+r3));}
static inline V3 tint(const Mat&m,V3 al,float f0){float k=sat((f0-.12f)*2.6f);if(k<=0)return {1,1,1};float mx=mx3(al)+1e-5f;return mix({1,1,1},al*(1/mx),k);}
static inline float lampSee(const Light&L,const Basis&b,const Buf&B,V3 p,V3 n){V3 pb=p+n*L.bias;Vtx s=projL(b,pb,L.res);if(!(s.w>0||!b.persp))return 1;float iw=1/s.w;
  if(b.persp){float fx=s.x*iw-.5f,fy=s.y*iw-.5f;int sx=(int)std::floor(fx),sy=(int)std::floor(fy);if(sx>=0&&sy>=0&&sx<L.res-1&&sy<L.res-1){float ax=fx-sx,ay=fy-sy;const float*q=&B.z[(size_t)sy*L.res+sx];const float lim=s.w-L.bias;auto lt=[&](float z){return (z>0&&1/z<lim)?0.f:1.f;};return (lt(q[0])*(1-ax)+lt(q[1])*ax)*(1-ay)+(lt(q[L.res])*(1-ax)+lt(q[L.res+1])*ax)*ay;}return 1;}
  int sx=(int)std::floor(s.x*iw),sy=(int)std::floor(s.y*iw);if(sx>=0&&sy>=0&&sx<L.res&&sy<L.res){float z=B.z[(size_t)sy*L.res+sx];if(z>s.k+L.bias)return 0;}return 1;}
// the same with a soft edge: every sample looks at its own spot of the lamp, on a thin ray through the heights of the map (q: the spot, 0 to 1 from the middle, and three odd numbers)
#ifndef SOFT
#define SOFT 4   // thin rays a sample, to four spots of the lamp round its middle
#endif
struct Odd{float x,y,u,a,b;};
static struct Odds{Odd t[1024];Odds(){for(int i=0;i<1024;i++){float e[5];const double g[5]={.7548776662,.5698402910,.8191725134,.6710436067,.5497004779};for(int k=0;k<5;k++){double v=.5+g[k]*i;e[k]=(float)(v-std::floor(v));}float r=std::sqrt(e[0]),f=6.2831853f*e[1];t[i]={r*std::cos(f),r*std::sin(f),e[2],e[3]-.5f,e[4]-.5f};}}}ODD;
static inline float lampSoft(const Light&L,const Basis&b,const Buf&B,V3 p,V3 n,const Odd&q){const V3 d=p+n*L.bias-b.o;const float X=dot(d,b.x),Y=dot(d,b.y),Z=dot(d,b.z),h=L.res*.5f;const int R=L.res;const float*z=&B.z[0];float seen=0;
  if(!b.persp){const float s=h/b.s,k=b.D-Z+L.bias,e=L.radius*.76f*s,x0=h+X*s,y0=h+Y*s,g0=.045f*(1+2*q.u);
    for(int r=0;r<SOFT;r++){const float c=r==0?q.x:r==1?-q.x:r==2?-q.y:q.y,f=r==0?q.y:r==1?-q.y:r==2?q.x:-q.x,ex=c*e,ey=f*e,x=x0+((r&1)?-q.a:q.a),y=y0+((r&1)?-q.b:q.b);float t=0,g=g0;bool o=true;
      for(int i=0;i<7;i++){const float xx=x+ex*t,yy=y+ey*t;if(!(xx>=0&&yy>=0&&xx<R&&yy<R))break;if(z[(size_t)(int)yy*R+(int)xx]>k+t){o=false;break;}t=g;g*=3;}seen+=o;}return seen*(1.f/SOFT);}
  if(Z<NEARW)return 1;const float s=h/(b.s*Z),x0=h+X*s,y0=h+Y*s,e=L.radius*.42f*s,g0=.03f*(1+2*q.u)/Z;
  for(int r=0;r<SOFT;r++){const float c=r==0?q.x:r==1?-q.x:r==2?-q.y:q.y,f_=r==0?q.y:r==1?-q.y:r==2?q.x:-q.x,ex=c*e,ey=f_*e,x=x0+((r&1)?-q.a:q.a),y=y0+((r&1)?-q.b:q.b);float t=0,g=g0;bool o=true;
    for(int i=0;i<6;i++){const float f=t/(1-t),xx=x+ex*f,yy=y+ey*f;if(!(xx>=0&&yy>=0&&xx<R&&yy<R))break;if(z[(size_t)(int)yy*R+(int)xx]*(Z*(1-t)-L.bias)>1){o=false;break;}t=g;g*=3;if(t>.92f)break;}seen+=o;}return seen*(1.f/SOFT);}
// what a mirror ray brings back
static V3 mirror(const Params&P,const Scene&S,const Dyn&D,const std::vector<Tx>&X,V3 p,V3 d,float top){Hit h;if(!seeRay(P,S,p,d,.004f,h))h={1e30f,0,0,-1};Hit g=h;bool dy=D.bvh.ok&&D.bvh.trace<false>(&p.x,&d.x,.02f,g,1);
  if(!dy&&h.id<0)return envc(P,d);V3 c;float t;if(dy){t=g.t;const int*T=P.tri+3*(size_t)g.id;const Mat&m=P.mats[P.tmat[g.id]];float b0=1-g.u-g.v;const float*a=&D.tot[3*(size_t)(T[0]-P.nvS)],*b=&D.tot[3*(size_t)(T[1]-P.nvS)],*e=&D.tot[3*(size_t)(T[2]-P.nvS)];V3 E{a[0]*b0+b[0]*g.u+e[0]*g.v,a[1]*b0+b[1]*g.u+e[1]*g.v,a[2]*b0+b[2]*g.u+e[2]*g.v};c=farCol(P,X,g.id,g.u,g.v,5)*E+lampRad(m,top);}
  else{t=h.t;const Mat&m=P.mats[P.tmat[h.id]];c=lampRad(m,top);if(m.type==23)c=v3(m.em)*.8f;else if(m.type!=9)c=c+farCol(P,X,h.id,h.u,h.v,7)*latv(S.tot,S.off[h.id],latw(S.R[h.id],h.u,h.v));}
  float T=std::exp(-P.fogDen*t);if(T<.995f)c=c*T+envs(P,d)*(1-T);return c;}
// one thin sample of the picture: its camera, its triangles, its shade of the moving things
struct Smp{Cam C;V3 eye,sd;float jx,jy,lx,ly,tau;Basis sb;int k;Buf main,ao;std::vector<V3>wp;};
struct Frame{std::vector<float>mir,mra;std::vector<Smp>s;std::vector<Buf>lm;std::vector<Basis>lb;std::vector<float>acc,dep,fg,hz,sq;std::vector<V3>sky1;std::vector<uint8_t>has,cnt,act;};
static Frame FR;
static const int TS=48;   // the picture is worked off in small fields, so that its stuffs and shadows stay at hand
static void prepare(const Params&P,Frame&F,Dyn&D){
  int W=P.W,H=P.H,N=P.N;float tanX=P.tanY*W/H;const bool dynao=P.aoRes>8&&P.nt>P.ntS;const int KL=max(1,min(P.KL,N)),GK=max(1,P.glassK);const int nd=P.nv-P.nvS;
  if((int)F.s.size()<N)F.s.resize(N);F.lm.resize((size_t)max(1,P.nl)*KL);F.lb.resize((size_t)max(1,P.nl)*KL);size_t n=(size_t)W*H;F.acc.assign(n*3,0.f);F.dep.assign(n,0.f);F.hz.assign(P.volDen>0||P.ns?n*3:0,0.f);F.fg.assign(P.fg?n:0,0.f);F.sq.assign(n,0.f);F.mir.assign(n*3,0.f);F.mra.assign(n,0.f);F.sky1.resize(n);F.has.assign(n,0);F.cnt.assign(n,0);F.act.assign(n,1);
  std::vector<V3>wp0(P.nv);memcpy(&wp0[0],P.pos,sizeof(float)*3*P.nv);std::vector<Chunk>chS,chD;chunks(P,wp0,0,P.ntS,chS);chunks(P,wp0,P.ntS,P.nt,chD);
  par(P.T,N,1,[&](int a,int b,int){std::vector<Vtx>vt(P.nv),vs(P.nv);for(int j=a;j<b;j++){Smp&Q=F.s[j];Q.jx=radinv(2,j+1)-.5f;Q.jy=radinv(3,j+1)-.5f;float lr=std::sqrt((j+.5f)/N),la=j*2.39996323f;Q.lx=P.lens*lr*std::cos(la);Q.ly=P.lens*lr*std::sin(la);Q.tau=radinv(5,j+1);Q.k=j%KL;
      Q.C=Cam{lerp3(P.cam,P.cam2,Q.tau),norm(lerp3(P.right,P.right2,Q.tau)),norm(lerp3(P.up,P.up2,Q.tau)),norm(lerp3(P.fwd,P.fwd2,Q.tau))};Q.eye=Q.C.o+Q.C.r*Q.lx+Q.C.u*Q.ly;
      Q.wp.resize(nd);for(int i=0;i<nd;i++)Q.wp[i]=lerp3(P.pos+3*(size_t)(P.nvS+i),P.pos2+3*(size_t)(P.nvS+i),Q.tau);
      float a1=(j+.5f)/N,a2=radinv(2,j+3)*6.2831853f;float cy=1-a1*.93f,sy=std::sqrt(max(0.f,1-cy*cy));Q.sd={sy*std::cos(a2),cy,sy*std::sin(a2)};Q.sb=basisDir(v3(P.aoC),Q.sd*-1.f);Q.sb.persp=false;Q.sb.s=P.aoHalf;Q.sb.D=4000;
      if(dynao){Q.ao.init(P.aoRes,P.aoRes,false);Q.ao.clear();for(int i=0;i<nd;i++)vs[P.nvS+i]=projL(Q.sb,Q.wp[i],P.aoRes);drawChunks(Q.ao,vs,P,chD,Q.sb,false);}
      Q.main.init(W,H,true);Q.main.clear();const Cam&C=Q.C;const V3*S0=(const V3*)P.pos;float hx=W*.5f/tanX,hy=H*.5f/P.tanY,hw=W*.5f,hh=H*.5f,fi=1/P.focus,lx=Q.lx,ly=Q.ly,jx=Q.jx,jy=Q.jy;
      auto tr=[&](const V3*p,int i0,int m){Vtx*o=&vt[i0];
        #pragma GCC ivdep
        for(int i=0;i<m;i++){float dx=p[i].x-C.o.x,dy=p[i].y-C.o.y,dz=p[i].z-C.o.z;float w=dx*C.f.x+dy*C.f.y+dz*C.f.z,x=dx*C.r.x+dy*C.r.y+dz*C.r.z-lx*(1-w*fi),y=dx*C.u.x+dy*C.u.y+dz*C.u.z-ly*(1-w*fi);o[i].x=hx*x+(hw+jx)*w;o[i].y=(hh+jy)*w-hy*y;o[i].w=w;o[i].k=1.f;}};
      tr(S0,0,P.nvS);if(nd)tr(Q.wp.data(),P.nvS,nd);drawRange(Q.main,vt,P.tri,P.tmat,P.mats,0,P.nt,false,(j%GK)==0);}});
  // the lamps from KL places each; what stands still is kept from picture to picture
  const bool keep=P.cacheKey>=0,have=keep&&G.key==P.cacheKey;if(keep&&!have){G.key=-1;G.lt.assign((size_t)max(1,P.nl)*KL,{});}
  par(P.T,P.nl*KL,1,[&](int a,int b,int){std::vector<Vtx>vs(P.nv);for(int ci=a;ci<b;ci++){int l=ci/KL,k=ci%KL;const Light&L=P.lights[l];V3 lp=v3(L.pos),ld=norm(v3(L.dir));const int K_=L.type==1?min(KL,4):KL;if(k>=K_){F.lb[ci]=F.lb[l*KL];continue;}float r=std::sqrt((k+.5f)/K_)*L.radius*(L.type==1?.74f:.90f),an=k*2.39996323f+l;Basis bs=basisDir(lp,ld);
      if(L.type==1){V3 nd_=norm(ld+bs.x*(r*std::cos(an))+bs.y*(r*std::sin(an)));bs=basisDir(lp,nd_);bs.persp=false;bs.s=L.ortho;bs.D=4000;}else{bs.o=lp+bs.x*(r*std::cos(an))+bs.y*(r*std::sin(an));bs.s=std::tan(min(1.45f,std::acos(L.cosOut)+.04f));}
      F.lb[ci]=bs;if(!L.shadow)continue;Buf&B=F.lm[ci];B.init(L.res,L.res,false);if(have&&!G.lt[ci].empty())memcpy(&B.z[0],&G.lt[ci][0],B.z.size()*4);
      else{B.clear();const V3*S0=(const V3*)P.pos;for(int i=0;i<P.nvS;i++)vs[i]=projL(bs,S0[i],L.res);drawChunks(B,vs,P,chS,bs);if(keep)G.lt[ci]=B.z;}
      const Smp&Q=F.s[min(N-1,k)];for(int i=0;i<nd;i++)vs[P.nvS+i]=projL(bs,Q.wp[i],L.res);drawChunks(B,vs,P,chD,bs);}});
  if(keep)G.key=P.cacheKey;
  if(D.lit)par(P.T,nd,1024,[&](int a,int b,int){for(int i=a;i<b;i++){V3 p=F.s[0].wp[i],n=v3(P.nrm+3*(size_t)(P.nvS+i)),o=v3(&D.amb[3*(size_t)i]);for(int l=0;l<P.nl;l++){const Light&L=P.lights[l];if(L.type==1&&L.cosOut<7.5f&&L.cosOut>6.5f)continue;const Basis&b_=F.lb[l*KL];V3 w;float at=1;if(L.type==1)w=b_.z*-1.f;else{V3 d=b_.o-p;float d2=dot(d,d);if(d2>L.reach2)continue;w=d*(1/std::sqrt(d2));float cs=L.type==2?1.f:sstep(L.cosOut,L.cosIn,-dot(w,b_.z));if(cs<=0)continue;at=cs/(d2+.05f);}float nl=dot(n,w);if(nl<=0)continue;if(L.shadow)at*=lampSee(L,b_,F.lm[l*KL],p,n);o=o+v3(L.col)*(at*nl*.3183f);}
        float*q=&D.tot[3*(size_t)i];q[0]=o.x;q[1]=o.y;q[2]=o.z;}});}
static void field(const Params&P,Frame&F,int x0,int y0,int x1,int y1,const std::vector<Tx>&X,const Scene*S,const Dyn&D){
  int W=P.W,H=P.H,N=P.N;float tanX=P.tanY*W/H;const bool dynao=P.aoRes>8&&P.nt>P.ntS;const int RK=max(1,P.refl),GK=max(1,P.glassK),KL=max(1,min(P.KL,N));const int M0=8;const bool adapt=N>M0+1&&P.adapt>0;int volEvery=max(1,N/max(1,P.volSamples));float volW=(float)N/((N+volEvery-1)/volEvery);float Dd[TS*TS];V3 Dv[TS*TS];
  for(int j=0;j<N;j++){const Smp&Q=F.s[j];const Cam&C=Q.C;const V3 eye=Q.eye,sd=Q.sd;const float jx=Q.jx,jy=Q.jy;const V3*wd_=Q.wp.data();const V3*ws=(const V3*)P.pos;const int nS=P.nvS;auto WP=[&](int i)->V3{return i<nS?ws[i]:wd_[i-nS];};const bool dov=(j%volEvery)==0,rj=(j%RK)==0;
    if(adapt&&j==M0){uint8_t hot[TS*TS];bool any=false;for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){size_t i=(size_t)y*W+x;float m=(.3f*F.acc[3*i]+.6f*F.acc[3*i+1]+.1f*F.acc[3*i+2])/M0,v=max(0.f,F.sq[i]/M0-m*m);bool h=v>P.adapt*P.adapt*(m+.012f)*(m+.012f);hot[(y-y0)*TS+x-x0]=h;any|=h;}
      for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){bool a=false;for(int b=max(y0,y-1);b<=min(y1-1,y+1)&&!a;b++)for(int c=max(x0,x-1);c<=min(x1-1,x+1);c++)if(hot[(b-y0)*TS+c-x0]){a=true;break;}F.act[(size_t)y*W+x]=a;}(void)any;}
    for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){size_t pi=(size_t)y*W+x;if(adapt&&j>=M0&&!F.act[pi])continue;int t=Q.main.id[pi];
      float X_=(x+.5f-jx-W*.5f)*tanX/(W*.5f),Y_=-(y+.5f-jy-H*.5f)*P.tanY/(H*.5f);V3 fp=C.o+(C.f+C.r*X_+C.u*Y_)*P.focus;V3 rd=fp-eye;float wf=P.focus;V3 col;float dist;V3 Pp;V3 dirn=norm(rd);
      if(t<0){if(!F.has[pi]){F.sky1[pi]=envc(P,dirn);F.has[pi]=1;}col=F.sky1[pi];dist=3000;Pp=eye+dirn*3000.f;}
      else{
        V3 mcol{0,0,0};float mrou=0;float w=1.f/Q.main.z[pi];Pp=eye+rd*(w/wf);dist=std::sqrt(dot(Pp-eye,Pp-eye));const bool stat=t<P.ntS;
        const int*T=P.tri+3*(size_t)t;const Mat&M=P.mats[P.tmat[t]];V3 A=WP(T[0]),E1=WP(T[1])-A,E2=WP(T[2])-A,gn=cross(E1,E2);float g2=dot(gn,gn)+1e-20f;V3 q=Pp-A;
        float b1=dot(cross(q,E2),gn)/g2,b2=dot(cross(E1,q),gn)/g2;b1=sat(b1);b2=sat(b2);if(b1+b2>1){float s=1/(b1+b2);b1*=s;b2*=s;}float b0=1-b1-b2;
        V3 n=v3(P.nrm+3*(size_t)T[0])*b0+v3(P.nrm+3*(size_t)T[1])*b1+v3(P.nrm+3*(size_t)T[2])*b2;V3 gnn=gn*(1/std::sqrt(g2));if(dot(n,n)<1e-6f)n=gnn;n=norm(n);V3 tang=n,ns=n;
        V3 al=v3(M.alb),em=v3(M.em);float ro=M.rough,f0=M.f0,wet=0;const bool hair=M.type==20;float cv=0;const float px=dist*2*P.tanY/H;
        V3 amb{0,0,0};if(S){if(stat){if(M.type!=3&&M.type!=21)amb=latv(S->ind,S->off[t],latw(S->R[t],b1,b2));}else{const float*a=&D.amb[3*(size_t)(T[0]-P.nvS)],*b=&D.amb[3*(size_t)(T[1]-P.nvS)],*c=&D.amb[3*(size_t)(T[2]-P.nvS)];amb={a[0]*b0+b[0]*b1+c[0]*b2,a[1]*b0+b[1]*b1+c[1]*b2,a[2]*b0+b[2]*b1+c[2]*b2};}}
        if(hair){float u,v;uvAt(P,t,b1,b2,u,v);n=octd(u,v);}
        else if(M.type!=3){V3 d1=v3(P.nrm+3*(size_t)T[1])-v3(P.nrm+3*(size_t)T[0]),d2=v3(P.nrm+3*(size_t)T[2])-v3(P.nrm+3*(size_t)T[0]);const float ig=1/g2;V3 g1=cross(E2,gn)*ig,g2_=cross(gn,E1)*ig;float k2=max(0.f,dot(d1,d1)*dot(g1,g1)+dot(d2,d2)*dot(g2_,g2_)+2*dot(d1,d2)*dot(g1,g2_))*px*px;cv=min(.9f*k2,.55f);float a4=ro*ro*ro*ro+cv;ro=min(1.f,std::sqrt(std::sqrt(a4)));}
        if(!hair&&(M.ntex>=0||M.atex>=0||M.rtex>=0||M.type==11)){const float*u0=P.uv+2*(size_t)T[0],*u1=P.uv+2*(size_t)T[1],*u2=P.uv+2*(size_t)T[2];float du1=(u1[0]-u0[0])*M.su,dv1=(u1[1]-u0[1])*M.sv,du2=(u2[0]-u0[0])*M.su,dv2=(u2[1]-u0[1])*M.sv,dt=du1*dv2-du2*dv1;float u=(u0[0]*b0+u1[0]*b1+u2[0]*b2)*M.su,v=(u0[1]*b0+u1[1]*b1+u2[1]*b2)*M.sv;
          const float den=std::sqrt(std::fabs(dt)/std::sqrt(g2))*px/std::sqrt(max(.18f,std::fabs(dot(n,dirn))));const float lf=flog2(max(1e-9f,den))-.35f+h2(x*7+j*3,y*5+j)*.7f;
          const int ai=M.type==11?(int)(M.p[0]+.5f):M.atex;const Tx*q0=nullptr;int l0=0;Sp sp0{};auto get=[&](int id)->f4{const Tx&q=X[id];if(q0&&q0->w[0]==q.w[0]&&q0->h[0]==q.h[0]&&q0->n==q.n)return rdt(q,l0,sp0);q0=&q;l0=lim(q,(int)max(0.f,lf+.5f*flog2((float)q.w[0]*q.h[0])));sp0=spot(q,l0,u,v);return rdt(q,l0,sp0);};
          if(ai>=0&&ai<(int)X.size()){f4 o=get(ai);f4 c=lin4(o);al=al*V3{c[0],c[1],c[2]};
            if(M.type==11&&M.p[1]>0&&std::fabs(dt)>1e-12f){const Tx&q=X[ai];int l=l0;V3 Tn=norm((E1*dv2-E2*dv1)*(1/dt)),Bn=norm((E2*du1-E1*du2)*(1/dt));float e=1.3f/q.w[l],f=1.3f/q.h[l],a_[3],b_[3];smp(q,l,u+e,v,a_);smp(q,l,u,v+f,b_);float h=o[0]+o[1]+o[2],hx=a_[0]+a_[1]+a_[2]-h,hy=b_[0]+b_[1]+b_[2]-h;n=norm(n-(Tn*hx+Bn*hy)*M.p[1]);}}
          if(M.rtex>=0&&M.rtex<(int)X.size()){f4 o=get(M.rtex);ro=max(.04f,min(1.f,ro*(.35f+1.3f*o[0])));}
          if(M.ntex>=0&&std::fabs(dt)>1e-14f){f4 o=get(M.ntex);V3 Tn=(E1*dv2-E2*dv1)*(1/dt),Bn=(E2*du1-E1*du2)*(1/dt);Tn=norm(Tn-n*dot(n,Tn));Bn=norm(Bn-n*dot(n,Bn));const float s0=M.type==8?M.p[0]:M.bump,s1=M.type==8?M.p[1]:M.bump;n=norm(Tn*((o[0]*2-1)*s0)+Bn*((o[1]*2-1)*s1)+n*max(o[2]*2-1,.15f));}}
        if((M.flags&16)&&P.shoreTex>=0&&Pp.y<P.seaY+.5f){float w=sstep(P.seaY+.21f+.16f*(vn(Pp.x*.9f+3,Pp.z*.9f)-.5f),P.seaY+.03f,Pp.y);al=al*(1-.60f*w);ro=ro+(.20f-ro)*w*.85f;n=norm(mix(n,{0,1,0},w*.7f));f0=f0+(.03f-f0)*w;}
        if(!hair&&dot(n,rd)>0&&M.type!=3){if(dot(gnn,rd)*dot(gnn,n)>0)n=n*-1.f;else n=norm(n-dirn*(dot(n,dirn)*1.02f));}
        if(dot(ns,rd)>0)ns=ns*-1.f;
        switch(M.type){
          case 1:{ // stone paving: worn setts with stains, hairline cracks and damp patches
            float s=M.p[0];float u=Pp.x*s,v=Pp.z*s*1.7f;int r=(int)std::floor(v);u+=(r&1)*.5f;float fu=u-std::floor(u),fv=v-std::floor(v);float ed=min(min(fu,1-fu)*1.7f,min(fv,1-fv));float jn=sstep(.0f,.07f,ed);
            const bool nr=dist<40;float st_=fbm(Pp.x*.21f+31,Pp.z*.26f+4,4),st=(st_-.46f);float tone=.80f+.34f*h2((int)std::floor(u),r)+.45f*(fbm(Pp.x*1.3f,Pp.z*1.3f,nr?5:dist<90?3:1)-(nr?.48f:dist<90?.43f:.27f))+M.p[2]*1.5f*st;
            if(nr){float g=vn(Pp.x*46,Pp.z*46)-.5f+.6f*(vn(Pp.x*110,Pp.z*110)-.5f);tone+=g*.30f*(1-dist/40);float cx=Pp.x*.9f+1.7f*fbm(Pp.x*.7f,Pp.z*.7f+9,3),cz=Pp.z*.9f+1.7f*fbm(Pp.x*.7f+50,Pp.z*.7f,3);float c1=std::fabs(vn(cx*.8f,cz*.8f)-.5f),wd=.010f+.0006f*dist;tone*=1-.55f*(1-sstep(wd*.4f,wd,c1))*(1-dist/40)*sstep(.42f,.55f,vn(Pp.x*.17f,Pp.z*.17f+3));}
            al=al*(max(.12f,tone)*(.42f+.58f*jn));ro=M.rough-.12f*fbm(Pp.x*.35f+3,Pp.z*.35f,2);
            if(M.p[1]>0){wet=M.p[1]*sstep(.36f,.66f,fbm(Pp.x*.13f+7,Pp.z*.21f+2,3)+.05f*(vn(Pp.x*2.1f,Pp.z*2.1f)-.5f));al=al*(1-.50f*wet);ro=ro+(.16f-ro)*wet;}
            if(nr){float nx=vn(Pp.x*9,Pp.z*9)-.5f,nz=vn(Pp.x*9+40,Pp.z*9+7)-.5f;float q=(.13f*(1-dist/40))*(1-.8f*wet);n=norm(n+V3{nx*q,0,nz*q});}break;}
          case 2:{ // planks (p0 plank width, p1 axis 0=x 1=z)
            float a=M.p[1]>.5f?Pp.z:Pp.x,b=M.p[1]>.5f?Pp.x:(std::fabs(n.y)>.5f?Pp.z:Pp.y);float r=b/M.p[0];int ri=(int)std::floor(r);float fr=r-ri;float ed=min(fr,1-fr);
            float g=fbm(a*.9f+ri*7.3f,b*26.f,3);al=al*((.75f+.3f*h2(ri,5)+.5f*(g-.45f))*(.45f+.55f*sstep(0,.06f,ed)));ro=sat(ro+.25f*(g-.45f));break;}
          case 4:{ float u=Pp.x/7.f,v=Pp.y/1.9f;int r=(int)std::floor(v);u+=(r&1)*.5f;float fu=u-std::floor(u),fv=v-std::floor(v);float ed=min(min(fu,1-fu)*3.6f,min(fv,1-fv));al=al*(.86f+.14f*sstep(0,.035f,ed)+.12f*(fbm(Pp.x*.25f,Pp.y*.4f,2)-.42f));break;}
          case 9:{ if(M.p[0]<0){ // a lit cabin window: painted frame, panes, curtains, a lamp inside
            const float*u0=P.uv+2*(size_t)T[0],*u1=P.uv+2*(size_t)T[1],*u2=P.uv+2*(size_t)T[2];float u=u0[0]*b0+u1[0]*b1+u2[0]*b2,v=u0[1]*b0+u1[1]*b1+u2[1]*b2;float du1=u1[0]-u0[0],dv1=u1[1]-u0[1],du2=u2[0]-u0[0],dv2=u2[1]-u0[1],dt=du1*dv2-du2*dv1;V3 Cc=Pp;
            if(std::fabs(dt)>1e-12f){V3 Tn=(E1*dv2-E2*dv1)*(1/dt),Bn=(E2*du1-E1*du2)*(1/dt);Cc=Pp-Tn*(u-.5f)-Bn*(v-.5f);}
            int hx=(int)std::floor(Cc.x*8+.5f),hy=(int)std::floor(Cc.y*8+.5f)*57+(int)std::floor(Cc.z*8+.5f)*131;float a=h2(hx,hy),b=h2(hx+17,hy+5),c=h2(hx+41,hy+23),d=h2(hx+3,hy+61);float eu=min(u,1-u),ev=min(v,1-v);
            if(eu<.050f||ev<.040f||std::fabs(u-.5f)<.020f||std::fabs(v-.66f)<.017f){al={.36f,.33f,.27f};em={0,0,0};}
            else{float lx=(u-(.32f+.36f*c)),ly=(v-.80f)*1.25f;float lamp=std::exp(-(lx*lx+ly*ly)/.016f)+.45f*std::exp(-(lx*lx+ly*ly)/.09f);float room=(.34f+.62f*v*v)*(.55f+.70f*b);V3 w=V3{1.f,.88f,.70f}*room+V3{1.f,.92f,.76f}*(lamp*1.25f*(d>.35f?1.f:.15f));
              float top=.17f+.11f*vn(u*5+a*40,a*9)+(std::fabs(u-.2f-.6f*b)<.10f?.13f:0.f);w=w*(.30f+.70f*sstep(top-.012f,top+.012f,v));
              float cw=(.15f+.42f*a)*(1-.28f*sstep(.55f,.25f,v)+.10f*sstep(.3f,.05f,v));float cu=eu*2;if(cu<cw){float f=.60f+.40f*std::sin(u*74+7*a);w=V3{.92f,.66f,.38f}*((.26f+.36f*b)*(.45f+.75f*f)*(.75f+.45f*v));}
              if(c>.70f&&v>.42f+.22f*d)w=V3{1.f,.80f,.52f}*(.52f+.20f*b)*(.92f+.08f*std::sin(v*150));em=em*w*1.25f;al=al*.3f;}}
            else if(M.atex>=0){em=em*al;al=al*.1f;}   // a lit picture: screen, sign, view out of a window
            break;}
          case 5:{ float q=fbm(Pp.x*.8f+Pp.z*.7f,Pp.y*.9f+Pp.z*.31f,4)-.45f;al=al*(.9f+.35f*q);if(dist<9){float k=.05f*(1-dist/9);float a=Pp.x*31+Pp.z*17,b=Pp.y*29+Pp.z*13;n=norm(n+V3{vn(a,b)-.5f,vn(a+9,b+3)-.5f,vn(a+31,b+17)-.5f}*k);}break;} // plaster
          case 6:{ float a=M.p[1]>.5f?Pp.z:Pp.x;float v=Pp.y/M.p[0];int r=(int)std::floor(v);float u=a/(M.p[0]*1.4f)+(r&1)*.5f;float fv=v-r,fu=u-std::floor(u);al=al*((.8f+.3f*h2((int)std::floor(u),r))*(.6f+.4f*sstep(0,.12f,fv))*(.75f+.25f*sstep(0,.06f,min(fu,1-fu))));break;}
          case 7:{ const float*u0=P.uv+2*(size_t)T[0],*u1=P.uv+2*(size_t)T[1],*u2=P.uv+2*(size_t)T[2];float u=u0[0]*b0+u1[0]*b1+u2[0]*b2,v=u0[1]*b0+u1[1]*b1+u2[1]*b2;float ln=v*M.p[0];int r=(int)std::floor(ln);float f=ln-r;bool in=u>.1f&&u<.9f&&v>.08f&&v<.92f&&f>.3f&&f<.62f&&h2((int)(u*46),r)>.22f&&u<.62f+.28f*h2(r,3);if(in)al=al*.35f;break;}
          case 22:{ // the shade of a lamp that is on: brightest behind the bulb (p0 its height in v, p1 how far it spreads)
            const float*u0=P.uv+2*(size_t)T[0],*u1=P.uv+2*(size_t)T[1],*u2=P.uv+2*(size_t)T[2];float v=u0[1]*b0+u1[1]*b1+u2[1]*b2,d=(v-M.p[0])/max(.05f,M.p[1]);em=em*((.25f+.95f*std::exp(-d*d))*(.80f+.35f*std::fabs(dot(n,dirn))));break;}
        }
        float nv=max(.02f,-dot(n,dirn));
        if(M.type==3){ // water
          float s=P.waveScale,tm=P.time;float hx=0,hz=0;float am=P.wave;
          static const struct WK{float ca[7],sa[7],f[7],sq[7],a[7];WK(){for(int o=0;o<7;o++){float an=.55f+o*1.13f;ca[o]=std::cos(an);sa[o]=std::sin(an);f[o]=.05f*std::pow(1.72f,(float)o);sq[o]=std::sqrt(f[o]*9.8f*6.28f)*.8f;a[o]=.9f/(1+o*.35f);}}}WV;float rs=std::sqrt(s);
          for(int o=0;o<7;o++){float ca=WV.ca[o],sa=WV.sa[o],f=s*WV.f[o];float ph=(Pp.x*ca+Pp.z*sa)*f*6.28f+tm*WV.sq[o]*rs+5*vn(Pp.x*f*1.7f+o*3,Pp.z*f*1.7f);float c=std::cos(ph)*am*WV.a[o];hx+=c*ca;hz+=c*sa;}
          float dd=1/(1+dist*.0016f);hx*=dd;hz*=dd;n=norm(V3{-hx,1,-hz});nv=max(.03f,-dot(n,dirn));float fr=.02f+.98f*std::pow(1-nv,5.f);V3 rf=dirn-n*(2*dot(dirn,n));rf.y=std::fabs(rf.y);
          float cap=fbm(Pp.x*s*.6f+tm*.2f,Pp.z*s*.6f,4);V3 mr;if(S&&(M.flags&1)&&dist<260){V3 r2=norm(V3{rf.x,rf.y+.004f,rf.z});mr=mirror(P,*S,D,X,Pp+V3{0,.02f,0},r2,9.f);}else mr=envc(P,rf);col=al*(.65f+.9f*cap)*v3(P.skyTop)*1.f;V3 foamc{0,0,0};float foam_=0;
          if(P.shoreTex>=0&&P.shoreTex<(int)X.size()){float su=(Pp.x-P.shore[0])/P.shore[2],sv=(Pp.z-P.shore[1])/P.shore[3];if(su>.002f&&su<.998f&&sv>.002f&&sv<.998f){ // shallow water over sand, and the white edge of the waves
            float o_[3];smp(X[P.shoreTex],0,su,1-sv,o_);float d=max(0.f,2.6f-o_[0]*3.2f),ed=sat(min(min(su,1-su),min(sv,1-sv))*12);V3 lit=v3(P.skyTop)*.9f+V3{1.f,.95f,.88f}*((P.sunTint[0]+P.sunTint[1]+P.sunTint[2])*.27f)+V3{.004f,.0045f,.005f};
            V3 sh=V3{.36f*fexp(-2.4f*d),.29f*fexp(-.75f*d),.19f*fexp(-.55f*d)}*lit;col=mix(col,sh,.85f*fexp(-.8f*d)*ed);
            float nz=fbm(Pp.x*3.1f+tm*.10f,Pp.z*3.1f,4),lo=vn(Pp.x*.33f,Pp.z*.33f+4);float sw=.10f+.055f*std::sin(tm*.85f+lo*7);float a_=max(sstep(sw,sw*.55f,d)*sat(nz*3.2f-.80f)*1.25f,sstep(.035f,.006f,d+.02f*nz)*.9f);float w_=std::sin(d*10.5f+tm*1.25f+lo*3.4f);float b_=sstep(.80f,.99f,w_)*sstep(.95f,.20f,d)*sstep(.02f,.10f,d)*sat(nz*2.6f-.65f);foam_=sat(a_+b_)*ed*sstep(.022f,.055f,P.wave);foamc=lit*.92f;fr*=1-.7f*foam_;}}
          col=col+mr*fr*1.15f;if(foam_>0)col=mix(col,foamc,foam_*.9f);
          if(P.wake[3]>0){float sx=P.wake[1]-Pp.x,bx=P.wake[0]-Pp.x,az=std::fabs(Pp.z),bw=P.wake[2],m0=0,m1=0,m2=0;
            if(sx>-8){float hw=bw*.75f+max(0.f,sx)*.075f;float e=std::exp(-max(0.f,sx)/150.f);m0=e*sstep(hw,hw*.35f,az)*sstep(-8,10,sx);}
            if(bx>-3){float arm=4+bx*.23f;float w2=2.f+bx*.035f;m1=std::exp(-bx/115.f)*sstep(w2,0,std::fabs(az-arm))*sstep(-3,12,bx);}
            if(bx>0&&sx<0){float bl=bw*(.18f+.82f*std::sqrt(sat(bx/75.f)))*(.35f+.65f*std::sqrt(sat(-sx/38.f)));m2=.55f*sstep(bl+5.5f,bl+.5f,az)*sstep(0,34,bx)*sstep(0,30,-sx);}
            if(m0+m1+m2>.002f){float nz=fbm(Pp.x*.22f+tm*1.2f,Pp.z*.3f,5);float foam=m0*(.25f+1.3f*sat(nz*2.2f-.75f))+m1*(.2f+1.4f*sat(nz*2.3f-.8f))+m2*sat(nz*2.6f-.9f);foam=sat(foam*P.wake[3]);V3 fc=v3(P.skyTop)*.9f+V3{1.f,.95f,.88f}*((P.sunTint[0]+P.sunTint[1]+P.sunTint[2])*.27f)+V3{.004f,.0045f,.005f};col=mix(col,fc,foam*.75f);}}
          al={0,0,0};f0=.02f;ro=.12f+.1f*sat(dist/300);
        }else col={0,0,0};
        const V3 tn=tint(M,al,f0);const V3 dal=f0>.12f?al*(1-sat((f0-.12f)*1.25f)):al;   // metals have little colour of their own, their shine has it
        if(M.type==21){ // a pane: only what it mirrors; the other samples look through it
          V3 m=S?mirror(P,*S,D,X,Pp+n*.01f,norm(dirn-n*(2*dot(dirn,n))),4.f):envs(P,dirn-n*(2*dot(dirn,n)));float fr=.05f+.95f*p5(1-nv);V3 c=v3(M.alb);col=(m*fr)*(float)GK+c*amb;col={min(col.x,3.f),min(col.y,3.f),min(col.z,3.f)};al=c*.2f;}
        else if(M.type!=3){
          float wd=1;if(dynao){float nd=dot(n,sd);if(nd>0){V3 pb=Pp+n*(P.aoBias*1.5f);Vtx s=projL(Q.sb,pb,P.aoRes);int sx=(int)std::floor(s.x),sy2=(int)std::floor(s.y);if(sx>=0&&sy2>=0&&sx<P.aoRes&&sy2<P.aoRes){float dz=Q.ao.z[(size_t)sy2*P.aoRes+sx]-s.k;if(dz>P.aoBias){float f=sat(1-dz/P.aoFar);wd=1-min(4.f,nd*4/(1+max(n.y,-.4f)))*f*f;}}}}
          V3 E=amb*(wd*P.ambK);col=col+dal*E;if(hair)col=col*.85f;
          if(M.trans>0)col=col+dal*E*(M.trans*.5f);
          if(M.sheen>0){float s=1-nv;col=col+(al*.6f+V3{.4f,.4f,.4f}*lum(al))*E*(M.sheen*s*s*s*2.2f);}
          // shine of the things round it
          const bool mir=S&&((M.flags&1)||wet>.05f);
          if(mir&&cv>.02f){float fr=M.coat>0?M.coat*(.05f+.4f*p5(1-nv)):0.f;col=col+E*fr+E*tn*envk(f0,ro,nv);}
          else if(mir){if(rj){float a=M.coat>0?M.crough:ro;a*=a;const int jj=j/RK;float e1=h2(x,y)+jj*.754877666f,e2=h2(x+171,y+59)+jj*.569840291f;e1-=ffl(e1);e2-=ffl(e2);float c2=(1-e1)/(1+(a*a-1)*e1),ct=std::sqrt(max(0.f,c2)),st=std::sqrt(max(0.f,1-c2)),ph=6.2831853f*e2;const V3 mn=M.coat>0?norm(ns*.85f+n*.15f):n;V3 bx=norm(cross(mn,std::fabs(mn.y)<.9f?V3{0,1,0}:V3{1,0,0})),by=cross(mn,bx);V3 h=norm(bx*(st*std::cos(ph))+by*(st*std::sin(ph))+mn*ct);V3 r=dirn-h*(2*dot(dirn,h));if(dot(r,gnn)*(dot(gnn,dirn)>0?-1.f:1.f)<0)r=norm(r-gnn*(2*dot(r,gnn)));
              V3 mi=mirror(P,*S,D,X,Pp+n*.004f,norm(r),a>.02f?0.f:9.f);float fr;V3 k;if(M.coat>0){fr=M.coat*(.04f+.96f*p5(1-max(.02f,-dot(ns,dirn))));k={1,1,1};}else{fr=f0+(1-f0)*p5(1-nv)*(1-ro)*(1-ro);if(wet>0)fr*=(.25f+.75f*wet);k=tn;}
              if(a>.005f){mcol=mi*k*(fr*(float)RK);mrou=a;}else col=col+mi*k*(fr*(float)RK);}
            if(M.coat>0)col=col+E*tn*envk(f0,ro,nv);}
          else col=col+E*tn*envk(f0,ro,nv);
        }
        // lamps
        bool inNear=false;const bool still=M.type==21;float o_=.06711056f*x+.00583715f*y;o_=52.9829189f*(o_-ffl(o_));const int o0=(int)((o_-ffl(o_))*1024);
        for(int l=0;l<P.nl;l++){const Light&L=P.lights[l];const Basis&b=F.lb[l*KL+(L.type==1?Q.k&3:Q.k)];V3 ld;float at;
          if(L.type==1){ld=b.z*-1.f;at=1;if(L.cosOut>7.5f){if(inNear)continue;}else if(L.cosOut>6.5f){V3 d=Pp-b.o;if(std::fabs(dot(d,b.x))>b.s*.96f||std::fabs(dot(d,b.y))>b.s*.96f)continue;inNear=true;}}
          else{V3 d=b.o-Pp;float d2=dot(d,d);if(d2>L.reach2)continue;float di=std::sqrt(d2);ld=d*(1/di);float c=-dot(ld,b.z);float cs=L.type==2?1.f:sstep(L.cosOut,L.cosIn,c);if(cs<=0)continue;at=cs/(d2+.05f);}
          float nl=dot(n,ld);
          if(hair){if(L.shadow)at*=lampSee(L,b,F.lm[l*KL+(L.type==1?Q.k&3:Q.k)],Pp,n);if(at<=0)continue;V3 lc=v3(L.col)*at;float tl=dot(tang,ld),sl=std::sqrt(max(0.f,1-tl*tl));V3 h=norm(ld-dirn);float wr=sat(nl*.8f+.2f);col=col+al*lc*(sl*wr*.3183f);
            V3 t1=norm(tang+n*.10f),t2=norm(tang-n*.16f);float h1=dot(t1,h),h2_=dot(t2,h),s1=std::sqrt(max(0.f,1-h1*h1)),s2=std::sqrt(max(0.f,1-h2_*h2_));const float e1=min(34.f,2.f/(ro*ro*ro*ro+.002f)),e2=e1*.30f;const V3 li{min(lc.x,2.4f),min(lc.y,2.4f),min(lc.z,2.4f)};col=col+li*(sat(nl*1.3f+.3f)*std::pow(s1,e1)*.020f*M.coat)+(al+V3{.010f,.008f,.006f})*li*(sat(nl+.4f)*std::pow(s2,e2)*.40f*M.coat);continue;}
          float wrap=M.type==8?.25f:M.sss*.30f;float nlw=(nl+wrap)/(1+wrap);const bool thr=M.trans>0&&nl<0;if(nlw<=0&&!thr)continue;
          if(L.shadow){float s=lampSoft(L,b,F.lm[l*KL+(L.type==1?Q.k&3:Q.k)],Pp,thr?n*-1.f:n,ODD.t[(o0+(L.type==1?j>>2:j/KL))&1023]);if(s<=0)continue;at*=s;}
          V3 lc=v3(L.col)*at;if(thr){col=col+dal*lc*(-nl*M.trans*.3183f);if(nlw<=0)continue;}
          if(!still){V3 dc=dal*lc*(nlw*.3183f);if(M.sss>0){float k=M.sss*sat(1-nl*2.2f);dc=dc*V3{1.f+.10f*k,1.f-.10f*k,1.f-.20f*k};}col=col+dc;if(M.sheen>0){float s=1-nv;col=col+(al*.6f+V3{.4f,.4f,.4f}*lum(al))*lc*(nlw*.3183f*M.sheen*s*s*s*2.2f);}}
          if(nl>0){V3 h=norm(ld-dirn);float nh=max(0.f,dot(n,h)),vh=max(0.f,-dot(h,dirn));auto ggx=[&](float r,float f){float a=r*r,a2_=a*a;float dn=nh*nh*(a2_-1)+1;float D_=a2_/(3.1416f*dn*dn+1e-9f);float kk=(r+1)*(r+1)*.125f;float G1=1/((nl*(1-kk)+kk)*(nv*(1-kk)+kk));float F=f+(1-f)*p5(1-vh);return min(D_*F*G1*.25f*nl,2.6f);};
            col=col+lc*tn*ggx(ro,f0);if(M.coat>0){nh=max(0.f,dot(ns,h));col=col+lc*(ggx(std::sqrt(std::sqrt(M.crough*M.crough*M.crough*M.crough+cv)),.04f)*M.coat);}}
        }
        if(M.type==9&&M.p[0]>0){float g=.55f+.9f*h2((int)std::floor(Pp.x*M.p[0]),(int)std::floor(Pp.y*.9f)+(int)std::floor(Pp.z*.37f)*31);em=em*g;}
        col=col+em;
        float dd;float Tt=max(fogT(P,eye,Pp,dd),1-P.fogMax);V3 fc=mix(v3(P.fogCol),v3(P.fogTop),sstep(.0f,.75f,sat(dirn.y*1.6f+.05f)))+glow(P,{dirn.x,max(0.f,dirn.y),dirn.z});col=col*Tt+fc*(1-Tt);if(mrou>0){float*q_=&F.mir[pi*3];q_[0]+=mcol.x*Tt;q_[1]+=mcol.y*Tt;q_[2]+=mcol.z*Tt;F.mra[pi]+=mrou;}
      }
      if(dov){size_t q_=(size_t)(y-y0)*TS+(x-x0);Dd[q_]=dist;Dv[q_]=dirn;}
      if(P.fg&&dist<P.fgDist)F.fg[pi]+=1;
      float*o=&F.acc[pi*3];o[0]+=col.x;o[1]+=col.y;o[2]+=col.z;F.dep[pi]+=dist;F.cnt[pi]++;if(adapt){float m=.3f*col.x+.6f*col.y+.1f*col.z;F.sq[pi]+=m*m;}
    }
    if(dov&&P.volDen>0){auto haze=[&](V3 dirn,float dist,float jit)->V3{V3 vs{0,0,0};for(int l=0;l<P.nl;l++){const Light&L=P.lights[l];if(L.vol<=0)continue;
          if(L.type==1){const Basis&b=F.lb[l*KL+(L.type==1?Q.k&3:Q.k)];float tm=min(dist,P.volMax);int Sx=P.volSteps;float xi=radinv(7,j/volEvery+1);float cs=-dot(dirn,b.z),g=P.volG,ph=(1-g*g)/std::pow(1+g*g-2*g*cs,1.5f),sum=0;
            for(int s=0;s<Sx;s++){float u0=(s+xi)/Sx,t=tm*u0*u0,dt=2*tm*u0/Sx;V3 p=eye+dirn*t;float den=std::exp(-P.volK*max(0.f,p.y-P.volY0)-P.fogDen*.7f*t);if(L.shadow){Vtx q=projL(b,p,L.res);int sx=(int)std::floor(q.x),sy2=(int)std::floor(q.y);if(sx>=0&&sy2>=0&&sx<L.res&&sy2<L.res&&F.lm[l*KL+(L.type==1?Q.k&3:Q.k)].z[(size_t)sy2*L.res+sx]>q.k+L.bias)continue;}sum+=den*dt;}
            vs=vs+v3(L.col)*(sum*L.vol*ph);continue;}const Basis&b=F.lb[l*KL+(L.type==1?Q.k&3:Q.k)];V3 lo=v3(L.pos);V3 oa=lo-eye;float tb=dot(oa,dirn);float hh2=max(dot(oa,oa)-tb*tb,1e-4f);float hh=std::sqrt(hh2);float mx=max(L.col[0],max(L.col[1],L.col[2]))*L.vol*P.volDen*.25f;if(mx<hh*.00035f)continue;
          float tmax=min(dist,tb+60.f);if(tmax<=0)continue;float ta=max(0.f,tb-60.f);if(ta>=tmax)continue;float th0=std::atan((ta-tb)/hh),th1=std::atan((tmax-tb)/hh);int Sx=P.volSteps;float xi=radinv(7,j/volEvery+1);float sum=0;
          for(int s=0;s<Sx;s++){float th=th0+(th1-th0)*((s+xi)/Sx);float t=tb+hh*std::tan(th);V3 p=eye+dirn*t;V3 d=p-lo;float dl=std::sqrt(dot(d,d))+1e-4f;float c=dot(d,b.z)/dl;float cs=sstep(L.cosOut,L.cosIn*.6f+L.cosOut*.4f,c);if(cs<=0)continue;
            if(L.shadow){Vtx q=projL(b,p,L.res);if(q.w>0){float iw=1/q.w;int sx=(int)(q.x*iw),sy2=(int)(q.y*iw);if(sx>=0&&sy2>=0&&sx<L.res&&sy2<L.res){float z=F.lm[l*KL+(L.type==1?Q.k&3:Q.k)].z[(size_t)sy2*L.res+sx];if(z>0&&1/z<q.w-.05f)continue;}}}
            float den=std::exp(-P.volK*max(0.f,p.y-P.volY0)-P.fogDen*.5f*t-dl*.035f);sum+=cs*den;}
          float I=sum*(th1-th0)/(Sx*hh);vs=vs+v3(L.col)*(I*L.vol);}
        return vs*v3(P.volTint)*(P.volDen*volW*.0796f);};
      for(int y=y0;y<y1;y+=2)for(int x=x0;x<x1;x+=2){float mn=1e9f,mx=0;for(int q=0;q<4;q++){int X_=min(x1-1,x+(q&1)),Y_=min(y1-1,y+(q>>1));float d=Dd[(size_t)(Y_-y0)*TS+X_-x0];mn=min(mn,d);mx=max(mx,d);}
        if(mx<mn*1.12f+.05f){float jt=0;V3 v=haze(norm(Dv[(size_t)(y-y0)*TS+x-x0]+Dv[(size_t)(min(y1-1,y+1)-y0)*TS+min(x1-1,x+1)-x0]),(mn+mx)*.5f,jt);for(int q=0;q<4;q++){int X_=x+(q&1),Y_=y+(q>>1);if(X_>=x1||Y_>=y1)continue;float*o=&F.hz[((size_t)Y_*W+X_)*3];o[0]+=v.x;o[1]+=v.y;o[2]+=v.z;}}
        else for(int q=0;q<4;q++){int X_=x+(q&1),Y_=y+(q>>1);if(X_>=x1||Y_>=y1)continue;size_t i=(size_t)Y_*W+X_,i2=(size_t)(Y_-y0)*TS+X_-x0;V3 v=haze(Dv[i2],Dd[i2],0);float*o=&F.hz[i*3];o[0]+=v.x;o[1]+=v.y;o[2]+=v.z;}}
    }
  }
}
static void glints(const Params&P,Frame&F){int W=P.W,H=P.H,N=P.N;float tanX=P.tanY*W/H;for(int j=0;j<N&&P.ns;j++){const Smp&Q=F.s[j];const Cam&C=Q.C;const V3 eye=Q.eye;const float jx=Q.jx,jy=Q.jy,lx=Q.lx,ly=Q.ly;
    for(int s=0;s<P.ns;s++){V3 d=v3(P.spr[s].pos)-C.o;float w=dot(d,C.f);if(w<.2f)continue;float sx=dot(d,C.r)-lx*(1-w/P.focus),sy=dot(d,C.u)-ly*(1-w/P.focus);
      float X_=W*.5f+jx+sx/(w*tanX)*W*.5f,Y_=H*.5f+jy-sy/(w*P.tanY)*H*.5f;float coc=P.lens*std::fabs(1-w/P.focus)/(w*P.tanY)*H*.5f;float r=P.spr[s].size/(w*P.tanY)*H*.5f;float rr=std::sqrt(r*r+coc*coc*5.f/N)+.6f;float gain=(r*r+.2f)/(rr*rr);
      int cx=(int)X_,cy2=(int)Y_;if(cx<-60||cy2<-60||cx>W+60||cy2>H+60)continue;if(cx>=0&&cy2>=0&&cx<W&&cy2<H){float z=Q.main.z[(size_t)cy2*W+cx];if(z>0&&1/z<w-.35f)continue;}
      V3 e=v3(P.spr[s].pos);float dd;float Tt=fogT(P,eye,e,dd);int R=(int)rr+2;
      for(int yy=max(0,cy2-R);yy<=min(H-1,cy2+R);yy++)for(int xx=max(0,cx-R);xx<=min(W-1,cx+R);xx++){float q=std::hypot(xx+.5f-X_,yy+.5f-Y_);float a=sat(rr-q+.5f);if(a<=0)continue;float*o=&F.hz[((size_t)yy*W+xx)*3];for(int c=0;c<3;c++)o[c]+=P.spr[s].col[c]*a*gain*Tt;}}
  }}
extern "C" void lux_render(const Params*Pp,float*out,float*depth){TB
  const Params&P=*Pp;std::vector<Tx>X;setTex(P,X);const Scene*S=(const Scene*)P.bake;Dyn D;int nd=P.nv-P.nvS;
  if(nd>0){D.amb.assign((size_t)nd*3,0.f);if(S){std::vector<uint8_t>hr(nd,0);for(int t=P.ntS;t<P.nt;t++)if(P.mats[P.tmat[t]].type==20)for(int k=0;k<3;k++)hr[P.tri[3*(size_t)t+k]-P.nvS]=1;
      par(P.T,nd,2048,[&](int a,int b,int){for(int i=a;i<b;i++){size_t v=(size_t)i+P.nvS;V3 n=hr[i]?octd(P.uv[2*v],P.uv[2*v+1]):v3(P.nrm+3*v);V3 e=probeE(*S,v3(P.pos+3*v),n);D.amb[3*(size_t)i]=e.x;D.amb[3*(size_t)i+1]=e.y;D.amb[3*(size_t)i+2]=e.z;}});}
    if(S&&P.refl>0&&P.refl<99){D.lit=true;D.tot=D.amb;std::vector<float>pm(P.pos,P.pos+(size_t)P.nv*3);std::vector<uint8_t>mk(P.nt-P.ntS);for(int t=P.ntS;t<P.nt;t++){int y=P.mats[P.tmat[t]].type;mk[t-P.ntS]=(y==10||y==21)?0:1;}D.bvh.build(pm.data(),P.tri+3*(size_t)P.ntS,P.nt-P.ntS,mk.data(),P.ntS,8);}}
  Frame&F=FR;TT(5) prepare(P,F,D);TT(0)
  const int nx=(P.W+TS-1)/TS,ny=(P.H+TS-1)/TS;par(P.T,nx*ny,1,[&](int a,int b,int){for(int q=a;q<b;q++){int x=(q%nx)*TS,y=(q/nx)*TS;field(P,F,x,y,min(P.W,x+TS),min(P.H,y+TS),X,S,D);}});glints(P,F);TT(3)
  size_t n=(size_t)P.W*P.H;{   // blurred mirrors: few rays a pixel, so neighbours of the same depth share them
    const int W=P.W,H=P.H;std::vector<float>dz(n),ro(n);bool any=false;for(size_t i=0;i<n;i++){float s=1.f/max(1,(int)F.cnt[i]);dz[i]=F.dep[i]*s;ro[i]=F.mra[i]*s;for(int q=0;q<3;q++)F.mir[3*i+q]*=s;any|=ro[i]>0;}
    if(any){std::vector<float>b(n*3);for(int it=0;it<3;it++){const int st=1<<it;par(P.T,H,16,[&](int a,int e,int){for(int y=a;y<e;y++)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;float*o=&b[3*i];const float*m=&F.mir[3*i];if(ro[i]<=0||(it==1&&ro[i]<.018f)||(it==2&&ro[i]<.045f)){o[0]=m[0];o[1]=m[1];o[2]=m[2];continue;}float S[3]={0,0,0},w=0;const float id=1.f/(.02f*dz[i]+.01f);for(int v=-2;v<=2;v++)for(int u=-2;u<=2;u++){int X_=x+u*st,Y_=y+v*st;if(X_<0||Y_<0||X_>=W||Y_>=H)continue;size_t j=(size_t)Y_*W+X_;if(ro[j]<=0)continue;float k=(3-std::abs(u))*(3-std::abs(v))*max(0.f,1-std::fabs(dz[j]-dz[i])*id/(1.f+.5f*st*(float)std::abs(v)));if(k<=0)continue;const float*q=&F.mir[3*j];float mx=max(q[0],max(q[1],q[2]));k/=(1.f+mx*2.f);S[0]+=q[0]*k;S[1]+=q[1]*k;S[2]+=q[2]*k;w+=k;}float f=w>0?1.f/w:0;o[0]=S[0]*f;o[1]=S[1]*f;o[2]=S[2]*f;}});F.mir.swap(b);}}
    for(size_t i=0;i<n;i++){float c=(float)max(1,(int)F.cnt[i]);for(int q=0;q<3;q++)F.acc[3*i+q]+=F.mir[3*i+q]*c;}}
  const float sN=1.f/P.N;for(size_t i=0;i<n;i++){const float s=1.f/max(1,(int)F.cnt[i]);for(int q=0;q<3;q++)out[3*i+q]=max(0.f,F.acc[3*i+q]*s+(F.hz.empty()?0.f:F.hz[3*i+q]*sN));if(depth)depth[i]=F.dep[i]*s;if(P.fg)P.fg[i]=F.fg[i]*s;}
}
// light for a shot. cams: places of the camera; box: where the moving things are (6 numbers, or all 0); q: size of the small patches, in picture heights
extern "C" void*lux_bake(const Params*Pp,const float*cams,int nc,const float*box,float step,float q,int cap,const int*M,int nM,int probeRays,int talk){
  const Params&P=*Pp;Scene*S=new Scene;S->nt=P.nt;S->nv=P.nv;S->mk.resize(P.nt);for(int t=0;t<P.nt;t++){const Mat&m=P.mats[P.tmat[t]];int y=m.type;S->mk[t]=y==21?0:y==10?2:(y==9||y==3||y==23)?1:(m.flags&4)?2:3;}
  S->bvh.build(P.pos,P.tri,P.nt,S->mk.data(),0,16);Baker B(P,*S);B.orient(cams,nc);B.lattice(cams,nc,q,cap);B.light(M,nM,talk);if(box[3]>box[0])B.probes(box,step,probeRays);return S;}
extern "C" void lux_free(void*p){delete (Scene*)p;}
template<class T> static void wr(FILE*f,const std::vector<T>&v){uint64_t n=v.size();fwrite(&n,8,1,f);if(n)fwrite(v.data(),sizeof(T),n,f);}
template<class T> static bool rdv(FILE*f,std::vector<T>&v){uint64_t n=0;if(fread(&n,8,1,f)!=1||n>(1ull<<31))return false;v.resize(n);return !n||fread(v.data(),sizeof(T),n,f)==n;}
extern "C" int lux_save(void*p,const char*path){Scene&S=*(Scene*)p;FILE*f=fopen(path,"wb");if(!f)return 0;int h[2]={S.nt,S.nv};fwrite(h,4,2,f);fwrite(S.p0,4,3,f);fwrite(S.st,4,3,f);fwrite(S.n,4,3,f);wr(f,S.off);wr(f,S.R);wr(f,S.ori);wr(f,S.ind);wr(f,S.tot);wr(f,S.sh);wr(f,S.ok);wr(f,S.mk);int e=fclose(f);return e==0;}
extern "C" void*lux_load(const Params*Pp,const char*path){const Params&P=*Pp;FILE*f=fopen(path,"rb");if(!f)return nullptr;Scene*S=new Scene;int h[2];bool ok=fread(h,4,2,f)==2&&h[0]==P.nt&&h[1]==P.nv&&fread(S->p0,4,3,f)==3&&fread(S->st,4,3,f)==3&&fread(S->n,4,3,f)==3&&rdv(f,S->off)&&rdv(f,S->R)&&rdv(f,S->ori)&&rdv(f,S->ind)&&rdv(f,S->tot)&&rdv(f,S->sh)&&rdv(f,S->ok)&&rdv(f,S->mk);fclose(f);if(!ok){delete S;return nullptr;}S->nt=h[0];S->nv=h[1];S->bvh.build(P.pos,P.tri,P.nt,S->mk.data(),0,16);return S;}
#ifdef LUXTIME
extern "C" void lux_act(float*o){size_t n=FR.cnt.size(),a=0;for(size_t i=0;i<n;i++)a+=FR.cnt[i]>8;o[0]=(float)a/n;}
extern "C" void lux_times(double*o){for(int i=0;i<8;i++){o[i]=TM[i];TM[i]=0;}}
#endif
#include "smoke.h"
extern "C" int lux_sizes(int w){return w==0?sizeof(Mat):w==1?sizeof(Light):w==2?sizeof(Sprite):sizeof(Params);}
