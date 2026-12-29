"""Drawing core: frame size, easing, colour, text, paths, light. Everything is a pure function of time."""
import ctypes, functools, gzip, json, math, os, re
import cv2, numpy as np, skia, uharfbuzz as hb
HERE=os.path.dirname(os.path.abspath(__file__)); AS=os.path.join(os.path.dirname(HERE),'assets')
class G: W=1080; H=1920; S=1.0
def setup(w,h):
    """frame size in pixels; S = 1 when the short side is 1080"""
    G.W,G.H=int(w),int(h); G.S=min(w,h)/1080.; G.TALL=h>w
    G.YY,G.XX=np.mgrid[0:G.H,0:G.W].astype(np.float32); G.q=4; G.qh,G.qw=G.H//4,G.W//4; y,x=np.mgrid[0:G.qh,0:G.qw].astype(np.float32); G.qx,G.qy=(x+.5)/G.qw,(y+.5)/G.qh; G.ax=G.W/min(w,h); G.ay=G.H/min(w,h); _GR.clear(); _N.clear()
_GR={}; _N={}
# ---- easing
def bez(x1,y1,x2,y2):
    def f(x):
        if x<=0: return 0.0
        if x>=1: return 1.0
        t=x
        for _ in range(8):
            a=3*(1-t)**2*t*x1+3*(1-t)*t*t*x2+t**3-x; d=3*(1-t)**2*x1+6*(1-t)*t*(x2-x1)+3*t*t*(1-x2)
            if abs(d)<1e-6: break
            t=min(1,max(0,t-a/d))
        return 3*(1-t)**2*t*y1+3*(1-t)*t*t*y2+t**3
    return f
ENTER=bez(.22,.8,.36,1); SOFT=bez(.60,.02,.32,1); INOUT=bez(.50,.02,.24,1); DRIFT=bez(.45,.05,.55,.95)
def LIN(x): return min(1.0,max(0.0,x))
def P(t,t0,d,e=ENTER): return e((t-t0)/d) if d>0 else float(t>=t0)
def mix(a,b,k): return a+(b-a)*k
def clamp(x,a=0.,b=1.): return a if x<a else b if x>b else x
def smooth(x): x=clamp(x); return x*x*(3-2*x)
def sstep(a,b,x): v=np.clip((x-a)/(b-a),0,1); return v*v*(3-2*v)
# ---- colour: OKLCH
def srgb2lin(c): c=np.asarray(c,np.float64); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def lin2srgb(c): c=np.clip(c,0,None); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
_M1=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]]); _M2=np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.4657825120,-.4886176230]]); _I1=np.linalg.inv(_M1); _I2=np.linalg.inv(_M2)
def rgb2lch(rgb):
    """...,3 in 0..1 -> L 0..1, C, h degrees"""
    q=np.cbrt(srgb2lin(rgb)@_M1.T)@_M2.T; return np.stack([q[...,0],np.hypot(q[...,1],q[...,2]),np.degrees(np.arctan2(q[...,2],q[...,1]))%360],-1)
def lch2rgb(L,C,h):
    """in gamut: the chroma gives way, never the lightness or the hue"""
    a,b=math.cos(math.radians(h)),math.sin(math.radians(h)); f=lambda c:((np.array([L,c*a,c*b])@_I2.T)**3)@_I1.T
    if f(C).min()<-1e-4 or f(C).max()>1.0001:
        lo,hi=0.,C
        for _ in range(18):
            m=(lo+hi)/2; v=f(m); lo,hi=(m,hi) if v.min()>=-1e-4 and v.max()<=1.0001 else (lo,m)
        C=lo
    return np.clip(lin2srgb(np.clip(f(C),0,1)),0,1)
