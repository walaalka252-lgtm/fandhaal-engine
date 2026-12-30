"""Studio Explainer: a deep indigo wall with a fine grid; every sentence becomes a diagram that builds itself: ring, formula, funnel, pyramid, curve, table, timeline, mind map, iceberg. One lime leads the eye."""
from studio.side import *
from studio.skill import Skill
SO,SS='sora-700-normal','sora-600-normal'
INK='#120B42'
def grid_(d):
    """squares of the grid turn over one after another"""
    def f(A,B,k):
        H,W=A.shape[:2]; n=6 if H>W else 11; s=W/n; m=int(math.ceil(H/s)); o=A.copy(); r=np.random.RandomState(3)
        for j in range(m):
            for i in range(n):
                q=clamp((k*1.7-((i if d>0 else n-1-i)+j)/(n+m)*1.0-.10*r.rand())/.50); x0,x1,y0,y1=int(i*s),int((i+1)*s),int(j*s),min(H,int((j+1)*s))
                if q<=0 or y0>=H: continue
                if q>=1: o[y0:y1,x0:x1]=B[y0:y1,x0:x1]; continue
                e=EASY(q); c=np.array(bgr('#D7F93A')); w=(x1-x0)*e/2; cx=(x0+x1)//2; h_=(y1-y0)*e/2; cy=(y0+y1)//2; a,b,u,v=int(cx-w),int(cx+w),int(cy-h_),int(cy+h_); o[u:v,a:b]=B[u:v,a:b]; g=int(5*(1-e))+1; al=1-e
                if al>.02 and v-u>2*g and b-a>2*g:
                    for sl in ((slice(u,u+g),slice(a,b)),(slice(v-g,v),slice(a,b)),(slice(u,v),slice(a,a+g)),(slice(u,v),slice(b-g,b))): o[sl]=(o[sl]*(1-al)+c*al).astype(np.uint8)
        return o
    return f
def turn0(F,i): return (grid_(1 if i%2 else -1),1.0) if i%3!=2 else (soft(20),.95)
def ground(B,S,t):
    C=B.T; W,H=B.W,B.H; cv=S.cv; g=120. if B.tall else 120.; o=(t*7)%g; [cv.drawLine(x,0,x,H,stroke('#FFFFFF',1.6,.055)) for x in np.arange(-g+o,W+g,g)]; [cv.drawLine(0,y,W,y,stroke('#FFFFFF',1.6,.055)) for y in np.arange(-g+o,H+g,g)]; haze(cv,W*(.12 if B.mood%2 else .9)+bob(t,0,40,.3),H*.12,max(W,H)*.40,C.v2,.50); haze(cv,W*(.95 if B.mood%2 else .05),H*.92+bob(t,1,30,.3),max(W,H)*.34,C.acc,.075)
    r=np.random.RandomState(B.mood+4); [cv.drawRect(skia.Rect.MakeXYWH(-g+o+g*int(r.rand()*W/g+1),-g+o+g*int(r.rand()*H/g+1),g,g),fill('#FFFFFF',.030+.025*math.sin(t*.9+i*2))) for i in range(7)]; return page(B,[C.v1,C.v1,C.v0,cmix(C.v0,'#000000',.25)],(.5,.35),1.2)
def window(B,S,q,r_,k,t,front):
    cv=S.cv; a=min(1.,k*1.6); x,y,w,h,r=r_
    if not front: soft_(cv,q,24,34,.45*a); return
    if r<=4: cv.drawLine(x+w,y,x+w,y+h*P(k,.4,.6,LIN),stroke(B.T.acc,7,a)); return
    cv.drawPath(q,stroke('#FFFFFF',4,.22*a)); L=min(w,h)*.20
    for u,l in ((.0,.11),(.5,.11)): cv.drawPath(trim(q,(u+.02)%1,min(1,(u+.02)%1+l*a)),stroke(B.T.acc,10,a))
SK=Skill('studio-explainer','Studio Explainer','2D',(SS,SS),'pill',accent='#D7F93A',run=1,rs=1.,first=1.6,
  look='a deep indigo wall with a fine grid; clean diagrams in white and violet that draw themselves; one lime for what counts; black subtitles with a lime word',
  good='explaining how something works, numbers, comparisons, lessons, business, technology, finance, news',second=('#FFE14A',),colours='the lime takes your first colour, the wall your second',place=beside,into=LIVE,turn=over,turn0=turn0,ground=ground,window=window,test=beside_test,sub='pill',
  subs=lambda F:dict(bg='#07041C',fg='#FFFFFF',key=INK,mark=F.tint('#D7F93A',0,.92),markink=INK,r=.26,a=.96))
pic=pics(SK); test=beside_test
def tone(F): h=(lambda c:F.tint(c,1,.93)) if F.two and F.two[0]!=F.two[-1] else (lambda c:c); a=F.tint('#D7F93A',0,.92); return Tone(n='wall',bg=[h('#24178A')]*4,glow=a,ink='#FFFFFF',acc=a,body='#FFFFFF',warm=a,low=h('#1E1466'),v0=h('#170E58'),v1=h('#2A1B8F'),v2=h('#5A45E0'),v3=h('#8E7DFF'),pan=h('#352599'),f=(SO,SS),dark=False,caps=False)
T0=dict(title=('',28))
def hd_(B,p,share=.20,ws=.32): return heading(B,None,p,B.A,share=share,ws=ws,size=118)
def panel(cv,x,y,w,h,C,r=30,a=1.,c=None,edge=.16): q=rrp(x,y,w,h,r); soft_(cv,q,16,24,.30*a); cv.drawPath(q,fill(c or C.pan,a)); edge and cv.drawPath(q,stroke('#FFFFFF',2.5,edge*a)); return q
def tx(cv,s_,x,y,z,mw,col='#FFFFFF',al='c',a=1.,f=SS): zz=fit(s_,f,z,mw); a>0 and put_(cv,s_,f,zz,x,y+zz*.36,col,al,a); return zz
def crc_(x,y,r): q=skia.Path(); q.addCircle(x,y,r); return q
def arrow(cv,x0,y0,x1,y1,k,col,w=8.,a=1.,head=1.):
    if k<=.01: return
    x,y=mix(x0,x1,k),mix(y0,y1,k); d=math.atan2(y1-y0,x1-x0); s=w*3.0*head*min(1,k*3); cv.drawLine(x0,y0,x-math.cos(d)*s*.6,y-math.sin(d)*s*.6,stroke(col,w,a)); cv.drawPath(poly([(x,y),(x-s*math.cos(d-.5),y-s*math.sin(d-.5)),(x-s*math.cos(d+.5),y-s*math.sin(d+.5))],True),fill(col,a))
