"""A place with real light. Things lie on a surface: each has a colour, a height and a material; a camera travels over them.
units: 1 unit = 1 pixel of the film when the camera zoom is 1. x to the right, y down, z towards the camera. colours of light are (r,g,b)."""
import ctypes, os, math
import numpy as np, cv2, skia
from vpf.g import *
from vpf import g as _g
HERE=os.path.dirname(os.path.abspath(__file__)); FP=np.ctypeslib.ndpointer(np.float32,flags='C'); UP=np.ctypeslib.ndpointer(np.uint8,flags='C')
_L=ctypes.CDLL(os.path.join(HERE,'light.so')); _L.blockmax.argtypes=[FP,ctypes.c_int,ctypes.c_int,ctypes.c_int,FP,ctypes.c_int,ctypes.c_int]
_L.relief.argtypes=[FP,UP,UP,FP,FP,ctypes.c_int,ctypes.c_int,FP,ctypes.c_int,ctypes.c_int,ctypes.c_int,FP,FP,ctypes.c_int,FP,ctypes.c_int,ctypes.c_float,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,FP,FP]
_L.sprite.argtypes=[FP,UP,UP,ctypes.c_int,ctypes.c_int,FP,FP,FP,FP,FP,ctypes.c_int,FP,ctypes.c_int,FP]
f32=lambda a:np.ascontiguousarray(np.asarray(a,np.float32))
def s2l(c): c=np.asarray(c,np.float32); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
_LUT=(np.clip(np.where(np.arange(8192)/4096.<=.0031308,np.arange(8192)/4096.*12.92,1.055*np.power(np.maximum(np.arange(8192)/4096.,1e-9),1/2.4)-.055),0,1)*255+.5).astype(np.uint8)
def l2s(x): return _LUT[(np.clip(x,0,1.99)*4096).astype(np.int32)]
def ribbon(pts,wid):
    """a stroke whose width changes, as one outline"""
    p=np.asarray(pts,float); w=np.asarray(wid,float); d=np.gradient(p,axis=0) if len(p)>2 else np.repeat(p[-1:]-p[:1],len(p),0); d=d/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); n=np.c_[-d[:,1],d[:,0]]; q=np.vstack([p+n*w[:,None]/2,(p-n*w[:,None]/2)[::-1]]); return poly(q,True)
