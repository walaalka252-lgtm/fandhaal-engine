"""Flat Vector Story: drawn people of our own live what is said: a mother at her calendar, two under an acacia, a trader, a teacher, a farmer, a family, a climber. Blue and sand, flat colours, soft waves."""
from studio.side import *
from studio.skill import Skill
BG,BS='bricolage-grotesque-800','bricolage-grotesque-700-normal'
SKIN='#8A5636'; SKIN2='#6E4229'
def wash(d):
    """waves of colour run over the page"""
    def f(A,B,k):
        H,W=A.shape[:2]; o=np.ascontiguousarray(np.dstack([A,np.full((H,W),255,np.uint8)])); sf,cv=on(o); x=np.linspace(-20,W+20,60); cs=['#FFC869','#FFFFFF','#2F9BDF',None]; im=skia.Image.fromarray(np.ascontiguousarray(np.dstack([B,np.full((H,W),255,np.uint8)])),colorType=skia.kBGRA_8888_ColorType)
        for i,c in enumerate(cs):
            e=EASY(clamp((k-.07*i)/.76)); y0=H*1.12-(H*1.30)*e; y=y0+H*.045*np.sin(x/W*6.3*(1.1 if H<W else .8)+i*.8+k*4)*d; q=poly([(float(a),float(b)) for a,b in zip(x,y)]+[(W+30,H+400),(-30,H+400)],True)
            if c: cv.drawPath(q,fill(c))
            else: cv.save(); cv.clipPath(q,True); cv.drawImage(im,0,0); cv.restore()
        sf.flushAndSubmit(); return o[...,:3].copy()
    return f
def turn0(F,i): return (wash(1 if i%2 else -1),1.05) if i%3!=2 else (soft(20),.95)
WHERE=dict(qorshe='qol',miis='qol',habeen='night',fasal='qol',wadahadal='dhul',safar='dhul',dabaqad='blue',suuq='dhul',qoys='dhul',beer='dhul',caawi='sand',badda='xeeb',buur='blue',laba='dhul',taleefan='pale',guul='blue',isaga='blue')
def ground(B,S,t):
    C=B.T; W,H=B.W,B.H; cv=S.cv; A=B.A; k=WHERE.get(B.p.n,'blue'); d=t-B.p.t0; fl=A.y+A.h*.90 if B.p.n!='isaga' else H*.93; b,bd,bn,sd,cr=C.b,C.bd,C.bn,C.sd,C.cr; x=np.linspace(-30,W+30,70); wv=lambda y,am,f,ph:y+am*np.sin(x/W*6.28*f+ph)+am*.4*np.sin(x/W*6.28*f*2.3+ph*1.7); area=lambda y:poly([(float(a),float(q)) for a,q in zip(x,y)]+[(W+40,H+60),(-40,H+60)],True)
    if k in('qol','night'):
        n=k=='night'; wall=cr if not n else '#0C3D73'; cv.drawRect(skia.Rect.MakeXYWH(-5,fl-A.h*.055,W+10,H),fill(cmix(sd,'#FFFFFF',.28) if not n else '#0A3060')); cv.drawRect(skia.Rect.MakeXYWH(-5,fl-A.h*.055,W+10,9),fill(cmix(sd,'#C98A34',.35) if not n else '#1A5596')); leaf_(cv,W*1.0,H*1.01,W*.24 if B.tall else W*.13,-38+3*math.sin(t*.9),bn); leaf_(cv,W*.0,H*1.01,W*.20 if B.tall else W*.11,30+3*math.sin(t*.8+1),bd); return page(B,[wall]*4,key='q'+k)
    if k=='pale': cv.drawPath(area(wv(H*.93,H*.02,1.1,d*.35)),fill(cmix(b,'#FFFFFF',.62))); cv.drawPath(area(wv(H*.965,H*.018,1.3,d*.45+1)),fill(cmix(b,'#FFFFFF',.35))); return page(B,['#F4F9FF','#EAF4FD','#E2F0FC','#D6E9FA'],key='pl')
    g=[(0.,cmix(sd,'#FFFFFF',.10)),(.30,cmix(sd,'#FFFFFF',.35)),(.62,b),(1.,bd)] if k in('dhul','xeeb') else [(0.,cmix(b,'#FFFFFF',.34)),(.40,b),(1.,bd)] if k=='blue' else [(0.,'#FFFFFF'),(.5,cr),(1.,cmix(sd,'#FFFFFF',.3))]
    bg=skyg(B,g,fl); 
    if k=='dhul': sun(cv,W*.76+0*d,fl-A.h*.44,min(A.w*.085,A.h*.10),sd); [cv.drawPath(area(wv(fl-A.h*y,A.h*am,f,ph+d*v)),fill(c)) for y,am,f,ph,v,c in ((.20,.045,1.0,.6,.05,cmix(b,'#FFFFFF',.45)),(.12,.035,1.4,2.,.08,cmix(b,'#FFFFFF',.12)))]; cv.drawPath(area(wv(fl-A.h*.030,A.h*.012,.8,1.)),fill(cmix(b,bd,.55))); cv.drawPath(area(wv(fl+A.h*.10,A.h*.02,1.,d*.25)),fill(bd)); 
    if k=='xeeb': sun(cv,W*.72,fl-A.h*.40,min(A.w*.10,A.h*.12),sd)
    if k=='blue': [cv.drawPath(poly([(float(a),float(q)) for a,q in zip(x,wv(fl+A.h*(.02+.04*i),A.h*.045,1.0+.1*i,d*.5+i*.7))]),stroke(c,A.h*.016,1.)) for i,c in enumerate((sd,'#FFFFFF',cmix(b,'#FFFFFF',.35)))]
    if k=='sand': cv.drawPath(area(wv(fl,A.h*.012,.8,1.)),fill(cmix(sd,'#FFFFFF',.10))); cv.drawPath(area(wv(fl+A.h*.12,A.h*.02,1.1,d*.3)),fill(b))
    return bg
def skyg(B,g,fl):
    k=('sg',B.q)
    if k not in B._b: H,W=int(round(B.H*B.q)),int(round(B.W*B.q)); u=np.clip((fl*B.q-np.arange(H))/(fl*B.q+1),0,1); p=[q[0] for q in g]; c=np.array([bgr(q[1]) for q in g]); v=np.stack([np.interp(u,p,c[:,i]) for i in range(3)],-1).astype(np.float32); B._b[k]=np.repeat(v[:,None],W,1).copy()
    return B._b[k]
def sun(cv,x,y,r,sd): cv.drawCircle(x,y,r*1.65,fill(sd,.28)); cv.drawCircle(x,y,r*1.3,fill(sd,.35)); cv.drawCircle(x,y,r,fill(sd))
def leaf_(cv,x,y,L,deg,c): cv.save(); cv.translate(x,y); cv.rotate(deg); q=skia.Path(); q.moveTo(0,0); q.cubicTo(-L*.34,-L*.35,-L*.22,-L*.85,0,-L); q.cubicTo(L*.22,-L*.85,L*.34,-L*.35,0,0); q.close(); cv.drawPath(q,fill(c)); cv.drawLine(0,0,0,-L*.92,stroke(cmix(c,'#FFFFFF',.25),L*.018)); cv.restore()
def window(B,S,q,r_,k,t,front):
    cv=S.cv; a=min(1.,k*1.6)
    if not front:
        if r_[4]>4: b=skia.Path(); x,y,w,h,r=r_; b.addRRect(rr(x+16,y+18,w,h,r)); cv.drawPath(b,fill(B.T.sd,a))
        return
    r_[4]>4 and cv.drawPath(q,stroke('#FFFFFF',12,a))
SK=Skill('flat-vector','Flat Vector Story','2D',(BS,BS),'pill',accent='#FFC869',run=1,rs=1.,first=1.6,
  look='drawn flat in blue and sand: Somali women in jilbab, men with koofiyad, children and elders in rooms, under acacias, at the sea and in the market; soft waves of colour; large letters, one sand coloured word',
  good='stories, family, society, religion and character, health, school, work, everyday life',second=('#0E8A6B',),colours='the blue takes your first colour, the sand your second (if it is warm); skin and white stay',place=beside,into=LIVE,turn=over,turn0=turn0,ground=ground,window=window,test=beside_test,sub='pill',
  subs=lambda F:dict(bg=F.tint('#063B78',0,.95),fg='#FFFFFF',key=warm_(F,'#FFC869',1),r=.5,a=.97))
pic=pics(SK); test=beside_test
def tone(F): h=lambda c:F.tint(c,0,.95); s_=warm_(F,'#FFC869',1); return Tone(n='flat',bg=['#FFFFFF']*4,glow=s_,ink='#FFFFFF',acc=s_,body='#00508F',warm=s_,low='#00508F',b=h('#2F9BDF'),bd=h('#0067B8'),bn=h('#004A87'),sd=s_,cr=cmix(s_,'#FFFFFF',.52),f=(BG,BS),dark=False,caps=False)
def dk(B): return WHERE.get(B.p.n) in('qol','pale','sand')
def ttl(B,cv,x,A,t,t0,size=130,al='c',**k): 
    if dk(B): return title(B,cv,x,A,t,t0,size,al,'m',col=B.T.bd,acc=cmix('#E8890C',B.T.sd,.25),how='up',**k)
    return title(B,cv,x,A,t,t0,size,al,'m',col='#FFFFFF',acc=B.T.sd,how='up',**k)
