"""Sky Motion Reel: one sky, by day, at dawn and at night. What is said becomes a journey in it: a road, a rocket, a balloon, a kite, a bridge of planks, the moon, stars that find each other."""
from studio.side import *
from studio.skill import Skill
PJ,PS='plus-jakarta-sans-800-normal','plus-jakarta-sans-700-normal'
NAVY='#07104A'
_CL={}
def cloud_(seed=0):
    """a heap of cloud with a light top and a blue foot, as a picture"""
    if seed not in _CL:
        r=np.random.RandomState(40+seed); W,H=900,460; y,x=np.mgrid[0:H,0:W].astype(np.float32); m=np.zeros((H,W),np.float32); sh=np.zeros((H,W),np.float32); base=330
        for i in range(26): u=r.rand(); cx=130+640*u; R=(46+92*r.rand())*(1-1.1*(u-.5)**2*1.6); cy=base-R*.45-120*r.rand()*(1-(2*u-1)**2); d=np.hypot((x-cx),(y-cy))/R; k=np.clip(1.25-d,0,1); m=np.maximum(m,k); sh=np.maximum(sh,np.clip(1.1-np.hypot(x-cx+R*.25,y-cy+R*.40)/R,0,1))
        n=cv2.resize(tex.fb(256,sc=6,oc=5,seed=seed+3),(W,H),interpolation=cv2.INTER_CUBIC); m=np.clip((m+(n-.5)*.50)*2.1-.38,0,1)*np.clip((base+46-y+(n-.5)*70)/70,0,1); m=cv2.GaussianBlur(m,(0,0),3.2); s=np.clip(cv2.GaussianBlur(sh,(0,0),9)*1.15+(n-.5)*.35+(base-y)/base*.20,0,1)[...,None]; c=np.array([238,205,166],np.float32)*(1-s)+np.array([255,255,255],np.float32)*s; a=np.dstack([c,m*255]).clip(0,255).astype(np.uint8); _CL[seed]=skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType)
    return _CL[seed]
def cloud(cv,x,y,w,seed=0,a=1.,flip=False,col=None):
    im=cloud_(seed%5); h=w*460/900; p=skia.Paint(AntiAlias=True,Alphaf=clamp(a)); col and p.setColorFilter(skia.ColorFilters.Blend(C4(col[0],max(.004,col[1])).toColor(),skia.BlendMode.kSrcATop)); cv.save(); cv.translate(x,y); flip and cv.scale(-1,1); cv.drawImageRect(im,skia.Rect.MakeXYWH(-w/2,-h*.55,w,h),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear),p); cv.restore()
SKYOF=dict(dayax='night',xiddigo='night',meere='night',hillaac='storm',roob='storm',waaberi='dawn',kaydi='pale',dhagxan='pale',shimbiro='dawn',barashuud='pale')
def ground(B,S,t):
    C=B.T; W,H=B.W,B.H; cv=S.cv; k=SKYOF.get(B.p.n,'day'); d=t-B.p.t0; hu=C.hue
    if k=='night':
        for i in range(110): r=B.stars[i]; cv.drawCircle(r[0]*W,(r[1]*H*1.05+d*7*(.4+r[2]))%(H*1.05),1.2+2.6*r[2]**4,fill('#FFFFFF',(.30+.6*r[2])*(.70+.30*math.sin(t*(1+3*r[0])+i))))
        R=W*(1.05 if B.tall else .80); y=H+R*(.905 if B.tall else .90)-d*3; q=skia.Path(); q.addCircle(W/2,y,R); [cv.drawPath(q,stroke(c,w,a,MaskFilter=bmask(b))) for c,w,a,b in (('#1F6BFF',90,.55,44),('#35C8FF',34,.7,14))]; cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=rad((W/2,y),R,['#041038','#07208A','#1E6BFF','#8FE9FF'],[0,.93,.985,1.]))); return page(B,['#10176B','#0A0E52','#060838','#030420'],(.5,.55),1.15,'n')
    if k=='dawn':
        haze(cv,W*.5,H*.74,W*(1.0 if B.tall else .55),'#FFE3A8',.9); clouds(B,cv,t,.95,('#FFB48A',.20)); return page(B,['#FFE6BE','#FFC79C','#7FB4FF','#2F74F2'],(.5,.92),1.25 if not B.tall else 1.75,'d')
    if k=='storm':
        f=B.mood*0+getattr(B,'clear',lambda t:0.)(t); clouds(B,cv,t,.85,('#22305E',.62*(1-f)+.001)); g=page(B,[hu('#5B78B8'),hu('#3A5594'),hu('#263C74'),hu('#16254F')],(.5,.9),1.3,'s'); return g if f<=0 else g*(1-f)+page(B,DAY(C),(.5,1.0),1.35,'y')*f
    if k=='pale': [haze(cv,W*x+bob(t,i,26,.3),H*y,max(W,H)*r,hu('#BFE0FF'),.55) for i,(x,y,r) in enumerate(((.06,.16,.24),(.95,.34,.26),(.3,.98,.40),(.8,1.02,.36)))]; return page(B,['#FFFFFF','#FBFDFF','#F3F9FF',hu('#DCEEFF')],(.5,.3),1.2,'w')
    clouds(B,cv,t,.95); return page(B,DAY(C),(.5,1.0),1.35,'y')
def DAY(C): return [C.hue('#8FD0FF'),C.hue('#4FA8FF'),C.hue('#2F80FA'),C.hue('#1F5BEA')]
def clouds(B,cv,t,a=1.,col=None):
    W,H=B.W,B.H; d=t-B.p.t0; L=B.cl
    for i,(x,y,w,s,v) in enumerate(L): X=((x*W*1.5+v*t*15+W*.25)%(W*1.5))-W*.25; cloud(cv,X,y*H+d*9*v,w*max(W*(1. if B.tall else .62),700),s,a*(.55+.45*v),i%2,col)
def window(B,S,q,r_,k,t,front):
    cv=S.cv; a=min(1.,k*1.6)
    if not front: soft_(cv,q,26,38,.34*a,'#0A2A7A'); return
    if r_[4]>4: cv.drawPath(q,stroke('#FFFFFF',11,a))
def turn0(F,i): return (rise,1.05) if i%2==0 else (soft(22),1.0)
def rise(A,B,k):
    """the camera climbs through a cloud into the next sky"""
    H,W=A.shape[:2]; e=bez(.55,.0,.30,1.)(clamp(k)); n=int(H*.55*e); m=int(H*.55*(1-e)); a=np.empty_like(A); a[n:]=A[:H-n]; a[:n]=A[:1]; b=np.empty_like(B); b[:H-m]=B[m:]; b[H-m:]=B[-1:]; s=math.sin(math.pi*clamp(k)); v=int(46*s)|1; o=mix8(a,b,smooth((k-.30)/.4)); o=cv2.blur(o,(1,v)) if v>2 else o
    if s>.02: x=np.ascontiguousarray(np.dstack([o,np.full((H,W),255,np.uint8)])); sf,cv=on(x); [cloud(cv,W*(.15+.35*i),H*(-.45+1.9*e)+(i%2)*H*.16,W*(1.3 if H>W else .8),i,min(1,s*1.5),i%2) for i in range(4)]; sf.flushAndSubmit(); o=x[...,:3].copy()
    return o
SK=Skill('sky-motion','Sky Motion Reel','2D',(PS,PJ),'pill',accent='#1E5BFF',run=1,rs=1.,first=1.6,
  look='a sky by day, at dawn, in a storm and at night above the rim of the earth; soft clouds that pass; white and dark blue boards with blue icons; what is said becomes a journey: road, rocket, balloon, bridge, kite, moon, stars',
  good='motivation, goals, dreams, travel, new beginnings, projects, hope, encouragement',second=('#7A4BFF',),colours='the sky and its blue take your first colour',place=beside,into=LIVE,turn=over,turn0=turn0,ground=ground,window=window,test=beside_test,sub='pill',
  subs=lambda F:dict(bg='#FFFFFF',fg=NAVY,key=F.tint('#1E5BFF',0,.85),r=.5,a=.96))
pic=pics(SK); test=beside_test
def tone(F):
    a=F.tint('#1E5BFF',0,.85); return Tone(n='sky',bg=['#FFFFFF']*4,glow='#8FE9FF',ink=NAVY,acc=a,body=NAVY,warm='#FFFFFF',low=cmix(a,'#000000',.4),f=(PJ,PS),dark=False,caps=False,hue=lambda c:F.tint(c,0,.95))
