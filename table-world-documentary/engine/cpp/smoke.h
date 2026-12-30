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
