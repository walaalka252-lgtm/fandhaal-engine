"""Iftiin Oranji: a dark room with orange light: rings and lines made of light, lamps, screens, embers; heavy round letters with a gradient."""
from studio.blad import *; from studio.blad import _stars,_fillpoly,_live,_frame,_photo
from studio import old as O
from studio.skill import Skill
UB,ON,ON5='unbounded-600','onest-700','onest-500'
SK=Skill('iftiin-oranji','Iftiin Oranji','2D',(ON,UB),'box',accent='#FFB867',run=1,rs=1.,first=1.6,
  look='drawn in light: a nearly black brown room with a soft orange haze; rings, lines, lamps, screens and sparks of orange light that glow and lie in the dark floor; heavy round letters, white to orange',
  good='motivation, goals, plans, habits, numbers, health, social media, a new year',second=('#FFC24A',),colours='the orange light takes your first colour if it is warm (else it keeps its orange); the room stays dark',place=sheet_,
  into=(circle((540,900),'#FFB35A',12.),1.3),turn=lambda F,i:((soft(20),1.05) if i%3 else (circle(((420,1000),(690,760))[i//3%2] if F.tall else ((760,560),(1180,520))[i//3%2],'#FFB35A',10.),1.25)))
pic=SK.pic; _S={}; TWD,THD=432,768
def tone(F):
    a=warm_(F,'#FF9A4E'); return Tone(n='dab',bg=['#8E3417','#4A180C','#1B0907','#090404'],glow=a,ink='#FFFFFF',acc=cmixs(a,'#FFD08A',.35),body='#0A0504',warm='#FFD9A8',low='#1C0A06',f=(UB,ON5),h=40.,grad=None,caps=False)
_R={}
def room(B,t,hor,glow=1.,cx=.5,seed=3,soft_=70.):
    """nearly black brown, a haze of wine and copper over the line `hor`, lamp light on it, a darker floor (float, size of the sheet)"""
    q=B.q; w,h=int(round(B.W*q)),int(round(B.H*q)); s=4; k=(w,h,seed)
    if k not in _R: _R.clear(); f=lambda sd:cv2.resize(tex.fb(256,sc=3,oc=5,seed=sd),(w//s+60,h//s+60),interpolation=cv2.INTER_CUBIC).astype(np.float32); y,x=np.mgrid[0:h//s,0:w//s].astype(np.float32); _R[k]=(f(seed),f(seed+8),y*s/q,x*s/q)
    n1,n2,YY,XX=_R[k]; dx,dy=int(30+22*math.sin(t*.11)),int(30+20*math.cos(t*.09)); a=n1[dy:dy+h//s,dx:dx+w//s]; b=n2[60-dy:60-dy+h//s,60-dx:60-dx+w//s]; c=cx*B.W; u=B.H/1920. if B.tall else B.H/1300.; g=np.exp(-((YY-hor)/(420*u))**2)*np.exp(-((XX-c)/(B.W*.72))**2); g2=np.exp(-((YY-hor)/(140*u))**2)*np.exp(-((XX-c)/(B.W*.46))**2); up=np.clip((hor-YY)/soft_+.5,0,1); up=up*up*(3-2*up); g=g*(.40+.60*up); g2=g2*(.34+.66*up); f=glow*(.35+1.15*np.clip(a-.18,0,1)); im=np.empty((h//s,w//s,3),np.float32); im[:]=(7,7,13); im+=(g*f)[...,None]*np.array((11,18,74),np.float32)*1.15; im+=(g*np.clip(b-.30,0,1)*glow*2.0)[...,None]*np.array((10,30,84),np.float32); im+=(g2*glow*.46)[...,None]*np.array((40,92,176),np.float32); return cv2.resize(im,(w,h),interpolation=cv2.INTER_CUBIC)+np.random.RandomState(3).rand(h,w,1).astype(np.float32)*1.2-.6
def done(B,S,bg,glow=.55,wide=.60,gain=1.15): return B.out(S,bg,glow,wide,gain)
def orb(lt,cv,x,y,r,c='#FFB35A',a=1.): lt.drawCircle(x,y,r*4.2,skia.Paint(Shader=rad((x,y),r*4.2,[(c,.62*a),(c,.18*a),(c,0.)],[0,.35,1]))); cv.drawCircle(x,y,r,skia.Paint(AntiAlias=True,Shader=rad((x-r*.25,y-r*.3),r*1.5,[('#FFFFFF',a),('#FFF1DA',a),(c,a)],[0,.55,1])))
def head_(B,S,p,t,t1,x,y,size,al='c',mw=None,grad=True,kick='kicker',line='line',word='word'):
    """kicker above, large word, line below"""
    C=B.T; mw=mw or B.W*.86; w=p.o.get(word) or ''; z=size
    if w: z=B.big(S,w,x,y,size,t,t1,mw,al,grad=('#FFFDF8',C.acc) if grad else None)
    k=p.o.get(kick); k and B.lab(S,k,x+(3 if al=='l' else 0),y-z*.94-18,t,max(p.t0+.3,t1-.45),34,al,None,mw); l=p.o.get(line); l and B.lab(S,l,x+(3 if al=='l' else 0),y+max(62,z*.46),t,max(t1+.35,p.T(line,.6)),38,al,None,mw); return z
def person_sil(kind):
    q=skia.Path(); 
    if kind==2: q.addPath(oval_(216,232,56,64)); q.addRoundRect(skia.Rect.MakeLTRB(76,330,356,800),120,120); q.addRoundRect(skia.Rect.MakeLTRB(148,204,284,276),46,46); return q
    q.addPath(oval_(216,250,70+(4 if kind else 0),80)); q.addPath(spline([(56,800),(70,470),(130,372),(216,350),(302,372),(362,470),(376,800)],True,.5)); 
    if kind==1: q.addPath(spline([(110,420),(122,230),(216,150),(310,230),(322,420),(216,372)],True,.6))
    return q
def pl_(*pts): return poly([tuple(map(float,q)) for q in pts],True)
def tile(n):
    """one stylised year-end video, drawn once"""
    k=('tile',n)
    if k in _S: return _S[k]
    a=np.zeros((THD,TWD,4),np.uint8); s=skia.Surface(a,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType); cv=s.getCanvas(); r=np.random.RandomState(n+3); G=[('#5E2016','#8E4128','#1A0A08'),('#F2C296','#C27A4A','#4A2114'),('#3B363D','#5B545D','#19161B'),('#7A3320','#B9653D','#260E08'),('#1E100E','#4A281E','#0D0706'),('#E8D2C3','#B3937F','#4A3329'),('#200A09','#571B14','#0C0403'),('#5A281A','#DE9A64','#1B0B08')][n%8]
    cv.drawRect(skia.Rect.MakeWH(TWD,THD),skia.Paint(Shader=lin((0,0),(TWD*.6,THD),[G[0],G[1],G[2]],[0,.42,1]))); d=n%8
    if d in (0,1,5):
        kd={0:0,1:1,5:2}[d]; cv.drawCircle(216,300,230,skia.Paint(Shader=rad((216,300),230,[('#FFF6EC',.34),('#FFF6EC',0)]))); p=person_sil(kd); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((60,200),(380,700),['#3A150C','#140604']))); cv.save(); cv.clipPath(p,True); cv.drawPath(p,stroke('#FFD9A8',12,.55,MaskFilter=bmask(6))); cv.restore()
        if kd==1: cv.drawOval(skia.Rect.MakeLTRB(160,226,272,382),fill('#6B3A2A'))
    elif d==2:   # clock close to midnight
        cv.drawCircle(216,300,140,stroke('#FFF6EC',10,.95)); [cv.drawLine(216+122*math.sin(i*math.pi/6),300-122*math.cos(i*math.pi/6),216+(104 if i%3 else 92)*math.sin(i*math.pi/6),300-(104 if i%3 else 92)*math.cos(i*math.pi/6),stroke('#FFF6EC',7,.9)) for i in range(12)]; cv.drawLine(216,300,216-22,300-62,stroke('#FFB35A',14)); cv.drawLine(216,300,216-14,300-98,stroke('#FFF6EC',9)); cv.drawCircle(216,300,12,fill('#FFB35A'))
    elif d==3:   # last page of the calendar
        cv.drawRRect(rr(76,170,280,280,30),fill('#FFF6EC',.96)); cv.drawRRect(rr(76,170,280,78,30),fill('#B8421C')); cv.drawRect(skia.Rect.MakeXYWH(76,216,280,32),fill('#B8421C')); cv.drawPath(tpath('Diseembar',UB,34,216,222,'c'),fill('#FFF6EC'))
        for i in range(31): x,y=106+(i%7)*36.6,284+(i//7)*36; (cv.drawCircle(x,y,11,fill('#E8CDB4')) if i<21 else cv.drawCircle(x,y,12,fill('#FF7A3A')))
    elif d==4:   # hourglass
        for sg in (1,-1): p=skia.Path(); p.moveTo(126,300-sg*140); p.cubicTo(130,300-sg*60,196,300-sg*30,208,300); p.lineTo(224,300); p.cubicTo(236,300-sg*30,302,300-sg*60,306,300-sg*140); p.close(); cv.drawPath(p,fill('#FFF6EC',.10)); cv.drawPath(p,stroke('#FFF6EC',7,.9))
        for y in (156,444): cv.drawLine(108,y,324,y,stroke('#FFF6EC',14,.95))
        p=skia.Path(); p.moveTo(150,430); p.quadTo(216,330,282,430); p.close(); cv.drawPath(p,fill('#FFB35A')); cv.drawLine(216,300,216,372,stroke('#FFB35A',5)); p=skia.Path(); p.moveTo(184,262); p.lineTo(248,262); p.lineTo(220,296); p.lineTo(212,296); p.close(); cv.drawPath(p,fill('#FFB35A'))
    elif d==6:   # fireworks
        for cx,cy,R,c in ((150,230,120,'#FFF6EC'),(300,340,96,'#FFB35A'),(210,470,70,'#FF8A5A')):
            for i in range(22): an=i*2*math.pi/22+r.rand()*.1; q=R*(.7+.3*r.rand()); cv.drawLine(cx+q*.35*math.cos(an),cy+q*.35*math.sin(an),cx+q*math.cos(an),cy+q*math.sin(an),stroke(c,4.5,.92)); cv.drawCircle(cx+q*1.08*math.cos(an),cy+q*1.08*math.sin(an),4,fill(c))
    else:        # road into the next year
        p=pl_((190,250),(242,250),(420,768),(12,768)); cv.drawPath(p,fill('#260C06',.85)); [cv.drawPath(pl_((216-3-q*7,270+q*q*90),(216+3+q*7,270+q*q*90),(216+5+q*10,300+q*q*110),(216-5-q*10,300+q*q*110)),fill('#FFF6EC',.9)) for q in (0,.9,1.6,2.1)]; cv.drawCircle(216,240,92,skia.Paint(AntiAlias=True,Shader=rad((216,240),92,['#FFF1DA','#FFB35A','#FF7A3A'],[0,.6,1])))
    cv.drawRect(skia.Rect.MakeWH(TWD,THD),skia.Paint(Shader=lin((0,430),(0,THD),[('#0A0504',0),('#0A0504',.80)])))
    x=388   # like, comment, share
    p=skia.Path(); p.moveTo(x,486); p.cubicTo(x-34,460,x-16,434,x,452); p.cubicTo(x+16,434,x+34,460,x,486); cv.drawPath(p,fill('#FFF6EC',.95)); cv.drawRRect(rr(x-19,510,38,30,12),fill('#FFF6EC',.95)); cv.drawPath(pl_((x-9,536),(x+3,536),(x-9,551)),fill('#FFF6EC',.95)); cv.drawPath(pl_((x-18,594),(x+20,574),(x+4,606),(x,594)),fill('#FFF6EC',.95)); s.flushAndSubmit(); _S[k]=skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType); return _S[k]
EASE_=bez(.25,.6,.3,1.)
@pic('stages one after another: steps, how life or learning goes up, from beginner to master, three or four things that follow each other','steps that hang in the dark; lamp after lamp goes on, on each stands somebody a little taller',least=3.6,steps=(['bilow','barasho','khibrad','guul'],(12,3,4)),word=('',14),group='jid',snd=(('steps','click-rocker-soft',.0,-7.),))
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
        if p.o['word']: B.big(S,p.o['word'],W*.075 if B.tall else W*.06,H*(.155 if B.tall else .20),150,t,p.t0+.8,W*(.60 if B.tall else .40),'l')
        return B.out(S,B.bg((.62,.40),1.15 if B.tall else .85),.45,.55)
    return paint
@pic('many things, ideas, everything that was planned, success that spreads, a beginning full of hope, energy','out of one point rises a fountain of light',word=('fikrado',14),line=('',20),group='ilays')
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
@pic('something falls and rises again: a setback, a crisis, a bad year, then recovery, health, sales','a line of light runs on, falls on the word, and climbs higher than before',least=2.8,down=('dib u dhac',14),up=('',14),group='tiro')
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
            B.big(S,p.o['up'],W/2 if B.tall else W*.45,yt,230 if B.tall else 205,t,t2,W*(.86 if B.tall else .74),col=C.acc if C.n=='habeen' else None)
        else: B.big(S,p.o['down'],W/2,yt,210,t,t1-.05,W*.86)
        return B.out(S,B.bg((.5,yb/H),1.1 if B.tall else .75),.50,.55)
    return paint
@pic('many people, society, the crowd, everybody talks, one among many, followers, a nation','a crowd against the light, row behind row; one stands out',least=2.6,word=('dadka',14),line=('',22),one=('haa',4),group='dad')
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
                if j==2 and abs(x-cx)<hh*.30 and p.o['one']!='maya': continue
                q=xform(shade_of(nm,h,fl),1,1,x+sl,y+70*(1-e)+2*math.sin(t*1.2+x)); cv.drawPath(q,fill(cmix(C.body,C.bg[0],hz),e)); B.rim(cv,q,C.glow,(.55-.12*j)*e,(5 if x>cx else -5),-6,2.6)
            cv.drawRect(skia.Rect.MakeLTRB(0,fy-150,W,H),skia.Paint(Shader=lin((0,fy-170),(0,fy+120),[(C.bg[1],0.),(cmix(C.bg[1],C.bg[2],.4),(.42,.30,.0)[j])])))
        cv.drawRect(skia.Rect.MakeLTRB(0,fy+40,W,H),skia.Paint(Shader=lin((0,fy+40),(0,fy+190),[(C.body,0.),(C.body,1.)])))
        if p.o['one']!='maya': o=P(t,t1-.2,1.1,SOFT); y=fy+100; q=xform(shade_of(me,hh),1,1,cx,y); hc=cmixs(C.warm,'#FFFFFF',.35) if C.dark else C.acc; cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((0,y-hh),(0,y),[cmix(C.body,hc,o),cmix(C.body,hc,.62*o)]))); lt.drawPath(q,fill(hc,.50*o,MaskFilter=bmask(10))); cv.drawPath(poly([(cx-46,-20),(cx+46,-20),(cx+hh*.52,y),(cx-hh*.52,y)],True),skia.Paint(AntiAlias=True,Shader=lin((0,0),(0,y),[(hc,.03*o),(hc,.20*o)]),MaskFilter=bmask(26))); cv.drawRect(skia.Rect.MakeLTRB(0,y-70,W,H),skia.Paint(Shader=lin((0,y-70),(0,y+20),[(C.body,0.),(C.body,.96)])))
        ink=C.ink; yb=H*(.175 if B.tall else .20); B.big(S,p.o['word'],W/2,yb,190 if B.tall else 170,t,t1,W*.86); p.o['line'] and B.lab(S,p.o['line'],W/2,yb+74,t,p.T('line',.6),36,'c',ink,W*.8); return B.out(S,B.bg((.5,(fy-hh*.6)/H),1.05 if B.tall else .72),.35,.5)
    return paint

# ================================================================ time and numbers
@pic('how many days, time that is left or gone, a year, a part of a whole, a deadline','a great ring of thin bars of light, one for each day; the part the story speaks of burns bright, the number stands large above',least=3.0,group='tiro',snd=lambda S,p,e,F:S.air(p.t0+.1,min(p.end,p.t0+2.6),db=-11.),number=('40',9),word=('maalmood',16),kicker=('in ka yar',22),of=('365',5),line=('',20))
def giraan(B,p):
    O.use(B.W,B.H); Cam=O.bow.Cam; W,H,C=B.W,B.H,B.T; g=lambda s:float(re.sub(r'[^\d.]','',str(s)) or 0); of=max(1.,g(p.o['of']) or 365.); nb=g(p.o['number']); ND=int(clamp(of,48,365)); LEFT=int(clamp(round(ND*clamp(nb/of)),1,ND)); t1=p.T('number',.25); L=p.end-p.t0+1.2; RD=3.62; ii=np.arange(ND); lit=ii>=ND-LEFT; far_=cmixs('#4A1A0C',C.glow,.28)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; lf=t-p.t0; k=P(t,p.t0,min(4.4,L),bez(.3,.05,.3,1)); cy=(mix(.545,.585,k) if B.tall else mix(.55,.585,k))*H; cam=Cam((0,mix(1.6,6.3,k),mix(-8.4,-14.3,k)),(0,mix(.5,-.1,k),mix(0,.3,k)),mix(52,50,k) if B.tall else mix(33,31,k),W*(.5 if B.tall else .63),cy); rot=mix(-.62,-.16,P(t,p.t0,5.2,bez(.25,.1,.3,1)))+.02*lf; an=-math.pi/2+rot+2*math.pi*(ii-(ND-LEFT*.5))/ND; ps=np.stack([RD*np.cos(an),0*an,RD*np.sin(an)],-1); gr=np.array([P(t,p.t0+.05+i*1.2/ND,1.0,ENTER) for i in ii]); b1=P(t,t1-.25,.9,SOFT); h=np.where(lit,1.05*(.5+.5*b1)+.06*np.sin(ii*.7+t*2.2),.50+.05*np.sin(ii*.35-t*1.4))*gr; up=ps.copy(); up[:,1]=h; dn=ps.copy(); dn[:,1]=-h; A,z=cam(ps); U,_=cam(up); D_,_=cam(dn); wk=365./ND
        for i in np.argsort(-z):
            kz=cam.k/z[i]; fa=clamp((19.5-z[i])/8.5,.16,1); wd=(.030 if lit[i] else .021)*kz*min(2.2,wk**.6)
            if lit[i]: f=(i-(ND-LEFT))/LEFT; c=cmixs(C.glow,'#FFE2B4',(.25+.6*f)*b1+.1*(1-b1)); al=.95
            else: c=cmixs(far_,C.glow,.55*fa); al=(.34+.58*fa)
            a0=tuple(map(float,A[i])); e0=tuple(map(float,U[i])); d0=tuple(map(float,D_[i])); cv.drawLine(*a0,*e0,stroke(c,max(1.,wd),al)); lt.drawLine(*a0,*e0,stroke(c,max(1.,wd),al*(.50*b1+.12 if lit[i] else .10))); cv.drawLine(*a0,*d0,stroke(c,max(1.,wd),al*(.26 if lit[i] else .13)))
            if lit[i]: cv.drawLine(*a0,*e0,stroke('#FFF3DC',max(.7,wd*.45),al*b1))
        q=np.linspace(0,2*np.pi,200); p_,_=cam(np.stack([2.98*np.cos(q),0*q+.01,2.98*np.sin(q)],-1)); cv.drawPath(trim(poly(p_.tolist()),0,max(.002,P(t,p.t0+.4,1.3,SOFT))),stroke(C.glow,2.2,.50))
        for m in range(12): v=-math.pi/2+rot+2*math.pi*m/12; a_,_z=cam(np.array([[2.87*math.cos(v),.01,2.87*math.sin(v)],[3.09*math.cos(v),.01,3.09*math.sin(v)]])); cv.drawLine(*map(float,(*a_[0],*a_[1])),stroke(C.warm,2.4,.7*P(t,p.t0+.6+m*.05,.6)))
        v=an[ND-LEFT]; a_,zz=cam(np.array([[2.98*math.cos(v),.14,2.98*math.sin(v)]])); orb(lt,cv,*map(float,a_[0]),min(26,.13*cam.k/float(zz[0])),C.glow,b1); nm=str(p.o['number']); x=W*(.075 if B.tall else .055); y=H*(.255 if B.tall else .43); z=fit(nm,UB,320 if B.tall else 290,W*(.62 if B.tall else .30)); B.big(S,nm,x,y,z,t,t1,W*.9,'l',grad=('#FFF6E6',C.glow)); wn=tw(nm,UB,z); wd=p.o['word']; fitl=W*(.92 if B.tall else .50)-x-wn-24; one=wd and tw(wd,ON5,54)<fitl
        if wd: B.lab(S,wd,x+wn+22 if one else x+6,y if one else y+84,t,t1+.2,44 if B.tall else 40,'l',None,W*.8)
        p.o['kicker'] and B.lab(S,p.o['kicker'],x+8,y-z*.80-16,t,max(p.t0+.3,t1-.35),33,'l'); p.o['line'] and B.big(S,p.o['line'],W*.5 if B.tall else x,H*(.822 if B.tall else .70),112 if B.tall else 78,t,p.T('line',.65),W*(.86 if B.tall else .30),'c' if B.tall else 'l'); return done(B,S,room(B,t,H*.30,.95,.5,seed=3,soft_=520.),.45,.5)
    return paint
@pic('time runs, a countdown, hours or minutes, hurry, now is the moment, how long','a ring of light runs down like a clock, sparks fly off its head; the time stands in the middle',least=2.8,group='tiro',snd=lambda S,p,e,F:S('time-clock',p.t0+.6,db=-10.,cut=max(.8,min(3.,p.end-p.t0-1.))),time=('24',7),word=('saacadood',18),kicker=('',22),line=('',22))
def waqti(B,p):
    W,H,C=B.W,B.H,B.T; t1=p.T('time',.30); L=p.end-p.t0+.8; cx,cy,R=(W/2,H*.43,W*.355) if B.tall else (W*(.70 if p.o['line'] else .5),H*.47,H*.335); r=R_(5); sp=[(r.rand(),r.rand(),r.rand(),r.rand()) for _ in range(90)]
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; e=P(t,p.t0,1.1,ENTER); u=clamp((t-p.t0-.4)/L); a=e*(1-.72*SOFT(u)); 
        for i in range(120): v=i/120; an=v*2*math.pi-math.pi/2; on_=v<=a; q=.90 if i%10==0 else .945; c=cmixs(C.glow,'#FFE2B4',.2+.5*v); (cv.drawLine(cx+R*q*math.cos(an),cy+R*q*math.sin(an),cx+R*math.cos(an),cy+R*math.sin(an),stroke(c if on_ else '#5A2412',5.4 if i%10==0 else 3.6,1. if on_ else .55*e)),on_ and lt.drawLine(cx+R*q*math.cos(an),cy+R*q*math.sin(an),cx+R*math.cos(an),cy+R*math.sin(an),stroke(c,6.,.42)))
        ring=skia.Path(); ring.addArc(skia.Rect.MakeLTRB(cx-R*1.09,cy-R*1.09,cx+R*1.09,cy+R*1.09),-90,max(.1,360*a)); g=skia.GradientShader.MakeSweep(cx,cy,[fill(c).getColor() for c in (C.glow,'#FFE2B4',C.glow)],[0,.75,1]); cv.drawPath(ring,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=12,StrokeCap=skia.Paint.kRound_Cap,Shader=g)); lt.drawPath(ring,stroke(C.glow,16,.40)); an=2*math.pi*a-math.pi/2; hx,hy=cx+R*1.09*math.cos(an),cy+R*1.09*math.sin(an); orb(lt,cv,hx,hy,13,C.glow,e)
        for a_,b,c,d in sp:
            q=(t*(.45+.5*b)+a_)%1; tt=t-q/(.45+.5*b); u2=clamp((tt-p.t0-.4)/L); v=e*(1-.72*SOFT(u2))*2*math.pi-math.pi/2; x=cx+R*1.09*math.cos(v)+(c-.5)*150*q; y=cy+R*1.09*math.sin(v)+(d*90-20)*q+190*q*q; lt.drawCircle(x,y,3.6*(1-q)+.6,fill('#FFCF8E',.85*(1-q)*(tt>p.t0+.3)))
        tm=p.o['time']; z=fit(tm,UB,300 if B.tall else 260,R*1.55); B.big(S,tm,cx,cy+z*(.36 if not p.o['word'] else .22),z,t,t1,R*1.6,grad=('#FFF6E6',C.glow)); p.o['word'] and B.lab(S,p.o['word'],cx,cy+z*.22+92,t,t1+.2,42,'c',None,R*1.5); p.o['kicker'] and B.lab(S,p.o['kicker'],cx,cy-R*1.09-70,t,p.t0+.4,38,'c'); p.o['line'] and B.big(S,p.o['line'],cx if B.tall else W*.055,cy+R*1.09+210 if B.tall else cy+24,104 if B.tall else 96,t,p.T('line',.65),W*(.86 if B.tall else .40),'c' if B.tall else 'l'); return done(B,S,room(B,t,cy,1.,.5,seed=9,soft_=600.),.5,.6)
    return paint
@pic('a strong number, per cent, money, a result, growth that is measured','a huge number runs up while a line of light climbs behind it; sparks rise',least=2.6,group='tiro',snd=(('number','stone-touch',.0,-7.),),number=('80%',9),word=('ka mid ah dadka',26),kicker=('',22),line=('',24))
def tiro(B,p):
    W,H,C=B.W,B.H,B.T; t1=p.T('number',.40); nb=str(p.o['number']); m=re.search(r'\d[\d,. ]*',nb); val=float(re.sub(r'[^\d.]','',m.group(0)).strip('.') or 0) if m else 0; dec=len(m.group(0).split('.')[1].strip()) if m and '.' in m.group(0) and len(m.group(0).split('.')[1].strip())<3 else 0; y=H*(.47 if B.tall else .52); z=fit(nb,UB,430 if B.tall else 380,W*.86); r=R_(6); sp=[(r.rand(),r.rand(),r.rand(),r.rand()) for _ in range(70)]; u=np.linspace(0,1,140); cu=.10+.75*u**1.7+.05*np.sin(u*9)+.03*np.sin(u*23)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; k=SOFT(clamp((t-t1+.75)/1.05)); a=P(t,t1-.8,.5,SOFT); X,Y=-20+u*(W+40),y+H*.10-cu*H*(.42 if B.tall else .60); n=max(2,int(139*P(t,p.t0+.1,max(1.,t1-p.t0+.2),SOFT))+1); pa=poly(list(zip(map(float,X[:n]),map(float,Y[:n])))); f=skia.Path(pa); f.lineTo(float(X[n-1]),H); f.lineTo(float(X[0]),H); f.close(); cv.drawPath(f,skia.Paint(AntiAlias=True,Shader=lin((0,y-H*.34),(0,y+H*.22),[(C.glow,.24),(C.glow,.07),(C.glow,0.)],[0,.6,1]))); cv.drawPath(pa,stroke(C.glow,5.,.85)); lt.drawPath(pa,stroke(C.glow,7.,.45)); orb(lt,cv,float(X[n-1]),float(Y[n-1]),11,C.glow,1. if n<139 else 0.)
        for a_,b,c,d in sp: q=(t*(.10+.12*b)+a_)%1; lt.drawCircle(W*c+30*math.sin(t*.7+a_*20),H*(1.02-q*.95),1.4+3.2*d*(1-q),fill('#FFC27A',.75*math.sin(math.pi*q)))
        s_=nb
        if m and k<1: v=val*k; q='{:,.0f}'.format(v) if ',' in m.group(0) else ('%.*f'%(dec,v)); s_=nb[:m.start()]+q+nb[m.end():]
        if a>0: g=lin((0,y-z*.74),(0,y),[('#FFF6E6',a),(C.glow,a)]); q=tpath(s_,UB,z,W/2,y,'c',-.02); cv.drawPath(q,fill('#050202',.55*a,MaskFilter=bmask(30))); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=g)); lt.drawPath(q,fill(C.glow,.10*a+.22*math.exp(-max(0,t-t1)*2.4)*(t>t1-.1)))
        p.o['word'] and B.lab(S,p.o['word'],W/2,y+(108 if B.tall else 92),t,t1+.15,44,'c',C.warm,W*.86); p.o['kicker'] and B.lab(S,p.o['kicker'],W/2,y-z*.80-30,t,p.t0+.35,38,'c'); p.o['line'] and B.big(S,p.o['line'],W/2,y+(262 if B.tall else 205),92 if B.tall else 72,t,p.T('line',.7),W*.86); return done(B,S,room(B,t,y+40,1.05,.5,seed=12,soft_=420.),.5,.55)
    return paint
@pic('compare numbers, growth over years, more and more, who has more','pillars of light grow out of the dark floor, one after another, a number on each, a name below',least=3.0,group='tiro',snd=(('values','click-rocker-soft',.0,-7.),),values=(['10','35','80'],(7,2,5)),labels=(['2022','2024','2026'],(12,2,5)),word=('',18))
def tiirar(B,p):
    W,H,C=B.W,B.H,B.T; V=p.o['values']; n=len(V); N=(p.o['labels']+['']*n)[:n]; g=lambda s:float(re.sub(r'[^\d.]','',s).strip('.') or 0); Z=[g(v) for v in V]; mx=max(Z+[1e-6]); T=p.Ts('values',.15,.75); hor=H*(.735 if B.tall else .755); x0,x1=(W*.09,W*.91) if B.tall else (W*.18,W*.82); gp=(x1-x0)/n; bw=min(gp*.62,210); hm=H*(.40 if B.tall else .42 if p.o['word'] else .50)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0
        for i,(v,l,t_,q) in enumerate(zip(V,N,T,Z)):
            x=x0+gp*(i+.5); e=P(t,t_-.55,1.15,EASY); h=max(6.,hm*(.12+.88*q/mx))*e+4; top=i==int(np.argmax(Z)); c0,c1=(cmixs(C.glow,'#FFE9C8',.55),C.glow) if top else (C.glow,cmixs(C.glow,'#7A2A12',.45)); R=skia.Rect.MakeLTRB(x-bw/2,hor-h,x+bw/2,hor); cv.drawRRect(rr(x-bw/2,hor-h,bw,h,min(16,h/2)),skia.Paint(AntiAlias=True,Shader=lin((0,hor-h),(0,hor),[(c0,.98),(c1,.80),(c1,.30)],[0,.45,1]))); [cv.drawLine(x-bw/2+j*bw/7,hor-h+10,x-bw/2+j*bw/7,hor,stroke('#2A0E07',1.4,.35)) for j in range(1,7)]; lt.drawRect(R,skia.Paint(Shader=lin((0,hor-h),(0,hor),[(c0,.34*(1.5 if top else 1.)),(c1,.05)]))); cv.drawRect(skia.Rect.MakeLTRB(x-bw/2,hor,x+bw/2,hor+min(h,H*.16)),skia.Paint(Shader=lin((0,hor),(0,hor+H*.16),[(c1,.26*e),(c1,0.)]))); B.big(S,v,x,hor-h-26,min(84,bw*.52),t,t_+.05,gp*.96); l and B.lab(S,l,x,hor+66,t,t_-.2,32,'c',C.warm,gp*.94)
        cv.drawLine(0,hor,W,hor,stroke(C.glow,2.,.5)); p.o['word'] and B.big(S,p.o['word'],W*.075 if B.tall else W*.06,H*(.165 if B.tall else .20),124 if B.tall else 108,t,p.t0+.6,W*.86,'l',grad=('#FFFDF8',C.acc)); return done(B,S,room(B,t,hor,1.05,.5,seed=17,soft_=60.),.5,.6)
    return paint
# ================================================================ goals and ways
@pic('goals, plans, dreams that stand before you, large and larger aims','out of a field of lines of light mountains rise, one after another, a pole and a name on each summit',least=3.4,group='jid',snd=(('peaks','click-rocker-soft',.10,-8.),),peaks=(['Qorshe','Hadaf','Yool weyn'],(14,1,3)),word=('',18))
def buuro(B,p):
    O.use(B.W,B.H); Cam=O.bow.Cam; W,H,C=B.W,B.H,B.T; T=p.Ts('peaks',.12,.68); n=len(T); PK={1:[(.35,9.5,4.4,1.5)],2:[(-1.0,6.2,2.3,1.0),(1.35,11.,4.7,1.5)],3:[(-1.55,5.2,1.75,.95),(.25,8.4,2.95,1.15),(1.75,12.6,5.05,1.55)]}[n]; nz,nx=74,420; sx_=1. if B.tall else 1.9; xs=np.linspace(-6.2,6.2,nx)*sx_; zs=1.15+np.linspace(0,1,nz)**1.18*15.5; X,Z=np.meshgrid(xs,zs); f=lambda sd,sc:cv2.resize(tex.fb(256,sc=sc,oc=5,seed=sd),(nx,nz),interpolation=cv2.INTER_CUBIC); n1,n2=f(71,7),f(72,22); L=p.end-p.t0+1.2; dc=cmixs('#6A2410',C.glow,.0)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; lf=t-p.t0; H_=.10*n1+.05*n2; k_=P(t,p.t0,L,SOFT); cam=Cam((mix(-.35,.45,k_),2.05+.06*lf,-2.9+.05*lf),(0,1.62+.03*lf,8),60 if B.tall else 40,W/2,H*(.52 if B.tall else .62)); tips=[]
        for (x0,z0,h,s_),t_ in zip(PK,T): k=P(t,t_-.55,1.55,bez(.3,.0,.2,1)); x0=x0*(sx_ if not B.tall else 1); r_=np.sqrt(((X-x0)/s_)**2+((Z-z0)/(s_*1.25))**2)+(n1-.5)*.55+(n2-.5)*.16; g=np.exp(-np.clip(r_,0,9)**1.18*1.95); H_=H_+k*h*g*(1+.16*(n2-.5))+k*h*.17*np.exp(-r_**2*.9)*np.abs(n2-.5)*2
        for (x0,z0,h,s_) in PK: x0=x0*(sx_ if not B.tall else 1); i=int(np.argmin(np.abs(zs-z0))); a=max(0,int(np.argmin(np.abs(xs-x0)))-34); j=a+int(H_[i,a:a+68].argmax()); tips.append((xs[j],H_[i,j],zs[i]))
        for r in range(nz-1,-1,-1):
            z=zs[r]; p_,q=cam(np.stack([xs,H_[r],0*xs+z],-1)); d=clamp(1-(z-1.0)/17.0); pa=skia.Path(); pa.addPoly([skia.Point(float(a),float(b)) for a,b in p_],False); fl=skia.Path(pa); fl.lineTo(float(p_[-1,0]),H+300); fl.lineTo(float(p_[0,0]),H+300); fl.close(); cv.drawPath(fl,fill('#080302',.93)); top=float(H_[r].max()); y0=float(p_[:,1].min()); yb=float(p_[:,1].max()); c0=cmixs('#4A180C',C.glow,.15+.55*d); w_=mix(1.1,2.9,d**1.6)
            if top>.35: pt=stroke('#FFFFFF',w_,.35+.65*d); pt.setShader(lin((0,yb),(0,min(y0,yb-40-top*160)),[(c0,1.),(C.glow,.60+.40*d),('#FFC07A',.80+.20*d),('#FFEBCF',1.)],[0,.30,.66,1])); cv.drawPath(pa,pt); q2=stroke('#FFFFFF',w_*1.2,.30*(.3+.7*d)); q2.setShader(lin((0,yb),(0,min(y0,yb-40-top*160)),[(c0,0.),(C.glow,.30),('#FFC07A',.55)],[0,.4,1])); lt.drawPath(pa,q2)
            else: cv.drawPath(pa,stroke(c0,w_,.30+.60*d))
        for i,((x,h,z),t_,nm) in enumerate(zip(tips,T,p.o['peaks'])):
            k=P(t,t_+.30,.8,SOFT); a,zz=cam(np.array([[x,h,z],[x,h+.62*max(k,.02)*(z/7)**.5,z]])); X_,Y_=float(a[1,0]),float(a[1,1]); R=mix(9,13,clamp((z-5)/6))
            if k>0: cv.drawLine(*map(float,(*a[0],*a[1])),stroke('#FFE6C8',2.8,k)); cv.drawCircle(X_,Y_-R,R,stroke('#FFE6C8',3.4,k)); lt.drawCircle(X_,Y_-R,R*2.6,skia.Paint(Shader=rad((X_,Y_-R),R*2.6,[(C.glow,.7*k),(C.glow,0.)])))
            sz=fit(nm,UB,(54,60,68)[i+3-n] if B.tall else (46,52,60)[i+3-n],W*(.46 if n>1 else .8)); ww=tw(nm,UB,sz); B.big(S,nm,clamp(X_,ww/2+44,W-ww/2-44),Y_-2*R-26,sz,t,t_+.35,W*.8)
        p.o['word'] and B.big(S,p.o['word'],W*.075 if B.tall else W*.05,H*(.135 if B.tall else .17),112 if B.tall else 96,t,p.t0+.6,W*(.86 if B.tall else .42),'l',grad=('#FFFDF8',C.acc)); return done(B,S,room(B,t,float(cam.horizon()),1.1,.58,seed=5),.40,.5)
    return paint
@pic('the way to success, to go on, the future, a direction, step by step along a road','a road of light runs through the dark to a rising sun; signs with the words come towards us beside it',least=3.0,group='jid',snd=(('signs','click-rocker-soft',.0,-8.),),signs=(['bilow','joogtee'],(14,1,3)),word=('waddada',16),line=('',22))
def waddo(B,p):
    O.use(B.W,B.H); Cam=O.bow.Cam; W,H,C=B.W,B.H,B.T; V=p.o['signs']; T=p.Ts('signs',.25,.85); t1=p.T('word',.20); hy=H*(.50 if B.tall else .52)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0; go=u*2.2; cam=Cam((0,1.35,-2.),(0,1.35,8),58 if B.tall else 42,W/2,hy); hor=float(cam.horizon()); sr=W*(.20 if B.tall else .105)*(.8+.2*P(t,p.t0,3.,SOFT)); sy=hor-sr*.42*P(t,p.t0,3.2,SOFT); lt.drawCircle(W/2,sy,sr*2.7,skia.Paint(Shader=rad((W/2,sy),sr*2.7,[(C.glow,.60),(C.glow,.20),(C.glow,0.)],[.2,.55,1]))); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,0,W,hor)); cv.drawCircle(W/2,sy,sr,skia.Paint(AntiAlias=True,Shader=lin((0,sy-sr),(0,sy+sr*.6),['#FFF6E2','#FFC98A',C.glow],[0,.55,1]))); cv.restore(); cv.drawRect(skia.Rect.MakeLTRB(0,hor,W,H),skia.Paint(Shader=lin((0,hor),(0,H),['#3A130A','#150705','#0A0403'],[0,.25,1])))
        q=lambda x,z:tuple(map(float,cam(np.array([[x,0,z]]))[0][0])); far=90.
        for sx in (-1,1): a,b=q(sx*1.25,.4),q(sx*1.25,far); a2,b2=q(sx*1.36,.4),q(sx*1.36,far); g=lin((0,hor),(0,H),[('#FFE2B4',1.),(C.glow,.95)]); pa=poly([a,b,b2,a2],True); cv.drawPath(pa,skia.Paint(AntiAlias=True,Shader=g)); lt.drawPath(pa,fill(C.glow,.55))
        for i in range(26): z=.8+((i*2.4-go)%62.4); a,b,c,d=q(-.045,z),q(.045,z),q(.045,z+1.),q(-.045,z+1.); al=clamp((58-z)/20); pa=poly([a,b,c,d],True); cv.drawPath(pa,fill('#FFE9CC',.9*al)); lt.drawPath(pa,fill(C.glow,.5*al))
        for i in range(34):
            z=1.6+((i*1.8-go)%61.2); al=clamp((56-z)/22)
            for sx in (-1,1): x,y=q(sx*(1.9+1.2*((i*7)%5)/5),z); kz=cam.k/(z+2); lt.drawCircle(x,y-.10*kz,min(9,.03*kz),fill('#FFC27A',.75*al))
        for i,(s_,t_) in enumerate(zip(V,T)):
            z=3.1+max(0.,(t_-t))*2.2-max(0.,t-t_)*.55; mx=W*(.62 if B.tall else .40); sx=1 if i%2==0 else -1; k=P(t,max(p.t0+.1,t_-1.6),.8,ENTER)
            if k<=0 or z<.6: continue
            kz=cam.k/(z+2.); x,y=q(sx*(.95 if B.tall else 2.3),z); hh=(1.42 if B.tall and i%2 else 1.05)*kz; sz=.235*kz; wd=tw(s_,UB,sz)+sz*1.1; sz*=min(1.,mx/wd); wd=min(wd,mx); bx=clamp(x,wd/2+26,W-wd/2-26); hb=sz*1.75; cv.drawLine(bx,y,bx,y-hh,stroke('#3A1810',.055*kz,k)); cv.drawRRect(rr(bx-wd/2,y-hh-hb*.5,wd,hb,hb*.30),fill('#1A0906',.96*k)); cv.drawRRect(rr(bx-wd/2,y-hh-hb*.5,wd,hb,hb*.30),stroke(C.glow,max(2.,.022*kz),k)); lt.drawRRect(rr(bx-wd/2,y-hh-hb*.5,wd,hb,hb*.30),stroke(C.glow,max(3.,.03*kz),.5*k)); on_=P(t,t_-.1,.4,SOFT); cv.drawPath(tpath(s_,UB,sz,bx,y-hh+sz*.36+hb*0,'c'),fill(cmixs('#9A5A3A','#FFFFFF',on_),k))
        head_(B,S,p,t,t1,W/2,H*(.185 if B.tall else .165 if p.o['line'] else .21),176 if B.tall else 140); return done(B,S,room(B,t,hor,1.1,.5,seed=21),.5,.6)
    return paint
