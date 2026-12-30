# classic.py - big things already modelled: ocean liner, quay with cranes and warehouses, tug, motor car, office, lifeboat, iceberg, flags
import numpy as np, cv2
from scene import *
from people import merge
FPS=24
def mats(M):
    a=M.add
    a('hull',(.012,.0135,.015),.34,.05,type=4); a('boot',(.10,.018,.014),.6); a('white',(.52,.50,.45),.6,type=4); a('white2',(.60,.585,.53),.6); a('buff',(.50,.27,.075),.55); a('black',(.012,.012,.012),.5)
    a('deck',(.23,.155,.09),.75,type=2,p=(.55,0,0,0)); a('recess',(.05,.04,.03),.9); a('glow',(.1,.07,.04),.9,em=(.15,.085,.034))
    a('win',(.02,.02,.02),.3,em=(1.05,.62,.26),type=9,p=(.31,0,0,0)); a('port',(.02,.02,.02),.3,em=(1.25,.72,.30),type=9,p=(.23,0,0,0)); a('windark',(.012,.014,.016),.15,.06)
    a('wood',(.17,.095,.05),.6,type=2,p=(.16,0,0,0)); a('woodz',(.17,.095,.05),.6,type=2,p=(.16,1,0,0)); a('iron',(.018,.018,.019),.45,.05); a('rope',(.24,.18,.11),.9); a('brass',(.45,.28,.09),.35,.3)
    a('stone',(.150,.138,.120),.72,.035,type=1,p=(.80,0,0,0)); a('coping',(.19,.178,.16),.8); a('wall',(.085,.075,.064),.9,type=5); a('wall2',(.11,.092,.075),.9,type=5); a('roof',(.035,.037,.040),.8,type=6,p=(.42,0,0,0)); a('trim',(.13,.12,.105),.8)
    a('crate',(.21,.135,.075),.8,type=2,p=(.19,0,0,0)); a('leather',(.15,.058,.026),.45,.05); a('leather2',(.075,.04,.024),.5,.05); a('water',(.055,.085,.090),.1,type=3); a('lampglass',(.1,.1,.1),.5,em=(22,14.5,7.5),type=9); a('canvas',(.45,.43,.38),.9)
    a('plaster',(.30,.225,.15),.92,type=5); a('wains',(.085,.045,.023),.5,type=2,p=(.42,0,0,0)); a('floorw',(.10,.052,.027),.5,.05,type=2,p=(.19,1,0,0)); a('desk',(.105,.052,.026),.42,.05,type=2,p=(.24,0,0,0)); a('dark',(.03,.02,.013),.6); a('paper',(.62,.56,.44),.9,type=7,p=(24,0,0,0)); a('blank',(.62,.56,.44),.9); a('book1',(.12,.03,.022),.7); a('book2',(.025,.04,.06),.7); a('book3',(.10,.085,.05),.7); a('book4',(.045,.042,.038),.7)
    a('winglass',(.1,.1,.1),.5,em=(1.05,1.08,1.02),type=9); a('green',(.02,.09,.05),.35,.05); a('ceil',(.17,.14,.10),.95)
    return M
def bd(x):  # deck half-breadth
    b=np.full_like(x,14.); m=x>58; b[m]=14*np.sqrt(np.clip(1-((x[m]-58)/76.)**2.0,0,1)); m=x<-96; b[m]=14*np.sqrt(np.clip(1-((-96-x[m])/38.)**2.3,0,1)); return b
def bw(x):
    b=np.full_like(x,13.9); m=x>30; b[m]=13.9*np.clip(1-((x[m]-30)/101.)**1.9,0,1); m=x<-62; b[m]=13.9*np.clip(1-((-62-x[m])/62.)**2.0,0,1); return b
def yd(x):
    y=np.full_like(x,14.); m=x>30; y[m]+=2.8*((x[m]-30)/104)**2; m=x<-50; y[m]+=1.7*((-50-x[m])/84)**2; return y
def ymin(x): return np.where(x<-119,10.2*np.clip((-119-np.asarray(x,float))/15,0,1)**1.2,-99.)
def hsec(x,y):
    """half breadth of the hull at length x and height y (arrays)"""
    x=np.asarray(x,float); y=np.asarray(y,float); D=yd(x); t=np.clip(y/D,0,1); t=t*t*(3-2*t)*.75+t*.25; z=bw(x)*(1-t)+bd(x)*t; z=np.where(y<0,z*np.clip((y+8)/8,0,1)**.3,z)
    w=np.clip((-104-x)/17,0,1); w=w*w*(3-2*w); y0=np.maximum(ymin(x),0); q=np.clip((y-y0)/np.maximum(D-y0,.1),0,1); b=bd(x)*np.sqrt(np.clip(1-(1-q)**2.3,0,1)); return z*(1-w)+np.where(y<0,z,b)*w
def hullz(x,y):
    """half breadth of the hull as it is really built (straight plates between 13 rows), so rims and glass lie on the plating"""
    x=np.atleast_1d(np.asarray(x,float)); y=np.broadcast_to(np.asarray(y,float),x.shape); h=yd(x)-1.85; f=np.clip((y-.9)/h*12,0,11.999); i=np.floor(f); yl=np.maximum(.9+h*i/12,ymin(x)); yh=np.maximum(.9+h*(i+1)/12,ymin(x)); u=np.clip((y-yl)/np.maximum(yh-yl,1e-3),0,1); return np.where(y<.9,hsec(x,y),hsec(x,yl)*(1-u)+hsec(x,yh)*u)