def top_(B,p,key='word',s=.22,w=.34):
    """title above (or left), the scene in the rest; the ground line stays where the page has it"""
    A=B.A
    if not p.o.get(key): return None,Area(A.x,A.y,A.w,A.h*.90)
    if A.wide: a,g=A.cut(w,.03,True); a=Area(a.x,a.y,a.w,a.h*(.44 if WHERE.get(B.p.n) in('dhul','xeeb') else .9)); return a,Area(g.x,A.y,g.w,A.h*.90)
    return Area(A.x,A.y,A.w,A.h*(s-.02)),Area(A.x,A.y+A.h*s,A.w,A.h*(.90-s))
# ---------------------------------------------------------------- people
def qof(cv,x,y,h,kind='gabadh',t=0.,d=1,a=(18,14),b=None,walk=None,al=1.,c1=None,c2=None,C=None,lean=0.,sit=False,k=1.):
    """somebody: feet at x,y, h pixels high. d 1 looks right, -1 left. a = the near arm (degrees from hanging down forwards, bend), b = the other arm; walk = steps. kinds: gabadh hooyo ayeeyo (jilbab), nin oday (khamiis, koofiyad), wiil, gabadh_yar"""
    if al<=0 or k<=.01: return
    s=h/100.*k; fem=kind in('gabadh','hooyo','ayeeyo','gabadh_yar'); old=kind in('ayeeyo','oday'); kid=kind in('wiil','gabadh_yar'); T=C
    D=dict(gabadh=(T.b,T.sd),hooyo=(T.bd,T.cr),ayeeyo=(cmix(T.sd,'#B98A4A',.35),T.bd),gabadh_yar=(T.sd,'#FFFFFF'),nin=('#FFFFFF',T.bd),oday=(T.cr,T.bn),wiil=(T.sd,T.bd))[kind]; c1,c2=c1 or D[0],c2 or D[1]; sk=SKIN2 if kind in('oday','hooyo') else SKIN; w_=0. if walk is None else math.sin(walk*math.pi); up=0. if walk is None else -abs(math.cos(walk*math.pi))*1.6
    br=.5*math.sin(t*2.1+x*.01); cv.save(); cv.translate(x,y); not sit and cv.drawPath(oval_(0,1,h*.17*k,h*.022*k),fill('#00264A',.22*al)); cv.scale(s*d,s); al<1 and cv.saveLayerAlpha(None,int(255*al)); cv.rotate(lean); hs=1.24 if kid else 1.
    def arm(sh,ang,bend,cs,w=7.4,L=(17,15)):
        p,q=math.radians(ang),math.radians(ang+bend); e=(sh[0]+L[0]*math.sin(p),sh[1]+L[0]*math.cos(p)); m=(e[0]+L[1]*math.sin(q),e[1]+L[1]*math.cos(q)); cv.drawCircle(m[0]+2.0*math.sin(q),m[1]+2.0*math.cos(q),3.5,fill(sk)); cv.drawPath(poly([sh,e,m]),stroke(cs,w)); return m
    if fem:
        b and arm((-7,-66+up),b[0],b[1],cmix(c1,'#00264A',.18))
        if not sit: [cv.drawPath(oval_(fx*5+w_*5*fx,-1.2-max(0,w_*fx)*2,5.2,2.6),fill('#1D2A44')) for fx in (-1,1)]
        q=skia.Path(); q.moveTo(-11,-64+up); q.cubicTo(-15,-40,-19-w_*2,-14,-20-w_*3,-3.5); q.quadTo(0,-.5+abs(w_)*1.5,20+w_*3,-3.5); q.cubicTo(19+w_*2,-14,15,-40,11,-64+up); q.close(); cv.drawPath(q,fill(c1)); cv.save(); cv.clipPath(q,True); g=skia.Path(); g.moveTo(-24,0); g.lineTo(-7+w_*2,0); g.cubicTo(-7,-20,-6,-44,-4,-66); g.lineTo(-24,-66); g.close(); cv.drawPath(g,fill('#00264A',.10)); cv.drawPath(poly([(6+w_*3,-2),(4,-34)]),stroke('#00264A',.9,.14)); cv.restore()
        cv.save(); cv.translate(0,up+br*.3); 
        if hs!=1: cv.translate(0,-70); cv.scale(hs*.94,hs*.94); cv.translate(0,70)
        q=skia.Path(); q.moveTo(-18,-51); q.cubicTo(-20,-66,-14.5,-74,-13,-84); q.cubicTo(-12,-97,-5,-101.5,1,-101.5); q.cubicTo(8.5,-101.5,13.5,-95,13.5,-85); q.cubicTo(14,-74,19.5,-66,18.5,-51); q.cubicTo(11,-46.5,-9,-45.5,-18,-51); q.close(); cv.drawPath(q,fill(c2)); cv.save(); cv.clipPath(q,True); cv.drawPath(oval_(-17,-68,10,32),fill('#00264A',.08)); cv.restore(); cv.drawPath(oval_(3.6,-84.5,6.6,8.6),fill(sk)); f=skia.Path(); f.moveTo(-4.6,-88); f.cubicTo(-2,-95.5,9,-96,11,-88); f.cubicTo(7.5,-91.5,0,-91.8,-4.6,-88); f.close(); cv.drawPath(f,fill(c2)); cv.restore(); m=arm((10,-64+up),a[0],a[1],c1)
    else:
        b and arm((-9,-70+up),b[0],b[1],cmix(c1,'#00264A',.16)); tr=T.bn if kind!='wiil' else '#1D2A44'
        if kind=='oday': q=skia.Path(); q.moveTo(-10,-42); q.lineTo(-13-w_*2,-3); q.lineTo(13+w_*2,-3); q.lineTo(10,-42); q.close(); cv.drawPath(q,fill(c2)); [cv.drawLine(-12+6*i,-5,-9+4.5*i,-40,stroke(T.sd,1.,.6)) for i in range(5)]; [cv.drawPath(oval_(fx*5+1.5+w_*4*fx,-1.4,5,2.4),fill('#1D2A44')) for fx in (-1,1)]
        else:
            for fx in (-1,1):
                if sit: cv.drawPath(poly([(fx*3,-36),(17,-34),(18,-3)]),stroke(tr,8.5)); cv.drawPath(oval_(21,-1.8,5.5,2.6),fill('#1D2A44')); continue
                r=math.radians(24*w_*fx); hp=(fx*4.2*(1-abs(w_)*.6),-38); ft=(hp[0]+34*math.sin(r),-38+34*math.cos(r)); cv.drawLine(*hp,*ft,stroke(tr,8.2)); cv.drawPath(oval_(ft[0]+2.2,ft[1]+2.4,5.4,2.6),fill('#1D2A44'))
        q=skia.Path(); lo=-29 if kind!='wiil' else -36; q.moveTo(-7,-77+up); q.cubicTo(-13.5,-75,-13.5,-66,-13,-56); q.lineTo(-13.4,lo+2); q.quadTo(0,lo+(4),13.4,lo+2); q.lineTo(13,-56); q.cubicTo(13.5,-66,13.5,-75,7,-77+up); q.close(); cv.drawPath(q,fill(c1)); cv.save(); cv.clipPath(q,True); cv.drawRect(skia.Rect.MakeLTRB(-20,-80,-5.5,-20),fill('#00264A',.09)); cv.restore(); cv.drawLine(1.5,-75+up,1.5,-58,stroke('#00264A',.9,.25)); cv.save(); cv.translate(0,up+br*.3)
        if hs!=1: cv.translate(0,-76); cv.scale(hs,hs); cv.translate(0,76)
        cv.drawLine(0,-74,.6,-81,stroke(sk,6.4)); cv.drawPath(oval_(1.2,-88.5,7.2,8.8),fill(sk)); cv.drawPath(oval_(-5.6,-88,1.8,2.4),fill(cmix(sk,'#000000',.12)))
        if kind=='oday': f=skia.Path(); f.moveTo(-4.4,-86); f.cubicTo(-3,-76,6,-75.5,8.3,-86); f.cubicTo(5,-82.8,-1,-82.8,-4.4,-86); f.close(); cv.drawPath(f,fill('#F1ECE2'))
        if kind=='wiil': f=skia.Path(); f.addArc(skia.Rect.MakeLTRB(-6.4,-98.4,8.8,-80),180,180); f.close(); cv.drawPath(f,fill('#1C1512'))
        else: f=skia.Path(); f.moveTo(-6.6,-91); f.cubicTo(-6.6,-100,-4,-101.6,1.2,-101.6); f.cubicTo(6.6,-101.6,9,-100,9,-91); f.quadTo(1.2,-94,-6.6,-91); f.close(); cv.drawPath(f,fill('#FFFFFF' if c1!='#FFFFFF' or True else T.sd)); cv.drawPath(poly([(-6.4,-92.4),(1.2,-94.8),(8.8,-92.4)]),stroke(T.sd,1.4))
        cv.restore(); m=arm((8.5,-70+up),a[0],a[1],cmix(c1,'#00264A',.07) if c1=='#FFFFFF' else cmix(c1,'#00264A',.10))
    if old: cv.drawLine(m[0]+3,m[1]-6,m[0]+5,0,stroke('#5B3A22',2.2))
    al<1 and cv.restore(); cv.restore(); sg=1 if d>0 else -1; r=math.radians(lean*sg); X,Y=m[0]*s*sg,m[1]*s; return x+X*math.cos(r)-Y*math.sin(r),y+X*math.sin(r)+Y*math.cos(r)
