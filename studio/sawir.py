"""Ready drawn pictures (2D): night, neon, embers, dawn. Bodies with light on their edges, handwriting that shines, the real earth, mountains, a sea.
Made from the drawn films the owner of Fandhaal chose; the words, numbers, colours and the speaker are slots."""
from .plan import *
from .draw import Drawn,Sheet,glaze,shade_of
from .sand import people_
import functools,json
from .letters import word as big_,label as lab_
from .turns import soft
from . import tex
Q_=float(os.environ.get('E1_SIZE','1'))
class Tone: pass
TONES=('neon','habeen','dab','subax')
TONE_SAY=dict(neon='deep colour of the room with light in it, white handwriting that shines',habeen='a clear night, fine serif letters, gold',dab='embers and lamps in the dark, warm',subax='dawn, long light, dark figures against the sky')
def _tone(F,name,sd):
    from .goob import chroma_,_hue
    c=F.col; T=Tone(); T.n=name; r=np.random.RandomState(sd%(2**31)); h=c.h1; T.r=r; h_=_hue(c.second) if chroma_(c.second)>.045 else None      # the second colour of the footage, if it really has one
    warm_=h>312 or h<72; h=12. if h>312 else h      # plum and wine become a deep warm red, never violet
    if name=='neon': h=h if 170<h<=312 or (warm_ and not c.light) else 232.; T.bg=[hx(.60,.125,h),hx(.40,.110,h),hx(.215,.070,h),hx(.125,.045,h)]; T.glow=hx(.90,.075,h); T.ink='#FFFFFF'; T.acc=hx(.68,.18,h_) if h_ is not None and abs((h_-h+180)%360-180)>40 and not 300<h_ else hx(.66,.20,(h+140)%360 if 170<h<320 else 200.); T.body=hx(.13,.045,h); T.f=('familjen-grotesk-700','hanken-grotesk-700'); T.warm=hx(.93,.05,h); T.low=hx(.20,.07,h)
    elif name=='habeen': h=h if 200<h<300 else h_ if h_ is not None and 200<h_<300 else 258.; T.bg=[hx(.42,.090,h),hx(.27,.070,h),hx(.155,.048,h),hx(.085,.030,h)]; T.glow='#C9DAFF'; T.ink='#F7F2E6'; T.acc='#F0BE6A'; T.body='#050912'; T.f=('playfair-display-500-normal' if 0 else 'bodoni-moda-500','hanken-grotesk-700'); T.warm='#FFD9A0'; T.low=hx(.13,.05,h)
    elif name=='dab': h=h if warm_ and not c.light else 38.; k=.86 if h<18 else 1.; T.bg=[hx(.385,.120*k,h-2),hx(.235,.082*k,h-6),hx(.135,.045*k,h-8),hx(.070,.018,h-10)]; T.glow='#FFB565'; T.ink='#FFFFFF'; T.acc='#FFC27A'; T.body='#0B0504'; T.f=('unbounded-600','hanken-grotesk-700'); T.warm='#FFD9A8'; T.low='#1C0A06'
    else: h=40.; T.bg=[hx(.94,.065,85.),hx(.855,.105,66.),hx(.69,.125,38. if h>=18 else 30.),hx(.44,.095,h if h<40 else 18.)]; T.glow='#FFF1CF'; T.ink='#2C161B'; T.acc='#C93A3A'; T.body='#2B151A'; T.f=('gloock-400','hanken-grotesk-700'); T.warm='#FFE2B0'; T.low=hx(.40,.09,20.)
    T.h=h; T.dark=name!='subax'; return T
class Blad:
    """one drawn picture: the canvas, the tone, the times"""
    def __init__(s,F,p,k,mk=None):
        s.F,s.p,s.tall,s.mk=F,p,F.tall,mk; s.W,s.H=F.W,F.H; s.q=min(1.,Q_); nm=F.design.get('tone') or ''; nm=nm if nm in TONES else ('subax' if F.col.light else 'neon' if 170<F.col.h1<320 else 'dab'); s.T=_tone(F,nm,F.sd+5); s.r=np.random.RandomState((F.sd+61*k)%(2**31)); s._b={}; s.ys=None; s.f=p.R['fn'](s,p)
    def sheet(s):
        S=Sheet(int(round(s.W*s.q)),int(round(s.H*s.q)))
        for c in (S.cv,S.lt): c.scale(s.q,s.q)
        return S
    def bg(s,at=(.5,.42),r=1.05,ay=1.,stops=None,key=0,seed=7):
        if (key,at) not in s._b: s._b[(key,at)]=glaze(int(round(s.W*s.q)),int(round(s.H*s.q)),stops or [(0.,s.T.bg[0]),(.34,s.T.bg[1]),(.72,s.T.bg[2]),(1.,s.T.bg[3])],at,r,seed,ay)
        return s._b[(key,at)]
    def out(s,S,bg,glow=.55,wide=.55,gain=1.25):
        im=S.done(bg,glow,wide,gain); return im if s.q==1. else cv2.resize(im,(s.W,s.H),interpolation=cv2.INTER_CUBIC)
    # letters
    def big(s,S,txt,x,y,size,t,t0,maxw,align='c',col=None,shade=None): z=fit(txt,s.T.f[0],size,maxw,-.005); big_(S.cv,txt,s.T.f[0],z,x,y,t,t0,col or s.T.ink,align,shade=(.5 if s.T.dark else 0.) if shade is None else shade); return z
    def lab(s,S,txt,x,y,t,t0,size=34,align='c',col=None,maxw=900): z=size*min(1.,maxw/max(1.,tw(txt.upper(),s.T.f[1],size,.24))); lab_(S.cv,txt,x,y,t,t0,col or (s.T.acc if s.T.dark else s.T.body),z,s.T.f[1],align)
    def script(s,S,txt,x,y,size,t,t0,d,maxw,align='c',w=None,col=None):
        """handwriting that is written and shines"""
        St,wd=hand(txt,size); k=min(1.,maxw/max(1.,wd)); size*=k; St=[q*k for q in St]; wd*=k; x0=x-(wd/2 if align=='c' else wd if align=='r' else 0); u=clamp((t-t0)/d)
        if u<=0: return wd
        L=[max(1e-3,float(np.hypot(*np.diff(q,axis=0).T).sum())) for q in St]; tot=sum(L); go=tot*SOFT(u); P_=skia.Path()
        for q,l in zip(St,L):
            if go<=0: break
            n=len(q) if go>=l else max(2,int(len(q)*go/l)); P_.addPoly([skia.Point(float(a+x0),float(b+y)) for a,b in q[:n]],False); go-=l
        w=w or max(5.,size*.052)
        if s.T.dark: S.lt.drawPath(P_,stroke(col or s.T.glow,w*.62)); S.cv.drawPath(P_,stroke('#FFFFFF',w,.96))
        else: S.cv.drawPath(P_,stroke(col or s.T.body,w))
        return wd
    # bodies
    def rim(s,cv,path,col,al,dx=-5.,dy=-7.,bl=2.2):
        """light on the edges of a body: the body moved a little is taken away from itself"""
        if al<=0: return
        m=skia.Matrix(); m.setTranslate(-dx,-dy); q=skia.Path(path); q.transform(m); d=skia.Op(path,q,skia.PathOp.kDifference_PathOp); cv.save(); cv.clipPath(path,True); cv.drawPath(d,fill(col,al,MaskFilter=bmask(bl))); cv.restore()
    def man(s,S,name,x,y,h,lit=1.,flip_=False,body=None,rimcol=None,side=1,haze=0.,hz=None):
        p=xform(shade_of(name,h,flip_),1,1,x,y); T=s.T; b=body or T.body; top=cmix(b,hz or T.bg[1],haze); S.cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((0,y-h),(0,y),[top,cmix(top,'#000000',.25) if T.dark else top]))); k=h/420.; s.rim(S.cv,p,rimcol or T.warm,lit*.85,-6*k*side,-8*k,max(1.,3.4*k)); s.rim(S.cv,p,'#FFFFFF',lit*.55,-2.4*k*side,-3.2*k,max(.7,1.1*k)); return p
    def ridge(s,seed,base,amp,peaks=(),n=260,rough=1.):
        """a chain of mountains: y over the breadth; peaks=[(x 0..1, height, breadth)]"""
        r=np.random.RandomState(seed); x=np.linspace(0,1,n); y=np.zeros(n)
        for f,a in ((2.1,.34),(4.7,.20),(9.3,.11),(19.,.060),(41.,.032),(83.,.018)): y+=a*rough*np.interp(x*f+r.rand()*9,np.arange(200),r.rand(200)*2-1)
        y=y*amp
        for px,ph,pb in peaks: d=np.abs(x-px)/pb; y=np.maximum(y,0*y)+ph*np.maximum(0,1-d)**1.15*(1+.10*np.sin(x*90+seed)*np.minimum(1,d*3))
        return np.c_[x*s.W,base-y]
def _fillpoly(q,bottom): p=skia.Path(); p.addPoly([skia.Point(float(a),float(b)) for a,b in q]+[skia.Point(float(q[-1][0]),bottom),skia.Point(float(q[0][0]),bottom)],True); return p
def place(F,R,k):
    p=R[0]
    def mk(): mk.d=Blad(F,p,k,mk); return Drawn(F,mk.d.f)
    y0=1690. if F.tall else 1000.; mk.live=bool(p.R.get('him')); mk.him=False; mk.back=1.05 if mk.live else .55; mk.y=lambda t:(getattr(mk,'d',None) and mk.d.ys) or y0; return mk
def _stars(B,S,t,n=150,hmax=.62,seed=4,a=1.):
    r=np.random.RandomState(seed)
    for i in range(n): x,y,z,f=r.rand()*B.W,r.rand()*B.H*hmax,.8+1.9*r.rand()**3,r.rand(); S.lt.drawCircle(x,y,z,fill('#FFFFFF',a*(.35+.5*f)*(.8+.2*math.sin(t*(1+2*f)+i))*(1-.75*(y/(B.H*hmax))**2)))
# ================================================================ the pictures
@pic('2D','stages one after another: steps, how life or learning goes up, from beginner to master, three or four things that follow each other','steps that hang in the dark; lamp after lamp goes on, on each stands somebody a little taller',least=3.6,steps=(['bilow','barasho','khibrad','guul'],(12,3,4)),word=('',14))
def jaranjaro(B,p):
    T=p.Ts('steps',.10,.80); n=len(T); W,H,C=B.W,B.H,B.T; KN=['s0','s1','s2','s3'][:n] if n>2 else ['s1','s3'][:n]; hs=(105,170,232,262)[:n] if n>2 else (180,262)[:n]
    if B.tall: X=[W*(.20+.60*i/(n-1)) for i in range(n)]; Y=[H*(.735-.36*i/(n-1)) for i in range(n)]; sw=250
    else: X=[W*(.15+.62*i/(n-1)) for i in range(n)]; Y=[H*(.80-.34*i/(n-1)) for i in range(n)]; sw=300
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; pan=(t-p.t0)*5.; cv.save(); lt.save(); cv.translate(-pan*.4,pan); lt.translate(-pan*.4,pan)
        for i in range(n):
            x,y,h=X[i],Y[i],hs[i]*(1.16 if B.tall else 1.); on_=P(t,min(T[i]-.55,p.t0+.35+.22*i),1.1,ENTER); li=P(t,T[i],.7,SOFT)*(.965+.035*math.sin(t*5+i*2)); y=y+60*(1-on_)
            if on_<=0: continue
            d=34; g=[(x-sw/2,y),(x+sw/2,y),(x+sw/2-26,y-d),(x-sw/2+34,y-d)]; ly=y-d/2-h-150; lx=x+8
            cv.drawLine(lx,ly-40,lx,ly-900,stroke(cmix(C.bg[2],C.warm,.35*li),2.6,.8*on_)); cv.drawPath(poly([(lx-34,ly+20),(lx+34,ly+20),(x+sw*.46,y-d*.4),(x-sw*.46,y-d*.4)],True),skia.Paint(AntiAlias=True,Shader=lin((0,ly),(0,y),[(C.warm,.44*li),(C.glow,.16*li),(C.glow,.06*li)],[0,.55,1]),MaskFilter=bmask(12)))
            cv.drawPath(poly(g,True),skia.Paint(AntiAlias=True,Shader=rad((x,y-d/2),sw*.62,[cmix(C.bg[1],C.warm,.80*li),cmix(C.bg[2],C.bg[0],.55*li)]))); cv.drawPath(poly([(x-sw/2,y),(x+sw/2,y),(x+sw/2,y+26),(x-sw/2,y+26)],True),skia.Paint(AntiAlias=True,Shader=lin((0,y),(0,y+26),[cmix(C.bg[2],C.bg[0],.9*li),cmix(C.bg[3],C.bg[2],.6)]))); cv.drawLine(x-sw/2,y,x+sw/2,y,stroke(cmix(C.bg[1],C.warm,li),3.,on_))
            B.man(S,KN[i],x-6,y-d*.45,h,lit=li,rimcol=C.warm)
            sh=poly([(lx-62,ly+26),(lx-44,ly-14),(lx-14,ly-36),(lx+14,ly-36),(lx+44,ly-14),(lx+62,ly+26)],True); cv.drawPath(sh,skia.Paint(AntiAlias=True,Shader=lin((0,ly-36),(0,ly+26),[cmix(C.bg[2],'#FFF4DC',li),cmix(C.bg[3],C.warm,li)]))); lt.drawOval(skia.Rect.MakeLTRB(lx-50,ly+16,lx+50,ly+36),fill(C.warm,.9*li)); B.lab(S,p.o['steps'][i],x,y+74,t,T[i]-.05,36 if B.tall else 34,'c',C.ink,sw+30)
        cv.restore(); lt.restore()
        if p.o['word']: B.big(S,p.o['word'],W*.075 if B.tall else W*.06,H*(.155 if B.tall else .20),150,t,p.t0+.8,W*(.62 if B.tall else .5),'l')
        return B.out(S,B.bg((.62,.40),1.15 if B.tall else .85),.45,.55)
    return paint