def ship(g,lit=1.,detail=1,rng=None):
    rng=rng or np.random.default_rng(3)
    xs=np.concatenate([np.linspace(-134,-96,34),np.linspace(-92,56,30),np.linspace(60,134,34)]); D=yd(xs)
    for lo,hi,mat,n in ((-6,.9,'boot',4),(.9,None,'hull',12)):
        for sd in (1,-1):
            rows=[]
            for i in range(n+1):
                f=i/n; y=(lo+(hi-lo)*f)*np.ones_like(xs) if hi is not None else lo+(D-.95-lo)*f
                y=np.maximum(y,ymin(xs)); z=hsec(xs,y); z=np.where(y<=ymin(xs)+1e-6,0,z); rows.append(np.stack([xs,y,sd*z],-1))
            g.grid(np.array(rows),mat)
    g.box(5.2,7.6,.42,'boot',-124.2,-2.4,0); g.box(.7,8.4,.6,'boot',-121.2,-3.2,0); g.box(1.0,1.2,.5,'hull',-122.2,1.6,0)
    for sd in (1,-1):   # white strake on top of the hull + thin gold line
        z=bd(xs); g.grid(np.array([np.stack([xs,D-.95,sd*(z+.02)],-1),np.stack([xs,D+.25,sd*(z+.04)],-1)]),'white'); g.grid(np.array([np.stack([xs,D-1.18,sd*(z*.998+.05)],-1),np.stack([xs,D-.98,sd*(z*.999+.05)],-1)]),'buff')
    z=bd(xs); g.grid(np.array([np.stack([xs,D+.05,-z],-1),np.stack([xs,D+.05,z],-1)]),'deck')
    # portholes
    def ports(y,x0,x1,dx,r,p):
        for x in np.arange(x0,x1,dx):
            for sd in (1,-1):
                z0=float(hullz(x,y)[0]); z1=float(hullz(x+.3,y)[0]); z2=float(hullz(x,y+.3)[0]); a=np.linspace(0,2*np.pi,8,endpoint=False); X=x+r*np.cos(a); Y=y+r*np.sin(a); Z=sd*(z0+(z1-z0)/.3*(X-x)+(z2-z0)/.3*(Y-y)+.05)
                g.raw(np.stack([X,Y,Z],-1),[[0,k,k+1] for k in range(1,7)],'port' if rng.random()<p*lit else 'windark')
    ports(4.3,-104,112,3.2,.30,.55); ports(7.1,-112,116,3.2,.31,.7); ports(9.8,-116,120,3.2,.31,.72); ports(12.0,-118,122,3.2,.30,.5)
    # superstructure
    def house(x0,x1,y0,y1,hz,mat='white',nose=5.,tail=2.):
        n=10; th=np.linspace(-np.pi/2,np.pi/2,n); fr=np.stack([x1-nose+nose*np.cos(th),hz*np.sin(th)],-1); bk=np.stack([x0+tail-tail*np.cos(th[::-1]),hz*np.sin(th[::-1])],-1); ring=np.concatenate([fr,bk]); R=np.vstack([ring,ring[:1]])
        g.grid(np.array([np.stack([R[:,0],np.full(len(R),y0),R[:,1]],-1),np.stack([R[:,0],np.full(len(R),y1),R[:,1]],-1)]),mat,smooth=False)
        c=ring.mean(0); g.raw(np.vstack([np.stack([ring[:,0],np.full(len(ring),y1),ring[:,1]],-1),[[c[0],y1,c[1]]]]),[[j,(j+1)%len(ring),len(ring)] for j in range(len(ring))],'deck')
    def wins(x0,x1,dx,y,z,w,h,p,mat='win'):
        for x in np.arange(x0,x1,dx):
            for sd in (1,-1):
                m=mat if rng.random()<p*lit else 'windark'; g.quad((x-w/2,y-h/2,sd*z),(x+w/2,y-h/2,sd*z),(x+w/2,y+h/2,sd*z),(x-w/2,y+h/2,sd*z),m)
    house(-101,83,14.0,17.3,13.98,nose=9); wins(-97,74,2.3,15.75,14.02,.95,1.25,.62)
    house(-96,80,17.3,17.42,13.7,'white2',nose=9); house(-94,72,17.4,20.5,10.2,'recess',nose=6)      # promenade recess
    for sd in (1,-1):
        g.quad((-93,17.5,sd*10.24),(70,17.5,sd*10.24),(70,20.4,sd*10.24),(-93,20.4,sd*10.24),'glow'); g.box(170,.95,.08,'white2',-9,17.95,sd*13.6); g.box(170,.4,.12,'white2',-9,20.35,sd*13.6)
        for x in np.arange(-93,76,3.0): g.box(.22,2.6,.14,'white2',x,19.1,sd*13.6)
    wins(-91,70,2.6,18.95,10.3,1.1,1.5,.8)
    house(-97,81,20.5,20.72,13.9,'white2',nose=9)    # boat deck slab
    for x0,x1,hz,h in ((52,79,8.6,3.1),(8,44,7.8,2.9),(-24,2,7.8,2.9),(-52,-32,7.2,2.9),(-90,-60,8.4,3.0)):
        house(x0,x1,20.7,20.7+h,hz,'white2',nose=2.5); wins(x0+2.5,x1-3,2.4,22.3,hz+.04,.85,1.1,.6); g.box(x1-x0-4,.5,hz*1.2,'white',(x0+x1)/2,20.7+h+.25,0)
    g.box(4.6,2.7,27.4,'white2',76.5,22.1,0); [g.quad((78.85,21.9,z),(78.85,21.9,z+1.5),(78.85,23.1,z+1.5),(78.85,23.1,z),'win' if rng.random()<.6*lit else 'windark') for z in np.arange(-12.6,11.5,2.05)]
    g.box(4.8,.25,28.2,'deck',76.5,23.55,0)
    # forecastle and poop
    for x0,x1 in ((94,127),(-130,-106)):
        q=np.linspace(x0,x1,14); hb=bd(q)*.93; y0=yd(q); top=y0+2.5
        for sd in (1,-1): g.grid(np.array([np.stack([q,y0,sd*hb],-1),np.stack([q,top,sd*hb],-1)]),'white')
        g.grid(np.array([np.stack([q,top,-hb],-1),np.stack([q,top,hb],-1)]),'deck'); g.quad((q[0],y0[0],-hb[0]),(q[0],y0[0],hb[0]),(q[0],top[0],hb[0]),(q[0],top[0],-hb[0]),'white'); g.quad((q[-1],y0[-1],-hb[-1]),(q[-1],y0[-1],hb[-1]),(q[-1],top[-1],hb[-1]),(q[-1],top[-1],-hb[-1]),'white')
        for sd in (1,-1):
            for f in (.55,1.05): g.tube(np.stack([q,top+f,sd*hb*.98],-1),.035,'white2',4)
            for a,b,c in zip(q[::1],top[::1],hb[::1]): g.box(.07,1.05,.07,'white2',a,b+.52,sd*c*.98)
    for x,h,y in ((86,1.2,15),(98,1.0,18.6),(-103,1.2,15.2)): g.box(5,h,6,'canvas',x,y+h/2,0)
    for x,sd in ((88,1),(88,-1),(-100,1),(-100,-1)): g.cyl(.35,.45,3.6,'buff',x,16.3,sd*8,10); g.tube([(x,18,sd*8),(x-7,22,sd*9)],.16,'buff',5)
    # railings on the boat deck
    for sd in (1,-1):
        for f in (.5,1.05): g.tube([(x,20.72+f,sd*13.75) for x in np.linspace(-95,72,20)],.035,'white2',4)
        for x in np.arange(-95,73,2.4): g.box(.07,1.05,.07,'white2',x,21.25,sd*13.75)
    # lifeboats on davits
    for i in range(8):
        x=-78+i*16+(4 if i>3 else 0)
        for sd in (1,-1): lifeboat(g,(x,22.35,sd*12.2)); [g.tube([(x+dx,20.7,sd*11.2),(x+dx,23.2,sd*11.2),(x+dx,24.5,sd*11.6),(x+dx,25.0,sd*12.4)],.11,'white2',5) for dx in (-3.9,3.9)]
    # funnels
    for x in (-58,-28,2,32):
        r=rotZ(.105); g.lathe([[3.75,-.2],[3.72,14.6],[3.72,14.65]],'buff',(x,24.2,0),28,r,1.0,.82,cap=False); g.lathe([[3.75,14.6],[3.75,18.6],[3.95,18.7],[3.95,18.95],[3.4,19.0]],'black',(x,24.2,0),28,r,1.0,.82,cap=False); g.lathe([[4.3,-.9],[4.3,.4],[3.8,.5]],'white2',(x,24.2,0),28,r,1.0,.84,cap=False)
        T=lambda p: np.array(p,float)@r.T+np.array([x,24.2,0]); g.tube([T((3.95,0,0)),T((3.95,17.5,0))],.2,'buff',6); g.tube([T((-3.95,0,0)),T((-3.95,16.5,0))],.2,'buff',6)
        for sd in (1,-1):
            for dx in (-9,8): g.tube([T((0,16.4,sd*3.0)),np.array([x+dx,20.8,sd*12.8])],.035,'iron',4)
    for i,(x,sd,h) in enumerate([(-44,1,3),(-44,-1,3),(-14,1,2.6),(-14,-1,2.6),(17,1,2.8),(17,-1,2.8),(46,1,3.2),(46,-1,3.2),(-66,1,2.4),(-66,-1,2.4)]):
        g.cyl(.45,.5,h,'white2',x,23.6+h/2,sd*4.6,12); g.lathe([[.45,0],[.6,.5],[.95,1.0],[.95,1.15]],'white2',(x,23.6+h,sd*4.6),12,rotZ(-1.25))
    # masts and rigging
    for x,y0,y1,lean in ((104,14,61,-3.),(-112,14,55,-2.5)):
        g.tube([(x+lean*f,y0+(y1-y0)*f,0) for f in np.linspace(0,1,6)],np.linspace(.62,.22,6),'buff',10)
        for sd in (1,-1):
            for dx in (-7,-3.5,0): g.tube([(x+lean*.72,y0+(y1-y0)*.72,0),(x+dx,y0+1,sd*float(bd(np.array([x+dx]))[0])*.95)],.04,'iron',4)
        g.tube([(x+lean*.9,y0+(y1-y0)*.9,0),(132 if x>0 else -133,17.5,0)],.045,'iron',4)
    g.cyl(1.1,1.0,1.3,'white2',103,40,0,12)
    for z in (-1.2,-.4,.4,1.2): g.tube([(101-f*(101+114.5),59.5-f*5-9*np.sin(np.pi*f)*.5,z) for f in np.linspace(0,1,14)],.03,'iron',4)