def acacia(cv,x,y,h,t,C,k=1.,c=None):
    if k<=.01: return
    s=h/100.*k; sw=math.sin(t*.8+x)*1.2; cv.save(); cv.translate(x,y); cv.scale(s,s); tr='#4A3A30'; cv.drawPath(poly([(0,0),(0,-26),(-14,-62+0)]),stroke(tr,5)); cv.drawPath(poly([(0,-24),(6,-44),(20,-64)]),stroke(tr,4)); cv.drawPath(poly([(3,-36),(-2,-62)]),stroke(tr,3)); cv.translate(sw,0)
    for x_,y_,w,h_,c_ in ((14,-66,42,15,cmix(c or C.bn,'#000000',.10)),(-12,-70,46,17,c or C.bn),(10,-80,36,12,cmix(c or C.bn,C.b,.30))): q=skia.Path(); q.moveTo(x_-w,y_+h_*.3); q.cubicTo(x_-w*.8,y_-h_*.9,x_+w*.8,y_-h_*.9,x_+w,y_+h_*.3); q.quadTo(x_,y_+h_*.75,x_-w,y_+h_*.3); q.close(); cv.drawPath(q,fill(c_))
    cv.restore()
def bubble(B,cv,txt,x,y,z,k,tail=1,mw=420,bg='#FFFFFF',fg=None,up=False,A=None):
    """words in a bubble; x,y = the tip of its tail"""
    if k<=.01: return
    zz,L=wrap(txt,BS,mw,z*2.5,z,1.12,2); w=max(tw(' '.join(a for a,_ in l),BS,zz,-.012) for l in L)+z*1.5; h=zz*(len(L)*1.12)+z*.95; A=A or B.A; y=max(y,A.y+h+z*.55); cx=clamp(x+tail*w*.22,A.x+w/2,A.x1-w/2); cv.save(); cv.translate(x,y); cv.scale(k,k); cv.translate(-x,-y); q=rrp(cx-w/2,y-h-z*.55,w,h,z*.6); tl=poly([(x,y),(x+tail*z*.15,y-z*.75),(x+tail*z*.95,y-z*.75)],True); q=skia.Op(q,tl,skia.PathOp.kUnion_PathOp); soft_(cv,q,8,12,.14,'#00264A'); cv.drawPath(q,fill(bg)); [put_(cv,' '.join(a for a,_ in l),BS,zz,cx,y-h-z*.55+z*.47+zz*.82+i*zz*1.12,fg or B.T.bd,'c',1.,-.012) for i,l in enumerate(L)]; cv.restore()
def note(B,cv,txt,x,y,z,k,bg='#FFFFFF',fg=None,ic=None,rot=0.,mw=360,pin=True):
    if k<=.01: return
    zz=fit(txt,BS,z,mw-(z*1.6 if ic else 0)-z*1.1); w=tw(txt,BS,zz)+z*1.3+(z*1.5 if ic else 0); h=z*2.1; cv.save(); cv.translate(x,y); cv.rotate(rot); cv.scale(k,k); q=rrp(-w/2,-h/2,w,h,z*.32); soft_(cv,q,8,10,.14,'#00264A'); cv.drawPath(q,fill(bg)); ic and ico(cv,ic,-w/2+z*1.15,0,z*1.15,B.T.b if bg=='#FFFFFF' else '#FFFFFF',2.2); put_(cv,txt,BS,zz,-w/2+z*.65+(z*1.4 if ic else 0),zz*.34,fg or B.T.bd,'l'); pin and cv.drawCircle(0,-h/2,z*.20,fill(B.T.sd)); cv.restore(); return w
def windowp(cv,x,y,w,h,C,night=False,t=0.):
    cv.drawPath(rrp(x-12,y-12,w+24,h+24,10),fill('#FFFFFF')); r=skia.Rect.MakeXYWH(x,y,w,h); cv.drawRect(r,vgrad(y,y+h,[C.bd,C.b,cmix(C.sd,'#FFFFFF',.2)] if not night else ['#041B3A','#0B3768','#14508C'])); cv.save(); cv.clipRect(r)
    if night: cv.drawCircle(x+w*.70,y+h*.27,w*.10,fill('#FFF3D0')); cv.drawCircle(x+w*.735,y+h*.25,w*.085,fill('#0A2F5C')); [cv.drawCircle(x+w*a,y+h*b,2.6,fill('#FFFFFF',.5+.5*math.sin(t*2+i))) for i,(a,b) in enumerate(((.15,.2),(.3,.42),(.45,.15),(.85,.5),(.2,.65)))]
    else: [cv.drawPath(poly([(x+w*u,y+h*(.74+.10*i)+h*.03*math.sin(u*7+i*2)) for u in np.linspace(0,1,20)]+[(x+w,y+h),(x,y+h)],True),fill(c)) for i,c in enumerate((cmix(C.b,'#FFFFFF',.4),C.b))]
    cv.restore(); cv.drawLine(x+w/2,y,x+w/2,y+h,stroke('#FFFFFF',10)); cv.drawLine(x,y+h/2,x+w,y+h/2,stroke('#FFFFFF',10)); cv.drawLine(x-w*.16,y-26,x+w*1.16,y-26,stroke(C.bd if not night else C.b,12))
    for s_ in (-1,1): X=x+w/2+s_*w*.60; q=skia.Path(); q.moveTo(X-w*.09,y-26); q.cubicTo(X-w*.10,y+h*.4,X-w*.12,y+h*.8,X-w*.11,y+h*1.10); q.lineTo(X+w*.11,y+h*1.10); q.cubicTo(X+w*.10,y+h*.7,X+w*.05,y+h*.3,X+w*.09,y-26); q.close(); cv.drawPath(q,fill(C.b)); cv.drawLine(X,y-10,X,y+h*1.06,stroke(C.bd,3,.35))
def H_(g,m=.80): return min(g.h*m,g.w*.62)
# ================================================================ rooms
@pic('plans, what somebody wants to do, reminders, a list that hangs on the wall, a thought','a woman in her room points at the board; note after note is pinned to it, a thought rises above her',least=2.9,word=('',22),items=(['Qorshe','Hadafyo'],(14,1,4)),icons=(['clipboard-list','target','calendar','coin'],(18,0,4)),thought=('mountain',18),group='liis',snd=(('items','click-tap-soft',.0,-8.),))
def qorshe(B,p):
    a,g=top_(B,p); T_=p.Ts('items',.15,.82); n=len(T_); h=H_(g,.80); fl=g.y1; x=g.x+max(h*.24,g.w*.16); bw,bh=g.w*.58,min(g.h*.66,g.w*.56); bx,by=g.x1-bw,fl-g.h*.24-bh; z=min(bw*.085,bh/(n*3.1),46); I=p.o['icons']
    def paint(S,t):
        cv=S.cv; C=B.T; k0=P(t,B.t0+.02,.7,SWIFT); q=rrp(bx,by,bw,bh,16); cv.drawPath(rrp(bx-12,by-12,bw+24,bh+24,22),fill(cmix(C.sd,'#A86A1C',.45),k0)); cv.drawPath(q,fill(cmix(C.sd,'#FFFFFF',.12),k0)); on_=max([math.exp(-abs(t-u)*2.6) for u in T_]); m=qof(cv,x+(1-k0)*-200,fl,h,'gabadh',t,1,(62+34*on_+2*math.sin(t*1.7),8),None,None if k0>.98 else k0*5,C=C)
        for i,w in enumerate(p.o['items']): u=(i+.5)/n; note(B,cv,w,bx+bw*(.5+(.12 if i%2 else -.12)*(n>1)),by+bh*u,z,P(t,T_[i],.5,POP),ic=I[i] if i<len(I) else None,rot=(-3,2.5,-1.5,3)[i%4],mw=bw*.82)
        k=P(t,B.t0+.8,.7,POP)
        if p.o['thought'] and k>.01: r=h*.16; X,Y=x+h*.05,max(fl-h*1.0-r*1.35,g.y+r*.9); [cv.drawCircle(x+h*.02+0*i,fl-h*1.02-(fl-h*1.02-Y-r)*(.25+.35*i),r*(.10+.07*i)*k,fill('#FFFFFF')) for i in range(2)]; cv.save(); cv.translate(X,Y); cv.scale(k,k); q=one_(*[crc_(r*a_,r*b_,r*c_) for a_,b_,c_ in ((0,0,.8),(-.7,.15,.55),(.7,.12,.58),(-.35,-.42,.55),(.40,-.40,.55))]); soft_(cv,q,8,12,.12,'#00264A'); cv.drawPath(q,fill('#FFFFFF')); ico(cv,p.o['thought'],0,0,r*1.15,C.b,2.1,P(t,B.t0+1.1,.8,EASY)); cv.restore()
        a and ttl(B,cv,p.o['word'],a,t,p.T('word',.08),130,'c' if not A_w(B) else 'l')
    return paint
def A_w(B): return B.A.wide
def crc_(x,y,r): q=skia.Path(); q.addCircle(x,y,r); return q
def one_(*q):
    p=q[0]
    for a in q[1:]: p=skia.Op(p,a,skia.PathOp.kUnion_PathOp)
    return p
