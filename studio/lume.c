/* lume.c - crisp bodies in designed light: meshes -> picture (linear light, premultiplied b,g,r,a), exact fine lines on them, wires, spots of light.
   Everything is sampled ss x ss times per pixel and drawn band by band. gcc -O3 -march=native -ffast-math -shared -fPIC lume.c -o lume.so -lm */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct { const float *P,*N,*U,*O; const int *I; int nv,nt,mat,on; float M[12]; float tint[3]; float ph; } Body;
typedef struct {
  float alb[3], emit[3];
  float spec, gloss, rimk, rimp, trans, amb;
  int mode, two;                 /* mode 0: solid, 1: only lines of light (engraving) */
  float q[2][6];                 /* line coordinate: q[0..2].object position + q[3..4].uv + q[5]; lines at the half numbers */
  float qw[2], qk[2], qc[2][3];  /* solid bodies: width of the line (share of the distance), strength, colour */
  float w0, w1, minpx, maxpx;    /* engraving: share covered in the dark / in the light */
  float ld[3], lm[3], lc[3];     /* engraving: colour of a line in the dark, in the middle, in the light */
  float fill[3], fa;             /* engraving: what lies between the lines and how much it covers */
  float gain, gam, edge;         /* engraving: light -> tone; edge: extra line on the outline */
  int cell; float cs[2], cf[4], con, wc[3], seed;      /* windows: size of a cell in uv, window inside it, share that is lit, light */
} Mat;
typedef struct { int kind; float p[3], col[3], reach, wrap; } Light;     /* 0 far away (p = direction to it), 1 lamp (p = place) */
typedef struct { float a[3], b[3], w, px, col[3], al; } Wire;
typedef struct { int W,H,ss; float e[3],r[3],u[3],f[3]; float k,cx,cy,nr; const Body*B; int nb; const Mat*M; const Light*L; int nl; const Wire*Z; int nz;
  float sky[3],gnd[3]; float rimc[3],rimd[3]; float fogk,fogc[3],fog0; int y0,y1; float *out,*dep; int clip; } Scene;   /* clip 1: nothing below y=0, 2: nothing above it (the mirror) */