def lifeboat(g,p,L=9.,cover=True):
    u=np.linspace(-1,1,13); w=1.35*np.sqrt(np.clip(1-np.abs(u)**2.6,0,1)); rows=[]
    for f in np.linspace(0,1,6): rows.append(np.stack([u*L/2*(.93+.07*f),-.55+1.15*f+.28*np.abs(u)**2.5*f,w*np.sin(f*np.pi/2)**.7],-1))
    R=np.array(rows)
    for sd in (1,-1): g.grid(R*np.array([1,1,sd])+np.array(p),'white2')
    top=R[-1]; g.grid(np.array([top*[1,1,-1],top*[1,0,-.5]+[0,1,0]*np.array([.0,.72+.12,.0]),top*[1,0,.5]+[0,1,0]*np.array([.0,.84,.0]),top])+np.array(p),'canvas' if cover else 'wood')
def lamp(g,x,z,head=(0,-2.0),h=6.2,y=3.):
    g.lathe([[.34,0],[.34,.18],[.2,.32],[.16,1.0],[.13,1.1],[.085,1.25],[.07,h+.35]],'iron',(x,y,z),10); dx,dz=head; n=8
    g.tube([(x+dx*f,y+h+.3+.45*np.sin(np.pi*f*.55),z+dz*f) for f in np.linspace(0,1,n)],.045,'iron',6); hy=y+h+.3+.45*np.sin(np.pi*.55)
    g.lathe([[.42,-.42],[.16,-.2],[.10,0],[.05,.05]],'iron',(x+dx,hy,z+dz),14,cap=False); g.lathe([[.001,-.47],[.17,-.40],[.2,-.3]],'lampglass',(x+dx,hy,z+dz),10,cap=False); return np.array([x+dx,hy-.40,z+dz])
def crate(g,x,z,w,h,d,ry=0,y=3.,mat='crate'):
    r=rotY(ry); g.box(w,h,d,mat,x,y+h/2,z,r)
    for sx in (-1,1):
        for sz in (-1,1): g.box(.09,h+.03,.09,mat,*(r@np.array([sx*(w/2-.03),0,sz*(d/2-.03)])+np.array([x,y+h/2,z])),r)
    for sy in (0,1):
        for sz in (-1,1): g.box(w+.03,.10,.05,mat,*(r@np.array([0,(sy-.5)*(h-.12),sz*(d/2+.01)])+np.array([x,y+h/2,z])),r)
def trunk(g,x,z,w,h,d,ry=0,y=3.,mat='leather'):
    r=rotY(ry); g.box(w,h,d,mat,x,y+h/2,z,r)
    for f in (-.33,.33): g.box(.05,h+.02,d+.02,'leather2',*(r@np.array([f*w,0,0])+np.array([x,y+h/2,z])),r)
    g.box(w*.18,.035,.03,'leather2',x,y+h+.05,z,r); [g.box(.05,.05,.03,'brass',*(r@np.array([f*w,h*.2,d/2+.01])+np.array([x,y+h/2,z])),r) for f in (-.33,.33)]
def warehouse(g,x,z,w=40,h=12,d=18,y=3.,lit=(.25,),rng=None,mat='wall'):
    rng=rng or np.random.default_rng(int(abs(x))+5); g.box(w,h,d,mat,x,y+h/2,z); r=5.4; o=.7; Y=y+h
    for sd in (1,-1): g.quad((x-w/2-o,Y-.3,z+sd*(d/2+o)),(x+w/2+o,Y-.3,z+sd*(d/2+o)),(x+w/2+o,Y+r,z),(x-w/2-o,Y+r,z),'roof')
    for sx in (-1,1): g.raw([(x+sx*w/2,Y,z-d/2),(x+sx*w/2,Y,z+d/2),(x+sx*w/2,Y+r-.3,z)],[[0,1,2]],mat); g.box(.35,.35,2*(d/2+o)/np.cos(np.arctan(r/(d/2+o)))*0+.35,'trim',x+sx*w/2,Y+r,z)
    g.box(w+.3,.35,.25,'trim',x,Y-.35,z-d/2-.05); g.box(w+.2,.5,.2,'trim',x,y+.25,z-d/2-.05)
    for k in range(3): g.box(1.5,3.2,1.5,mat,x-w/2+6+k*13,Y+r-1.2,z+1.5)
    n=7
    for i in range(n):
        cx=x-w/2+(i+.5)*w/n
        if i%3==1: g.box(3.6,5.0,.12,'dark',cx,y+2.5,z-d/2-.04); g.box(4.1,.3,.25,'trim',cx,y+5.15,z-d/2-.06)
        else: _win(g,cx,y+3.4,z-d/2-.03,1.5,2.3,rng.random()<lit[0])
        _win(g,cx,y+8.8,z-d/2-.03,1.5,2.1,rng.random()<lit[0])
    for sx in (-1,1):
        for k in range(3): _winx(g,x+sx*(w/2+.03),y+8.2,z-d/2+(k+.5)*d/3,1.4,2.1,rng.random()<lit[0]*.8)
def _win(g,x,y,z,w,h,on):
    g.quad((x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z),'win' if on else 'windark'); [g.box(.06,h,.06,'dark',x+dx,y,z-.03) for dx in (0,)]; [g.box(w,.06,.06,'dark',x,y+dy,z-.03) for dy in (-h/6,h/6)]; g.box(w+.35,.16,.2,'trim',x,y-h/2-.08,z-.06)
def _winx(g,x,y,z,w,h,on):
    g.quad((x,y-h/2,z-w/2),(x,y-h/2,z+w/2),(x,y+h/2,z+w/2),(x,y+h/2,z-w/2),'win' if on else 'windark'); g.box(.06,h,.06,'dark',x,y,z); [g.box(.06,.06,w,'dark',x,y+dy,z) for dy in (-h/6,h/6)]
def quay(g,lamps,water=True,gang=True,wh=True,seed=4,crates=True):
    if water: g.quad((-3000,0,3000),(3000,0,3000),(3000,0,-3000),(-3000,0,-3000),'water')
    g.quad((-300,3,20.6),(300,3,20.6),(300,3,84),(-300,3,84),'stone'); g.box(600,.5,.9,'coping',0,2.80,20.35); g.box(600,4.2,.5,'wall',0,.75,20.4)
    for z in (24.2,25.7): g.box(600,.03,.09,'iron',0,3.005,z)
    for i in range(25):
        x=-272+i*24; g.lathe([[.30,0],[.30,.08],[.21,.16],[.20,.55],[.33,.66],[.34,.78],[.22,.86],[.02,.88]],'iron',(x,3,21.6),14,cap=False)
    heads=[lamp(g,x,z,h) for x,z,h in lamps]
    if wh:
        for i in range(7): warehouse(g,-280+i*80,72+0*i,rng=np.random.default_rng(20+i),mat='wall' if i%2 else 'wall2')
    if gang:
        a=np.array([-20.,3.15,22.0]); b=np.array([-20.,13.6,13.4]); d=(b-a)/np.linalg.norm(b-a); L_=np.linalg.norm(b-a); up=np.cross([1,0,0],d)*-1; up=up if up[1]>0 else -up; R=np.stack([[1,0,0],up,d],1); c=(a+b)/2
        g.box(2.0,.14,L_,'woodz',*c,R)
        for k in range(24): g.box(1.9,.05,.07,'wood',*(a+d*(k+.5)*L_/24+up*.09),R)
        for sx in (-1,1):
            for h in (.55,1.05): g.tube([a+np.array([sx*.95,0,0])+up*h,b+np.array([sx*.95,0,0])+up*h],.035,'rope' if h<1 else 'wood',5)
            for k in range(9): g.box(.06,1.05,.06,'wood',*(a+d*(k+.3)*L_/8.8+up*.55+np.array([sx*.95,0,0])),R)
        g.quad((-21.3,13.4,14.06),(-18.7,13.4,14.06),(-18.7,16.4,14.06),(-21.3,16.4,14.06),'glow')
    if crates:
        rng=np.random.default_rng(seed)
        for x,z in ((-96,34.5),(-71,36),(-30,33.5),(6,35),(28,38),(52,33),(-118,37),(84,36),(-6,41),(-58,44)):
            n=rng.integers(2,5)
            for k in range(n):
                w=rng.uniform(.9,1.5); h=rng.uniform(.7,1.15); crate(g,x+rng.uniform(-1.4,1.4),z+rng.uniform(-1.1,1.1),w,h,rng.uniform(.8,1.2),rng.uniform(-.4,.4))
            if rng.random()<.6: crate(g,x+.1,z+.1,1.0,.8,.9,rng.uniform(-.4,.4),y=4.02)
    return heads
