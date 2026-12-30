# light.py - the call into lux.cpp: materials with cloth, porcelain and glass, textures with halvings, light that bounces (made once for every shot and kept in a file)
import ctypes as C, numpy as np, os, cv2, time, hashlib, paths, scene
from scene import lightT, puffT, sprT, basis, f3, f4, vp, Mats, Tex
L=paths.lib('lux')
matT=np.dtype([('alb','f4',3),('rough','f4'),('f0','f4'),('em','f4',3),('type','i4'),('ntex','i4'),('p','f4',4),('atex','i4'),('rtex','i4'),('flags','i4'),('pad','i4'),('su','f4'),('sv','f4'),('bump','f4'),('sheen','f4'),('coat','f4'),('crough','f4'),('trans','f4'),('sss','f4')])
class Params(C.Structure):
    _fields_=[(n,C.c_int) for n in ('W','H','N','T','nv','nvS','nt','ntS')]+[(n,vp) for n in ('pos','pos2','nrm','uv','tri','tmat')]+[('nm',C.c_int),('mats',vp),('nl',C.c_int),('lights',vp),('ntex',C.c_int),('tex',vp),('texwh',vp)]+\
    [(n,f3) for n in ('cam','right','up','fwd','cam2','right2','up2','fwd2')]+[('tanY',C.c_float),('lens',C.c_float),('focus',C.c_float),('skyTop',f3),('skyHor',f3),('skyGnd',f3),('aoC',f3),('aoHalf',C.c_float),('aoRes',C.c_int),('aoBias',C.c_float),('aoFar',C.c_float),
    ('fogCol',f3),('fogTop',f3),('fogDen',C.c_float),('fogK',C.c_float),('fogY0',C.c_float),('fogMax',C.c_float),('volDen',C.c_float),('volK',C.c_float),('volY0',C.c_float),('volSteps',C.c_int),('volSamples',C.c_int),('ns',C.c_int),('spr',vp),
    ('time',C.c_float),('wave',C.c_float),('waveScale',C.c_float),('KL',C.c_int),('cacheKey',C.c_int),('wake',f4),('volTint',f3),('cloud',C.c_float),('cloudScale',C.c_float),('sunGlow',C.c_float),('sunPow',C.c_float),('sunDir',f3),('skyDirn',C.c_float),('fgDist',C.c_float),('fg',vp),('sunTint',f3),('volG',C.c_float),('volMax',C.c_float),('shipR',C.c_float),('shipX',C.c_float),('shipZ',C.c_float),
    ('bake',vp),('refl',C.c_int),('ambK',C.c_float),('glassK',C.c_int),('back',vp),('backW',C.c_int),('backH',C.c_int),('adapt',C.c_float),('shoreTex',C.c_int),('shore',f4),('seaY',C.c_float)]
assert (L.lux_sizes(0),L.lux_sizes(1),L.lux_sizes(3))==(matT.itemsize,lightT.itemsize,C.sizeof(Params)),(L.lux_sizes(0),matT.itemsize,L.lux_sizes(1),lightT.itemsize,L.lux_sizes(3),C.sizeof(Params))
L.lux_bake.restype=vp; L.lux_load.restype=vp; L.lux_free.argtypes=[vp]; L.lux_save.argtypes=[vp,C.c_char_p]; L.lux_load.argtypes=[vp,C.c_char_p]
L.lux_bake.argtypes=[vp,vp,C.c_int,vp,C.c_float,C.c_float,C.c_int,vp,C.c_int,C.c_int,C.c_int]
XK=('atex','rtex','flags','su','sv','bump','sheen','coat','crough','trans','sss')
def matarr(M):   # the old seven values of every material, and what M.x says about cloth, coat, textures ...
    a=np.zeros(len(M.a),matT); a['atex']=a['rtex']=-1; a['su']=a['sv']=a['bump']=1; a['crough']=.1; X=getattr(M,'x',{})
    for i,m in enumerate(M.a):
        q=a[i]; q['alb'],q['rough'],q['f0'],q['em'],q['type'],q['ntex'],q['p']=m[0],m[1],m[2],m[3],m[4],m[5],m[6]; e=X.get(i,{})
        for k,v in e.items(): q[k]=v
        if 'flags' not in e and m[4] not in (9,10,3,21) and m[1]<=.30 and m[2]>=.045: q['flags']=1   # glossy things mirror
    return a
