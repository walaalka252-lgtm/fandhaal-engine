"""Crisp bodies in designed light (the look of the first praised films): clean shapes, exact fine lines, lit windows, wires, a glow, a real sea that mirrors them.
Two ways to dress a body: solid(…) = matter in light, etch(…) = only lines of light that become thick where light falls (an engraving made of light).
L=Lume(W,H); L.add(mesh,skin,at,rot,sc); L.wire(points,w,px,colour); L.sun(dir,colour,k); L.lamp(at,colour,k,reach); pic,depth=L.draw(Eye(...),ss=2)  -> linear light b,g,r,a (premultiplied)
lin('#rrggbb') = the light that becomes exactly this colour after screen(). units: metres, x right, y up."""
import ctypes as CT
from .world import *
from .world import _octdirs
_L=CT.CDLL(os.path.join(HERE,'lumec.so')); _f,_i,_p=CT.c_float,CT.c_int,CT.c_void_p
class _Body(CT.Structure): _fields_=[(k,_p) for k in 'PNUOI']+[('nv',_i),('nt',_i),('mat',_i),('on',_i),('M',_f*12),('tint',_f*3),('ph',_f)]
class _Mat(CT.Structure): _fields_=[('alb',_f*3),('emit',_f*3)]+[(k,_f) for k in ('spec','gloss','rimk','rimp','trans','amb')]+[('mode',_i),('two',_i),('q',_f*12),('qw',_f*2),('qk',_f*2),('qc',_f*6)]+[(k,_f) for k in ('w0','w1','minpx','maxpx')]+[('ld',_f*3),('lm',_f*3),('lc',_f*3),('fill',_f*3)]+[(k,_f) for k in ('fa','gain','gam','edge')]+[('cell',_i),('cs',_f*2),('cf',_f*4),('con',_f),('wc',_f*3),('seed',_f)]
class _Light(CT.Structure): _fields_=[('kind',_i),('p',_f*3),('col',_f*3),('reach',_f),('wrap',_f)]
class _Wire(CT.Structure): _fields_=[('a',_f*3),('b',_f*3),('w',_f),('px',_f),('col',_f*3),('al',_f)]
class _Scene(CT.Structure): _fields_=[('W',_i),('H',_i),('ss',_i),('e',_f*3),('r',_f*3),('u',_f*3),('f',_f*3)]+[(k,_f) for k in ('k','cx','cy','nr')]+[('B',_p),('nb',_i),('M',_p),('L',_p),('nl',_i),('Z',_p),('nz',_i),('sky',_f*3),('gnd',_f*3),('rimc',_f*3),('rimd',_f*3),('fogk',_f),('fogc',_f*3),('fog0',_f),('y0',_i),('y1',_i),('out',_p),('dep',_p),('clip',_i)]
_L.lume.argtypes=[_p]; _L.lume.restype=None; _L.openness.argtypes=[_p,_p,_i,_p,_i,_p,_i,_i,_f,_p]; _L.openness.restype=None; _L.spots.argtypes=[_p,_i,_i,_i,_p,_i,_f]; _L.spots.restype=None; _L.seen.argtypes=[_p,_i,_i,_p,_i,_i,_f,_p]; _L.seen.restype=None; _L.film_.argtypes=[_p,_p,CT.c_size_t,_i,_f,_p,_i]; _L.film_.restype=None
def _inv(y): y=np.clip(np.asarray(y,float),0,.985); a=2.51-2.43*y; b=.03-.59*y; return (-b+np.sqrt(b*b+4*a*.14*y))/(2*a)
@functools.lru_cache(4096)
def _lin(h): c=np.array(rgb255(h))/255.; return tuple(_inv(np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))[::-1])
def lin(h,k=1.): return np.array(_lin(h))*k          # '#rrggbb' -> light b,g,r that the film curve turns into this colour
def pure(h,k=1.): c=np.array(rgb255(h))/255.; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)[::-1]*k      # plain linear colour (matter)
_c3=lambda v:(_f*3)(*[float(q) for q in v])
def _col(c,f=pure): return f(c) if isinstance(c,str) else np.asarray(c,float)
def solid(col='#808080',spec=0.,gloss=40.,rim=.0,rimp=3.,through=0.,emit=None,amb=1.,lines=(),cells=None):
    """lines=[((x,y,z,u,v,offset),width share,strength,colour)…] up to two sets of fine lines; cells=dict(size=(u,v),window=(u0,u1,v0,v1),lit=.7,light=lin('#…'),seed=1) windows"""
    m=_Mat(); m.alb=_c3(_col(col)); m.emit=_c3((0,0,0) if emit is None else emit); m.spec,m.gloss,m.rimk,m.rimp,m.trans,m.amb=spec,gloss,rim,rimp,through,amb; m.mode=0; q=[0.]*12
    for i,l in enumerate(lines[:2]): q[6*i:6*i+6]=[float(v) for v in l[0]]; m.qw[i],m.qk[i]=l[1],l[2]; m.qc[3*i:3*i+3]=[float(v) for v in _col(l[3])]
    m.q=(_f*12)(*q)
    if cells: m.cell=1; m.cs=(_f*2)(*cells['size']); m.cf=(_f*4)(*cells.get('window',(.25,.75,.25,.75))); m.con=cells.get('lit',.7); m.wc=_c3(cells['light']); m.seed=cells.get('seed',1)
    return m
