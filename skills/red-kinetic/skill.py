"""Red Kinetic Talk: he stays in the picture; beside him the words themselves act: they climb, fall, break, press, run. White page, black cards, one red."""
from studio.side import *
from studio.side import _photo
from studio.skill import Skill
AR,MO='archivo-900','montserrat-700-normal'
def turn0(F,i): return (slash_((1,-1)[i%2]),.85) if i%3==1 else (soft(20),.95)
def slash_(d):
    """a red blade crosses the page, behind it is the next one"""
    def f(A,B,k):
        H,W=A.shape[:2]; e=EASY(k); o=A.copy(); s_=.32*H; x=(-s_-160)+(W+2*s_+320)*e; x=x if d>0 else W-x; a=np.ascontiguousarray(np.zeros((H,W,4),np.uint8)); sf,cv=on(a); q=[(x+s_*.5,0),(x-s_*.5,H)]; far=-W*2 if d>0 else W*3; cv.drawPath(poly(q+[(far,H),(far,0)],True),fill('#FFFFFF')); sf.flushAndSubmit(); m=a[...,3:4].astype(np.float32)/255; o=A*(1-m)+B*m; a[:]=0; w=150*math.sin(math.pi*clamp(k))+30; cv.drawPath(poly([(q[0][0]-w*.5,0),(q[0][0]+w*.5,0),(q[1][0]+w*.5,H),(q[1][0]-w*.5,H)],True),fill('#E3122B')); cv.drawPath(poly([(q[0][0]+w*.5,0),(q[0][0]+w*.9,0),(q[1][0]+w*.9,H),(q[1][0]+w*.5,H)],True),fill('#0B0B0D')); sf.flushAndSubmit(); m=a[...,3:4].astype(np.float32)/255; return np.clip(o*(1-m)+a[...,:3],0,255).astype(np.uint8)
    return f
def ground(B,S,t):
    C=B.T; W,H=B.W,B.H; j=B.mood%3; cv=S.cv; R=max(W,H)*.46; P_=((.92,.10),(.05,.92)) if j==0 else ((.08,.12),(.95,.80)) if j==1 else ((.5,-.05),(.95,.95))
    for i,(x,y) in enumerate(P_): haze(cv,x*W+bob(t,i,40,.35),y*H+bob(t,i+3,34,.28),R*(1.,.85)[i],C.blush,.62-.14*i)
    return page(B,['#FFFFFF','#FFFFFF','#FFFDFD','#FDF6F6'])
def window(B,S,q,r_,k,t,front):
    x,y,w,h,r=r_; cv=S.cv; a=min(1.,k*1.6)
    if not front: soft_(cv,q,26,34,.34*a); return
    if k<.05 or r<4: r<4 and k>.3 and cv.drawLine(x+w,y,x+w,y+h*P(k,.4,.6,LIN),stroke(B.T.acc,5,a)); return
    for u,l,c,sw in ((t*.10,.24,B.T.acc,6.),(t*.10+.5,.24,B.T.acc,6.)): runedge(cv,q,u,l,c,sw,a)
SK=Skill('red-kinetic','Red Kinetic Talk','2D',(MO,MO),'tone',accent='#E3122B',run=1,rs=1.,first=1.6,lead=.85,
  look='a white page with red breath in it; black glossy cards with a red line that runs round their edge; glass tiles; very heavy black letters with one red word. The words do what they mean: they climb, fall, break, press, run',
  good='talks, advice, motivation, strong opinions, mistakes, warnings, sport, business',second=('#1D4ED8',),colours='the red takes your first colour; black and white stay',place=beside,into=LIVE,turn=over,turn0=turn0,ground=ground,window=window,test=beside_test,sub='tone',
  subs=lambda F:dict(ink='#0B0B0D',key=F.tint('#E3122B',0,.85),keyw=cmix(F.tint('#FF4256',0,.85),'#FFFFFF',.30),skew=.17))
pic=pics(SK); test=beside_test
def tone(F): a=F.tint('#E3122B',0,.85); return Tone(n='red',bg=['#FFFFFF']*4,glow=a,ink='#0B0B0D',acc=a,body='#0B0B0D',warm=a,low=cmix(a,'#000000',.55),blush=cmix(a,'#FFFFFF',.72),f=(AR,MO),dark=False,caps=False)
def runedge(cv,q,u,l,c,w,a=1.):
    u%=1.
    for a0,a1 in ((u,min(1.,u+l)),(0.,u+l-1.)):
        if a1>a0: cv.drawPath(trim(q,a0,a1),stroke(c,w,a))
class Card:
    """a black card in space: with C.on(): paint with 0,0 = its middle"""
    def __init__(s,B,S,cx,cy,w,h,t,t0,ry=-10.,rz=0.,r=34,red=False,z=0.):
        s.k=P(t,t0,.85,POP if False else SWIFT); s.B,s.S,s.w,s.h=B,S,w,h; e=1-s.k; cv=S.cv; C=B.T; s.q=rrp(-w/2,-h/2,w,h,r); s.ry=ry*(1+1.6*e)+bob(t,z,1.6,.8); s.rx=4+18*e+bob(t,z+2,1.,.7); s.cx,s.cy,s.rz=cx,cy+120*e,rz; s.cv=cv; s.a=min(1.,s.k*2.2)
        if s.k<=0: return
        cv.saveLayerAlpha(None,int(255*s.a)) if s.a<1 else cv.save(); soft_(cv,rrp(cx-w/2+10,s.cy-h/2+16,w-20,h-10,r),34,40,.34); slab(cv,cx,s.cy,s.q,24,('#1A0508',C.low) if not red else (cmix(C.acc,'#000000',.6),cmix(C.acc,'#000000',.35)),dgrad(-w/2,-h/2,w/2,h/2,['#1B1B1F','#0A0A0C','#050506']) if not red else dgrad(-w/2,-h/2,w/2,h/2,[cmix(C.acc,'#FFFFFF',.10),C.acc,cmix(C.acc,'#000000',.18)]),s.ry,s.rx,rz); cv.save(); plane(cv,cx,s.cy,s.ry,s.rx,rz); runedge(cv,s.q,t*.13+z*.3,.20,C.acc if not red else '#FFFFFF',5.); cv.drawPath(s.q,stroke('#FFFFFF',1.4,.10)); cv.clipPath(s.q,True); cv.drawPath(poly([(-w*.5,-h*.5),(-w*.05,-h*.5),(-w*.35,h*.5),(-w*.5,h*.5)],True),fill('#FFFFFF',.030))
    def __enter__(s): return s.cv
    def __exit__(s,*a):
        if s.k>0: s.cv.restore(); s.cv.restore()
