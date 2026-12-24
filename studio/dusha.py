"""Ready pictures on a surface seen from above (2.5D), with a real lamp or the sun. Every picture is one station on the same table: the camera travels from one to the next.
Made from the films the owner of Fandhaal chose; the words, numbers, colours and the speaker are slots."""
from .plan import *
from .shop import *
from .sea import lens as glass_, person
from .sand import dunes,Dunes,Moonlight,layers,carved,Carve,stylus,drawer,pebble,scatter,width as hwidth,sand as sand_
from .papers import passport,idcard,letter,minicard
from .more import planks
from . import tex
E_=lambda t,t0,d=.6:ENTER(clamp((t-t0)/d))
def hue(c): return hue_of(c)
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
# ---------------------------------------------------------------- the surfaces ("skins")
class Look: pass
def _look(F,name,r,at):
    """a surface with its light, its papers and its colours. at = the middles of the stations"""
    c=F.col; h1=c.h1; cold=120<h1<330; L=Look(); L.n=name; L.metal=GOLD; tall=F.tall; W,H=F.W,F.H; him=not F.faceless; h2=hue_of(c.other[2]); green,rust='#46633B','#B9503F'
    ph=lambda **k:(phone(W,H,**k) if him else False)
    L.good,L.bad=green,rust; L.fonts=('playfair-display-700','playfair-display-500i','hanken-grotesk-700','bricolage-grotesque-800'); L.pen='EMSAllure'; L.night=False
    if name=='dek':      # light boards in the sun, palm shadows (the shop film)
        base,dark=('#DBBD98','#AF8A62') if not cold or c.light else (hx(.80,.030,h1),hx(.60,.045,h1))
        S=Place(F,slats(base,dark),ph(rim='#D8BFA2',rough=.40,coat=.10,gloss=.25),sun=(-.62,-.50,.66),light=2.0); S.look=dict(vig=.16,bl=.035); S.air=.40; S.glow=1.13; S.hmax=300.; lv=[]
        for i,(x,y) in enumerate([(0,0)]*him+list(at)):
            q=((( -1200,1120,52,1800),(1170,-1530,214,1700)),((-1200,900,22,2000),(940,-150,262,1300)),((1200,1350,300,1900),(900,-700,262,1500)),((-1500,900,30,1900),(1250,-1100,205,1600)))[(i+r.randint(4))%4]; lv+=[(x+a,y+b,d,l) for a,b,d,l in q]
        S.gobo=Palms(*lv,soft=7,dark=.84); L.paper,L.ink,L.kraft='#F6E9D6','#3A2A1E','#C99F70'; L.a=hx(.77,.075,h2 if abs((h2-h1+180)%360-180)>40 else (h1+320)%360); L.b=green; L.decor=('parcel','leafy','cup','earring','spectacles'); L.dark=False
    elif name=='marmar':      # pale stone, light of a window
        S=Place(F,ground('stone',hx(.86,.022,h1 if cold else 70.),seed=5),ph(rim='#D8CDB8',rough=.40,coat=.10,gloss=.25),sun=(-.58,-.52,.62),light=2.05); S.look=dict(vig=.18,bl=.035); S.air=.3; S.glow=1.1; S.hmax=300.; S.gobo=Window(*([(0,0)]*him+list(at)),rot=-22+44*r.rand(),nx=2,ny=3,dark=.62)
        L.paper,L.ink,L.kraft='#FBF6EC','#2B2430','#D9B98C'; L.a=hx(.70,.095,h2); L.b=hx(.40,.070,h1 if cold else 200.); L.good=L.b; L.decor=('cup','leafy','spectacles','earring','watch'); L.dark=False
    elif name=='maro':      # linen in the sun
        S=Place(F,ground('linen',hx(.84,.035,h1 if c.light else 75.),seed=3),ph(rim='#D8BFA2',rough=.40,coat=.10,gloss=.25),sun=(.60,-.52,.62),light=1.95); S.look=dict(vig=.18,bl=.035); S.air=.35; S.glow=1.1; S.hmax=300.; S.gobo=Palms(*[(x+1250,y+1300,302,1900) for x,y in [(0,0)]*him+list(at)]+[(x-1050,y-1450,142,1650) for x,y in at],soft=9,dark=.70)
        L.paper,L.ink,L.kraft='#FFFAF0','#33261C','#C99F70'; L.a=hx(.72,.095,h2); L.b=hx(.44,.075,150.); L.decor=('leafy','cup','parcel','spectacles'); L.dark=False
    elif name=='alwaax':      # dark planks, amber lamp from the right, blue night from the left (the captain's table)
        S=Place(F,planks('#5A3A25','#1E110B'),(picture(W,H,b=104) if tall else picture(W,H,b=90)) if him else False,off=(600,-820,1150),reach=1650.,light=1.30,cool=0.); S.extra=lambda t:[dict(far=1,at=(-.80,-.42,.55),col=lig('#5E8FE0',.62),size=.22)]
        L.paper,L.ink,L.kraft='#EFE5CF','#1B2440','#C9A56B'; L.a='#A32A1C'; L.b='#10264C'; L.good='#2F5B4A'; L.decor=('compass','magnifier','watch','spectacles','penrest'); L.dark=True
    elif name=='ciid':      # sand under the moon, or at dusk
        cc=h1 if cold else (30. if h1<75 or h1>330 else h1); col=hx(.585,.098,cc) if cold else hx(.70,.085,62.); CY=lig('#DDEEF8') if cold else lig('#FFE3BC'); S=Place(F,sand_(col,.8),ph()); S.air=.0; S.follow=0.; S.hmax=170.; S.dof=1.1; S.near=lambda t:[]; hi=hx(.80,.08,cc if cold else 70.); lo=hx(.36,.08,cc if cold else 40.); MO=(-.76,-.52,.36)
        def lit(t):
            k=S.dim(t); S.lamps=[dict(far=1,at=MO,col=CY*(3.0 if cold else 3.2)*k,size=.10,gobo=1)]+list(S.near(t)); S.env=(lig(lo,.20*k),lig(hx(.18,.05,cc),.12),[dict(d=(-.6,-.5,.62),w=.30,h=.30,soft=.5,col=lig(hi,.9)),dict(d=(.34,-.40,.85),w=.26,h=.24,soft=.30,col=lig('#FFE6BC',1.5*k)),dict(d=(.5,.4,.75),w=.5,h=.4,soft=.6,col=lig(lo,.8))])
        S.lit=lit; S.hills=dunes(Dunes(40.,5200.,3),flat=(1250.,900.) if not tall else (900.,1250.)); layers(S,S.hills); S.gobo=Moonlight(S,980. if tall else 800.,.10); L.paper,L.ink,L.kraft='#F1EBDC','#22303A','#B98C5C'; L.a='#D6453A'; L.b=hx(.42,.09,cc); L.metal='#E6BC5C'; L.decor=('pebbles',); L.dark=True; L.night=True; L.sand=col
    else:      # miis: leather, a warm lamp at night (the green desk)
        C_=['#175040','#1B3350','#5A2320','#6A4424','#4A2B1C','#2F3A40','#0F4A52']; C_=[q for q in C_ if abs((hue_of(q)-h1+180)%360-180)>25] or C_; col=C_[r.randint(len(C_))]; S=Place(F,ground('leather',col,seed=1+r.randint(6)),ph()); S.dim=lambda t:.84; S.reach=2100.
        L.paper,L.ink,L.kraft='#F1E9D8','#10211C','#C9A56B'; L.a='#A32A1C'; L.b=cmix(col,'#000000',.25); L.leather=col; L.decor=('cup','spectacles','watch','penrest','magnifier'); L.dark=True
    L.S=S; return L
