"""DESIGN FIRST. A film = one design system: one family of big words, two or three colours of the footage, one graphic idea, and layouts in which
the speaker sits. The words that matter are part of the picture. Every picture is a poster: one idea, one light, empty space. Then it moves, slowly.
A film file writes frame(n) itself: canvas() → draw → finish(). Everything is a pure function of time."""
import math, functools
from .film import *
from . import tex
EASY=bez(.45,.04,.30,1.); SLOW=bez(.40,.02,.36,1.); GO=bez(.42,.0,.42,1.); RISE=bez(.16,.84,.30,1.); GLIDE=bez(.60,.0,.16,1.)
CUB=skia.SamplingOptions(skia.CubicResampler.Mitchell()); LINS=skia.SamplingOptions(skia.FilterMode.kLinear)
_OP=dict(colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kOpaque_AlphaType); _PM=dict(colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
def canvas(W,H,c='#000000'):
    """-> array, surface, canvas"""
    a=np.empty((H,W,4),np.uint8); a[...,:3]=bgr8(c); a[...,3]=255; s,cv=on(a); return a,s,cv
def clear(W,H): a=np.zeros((H,W,4),np.uint8); s,cv=on(a); return a,s,cv
def pic(a,op=True): return skia.Image.fromarray(np.ascontiguousarray(a if a.shape[2]==4 else bgra(a)),**(_OP if op else _PM))
def circ(x,y,r): p=skia.Path(); p.addCircle(float(x),float(y),float(r)); return p
def rect(x,y,w,h): return skia.Rect.MakeXYWH(float(x),float(y),float(w),float(h))
def recp(x,y,w,h): p=skia.Path(); p.addRect(rect(x,y,w,h)); return p
def him(cv,f,at,focus,z,clip=None,rot=0.,paint=None):
    """the picture of the speaker: the point `focus` of the footage lies at `at`, z times as large, inside `clip`"""
    cv.save(); clip is not None and cv.clipPath(clip,True); cv.translate(*map(float,at)); rot and cv.rotate(rot); cv.scale(z,z); cv.translate(-float(focus[0]),-float(focus[1])); cv.drawImage(f if isinstance(f,skia.Image) else pic(f),0,0,CUB,paint); cv.restore()
def layer(cv,al=1.,blur=0.,mode=None):
    p=skia.Paint(Alphaf=float(clamp(al))); blur>.05 and p.setImageFilter(skia.ImageFilters.Blur(float(blur),float(blur))); mode is not None and p.setBlendMode(mode); cv.saveLayer(None,p)
# ------------------------------------------------ words
def glyph_boxes(txt,font,size,x,y,align='l',track=0.):
    """[(letter, path at the origin, x, advance)], width"""
    F=face(font); w=tw(txt,font,size,track); x-=w if align=='r' else w/2 if align=='c' else 0.; o=[]
    for i,c in enumerate(txt): a=(tw(txt[:i],font,size)+(track*size*i)) if i else 0.; o.append((c,tpath(c,font,size,0,0),x+a,tw(c,font,size)))
    return o,w
def kin(cv,txt,font,size,x,y,t,t0,paint,align='l',track=-.01,step=.032,d=.85,how='up',out=None,ease=None):
    """a word comes in letter by letter. how: up (out of a slit on the line), blur (out of the haze), grow (it grows from the line), fall. out=(t,seconds): it leaves the same way. paint: '#rrggbb' or f(alpha)->Paint. -> width"""
    L,w=glyph_boxes(txt,font,size,x,y,align,track); pf=paint if callable(paint) else (lambda a:fill(paint,a)); ease=ease or RISE
    for i,(c,p,X,ad) in enumerate(L):
        k=ease(clamp((t-t0-i*step)/d)); q=0. if out is None else GO(clamp((t-out[0]-i*step*.5)/out[1]))
        if k<=0 or q>=1 or c==' ': continue
        cv.save(); cv.translate(X,y)
        if how=='up': cv.clipRect(rect(-size*.3,-size*1.12,ad+size*.6,size*1.42),True); cv.translate(0,(1-k)*size*1.25-q*size*1.25); cv.drawPath(p,pf(1.))
        elif how=='grow': cv.scale(1,max(.001,k*(1-q))); cv.drawPath(p,pf(1.))
        elif how=='fall': cv.translate(0,-(1-k)*size*.5); cv.drawPath(p,pf(min(1,k*1.4)*(1-q)))
        else:
            b=(1-k)*size*.16+q*size*.16; g=pf(min(1,k*1.2)*(1-q)); cv.translate(0,(1-k)*size*.18-q*size*.10); b>.4 and g.setMaskFilter(bmask(b)); cv.drawPath(p,g)
        cv.restore()
    return w
def lab(cv,txt,font,size,x,y,t,t0,c,align='l',track=.16,out=None,a=1.,step=.022,d=.6):
    """a small label, spaced"""
    L,w=glyph_boxes(txt,font,size,x,y,align,track); pf=c if callable(c) else (lambda q:fill(c,q))
    for i,(ch,p,X,ad) in enumerate(L):
        k=SLOW(clamp((t-t0-i*step)/d))*(1. if out is None else 1-GO(clamp((t-out[0])/out[1])))
        if k<=0: continue
        cv.save(); cv.translate(X+(1-k)*size*.35,y); cv.drawPath(p,pf(k*a)); cv.restore()
    return w
def tall(cv,ch,font,x,w,base,h,paint,pad=.04):
    """one letter pulled to a cell: w wide, h high, standing on `base`"""
    if h<1: return
    p=tpath(ch,font,1000,0,0); b=p.getBounds(); m=skia.Matrix(); g=w*(1-2*pad); m.setScale(g/b.width(),h/b.height()); m.preTranslate(-b.left(),-b.bottom()); m.postTranslate(x+w*pad,base); q=skia.Path(p); q.transform(m); cv.drawPath(q,paint)
# ------------------------------------------------ surfaces
@functools.lru_cache(8)
def _gr(W,H): r=np.random.RandomState(5); return [np.clip(cv2.GaussianBlur(r.randn(H,W).astype(np.float32),(0,0),.75)*1.6*32+128,0,255).astype(np.uint8) for _ in range(5)]
def finish(a,n,amt=2.4):
    """a little grain: it holds soft colours together"""
    g=_gr(a.shape[1],a.shape[0])[(n//2)%5]; b=a[...,:3]; m=cv2.merge([g,g,g]); return cv2.addWeighted(b,1.,m,amt/32.,-128*amt/32.)
@functools.lru_cache(32)
def shade(W,H,cols,kind='v',at=(.5,.5),r=1.,seed=None,amp=.10):
    """a soft surface: cols = ((place,'#rrggbb'),…) from above (v), from the left (h) or from a point outwards (r) -> BGR float32 without steps"""
    y,x=np.mgrid[0:H,0:W].astype(np.float32); d=y/H if kind=='v' else x/W if kind=='h' else np.hypot((x-at[0]*W)/W,(y-at[1]*H)/W)/r; p=[c[0] for c in cols]; c=[bgr(q[1]) for q in cols]; o=np.dstack([np.interp(d,p,[q[i] for q in c]) for i in range(3)]).astype(np.float32)
    if seed is not None: o*=(1-amp+2*amp*cv2.resize(tex.fb(256,sc=5,oc=4,seed=seed),(W,H),interpolation=cv2.INTER_CUBIC))[...,None]
    return o+(np.random.RandomState(3).rand(H,W,1).astype(np.float32)-.5)*1.3
def base(s):
    a=np.empty(s.shape[:2]+(4,),np.uint8); a[...,:3]=np.clip(s,0,255).astype(np.uint8); a[...,3]=255; return a
def glow(L,amt=(.45,.42,.36),sig=(2.2,8.,26.)):
    """what shines (BGR uint8 on black) -> the light around it (float32)"""
    h,w=L.shape[:2]; q=cv2.resize(L[...,:3],(w//4,h//4),interpolation=cv2.INTER_AREA).astype(np.float32); o=np.zeros_like(q)
    for a,s in zip(amt,sig): o+=cv2.GaussianBlur(q,(0,0),s)*a*(1+s*.05)
    return cv2.resize(o,(w,h),interpolation=cv2.INTER_LINEAR)
def soft_melt(A,B,k,r=26):
    """both pictures go out of focus, change, come back"""
    if k<=0: return A
    if k>=1: return B
    from .turns import soft; return soft(r)(np.ascontiguousarray(A[...,:3]),np.ascontiguousarray(B[...,:3]),k)
# ------------------------------------------------ a board of upright prisms that turn from picture to picture
def _warp(sx0,sx1,h,q):
    M=cv2.getPerspectiveTransform(np.float32([[sx0,0],[sx1,0],[sx1,h],[sx0,h]]),np.float32(q)); return skia.Matrix.MakeAll(*[float(v) for v in M.flatten()])
def prisms(cv,W,H,n,K,A,B,persp=.0020,dark='#2A1B12',light=112.,dy=None):
    """n upright slats; slat i has turned K[i] (0 = shows A, 1 = shows B; numbers between show both). A,B: pictures, or lists with one picture for each slat"""
    w=W/n; r=w/math.sqrt(3); d=w/(2*math.sqrt(3)); cv.drawRect(rect(0,0,W,H),fill(dark)); L=lambda a:clamp(.60+.42*math.cos(math.radians(a-light))/math.cos(math.radians(90-light)),.18,1.08)
    for i in sorted(range(n),key=lambda i:abs(K[i]-.5),reverse=True):
        k=K[i]; x0=i*w; cx=x0+w/2; a_,b_=(A[i] if isinstance(A,(list,tuple)) else A),(B[i] if isinstance(B,(list,tuple)) else B); oy=0. if dy is None else dy[i]
        if k<=0 or k>=1: cv.drawImageRect(a_ if k<=0 else b_,rect(x0,0,w,H),rect(x0,oy,w+.6,H),LINS); continue
        th=120*k; sq=1-.05*math.sin(math.pi*k); V=lambda q:(cx+r*sq*math.cos(math.radians(q+th)),1+(r*math.sin(math.radians(q+th))-d)*persp); p1,p2,p3=V(150),V(30),V(-90)
        for im,(xa,sa),(xb,sb),nn in ((a_,p1,p2,90+th),(b_,p2,p3,-30+th)):
            if math.sin(math.radians(nn))<=.02 or xb-xa<.5: continue
            q=[(xa,H/2-H/2*sa+oy),(xb,H/2-H/2*sb+oy),(xb,H/2+H/2*sb+oy),(xa,H/2+H/2*sa+oy)]; e=L(nn)/L(90); cv.save(); cv.clipPath(poly(q,True),True); cv.save(); cv.concat(_warp(x0,x0+w,H,q)); cv.drawImageRect(im,rect(x0,0,w,H),rect(x0,0,w,H),LINS); cv.restore(); cv.drawPath(poly(q,True),fill('#000000',clamp((1-e)*.95)) if e<1 else fill('#FFFFFF',(e-1)*.8)); cv.restore()
@functools.lru_cache(8)
def _slats(W,H,n):
    x=np.arange(W,dtype=np.float32); w=W/n; u=(x%w)/w; s=1-.10*np.clip((u-.80)/.20,0,1)**1.5-.05*(1-np.clip(u/.14,0,1)); s[(np.round(np.arange(1,n)*w)).astype(int)]=.70; s[(np.round(np.arange(1,n)*w)-1).astype(int)]=.80; a=np.zeros((H,W,4),np.uint8); a[...,3]=np.clip((1-s)*255,0,255).astype(np.uint8)[None]; return pic(a,False)
def seams(cv,W,H,n,k=1.):
    """the joints between the slats"""
    k>0 and cv.drawImage(_slats(W,H,n),0,0,LINS,skia.Paint(Alphaf=float(clamp(k))))
# ------------------------------------------------ subtitles that belong to the design
def cap(cv,F,t,y,size=60,f1='instrument-sans-700',f2=None,c='#FFFFFF',kc=None,cx=None,maxw=None,al=1.,shadow=.62,ks=1.,mark=None,dark='#050304',gap=.27):
    """letters come softly while they are said. f2, kc, ks: font, colour, size of the words in [ ]; mark(cv,x,w,size,k,alpha): what is drawn at such a word (the graphic idea of the film)"""
    W=F.W; cx=cx or W/2; maxw=maxw or W*.84; C=F.CAPS; f2=f2 or f1; kc=kc or c
    for i,L in enumerate(C):
        if isinstance(L,float): continue
        nx=C[i+1] if i+1<len(C) else 1e9; nx=(nx if isinstance(nx,float) else nx[0][1])-.06; a=L[0][1]-.06; e=min(nx,L[-1][2]+.80)
        if not a<=t<e: continue
        it=[(k,f2 if ky else f1,size*(ks if ky else 1.),kc if ky else c,t0,t1,ky) for k,t0,t1,ky in L]; ws=[tw(k,f,z,-.005) for k,f,z,*_ in it]; sp=size*gap; tot=sum(ws)+sp*(len(ws)-1); z=min(1.,maxw/tot); out=1-SLOW(clamp((t-e+.20)/.20)); cv.save(); cv.translate(cx-tot*z/2,y); cv.scale(z,z); X=0
        for (k,f,zz,col,t0,t1,ky),wd in zip(it,ws):
            q=RISE(clamp((t-t0+.05)/.5))
            if ky and mark and q>0: mark(cv,X,wd,size,q,out*al)
            G,_=glyph_boxes(k,f,zz,X,0,'l',-.005); n=len(G); d=clamp(t1-t0,.12,.55)
            for j,(ch,p,gx,ad) in enumerate(G):
                u=RISE(clamp((t-t0+.05-d*.62*j/max(1,n))/.42)); A=u*out*al
                if A<=.004: continue
                cv.save(); cv.translate(gx,(1-u)*size*.30)
                if shadow>0: cv.drawPath(p,fill(dark,shadow*A,MaskFilter=bmask(size*.20))); cv.drawPath(p,fill(dark,shadow*.6*A,MaskFilter=bmask(size*.06)))
                cv.drawPath(p,fill(col,A)); cv.restore()
            X+=wd+sp
        cv.restore()
# ------------------------------------------------ many small things that are one thing after the other
def sunflower(n,x,y,R,turn=0.,p=.5):
    """n points that fill a disc evenly -> (n,2)"""
    i=np.arange(n)+.5; r=R*(i/n)**p; a=i*2.39996323+turn; return np.c_[x+r*np.cos(a),y+r*np.sin(a)]
def along_path(p,n,a=0.,b=1.):
    """n points at equal distances along a path (all its parts together)"""
    m=skia.PathMeasure(p,False); L=[]; 
    while True:
        L.append(m.getLength())
        if not m.nextContour(): break
    T=sum(L); o=[]; m=skia.PathMeasure(p,False); j=0; s=0.
    for k in range(n):
        d=T*(a+(b-a)*(k+.5)/n)
        while j<len(L)-1 and d>s+L[j]: s+=L[j]; m.nextContour(); j+=1
        q=m.getPosTan(min(d-s,L[j]))[0]; o.append((q.x(),q.y()))
    return np.array(o)
def pair(A,B,seed=0):
    """which point of B each point of A goes to: neighbours stay neighbours (sorted along a curve), so nothing crosses wildly -> B in the new order"""
    a=np.argsort(np.arctan2(A[:,1]-A[:,1].mean(),A[:,0]-A[:,0].mean())*1.+A[:,1]*.002); b=np.argsort(np.arctan2(B[:,1]-B[:,1].mean(),B[:,0]-B[:,0].mean())*1.+B[:,1]*.002); o=np.empty(len(A),int); o[a]=b; return o
def voice(F):
    """how loud he is at every frame, 0..1"""
    from vpf import words as Wo; x=Wo.sound(F.SRC).astype(np.float32)/32768; k=Wo.SR/F.fps; e=np.array([np.sqrt(np.mean(x[int(i*k):int((i+1)*k)]**2)+1e-9) if int((i+1)*k)<=len(x) else 1e-5 for i in range(F.N)]); d=20*np.log10(e); hi=np.percentile(d,96); e=np.clip((d-hi+26)/26,0,1); return np.convolve(np.r_[e[:3],e,e[-3:]],[.06,.12,.2,.24,.2,.12,.06],'same')[3:-3]
