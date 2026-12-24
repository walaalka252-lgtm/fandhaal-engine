"""What things in a space are made of. Every function gives a Skin; col = its colour; size = metres that one repeat covers"""
from .world import *
from .shop import oak as _oak_
from . import film as _film
def _soft(a,sg): m=int(sg*4)+2; return cv2.GaussianBlur(np.pad(a,m,'wrap'),(0,0),sg)[m:-m,m:-m]      # a blur that repeats at the edges
@tex.keep
def _plaster(n=1024,seed=1,old=0.):
    f=tex.fb(n,sc=4,oc=6,seed=seed,gain=.55); g=tex.fb(n,sc=60,oc=3,seed=seed+1); t=tex.fb(n,sc=9,oc=3,seed=seed+2,ax=3.,ay=.8); cr=np.zeros((n,n),np.float32); sp=cr
    if old>0:
        a,b=tex.cells(n,22,seed+3); y,x=np.mgrid[0:n,0:n].astype(np.float32); wx,wy=[(tex.fb(n,sc=q,oc=6,seed=seed+z,gain=.62)-.5)*170 for q,z in ((5,6),(6,7))]; d=cv2.remap(b-a,(x+wx)%n,(y+wy)%n,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); cr=np.clip(1-d/(.8+3.*np.clip(tex.fb(n,sc=11,oc=3,seed=seed+5)-.35,0,1)),0,1)*np.clip((tex.fb(n,sc=4,oc=3,seed=seed+4)-(.70-.22*old))*9,0,1); sp=np.clip((tex.fb(n,sc=5,oc=6,seed=seed+8,gain=.6)-(.80-.17*old))*26,0,1)      # cracks, places where it has come off
    h=1.6*f+.5*g+.8*t-1.6*_soft(cr,.8)-3.2*sp; k=.80+.30*f+.05*(g-.5)-.42*cr-.20*sp; M=np.zeros((n,n,4),np.uint8); M[...,0]=np.clip((.86+.12*(f-.5))*255,0,255); return np.clip(k[...,None]*225,0,255).astype(np.uint8).repeat(3,-1),h.astype(np.float32),M
def plaster(col='#D9CDB8',size=2.6,seed=1,strong=1.,old=0.,**k):
    """a wall by hand; old 0..1 = cracks and places where it has come off"""
    C,H_,M=_plaster(1024,seed,old); return Skin(col,img=C,bump=H_,bk=size/1024*strong*1.6,mat=M,size=size,**k)
@tex.keep
def _concrete(n=1024,seed=1):
    f=tex.fb(n,sc=3,oc=6,seed=seed,gain=.58); g=tex.fb(n,sc=120,oc=2,seed=seed+1); p=np.clip((tex.fb(n,sc=70,oc=2,seed=seed+2)-.70)*6,0,1); k=.72+.42*(f-.5)*1.2+.10*(g-.5)-.35*p; M=np.zeros((n,n,4),np.uint8); M[...,0]=np.clip((.74+.3*(f-.5))*255,0,255); return np.clip(k[...,None]*255,0,255).astype(np.uint8).repeat(3,-1),(1.*f+.25*g-1.8*p).astype(np.float32),M
def concrete(col='#A9A7A2',size=2.4,seed=1,strong=1.,**k): C,H_,M=_concrete(1024,seed); return Skin(col,img=C,bump=H_,bk=size/1024*strong*1.4,mat=M,size=size,**k)
@tex.keep
def _brick(col,mortar,n=1024,rows=12,cols=4,seed=1,joint=.085):
    y,x=np.mgrid[0:n,0:n].astype(np.float32); R=y/n*rows; r=np.floor(R); X=x/n*cols+.5*(r%2); c=np.floor(X)%cols; fy,fx=R-r,X-np.floor(X); w=tex.fb(n,sc=26,oc=3,seed=seed)-.5; ex=np.minimum(fx,1-fx)*(rows/cols)+w*.05; ey=np.minimum(fy,1-fy)+w*.05; e=np.clip((np.minimum(ex,ey)-joint*.5)/.10,0,1); rnd=np.random.RandomState(seed).rand(rows,cols); q=rnd[r.astype(int)%rows,c.astype(int)]; f=tex.fb(n,sc=14,oc=5,seed=seed+1); a,b=bgr8(col).astype(np.float32),bgr8(mortar).astype(np.float32); C=a*(.62+.55*q[...,None])*(.70+.60*f[...,None]); C=b*(.8+.4*f[...,None])*(1-(e>.05)[...,None])+C*(e>.05)[...,None]; h=7.*np.sqrt(e)+2.2*f; M=np.zeros((n,n,4),np.uint8); M[...,0]=np.clip((.80+.15*(f-.5))*255,0,255); return np.clip(C,0,255).astype(np.uint8),h.astype(np.float32),M