@pic('effort, work, it is hard but you go on, patience, carrying something alone','somebody pushes a great glowing ball up a slope; it goes higher and higher, the light grows',least=2.8,group='jid',snd=lambda S,p,e,F:S('stone-slide',p.t0+.5,db=-11.),word=('dadaal',14),line=('',24),kicker=('',22))
def dadaal(B,p):
    W,H,C=B.W,B.H,B.T; t1=p.T('word',.30); L=p.end-p.t0+.8; a0=(W*.02,H*(.80 if B.tall else .90)); a1=(W*1.02,H*(.50 if B.tall else .42)); d=math.hypot(a1[0]-a0[0],a1[1]-a0[1]); ux,uy=(a1[0]-a0[0])/d,(a1[1]-a0[1])/d; ang=math.degrees(math.atan2(uy,ux)); R=W*(.175 if B.tall else .098); hm=R*2.35
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; k=clamp((t-p.t0+.2)/L); s=mix(.50,.70,SOFT(k)*.9+.1*k)+.004*math.sin(t*5.2); fx,fy=a0[0]+ux*d*s,a0[1]+uy*d*s; bx,by=fx+uy*R,fy-ux*R; br=.72+.28*k; lt.drawCircle(bx,by,R*3.4,skia.Paint(Shader=rad((bx,by),R*3.4,[(C.glow,.62*br),(C.glow,.18*br),(C.glow,0.)],[.22,.5,1]))); g=poly([a0,a1,(W+40,H+60),(-40,H+60),(-40,a0[1])],True); cv.drawPath(g,skia.Paint(AntiAlias=True,Shader=lin((0,a1[1]),(0,H),['#3A140A','#140705','#080303'],[0,.4,1]))); cv.drawLine(*a0,*a1,stroke('#FFC98A',4.5,.95)); lt.drawLine(*a0,*a1,stroke(C.glow,7,.35)); cv.drawLine(*a0,fx,fy,stroke('#FFE9CC',6.)); cv.drawCircle(bx,by,R,skia.Paint(AntiAlias=True,Shader=rad((bx-R*.28,by-R*.34),R*1.55,['#FFF8EA','#FFCF8E',C.glow,'#B8481C'],[0,.35,.72,1]))); rot=s*d/R
        cv.save(); cv.clipPath(oval_(bx,by,R,R),True); [cv.drawOval(skia.Rect.MakeLTRB(bx-R*abs(math.cos(rot+j*math.pi/4)),by-R,bx+R*abs(math.cos(rot+j*math.pi/4)),by+R),stroke('#8A3214',2.2,.35)) for j in range(4)]; cv.restore(); st=.5+.5*math.sin(t*5.2); q=xform(shade_of('s2' if st>.5 else 's3',hm),1,1,0,0,0); px,py=fx-ux*R*1.62,fy-uy*R*1.62; [(c.save(),c.translate(px,py+8),c.rotate(15+1.6*math.sin(t*5.2))) for c in (cv,lt)]; b=xform(shade_of('s3',hm),1,1,0,0); lt.drawPath(b,fill('#000000')); lt.restore(); cv.drawPath(b,skia.Paint(AntiAlias=True,Shader=lin((0,-hm),(0,0),['#3A150C','#0C0403']))); B.rim(cv,b,'#FFD9A8',.95,7,-3,3.); cv.restore(); a1_=[(px+hm*.22,py-hm*.70),(px+hm*.33,py-hm*.60),(bx-R*.90,by-R*.22)]; ar=spline(a1_,False,1.); lt.drawPath(ar,stroke('#000000',hm*.058)); cv.drawPath(ar,stroke('#1A0906',hm*.058)); cv.drawPath(ar,stroke('#FFD9A8',hm*.012,.6))
        r=R_(4); [lt.drawCircle(bx+(r.rand()-.5)*R*5+20*math.sin(t+i),(by-R*3*((t*.12+r.rand())%1))+R,1.2+2.6*r.rand(),fill('#FFC27A',.6*r.rand())) for i in range(46)]; head_(B,S,p,t,t1,W*.075 if B.tall else W*.06,H*(.215 if B.tall else .29),200 if B.tall else 170,'l',W*(.86 if B.tall else .5)); return done(B,S,room(B,t,by,.9*br,bx/W,seed=25,soft_=500.),.5,.6)
    return paint