# ================================================================ order
@pic('a new part begins: point one, chapter two, the first reason','a very large number as an outline that fills with lime from below, the title beside, a row of points shows how far',least=2.3,number=('01',2),word=('Bilowga',24),of=('3',1),group='eray',snd=(('word','click-rocker-soft',.0,-8.),))
def cutub(B,p):
    A=B.A; a,b=A.cut(.46,.04,True) if A.wide else A.cut(.62); t1=p.T('word',.3); x=p.o['number']; z=min(a.h*1.18,a.w*.94/max(.1,tw(x,SO,1.))); w=tw(x,SO,z); q=tpath(x,SO,z,a.cx,a.cy+z*.36,'c'); bb=q.getBounds(); m=re.search(r'\d+',x); cur=int(m.group(0)) if m else 1; n=max(cur,int(p.o['of']) if p.o['of'].isdigit() else 3)
    def paint(S,t):
        cv=S.cv; C=B.T; k=P(t,B.t0+.05,1.1,EASY); f=P(t,t1-.2,1.0,EASY); cv.drawPath(xform(q,1,1,14*k,16*k),fill(C.v0,.55*k)); cv.drawPath(q,fill(C.pan,k)); cv.save(); cv.clipPath(q,True); y=mix(bb.bottom()+10,bb.top()-10,f); xs=np.linspace(bb.left()-20,bb.right()+20,40); cv.drawPath(poly([(float(u),float(y+10*math.sin(u*.02+t*3)*(1-f))) for u in xs]+[(bb.right()+30,bb.bottom()+30),(bb.left()-30,bb.bottom()+30)],True),fill(C.acc)); cv.restore(); cv.drawPath(trim(q,0,k) if k<1 else q,stroke('#FFFFFF' if f<1 else C.acc,6)); title(B,cv,p.o['word'],b if not A.wide else Area(b.x,b.y,b.w,b.h*.80),t,t1,150,'c' if not A.wide else 'l','m'); g=26; X=b.cx-(n*56-g)/2 if not A.wide else b.x; Y=b.y1-8 if not A.wide else b.y+b.h*.84
        for i in range(n): on_=i<cur; u=P(t,t1+.2+.1*i,.4,POP); w_=30+(26 if i==cur-1 else 0); u>.01 and cv.drawRRect(rr(X+i*56-(0 if i<cur else -26),Y-7,w_*u,14,7),fill(C.acc if on_ else C.v3,1 if on_ else .5))
    return paint
@pic('points in a row: rules, reasons, tips, what somebody must know (each lights up on its word)','a numbered list; the row that is said gets a lime number and moves out a little',least=2.9,items=(['Bilow yar','Joogtee','Cabbir'],(26,2,5)),title=('',28),group='liis',snd=(('items','click-tap-soft',.0,-8.),))
def liis(B,p):
    A,hd=hd_(B,p); T_=p.Ts('items',.12,.85); n=len(T_); g=A.h*.03; h=min((A.h-g*(n-1))/n,190); y0=A.cy-(n*h+(n-1)*g)/2; w=min(A.w,1150); x0=A.cx-w/2
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); cur=max([i for i in range(n) if t>=T_[i]] or [-1])
        for i,x in enumerate(p.o['items']):
            k=P(t,B.t0+.05+.09*i,.7,SWIFT); o=P(t,T_[i],.45,EASY); nw=o*(1 if i==cur else 1-P(t,T_[min(n-1,i+1)],.45,EASY)*.0); y=y0+i*(h+g); X=x0+(1-k)*90+14*(o if i==cur else 0)*min(1,(t-T_[i])*4 if i==cur else 0); panel(cv,X,y,w-14,h,C,h*.24,k*(.55+.45*o),cmix(C.v0,C.pan,.4+.6*o)); s=h*.62; q=rrp(X+h*.19,y+h*.19,s,s,s*.26); cv.drawPath(q,fill(cmix(C.v2,C.acc,o),k)); tx(cv,'%d'%(i+1),X+h*.19+s/2,y+h/2,s*.56,s,cmix('#FFFFFF',INK,o),'c',k,SO); tx(cv,x,X+h*.19+s+h*.26,y+h/2,h*.32,w-s-h*.9,'#FFFFFF','l',k*(.35+.65*o))
    return paint
@pic('how something runs: steps that lead to each other and begin again','boxes joined by arrows; a lime point runs along them, each box lights up when it arrives',least=2.9,items=(['Baro','Samee','Hagaaji'],(14,3,5)),again=('haa',4),title=('',28),icons=(['book','tools','adjustments'],(18,0,5)),group='liis',snd=(('items','click-rocker-soft',.0,-9.),))
def socod(B,p):
    A,hd=hd_(B,p); T_=p.Ts('items',.12,.80); n=len(T_); ring_=A.h>A.w*.60 and p.o['again'].lower()!='maya'; I=p.o['icons']
    if ring_: R=min(A.w*.36,A.h*.36); c=[(A.cx+R*1.12*math.cos(math.radians(-90+360*i/n)),A.cy+R*math.sin(math.radians(-90+360*i/n))) for i in range(n)]; s=min(R*.86,A.w*.27) if n<5 else R*.66
    else: s=min(A.w/(n*1.42),A.h*.60); c=[(A.x+A.w*(i+.5)/n,A.cy) for i in range(n)]
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); m=n if ring_ else n-1
        for i in range(m):
            a,b=c[i],c[(i+1)%n]; d=math.hypot(b[0]-a[0],b[1]-a[1]); ux,uy=(b[0]-a[0])/d,(b[1]-a[1])/d; r=s*.60 if not ring_ else s*.62; t0=T_[i+1]-.5 if i<n-1 else T_[-1]+.35; arrow(cv,a[0]+ux*r,a[1]+uy*r,b[0]-ux*r,b[1]-uy*r,P(t,B.t0+.4+.1*i,.5,EASY),C.v3,s*.045,.45); arrow(cv,a[0]+ux*r,a[1]+uy*r,b[0]-ux*r,b[1]-uy*r,P(t,t0,.5,EASY),C.acc,s*.050)
        for i,x in enumerate(p.o['items']): k=P(t,B.t0+.05+.09*i,.6,POP); o=P(t,T_[i],.4,EASY); X,Y=c[i]; k>.01 and (cv.save(),cv.translate(X,Y),cv.scale(k*(1+.05*o),k*(1+.05*o)),panel(cv,-s/2,-s/2,s,s,C,s*.20,1.,cmix(C.pan,C.acc,o)),ico(cv,I[i] if i<len(I) else 'point',0,-s*.12,s*.40,cmix('#FFFFFF',INK,o),2.,1.),tx(cv,x,0,s*.28,s*.155,s*.86,cmix('#FFFFFF',INK,o)),cv.restore())
    return paint
