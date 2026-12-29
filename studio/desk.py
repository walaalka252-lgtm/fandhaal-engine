"""Things on a surface seen from above (2.5D), with a real lamp or the sun. Every picture is one station on the same table: the camera travels from one to the next.
The skill gives the table (its ground, light, papers and colours); its pictures lie on it."""
from .plan import *
from .shop import *
from .shop import tag as Tag
from .sea import lens as glass_, person
from .sand import dunes,Dunes,Moonlight,layers,carved,Carve,stylus,drawer,pebble,scatter,width as hwidth,sand as sand_
from .papers import passport,idcard,letter,minicard
from .more import planks
from . import tex
E_=lambda t,t0,d=.6:ENTER(clamp((t-t0)/d))
def hue_of(c):
    import colorsys; r,g,b=[v/255. for v in rgb255(c)]; return colorsys.rgb_to_hls(r,g,b)[0]*360
class Window:
    """the light of a window on the table: panes, a little slanted; the rest lies in half shade. at = where its middle falls"""
    def __init__(s,*at,rot=-24.,w=1250.,h=1900.,nx=2,ny=3,bar=74.,soft=20.,dark=.70,sway=0.):
        s.at,s.rot,s.dark=at,rot,dark; f=.25; W_,H_=int((w+500)*f),int((h+500)*f); a=np.zeros((H_,W_,4),np.uint8); sf,cv=on(a); cv.scale(f,f); cv.translate(250,250); pw,ph=(w-bar*(nx-1))/nx,(h-bar*(ny-1))/ny
        for i in range(nx):
            for j in range(ny): x,y=i*(pw+bar),j*(ph+bar); cv.drawPath(poly([(x+y*.16,y),(x+pw+y*.16,y),(x+pw+(y+ph)*.16,y+ph),(x+(y+ph)*.16,y+ph)],True),fill('#FFFFFF'))
        sf.flushAndSubmit(); s.a=cv2.GaussianBlur(a[...,3],(0,0),soft*f); s.f=f
    def __call__(s,x0,y0,p,w,h,t):
        d=4; o=np.zeros((h//d+1,w//d+1),np.float32); k=p/d
        for x,y in s.at:
            an=math.radians(s.rot+.5*math.sin(t*.4)); z=k/s.f; hh,ww=s.a.shape; co,si=math.cos(an)*z,math.sin(an)*z; X,Y=(x-x0)*k,(y-y0)*k; M=np.float32([[co,-si,X-co*ww/2+si*hh/2],[si,co,Y-si*ww/2-co*hh/2]]); R=math.hypot(ww,hh)*z/2
            if X+R<0 or X-R>o.shape[1] or Y+R<0 or Y-R>o.shape[0]: continue
            o=np.maximum(o,cv2.warpAffine(s.a,M,(o.shape[1],o.shape[0]),flags=cv2.INTER_LINEAR).astype(np.float32)/255)
        return cv2.resize(1-s.dark*(1-o),(w,h),interpolation=cv2.INTER_LINEAR)
class Look:
    """the table of a skill: S = its Place; paper, ink, metal, kraft, a, b, good, bad = its colours; pen = its handwriting; pencol; fonts; dark, night; decor = functions (D,x,y,turn,i) that lay a small thing at the edge"""
    pen='EMSAllure'; night=dark=False; metal=GOLD; paper='#F6E9D6'; ink='#3A2A1E'; kraft='#C99F70'; a='#B9503F'; b='#46633B'; good='#46633B'; bad='#B9503F'; pencol='#0F5540'; fonts=('playfair-display-700','playfair-display-500i','hanken-grotesk-700','bricolage-grotesque-800'); decor=()
    def __init__(s,**k): s.__dict__.update(k)
far_=lambda q:math.hypot(*q)>3600
def spots(R,tall,him,r):
    """where the pictures lie: a way that turns (to the side, down, back), never over one another; with him it ends near him again"""
    e=(540.,960.) if tall else (960.,540.); half=lambda p:(p.R.get('half') or (700,860)) if tall else (p.R.get('wide') or (950,640)); g=170; P_=[((0.,0.),e)] if him else []; o=[]; sx,sy=(1,-1)[r.randint(2)],(1,-1)[r.randint(2)]
    way=([(sx,0),(0,sy),(-sx,0),(0,sy),(sx,0)] if tall else [(0,sy),(sx,0),(0,-sy),(sx,0),(0,sy)]) if him or r.rand()<.6 else ([(0,sy),(sx,0),(0,sy),(-sx,0),(0,sy)] if tall else [(sx,0),(0,sy),(-sx,0),(0,sy),(sx,0)])
    hit=lambda c,h:any(abs(c[0]-q[0])<h[0]+k[0]+g*.6 and abs(c[1]-q[1])<h[1]+k[1]+g*.6 for q,k in P_)
    for i,p in enumerate(R):
        h=tuple(map(float,half(p)))
        if p.R.get('him') and him: o.append((0.,0.)); continue
        if not P_: P_.append(((0.,0.),h)); o.append((0.,0.)); continue
        q,k=P_[0] if not o else (o[-1],next(k for c,k in P_ if c==o[-1])); j=len(o)-(0 if him else 1); ok=None
        for d in [way[j%5]]+[way[(j+1)%5],(0,sy),(sx,0),(-sx,0),(0,-sy)]:
            c=(q[0]+d[0]*(k[0]+h[0]+g)+(0 if d[0] else (r.rand()-.5)*260),q[1]+d[1]*(k[1]+h[1]+g)+(0 if d[1] else (r.rand()-.5)*360-(140 if tall and him and not o else 0)))
            if not hit(c,h): ok=c; break
        if ok is None: ok=(max(a[0]+b[0] for a,b in P_)+h[0]+g,q[1])
        P_.append((ok,h)); o.append(ok)
    return o
def place(F,R,k):
    def mk(): mk.d=Desk(F,R,k); return mk.d.S
    y0=1665. if F.tall else 1000.
    def y(t):
        d=getattr(mk,'d',None); v=y0
        if d is None: return v
        for p in R:
            if p.t0+.2<=t: v=mix(v,d.ys.get(p.n,y0),smooth((t-p.t0-.2)/.8))
        return v
    at=spots(R,F.tall,not F.faceless,np.random.RandomState((F.sd+97*k)%(2**31))); mk.far=not F.faceless and far_(at[-1]); mk.him=not F.faceless; mk.back=.95 if mk.far else 1.90; mk.y=y; return mk
def num(x):
    m=re.search(r'\d[\d.,]*',str(x)); return m.group(0) if m else None
class Desk:
    def __init__(s,F,R,k):
        s.F,s.tall=F,F.tall; r=np.random.RandomState((F.sd+97*k)%(2**31)); him=not F.faceless; s.at=spots(R,s.tall,him,r); s.r=r
        s.L=F.sk.table(F,[(0.,0.)]*him+[tuple(q) for q in s.at],np.random.RandomState((F.sd+11)%(2**31))); s.S=s.L.S; s.legs=[]; S=s.S; S.push=getattr(s.L,'push',.030); S.turn=getattr(s.L,'turn',.5); s.him=him; s.over=[]; s.ys={}
        for i,p in enumerate(R): s.p=p; s.X,s.Y=s.at[i]; s.k=i; s.leave=p.t0; s.first=True; p.R['fn'](s,p)
        L=s.legs
        if F.faceless: c0=L[0][2]; S.full=Cam(c0.x+40,c0.y+60,c0.zoom*.90,c0.tilt+3,c0.roll+1.5); L[0]=(-.6,2.6,c0); S.way=Way(S.full,*L)
        else:
            last=R[-1]
            if last.end<F.dur-.01 and not last.near and not far_(s.at[-1]): L.append((last.end-.10,2.0,None))
            S.go(*L)
        S.way.dip=.17
        if s.over: S.over=lambda x,c,t:s._over(x,c,t)
    def _over(s,x,c,t):
        for f in s.over: x=f(x,c,t)
        return x
    y=1665.
    def view(s,t,cx,cy,w,h,tilt=None,roll=None,d=None):
        """the camera goes to look at a box (relative to the station) at second t; the first view of a picture leaves by itself"""
        W,H=s.F.W,s.F.H; z=min(W*(.93 if s.tall else .86)/w,H*(.625 if s.tall else .80)/h,1.22); up=(.5-.425)*H/z if s.tall else (.5-.455)*H/z; tilt=10+8*s.r.rand() if tilt is None else tilt; roll=(s.r.rand()-.5)*6 if roll is None else roll; a=math.radians(roll); X,Y=s.X+cx,s.Y+cy
        c=Cam(X-up*math.sin(a),Y+up*math.cos(a),z,tilt,roll); t=s.leave if s.first else max(t,s.legs[-1][0]+s.legs[-1][1]*.8)
        c0=s.legs[-1][2] if s.legs else None; ds=0. if c0 is None else math.hypot(c.x-c0.x,c.y-c0.y)*min(z,c0.zoom)/W; s.legs.append((t,d or max(2.05 if s.him and len(s.legs)==0 else 1.7,min(2.6,ds*1.45)),c)); s.first=False; return c
    def add(s,*q):
        for t in q: s.S.add(t)
        return q[0] if len(q)==1 else q
    def loc(s,u,v): return s.X+u,s.Y+v
    # writing
    def fit(s,txt,size,maxw,font=None): w=hwidth(txt,size,font or s.L.pen); return size*min(1.,maxw/max(w,1.))
    def write(s,th,txt,x,y,size,t,maxw=1e9,d=None,col=None,align='l',wd=None):
        end=s.p.end-.45; d=d or min(1.35,.28+.075*len(str(txt))); t=max(min(t,end-min(d,.9)),s.p.t0+.3); d=min(d,max(.35,end-t)); z=s.fit(txt,size,maxw); w=hwidth(txt,z,s.L.pen); x=x-(w/2 if align=='c' else w if align=='r' else 0); return writing(th,txt,x,y,z,t,d,(wd or 11.5)*z/140,col or s.L.ink,font=s.L.pen)
    def pen(s,th,inks,away=None,col=None):
        pen=fountain_pen(col or s.L.pencol); s.S.fly.append(Fly(pen,penman(pen,th,inks,away=away or ((700,-300,260),(860,420,330)),az=-40 if s.r.rand()<.5 else 40,el=48,early=.8))); return pen
    def leaf(s,txt,size,x,y,t,maxw=1000.,d=.8):
        """a word pressed into the surface: gold at night, ink by day, drawn into sand"""
        L=s.L
        if L.night: z=s.fit(txt,size*1.25,maxw,'EMSAllure'); q=carved(txt,z,x-hwidth(txt,z)/2,y,t,max(d,.3+.06*len(txt)),w=9+z*.034,depth=11); s.S.things.insert(0,q.t); return q
        g=gold_leaf(txt,fit(txt,'young-serif-400',size,maxw,0),x,y,0,t,d,col=L.metal if L.dark else L.ink)
        if not L.dark: g.M[...,1]=0
        return s.add(g)
    def tick(s,f): s.S.ticks.append(f)
    def slide(s,th,t,dx,dy,d=1.0):
        """a thing comes from outside the picture at second t and lies there"""
        x,y,r=th.x,th.y,th.rot; sg=1 if s.r.rand()<.5 else -1
        def f(q): k=ENTER(clamp((q-t)/d)); th.on=k>0; th.x,th.y,th.rot=x+dx*(1-k),y+dy*(1-k),r+sg*9*(1-k)
        s.tick(f)
    def decor(s,*at):
        """small things at the edge, so that the table is lived in. at = (x,y) relative to the station"""
        D=list(s.L.decor)
        if not D: return
        s.r.shuffle(D)
        for i,(u,v) in enumerate(at): g=D[i%len(D)]; q=math.hypot(u,v) or 1.; k=1+max(0.,getattr(g,'size',180)-180)*.72/q; x,y=s.loc(u*k,v*k); g(s,x,y,(s.r.rand()-.5)*70,i)      # a large thing lies further out
    def tag(s,txt,x,y,t,rot=-6.,w=None,col=None,pen=True,z=142,least=520,h=250,ink=None):
        """a paper label with a word that is written on it"""
        w=w or max(least,min(960,290+62*len(str(txt)))); T=Tag(w,h,col or s.L.paper,x=x,y=y,rot=rot); s.add(T); A=s.write(T,txt,155,h*.655,z,t,w-225,wd=11.5,col=ink); Page(T,A); pen and s.pen(T,[A],away=((215,300,150),(900,380,330))); return T,A
def tick_(x,y,s): return [np.array(smoothway([(x,y),(x+s*.30,y+s*.36),(x+s*.95,y-s*.62)],26))]
def cup_(D,x,y,ro,i): q=cup(380,'#F6EFE4','#3A1D0E',D.L.metal,1.5,x=x,y=y,rot=ro*5); D.S.add(*q)
def glasses_(D,x,y,ro,i): D.S.add(spectacles(600,D.L.metal,x=x,y=y,rot=ro*1.4))
def pen_(D,x,y,ro,i): pe=fountain_pen(D.L.pencol); pe.x,pe.y,pe.rot,pe.z=x,y,ro*2,0; D.S.add(pe)
def parcel_(D,x,y,ro,i): D.add(parcel(420,320,120,label=None,col=D.L.kraft,x=x,y=y,rot=ro*.5,seed=8+i))
def leafy_(D,x,y,ro,i): D.add(leafy(1050,x=x,y=y,rot=ro*3,seed=1+i))
def earring_(D,x,y,ro,i): D.add(earring(210,x=x,y=y,rot=ro))
def coins_(D,x,y,ro,i):
    for j in range(3): D.add(coin(150,'$',D.L.metal,x=x+(-90,70,10)[j]+20*ro/35,y=y+(20,-60,120)[j],rot=ro*3+j*60))

cup_.size,glasses_.size,pen_.size,parcel_.size,leafy_.size,earring_.size,coins_.size=290,270,330,230,430,130,190
# ---------------------------------------------------------------- screens and papers that are drawn anew while they change
def board(w,h,q,fn,bg='#FFFFFF'):
    """a flat picture w x h units, drawn by fn(canvas)"""
    a=np.zeros((int(h*q),int(w*q),4),np.uint8); a[...,3]=255; sf,cv=on(a); cv.scale(a.shape[1]/w,a.shape[0]/h); cv.clear(C4(bg).toColor()); fn(cv); sf.flushAndSubmit(); return a[...,:3].copy()
class Tel:
    """a phone that lies there; its screen is drawn by fn(canvas,t). live(t) tells whether it changes now"""
    def __init__(s,D,fn,x,y,rot=2.,w=760,h=1420,q=1.15,bg='#FFF7EC',live=lambda t:True,rim='#D8BFA2',body='#17181A'):
        s.fn,s.w,s.h,s.q,s.bg,s.live,s.k=fn,w,h,q,bg,live,None; s.th=phone(w,h,body,q,26,rim=rim,rough=.40,coat=.10,gloss=.25,x=x,y=y,rot=rot); s.th.early=True; s.th.up=s.up; D.S.add(s.th)
    def up(s,t):
        k=round(t*30) if s.live(t) else 'still%d'%int(t*.0)
        if k==s.k: return
        s.k=k; s.th.show(board(s.w,s.h,s.q,lambda cv:s.fn(cv,t),s.bg))
def bar_(cv,w,ink='#2A211A',clock='10:24'):
    """the small line at the top of a phone"""
    text(cv,clock,'hanken-grotesk-700',36,56,66,fill(ink,.9),'l'); cv.drawRRect(rr(w-118,38,58,29,8),stroke(ink,3.4,.85)); cv.drawRRect(rr(w-112,44,38,17,4),fill(ink,.85)); cv.drawRRect(rr(w-57,47,5,12,2),fill(ink,.85))
def wrap(txt,f,z,w):
    L=['']
    for q in str(txt).split():
        if L[-1] and tw(L[-1]+' '+q,f,z)>w: L.append('')
        L[-1]=(L[-1]+' '+q).strip()
    return L
def heart_(s=1.):
    p=skia.Path(); p.moveTo(0,.36*s); p.cubicTo(-.62*s,-.08*s,-.46*s,-.56*s,-.17*s,-.50*s); p.cubicTo(-.06*s,-.48*s,0,-.38*s,0,-.30*s); p.cubicTo(0,-.38*s,.06*s,-.48*s,.17*s,-.50*s); p.cubicTo(.46*s,-.56*s,.62*s,-.08*s,0,.36*s); p.close(); return p
def star5(s=1.,k=.46,r0=-90.):
    return poly([(s*(1 if i%2==0 else k)*math.cos(math.radians(r0+i*36)),s*(1 if i%2==0 else k)*math.sin(math.radians(r0+i*36))) for i in range(10)],True)
def net_(th,x,y,z,rot,sc=1.,tilt=(0.,0.)):
    """the four corners of a thing that is in the air"""
    a=math.radians(rot); c,q=math.cos(a),math.sin(a); w,h=th.w*sc/2,th.h*sc/2; return np.array([[(x+c*i*w-q*j*h,y+q*i*w+c*j*h,z+tilt[0]*i*w+tilt[1]*j*h) for i in (-1,1)] for j in (-1,1)],float)
def top_(th): m=th.A>127; return float(np.percentile(th.H[m][::7],60)) if m.any() else 0.
def drop(D,th,t0,d=.52,h=520.,come=(60.,-150.),spin=26.,lean=.10):
    """a thing comes down through the air and lies there from second t0 on: a little turned and to the side while it falls"""
    x,y,r,z=th.x,th.y,th.rot,th.z; tp=z+top_(th); sg=1 if D.r.rand()<.5 else -1
    def net(t):
        k=(t-t0+d)/d
        if not 0<k<1: return None
        e=1-k**1.7; return net_(th,x+come[0]*e,y+come[1]*e,tp+h*e,r+spin*e,1.,(lean*sg*e,-lean*e))
    def f(t): u=t-t0; th.on=u>=0; th.sc=1+(.022*math.sin(math.pi*clamp(u/.20)) if 0<=u<.2 else 0.)
    D.tick(f); f(t0-9.); D.S.fly.append(Fly(th,net,soft=.8,floor=0.)); return th
def jump(D,th,t0,src,dst,d=.8,h=460.,rot=(0.,0.),grow=.35):
    """a small thing jumps in an arc from src to dst and lies there: h = how high"""
    th.x,th.y=dst; th.rot=rot[1]; tp=th.z+top_(th)
    def net(t):
        k=(t-t0)/d
        if not 0<k<1: return None
        e=1-(1-k)**1.8; return net_(th,src[0]+(dst[0]-src[0])*e,src[1]+(dst[1]-src[1])*e,tp+h*4*k*(1-k),rot[0]+(rot[1]-rot[0])*e,grow+(1-grow)*min(1.,k*2.2),(.16*math.sin(k*9),.12*math.cos(k*7)))
    D.tick(lambda t:setattr(th,'on',t>=t0+d)); th.on=False; D.S.fly.append(Fly(th,net,soft=.8)); D.add(th); return th
def tape(w=260,h=74,col='#EAD9B4',q=1.4,**k):
    """a strip of paper tape"""
    t=Thing(w,h,q,**k); r=np.random.RandomState(int(w+h)); a=[(6+5*r.rand(),y) for y in np.linspace(3,h-3,7)]; b=[(w-6-5*r.rand(),y) for y in np.linspace(h-3,3,7)]; m=t.solid(poly(a+b,True),1.2,.6,'bevel',col=col,rough=.72); t.C=np.clip(t.C.astype(np.float32)*(.90+.20*tex.fb(t.ph,t.pw,sc=6,oc=4,seed=3,ax=.3,ay=3.))[...,None],0,255).astype(np.uint8); return t
