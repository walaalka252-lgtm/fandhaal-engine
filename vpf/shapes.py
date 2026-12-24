"""Things that can be shown: 3,000 line drawings by name, own svg paths, people, heads, land and buildings.
A Shape has a filled outline and pen strokes in units (y down, about 1 unit big); the world decides how it is drawn."""
import difflib
from .g import *
from scipy.interpolate import splprep,splev
_I={}
def icons():
    if not _I: _I.update(json.loads(gzip.open(os.path.join(AS,'icons.json.gz')).read()))
    return _I
def find(q,n=14):
    """names of drawings for a word (english)"""
    I=icons(); q=q.lower().strip().replace(' ','-'); r=[]
    for k,v in I.items():
        tg=v[0].split(); s=100 if k==q else 80 if k.split('-')[0]==q else 60 if q in k.split('-') else 55 if q in tg else 30 if q in k else 22 if any(q in t for t in tg) else 0
        if s: r.append((s-len(k)*.2,k))
    r=[k for _,k in sorted(r,reverse=True)[:n]]; return r or difflib.get_close_matches(q,list(I),n,.6)
class Shape:
    def __init__(s,key,fill=None,line=None,foot=None,lw=.05): s.key=key; s.fill=fill; s.line=line; s.foot=foot; s.lw=lw; s._r={}; s._u=None
    def area(s):
        """closed outline of the whole thing: the fill, or the strokes as thick tubes"""
        if s._u is None:
            if s.fill is not None: s._u=s.fill
            else:
                p=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=s.lw*1000,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join); q=skia.Path(); big=xform(s.line,1000,1000,0,0)
                try: p.getFillPath(big,q)
                except Exception: q=skia.skcms and skia.FillPathWithPaint(big,p) if hasattr(skia,'FillPathWithPaint') else big
                o=skia.Path(); q=skia.Simplify(q) or q; s._u=xform(q,.001,.001,0,0)
        return s._u
    def edge(s): return s.line if s.line is not None else s.fill
    def box(s): b=s.area().getBounds(); return b.left(),b.top(),b.right(),b.bottom()
    def relief(s,px,round_=None,pad=.10):
        """mask, height and slope of the shape at px pixels per unit (kept): dict m,h,nx,ny,x0,y0 (px of the corner)"""
        k=(int(round(px)),round_)
        if k not in s._r:
            if len(s._r)>5: s._r.clear()
            x0,y0,x1,y1=s.box(); p=pad*px+6; w,h=int((x1-x0)*px+2*p)+1,int((y1-y0)*px+2*p)+1; ox,oy=x0*px-p,y0*px-p; a=np.zeros((h,w,4),np.uint8); sf,cv=on(a); cv.drawPath(xform(s.area(),px,px,-ox,-oy),fill('#FFFFFF')); sf.flushAndSubmit(); m=a[...,3].astype(np.float32)/255; d=cv2.distanceTransform((a[...,3]>100).astype(np.uint8),cv2.DIST_L2,5); R=(round_*px) if round_ else (s.lw*px*.5 if s.fill is None else min(.075*px,max(4.,float(np.percentile(d[d>0],97)) if (d>0).any() else 4.))); R=max(2.5,R); q=1-np.clip(d/R,0,1); hh=np.sqrt(np.clip(1-q*q,0,1)); hh=cv2.GaussianBlur(hh,(0,0),max(.8,R*.16)); nx=cv2.Sobel(hh,cv2.CV_32F,1,0,ksize=3)/8*R; ny=cv2.Sobel(hh,cv2.CV_32F,0,1,ksize=3)/8*R; s._r[k]=dict(m=m,h=hh*m,nx=nx,ny=ny,x0=ox,y0=oy,R=R,d=d)
        return s._r[k]
_S={}
def _pathof(ds,k=1/24.,o=-.5):
    p=skia.Path()
    for d in ds: p.addPath(svgp(d))
    return xform(p,k,k,o,o)