# ================================================================ people and media
@pic('videos, social media, phones, many people show the same, what is seen everywhere','a wall of upright screens in the dark, on each a small moving picture; the words run over all of them at once',least=3.0,group='dad',snd=(('words','click-tap-soft',.0,-7.),),words=(['muuqaallo','badan','dhammaad'],(13,1,3)),kicker=('',22))
def shaashado(B,p):
    O.use(B.W,B.H); Cam=O.bow.Cam; W,H,C=B.W,B.H,B.T; V=p.o['words']; T=p.Ts('words',.25,.75); L=p.end-p.t0+1.4; RR=4.6; smp=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; lf=t-p.t0; k=P(t,p.t0,L,SOFT); cam=Cam((mix(-.35,.30,k),mix(.18,-.05,k),mix(.9,-.75,P(t,p.t0,L*.9,bez(.35,0,.35,1)))),(0,0,RR-.4),52 if B.tall else 46,W/2,H/2); it=[]
        for c in range(-3,4) if B.tall else range(-6,7):
            for r in range(-3,4):
                th=c*.268; off=((lf*.10*(1 if c%2 else -1)) if c else 0.); it.append((RR*math.sin(th),(r+(.5 if c%2 else 0))*1.98+off,RR*math.cos(th),-th,(c*3+r*2)%8,abs(c)+abs(r)*.7,c*7+r*3))
        it.sort(key=lambda q:-math.hypot(q[0],q[2])); say=P(t,T[0]-.15,.7,SOFT)
        for x,y,z,ry,n,ds,sd in it:
            c_,s_=math.cos(ry),math.sin(ry); w_,h_=1.09,1.94; q=np.array([[x-c_*w_/2,y+h_/2,z-s_*w_/2],[x+c_*w_/2,y+h_/2,z+s_*w_/2],[x+c_*w_/2,y-h_/2,z+s_*w_/2],[x-c_*w_/2,y-h_/2,z-s_*w_/2]]); pq,zz=cam(q)
            if pq[:,0].max()<-20 or pq[:,0].min()>W+20 or pq[:,1].max()<-20 or pq[:,1].min()>H+20: continue
            o=P(t,p.t0-.1+ds*.13,1.0,SOFT)
            if o<=0: continue
            mid=ds<.2; al=o*(1. if mid else mix(.42,.82,say)); M=cv2.getPerspectiveTransform(np.float32([[0,0],[TWD,0],[TWD,THD],[0,THD]]),np.float32(pq)); R=rr(0,0,TWD,THD,34); cv.save(); cv.concat(skia.Matrix.MakeAll(*[float(v) for v in M.flatten()])); cv.drawRRect(R,fill('#000000',.5*o,MaskFilter=bmask(24))); cv.save(); cv.clipRRect(R,True); cv.drawRect(skia.Rect.MakeWH(TWD,THD),fill('#0A0504')); cv.drawImage(tile(n),0,0,smp,skia.Paint(Alphaf=al)); pg=((lf*.09+sd*.137)%1); cv.drawRRect(rr(30,730,TWD-60,7,3.5),fill('#FFFFFF',.35*al)); cv.drawRRect(rr(30,730,max(8,(TWD-60)*pg),7,3.5),fill('#FFFFFF',.95*al))
            for i,(s,t0) in enumerate(zip(V,T)):
                kk=P(t,t0-.05+ds*.03,.45,ENTER)
                if kk<=0: continue
                hot=i==len(V)-1; sz=fit(s,UB,54,TWD-(150 if not hot else 124)); yb=612+(i-(len(V)-3))*56-56*(3-len(V))*0; hot and cv.drawRRect(rr(28,yb-42,(tw(s,UB,sz)+34)*kk,58,15),fill(C.glow,kk)); cv.drawPath(tpath(s,UB,sz,45 if hot else 32,yb+(1-kk)*14,'l'),fill('#1C0C07' if hot else '#FFFFFF',kk*(1. if mid else .92)))
            cv.restore(); cv.drawRRect(R,stroke('#FFE9CC' if mid else C.glow,5. if mid else 2.5,(.95 if mid else .35)*o)); cv.restore()
            if mid: lt.save(); lt.concat(skia.Matrix.MakeAll(*[float(v) for v in M.flatten()])); lt.drawRRect(R,stroke(C.glow,16,.42*o)); lt.restore()
        cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=rad((W/2,H/2),max(W,H)*.66,[('#080303',0.),('#080303',.10),('#080303',.80)],[0,.5,1]))); p.o['kicker'] and (cv.drawRect(skia.Rect.MakeWH(W,H*.24),skia.Paint(Shader=lin((0,0),(0,H*.24),[('#080303',.97),('#080303',.84),('#080303',0.)],[0,.55,1]))),B.lab(S,p.o['kicker'],W/2,H*.105,t,p.t0+.5,46,'c',None,W*.8)); return done(B,S,room(B,t,H*.5,.75,.5,seed=21),.35,.45)
    return paint
