"""Apple Glass Film: warm paper, black, one orange; the things of a phone, large and calm: switch, slider, clock, calendar, search, messages, battery. They are touched and they answer."""
from studio.side import *
from studio.skill import Skill
UB,ON,OB='unbounded-700-normal','onest-700','onest-800-normal'
def lift(A,B,k):
    """the page lies back and gets small, the next one comes up like a sheet"""
    H,W=A.shape[:2]; e=bez(.32,.72,.0,1.)(clamp(k)); a=np.ascontiguousarray(np.zeros((H,W,4),np.uint8)); sf,cv=on(a); cv.clear(skia.Color(18,17,16)); z=1-.09*e; im=lambda x:skia.Image.fromarray(np.ascontiguousarray(np.dstack([x,np.full((H,W),255,np.uint8)])),colorType=skia.kBGRA_8888_ColorType); cv.save(); cv.translate(W/2,H*.5-H*.012*e); cv.scale(z,z); q=rrp(-W/2,-H/2,W,H,70*e); cv.clipPath(q,True); cv.drawImage(im(A),-W/2,-H/2,SMP); cv.drawPath(q,fill('#000000',.42*e)); cv.restore(); y=H*(1-e); cv.save(); q=rrp(0,y,W,H+90,70*(1-e)); soft_(cv,q,-10,40,.35*(1-e)); cv.clipPath(q,True); cv.drawImage(im(B),0,y,SMP); cv.restore(); sf.flushAndSubmit(); return a[...,:3].copy()
def turn0(F,i): return (lift,.95) if i%2==0 else (soft(20),.95)
def ground(B,S,t):
    C=B.T; W,H=B.W,B.H; haze(S.cv,W*(.85 if B.mood%2 else .15)+bob(t,0,30,.3),H*.10,max(W,H)*.42,'#FFFFFF',.75); haze(S.cv,W*(.10 if B.mood%2 else .92),H*.95,max(W,H)*.40,cmix(C.acc,'#F6E3CF',.72),.34); return page(B,['#F3EFE8','#EEEAE3','#EBE6DD','#E4DED3'])
def window(B,S,q,r_,k,t,front):
    cv=S.cv; a=min(1.,k*1.6)
    if not front: soft_(cv,q,30,40,.26*a,'#3A2E1E'); return
    if r_[4]>4: cv.drawPath(q,stroke('#FFFFFF',7,.92*a)); cv.drawPath(q,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=2.5,Shader=lin((r_[0],r_[1]),(r_[0]+r_[2],r_[1]+r_[3]),[('#FFFFFF',a),('#C9C2B6',.5*a),('#FFFFFF',a)])))
SK=Skill('apple-glass','Apple Glass Film','2D',(OB,OB),'tone',accent='#F26A1B',run=1,rs=1.,first=1.6,
  look='warm paper, black very wide letters, one orange; white cards and real glass; large calm things of a phone (switch, slider, clock, calendar, search, messages, battery) that are touched and answer',
  good='products, apps, services, clear explanations, habits and time, advice, a calm serious talk',second=('#0A7A5A',),colours='the orange takes your first colour; paper, black and glass stay',place=beside,into=LIVE,turn=over,turn0=turn0,ground=ground,window=window,test=beside_test,sub='tone',
  subs=lambda F:dict(ink='#1A1713',key=F.tint('#E85D0C',0,.8),keyw=cmix(F.tint('#FF9A52',0,.8),'#FFFFFF',.25)))
pic=pics(SK); test=beside_test
def tone(F): a=F.tint('#F26A1B',0,.85); return Tone(n='glass',bg=['#EEEAE3']*4,glow=a,ink='#14110E',acc=a,body='#14110E',warm=a,low=cmix(a,'#000000',.4),mute='#8D867B',f=(UB,ON),dark=False,caps=False)
CARD='#FFFFFF'
def card(cv,x,y,w,h,r=44,c=CARD,a=1.,sh=.16): q=rrp(x,y,w,h,r); soft_(cv,q,22,34,sh*a,'#4A3A24'); cv.drawPath(q,fill(c,a)); return q
def glass(cv,q,a=1.,blur=16.,tint=.34):
    """milky glass: what lies behind it shines through, its edge catches light"""
    b=q.getBounds()
    if a<=0: return
    soft_(cv,q,16,26,.16*a,'#4A3A24'); cv.save(); cv.clipPath(q,True); cv.drawPath(q,fill('#FFFFFF',tint*a)); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((0,b.top()),(0,b.bottom()),[('#FFFFFF',.50*a),('#FFFFFF',.06*a),('#FFFFFF',.20*a)],[0,.45,1.]))); cv.restore(); cv.drawPath(q,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=3.,Shader=lin((b.left(),b.top()),(b.right(),b.bottom()),[('#FFFFFF',a),('#FFFFFF',.25*a),('#FFFFFF',.95*a)])))
def touch(cv,x,y,t,t0,r=44):
    """a finger tip: it comes, presses at t0 and goes"""
    k=P(t,t0-.45,.35)*(1-P(t,t0+.35,.35)); g=1-.22*max(0,1-abs(t-t0)/.14)
    if k>0: cv.drawCircle(x,y+(1-k)*60,r*g,fill('#1A1713',.26*k)); cv.drawCircle(x,y+(1-k)*60,r*g,stroke('#FFFFFF',4,.8*k))
    u=(t-t0)/.55
    0<u<1 and cv.drawCircle(x,y,r*(1+1.3*u),stroke('#1A1713',5*(1-u),.30*(1-u)))
def arrive(cv,A,t,t0,d=.8,dy=110):
    """the whole drawing comes up softly; returns 0..1"""
    k=P(t,t0,d,SWIFT); cv.translate(0,dy*(1-k)); return k
TT=dict(title=('',26))
@pic('a decision, switch it on or off, begin, stop, activate, say yes','a very large switch; a finger touches it, the knob slides over and the colour comes on',least=2.4,on=('BILOW',12),off=('SUGIN',12),title=('',26),group='go',snd=(('on','click-rocker-soft',.0,-5.),))
def daar(B,p):
    A,hd=heading(B,None,p,B.A); t1=p.T('on',.45); w=min(A.w*.80,A.h*1.15,820); h=w*.52; x,y=A.cx-w/2,A.cy-h*.66
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); cv.save(); k0=arrive(cv,A,t,B.t0+.05); k=P(t,t1,.55,bez(.4,1.25,.4,1.)); q=rrp(x,y,w,h,h/2); soft_(cv,q,30,40,.20*k0,'#4A3A24'); cv.drawPath(q,fill(cmix('#D9D3C8',C.acc,clamp(k)),k0)); cv.save(); cv.clipPath(q,True); cv.drawPath(q,stroke('#000000',h*.10,.10*k0,MaskFilter=bmask(h*.06))); cv.restore(); st=1+.22*math.sin(math.pi*clamp((t-t1)/.5)); r=h*.43; kx=mix(x+h/2,x+w-h/2,k); kn=rrp(kx-r*st,y+h/2-r,2*r*st,2*r,r); soft_(cv,kn,14,18,.30*k0); cv.drawPath(kn,vgrad(y,y+h,['#FFFFFF','#ECE8E1'])); g=P(t,t1+.35,.4,POP); g>0 and cv.drawPath(trim(poly([(kx-r*.38,y+h*.5+r*.02),(kx-r*.08,y+h*.5+r*.32),(kx+r*.42,y+h*.5-r*.28)]),0,min(1,g)),stroke(C.acc,r*.17))
        z=min(A.h*.13,96); a=1-P(t,t1,.25); yy=y+h+z*1.5; put_(cv,p.o['off'],UB,fit(p.o['off'],UB,z,A.w),A.cx,yy,C.mute,'c',a*k0); title(B,cv,p.o['on'],Area(A.x,yy-z*.9,A.w,z*1.1),t,t1+.10,z,'c','m',col=C.ink); touch(cv,mix(x+h/2,x+w-h/2,P(t,t1,.4)),y+h*.62,t,t1,h*.17); cv.restore()
    return paint
