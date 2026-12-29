"""A real space with a free camera: rooms, streets, stages, landscapes, machines. Nothing here has to lie on a table.
units: metres. x right, y up, z towards us; the camera usually stands at +z and looks to -z. Colours '#RRGGBB'; rot = (rx,ry,rz) in degrees.
S=World(F); S.add(mesh,skin,at=…); lights; S.path=…; his picture is S.screen(…) on anything, or S.projector(…) thrown on what is there."""
import ctypes as CT,os,math
from .film import *
from . import film as _film
_W=CT.CDLL(os.path.join(HERE,'raster.so')); _f,_i,_p=CT.c_float,CT.c_int,CT.c_void_p
class _Tex(CT.Structure): _fields_=[('d',_p*12),('w',_i*12),('h',_i*12),('n',_i),('c',_i)]
class _Mat(CT.Structure): _fields_=[('a',_Tex),('m',_Tex),('b',_Tex),('bk',_f),('col',_f*3)]+[(k,_f) for k in ('ro','me','em','co','tr','sh','su','sv','ou','ov')]+[('cut',_i),('two',_i),('mir',_f),('al',_f)]
class _Draw(CT.Structure): _fields_=[('P',_p),('N',_p),('T',_p),('I',_p),('nv',_i),('nt',_i),('mat',_i),('fl',_i),('M',_f*12)]
class _Light(CT.Structure): _fields_=[('kind',_i),('map',_i),('p',_f*3),('d',_f*3),('u',_f*3),('v',_f*3),('col',_f*3)]+[(k,_f) for k in ('ang','soft','size','reach','beam','ext','nr','fr')]+[('ck',_p),('cw',_i),('ch',_i),('cx',_f),('cy',_f)]
class _Frame(CT.Structure): _fields_=[('W',_i),('H',_i),('e',_f*3),('r',_f*3),('u',_f*3),('f',_f*3),('k',_f),('cx',_f),('cy',_f),('nr',_f),('D',_p),('nd',_i),('M',_p),('L',_p),('nl',_i),('sres',_i),('env',_p*8),('es',_i*8),('en',_i),('irr',_p),('is_',_i),('sky',_p),('sw',_i),('sh',_i),('skx',_f),('ek',_f),('ak',_f),('sk',_f),('fog',_f),('fogc',_f*3),('fogh',_f),('fogy',_f),('aor',_f),('aok',_f),('mi',_p),('mw',_i),('mh',_i),('my',_f),('clip',_i),('t',_f),('half',_i),('out',_p),('dep',_p)]
for _n,_a in (('shadows',[_p]),('render',[_p]),('beams',[_p,_p,_i,_i,_i,_i,_f,_f,_f,_p]),('dof',[_p,_p,_p,_i,_i,_f,_i,_p]),('glow',[_p,_p,_i,_i,_p,_i,_i]),('glow1',[_p,_p,_i,_i,_p,_i]),('dots',[_p,_p,_i,_i,_p,_i,_i]),('smear',[_p,_p,_i,_i,_p,_p,_f,_i,_p]),('finish',[_p,_i,_i,_p,_i,_i,_f,_f,_f,_f,_p])): getattr(_W,_n).argtypes=_a; getattr(_W,_n).restype=None
V=lambda *a:np.array(a,float)
def unit(v): v=np.asarray(v,float); return v/max(1e-12,float(np.linalg.norm(v)))
bl=lambda h,k=1.:s2l(np.array(rgb255(h))/255.)[::-1]*k          # '#rrggbb' -> linear b,g,r
# ---------------------------------------------------------------- what things are made of
def pyr(a,least=4):
    """a picture and its smaller copies"""
    a=np.ascontiguousarray(a); o=[a]
    while min(o[-1].shape[:2])>least and len(o)<12: h,w=o[-1].shape[:2]; o.append(np.ascontiguousarray(cv2.resize(o[-1],(max(1,w//2),max(1,h//2)),interpolation=cv2.INTER_AREA)))
    return o
def _t(P_):
    t=_Tex()
    if P_:
        for i,a in enumerate(P_): t.d[i]=a.ctypes.data; t.w[i]=a.shape[1]; t.h[i]=a.shape[0]
        t.n=len(P_); t.c=1 if P_[0].ndim==2 else P_[0].shape[2]
    return t
class Skin:
    """colour (or a picture), how rough, metal, emit (shines by itself), coat (varnish), through (light comes through: leaves, paper, cloth), sheen (velvet), bump (heights in metres), size = metres that one repeat of the texture covers,
    cut: transparent where the picture is transparent; two: seen from both sides; mirror: share of the mirrored room (only on the plane y = S.mirror); al<1 or soft=True: glass, gauze, smoke"""
    def __init__(s,col='#FFFFFF',img=None,rough=.6,metal=0.,emit=0.,coat=0.,through=0.,sheen=0.,bump=None,bk=1.,mat=None,size=None,cut=False,two=False,mirror=0.,al=1.,soft=False,off=(0.,0.)):
        s.col=bl(col) if isinstance(col,str) else np.asarray(col,float); s.A=pyr(img) if img is not None else None; s.B=pyr(np.asarray(bump,np.float32)) if bump is not None else None; s.Mt=pyr(mat) if mat is not None else None; s.k=dict(ro=rough,me=metal,em=emit,co=coat,tr=through,sh=sheen,mir=mirror,al=al); s.bk=bk; z=(1.,1.) if size is None else (1./size,1./size) if not isinstance(size,(tuple,list)) else (1./size[0],1./size[1]); s.rep=z; s.off=list(off); s.cut,s.two=int(cut),int(two or through>0 or cut); s.soft=soft or al<1
    def paint(s,img): s.A=pyr(img)
    def but(s,**k):
        """the same skin, something changed: skin.but(col='#...',rough=.2)"""
        q=Skin.__new__(Skin); q.__dict__.update(s.__dict__); q.k=dict(s.k); q.off=list(s.off)
        for n,v in k.items():
            if n=='col': q.col=bl(v) if isinstance(v,str) else np.asarray(v,float)
            elif n=='size': q.rep=(1./v,1./v) if not isinstance(v,(tuple,list)) else (1./v[0],1./v[1])
            elif n in ('two','cut'): setattr(q,n,int(v))
            elif n in ('soft','bk'): setattr(q,n,v)
            else: q.k[dict(rough='ro',metal='me',emit='em',coat='co',through='tr',sheen='sh',mirror='mir',al='al')[n]]=v
        return q
    def c(s):
        m=_Mat(); m.a=_t(s.A); m.b=_t(s.B); m.m=_t(s.Mt); m.bk=s.bk; m.col[:]=[float(v) for v in s.col]
        for n,v in s.k.items(): setattr(m,n,float(v))
        m.su,m.sv=s.rep; m.ou,m.ov=s.off; m.cut,m.two=s.cut,s.two; return m
def of(tx,size,q=1.2,strong=1.,**k):
    """a texture of the studio (colour, height, material) as a skin; size = metres of one repeat"""
    C,H_,M=tx; n=C.shape[1]; return Skin(img=C,bump=H_,bk=size/(n/q)*strong,mat=M,size=size,**k)
# ---------------------------------------------------------------- shapes
class Mesh:
    def __init__(s,P_,N_,T_,I_): s.P,s.N,s.T,s.I=[np.ascontiguousarray(a,np.float32) for a in (P_,N_,T_)]+[np.ascontiguousarray(I_,np.int32)]
    def moved(s,at=(0,0,0),rot=(0,0,0),sc=1.):
        M=place_(at,rot,sc); R=M[:3,:3]; N_=s.N@np.linalg.inv(R); N_/=np.maximum(np.linalg.norm(N_,axis=1,keepdims=True),1e-9); return Mesh(s.P@R.T+M[:3,3],N_,s.T,s.I)
    def box(s): return s.P.min(0),s.P.max(0)
def place_(at=(0,0,0),rot=(0,0,0),sc=1.):
    """a 3x4 matrix: size, then turn (z, x, y), then place"""
    a,b,c=[math.radians(v) for v in rot]; X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]); Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]); S_=np.diag([sc]*3 if not isinstance(sc,(tuple,list,np.ndarray)) else sc); return np.c_[Y@X@Z@S_,np.asarray(at,float)]
def merge(*q):
    """many shapes as one (faster): merge(mesh, (mesh,at,rot,sc), …)"""
    q=[m if isinstance(m,Mesh) else m[0].moved(*m[1:]) for m in q]; o=np.cumsum([0]+[len(m.P) for m in q]); return Mesh(np.vstack([m.P for m in q]),np.vstack([m.N for m in q]),np.vstack([m.T for m in q]),np.vstack([m.I+k for m,k in zip(q,o)]))
def wrap(m,turn=False):
    """lays the texture over a shape made of parts in one piece (metres); turn = the grain runs sideways"""
    a=np.abs(m.N); k=a.argmax(1); x,y,z=m.P.T; u=np.where(k==0,z,x); v=np.where(k==1,z,-y); return Mesh(m.P,m.N,np.stack([v,u] if turn else [u,v],1),m.I)
def grid(P_,uv=None,flip=False):
    """a surface from points (m,n,3)"""
    P_=np.asarray(P_,np.float32); m,n=P_.shape[:2]; du,dv=np.gradient(P_,axis=1),np.gradient(P_,axis=0); N_=np.cross(du,dv); N_=-N_ if flip else N_; N_/=np.maximum(np.linalg.norm(N_,axis=-1,keepdims=True),1e-9)
    if uv is None: u,v=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,m)); uv=np.stack([u,v],-1)
    k=(np.arange(m-1)[:,None]*n+np.arange(n-1)[None]).ravel(); I_=np.vstack([np.c_[k,k+1,k+n],np.c_[k+1,k+n+1,k+n]]); return Mesh(P_.reshape(-1,3),N_.reshape(-1,3),np.asarray(uv,np.float32).reshape(-1,2),I_)