def brick(col='#9A5238',mortar='#B9AC9A',size=1.0,seed=1,**k): C,H_,M=_brick(col,mortar,seed=seed); return Skin(img=C,bump=H_,bk=size/1024*1.25,mat=M,size=size,**k)
def stones(col='#8C8172',mortar='#4A433A',size=1.6,seed=3,**k): C,H_,M=_brick(col,mortar,rows=5,cols=3,seed=seed,joint=.10); return Skin(img=C,bump=H_,bk=size/1024*2.6,mat=M,size=size,**k)
def tiles(col='#E9E4D8',grout='#8C8578',size=1.2,n=6,seed=5,**k): C,H_,M=_brick(col,grout,rows=n,cols=n,seed=seed,joint=.06); M=M.copy(); M[...,0]=70; M[...,3]=150; return Skin(img=C,bump=H_,bk=size/1024*.8,mat=M,size=size,**k)
@tex.keep
def _cobble(col,n=1024,k=190,seed=2):
    from scipy.spatial import cKDTree
    r=np.random.RandomState(seed); p=r.rand(k,2)*n; g=np.stack(np.mgrid[0:128,0:128],-1).reshape(-1,2)*(n/128.)+4
    for _ in range(7): i=cKDTree(p%n,boxsize=[n,n]).query(g,workers=-1)[1]; d=(g-p[i]+n/2)%n-n/2; c_=np.maximum(np.bincount(i,minlength=k),1); p=(p+np.stack([np.bincount(i,d[:,q],k)/c_ for q in (0,1)],1))%n
    w=[(tex.fb(n,sc=22,oc=3,seed=seed+q)-.5)*16 for q in (1,2)]; y,x=np.mgrid[0:n,0:n]; d,i=cKDTree(p,boxsize=[n,n]).query(np.c_[((x+w[0])%n).ravel(),((y+w[1])%n).ravel()][:,::-1],k=2,workers=-1); a=(d[:,0]/np.maximum(d[:,1],1e-3)).reshape(n,n); i=i[:,0].reshape(n,n); e=np.clip((.90-a)/.07,0,1); f=tex.fb(n,sc=26,oc=5,seed=seed); q=r.rand(k)[i]; h=(26*np.sqrt(np.clip(1-(a/.93)**2.6,0,1))+5*q)*e+4*f; C=bgr8(col).astype(np.float32)*((.72+.50*q)[...,None]*(.42+.58*e)[...,None]*(.72+.55*f)[...,None])*(1+.035*(r.rand(k,3)-.5))[i]; M=np.zeros((n,n,4),np.uint8); M[...,0]=np.clip((.52+.34*(1-e)+.25*(f-.5))*255,0,255); return np.clip(C,0,255).astype(np.uint8),_soft(h.astype(np.float32),1.2),M
def cobble(col='#8A8580',size=2.2,seed=2,wet=0.,**k):
    C,H_,M=_cobble(col,seed=seed); M=M.copy(); M[...,0]=np.clip(M[...,0]*(1-.72*wet),14,255); return Skin(img=C if not wet else np.clip(C*(1-.35*wet),0,255).astype(np.uint8),bump=H_,bk=size/1024*(1.-.45*wet),mat=M,size=size,mirror=1.5*(wet>0),**k)
@tex.keep
def _asphalt(n=1024,seed=4):
    g=tex.fb(n,sc=150,oc=2,seed=seed); f=tex.fb(n,sc=4,oc=5,seed=seed+1); k=.30+.32*g+.16*(f-.5); M=np.zeros((n,n,4),np.uint8); pud=np.clip((f-.50)*7,0,1); M[...,0]=np.clip((.80-.66*pud)*255,0,255); return np.clip(k[...,None]*255,0,255).astype(np.uint8).repeat(3,-1),(g*2.4*(1-.9*pud)).astype(np.float32),M