@pic('more, less, volume, effort, price up, quality: something is raised to a value (0 to 100)','a glass slider; the finger pulls it up, the number runs along',least=2.5,value=('80%',6),label=('Dadaal',18),icon=('flame',18),title=('',26),group='tiro',snd=lambda S,p,e,F:S.air(e.get('value',p.t0+1)-.1,e.get('value',p.t0+1)+1.,db=-13.))
def jiid(B,p):
    A,hd=heading(B,None,p,B.A); v=pct(p.o['value']); t1=p.T('value',.35); up=not A.wide and A.h>A.w*.8; w,h=(min(A.w*.42,A.h*.40),A.h*.94) if up else (A.w*.96,min(A.h*.34,260)); x,y=(A.cx-w*1.10,A.cy-h/2) if up else (A.cx-w/2,A.cy-h*.15); r=min(w,h)*.30
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); cv.save(); k0=arrive(cv,A,t,B.t0+.05); k=mix(.10,v,P(t,t1-.1,1.1,EASY)); q=rrp(x,y,w,h,r); soft_(cv,q,26,36,.20*k0,'#4A3A24'); cv.drawPath(q,fill('#DDD6CA',k0)); cv.save(); cv.clipPath(q,True); f=skia.Rect.MakeLTRB(x,y+h*(1-k),x+w,y+h) if up else skia.Rect.MakeLTRB(x,y,x+w*k,y+h); cv.drawRect(f,vgrad(y,y+h,[cmix(C.acc,'#FFFFFF',.28),C.acc])); cv.drawRect(skia.Rect.MakeXYWH(x+w*.30,f.top()+22,w*.40,9) if up else skia.Rect.MakeXYWH(f.right()-30,y+h*.30,9,h*.40),fill('#FFFFFF',.9)); cv.restore(); cv.drawPath(q,stroke('#FFFFFF',4,.8*k0)); s=min(w,h)*.42; ix,iy=(x+w/2,y+h-s*.95) if up else (x+s*.95,y+h/2); ico(cv,p.o['icon'],ix,iy,s,'#FFFFFF',2.1,P(t,B.t0+.3,.8,EASY)); n=count_(p.o['value'],k/max(.01,v) if k<v else 1.)
        if up: zz=min(A.w*.20,A.h*.20); X=x+w+A.w*.07; mw=A.x1-X; put_(cv,n,UB,fit(p.o['value'],UB,zz,mw),X,A.cy+zz*.1,C.ink,'l',k0); put_(cv,p.o['label'],ON,fit(p.o['label'],ON,zz*.44,mw),X,A.cy+zz*.85,C.mute,'l',k0); touch(cv,x+w*.5,f.top()+27,t,t1-.05,w*.13) if t<t1+.2 else None
        else: zz=min(A.h*.24,150); put_(cv,n,UB,zz,A.x1-A.w*.02,y-zz*.38,C.ink,'r',k0); put_(cv,p.o['label'],ON,fit(p.o['label'],ON,zz*.5,max(60,min(A.w*.45,A.w*.92-tw(p.o['value'],UB,zz)))),A.x+A.w*.02,y-zz*.42,C.mute,'l',k0)
        cv.restore()
    return paint
@pic('news, messages, somebody writes, many things ask for you, the phone does not stop','messages drop in one after another as glass, the older ones move down and get small',least=2.8,items=(['Fariin cusub','Shaqo degdeg ah','Kulan 10:00'],(24,2,4)),icons=(['message-circle','mail','calendar'],(18,0,4)),sub=('hadda',16),title=('',26),group='fariin',snd=(('items','click-tap-soft',.0,-6.),),soon=.45)
def ogeysiis(B,p):
    A,hd=heading(B,None,p,B.A); T_=p.Ts('items',.10,.80); n=len(T_); w=min(A.w,980); h=min(w*.24,A.h/(n+.35)); I=p.o['icons']
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t)
        for i in range(n):
            k=P(t,T_[i],.75,bez(.25,1.2,.4,1.)); d=sum(P(t,u,.7,SWIFT) for u in T_[i+1:])
            if k<=0: continue
            z=.86+.14*k; y=A.cy-(h*1.12)*(n-1)/2+d*h*1.12-(1-k)*170+(-h*1.12*0); al=min(1,k*2); cv.save(); cv.translate(A.cx,y+0); cv.scale(z,z); q=rrp(-w/2,-h/2,w,h,h*.30); last=d<.5; glass(cv,q,al,14,.62) ; s=h*.58; x0=-w/2+h*.21; sq=rrp(x0,-s/2,s,s,s*.24); cv.drawPath(sq,dgrad(x0,-s/2,x0+s,s/2,[cmix(C.acc,'#FFFFFF',.2),C.acc] if last else ['#3A3630','#14110E'])); ico(cv,I[i] if i<len(I) else 'bell',x0+s/2,0,s*.56,'#FFFFFF',2.,min(1,k)); zz=fit(p.o['items'][i],ON,h*.27,w-s-h*.8); put_(cv,p.o['items'][i],ON,zz,x0+s+h*.20,h*(-.02),C.ink,'l',al); cv.drawRRect(rr(x0+s+h*.20,h*.13,w*.34,h*.075,9),fill('#B9B2A6',.7)); put_(cv,p.o['sub'],ON,h*.15,w/2-h*.24,-h*.17,C.mute,'r',al); cv.restore()
    return paint