_old=Side.__init__
def _init(s,F,p,k,mk):
    r=np.random.RandomState((F.sd+31*p.i)%(2**31)); s.stars=r.rand(110,3); s.cl=[(r.rand()/6+i/6,(.10,.80,.34,.93,.58,.99)[i]+.05*r.rand(),.45+.35*r.rand(),i,.5+.5*r.rand()) for i in range(6)]; _old(s,F,p,k,mk)
class Himilo(Side): __init__=_init
def sky(F,R,k): mk=beside(F,R,k); return mk_(mk,F,R[0],k)
def mk_(b,F,p,k):
    def mk(): mk.d=Himilo(F,p,k,mk); return Drawn(F,mk.d.film_)
    for n in ('him','live','back','L','prev','p','film','place'): setattr(mk,n,getattr(b,n))
    mk.y=lambda t:mix(1560. if F.tall else 1000.,p.lay['sub'][0],inn_(mk,t)) if not F.faceless else p.lay['sub'][0]; return mk
SK.place=sky
def ink(B): return '#FFFFFF' if SKYOF.get(B.p.n,'day') in('night','day','storm') else NAVY
def ac(B): return '#8FF0FF' if SKYOF.get(B.p.n,'day') in('night','storm') else '#FFE27A' if SKYOF.get(B.p.n,'day')=='day' else B.T.acc
def ttl(B,cv,x,A,t,t0,size=120,al='c',va='m',**k):
    h=k.pop('how','blur')
    if SKYOF.get(B.p.n,'day')=='day': c=B.T.hue('#1550D8'); f=lambda a:fill(c,a*.62,MaskFilter=bmask(24)); title(B,cv,x,A,t,t0,size,al,va,col=f,acc=f,how='grow',**k)
    return title(B,cv,x,A,t,t0,size,al,va,col=ink(B),acc=ac(B),how=h,**k)
def tile(B,cv,ic,x,y,s,k=1.,c=None):
    if k<=.01: return
    c=c or B.T.acc; cv.save(); cv.translate(x,y); cv.scale(k,k); q=rrp(-s/2,-s/2,s,s,s*.27); soft_(cv,q,s*.09,s*.10,.34,c); cv.drawPath(q,vgrad(-s/2,s/2,[cmix(c,'#FFFFFF',.42),c,cmix(c,'#000000',.22)],[0,.55,1])); cv.save(); cv.clipPath(q,True); cv.drawPath(rrp(-s*.46,-s*.47,s*.92,s*.44,s*.22),vgrad(-s*.47,0,[('#FFFFFF',.55),('#FFFFFF',.02)])); cv.restore(); cv.drawPath(q,stroke('#FFFFFF',s*.018,.55)); ico(cv,ic,0,0,s*.56,'#FFFFFF',2.,1.); cv.restore()
def board(B,cv,txt,x,y,z,k,ic=None,dark=False,A=None,mw=700,al='c'):
    """a small white (or dark blue) board with an icon and a word"""
    if k<=.01: return 0
    zz=fit(txt,PS,z,mw-(z*2.4 if ic else 0)-z*1.2); w=tw(txt,PS,zz)+z*1.2+(z*1.9 if ic else 0); h=z*2.15; x=clamp(x,A.x+w/2,A.x1-w/2) if A else x; cv.save(); cv.translate(x,y); cv.scale(k,k); q=rrp(-w/2,-h/2,w,h,h*.30); soft_(cv,q,14,20,.24,'#0A2A7A'); cv.drawPath(q,fill(NAVY if dark else '#FFFFFF')); ic and tile(B,cv,ic,-w/2+z*1.18,0,z*1.45); put_(cv,txt,PS,zz,-w/2+z*.6+(z*1.65 if ic else 0),zz*.35,'#FFFFFF' if dark else NAVY,'l'); cv.restore(); return w
def man(cv,x,y,h,t,col,a=1.,win=0.):
    if a<=0: return
    s=h/100.; sw=math.sin(t*10)*24 if t else 9; w=11*s; cv.save(); cv.translate(x,y)
    for d in (sw,-sw): r=math.radians(d); cv.drawLine(0,-44*s,40*s*math.sin(r),-w*.5+min(0,-44*s+40*s*math.cos(r)+4*s),stroke(col,w,a))
    cv.drawLine(0,-44*s,0,-70*s,stroke(col,w*1.6,a))
    for d in (-sw,sw): r=math.radians(mix(d*1.2,150*(1 if d>0 else -1),win)); cv.drawLine(0,-71*s,28*s*math.sin(r),-71*s+28*s*math.cos(r),stroke(col,w*.8,a))
    cv.drawCircle(0,-89*s,11*s,fill(col,a)); cv.restore()
def flag(cv,x,y,h,k,t,col,pole='#FFFFFF'):
    if k<=0: return
    cv.drawLine(x,y,x,y-h*k,stroke(pole,h*.05)); w=h*.55; g=skia.Path(); Y=y-h*k; g.moveTo(x,Y); g.cubicTo(x+w*.35,Y-h*.05+bob(t,1,h*.03,4),x+w*.65,Y+h*.09+bob(t,2,h*.03,4),x+w,Y+h*.03); g.lineTo(x+w*.86,Y+h*.18); g.lineTo(x+w,Y+h*.34); g.cubicTo(x+w*.65,Y+h*.40+bob(t,2,h*.03,4),x+w*.35,Y+h*.27+bob(t,1,h*.03,4),x,Y+h*.33); g.close(); cv.drawPath(g,fill(col))
# ================================================================ by day
@pic('a goal, the way to it, what stands beside the way, step after step','a white road runs up into the sky to a flag; somebody walks on it, boards with words stand left and right',least=2.9,goal=('Hadafkaaga',18),stops=(['Qorshe','Shaqo'],(14,0,3)),icons=(['clipboard-list','target','flame'],(18,0,3)),title=('',26),group='go',snd=(('goal','foley-wood-touch',.0,-8.),))
def waddo(B,p):
    A=B.A; hd=None
    if p.o['title']: a,A=A.cut(.16,.02,False); hd=(a,p.T('title',.1))
    t1=p.T('goal',.75); st=p.o['stops']; T_=p.Ts('stops',.22,.62) if st else []; I=p.o['icons']; yt,yb=A.y+A.h*.30,A.y1+A.h*.06; cx=A.cx; w0,w1=min(A.w*.05,60),min(A.w*.46,A.h*.62); z=min(A.w*.045,A.h*.055,46); X=lambda u,s:cx+s*mix(w1,w0,u); Y=lambda u:yb+(yt-yb)*u
    def paint(S,t):
        cv=S.cv; C=B.T; hd and ttl(B,cv,p.o['title'],hd[0],t,hd[1],100); g=P(t,B.t0+.02,1.0,EASY); cloud(cv,cx-w1*.9,yb-A.h*.05,w1*1.6,1,g); cloud(cv,cx+w1*.95,yb-A.h*.02,w1*1.5,2,g,True); q=poly([(X(0,-1),yb),(X(g,-1),Y(g)),(X(g,1),Y(g)),(X(0,1),yb)],True); cv.drawPath(q,vgrad(yt,yb,[('#FFFFFF',1.),('#EAF5FF',.98),('#CFE8FF',.90)])); [cv.drawLine(X(0,s),yb,X(g,s),Y(g),stroke(C.acc,5,.55)) for s in (-1,1)]
        for i in range(14):
            u0=((i/14.+t*.030)%1.); u=1-(1-u0)**2.1; v=1-(1-min(1,u0+.030))**2.1
            if v<g: wd=mix(w1,w0,u)*.050; cv.drawPath(poly([(cx-wd,Y(u)),(cx-mix(w1,w0,v)*.050,Y(v)),(cx+mix(w1,w0,v)*.050,Y(v)),(cx+wd,Y(u))],True),fill(C.acc,.85))
        e=P(t,B.t0+.5,.6,POP); H_=A.h*.20; flag(cv,cx,yt+4,H_,e,t,C.acc if B.mood%2==0 else '#FFC83D'); ks=np.interp(t,[B.t0+.45]+list(T_)+[max(t1,(T_[-1] if T_ else 0)+.3)],[.10]+[.24+.24*i for i in range(len(T_))]+[.93]); te=max(t1,(T_[-1] if T_ else 0)+.3); h=A.h*mix(.26,.085,ks)
        for i,w in enumerate(st): s=-1 if i%2==0 else 1; u=.34+.24*i; board(B,cv,w,X(u,s)+s*A.w*.13,Y(u)-z,z,P(t,T_[i]-.1,.55,POP),I[i] if i<len(I) else None,False,A,A.w*.46)
        man(cv,cx,Y(ks),h,t if B.t0+.45<t<te else 0.,NAVY,P(t,B.t0+.35,.3),P(t,te+.05,.4)); board(B,cv,p.o['goal'],cx,yt-H_-z*1.4,z*1.25,P(t,t1-.05,.55,POP),None,True,A,A.w*.9)
    return paint