@pic('2D','goals, great plans, ambition, something hard that is climbed, the top','mountains in the haze; a flag goes up on one summit after another, the sun rises behind the highest',least=3.2,peaks=(['qorshe','hadaf','yool'],(14,1,3)),word=('',14))
def buuro(B,p):
    W,H,C=B.W,B.H,B.T; T=p.Ts('peaks',.12,.72); n=len(T); tall=B.tall; base=H*(.845 if tall else .93); hh=H*(.455 if tall else .60); PX={1:[.56],2:[.29,.68],3:[.19,.47,.765]}[n]; PH={1:[1.],2:[.60,1.],3:[.47,.70,1.]}[n]; HW={1:[.62],2:[.40,.52],3:[.30,.38,.48]}[n] if tall else {1:[.34],2:[.25,.30],3:[.20,.23,.27]}[n]; last=T[-1]; sun=(min(.90,PX[-1]+(.20 if n<3 else .125) if tall else PX[-1]+.105)*W,base-hh*.90)
    def side(r,x0,y0,hw,sg,m=15):
        s_=np.linspace(0,1,m); x=x0+sg*hw*(s_**.88+np.r_[0,(r.rand(m-1)-.5)*.055]); y=y0+(base+60-y0)*(s_+np.r_[0,(r.rand(m-1)-.5)*.030]); return np.c_[x,y]
    M=[]
    for i,(x,h,w_) in enumerate(zip(PX,PH,HW)):
        r=np.random.RandomState(70+i*7+B.F.sd%50); x0,y0,hw=x*W,base-hh*h,w_*W; L,R_=side(r,x0,y0,hw,-1),side(r,x0,y0,hw,1); m=15; s_=np.linspace(0,1,m); zz=np.cumsum((r.rand(m)-.5)*.11); K=np.c_[x0+hw*(zz*np.linspace(.4,1,m)+.05*s_),y0+(base+60-y0)*s_]; K[0]=(x0,y0); sp=[]
        for sg,E in ((-1,L),(1,R_)):
            for q in range(6): a=1+int(r.rand()*7); b=min(m-1,a+2+int(r.rand()*4)); f=.35+.55*r.rand(); e=K[b]+(E[min(m-1,b+1)]-K[b])*f; sp.append((sg,[tuple(K[a]),tuple(K[a]+(E[a]-K[a])*f*.8),tuple(e),tuple(K[b])],r.rand()))
        M.append((x0,y0,L,R_,K,sp))
    far=[B.ridge(11+7*k,base-hh*(.42-.17*k),H*.085,rough=.9)*[1.4,1]-[W*.2,0] for k in range(2)]; near=B.ridge(47,base+H*.02,H*.040)*[1.4,1]-[W*.2,0]; lit=cmixs(C.warm,C.bg[0],.42) if C.dark else '#F6C9A0'; dk=cmixs(C.body,C.bg[2],.55) if C.dark else '#74404A'
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0; up=P(t,p.t0+.3,5.,SOFT); C.dark and _stars(B,S,t,120,.45); sx,sy=sun[0]+u*2,sun[1]+150-150*up; R=W*(.38 if tall else .20); cv.drawCircle(sx,sy,R,skia.Paint(Shader=rad((sx,sy),R,[(C.glow,.80),(C.glow,.26),(C.glow,0.)],[0,.42,1]))); lt.drawCircle(sx,sy,R*.24,fill(C.glow,.85)); cv.drawCircle(sx,sy,R*.24,fill('#FFFFFF' if not C.dark else cmixs(C.glow,'#FFFFFF',.5)))
        for q,a,px in ((far[0],.62,.25),(far[1],.38,.45)): cv.save(); cv.translate(-u*4*px,u*2*px); y0=float(q[:,1].min()); cv.drawPath(_fillpoly(q,H+40),skia.Paint(AntiAlias=True,Shader=lin((0,y0),(0,base),[cmix(cmixs(C.bg[2],C.bg[3],.4),C.bg[0],a),cmix(C.bg[1],C.bg[0],.35)]))); cv.restore()
        for i,(x0,y0,L,R_,K,sp) in enumerate(M):
            cv.save(); lt.save()
            for c in (cv,lt): c.translate(-u*3.4*(.6+.2*i),u*1.8)
            sg=-1 if sx<x0-5 else 1; A=lin((0,y0),(0,base),[lit,cmixs(C.bg[1],C.bg[0],.35),cmixs(C.bg[2],C.bg[1],.4)],[0,.42,1]); Bk=lin((0,y0),(0,base),[cmixs(dk,C.bg[1],.25),dk,cmixs(C.bg[2],C.bg[1],.25)],[0,.5,1]); fl=skia.Path(); fl.addPoly([skia.Point(*map(float,q)) for q in np.vstack([L[::-1],R_[1:]])]+[skia.Point(float(R_[-1][0]),H+40),skia.Point(float(L[-1][0]),H+40)],True); cv.drawPath(fl,skia.Paint(AntiAlias=True,Shader=Bk)); E=L if sg<0 else R_; g=poly([tuple(q) for q in np.vstack([K,E[::-1]])],True); cv.drawPath(g,skia.Paint(AntiAlias=True,Shader=A)); cv.save(); cv.clipPath(fl,True)
            for s1,q,v in sp: on_=s1==sg; cv.drawPath(poly(q,True),fill(dk if on_ else cmixs(C.bg[1],C.bg[0],.5),(.16+.26*v) if on_ else .10+.16*v))
            cv.restore(); B.rim(cv,fl,C.warm,.85,sg*5,-7,3.); fk=P(t,T[i],.8,ENTER); m=100 if tall else 84; ink=C.ink if C.dark else C.body
            if fk>0: cv.drawLine(x0,y0+5,x0,y0-m*fk,stroke(ink,5.)); w_=66*P(t,T[i]+.25,.7,ENTER); a=np.linspace(0,1,14); pt=[(x0+3+w_*v,y0-m+4+5*math.sin(v*5-t*4)*v) for v in a]+[(x0+3+w_*v,y0-m+42+5*math.sin(v*5-t*4)*v) for v in a[::-1]]; w_>3 and cv.drawPath(poly(pt,True),fill(C.acc if C.n!='neon' else '#FFFFFF'))
            cv.restore(); lt.restore(); y1=base-hh*(.20-.09*i); cv.drawRect(skia.Rect.MakeLTRB(0,y1-H*.12,W,H),skia.Paint(Shader=lin((0,y1-H*.12),(0,y1+H*.10),[(cmixs(C.bg[1],C.bg[0],.35),0.),(cmixs(C.bg[1],C.bg[0],.30),.50),(cmixs(C.bg[2],C.bg[1],.5),.0)],[0,.55,1]))); z=fit(p.o['peaks'][i],C.f[0],62 if tall else 54,W*(.40 if n<3 else .33)); wd=tw(p.o['peaks'][i],C.f[0],z); big_(cv,p.o['peaks'][i],C.f[0],z,clamp(x0,wd/2+46,W-wd/2-46),y0-m-34+u*1.8,t,T[i]+.15,ink,'c',shade=.55 if C.dark else 0.)
        cv.save(); cv.translate(-u*7,u*3); q=near; g=_fillpoly(q,H+40); cv.drawPath(g,skia.Paint(AntiAlias=True,Shader=lin((0,base),(0,H),[cmixs(C.body,C.bg[2],.35),C.body]))); B.rim(cv,g,C.warm,.30,0,-5,3.); cv.restore()
        if p.o['word']: B.big(S,p.o['word'],W*.07,H*(.150 if tall else .19),150,t,p.t0+.8,W*(.74 if tall else .44),'l')
        return B.out(S,B.bg((sun[0]/W,sun[1]/H),1.1 if tall else .8),.35,.5)
    return paint
@pic('2D','a date, a night, a year, a big number, a place by the sea, a journey over water; the beginning of a story','sea and horizon, a large number or word in the sky; ship: doon (a dhow), markab (a cargo ship), rakaab (an old liner), or maya (only the sea)',number=('14',10),kicker=('',18),line=('',22),ship=('doon',7))
def badda(B,p):
    W,H,C=B.W,B.H,B.T; hz=H*(.60 if B.tall else .66); t1=min(p.T('number',.25),p.t0+1.6); r=np.random.RandomState(6); G=[(r.rand(),r.rand()**1.6,r.rand(),r.rand()) for _ in range(260)]; mx=W*(.5 if B.tall else .62); d=-1 if B.r.rand()<.5 else 1
    hull_=lambda s:(lambda q:(q.moveTo(-150*s,-46*s),q.cubicTo(-90*s,-10*s,70*s,-6*s,176*s,-74*s),q.cubicTo(150*s,-20*s,120*s,12*s,84*s,14*s),q.lineTo(-104*s,14*s),q.cubicTo(-132*s,4*s,-146*s,-20*s,-150*s,-46*s),q.close(),q)[-1])(skia.Path()); sail_=lambda s:(lambda q:(q.moveTo(-20*s,-330*s),q.cubicTo(70*s,-250*s,120*s,-150*s,136*s,-74*s),q.cubicTo(60*s,-60*s,-40*s,-58*s,-112*s,-66*s),q.cubicTo(-70*s,-150*s,-40*s,-240*s,-20*s,-330*s),q.close(),q)[-1])(skia.Path())
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0; C.dark and _stars(B,S,t,190,hz/H*.95); cv.drawRect(skia.Rect.MakeLTRB(0,hz-260,W,hz),skia.Paint(Shader=lin((0,hz-260),(0,hz),[(C.glow,0.),(C.glow,.34)]))); lt.drawRect(skia.Rect.MakeLTRB(0,hz-2,W,hz+1),fill(C.glow,.55)); cv.drawRect(skia.Rect.MakeLTRB(0,hz,W,H),skia.Paint(Shader=lin((0,hz),(0,H),[cmix(C.bg[1],C.bg[0],.55),cmix(C.bg[2],C.bg[1],.3),C.bg[3] if C.dark else C.bg[2]],[0,.35,1])))
        for a,b,c,e in G:      # light on the water
            y=hz+6+(H-hz)*b; k=(y-hz)/(H-hz); x=mx+(a-.5)*W*(.16+1.1*k)+10*math.sin(t*.7+e*9); w_=(10+90*k)*(.5+c); lt.drawRRect(rr(x-w_/2,y,w_,1.6+3.4*k,2),fill(C.glow,(.55-.35*k)*max(0.,math.sin(t*(1.1+c)+e*20))))
        kind=norm(p.o['ship'])
        if kind in('markab','rakaab'): _ship(B,S,kind,W*(.52 if B.tall else .34)-d*(60-u*9),hz+(40 if B.tall else 34)+1.5*math.sin(t*.9),(840 if B.tall else 760),d,t)
        elif kind!='maya':
            s=1.05 if B.tall else .92; x=W*(.5 if B.tall else .30)-d*(150-u*26); y=hz+(78 if B.tall else 62)+3*math.sin(t*1.1); cv.save(); cv.translate(x,y); cv.rotate(1.6*math.sin(t*.9)); cv.scale(d,1); cv.save(); cv.scale(1,-.42); cv.translate(0,-26); cv.drawPath(hull_(s),fill(C.body,.55,MaskFilter=bmask(6))); cv.drawPath(sail_(s),fill(C.body,.30,MaskFilter=bmask(9))); cv.restore(); cv.drawLine(-20*s,-20*s,-6*s,-338*s,stroke(C.body,7*s)); sp=sail_(s); cv.drawPath(sp,skia.Paint(AntiAlias=True,Shader=lin((0,-330*s),(0,-60*s),[cmix(C.body,C.bg[0],.55),cmix(C.body,C.bg[1],.35)]))); B.rim(cv,sp,C.warm,.8,7,-5,4.); hp=hull_(s); cv.drawPath(hp,fill(C.body)); B.rim(cv,hp,C.warm,.7,0,-6,3.); cv.restore(); lx,ly=x-d*128*s,y-92*s; cv.drawLine(lx,ly,lx,ly+44*s,stroke(C.body,3.)); lt.drawCircle(lx,ly,4.5,fill('#FFD9A0')); cv.drawCircle(lx,ly,4.5,fill('#FFF1DA')); lt.drawCircle(lx,ly,34,skia.Paint(Shader=rad((lx,ly),34,[('#FFB45A',.55),('#FFB45A',0.)]))); [lt.drawRRect(rr(lx-16-j*3,y+34+j*22,32+j*6,3.4,2),fill('#FFB45A',.42*max(0,math.sin(t*2.2+j)))) for j in range(5)]
        yb=H*(.36 if B.tall else .42); nb=str(p.o['number']).strip(); z=B.big(S,nb,W/2,yb,430 if B.tall and len(nb)<4 else 260 if B.tall else 300,t,t1,W*.86) if nb else 200.; p.o['kicker'] and B.lab(S,p.o['kicker'],W/2,yb-capheight(C.f[0],z)-52,t,p.t0+.8,40,'c',None,W*.8); p.o['line'] and B.script(S,p.o['line'],W/2,yb+130,120,t,min(p.T('line',.6),p.end-1.5),1.1,W*.8)
        return B.out(S,B.bg((.5,hz/H),1.0 if B.tall else .7,1.25),.35,.45)
    return paint
