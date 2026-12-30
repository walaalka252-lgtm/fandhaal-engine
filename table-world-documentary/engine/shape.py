# shape.py - building things: boxes with soft edges, turned and drawn shapes, cushions, cloth; every surface knows its size in metres, so stuffs lie on it in the right scale
import numpy as np, scene, stuff as SF, zlib, cv2
from scene import rotX,rotY,rotZ,vnorm
class Mats(scene.Mats):   # the colours of a film; unknown names are looked up in stuff.py the moment they are used
    def __init__(s,X=None): super().__init__(); s.x={}; s.X=X; s.size={}
    def __getitem__(s,k):
        q=getattr(s,'lazy',{}).pop(k,None)
        if q: s.make(k,q[0],**({'tone':tuple(np.array(q[1])*np.array(SF.look(q[0])[2].get('tone',(1,1,1))))} if q[1] else {}))
        if k not in s.n: s.make(k)
        return s.n[k]
    def make(s,name,like=None,**over):   # name of a stuff (stuff.look); like: the same stuff under another name; over: words of the light (rough, coat, sheen, em ...)
        q=SF.look(like or name)
        if q is None: raise KeyError(f'no colour or stuff "{like or name}"; see references/stuff.md')
        f,kw,l=q; l={**l,**over}; em=l.pop('em',0)
        if f is None: c=np.array(kw['col'],float)/255; c=c**2.2; i=s.add(name,tuple(c),l.pop('rough',.8),l.pop('f0',.04),em=tuple(c*em)); s.x[i]=dict(l); return i
        k=(f.__name__,tuple(sorted((a,str(b)) for a,b in kw.items()))); T=s.X.__dict__.setdefault('made',{})
        if k not in T: d=f(**kw); T[k]=(s.X.pic(d['c']),s.X.pic(d['n']) if 'n' in d else -1,s.X.pic(np.repeat(cv2.resize(np.clip(d['r']*255,0,255).astype(np.uint8),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)[...,None],3,2)) if 'r' in d else -1,d.get('size',1.))
        a,n,r,z=T[k]; z=l.pop('size',z); i=s.add(name,l.pop('tone',(1.,1.,1.)),l.pop('rough',.8),l.pop('f0',.04),em=tuple(np.ones(3)*em),ntex=n); s.x[i]=dict(atex=a,rtex=r,su=1/z,sv=1/z,**l); s.size[i]=z; return i
    def set(s,name,**l): s.x.setdefault(s[name],{}).update(l); return name   # change how a stuff takes the light
def boxuv(v,fn):   # metres on the wall that lies nearest
    a=np.abs(fn); u=np.where((a[:,1]>=a[:,0])&(a[:,1]>=a[:,2]),v[:,0],np.where(a[:,0]>=a[:,2],v[:,2],v[:,0])); w=np.where((a[:,1]>=a[:,0])&(a[:,1]>=a[:,2]),-v[:,2],v[:,1]); return np.stack([u,w],1).astype(np.float32)