def etch(q,dark,mid,light,width=(.10,.62),px=(.7,30.),between=None,cover=.92,gain=1.,gam=.8,rim=.25,rimp=2.6,edge=.0,spec=0.,gloss=30.,through=0.,amb=1.,col='#FFFFFF',emit=None):
    """only lines. q=(x,y,z,u,v,offset): how the lines run; dark/mid/light = their light (use lin()); width = share covered in the dark and in the light"""
    m=_Mat(); m.alb=_c3(_col(col)); m.emit=_c3((0,0,0) if emit is None else emit); m.spec,m.gloss,m.rimk,m.rimp,m.trans,m.amb=spec,gloss,rim,rimp,through,amb; m.mode=1; m.q=(_f*12)(*[float(v) for v in q],*[0.]*6); m.w0,m.w1=width; m.minpx,m.maxpx=px; m.ld,m.lm,m.lc=_c3(dark),_c3(mid),_c3(light); m.fill=_c3((0,0,0) if between is None else between); m.fa=cover; m.gain,m.gam,m.edge=gain,gam,edge; return m
_FLIP=np.diag([1.,-1.,1.])
class Lume:
    def __init__(s,W,H): s.W,s.H=W,H; s.B=[]; s.M=[]; s.L=[]; s.Z=[]; s.sky,s.gnd=pure('#223040'),pure('#0A0E12'); s.rimc,s.rimd=pure('#9FD8FF'),V(0,.4,-1); s.fog=(0.,V(0,0,0),0.); s.keep=[]
    def add(s,mesh,skin,at=(0,0,0),rot=(0,0,0),sc=1.,tint=(1,1,1),ph=0.,open_=None):
        if not any(q is skin for q in s.M): s.M.append(skin)
        b=dict(m=mesh,k=[i for i,q in enumerate(s.M) if q is skin][0],M=place_(at,rot,sc),tint=tint,ph=ph,on=True,O=open_ if open_ is not None else getattr(mesh,'O',None)); s.B.append(b); return b
    def wire(s,pts,w=.03,px=1.,col=(1,1,1),al=1.,M=None):
        p=np.asarray(pts,float); p=p if M is None else p@M[:3,:3].T+M[:3,3]; c=_col(col)
        for a,b in zip(p[:-1],p[1:]): s.Z.append((a,b,w,px,c,al))
    def sun(s,d,col='#FFFFFF',k=1.,wrap=0.): s.L.append((0,unit(d),_col(col)*k,1.,wrap)); return len(s.L)-1
    def lamp(s,at,col='#FFB45E',k=1.,reach=3.,wrap=.15): s.L.append((1,V(*at),_col(col)*k,reach,wrap)); return len(s.L)-1
    def draw(s,eye,ss=2,mirror=False,y=None,depth=True,cx=None,cy=None,water=False):
        """mirror=True: the world upside down below y=0, for the water; water=True: what lies under y=0 is not seen"""
        W,H=s.W,s.H; y0,y1=y or (0,H); r,u,f=eye.axes(); S=_Scene(); S.W,S.H,S.ss=W,H,ss; S.e,S.r,S.u,S.f=_c3(eye.at),_c3(r),_c3(u),_c3(f); S.k=H/2/math.tan(math.radians(eye.fov/2)); S.cx,S.cy=W/2 if cx is None else cx,H/2 if cy is None else cy; S.nr=.05; S.clip=(2 if mirror else 1) if water else 0
        B=(_Body*max(1,len(s.B)))()
        for q,b in zip(B,s.B):
            m=b['m']; q.P,q.N,q.U,q.I=m.P.ctypes.data,m.N.ctypes.data,m.T.ctypes.data,m.I.ctypes.data; q.O=b['O'].ctypes.data if b['O'] is not None else None; q.nv,q.nt,q.mat,q.on=len(m.P),len(m.I),b['k'],int(b['on']); M=b['M'][:3]; M=_FLIP@M if mirror else M; q.M=(_f*12)(*M.astype(float).ravel()); q.tint=_c3(b['tint']); q.ph=b['ph']
        Mt=(_Mat*max(1,len(s.M)))(*s.M); Ls=(_Light*max(1,len(s.L)))()
        for q,l in zip(Ls,s.L): p=l[1]*(1,-1,1) if mirror else l[1]; q.kind,q.p,q.col,q.reach,q.wrap=l[0],_c3(p),_c3(l[2]),l[3],l[4]
        Z=np.zeros((max(1,len(s.Z)),12),np.float32)
        for i,(a,b,w,px,c,al) in enumerate(s.Z): Z[i]=[*(a*(1,-1,1) if mirror else a),*(b*(1,-1,1) if mirror else b),w,px,*c,al]
        S.B,S.nb,S.M,S.L,S.nl,S.Z,S.nz=CT.addressof(B),len(s.B),CT.addressof(Mt),CT.addressof(Ls),len(s.L),Z.ctypes.data,len(s.Z); a,b=(s.gnd,s.sky) if mirror else (s.sky,s.gnd); S.sky,S.gnd,S.rimc,S.rimd=_c3(a),_c3(b),_c3(s.rimc),_c3(unit(s.rimd)*((1,-1,1) if mirror else 1)); S.fogk,S.fogc,S.fog0=s.fog[0],_c3(s.fog[1]),s.fog[2]; S.y0,S.y1=y0,y1
        o=np.zeros((y1-y0,W,4),np.float32); d=np.full((y1-y0,W),1e9,np.float32) if depth else None; S.out=o.ctypes.data; S.dep=d.ctypes.data if depth else None; _L.lume(CT.byref(S)); return o,d
    def to(s,eye,p,mirror=False,cx=None,cy=None):
        """points of the space -> x,y in the picture and how far"""
        p=np.atleast_2d(np.asarray(p,float))*((1,-1,1) if mirror else 1); r,u,f=eye.axes(); q=p-eye.at; z=q@f; k=s.H/2/math.tan(math.radians(eye.fov/2))/np.maximum(z,1e-6); return np.stack([(s.W/2 if cx is None else cx)+q@r*k,(s.H/2 if cy is None else cy)-q@u*k,z],1)