@pic('time, an hour, how long, soon, late, waiting','a large clock with an orange ring; its hands run to the time, the ring closes',least=2.5,time=('08:30',5),label=('saaka',18),title=('',26),group='waqti',snd=lambda S,p,e,F:S('time-clock',p.t0+.5,db=-12.,cut=max(.8,min(2.6,p.end-p.t0-.9))))
def saacad(B,p):
    A,hd=heading(B,None,p,B.A); m=re.findall(r'\d+',p.o['time']); hh,mm=(int(m[0]) if m else 8)%24,int(m[1]) if len(m)>1 else 0; g,b=(A.cut(.55,.05,True) if A.wide else A.cut(.74)); R=min(g.w,g.h)*.47; t1=p.T('time',.4)
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); k0=P(t,B.t0+.05,.8,SWIFT); k=P(t,B.t0+.35,max(.9,t1-B.t0+.2),EASY); cx,cy=g.cx,g.cy; cv.save(); cv.translate(cx,cy); cv.scale(.86+.14*k0,.86+.14*k0); q=crc_(0,0,R*.84); soft_(cv,q,26,38,.24*k0,'#4A3A24'); cv.drawPath(q,fill('#FFFFFF',k0)); ring(cv,0,0,R*.94,R*.085,1,'#DDD6CA',-90,k0); ring(cv,0,0,R*.94,R*.085,k*.9999 if mm==0 else k*max(.12,mm/60),C.acc)
        for i in range(60): d=math.radians(i*6); L=.075 if i%5==0 else .03; cv.drawLine(R*.77*math.cos(d),R*.77*math.sin(d),R*(.77-L)*math.cos(d),R*(.77-L)*math.sin(d),stroke(C.ink if i%5==0 else '#B9B2A6',R*(.020 if i%5==0 else .009),k0))
        M=(mm/60.+hh%12)*k+ (1-k)*(hh%12-2.4); am=math.radians((M%1)*360-90); ah=math.radians(M*30-90); cv.drawLine(0,0,R*.40*math.cos(ah),R*.40*math.sin(ah),stroke(C.ink,R*.070,k0)); cv.drawLine(0,0,R*.64*math.cos(am),R*.64*math.sin(am),stroke(C.ink,R*.045,k0)); s_=math.radians(t*60%360-90); cv.drawLine(-R*.12*math.cos(s_),-R*.12*math.sin(s_),R*.68*math.cos(s_),R*.68*math.sin(s_),stroke(C.acc,R*.016,k0)); cv.drawCircle(0,0,R*.045,fill(C.acc,k0)); cv.restore()
        zz=min(b.h*.60 if not A.wide else b.h*.24,b.w*.24); y=b.cy+zz*.1 if not A.wide else b.cy; kin(cv,p.o['time'],UB,zz,b.cx if not A.wide else b.x,y,t,t1-.1,C.ink,'c' if not A.wide else 'l',-.01,.03,.7,'up'); p.o['label'] and line_(B,cv,p.o['label'],b.cx if not A.wide else b.x,y+zz*.72,zz*.42,b.w,t,p.T('label',.6),C.acc,'c' if not A.wide else 'l')
    return paint
def crc_(x,y,r): q=skia.Path(); q.addCircle(x,y,r); return q
@pic('days, a month, a date, every day, a deadline, keep going day after day (days = how many are done)','a calendar sheet; day after day is filled with orange, the last one is circled',least=2.8,month=('Janaayo',12),days=('21',2),label=('maalmood',18),group='waqti',snd=(('days','click-tap-soft',.0,-8.),))
def bil(B,p):
    A=B.A; m=re.search(r'\d+',p.o['days']); n=int(clamp(int(m.group(0)) if m else 21,1,31)); t1=p.T('days',.4); g,b=(A.cut(.56,.05,True) if A.wide else A.cut(.78)); w=min(g.w*.96,g.h*1.0); h=min(g.h,w*1.02); x,y=g.cx-w/2,g.cy-h/2; c=w*.90/7; r0=(h*.76)/5
    def paint(S,t):
        cv=S.cv; C=B.T; cv.save(); k0=arrive(cv,A,t,B.t0+.05); card(cv,x,y,w,h,w*.06,a=k0); cv.save(); cv.clipPath(rrp(x,y,w,h,w*.06),True); cv.drawRect(skia.Rect.MakeXYWH(x,y,w,h*.17),fill(C.acc,k0)); cv.restore(); put_(cv,p.o['month'],UB,fit(p.o['month'],UB,h*.078,w*.6),x+w*.06,y+h*.113,'#FFFFFF','l',k0); [cv.drawRRect(rr(x+w*(.72+.10*i),y-h*.035,w*.030,h*.075,9),fill(C.ink,k0)) for i in (0,1,2)]; q=clamp((t-B.t0-.5)/max(.5,t1-B.t0-.3))
        for d in range(1,32):
            i,j=(d-1)%7,(d-1)//7; X,Y=x+w*.05+c*(i+.5),y+h*.20+r0*(j+.5); e=P(t,B.t0+.45+(d/n)*max(.4,t1-B.t0-.45),.35,POP) if d<=n else 0.; r=min(c,r0)*.40
            e>0 and cv.drawCircle(X,Y,r*e,fill(C.acc if d==n else cmix(C.acc,'#FFFFFF',.62))); zz=r*.86; put_(cv,'%d'%d,ON,zz,X,Y+zz*.35,'#FFFFFF' if d==n and e>.4 else C.ink if d<=n else '#B9B2A6','c',k0)
            if d==n: g_=P(t,t1+.05,.6,EASY); ring(cv,X,Y,r*1.30,r*.16,g_,C.ink)
        cv.restore(); zz=min(b.h*(.62 if not A.wide else .26),b.w*.26); X=b.cx if not A.wide else b.x
        if A.wide: kin(cv,p.o['days'],UB,zz,X,b.cy,t,t1,C.ink,'l'); line_(B,cv,p.o['label'],X,b.cy+zz*.62,zz*.42,b.w,t,p.T('label',.6),C.acc,'l')
        else: s_=p.o['days']+' '+p.o['label']; zz=fit(s_,UB,zz*.85,b.w); title(B,cv,'%s [%s]'%(p.o['days'],p.o['label']) if p.o['label'] else p.o['days'],b,t,t1,zz,'c','m',n=1)
    return paint
@pic('searching, a question to the internet, how do I…, looking for something','a glass search field; the question is typed, answers slide out under it',least=2.8,q=('sida loo bilaabo',28),rows=(['Talaabada 1aad','Qalabka','Tusaale'],(24,1,3)),title=('',26),group='fariin',snd=lambda S,p,e,F:S.row('click-tap-soft',[e.get('q',p.t0+.6)+i*.11 for i in range(9)],db=-13.))
def raadi(B,p):
    A,hd=heading(B,None,p,B.A); t0=p.T('q',.15); d=.055*len(p.o['q']); T_=p.Ts('rows',.55,.85); w=min(A.w,1100); h=min(w*.155,A.h*.19); n=len(p.o['rows']); tot=h*1.25+n*h*.98; y=A.cy-tot/2
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); k0=P(t,B.t0+.05,.7,SWIFT); ww=w*mix(.55,1.,k0); q=rrp(A.cx-ww/2,y,ww,h,h/2)
        for i,(x,u) in enumerate(zip(p.o['rows'],T_)):
            k=P(t,max(u,t0+d+.1+.15*i),.6,SWIFT); Y=y+h*1.25+i*h*.98-(1-k)*h*.8
            if k>0: card(cv,A.cx-w/2+h*.1,Y,w-h*.2,h*.86,h*.24,a=k,sh=.10); s=h*.40; cv.drawCircle(A.cx-w/2+h*.56,Y+h*.43,s*.62,fill(cmix(C.acc,'#FFFFFF',.80 if i else 0),k)); ico(cv,'arrow-up-right',A.cx-w/2+h*.56,Y+h*.43,s*.72,C.acc if i else '#FFFFFF',2.4,k); put_(cv,x,ON,fit(x,ON,h*.33,w-h*1.7),A.cx-w/2+h*1.12,Y+h*.55,C.ink,'l',k)
        glass(cv,q,k0,14,.7); ico(cv,'search',A.cx-ww/2+h*.52,y+h*.5,h*.48,C.ink,2.3,P(t,B.t0+.3,.6,EASY)); m=int(clamp((t-t0)/max(.1,d))*len(p.o['q'])); zz=fit(p.o['q'],ON,h*.38,w-h*2.1); s_=p.o['q'][:m]; put_(cv,s_ or ' ',ON,zz,A.cx-w/2+h*.98,y+h*.63,C.ink,'l') if s_.strip() else None; X=A.cx-w/2+h*.98+(tw(s_,ON,zz) if s_.strip() else 0)+6; int(t*2.2)%2==0 and k0>.9 and cv.drawRect(skia.Rect.MakeXYWH(X,y+h*.28,5,h*.44),fill(C.acc)); m_=ipath('microphone')[0]; ico(cv,'microphone',A.cx+ww/2-h*.52,y+h*.5,h*.42,C.mute,2.1,k0)
    return paint