def icon(name):
    k='i:'+name
    if k not in _S:
        I=icons(); n=name if name in I else (find(name,1) or ['circle'])[0]; v=I[n]; ln=_pathof(v[1]); _S[k]=Shape(k,None,ln,lw=.060); b=ln.computeTightBounds(); w=max(b.width(),b.height(),.2); q=xform(ln,.92/w,.92/w,-.92/w*(b.left()+b.right())/2,-.92/w*(b.top()+b.bottom())/2); _S[k]=Shape(k,None,q,lw=.056)
        if len(v)>2: f=_pathof(v[2]); _S[k].solid=xform(f,.92/w,.92/w,-.92/w*(b.left()+b.right())/2,-.92/w*(b.top()+b.bottom())/2)
    return _S[k]
def custom(spec):
    """{'d': ['M..'], 'box': [x,y,w,h], 'fill': true}: an own drawing"""
    ds=spec['d'] if isinstance(spec['d'],list) else [spec['d']]; k='c:%d'%(hash(json.dumps(spec,sort_keys=True))%10**9)
    if k not in _S:
        x,y,w,h=spec.get('box',[0,0,100,100]); u=1/max(w,h); p=skia.Path()
        for d in ds: p.addPath(svgp(d))
        p=xform(p,u,u,-(x+w/2)*u,-(y+h/2)*u); _S[k]=Shape(k,p,p,lw=.03) if spec.get('fill') else Shape(k,None,p,lw=spec.get('lw',.05))
    return _S[k]
# ---- people. metres, feet at y=0, up is negative
def _uni(ps):
    b=skia.OpBuilder()
    for q in ps: b.add(xform(q,2000,2000,0,0),skia.PathOp.kUnion_PathOp)
    return xform(b.resolve(),1/2000.,1/2000.,0,0)
def _limb(a,b,ra,rb):
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=max(1e-6,np.linalg.norm(d)); n=np.array([-d[1],d[0]])/L; p=poly([a+n*ra,b+n*rb,b-n*rb,a-n*ra],True); p2=skia.Path(); p2.addCircle(float(a[0]),float(a[1]),float(ra)); p3=skia.Path(); p3.addCircle(float(b[0]),float(b[1]),float(rb)); return _uni([p,p2,p3])
def _ell(x,y,rx,ry,rot=0): p=skia.Path(); p.addOval(skia.Rect.MakeLTRB(-rx,-ry,rx,ry)); m=skia.Matrix(); m.setRotate(rot); m.postTranslate(x,y); p.transform(m); return p
def _blob(*q,k=1.0): return spline(q,True,k)
def _up(p): return xform(p,1,-1,0,0)
PROF=[(-.92,-.80),(-.83,-.585),(-.64,-.43),(-.44,-.315),(-.335,-.16),(-.322,.02),(-.352,.17),(-.418,.31),(-.468,.47),(-.470,.65),(-.402,.82),(-.255,.945),(-.050,.998),(.150,.974),(.304,.884),(.386,.768),(.412,.664),(.408,.606),(.392,.562),(.412,.502),(.448,.434),(.480,.378),(.478,.342),(.440,.322),(.409,.308),(.418,.281),(.455,.247),(.447,.215),(.417,.203),(.444,.184),(.445,.152),(.409,.127),(.393,.099),(.408,.062),(.401,.016),(.352,-.020),(.262,-.030),(.180,-.052),(.128,-.105),(.112,-.20),(.128,-.31),(.190,-.415),(.330,-.505),(.470,-.62),(.555,-.80)]
def _smoothline(q,n=420,s=.00004,pw=.5):
    p=np.array(q,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T)**pw)]; tck,_=splprep(p.T,u=d/d[-1],s=s,k=3); x,y=splev(np.linspace(0,1,4000),tck); L=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]; v=np.linspace(0,L[-1],n); return np.c_[np.interp(v,L,x),np.interp(v,L,y)]