def mooring(g,pts):
    for (bx,sx,sy) in pts:
        a=np.array([bx,3.6,21.6]); b=np.array([sx,sy,float(hullz(sx,sy)[0])]); g.tube([a+(b-a)*f+np.array([0,-1.5*np.sin(np.pi*f),0]) for f in np.linspace(0,1,14)],.055,'rope',6)

def tug(M):
    """harbour tug, 26 m, bow towards +x, water line at y=0; returned as finished arrays"""
    g=Geo(M); xs=np.linspace(-13,13,27); b=3.25*np.sqrt(np.clip(1-np.abs(xs/13.25)**2.7,0,1)); top=1.5+1.15*np.clip(xs/13,0,1)**2+.35*np.clip(-xs/13,0,1)**2
    for lo,hi,mat in ((-1.6,.35,'boot'),(.35,None,'hull')):
        for sd in (1,-1):
            rows=[]
            for f in np.linspace(0,1,5): y=(lo+(hi-lo)*f)*np.ones_like(xs) if hi is not None else lo+(top-lo)*f; k=.80+.20*np.clip(y/2.,0,1); rows.append(np.stack([xs,y,sd*b*k],-1))
            g.grid(np.array(rows),mat)
    g.grid(np.array([np.stack([xs,top-.35,-b*.97],-1),np.stack([xs,top-.35,b*.97],-1)]),'deck')
    for sd in (1,-1): g.tube(np.stack([xs,top+.02,sd*b],-1),.11,'rope',6)
    for x in np.arange(-10,11,2.5):
        for sd in (1,-1): z=float(np.interp(x,xs,b)); y=float(np.interp(x,xs,top)); th=np.linspace(0,2*np.pi,11); g.tube(np.stack([x+.36*np.cos(th),y-.55+.36*np.sin(th),sd*(z+.10)+0*th],-1),.10,'rope',5)
    g.box(9.5,2.0,3.3,'white2',-1.2,2.35,0); g.box(9.9,.14,3.7,'deck',-1.2,3.42,0); g.box(2.8,2.1,2.7,'wood',3.0,4.5,0); g.box(3.2,.14,3.1,'white2',3.0,5.62,0)
    for sd in (1,-1): [g.box(.62,.62,.05,'windark',x,2.55,sd*1.67) for x in (-4.6,-3.0,-1.4,.2,1.8)]; [g.box(.75,.8,.05,'windark',x,4.8,sd*1.37) for x in (2.35,3.55)]
    [g.box(.05,.8,.7,'windark',4.43,4.8,z) for z in (-.85,0,.85)]
    g.lathe([[.85,0],[.82,4.4],[.82,4.45]],'buff',(-1.4,3.4,0),20,rotZ(.06)); g.lathe([[.85,4.4],[.85,5.7],[.92,5.75],[.92,5.95],[.7,6.0]],'black',(-1.4,3.4,0),20,rotZ(.06),cap=False); g.tube([(6.8,2,0),(6.6,9.6,0)],.08,'buff',6); g.tube([(-10.6,2,0),(-10.8,6.4,0)],.06,'buff',6); g.box(.5,1.0,.9,'iron',-7.4,2.0,0)
    for sd in (1,-1): g.lathe([[.18,0],[.22,.5],[.40,.8],[.40,.9]],'white2',(.9,3.4,sd*1.1),10,rotY(0))
    return g.pack()
def place(q,pos,yaw=0.,roll=0.):
    r=rotY(yaw)@rotX(roll); return [(q[0]@r.T+np.asarray(pos,float)).astype(np.float32),(q[1]@r.T).astype(np.float32)]+q[2:]
def lacq(M):
    a=M.add
    if 'lacq' in M.n: return
    a('lacq',(.070,.0070,.0060),.14,.13); a('lacqb',(.0045,.0048,.0055),.13,.15); a('lacqg',(.004,.018,.013),.14,.13); a('brassp',(.62,.36,.10),.20,.45); a('tyre',(.20,.19,.17),.8,.04); a('spoke',(.33,.20,.085),.45,.05); a('seat',(.050,.018,.010),.34,.05); a('glassd',(.010,.013,.015),.05,.14); a('hood',(.016,.015,.014),.34,.08); a('rad',(.05,.045,.035),.35,.12); a('gold',(.62,.40,.12),.35,.25); a('flagb',(.012,.022,.10),.8); a('flagr',(.34,.018,.016),.8); a('flagw',(.60,.58,.53),.8); a('horse',(.075,.036,.018),.38,.05); a('mane',(.015,.012,.010),.6)
def _wheel(g,x,z,r=.43,w=.075,n=12):
    th=np.linspace(0,2*np.pi,37); c=np.array([x,r,z]); ring=lambda R: c+np.stack([0*th,R*np.sin(th),R*np.cos(th)],-1)
    g.tube(ring(r-w*.5),w*.5,'tyre',10); g.tube(ring(r-w-.012),.021,'spoke',8)
    for k in range(n): a=2*np.pi*(k+.5)/n; d=np.array([0,np.sin(a),np.cos(a)]); g.tube([c+d*.07,c+d*(r-w-.02)],[.021,.014],'spoke',6)
    s=np.sign(x); g.lathe([[.001,-.055],[.095,-.05],[.095,.02],[.055,.05],[.050,.10],[.001,.108]],'brassp',tuple(c),18,rotZ(-s*np.pi/2),cap=False)
def _rib(g,pts,w,mat,x,th=.014,crown=.022):   # mudguard: a curved, slightly domed ribbon in the y-z plane, centred on x
    p=np.asarray(pts,float); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); n=np.stack([-t[:,1],t[:,0]],-1); n=np.where((n[:,1:]*0+n[:,:1]*0+1)>0,n,n); u=np.linspace(-1,1,7); X=[]
    for i in range(len(p)): h=crown*(1-u**2); X.append(np.stack([x+u*w/2,p[i,1]+h*0+h,np.full(7,p[i,0])],-1))
    X=np.array(X); g.grid(X,mat); g.grid(X-np.array([0,th,0]),mat)
    for k in (0,-1): g.tube(X[:,k]-np.array([0,th/2,0]),.010,mat,6)
