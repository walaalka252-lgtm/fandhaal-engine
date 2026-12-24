"""Drawn pictures: designed, luminous, flat or in layers. No room, no table: a picture that is made for one sentence.
F.shoot(lambda:Drawn(F,paint),t0,t1,y): paint(t) -> b,g,r of the whole film picture. Inside: a Sheet = what is painted (cv) + what shines (lt); sheet.done(background) puts them together with glow.
units: pixels of the film (1080 x 1920 or 1920 x 1080), y down."""
from .film import *
from .sand import people_
class Drawn:
    """a picture painted by a function of time"""
    def __init__(s,film,paint): s.film,s.paint=film,paint; s.him=None; s.lamps=(); s.items=(); s.near_=(1.34,.31); s.zoom=lambda t:0.; s.over=None
    def eye(s,t): return None
    def picture(s,t): return s.paint(t)
class Sheet:
    """cv: paint on it. lt: light on it (it is added and glows). done(bg,glow,wide) -> picture"""
    def __init__(s,W,H): s.W,s.H=W,H; s.a=np.zeros((H,W,4),np.uint8); s.b=np.zeros((H,W,4),np.uint8); s.sa,s.cv=on(s.a); s.sb,s.lt=on(s.b)
    def both(s): return (s.cv,s.lt)
    def save(s): s.cv.save(); s.lt.save()
    def restore(s): s.cv.restore(); s.lt.restore()
    def move(s,x,y,rot=0.,k=1.):
        for c in (s.cv,s.lt): c.translate(x,y); rot and c.rotate(rot); k!=1. and c.scale(k,k)
    def soft(s,sig):
        """everything painted so far goes out of focus"""
        s.sa.flushAndSubmit(); s.sb.flushAndSubmit(); q=max(1,int(sig/2.2))
        for a in (s.a,s.b): t=cv2.resize(a,(s.W//q,s.H//q),interpolation=cv2.INTER_AREA) if q>1 else a.copy(); t=cv2.GaussianBlur(t,(0,0),sig/q); a[:]=cv2.resize(t,(s.W,s.H),interpolation=cv2.INTER_LINEAR) if q>1 else t
    def done(s,bg,glow=.55,wide=.55,gain=1.25,vig=.0):
        s.sa.flushAndSubmit(); s.sb.flushAndSubmit(); L=s.b[...,:3]; q=cv2.resize(L,(s.W//4,s.H//4),interpolation=cv2.INTER_AREA).astype(np.float32); g=cv2.GaussianBlur(q,(0,0),2.2)*glow+cv2.GaussianBlur(q,(0,0),7.)*glow*.8; r=cv2.resize(q,(s.W//16,s.H//16),interpolation=cv2.INTER_AREA); g+=cv2.resize(cv2.GaussianBlur(r,(0,0),7.)*wide+cv2.GaussianBlur(r,(0,0),20.)*wide*.7,(s.W//4,s.H//4),interpolation=cv2.INTER_CUBIC)
        a=s.a[...,3:4].astype(np.float32)/255; o=bg.astype(np.float32)*(1-a)+s.a[...,:3]; o+=cv2.resize(g,(s.W,s.H),interpolation=cv2.INTER_LINEAR); o+=L*gain; return shoulder(o)
def shoulder(o,at=176.):
    """bright things melt into white softly"""
    m=o.max(-1,keepdims=True); h=np.maximum(m-at,0); w=255-at; n=at+w*(1-np.exp(-h/(w*1.15))); k=np.where(m>at,n/np.maximum(m,1e-3),1.); o=o*k; y=np.clip((m-430)/900,0,1)*.8; o=o+(n-o)*np.where(m>at,y,0); return np.clip(o+.5,0,255).astype(np.uint8)
def glaze(W,H,stops,at=(.5,.5),r=1.,seed=None,ay=1.):
    """a soft background: colours from the middle outwards (float, without steps)"""
    y,x=np.mgrid[0:H,0:W].astype(np.float32); d=np.hypot((x-at[0]*W)/W,(y-at[1]*H)/W*ay)/r; o=np.zeros((H,W,3),np.float32); p=np.linspace(0,1,len(stops)) if not isinstance(stops[0],tuple) else [q[0] for q in stops]; c=[bgr(q[1] if isinstance(q,tuple) else q) for q in stops]
    for i in range(3): o[...,i]=np.interp(d,p,[q[i] for q in c])
    if seed is not None: o*=(.93+.14*cv2.resize(tex.fb(256,sc=5,oc=4,seed=seed),(W,H),interpolation=cv2.INTER_CUBIC))[...,None]
    return o+np.random.RandomState(3).rand(H,W,1).astype(np.float32)*1.2-.6
def ember(h):
    """the colour of a wire that gets hot: 0 dark red … 1 white yellow -> '#rrggbb'"""
    c=((0.,'#1C0A06'),(.18,'#5E1405'),(.38,'#C23A0A'),(.58,'#FF7A1E'),(.8,'#FFB658'),(1.,'#FFE9BE')); h=clamp(h)
    for (a,p),(b,q) in zip(c,c[1:]):
        if h<=b: return cmix(p,q,(h-a)/(b-a))
    return c[-1][1]
def arctext(cv,txt,font,size,cx,cy,r,mid,paint,track=.12,down=True):
    """letters on a circle; mid = degrees of the middle (90 = below); down: read from left to right along the lower side"""
    x=[(tw(txt[:i],font,size) if i else 0.)+track*size*i for i in range(len(txt)+1)]; W_=x[-1]-track*size
    for i,c in enumerate(txt):
        m=(x[i]+tw(c,font,size)/2-W_/2)/r; a=math.radians(mid)-m if down else math.radians(mid)+m; cv.save(); cv.translate(cx+r*math.cos(a),cy+r*math.sin(a)); cv.rotate(math.degrees(a)-90 if down else math.degrees(a)+90); cv.drawPath(tpath(c,font,size,0,size*.35 if down else size*.35,'c'),paint); cv.restore()
def slide(dy=1.,dx=0.,smear=1.):
    """a turn: the camera travels up (dy=1: the old picture leaves downwards) or sideways; f(A,B,k)"""
    def f(A,B,k):
        h,w=A.shape[:2]; e=bez(.62,.02,.28,1)(k); e2=bez(.62,.02,.28,1)(min(1,k+.012)); v=abs(e2-e)/.012; X,Y=int(round(dx*w*e)),int(round(dy*h*e)); O=np.zeros_like(A)
        def put(I,x,y):
            x0,x1,y0,y1=max(0,x),min(w,x+w),max(0,y),min(h,y+h)
            if x1>x0 and y1>y0: O[y0:y1,x0:x1]=I[y0-y:y1-y,x0-x:x1-x]
        put(A,X,Y); put(B,X-int(dx*w),Y-int(dy*h)); n=int(min(70,v*22*smear))|1
        if n>3: O=cv2.blur(O,(1,n)) if dy else cv2.blur(O,(n,1))
        return O
    return f
def shade_of(name,h,flip_=False):
    """a standing person as a path, h pixels high, feet at 0,0 (names: m0-m4 men, w0-w3 women in long dress and scarf, k0-k2 children)"""
    q=skia.Path(); [q.addPoly([skia.Point(float(x)*(-1 if flip_ else 1),float(-y)) for x,y in p],True) for p in people_()[name]]; b=q.getBounds(); return xform(q,h/b.height(),h/b.height(),0,0)