def floor(w,d,n=1,y=0.):
    """lying flat, facing up; texture in metres"""
    x,z=np.meshgrid(np.linspace(-w/2,w/2,n+1),np.linspace(-d/2,d/2,n+1)); g=grid(np.stack([x,x*0+y,z],-1),np.stack([x,z],-1),True); g.N[:]=[0,1,0]; return g
def wall(w,h,n=1):
    """standing, facing us, its foot in the middle of the lower edge; texture in metres"""
    x,y=np.meshgrid(np.linspace(-w/2,w/2,n+1),np.linspace(h,0,n+1)); g=grid(np.stack([x,y,x*0],-1),np.stack([x,h-y],-1)); g.N[:]=[0,0,1]; return g
def card(w,h):
    """a picture that stands, middle at 0,0,0; the picture fills it"""
    x,y=np.meshgrid([-w/2,w/2],[h/2,-h/2]); g=grid(np.stack([x,y,x*0],-1)); g.N[:]=[0,0,1]; return g
def box(w,h,d,r=.0):
    """a block that stands on 0,0,0; r = rounded edges"""
    a=np.array([w/2,h/2,d/2]); r=min(r,.49*min(w,h,d)); P_,N_,T_,I_=[],[],[],[]
    if r>.014:      # really round
        th=np.tan(np.radians([0,15,30,45])); q=[]
        for i in range(3):
            j,k=(i+1)%3,(i+2)%3; g=[np.r_[-(x-r)-r*th[::-1],(x-r)+r*th] for x in (a[j],a[k])]; U,W_=np.meshgrid(*g)
            for s in (-1,1): p=np.zeros(U.shape+(3,)); p[...,i],p[...,j],p[...,k]=a[i]*s,U,W_; c=np.clip(p,-(a-r),a-r); n_=p-c; n_/=np.maximum(np.linalg.norm(n_,axis=-1,keepdims=True),1e-9); m=grid(c+n_*r+[0,h/2,0]); m.N=np.ascontiguousarray(n_.reshape(-1,3),np.float32); q.append(m)
        return wrap(merge(*q))
    def quad(p,n):
        k=len(P_); p=[np.asarray(q,float) for q in p]; n=[np.asarray(q,float) for q in n]; c=np.cross(p[1]-p[0],p[2]-p[0]); m=sum(n); ax=int(np.argmax(np.abs(m)))
        for q,v in zip(p,n): P_.append(q+[0,h/2,0]); N_.append(unit(v)); T_.append((q[2],-q[1]) if ax==0 else (q[0],q[2]) if ax==1 else (q[0],-q[1]))
        I_.extend([(k,k+1,k+2),(k,k+2,k+3)] if len(p)==4 else [(k,k+1,k+2)])
    e=np.eye(3)
    for i in range(3):
        j,k=(i+1)%3,(i+2)%3
        for s in (-1,1): c=lambda u,v:e[i]*a[i]*s+e[j]*(a[j]-r)*u+e[k]*(a[k]-r)*v; quad([c(-1,-1),c(1,-1),c(1,1),c(-1,1)],[e[i]*s]*4)
        if r>0:
            for s in (-1,1):
                for q in (-1,1): f=lambda v,m:e[k]*(a[k]-r)*v+(e[i]*a[i]*s+e[j]*(a[j]-r)*q if m==0 else e[j]*a[j]*q+e[i]*(a[i]-r)*s); quad([f(-1,0),f(1,0),f(1,1),f(-1,1)],[e[i]*s,e[i]*s,e[j]*q,e[j]*q])
    if r>0:
        for s in (-1,1):
            for t in (-1,1):
                for u in (-1,1): g=np.array([s,t,u]); quad([(a-r)*g+e[i]*r*g[i] for i in range(3)],[e[i]*g[i] for i in range(3)])
    return Mesh(P_,N_,T_,I_)
def lathe(prof,n=48,crease=40):
    """turned things: prof = [(radius, height)…]: up the outside, then down the inside"""
    p=np.array(prof,float); m=len(p); d=np.diff(p,axis=0); nn=np.c_[d[:,1],-d[:,0]]; nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); R,N2=[],[]; L=np.r_[0,np.cumsum(np.hypot(*d.T))]; U=[]
    for i in range(m):
        a=nn[i-1] if i>0 else nn[0]; b=nn[i] if i<m-1 else nn[-1]
        if a@b>math.cos(math.radians(crease)): c=unit(a+b); R.append(p[i]); N2.append(c); U.append(L[i])
        else: R+=[p[i],p[i]]; N2+=[a,b]; U+=[L[i],L[i]]
    R,N2=np.array(R),np.array(N2); an=np.linspace(0,2*np.pi,n+1); c,s=np.cos(an),np.sin(an); P_=np.stack([R[:,:1]*c,np.repeat(R[:,1:],n+1,1),R[:,:1]*s],-1); N_=np.stack([N2[:,:1]*c,np.repeat(N2[:,1:],n+1,1),N2[:,:1]*s],-1); rm=max(R[:,0].max(),1e-6); uv=np.stack([np.repeat(an[None],len(R),0)*rm,np.repeat(np.array(U)[:,None],n+1,1)],-1); g=grid(P_,uv); g.N=np.ascontiguousarray(N_.reshape(-1,3),np.float32); return g