@pic('2D','many people, society, the crowd, everybody talks, one among many, followers, a nation','a crowd against the light, row behind row; one stands out',least=2.6,word=('dadka',14),line=('',22),one=('yes',3))
def dadweyne(B,p):
    W,H,C=B.W,B.H,B.T; t1=p.T('word',.25); r=np.random.RandomState(12); K=['m0','w0','m2','w1','m3','k1','w2','m4','w3','m0','k2']; rows=[]; fy=H*(.70 if B.tall else .86); hs=((250,-90,.62),(330,-30,.36),(430,60,.14)) if B.tall else ((230,-90,.62),(300,-40,.36),(400,40,.14))
    for j,(h,dy,hz) in enumerate(hs):
        n=int(W/(h*.34))+2; rows.append([(K[(i*3+j*5+r.randint(3))%len(K)],(i+.5+(r.rand()-.5)*.35)*W/n,fy+dy+r.randn()*7,h*(.90+.16*r.rand()),r.rand()<.5,hz) for i in range(n)])
    cx=W*.5; hh=(470 if B.tall else 430); me='m2' if B.r.rand()<.5 else 'w0'
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0; g=P(t,p.t0+.2,1.6,SOFT); cv.drawCircle(cx,fy-hh*.62,W*(.62 if B.tall else .36),skia.Paint(Shader=rad((cx,fy-hh*.62),W*(.62 if B.tall else .36),[(C.glow,.85*g),(C.glow,.30*g),(C.glow,0.)],[0,.42,1])))
        for j,R in enumerate(rows):
            sl=(-1,1,-1)[j]*u*(5+4*j); e=P(t,p.t0+.15+.22*j,1.1,ENTER)
            for nm,x,y,h,fl,hz in R:
                if j==2 and abs(x-cx)<hh*.30 and p.o['one']!='no': continue
                q=xform(shade_of(nm,h,fl),1,1,x+sl,y+70*(1-e)+2*math.sin(t*1.2+x)); cv.drawPath(q,fill(cmix(C.body,C.bg[0],hz),e)); B.rim(cv,q,C.glow,(.55-.12*j)*e,(5 if x>cx else -5),-6,2.6)
            cv.drawRect(skia.Rect.MakeLTRB(0,fy-150,W,H),skia.Paint(Shader=lin((0,fy-170),(0,fy+120),[(C.bg[1],0.),(cmix(C.bg[1],C.bg[2],.4),(.42,.30,.0)[j])])))
        cv.drawRect(skia.Rect.MakeLTRB(0,fy+40,W,H),skia.Paint(Shader=lin((0,fy+40),(0,fy+190),[(C.body,0.),(C.body,1.)])))
        if p.o['one']!='no': o=P(t,t1-.2,1.1,SOFT); y=fy+100; q=xform(shade_of(me,hh),1,1,cx,y); hc=cmixs(C.warm,'#FFFFFF',.35) if C.dark else C.acc; cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((0,y-hh),(0,y),[cmix(C.body,hc,o),cmix(C.body,hc,.62*o)]))); lt.drawPath(q,fill(hc,.50*o,MaskFilter=bmask(10))); cv.drawPath(poly([(cx-46,-20),(cx+46,-20),(cx+hh*.52,y),(cx-hh*.52,y)],True),skia.Paint(AntiAlias=True,Shader=lin((0,0),(0,y),[(hc,.03*o),(hc,.20*o)]),MaskFilter=bmask(26))); cv.drawRect(skia.Rect.MakeLTRB(0,y-70,W,H),skia.Paint(Shader=lin((0,y-70),(0,y+20),[(C.body,0.),(C.body,.96)])))
        ink=C.ink; yb=H*(.175 if B.tall else .20); B.big(S,p.o['word'],W/2,yb,190 if B.tall else 170,t,t1,W*.86); p.o['line'] and B.lab(S,p.o['line'],W/2,yb+74,t,p.T('line',.6),36,'c',ink,W*.8); return B.out(S,B.bg((.5,(fy-hh*.6)/H),1.05 if B.tall else .72),.35,.5)
    return paint
@pic('2D','many things, ideas, everything that was planned, success that spreads, a beginning full of hope, energy','out of one point rises a fountain of light',word=('fikrado',14),line=('',20))
def ilays(B,p):
    W,H,C=B.W,B.H,B.T; r=np.random.RandomState(9); cx,cy=W*(.5 if B.tall else .66),H*(.80 if B.tall else .90); top=H*(.34 if B.tall else .22); t1=p.T('word',.2); L=[]
    for i in range(92): a=(r.rand()-.5)*2; e=np.array([cx+a*W*(.40 if B.tall else .24)*(.45+.55*r.rand()),top+(cy-top)*(.02+.50*r.rand()**1.3+.16*abs(a))]); u=np.linspace(0,1,40)[:,None]; c1=np.array([cx+a*14,cy-(cy-e[1])*.62]); c2=np.array([cx+(e[0]-cx)*.62,e[1]-10-40*r.rand()]); L.append(((1-u)**3*np.array([cx,cy])+3*(1-u)**2*u*c1+3*(1-u)*u*u*c2+u**3*e,r.rand(),3.5+9*r.rand()**2))
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; g=P(t,p.t0+.2,1.2,SOFT); lt.save(); lt.translate(cx,cy); lt.scale(1,.26); lt.drawCircle(0,0,230,skia.Paint(Shader=rad((0,0),230,[(C.glow,.75*g),(C.glow,.16*g),(C.glow,0.)],[0,.4,1]))); lt.restore()
        for q,a,z in L:
            k=P(t,max(p.t0+.45,t1-.9)+a*.9,1.5,EASE_)
            if k<=0: continue
            n=max(2,int(40*k)); lt.drawPath(poly([tuple(v) for v in q[:n]]),stroke(C.glow if C.dark else C.acc,1.6,.42)); x,y=q[n-1]; f=.75+.25*math.sin(t*(2+3*a)+a*30); (lt if C.dark else cv).drawCircle(float(x),float(y),z*k,fill(C.warm if C.dark else C.acc,f)); lt.drawCircle(float(x),float(y),z*2.4*k,fill(C.glow,.16*f))
        if B.tall: z=B.big(S,p.o['word'],W/2,H*.185,190,t,t1,W*.86); p.o['line'] and B.lab(S,p.o['line'],W/2,H*.185+76,t,p.T('line',.6),36,'c',C.ink,W*.8)
        else: B.big(S,p.o['word'],W*.06,H*.46,190,t,t1,W*.40,'l'); p.o['line'] and B.lab(S,p.o['line'],W*.062,H*.46+76,t,p.T('line',.6),36,'l',C.ink,W*.4)
        return B.out(S,B.bg((cx/W,cy/H),1.15),.55,.7)
    return paint
GO=bez(.45,.0,.25,1.); DRIFT=bez(.35,.1,.45,1.); LIN=lambda x:min(1.,max(0.,x))
EASE_=bez(.25,.6,.3,1.)
@pic('2D','two sides: good and bad, light and dark, peace and trouble, before and after, the one kind of people and the other','the picture is parted by a line of light: morning on one side, storm on the other; somebody stands between them',least=3.0,good=('wanaag',12),bad=('xumaan',12))
def labada(B,p):
    W,H,C=B.W,B.H,B.T; tg,tb=p.T('good',.20),p.T('bad',.55); cx=W/2; hz=H*(.63 if B.tall else .74); q=min(1.,B.q); w,h=int(round(W*q)),int(round(H*q)); y,x=np.mgrid[0:h,0:w].astype(np.float32); l=glaze(w,h,[(0.,'#FFF4D8'),(.18,'#FFD9A0'),(.55,'#F2A47C'),(1.,'#A8637E')],(.24,hz/H-.03),.75 if B.tall else .42,3); n=cv2.resize(tex.fb(512,sc=3,oc=6,seed=21,ax=.6,ay=1.7),(w,h),interpolation=cv2.INTER_CUBIC)[...,None]; d=glaze(w,h,[(0.,cmix(C.bg[1],'#3B4A60',.5) if C.dark else '#4A5870'),(.6,'#1B2434'),(1.,'#0A0E18')],(.80,.30),.9,5)*(.55+.95*n); wt=lambda a,c0,c1:None
    for a,c0,c1 in ((l,'#C98A6E','#6E4058'),(d,'#141C2A','#05080E')): k=np.clip((y-hz*q)/(h-hz*q),0,1)[...,None]; m=(y>hz*q)[...,None]; a[:]=np.where(m,(bgr(c0)*(1-k)+bgr(c1)*k)*(.94+.12*n),a)
    r=np.random.RandomState(4); G=[(r.rand(),r.rand()**1.5,r.rand(),r.rand()) for _ in range(120)]; bolt=[]; bx,by=W*.80,H*(.10 if B.tall else .04)
    while by<hz-20: bolt.append((bx,by)); by+=26+40*r.rand(); bx+=(r.rand()-.52)*62
    who='w0' if B.r.rand()<.5 else 'm2'; hh=500 if B.tall else 480
    def paint(t):
        e=P(t,p.t0+.3,1.3,SOFT); sx=int(round(w*(.5+.06*math.sin((t-p.t0)*.35)*0))); bg=np.concatenate([l[:,:sx],d[:,sx:]],1).copy(); a=P(t,tb-.35,.9,SOFT); f=max(0.,1-abs((t-tb-.12)/.16))+.6*max(0.,1-abs((t-tb-.42)/.12)); bg[:,sx:]=bg[:,sx:]*(.42+.58*a)*(1+1.2*f); b=P(t,tg-.35,.9,SOFT); bg[:,:sx]*=(.62+.38*b); S=B.sheet(); cv,lt=S.cv,S.lt; sy=hz-W*(.10 if B.tall else .055)-40*b; cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,0,cx,hz)); cv.drawCircle(W*.24,sy,W*(.085 if B.tall else .045),fill('#FFFDF0',.55+.45*b)); cv.restore(); lt.drawCircle(W*.24,sy,W*(.085 if B.tall else .045),fill('#FFE9B8',.5*b))
        for a_,b_,c_,e_ in G:
            y_=hz+8+(H-hz)*b_; x_=W*.24+(a_-.5)*W*(.10+.5*b_); x_<cx-8 and lt.drawRRect(rr(x_-18-30*b_,y_,36+60*b_,2+3*b_,2),fill('#FFE9B8',.5*b*max(0,math.sin(t*(1+c_)+e_*20))))
            if a>0: rx=cx+a_*W*.5; ry=((c_*H+t*(900+500*e_))%(H*1.1)); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(cx,0,W,H)); cv.drawLine(rx,ry,rx-9,ry+44,stroke('#C9DAF0',1.8,.34*a)); cv.restore()
        f>0 and (lt.drawPath(poly(bolt),stroke('#DCE8FF',6,min(1,f))),lt.drawPath(poly(bolt),stroke('#FFFFFF',2.6,min(1,f)))); lt.drawLine(cx,0,cx,H,stroke('#FFFFFF',3.,.85*e)); pa=xform(shade_of(who,hh),1,1,cx,hz+(150 if B.tall else 120)); cv.drawPath(pa,fill('#0B0810')); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,0,cx,H)); B.rim(cv,pa,'#FFD9A0',.5+.5*b,-8,-7,4.); B.rim(cv,pa,'#FFFFFF',.7*b,-3,-3,1.2); cv.restore(); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(cx,0,W,H)); B.rim(cv,pa,'#8FB2E8',.35+.4*a+f*.6,8,-7,4.); cv.restore()
        yb=H*(.20 if B.tall else .24); z=min(fit(p.o['good'],C.f[0],130,W*.42),fit(p.o['bad'],C.f[0],130,W*.42)); big_(cv,p.o['good'],C.f[0],z,W*.25,yb,t,tg,'#4A1E2E','c',shade=0.); big_(cv,p.o['bad'],C.f[0],z,W*.75,yb,t,tb,'#E8EEF8','c',shade=.6); return B.out(S,bg,.4,.35)
    return paint