@pic('work, study, writing, computer, effort until late, a task that is done','somebody sits at a table with a laptop and works; papers pile up beside, a tick stands above',least=2.6,word=('Dadaal',18),kind=('nin',10),group='go',snd=lambda S,p,e,F:S.row('click-tap-soft',[p.t0+.8+i*.16 for i in range(10)],db=-15.))
def miis(B,p):
    a,g=top_(B,p); t1=p.T('word',.35); h=min(g.h*.94,g.w*.80); fl=g.y1; cx=g.cx; ty=fl-h*.36; w=h*1.05
    def paint(S,t):
        cv=S.cv; C=B.T; k0=P(t,B.t0+.02,.8,SWIFT); ww,wh=h*.42,h*.42; windowp(cv,cx-w*.62,fl-h*1.0,ww,wh,C,False,t); cv.save(); cv.translate(0,(1-k0)*80); bl=.5*math.sin(t*1.3); cv.drawPath(rrp(cx-h*.36,fl-h*.60,h*.09,h*.40,h*.03),fill(C.bn)); cv.drawPath(rrp(cx-h*.36,fl-h*.26,h*.40,h*.05,h*.02),fill(C.bn)); [cv.drawLine(cx+x_,fl-h*.23,cx+x_,fl,stroke(C.bn,h*.022)) for x_ in (-h*.33,h*.01)]; ty_=ty; qof(cv,cx-h*.16,fl+h*.10,h*.98,p.o['kind'] if p.o['kind'] in PEOPLE else 'nin',t,1,(56+3*math.sin(t*11),30+4*math.sin(t*13)),(48+3*math.sin(t*12+1),34),C=C,sit=True,lean=3+bl)
        cv.drawRect(skia.Rect.MakeXYWH(cx-h*.02,ty_,w*.62,h*.045),fill(cmix(C.sd,'#A86A1C',.40))); [cv.drawRect(skia.Rect.MakeXYWH(cx+x_,ty_+h*.045,h*.035,fl-ty_-h*.045),fill(cmix(C.sd,'#A86A1C',.55))) for x_ in (h*.03,w*.62-h*.07)]; cv.drawPath(poly([(cx+h*.10,ty_),(cx+h*.27,ty_),(cx+h*.36,ty_-h*.17),(cx+h*.345,ty_-h*.17),(cx+h*.26,ty_-h*.012),(cx+h*.10,ty_-h*.012)],True),fill('#FFFFFF')); haze(cv,cx+h*.22,ty_-h*.12,h*.20,'#FFFFFF',.35)
        n=6
        for i in range(n): k=fall_(t,B.t0+.5+i*.28,.45) if t>B.t0+.5+i*.28 else 0; k>0 and cv.drawPath(rrp(cx+w*.42+((i*7)%5-2)*3,ty_-h*.022*(i+1)-(1-k)*h*.5,h*.15,h*.018,3),fill('#FFFFFF' if i%2 else C.b))
        cv.restore(); k=P(t,t1+.3,.5,POP); r=h*.085; X,Y=cx+w*.44,fl-h*.80; k>.01 and (cv.drawCircle(X,Y,r*k,fill(C.b)),cv.drawPath(poly([(X-r*.42*k,Y),(X-r*.1*k,Y+r*.32*k),(X+r*.44*k,Y-r*.32*k)]),stroke('#FFFFFF',r*.2))); a and ttl(B,cv,p.o['word'],a,t,t1,150,'c' if not A_w(B) else 'l')
    return paint
PEOPLE=('nin','gabadh','hooyo','oday','ayeeyo','wiil','gabadh_yar')
@pic('teaching, a lesson, school, knowledge, an explanation, the word everybody should know','a teacher at the board writes the word; pupils look on and one after another lifts a hand',least=2.7,word=('AQOON',14),label=('',22),group='shay',snd=(('word','writing-pen-write',.0,-8.),))
def fasal(B,p):
    A=B.A; g=Area(A.x,A.y,A.w,A.h*.90); t1=p.T('word',.25); h=min(g.h*.64,g.w*.56); fl=g.y1; bw,bh=min(g.w*.74,g.h*1.1),min(g.h*.52,g.w*.50); bx,by=g.x1-bw,g.y+g.h*.02
    def paint(S,t):
        cv=S.cv; C=B.T; k0=P(t,B.t0+.02,.7,SWIFT); cv.drawPath(rrp(bx-14,by-14,bw+28,bh+28,18),fill(cmix(C.sd,'#A86A1C',.55),k0)); cv.drawPath(rrp(bx,by,bw,bh,8),fill(C.bn,k0)); z=fit(p.o['word'],BG,bh*.36,bw*.84); Y=by+bh*(.46 if p.o['label'] else .58); u=P(t,t1,.9,LIN); w=tw(p.o['word'],BG,z); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(bx,by,bx+bw/2-w/2+(w+20)*u,by+bh)); put_(cv,p.o['word'],BG,z,bx+bw/2,Y,'#FFFFFF'); cv.restore(); v=P(t,t1+.9,.4,EASY); v>0 and cv.drawPath(poly([(bx+bw/2-w/2+w*v*i/20,Y+z*.22+5*math.sin(i*.9)) for i in range(21)]),stroke(C.sd,z*.06)); p.o['label'] and put_(cv,p.o['label'],BS,fit(p.o['label'],BS,bh*.13,bw*.8),bx+bw/2,by+bh*.80,C.sd,'c',P(t,p.T('label',.65),.4))
        m=qof(cv,bx-h*.02+(1-k0)*-160,fl-g.h*.02,h,'hooyo',t,1,(118+(8*math.sin(t*9) if 0<u<1 else 3*math.sin(t*1.5)),6),C=C); m and cv.drawLine(m[0],m[1],m[0]+h*.05,m[1]-h*.04,stroke('#FFFFFF',h*.018)); K=[('wiil',1),('gabadh_yar',1),('wiil',1),('gabadh_yar',1)]; n=4 if g.w>700 else 3; hh=h*.62
        for i in range(n): x=bx+bw*(.26+.70*i/max(1,n-1))*1.0; k=P(t,B.t0+.25+.12*i,.6,POP); r=P(t,t1+.8+.35*i,.4,POP); qof(cv,x,fl+hh*.30,hh,K[i][0],t,-1,(14+150*r,4+6*math.sin(t*5+i)*r),C=C,k=max(.01,k),c1=(C.b if i%2 else '#FFFFFF') if K[i][0]=='wiil' else C.sd,c2=None if K[i][0]=='wiil' else ('#FFFFFF' if i%2 else C.b))
    return paint
@pic('worry, no sleep, loneliness, a hard night, thinking too much','a room at night: somebody sits under the window, thoughts circle over the head, the clock runs',least=2.7,word=('',20),items=(['deyn','shaqo','berri'],(12,2,4)),group='eray',snd=lambda S,p,e,F:S('time-clock',p.t0+.5,db=-13.,cut=max(.8,min(2.8,p.end-p.t0-.9))))
def habeen(B,p):
    a,g=top_(B,p); T_=p.Ts('items',.20,.80); n=len(T_); h=min(g.h*.78,g.w*.62); fl=g.y1; cx=g.cx
    def paint(S,t):
        cv=S.cv; C=B.T; k0=P(t,B.t0+.02,.7,SWIFT); wh=min(g.h*.46,g.w*.40); windowp(cv,g.x1-wh*1.22,fl-g.h*.34-wh,wh*.95,wh,C,True,t); r=wh*.26; X,Y=g.x+r*1.15,fl-g.h*.34-wh+r; cv.drawCircle(X,Y,r*1.14,fill(C.b)); cv.drawCircle(X,Y,r,fill('#FFFFFF')); v=t*70; [cv.drawLine(X,Y,X+r*l*math.sin(math.radians(q)),Y-r*l*math.cos(math.radians(q)),stroke(C.bn,r*w)) for q,l,w in ((v*2,.74,.06),(v/6+300,.48,.10))]; x=cx-h*.10; cv.drawPath(rrp(x-h*.30,fl-h*.30,h*.62,h*.10,h*.05),fill(C.b)); cv.drawPath(rrp(x-h*.36,fl-h*.62,h*.12,h*.42,h*.06),fill(C.b)); [cv.drawLine(x+q,fl-h*.22,x+q,fl,stroke(C.bd,h*.03)) for q in (-h*.26,h*.26)]; qof(cv,x-h*.06,fl+h*.06,h,'nin',t,1,(118,96),(110,98),C=C,sit=True,lean=9+1.5*math.sin(t*1.1),c1=cmix(C.sd,'#FFFFFF',.35)); hx,hy=x+h*.06,fl-h*.93
        for i,w in enumerate(p.o['items']): q=t*.55+i*6.28/n; k=P(t,T_[i],.6,POP); z=min(h*.075,42)*(1+.12*math.sin(q)); note(B,cv,w,clamp(hx+math.cos(q)*h*.42,g.x+90,g.x1-90),max(g.y+z,hy-h*.24+math.sin(q)*h*.10),z,k,cmix(C.bd,'#FFFFFF',.10),'#FFFFFF',None,4*math.sin(t+i),h*.5,False)
        a and ttl(B,cv,p.o['word'],a,t,p.T('word',.08),130,'c' if not A_w(B) else 'l')
    return paint
