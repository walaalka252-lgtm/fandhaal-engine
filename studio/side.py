"""Beside him: the speaker stays in the picture nearly all the time and the drawing happens next to him. He goes from the whole film into a window (a panel, a rounded box, a circle), moves on
from window to window without a cut, and comes back. Without a speaker the same pictures take the whole sheet.
A skill made with it: SK=Skill(…,'2D',…,place=beside,into=LIVE,turn=over,window=f,ground=f,lays=dict(tall=(…),wide=(…)),sub='tone'|'pill'), pic=pics(SK), test=beside_test.
A picture: @pic(use,like,…,lay=(names of the windows that suit it)) def name(B,p): A=B.A (x,y,w,h,cx,cy,u,wide) … return paint(S,t); it paints only inside A, the ground, him, the turn and the camera are made here."""
from .blad import *
from .blad import _photo,_frame,_fillpoly
from . import blad as _b
from .design import kin,lab
from vpf import shapes as _sh
SMP=skia.SamplingOptions(skia.CubicResampler.Mitchell()); LIN_=lambda x:clamp(x); POP=bez(.30,1.35,.45,1.); SWIFT=bez(.16,.90,.25,1.)
# ---------------------------------------------------------------- where he is and where the drawing is
TALL=dict(kor=dict(him=(44,1006,992,800,58),A=(64,120,952,836),sub=(1716,0,540,860)),hoos=dict(him=(44,92,992,742,58),A=(64,880,952,716),sub=(1716,1,540,900)),goobo=dict(him=(350,1222,380,380,190),A=(64,130,952,1040),sub=(1720,1,540,900)),weyn=dict(him=(44,420,992,1180,58),A=(64,110,952,270),sub=(1716,1,540,900)))
WIDE=dict(bidix=dict(him=(-2,-2,966,1084,0),A=(1020,96,838,790),sub=(994,1,1440,800)),midig=dict(him=(1212,96,636,800,52),A=(84,96,1072,800),sub=(1002,1,960,1300)),geeska=dict(him=(72,474,560,424,52),A=(690,90,1150,806),sub=(1002,1,960,1300)),goobo=dict(him=(1500,560,340,340,170),A=(84,90,1370,806),sub=(1002,1,960,1300)),weyn=dict(him=(700,84,1140,816,52),A=(84,120,560,760),sub=(1002,1,960,1300)))
NONE=dict(tall=dict(him=None,A=(64,190,952,1280),sub=(1700,1,540,900)),wide=dict(him=None,A=(110,84,1700,816),sub=(1002,1,960,1300)))
class Area:
    def __init__(s,x,y,w,h): s.x,s.y,s.w,s.h=x,y,w,h; s.cx,s.cy=x+w/2,y+h/2; s.x1,s.y1=x+w,y+h; s.wide=w>h*1.22; s.u=min(w/950.,h/950.) if not s.wide else min(w/1400.,h/800.)
    def cut(s,k,gap=.03,side=None):
        """two parts: above/below (k = the share of the first), or left/right when it is broad"""
        if side is None: side=s.wide
        if side: a=s.w*k; g=s.w*gap; return Area(s.x,s.y,a-g/2,s.h),Area(s.x+a+g/2,s.y,s.w-a-g/2,s.h)
        a=s.h*k; g=s.h*gap; return Area(s.x,s.y,s.w,a-g/2),Area(s.x,s.y+a+g/2,s.w,s.h-a-g/2)
    def inn(s,d,e=None): e=d if e is None else e; return Area(s.x+d,s.y+e,s.w-2*d,s.h-2*e)
    def cols(s,n,g): w=(s.w-g*(n-1))/n; return [Area(s.x+i*(w+g),s.y,w,s.h) for i in range(n)]
    def rows(s,n,g): h=(s.h-g*(n-1))/n; return [Area(s.x,s.y+i*(h+g),s.w,h) for i in range(n)]
