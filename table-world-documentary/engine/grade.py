# grade.py - the finishing look, measured on the reference video: deep blacks with a trace of teal, warm cream highlights, full reds, soft filmic shoulder
import numpy as np, cv2
_v={}
def _vig(H,W,k):
    if (H,W) not in _v: yy,xx=np.mgrid[0:H,0:W].astype(np.float32); _v[(H,W)]=np.clip(np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2)*.92)-.30,0,1.2)**2
    return 1-k*_v[(H,W)]
def grade(x,ev=1.,wb=(1.,1.,1.),bloom=.16,thr=.75,halo=(1.,.62,.36),toe=.008,con=1.30,piv=.36,sat=1.08,sh=(-.012,.004,.008),hi=(1.012,1.,.965),mid=(1.,1.,1.),vig=.34,grain=.0045,seed=0,sharp=.16,black=.004,shs=1.):
    H,W=x.shape[:2]; x=np.maximum(x,0)*ev*np.asarray(wb,np.float32)
    # bright parts bleed a little, warmer the further they spread (halation)
    q=cv2.resize(np.minimum(np.maximum(x-thr,0),10),(W//4,H//4),interpolation=cv2.INTER_AREA); f=W/960.; a=cv2.GaussianBlur(q,(0,0),1.4*f); b=cv2.GaussianBlur(q,(0,0),5*f); c=cv2.GaussianBlur(q,(0,0),16*f); g=a*.45+(b*.35+c*.30)*np.asarray(halo,np.float32); x=x+cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)*bloom*4
    # black point, then the filmic curve per channel
    x=np.maximum(x-toe*np.exp(-x/ (toe*6)),0); y=x*.62; y=np.clip(y*(2.51*y+.03)/(y*(2.43*y+.59)+.14),0,1); y=np.where(y<.0031308,y*12.92,1.055*np.power(np.maximum(y,1e-8),1/2.4)-.055).astype(np.float32)
    # contrast around the pivot, smooth at both ends
    y=np.where(y<piv,piv*np.power(np.maximum(y,1e-6)/piv,con),1-(1-piv)*np.power(np.maximum(1-y,1e-6)/(1-piv),con)).astype(np.float32)
    l=(y@np.array([.2126,.7152,.0722],np.float32))[...,None]; ws=1-np.clip(l/.38,0,1); ws=ws*ws*(3-2*ws); wh=np.clip((l-.38)/.50,0,1); wh=wh*wh*(3-2*wh); wm=1-ws-wh
    y=y*(ws+wm*np.asarray(mid,np.float32)+wh*np.asarray(hi,np.float32))+np.asarray(sh,np.float32)*ws*shs*np.clip(l/.06,0,1)
    l=(y@np.array([.2126,.7152,.0722],np.float32))[...,None]; y=l+(y-l)*sat
    if sharp>0: y=y+(y-cv2.GaussianBlur(y,(0,0),1.1*W/1280))*sharp
    y=(y*(1-black)+black*.55*np.array([.86,1.02,1.0],np.float32))*_vig(H,W,vig)[...,None]
    if grain>0: n=np.random.default_rng(seed).normal(0,1,(H,W,1)).astype(np.float32); y=y+n*grain*(.45+1.1*np.clip(l*(1-l)*4,0,1))
    return (np.clip(y,0,1)*255+.5).astype(np.uint8)

# ---------------------------------------------------------------- the colour of a whole film: one look, taken for every 3D part (s.look or "look" in the plan)
LOOKS=dict(
 film=dict(),                                                                                                                          # the plain finish: deep blacks, warm lights
 teal=dict(sat=.70,wb=(1.03,1.,.94),sh=(-.022,.006,.014),hi=(1.02,1.,.95),mid=(1.01,1.,.985),bloom=.24,con=1.26,vig=.44,mist=.20),       # cold modern crime: grey-green shadows, pale brown skin, little colour
 seventies=dict(sat=1.22,wb=(1.07,1.,.86),sh=(.010,.002,-.012),hi=(1.03,1.,.90),mid=(1.03,1.,.94),bloom=.30,thr=.62,con=1.22,vig=.30,mist=.26),   # old colour film: yellow lights, orange and green, soft glow
 bluenight=dict(sat=1.05,wb=(.90,.98,1.22),sh=(-.012,.000,.026),hi=(.99,1.,1.02),mid=(.98,1.,1.04),bloom=.30,con=1.24,vig=.42,mist=.24),
 amber=dict(sat=1.08,wb=(1.12,1.,.78),sh=(.004,.000,-.006),hi=(1.03,1.,.90),mid=(1.02,1.,.95),bloom=.26,con=1.26,vig=.38,mist=.20),      # old times by lamp light and low sun
 dust=dict(sat=.88,wb=(1.06,1.,.88),sh=(.012,.006,-.004),hi=(1.02,1.,.93),mid=(1.02,1.,.97),bloom=.20,con=1.14,vig=.30,mist=.24),        # desert, pale and dry
 bw=dict(sat=0.,wb=(1.,1.,1.),sh=(0,0,0),hi=(1.01,1.,.985),mid=(1.,1.,1.),bloom=.28,con=1.34,vig=.46,mist=.22,grain=.010))              # looking back: black and white
def mist(x,k,W):   # the soft veil of a mist filter on the lens: light parts breathe out
    q=cv2.resize(x,(max(8,W//8),max(8,x.shape[0]*max(8,W//8)//W)),interpolation=cv2.INTER_AREA); a=cv2.GaussianBlur(q,(0,0),q.shape[1]/90.); b=cv2.GaussianBlur(q,(0,0),q.shape[1]/28.); g=cv2.resize(a*.6+b*.4,(W,x.shape[0]),interpolation=cv2.INTER_LINEAR); return x*(1-k*.55)+g*k*.75
def calm(x,at=1.05,k=.80):   # places that a lamp or the sun has burnt out come down again, softly and with their edges (like a hand that holds the light back)
    H,W=x.shape[:2]; q=cv2.resize(x,(160,max(8,160*H//W)),interpolation=cv2.INTER_AREA); l=np.log(q@np.array([.2126,.7152,.0722],np.float32)+.02).astype(np.float32); b=cv2.bilateralFilter(l,9,1.1,4.); e=np.maximum(b-np.log(at),0); g=np.exp(-k*e*e/(e+.35)); return x*cv2.resize(cv2.GaussianBlur(g,(0,0),1.),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
def finish(x,look=None,**k):   # a 3D picture: the hour of the day gives brightness, contrast and edges (k), the look of the film gives the colours
    if look and look not in LOOKS: raise SystemExit(f"look '{look}'? There are: "+' '.join(LOOKS))
    L=dict(LOOKS[look or 'film']); m=L.pop('mist',k.pop('mist',.10)); k.pop('mist',None); x=calm(np.maximum(x,0)*k.pop('ev',1.)); x=mist(x,m,x.shape[1]) if m else x; return grade(x,**{**L,**k,**{a:L[a] for a in ('sat','wb','sh','hi','mid','bloom','thr') if a in L}})
