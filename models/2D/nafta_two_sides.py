from core3 import *; from shapes import PP,pth
# his pen's tip, measured in the footage (frame: x,y); the light leaves the pen when he turns his hand
TIP=[(176,925,790),(178,931,801),(180,931,807),(182,924,806),(184,913,795),(186,896,771),(188,879,743),(190,866,711),(192,853,682),(194,846,663),(196,832,648),(198,816,639),(200,792,634)]
def flight():
    """the whole way of the light: pen tip -> sweep to the left -> along the bottom to the right. points and the time each is reached"""
    a=np.array(TIP,float); xy=a[:,1:]; tm=a[:,0]/30
    q=np.array([(792,634),(700,628),(560,640),(395,700),(235,800),(95,896),(-30,938)],float); g=spline([tuple(v) for v in q],False,.5); m=skia.PathMeasure(g,False); L=m.getLength(); n=60; p2=np.array([(m.getPosTan(L*i/n)[0].x(),m.getPosTan(L*i/n)[0].y()) for i in range(1,n+1)])
    return xy,tm,p2
BY=938.; ZH=424.; HX=(330.,960.,1590.)
CUT=-.600
def head_pts():
    q=PP[(PP[:,1]>=CUT)]; return q
HP_=head_pts()
def line_at(t):
    """the travelling line: baseline that lifts into three heads. list of (x,y) and head index ranges"""
    out=[]; rg=[]; last=-40.
    for j,hx in enumerate(HX):
        q=HP_*[ZH,-ZH]+[hx+20,BY+CUT*ZH]; n=len(q); x0,x1=q[0,0],q[-1,0]; u=np.linspace(0,1,n); flat=np.c_[mix(x0,x1,u),np.full(n,BY)]; t0=7.42+.34*j
        e=np.array([P(t,t0+.34*(2*v-1)**2,1.30,INOUT) for v in u])[:,None]; p=flat*(1-e)+q*e; seg=np.c_[np.linspace(last,x0,14)[:-1],np.full(13,BY)]; out.append(seg); a=sum(len(o) for o in out); out.append(p); rg.append((a,a+n)); last=x1
    out.append(np.c_[np.linspace(last,1960,14)[1:],np.full(13,BY)]); return np.vstack(out),rg
def silkset(j,t,c,R,grow):
    """three ways a self can be: storm, swing, stillness"""
    N,M=((96,150),(70,170),(34,90))[j]; s=np.linspace(0,1,M)[None]; i=np.arange(N)[:,None]/N
    if j==0:      # storm: tangled, turning over itself
        b=np.floor(i*4); v=(i*4-b); a=2*np.pi*(s*1.55+b*.27)+v*.55; k1=t*.95; x=.60*np.cos(a+k1*.7+b)+.40*np.cos(2.31*a-k1+b*1.7+v*1.3)+.16*np.sin(4.1*a+k1*1.3+v*2); y=.60*np.sin(1.27*a-k1*.5+b*2.1)+.40*np.sin(2.05*a+k1*.8+v*1.5)+.15*np.cos(3.7*a-k1*1.1+b); p=np.stack([x*R*1.06,y*R*1.0],-1); al=.20*np.sin(np.pi*s)**.5*np.ones((N,1))
    elif j==1:    # swing: from one side to the other, never settled
        a=2*np.pi*s+.25; z=.16+.92*i; r=.34*np.sin(t*1.5-i*1.5); x=np.sin(a)*z*1.04; y=.70*np.sin(2*a)*z*(1+.16*np.sin(t*1.5+1.2)); X=x*np.cos(r)-y*np.sin(r); Y=x*np.sin(r)+y*np.cos(r); p=np.stack([X*R*1.06,Y*R*1.18],-1); al=.27*(.45+.55*np.abs(np.sin(a+t*1.1)))*np.ones((N,1))
    else:         # still: level lines
        y=(np.arange(N)[:,None]+.5)/N*2-1; x=(s*2-1); p=np.stack([x*R*1.75*np.ones((N,1)),(y*1.45+.010*np.sin(6*x+t*.8+y*9))*R],-1); al=np.full((N,M),.62,float)
    g=np.clip((grow*1.35-i*.35)/1.0,0,1); al=al*(np.clip(g*1.15-(s if j<2 else np.abs(s*2-1))*1.0+ .15*g,0,.16)/.16*(g>0)); return p+np.array(c),al
