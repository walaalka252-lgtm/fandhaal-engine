"""What things are made of: textures (colour bgr, height in units, material) made by rule, kept on disk"""
import os,hashlib
from .stage import *
CACHE=os.environ.get('HAL_CACHE') or os.path.join(os.path.expanduser('~'),'.cache','hal-vpf')
def keep(f):
    def g(*a,**k):
        os.makedirs(CACHE,exist_ok=True); p=os.path.join(CACHE,f.__name__+'-'+hashlib.sha1(repr((a,sorted(k.items()),f.__code__.co_code[:200])).encode()).hexdigest()[:10]+'.npz')
        if os.path.exists(p):
            try: z=np.load(p); return tuple(z[n] for n in z.files)
            except Exception: pass
        r=f(*a,**k); r=r if isinstance(r,tuple) else (r,); q='%s.%d.tmp.npz'%(p,os.getpid()); np.savez(q,**{'a%d'%i:x for i,x in enumerate(r)}); os.replace(q,p); return r
    return g
def fb(n,m=None,sc=6,oc=5,seed=0,gain=.5,ax=1.,ay=1.):
    """soft noise 0..1 that repeats at the edges. ax, ay = stretch"""
    m=m or n; r=np.random.RandomState(seed); o=np.zeros((n,m),np.float32); tot=0; a=1.
    for i in range(oc):
        gx,gy=max(1,int(round(sc*2**i/ax))),max(1,int(round(sc*2**i/ay))); g=r.rand(gy,gx).astype(np.float32); g=np.pad(g,((2,3),(2,3)),'wrap'); X=np.linspace(2,2+gx,m,endpoint=False,dtype=np.float32); Y=np.linspace(2,2+gy,n,endpoint=False,dtype=np.float32); o+=a*cv2.remap(g,*np.meshgrid(X,Y),cv2.INTER_CUBIC); tot+=a; a*=gain
    return np.clip(o/tot,0,1)
def cells(n,k,seed=0,m=None):
    """distance to the nearest and second nearest of k points, repeating"""
    from scipy.spatial import cKDTree
    m=m or n; r=np.random.RandomState(seed); p=r.rand(k,2)*[m,n]; t=cKDTree(p,boxsize=[m,n]); y,x=np.mgrid[0:n,0:m]; d,_=t.query(np.c_[x.ravel(),y.ravel()],k=2,workers=-1); return d[:,0].reshape(n,m).astype(np.float32),d[:,1].reshape(n,m).astype(np.float32)
@keep
def leather(col='#1C5A46',n=1536,q=1.5,seed=1,grain=1.):
    """soft pebbled hide"""
    a,b=cells(n,int(n*n/150),seed); r=math.sqrt(n*n/150.)/n*n/ (n/math.sqrt(n*n/150.)) ; d=cv2.GaussianBlur(a,(0,0),1.1); h=1.5*np.exp(-(d/5.6)**2); a2,b2=cells(n,int(n*n/520),seed+1); cr=np.clip(1-(b2-a2)/3.2,0,1)*(fb(n,sc=9,oc=3,seed=seed+8)>.5); h-=.55*cv2.GaussianBlur(cr.astype(np.float32),(0,0),1.2); f=fb(n,sc=5,oc=4,seed=seed+5); g=fb(n,sc=60,oc=3,seed=seed+6); h=(h+.5*g)*grain; k=.74+.34*np.clip(h/1.7,0,1)+(f-.5)*.34; C=np.clip(bgr8(col)[None,None].astype(np.float32)*k[...,None],0,255).astype(np.uint8); M=np.zeros((n,n,4),np.uint8); M[...,0]=np.clip((.46+.12*(1-np.clip(h/1.7,0,1))+.14*(f-.5))*255,0,255); return C,h.astype(np.float32),M
@keep
def wood(col='#5A3218',dark='#2A140A',n=1536,q=1.5,seed=2,gloss=.30,ring=1.):
    y,x=np.mgrid[0:n,0:n].astype(np.float32)/n; w=fb(n,sc=3,oc=4,seed=seed,ax=.34,ay=1.6)*2-1; w2=fb(n,sc=6,oc=4,seed=seed+1,ax=.2,ay=2.2)*2-1; u=np.sin((x*9*ring+w*1.35+w2*.45)*2*np.pi)*.5+.5; u=u**1.6; fi=fb(n,sc=90,oc=3,seed=seed+2,ax=.55,ay=22.); po=np.clip((fb(n,sc=150,oc=2,seed=seed+3,ax=.8,ay=14.)-.66)*5,0,1); k=np.clip(.15+.62*u+.42*(fi-.5)+.18*w2,0,1); c0,c1=bgr8(dark).astype(np.float32),bgr8(col).astype(np.float32); C=(c0+(c1-c0)*k[...,None])*(1-.45*po[...,None]); h=.10*fi+.05*u-.22*po; M=np.zeros((n,n,4),np.uint8); M[...,0]=np.clip((gloss+.16*(1-k)+.25*po)*255,0,255); return np.clip(C,0,255).astype(np.uint8),h.astype(np.float32),M
@keep
def paper(w,h,q=1.5,col='#F1E8D4',seed=3,age=.4,wave=1.6):
    """a sheet: fibres, slow waves, older edges"""
    n,m=int(round(h*q)),int(round(w*q)); a=fb(n,m,sc=int(m/7),oc=3,seed=seed); b=fb(n,m,sc=4,oc=5,seed=seed+1); y,x=np.mgrid[0:n,0:m].astype(np.float32); d=np.minimum(np.minimum(x,m-x),np.minimum(y,n-y))/q; e=np.clip(1-d/(60+70*b),0,1)**2; k=1-.05*(a-.5)-.10*age*(b-.5)-.26*age*e; c=bgr8(col).astype(np.float32); C=c*k[...,None]; C[...,0]*=1-.18*age*e; H_=.10*a+wave*fb(n,m,sc=2,oc=2,seed=seed+2)*np.clip(d/40,0,1); return np.clip(C,0,255).astype(np.uint8),H_.astype(np.float32)
def cut(a,h,w,y=0,x=0):
    """a piece of a repeating texture, any size"""
    return np.take(np.take(a,np.arange(y,y+h)%a.shape[0],0),np.arange(x,x+w)%a.shape[1],1)