@pic('to influence others, one lights the other, a good word, knowledge that is passed on, hope in the dark','a match is struck and lights candle after candle; the row burns, the words stand above',least=3.0,group='ilays',snd=lambda S,p,e,F:S('foley-paper-slide',p.t0+.5,db=-9.),word=('ifiya',14),line=('',26),kicker=('',22))
def shumac(B,p):
    W,H,C=B.W,B.H,B.T; n=5 if B.tall else 9; t1=p.T('word',.45); t0=p.t0+.55; dt=max(.18,min(.42,(p.end-t0-1.3)/n)); fy=H*(.735 if B.tall else .82); X=[W*(.12+.76*i/(n-1)) for i in range(n)]; r=R_(3); hs=[H*(.115 if B.tall else .20)*(.78+.5*r.rand()) for _ in range(n)]; cw=W*(.056 if B.tall else .030)
    def flame(cv,lt,x,y,s,t,ph,a):
        if a<=0: return
        s*=a; sw=.10*math.sin(t*7+ph)+.06*math.sin(t*13+ph*2); f=lambda k:(lambda q:(q.moveTo(x,y),q.cubicTo(x-s*.62*k,y-s*.10,x-s*.46*k+sw*s,y-s*.95*k,x+sw*s*1.6,y-s*1.9*k),q.cubicTo(x+s*.46*k+sw*s,y-s*.95*k,x+s*.62*k,y-s*.10,x,y),q.close(),q)[-1])(skia.Path()); lt.drawCircle(x,y-s*.8,s*6.4,skia.Paint(Shader=rad((x,y-s*.8),s*6.4,[(C.glow,.46),(C.glow,.13),(C.glow,0.)],[0,.35,1]))); cv.drawPath(f(1.),skia.Paint(AntiAlias=True,Shader=lin((0,y),(0,y-s*1.9),[(C.glow,.75),('#FFC46A',1.),('#FFF3D8',1.),('#FFD28A',.6)],[0,.25,.6,1]))); cv.drawPath(f(.55),fill('#FFFDF4',.9)); lt.drawPath(f(1.),fill('#FFB35A',.5))
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0; cv.drawRect(skia.Rect.MakeLTRB(0,fy,W,H),skia.Paint(Shader=lin((0,fy),(0,H),['#2A0E07','#0E0504'])))
        for i,(x,h) in enumerate(zip(X,hs)):
            t_=t0+i*dt; on_=P(t,t_,.45,ENTER); cv.drawRRect(rr(x-cw/2,fy-h,cw,h+10,cw*.16),skia.Paint(AntiAlias=True,Shader=lin((0,fy-h),(0,fy),[cmixs('#4A2A1C','#FFE2B8',.25+.75*on_),cmixs('#2A120A','#C8622E',.15+.75*on_),'#1A0906'],[0,.35,1]))); cv.drawOval(skia.Rect.MakeLTRB(x-cw/2,fy-h-cw*.12,x+cw/2,fy-h+cw*.12),fill(cmixs('#5A3424','#FFF3DC',on_))); cv.drawLine(x,fy-h,x,fy-h-cw*.32,stroke('#1A0906',4.)); flame(cv,lt,x,fy-h-cw*.20,cw*.74,t,i*1.7,on_); cv.drawRect(skia.Rect.MakeLTRB(x-cw/2,fy+6,x+cw/2,fy+6+h*.6),skia.Paint(Shader=lin((0,fy),(0,fy+h*.6),[('#FFC98A',.22*on_),('#FFC98A',0.)])))
        q=clamp((t-t0+.05)/(dt*(n-1)+.01)); e=P(t,p.t0,.5,ENTER)*(1-P(t,t0+dt*(n-1)+.25,.5,SOFT)); i=min(n-2,int(q*(n-1))); f=SOFT(clamp(q*(n-1)-i)); mx=mix(X[i],X[i+1],f); my=fy-mix(hs[i],hs[i+1],f)-cw*.34-30*math.sin(math.pi*f)
        if e>0: a=(mx+6,my+4); b=(mx+W*(.20 if B.tall else .10),my-H*.075); cv.drawLine(*a,*b,stroke('#E9C79A',11,e)); cv.drawLine(*a,mix(a[0],b[0],.12),mix(a[1],b[1],.12),stroke('#1A0906',11,e)); flame(cv,lt,a[0],a[1],cw*.62,t,9.,e)
        head_(B,S,p,t,t1,W/2,H*(.265 if B.tall else .30),210 if B.tall else 176); return done(B,S,room(B,t,fy-60,.55+.6*clamp(q),.5,seed=31,soft_=300.),.5,.65)
    return paint