def heads(t,al_all=1.0,calm=0.0):
    """returns BGR uint8. calm 0..1: the level lines of the last head run out over the whole frame"""
    G=wall(t,.50,.66,.62,.50,.80,lo=.10); pts,rg=line_at(t); a=bgra(u8(G)); s,cv=on(a); M_=[pth(np.vstack([pts[i0:i1],[pts[i1-1,0],BY+4],[pts[i0,0],BY+4]]),True) for i0,i1 in rg]
    # one dark shape under one line
    X1=mix(-40,1975,P(t,7.28,1.10,INOUT)); f=pth(np.vstack([pts,[W+60,H+60],[-60,H+60]]),True); sf=X1<1960; sf and layer(cv,1)
    cv.drawPath(f,fill(K0,.50,MaskFilter=blurmask(40))); cv.drawPath(f,skia.Paint(AntiAlias=True,Shader=lin((0,BY-1.60*ZH),(0,BY+60),['#0B3558','#05213A','#02111F'],[0,.42,1])))
    if sf: cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=lin((X1-560,0),(X1,0),[('#000000',1),('#000000',0)]),BlendMode=skia.BlendMode.kDstIn)); cv.restore()
    L=fbuf()
    for j in range(3):
        g=P(t,(7.95,8.35,8.70)[j],1.45,SOFT)
        if g<=0: continue
        m,s2,c2=surf(); c2.drawPath(M_[j],fill('#FFFFFF')); m=cv2.GaussianBlur(m[...,3],(0,0),5).astype(np.float32)/255; m=np.clip(m*1.6-.55,0,1); c=(HX[j]+8,BY+CUT*ZH-.56*ZH); b=fbuf(); p,al=silkset(j,t,c,ZH*.345,g); n=len(p); q=(np.arange(n)/n)[:,None]; col=bgr3(WH)*(1-q*.75)+bgr3(L1)*(q*.75) if j<2 else np.repeat(bgr3('#DDF6FF')[None],n,0)
        silk(b,p,al*al_all,1.15 if j<2 else 1.5,col); fade=np.clip((YY-(c[1]-ZH*.50))/40,0,1)*np.clip(((c[1]+ZH*.52)-YY)/(ZH*.16),0,1) if j==2 else np.clip(((c[1]+ZH*.62)-YY)/(ZH*.20),0,1); L+=b*(m*fade)[...,None]
    x=film(a[...,:3].astype(np.float32)+L*1.0+bloom(L,(.42,.40,.34),(2.2,7,22))); a=bgra(u8(x)); s,cv=on(a)
    # the line itself
    k=P(t,7.28,1.10,INOUT); q=pts; vis=q[:,0]<=X1+1 if k<1 else np.ones(len(q),bool)
    if k>0:
        e=len(q) if k>=1 else int(np.argmax(~vis)) if (~vis).any() else len(q); g=pth(np.vstack([q[:max(2,e)],[[X1,BY]]]) if k<1 else q)
        cv.drawPath(g,stroke(L2,16,.42*al_all,MaskFilter=blurmask(11),BlendMode=skia.BlendMode.kPlus)); cv.drawPath(g,stroke(WH,5.0,al_all))
        if k<1: cv.drawCircle(X1,BY,26,skia.Paint(Shader=rad((X1,BY),26,[(WH,1),(L2,.5),(L2,0)],[0,.35,1])))
    w1=penw('nafta',158); w2=tw('saddex xaaladood',DS,112,-.015); x0=(W-w1-w2-34)/2; pen(cv,'nafta',x0,176,158,P(t,6.92,1.15,SOFT),w_=6.6,ga=.4); x0+=w1+34; disp(cv,'saddex',x0,176,t,w('saddex')-.06,112); disp(cv,'xaaladood',x0+tw('saddex ',DS,112,-.015),176,t,w('xaaladood')-.06,112)
    # "bay maraan": a pulse of light goes through all three
    pk=P(t,9.72,1.05,DRIFT)
    if 0<pk<1:
        n=len(q); c=pk*n; w_=n*.075; al=np.exp(-((np.arange(n)-c)/w_)**2); b=fbuf(); silk(b,q[None],(al*1.0)[None],5.5,bgr3(WH)[None]); b=cv2.GaussianBlur(b,(0,0),2)*1.2+bloom(b,(.9,.9,.7),(3,9,24)); a=bgra(u8(film(a[...,:3].astype(np.float32)+b))); s,cv=on(a)
    return a
