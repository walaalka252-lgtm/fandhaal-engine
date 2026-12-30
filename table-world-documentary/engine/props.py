# props.py - small things that lie on the table; each world gets a few, no film uses one twice
from base import *
import tools3d as TL
def mats(M):
    a=M.add; a('pbrass',(.58,.38,.13),.24,.40); a('psteel',(.50,.51,.53),.22,.50); a('pblack',(.014,.014,.016),.30,.06); a('pglass',(.10,.13,.13),.04,.12); a('pwood',(.16,.085,.040),.42,.05); a('pwax',(.42,.022,.020),.32,.05); a('pivory',(.62,.56,.44),.45,.05); a('ppage',(.66,.60,.47),.9,.03); a('pcover',(.12,.022,.020),.45,.05); a('pcover2',(.022,.045,.060),.45,.05); a('pcover3',(.050,.060,.028),.5,.05); a('pcandle',(.78,.72,.58),.5,.04,em=(.10,.055,.02)); a('pflame',(0,0,0),1.,0,em=(9.,5.4,2.2)); a('pcup',(.62,.60,.55),.18,.06); a('ptea',(.10,.036,.012),.06,.05); a('pgold',(.62,.40,.10),.26,.45); a('prope',(.34,.25,.14),.9,.03); a('pchalk',(.80,.80,.77),.95,.03); a('pframe',(.20,.11,.055),.5,.05); a('pgreen',(.03,.12,.07),.25,.06); a('psand',(.55,.42,.24),.9,.03)
R_=lambda y: rotY(y)
def P_(p,yaw): r=R_(yaw); return lambda a: tuple(r@np.array(a,float)+np.array(p,float))
def compass(g,p,yaw,r):
    q=P_(p,yaw); g.lathe([[0,0],[1.0,0],[1.06,.05],[1.06,.26],[1.0,.30],[.93,.30],[.92,.20],[0,.20]],'pbrass',p,44); g.lathe([[0,.205],[.90,.205]],'pivory',p,40,cap=False)
    for k in range(16): a=k*np.pi/8; L=.20 if k%4==0 else .10; g.raw([q((np.sin(a+s*.016)*d,.212,np.cos(a+s*.016)*d)) for s,d in ((-1,.86),(1,.86),(1,.86-L),(-1,.86-L))],[[0,1,2],[0,2,3]],'pblack',n=[[0,1,0]]*4)
    a=float(r.uniform(0,6)); [g.raw([q((np.sin(a+o)*.66,.24,np.cos(a+o)*.66)),q((np.cos(a)*.07,.24,-np.sin(a)*.07)),q((-np.cos(a)*.07,.24,np.sin(a)*.07))],[[0,1,2],[2,1,0]],m,n=[[0,1,0]]*3) for o,m in ((0,'pwax'),(np.pi,'pblack'))]; g.lathe([[.05,.21],[.05,.27],[0,.28]],'pbrass',p,12); g.lathe([[.18,.05],[.24,.10],[.24,.20],[.18,.25]],'pbrass',q((0,0,-1.24)),14,cap=False)
def magnifier(g,p,yaw,r):
    q=P_(p,yaw); th=np.linspace(0,2*np.pi,49); g.tube([q((1.05*np.sin(t),.13,1.05*np.cos(t))) for t in th],.085,'pbrass',10); g.lathe([[0,.15],[.5,.145],[.98,.12],[.98,.10],[.5,.085],[0,.08]],'pglass',p,40,cap=False); g.tube([q((0,.13,1.12)),q((0,.13,1.42))],.06,'pbrass',10); g.tube([q((0,.13,1.42)),q((0,.14,1.7)),q((0,.14,2.7)),q((0,.13,3.0))],[.09,.13,.15,.09],'pblack',14)
def ruler(g,p,yaw,r):
    q=P_(p,yaw); rr=R_(yaw); g.box(6.2,.05,.62,'pivory',p[0],p[1]+.03,p[2],rr)
    for k in range(61): L=.26 if k%10==0 else .18 if k%5==0 else .10; c=q((-3.0+k*.1,.057,-.31+L/2)); g.box(.012,.004,L,'pblack',*c,rr)