PP=_smoothline(PROF)
def headpts(cut=-.60): return PP[PP[:,1]>=cut]
def head(face=1):
    """a head from the side, chin at 0, crown at -1"""
    k='head%d'%face
    if k not in _S: q=headpts(); q=np.c_[q[:,0]*face,-q[:,1]]; _S[k]=Shape(k,poly(np.vstack([q,[[q[-1,0],.62],[q[0,0],.62]]]),True),poly(q),lw=.02)
    return _S[k]
def bust():
    """head and shoulders from the front, crown at -1, shoulders at 0"""
    if 'bust' not in _S:
        R=[(0,1.0),(.075,.992),(.150,.955),(.203,.885),(.222,.790),(.219,.700),(.200,.615),(.168,.535),(.150,.480),(.150,.430),(.200,.395),(.330,.355),(.455,.300),(.535,.215),(.575,.095),(.590,.0)]; q=_smoothline([(-x,y) for x,y in R[::-1][:-1]]+R,420,.00002); q=np.c_[q[:,0],-q[:,1]]; _S['bust']=Shape('bust',poly(np.vstack([q,[[q[-1,0]*1.04,1.3],[q[0,0]*1.04,1.3]]]),True),poly(q),lw=.02)
    return _S['bust']
def _human(hd=.061,sh=.122,wa=.078,hp=.088,leg=.475,th=(.052,.036),cf=(.036,.024),arm=(.165,.155),ar=(.030,.023,.018),lean=0,la=(18,-4),ra=(-16,-22),lh=(-20,-6),rh=(22,46),neck=.040):
    A=lambda o,l,a:(o[0]+l*math.sin(math.radians(a)),o[1]-l*math.cos(math.radians(a))); hipy=leg; tl=1-2*hd*1.12-neck-leg; hip=(0,hipy); st=A(hip,-tl,-lean); ne=A(st,-neck,-lean*1.7); hc=(ne[0]+.012+.0015*lean,ne[1]+hd*1.02); o_=[]; k,c=leg*.52,leg*.46
    for (a1,a2),ox in ((la,-.014),(ra,.014)): o=(hip[0]+ox,hip[1]); kn=A(o,k,a1); an=A(kn,c,a2); o_+=[_limb(o,kn,*th),_limb(kn,an,*cf),_ell(an[0]+.030,an[1]-.012,.050,.020,4)]
    wm=(mix(hip[0],st[0],.42),mix(hip[1],st[1],.42)); o_.append(_blob((st[0]-sh*.86,st[1]-.012),(st[0],st[1]+.016),(st[0]+sh*.86,st[1]-.012),(st[0]+sh*.80,st[1]-.09),(wm[0]+wa,wm[1]),(hip[0]+hp,hip[1]+.01),(hip[0]+hp*.8,hip[1]-.05),(hip[0]-hp*.8,hip[1]-.05),(hip[0]-hp,hip[1]+.01),(wm[0]-wa,wm[1]),(st[0]-sh*.80,st[1]-.09),k=1.8))
    for (a1,a2),ox in ((lh,-sh*.80),(rh,sh*.80)): o=(st[0]+ox,st[1]-.030); el=A(o,arm[0],a1); ha=A(el,arm[1],a2); o_+=[_limb(o,el,ar[0],ar[1]),_limb(el,ha,ar[1],ar[2]),_ell(ha[0],ha[1]-.012,.019,.026)]
    o_+=[_limb(st,(ne[0],ne[1]+.02),hd*.52,hd*.46),_ell(hc[0],hc[1],hd*.86,hd*1.08,-4)]; return o_,dict(hip=hip,st=st,hc=hc)
