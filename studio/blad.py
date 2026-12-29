"""Drawn pictures (2D): a sheet to paint on, a sheet of light over it, letters, bodies with light on their edges, mountains, stars. The skill gives the colours and the fonts: SK.tone(F) -> Tone with
bg (4 colours from the light outwards), glow, ink, acc, body, warm, low, f (fonts: large letters, small capitals, slanted), dark, grad (or None)"""
from .plan import *
from .draw import Drawn,Sheet,glaze,shade_of,shoulder
from .sand import people_
import functools,json
from .letters import word as big_,label as lab_
from .turns import soft,circle
from .kit import hand
from . import tex
class Tone:
    def __init__(s,**k): s.grad=None; s.dark=True; s.__dict__.update(k)
R_=np.random.RandomState; GO=bez(.45,.02,.20,1.); EASY=bez(.40,.02,.22,1.); SLOW=bez(.35,.0,.25,1.)
LIVE=(lambda A,B,k:B,.10)      # the way into a picture that begins with him as he is
class Blad:
    """one drawn picture: the canvas, the tone, the times"""
    def __init__(s,F,p,k,mk=None):
        s.F,s.p,s.k,s.tall,s.mk,s.speaker=F,p,k,F.tall,mk,not F.faceless; s.W,s.H=F.W,F.H; s.T=F.sk.tone(F); s.r=np.random.RandomState((F.sd+61*k)%(2**31)); s._b={}; s.ys=None; s.f=p.R['fn'](s,p)
    @property
    def q(s): return min(1.,float(getattr(s.F,'rs',1.) or 1.))
    def sheet(s):
        S=Sheet(int(round(s.W*s.q)),int(round(s.H*s.q)))
        for c in (S.cv,S.lt): c.scale(s.q,s.q)
        return S
    def bg(s,at=(.5,.42),r=1.05,ay=1.,stops=None,key=0,seed=7):
        if (key,at,s.q) not in s._b: s._b[(key,at,s.q)]=glaze(int(round(s.W*s.q)),int(round(s.H*s.q)),stops or [(0.,s.T.bg[0]),(.34,s.T.bg[1]),(.72,s.T.bg[2]),(1.,s.T.bg[3])],at,r,seed,ay)
        return s._b[(key,at,s.q)]
    def out(s,S,bg,glow=.55,wide=.55,gain=1.25):
        im=S.done(bg,glow,wide,gain); return im if s.q==1. else cv2.resize(im,(s.W,s.H),interpolation=cv2.INTER_CUBIC)
    # letters
    def big(s,S,txt,x,y,size,t,t0,maxw,align='c',col=None,shade=None,font=None,grad=None):
        """large letters that come up out of a blur; grad=(top colour, foot colour)"""
        f=font or s.T.f[0]; z=fit(txt,f,size,maxw,-.005); g=grad or (getattr(s.T,'grad',None) if col is None else None); cv=S.cv
        if t<t0-.2: return z
        if g: cv.saveLayer()
        big_(cv,txt,f,z,x,y,t,t0,col or s.T.ink,align,shade=0. if g else (.5 if s.T.dark else 0.) if shade is None else shade)
        if g: cv.drawRect(skia.Rect.MakeLTRB(-200,y-z*1.1,s.W+200,y+z*.4),skia.Paint(Shader=lin((0,y-z*.78),(0,y+z*.05),list(g)),BlendMode=skia.BlendMode.kSrcATop)); cv.restore()
        return z
    def slant(s,S,txt,x,y,size,t,t0,maxw,align='c',col=None):
        """the second voice of the lettering: italic (or the third font of the skill)"""
        f=s.T.f[2] if len(s.T.f)>2 else s.T.f[0]; z=fit(txt,f,size,maxw,-.005); big_(S.cv,txt,f,z,x,y,t,t0,col or s.T.glow,align,shade=.4 if s.T.dark else 0.); return z
    def him(s,S,t,cx,cy,r,z=1.22,al=1.,ring=None):
        """he goes on speaking in a round picture"""
        from .room import _roundfoot
        a=_roundfoot(s.F,s.F.foot(int(round(t*s.F.fps))),z,int(min(900,max(240,2*r*s.q*1.05)))); im=skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType); S.cv.drawImageRect(im,skia.Rect.MakeLTRB(cx-r,cy-r,cx+r,cy+r),skia.SamplingOptions(skia.CubicResampler.Mitchell()),skia.Paint(AntiAlias=True,Alphaf=al))
    def lab(s,S,txt,x,y,t,t0,size=34,align='c',col=None,maxw=900):
        if getattr(s.T,'caps',True) is False: f=s.T.f[1]; big_(S.cv,txt,f,fit(txt,f,size*1.34,maxw),x,y,t,t0,col or s.T.warm,align,shade=.35 if s.T.dark else 0.); return
        z=size*min(1.,maxw/max(1.,tw(txt.upper(),s.T.f[1],size,.24))); lab_(S.cv,txt,x,y,t,t0,col or (s.T.acc if s.T.dark else s.T.body),z,s.T.f[1],align)
    def script(s,S,txt,x,y,size,t,t0,d,maxw,align='c',w=None,col=None):
        """handwriting that is written and shines"""
        St,wd=pen_(txt,size); k=min(1.,maxw/max(1.,wd)); size*=k; St=[q*k for q in St]; wd*=k; x0=x-(wd/2 if align=='c' else wd if align=='r' else 0); u=clamp((t-t0)/d)
        if u<=0: return wd
        L=[max(1e-3,float(np.hypot(*np.diff(q,axis=0).T).sum())) for q in St]; tot=sum(L); go=tot*SOFT(u); P_=skia.Path()
        for q,l in zip(St,L):
            if go<=0: break
            n=len(q) if go>=l else max(2,int(len(q)*go/l)); P_.addPoly([skia.Point(float(a+x0),float(b+y)) for a,b in q[:n]],False); go-=l
        w=w or max(5.,size*.052)
        if s.T.dark: S.lt.drawPath(P_,stroke(col or s.T.glow,w*.62)); S.cv.drawPath(P_,stroke('#FFFFFF',w,.96))
        else: S.cv.drawPath(P_,stroke(col or s.T.body,w))
        return wd
    # bodies
    def rim(s,cv,path,col,al,dx=-5.,dy=-7.,bl=2.2):
        """light on the edges of a body: the body moved a little is taken away from itself"""
        if al<=0: return
        m=skia.Matrix(); m.setTranslate(-dx,-dy); q=skia.Path(path); q.transform(m); d=skia.Op(path,q,skia.PathOp.kDifference_PathOp); cv.save(); cv.clipPath(path,True); cv.drawPath(d,fill(col,al,MaskFilter=bmask(bl))); cv.restore()
    def man(s,S,name,x,y,h,lit=1.,flip_=False,body=None,rimcol=None,side=1,haze=0.,hz=None):
        p=xform(shade_of(name,h,flip_),1,1,x,y); T=s.T; b=body or T.body; top=cmix(b,hz or T.bg[1],haze); S.cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((0,y-h),(0,y),[top,cmix(top,'#000000',.25) if T.dark else top]))); k=h/420.; s.rim(S.cv,p,rimcol or T.warm,lit*.85,-6*k*side,-8*k,max(1.,3.4*k)); s.rim(S.cv,p,'#FFFFFF',lit*.55,-2.4*k*side,-3.2*k,max(.7,1.1*k)); return p
    def ridge(s,seed,base,amp,peaks=(),n=260,rough=1.):
        """a chain of mountains: y over the breadth; peaks=[(x 0..1, height, breadth)]"""
        r=np.random.RandomState(seed); x=np.linspace(0,1,n); y=np.zeros(n)
        for f,a in ((2.1,.34),(4.7,.20),(9.3,.11),(19.,.060),(41.,.032),(83.,.018)): y+=a*rough*np.interp(x*f+r.rand()*9,np.arange(200),r.rand(200)*2-1)
        y=y*amp
        for px,ph,pb in peaks: d=np.abs(x-px)/pb; y=np.maximum(y,0*y)+ph*np.maximum(0,1-d)**1.15*(1+.10*np.sin(x*90+seed)*np.minimum(1,d*3))
        return np.c_[x*s.W,base-y]