# ================================================================ outside
@pic('two people talk, agreement, advice, a question and its answer, neighbours','a woman and a man under an acacia; their words stand in bubbles above them',least=2.8,a=('Maxaad qabtaa?',28),b=('Waan bilaabay!',28),word=('',20),who=(['gabadh','nin'],(12,2,2)),group='fariin',snd=(('a','click-tap-soft',.0,-8.),('b','click-tap-soft',.0,-8.)))
def wadahadal(B,p):
    a,g=top_(B,p); ta,tb=p.T('a',.12),p.T('b',.55); h=min(g.h*.60,g.w*.60); fl=g.y1; W_=[w if w in PEOPLE else 'nin' for w in p.o['who']]
    def paint(S,t):
        cv=S.cv; C=B.T; k0=P(t,B.t0+.02,.8,SWIFT); acacia(cv,g.x1-g.w*.12,fl-g.h*.03,h*1.15,t,C,k0); la=math.sin(t*7)*8*(ta<t<ta+1.3); lb=math.sin(t*7)*8*(tb<t<tb+1.3); xa,xb=g.x+g.w*.24-(1-k0)*200,g.x+g.w*.66+(1-k0)*200; kd=lambda w:.72 if w in('wiil','gabadh_yar') else 1.; qof(cv,xa,fl,h*kd(W_[0]),W_[0],t,1,(40+la,38+la) if t<ta+1.6 else (20,14),C=C,walk=None if k0>.98 else k0*5); qof(cv,xb,fl,h*kd(W_[1]),W_[1],t,-1,(44+lb,40+lb) if t>tb-.1 else (14,10),C=C,walk=None if k0>.98 else k0*5); z=min(g.w*.056,g.h*.085,54)*(.86 if a else 1.); bubble(B,cv,p.o['a'],xa+h*.05,fl-h*kd(W_[0])*1.05,z,P(t,ta,.5,POP),1,g.w*.52,A=g); bubble(B,cv,p.o['b'],xb-h*.05,fl-h*kd(W_[1])*1.05-z*2.6,z,P(t,tb,.5,POP),-1,g.w*.52,C.sd,C.bn,A=g)
        a and ttl(B,cv,p.o['word'],a,t,p.T('word',.05),120,'c' if not A_w(B) else 'l')
    return paint
@pic('a long way, patience, going on, life as a journey, the days pass','somebody walks through the land, acacias, milestones and the sun pass by; the words stand above',least=2.6,word=('Socdaal [dheer]',22),stops=(['2024','2025','2026'],(12,0,3)),kind=('nin',12),group='go',snd=lambda S,p,e,F:S.row('foley-fabric-touch',[p.t0+.7+i*.42 for i in range(int(max(1,(p.end-p.t0-1)/.42)))],db=-12.))
def safar(B,p):
    a,g=top_(B,p); t1=p.T('word',.25); st=p.o['stops']; T_=p.Ts('stops',.25,.85) if st else []; h=min(g.h*.62,g.w*.52); fl=g.y1; v=g.w*.20; kd=p.o['kind'] if p.o['kind'] in PEOPLE else 'nin'; x0=g.x+g.w*.36; vis=g.w*1.5
    def paint(S,t):
        cv=S.cv; C=B.T; d=(t-B.t0)*v; L,R=(g.x-140 if not A_w(B) else g.x-60),g.x1+160
        for i,(x,s_) in enumerate(((.1,1.1),(.62,.85),(1.15,1.2),(1.6,.9),(2.1,1.05))): X=g.x+((x*g.w-d*.55+260)%(g.w*2.3))-260; L<X<R and acacia(cv,X,fl-g.h*.045,h*.95*s_,t,C,min(1.,(X-L)/120.,(R-X)/120.))
        for i,w in enumerate(st): X=x0+h*.16-(t-T_[i])*v; z=min(h*.10,44); k=min(1.,P(t,B.t0+.2,.4),clamp((R-X)/100.),clamp((X-L)/100.)); k>.01 and (cv.drawLine(X,fl-2,X,fl-h*.42,stroke(cmix(C.sd,'#8A5A1C',.5),h*.028,k)),note(B,cv,w,X,fl-h*.46,z,k*(1+.15*math.exp(-abs(t-T_[i])*4)),C.sd if t>T_[i] else '#FFFFFF',C.bn,None,0,h*.7,False))
        qof(cv,x0,fl,h,kd,t,1,(20*math.sin((t-B.t0)*5.6)+6,14),(-20*math.sin((t-B.t0)*5.6)+6,14),(t-B.t0)*1.8,P(t,B.t0,.3),C=C,lean=2); [cv.drawPath(oval_(x0-h*(.12+.10*((t*1.8+j*.5)%1)),fl-h*.01,h*.02*(1+((t*1.8+j*.5)%1)),h*.010),fill('#FFFFFF',.35*(1-((t*1.8+j*.5)%1)))) for j in range(2)]; a and ttl(B,cv,p.o['word'],a,t,t1,150,'c' if not A_w(B) else 'l')
    return paint
@pic('stages of life, generations, growing older, steps up','stairs in the land; a girl, a woman and an old woman (or men) stand on them, each comes on its word',least=2.9,items=(['Carruur','Dhallin','Waayeel'],(14,3,3)),who=('dumar',6),word=('',22),group='liis',snd=(('items','foley-wood-touch',.0,-9.),))
def dabaqad(B,p):
    a,g=top_(B,p); T_=p.Ts('items',.12,.80); n=3; w=g.w/n; h=min(g.h*.52,w*1.45); hs=[g.h*(.08+.17*i) for i in range(n)]; fl=B.A.y1+400; K=('gabadh_yar','gabadh','ayeeyo') if p.o['who'][:1].lower()!='r' and p.o['who'][:1].lower()!='n' else ('wiil','nin','oday')
    def paint(S,t):
        cv=S.cv; C=B.T; z=min(w*.17,50)
        for i in range(n):
            k=P(t,(T_[i]-.50) if i else B.t0+.05,.8,SWIFT); x=g.x+w*i; y=g.y1-hs[i]*k; bt=B.A.y1 if B.tall else B.A.y1; cv.drawPath(rrp(x-1,y,w+2,bt-y+20,0 if i else 0),vgrad(y,bt,[cmix(C.bd,C.b,.35-.1*i),C.bn])); cv.drawRect(skia.Rect.MakeXYWH(x-1,y,w+2,9),fill(C.sd)); put_(cv,p.o['items'][i],BS,fit(p.o['items'][i],BS,z,w*.90),x+w/2,y+z*1.75,'#FFFFFF','c',P(t,T_[i],.4))
        for i in range(n): k=P(t,T_[i]-.05,.6,POP); y=g.y1-hs[i]; qof(cv,g.x+w*(i+.5),y,h*(.70,1.,.96)[i],K[i],t,1,((14+10*math.sin(t*3),10),(24,16),(30,30))[i],C=C,k=max(.01,k))
        a and ttl(B,cv,p.o['word'],a,t,p.T('word',.05),130,'c' if not A_w(B) else 'l')
    return paint
@pic('buying and selling, price, profit, a customer, trust, a small business','a market table with a striped roof; the customer comes, gives money and takes the goods, a tag shows the price',least=2.8,price=('$5',10),word=('Ganacsi',18),group='shay',snd=(('price','click-latch-firm',.0,-7.),))
def suuq(B,p):
    a,g=top_(B,p); t1=p.T('price',.55); h=min(g.h*.66,g.w*.56); fl=g.y1; w=h*1.15; x=g.x+min(g.w*.05,40); tx=min(g.x1-h*.22,x+w+h*.30)
    def paint(S,t):
        cv=S.cv; C=B.T; k0=P(t,B.t0+.02,.7,SWIFT); cv.save(); cv.translate(0,(1-k0)*90); [cv.drawRect(skia.Rect.MakeXYWH(x+q*w-5,fl-h*1.12,10,h*1.12),fill(cmix(C.sd,'#8A5A1C',.55))) for q in (.03,.97)]; qof(cv,x+w*.42,fl-h*.02,h*.96,'hooyo',t,1,(60+24*P(t,t1-.35,.4)*(1-P(t,t1+.7,.4)),20),C=C); ty=fl-h*.40; cv.drawRect(skia.Rect.MakeXYWH(x,ty,w,fl-ty),fill(cmix(C.sd,'#8A5A1C',.30))); cv.drawRect(skia.Rect.MakeXYWH(x-10,ty-8,w+20,18),fill(cmix(C.sd,'#8A5A1C',.52))); [cv.drawLine(x+w*q,ty+20,x+w*q,fl,stroke('#8A5A1C',3,.35)) for q in (.25,.5,.75)]
        for i in range(8): cx=x+w*(.09+.115*i); c=(C.sd,'#FFFFFF',C.b,cmix(C.sd,'#E8890C',.6))[i%4]; cv.drawCircle(cx,ty-h*.045,h*.045,fill(c)); i%2 and cv.drawCircle(cx-w*.055,ty-h*.11,h*.042,fill(cmix(c,'#00264A',.06)))
        n=7; aw=w*1.14; y=fl-h*1.20
        for i in range(n): X=x-w*.07+aw*i/n; q=skia.Path(); q.moveTo(X+aw*.02*(3-i)/3,y); q.lineTo(X+aw/n+aw*.02*(2-i)/3,y); q.lineTo(X+aw/n,y+h*.17); q.arcTo(skia.Rect.MakeLTRB(X,y+h*.13,X+aw/n,y+h*.22),0,180,False); q.close(); cv.drawPath(q,fill(C.bd if i%2 else '#FFFFFF'))
        cv.restore(); u=P(t,B.t0+.25,max(.8,t1-B.t0-.6),LIN); X=mix(tx+g.w*.5,tx,u); gv=P(t,t1-.35,.4,EASY)*(1-P(t,t1+.35,.5)); m=qof(cv,X,fl,h,'nin',t,-1,(24+60*gv,14),None,None if u>=1 else u*4.2,C=C,al=min(1.,u*5),c1=C.cr); m and gv>.05 and (cv.save(),cv.translate(m[0]-8,m[1]-6),cv.rotate(-8),cv.drawPath(rrp(-h*.07,-h*.035,h*.14,h*.07,5),fill('#4FA86A')),cv.drawCircle(0,0,h*.018,fill('#FFFFFF',.8)),cv.restore()); bg_=P(t,t1+.45,.5,POP); m and bg_>.01 and (cv.drawPath(rrp(m[0]-h*.07*bg_,m[1]+4,h*.14*bg_,h*.15*bg_,6),fill(C.b)),cv.drawPath(poly([(m[0]-h*.03,m[1]+6),(m[0]-h*.02,m[1]-h*.02),(m[0]+h*.02,m[1]-h*.02),(m[0]+h*.03,m[1]+6)]),stroke(C.b,4)))
        k=P(t,t1,.5,POP); z=min(h*.16,96); k>.01 and (cv.save(),cv.translate(x+w*.80,fl-h*.58),cv.rotate(-7+3*math.sin(t*2)),cv.scale(k,k),(lambda ww:(cv.drawPath(rrp(-ww/2,-z*.75,ww,z*1.5,z*.35),fill('#FFFFFF')),cv.drawPath(rrp(-ww/2,-z*.75,ww,z*1.5,z*.35),stroke(C.bd,6)),put_(cv,p.o['price'],BG,z,0,z*.35,C.bd)))(tw(p.o['price'],BG,z)+z*.9),cv.restore()); a and ttl(B,cv,p.o['word'],a,t,p.T('word',.15),150,'c' if not A_w(B) else 'l')
    return paint
