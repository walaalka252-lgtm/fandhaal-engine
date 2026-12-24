// threads of light: additive, soft-edged, in float so hundreds of faint strands add up smoothly
#include <math.h>
#include <stdlib.h>
typedef float f;
// pts: n*m*2, al: n*m, wd: n*m (radius px), col: n*3 ; buf: h*w*3
void silk(f*buf,int w,int h,const f*pts,const f*al,const f*wd,const f*col,int n,int m){
  for(int i=0;i<n;i++){ const f*p=pts+i*m*2,*a=al+i*m,*r=wd+i*m,*c=col+i*3;
    for(int j=0;j<m-1;j++){ f x0=p[j*2],y0=p[j*2+1],x1=p[j*2+2],y1=p[j*2+3]; if(!(x0==x0)||!(x1==x1)) continue;
      f a0=a[j],a1=a[j+1]; if(a0<=.0008f&&a1<=.0008f) continue; f rm=fmaxf(r[j],r[j+1])+1.f;
      if((x0<-rm&&x1<-rm)||(x0>w+rm&&x1>w+rm)||(y0<-rm&&y1<-rm)||(y0>h+rm&&y1>h+rm)) continue;
      f dx=x1-x0,dy=y1-y0,L=sqrtf(dx*dx+dy*dy); if(L<1e-4f) continue; f st=fminf(.9f,.45f*fminf(r[j],r[j+1])+.25f); int k=(int)ceilf(L/st); if(k>4000) k=4000; f dl=L/k;
      for(int q=0;q<k;q++){ f u=(q+.5f)/k,x=x0+dx*u,y=y0+dy*u,ra=r[j]+(r[j+1]-r[j])*u,A=(a0+(a1-a0)*u); if(A<=0) continue; f R=ra<.8f?.8f:ra; A*=ra<.8f?ra/.8f:1.f;
        int X0=(int)floorf(x-R),X1=(int)ceilf(x+R),Y0=(int)floorf(y-R),Y1=(int)ceilf(y+R); if(X1<0||Y1<0||X0>=w||Y0>=h) continue; if(X0<0)X0=0; if(Y0<0)Y0=0; if(X1>=w)X1=w-1; if(Y1>=h)Y1=h-1;
        f s=A*dl/(1.0667f*R),ir=1.f/(R*R);
        for(int yy=Y0;yy<=Y1;yy++){ f ey=(yy-y)*(yy-y)*ir; if(ey>=1) continue; f*b=buf+(yy*w+X0)*3; for(int xx=X0;xx<=X1;xx++,b+=3){ f d=ey+(xx-x)*(xx-x)*ir; if(d>=1) continue; d=1-d; d=d*d*s; b[0]+=d*c[0]; b[1]+=d*c[1]; b[2]+=d*c[2]; } } } } } }
// soft round points
void dots(f*buf,int w,int h,const f*xy,const f*r,const f*al,const f*col,int n){
  for(int i=0;i<n;i++){ f x=xy[i*2],y=xy[i*2+1],R=r[i],A=al[i]; if(!(x==x)||A<=.002f||R<=.05f) continue; if(R<.9f){A*=R*R/.81f;R=.9f;} const f*c=col+i*3;
    int X0=(int)floorf(x-R),X1=(int)ceilf(x+R),Y0=(int)floorf(y-R),Y1=(int)ceilf(y+R); if(X1<0||Y1<0||X0>=w||Y0>=h) continue; if(X0<0)X0=0; if(Y0<0)Y0=0; if(X1>=w)X1=w-1; if(Y1>=h)Y1=h-1; f ir=1.f/R;
    for(int yy=Y0;yy<=Y1;yy++){ f*b=buf+(yy*w+X0)*3; for(int xx=X0;xx<=X1;xx++,b+=3){ f d=sqrtf((xx-x)*(xx-x)+(yy-y)*(yy-y))*ir; if(d>=1) continue; f q=(1-d)*(R<2.2f?1.6f:3.0f); if(q>1)q=1; q*=A; b[0]+=q*c[0]; b[1]+=q*c[1]; b[2]+=q*c[2]; } } } }