@pic('a start, growth, something takes off, business grows fast, energy','a rocket trembles, lights its fire and flies up through the clouds; the word stands in its trail',least=2.6,word=('Bilow',14),label=('',24),group='go',snd=lambda S,p,e,F:S.air(e.get('word',p.t0+1.)-.1,e.get('word',p.t0+1.)+1.5,db=-7.))
def gantaal(B,p):
    A=B.A; g,b=(A.cut(.42,.03,True) if A.wide else A.cut(.72)); t1=p.T('word',.4); h=min(g.h*.60,g.w*.95)
    def paint(S,t):
        cv=S.cv; C=B.T; u=t-t1; on_=clamp(u/.25); up_=0 if u<0 else min(1.,u/2.2)**1.9; y0=g.y1-h*.20; y=mix(y0,g.y+h*1.0,min(1.,smooth(u/1.5))) if u>0 else y0+(1-P(t,B.t0+.05,.7,SWIFT))*h; x=g.cx+(math.sin(t*63)*3.5*on_*max(.25,1-u)); s=h/300.
        for i in range(16):      # its smoke stays below
            v=u-.09*i-.05
            if v>0: q=min(1.,v/1.6); X=g.cx+math.sin(i*2.4)*g.w*(.05+.30*q); cloud(cv,X,y0+h*.10-(i*.045*h)*(1 if i<9 else .35),h*(.35+.75*q),i,.95*(1-.35*q),i%2)
        u>0 and cv.drawPath(poly([(x-20*s,y),(x+20*s,y),(g.cx+52*s,y0+h*.12),(g.cx-52*s,y0+h*.12)],True),vgrad(y,y0+h*.12,[('#FFFFFF',.95),('#FFFFFF',.15)]))
        cv.save(); cv.translate(x,y); cv.scale(s,s)
        if on_>0:
            f=1+.20*math.sin(t*48)+.10*math.sin(t*31)
            for w,l,c in ((30,120,'#FF8A1E'),(20,84,'#FFC83D'),(10,50,'#FFFFFF')): q=skia.Path(); q.moveTo(-w,-6); q.quadTo(-w*.8,l*.5*f,0,l*f*on_); q.quadTo(w*.8,l*.5*f,w,-6); q.close(); cv.drawPath(q,fill(c))
        fin=skia.Path(); fin.moveTo(-40,-92); fin.quadTo(-84,-60,-78,4); fin.lineTo(-36,-26); fin.close(); [cv.drawPath(xform(fin,s_,1,0,0),fill(cmix(C.acc,'#000000',.12))) for s_ in (1,-1)]; q=skia.Path(); q.moveTo(0,-300); q.cubicTo(58,-240,62,-120,36,-10); q.lineTo(-36,-10); q.cubicTo(-62,-120,-58,-240,0,-300); q.close(); cv.drawPath(q,dgrad(-50,0,54,0,['#FFFFFF','#F2F7FF','#B9D2F5'],[0,.55,1])); cv.save(); cv.clipPath(q,True); cv.drawRect(skia.Rect.MakeXYWH(-80,-310,160,88),fill(C.acc)); cv.drawRect(skia.Rect.MakeXYWH(-80,-34,160,16),fill(C.acc)); cv.restore(); cv.drawCircle(0,-158,27,fill(NAVY)); cv.drawCircle(0,-158,19,dgrad(-15,-172,15,-140,['#BFF0FF','#3A8BFF'])); cv.drawPath(rrp(-9,-74,18,82,9),fill(C.acc)); cv.restore()
        ttl(B,cv,p.o['word'],b if not p.o['label'] else b.cut(.62,.04,False)[0],t,t1+.05,170,'c' if not A.wide else 'l'); p.o['label'] and line_(B,cv,p.o['label'],b.cx if not A.wide else b.x,b.cut(.62,.04,False)[1].y+46,46,b.w,t,p.T('label',.7),'#FFFFFF','c' if not A.wide else 'l')
    return paint
@pic('letting go, what holds you down, leaving burdens, lighter, free','a balloon hangs low; each sack with a word is cut off and falls, and the balloon rises a little more',least=3.0,items=(['Cabsi','Shaki','Dib u dhac'],(14,1,3)),word=('',16),group='liis',snd=(('items','foley-fabric-touch',.0,-7.),))
def buufin(B,p):
    A=B.A; T_=p.Ts('items',.18,.80); n=len(T_); h=min(A.h*.70,A.w*.86); R=h*.36; r=np.random.RandomState(2)
    def paint(S,t):
        cv=S.cv; C=B.T; s=sum(P(t,u+.12,1.1,EASY) for u in T_)/n; y=A.y1-R*.78-(A.h-h*1.04-R*.78)*s+bob(t,0,9,1.1)+(1-P(t,B.t0+.02,.9,SWIFT))*A.h*.4; x=A.cx+bob(t,1,16,.6)+(A.w*.0); tilt=bob(t,2,2.2,.9); top=y-h+R
        cv.save(); cv.translate(x,y); cv.rotate(tilt); q=skia.Path(); cy=-h+R; q.moveTo(-R*.24,-h*.235); q.cubicTo(-R*.45,-h*.36,-R*1.02,cy+R*.62,-R,cy); q.arcTo(skia.Rect.MakeLTRB(-R,cy-R,R,cy+R),180,180,False); q.cubicTo(R*1.02,cy+R*.62,R*.45,-h*.36,R*.24,-h*.235); q.close(); soft_(cv,q,26,34,.20,'#0A2A7A'); cv.save(); cv.clipPath(q,True)
        for i in range(7): f=lambda j:R*1.03*math.sin(math.radians(-90+180*j/7.)); a_,b_=f(i),f(i+1); g=skia.Path(); g.moveTo(0,cy-R); g.cubicTo(a_*1.32,cy-R*.6,a_*1.18,cy+R*.6,a_*.24,-h*.23); g.lineTo(b_*.24,-h*.23); g.cubicTo(b_*1.18,cy+R*.6,b_*1.32,cy-R*.6,0,cy-R); g.close(); cv.drawPath(g,fill('#FFFFFF' if i%2 else C.acc))
        cv.drawRect(skia.Rect.MakeLTRB(-R*1.2,cy-R*1.2,R*1.2,0),skia.Paint(Shader=rad((-R*.35,cy-R*.35),R*1.7,[('#FFFFFF',.30),('#FFFFFF',0.),(NAVY,.32)],[0,.42,1.]))); cv.restore(); bw,bh=R*.52,R*.36; [cv.drawLine(a_*R*.22,-h*.235,a_*bw*.44,-bh,stroke('#FFFFFF',3,.9)) for a_ in (-1,-.35,.35,1)]; cv.drawPath(rrp(-bw/2,-bh,bw,bh,R*.07),vgrad(-bh,0,['#C98B4E','#8E5A2C'])); cv.drawPath(rrp(-bw*.55,-bh*1.06,bw*1.1,bh*.18,R*.04),fill('#6E431F')); cv.restore()
        z=min(R*.21,46)
        for i,w in enumerate(p.o['items']):
            f=max(0.,t-T_[i]-.10); sx=(i-(n-1)/2)*min(R*1.12,A.w*.31); x0,y0=x+sx,y+R*.10+R*.18*(i%2); Y=y0+ (0 if f<=0 else 60*f+900*f*f); k=P(t,B.t0+.35+.1*i,.5,POP); a=1-clamp((f-.45)/.35); L=R*.60
            if a<=0 or k<=0: continue
            f<=0 and cv.drawLine(x+clamp(sx,-bw_(R),bw_(R)),y-R*.12,x0,Y+R*.10,stroke('#FFFFFF',3.5,.95)); cv.save(); cv.translate(x0,Y+R*.12+L*.35); cv.scale(k,k); cv.rotate(f*50*(1 if i%2 else -1)+bob(t,i,4,1.6)); zz=fit(w,PS,z*.9,R*.86); ww=max(L*1.0,tw(w,PS,zz)+z*.9); q=skia.Path(); q.moveTo(-ww*.20,-L*.36); q.cubicTo(-ww*.62,-L*.10,-ww*.62,L*.46,-ww*.36,L*.50); q.lineTo(ww*.36,L*.50); q.cubicTo(ww*.62,L*.46,ww*.62,-L*.10,ww*.20,-L*.36); q.close(); cv.drawPath(q,vgrad(-L*.4,L*.5,['#2A3A8E',NAVY],None)); a<1 and cv.drawPath(q,fill('#4FA8FF',0.)); cv.drawLine(-ww*.18,-L*.30,ww*.18,-L*.30,stroke('#FFC83D',6)); put_(cv,w,PS,zz,0,L*.10+zz*.35,'#FFFFFF','c'); cv.restore()
        p.o['word'] and ttl(B,cv,p.o['word'],Area(A.x,A.y1-A.h*.20,A.w,A.h*.18),t,p.T('word',.85),130)
    return paint