def motorcar(M,body='lacq'):
    """landaulet, about 4.2 m long, front towards +z"""
    lacq(M); g=Geo(M); zf,zr=1.42,-1.40
    for x in (-.70,.70): _wheel(g,x,zf); _wheel(g,x,zr)
    for x in (-.42,.42): g.box(.07,.11,3.7,'lacqb',x,.60,-.02)
    for z in (zf,zr): g.tube([(-.70,.43,z),(.70,.43,z)],.035,'iron',8)
    # bonnet with louvres, radiator in brass
    ys=[(.66,.27),(.86,.30),(1.02,.27),(1.10,.16),(1.12,0)]
    def sec(k): return [(-.0-w*k,y) for y,w in ys]+[(w*k,y) for y,w in ys[::-1][1:]]
    R=[]
    for z,k,dy in ((1.62,.93,-.02),(1.60,.98,0),(1.1,1.03,.02),(.62,1.10,.05)): R.append([(x,y+dy,z) for x,y in sec(k)])
    g.grid(np.array(R),body)
    for sx in (-1,1): [g.box(.012,.17,.012,'lacqb',sx*.318,.88,.80+.07*q) for q in range(8)]
    g.box(.56,.50,.10,'rad',0,.86,1.68); [g.box(.60,.045,.13,'brassp',0,y,1.68) for y in (.61,1.115)]; [g.box(.05,.52,.13,'brassp',sx*.29,.86,1.68) for sx in (-1,1)]; g.lathe([[.055,0],[.055,.05],[.028,.06],[.028,.10],[.001,.11]],'brassp',(0,1.13,1.68),14); [g.box(.006,.46,.004,'iron',x,.86,1.733) for x in np.linspace(-.24,.24,13)]
    # dash, windscreen, steering wheel, seats
    g.box(1.10,.46,.05,'lacqb',0,1.02,.58); g.box(1.12,.03,.09,'brassp',0,1.26,.58)
    for sx in (-1,1): g.box(.030,.62,.030,'brassp',sx*.54,1.57,.56); 
    g.box(1.10,.028,.030,'brassp',0,1.88,.56); g.box(1.10,.022,.024,'brassp',0,1.56,.56); g.box(1.05,.58,.008,'glassd',0,1.57,.56)
    th=np.linspace(0,2*np.pi,25); c=np.array([.28,1.30,.24]); a=rotX(-.95); g.tube([c+a@np.array([.19*np.cos(t),.0,.19*np.sin(t)]) for t in th],.013,'hood',8); g.tube([c,c+a@np.array([0,-.62,0])],.016,'brassp',8); [g.tube([c-a@np.array([.18*np.cos(t),0,.18*np.sin(t)]),c+a@np.array([.18*np.cos(t),0,.18*np.sin(t)])],.008,'brassp',5) for t in (.3,1.6)]
    g.box(1.14,.30,.55,body,0,.82,-.02); g.box(1.08,.13,.52,'seat',0,1.03,-.02); g.box(1.10,.46,.14,'seat',0,1.30,-.27,rotX(-.10)); g.box(1.16,.06,1.1,'lacqb',0,.66,.12)
    # closed cabin with curved lower panel, windows, roof carried forward over the driver
    yy=[.62,.74,.90,1.08,1.24,1.26]; wd=[.52,.62,.675,.695,.70,.70]; z0,z1=-1.72,-.34; R=[]
    for y,w in zip(yy,wd): f=(w-.52)/.18; R.append([(-w,y,z1),(-w,y,z0+.18),(-w*.93,y,z0+.05-.05*f),(-w*.75,y,z0-.02-.05*f),(0,y,z0-.03-.06*f),(w*.75,y,z0-.02-.05*f),(w*.93,y,z0+.05-.05*f),(w,y,z0+.18),(w,y,z1)])
    g.grid(np.array(R),body); g.quad((-.70,.62,z1),(.70,.62,z1),(.70,1.26,z1),(-.70,1.26,z1),body)
    for sx in (-1,1):
        for z in (z1-.02,-.80,-1.22,z0+.16): g.box(.045,.80,.06,'lacqb',sx*.69,1.64,z)
        g.box(.03,.05,1.36,'lacqb',sx*.70,1.27,(z0+z1)/2+.02); g.box(.012,.70,.40,'glassd',sx*.685,1.63,-.57); g.box(.012,.70,.36,'glassd',sx*.685,1.63,-1.01); g.box(.012,.70,.30,'hood',sx*.688,1.63,-1.40); g.box(.010,.012,1.30,'gold',sx*.708,1.20,(z0+z1)/2+.02); g.box(.010,.60,.012,'gold',sx*.704,.95,-.36); g.box(.010,.60,.012,'gold',sx*.704,.95,-.82); g.box(.03,.025,.10,'brassp',sx*.72,1.12,-.76)
        g.tube([(sx*.62,2.02,-.30),(sx*.60,1.96,.50)],.015,'lacqb',6); g.tube([(sx*.56,1.90,.56),(sx*.60,2.02,.60)],.012,'brassp',6)
    g.quad((-.66,1.28,z1+.02),(.66,1.28,z1+.02),(.66,1.98,z1+.02),(-.66,1.98,z1+.02),'glassd'); g.box(1.30,.72,.05,'hood',0,1.62,z0+.08)
    u=np.linspace(-1,1,9); R=[]
    for z,e in ((z0-.02,-.03),(z0+.10,0),(-.9,.015),(-.2,.01),(.62,-.01),(.68,-.04)): R.append([(x*.74,2.03+e+.055*(1-x*x),z) for x in u])
    R=np.array(R); g.grid(R,'hood'); g.grid(R-np.array([0,.045,0]),'hood'); [g.tube(R[:,k]-np.array([0,.02,0]),.024,'lacqb',6) for k in (0,-1)]; [g.tube(R[k]-np.array([0,.02,0]),.022,'lacqb',6) for k in (0,-1)]
    # mudguards and running boards
    for sx in (-1,1):
        t=np.linspace(-.35,np.pi*.92,16); f=[(zf+.55*np.cos(a),.43+.55*np.sin(a)) for a in t]; f+= [(.72,.50),(.60,.42)]; _rib(g,f,.27,'lacqb',sx*.72)
        t=np.linspace(.18,np.pi*1.02,16); f=[(zr-.55*np.cos(a),.43+.55*np.sin(a)) for a in t[::-1]]; _rib(g,f+[( -.72,.50),(-.62,.42)] if f[-1][0]>f[0][0] else [(-.62,.42),(-.72,.50)]+f[::-1][::-1],.27,'lacqb',sx*.72)
        g.box(.27,.035,1.36,'lacqb',sx*.74,.395,.0); g.box(.28,.012,1.36,'brassp',sx*.745,.372,.0); g.box(.24,.20,.42,'lacqb',sx*.74,.52,.10); g.box(.03,.04,.06,'brassp',sx*.87,.55,.10)
    # lamps
    for sx in (-1,1):
        g.lathe([[.001,-.16],[.07,-.15],[.115,-.08],[.128,.0],[.138,.055],[.140,.070],[.128,.075]],'brassp',(sx*.36,.90,1.80),24,rotX(np.pi/2),cap=False); g.lathe([[.127,.066],[.09,.082],[.001,.090]],'lampc',(sx*.36,.90,1.80),20,rotX(np.pi/2),cap=False); g.tube([(sx*.36,.58,1.72),(sx*.36,.78,1.80)],.016,'brassp',7); g.lathe([[.045,.0],[.03,.05],[.03,.08],[.045,.09],[.001,.10]],'brassp',(sx*.36,1.02,1.76),12)
        g.box(.13,.17,.13,'brassp',sx*.66,1.28,.66); g.box(.09,.11,.135,'lampc',sx*.66,1.28,.665); g.lathe([[.085,0],[.05,.05],[.03,.06],[.03,.10],[.001,.11]],'brassp',(sx*.66,1.365,.66),12)
    g.tube([(-.36,.60,1.78),(.36,.60,1.78)],.018,'brassp',7); th=np.linspace(0,2*np.pi,33); [g.tube(np.stack([np.full(33,.86),.80+.36*np.sin(th),.42+.36*np.cos(th)],-1),.05,'tyre',10)]; g.lathe([[.012,0],[.035,.06],[.06,.09]],'brassp',(.60,1.10,.30),12,rotX(np.pi/2)); return g.pack()
def axisx(a): return rotX(a)
def nameplate(g,txt,mat,fn,h=.5,font=cv2.FONT_HERSHEY_TRIPLEX,res=34,lift=.06):
    """letters as thin gold strips; fn(u,v) -> 3D point for u along the word and v up, both in metres from its middle"""
    s=res/22.; (w,hh),b=cv2.getTextSize(txt,font,s,2); im=np.zeros((hh+8,w+8),np.uint8); cv2.putText(im,txt,(4,hh+3),font,s,255,2,cv2.LINE_AA); im=im>110; k=h/hh; H,W=im.shape; V=[];T=[]
    for r in range(H):
        e=np.flatnonzero(np.diff(np.r_[0,im[r].astype(int),0]))
        for a,b_ in zip(e[::2],e[1::2]):
            n=max(1,int(np.ceil((b_-a)*k/.30)))
            for q in range(n):
                u0=(a+(b_-a)*q/n-W/2)*k; u1=(a+(b_-a)*(q+1)/n-W/2)*k; v0=(H/2-r-1)*k; v1=(H/2-r)*k; c=len(V); V+=[fn(u0,v0),fn(u1,v0),fn(u1,v1),fn(u0,v1)]; T+=[[c,c+1,c+2],[c,c+2,c+3]]
    g.raw(np.array(V),T,mat)