PEOPLE=('socda','qof','nin','naag','gabadh','wiil','ilmo','carruur','arday','oday','fadhi','taagan','farxad','ordaya')
def person(kind,seed=0):
    """walking and standing people: socda/qof/nin man walking, taagan man standing, naag woman, ilmo baby, carruur child, arday pupil with a bag, oday old man, fadhi someone on a chair, farxad arms up"""
    kind={'qof':'taagan','nin':'taagan','gabadh':'naag','wiil':'arday'}.get(kind,kind); k='p:%s%d'%(kind,seed%6)
    if k in _S: return _S[k]
    r=np.random.RandomState(seed%6+11); j=lambda a:1+a*(r.rand()-.5)*2; H=1.74
    if kind=='fadhi':
        q=PP[PP[:,1]>=-.22]-np.array([.36,0]); a=math.radians(9); q=np.c_[-q[:,0],q[:,1]]; hd=np.c_[q[:,0]*math.cos(a)-q[:,1]*math.sin(a),q[:,0]*math.sin(a)+q[:,1]*math.cos(a)]*.262+[-.352,1.075]; tor=_blob((.125,.50),(.128,.62),(.098,.78),(.040,.93),(-.045,1.045),(-.120,1.085),(-.200,1.060),(-.232,.985),(-.222,.880),(-.180,.770),(-.130,.660),(-.110,.560),(-.02,.470),(.09,.465))
        L=[poly(hd,True),tor,_limb((.02,.535),(-.455,.545),.092,.070),_limb((-.455,.540),(-.425,.120),.064,.043),_blob((-.375,.115),(-.370,.010),(-.480,.0),(-.640,.004),(-.655,.032),(-.560,.070),(-.470,.125)),_limb((.02,.525),(-.415,.530),.090,.068),_limb((-.415,.525),(-.285,.110),.062,.042),_blob((-.235,.105),(-.228,.008),(-.340,.0),(-.490,.004),(-.505,.030),(-.410,.068),(-.325,.118)),_limb((-.125,.985),(-.372,.668),.060,.046),_limb((-.372,.668),(-.368,.985),.045,.031),_ell(-.366,1.030,.040,.052,-8),_limb((-.150,1.00),(-.222,1.150),.082,.060)]
        ch=lambda x0,y0,x1,y1,w_:_limb((x0,y0),(x1,y1),w_,w_); L+=[ch(-.215,.440,.225,.440,.016),ch(-.190,.440,-.215,.012,.0135),ch(.195,.440,.255,.012,.0135),ch(.195,.440,.275,.985,.0135),ch(.215,.60,.232,.60,.012),ch(-.205,.20,.225,.20,.009),_blob((.236,.78),(.262,.985),(.290,.985),(.264,.78))]; p=_uni(L); H=1.
    elif kind=='naag':
        a,b,c=.105*j(.06),.235*j(.10),.315*j(.14); L=[(0,1.672),(.040,1.665),(.078,1.632),(a*.98,1.560),(.106,1.470),(.150,1.395),(b*.92,1.300),(b*1.05,1.120),(b*1.06,.930),(b*1.00,.760),(c*.93,.420),(c*1.02,.040),(c*.98,.0)]; p=_blob(*(L+[(-x,y) for x,y in L[::-1][:-1]])); H=1.
    elif kind in('taagan','farxad'):
        s_=.215*j(.10); w_=.150*j(.08); L=[(.066,1.465),(s_*.82,1.435),(s_*1.08,1.350),(s_*.92,1.180),(w_*1.03,1.000),(w_*1.10,.860),(w_*1.0,.800)]; d=.02+.05*r.rand(); b_=[_blob(*(L+[(-x,y) for x,y in L[::-1]])),_limb((0,1.40),(0,1.54),.064,.052),_ell(0,1.628,.085,.114),_limb((.070,.86),(.085+d,.06),.082,.052),_limb((-.070,.86),(-.085-d,.06),.082,.052),_ell(.100+d,.028,.062,.030),_ell(-.100-d,.028,.062,.030)]
        for sd in (1,-1): b_+=[_limb((sd*s_*.94,1.365),(sd*s_*1.10,1.080),.050,.040),_limb((sd*s_*1.10,1.080),(sd*s_*(1.02+.16*r.rand()),.810),.040,.031)] if kind=='taagan' else [_limb((sd*s_*.90,1.375),(sd*.345,1.560),.050,.040),_limb((sd*.345,1.560),(sd*.330,1.840),.040,.030),_ell(sd*.328,1.880,.034,.046)]
        p=_uni(b_); H=1.
    elif kind=='ilmo': p=_uni([_blob((-.30,.30),(-.18,.41),(.06,.43),(.24,.42),(.30,.33),(.20,.24),(-.05,.22),(-.26,.20)),_ell(.345,.475,.142,.150,-8),_ell(.215,.52,.026,.040,20),_ell(-.25,.24,.135,.13),_limb((.17,.31),(.23,.16),.052,.044),_limb((.23,.16),(.24,.045),.043,.036),_ell(.275,.03,.052,.026),_limb((.07,.30),(.05,.16),.05,.043),_limb((.05,.16),(.08,.045),.042,.036),_ell(.115,.03,.05,.026),_limb((-.22,.20),(-.10,.07),.080,.056),_limb((-.10,.07),(-.30,.045),.050,.036),_ell(-.34,.05,.036,.045),_limb((-.28,.22),(-.22,.07),.078,.056),_limb((-.22,.07),(-.43,.05),.05,.036),_ell(-.47,.06,.034,.045)]); H=.95
    else:
        kw={'socda':dict(sh=.136,wa=.090,hp=.092,la=(17,-3),ra=(-15,-21),lh=(-18,-4),rh=(19,34)),'carruur':dict(hd=.098,sh=.112,wa=.086,hp=.092,leg=.41,th=(.055,.042),cf=(.040,.030),arm=(.140,.130),ar=(.033,.028,.023),la=(20,-2),ra=(-14,-26),lh=(-34,-14),rh=(30,58),neck=.022),'arday':dict(hd=.070,sh=.120,wa=.078,hp=.084,la=(19,-3),ra=(-15,-24),lh=(-16,2),rh=(20,52)),'oday':dict(hd=.068,sh=.118,wa=.090,hp=.092,leg=.44,lean=13,la=(9,-3),ra=(-9,-13),lh=(-10,6),rh=(16,46),neck=.028),'ordaya':dict(sh=.130,wa=.086,hp=.090,lean=14,la=(52,10),ra=(-28,-78),lh=(-58,20),rh=(48,118))}.get(kind,dict(sh=.136,wa=.090,hp=.092,la=(17,-3),ra=(-15,-21),lh=(-18,-4),rh=(19,34))); L,m=_human(**kw); H={'carruur':1.15,'arday':1.55,'oday':1.62}.get(kind,1.74)
        if kind=='arday': st=m['st']; L.append(rrp(st[0]-.225,st[1]-.250,.18,.254,.055))
        if kind=='oday': st=m['st']; h=m['hip']; hc=m['hc']; L+=[_blob((h[0]-.096,h[1]+.045),(h[0],h[1]+.050),(h[0]+.096,h[1]+.045),(h[0]+.118,h[1]-.10),(h[0]+.126,h[1]-.24),(h[0]+.124,h[1]-.335),(h[0],h[1]-.342),(h[0]-.124,h[1]-.335),(h[0]-.126,h[1]-.24),(h[0]-.116,h[1]-.10)),rrp(hc[0]-.060,hc[1]+.030,.115,.050,.016),_ell(hc[0]-.012,hc[1]-.070,.042,.050),_limb((st[0]+.27,st[1]-.225),(st[0]+.318,.012),.011,.009)]
        p=_uni(L)
    if seed%2 and kind in('taagan','naag'): p=xform(p,-1,1,0,0)
    p=xform(p,H,-H,0,0); _S[k]=Shape(k,p,p,foot=0.,lw=.02); return _S[k]
