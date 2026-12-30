// vol.cpp - heavy clouds as real volumes: a baked grid (density, lamp light, sky light, inner glow) that the camera can fly over, past, under and through
#include <cmath>
#include <cstdint>
#include <vector>
#include <thread>
#include <algorithm>
#include <cstring>
#if defined(__SSE4_1__)
#include <immintrin.h>
#else   // other processors: the same with the vectors of the compiler
#define TW_PLAIN 1
typedef float __m128 __attribute__((vector_size(16)));
static inline __m128 _mm_set1_ps(float a){return (__m128){a,a,a,a};}
static inline __m128 _mm_setzero_ps(){return (__m128){0,0,0,0};}
static inline __m128 _mm_setr_ps(float a,float b,float c,float d){return (__m128){a,b,c,d};}
static inline __m128 _mm_add_ps(__m128 a,__m128 b){return a+b;}
static inline __m128 _mm_sub_ps(__m128 a,__m128 b){return a-b;}
static inline __m128 _mm_mul_ps(__m128 a,__m128 b){return a*b;}
static inline void _mm_storeu_ps(float*o,__m128 v){std::memcpy(o,&v,16);}
#endif
using std::min;using std::max;using std::vector;
static inline uint32_t h3(int x,int y,int z,uint32_t s){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u+s*1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);}
static inline float vn(float x,float y,float z,uint32_t s){int X=(int)floorf(x),Y=(int)floorf(y),Z=(int)floorf(z);float a=x-X,b=y-Y,c=z-Z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);auto g=[&](int i,int j,int k){return (h3(X+i,Y+j,Z+k,s)&0xffffff)/16777215.f;};
 float p=g(0,0,0)*(1-a)+g(1,0,0)*a,q=g(0,1,0)*(1-a)+g(1,1,0)*a,r=g(0,0,1)*(1-a)+g(1,0,1)*a,t=g(0,1,1)*(1-a)+g(1,1,1)*a;return (p*(1-b)+q*b)*(1-c)+(r*(1-b)+t*b)*c;}