@pic('dates, history, years, what happened when, a plan over time','a line in time; it grows from date to date, each point opens with its year and its word',least=3.0,items=(['2020 Bilow','2023 Koritaan','2026 Guul'],(24,2,5)),title=('',28),group='waqti',snd=(('items','click-tap-soft',.0,-9.),))
def waqti(B,p):
    A,hd=hd_(B,p); T_=p.Ts('items',.12,.85); n=len(T_); up=not A.wide; L=[(x.split(' ',1)+[''])[:2] for x in p.o['items']]
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); K=np.interp(t,[B.t0+.1]+list(T_)+[T_[-1]+.9],[0.]+[(i+.5)/n for i in range(n)]+[1.])
        if up:
            x=A.x+A.w*.13; cv.drawLine(x,A.y,x,A.y1,stroke(C.v3,10,.35)); cv.drawLine(x,A.y,x,A.y+A.h*K,stroke(C.acc,10)); h=A.h/n
            for i,(d,w) in enumerate(L): y=A.y+h*(i+.5); k=P(t,T_[i]-.05,.55,POP); r=min(h*.13,24); cv.drawCircle(x,y,r*1.25,fill(C.v0)); cv.drawCircle(x,y,r*1.25,stroke(C.v3,5,.7)); k>.01 and cv.drawCircle(x,y,r*k,fill(C.acc)); hh=min(h*.80,230); k>.01 and (panel(cv,x+A.w*.09+(1-k)*60,y-hh/2,A.w*.76,hh,C,hh*.18,min(1,k*2)),tx(cv,d,x+A.w*.135+(1-k)*60,y-hh*(.20 if w else 0),hh*.32,A.w*.66,C.acc,'l',min(1,k),SO),w and tx(cv,w,x+A.w*.135+(1-k)*60,y+hh*.22,hh*.24,A.w*.66,'#FFFFFF','l',min(1,k)))
        else:
            y=A.cy; cv.drawLine(A.x,y,A.x1,y,stroke(C.v3,10,.35)); cv.drawLine(A.x,y,A.x+A.w*K,y,stroke(C.acc,10)); w_=A.w/n
            for i,(d,w) in enumerate(L): x=A.x+w_*(i+.5); s_=-1 if i%2==0 else 1; k=P(t,T_[i]-.05,.55,POP); cv.drawCircle(x,y,26,fill(C.v0)); cv.drawCircle(x,y,26,stroke(C.v3,5,.7)); k>.01 and cv.drawCircle(x,y,20*k,fill(C.acc)); hh=A.h*.32; ww=min(w_*1.45,A.w*.42); X=clamp(x-ww/2,A.x,A.x1-ww); Y=y+s_*(A.h*.08+hh/2); k>.01 and (cv.drawLine(x,y+s_*28,x,y+s_*(28+(A.h*.08-28)*k),stroke(C.acc,5)),panel(cv,X,Y-hh/2+(1-k)*s_*40,ww,hh,C,hh*.14,min(1,k*2)),tx(cv,d,X+ww/2,Y-hh*(.17 if w else 0)+(1-k)*s_*40,hh*.34,ww*.88,C.acc,'c',min(1,k),SO),w and tx(cv,w,X+ww/2,Y+hh*.24+(1-k)*s_*40,hh*.21,ww*.88,'#FFFFFF','c',min(1,k)))
    return paint
# ================================================================ numbers
@pic('one number or percent that everybody should remember, days left, money','a ring closes round the number while it counts; small strokes run round outside',least=2.4,number=('40',7),label=('maalmood',18),part=('75',3),group='tiro',snd=(('number','click-rocker-soft',.4,-8.),))
def giraan(B,p):
    A=B.A; t1=p.T('number',.3); v=pct(p.o['number']) if '%' in p.o['number'] else pct(p.o['part'],75); R=min(A.w,A.h)*.42; cx,cy=A.cx,A.cy
    def paint(S,t):
        cv=S.cv; C=B.T; k=P(t,t1-.35,1.5,EASY); a=P(t,B.t0+.03,.7,SWIFT); haze(cv,cx,cy,R*1.7,C.v2,.65*a); cv.drawCircle(cx,cy,R*.88,fill(C.v0,.55*a)); ring(cv,cx,cy,R,R*.15,1.,C.pan,-90.,a); k>0 and (ring(cv,cx,cy,R,R*.24,v*k,C.acc,-90.,.18),ring(cv,cx,cy,R,R*.15,v*k,C.acc)); d=math.radians(360*v*k-90); k>.02 and cv.drawCircle(cx+R*math.cos(d),cy+R*math.sin(d),R*.045,fill(INK))
        for i in range(60): q=math.radians(i*6-90+t*4); on_=(i*6+t*4)%360<360*v*k; cv.drawLine(cx+R*1.13*math.cos(q),cy+R*1.13*math.sin(q),cx+R*(1.17 if i%5 else 1.20)*math.cos(q),cy+R*(1.17 if i%5 else 1.20)*math.sin(q),stroke(C.acc if on_ else C.v3,4,(.9 if on_ else .35)*a))
        x=count_(p.o['number'],k); z=fit(p.o['number'],SO,R*.78,R*1.45); put_(cv,x,SO,z,cx,cy+z*(.26 if p.o['label'] else .36),'#FFFFFF','c',a); p.o['label'] and tx(cv,p.o['label'],cx,cy+z*.36+R*.20,R*.17,R*1.25,C.acc,'c',P(t,p.T('label',.5),.5))
    return paint
@pic('rising or falling over time: income, views, prices, weight (way: kor or hoos)','a curve draws itself over a fine field, light under it; at its end the value stands on a lime board',least=2.6,value=('+250%',7),way=('kor',5),start=('Jan',8),end=('Dec',8),title=('',28),group='tiro',snd=lambda S,p,e,F:S.air(e.get('value',p.t0+1.)-.5,e.get('value',p.t0+1.)+.9,db=-12.))
def qalooc(B,p):
    A,hd=hd_(B,p); t1=p.T('value',.45); dn=p.o['way'].lower().startswith(('hoos','down')); x0,x1,y0,y1=A.x+A.w*.03,A.x1-A.w*.05,A.y+A.h*.16,A.y1-A.h*.13; V=[.10,.17,.13,.30,.27,.46,.43,.66,.97]; V=[1.02-v for v in V] if dn else V; Q=curve([(mix(x0,x1,i/8.),mix(y1,y0,v)) for i,v in enumerate(V)],220)
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); a=P(t,B.t0+.03,.6); q=panel(cv,A.x,A.y,A.w,A.h,C,34,a*.9,cmix(C.v0,C.pan,.45)); [cv.drawLine(x0,mix(y1,y0,i/4.),x1,mix(y1,y0,i/4.),stroke('#FFFFFF',2,.10*a)) for i in range(5)]; b0=min(B.t0+.45,t1-1.0) if t1-B.t0>1.45 else B.t0+.3; k=P(t,b0,max(1.35,t1+.35-b0),EASY); c=C.acc if not dn else '#FF7A6B'
        if k>.01:
            n=max(3,int(k*219)); L=Q[:n]; f=poly([(float(x),float(y)) for x,y in L]+[(float(L[-1][0]),y1),(x0,y1)],True); cv.drawPath(f,skia.Paint(AntiAlias=True,Shader=lin((0,y0),(0,y1),[(c,.42),(c,0.)]))); g=poly(L); cv.drawPath(g,stroke(c,30,.22,MaskFilter=bmask(12))); cv.drawPath(g,stroke(c,12)); X,Y=float(L[-1][0]),float(L[-1][1]); r=15+4*math.sin(t*6); cv.drawCircle(X,Y,r*2.1,fill(c,.25)); cv.drawCircle(X,Y,r,fill('#FFFFFF')); u=P(t,t1-.05,.5,POP); z=min(A.h*.11,A.w*.085); w=tw(p.o['value'],SO,z)+z*1.2; bx=clamp(X-w*.62,A.x+16,A.x1-w-16); by=(Y-z*2.6 if Y-z*2.6>A.y+10 else Y+z*1.0) if not dn else Y-z*2.7; u>.01 and (cv.save(),cv.translate(bx+w/2,by+z*.8),cv.scale(u,u),cv.drawPath(rrp(-w/2,-z*.85,w,z*1.7,z*.42),fill(c)),put_(cv,count_(p.o['value'],P(t,t1-.05,.8,EASY)),SO,z,0,z*.36,INK),cv.restore())
        zz=min(A.h*.055,36); tx(cv,p.o['start'],x0,y1+A.h*.065,zz,200,C.v3,'l',a); tx(cv,p.o['end'],x1,y1+A.h*.065,zz,200,C.v3,'r',a)
    return paint
