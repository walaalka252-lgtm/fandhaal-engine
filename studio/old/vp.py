"""the drawing hand of the film of the old steamer (2D): the same as vpf/g.py, with its colours moved to a deep blue night"""
# Violet Pulse drawing core (skia raster + HarfBuzz shaping)
import skia, numpy as np, cv2, math, functools, os
import uharfbuzz as hb
W,H=1080,1920
FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','assets','fonts')
# ---------- easing
def bez(x1,y1,x2,y2):
    def f(x):
        if x<=0: return 0.0
        if x>=1: return 1.0
        t=x
        for _ in range(8):
            a=3*(1-t)**2*t*x1+3*(1-t)*t*t*x2+t**3-x
            d=3*(1-t)**2*x1+6*(1-t)*t*(x2-x1)+3*t*t*(1-x2)
            if abs(d)<1e-6: break
            t-=a/d; t=min(1,max(0,t))
        return 3*(1-t)**2*t*y1+3*(1-t)*t*t*y2+t**3
    return f
OUT=bez(.22,1,.36,1); ENTER=bez(.33,1,.68,1); SOFT=bez(.65,0,.35,1); DRAW=bez(.45,0,.25,1); DRIFT=bez(.45,.05,.55,.95); POP=bez(.34,1.22,.64,1); INOUT=bez(.5,0,.2,1)
LIN=lambda x:min(1.0,max(0.0,x))
def P(t,t0,d,e=ENTER): return e((t-t0)/d) if d>0 else float(t>=t0)
def mix(a,b,k): return a+(b-a)*k
def clamp(x,a=0.,b=1.): return a if x<a else b if x>b else x
def smooth(x): x=clamp(x); return x*x*(3-2*x)
# ---------- colour (every fixed colour goes through the pack measured in the footage)
import colorsys
@functools.lru_cache(8192)
def mp(h):
    """the violet of the first drawing becomes the deep blue of the night; warm colours stay"""
    if h[0]=='!': return h[1:]
    q=h.lstrip('#'); r,g,b=[int(q[i:i+2],16)/255 for i in (0,2,4)]; r,g,b=_sh(r,g,b); return '#%02X%02X%02X'%tuple(int(round(255*clamp(x))) for x in (r,g,b))
def _sh(r,g,b):
    m=max(r,g,b,1e-6); h,s,v=colorsys.rgb_to_hsv(max(0,r)/m,max(0,g)/m,max(0,b)/m)
    if .62<h<.93: h=.608+(h-.72)*.10; s=min(1.,s*1.04)
    return tuple(x*m for x in colorsys.hsv_to_rgb(h,s,v))
def BG(*c): r,g,b=_sh(c[2],c[1],c[0]); return np.array((b,g,r),np.float32)
def RF(*c): return np.array(_sh(*c))
def C(h,a=1.0):
    h=mp(h).lstrip('#'); return skia.Color4f(int(h[0:2],16)/255,int(h[2:4],16)/255,int(h[4:6],16)/255,float(clamp(a)))
def cmix(h1,h2,k,a=1.0):
    p=lambda h:[int(mp(h).lstrip('#')[i:i+2],16)/255 for i in (0,2,4)]
    u,v=p(h1),p(h2); return skia.Color4f(*[mix(x,y,k) for x,y in zip(u,v)],float(clamp(a)))
def ci(h,a=1.0):
    c=C(h,a); return c.toColor()
def fill(c,a=1.0,**k):
    return skia.Paint(Color4f=C(c,a) if isinstance(c,str) else c,AntiAlias=True,**k)
def stroke(c,w,a=1.0,cap='round',join='round',**k):
    caps={'round':skia.Paint.kRound_Cap,'butt':skia.Paint.kButt_Cap,'square':skia.Paint.kSquare_Cap}
    jo={'round':skia.Paint.kRound_Join,'miter':skia.Paint.kMiter_Join}
    return skia.Paint(Color4f=C(c,a) if isinstance(c,str) else c,AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=caps[cap],StrokeJoin=jo[join],**k)
def blurmask(s): return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,float(s))
def lin(p0,p1,cols,pos=None,a=1.0):
    return skia.GradientShader.MakeLinear([skia.Point(*p0),skia.Point(*p1)],[c if isinstance(c,int) else ci(*(c if isinstance(c,tuple) else (c,a))) for c in cols],pos)