# ---------------------------------------------------------------- the ones that carry the drawn films
def _front(): return np.array(people_()['front'])
@functools.lru_cache(1)
def _inside(N=176,m=56):
    """the ways of the light inside a body, from the chest to the edge; units = one head"""
    r=np.random.RandomState(4); F_=_front(); i=np.linspace(8,len(F_)-9,N).astype(int); k=.80+.185*r.rand(N)**.6; O=[]; s=np.linspace(0,1,m)[:,None]
    for (x,y),q in zip(F_[i],k):
        if y<-.45: c=np.array([-.0,-.962]); e=c+(np.array([x,y])-c)*q; p1=np.array([np.clip(e[0]*.16,-.17,.17),-.29]); p2=np.array([e[0]*.62,min(-.619,e[1]+.28)])
        else: c=np.array([0,.183]); e=c+(np.array([x,y])-c)*q; p1=np.array([e[0]*.34,-.178*(1 if y<.132 else .2)]); p2=e+np.array([-e[0]*.30,-.112])
        O.append(3*(1-s)**2*s*p1+3*(1-s)*s*s*p2+s**3*e)
    return np.array(O),r.rand(N),r.rand(N)
@pic('2D','what is inside a person: the soul, faith in oneself, character, who you really are, feelings, strength','the outline of a person is drawn in light; in the chest a light goes on and runs through the whole body',least=3.0,word=('gudaha',12),line=('',26))
def gudaha(B,p):
    W,H,C=B.W,B.H,B.T; s=412. if B.tall else 432.; hc=np.array([W/2,H*.655] if B.tall else [W*.700,H*.755]); O=_front()*s+hc; t1=min(p.T('word',.35),p.end-1.65); T_,r1,r2=_inside(); N,m=T_.shape[:2]; u=np.linspace(0,1,m)[None]; v_=np.linspace(0,1,60)[:,None]; O=np.vstack([np.array([O[0][0]-6,H+50])*(1-v_)+O[0]*v_,O,O[-1]*(1-v_)+np.array([O[-1][0]+6,H+50])*v_]); body=poly([tuple(q) for q in O],True)
    G=[np.where(r1<.34)[0],np.where((r1>=.34)&(r1<.67))[0],np.where(r1>=.67)[0]]; cl=[('#FFFFFF',.62),(cmixs(C.glow,'#FFFFFF',.5),.52),(C.glow,.42)]
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; k=P(t,p.t0+.30,1.7,SOFT); li=P(t,t1-.30,1.7,SOFT); cv.drawPath(body,fill('#000000',.42,MaskFilter=bmask(40))); cv.drawPath(body,skia.Paint(AntiAlias=True,Shader=lin((0,hc[1]-1.6*s),(0,H),[cmix(C.bg[2],C.body,.15),cmix(C.bg[3],C.body,.5),C.body],[0,.5,1])))
        if li>0:
            q=T_*s+hc; am=np.sin(np.pi*u)*7; q[...,0]+=am*np.sin(u*7+r1[:,None]*6.28+t*.9); q[...,1]+=am*.7*np.cos(u*6+r2[:,None]*6.28+t*.7); st=np.linspace(0,1,12); al=lambda b:[b*(1-.60*x**1.2)*(.55+.45*max(0,math.cos(2*math.pi*(x*1.5-(t-t1)*.55)))**2) for x in st]; n=np.clip(((li*1.45-.35*r2)*m).astype(int),0,m)
            for g,(c,b) in zip(G,cl):
                P_=skia.Path(); [P_.addPoly([skia.Point(float(x),float(y)) for x,y in q[i][:n[i]]],False) for i in g if n[i]>2]; pa=stroke(c,1.7); pa.setShader(rad(tuple(hc),1.75*s,[(c,a) for a in al(b)],list(st))); lt.drawPath(P_,pa); cv.drawPath(P_,pa)
            f=li*(1+.05*math.sin(t*3.6)); [lt.drawCircle(*map(float,hc),R,skia.Paint(Shader=rad(tuple(hc),R,[(c,a*f),(c,a*.35*f),(c,0.)],[0,.45,1]))) for R,c,a in ((s*.62,C.glow,.62),(s*.27,'#FFFFFF',1.))]; cv.drawCircle(*map(float,hc),s*.085*f,fill('#FFFFFF',li,MaskFilter=bmask(7)))
        if k>0:
            pa=poly([tuple(q) for q in O[:max(3,int(len(O)*k))]]); lt.drawPath(pa,stroke(C.glow,8.,.60)); cv.drawPath(pa,stroke('#FFFFFF',5.4)); x,y=O[min(len(O)-1,int(len(O)*k))]; k<1 and lt.drawCircle(float(x),float(y),13,fill('#FFFFFF'))
        ink=C.ink if C.dark else C.body
        if B.tall: p.o['line'] and big_(cv,p.o['line'],C.f[1],fit(p.o['line'],C.f[1],66,W*.84),W/2,H*.080,t,p.t0+.55,ink,'c',shade=.4 if C.dark else 0); B.script(S,p.o['word'],W/2,H*(.218 if p.o['line'] else .185),260,t,t1-.05,1.15,W*.80)
        else: p.o['line'] and big_(cv,p.o['line'],C.f[1],fit(p.o['line'],C.f[1],70,W*.40),W*.055,H*.32,t,p.t0+.55,ink,'l',shade=.4 if C.dark else 0); B.script(S,p.o['word'],W*.06,H*.56,290,t,t1-.05,1.15,W*.38,'l')
        return B.out(S,B.bg((hc[0]/W,(hc[1]-s*.55)/H),1.0 if B.tall else .66),.50,.55,1.0)
    return paint
def cmixs(a,b,k): A,B_=[int(a[i:i+2],16) for i in (1,3,5)],[int(b[i:i+2],16) for i in (1,3,5)]; return '#%02X%02X%02X'%tuple(int(round(x+(y-x)*k)) for x,y in zip(A,B_))
class _Eye:
    """an eye in a room: x right, y up, z into the picture (metres)"""
    def __init__(s,p,l,k,cx,cy): s.p=np.array(p,float); f=np.array(l,float)-s.p; s.f=f/np.linalg.norm(f); r=np.cross([0,1,0],s.f); s.r=r/np.linalg.norm(r); s.u=np.cross(s.f,s.r); s.k,s.cx,s.cy=k,cx,cy
    def __call__(s,q): q=np.atleast_2d(np.asarray(q,float))-s.p; z=q@s.f; return np.c_[s.cx+q@s.r/z*s.k,s.cy-q@s.u/z*s.k],z
    def rays(s,w,h,sc): X,Y=np.meshgrid((np.arange(w,dtype=np.float32)+.5)*sc,(np.arange(h,dtype=np.float32)+.5)*sc); a,b=(X-s.cx)/s.k,-(Y-s.cy)/s.k; return [np.float32(s.r[i])*a+np.float32(s.u[i])*b+np.float32(s.f[i]) for i in range(3)]
_WN=(-4.4,.15,1.95,1.25,3.45); _DL=(.80,-.335,.20)
def _window(x,y,z,soft=.0):
    """how much light of the window reaches these points"""
    t=(x-_WN[0])/_DL[0]; yy=y-_DL[1]*t; zz=z-_DL[2]*t; e=.018+soft*t; o=1.
    for v,a,b in ((zz,_WN[1],_WN[2]),(yy,_WN[3],_WN[4])): g=np.clip((v-a)/e+.5,0,1)*np.clip((b-v)/e+.5,0,1); d=(b-a)/3; q=np.abs((v-a)/d-np.round((v-a)/d))*d; o=o*g*np.where((v>a+d*.5)&(v<b-d*.5),np.clip((q-.035)/e+.5,0,1),1.)
    return o*(t>0)