def bw_(R): return R*.22
@pic('a gap between where you are and where you want to be, a solution that connects, step over','two islands of cloud; planks lay themselves one after another between them and somebody walks over',least=2.9,a=('Dhibaato',14),b=('Xal',14),bridge=('',18),group='kala',snd=lambda S,p,e,F:S.row('foley-wood-touch',[e.get('b',p.t0+2.)-1.0+i*.17 for i in range(6)],db=-9.))
def buundo(B,p):
    A=B.A; ta,tb=p.T('a',.15),p.T('b',.7); n=9; xa,xb=A.x+A.w*.23,A.x1-A.w*.23; y0=A.cy+A.h*.16; sag=A.h*.055; t0=max(B.t0+.7,min(tb-1.25,tb-1.0)); f=lambda u:(mix(xa,xb,u),y0+sag*4*u*(1-u)); z=min(A.w*.056,A.h*.075,60)
    def paint(S,t):
        cv=S.cv; C=B.T; e=P(t,B.t0+.02,.8,SWIFT); [cloud(cv,x,y0+A.h*.13+(1-e)*160+bob(t,i,5,.8),A.w*.62,i+1,1.,i) for i,x in enumerate((A.x+A.w*.10,A.x1-A.w*.10))]; k=clamp((t-t0)/1.0)
        for s_ in (-1,): Q=np.array([f(u) for u in np.linspace(0,1,40)]); cv.drawPath(part(Q-[0,A.h*.085],0,P(t,t0-.35,.7)),stroke('#FFFFFF',5,.95)); [cv.drawLine(*f(i/4),f(i/4)[0],f(i/4)[1]-A.h*.085,stroke('#FFFFFF',5,.95)) for i in range(5) if k>i/4.4]
        for i in range(n): u=(i+.5)/n; q=clamp((t-t0-i*.115)/.34); x,y=f(u); wd=(xb-xa)/n*.80; q>0 and (cv.save(),cv.translate(x,y-(1-POP(q))*A.h*.35),cv.rotate((1-q)*50),cv.drawPath(rrp(-wd/2,-7,wd,20,6),vgrad(-7,13,['#FFFFFF','#BFD9FF'])),cv.restore())
        w=P(t,t0+.55,max(1.2,p.end-t0-1.3),LIN); mv=0<w<.93; u=mix(-.13,1.13,w); x,y=(f(u) if 0<=u<=1 else (mix(xa,xb,u),y0)); man(cv,x,y-7,A.h*.19,t if mv else 0.,NAVY,P(t,B.t0+.35,.3),P(t,t0+.55+max(1.2,p.end-t0-1.3)*.95,.3)); board(B,cv,p.o['a'],A.x+A.w*.17,y0-A.h*.34,z,P(t,ta,.5,POP),None,True,A,A.w*.48); board(B,cv,p.o['b'],A.x1-A.w*.17,y0-A.h*.34,z,P(t,tb,.5,POP),None,False,A,A.w*.48); p.o['bridge'] and ttl(B,cv,p.o['bridge'],Area(A.x,A.y,A.w,A.h*.17),t,p.T('bridge',.45),110)
        flag(cv,A.x1-A.w*.07,y0+4,A.h*.18,P(t,tb+.2,.5,POP),t,C.acc)
    return paint
@pic('steps upwards, levels, what comes first, second, third','stairs of cloud: each one swells up on its word, somebody jumps from one to the next',least=2.9,items=(['Baro','Samee','Celi'],(14,3,5)),group='liis',snd=(('items','foley-fabric-touch',.0,-8.),),soon=.45)
def jaranjar(B,p):
    A=B.A; T_=p.Ts('items',.10,.82); n=len(T_); w=A.w/(n*.80+.20)*1.02; X=[A.x+w*.5+i*(A.w-w)/(n-1) for i in range(n)]; Y=[A.y1-A.h*.14-(A.h*.52)*i/(n-1) for i in range(n)]; z=min(w*.17,58)
    def paint(S,t):
        cv=S.cv; C=B.T
        for i in range(n): k=P(t,T_[i]-.12 if i else B.t0+.05,.7,POP); k>.01 and (cv.save(),cv.translate(X[i],Y[i]+A.h*.07+bob(t,i,5,.9)),cv.scale(k,k),cloud(cv,0,0,w*1.25,i,1.,i%2),cv.restore(),board(B,cv,p.o['items'][i],X[i],Y[i]+A.h*.085,z,P(t,T_[i],.5,POP),None,i==n-1,A,w*1.1))
        s=0.; j=0
        for i in range(1,n): q=clamp((t-T_[i]-.10)/.62); s+=smooth(q); j=max(j,math.sin(math.pi*q) if 0<q<1 else 0)
        i=min(n-2,int(s)); f=s-i; x,y=mix(X[i],X[i+1],f),mix(Y[i],Y[i+1],f)-A.h*.13*j; man(cv,x,y,A.h*.17,0.,NAVY,P(t,B.t0+.4,.3),max(j,P(t,T_[-1]+.8,.3))); s>n-1.02 and flag(cv,X[-1]+w*.26,Y[-1]+6,A.h*.16,P(t,T_[-1]+.7,.5,POP),t,C.acc)
    return paint
@pic('a message to everyone, travel, from one place to another, news that spreads','a plane flies across and writes the word into the sky; two boards show from where to where',least=2.8,word=('Safar',12),a=('',14),b=('',14),group='go',snd=lambda S,p,e,F:S.air(p.t0+.2,min(p.end,p.t0+2.6),db=-9.),soon=.45)
def duuli(B,p):
    A=B.A; f=PJ; w=p.o['word']; t1=max(B.t0+.35,p.T('word',.3)-.4); z=min(A.w*.92/tw(w,f,1.),A.h*.40); W_=tw(w,f,z); y=A.cy+z*.32; D=max(1.1,min(2.0,p.end-t1-1.0))
    def paint(S,t):
        cv=S.cv; C=B.T; k=clamp((t-t1)/D); x=mix(A.x-A.w*.2,A.x1+A.w*.42,smooth(k)*.5+k*.5); yy=y+z*.16+A.h*.02*math.sin(k*5)-A.h*.10*k*k
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-999,A.y-200,x-z*.35,A.y1+200)); q=tpath(w,f,z,A.cx,y,'c'); cv.drawPath(q,fill('#FFFFFF',.75,MaskFilter=bmask(z*.05))); cv.drawPath(q,fill('#FFFFFF')); cv.restore(); 0<k<1 and [cloud(cv,x-z*(.55+.35*i),yy+bob(t,i,8,2),z*(.55+.10*i),i,.75-.12*i) for i in range(4)]
        n=60; T=np.array([(mix(A.x-A.w*.2,A.x1+A.w*.42,smooth(q)*.5+q*.5),y+z*.16+A.h*.02*math.sin(q*5)-A.h*.10*q*q) for q in np.linspace(0,1,n)]); k>0 and cv.drawPath(part(T,0,k*.985),stroke('#FFFFFF',z*.055,.55))
        if 0<k<1: s=z/150.; cv.save(); cv.translate(x,yy); cv.rotate(-7); cv.scale(s*1.15,s*1.15); b=skia.Path(); b.moveTo(-120,-10); b.cubicTo(-80,-26,60,-30,96,-14); b.cubicTo(122,-2,112,14,84,16); b.lineTo(-90,14); b.cubicTo(-118,12,-126,0,-120,-10); b.close(); cv.drawPath(poly([(-108,-14),(-136,-62),(-104,-62),(-66,-18)],True),fill(C.acc)); cv.drawPath(b,vgrad(-28,18,['#FFFFFF','#C6DBF7'])); cv.drawPath(poly([(18,2),(-46,66),(-78,66),(-34,2)],True),fill('#8FB2E8')); cv.drawPath(poly([(18,2),(-46,66),(-60,66),(-10,2)],True),fill(C.acc)); [cv.drawCircle(-56+i*24,-7,5,fill(NAVY)) for i in range(5)]; cv.drawPath(rrp(76,-13,22,10,5),fill(NAVY)); cv.restore()
        zz=min(A.w*.05,A.h*.065,50); p.o['a'] and board(B,cv,p.o['a'],A.x+A.w*.2,A.y1-A.h*.10,zz,P(t,p.T('a',.2),.5,POP),'map-pin',False,A,A.w*.46); p.o['b'] and (board(B,cv,p.o['b'],A.x1-A.w*.2,A.y1-A.h*.10,zz,P(t,p.T('b',.7),.5,POP),'flag',True,A,A.w*.46))
    return paint