def flag(M,t,w=3.6,h=1.9,colors=('flagr','flagw','flagb'),seed=0,wind=(1.,0,0),bands='h'):
    """a flag of plain bands (no emblem) streaming from a staff at the origin; bands 'h' lying, 'v' standing"""
    lacq(M); g=Geo(M); u=np.linspace(0,1,22); v=np.linspace(0,1,10); d=np.array(wind,float); d/=np.linalg.norm(d); side=np.cross([0,1,0],d); U,V=np.meshgrid(u,v,indexing='ij'); ph=2*np.pi*(1.35*U-1.15*t+seed)+.7*V; am=.26*U**.8*w/3.6
    P=np.outer((U*w*.97).ravel(),d)+np.outer((am*np.sin(ph)).ravel(),side)+np.stack([0*U.ravel(),(-(1-V)*h-.20*U**2*w/3.6+.05*U*np.sin(ph*1.7)).ravel(),0*U.ravel()],-1); n=22*10; I=np.arange(n).reshape(22,10); T=[];K=[]; m=len(colors)
    for i in range(21):
        for j in range(9): f=(1-(j+.5)/9) if bands=='h' else (i+.5)/21; k=M[colors[min(m-1,int(f*m))]]; T+=[[I[i,j],I[i+1,j],I[i+1,j+1]],[I[i,j],I[i+1,j+1],I[i,j+1]]]; K+=[k]*2
    T=np.array(T); g.raw(P,T,np.array(K),n=vnorm(P,T)); return g.pack()
def portrims(g,M,x0,x1,near=1):   # brass rims so the portholes read in daylight
    for y,a,b,r in ((4.3,-104,112,.30),(7.1,-112,116,.31),(9.8,-116,120,.31),(12.0,-118,122,.30)):
        for x in np.arange(a,b,3.2):
            if x<x0 or x>x1: continue
            th=np.linspace(0,2*np.pi,13); X_=x+r*1.06*np.cos(th); Y_=y+r*1.06*np.sin(th); g.tube(np.stack([X_,Y_,np.array([float(hullz(a_,b_)[0]) for a_,b_ in zip(X_,Y_)])+.055],-1),.036,'rim',5)
def barrel(g,x,z,y=3.,r=.33,h=.92): g.lathe([[r*.82,0],[r*.95,h*.2],[r,h*.5],[r*.95,h*.8],[r*.82,h],[r*.78,h-.03]],'barrel',(x,y,z),16); [g.lathe([[r*k+.012,yy-.02],[r*k+.012,yy+.02]],'iron',(x,y,z),16,cap=False) for yy,k in ((h*.2,.95),(h*.8,.95),(h*.06,.86),(h*.94,.86))]
def trolley(g,x,z,ry,rng,load=True):
    r=rotY(ry); P=lambda a: tuple(r@np.array(a,float)+np.array([x,3,z])); g.box(2.0,.07,1.0,'wood',*P((0,.52,0)),r); [g.box(.07,.07,1.0,'iron',*P((sx*.8,.46,0)),r) for sx in (-1,1)]
    for sx in (-1,1):
        for sz in (-1,1): c=np.array(P((sx*.68,.24,sz*.42))); th=np.linspace(0,2*np.pi,19); u=r@np.array([1,0,0.]); g.tube(c+.22*(np.outer(np.cos(th),u)+np.outer(np.sin(th),[0,1,0])),.03,'iron',6); [g.tube([c-.2*d,c+.2*d],.014,'iron',4) for d in (u,np.array([0,1.,0]))]
    g.tube([P((1.0,.55,-.3)),P((1.45,1.05,-.3)),P((1.45,1.05,.3)),P((1.0,.55,.3))],.025,'iron',6)
    if load:
        for dx,dz,w,h,d in ((-.55,.0,.8,.5,.55),(.28,.12,.95,.42,.6),(.25,-.05,.7,.36,.5)):
            yy=3+.56+(.42 if h==.36 else 0); c=r@np.array([dx,0,dz]); trunk(g,x+c[0],z+c[2],w,h,d,ry+rng.uniform(-.08,.08),yy,'leather' if h!=.36 else 'leather2')
def crane(g,x,z,ry=0.,s=1.):
    """steam quay crane"""
    r=rotY(ry); P=lambda a: tuple((r@(np.array(a,float)*s))+np.array([x,3,z])); g.box(4.4*s,.5*s,4.4*s,'steelg',*P((0,.9,0)),r); [g.box(.5*s,1.0*s,.8*s,'iron',*P((sx*1.9,.45,sz*1.9)),r) for sx in (-1,1) for sz in (-1,1)]
    g.lathe([[1.5*s,0],[1.5*s,.5*s]],'iron',P((0,1.1,0)),18); g.box(3.0*s,2.5*s,2.6*s,'wall2',*P((-.7,2.9,0)),r); g.box(3.3*s,.18*s,2.9*s,'roof',*P((-.7,4.2,0)),r); g.lathe([[.32*s,0],[.32*s,1.9*s],[.38*s,1.95*s]],'iron',P((-1.6,4.2,.6)),12); g.box(.9*s,1.0*s,.06*s,'windark',*P((-.2,3.1,1.33)),r)
    tip=np.array([11.5,14.5,0.]); 
    for sz in (-1,1):
        g.tube([P((1.0,1.8,sz*.9)),P(tip+[0,0,sz*.15])],.11*s,'steelg',6); g.tube([P((1.0,3.4,sz*.7)),P(tip+[0,.35,sz*.12])],.07*s,'steelg',6)
        for k in range(9):
            f=k/9.; a=np.array([1.0,1.8,sz*.9])*(1-f)+(tip+[0,0,sz*.15])*f; f2=min(1,f+.055); b=np.array([1.0,3.4,sz*.7])*(1-f2)+(tip+[0,.35,sz*.12])*f2; g.tube([P(a),P(b)],.045*s,'steelg',4)
    g.tube([P((-1.4,4.9,0)),P(tip)],.035*s,'iron',4); g.tube([P(tip),P(tip-[0,9.5,0])],.03*s,'iron',4); g.lathe([[.001,-.45*s],[.16*s,-.3*s],[.16*s,.1*s],[.001,.2*s]],'iron',P(tip-[0,9.7,0]),10)
def quayday(g,lamps,rng=None,gang=True,wh=True,cr=((-172,44,.55),(-112,49,.42),(66,47,.5),(128,46,.6),(196,48,.5))):
    rng=rng or np.random.default_rng(4); quay(g,lamps,gang=False,wh=wh)
    for x,z,a in cr: crane(g,x,z,a)
    if gang: gangway(g)
    for x,z in ((-83,33),(-82.2,33.4),(-82.6,32.4),(-15.5,33),(-14.9,33.6),(41,34),(41.8,34.3),(-126,35.5),(-125.2,35),(88,35)): barrel(g,x,z)
    for x,z,a in ((-64.5,33.2,.3),(-26.5,34.5,-.5),(16,33,.2),(-104,37.5,.9),(60,35,-.2)): trolley(g,x,z,a,rng)
    for x in (-210,-150,-86,-22,42,106): # coiled ropes by the bollards
        for k in range(4): th=np.linspace(0,2*np.pi,22); r=.55-.02*k; g.tube(np.stack([x+2.2+r*np.cos(th),3.05+.09*k+0*th,22.6+r*np.sin(th)],-1),.05,'rope',5)
def funnelsmoke(i,ship=(0,0,0),wind=(-6.,1.3,1.6),lit=(.40,.40,.395),dens=.30,n=26,life=17.,r0=1.7,r1=11.,funnels=(32,2,-28),yaw=0,seed=1,head=(0,0,0)):
    """coal smoke rising from the funnels and bent over by the wind; every puff travels, grows and thins out"""
    t=i/FPS; o=[]
    for q,fx in enumerate(funnels):
        for k in range(n):
            a=((k+.37*q)/n*life+t)%life; u=a/life; id_=np.floor(((k+.37*q)/n*life+t)/life); rng=np.random.default_rng(int(seed*1000+q*97+k*7+id_*13)); j=rng.uniform(-1,1,3); top=np.array([fx-1.95,43.3,0.])+np.array(ship); up=6.5*(1-np.exp(-a/1.6))*1.6
            p=top+np.array(wind)*a+np.array([0,up,0])+j*np.array([1.2,.9,1.2])*(.3+3.2*u); r=r0+(r1-r0)*u**.8; d=dens*(1-u)**1.25*min(1,a/.25); s=.80+.35*u; o.append((tuple(p),r,d,float(rng.uniform(0,90)),tuple(np.array(lit)*s),.24))
    return o