def asphalt(col='#8E8F98',size=3.,wet=1.,seed=4,**k):
    """wet: puddles in which the street is mirrored (S.mirror=0)"""
    C,H_,M=_asphalt(1024,seed); M=M.copy(); M[...,0]=np.clip(255*(.8-.36*wet)-(255*.8-M[...,0].astype(float))*wet*.62,14,255).astype(np.uint8); return Skin(col,img=np.clip(C*(1-.42*wet),0,255).astype(np.uint8),bump=H_,bk=size/1024*.9*(1-.45*wet),mat=M,size=size,mirror=1.9*(wet>0),**k)
def velvet(col='#7A1420',size=.8,**k): f=tex.fb(512,sc=70,oc=2,seed=3); return Skin(col,img=np.clip((.86+.22*(f-.5))[...,None]*255,0,255).astype(np.uint8).repeat(3,-1),bump=f,bk=size/512*1.2,size=size,rough=.92,sheen=1.0,two=True,**k)
@tex.keep
def _weave(n=512,t=64):
    y,x=np.mgrid[0:n,0:n].astype(np.float32); p=2*np.pi*t/n; w=tex.fb(n,sc=8,oc=3,seed=5); a=np.sin(x*p+w)*.5+.5; b=np.sin(y*p+w)*.5+.5; o=(np.sin(x*p/2)*np.sin(y*p/2)>0); h=np.where(o,a**.6,b**.6); return np.clip((.90+.07*h+.10*(w-.5))[...,None]*255,0,255).astype(np.uint8).repeat(3,-1),h.astype(np.float32)
def linen(col='#EFE8DA',size=.35,through=.35,**k): C,H_=_weave(); return Skin(col,img=C,bump=H_,bk=size/512*.8,size=size,rough=.92,through=through,two=True,**k)
def paper(col='#F3EAD8',size=.6,through=.45,**k): f=tex.fb(512,sc=90,oc=3,seed=8); g=tex.fb(512,sc=5,oc=4,seed=9); return Skin(col,img=np.clip((.94+.05*(f-.5)+.08*(g-.5))[...,None]*255,0,255).astype(np.uint8).repeat(3,-1),bump=f+2*g,bk=size/512*.8,size=size,rough=.9,through=through,two=True,**k)
@tex.keep
def _brush(n=512,seed=1): f=tex.fb(n,sc=6,oc=6,seed=seed,ax=.05,ay=8.); g=tex.fb(n,sc=5,oc=4,seed=seed+1); return np.clip((.86+.16*(f-.5)+.10*(g-.5))[...,None]*255,0,255).astype(np.uint8).repeat(3,-1),f.astype(np.float32),np.dstack([np.clip((.26+.22*(f-.5)+.16*(g-.5))*255,0,255).astype(np.uint8),np.full((n,n),214,np.uint8),np.zeros((n,n),np.uint8),np.zeros((n,n),np.uint8)])
def metal(col='#D8DCE0',rough=.26,size=.5,**k):
    """brushed metal; also gold(), steel(), copper(), iron(), rust()"""
    C,H_,M=_brush(); M=M.copy(); M[...,0]=np.clip(M[...,0].astype(float)*rough/.26,10,255).astype(np.uint8); q=Skin(col,img=C,bump=H_,bk=size/512*.35,mat=M,size=size,**k); q.brushed=True; return q