def rad(c,r,cols,pos=None,a=1.0,m=None):
    k=[c0 if isinstance(c0,int) else ci(*(c0 if isinstance(c0,tuple) else (c0,a))) for c0 in cols]
    if m is not None: return skia.GradientShader.MakeRadial(skia.Point(*c),r,k,pos,skia.TileMode.kClamp,0,m)
    return skia.GradientShader.MakeRadial(skia.Point(*c),r,k,pos)
# ---------- text
class Face:
    def __init__(s,name):
        p=os.path.join(FD,name+'.ttf'); s.tf=skia.Typeface.MakeFromFile(p); s.name=name
        b=hb.Blob.from_file_path(p); s.hf=hb.Font(hb.Face(b)); s.upm=s.hf.face.upem
    @functools.lru_cache(4096)
    def shape(s,txt,feat=()):
        buf=hb.Buffer(); buf.add_str(txt); buf.guess_segment_properties(); hb.shape(s.hf,buf,dict(feat) or {'kern':True,'liga':True})
        x=0;o=[]
        for i,p in zip(buf.glyph_infos,buf.glyph_positions):
            o.append((i.codepoint,i.cluster,(x+p.x_offset)/s.upm,p.x_advance/s.upm)); x+=p.x_advance
        return tuple(o),x/s.upm
_F={}
def face(n):
    if n not in _F: _F[n]=Face(n)
    return _F[n]
@functools.lru_cache(512)
def sfont(n,size):
    f=skia.Font(face(n).tf,size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); f.setLinearMetrics(True); return f
def tw(txt,font,size,track=0.0,feat=()):
    g,w=face(font).shape(txt,feat); return w*size+track*size*max(0,len(g)-1)
@functools.lru_cache(8192)
def gpath(font,gid):
    return sfont(font,1000.0).getPath(gid)
def glyphs(txt,font,size,x,y,align='l',track=0.0,feat=()):
    g,w=face(font).shape(txt,feat); w=w*size+track*size*max(0,len(g)-1)
    x0=x-(w if align=='r' else w/2 if align=='c' else 0)
    return [(gid,cl,x0+gx*size+i*track*size,y,adv*size) for i,(gid,cl,gx,adv) in enumerate(g)],w
def text(cv,txt,font,size,x,y,paint,align='l',track=0.0,feat=()):
    gl,w=glyphs(txt,font,size,x,y,align,track,feat)
    b=skia.TextBlobBuilder(); b.allocRunPos(sfont(font,float(size)),[g[0] for g in gl],[skia.Point(g[2],g[3]) for g in gl])
    cv.drawTextBlob(b.make(),0,0,paint); return w
def tpath(txt,font,size,x,y,align='l',track=0.0,feat=()):
    gl,w=glyphs(txt,font,size,x,y,align,track,feat); p=skia.Path()
    for g in gl:
        q=gpath(font,g[0])
        if q is None: continue
        m=skia.Matrix(); m.setScale(size/1000,size/1000); m.postTranslate(g[2],g[3]); q2=skia.Path(q); q2.transform(m); p.addPath(q2)
    return p
# ---------- surfaces
def surf(w=None,h=None):
    w,h=w or W,h or H
    a=np.zeros((h,w,4),np.uint8); s=skia.Surface(a,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType); return a,s,s.getCanvas()
def img(a,opaque=False):
    if a.ndim==3 and a.shape[2]==3: a=cv2.cvtColor(a,cv2.COLOR_BGR2BGRA)
    return skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
CUB=skia.SamplingOptions(skia.CubicResampler.Mitchell()); LIN_S=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
def rr(x,y,w,h,r): return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,w,h),r,r)
def path(d): return skia.Path() if not d else skia.ParsePath.FromSVGString(d) if hasattr(skia,'ParsePath') else svgp(d)
def poly(pts,close=False):
    p=skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p
def spline(pts,close=False,k=0.5):
    """Catmull-Rom through points"""
    p=skia.Path(); n=len(pts); g=lambda i: pts[i%n] if close else pts[min(n-1,max(0,i))]
    p.moveTo(*pts[0])
    for i in range(n if close else n-1):
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        p.cubicTo(b[0]+(c[0]-a[0])*k/3*1.0,b[1]+(c[1]-a[1])*k/3*1.0,c[0]-(d[0]-b[0])*k/3*1.0,c[1]-(d[1]-b[1])*k/3*1.0,c[0],c[1])
    if close: p.close()
    return p