def hx(L,C,h): r=lch2rgb(clamp(L),max(0,C),h); return '#%02X%02X%02X'%tuple(int(round(v*255)) for v in r)
def rgb(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)
def bgr(h): return rgb(h)[::-1].copy()
def C4(h,a=1.0): r=rgb(h)/255; return skia.Color4f(float(r[0]),float(r[1]),float(r[2]),float(clamp(a)))
def cmix(h1,h2,k): r=rgb(h1)*(1-k)+rgb(h2)*k; return '#%02X%02X%02X'%tuple(int(round(v)) for v in r)
def fill(c,a=1.0,**k): return skia.Paint(Color4f=C4(c,a),AntiAlias=True,**k)
def stroke(c,w,a=1.0,cap='round',**k): return skia.Paint(Color4f=C4(c,a),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=float(w),StrokeCap={'round':skia.Paint.kRound_Cap,'butt':skia.Paint.kButt_Cap}[cap],StrokeJoin=skia.Paint.kRound_Join,**k)
def bmask(s): return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,float(max(.1,s)))
def _cs(cols): return [C4(*(c if isinstance(c,tuple) else (c,1))).toColor() for c in cols]
def lin(p0,p1,cols,pos=None): return skia.GradientShader.MakeLinear([skia.Point(*map(float,p0)),skia.Point(*map(float,p1))],_cs(cols),pos)
def rad(c,r,cols,pos=None): return skia.GradientShader.MakeRadial(skia.Point(*map(float,c)),float(r),_cs(cols),pos)
PLUS=skia.BlendMode.kPlus; SCREEN=skia.BlendMode.kScreen; MULT=skia.BlendMode.kMultiply
# ---- text
class Face:
    def __init__(s,name):
        p=os.path.join(AS,'fonts',name+'.ttf'); s.tf=skia.Typeface.MakeFromFile(p); s.hf=hb.Font(hb.Face(hb.Blob.from_file_path(p))); s.upm=s.hf.face.upem; s.sh={}
    def shape(s,txt):
        if txt not in s.sh:
            b=hb.Buffer(); b.add_str(txt); b.guess_segment_properties(); hb.shape(s.hf,b,{'kern':True,'liga':True}); x=0; o=[]
            for i,p in zip(b.glyph_infos or (),b.glyph_positions or ()): o.append((i.codepoint,i.cluster,(x+p.x_offset)/s.upm)); x+=p.x_advance
            s.sh[txt]=(tuple(o),x/s.upm)
        return s.sh[txt]
@functools.lru_cache(128)
def face(n): return Face(n)
@functools.lru_cache(8192)
def gpath(font,gid): f=skia.Font(face(font).tf,1000.0); f.setHinting(skia.FontHinting.kNone); f.setLinearMetrics(True); return f.getPath(gid)
def tw(txt,font,size,track=0.0): g,w=face(font).shape(txt); return w*size+track*size*max(0,len(g)-1)
def fit(txt,font,size,maxw,track=0.0): w=tw(txt,font,size,track); return size if w<=maxw else size*maxw/w
def glyphs(txt,font,size,x,y,align='l',track=0.0):
    g,_=face(font).shape(txt); w=tw(txt,font,size,track); x0=x-(w if align=='r' else w/2 if align=='c' else 0); return [(gid,cl,x0+gx*size+i*track*size,y) for i,(gid,cl,gx) in enumerate(g)],w
def tpath(txt,font,size,x,y,align='l',track=0.0):
    gl,w=glyphs(txt,font,size,x,y,align,track); p=skia.Path()
    for g in gl:
        q=gpath(font,g[0])
        if q is None: continue
        m=skia.Matrix(); m.setScale(size/1000,size/1000); m.postTranslate(g[2],g[3]); q2=skia.Path(q); q2.transform(m); p.addPath(q2)
    return p
def text(cv,txt,font,size,x,y,paint,align='l',track=0.0): cv.drawPath(tpath(txt,font,size,x,y,align,track),paint)
def capheight(font,size): b=gpath(font,face(font).shape('H')[0][0][0]).getBounds(); return -b.top()*size/1000
# ---- surfaces and paths
def on(a): s=skia.Surface(a,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType); return s,s.getCanvas()
def bgra(a): return np.dstack([a,np.full(a.shape[:2],255,np.uint8)]) if a.shape[2]==3 else a
def img(a):
    if a.shape[2]==3: a=cv2.cvtColor(a,cv2.COLOR_BGR2BGRA)
    return skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