@pic('comparing amounts, who has more, ranking (each entry: word and number, "Hargeysa 60")','bars grow side by side to their numbers, the largest one is lime',least=2.7,items=(['Isniin 30','Talaado 55','Arbaca 90'],(20,2,5)),title=('',28),group='tiro',snd=(('items','click-tap-soft',.0,-10.),),soon=.45)
def tiirar(B,p):
    A,hd=hd_(B,p); T_=p.Ts('items',.12,.80); n=len(T_); L=[]
    for x in p.o['items']: m=re.search(r'([^\s]*\d[\d.,]*[^\s]*)\s*$',x); L.append((x[:m.start()].strip() if m else x,m.group(1) if m else '',float(re.sub(r'[^\d.]','',m.group(1).replace(',','')) or 0) if m else 50.))
    M=max(v for *_,v in L) or 1.; hor=A.h>A.w*.62 and n>3 or A.h>A.w*.8; best=max(range(n),key=lambda i:L[i][2])
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t)
        for i,(w,s_,v) in enumerate(L):
            k=P(t,T_[i]-.15,.9,EASY); a=P(t,B.t0+.05+.07*i,.5); c=C.acc if i==best else C.v2; f=v/M*k
            if hor: h=A.h/n; y=A.y+h*i; b=min(h*.40,96); tx(cv,w,A.x,y+h*.24,min(h*.21,48),A.w*.66,'#FFFFFF','l',a); cv.drawPath(rrp(A.x,y+h*.44,A.w,b,b*.32),fill(C.pan,a)); f>0 and cv.drawPath(rrp(A.x,y+h*.44,max(b*.7,A.w*f),b,b*.32),fill(c)); tx(cv,count_(s_,k),A.x1,y+h*.24,min(h*.26,60),A.w*.3,c if i==best else '#FFFFFF','r',a*min(1,k*2),SO)
            else: g=A.w*.035; ww=(A.w-g*(n-1))/n; x=A.x+i*(ww+g); H1=A.h*.70; y1=A.y1-A.h*.13; cv.drawPath(rrp(x,y1-H1,ww,H1,ww*.12),fill(C.pan,a*.55)); f>0 and cv.drawPath(rrp(x,y1-max(ww*.24,H1*f),ww,max(ww*.24,H1*f),ww*.12),fill(c)); tx(cv,w,x+ww/2,A.y1-A.h*.055,min(ww*.17,A.h*.065),ww*.98,'#FFFFFF','c',a); k>.02 and tx(cv,count_(s_,k),x+ww/2,y1-H1*max(f,.05)-A.h*.055,min(ww*.26,A.h*.10),ww*.98,c if i==best else '#FFFFFF','c',min(1,k*2),SO)
    return paint
@pic('shares of a whole: budget, time of the day, half of the people (each entry: word and percent)','a round disc is cut into parts, the one that counts moves out and is lime',least=2.7,items=(['Kharash 50','Kayd 20','Baahi 30'],(20,2,5)),title=('',28),group='tiro',snd=(('items','click-rocker-soft',.0,-10.),),soon=.45)
def saami(B,p):
    A,hd=hd_(B,p); T_=p.Ts('items',.12,.80); L=[]
    for x in p.o['items']: m=re.search(r'(\d[\d.]*)\s*%?\s*$',x); L.append((x[:m.start()].strip() if m else x,float(m.group(1)) if m else 25.))
    S_=sum(v for _,v in L) or 1.; n=len(L); a,b=A.cut(.52,.04,True) if A.w>A.h*.95 else A.cut(.62); R=min(a.w,a.h)*.44; cs=lambda C:[C.acc,C.v3,C.v2,'#FFFFFF',C.pan]
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); k0=P(t,B.t0+.05,.8,SWIFT); cv.drawCircle(a.cx,a.cy,R*k0,fill(C.pan,.8)); u=-90.; row=min(b.h/n,130)
        for i,(w,v) in enumerate(L):
            k=P(t,T_[i]-.10,.8,EASY); sw=360*v/S_; md=math.radians(u+sw/2); o=R*.09*(1 if i==0 else .0)*P(t,T_[i]+.5,.5,POP)+R*.035*k; c=cs(C)[i%5]
            if k>.005: q=skia.Path(); rc=skia.Rect.MakeLTRB(-R,-R,R,R); r2=skia.Rect.MakeLTRB(-R*.50,-R*.50,R*.50,R*.50); gp=1.0; q.arcTo(rc,u+gp,max(.2,(sw-2*gp)*k),True); q.arcTo(r2,u+gp+max(.2,(sw-2*gp)*k),-max(.2,(sw-2*gp)*k),False); q.close(); cv.save(); cv.translate(a.cx+o*math.cos(md),a.cy+o*math.sin(md)); soft_(cv,q,8,12,.25); cv.drawPath(q,fill(c)); k>.8 and sw>24 and tx(cv,'%d%%'%round(v/S_*100),R*.75*math.cos(md),R*.75*math.sin(md),R*.155,R*.45,INK if c in(C.acc,'#FFFFFF',C.v3) else '#FFFFFF','c',(k-.8)*5,SO); cv.restore()
            y=b.cy+(i-(n-1)/2)*row; tx(cv,w,b.x+row*.62+(0 if A.w>A.h*.95 else b.w*.16),y,row*.40,b.w*.66,'#FFFFFF','l',k); k>.01 and cv.drawPath(rrp(b.x+(0 if A.w>A.h*.95 else b.w*.16),y-row*.17,row*.34*k,row*.34*k,row*.09),fill(c)); u+=sw
    return paint