typedef struct { float x[3],y[3],iz[3]; float b[3][3]; float ia; float y0,y1,x0,x1; int body,t; } Tri;
#define DOT(a,b) ((a)[0]*(b)[0]+(a)[1]*(b)[1]+(a)[2]*(b)[2])
static inline float cl(float x,float a,float b){ return x<a?a:x>b?b:x; }
static inline float ss_(float a,float b,float x){ float t=cl((x-a)/(b-a),0,1); return t*t*(3-2*t); }
static inline float hash(int a,int b,int c){ uint32_t h=(uint32_t)a*374761393u+(uint32_t)b*668265263u+(uint32_t)c*2147483647u; h=(h^(h>>13))*1274126177u; h^=h>>16; return (h&0xffffff)/16777216.f; }
static int cmpz(const void*a,const void*b){ float x=((const Wire*)a)->px,y=((const Wire*)b)->px; return x<y?-1:x>y; }
void lume(const Scene*S){
  int ss=S->ss, sw=S->W*ss, y0=S->y0*ss, y1=S->y1*ss; float K=S->k*ss, CX=S->cx*ss, CY=S->cy*ss, nr=S->nr;
  int NT=0; for(int b=0;b<S->nb;b++) if(S->B[b].on) NT+=S->B[b].nt;
  Tri*T=malloc(sizeof(Tri)*(size_t)(2*NT+1)); int n=0;
  float**C=calloc(S->nb,sizeof(float*)), **NW=calloc(S->nb,sizeof(float*));       /* camera space, world normals */
  for(int b=0;b<S->nb;b++){ const Body*B=S->B+b; if(!B->on) continue; const float*M=B->M; float*c=C[b]=malloc(12*(size_t)B->nv), *nw=NW[b]=malloc(12*(size_t)B->nv);
    for(int i=0;i<B->nv;i++){ const float*p=B->P+3*i,*q=B->N+3*i; float w[3],d[3]; for(int j=0;j<3;j++) w[j]=M[4*j]*p[0]+M[4*j+1]*p[1]+M[4*j+2]*p[2]+M[4*j+3];
      for(int j=0;j<3;j++) d[j]=w[j]-S->e[j]; c[3*i]=DOT(d,S->r); c[3*i+1]=DOT(d,S->u); c[3*i+2]=DOT(d,S->f);
      float m[3]; for(int j=0;j<3;j++) m[j]=M[4*j]*q[0]+M[4*j+1]*q[1]+M[4*j+2]*q[2]; float l=1.f/sqrtf(DOT(m,m)+1e-20f); for(int j=0;j<3;j++) nw[3*i+j]=m[j]*l; }
    for(int t=0;t<B->nt;t++){ const int*I=B->I+3*t; float v[4][3],bc[4][3]; int m=0; float z[3]; for(int j=0;j<3;j++) z[j]=c[3*I[j]+2];
      if(z[0]<nr&&z[1]<nr&&z[2]<nr) continue;
      for(int j=0;j<3;j++){ int k=(j+1)%3; const float*A=c+3*I[j],*D=c+3*I[k]; if(z[j]>=nr){ memcpy(v[m],A,12); bc[m][0]=bc[m][1]=bc[m][2]=0; bc[m][j]=1; m++; }
        if((z[j]>=nr)!=(z[k]>=nr)){ float g=(nr-z[j])/(z[k]-z[j]); for(int q=0;q<3;q++) v[m][q]=A[q]+(D[q]-A[q])*g; bc[m][0]=bc[m][1]=bc[m][2]=0; bc[m][j]=1-g; bc[m][k]=g; m++; } }
      for(int h=0;h+2<m;h++){ Tri*R=T+n; int id[3]={0,h+1,h+2}; for(int j=0;j<3;j++){ float iz=1.f/v[id[j]][2]; R->x[j]=CX+v[id[j]][0]*iz*K; R->y[j]=CY-v[id[j]][1]*iz*K; R->iz[j]=iz; memcpy(R->b[j],bc[id[j]],12); }
        float ar=(R->x[1]-R->x[0])*(R->y[2]-R->y[0])-(R->x[2]-R->x[0])*(R->y[1]-R->y[0]); if(fabsf(ar)<1e-7f) continue; R->ia=1.f/ar;
        R->y0=fminf(R->y[0],fminf(R->y[1],R->y[2])); R->y1=fmaxf(R->y[0],fmaxf(R->y[1],R->y[2])); R->x0=fminf(R->x[0],fminf(R->x[1],R->x[2])); R->x1=fmaxf(R->x[0],fmaxf(R->x[1],R->x[2]));
        if(R->y1<y0||R->y0>y1||R->x1<0||R->x0>sw) continue; R->body=b; R->t=t; n++; } } }
  int bh=192*ss; if(bh>y1-y0) bh=y1-y0; float*zb=malloc(sizeof(float)*(size_t)sw*bh), *co=malloc(16*(size_t)sw*bh); int*ib=malloc(sizeof(int)*(size_t)sw*bh);
  /* wires: project once */
  float*WZ=malloc(sizeof(float)*(size_t)(S->nz*6+1)); int*won=malloc(sizeof(int)*(size_t)(S->nz+1));
  for(int i=0;i<S->nz;i++){ const Wire*Q=S->Z+i; float a[3],b[3],d[3]; for(int j=0;j<3;j++) d[j]=Q->a[j]-S->e[j]; a[0]=DOT(d,S->r);a[1]=DOT(d,S->u);a[2]=DOT(d,S->f); for(int j=0;j<3;j++) d[j]=Q->b[j]-S->e[j]; b[0]=DOT(d,S->r);b[1]=DOT(d,S->u);b[2]=DOT(d,S->f);
    won[i]=!(a[2]<nr&&b[2]<nr); if(!won[i]) continue; if(a[2]<nr){ float g=(nr-a[2])/(b[2]-a[2]); for(int j=0;j<3;j++) a[j]+=(b[j]-a[j])*g; } if(b[2]<nr){ float g=(nr-b[2])/(a[2]-b[2]); for(int j=0;j<3;j++) b[j]+=(a[j]-b[j])*g; }
    float*w=WZ+6*i; w[0]=CX+a[0]/a[2]*K; w[1]=CY-a[1]/a[2]*K; w[2]=1/a[2]; w[3]=CX+b[0]/b[2]*K; w[4]=CY-b[1]/b[2]*K; w[5]=1/b[2]; }
  for(int by=y0;by<y1;by+=bh){ int be=by+bh; if(be>y1) be=y1; size_t N=(size_t)sw*(be-by); memset(zb,0,N*4); memset(co,0,N*16); for(size_t i=0;i<N;i++) ib[i]=-1;
    for(int i=0;i<n;i++){ Tri*R=T+i; if(R->y1<by||R->y0>be) continue; int ya=(int)ceilf(R->y0-.5f), yb=(int)floorf(R->y1-.5f); if(ya<by) ya=by; if(yb>be-1) yb=be-1; int xa=(int)ceilf(R->x0-.5f), xb=(int)floorf(R->x1-.5f); if(xa<0) xa=0; if(xb>sw-1) xb=sw-1; if(xa>xb) continue;
      float e1x=(R->y[2]-R->y[0])*R->ia, e1y=-(R->x[2]-R->x[0])*R->ia, e2x=-(R->y[1]-R->y[0])*R->ia, e2y=(R->x[1]-R->x[0])*R->ia; float dz1=R->iz[1]-R->iz[0], dz2=R->iz[2]-R->iz[0];
      for(int y=ya;y<=yb;y++){ float py=y+.5f-R->y[0]; float vy=S->f[1]+S->u[1]*(CY-(y+.5f))/K, vx=S->r[1]/K; float*z=zb+(size_t)sw*(y-by); int*id=ib+(size_t)sw*(y-by);
        for(int x=xa;x<=xb;x++){ float px=x+.5f-R->x[0]; float b1=px*e1x+py*e1y, b2=px*e2x+py*e2y; if(b1<0||b2<0||b1+b2>1) continue; float iz=R->iz[0]+b1*dz1+b2*dz2; if(iz>z[x]){ if(S->clip){ float wy=S->e[1]+(vy+vx*(x+.5f-CX))/iz; if(S->clip==1?wy<0:wy>0) continue; } z[x]=iz; id[x]=i; } } } }
    for(int y=by;y<be;y++){ float*c4=co+(size_t)sw*4*(y-by); int*id=ib+(size_t)sw*(y-by);
      for(int x=0;x<sw;x++){ int i=id[x]; if(i<0) continue; Tri*R=T+i; const Body*B=S->B+R->body; const Mat*A=S->M+B->mat; const int*I=B->I+3*R->t; float*o=c4+4*x;
        float e1x=(R->y[2]-R->y[0])*R->ia, e1y=-(R->x[2]-R->x[0])*R->ia, e2x=-(R->y[1]-R->y[0])*R->ia, e2y=(R->x[1]-R->x[0])*R->ia; float px=x+.5f-R->x[0], py=y+.5f-R->y[0], b1=px*e1x+py*e1y, b2=px*e2x+py*e2y;
        float bb[3][3]; int need=(A->mode==1||A->qk[0]>0||A->qk[1]>0||A->cell)?3:1; float z0=0;
        for(int h=0;h<need;h++){ float c1=b1+(h==1?e1x:h==2?e1y:0), c2=b2+(h==1?e2x:h==2?e2y:0), c0=1-c1-c2; float w0=c0*R->iz[0],w1=c1*R->iz[1],w2=c2*R->iz[2], s=w0+w1+w2; if(h==0) z0=1.f/s; s=1.f/(fabsf(s)<1e-12f?1e-12f:s); w0*=s;w1*=s;w2*=s; for(int j=0;j<3;j++) bb[h][j]=w0*R->b[0][j]+w1*R->b[1][j]+w2*R->b[2][j]; }
        float N_[3]={0,0,0}, p[3]={0,0,0}, uv[2]={0,0}, oc=0; const float*nw=NW[R->body],*cc=C[R->body]; float V[3]={0,0,0};
        for(int j=0;j<3;j++){ float w=bb[0][j]; const float*a=nw+3*I[j],*q=B->P+3*I[j]; for(int k=0;k<3;k++){ N_[k]+=w*a[k]; p[k]+=w*q[k]; V[k]+=w*cc[3*I[j]+k]; } uv[0]+=w*B->U[2*I[j]]; uv[1]+=w*B->U[2*I[j]+1]; oc+=B->O?w*B->O[I[j]]:w; }
        float l=1.f/sqrtf(DOT(N_,N_)+1e-20f); for(int k=0;k<3;k++) N_[k]*=l; float wp[3]; for(int k=0;k<3;k++) wp[k]=S->e[k]+V[0]*S->r[k]+V[1]*S->u[k]+V[2]*S->f[k];
        float vd[3]; for(int k=0;k<3;k++) vd[k]=S->e[k]-wp[k]; float dist=sqrtf(DOT(vd,vd)); for(int k=0;k<3;k++) vd[k]/=dist; float nv=DOT(N_,vd); if(nv<0){ for(int k=0;k<3;k++) N_[k]=-N_[k]; nv=-nv; }
        float al[3]; for(int k=0;k<3;k++) al[k]=A->alb[k]*B->tint[k]; float hemi=.5f+.5f*N_[1]; float Lc[3]; for(int k=0;k<3;k++) Lc[k]=(S->gnd[k]+(S->sky[k]-S->gnd[k])*hemi)*A->amb*oc; float sp[3]={0,0,0};
        for(int j=0;j<S->nl;j++){ const Light*Q=S->L+j; float d[3],at=1; if(Q->kind==0) memcpy(d,Q->p,12); else { for(int k=0;k<3;k++) d[k]=Q->p[k]-wp[k]; float r=sqrtf(DOT(d,d)+1e-9f); for(int k=0;k<3;k++) d[k]/=r; float g=r/Q->reach; at=1.f/(1.f+g*g); at*=at*1.f+0.f; }
          float nl=DOT(N_,d); float df=cl((nl+Q->wrap)/(1+Q->wrap),0,1); float bk=A->trans>0?A->trans*cl(-nl*.85f+.15f,0,1):0; float vis=Q->kind==0?(.35f+.65f*oc):(.55f+.45f*oc); for(int k=0;k<3;k++) Lc[k]+=Q->col[k]*at*(df+bk)*vis;
          if(A->spec>0&&nl>0){ float h[3]; for(int k=0;k<3;k++) h[k]=d[k]+vd[k]; float hl=1.f/sqrtf(DOT(h,h)+1e-12f); float nh=cl(DOT(N_,h)*hl,0,1); float q=powf(nh,A->gloss)*A->spec*at*vis; for(int k=0;k<3;k++) sp[k]+=Q->col[k]*q; } }
        float rm=A->rimk*powf(cl(1-nv,0,1),A->rimp)*(.15f+.85f*cl(DOT(N_,S->rimd)*.7f+.5f,0,1)); float out[3], a_=1;
        float qv[2],fw[2]; for(int s=0;s<2;s++){ if(A->mode!=1&&A->qk[s]<=0) continue; if(A->mode==1&&s) continue; const float*q=A->q[s]; float v3[3]; for(int h=0;h<3;h++){ float t=q[5]+B->ph; for(int j=0;j<3;j++){ const float*pp=B->P+3*I[j],*uu=B->U+2*I[j]; t+=bb[h][j]*(q[0]*pp[0]+q[1]*pp[1]+q[2]*pp[2]+q[3]*uu[0]+q[4]*uu[1]); } v3[h]=t; } qv[s]=v3[0]; fw[s]=sqrtf((v3[1]-v3[0])*(v3[1]-v3[0])+(v3[2]-v3[0])*(v3[2]-v3[0]))*ss+1e-9f; }
        if(A->mode==1){
          float t=(Lc[0]*.0722f+Lc[1]*.7152f+Lc[2]*.2126f)*A->gain; t+=rm+(sp[0]+sp[1]+sp[2])*.33f*A->gain; t=powf(cl(t,0,1.6f),A->gam); float tt=cl(t,0,1); float sh=A->w0+(A->w1-A->w0)*tt, spx=1.f/fw[0]; float w=cl(sh*spx,A->minpx,A->maxpx); float d=fabsf(qv[0]-floorf(qv[0])-.5f)*spx; float cv=cl(w*.5f-d+.5f,0,1); float far=ss_(1.6f,3.6f,spx); cv=cv*far+(1-far)*cl(w/spx,0,1)*.8f;
          float ed=A->edge>0?A->edge*ss_(.62f,.97f,1-nv):0; float c[3]; for(int k=0;k<3;k++) c[k]=tt<.5f?A->ld[k]+(A->lm[k]-A->ld[k])*tt*2:A->lm[k]+(A->lc[k]-A->lm[k])*(tt*2-1); float ex=t>1?1+(t-1)*1.2f:1; float br=.30f+.70f*tt;
          for(int k=0;k<3;k++) out[k]=A->fill[k]*(.35f+1.3f*tt)*A->fa*(1-cv)*B->tint[k]+c[k]*cv*ex*br*B->tint[k]*1.35f+c[k]*ed*.5f+A->emit[k]; a_=A->fa+(1-A->fa)*cl(cv*1.2f,0,1); }
        else { for(int k=0;k<3;k++) out[k]=al[k]*Lc[k]+sp[k]+A->emit[k]*B->tint[k]+S->rimc[k]*rm*(.4f+.6f*oc);
          for(int s=0;s<2;s++) if(A->qk[s]>0){ float spx=1.f/fw[s], d=fabsf(qv[s]-floorf(qv[s])-.5f)*spx, w=A->qw[s]*spx; float mn=.9f, g=1; if(w<mn){ g=w/mn; w=mn; } float cv=cl(w*.5f-d+.5f,0,1)*ss_(2.f,5.f,spx)*A->qk[s]*(.35f+.65f*g); for(int k=0;k<3;k++) out[k]=out[k]*(1-cv)+cv*(A->qc[s][k]*(al[k]*Lc[k]*2.f+S->rimc[k]*.05f)); }
          if(A->cell){ float cu=uv[0]/A->cs[0], cv=uv[1]/A->cs[1]; int iu=(int)floorf(cu), iv=(int)floorf(cv); float fu=cu-iu, fv=cv-iv; float du=0,dv=0; { float u1=0,u2=0,v1=0,v2=0; for(int j=0;j<3;j++){ u1+=bb[1][j]*B->U[2*I[j]]; u2+=bb[2][j]*B->U[2*I[j]]; v1+=bb[1][j]*B->U[2*I[j]+1]; v2+=bb[2][j]*B->U[2*I[j]+1]; } du=(fabsf(u1-uv[0])+fabsf(u2-uv[0]))/A->cs[0]*ss*.7f+1e-6f; dv=(fabsf(v1-uv[1])+fabsf(v2-uv[1]))/A->cs[1]*ss*.7f+1e-6f; }
            float m=cl((fu-A->cf[0])/du+.5f,0,1)*cl((A->cf[1]-fu)/du+.5f,0,1)*cl((fv-A->cf[2])/dv+.5f,0,1)*cl((A->cf[3]-fv)/dv+.5f,0,1); float h=hash(iu,iv,(int)A->seed+R->body); float lit=h<A->con?(.45f+.9f*hash(iv,iu,7)):.012f; for(int k=0;k<3;k++) out[k]=out[k]*(1-m)+m*A->wc[k]*lit; } }
        if(S->fogk>0){ float g=1-expf(-S->fogk*fmaxf(0,dist-S->fog0)); for(int k=0;k<3;k++) out[k]=out[k]*(1-g)+S->fogc[k]*g*a_; }
        o[0]=out[0];o[1]=out[1];o[2]=out[2];o[3]=a_; } }
    for(int i=0;i<S->nz;i++){ if(!won[i]) continue; const Wire*Q=S->Z+i; float*w=WZ+6*i; float dx=w[3]-w[0],dy=w[4]-w[1],L2=dx*dx+dy*dy+1e-9f; float mz=fmaxf(w[2],w[5]); float r=fmaxf(Q->w*mz*K*.5f,Q->px*ss*.5f); if(fmaxf(w[1],w[4])+r+1<by||fminf(w[1],w[4])-r-1>be) continue;
      int ya=(int)fmaxf(by,floorf(fminf(w[1],w[4])-r-1)), yb=(int)fminf(be-1,ceilf(fmaxf(w[1],w[4])+r+1));
      for(int y=ya;y<=yb;y++){ float py=y+.5f; float xl,xr; if(fabsf(dy)<1e-3f){ xl=fminf(w[0],w[3]); xr=fmaxf(w[0],w[3]); } else { float g=(py-w[1])/dy, rr=(r+1)*sqrtf(L2)/fabsf(dy), x=w[0]+dx*g; xl=fmaxf(x-rr,fminf(w[0],w[3])-r-1); xr=fminf(x+rr,fmaxf(w[0],w[3])+r+1); }
        int xa=(int)fmaxf(0,floorf(xl-r-1)), xb=(int)fminf(sw-1,ceilf(xr+r+1)); float*z=zb+(size_t)sw*(y-by), *c4=co+(size_t)sw*4*(y-by);
        for(int x=xa;x<=xb;x++){ float ax=x+.5f-w[0], ay=py-w[1]; float g=cl((ax*dx+ay*dy)/L2,0,1); float ex=ax-dx*g, ey=ay-dy*g, d=sqrtf(ex*ex+ey*ey); float iz=w[2]+(w[5]-w[2])*g; if(iz<z[x]*.9985f) continue; float wr=Q->w*iz*K*.5f, m=Q->px*ss*.5f, al=1; if(wr<m){ al=cl(wr/m,.25f,1); wr=m; } float cv=cl(wr-d+.5f,0,1)*al*Q->al; if(cv<=0) continue; float*o=c4+4*x; for(int k=0;k<3;k++) o[k]=o[k]*(1-cv)+Q->col[k]*cv; o[3]+= (1-o[3])*cv; } } }
    for(int y=by/ss;y<be/ss;y++){ float*o=S->out+(size_t)S->W*4*(y-S->y0); float*dp=S->dep?S->dep+(size_t)S->W*(y-S->y0):0; for(int x=0;x<S->W;x++){ float s[4]={0,0,0,0},zm=0; for(int j=0;j<ss;j++) for(int i=0;i<ss;i++){ size_t q=(size_t)sw*(y*ss+j-by)+x*ss+i; for(int k=0;k<4;k++) s[k]+=co[4*q+k]; if(zb[q]>zm) zm=zb[q]; } float g=1.f/(ss*ss); for(int k=0;k<4;k++) o[4*x+k]=s[k]*g; if(dp) dp[x]=zm>0?1.f/zm:1e9f; } } }
  free(zb);free(co);free(ib);free(T);free(WZ);free(won); for(int b=0;b<S->nb;b++){ free(C[b]); free(NW[b]); } free(C); free(NW);
}
/* how much of the open sky every vertex sees: ortho depth pictures from nd directions */
void openness(const float*P,const float*N,int nv,const int*I,int nt,const float*D,int nd,int res,float bias,float*O){
  float lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9}; for(int i=0;i<nv;i++) for(int k=0;k<3;k++){ float v=P[3*i+k]; if(v<lo[k]) lo[k]=v; if(v>hi[k]) hi[k]=v; } float c[3],R=0; for(int k=0;k<3;k++){ c[k]=(lo[k]+hi[k])/2; R+=(hi[k]-lo[k])*(hi[k]-lo[k])/4; } R=sqrtf(R)*1.02f; float*z=malloc(4*(size_t)res*res); float*sx=malloc(12*(size_t)nv); float*W=calloc(nv,4); memset(O,0,4*(size_t)nv);
  for(int d=0;d<nd;d++){ const float*f=D+3*d; float up[3]={0,1,0}; if(fabsf(f[1])>.9f){ up[0]=1; up[1]=0; } float r[3]={up[1]*f[2]-up[2]*f[1],up[2]*f[0]-up[0]*f[2],up[0]*f[1]-up[1]*f[0]}; float l=1/sqrtf(DOT(r,r)); for(int k=0;k<3;k++) r[k]*=l; float u[3]={f[1]*r[2]-f[2]*r[1],f[2]*r[0]-f[0]*r[2],f[0]*r[1]-f[1]*r[0]}; float s=res*.5f/R;
    for(int i=0;i<res*res;i++) z[i]=-1e9f; for(int i=0;i<nv;i++){ float q[3]; for(int k=0;k<3;k++) q[k]=P[3*i+k]-c[k]; sx[3*i]=res*.5f+DOT(q,r)*s; sx[3*i+1]=res*.5f+DOT(q,u)*s; sx[3*i+2]=DOT(q,f); }
    for(int t=0;t<nt;t++){ const float*a=sx+3*I[3*t],*b=sx+3*I[3*t+1],*g=sx+3*I[3*t+2]; float ar=(b[0]-a[0])*(g[1]-a[1])-(g[0]-a[0])*(b[1]-a[1]); if(fabsf(ar)<1e-9f) continue; float ia=1/ar; int x0=(int)fmaxf(0,ceilf(fminf(a[0],fminf(b[0],g[0]))-.5f)),x1=(int)fminf(res-1,floorf(fmaxf(a[0],fmaxf(b[0],g[0]))-.5f)),y0=(int)fmaxf(0,ceilf(fminf(a[1],fminf(b[1],g[1]))-.5f)),y1=(int)fminf(res-1,floorf(fmaxf(a[1],fmaxf(b[1],g[1]))-.5f));
      for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float px=x+.5f-a[0],py=y+.5f-a[1]; float b1=(px*(g[1]-a[1])-py*(g[0]-a[0]))*ia,b2=(py*(b[0]-a[0])-px*(b[1]-a[1]))*ia; if(b1<0||b2<0||b1+b2>1) continue; float h=a[2]+(b[2]-a[2])*b1+(g[2]-a[2])*b2; if(h>z[y*res+x]) z[y*res+x]=h; } }
    for(int i=0;i<nv;i++){ float w=DOT(N+3*i,f); if(w<=0.02f) continue; int x=(int)cl(sx[3*i],0,res-1),y=(int)cl(sx[3*i+1],0,res-1); W[i]+=w; if(sx[3*i+2]>z[y*res+x]-bias-bias*2*(1-w)) O[i]+=w; } }
  for(int i=0;i<nv;i++) O[i]=W[i]>0?O[i]/W[i]:1; free(z);free(sx);free(W); }