SKINS=('dek','marmar','maro','alwaax','ciid','miis')
SKIN_SAY=dict(dek='light boards in the sun, palm shadows',marmar='pale stone, light of a window',maro='linen in the sun',alwaax="a captain's dark table, amber lamp, blue night",ciid='sand under the moon or at dusk',miis='leather, a warm lamp at night')
# ---------------------------------------------------------------- the table with its stations
class Desk:
    def __init__(s,F,R,k):
        s.F,s.tall=F,F.tall; r=s.r=np.random.RandomState((F.sd+97*k)%(2**31)); n=len(R); him=not F.faceless
        sx,sy=(1,-1)[r.randint(2)],(1,-1)[r.randint(2)]
        s.at=spots(R,s.tall,him,sx,sy,r)
        nm=F.design.get('skin') or ''; nm=nm if nm in SKINS else (('dek','maro','marmar') if F.col.light else ('miis','alwaax','ciid'))[F.sd%3]
        s.L=_look(F,nm,np.random.RandomState((F.sd+11)%(2**31)),s.at); s.S=s.L.S; s.legs=[]; S=s.S; S.push=.030; S.turn=.5; s.back=1.15; s.him=him; s.over=[]; s.ys={}
        for i,p in enumerate(R):
            s.p=p; s.X,s.Y=s.at[i]; s.k=i; s.leave=p.t0; s.first=True; s.seen=[]; p.R['fn'](s,p)
        L=s.legs
        if F.faceless: c0=L[0][2]; S.full=Cam(c0.x+40,c0.y+60,c0.zoom*.90,c0.tilt+3,c0.roll+1.5); L[0]=(-.6,2.6,c0); S.way=Way(S.full,*L)
        else:
            last=R[-1]
            if last.end<F.dur-.01 and not last.near and not far_(s.at[-1]): L.append((last.end-.10,1.45,None))
            S.go(*L)
        S.way.dip=.17
        if s.over: S.over=lambda x,c,t:s._over(x,c,t)
        S.y_=s.y
    def _over(s,x,c,t):
        for f in s.over: x=f(x,c,t)
        return x
    y=1665.
    def view(s,t,cx,cy,w,h,tilt=None,roll=None,d=None):
        """the camera goes to look at a box (relative to the station) at second t; the first view of a picture leaves by itself"""
        W,H=s.F.W,s.F.H; z=min(W*(.93 if s.tall else .86)/w,H*(.625 if s.tall else .80)/h,1.22); up=(.5-.425)*H/z if s.tall else (.5-.455)*H/z; tilt=10+8*s.r.rand() if tilt is None else tilt; roll=(s.r.rand()-.5)*6 if roll is None else roll; a=math.radians(roll); X,Y=s.X+cx,s.Y+cy
        c=Cam(X-up*math.sin(a),Y+up*math.cos(a),z,tilt,roll); t=s.leave if s.first else max(t,s.legs[-1][0]+s.legs[-1][1]*.8)
        c0=s.legs[-1][2] if s.legs else None; ds=0. if c0 is None else math.hypot(c.x-c0.x,c.y-c0.y)*min(z,c0.zoom)/W; s.legs.append((t,d or max(1.7,min(2.6,ds*1.55)),c)); s.first=False; return c
    def add(s,*q):
        for t in q: s.S.add(t)
        return q[0] if len(q)==1 else q
    def loc(s,u,v): return s.X+u,s.Y+v
    # writing
    def fit(s,txt,size,maxw,font=None): w=hwidth(txt,size,font or s.L.pen); return size*min(1.,maxw/max(w,1.))
    def write(s,th,txt,x,y,size,t,maxw=1e9,d=None,col=None,align='l',wd=None):
        end=s.p.end-.45; d=d or min(1.35,.28+.075*len(str(txt))); t=max(min(t,end-min(d,.9)),s.p.t0+.3); d=min(d,max(.35,end-t)); z=s.fit(txt,size,maxw); w=hwidth(txt,z,s.L.pen); x=x-(w/2 if align=='c' else w if align=='r' else 0); return writing(th,txt,x,y,z,t,d,(wd or 11.5)*z/140,col or s.L.ink,font=s.L.pen)
    def pen(s,th,inks,away=None,col=None):
        c=dict(dek='#D9948B',marmar='#2F4F6E',maro='#B0593F',alwaax='#1C2E55',ciid='#2F6E8E',miis=getattr(s.L,'leather','#0F5540')).get(s.L.n,'#0F5540'); pen=fountain_pen(col or c); s.S.fly.append(Fly(pen,penman(pen,th,inks,away=away or ((700,-300,260),(860,420,330)),az=-40 if s.r.rand()<.5 else 40,el=48,early=.8))); return pen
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
    # small things at the edge, so that the table is lived in
    def decor(s,*at):
        """at = (x,y) relative to the station"""
        D=list(s.L.decor); s.r.shuffle(D); L=s.L; r=s.r
        for i,(u,v) in enumerate(at):
            x,y=s.loc(u,v); n=D[i%len(D)]; ro=(r.rand()-.5)*70
            if n=='parcel': s.add(parcel(420,320,120,label=None,col=L.kraft,x=x,y=y,rot=ro*.5,seed=8+i))
            elif n=='leafy': s.add(leafy(1050,x=x,y=y,rot=ro*3,seed=1+i))
            elif n=='cup': q=cup(380,'#F6EFE4','#3A1D0E',L.metal,1.5,x=x,y=y,rot=r.rand()*360); s.add(*q)
            elif n=='earring': s.add(earring(210,x=x,y=y,rot=ro))
            elif n=='spectacles': s.add(spectacles(600,L.metal,x=x,y=y,rot=ro*1.4))
            elif n=='watch':
                w=watch(430,1.6,x=x,y=y,rot=ro); s.add(w)
                for L_,wd,a in ((104,7,300),(150,5.4,60)): h=watch_hand(L_,wd); h.x,h.y,h.rot,h.z=x,y,a+ro,22; s.add(h)
            elif n=='compass': c=compass(430,x=x,y=y); s.add(c,c.needle)
            elif n=='magnifier': s.add(magnifier(420,x=x,y=y,rot=ro*2))
            elif n=='penrest': pe=fountain_pen('#1C2E55' if L.n=='alwaax' else '#22201E'); pe.x,pe.y,pe.rot,pe.z=x,y,ro*2,0; s.add(pe)
            elif n=='pebbles':
                for j in range(5): R_=20+26*r.rand(); o=pebble(R_,('#E9EEF0','#C9D3D8','#8FA3AE',L.a)[r.randint(4)],i*7+j); o.x,o.y=x+(r.rand()-.5)*320,y+(r.rand()-.5)*260; s.add(o)
HIM=set()
HALF=dict(badeeco=(640,980),khariidad=(1000,1150),liis=(740,840),koritaan=(800,1450),dadka=(980,1050),jahwareer=(760,960),raadi=(740,880),qoraal=(770,850),diiwaan=(770,900),lacag=(620,900),taleefanno=(2700,2500))      # half of the breadth and height of a picture, upright
HALFW=dict(badeeco=(1330,560),khariidad=(1370,900),koritaan=(1000,1450),kala=(1100,640),dadka=(1300,760),raadi=(1070,660),qoraal=(1080,650),magac=(980,560),geed=(1050,640),dukaan=(1250,780),jahwareer=(1350,730),jiheeye=(1250,700),waqti=(1200,760),lacag=(1000,720))
far_=lambda q:math.hypot(*q)>2500
def spots(R,tall,him,sx,sy,r):
    """where the pictures lie: one beside the other, upright films go sideways, broad films up and down, so that the ways are short and calm"""
    e=(540,960) if tall else (960,540); pos=[]; x=0. if him else None; h0=e[0 if tall else 1]+40
    for p in R:
        hw,hh=(HALF.get(p.n,(700,860)) if tall else HALFW.get(p.n,(950,640)))
        if p.n in HIM: pos.append((0.,0.)); x=0.; h0=e[0 if tall else 1]+40; continue
        half=hw if tall else hh; x=0. if x is None else x+h0+half+190; h0=half; o=(r.rand()-.5)*2*(330 if tall else 420); pos.append((-sx*x,o-120*sy) if tall else (o,-sy*x))
    return pos
def place(F,R,k):
    def mk(): mk.d=Desk(F,R,k); return mk.d.S
    y0=1665. if F.tall else 1000.
    def y(t):
        d=getattr(mk,'d',None); v=y0
        if d is None: return v
        for p in R:
            if p.t0+.2<=t: v=mix(v,d.ys.get(p.n,y0),smooth((t-p.t0-.2)/.8))
        return v
    at=spots(R,F.tall,not F.faceless,1,1,np.random.RandomState(1)); mk.far=not F.faceless and far_(at[-1]); mk.him=not F.faceless; mk.back=.95 if mk.far else 1.35; mk.y=y; return mk
def num(x):
    m=re.search(r'\d[\d.,]*',str(x)); return m.group(0) if m else None
# ================================================================ time and numbers
@pic('2.5D','a number of days, weeks, years; a date; a deadline','calendar and pocket watch',number=('40',6),word=('maalmood',14),top=('waxaa haray',24))
def kalandar(D,p):
    n=str(p.o['number']); L=D.L; col=L.b if L.dark else cmix(L.b,'#000000',.15); m=re.fullmatch(r'\d{1,4}',n); X,Y=D.loc(*((0,-330) if D.tall else (-560,0))); ro=-3.5+7*D.r.rand()*.5; t0=p.T('number',.35); w_=p.o['word']
    q=dict(top=p.o['top'] or ' ',word_=w_ or ' ',col=col); a=calendar(n,x=X,y=Y,rot=ro,**q); a.z=49.6; b=calendar_base(a,cmix(col,'#000000',.1)); D.add(*b[:2],a)
    if m: up=calendar(str(int(n)+1),x=X,y=Y,rot=ro,seed=6,**q); up.z=51.4; D.add(up); up.up=lambda t:None; D.S.fly.append(Fly(up,lambda t:tear(up,(t-t0)/1.45))); D.tick(lambda t:setattr(up,'on',t<t0))
    D.add(b[2]); wx,wy=D.loc(*((90,1100) if D.tall else (700,120))); W0=watch(760,x=wx,y=wy,rot=11,col=L.metal); cr=crown(W0,L.metal); al=math.radians(11); R=W0.w/2+92; cr.x,cr.y=wx+R*math.sin(al),wy-R*math.cos(al); ch=chain([(cr.x+20,cr.y-60),(cr.x+200,cr.y-130),(cr.x+360,cr.y+40),(cr.x+300,cr.y+330),(cr.x+470,cr.y+620),(cr.x+390,cr.y+980)],col=L.metal); D.add(ch,cr,W0); hh,mh=watch_hand(186,9.5),watch_hand(272,7.2); t1=t0+.2
    def turn(t): k=bez(.45,0,.25,1)(clamp((t-t1)/2.2)); g=-22+(t-t1)*1.2+400*k; mh.rot=11+g; hh.rot=11-118+g/12.
    for h_,z in ((hh,23),(mh,27)): h_.x,h_.y,h_.z=wx,wy,z
    hh.up=turn; D.add(hh,mh)
    if D.tall: D.view(0,0,-330,1000,1330)
    else: D.view(0,60,40,2150,1240)
    D.decor(*(((-560,820),(760,-1100)) if D.tall else ((1450,-640),(-1500,640))))
@pic('2.5D','a big amount, a percentage, a result; or something that falls apart','raised metal letters',number=('100%',7),word=('',16),falls=('',18))
def tirada(D,p):
    L=D.L; t0=min(p.T('number',.25),p.t0+1.25); n=str(p.o['number']); z=fit(n,L.fonts[3],640 if D.tall else 620,(900 if p.o['falls'] else 1120) if D.tall else 1500,-.02); X,Y=D.loc(0,-120 if D.tall else -90); br=max(t0+1.,p.T('falls',.75)) if p.o['falls'] else None
    fall_apart(D.S,n,z,X,Y+z*.02,t0,br,font=L.fonts[3],col=L.metal,step=.07)
    if p.o['word']: tw0=max(t0+.35,p.T('word',.45)); D.leaf(p.o['word'],190,X,Y+z*.62+(190 if br else 40),tw0,1050,.9)
    r=D.r; cs=[]
    for i in range(9):      # coins or pebbles around it
        a=i*2*math.pi/9+.3*r.rand(); R=(760+190*r.rand(),720+260*r.rand()) if D.tall else (1100+190*r.rand(),560+120*r.rand()); o=coin(120+50*r.rand(),None if L.night else '$',L.metal) if not L.night else pebble(34+20*r.rand(),('#E9EEF0','#8FA3AE',L.a)[i%3],i); o.x,o.y=X+R[0]*math.cos(a),Y+R[1]*math.sin(a); o.rot=r.rand()*360; D.add(o)
    D.decor(*(((-720,-1010),(700,1000)) if D.tall else ((-1500,-560),(1480,620)))); D.view(0,0,-20,1230 if D.tall else 1900,1000)
# ================================================================ words, lists, papers
def _cover(N,col): c=Thing(N.w+60,N.h+52,1.2,N.x,N.y,N.rot); C,H_,M_=tex.leather(col,seed=21); m=c.solid(rrpath(2,2,c.w-4,c.h-4,30),8,5,'bevel',tex=tex.cut(C,c.ph,c.pw),rough=.42); c.H+=tex.cut(H_,c.ph,c.pw)*.8*(m>127); return c
def _loops(N,n=17,col=GOLD):
    L=Thing(N.w,190,1.6,0,0,N.rot,16.); L.x,L.y=N.at(N.w/2,34)
    for i in range(n):
        x=70+i*(N.w-140)/(n-1); h_=skia.Path(); h_.addOval(skia.Rect.MakeXYWH(x-21,132,42,30)); L.bit(h_,1.,1.,'bevel',col='#0A1512',rough=.9)
        for dx in (-9,9): p=skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x+dx-4.5,20,9,128),4.5,4.5); L.bit(p,26,4.5,'round',col=col,rough=.2,metal=1.)
    return L