class Geo(scene.Geo):
    bev=0.   # soft edge of every box, in metres
    def raw(s,v,t,mat,n=None,uv=None):
        v=np.asarray(v,np.float32); t=np.asarray(t,np.int32)
        if n is None:
            q=v[t].reshape(-1,3); fn=np.cross(q[1::3]-q[0::3],q[2::3]-q[0::3]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; f3=np.repeat(fn,3,0); uv=boxuv(q,f3) if uv is None else np.asarray(uv,np.float32)[t].reshape(-1,2); v,n,t=q,f3,np.arange(len(q),dtype=np.int32).reshape(-1,3)
        else:
            n=np.asarray(n,np.float32); q=v[t]; f=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); w=(f*n[t].sum(1)).sum(1)<0; t=np.where(w[:,None],t[:,::-1],t)
            if uv is None: uv=boxuv(v,n)
        s.v.append(v); s.n.append(np.asarray(n,np.float32)); s.u.append(np.asarray(uv,np.float32)); s.t.append(t+s.c); s.k.append(np.full(len(t),s.m[mat] if isinstance(mat,str) else mat,np.int32) if not isinstance(mat,np.ndarray) else mat.astype(np.int32)); s.c+=len(v)
    def _met(s,mat): i=s.m[mat] if isinstance(mat,str) else mat; return i in getattr(s.m,'size',{})
    def quad(s,a,b,c,d,mat,uv=True):   # stuffs in metres; pictures, windows and signs from corner to corner
        if s._met(mat): return s.raw([a,b,c,d],[[0,1,2],[0,2,3]],mat)
        s.raw([a,b,c,d],[[0,1,2],[0,2,3]],mat,uv=np.array([[0,0],[1,0],[1,1],[0,1]],np.float32)[[0,1,2,3]] if True else None)
    def box(s,w,h,d,mat,x=0,y=0,z=0,rot=None,uv=False,r=None,grain=None):   # r: soft edge (metres); grain: 0,1,2 the axis the wood runs along (None: the longest)
        r=s.bev if r is None else r; r=min(r,.49*min(w,h,d)); D=np.array([w,h,d],float)/2; R=np.eye(3) if rot is None else np.asarray(rot,float); o=np.array([x,y,z],float); V=[];N=[];U=[];T=[]; g=int(np.argmax(D)) if grain is None else grain; off=np.array([(zlib.crc32(np.round([x,y,z],2).tobytes())>>k&255)/61. for k in (0,8,16)])
        def face(P,n,us): i=len(V); V.extend(P); N.extend(n); U.extend(us); T.extend([[i,i+1,i+2],[i,i+2,i+3]] if len(P)==4 else [[i,i+1,i+2]])
        for ax in range(3):
            a,b=[(1,2),(2,0),(0,1)][ax]
            for sg in (-1,1):
                P=[]
                for p,q in ((-1,-1),(1,-1),(1,1),(-1,1))[::sg]: e=np.zeros(3); e[ax]=sg*D[ax]; e[a]=p*(D[a]-r); e[b]=q*(D[b]-r); P.append(e)
                n=np.zeros(3); n[ax]=sg; ga,gb=(a,b) if (g==a or (g not in (a,b) and D[a]>=D[b])) else (b,a); face(P,[n]*4,[(e[ga]+off[ga],e[gb]+off[gb]+.37*ax) for e in P])
        if r>1e-6:
            for ax in range(3):
                a,b=[(1,2),(2,0),(0,1)][ax]
                for sa in (-1,1):
                    for sb in (-1,1):
                        P=[];n=[]
                        for L_,wh in ((-1,0),(1,0),(1,1),(-1,1)): e=np.zeros(3); e[ax]=L_*(D[ax]-r); e[a]=sa*(D[a]-(r if wh else 0)); e[b]=sb*(D[b]-(0 if wh else r)); m=np.zeros(3); m[a if not wh else b]=(sa if not wh else sb); P.append(e); n.append(m)
                        if sa*sb<0: P,n=P[::-1],n[::-1]
                        face(P,n,[(e[ax]+off[ax],e[a]+e[b]) for e in P])
            for sx in (-1,1):
                for sy in (-1,1):
                    for sz in (-1,1):
                        S=np.array([sx,sy,sz]); P=[];n=[]
                        for k in range(3): e=S*(D-r); e[k]=S[k]*D[k]; m=np.zeros(3); m[k]=S[k]; P.append(e); n.append(m)
                        if sx*sy*sz<0: P,n=P[::-1],n[::-1]
                        face(P,n,[(e[0],e[1]) for e in P])
        s.raw(np.array(V)@R.T+o,np.array(T),mat,n=np.array(N)@R.T,uv=np.array(U))
    def lathe(s,prof,mat,pos=(0,0,0),seg=24,rot=None,sx=1,sz=1,smooth=True,cap=True,a0=0.,a1=2*np.pi):
        prof=np.asarray(prof,float); full=abs(a1-a0-2*np.pi)<1e-6; a=np.linspace(a0,a1,seg+1); ca,sa=np.cos(a),np.sin(a); m=len(prof); v=np.stack([np.outer(prof[:,0],ca)*sx,np.repeat(prof[:,1:2],seg+1,1),np.outer(prof[:,0],sa)*sz],-1).reshape(-1,3); I=np.arange(m*(seg+1)).reshape(m,seg+1); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(prof,axis=0).T))]; R=max(prof[:,0].max(),1e-4); uv=np.stack([np.repeat((a*R)[None],m,0),np.repeat(L[:,None],seg+1,1)],-1).reshape(-1,2)
        n=vnorm(v,t).reshape(m,seg+1,3)
        if full: n[:,0]=n[:,-1]=(lambda e:e/(np.linalg.norm(e,axis=1,keepdims=True)+1e-9))(n[:,0]+n[:,-1])
        v=s.xf(v,pos,rot); n=n.reshape(-1,3)@(np.eye(3) if rot is None else np.asarray(rot).T); s.raw(v,t,mat,n=n if smooth else None,uv=uv)
        if cap and full:
            for i in (0,m-1):
                if prof[i,0]>1e-6: ring=v[i*(seg+1):(i+1)*(seg+1)-1]; c=ring.mean(0); s.raw(np.vstack([ring,c]),[[j,(j+1)%seg,seg][::(1 if i==0 else -1)] for j in range(seg)],mat)
    def tube(s,pts,r,mat,seg=8,closed=False):
        p=np.asarray(pts,float); n=len(p); T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; up=np.array([0,1,0.]) if abs(T[0,1])<.9 else np.array([1,0,0.]); r=np.broadcast_to(np.asarray(r,float),(n,)); th=np.linspace(0,2*np.pi,seg+1); X=[];M=[]
        for i in range(n): a=np.cross(T[i],up); a/=np.linalg.norm(a)+1e-9; b=np.cross(a,T[i]); up=b; d=np.outer(np.cos(th),a)+np.outer(np.sin(th),b); X.append(p[i]+r[i]*d); M.append(d)
        X=np.array(X); M=np.array(M); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; uv=np.stack([np.repeat(L[:,None],seg+1,1),np.repeat((th*r.mean())[None],n,0)],-1); I=np.arange(n*(seg+1)).reshape(n,seg+1); q=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4); t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); dr=np.gradient(r)/(np.gradient(L)+1e-9); M=M-dr[:,None,None]*T[:,None]*.9; M/=np.linalg.norm(M,axis=2,keepdims=True); s.raw(X.reshape(-1,3),t,mat,n=M.reshape(-1,3),uv=uv.reshape(-1,2))
        for i,sg in ((0,-1),(n-1,1)):
            if r[i]>1e-4: c=p[i]+T[i]*sg*r[i]*.35; s.raw(np.vstack([X[i][:-1],c]),[[j,(j+1)%seg,seg] for j in range(seg)],mat,n=np.vstack([M[i][:-1]*.6+T[i]*sg*.8,T[i]*sg]))
    def grid(s,X,mat,smooth=True,closed=False,uv=None):
        X=np.asarray(X,float)
        if closed: X=np.concatenate([X,X[:,:1]],1)
        a,b=X.shape[:2]; I=np.arange(a*b).reshape(a,b); q=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4); t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); v=X.reshape(-1,3)
        if uv is None: k=b//2; m=a//2; U=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X[m],axis=0),axis=1))]; V=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X[:,k],axis=0),axis=1))]; uv=np.stack([np.repeat(U[None],a,0),np.repeat(V[:,None],b,1)],-1).reshape(-1,2)
        else:
            uv=np.asarray(uv,float).reshape(a,-1,2)
            if closed and uv.shape[1]==b-1: uv=np.concatenate([uv,uv[:,:1]],1)
            uv=uv.reshape(-1,2)
        n=vnorm(v,t).reshape(a,b,3)
        if closed: e=n[:,0]+n[:,-1]; n[:,0]=n[:,-1]=e/(np.linalg.norm(e,axis=1,keepdims=True)+1e-9)
        s.raw(v,t,mat,n=n.reshape(-1,3) if smooth else None,uv=uv)
    # ---- softer things
    def soft(s,w,h,d,mat,x=0,y=0,z=0,rot=None,r=.05,k=5,puff=0.,n=8):   # a box with really round edges; puff: how much the faces swell (cushions, seats)
        r=min(r,.499*min(w,h,d)); D=np.array([w,h,d],float)/2; R=np.eye(3) if rot is None else np.asarray(rot,float); o=np.array([x,y,z],float)
        for ax in range(3):
            a,b=[(1,2),(2,0),(0,1)][ax]
            for sg in (-1,1):
                def line(D1):   # places along one side: dense at the round edge
                    f=r*np.tan(np.linspace(0,np.pi/4,k)); return np.concatenate([-(D1-r)-f[::-1],np.linspace(-1,1,n+1)[1:-1]*(D1-r),(D1-r)+f])
                A,B=np.meshgrid(line(D[a]),line(D[b]),indexing='ij'); P=np.zeros(A.shape+(3,)); P[...,ax]=sg*D[ax]; P[...,a]=A; P[...,b]=B; c=np.clip(P,-(D-r),D-r); q=P-c; l=np.linalg.norm(q,axis=-1,keepdims=True); N=q/(l+1e-12); V=c+N*r
                if puff: f=np.clip(1-(A/D[a])**2,0,1)*np.clip(1-(B/D[b])**2,0,1); V[...,ax]+=sg*puff*f**.7
                i,j=A.shape; I=np.arange(i*j).reshape(i,j); t=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); t=np.concatenate([t[:,[0,1,2]],t[:,[0,2,3]]]); t=t if sg>0 else t[:,::-1]; v=V.reshape(-1,3); nn=vnorm(v,t) if puff else N.reshape(-1,3); 
                if puff: e=np.clip((np.abs(np.stack([A/D[a],B/D[b]],-1)).max(-1)-.90)/.10,0,1).reshape(-1,1); nn=nn*(1-e)+N.reshape(-1,3)*e; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
                s.raw(v@R.T+o,t,mat,n=nn@R.T,uv=np.stack([A if D[a]>=D[b] else B,B if D[a]>=D[b] else A],-1).reshape(-1,2))
    def disc(s,r,mat,pos=(0,0,0),rot=None,seg=32,uv=True):   # a round picture (clock face, plate)
        a=np.linspace(0,2*np.pi,seg,endpoint=False); v=np.vstack([np.stack([r*np.cos(a),r*np.sin(a),0*a],1),[[0,0,0]]]); u=np.vstack([np.stack([.5+.5*np.cos(a),.5+.5*np.sin(a)],1),[[.5,.5]]]); s.raw(s.xf(v,pos,rot),[[j,(j+1)%seg,seg] for j in range(seg)],mat,n=np.tile(np.array([[0,0,1.]])@(np.eye(3) if rot is None else np.asarray(rot).T),(seg+1,1)),uv=u)
    def picture(s,w,h,mat,pos=(0,0,0),rot=None): v=np.array([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]]); s.raw(s.xf(v,pos,rot),[[0,1,2],[0,2,3]],mat,uv=[[0,0],[1,0],[1,1],[0,1]])   # from corner to corner, looks along +z