@pic('family, love, home, being together, responsibility for children','father, mother, children and grandmother come together, a heart rises over them',least=2.6,word=('Qoyska',18),label=('',22),group='shay',snd=(('word','shimmer-short-soft',.0,-14.),))
def qoys(B,p):
    a,g=top_(B,p); t1=p.T('word',.35); h=min(g.h*.68,g.w*.50); fl=g.y1; cx=g.cx; L=[('oday',-1.02,.96,1),('hooyo',-.44,.95,1),('gabadh_yar',-.06,.62,1),('wiil',.24,.66,-1),('nin',.62,1.,-1),('ayeeyo',1.10,.90,-1)]; s_=min(1.,(g.w*.41)/(h*1.10))
    def paint(S,t):
        cv=S.cv; C=B.T; acacia(cv,g.x+g.w*.10,fl-g.h*.05,h*1.0,t,C,P(t,B.t0,.7))
        for i in (0,5,1,4,2,3): k,x,hh,d=L[i]; u=P(t,B.t0+.05+.10*i,1.0,SWIFT); sd=-1 if x<0 else 1; hold=P(t,t1-.1,.6,EASY); qof(cv,cx+x*h*s_+sd*(1-u)*g.w*.5,fl+(6 if i in(2,3) else 0),h*hh*s_,k,t,d,(14+26*hold*(1 if i in(1,4) else .3),10+10*hold),C=C,walk=None if u>.97 else u*4.,al=min(1,u*3))
        k=P(t,t1,.6,POP)*(1+.06*math.sin(t*5)); r=h*.15; Y=fl-h*1.10-r*.4-10*P(t,t1,2.); k>.01 and heart(cv,cx+h*.08*s_,Y,r*k,cmix('#E8553F',C.sd,.0)); [heart(cv,cx+h*(.08+.34*q)*s_+bob(t,i,8),Y+r*.7-((t*36+i*50)%120),r*.26*P(t,t1+.3,.4)*(1-((t*36+i*50)%120)/120.),'#FFFFFF') for i,q in enumerate((-1,1,-.6,.7))]
        p.o['label'] and note(B,cv,p.o['label'],g.cx,g.y1+B.A.h*.055,min(44,B.A.h*.045),P(t,p.T('label',.7),.5,POP),'#FFFFFF',C.bd,None,0,g.w*.8,False); a and ttl(B,cv,p.o['word'],a,t,t1,160,'c' if not A_w(B) else 'l')
    return paint
def heart(cv,x,y,r,c,a=1.):
    if r<=.5: return
    q=skia.Path(); q.moveTo(0,r*.95); q.cubicTo(-r*1.5,-r*.05,-r*.95,-r*1.0,0,-r*.42); q.cubicTo(r*.95,-r*1.0,r*1.5,-r*.05,0,r*.95); q.close(); cv.save(); cv.translate(x,y); cv.drawPath(q,fill(c,a)); cv.restore()
@pic('planting and waiting, investing, what you do today for tomorrow, results take time','a farmer sets a seed and waters it; the sun goes over, a tree grows and stands over him',least=2.8,word=('Dulqaad',18),label=('',20),group='eray',snd=lambda S,p,e,F:S.air(e.get('word',p.t0+1.)-.1,e.get('word',p.t0+1.)+1.8,db=-13.))
def beer(B,p):
    a,g=top_(B,p); t1=p.T('word',.35); h=min(g.h*.60,g.w*.50); fl=g.y1; x=g.x+g.w*.28; X=min(g.x1-h*.62,x+h*.92)
    def paint(S,t):
        cv=S.cv; C=B.T; w=P(t,B.t0+.4,.5)*(1-P(t,t1+.9,.5)); gr=P(t,t1-.1,2.2,EASY); [cv.drawPath(oval_(X+(i-1)*h*.20,fl+2,h*.13,h*.025),fill(cmix(C.sd,'#8A5A1C',.55))) for i in range(3)]; gr<.25 and (lambda q:(cv.drawLine(X,fl,X,fl-h*.16*q,stroke('#4FA86A',h*.022)),[cv.drawPath(oval_(X+s_*h*.045*q,fl-h*.15*q,h*.045*q,h*.022*q),fill('#5DBB7A')) for s_ in (-1,1)]))(P(t,B.t0+.8,.8,POP)*(1-clamp((gr-.12)/.12))); gr>.08 and acacia(cv,X,fl,h*1.45,t,C,clamp((gr-.08)/.92),'#3E9A62'); gr>.9 and [cv.drawCircle(X+h*(-.4+.2*i),fl-h*(1.02+.05*(i%2)),h*.028*P(t,t1+2.1+.1*i,.4,POP),fill(C.sd)) for i in range(5)]
        m=qof(cv,x,fl,h,'oday' if False else 'nin',t,1,(66*w+20,18+10*w),C=C,c1=C.cr,lean=5*w)
        if m and w>.05: cv.save(); cv.translate(m[0],m[1]); cv.rotate(26*w); q=h*.10; cv.drawPath(rrp(-q*.3,-q*.2,q*1.5,q*1.2,q*.2),fill(C.bd)); cv.drawPath(poly([(q*1.1,q*.5),(q*2.1,-q*.2)]),stroke(C.bd,q*.24)); cv.restore(); [cv.drawCircle(mix(m[0]+q*2.0,X,((t*1.7+i*.2)%1))+0,mix(m[1]+q*.7,fl-6,((t*1.7+i*.2)%1)**1.7),4.5,fill('#FFFFFF',.9*w)) for i in range(5)]
        a and ttl(B,cv,p.o['word'],a,t,t1,150,'c' if not A_w(B) else 'l'); p.o['label'] and note(B,cv,p.o['label'],X,g.y1+B.A.h*.05,min(42,B.A.h*.045),P(t,p.T('label',.75),.5,POP),'#FFFFFF',C.bd,None,0,g.w*.7,False)
    return paint
@pic('help, a burden carried together, friends, somebody who cannot go on alone','a man bends under a large stone with the word; another comes, takes the other end, both stand up straight',least=2.8,load=('Deyn',12),word=('Isku tiirsi',18),group='kala',snd=(('word','foley-fabric-touch',.0,-6.),))
def caawi(B,p):
    a,g=top_(B,p); t0=p.T('load',.2); t1=p.T('word',.6); h=min(g.h*.62,g.w*.50); fl=g.y1; cx=g.cx
    def paint(S,t):
        cv=S.cv; C=B.T; u=P(t,t1-.45,.9,LIN); lift=P(t,t1+.25,.7,POP); tr=math.sin(t*23)*1.6*(1-lift); w,hh=h*1.05,h*.40; x1=cx-h*.30; y=fl-h*mix(.80,1.05,lift)-hh/2; rot=mix(-7,0,lift); qof(cv,x1,fl,h,'nin',t,1,(172,4) if lift>.5 else (150,14),(168,6),C=C,lean=mix(16,0,lift)+tr*.5,c1='#FFFFFF'); u>0 and qof(cv,mix(cx+g.w*.62,cx+h*.30,u),fl,h,'nin',t,-1,(mix(10,172,P(t,t1+.05,.4)),4),(mix(10,168,P(t,t1+.05,.4)),6),None if u>=1 else u*4.,C=C,c1=C.b)
        cv.save(); cv.translate(cx+tr,y); cv.rotate(rot); q=skia.Path(); q.moveTo(-w*.46,hh*.46); q.cubicTo(-w*.56,hh*.1,-w*.48,-hh*.36,-w*.26,-hh*.46); q.cubicTo(-w*.05,-hh*.60,w*.22,-hh*.56,w*.38,-hh*.38); q.cubicTo(w*.54,-hh*.2,w*.54,hh*.26,w*.44,hh*.46); q.close(); cv.drawPath(q,fill(C.bn)); cv.save(); cv.clipPath(q,True); cv.drawPath(oval_(-w*.1,-hh*.52,w*.6,hh*.42),fill('#FFFFFF',.10)); cv.restore(); z=fit(p.o['load'],BG,hh*.46,w*.78); put_(cv,p.o['load'],BG,z,0,z*.36,'#FFFFFF','c',P(t,t0,.4)); cv.restore()
        lift<.5 and [cv.drawPath(oval_(x1+h*(.13+.05*i),fl-h*(.86-.03*i)+((t*70+i*30)%60),4,7),fill(C.b,.8*(1-((t*70+i*30)%60)/60.))) for i in range(3)]; a and ttl(B,cv,p.o['word'],a,t,t1,140,'c' if not A_w(B) else 'l')
    return paint