def trim(p,a,b):
    """part of a path from fraction a to b (all contours measured together)"""
    if b<=a: return skia.Path()
    m=skia.PathMeasure(p,False); tot=0; L=[]
    while True:
        L.append(m.getLength()); tot+=L[-1]
        if not m.nextContour(): break
    m=skia.PathMeasure(p,False); o=skia.Path(); s=0
    for l in L:
        x,y=max(0,a*tot-s),min(l,b*tot-s)
        if y>x: m.getSegment(x,y,o,True)
        s+=l
        if not m.nextContour(): break
    return o
def at(p,f):
    m=skia.PathMeasure(p,False); l=m.getLength(); r=m.getPosTan(clamp(f)*l); return r
def glow(cv,p,c,w,a=1.0,sig=(6,22),k=(.55,.35),core='#FFFFFF',corew=None):
    for s,q in zip(sig,k):
        cv.drawPath(p,stroke(c,w*1.6+s*.5,a*q,MaskFilter=blurmask(s),BlendMode=skia.BlendMode.kPlus))
    cv.drawPath(p,stroke(c,w,a))
    if core: cv.drawPath(p,stroke(core,corew or w*.45,a*.9))
def layer(cv,alpha=1.0,blur=0,mode=None,bounds=None):
    p=skia.Paint(Alphaf=float(clamp(alpha)))
    if blur>0.05: p.setImageFilter(skia.ImageFilters.Blur(float(blur),float(blur)))
    if mode is not None: p.setBlendMode(mode)
    return cv.saveLayer(bounds,p)
# ---------- noise
def fbm(h,w,scale=8,oct=5,seed=0,gain=.5,tile=False):
    r=np.random.RandomState(seed); o=np.zeros((h,w),np.float32); amp=1; tot=0
    for i in range(oct):
        n=int(scale*2**i); gh=max(2,int(round(n*h/w))) if h!=w else n
        g=r.rand(gh+3,n+3).astype(np.float32)
        if tile: g[:, -3:]=g[:, :3]; g[-3:, :]=g[:3, :]
        yy=np.linspace(1,gh+1,h,endpoint=False,dtype=np.float32); xx=np.linspace(1,n+1,w,endpoint=False,dtype=np.float32)
        mx,my=np.meshgrid(xx,yy); o+=amp*cv2.remap(g,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); tot+=amp; amp*=gain
    return o/tot
GR=None
def grain(a,f,amt=3.2):
    global GR
    if GR is None:
        r=np.random.RandomState(5); GR=[np.clip(cv2.GaussianBlur(r.randn(H,W).astype(np.float32),(0,0),.7)*1.55*32+128,0,255).astype(np.uint8) for _ in range(6)]
    g=GR[(f//2)%6]; b=a[...,:3].astype(np.int16)
    n=((g.astype(np.int16)-128)*amt/32.0)
    return np.clip(b+n[...,None],0,255).astype(np.uint8)
def ribbon(pts,wid):
    """tapered stroke as one polygon"""
    p=np.asarray(pts,float); w=np.asarray(wid,float); d=np.gradient(p,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); n=np.c_[-d[:,1],d[:,0]]
    q=np.vstack([p+n*w[:,None]/2,(p-n*w[:,None]/2)[::-1]]); o=skia.Path(); o.addPoly([skia.Point(float(a),float(b)) for a,b in q],True); return o
def wave_text(cv,txt,font,size,x,y,t,t0,paint_fn,align='l',track=0.0,step=.028,d=.7,rise=.32,blur=9,out=None,feat=()):
    """soft letter-by-letter reveal (rise + blur + fade). out=(t1,d1) leaves the same way"""
    gl,w=glyphs(txt,font,size,x,y,align,track,feat); n=len(gl)
    for i,g in enumerate(gl):
        k=P(t,t0+i*step,d); 
        if k<=0: continue
        q=0.0
        if out is not None: q=P(t,out[0]+i*step*.4,out[1],SOFT)
        al=min(1,k*1.25)*(1-q); 
        if al<=0.003: continue
        gp=gpath(font,g[0]); 
        if gp is None: continue
        cv.save(); cv.translate(g[2],g[3]+(1-k)*size*rise-q*size*.18); cv.scale(size/1000,size/1000); pt=paint_fn(al); b=(1-k)*blur+q*blur
        if b>.25: pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,b*1000/size*.6))
        cv.drawPath(gp,pt); cv.restore()
    return w
def shadow_text(cv,txt,font,size,x,y,align='l',track=0.,c='#05040C',a=.55,s=18,dy=4):
    text(cv,txt,font,size,x,y+dy,fill(c,a,MaskFilter=blurmask(s)),align,track)
