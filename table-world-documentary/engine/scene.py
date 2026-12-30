# scene.py - materials, geometry, lights and the call into the C++ renderer (Y up, metres or table units)
import ctypes as C, numpy as np, os, cv2, paths
L=paths.lib('rast')
matT=np.dtype([('alb','f4',3),('rough','f4'),('f0','f4'),('em','f4',3),('type','i4'),('ntex','i4'),('p','f4',4)])
lightT=np.dtype([('type','i4'),('pos','f4',3),('dir','f4',3),('col','f4',3),('cosIn','f4'),('cosOut','f4'),('radius','f4'),('ortho','f4'),('vol','f4'),('res','i4'),('shadow','i4'),('bias','f4'),('reach2','f4')])
puffT=np.dtype([('pos','f4',3),('r','f4'),('dens','f4'),('seed','f4'),('col','f4',3),('sh','f4')])
sprT=np.dtype([('pos','f4',3),('col','f4',3),('size','f4'),('pad','f4')])
f3=C.c_float*3; f4=C.c_float*4; P=C.POINTER; vp=C.c_void_p
class Params(C.Structure):
    _fields_=[('W',C.c_int),('H',C.c_int),('N',C.c_int),('T',C.c_int),('nv',C.c_int),('nvS',C.c_int),('nt',C.c_int),('ntS',C.c_int),
    ('pos',vp),('pos2',vp),('nrm',vp),('uv',vp),('tri',vp),('tmat',vp),('nm',C.c_int),('mats',vp),('nl',C.c_int),('lights',vp),('ntex',C.c_int),('tex',vp),('texwh',vp),
    ('cam',f3),('right',f3),('up',f3),('fwd',f3),('cam2',f3),('right2',f3),('up2',f3),('fwd2',f3),('tanY',C.c_float),('lens',C.c_float),('focus',C.c_float),
    ('skyTop',f3),('skyHor',f3),('skyGnd',f3),('skyCenter',f3),('skyHalf',C.c_float),('skyRes',C.c_int),('skyBias',C.c_float),
    ('fogCol',f3),('fogTop',f3),('fogDen',C.c_float),('fogK',C.c_float),('fogY0',C.c_float),('fogMax',C.c_float),
    ('volDen',C.c_float),('volK',C.c_float),('volY0',C.c_float),('volSteps',C.c_int),('volSamples',C.c_int),('ns',C.c_int),('spr',vp),
    ('time',C.c_float),('wave',C.c_float),('waveScale',C.c_float),('KL',C.c_int),('cacheKey',C.c_int),('wake',f4),('volTint',f3),('cloud',C.c_float),('cloudScale',C.c_float),('sunGlow',C.c_float),('sunPow',C.c_float),('sunDir',f3),('skyDirn',C.c_float),('fgDist',C.c_float),('fg',vp),('sunTint',f3),('volG',C.c_float),('volMax',C.c_float),('shipR',C.c_float),('shipX',C.c_float),('shipZ',C.c_float)]
assert L.sizes(0)==matT.itemsize and L.sizes(1)==lightT.itemsize and L.sizes(2)==sprT.itemsize and L.sizes(3)==C.sizeof(Params), (L.sizes(0),matT.itemsize,L.sizes(1),lightT.itemsize,L.sizes(3),C.sizeof(Params))
def srgb(h):
    c=np.array([(h>>16)&255,(h>>8)&255,h&255])/255.; return tuple(np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4))
class Mats:
    def __init__(s): s.a=[]; s.n={}
    def add(s,name,alb,rough=.7,f0=.04,em=(0,0,0),type=0,ntex=-1,p=(0,0,0,0)):
        if isinstance(alb,int): alb=srgb(alb)
        s.n[name]=len(s.a); s.a.append((alb,rough,f0,em,type,ntex,p)); return s.n[name]
    def arr(s): return np.array(s.a,dtype=matT)
    def __getitem__(s,k): return s.n[k]