def rgb255(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def bgr8(h): return np.array(rgb255(h)[::-1],np.uint8)
def lig(h,k=1.0): return s2l(np.array(rgb255(h))/255.)*k
class Thing:
    """maps at q pixels per unit, origin in the middle"""
    def __init__(s,w,h,q=1.5,x=0.,y=0.,rot=0.,z=0.,sc=1.,drape=0.):
        s.w,s.h,s.q=w,h,q; s.pw,s.ph=int(round(w*q)),int(round(h*q)); s.C=np.zeros((s.ph,s.pw,3),np.uint8); s.H=np.zeros((s.ph,s.pw),np.float32); s.M=np.zeros((s.ph,s.pw,4),np.uint8); s.M[...,0]=180; s.A=np.zeros((s.ph,s.pw),np.uint8); s.x,s.y,s.rot,s.z,s.sc,s.drape=x,y,rot,z,sc,drape; s.al=1.; s.on=True; s.relief=False; s.mip=None; s.up=None; s.lift=0.
    def mat(s,m,rough=.6,metal=0.,emit=0.,coat=0.):
        v=np.array([rough,metal,emit,coat])*255
        if m is None: s.M[:]=v.astype(np.uint8)
        else: k=(m.astype(np.float32)/255)[...,None]; s.M=(s.M*(1-k)+v*k+.5).astype(np.uint8)
        return s
    def mask(s,p,sig=0.,mode='fill',w=0):
        """coverage of a path (in units, 0,0 = top left corner)"""
        a=np.zeros((s.ph,s.pw,4),np.uint8); sf,cv=on(a); cv.scale(s.pw/s.w,s.ph/s.h); cv.drawPath(p,fill('#FFFFFF') if mode=='fill' else stroke('#FFFFFF',w)); sf.flushAndSubmit(); m=a[...,3]; return cv2.GaussianBlur(m,(0,0),sig*s.q) if sig>0 else m.copy()
    def draw(s,fn,m=None):
        """printing: fn(canvas in units) paints over the colours"""
        a=np.dstack([s.C,np.full((s.ph,s.pw),255,np.uint8)]); a=np.ascontiguousarray(a); sf,cv=on(a); cv.save(); cv.scale(s.pw/s.w,s.ph/s.h); fn(cv); cv.restore(); sf.flushAndSubmit(); n=a[...,:3]
        if m is None: s.C=n.copy()
        else: k=(m.astype(np.float32)/255)[...,None]; s.C=(s.C*(1-k)+n*k+.5).astype(np.uint8)
        s.mip=None; return s
    def solid(s,p,top=10.,edge=3.,shape='bevel',col=None,tex=None,rough=.6,metal=0.,emit=0.,coat=0.,base=0.,add=False,keep=False):
        """a body with this outline. shape: bevel (flat top, rounded edge), round (like a pebble), dome, pit (pressed in)"""
        m=p if isinstance(p,np.ndarray) else s.mask(p); b=(m>127).astype(np.uint8); d=cv2.distanceTransform(b,cv2.DIST_L2,5)/s.q; e=max(edge,1e-3); u=np.clip(d/e,0,1)
        h=top*np.sqrt(np.clip(1-(1-u)**2,0,1)) if shape!='pit' else -top*u*u*(3-2*u)
        if shape=='round': r=max(float(d.max()),1e-3); u=np.clip(d/r,0,1); h=top*np.sqrt(np.clip(1-(1-u)**2,0,1))
        if shape=='dome': r=max(float(d.max()),1e-3); h=top*np.sin(np.clip(d/r,0,1)*np.pi/2)
        if edge*s.q>1.5: h=cv2.GaussianBlur(h,(0,0),.8)
        k=m.astype(np.float32)/255
        if add or shape=='pit': s.H+=h*(k>0)
        else: s.H=np.where(m>127,base+h,s.H)
        if col is not None: c=bgr8(col).astype(np.float32); s.C=(s.C*(1-k[...,None])+c*k[...,None]+.5).astype(np.uint8)
        if tex is not None:
            t=tex if tex.shape[:2]==(s.ph,s.pw) else cv2.resize(tex,(s.pw,s.ph)); s.C=(s.C*(1-k[...,None])+t*k[...,None]+.5).astype(np.uint8)
        if not keep: s.mat(m,rough,metal,emit,coat)
        s.A=np.maximum(s.A,m); s.mip=None; return m
    def bit(s,p,*a,**k):
        """solid() for something small on a large thing: only that corner is worked on"""
        b=p.getBounds(); g=8/s.q+k.get('edge',a[1] if len(a)>1 else 3.); x0,y0,x1,y1=int(max(0,(b.left()-g)*s.q)),int(max(0,(b.top()-g)*s.q)),int(min(s.pw,(b.right()+g)*s.q)),int(min(s.ph,(b.bottom()+g)*s.q))
        if x1-x0<2 or y1-y0<2: return s
        R=(slice(y0,y1),slice(x0,x1)); t=Thing.__new__(Thing); t.q=s.q; t.w,t.h=(x1-x0)/s.q,(y1-y0)/s.q; t.pw,t.ph=x1-x0,y1-y0; t.C,t.H,t.M,t.A=s.C[R].copy(),s.H[R].copy(),s.M[R].copy(),s.A[R].copy(); t.mip=None; t.solid(xform(p,1,1,-x0/s.q,-y0/s.q),*a,**k); s.C[R],s.H[R],s.M[R],s.A[R]=t.C,t.H,t.M,t.A; s.mip=None; return s
    def bump(s,n,k,m=None): s.H+=(cv2.resize(n,(s.pw,s.ph)) if n.shape!=(s.ph,s.pw) else n)*k*(1. if m is None else m.astype(np.float32)/255); s.mip=None; return s
    def level(s,k):
        """smaller copies for when the thing is far away"""
        if s.mip is None: s.mip=[(s.C,s.H,s.M,s.A)]
        while len(s.mip)<=k: s.mip.append(tuple(cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) for a in s.mip[-1]))
        return s.mip[k]
    def at(s,u,v):
        """a point of the thing (units from its top left corner) on the surface"""
        a=math.radians(s.rot); X,Y=(u-s.w/2)*s.sc,(v-s.h/2)*s.sc; return s.x+X*math.cos(a)-Y*math.sin(a),s.y+X*math.sin(a)+Y*math.cos(a)