def _fillpoly(q,bottom): p=skia.Path(); p.addPoly([skia.Point(float(a),float(b)) for a,b in q]+[skia.Point(float(q[-1][0]),bottom),skia.Point(float(q[0][0]),bottom)],True); return p
def sheet_(F,R,k):
    p=R[0]
    def mk(): mk.d=Blad(F,p,k,mk); return Drawn(F,mk.d.f)
    y0=1690. if F.tall else 1000.; mk.live=bool(p.R.get('live')); mk.him=False; mk.back=1.05 if mk.live else (F.sk.into[1] if isinstance(F.sk.into,tuple) else 1.2); mk.y=lambda t:(getattr(mk,'d',None) and mk.d.ys) or y0; return mk
def _stars(B,S,t,n=150,hmax=.62,seed=4,a=1.):
    r=np.random.RandomState(seed)
    for i in range(n): x,y,z,f=r.rand()*B.W,r.rand()*B.H*hmax,.8+1.9*r.rand()**3,r.rand(); S.lt.drawCircle(x,y,z,fill('#FFFFFF',a*(.35+.5*f)*(.8+.2*math.sin(t*(1+2*f)+i))*(1-.75*(y/(B.H*hmax))**2)))
def cmixs(a,b,k): A,B_=[int(a[i:i+2],16) for i in (1,3,5)],[int(b[i:i+2],16) for i in (1,3,5)]; return '#%02X%02X%02X'%tuple(int(round(x+(y-x)*k)) for x,y in zip(A,B_))
def _photo(B,f,cv,x,y,w,h,k):
    """his living picture inside a frame: k=0 the whole film picture … 1 he fills the frame, never cut at the face"""
    F=B.F; W,H=F.W,F.H; fx,fy=F.face; z=max(w/W,h/H)*mix(1.,1.10,k); X=clamp(x+w/2-fx*z,x+w-W*z,x); Y=clamp(y+h*mix(fy/H,.40,k)-fy*z,y+h-H*z,y); im=skia.Image.fromarray(np.ascontiguousarray(np.dstack([f,np.full(f.shape[:2],255,np.uint8)])),colorType=skia.kBGRA_8888_ColorType); cv.save(); cv.translate(X,Y); cv.scale(z,z); cv.drawImage(im,0,0,skia.SamplingOptions(skia.CubicResampler.Mitchell())); cv.restore()