@pic('dreams, freedom, play, being held by something, the wind decides','a kite dances in the wind on its line, a board with the word hangs from its tail',least=2.5,word=('Riyo',16),icon=('sparkles',18),title=('',26),group='shay',snd=lambda S,p,e,F:S.air(p.t0+.1,min(p.end,p.t0+2.6),db=-10.))
def abiteey(B,p):
    A=B.A; hd=None
    if p.o['title']: a,A=A.cut(.17,.02,False); hd=(a,p.T('title',.1))
    t1=p.T('word',.4); s=min(A.w*.44,A.h*.46)
    def paint(S,t):
        cv=S.cv; C=B.T; hd and ttl(B,cv,p.o['title'],hd[0],t,hd[1],100); k=P(t,B.t0+.02,1.3,SWIFT); x=A.cx+A.w*.06+math.sin(t*1.15)*A.w*.055+(1-k)*A.w*.5; y=A.y+A.h*.30+math.sin(t*1.7)*A.h*.035+(1-k)*A.h*.8; an=16+7*math.sin(t*1.3)+22*(1-k); r=math.radians(an); foot=(x+s*.62*-math.sin(r)*-1*-1,y+s*.62*math.cos(r)); x1,y1=A.x-40,A.y1+90; L=skia.Path(); L.moveTo(x,y); L.quadTo(mix(x,x1,.45)+40,mix(y,y1,.75),x1,y1); cv.drawPath(L,stroke('#FFFFFF',3.5,.85))
        n=26; tl=[(foot[0]-i*s*.012+math.sin(t*3.2-i*.42)*s*.012*i**.75,foot[1]+i*s*.030) for i in range(n)]; cv.drawPath(poly(tl),stroke('#FFFFFF',5)); [cv.drawPath(poly([(tl[i][0]-s*.055,tl[i][1]-s*.03),(tl[i][0]+s*.055,tl[i][1]+s*.03),(tl[i][0]+s*.055,tl[i][1]-s*.03),(tl[i][0]-s*.055,tl[i][1]+s*.03)],True),fill('#FFC83D' if i%10 else '#FFFFFF')) for i in (5,10,15,20)]
        cv.save(); cv.translate(x,y); cv.rotate(an); a_,b_,c_,d_=(0,-s*.52),(s*.36,-s*.08),(0,s*.62),(-s*.36,-s*.08); q=poly([a_,b_,c_,d_],True); soft_(cv,q,26,30,.25,'#0A2A7A'); m=(0,-s*.08)
        for P_,c in (((a_,b_,m),'#FFFFFF'),((b_,c_,m),C.acc),((c_,d_,m),'#FFFFFF'),((d_,a_,m),cmix(C.acc,'#FFFFFF',.55))): cv.drawPath(poly(P_,True),fill(c))
        cv.drawLine(*a_,*c_,stroke(NAVY,4,.55)); cv.drawLine(*b_,*d_,stroke(NAVY,4,.55)); cv.restore(); board(B,cv,p.o['word'],clamp(tl[-1][0],A.x+A.w*.3,A.x1-A.w*.3),min(tl[-1][1]+s*.16,A.y1-50),min(A.w*.075,A.h*.085,72),P(t,t1,.55,POP),p.o['icon'],False,A,A.w*.9)
    return paint
# ================================================================ pale, dawn, storm
@pic('help, support, safety, something comes to you from above, insurance, a gift','a parachute brings a box down; it lands softly, opens, and the word stands on a board',least=2.6,word=('Taageero',16),icon=('heart-handshake',18),group='shay',snd=(('word','foley-wood-touch',.0,-7.),))
def barashuud(B,p):
    A=B.A; t1=p.T('word',.55); s=min(A.w*.80,A.h*.68); gy=A.y1-A.h*.22
    def paint(S,t):
        cv=S.cv; C=B.T; u=clamp((t-B.t0+.0)/max(.8,t1-B.t0-.02)); y=mix(A.y-s*.3,gy,1-(1-u)**1.7); an=math.sin(t*1.9)*7*(1-u); f=P(t,t1,1.2,EASY); b=s*.30; cv.drawPath(oval_(A.cx,gy+6,b*1.1*u,b*.16*u),fill(NAVY,.16*u,MaskFilter=bmask(12)))
        cv.save(); cv.translate(A.cx,y-b/2); cv.rotate(an); cv.translate(-0,b/2); a=1-f; R=s*.5; top=-b-s*.46+f*s*.10
        if a>.01:
            cv.saveLayerAlpha(None,int(255*a)); [cv.drawLine(R*x,top+R*.02,b*.42*x/1.,-b,stroke(NAVY,3,.45)) for x in (-1,-.5,0,.5,1)]; q=skia.Path(); q.moveTo(-R,top); q.cubicTo(-R*.95,top-R*.98,R*.95,top-R*.98,R,top)
            for i in range(4): x=R-R*.5*i; q.quadTo(x-R*.25,top-R*.13,x-R*.5,top)
            q.close(); soft_(cv,q,20,26,.20,'#0A2A7A'); cv.drawPath(q,fill('#FFFFFF')); cv.save(); cv.clipPath(q,True); [cv.drawPath((lambda g:(g.moveTo(0,top-R*.8),g.quadTo(R*(.62*i),top-R*.7,R*(.5*i),top+9),g.lineTo(R*.5*(i+1),top+9),g.quadTo(R*(.62*(i+1)),top-R*.7,0,top-R*.8),g.close(),g)[-1])(skia.Path()),fill(C.acc if i%2==0 else cmix(C.acc,'#FFFFFF',.75))) for i in (-2,-1,0,1)]; cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=rad((-R*.3,top-R*.6),R*1.6,[('#FFFFFF',.35),('#FFFFFF',0.),(NAVY,.25)],[0,.4,1]))); cv.restore(); cv.restore()
        q=rrp(-b/2,-b,b,b,b*.12); soft_(cv,q,14,20,.24,'#0A2A7A'); cv.drawPath(q,vgrad(-b,0,[cmix(C.acc,'#FFFFFF',.25),cmix(C.acc,'#000000',.12)])); cv.drawRect(skia.Rect.MakeXYWH(-b*.10,-b,b*.20,b),fill('#FFFFFF',.9)); l=P(t,t1+.05,.5,POP); cv.save(); cv.translate(-b*.55,-b); cv.rotate(-62*l); cv.drawPath(rrp(0,-b*.13,b*1.1,b*.24,b*.06),fill(cmix(C.acc,'#000000',.22))); cv.restore(); cv.restore()
        r=P(t,t1+.10,.7,POP); r>.01 and (haze(cv,A.cx,gy-b,s*.5*r,'#FFFFFF',.9),tile(B,cv,p.o['icon'],A.cx,gy-b*1.0-s*.30*r,s*.34,r)); ttl(B,cv,p.o['word'],Area(A.x,gy+A.h*.04,A.w,A.h*.17),t,t1+.10,120)
    return paint