class Ground:
    """the surface: a texture that repeats, with slow changes that do not"""
    def __init__(s,C,H,M,q=1.5,big=None): s.C,s.H,s.M,s.q,s.big=C,H,M,q,big
class Cam:
    def __init__(s,x=0.,y=0.,zoom=1.,tilt=0.,roll=0.,k=2.6,dy=0.): s.x,s.y,s.zoom,s.tilt,s.roll,s.k,s.dy=x,y,zoom,tilt,roll,k,dy
    def mix(a,b,k): return Cam(*[mix(p,q,k) if n!='zoom' else math.exp(mix(math.log(p),math.log(q),k)) for n,p,q in zip(('x','y','zoom','tilt','roll','k','dy'),(a.x,a.y,a.zoom,a.tilt,a.roll,a.k,a.dy),(b.x,b.y,b.zoom,b.tilt,b.roll,b.k,b.dy))])
    def geo(s,W,H):
        k=s.k*W if W<H else s.k*H; D=k/s.zoom; a,b=math.radians(s.tilt),math.radians(s.roll); r=np.array([math.cos(b),math.sin(b),0.]); d0=np.array([-math.sin(b),math.cos(b),0.]); f=np.array([-d0[0]*math.sin(a),-d0[1]*math.sin(a),-math.cos(a)]); dn=np.cross(f,r); dn=dn if dn@d0>0 else -dn; O=np.array([s.x,s.y,0.])-f*D; return O,r,dn,f,k,W/2.,H/2.+s.dy*H,D