@pic('something is running, being made, on its way, or is ready: an order, a delivery, a download','a small black island at the top opens like water into a black card with a running line; at the end a tick',least=2.7,name=('Shaqadaada',18),state=('Way socotaa',22),done=('Waa diyaar',18),icon=('package',18),group='go',snd=(('done','click-rocker-soft',.0,-5.),))
def jasiirad(B,p):
    A=B.A; t0=p.T('name',.12); t1=max(p.T('done',.75),t0+1.2); w=min(A.w,1080); h=min(w*.46,A.h*.62)
    def paint(S,t):
        cv=S.cv; C=B.T; a=P(t,B.t0+.05,.5,POP); k=P(t,min(t0,B.t0+.9),.75,bez(.3,1.18,.4,1.)); W_,H_=mix(w*.30,w,k),mix(w*.085,h,k); y=A.cy-h*.5*k-w*.04*(1-k); q=rrp(A.cx-W_/2*a,y,W_*a,H_,mix(w*.0425,h*.20,k)); soft_(cv,q,26,36,.36); cv.drawPath(q,fill('#050505')); cv.drawPath(q,stroke('#FFFFFF',2,.10))
        if k>.3:
            j=clamp((k-.45)/.5); cv.save(); cv.clipPath(q,True); s=h*.42; x0=A.cx-w/2+h*.14; sq=rrp(x0,y+h*.14,s,s,s*.26); cv.drawPath(sq,dgrad(x0,y,x0+s,y+s,[cmix(C.acc,'#FFFFFF',.25),C.acc])); f=P(t,t1,.45,POP); ico(cv,p.o['icon'],x0+s/2,y+h*.14+s/2,s*.58,'#FFFFFF',1.9,j,a=1-min(1,f)); f>0 and ico(cv,'check',x0+s/2,y+h*.14+s/2,s*.66*f,'#FFFFFF',3.,1.); X=x0+s+h*.12; mw=A.cx+w/2-X-h*.12; put_(cv,p.o['name'],OB,fit(p.o['name'],OB,h*.155,mw),X,y+h*.32,'#FFFFFF','l',j); g=P(t,t1,.3); z=fit(p.o['state'],ON,h*.105,mw); put_(cv,p.o['state'],ON,z,X,y+h*.48,'#A9A39A','l',j*(1-g)); put_(cv,p.o['done'],ON,fit(p.o['done'],ON,h*.105,mw),X,y+h*.48,C.acc,'l',g); u=clamp((t-B.t0-.8)/max(.4,t1-B.t0-.8)); u=u*u*(3-2*u); L=w-h*.28; cv.drawLine(x0+8,y+h*.78,x0+L-8,y+h*.78,stroke('#2C2A27',h*.055)); cv.drawLine(x0+8,y+h*.78,x0+8+(L-16)*u,y+h*.78,stroke(C.acc,h*.055,j)); cv.drawCircle(x0+8+(L-16)*u,y+h*.78,h*.050*j,fill('#FFFFFF')); cv.restore()
    return paint
@pic('a secret, private, safe, access, only for you: something is unlocked','a lock on glass; six points fill one after another, the lock springs open and the word appears',least=2.7,word=('Waa furan',16),label=('Geli furaha',20),group='shay',snd=lambda S,p,e,F:(S.row('click-tap-soft',[e.get('word',p.t0+1.6)-1.0+i*.14 for i in range(6)],db=-10.),S('foley-metal-tick',e.get('word',p.t0+1.6),db=-5.)))
def furfur(B,p):
    A=B.A; t1=p.T('word',.55); w=min(A.w*.92,A.h*1.05); h=min(A.h*.96,w*1.02); cx,cy=A.cx,A.cy; s=h*.34
    def paint(S,t):
        cv=S.cv; C=B.T; cv.save(); k0=arrive(cv,A,t,B.t0+.05); haze(cv,cx-w*.25,cy-h*.2,w*.42,C.acc,.65*k0); haze(cv,cx+w*.30,cy+h*.25,w*.36,cmix(C.acc,'#FFD9A8',.5),.7*k0); glass(cv,rrp(cx-w/2,cy-h/2,w,h,w*.09),k0,26,.46); o=P(t,t1,.5,POP); ly=cy-h*.17; bw,bh=s*.86,s*.68
        cv.save(); cv.translate(cx+bw*.27,ly); cv.scale(1-2*0*o,1); cv.rotate(28*o); cv.translate(-cx-bw*.27,-ly-s*.13*o); sh=skia.Path(); sh.moveTo(cx-bw*.27,ly+s*.02); sh.lineTo(cx-bw*.27,ly-s*.14); sh.arcTo(skia.Rect.MakeLTRB(cx-bw*.27,ly-s*.14-bw*.27,cx+bw*.27,ly-s*.14+bw*.27),180,180,False); sh.lineTo(cx+bw*.27,ly+s*.02); cv.drawPath(sh,stroke('#8D867B' ,s*.105,k0)); cv.drawPath(sh,stroke('#D9D3C8',s*.035,k0)); cv.restore(); q=rrp(cx-bw/2,ly-s*.02,bw,bh,s*.15); soft_(cv,q,12,18,.25*k0); cv.drawPath(q,vgrad(ly,ly+bh,[cmix('#2A2620',cmix(C.acc,'#FFFFFF',.2),o),cmix('#14110E',C.acc,o)])); cv.drawCircle(cx,ly+bh*.40,s*.075,fill('#FFFFFF')); cv.drawRRect(rr(cx-s*.028,ly+bh*.42,s*.056,s*.20,s*.02),fill('#FFFFFF'))
        a=1-P(t,t1+.05,.3); y=cy+h*.22; put_(cv,p.o['label'],ON,fit(p.o['label'],ON,h*.055,w*.7),cx,y,C.mute,'c',a*k0)
        for i in range(6): X=cx+(i-2.5)*w*.10; f=P(t,t1-1.+i*.14,.2,POP); cv.drawCircle(X,y+h*.12,w*.022,stroke(C.ink,4,a*k0)); f>0 and cv.drawCircle(X,y+h*.12,w*.022*f,fill(C.ink,a))
        title(B,cv,p.o['word'],Area(cx-w*.42,cy+h*.17,w*.84,h*.24),t,t1+.12,h*.13,'c','m'); cv.restore()
    return paint
