"""Ways from one picture to the next: f(A,B,k) -> picture, k 0..1. Use them in F.shoot(place,t0,t1,…,wet=(turn,turn)) for a place that does not begin on a screen in the space.
Choose ONE or two for a film, the ones that belong to its world (blinds in an office, curtains on a stage, water at the sea). The seconds come from F.shoot(…,wet=…,turn=.9)."""
from .film import *
from . import film as _film
def _m(A,B,m,add=None):
    m=np.clip(m,0,1).astype(np.float32); m=m[...,None] if m.ndim==2 else m; o=A.astype(np.float32)*(1-m)+B.astype(np.float32)*m
    if add is not None: o+=add
    return cv2.convertScaleAbs(np.maximum(o,0))
def _yx(A): h,w=A.shape[:2]; return np.mgrid[0:h,0:w].astype(np.float32)
_C={}
def _grid(A):
    if A.shape[:2] not in _C: _C.clear(); y,x=_yx(A); _C[A.shape[:2]]=(y/A.shape[0],x/A.shape[1])
    return _C[A.shape[:2]]
def light(deg=20.,col='#FFE9C8',wide=.10,strong=1.):
    """a blade of light walks over the picture, behind it is the new one"""
    c=bgr(col)
    def f(A,B,k): y,x=_grid(A); a=math.radians(deg); s=A.shape[0]/A.shape[1]; q=(x-.5)*math.cos(a)+(y-.5)*s*math.sin(a); r=.5*(abs(math.cos(a))+s*abs(math.sin(a))); p=mix(-r-3*wide,r+3*wide,k); d=(q-p)/wide; g=np.exp(-(d/.55)**2)*.9+np.exp(-(d/1.6)**2)*.35; return _m(A,B,.5-d*2.2,(g*strong)[...,None]*c*.95)
    return f
def dark(cols=1,seed=1,soft=.25):
    """lamp after lamp goes out, then the new place is lit the same way"""
    def f(A,B,k): y,x=_grid(A); i=np.floor(x*cols)/max(1,cols) if cols>1 else x*0; o=np.random.RandomState(seed).permutation(cols)[(np.floor(x*cols).clip(0,cols-1)).astype(int)]/max(1,cols-1) if cols>1 else y; a=1-sstep(o*.7,o*.7+.3,np.float32(k*2.*1.05)); b=sstep(o*.7,o*.7+.3,np.float32((k*2.-1.)*1.10)); P_=A if k<.5 else B; return cv2.convertScaleAbs(P_.astype(np.float32)*((a if k<.5 else b)[...,None]))
    return f
def blinds(n=11,tall=False,delay=.45):
    """slats that turn: on their back is the new picture"""
    def f(A,B,k):
        h,w=A.shape[:2]; o=np.zeros_like(A); L=w if tall else h
        for i in range(n):
            a,b=int(i*L/n),int((i+1)*L/n); q=clamp((k*(1+delay)-delay*i/max(1,n-1))); q=smooth(q); P_=A if q<.5 else B; c=abs(math.cos(math.pi*q)); m=max(1,int((b-a)*c)); s=P_[:,a:b] if tall else P_[a:b]; s=cv2.resize(s,(m,h) if tall else (w,m),interpolation=cv2.INTER_AREA); s=cv2.convertScaleAbs(s,alpha=.35+.65*c); j=a+(b-a-m)//2
            if tall: o[:,j:j+m]=s
            else: o[j:j+m]=s
        return o
    return f
