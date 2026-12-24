/* A small camera with real light for things that lie on a surface.
   The surface is a height map: every point knows its height, its colour and what it is made of. */
#include <math.h>
#include <stdint.h>
#include <string.h>
static float L_[256]; static int ready=0;
static float EG=1.f; void setglow(float g){ EG=g; }   /* how bright screens are */
static void init(void){ if(ready) return; for(int i=0;i<256;i++){ float c=i/255.f; L_[i]=c<=.04045f?c/12.92f:powf((c+.055f)/1.055f,2.4f);} ready=1; }
static inline float cl(float x,float a,float b){ return x<a?a:x>b?b:x; }
static inline float p5(float x){ float y=x*x; return y*y*x; }
static inline float ss(float a,float b,float x){ x=cl((x-a)/(b-a),0,1); return x*x*(3-2*x); }
static inline float bi(const float*H,int w,int h,float x,float y){ x=cl(x,0,w-1.001f); y=cl(y,0,h-1.001f); int i=(int)x,j=(int)y; float a=x-i,b=y-j; const float*p=H+(long)j*w+i; return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[w]*(1-a)+p[w+1]*a)*b; }
static inline float ne(const float*H,int w,int h,float x,float y){ int i=(int)(x+.5f),j=(int)(y+.5f); i=i<0?0:i>=w?w-1:i; j=j<0?0:j>=h?h-1:j; return H[(long)j*w+i]; }
void blockmax(const float*H,int w,int h,int b,float*o,int bw,int bh){ for(int j=0;j<bh;j++) for(int i=0;i<bw;i++){ float m=-1e9f; int y1=(j+1)*b<h?(j+1)*b:h,x1=(i+1)*b<w?(i+1)*b:w; for(int y=j*b;y<y1;y++) for(int x=i*b;x<x1;x++){ float v=H[(long)y*w+x]; if(v>m) m=v; } o[j*bw+i]=m; } }
/* env: 0-2 light from above, 3-5 light from below, then boxes of 10: direction xyz, half width, half height, softness, rgb, roll */
typedef struct { float d[3],u[3],v[3],w,h,s,c[3],cr,sr; } Box; static Box B_[16]; static int nB=0; static float Sk[6];
static void boxes(const float*E,int nb){ for(int k=0;k<6;k++) Sk[k]=E[k]; nB=nb>16?16:nb; for(int i=0;i<nB;i++){ const float*b=E+6+10*i; Box*q=B_+i; q->d[0]=b[0]; q->d[1]=b[1]; q->d[2]=b[2]; float ux=-b[1],uy=b[0],ul=sqrtf(ux*ux+uy*uy)+1e-6f; ux/=ul; uy/=ul; q->u[0]=ux; q->u[1]=uy; q->u[2]=0; q->v[0]=-b[2]*uy; q->v[1]=b[2]*ux; q->v[2]=b[0]*uy-b[1]*ux; q->w=b[3]; q->h=b[4]; q->s=b[5]; q->c[0]=b[6]; q->c[1]=b[7]; q->c[2]=b[8]; q->cr=cosf(b[9]); q->sr=sinf(b[9]); } }
static inline void envmap(float x,float y,float z,float ro,float*c){
  float u=cl(z*.5f+.5f,0,1); for(int k=0;k<3;k++) c[k]=Sk[3+k]+(Sk[k]-Sk[3+k])*u;
  for(int i=0;i<nB;i++){ const Box*b=B_+i; float d=x*b->d[0]+y*b->d[1]+z*b->d[2]; if(d<=.02f) continue; float id=1.f/d;
    float p=(x*b->u[0]+y*b->u[1])*id,q=(x*b->v[0]+y*b->v[1]+z*b->v[2])*id; float p2=fabsf(p*b->cr-q*b->sr),q2=fabsf(p*b->sr+q*b->cr); float s=b->s+ro*.85f; if(p2>b->w+s||q2>b->h+s) continue; float a=(1-ss(b->w-s*.5f,b->w+s,p2))*(1-ss(b->h-s*.5f,b->h+s,q2))/(1.f+ro*2.2f*s/(b->w+.05f));
    c[0]+=a*b->c[0]; c[1]+=a*b->c[1]; c[2]+=a*b->c[2]; } }