@pic('2D','alone, at night, to think, sadness, doubt, waiting, a quiet moment, somebody nobody asks about','a dark room; the light of one window falls on the floor, somebody sits alone in it',least=2.8,word=('keligaa',12),line=('',24))
def keli(B,p):
    W,H,C=B.W,B.H,B.T; t1=min(p.T('word',.25),p.end-1.65); tall=B.tall; XP,ZP,ZW=1.42,1.55,4.3; lg=cmixs(C.glow,'#FFFFFF',.35) if C.dark else '#FFF0D6'; hue=C.bg if C.dark else [hx(.60,.105,55.),hx(.36,.070,42.),hx(.215,.045,34.),hx(.115,.024,30.)]; r=np.random.RandomState(3); D_=np.c_[r.rand(240)*7-3.6,r.rand(240)*3.2,r.rand(240)*4.6-1.2]; dm,dh=r.rand(240),r.rand(240)*6.28; n0=cv2.resize(tex.fb(256,sc=4,oc=5,seed=12),(W//4,H//4),interpolation=cv2.INTER_CUBIC); th=[np.array(q) for q in people_()['thinker']]; ch=[np.array(q) for q in people_()['chair']]
    def paint(t):
        k=P(t,p.t0,9.,DRIFT); E=_Eye((mix(.70,1.02,k),1.52,mix(-5.0,-4.6,k)),(mix(.82,1.06,k),1.40,3.),1760,W*.47,H*.60) if tall else _Eye((mix(-.35,.10,k),mix(1.55,1.50,k),mix(-5.0,-4.55,k)),(mix(.05,.16,k),mix(1.42,1.38,k),3.),1500,W*.5,H*.53); w,h=W//4,H//4; d=E.rays(w,h,4.); a,b,c=[float(v) for v in E.p]; tf=np.where(d[1]<-1e-4,-b/np.minimum(d[1],-1e-4),1e6); tw_=np.where(d[2]>1e-4,(ZW-c)/np.maximum(d[2],1e-4),1e6); wall=tw_<tf; hit=np.minimum(tf,tw_); on_=P(t,p.t0+.2,1.6,SOFT)
        be=np.zeros((h,w),np.float32); n=24; j=(tex.fb(64,sc=30,oc=1,seed=2)[np.arange(h)%64][:,np.arange(w)%64])
        for i in range(n): u=1.6+(i+j)/n*7.4; q=_window(a+d[0]*u,b+d[1]*u,c+d[2]*u,.012); be+=q*(u<hit)*(b+d[1]*u>0)
        be=cv2.GaussianBlur(be/n*7.4,(0,0),1.6); X,Y,Z=a+d[0]*hit,b+d[1]*hit,c+d[2]*hit; fall=np.exp(-((X+1.4)/4.6)**2)*np.where(wall,np.exp(-((Y-.9)/2.6)**2),np.exp(-((Z-2.2)/3.4)**2)); base=np.where(wall[...,None],bgr(hue[1]),bgr(hue[2])).astype(np.float32); im=base*(.20+.72*fall)[...,None]*(.84+.32*n0)[...,None]; im*=np.where(wall,1,np.clip((Z+3.2)/4.2,.15,1))[...,None]; im*=(1-.32*(np.exp(-np.abs(Z-ZW)*7)*(~wall)+np.exp(-np.maximum(Y,0)*9)*wall))[...,None]; im+=be[...,None]*np.float32(bgr(hue[0]))*.42*on_; S=B.sheet(); w2,h2=S.W,S.H; im=cv2.resize(im,(w2,h2),interpolation=cv2.INTER_CUBIC)
        dd=E.rays(w2//2,h2//2,2./B.q); tf=np.where(dd[1]<-1e-4,-b/np.minimum(dd[1],-1e-4),1e6); fl=_window(a+dd[0]*tf,0.,c+dd[2]*tf,.006)*(tf<1e5)*(c+dd[2]*tf<ZW); fl=cv2.resize(fl.astype(np.float32),(w2,h2),interpolation=cv2.INTER_LINEAR); sh=Sheet(w2,h2); sh.cv.scale(B.q,B.q)
        for q in th+ch: g=np.c_[XP+q[:,0]+q[:,1]*2.39,np.zeros(len(q)),ZP+q[:,1]*.597]; sh.cv.drawPath(poly([tuple(v) for v in E(g)[0]],True),fill('#FFFFFF',1.,MaskFilter=bmask(3)))
        sh.sa.flushAndSubmit(); fl=fl*(1-.90*sh.a[...,3].astype(np.float32)/255); im+=fl[...,None]*np.float32(bgr(lg))*.80*on_; cv,lt=S.cv,S.lt; q_=E([(XP,0,ZP)]); x0,y0=map(float,q_[0][0]); m=E.k/float(q_[1][0]); cv.drawOval(skia.Rect.MakeLTRB(x0-.55*m,y0-.045*m,x0+.40*m,y0+.05*m),fill('#000000',.55,MaskFilter=bmask(9)))
        def body(Q,c0,c1,rm):
            P_=skia.Path(); [P_.addPoly([skia.Point(x0+float(v[0])*m,y0-float(v[1])*m) for v in q],True) for q in Q]; cv.drawPath(P_,skia.Paint(AntiAlias=True,Shader=lin((x0-.6*m,y0-1.2*m),(x0+.3*m,y0),[c0,c1]))); B.rim(cv,P_,C.glow if C.dark else '#FFC98A',.75*rm*on_,-7,-3,3.4); B.rim(cv,P_,'#FFFFFF' if C.dark else '#FFF0D6',.95*rm*on_,-2.6,-1.4,1.); return P_
        body(ch,cmix(hue[2],hue[3],.6),hue[3],.5); body(th,cmix(hue[1],hue[3],.72),cmix(hue[3],'#000000',.4),1.)
        g=D_.copy(); g[:,0]+=.10*np.sin(t*.35+dh); g[:,1]=(g[:,1]+t*.018*(.5+dm))%3.2; xy,z=E(g); wi=_window(g[:,0],g[:,1],g[:,2]); [lt.drawCircle(float(x),float(y),(.8+1.9*u)*5/zz,fill(lg,.50*on_*(.5+.5*math.sin(t*1.3+v)))) for (x,y),zz,u,v,o in zip(xy,z,dm,dh,wi) if o>.5 and zz>.8 and 0<x<W and 0<y<H]
        ink='#FFFFFF' if C.dark else '#FFF4E2'; scr=lambda x,y,z,mw,al:B.script(S,p.o['word'],x,y,z,t,t1-.05,1.15,mw,al) if C.dark else big_(cv,p.o['word'],C.f[0],fit(p.o['word'],C.f[0],z*.72,mw),x,y,t,t1,ink,al,shade=.4)
        if tall: scr(W/2,H*.205,290,W*.84,'c'); p.o['line'] and big_(cv,p.o['line'],C.f[1],fit(p.o['line'],C.f[1],64,W*.84),W/2,H*.285,t,p.T('line',.6),ink,'c',shade=.4)
        else: scr(W*.06,H*.36,300,W*.44,'l'); p.o['line'] and big_(cv,p.o['line'],C.f[1],fit(p.o['line'],C.f[1],72,W*.40),W*.066,H*.52,t,p.T('line',.6),ink,'l',shade=.4)
        return B.out(S,im,.35,.45)
    return paint
@pic('2D','thoughts, the mind, the soul, worry and confusion, or calm and clearness; how somebody feels inside','a line of light runs along and lifts into a head; inside it thoughts turn like a storm, or lie quiet',least=3.0,word=('nafta',12),line=('',26),mood=('jahawareer',10))
def madax(B,p):
    W,H,C=B.W,B.H,B.T; tall=B.tall; Zh=560. if tall else 560.; cx=W*(.52 if tall else .70); by=H*.735 if tall else H*.93; Q=np.array(people_()['side']); Q=Q[Q[:,1]>=-.60]*[Zh,-Zh]+[cx,by-.60*Zh]; Q[:,1]=np.minimum(Q[:,1],by); t1=min(p.T('word',.20),p.end-1.9); t2=max(p.t0+1.4,p.T('mood',.5) if False else t1+.5); calm=like(p.o['mood'],'degan')>.7 or like(p.o['mood'],'deggan')>.7 or like(p.o['mood'],'nabad')>.7; n=len(Q); v=np.linspace(0,1,n); flat=np.c_[mix(Q[0,0],Q[-1,0],v),np.full(n,by)]; c=np.array([cx+Zh*.02,by-1.13*Zh]); R=Zh*.355; N=34 if calm else 92; s=np.linspace(0,1,120)[None]; i=np.arange(N)[:,None]/N
    def silk(t):
        if calm: y=(np.arange(N)[:,None]+.5)/N*2-1; x=s*2-1; return np.stack([c[0]+x*R*1.75*np.ones((N,1)),c[1]+(y*1.45+.012*np.sin(6*x+t*.8+y*9))*R],-1)
        b=np.floor(i*4); w=i*4-b; a=2*np.pi*(s*1.55+b*.27)+w*.55; k=t*.72; x=.60*np.cos(a+k*.7+b)+.40*np.cos(2.31*a-k+b*1.7+w*1.3)+.16*np.sin(4.1*a+k*1.3+w*2); y=.60*np.sin(1.27*a-k*.5+b*2.1)+.40*np.sin(2.05*a+k*.8+w*1.5)+.15*np.cos(3.7*a-k*1.1+b); return np.stack([c[0]+x*R*1.06,c[1]+y*R],-1)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; e=np.array([P(t,p.t0+.75+.45*(2*q-1)**2,1.35,GO) for q in v])[:,None]; q=flat*(1-e)+Q*e; x1=mix(-40,W+40,P(t,p.t0+.15,1.5,GO)); L=np.vstack([[[-60,by]],q,[[W+60,by]]]); g=poly([tuple(a) for a in L]+[(W+60,H+60),(-60,H+60)],True); cv.drawPath(g,fill('#000000',.40,MaskFilter=bmask(34))); cv.drawPath(g,skia.Paint(AntiAlias=True,Shader=lin((0,by-1.6*Zh),(0,H),[cmix(C.bg[2],C.body,.10),cmix(C.bg[3],C.body,.4),C.body],[0,.45,1]))); gr=P(t,t2-.35,1.7,SOFT)
        if gr>0:
            z=silk(t); hd=poly([tuple(a) for a in q],True); lt.save(); lt.clipPath(hd,True); cv.save(); cv.clipPath(hd,True); m=z.shape[1]
            for j in range(3): c0=('#FFFFFF',cmixs(C.glow,'#FFFFFF',.45),C.glow)[j]; P_=skia.Path(); [P_.addPoly([skia.Point(float(a),float(b)) for a,b in z[k][:max(2,int(m*clamp(gr*1.35-.35*k/N)))]],False) for k in range(j,N,3)]; pa=stroke(c0,2.1 if calm else 1.25); al=(.62 if calm else .20)*(1-.18*j); pa.setShader(rad(tuple(c),R*1.75,[(c0,al),(c0,al),(c0,0.)],[0,.58,.90])); lt.drawPath(P_,pa); cv.drawPath(P_,pa)
            lt.restore(); cv.restore()
        cv.save(); lt.save(); [a.clipRect(skia.Rect.MakeLTRB(-10,0,x1,H)) for a in (cv,lt)]; pa=poly([tuple(a) for a in L]); lt.drawPath(pa,stroke(C.glow,8.,.60)); cv.drawPath(pa,stroke('#FFFFFF' if C.dark else C.body,5.2)); cv.restore(); lt.restore(); x1<W and lt.drawCircle(x1,by,13,fill('#FFFFFF'))
        ink=C.ink if C.dark else C.body
        if tall: B.script(S,p.o['word'],W/2,H*(.225 if p.o['line'] else .20),260,t,t1-.05,1.15,W*.82); p.o['line'] and big_(cv,p.o['line'],C.f[1],fit(p.o['line'],C.f[1],62,W*.84),W/2,H*.105,t,p.t0+.5,ink,'c',shade=.4 if C.dark else 0)
        else: B.script(S,p.o['word'],W*.06,H*.46,300,t,t1-.05,1.15,W*.42,'l'); p.o['line'] and big_(cv,p.o['line'],C.f[1],fit(p.o['line'],C.f[1],70,W*.42),W*.066,H*.24,t,p.t0+.5,ink,'l',shade=.4 if C.dark else 0)
        return B.out(S,B.bg((cx/W,(by-Zh*.9)/H),1.05 if tall else .70),.48,.5,1.05)
    return paint
@tex.keep
def _atlas(w=6144):
    """land and coast on a flat sheet"""
    from .earth import coastlines; h=w//2; L=skia.Path()
    for r in coastlines('50m'):
        q=[list(r[0])]
        for x,y in r[1:]:
            while x-q[-1][0]>180: x-=360
            while x-q[-1][0]<-180: x+=360
            q.append([x,y])
        if abs(q[-1][0]-q[0][0])>180: b=-90 if np.mean([v[1] for v in q])<0 else 90; q+=[[q[-1][0],b],[q[0][0],b]]
        for k in (-360,0,360): L.addPoly([skia.Point((x+k+180)/360*w,(90-y)/180*h) for x,y in q],True)
    L.setFillType(skia.PathFillType.kEvenOdd); o=[]
    for pa in (fill('#FFFFFF'),stroke('#FFFFFF',2.8)): a=np.zeros((h,w,4),np.uint8); s,cv=on(a); cv.drawPath(L,pa); s.flushAndSubmit(); o.append(a[...,3].copy())
    return tuple(o)
@pic('2D','the world, far countries, a journey, migration, trade between places, where something is known','a globe engraved in fine lines turns in the night; a golden way goes from place to place',least=3.4,places=(['Muqdisho','London'],(40,1,3)),label=('',18))
def dunida(B,p):
    from .dusha import spot; from .earth import ll; W,H,C=B.W,B.H,B.T; Q=[spot(x) for x in (p.o['places'] if not(len(p.o['places'])==3 and isinstance(p.o['places'][1],(int,float))) else [p.o['places']])]; T=p.Ts('places',.12,.62); land,coast=_atlas(); w=land.shape[1]; R=478. if B.tall else 430.; gx,gy=(W/2,H*.455) if B.tall else (W*.64,H*.52); q0=B.q; n=int(2*R*q0)+8; yy,xx=np.mgrid[0:n,0:n].astype(np.float32); X,Y=(xx-n/2+.5)/(R*q0),-(yy-n/2+.5)/(R*q0); r2=X*X+Y*Y; Zz=np.sqrt(np.clip(1-r2,0,1)); rr_=np.sqrt(r2); A=np.clip((1-rr_)*R*q0+.5,0,1); l=np.array([-.45,.62,.64]); l/=np.linalg.norm(l); D=np.clip(X*l[0]+Y*l[1]+Zz*l[2],0,1)[...,None]; nz=tex.fb(512,1024,sc=7,oc=5,seed=4); gold=C.acc if C.n in('habeen','dab') else '#FFC27A'
    b=[bgr(x) for x in ((C.bg[3],C.bg[1]) if C.dark else ('#1E2A44','#51739A'))]; ld=[bgr(x) for x in ((cmixs(C.bg[2],C.bg[1],.2),cmixs(C.bg[1],C.bg[0],.8)) if C.dark else ('#6E4A4E','#E9BE8C'))]; hl,cl=bgr(cmixs(C.glow,'#FFFFFF',.15)),bgr(cmixs(C.glow,'#FFFFFF',.55)); P3=[ll(q[1],q[2]) for q in Q]; c0=sum(P3); c0=c0/np.linalg.norm(c0); lo,la=math.degrees(math.atan2(c0[0],c0[2])),math.degrees(math.asin(clamp(c0[1],-1,1)))
    def way(a,b_): w_=math.acos(clamp(float(a@b_),-1,1)); k=np.linspace(0,1,110)[:,None]; return (np.sin((1-k)*w_)*a+np.sin(k*w_)*b_)/max(1e-6,math.sin(w_))*(1+.03*w_**1.2*np.sin(np.pi*k))
    WY=[way(a,b_) for a,b_ in zip(P3,P3[1:])]; OUT=[]      # a name stands on the outer side of its place
    _e=np.array([math.cos(math.radians(lo)),0,-math.sin(math.radians(lo))]); _m=np.cross(ll(lo,la),_e); FL=np.array([[v@_e,-(v@_m)] for v in P3],float)
    for i,v in enumerate(FL): d=v-FL.mean(0) if len(FL)>1 else np.array([.6,-1.]); d=d/max(1e-6,np.hypot(*d)); OUT.append((float(np.clip(d[0]*1.2,-1,1)),-1. if d[1]<=(.15 if i else 0) else 1.))
    def paint(t):
        u=t-p.t0; z=GO(clamp(u/3.4)); lon,lat=lo+58*(1-z)-u*.9+3.,la*.78+4; a,e_=math.radians(lon),math.radians(lat); f=ll(lon,lat); e=np.array([math.cos(a),0,-math.sin(a)]); m=np.cross(f,e); G=[X*float(e[i])+Y*float(m[i])+Zz*float(f[i]) for i in range(3)]; uu=((np.arctan2(G[0],G[2])/(2*np.pi)+.5)*w).astype(np.float32); vv=((.5-np.arcsin(np.clip(G[1],-1,1))/np.pi)*w/2).astype(np.float32); s_=lambda x:cv2.remap(x,uu,vv,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype(np.float32)[...,None]/255; la_,co=s_(land),s_(coast); st=w/360*1.25; wv=np.clip(.35+(cv2.remap(nz,(uu/w*1023),(vv/w*2*511),cv2.INTER_LINEAR)-.38)*2.6,.12,1.); ht=np.clip(1.85*wv-np.abs(((vv/st)%1)-.5)*3.6+.35,0,1)[...,None]; gd=(np.clip(1.4-np.abs(((uu/w*24)%1)-.5)*-2-0,0,0)); gr=np.maximum(np.clip(1-np.minimum((uu/w*24)%1,1-(uu/w*24)%1)*w/24/3.2,0,1),np.clip(1-np.minimum((vv/w*24)%1,1-(vv/w*24)%1)*w/24/3.2,0,1))[...,None]
        im=(b[0]*(1-D)+b[1]*D); im=im+gr*hl*.10; im=im*(1-la_)+(ld[0]*(1-D)+ld[1]*D)*la_; im+=la_*ht*hl*(.06+.52*D); im+=co*cl*(.12+.55*D); im+=(np.clip(rr_,0,1)**5)[...,None]*hl*.42*(.30+.70*D); im=np.dstack([np.clip(im,0,255)*A[...,None],A*255]).astype(np.uint8); S=B.sheet(); cv,lt=S.cv,S.lt; k=.965+.035*z+.004*u; C.dark and _stars(B,S,t,170,1.)
        cv.drawCircle(gx,gy,R*1.62,skia.Paint(Shader=rad((gx,gy),R*1.62,[(C.glow if C.dark else '#FFF6E0',.0),(C.bg[0] if C.dark else '#FFF6E0',.62),(C.bg[0] if C.dark else '#FFF6E0',.20),(C.bg[0] if C.dark else '#FFF6E0',0.)],[.52,.61,.76,1.]))); cv.save(); lt.save()
        for c_ in (cv,lt): c_.translate(gx,gy); c_.scale(k,k)
        i_=skia.Image.fromarray(np.ascontiguousarray(im),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType); cv.drawImageRect(i_,skia.Rect.MakeLTRB(-n/2/q0,-n/2/q0,n/2/q0,n/2/q0),skia.SamplingOptions(skia.FilterMode.kLinear)); pj=lambda q:(float(q@e)*R,-float(q@m)*R,float(q@f))
        for i,wy in enumerate(WY):
            g=P(t,T[i]+.35,max(.9,min(2.2,T[i+1]-T[i]+.1)),SOFT); q=[pj(v) for v in wy[:max(2,int(110*g))]]; q=[(x,y) for x,y,z_ in q if z_>-.02 or math.hypot(x,y)>R]
            if g>0 and len(q)>1: pa=poly(q); lt.drawPath(pa,stroke(gold,7.,.55)); cv.drawPath(pa,stroke('#FFE9C8',5.,1.,PathEffect=skia.DashPathEffect.Make([2.,13.],0))); lt.drawCircle(*q[-1],8,fill('#FFE9C8',1-P(g,.97,.03)))
        L_=[]
        for i,(q,v) in enumerate(zip(Q,P3)):
            x,y,z_=pj(v); o=P(t,T[i],.7,ENTER)*clamp(z_*6); pu=(t*.55+i*.4)%1
            if o>0: lt.drawCircle(x,y,34,skia.Paint(Shader=rad((x,y),34,[(gold,.8*o),(gold,0.)]))); cv.drawCircle(x,y,8,fill('#FFF1DA',o)); cv.drawCircle(x,y,10+22*pu,stroke('#FFE2B0',2.4,(1-pu)*o)); L_.append((q[0],x*k+gx,y*k+gy,T[i],o))
        cv.restore(); lt.restore(); ys=[a_[2] for a_ in L_]
        for i,(nm,x,y,ti,o) in enumerate(L_):
            mx=sum(a_[1] for a_ in L_)/len(L_) if len(Q)>1 else gx-R*.4; my=sum(a_[2] for a_ in L_)/len(L_) if len(Q)>1 else gy; sx,sy=OUT[i]; z_=fit(nm,C.f[0],104,W*.42 if B.tall else W*.24); wd=tw(nm,C.f[0],z_); ex,ey=x+sx*(120 if B.tall else 100),y+sy*(150 if B.tall else 120); low=not B.tall and ey+z_>H*.85; ex,ey=(x+(1 if sx>=0 else -1)*150,H*.85-z_*.92) if low else (ex,ey); X0=clamp(ex-wd/2+(1 if sx>=0 else -1)*wd*.5 if low else ex-wd/2+sx*wd*.38,50,W-50-wd); kk=P(t,ti+.1,.7,SOFT); cv.drawLine(x+(ex-x)*.12,y+(ey-y)*.12,x+(ex-x)*(.12+.82*kk),y+(ey-y)*(.12+.82*kk),stroke('#FFE2B0',2.6,.9*kk)); big_(cv,nm,C.f[0],z_,X0,ey+(z_*.92 if sy>0 else -14),t,ti+.25,'#FFFFFF','l',shade=.75)
        if p.o['label']: B.tall and B.big(S,p.o['label'],W/2,H*.125,150,t,p.t0+.8,W*.84) or not B.tall and B.big(S,p.o['label'],W*.06,H*.50,170,t,p.t0+.8,W*.32,'l')
        return B.out(S,B.bg((gx/W,gy/H),1.15,stops=[(0.,C.bg[2]),(.5,cmixs(C.bg[2],C.bg[3],.5)),(1.,C.bg[3])] if C.dark else None,key=1),.40,.40,1.1)
    return paint
@pic('2D','something falls and rises again: a setback, a crisis, a bad year, then recovery, health, sales','a line of light runs on, falls on the word, and climbs higher than before',least=2.8,down=('dib u dhac',14),up=('',14))
def garaac(B,p):
    from scipy.ndimage import gaussian_filter1d as gf
    W,H,C=B.W,B.H,B.T; two=bool(p.o['up']); t1=p.T('down',.35); t2=max(t1+.9,p.T('up',.75)) if two else 0; yb=H*(.545 if B.tall else .52); hg=H*(.150 if B.tall else .24); u=np.linspace(0,1,460); K=((0,.10),(.12,.34),(.20,.18),(.30,.52),(.38,.36),(.455,.42),(.56,-.96),(.60,-1.),(.66,-.90)) if True else (); K=list(K)+([(.74,-.45),(.80,-.55),(.90,.62),(1.,1.45)] if two else [(.78,-.97),(.88,-.90),(1.,-.96)]); yy=gf(np.interp(u,*zip(*K)),5); PT=np.c_[-30+(W*(.93 if two else 1.0)+30)*u,yb-yy*hg]; lo=int(np.argmin(yy[:300])); TT=([p.t0+.1,t1-.15,t1+.50,t2-.1,t2+.9],[0.,.455,.60,.70,1.]) if two else ([p.t0+.1,t1-.15,t1+.55,max(t1+1.6,p.end+.2)],[0.,.455,.60,1.]); ln=C.acc if C.n=='habeen' else C.glow
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; k=float(np.interp(t,*TT)); q=PT[:max(3,int(k*459)+1)]; x,y=map(float,q[-1]); fa=P(t,t1-.1,.9,SOFT)*(1-(P(t,t2,.9,SOFT) if two else 0))
        for j in range(9): yl=yb+(j-4)*hg*.5; cv.drawLine(0,yl,W,yl,stroke(C.ink if C.dark else C.body,1.4,.09))
        cv.saveLayer(None,None); cv.drawPath(_fillpoly(q,yb+hg*2.7),skia.Paint(AntiAlias=True,Shader=lin((0,yb-hg*1.5),(0,yb+hg*2.6),[(ln,.42),(ln,.16),(ln,0.)],[0,.5,1]))); cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=lin((x-W*.75,0),(x,0),[('#000000',.15),('#000000',1.)]),BlendMode=skia.BlendMode.kDstIn)); cv.restore(); pa=poly([tuple(v) for v in q]); lt.drawPath(pa,stroke(ln,9.,.62)); cv.drawPath(pa,stroke('#FFFFFF' if C.dark else C.acc,6.4)); lt.drawCircle(x,y,96,skia.Paint(Shader=rad((x,y),96,[(ln,.75),(ln,0.)]))); lt.drawCircle(x,y,12,fill('#FFFFFF')); cv.drawCircle(x,y,12,fill('#FFFFFF')); a,b=map(float,PT[lo]); o=P(t,t1+.45,.8,SOFT)
        if o>0 and k>=.58: cv.drawCircle(a,b,15*o,stroke(C.acc,4.5,o)); cv.drawLine(a,b+24,a,b+24+hg*.62*o,stroke(C.acc,3.,.9*o)); cv.drawPath(poly([(a-13,b+24+hg*.62*o-16),(a,b+24+hg*.62*o),(a+13,b+24+hg*.62*o-16)]),stroke(C.acc,3.4,o))
        yt=H*(.205 if B.tall else .225)
        if two and t>t2-.40:
            g=P(t,t2-.40,.55,SOFT)
            if g<1: cv.saveLayerAlpha(None,int(255*(1-g))); cv.translate(0,40*g); B.big(S,p.o['down'],W/2,yt,210,99.,0.,W*.86); cv.restore()
            B.big(S,p.o['up'],W/2,yt,230 if B.tall else 205,t,t2,W*.86,col=C.acc if C.n=='habeen' else None)
        else: B.big(S,p.o['down'],W/2,yt,210,t,t1-.05,W*.86)
        return B.out(S,B.bg((.5,yb/H),1.1 if B.tall else .75),.50,.55)
    return paint
# ---------------------------------------------------------------- with the speaker
def _photo(B,f,cv,x,y,w,h,k):
    """his living picture inside a frame: k=0 the whole film picture … 1 he fills the frame, never cut at the face"""
    F=B.F; W,H=F.W,F.H; fx,fy=F.face; z=max(w/W,h/H)*mix(1.,1.10,k); X=clamp(x+w/2-fx*z,x+w-W*z,x); Y=clamp(y+h*mix(fy/H,.40,k)-fy*z,y+h-H*z,y); im=skia.Image.fromarray(np.ascontiguousarray(np.dstack([f,np.full(f.shape[:2],255,np.uint8)])),colorType=skia.kBGRA_8888_ColorType); cv.save(); cv.translate(X,Y); cv.scale(z,z); cv.drawImage(im,0,0,skia.SamplingOptions(skia.CubicResampler.Mitchell())); cv.restore()
def _live(B,p,t,d=1.35):
    """0 he fills the film … 1 he is in the picture"""
    m=B.mk; a=1. if m.go_in else P(t,p.t0+.03,d,GO); b=0. if m.go_out else P(t,m.t1-d-.04,d,GO); return a*(1-b)
def _frame(B,t,k): F=B.F; n=int(round(t*F.fps)); a=F.foot(n); return a if k>=1 else cv2.addWeighted(F.full(n),1-min(1.,k*1.6),a,min(1.,k*1.6),0) if k<.625 else a
@pic('2D','he says something himself that counts: his promise, his advice, his question to you (only with the speaker)','his picture becomes a glowing screen in a dark room; his voice sends rings of light over the floor, his word stands above',least=3.0,word=('dhageyso',14),line=('',24))
def wejiga(B,p):
    W,H,C=B.W,B.H,B.T; t1=p.T('word',.35); tall=B.tall; cw,ch=(W*.80,H*.555) if tall else (W*.50,H*.66); cx,cy=(W/2,H*.500) if tall else (W*.665,H*.455); fy=cy+ch/2+(95 if tall else 90); e0,e1=(C.glow,C.acc) if C.dark else (C.acc,C.warm)
    def paint(t):
        k=_live(B,p,t); u=t-p.t0; S=B.sheet(); cv,lt=S.cv,S.lt; a=P(k,.35,.65,LIN)
        for i in range(26):
            r=(i+(u*.55)%1)*(62 if tall else 74)+130; al=a*max(0.,1-r/(26*(62 if tall else 74)+130))**1.35; al>.01 and (cv.drawOval(skia.Rect.MakeLTRB(cx-r,fy-r*.255,cx+r,fy+r*.255),stroke(cmix(e0,C.bg[1],i/34),mix(4.2,1.6,i/26),al)),i<9 and lt.drawOval(skia.Rect.MakeLTRB(cx-r,fy-r*.255,cx+r,fy+r*.255),stroke(e0,2.4,al*.42)))
        x0,y0,x1,y1=mix(0,cx-cw/2,k),mix(0,cy-ch/2,k),mix(W,cx+cw/2,k),mix(H,cy+ch/2,k); R=skia.Rect.MakeLTRB(x0,y0,x1,y1); rd=mix(0,58,min(1,k*1.6)); q=skia.Path(); q.addRoundRect(R,rd,rd); f=_frame(B,t,k); lt.save(); lt.clipRect(skia.Rect.MakeLTRB(x0-150,y0-150,x1+150,y1+150)); k>.02 and lt.drawPath(q,stroke(e0,20,.55*a,MaskFilter=bmask(16))); lt.restore(); cv.drawPath(q,fill('#000000',.5*a,MaskFilter=bmask(30))); cv.save(); cv.clipPath(q,True); _photo(B,f,cv,x0,y0,x1-x0,y1-y0,k); cv.restore(); pn=stroke(e0,6.,a); pn.setShader(skia.GradientShader.MakeSweep(cx,cy,[skia.Color4f(*[v/255. for v in rgb255(c)],a).toColor() for c in (e0,'#FFFFFF',e0,e1,e0,'#FFFFFF',e0)],[0,.14,.30,.5,.66,.84,1.])); k>.02 and cv.drawPath(q,pn); m=skia.Path(); m.addRoundRect(R,rd,rd); lt.setMatrix(lt.getTotalMatrix()); pc=skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kClear); q2=skia.Path(); q2.addRoundRect(skia.Rect.MakeLTRB(x0+3,y0+3,x1-3,y1-3),rd,rd); lt.drawPath(q2,pc)
        cv.saveLayerAlpha(None,int(255*P(k,.45,.5,LIN)))
        if tall: B.big(S,p.o['word'],W/2,cy-ch/2-(118 if p.o['line'] else 74),150,t,t1,W*.84); p.o['line'] and B.lab(S,p.o['line'],W/2,cy-ch/2-58,t,p.T('line',.6),34,'c',None,W*.8)
        else: B.big(S,p.o['word'],W*.055,H*.50,170,t,t1,W*.33,'l'); p.o['line'] and B.lab(S,p.o['line'],W*.058,H*.58,t,p.T('line',.6),32,'l',None,W*.33)
        cv.restore()
        return B.out(S,B.bg((cx/W,.62),1.05 if tall else .72,stops=[(0.,C.bg[1]),(.42,C.bg[2]),(1.,C.bg[3])] if C.dark else None,key=2),.45,.5)
    return paint
@pic('2D','two ways, two sides, good and bad, what you want and what you need, right and wrong (only with the speaker)','he stands between two fields: quiet lines on one side, a red tangle on the other, a word on each',least=3.2,good=('wanaag',12),bad=('xumaan',12))
def dhexda(B,p):
    W,H,C=B.W,B.H,B.T; tg,tb=p.T('good',.25),p.T('bad',.62); tall=B.tall; a0=H*.265 if tall else W*.31; N=78; s=np.linspace(0,1,150)[None]; j=np.arange(N)[:,None]/N; LX,LY=(W,a0) if tall else (a0,H)
    def calm(t):
        n=30; q=np.arange(n)[:,None]; x=-20+s*(LX+40); y=(LY*.12+q*(LY*.80/n) if tall else LY*.20+q*(LY*.56/n)); return np.stack([np.broadcast_to(x,(n,150)),y+15*np.sin(x/125+t*.9+q*.15)*np.sin(np.pi*(q+1)/(n+1))],-1)
    def tangle(t): b=np.floor(j*4); v=j*4-b; a=2*np.pi*(s*1.55+b*.27)+v*.55; k=t*.75; R=min(LX,LY)*(.46 if tall else .36); x=.60*np.cos(a+k*.7+b)+.40*np.cos(2.31*a-k+b*1.7+v*1.3)+.16*np.sin(4.1*a+k*1.3+v*2); y=.60*np.sin(1.27*a-k*.5+b*2.1)+.40*np.sin(2.05*a+k*.8+v*1.5)+.15*np.cos(3.7*a-k*1.1+b); return np.stack([(W*.72 if tall else W-a0/2)+x*R*1.06,(H-a0*.56 if tall else H*.47)+y*R],-1)
    RD,RD2='#FF6A5E','#C41E33'; dk=C.bg if C.dark else ['#94614A','#603C34','#38221F','#1B0F0E']
    def paint(t):
        k=_live(B,p,t); S=B.sheet(); cv,lt=S.cv,S.lt; g,b=P(t,tg-.35,1.3,SOFT),P(t,tb-.35,1.3,SOFT); c0=(W*.5,a0*.5) if tall else (a0*.45,H*.47); c1=(W*.72,H-a0*.56) if tall else (W-a0/2,H*.47); cv.drawCircle(*c0,LX*.8,skia.Paint(Shader=rad(c0,LX*.8,[(dk[0],.95*g),(dk[1],.5*g),(dk[1],0.)],[0,.5,1]))); cv.drawCircle(*c1,LX*.7,skia.Paint(Shader=rad(c1,LX*.7,[('#6A1420',.80*b),('#3A0C18',.4*b),('#3A0C18',0.)],[0,.5,1])))
        for q,al,cs in ((calm(t),.50*P(t,p.t0+.4,1.4,SOFT),('#FFFFFF',C.glow)),(tangle(t),.25*P(t,p.t0+.7,1.6,SOFT),(RD,'#FF8A7E'))):
            for z in range(2): P_=skia.Path(); [P_.addPoly([skia.Point(float(x),float(y)) for x,y in l],False) for l in q[z::2]]; pa=stroke(cs[z],1.6,al); lt.drawPath(P_,pa); cv.drawPath(P_,pa)
        y0,y1=(mix(-10,a0,k),mix(H+10,H-a0,k)) if tall else (mix(-10,a0,k),mix(W+10,W-a0,k)); R=skia.Rect.MakeLTRB(0,y0,W,y1) if tall else skia.Rect.MakeLTRB(y0,0,y1,H); f=_frame(B,t,k)
        for d in (90,34): cv.drawRect(skia.Rect.MakeLTRB(R.left()-(0 if tall else d),R.top()-(d if tall else 0),R.right()+(0 if tall else d),R.bottom()+(d if tall else 0)),fill('#000000',.28*min(1,k*2),MaskFilter=bmask(d*.5)))
        lt.save(); lt.clipRect(R); lt.clear(0); lt.restore(); cv.save(); cv.clipRect(R); r=R; _photo(B,f,cv,r.left(),r.top(),r.width(),r.height(),k); cv.restore(); w_=min(1.,k*3)
        for v,c,o in ((y0,'#FFFFFF',1.),(y1,cmixs('#FFFFFF','#FF7A6E',b),1.)): L=(0,v,W,v) if tall else (v,0,v,H); lt.drawLine(*L,stroke(c,7,.55*w_)); cv.drawLine(*L,stroke(c,4.5,w_))
        cv.saveLayerAlpha(None,int(255*P(k,.45,.5,LIN)))
        if tall: big_(cv,p.o['good'],C.f[0],fit(p.o['good'],C.f[0],170,W*.8),W*.07,a0-54,t,tg,'#FFFFFF','l',shade=.6); big_(cv,p.o['bad'],C.f[0],fit(p.o['bad'],C.f[0],170,W*.8),W*.07,H-a0+176,t,tb,'#FFB0A6','l',shade=.7)
        else: big_(cv,p.o['good'],C.f[0],fit(p.o['good'],C.f[0],120,a0-120),60,H*.90,t,tg,'#FFFFFF','l',shade=.6); big_(cv,p.o['bad'],C.f[0],fit(p.o['bad'],C.f[0],120,a0-120),W-60,H*.90,t,tb,'#FFB0A6','r',shade=.7)
        cv.restore()
        return B.out(S,B.bg((.5,.5),1.2,stops=[(0.,dk[2]),(1.,dk[3])],key=3),.45,.45)
    return paint
for n_ in ('wejiga','dhexda'): PICS[n_]['him']=True

@functools.lru_cache(4)
def _liner(tint):
    """the old liner of the drawn Titanic film, in the colours of the tone"""
    a=cv2.imread(os.path.join(HERE,'..','assets','art','liner.png'),cv2.IMREAD_UNCHANGED)
    if tint:
        c0,c1=tint.split('|'); q=a[...,:3].astype(np.float32); al=a[...,3:].astype(np.float32)/255; l=(q.max(-1,keepdims=True)/255/np.maximum(al,.02)).clip(0,1); w_=(q[...,2:3]>q[...,0:1]*1.25)&(q[...,2:3]>90); o=(bgr(c0)*(1-l)+bgr(c1)*l)*al; a=np.dstack([np.where(w_,q,o),a[...,3]]).astype(np.uint8)
    return skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
def _ship(B,S,kind,x,y,L,d,t):
    """a ship from the side, its waterline on y, L pixels long"""
    C=B.T; cv,lt=S.cv,S.lt; r=np.random.RandomState(5)
    if kind=='rakaab':
        im=_liner(cmixs(C.body,C.bg[1],.25)+'|'+cmixs(C.bg[0],'#FFFFFF',.62)); k=L/im.width(); sm=[.36,.46,.56]
        for c,al in ((cv,1.),(lt,.22)): c.save(); c.translate(x,y); c.scale(-d*k,k); c.drawImage(im,-im.width()/2,-im.height()+4/k,skia.SamplingOptions(skia.FilterMode.kLinear),skia.Paint(Alphaf=al)); c.restore()
        cv.save(); cv.translate(x,y); cv.scale(-d*k,-k*.55); cv.drawImage(im,-im.width()/2,-im.height()-2,skia.SamplingOptions(skia.FilterMode.kLinear),skia.Paint(Alphaf=.30,ImageFilter=skia.ImageFilters.Blur(3,7))); cv.restore(); return
    def paint(cv,mir=False):
        u=L/800.; X=lambda v:v*u*d; hull=skia.Path(); [hull.moveTo(X(-392),-74*u),hull.lineTo(X(300),-74*u),hull.lineTo(X(330),-104*u),hull.lineTo(X(404),-108*u),hull.cubicTo(X(388),-60*u,X(372),-24*u,X(356),6*u),hull.lineTo(X(-366),6*u),hull.cubicTo(X(-386),-10*u,X(-394),-40*u,X(-392),-74*u),hull.close()]; q=np.random.RandomState(5); cs=[C.acc,cmixs(C.bg[0],'#FFFFFF',.35),cmixs(C.bg[1],C.bg[0],.6),cmixs(C.bg[1],C.warm,.45),cmixs(C.bg[2],C.bg[1],.4)]
        for i in range(11):
            for j in range((3,4,5,5,4,5,5,4,4,3,2)[i]): cv.drawRect(skia.Rect.MakeXYWH(min(X(-236+i*49),X(-236+i*49+46)),(-74-25*(j+1))*u,46*u,23.5*u),fill(cmixs(cs[q.randint(5)],C.body,.26 if C.dark else .12)))
        cv.drawPath(poly([(X(-352),-74*u),(X(-352),-236*u),(X(-262),-236*u),(X(-254),-74*u)],True),fill(cmixs(C.bg[1],'#FFFFFF',.50 if C.dark else .72))); cv.drawRect(skia.Rect.MakeLTRB(min(X(-366),X(-248)),-252*u,max(X(-366),X(-248)),-232*u),fill(cmixs(C.bg[1],'#FFFFFF',.62 if C.dark else .85))); cv.drawPath(poly([(X(-340),-252*u),(X(-336),-300*u),(X(-306),-300*u),(X(-302),-252*u)],True),fill(cmixs(C.body,C.acc,.55))); cv.drawPath(hull,skia.Paint(AntiAlias=True,Shader=lin((0,-108*u),(0,6*u),[cmixs(C.body,C.bg[1],.35),C.body]))); cv.drawRect(skia.Rect.MakeLTRB(min(X(-380),X(362)),-12*u,max(X(-380),X(362)),-3*u),fill(C.acc,.75)); return hull,u,X
    cv.save(); cv.translate(x,y); cv.save(); cv.scale(1,-.45); cv.saveLayer(None,skia.Paint(Alphaf=.34,ImageFilter=skia.ImageFilters.Blur(3,8))); paint(cv); cv.restore(); cv.restore(); hull,u,X=paint(cv); B.rim(cv,hull,C.warm,.55,0,-5,2.6); lt.save(); lt.translate(x,y)
    for c in (cv,lt):
        for a in range(4):
            for b in range(5): on_=.55+.45*math.sin(a*3.1+b*5.7); on_>.35 and c.drawRect(skia.Rect.MakeXYWH(min(X(-342+b*17),X(-342+b*17+9)),(-222+a*34)*u,9*u,13*u),fill('#FFD48E',.9*on_))
    for v,h in ((-322,-318),(392,-128)): lt.drawCircle(X(v),h*u,5,fill('#FFE2B0',.6+.4*math.sin(t*2.4+v))); lt.drawCircle(X(v),h*u,26,skia.Paint(Shader=rad((X(v),h*u),26,[('#FFC878',.5),('#FFC878',0.)])))
    lt.restore(); cv.restore()
@functools.lru_cache(1)
def _walk(): return json.load(open(os.path.join(HERE,'..','maps','walk.json')))
def _go(kind,ph,k,x,y,d=1):
    p=skia.Path(); [p.addPoly([skia.Point(float(x+a*k*d),float(y-b*k)) for a,b in q],True) for q in _walk()[kind][int(ph*12)%12]]; return p
@pic('2D','a long way, a journey on foot, patience, old times, trade before ships and cars, livestock, the desert, going on and on','camels and their men walk along the edge of a dune against a great low sun',least=2.8,word=('safar',14),line=('',22))
def safar(B,p):
    W,H,C=B.W,B.H,B.T; tall=B.tall; t1=p.T('word',.25); d=1 if B.r.rand()<.6 else -1; by=H*(.685 if tall else .78); k=92. if tall else 80.; sx,sy,R=W*(.5 if tall else .64),by-(330 if tall else 260),W*(.30 if tall else .155); q=np.linspace(-.1,1.1,220); crest=lambda x:by+34*np.sin(x/W*3.1+.6)+12*np.sin(x/W*7.7+2)
    D1=[np.c_[q*W,by-(150-60*j)*(1 if tall else .8)+(46-10*j)*np.sin(q*(4.1-j*.9)+j*1.7+1)] for j in range(2)]; D2=np.c_[q*W,crest(q*W)]; D3=np.c_[q*W,by+H*.10+60*np.sin(q*2.6+2.2)]; n=5 if tall else 7; gap=250 if tall else 262; speed=30.
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0; C.dark and _stars(B,S,t,130,.45); rs=P(t,p.t0,3.,SOFT); cv.drawCircle(sx,sy,R*2.1,skia.Paint(Shader=rad((sx,sy),R*2.1,[(C.glow,.60*rs),(C.glow,.18*rs),(C.glow,0.)],[0,.5,1]))); top=cmixs(C.glow,'#FFFFFF',.25); cv.drawCircle(sx,sy,R,skia.Paint(AntiAlias=True,Shader=lin((0,sy-R),(0,sy+R),[top,cmixs(C.acc if C.n in('dab','subax') else C.glow,C.bg[0],.45)])))
        for j,D in enumerate(D1): y0=float(D[:,1].min()); cv.drawPath(_fillpoly(D+[-u*(2+2*j)*d,0],H+20),skia.Paint(AntiAlias=True,Shader=lin((0,y0),(0,by+60),[cmixs(C.bg[1],C.bg[0],.62-.25*j),cmixs(C.bg[2],C.bg[1],.75-.25*j)])))
        cv.drawRect(skia.Rect.MakeLTRB(0,by-150,W,by+40),skia.Paint(Shader=lin((0,by-150),(0,by+40),[(C.glow,0.),(C.glow,.20)])))
        x0=W*(.5+(.30 if tall else .34)*d)+d*(u*speed-60)
        for i in range(n):
            x=x0-d*i*gap; y=float(crest(x))+3; ph=(u*speed/(1.62*k)+i*.37)%1
            if -260<x<W+260:
                g=_go('awr',ph,k,x,y,d); cv.drawPath(g,fill(C.body)); B.rim(cv,g,C.warm,.80,(-5 if x<sx else 5),-6,2.4)
                if i%2==0: xm=x+d*(210 if i==0 else 150)*k/92; ym=float(crest(xm))+3; g=_go('nin',(ph*1.6+.2)%1,k*1.02,xm,ym,d); cv.drawPath(g,fill(C.body)); B.rim(cv,g,C.warm,.80,(-5 if xm<sx else 5),-6,2.4)
                if i<n-1: a,b=(x-d*.62*k,y-1.60*k),(x-d*gap+d*1.72*k,float(crest(x-d*gap))-1.95*k); r_=skia.Path(); r_.moveTo(*a); r_.quadTo((a[0]+b[0])/2,max(a[1],b[1])+.35*k,*b); cv.drawPath(r_,stroke(C.body,2.6))
        g=_fillpoly(D2,H+20); cv.drawPath(g,skia.Paint(AntiAlias=True,Shader=lin((0,by-40),(0,H),[cmixs(C.body,C.bg[1],.42),cmixs(C.body,C.bg[2],.2),C.body],[0,.4,1]))); B.rim(cv,g,C.warm,.55,0,-6,3.); g=_fillpoly(D3+[u*7*d,0],H+20); cv.drawPath(g,skia.Paint(AntiAlias=True,Shader=lin((0,by+H*.05),(0,H),[cmixs(C.body,C.bg[2],.30),C.body]))); B.rim(cv,g,C.warm,.25,0,-5,3.)
        for i in range(34): a=(i*.61803)%1; b=(i*.7548)%1; xx=((a*W*1.2-u*d*(14+20*b))%(W*1.2))-W*.1; lt.drawCircle(xx,float(crest(xx))-6-34*b*b,1.2+1.8*b,fill(C.glow,.26*(.5+.5*math.sin(t*(1+b)+i))))
        yb=H*(.185 if tall else .22); al,xx=('c',W/2) if tall else ('l',W*.06); B.big(S,p.o['word'],xx,yb,200 if tall else 180,t,t1,W*(.84 if tall else .46),al); p.o['line'] and B.lab(S,p.o['line'],xx+(0 if tall else 4),yb+100,t,p.T('line',.6),36,al,None,W*(.8 if tall else .46)); return B.out(S,B.bg((sx/W,sy/H),1.05 if tall else .75),.35,.45)
    return paint
@pic('2D','a city, a town, a country, a home, a neighbourhood, a market place, where somebody lives; a place that grows','houses at the water at night; window after window lights up, the name stands above',least=2.8,name=('Muqdisho',14),kicker=('',18),line=('',22))
def magaalo(B,p):
    W,H,C=B.W,B.H,B.T; tall=B.tall; t1=min(p.T('name',.25),p.t0+1.6); hz=H*(.640 if tall else .72); r=np.random.RandomState(B.F.sd%997+3); warm='#FFD08A' if C.n!='dab' else '#FFC27A'; L=[]
    for j,(sc,n) in enumerate(((.62,16 if tall else 26),(.84,11 if tall else 19),(1.12,7 if tall else 13))):
        x=-60.; row=[]
        while x<W+60: w=(110+130*r.rand())*sc; h=(112+215*r.rand()**1.7)*sc*(1. if tall else .9)*(1.12-.4*abs((x+w/2)/W-.52)); row.append((x,w,h,r.randint(4),r.rand(),[(a,b,r.rand(),r.rand()) for a in range(int(w/(30*sc))) for b in range(int(h/(44*sc)))])); x+=w+(4+14*r.rand())*sc
        L.append((sc,row))
    def town(cv,lt,t,mir=False):
        g=P(t,p.t0+.35,max(1.8,min(3.8,(p.b-p.a)*.7)),LIN)
        for j,(sc,row) in enumerate(L):
            c0=cmixs(C.body,C.bg[1] if C.dark else C.bg[2],(.78,.46,.16)[j]); y0=hz-(26,12,0)[j]
            for x,w,h,k,v,win in row:
                x_=x-(t-p.t0)*(1.5+2.*j); R=skia.Rect.MakeLTRB(x_,y0-h,x_+w,hz+4); cv.drawRect(R,skia.Paint(AntiAlias=True,Shader=lin((0,y0-h),(0,hz),[cmixs(c0,C.bg[0],.10),c0]))); cv.drawRect(skia.Rect.MakeLTRB(x_-4*sc,y0-h-9*sc,x_+w+4*sc,y0-h),fill(cmixs(c0,C.bg[0],.16)))
                if k==0: cv.drawRect(skia.Rect.MakeXYWH(x_+w*.58,y0-h-40*sc,30*sc,32*sc),fill(c0)); cv.drawRect(skia.Rect.MakeXYWH(x_+w*.58-3*sc,y0-h-44*sc,36*sc,6*sc),fill(cmixs(c0,C.bg[0],.16)))
                elif k==1: cv.drawLine(x_+w*.3,y0-h,x_+w*.3,y0-h-70*sc,stroke(c0,3*sc)); [cv.drawLine(x_+w*.3-(16-4*z)*sc,y0-h-(66-13*z)*sc,x_+w*.3+(16-4*z)*sc,y0-h-(66-13*z)*sc,stroke(c0,2.2*sc)) for z in range(3)]
                elif k==2: cv.drawRect(skia.Rect.MakeLTRB(x_+w*.12,y0-h-34*sc,x_+w*.62,y0-h),fill(c0))
                for a,b,q,e in win:
                    on_=clamp((g*1.25-q)*7)*(q<.74); X,Y=x_+(12+a*30)*sc,y0-h+(18+b*44)*sc
                    if Y+22*sc>hz-8: continue
                    cv.drawRRect(rr(X,Y,14*sc,21*sc,7*sc if k==3 else 1.5),fill(cmix(cmixs(c0,'#000000',.28 if C.dark else .10),warm,on_*(.62+.38*e)*(.95+.05*math.sin(t*(1+3*e)+q*30))))); lt is not None and on_>0 and e>.35 and lt.drawRect(skia.Rect.MakeXYWH(X,Y,14*sc,21*sc),fill(warm,(.30 if C.dark else .12)*on_*e))
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0; C.dark and _stars(B,S,t,170,hz/H*.8); cv.drawRect(skia.Rect.MakeLTRB(0,hz-520,W,hz),skia.Paint(Shader=lin((0,hz-520),(0,hz),[(C.glow,0.),(C.glow,.30)]))); mx,my=W*(.80 if tall else .84),H*(.33 if tall else .20); mr=W*(.052 if tall else .028); lt.drawCircle(mx,my,mr,fill('#FFF3D8' if C.dark else '#FFFFFF',.8)); cv.drawCircle(mx,my,mr,fill('#FFF3D8' if C.dark else '#FFFFFF')); town(cv,lt,t); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,hz,W,H)); cv.drawRect(skia.Rect.MakeLTRB(0,hz,W,H),skia.Paint(Shader=lin((0,hz),(0,H),[cmixs(C.bg[2],C.bg[1],.7),C.bg[3] if C.dark else C.bg[2]]))); cv.translate(0,2*hz); cv.scale(1,-1); cv.saveLayer(None,skia.Paint(Alphaf=.52,ImageFilter=skia.ImageFilters.Blur(3.2,11))); town(cv,None,t); cv.restore(); cv.restore()
        cv.drawRect(skia.Rect.MakeLTRB(0,hz,W,H),skia.Paint(Shader=lin((0,hz),(0,H),[(C.bg[3] if C.dark else C.bg[2],.10),(C.bg[3] if C.dark else C.bg[2],1.)]))); r_=np.random.RandomState(3)
        for i in range(90): a,b,e=r_.rand(3); y=hz+5+(H*.92-hz)*b**1.7; w_=(8+70*b)*(.5+e); lt.drawRRect(rr(a*W-w_/2+6*math.sin(t*.6+i),y,w_,1.4+2.6*b,1),fill(warm,.30*(1-b)*max(0,math.sin(t*(1+e)+i*2.1))*P(t,p.t0+.8,2.,SOFT)))
        cv.drawRect(skia.Rect.MakeLTRB(0,hz-3,W,hz+3),fill(cmixs(C.body,C.bg[1],.3))); yb=H*(.215 if tall else .24); al,xx=('c',W/2) if tall else ('l',W*.06); z=B.big(S,p.o['name'],xx,yb,220 if tall else 200,t,t1,W*(.86 if tall else .6),al); p.o['kicker'] and B.lab(S,p.o['kicker'],xx+(0 if tall else 4),yb-capheight(C.f[0],z)-46,t,p.t0+.7,36,al,None,W*.8); p.o['line'] and B.script(S,p.o['line'],xx,yb+130,116,t,min(p.T('line',.6),p.end-1.5),1.1,W*.7,al)
        return B.out(S,B.bg((.5,hz/H),1.0 if tall else .7,1.2),.35,.42)
    return paint
