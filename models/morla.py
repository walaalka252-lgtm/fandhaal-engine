"""Morla: the circle. A cup from above, a stamp, a plate, a coin, the nought of ten: a bright cafe studio in which ten round windows fill up and the tenth one opens for you"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from studio.kit import *; from studio.kit import _mul; from studio.turns import *
F=Film('films/morla.json',font=('onest-700','unbounded-600'),style='loud',accent='#FFC23D'); w=F.w; frame,N,W,H,SRC=F.frame,F.N,F.W,F.H,F.SRC
UB='unbounded-600'; ON='onest-700'; PINK,PEA,CREAM,ORA,AUB,BLU,GRN,RED='#F2B3BF','#F6CDBB','#FFF2E4','#E86208','#2A0F1E','#2E62AE','#5E9B3A','#C9263E'
EASY=bez(.45,.04,.30,1.); SLOW=bez(.40,.02,.36,1.); SOFT=bez(.42,.0,.42,1.)
one=lambda *q:(lambda p:([p.addPath(a) for a in q],p)[1])(skia.Path())
crc=lambda x,y,r:(lambda p:(p.addCircle(x,y,r),p)[1])(skia.Path())
def B(q): q=clamp(q); return 1+1.45*(q-1)**3+.45*(q-1)**2
def face_(n,w_,h_,draw,at,q=5.,bg=CREAM,rough=.25,emit=0.,move=None,rot=(0,0,0),shadow=False,coat=.4):
    def d(cv): cv.translate(w_*50,h_*50); draw(cv)
    return n.put(card(w_,h_),Skin(img=np.ascontiguousarray(printed(w_*100,h_*100,d,q,bg)[...,:3]),rough=rough,coat=coat,emit=emit),at,rot,move=move,shadow=shadow)
def disc_(n,r,draw,at,rot=(0,0,0),q=9.,rough=.3,metal=0.,emit=0.,coat=.4,move=None,bump=None):
    """a round printed plate that looks at us; draw(cv) in centimetres, 0,0 = its middle"""
    a=printed(r*200,r*200,lambda cv:(cv.translate(r*100,r*100),cv.clipPath(crc(0,0,r*100),skia.ClipOp.kIntersect,True),draw(cv)),q); return n.put(card(2*r,2*r),Skin(img=a,cut=True,rough=rough,metal=metal,emit=emit,coat=coat),at,rot,move=move,shadow=False)
def lit(it,f,base=.0):
    it.skin=it.skin.but(); e=it.skin.k['em'] or 1.; c=it.skin.col.copy(); return lambda t:(it.skin.k.__setitem__('em',e*(base+(1-base)*f(t))),setattr(it.skin,'col',c*(.22+.78*f(t))))
def prism(p,y0,y1):
    """a flat shape (x,z) as a slab from y0 to y1"""
    p=[tuple(map(float,q)) for q in p]; n=len(p); A=sum(p[i][0]*p[(i+1)%n][1]-p[(i+1)%n][0]*p[i][1] for i in range(n)); p=p if A<0 else p[::-1]; P_,N_,T_,I_=[],[],[],[]; k=0; L=0.
    for i in range(n):
        a,b=p[i],p[(i+1)%n]; d=np.array([b[0]-a[0],b[1]-a[1]]); l=max(1e-9,np.hypot(*d)); nn=(-d[1]/l,0,d[0]/l); nn=nn if nn[0]*(a[0]+b[0])/2+nn[2]*(a[1]+b[1])/2>-1e9 else nn
        P_+=[(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1])]; N_+=[nn]*4; T_+=[(L,-y0),(L+l,-y0),(L+l,-y1),(L,-y1)]; I_+=[(k,k+1,k+2),(k,k+2,k+3)]; k+=4; L+=l
    c=np.mean(p,0)
    for y,s in ((y1,1),(y0,-1)):
        P_.append((c[0],y,c[1])); N_.append((0,s,0)); T_.append(tuple(c)); m=k; k+=1
        for q in p: P_.append((q[0],y,q[1])); N_.append((0,s,0)); T_.append(q); k+=1
        I_+=[(m,m+1+i,m+1+(i+1)%n) for i in range(n)]
    N_=np.array(N_,float); P_=np.array(P_,float); cc=np.array([c[0],(y0+y1)/2,c[1]])
    for i in range(0,4*n,4):
        if (P_[i:i+4].mean(0)-cc)@N_[i]<0: N_[i:i+4]*=-1
    return Mesh(P_,N_,T_,I_)
crumb=lambda col,size=.34,deep=1.:Skin(col,img=np.clip((.90+.22*(tex.fb(512,sc=20,oc=4,seed=7)-.40))[...,None]*255,0,255).astype(np.uint8).repeat(3,-1),bump=tex.fb(512,sc=40,oc=4,seed=8)-1.4*np.clip(tex.fb(512,sc=24,oc=2,seed=9)-.62,0,1)*4,bk=size/512*1.3*deep,size=size,rough=.92,two=True)
P2_=lambda col,rough=.35,coat=.35,**k:Skin(col,rough=rough,coat=coat,two=True,**k)
# ------------------------------------------------ what the cafe has. every one stands on 0,0,0
def cake(n,s=1.):
    m=n.nest((0,0,0),(0,0,0),s); R=.60; tip=.34; wd=lambda r,g=0.,a0=22:[(0,tip+g*1.3)]+[((r+g)*math.sin(math.radians(a)),tip-(r+g)*math.cos(math.radians(a))) for a in np.linspace(-a0-g*20,a0+g*20,13)]
    m.put(prism(wd(R),0,.035),crumb('#6B3A1E')); m.put(prism(wd(R),.035,.165),crumb('#C98544')); m.put(prism(wd(R,.004),.165,.205),P2_('#FFF3DF',.5,.2)); m.put(prism(wd(R),.205,.325),crumb('#C98544')); m.put(prism(wd(R,.004),.325,.365),P2_('#FFF3DF',.5,.2)); m.put(prism(wd(R,.012),.365,.405),P2_('#8A3A0C',.12,.9))
    r=np.random.RandomState(4)      # the glaze runs over the edge
    for sd in (-1,1):
        for u in (.16,.33,.49,.66,.83): a=math.radians(22*sd); x,z=R*u*math.sin(a),tip-R*u*math.cos(a); l=.028+.042*r.rand(); m.put(ballm(1.,16).moved(sc=(.030,l,.022)),P2_('#8A3A0C',.12,.9),(x+.006*sd,.385-l*.55,z+.004))
    m.put(lathe([(1e-4,.0),(.085,.0),(.098,.022),(.080,.052),(.062,.058),(.066,.078),(.044,.106),(.030,.112),(.028,.130),(1e-4,.160)],32),P2_('#FFF6E8',.45,.25),(0,.402,-.06)); m.put(ballm(.050,24),P2_('#D01F3C',.10,1.),(.004,.560,-.052)); m.put(tube([(.004,.60,-.052),(.02,.65,-.045),(.05,.685,-.05)],.0045,6),P2_('#4E7A2C')); return m
def sandwich(n,s=1.):
    m=n.nest((0,0,0),(0,0,0),s); T_=lambda g=0.:[(-.45-g*1.5,.21+g),(.45+g*1.5,.21+g),(0,-.30-g*1.6)]; rd=lambda g=0.:_round(T_(g),.07)
    crust,cr=P2_('#C27B34',.55,.15),crumb('#F6DDB0',.30,.7)
    def half(y,o,sc=1.):
        q=m.nest(o,(0,0,0),sc)
        for y0 in (0,.225): q.put(prism(rd(),y0,y0+.088),cr); q.put(prism(rd(.006),y0+(.080 if y0 else -.004),y0+(.098 if y0 else .008)),crust)
        u=np.linspace(0,1,90); W_=[]
        for v in np.linspace(0,1,5): W_.append([(mix(-.49,.49,a),.108+.020*math.sin(a*44)*v+.012*math.sin(a*19+1)*v,.16+.085*v+.012*math.sin(a*31)*v) for a in u])
        q.put(grid(np.array(W_)),P2_('#73B23C',.45,.35)); q.put(grid(np.array(W_)+[0,.016,-.012]),P2_('#8CC653',.45,.35)); q.put(prism(rd(.018),.150,.172),P2_('#F8B93A',.35,.4)); [q.put(rodm(.105,.030,26,.008),P2_('#D8332B',.16,.8),(x,.176,.135)) for x in (-.24,0,.24)]; q.put(prism(rd(.010),.206,.226),P2_('#EE9A92',.4,.3))
    half(0,(0,0,.03)); half(0,(.015,.328,-.02),.94); m.put(rodm(.008,.50,10),P2_('#E8CFA0',.6,0),(0,.50,.04)); m.put(ballm(.040,20),P2_('#6E8F2A',.15,.8),(0,1.0,.04)); return m
def _round(p,r):
    o=[]; n=len(p)
    for i in range(n):
        a,b,c=[np.array(p[(i+j)%n],float) for j in (-1,0,1)]; u,v=(a-b)/np.linalg.norm(a-b),(c-b)/np.linalg.norm(c-b); p0,p1=b+u*r,b+v*r; o+=[tuple((1-t)**2*p0+2*t*(1-t)*b+t*t*p1) for t in np.linspace(0,1,7)]
    return o
def donut(n,s=1.,col='#F07FA6'):
    m=n.nest((0,0,0),(0,0,0),s); R,r=.255,.125; a=np.linspace(0,2*np.pi,72); v=np.linspace(0,2*np.pi,30); A,V_=np.meshgrid(a,v); m.put(grid(np.stack([(R+r*np.cos(V_))*np.cos(A),r*.86+r*.86*np.sin(V_),(R+r*np.cos(V_))*np.sin(A)],-1),None,False),P2_('#D7944A',.6,.15)); ed=.30+.16*np.sin(a*7)+.10*np.sin(a*4+1); v=np.linspace(0,1,14); A,U=np.meshgrid(a,v); lo=-ed[None]; hi=np.pi+ed[None]*.8; V_=lo+(hi-lo)*U; r2=r*1.075; m.put(grid(np.stack([(R+r2*np.cos(V_))*np.cos(A),r*.86+r2*.90*np.sin(V_),(R+r2*np.cos(V_))*np.sin(A)],-1)),P2_(col,.16,.9))
    q=np.random.RandomState(5); G_={}
    for i in range(64): b=q.rand()*6.283; e=.55+q.rand()*2.0; x,y,z=(R+r2*math.cos(e))*math.cos(b),r*.86+r2*.90*math.sin(e)+.004,(R+r2*math.cos(e))*math.sin(b); G_.setdefault(('#FFF6E8','#FFC23D','#2E62AE','#C9263E')[q.randint(4)],[]).append(rodm(.0068,.036,8,.003).moved((x,y,z),(90*q.rand()+45,q.rand()*360,90)))
    [m.put(merge(*L),P2_(c)) for c,L in G_.items()]; return m
def croissant(n,s=1.):
    m=n.nest((0,0,0),(0,0,0),s); L=[]
    for i,(u,k) in enumerate(zip(np.linspace(-1,1,9),(.30,.52,.76,.94,1.,.94,.76,.52,.30))): a=u*1.18; L.append(ballm(1.,26).moved((.36*math.sin(a),.135*k+.012,.22-.34*math.cos(a)+.02),(0,-math.degrees(a),8*(-1)**i),(.092+.012*k,.150*k,.158*k)))
    m.put(merge(*L),Skin('#D88F3C',img=np.clip((.70+.75*(tex.fb(512,sc=4,oc=5,seed=11,ax=.35,ay=3.)-.30))[...,None]*255,0,255).astype(np.uint8).repeat(3,-1),size=.5,rough=.32,coat=.55)); return m
def coffee(n,s=1.):
    m=n.nest((0,0,0),(0,0,0),s); m.put(lathe([(1e-4,0),(.150,0),(.158,.012),(.205,.50),(.212,.512),(.205,.52)],48),P2_(BLU,.5,.15)); m.put(lathe([(.1665,.13),(.1755,.13),(.1965,.36),(.187,.36)],48),P2_(CREAM,.8,0)); m.put(lathe([(.217,.505),(.224,.512),(.224,.540),(.212,.556),(.196,.560),(.190,.590),(.176,.598),(.160,.590),(1e-4,.586)],48),P2_('#FFFFFF',.35,.4)); d=disc_(m,.075,lambda cv:(cv.drawCircle(0,0,7.5,fill(AUB)),cv.drawPath(xform(cup_(),.9,.9,0,.3),stroke('#FFD98A',.55))),(0,.245,.1905),(-5,0,0)); return m
def juice(n,s=1.):
    m=n.nest((0,0,0),(0,0,0),s); m.put(lathe([(1e-4,.012),(.142,.012),(.150,.024),(.186,.400),(1e-4,.400)],48),Skin(img=_juice(),rough=.35,coat=.10,emit=.34,size=(1.17,.44))); r=np.random.RandomState(3); [m.put(box(.085,.085,.085,.014),glass('#FFF3D6',.42),(x,.372+.02*r.rand(),z),(20*r.rand(),90*r.rand(),24*r.rand())) for x,z in ((-.07,.05),(.06,.07),(.01,-.07),(-.09,-.06),(.10,-.03))]; m.put(lathe([(.148,.0),(.156,.0),(.168,.02),(.212,.500),(.206,.500)],56),glass('#FFFFFF',.16)); m.put(lathe([(.216,.492),(.222,.500),(.216,.516),(.200,.522)],56),P2_('#FFFFFF',.12,.9).but(al=.55,soft=True)); a=np.linspace(0,84,16); m.put(lathe([(.205*math.cos(math.radians(v)),.520+.135*math.sin(math.radians(v))) for v in a],56),glass('#FFFFFF',.17)); m.put(tube([(-.02,.10,.0),(.055,.62,.0),(.105,.985,.0)],.0165,14),P2_('#1B1420',.3,.5)); return m
_JU=[None]
def _juice():
    if _JU[0] is None: f=tex.fb(256,sc=4,oc=4,seed=3); y=np.linspace(0,1,256)[:,None]; c=(bgr('#F79A12')[None,None]*(1-y[...,None])+bgr('#E25404')[None,None]*y[...,None])*(.86+.28*f[...,None]); _JU[0]=np.clip(c,0,255).astype(np.uint8)
    return _JU[0]
def cup_():      # a small cup as a line, centimetres
    return one(cs_([(-2.6,-1.6),(2.0,-1.6),(1.8,1.4),(.9,2.4),(-1.5,2.4),(-2.4,1.4)],.45),(lambda p:(p.addArc(skia.Rect.MakeLTRB(1.2,-1.1,3.6,1.3),-80,190),p)[1])(skia.Path()),poly([(-3.0,3.2),(2.4,3.2)]),spline([(-1.5,-2.4),(-1.9,-3.1),(-1.3,-3.7),(-1.6,-4.4)],False,1.),spline([(-.2,-2.4),(-.6,-3.1),(0,-3.7),(-.3,-4.4)],False,1.),spline([(1.1,-2.4),(.7,-3.1),(1.3,-3.7),(1.,-4.4)],False,1.))
def cs_(p,k): return spline(p,True,k)
FOOD=dict(cake=cake,sandwich=sandwich,donut=donut,croissant=croissant,coffee=coffee,juice=juice)
def podium(r,h,col=CREAM,ring=True): return lathe([(1e-4,0),(r,0),(r+.012,.012),(r+.012,h-.02),(r,h-.004),(r-.02,h),(1e-4,h)],72)
def stand_(n,r,h,at=(0,0,0),col=CREAM,move=None):
    m=n.nest(at,(0,0,0),1.,move); m.put(podium(r,h),P2_(col,.42,.25)); m.put(lathe([(r+.012,h*.42),(r+.022,h*.42+.004),(r+.022,h*.42+.020),(r+.012,h*.42+.024)],72),gold('#E9B64E')); return m
# ------------------------------------------------ the room: a sweep of colour, waves with light behind them
def waves(S,z=-1.75,y0=.95,n=7):
    r=np.random.RandomState(2)
    for i in range(n):
        x=np.linspace(-3.4,3.4,150); ph=i*1.35; yy=y0+i*.50+.105*np.sin(x*1.75+ph)+.045*np.sin(x*3.1-ph*1.4); c=cmix('#FBDACD','#F0A9AE',i/(n-1)); zz=z-.03*i; hh=.62; v=np.linspace(0,1,5); P_=np.stack([np.repeat(x[None],5,0),yy[None]+hh*v[:,None],zz+.13*(1-v[:,None])**1.6+0*x[None]],-1); S.add(grid(P_[::-1]),P2_(c,.62,.08)); lo=np.stack([np.repeat(x[None],3,0),np.repeat(yy[None],3,0)-np.array([0,.006,0])[:,None],zz+.13-np.array([0,.03,.13])[:,None]+0*x[None]],-1); S.add(grid(lo),P2_(c,.6)); S.add(tube(np.c_[x,yy-.012,np.full_like(x,zz+.030)],.011,6),glow('#FFE0AE',2.3),shadow=False)
    [S.lamp((x,y0+j*1.02+.02,z+.34),'#FFD9A6',.42,1.05) for j in range(3) for x in (-.75,.75)]
def room(fill_=.44):
    S=World(F,env=around('#FFFAF6','#EFE2DA','#B79A90',.92,[((-.55,.72,.55),13,14,'#FFFFFF',3.4),((.85,.35,.5),8,16,'#FFE6CC',1.5)]),fill=fill_,shine=.80); S.add(wall(14,9),P2_('#F5C9BE',.8,0),(0,0,-1.95)); waves(S)
    a=np.linspace(0,np.pi/2,14); cv_=np.stack([np.stack([np.full(14,x),.42-.42*np.sin(a),-1.40-.42*np.cos(a)+0*a],-1) for x in np.linspace(-7,7,3)],1); S.add(grid(cv_),P2_('#F3BCB2',.55,.15)); S.add(floor(14,9),P2_('#F3BCB2',.50,.20),(0,0,3.1)); S.sun((.50,-.80,-.62),'#FFF6EC',1.70,.034,3.4); S.look=dict(vig=.10,bloom=.04,exp=.93,con=1.12); S.sway=(.003,.22); S.ao=(.28,.80); return S
def ride(n,M,at,rot=(0,0,0)): n.base=lambda t=None:(lambda Q:None if Q is None else _mul(Q,place_(at,rot,1.)))(M.base(t))
# ------------------------------------------------ the card: nine round windows and the tenth, the big one
CW,CH,RS,RB=1.30,2.18,.148,.245; POS=[(-.405+.405*(i%3),.425-.372*(i//3)) for i in range(9)]+[(0.,-.785)]
def _num(i): return lambda cv:(cv.drawCircle(0,0,40,fill('#3A1B2C')),cv.drawCircle(0,0,RS*100-1.3,stroke('#D9A24C',.45,.55)),cv.drawPath(tpath(str(i+1),UB,11.,0,3.9,'c'),fill('#E9B64E')))
def _gold(r,icon=1.): return lambda cv:(cv.drawCircle(0,0,r*100,skia.Paint(AntiAlias=True,Shader=lin((-r*70,-r*80),(r*70,r*80),['#FFE7A6','#F0BC52','#D8942C','#FBD98A'],[0,.38,.72,1]))),cv.drawCircle(0,0,r*88,stroke('#9A6218',.5,.8)),cv.drawCircle(0,0,r*81,stroke('#FFF0C4',.35,.8)),[cv.drawCircle(r*94*math.cos(a),r*94*math.sin(a),.34,fill('#9A6218',.6)) for a in np.linspace(0,2*np.pi,44,endpoint=False)],cv.drawPath(xform(cup_(),r*13.5*icon,r*13.5*icon,r*3.,r*6.),stroke('#7A430F',.95*r/RS*.9)))
def kard(S,move,flip,sat=lambda i,t:0.,him=True,fall=None):
    """flip(i,t) 0..1: how far window i has turned from its number to its stamp"""
    M=Nest(S,move=move); p=skia.Path(); p.addRRect(rr(-CW*50,-CH*50,CW*100,CH*100,11.)); M.put(box(CW,CH,.045,.022),P2_('#23101B',.34,.45),(0,-CH/2,-.0225)); M.put(box(CW+.012,CH+.012,.020,.010),gold('#E9B64E'),(0,-CH/2-.006,-.0225))
    def deco(cv): cv.drawRRect(rr(-CW*50+3.6,-CH*50+3.6,CW*100-7.2,CH*100-7.2,8.),stroke('#E9B64E',.42,.75)); cv.drawPath(tpath('MORLA',UB,17.5,0,-80.5,'c',.10),fill('#FFE7B4')); cv.drawPath(tpath('LOYALTY CARD',ON,6.6,0,-68.,'c',.34),fill('#F2B3BF'))
    face_(M,CW-.05,CH-.05,deco,(0,0,.0235),8.,'#23101B',.34,coat=.45)
    M.R=[]
    for i,(x,y) in enumerate(POS):
        r=RB if i==9 else RS; M.put(lathe([(r-.004,0),(r+.020,0),(r+.024,.006),(r+.022,.016),(r+.006,.022),(r-.004,.018)],72).moved(rot=(90,0,0)),gold('#E9B64E'),(x,y,.022)); g=M.put(lathe([(r+.026,.0),(r+.032,.0),(r+.032,.004),(r+.026,.004)],72).moved(rot=(90,0,0)),glow('#FFD27A',3.),(x,y,.0245),shadow=False); S.ticks.append(lit(g,lambda t,i=i:sat(i,t),.0)); g.tk=i
        S.ticks.append(lambda t,g=g,i=i:setattr(g,'on',g.on and sat(i,t)>.01))
        if i<9:
            f0=M.put(rodm(r-.004,.006,48).moved(rot=(90,0,0)),P2_('#1A0A14',.7,0),(x,y,.0235))
            D=M.nest(move=(lambda t,i=i,x=x,y=y:(lambda q:q if q is not None else ((x,y,.036),(0,180*flip(i,t),0),1.))(fall(i,t,x,y) if fall else None)) if not fall else (lambda t,i=i,x=x,y=y:fall(i,t,x,y))); D.put(rodm(r-.010,.014,48,.003).moved(rot=(90,0,0)),gold('#E9B64E'),(0,0,-.007)); disc_(D,r-.012,_num(i),(0,0,.0078)); disc_(D,r-.012,_gold(r-.012),(0,0,-.0078),(0,180,0),rough=.22,metal=.55,coat=.5)
            if fall: disc_(M,r-.010,_num(i),(x,y,.0302))
        else:
            D=M.nest(move=lambda t:((x,y,.036),(0,180*flip(9,t),0),1+.07*smooth((flip(9,t)-.5)/.5))); D.put(rodm(r-.010,.016,64,.003).moved(rot=(90,0,0)),gold('#E9B64E'),(0,0,-.008))
            if him: h=D.put(card(2*r-.026,2*r-.026),Skin(img=np.zeros((8,8,4),np.uint8),cut=True,emit=1.,rough=.35),(0,0,.0090),shadow=False); h.show=lambda f:h.skin.paint(rund_(f,1.55))
            else: disc_(D,r-.013,lambda cv:(cv.drawCircle(0,0,40,fill('#3A1B2C')),cv.drawCircle(0,0,RB*100-1.8,stroke('#D9A24C',.5,.6)),cv.drawPath(tpath('10',UB,16.,0,5.6,'c'),fill('#E9B64E'))),(0,0,.0090))
            disc_(D,r-.013,lambda cv:(cv.drawCircle(0,0,40,skia.Paint(AntiAlias=True,Shader=lin((0,-24),(0,24),['#F5820C','#E25404']))),cv.drawCircle(0,0,RB*100-2.4,stroke('#FFF2E4',.6,.95)),cv.drawPath(tpath('FREE',UB,14.2,0,5.0,'c',.02),fill('#FFFFFF'))),(0,0,-.0090),(0,180,0),emit=.25,rough=.3)
    return M
def rund_(f,z,n=420,cy=.42):
    """a round piece of the footage around the face"""
    fx,fy=F.face; r=W/2/z; k=n/(2*r); a=cv2.warpAffine(f,np.float32([[k,0,n/2-fx*k],[0,k,n*cy-fy*k]]),(n,n),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if n not in _RM: y,x=np.mgrid[0:n,0:n]+.5; _RM[n]=(np.clip(n/2-1-np.hypot(x-n/2,y-n/2)+.5,0,1)*255).astype(np.uint8)
    return np.ascontiguousarray(np.dstack([a,_RM[n]]))
_RM={}
# ------------------------------------------------ the turn of this film: the next picture opens in a circle, out of a thing that is round
def rund(at,col='#FFF2E4',edge=11.):
    e=bez(.50,.02,.40,1.)
    def f(A,B,k):
        A,B=np.asarray(A),np.asarray(B); X,Y=at; R=max(math.hypot(a-X,b-Y) for a in (0,W) for b in (0,H))+90; r=R*e(clamp(k)); y,x=_grid2(); d=np.hypot(x-X,y-Y); m=np.clip(r-d+.5,0,1)[...,None]; g=np.clip(edge-np.abs(d-r-edge*.5)+.5,0,1)*np.clip(r/40.,0,1); s=np.exp(-np.maximum(d-r,0)/60.)*(d>r)*.30*np.clip(r/80.,0,1); o=A.astype(np.float32)*(1-s[...,None])*(1-m)+B.astype(np.float32)*m; g=g[...,None]; return cv2.convertScaleAbs(o*(1-g)+bgr(col)*g)
    return f
_G2=[None]
def _grid2():
    if _G2[0] is None: _G2[0]=np.mgrid[0:H,0:W].astype(np.float32)
    return _G2[0]
# ------------------------------------------------ 1  you come, you buy: for five dollars or more
def shop_():
    S=room(); T=Nest(S,move=lambda t:((0,0,0),(0,-20+11.*(t-1.),0),1.)); T.put(podium(.78,.20),P2_(CREAM,.42,.25)); T.put(lathe([(.792,.085),(.802,.089),(.802,.105),(.792,.109)],72),gold('#E9B64E')); a=T.nest((-.36,.20,.16),(0,26,0),1.); juice(a,1.16); b=T.nest((.33,.20,.24),(0,-14,0),1.); cake(b,.98); c=T.nest((.10,.20,-.38),(0,-6,0),1.); sandwich(c,.92)
    y=lambda t,t0,d:1.62*(1-P(t,t0,d,EASY)); n=Nest(S,move=lambda t:((-.14,1.26-y(t,2.30,1.25)*1.35,-1.02),(-3,0,0),1.) if t>2.2 else None); g=Sword(S,'$5',h=.60,font=UB,depth=.16,skin=P2_(ORA,.22,.7),how='still'); g.base=lambda t=None:n.base(t); n2=Nest(S,move=lambda t:((.62,1.40-y(t,2.85,1.15)*1.4,-1.0),(-3,0,0),1.) if t>2.75 else None); g2=Sword(S,'+',h=.34,font=UB,depth=.14,skin=P2_('#FFF2E4',.25,.6),how='still'); g2.base=lambda t=None:n2.base(t)
    A=Eye((.10,1.62,6.10),(0,1.00,0),29,0,6.1,.006); A1=Eye((-.06,1.46,5.40),(0,.98,0),29,0,5.4,.006); S.path=Trip(A,(.7,3.9,A1,dict(ease=SOFT))); return S
# ------------------------------------------------ 2  one stamp, ten windows, nine stamps, and the tenth is free
def pose(t): k=P(t,8.20,2.05,EASY); return ((0,mix(.52,1.36,k)+.30*math.sin(math.pi*k),mix(.02,.10,k)),(mix(-62,-3,k),2.2*math.sin(t*.55)*k,0),1.)
T1=6.78
def press(t):      # the stamp in the space of the card
    x,y=POS[0]; a=P(t,3.95,1.65,EASY); b=P(t,5.95,.85,SLOW); c=P(t,7.15,.75,SLOW); d=P(t,7.75,1.25,bez(.45,.0,.75,.7)); z=mix(1.25,.46,a)-.445*b+.42*c+.8*d
    if t<3.7 or t>9.05: return None
    return (x+.95*(1-a)+1.35*d,y+.42*(1-a)+.30*d,.030+z),(90+14*(1-a)-10*d,0,-12*(1-a)+14*d),1.
def flips(i,t):
    if i==0: return 0. if t<T1 else 1.
    if i<9: return P(t,11.62+(i-1)*.285,.80,SLOW)
    return P(t,14.62,1.05,EASY)
def sats(i,t):
    u=9.92+.115*i; return .95*(P(t,u,.28,SLOW)-P(t,u+.42,.75,SOFT))+(.9*(P(t,11.70+(i-1)*.285,.35,SOFT)-P(t,12.35+(i-1)*.285,.9,SOFT)) if 0<i<9 else 0.)+(.95*(P(t,7.1,.4,SOFT)-P(t,8.3,.9,SOFT)) if i==0 else 0.)+(P(t,15.1,.5,SOFT) if i==9 else 0.)
def stamp_(S,M):
    n=M.nest(move=press); n.put(lathe([(1e-4,0),(.128,0),(.132,.006),(.132,.036),(.120,.046),(1e-4,.046)],48),P2_('#2A0F1E',.5,.2)); n.put(lathe([(.150,.040),(.158,.046),(.158,.082),(.148,.094),(1e-4,.096)],56),gold('#E9B64E')); n.put(lathe([(1e-4,.09),(.074,.09),(.062,.12),(.046,.19),(.042,.27),(.056,.33),(.092,.385),(.110,.445),(.098,.510),(.060,.548),(1e-4,.560)],56),wood('#B9713A','#6E3A18',.5,seed=4,gloss=.8)); return n
def card_():
    S=room(); stand_(S_(S),.80,.16); M=kard(S,pose,flips,sats); stamp_(S,M); A=Eye((.0,2.95,4.75),(0,.62,.02),30,0,5.2,.006); A1=Eye((0,2.80,4.45),(0,.62,.02),30,0,5.0,.006); C=Eye((.0,1.50,6.05),(0,1.36,0),30,0,6.05,.004); C1=Eye((.0,1.44,5.70),(0,1.34,0),30,0,5.7,.004); S.path=Trip(A,(3.4,4.6,A1,dict(ease=SOFT)),(8.05,2.25,C,dict(ease=EASY)),(10.4,6.2,C1,dict(ease=SOFT))); return S
def S_(S): return Nest(S)
# ------------------------------------------------ 3  anything you like: they pass, one is yours
ORDER=('donut','sandwich','cake','coffee','croissant','juice')
def choose():
    S=room(); turn=lambda t:-14+134*bez(.30,.05,.45,1.)(clamp((t-22.0)/4.35)); T=Nest(S,move=lambda t:((0,0,0),(0,-turn(t),0),1.)); T.put(podium(1.16,.14),P2_('#FFF2E4',.42,.25)); T.put(lathe([(1.172,.055),(1.182,.059),(1.182,.075),(1.172,.079)],96),gold('#E9B64E')); up=lambda t:P(t,26.05,1.35,EASY)
    for i,k in enumerate(ORDER):
        a=math.radians(60*i); R=.80; hi=lambda t,i=i:(P(t,22.55,.6,SOFT)-P(t,23.45,.8,SOFT) if i==0 else P(t,23.20,.6,SOFT)-P(t,24.2,.8,SOFT) if i==1 else 0.); h0=.20; q=T.nest(move=lambda t,i=i,a=a,hi=hi:((R*math.sin(a),.14+(.27*up(t) if i==2 else -.075*up(t)),R*math.cos(a)),(0,60*i,0),1.+.13*hi(t)+(.12*up(t) if i==2 else -.06*up(t)))); q.put(lathe([(1e-4,-.62),(.285,-.62),(.285,h0-.02),(.275,h0-.004),(.255,h0),(1e-4,h0)],56),P2_(('#F2B3BF','#FFC23D','#E8540A','#F7D9B8','#F2B3BF','#A9CFE8')[i],.42,.25)); f=q.nest((0,h0,0),(0,{'donut':10,'croissant':-20}.get(k,0),0),1.); FOOD[k](f,dict(cake=.60,sandwich=.52,donut=.78,croissant=.70,coffee=.72,juice=.68)[k])
        if i==2:      # its price turns round; a small flag says whose it is
            pr=q.nest(move=lambda t:((-.17,h0+.085,.330),(-8,180*P(t,28.00,1.0,EASY),0),1.)); pr.put(rodm(.115,.014,48,.003).moved(rot=(90,0,0)),gold('#E9B64E'),(0,0,-.007)); disc_(pr,.110,lambda cv:(cv.drawCircle(0,0,20,fill(AUB)),cv.drawPath(tpath('$5',UB,9.2,0,3.3,'c'),fill('#FFE7B4'))),(0,0,.0078)); disc_(pr,.110,lambda cv:(cv.drawCircle(0,0,20,fill(ORA)),cv.drawCircle(0,0,9.8,stroke('#FFF2E4',.4)),cv.drawPath(tpath('FREE',UB,6.1,0,2.2,'c'),fill('#FFFFFF'))),(0,0,-.0078),(0,180,0),emit=.2)
            fl=q.nest(move=lambda t:((.15,h0+.24,-.02),(0,0,-6),P(t,29.02,.75,EASY)+1e-3) if t>29.0 else None); fl.put(rodm(.006,.52,10),P2_('#FFF2E4')); face_(fl,.40,.17,lambda cv:(cv.drawPath(tpath('GAAR',UB,5.6,0,-1.2,'c'),fill('#FFFFFF')),cv.drawPath(tpath('KAAGA',UB,5.6,0,5.6,'c'),fill('#FFE7B4'))),(.205,.43,0),10.,'#C9263E',.4).skin.two=1
    # the round window with the footage
    zc=(0,2.42,-1.50); r=.86; S.add(lathe([(r-.01,0),(r+.075,0),(r+.085,.012),(r+.085,.10),(r+.06,.125),(r+.015,.125),(r-.01,.09)],96).moved(rot=(90,0,0)),P2_('#FFF2E4',.35,.35),(zc[0],zc[1],zc[2]-.02)); S.add(lathe([(r+.012,.0),(r+.020,.0),(r+.020,.010),(r+.012,.010)],96).moved(rot=(90,0,0)),gold('#E9B64E'),(zc[0],zc[1],zc[2]+.106)); h=S.add(card(2*r,2*r),Skin(img=np.zeros((8,8,4),np.uint8),cut=True,emit=1.,rough=.4),(zc[0],zc[1],zc[2]+.02),shadow=False); h.show=lambda f:h.skin.paint(rund_(f,1.12,760,.44))
    S.lamps[0 if S.lamps[0]['kind']==0 else [q['kind'] for q in S.lamps].index(0)]['dim']=lambda t:1-.42*up(t); p=S.spot((.9,4.2,3.2),(0,.95,.80),22,'#FFF0D8',4.2,.6,.10,7.); p['dim']=lambda t:up(t); A=Eye((0,2.30,7.60),(0,1.42,0),29,0,7.2,.006); A1=Eye((0,2.16,6.90),(0,1.44,0),29,0,6.4,.006); S.path=Trip(A,(21.9,4.4,Eye.mix(A,A1,.45),dict(ease=SOFT)),(26.2,4.4,A1,dict(ease=SOFT))); return S
# ------------------------------------------------ 4  keep it: if it is lost, the nine windows are empty again
def lose():
    def fall(i,t,x,y):
        j=(4,0,8,2,6,1,7,3,5).index(i); u=t-(34.42+j*.095)
        if u<0: return (x,y,.036),(0,180,0),1.
        if u>2.2: return None
        return (x+.10*math.sin(i*2.)*u,y-.5*3.1*u*u,.036+.34*(1-math.exp(-2.4*u))),(-60*u*(1 if i%2 else -1)*.6,180+70*u*math.sin(i*1.7),40*u*math.cos(i*3.)),1.
    S=room(); stand_(S_(S),.80,.16); sat=lambda i,t:(.8*(P(t,33.25+.05*i,.5,SOFT)-P(t,34.1,.5,SOFT)) if i<9 else 0.)+(.95*P(t,35.55,.6,SOFT) if i==0 else 0.); kard(S,lambda t:((0,1.36,.10),(-3,2.4*math.sin(t*.55+1),-1.6*P(t,34.35,.8,SOFT)*(1-P(t,35.4,.9,SOFT))),1.),lambda i,t:0.,sat,him=False,fall=fall); [q for q in S.lamps if q['kind']==0][0]['dim']=lambda t:1-.30*P(t,34.35,.8,SOFT)*(1-P(t,35.45,.8,SOFT)); A=Eye((.10,1.50,6.05),(0,1.36,0),30,0,6.05,.004); A1=Eye((-.05,1.44,5.60),(0,1.34,0),30,0,5.6,.004); S.path=Trip(A,(32.6,4.2,A1,dict(ease=SOFT))); return S
# ------------------------------------------------ 5  the last stamp
def seal():
    S=World(F,env=around('#FFF6F0','#F0D8C8','#8A6A5A',1.0,[((-.5,.7,.6),14,18,'#FFFFFF',3.2),((.8,.2,.6),9,20,'#FFE6CC',1.6)]),fill=.6,shine=1.); S.screen(3.2,at=(0,4.0,0),emit=1.); S.sun((.45,-.7,-.7),'#FFF3E6',1.7,.03,3.,at=(0,3.,0)); S.look=dict(vig=.0,bloom=.03,exp=1.,con=1.); S.sway=(0.,.2); r=.275; n=Nest(S,move=lambda t:((0,2.925,.16),(0,-96*(1-P(t,38.62,1.35,EASY)),0),.9+.1*P(t,38.6,1.3,EASY)) if t>38.6 else None); n.put(lathe([(1e-4,-.018),(r-.006,-.018),(r,-.012),(r,.012),(r-.006,.018),(1e-4,.018)],96).moved(rot=(90,0,0)),gold('#E9B64E'))
    def d(cv): _gold(r-.012,.0001)(cv); cv.drawPath(tpath('MORLA',UB,8.3,0,2.4,'c',.04),fill('#6A360C')); cv.drawPath(xform(cup_(),1.75,1.75,.5,-9.0),stroke('#6A360C',.50)); cv.drawPath(tpath('MORE TO COME',ON,3.5,0,9.2,'c',.14),fill('#6A360C')); cv.drawLine(-6,13.4,6,13.4,stroke('#6A360C',.35))
    disc_(n,r-.012,d,(0,0,.0190),rough=.24,metal=.5,coat=.5); S.path=Trip(S.front()); return S
# ------------------------------------------------ the film
CUP=(912,1300); HAND=(560,1250)
F.shoot(shop_,.80,5.05,lambda t:1660,wet=(rund(CUP),None),turn=1.20,into=1.15,soak=rund((560,560)))
F.shoot(card_,5.05,17.05,lambda t:1700,wet=(None,rund((540,1415))),turn=1.20)
F.shoot(choose,21.75,31.15,lambda t:1700,wet=(rund(HAND),rund((540,560))),turn=1.20)
F.shoot(lose,32.45,37.35,lambda t:1700,wet=(rund(HAND),rund((540,1415))),turn=1.20)
F.shoot(seal,38.5,F.dur+1,lambda t:1790 if t>38.9 else 1560,wet=(lambda A,B,k:cv2.addWeighted(np.ascontiguousarray(A),1-smooth(k),np.ascontiguousarray(B),smooth(k),0),None),turn=.8)
F.say(['Mar kasta oo aad [Morla]','timaaddo','oo aad wax ka iibsato',"lacag le'eg [$5]*2 ama ka badan,",'waxaad heli doontaa','hal [istaambo]','oo laguugu [dhufanayo]','kaarkaaga.','Istaambona waxaa','ku sawiran','[10] istaambo.','Eeh, [9] istaambo','markaad $5*2 wax ka badan','aad ku iibsatid,','marka [tobanaad]','waxay noqon doontaa _free.','That means, waxaad heli kartaa','any [item] oo markaas','aad u [baahan] tahay','ama aad jeceshahay,','haduu [sandwich] ha ahaado,','ma taqaana,','[macmacaanka,]','[sandwich-ka,]','wax walba oo markaas','aad [jeceshahay,]','hal mid ka mid ah','ayaa lagu siin doonaa','for _free, oo','gaar [kaaga] ah.','Saas darteed marka','xigta aad timaaddo','ha [iloobin] in aad qaadato','loyalty card-kaaga.','Sidoo kale na','kaarkaaga [ilaasho,]','haduu kaa [dhumo]','waxay noqon doontaa dib','aad u soo [bilaabi] doontaa.','Soo [dhowaada]','macaamiisheenna.','_Morla, _more _to _come.'])
if __name__=='__main__': F.main()