@pic('something hard that passes: after trouble comes ease, sadness goes, patience, change of luck','rain falls out of dark clouds; on the word they move apart, the sun comes out and the sky gets blue',least=2.8,dark=('Dhib',14),light=('Fudayd',14),group='kala',snd=lambda S,p,e,F:S.air(p.t0+.1,e.get('light',p.t0+2.),db=-9.))
def roob(B,p):
    A=B.A; t0,t1=p.T('dark',.2),p.T('light',.6); B.clear=lambda t:P(t,t1-.10,1.4,EASY); r=np.random.RandomState(6); D=r.rand(90,3); cy=A.y+A.h*.34; w=min(A.w*.92,A.h*.95)
    def paint(S,t):
        cv=S.cv; C=B.T; k=B.clear(t); a=P(t,B.t0+.02,.6); R=w*.19; k>0 and (haze(cv,A.cx,cy,R*4.2,'#FFF0B8',.8*k),[cv.drawPath(xform(poly([(R*1.22,-R*.07),(R*(1.62+.1*math.sin(t*2+i)),0),(R*1.22,R*.07)],True),1,1,A.cx,cy+(1-k)*R*1.2,math.radians(0)) if False else (lambda d:poly([(A.cx+R*1.22*math.cos(d-.07),cy+(1-k)*R+R*1.22*math.sin(d-.07)),(A.cx+R*(1.62+.08*math.sin(t*2+i))*math.cos(d),cy+(1-k)*R+R*(1.62+.08*math.sin(t*2+i))*math.sin(d)),(A.cx+R*1.22*math.cos(d+.07),cy+(1-k)*R+R*1.22*math.sin(d+.07))],True))(math.radians(i*30+t*8)),fill('#FFD24A',k)) for i in range(12)],cv.drawCircle(A.cx,cy+(1-k)*R,R*(.7+.3*k),skia.Paint(AntiAlias=True,Shader=rad((A.cx-R*.3,cy-R*.3),R*1.5,[('#FFF6CC',k),('#FFD24A',k),('#FFAE1E',k)],[0,.5,1]))))
        for x,y,z in D: f=((y+t*(1.1+.5*z))%1.); X=A.cx+(x-.5)*w*.86-f*26; Y=cy+w*.10+f*A.h*.50; cv.drawLine(X,Y,X-8,Y+26+16*z,stroke('#CFE2FF',3.2,.75*a*(1-k)*min(1,4*(1-f))))
        m='#1B2A58'; [cloud(cv,A.cx+s_*(w*.17+k*A.w*.50),cy+dy*w,w*ww,sd,a,s_>0,(cmix(m,'#FFFFFF',k),.62*(1-k)+.001)) for s_,dy,ww,sd in ((-1,-.02,.86,1),(1,.0,.84,2),(-1,.05,.62,3),(1,.06,.60,4))]
        b=Area(A.x,A.y+A.h*.70,A.w,A.h*.26); q=P(t,t1-.12,.35); q<1 and (cv.saveLayerAlpha(None,int(255*(1-q))),ttl(B,cv,p.o['dark'],b,t,t0,170),cv.restore()); title(B,cv,p.o['light'],b,t,t1+.12,170,col='#FFFFFF',how='up')
    return paint
@pic('danger, shock, a warning, something happens suddenly','lightning strikes out of the dark clouds and hits the word; it glows and trembles',least=2.4,word=('Ka digtoonow',16),label=('',24),group='eray',snd=(('word','stone-touch',.05,-3.),),soon=.45)
def hillaac(B,p):
    A=B.A; t1=p.T('word',.35); b=Area(A.x,A.y+A.h*.52,A.w,A.h*(.30 if p.o['label'] else .40)); r=np.random.RandomState(9); ys=np.linspace(A.y-A.h*.12,b.y+b.h*.30,12); pts=[(A.cx+(r.rand()-.5)*A.w*.30*(1-i/14.)*(1 if 0<i<11 else .2),y) for i,y in enumerate(ys)]; br=[(pts[4],[(pts[4][0]+A.w*.10,ys[5]),(pts[4][0]+A.w*.14,ys[6]),(pts[4][0]+A.w*.24,ys[8])]),(pts[6],[(pts[6][0]-A.w*.08,ys[7]),(pts[6][0]-A.w*.18,ys[9])])]
    def paint(S,t):
        cv=S.cv; C=B.T; u=t-t1; f=0. if u<0 else (1. if u<.07 else .25 if u<.13 else 1.*math.exp(-(u-.13)*4.2)); a=P(t,B.t0+.02,.5)
        if f>.02: cv.drawRect(skia.Rect.MakeWH(B.W,B.H),fill('#CFE4FF',.40*f)); q=poly(pts); [cv.drawPath(q,stroke(c,w,al*min(1,f*1.4),MaskFilter=bmask(bl))) for c,w,al,bl in (('#4F8BFF',60,.6,26),('#BFE0FF',26,.9,8))]; cv.drawPath(q,stroke('#FFFFFF',11,min(1,f*1.5))); [cv.drawPath(poly([p0]+L),stroke('#FFFFFF',6,min(1,f*1.3))) for p0,L in br]
        w=min(A.w*.95,A.h*1.0); [cloud(cv,A.cx+x*w+bob(t,i,10,.5),A.y+A.h*y,w*s,i,a,i%2,(cmix('#18244C','#DCE9FF',.55*f),.70)) for i,(x,y,s) in enumerate(((-.28,.16,.75),(.28,.14,.78),(0,.22,.85)))]
        if u>-.02: j=math.sin(t*55)*8*math.exp(-u*4); g=P(t,t1,.12,LIN); z,L=wrap(p.o['word'],PJ,b.w,b.h,240); H_=z*((len(L)-1)*1.04+.74); y=b.cy-H_/2+z*.74; hot=math.exp(-max(0,u)*1.3)
        if u>-.02:
            for i,l in enumerate(L): x=' '.join(q for q,_ in l); q=tpath(x,PJ,z,b.cx+j,y+i*z*1.04,'c',-.012); cv.drawPath(q,fill('#7FC0FF',(.55*hot+.20)*g,MaskFilter=bmask(z*.16))); cv.drawPath(q,fill(cmix('#FFFFFF','#FFF2A8',hot),g))
        p.o['label'] and line_(B,cv,p.o['label'],b.cx,b.y1+A.h*.09,A.h*.07,A.w*.9,t,p.T('label',.7),'#BFE0FF')
        0<u<.7 and [cv.drawLine(b.cx+math.cos(d)*z*(.5+u*2),b.y+b.h*.3+math.sin(d)*z*(.2+u),b.cx+math.cos(d)*z*(.7+u*2.3),b.y+b.h*.3+math.sin(d)*z*(.3+u*1.2),stroke('#FFFFFF',5,1-u/.7)) for d in np.linspace(3.3,6.1,9)]
    return paint
@pic('a new day, hope, a fresh start, tomorrow, faith','the sun rises behind the clouds, its light runs over them, the word stands in front of it',least=2.5,word=('Maalin [cusub]',18),label=('',26),group='eray',snd=lambda S,p,e,F:S('shimmer-short-soft',e.get('word',p.t0+1.),db=-11.))
def waaberi(B,p):
    A=B.A; t1=p.T('word',.35); R=min(A.w*.30,A.h*.32); hz=A.y+A.h*.70
    def paint(S,t):
        cv=S.cv; C=B.T; k=P(t,B.t0+.05,max(1.6,min(2.6,p.end-B.t0-.8)),EASY); y=mix(hz+R*1.1,hz-R*.95,k); haze(cv,A.cx,y,R*4.,'#FFF1C2',.75*k+.1); [cv.drawPath(poly([(A.cx,y),(A.cx+R*5*math.cos(d-.05),y+R*5*math.sin(d-.05)),(A.cx+R*5*math.cos(d+.05),y+R*5*math.sin(d+.05))],True),skia.Paint(AntiAlias=True,Shader=rad((A.cx,y),R*4.6,[('#FFFFFF',.34*k),('#FFFFFF',0.)]))) for d in (math.radians(i*24+t*3) for i in range(15))]; cv.drawCircle(A.cx,y,R,skia.Paint(AntiAlias=True,Shader=lin((0,y-R),(0,y+R),['#FFF4C9','#FFC24A','#FF7E3D'])))
        for i in range(7): cloud(cv,A.cx+(i-3)*A.w*.21+bob(t,i,14,.4),hz+A.h*(.10+.055*(i%3)),A.w*(.52+.10*(i%2)),i,1.,i%2,('#FFB07A',.16))
        title(B,cv,p.o['word'],Area(A.x,A.y,A.w,A.h*.30),t,t1,170,col=NAVY,acc='#E8480C',how='up'); p.o['label'] and line_(B,cv,p.o['label'],A.cx,A.y+A.h*.36,A.h*.055,A.w*.9,t,p.T('label',.65),NAVY)
    return paint