def _tick(x,y,s): return [np.array(smoothway([(x,y),(x+s*.30,y+s*.36),(x+s*.95,y-s*.62)],26))]
@pic('2.5D','two to five things one after another: a list, a plan, steps, advice','notebook, written by hand',title=('',20),items=(['Qorshe','Hadaf','Shaqo'],(20,2,5)),end=('tick',5),least=4.0)
def liis(D,p):
    L=D.L; it=p.o['items']; n=len(it); X,Y=D.loc(0,0); N=sheet(1320,1560,L.paper,lines=118,top=330,x=X,y=Y,rot=-2.2+4*D.r.rand(),q=1.4,seed=9,rule='#5F8073' if not L.night else '#6E8796'); N.z=17; D.add(_cover(N,cmix(L.b,'#000000',.2)),stack(N,6,2.8,7.),N,_loops(N,col=L.metal)); I=[]; T=p.Ts('items'); T0=p.o['title']
    if T0: I.append(D.write(N,T0,170,330,150,max(p.lo,T[0]-.95),980,d=.75,col=cmix(L.a,L.ink,.40))); 
    y0,st=(560,236) if n<=3 else (530,218) if n==4 else (505,190); z=156 if n<=3 else 146 if n==4 else 128
    for i,(q,t) in enumerate(zip(it,T)): y=y0+i*st; I+=[Ink(N,box_(150,y-z*.60,z*.58),t-.24,.22,w=9.,col=L.ink),D.write(N,q,318,y,z,t,880,wd=12.)]
    mk=[]; te=min(p.hi,T[-1]+.95)
    if p.o['end'] in('tick','cross'):
        for i in range(n): y=y0+i*st; a=te+i*.10; mk.append(Ink(N,_tick(158,y-z*.34,z*.78) if p.o['end']=='tick' else cross(150+z*.29,y-z*.31,z*.55,seed=i),a,.20,w=17,col=L.good if p.o['end']=='tick' else '#B02A1B',nib=.75,wet=0,k=.92))
    D.pen(N,I); Page(N,*I,*mk); D.view(0,0,10 if n<5 else 40,1400,1560 if D.tall else 1500); D.decor(*(((-900,1050),(860,-1150)) if D.tall else ((1230,320),(-1250,-420))))
@pic('2.5D','one strong thought, a term, a quote; something that is promised','big handwriting on paper',word=('dib u dhac',16),line=('',26))
def qoraal(D,p):
    L=D.L; X,Y=D.loc(0,0); w,h=(1500,1650) if D.tall else (2100,1240)
    if L.night: return _insand(D,p,p.o['word'],p.o['line'],p.T('word',.2),p.T('line',.65))
    N=sheet(w,h,L.paper,x=X,y=Y,rot=1.6-3*D.r.rand(),q=1.3,seed=15,age=.45,wave=3.); D.add(N); t0=p.T('word',.2); z=D.fit(p.o['word'],330 if D.tall else 380,w-300); y=h*.50+z*.18 if p.o['line'] else h*.54+z*.2; A=D.write(N,p.o['word'],w/2,y,z,t0,w-300,align='c',wd=13.,d=min(1.5,.4+.09*len(p.o['word']))); I=[A]; ww=hwidth(p.o['word'],z,L.pen); lw=hwidth(p.o['line'],D.fit(p.o['line'],140,w-320),L.pen) if p.o['line'] else 0; u=np.linspace(0,1,60); I.append(Ink(N,[np.c_[w/2-ww*.46+ww*.92*u,y+z*.34+9*np.sin(u*6)]],t0+A.d+.12,.34,w=12,col=L.a))
    if p.o['line']: I.append(D.write(N,p.o['line'],w/2,y+z*.34+190,140,max(p.T('line',.65),t0+A.d+.55),w-320,align='c'))
    D.pen(N,I); Page(N,*I); D.view(0,0,30,min(1490,max(ww,lw)+330) if D.tall else min(1950,max(ww,lw)+600),980 if D.tall else 1080); D.decor(*(((-820,-950),(850,980)) if D.tall else ((-1300,-520),(1290,560))))
@pic('2.5D','a person or a thing that is entered, chosen, approved; a document; a name with its place or job','a list, a name in ink, a stamp',title=('Liiska',16),name=('Magaca',18),stamp=('LA HELAY',12),least=3.2)
def diiwaan(D,p):
    L=D.L; X,Y=D.loc(0,-120 if D.tall else 0); L_,(x,y),rh=register(x=X,y=Y,rot=3-5*D.r.rand(),title=p.o['title'],sub=' ',col=L.paper,ink=L.ink); L_.z=2; D.add(L_); t1=p.T('name',.25); A=D.write(L_,p.o['name'],x,y,92,t1,720,wd=12.); ts=max(t1+A.d+.25,p.T('stamp',.7)); st=stamping(D.S,L_,p.o['stamp'].upper(),1165,y-18,min(560,130+58*len(p.o['stamp'])),140,ts,deg=-7,col=L.a if L.a.startswith('#A') else '#A32A1C'); Page(L_,A,st); D.pen(L_,[A],col=L.ink)
    vy=y-875; D.view(0,-20,vy-60 if D.tall else vy*.5,1330 if D.tall else 1650,1180 if D.tall else 1000); (p.end-p.t0>3.4) and D.view(min(t1+A.d*.6,ts-1.2) if ts-t1>1.6 else t1-.35,*((60,vy-20,1130,760) if D.tall else (60,vy-20,1400,760))); D.decor(*(((-860,900),(800,1050)) if D.tall else ((1250,-300),(-1270,420))))
# ================================================================ growth, money, shop
@pic('2.5D','money that is put in and grows, a small beginning, patience, learning that bears fruit','a pot, a coin that is planted, a plant with coins, a label',word=('lacag',14),money=('yes',3),amount=('$',2),least=2.8)
def geed(D,p):
    L=D.L; px,py=D.loc(*((-20,-330) if D.tall else (-430,-10))); t0=min(p.T('word',.18),p.t0+1.35); gr=max(t0+.55,min(p.hi-1.2,p.a+.50*(p.b-p.a))); S=D.S; sa,po=pot(640,x=px,y=py,col='#F4F0E8' if not L.dark else '#EFE7DA',stripe=None); D.add(sa,po)
    if p.o['money']!='no': co=coin(196,p.o['amount'] or '$',x=px-4,y=py+14); co.H+=np.linspace(-26,26,co.pw)[None].astype(np.float32); co.sink=True; D.add(co); D.tick(lambda t:(setattr(co,'on',t>=t0),setattr(co,'z',po.top+10-13*smooth((t-t0-.06)/.42)))); toss(S,coin(196,p.o['amount'] or '$'),t0,px-4,py+14,po.top+24,floor=po.top)
    w_=max(560,min(900,300+62*len(p.o['word']))); T=tag(w_,262,L.paper,x=px+(110 if D.tall else 860),y=py+(650 if D.tall else 60),rot=-7 if D.tall else 5); D.add(T); D.add(cord([T.at(*T.hole),(px-250,py+500),(px-300,py+300),(px-262,py+190)] if D.tall else [T.at(*T.hole),(px+430,py+170),(px+350,py+130),(px+292,py+70)],5.,'#B98C5C',z=8.)); A=D.write(T,p.o['word'],158,172,142,t0+.25,w_-230,wd=11.); Page(T,A); D.pen(T,[A],away=((215,300,150),(900,380,330)))
    pl=Plant(S,px,py,po.top,gr,max(.9,min(1.6,p.end-gr-.5))); p.o['money']!='no' and pl.coins([gr+.55+i*.10 for i in range(8)],p.o['amount'] or '$',d=158); D.view(0,*((40,-40,1120,1330) if D.tall else (60,0,2050,1080)),tilt=15); D.decor(*(((-600,860),(640,-1050)) if D.tall else ((1250,-560),(-1480,470))))
GOODS=dict(saacad='Saacad',koob='Koob',ookiyaale='Ookiyaale',kareem='Kareem',hilqado='Hilqado',xirmo='Xirmo',geed='Geed',lacag='Kaadh')
def _good(k,L):
    if k=='saacad': wd=watch(330,1.6,x=0,y=0); hh=[watch_hand(88,8),watch_hand(122,6)]; hh[0].rot,hh[1].rot=-60.,30.; [setattr(q,'z',22+i*3) for i,q in enumerate(hh)]; return photo([strap(980,170,L.a),wd,*hh],'#F1E3D0',zoom=.52,roll=-14)
    if k=='koob': return photo(list(cup(330,'#F6EFE4','#3A1D0E',GOLD,1.6,x=0,y=0,rot=30)),'#BFC9A8',zoom=.50)
    if k=='ookiyaale': return photo([spectacles(620,GOLD,2.,x=0,y=0,rot=-12)],cmix(L.a,'#FFFFFF',.45),zoom=.50)
    if k=='kareem': return photo(list(bottle(320,'#A9683C',GOLD)),'#E5CFA9',zoom=.60)
    if k=='hilqado': return photo([earring(300,x=-150,y=0,rot=8),earring(300,x=165,y=10,rot=-10)],'#D9C9B4',zoom=.50)
    if k=='xirmo': return photo([parcel(470,370,130,x=0,y=0,rot=-10)],'#CBD5CF',zoom=.52)
    if k=='geed': return photo([*pot(430,x=0,y=0),leafy(560,x=0,y=0,rot=30)],'#E9DDC8',zoom=.52)
    return photo([minicard(0,x=0,y=0,rot=-12.)],'#EADFCB',zoom=.55)