@pic('many at the beginning, few at the end; filter, selection, customers who really buy','a funnel; points fall in above and are fewer at every step, words and numbers stand on it',least=2.8,items=(['Arkay 1000','Xiiseeyay 200','Iibsaday 20'],(20,2,4)),title=('',28),group='liis',snd=(('items','click-tap-soft',.0,-9.),),soon=.45)
def dhuumo(B,p):
    A,hd=hd_(B,p); T_=p.Ts('items',.12,.80); n=len(T_); w=min(A.w*.98,A.h*1.25); top=A.h*.10; h=(A.h-top)/n; f=lambda u:mix(w*.5,w*.15,u); r=np.random.RandomState(6); D=r.rand(60,3); L=[]
    for x in p.o['items']: m=re.search(r'([^\s]*\d[\d.,]*[^\s]*)\s*$',x); L.append((x[:m.start()].strip() if m else x,m.group(1) if m else ''))
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); y0=A.y+top
        for i,(x,s_) in enumerate(L):
            k=P(t,(T_[i]-.25) if i else B.t0+.05,.7,SWIFT); o=P(t,T_[i],.4); a,b=f(i/n),f((i+1)/n); y=y0+h*i+(1-k)*-40; g=h*.05; q=poly([(A.cx-a,y),(A.cx+a,y),(A.cx+mix(a,b,.95),y+h-g),(A.cx-mix(a,b,.95),y+h-g)],True); soft_(cv,q,8,14,.25*k); cv.drawPath(q,fill(cmix((C.v2,C.v3,cmix(C.v3,'#FFFFFF',.35),C.acc)[min(3,i)],C.acc,1. if i==n-1 else 0.),k*(.55+.45*o))); col=INK if i>=n-1 else '#FFFFFF'; ww=2*b*.94; two=s_ and h>120; tx(cv,s_ or x,A.cx,y+h*(.33 if two else .47),h*.34 if s_ else h*.28,ww,col,'c',o,SO); two and tx(cv,x,A.cx,y+h*.68,h*.19,ww,col,'c',o)
        for i,(x,v,s_) in enumerate(D): u=((t-B.t0)*(.28+.10*v)+x)%1.; stop=(1.,.45,.85,.62)[i%4]; y=A.y-10+u*(A.h+10); al=clamp((stop-u)*7)*P(t,B.t0+.4,.4); q=clamp((y-y0)/(A.h-top)); X=A.cx+(s_-.5)*1.7*f(q)*(.9); al>.02 and u<top/A.h+.02 and cv.drawCircle(X,y,6,fill('#FFFFFF',al))
    return paint
# ================================================================ how things belong together
@pic('what carries what: needs, foundations, most important on top or below','a pyramid is laid layer by layer from the ground; a word on every layer, the top is lime',least=2.8,items=(['Guul','Xirfad','Joogtayn','Go\'aan'],(16,3,5)),title=('',28),group='liis',snd=(('items','foley-wood-touch',.0,-9.),),soon=.45)
def ahraam(B,p):
    A,hd=hd_(B,p); n=len(p.o['items']); order=list(range(n))[::-1]; T_=p.Ts('items',.12,.80); asc=p.find(p.o['items'][0]) is not None and p.find(p.o['items'][-1]) is not None and p.find(p.o['items'][0])<p.find(p.o['items'][-1]); tt=T_ if asc else T_[::-1]; w=min(A.w*.96,A.h*1.30); h=A.h*.98; top=A.cy-h/2
    def paint(S,t):
        cv=S.cv; C=B.T; hd(S,t); s=h/n
        for i in order:
            k=P(t,tt[i]-.35 if True else 0,.7,POP) if True else 0; o=P(t,tt[i],.4); gh=P(t,B.t0+.05+.06*(n-i),.6); a,b=w/2*(i/n),w/2*((i+1)/n); y=top+s*i; g=s*.045; q=poly([(A.cx-a,y),(A.cx+a,y),(A.cx+b-g*.6,y+s-g),(A.cx-b+g*.6,y+s-g)],True); cv.drawPath(q,fill(C.pan,.45*gh)); cv.drawPath(q,stroke(C.v3,2.5,.35*gh))
            if k>.01: cv.save(); cv.translate(A.cx,y+s/2); cv.scale(k,k); cv.translate(-A.cx,-y-s/2); c=C.acc if i==0 else cmix(C.v3,C.v2,(i-1)/max(1,n-2)); soft_(cv,q,8,12,.25); cv.drawPath(q,fill(c)); x=p.o['items'][i]; i>0 and tx(cv,x,A.cx,y+s*.50,s*.36,(a+b)*.90,'#FFFFFF' if i>1 else INK,'c',min(1,k)); cv.restore()
            if i==0 and k>.01: z=min(s*.36,60); x=p.o['items'][0]; w_=tw(x,SS,z)+z*1.1; X=min(A.x1-w_/2,A.cx+w*.16+w_/2); cv.drawLine(A.cx+a+w*.05,y+s*.62,X-w_/2,y+s*.40,stroke(C.acc,5,min(1,k))); cv.drawPath(rrp(X-w_/2,y+s*.40-z*.8,w_,z*1.6,z*.4),fill(C.acc,min(1,k))); put_(cv,x,SS,z,X,y+s*.40+z*.35,INK,'c',min(1,k))
    return paint
@pic('two things that have something in common, where they meet is what counts','two circles move into each other; where they lie over each other it gets lime and the third word appears',least=2.8,a=('Aqoon',14),b=('Xiiso',14),both=('Shaqo',14),group='kala',snd=(('both','shimmer-short-soft',.0,-12.),),soon=.45)
def isku(B,p):
    A=B.A; ta,tb,tc=p.T('a',.12),p.T('b',.35),p.T('both',.7); up=A.h>A.w*1.12; R=min(A.w*.32,A.h*.45) if not up else min(A.w*.42,A.h*.32); d=R*.60
    def paint(S,t):
        cv=S.cv; C=B.T; k=P(t,max(tb+.2,tc-.7),.8,EASY); o=mix(R*(1.02 if not up else 1.0),d,k); ka,kb=P(t,ta-.15,.7,POP),P(t,tb-.15,.7,POP); pa=(A.cx-o,A.cy) if not up else (A.cx,A.cy-o); pb=(A.cx+o,A.cy) if not up else (A.cx,A.cy+o); qa,qb=crc_(*pa,R*max(.001,ka)),crc_(*pb,R*max(.001,kb)); cv.drawPath(qa,fill(C.v2,.78)); cv.drawPath(qb,fill(C.v3,.78)); L=skia.Op(qa,qb,skia.PathOp.kIntersect_PathOp); f=P(t,tc-.1,.5); f>0 and (cv.drawPath(L,fill(C.acc,f)),cv.drawPath(L,stroke('#FFFFFF',6,f))); [cv.drawPath(q,stroke('#FFFFFF',4,.55)) for q in (qa,qb)]; z=R*.24; sh=R*.42*k; ax=(pa[0]-sh,pa[1]) if not up else (pa[0],pa[1]-sh); bx=(pb[0]+sh,pb[1]) if not up else (pb[0],pb[1]+sh); tx(cv,p.o['a'],*ax,z,R*(1.55-.62*k*(not up)),'#FFFFFF','c',min(1,ka)); tx(cv,p.o['b'],*bx,z,R*(1.55-.62*k*(not up)),INK,'c',min(1,kb)); tx(cv,p.o['both'],A.cx,A.cy,z*1.05,R*.74 if not up else R*1.4,INK,'c',f,SO)
    return paint