def horizon(eye,H): f=unit(eye.to-eye.at); return H/2+f[1]/math.hypot(f[0],f[2])*H/2/math.tan(math.radians(eye.fov/2))*(1 if True else 0)
def openness(parts,nd=90,res=640,bias=None,up=.15,dirs=None):
    """parts=[mesh…] that stand together: how much of the sky each vertex sees -> stored as mesh.O (soft dark in the corners)"""
    P_=np.ascontiguousarray(np.vstack([m.P for m in parts]),np.float32); N_=np.ascontiguousarray(np.vstack([m.N for m in parts]),np.float32); o=np.cumsum([0]+[len(m.P) for m in parts]); I_=np.ascontiguousarray(np.vstack([m.I+k for m,k in zip(parts,o)]),np.int32)
    i=np.arange(nd)+.5; y=1-2*i/nd; y=y*.5+.5 if up is None else y*(1-up)+up; a=i*2.399963; r=np.sqrt(np.clip(1-y*y,0,1)); D=np.ascontiguousarray(np.stack([r*np.cos(a),y,r*np.sin(a)],1),np.float32); size=float(np.linalg.norm(P_.max(0)-P_.min(0))); O=np.zeros(len(P_),np.float32); _L.openness(P_.ctypes.data,N_.ctypes.data,len(P_),I_.ctypes.data,len(I_),D.ctypes.data,nd,res,float(bias or size*.006),O.ctypes.data)
    for m,a,b in zip(parts,o,o[1:]): m.O=np.ascontiguousarray(np.clip(O[a:b]*1.15,.04,1),np.float32)
    return parts