def _live(B,p,t,d=1.35):
    """0 he fills the film … 1 he is in the picture"""
    m=B.mk; a=1. if m.go_in else P(t,p.t0+.03,d,GO); b=0. if m.go_out else P(t,m.t1-d-.04,d,GO); return a*(1-b)
def _frame(B,t,k): F=B.F; n=int(round(t*F.fps)); a=F.foot(n); return a if k>=1 else cv2.addWeighted(F.full(n),1-min(1.,k*1.6),a,min(1.,k*1.6),0) if k<.625 else a
def oval_(cx,cy,a,b): p=skia.Path(); p.addOval(skia.Rect.MakeLTRB(cx-a,cy-b,cx+a,cy+b)); return p
def rrp(x,y,w,h,r): p=skia.Path(); p.addRRect(rr(x,y,w,h,r)); return p
def warm_(F,own,i=0,keep=.6):
    """the person's colour for the warm light, if it is a warm colour; else the skill's own"""
    if not F.two: return own
    L,C_,h=lch(F.two[min(i,len(F.two)-1)]); return F.tint(own,i,keep) if C_>.04 and (h<108 or h>335) else own
def cold_(F,own,i=0,keep=.6):
    """the same for a cold light"""
    if not F.two: return own
    q=[c for c in F.two if lch(c)[1]>.03 and 150<lch(c)[2]<315]; return F.tint(own,F.two.index(q[0]),keep) if q else own
def pen_(txt,size):
    """handwriting as strokes that begin at x=0, and its true breadth (the tails of the letters too)"""
    St,wd=hand(txt,size); Q=[q for q in St if len(q)]
    if not Q: return St,wd
    lo=min(float(q[:,0].min()) for q in Q); hi=max(float(q[:,0].max()) for q in Q); return [q-[lo,0] for q in St],max(1.,hi-lo)
def talk(F,t):
    """0..1: is something being said at second t"""
    v=0.
    for w in F.words:
        if w['b']<t-.4: continue
        if w['a']>t+.4: break
        v=max(v,min(1.,1-max(w['a']-t,t-w['b'],0.)/.18) if max(w['a']-t,t-w['b'],0.)<.18 else 0.)
    return v
def wave(F,t,u):
    """the line of a voice over u (0..1): quiet when nobody speaks"""
    e=.18+.82*talk(F,t); return e*(np.sin(u*13.5+t*2.3)*.55+np.sin(u*33.5-t*3.7)*.30+np.sin(u*76.+t*5.9)*.15)
def mirror(S,hor,al=.35,fade=.34,blur=5):
    """what shines above the line `hor` (pixels of the sheet) lies in the dark floor below it"""
    S.sa.flushAndSubmit(); S.sb.flushAndSubmit(); h=S.H; n=min(hor,h-hor)
    if n<8: return
    for a in (S.b,): L=a[hor-n:hor,:,:3][::-1].astype(np.float32); L=cv2.GaussianBlur(cv2.resize(L,(S.W//3,max(2,n//3)),interpolation=cv2.INTER_AREA),(0,0),blur/3+.4,sigmaY=blur*1.6/3+.4); L=cv2.resize(L,(S.W,n),interpolation=cv2.INTER_LINEAR); m=(np.clip(1-np.arange(n)/(fade*h),0,1)*al)[:,None,None]; a[hor:hor+n,:,:3]=np.clip(a[hor:hor+n,:,:3]+L*m,0,255).astype(np.uint8)