def iris(at=(.5,.42),col='#FFFFFF',edge=.010,blades=0):
    """an eye that opens around a point"""
    def f(A,B,k):
        y,x=_grid(A); s=A.shape[0]/A.shape[1]; X,Y=x-at[0],(y-at[1])*s; d=np.hypot(X,Y); R=math.hypot(max(at[0],1-at[0]),max(at[1],1-at[1])*s)
        if blades: an=np.arctan2(Y,X)+k*1.4; q=2*math.pi/blades; an=np.mod(an,q)-q/2; d=d*np.cos(an)/math.cos(q/2)
        r=R*1.06*k**1.25; return _m(A,B,(r-d)/edge*.5+.5,(np.exp(-((d-r)/(edge*1.6))**2)*.8*math.sin(math.pi*clamp(k)))[...,None]*bgr(col))
    return f
def burn(col='#FF9A3C',seed=4,at=(.5,1.),wide=.05):
    """an edge that glows eats the picture. Only between places where nobody's face is seen: a face must never burn"""
    def f(A,B,k): y,x=_grid(A); s=A.shape[0]/A.shape[1]; h,w=A.shape[:2]; n=cv2.resize(tex.fb(256,sc=5,oc=6,seed=seed,gain=.56),(w,h),interpolation=cv2.INTER_CUBIC); d=np.hypot(x-at[0],(y-at[1])*s)/math.hypot(max(at[0],1-at[0]),max(at[1],1-at[1])*s); q=k*1.5-(d*.75+(n-.5)*.75+.12); m=np.clip(q/.012,0,1); g=np.exp(-(np.maximum(q,0)/wide)**1.1)*(q>0)+np.exp(-(q/.010)**2)*.6; dk=1-.8*np.exp(-(np.minimum(q,0)/.035)**2)*(q<=0); return _m(cv2.convertScaleAbs(A.astype(np.float32)*dk[...,None]),B,m,g[...,None]*bgr(col)*1.3*min(1.,6*k)*min(1.,6*(1-k)))
    return f
def panels(n=5,tall=True,seed=2,gap=0):
    """the picture is made of boards that slide away one after another"""
    r=np.random.RandomState(seed); o=r.permutation(n)/max(1,n-1); d=[1 if i%2 else -1 for i in range(n)]
    def f(A,B,k):
        h,w=A.shape[:2]; O=B.copy()
        for i in range(n):
            q=glide(clamp(k*1.6-.6*o[i])); L=w if tall else h; a,b=int(i*L/n),int((i+1)*L/n); s=int(q*(h if tall else w)*1.02)
            if tall:
                if s<h: (O.__setitem__((slice(0,h-s),slice(a,b)),A[s:,a:b]) if d[i]<0 else O.__setitem__((slice(s,h),slice(a,b)),A[:h-s,a:b]))
            elif s<w: (O.__setitem__((slice(a,b),slice(0,w-s)),A[a:b,s:]) if d[i]<0 else O.__setitem__((slice(a,b),slice(s,w)),A[a:b,:w-s]))
        return O
    return f