@pic('look closely, a detail, the important word, pay attention, focus','a round glass moves over grey words and makes the one word large and orange',least=2.6,word=('XAQIIQDA',12),around=('waxaad aragto maaha mar walba',46),group='shay',snd=lambda S,p,e,F:S.air(p.t0+.4,e.get('word',p.t0+1.4),db=-13.))
def weynee(B,p):
    A=B.A; t1=p.T('word',.45); z,L=wrap(p.o['around'].lower(),OB,A.w*.98,A.h*.95,A.h*.17,1.5,5); H_=z*(len(L)-1)*1.5; R=min(A.h*.33,A.w*.36); zz=fit(p.o['word'],UB,R*.60,R*1.72)
    def words_(cv,k,col,a,s=1.):
        y=A.cy-H_/2+z*.36
        for i,l in enumerate(L): x=' '.join(q for q,_ in l); put_(cv,x,OB,z,A.cx,y+i*z*1.5,col,'c',a)
    def paint(S,t):
        cv=S.cv; C=B.T; a=P(t,B.t0+.05,.6); words_(cv,1,'#B4AC9E',.85*a); k=P(t,B.t0+.30,max(.7,t1-B.t0-.1),EASY); x,y=mix(A.x+A.w*.12,A.cx,k),mix(A.y1-R*.4,A.cy,k)-A.h*.10*math.sin(math.pi*k); x+=bob(t,1,7,.8); y+=bob(t,2,6,.7); g=P(t,B.t0+.15,.5,POP); r=R*g; f=P(t,t1-.05,.5,SWIFT); q=crc_(x,y,r)
        if g<=.02: return
        h_=skia.Path(); d=math.radians(48); h_.moveTo(x+r*1.02*math.cos(d),y+r*1.02*math.sin(d)); h_.lineTo(x+r*1.62*math.cos(d),y+r*1.62*math.sin(d)); cv.save(); cv.translate(0,14); cv.drawPath(h_,stroke('#4A3A24',r*.17,.25,MaskFilter=bmask(14))); cv.restore(); cv.drawPath(h_,stroke(C.ink,r*.15)); soft_(cv,q,20,30,.30,'#4A3A24'); cv.save(); cv.clipPath(q,True); cv.drawPath(q,fill('#FBF9F5')); cv.save(); cv.translate(x,y); cv.scale(1.7,1.7); cv.translate(-x,-y); words_(cv,1,'#9A9284',(1-f)*.9); cv.restore(); put_(cv,p.o['word'],UB,zz*(.8+.2*f),x,y+zz*.36,C.acc,'c',f); haze(cv,x-r*.4,y-r*.6,r*.8,'#FFFFFF',.7); cv.drawPath(q,stroke(C.acc,r*.10,.16,MaskFilter=bmask(r*.05))); cv.restore(); cv.drawPath(q,stroke(C.ink,r*.075)); cv.drawPath(trim(crc_(x,y,r*.88),.52,.68),stroke('#FFFFFF',r*.035,.95))
    return paint
@pic('levels, growing step by step, reaching the top, comparing amounts','rounded bars rise like a stair; a small walker goes up over them, the last one is orange',least=2.8,items=(['Bilow','Barasho','Xirfad','Guul'],(12,3,5)),title=('',26),group='liis',snd=(('items','foley-wood-touch',.0,-10.),),soon=.45)
def heerar(B,p):
    A,hd=heading(B,None,p,B.A); T_=p.Ts('items',.12,.85); n=len(T_); g=A.w*.022; w=(A.w-g*(n-1))/n; H_=[A.h*(.20+.50*i/(n-1)) for i in range(n)]; zz=min(min(fit(x,ON,60,w*.92) for x in p.o['items']),A.h*.07); fl=A.y1-zz*1.7
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); s=sum(P(t,u,.6,EASY) for u in T_[1:]); top=[]
        for i in range(n):
            k=P(t,max(B.t0+.1+i*.08,T_[i]-.45),.8,bez(.3,1.15,.4,1.)); x=A.x+i*(w+g); h=H_[i]*k; q=rrp(x,fl-h,w,h,min(w*.22,h/2)); top.append((x+w/2,fl-H_[i])); on_=P(t,T_[i],.4)
            if h>2: soft_(cv,q,14,20,.14,'#4A3A24'); cv.drawPath(q,vgrad(fl-h,fl,[cmix(C.acc,'#FFFFFF',.2),C.acc]) if i==n-1 else vgrad(fl-h,fl,['#FFFFFF','#F2EDE4'])); put_(cv,'%d'%(i+1),UB,min(w*.34,A.h*.09),x+w/2,fl-h+min(w*.34,A.h*.09)*1.35,'#FFFFFF' if i==n-1 else '#CFC7B9','c',k)
            put_(cv,p.o['items'][i],ON,zz,x+w/2,fl+zz*1.25,C.acc if i==n-1 and on_>.5 else C.ink,'c',.25+.75*on_)
        i=min(n-1,int(s)); f=s-i; a,b=top[i],top[min(n-1,i+1)]; x,y=mix(a[0],b[0],f),mix(a[1],b[1],f)-A.h*.09*math.sin(math.pi*f); walker(cv,x,y-4,A.h*.17,t if 0<f<1 else 0.,C.ink,P(t,B.t0+.6,.4),s>=n-1.02 and P(t,T_[-1]+.5,.4))
    return paint
def walker(cv,x,y,h,t,col,a=1.,win=0.):
    """a small person of round lines, feet at x,y; it walks when t runs; win: arms up"""
    if a<=0: return
    s=h/100.; sw=math.sin(t*11)*24 if t else 10; w=11*s; cv.save(); cv.translate(x,y); p=stroke(col,w,a); hip=(0,-42*s); sh=(2*s,-70*s)
    for d in (sw,-sw): r=math.radians(d); cv.drawLine(*hip,hip[0]+42*s*math.sin(r),-w*.4 if abs(d)<12 else -42*s+42*s*math.cos(r)-w*.4,p)
    cv.drawLine(*hip,*sh,stroke(col,w*1.5,a))
    for d in (-sw,sw): r=math.radians(mix(d*1.2,155*(1 if d>0 else -1),win)); cv.drawLine(*sh,sh[0]+30*s*math.sin(r),sh[1]+30*s*math.cos(r),stroke(col,w*.8,a))
    cv.drawCircle(3*s,-88*s,11.5*s,fill(col,a)); cv.restore()