GA,GB=np.array([-34.,3.12,23.6]),np.array([-8.,13.55,14.25])
def gangway(g):
    d=GB-GA; L_=np.linalg.norm(d); d/=L_; h=np.cross(d,[0,1,0]); h/=np.linalg.norm(h); up=np.cross(h,d); R=np.stack([h,up,d],1); c=(GA+GB)/2
    g.box(1.9,.12,L_,'woodz',*(c-up*.06),R); [g.box(.12,.30,L_,'white2',*(c+h*sx*.95-up*.12),R) for sx in (-1,1)]
    for k in range(56): g.box(1.75,.035,.05,'wood',*(GA+d*(k+.5)*L_/56+up*.018),R)
    for sx in (-1,1):
        for q in (.55,1.05): g.tube([GA+h*sx*.95+up*q,GB+h*sx*.95+up*q],.028,'white2' if q>1 else 'rope',6)
        for k in range(15): a=GA+d*(k+.4)*L_/14.6+h*sx*.95; g.tube([a-[0,.1,0],a+[0,1.10,0]],.025,'white2',5)
    g.quad((GB[0]-1.5,13.5,14.03),(GB[0]+1.5,13.5,14.03),(GB[0]+1.5,16.2,14.03),(GB[0]-1.5,16.2,14.03),'recess'); [g.box(.14,2.9,.12,'white2',GB[0]+sx*1.55,14.9,14.06) for sx in (-1,1)]; g.box(3.3,.16,.14,'white2',GB[0],16.28,14.06)
    g.tube([(-34.6,3.1,24.9),(-34.6,4.3,24.9)],.03,'iron',5); g.tube([(-33.4,3.1,25.2),(-33.4,4.3,25.2)],.03,'iron',5)
def office(g,M,d2=(-2.5,-3.0)):
    g.quad((-6,0,5),(6,0,5),(6,0,-5),(-6,0,-5),'floorw')
    def wallz(z,s): g.quad((-6,1.1,z),(6,1.1,z),(6,4,z),(-6,4,z),'plaster'); g.box(12,1.1,.06,'wains',0,.55,z+s*.03); g.box(12,.07,.10,'dark',0,1.13,z+s*.05); g.box(12,.16,.09,'dark',0,.08,z+s*.045); [g.box(.07,1.0,.05,'dark',x,.56,z+s*.07) for x in np.arange(-5.8,6,1.05)]; g.box(12,.12,.14,'dark',0,3.93,z+s*.07)
    wallz(-5,1); g.quad((6,0,-5),(6,0,5),(6,4,5),(6,4,-5),'plaster'); g.quad((-6,4,-5),(6,4,-5),(6,4,5),(-6,4,5),'ceil'); g.quad((6,0,5),(-6,0,5),(-6,4,5),(6,4,5),'plaster')
    y0,y1,z0,z1=1.05,3.35,-2.1,1.1    # window opening in the left wall
    for a in (((-6,0,5),(-6,0,-5),(-6,y0,-5),(-6,y0,5)),((-6,y1,5),(-6,y1,-5),(-6,4,-5),(-6,4,5)),((-6,y0,z0),(-6,y0,-5),(-6,y1,-5),(-6,y1,z0)),((-6,y0,5),(-6,y0,z1),(-6,y1,z1),(-6,y1,5))): g.quad(*a,'plaster')
    for z in (z0,z1): g.box(.34,y1-y0+.3,.14,'dark',-6.05,(y0+y1)/2,z)
    for z in (z0+(z1-z0)/3,z0+2*(z1-z0)/3): g.box(.09,y1-y0,.07,'dark',-6.05,(y0+y1)/2,z)
    for y in (y0,y1): g.box(.40,.14,z1-z0+.4,'dark',-6.0,y,(z0+z1)/2)
    for y in (y0+.78,y0+1.55): g.box(.08,.055,z1-z0,'dark',-6.05,y,(z0+z1)/2)
    g.quad((-6.35,y0-.5,z1+.6),(-6.35,y0-.5,z0-.6),(-6.35,y1+.5,z0-.6),(-6.35,y1+.5,z1+.6),'winglass')
    g.box(.3,1.10,10.4,'plaster',-6.17,.50,0); g.box(.05,1.02,10,'wains',-5.985,.52,0); g.box(.09,.07,10,'dark',-5.97,1.04,0); g.box(.09,.17,10,'dark',-5.96,.085,0); g.box(.3,1.0,10.4,'plaster',-6.17,3.86,0); [g.box(.05,.95,.07,'dark',-5.955,.55,z) for z in np.arange(-4.6,5,1.05)]
    def desk(x,z,w=1.7,d=.85,dr=True):
        g.box(w,.055,d,'desk',x,.775,z); g.box(w-.08,.10,d-.08,'desk',x,.70,z); [g.box(.075,.74,.075,'dark',x+sx*(w/2-.07),.37,z+sz*(d/2-.07)) for sx in (-1,1) for sz in (-1,1)]
        if dr: g.box(.42,.52,d-.16,'desk',x+w/2-.30,.42,z); [g.box(.36,.14,.02,'wains',x+w/2-.30,.24+.17*k,z+d/2-.07) for k in range(3)]; [g.box(.05,.02,.03,'brass',x+w/2-.30,.24+.17*k,z+d/2-.05) for k in range(3)]
    def chair(x,z,ry=0):
        r=rotY(ry); P=lambda a:tuple(r@np.array(a,float)+np.array([x,0,z])); g.box(.46,.045,.44,'dark',*P((0,.455,0)),r)
        for sx in (-1,1):
            for sz in (-1,1): g.box(.042,.455,.042,'dark',*P((sx*.19,.225,sz*.18)),r)
            g.box(.042,.56,.036,'dark',*P((sx*.19,.73,.20)),r)
        g.box(.44,.09,.03,'dark',*P((0,.97,.205)),r); g.box(.40,.05,.025,'dark',*P((0,.60,.20)),r); [g.box(.032,.34,.02,'dark',*P((dx,.78,.203)),r) for dx in (-.11,0,.11)]
    desk(0,0); desk(d2[0],d2[1],1.4,.72); desk(3.0,-2.6,1.4,.72)
    for i in range(5):  # shelves with ledgers
        g.box(2.6,.045,.36,'dark',2.4,.45+i*.68,-4.78)
    for sx in (1.1,3.7): g.box(.05,3.25,.38,'dark',sx,1.62,-4.78)
    rng=np.random.default_rng(2)
    for i in range(4):
        x=1.17
        while x<3.60:
            w=rng.uniform(.035,.085); h=rng.uniform(.34,.54)
            if rng.random()<.08: x+=.12; continue
            g.box(w*.94,h,.25,['book1','book2','book3','book4'][rng.integers(4)],x+w/2,.475+i*.68+h/2,-4.76); g.box(w*.96,.02,.255,'brass' if rng.random()<.2 else 'dark',x+w/2,.475+i*.68+h*.8,-4.757); x+=w
    # papers, ink, lamp on the back desk
    for k,(x,z,r) in enumerate(((-.12,.10,.10),(-.40,.02,-.22),(-.46,.05,.12),(-.62,-.10,.35))): c,s=np.cos(r),np.sin(r); w,h=.115,.165; y=.8045+.0012*k; q=[(-w,h),(w,h),(w,-h),(-w,-h)]; g.quad(*[(x+a*c+b*s,y,z-a*s+b*c) for a,b in q],'paper')
    g.lathe([[.034,0],[.036,.03],[.022,.045],[.016,.06],[.018,.066]],'dark',(.16,.803,-.18),12); g.lathe([[.05,0],[.05,.012],[.02,.02]],'brass',(.16,.80,-.18),14)
    g.lathe([[.075,0],[.07,.02],[.02,.035],[.014,.30],[.012,.34]],'brass',(d2[0]-.45,.803,d2[1]-.05),14); g.lathe([[.15,.30],[.10,.40],[.04,.43]],'green',(d2[0]-.45,.803,d2[1]-.05),18,cap=False); g.lathe([[.001,.30],[.035,.32],[.04,.36],[.001,.40]],'lampglass',(d2[0]-.45,.803,d2[1]-.05),10,cap=False)
    for x,z,n in ((d2[0]+.3,d2[1]-.05,4),(3.3,-2.6,6),(2.65,-2.7,3)): [g.box(.24,.018,.33,'blank' if k%2 else 'book3',x+rng.uniform(-.012,.012),.812+k*.019,z+rng.uniform(-.01,.01),rotY(rng.uniform(-.08,.08))) for k in range(n)]
    g.box(1.10,.80,.03,'dark',-.9,2.45,-4.96); g.box(1.0,.70,.035,'wall2',-.9,2.45,-4.955)   # framed map, no text
    # coat stand
    g.lathe([[.22,0],[.05,.05],[.028,.10],[.024,1.8],[.001,1.86]],'dark',(-4.6,0,-4.2),12); [g.tube([(-4.6,1.6,-4.2),(-4.6+.16*np.cos(a),1.66,-4.2+.16*np.sin(a)),(-4.6+.2*np.cos(a),1.76,-4.2+.2*np.sin(a))],.014,'dark',6) for a in (0,1.57,3.14,4.71)]
    return desk,chair