static inline void lit(const float*H,const float*G,int w,int h,float hmax,const float*P,const float*N,const float*V,const float*al,float ro,float me,float em,float co,float ao,float nv,const float*Li,int nl,const float*E,int nb,float*col){
    float px=P[0],py=P[1],pz=P[2],nx=N[0],ny=N[1],nz=N[2],vx=V[0],vy=V[1],vz=V[2]; float a2=ro*ro; a2*=a2; col[0]=col[1]=col[2]=0;
    for(int j=0;j<nl;j++){ const float*q=Li+14*j; float lx,ly,lz,att=1,sz=q[7]; if(q[0]<.5f){ lx=q[1]-px; ly=q[2]-py; lz=q[3]-pz; float d2=lx*lx+ly*ly+lz*lz,d=sqrtf(d2); lx/=d; ly/=d; lz/=d; float e=d/q[8]; att=1.f/(1.f+e*e*e*e)*1.f/(.35f+e*e*.65f); if(q[11]>-1) att*=ss(q[11],q[11]+(1-q[11])*.75f,lz); }
      else { float d=1.f/sqrtf(q[1]*q[1]+q[2]*q[2]+q[3]*q[3]); lx=q[1]*d; ly=q[2]*d; lz=q[3]*d; }
      if(att<.002f) continue; float nd=nx*lx+ny*ly+nz*lz; if(nd<=0) continue; if(G&&q[9]>.5f) att*=bi(G,w,h,px,py); if(att<.002f) continue;
      float sh=1; if(H&&sz<.45f&&lz>.02f&&hmax>pz+.4f){ float t=1.3f,inc=1.3f; float bz=pz+.35f; for(int i=0;i<64;i++){ float z=bz+lz*t; if(z>hmax) break; float d=z-ne(H,w,h,px+lx*t,py+ly*t); float e=d/(t*sz)+.5f; if(e<sh){ sh=e; if(sh<=0){ sh=0; break; } } t+=inc; inc*=1.07f; } sh=sh*sh*(3-2*sh); }
      if(sh<=0) continue; float hx_=lx+vx,hy_=ly+vy,hz_=lz+vz,hl=1.f/sqrtf(hx_*hx_+hy_*hy_+hz_*hz_+1e-9f); hx_*=hl; hy_*=hl; hz_*=hl; float nh=nx*hx_+ny*hy_+nz*hz_,vh=vx*hx_+vy*hy_+vz*hz_; if(nh<0) nh=0; float dd=nh*nh*(a2-1)+1; float D=a2/(3.14159f*dd*dd+1e-7f); float kk=(ro+1)*(ro+1)/8; float Gv=1.f/((nd*(1-kk)+kk)*(nv*(1-kk)+kk)*4); float fr=p5(1-cl(vh,0,1)); float sp=D*Gv; if(sp>24) sp=24;
      float csp=0; if(co>.01f){ float a3=.0009f; float d3=nh*nh*(a3-1)+1; csp=co*(.04f+.96f*fr)*cl(a3/(3.14159f*d3*d3+1e-7f)*.25f,0,30); }
      float base=att*sh*nd; for(int c3=0;c3<3;c3++){ float F0=.04f*(1-me)+al[c3]*me; float F=F0+(1-F0)*fr; col[c3]+=q[4+c3]*base*(al[c3]*(1-me)*(1-F)+sp*F*q[10]+csp*q[10]); } }
    float up=nz*.5f+.5f,rx=2*nv*nx-vx,ry=2*nv*ny-vy,rz=2*nv*nz-vz,ec[3]; envmap(rx,ry,rz,ro,ec); float fe=p5(1-nv)*(1-ro*.7f);
    for(int c3=0;c3<3;c3++){ float am=E[3+c3]+(E[c3]-E[3+c3])*up; float F0=.04f*(1-me)+al[c3]*me; float F=F0+(1-F0)*fe; col[c3]+=al[c3]*(1-me)*am*ao+ec[c3]*F*(.35f+.65f*ao)*(me>.5f?1.f:(1-ro*.75f)); }
    if(em>.003f) for(int c3=0;c3<3;c3++) col[c3]=col[c3]*(1-em)+al[c3]*em*EG;
    if(co>.01f){ float e2[3]; envmap(rx,ry,rz,.03f,e2); float F=.04f+.96f*p5(1-nv); for(int c3=0;c3<3;c3++) col[c3]+=co*F*e2[c3]*1.15f; } }
/* a thing in the air: normals n (w,h,3 in the place), P0 + x*PX + y*PY = where each point is, V = towards the camera */
void sprite(const float*N,const uint8_t*A,const uint8_t*M,int w,int h,const float*P0,const float*PX,const float*PY,const float*V,const float*Li,int nl,const float*E,int nb,float*out){ init(); boxes(E,nb);
  for(int y=0;y<h;y++) for(int x=0;x<w;x++){ long i=(long)y*w+x; const float*n=N+3*i; float al[3]={L_[A[3*i]],L_[A[3*i+1]],L_[A[3*i+2]]}; float P[3]; for(int k=0;k<3;k++) P[k]=P0[k]+PX[k]*x+PY[k]*y; float nn[3]={n[0],n[1],n[2]}; float nv=nn[0]*V[0]+nn[1]*V[1]+nn[2]*V[2]; if(nv<.05f) nv=.05f; const uint8_t*m=M+4*i; lit(0,0,0,0,0,P,nn,V,al,cl(m[0]/255.f,.045f,1),m[1]/255.f,m[2]/255.f,m[3]/255.f,1,nv,Li,nl,E,nb,out+3*i); } }