def tile(B,cv,icon,cx,cy,s,t,t0,ry=-18.,rx=8.,rz=0.,dark=False,blur=0.,k=None,spin=0.):
    """a glass tile with a drawing in it"""
    k=P(t,t0,.8,POP) if k is None else k
    if k<=.01: return
    C=B.T; cv.save(); blur and cv.saveLayer(None,skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur,blur))); q=rrp(-s/2,-s/2,s,s,s*.25); ry_=ry+bob(t,cx,5,.9)+spin; soft_(cv,rrp(cx-s*.42*k,cy-s*.36*k,s*.84*k,s*.84*k,s*.2),s*.14,s*.10,.30,cmix(C.acc,'#000000',.35))
    f=dgrad(-s/2,-s/2,s/2,s/2,['#FFFFFF',cmix(C.acc,'#FFFFFF',.80),cmix(C.acc,'#FFFFFF',.52)]) if not dark else dgrad(-s/2,-s/2,s/2,s/2,['#2A2A30','#0B0B0D'])
    def paint(c): c.save(); c.clipPath(q,True); c.drawPath(poly([(s*.10,-s),(s*.36,-s),(-s*.12,s),(-s*.38,s)],True),fill('#FFFFFF',.34 if not dark else .07)); c.restore(); c.drawPath(rrp(-s/2+3,-s/2+3,s-6,s-6,s*.24),stroke('#FFFFFF',s*.018,.85 if not dark else .16)); ico(c,icon,0,0,s*.54,C.acc if not dark else '#FFFFFF',1.9,P(t,t0+.25,.8,EASY))
    slab(cv,cx,cy,q,s*.16,(cmix(C.acc,'#000000',.30),cmix(C.acc,'#FFFFFF',.12)) if not dark else ('#000000','#2A0A0F'),f,ry_,rx+bob(t,cx+2,3,.8),rz,k,paint=paint); blur and cv.restore(); cv.restore()
def podium(B,cv,cx,y,w,t,t0):
    """a round black stage with a red ring under it; the things stand on y"""
    k=P(t,t0,.9,SWIFT); w=w*k; h=w*.25
    if k<=0: return
    C=B.T; soft_(cv,oval_(cx,y+h*.55,w*.50,h*.5),h*.35,h*.40,.35); [cv.drawPath(oval_(cx,y+d,w/2,h/2),fill(c)) for d,c in ((h*.42,C.acc),(h*.36,'#0A0A0C'),(h*.28,'#0E0E11'),(h*.18,'#121216'),(h*.08,'#16161B'))]; cv.drawPath(oval_(cx,y,w/2,h/2),skia.Paint(AntiAlias=True,Shader=rad((cx,y-h*.1),w*.5,['#3A3A42','#17171B','#08080A'],[0,.45,1.]))); cv.drawPath(oval_(cx,y,w/2-2,h/2-2),stroke('#FFFFFF',2,.20)); cv.save(); cv.clipPath(oval_(cx,y,w/2,h/2),True); haze(cv,cx,y,w*.30,C.acc,.42); cv.restore()
def tag(B,cv,txt,x,y,size,t,t0,maxw=600,al='c',bg=None,fg='#FFFFFF',rz=0.):
    """a small red board with capitals"""
    k=P(t,t0,.5,POP); T_=txt.upper(); f=MO; z=fit(T_,f,size,maxw-size*1.3,.05); w=tw(T_,f,z,.05)+z*1.3; x0=x-w/2 if al=='c' else x if al=='l' else x-w
    if k<=.01: return w
    cv.save(); cv.translate(x0+w/2,y); cv.rotate(rz); cv.scale(k,k); q=rrp(-w/2,-z*.95,w,z*1.9,z*.36); soft_(cv,q,8,12,.28,bg or B.T.acc); cv.drawPath(q,fill(bg or B.T.acc)); put_(cv,T_,f,z,0,z*.36,fg,'c',1.,.05); cv.restore(); return w
def head(B,cv,txt,w,h,t,t0,z=30):
    """the small heading at the top left of a black card"""
    if txt: lab(cv,txt.upper(),MO,fit(txt.upper(),MO,z,w*.8,.14),-w/2+48,-h/2+68,t,t0,'#FFFFFF','l',.14); cv.drawRect(skia.Rect.MakeXYWH(-w/2+48,-h/2+90,54*P(t,t0+.15,.5),5),fill(B.T.acc))
CLK=(('word','click-latch-firm',.0,-9.),)
# ================================================================ the words act
@pic('something begins or stands in the middle: one thing, one idea, a time, a problem, a tool (icon = an english word)','a glass tile with a drawing lands on a black stage, two small ones float, the word below',least=2.4,word=('dib u [dhac]',22),icon=('hourglass',18),icons=(['clock','calendar'],(18,0,2)),group='shay',snd=(('word','stone-touch',.0,-8.),))
def shay(B,p):
    A=B.A; t1=p.T('word',.3); q,g=(A.cut(.52,.02,True)[::-1] if A.wide else A.cut(.72)[::-1]); s=min(g.w*.44,g.h*.46); y=g.cy+g.h*.24
    def paint(S,t):
        cv=S.cv; podium(B,cv,g.cx,y,min(g.w*.86,s*2.1),t,B.t0+.15); k=fall_(t,t1-.45,.62); up_=(1-k)*g.h*.62 if t>t1-.45 else 9e3
        for i,n in enumerate(p.o['icons'][:2]): tile(B,cv,n,g.cx+(-1,1)[i]*g.w*(.37,.40)[i],g.cy+g.h*(-.30,.02)[i]+bob(t,i,12),s*(.42,.34)[i],t,B.t0+.4+.15*i,(24,-26)[i],10,(-10,12)[i],blur=(3.5,6.)[i])
        up_<5e3 and tile(B,cv,p.o['icon'],g.cx,y-s*.60-up_-abs(bob(t,0,5)),s,t,t1-.5,-16,6,k=1.); b=t-t1-.0
        0<b<.7 and [cv.drawCircle(g.cx+math.cos(a)*s*(.6+b*1.1),y+math.sin(a)*s*.16-b*60+b*b*160,5*(1-b/.7),fill(B.T.acc)) for a in np.linspace(.2,6.,14)]
        title(B,cv,p.o['word'],q,t,t1,170,'l' if A.wide else 'c','m',skew=.0)
    return paint
