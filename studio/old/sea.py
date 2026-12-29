from .vp import *
import scipy.fft as sfft
class Waves:
    """tileable deep-water waves (directional spectrum), slopes for any time"""
    def __init__(s,n=512,L=64.,wind=5.,dirv=(1,.35),seed=1,cut=.35):
        s.n=n;s.L=L; r=np.random.RandomState(seed); k=2*np.pi*np.fft.fftfreq(n,L/n); s.kx,s.kz=np.meshgrid(k,k); K=np.hypot(s.kx,s.kz); K[0,0]=1e-6
        Lw=wind**2/9.81; d=np.array(dirv)/np.hypot(*dirv); c=(s.kx*d[0]+s.kz*d[1])/K
        Ph=np.exp(-1/(K*Lw)**2)/K**4*(np.abs(c)**2*.8+.2)*np.exp(-(K*cut)**2*.06); Ph[0,0]=0
        s.h0=(r.randn(n,n)+1j*r.randn(n,n))*np.sqrt(Ph/2); s.w=np.sqrt(9.81*K); s.norm=None
    def slopes(s,t):
        h=s.h0*np.exp(1j*s.w*t); a=sfft.ifft2(1j*s.kx*h,workers=1).real; b=sfft.ifft2(1j*s.kz*h,workers=1).real
        if s.norm is None: s.norm=1/np.sqrt((a**2+b**2).mean()/2)
        return (a*s.norm).astype(np.float32),(b*s.norm).astype(np.float32)