static inline float wor(float x,float y,float z,uint32_t s,int wrap=0){int X=(int)floorf(x),Y=(int)floorf(y),Z=(int)floorf(z);float m=9;for(int k=-1;k<=1;k++)for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){int a0=X+i,b0=Y+j,c0=Z+k;uint32_t h=wrap?h3((a0+wrap)%wrap,(b0+wrap)%wrap,(c0+wrap)%wrap,s):h3(a0,b0,c0,s);float a=a0+(h&1023)/1023.f-x,b=b0+((h>>10)&1023)/1023.f-y,c=c0+((h>>20)&1023)/1023.f-z;float d=a*a+b*b+c*c;if(d<m)m=d;}return sqrtf(m);}
static inline float sat(float x){return x<0?0:x>1?1:x;}
struct Blob{float x,y,z,r;};
// box: x -1..1, z -az..az, y -ay..ay ; the same unit in all directions
extern "C" void vol_bake(int nx,int ny,int nz,uint32_t sd,int kind,const float*L,uint8_t*out,int T){
 float ay=(float)ny/nx,az=(float)nz/nx;auto R=[&](int i){return (h3(i,7,13,sd)&0xffffff)/16777215.f;};vector<Blob>B;int n=kind==0?30:kind==1?26:15;
 for(int i=0;i<n;i++){float an=R(i)*6.2832f,q=sqrtf(R(i+100));float x=q*cosf(an)*.70f,z=q*sinf(an)*az*.66f,e=sqrtf(max(0.f,1-q*q));float r,y;
   if(kind==0){r=(.13f+.20f*R(i+50))*(.62f+.60f*e);y=-ay*.42f+ay*(.10f+.80f*R(i+90))*e;}else if(kind==1){r=(.13f+.13f*R(i+50))*(.72f+.5f*e);y=-ay*.25f+ay*.38f*R(i+90)*e;}else{r=(.20f+.20f*R(i+50))*(.7f+.4f*e);y=-ay*.36f+ay*.62f*R(i+90)*e;}
   B.push_back({x,y,z,r});}
 if(kind!=1)for(int i=0;i<5;i++)B.push_back({(i-2)*.21f+(R(i+400)-.5f)*.1f,-ay*.30f+ay*.22f*R(i+410),(R(i+420)-.5f)*.45f*az,(.24f+.08f*R(i+430))*(kind==2?1.15f:1.f)});else for(int i=0;i<6;i++)B.push_back({(i-2.5f)*.24f,-ay*.20f,(R(i+420)-.5f)*.5f*az,.21f+.06f*R(i+430)});
 vector<float>D((size_t)nx*ny*nz);
 auto job=[&](int th){for(int k=th;k<nz;k+=T)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){float x=(i+.5f)/nx*2-1,y=((j+.5f)/ny*2-1)*ay,z=((k+.5f)/nz*2-1)*az;float m=-9;for(auto&b:B){float dx=x-b.x,dy=(y-b.y)*(y<b.y?1.75f:1.02f),dz=z-b.z;float d=1-sqrtf(dx*dx+dy*dy+dz*dz)/b.r;m=max(m,d);}
   float v=0;if(m>-.80f){float qx=x+.10f*(vn(x*3+5,y*3,z*3,sd+90)-.5f)*2,qy=y+.10f*(vn(x*3,y*3+9,z*3,sd+91)-.5f)*2,qz=z+.08f*(vn(x*3,y*3,z*3+4,sd+92)-.5f)*2;float w=0,a=.60f,f=kind==1?5.4f:4.4f;for(int o=0;o<3;o++){float ax=.8f*qx-.6f*qy,by=.6f*qx+.8f*qy;qx=ax;float t=.92f*by-.39f*qz;qz=.39f*by+.92f*qz;qy=t;w+=a*(1-wor(qx*f,qy*f,qz*f,sd+o*17));f*=2.05f;a*=.48f;}
     float g=.6f*vn(x*1.7f+3,y*1.7f,z*1.7f,sd+60)+.3f*vn(x*3.7f+3,y*3.7f,z*3.7f,sd+61);float d=m*.92f+(w-.58f)*(kind==0?.98f:.66f)+(g-.45f)*(kind==0?.55f:.40f)+(kind==0?0.f:.05f);v=sat((d-.03f)*3.4f);
     float eg=min(min(1-fabsf(x),(1-fabsf(y)/ay)*ay),(1-fabsf(z)/az)*az);v*=sat(eg*16);}
   D[((size_t)k*ny+j)*nx+i]=v;}};
 {vector<std::thread>t;for(int i=0;i<T;i++)t.emplace_back(job,i);for(auto&q:t)q.join();}
 float vs=2.f/nx;size_t sl=(size_t)nx*nz;vector<float>od(sl,0.f),nd(sl);vector<float>K((size_t)nx*ny*nz),A((size_t)nx*ny*nz,0.f);float ox=L[0]/L[1],oz=L[2]/L[1],ds=vs/L[1];const float E=30.f;
 for(int j=ny-1;j>=0;j--){for(int k=0;k<nz;k++)for(int i=0;i<nx;i++){float x=i+ox,z=k+oz;int X=(int)floorf(x),Z=(int)floorf(z);float a=x-X,c=z-Z;auto g=[&](int p,int q){return (p<0||q<0||p>=nx||q>=nz)?0.f:od[(size_t)q*nx+p];};float o=(g(X,Z)*(1-a)+g(X+1,Z)*a)*(1-c)+(g(X,Z+1)*(1-a)+g(X+1,Z+1)*a)*c;float d=D[((size_t)k*ny+j)*nx+i];nd[(size_t)k*nx+i]=o+d*ds;float q=(o+d*ds*.5f)*E;K[((size_t)k*ny+j)*nx+i]=.72f*expf(-q*.60f)+.20f*expf(-q*.15f)+.08f*expf(-q*.04f);}od.swap(nd);}
 auto sweep=[&](int ax,int dir,float w){int N[3]={nx,ny,nz};size_t S[3]={1,(size_t)nx,(size_t)nx*ny};int b=(ax+1)%3,c=(ax+2)%3;for(int q=0;q<N[c];q++)for(int p=0;p<N[b];p++){float o=0;for(int s=0;s<N[ax];s++){int i=dir>0?N[ax]-1-s:s;size_t id=i*S[ax]+p*S[b]+q*S[c];o+=D[id]*vs*.5f;A[id]+=w*expf(-o*E*.30f);o+=D[id]*vs*.5f;}}};
 sweep(1,1,.34f);sweep(0,1,.15f);sweep(0,-1,.15f);sweep(2,1,.15f);sweep(2,-1,.15f);sweep(1,-1,.06f);
 float gx=(R(301)-.5f)*.5f,gz=(R(302)-.5f)*.5f*az,gy=-ay*.12f;
 for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){size_t id=((size_t)k*ny+j)*nx+i;float x=(i+.5f)/nx*2-1-gx,y=((j+.5f)/ny*2-1)*ay-gy,z=((k+.5f)/nz*2-1)*az-gz;float r=sqrtf(x*x+y*y*1.6f+z*z),d=D[id];float g=1.f/(1+powf(r/.30f,2.8f))*(.45f+.55f*(1-d));float pw=1-.30f*expf(-d*5.f);uint8_t*o=out+id*4;o[0]=(uint8_t)(d*255+.5f);o[1]=(uint8_t)(sat(K[id]*pw)*255+.5f);o[2]=(uint8_t)(sat(A[id])*255+.5f);o[3]=(uint8_t)(sat(g)*255+.5f);}
}
extern "C" void vol_coarse(int nx,int ny,int nz,const uint8_t*d,uint8_t*c){int X=(nx+7)/8,Y=(ny+7)/8,Z=(nz+7)/8;std::fill(c,c+(size_t)X*Y*Z,0);for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++)if(d[(((size_t)k*ny+j)*nx+i)*4]>1)for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)for(int e=-1;e<=1;e++){int p=(i+e)/8,q=(j+b)/8,r=(k+a)/8;if(p>=0&&q>=0&&r>=0&&p<X&&q<Y&&r<Z)c[((size_t)r*Y+q)*X+p]=1;}}
static const int DN=64;static vector<uint8_t>DT;
static void detail(){if(!DT.empty())return;vector<uint8_t>t((size_t)DN*DN*DN);for(int k=0;k<DN;k++)for(int j=0;j<DN;j++)for(int i=0;i<DN;i++){float x=(float)i/DN,y=(float)j/DN,z=(float)k/DN;float w=.58f*(1-wor(x*6,y*6,z*6,5,6))+.28f*(1-wor(x*12,y*12,z*12,6,12))+.14f*(1-wor(x*24,y*24,z*24,7,24));t[((size_t)k*DN+j)*DN+i]=(uint8_t)(sat((w-.30f)*1.9f)*255);}DT.swap(t);}
static inline float dfetch(float x,float y,float z){float fx=floorf(x),fy=floorf(y),fz=floorf(z);int X=(int)fx&63,Y=(int)fy&63,Z=(int)fz&63,X1=(X+1)&63,Y1=(Y+1)&63,Z1=(Z+1)&63;float a=x-fx,b=y-fy,c=z-fz;const uint8_t*p=&DT[0];auto g=[&](int i,int j,int k){return (float)p[((size_t)k*DN+j)*DN+i];};float u=(g(X,Y,Z)*(1-a)+g(X1,Y,Z)*a)*(1-b)+(g(X,Y1,Z)*(1-a)+g(X1,Y1,Z)*a)*b,v=(g(X,Y,Z1)*(1-a)+g(X1,Y,Z1)*a)*(1-b)+(g(X,Y1,Z1)*(1-a)+g(X1,Y1,Z1)*a)*b;return (u*(1-c)+v*c)*(1/255.f);}
#ifdef TW_PLAIN
static inline __m128 px(const uint8_t*p){return (__m128){(float)p[0],(float)p[1],(float)p[2],(float)p[3]};}
#else
static inline __m128 px(const uint8_t*p){return _mm_cvtepi32_ps(_mm_cvtepu8_epi32(_mm_cvtsi32_si128(*(const int*)p)));}
#endif
static inline __m128 mixp(__m128 a,__m128 b,__m128 t){return _mm_add_ps(a,_mm_mul_ps(_mm_sub_ps(b,a),t));}
struct Inst{float c[3],s[3],yaw,ext,er,glow;};
struct Box{float o[3],d[3],t0,t1;};
static bool enter(const Inst&I,const float*e,const float*D,Box&b){float cy=cosf(I.yaw),sy=sinf(I.yaw);float p[3]={e[0]-I.c[0],e[1]-I.c[1],e[2]-I.c[2]};float o[3]={cy*p[0]+sy*p[2],p[1],-sy*p[0]+cy*p[2]},d[3]={cy*D[0]+sy*D[2],D[1],-sy*D[0]+cy*D[2]};b.t0=.02f;b.t1=1e9f;for(int i=0;i<3;i++){b.o[i]=o[i]/I.s[i]+.5f;b.d[i]=d[i]/I.s[i];float q=fabsf(b.d[i])<1e-7f?1e-7f:b.d[i];float a=(0-b.o[i])/q,c=(1-b.o[i])/q;if(a>c)std::swap(a,c);b.t0=max(b.t0,a);b.t1=min(b.t1,c);}return b.t1>b.t0;}
// one cloud, seen by the camera: premultiplied radiance + cover
extern "C" void vol_render(int nx,int ny,int nz,const uint8_t*g,const uint8_t*co,const float*cam,int W,int H,int x0,int y0,int w,int h,int sc,const float*dep,const float*inst,const float*col,float*out,int frame,int T){
 detail();const Inst&I=*(const Inst*)inst;const float*e=cam,*r=cam+3,*u=cam+6,*f=cam+9;float tn=cam[12];const float*Lk=col,*Ah=col+3,*Al=col+6,*Gl=col+9,*Ld=col+12,*Fc=col+15;float fd=col[18];int CX=(nx+7)/8,CY=(ny+7)/8;float vox=I.s[0]/nx;float dscale=26.f;
 auto job=[&](int th){for(int j=th;j<h;j+=T)for(int i=0;i<w;i++){float*o=out+((size_t)j*w+i)*4;o[0]=o[1]=o[2]=o[3]=0;float X=x0+(i+.5f)*sc,Y=y0+(j+.5f)*sc;float a=(X-W*.5f)/(H*.5f)*tn,b=-(Y-H*.5f)/(H*.5f)*tn;float D[3];for(int c=0;c<3;c++)D[c]=f[c]+r[c]*a+u[c]*b;float l=1/sqrtf(D[0]*D[0]+D[1]*D[1]+D[2]*D[2]);for(int c=0;c<3;c++)D[c]*=l;Box B;if(!enter(I,e,D,B))continue;if(dep){int xi=min(W-1,max(0,(int)X)),yi=min(H-1,max(0,(int)Y));B.t1=min(B.t1,dep[(size_t)yi*W+xi]);}if(B.t1<=B.t0)continue;
   float cs=D[0]*Ld[0]+D[1]*Ld[1]+D[2]*Ld[2];float hg=.70f+.30f*(1-.36f)/powf(1+.36f-1.2f*cs,1.5f);
   float ig=52.9829189f*fmodf(.06711056f*i+.00583715f*j+.61803f*(frame&7),1.f);ig-=floorf(ig);float t=B.t0+ig*vox;float Tr=1;__m128 C=_mm_setzero_ps();
   while(t<B.t1&&Tr>.012f){float qx=B.o[0]+B.d[0]*t,qy=B.o[1]+B.d[1]*t,qz=B.o[2]+B.d[2]*t;float x=qx*nx-.5f,y=qy*ny-.5f,z=qz*nz-.5f;int Xc=(int)(qx*nx)>>3,Yc=(int)(qy*ny)>>3,Zc=(int)(qz*nz)>>3;Xc=max(0,min(CX-1,Xc));Yc=max(0,min(CY-1,Yc));Zc=max(0,min((nz+7)/8-1,Zc));
     if(!co[((size_t)Zc*CY+Yc)*CX+Xc]){t+=vox*4.f;continue;}
     float ds=max(vox*1.15f,t*tn/H*2.f*1.1f);
     x=max(0.f,min(nx-1.001f,x));y=max(0.f,min(ny-1.001f,y));z=max(0.f,min(nz-1.001f,z));int xi=(int)x,yi=(int)y,zi=(int)z;const uint8_t*p=g+(((size_t)zi*ny+yi)*nx+xi)*4;size_t sy=(size_t)nx*4,sz=(size_t)nx*ny*4;__m128 fx=_mm_set1_ps(x-xi),fy=_mm_set1_ps(y-yi),fz=_mm_set1_ps(z-zi);
     __m128 v=mixp(mixp(mixp(px(p),px(p+4),fx),mixp(px(p+sy),px(p+sy+4),fx),fy),mixp(mixp(px(p+sz),px(p+sz+4),fx),mixp(px(p+sz+sy),px(p+sz+sy+4),fx),fy),fz);float q[4];_mm_storeu_ps(q,v);float d=q[0]*(1/255.f);
     if(d>.004f){float wx=e[0]+D[0]*t,wy=e[1]+D[1]*t,wz=e[2]+D[2]*t;float n=dfetch(wx*dscale,wy*dscale,wz*dscale);d=sat((d-I.er*(1-n)*(1.15f-d))/(1-I.er*.45f));
       if(d>.004f){float al=1-expf(-d*I.ext*ds);float k=q[1]*(1/255.f)*hg*(.86f+.28f*n),am=q[2]*(1/255.f),gg=q[3]*(1/255.f)*I.glow;float ft=fd>0?expf(-fd*t):1.f;float c0=(Lk[0]*k+Ah[0]*am+Al[0]*(1-am)+Gl[0]*gg)*ft+Fc[0]*(1-ft),c1=(Lk[1]*k+Ah[1]*am+Al[1]*(1-am)+Gl[1]*gg)*ft+Fc[1]*(1-ft),c2=(Lk[2]*k+Ah[2]*am+Al[2]*(1-am)+Gl[2]*gg)*ft+Fc[2]*(1-ft);
         C=_mm_add_ps(C,_mm_mul_ps(_mm_set1_ps(Tr*al),_mm_setr_ps(c0,c1,c2,1.f)));Tr*=1-al;}}
     t+=ds;}
   _mm_storeu_ps(o,C);if(Tr<=.012f)for(int c=0;c<4;c++)o[c]/=max(o[3],1e-4f);}};
 vector<std::thread>t;for(int i=0;i<T;i++)t.emplace_back(job,i);for(auto&q:t)q.join();}
// how much lamp light gets through one cloud to the given points (multiplied into tr)
extern "C" void vol_shadow(int nx,int ny,int nz,const uint8_t*g,const float*inst,const float*L,int n,const float*P,float*tr,int steps){
 const Inst&I=*(const Inst*)inst;for(int i=0;i<n;i++){if(tr[i]<.01f)continue;Box B;if(!enter(I,P+3*i,L,B))continue;float ds=(B.t1-B.t0)/steps,o=0;for(int s=0;s<steps;s++){float t=B.t0+(s+.5f)*ds;int x=(int)((B.o[0]+B.d[0]*t)*nx),y=(int)((B.o[1]+B.d[1]*t)*ny),z=(int)((B.o[2]+B.d[2]*t)*nz);x=max(0,min(nx-1,x));y=max(0,min(ny-1,y));z=max(0,min(nz-1,z));o+=g[(((size_t)z*ny+y)*nx+x)*4]*(1/255.f);}tr[i]*=expf(-o*ds*I.ext*.30f);}}