@pic('2.5D','a shop on the phone, selling online, a product page, an app that is built or uploaded','a phone with a shop, parcels, a shop sign',name=('Dukaankayga',14),goods=(['saacad','koob','ookiyaale','kareem'],(12,4,4)),names=([],(12,0,4)),prices=([],(7,0,4)),button=('Upload',12),done=('Waa furan yahay',16),sign=('XIRAN',9),sign2=('FURAN',9),least=3.0)
def dukaan(D,p):
    L=D.L; g=[k if k in GOODS else 'xirmo' for k in p.o['goods']]
    if any(k not in GOODS for k in p.o['goods']): D.F.warn.append('dukaan: goods are pictures: take four of %s, and give their "names"'%', '.join(GOODS))
    nm=list(p.o['names'])+['']*4; pr_=list(p.o['prices'])+['']*4; x,y=D.loc(*((0,110) if D.tall else (-260,0))); a=min(p.T('name',.12),p.t0+.95); te=max(a+1.2,p.T('button',.50)); dn=max(te+1.2,p.T('done',.86)); Z=Shop(dict(open=a-.15,tiles=[a+.30+i*.16 for i in range(4)],press=te,stuck=(dn-.01,.98),done=(dn,dn+.35)),dict(name=p.o['name'],button=p.o['button'],stuck=' ',done=p.o['done']),[(_good(k,L),nm[i],pr_[i]) for i,k in enumerate(g)],x=x,y=y,rot=2.,a=L.a if not L.dark else cmix(L.a,'#FFFFFF',.35),b=L.good); D.add(Z.th)
    if p.o['sign']: sx,sy=D.loc(*((-10,-875) if D.tall else (820,-120))); DoorSign(D.S,p.o['sign'],p.o['sign2'] or p.o['sign'],dn-.05,x=sx,y=sy,rot=-3.,w=800,h=330,nail=(0.,-300.),lift=165.,cols=(L.bad,L.good))
    q=D.loc(*((-690,410) if D.tall else (700,430))); D.add(parcel(420,330,130,label='',col=L.kraft,x=q[0],y=q[1],rot=-9)); q=D.loc(*((625,670) if D.tall else (1220,330))); D.add(parcel(330,270,100,label='',col=L.kraft,x=q[0],y=q[1],rot=14,seed=9))
    D.view(0,0,-60 if D.tall else 0,940 if D.tall else 2350,2050 if D.tall else 1480,tilt=11)
@pic('2.5D','closed and then open; before and after; no and then yes; a change of state','the sign on a shop door turns over',front=('XIRAN',11),back=('FURAN',11))
def calaamad(D,p):
    L=D.L; X,Y=D.loc(0,-40); t0=max(p.t0+1.6,p.T('back',.6)); DoorSign(D.S,p.o['front'].upper(),p.o['back'].upper(),t0,x=X,y=Y,rot=-3.,w=1060,h=440,nail=(0.,-400.),lift=240.,cols=(L.bad,L.good)); D.view(0,0,-150,1240 if D.tall else 1900,1050,tilt=9); D.decor(*(((-560,560),(620,-900),(420,820)) if D.tall else ((-1050,420),(1080,-380),(960,560))))
@pic('2.5D','confusion, searching for the way, a difficult choice, a question without answer; with found: the way is found','a wooden labyrinth, a golden ball that runs into dead ends',word=('Xagee?',12),found=('',12),least=3.2)
def jahwareer(D,p):
    L=D.L; x,y=D.loc(0,-90 if D.tall else 0); cs=((4,1),(2,3),(4,3)); M=Maze(7,seed=79,x=x,y=y,rot=-3,start=(1,0),marks=[(q,'?') for q in cs],goal=(6,6),floor=L.good if not L.dark else cmix(L.b,'#000000',.1)); D.add(M.t); a=p.t0+1.0; e=p.hi; wy,st=M.way((1,0),*cs) if not p.o['found'] else M.way((1,0),(4,1),(2,3),(6,6)); n=3; ks=[(a,0)]+[(a+(e-a)*(i+1)/n,st[i+1]) for i in range(n)]
    R=Roll([M.t.at(*M.xy(*q)) for q in wy],ks); orb(D.S,lambda t:(*R.pos(t),M.floor),98,floor=M.floor); Page(M.t,Trail(M.t,R,M.back))
    if p.o['word']: T=tag(max(520,min(900,280+66*len(p.o['word']))),240,L.paper,x=x+(170 if D.tall else 1130),y=y+(880 if D.tall else 40),rot=-6); D.add(T); tq=p.T('word',.45); A=D.write(T,p.o['word'],150,158,132,tq,T.w-220); Page(T,A); D.pen(T,[A],away=((215,300,150),(900,380,330)))
    if p.o['found']: b=badge(190,L.good); toss(D.S,b,e-.15,*M.t.at(*M.xy(6,6)),M.t.z+70,d=.4,high=620,come=(260.,-160.),lean=(0.,0.),turns=1.,stay=True)
    D.view(0,0,0,1480 if D.tall else 2550,1560 if D.tall else 1430,tilt=15); D.decor(*(((760,-1130),(-760,1130)) if D.tall else ((1240,-560),(-1240,560))))
@pic('2.5D','money that is counted, earned, saved, paid; a price; a salary','coins fall into rows, a label with the amount',amount=('$1,000',10),word=('',16),sym=('$',2),least=2.8)
def lacag(D,p):
    L=D.L; X,Y=D.loc(0,-260 if D.tall else -40); t0=p.t0+1.0; t1=p.T('amount',.45); r=D.r; n=4 if D.tall else 6; rows=3; k=0; tot=n*rows
    for j in range(rows):
        for i in range(n):
            x,y=X+(i-(n-1)/2)*258+(r.rand()-.5)*14,Y+(j-1)*262+(r.rand()-.5)*14; c=coin(226,p.o['sym'] or '$',L.metal,2.2); c.rot=(r.rand()-.5)*50; ti=t0+(min(p.hi,t1+.9)-t0)*k/tot; toss(D.S,c,ti,x,y,0.,d=.42,high=620,come=(160.,-240.),turns=.8,stay=True)
            if r.rand()<.55: c2=coin(226,p.o['sym'] or '$',L.metal,2.2); c2.rot=(r.rand()-.5)*60; toss(D.S,c2,ti+.55,x+12,y-10,13.,d=.42,high=620,come=(160.,-240.),turns=.8,stay=True)
            k+=1
    w_=max(620,min(1050,300+78*len(p.o['amount']))); T=tag(w_,290,L.paper,x=X+(40 if D.tall else 60),y=Y+(690 if D.tall else 640),rot=-5); D.add(T); I=[D.write(T,p.o['amount'],165,196,170,t1,w_-240,wd=13.)]; Page(T,*I); D.pen(T,I,away=((215,300,150),(900,380,330)))
    if p.o['word']: D.leaf(p.o['word'],170,X,Y-(560 if D.tall else 540),p.t0+.9,980)
    D.view(0,0,-180 if D.tall else 20,1180 if D.tall else 1900,1500 if D.tall else 1350,tilt=14); D.decor(*(((-650,900),(660,-1180)) if D.tall else ((-1350,470),(1330,-500))))
# ================================================================ places and ways
PLACES={k:v for k,v in (l.split(':') for l in 'afrika:20,4 africa:20,4 geeskaafrika:46.5,7.5 bariga:42,3 carabta:46,23 jasiiraddacarabta:46,23 carab:46,23 aasiya:86,30 asia:86,30 yurub:12,49 europe:12,49 ameerika:-98,39 mareykanka:-98,39 maraykanka:-98,39 usa:-98,39 hindiya:78,22 india:78,22 shiinaha:104,34 china:104,34 jabaan:138,36 japan:138,36 kuuriya:128,36.5 indooneesiya:113,-1 malaysia:102,4 turkiga:35,39 ingiriiska:-1.6,52.6 britain:-1.6,52.6 faransiiska:2.4,46.6 jarmalka:10.4,51 talyaaniga:12.6,42.6 isbaanishka:-3.7,40 iswiidhan:15.5,62 noorweey:9,61 kanada:-100,56 canada:-100,56 braziil:-52,-10 ustaraaliya:134,-25 koonfurafrika:24,-29 masar:30,27 suudaan:30,15.5 itoobiya:39.6,9 keeniya:37.8,.4 soomaaliya:46,5.5 somalia:46,5.5 somaliland:45.5,9.8 puntland:49.5,9.2 yaman:47.5,15.6 cumaan:57,21 imaaraadka:54.3,24 sucuudiga:45,24 ciiraaq:43.7,33 iran:53,32 suuriya:38.5,35 falastiin:35.2,31.9 bakistaan:69,30 badweyntahindiya:70,-5 baddacas:38.5,20 baddacad:50,12 kaliforniya:-119.5,37 koonfurtaafrika:24,-29 nayjeeriya:8,9.5 marooko:-6.5,32 berbera:45.01,10.44 hargeysa:44.06,9.56 muqdisho:45.34,2.05 kismaayo:42.54,-0.36 boosaaso:49.18,11.28 garoowe:48.48,8.41 burco:45.53,9.52 boorama:43.18,9.94 jabuuti:43.15,11.59 baydhabo:43.65,3.11 gaalkacyo:47.43,6.77 diridhaba:41.87,9.59 jigjiga:42.79,9.35 addisababa:38.75,9.03 nairobi:36.82,-1.29 mombasa:39.66,-4.04 daressalaam:39.28,-6.8 kampala:32.58,0.35 kigali:30.06,-1.95 khartoum:32.56,15.5 qaahira:31.24,30.04 cairo:31.24,30.04 maka:39.83,21.42 makkah:39.83,21.42 mecca:39.83,21.42 madina:39.61,24.47 jidda:39.17,21.54 riyadh:46.72,24.69 dubai:55.27,25.2 abudhabi:54.37,24.45 doha:51.53,25.29 kuwait:47.98,29.37 sanca:44.21,15.35 cadan:45.03,12.79 aden:45.03,12.79 yemen:44.21,15.35 baqdaad:44.39,33.31 dimishiq:36.29,33.51 quddus:35.21,31.77 beirut:35.5,33.89 amman:35.93,31.95 istanbul:28.98,41.01 ankara:32.86,39.93 tehran:51.39,35.69 athens:23.73,37.98 roma:12.5,41.9 rome:12.5,41.9 milano:9.19,45.46 madrid:-3.7,40.42 lisbon:-9.14,38.72 paris:2.35,48.86 london:-0.13,51.51 southampton:-1.4,50.9 dublin:-6.26,53.35 amsterdam:4.9,52.37 brussels:4.35,50.85 berlin:13.4,52.52 hamburg:9.99,53.55 frankfurt:8.68,50.11 munich:11.58,48.14 vienna:16.37,48.21 zurich:8.54,47.38 copenhagen:12.57,55.68 stockholm:18.07,59.33 oslo:10.75,59.91 helsinki:24.94,60.17 warsaw:21.01,52.23 moscow:37.62,55.76 kyiv:30.52,50.45 newyork:-74.0,40.71 washington:-77.04,38.91 minneapolis:-93.27,44.98 columbus:-83.0,39.96 seattle:-122.33,47.61 losangeles:-118.24,34.05 sanfrancisco:-122.42,37.77 chicago:-87.63,41.88 toronto:-79.38,43.65 ottawa:-75.7,45.42 mexico:-99.13,19.43 havana:-82.38,23.13 riodejaneiro:-43.17,-22.91 saopaulo:-46.63,-23.55 buenosaires:-58.38,-34.6 lagos:3.38,6.52 accra:-0.19,5.6 dakar:-17.47,14.72 casablanca:-7.59,33.57 tunis:10.18,36.81 tripoli:13.19,32.89 capetown:18.42,-33.92 johannesburg:28.05,-26.2 mumbai:72.88,19.08 delhi:77.21,28.61 karachi:67.0,24.86 kabul:69.21,34.56 dhaka:90.41,23.81 colombo:79.86,6.93 bangkok:100.5,13.76 kualalumpur:101.69,3.14 singapore:103.82,1.35 jakarta:106.85,-6.21 manila:120.98,14.6 hongkong:114.17,22.32 guangzhou:113.26,23.13 shanghai:121.47,31.23 beijing:116.41,39.9 seoul:126.98,37.57 tokyo:139.69,35.68 osaka:135.5,34.69 sydney:151.21,-33.87 melbourne:144.96,-37.81 somaliya:46.0,5.5 soomaaliya:46.0,5.5 somalia:46.0,5.5 somaliland:44.8,9.7 itoobiya:39.6,8.6 kenya:37.9,0.5 masar:30.8,26.8 egypt:30.8,26.8 sacuudi:44.5,24.0 turkiga:35.2,39.0 turkey:35.2,39.0 talyaaniga:12.6,42.8 italy:12.6,42.8 faransiiska:2.4,46.6 france:2.4,46.6 jarmalka:10.4,51.1 germany:10.4,51.1 ingiriiska:-1.5,52.6 england:-1.5,52.6 maraykanka:-98.0,39.5 america:-98.0,39.5 usa:-98.0,39.5 shiinaha:104.0,35.5 china:104.0,35.5 jabaan:138.2,36.6 japan:138.2,36.6 hindiya:78.9,21.8 india:78.9,21.8 ruushka:60.0,58.0 russia:60.0,58.0 kanada:-100.0,56.0 canada:-100.0,56.0 iswiidhan:15.5,61.0 sweden:15.5,61.0 norway:9.0,61.0 africa:18.0,4.0 yurub:14.0,49.0 aasiya:90.0,35.0'.split())}
def spot(x):
    """a place: its name, or ["name", longitude, latitude] -> name, lon, lat"""
    if isinstance(x,(list,tuple)) and len(x)==3: return str(x[0]),float(x[1]),float(x[2])
    k=re.sub(r'[^a-z]','',str(x).lower()); k=k if k in PLACES else next((q for q in PLACES if like(q,k)>.88),None)
    if k is None: raise Bad('khariidad: I do not know the place "%s". Write ["%s", longitude, latitude]'%(x,x))
    a,b=PLACES[k].split(','); return str(x),float(a),float(b)