def books(g,p,yaw,r):
    y=0
    for k in range(int(r.integers(2,4))):
        w,h,d=r.uniform(2.6,3.4),r.uniform(.36,.62),r.uniform(1.9,2.4); a=yaw+r.uniform(-.25,.25); rr=R_(a); c=['pcover','pcover2','pcover3'][(k+int(p[0]*7))%3]; g.box(w,h,d,'ppage',p[0],p[1]+y+h/2,p[2],rr); [g.box(w+.12,.05,d+.12,c,p[0],p[1]+y+s,p[2],rr) for s in (.02,h-.01)]; o=rr@np.array([-w/2-.03,0,0]); g.box(.08,h+.02,d+.12,c,p[0]+o[0],p[1]+y+h/2,p[2]+o[2],rr); y+=h+.05
def coins(g,p,yaw,r):
    for k in range(9): x,z=(r.uniform(-1,1),r.uniform(-.8,.8)) if k>4 else (.15*np.sin(k),.1*np.cos(k*2)); y=.02+(k*.085 if k<=4 else 0); m='pgold' if r.random()<.6 else 'psteel'; g.lathe([[0,.075],[.25,.072],[.27,.080],[.30,.078],[.31,.06],[.31,.01],[.30,0]],m,(p[0]+x,p[1]+y,p[2]+z),26)
def key(g,p,yaw,r):
    q=P_(p,yaw); th=np.linspace(0,2*np.pi,29); g.tube([q((.34*np.sin(t),.10,.26*np.cos(t))) for t in th],.055,'pbrass',9); g.tube([q((0,.10,.28)),q((0,.10,1.75))],.065,'pbrass',10); [g.box(.30,.10,.10,'pbrass',*q((.17,.10,z)),R_(yaw)) for z in (1.42,1.62)]; g.lathe([[.10,-.05],[.12,0],[.10,.05]],'pbrass',q((0,.10,.40)),12,rotX(np.pi/2))
def candle(g,p,yaw,r): g.lathe([[0,.02],[.95,.03],[1.02,.10],[.98,.13],[.35,.08],[.30,.14],[.30,.34],[.26,.36],[0,.36]],'pbrass',p,36); g.lathe([[.21,.30],[.21,1.55],[.19,1.62],[.10,1.60],[0,1.58]],'pcandle',p,24); g.tube([(p[0],p[1]+1.56,p[2]),(p[0]+.01,p[1]+1.70,p[2])],.014,'pblack',6); g.lathe([[0,1.66],[.045,1.72],[.062,1.80],[.045,1.93],[.018,2.04],[0,2.10]],'pflame',p,14,cap=False)
def cup(g,p,yaw,r):
    q=P_(p,yaw); g.lathe([[0,.02],[1.15,.05],[1.45,.18],[1.5,.24],[1.44,.23],[1.05,.10],[0,.08]],'pcup',p,44); g.lathe([[.45,.10],[.52,.16],[.80,.50],[.88,.95],[.90,1.08],[.85,1.08],[.81,.90]],'pcup',p,44,cap=False); g.lathe([[0,.92],[.83,.92]],'ptea',p,36); g.tube([q((.84+.36*np.sin(t),.64+.27*np.cos(t),0)) for t in np.linspace(.15,np.pi-.15,14)],.062,'pcup',8)
def hourglass(g,p,yaw,r):
    q=P_(p,yaw); [g.lathe([[0,y],[.62,y],[.66,y+.04],[.66,y+.10],[.60,y+.14],[0,y+.14]],'pwood',p,28) for y in (0,1.86)]; g.lathe([[.44,.14],[.50,.40],[.46,.70],[.20,.92],[.05,1.0],[.20,1.08],[.46,1.30],[.50,1.60],[.44,1.86]],'pglass',p,30,cap=False); g.lathe([[0,.15],[.42,.16],[.40,.36],[.18,.55],[0,.62]],'psand',p,24,cap=False); [g.tube([q((.55*np.cos(a),.12,.55*np.sin(a))),q((.55*np.cos(a),1.9,.55*np.sin(a)))],.045,'pbrass',8) for a in (.5,2.6,4.7)]
def glasses(g,p,yaw,r):
    q=P_(p,yaw); th=np.linspace(0,2*np.pi,33)
    for s in (-1,1): g.tube([q((s*.62+.46*np.sin(t),.10+.02*np.cos(t),.40*np.cos(t))) for t in th],.030,'pblack',8); g.tube([q((s*1.07,.10,0)),q((s*1.10,.10,-.6)),q((s*.72,.09,-1.9)),q((s*.60,.06,-2.1))],.026,'pblack',7)
    g.tube([q((-.17,.12,0)),q((0,.17,.03)),q((.17,.12,0))],.028,'pblack',7)
