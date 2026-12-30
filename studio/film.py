"""A film for one footage. The one who directs writes a file like films/forty.py: places full of things, a way for the
camera, and what happens on which word. Everything that is the same in every film is here."""
import json, sys, gc
from .stage import *
from . import tex
from .props import *
from vpf import look as _look, media
from vpf.film import drift,bend
glide=bez(.42,0,.28,1); ease=bez(.5,0,.2,1)
# ---------------------------------------------------------------- colours of the footage become colours of things
class Colours:
    """from the colours measured in the footage (or sent): surface, paper, ink, metal, lamp, cool, stamp, wood, body"""
    def __init__(s,lk,sent=None,seed=0):
        P=s.P=_look.Pal(lk,sent,None,seed); h1,h2=P.h1,P.h2; c1=clamp(P.c1*1.0,0,.13); cold=lambda h:120<h<330; s.h1,s.h2=h1,h2; s.surface=hx(.40,clamp(max(c1,.030)*.95,0,.085),h1); s.deep=hx(.30,clamp(c1*.8,.02,.07),h1); s.ink=hx(.235,clamp(c1*.45,.012,.045),h1); s.body=hx(.40,clamp(c1,.04,.10),h1)
        s.two=P.two; w=P.two and 40<h2<112; s.metal='#E6BC5C' if (w or not P.two and not cold(h1)) else '#D99A6C' if P.two and (h2<=40 or h2>330) else '#CDD3D8'; s.metal2='#CDD3D8' if s.metal!='#CDD3D8' else '#E6BC5C'; s.accent=P.ac; s.paper='#EFE6D3' if not cold(h1) or w else '#E8ECEC'; s.wood,s.wood2=('#6B3D1E','#331A0B') if not(cold(h1) and not w) else ('#4A3A30','#1F1712'); lh=h2 if P.two else 75.
        s.lamp=lig(hx(.925,clamp(.055 if not cold(lh) else .035,0,.07),lh if not cold(lh) else 235.)); s.cool=lig(hx(.78,.045,h1 if cold(h1) else 235.)); s.stamp='#A32A1C' if not(h1<45 or h1>345) else '#1F3F74'; s.gold=hx(.86,.115,h2 if w else 84.); s.shade=hx(.12,.02,h1); fam=[q for q in lk.get('fam',[]) if q.get('area',0)>.03]; o_=next((q for q in fam[1:] if q['C']>.018 and min(abs(q['h']-fam[0]['h']),360-abs(q['h']-fam[0]['h']))>35),None); s.second=hx(clamp(o_['L'],.36,.62),clamp(o_['C']*1.7,.045,.11),o_['h']) if o_ else s.surface; s.light=sent is None and lk.get('Lb',0)>.66
        if s.light:      # a room in daylight: light wood, cream paper, sun
            c_=clamp(fam[0]['C'] if fam else .04,.02,.08); s.surface=hx(.785,clamp(c_*1.5,.05,.085),h1); s.deep=hx(.60,clamp(c_*1.6,.05,.09),h1); s.paper=hx(.965,.016,h1); s.wood,s.wood2=hx(.74,.075,65.),hx(.50,.070,55.); s.ink=hx(.24,.02,h1); s.body=s.second; s.lamp=lig('#FFF2E0'); s.cool=lig('#DCE6EE')
        c_=clamp(max(c1,.030),.03,.10); q=h2 if P.two else (h1+38)%360; b=.16 if s.light else 0.      # for a World: '#rrggbb'
        s.main=[hx(L+b*w_,clamp(c_*k,0,.11),h1) for L,k,w_ in ((.24,.8,1.6),(.42,1.,1.5),(.62,.95,1.),(.84,.45,.5))]; s.other=[hx(L+b*w_,clamp(max(c_,.045)*k,0,.12),q) for L,k,w_ in ((.28,.8,1.),(.48,1.1,1.),(.68,1.1,.6),(.87,.5,.4))]; s.warm=hx(.90,.075,lh if not cold(lh) else 70.); s.cold=hx(.80,.065,h1 if cold(h1) else 240.)
    def show(s):
        """the palette of the film, dark to light"""
        return 'main %s | other %s | warm %s | cold %s | accent %s | metal %s%s'%(' '.join(s.main),' '.join(s.other),s.warm,s.cold,s.accent,s.metal,' | a BRIGHT room: daylight' if s.light else '')
# ---------------------------------------------------------------- surfaces
@tex.keep
def _stone(col,seed=1,n=1536,q=1.5):
    f=tex.fb(n,sc=5,oc=7,seed=seed,gain=.55); a,b=tex.cells(n,60,seed+1); cr=np.clip(1-(b-a)/3.,0,1)*(tex.fb(n,sc=6,oc=3,seed=seed+4)>.54); h=2.6*f-1.6*cv2.GaussianBlur(cr.astype(np.float32),(0,0),1.2); k=.62+.75*f-.35*cr; C=np.clip(bgr8(col).astype(np.float32)*k[...,None],0,255).astype(np.uint8); M=np.zeros((n,n,4),np.uint8); M[...,0]=np.clip((.55+.2*f)*255,0,255); return C,h.astype(np.float32),M
@tex.keep
def _linen(col,seed=1,n=1536,q=1.5):
    y,x=np.mgrid[0:n,0:n].astype(np.float32); p=2*np.pi*192/n; w=tex.fb(n,sc=10,oc=3,seed=seed); a=np.sin(x*p+w*2)*.5+.5; b=np.sin(y*p+w*2)*.5+.5; o=(np.sin(x*p/2)*np.sin(y*p/2)>0); h=np.where(o,a**.6,b**.6)*1.1+.5*tex.fb(n,sc=90,oc=2,seed=seed+2); k=.74+.30*h/1.6+(w-.5)*.25; C=np.clip(bgr8(col).astype(np.float32)*k[...,None],0,255).astype(np.uint8); M=np.zeros((n,n,4),np.uint8); M[...,0]=214; return C,h.astype(np.float32),M
@tex.keep
def _sand(col='#C8A26B',seed=1,n=2048,q=1.0):
    w=tex.fb(n,sc=3,oc=3,seed=seed); y,x=np.mgrid[0:n,0:n].astype(np.float32); u=(y*2*np.pi*26/n)+w*9.; r=(np.sin(u)+.35*np.sin(2*u+.8)); g=tex.fb(n,sc=200,oc=2,seed=seed+2); h=5.5*r*(.45+.75*tex.fb(n,sc=4,oc=3,seed=seed+5))+1.4*g; k=.86+.16*(g-.5)*2+.05*r; C=np.clip(bgr8(col).astype(np.float32)*k[...,None],0,255).astype(np.uint8); M=np.zeros((n,n,4),np.uint8); M[...,0]=232; return C,h.astype(np.float32),M
