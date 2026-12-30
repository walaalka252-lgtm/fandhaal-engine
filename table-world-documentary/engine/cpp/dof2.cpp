// dof2.cpp - lens blur in two layers: what is nearer than the focus lies over the rest with a soft edge
#include <vector>
#include <cmath>
#include <thread>
#include <algorithm>
using std::min;using std::max;
extern "C" void dof2(int W,int H,const float*im,const float*dep,float*out,float lens,float focus,float tanY,float rmax,int T){
  size_t N=(size_t)W*H;std::vector<float>coc(N);std::vector<char>nr(N);
  for(size_t i=0;i<N;i++){float d=max(dep[i],.05f);coc[i]=min(rmax,std::fabs(1-d/focus)*lens/(d*tanY)*H*.5f);nr[i]=d<focus&&coc[i]>.55f;}
  const int S=16;int tw=(W+S-1)/S,th=(H+S-1)/S;std::vector<float>tm((size_t)tw*th,0.f),td=tm;
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float&q=tm[(size_t)(y/S)*tw+x/S];q=max(q,coc[(size_t)y*W+x]);}
  for(int y=0;y<th;y++)for(int x=0;x<tw;x++){float q=0;for(int b=-2;b<=2;b++)for(int a=-2;a<=2;a++){int X=x+a,Y=y+b;if(X<0||Y<0||X>=tw||Y>=th)continue;float v=tm[(size_t)Y*tw+X];if(max(std::abs(a),std::abs(b))==2&&v<S)continue;q=max(q,v);}td[(size_t)y*tw+x]=q;}
  auto band=[&](int ya,int yb){float ox[132],oy[132],rr[132];for(int ty=ya/S;ty*S<yb;ty++)for(int tx=0;tx<tw;tx++){float R=td[(size_t)ty*tw+tx];int n=R<.6f?0:min(128,max(12,(int)(3.1416f*R*R*.5f)));
    for(int k=0;k<n;k++){float r=R*std::sqrt((k+.5f)/n),a=k*2.39996323f;ox[k]=r*std::cos(a);oy[k]=r*std::sin(a);rr[k]=r;}float A=n?R*R/n:0,sp=n?std::sqrt(A)*.5f:0;   // A: area of one sample over pi
    for(int y=max(ya,ty*S);y<min(yb,ty*S+S);y++)for(int x=tx*S;x<min(W,tx*S+S);x++){size_t i=(size_t)y*W+x;if(!n){out[3*i]=im[3*i];out[3*i+1]=im[3*i+1];out[3*i+2]=im[3*i+2];continue;}
      float ci=coc[i],di=dep[i];bool ni=nr[i];float F[3]={0,0,0},B[3]={0,0,0},al=0,be=0;
      if(ni){float w=min(1.f,A/(max(ci,.8f)*max(ci,.8f)));al=w;for(int c=0;c<3;c++)F[c]=im[3*i+c]*w;}else{float w=1/(ci*ci/max(.3183f,A)+1.f);be=w;for(int c=0;c<3;c++)B[c]=im[3*i+c]*w;}
      for(int k=0;k<n;k++){float fx=x+ox[k],fy=y+oy[k];fx=fx<0?0:fx>W-1.001f?W-1.001f:fx;fy=fy<0?0:fy>H-1.001f?H-1.001f:fy;int X=(int)fx,Y=(int)fy;float ax=fx-X,ay=fy-Y;size_t q=(size_t)Y*W+X,qn=(size_t)(int)(fy+.5f)*W+(int)(fx+.5f);float cj=coc[qn],w;bool nj=nr[qn];
        if(nj){float c=max(cj,.8f);w=min(1.f,max(0.f,(c-rr[k])/(2*sp+.5f)+.5f))*A/(c*c);if(w<=0)continue;al+=w;}
        else if(ni){w=rr[k]<=ci+1.f?1/(1+rr[k]*rr[k]*.05f):0;if(w<=0)continue;be+=w;}
        else{if(dep[qn]>di*1.02f)cj=min(cj,ci);w=cj+sp+.35f-rr[k];if(w<=0)continue;w=min(1.f,w)/(cj*cj/max(.3183f,A)+1.f);be+=w;}
        const float*a=im+3*q,*b=a+3,*c=a+3*W,*d=c+3;float wa=(1-ax)*(1-ay)*w,wb=ax*(1-ay)*w,wc=(1-ax)*ay*w,wd=ax*ay*w;float*O=nj?F:B;O[0]+=a[0]*wa+b[0]*wb+c[0]*wc+d[0]*wd;O[1]+=a[1]*wa+b[1]*wb+c[1]*wc+d[1]*wd;O[2]+=a[2]*wa+b[2]*wb+c[2]*wc+d[2]*wd;}
      float t=be>0?min(1.f,al):1.f;for(int c=0;c<3;c++)out[3*i+c]=(al>0?F[c]/al*t:0)+(be>0?B[c]/be*(1-t):0);}}};
  std::vector<std::thread>t2;for(int t=0;t<T;t++)t2.emplace_back(band,(H*t/T)/S*S,t==T-1?H:(H*(t+1)/T)/S*S);for(auto&t:t2)t.join();
}