@pic('a way to a goal, a journey, from here to there, patience','a dotted way over the paper; a walker goes along it, passes signs and reaches the flag',least=2.8,start=('hadda',14),goal=('hadaf',16),stops=(['qorshe','shaqo'],(14,0,3)),group='go',snd=(('goal','foley-wood-touch',.0,-7.),))
def jid(B,p):
    A=B.A; t1=p.T('goal',.75); st=p.o['stops']; T_=p.Ts('stops',.25,.60) if st else []; Q=curve([(A.x+A.w*.08,A.y+A.h*.84),(A.x+A.w*.34,A.y+A.h*.70),(A.x+A.w*.46,A.y+A.h*.46),(A.x+A.w*.70,A.y+A.h*.44),(A.x+A.w*.86,A.y+A.h*.30)]); n=len(st); K=[(i+1)/(n+1) for i in range(n)]; z=min(A.w*.052,A.h*.062,54)
    def paint(S,t):
        cv=S.cv; C=B.T; a=P(t,B.t0+.05,.9,EASY); m=46
        for i in range(m): u=i/(m-1); x,y,_=along(Q,u); e=P(a,u*.8,.2,LIN); cv.drawCircle(x,y,z*.115,fill('#C4BBAC',e))
        ks=np.interp(t,[B.t0+.5]+[u for u in T_]+[max(t1,(T_[-1] if T_ else 0)+.3)],[0.]+K+[1.]) if True else 0; te=max(t1,(T_[-1] if T_ else 0)+.3); mv=B.t0+.5<t<te; 
        for i in range(m): u=i/(m-1); x,y,_=along(Q,u); u<=ks and cv.drawCircle(x,y,z*.15,fill(C.acc))
        for i,w in enumerate(st): x,y,_=along(Q,K[i]); e=P(t,T_[i]-.15,.5,POP); d=-1 if i%2 else 1; pill_(B,cv,w,x+z*1.6 if d<0 else x-z*1.2,y+z*2.2 if d<0 else y-z*2.4,z,e,'#FFFFFF',C.ink,A)
        x,y,_=along(Q,1.); f=P(t,B.t0+.5,.6,POP); H_=A.h*.22; cv.drawLine(x+z*.5,y,x+z*.5,y-H_*f,stroke(C.ink,z*.14)); w_=H_*.62; g=min(f,1.); fl=skia.Path(); yy=y-H_*f; fl.moveTo(x+z*.5,yy); fl.cubicTo(x+z*.5+w_*.3,yy-10+bob(t,1,7,4),x+z*.5+w_*.6,yy+12+bob(t,2,7,4),x+z*.5+w_*g,yy+4); fl.lineTo(x+z*.5+w_*g*.9,yy+H_*.36); fl.lineTo(x+z*.5,yy+H_*.36); fl.close(); cv.drawPath(fl,fill(C.acc)) if x+z*.5+w_<A.x1+40 else cv.drawPath(xform(fl,-1,1,2*(x+z*.5),0),fill(C.acc))
        pill_(B,cv,p.o['start'],A.x+A.w*.08,A.y+A.h*.95,z,P(t,B.t0+.3,.5,POP),'#14110E','#FFFFFF',A); X,Y,_=along(Q,ks); walker(cv,X,Y-z*.2,A.h*.17,t if mv else 0.,C.ink,P(t,B.t0+.35,.4),P(t,te+.1,.4)); title(B,cv,'[%s]'%p.o['goal'],Area(A.x+A.w*.02,A.y,A.w*.62,A.h*.20),t,t1-.05,A.h*.13,'l','m')
    return paint
def pill_(B,cv,x,cx,cy,z,k,bg,fg,A=None):
    if k<=.01: return
    zz=fit(x,ON,z,A.w*.6 if A else 900); w=tw(x,ON,zz)+zz*1.5; cx=clamp(cx,A.x+w/2,A.x1-w/2) if A else cx; cv.save(); cv.translate(cx,cy); cv.scale(k,k); q=rrp(-w/2,-zz*.92,w,zz*1.84,zz*.92); soft_(cv,q,8,14,.20,'#4A3A24'); cv.drawPath(q,fill(bg)); put_(cv,x,ON,zz,0,zz*.35,fg); cv.restore()
@pic('an idea, understanding, a solution, something becomes clear','a bulb of glass; the wire glows, the paper round it gets warm light',least=2.4,word=('Fikrad',14),label=('',24),group='shay',snd=(('word','click-rocker-soft',-.05,-5.),))
def nal(B,p):
    A=B.A; t1=p.T('word',.4); g,b=(A.cut(.48,.04,True) if A.wide else A.cut(.74)); h=min(g.h*.98,g.w*1.35); cx=g.cx; y=g.cy-h*.10; R=h*.32
    def paint(S,t):
        cv=S.cv; C=B.T; k0=P(t,B.t0+.05,.8,SWIFT); f=P(t,t1,.12,LIN)*(.6+.4*P(t,t1+.12,.25)) if t>t1 else 0.; f*=(.96+.04*math.sin(t*9)); cv.save(); cv.translate(0,(1-k0)*90); haze(cv,cx,y,R*2.6,cmix(C.acc,'#FFE2A8',.55),.85*f); nk=skia.Path(); nk.addCircle(cx,y,R); bs=skia.Path(); bs.moveTo(cx-R*.62,y+R*.72); bs.cubicTo(cx-R*.42,y+R*1.05,cx-R*.40,y+R*1.12,cx-R*.40,y+R*1.32); bs.lineTo(cx+R*.40,y+R*1.32); bs.cubicTo(cx+R*.40,y+R*1.12,cx+R*.42,y+R*1.05,cx+R*.62,y+R*.72); bs.close(); q=skia.Op(nk,bs,skia.PathOp.kUnion_PathOp); soft_(cv,q,20,30,.16*k0,'#4A3A24'); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=rad((cx,y),R*1.2,[(cmix('#FFFFFF','#FFF3C9',f),.95),(cmix('#F7F3EB',cmix(C.acc,'#FFD36E',.6),f),.92),(cmix('#DDD5C6',C.acc,f*.7),.95)],[0,.62,1])))
        w=poly([(cx-R*.20,y+R*1.28),(cx-R*.30,y+R*.10),(cx-R*.12,y-R*.12),(cx,y+R*.10),(cx+R*.12,y-R*.12),(cx+R*.30,y+R*.10),(cx+R*.20,y+R*1.28)]); cv.drawPath(w,stroke(cmix('#6B6459','#FFFFFF',f),R*.045)); f>0 and cv.drawPath(w,stroke(C.acc,R*.13,.55*f,MaskFilter=bmask(R*.08))); cv.drawPath(q,stroke('#FFFFFF',R*.03,.9)); cv.drawPath(trim(crc_(cx,y,R*.80),.53,.66),stroke('#FFFFFF',R*.075,.85)); [cv.drawRRect(rr(cx-R*(.42-.03*i),y+R*(1.36+.17*i),R*(.84-.06*i),R*.13,R*.06),fill(C.ink if i%2==0 else '#3A352D',k0)) for i in range(3)]; cv.drawPath(rrp(cx-R*.18,y+R*1.87,R*.36,R*.12,R*.05),fill(C.ink,k0))
        for i in range(12): d=math.radians(i*30-90); l=P(t,t1+.05+.02*i,.4,POP)*f; a_=R*1.28; (25<(i*30-90)%360<155) or (l>0 and cv.drawLine(cx+a_*math.cos(d),y+a_*math.sin(d),cx+(a_+R*.26*l)*math.cos(d),y+(a_+R*.26*l)*math.sin(d),stroke(C.acc,R*.055)))
        cv.restore(); title(B,cv,p.o['word'],b if not p.o['label'] else b.cut(.60,.04,False)[0],t,t1+.05,b.h*(.62 if not A.wide else .20),'c' if not A.wide else 'l','m' if not p.o['label'] else 'b',n=2); p.o['label'] and line_(B,cv,p.o['label'],b.cx if not A.wide else b.x,b.cut(.60,.04,False)[1].y+44,44,b.w,t,p.T('label',.7),C.mute,'c' if not A.wide else 'l')
    return paint