@tex.keep
def _snow(seed=1,n=2048,q=1.0):
    h=26*tex.fb(n,sc=3,oc=4,seed=seed)+1.8*tex.fb(n,sc=160,oc=2,seed=seed+3); k=.95+.05*tex.fb(n,sc=6,oc=4,seed=seed+5); C=np.clip(np.array([250,244,238],np.float32)*k[...,None],0,255).astype(np.uint8); M=np.zeros((n,n,4),np.uint8); M[...,0]=170; return C,h.astype(np.float32),M
def ground(kind,col,col2=None,seed=1):
    """leather, wood, stone, linen, sand, snow, or Water()"""
    if kind=='leather': return Ground(*tex.leather(col,seed=seed),1.5)
    if kind=='wood': return Ground(*tex.wood(col,col2 or '#2A140A',seed=seed,gloss=.34),1.1)
    if kind=='stone': return Ground(*_stone(col,seed),1.5)
    if kind=='linen': return Ground(*_linen(col,seed),1.5)
    if kind=='sand': return Ground(*_sand(col,seed),1.0)
    if kind=='snow': return Ground(*_snow(seed),1.0)
    raise SystemExit('ground: leather, wood, stone, linen, sand, snow, not %r'%kind)
class Water(Ground):
    """the open sea from above, waves that really run. size = units of one tile, wind = degrees, amp(t) = how high, flow(t) = (x,y) how far the sea has moved"""
    def __init__(s,col='#0A2A44',foam='#CFE2EA',size=2400.,n=768,wind=35.,rough=.10,amp=1.,speed=1.,seed=3,flow=None,crest=2.05,small=3.2):
        r=np.random.RandomState(seed); k=2*np.pi*np.fft.fftfreq(n,1./n)/size; kx=2*np.pi*np.fft.rfftfreq(n,1./n)/size; KX,KY=np.meshgrid(kx,k); K=np.hypot(KX,KY); K[0,0]=1; a=math.radians(wind); d=(KX*math.cos(a)+KY*math.sin(a))/K; L=size/7.; Ph=np.exp(-1/(K*L)**2)/K**4*(d**2*.86+.14)*np.exp(-(K*small)**2); Ph[0,0]=0; s.h0=np.sqrt(Ph)*(r.randn(*K.shape)+1j*r.randn(*K.shape)); s.wk=np.sqrt(9.8*K*6.5)*speed; s.K=(KX,KY,K); z=np.fft.irfft2(s.h0,(n,n)); s.sc=float(9.5/z.std()); s.amp=amp if callable(amp) else (lambda t:amp); s.flow=flow or (lambda t:(0.,0.)); s.crest=crest; s.n=n; s.ro=rough; s.col,s.foam=bgr8(col).astype(np.float32),bgr8(foam).astype(np.float32); M=np.zeros((n,n,4),np.uint8); M[...,0]=int(rough*255); M[...,3]=235; super().__init__(np.zeros((n,n,3),np.uint8)+bgr8(col),np.zeros((n,n),np.float32),M,n/size); s.t=None
    def tick(s,t):
        if t==s.t: return
        s.t=t; KX,KY,K=s.K; fx,fy=s.flow(t); H_=s.h0*np.exp(1j*(s.wk*t+KX*fx+KY*fy)); A_=float(s.amp(t)); z=np.fft.irfft2(H_,(s.n,s.n)).astype(np.float32)*s.sc; j=np.fft.irfft2(H_*K,(s.n,s.n)).astype(np.float32)*s.sc; f=np.clip((j/j.std()-s.crest)*.75,0,1)*min(1.,A_*1.2); s.H=(z*A_+34.).astype(np.float32); s.C=(s.col*(.75+.5*np.clip(z/40+.5,0,1))[...,None]*(1-.75*f[...,None])+s.foam*(.75*f[...,None])).astype(np.uint8); s.M=s.M.copy(); s.M[...,0]=np.clip(s.ro*255+f*170,0,255); [delattr(s,a) for a in ('_m1','_m2') if hasattr(s,a)]
# ---------------------------------------------------------------- the camera
class Way:
    """a camera that goes from place to place: (time it leaves, seconds, where to)"""
    def __init__(s,start,*legs): s.a,s.L=start,legs
    def __call__(s,t):
        c=s.a; dip=getattr(s,'dip',0.)
        for t0,d,b in s.L:
            if t<=t0: break
            u=clamp((t-t0)/d); a=c; c=c.mix(b,s.ease(u) if dip else glide(u))
            if dip and 0<u<1: q=1-dip*min(1.,math.hypot(b.x-a.x,b.y-a.y)/1500.)*math.sin(math.pi*s.ease(u))**2; c=Cam(c.x,c.y,c.zoom*q,c.tilt,c.roll,c.k,c.dy)      # a long way: the camera rises a little, so that the way is calm
        return c
    @staticmethod
    def ease(u): return .5-.5*math.cos(math.pi*u)*(1-.10*math.sin(math.pi*u)**2)