@pic('2.5D','a country, a city, a journey, where something comes from or goes to, trade, a sea','an old chart, a red thread from place to place, pins',places=(['Berbera','Cadan'],(40,1,4)),label=('',22),least=3.6)
def khariidad(D,p):
    L=D.L; Q=[spot(x) for x in (p.o['places'] if not(p.o['places'] and isinstance(p.o['places'][0],(int,float))) else [p.o['places']])]; T=p.Ts('places',.08,.62); lo=np.array([q[1] for q in Q]); la=np.array([q[2] for q in Q]); sl,sa=max(np.ptp(lo),4.),max(np.ptp(la),4.); span=max(sl*2.1,sa*2.5 if D.tall else sa*3.6,17. if len(Q)<2 else 13.); c0,c1=(lo.min()+lo.max())/2,(la.min()+la.max())/2; w,h=(1950,2250) if D.tall else (2700,1750); mer=lambda f:math.degrees(math.log(math.tan(math.radians(45+f/2)))); inv=lambda m:2*math.degrees(math.atan(math.exp(math.radians(m))))-90
    m=mer(np.clip(c1,-60,70)); hv=span*h/w*.5; X,Y=D.loc(0,-40); C=Chart(w,h,lon0=float(c0),span=float(span),lat=(float(inv(m-hv)),float(inv(m+hv))),x=X,y=Y,rot=-2.+4*D.r.rand(),seed=77,folds=(2,3) if D.tall else (4,2),paper=L.paper); t_=C.t; t_.z=2; D.add(t_); ink='#4A3A28'
    def g(cv): x,y=C.xy(c0+span*.36,float(inv(m-hv*.70))); rose(cv,x,y,190)
    t_.draw(g,t_.A); pt=[t_.at(*C.xy(q[1],q[2])) for q in Q]; I=[]; boxes=[]; uv=[np.array(C.xy(q[1],q[2])) for q in Q]
    for a,b in zip(uv,uv[1:]):      # the thread is in the way of the names
        d=b-a; n_=np.array([-d[1],d[0]])*.13*(1 if d[0]>0 else -1); boxes+=[(*((1-k)**2*a+2*k*(1-k)*((a+b)/2+n_*2)+k*k*b-22),44,44) for k in np.linspace(.12,.88,14)]
    for i,((n,a,b),(x,y),t) in enumerate(zip(Q,pt,T)):
        pin(D.S,x,y,t,'#C0392B' if i==0 else '#E0A32C',36); u,v=C.xy(a,b); z=D.fit(n,150,620); w_=hwidth(n,z,L.pen); c=[]
        for sd in (1,-1):
            for up in (-46,-190,155,275,20): bx=(u+60 if sd>0 else u-60-w_,v+up-z*.62,w_,z*.85); hit=sum(max(0,min(bx[0]+bx[2],q[0]+q[2])-max(bx[0],q[0]))*max(0,min(bx[1]+bx[3],q[1]+q[3])-max(bx[1],q[1])) for q in boxes+[(C.xy(q[1],q[2])[0]-60,C.xy(q[1],q[2])[1]-60,120,120) for q in Q]); out=max(0,60-bx[0])+max(0,bx[0]+bx[2]-w+60); c.append((hit+out*900+abs(up+46)*8+(300 if sd<0 else 0),sd,up,bx))
        _,sd,up,bx=min(c); boxes.append(bx); LB=(LB if i else [])+[bx]; I.append(D.write(t_,n,bx[0],v+up,z,t+.10,640,wd=13.,col='#2A1F14'))
    for i in range(len(pt)-1): a,b=np.array(pt[i]),np.array(pt[i+1]); d=b-a; n_=np.array([-d[1],d[0]])*.13; th=Thread([a,(a+b)/2+n_*(1 if d[0]>0 else -1),b],T[i]+.35,max(.7,min(1.6,T[i+1]-T[i]-.25)),r=8.,col='#A62A1C'); D.add(th.t)
    if p.o['label']: I.append(D.write(t_,p.o['label'],w/2,h*.115,150,max(p.t0+1.,T[0]-.2),w-420,align='c',col=ink))
    Page(t_,*I); D.pen(t_,I); D.view(0,0,-60,1430 if D.tall else 2050,1560 if D.tall else 1240,tilt=12)
    if len(Q)>1 and T[-1]-T[0]>1.6: q=[(u-50,v-50,100,100) for u,v in uv[-2:]]+LB[-2:]; a0,a1=min(z[0] for z in q),max(z[0]+z[2] for z in q); b0,b1=min(z[1] for z in q),max(z[1]+z[3] for z in q); e=t_.at((a0+a1)/2,(b0+b1)/2); D.view(T[-1]-.9,e[0]-D.X,e[1]-D.Y-40,max(1120 if D.tall else 1650,a1-a0+190),max(1150 if D.tall else 950,b1-b0+240),tilt=15)
    D.decor(*(((-880,1150),(900,-1250)) if D.tall else ((-1500,760),(1500,-820))))
@pic('2.5D','stages of life, growth from small to great, a long way, time that passes and builds','a line on paper that becomes a way: seed, shoot, young tree, great tree',start=('bilow',14),middle=('dulqaad',14),top=('guul',14),least=5.5)
def koritaan(D,p):
    L=D.L; X0,Y0=D.loc(0,0); N=sheet(1560,2900,L.paper,x=X0,y=Y0,rot=1.6,q=1.3,seed=15,age=.5,wave=3.); D.add(N); col=L.ink; I=[]; t0=min(p.T('start',.05),p.t0+1.2); t2=max(t0+2.4,min(p.hi,p.T('top',.85)+.3)); t1=t0+.7; A=D.write(N,p.o['start'],170,2380,262,t0,900,wd=17.); I.append(A); wx=hwidth(p.o['start'],D.fit(p.o['start'],262,900),L.pen); way=[(170+wx+70,2396),(1420,2330),(1462,2210),(1330,2095),(900,2052),(470,2020),(215,1905),(250,1760),(560,1695),(980,1678),(1330,1604),(1402,1450),(1210,1335),(770,1296),(330,1236),(172,1096),(330,964),(700,924),(1100,908),(1440,892)]; way=np.array(smoothway(way,520)); LN=Ink(N,[way],t1,t2-t1,w=11.,col=col,nib=.6,wet=.4); I.append(LN); when=lambda x,y:t1+(t2-t1)*float(np.argmin(np.hypot(way[:,0]-x,way[:,1]-y)))/len(way); M=[]; gr=('#3E7F57','#7FB07A','#C9A24A')
    X,Y=640,2034; ts=when(X,Y); u=np.linspace(0,2*np.pi,40); M+=[Ink(N,[np.c_[X+26*np.cos(u+1),Y+44+17*np.sin(u+1)]],ts,.35,w=8,col=col,wet=.3),wash(N,(X-60,Y+4,120,90),[(X,Y+44)],20,ts+.2,.6,('#8A5A2B','#B98A4A','#6B3F1D'),.85,3)]
    X,Y=1010,1674; ts=when(X,Y); st=np.array(smoothway([(X,Y),(X-10,Y-70),(X+6,Y-140)],24)); lf=lambda s_:np.array(smoothway([(X+4,Y-136),(X+s_*50,Y-186),(X+s_*112,Y-176),(X+s_*92,Y-136),(X+s_*44,Y-122),(X+6,Y-134)],40)); M+=[Ink(N,[st,lf(1),lf(-1)],ts,.65,w=8,col=col,wet=.3),wash(N,(X-150,Y-220,300,130),[(X+40,Y-152),(X+76,Y-158),(X-40,Y-152),(X-76,Y-158)],24,ts+.35,.8,gr,.9,5,grow=(X,Y-130))]
    for (X,Y,h_,sd_,dp,rad_,dd) in ((560,1266,330,4,5,20,.9),(800,914,740,11,8,32,1.1)):
        ts=when(X,Y)-(.0 if h_<500 else .30); S_,T_=_tree(X,Y,h_,sd_,dp); mx=max(d for _,d,_ in S_)
        for q_ in range(mx,-1,-1):
            q=[a for a,d,_ in S_ if d==q_]
            if q: M.append(Ink(N,q,ts+(mx-q_)*dd*.62/mx,dd*.42,w=max(4.2,(h_*.035)*(.66**(mx-q_))),col=col,wet=.25,gap=.02))
        P_=np.array([(a,b) for a,b,_ in T_]); x0,y0,x1,y1=P_[:,0].min()-90,P_[:,1].min()-90,P_[:,0].max()+90,P_[:,1].max()+90; M.append(wash(N,(x0,y0,x1-x0,y1-y0),P_,rad_,ts+dd*.45,1.3,gr,.92,sd_,grow=(X,Y-h_*.45)))
        if h_>500: r=np.random.RandomState(3); a=np.zeros((int(y1-y0),int(x1-x0)),np.uint8); [cv2.circle(a,(int(px-x0+(r.rand()-.5)*50),int(py-y0+22+(r.rand()-.5)*30)),int(13+6*r.rand()),255,-1,cv2.LINE_AA) for px,py in P_[r.choice(len(P_),26,False)]]; M.append(Print(N,(x0,y0,x1-x0,y1-y0),a,ts+dd+.35,.9,'#E0A32C',.93,grow=(X,Y-h_*.5),seed=8,rag=.10))
    I2=[D.write(N,p.o['middle'],760,1880,190,p.T('middle',.42),640),D.write(N,p.o['top'],815,1130,190,max(when(800,914),p.T('top',.8)),640)]; Page(N,*I,*M,*I2); D.pen(N,I,away=(620,-420,300)); e=max(t0+1.3,t2-1.7); D.ys['koritaan']=1800. if D.tall else 1010.
    if D.tall: D.view(0,0,820,1480,1050,tilt=11); D.view(t1+.25,20,60,1500,1500,10,1.6,d=max(1.6,(t2-t1)*.62)); D.view(e,20,-330,1500,1700,7,1.6,1.7)
    else: D.view(0,0,930,1700,1000,tilt=11); D.view(t1+.25,20,150,1750,1150,10,1.6,d=max(1.6,(t2-t1)*.62)); D.view(e,20,-760,1750,1180,7,1.6,1.7)