@pic('not this but that: the old way goes, the new one comes; a mistake and its correction','two cards; the old one is crossed out, turns away and goes, the new one slides in front with a tick',least=2.7,old=('Sugitaan',16),new=('Ficil',16),old_icon=('clock',18),icon=('bolt',18),group='kala',snd=(('old','foley-fabric-touch',.0,-8.),('new','foley-wood-touch',.05,-6.)))
def beddel(B,p):
    A=B.A; t0,t1=p.T('old',.2),p.T('new',.6); w=min(A.w*.80,A.h*.98); h=min(A.h*.74,w*.92)
    def one(cv,cx,cy,rz,x,ic,good,a,X_,t,tt):
        cv.save(); cv.translate(cx,cy); cv.rotate(rz); C=B.T; card(cv,-w/2,-h/2,w,h,w*.08,a=a,sh=.22); s=h*.36; cv.drawPath(rrp(-s/2,-h*.36,s,s,s*.28),fill(C.acc if good else '#E8E2D7',a)); ico(cv,ic,0,-h*.36+s/2,s*.58,'#FFFFFF' if good else '#8D867B',2.,P(t,tt-.1,.7,EASY),a=a); z=fit(x,UB,h*.15,w*.84); put_(cv,x,UB,z,0,h*.27,C.ink if good else C.mute,'c',a); ww=tw(x,UB,z); X_>0 and cv.drawLine(-ww/2-14,h*.27-z*.30,-ww/2-14+(ww+28)*X_,h*.27-z*.40,stroke(C.acc,z*.13,a)); r=h*.085
        if good: g=P(t,tt+.35,.45,POP); g>.01 and (cv.drawCircle(w*.40,-h*.40,r*g*1.15,fill(C.ink)),cv.drawPath(poly([(w*.40-r*.42*g,-h*.40),(w*.40-r*.1*g,-h*.40+r*.34*g),(w*.40+r*.46*g,-h*.40-r*.32*g)]),stroke('#FFFFFF',r*.22)))
        cv.restore()
    def paint(S,t):
        cv=S.cv; a=P(t,B.t0+.05,.7,SWIFT); k=P(t,t1-.10,.85,EASY); one(cv,A.cx-A.w*.13*k,A.cy+(1-a)*160-A.h*.09*k,-7*k,p.o['old'],p.o['old_icon'],False,a*(1-.55*k),P(t,max(t0+.25,B.t0+.7),.4,EASY),t,t0); k>0 and one(cv,A.cx+A.w*.06+(1-k)*A.w*1.2,A.cy+A.h*.07*k,3*k+(1-k)*14,p.o['new'],p.o['icon'],True,1.,0,t,t1)
    return paint
@pic('a talk between two, what people ask and what you answer, a customer','bubbles as in messages: three dots, then the words; the answers are orange (an answer begins with >)',least=3.0,msgs=(['Ma ii caawin kartaa?','>Haa, dabcan','Mahadsanid!'],(30,2,4)),who=('Macmiil',16),group='fariin',snd=(('msgs','click-tap-soft',.0,-6.),))
def sheeko(B,p):
    A=B.A; M=p.o['msgs']; T_=p.Ts('msgs',.08,.80,.6); n=len(M); w=min(A.w,1200); x=A.cx-w/2; z=min(w*.066,(A.h*.84)/(n*2.6)); hh=z*2.05; y0=A.cy-(n*(hh+z*.55)+z*2.4)/2
    def paint(S,t):
        cv=S.cv; C=B.T; a=P(t,B.t0+.05,.6,SWIFT); r=z*.95; cv.drawCircle(x+r,y0+r,r,fill(C.ink,a)); put_(cv,p.o['who'][:1].upper(),UB,r*.9,x+r,y0+r*1.32,'#FFFFFF','c',a); put_(cv,p.o['who'],ON,z*.86,x+r*2.5,y0+r*1.30,C.ink,'l',a); cv.drawCircle(x+r*2.5+tw(p.o['who'],ON,z*.86)+z*.7,y0+r*1.05,z*.18,fill('#35B36A',a))
        for i,m in enumerate(M):
            me=m.startswith('>'); s_=m.lstrip('> '); u=T_[i]; k=P(t,u-.55,.4,POP); f=P(t,u,.3,POP) if t>u else 0.; zz=fit(s_,ON,z,w*.80-z*1.8); ww=mix(z*3.2,tw(s_,ON,zz)+z*1.8,min(1,f)); y=y0+z*2.4+i*(hh+z*.55)
            if k<=.01: continue
            X=x+w-ww if me else x; cv.save(); px=X+ww if me else X; cv.translate(px,y+hh); cv.scale(k,k); cv.translate(-px,-y-hh); q=rrp(X,y,ww,hh,hh*.48); tail=skia.Path(); s1=-1 if me else 1; tx=X+(ww if me else 0); tail.moveTo(tx+s1*hh*.5,y+hh*.8); tail.quadTo(tx+s1*hh*.15,y+hh*1.0,tx-s1*hh*.14,y+hh); tail.quadTo(tx+s1*hh*.05,y+hh*.85,tx,y+hh*.5); tail.close(); q=skia.Op(q,tail,skia.PathOp.kUnion_PathOp); soft_(cv,q,12,18,.13,'#4A3A24'); cv.drawPath(q,fill(C.acc if me else '#FFFFFF'))
            if f<.5: [cv.drawCircle(X+ww/2+(j-1)*z*.52,y+hh/2+math.sin(t*9-j*.9)*z*.12,z*.17,fill('#FFFFFF' if me else '#B4AC9E',1-2*f)) for j in range(3)]
            f>.3 and put_(cv,s_,ON,zz,X+z*.9,y+hh/2+zz*.35,'#FFFFFF' if me else C.ink,'l',clamp((f-.3)/.5)); cv.restore()
    return paint
