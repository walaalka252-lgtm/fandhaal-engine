"""Things of a cafe and small helpers for a World (from the loyalty card film)"""
from .kit import *; from .kit import _mul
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
def ride(n,M,at,rot=(0,0,0),sc=1.): n.base=lambda t=None:(lambda Q:None if Q is None else _mul(Q,place_(at,rot,sc)))(M.base(t))