class Geo:
    def __init__(s,m): s.m=m; s.v=[];s.n=[];s.u=[];s.t=[];s.k=[];s.c=0
    def raw(s,v,t,mat,n=None,uv=None):
        v=np.asarray(v,np.float32); t=np.asarray(t,np.int32)
        if n is None:
            v=v[t].reshape(-1,3); fn=np.cross(v[1::3]-v[0::3],v[2::3]-v[0::3]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
            n=np.repeat(fn,3,0); uv=None if uv is None else np.asarray(uv,np.float32)[t].reshape(-1,2); t=np.arange(len(v),dtype=np.int32).reshape(-1,3)
        uv=np.zeros((len(v),2),np.float32) if uv is None else np.asarray(uv,np.float32)
        s.v.append(v);s.n.append(np.asarray(n,np.float32));s.u.append(uv);s.t.append(t+s.c)
        s.k.append(np.full(len(t),s.m[mat] if isinstance(mat,str) else mat,np.int32) if not isinstance(mat,np.ndarray) else mat.astype(np.int32)); s.c+=len(v)
    def xf(s,v,pos=(0,0,0),rot=None):
        v=np.asarray(v,float)
        if rot is not None: v=v@np.asarray(rot).T
        return v+np.asarray(pos)
    def box(s,w,h,d,mat,x=0,y=0,z=0,rot=None,uv=False):
        a=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*np.array([w,h,d])/2
        q=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[3,7,6,2],[0,4,7,3],[1,2,6,5]]; t=[[f[0],f[1],f[2]] for f in q]+[[f[0],f[2],f[3]] for f in q]
        s.raw(s.xf(a,(x,y,z),rot),t,mat)
    def quad(s,a,b,c,d,mat,uv=True):
        s.raw([a,b,c,d],[[0,1,2],[0,2,3]],mat,uv=[[0,0],[1,0],[1,1],[0,1]])
    def lathe(s,prof,mat,pos=(0,0,0),seg=24,rot=None,sx=1,sz=1,smooth=True,cap=True):
        prof=np.asarray(prof,float); a=np.linspace(0,2*np.pi,seg,endpoint=False); ca,sa=np.cos(a),np.sin(a)
        v=np.stack([np.outer(prof[:,0],ca)*sx,np.repeat(prof[:,1:2],seg,1),np.outer(prof[:,0],sa)*sz],-1).reshape(-1,3)
        t=[]
        for i in range(len(prof)-1):
            for j in range(seg):
                k=(j+1)%seg; A,B,Cc,D=i*seg+j,i*seg+k,(i+1)*seg+k,(i+1)*seg+j; t+=[[A,D,Cc],[A,Cc,B]]
        v=s.xf(v,pos,rot)
        if smooth: s.raw(v,t,mat,n=vnorm(v,np.array(t)))
        else: s.raw(v,t,mat)
        if cap:
            for i,f in ((0,0),(len(prof)-1,1)):
                if prof[i,0]>1e-6:
                    ring=v[i*seg:(i+1)*seg]; c=ring.mean(0); s.raw(np.vstack([ring,c]),[[j,(j+1)%seg,seg] for j in range(seg)],mat)
    def cyl(s,r0,r1,h,mat,x=0,y=0,z=0,seg=20,rot=None,sx=1,sz=1): s.lathe([[r1,-h/2],[r0,h/2]],mat,(x,y,z),seg,rot,sx,sz)
    def tube(s,pts,r,mat,seg=6):
        p=np.asarray(pts,float); n=len(p); T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
        up=np.array([0,1,0.]) if abs(T[0,1])<.9 else np.array([1,0,0.]); r=np.broadcast_to(np.asarray(r,float),(n,)); rings=[]
        for i in range(n):
            a=np.cross(T[i],up); a/=np.linalg.norm(a)+1e-9; b=np.cross(a,T[i]); up=b; th=np.linspace(0,2*np.pi,seg,endpoint=False); rings.append(p[i]+r[i]*(np.outer(np.cos(th),a)+np.outer(np.sin(th),b)))
        v=np.concatenate(rings); t=[]
        for i in range(n-1):
            for j in range(seg):
                k=(j+1)%seg; A,B,Cc,D=i*seg+j,i*seg+k,(i+1)*seg+k,(i+1)*seg+j; t+=[[A,B,Cc],[A,Cc,D]]
        s.raw(v,t,mat,n=vnorm(v,np.array(t)))
    def grid(s,X,mat,smooth=True,closed=False,uv=None):
        X=np.asarray(X,float); a,b=X.shape[:2]; t=[]; I=np.arange(a*b).reshape(a,b)
        jb=np.arange(b) if closed else np.arange(b-1); q=np.stack([I[:-1][:,jb],I[:-1][:,(jb+1)%b],I[1:][:,(jb+1)%b],I[1:][:,jb]],-1).reshape(-1,4)
        t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); v=X.reshape(-1,3); s.raw(v,t,mat,n=vnorm(v,t) if smooth else None,uv=uv)
    def pack(s): return [np.concatenate(x) if len(x) else None for x in (s.v,s.n,s.u,s.t,s.k)]