@pic('this and this makes that: a recipe, a condition, a result','blocks with words slide together: A + B = C, the result springs up in lime',least=2.7,a=('Waqti',14),b=('Dadaal',14),result=('Guul',14),group='kala',snd=(('a','foley-wood-touch',.0,-9.),('b','foley-wood-touch',.0,-9.),('result','click-rocker-soft',.0,-5.)),soon=.45)
def isla(B,p):
    A=B.A; ta,tb,tc=p.T('a',.12),p.T('b',.4),p.T('result',.72); up=A.h>A.w*.72
    def blk(cv,C,x,y,w,h,s_,k,c,fg,d):
        if k<=.01: return
        cv.save(); cv.translate(x+d[0]*(1-k),y+d[1]*(1-k)); al=min(1,k*2); panel(cv,-w/2,-h/2,w,h,C,min(w,h)*.20,al,c,.2); tx(cv,s_,0,0,min(h*.42,w*.30),w*.86,fg,'c',al,SO); cv.restore()
    def sg(cv,x,y,z,s_,k,c): k>.01 and (cv.save(),cv.translate(x,y),cv.scale(k,k),[cv.drawLine(*q,stroke(c,z*.20)) for q in (((-z*.36,0,z*.36,0),(0,-z*.36,0,z*.36)) if s_=='+' else ((-z*.36,-z*.15,z*.36,-z*.15),(-z*.36,z*.17,z*.36,z*.17)))],cv.restore())
    def paint(S,t):
        cv=S.cv; C=B.T; ka,kb,kc=P(t,ta-.1,.7,SWIFT),P(t,tb-.1,.7,SWIFT),P(t,tc-.05,.65,POP)
        if up: h=A.h*.245; w=min(A.w*.82,h*3.2); g=A.h*.115; y=[A.y+h/2,A.y+h*1.5+g,A.y+h*2.5+2*g]; blk(cv,C,A.cx,y[0],w,h,p.o['a'],ka,C.v2,'#FFFFFF',(-300,0)); sg(cv,A.cx,(y[0]+y[1])/2,g*.80,'+',P(t,tb-.35,.4,POP),'#FFFFFF'); blk(cv,C,A.cx,y[1],w,h,p.o['b'],kb,C.v2,'#FFFFFF',(300,0)); sg(cv,A.cx,(y[1]+y[2])/2,g*.80,'=',P(t,tc-.35,.4,POP),'#FFFFFF'); haze(cv,A.cx,y[2],w*.6,C.acc,.30*min(1,kc)); kc>.01 and (cv.save(),cv.translate(A.cx,y[2]),cv.scale(kc,kc),blk(cv,C,0,0,w*1.06,h*1.06,p.o['result'],1.,C.acc,INK,(0,0)),cv.restore())
        else: g=A.w*.075; w=(A.w-2*g)/3.12; h=min(A.h*.62,w*.92); x=[A.x+w/2,A.x+w*1.5+g,A.x1-w*.56]; y=A.cy; blk(cv,C,x[0],y,w,h,p.o['a'],ka,C.v2,'#FFFFFF',(0,-200)); sg(cv,(x[0]+x[1])/2,y,g*.66,'+',P(t,tb-.35,.4,POP),'#FFFFFF'); blk(cv,C,x[1],y,w,h,p.o['b'],kb,C.v2,'#FFFFFF',(0,200)); sg(cv,(x[1]+w/2+x[2]-w*.56)/2,y,g*.66,'=',P(t,tc-.35,.4,POP),'#FFFFFF'); haze(cv,x[2],y,w*.9,C.acc,.30*min(1,kc)); kc>.01 and (cv.save(),cv.translate(x[2],y),cv.scale(kc,kc),blk(cv,C,0,0,w*1.10,h*1.10,p.o['result'],1.,C.acc,INK,(0,0)),cv.restore())
    return paint
@pic('two side by side: what each one has and has not, old and new, them and us','a table with two columns; row after row gets its tick or its cross, the better column shines',least=3.0,a=('Kii hore',14),b=('Kan cusub',14),rows=(['Degdeg','Raqiis','Fudud'],(18,2,5)),marks=(['x','v','x'],(2,0,5)),group='kala',snd=(('rows','click-tap-soft',.0,-8.),))
def jadwal(B,p):
    A=B.A; T_=p.Ts('rows',.20,.85); n=len(T_); hh=min(A.h*.17,130); w=min(A.w,1250); x0=A.cx-w/2; h=min((A.h-hh)/n,170); y0=A.cy-(hh+h*n)/2; c1=w*.40; cw=(w-c1)/2; M=[m[:1].lower() for m in p.o['marks']]
    def paint(S,t):
        cv=S.cv; C=B.T; a=P(t,B.t0+.03,.7,SWIFT); gl=P(t,T_[-1]+.5,.6); cv.saveLayerAlpha(None,int(255*a)); panel(cv,x0,y0,w,hh+h*n,C,30,1.,cmix(C.v0,C.pan,.45)); cv.drawPath(rrp(x0+c1+cw+4,y0-10,cw-4+6,hh+h*n+20,26),fill(C.acc,.13+.09*gl)); cv.drawPath(rrp(x0+c1+cw+4,y0-10,cw-4+6,hh+h*n+20,26),stroke(C.acc,6)); tx(cv,p.o['a'],x0+c1+cw/2,y0+hh/2,hh*.32,cw*.86,C.v3); tx(cv,p.o['b'],x0+c1+cw*1.5+4,y0+hh/2,hh*.34,cw*.84,C.acc,'c',1.,SO)
        for i,x in enumerate(p.o['rows']):
            y=y0+hh+h*i; cv.drawLine(x0+24,y,x0+w-24,y,stroke('#FFFFFF',2,.12)); o=P(t,T_[i],.4); tx(cv,x,x0+w*.035,y+h/2,min(h*.30,48),c1*.90,'#FFFFFF','l',.40+.60*o)
            for j in (0,1):
                k=P(t,T_[i]+.12+.22*j,.45,POP); ok=j==1 or (i<len(M) and M[i] in('v','h','y')); X=x0+c1+cw*(j+.5)+(4 if j else 0); r=min(h*.26,40)
                if k>.01: cv.save(); cv.translate(X,y+h/2); cv.scale(k,k); cv.drawCircle(0,0,r,fill(C.acc if ok and j else C.v2 if ok else '#FF5D5D')); cv.drawPath(poly([(-r*.42,r*.02),(-r*.1,r*.34),(r*.46,-r*.30)]) if ok else (lambda q:(q.moveTo(-r*.33,-r*.33),q.lineTo(r*.33,r*.33),q.moveTo(r*.33,-r*.33),q.lineTo(-r*.33,r*.33),q)[-1])(skia.Path()),stroke(INK if ok and j else '#FFFFFF',r*.22)); cv.restore()
        cv.restore()
    return paint