def ballm(r=1.,n=32): a=np.linspace(-90,90,n//2+1); return lathe([(max(1e-4,r*math.cos(math.radians(v))),r*math.sin(math.radians(v))) for v in a],n,180)
def rodm(r,h,n=20,bev=0.): return lathe([(1e-4,0),(r-bev,0),(r,bev),(r,h-bev),(r-bev,h),(1e-4,h)] if bev>0 else [(1e-4,0),(r,0),(r,h),(1e-4,h)],n)
def tube(pts,r,n=8,closed=False):
    """a wire, a branch, a neon tube along points; r = one number or one for every point"""
    p=np.asarray(pts,float); m=len(p); r=np.broadcast_to(np.asarray(r,float),(m,)); d=np.gradient(p,axis=0) if not closed else np.roll(p,-1,0)-np.roll(p,1,0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); u=np.cross(d[0],[0,1,0] if abs(d[0][1])<.9 else [1,0,0]); u=unit(u); F_=[]
    for i in range(m): u=u-d[i]*(u@d[i]); u=unit(u); F_.append((u,np.cross(d[i],u)))
    a=np.linspace(0,2*np.pi,n+1); Q=np.array([[math.cos(v)*x+math.sin(v)*y for v in a] for x,y in F_]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; g=grid(p[:,None]+Q*r[:,None,None],np.stack([np.repeat(a[None]*float(r.max()),m,0),np.repeat(L[:,None],n+1,1)],-1)); g.N=np.ascontiguousarray(Q.reshape(-1,3),np.float32); return g
class Cut:
    """a shape cut out of a board: letters, signs, figures, cogs. path in its own units, s metres each -> .mesh (sides), .face, .skin of the face. Use S.cut()"""
def sides(mask,q,s,depth,z0=0.,sm=1.2):
    """the edge of a shape as a strip (mask in pixels, q pixels per unit, s metres per unit), middle at 0,0"""
    m=(mask>127).astype(np.uint8); cs,_=cv2.findContours(cv2.copyMakeBorder(m,2,2,2,2,cv2.BORDER_CONSTANT),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); h,w=mask.shape; P_,N_,T_,I_=[],[],[],[]; k=0
    for c in cs:
        c=c[:,0].astype(float)-2+.5
        if len(c)<8: continue
        n=len(c); g=np.exp(-.5*(np.arange(-5,6)/sm)**2); g/=g.sum(); c=np.stack([np.convolve(np.r_[c[-5:,i],c[:,i],c[:5,i]],g,'valid') for i in (0,1)],1); keep=cv2.approxPolyDP(c.astype(np.float32)[:,None],.32,True)[:,0]; c=keep.astype(float); n=len(c)
        if n<3: continue
        d=np.roll(c,-1,0)-c; l=np.maximum(np.linalg.norm(d,axis=1),1e-9); d/=l[:,None]; nn=np.c_[-d[:,1],d[:,0]]; L=np.r_[0,np.cumsum(l)]/q*s
        for i in range(n):
            a,b=c[i],c[(i+1)%n]; na,nb=nn[i],nn[i]; pv,nx=nn[i-1],nn[(i+1)%n]
            if pv@nn[i]>.72: na=pv+nn[i]
            if nx@nn[i]>.72: nb=nx+nn[i]
            for q_,v,u in ((a,na,L[i]),(b,nb,L[i+1])):
                x,y=(q_[0]-w/2)/q*s,-(q_[1]-h/2)/q*s; v=unit((v[0],-v[1])); P_+=[(x,y,z0),(x,y,z0+depth)]; N_+=[(v[0],v[1],0)]*2; T_+=[(u,0),(u,depth)]
            I_+=[(k,k+1,k+2),(k+1,k+3,k+2)]; k+=4
    return Mesh(P_,N_,T_,I_) if P_ else None
def lay(P_,h,w,rep,W_,H_):
    """a repeating texture (its pyramid) laid over a board of W_ x H_ metres, h x w pixels"""
    a=P_[0]; r=W_*rep[0]*a.shape[1]/w; i=int(clamp(math.log2(max(r,1.)),0,len(P_)-1)); a=P_[i]; th,tw=a.shape[:2]; x=((np.arange(w)+.5)/w*W_*rep[0]*tw)%tw; y=((np.arange(h)+.5)/h*H_*rep[1]*th)%th; return cv2.remap(a,np.repeat(x[None],h,0).astype(np.float32),np.repeat(y[:,None],w,1).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def edge(mask,q,top,w):
    """heights of a rounded edge (units)"""
    d=cv2.distanceTransform((mask>127).astype(np.uint8),cv2.DIST_L2,5)/q; u=np.clip(d/max(w,1e-3),0,1); return (top*np.sqrt(np.clip(1-(1-u)**2,0,1))).astype(np.float32)
def pathmask(p,q=2.,pad=4.):
    """a path as a picture -> mask, middle x, middle y, width, height (units)"""
    b=p.getBounds(); w,h=b.width()+2*pad,b.height()+2*pad; a=np.zeros((int(h*q),int(w*q),4),np.uint8); sf,cv=on(a); cv.scale(a.shape[1]/w,a.shape[0]/h); cv.translate(pad-b.left(),pad-b.top()); cv.drawPath(p,fill('#FFFFFF')); sf.flushAndSubmit(); return a[...,3].copy(),b.left()+b.width()/2,b.top()+b.height()/2,w,h
# ---------------------------------------------------------------- the surroundings
def _octdirs(n):
    y,x=np.mgrid[0:n,0:n]; x=(x+.5)/n*2-1; y=(y+.5)/n*2-1; z=1-np.abs(x)-np.abs(y); m=z<0; X=np.where(m,(1-np.abs(y))*np.sign(x+1e-9),x); Z=np.where(m,(1-np.abs(x))*np.sign(y+1e-9),y); d=np.stack([X,z,Z],-1); return d/np.linalg.norm(d,axis=-1,keepdims=True)
class Env:
    """light from everywhere. fn(directions (…,3)) -> linear b,g,r. Mirrors and metal show it, shadows are filled by it"""
    def __init__(s,fn,n=192):
        a=fn(_octdirs(n)).astype(np.float32); s.L=[np.ascontiguousarray(a)]; D=_octdirs(48).reshape(-1,3); c=cv2.resize(a,(48,48),interpolation=cv2.INTER_AREA).reshape(-1,3); wt=1.
        for m,e in ((96,None),(48,60.),(32,18.),(24,6.),(16,2.5)):
            if e is None: s.L.append(np.ascontiguousarray(cv2.GaussianBlur(cv2.resize(a,(m,m),interpolation=cv2.INTER_AREA),(0,0),1.1))); continue
            q=_octdirs(m).reshape(-1,3); w=np.clip(q@D.T,0,1)**e; s.L.append(np.ascontiguousarray((w@c/w.sum(1,keepdims=True)).reshape(m,m,3).astype(np.float32)))
        q=_octdirs(32).reshape(-1,3); w=np.clip(q@D.T,0,1); s.irr=np.ascontiguousarray((w@c/w.sum(1,keepdims=True)).reshape(32,32,3).astype(np.float32))
def around(top='#8FA3B5',side='#5A5F66',low='#3A332C',k=1.,lights=()):
    """soft surroundings of a room: above, at eye height, below + lights=[(direction, half width, softness, colour, strength)] that shine in metal"""
    a,b,c=bl(top,k),bl(side,k),bl(low,k)
    def f(d):
        y=d[...,1:2]; o=np.where(y>0,b+(a-b)*np.clip(y,0,1)**.7,b+(c-b)*np.clip(-y,0,1)**.5)
        for q in lights: v=unit(q[0]); m=np.degrees(np.arccos(np.clip(d@v,-1,1))); o=o+(1-sstep(q[1],q[1]+q[2],m))[...,None]*bl(q[3],q[4])
        return o
    return Env(f)
class Sky:
    """what is seen behind everything. paint(u 0..1, elevation in degrees) -> linear b,g,r. Use sky()"""
    def __init__(s,a): s.a=np.ascontiguousarray(a.astype(np.float32))
    def env(s,k=1.):
        a=s.a; h,w=a.shape[:2]
        def f(d): u=np.arctan2(d[...,0],-d[...,2])/(2*np.pi)+.5; v=np.arccos(np.clip(d[...,1],-1,1))/np.pi; b=cv2.GaussianBlur(cv2.resize(a,(256,128),interpolation=cv2.INTER_AREA),(0,0),1.); return b[np.clip((v*127).astype(int),0,127),np.clip((u*255).astype(int),0,255)]*k
        return Env(f)
def sky(high='#0B1730',mid='#27406B',low='#E29A62',ground='#1A1714',stars=0.,clouds=0.,cloud='#FFFFFF',sun=None,seed=1,n=1536,k=1.,curve=.55,milky=0.):
    """high, mid, low = colours from above to the horizon; stars 0..1; clouds 0..1; sun=(direction, colour, strength, size in degrees)"""
    h=n//2; el=90-(np.arange(h)+.5)/h*180; a_,b_,c_,g_=[bl(q) for q in (high,mid,low,ground)]; t=np.clip(el/90,0,1)[:,None]**curve; C=np.where(t<.5,c_+(b_-c_)*(t/.5)**.8,b_+(a_-b_)*((t-.5)/.5)); C=np.where(el[:,None]<0,g_+(c_*.6-g_)*np.exp(el[:,None]/6.),C); o=np.repeat(C[:,None],n,1).astype(np.float32); u=(np.arange(n)+.5)/n*2*np.pi; ce,se=np.cos(np.radians(el))[:,None],np.sin(np.radians(el))[:,None]; D=np.stack([np.sin(u)[None]*ce,np.repeat(se,n,1),-np.cos(u)[None]*ce],-1)
    if sun: v=unit(sun[0]); m=np.degrees(np.arccos(np.clip(D@v,-1,1))); q=bl(sun[1],sun[2]); o+=((1-sstep(sun[3],sun[3]*1.25,m))*6+np.exp(-m/(sun[3]*2.5+2.))*.9+np.exp(-m/22.)*.32)[...,None]*q
    if clouds>0:
        y=np.maximum(se,.045); X,Z=D[...,0]/y,D[...,2]/y; f=_cloud(X*.16+3.1,Z*.16+1.7,seed); d=np.clip((f-(.66-.30*clouds))*4.2,0,1)*np.clip(el[:,None]/9.,0,1); lit_=np.clip((f-_cloud(X*.16+3.1+.05,Z*.16+1.7+.03,seed))*7+.55,.15,1.2); cc=bl(cloud); o=o*(1-d[...,None]*.88)+(cc*lit_[...,None]*(.35+.65*np.clip(se,0,1))[...,None]+o*.25)*d[...,None]*.88
    if milky>0: v=unit((.5,.62,-.6)); q=np.abs(D@v); f=_cloud(D[...,0]*2.2+5,D[...,2]*2.2+D[...,1]*2,seed+4); o+=(np.exp(-(q/.20)**2)*np.clip(f*1.9-.55,0,1)*np.clip(el[:,None]/20.,0,1))[...,None]*bl('#A9BDF0',.10*milky)
    if stars>0:
        r=np.random.RandomState(seed); m=int(1700*stars); z=r.rand(m); e=np.arcsin(z); U=r.rand(m)*n; yy=((90-np.degrees(e))/180*h); s=(r.rand(m)**5)*1.5+.10; tp=r.rand(m)
        for x,y,b,q in zip(U,yy,s,tp):
            i,j=int(x)%n,int(clamp(y,0,h-1)); c=(bl('#FFE3C4') if q<.22 else bl('#CFE0FF') if q>.6 else np.ones(3))*b*2.2; o[j,i]+=c
            if b>.55: o[j,(i+1)%n]+=c*.10; o[j,i-1]+=c*.10; o[max(0,j-1),i]+=c*.10; o[min(h-1,j+1),i]+=c*.10
    return Sky(o*k)
_CL={}
def _cloud(x,y,seed):
    if seed not in _CL: _CL[seed]=tex.fb(1024,sc=5,oc=7,seed=seed,gain=.55)
    a=_CL[seed]; return cv2.remap(a,(np.mod(x,1.)*1023).astype(np.float32),(np.mod(y,1.)*1023).astype(np.float32),cv2.INTER_LINEAR)
# ---------------------------------------------------------------- the camera
class Eye:
    """a camera: where it stands, what it looks at, how wide (degrees from top to bottom), roll, focus = distance (None: what it looks at), blur = opening (metres; .0 all sharp, .05 soft)"""
    def __init__(s,at,to,fov=38.,roll=0.,focus=None,blur=.02): s.at,s.to=np.asarray(at,float),np.asarray(to,float); s.fov,s.roll,s.blur=fov,roll,blur; s.focus=focus if focus is not None else float(np.linalg.norm(s.to-s.at))
    def __call__(s,t): return s
    def mix(a,b,k): e=Eye(a.at*(1-k)+b.at*k,a.to*(1-k)+b.to*k,math.exp(mix(math.log(a.fov),math.log(b.fov),k)),mix(a.roll,b.roll,k),math.exp(mix(math.log(max(.01,a.focus)),math.log(max(.01,b.focus)),k)),mix(a.blur,b.blur,k)); return e
    def axes(s): f=unit(s.to-s.at); r=np.cross(f,[0,1,0]); r=unit(r) if np.linalg.norm(r)>1e-6 else V(1,0,0); u=np.cross(r,f); a=math.radians(s.roll); return r*math.cos(a)+u*math.sin(a),u*math.cos(a)-r*math.sin(a),f
class Trip:
    """Trip(Eye, (leaves at, seconds, Eye), …): the camera's way. arc=(x,y,z): it turns around that point instead of cutting through"""
    def __init__(s,start,*legs): s.a,s.L=start,legs
    def __call__(s,t):
        c=s.a
        for q in s.L:
            t0,d,b=q[:3]; o=q[3] if len(q)>3 else {}
            if t<=t0: break
            k=o.get('ease',glide)(clamp((t-t0)/d)); e=c.mix(b,k)
            if 'arc' in o:
                m=np.asarray(o['arc'],float); p,q_=c.at-m,b.at-m; a0,a1=math.atan2(p[0],p[2]),math.atan2(q_[0],q_[2]); da=(a1-a0+math.pi)%(2*math.pi)-math.pi+2*math.pi*o.get('turns',0); a=a0+da*k; r=mix(math.hypot(p[0],p[2]),math.hypot(q_[0],q_[2]),k); e.at=m+V(math.sin(a)*r,mix(p[1],q_[1],k),math.cos(a)*r)
            if 'lift' in o: e.at=e.at+V(0,o['lift']*math.sin(math.pi*k),0)
            c=e
        return c
class Cuts:
    """a camera with set-ups and cuts: Cuts((from second, Eye), (from second, Eye, Eye it drifts to), …). Cut only in his pauses"""
    def __init__(s,*q): s.q=q; s.cuts=[a[0] for a in q[1:]]
    def __call__(s,t):
        i=max([0]+[j for j,a in enumerate(s.q) if a[0]<=t+1e-6]); a=s.q[i]
        if len(a)<3: return a[1]
        e=s.q[i+1][0] if i+1<len(s.q) else a[0]+6.; return a[1].mix(a[2],clamp((t-a[0])/max(.1,e-a[0])))
def beside(film,kind='below',share=.46,soft=70.,size=1.,at=(.5,.42),r=.3,wave=0.,seed=1):
    """he and the world in one picture: S.over=beside(F,'below'). kind: below, above, left, right (he has that share of the film), circle (at, r = share of the width). wave = the border is a line of hills (pixels)"""
    W,H=film.W,film.H; y,x=np.mgrid[0:H,0:W].astype(np.float32); fx,fy=film.face; w_=(np.interp(np.arange(W),np.linspace(0,W,14),np.random.RandomState(seed).randn(14))*wave).astype(np.float32); w_=cv2.GaussianBlur(w_[None],(0,0),28)[0]
    if kind in('below','above'): b=H*(1-share) if kind=='below' else H*share; m=(y-b-w_[None])/soft+.5; m=m if kind=='below' else 1-m; X,Y=W*.5,(H*(1-share*.60) if kind=='below' else H*share*.46)
    elif kind in('left','right'): b=W*(1-share) if kind=='right' else W*share; m=(x-b)/soft+.5; m=m if kind=='right' else 1-m; X,Y=(W*(1-share/2) if kind=='right' else W*share/2),H*.42
    else: m=(r*W-np.hypot(x-at[0]*W,y-at[1]*H))/max(2.,soft*.05)+.5; X,Y=at[0]*W,at[1]*H
    m=np.clip(m,0,1); m=(m*m*(3-2*m))[...,None]; M=np.float32([[size,0,X-fx*size],[0,size,Y-fy*size]])
    def f(im,e,t): h=cv2.warpAffine(film.foot(int(round(t*film.fps))),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); return cv2.convertScaleAbs(im.astype(np.float32)*(1-m)+h.astype(np.float32)*m)
    return f
# ---------------------------------------------------------------- the space
DRAFT=bool(os.environ.get('HAL_DRAFT')); QUICK=float(os.environ.get('E1_SIZE','1'))      # .75: drawn a little smaller and brought to full size, almost twice as fast (roll.py --quick)
class Item:
    def __init__(s,mesh,skin,at,rot,sc,fl): s.mesh,s.skin,s.at,s.rot,s.sc,s.fl=mesh,skin,at,rot,sc,fl; s.on=True; s.gate=None; s.move=None; s.M=None
    def mat(s): return s.M if s.M is not None else place_(s.at,s.rot,s.sc)
class World:
    ox=0.
    def __init__(s,film,env=None,sky=None,fill=1.,shine=1.,seen=1.,fog=0.,fogc='#8090A0',low=0.,ss=None):
        """env = Env (light from everywhere); sky = Sky; fill/shine = how strong it fills shadows / shows in metal; fog per metre, low = fog lies near the ground up to that height"""
        s.film=film; s.W,s.H=film.W,film.H; s.items=[]; s.lamps=[]; s.sky=sky; s.env=env or (sky.env() if sky else around()); s.fill,s.shine,s.seen=fill,shine,seen; s.fog,s.fogc,s.low,s.fogy=fog,fogc,low,0.; s.fine=2; s.ss=ss or QUICK; s.him=None; s.ticks=[]; s.path=Trip(Eye((0,1.4,6),(0,1.2,0))); s.sway=(.012,.35); s.ao=(.55,.85); s.mirror=None; s.air=(26,14.,.55,.8); s.lines=[]; s.points=[]; s.look=dict(vig=.30,bloom=.10,exp=1.,con=1.); s.sres=1536; s.zoom=lambda t:0.; s.near_=(1.34,.31); s.over=None; s.low_=None; s.dim=lambda t:1.; s.near=.03; s.turn=0.; s.rides=None; s.on_=lambda t:None; s.glowk=1.
    # things
    def add(s,mesh,skin,at=(0,0,0),rot=(0,0,0),sc=1.,shadow=True,move=None,inmirror=True):
        """move(t) -> (at, rot, sc) or None (not there)"""
        mesh=merge(*mesh) if isinstance(mesh,(tuple,list)) else mesh; i=Item(mesh,skin,at,rot,sc,(1 if shadow else 0)|(2 if skin.soft else 0)|(0 if inmirror else 4)); i.move=move; s.items.append(i); return i
    def cut(s,path,depth=.06,k=.01,face=None,side=None,bevel=3.,top=2.5,q=None,at=(0,0,0),rot=(0,0,0),sc=1.,back=True,img=None,move=None,shadow=True,tx=None):
        """a shape (skia path, y down) cut out of a board: k metres for one unit of the path; the middle of the path comes to `at`. The texture of `face` is laid over it; img = a picture on it; tx = (colour, heights in metres, material) made for exactly this board. -> a group that moves together"""
        b=path.getBounds(); q=q or clamp(760./max(b.width(),b.height(),1.),2.,8.); m,mx,my,w,h=pathmask(path,q); return s.board(m,q,k,depth,face,side,bevel,top,at,rot,sc,back,img,move,shadow,tx)
    def board(s,m,q,k,depth=.06,face=None,side=None,bevel=3.,top=2.5,at=(0,0,0),rot=(0,0,0),sc=1.,back=True,img=None,move=None,shadow=True,tx=None):
        face=face or Skin('#D8C6A4'); h,w=m.shape; W_,H_=w/q*k,h/q*k; bu=edge(m,q,top,bevel)*k; mt=None; a=np.full((h,w,3),255,np.uint8)
        if tx is not None: a,b_,mt=[None if v is None else cv2.resize(v,(w,h),interpolation=cv2.INTER_AREA if v.shape[0]>h else cv2.INTER_LINEAR) for v in tx]; bu=bu if b_ is None else bu+b_.astype(np.float32)
        elif face.A is not None and img is None:
            a=lay(face.A,h,w,face.rep,W_,H_)[...,:3]; bu=bu+lay(face.B,h,w,face.rep,W_,H_)*face.bk if face.B is not None else bu; mt=lay(face.Mt,h,w,face.rep,W_,H_) if face.Mt is not None else None
        if img is not None: a=img if img.shape[:2]==(h,w) else cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)
        f=Skin(img=np.ascontiguousarray(np.dstack([a[...,:3],m])),cut=True,two=False,bump=bu.astype(np.float32),bk=1.,mat=mt); f.col=face.col; f.k=dict(face.k); g=Group([]); fr=card(W_,H_); fr.P[:,2]+=depth; g.L.append(s.add(fr,f,at,rot,sc,shadow=False)); e=sides(m,q,k,depth)
        if e is not None: g.L.append(s.add(e,side or face.but(two=True) if side is None else side.but(two=True),at,rot,sc,shadow))
        if back: b=card(W_,H_); b.N[:]=[0,0,-1]; b.I=np.ascontiguousarray(b.I[:,[0,2,1]]); g.L.append(s.add(b,Skin(img=np.ascontiguousarray(np.dstack([a[...,:3],m])),cut=True,two=True).but(col=face.col),at,rot,sc,shadow))
        g.w,g.h,g.d=W_,H_,depth; g.set(at,rot,sc); g.move=move; s.ticks.append(g.tick) if move else None; return g
    def relief(s,th,k=.001,at=(0,0,0),rot=(0,0,0),sc=1.,n=150,move=None,shadow=True,back=None):
        """any Thing of the studio (watch, passport, phone, frame, nameplate …) standing in the space: k metres for one of its units. It faces us; rot=(-90,0,0) lays it down"""
        th=next((q for q in th if hasattr(q,'pw')),None) if isinstance(th,(tuple,list)) else th; st=max(1,int(round(max(th.pw,th.ph)/n))); H_=cv2.resize(th.H,(th.pw//st+1,th.ph//st+1),interpolation=cv2.INTER_AREA); m,nn=H_.shape; A_=th.A; ins=cv2.erode((A_>127).astype(np.uint8),np.ones((3,3),np.uint8),iterations=max(1,st)); Hm=cv2.resize(np.where(ins>0,th.H,0),(nn,m),interpolation=cv2.INTER_AREA)/np.maximum(cv2.resize(ins.astype(np.float32),(nn,m),interpolation=cv2.INTER_AREA),.02); Hm=np.where(cv2.resize(ins.astype(np.float32),(nn,m),interpolation=cv2.INTER_AREA)>.02,Hm,0); f=cv2.dilate(Hm,np.ones((3,3),np.uint8)); Hm=np.where(Hm<=.01,f,Hm); x,y=np.meshgrid(np.linspace(-th.w/2,th.w/2,nn),np.linspace(th.h/2,-th.h/2,m)); g=grid(np.stack([x*k,y*k,Hm*k],-1)); lo=cv2.resize(Hm.astype(np.float32),(th.pw,th.ph),interpolation=cv2.INTER_CUBIC); sk=Skin(img=np.ascontiguousarray(np.dstack([th.C,A_])),mat=th.M,cut=True,bump=(np.where(ins>0,th.H-lo,0)*k).astype(np.float32),bk=1.); sk.two=0; G_=Group([s.add(g,sk,at,rot,sc,shadow)]); top=float(np.median(Hm[Hm>.01])) if (Hm>.01).any() else 1.; e=sides(A_,th.q,k,top*k)
        if e is not None and top*k>.0006: d=cv2.distanceTransform((A_>127).astype(np.uint8),cv2.DIST_L2,3); r=(d>0)&(d<4*th.q); c=np.median(th.C[r],0) if r.any() else np.array([120]*3); mt=np.median(th.M[r],0)/255. if r.any() else [.6,0,0,0]; G_.L.append(s.add(e,Skin(s2l(c/255.),rough=float(mt[0]),metal=float(mt[1]),coat=float(mt[3]),two=True),at,rot,sc,shadow))
        G_.th=th; G_.skin=sk; G_.w,G_.h=th.w*k,th.h*k; G_.set(at,rot,sc); G_.move=move; s.ticks.append(G_.tick) if move else None; return G_
    def screen(s,h=1.,at=(0,0,0),rot=(0,0,0),emit=1.,him=True,mesh=None,skin=None,move=None,**k):
        """his picture as a surface h metres high (middle at `at`), shining (emit=1), or printed / on cloth (emit=0..3). him=True: this is where the film goes in and out"""
        w=h*s.W/s.H; i=s.add(mesh or card(w,h),skin or Skin(img=np.zeros((8,8,3),np.uint8),emit=emit,rough=k.pop('rough',.35),**k),at,rot,move=move); i.w,i.h=w,h; i.show=lambda f:i.skin.paint(np.ascontiguousarray(f))
        if him: s.him=i
        return i
    # light
    def sun(s,to,col='#FFF1DC',k=3.,size=.02,reach=8.,at=(0,0,0),beam=0.,shadow=True):
        """light from far away in the direction `to`; shadows are drawn inside a circle of `reach` metres around `at`; size = how soft they are"""
        d=unit(to); q=dict(kind=0,d=d,col=lig(col,k)[::-1],size=size*2*50 if 0 else size*2.,ext=reach,at=np.asarray(at,float),beam=beam,shadow=shadow); s.lamps.append(q); return q
    def spot(s,at,to,ang=30.,col='#FFE2B8',k=4.,soft=.35,size=.08,reach=6.,beam=0.,shadow=True,img=None,k_=None):
        """a lamp with a cone (ang = degrees from edge to edge). img = a picture it throws (slide, window bars, leaves). beam: seen in the air"""
        q=dict(kind=1,at=np.asarray(at,float),to=np.asarray(to,float),ang=ang,col=lig(col,k)[::-1],soft=soft,size=size,reach=reach,beam=beam,shadow=shadow,img=None); q['show']=lambda f:q.__setitem__('img',np.ascontiguousarray(f[...,:3])); img is not None and q['show'](img); s.lamps.append(q); return q
    def lamp(s,at,col='#FFD9A0',k=1.5,reach=2.,size=.05):
        """a small light on all sides, without shadows, that ends after `reach` metres"""
        q=dict(kind=2,at=np.asarray(at,float),col=lig(col,k)[::-1],reach=reach,size=size,beam=0.,shadow=False); s.lamps.append(q); return q
    def projector(s,at,to,ang=34.,k=12.,beam=.002,soft=.02,reach=9.,**q):
        """throws his picture on whatever stands in its way (a wall, a curtain, houses, smoke)"""
        p=s.spot(at,to,ang,'#FFFFFF',k,soft,.02,reach,beam,**q); p['him']=True; s.beamer=p; return p
    # light drawings: pts(t) or points (n,3); col, w = thickness in metres, k = strength; pts may have gaps (nan)
    def draw(s,pts,col='#9FD0FF',w=.01,k=1.,soft=True,taper=None,one=False):
        """a line of light: points (n,3), a list of lines, or f(t) that gives them (use upto(line,share) to let it be drawn); w = thickness in metres; one=True: a ring or curve of many points, even all along"""
        q=dict(p=pts,col=bl(col),w=w,k=k,soft=soft,taper=taper,one=one); s.lines.append(q); return q
    def dust(s,pts,col='#FFFFFF',r=.01,k=1.,over=False):
        """points of light, snow, sparks: pts(t) -> (n,3) or (n,4) with its own strength"""
        q=dict(p=pts,col=bl(col),r=r,k=k,over=over); s.points.append(q); return q
    # the camera
    def eye(s,t):
        e=s.path(t); a,f=s.sway
        if a>0 and e is not s.full_(): q=float(np.linalg.norm(e.to-e.at)); w=s.calm(t); o=V(math.sin(t*f*2.1+1)+.5*math.sin(t*f*4.7),.7*math.sin(t*f*1.7+2)+.35*math.sin(t*f*3.9),.5*math.sin(t*f*1.3))*a*q*w; e=Eye(e.at+o,e.to+o*.25,e.fov,e.roll,e.focus,e.blur)
        return e
    def calm(s,t): return 1. if s.him is None else min(1.,abs(float(np.linalg.norm(s.path(t).at-s.full_().at)))/(.6*s.him.h))
    def front(s,item=None,fov=30.):
        """the camera stands so that his picture fills the film exactly"""
        i=item or s.him; M=i.mat(); c=M[:,3]; n=unit(M[:,2]); h=i.h*float(np.linalg.norm(M[:,1])); d=h/2/math.tan(math.radians(fov/2)); u=unit(M[:,1]); r=unit(M[:,0]); e=Eye(c+n*d,c,fov,0.,d,.0); r0,u0,_=e.axes(); e.roll=math.degrees(math.atan2(-(u@r0),u@u0)) if abs(n[1])<.999 else 0.; return e
    def blocked(s):
        """what stands between the camera and his picture when the film leaves or reaches it (it would pass before his face)"""
        if s.him is None or not s.him.on: return []
        e=s.front(); o=[]; m=e.focus
        for i in s.items:
            if i is s.him or not i.on or not i.mesh: continue
            M=i.mat()
            if M is None: continue
            P_=i.mesh.P[::max(1,len(i.mesh.P)//4000)]@M[:,:3].T+M[:,3]; q,z=s.proj(e,P_); k=(z>.05)&(z<m*.985)&(q[:,0]>0)&(q[:,0]<s.W)&(q[:,1]>0)&(q[:,1]<s.H)
            if k.any(): o.append(tuple(np.round(P_[k].mean(0),2)))
        return o
    def full_(s):
        if s.him is None: return None
        if getattr(s,'_fr',None) is None or s.him.move: s._fr=s.front()
        return s._fr
    def go(s,*legs):
        """the camera: go((leaves at, seconds, Eye[, {arc,lift,ease}]), …). It starts exactly on his picture (S.him fills the film); without him it starts at the first Eye. Eye None = back to his picture"""
        if s.him is None: s.path=Trip(legs[0][2],*legs[1:]); return s
        f=s.front(); s._fr=f; s.path=Trip(f,*[(q[0],q[1],f if q[2] is None else q[2])+tuple(q[3:]) for q in legs]); return s
    def proj(s,e,P_,W=None,H=None):
        """points of the space -> pixels, distance"""
        W,H=W or s.W,H or s.H; r,u,f=e.axes(); q=np.asarray(P_,float)-e.at; z=q@f; k=H/2/math.tan(math.radians(e.fov/2)); zz=np.where(np.abs(z)<1e-6,1e-6,z); return np.c_[W/2+k*(q@r)/zz,H/2-k*(q@u)/zz],z
    def corners(s,t): M=s.him.mat(); w,h=s.him.w/2,s.him.h/2; P_=np.array([(-w,h,0),(w,h,0),(w,-h,0),(-w,-h,0)])@M[:,:3].T+M[:,3]; return s.proj(s.eye(t),P_)[0]
    # the picture
    def picture(s,t):
        [f(t) for f in s.ticks]; s.on_(t); e=s.eye(t); W,H=(s.W//2//4*4,s.H//2//4*4) if DRAFT else (s.W,s.H) if s.ss==1 else (int(s.W*s.ss)//4*4,int(s.H*s.ss)//4*4); F_=_Frame(); r,u,f=e.axes(); k=H/2/math.tan(math.radians(e.fov/2)); L=[]; mats=[]; mi={}; keep=[]; a_,b_=s.eye(t-.5/s.film.fps),s.eye(t+.5/s.film.fps); q_=e.at+f*max(.3,e.focus); fast=float(np.hypot(*(s.proj(b_,[q_],W,H)[0][0]-s.proj(a_,[q_],W,H)[0][0]))) if not any(abs(t-c)<1.1/s.film.fps for c in getattr(s.path,'cuts',())) and not DRAFT else 0.
        for i in s.items:
            if i.move and not isinstance(i,Group):
                q=i.move(t); i.on=q is not None
                if q is not None: i.at,i.rot,i.sc=(tuple(q)+((0,0,0),1.))[:3] if len(q)<3 else q
            if i.on and (i.gate is None or i.gate[0]<=t<=i.gate[1]): L.append(i)      # gate: the seconds in which it can be seen at all
        soft=[i for i in L if i.fl&2]; soft.sort(key=lambda i:-float(np.linalg.norm(i.mat()[:,3]-e.at))); L=[i for i in L if not i.fl&2]+soft; D=(_Draw*max(1,len(L)))()
        for d,i in zip(D,L):
            m=i.mesh; d.P,d.N,d.T,d.I=m.P.ctypes.data,m.N.ctypes.data,m.T.ctypes.data,m.I.ctypes.data; d.nv,d.nt=len(m.P),len(m.I); d.fl=i.fl; d.M[:]=[float(v) for v in i.mat().ravel()]; q=id(i.skin)
            if q not in mi: mi[q]=len(mats); mats.append(i.skin.c()); keep.append(i.skin)
            d.mat=mi[q]
        MT=(_Mat*max(1,len(mats)))(*mats); LL=[]; nm=0
        for q in s.lamps:
            if q.get('gate') and not q['gate'][0]<=t<=q['gate'][1]: continue
            q=q(t) if callable(q) else q; kk=q.get('dim',1.); kk=kk(t) if callable(kk) else kk
            if kk<=0: continue
            l=_Light(); l.kind=q['kind']; l.col[:]=[float(v)*kk for v in q['col']]; l.beam=q['beam']*.35; l.size=q['size']; l.map=-1; l.reach=q.get('reach',1.); l.nr=.05; l.soft=max(.004,q.get('soft',.3))
            if q['kind']==0: d=unit(q['d']); a=np.cross(d,[0,1,0]) if abs(d[1])<.95 else V(1,0,0); a=unit(a); b=np.cross(d,a); c=q['at']-d*40.; l.p[:],l.d[:],l.u[:],l.v[:]=c,d,a,b; l.ext=q['ext']
            elif q['kind']==1:
                d=unit(q['to']-q['at']); a=np.cross(d,[0,1,0]); a=unit(a) if np.linalg.norm(a)>1e-6 else V(1,0,0); b=np.cross(d,a); l.p[:],l.d[:],l.u[:],l.v[:]=q['at'],d,a,b; l.ang=math.tan(math.radians(q['ang']/2))
                if q['img'] is not None: g=q['img']; keep.append(g); l.ck=g.ctypes.data; l.cw,l.ch=g.shape[1],g.shape[0]; l.cx,l.cy=(1.,g.shape[0]/g.shape[1]) if g.shape[1]>g.shape[0] else (g.shape[1]/g.shape[0],1.)
            else: l.p[:]=q['at']
            if q['shadow'] and nm<6: l.map=nm; nm+=1
            LL.append(l)
        LT=(_Light*max(1,len(LL)))(*LL); F_.W,F_.H=W,H; F_.e[:]=e.at; F_.r[:],F_.u[:],F_.f[:]=r,u,f; F_.k,F_.cx,F_.cy=k,W/2,H/2; F_.half=s.fine if fast<32 and not DRAFT else 1; F_.nr=s.near; F_.D=CT.addressof(D); F_.nd=len(L); F_.M=CT.addressof(MT); F_.L=CT.addressof(LT); F_.nl=len(LL); F_.sres=s.sres
        for j,a in enumerate(s.env.L): F_.env[j]=a.ctypes.data; F_.es[j]=a.shape[0]
        F_.en=len(s.env.L); F_.irr=s.env.irr.ctypes.data; F_.is_=32; dm=s.dim(t)
        if s.sky: F_.sky=s.sky.a.ctypes.data; F_.sw,F_.sh=s.sky.a.shape[1],s.sky.a.shape[0]; F_.skx=s.turn(t) if callable(s.turn) else s.turn
        F_.ek,F_.ak,F_.sk=s.shine*dm,s.fill*dm,s.seen*dm; F_.fog=s.fog; F_.fogc[:]=[float(v)*dm for v in bl(s.fogc)]; F_.fogh,F_.fogy=s.low,s.fogy; F_.aor,F_.aok=s.ao; F_.t=t; out=np.empty((H,W,3),np.float32); dep=np.empty((H,W),np.float32); F_.out,F_.dep=out.ctypes.data,dep.ctypes.data; _W.shadows(CT.byref(F_))
        if s.mirror is not None:
            w2,h2=W//2,H//2; m_=np.empty((h2,w2,3),np.float32); md=np.empty((h2,w2),np.float32); F_.W,F_.H=w2,h2; F_.k,F_.cx,F_.cy=k/2,w2/2,h2/2; F_.e[:]=(e.at[0],2*s.mirror-e.at[1],e.at[2]); F_.r[:]=(r[0],-r[1],r[2]); F_.u[:]=(u[0],-u[1],u[2]); F_.f[:]=(f[0],-f[1],f[2]); F_.out,F_.dep=m_.ctypes.data,md.ctypes.data; F_.clip,F_.my=1,s.mirror; F_.aok=0.; F_.half=1; _W.render(CT.byref(F_)); s.lights_(m_,md,e,t,w2,h2,True); m_=np.ascontiguousarray(m_); F_.W,F_.H=W,H; F_.k,F_.cx,F_.cy=k,W/2,H/2; F_.e[:]=e.at; F_.r[:],F_.u[:],F_.f[:]=r,u,f; F_.out,F_.dep=out.ctypes.data,dep.ctypes.data; F_.clip=0; F_.half=s.fine if fast<32 and not DRAFT else 1; F_.aok=s.ao[1]; F_.mi=m_.ctypes.data; F_.mw,F_.mh=w2,h2
        _W.render(CT.byref(F_)); s.lights_(out,dep,e,t,W,H)
        if any(l.beam>0 for l in LL):
            ns,far,smoke,sc=s.air; w4,h4=W//4,H//4; b=np.empty((h4,w4,3),np.float32); _W.beams(CT.byref(F_),dep.ctypes.data,W,w4,h4,ns,far,smoke,sc,b.ctypes.data); b=cv2.GaussianBlur(b,(0,0),1.6); out+=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)
        s.dep=dep; s.last=(e,W,H)
        if e.blur>0:
            w2,h2=W//2,H//2; im=np.ascontiguousarray(cv2.resize(out,(w2,h2),interpolation=cv2.INTER_AREA)); z=np.ascontiguousarray(cv2.resize(dep,(w2,h2),interpolation=cv2.INTER_NEAREST)); zf=e.focus; c=np.ascontiguousarray(np.minimum(e.blur*(k/2)*np.abs(z-zf)/(np.maximum(z,.02)*zf),.026*h2 if h2<w2 else .026*w2*1.35).astype(np.float32)); rm=float(c.max())
            if rm>.7: o2=np.empty_like(im); _W.dof(im.ctypes.data,c.ctypes.data,z.ctypes.data,w2,h2,rm,44,o2.ctypes.data); cc=cv2.dilate(cv2.GaussianBlur(c,(0,0),1.2),np.ones((3,3),np.uint8)); a=np.clip((cc-.45)/.8,0,1); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; out=out*(1-a)+cv2.resize(o2,(W,H),interpolation=cv2.INTER_LINEAR)*a
        if fast>1.2:
            e2=s.eye(t+1/s.film.fps); r2,u2,f2=e2.axes(); G_=_Frame(); CT.memmove(CT.byref(G_),CT.byref(F_),CT.sizeof(_Frame)); G_.e[:]=e2.at; G_.r[:],G_.u[:],G_.f[:]=r2,u2,f2; G_.k=H/2/math.tan(math.radians(e2.fov/2)); o3=np.empty_like(out); out=np.ascontiguousarray(out,np.float32); _W.smear(out.ctypes.data,dep.ctypes.data,W,H,CT.byref(F_),CT.byref(G_),.62,22,o3.ctypes.data)
            rd=s.rides(t) if s.rides else None      # what the camera rides along with (a lift, a car) stays sharp: rides(t) -> two corners of its box, or None
            if rd is not None:
                (x0,y0,z0),(x1,y1,z1)=rd; q,z=s.proj(e,[(x,y,v) for x in (x0,x1) for y in (y0,y1) for v in (z0,z1)],W,H); m=np.zeros((H,W),np.float32); a,b=np.clip(q.min(0),0,(W,H)).astype(int),np.clip(q.max(0),0,(W,H)).astype(int); m[a[1]:b[1],a[0]:b[0]]=1; P_=e.at+f*0; m*=(dep<z.max()-.02); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),np.uint8)),(0,0),2.)[...,None]; o3=o3*(1-m)+out*m
            out=o3
        lk=s.look; q=cv2.resize(np.minimum(out,7.),(W//4,H//4),interpolation=cv2.INTER_AREA); hh=np.maximum(q-.80,0)+q*lk.get('haze',.07); z=W/1080. if W<H else W/1920.; g=sum(cv2.GaussianBlur(hh,(0,0),a*z)*b for a,b in ((2.4,.5),(9,.32),(30,.24))); g=np.ascontiguousarray(g.astype(np.float32)); o8=np.empty((H,W,3),np.uint8); out=np.ascontiguousarray(out,np.float32); _W.finish(out.ctypes.data,W,H,g.ctypes.data,W//4,H//4,lk.get('bloom',.10)*6.,lk.get('vig',.30),lk.get('exp',1.)*(lk['fade'](t) if 'fade' in lk else 1.),lk.get('con',1.),o8.ctypes.data); im=o8 if (W,H)==(s.W,s.H) else cv2.resize(o8,(s.W,s.H),interpolation=cv2.INTER_AREA if W>s.W else cv2.INTER_CUBIC); im=cv2.addWeighted(im,1.12,cv2.GaussianBlur(im,(0,0),.9),-.12,0); return s.over(im,e,t) if s.over else im
    def lights_(s,out,dep,e,t,W,H,mir=False):
        """light drawings and points"""
        def pj(P_):
            P_=np.array(P_,float)
            if mir: P_[:,1]=2*s.mirror-P_[:,1]
            return s.proj(e,P_,W,H)
        kpx=H/2/math.tan(math.radians(e.fov/2))
        for q in s.lines:
            p=q['p'](t) if callable(q['p']) else q['p']
            if p is None: continue
            al=q['k'](t) if callable(q['k']) else q['k']
            for a in (p if isinstance(p,list) else [p]):
                a=np.asarray(a,float)
                if len(a)<2 or al<=0: continue
                xy,z=pj(a[:,:3]); n=len(a); wd=q['w']*kpx/np.maximum(z,.05); k_=np.ones(n)*al
                if a.shape[1]>3: k_=k_*a[:,3]
                if q['taper']: u=np.linspace(0,1,n); wd=wd*q['taper'](u)
                thin=np.clip(wd/.55,0,1); wd=np.maximum(wd,.55); S_=np.zeros((n-1,12),np.float32); S_[:,0:2]=xy[:-1]; S_[:,2]=z[:-1]; S_[:,3:5]=xy[1:]; S_[:,5]=z[1:]; S_[:,6]=wd[:-1]; S_[:,7]=wd[1:]; S_[:,8:11]=q['col']; S_[:,11]=k_[:-1]*thin[:-1]; ok=(z[:-1]>.05)&(z[1:]>.05)&np.isfinite(S_).all(1); S_=np.ascontiguousarray(S_[ok])
                if len(S_): _W.glow1(out.ctypes.data,dep.ctypes.data,W,H,S_.ctypes.data,len(S_)) if q.get('one') else _W.glow(out.ctypes.data,dep.ctypes.data,W,H,S_.ctypes.data,len(S_),1 if q['soft'] else 0)
        for q in s.points:
            p=q['p'](t) if callable(q['p']) else q['p']
            if p is None or not len(p): continue
            p=np.asarray(p,float); al=q['k'](t) if callable(q['k']) else q['k']; xy,z=pj(p[:,:3]); ok=z>.06; xy,z,pp=xy[ok],z[ok],p[ok]; r=np.asarray(q['r'](t) if callable(q['r']) else q['r'])*kpx/z; co=e.blur*kpx*np.abs(z-e.focus)/(z*e.focus) if e.blur>0 else 0; co=np.minimum(co,.05*H); R=np.sqrt(r*r+co*co); k_=al*np.clip((r/np.maximum(R,1e-6))**2,0,1)*np.clip(r/.5,.15,1); S_=np.zeros((len(z),8),np.float32); S_[:,:2]=xy; S_[:,2]=z; S_[:,3]=np.maximum(R,.5); S_[:,4:7]=q['col']; S_[:,7]=np.maximum(k_,al*.012)*(pp[:,3] if pp.shape[1]>3 else 1.); S_=np.ascontiguousarray(S_)
            if len(S_): _W.dots(out.ctypes.data,dep.ctypes.data,W,H,S_.ctypes.data,len(S_),1 if q['over'] else 0)
class Group:
    """things that move together: g.set(at,rot,sc); g.on; g.move=f(t)"""
    def __init__(s,L): s.L=list(L); s.move=None; s._on=True; s.at,s.rot,s.sc=(0,0,0),(0,0,0),1.
    def set(s,at=None,rot=None,sc=None):
        s.at,s.rot,s.sc=at if at is not None else s.at,rot if rot is not None else s.rot,sc if sc is not None else s.sc
        for i in s.L: i.at,i.rot,i.sc=s.at,s.rot,s.sc
        return s
    def mat(s): return s.L[0].mat()
    on=property(lambda s:s._on,lambda s,v:(setattr(s,'_on',v),[setattr(i,'on',v) for i in s.L]))
    def tick(s,t):
        q=s.move(t); s.on=q is not None
        if q is not None: s.set(*q)
def shiny(S,*a,**k): return S.relief(*a,**k)
def smoke():
    """does the renderer work here"""
    class F: W,H,fps=96,96,30
    S=World(F); S.add(ballm(.5),Skin('#C04030'),at=(0,.5,0)); S.add(floor(4,4),Skin('#888888')); S.sun((-.5,-1,-.5)); S.path=Trip(Eye((0,1,3),(0,.5,0))); a=S.picture(0.); assert a.std()>5