/* cam: ox,oy,oz, right xyz, down xyz, forward xyz, k, cx, cy   (window pixels)
   lights: each 14: kind(0 lamp,1 far) x y z  r g b  size  reach  gobo  spec  cone(cos)  dirx diry */
void relief(const float*H,const uint8_t*A,const uint8_t*M,const float*AO,const float*G,int w,int h,const float*HM,int bw,int bh,int bs,const float*cam,const float*Li,int nl,const float*E,int nb,float hmax,int W,int Hh,int y0,int y1,float*out,float*dep){
  init(); boxes(E,nb); const float*o=cam,*r=cam+3,*dn=cam+6,*f=cam+9; float k=cam[12],cx=cam[13],cy=cam[14];
  for(int Y=y0;Y<y1;Y++) for(int X=0;X<W;X++){
    float u=(X+.5f-cx)/k,v=(Y+.5f-cy)/k; float dx=r[0]*u+dn[0]*v+f[0],dy=r[1]*u+dn[1]*v+f[1],dz=r[2]*u+dn[2]*v+f[2]; float il=1.f/sqrtf(dx*dx+dy*dy+dz*dz); dx*=il; dy*=il; dz*=il;
    float*c=out+3*((long)(Y-y0)*W+X); if(dz>-.03f){ c[0]=c[1]=c[2]=0; dep[(long)(Y-y0)*W+X]=1e5f; continue; }
    float sg=-o[2]/dz,gx=o[0]+dx*sg,gy=o[1]+dy*sg; float px=gx,py=gy,pz=0,s=sg;
    int bi_=(int)cl(gx/bs,0,bw-1),bj=(int)cl(gy/bs,0,bh-1); float hm=HM[bj*bw+bi_];
    if(hm>.25f){
      float s0=(hm-o[2])/dz; float lx=dx*(sg-s0),ly=dy*(sg-s0),lat=sqrtf(lx*lx+ly*ly); int n=(int)cl(lat/1.35f+1.5f,2,72); float st=(sg-s0)/n; float ps=s0,pd=1e3f; int hit=0;
      for(int i=0;i<=n;i++){ float q=s0+st*i; float z=o[2]+dz*q,hh=bi(H,w,h,o[0]+dx*q,o[1]+dy*q),d=z-hh; if(d<=0){ if(!i){ s=q; hit=1; break; } float lo=ps,hi=q; if(pd-d>3.f){ for(int b=0;b<7;b++){ float m_=(lo+hi)*.5f; float dm=o[2]+dz*m_-bi(H,w,h,o[0]+dx*m_,o[1]+dy*m_); if(dm<=0) hi=m_; else lo=m_; } s=hi; } else s=ps+st*(pd/(pd-d+1e-6f)); hit=1; break; } ps=q; pd=d; }
      if(!hit) s=sg; px=o[0]+dx*s; py=o[1]+dy*s; pz=o[2]+dz*s; if(pz<0) pz=0; }
    int ix=(int)cl(px,0,w-2),iy=(int)cl(py,0,h-2); float ax=cl(px-ix,0,1),ay=cl(py-iy,0,1); long i0=(long)iy*w+ix; float al[3],m[4];
    { const uint8_t*a=A+3*i0,*b=a+3,*c2=a+3*w,*d2=c2+3; float w0=(1-ax)*(1-ay),w1=ax*(1-ay),w2=(1-ax)*ay,w3=ax*ay; for(int q=0;q<3;q++) al[q]=L_[a[q]]*w0+L_[b[q]]*w1+L_[c2[q]]*w2+L_[d2[q]]*w3;
      const uint8_t*ma=M+4*i0,*mb=ma+4,*mc=ma+4*w,*md=mc+4; for(int q=0;q<4;q++) m[q]=(ma[q]*w0+mb[q]*w1+mc[q]*w2+md[q]*w3)/255.f; }
    float hx=(bi(H,w,h,px+1,py)-bi(H,w,h,px-1,py))*.5f,hy=(bi(H,w,h,px,py+1)-bi(H,w,h,px,py-1))*.5f; float nx=-hx,ny=-hy,nz=1; float nl_=1.f/sqrtf(nx*nx+ny*ny+1); nx*=nl_; ny*=nl_; nz*=nl_;
    float vx=-dx,vy=-dy,vz=-dz; float nv=nx*vx+ny*vy+nz*vz; if(nv<.04f) nv=.04f; float ro=cl(m[0],.045f,1),me=m[1],em=m[2],co=m[3]; float ao=bi(AO,w,h,px,py);
    float P[3]={px,py,pz},N[3]={nx,ny,nz},V[3]={vx,vy,vz},col[3]; lit(H,G,w,h,hmax,P,N,V,al,ro,me,em,co,ao,nv,Li,nl,E,nb,col);
    c[0]=col[0]; c[1]=col[1]; c[2]=col[2]; dep[(long)(Y-y0)*W+X]=s; } }