@pic('a chance, a decision, a new beginning, to dare the first step, a way out','a door opens in the dark, orange light falls out over the floor, somebody walks towards it',least=2.8,group='ilays',snd=(('word','foley-wood-slide',-.5,-7.),),word=('fursad',14),line=('',24),kicker=('',22))
def albaab(B,p):
    W,H,C=B.W,B.H,B.T; t1=max(p.t0+.8,p.T('word',.35)); fy=H*(.725 if B.tall else .83); dw,dh=(W*.30,H*.285) if B.tall else (W*.125,H*.50); cx=W*(.5 if B.tall else .66)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; o=P(t,t1-.65,1.5,bez(.35,.0,.2,1.)); u=t-p.t0; z=1+.05*P(t,p.t0,p.end-p.t0+1.2,SOFT); [ (c.translate(cx,fy),c.scale(z,z),c.translate(-cx,-fy)) for c in (cv,lt)]; x0,x1,y0=cx-dw/2,cx+dw/2,fy-dh; cv.drawRect(skia.Rect.MakeLTRB(-90,fy,W+90,H+90),skia.Paint(Shader=lin((0,fy),(0,H),['#1C0A06','#090403'])))
        g=.10+.90*o; cv.drawRect(skia.Rect.MakeLTRB(x0,y0,x1,fy),skia.Paint(Shader=lin((0,y0),(0,fy),[cmixs('#1A0906','#FFF1D6',o),cmixs('#1A0906','#FFC47C',o),cmixs('#1A0906',C.glow,o)],[0,.5,1]))); lt.drawRect(skia.Rect.MakeLTRB(x0,y0,x1,fy),fill('#FFB35A',.45*o)); lt.drawCircle(cx,fy-dh*.5,dh*1.35,skia.Paint(Shader=rad((cx,fy-dh*.5),dh*1.35,[(C.glow,.50*o),(C.glow,.14*o),(C.glow,0.)],[0,.4,1]))); sp=mix(.02,1.,o); fl=poly([(x0,fy),(mix(x0,x1,sp),fy),(mix(x0,x1,sp)+dw*1.15*sp,H+60),(x0-dw*1.15,H+60)],True); cv.drawPath(fl,skia.Paint(AntiAlias=True,Shader=lin((0,fy),(0,H),[('#FFC47C',.78*o),(C.glow,.30*o),(C.glow,0.)],[0,.4,1]),MaskFilter=bmask(9)))
        a=o*1.22; ex=x1-dw*math.cos(a)*1.; sk_=dh*.10*math.sin(a); d=poly([(x1,y0),(ex,y0-sk_),(ex,fy+sk_*1.2),(x1,fy)],True); cv.drawPath(d,skia.Paint(AntiAlias=True,Shader=lin((ex,0),(x1,0),['#4A1C0E','#220D07']))); [cv.drawPath(poly([(mix(ex,x1,.16),mix(y0-sk_,y0,.16)+dh*q0),(mix(ex,x1,.84),mix(y0-sk_,y0,.84)+dh*q0),(mix(ex,x1,.84),mix(y0-sk_,y0,.84)+dh*q1),(mix(ex,x1,.16),mix(y0-sk_,y0,.16)+dh*q1)],True),stroke('#8A3A1C',2.6,.8)) for q0,q1 in ((.07,.46),(.54,.93))]; cv.drawCircle(mix(ex,x1,.10),fy-dh*.47,6,fill('#FFD08A')); cv.drawLine(ex,y0-sk_,ex,fy+sk_*1.2,stroke('#FFD9A8',3.,.8*o)); cv.drawPath(poly([(x0-12,fy),(x0-12,y0-12),(x1+12,y0-12),(x1+12,fy)]),stroke('#5A2412',12)); cv.drawPath(poly([(x0-4,fy),(x0-4,y0-4),(x1+4,y0-4),(x1+4,fy)]),stroke('#FFC98A',2.4,.85*o+.1))
        k=P(t,t1-.1,max(1.8,p.end-t1),SOFT); hh=dh*mix(.92,.66,k); my=mix(fy+(H-fy)*(.62 if B.tall else .55),fy+(H-fy)*.10,k); mx=cx-dw*.10+4*math.sin(t*5.); q=xform(shade_of('m1',hh),1,1,mx,my+3*abs(math.sin(t*5.))); cv.drawPath(poly([(mx-hh*.10,my),(mx+hh*.10,my),(mx+hh*.30,my+hh*.8),(mx-hh*.34,my+hh*.8)],True),fill('#050202',.55*o,MaskFilter=bmask(12))); lt.drawPath(q,fill('#000000',.92)); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((0,my-hh),(0,my),['#2A0F08','#080303']))); B.rim(cv,q,'#FFD9A8',.9*o,5,-6,2.6); B.rim(cv,q,'#FFD9A8',.7*o,-5,-6,2.6)
        head_(B,S,p,t,t1,W/2 if B.tall else W*.06,H*(.235 if B.tall else .46),210 if B.tall else 180,'c' if B.tall else 'l',W*(.86 if B.tall else .44)); return done(B,S,room(B,t,fy-dh*.4,.35+.75*o,cx/W,seed=35,soft_=400.),.5,.6)
    return paint