def crowd(seed,n,width,hole=0.,spread=.5):
    """n people side by side in one outline, metres; hole = free half width in the middle"""
    k='cr:%d:%d:%g:%g'%(seed,n,width,hole)
    if k not in _S:
        r=np.random.RandomState(seed); L=[]; xs=np.linspace(-width/2,width/2,n)+r.uniform(-spread,spread,n)*width/n
        for i,x in enumerate(xs):
            if abs(x)<hole: x=math.copysign(hole+r.rand()*.4,x or 1)
            q=person(('taagan','naag','taagan','naag','socda','oday')[r.randint(6)],int(r.randint(6))).fill; f=.93+.12*r.rand(); L.append(xform(q,f,f,float(x),0))
        p=_uni(L); _S[k]=Shape(k,p,p,foot=0.,lw=.02)
    return _S[k]
# ---- places: closed outlines, x -1..1 , y up is negative, down to .9
def _land(k,y,x): return Shape(k,poly(np.vstack([np.c_[x,-y],[[x[-1],1.2],[x[0],1.2]]]),True),poly(np.c_[x,-y]),foot=0.,lw=.012)
def place(kind,seed=0,layer=0):
    k='l:%s%d%d'%(kind,seed,layer)
    if k in _S: return _S[k]
    r=np.random.RandomState(seed*7+layer*13+3); x=np.linspace(-1.4,1.4,700); f=lambda fr,ph:np.sin(x*fr+ph)
    if kind in('buuro','mountains'):
        y=np.zeros_like(x)
        for i in range(5+2*layer): c=r.uniform(-1.3,1.3); h=(.42 if layer==0 else .22)*r.uniform(.55,1.); w=h*r.uniform(.85,1.35); y=np.maximum(y,h*(1-np.abs(x-c)/w))
        y+=.018*np.interp(x,np.linspace(-1.4,1.4,90),r.uniform(-1,1,90))*(y>.02); y+=.03
    elif kind in('ciid','dunes'): y=.07+.085*f(2.1,r.rand()*6)+.05*f(3.7,r.rand()*6)-.03*np.abs(f(2.9,r.rand()*6)); y=y-y.min()+.02
    elif kind in('magaalo','city'):
        y=np.full_like(x,.02); c=-1.4
        while c<1.4: w=r.uniform(.05,.13); h=r.uniform(.12,.46 if layer==0 else .30)*(1.0 if r.rand()<.8 else 1.35); m=(x>=c)&(x<c+w*.92); y[m]=h; c+=w
    elif kind in('miyi','field'): y=.05+.03*f(1.7,r.rand()*6)+.012*f(5.3,r.rand()*6)
    else: y=.02+.010*f(9,r.rand()*6)
    _S[k]=_land(k,y,x); return _S[k]
def rings(n=5):
    k='rings%d'%n
    if k not in _S:
        p=skia.Path()
        for i in range(n): p.addCircle(0,0,.5*(i+1)/n)
        _S[k]=Shape(k,None,p,lw=.02)
    return _S[k]
def glyph(txt,font):
    """a word or number as a shape, cap height = 1"""
    k='g:%s:%s'%(txt,font)
    if k not in _S: s=1/max(.2,capheight(font,1.0)); w=tw(txt,font,s,-.015); _S[k]=Shape(k,tpath(txt,font,s,-w/2,.5,'l',-.015),None,lw=.03); _S[k].w=w
    return _S[k]
def get(spec,seed=0):
    """a name ('ship', 'qof:naag'), or an own drawing"""
    if isinstance(spec,Shape): return spec
    if isinstance(spec,dict): return custom(spec)
    if spec in PEOPLE or spec.startswith('qof:'): return person(spec.split(':')[-1],seed)
    return {'head':lambda:head(1),'madax':lambda:head(1),'bust':bust}.get(spec,lambda:icon(spec))()