class Loc:   # a helper that turns and moves everything it builds
    def __init__(s,g,pos=(0,0,0),ry=0.,R=None): s.g=g; s.p=np.array(pos,float); s.ry=ry; s.R=rotY(ry) if R is None else np.asarray(R,float)
    def at(s,a): return s.R@np.asarray(a,float)+s.p
    def _r(s,rot): return s.R if rot is None else s.R@rot
    def box(s,w,h,d,m,x=0,y=0,z=0,rot=None,**k): s.g.box(w,h,d,m,*s.at((x,y,z)),s._r(rot),**k)
    def soft(s,w,h,d,m,x=0,y=0,z=0,rot=None,**k): s.g.soft(w,h,d,m,*s.at((x,y,z)),s._r(rot),**k)
    def quad(s,a,b,c,d,m): s.g.quad(*[tuple(s.at(q)) for q in (a,b,c,d)],m)
    def tube(s,P,r,m,k=8): s.g.tube([s.at(q) for q in P],r,m,k)
    def lathe(s,prof,m,pos=(0,0,0),seg=24,rot=None,**k): s.g.lathe(prof,m,tuple(s.at(pos)),seg,s._r(rot),**k)
    def disc(s,r,m,pos=(0,0,0),rot=None,**k): s.g.disc(r,m,tuple(s.at(pos)),s._r(rot),**k)
    def picture(s,w,h,m,pos=(0,0,0),rot=None): s.g.picture(w,h,m,tuple(s.at(pos)),s._r(rot))
    def raw(s,V,T,m,**k): s.g.raw(np.array([s.at(v) for v in V]),T,m,**k)
    def grid(s,X,m,**k): X=np.asarray(X,float); s.g.grid(X@s.R.T+s.p,m,**k)
def arc(c,r,a0,a1,n=9,plane='xy'):   # points on a circle, angles in degrees
    a=np.radians(np.linspace(a0,a1,n)); x,y=r*np.cos(a),r*np.sin(a); z=0*a; P={'xy':(x,y,z),'xz':(x,z,y),'zy':(z,y,x)}[plane]; return np.stack(P,1)+np.asarray(c,float)
def curve(P,n=40):   # a soft line through the points
    P=np.asarray(P,float); m=len(P); t=np.linspace(0,m-1,n); o=[]
    for q in t: i=min(m-2,int(q)); u=q-i; p0,p1,p2,p3=P[max(0,i-1)],P[i],P[i+1],P[min(m-1,i+2)]; o.append(p1+.5*u*(p2-p0+u*(2*p0-5*p1+4*p2-p3+u*(3*(p1-p2)+p3-p0))))
    return np.array(o)