CUB=skia.SamplingOptions(skia.CubicResampler.Mitchell()); BIL=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
def rr(x,y,w,h,r): return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(float(x),float(y),float(w),float(h)),float(r),float(r))
def rrp(x,y,w,h,r): p=skia.Path(); p.addRRect(rr(x,y,w,h,r)); return p
def poly(pts,close=False): p=skia.Path(); p.addPoly([skia.Point(float(a),float(b)) for a,b in pts],close); return p
def spline(pts,close=False,k=1.0):
    p=skia.Path(); pts=[tuple(map(float,q)) for q in pts]; n=len(pts); g=lambda i: pts[i%n] if close else pts[min(n-1,max(0,i))]; p.moveTo(*pts[0])
    for i in range(n if close else n-1): a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); p.cubicTo(b[0]+(c[0]-a[0])*k/6,b[1]+(c[1]-a[1])*k/6,c[0]-(d[0]-b[0])*k/6,c[1]-(d[1]-b[1])*k/6,c[0],c[1])
    if close: p.close()
    return p
def lens(p):
    m=skia.PathMeasure(p,False); L=[]
    while True:
        L.append(m.getLength())
        if not m.nextContour(): return L
def trim(p,a,b):
    """the part of a path between the fractions a and b (all its strokes one after the other)"""
    if b<=a: return skia.Path()
    if a<=0 and b>=1: return p
    L=lens(p); tot=sum(L); m=skia.PathMeasure(p,False); o=skia.Path(); s=0
    for l in L:
        x,y=max(0,a*tot-s),min(l,b*tot-s)
        if y>x: m.getSegment(x,y,o,True)
        s+=l
        if not m.nextContour(): break
    return o
def at(p,f):
    """point at a fraction of the whole path"""
    L=lens(p); d=clamp(f)*sum(L); m=skia.PathMeasure(p,False)
    for l in L:
        if d<=l or l is L[-1]: q=m.getPosTan(min(d,l)); return (q[0].x(),q[0].y(),q[1].x(),q[1].y())
        d-=l; m.nextContour()
def sample(p,step):
    """points every `step` px along all strokes: array n,2 and the fraction of each"""
    L=lens(p); tot=max(1e-6,sum(L)); m=skia.PathMeasure(p,False); o=[]; f=[]; s=0
    for l in L:
        n=max(1,int(round(l/step)))
        for i in range(n+1):
            q=m.getPosTan(l*i/n)
            if q is not None: o.append((q[0].x(),q[0].y())); f.append((s+l*i/n)/tot)
        s+=l
        if not m.nextContour(): break
    return np.array(o,np.float32),np.array(f,np.float32)
def xform(p,sx,sy,x,y,rot=0.):
    m=skia.Matrix(); m.setScale(float(sx),float(sy))
    if rot: m.postRotate(float(rot))
    m.postTranslate(float(x),float(y)); q=skia.Path(p); q.transform(m); return q
_TK=re.compile(r'[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?')
def svgp(d):
    """svg path data -> skia.Path (all commands)"""
    p=skia.Path(); tk=_TK.findall(re.sub(r'([aA])\s*([^A-Za-z]*)',lambda m:m.group(1)+_arcfix(m.group(2)),d)); i=0; c='M'; x=y=sx=sy=0.; lc=None
    def n():
        nonlocal i; v=float(tk[i]); i+=1; return v
    while i<len(tk):
        if tk[i].isalpha(): c=tk[i]; i+=1
        r=c.islower(); k=c.upper(); ox,oy=(x,y) if r else (0.,0.)
        if k=='M': x,y=ox+n(),oy+n(); p.moveTo(x,y); sx,sy=x,y; c='l' if r else 'L'
        elif k=='L': x,y=ox+n(),oy+n(); p.lineTo(x,y)
        elif k=='H': x=ox+n(); p.lineTo(x,y)
        elif k=='V': y=oy+n(); p.lineTo(x,y)
        elif k=='C': a=[(ox+n(),oy+n()) for _ in range(3)]; p.cubicTo(*a[0],*a[1],*a[2]); lc=a[1]; x,y=a[2]
        elif k=='S': q=(2*x-lc[0],2*y-lc[1]) if lc else (x,y); a=[(ox+n(),oy+n()) for _ in range(2)]; p.cubicTo(*q,*a[0],*a[1]); lc=a[0]; x,y=a[1]
        elif k=='Q': a=[(ox+n(),oy+n()) for _ in range(2)]; p.quadTo(*a[0],*a[1]); lc=a[0]; x,y=a[1]
        elif k=='T': q=(2*x-lc[0],2*y-lc[1]) if lc else (x,y); e=(ox+n(),oy+n()); p.quadTo(*q,*e); lc=q; x,y=e
        elif k=='A': rx,ry,ro,la,sw=n(),n(),n(),n(),n(); e=(ox+n(),oy+n()); p.arcTo(rx,ry,ro,skia.Path.ArcSize.kLarge_ArcSize if la else skia.Path.ArcSize.kSmall_ArcSize,skia.PathDirection.kCW if sw else skia.PathDirection.kCCW,*e); x,y=e
        elif k=='Z': p.close(); x,y=sx,sy
        else: break
        if k not in 'CSQT': lc=None
    return p