@pic('something goes up: growth, progress, better, more, success, income','the letters of the word climb like a stair, a red arrow draws itself above them',least=2.5,word=('kor',9),label=('',24),group='eray',snd=(('word','foley-wood-touch',.0,-8.),),soon=.45)
def koris(B,p):
    A=B.A.inn(B.A.w*.02,B.A.h*.02); w=p.o['word'].upper(); n=len(w); t1=p.T('word',.3); f=AR; rise=A.h*(.44 if not A.wide else .40); z=min(A.w*.94/max(.1,tw(w,f,1.,.02)),(A.h*.88-rise)/1.12); W_=tw(w,f,z,.02); x0=A.cx-W_/2; L=glyphs_(w,f,z,x0); base=A.y1-A.h*.10
    def paint(S,t):
        cv=S.cv; C=B.T; pts=[]
        for i,(c,x,a) in enumerate(L):
            k=P(t,t1-.25+i*.09,.75,POP); y=base-rise*(i/(max(1,n-1)))**1.1*k; h=base-y+A.h*.06
            if t<t1-.25+i*.09: continue
            q=rrp(x-2,y+z*.09,a-z*.02,h,8); cv.drawPath(q,vgrad(y,base+A.h*.06,['#141417','#2A2A30'])) ; cv.drawRect(skia.Rect.MakeXYWH(x-2,y+z*.09,a-z*.02,7),fill(C.acc)); cv.drawPath(tpath(c,f,z,x,y,'l'),fill(C.acc if i==n-1 else C.ink)); pts.append((x+a/2,y-z*.92))
        if n>1:
            Q=curve([(L[0][1]+L[0][2]*.2,base-z*.98),(x0+W_*.5,base-rise*.42-z*1.02),(x0+W_*.97,base-rise-z*1.06)]); k=P(t,t1+.35,1.0,EASY)
            if k>0: cv.drawPath(part(Q,0,k),stroke(C.acc,16)); x,y,d=along(Q,k); cv.save(); cv.translate(x,y); cv.rotate(d); cv.drawPath(poly([(34,0),(-22,-34),(-10,0),(-22,34)],True),fill(C.acc)); cv.restore()
        p.o['label'] and tag(B,cv,p.o['label'],A.x,A.y+30,34,t,p.T('label',.6),A.w*.55,'l')
    return paint
def glyphs_(txt,f,z,x0,tr=.02):
    o=[]
    for i,c in enumerate(txt): o.append((c,x0+(tw(txt[:i],f,z,tr)+(tr*z if i else 0)),tw(c,f,z)))
    return o
@pic('something goes down: loss, failure, falling, giving up, prices drop, tired','the word stands, then its letters come loose one after another, fall and stay lying',least=2.7,word=('hoos',10),label=('',24),group='eray',snd=(('word','foley-wood-touch',.5,-7.),))
def dhac(B,p):
    A=B.A; w=p.o['word'].upper(); f=AR; t1=p.T('word',.3); z=min(A.w*.96/tw(w,f,1.,.02),A.h*.52); L=glyphs_(w,f,z,A.cx-tw(w,f,z,.02)/2); r=np.random.RandomState(5); R=[(r.uniform(-34,34),r.uniform(.0,.05)) for _ in L]; base=A.y+A.h*.10+z*.74; fl=A.y1-A.h*.06; od=r.permutation(len(L))
    def paint(S,t):
        cv=S.cv; C=B.T; [cv.drawPath(tpath(c,f,z,x,base,'l'),stroke(C.ink,2.5,.16)) for c,x,a in L]
        cv.drawLine(A.x,fl+8,A.x+A.w*P(t,B.t0+.1,.8),fl+8,stroke(C.ink,6))
        for i,(c,x,a) in enumerate(L):
            t0=t1+.40+od[i]*.13; k=clamp((t-t0)/.62); e=k*k; q=P(t,B.t0+.25+i*.05,.5); y=mix(base,fl-R[i][1]*A.h,e); rot=R[i][0]*e*(1 if k<1 else 1-.12*math.exp(-(t-t0-.62)*7)*math.cos((t-t0)*30)); sh=max(0.,1-abs(t-t0)/.25)*3*math.sin(t*70)
            if q<=0: continue
            cv.save(); cv.translate(x+a/2+sh,y-z*.36*mix(1.,.72,e)); cv.rotate(rot); g=mix(1.,.80,e); cv.scale(g,g); cv.drawPath(tpath(c,f,z,0,z*.36,'c'),fill(cmix(C.ink,C.acc,e) if od[i]%2==0 else C.ink,min(1,q*2))); cv.restore()
            u=t-t0-.62
            0<u<.5 and [cv.drawCircle(x+a/2+d*u*260,fl-abs(d)*40*math.sin(u*6.28),7*(1-u*2),fill('#8A8A92',.7)) for d in (-1.,-.5,.5,1.)]
        p.o['label'] and tag(B,cv,p.o['label'],A.cx,A.y+A.h*.10+z*.9+50,34,t,p.T('label',.7),A.w*.8)
    return paint
@pic('something breaks or is parted: a promise, a habit, a relation, a rule, the end of something','a red cut goes through the word, its two halves slide apart',least=2.4,word=('jab',10),label=('',26),group='eray',snd=(('word','click-latch-firm',.10,-6.),))
def goyn(B,p):
    A=B.A; w=p.o['word'].upper(); f=AR; t1=p.T('word',.35); z=min(A.w*.98/tw(w,f,1.,.0),A.h*.80); sy=clamp(A.h*.42/(z*.74),1.,1.7); q=xform(tpath(w,f,z,0,z*.37,'c'),1,sy,A.cx,A.cy); W_=tw(w,f,z); x0,x1=A.cx-W_/2-60,A.cx+W_/2+60; ya,yb=A.cy+z*.22,A.cy-z*.22; zs=z*sy
    def paint(S,t):
        cv=S.cv; C=B.T; k=P(t,t1+.05,.22,LIN); o=P(t,t1+.22,.7,SWIFT)+.10*P(t,t1+.9,3.,LIN); a=P(t,B.t0+.2,.5)
        for s_ in (-1,1):
            c=poly([(x0-900,ya+(x0-900-x0)*(yb-ya)/(x1-x0)),(x1+900,yb+900*(yb-ya)/(x1-x0)),(x1+900,A.cy+s_*3000),(x0-900,A.cy+s_*3000)],True); cv.save(); cv.translate(s_*-26*o,s_*z*.10*o); cv.rotate(s_*-1.6*o); cv.clipPath(c,True); cv.drawPath(q,fill(C.ink if s_<0 else cmix(C.ink,C.acc,o),a)); cv.restore()
        g=max(0.,1-P(t,t1+.35,.5)); k>0 and g>0 and cv.drawPath(poly([(x0,ya),(mix(x0,x1,k),mix(ya,yb,k)-7*g),(mix(x0,x1,k)+30,mix(ya,yb,k)),(mix(x0,x1,k),mix(ya,yb,k)+7*g)],True),fill(C.acc,g))
        o>0 and [cv.drawPath(poly([(X:=mix(x0+60,x1-60,(i*.37)%1)+(i%5-2)*90*o,Y:=mix(ya,yb,(i*.37)%1)+((i%3)-1)*200*o*o),(X+12+i%7,Y+6),(X+4,Y+15)],True),fill(C.acc if i%2 else C.ink,max(0.,1-o))) for i in range(18)]
        p.o['label'] and tag(B,cv,p.o['label'],A.cx,min(A.y1-40,A.cy+zs*.5+80),38,t,p.T('label',.65),A.w*.9)
    return paint
