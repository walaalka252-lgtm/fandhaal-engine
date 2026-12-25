"""small brushes for drawn (2D) pictures: bodies with a light side, a shade side and a shadow. from studio.pen import *"""
from .draw import *; from .people import limb,oval,union,tall,tallf; from . import people as PP
R_=np.random.RandomState
XY=lambda x,y,w,h:skia.Rect.MakeXYWH(float(x),float(y),float(w),float(h))
def G(p0,p1,cols,pos=None): return skia.Paint(AntiAlias=True,Shader=lin(p0,p1,cols,pos))
def blur(s): return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,float(s))
def Bf(c,a,s): p=fill(c,a); p.setMaskFilter(blur(s)); return p
def Bs(c,w,a,s): p=stroke(c,w,a); p.setMaskFilter(blur(s)); return p
def rp(x,y,w,h,r=0.): return rrp(x,y,w,h,r)
def cast(cv,p,dx,dy,s,a=.45,c='#020812'): cv.save(); cv.translate(dx,dy); cv.drawPath(p,Bf(c,a,s)); cv.restore()
def slab(cv,x,y,w,h,cols,r=0.,vert=False,edge=.35,sh=None):
    """a board: colour that runs, a light upper edge, a dark lower one"""
    p=rp(x,y,w,h,r)
    if sh: cast(cv,p,*sh)
    cv.drawPath(p,G((x,y),(x,y+h) if vert else (x+w,y),cols)); cv.save(); cv.clipPath(p,skia.ClipOp.kIntersect,True); cv.drawRect(XY(x,y,w,1.6),fill('#FFFFFF',edge)); cv.drawRect(XY(x,y+h-2.2,w,2.2),fill('#000814',edge)); cv.restore(); return p
_N={}
def grain(cv,clip,x,y,w,h,a=.10,sc=60,seed=1,ax=1.,ay=1.):
    k=(int(w),int(h),sc,seed,ax,ay)
    if k not in _N: f=tex.fb(max(8,int(h/2)),max(8,int(w/2)),sc=sc,oc=5,seed=seed) if ax==ay==1. else tex.fb(512,sc=sc,oc=5,seed=seed,ax=ax,ay=ay); d=(f-f.mean())/f.std(); m=np.zeros(f.shape+(4,),np.uint8); v=np.clip(np.abs(d)*90,0,255).astype(np.uint8); m[...,3]=v; m[...,:3]=np.where(d>0,v,0)[...,None]; _N[k]=skia.Image.fromarray(np.ascontiguousarray(m),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
    cv.save(); clip is not None and cv.clipPath(clip,skia.ClipOp.kIntersect,True); q=skia.Paint(AntiAlias=True); q.setAlphaf(a); cv.drawImageRect(_N[k],XY(x,y,w,h),skia.SamplingOptions(skia.FilterMode.kLinear),q); cv.restore()
def txt(cv,s,f,z,x,y,c,al='l',tr=0.,a=1.): cv.drawPath(tpath(s,f,z,x,y,al,tr),fill(c,a))
def foot(cv,im,x,y,w,h,r=0.,focus=(.5,.42),zoom=1.):
    """his living picture in a window x,y,w,h: focus = where he looks for the middle, zoom 1 = as much as fits"""
    H_,W_=im.shape[:2]; k=max(w/W_,h/H_)*zoom; sw,sh=w/k,h/k; sx=clamp(focus[0]*W_-sw/2,0,W_-sw); sy=clamp(focus[1]*H_-sh/2,0,H_-sh); I=skia.Image.fromarray(np.ascontiguousarray(np.dstack([im,np.full((H_,W_),255,np.uint8)])),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kOpaque_AlphaType)
    cv.save(); cv.clipPath(rp(x,y,w,h,r),skia.ClipOp.kIntersect,True); cv.drawImageRect(I,XY(sx,sy,sw,sh),XY(x,y,w,h),skia.SamplingOptions(skia.CubicResampler.Mitchell()),skia.Paint(AntiAlias=True)); cv.restore()
def person(cv,p,x,y,c0='#0E1B2C',c1='#1B3148',rim='#FFD9A0',side_=1,w=2.4,a=.9):
    """a figure in its room: dark cloth, light on the side of the lamp"""
    b=p.getBounds(); q=xform(p,1,1,x,y); cv.drawPath(q,G((x+b.left(),y),(x+b.right(),y),[c0,c1] if side_>0 else [c1,c0])); cv.save(); cv.clipPath(q,skia.ClipOp.kIntersect,True); cv.translate(-side_*w*1.1,w*.5); cv.drawPath(q,stroke(rim,w*1.5,a)) if 0 else None; cv.restore()
    cv.save(); cv.clipPath(q,skia.ClipOp.kIntersect,True); m=xform(p,1,1,x-side_*w*1.6,y+w*.7); o=skia.Op(q,m,skia.PathOp.kDifference_PathOp); o is not None and cv.drawPath(o,fill(rim,a)); cv.restore()

def man(cx,y,k,cap=''):
    """head and shoulders of a man from the front as one outline: k = width of the shoulders, y = top of the head, cap: '' 'hair' 'koofi'"""
    m=lambda L:PP.cs([(cx+a*k,y+b*k) for a,b in L]+[(cx-a*k,y+b*k) for a,b in L[::-1]],.85); q=lambda L,s:PP.cs([(cx+a*k,y+b*k) for a,b in L],s)
    o=[m([(0,0),(.075,.012),(.128,.060),(.147,.135),(.143,.215),(.122,.290),(.080,.350),(.030,.374)]),q(((-.082,.28),(.082,.28),(.088,.40),(.150,.452),(.300,.492),(.420,.545),(.478,.640),(.505,.80),(.520,1.05),(-.520,1.05),(-.505,.80),(-.478,.640),(-.420,.545),(-.300,.492),(-.150,.452),(-.088,.40)),.7)]+[oval(cx+s*.150*k,y+.205*k,.018*k,.040*k,-s*8) for s in (-1,1)]
    if cap=='koofi': o.append(q(((-.143,.085),(-.128,-.022),(-.05,-.040),(.05,-.040),(.128,-.022),(.143,.085)),.4))
    if cap=='hair': o.append(m([(0,-.022),(.090,-.010),(.150,.045),(.162,.110),(.146,.160),(.10,.12)]))
    return union(*o)
def turn3(w,h,ry,sc,cx,cy,rz=0.,pivot=(.5,.5),eye=.5,H=1080,d=2300.):
    """matrix for a flat drawn thing (w x h) that turns in space: cv.concat(turn3(620,880,-20,1.,960,500)); ry over 90: draw its back with ry-180"""
    r=lambda q:(math.cos(math.radians(q)),math.sin(math.radians(q))); c,s=r(ry); Y=np.array([[c,0,s,0],[0,1,0,0],[-s,0,c,0],[0,0,0,1.]]); c,s=r(rz); Z=np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1.]]); T=lambda x,y:np.array([[1,0,0,x],[0,1,0,y],[0,0,1,0],[0,0,0,1.]]); P_=np.eye(4); P_[3,2]=-1/d; e=H*eye
    M=(T(cx,e)@P_@T(0,cy-e)@Z@Y@np.diag([sc,sc,1,1.])@T(-w*pivot[0],-h*pivot[1]))[np.ix_([0,1,3],[0,1,3])]; return skia.Matrix.MakeAll(*[float(v) for v in M.flatten()])