def through(at=(.5,.42),far=5.):
    """the camera flies into a point of the picture and comes out in the new one"""
    def f(A,B,k):
        h,w=A.shape[:2]; X,Y=at[0]*w,at[1]*h; e=k*k*(3-2*k); z=math.exp(math.log(far)*e); a=cv2.warpAffine(A,np.float32([[z,0,X-X*z],[0,z,Y-Y*z]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); y=1/math.exp(math.log(2.2)*(1-e)); y=max(y,.02); b=cv2.warpAffine(B,np.float32([[1/y,0,X-X/y],[0,1/y,Y-Y/y]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); s=math.sin(math.pi*k)
        def rush(p):      # sixteen pictures between two frames: a soft blur towards the point, no double picture
            for q in (.08,.04,.02,.01): g=q*s; p=cv2.addWeighted(p,.5,cv2.warpAffine(p,np.float32([[1+g,0,-X*g],[0,1+g,-Y*g]]),(w,h),borderMode=cv2.BORDER_REPLICATE),.5,0)
            return p
        if s>.05: a,b=(rush(a) if k<.66 else a),(rush(b) if k>.34 else b)
        return mix8(a,b,smooth((k-.35)/.3))
    return f
def _defocus(A,r):
    """out of focus by r pixels, cheap"""
    if r<.6: return A
    h,w=A.shape[:2]
    if r<5: return cv2.GaussianBlur(A,(0,0),r)
    d=2 if r<11 else 4; return cv2.resize(cv2.GaussianBlur(cv2.resize(A,(w//d,h//d),interpolation=cv2.INTER_AREA),(0,0),r/d),(w,h),interpolation=cv2.INTER_CUBIC)
def soft(r=20.):
    """only between two places, never from or to the speaker, at most twice in a film with a speaker: the old picture loses its focus, the new one finds it. Never two sharp pictures on top of each other. Give it .9 to 1.3 seconds"""
    e=bez(.40,.0,.45,1.)
    def f(A,B,k): a=e(clamp(k/.62)); b=1-e(clamp((k-.38)/.62)); return mix8(_defocus(A,r*a),_defocus(B,r*b),smooth((k-.22)/.56))
    return f
def lens(r=24.,boost=5.):
    """the calm way for a film full of lamps: a lens that turns out of focus and back. Every light opens into a round disc. Give it 1 to 1.3 seconds"""
    e=bez(.40,.0,.45,1.); L8=(np.arange(256)/255.)**2.3
    def disc(A,q):
        if q<.8: return A
        h,w=A.shape[:2]; d=1 if q<2.4 else 2 if q<7 else 4; a=cv2.resize(A,(w//d,h//d),interpolation=cv2.INTER_AREA) if d>1 else A; x=L8.astype(np.float32)[a]; m=x.max(-1,keepdims=True); x=x*(1+boost*min(1.,q/9.)*m*m); R_=q/d; n=int(math.ceil(R_)); y_,x_=np.mgrid[-n:n+1,-n:n+1]; K=np.clip(R_+.5-np.hypot(x_,y_),0,1).astype(np.float32); y=cv2.filter2D(x,-1,K/K.sum(),borderType=cv2.BORDER_REPLICATE); y/=np.maximum(1.,y.max(-1,keepdims=True)); o=np.power(np.clip(y,0,1),1/2.3)*255; o=cv2.resize(o,(w,h),interpolation=cv2.INTER_CUBIC) if d>1 else o; return np.clip(o+.5,0,255).astype(np.uint8)
    def f(A,B,k): a=e(clamp(k/.64)); b=1-e(clamp((k-.36)/.64)); return mix8(disc(A,r*a),disc(B,r*b),smooth((k-.20)/.60))
    return f
def circle(at=(540,960),col='#FFF2E4',edge=11.):
    """the next picture opens as a circle out of a round thing in this one (a cup, a coin, a lamp, a wheel): at = its middle in pixels. Give it 1.2 to 1.5 seconds. Good for a face too: nothing is blurred"""
    e=bez(.50,.02,.40,1.)
    def f(A,B,k):
        A,B=np.asarray(A),np.asarray(B); H,W=A.shape[:2]; X,Y=at; R=max(math.hypot(a-X,b-Y) for a in (0,W) for b in (0,H))+90; r=R*e(clamp(k)); y,x=_yx(A); d=np.hypot(x-X,y-Y); m=np.clip(r-d+.5,0,1)[...,None]; g=np.clip(edge-np.abs(d-r-edge*.5)+.5,0,1)*np.clip(r/40.,0,1); s=np.exp(-np.maximum(d-r,0)/60.)*(d>r)*.30*np.clip(r/80.,0,1); o=A.astype(np.float32)*(1-s[...,None])*(1-m)+B.astype(np.float32)*m; g=g[...,None]; return cv2.convertScaleAbs(o*(1-g)+bgr(col)*g)
    return f
TURNS=dict(circle=circle,soft=soft,lens=lens,light=light,dark=dark,blinds=blinds,iris=iris,burn=burn,panels=panels,through=through)
__all__=list(TURNS)+['TURNS']