@pic('weight and pressure: debt, stress, work that is too much, a problem on somebody','a large black block with the heavy word comes down and squeezes the small word under it',least=2.6,heavy=('deyn',12),under=('adiga',12),group='eray',snd=(('heavy','stone-touch',.12,-5.),))
def culays(B,p):
    A=B.A; f=AR; h=p.o['heavy'].upper(); u_=p.o['under'].upper(); t1=p.T('heavy',.3); bw=A.w*(.96 if not A.wide else .74); bh=A.h*.50; z=min(bw*.86/tw(h,f,1.),bh*.62); zu=min(bw*.70/tw(u_,f,1.),A.h*.30); fl=A.y1-A.h*.05
    def paint(S,t):
        cv=S.cv; C=B.T; k=clamp((t-t1+.15)/.34); e=k*k; sq=P(t,t1+.17,.35,SWIFT)*(1-.12*P(t,t1+.5,.4)); sh=1-.60*sq; a=P(t,B.t0+.2,.5); top=fl-zu*.80*sh; y=mix(A.y-bh*1.8,top-bh-10,e); j=(math.sin(t*60)*7*max(0,1-(t-t1-.19)/.35)) if t>t1+.19 else 0.
        cv.drawLine(A.x,fl+12,A.x1,fl+12,stroke(C.ink,6,a)); cv.save(); cv.translate(A.cx,fl); cv.scale(1+.26*sq,sh); cv.drawPath(tpath(u_,f,zu,0,0,'c'),fill(C.acc,a)); cv.restore()
        if t>t1-.15:
            q=rrp(A.cx-bw/2,y+j,bw,bh,30); soft_(cv,q,24,30,.30*e); cv.drawPath(q,dgrad(A.cx-bw/2,y,A.cx+bw/2,y+bh,['#26262B','#0B0B0D','#050506'])); runedge(cv,q,t*.12,.22,C.acc,6); put_(cv,h,f,z,A.cx,y+j+bh/2+z*.37,'#FFFFFF'); [cv.drawCircle(A.cx+s_*bw*.44,y+j+o,9,fill('#3A3A42')) for s_ in (-1,1) for o in (bh*.12,bh*.88)]
        if t>t1+.19: [cv.drawLine(A.cx+s_*(bw*.52),fl-20-i*34,A.cx+s_*(bw*.52+(50+20*i)*P(t,t1+.19,.3)),fl-34-i*52,stroke(C.acc,7,max(0.,1-(t-t1-.19)/.6))) for s_ in (-1,1) for i in range(3)]
    return paint
@pic('speed: fast, now, do not wait, time runs, urgent','the word races in with lines of wind, brakes, leans and trembles; a row of arrows runs on',least=2.3,word=('degdeg',12),label=('',26),group='eray',snd=lambda S,p,e,F:S.air(max(p.t0,e.get('word',p.t0+1.)-.45),e.get('word',p.t0+1.)+.35,db=-9.),soon=.45)
def orod(B,p):
    A=B.A; w=p.o['word'].upper(); f=AR; t1=p.T('word',.3); z=min(A.w*.90/tw(w,f,1.),A.h*.46); W_=tw(w,f,z); r=np.random.RandomState(3); L=[(r.rand(),r.rand(),r.rand()) for _ in range(26)]; y=A.cy+z*.30
    def paint(S,t):
        cv=S.cv; C=B.T; k=P(t,t1-.45,.75,SWIFT); v=1-k; x=A.cx-(A.w*1.5)*v; lean=.20+.55*v
        for a,b,c in L: s_=((t*(1.0+c)+a)%1.25); X=A.x-160+s_*(A.w+320); l=(110+260*c)*(1+1.4*v); Y=A.cy-z*.95+b*z*1.85; al=.8*math.sin(math.pi*clamp(s_/1.25))*P(t,B.t0+.1,.5); cv.drawLine(X,Y,X+l,Y,stroke(C.acc if c>.62 else '#C9C9CF' if c>.3 else C.ink,3+5*c,al))
        if t>t1-.45:
            for g in range(5,0,-1): cv.save(); cv.translate(x-g*(26+130*v),y); cv.skew(-lean,0); cv.drawPath(tpath(w,f,z,0,0,'c'),fill(C.acc,.10+.02*(5-g))); cv.restore()
            q=tpath(w,f,z,0,0,'c'); cv.save(); cv.translate(x+math.sin(t*41)*1.6,y); cv.skew(-lean,0); cv.drawPath(q,stroke('#FFFFFF',18)); cv.drawPath(q,fill(C.ink)); cv.restore()
        n=7; X0=A.cx-W_*.42; dx=W_*.84/(n-1); yy=y+z*.36; g=min(34.,dx*.32)
        for i in range(n): a=.18+.82*max(0.,1-abs(((t*2.2)%1.4)*n/1.0-i)*.55); u=P(t,t1+.2+i*.05,.3); cv.drawPath(poly([(X0+i*dx-g*.6,yy-g),(X0+i*dx+g*.5,yy),(X0+i*dx-g*.6,yy+g)]),stroke(C.acc,g*.42,a*u))
        p.o['label'] and tag(B,cv,p.o['label'],A.cx,A.cy-z*.72-30,38,t,p.T('label',.6),A.w*.9)
    return paint
# ================================================================ cards
@pic('what did not work, what to stop, mistakes, plans that were left (each is crossed out on its word)','a black card with rows; on the word a red line runs through the row and a ✕ springs up',least=3.0,items=(['Qorshe','Hadaf','Yool'],(20,2,4)),label=('Horay u dhacay',26),icons=(['file','target','flag'],(18,0,4)),group='liis',snd=(('items','click-latch-firm',.15,-8.),))
def tirtir(B,p):
    A=B.A; T_=p.Ts('items',.15,.85); n=len(T_); w=min(A.w*.97,1040); h=min(A.h*.96,n*170+190); rh=(h-190)/n
    def paint(S,t):
        with (K:=Card(B,S,A.cx,A.cy,w,h,t,B.t0+.12,-11 if B.mood%2 else 11)) as cv:
            if K.k<=0: return
            head(B,cv,p.o['label'],w,h,t,B.t0+.5)
            for i,(x,u) in enumerate(zip(p.o['items'],T_)):
                y=-h/2+140+rh*(i+.5); a=P(t,B.t0+.45+.10*i,.5); s=min(rh*.62,96); q=rrp(-w/2+46,y-s/2,s,s,s*.24); cv.drawPath(q,fill('#1D1D22',a)); I=p.o['icons']; ico(cv,I[i] if i<len(I) else ('file','target','flag','star')[i%4],-w/2+46+s/2,y,s*.56,B.T.acc,2.,a); d=P(t,u,.35,EASY); zz=fit(x,MO,min(62,rh*.42),w-s*2-190); X=-w/2+46+s+34+(1-a)*40; ww=tw(x,MO,zz); put_(cv,x,MO,zz,X,y+zz*.35,cmix('#FFFFFF','#7E7E88',d),'l',a); d>0 and cv.drawLine(X-10,y+3,X-10+(ww+20)*d,y-3,stroke(B.T.acc,zz*.13)); g=P(t,u+.15,.45,POP); r=s*.36; cx=w/2-46-r
                if g>.01: cv.save(); cv.translate(cx,y); cv.scale(g,g); cv.drawCircle(0,0,r,fill(B.T.acc)); m=r*.38; cv.drawLine(-m,-m,m,m,stroke('#FFFFFF',r*.22)); cv.drawLine(m,-m,-m,m,stroke('#FFFFFF',r*.22)); cv.restore()
                i<n-1 and cv.drawLine(-w/2+46,y+rh/2,w/2-46,y+rh/2,stroke('#FFFFFF',1.5,.09*a))
    return paint