def briefcase(M,ang,p=(.45,.803,.05)):
    g=Geo(M); w,h,d=.52,.115,.37; p=np.array(p,float); g.box(w,h,d,'leather',*(p+[0,h/2,0])); g.box(w-.04,.01,d-.04,'dark',*(p+[0,h+.001,0])); r=rotX(ang); q=p+np.array([0,h+.004,-d/2]); P=lambda a: tuple(r@np.array(a,float)+q)
    g.box(w,.05,d,'leather',*P((0,.025,d/2)),r); [g.box(.045,.055,d+.012,'leather2',*P((sx*.15,.026,d/2)),r) for sx in (-1,1)]; [g.box(.045,h+.01,.02,'leather2',*(p+[sx*.15,h/2,d/2+.004])) for sx in (-1,1)]; [g.box(.05,.035,.015,'brass',*P((sx*.15,.012,d+.008)),r) for sx in (-1,1)]
    g.tube([p+np.array(a) for a in ((-.09,h*.62,d/2+.01),(-.08,h*.62,d/2+.05),(.08,h*.62,d/2+.05),(.09,h*.62,d/2+.01))],.011,'leather2',7); return g.pack()
def openboat(g,p,L=9.2,yaw=0.):
    u=np.linspace(-1,1,25); w=1.38*np.sqrt(np.clip(1-np.abs(u)**2.6,0,1)); R=[]
    for f in np.linspace(0,1,9): R.append(np.stack([u*L/2*(.93+.07*f),-.55+1.15*f+.30*np.abs(u)**2.5*f,w*np.sin(f*np.pi/2)**.7],-1))
    R=np.array(R); r=rotY(yaw); P=lambda q: q@r.T+np.array(p)
    for sd in (1,-1):
        g.grid(P(R*np.array([1,1,sd])),'white2'); I=R.copy(); I[...,0]*=.972; I[...,2]=np.maximum(np.minimum(I[...,2]*.955,I[...,2]-.022),0)*sd; I[...,1]=np.maximum(I[...,1],-.40); g.grid(P(I[3:][::-1]),'wood')
        t=R[-1]; g.tube(P(t*np.array([1,1,sd])+[0,.01,0]),.045,'oar',8)
        for f in (.45,.72): k=int(f*8); g.tube(P(R[k]*np.array([1,1,sd])+[0,0,.012*sd]),.018,'white',5)
    for x in (-3.1,-1.9,-.7,.5,1.7,2.9): h=float(np.interp(x,u*L/2,w))*.96; g.box(.26,.05,2*h*.80,'wood',p[0]+x,p[1]+.30,p[2],None if yaw==0 else rotY(yaw))
CRK=0.
def berg(g,mat,c,sx,sz,h,seed=3,n=300):
    from base import noise
    f=lambda a,o,k: cv2.resize(noise(256,256,a,o,seed*10+k),(n,n),interpolation=cv2.INTER_CUBIC); y,x=np.mgrid[0:n,0:n].astype(np.float32)/(n-1)*2-1
    r=(np.sqrt((x*(1+.16*np.sin(3*y)))**2+(y*1.02)**2)+(f(90,3,1)-.5)*.42)*1.16; m=np.clip((1-r)*2.6,0,1); m=m*m*(3-2*m); rid=1-np.abs(f(70,3,2)*2-1); rid2=1-np.abs(f(26,3,3)*2-1); pk=.80*np.exp(-((x+.30)**2/.10+(y-.02)**2/.20))+.66*np.exp(-((x-.30)**2/.075+(y+.12)**2/.13))+.34*np.exp(-((x-.02)**2/.30+(y)**2/.30))
    z=m*(pk*(.72+.50*rid**2)+.20*rid**2+.10*rid2**2-.04)+(f(9,2,4)-.5)*.045*m; st=z*11+.5*x; z=z*.70+.30*(np.floor(st)+np.clip((st-np.floor(st)-.45)/.55,0,1)-.5*x)/11; z=cv2.GaussianBlur(z.astype(np.float32),(0,0),1.0)+(f(5,2,7)-.5)*.012*m-CRK*(.030*np.clip(1-np.abs(f(34,2,8)-.5)*22,0,1)+.022*np.clip(1-np.abs(f(17,2,9)-.5)*16,0,1))*m
    z=np.where(m>.02,z,-.12)*h; V=np.stack([c[0]+x*sx,c[1]+z,c[2]+y*sz],-1); A,B_,C_,D_=V[:-1,:-1],V[1:,:-1],V[1:,1:],V[:-1,1:]
    zs=cv2.GaussianBlur(z.astype(np.float32),(0,0),1.1); gy,gx=np.gradient(zs); sn=np.stack([-gx/(2*sx/(n-1)),np.ones_like(gx),-gy/(2*sz/(n-1))],-1); sn/=np.linalg.norm(sn,axis=-1,keepdims=True); sn=sn[:-1,:-1].reshape(-1,3)
    for P in ((A,B_,C_),(A,C_,D_)):
        q=np.stack(P,2).reshape(-1,3); nn=np.cross(q[1::3]-q[0::3],q[2::3]-q[0::3]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; nn*=np.sign(nn[:,1:2]+1e-9); nn=nn*.18+sn*.82; nn/=np.linalg.norm(nn,axis=1,keepdims=True); k=q.reshape(-1,3,3)[...,1].max(1)>c[1]-.05*h; q=q.reshape(-1,3,3)[k].reshape(-1,3); g.raw(q,np.arange(len(q)).reshape(-1,3),mat,n=np.repeat(nn[k],3,0))
def wintrims(g,rows):   # frames and sills round the near windows; rows: first x, last x, step, height, wall, width, height of the pane, only x from, to
    for x0,x1,dx,y,z,w,h,xa,xb in rows:
        for x in np.arange(x0,x1,dx):
            if not xa<=x<=xb: continue
            for sx in (-1,1): g.box(.085,h+.17,.09,'white2',x+sx*(w/2+.040),y,z+.015)
            g.box(w+.17,.085,.09,'white2',x,y+h/2+.040,z+.015); g.box(w+.30,.075,.17,'white2',x,y-h/2-.040,z+.045)
def smoke(i,at,wind=(-4.2,.9,-1.6),n=16,life=9.,r0=.7,r1=4.3,dens=.55,lit=(.17,.17,.17),up=3.2,seed=5):
    """smoke or steam from one place, as puffs for Shot.puffs; every puff travels, grows and thins out"""
    t=i/FPS; o=[]
    for k in range(n): a=(k/n*life+t)%life; u=a/life; rng=np.random.default_rng(int(seed*1000+k*7+np.floor((k/n*life+t)/life)*13)); j=rng.uniform(-1,1,3); p=np.array(at,float)+np.array(wind)*a+np.array([0,up*(1-np.exp(-a/1.2)),0])+j*(.2+1.1*u); o.append((tuple(p),r0+(r1-r0)*u**.8,dens*(1-u)**1.2*min(1,a/.2),float(rng.uniform(0,90)),tuple(np.array(lit)*(.85+.3*u)),.24))
    return o