def _tree(x,y,h,seed=0,depth=8,lean=0.):
    r=np.random.RandomState(seed); S_=[]; L=[]
    def go(x,y,a,l,d):
        n=max(6,int(l/7)); c=(r.rand()-.5)*.5; u=np.linspace(0,1,n); an=a+c*(u-.5)*1.1; q=np.c_[x+np.cumsum(np.sin(an))*l/n,y-np.cumsum(np.cos(an))*l/n]; S_.append((q,d,l)); x2,y2=q[-1]
        if d<=0 or l<h*.030: L.append((x2,y2,d)); return
        if d<=3: L.append((x2,y2,d))
        k=2 if r.rand()<.62 else 3
        for i in range(k): go(x2,y2,a*.86+(i-(k-1)/2)*(.62+.24*r.rand())+(r.rand()-.5)*.2,l*(.70+.13*r.rand()),d-1)
    go(x,y,lean,h*.26,depth); return S_,L
def _insand(D,p,word,line,t0,t1):
    """words drawn into the sand with a white pencil; rings like water around them"""
    word,line=[q.capitalize() if q.isupper() and len(q)>3 else q for q in (word,line)]; t1=min(t1,p.end-.60-min(1.3,.3+.06*len(line or ''))); X,Y=D.loc(0,-60); z=D.fit(word,430,1080 if D.tall else 1650); ww=hwidth(word,z); y=Y+z*.18-(90 if line else 0); t0=min(t0,p.t0+1.5); d1,d2=min(1.5,.35+.09*len(word)),min(1.3,.3+.06*len(line or '')) if line else 0.; q=min(1.,max(.35,(p.end-.40-t0)/(d1+d2+.2))); d1,d2=d1*q,d2*q; t1=max(min(t1,p.end-.40-d2),t0+d1+.12); a=carved(word,z,X-ww/2,y,t0,d1,w=25*z/430+3,depth=14); D.S.things.insert(0,a.t); pen=stylus(); L_=[a]
    w2=ww
    if line: z2=D.fit(line,170,1080 if D.tall else 1500); w2=hwidth(line,z2); b=carved(line,z2,X-w2/2,y+z*.30+190,t1,d2,w=13,depth=9); D.S.things.insert(0,b.t); L_.append(b)
    D.S.fly.append(Fly(pen,drawer(pen,L_,away=(520,-520,330)))); r=D.r
    for i in range(16): R=22+34*r.rand(); o=pebble(R,('#E9EEF0','#8FA3AE',D.L.a,'#C9D3D8')[r.randint(4)],i); an=i*2*math.pi/16+.3*r.rand(); o.x,o.y=X+(max(ww,w2)/2+230+160*r.rand())*math.cos(an),Y+((620 if D.tall else 470)+130*r.rand())*math.sin(an); D.add(o)
    D.view(0,0,-60,min(1250,ww+210) if D.tall else min(2000,ww+700),880,tilt=16)
# ================================================================ people, names, papers
@pic('2.5D','who somebody is, identity, nationality, papers, law, a government, documents','passport, card with his picture, an official letter',card=('KAARKA AQOONSIGA',20),book=('BAASABOOR',12),paper=('SHARCI',12),name=('Magacaaga',16),least=3.0)
def aqoonsi(D,p):
    L=D.L; F=D.F; ta,tb,tc=[min(q,p.hi) for q in (p.t0+.95,max(p.t0+1.35,p.T('paper',.35)),max(p.t0+1.75,p.T('card',.5)))]; col=L.b; P_=[(passport(col=col,title=p.o['book'].upper()),(-300,-420,-9.,4.) if D.tall else (-560,-60,-9.,4.),ta),(letter(title=p.o['paper'].upper()),(330,-330,6.,4.) if D.tall else (520,-40,6.,4.),tb),(idcard(top=p.o['card'].upper(),name=p.o['name'],col=cmix(col,'#1C86B4',.35)),(10,170,-3.,16.) if D.tall else (0,150,-3.,16.),tc)]; ic=P_[2][0]
    for o,(u,v,ro,z),_ in P_: o.p=(*D.loc(u,v),ro,z); D.add(o)
    def f(t):
        for o,_,t0 in P_: k=clamp((t-t0)/.70); e=1-ENTER(k); o.on=k>0; o.x,o.y,o.rot,o.z=o.p[0]+210*e,o.p[1]-560*e,o.p[2]+24*e,o.p[3]+30*min(1,e*1.6); o.sc=1+.20*e; o.al=min(1.,k*5)
        if ic.on and not F.faceless: ic.show(F.foot(int(round(t*F.fps))),F.face)
    D.tick(f); f(0); D.view(0,0,-110 if D.tall else 20,1290 if D.tall else 1950,1400 if D.tall else 1120,tilt=14); D.decor(*(((-640,860),(690,900)) if D.tall else ((-1330,560),(1340,-560))))
@pic('2.5D','a name, a brand, a company, a channel, a person who is introduced','raised letters on an enamel plate, a picture frame',name=('MAGACA',12),sub=('',22))
def magac(D,p):
    L=D.L
    if L.night: return _insand(D,p,p.o['name'],p.o['sub'],p.T('name',.2),p.T('sub',.6))
    X,Y=D.loc(0,-260 if D.tall else -60); t0=min(p.T('name',.2),p.t0+1.3); w_=1180 if D.tall else 1650; n=nameplate(p.o['name'].upper(),w_,430,col=L.b,metal=L.metal,x=X,y=Y,rot=-3.); D.add(n); C0,M0,H0=n.C.copy(),n.M.copy(),n.H.copy(); sh=np.linspace(-.25,1.25,n.pw)[None]
    def gl(t): k=clamp((t-t0)/1.2); n.on=True; b=np.exp(-((sh-(-.3+1.6*k))/.07)**2)*(0<k<1); n.C=np.clip(C0.astype(np.float32)*(1+1.1*b[...,None]),0,255).astype(np.uint8) if 0<k<1 else C0; n.mip=None if 0<k<=1.0 else n.mip
    D.tick(gl)
    if p.o['sub']: T=tag(max(620,min(1080,300+50*len(p.o['sub']))),240,L.paper,x=X+60,y=Y+480,rot=4); D.add(T); t2=max(min(p.T('sub',.6),t0+3.),t0+.5); A=D.write(T,p.o['sub'],150,158,126,t2,T.w-210); Page(T,A); D.pen(T,[A],away=((215,300,150),(900,380,330))); D.slide(T,A.t0-1.15,0,1500)
    D.view(0,0,-150 if D.tall else 40,w_+90,1000,tilt=16); D.decor(*(((-520,-760),(690,900),(-600,800)) if D.tall else ((-1250,480),(1240,-470),(1160,520))))
@pic('2.5D','people, a community, followers, a family, everyone against one, alone and then together','game figures of wood gather around a golden one',word=('',16),count=('many',5))
def dadka(D,p):
    L=D.L; X,Y=D.loc(0,-140 if D.tall else -20); r=D.r; t0=p.T('word',.35) if p.o['word'] else p.t0+1.1; t0=min(max(t0,p.t0+.95),p.hi-.6); te=t0; t0=min(t0,p.t0+1.7)
    def pawn(d,col,metal,ro): R=d/2; return turned(d,[(0,R*1.9),(R*.28,R*1.84),(R*.48,R*1.55),(R*.55,R*1.2),(R*.50,R*1.08),(R*.60,R*1.0),(R*.62,R*.7),(R*.80,R*.45),(R*.93,R*.34),(R,R*.05)],1.9,col,ro,metal,.35 if metal<.5 else 0.)
    me=pawn(250,L.metal,1.,.2); me.x,me.y=X,Y; D.add(me); W=[]; cols=['#C99F70','#B98350','#E2C39A','#8A5A34',L.a,L.b] if L.dark else ['#8A5A34','#6B4226','#B98350',L.a,L.b,'#E9DCC6']; few=p.o['count']=='few'; k=0; Q=[]
    for R,n in ((330,7),(560,12),(800,17)) if not few else ((360,6),):
        for i in range(n):
            a=i*2*math.pi/n+R*.01+.16*r.randn(); x,y=X+R*(1. if D.tall else 1.35)*math.cos(a),Y+R*(1.10 if D.tall else .72)*math.sin(a); 
            if any((x-u)**2+(y-v)**2<186**2 for u,v in Q) or (p.o['word'] and y<Y-(1010 if D.tall else 700)+150): continue
            Q.append((x,y)); o=pawn(150+26*r.rand(),cols[r.randint(len(cols))],0.,.34); o.q1=np.array([x,y]); d=np.array([math.cos(a),math.sin(a)]); o.q0=o.q1+d*(700+300*r.rand())+np.array([-d[1],d[0]])*200*r.randn(); o.t0=t0-.35+(.9+max(0.,te-t0)*.85)*r.rand()+R*.0006; o.d=1.1+.5*r.rand(); W.append(o); D.add(o); k+=1
    def f(t):
        for o in W: u=clamp((t-o.t0)/o.d); e=1-(1-u)**2.4; q=o.q0*(1-e)+o.q1*e; o.x,o.y=q; o.z=5*abs(math.sin(u*math.pi*3))*(1-u); o.on=u>0
    D.tick(f)
    if p.o['word']: D.leaf(p.o['word'],210,X,Y-(1010 if D.tall else 700),t0+.3)
    D.view(0,0,-190 if D.tall else -130,1240 if D.tall else 2100,1900 if D.tall else 1520,tilt=20)