@pic('how much, how high, danger, level, limit, quality: a needle on a scale (value 0 to 100)','a black card with a round scale; the needle swings to the value, a red stamp falls on it',least=2.8,value=('30%',5),label=('Halista',20),low=('hoose',12),high=('sare',12),stamp=('uma ahan',16),group='tiro',snd=(('stamp','stone-touch',.10,-6.),))
def cabbir(B,p):
    A=B.A; v=pct(p.o['value']); t1=p.T('value',.3); t2=max(p.T('stamp',.65),t1+.7); w=min(A.w*.98,1060); h=min(A.h*.96,w*.92,820); R=min(w*.36,h*.41); cy=R*.62-h*.02
    def paint(S,t):
        with (K:=Card(B,S,A.cx,A.cy,w,h,t,B.t0+.12,12 if B.mood%2 else -12)) as cv:
            if K.k<=0: return
            C=B.T; head(B,cv,p.o['label'],w,h,t,B.t0+.5); a=P(t,B.t0+.4,1.0,EASY); k=v*P(t,t1-.1,1.1,bez(.3,1.25,.5,1.))+.012*math.sin(t*5.); ring(cv,0,cy,R,R*.17,1.,'#2B2B32',180.,1.,'round',180*a); k>0 and ring(cv,0,cy,R,R*.17,1.,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=R*.17,StrokeCap=skia.Paint.kRound_Cap,Shader=lin((-R,0),(R,0),[C.low,C.acc,cmix(C.acc,'#FFFFFF',.25)])),180.,1.,'round',180*k)
            for i in range(11): d=math.radians(180+18*i); b=.78 if i%5 else .72; a>i/11 and cv.drawLine(R*b*math.cos(d),cy+R*b*math.sin(d),R*.84*math.cos(d),cy+R*.84*math.sin(d),stroke('#FFFFFF',3,.35))
            d=math.radians(180+180*k); n_=(-math.sin(d),math.cos(d)); L=R*.74*a; cv.drawPath(poly([(n_[0]*13,cy+n_[1]*13),(L*math.cos(d),cy+L*math.sin(d)),(-n_[0]*13,cy-n_[1]*13)],True),fill('#FFFFFF')); cv.drawCircle(0,cy,R*.11,fill(C.acc)); cv.drawCircle(0,cy,R*.045,fill('#0B0B0D')); put_(cv,p.o['low'],MO,min(34,R*.13),-R,cy+R*.28,'#9A9AA4','c',a); put_(cv,p.o['high'],MO,min(34,R*.13),R,cy+R*.28,'#9A9AA4','c',a); put_(cv,count_(p.o['value'],P(t,t1-.1,1.)),AR,min(104,R*.40),0,cy+R*.50,'#FFFFFF','c',P(t,t1-.1,.4))
            if p.o['stamp'] and t>t2-.05: g=P(t,t2-.05,.26,EASY); x=p.o['stamp'].upper(); zz=fit(x,AR,min(76,R*.30),w*.62); ww=tw(x,AR,zz)+zz*.9; cv.save(); cv.translate(w*.13,-h*.04); cv.rotate(-9); cv.scale(2.1-1.1*g,2.1-1.1*g); q=rrp(-ww/2,-zz*.78,ww,zz*1.56,zz*.22); cv.drawPath(q,fill('#0A0A0C',.82*g)); cv.drawPath(q,stroke(C.acc,zz*.10,g)); put_(cv,x,AR,zz,0,zz*.36,C.acc,'c',g); cv.restore()
    return paint
@pic('a choice, a turn in the road, what was planned and what happened, one leads up and one leads down','a black card with a path that parts: one side goes on to a flag, the other bends down in red',least=3.0,start=('bilow',14),up=('hadaf',16),down=('dib u dhac',18),label=('',24),group='kala',snd=(('up','foley-wood-touch',.0,-9.),('down','click-latch-firm',.0,-8.)))
def waddo(B,p):
    A=B.A; t1,t2=p.T('up',.35),p.T('down',.65); w=min(A.w*.98,1120); h=min(A.h*.96,w*.95,800); a_,b_,c_=(-w*.40,h*.26),(-w*.02,-h*.02),(w*.34,-h*.28); Q0=curve([a_,(-w*.24,h*.20),b_]); Q1=curve([b_,(w*.14,-h*.10),c_]); Q2=curve([b_,(w*.10,h*.03),(w*.24,h*.27)])
    def paint(S,t):
        with (K:=Card(B,S,A.cx,A.cy,w,h,t,B.t0+.12,-10 if B.mood%2 else 10)) as cv:
            if K.k<=0: return
            C=B.T; head(B,cv,p.o['label'],w,h,t,B.t0+.5); [cv.drawCircle(x,y,2.2,fill('#FFFFFF',.10)) for x in np.arange(-w/2+40,w/2-20,46) for y in np.arange(-h/2+50,h/2-20,46)]
            k0,k1,k2=P(t,B.t0+.4,max(.5,min(1.,t1-B.t0-.4)),EASY),P(t,t1-.15,.9,EASY),P(t,t2-.15,.8,EASY); W_=min(w,h)*.032; cv.drawPath(part(Q0,0,k0),stroke('#FFFFFF',W_)); k1>0 and cv.drawPath(part(Q1,0,k1),stroke(cmix('#FFFFFF','#5A5A64',P(t,t2,.5)),W_)); k2>0 and cv.drawPath(part(Q2,0,k2),stroke(C.acc,W_*1.15)); zz=min(40,h*.056)
            tx=fit(p.o['start'],MO,zz,w*.36); put_(cv,p.o['start'],MO,tx,a_[0]-10,a_[1]+zz*1.9,'#B9B9C2','l',k0); g=P(t,t1+.6,.4,POP); g>0 and (cv.drawLine(c_[0],c_[1],c_[0],c_[1]-h*.15*g,stroke('#FFFFFF',7)),cv.drawPath(poly([(c_[0]+3,c_[1]-h*.15*g),(c_[0]+h*.12*g+bob(t,1,5,5),c_[1]-h*.115*g),(c_[0]+3,c_[1]-h*.075*g)],True),fill('#FFFFFF')),put_(cv,p.o['up'],MO,fit(p.o['up'],MO,zz*1.15,w*.50),c_[0]-22,c_[1]-h*.045,'#FFFFFF','r',g)); g=P(t,t2+.45,.4); g>0 and tag(B,cv,p.o['down'],w*.45,h*.365,zz*.95,t,t2+.45,w*.62,'r')
            x,y,_=along(Q0,k0) if k0<1 or t<t1-.15 else along(Q2,k2) if k2>0 else along(Q1,min(k1,.42)*1.) ; cv.drawCircle(x,y,W_*1.5,fill(C.acc,.30+.1*math.sin(t*6))); cv.drawCircle(x,y,W_*.95,fill('#FFFFFF')); cv.drawCircle(x,y,W_*.48,fill(C.acc))
    return paint