@pic('one subject and everything that belongs to it, a definition with parts, ideas around a word','a word in the middle; branches grow out of it and carry the other words',least=2.9,centre=('Ganacsi',14),items=(['Alaab','Macmiil','Qiime','Xayaysiis'],(14,3,6)),icons=(['box','users','coin','speakerphone'],(18,0,6)),group='liis',snd=(('items','click-tap-soft',.0,-9.),),soon=.45)
def laamo(B,p):
    A=B.A; T_=p.Ts('items',.18,.85); n=len(T_); t0=p.T('centre',.05); I=p.o['icons']; rows=[(i%2,i//2) for i in range(n)]; m=[sum(1 for q in rows if q[0]==s_) for s_ in (0,1)]; w=A.w*.33; h=min(A.h*.16,130); cw,ch=min(A.w*.30,420),min(A.h*.24,170); up=A.h>A.w*.85
    pos=[(A.x+w/2 if s_==0 else A.x1-w/2,A.y+A.h*((r+.5)/m[s_])) for s_,r in rows]
    if up: pos=[(x,A.y+h/2+(A.h-h)*(r/(m[s_]-1) if m[s_]>1 else (0. if s_ else 1.))) for (x,_),(s_,r) in zip(pos,rows)]
    def paint(S,t):
        cv=S.cv; C=B.T; k0=P(t,B.t0+.03,.7,POP)
        for i,(x,y) in enumerate(pos):
            s_=-1 if x<A.cx else 1; k=P(t,T_[i]-.45,.55,EASY); q=skia.Path(); q.moveTo(A.cx,A.cy); ex=x-s_*w*.5*(0 if up else 1); ey=y+(h*.5*(1 if y<A.cy else -1) if up and abs(y-A.cy)>h else 0); q.cubicTo(mix(A.cx,ex,.55),A.cy if not up else mix(A.cy,ey,.2),mix(A.cx,ex,.45) if not up else ex,ey if not up else mix(A.cy,ey,.45),ex,ey); k>0 and (cv.drawPath(trim(q,0,k),stroke(C.acc,8)))
        for i,(x,y) in enumerate(pos): k=P(t,T_[i]-.02,.5,POP); k>.01 and (cv.save(),cv.translate(x,y),cv.scale(k,k),panel(cv,-w/2,-h/2,w,h,C,h*.28),ico(cv,I[i] if i<len(I) else 'point',-w/2+h*.48,0,h*.46,C.acc,2.1,1.),tx(cv,p.o['items'][i],-w/2+h*.86,0,h*.30,w-h*1.10,'#FFFFFF','l'),cv.restore())
        cv.save(); cv.translate(A.cx,A.cy); cv.scale(k0,k0); q=rrp(-cw/2,-ch/2,cw,ch,ch*.5); soft_(cv,q,14,22,.35); cv.drawPath(q,fill(C.acc)); tx(cv,p.o['centre'],0,0,ch*.34,cw*.84,INK,'c',1.,SO); cv.restore()
    return paint
@pic('what one sees and what lies hidden: success and its work, a price and its real cost','an iceberg: a small top above the water with its word, under it the very large part with the others',least=3.0,top=('Guusha',14),items=(['Hurdo la\'aan','Shaki','Shaqo adag'],(16,2,5)),group='kala',snd=lambda S,p,e,F:S.air(p.t0+.2,p.t0+2.4,db=-12.))
def baraf(B,p):
    A=B.A; t0=p.T('top',.12); T_=p.Ts('items',.35,.88); n=len(T_); wy=A.y+A.h*.32; w=min(A.w*.80,A.h*1.0); r=np.random.RandomState(4)
    def paint(S,t):
        cv=S.cv; C=B.T; k=P(t,B.t0+.03,1.0,SWIFT); dv=P(t,(T_[0] if T_ else t0+.5)-.6,1.2,EASY); by=bob(t,0,7,1.); X=lambda v:A.cx+w*v; Y=lambda v:A.y+A.h*v+by+(1-k)*60; T__=poly([(X(-.17),wy+by),(X(-.13),Y(.17)),(X(-.03),Y(.10)),(X(.02),Y(.02)),(X(.09),Y(.12)),(X(.14),Y(.16)),(X(.21),wy+by)],True); U=poly([(X(-.30),wy+by),(X(-.46),Y(.46)),(X(-.38),Y(.66)),(X(-.20),Y(.80)),(X(-.05),Y(.97)),(X(.12),Y(.86)),(X(.32),Y(.72)),(X(.45),Y(.50)),(X(.34),wy+by)],True)
        x=np.linspace(-30,B.W+30,60) if not B.speaker or not B.lay=='x' else None; wv=lambda i:[(float(a),float(wy+7*math.sin(a*.012+t*1.6+i))) for a in np.linspace(A.x-40,A.x1+40,50)]; cv.drawPath(poly(wv(0)+[(A.x1+40,A.y1+10),(A.x-40,A.y1+10)],True),vgrad(wy,A.y1,[(C.v2,.45),(C.v0,.05)])); cv.drawPath(T__,dgrad(X(-.17),0,X(.21),0,['#FFFFFF','#DCE4FF'])); cv.drawPath(poly([(X(.02),Y(.02)),(X(.09),Y(.12)),(X(.14),Y(.16)),(X(.21),wy+by),(X(.05),wy+by)],True),fill('#AEB9F5')); cv.save(); cv.clipPath(U,True); cv.drawRect(skia.Rect.MakeLTRB(A.x,wy-20,A.x1,A.y1+40),vgrad(wy,A.y1,[(cmix(C.v3,'#FFFFFF',.30),.30+.70*dv),(C.v2,.25+.65*dv)])); [cv.drawPath(poly([(X(a),Y(b)) for a,b in q],True),fill('#FFFFFF',.09)) for q in (((-.30,.30),(-.05,.97),(.02,.40)),((.34,.30),(.12,.86),(.05,.42)),((-.46,.46),(-.20,.80),(-.10,.38)))]; cv.restore(); cv.drawPath(poly(wv(0)),stroke('#FFFFFF',5,.85)); z=min(A.h*.075,A.w*.07,66); k1=P(t,t0,.5,POP); w_=tw(p.o['top'],SO,z)+z*1.2; xx=min(X(.24)+w_/2,A.x1-w_/2); k1>.01 and (cv.save(),cv.translate(xx,A.y+A.h*.13),cv.scale(k1,k1),cv.drawPath(rrp(-w_/2,-z*.85,w_,z*1.7,z*.42),fill(C.acc)),put_(cv,p.o['top'],SO,z,0,z*.36,INK),cv.restore())
        for i,s_ in enumerate(p.o['items']): u=P(t,T_[i],.6,SWIFT); y=Y(.32+.50*(i+.62)/n); mw=w*(.74,.76,.62,.46,.36)[min(4,int((i+.4)/n*4.2))]; tx(cv,s_,A.cx,y+(1-u)*34,min(z*.92,A.h*.40/n),mw,'#FFFFFF','c',u,SO)
    return paint
@pic('what is important and what is not, where to put time, four fields','a cross with four fields; a point wanders and comes to rest in the field that counts, it turns lime',least=2.8,x=('Degdeg',14),y=('Muhiim',14),pick=('Halkan ka bilow',20),at_field=('1',1),group='kala',snd=(('pick','click-rocker-soft',.0,-6.),))
def afar(B,p):
    A=B.A; t1=p.T('pick',.6); m=min(A.h*.09,60); w,h=min(A.w-m*1.3,A.h*1.35),A.h-m*1.5; x0,y0=A.cx-w/2+m*.5,A.y; f={'1':(1,0),'2':(0,0),'3':(0,1),'4':(1,1)}.get(p.o['at_field'],(1,0)); g=w*.02; cw,ch=(w-g)/2,(h-g)/2
    def paint(S,t):
        cv=S.cv; C=B.T; o=P(t,t1,.5,EASY)
        for i,(a,b) in enumerate(((0,0),(1,0),(0,1),(1,1))): k=P(t,B.t0+.05+.08*i,.6,SWIFT); on_=(a,b)==f; panel(cv,x0+a*(cw+g),y0+b*(ch+g)+(1-k)*60,cw,ch,C,28,k*(1 if on_ else 1-.45*o),cmix(C.pan,C.acc,o if on_ else 0))
        a=P(t,B.t0+.4,.6); X,Y=x0+w,y0+h+m*.35; arrow(cv,x0,Y,X,Y,a,C.v3,6); arrow(cv,x0-m*.35,y0+h,x0-m*.35,y0,a,C.v3,6); tx(cv,p.o['x'],x0+w/2,Y+m*.62,m*.62,w*.7,'#FFFFFF','c',P(t,p.T('x',.15),.5)); cv.save(); cv.translate(x0-m*.98,y0+h/2); cv.rotate(-90); tx(cv,p.o['y'],0,0,m*.62,h*.7,'#FFFFFF','c',P(t,p.T('y',.3),.5)); cv.restore(); tg=(x0+f[0]*(cw+g)+cw/2,y0+f[1]*(ch+g)+ch*.36); Q=curve([(x0+cw*.4,y0+h*.86),(x0+cw*.5,y0+ch*.5),(x0+w*.72,y0+h*.76),tg],120); u=P(t,B.t0+.7,max(.8,t1-B.t0-.6),EASY); px,py,_=along(Q,u); r=min(cw,ch)*.11; a>.5 and (cv.drawPath(part(Q,max(0,u-.35),u),stroke('#FFFFFF',4,.35*(1-o))),cv.drawCircle(px,py,r*1.7,fill('#FFFFFF' if o<.5 else INK,.18)),cv.drawCircle(px,py,r,fill(cmix('#FFFFFF',INK,o)))); tc=(tg[0],y0+f[1]*(ch+g)+ch*.72); title(B,cv,p.o['pick'],Area(tc[0]-cw*.43,tc[1]-ch*.18,cw*.86,ch*.36),t,t1+.1,ch*.20,'c','m',col=INK)
    return paint
@pic('what a word means: a term, a definition, "that is …"','a board like in a dictionary: the word, and under it the meaning in which a lime marker runs over what counts',least=2.8,word=('Hal-abuur',18),mean=('inaad wax [cusub] ka dhigto [wax jira]',60),kind=('magac',12),group='eray',snd=(('mean','writing-pen-write',.4,-10.),))
def qeexid(B,p):
    A=B.A; t0,t1=p.T('word',.1),p.T('mean',.4); w=min(A.w,1250); h=min(A.h*.96,w*.86); x,y=A.cx-w/2,A.cy-h/2; m=w*.07
    def paint(S,t):
        cv=S.cv; C=B.T; k=P(t,B.t0+.03,.8,SWIFT); panel(cv,x,y+(1-k)*90,w,h,C,36,k,cmix(C.v0,C.pan,.55)); cv.drawPath(rrp(x,y+(1-k)*90,w*.018,h,8),fill(C.acc,k)); z=fit(p.o['word'],SO,h*.21,w-2*m); kin(cv,p.o['word'],SO,z,x+m,y+h*.27,t,t0-.1,'#FFFFFF','l',-.012,.03,.7,'up'); p.o['kind'] and (lambda zz:(cv.drawPath(rrp(x+m,y+h*.35,tw(p.o['kind'],SS,zz)+zz*1.2,zz*1.7,zz*.85),stroke(C.v3,3.5,P(t,t0+.3,.4))),put_(cv,p.o['kind'],SS,zz,x+m+zz*.6,y+h*.35+zz*1.2,C.v3,'l',P(t,t0+.3,.4))))(h*.055); a=Area(x+m,y+h*.50,w-2*m,h*.42); zz,L=wrap(p.o['mean'],SS,a.w,a.h,h*.13,1.42,4); j=0; sp=tw('a a',SS,zz,-.012)-tw('aa',SS,zz,-.012); Y=a.y+zz*.9
        for l in L:
            X=a.x
            for q,o in l: ww=tw(q,SS,zz,-.012); u=P(t,t1+.09*j,.4); g=P(t,t1+.09*j+.35,.4,EASY) if o else 0; g>0 and cv.drawPath(rrp(X-zz*.12,Y-zz*.88,(ww+zz*.24)*g,zz*1.20,zz*.16),fill(C.acc)); put_(cv,q,SS,zz,X,Y+(1-u)*20,cmix('#FFFFFF',INK,g) if o else '#FFFFFF','l',u,-.012); X+=ww+sp; j+=1
            Y+=zz*1.42
    return paint
@pic('he says something himself that counts: his promise, his advice, his opinion (only with the speaker)','he is large in the picture in a frame with lime corners, the words above him',least=2.6,word=('taasi waa [furaha]',28),group='isaga',him=True,lay=('weyn',),layw=('weyn',),snd=(('word','click-rocker-soft',.0,-11.),))
def isaga(B,p):
    t1=p.T('word',.3); return lambda S,t:title(B,S.cv,p.o['word'],B.A,t,t1,180,'c' if B.tall else 'l','m')