def halvings(t):   # a texture and its halves in one block
    t=np.dstack([t,np.full(t.shape[:2],255,np.uint8)]) if t.shape[2]==3 else t; o=[t.reshape(-1)]; h,w=t.shape[:2]; n=0; q=t
    while min(h,w)>2 and n<11: h,w=max(1,h//2),max(1,w//2); q=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA); o.append(q.reshape(-1)); n+=1
    return np.ascontiguousarray(np.concatenate(o+[np.zeros(16,np.uint8)])),(t.shape[1],t.shape[0],n)
def params(stat,dyn,mats,lights,cam,cam2=None,dyn2=None,tex=None,spr=(),W=960,H=540,N=16,T=1,fov=35,lens=0,focus=10,sky=((.01,.012,.014),(.008,.010,.011),(.003,.003,.003)),ao=((0,0,0),4.,768,.012,1.5),
           fog=((.004,.006,.006),(.001,.0015,.0016)),fogDen=0.,fogK=.02,fogY0=0,fogMax=1.,volDen=0,volK=.0,volY0=0,volSteps=6,volN=8,time=0,wave=.12,waveScale=1.,KL=8,key=-1,wake=(0,0,0,0),volTint=(1,1,1),cloud=0,cloudScale=.5,sunGlow=0,sunPow=4,sunDir=(0,1,0),skyDirn=0,fgDist=0,sunTint=(0,0,0),volG=.62,volMax=140.,shipR=0.,shipX=0.,shipZ=0.,refl=2,ambK=1.,glassK=4,back=None,adapt=.05,shore=None,seaY=0.):
    p=Params(); keep=p.keep=[]; parts=[x for x in (stat,dyn) if x is not None]; off=0; tr=[]
    for q in parts: tr.append(q[3]+off); off+=len(q[0])
    pos=np.ascontiguousarray(np.concatenate([q[0] for q in parts]),np.float32); nrm=np.ascontiguousarray(np.concatenate([q[1] for q in parts]),np.float32); uv=np.ascontiguousarray(np.concatenate([q[2] for q in parts]),np.float32); tri=np.ascontiguousarray(np.concatenate(tr),np.int32); tm=np.ascontiguousarray(np.concatenate([q[4] for q in parts]),np.int32)
    pos2=pos if dyn2 is None else np.ascontiguousarray(np.concatenate(([stat[0]] if stat is not None else [])+[dyn2]),np.float32); ma=matarr(mats); la=np.array(list(lights),dtype=lightT); sa=np.array([(a,b,c,0) for a,b,c in spr],dtype=sprT); keep+=[pos,nrm,uv,tri,tm,pos2,ma,la,sa]
    p.W,p.H,p.N,p.T=W,H,N,T; p.nv=len(pos); p.nvS=len(stat[0]) if stat is not None else 0; p.nt=len(tri); p.ntS=len(stat[3]) if stat is not None else 0; pt=lambda a:a.ctypes.data
    p.pos,p.pos2,p.nrm,p.uv,p.tri,p.tmat,p.mats,p.lights=pt(pos),pt(pos2),pt(nrm),pt(uv),pt(tri),pt(tm),pt(ma),pt(la); p.nm,p.nl=len(ma),len(la)
    if tex and tex.t:
        h=tex.__dict__.setdefault('half',{})
        for i,t in enumerate(tex.t):
            if i not in h or h[i][0] is not t: q=halvings(t); tex.t[i]=np.zeros((*t.shape[:2],0),np.uint8); h[i]=(tex.t[i],*q)   # the picture itself is not needed any more
        tp=(C.c_void_p*len(tex.t))(*[pt(h[i][1]) for i in range(len(tex.t))]); wh=np.array([h[i][2] for i in range(len(tex.t))],np.int32); p.ntex=len(tex.t); p.tex=C.cast(tp,vp); p.texwh=pt(wh); keep+=[tp,wh]
    c2=cam2 or cam
    for nme,(q,r,u,f) in (('',basis(*cam)),('2',basis(*c2))):
        for a,b in zip(('cam','right','up','fwd'),(q,r,u,f)): setattr(p,a+nme,f3(*b))
    p.tanY=np.tan(np.radians(fov)/2); p.lens=lens; p.focus=focus; p.skyTop,p.skyHor,p.skyGnd=[f3(*x) for x in sky]; p.aoC=f3(*ao[0]); p.aoHalf,p.aoRes,p.aoBias,p.aoFar=float(ao[1]),int(ao[2]),float(ao[3]),float(ao[4]) if len(ao)>4 else 1.5
    p.fogCol,p.fogTop=f3(*fog[0]),f3(*fog[1]); p.fogDen,p.fogK,p.fogY0,p.fogMax=fogDen,fogK,fogY0,fogMax; p.volDen,p.volK,p.volY0,p.volSteps,p.volSamples=volDen,volK,volY0,volSteps,volN; p.ns=len(sa); p.spr=pt(sa) if len(sa) else None
    p.time,p.wave,p.waveScale,p.KL,p.cacheKey=time,wave,waveScale,KL,key; p.wake=f4(*wake); p.volTint=f3(*volTint); p.cloud,p.cloudScale,p.sunGlow,p.sunPow,p.skyDirn=cloud,cloudScale,sunGlow,sunPow,skyDirn; sd_=np.array(sunDir,float); p.sunDir=f3(*(sd_/np.linalg.norm(sd_))); p.sunTint=f3(*sunTint); p.volG,p.volMax,p.shipR,p.shipX,p.shipZ=volG,volMax,shipR,shipX,shipZ
    p.refl,p.ambK,p.glassK,p.fgDist,p.adapt=refl,ambK,glassK,fgDist,adapt; p.shoreTex=int(shore[0]) if shore else -1; p.shore=f4(*(shore[1] if shore else (0,0,1,1))); p.seaY=seaY
    if back is not None: b=np.ascontiguousarray(back,np.float32); keep.append(b); p.back=pt(b); p.backW,p.backH=b.shape[1],b.shape[0]
    return p
def bake(stat,mats,lights,cams,box=None,tex=None,sky=None,step=.45,q=.011,cap=260000,M=(40,40,192),probe=420,T=2,talk=False,**kw):
    """the light map and the probes of a shot; box: (x0,y0,z0,x1,y1,z1) where people and moving things are"""
    k={a:kw[a] for a in ('skyDirn','sunDir','sunTint','fog','sunGlow','back') if a in kw}; p=params(stat,None,mats,lights,cams[0],tex=tex,sky=sky,T=T,**k); e=np.ascontiguousarray([c[0] for c in cams],np.float32); b=np.array(box if box is not None else (0,)*6,np.float32); m=np.array(M,np.int32); return L.lux_bake(C.byref(p),e.ctypes.data,len(e),b.ctypes.data,step,q,cap,m.ctypes.data,len(m),probe,int(talk))
def render(stat,dyn,mats,lights,cam,bk=None,puffs=None,fgDist=0,**kw):
    p=params(stat,dyn,mats,lights,cam,fgDist=fgDist,**kw); p.bake=bk; W,H=p.W,p.H; out=np.empty((H,W,3),np.float32); dep=np.empty((H,W),np.float32); fg=np.zeros((H,W),np.float32) if fgDist>0 else None; p.fg=fg.ctypes.data if fg is not None else None; L.lux_render(C.byref(p),out.ctypes.data_as(vp),dep.ctypes.data_as(vp))
    if puffs is not None and len(puffs): pf=np.array([tuple(x) for x in puffs],dtype=puffT); L.smoke(C.byref(p),out.ctypes.data_as(vp),dep.ctypes.data_as(vp),pf.ctypes.data_as(vp),len(pf))
    return (out,dep) if fg is None else (out,dep,fg)