# ---------------------------------------------------------------- a place of the film
class Place(Stage):
    def __init__(s,film,surface,him=None,off=(620,-900,1250),reach=2000.,light=1.30,cool=.13,env=None,home=None,sun=None):
        """sun=(x,y,z): daylight through a window from that direction instead of a lamp at night"""
        super().__init__(surface,film.W,film.H); s.film=film; c=film.col; s.off,s.reach,s.light,s.coolk=off,reach,light,cool; s.him=phone(film.W,film.H) if him is None else him
        if s.him: s.add(s.him)
        else: s.him=None
        s.full=Cam(0,0,1.) if s.him is None else Cam(s.him.x,s.him.y,1/(1+31./(2.6*(film.W if film.W<film.H else film.H))),0,s.him.rot); s.way=Way(s.full); s.dim=lambda t:1.; s.zoom=lambda t:0.; s.ticks=[]; s.extra=lambda t:[]; s.moon=lambda t:1.; s.air=1.; s.cups=[]; s.near_=(1.34,.31); s.over=None; s.look={}; s.sun=sun; s.low=None; s.follow=.18; s.dof=1.3
        s.box=[dict(d=(-.75,-.5,.55),w=.34,h=.5,soft=.12,col=lig('#CFE6DF',1.1)),dict(d=(.32,-.42,.85),w=.30,h=.30,soft=.35,col=c.lamp*2.6),dict(d=(-.2,.9,.4),w=.9,h=.2,soft=.3,col=lig('#6A4A22',.8))]
    push=0.; turn=0.
    def cam(s,t):
        """push = how much closer the camera comes, slowly, while it stays at a thing (.03 = 3 %)"""
        c=s.way(t)
        if not s.push: return c
        L=s.way.L; D=0.
        for i,(a,d,b) in enumerate(L):
            e=a+d; n=L[i+1][0] if i+1<len(L) else e+2.5
            if b is s.full: continue
            if i+1==len(L) and t>=e: D=1-math.exp(-(t-e)/3.2)
            elif e<=t<n: D=(t-e)/max(1.,n-e)
            elif i+1<len(L) and n<=t<n+L[i+1][1]: D=(n-e)/max(1.,n-e)*(1-glide((t-n)/L[i+1][1]))
        return c if D==0 else Cam(c.x,c.y,c.zoom*(1+s.push*D),c.tilt,c.roll+s.turn*D,c.k,c.dy)
    def go(s,*legs): s.way=Way(s.full,*[(a,d,s.full if b is None else b) for a,d,b in legs]); return s
    def lit(s,t):
        if s.sun:
            k=s.dim(t); c=s.film.col; s.lamps=[dict(far=1,at=s.sun,col=c.lamp*s.light*k,size=.030,gobo=1),dict(far=1,at=(-s.sun[0]*.8,s.sun[1]*.6-.2,.9),col=c.cool*.16*k,size=.5)]+list(s.extra(t)); g=lig('#F3E3CC'); d=np.array(s.sun); s.env=(c.cool*.40*k,g*.42*k,[dict(d=(d[0]*1.1,d[1]*1.1,d[2]*.9),w=.42,h=.60,soft=.05,col=lig('#FFF6E8')*2.6*k,rot=.12),dict(d=(-d[0],-d[1]*.4,.95),w=.6,h=.5,soft=.45,col=c.cool*.55*k),dict(d=(-.12,-.22,1.),w=.24,h=.34,soft=.42,col=lig('#FFF1DC')*.95*k),dict(d=(.1,.95,.35),w=1.1,h=.25,soft=.3,col=g*.35*k)]); return
        k=s.dim(t); c=s.cam(t-s.follow); o=s.off; s.lamps=[dict(at=(c.x+o[0],c.y+o[1],o[2]),col=s.film.col.lamp*s.light*k,size=.07,reach=s.reach,gobo=1),dict(far=1,at=(-.8,-.55,.6),col=s.film.col.cool*s.coolk*s.moon(t),size=.25)]+list(s.extra(t)); q=min(1.,k/.8); b=s.box; s.env=(lig('#6B8F86',.15*(.45+.55*q)),lig('#1A120A',.05*(.4+.6*q)),[b[0],dict(b[1],col=b[1]['col']*(.10+.90*q)),dict(b[2],col=b[2]['col']*(.15+.85*q))])
# ---------------------------------------------------------------- the pen that writes
def writing(th,txt,x,y,size,t0,d,wd=7.5,col='#10211C',font='EMSAllure',**k): S_,_=hand(txt,size,font); return Ink(th,[q+[x,y] for q in S_],t0,d,w=wd,col=col,**k)
def penman(pen,th,inks,away=(700,-300,260),az=-40,el=42,early=.75):
    """the pen goes from one writing to the next; between them it waits above the paper; before and after it is gone. away: where it comes from and goes to, or two of them"""
    inks=sorted(inks,key=lambda i:i.t0); aw0,aw1=away if isinstance(away[0],(tuple,list)) else (away,away)
    def net(t):
        pr=nx=None
        for i in inks:
            if t<i.t0: nx=i; break
            if t<=i.t0+i.d: (x,y),l=i.tip(t); return held(pen,th.at(x,y),az,el,th.z+l*16)
            pr=i
        if (pr is None and t<nx.t0-early) or (nx is None and t>pr.t0+pr.d+.8): return None
        far=lambda e,q,w:(lambda c:(c[0]+w[0]*e,c[1]+w[1]*e,th.z+w[2]*e))(th.at(*q))
        if pr is None: x,y,z=far(1-smooth((t-(nx.t0-early))/early),nx.tip(nx.t0)[0],aw0)
        elif nx is None: x,y,z=far(smooth((t-pr.t0-pr.d)/.8),pr.tip(1e9)[0],aw1)
        else: a,b=pr.tip(1e9)[0],nx.tip(nx.t0)[0]; g=nx.t0-pr.t0-pr.d; k=clamp((t-pr.t0-pr.d)/g); u=smooth(k); x,y=th.at(*(a*(1-u)+b*u)); z=th.z+math.sin(math.pi*k)*min(90,40+80*g)
        return held(pen,(x,y),az,el,z)
    return net
