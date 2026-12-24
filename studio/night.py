"""A night at sea in light, not in paint: sky with stars and a glow at the horizon, water that mirrors what stands above it, mist. All pictures are light (float b,g,r), studio/lume.py turns them into the film.
sky=NightSky(W,H,yh,('#top',…,'#horizon'),glow=…); a=sky.draw(t); sea=Swell(W,H,yh); a[yh:]=sea.draw(a_mirrored,t)"""
from .lume import *
import scipy.fft as sfft
class Waves:
    """tileable deep-water waves (directional spectrum), slopes for any time"""
    def __init__(s,n=512,L=64.,wind=5.,dirv=(1,.35),seed=1,cut=.35):
        s.n=n;s.L=L; r=np.random.RandomState(seed); k=2*np.pi*np.fft.fftfreq(n,L/n); s.kx,s.kz=np.meshgrid(k,k); K=np.hypot(s.kx,s.kz); K[0,0]=1e-6; Lw=wind**2/9.81; d=np.array(dirv)/np.hypot(*dirv); c=(s.kx*d[0]+s.kz*d[1])/K; Ph=np.exp(-1/(K*Lw)**2)/K**4*(np.abs(c)**2*.8+.2)*np.exp(-(K*cut)**2*.06); Ph[0,0]=0; s.h0=(r.randn(n,n)+1j*r.randn(n,n))*np.sqrt(Ph/2); s.w=np.sqrt(9.81*K); s.norm=None
    def slopes(s,t):
        h=s.h0*np.exp(1j*s.w*t); a=sfft.ifft2(1j*s.kx*h).real; b=sfft.ifft2(1j*s.kz*h).real
        if s.norm is None: s.norm=1/np.sqrt((a**2+b**2).mean()/2)
        return (a*s.norm).astype(np.float32),(b*s.norm).astype(np.float32)
