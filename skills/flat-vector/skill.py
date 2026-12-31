"""Flat Vector Story: drawn Somali people with real bodies and two working arms live what is said, and between their hands the picture itself moves: circles that become charts, walls of work, bars that are stairs, one line that leads on.
The whole film is one long bright page: the camera travels over it from picture to picture. Blue, sand, one coral."""
from studio.side import *
from studio.skill import Skill
from studio import people as Q
from studio.people import CO,WH,DK,look,man,Go,bust,disc,desk,circ,RR,soft as sof,pop,ringseg,trim as cut_,leafp,acacia,laptop,KINDS as PEOPLE,ss,HAND,kf,spl,F as Fi,S as St,G as Gr
BG,BS='bricolage-grotesque-800','bricolage-grotesque-700-normal'
sin,cos=math.sin,math.cos
# ================================================================ the page, and the camera that travels over it
TURN=1.45; TRV=bez(.37,.0,.58,1.)
def way_(F,j):
    """from which side picture j comes (1: from the right / from below, -1: from the left / from above)"""
    return -1 if (j*7+F.sd//7919+F.sd)%4==0 else 1
def pan(F,j):
    """the camera goes on to picture j: both pictures lie side by side on the same page, so only the line between them has to move"""
    d=way_(F,j)
    def pan_(A,B,k):
        H,W=A.shape[:2]; e=TRV(clamp(k)); o=B.copy()
        if H>W: x=int(round(W*(1-e) if d>0 else W*e)); (o.__setitem__((slice(None),slice(0,x)),A[:,:x]) if d>0 else o.__setitem__((slice(None),slice(x,None)),A[:,x:]))
        else: y=int(round(H*(1-e) if d>0 else H*e)); (o.__setitem__(slice(0,y),A[:y]) if d>0 else o.__setitem__(slice(y,None),A[y:]))
        return o
    return pan_
def turn_(F,i): return pan(F,i+1),TURN
def trav(F,t):
    """how far the page has gone by, in pages; and which light it has"""
    x=0.; c=(F.sd//7919+F.sd)%3; a=c; k=1.
    for j,p in enumerate(F.pics):
        if j==0: continue
        if t<=p.t0: break
        e=TRV(clamp((t-p.t0)/TURN)); x+=way_(F,j)*e; a,c,k=c,(c+(1 if (F.sd//7919+F.sd)%2 else 2))%3,e
    return x,a,c,k
def tones(C): return ((cmix(C.b,WH,.84),cmix(C.b,WH,.70),cmix(C.b,WH,.56)),(cmix(C.sd,WH,.80),cmix(C.sd,WH,.58),cmix(C.sd,WH,.34)),(cmix(C.b,WH,.95),cmix(C.b,WH,.88),cmix(C.b,WH,.80)))
def ground(B,S,t):
    F,C,W,H=B.F,B.T,B.W,B.H; x,a,c,k=trav(F,t); T=tones(C); g=[cmix(p,q,k) for p,q in zip(T[a],T[c])]; cv=S.cv; tall=B.tall; X=(x*W*.42+t*9) if tall else t*14; Y=0. if tall else x*H*.16
    cv.drawRect(skia.Rect.MakeXYWH(-9,-9,W+18,H+18),fill(g[0])); u=np.linspace(-20,W+20,70)
    for j,(col,b,am) in enumerate(((g[1],.50,.17),(g[2],.80,.10))):
        L=1500. if not tall else 900.; ph=(X*(1+.35*j))/L; y=H*b+H*am*np.sin(u/L*2.7+ph*2.7+2.35+j*1.7+t*.10*(1+j*.4))+H*am*.22*np.sin(u/L*6.2+ph*6.2+t*.22+j)-(Y*(1+.4*j))%(H*2)*0
        cv.drawPath(poly([(float(p),float(q)) for p,q in zip(u,y)]+[(W+20,H+20),(-20,H+20)],True),fill(col))
    for i in range(16):
        px=((i*397-(x*W*.8*(1+.3*(i%3)) if tall else 0)+t*8*(1+i%3))%(W+120))-60; py=((i*233-(0 if tall else x*H*.8*(1+.3*(i%3))))%(H+80))-40+8*sin(t+i); c_=(C.b,C.sd,WH,CO)[i%4]
        if i%3==0: cv.drawCircle(px,py,10,stroke(c_,3.2,.8))
        elif i%3==1: cv.drawCircle(px,py,5.5,fill(c_,.85))
        else: [cv.drawLine(px-8*p,py-8*q,px+8*p,py+8*q,stroke(c_,3.2,.8)) for p,q in((1,0),(0,1))]
    k_=('one',B.q)
    if k_ not in B._b: B._b[k_]=np.zeros((int(round(H*B.q)),int(round(W*B.q)),3),np.float32)
    return B._b[k_]
def window(B,S,q,r_,k,t,front):
    cv=S.cv; a=min(1.,k*1.6); x,y,w,h,r=r_; C=B.T
    if r<=4:
        front and x<9 and cv.drawRect(skia.Rect.MakeXYWH(x+w-1,-9,9,B.H+18),fill(WH,a)); return
    if not front:      # everything here follows from the window alone, so that it goes on without a break from picture to picture
        s_=1 if (B.F.sd//7919+B.F.sd)%2 else -1; R=min(w,h)*(.13 if B.tall else .20); cx,cy=x+w/2,y+h/2; ro=clamp((w/2-r)/70.); a2=1-ro
        far=clamp(abs(cy-B.H/2)/(B.H*.07)) if B.tall else clamp(abs(cx-B.W/2)/(B.W*.07)); o=(1 if cy>B.H/2 else -1) if B.tall else (1 if cx>B.W/2 else -1); P_=((-1,o),(1,o))[::s_] if B.tall else ((o,-1),(o,1))[::s_]; u_=min(ro,far)*k
        if u_>.02:
            for (u,v),z_,c_,ph in ((P_[0],1.,C.sd,0),(P_[1],.70,CO,1)): cv.drawCircle(cx+u*(w/2-R*.10),cy+v*(h/2-R*.10)+5*sin(t*1.1+ph),R*z_*u_,fill(c_,a))
        sof(cv,rrp(x,y,w,h,r),14,18,.18*a)
        if a2>.02:
            for i,(p,l) in enumerate(((150,70),(-30,60),(60,40))): rr_=w/2+22+12*(i%2); cv.drawArc(skia.Rect.MakeLTRB(cx-rr_,cy-rr_,cx+rr_,cy+rr_),p+8*sin(t+i),l*a2*a,False,stroke((C.bd,CO,C.sd)[i],6))
        return
    cv.drawPath(q,stroke(WH,12,a))
SK=Skill('flat-vector','Flat Vector Story','2D',(BS,BS),'pill',accent='#FFC869',run=1,rs=1.,first=1.6,
  look='drawn Somali people with real bodies, both arms at work, among moving graphics: circles that turn into charts, walls of work, bars that are stairs, one line that leads on; bright page in blue and sand, one coral; the camera travels from picture to picture',
  good='stories, family, society, character, health, school, work, business, numbers, everyday life',second=('#2A56C8',),colours='the blue takes your first colour, the sand your second (if it is warm); skin, white and coral stay',place=beside,into=LIVE,turn=turn_,turn0=turn_,out=TURN,move=TURN,ground=ground,window=window,test=beside_test,sub='pill',
  subs=lambda F:dict(bg=F.tint('#063B78',0,.95),fg='#FFFFFF',key=warm_(F,'#FFC869',1),r=.5,a=.97))
_pic=pics(SK); test=beside_test
def tone(F): h=lambda c:F.tint(c,0,.95); s_=warm_(F,'#FFC869',1); return Tone(n='flat',bg=['#FFFFFF']*4,glow=s_,ink=h('#004A87'),acc=CO,body='#00508F',warm=s_,low='#00508F',b=h('#2F9BDF'),bd=h('#0067B8'),bn=h('#004A87'),sd=s_,cr=cmix(s_,'#FFFFFF',.52),f=(BG,BS),dark=False,caps=False)
def pic(use,like='',**k):
    """like the @pic of the other skills; the camera moves the picture in and out"""
    g=_pic(use,like,**k)
    def f(fn):
        def go(B,p):
            B.K=Q.Cols(B.T); B.still=True; pt=fn(B,p); F=B.F
            def paint(S,t):
                mk=B.mk; o=0.
                if mk.go_in: o+=way_(F,p.i_)*(1-TRV(clamp((t-p.t0)/TURN)))
                if mk.go_out and mk.k+1<len(F.runs): q=F.runs[mk.k+1][0]; o-=way_(F,q.i_)*TRV(clamp((t-q.t0)/TURN))
                if abs(o)>=1.: return
                S.cv.save(); S.cv.translate(o*B.W if B.tall else 0,0 if B.tall else o*B.H); pt(S,t); S.cv.restore()
            return paint
        go.__name__=fn.__name__; return g(go)
    return f
def beside_test_(F,L):
    for j,p in enumerate(L): p.i_=j
    beside_test(F,L)
test=SK.test=beside_test_
# ================================================================ what the pictures are made of
def v_(B,n,s=0):
    """a choice that stays the same in this picture but is another one in another film, storyboard or picture"""
    return int(np.random.RandomState((B.F.sd+B.p.i_*131+s*977)%(2**31)).randint(n))
def who(B,k,i=0): k=k if k in PEOPLE else 'nin'; return look(B.K,k,v_(B,30,50+i))
def me_(B,own): return B.p.o.get('kind') or own      # who it is: named in the plan, or somebody
def on_(B,k,i,bg):
    """somebody whose clothes stand out from the circle behind him"""
    f=lambda c:np.array([int(c[j:j+2],16) for j in (1,3,5)],float); v=v_(B,30,50+i); k=k if k in PEOPLE else 'nin'
    for j in range(6):
        L=look(B.K,k,v+j)
        if min(np.abs(f(c)-f(bg)).sum() for c in ([L['scarf'],L['top']] if 'scarf' in L else [L['top']]))>130: break
    return L
def at_(x,y,R,z,d,u,v): s=R*.062*z; return x+d*u*s,y-.12*R+(94+v)*s      # a place in the measure of the body in a bust(): shoulder 7,-79, cheek 9,-88
def any_(B,i=0,adult=True): return (('nin','gabadh','hooyo','nin','oday','gabadh') if adult else ('nin','gabadh','wiil','gabadh_yar','oday','ayeeyo','hooyo'))[(v_(B,97,7)+i*(1 if not adult else 1))%(6 if adult else 7)]
def ttl(B,cv,x,A,t,t0,size=130,**k): return title(B,cv,x,A,t,t0,size,'l' if wd_(B.A) else 'c','m',col=B.T.bn,acc=CO,how='up',**k)
def wd_(A): return A.w>1300
def top_(B,p,key='word',s=.20,w=.32,sq=1.12):
    """the words above (or left, when it is broad) and the place of the drawing"""
    A=B.A
    if not p.o.get(key): a,g=None,Area(A.x,A.y,A.w,A.h*.98)
    elif wd_(A): a,g=A.cut(w,.03,True); a=Area(a.x,a.y,a.w,a.h*.92); g=Area(g.x,A.y,g.w,A.h*.98)
    else:
        a,g=Area(A.x,A.y,A.w,A.h*(s-.03)),Area(A.x,A.y+A.h*s,A.w,A.h*(.98-s))
    if g.h>g.w*sq: d=g.h-g.w*sq; g=Area(g.x,g.y+d*.5,g.w,g.w*sq); a=a and Area(a.x,a.y+d*.42,a.w,a.h)
    return a,g
def flip_(B,g,s=3):
    f=v_(B,2,s); return (lambda x:2*g.cx-x) if f else (lambda x:x),(-1 if f else 1)
def pill(B,cv,x,y,txt,z,k,bg=None,fg=WH,ic=None,mw=420,al='c',a=1.):
    if k<=.02 or not txt: return 0
    ii=z*1.5 if ic else 0; zz=fit(txt,BS,z,mw-z*1.5-ii); w=tw(txt,BS,zz)+z*1.5+ii; h=z*1.95; x=x if al=='c' else x+w/2 if al=='l' else x-w/2; cv.save(); cv.translate(x,y); cv.scale(k,k); q=RR(-w/2,-h/2,w,h,h/2); sof(cv,q,6,8,.15); cv.drawPath(q,fill(bg or B.T.bn)); ic and ico(cv,ic,-w/2+z*1.25,0,z*1.15,fg,2.4); put_(cv,txt,BS,zz,ii/2,zz*.35,fg); cv.restore(); return w
def card(cv,x,y,w,h,k,c=WH,r=20,rot=0.,fn=None,sh=.16):
    if k<=.02: return
    cv.save(); cv.translate(x,y); cv.rotate(rot); cv.scale(k,k); q=RR(-w/2,-h/2,w,h,r); sof(cv,q,10,12,sh); cv.drawPath(q,fill(c)); fn and fn(cv); cv.restore()
def tick(cv,x,y,r,k,bg,fg=WH):
    if k<=.02: return
    cv.drawCircle(x,y,r*min(1.15,k),fill(bg)); u=clamp(k); cv.drawPath(cut_(poly([(x-r*.42,y),(x-r*.1,y+r*.32),(x+r*.44,y-r*.32)]),0,max(.01,u)),stroke(fg,r*.2))
def bars(B,cv,x,y,w,h,V,t,t0,cs,gap=.22,step=.12,live=.03,r=8):
    n=len(V); b=w/n
    for i,v in enumerate(V):
        g=pop(t,t0+step*i,1.,.5)*(1+live*sin(t*1.4+i)); g*v>.01 and cv.drawPath(RR(x+b*i+b*gap/2,y-h*v*g,b*(1-gap),h*v*g,min(r,b*.3)),fill(cs[i%len(cs)]))
def donut(cv,x,y,R,V,cs,k,t,hole=.60,spin=10.,a0=-90.):
    if k<=.02: return
    tot=0.; s=sum(V)
    for v,c in zip(V,cs): ringseg(cv,x,y,R*hole*k,R*k,a0+t*spin+tot,a0+t*spin+tot+360.*v/s*min(1.,k)+.6,c); tot+=360.*v/s
def spark(cv,x,y,w,h,t,k,col,ph=0.,wd=5.,dot=None):
    """a living line of a chart"""
    q=skia.Path()
    for i in range(41): u=i/40; yy=y+h*(.5-.30*u-.16*sin(u*7+ph+t*.9)-.10*sin(u*15+ph*2-t*1.3)); (q.lineTo if i else q.moveTo)(x+w*u,yy)
    k>.01 and cv.drawPath(cut_(q,0,min(1,k)),stroke(col,wd))
    if dot and k>.98: m=skia.PathMeasure(q,False); p=m.getPosTan(m.getLength()*((t*.22+ph)%1)); p=p[0] if isinstance(p,tuple) else p; cv.drawCircle(p.x(),p.y(),wd*1.8,fill(dot))
def mini(B,kind,w,h,t,ph=0.,t0=0.,bg=WH):
    """the small living chart on a card"""
    C=B.T; a,b=(C.bd,CO) if bg==WH else (WH,C.sd)
    def f(cv):
        k=ss((t-t0)/.9)
        if kind==0: spark(cv,-w*.38,-h*.30,w*.76,h*.62,t,k,a,ph,max(4,h*.04),b)
        elif kind==1: bars(B,cv,-w*.36,h*.32,w*.72,h*.62,(.4,.65,.5,.95),t,t0,(a,b,a,b))
        elif kind==2: donut(cv,0,0,min(w,h)*.36,(5,3,2),(a,b,cmix(a,bg,.6)),k,t,.58,14)
        else:
            for i,l in enumerate((.76,.5,.64)): u=ss((t-t0-.15*i)/.6); y=-h*.24+h*.24*i; u>.02 and (cv.drawCircle(-w*.32,y,h*.05,fill(b if i%2 else a)),cv.drawPath(RR(-w*.22,y-h*.035,w*.62*l*u,h*.07,h*.035),fill(cmix(a,bg,.45))))
    return f
def link(cv,q,t,k,col,dots=(),w=7.,n=3,v=.18,r=11):
    """a line that is drawn, and dots that travel on it"""
    if k<=.01: return
    cv.drawPath(cut_(q,0,min(1,k)),stroke(col,w)); m=skia.PathMeasure(q,False); L=m.getLength()
    for i in range(n if dots else 0):
        u=(t*v+i/n)%1.
        if u<k-.01: p=m.getPosTan(L*u); p=p[0] if isinstance(p,tuple) else p; cv.drawCircle(p.x(),p.y(),r*min(1,u*9,(1-u)*9),fill(dots[i%len(dots)]))
def wire(*P): q=skia.Path(); q.moveTo(*P[0]); q.cubicTo(*P[1],*P[2],*P[3]); return q
def say_(B,cv,txt,x,y,z,k,t,t0,tail=1,mw=420,bg=WH,fg=None,A=None):
    """what somebody says, in a bubble that swings out of its tail; x,y = the tip"""
    if k<=.01 or not txt: return
    zz,L=wrap(txt,BS,mw-z*1.5,z*2.5,z,1.12,2); w=max(tw(' '.join(a for a,_ in l),BS,zz,-.012) for l in L)+z*1.5; h=zz*len(L)*1.12+z*.95; A=A or B.A; cx=clamp(x+tail*w*.24,A.x+w/2,A.x1-w/2); cv.save(); cv.translate(x,y); cv.rotate((1-k)*30*tail); cv.scale(k,k); cv.translate(-x,-y); q=RR(cx-w/2,y-h-z*.6,w,h,z*.55); q=skia.Op(q,poly([(x,y),(x+tail*z*.12,y-z*.8),(x+tail*z*1.0,y-z*.8)],True),skia.PathOp.kUnion_PathOp); sof(cv,q,9,10,.15); cv.drawPath(q,fill(bg)); j=0
    for i,l in enumerate(L):
        X=cx-tw(' '.join(a for a,_ in l),BS,zz,-.012)/2
        for a,_ in l: u=P(t,t0+.12+.09*j,.3); put_(cv,a,BS,zz,X,y-h-z*.6+z*.47+zz*.82+i*zz*1.12+(1-u)*8,fg or B.T.bn,'l',u,-.012); X+=tw(a+' x',BS,zz,-.012)-tw('x',BS,zz,-.012); j+=1
    cv.restore()
def thing(name,col,z=9.):
    """something in his hand"""
    return lambda cv,w,a,e:(cv.save(),cv.translate(w[0]+3.5,w[1]-4.5),ico(cv,name,0,0,z,col,2.2),cv.restore())
def tablet(B,t):
    C=B.T
    def f(cv,w,a,e): cv.save(); cv.translate(w[0]+3.2,w[1]-4); cv.rotate(-14); cv.drawPath(RR(-5,-9,11.5,16,1.6),fill(DK)); cv.drawPath(RR(-3.9,-7.8,9.3,13.4,.8),fill(cmix(C.b,WH,.5))); [cv.drawPath(RR(-2.6+i*2.5,4-h,1.7,h,.4),fill(c)) for i,(h,c) in enumerate(((4+1.5*sin(t*1.5),WH),(6.5+1.5*sin(t*1.5+1),C.bd),(8.6+1.2*sin(t*1.5+2),C.sd)))]; cv.restore()
    return f
def heart(cv,x,y,r,c,a=1.):
    if r<=.5: return
    q=skia.Path(); q.moveTo(0,r*.95); q.cubicTo(-r*1.5,-r*.05,-r*.95,-r*1.0,0,-r*.42); q.cubicTo(r*.95,-r*1.0,r*1.5,-r*.05,0,r*.95); q.close(); cv.save(); cv.translate(x,y); cv.drawPath(q,fill(c,a)); cv.restore()
def H_(g,m=.80,n=.62): return min(g.h*m,g.w*n)
def sp(B,t,a,b,ph=0): return Q.talk(t,a,b,ph)
# ================================================================ work, plans, learning
@pic('plans, goals, what somebody wants to do, reminders, a list that hangs on the wall','a wall of work: the entries fly out of somebody\'s hand onto it, one after another, each is ticked; beside them small charts live',least=2.9,word=('',22),items=(['Qorshe','Hadafyo'],(14,1,4)),icons=(['clipboard-list','target','calendar','coin'],(18,0,4)),thought=('',18),kind=('',12),group='liis',snd=(('items','click-tap-soft',.0,-8.),))
def qorshe(B,p):
    a,g=top_(B,p); T_=p.Ts('items',.15,.82); n=len(T_); h=H_(g,.80,.60); fl=g.y1-8; M,d=flip_(B,g); C=B.T; x=g.x+h*.27; bx0,bw,bh=g.x+g.w*.36,g.w*.64,min(g.h*.80,g.w*.62); by=g.y+(g.h-bh)*.18; bcx=M(bx0+bw/2); I=p.o['icons']; L=who(B,me_(B,('nin','gabadh','hooyo')[v_(B,3)])); L2=who(B,'gabadh',1); rh=min(bh*.72/n,bh*.27); z=min(rh*.36,40); ry=[by+bh*.10+rh*(i+.5) for i in range(n)]; rw=bw*.62; rx=M(bx0+bw*.06+rw/2); cxs=M(bx0+bw*.84)
    def paint(S,t):
        cv=S.cv; k=pop(t,B.t0+.10,.9,.4); card(cv,bcx,by+bh/2,bw,bh,k,cmix(C.b,WH,.52),32)
        if k<.5: return
        cv.save(); cv.clipPath(RR(bcx-bw/2,by,bw,bh,32),True); [cv.drawCircle(bcx-bw/2+30+i*34,by+bh-26,5*ss((t-B.t0-.6-i*.03)/.4)+.01,fill(C.bd,.55)) for i in range(int(bw/34))]; cv.restore()
        for j,(kk,c) in enumerate(((0,WH),(2,C.bn),(1,WH))): zc=min(bw*.25,bh*.27); card(cv,cxs,by+bh*(.19+.30*j)+4*sin(t*1.2+j),zc,zc,pop(t,B.t0+.55+.16*j,.9),c,18,0,mini(B,kk,zc,zc,t,j*1.7,B.t0+.9+.2*j,c))
        on=0; 
        for i in range(n): on=i if t>T_[i]-.55 else on
        up=max(P(t,T_[0]-.6,.6,EASY),.0); hx,hy=rx-d*(rw/2+6),ry[on]; prev=ry[max(0,on-1)]; hy=mix(prev,hy,P(t,T_[on]-.55,.45,EASY)); sh=(x,fl-h*.76); 
        m=man(cv,L,M(x),fl,h,t,d,f=(up,M(M(hx)),hy,'open',-10),n=(up*.55,M(x)+d*h*.17,fl-h*.55,'relax',0),yaw=.72,tilt=-4*up,say=sp(B,t,B.t0+.4,p.b),ph=.4); fx,fy=M(x)+d*h*.27,mix(fl-h*.62,hy,.55)
        for i,w in enumerate(p.o['items']):
            u=P(t,T_[i]-.40,.62,SWIFT); 
            if u<=0: continue
            X,Y=mix(fx,rx,u),mix(fy,ry[i],u)-sin(math.pi*u)*h*.10; s_=mix(.25,1.,u); cv.save(); cv.translate(X,Y); cv.rotate(-10*d*(1-u)); cv.scale(s_,s_); q=RR(-rw/2,-rh*.40,rw,rh*.80,rh*.24); sof(cv,q,7,8,.14); cv.drawPath(q,fill(WH)); c_=(C.bd,CO,C.sd,C.bn)[i%4]; cv.drawCircle(-rw/2+rh*.44,0,rh*.28,fill(c_)); i<len(I) and I[i] and ico(cv,I[i],-rw/2+rh*.44,0,rh*.32,WH if c_!=C.sd else C.bn,2.4); zz=fit(w,BS,z,rw-rh*1.55); put_(cv,w,BS,zz,-rw/2+rh*.88,zz*.35,C.bn,'l'); tick(cv,rw/2-rh*.36,0,rh*.19,P(t,T_[i]+.40,.45,POP),C.b); cv.restore()
        if p.o['thought']: k=pop(t,B.t0+.9,.8); r=h*.12; X,Y=M(x)+d*h*.02,max(g.y+r,fl-h*1.0-r*1.35); k>.02 and (cv.drawCircle(X,Y,r*k,fill(C.sd)),ico(cv,p.o['thought'],X,Y,r*1.15*k,C.bn,2.2,P(t,B.t0+1.1,.8,EASY)))
        a and ttl(B,cv,p.o['word'],a,t,p.T('word',.08))
    return paint
@pic('work, study, writing, computer, effort until late, a task that is done','a large circle in which somebody works at a table; out of the laptop come cards with living charts, at the word a tick',least=2.6,word=('Dadaal',18),kind=('nin',10),group='go',snd=lambda S,p,e,F:S.row('click-tap-soft',[p.t0+.8+i*.16 for i in range(10)],db=-15.))
def miis(B,p):
    a,g=top_(B,p); t1=p.T('word',.35); C=B.T; M,d=flip_(B,g); R=min(g.h*.46,g.w*.34); x=g.x+R*1.12; cy=g.y+g.h*.52; L=who(B,p.o['kind']); s=R*.0185; cw=min(g.w-2.5*R,g.h*.42); cx=x+R+cw*.42; 
    def paint(S,t):
        cv=S.cv; yy=cy+R*.90; X=M(x)
        def f(cv):
            cv.save(); cv.translate(X,0); cv.scale(d,1); cv.translate(-X,0); u=(1-pop(t,B.t0+.45,.9,.4))*R*1.6; cv.translate(0,u); lx=X-R*.42; cv.drawLine(lx,cy-R*1.3,lx,cy-R*.86,stroke(DK,4)); cv.drawPath(spl([(lx-R*.05,cy-R*.56,1),(lx+R*.05,cy-R*.56,1),(lx+R*.46,cy+R*.2,1),(lx-R*.46,cy+R*.2,1)],True,.1),fill(WH,.28)); cv.drawPath(spl([(lx-R*.06,cy-R*.86,1),(lx+R*.06,cy-R*.86,1),(lx+R*.25,cy-R*.62),(lx+R*.25,cy-R*.57,1),(lx-R*.25,cy-R*.57,1),(lx-R*.25,cy-R*.62)],True,.6),fill(CO)); cv.drawPath(RR(X-R*.68,yy-R*1.0,R*.30,R*.90,R*.12),fill(C.bn)); desk(cv,L,X-R*.36,yy,s,t,.6,sp(B,t,t1-.6,t1+.8),(t1-.5,t1+1.1)); T=yy-39*s; cv.drawPath(RR(X-R*1.1,T,R*2.2,R*.9,0),fill(cmix(C.sd,'#D98F2E',.45))); cv.drawPath(RR(X-R*.86,T-R*.02,R*1.72,R*.07,R*.03),fill(WH)); laptop(cv,X-R*.36,T,s,DK,C.sd); cv.drawPath(spl([(X+R*.60,T-R*.19,1),(X+R*.74,T-R*.19,1),(X+R*.72,T),(X+R*.62,T)],True,.3),fill(CO)); cv.restore()
        disc(cv,X,cy,R,(C.sd,cmix(C.b,WH,.35))[v_(B,2,2)],pop(t,B.t0+.1,1.),f,t,[(140,70,B.t0+.8),(150,46,B.t0+1.)])
        for j in range(3):
            T0=B.t0+.75+.28*j; k=pop(t,T0,.9); Y=cy+(j-1)*min(g.h*.31,cw*1.0)+5*sin(t*1.1+j); X1=M(cx+cw*(.02 if j==1 else -.14)); c=(WH,C.bn,WH)[j]; w=min(cw*.86,g.h*.29); link(cv,wire((X+d*R*.62,cy+R*.10),(X+d*R*1.0,cy+R*.1),(X1-d*w,Y),(X1-d*w*.5,Y)),t,P(t,T0-.2,.6),C.bn if j!=1 else CO,(C.sd,),5,1,.5,8); card(cv,X1,Y,w,w*.86,k,c,20,1.5*sin(t*.8+j),mini(B,(0,2,1)[j],w,w*.86,t,j*2.,T0+.3,c))
        tick(cv,X+d*R*.74,cy-R*.72,R*.17,P(t,t1+.25,.5,POP),C.bd); a and ttl(B,cv,p.o['word'],a,t,t1)
    return paint
@pic('teaching, a lesson, school, knowledge, an explanation, the word everybody should know','a teacher writes the word on a large board; pupils in front, one after another lifts a hand',least=2.7,word=('AQOON',14),label=('',22),kind=('',12),group='shay',snd=(('word','writing-pen-write',.0,-8.),))
def fasal(B,p):
    g=top_(B,p,'zz')[1] if False else None; A=B.A; g=Area(A.x,A.y,A.w,min(A.h*.98,A.w*1.02)); g=Area(g.x,A.y+(A.h*.98-g.h)*.5,g.w,g.h); t1=p.T('word',.25); C=B.T; M,d=flip_(B,g); h=min(g.h*.74,g.w*.56); fl=g.y+g.h*.90; bw,bh=min(g.w*.70,g.h*1.25),min(g.h*.54,g.w*.50); bx=g.x+h*.30+min(g.w*.06,60); by=g.y+g.h*.03; bw=min(bw,g.x1-bx); bcx=M(bx+bw/2); L=who(B,me_(B,('hooyo','nin','gabadh')[v_(B,3)])); n=4 if g.w>1000 else 3; kids=[who(B,('wiil','gabadh_yar')[(i+v_(B,2,9))%2],i+3) for i in range(n)]
    def paint(S,t):
        cv=S.cv; k=pop(t,B.t0+.1,.9,.3); card(cv,bcx,by+bh/2,bw+26,bh+26,k,cmix(C.sd,'#A86A1C',.30),26); card(cv,bcx,by+bh/2,bw,bh,k,C.bn,16,sh=0)
        if k<.6: return
        lab=p.o['label']; z=fit(p.o['word'],BG,bh*.34,bw*.80); Y=by+bh*(.42 if lab else .50); u=P(t,t1,.9,LIN); w=tw(p.o['word'],BG,z); x0=bcx-w/2; cv.save(); cv.clipRect(skia.Rect.MakeLTRB(x0-9,by,x0-9+(w+24)*u,by+bh)); put_(cv,p.o['word'],BG,z,bcx,Y,WH); cv.restore(); v=P(t,t1+.9,.4,EASY); v>0 and cv.drawPath(poly([(x0+w*v*i/20,Y+z*.22+4*sin(i*.9)) for i in range(21)]),stroke(C.sd,z*.06)); lab and put_(cv,lab,BS,fit(lab,BS,bh*.12,bw*.8),bcx,by+bh*.70,C.sd,'c',P(t,p.T('label',.65) if False else t1+1.1,.4)); bars(B,cv,M(bx+bw*.86)-bw*.07,by+bh*.93,bw*.14,bh*.16,(.4,.7,1.),t,t1+.5,(C.sd,CO,WH)); spark(cv,M(bx+bw*.15)-bw*.09,by+bh*.72,bw*.18,bh*.22,t,P(t,t1+.4,.8),C.b,0,4)
        tx=mix(M(bx+18),x0+w*u if d>0 else x0+w*u,.0)+d*10; ty=Y-z*.30+(z*.16*sin(t*13) if 0<u<1 else 0); g_=P(t,t1-.6,.6,EASY); x=M(g.x+h*.24)
        man(cv,L,x,fl,h,t,d,f=(g_,tx,ty,'point',-6),n=(.7*P(t,B.t0+.5,.6),x+d*h*.18,fl-h*.60,'talk',-8),near=None,far=None,say=sp(B,t,t1-.2,p.b),yaw=.6 if d>0 else .6,tilt=-3)
        for i in range(n):
            hh=h*.76; X=M(bx+bw*(.16+.74*i/max(1,n-1))*1.); k=pop(t,B.t0+.35+.12*i,.8); r=P(t,t1+.7+.34*i,.45,EASY); yy=g.y1+hh*.30+(1-k)*hh*.8; cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-99,-999,9999,g.y1+4)); man(cv,kids[i],X,yy,hh,t,-d,f=(r,X-d*hh*.13+3*sin(t*5+i),yy-hh*1.26,'open',-8),ph=i*1.3,shade=False,yaw=.7,tilt=-6,smile=.9); cv.restore()
        cv.drawPath(RR(g.x+g.w*.0 if d>0 else g.x,g.y1,g.w,10,5),fill(C.sd))
    return paint
@pic('worry, no sleep, loneliness, a hard night, thinking too much, pressure','a circle of night with a moon: somebody holds his head, the worries run around him, the ring of a clock turns',least=2.7,word=('',20),items=(['deyn','shaqo','berri'],(12,1,4)),kind=('',12),group='eray',snd=lambda S,p,e,F:S('time-clock',p.t0+.5,db=-13.,cut=max(.8,min(2.8,p.end-p.t0-.9))))
def habeen(B,p):
    a,g=top_(B,p); T_=p.Ts('items',.20,.80); n=len(T_); C=B.T; R=min(g.h*.40,g.w*.34); x,cy=g.cx,g.y+g.h*.54; L=on_(B,me_(B,('nin','gabadh')[v_(B,2)]),0,cmix(C.bn,'#021B3A',.45)); d=1 if v_(B,2,3) else -1
    def paint(S,t):
        cv=S.cv
        def f(cv):
            cv.save(); cv.clipPath(circ(x,cy,R),True); cv.drawCircle(x-d*R*.52,cy-R*.50,R*.20,fill('#FFF3D0')); cv.drawCircle(x-d*R*.43,cy-R*.55,R*.17,fill(cmix(C.bn,'#021B3A',.45))); [cv.drawCircle(x+R*q,cy+R*w,R*.016,fill(WH,.5+.5*sin(t*2+i))) for i,(q,w) in enumerate(((-.8,0),(.6,-.6),(.75,-.2),(.1,-.86),(-.2,-.75),(.84,.2)))]; cv.drawPath(RR(x-R*1.2,cy+R*.62,R*2.4,R,0),fill(C.bn)); cv.restore(); s=R*.062; k=pop(t,B.t0+.4,1.,.3); hd=P(t,B.t0+.6,.9,EASY); bust(cv,x,cy,R,L,d,t,.4,k,z=.92,nod=9+2*sin(t*.8),smile=-.45,yaw=.35,f=(hd,x+d*R*.50,cy+R*.42+2*sin(t*1.1),'flat',8),n=(hd,x+d*R*.10,cy+R*.62+2*sin(t*1.1+.6),'relax',0),brow=-.4)
        k=pop(t,B.t0+.1,1.); disc(cv,x,cy,R,cmix(C.bn,'#021B3A',.45),k,f,t,sh=.2)
        rr_=R*1.13; u=P(t,B.t0+.5,1.2); cv.drawArc(skia.Rect.MakeLTRB(x-rr_,cy-rr_,x+rr_,cy+rr_),-90,359.9*u,False,stroke(WH,R*.05)); cv.drawArc(skia.Rect.MakeLTRB(x-rr_,cy-rr_,x+rr_,cy+rr_),-90,min(359.,(t-B.t0)*62)*u,False,stroke(CO,R*.05)); q=math.radians(-90+min(359.,(t-B.t0)*62)); u>.6 and cv.drawCircle(x+rr_*cos(q),cy+rr_*sin(q),R*.055,fill(CO))
        z=min(R*.17,44); P_=[(-.95,-.62),(.98,-.30),(-1.0,.30),(.92,.52)] if d>0 else [(.95,-.62),(-.98,-.30),(1.0,.30),(-.92,.52)]
        for i,w in enumerate(p.o['items']): q=P_[i]; m=min(1.,(g.w/2-tw(w,BS,z)/2-z)/R/1.0); X=x+clamp(q[0]*R*1.05,-(g.w/2-tw(w,BS,z)/2-z),g.w/2-tw(w,BS,z)/2-z)+7*sin(t*1.1+i*2); Y=cy+R*q[1]*1.05+8*sin(t*1.4+i); pill(B,cv,X,Y,w,z,pop(t,T_[i],.7),(CO,C.sd,WH,C.b)[i],WH if i in(0,3) else C.bn)
        a and ttl(B,cv,p.o['word'],a,t,p.T('word',.08))
    return paint
# ================================================================ people together
@pic('two people talk, agreement, advice, a question and its answer, neighbours, a phone call','two large circles, in each somebody who speaks with both hands; their words swing out in bubbles, a line runs between them',least=2.8,a=('Maxaad qabtaa?',28),b=('Waan bilaabay!',28),word=('',20),who=(['gabadh','nin'],(12,2,2)),group='fariin',snd=(('a','click-tap-soft',.0,-8.),('b','click-tap-soft',.0,-8.)))
def wadahadal(B,p):
    a,g=top_(B,p); ta,tb=p.T('a',.12),p.T('b',.55); C=B.T; R=min(g.w*.225,g.h*.31); W_=[w if w in PEOPLE else 'nin' for w in p.o['who']]; u_=v_(B,2,4); xa,ya,xb,yb=g.x+R*1.12,g.y1-R*1.10-(0 if u_ else g.h*.02),g.x1-R*1.12,g.y1-R*1.10-(g.h*.04 if u_ else 0); cs=((C.sd,cmix(C.b,WH,.30)),(cmix(C.b,WH,.40),CO),(CO,C.sd))[v_(B,3,5)]; LA,LB=on_(B,W_[0],0,cs[0]),on_(B,W_[1],1,cs[1])
    def paint(S,t):
        cv=S.cv; ka=pop(t,B.t0+.1,1.); kb=pop(t,B.t0+.3,1.); xb-xa>R*2.9 and link(cv,wire((xa+R,ya),(xa+R*1.5,ya+R*.7),(xb-R*1.5,yb-R*.7),(xb-R,yb)),t,P(t,B.t0+.8,.8),C.bn,(CO,C.sd),6,2,.45,10)
        for (x,y,k,L,d,t0,t2,c,ph) in ((xa,ya,ka,LA,1,ta,tb,cs[0],.3),(xb,yb,kb,LB,-1,tb,tb+1.7,cs[1],2.1)):
            on=ss((t-t0+.15)/.45)*ss((t2+.2-t)/.5); lis=1-on; f=lambda cv:bust(cv,x,y,R,L,d,t,ph,pop(t,(B.t0+.35 if d>0 else B.t0+.55),1.,.4),sp(B,t,t0,t2-.15,ph),z=.76,nod=3*sin(t*3.2)*lis*(t>ta),f=(.35+.65*on,*at_(x,y,R,.76,d,18+1.2*sin(t*3.1),-74+2*sin(t*2.7)-4*on),'talk' if on>.3 else 'relax',-6*on),n=(.35+.5*on,*at_(x,y,R,.76,d,6+1.*sin(t*2.9),-76),'open',-10)); disc(cv,x,y,R,c,k,f,t,[(150 if d>0 else -40,70,B.t0+.9),(158 if d>0 else -32,46,B.t0+1.1)])
        z=min(g.w*.050,g.h*.072,50); say_(B,cv,p.o['a'],xa+R*.30,ya-R*1.16,z,P(t,ta,.6,POP)*(1 if xb-xa>R*2.9 else 1-P(t,tb-.25,.35,EASY)),t,ta,1,g.w*.60,WH,None,g); say_(B,cv,p.o['b'],xb-R*.30,yb-R*1.16-(z*2.9 if yb>ya-z*2 else 0)*0,z,P(t,tb,.6,POP),t,tb,-1,g.w*.40 if t<0 else g.w*.60,C.bn,WH,g) if t<tb+9 else None
        a and ttl(B,cv,p.o['word'],a,t,p.T('word',.05),120)
    return paint
@pic('family, love, home, being together, responsibility for children','father, mother and children come together in one large circle, hand in hand; the grandparents in their own circles, lines join them, a heart rises',least=2.6,word=('Qoyska',18),label=('',22),group='shay',snd=(('word','shimmer-short-soft',.0,-14.),))
def qoys(B,p):
    a,g=top_(B,p); t1=p.T('word',.35); C=B.T; R=min(g.h*.47,g.w*.36); x,cy=g.cx,g.y1-R*1.02; fl=cy+R*.66; h=R*1.18; dx=R*.40; ab,ho,wi,ga=who(B,'nin'),who(B,'hooyo',1),who(B,'wiil',2),who(B,'gabadh_yar',3); od,ay=on_(B,'oday',4,CO),on_(B,'ayeeyo',5,C.bn); r=R*.33; sx=min(g.w/2-r*1.1,R*1.24); sy=cy-R*.58
    A1,A2=Go(x-R*1.7,x-dx*1.30,fl,h,B.t0+.15,B.t0+1.55,on=True),Go(x+R*1.7,x+dx*1.30,fl,h*.97,B.t0+.2,B.t0+1.6,on=True)
    def paint(S,t):
        cv=S.cv
        def f(cv):
            cv.save(); cv.clipPath(circ(x,cy,R),True); cv.drawPath(RR(x-R*1.1,fl-R*.06,R*2.2,R,0),fill(C.b)); acacia(cv,x-R*.62,fl-R*.02,R*1.15,cmix(C.b,C.bn,.5),t,k=pop(t,B.t0+.4,.9)); cv.restore(); j=P(t,B.t0+1.5,.5,EASY); k=pop(t,B.t0+.55,.9); hy=fl-h*.39; 
            A1.draw(cv,ab,t,f=(j,x-dx*.72,hy,'hold',0),say=sp(B,t,t1,t1+1.)); A2.draw(cv,ho,t,f=(j,x+dx*.72,hy,'hold',0),ph=1.); h2=h*.62*max(.02,k); man(cv,wi,x-dx*.40,fl+6,h2,t,1,n=(j,x-dx*.75,hy+4,'hold',160),yaw=.3,ph=.8,smile=1.); man(cv,ga,x+dx*.40,fl+6,h2,t,-1,n=(j,x+dx*.75,hy+4,'hold',160),yaw=.3,ph=2.,smile=1.)
        disc(cv,x,cy,R,cmix(C.b,WH,.55),pop(t,B.t0+.05,1.),f,t,[(100,40,B.t0+.9),(20,40,B.t0+1.1)],C.bn)
        for s_,L,c,q in ((-1,od,CO,.7),(1,ay,C.bn,.9)): X,Y=x+s_*sx,sy+6*sin(t*1.1+s_); link(cv,wire((X,Y+r*.6),(X,cy-R*.4),(x+s_*R*.8,cy-R*.3),(x+s_*R*.55,cy-R*.1)),t,0,C.sd); disc(cv,X,Y,r,c,pop(t,B.t0+q,.9),lambda cv,X=X,Y=Y,L=L,s_=s_:bust(cv,X,Y,r,L,-s_,t,s_+1,pop(t,B.t0+q+.25,.9,.4),z=.92),t,[(200 if s_<0 else -60,50,B.t0+q+.5)],C.bn)
        k=P(t,t1,.6,POP)*(1+.06*sin(t*5)); Y=cy-R*.80-8*P(t,t1,2.); heart(cv,x,Y,R*.15*k,CO); [heart(cv,x+R*q*.5+bob(t,i,8),Y+R*.1-((t*36+i*50)%120),R*.05*P(t,t1+.3,.4)*(1-((t*36+i*50)%120)/120.),WH if i%2 else C.sd) for i,q in enumerate((-1,1,-.6,.7))]
        p.o['label'] and pill(B,cv,x,cy+R*.90,p.o['label'],min(40,R*.12),pop(t,p.T('label',.7) if False else t1+.7),C.bn); a and ttl(B,cv,p.o['word'],a,t,t1,160)
    return paint
@pic('everybody, a community, different people, a team, followers, customers, those who …','three to five circles with different people who greet and speak; each comes on its word with its name',least=2.6,items=(['Dhallinta','Waalidka','Macallinka'],(14,2,5)),who=([],(12,0,5)),word=('',22),group='liis',snd=(('items','click-tap-soft',.0,-9.),))
def dadka(B,p):
    a,g=top_(B,p); T_=p.Ts('items',.08,.78); n=len(T_); C=B.T; W_=(list(p.o['who'])+[('nin','gabadh','oday','hooyo','wiil')[(i+v_(B,5))%5] for i in range(len(p.o['who']),5)])[:n]; wide=g.w>g.h*1.45
    pos={2:[(.27,.50,.40),(.74,.54,.36)],3:[(.27,.34,.31),(.74,.30,.25),(.62,.76,.24)] if not wide else [(.18,.50,.36),(.51,.44,.31),(.82,.54,.34)],4:[(.24,.29,.26),(.72,.25,.22),(.27,.77,.21),(.74,.73,.25)] if not wide else [(.14,.38,.27),(.38,.62,.25),(.62,.36,.26),(.87,.60,.25)],5:[(.22,.26,.23),(.66,.22,.19),(.50,.58,.20),(.17,.78,.19),(.82,.76,.21)] if not wide else [(.11,.34,.22),(.31,.68,.22),(.51,.32,.23),(.71,.68,.22),(.90,.34,.21)]}[n]; fl=v_(B,2,3); U=min(g.w,g.h*(1.0 if not wide else 1.35)); cs=[(C.sd,CO,cmix(C.b,WH,.35),C.bn,cmix(C.b,WH,.55))[(i+v_(B,5,6))%5] for i in range(n)]; LK=[on_(B,w,i,cs[i]) for i,w in enumerate(W_)]; z=min(U*.045,38)
    P_=[(g.x+g.w*(1-u if fl else u),g.y+g.h*v*.94,min(U*r,g.w*.5*r*2.2)*(1 if wide else .92)) for u,v,r in pos]
    def paint(S,t):
        cv=S.cv
        for i in range(n-1): (x,y,r),(x2,y2,r2)=P_[i],P_[i+1]; link(cv,wire((x,y),(x+(x2-x)*.5,y+r*.5),(x+(x2-x)*.5,y2-r2*.5),(x2,y2)),t,P(t,T_[i+1]-.45,.6),C.bn,(CO,),5,1,.5,8)
        for i,(x,y,r) in enumerate(P_):
            y+=6*sin(t*1.1+i); T0=T_[i]-.35; d=1 if x<g.cx else -1; wv=P(t,T0+.5,.5,EASY)*(1-P(t,T0+2.4,.6)); disc(cv,x,y,r,cs[i],pop(t,T0,.95),lambda cv:bust(cv,x,y,r,LK[i],d,t,i*1.4,pop(t,T0+.2,.95,.4),sp(B,t,T0+.5,T0+1.5,i),z=.66 if LK[i].get('kid') else .74,f=(wv,*at_(x,y,r,.66 if LK[i].get('kid') else .74,d,18.5,-84 if i%2==0 else -74),'open' if i%2==0 else 'talk',(2+16*sin(t*7)*wv) if i%2==0 else -10+8*sin(t*3)),n=(.9*wv,*at_(x,y,r,.74,d,5,-76),'flat',-10)),t,[((200,-60)[d<0],60,T0+.6)]); pill(B,cv,x,y+r*.96,p.o['items'][i],z,pop(t,T_[i]+.05,.7),WH if cs[i]==C.bn else C.bn,C.bn if cs[i]==C.bn else WH,mw=g.w*.46)
        a and ttl(B,cv,p.o['word'],a,t,p.T('word',.05))
    return paint
@pic('help, a burden carried together, friends, somebody who cannot go on alone','somebody holds a large block with the word over his head and trembles; another comes, takes the other side, both lift it up',least=2.8,load=('Deyn',12),word=('Isku tiirsi',18),group='kala',snd=(('word','foley-fabric-touch',.0,-6.),))
def caawi(B,p):
    a,g=top_(B,p); t0=p.T('load',.2); t1=p.T('word',.6); C=B.T; h=H_(g,.60,.50); fl=g.y1-10; M,d=flip_(B,g); w,hh=min(h*1.25,g.w*.70),h*.34; X0=M(g.cx); x1=M(g.cx-w*.30); LA,LB=who(B,'nin'),who(B,('nin','gabadh')[v_(B,2,8)],1); G2=Go(M(g.x1+h*.5),M(g.cx+w*.30),fl,h,B.t0+.5,max(B.t0+1.7,t1-.25),on=True)
    def paint(S,t):
        cv=S.cv; r=min(g.h*.44,g.w*.40); disc(cv,X0,fl-r*.98,r,cmix(C.b,WH,.62),pop(t,B.t0+.05,1.),None,t,[(200,60,B.t0+.5),(-60,60,B.t0+.7)],C.b,0); up=P(t,t1+.15,.8,POP); tr=sin(t*21)*1.8*(1-up); k0=pop(t,B.t0+.2,.8,.3); cr=mix(7,0,up); y=fl-h*mix(.98,1.105,up)-hh/2; rot=mix(-6*d,0,up); e=math.radians(rot); hl=lambda u,s_=0:(X0+u*cos(e)+tr,y+hh*.46+u*sin(e)); j=P(t,t1-.15,.5,EASY); b1,b2=hl(d*-w*.20),hl(-d*w*.40); c1,c2=hl(d*w*.20),hl(d*w*.42)
        q=RR(-w/2,-hh/2,w,hh,hh*.2)
        man(cv,LA,x1,fl,h,t,d,f=(1,b1[0]-d*4,b1[1]+h*.045,'open',-10),n=(1,b2[0]+d*10,b2[1]+h*.045,'open',10),crouch=cr,lean=mix(5,0,up)+tr*.4,yaw=.6,tilt=mix(8,-8,up),smile=mix(-.4,1.,up)); G2.draw(cv,LB,t,f=(j,c1[0]+d*4,c1[1]+h*.045,'open',-10),n=(j,c2[0]-d*10,c2[1]+h*.045,'open',10),smile=.9,ph=1.7)
        cv.save(); cv.translate(X0+tr,y-(1-k0)*200); cv.rotate(rot); sof(cv,q,8,10,.2); cv.drawPath(q,fill(cmix(C.bn,C.bd,.6*up) if True else C.bn)); cv.drawPath(RR(-w/2,-hh/2,w,hh*.16,hh*.08),fill(WH,.14)); z=fit(p.o['load'],BG,hh*.56,w*.80); put_(cv,p.o['load'],BG,z,0,z*.36,WH,'c',P(t,min(t0,B.t0+.9),.4)); cv.restore()
        up<.5 and [cv.drawPath(oval_(x1+d*h*(.14+.05*i),fl-h*(.96-.03*i)+((t*70+i*30)%60),4,7),fill(C.b,.8*(1-((t*70+i*30)%60)/60.)*k0)) for i in range(3)]; up>.5 and [cv.drawLine(X0+w*.5*q_*.9,y-hh*.75,X0+w*.5*q_*1.1,y-hh*1.15,stroke(CO,7,min(1,up)*(1-P(t,t1+1.6,.5)))) for q_ in (-.8,0,.8)]; a and ttl(B,cv,p.o['word'],a,t,t1,140)
    return paint
@pic('buying and selling, price, profit, a customer, trust, a small business','a market table with a striped roof; the customer walks up and gives money, the price jumps out, the coins run into a small chart',least=2.8,price=('$5',10),word=('Ganacsi',18),group='shay',snd=(('price','click-latch-firm',.0,-7.),))
def suuq(B,p):
    a,g=top_(B,p); t1=p.T('price',.55); C=B.T; M,d=flip_(B,g); h=min(g.h*.70,g.w*.52); fl=g.y1-10; w=h*1.02; x=g.x+w*.07+6; T=fl-h*.42; se,cu=who(B,'hooyo'),who(B,('nin','gabadh')[v_(B,2,8)],1); cx=min(g.x1-h*.26,x+w+h*.34); G2=Go(M(g.x1+h*.35),M(cx),fl,h,B.t0+.1,max(B.t0+1.2,t1-.55),on=True)
    def paint(S,t):
        cv=S.cv; k0=pop(t,B.t0+.1,.9,.3); cv.save(); cv.translate(0,(1-k0)*h); X=lambda u:M(x+w*u); [cv.drawLine(X(q),fl,X(q),fl-h*1.14,stroke(cmix(C.sd,'#8A5A1C',.55),10)) for q in (.02,.98)]; gv=ss((t-t1+.45)/.4)*ss((t1+1.-t)/.5); mx,my=M(x+w*1.06),T-h*.13; man(cv,se,X(.45),fl-h*.02,h*.97,t,d,f=(gv,mx-d*h*.04,my+h*.02,'open',10),n=(.8*ss((t-t1-.5)/.5),X(.40),T-h*.04,'relax',0),say=sp(B,t,B.t0+.6,t1),shade=False,smile=.9); q=RR(min(X(0),X(1)),T,w,fl-T,8); cv.drawPath(q,fill(cmix(C.sd,WH,.25))); cv.drawPath(RR(min(X(0),X(1))-10,T-10,w+20,20,8),fill(cmix(C.sd,'#D98F2E',.5)))
        v=[.5+.5*P(t,t1+.35+.15*i,.6,POP)*(.3+.23*i) for i in range(4)]; bars(B,cv,min(X(.2),X(.8)),fl-h*.05,w*.6,h*.28,[.25*(1-P(t,t1+.35,.6))+P(t,t1+.35+.12*i,.7,EASY)*(.35+.2*i) for i in range(4)],t,B.t0+.3,(C.bn,C.b,CO,C.bd))
        for i in range(8): c=(CO,WH,C.b,cmix(C.sd,'#E8890C',.6))[i%4]; X1=X(.10+.112*i); cv.drawCircle(X1,T-h*.048,h*.042,fill(c)); i%2 and cv.drawCircle(X1-d*w*.055,T-h*.11,h*.038,fill(cmix(c,'#00264A',.06)))
        n=7; aw=w*1.14; y=fl-h*1.22; x0=X(.5)-aw/2
        for i in range(n): X1=x0+aw*i/n; q=skia.Path(); q.moveTo(X1+aw*.02*(3-i)/3,y); q.lineTo(X1+aw/n+aw*.02*(2-i)/3,y); q.lineTo(X1+aw/n,y+h*.15); q.arcTo(skia.Rect.MakeLTRB(X1,y+h*.11,X1+aw/n,y+h*.20),0,180,False); q.close(); cv.drawPath(q,fill(C.bd if i%2 else WH))
        cv.restore()
        def note(cv,wr,a_,e): cv.save(); cv.translate(wr[0]+5,wr[1]-3); cv.rotate(-16); cv.drawPath(RR(-5.5,-3,12,6,.8),fill('#4FA86A')); cv.drawCircle(.5,0,1.7,fill(WH,.85)); cv.restore()
        G2.draw(cv,cu,t,f=(gv,mx+d*h*.05,my,'grip',-6),far=note if t<t1+.12 else None,ph=1.2,smile=.9,say=sp(B,t,t1-.3,t1+.6))
        for i in range(5): u=ss((t-t1-.05-.10*i)/.7); 0<u<1 and cv.drawCircle(mix(mx,X(.28+.14*i),u),mix(my,fl-h*.22,u)-sin(math.pi*u)*h*.30,h*.030,fill(C.sd)) 
        k=P(t,t1,.6,POP); z=min(h*.15,90)
        if k>.01: ww=tw(p.o['price'],BG,z)+z*1.1; cv.save(); cv.translate(M(min(g.x1-ww/2-6,x+w*1.16)),fl-h*1.12+5*sin(t*1.5)); cv.rotate(-6*d+2*sin(t*2)); cv.scale(k,k); q=RR(-ww/2,-z*.78,ww,z*1.56,z*.4); sof(cv,q,9,10,.18); cv.drawPath(q,fill(CO)); put_(cv,p.o['price'],BG,z,0,z*.35,WH); cv.restore()
        a and ttl(B,cv,p.o['word'],a,t,p.T('word',.15),150)
    return paint
# ================================================================ ways, steps, growth
@pic('a long way, patience, going on, life as a journey, the days pass','somebody walks on one golden line; the land, trees and stations go by, dots run ahead of him',least=2.6,word=('Socdaal [dheer]',22),stops=(['2024','2025','2026'],(12,0,3)),kind=('nin',12),group='go',snd=lambda S,p,e,F:S.row('foley-fabric-touch',[p.t0+.7+i*.5 for i in range(int(max(1,(p.end-p.t0-1)/.5)))],db=-12.))
def safar(B,p):
    a,g=top_(B,p); t1=p.T('word',.25); st=p.o['stops']; T_=p.Ts('stops',.25,.85) if st else []; C=B.T; h=min(g.h*.66,g.w*.46); fl=g.y1-g.h*.09; s=h/104.; v=37*s/.54; dur=max(4.,p.end-p.t0+3); a0=p.t0-1.; n=int(dur/.54)+3; W=Q.Walk([(a0+.54*j,(a0+.54*j)*v,fl,0) for j in range(-1,n)],s,sw=.84,lift=4.5,fps=120,end=a0+dur,t0=a0); L=who(B,p.o['kind']); G=object.__new__(Go); G.fy=lambda u:fl; G.W,G.s,G.d,G.t0,G.t1,G.h=W,s,1,-99,1e9,h; x0=g.x+g.w*(.40 if st else .46); bag=('briefcase','backpack')[0]
    def paint(S,t):
        cv=S.cv; cam=t*v-x0; wx=W.at(t)[0]; r=min(g.h*.40,g.w*.40); l0,r0=(g.x-(70 if B.tall else -14)),g.x1+(70 if B.tall else 40); disc(cv,g.cx+g.w*.16,fl-r*.92,r,cmix(C.sd,WH,.45),pop(t,B.t0+.05,1.),None,t,[(-70,80,B.t0+.6),(-60,50,B.t0+.8)],C.sd,0)
        ed=lambda X,m=110.:clamp((X-l0)/m)*clamp((r0-X)/m)
        for i in range(-1,5): X=l0+((i*g.w*.52-(t-p.t0)*v*.45+g.w*1.1)%(g.w*1.9))-g.w*.2; k=ed(X)*pop(t,B.t0+.1+.08*i,.8); k>.02 and acacia(cv,X,fl-6,h*(.60+.20*(i%2)),(cmix(C.b,WH,.15),C.bd,cmix(C.b,WH,.35))[i%3],t,i,k=k)
        y=lambda X:fl+9+0*X; u=P(t,B.t0+.05,.9); cv.drawLine(l0+20,fl+9,mix(l0+20,r0-20,u),fl+9,stroke(C.sd,12)); 
        for i in range(6): X=l0+((i*g.w*.24+t*v*.25)%(r0-l0)); k=ed(X,70)*u; k>.05 and cv.drawCircle(X,fl+9,11*k,fill((C.bn,CO,C.bd)[i%3]))
        for i,w in enumerate(st):
            X=x0+h*.36-(t-T_[i])*v*.42; k=ed(X)*pop(t,max(B.t0+.3,T_[i]-1.4),.7); on=t>T_[i]
            if k>.02: Y=fl-h*(1.03+.0*i); cv.drawLine(X,fl,X,mix(fl,Y,k),stroke(C.bn,5)); pill(B,cv,X,Y,w,min(h*.095,42),k*(1+.18*math.exp(-abs(t-T_[i])*4)),CO if on else WH,WH if on else C.bn,mw=g.w*.4)
        cv.save(); cv.translate(-wx+x0,0); G.draw(cv,L,t,ph=.3); cv.restore(); a and ttl(B,cv,p.o['word'],a,t,t1,150)
    return paint
@pic('stages of life, generations, growing older, levels, steps up','columns rise and become stairs; on each somebody stands, a child, a grown one, an old one; a dotted way leads up',least=2.9,items=(['Carruur','Dhallin','Waayeel'],(14,3,3)),who=('dumar',6),word=('',22),group='liis',snd=(('items','foley-wood-touch',.0,-9.),))
def dabaqad(B,p):
    a,g=top_(B,p); T_=p.Ts('items',.12,.80); n=3; C=B.T; w=g.w/n; h=min(g.h*.50,w*1.35); hs=[g.h*(.17+.165*i) for i in range(n)]; m=p.o['who'][:1].lower() in('r','n'); KD=('wiil','nin','oday') if m else ('gabadh_yar','gabadh','ayeeyo'); L=[who(B,k,i) for i,k in enumerate(KD)]; y1=g.y1; cs=((cmix(C.sd,WH,.1),cmix(C.sd,WH,.6)),(C.b,cmix(C.b,WH,.5)),(C.bn,cmix(C.bn,C.b,.6)))
    def paint(S,t):
        cv=S.cv; z=min(w*.15,46); tops=[]
        for i in range(n):
            k=pop(t,(T_[i]-.55) if i else B.t0+.1,1.,.35); y=y1-hs[i]*k; tops.append(y); q=RR(g.x+w*i+5,y,w-10,y1-y+0,22); k>.02 and (cv.drawPath(q,vgrad(y,y1,[cs[i][0],cs[i][1]])),pill(B,cv,g.x+w*(i+.5),y1-min(hs[0]*.5,z*1.6),p.o['items'][i],z*.86,pop(t,T_[i],.6),WH,C.bn,mw=w*.96))
        for i in range(n):
            k=pop(t,T_[i]-.10,.75,.6); hh=h*(.68,1.,.95)[i]; X=g.x+w*(i+.5); wv=P(t,T_[i]+.3,.5,EASY)*(1-P(t,T_[i]+1.8,.6)) if i<2 else 0
            if k>.03: man(cv,L[i],X,tops[i]+2,hh*k,t,1,f=((wv,X+hh*.18,tops[i]-hh*1.02,'open',-8+12*sin(t*7)*wv) if i<2 else (1,X+hh*.20,tops[i]-hh*.46,'grip',10)),far=None if i<2 else (lambda cv,w_,a_,e:cv.drawLine(w_[0]+2,w_[1]-3,w_[0]+4,0,stroke('#7A4B28',2.2))),ph=i*1.7,say=sp(B,t,T_[i]+.1,T_[i]+1.,i))
        if t>T_[0]: q=wire((g.x+w*.72,tops[0]-h*.75),(g.x+w*.9,tops[0]-h*1.1),(g.x+w*1.0,tops[1]-h*1.1),(g.x+w*1.30,tops[1]-h*1.12)); u=P(t,T_[1]-.5,.8); link(cv,q,t,u,CO,(),6); q=wire((g.x+w*1.72,tops[1]-h*1.05),(g.x+w*1.85,tops[1]-h*1.2),(g.x+w*1.95,tops[2]-h*.9),(g.x+w*2.14,tops[2]-h*.86)); link(cv,q,t,P(t,T_[2]-.5,.8),CO,(),6)
        a and ttl(B,cv,p.o['word'],a,t,p.T('word',.05))
    return paint
@pic('growing, more and more, income, progress, results that rise; the entries name the columns','columns grow out of the ground one after another, a line climbs over them; somebody pushes the last one up with both hands',least=2.7,items=([],(10,0,5)),value=('',8),word=('Kor u kac',18),kind=('',12),group='tiro',snd=(('word','foley-wood-touch',.0,-9.),))
def koritaan(B,p):
    a,g=top_(B,p); C=B.T; it=p.o['items']; n=max(3,min(5,len(it) or 4+v_(B,2))); T_=p.Ts('items',.08,.7) if it else [p.t0+.75+.26*i for i in range(n)]; T_=(T_+[T_[-1]+.3*(j+1) for j in range(5)])[:n]; t1=p.T('word',.45); M,d=(lambda x:x),1      # what grows is read from left to right
    h=H_(g,.62,.42); fl=g.y1-(46 if it else 14); bw=g.w-h*.62; bx=g.x+h*.62; w=bw/n; top=g.h*(.80 if p.o['value'] else .90)-(46 if it else 0); V=[.26+.74*(i/(n-1))**1.15 for i in range(n)]; cs=(C.sd,cmix(C.b,WH,.35),CO,C.b,C.bn)[-n:] if n<5 else (C.sd,cmix(C.b,WH,.35),CO,C.b,C.bn); L=who(B,me_(B,('nin','gabadh')[v_(B,2,8)])); x=M(g.x+h*.30)
    def paint(S,t):
        cv=S.cv; u=P(t,B.t0+.1,.8); cv.drawLine(M(bx-10),fl,M(mix(bx-10,g.x1,u)),fl,stroke(C.bn,7)); pts=[]
        for i in range(n):
            k=pop(t,T_[i]-.25,1.05,.45)*(1+.012*sin(t*1.5+i)); X=M(bx+w*(i+.5)); hh=top*V[i]*k; hh>3 and (cv.drawPath(RR(X-w*.36,fl-hh,w*.72,hh,min(18,w*.16)),vgrad(fl-hh,fl,[cs[i],cmix(cs[i],WH,.30)])),cv.drawPath(RR(X-w*.36,fl-hh,w*.12,hh,min(9,w*.08)),fill(WH,.16))); pts.append((X,fl-top*V[i]-min(34,g.h*.05))); i<len(it) and put_(cv,it[i],BS,fit(it[i],BS,min(34,w*.24),w*.94),X,fl+38,C.bn,'c',P(t,T_[i],.4))
        q=curve(pts,60); k=P(t,T_[0]+.2,max(.9,T_[-1]-T_[0]+.5),EASY); Q_=poly([tuple(map(float,c)) for c in q]); k>.02 and cv.drawPath(cut_(Q_,0,k),stroke(WH,13)); k>.02 and cv.drawPath(cut_(Q_,0,k),stroke(C.bn,7)); X,Y,ang=along(q,k); k>.05 and (cv.save(),cv.translate(X,Y),cv.rotate(ang),cv.drawPath(spl([(26,0,1),(-14,-22,1),(-5,0,1),(-14,22,1)],True,.1),fill(CO)),cv.restore())
        X0=M(bx+w*.10); k=P(t,B.t0+.5,.6,EASY); up=P(t,t1-.2,.7,EASY); kk=pop(t,T_[0]-.25,1.05,.45); man(cv,L,x,fl,h,t,d,f=(k,mix(X0,x+d*h*.20,up),mix(fl-top*V[0]*kk*.9-h*.02,fl-h*1.02,up),'open',mix(-30,-8,up)),n=(k,mix(X0-d*8,x-d*h*.12,up*0),mix(fl-top*V[0]*kk*.55,fl-h*.55,up),'open',-20*(1-up)),smile=.6+.4*up,tilt=-7*up,say=sp(B,t,t1,t1+1.))
        if p.o['value']: tv=p.T('value',.5) if False else T_[-1]+.1; pill(B,cv,clamp(M(bx+w*(n-.5)),g.x+90,g.x1-90),fl-top-min(80,g.h*.115),count_(p.o['value'],P(t,tv,.9,EASY)),min(48,g.h*.075),pop(t,tv,.7),CO)
        a and ttl(B,cv,p.o['word'],a,t,t1,150)
    return paint
@pic('steps, how it is done, first, then, at last, a process, the order of things','one line winds through the page from circle to circle, each lights up on its word with its number; dots run along it, at the end somebody waves',least=2.9,items=(['Bilow','Dadaal','Guul'],(14,2,4)),icons=([],(18,0,4)),word=('',22),kind=('',12),group='liis',snd=(('items','click-tap-soft',.0,-8.),))
def waddo(B,p):
    a,g=top_(B,p); T_=p.Ts('items',.08,.80); n=len(T_); C=B.T; I=list(p.o['icons'])+['']*4; wide=g.w>g.h*1.45; M,d=flip_(B,g); r=min(g.h*.15 if not wide else g.h*.17,g.w*.125); h=min(g.h*.50,g.w*.36); L=who(B,me_(B,any_(B))); 
    P_=[(g.x+r*1.2+(g.w-h*.62-r*2.2)*(i/(n-1)),g.y+g.h*(.62-.40*(i%2)) if n>2 else g.y+g.h*(.66-.36*i)) for i in range(n)] if wide else [(g.x+g.w*(.20 if i%2==0 else .58),g.y+r*1.15+(g.h-2.3*r-(0 if n>2 else g.h*.2))*(i/(n-1))) for i in range(n)]
    P_=[(M(x),y) for x,y in P_]; px=M(g.x1-h*.30); fl=g.y1-12; z=min(r*.54,42)
    q=skia.Path(); q.moveTo(P_[0][0]-d*r*3.2,P_[0][1]-r*.4)
    A_=[(P_[0][0]-d*r*3.2,P_[0][1]-r*.4)]+P_+[(px-d*h*.30,fl-4)]
    for (x0,y0),(x1,y1) in zip(A_,A_[1:]): e=x1-x0; q.cubicTo(*((x0+e*.5,y0,x0+e*.5,y1) if wide or abs(y1-y0)<r else (x0+e*.85,y0,x1,y0+(y1-y0)*.35)),x1,y1)
    def paint(S,t):
        cv=S.cv; ks=[0.]+[P(t,T_[i]-.55,.6) for i in range(n)]+[P(t,T_[-1]+.2,.7)]; k=(sum(ks))/(n+1); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(g.x-60,-999,g.x1+60,9999)); link(cv,q,t,k,C.sd,(C.bn,CO,C.bd),11,5,.13,13); cv.restore()
        for i,(x,y) in enumerate(P_):
            u=pop(t,T_[i]-.10,.8); g0=pop(t,B.t0+.25+.1*i,.7); c=(CO,C.b,C.bn,C.bd)[(i+v_(B,4,5))%4]; cv.drawPath(circ(x,y,r*.55*g0),fill(WH)); u>.02 and (sof(cv,circ(x,y,r*u),8,9,.16),cv.drawPath(circ(x,y,r*u),fill(c)),cv.drawArc(skia.Rect.MakeLTRB(x-r*1.18,y-r*1.18,x+r*1.18,y+r*1.18),-90+t*20,280*min(1,u),False,stroke(c,5)))
            if u>.3: (ico(cv,I[i],x,y,r*1.0,WH,2.2,P(t,T_[i],.7,EASY)) if I[i] else put_(cv,str(i+1),BG,r*1.05,x,y+r*.37,WH))
            if wide: pill(B,cv,x,y+r*1.55,p.o['items'][i],z,pop(t,T_[i]+.08,.7),WH,C.bn,mw=g.w*.32)
            else: s_=1 if (x-g.x<g.w*.5) else -1; room=(g.x1-x-r*1.3) if s_>0 else (x-r*1.3-g.x); pill(B,cv,x+s_*r*1.32,y,p.o['items'][i],z,pop(t,T_[i]+.08,.7),WH,C.bn,mw=room if i<n-1 or True else 200,al='l' if s_>0 else 'r')
        k=pop(t,B.t0+.4,.9,.3); wv=P(t,T_[-1]+.1,.6,EASY); hh=h; cv.save(); cv.translate(0,(1-k)*h*.6); k>.05 and man(cv,L,px,fl,hh,t,-d,f=(wv,px-d*hh*.20,fl-hh*1.02,'open',-8+12*sin(t*7)*wv),n=(.6*(1-wv),px-d*hh*.2,fl-hh*.6,'point',0),tilt=-5,smile=.6+.4*wv,al=1) ; cv.restore()
        a and ttl(B,cv,p.o['word'],a,t,p.T('word',.05))
    return paint
@pic('planting and waiting, investing, what you do today for tomorrow, results take time','a farmer waters a seed; the sun runs over its arc, the tree grows large, and columns grow with it',least=2.8,word=('Dulqaad',18),label=('',20),kind=('',12),group='eray',snd=lambda S,p,e,F:S.air(e.get('word',p.t0+1.)-.1,e.get('word',p.t0+1.)+1.8,db=-13.))
def beer(B,p):
    a,g=top_(B,p); t1=p.T('word',.35); C=B.T; M,d=flip_(B,g); h=min(g.h*.62,g.w*.44); fl=g.y1-g.h*.05; x=g.x+h*.32; X=M(min(g.x1-h*.60,x+h*1.02)); r=min(g.h*.44,g.w*.36); L=who(B,me_(B,('nin','oday')[v_(B,2)])); RX=X
    def paint(S,t):
        cv=S.cv; gr=P(t,t1-.1,2.2,EASY); w=P(t,B.t0+.5,.5,EASY)*(1-P(t,t1+1.1,.6,EASY)); disc(cv,RX,fl-r*.9,r,cmix(C.b,WH,.60),pop(t,B.t0+.05,1.),None,t,(),C.b,0); u=clamp((t-B.t0-.3)/max(1.6,t1+1.6-B.t0)); q=math.radians(200+140*ss(u)); sx,sy=RX+r*1.0*cos(q),fl-r*.55+r*1.02*sin(q); k=pop(t,B.t0+.3,.8); cv.drawCircle(sx,sy,r*.20*k,fill(C.sd,.4)); cv.drawCircle(sx,sy,r*.145*k,fill(C.sd))
        for i in range(4): k=P(t,t1+.1+.22*i,.8,POP); k>.02 and cv.drawPath(RR(RX-d*r*.0+d*(r*(.38+.0*i)+i*r*.20)-r*.07,fl-r*(.30+.22*i)*k,r*.14,r*(.30+.22*i)*k,8),fill((cmix(C.b,WH,.2),C.b,C.bd,C.bn)[i],.55))
        cv.drawPath(RR(g.x,fl,g.w,g.h*.05+8,14),fill(cmix(C.sd,'#D98F2E',.35),pop(t,B.t0+.1,.7) if t<B.t0+.8 else 1.)); s0=P(t,B.t0+.9,.8,POP)*(1-clamp((gr-.10)/.10)); s0>.02 and (cv.drawLine(X,fl,X,fl-h*.17*s0,stroke('#4FA86A',h*.022)),[leafp(cv,X,fl-h*.13*s0,h*.13*s0,s_*62+4*sin(t*2),'#5DBB7A') for s_ in (-1,1)]); gr>.06 and acacia(cv,X,fl+3,h*1.35,'#3E9A62',t,k=clamp((gr-.06)/.94)); [cv.drawCircle(X+h*1.25*o,fl-h*(1.02+.10*(i%2)),h*.034*P(t,t1+2.0+.12*i,.5,POP)+.01,fill(CO if i%2 else C.sd)) for i,o in enumerate((-.26,-.08,.10,.28))]
        def can(cv,wr,a_,e): cv.save(); cv.translate(wr[0]+2,wr[1]+3); cv.rotate(24*w); cv.drawPath(RR(-4,-2,12,10,2),fill(C.bd)); cv.drawPath(poly([(7,3),(14,-3)]),stroke(C.bd,2.4)); cv.drawArc(skia.Rect.MakeLTRB(-2,-7,6,2),180,180,False,stroke(C.bd,1.6)); cv.restore()
        m=M(x); hx,hy=m+d*h*.27,fl-h*.60; up=P(t,t1+1.6,.6,EASY); man(cv,L,m,fl+2,h,t,d,f=(mix(.35,1.,w)*(1-up)+up*.3,hx,hy,'grip',6),n=(max(.75*w,up),m+d*h*(.16 if up<.5 else .10),mix(fl-h*.62,fl-h*1.02,up),'hold' if up<.5 else 'open',-6),far=can,lean=4*w,tilt=mix(6*w,-9,up),smile=.6+.4*up)
        w>.4 and [(lambda v:cv.drawPath(oval_(mix(hx+d*h*.17,X,v),mix(hy+h*.02,fl-6,v**1.7),4,7),fill(C.b,.9*w)))((t*1.7+i*.2)%1) for i in range(5)]; a and ttl(B,cv,p.o['word'],a,t,t1,150); p.o['label'] and pill(B,cv,X,g.y1-g.h*.01,p.o['label'],min(36,B.A.h*.042),pop(t,t1+1.2),C.bn)
    return paint
@pic('courage, risk, travel over water, trade, storms of life, going on in spite of waves','a round window on the sea: a dhow climbs over high waves, somebody holds the mast and points ahead; the waves run out of the circle',least=2.6,word=('Geesinimo',18),kind=('',12),group='go',snd=lambda S,p,e,F:S.air(p.t0+.1,min(p.end,p.t0+2.8),db=-9.))
def badda(B,p):
    a,g=top_(B,p); t1=p.T('word',.3); C=B.T; R=min(g.h*.48,g.w*.42); x0,cy=g.cx,g.y1-R*1.02; s_=R*1.30; d=1 if v_(B,2,3) else -1; L=who(B,me_(B,'nin'))
    def paint(S,t):
        cv=S.cv; k=pop(t,B.t0+.05,1.); x=np.linspace(-R*1.5,R*1.5,70); f=lambda i,X:cy+R*(.34+.20*i)+R*.105*np.sin(X/R*2.6*(1+.15*i)-t*(1.6+.2*i)+i*1.3); ar=lambda i:poly([(float(x0+q),float(w)) for q,w in zip(x,f(i,x))]+[(x0+R*1.6,cy+R*2),(x0-R*1.6,cy+R*2)],True)
        def fn(cv):
            cv.save(); cv.translate(x0,0); cv.scale(d,1); cv.translate(-x0,0); u=P(t,B.t0+.3,1.7,SWIFT); X=mix(-R*1.9,-R*.02,u)+R*.05*sin(t*.7); Y=float(f(1,np.array([X]))[0]); sl=float(f(1,np.array([X+R*.2]))[0]-f(1,np.array([X-R*.2]))[0])/(R*.4); cv.save(); cv.clipPath(circ(x0,cy,R*k),True); cv.drawCircle(x0+R*.50,cy-R*.42,R*.26,fill(C.sd,.45)); cv.drawCircle(x0+R*.50,cy-R*.42,R*.18,fill(C.sd)); cv.drawPath(ar(0),fill(cmix(C.b,WH,.25))); cv.restore()
            cv.save(); cv.clipPath(skia.Op(circ(x0,cy,R*k),RR(x0-R,cy-R*1.6,R*2,R*1.6,0),skia.PathOp.kUnion_PathOp),True); cv.translate(x0+X,Y+s_*.02); cv.rotate(math.degrees(sl)*.7-2); s=s_/100.; cv.save(); cv.scale(s,s); cv.drawLine(6,-8,10,-80,stroke('#5B3A22',2.4)); q=skia.Path(); bl=1.5*sin(t*1.6); q.moveTo(-20,-18); q.cubicTo(-4+bl,-42,10+bl,-66,26,-92); q.cubicTo(42+bl*2,-60,44+bl*2,-34,34,-16); q.cubicTo(16,-11,-6,-12,-20,-18); q.close(); cv.drawPath(q,fill(WH)); cv.save(); cv.clipPath(q,True); cv.drawPath(poly([(-30,-34),(50,-34),(50,-24),(-30,-24)],True),fill(CO)); cv.restore(); cv.drawLine(-22,-17,28,-95,stroke('#5B3A22',1.8)); cv.restore(); pt=P(t,t1-.2,.6,EASY); hm=s_*.40; man(cv,L,-s_*.24,-s_*.02,hm,t,1,f=(max(.5,pt),-s_*.24+hm*.60,-s_*.02-hm*mix(.6,.86,pt),'point',0),n=(1,-s_*.24-hm*.10,-s_*.02-hm*.62,'grip',-20),shade=False,tilt=-4); cv.scale(s,s); q=skia.Path(); q.moveTo(-42,-14); q.cubicTo(-20,-5,18,-5,44,-19); q.cubicTo(38,-2,28,8,12,9); q.lineTo(-22,9); q.cubicTo(-34,8,-40,-2,-42,-14); q.close(); cv.drawPath(q,fill('#7A4B28')); cv.drawPath(poly([(-41,-10),(-10,-2.5),(20,-3.5),(43,-14)]),stroke(C.sd,1.8)); cv.restore()
            cv.save(); cv.clipPath(circ(x0,cy,R*k),True); cv.drawPath(ar(1),fill(C.b)); cv.drawPath(poly([(float(x0+q),float(w)) for q,w in zip(x,f(1,x))]),stroke(WH,5,.8)); cv.drawPath(ar(2),fill(C.bd)); cv.restore(); cv.restore()
        disc(cv,x0,cy,R,cmix(C.b,WH,.72),k,None,t,[(150,60,B.t0+.7),(158,40,B.t0+.9),(-20,50,B.t0+1.)],C.bn); k>.02 and fn(cv); [cv.drawPath(poly([(gx-16,gy-7*sin(t*5+i)),(gx,gy),(gx+16,gy-7*sin(t*5+i))]),stroke(C.bn,4,P(t,B.t0+.8,.5))) for i,(gx,gy) in enumerate(((x0-R*.70+t*9%90,cy-R*.60),(x0-R*.45+t*7%90,cy-R*.80)))]; a and ttl(B,cv,p.o['word'],a,t,t1,150)
    return paint
@pic('a high goal, effort, almost there, reaching the top, or not there yet (value 0 to 100 = how high; no number was said: "" = he is on the way)','a mountain; somebody walks up its side step by step to the value, a ring counts it; at 100 the flag stands on the top',least=2.9,value=('100%',5),word=('Guusha',18),kind=('',12),group='tiro',snd=(('word','foley-wood-touch',.0,-7.),))
def buur(B,p):
    a,g=top_(B,p); C=B.T; v=pct(p.o['value'],100) if p.o['value'] else .46; t1=p.T('value',.75) if p.o['value'] and p.find(p.o['value']) else max(p.T('word',.7),p.t0+min(4.,.55*(p.end-p.t0))); M,d=flip_(B,g); fl=g.y1; H1=g.h*.68; w=min(g.w*1.0,H1*1.9); x0=g.cx-w/2; px,py=g.cx+w*.14,fl-H1; h=min(H1*.40,g.w*.24); Y=lambda x:float(np.interp(x,[x0,x0+w*.10,px-w*.05,px+w*.05,px+w*.20],[fl,fl-H1*.06,py+4,py+4,py+H1*.3])); xa,xb=x0+w*.05,x0+w*.05+(px+w*.0-x0-w*.05)*(.06+.94*v); T0=B.t0+.35; T1=max(T0+1.4,t1+.0); G1=Go(xa,xb,fl,h,T0,T1,floor=Y,on=False); L=who(B,me_(B,('nin','gabadh')[v_(B,2,8)])); r=min(g.h*.13,g.w*.13)
    def paint(S,t):
        cv=S.cv; k0=pop(t,B.t0+.0,1.,.25); cv.save(); cv.translate(g.cx,0); cv.scale(d,1); cv.translate(-g.cx,(1-k0)*H1); cv.drawPath(spl([(px-w*.06,fl,1),(px+w*.20,py+H1*.26),(px+w*.27,py+H1*.30),(px+w*.40,fl-H1*.10),(px+w*.44,fl,1)],True,.6),fill(cmix(C.b,WH,.30))); q=poly([(x0,fl),(x0+w*.10,fl-H1*.06),(px-w*.05,py+4),(px+w*.05,py+4),(px+w*.13,py+H1*.30),(px+w*.20,py+H1*.42),(px+w*.34,fl)],True); cv.drawPath(q,vgrad(py,fl,[C.bd,C.b])); cv.save(); cv.clipPath(q,True); cv.drawPath(poly([(px+w*.0,py-20),(px+w*.5,py-20),(px+w*.5,fl),(px+w*.04,fl),(px+w*.10,py+H1*.5),(px+w*.01,py+H1*.28)],True),fill('#00264A',.16)); cv.drawPath(poly([(px-w*.4,py-60),(px+w*.4,py-60),(px+w*.4,py+H1*.12),(px+w*.09,py+H1*.20),(px+w*.05,py+H1*.12),(px+w*.0,py+H1*.21),(px-w*.05,py+H1*.12),(px-w*.10,py+H1*.20),(px-w*.4,py+H1*.18)],True),fill(WH)); cv.restore(); [acacia(cv,X,fl+2,H1*z_,C.bn,t,i,k=pop(t,B.t0+.5+.1*i,.8)) for i,(X,z_) in enumerate(((px+w*.27,.26),(px+w*.35,.20)))]
        X=G1.x(t); u=clamp((X-xa)/max(1.,xb-xa)); n=30; pts=[(xa+(X-xa)*i/n,Y(xa+(X-xa)*i/n)) for i in range(n+1)]; X>xa+5 and cv.drawPath(poly(pts),stroke(C.sd,9)); win=P(t,T1+.35,.6,EASY) if v>.97 else 0.; fx=X+h*.24; gy=Y(X); ff=P(t,T1+.25,.6,POP) if v>.97 else 0.; G1.draw(cv,L,t,f=(win,fx-2,gy-h*.72,'grip',-20),n=(P(t,T1+.7,.6,EASY)*(v>.97),X-h*.14,gy-h*1.04,'open',10+10*sin(t*6)),shade=False,smile=.6+.4*win); ff>.01 and (cv.drawLine(fx,gy+3,fx,gy-h*1.32*ff,stroke(C.bn,7)),cv.drawPath(poly([(fx,gy-h*1.32*ff),(fx+h*.52,gy-h*1.17*ff+bob(t,1,4,5)),(fx,gy-h*1.0*ff)],True),fill(CO))); cv.restore()
        k=pop(t,B.t0+.45,.9) if p.o['value'] else 0; X,Y1=M(g.x+r*1.25),g.y+r*1.35; pv=clamp(u)*v; disc(cv,X,Y1,r,WH,k,None,t); k>.3 and (cv.drawArc(skia.Rect.MakeLTRB(X-r*.80,Y1-r*.80,X+r*.80,Y1+r*.80),-90,359.9,False,stroke(cmix(C.b,WH,.7),r*.18)),cv.drawArc(skia.Rect.MakeLTRB(X-r*.80,Y1-r*.80,X+r*.80,Y1+r*.80),-90,359.9*pv+.1,False,stroke(CO,r*.18)),put_(cv,count_(p.o['value'],clamp(u)),BG,fit(p.o['value'],BG,r*.55,r*1.2),X,Y1+r*.18,C.bn)); a and ttl(B,cv,p.o['word'],a,t,p.T('word',.2),150)
    return paint
# ================================================================ choices, numbers, things
@pic('a choice, two ways, doubt, what should I do, right or left','somebody between two circles with the two words, lifts both hands and weighs them; then the one that counts grows, the other becomes small',least=2.7,a=('Raaxo',14),b=('Hadaf',14),icons=([],(18,0,2)),kind=('',12),group='kala',snd=(('a','foley-wood-touch',.0,-9.),('b','foley-wood-touch',.0,-8.)))
def laba(B,p):
    A=B.A; g=Area(A.x,A.y,A.w,min(A.h*.98,A.w*.98)); g=Area(g.x,A.y+(A.h*.98-g.h)/2,g.w,g.h); ta,tb=p.T('a',.2),p.T('b',.6); C=B.T; h=min(g.h*.60,g.w*.50); fl=g.y1-10; R=min(g.w*.20,g.h*.27); L=who(B,me_(B,any_(B))); xa,xb=g.x+R*1.12,g.x1-R*1.12; cy=g.y+R*1.25; I=list(p.o['icons'])+['','']; x=g.cx
    def paint(S,t):
        cv=S.cv; ch=P(t,tb+.35,.7,EASY); we=P(t,B.t0+.5,.6,EASY)*(1-ch); sw=sin(t*2.2)*we; ka,kb=pop(t,ta-.25,.95),pop(t,tb-.25,.95); ra,rb=R*(1-.30*ch),R*(1+.14*ch); ya,yb=cy+g.h*.035*sw+g.h*.05*ch,cy-g.h*.035*sw-g.h*.01*ch; ca=cmix(C.sd,cmix(C.b,WH,.7),ch)
        for (X,Y,r,c,k,w,ic,fg,t0) in ((xa,ya,ra,ca,ka,p.o['a'],I[0],C.bn,ta),(xb,yb,rb,CO if v_(B,2) else C.bd,kb,p.o['b'],I[1],WH,tb)):
            disc(cv,X,Y,r,c,k,None,t,[(200 if X<x else -60,60,t0+.3)],C.bn)
            if k>.4: ic and ico(cv,ic,X,Y-r*.26,r*.62,fg,2.2,P(t,t0+.1,.7,EASY)); put_(cv,w,BG,fit(w,BG,r*.46,r*1.62),X,Y+(r*.42 if ic else r*.15),fg)
        tick(cv,xb+rb*.70,yb-rb*.70,R*.20,P(t,tb+.7,.5,POP),C.bn if v_(B,2) else CO); th=P(t,B.t0+.6,.5,POP)*(1-P(t,tb+.25,.3)); hy=fl-h*.80; f_=(max(we,ch),x+h*mix(.30,.40,ch),mix(hy+h*.10-h*.06*sw,hy-h*.02,ch),'open' if ch<.5 else 'point',mix(-26,0,ch)); man(cv,L,x,fl,h,t,1,f=f_,n=(we,x-h*.31,hy+h*.10+h*.06*sw,'open',26),yaw=mix(.15+.5*sin(t*1.1)*we,.75,ch),smile=mix(.1,.95,ch),tilt=5*sw)
        th>.01 and (cv.save(),cv.translate(x,fl-h*1.17),cv.rotate(8*sin(t*3)),cv.scale(th,th),put_(cv,'?',BG,h*.26,0,h*.08,CO),cv.restore())
    return paint
@pic('social media, videos, phone, followers, likes, being seen','a phone as tall as a person whose pages run on; hearts and thumbs fly out, somebody swipes it with his hand',least=2.6,word=('Baraha bulshada',20),count=('12K',6),kind=('',12),group='shay',snd=lambda S,p,e,F:S.row('click-tap-soft',[p.t0+.9+i*.34 for i in range(6)],db=-12.))
def taleefan(B,p):
    a,g=top_(B,p); t1=p.T('count',.6); C=B.T; M,d=flip_(B,g); h=H_(g,.76,.54); fl=g.y1-8; ph=min(g.h*.98,g.w*.92); pw=ph*.50; x=g.x+h*.27; px0=min(g.x1-pw-g.w*.10,x+h*.40) if g.w<1100 else g.cx-pw*.2; px=min(M(px0),M(px0+pw)); py=fl-ph; L=who(B,me_(B,('gabadh','nin','wiil')[v_(B,3)])); R=min(g.h*.46,g.w*.34)
    def paint(S,t):
        cv=S.cv; k0=pop(t,B.t0+.1,1.,.3); disc(cv,px+pw/2,py+ph*.48,R,cmix(C.sd,WH,.35),pop(t,B.t0+.02,1.),None,t,[(-60,70,B.t0+.7),(-50,44,B.t0+.9)],C.bn,0); cv.save(); cv.translate(0,(1-k0)*ph); q=RR(px,py,pw,ph,pw*.13); sof(cv,q,16,22,.20); cv.drawPath(q,fill(DK)); m=pw*.045; sc=RR(px+m,py+m,pw-2*m,ph-2*m,pw*.09); cv.drawPath(sc,fill(WH)); cv.save(); cv.clipPath(sc,True); hh=ph*.60; s_=(t-B.t0)*.62; f0=s_%1; s_=math.floor(s_)+smooth(clamp((f0-.55)/.45)); sw=ss((f0-.38)/.17)*ss((1.06-f0)/.2) if f0>.38 else ss((.06-f0)/.2)
        for j in range(-1,3):
            i=int(math.floor(s_))+j; y=py+m+(i-s_)*hh+ph*.02
            if i<0: continue
            q=RR(px+m*2,y,pw-4*m,hh*.72,pw*.05); c=(cmix(C.b,WH,.4),C.sd,C.bn)[i%3]; cv.drawPath(q,fill(c)); cv.save(); cv.clipPath(q,True); X,Y,r=px+pw/2,y+hh*.44,pw*.27
            if i%3==1: bars(B,cv,px+pw*.16,y+hh*.66,pw*.68,hh*.50,(.35,.6,.5,.95),t,0,(WH,C.bd,CO,C.bn))
            else: bust(cv,X,Y,r,on_(B,('gabadh','nin','oday')[i%3],i%6+3,c),1 if i%2 else -1,t,i,1.,.4+.4*sin(t*11+i),z=1.0,f=(1,X+(r*.62 if i%2 else -r*.62),Y+r*.34+r*.06*sin(t*3),'talk',0))
            cv.restore(); cv.drawCircle(px+pw*.16,y+hh*.83,pw*.055,fill(CO)); cv.drawRRect(rr(px+pw*.26,y+hh*.79,pw*.46,hh*.032,8),fill('#C9DDF0')); cv.drawRRect(rr(px+pw*.26,y+hh*.85,pw*.30,hh*.028,8),fill('#DDEAF6'))
        cv.restore(); cv.drawPath(RR(px+pw*.36,py+m*.35,pw*.28,m*.5,m*.25),fill(WH,.5)); cv.restore(); k=P(t,B.t0+.5,.6,EASY); X=M(x); man(cv,L,X,fl,h,t,d,f=(k,(px if d>0 else px+pw)+d*pw*.10,py+ph*mix(.50,.36,sw),'point',-6),n=(.8,X+d*h*.16,fl-h*.56,'relax',0),tilt=-4,smile=.9)
        for i in range(8):
            u=((t-B.t0-.7)*.42+i*.137)%1.; al=P(t,B.t0+.7,.4)*sin(math.pi*u); X=px+(pw if d>0 else 0)+d*pw*.10*sin(i*2.1)+bob(t,i,14,1.4); Y=py+ph*.60-u*ph*.58
            al>.02 and (heart(cv,X,Y,pw*.075,CO,al) if i%2 else (cv.drawCircle(X,Y,pw*.07,fill(C.b,al)),ico(cv,'thumb-up',X,Y,pw*.09,WH,2.4,1.,a=al)))
        z=min(pw*.17,64); p.o['count'] and pill(B,cv,clamp(px+(pw if d>0 else 0)-d*pw*.02,g.x+z*2.2,g.x1-z*2.2),py+ph*.90,count_(p.o['count'],P(t,t1-.2,1.,EASY)),z,pop(t,t1-.2,.7),CO,WH,'heart',g.w*.5); a and ttl(B,cv,p.o['word'],a,t,p.T('word',.15))
    return paint
@pic('success, winning, joy, a prize, congratulations, the result of work','three columns become a winner\'s stand; the one in the middle lifts a cup with both hands, the others clap, paper falls',least=2.5,word=('Hambalyo',18),group='eray',snd=(('word','shimmer-short-soft',.0,-9.),))
def guul(B,p):
    a,g=top_(B,p); t1=p.T('word',.35); C=B.T; h=min(g.h*.60,g.w*.44); fl=g.y1; cx=g.cx; K_=np.random.RandomState(5+v_(B,99)).rand(46,5); w=min(g.w/3.05,h*.74); hs=(g.h*.15,g.h*.25,g.h*.10); L=[who(B,k,i) for i,k in enumerate((('hooyo','nin','wiil'),('nin','gabadh','gabadh_yar'),('oday','nin','gabadh'))[v_(B,3)])]; kd=[.70 if l.get('kid') else .94 for l in L]; R=min(g.h*.46,g.w*.38)
    def paint(S,t):
        cv=S.cv; disc(cv,cx,fl-g.h*.50,R,cmix(C.sd,WH,.30),pop(t,B.t0+.02,1.),None,t,(),C.sd,0); u=P(t,t1-.15,.7,POP); cv.save(); cv.clipPath(circ(cx,fl-g.h*.50,R),True); [cv.drawPath(poly([(cx,fl-g.h*.50),(cx+cos(q)*R,fl-g.h*.50+sin(q)*R),(cx+cos(q+.15)*R,fl-g.h*.50+sin(q+.15)*R)],True),fill(WH,.45*min(1,u))) for q in (math.radians(i*30+t*8) for i in range(12))]; cv.restore(); ys=[]
        for i,(o,c) in enumerate(((-1,C.b),(0,C.bn),(1,cmix(C.b,WH,.35)))): k=pop(t,B.t0+.10+.12*i,.9,.4); y=fl-hs[i]*k; ys.append(y); k>.02 and (cv.drawPath(RR(cx+o*w-w/2+4,y,w-8,fl-y,16),fill(c)),put_(cv,'213'[i],BG,min(hs[i]*.62,w*.4),cx+o*w,y+hs[i]*.72 if hs[i]>g.h*.12 else y+hs[i]*.80,WH,'c',P(t,B.t0+.6+.1*i,.4)))
        cl=abs(sin(t*8.5)); on=P(t,t1-.1,.4)
        for i,o in ((0,-1),(2,1)): hh=h*kd[i]; X=cx+o*w; k=pop(t,B.t0+.35+.1*i,.9,.5); d=-o; gap=hh*(.02+.055*cl); y=ys[i]; k>.03 and man(cv,L[i],X,y+2,hh*k,t,d,f=(on,X+d*(hh*.19+gap),y-hh*.66,'flat',-50),n=(on,X+d*(hh*.19-gap*.4),y-hh*.64,'flat',-40),smile=1.,tilt=-5,ph=i)
        k=pop(t,B.t0+.42,.9,.5); y=ys[1]; X=cx; cy_=y-h*mix(.66,1.16,u); hz=h*.075; k>.03 and man(cv,L[1],X,y+2,h*k,t,1,f=(1,X+hz+h*.015,cy_+h*.06,'grip',-30),n=(1,X-hz+h*.0,cy_+h*.06,'grip',-20),smile=1.,yaw=.25,tilt=-3*u,say=sp(B,t,t1,t1+1.2))
        s=h*.00165; cv.save(); cv.translate(X,cy_+h*.12); cv.rotate(3*sin(t*2.4)); cv.scale(s*k,s*k); go='#FFC83D'; [cv.drawArc(skia.Rect.MakeLTRB(o*46-24,-104,o*46+24,-52),0,360,False,stroke(go,11)) for o in (-1,1)]; q=skia.Path(); q.moveTo(-50,-122); q.lineTo(50,-122); q.cubicTo(48,-62,30,-44,10,-38); q.lineTo(10,-18); q.lineTo(30,-6); q.lineTo(-30,-6); q.lineTo(-10,-18); q.lineTo(-10,-38); q.cubicTo(-30,-44,-48,-62,-50,-122); q.close(); cv.drawPath(q,fill(go)); cv.save(); cv.clipPath(q,True); cv.drawRect(skia.Rect.MakeXYWH(-50,-124,28,120),fill(WH,.30)); cv.restore(); cv.restore()
        for i,(x,y,v,c,o) in enumerate(K_): e=t-t1-.05-o*.5; Y=g.y-40+e*(190+150*v); e>0 and (cv.save(),cv.translate(g.x+x*g.w+22*sin(t*2+i),Y),cv.rotate(t*160*(v-.5)+i*40),cv.drawRect(skia.Rect.MakeXYWH(-7,-10,14,20*abs(cos(t*4+i))+3),fill((CO,C.b,C.sd,C.bn)[i%4],clamp((g.y1-Y)/120)*clamp(e*4))),cv.restore())
        a and ttl(B,cv,p.o['word'],a,t,t1,160)
    return paint
@pic('a share, percent, half, most people, how much of the whole','a large ring fills to the value while the number runs; somebody turns it with his hand, small columns and dots answer',least=2.6,value=('70%',6),word=('',22),kind=('',12),group='tiro',snd=(('value','click-latch-firm',.0,-8.),))
def qayb(B,p):
    a,g=top_(B,p); t1=p.T('value',.4); v=pct(p.o['value'],70); C=B.T; M,d=flip_(B,g); h=H_(g,.78,.46); fl=g.y1-10; x=g.x+h*.28; R=min(g.h*.44,(g.w-h*.62)*.50); cx=M(min(g.x1-R*1.04,x+h*.36+R)); cy=g.y+g.h*.46; L=who(B,me_(B,any_(B)))
    def paint(S,t):
        cv=S.cv; k=pop(t,B.t0+.05,1.); u=P(t,t1-.25,1.2,EASY); ringseg_=lambda r0,r1,a0,a1,c:ringseg(cv,cx,cy,r0,r1,a0,a1,c); sof(cv,circ(cx,cy,R*k),16,16,.13); cv.drawPath(circ(cx,cy,R*k),fill(cmix(C.b,WH,.72))); a0=-90 if d>0 else -90; e=360*v*u; ringseg_(R*.60*k,R*k,a0,a0+e,C.bd); ringseg_(R*.60*k,R*k,a0,a0+e*.42,CO); cv.drawPath(circ(cx,cy,R*.60*k),fill(WH)); q=math.radians(a0+e); hx,hy=cx+R*.80*cos(q),cy+R*.80*sin(q); k>.6 and (cv.drawCircle(hx,hy,R*.13,fill(WH)),cv.drawCircle(hx,hy,R*.085,fill(C.sd)))
        k>.5 and put_(cv,count_(p.o['value'],u),BG,fit(p.o['value'],BG,R*.44,R*1.0),cx,cy+R*.15,C.bn,'c',P(t,t1-.3,.4)); [cv.drawArc(skia.Rect.MakeLTRB(cx-r,cy-r,cx+r,cy+r),b+8*sin(t+i),50*P(t,B.t0+.8+.1*i,.7),False,stroke(c,6)) for i,(r,b,c) in enumerate(((R*1.09,-40,C.sd),(R*1.09,120,CO)))]
        gx,gy=cx-d*R*.99,cy+R*.10+R*.10*sin(t*1.6); g_=P(t,B.t0+.5,.6,EASY); X=M(x); man(cv,L,X,fl,h,t,d,f=(g_,gx,gy,'flat',-24),n=(.8*P(t,t1+.4,.6,EASY),X+d*h*.16,fl-h*.62,'open',-8),tilt=-5,say=sp(B,t,t1,t1+1.3)); a and ttl(B,cv,p.o['word'],a,t,p.T('word',.1))
    return paint
@pic('a number that counts: days, years, people, money; time that is left, a deadline','a wall calendar whose fields fill one after another while the large number runs up beside it; somebody puts the last field in',least=2.7,value=('40',8),label=('maalmood',16),word=('',22),kind=('',12),group='tiro',snd=(('value','click-latch-firm',.0,-8.),))
def tirada(B,p):
    a,g=top_(B,p); t1=p.T('value',.5); C=B.T; M,d=flip_(B,g); h=H_(g,.74,.44); fl=g.y1-10; x=g.x+h*.27; cw=g.w-h*.60; cx=M(g.x+h*.60+cw/2); ch=min(g.h*.93,cw*1.05); cy=g.y+ch/2+(g.h-ch)*.25; L=who(B,me_(B,any_(B))); m=re.search(r'\d+',p.o['value']); nn=int(m.group(0)) if m else 40; cols=7 if nn<=31 else 10; rows=max(3,math.ceil(nn/cols)) if nn<=60 else 5; tot=rows*cols; full=max(1,nn) if nn<=60 else tot-6
    def paint(S,t):
        cv=S.cv; k=pop(t,B.t0+.05,1.,.4); u=P(t,B.t0+.45,max(.9,t1-B.t0-.2),EASY); card(cv,cx,cy,cw,ch,k,WH,34)
        if k<.7: return
        cv.save(); q=RR(cx-cw/2,cy-ch/2,cw,ch,34); cv.clipPath(q,True); cv.drawRect(skia.Rect.MakeXYWH(cx-cw/2,cy-ch/2,cw,ch*.12),fill(CO)); cv.restore(); [cv.drawPath(RR(cx+o*cw*.28-7,cy-ch/2-18,14,40,7),fill(C.bn)) for o in(-1,1)]; z=fit(p.o['value'],BG,ch*.30,cw*.80); put_(cv,count_(p.o['value'],u),BG,z,cx,cy-ch*.12+z*.05,C.bn,'c'); p.o['label'] and put_(cv,p.o['label'],BS,fit(p.o['label'],BS,ch*.085,cw*.8),cx,cy+ch*.00,CO,'c',P(t,t1+.1,.4)); s=min(cw*.90/cols,ch*.40/rows); x0=cx-s*cols/2; y0=cy+ch*.055; lx=ly=None
        for i in range(tot):
            r_,c_=divmod(i,cols); c_=c_ if d>0 else cols-1-c_; X,Y=x0+s*(c_+.5),y0+s*(r_+.5); on=clamp(u*full*1.03-i); cv.drawPath(RR(X-s*.40,Y-s*.40,s*.80,s*.80,s*.20),fill(cmix(C.b,WH,.82))); on>0 and i<full and cv.drawPath(RR(X-s*.40*on,Y-s*.40*on,s*.80*on,s*.80*on,s*.20),fill((C.bd,C.b,C.sd)[(r_+c_)%3] if i<full-1 else CO)); 
            if on>0 and i<full: lx,ly=X,Y
        g_=P(t,B.t0+.6,.6,EASY); X=M(x); hx=cx-d*cw*.47; man(cv,L,X,fl,h,t,d,f=(g_,hx,mix(cy+ch*.10,(ly or cy),.6),'point',-8),n=(.7*P(t,t1,.5,EASY),X+d*h*.17,fl-h*.60,'open',-10),say=sp(B,t,t1-.3,t1+1.),tilt=-4); a and ttl(B,cv,p.o['word'],a,t,p.T('word',.1))
    return paint
@pic('falling back, loss, failure, less and less, a setback, it breaks down','a chart whose line suddenly falls and breaks through the floor; somebody takes his head in his hands, then looks up',least=2.6,word=('Dib u [dhac]',20),value=('',8),kind=('',12),group='tiro',snd=(('word','foley-wood-touch',.0,-7.),))
def hoos(B,p):
    a,g=top_(B,p); t1=p.T('word',.45); C=B.T; M,d=flip_(B,g); h=H_(g,.74,.46); fl=g.y1-10; x=g.x+h*.28; cw=g.w-h*.62; cx=M(g.x+h*.62+cw/2); ch=min(g.h*.86,cw*.92); cy=g.y+ch/2+(g.h-ch)*.2; L=who(B,me_(B,('nin','gabadh')[v_(B,2,8)])); X_=lambda u:cx+(u-.5)*cw*.86; Y_=lambda v:cy+ch*(.40-.80*v); pt=[(X_(0),Y_(.45)),(X_(.16),Y_(.62)),(X_(.30),Y_(.56)),(X_(.46),Y_(.86)),(X_(.60),Y_(.60)),(X_(.70),Y_(.66)),(X_(.92),Y_(.08))]; q0=poly(pt)
    def paint(S,t):
        cv=S.cv; k=pop(t,B.t0+.05,1.,.4); sk=6*sin(t*40)*math.exp(-max(0,t-t1-.55)*6)*(t>t1+.5); cv.save(); cv.translate(0,sk); card(cv,cx,cy,cw,ch,k,WH,32)
        if k>.6:
            [cv.drawLine(cx-cw*.43,Y_(v),cx+cw*.43,Y_(v),stroke(cmix(C.b,WH,.75),3)) for v in (0,.25,.5,.75,1.)]; u=mix(P(t,B.t0+.4,max(.6,t1-B.t0-.5),EASY)*.53,1.,P(t,t1-.05,.65,bez(.55,.0,.9,.6))); n=7
            for i in range(n): v=(.30,.42,.38,.62,.46,.30,.12)[i]; hh=ch*.80*v*pop(t,B.t0+.35+.08*i,.9,.4)*(1-.35*P(t,t1+.1,.6)*(i>3)); X=X_(.05+.145*i); cv.drawPath(RR(X-cw*.040,Y_(0)-hh,cw*.08,hh,8),fill(cmix(C.b,WH,.45) if i<4 else cmix(CO,WH,.55)))
            m=skia.PathMeasure(q0,False); LL=m.getLength(); a1=min(u,.53); cv.drawPath(cut_(q0,0,a1),stroke(C.bd,11)); u>.53 and cv.drawPath(cut_(q0,.53,u),stroke(CO,13)); r=m.getPosTan(LL*u); pp,tt=(r if isinstance(r,tuple) else (r,skia.Point(1,0))); cv.save(); cv.translate(pp.x(),pp.y()); cv.rotate(math.degrees(math.atan2(tt.y(),tt.x()))); cv.drawPath(spl([(26,0,1),(-16,-24,1),(-6,0,1),(-16,24,1)],True,.1),fill(CO if u>.53 else C.bd)); cv.restore(); hit=P(t,t1+.58,.5); 0<hit<1 and [cv.drawCircle(pp.x()+cos(i*1.05-3.0)*70*hit,pp.y()+sin(i*1.05-3.0)*70*hit,9*(1-hit)+.01,fill((CO,C.sd)[i%2])) for i in range(6)]
        cv.restore(); X=M(x); w=P(t,t1+.15,.55,EASY); lo=P(t,t1+2.1,.7,EASY); w2=w*(1-lo); hy=fl-h*.93; man(cv,L,X,fl,h,t,d,f=(max(w2,.7*(1-w)),mix(X+d*h*.22,X+d*h*.10,w2),mix(fl-h*.66,fl-h*.80,w2),'flat' if w2>.4 else 'talk',mix(-10,8,w2)),n=(w2*.8,X+d*h*.10,fl-h*.60,'relax',0),nod=9*w2,smile=mix(.6,-.6,w)*(1-lo)+.3*lo,tilt=-6*(1-w),say=sp(B,t,B.t0+.3,t1)); p.o['value'] and pill(B,cv,clamp(X_(.80),g.x+90,g.x1-90),cy-ch*.36,p.o['value'],min(46,ch*.09),pop(t,t1+.4,.7),CO); a and ttl(B,cv,p.o['word'],a,t,t1,150)
    return paint
@pic('a network, contacts, everything that belongs to one thing, what one person holds together','somebody in the middle circle, lines run out to signs around him, one after another lights up; dots travel on the lines',least=2.7,items=(['Fikrad','Lacag','Dad','Waqti'],(12,2,5)),icons=([],(18,0,5)),kind=('nin',12),word=('',22),group='liis',snd=(('items','click-tap-soft',.0,-9.),))
def xiriir(B,p):
    a,g=top_(B,p); T_=p.Ts('items',.08,.80); n=len(T_); C=B.T; R=min(g.h*.26,g.w*.21); x,cy=g.cx,g.y+g.h*.50; bg_=(C.sd,cmix(C.b,WH,.3))[v_(B,2,4)]; L=on_(B,p.o['kind'],0,bg_); r=min(R*.44,g.h*.11); I=list(p.o['icons'])+['']*5; an={2:(180,0),3:(200,-20,90),4:(212,-32,148,32),5:(205,-90,-25,150,30)}[n]; rx,ry=g.w/2-r*1.5,g.h/2-r*1.6; z=min(r*.52,34); P_=[(x+rx*cos(math.radians(q)),cy+ry*sin(math.radians(q))*(1.1 if n!=3 else .98)) for q in an]; d=1 if v_(B,2) else -1
    def paint(S,t):
        cv=S.cv; on=0
        for i in range(n): on=i if t>T_[i]-.3 else on
        for i,(X,Y) in enumerate(P_): mx=(x+X)/2; link(cv,wire((x,cy),(mx,cy),(mx,Y),(X,Y)),t,P(t,T_[i]-.55,.6),C.bn,(CO,C.sd),6,2,.5,9)
        si=[1 if X>x+9 else -1 if X<x-9 else d for X,_ in P_]; m=mix(si[max(0,on-1)],si[on],P(t,T_[on]-.5,.55,EASY)); go=P(t,T_[0]-.4,.5,EASY); uy=lambda i:-86 if P_[i][1]<cy else -81; v=mix(uy(max(0,on-1)),uy(on),P(t,T_[on]-.5,.55,EASY)); q=.76      # he turns his head and shows with the hand of that side
        f=lambda cv:bust(cv,x,cy,R,L,1,t,.5,pop(t,B.t0+.3,1.,.4),sp(B,t,T_[0],p.b),z=q,yaw=.62*m,f=(mix(.8,1.,max(0,m)*go),*at_(x,cy,R,q,1,mix(5,18.5,max(0,m)*go),mix(-76,v,max(0,m)*go)),'open',mix(0,2 if v<-83 else 34,max(0,m))),n=(mix(.8,1.,max(0,-m)*go),*at_(x,cy,R,q,1,-mix(4,18.5,max(0,-m)*go),mix(-76,v,max(0,-m)*go)),'open',-mix(0,2 if v<-83 else 34,max(0,-m)),-1)); disc(cv,x,cy,R,bg_,pop(t,B.t0+.05,1.),f,t,[(150,50,B.t0+.7),(-30,50,B.t0+.9)])
        for i,(X,Y) in enumerate(P_):
            Y+=5*sin(t*1.2+i); k=pop(t,T_[i]-.12,.85); c=(CO,C.bn,C.bd,C.b,CO)[i]; disc(cv,X,Y,r,c,k); k>.4 and (ico(cv,I[i],X,Y,r*1.05,WH,2.2,P(t,T_[i],.7,EASY)) if I[i] else put_(cv,p.o['items'][i][:1].upper(),BG,r*1.1,X,Y+r*.39,WH)); pill(B,cv,clamp(X,g.x+tw(p.o['items'][i],BS,z)/2+z,g.x1-tw(p.o['items'][i],BS,z)/2-z),Y+r*1.42,p.o['items'][i],z,pop(t,T_[i]+.1,.7),WH,C.bn)
        a and ttl(B,cv,p.o['word'],a,t,p.T('word',.05))
    return paint
@pic('he says something himself that counts: his promise, his advice, his opinion (only with the speaker)','he is large in the picture, the page moves behind him; the words above him',least=2.6,word=('waa [masuuliyad]',28),group='isaga',him=True,lay=('weyn',),layw=('weyn',),snd=(('word','foley-wood-touch',.0,-11.),))
def isaga(B,p):
    t1=p.T('word',.3); return lambda S,t:title(B,S.cv,p.o['word'],B.A,t,t1,190,'c' if B.tall else 'l','m',col=B.T.bn,acc=CO,how='up')
SK.more='"kind" and "who": '+', '.join(PEOPLE)+' (gabadh a woman, hooyo a mother, ayeeyo an old woman, nin a man, oday an old man, wiil a boy, gabadh_yar a girl). In dabaqad "who" is dumar or rag'
