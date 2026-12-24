import vp, pack; vp.use(pack.PB)
from common import *; from bow import Cam
VI='#7A4BFF'; MG='#D63BE8'; AMB='#FFB35A'; HOT='#FFF1DA'; PL='#0A0512'
def bg_plum(k=1.0,cx=540,cy=900,seed=3):
    """near-black plum room with two slow colour fogs"""
    key=('bp',seed); 
    if key not in _C:
        n1=fbm(H//6,W//6,2,5,seed); n2=fbm(H//6,W//6,3,5,seed+8); _C[key]=(cv2.resize(n1,(W+160,H+160),interpolation=cv2.INTER_CUBIC),cv2.resize(n2,(W+160,H+160),interpolation=cv2.INTER_CUBIC))
    return _C[key]
_C={}
WINE=(11,13,58); COP=(10,24,66); LAMP=(46,92,158)      # BGR, read from the slatted wall, the copper edges and the lamp light in his room
def room(t,hor=1000,glow=1.0,col1=WINE,col2=COP,col3=LAMP,cx=540,seed=3,soft=70.):
    """BGR float32 background: near-black brown, a quiet wine haze over the horizon, lamp light lying on it, darker floor"""
    n1,n2=bg_plum(seed=seed); dx,dy=int(80+60*math.sin(t*.11)),int(80+50*math.cos(t*.09)); a=n1[dy:dy+H,dx:dx+W]; b=n2[160-dy:160-dy+H,160-dx:160-dx+W]
    im=np.empty((H,W,3),np.float32); im[:]=(9,8,14); g=np.exp(-((YY-hor)/400)**2)*np.exp(-((XX-cx)/760)**2); g2=np.exp(-((YY-hor)/130)**2)*np.exp(-((XX-cx)/520)**2)
    up=np.clip((hor-YY)/soft+.5,0,1); up=up*up*(3-2*up); g=g*(.40+.60*up); g2=g2*(.34+.66*up); f=glow*(.35+1.15*np.clip(a-.18,0,1)); im+=(g*f)[...,None]*np.array(col1,np.float32)*1.05; im+=(g*np.clip(b-.30,0,1)*glow*2.0)[...,None]*np.array(col2,np.float32); im+=(g2*glow*.40)[...,None]*np.array(col3,np.float32); return im
CREAM=np.array((206,232,255),np.float32); PEACH=np.array((104,186,255),np.float32)
def film(x,k=206.):
    """light adds up like in a camera: bright parts roll off and turn cream like the core of his lamps, never flat yellow"""
    m=x.max(-1,keepdims=True); y=np.where(m>k,k+(255-k)*(1-np.exp(-(m-k)/(255-k))),m); o=np.clip((m-225)/330,0,1)**.8*.92; u=np.clip(o*1.9,0,1); return (x*(y/np.maximum(m,1)))*(1-o)+(PEACH*(1-u)+CREAM*u)*o*(y/255)
def lsurf(): a=np.zeros((H,W,4),np.uint8); a[...,3]=255; s,cv=on(a); return a,s,cv
def bloom(L,amt=(.55,.55,.50),sig=(3,10,34)):
    """light layer (BGR uint8) -> glow float32"""
    s=cv2.resize(L[...,:3],(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); o=np.zeros_like(s)
    for k,q in zip(amt,sig): o+=cv2.GaussianBlur(s,(0,0),q)*k*(1+q*.05)
    return cv2.resize(o,(W,H),interpolation=cv2.INTER_LINEAR)
def comp(bg,L,R=None,hor=None,refl=.42,rb=5,amt=(.55,.55,.50),fade=620.):
    out=bg+L[...,:3].astype(np.float32)+bloom(L,amt)
    if R is not None:
        r=cv2.resize(R[...,:3],(W//2,H//2),interpolation=cv2.INTER_AREA).astype(np.float32); r=cv2.GaussianBlur(r,(0,0),rb/2,sigmaY=rb*1.5); r=cv2.resize(r,(W,H),interpolation=cv2.INTER_LINEAR); m=np.clip(1-(YY-hor)/fade,0,1)*(YY>hor-2) if hor is not None else 1.0
        out+=r*(refl*m)[...,None] if hor is not None else r*refl
    return bgra(np.clip(film(out),0,255).astype(np.uint8))
def seg(cv,cam,p,q,w_,c,a=1.0,core=None,ck=.45):
    P_,z=cam(np.array([p,q],float))
    if z.min()<.35: return None
    k=cam.k/float(z.mean()); W_=max(.7,w_*k); cv.drawLine(*map(float,(*P_[0],*P_[1])),stroke(c,W_,a)); 
    if core: cv.drawLine(*map(float,(*P_[0],*P_[1])),stroke(core,max(.6,W_*ck),a))
    return k
def orb(cv,x,y,r,c=AMB,a=1.0):
    cv.drawCircle(x,y,r*4.2,skia.Paint(Shader=rad((x,y),r*4.2,[(c,.75*a),(c,.22*a),(c,0)],[0,.35,1]),BlendMode=skia.BlendMode.kPlus)); cv.drawCircle(x,y,r,skia.Paint(AntiAlias=True,Shader=rad((x-r*.25,y-r*.3),r*1.5,[('#FFFFFF',a),(HOT,a),(c,a)],[0,.55,1])))