def rope(g,p,yaw,r):
    for k in range(4): th=np.linspace(0,2*np.pi,40); R=.95-.05*k; g.tube(np.stack([p[0]+R*np.cos(th)+.02*np.sin(5*th+k),p[1]+.10+.16*k+0*th,p[2]+R*np.sin(th)],1),.095,'prope',8)
    q=P_(p,yaw); g.tube([q((.9,.10,0)),q((1.5,.10,.4)),q((2.2,.09,.3)),q((2.9,.08,.8))],.09,'prope',8)
def opener(g,p,yaw,r): q=P_(p,yaw); g.tube([q((0,.09,0)),q((0,.10,.9))],[.09,.075],'pblack',12); g.lathe([[.02,0],[.13,.03],[.13,.08],[.02,.11]],'pbrass',q((0,.09,.90)),14,R_(yaw)@rotX(np.pi/2)); V=[q((x,y,z)) for x,y,z in ((-.13,.07,1.0),(.13,.07,1.0),(.11,.06,2.4),(0,.05,3.0),(-.11,.06,2.4),(0,.12,1.0),(0,.10,2.4))]; g.raw(V,[[0,4,6],[0,6,5],[4,3,6],[1,5,6],[1,6,2],[2,6,3]],'psteel')
def stampblock(g,p,yaw,r): rr=R_(yaw); g.box(1.5,.16,.85,'pblack',p[0],p[1]+.08,p[2],rr); g.box(1.6,.30,.95,'pwood',p[0],p[1]+.31,p[2],rr); g.lathe([[.16,.45],[.14,.75],[.24,1.0],[.30,1.22],[.24,1.42],[0,1.50]],'pwood',p,22)
def envelope(g,p,yaw,r): rr=R_(yaw); q=P_(p,yaw); g.box(3.3,.035,2.0,'ppage',p[0],p[1]+.02,p[2],rr); V=[q(a) for a in ((-1.65,.040,-1.0),(1.65,.040,-1.0),(0,.075,.25))]; g.raw(V,[[0,2,1]],'pivory',n=[[0,1,0]]*3); seal(g,q((0,.06,.18)),yaw,r)
def seal(g,p,yaw,r):
    th=np.linspace(0,2*np.pi,30,endpoint=False); k=1+.09*np.sin(3*th+1)+.05*np.sin(7*th); X=np.array([np.stack([p[0]+.36*k*f*np.cos(th),np.full(30,p[1]+y),p[2]+.36*k*f*np.sin(th)],-1) for f,y in ((1.,0),(1.04,.03),(.98,.075),(.74,.085),(.70,.055),(.02,.055))]); g.grid(X,'pwax',closed=True)
PROPS=dict(compass=(compass,1.4),magnifier=(magnifier,2.1),ruler=(ruler,3.2),books=(books,2.0),coins=(coins,1.2),key=(key,1.3),candle=(candle,1.2),cup=(cup,1.6),hourglass=(hourglass,.9),glasses=(glasses,1.5),rope=(rope,1.9),opener=(opener,1.8),stampblock=(stampblock,1.1),envelope=(envelope,1.9))
def pawn(g,p,mat,s=1.): g.lathe([[a*s,b*s] for a,b in ((0,0),(.30,0),(.32,.05),(.30,.10),(.20,.15),(.13,.34),(.10,.50),(.17,.54),(.17,.58),(.09,.62),(.16,.70),(.19,.80),(.16,.91),(.08,.97),(0,.985))],mat,p,28,cap=False)
def ball(g,p,mat,s=1.): e=np.linspace(-np.pi/2,np.pi/2,14); g.lathe([[.34*s*np.cos(a)+1e-4,.34*s*(1+np.sin(a))] for a in e],mat,p,26,cap=False)
def clip_(g,p,yaw,s=1.):   # a paper clip
    q=P_(p,yaw); L=[(-.16,.0),(-.16,.62),(-.08,.72),(.08,.72),(.16,.62),(.16,-.25),(.09,-.33),(-.02,-.33),(-.09,-.25),(-.09,.48),(-.04,.55),(.04,.55),(.09,.48),(.09,-.05)]; g.tube([q((x*s*1.5,.045,z*s*1.5)) for x,z in L],.026*s,'psteel',7)