@pic('a number that counts: money, people, days, years, views (one large number)','each digit is a drum that turns and stops; a red board under it says what it is',least=2.4,number=('1500',8),label=('qof',24),group='tiro',snd=(('number','click-latch-firm',.3,-9.),))
def tiro(B,p):
    A=B.A; x=p.o['number']; n=len(x); t1=p.T('number',.3); f=AR; g=10; unit=[1. if c.isdigit() else .62 if c in '$%€kKmM+' else .34 for c in x]; w=min((A.w*.96-g*(n-1))/sum(unit),A.h*.42); h=min(w*1.55,A.h*.62); tot=sum(unit)*w+g*(n-1); y=A.cy-h*.58; z=min(h*.72/.74*.80,w*.92/tw('0',f,1.))
    def paint(S,t):
        cv=S.cv; X=A.cx-tot/2; C=B.T; dg=0
        for i,(c,u) in enumerate(zip(x,unit)):
            ww=w*u; k=P(t,B.t0+.12+i*.06,.6,SWIFT)
            if c.isdigit():
                q=rrp(X,y+(1-k)*90,ww,h,w*.16); cv.saveLayerAlpha(None,int(255*min(1,k*1.5))); soft_(cv,q,20,24,.28); cv.drawPath(q,vgrad(y,y+h,['#050506','#1C1C21','#2C2C33','#1C1C21','#050506'],[0,.25,.5,.75,1])); cv.save(); cv.clipPath(q,True); e=1-(1-clamp((t-t1+.7)/(1.15+.16*dg)))**3; v=(int(c)+10*(2+dg%2))*e
                for m in (0,1): d=(int(math.floor(v))+m)%10; o=(m-(v-math.floor(v))); cv.save(); cv.translate(X+ww/2,y+(1-k)*90+h/2+o*h*.92); cv.scale(1,max(.05,math.cos(min(1.4,abs(o)*1.15)))); put_(cv,str(d),f,z,0,z*.37,'#FFFFFF','c',1-.75*abs(o)); cv.restore()
                cv.drawRect(skia.Rect.MakeXYWH(X,y+(1-k)*90+h*.5-1.5,ww,3),fill('#000000',.55)); cv.restore(); runedge(cv,q,t*.14+i*.21,.16,C.acc,5); cv.restore(); dg+=1
            else: put_(cv,c,f,z*.8,X+ww/2,y+h/2+z*.30,C.acc,'c',k)
            X+=ww+g
        p.o['label'] and tag(B,cv,p.o['label'],A.cx,y+h+min(110,A.h*.14),min(64,A.h*.085),t,max(p.T('label',.55),t1+.3),A.w*.94)
    return paint
@pic('a habit, repetition, a circle that begins again, every day the same, the parts of a routine','words stand on a ring that turns; the one that is said comes to the front and is red',least=3.0,words=(['shaqo','hurdo','cunto','telefoon'],(12,3,5)),icon=('repeat',18),label=('',22),group='liis',snd=(('words','click-rocker-soft',.0,-9.),))
def xalqad(B,p):
    A=B.A; T_=p.Ts('words',.12,.85); n=len(T_); g=A if not p.o['label'] else (A.cut(.36)[1] if A.wide else A.cut(.16)[1]); rx=min(g.w*.40,g.h*.62); ry=min(g.h*.34,rx*.62); zz=min(66,g.w*.085)
    def paint(S,t):
        cv=S.cv; C=B.T; s=sum(P(t,u-.15,.6,EASY) for u in T_[1:]); rot=90.-360./n*s; a=P(t,B.t0+.1,1.,EASY); cv.save(); e=oval_(g.cx,g.cy,rx,ry); cv.drawPath(e,stroke('#ECD9DB',26,a)); cv.drawPath(trim(e,0,max(.01,a)),stroke(C.ink,7)); [cv.drawPath(xform(poly([(-16,-18),(14,0),(-16,18)]),1,1,g.cx+rx*math.cos(q),g.cy+ry*math.sin(q),0),stroke(C.acc,9)) if False else None for q in ()]; cv.restore()
        for i in range(3): q=math.radians(t*70+i*120); x,y=g.cx+rx*math.cos(q),g.cy+ry*math.sin(q); cv.drawCircle(x,y,9,fill(C.acc,a))
        O=[]
        for i,w in enumerate(p.o['words']): d=math.radians(rot+360./n*i); O.append((math.sin(d),i,w,g.cx+rx*math.cos(d),g.cy+ry*math.sin(d)))
        mid=False
        for d,i,w,x,y in sorted(O):
            if d>-.05 and not mid: mid=True; tile(B,cv,p.o['icon'],g.cx,g.cy-ry*.20,min(rx*.62,ry*1.05),t,B.t0+.3,-14,8)
            k=P(t,B.t0+.3+i*.08,.6,POP); m=(d+1)/2; q=max(0.,(d-.55)/.45); z=fit(w,MO,zz*(.62+.62*m),rx*1.1); ww=tw(w,MO,z)+z*1.2; X=clamp(x,g.x+ww*.5*k,g.x1-ww*.5*k)
            if k<=.01: continue
            cv.save(); cv.translate(X,y); cv.scale(k,k); r_=rrp(-ww/2,-z*.95,ww,z*1.9,z*.95); soft_(cv,r_,14,18,.26*m+.08); cv.drawPath(r_,fill(cmix('#0B0B0D',C.acc,smooth(q)))); put_(cv,w,MO,z,0,z*.35,'#FFFFFF','c',.5+.5*m); cv.restore()
        mid or tile(B,cv,p.o['icon'],g.cx,g.cy-ry*.20,min(rx*.62,ry*1.05),t,B.t0+.3,-14,8)
        if p.o['label']: h_=A.cut(.36)[0] if A.wide else A.cut(.16)[0]; title(B,cv,p.o['label'],h_,t,p.T('label',.1),120,'c')
    return paint