@pic('together, a team, a leader, people who follow, community','birds fly in from all sides and find their place in one arrow; the first one is blue',least=2.5,word=('Isku duubni',16),group='eray',snd=lambda S,p,e,F:S.air(p.t0+.2,p.t0+2.2,db=-11.))
def shimbiro(B,p):
    A=B.A; t1=p.T('word',.5); r=np.random.RandomState(12); n=13; s=min(A.w*.085,A.h*.10); T=[(0.,0.)]+[((i+1)//2*(-1.45),(i+1)//2*(.80 if i%2 else -.80)) for i in range(1,n)]; O=[(r.uniform(-1.2,1.2)*A.w,r.uniform(-1.,.7)*A.h) for _ in T]
    def bird(cv,x,y,z,f,c): u=math.sin(f)*.55; q=skia.Path(); q.moveTo(0,0); q.cubicTo(-z*.25,-z*(.55*u+.25),-z*.75,-z*(.95*u+.20),-z*1.25,-z*(.70*u-.10)); q.cubicTo(-z*.75,-z*(.65*u+.0),-z*.35,-z*(.20*u-.10),0,z*.24); q.cubicTo(z*.35,-z*(.20*u-.10),z*.75,-z*(.65*u+.0),z*1.25,-z*(.70*u-.10)); q.cubicTo(z*.75,-z*(.95*u+.20),z*.25,-z*(.55*u+.25),0,0); q.close(); cv.save(); cv.translate(x,y); cv.drawPath(q,fill(c)); cv.drawPath(oval_(0,z*.06,z*.13,z*.24),fill(c)); cv.restore()
    def paint(S,t):
        cv=S.cv; C=B.T; X0,Y0=A.x+A.w*.72,A.y+A.h*.36
        for i,((a,b),(ox,oy)) in enumerate(zip(T,O)): k=P(t,B.t0+.05*i,max(1.3,t1-B.t0+.1),EASY); d=2.0+.0*i; sp=min(1.,(A.w*.62)/(6*1.45*s*1.05),A.h*.33/(6*.80*s*.98)); x=X0+(a*s*1.05*sp+0)+ox*(1-k)+bob(t,i,5,1.3); y=Y0+b*s*sp*.98+oy*(1-k)+bob(t,i+4,6,1.7); bird(cv,x,y,s*.80*sp*(1.25 if i==0 else 1),t*8.5+i*.7,C.acc if i==0 else NAVY)
        ttl(B,cv,p.o['word'],Area(A.x,A.y+A.h*.74,A.w,A.h*.22),t,t1,150,how='up')
    return paint
@pic('many of the same, too much, videos, messages, tasks that pile up','dark blue cards fall one after another onto a heap; the last one is white with the word',least=2.6,word=('Muuqaallo',16),label=('',24),icon=('video',18),count=('6',1),group='shay',snd=lambda S,p,e,F:S.row('foley-fabric-touch',[p.t0+.55+i*.20 for i in range(5)],db=-9.))
def dhagxan(B,p):
    A=B.A; n=int(clamp(int(p.o['count']) if p.o['count'].isdigit() else 6,3,8)); t1=max(p.T('word',.6),B.t0+.35+n*.16); w=min(A.w*.86,A.h*1.25); h=w*.225; st=min(h*.60,(A.h*.90-h)/n); y1=A.cy+(st*n+h)/2-h
    def paint(S,t):
        cv=S.cv; C=B.T
        for i in range(n+1):
            last=i==n; u=t1-.12 if last else B.t0+.10+i*(t1-B.t0-.5)/n; k=fall_(t,u,.5) if t>u else 0.
            if k<=0: continue
            r=((i*37)%7-3)*.55*(0 if last else 1); x=A.cx+((i%2)*2-1)*w*.035*(0 if last else 1); y=y1-i*st-(1-k)*A.h*.8; ww=w*(1.06 if last else 1); cv.save(); cv.translate(x,y+h/2); cv.rotate(r); q=rrp(-ww/2,-h/2,ww,h,h*.24); soft_(cv,q,14,22,.26,'#0A2A7A'); cv.drawPath(q,fill('#FFFFFF') if last else dgrad(-ww/2,0,ww/2,0,['#0B1463',NAVY])); tile(B,cv,p.o['icon'],-ww/2+h*.55,0,h*.62)
            if last: zz=fit(p.o['word'],PJ,h*.36,ww-h*1.5); put_(cv,p.o['word'],PJ,zz,-ww/2+h*1.08,zz*.35 if not p.o['label'] else -h*.02,NAVY,'l'); p.o['label'] and put_(cv,p.o['label'],PS,fit(p.o['label'],PS,h*.18,ww-h*1.5),-ww/2+h*1.08,h*.27,'#5A6AA8','l')
            else: cv.drawRRect(rr(-ww/2+h*1.08,-h*.17,ww*(.40+.05*(i%3)),h*.11,9),fill('#FFFFFF',.85)); cv.drawRRect(rr(-ww/2+h*1.08,h*.09,ww*.26,h*.09,9),fill('#7D8BD8',.8))
            cv.restore()
    return paint
@pic('how far something is: a year, a project, a payment, saving (value 0 to 100)','a white card; a small plane pulls the blue line along to the value',least=2.5,name=('Sanadka',18),value=('80%',5),note=('',18),icon=('hourglass',18),title=('',26),group='tiro',snd=lambda S,p,e,F:S.air(e.get('value',p.t0+1.)-.2,e.get('value',p.t0+1.)+1.,db=-13.))
def kaydi(B,p):
    A=B.A; hd=None
    if p.o['title']: a,A=A.cut(.20,.03,False); hd=(a,p.T('title',.1))
    v=pct(p.o['value']); t1=p.T('value',.4); w=min(A.w*.98,1150); h=min(A.h*.62,w*.44)
    def paint(S,t):
        cv=S.cv; C=B.T; hd and ttl(B,cv,p.o['title'],hd[0],t,hd[1],110); a=P(t,B.t0+.04,.8,SWIFT); x,y=A.cx-w/2,A.cy-h/2+(1-a)*140; q=rrp(x,y,w,h,h*.15); cv.saveLayerAlpha(None,int(255*min(1,a*1.5))); soft_(cv,q,26,38,.20,'#0A2A7A'); cv.drawPath(q,fill('#FFFFFF')); s=h*.32; tile(B,cv,p.o['icon'],x+h*.30,y+h*.31,s); put_(cv,p.o['name'],PJ,fit(p.o['name'],PJ,h*.17,min(w*.46,w-h*.80-tw(p.o['value'],PJ,h*.20))),x+h*.55,y+h*.37,NAVY,'l'); k=v*P(t,t1-.15,1.3,EASY); put_(cv,count_(p.o['value'],k/max(.01,v)),PJ,h*.20,x+w-h*.14,y+h*.38,C.acc,'r'); L0,L1,Y=x+h*.17,x+w-h*.17,y+h*.73; cv.drawLine(L0,Y,L1,Y,stroke('#DDE9FA',h*.085)); X=mix(L0,L1,k); k>.004 and cv.drawPath(poly([(L0,Y),(X,Y)]),skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=h*.085,StrokeCap=skia.Paint.kRound_Cap,Shader=lin((L0,0),(L1,0),[cmix(C.acc,'#FFFFFF',.45),C.acc]))); cv.save(); cv.translate(X+h*.05,Y-h*.015+bob(t,0,2,4)); cv.scale(h/330.,h/330.); cv.drawCircle(0,0,44,fill('#FFFFFF')); cv.drawCircle(0,0,44,stroke(C.acc,7)); cv.restore(); ico(cv,'plane-inflight' if False else 'plane',X+h*.05,Y-h*.015,h*.17,C.acc,2.2,1.); cv.restore()
        p.o['note'] and board(B,cv,p.o['note'],x+w*.80,y-4,h*.10,P(t,p.T('note',.75),.5,POP),None,True,A,w*.6)
    return paint
# ================================================================ by night
@pic('stages over time, change that is slow, months, patience, from new to full','the moon in its phases: each one fills with light on its word',least=2.9,items=(['Bilow','Koris','Dhammaad'],(14,3,5)),title=('',26),group='waqti',snd=(('items','click-tap-soft',.0,-11.),))
def dayax(B,p):
    A=B.A; hd=None
    if p.o['title']: a,A=A.cut(.20,.02,False); hd=(a,p.T('title',.1))
    T_=p.Ts('items',.12,.82); n=len(T_); R=min(A.w/(n*2.55),A.h*.24); r=np.random.RandomState(3); cr=[(r.uniform(-.6,.6),r.uniform(-.6,.6),r.uniform(.07,.20)) for _ in range(11)]; arc=A.h*(.16 if not A.wide else .12); z=min(R*.42,54)
    def paint(S,t):
        cv=S.cv; hd and ttl(B,cv,p.o['title'],hd[0],t,hd[1],110)
        for i in range(n):
            u=(i+.5)/n; x=A.x+A.w*u; y=A.cy+arc*(2*u-1)**2*1.4-arc*.6; k=P(t,B.t0+.05+.07*i,.7,POP); f=P(t,T_[i]-.05,.9,EASY); ph=(i+1.)/n*f
            if k<=.01: continue
            i<n-1 and [cv.drawCircle(x+A.w/n*(.36+.09*j),y+(arc*(2*(u+1./n)-1)**2*1.4-arc*1.4*(2*u-1)**2)*(.36+.09*j),3.2,fill('#8FF0FF',.7*k)) for j in range(4)]
            cv.save(); cv.translate(x,y); cv.scale(k,k); haze(cv,0,0,R*2.1,'#6FB4FF',.42*ph); q=crc_(0,0,R); cv.drawPath(q,dgrad(-R,-R,R,R,['#1A2478','#0A1050'])); cv.save(); cv.clipPath(q,True); L=skia.Path(); L.addArc(skia.Rect.MakeLTRB(-R,-R,R,R),-90,180); e=(1-2*ph); g=skia.Path(); g.addOval(skia.Rect.MakeLTRB(-R*abs(e),-R,R*abs(e),R)); L=skia.Op(L,g,skia.PathOp.kDifference_PathOp if e>0 else skia.PathOp.kUnion_PathOp); ph>.01 and (cv.clipPath(L,True),cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=rad((-R*.2,-R*.3),R*1.6,['#FFFFFF','#E6EEFF','#9FB4E8'],[0,.5,1]))),[cv.drawCircle(a*R,b*R,c*R,fill('#A9BCE8',.45)) for a,b,c in cr]); cv.restore(); cv.drawPath(q,stroke('#8FF0FF',2.5,.55)); cv.restore(); s_=p.o['items'][i]; zz=fit(s_,PS,z,A.w/n*.94); put_(cv,s_,PS,zz,x,y+R+z*1.55,'#FFFFFF','c',(.35+.65*f)*min(1,k))
    return paint