# ================================================================ to look, to choose, to weigh
def _type(cv,ls,x,y,step,col,z=46,al=.85):
    for i,q in enumerate(ls): text(cv,q,'newsreader-500',z,x,y+i*step,fill(col,al),'l')
@pic('2.5D','to look closely, to find, a detail, a secret, research, the truth behind something','a reading glass passes over a page and stops on a word',word=('runta',14),title=('',20),least=3.2)
def raadi(D,p):
    L=D.L; X,Y=D.loc(0,-60 if D.tall else 0); w,h=(1400,1700) if D.tall else (2100,1250); N=sheet(w,h,L.paper,x=X,y=Y,rot=-1.6+3*D.r.rand(),q=1.5,seed=33,age=.5,wave=3.); r=D.r; ink=L.ink; rows=13 if D.tall else 9; y0=330 if p.o['title'] else 210; st=(h-y0-110)/(rows-1); jr=int(rows*.52); f='young-serif-400'; z=fit(p.o['word'],f,104,310,0); ww=tw(p.o['word'],f,z); wx=w*.5-ww/2; B={}
    def g(cv):
        if p.o['title']: text(cv,p.o['title'],'playfair-display-700',fit(p.o['title'],'playfair-display-700',118,w-300),w/2,200,fill(ink,.92),'c'); cv.drawLine(w/2-190,246,w/2+190,246,stroke(ink,2.4,.6))
        for j in range(rows):
            y=y0+j*st; x=130.
            while x<w-150:
                L_=min(60+150*r.rand(),w-130-x)
                if not(j==jr and x<wx+ww+34 and x+L_>wx-34): cv.drawRRect(rr(x,y-15,L_,17,6),fill(ink,.30 if r.rand()<.85 else .5))
                x+=L_+24
        text(cv,p.o['word'],f,z,wx,y0+jr*st+z*.28,fill(cmix(L.b,'#000000',.15),.97),'l')
    N.draw(g,N.A); D.add(N); t1=max(p.t0+1.9,p.T('word',.5)); M=magnifier(620 if D.tall else 640,x=0,y=0,rot=38.,z=30.,col=L.metal); D.add(M); cx,cy=N.at(w*.5,y0+jr*st); a=math.radians(M.rot); c0=(M.h/2,M.h/2); ox=(c0[0]-M.w/2)*math.cos(a)-(c0[1]-M.h/2)*math.sin(a); oy=(c0[0]-M.w/2)*math.sin(a)+(c0[1]-M.h/2)*math.cos(a); way=smoothway([(cx+520,cy+900),(cx+280,cy-470),(cx-330,cy-240),(cx,cy)] if D.tall else [(cx+900,cy+620),(cx+640,cy-330),(cx-420,cy-200),(cx,cy)],80)
    def go(t): k=bez(.42,0,.30,1)(clamp((t-p.t0-.55)/max(.8,t1-p.t0-.45))); i=k*79; j=int(min(78,i)); q=way[j]*(1-(i-j))+way[j+1]*(i-j); M.x,M.y=q[0]-ox,q[1]-oy
    D.tick(go); D.over.append(lambda x,c,t:glass_(D.S,M,x,c,c0,M.h/2*.86,1.75)); und=Ink(N,[np.c_[np.linspace(wx-10,wx+ww+10,40),y0+jr*st+z*.50+5*np.sin(np.linspace(0,5,40))]],t1+.15,.35,w=9,col=L.a); Page(N,und); D.view(0,0,-150 if p.o['title'] and D.tall else -90,1300 if D.tall else 2000,1300 if D.tall else 1230,tilt=12); (p.end-t1>1.6) and D.view(t1-.35,20,(y0+jr*st-h/2)-60+(0 if D.tall else 40),900 if D.tall else 1450,700 if p.o['title'] and D.tall else 820,tilt=15); D.decor(*(((-800,1030),(820,-1120)) if D.tall else ((-1320,560),(1320,-560))))
@pic('2.5D','a direction, a goal, which way to take, a decision, leadership','a brass compass turns to a word on paper',word=('hadaf',12),others=([],(12,0,3)))
def jiheeye(D,p):
    L=D.L; X,Y=D.loc(0,-120 if D.tall else 0); t1=max(p.t0+1.5,p.T('word',.5)); C=compass(900,x=X,y=Y,col=L.metal); n=C.needle; D.add(C); W_=[p.o['word']]+list(p.o['others']); al=[-62,118,28,208] if D.tall else [-24,156,24,204]; R=(760,690) if D.tall else (1010,500); I=[]; ts_=[]
    for i,q in enumerate(W_): a=math.radians(al[i]); w_=max(420,min(660,200+58*len(q))); T=tag(w_,230,L.paper if i else cmix(L.paper,L.a,.0),x=X+R[0]*math.cos(a)*(.62 if D.tall else 1.),y=Y+R[1]*math.sin(a),rot=(D.r.rand()-.5)*10); D.add(T); A=D.write(T,q,150,152,124,min(t1-.25,p.t0+1.5) if i==0 else p.t0+.8+.35*i,w_-205,col=L.ink); Page(T,A); ts_.append((T,A))
    [D.pen(T,[A],away=((215,300,150),(900,380,330))) for T,A in ts_[:1]]; up0=n.up
    def turn(t): tg=math.degrees(math.atan2(ts_[0][0].y-Y,ts_[0][0].x-X)); k=t-t1; g=tg+(-250 if k<0 else 0); s_=1-math.exp(-max(0,k)*2.6)*math.cos(max(0,k)*7.5); n.x,n.y=X,Y; n.rot=(tg-235+14*math.sin(t*2.1)) if k<=0 else tg-235*(1-s_)*1.0
    n.up=turn; D.add(n); D.view(0,0,-120 if D.tall else 0,1230 if D.tall else 2350,1500 if D.tall else 1250,tilt=14); D.decor(*(((560,980),) if D.tall else ((-1300,-560),(1290,570))))
@pic('2.5D','two things against each other: right and wrong, this or that, cheap and dear, then and now','two sheets side by side, one gets a tick, the other a red cross',good=('Haa',12),bad=('Maya',12),goods=([],(16,0,3)),bads=([],(16,0,3)),marks=('yes',3),least=3.6)
def kala(D,p):
    L=D.L; w,h=(610,1180) if D.tall else (980,1120); S=[]; I=[]; mk=[]
    for i,(hd,its,col,dx) in enumerate(((p.o['good'],p.o['goods'],L.good,-1),(p.o['bad'],p.o['bads'],'#B02A1B',1))):
        x,y=D.loc(dx*(w/2+18),(-80 if D.tall else 10)+dx*22); N=sheet(w,h,L.paper,x=x,y=y,rot=dx*1.6,q=1.5,seed=50+i,age=.4,wave=2.6); t0=p.T('good' if i==0 else 'bad',.15+.38*i); z=fit(hd,'playfair-display-700',150,w-120)
        def g(cv,hd=hd,z=z,col=col,w=w): cv.drawRect(skia.Rect.MakeXYWH(0,0,w,26),fill(col)); text(cv,hd,'playfair-display-700',z,w/2,200,fill(L.ink,.95),'c'); cv.drawLine(w/2-120,250,w/2+120,250,stroke(col,4,.9))
        N.draw(g,N.A); D.add(N); J=[]; T=[p.find(q) for q in its]
        for j,q in enumerate(its): J.append(D.write(N,q,60,400+j*170,112,min(p.hi-.25,max(p.t0+1.1,(T[j]-.08) if T[j] else t0+.30+min(.45,(p.hi-t0)/4)*j)),w-110,wd=11.,d=min(.6,.2+.05*len(q))))
        mk_=[]
        if p.o['marks']!='no':
            b=(w/2,h-(210 if its else 420),150 if its else 260); mt=max(t0+.55,(J[-1].t0+J[-1].d) if J else 0)+.25; mk_=[Ink(N,_tick(b[0]-b[2]*.55,b[1]+b[2]*.15,b[2]*1.15) if i==0 else cross(b[0],b[1],b[2]*1.0,seed=3),min(mt,p.hi+.1),.24,w=26 if its else 36,col=col,nib=.75,wet=0,k=.92)]
        Page(N,*J,*mk_); S.append(N); I.append((N,J))
    D.view(0,0,-80 if D.tall else 10,1290 if D.tall else 2150,1290 if D.tall else 1230,tilt=11); D.decor(*(((-560,860),(580,880)) if D.tall else ((-1420,-560),(1420,560))))
@pic('2.5D','time that runs, an hour, early or late, to hurry, a moment','a large pocket watch whose hands run',word=('',16),time=('10:10',5))
def waqti(D,p):
    L=D.L; X,Y=D.loc(0,-170 if D.tall else 0); t1=p.t0+1.0; tw0=p.T('word',.4) if p.o['word'] else t1; m=re.match(r'(\d+)[:.](\d+)',p.o['time']); h_,mi=(int(m.group(1))%12,int(m.group(2))) if m else (10,10); W0=watch(1000,2.,x=X,y=Y,rot=8,col=L.metal); cr=crown(W0,L.metal); a=math.radians(8); R=W0.w/2+100; cr.x,cr.y=X+R*math.sin(a),Y-R*math.cos(a); ch=chain([(cr.x+20,cr.y-70),(cr.x+190,cr.y-190),(cr.x+430,cr.y-150),(cr.x+640,cr.y-40),(cr.x+900,cr.y-150),(cr.x+1300,cr.y-60)],col=L.metal); D.add(ch,cr,W0); hh,mh=watch_hand(245,12),watch_hand(358,9)
    for q,z in ((hh,24),(mh,28)): q.x,q.y,q.z=X,Y,z
    e=max(1.6,min(3.2,p.hi-t1)); 
    def turn(t): k=bez(.40,0,.25,1)(clamp((t-t1)/e)); M_=(h_*60+mi)-(1-k)*320+(t-t1-e)*.3*(t>t1+e); mh.rot=8-90+M_*6; hh.rot=8-90+M_*.5
    hh.up=turn; D.add(hh,mh)
    if p.o['word']: D.leaf(p.o['word'],230,*((X,Y+800) if D.tall else (X+1080,Y+60)),tw0,1020 if D.tall else 860)
    D.view(0,*((0,-120,1180,1500) if D.tall else (380 if p.o['word'] else 0,0,2300,1330)),tilt=14); D.decor(*(((-690,-960),) if D.tall else ((-1250,480),)))