@pic('two against each other: this or that, before and now, them and you, wrong and right','two cards in space, a black and a red one, with a drawing and a word each; the one that counts comes forward',least=2.8,a=('shaki',14),b=('ficil',14),a_icon=('mood-sad',18),b_icon=('rocket',18),group='kala',snd=(('a','foley-wood-touch',.0,-9.),('b','foley-wood-touch',.0,-7.)))
def labo(B,p):
    A=B.A; ta,tb=p.T('a',.2),p.T('b',.6); wd=A.w>A.h*.95; w=A.w*.44 if wd else A.w*.80; h=min(A.h*.80,w*1.25) if wd else A.h*.44; ca=(A.x+A.w*.25,A.cy) if wd else (A.cx-A.w*.06,A.y+A.h*.25); cb=(A.x+A.w*.75,A.cy) if wd else (A.cx+A.w*.06,A.y+A.h*.75)
    def one(S,t,c,x,ic,t0,red,s_,on_):
        cv=S.cv; k=P(t,t0,.8,EASY); g=1+.09*k*(1 if red else 0)-(0 if red else .08*P(t,tb,.8,EASY)); cv.save(); cv.translate(*c); cv.scale(g,g); cv.translate(-c[0],-c[1])
        with (K:=Card(B,S,c[0],c[1],w,h,t,B.t0+.12+(.18 if red else 0),s_*14,s_*1.5,30,red,s_)) as v:
            if K.k>0:
                if h>w*.72: ico(v,ic,0,-h*.13,min(w*.44,h*.40),'#FFFFFF' if red else B.T.acc,1.7,P(t,t0,.8,EASY)); z=fit(x.upper(),AR,h*.17,w*.84); kin(v,x.upper(),AR,z,0,h*.36,t,t0,'#FFFFFF','c',-.01,.02,.6)
                else: ico(v,ic,-w*.31,0,h*.46,'#FFFFFF' if red else B.T.acc,1.7,P(t,t0,.8,EASY)); z=fit(x.upper(),AR,h*.30,w*.54); kin(v,x.upper(),AR,z,-w*.13,z*.36,t,t0,'#FFFFFF','l',-.01,.02,.6)
        cv.restore()
    def paint(S,t): one(S,t,ca,p.o['a'],p.o['a_icon'],ta,False,1,0); one(S,t,cb,p.o['b'],p.o['b_icon'],tb,True,-1,1); k=P(t,B.t0+.55,.5,POP); r=min(w,h)*.13; k>.01 and (S.cv.drawCircle(A.cx,A.cy,r*1.16*k,fill('#FFFFFF')),S.cv.drawCircle(A.cx,A.cy,r*k,fill(B.T.ink)),put_(S.cv,'VS',AR,r*.80*k,A.cx,A.cy+r*.29*k,'#FFFFFF'))
    return paint
@pic('steps, stages, first second third, a row of examples','cards stand one behind the other in depth; each comes to the front on its word and turns red',least=3.0,items=(['Qorshe','Bilow','Joogtee'],(14,3,5)),icons=(['pencil','player-play','repeat'],(18,0,5)),group='liis',snd=(('items','foley-fabric-touch',.0,-7.),))
def kaarar(B,p):
    A=B.A; T_=p.Ts('items',.10,.85); n=len(T_); w=min(A.w*.60,A.h*.62) if not A.wide else min(A.w*.34,A.h*.70); h=w*1.22
    if h>A.h*.86: h=A.h*.86; w=h/1.22
    def paint(S,t):
        cv=S.cv; cur=-.0+sum(P(t,u-.2,.7,EASY) for u in T_[1:]); I=p.o['icons']; O=[]
        for i in range(n): d=i-cur; O.append((abs(d),i,d))
        for ad,i,d in sorted(O,reverse=True):
            k=P(t,B.t0+.12+.08*i,.8,SWIFT); X=A.cx+(d*(A.w*.30 if not A.wide else A.w*.24))/(1+.22*ad); z=1-.17*min(3,ad); q=max(0.,1-ad); Q=rrp(-w/2,-h/2,w,h,w*.09); y=A.cy+(1-k)*200+bob(t,i,6)
            if k<=0: continue
            cv.saveLayerAlpha(None,int(255*min(1,k*2)*clamp(1.7-.5*ad))) ; soft_(cv,rrp(X-w*z/2,y-h*z/2,w*z,h*z,w*.08),26,30,.32); C=B.T; c0=cmix('#1E1E23',C.acc,smooth(q)); slab(cv,X,y,Q,22,('#1A0508',C.low),dgrad(-w/2,-h/2,w/2,h/2,[cmix(c0,'#FFFFFF',.08),c0,cmix(c0,'#000000',.35)]),-d*17,3,0,z); cv.save(); plane(cv,X,y,-d*17,3,0,0,z); runedge(cv,Q,t*.13+i*.3,.18,'#FFFFFF' if q>.5 else C.acc,5); put_(cv,'%d'%(i+1),AR,w*.15,-w*.40,-h*.36,'#FFFFFF','l',.55); ico(cv,I[i] if i<len(I) else 'star',0,-h*.05,w*.40,'#FFFFFF',1.7,P(t,T_[i]-.1,.7,EASY) if i else P(t,B.t0+.4,.7,EASY)); x=p.o['items'][i]; zz=fit(x,AR,w*.17,w*.86); put_(cv,x,AR,zz,0,h*.36,'#FFFFFF','c',.35+.65*smooth(q)); cv.restore(); cv.restore()
        [cv.drawRRect(rr(A.cx-(n*44)/2+i*44,min(A.y1-8,A.cy+h*.5+44),32,9,4),fill(B.T.acc if i<=cur+.4 else '#D9D9DE')) for i in range(n)]
    return paint
@pic('a question to the one who looks: why, what, who, how','a giant question mark whose dot is a red ball that drops and rolls in; the question beside it',least=2.4,q=('maxaa kuu [diiday]',30),group='eray',snd=(('q','foley-wood-touch',.25,-8.),),soon=.45)
def suaal(B,p):
    A=B.A; t1=p.T('q',.25); a,b=A.cut(.36,.03,True) if A.wide else A.cut(.58); H_=min(a.h*.94,a.w*1.5); x0,y0=a.cx,a.cy-H_*.5; s=H_/700.; Q=curve([(-150,175),(-140,60),(0,-5),(150,70),(150,215),(40,330),(0,420),(0,500)],220)*s+[x0,y0+14*s]; r=58*s
    def paint(S,t):
        cv=S.cv; C=B.T; k=P(t,t1-.30,.95,EASY); w=100*s; g=part(Q,0,k)
        if k>0: [cv.drawPath(xform(g,1,1,d*1.5,d*2.),stroke(C.low if d>4 else '#26262B',w)) for d in range(16,0,-2)]; cv.drawPath(g,stroke(C.ink,w)); cv.drawPath(xform(g,1,1,-w*.20,-w*.10),stroke('#FFFFFF',w*.07,.22))
        e=fall_(t,t1+.35,.62); y=mix(a.y-300,y0+650*s,e) if t>t1+.35 else -999; sq=1-.22*max(0,1-abs(t-t1-.35-.385)/.10); t>t1+.35 and (soft_(cv,oval_(x0,y0+718*s,r*1.1*e,r*.18),0,14,.35),cv.save(),cv.translate(x0,y),cv.scale(2-sq,sq),cv.drawCircle(0,0,r,skia.Paint(AntiAlias=True,Shader=rad((-r*.35,-r*.4),r*1.6,[cmix(C.acc,'#FFFFFF',.55),C.acc,C.low],[0,.45,1]))),cv.restore())
        title(B,cv,p.o['q'],b,t,t1,150,'l' if A.wide else 'c','m',how='up')
    return paint