@pic('choosing one among many, tools, apps, possibilities, kinds of something','a grid of icons; the finger touches one, it grows out of the grid and shows its name',least=2.6,pick=('Barasho',16),icons=(['camera','music','map','book','chart-bar','message','shopping-cart','heart'],(18,4,9)),at_icon=('book',18),title=('',26),group='go',snd=(('pick','click-rocker-soft',.0,-5.),))
def xulo(B,p):
    A,hd=heading(B,None,p,B.A); t1=p.T('pick',.45); I=list(p.o['icons'])[:9]; at=p.o['at_icon']; at in I or I.insert(min(4,len(I)),at); I=I[:9]
    if at not in I: I[4]=at
    while len(I)<(8 if A.wide else 9): I.append(('star','bell','sun','cloud','key')[len(I)%5])
    c=4 if A.wide else 3; I=I[:c*(2 if A.wide else 3)]; at in I or I.__setitem__(1,at); rws=len(I)//c; s=min(A.w/(c+(c-1)*.24),A.h/(rws+(rws-1)*.24)); g=s*.24; x0=A.cx-(c*s+(c-1)*g)/2; y0=A.cy-(rws*s+(rws-1)*g)/2; j=I.index(at); cols=['#14110E','#FFFFFF','#E3DBCD','#FFFFFF','#3A352D']
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); k=P(t,t1+.05,.75,bez(.3,1.1,.35,1.)); X=x0+(j%c+.5)*(s+g)-g/2; Y=y0+(j//c+.5)*(s+g)-g/2
        for i,n in enumerate(I):
            if i==j: continue
            e=P(t,B.t0+.05+.05*i,.6,POP); x,y=x0+(i%c)*(s+g)+s/2,y0+(i//c)*(s+g)+s/2; z=e*(1-.10*k); co=cols[(i*2)%5]
            if e>.01: cv.save(); cv.translate(x,y); cv.scale(z,z); al=1-.62*k; q=rrp(-s/2,-s/2,s,s,s*.24); soft_(cv,q,12,18,.16*al,'#4A3A24'); cv.drawPath(q,fill(co,al)); ico(cv,n,0,0,s*.50,'#FFFFFF' if co in('#14110E','#3A352D') else C.ink,1.9,1.,a=al); cv.restore()
        e=P(t,B.t0+.05+.05*j,.6,POP); pr=1-.09*max(0,1-abs(t-t1)/.16); w_,h_=mix(s,min(A.w*.94,A.h*1.02),k),mix(s,min(A.h*.82,A.w*.84),k); cx,cy=mix(X,A.cx,k),mix(Y,A.cy,k); q=rrp(cx-w_/2*e*pr,cy-h_/2*e*pr,w_*e*pr,h_*e*pr,min(w_,h_)*mix(.24,.12,k)); soft_(cv,q,mix(12,34,k),mix(18,46,k),.20+.14*k,'#4A3A24'); cv.drawPath(q,dgrad(cx-w_/2,cy-h_/2,cx+w_/2,cy+h_/2,[cmix(C.acc,'#FFFFFF',.22),C.acc])); ico(cv,at,cx,cy-h_*.10*k,mix(s*.50,min(h_*.46,w_*.4),k)*max(.01,e),'#FFFFFF',1.7,1.); f=P(t,t1+.35,.5); f>0 and put_(cv,p.o['pick'],UB,fit(p.o['pick'],UB,h_*.12,w_*.86),cx,cy+h_*.33,'#FFFFFF','c',f); touch(cv,X,Y+s*.12,t,t1,s*.17)
    return paint
@pic('energy, tired, strength, how much is left, charging, rest (value 0 to 100, from = where it begins)','a large battery that charges (or runs empty) to the value',least=2.5,value=('90%',5),start=('15%',5),label=('Tamar',18),title=('',26),group='tiro',snd=(('value','click-rocker-soft',-.1,-6.),))
def baytari(B,p):
    A,hd=heading(B,None,p,B.A); a0,v=pct(p.o['start']),pct(p.o['value']); t1=p.T('value',.4); w=min(A.w*.90,A.h*1.35); h=w*.46; x,y=A.cx-w/2-w*.02,A.cy-h*.72
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); cv.save(); k0=arrive(cv,A,t,B.t0+.05); k=mix(a0,v,P(t,t1-.15,1.4,EASY)); q=rrp(x,y,w,h,h*.26); soft_(cv,q,24,34,.18*k0,'#4A3A24'); cv.drawPath(q,fill('#FFFFFF',k0)); cv.drawPath(q,stroke(C.ink,h*.055,k0)); cv.drawRRect(rr(x+w+h*.06,y+h*.32,h*.10,h*.36,h*.05),fill(C.ink,k0)); m=h*.095; iw=w-2*m; f=rrp(x+m,y+m,max(h*.2,iw*k),h-2*m,h*.18); lo=clamp((.32-k)/.12); cv.save(); cv.clipPath(rrp(x+m,y+m,iw,h-2*m,h*.18),True); cv.drawPath(f,vgrad(y,y+h,[cmix(cmix(C.acc,'#FFFFFF',.35),'#FF6A5E',lo),cmix(C.acc,'#D92B20',lo)])); up_=t>t1-.15 and t<t1+1.3 and v>a0
        [cv.drawPath(poly([(x+m+iw*k-((t*220+i*90)%(iw*k+90)),y+m),(x+m+iw*k-((t*220+i*90)%(iw*k+90))+44,y+m),(x+m+iw*k-((t*220+i*90)%(iw*k+90))-10,y+h),(x+m+iw*k-((t*220+i*90)%(iw*k+90))-54,y+h)],True),fill('#FFFFFF',.14)) for i in range(3)] if up_ else None
        cv.restore(); v>a0 and ico(cv,'bolt',x+w/2,y+h/2,h*.52,C.ink if k<.45 else '#FFFFFF',1.6,P(t,t1-.2,.35),solid=True); z=min(h*.50,A.h*.20); put_(cv,count_(p.o['value'],k/max(.01,v)) if v>=a0 else '%d%%'%round(k*100),UB,z,x+h*.05,y+h+z*1.25,C.ink,'l',k0); put_(cv,p.o['label'],ON,fit(p.o['label'],ON,z*.52,max(60,min(w*.42,w*.92-tw(p.o['value'],UB,z)))),x+w,y+h+z*1.22,C.mute,'r',k0); cv.restore()
    return paint
@pic('things to do, conditions, advice in points, what you need: each is ticked on its word','a white card with rows; each circle is touched and gets its tick',least=2.9,items=(['Qor hadafka','Bilow maanta','Ha joojin'],(24,2,5)),title=('Liiska',22),group='liis',snd=(('items','click-tap-soft',.08,-6.),))
def liis(B,p):
    A=B.A; T_=p.Ts('items',.15,.85); n=len(T_); w=min(A.w*.98,1060); hd_=1. if p.o['title'] else .25; h=min(A.h*.97,(n+hd_)*165+40); rh=(h-40)/(n+hd_)
    def paint(S,t):
        cv=S.cv; C=B.T; cv.save(); k0=arrive(cv,A,t,B.t0+.05); x,y=A.cx-w/2,A.cy-h/2; card(cv,x,y,w,h,52,a=k0,sh=.20); p.o['title'] and (put_(cv,p.o['title'],UB,fit(p.o['title'],UB,rh*.42,w*.66),x+48,y+rh*.72,C.ink,'l',k0),put_(cv,'%d/%d'%(sum(t>u+.1 for u in T_),n),ON,rh*.32,x+w-48,y+rh*.70,C.acc,'r',k0))
        for i,(s_,u) in enumerate(zip(p.o['items'],T_)):
            Y=y+20+rh*(i+hd_)+rh/2; e=P(t,B.t0+.25+.08*i,.5); k=P(t,u,.4,POP); r=min(rh*.26,44); cv.drawLine(x+48,Y-rh/2,x+w-48,Y-rh/2,stroke('#E8E2D7',3,e)) if i or p.o['title'] else None; cv.drawCircle(x+48+r,Y,r,stroke('#C9C1B3',5,e)); k>.01 and cv.drawCircle(x+48+r,Y,r*1.06*k,fill(C.acc)); cv.drawPath(trim(poly([(x+48+r*.55,Y+r*.02),(x+48+r*.88,Y+r*.34),(x+48+r*1.46,Y-r*.32)]),0,max(.01,P(t,u+.12,.3,EASY))),stroke('#FFFFFF',r*.20)) if t>u+.12 else None; zz=fit(s_,ON,min(rh*.36,62),w-160-2*r); put_(cv,s_,ON,zz,x+48+2*r+34+(1-e)*40,Y+zz*.35,cmix(C.ink,'#8D867B',.0),'l',e*(.45+.55*min(1,k)))
        cv.restore()
    return paint
@pic('he says something himself that counts: his promise, his advice, his opinion (only with the speaker)','he is large in the picture; above him very wide black letters with one orange word',least=2.6,word=('waa [adiga]',26),group='isaga',him=True,lay=('weyn',),layw=('weyn',),snd=(('word','click-tap-soft',.0,-9.),))
def isaga(B,p):
    t1=p.T('word',.3); return lambda S,t:title(B,S.cv,p.o['word'],B.A,t,t1,190,'c' if B.tall else 'l','m')