def _arcfix(s):
    """arc flags may be written without spaces: 0 01.5 -> 0 0 1 .5"""
    v=[]; j=0; k=0; s=s.strip()
    while j<len(s):
        while j<len(s) and s[j] in ' ,\n\t': j+=1
        if j>=len(s): break
        if k%7 in (3,4): v.append(s[j]); j+=1
        else:
            m=re.match(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?',s[j:])
            if not m: break
            v.append(m.group(0)); j+=m.end()
        k+=1
    return ' '+' '.join(v)+' '
# ---- pictures
def u8(x): return cv2.convertScaleAbs(np.maximum(x,0)) if x.dtype!=np.uint8 else x
def mix8(a,b,m):
    """a -> b by a number or a float mask"""
    if np.isscalar(m): return a[...,:3] if m<=0 else b[...,:3] if m>=1 else cv2.addWeighted(a[...,:3],1-m,b[...,:3],m,0)
    m3=cv2.merge([m,m,m]).astype(np.float32); return cv2.convertScaleAbs(a[...,:3].astype(np.float32)*(1-m3)+b[...,:3].astype(np.float32)*m3)
def soften(a,sig):
    """wide blur, done small"""
    if sig<.6: return a[...,:3]
    h,w=a.shape[:2]; d=max(1,min(8,int(sig/2.2))); x=cv2.resize(a[...,:3],(w//d,h//d),interpolation=cv2.INTER_AREA) if d>1 else a[...,:3]; x=cv2.GaussianBlur(x,(0,0),sig/d); return cv2.resize(x,(w,h),interpolation=cv2.INTER_CUBIC) if d>1 else x
def up(x): return cv2.resize(x,(G.W,G.H),interpolation=cv2.INTER_CUBIC)
def fbuf(): return np.zeros((G.H,G.W,3),np.float32)
def bloom(L,amt=(.42,.40,.34),sig=(2.2,8,24)):
    s=cv2.resize(L,(G.qw,G.qh),interpolation=cv2.INTER_AREA); o=np.zeros_like(s)
    for k,q in zip(amt,sig): o+=cv2.GaussianBlur(s,(0,0),q*G.S)*k
    return cv2.resize(o,(G.W,G.H),interpolation=cv2.INTER_LINEAR)
def film(x,k=205.):
    """bright light rolls off towards white instead of clipping"""
    m=x.max(-1,keepdims=True)
    if float(m.max())<=k: return x
    y=np.where(m>k,k+(255-k)*(1-np.exp(-(m-k)/(255-k))),m); o=np.clip((m-225)/330,0,1)**.8*.92; return (x*(y/np.maximum(m,1)))*(1-o)+255*o*(y/255)
def fbm(h,w,scale=8,oct=5,seed=0,gain=.5):
    r=np.random.RandomState(seed); o=np.zeros((h,w),np.float32); amp=1; tot=0
    for i in range(oct):
        n=max(1,int(scale*2**i)); gh=max(2,int(round(n*h/w))); g=r.rand(gh+3,n+3).astype(np.float32); mx,my=np.meshgrid(np.linspace(1,n+1,w,endpoint=False,dtype=np.float32),np.linspace(1,gh+1,h,endpoint=False,dtype=np.float32)); o+=amp*cv2.remap(g,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); tot+=amp; amp*=gain
    o/=tot; lo,hi=np.percentile(o,(1,99)); return np.clip((o-lo)/(hi-lo+1e-6),0,1)
def noise(seed,t,sc=3,oc=5,sp=1.0):
    """slowly drifting cloud, quarter size, 0..1"""
    k=(seed,sc,oc)
    if k not in _N: _N[k]=fbm(G.qh+70,G.qw+70,sc,oc,seed)
    dx,dy=35+33*math.sin(t*.13*sp+seed),35+33*math.cos(t*.11*sp+seed*2); M=np.float32([[1,0,dx],[0,1,dy]]); return cv2.warpAffine(_N[k],M,(G.qw,G.qh),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
def grain(a,f,amt=1.7):
    if not _GR: r=np.random.RandomState(5); _GR['g']=[np.clip(cv2.GaussianBlur(r.randn(G.H,G.W).astype(np.float32),(0,0),.7)*1.55*32+128,0,255).astype(np.uint8) for _ in range(6)]
    g=_GR['g'][(f//2)%6]; k=amt/32.; n=cv2.merge([g,g,g]); return cv2.addWeighted(a[...,:3],1.0,n,k,-128*k)
# ---- threads and points of light, added in float
def _lib():
    for n in ('silk.so','silk_x86_64.so'):
        p=os.path.join(AS,n)
        if os.path.exists(p):
            try:
                L=ctypes.CDLL(p); F=np.ctypeslib.ndpointer(np.float32,flags='C'); L.silk.argtypes=[F,ctypes.c_int,ctypes.c_int,F,F,F,F,ctypes.c_int,ctypes.c_int]; L.dots.argtypes=[F,ctypes.c_int,ctypes.c_int,F,F,F,F,ctypes.c_int]; return L
            except OSError: pass
    return None
_L=_lib(); _c=lambda v,s: np.ascontiguousarray(np.broadcast_to(np.asarray(v,np.float32),s).astype(np.float32))
def silk(buf,pts,al,wd,col):
    """strands: pts n,m,2; al and wd (radius px) scalars or n,m; col n,3 or 3 (BGR 0..255)"""
    n,m=pts.shape[:2]
    if _L: _L.silk(buf,buf.shape[1],buf.shape[0],_c(pts,(n,m,2)),_c(al,(n,m)),_c(wd,(n,m)),_c(col,(n,3)),n,m); return buf
    a=np.zeros(buf.shape[:2]+(4,),np.uint8); s,cv=on(a); al=_c(al,(n,m)); wd=_c(wd,(n,m)); col=_c(col,(n,3)); st=max(1,m//10)
    for i in range(n):
        for j in range(0,m-1,st):
            v=float(al[i,j:j+st+1].mean())
            if v>.004: cv.drawPath(poly(pts[i,j:j+st+1]),stroke('#%02X%02X%02X'%tuple(int(clamp(q,0,255)) for q in col[i][::-1]),wd[i,j]*1.5,v,'butt',BlendMode=PLUS))
    s.flushAndSubmit(); buf+=a[...,:3]; return buf
def dots(buf,xy,r,al,col):
    """soft round points: xy n,2; r px; al; col n,3 (BGR)"""
    n=len(xy)
    if n==0: return buf
    if _L: _L.dots(buf,buf.shape[1],buf.shape[0],_c(xy,(n,2)),_c(r,(n,)),_c(al,(n,)),_c(col,(n,3)),n); return buf
    a=np.zeros(buf.shape[:2]+(4,),np.uint8); s,cv=on(a); r=_c(r,(n,)); al=_c(al,(n,)); col=_c(col,(n,3))
    for i in range(n): cv.drawCircle(float(xy[i][0]),float(xy[i][1]),float(r[i])*.8,skia.Paint(Color4f=skia.Color4f(float(col[i][2])/255,float(col[i][1])/255,float(col[i][0])/255,float(clamp(al[i]))),AntiAlias=True,BlendMode=PLUS))
    s.flushAndSubmit(); buf+=a[...,:3]; return buf