@pic('a secret, the answer, what nobody tells you, the reason: something is opened','two black doors swing open; red light falls out and the word stands in it',least=2.6,word=('sirta',14),label=('',24),group='shay',snd=(('word','foley-wood-touch',-.25,-7.),))
def albaab(B,p):
    A=B.A; t1=p.T('word',.4); w=min(A.w*.96,A.h*1.30); h=min(A.h*.90,w*1.02); x0,y0=A.cx-w/2,A.cy-h/2; f=AR; z=min(w*.84/tw(p.o['word'].upper(),f,1.),h*.36)
    def paint(S,t):
        cv=S.cv; C=B.T; a=P(t,B.t0+.10,.7,SWIFT); k=P(t,t1-.40,1.0,EASY); q=rrp(x0,y0,w,h,26); cv.saveLayerAlpha(None,int(255*min(1,a*1.4))); soft_(cv,q,30,38,.34); cv.save(); cv.clipPath(q,True); cv.drawRect(skia.Rect.MakeXYWH(x0,y0,w,h),skia.Paint(Shader=rad((A.cx,A.cy),w*.75,[cmix(C.acc,'#FFFFFF',.24),C.acc,C.low],[0,.5,1.])))
        for i in range(12): d=math.radians(i*30+t*9); cv.drawPath(poly([(A.cx,A.cy),(A.cx+w*math.cos(d-.07),A.cy+w*math.sin(d-.07)),(A.cx+w*math.cos(d+.07),A.cy+w*math.sin(d+.07))],True),fill('#FFFFFF',.07*k))
        e=P(t,t1-.05,.7,POP); e>.01 and (cv.save(),cv.translate(A.cx,A.cy),cv.scale(e,e),cv.drawPath(tpath(p.o['word'].upper(),f,z,5,z*.37+7,'c'),fill(C.low,.55)),put_(cv,p.o['word'].upper(),f,z,0,z*.37,'#FFFFFF'),cv.restore()); p.o['label'] and put_(cv,p.o['label'],MO,fit(p.o['label'],MO,h*.07,w*.8),A.cx,A.cy+z*.37+h*.13,'#FFFFFF','c',P(t,p.T('label',.7),.5)); cv.restore()
        for s_ in (-1,1):
            cv.save(); M_=(A.cx+s_*w/2); ang=s_*78*k; plane(cv,M_,A.cy,ang,0,0,0,1.,2000.); X=0 if s_<0 else -w/2; d=skia.Rect.MakeXYWH(X,-h/2,w/2,h); cv.drawRect(d,dgrad(X,-h/2,X+w/2,h/2,['#26262B','#0D0D10','#060607'])); [cv.drawPath(rrp(X+w*.05,o*h,w*.40,h*.38,12),stroke('#FFFFFF',3,.12)) for o in (-.44,.06)]; cv.drawCircle(-s_*(w/2-34),0,14,fill(C.acc)); cv.drawRect(d,fill('#000000',.35*k)); cv.restore()
        runedge(cv,q,t*.12,.2,C.acc,6); cv.restore()
    return paint
@pic('percent, progress, how much is left, almost done, half (value 0 to 100)','the word is a glass that fills with red up to the value; the number climbs with the level',least=2.6,word=('dadaal',10),value=('75%',5),group='tiro',snd=lambda S,p,e,F:S.air(e.get('value',p.t0+1.)-.1,e.get('value',p.t0+1.)+1.2,db=-12.))
def buuxi(B,p):
    A=B.A; f=AR; w=p.o['word'].upper(); v=pct(p.o['value']); t1=p.T('value',.4); z=min(A.w*.94/tw(w,f,1.),A.h*.56); sy=clamp(A.h*.40/(z*.74),1.,1.75); base=A.cy+z*.30*sy+A.h*.06; q=xform(tpath(w,f,z,0,0,'c'),1,sy,A.cx,base); b=q.getBounds(); zn=min(A.h*.20,A.w*.20)
    def paint(S,t):
        cv=S.cv; C=B.T; k=v*P(t,t1-.15,1.5,EASY); a=P(t,B.t0+.15,.6); y=mix(b.bottom()+14,b.top()-14,k); x=np.linspace(b.left()-30,b.right()+30,90); am=10+16*(1-P(t,t1+1.,1.5)); cv.drawPath(q,fill('#F1E6E7',a)); cv.save(); cv.clipPath(q,True)
        for o,c,ph in ((-9,cmix(C.acc,'#FFFFFF',.45),0.),(0,C.acc,1.4)): cv.drawPath(poly([(float(i),float(y+o+am*math.sin(i*.012+t*3.+ph)+am*.4*math.sin(i*.027-t*4.))) for i in x]+[(b.right()+40,b.bottom()+40),(b.left()-40,b.bottom()+40)],True),fill(c)) if k>0 else None
        [cv.drawCircle(b.left()+(i*.137%1)*b.width(),b.bottom()-((t*.35+i*.21)%1)*(b.bottom()-y),3+i%4*2,fill('#FFFFFF',.35)) for i in range(14) if k>.05]; cv.restore(); cv.drawPath(q,stroke(C.ink,max(5.,z*.022),a)); x_=b.right()-8; tx=min(x_,A.x1-20); cv.drawLine(b.left(),b.bottom()+34,b.left()+b.width()*a,b.bottom()+34,stroke('#DCDCE2',12)); k>0 and cv.drawLine(b.left(),b.bottom()+34,b.left()+b.width()*k,b.bottom()+34,stroke(C.acc,12)); put_(cv,count_(p.o['value'],k/max(.01,v)),f,zn,A.cx,b.top()-zn*.42,C.acc,'c',P(t,t1-.15,.4))
    return paint
@pic('he says something himself that counts: his promise, his advice, his opinion (only with the speaker)','he is large in the picture, a very heavy word comes up above him letter by letter',least=2.6,word=('waa inaad [bilowdaa]',28),group='isaga',him=True,lay=('weyn',),layw=('weyn',),snd=CLK)
def isaga(B,p):
    A=B.A; t1=p.T('word',.3)
    def paint(S,t): z,y,w=title(B,S.cv,p.o['word'],A,t,t1,230,'l' if A.wide else 'c','m'); k=P(t,t1+.5,.6,EASY); not B.tall and S.cv.drawRect(skia.Rect.MakeXYWH(A.x,y+z*.30,A.w*.34*k,12),fill(B.T.acc))
    return paint