def vnorm(v,t):
    v=np.asarray(v,float); fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); n=np.zeros_like(v)
    for i in range(3): np.add.at(n,t[:,i],fn)
    return (n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)).astype(np.float32)
def rotY(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rotX(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rotZ(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def light(type=0,pos=(0,0,0),dir=(0,-1,0),col=(1,1,1),inn=30,out=45,radius=.1,ortho=10,vol=0,res=768,shadow=1,bias=.03):
    return (type,pos,dir,col,np.cos(np.radians(inn)),np.cos(np.radians(out)),radius,ortho,vol,res,shadow,bias,max(col)*.12/.0011)
def suns(d,col,c,near=10.,far=110.,radius=.03,nres=2048,fres=2048,vol=1.,bias=.010,fbias=.09):
    """one sun, two shadow maps: a fine one round c, a wide one (also used for the shafts in the haze)"""
    d=tuple(-np.asarray(d,float)); a=list(light(1,tuple(c),d,tuple(col),ortho=near,res=nres,radius=radius,bias=bias)); b=list(light(1,tuple(c),d,tuple(col),ortho=far,res=fres,radius=radius,bias=fbias,vol=vol)); a[5]=7.; b[5]=8.; return [tuple(a),tuple(b)]
UP=[np.array([0,1,0.])]   # which way is up in the picture (the table film changes it)
def basis(p,t):
    p,t=np.array(p,float),np.array(t,float); f=t-p; f/=np.linalg.norm(f); r=np.cross(f,UP[0]); r/=np.linalg.norm(r); return p,r,np.cross(r,f),f
class Tex:
    def __init__(s): s.t=[]
    def pic(s,im): s.t.append(np.ascontiguousarray(np.asarray(im,np.uint8)[...,:3])); return len(s.t)-1
    def add(s,path,size=1024):
        from PIL import Image
        im=Image.open(path).convert('RGB'); im=im.resize((size,size),Image.LANCZOS) if im.size[0]>size else im
        s.t.append(np.ascontiguousarray(np.array(im,np.uint8))); return len(s.t)-1
def render(stat,dyn,mats,lights,cam,cam2=None,dyn2=None,tex=None,spr=(),W=960,H=540,N=32,T=2,fov=35,lens=0,focus=10,sky=((.01,.012,.014),(.008,.010,.011),(.003,.003,.003)),skyC=(0,0,0),skyHalf=20,skyRes=1024,skyBias=.06,
           fog=((.004,.006,.006),(.001,.0015,.0016)),fogDen=0.,fogK=.02,fogY0=0,fogMax=1.,volDen=0,volK=.0,volY0=0,volSteps=6,volN=8,time=0,wave=.12,waveScale=1.,KL=8,key=-1,wake=(0,0,0,0),volTint=(1,1,1),cloud=0,cloudScale=.5,sunGlow=0,sunPow=4,sunDir=(0,1,0),skyDirn=0,puffs=None,fgDist=0,sunTint=(0,0,0),volG=.62,volMax=140.,shipR=0.,shipX=0.,shipZ=0.):
    p=Params(); keep=[]
    parts=[x for x in (stat,dyn) if x is not None]
    off=0; tr=[]
    for q in parts: tr.append(q[3]+off); off+=len(q[0])
    pos=np.ascontiguousarray(np.concatenate([q[0] for q in parts]),np.float32); nrm=np.ascontiguousarray(np.concatenate([q[1] for q in parts]),np.float32); uv=np.ascontiguousarray(np.concatenate([q[2] for q in parts]),np.float32)
    tri=np.ascontiguousarray(np.concatenate(tr),np.int32); tm=np.ascontiguousarray(np.concatenate([q[4] for q in parts]),np.int32)
    pos2=pos if dyn2 is None else np.ascontiguousarray(np.concatenate(([stat[0]] if stat is not None else [])+[dyn2]),np.float32)
    ma=mats.arr(); la=np.array(list(lights),dtype=lightT); sa=np.array([(a,b,c,0) for a,b,c in spr],dtype=sprT)
    p.W,p.H,p.N,p.T=W,H,N,T; p.nv=len(pos); p.nvS=len(stat[0]) if stat is not None else 0; p.nt=len(tri); p.ntS=len(stat[3]) if stat is not None else 0
    pt=lambda a:a.ctypes.data
    p.pos,p.pos2,p.nrm,p.uv,p.tri,p.tmat,p.mats,p.lights=pt(pos),pt(pos2),pt(nrm),pt(uv),pt(tri),pt(tm),pt(ma),pt(la); p.nm,p.nl=len(ma),len(la)
    if tex and tex.t:
        tp=(C.c_void_p*len(tex.t))(*[pt(t) for t in tex.t]); wh=np.array([[t.shape[1],t.shape[0]] for t in tex.t],np.int32); p.ntex=len(tex.t); p.tex=C.cast(tp,vp); p.texwh=pt(wh); keep+=[tp,wh]
    c2=cam2 or cam
    for nme,(q,r,u,f) in (('',basis(*cam)),('2',basis(*c2))):
        for a,b in zip(('cam','right','up','fwd'),(q,r,u,f)): setattr(p,a+nme,f3(*b))
    p.tanY=np.tan(np.radians(fov)/2); p.lens=lens; p.focus=focus
    p.skyTop,p.skyHor,p.skyGnd=[f3(*x) for x in sky]; p.skyCenter=f3(*skyC); p.skyHalf=skyHalf; p.skyRes=skyRes; p.skyBias=skyBias
    p.fogCol,p.fogTop=f3(*fog[0]),f3(*fog[1]); p.fogDen,p.fogK,p.fogY0,p.fogMax=fogDen,fogK,fogY0,fogMax
    p.volDen,p.volK,p.volY0,p.volSteps,p.volSamples=volDen,volK,volY0,volSteps,volN; p.ns=len(sa); p.spr=pt(sa) if len(sa) else None
    p.time,p.wave,p.waveScale,p.KL,p.cacheKey=time,wave,waveScale,KL,key; p.wake=f4(*wake); p.volTint=f3(*volTint); p.cloud,p.cloudScale,p.sunGlow,p.sunPow,p.skyDirn=cloud,cloudScale,sunGlow,sunPow,skyDirn; sd_=np.array(sunDir,float); p.sunDir=f3(*(sd_/np.linalg.norm(sd_))); p.sunTint=f3(*sunTint); p.volG,p.volMax,p.shipR,p.shipX,p.shipZ=volG,volMax,shipR,shipX,shipZ
    out=np.empty((H,W,3),np.float32); dep=np.empty((H,W),np.float32); fg=np.zeros((H,W),np.float32) if fgDist>0 else None; p.fgDist=fgDist; p.fg=fg.ctypes.data if fg is not None else None; L.render(C.byref(p),out.ctypes.data_as(vp),dep.ctypes.data_as(vp))
    if puffs is not None and len(puffs): pf=np.array([tuple(x) for x in puffs],dtype=puffT); L.smoke(C.byref(p),out.ctypes.data_as(vp),dep.ctypes.data_as(vp),pf.ctypes.data_as(vp),len(pf))
    return (out,dep) if fg is None else (out,dep,fg)