def crc_(x,y,r): q=skia.Path(); q.addCircle(x,y,r); return q
@pic('things that belong together, a plan that makes sense, a network, parts of one whole','stars light up on their words, lines of light run from one to the next until a figure is there',least=2.9,items=(['Aqoon','Xirfad','Dad','Fursad'],(14,3,6)),title=('',26),group='liis',snd=(('items','shimmer-short-soft',.0,-15.),),soon=.45)
def xiddigo(B,p):
    A=B.A; hd=None
    if p.o['title']: a,A=A.cut(.20,.02,False); hd=(a,p.T('title',.1))
    T_=p.Ts('items',.10,.80); n=len(T_); K=[(.12,.66),(.32,.26),(.52,.60),(.74,.18),(.90,.56),(.62,.86)][:n]; K=[(x/ (max(q[0] for q in K)+.10)*1.0,y) for x,y in K]; Q=[(A.x+A.w*x,A.y+A.h*(.06+.78*y)) for x,y in K]; z=min(A.w*.056,A.h*.075,56)
    def star(cv,x,y,r,k,t): haze(cv,x,y,r*3.4,'#6FD8FF',.75*k); q=skia.Path(); m=.20; [ (q.moveTo if i==0 else q.lineTo)(x+r*(1.5 if i%2==0 else m*1.6)*k*math.cos(math.radians(45*i+90)),y+r*(1.5 if i%2==0 else m*1.6)*k*math.sin(math.radians(45*i+90))) for i in range(8)]; q.close(); cv.drawPath(q,fill('#FFFFFF')); cv.drawCircle(x,y,r*.34*k,fill('#FFFFFF'))
    def paint(S,t):
        cv=S.cv; hd and ttl(B,cv,p.o['title'],hd[0],t,hd[1],110)
        for i in range(n):
            x,y=Q[i]; e=P(t,B.t0+.1,.5); cv.drawCircle(x,y,5,fill('#FFFFFF',.6*e)); k=P(t,T_[i]-.05,.6,POP)*(1+.07*math.sin(t*3+i))
            if i: g=P(t,T_[i]-.45,.5,EASY); a=Q[i-1]; g>0 and (cv.drawLine(*a,mix(a[0],x,g),mix(a[1],y,g),stroke('#35C8FF',13,.35,MaskFilter=bmask(7))),cv.drawLine(*a,mix(a[0],x,g),mix(a[1],y,g),stroke('#DDF6FF',4.5)))
            if i==n-1 and n>3: g=P(t,T_[i]+.35,.7,EASY); a=Q[0]; g>0 and cv.drawLine(x,y,mix(x,a[0],g),mix(y,a[1],g),stroke('#DDF6FF',2.5,.40))
        for i in range(n): x,y=Q[i]; k=P(t,T_[i]-.05,.6,POP)*(1+.07*math.sin(t*3+i)); k>.01 and (star(cv,x,y,z*.62,k,t),board(B,cv,p.o['items'][i],x,y+(z*2.2 if K[i][1]>.4 else -z*2.2) if K[i][1]<.8 or True else 0,z*.86,P(t,T_[i]+.10,.5,POP),None,False,A,A.w*(.44 if n<5 else .30)))
    return paint
@pic('what turns around you: priorities, the things of your life, one centre and what belongs to it','a glowing planet with the main word; icons with names circle round it on their ways',least=2.8,centre=('Adiga',12),items=(['Qoys','Shaqo','Caafimaad'],(14,2,4)),icons=(['home','briefcase','heartbeat'],(18,0,4)),group='liis',snd=(('items','click-tap-soft',.0,-11.),))
def meere(B,p):
    A=B.A; T_=p.Ts('items',.20,.82); n=len(T_); I=p.o['icons']; R=min(A.w*.155,A.h*.21); z=min(A.w*.045,A.h*.055,44)
    def paint(S,t):
        cv=S.cv; C=B.T; k0=P(t,B.t0+.05,.8,POP); cx,cy=A.cx,A.cy-A.h*.02; W_=[]
        for i in range(n): rx=min(A.w*.46,R*(2.0+.62*i))if n>1 else R*2.2; ry=min(A.h*.44,rx*(.50 if A.wide else .74)*1.); a=math.radians(15*(t-B.t0)-70+360./n*i); W_.append((rx,ry,a)); e=P(t,B.t0+.25+.1*i,.9,EASY); q=oval_(cx,cy,rx,ry); cv.drawPath(trim(q,0,max(.01,e)),stroke('#8FC8FF',2.8,.45))
        def draw(i):
            rx,ry,a=W_[i]; k=P(t,T_[i]-.05,.6,POP); d=math.sin(a); s=z*2.7*(.86+.18*d); x,y=cx+rx*math.cos(a),cy+ry*math.sin(a)
            if k>.01: tile(B,cv,I[i] if i<len(I) else 'star',x,y,s,k); s_=p.o['items'][i]; zz=fit(s_,PS,z*.92,A.w*.36); ww=tw(s_,PS,zz); put_(cv,s_,PS,zz,clamp(x,A.x+ww/2,A.x1-ww/2),y+s*.5+zz*1.15,'#FFFFFF','c',min(1,k))
        [draw(i) for i in range(n) if math.sin(W_[i][2])<0]; haze(cv,cx,cy,R*2.3,'#3A8BFF',.75*k0); r=R*k0; q=crc_(cx,cy,r); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=rad((cx-r*.4,cy-r*.45),r*1.9+.1,['#9FE4FF',C.acc,'#0A1A80','#050A40'],[0,.42,.80,1]))); cv.save(); cv.clipPath(q,True); [cv.drawPath(oval_(cx+math.sin(t*.25+j)*r*.3,cy+(j-2)*r*.40,r*1.3,r*.07),fill('#FFFFFF',.10)) for j in range(5)]; cv.restore(); cv.drawPath(q,stroke('#BFF0FF',3,.7)); zc=fit(p.o['centre'],PJ,R*.60,R*1.66); put_(cv,p.o['centre'],PJ,zc,cx,cy+zc*.35,'#FFFFFF','c',P(t,p.T('centre',.05),.4)); [draw(i) for i in range(n) if math.sin(W_[i][2])>=0]
    return paint
@pic('he says something himself that counts: his promise, his advice, his opinion (only with the speaker)','he is large in the picture, the sky round him; the words come out of a soft cloud above him',least=2.6,word=('adigaa [awooda] leh',28),group='isaga',him=True,lay=('weyn',),layw=('weyn',),snd=(('word','shimmer-short-soft',.0,-13.),))
def isaga(B,p):
    t1=p.T('word',.3); A=B.A
    def paint(S,t): cv=S.cv; e=P(t,t1-.4,1.2,EASY); [cloud(cv,A.x+A.w*(.2+.3*i)+bob(t,i,12,.5),A.y1-A.h*.02+(1-e)*60,A.w*.5,i,.8*e,i%2) for i in range(3)] if B.tall else None; ttl(B,cv,p.o['word'],A,t,t1,190,'c' if B.tall else 'l')
    return paint