def _lays(F): k='tall' if F.tall else 'wide'; q=dict(TALL if F.tall else WIDE); q.update((getattr(F.sk,'lays',None) or {}).get(k,{})); return q
def beside_test(F,L):
    """gives every picture its window: never the same twice in a row when it suits several"""
    Q=_lays(F); old=None
    for n,p in enumerate(L):
        if F.faceless: p.lay=dict(NONE['tall' if F.tall else 'wide']); p.layn=''; p.lay.update((getattr(F.sk,'lays',None) or {}).get('none_tall' if F.tall else 'none_wide',{}))
        else:
            c=[x for x in (p.R.get('lay') or ('kor','hoos','goobo') if F.tall else p.R.get('layw') or ('bidix','midig','geeska')) if x in Q]; c=[x for x in c if x!=old] or c; p.layn=c[(n+F.sd//7919+F.sd)%len(c)] if len(c)>1 else c[0]; old=p.layn; p.lay=Q[p.layn]; p.R=dict(p.R,him=True,live=True,wet=_b.LIVE)
        for k in ('icon','icons','a_icon','b_icon'):
            for x in ([p.o[k]] if isinstance(p.o.get(k),str) else p.o.get(k) or []):
                if x and not _sh.find(x,1): raise Bad('picture %d (%s): there is no drawing for "%s". Take a plain english word (clock, money, phone, heart …)'%(p.i+1,p.n,x))
    F.subat=lambda t:subat(F,t)
def pics(SK):
    def pic(use,like='',lay=None,layw=None,soon=None,**k):      # soon = the picture is empty until its first event: it comes at the latest so many seconds in
        g=SK.pic(use,like,**k)
        def f(fn): g(fn); SK.PICS[fn.__name__.rstrip('_')].update(lay=lay,layw=layw,soon=soon); return fn
        return f
    return pic
OUT_=.70; MOVE=1.05      # the turn between two pictures, and how long his window is on its way (both pictures show it on the same way)
def _cross(A,B,k): return mix8(A,B,smooth(k))
def over(F,i): return (_cross,OUT_) if not F.faceless else F.sk.turn0(F,i)
def beside(F,R,k):
    p=R[0]
    def mk(): mk.d=Side(F,p,k,mk); return Drawn(F,mk.d.film_)
    mk.him=False; mk.live=not F.faceless; mk.back=1.10 if not F.faceless else F.sk.into[1]; mk.L=p.lay; mk.prev=F.runs[k-1][-1].lay if k else None; mk.p=p; mk.y=lambda t:mix(1560. if F.tall else 1000.,p.lay['sub'][0],inn_(mk,t)) if not F.faceless else p.lay['sub'][0]; mk.film=F; mk.place=True; return mk
def foto(B,f,cv,x,y,w,h,k):
    """his living picture in the window: the whole face, a little above the middle"""
    F=B.F; W,H=F.W,F.H; fx,fy=F.face; z=max(w/W,h/H)*mix(1.,1.02,k); X=clamp(x+w/2-fx*z,x+w-W*z,x); Y=clamp(y+h*mix(fy/H,.47,k)-fy*z,y+h-H*z,y); im=skia.Image.fromarray(np.ascontiguousarray(np.dstack([f,np.full(f.shape[:2],255,np.uint8)])),colorType=skia.kBGRA_8888_ColorType); cv.save(); cv.translate(X,Y); cv.scale(z,z); cv.drawImage(im,0,0,SMP); cv.restore()
def inn_(mk,t):
    """0 he fills the film … 1 he is in his window"""
    if mk.film.faceless: return 1.
    a=1. if mk.go_in else P(t,mk.p.t0+.02,1.15,GO); b=0. if mk.go_out else P(t,mk.t1-1.10,1.06,GO); return a*(1-b)
def where(mk,t):
    """his window now: x,y,w,h,r and how much he is in it"""
    F=mk.film; k=inn_(mk,t); q=np.array(mk.L['him'],float)
    if mk.go_in: q=mix(np.array(mk.prev['him'],float),q,P(t,mk.p.t0,getattr(F.sk,'move',MOVE),EASY))
    n=F.runs[mk.k+1][0].lay if mk.go_out and mk.k+1<len(F.runs) else None; tn=mk.t1-getattr(F.sk,'out',OUT_)
    if n and t>tn: q=mix(q,np.array(n['him'],float),P(t,tn,getattr(F.sk,'move',MOVE),EASY))
    a=np.array((0,0,F.W,F.H,0),float); v=mix(a,q,k); v[4]=q[4]*min(1.,k*1.5); return v,k
def subat(F,t):
    """the subtitles: middle, breadth, and 0 = they stand on him … 1 = on the page"""
    d=(F.W/2,F.W*.83,1. if F.faceless else 0.); q=[q for q in F.shots if q['a']<=t<q['b']+.02 and hasattr(q['mk'],'L')]
    if not q: return d
    mk=q[-1]['mk']; k=inn_(mk,t); y,dark,cx,mw=mk.L['sub']
    if mk.go_in: j=P(t,mk.p.t0+.05,.85,EASY); o=mk.prev['sub']; dark,cx,mw=mix(o[1],dark,j),mix(o[2],cx,j),mix(o[3],mw,j)
    return mix(d[0],cx,k),mix(d[1],mw,k),mix(d[2],dark,smooth((k-.62)/.30))
class Side(Blad):
    def __init__(s,F,p,k,mk): s.A=Area(*p.lay['A']); s.lay=p.layn; s.mood=(p.i+F.sd//7919); s.t0=p.t0+(.26 if mk.go_in else 0.); super().__init__(F,p,k,mk); s.g=s.f; s.f=s.film_
    def film_(s,t):
        mk,F,C=s.mk,s.F,s.T; S=s.sheet(); cv=S.cv; A=s.A; sp=not F.faceless
        if sp: (x,y,w,h,r),k=where(mk,t)
        else: k=1.
        bg=F.sk.ground(s,S,t); al=1. if not sp else smooth((k-.45)/.45); gone=P(t,mk.t1-OUT_-.08,.42,LIN) if mk.go_out and t<F.dur and mk.t1<F.dur and sp and not hasattr(F.sk,'out') else 0.; al*=1-gone; lt=S.lt
        if al>.004:
            u=clamp((t-s.p.t0)/max(1.,mk.t1-s.p.t0)); z=1.+(0. if getattr(s,'still',False) else .028*u); up_=(mk.L['him'][1]>A.y) if sp and mk.L['him'] else True; dy=(-70 if up_ else 70)*gone**2*(0 if getattr(s,'still',False) else 1)
            for c in (cv,lt): c.save(); c.translate(A.cx,A.cy+dy+ (0 if not sp or getattr(s,'still',False) else 36*(1-smooth((k-.2)/.8)))); c.scale(z,z); c.translate(-A.cx,-A.cy); al<.996 and c.saveLayerAlpha(None,int(255*al))
            s.g(S,t)
            for c in (cv,lt): al<.996 and c.restore(); c.restore()
        if sp and k<.9995 or sp:
            q=rrp(x,y,w,h,r); F.sk.window(s,S,q,(x,y,w,h,r),k,t,False); lt.save(); lt.clipPath(q,True); lt.clear(0); lt.restore(); cv.save(); cv.clipPath(q,True); foto(s,_frame(s,t,k),cv,x,y,w,h,k); cv.restore(); F.sk.window(s,S,q,(x,y,w,h,r),k,t,True)
        return s.flat(S,bg)
    def flat(s,S,bg):
        """white stays white: no melting of bright things. What lies on S.lt glows a little"""
        S.sa.flushAndSubmit(); S.sb.flushAndSubmit(); a=S.a[...,3:4].astype(np.float32)/255.; o=bg.astype(np.float32)*(1-a)+S.a[...,:3]
        if S.b[::8,::8].any(): L=S.b[...,:3].astype(np.float32); q=cv2.resize(L,(S.W//4,S.H//4),interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(q,(0,0),3.)*.55+cv2.GaussianBlur(q,(0,0),10.)*.40; o+=L+cv2.resize(q,(S.W,S.H),interpolation=cv2.INTER_LINEAR)
        im=np.clip(o+.5,0,255).astype(np.uint8); return im if s.q==1. else cv2.resize(im,(s.W,s.H),interpolation=cv2.INTER_CUBIC)
def page(B,cols,at=(.5,.4),r=1.1,key='p'):
    """a still ground, made once"""
    return B.bg(at,r,1.,cols,key,None)
def haze(cv,x,y,r,col,a): cv.drawCircle(x,y,r,skia.Paint(AntiAlias=True,Dither=True,Shader=rad((x,y),r,[(col,a),(col,a*.55),(col,a*.16),(col,0.)],[0,.35,.70,1.])))
# ---------------------------------------------------------------- drawing
def soft_(cv,path,dy=18.,bl=26.,a=.22,c='#000000'): cv.save(); cv.translate(0,dy); cv.drawPath(path,fill(c,a,MaskFilter=bmask(bl))); cv.restore()
def vgrad(y0,y1,cols,pos=None): return skia.Paint(AntiAlias=True,Shader=lin((0,y0),(0,y1),cols,pos))
def dgrad(x0,y0,x1,y1,cols,pos=None): return skia.Paint(AntiAlias=True,Shader=lin((x0,y0),(x1,y1),cols,pos))
def plane(cv,cx,cy,ry=0.,rx=0.,rz=0.,z=0.,k=1.,f=2300.):
    """the canvas becomes a board in space around (cx,cy): paint with 0,0 = its middle. Degrees; z away from us"""
    a,b,c=(math.radians(v) for v in (rx,ry,rz)); X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]); Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]); R=Y@X@Z*k; n=R[:,2]/k*z; M=np.array([[f*R[0,0],f*R[0,1],f*n[0]],[f*R[1,0],f*R[1,1],f*n[1]],[R[2,0],R[2,1],f+n[2]]]); M[0]+=cx*M[2]; M[1]+=cy*M[2]; M/=M[2,2]; cv.concat(skia.Matrix.MakeAll(*[float(v) for v in M.flatten()]))
def slab(cv,cx,cy,path,depth,side,face,ry=0.,rx=0.,rz=0.,k=1.,n=None,f=2300.,paint=None):
    """a shape with a thickness in space; side=(far colour, near colour); face = colour or Paint; paint(cv) goes on its front"""
    n=n or int(clamp(depth*k/2.2,5,26))
    for i in range(n,0,-1): cv.save(); plane(cv,cx,cy,ry,rx,rz,depth*i/n,k,f); cv.drawPath(path,fill(cmix(side[1],side[0],i/n))); cv.restore()
    cv.save(); plane(cv,cx,cy,ry,rx,rz,0.,k,f); cv.drawPath(path,face if isinstance(face,skia.Paint) else fill(face)); paint and paint(cv); cv.restore()
_I={}
def ipath(name,solid=False):
    """a drawing by an english word, in units of 24, its middle at 0,0. -> (path, is it an area)"""
    if (name,solid) not in _I:
        q=_sh.find(name,1); q=_sh.icons()[q[0]] if q else _sh.icons()['star']; ok=solid and len(q)>2 and q[2]; p=skia.Path(); [p.addPath(svgp(d)) for d in (q[2] if ok else q[1])]; _I[(name,solid)]=(xform(p,1,1,-12,-12),bool(ok))
    return _I[(name,solid)]
def ico(cv,name,x,y,size,col,w=2.,k=1.,solid=False,a=1.):
    """a line drawing that is drawn (k 0..1); w in units of 24"""
    if k<=0 or a<=0: return
    p,ar=ipath(name,solid); cv.save(); cv.translate(x,y); cv.scale(size/24.,size/24.); c=col if isinstance(col,str) else '#FFFFFF'
    if ar: cv.scale(.6+.4*k,.6+.4*k); cv.drawPath(p,fill(c,a*min(1,k*1.5)))
    else: cv.drawPath(trim(p,0,k) if k<.995 else p,stroke(c,w,a))
    cv.restore()
def bits(txt):
    """'waa [hadaf] weyn' -> [(word, stands out)]"""
    o=[]; on_=False
    for w in str(txt).split():
        if '[' in w: on_=True
        o.append((w.replace('[','').replace(']',''),on_))
        if ']' in w: on_=False
    return o
def wrap(txt,font,maxw,maxh,size=400.,lead=1.04,n=3,track=-.012):
    """the best parting into 1 to n lines -> (size, [[(word,out)]])"""
    W_=bits(txt); best=(0,None); m=len(W_)
    if not m: return 10.,[]
    from itertools import combinations
    for k in range(1,min(n,m)+1):
        for c in combinations(range(1,m),k-1):
            q=[0,*c,m]; L=[W_[a:b] for a,b in zip(q,q[1:])]; w=max(tw(' '.join(x for x,_ in l),font,100.,track) for l in L); z=min(size,maxw/w*100.,maxh/((k-1)*lead+.80)); 
            if z>best[0]*1.04: best=(z,L)
    return best
def title(B,cv,txt,A,t,t0,size=400.,al='c',va='m',col=None,acc=None,font=None,how='up',n=3,lead=1.04,skew=0.,step=.018,out=None,track=-.012,gap=.09,mark=None):
    """large letters that fill the area A; the word in [ ] has the second colour. -> (size, lowest line, breadth)"""
    f=font or B.T.f[0]; z,L=wrap(txt,f,A.w*(.97 if skew else 1.),A.h,size,lead,n,track); H_=z*((len(L)-1)*lead+.74); y=(A.y if va=='t' else A.y1-H_ if va=='b' else A.cy-H_/2)+z*.74; j=0; mw=0.; sp=tw('a a',f,z,track)-tw('aa',f,z,track)
    for l in L:
        w=sum(tw(x,f,z,track) for x,_ in l)+sp*(len(l)-1); mw=max(mw,w); x=A.cx-w/2 if al=='c' else A.x if al=='l' else A.x1-w; cv.save()
        if skew: cv.translate(0,y); cv.skew(-skew,0); cv.translate(0,-y); x+=skew*z*.3
        if mark:
            X=x
            for i,(q,o) in enumerate(l):
                w_=tw(q,f,z,track); g=P(t,t0+(j+i)*gap+.30,.45,EASY); o and g>0 and cv.drawRRect(rr(X-z*.05,y-z*.20,(w_+z*.10+(sp if i+1<len(l) and l[i+1][1] else 0))*g,z*.27,z*.05),fill(mark)); X+=w_+sp
        for q,o in l: kin(cv,q,f,z,x,y,t,t0+j*gap,(acc or B.T.acc) if o else (col or B.T.ink),'l',track,step,.75,how,out); x+=tw(q,f,z,track)+sp; j+=1
        cv.restore(); y+=z*lead
    return z,y-z*lead,mw
def line_(B,cv,txt,x,y,size,maxw,t,t0,col=None,al='c',font=None,how='blur',track=0.,out=None):
    """one line of smaller letters"""
    f=font or B.T.f[1]; z=fit(txt,f,size,maxw,track); kin(cv,txt,f,z,x,y,t,t0,col or B.T.ink,al,track,.012,.55,how,out); return z
def put_(cv,txt,font,size,x,y,col,al='c',a=1.,track=0.): cv.drawPath(tpath(txt,font,size,x,y,al,track),fill(col,a))
def count_(txt,k):
    """a number that runs up to itself: '1,500$' with k 0..1"""
    m=re.search(r'\d[\d.,]*',str(txt))
    if not m: return str(txt)
    q=m.group(0).rstrip('.,'); d=re.search(r'[.](\d{1,2})$',q); n=len(d.group(1)) if d else 0; v=float(re.sub(r'[,]','',q) if n else re.sub(r'[.,]','',q)); e=v*k; s_=('{:,.%df}'%n).format(e if n else int(round(e)));
    if ',' not in q and not (n==0 and '.' in q): s_=s_.replace(',','')
    if n==0 and '.' in q: s_=s_.replace(',','.')
    return txt[:m.start()]+s_+txt[m.start()+len(q):]
def pct(txt,d=60.):
    m=re.search(r'\d+(?:[.]\d+)?',str(txt)); return clamp((float(m.group(0)) if m else d)/100.)
def along(pts,k): """the point at the share k of a line of points, and its direction""" ; q=np.asarray(pts,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; s_=clamp(k)*d[-1]; x,y=np.interp(s_,d,q[:,0]),np.interp(s_,d,q[:,1]); a,b=np.interp(min(d[-1],s_+4),d,q[:,0])-np.interp(max(0,s_-4),d,q[:,0]),np.interp(min(d[-1],s_+4),d,q[:,1])-np.interp(max(0,s_-4),d,q[:,1]); return float(x),float(y),math.degrees(math.atan2(b,a))
def curve(p,n=160):
    """a smooth line through some points"""
    p=np.asarray(p,float); from scipy.interpolate import PchipInterpolator; d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,d[-1],n)
    if len(p)<3: return np.c_[np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1])]
    from scipy.interpolate import CubicSpline; return np.c_[CubicSpline(d,p[:,0])(u),CubicSpline(d,p[:,1])(u)]
