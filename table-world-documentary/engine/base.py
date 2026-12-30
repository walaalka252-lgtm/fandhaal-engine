# base.py - the shared bench: paper, prints, pins, thread, sheets, easing, camera ways, lens blur
import os,sys,time,json,math,functools,unicodedata; import cv2, ctypes as CT, paths, scene
from scene import *; from grade import grade, _vig
from PIL import Image,ImageDraw,ImageFont
W_,H_=1280,720; FV=33.; TF=np.tan(np.radians(FV)/2); FPS=24; AB_=.045; ID4=np.float32([[0,0],[W_,0],[W_,H_],[0,H_]])
basis_=scene.basis; UP=scene.UP
@functools.lru_cache(256)
def FT_(n,s): return ImageFont.truetype(paths.font(n),int(s))
sm=lambda u: (lambda u:u*u*(3-2*u))(min(1.,max(0.,u)))
ez=lambda u: (lambda u: u*u*u*(u*(6*u-15)+10))(min(1.,max(0.,u)))
_u=np.linspace(0,1,2001); _p=.36; _v=np.where(_u<_p,_u/_p,np.where(_u>1-_p,(1-_u)/_p,1.)); _v=_v*_v*(3-2*_v); _c=np.concatenate([[0],np.cumsum((_v[1:]+_v[:-1])/2)]); _c/=_c[-1]
def eg(u): return float(np.interp(u,_u,_c))   # starts and stops softly, runs evenly between: the lowest top speed for the same way
def L3(a,b,w): return np.asarray(a,float)*(1-w)+np.asarray(b,float)*w
def noise(h,w,s,o=4,seed=0):
    r=np.random.default_rng(seed); a=np.zeros((h,w),np.float32); k=1.; t=0
    for i in range(o): q=r.random((max(2,int(h/s*2**i)),max(2,int(w/s*2**i)))).astype(np.float32); a+=k*cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC); t+=k; k*=.5
    return a/t
def cork(n=2048):
    r=np.random.default_rng(1); im=np.zeros((n,n,3),np.float32)+np.array([150,104,62]); im+= (noise(n,n,300,4,2)[...,None]-.5)*46
    for k in range(26000):
        x,y=r.integers(0,n,2); a=r.uniform(3,13); c=np.array([[176,128,80],[120,78,42],[88,54,28],[196,150,98],[142,96,56]][r.integers(5)])*r.uniform(.86,1.1); cv2.ellipse(im,(int(x),int(y)),(int(a),max(2,int(a*r.uniform(.4,.9)))),r.uniform(0,180),0,360,c.tolist(),-1,cv2.LINE_AA)
    im+= (r.random((n,n,1))-.5)*30; return np.clip(cv2.GaussianBlur(im,(0,0),.8),0,255).astype(np.uint8)
def paper(h,w,base=(226,213,184),folds=(),seed=0,stain=1.):
    a=np.zeros((h,w,3),np.float32)+np.array(base,np.float32); a+=(noise(h,w,420,4,seed)[...,None]-.5)*34*stain; a+=(noise(h,w,9,2,seed+5)[...,None]-.5)*20; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); e=np.minimum(np.minimum(xx,w-xx)/w,np.minimum(yy,h-yy)/h)+.03*(noise(h,w,160,3,seed+9)-.5); a-=np.clip(.06-e,0,1)[...,None]*np.array([420,560,760])*stain
    for ax,f in folds: d=np.abs((yy/h if ax=='y' else xx/w)-f)*(h if ax=='y' else w); a-=(np.exp(-(d/2.2)**2)*30-np.exp(-((d-7)/5)**2)*12)[...,None]
    return np.clip(a,0,255).astype(np.uint8)
def typed(im,lines,x,y,sz=30,lead=1.7,col=(38,34,32),seed=0,font='special-elite-400'):   # typewriter: every key strikes a little differently
    r=np.random.default_rng(seed); p=Image.fromarray(im); L=Image.new('L',p.size,0); d=ImageDraw.Draw(L); f=FT_(font,sz)
    for i,t in enumerate(lines):
        cx=x
        for ch in t: d.text((cx+r.uniform(-.6,.6),y+i*sz*lead+r.uniform(-1.,1.)),ch,font=f,fill=int(r.uniform(196,252))); cx+=f.getlength(ch)
    m=np.array(L).astype(np.float32)/255; m=cv2.GaussianBlur(m,(0,0),.7)*(.78+.4*noise(im.shape[0],im.shape[1],14,2,seed+3)); m=np.clip(m,0,1)[...,None]; return (im*(1-m)+np.array(col)*m).astype(np.uint8)