class Stage:
    """everything that is in the place"""
    def __init__(s,ground,W=1080,H=1920,rs=1.): s.g=ground; s.W,s.H,s.rs=W,H,rs; s.things=[]; s.lamps=[]; s.env=([.05,.05,.05],[.02,.02,.02],[]); s.gobo=None; s.hmax=120.; s.fly=[]; s.after=None; s.glow=1.
    def add(s,*t): s.things+=t; return t[0] if len(t)==1 else t
    def lights(s,t,tr=lambda v:v,p=1.):
        Li=[]
        for q in s.lamps:
            q=q(t) if callable(q) else q
            if q.get('k',1)<=0: continue
            pos=tr(q['at']) if not q.get('far') else q['at']; col=np.asarray(q['col'],float)[::-1]*q.get('k',1.); Li+=[1. if q.get('far') else 0.,*pos,*col,q.get('size',.10),q.get('reach',1000.)*p,1. if q.get('gobo') else 0.,q.get('spec',1.),q.get('cone',-2.),0,0]
        return f32(Li if Li else [0]*14),len(Li)//14
    def envs(s,t):
        env=s.env(t) if callable(s.env) else s.env; E=list(np.asarray(env[0],float)[::-1])+list(np.asarray(env[1],float)[::-1])
        for b in env[2]: d=np.asarray(b['d'],float); d=d/np.linalg.norm(d); E+=[*d,b.get('w',.3),b.get('h',.3),b.get('soft',.2),*(np.asarray(b['col'],float)[::-1]),b.get('rot',0.)]
        return f32(E),len(env[2])
    def project(s,cam,P_):
        """points (x,y,z) of the place -> pixels of the film"""
        O,r,dn,f,k,cx,cy,D=cam.geo(s.W,s.H); q=np.asarray(P_,float)-O; z=q@f; return np.c_[cx+k*(q@r)/z,cy+k*(q@dn)/z],z
    def shoot(s,cam,t=0.,things=None):
        """-> light (float, r,g,b order bgr) and distance"""
        W,H=int(s.W*s.rs),int(s.H*s.rs); O,r,dn,f,k,cx,cy,D=cam.geo(s.W,s.H); k*=s.rs; cx*=s.rs; cy*=s.rs; D0=D; zoom=k/D; C_=[]
        for X,Y in ((0,0),(W,0),(0,H),(W,H)):
            d=r*(X-cx)/k+dn*(Y-cy)/k+f
            for z in (0.,s.hmax): q=(z-O[2])/min(d[2],-.05); C_.append(O+d*q)
        C_=np.array(C_); x0,y0=C_[:,0].min()-24,C_[:,1].min()-24; x1,y1=C_[:,0].max()+24,C_[:,1].max()+24; p=min(zoom*1.04,math.sqrt(4.2e6*max(1.,s.rs*s.rs*1.35)/((x1-x0)*(y1-y0)))); w,h=int((x1-x0)*p)+2,int((y1-y0)*p)+2; g=s.g; sc=p/g.q
        A=np.float32([[1/sc,0,x0*g.q],[0,1/sc,y0*g.q]]); fl=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP; lv=0 if sc>.62 else 1 if sc>.32 else 2
        if lv and not hasattr(g,'_m%d'%lv): setattr(g,'_m%d'%lv,tuple(cv2.resize(a,None,fx=.5**lv,fy=.5**lv,interpolation=cv2.INTER_AREA) for a in (g.C,g.H,g.M)))
        gc,gh,gm=(g.C,g.H,g.M) if not lv else getattr(g,'_m%d'%lv); A=A*(.5**lv); a_=lambda m:cv2.warpAffine(m,A,(w,h),flags=fl,borderMode=cv2.BORDER_WRAP); c,hh,m=a_(gc),a_(gh)*p,a_(gm)
        if g.big is not None: b=g.big(np.linspace(x0,x1,max(2,w//8),dtype=np.float32),np.linspace(y0,y1,max(2,h//8),dtype=np.float32)); c=cv2.convertScaleAbs(c.astype(np.float32)*cv2.resize(b.astype(np.float32),(w,h))[...,None])
        if s.after: s.base=(hh.copy(),c.copy(),m.copy())      # the bare surface, for what covers things
        for q in (things if things is not None else s.things):
            if q.up and getattr(q,'early',False): q.up(t)
            if not q.on or q.al<=0: continue
            if q.up and not getattr(q,'early',False): q.up(t)
            z=q.sc*p/q.q; lv=0 if z>.62 else 1 if z>.31 else 2 if z>.155 else 3; tc,th,tm,ta=q.level(lv); z*=2**lv; a=math.radians(q.rot); co,si=math.cos(a)*z,math.sin(a)*z; hw,hh_=tc.shape[1]/2.,tc.shape[0]/2.; X,Y=(q.x-x0)*p,(q.y-y0)*p; ex,ey=abs(co)*hw+abs(si)*hh_,abs(si)*hw+abs(co)*hh_; i0,i1,j0,j1=int(max(0,X-ex-1)),int(min(w,X+ex+2)),int(max(0,Y-ey-1)),int(min(h,Y+ey+2))
            if i1<=i0 or j1<=j0: continue
            T=np.float32([[co,-si,X-co*hw+si*hh_-i0],[si,co,Y-si*hw-co*hh_-j0]]); sz=(i1-i0,j1-j0); wa=lambda v:cv2.warpAffine(v,T,sz,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); al=wa(ta).astype(np.float32)*(q.al/255.); R=(slice(j0,j1),slice(i0,i1)); k1=al[...,None]
            if getattr(q,'sink',False): al=al*np.clip((q.z*p+wa(th)*p*q.sc-hh[R])/max(.6,1.4*p)+.5,0,1); k1=al[...,None]
            if q.relief: hh[R]+=wa(th)*p*q.sc*al; continue
            c[R]=(c[R]*(1-k1)+wa(tc)*k1+.5).astype(np.uint8); m[R]=(m[R]*(1-k1)+wa(tm)*k1+.5).astype(np.uint8); b=hh[R]; hh[R]=b*(1-al)+((q.z+b/p*q.drape)*p+wa(th)*p*q.sc)*al
        if s.after: hh,c,m=s.after(hh,c,m,x0,y0,p,t)
        hh=cv2.GaussianBlur(np.maximum(hh,0),(0,0),.75); hm=float(hh.max())+.01; bs=8; bw,bh=(w+bs-1)//bs,(h+bs-1)//bs; B=np.zeros((bh,bw),np.float32); hh=np.ascontiguousarray(hh); _L.blockmax(hh,w,h,bs,B,bw,bh); rd=int(math.ceil(hm*math.tan(math.radians(min(75,cam.tilt+16)))/bs))+1; B=cv2.dilate(B,np.ones((2*rd+1,2*rd+1),np.uint8))
        s.view=(x0,y0,p,w,h)
        q4=cv2.resize(hh,(max(2,w//4),max(2,h//4)),interpolation=cv2.INTER_AREA); ao=np.zeros_like(q4)
        for sg,k_ in ((1.6,.55),(5,.50),(14,.40)): sg_=sg*max(.5,p); ao+=k_*np.clip((cv2.GaussianBlur(q4,(0,0),sg_)-q4)/(sg_*4*.75),0,1.2)
        ao=f32(cv2.resize(np.clip(1-ao,.12,1),(w,h))); G=f32(s.gobo(x0,y0,p,w,h,t)) if s.gobo else np.ones((h,w),np.float32); fl_=[q for q in s.fly if q.on and q.al>0]
        for q in fl_: G=f32(q.shade_on(s,G,t))
        tr=lambda v:((v[0]-x0)*p,(v[1]-y0)*p,v[2]*p); Li,nl=s.lights(t,tr,p); E,nb=s.envs(t)
        o=np.empty((H,W,3),np.float32); dp=np.empty((H,W),np.float32); Oc=((O[0]-x0)*p,(O[1]-y0)*p,O[2]*p); _L.setglow(ctypes.c_float(s.glow)); _L.relief(hh,np.ascontiguousarray(c),np.ascontiguousarray(m),ao,G,w,h,np.ascontiguousarray(B),bw,bh,bs,f32([*Oc,*r,*dn,*f,k,cx,cy]),Li,nl,E,nb,hm,W,H,0,H,o,dp); s.p=p; dp/=p
        for q in fl_: q.paint_on(s,cam,o,dp,t)
        return o,dp,D0
class Fly:
    """something above the surface (a pen in a hand, a sheet that comes off): a Thing on a net of points in the air"""
    def __init__(s,th,net,soft=1.,floor=0.): s.th,s.net,s.soft=th,net,soft; s.on=True; s.al=1.; s.N=None; s.floor=floor      # floor: how high the thing is on which its shadow falls
    def grid(s,t): return s.net(t) if callable(s.net) else s.net          # (m,n,3) points of the place, in reading order
    def shade_on(s,S,G,t):
        g=s.grid(t); lamp=next((q for q in ((l(t) if callable(l) else l) for l in S.lamps) if q.get('gobo')),None)
        if g is None or lamp is None: return G
        x0,y0,p,w,h=S.view; L=np.asarray(lamp['at'],float); k=L[2]/np.maximum(L[2]-g[...,2],1.); q=L[:2]+(g[...,:2]-L[:2])*k[...,None] if not lamp.get('far') else g[...,:2]-L[:2]/L[2]*(g[...,2:]-s.floor); q=(q-[x0,y0])*p; d=4; a=np.zeros((h//d+1,w//d+1,4),np.uint8); sf,cv=on(a); mesh(cv,q/d,s.th.level(2)[3],None); sf.flushAndSubmit(); z=float(g[...,2].mean()); m=cv2.GaussianBlur(a[...,3],(0,0),max(.6,(1.2+z*.055*s.soft)*p/d)).astype(np.float32)/255; m=cv2.resize(m,(w,h)); return G*(1-m*s.al*(.94 if z<200 else max(.35,.94-(z-200)/900)))
    def paint_on(s,S,cam,o,dp,t):
        g=s.grid(t)
        if g is None: return
        O=cam.geo(S.W,S.H)[0]; th=s.th; X=g[0,-1]-g[0,0]; Y=g[-1,0]-g[0,0]; zz=S.rs*cam.geo(S.W,S.H)[4]/max(1.,float(np.linalg.norm(O-g.mean((0,1)))))*float(np.linalg.norm(X))/th.pw; lv=0 if zz>.7 else 1 if zz>.36 else 2; tc,tH,tM,tA=th.level(lv); h,w=tA.shape; V=O-g.mean((0,1)); V/=np.linalg.norm(V); gu,gv=np.gradient(g,axis=(1,0)); n=np.cross(gu,gv); n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-6); n=np.where((n@V)[...,None]<0,-n,n); T=gu/np.maximum(np.linalg.norm(gu,axis=-1,keepdims=True),1e-6); up=lambda a:cv2.resize(a.astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR)
        q_=th.q/2**lv; hx=cv2.Sobel(tH,cv2.CV_32F,1,0,ksize=3)/8*q_; hy=cv2.Sobel(tH,cv2.CV_32F,0,1,ksize=3)/8*q_; n_,t_=up(n),up(T); b_=np.cross(n_,t_); N=n_-t_*hx[...,None]-b_*hy[...,None]; N/=np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-6); Li,nl=S.lights(t); E,nb=S.envs(t); c=np.empty((h,w,3),np.float32); _L.sprite(f32(N),np.ascontiguousarray(tc),np.ascontiguousarray(tM),w,h,f32(g[0,0]),f32(X/w),f32(Y/h),f32(V),Li,nl,E,nb,c)
        q,z=S.project(cam,g.reshape(-1,3)); q=q.reshape(g.shape[0],g.shape[1],2)*S.rs; H,W=o.shape[:2]; m=np.ones(3); x0,x1,y0,y1=int(max(0,q[...,0].min()-3)),int(min(W,q[...,0].max()+4)),int(max(0,q[...,1].min()-3)),int(min(H,q[...,1].max()+4))
        if x1<=x0 or y1<=y0: return
        a=np.zeros((y1-y0,x1-x0,4),np.uint8); sf,cv=on(a); K=4.; im=np.dstack([l2s(np.sqrt(np.clip(c/K,0,1))),tA]); im[...,:3]=(im[...,:3].astype(np.uint16)*tA[...,None]//255).astype(np.uint8); mesh(cv,q-[x0,y0],None,im); sf.flushAndSubmit(); al=a[...,3:].astype(np.float32)/255; v=a[...,:3].astype(np.float32)/255/np.maximum(al,1e-3); v=s2l(np.clip(v,0,1))**2*K; al=al*s.al; R=(slice(y0,y1),slice(x0,x1)); o[R]=o[R]*(1-al)+v*al; dp[R]=dp[R]*(1-al[...,0])+float(np.linalg.norm(O-g.mean((0,1))))*al[...,0]
def mesh(cv,q,A,im):
    """a picture on a net of points"""
    if im is None: im=np.dstack([np.zeros(A.shape+(3,),np.uint8),A])
    h,w=im.shape[:2]; m,n=q.shape[:2]; I=img(np.ascontiguousarray(im)); u,v=np.meshgrid(np.linspace(0,w,n),np.linspace(0,h,m)); P_=[skia.Point(float(a),float(b)) for a,b in q.reshape(-1,2)]; T_=[skia.Point(float(a),float(b)) for a,b in zip(u.ravel(),v.ravel())]; ix=[]
    for j in range(m-1):
        for i in range(n-1): k=j*n+i; ix+=[k,k+1,k+n,k+1,k+n+1,k+n]
    V=skia.Vertices(skia.Vertices.kTriangles_VertexMode,P_,T_,None,ix); cv.drawVertices(V,skia.Paint(AntiAlias=True,Shader=I.makeShader(skia.TileMode.kClamp,skia.TileMode.kClamp,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear))),skia.BlendMode.kSrcOver)
def develop(o,dp=None,D=None,dof=0.,bl=.10,vig=.35,exp=1.,near=0.):
    """light -> picture: glow, depth of field, a film curve that keeps colours"""
    H,W=o.shape[:2]; o=o*exp
    if dof>0:
        coc=np.clip((np.abs(dp-D)/D-near)*dof,0,1); q=cv2.resize(o,(W//2,H//2),interpolation=cv2.INTER_AREA); b1=cv2.resize(cv2.GaussianBlur(q,(0,0),1.7*W/1080),(W,H)); b2=cv2.resize(cv2.GaussianBlur(q,(0,0),5.*W/1080),(W,H)); k1=np.clip(coc*2.4,0,1)[...,None]; k2=np.clip(coc*2.0-1.,0,1)[...,None]; o=o*(1-k1)+(b1*(1-k2)+b2*k2)*k1
    if bl>0: s=cv2.resize(np.minimum(o,6.),(W//4,H//4),interpolation=cv2.INTER_AREA); h=np.maximum(s-.72,0)*1.0+s*.10; g=sum(cv2.GaussianBlur(h,(0,0),q*W/1080)*k for q,k in ((3,.5),(11,.32),(34,.22))); o=o+cv2.resize(g,(W,H))*bl*6.
    if vig>0: y,x=np.mgrid[0:H,0:W].astype(np.float32); r=((x/W-.5)/.72)**2+((y/H-.5)/.74)**2; o=o*(1-vig*np.clip(r-.18,0,1))[...,None]
    m=o.max(-1,keepdims=True); y=np.where(m>.62,.62+.38*(1-np.exp(-(m-.62)/.42)),m); o=o*(y/np.maximum(m,1e-6)); d=np.clip((m-1.1)/5.,0,1)**.7*.75; o=o*(1-d)+y*d; return l2s(o)

def smoke(): f=np.ones((16,16),np.float32); o=np.zeros((2,2),np.float32); _L.blockmax(f,16,16,8,o,2,2); assert o[0,0]==1