def spots(im,q,halo=.0):
    """round lights added to a float picture: rows x,y,radius,b,g,r"""
    q=np.ascontiguousarray(q,np.float32); im=np.ascontiguousarray(im,np.float32); len(q) and _L.spots(im.ctypes.data,im.shape[1],im.shape[0],im.shape[2],q.ctypes.data,len(q),float(halo)); return im
def seen(dep,q,r=2,bias=.4): q=np.ascontiguousarray(q,np.float32); o=np.zeros(len(q),np.float32); len(q) and _L.seen(dep.ctypes.data,dep.shape[1],dep.shape[0],q.ctypes.data,len(q),r,float(bias),o.ctypes.data); return o
_DI=(np.random.RandomState(8).rand(65537)*1.3-.65).astype(np.float32)
def screen(a,ex=1.):
    """light -> picture (8 bit b,g,r)"""
    a=np.ascontiguousarray(a,np.float32); o=np.empty(a.shape[:2]+(3,),np.uint8); _L.film_(a.ctypes.data,o.ctypes.data,a.shape[0]*a.shape[1],a.shape[2],float(ex),_DI.ctypes.data,len(_DI)); return o
def light_of(im): return _inv(s2l(im[...,:3].astype(np.float32)/255.)).astype(np.float32)          # picture -> light
def over(bg,fg):
    """bg b,g,r light <- fg premultiplied b,g,r,a"""
    a=1-fg[...,3:4]; bg*=a; bg+=fg[...,:3]; return bg
def bloom(a,near=.10,wide=.10,far=.06,at=.9,sig=(3.,12.,40.)):
    """bright light spreads: what is brighter than `at`, plus a little of everything"""
    H,W=a.shape[:2]; q=cv2.resize(a[...,:3],(W//4,H//4),interpolation=cv2.INTER_AREA); m=q.max(-1,keepdims=True); q=q*np.clip((m-at)/np.maximum(m,1e-6),0,1); g=cv2.GaussianBlur(q,(0,0),sig[0])*near; r=cv2.resize(q,(W//16,H//16),interpolation=cv2.INTER_AREA); g+=cv2.resize(cv2.GaussianBlur(r,(0,0),sig[1]/4)*wide+cv2.GaussianBlur(r,(0,0),sig[2]/4)*far,(W//4,H//4),interpolation=cv2.INTER_CUBIC); a[...,:3]+=cv2.resize(np.maximum(g,0),(W,H),interpolation=cv2.INTER_LINEAR); return a