/* soft round lights, added to a float picture b,g,r: x,y,radius,strength b,g,r ; shape: a bright core and a wide faint halo */
void spots(float*im,int W,int H,int ch,const float*q,int n,float halo){ for(int i=0;i<n;i++){ const float*p=q+6*i; float r=p[2], R=r*(halo>0?7.f:2.6f)+1.5f; int x0=(int)fmaxf(0,p[0]-R),x1=(int)fminf(W-1,p[0]+R),y0=(int)fmaxf(0,p[1]-R),y1=(int)fminf(H-1,p[1]+R); float g=1/(r*r);
  for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float dx=x+.5f-p[0],dy=y+.5f-p[1],d=(dx*dx+dy*dy)*g; float v=expf(-d*1.1f)+halo/(1+d*1.6f)*cl(1-(dx*dx+dy*dy)/(R*R),0,1); float*o=im+(size_t)ch*(y*(size_t)W+x); o[0]+=p[3]*v;o[1]+=p[4]*v;o[2]+=p[5]*v; } } }
/* is a point of the space seen? share of a small square of the depth picture that lies behind it */
void seen(const float*dep,int W,int H,const float*q,int n,int r,float bias,float*o){ for(int i=0;i<n;i++){ int x=(int)q[3*i],y=(int)q[3*i+1]; float z=q[3*i+2]; int c=0,m=0; if(z<=0||x<-r||y<-r||x>=W+r||y>=H+r){ o[i]=0; continue; } for(int j=-r;j<=r;j++) for(int k=-r;k<=r;k++){ int X=x+k,Y=y+j; if(X<0||Y<0||X>=W||Y>=H) continue; c++; if(dep[(size_t)Y*W+X]>=z-bias) m++; } o[i]=c?(float)m/c:0; } }
/* light -> screen: a filmic curve, b,g,r float -> 8 bit */
void film_(const float*a,uint8_t*o,size_t n,int ch,float ex,const float*dith,int nd){ for(size_t i=0;i<n;i++) for(int k=0;k<3;k++){ float x=a[ch*i+k]*ex; x=x<0?0:x; x=(x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f); x=x>1?1:x; x=x<=.0031308f?x*12.92f:1.055f*powf(x,1/2.4f)-.055f; float v=x*255.f+.5f+(dith?dith[(i*3+k)%nd]:0); o[3*i+k]=v<0?0:v>255?255:(uint8_t)v; } }