# ================================================================ words
@pic('one strong word, a command, a promise to oneself, the point of it all','one word fills the picture; light goes through its letters from left to right, sparks rise',least=2.4,group='eray',snd=(('word','stone-touch',.05,-6.),),word=('BILOW',14),line=('',26),kicker=('',24))
def eray(B,p):
    W,H,C=B.W,B.H,B.T; t1=p.T('word',.25); wd=p.o['word']; L_=wd.split() if B.tall and ' ' in wd else [wd]; zs=[fit(q,UB,300 if B.tall else 330,W*.88) for q in L_]; hh=sum(z*.98 for z in zs); y0=H*(.47 if B.tall else .52)-hh/2; r=R_(8); sp=[(r.rand(),r.rand(),r.rand(),r.rand()) for _ in range(80)]
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; y=y0; g=(t-t1+.1)/1.7; X=mix(-W*.3,W*1.35,SOFT(clamp(g)))
        for a_,b,c,d in sp: q=(t*(.09+.12*b)+a_)%1; lt.drawCircle(W*c+30*math.sin(t*.7+a_*20),H*(1.02-q*.95),1.4+3.4*d*(1-q),fill('#FFC27A',.8*math.sin(math.pi*q)))
        for i,(q,z) in enumerate(zip(L_,zs)):
            y+=z*.98; o=P(t,t1-.25+.22*i,.7,ENTER)
            if o<=0: continue
            pa=tpath(q,UB,z,W/2,y-z*.12+(1-o)*30,'c',-.02); cv.drawPath(pa,fill('#050202',.6*o,MaskFilter=bmask(28))); cv.drawPath(pa,skia.Paint(AntiAlias=True,Alphaf=o,Shader=lin((0,y-z*.86),(0,y-z*.12),['#FFE9CC',C.glow,'#B8481C'],[0,.62,1]))); cv.drawPath(pa,stroke('#FFD9A8',2.,.45*o)); cv.save(); cv.clipPath(pa,True); cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=lin((X-230,0),(X+230,120),[('#FFFFFF',0.),('#FFFFFF',.95),('#FFFFFF',0.)]))); cv.restore(); lt.save(); lt.clipRect(skia.Rect.MakeLTRB(X-240,0,X+240,H)); lt.drawPath(pa,fill('#FFC27A',.55*o)); lt.restore(); lt.drawPath(pa,fill(C.glow,.14*o))
        p.o['kicker'] and B.lab(S,p.o['kicker'],W/2,y0-24,t,p.t0+.3,42,'c'); p.o['line'] and B.lab(S,p.o['line'],W/2,y+66,t,p.T('line',.6),46,'c',None,W*.84); return done(B,S,room(B,t,y0+hh*.6,1.05,.5,seed=41,soft_=600.),.5,.6)
    return paint