class Swell:
    """mirrors the picture of the world upside down (full film size; what lies below the horizon is used) in moving water"""
    def __init__(s,W,H,yh,ds=2,cam=7.,tile=64.,seed=1,wind=5.,focal=None):
        s.W,s.H,s.yh,s.ds=W,H,yh,ds; s.wv=Waves(seed=seed,L=tile,wind=wind); s.tile=tile; ny=(H-yh)//ds+1; nx=W//ds; yy=np.arange(ny,dtype=np.float32)*ds+1.5; xx=np.arange(nx,dtype=np.float32)*ds-W/2; f=focal or W*.95; Z=cam*f/(yy+2); s.Z=Z[:,None]; s.X=xx[None,:]*s.Z/f; s.yy=np.repeat(yy[:,None],nx,1); s.xx=np.repeat((np.arange(nx,dtype=np.float32)*ds)[None],ny,0); s.nx,s.ny=nx,ny
    def draw(s,mir,t,amp=1.,drift=(0.,0.),n=9,smear=1.,body='#04191C',deep=.70,refl=1.,crest='#7FD8D0',ck=.05,up=1.,fine=.35):
        """mir: light (H,W,3); up>1: reflections are longer"""
        a,b=s.wv.slopes(t); N=s.wv.n; q=N/s.tile; u=(((s.X+drift[0])*q)%N).astype(np.float32); v=(((s.Z+drift[1]+0*s.X)*q)%N).astype(np.float32); A=np.pad(a,((0,2),(0,2)),'wrap'); B=np.pad(b,((0,2),(0,2)),'wrap'); far=np.clip(s.yy/170.,.10,1.); soft=np.clip(1.35-s.yy/620.,.55,1.); sx=cv2.remap(A,u,v,cv2.INTER_LINEAR); sz=cv2.remap(B,u,v,cv2.INTER_LINEAR)
        if fine>0:      # small ripples near us
            u2=((u*4.7+t*9.)%N).astype(np.float32); v2=((v*4.7+37.)%N).astype(np.float32); g=np.clip(s.yy/260.,.15,1.)*fine; sx=sx+cv2.remap(A,u2,v2,cv2.INTER_LINEAR)*g; sz=sz+cv2.remap(B,u2,v2,cv2.INTER_LINEAR)*g
        src=cv2.resize(mir[s.yh:],(s.nx,max(1,(s.H-s.yh)//s.ds)),interpolation=cv2.INTER_AREA); acc=0; wt=0
        for i in range(n):
            j=(i-(n-1)/2)/max(1,(n-1)/2); w_=math.exp(-j*j*1.6); my=np.abs((s.yy/up+(sz*34*amp*soft+j*26*smear)*far*(.35+s.yy/420.))/s.ds); mx=(s.xx+(sx*20*amp+j*2.*smear)*far)/s.ds; acc=acc+w_*cv2.remap(src,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); wt+=w_
        acc/=wt; fr=np.clip(1.02-(s.yy/(s.H-s.yh))**.8*deep,0,1)[...,None]*refl; bd=np.asarray(lin(body),np.float32); out=acc*fr+bd*(1-fr)*(.55+.30*np.clip(sz,-1.5,2.2)[...,None]*amp)+np.clip(sz*amp-1.2,0,2)[...,None]*np.asarray(lin(crest),np.float32)*ck*(.25+far[...,None]*.5)
        o=cv2.resize(out.astype(np.float32),(s.W,s.ny*s.ds),interpolation=cv2.INTER_CUBIC); return np.maximum(o[:s.H-s.yh],0)
class NightSky:
    """cols = colours from the top to the horizon at pos; glows=[(x,colour,strength,radius share of W,flatness)…] on the horizon; stars; milky = a faint band"""
    def __init__(s,W,H,yh,cols,pos,glows=(),stars=900,seed=4,milky=.3,mcol='#9FE8DC',size=1.):
        s.W,s.H,s.yh=W,H,yh; r=np.random.RandomState(seed); s.st=np.stack([r.rand(stars)*W,(r.rand(stars)**1.2)*yh*.985,r.rand(stars)**5,r.rand(stars)*6.28,.4+r.rand(stars)*1.3,r.rand(stars)],1); s.size=size
        y=np.linspace(0,1,yh+2); c=np.array([rgb255(q)[::-1] for q in cols],float); a=np.stack([np.interp(y,pos,c[:,i]) for i in range(3)],1); im=np.zeros((yh+2,W,3),np.float32); im[:]=light_of(a[:,None,:]).astype(np.float32) if False else np.float32(_inv8(a))[:,None,:]
        Y,X=np.mgrid[0:yh+2,0:W].astype(np.float32)
        for x,cl_,k,rad_,fl in glows: d=np.hypot((X-x)/(rad_*W),(Y-yh)/(rad_*W*fl)); im+=(np.exp(-d*d*2.2)*.62+np.exp(-d*4.2)*.55)[...,None]*np.float32(lin(cl_,k))
        if milky>0:
            h2,w2=(yh+2)//4,W//4; n1=tex.fb(512,sc=3,oc=6,seed=seed+1); n2=tex.fb(512,sc=7,oc=5,seed=seed+9); f=lambda n:cv2.resize(n,(w2,h2),interpolation=cv2.INTER_CUBIC); yy,xx=np.mgrid[0:h2,0:w2].astype(np.float32); band=np.exp(-(((xx/w2-.62)*1.5+(yy/h2-.34)*1.25)/.30)**2); m=np.clip((f(n1)-.40)*2.6,0,1)*band*np.clip(1.25-f(n2)*1.1,0,1); im+=cv2.resize(m,(W,yh+2),interpolation=cv2.INTER_CUBIC)[...,None]*np.float32(lin(mcol))*.10*milky
        s.im=im
    def draw(s,t=0.,star=1.,dx=0.,dy=0.):
        a=np.zeros((s.H,s.W,3),np.float32); a[:s.yh+2]=s.im[:s.H]; q=[]
        for x,y,m,ph,sp,cq in s.st:
            X=(x+dx)%s.W; Y=y+dy
            if Y<0 or Y>s.yh-5: continue
            al=(.10+1.5*m)*(.74+.26*math.sin(ph+t*sp*2.1))*star*clamp((s.yh-Y)/240,.06,1); c=np.array((1.,.96,.90)) if cq<.7 else np.array((.72,.90,1.)); q.append((X,Y,(.62+1.05*m)*s.size,*(c*al)))
        spots(a,np.array(q),.05); return a
def _inv8(a): from .lume import _inv; y=a/255.; return _inv(np.where(y<=.04045,y/12.92,((y+.055)/1.055)**2.4))
_FG=None
def mist(a,y0,y1,t,k,col,sp=6.,seed=0,scale=1.):
    """a soft band of mist (light)"""
    global _FG
    if _FG is None: _FG=[np.clip((tex.fb(512,sc=5,oc=6,seed=q)-.40)*2.3,0,1).astype(np.float32) for q in (11,23)]
    H,W=a.shape[:2]; y0,y1=max(0,int(y0)),min(H,int(y1)); h=y1-y0
    if h<8: return a
    f=_FG[seed%2]; n=f.shape[0]; xs=((np.arange(W//2,dtype=np.float32)*2*scale/W*n*.8+t*sp)%(n-1)); ys=np.linspace(0,n*.35,h//2,dtype=np.float32); m=cv2.remap(f,np.repeat(xs[None],h//2,0),np.repeat(ys[:,None],W//2,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); e=np.clip(np.sin(np.linspace(0,np.pi,h//2,dtype=np.float32)),0,1)[:,None]**1.3; m=cv2.resize(m*e,(W,h),interpolation=cv2.INTER_LINEAR)[...,None]*k; a[y0:y1]+= (np.float32(lin(col))-a[y0:y1])*m; return a