def intro(t,fr):
    """the light at the tip of his pen leaves with his gesture, the room goes into the blue"""
    k=P(t,6.15,1.10,SOFT); g=heads(t) if k>.02 else None; a=bgra(blend(cv2.convertScaleAbs(softblur(fr,30*k),alpha=1-.30*k) if k>0 else fr,g,k) if g is not None else fr.copy()); s,cv=on(a)
    xy,tm,p2=flight(); u=clamp((t-6.667)/.66); e=.30*u+.70*u*u*(3-2*u) if u>0 else 0; n2=e*len(p2); pts=[tuple(q) for q,z in zip(xy,tm) if z<=t+1e-6]; ag=[t-z for z in tm if z<=t+1e-6]
    if 0<len(pts)<len(xy): i=len(pts); f=(t-tm[i-1])/(tm[i]-tm[i-1]); pts.append(tuple(xy[i-1]*(1-f)+xy[i]*f)); ag.append(0)
    if n2>0:
        for i in range(int(n2)): pts.append(tuple(p2[i])); uu=(i+1)/len(p2); ag.append(max(0,(e-uu))*.66)
        i=int(n2); i<len(p2) and (pts.append(tuple(p2[i-1]*(1-(n2-i))+p2[i]*(n2-i) if i>0 else p2[0]*(n2-i)+xy[-1]*(1-(n2-i)))),ag.append(0))
    on_=P(t,5.93,.30); out=1-P(t,7.25,.5,LIN)
    if len(pts)>2:
        p=np.array(pts); p=np.c_[gaussian_filter1d(p[:,0],1.0,mode='nearest'),gaussian_filter1d(p[:,1],1.0,mode='nearest')]; L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; m=max(8,int(L[-1]/7)); v=np.linspace(0,L[-1],m); q=np.c_[np.interp(v,L,p[:,0]),np.interp(v,L,p[:,1])]; a_=np.interp(v,L,ag); al=np.clip(1-a_/1.05,0,1)**1.3*out; wd=mix(1.6,3.4,np.clip(1-a_/.9,0,1)); b=fbuf(); silk(b,q[None],al[None]*1.0,wd[None],bgr3(WH)[None]); b=b+bloom(b,(.8,.8,.7),(2.5,8,22)); a=bgra(u8(film(a[...,:3].astype(np.float32)+b))); s,cv=on(a)
    if pts and out>0: x,y=pts[-1]; r=mix(16,30,.5+.5*math.sin(t*9))*.9+8; cv.drawCircle(x,y,r*1.6,skia.Paint(Shader=rad((x,y),r*1.6,[(WH,.95*on_*out),(L2,.55*on_*out),(L2,0)],[0,.28,1]),BlendMode=skia.BlendMode.kPlus)); cv.drawCircle(x,y,5,fill(WH,on_*out))
    return a
def blinds(t,fr,t0=10.20,d=1.28,n=9):
    """the level lines of the last head run out over the whole frame and open like a blind: he is there"""
    a=heads(t); hh=H/n; k=(t-t0)/d; X=np.arange(W,dtype=np.float32); far=np.abs(X-HX[2])/1600.; e=np.clip((k*1.62-.30-far*.42)/.90,0,1); e=e*e*(3-2*e); ln=np.clip((k*3.2-far*1.0)/.16,0,1)
    d_=np.abs(np.mod(YY,hh)-hh/2); m=np.clip((e[None]*(hh/2+2)-d_)/1.6+.5,0,1)*(e[None]>0.002); x=blend(cv2.convertScaleAbs(a[...,:3],alpha=1-.72*P(t,t0+.12,.62,SOFT)),fr,m.astype(np.float32)).astype(np.float32)
    al=(ln*np.clip(1.1-e*1.15,0,1))[None]; g=np.exp(-((d_-e[None]*(hh/2))/1.5)**2)*.95+np.exp(-(np.abs(d_-e[None]*(hh/2))/9))*.28; x+=(g*al)[...,None]*bgr3('#DDF6FF'); return bgra(u8(film(x)))
if __name__=='__main__':
    import sys,time
    o=[]
    for t in map(float,sys.argv[2:]): t0=time.time(); o.append(intro(t,footage(t*30)) if t<7.75 else heads(t) if t<10.22 else blinds(t,footage(t*30))); print(t,round(time.time()-t0,2))
    sheet(o,sys.argv[1],.66 if len(o)<=4 else .42,2 if len(o)<=4 else 3)