@pic('courage, risk, travel over water, trade, storms of life, going on in spite of waves','a dhow goes over high waves, a person at its mast; gulls, sun, the word above',least=2.6,word=('Geesinimo',18),group='go',snd=lambda S,p,e,F:S.air(p.t0+.1,min(p.end,p.t0+2.8),db=-9.))
def badda(B,p):
    a,g=top_(B,p); t1=p.T('word',.3); fl=g.y1; s_=min(g.w*.72,g.h*.92)
    def paint(S,t):
        cv=S.cv; C=B.T; W=B.W; x=np.linspace(-30,W+30,80); f=lambda i,X:(fl-g.h*(.10-.075*i))+g.h*.040*np.sin(X/W*6.28*(1.5+.35*i)*(1 if B.tall else 1.6)-t*(1.5+.2*i)+i*1.3); ar=lambda i:poly([(float(p_),float(q)) for p_,q in zip(x,f(i,x))]+[(W+40,B.H+60),(-40,B.H+60)],True); cv.drawPath(ar(0),fill(cmix(C.b,'#FFFFFF',.40))); u=P(t,B.t0+.02,1.8,SWIFT); X=mix(g.x-s_*.5,g.cx,u)+(t-B.t0)*6; Y=float(f(1,np.array([X]))[0]); sl=float(f(1,np.array([X+60]))[0]-f(1,np.array([X-60]))[0])/120.; cv.save(); cv.translate(X,Y+s_*.03); cv.rotate(math.degrees(sl)*.8-2); s=s_/100.; cv.scale(s,s); cv.drawLine(2,-8,6,-78,stroke('#5B3A22',2.4)); q=skia.Path(); bl=1.5*math.sin(t*1.6); q.moveTo(-26,-18); q.cubicTo(-8+bl,-42,6+bl,-66,22,-92); q.cubicTo(38+bl*2,-60,40+bl*2,-34,30,-16); q.cubicTo(12,-11,-10,-12,-26,-18); q.close(); cv.drawPath(q,fill('#FFFFFF')); cv.save(); cv.clipPath(q,True); cv.drawPath(poly([(-30,-34),(50,-34),(50,-24),(-30,-24)],True),fill(C.sd)); cv.restore(); cv.drawLine(-28,-17,24,-95,stroke('#5B3A22',1.8)); cv.save(); cv.scale(1/s,1/s); qof(cv,-20*s,-4*s,30*s,'nin',t,1,(100,20),C=C,c1=C.sd); cv.restore(); h_=skia.Path(); h_.moveTo(-42,-14); h_.cubicTo(-20,-5,18,-5,44,-19); h_.cubicTo(38,-2,28,8,12,9); h_.lineTo(-22,9); h_.cubicTo(-34,8,-40,-2,-42,-14); h_.close(); cv.drawPath(h_,fill('#7A4B28')); cv.drawPath(poly([(-41,-10),(-10,-2.5),(20,-3.5),(43,-14)]),stroke(C.sd,1.8)); cv.restore(); cv.drawPath(ar(1),fill(C.b)); cv.drawPath(poly([(float(p_),float(q)) for p_,q in zip(x,f(1,x))]),stroke('#FFFFFF',5,.7)); cv.drawPath(ar(2),fill(C.bd)); [cv.drawPath(poly([(gx-16,gy-6*math.sin(t*5+i)),(gx,gy),(gx+16,gy-6*math.sin(t*5+i))]),stroke('#FFFFFF',4,.9)) for i,(gx,gy) in enumerate(((g.x+g.w*.16+t*9%200,g.y+g.h*.20),(g.x+g.w*.26+t*7%200,g.y+g.h*.12),(g.x+g.w*.86-t*6%120,g.y+g.h*.24)))]
        a and ttl(B,cv,p.o['word'],a,t,t1,150,'c' if not A_w(B) else 'l')
    return paint
@pic('a high goal, effort, almost there, reaching the top (value 0 to 100 = how high)','a mountain; somebody climbs its side to the value and sets a flag at the top when it is 100',least=2.8,value=('100%',5),word=('Guusha',18),group='tiro',snd=(('word','foley-wood-touch',.0,-7.),))
def buur(B,p):
    a,g=top_(B,p); v=pct(p.o['value'],100); t1=p.T('value',.75) if p.find(p.o['value']) else p.T('word',.7); fl=B.A.y1; H1=g.h*.80+(fl-g.y1); w=min(g.w*1.02,H1*1.7); px,py=g.cx+w*.10,fl-H1; Q=curve([(g.cx-w*.50,fl),(g.cx-w*.34,fl-H1*.22),(g.cx-w*.24,fl-H1*.34),(g.cx-w*.10,fl-H1*.62),(px-w*.03,py+H1*.05),(px,py)]); h=min(H1*.24,g.w*.20)
    def paint(S,t):
        cv=S.cv; C=B.T; k0=P(t,B.t0+.0,.9,SWIFT); cv.save(); cv.translate(0,(1-k0)*200); m2=poly([(px-w*.1,fl),(px+w*.18,py+H1*.35),(px+w*.32,py+H1*.52),(px+w*.52,fl)],True); cv.drawPath(m2,fill(cmix(C.b,C.bd,.4))); m=skia.Path(); m.moveTo(*[float(q) for q in Q[0]]); [m.lineTo(float(x),float(y)) for x,y in Q[1:]]; m.lineTo(px+w*.12,py+H1*.30); m.lineTo(px+w*.20,py+H1*.44); m.lineTo(px+w*.38,fl); m.close(); cv.drawPath(m,vgrad(py,fl,[C.bd,C.bn])); cv.save(); cv.clipPath(m,True); cv.drawPath(poly([(px,py-20),(px+w*.12,py+H1*.30),(px+w*.20,py+H1*.44),(px+w*.38,fl),(px+w*.06,fl),(px+w*.10,py+H1*.5),(px-w*.01,py+H1*.28)],True),fill('#00264A',.22)); sn=poly([(px-w*.4,py-60),(px+w*.4,py-60),(px+w*.4,py+H1*.15),(px+w*.07,py+H1*.19),(px+w*.03,py+H1*.12),(px-w*.01,py+H1*.20),(px-w*.05,py+H1*.13),(px-w*.4,py+H1*.2)],True); cv.drawPath(sn,fill('#FFFFFF')); cv.restore()
        u=mix(.04,.04+.93*v,P(t,B.t0+.5,max(1.,t1-B.t0-.4),EASY)); mv=B.t0+.5<t<t1+.1; cv.drawPath(part(Q,.04,u),stroke(C.sd,9)); x,y,d=along(Q,u); win=P(t,t1+.15,.5) if v>.97 else 0.; qof(cv,x,y+4,h,'nin',t,1,(30+14*math.sin(t*6),20) if mv else (mix(20,165,win),6),(20-14*math.sin(t*6),20) if mv else (mix(14,160,win),6),(t-B.t0)*2.2 if mv else None,C=C,lean=8 if mv else 0); f=P(t,t1+.1,.5,POP) if v>.97 else 0.; f>.01 and (cv.drawLine(x+h*.30,y+4,x+h*.30,y-h*.9*f,stroke('#FFFFFF',7)),cv.drawPath(poly([(x+h*.30,y-h*.9*f),(x+h*.78,y-h*.76*f+bob(t,1,4,5)),(x+h*.30,y-h*.58*f)],True),fill(C.sd))); z=min(h*.34,60); note(B,cv,count_(p.o['value'],clamp((u-.04)/max(.01,.93*v))),max(g.x+z*1.6,x-h*1.05),y-h*.75,z,P(t,B.t0+.5,.4,POP),'#FFFFFF',C.bd,None,0,400,False); cv.restore(); a and ttl(B,cv,p.o['word'],a,t,p.T('word',.2),150,'c' if not A_w(B) else 'l')
    return paint
@pic('a choice, two ways, doubt, what should I do, right or left','somebody stands before a signpost with two arms; a question mark, then the head turns to the one that counts',least=2.7,a=('Raaxo',14),b=('Hadaf',14),group='kala',snd=(('a','foley-wood-touch',.0,-9.),('b','foley-wood-touch',.0,-8.)))
def laba(B,p):
    A=B.A; g=Area(A.x,A.y,A.w,A.h*.90); ta,tb=p.T('a',.2),p.T('b',.6); h=min(g.h*.60,g.w*.52); fl=g.y1; px=g.cx+g.w*.10; x=px-h*.62 if g.w<1000 else px-h*.75
    def paint(S,t):
        cv=S.cv; C=B.T; k0=P(t,B.t0+.02,.7,SWIFT); H1=g.h*.88; wd=cmix(C.sd,'#8A5A1C',.60); cv.drawRect(skia.Rect.MakeXYWH(px-11,fl-H1*k0,22,H1*k0),fill(wd)); cv.drawPath(rrp(px-20,fl-H1*k0-14,40,20,8),fill(wd)); z=min(g.w*.080,g.h*.10,84)
        for s_,w,u,y,c,f in ((-1,p.o['a'],ta,fl-H1*.86,'#FFFFFF',C.bd),(1,p.o['b'],tb,fl-H1*.64,C.sd,C.bn)):
            k=P(t,u,.6,POP)
            if k>.01: zz=fit(w,BG,z,g.w*.30); ww=tw(w,BG,zz)+z*2.; hh=z*1.75; sw=(1-k)*40+2*math.sin(t*2+s_); q=poly([(-ww*.16,-hh/2),(ww*.84-hh*.45,-hh/2),(ww*.84,0),(ww*.84-hh*.45,hh/2),(-ww*.16,hh/2)],True); q=q if s_>0 else xform(q,-1,1,0,0); cv.save(); cv.translate(px,y); cv.rotate(sw*s_*.3); cv.scale(k,1); g_=1+.10*P(t,tb+.3,.5)*(1 if s_>0 else -1.); cv.scale(g_,g_); soft_(cv,q,8,12,.18,'#00264A'); cv.drawPath(q,fill(c)); put_(cv,w,BG,zz,s_*(ww*.31),zz*.35,f); [cv.drawCircle(0,o*hh*.28,5,fill(wd)) for o in (-1,1)]; cv.restore()
        th=P(t,B.t0+.6,.5)*(1-P(t,tb+.25,.4)); qof(cv,x,fl,h,'gabadh',t,1,(mix(24,132,th)+ (70*P(t,tb+.3,.5)),mix(14,118,th)),C=C); q=P(t,B.t0+.8,.5,POP)*(1-P(t,tb+.2,.3)); q>.01 and (cv.save(),cv.translate(x+h*.02,fl-h*1.18),cv.rotate(8*math.sin(t*3)),cv.scale(q,q),put_(cv,'?',BG,h*.30,0,h*.08,C.sd),cv.restore())
    return paint