def photo(im,w,h,b=.045,seed=0,W=900):   # print with a white border, a little handled at the corners
    H=int(round(W*h/w)); B=int(round(W*b)); o=paper(H,W,(232,226,210),seed=seed,stain=.5).astype(np.float32); return inlay(o,im,B)
def inlay(o,im,B):
    H,W=o.shape[:2]; o=o.astype(np.float32); iw,ih=W-2*B,H-2*B; k=max(iw/im.shape[1],ih/im.shape[0]); q=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); y0=max(0,(q.shape[0]-ih)//2); x0=max(0,(q.shape[1]-iw)//2); q=q[y0:y0+ih,x0:x0+iw].astype(np.float32); o[B:B+q.shape[0],B:B+q.shape[1]]=q*.97+4
    return np.clip(o,0,255).astype(np.uint8)
class Board:
    def __init__(s): s.M=Mats(); s.X=Tex(); s.g=Geo(s.M); a=s.M.add; a('pinr',(.55,.018,.014),.16,.06); a('pinb',(.012,.012,.013),.14,.07); a('steel',(.52,.52,.50),.22,.5); a('yarn',(.42,.012,.012),.72,.035); a('edge',(.62,.56,.44),.85,.04); a('brass',(.62,.40,.13),.24,.40); a('dark',(.030,.018,.010),.4,.05); a('wood',(.085,.042,.020),.38,.05); s.n=0
    def tex(s,im,rough=.8,f0=.035,bump=.6,al=1.): s.n+=1; k=f'pic{s.n}'; s.M.add(k,(al,)*3,rough,f0,type=11,p=(s.X.pic(im),bump,0,0)); return k
    def bake(s,G,lights,x0,z0,sx,sz,kw,W=2600,N=96,extra=None):
        """light the whole table once, seen from straight above, on white surfaces; pins and string only leave their shadows"""
        a0=list(s.M.a); H=int(round(W*sz/sx)); D=70.; cx,cz=x0+sx/2,z0+sz/2
        for i,m in enumerate(a0):
            if m[4]==11: s.M.a[i]=((.5,.5,.5),.95,.02,(0,0,0),0,-1,(0,0,0,0))
            elif i in (s.M['edge'],): s.M.a[i]=((.5,.5,.5),.95,.02,(0,0,0),0,-1,(0,0,0,0))
            else: s.M.a[i]=(m[0],m[1],m[2],m[3],10,-1,m[6])
        k=dict(kw); k.update(lens=0,focus=D,fogDen=0); im=render(G,extra,s.M,lights,((cx,D,cz+.004),(cx,0,cz)),W=W,H=H,N=N,T=2,fov=float(np.degrees(2*np.arctan(sz/2/D))),tex=s.X,KL=32,key=-1,**k)[0]; s.M.a=a0; return np.maximum(im/.5,0)
    def setlight(s,E,x0,z0,sx,idx=None):
        sc=float(np.percentile(E,99.9))*1.15; q=np.sqrt(np.clip(E/sc,0,1))*255+np.random.default_rng(1).random(E.shape).astype(np.float32)*.9; t=np.clip(q,0,255).astype(np.uint8)
        if idx is None: idx=s.X.pic(t); s.base=[m if m[4]==11 else None for m in s.M.a]
        else: s.X.t[idx]=np.ascontiguousarray(t)
        for i,m in enumerate(s.base):
            if m: s.M.a[i]=(m[0],m[1],m[2],(x0,z0,sx),12,-1,(m[6][0],idx,.9*m[6][1],sc))
        return idx
    def sheet(s,mat,w,h,pos,yaw=0.,curl=(.02,.03,.02,.03),wave=.006,th=.006,n=26,back='edge',seed=0,prof=None):
        """w x h sheet lying on the table, centre pos, corners lifted by curl (tl,tr,br,bl)"""
        r=np.random.default_rng(seed); u,v=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,n)); q=(np.clip(1-np.hypot(u,1-v)/.62,0,1)**2*curl[0]+np.clip(1-np.hypot(1-u,1-v)/.62,0,1)**2*curl[1]+np.clip(1-np.hypot(1-u,v)/.62,0,1)**2*curl[2]+np.clip(1-np.hypot(u,v)/.62,0,1)**2*curl[3]); ph=r.uniform(0,6,4); y=(0 if prof is None else prof(u,v))+q+wave*(np.sin(3.1*u+ph[0])*np.sin(2.7*v+ph[1])+.6*np.sin(5.3*u+ph[2]+2*v))+wave*1.4; c,s_=np.cos(yaw),np.sin(yaw); X=(u-.5)*w; Z=(.5-v)*h; P=np.stack([pos[0]+c*X+s_*Z,pos[1]+y+th,pos[2]-s_*X+c*Z],-1); I=np.arange(n*n).reshape(n,n); f=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4); t=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]); vv=P.reshape(-1,3); N=vnorm(vv,t); N=N*np.sign(N[:,1:2]); s.g.raw(vv,t,mat,n=N,uv=np.stack([.002+.996*u,.002+.996*v],-1).reshape(-1,2)); vb=vv-[0,th,0]; s.g.raw(vb,t,back,n=N)
        E=np.concatenate([I[0,:],I[1:,-1],I[-1,-2::-1],I[-2:0:-1,0]]); m=len(E); vs=np.concatenate([vv[E],vb[E]]); ts=np.concatenate([[[i,(i+1)%m,m+(i+1)%m],[i,m+(i+1)%m,m+i]] for i in range(m)]); s.g.raw(vs,ts,back); return lambda a,b: np.array([pos[0]+c*(a-.5)*w+s_*(.5-b)*h,pos[1]+.02+(0 if prof is None else float(prof(np.asarray(a,float),np.asarray(b,float)))),pos[2]-s_*(a-.5)*w+c*(.5-b)*h])
    def pin(s,p,mat='pinr',tilt=(0,0),r=.088):
        R=rotX(tilt[0])@rotZ(tilt[1]); th=np.linspace(-np.pi/2,np.pi/2,16); s.g.lathe([[r*np.cos(a)+1e-5,.20+r*np.sin(a)] for a in th],mat,tuple(p),28,R,cap=False); s.g.lathe([[.011,-.05],[.011,.13]],'steel',tuple(p),8,R); return np.asarray(p)+R@np.array([0,.085,0])
    def yarn(s,a,b,sag=.05,r=.021,n=150,seed=0,f=1.):
        a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); t=np.linspace(0,f,int(max(24,n*L/4))); C=a+(b-a)*t[:,None]; C[:,1]-=sag*np.sin(np.pi*t)*L*.25; C[:,1]=np.maximum(C[:,1],.045); rg=np.random.default_rng(seed); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); A=np.cross(T,[0,1,0]); A/=np.linalg.norm(A,axis=1,keepdims=True); B=np.cross(A,T); th=np.linspace(0,2*np.pi,12,endpoint=False); ph=t*L*17.; R=r*(1+.26*np.cos(2*(th[None]-ph[:,None])))*(1+.05*np.sin(t*L*61)[:,None]); V=C[:,None]+R[...,None]*(np.cos(th)[None,:,None]*A[:,None]+np.sin(th)[None,:,None]*B[:,None]); s.g.grid(V,'yarn',closed=True) if 'closed' in s.g.grid.__code__.co_varnames else s._ring(V,'yarn')
    def _ring(s,V,mat):
        a,b=V.shape[:2]; I=np.arange(a*b).reshape(a,b); j=np.arange(b); q=np.stack([I[:-1][:,j],I[:-1][:,(j+1)%b],I[1:][:,(j+1)%b],I[1:][:,j]],-1).reshape(-1,4); t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); v=V.reshape(-1,3); n=vnorm(v,t); c=np.repeat(V.mean(1),b,0); n*=np.sign(((v-c)*n).sum(1,keepdims=True)); s.g.raw(v,t,mat,n=n)
    def loop(s,p,r=.030): th=np.linspace(0,4*np.pi,48); s._ring(np.array([[p+np.array([(r+.018*np.cos(b))*np.cos(a),(.012*a/6.28)+.018*np.sin(b),(r+.018*np.cos(b))*np.sin(a)]) for b in np.linspace(0,2*np.pi,8,endpoint=False)] for a in th]),'yarn')