# ================================================================ this video, social media: he is in the picture
@pic('2.5D','this video: watch it to the end, the time of the video (only with the speaker)','he on a phone, under it the bar of the video as a real thing')
def dhammee(D,p):
    S=D.S; F=D.F; du=F.dur; m='%d:%02d'%(int(du)//60,int(round(du))%60); Bar(S,lambda t:clamp(t/du),x=0,y=1190 if D.tall else 760,L=1010 if D.tall else 1500,done=du-.7,b=m); D.S.zoom=lambda t:smooth((t-p.t0-.3)/.8)*(1-smooth((t-p.end+.3)/.8)); S.near_=(1.10,.40); D.ys['dhammee']=1215. if D.tall else 905.
    if D.tall: c=Cam(0,505,.750,10,-1.5)
    else: c=Cam(0,205,.70,9,-1.)
    D.legs.append((D.leave,1.2,c)); D.first=False
HIM.add('dhammee'); PICS['dhammee']['him']=True
@pic('2.5D','social media, videos, trends, many people say the same, the feed; he among others','phones with videos lie around him, words run over all of them',words=(['cusub','trend'],(12,1,3)))
def taleefanno(D,p):
    L=D.L; S=D.S; r=D.r; T=p.Ts('words',.35,.8); O=[]; t0=p.t0+.45; ps=[(-1290,-260,-5,0),(1300,180,4,1),(-1240,1930,6,2),(60,2210,-3,3),(1330,2330,-7,4),(1360,-1990,5,5),(-1330,-2420,8,6),(-20,-2230,3,7),(-2560,-1330,-8,7),(-2500,860,5,1),(2570,-900,7,3),(2560,1270,-6,0)] if D.tall else [(-1720,-120,-4,1),(1720,90,5,0),(-900,1420,6,2),(300,1440,-4,3),(1500,1500,5,4),(-900,-1400,-5,5),(320,-1420,4,6),(1560,-1420,-6,7),(-2500,900,7,3),(2500,-800,-5,5)]; main=(cmix(L.b,'#000000',.2),cmix(L.b,'#FFFFFF',.12),L.metal,'#F6EFDF','#0B1012')
    for i,(x,y,a,n) in enumerate(ps): q=phone(1080,1920,q=.5); q.x,q.y,q.rot=x,y,a; q.sc=1. if D.tall else .62; q.k0=clip(n,main); q.t0=t0+.10*i+.05*r.rand(); q.last=None; q.pr=r.rand(); O.append(q); D.add(q)
    def tick(t):
        for i,q in enumerate(O):
            k=smooth((t-q.t0)/.45); st=(round(k,2),sum(t>=a+.03*i for a in T),int(t*5) if k>0 else 0)
            if st==q.last: continue
            q.last=st; a=cv2.convertScaleAbs(q.k0,alpha=k); a=np.ascontiguousarray(np.dstack([a,np.full(a.shape[:2],255,np.uint8)])); sf,cv=on(a)
            if k>0:
                for j,(tx,ta) in enumerate(zip(p.o['words'],T)):
                    if t>=ta+.03*i: z=fit(tx,'hanken-grotesk-700',74,420,-.02); yb=740+j*80; last=j==len(T)-1 and j>0; last and cv.drawRRect(rr(34,yb-z*.80,tw(tx,'hanken-grotesk-700',z,-.02)+40,z*1.08,18),fill('#A32A1C')); text(cv,tx,'hanken-grotesk-700',z,54 if last else 36,yb,fill('#FFFFFF'),'l',-.02)
                u=(q.pr+(t-t0)*.06)%1; cv.drawRRect(rr(34,938,472,7,3.5),fill('#FFFFFF',.35)); cv.drawRRect(rr(34,938,472*u,7,3.5),fill('#FFFFFF',.95))
            sf.flushAndSubmit(); q.show(a[...,:3])
    D.tick(tick); D.legs.append((D.leave,1.9,Cam(20,120,.37,9,4) if D.tall else Cam(0,60,.45,9,3))); D.legs.append((max(D.leave+2.,p.a+.45*(p.b-p.a)),max(1.8,p.end-p.a),Cam(-10,150,.33,8,-2.5) if D.tall else Cam(0,40,.40,8,-2.)))
    if F_faceless(D): 
        q=phone(1080,1920,q=.5); q.sc=1. if D.tall else .62; q.k0=clip(1,main); q.show(q.k0); D.add(q)
    D.ys['taleefanno']=1690. if D.tall else 1010.
def F_faceless(D): return D.F.faceless
HIM.add('taleefanno'); PICS['taleefanno'].update(him=True,alone=True)
@pic('2.5D','call to action: follow, like, comment, share, subscribe, write to me, link (with the speaker)','he on a phone, enamel buttons that are pressed on the word',buttons=(['FOLLOW'],(12,1,3)))
def raac(D,p):
    L=D.L; S=D.S; B_=p.o['buttons']; T=p.Ts('buttons',.35,.8); n=len(B_); cols=[L.bad,L.good,'#2E5E8C']
    for i,(q,t) in enumerate(zip(B_,T)):
        w_=min(980 if n==1 else 900 if D.tall else 760,300+88*len(q)); h=230; x,y=((0,1190+i*262) if n>1 else (0,1230)) if D.tall else ((i-(n-1)/2)*(w_+70),800); b=Thing(w_,h,1.7,x,y,(D.r.rand()-.5)*3,2.); b.solid(rrpath(2,2,w_-4,h-4,h/2),26,11,'bevel',col='#EFE6D6' if L.dark else '#FFFFFF',rough=.3,coat=.5); z=fit(q.upper(),'bricolage-grotesque-800',128,w_-150,.02); b.C1=b.C.copy(); c=Thing(w_,h,1.7,x,y,b.rot,2.); c.solid(rrpath(2,2,w_-4,h-4,h/2),26,11,'bevel',col=cols[i%3],rough=.28,coat=.55)
        for k_,(o,co) in enumerate(((b,cols[i%3]),(c,'#FFFFFF'))): o.solid(tpath(q.upper(),'bricolage-grotesque-800',z,w_/2,h/2+z*.355,'c',.02),30,3,'bevel',col=co,rough=.3,coat=.4); D.add(o)
        def f(t,b=b,c=c,t0=t): pr=math.sin(math.pi*clamp((t-t0)/.34)); b.on=t<t0+.17; c.on=not b.on; b.z=c.z=2-16*pr; b.sc=c.sc=1-.035*pr
        D.tick(f)
    if D.tall: c=Cam(0,440+90*n,.735-.035*n,10,-1.5)
    else: c=Cam(0,215,.70,9,-1.)
    D.S.zoom=lambda t:smooth((t-p.t0-.3)/.8)*(1-smooth((t-p.end+.3)/.8)); S.near_=(1.10,.40); D.legs.append((D.leave,1.2,c)); D.first=False; D.ys['raac']=1240.-60*n if D.tall else 905.
HIM.add('raac'); PICS['raac']['him']=True

@pic('2.5D','goods and products: what is sold, sent, brought, ordered, packed; trade, delivery, what is inside','boxes with a word on each slide onto the table one after another',least=2.8,items=(['badeeco','amaah','macmiil'],(12,1,3)))
def badeeco(D,p):
    L=D.L; T=p.Ts('items',.06,.60); V=p.o['items']; n=len(V); w,h=(840,500) if D.tall else (800,520); at=({1:[(0,-60)],2:[(-70,-340),(80,280)],3:[(-80,-620),(90,-30),(-50,560)]} if D.tall else {1:[(0,0)],2:[(-470,-20),(470,40)],3:[(-900,-10),(0,40),(900,-30)]})[n]; cs=(L.kraft,cmix(L.kraft,'#8A5A34',.35),cmix(L.kraft,'#F2D9B4',.35))
    for i,(tx,(u,v)) in enumerate(zip(V,at)):
        X,Y=D.loc(u,v); b=parcel(w,h,150,col=cs[i],tape='#E9D3A8',x=X,y=Y,rot=(-3.5,2.5,-2.)[i],seed=8+i); tx=tx.upper(); z=fit(tx,'sofia-sans-condensed-900',190,w-150,.03); ink=fill('#2A1A10',.84); m=b.mask(rrpath(6,6,w-12,h-12,8))
        def art(cv,tx=tx,z=z): cv.drawPath(tpath(tx,'sofia-sans-condensed-900',z,w/2,h*.36+z*.10,'c',.03),ink) if 0 else None; cv.drawPath(tpath(tx,'sofia-sans-condensed-900',z,w/2,h*.40,'c',.03),ink); [cv.drawPath(q,stroke('#2A1A10',7,.70)) for q in (poly([(w*.10,h*.88),(w*.10,h*.68)]),poly([(w*.075,h*.735),(w*.10,h*.68),(w*.125,h*.735)]),poly([(w*.155,h*.88),(w*.155,h*.68)]),poly([(w*.13,h*.735),(w*.155,h*.68),(w*.18,h*.735)]))]; cv.drawRRect(rr(w*.70,h*.68,w*.22,h*.19,8),stroke('#2A1A10',5,.62)); [cv.drawRect(skia.Rect.MakeXYWH(w*.72+q*9.2,h*.71,(3,5,2,6)[q*7%4],h*.13),fill('#2A1A10',.72)) for q in range(16)]
        b.draw(art,m); D.add(b); sx=(1 if (i%2==0)==(D.r.rand()<2) else -1)*(1500 if D.tall else 0); sy=0 if D.tall else -1300
        def go(t,b=b,X=X,Y=Y,i=i,sx=sx,sy=sy,r0=b.rot): e=P(t,T[i]-.75,1.15,ENTER) if not(i==0 and T[0]-p.t0<1.4) else 1.; b.on=e>0; b.x,b.y,b.rot=X+sx*(1-e),Y+sy*(1-e),r0+(1-e)*7
        D.tick(go)
    ex=[abs(u)+w/2 for u,_ in at]; ey=[abs(v)+h/2 for _,v in at]; D.view(0,0,0,2*max(ex)+60,2*max(ey)+80,tilt=15); D.decor(*(((560,-860),(-560,930)) if D.tall else ((-1500,470),(1480,-470))))