# ---------------------------------------------------------------- the film
class Film:
    def __init__(s,plan,mend=(),last=None,seed=0,rs=min(.85,float(os.environ.get('E1_SIZE','1'))),font=('hanken-grotesk-700','playfair-display-500i'),cream='#FFF9EC',style='gold',accent=None):
        """plan: the file that `run.py listen` made. mend=[(a,b)]: a broken moment of the footage (seconds). last: the last good picture of the footage (frame number).
        style, font: see capt(); accent = colour of the words that stand out: '#rrggbb' or a name of the palette: accent, warm, cold, main0..3, other0..3"""
        font=(font,font) if isinstance(font,str) else font
        s.plan=os.path.abspath(plan); s.last=last; s.style=style; s.accent=accent; s.dark_='#14110E'
        if style not in s.STYLES: raise SystemExit('style: '+', '.join(s.STYLES))
        base=os.path.dirname(os.path.abspath(plan)); D=json.load(open(plan,encoding='utf8'))
        if 'data' in D: D.update(json.load(open(os.path.join(base,D['data']),encoding='utf8')))
        s.D=D; s.W,s.H=D['size']; setup(s.W,s.H); s.tall=s.H>s.W; s.fps=D.get('fps',30); s.dur=D['dur']; s.N=int(round(s.dur*s.fps)); p=D['video']; s.SRC=p if os.path.isabs(p) else os.path.join(base,p); s.words=D['words']; s.mend=[(int(a*s.fps),int(math.ceil(b*s.fps))) for a,b in mend]; s.rs=rs; s.f1,s.f2=font; s.cream=cream; c=D.get('colours','footage'); s.col=Colours(D['look'],None if c=='footage' else c,seed); s.shots=[]; s.live={}; s.CAPS=[]; s._f={}; q=str(accent or ''); s.accent=getattr(s.col,q) if q in('accent','warm','cold') else getattr(s.col,q[:-1])[int(q[-1])] if q[:-1] in('main','other') else accent; s._c=None; s._p=-9; s._ft=None; s._g=[]; s.Y=s.H/1920. if s.tall else s.H/1080.
        s.faceless=bool(D.get('faceless'))
        if s.faceless: s.sz=(s.W,s.H); s.x0=s.y0=0; s.fx,s.fy=s.W/2,s.H*.42; s.face=(s.fx,s.fy); return      # only a voice: nobody is seen, a place stands at every moment
        i=media.probe(s.SRC); w,h=i['w'],i['h']; z=max(s.W/w,s.H/h); f=D.get('face') or [.4,.2,.6,.45]; s.fx,s.fy=(f[0]+f[2])/2*w*z,(f[1]+f[3])/2*h*z; s.sz=(int(math.ceil(w*z/2)*2),int(math.ceil(h*z/2)*2)); s.x0=int(clamp(s.fx-s.W/2,0,s.sz[0]-s.W)); s.y0=int(clamp(s.fy-s.H*(.44 if s.tall else .40),0,s.sz[1]-s.H)); s.face=(s.fx-s.x0,s.fy-s.y0)
    def w(s,word,near=0.):
        """when a word is said (the one nearest to a time)"""
        n=lambda x:re.sub(r'[^\w]','',x.lower()); c=[q['a'] for q in s.words if n(q['w'])==n(word)]
        if not c: raise SystemExit('he does not say %r. Said: %s'%(word,' '.join(q['w'] for q in s.words)))
        return min(c,key=lambda v:abs(v-near))
    # his picture
    def foot(s,n):
        if s.faceless:
            if s._ft is None: s._ft=np.zeros((s.H,s.W,3),np.uint8); s._ft[:]=np.clip(bgr(s.col.shade),0,255).astype(np.uint8)
            return s._ft
        n=int(clamp(n,0,s.N-1 if s.last is None else s.last))
        for a,b in s.mend:
            if a<=n<b:
                if ('m',a) not in s._f: A,B=s.foot(a-1),s.foot(b); s._f[('m',a)]=(A,B)+drift(A,B)
                A,B,f0,f1=s._f[('m',a)]; k=smooth((n-a+1)/(b-a+1)); return mix8(bend(A,f0,k),bend(B,f1,1-k),smooth((k-.2)/.6))
        if n not in s._f:
            if s._c is None: s._c=cv2.VideoCapture(s.SRC)
            if s._p!=n: s._c.set(1,n)
            ok,f=s._c.read(); s._p=n+1
            if not ok: return s._last
            if f.shape[1]!=s.sz[0] or f.shape[0]!=s.sz[1]: f=cv2.resize(f,s.sz,interpolation=cv2.INTER_LANCZOS4)
            for q in [q for q in s._f if isinstance(q,int) and abs(q-n)>2]: s._f.pop(q)
            s._f[n]=f[s.y0:s.y0+s.H,s.x0:s.x0+s.W]
        s._last=s._f[n]; return s._last
    def full(s,n):
        if s.faceless: return s.foot(n)
        if s._ft is None: y=np.arange(s.H,dtype=np.float32)[:,None,None]/s.H; s._ft=np.clip((y-(.62 if s.tall else .72))/.22,0,1)**1.3*(.44 if s.tall else .62)
        return cv2.convertScaleAbs(s.foot(n).astype(np.float32)*(1-s._ft)+bgr(s.col.shade)*s._ft)
    def closer(s,f,k,z=1.34,up=.31,cx=.5):
        """he comes a little closer inside the picture of a phone or a frame that is only half in view"""
        if k<=0: return f
        q=mix(1,z,k); X,Y=mix(s.face[0],s.W*cx,k),mix(s.face[1],s.H*up,k); return cv2.warpAffine(f,np.float32([[q,0,clamp(X-s.face[0]*q,s.W-s.W*q,0) if cx==.5 else X-s.face[0]*q],[0,q,clamp(Y-s.face[1]*q,s.H-s.H*q,0)]]),(s.W,s.H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    # subtitles
    def say(s,spec):
        """lines in the order he speaks. 'x*3' covers three spoken words, [x] stands out, _x is already in the picture, ~ joins two words"""
        i=0; o=[]; s.SPEC=list(spec)
        for ln in spec:
            L=[]; t0=s.words[i]['a']
            for k in ln.split():
                n=1
                if '*' in k: k,n=k.split('*'); n=int(n)
                hid=k.startswith('_'); k=k.lstrip('_'); key=k.startswith('['); k=k.strip('[]').replace('~',' '); hid or L.append((k,s.words[i]['a'],s.words[i+n-1]['b'],key)); i+=n
            o.append(L if L else t0)
        if i!=len(s.words): raise SystemExit('say(): %d words in the lines, %d spoken. After "%s"'%(i,len(s.words),' '.join(q['w'] for q in s.words[max(0,i-4):i])))
        s.CAPS=o; s._win=None
    HOLD=.42
    def windows(s):
        """from when to when each line stands. The last word of a line is always there long enough to be read: if he goes on at once, the next line waits for it (at most .22 s)"""
        if getattr(s,'_win',None) is None:
            o=[]; pe=-9.; C=s.CAPS
            for i,L in enumerate(C):
                if isinstance(L,float): o.append(None); continue
                nx=C[i+1] if i+1<len(C) else 1e9; nx=(nx if isinstance(nx,float) else nx[0][1])-.06; a=max(L[0][1]-.06,pe); e=min(nx,L[-1][2]+.70)
                if e==nx: e=max(e,min(L[-1][1]+s.HOLD,nx+.22))
                o.append((a,e)); pe=e
            s._win=o
        return s._win
    STYLES=('gold','box','line','loud','plain','typed','neon','tone','pill')
    def capt(s,cv,t,y,size,al=1.,cloud=True,cx=None,maxw=None,ink=None):
        """subtitles. s.style: gold (the key word in the second font, golden), box (in a filled box), line (underlined by a stroke that is drawn), loud (big capitals), plain (only brighter), typed (letter by letter), neon (glowing)"""
        if getattr(s,'subat',None) and cx is None: cx,maxw,page=s.subat(t)      # studio/side.py: where the words stand beside him
        else: page=0.
        if s.style in('tone','pill'): return s.capt2(cv,t,y,size,al,cx or s.W/2,maxw or s.W*.83,page)
        W=s.W; cx=cx or W/2; maxw=maxw or W*.83; C=s.CAPS; dk=s.col.shade; st=s.style; ac=s.accent or s.col.gold; f2=s.f2 if st in('gold','loud','neon') else s.f1; kz=dict(gold=1.20,loud=1.32,neon=1.30).get(st,1.)
        for i,L in enumerate(C):
            if isinstance(L,float): continue
            a,e=s.windows()[i]
            if not a<=t<e: continue
            L=[(k,max(t0,a+.05),t1,ky) for k,t0,t1,ky in L]
            up_=lambda k,ky:k.upper() if ky and st=='loud' else k
            it=[(up_(k,ky),f2 if ky else s.f1,size*(kz if ky else 1.),((ac if st in('gold','loud','line','typed') else s.dark_ if st=='box' else '#FFFFFF' if st=='neon' else s.cream) if ky else s.cream) if not ink else ink,t0,t1,ky) for k,t0,t1,ky in L]; ws=[tw(k,f,z,-.005) for k,f,z,*_ in it]; sp=size*.27; pad=[size*.26 if (q[6] and st=='box') else 0 for q in it]; tot=sum(ws)+sp*(len(ws)-1)+2*sum(pad); z=min(1.,maxw/tot); out=1-P(t,e-.10,.10,LIN); cv.save(); cv.translate(cx-tot*z/2,y); cv.scale(z,z); X=0
            if cloud and not ink:      # the shade behind the words grows with them: never a dark band before they are said
                rc=xx_=0.
                for (_k,_f,_z,_c,t0_,_t,_y),wd,pd in zip(it,ws,pad): xx_+=wd+2*pd; rc=mix(rc,xx_,P(t,t0_-.14,.26,ENTER)); xx_+=sp
                rc>1 and cv.drawRRect(rr(-size*.5,-size*1.0,rc+size,size*1.46,size*.7),fill(dk,.46*P(t,a,.3,LIN)*out*al,MaskFilter=bmask(size*.42)))
            for (k,f,zz,c,t0,t1,ky),wd,pd in zip(it,ws,pad):
                q=P(t,t0-.05,.34,ENTER); A=q*out*al; X+=pd
                if A>.003:
                    rise=(1-q)*size*.28 if st!='typed' else 0.
                    if ky and st=='box': g=P(t,t0-.10,.30,ENTER); cv.drawRRect(rr(X-pd,-size*.90,(wd+2*pd)*g,size*1.22,size*.30),fill(ac,out*al*min(1.,g*3)))
                    if ky and st=='line' and not ink: g=P(t,t0+.02,.34,ENTER); cv.drawLine(X,size*.20,X+wd*g,size*.17,stroke(ac,size*.085,out*al))
                    if st=='typed': nn=len(k); m=int(clamp((t-t0+.03)/max(.05,min(.055*nn,t1-t0)))*nn+.999); k_=k[:m]; q=1.; A=out*al
                    else: k_=k
                    if k_:
                        p=tpath(k_,f,zz,X,rise,'l',-.005)
                        if ky and st=='neon' and not ink: [cv.drawPath(p,fill(ac,g*A,MaskFilter=bmask(size*b))) for g,b in ((.75,.30),(.9,.12))]
                        if not ink and not (ky and st=='box'): cv.drawPath(p,fill(dk,.62*A,MaskFilter=bmask(size*.16))) if not(ky and st=='neon') else None; cv.drawPath(p,fill(dk,.40*A,MaskFilter=bmask(size*.05))) if not(ky and st=='neon') else None
                        cv.drawPath(p,fill(c,A*(.80 if st=='plain' and not ky else 1.)))
                        if st=='typed' and m<nn and int(t*8)%2==0: b=tw(k_,f,zz,-.005); cv.drawRect(skia.Rect.MakeXYWH(X+b+size*.06,-size*.70,size*.10,size*.86),fill(ac,A))
                X+=wd+sp+pd
            cv.restore()
    def capt2(s,cv,t,y,size,al,cx,maxw,page):
        """two more styles. tone: white with a shade on him, dark on the page (page 0..1), no box. pill: the line in a box. The skill says how: SK.subs=dict(ink=,key=,bg=,fg=,r=,a=,skew=,edge=,mark=)"""
        q=dict(ink='#111111',key=s.accent or '#E3122B',keyw=None,bg='#0B0B0D',fg='#FFFFFF',r=.42,a=1.,skew=0.,edge=None,mark=None,cursor=None); v=getattr(s.sk,'subs',None); q.update(v(s) if callable(v) else v or {}); pill=s.style=='pill'; dk=s.col.shade
        for i,L in enumerate(s.CAPS):
            if isinstance(L,float): continue
            a,e=s.windows()[i]
            if not a<=t<e: continue
            L=[(k,max(t0,a+.05),t1,ky) for k,t0,t1,ky in L]; sp=size*.27; pad=size*.17 if q['mark'] else 0.; ws=[tw(k,s.f2 if ky else s.f1,size,-.008)+(2*pad if ky else 0) for k,_,_,ky in L]; tot=sum(ws)+sp*(len(ws)-1); px=size*.55 if pill else 0.; z=min(1.,maxw/(tot+2*px)); out=1-P(t,e-.10,.10,LIN); cv.save(); cv.translate(cx-tot*z/2,y); cv.scale(z,z); X=0.
            if pill:
                g=P(t,a,.26,ENTER); xs=0.; right=0.
                for w,(_,t0,_,_) in zip(ws,L): xs+=w; right=mix(right,xs,P(t,t0-.16,.26,ENTER)); xs+=sp
                h=size*1.62; x0=tot/2-(tot/2+px)*mix(.86,1.,g); R_=rr(x0,-size*1.06,tot-2*x0,h,h*q['r']); cv.drawRRect(rr(x0,-size*1.06+size*.16,tot-2*x0,h,h*q['r']),fill('#000000',.20*g*out*al,MaskFilter=bmask(size*.35))); cv.drawRRect(R_,fill(q['bg'],q['a']*g*out*al)); q['edge'] and cv.drawRRect(R_,stroke(q['edge'],size*.05,g*out*al))
            for (k,t0,t1,ky),wd in zip(L,ws):
                f=s.f2 if ky else s.f1; u=P(t,t0-.05,.30,ENTER); A=(max(u,.30*g) if pill else u)*out*al      # in a box the words that are still to come stand there faintly: no empty box
                if A>.003:
                    rise=0. if pill else (1-u)*size*.26; ink=(q['key'] if ky else q['fg']) if pill else cmix(q['keyw'] or s.cream if ky else s.cream,q['key'] if ky else q['ink'],page); cv.save(); q['skew'] and cv.skew(-q['skew'],0); d=pad if ky else 0.
                    if ky and q['mark']: m=P(t,t0-.08,.30,ENTER); cv.drawRRect(rr(X,-size*.88,wd*m,size*1.20,size*.20),fill(q['mark'],out*al*min(1,3*m))); ink=cmix(q['fg'],q.get('markink') or '#111111',m)
                    p=tpath(k,f,size,X+d,rise,'l',-.008)
                    if not pill and page<1: cv.drawPath(p,fill(dk,.60*A*(1-page),MaskFilter=bmask(size*.16))); cv.drawPath(p,fill(dk,.42*A*(1-page),MaskFilter=bmask(size*.05)))
                    cv.drawPath(p,fill(ink,A)); cv.restore()
                X+=wd+sp
            if q['cursor'] and int(t*2.4)%2==0 and pill: cv.drawRect(skia.Rect.MakeXYWH(right+size*.10,-size*.78,size*.07,size*.98),fill(q['cursor'],out*al))
            cv.restore()
    # the film
    def flow(s,A,B,k,at,seed=31):
        """picture A becomes picture B: B spreads like water from the point `at`; what lies under its edge is bent like under water"""
        W,H=s.W,s.H; X,Y=at; k=k*k*(3-2*k)*.5+k*.5; w,h=W//4,H//4; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); d=np.hypot(xx*4-X,yy*4-Y)/max(math.hypot(a-X,b-Y) for a in (0,W) for b in (0,H)); f=d*.80+(tex.fb(h,w,sc=4,oc=3,seed=seed,gain=.36)-.5)*.44+.10; u=k*1.34-f; m=np.clip(u/.085,0,1); m=m*m*(3-2*m); e=np.exp(-((u-.030)/.013)**2)*.55+np.exp(-((u-.075)/.035)**2)*.20; sh=np.exp(-(np.minimum(u,0)/.040)**2)*(u<0); fade=math.sin(math.pi*clamp(k))**.5; up=lambda q:cv2.resize(q.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); g=cv2.GaussianBlur(m,(0,0),5); gx,gy=cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1); Y_,X_=np.mgrid[0:H,0:W].astype(np.float32); B2=cv2.remap(B,X_-up(gx)*150*fade,Y_-up(gy)*150*fade,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); m=np.clip(up(m),0,1)[...,None]; return cv2.convertScaleAbs(A*(1-m)*(1-.45*fade*up(sh)[...,None])+B2*m+np.clip(up(e),0,1)[...,None]*fade*bgr(hx(.86,.04,s.col.h1 if 180<s.col.h1<300 else 235.))*.42)
    def shoot(s,place,t0,t1,y=None,into=0.,soak=None,wet=(None,None),turn=1.25):
        """the camera leaves his picture at t0 and is back on it at t1. y = height of the subtitles (a number or y(t)).
        into = seconds: at t1 this place becomes the next one instead of him (soak=(x,y): the new place spreads from that point of the picture like water; soak = a turn of studio/turns.py; into=.04 = a cut).
        wet=((x,y),(x,y)): the place comes and goes the same way, from those points; or a function (A,B,k) -> picture (studio/turns.py), one for both or two; turn = seconds it takes"""
        if callable(wet): wet=(wet,wet)
        s.shots.append(dict(a=t0,b=t1,mk=place,y=y if callable(y) else (lambda t:y) if y else (lambda t:1640. if s.tall else 1000.),into=into,soak=soak,frm=0.,wet=wet,turn=turn)); s.shots.sort(key=lambda q:q['a'])
        for p_,q_ in zip(s.shots,s.shots[1:]): q_['frm']=p_['into']
        return place
    def stage(s,q,keep_=()):
        mk=q['mk']
        if mk not in s.live:
            for k in [k for k in s.live if k is not mk and k not in keep_]: s.live.pop(k)
            gc.collect(); s.live[mk]=mk() if not (isinstance(mk,Stage) or hasattr(mk,'picture')) else mk; getattr(s,'built',None) and s.built(mk)
        return s.live[mk]
    def scene(s,q,n,keep_=()):
        """one place at frame n, without subtitles"""
        t=n/s.fps; W,H=s.W,s.H; S=s.stage(q,keep_)
        if hasattr(S,'picture'):      # a World: a real space with a free camera
            f=s.closer(s.foot(n),S.zoom(t),*S.near_); S.him is None or S.him.show(f); [q_['show'](f) for q_ in S.lamps if isinstance(q_,dict) and q_.get('him')]; [i.show(f) for i in S.items if i is not S.him and hasattr(i,'show')]; return S.picture(t),S,S.eye(t)
        S.rs=s.rs; S.him is None or S.him.show(s.closer(s.foot(n),S.zoom(t),*S.near_)); [f(t) for f in S.ticks]; hasattr(S.g,'tick') and S.g.tick(t); S.lit(t); c=S.cam(t); o,d,D_=S.shoot(c,t); im=develop(o,d,D_,dof=S.dof,**S.look)
        if s.rs<1: im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC); im=cv2.addWeighted(im,1.28,cv2.GaussianBlur(im,(0,0),1.1),-.28,0)
        elif s.rs>1: im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA); im=cv2.addWeighted(im,1.16,cv2.GaussianBlur(im,(0,0),.9),-.16,0)
        x=im.astype(np.float32); lm=min(1.,S.dim(t))
        if S.air>0: x+=dust(S,c,t)[...,None]*(bgr(hx(.80,.06,75)) if s.col.metal!='#CDD3D8' else bgr(hx(.84,.03,235)))*.42*S.air*lm
        for u in S.cups:
            st=steam(S,u,c,t)
            if st is not None: x+=st[...,None]*np.array((190,205,215),np.float32)*.26*(1-x/300.)
        if S.over: x=S.over(x,c,t)
        if S.low: g=S.low(t); x=x if g<=0 else x*(1-g*.66*np.clip((np.arange(H,dtype=np.float32)/H-.76)/.12,0,1)[:,None,None]**1.2)
        v=S.project(S.cam(t+.5/s.fps),[(c.x,c.y,0.)])[0][0]-S.project(S.cam(t-.5/s.fps),[(c.x,c.y,0.)])[0][0]; sp=float(np.hypot(*v))
        if sp>12: L=int(min(61,sp*.5))|1; K=np.zeros((L,L),np.float32); e_=v/sp*(L-1)/2; cv2.line(K,(int(round(L//2-e_[0])),int(round(L//2-e_[1]))),(int(round(L//2+e_[0])),int(round(L//2+e_[1]))),1.,1,cv2.LINE_AA); x=cv2.filter2D(x,-1,K/K.sum(),borderType=cv2.BORDER_REPLICATE)
        return cv2.convertScaleAbs(np.maximum(x,0)),S,c
    bare=False
    def written(s,im,n,y,z,cloud):
        """the subtitles of frame n on a finished picture"""
        a=np.ascontiguousarray(np.dstack([im,np.full((s.H,s.W),255,np.uint8)])); sf,cv=on(a); cv.save(); k=s.Y; s.capt(cv,n/s.fps,y*k,z*k,cloud=cloud); cv.restore(); sf.flushAndSubmit(); return a[...,:3]
    def frame(s,n):
        t=n/s.fps; W,H=s.W,s.H; q=next((q for q in s.shots if q['a']<=t<q['b']),None); S0=62 if s.tall else 58; y0=(1560 if s.tall else 1000)
        def words(im,y,z,cloud): s.at_=(float(y),float(z),bool(cloud)); return im if s.bare else s.written(im,n,*s.at_)      # bare: the picture without subtitles (roll.py writes them last, so that a word can be changed without drawing again)
        if q is None: return words(s.full(n),y0,S0,False)
        a_,b_,yc=q['a'],q['b'],q['y']; i=s.shots.index(q); nx=s.shots[i+1] if q['into'] and i+1<len(s.shots) else None; k=clamp((t-b_+q['into'])/q['into']) if nx else 0.; im,S,c=s.scene(q,n,(nx['mk'],) if k>0 else ())
        if k>0:
            im2,_,_=s.scene(nx,n,(q['mk'],))
            if q['soak'] is None: im=mix8(im,im2,smooth(k))
            elif callable(q['soak']) and q['soak'].__code__.co_argcount==3: im=q['soak'](im,im2,k)
            else: im=s.flow(im,im2,k,q['soak'] if not callable(q['soak']) else q['soak'](t))
        if not s._g: r=np.random.RandomState(5); s._g=[np.clip(cv2.GaussianBlur(r.randn(H,W).astype(np.float32),(0,0),.75)*1.6*32+128,0,255).astype(np.uint8) for _ in range(6)]
        im=np.clip(im.astype(np.int16)+((s._g[(n//2)%6].astype(np.int16)-128)*2.4/32.)[...,None],0,255).astype(np.uint8); w_=q['turn'] if q['wet'][0 if t<(a_+b_)/2 else 1] else .36 if S.him is not None else .85; e=min(smooth((t-a_)/w_) if a_>0 and not q['frm'] else 1.,smooth((b_-t)/w_) if b_<s.dur and not nx else 1.)
        wv=q['wet'][0 if t<(a_+b_)/2 else 1]
        if e<1 and wv:
            f=s.full(n); in_=t<(a_+b_)/2; go=wv if callable(wv) else (lambda A,B,k:s.flow(A,B,k,wv,47)); im=go(f,im,clamp((t-a_)/w_)) if in_ else go(im,f,1-clamp((b_-t)/w_))
        elif e<1 and S.him is None:      # a place without his picture: through haze
            f=s.full(n); k=smooth(e); hz=math.sin(math.pi*k); q1=mix8(f,im,k); q2=cv2.resize(cv2.GaussianBlur(cv2.resize(q1,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),7),(W,H),interpolation=cv2.INTER_CUBIC); fog=bgr(hx(.62,.03,s.col.h1)); q1=q1.astype(np.float32)*(1-.75*hz)+q2.astype(np.float32)*.75*hz; im=cv2.convertScaleAbs(q1*(1-.38*hz)+fog*.38*hz)
        elif e<1:      # leaving and arriving: his real picture lies exactly on the picture in the place
            p_=S.him; u0=getattr(p_,'o',0); q_=S.corners(t) if hasattr(S,'corners') else S.project(c,[(*p_.at(u0+u,u0+w_),31.) for u,w_ in ((0,0),(W,0),(W,H),(0,H))])[0]; M=cv2.getPerspectiveTransform(np.float32([(0,0),(W,0),(W,H),(0,H)]),np.float32(q_)); f=cv2.warpPerspective(s.full(n),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); m=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(m,np.int32(np.round(q_*16)),255,cv2.LINE_AA,4); m=cv2.GaussianBlur(m,(0,0),2).astype(np.float32)/255*(1-e); m=m if e>0 else np.ones_like(m); im=cv2.convertScaleAbs(im.astype(np.float32)*(1-m[...,None])+f.astype(np.float32)*m[...,None])
        ls=max([(q[0][1]-.06 if not isinstance(q,float) else -9.) for q in s.CAPS if (q if isinstance(q,float) else q[0][1]-.06)<=t] or [-9.]); ey=1. if t<(a_+b_)/2 and ls>=a_-.10 else e      # a line that starts in the place stays where it is
        return words(im,mix(y0,yc(t),ey),mix(S0,57 if s.tall else 52,ey),True)
    def main(s):
        """python3 FILM.py sheet.jpg 1.2 3.4 …   draws those moments"""
        a=sys.argv; import time; o=[]; w=420 if s.tall else 760; cols=5 if s.tall else 2
        for t in map(float,a[2:]): t0=time.time(); f=s.frame(int(round(t*s.fps))); f=cv2.resize(f,(w,int(w*s.H/s.W)),interpolation=cv2.INTER_AREA); cv2.putText(f,'%.2f'%t,(8,22),0,.6,(0,0,0),4); cv2.putText(f,'%.2f'%t,(8,22),0,.6,(255,255,255),1); o.append(f); print('%.2f: %.1f s'%(t,time.time()-t0),end='  ',flush=True)
        o+=[np.zeros_like(o[0])]*((-len(o))%cols); cv2.imwrite(a[1],np.vstack([np.hstack(o[i:i+cols]) for i in range(0,len(o),cols)]),[1,90]); print('\nLOOK AT',a[1])
# ---------------------------------------------------------------- the air of a place
def dust(S,cam,t):
    W,H=S.W,S.H; L=np.zeros((H//4,W//4),np.float32); g=620.; i0,j0=int(math.floor(cam.x/g)),int(math.floor(cam.y/g)); n=int(math.ceil(max(W,H)/2/cam.zoom/g))+1; P_=[]
    for i in range(i0-n,i0+n+1):
        for j in range(j0-n,j0+n+1):
            q=np.random.RandomState((i*7919+j*104729)&0x7fffffff).rand(3,5)
            for a in q: P_.append(((i+a[0])*g+40*math.sin(t*.30+a[3]*9),(j+a[1])*g-14*t+30*math.cos(t*.23+a[4]*9),60+a[2]*900,a[3]))
    P_=np.array(P_); q,z=S.project(cam,P_[:,:3]); D=cam.geo(W,H)[7]
    for (x,y),z_,m in zip(q/4,z,P_[:,3]):
        if z_<200 or not(-10<x<W/4+10 and -10<y<H/4+10): continue
        R=min((1.6+abs(z_-D)/D*26*(.6+m))*D/z_*.4,14.); al=(.20+.5*m)*min(1.,5./(R*R+1.5)); x0,x1,y0,y1=int(max(0,x-R-2)),int(min(W//4,x+R+3)),int(max(0,y-R-2)),int(min(H//4,y+R+3))
        if x1>x0 and y1>y0: yy,xx=np.mgrid[y0:y1,x0:x1]; d=np.hypot(xx-x,yy-y); L[y0:y1,x0:x1]+=al*np.clip((R-d)/1.6+.5,0,1)*(.75+.35*np.clip(d/R,0,1))
    return cv2.resize(L,(W,H),interpolation=cv2.INTER_LINEAR)
def steam(S,c,cam,t):
    """what rises from a cup"""
    W,H=S.W,S.H; p,_=S.project(cam,[(c.x,c.y,160),(c.x+190,c.y,160)]); R=abs(p[1,0]-p[0,0]); x,y=p[0]
    if not(-R*1.4<x<W+R*1.4 and -R*2<y<H+R*2): return None
    h_,w_=H//4,W//4; yy,xx=np.mgrid[0:h_,0:w_].astype(np.float32); u,v=(xx*4-x)/R,(yy*4-y)/R; n,n2=[cv2.resize(noise(a,t*b,c_),(w_,h_)) for a,b,c_ in ((31,1.1,3),(47,1.5,5))]; k=np.exp(-((u-.12*np.sin(v*3+t))/.95)**2-((v+.45)/1.25)**2); return cv2.resize(np.clip((n*.6+n2*.4-.46)*3.4,0,1)*k,(W,H),interpolation=cv2.INTER_LINEAR)
# ---------------------------------------------------------------- more that can happen
def gold_leaf(txt,size,x,y,rot,t0,d,font='young-serif-400',col='#EBC064',q=1.6):
    """gold leaf pressed into the surface, letter by letter"""
    w_=tw(txt,font,size)+60; t=Thing(w_,size*1.5,q,x,y,rot); m=t.solid(tpath(txt,font,size,w_/2,size*1.0,'c'),2.4,2.,'bevel',col=col,rough=.30,metal=1.); t.H+=(tex.fb(t.ph,t.pw,sc=60,oc=3,seed=4)-.5)*1.1*(m>127); A0=t.A.copy(); X=np.linspace(0,1,t.pw,dtype=np.float32)[None]; key=[None]
    def up(tm):
        k=clamp((tm-t0)/d)
        if k!=key[0]: key[0]=k; t.A=(A0*np.clip((k*1.25-X)/.16,0,1)).astype(np.uint8); t.mip=None
    t.up=up; up(-1); return t
def smoothway(p,n):
    """n points along a soft curve through p"""
    m=skia.PathMeasure(spline([tuple(map(float,q)) for q in p]),False); L=m.getLength(); return np.array([(lambda q:(q.x(),q.y()))(m.getPosTan(L*i/(n-1))[0]) for i in range(n)])
def turned_art(a,deg):
    """an alpha map, turned"""
    h_,w_=a.shape; M=cv2.getRotationMatrix2D((w_/2,h_/2),-deg,1.); c,s=abs(M[0,0]),abs(M[0,1]); W_,H_=int(h_*s+w_*c),int(h_*c+w_*s); M[0,2]+=W_/2-w_/2; M[1,2]+=H_/2-h_/2; return cv2.warpAffine(a,M,(W_,H_))
def stamping(place,th,txt,x,y,w,h,t0,deg=-9,col=None,font='sofia-sans-condensed-900',seed=5,come=(1500,420)):
    """a rubber stamp comes down on a sheet at t0 (x,y = its middle on the sheet) -> the mark for Page()"""
    art=turned_art(stamp_art(txt,w,h,font),deg); W_,H_=art.shape[1]/2.,art.shape[0]/2.; mk=Print(th,(x-W_/2,y-H_/2,W_,H_),art,t0,.05,col or place.film.col.stamp,.90,seed=seed); hd=handle(min(350,h*1.5),1.6); place.add(hd)
    def grip(t): a_=smooth((t-t0+.62)/.60); b_=smooth((t-t0-.16)/.62); e=(1-a_)+b_; hd.on=0<a_ and b_<1; X,Y=th.at(x,y); hd.x,hd.y=X+e*come[0],Y+e*come[1]; hd.z=th.z+e*260; hd.sc=1+.35*e; hd.rot=deg-2+e*22
    place.ticks.append(grip); return mk
def fall_apart(place,txt,size,x,y,t0,brk=None,font='bricolage-grotesque-800',col=None,step=.05,seed=6,top=46,edge=15,rough=.22,metal=1.):
    """a word of real letters; at brk they fall over"""
    r=np.random.RandomState(seed); w_=tw(txt,font,size,-.02); X=x-w_/2; L=[]; nn=len(txt)
    for i,c in enumerate(txt):
        wd=tw(c,font,size,-.02)
        if c!=' ': q=letters(c,size,font,col or place.film.col.metal,top=top,edge=edge,q=1.6,rough=rough,metal=metal); q.bx,q.by,q.t0,q.sd,q.out=X+wd/2,y,t0+i*step,r.rand(4),i-(nn-1)/2; L.append(q); place.add(q)
        X+=wd
    def f(t):
        for q in L:
            k=ENTER(clamp((t-q.t0)/.40)); q.on=k>0; q.al=k; b=0. if brk is None else bez(.2,.7,.3,1)(clamp((t-brk)/.75)); q.rot=(1 if q.sd[0]>.5 else -1)*(24+38*q.sd[1])*b; q.x=q.bx+(q.out*size*.26+(q.sd[3]-.5)*size*.2)*b; q.y=q.by+size*(.12+.5*q.sd[2])*b
    place.ticks.append(f); return L
def wash(th,box,pts,rad_,t0,d,cols,k=.80,seed=1,grow=None):
    """watercolour: soft leaves that run into each other"""
    x,y,w_,h_=box; r=np.random.RandomState(seed); a=np.zeros((int(h_),int(w_)),np.float32)
    for px,py in pts:
        for _ in range(3): c=(int(px-x+(r.rand()-.5)*rad_*1.6),int(py-y+(r.rand()-.5)*rad_*1.6)); cv2.ellipse(a,c,(int(rad_*(.45+.6*r.rand())),int(rad_*(.32+.45*r.rand()))),r.rand()*180,0,360,1.,-1,cv2.LINE_AA)
    a=cv2.GaussianBlur(a,(0,0),2.2); n=tex.fb(int(h_),int(w_),sc=9,oc=5,seed=seed+3); a=np.clip((a+(n-.5)*.5-.35)*3.2,0,1); e=np.clip(a-cv2.GaussianBlur(a,(0,0),9),0,1); al=np.clip(a*(.46+.42*n)+e*.55,0,1); q=th.q; H_,W_=int(round(h_*q)),int(round(w_*q)); m=cv2.resize(tex.fb(int(h_),int(w_),sc=6,oc=4,seed=seed+9),(W_,H_)); c0,c1,c2=[np.array(bgr8(c),np.float32) for c in cols]; C=c0+(c1-c0)*np.clip(m*2.4-.7,0,1)[...,None]; g=np.clip((m-.60)*7,0,1)[...,None]; C=C*(1-g)+c2*g; return Print(th,box,(al*255).astype(np.uint8),t0,d,C,k,grow=grow,seed=seed,rag=.12,sm=2)