@pic('a list: habits, rules, advice, things to do, first second third','lines of light with numbers; on each word a line catches fire and its word comes up large',least=3.0,group='eray',snd=(('items','click-rocker-soft',.0,-7.),),items=(['Hurdo','Cunto','Jimicsi'],(18,2,5)),word=('',18))
def liis(B,p):
    W,H,C=B.W,B.H,B.T; V=p.o['items']; n=len(V); T=p.Ts('items',.10,.80); y0,y1=(H*(.30 if p.o['word'] else .24),H*(.72 if n>3 else .66)) if B.tall else (H*(.33 if p.o['word'] else .21),H*.765); st=(y1-y0)/max(1,n-1) if n>1 else 0; x0=W*(.075 if B.tall else .16); x1=W*(.925 if B.tall else .84)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; cur=max([i for i in range(n) if t>=T[i]-.1] or [-1])
        for i,(q,t_) in enumerate(zip(V,T)):
            y=y0+i*st; e=P(t,p.t0+.15+.12*i,.8,ENTER); on_=P(t,t_-.1,.55,ENTER); hot=on_*(1. if i==cur else mix(.62,1.,1-P(t,T[min(n-1,i+1)],.6,SOFT)) if i<n-1 else 1.); xe=mix(x0,x1,max(.0,e*.25+.75*on_) if e>0 else 0); y_=y+34
            if e<=0: continue
            cv.drawLine(x0,y_,x1,y_,stroke('#5A2412',2.6,.7*e)); on_>0 and (cv.drawLine(x0,y_,mix(x0,x1,on_),y_,stroke(cmixs('#B8582E','#FFD9A8',hot),4.5)),lt.drawLine(x0,y_,mix(x0,x1,on_),y_,stroke(C.glow,7,.42*hot)),lt.drawCircle(mix(x0,x1,on_),y_,10,fill('#FFE9CC',.9*(on_<1)))); z=min(118 if B.tall else 100,st*.56 if n>1 else 130); cv.drawPath(tpath(str(i+1),UB,z*.52,x0,y,'l'),fill(cmixs('#7A3A20',C.glow,hot),e)); B.big(S,q,x0+z*.92,y,z,t,t_,x1-x0-z,'l',col=cmixs('#C89A7C','#FFFFFF',hot))
        p.o['word'] and B.big(S,p.o['word'],x0,H*(.165 if B.tall else .19),116 if B.tall else 96,t,p.t0+.3,W*.84,'l',grad=('#FFFDF8',C.acc)); return done(B,S,room(B,t,mix(y0,y1,(max(cur,0)+.5)/n),1.,.35,seed=45,soft_=520.),.5,.5)
    return paint
@pic('two choices, two kinds of people, before and after, darkness and light, wrong and right','two lamps hang side by side; one goes out over its word, the other begins to shine over the other word',least=2.8,group='kala',snd=(('good','click-rocker-soft',.0,-6.),),bad=('shalay',14),good=('berri',14),kicker=('',22))
def kala(B,p):
    W,H,C=B.W,B.H,B.T; t0,t1=p.t0+.35,max(p.t0+1.2,p.T('good',.58)); X=(W*.27,W*.73) if B.tall else (W*.31,W*.69); ly=H*(.34 if B.tall else .33); fy=H*(.665 if B.tall else .80); s=1.5 if B.tall else 1.35
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0; cv.drawRect(skia.Rect.MakeLTRB(0,fy,W,H),skia.Paint(Shader=lin((0,fy),(0,H),['#1C0A06','#080303'])))
        for i,x in enumerate(X):
            b=P(t,t1-.1,.8,SOFT); li=(.85*(1-b)+.06)*P(t,t0-.2,.5) if i==0 else b*(.96+.04*math.sin(t*21)*(t<t1+.6)); sw=2.2*math.sin(t*1.1+i*2)*math.exp(-u*.1); cv.save(); lt.save(); [(c.translate(x,-20),c.rotate(sw),c.translate(-x,20)) for c in (cv,lt)]; cv.drawLine(x,-40,x,ly-70*s,stroke(cmixs('#2A120A','#FFD9A8',.4*li),4.)); cv.drawPath(poly([(x-60*s,ly+10*s),(x+60*s,ly+10*s),(x+W*(.21 if B.tall else .13),fy),(x-W*(.21 if B.tall else .13),fy)],True),skia.Paint(AntiAlias=True,Shader=lin((0,ly),(0,fy),[('#FFD9A8',.42*li),(C.glow,.15*li),(C.glow,.05*li)],[0,.5,1]),MaskFilter=bmask(16))); sh=poly([(x-74*s,ly+10*s),(x-46*s,ly-30*s),(x-16*s,ly-40*s),(x-12*s,ly-72*s),(x+12*s,ly-72*s),(x+16*s,ly-40*s),(x+46*s,ly-30*s),(x+74*s,ly+10*s),(x+30*s,ly+26*s),(x-30*s,ly+26*s)],True); cv.drawPath(sh,skia.Paint(AntiAlias=True,Shader=lin((0,ly-60*s),(0,ly+26*s),[cmixs('#2A120A','#FFF4DC',li),cmixs('#1A0906','#FFC27A',li)]))); lt.drawPath(sh,fill('#FFB35A',.45*li)); lt.drawCircle(x,ly,170*s,skia.Paint(Shader=rad((x,ly),170*s,[(C.glow,.60*li),(C.glow,.15*li),(C.glow,0.)],[0,.4,1]))); cv.restore(); lt.restore(); lt.save(); lt.translate(x,fy+18); lt.scale(1,.22); lt.drawCircle(0,0,W*(.23 if B.tall else .14),skia.Paint(Shader=rad((0,0),W*(.23 if B.tall else .14),[(C.glow,.42*li),(C.glow,.12*li),(C.glow,0.)],[0,.5,1]))); lt.restore(); wd=(p.o['bad'],p.o['good'])[i]; B.big(S,wd,x,fy-H*(.060 if B.tall else .09),104 if B.tall else 112,t,(t0,t1)[i],W*(.42 if B.tall else .32),col=cmixs('#8A6A5A','#FFFFFF',li) if i==0 else '#FFFFFF')
        p.o['kicker'] and B.lab(S,p.o['kicker'],W/2,H*.12,t,p.t0+.3,44,'c'); return done(B,S,room(B,t,fy,.45,.5,seed=49,soft_=60.),.5,.65)
    return paint