class Sea:
    """mirrors whatever is painted above the horizon into moving water"""
    def __init__(s,yh,w=None,h=None,ds=2,cam=7.0,tile=64.,seed=1,wind=5.,squash=1.0):
        w,h=w or W,h or H
        s.yh,s.w,s.h,s.ds=yh,w,h,ds; s.wv=Waves(seed=seed,L=tile,wind=wind); s.tile=tile
        ny=(h-yh)//ds+1; nx=w//ds; yy=(np.arange(ny,dtype=np.float32)*ds+1.5); xx=(np.arange(nx,dtype=np.float32)*ds-w/2)
        f=w*.95; Z=cam*f/(yy+2); s.Z=Z[:,None]; s.X=xx[None,:]*s.Z/f; s.yy=np.repeat(yy[:,None],nx,1); s.xx=np.repeat((np.arange(nx,dtype=np.float32)*ds)[None],ny,0); s.squash=squash; s.nx,s.ny=nx,ny
    def draw(s,above,t,amp=1.0,drift=(0.,0.),n=7,smear=1.0,tint=(46,16,18),deep=.62,refl=1.0,shift=0.0):
        """above: BGR uint8 image (full frame) painted above the horizon"""
        a,b=s.wv.slopes(t); N=s.wv.n; q=N/s.tile
        u=((s.X+drift[0])*q)%N; v=((s.Z+drift[1]+0*s.X)*q)%N; u=u.astype(np.float32); v=v.astype(np.float32)
        A=np.pad(a,((0,2),(0,2)),'wrap'); B=np.pad(b,((0,2),(0,2)),'wrap')
        far=np.clip(s.yy/170.,.10,1.); soft=np.clip(1.35-s.yy/620.,.55,1.)
        sx=cv2.remap(A,u,v,cv2.INTER_LINEAR); sz=cv2.remap(B,u,v,cv2.INTER_LINEAR)
        src=cv2.resize(above[:s.yh+2],(s.nx,(s.yh+2)//s.ds),interpolation=cv2.INTER_AREA); hh=src.shape[0]-1
        acc=np.zeros((s.ny,s.nx,3),np.float32); wt=0
        for i in range(n):
            j=(i-(n-1)/2)/max(1,(n-1)/2); w_=math.exp(-j*j*1.6)
            my=hh-((s.yy*s.squash+(sz*34*amp*soft+j*26*smear)*far*(.35+s.yy/420.))/s.ds); mx=(s.xx+shift+(sx*20*amp+j*2.0*smear)*far)/s.ds
            my=np.where(my>hh,2*hh-my,my)
            acc+=w_*cv2.remap(src,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); wt+=w_
        acc/=wt
        fr=np.clip(1.02-(s.yy/(s.h-s.yh))**.8*deep,0,1)[...,None]*refl
        out=acc*fr+BG(*tint)*(1-fr)*(.5+.22*np.clip(sz,-1.5,2.2)[...,None]*amp)
        out+=np.clip(sz*amp-1.25,0,2)[...,None]*BG(60,30,34)*(.25+far[...,None]*.35)*fr
        o=cv2.resize(np.clip(out,0,255).astype(np.uint8),(s.w,(s.ny)*s.ds),interpolation=cv2.INTER_CUBIC)
        return o[:s.h-s.yh]
    pass
def _dm(s,mir,t,amp=1.0,drift=(0.,0.),n=7,smear=1.0,tint=(46,16,18),deep=.62,refl=1.0):
    a,b=s.wv.slopes(t); N=s.wv.n; q=N/s.tile; u=(((s.X+drift[0])*q)%N).astype(np.float32); v=(((s.Z+drift[1]+0*s.X)*q)%N).astype(np.float32)
    A=np.pad(a,((0,2),(0,2)),'wrap'); B=np.pad(b,((0,2),(0,2)),'wrap'); far=np.clip(s.yy/170.,.10,1.); soft=np.clip(1.35-s.yy/620.,.55,1.)
    sx=cv2.remap(A,u,v,cv2.INTER_LINEAR); sz=cv2.remap(B,u,v,cv2.INTER_LINEAR); src=cv2.resize(mir[s.yh:],(s.nx,(s.h-s.yh)//s.ds),interpolation=cv2.INTER_AREA); acc=0; wt=0
    for i in range(n):
        j=(i-(n-1)/2)/max(1,(n-1)/2); w_=math.exp(-j*j*1.6); my=np.abs((s.yy+(sz*34*amp*soft+j*26*smear)*far*(.35+s.yy/420.))/s.ds); mx=(s.xx+(sx*20*amp+j*2.0*smear)*far)/s.ds
        acc=acc+w_*cv2.remap(src,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); wt+=w_
    acc/=wt; fr=np.clip(1.02-(s.yy/(s.h-s.yh))**.8*deep,0,1)[...,None]*refl
    out=acc*fr+BG(*tint)*(1-fr)*(.5+.22*np.clip(sz,-1.5,2.2)[...,None]*amp)+np.clip(sz*amp-1.25,0,2)[...,None]*BG(60,30,34)*(.25+far[...,None]*.35)*fr
    o=cv2.resize(np.clip(out,0,255).astype(np.uint8),(s.w,s.ny*s.ds),interpolation=cv2.INTER_CUBIC); return o[:s.h-s.yh]
Sea.draw_m=_dm
class Sky:
    def __init__(s,yh,seed=4,n=950,cols=('#03030B','#0A0822','#1D1452','#4B34B8'),pos=(0,.45,.8,1),glow='#8B6BFF',ember='#FF8A4A',emb=.35,milky=.55):
        s.yh=yh; r=np.random.RandomState(seed); s.st=[(r.rand()*W,(r.rand()**1.25)*yh*.985,r.rand()**5,r.rand()*6.28,.4+r.rand()*1.3) for _ in range(n)]
        a,sf,cv=surf(); cv.drawRect(skia.Rect.MakeWH(W,yh+2),skia.Paint(Shader=lin((0,0),(0,yh),list(cols),list(pos))))
        m=skia.Matrix(); m.setScale(1.0,.34,W/2,yh)
        cv.drawRect(skia.Rect.MakeWH(W,yh+2),skia.Paint(Shader=rad((W/2,yh),W*1.0,[(glow,.80),(glow,.34),(glow,0)],[0,.35,1],m=m),BlendMode=skia.BlendMode.kPlus))
        m=skia.Matrix(); m.setScale(1.0,.12,W/2,yh)
        cv.drawRect(skia.Rect.MakeWH(W,yh+2),skia.Paint(Shader=rad((W/2,yh),W*.72,[(ember,emb),(ember,emb*.3),(ember,0)],[0,.4,1],m=m),BlendMode=skia.BlendMode.kPlus))
        im=a[...,:3].astype(np.float32)
        if milky>0:
            n1=fbm(480,270,3,6,seed+1); n2=fbm(480,270,7,5,seed+9); yy,xx=np.mgrid[0:480,0:270].astype(np.float32); band=np.exp(-(((xx-150)*.80+(yy-150)*.36)/62)**2)
            mw=np.clip((n1-.36)*2.4,0,1)*band*np.clip(1.25-n2*1.1,0,1); mw=cv2.resize(mw,(W,H),interpolation=cv2.INTER_CUBIC); mw[yh:]=0
            im+=mw[...,None]*BG(118,66,84)*milky
        s.im=np.clip(im,0,255).astype(np.uint8)
    def draw(s,t,star=1.0,dx=0.0,dy=0.0):
        a=np.dstack([s.im,np.full((H,W),255,np.uint8)]); sf=skia.Surface(a,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType); cv=sf.getCanvas()
        for x,y,m,ph,sp in s.st:
            tw_=.72+.28*math.sin(ph+t*sp*2.1); X=(x+dx)%W; Y=y+dy
            if Y<0 or Y>s.yh-4: continue
            al=(.18+.82*m)*tw_*star*clamp((s.yh-Y)/220,.12,1); rr_=.7+1.5*m
            if m>.55: cv.drawCircle(X,Y,rr_*4.5,fill('#A99AFF',al*.22,MaskFilter=blurmask(4),BlendMode=skia.BlendMode.kPlus))
            cv.drawCircle(X,Y,rr_,fill('#F2EEFF' if m<.8 else '#FFE9C9',al))
        return a,cv
def fogtex(seed=11,h=480,w=960): 
    f=fbm(h,w,5,6,seed,.55); return np.clip((f-.38)*2.3,0,1)
_FOG=None
def fog(a,y0,y1,t,alpha,col=(214,150,170),sp=6.,seed=0,scale=1.0):
    """soft mist band drawn into BGR(A) array"""
    global _FOG
    if _FOG is None: _FOG=[fogtex(11),fogtex(23)]
    h=y1-y0; f=_FOG[seed%2]; fh,fw=f.shape; xs=((np.arange(W//2,dtype=np.float32)*2*scale/W*fw*.55+t*sp)%(fw-1)); ys=np.linspace(0,fh-1,h//2,dtype=np.float32)*.8
    m=cv2.remap(f,np.repeat(xs[None],h//2,0),np.repeat(ys[:,None],W//2,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    e=np.clip(np.sin(np.linspace(0,np.pi,h//2,dtype=np.float32)),0,1)[:,None]**1.3; m=cv2.resize(m*e,(W,h),interpolation=cv2.INTER_LINEAR)[...,None]*alpha
    r=a[y0:y1,:,:3].astype(np.float32); a[y0:y1,:,:3]=np.clip(r+(BG(*col)-r)*m,0,255).astype(np.uint8)