@pic('social media, videos, phone, followers, likes, being seen','a phone as tall as a person; its pages run, hearts and thumbs fly out, somebody points at it',least=2.6,word=('Baraha bulshada',20),count=('12K',6),group='shay',snd=lambda S,p,e,F:S.row('click-tap-soft',[p.t0+.9+i*.34 for i in range(6)],db=-12.))
def taleefan(B,p):
    a,g=top_(B,p); t1=p.T('count',.6); h=min(g.h*.72,g.w*.56); fl=g.y1; ph=min(g.h*.98,g.w*.98); pw=ph*.50; px=g.x1-pw-g.w*.06 if g.w<1100 else g.cx; py=fl-ph; x=px-h*.30
    def paint(S,t):
        cv=S.cv; C=B.T; k0=P(t,B.t0+.02,.8,SWIFT); cv.save(); cv.translate(0,(1-k0)*120); q=rrp(px,py,pw,ph,pw*.13); soft_(cv,q,16,24,.20,'#00264A'); cv.drawPath(q,fill(C.bn)); m=pw*.045; sc=rrp(px+m,py+m,pw-2*m,ph-2*m,pw*.09); cv.drawPath(sc,fill('#FFFFFF')); cv.save(); cv.clipPath(sc,True); hh=ph*.60; s_=(t-B.t0)*.62; s_=math.floor(s_)+smooth(clamp((s_%1-.55)/.45))
        for j in range(-1,3): i=int(math.floor(s_))+j; y=py+m+(i-s_)*hh+ph*.02; i<0 or (cv.drawPath(rrp(px+m*2,y,pw-4*m,hh*.72,pw*.05),dgrad(px,y,px+pw,y+hh,[(C.b,C.bd,C.sd)[i%3],(C.bd,C.bn,cmix(C.sd,'#E8890C',.4))[i%3]])),cv.drawCircle(px+pw/2,y+hh*.36,pw*.12,fill('#FFFFFF')),cv.drawPath(poly([(px+pw*.47,y+hh*.36-pw*.05),(px+pw*.56,y+hh*.36),(px+pw*.47,y+hh*.36+pw*.05)],True),fill(C.bd)),cv.drawCircle(px+pw*.16,y+hh*.83,pw*.055,fill(C.sd)),cv.drawRRect(rr(px+pw*.26,y+hh*.79,pw*.46,hh*.032,8),fill('#C9DDF0')),cv.drawRRect(rr(px+pw*.26,y+hh*.85,pw*.30,hh*.028,8),fill('#DDEAF6')))
        cv.restore(); cv.drawPath(rrp(px+pw*.36,py+m*.35,pw*.28,m*.5,m*.25),fill('#FFFFFF',.5)); cv.restore(); qof(cv,x-(1-k0)*160,fl,h,'gabadh',t,1,(78+8*math.sin(t*2.6),12),C=C); 
        for i in range(8): u=((t-B.t0-.7)*.42+i*.137)%1.; al=P(t,B.t0+.7,.4)*math.sin(math.pi*u); X=px+pw*(.75+.25*math.sin(i*2.1))+bob(t,i,14,1.4)-pw*.0; Y=py+ph*.55-u*ph*.62; al>.02 and (heart(cv,X,Y,pw*.075,'#E8553F',al) if i%2 else (cv.drawCircle(X,Y,pw*.07,fill(C.b,al)),ico(cv,'thumb-up',X,Y,pw*.09,'#FFFFFF',2.4,1.,a=al)))
        z=min(pw*.19,80); p.o['count'] and note(B,cv,count_(p.o['count'],P(t,t1-.2,1.,EASY)),max(g.x+z*2.,px-pw*.02),py+ph*.12,z,P(t,t1-.2,.5,POP),C.sd,C.bn,'heart',-5,g.w*.5,False); a and ttl(B,cv,p.o['word'],a,t,p.T('word',.15),130,'c' if not A_w(B) else 'l')
    return paint
@pic('success, winning, joy, a prize, congratulations, the result of work','somebody lifts a cup, others clap on both sides, paper falls',least=2.5,word=('Hambalyo',18),group='eray',snd=(('word','shimmer-short-soft',.0,-9.),))
def guul(B,p):
    a,g=top_(B,p); t1=p.T('word',.35); h=min(g.h*.66,g.w*.52); fl=g.y1; cx=g.cx; r=np.random.RandomState(5); K=r.rand(46,5)
    def paint(S,t):
        cv=S.cv; C=B.T; u=P(t,t1-.2,.6,POP); [cv.drawPath(poly([(cx,fl-h*.95),(cx+math.cos(q)*g.w,fl-h*.95+math.sin(q)*g.w),(cx+math.cos(q+.13)*g.w,fl-h*.95+math.sin(q+.13)*g.w)],True),fill('#FFFFFF',.10*u)) for q in (math.radians(i*30+t*6) for i in range(12))]; ph=g.h*.10; cv.drawPath(rrp(cx-h*.34,fl-ph,h*.68,B.A.y1-fl+ph+30,10),fill(C.bn)); cv.drawRect(skia.Rect.MakeXYWH(cx-h*.34,fl-ph,h*.68,9),fill(C.sd)); n=2 if g.w>900 else 1; cl=26*abs(math.sin(t*9))*P(t,t1,.3)
        for s_ in (-1,1):
            for i,kd in enumerate((('hooyo','wiil') if s_<0 else ('nin','gabadh_yar'))): qof(cv,cx+s_*h*(.62+.42*i),fl+4,h*(.92 if i==0 else .62),kd,t,-s_,(70+cl*.5,60-cl),(70+cl*.5,60),C=C,k=max(.01,P(t,B.t0+.1+.1*i,.6,POP)))
        m=qof(cv,cx,fl-ph,h,'gabadh',t,1,(mix(40,150,u),10),(mix(20,60,u),30),C=C,c1='#FFFFFF',c2=C.sd)
        if m: s=h*.0019*(.8+.2*u); X,Y=m[0]+h*.01,m[1]-h*.0; cv.save(); cv.translate(X,Y); cv.rotate(4*math.sin(t*2.4)); cv.scale(s,s); go='#FFC83D'; [cv.drawPath((lambda q:(q.addArc(skia.Rect.MakeLTRB(s_*46-24,-104,s_*46+24,-52),0,360),q)[-1])(skia.Path()),stroke(go,11)) for s_ in (-1,1)]; q=skia.Path(); q.moveTo(-50,-122); q.lineTo(50,-122); q.cubicTo(48,-62,30,-44,10,-38); q.lineTo(10,-18); q.lineTo(30,-6); q.lineTo(-30,-6); q.lineTo(-10,-18); q.lineTo(-10,-38); q.cubicTo(-30,-44,-48,-62,-50,-122); q.close(); cv.drawPath(q,fill(go)); cv.save(); cv.clipPath(q,True); cv.drawRect(skia.Rect.MakeXYWH(-50,-124,28,120),fill('#FFFFFF',.30)); cv.restore(); cv.restore()
        for i,(x,y,v,c,o) in enumerate(K): d=t-t1-.05-o*.5; d>0 and (cv.save(),cv.translate(g.x+x*g.w+22*math.sin(t*2+i),g.y-60+d*(190+150*v)),cv.rotate(t*160*(v-.5)+i*40),cv.drawRect(skia.Rect.MakeXYWH(-7,-10,14,20*abs(math.cos(t*4+i))+3),fill((C.sd,'#FFFFFF',C.cr,cmix(C.b,'#FFFFFF',.4))[i%4],clamp((g.y1-(g.y-60+d*(190+150*v)))/120))),cv.restore())
        a and ttl(B,cv,p.o['word'],a,t,t1,160,'c' if not A_w(B) else 'l')
    return paint
@pic('he says something himself that counts: his promise, his advice, his opinion (only with the speaker)','he is large in the picture, waves of blue and sand run behind him; the words above him',least=2.6,word=('waa [masuuliyad]',28),group='isaga',him=True,lay=('weyn',),layw=('weyn',),snd=(('word','foley-wood-touch',.0,-11.),))
def isaga(B,p):
    t1=p.T('word',.3); return lambda S,t:ttl(B,S.cv,p.o['word'],B.A,t,t1,190,'c' if B.tall else 'l')
SK.more='"kind" and "who": '+', '.join(PEOPLE)+' (gabadh a woman, hooyo a mother, ayeeyo an old woman, nin a man, oday an old man, wiil a boy, gabadh_yar a girl). In dabaqad "who" is dumar or rag'