@tex.keep
def lathed(n=900,seed=1,rough=.24,deep=1.):
    """lathe marks: rings around the middle, for round metal things: S.cut(…,gold(),tx=lathed())"""
    y,x=np.mgrid[0:n,0:n].astype(np.float32); d=np.hypot(x-n/2,y-n/2); R=np.random.RandomState(seed); f=sum(cv2.resize(R.rand(1,m).astype(np.float32),(n,1),interpolation=cv2.INTER_CUBIC)*g for m,g in ((14,.8),(60,.7),(220,.8),(n//2,.7)))[0]/3.; w=tex.fb(n,sc=7,oc=5,seed=seed+3)[:n,:n]; w=w if w.shape==(n,n) else cv2.resize(w,(n,n)); q=cv2.remap(np.repeat(f[None],3,0),d,np.ones_like(d),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); C=np.clip((.74+.34*(q-.5)+.26*(w-.5))*255+18,0,255).astype(np.uint8); M=np.dstack([np.clip((rough+.20*(q-.5)+.22*(w-.45))*255,14,255).astype(np.uint8),np.full((n,n),214,np.uint8),np.zeros((n,n),np.uint8),np.zeros((n,n),np.uint8)]); return C[...,None].repeat(3,-1),(q*.0011*deep).astype(np.float32),M
gold=lambda col='#F0B650',**k:metal(col,**{**dict(rough=.22),**k}); steel=lambda **k:metal('#C9CED3',**k); copper=lambda **k:metal('#D98A5E',**k); iron=lambda col='#3B3D42',**k:Skin(col,img=_concrete(1024,6)[0],bump=_concrete(1024,6)[1],bk=.8/1024*1.4,size=.8,rough=.52,metal=.85,**k)
@tex.keep
def _rust(n=1024,seed=7): f=tex.fb(n,sc=5,oc=6,seed=seed,gain=.58); m=np.clip((f-.44)*5,0,1)[...,None]; a,b,c=[bgr8(q).astype(np.float32) for q in ('#6E7A80','#9A5A2E','#5A2C16')]; C=a*(1-m)+(b+(c-b)*np.clip((f-.55)*5,0,1)[...,None])*m; M=np.zeros((n,n,4),np.uint8); M[...,0]=np.clip((.40+.45*m[...,0])*255,0,255); M[...,1]=np.clip(255*(1-m[...,0]),0,255); return np.clip(C*(.8+.4*tex.fb(n,sc=60,oc=2,seed=2))[...,None],0,255).astype(np.uint8),(3*m[...,0]*f).astype(np.float32),M
def rust(size=1.2,**k): C,H_,M=_rust(); return Skin(img=C,bump=H_,bk=size/1024*2,mat=M,size=size,**k)
def wood(col='#8A5B38',dark='#3A2212',size=1.4,seed=2,gloss=.42,**k): return of(tex.wood(col,dark,seed=seed,gloss=gloss),size,strong=1.6,**k)
def oak(col='#DBBD98',dark='#AF8A62',size=1.4,**k): return of(_oak_(col,dark),size,strong=1.4,**k)
def boards(col='#6B4A30',dark='#2A170C',size=1.6,n=6,seed=2,**k):
    """floor boards"""
    from .more import _planks; C,H_,M=_planks(col,dark,1540,seed,n); return Skin(img=C,bump=H_,bk=size/(1540/1.1)*2.2,mat=M,size=size,**k)
def marble(col='#EDEAE4',vein='#8C8A88',size=2.,seed=6,**k): f=tex.fb(1024,sc=3,oc=6,seed=seed); v=np.abs(np.sin((np.linspace(0,14,1024)[None]+np.linspace(0,9,1024)[:,None]+f*13)*1.))**.30; m=(1-v)[...,None]**1.6; C=bgr8(col)*(1-m*.8)+bgr8(vein)*m*.8; return Skin(img=np.clip(C*(.95+.08*(f[...,None]-.5)),0,255).astype(np.uint8),size=size,rough=.14,coat=.7,**k)
def sandy(col='#D8B27A',size=3.,strong=1.,ripples=True,**k):
    if not ripples: C,H_,M=_plaster(1024,9); return Skin(col,img=C,bump=H_+2.2*tex.fb(1024,sc=70,oc=3,seed=4),bk=size/1024*1.6*strong,mat=M,size=size,**k)
    C,H_,M=_film._sand(col,1); return Skin(img=C,bump=H_,bk=size/2048*1.0*strong,mat=M,size=size,**k)
def glass(col='#CFE6EA',al=.13,**k): return Skin(col,rough=.05,coat=1.,al=al,two=True,soft=True,**k)
def glow(col='#FFD9A0',k=2.): return Skin(bl(col,k),emit=1.,rough=.9)          # a lamp, a lit window: shines by itself
def flat(col,rough=.7,**k): return Skin(col,rough=rough,**k)
def paint(col,rough=.32,coat=.35,**k): return Skin(col,rough=rough,coat=coat,**k)
_WV={}
def water(film_t,col='#0C2A3C',size=9.,rough=.06,amp=1.,speed=1.,mirror=.95,seed=3):
    """moving water for a floor() at y = S.mirror: call .tick(t) (S.ticks.append(w.tick))"""
    w=_film.Water(col=col,size=1800.,n=512,wind=25.,amp=1.,speed=speed,seed=seed,small=2.4); s=Skin(col,bump=np.zeros((512,512),np.float32),size=size,rough=rough,coat=.6,mirror=mirror); s.bk=size/512*.55*amp
    def tick(t): w.tick(t); s.B=pyr(w.H)
    s.tick=tick; tick(0.); return s