@pic('a saying, a quotation, a sentence to remember, the message of the film','a sentence is written large, word after word, as it is said; the words that count burn',least=3.0,group='eray',text=('Haddii aad bilowdo, waad gaari doontaa.',90),hot=('bilowdo',24),name=('',26))
def oraah(B,p):
    W,H,C=B.W,B.H,B.T; ws=p.o['text'].split(); mw=W*(.85 if B.tall else .74); x0=W*(.075 if B.tall else .13); z=132. if B.tall else 112.
    def br(z):
        L=[[]]
        for w in ws:
            if L[-1] and tw(' '.join(L[-1]+[w]),UB,z)>mw: L.append([])
            L[-1].append(w)
        return L
    while (len(br(z))*z*1.14>H*(.50 if B.tall else .62) or max(tw(w,UB,z) for w in ws)>mw) and z>40: z-=4
    L=br(z); a,b=max(p.t0+.25,p.lo-.4),min(p.b-.2,p.end-.7); n=len(ws); W_=[w for w in B.F.words if p.a-.05<=w['a']<=p.b+.05]; T=[W_[i]['a'] for i in range(n)] if len(W_)==n else [a+(b-a)*i/max(1,n-1) for i in range(n)]; T=[max(p.t0+.2,x) for x in T]; hot={norm(w) for w in p.o['hot'].split()}; y0=H*(.46 if B.tall else .52)-(len(L)-1)*z*1.14/2+z*.3
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; i=0; cv.drawPath(tpath('“',UB,z*2.6,x0-z*.10,y0+z*.62,'l'),fill(C.glow,.16*P(t,p.t0,.8)))
        for j,l in enumerate(L):
            x=x0; y=y0+j*z*1.14
            for w in l:
                h_=norm(w) in hot; k=P(t,T[i]-.08,.5,ENTER); i+=1; ww=tw(w,UB,z)
                if k>0: q=tpath(w,UB,z,x,y+(1-k)*26,'l'); cv.drawPath(q,skia.Paint(AntiAlias=True,Alphaf=k,Shader=lin((0,y-z*.8),(0,y),['#FFE2B4',C.glow])) if h_ else fill('#FFFFFF',k)); h_ and lt.drawPath(q,fill(C.glow,.30*k)); f=math.exp(-max(0.,t-T[i-1])*4); lt.drawPath(q,fill('#FFC27A',.35*f*k))
                x+=ww+tw(' ',UB,z)*1.0
        y=y0+(len(L)-1)*z*1.14+z*.72; k=P(t,T[-1]+.2,.8,SOFT)
        if p.o['name']: cv.drawLine(x0,y,x0+110*k,y,stroke(C.glow,6)); B.lab(S,p.o['name'],x0+134,y+14,t,T[-1]+.3,38,'l')
        return done(B,S,room(B,t,H*.55,.9,.3,seed=53,soft_=600.),.5,.5)
    return paint
# ================================================================ he is in the picture
@pic('the speaker himself with one strong word: his promise, his advice, his question','his picture stays below, a wave of light that moves with his voice is its upper edge; above it the word stands large in the dark',him=True,live=True,wet=LIVE,least=2.6,group='isaga',snd=(('word','stone-touch',.0,-8.),),word=('dhageyso',16),line=('',26),kicker=('',22))
def isaga(B,p):
    W,H,C=B.W,B.H,B.T; F=B.F; t1=p.T('word',.35); n=W//6+1; u=np.arange(n)*6.; fx,fy=F.face
    def paint(t):
        k=_live(B,p,t,1.25); S=B.sheet(); cv,lt=S.cv,S.lt; wv=wave(F,t,u/W)*np.exp(-((u-W/2)/(W*.42))**2)*W*.040*(.25+.75*k)
        if B.tall: edge=mix(-H*.06,H*.415,k)-wv; z=mix(1.,1.10,k); X=W/2-fx*z if k>.02 else 0.; X=clamp(X*k,W-W*z,0.); Y=mix(0.,H*.735-fy*z,k)
        else: edge=mix(-W*.06,W*.43,k)-np.interp(np.linspace(0,1,n),np.linspace(0,1,n),wv); z=mix(1.,1.06,k); X=mix(0.,W*.725-fx*z,k); Y=mix(0.,H*.52-fy*z,k); Y=clamp(Y,H-H*z,0.); X=max(X,W-W*z)
        a=_frame(B,t,k); im=skia.Image.fromarray(np.ascontiguousarray(np.dstack([a,np.full(a.shape[:2],255,np.uint8)])),colorType=skia.kBGRA_8888_ColorType); pt=[(float(x),float(y)) for x,y in zip(u,edge)] if B.tall else [(float(x),float(y)) for x,y in zip(edge,np.linspace(-6,H+6,n))]; cl=poly(pt+([(W+9,H+9),(-9,H+9)] if B.tall else [(W+9,H+9),(W+9,-9)]),True); cv.save(); cv.clipPath(cl,True); cv.translate(X,Y); cv.scale(z,z); cv.drawImage(im,0,0,skia.SamplingOptions(skia.CubicResampler.Mitchell())); cv.restore()
        if k>.01:
            cv.save(); cv.clipPath(cl,True); g=lin((0,H*.415),(0,H*.415+190),[('#120604',.70*k),('#120604',0.)]) if B.tall else lin((W*.43,0),(W*.43+230,0),[('#120604',.70*k),('#120604',0.)]); cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=g)); cv.restore(); pl=poly(pt); sh=lin((0,0),(W,0) if B.tall else (0,H),['#7A2A12',C.glow,'#FFE2B4',C.glow,'#7A2A12'],[0,.3,.5,.7,1]); lt.drawPath(pl,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=16,Shader=sh,Alphaf=.55*k)); cv.drawPath(pl,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=7,Shader=sh,Alphaf=min(1.,k*3))); cv.drawPath(pl,stroke('#FFFFFF',2.4,.85*k))
            if k>.6: al=1.; head_(B,S,p,t,max(t1,p.t0+.9),W/2 if B.tall else W*.055,H*(.255 if B.tall else .50),190 if B.tall else 150,'c' if B.tall else 'l',W*(.86 if B.tall else .31))
        return done(B,S,room(B,t,H*.42,1.*k,.5 if B.tall else .2,seed=57,soft_=500.),.45,.5)
    return paint
@pic('call to action: follow, share, write to us, start today','he speaks in a ring of light whose rays move with his voice; the words come below as glowing buttons',him=True,least=2.6,group='isaga',snd=(('lines','click-tap-medium',.0,-4.),),lines=(['Raac','La wadaag'],(18,1,3)),kicker=('',22))
def raac(B,p):
    W,H,C=B.W,B.H,B.T; F=B.F; V=p.o['lines']; n=len(V); T=p.Ts('lines',.25,.8); cx,cy,R=(W/2,H*.335,W*.255) if B.tall else (W*.29,H*.48,H*.255); hb=118 if B.tall else 112; ys=[H*.635+i*(hb+30) for i in range(n)] if B.tall else [H*.48+(i-(n-1)/2)*(hb+34) for i in range(n)]
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; e=P(t,p.t0,1.0,ENTER); v=talk(F,t)
        for i in range(120): an=i*math.pi/60; h=(.10+.18*v*(.5+.5*math.sin(i*.9+t*9))*(.6+.4*math.sin(i*.31-t*4))+.05*math.sin(i*.35-t*1.4))*R*e; a0,a1=R*1.10,R*1.10+max(4.,h); c=cmixs(C.glow,'#FFE2B4',.5+.5*math.sin(an*2+t*.6)); q=(cx+a0*math.cos(an),cy+a0*math.sin(an),cx+a1*math.cos(an),cy+a1*math.sin(an)); cv.drawLine(*q,stroke(c,R*.022,.95)); lt.drawLine(*q,stroke(c,R*.026,.35))
        cv.drawCircle(cx,cy,R*1.03,fill('#0A0504')); B.him(S,t,cx,cy,R,1.20); cv.drawCircle(cx,cy,R*1.015,stroke('#FFD9A8',4.,.95)); lt.drawCircle(cx,cy,R*1.015,stroke(C.glow,8,.4)); x=W/2 if B.tall else W*.70
        for q,t_,y in zip(V,T,ys): k=P(t,t_-.25,.7,EASE2); z=fit(q,UB,hb*.50,W*(.70 if B.tall else .34)); w_=max(tw(q,UB,z)+hb*1.0,W*(.52 if B.tall else .26)); pr=math.sin(math.pi*clamp((t-t_-.05)/.32))*.045; k>0 and (cv.save(),lt.save(),[(c.translate(x,y),c.scale(k*(1-pr),k*(1-pr))) for c in (cv,lt)],lt.drawRRect(rr(-w_/2,-hb/2,w_,hb,hb/2),fill(C.glow,.30)),cv.drawRRect(rr(-w_/2,-hb/2,w_,hb,hb/2),skia.Paint(AntiAlias=True,Shader=lin((-w_/2,0),(w_/2,0),['#FFD3A0',C.glow]))),cv.drawPath(tpath(q,UB,z,0,z*.36,'c'),fill('#1C0C07')),lt.drawPath(tpath(q,UB,z,0,z*.36,'c'),fill('#000000')),cv.restore(),lt.restore())
        p.o['kicker'] and B.lab(S,p.o['kicker'],x,ys[0]-hb/2-44,t,p.t0+.4,42,'c'); return done(B,S,room(B,t,cy,1.05,cx/W,seed=61,soft_=600.),.5,.6)
    return paint
EASE2=bez(.25,1.25,.4,1.)
SK.more='In oraah "text" is the sentence itself, "hot" its words that burn.'