KW=dict(sky=((.030,.036,.044),(.022,.022,.022),(.02,.012,.008)),skyC=(0,1,0),skyBias=.012,fog=((.012,.012,.012),(.008,.009,.010)),fogMax=.6)
def flat(B,mat,x0,x1,z0,z1,y=0.): B.g.raw([[x0,y,z1],[x1,y,z1],[x1,y,z0],[x0,y,z0]],[[0,1,2],[0,2,3]],mat,n=[[0,1,0]]*4,uv=[[0,0],[1,0],[1,1],[0,1]])
def plaster(h,w,seed=0):
    r=np.random.default_rng(seed); a=np.zeros((h,w,3),np.float32)+np.array([112,118,106],np.float32); a+=(noise(h,w,900,5,seed)[...,None]-.5)*np.array([58,56,50]); a+=(noise(h,w,60,3,seed+1)[...,None]-.5)*18; a+=(noise(h,w,5,2,seed+2)[...,None]-.5)*14
    s=cv2.resize(noise(max(8,h//90),w//4,60,2,seed+3),(w,h),interpolation=cv2.INTER_CUBIC)*noise(h,w,1400,2,seed+7); a-=np.clip(s-.34,0,1)[...,None]*np.array([70,76,88])   # old water runs
    v=noise(h,w,190,4,seed+8); e=np.clip((v-.60)*9,0,1); a+=(cv2.GaussianBlur(e,(0,0),1.2)-cv2.GaussianBlur(np.roll(e,(3,3),(0,1)),(0,0),1.6))[...,None]*20+e[...,None]*7   # patches where the paint has gone
    for _ in range(7): x,y=r.uniform(0,w),r.uniform(0,h); ww,hh=r.uniform(.05,.10)*w,r.uniform(.06,.11)*h; q=np.zeros((h,w),np.float32); cv2.rectangle(q,(int(x),int(y)),(int(x+ww),int(y+hh)),1.,-1); a+=cv2.GaussianBlur(q,(0,0),3)[...,None]*r.uniform(5,11)
    c=np.zeros((h,w),np.uint8)
    for _ in range(9):
        p=np.array([r.uniform(0,w),r.uniform(0,h)]); d=r.uniform(0,6.28); L=[]
        for k in range(int(r.uniform(60,220))): L.append(p.copy()); d+=r.normal(0,.10)*(1 if r.random()>.06 else 7); p=p+np.array([np.cos(d),np.sin(d)])*r.uniform(4,10)
        cv2.polylines(c,[np.array(L,np.int32)],False,int(r.uniform(90,220)),1 if r.random()<.6 else 2,cv2.LINE_AA)
    a-=c[...,None].astype(np.float32)/255*34; a+=np.roll(c,(2,2),(0,1))[...,None].astype(np.float32)/255*12; return np.clip(a,0,255).astype(np.uint8)
def join(*g):
    g=[q for q in g if q is not None]; o=0; T=[]
    for q in g: T.append(q[3]+o); o+=len(q[0])
    return [np.concatenate([q[k] for q in g]) if k!=3 else np.concatenate(T) for k in range(5)]
def corners(C,at,AB,vb,W=W_,H=H_):
    e,r,u,f=basis_(*C); o=[]
    for (a,b) in ((AB,1-vb),(1-AB,1-vb),(1-AB,vb),(AB,vb)): q=np.array(at(a,b))-e; z=q@f; o.append((W/2+q@r/(z*TF)*H/2,H/2-q@u/(z*TF)*H/2))
    return np.array(o,np.float32)
class Path:   # picture a -> look round (b) -> picture c ; the two eased moves overlap, so the camera never stops
    def __init__(s,qa,qb,qc,a0,a1,c0,c1,y=.05,drift=(0,0)): s.q=[np.array(q,float) for q in (qa,qb,qc)]; s.t=(a0,a1,c0,c1); s.y=y; s.dr=drift
    def par(s,t):
        a,b,c=s.q; a0,a1,c0,c1=s.t; s1,s2=eg((t-a0)/(a1-a0)),eg((t-c0)/(c1-c0)); h1=np.exp((a[2]-b[2])*(1-s1)); h2=np.exp((c[2]-b[2])*s2); o=b*0
        o[:2]=a[:2]+(b[:2]-a[:2])*(s1*h1)+(c[:2]-b[:2])*(1-(1-s2)*h2); o[2]=b[2]+(a[2]-b[2])*(1-s1)+(c[2]-b[2])*s2; o[3:]=a[3:]+(b[3:]-a[3:])*s1+(c[3:]-b[3:])*s2; m=np.sin(np.pi*np.clip((t-a0)/(c1-a0),0,1))**2; o[:2]+=np.array(s.dr)*m; return o
    def cam(s,t):
        x,z,l,tx,tz,r=s.par(t); h=np.exp(l); UP[0]=np.array([np.sin(r),0,-np.cos(r)]); return (x+h*tx,s.y+h,z+h*tz),(x,s.y,z)
def over_(o,im,q,w,feather=1.6):   # the true 3D frame laid exactly over the print
    if w<=0: return o
    if w>=1 and np.abs(q-ID4).max()<1.2: return im.copy()
    M_=cv2.getPerspectiveTransform(ID4,q.astype(np.float32)); s=np.linalg.norm(q[1]-q[0])/W_; src=im
    if s<.7: src=cv2.GaussianBlur(im,(0,0),.42/s)
    m=cv2.warpPerspective(np.full((H_,W_),255,np.uint8),M_,(W_,H_)); m=cv2.GaussianBlur(m,(0,0),feather).astype(np.float32)[...,None]/255*w; f=cv2.warpPerspective(src,M_,(W_,H_),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); return np.clip(o*(1-m)+f*m+.5,0,255).astype(np.uint8)
def sheetlook(o,name,cols=2):
    while len(o)%cols: o.append(o[-1]*0)
    cv2.imwrite(name,np.vstack([np.hstack(o[j:j+cols]) for j in range(0,len(o),cols)])[...,::-1],[1,90])
_LD2=paths.lib('dof2')
def dof2(im,dep,lens,fo,rmax=22,T=1):   # lens blur: what is nearer than the focus lies over the rest with a soft edge
    dep=np.ascontiguousarray(dep,np.float32); e=cv2.erode(dep,np.ones((3,3),np.uint8)); dep=np.ascontiguousarray(np.where(dep-e>.02*dep,e,dep),np.float32); H,W=dep.shape; im=np.ascontiguousarray(im,np.float32); o=np.empty_like(im); pt=lambda a:a.ctypes.data_as(CT.c_void_p); _LD2.dof2(W,H,pt(im),pt(dep),pt(o),CT.c_float(lens),CT.c_float(fo),CT.c_float(TF),CT.c_float(rmax),T); return o
def spl(T,K,V0=0.,V1=0.):   # smooth curve through the key places; V0, V1 = speed at the two ends
    T=np.array(T,float); K=np.array(K,float); n=len(T); h=np.diff(T); A=np.zeros((n,n)); R=np.zeros((n,K.shape[1])); A[0,0]=2*h[0]; A[0,1]=h[0]; R[0]=6*((K[1]-K[0])/h[0]-V0); A[-1,-1]=2*h[-1]; A[-1,-2]=h[-1]; R[-1]=6*(V1-(K[-1]-K[-2])/h[-1])
    for i in range(1,n-1): A[i,i-1],A[i,i],A[i,i+1]=h[i-1],2*(h[i-1]+h[i]),h[i]; R[i]=6*((K[i+1]-K[i])/h[i]-(K[i]-K[i-1])/h[i-1])
    m=np.linalg.solve(A,R)
    def f(t): t=min(max(t,T[0]),T[-1]); i=min(n-2,max(0,int(np.searchsorted(T,t,'right')-1))); a,b=(T[i+1]-t)/h[i],(t-T[i])/h[i]; return a*K[i]+b*K[i+1]+((a**3-a)*m[i]+(b**3-b)*m[i+1])*h[i]**2/6
    return f