def part(q,a,b): q=np.asarray(q); n=len(q); i,j=int(clamp(a)*(n-1)),int(math.ceil(clamp(b)*(n-1)))+1; return poly(q[i:max(i+2,j)]) if b>a else skia.Path()
def ring(cv,cx,cy,r,w,k,col,a0=-90.,a=1.,cap='round',sweep=360.):
    if k>0: p=skia.Path(); p.addArc(skia.Rect.MakeLTRB(cx-r,cy-r,cx+r,cy+r),a0,max(.3,sweep*k)); cv.drawPath(p,stroke(col,w,a,cap) if isinstance(col,str) else col)
def heading(B,S,p,A,t0=None,share=.24,ws=.36,size=150,key='title',**k):
    """when the picture has a title: it stands above (or left, when it is broad) and the rest is for the drawing -> (rest, draw(t))"""
    x=p.o.get(key)
    if not x: return A,lambda S,t:None
    a,b=A.cut(ws,.05,True) if A.wide else A.cut(share,.04,False); t1=t0 if t0 is not None else p.T(key,.12); return b,lambda S,t:title(B,S.cv,x,a,t,min(t1,p.t0+1.6),size,'l' if A.wide else 'c','m',**k)
def bob(t,i=0,a=6.,f=.9): return a*math.sin(t*f+i*1.9)
def fall_(t,t0,d=.75): """0..1 with a small bounce at the end"""; u=clamp((t-t0)/d); return (u/.62)**2 if u<.62 else 1-.09*math.sin((u-.62)/.38*math.pi) if u<1 else 1.
__all__=[n for n in dir() if not n.startswith('__')]
