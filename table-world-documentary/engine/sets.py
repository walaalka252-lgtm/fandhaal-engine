# sets.py - places and things for the 3D parts, all by numbers so that no two are alike: ground, sea, towns, rooms, trees, huts, dhows, cars, planes, animals
import numpy as np, cv2
from scene import *
from base import noise
import classic as CL
FPS=24
def mats(M):
    a=M.add
    a('sand',(.44,.31,.18),.95,.03,type=5); a('sand2',(.36,.25,.15),.95,.03,type=5); a('earth',(.23,.145,.085),.95,.03,type=5); a('grass',(.13,.15,.055),.95,.03,type=5); a('dry',(.33,.27,.13),.95,.03,type=5); a('snow',(.72,.75,.78),.85,.03,type=5); a('rock',(.21,.18,.155),.9,.03,type=5); a('asphalt',(.045,.046,.048),.72,.045,type=5); a('pave',(.20,.185,.165),.75,.04,type=1,p=(1.1,.25,0,0)); a('tile',(.34,.29,.24),.35,.05,type=1,p=(1.6,0,0,0)); a('mudw',(.40,.27,.165),.95,.03,type=5); a('coral',(.62,.57,.48),.92,.03,type=5); a('coral2',(.52,.46,.37),.92,.03,type=5); a('ochre',(.50,.30,.14),.92,.03,type=5); a('brick',(.24,.095,.060),.9,.03,type=6,p=(.11,0,0,0)); a('brickz',(.24,.095,.060),.9,.03,type=6,p=(.11,1,0,0)); a('render',(.46,.44,.40),.9,.03,type=5); a('render2',(.36,.38,.40),.9,.03,type=5); a('concrete',(.30,.30,.29),.9,.035,type=5); a('glassw',(.030,.045,.055),.08,.10); a('door',(.090,.048,.025),.6,.04,type=2,p=(.13,1,0,0)); a('doorb',(.030,.075,.095),.6,.04); a('shut',(.055,.10,.085),.6,.04); a('beam',(.12,.075,.045),.8,.03); a('thatch',(.30,.235,.125),.98,.02,type=2,p=(.09,1,0,0)); a('mat1',(.42,.32,.18),.95,.02,type=2,p=(.07,0,0,0)); a('leaf',(.045,.085,.028),.8,.04); a('leaf2',(.075,.115,.035),.8,.04); a('bark',(.13,.090,.060),.95,.03); a('barkl',(.30,.24,.17),.95,.03)
    a('dhw',(.155,.085,.045),.62,.045,type=2,p=(.21,0,0,0)); a('dhw2',(.085,.046,.026),.6,.045); a('sail',(.62,.57,.46),.9,.03); a('sailr',(.42,.12,.075),.9,.03); a('cl1',(.40,.045,.035),.9,.03); a('cl2',(.045,.115,.20),.9,.03); a('cl3',(.55,.36,.085),.9,.03); a('cl4',(.60,.57,.50),.9,.03); a('cl5',(.055,.17,.10),.9,.03); a('clay',(.34,.15,.075),.8,.04); a('basket',(.36,.25,.12),.95,.03,type=2,p=(.05,0,0,0)); a('sack',(.40,.32,.21),.95,.02); a('fruit',(.60,.22,.030),.55,.04); a('wovg',(.30,.19,.075),.98,.02); a('carpet',(.17,.024,.020),.98,.02); a('carpet2',(.022,.034,.060),.98,.02); a('beast',(.40,.31,.21),.8,.035); a('beast2',(.16,.095,.055),.7,.04); a('gildw',(.55,.36,.12),.35,.30); a('marb',(.56,.54,.50),.48,.045,type=5)
    a('carw',(.55,.55,.53),.12,.10); a('carr',(.30,.012,.010),.12,.10); a('cark',(.012,.013,.015),.12,.10); a('carb',(.035,.075,.14),.12,.10); a('carg',(.10,.13,.09),.35,.06); a('tyrem',(.018,.018,.019),.8,.04); a('chrome',(.55,.56,.57),.18,.55); a('headl',(.62,.62,.58),.15,.1); a('taill',(.35,.012,.010),.3,.08); a('alu',(.52,.54,.56),.30,.35); a('uniw',(.68,.67,.64),.5,.04)
    a('lampw',(.1,.1,.1),.5,em=(14.,8.6,3.9),type=9); a('lampc_',(.1,.1,.1),.5,em=(9.,10.,11.),type=9); a('fire',(0,0,0),1.,0,em=(15.,5.8,1.25),type=9); a('fire2',(0,0,0),1.,0,em=(22.,12.,4.2),type=9); a('ember',(.05,.02,.01),.9,.03,em=(1.4,.30,.05)); a('litw',(.02,.02,.02),.3,em=(1.5,.88,.38),type=9,p=(.31,0,0,0)); a('litc',(.02,.02,.02),.3,em=(.85,.95,1.05),type=9,p=(.31,0,0,0)); return M
class Loc:   # local frame: a helper that turns and moves everything it builds
    def __init__(s,g,pos=(0,0,0),ry=0.): s.g=g; s.p=np.array(pos,float); s.ry=ry; s.R=rotY(ry)
    def at(s,a): return s.R@np.asarray(a,float)+s.p
    def box(s,w,h,d,m,x=0,y=0,z=0,rot=None): s.g.box(w,h,d,m,*s.at((x,y,z)),s.R if rot is None else s.R@rot)
    def quad(s,a,b,c,d,m): s.g.quad(*[tuple(s.at(q)) for q in (a,b,c,d)],m)
    def tube(s,P,r,m,k=8): s.g.tube([s.at(q) for q in P],r,m,k)
    def lathe(s,prof,m,pos=(0,0,0),seg=20,rot=None,**k): s.g.lathe(prof,m,tuple(s.at(pos)),seg,s.R if rot is None else s.R@rot,**k)
    def raw(s,V,T,m): s.g.raw(np.array([s.at(v) for v in V]),T,m)
    def grid(s,X,m,**k): X=np.asarray(X,float); s.g.grid(X@s.R.T+s.p,m,**k)
def ground(g,kind='sand',size=260.,hills=0.,seed=1,flat=(0,0,14.),n=150,y=0.,bumps=.03,shore=None,sea='front'):
    """earth with small unevenness; hills: height of the waves far from the flat place (x,z,radius); shore: the z of the water's edge; sea 'front': the water (y=0) lies towards +z, the camera's side; 'back': it lies behind the land edge, towards -z.
    gives back the height function y(x,z)"""
    u=np.linspace(-1,1,n); u=np.sign(u)*np.abs(u)**1.7*size/2; w_=u if shore is None else np.unique(np.round(np.r_[u,shore+np.linspace(-3.6,3.6,49)],3)); X,Z=np.meshgrid(u if shore is None else np.unique(np.round(np.r_[u,np.linspace(-11,11,45)],3)),w_); N1=noise(256,256,60,4,seed); N2=noise(256,256,9,2,seed+3)
    def f(x,z):
        x,z=np.asarray(x,float),np.asarray(z,float); a=((x/size+.5)*255).clip(0,254.99).astype(np.float32); b=((z/size+.5)*255).clip(0,254.99).astype(np.float32); s=lambda I,p,q: cv2.remap(I,np.atleast_2d(p).astype(np.float32),np.atleast_2d(q).astype(np.float32),cv2.INTER_LINEAR).reshape(np.shape(p)); d=np.clip((np.hypot(x-flat[0],z-flat[1])-flat[2])/(size*.22),0,1); d=d*d*(3-2*d); v=y+hills*d*(s(N1,a,b)-.38)*2.+bumps*(s(N2,(a*7)%254,(b*7)%254)-.5)*2; v=v if shore is None else np.minimum(v,np.maximum(-4.,-.13*(1. if sea=='front' else -1.)*(z-shore-1.8*np.sin(x*.045+seed)-.8*np.sin(x*.13+2)))); return float(v) if np.ndim(v)==0 or v.size==1 else v
    Y=f(X,Z); g.grid(np.stack([X,Y,Z],-1),kind); g.shore=(f,shore) if shore is not None else getattr(g,'shore',None); return f
def mountains(g,mat='rock',z=-160.,x0=-260.,x1=260.,h=46.,seed=2,y=-1.,depth=70.):   # a far chain that closes the picture
    n,m=130,26; N1=1-np.abs(noise(m,n,34,4,seed)*2-1); x=np.linspace(x0,x1,n); t=np.linspace(0,1,m)[:,None]; X=np.repeat(x[None],m,0); H=h*(.35+.9*N1**1.6)*np.sin(np.pi*t)**.8*np.clip(1.2-np.abs(np.linspace(-1,1,n))**4,0,1)[None]; g.grid(np.stack([X,y+H,z+depth*(t-.5)*np.ones_like(X)],-1),mat)
def rocks(g,rng,places,r=(.2,.7),mat='rock'):
    for x,y,z in places:
        s=rng.uniform(*r); th=np.linspace(0,2*np.pi,11,endpoint=False); X=[]; k=1+.25*rng.normal(size=(6,11)); 
        for i,p in enumerate(np.linspace(-.3,np.pi/2,6)): X.append(np.stack([x+s*np.cos(p)*k[i]*np.cos(th),y+s*.75*np.sin(p)*np.ones(11)*(1+.1*k[i]),z+s*np.cos(p)*k[i]*np.sin(th)],-1))
        g.grid(np.array(X),mat,closed=True,smooth=False)
def tree(g,x,z,kind='acacia',h=6.,y=0.,seed=0):
    r=np.random.default_rng(seed+3); P=lambda a:(x+a[0],y+a[1],z+a[2])
    def blob(c,R,m,sq=.6,k=9):
        th=np.linspace(0,2*np.pi,k+3,endpoint=False); X=[]
        for p in np.linspace(-np.pi/2,np.pi/2,k): q=1+.16*r.normal(size=len(th)); X.append(np.stack([c[0]+R*np.cos(p)*q*np.cos(th),c[1]+R*sq*np.sin(p)*(1+.10*r.normal())+0*th,c[2]+R*np.cos(p)*q*np.sin(th)],-1))
        g.grid(np.array(X),m,closed=True)
    if kind=='acacia':   # a flat umbrella
        lean=r.uniform(-.5,.5,2); top=np.array([lean[0],h*.62,lean[1]]); g.tube([P((0,-.1,0)),P(top*.45),P(top)],[.16*h/6,.13*h/6,.10*h/6],'bark',9)
        for k in range(7): a=k*.9+r.uniform(-.2,.2); d=np.array([np.cos(a),0,np.sin(a)]); e=top+d*h*r.uniform(.24,.42)+[0,h*r.uniform(.24,.33),0]; g.tube([P(top*r.uniform(.8,1.)),P((top+e)/2+[0,h*.06,0]),P(e)],[.07*h/6,.05*h/6,.025*h/6],'bark',6); [blob(P(e+np.array([r.uniform(-.8,.8),r.uniform(-.05,.2),r.uniform(-.8,.8)])*h/6),h*r.uniform(.13,.20),'leaf2' if r.random()<.5 else 'leaf',.30,6) for _ in range(3)]
    elif kind=='palm':
        c=[np.array([.12*h*(t**2)*np.cos(seed),h*t,.12*h*(t**2)*np.sin(seed)]) for t in np.linspace(0,1,9)]; g.tube([P(q) for q in c],np.linspace(.17,.11,9)*h/7,'barkl',9); top=c[-1]
        for k in range(15):
            a=k*2.4+r.uniform(-.2,.2); up=r.uniform(-.1,.9); L=h*r.uniform(.34,.44); t=np.linspace(0,1,9); C=np.stack([top[0]+np.cos(a)*L*t*(1-.10*t),top[1]+L*(up*.55*t-.85*t**2.1),top[2]+np.sin(a)*L*t*(1-.10*t)],1); sd=np.array([-np.sin(a),0,np.cos(a)]); w=h*.052*np.sin(np.pi*np.clip(t*.92+.06,0,1))**.7
            for s_ in (-1,1): g.grid(np.array([[P(q) for q in C],[P(q+s_*sd*w_-[0,w_*.62,0]) for q,w_ in zip(C,w)]]),'leaf' if k%3 else 'leaf2')
    elif kind in ('cypress','fir'):
        g.tube([P((0,-.2,0)),P((0,h*.30,0)),P((0,h*.9,0))],[.022*h,.016*h,.004*h],'bark',7)
        if kind=='cypress':
            th=np.linspace(0,2*np.pi,22,endpoint=False); X=[]
            for f in np.linspace(0,1,17): q=(.115*h*np.sin(np.pi*min(1,.04+.96*f)**.62)**.75+.004*h)*(1+.09*r.normal(size=22)); X.append(np.stack([x+q*np.cos(th),y+h*(.07+.93*f)+.012*h*r.normal(size=22),z+q*np.sin(th)],-1))
            g.grid(np.array(X),'leaf',closed=True)
        else:   # a conifer: skirts of drooping boughs
            n=14; nb=17
            for k in range(n):
                f=k/(n-1); y0=h*(.13+.84*f**.94); R=h*.205*(1-f)**.86+.012*h; m=nb*4; a=np.linspace(0,2*np.pi,m,endpoint=False)+r.uniform(0,1); tip=(.5+.5*np.cos(a*nb))**.7; ln=np.repeat(r.uniform(.80,1.12,nb),4)[(np.arange(m)+2)%m]; X=[]
                for u in (0.,.30,.62,1.): q=R*u*(1-(1-tip)*.52*u)*ln+.006*h; X.append(np.stack([x+q*np.cos(a),y+y0+h*.075*(1-u)*(1-.3*f)-R*.34*u*u-R*.10*(1-tip)*u,z+q*np.sin(a)],-1))
                g.grid(np.array(X),'leaf' if k%2 else 'leaf2',closed=True)
    elif kind=='dead':
        def br(p,d,L,q,k):
            e=p+d*L; g.tube([P(p),P((p+e)/2+r.normal(0,.03*L,3)),P(e)],[q,q*.8,q*.6],'bark',6)
            if k: [br(e,(lambda v:v/np.linalg.norm(v))(d+r.normal(0,.55,3)+[0,.15,0]),L*r.uniform(.6,.8),q*.62,k-1) for _ in range(3 if k>1 else 2)]
        br(np.zeros(3),np.array([0,1.,0]),h*.36,.030*h,4)
    else:   # a round crown
        g.tube([P((0,-.1,0)),P((0,h*.25,0)),P((.05*h,h*.5,0))],[.05*h,.04*h,.03*h],'bark',9); [blob(P((r.uniform(-.17,.17)*h,h*r.uniform(.52,.86),r.uniform(-.17,.17)*h)),h*r.uniform(.15,.23),'leaf' if r.random()<.6 else 'leaf2',.85,8) for _ in range(12)]
def bush(g,x,z,r=.6,y=0.,seed=0,mat='leaf'): 
    q=np.random.default_rng(seed); th=np.linspace(0,2*np.pi,10,endpoint=False)
    for _ in range(4): c=q.uniform(-.5,.5,2)*r; R=r*q.uniform(.4,.7); X=[np.stack([x+c[0]+R*np.cos(p)*(1+.2*q.normal(size=10))*np.cos(th),y+R*(.45+.8*np.sin(p))*np.ones(10),z+c[1]+R*np.cos(p)*(1+.2*q.normal(size=10))*np.sin(th)],-1) for p in np.linspace(-.7,np.pi/2,6)]; g.grid(np.array(X),mat,closed=True)
def hut(g,x,z,kind='aqal',s=1.,y=0.,ry=0.,seed=0):
    r=np.random.default_rng(seed); L=Loc(g,(x,y,z),ry)
    if kind=='aqal':   # the dome house of the nomads: mats over bent sticks
        th=np.linspace(0,2*np.pi,40,endpoint=False); X=[]
        for p in np.linspace(0,np.pi/2,12): q=1+.035*np.sin(th*9+3*p)+.02*np.sin(th*17+1); X.append(np.stack([2.1*s*np.cos(p)**.75*q*np.cos(th),1.95*s*np.sin(p)**.85+0*th,1.8*s*np.cos(p)**.75*q*np.sin(th)],-1))
        L.grid(np.array(X),'mat1',closed=True); [L.tube([(2.12*s*np.cos(a)*np.cos(p)**.75,1.97*s*np.sin(p)**.85,1.82*s*np.sin(a)*np.cos(p)**.75) for p in np.linspace(0,np.pi/2,9)],.025*s,'beam',5) for a in np.linspace(0,2*np.pi,10,endpoint=False)]; [L.tube([(2.14*s*np.cos(p)**.75*np.cos(a),1.95*s*np.sin(p)**.85,1.84*s*np.cos(p)**.75*np.sin(a)) for a in np.linspace(0,2*np.pi,40)],.016*s,'rope',4) for p in (.35,.75,1.1)]; L.box(.9*s,1.15*s,.16,'dark',0,.56*s,1.76*s); L.tube([(-.5*s,0,1.86*s),(-.46*s,1.1*s,1.80*s),(0,1.32*s,1.74*s),(.46*s,1.1*s,1.80*s),(.5*s,0,1.86*s)],.05*s,'beam',7)
    elif kind=='mundul': L.lathe([[1.75*s,0],[1.75*s,1.75*s]],'mudw',(0,0,0),28,cap=False); L.lathe([[2.35*s,1.55*s],[2.30*s,1.66*s],[1.3*s,2.5*s],[.12*s,3.4*s],[.01,3.45*s]],'thatch',(0,0,0),30); [L.lathe([[(2.36-.40*k)*s,(1.58+.36*k)*s],[(2.30-.40*k)*s,(1.70+.36*k)*s],[(2.0-.40*k)*s,(1.86+.36*k)*s]],'thatch',(0,0,0),30,cap=False) for k in range(5)]; L.box(.85*s,1.5*s,.16,'dark',0,.75*s,1.70*s); [L.box(.09*s,1.6*s,.20,'beam',a*.47*s,.8*s,1.72*s) for a in (-1,1)]
    elif kind=='tent':
        for sg in (-1,1): L.grid(np.array([[(sg*2.4*s*t,(2.3*(1-t)**1.25)*s+.05,zz*2.2*s) for zz in np.linspace(-1,1,7)] for t in np.linspace(0,1,8)]),'canvas')
        L.tube([(0,0,2.2*s),(0,2.42*s,2.2*s)],.045*s,'beam',7); L.tube([(0,0,-2.2*s),(0,2.42*s,-2.2*s)],.045*s,'beam',7); [L.tube([(0,2.35*s,a*2.2*s),(b*3.0*s,0,a*3.0*s)],.014,'rope',4) for a in (-1,1) for b in (-1,1)]
def house(g,x,z,w=7.,d=7.,floors=2,style='coral',ry=0.,seed=0,y=0.,lit=0.,door=True):
    """one house, its front looks along +z before turning. styles: coral, mud, europe, brick, modern, villa"""
    r=np.random.default_rng(seed*31+7); L=Loc(g,(x,y,z),ry); fh=dict(coral=3.3,mud=2.9,europe=3.0,brick=3.4,modern=3.1,villa=3.2)[style]; H=fh*floors; wm=dict(coral=['coral','coral2','coral'],mud=['mudw','sand2'],europe=['render','ochre','coral2','render2'],brick=['brick'],modern=['concrete','render','render2'],villa=['uniw','coral','render'])[style][int(r.integers({'coral':3,'mud':2,'europe':4,'brick':1,'modern':3,'villa':3}[style]))]
    if style=='brick' and abs(np.sin(ry))>.7: wm='brickz'
    win=lambda: ('litw' if r.random()<.75 else 'litc') if r.random()<lit else 'windark'; L.box(w,H,d,wm,0,H/2,0); f=d/2
    faces=((0,w,f),(1,d,w/2),(-1,d,w/2))   # front, right, left
    def on(k,u,v,o):   # a place on a wall: u along it, v up, o out of it
        if k==0: return (u,v,f+o),None
        return ((w/2+o,v,-u) if k==1 else (-w/2-o,v,u)),rotY(np.pi/2)
    def bx(k,u,v,o,bw,bh,bd,m): p,rt=on(k,u,v,o); L.box(bw,bh,bd,m,*p,rt)
    if style in ('coral','mud'):
        L.box(w+.16,.22,d+.16,wm,0,H+.05,0); [L.box(w+.10,.75,.22,wm,0,H+.45,s_*(d/2-.06)) for s_ in (-1,1)]; [L.box(.22,.75,d+.10,wm,s_*(w/2-.06),H+.45,0) for s_ in (-1,1)]
        if r.random()<.55:   # small teeth along the roof
            n=int(w/.85); [L.box(.42,.36,.24,wm,-w/2+(i+.5)*w/n,H+1.0,f-.05) for i in range(n)]; n2=int(d/.85); [L.box(.24,.36,.42,wm,s_*(w/2-.05),H+1.0,-d/2+(i+.5)*d/n2) for i in range(n2) for s_ in (-1,1)]
        [L.tube([(xx,H-.18,f-.1),(xx,H-.18,f+.32)],.065,'beam',6) for xx in np.arange(-w/2+.5,w/2-.3,.62)] if style=='mud' or r.random()<.4 else None
        for k,ln,_ in faces:
            n=max(1,int(ln/2.4))
            for fl in range(floors):
                for i in range(n):
                    u=-ln/2+(i+.5)*ln/n
                    if k==0 and fl==0 and door and i==n//2:   # the carved door
                        bx(k,u,1.25,.02,1.45,2.5,.10,'door'); bx(k,u,2.62,.07,1.95,.24,.20,'beam'); [bx(k,u+s_*.86,1.3,.07,.20,2.6,.18,'beam') for s_ in (-1,1)]; bx(k,u,1.25,.09,.07,2.4,.06,'gildw'); [bx(k,u+a,b,.09,.09,.09,.06,'gildw') for a in (-.45,-.2,.2,.45) for b in (.5,1.1,1.7,2.2)]; bx(k,u,.08,.35,2.2,.16,.7,'coping'); continue
                    if r.random()<(.72 if fl else .42): sw,shh=(.62,1.15) if fl else (.46,.62); vv=fl*fh+(1.75 if fl else 2.0); bx(k,u,vv,.005,sw,shh,.04,win()); [bx(k,u+s_*(sw/2+.06),vv,.04,.12,shh+.22,.10,wm) for s_ in (-1,1)]; bx(k,u,vv+shh/2+.10,.05,sw+.36,.14,.14,'beam' if r.random()<.5 else wm); fl and [bx(k,u+a,vv,.05,.025,shh,.025,'beam') for a in (-.16,0,.16)]
        if style=='coral' and floors>1 and r.random()<.45: L.box(w*.5,.12,1.0,'beam',0,fh+.1,f+.5); [L.box(.06,.85,.06,'beam',xx,fh+.55,f+.96) for xx in np.linspace(-w*.24,w*.24,9)]; L.box(w*.5,.07,.08,'beam',0,fh+1.0,f+.96)
    elif style in ('europe','brick'):
        L.box(w+.14,.30,d+.14,'trim',0,H-.05,0); rh=w*.36 if style=='europe' else .5
        if style=='europe':
            [L.quad((s_*(w/2+.35),H-.1,-d/2-.3),(s_*(w/2+.35),H-.1,d/2+.3),(0,H+rh,d/2+.3),(0,H+rh,-d/2-.3),'roof') for s_ in (-1,1)]; [L.raw([(-w/2,H,s_*d/2),(w/2,H,s_*d/2),(0,H+rh-.12,s_*d/2)],[[0,1,2]],wm) for s_ in (-1,1)]; L.box(.7,1.5,.7,'brick',w*.22,H+rh*.72,-d*.2)
        else: L.box(w+.2,rh,.3,wm,0,H+rh/2,f-.1); L.box(w+.5,.22,.55,'trim',0,H+rh,f+.02)
        for k,ln,_ in faces:
            n=max(1,int(ln/1.9))
            for fl in range(floors):
                for i in range(n):
                    u=-ln/2+(i+.5)*ln/n
                    if k==0 and fl==0 and door and i==n//2: bx(k,u,1.1,.03,1.05,2.2,.10,'doorb' if r.random()<.5 else 'door'); bx(k,u,2.32,.06,1.4,.2,.16,'trim'); bx(k,u,.08,.3,1.5,.16,.6,'coping'); continue
                    vv=fl*fh+1.75; bx(k,u,vv,.01,.86,1.45,.05,win()); bx(k,u,vv,.045,.05,1.45,.04,'white2'); [bx(k,u,vv+q,.045,.86,.045,.04,'white2') for q in (-.24,.24)]; [bx(k,u+s_*.47,vv,.03,.08,1.6,.09,'white2') for s_ in (-1,1)]; bx(k,u,vv-.80,.06,1.15,.10,.20,'trim'); bx(k,u,vv+.82,.05,1.1,.13,.14,'trim'); style=='europe' and [bx(k,u+s_*.78,vv,.05,.44,1.45,.06,'shut') for s_ in (-1,1)]
    elif style=='modern':
        [L.box(w+.25,.22,d+.25,'concrete',0,fl*fh,0) for fl in range(1,floors+1)]; L.box(2.4,1.8,2.4,wm,w*.18,H+.9,0); [L.lathe([[.55,0],[.55,1.2],[.5,1.25],[0,1.3]],'cark',(a,H+.3,b),14) for a,b in ((-w*.3,-d*.2),(-w*.1,d*.25))]
        for k,ln,_ in faces:
            n=max(1,int(ln/2.2))
            for fl in range(floors):
                for i in range(n):
                    u=-ln/2+(i+.5)*ln/n; vv=fl*fh+1.7; bx(k,u,vv,.01,1.5,1.45,.05,win() if lit else 'glassw'); bx(k,u,vv,.05,.05,1.45,.04,'cark'); bx(k,u,vv-.78,.06,1.62,.08,.16,'concrete')
                    if fl and k==0 and i%2==seed%2: bx(k,u,vv-1.2,.55,1.9,.12,1.1,'concrete'); bx(k,u,vv-.72,1.08,1.9,.85,.05,'glassw' if r.random()<.4 else wm)
    else:   # villa: low modern house with a wide roof
        L.box(w+1.4,.28,d+1.4,'uniw',0,H+.14,0); L.box(w*.5,.12,2.4,'uniw',0,fh-.2,f+1.1); [L.lathe([[.14,0],[.14,fh-.25]],'uniw',(s_*w*.22,0,f+2.1),14) for s_ in (-1,1)]
        for k,ln,_ in faces:
            n=max(1,int(ln/2.6))
            for fl in range(floors):
                for i in range(n):
                    u=-ln/2+(i+.5)*ln/n
                    if k==0 and fl==0 and i==n//2: bx(k,u,1.15,.03,1.3,2.3,.08,'door'); continue
                    vv=fl*fh+1.6; bx(k,u,vv,.01,1.5,1.3,.05,win() if lit else 'glassw'); bx(k,u,vv,.05,.06,1.3,.05,'uniw'); bx(k,u,vv+.70,.06,1.7,.12,.16,'uniw'); bx(k,u,vv-.70,.06,1.7,.12,.16,'uniw')
    return H
def street(g,style='coral',width=7.,z0=8.,z1=-70.,x=0.,seed=1,floors=(1,3),lit=0.,w=(5.5,8.5),d=(7,10),gap=.18,y=0.,far=True):
    """two rows of houses along z, seen from z0 towards z1; gives back the heights of the houses"""
    r=np.random.default_rng(seed)
    for sg in (-1,1):
        z=z0+r.uniform(0,2); k=0
        while z>z1:
            ww=r.uniform(*w); dd=r.uniform(*d); fl=int(r.integers(floors[0],floors[1]+1)); house(g,x+sg*(width/2+dd/2+r.uniform(0,.5)),z-ww/2,ww,dd,fl,style,-sg*np.pi/2,seed*100+k*2+(sg>0),y,lit); z-=ww+(r.uniform(1.6,3.0) if r.random()<gap else .02); k+=1
    if far:
        for k in range(7): fl=int(r.integers(floors[0],floors[1]+2)); house(g,x+(k-3)*8.5,z1-9-r.uniform(0,9),8.2,8.,fl,style,0.,seed*100+70+k,y,lit)
def town(g,style='coral',n=60,x0=-90,x1=90,z0=-30,z1=-110,seed=1,floors=(1,3),lit=0.,y=0.,keep=()):
    """a whole quarter seen from outside or above; y may be a height function"""
    r=np.random.default_rng(seed); P=[]
    for _ in range(n*30):
        if len(P)>=n: break
        px,pz=r.uniform(x0,x1),r.uniform(min(z0,z1),max(z0,z1))
        if all(abs(px-a)>8.6 or abs(pz-b)>8.6 for a,b in P) and all(np.hypot(px-a,pz-b)>q for a,b,q in keep): P.append((px,pz))
    for k,(px,pz) in enumerate(P): house(g,px,pz,r.uniform(5.5,8.5),r.uniform(5.5,8.5),int(r.integers(floors[0],floors[1]+1)),style,float(r.choice([0,np.pi/2,-np.pi/2])),seed*100+k,y(px,pz) if callable(y) else y,lit)
def mosque(g,x,z,s=1.,ry=0.,mat='coral',y=0.):   # only for stories that need it
    L=Loc(g,(x,y,z),ry); L.box(12*s,4.6*s,10*s,mat,0,2.3*s,0); L.box(12.4*s,.4*s,10.4*s,'coping',0,4.7*s,0); L.lathe([[2.9*s,4.8*s],[2.9*s,5.6*s],[3.05*s,6.2*s],[2.8*s,7.4*s],[1.9*s,8.6*s],[.7*s,9.35*s],[.12*s,9.7*s],[.05*s,10.3*s],[0,10.4*s]],mat,(0,0,0),30)
    for k in range(5): u=(k-2)*2.2*s; L.box(1.2*s,2.6*s,.12,'dark',u,1.5*s,5.0*s); L.lathe([[.6*s,-.05],[.6*s,.05]],'dark',(u,2.8*s,5.0*s),20,rotX(np.pi/2)); [L.box(.16*s,2.9*s,.3*s,'coping',u+a*.72*s,1.6*s,5.05*s) for a in (-1,1)]
    L.lathe([[1.15*s,0],[1.05*s,9*s],[1.5*s,9.3*s],[1.5*s,9.7*s],[.85*s,9.8*s],[.80*s,13*s],[1.0*s,13.2*s],[.75*s,14.2*s],[.15*s,15.3*s],[.03*s,16.2*s],[0,16.3*s]],mat,(7.6*s,0,3.4*s),22)
def dhow(M,L=16.,sail='sail',furled=False):
    """an Indian Ocean sailing ship, bow towards +x, water line y=0; finished arrays, place them with put()"""
    g=Geo(M); u=np.linspace(-1,1,41); w=L*.145*np.clip(1-np.abs(u)**2.6,0,1)**.62; w=np.where(u<-.55,np.maximum(w,L*.088*(1-.25*((-u-.55)/.45))),w); sh=L*(.095+.055*np.clip(u,0,1)**2.2+.10*np.clip(-u-.15,0,1)**1.6); ke=-L*.055+L*.02*u; R=[]
    for f in np.linspace(0,1,13): b=np.clip((u-.30)/.70,0,1); x=u*L/2+L*.155*f**1.1*b**1.3-L*.02*np.clip(-u-.8,0,1)*f; y=ke+(sh-ke)*f+(1-f)**2*b**2.2*L*.10; z=w*np.sin(np.clip(f*1.08,0,1)*np.pi/2)**.62*(1-.10*f**3); R.append(np.stack([x,y,z],-1))
    R=np.array(R)
    for sd in (1,-1): g.grid(R*np.array([1,1,sd]),'dhw'); t=R[-1]*np.array([1,1,sd]); g.tube(t+[0,.05,0],.0075*L,'dhw2',7); q=R[9]*np.array([1,1,sd]); g.tube(q+[0,0,.012*L*sd],.0045*L,'dhw2',6)
    t=R[-3]; g.grid(np.array([t*np.array([1,1,-1]),t]),'deck'); a=R[:,0]; g.grid(np.array([a*np.array([1,1,-1]),a]),'dhw'); g.box(L*.17,L*.012,L*.17,'dhw2',-L*.40,L*.185,0); [g.box(.05*L/8,L*.05,.05*L/8,'dhw2',x,L*.21,sg*L*.078) for x in np.linspace(-L*.47,-L*.33,6) for sg in (-1,1)]
    g.tube(np.array([R[k,-1] for k in range(5,13)])+[.01*L,0,0],.012*L,'dhw2',8); mx=L*.06; mt=np.array([mx+L*.085,L*.84,0]); g.tube([(mx,0,0),tuple(mt)],[.0165*L,.010*L],'dhw2',10)
    A,B=np.array([L*.47,L*.20,-.012*L]),np.array([-L*.33,L*1.02,-.03*L]); g.tube([tuple(A),tuple((A+B)/2+[0,-.012*L,0]),tuple(B)],[.006*L,.0125*L,.005*L],'dhw2',8)
    if furled: t=np.linspace(.03,.97,40); C=A+(B-A)*t[:,None]; g.tube(C+[0,-.018*L,0],.014*L*(1+.35*np.sin(t*60)),sail,9)
    else:
        S1=np.array([-L*.42,L*.17,L*.12]); n,m=30,22; X=[]
        for v in np.linspace(0,1,m):
            e0=A+(B-A)*np.linspace(0,1,n)[:,None]; low=A*(1-v)+S1*v; hi=B*(1-v)+S1*v; q=np.linspace(0,1,n)[:,None]; P=(A*(1-v)+(A*.15+S1*.85)*v)*(1-q)+hi*q if False else low*(1-q)+hi*q; bl=np.sin(np.pi*v)**.8*np.sin(np.pi*q[:,0])**.7; P=P+np.outer(bl,[0,0,L*.13]); P[:,1]+=-.012*L*np.sin(np.pi*q[:,0])*0; X.append(P)
        g.grid(np.array(X),sail); g.tube([tuple(S1),(-L*.44,L*.16,L*.06)],.0022*L,'rope',5)
    for p in ((-L*.36,L*.16,L*.075),(-L*.36,L*.16,-L*.075),(L*.10,L*.11,L*.125),(L*.10,L*.11,-L*.125),(L*.60,L*.17,0)): g.tube([tuple(mt),p],.0020*L,'rope',4)
    return g.pack()
def put(q,pos=(0,0,0),yaw=0.,roll=0.,pitch=0.,s=1.):   # move finished arrays: roll about the long (x) axis, pitch about z
    r=rotY(yaw)@rotZ(pitch)@rotX(roll); return [(q[0]*s@r.T+np.asarray(pos,float)).astype(np.float32),(q[1]@r.T).astype(np.float32)]+list(q[2:])
def add(g,q): g.v.append(q[0]); g.n.append(q[1]); g.u.append(q[2]); g.t.append(q[3]+g.c); g.k.append(q[4]); g.c+=len(q[0])
def _wheel(g,x,z,r=.33,w=.21,hub='chrome'): s_=np.sign(x) or 1.; g.lathe([[r*.55,-w/2],[r*.93,-w/2],[r,-w*.36],[r,w*.36],[r*.93,w/2],[r*.55,w/2]],'tyrem',(x,r,z),26,rotZ(np.pi/2),cap=False); g.lathe([[0,-.02],[r*.30,-.03],[r*.56,.0],[r*.58,.02]],hub,(x+s_*w*.38,r,z),20,rotZ(-s_*np.pi/2),cap=False); g.lathe([[0,0],[r*.57,0]],'tyrem',(x+s_*w*.30,r,z),18,rotZ(-s_*np.pi/2),cap=False)
def car(M,kind='sedan',body='carw',lights=False):
    """motor vehicles, front towards +z, wheels on y=0. kinds: sedan, old (1950s), jeep, pickup, van, truck, taxi, 1912"""
    if kind=='1912': return CL.motorcar(M,'lacq' if body=='carw' else body)
    g=Geo(M); K=dict(sedan=(4.5,1.78,.62,.98,1.44,(-1.55,-.75,.45,1.15)),taxi=(4.5,1.78,.62,.98,1.44,(-1.55,-.75,.45,1.15)),old=(4.9,1.85,.60,1.02,1.56,(-1.35,-.80,.35,.85)),jeep=(3.7,1.62,.72,1.08,1.80,(-1.70,-1.62,.42,.62)),pickup=(5.1,1.82,.74,1.08,1.76,(-.55,-.35,.75,1.35)),van=(4.9,1.92,.62,1.10,2.12,(-2.30,-2.20,1.25,1.95)),truck=(7.4,2.35,1.05,1.75,2.75,(1.35,1.45,3.0,3.45)))[kind]; L,W,y0,yb,yt,cb=K; n=15; zf,zr=L/2-L*.185,-L/2+L*.205; wr=.33 if kind not in ('truck','jeep','pickup') else .50 if kind=='truck' else .39
    if kind=='truck': g.box(.9,.25,L*.95,'cark',0,y0-.1,0); prof=[(L/2-.02,y0-.25,yb-.15),(L/2-.10,y0-.3,yb),(1.42,y0-.3,yb),(1.30,y0-.3,yb)]
    elif kind=='old': prof=[(L/2,y0-.22,.84),(L/2-.12,y0-.28,.96),(L/2-.8,y0-.30,1.03),(.8,y0-.30,1.06),(-.9,y0-.30,1.05),(-L/2+.7,y0-.30,.98),(-L/2+.12,y0-.26,.86),(-L/2,y0-.2,.76)]
    else: h_=yb; prof=[(L/2,y0-.20,h_-.30),(L/2-.10,y0-.34,h_-.17),(L/2-.75,y0-.36,h_-.05),(cb[3],y0-.36,h_),(cb[0],y0-.36,h_+.02),(-L/2+.10,y0-.32,h_-.04),(-L/2,y0-.18,h_-.16)]
    def ring(z,lo,hi,w): c=.10; a=[(-w,lo+c),(-w+.03,(lo+hi)/2-.02),(-w-.015,(lo+hi)/2+.06),(-w+.05,hi-c*.8),(-w+.16,hi),(0,hi+.035),(w-.16,hi),(w-.05,hi-c*.8),(w+.015,(lo+hi)/2+.06),(w-.03,(lo+hi)/2-.02),(w,lo+c),(w-.12,lo),(0,lo),(-w+.12,lo)]; return [(x,y,z) for x,y in a]
    R=[ring(z,lo,hi,W/2*(.90 if abs(z)>L/2-.05 else .985 if abs(z)>L/2-.3 else 1.)) for z,lo,hi in prof]; g.grid(np.array(R),body,closed=True); [g.raw(np.array(q+[tuple(np.mean(q,0))]),[[i,(i+1)%14,14] for i in range(14)],body) for q in (R[0],R[-1])]
    zc=cb; tw=W/2-.20
    if kind!='jeep':   # cabin: glass with a roof and pillars
        lo,hi=[(-W/2+.09,yb-.02,z) for z in zc],[(-tw+.02,yt-.05,z) for z in zc]; z0,z1,z2,z3=zc; g.quad((-W/2+.10,yb,z3),(W/2-.10,yb,z3),(tw,yt-.04,z2),(-tw,yt-.04,z2),'glassw'); g.quad((-W/2+.12,yb,z0),(W/2-.12,yb,z0),(tw,yt-.04,z1),(-tw,yt-.04,z1),'glassw' if kind!='van' else body)
        for sg in (-1,1):
            a,b=sg*(W/2-.085),sg*tw; g.quad((a,yb,z0),(a,yb,z3),(b,yt-.04,z2),(b,yt-.04,z1),'glassw' if kind!='van' else body); 
            if kind=='van': g.quad((a+.006*sg,yb+.05,z3-1.0),(a+.006*sg,yb+.05,z3-.15),(b+.012*sg,yt-.18,z2-.05),(b+.012*sg,yt-.18,z3-1.0),'glassw')
            [g.tube([(a,yb,p),(b,yt-.03,q)],.042,body,7) for p,q in ((z3,z2),(z0,z1))+(((z0+z3)/2-.05,(z1+z2)/2-.03),)*(kind not in ('pickup','van','truck'))]; g.tube([(b,yt-.02,z1),(b,yt-.02,z2)],.045,body,8)
            g.box(.02,.03,.16,'chrome',sg*(W/2+.012),yb-.13,(z0+z3)/2-.2)
        u=np.linspace(-1,1,9); g.grid(np.array([[(x*tw,yt-.03+.055*(1-x*x),z) for x in u] for z in (z1-.02,(z1+z2)/2,z2+.02)]),body)
    else: g.box(W*.95,.62,.05,'glassw',0,yb+.38,.55,rotX(-.12)); [g.tube([(sg*W*.46,yb,.55),(sg*W*.46,yt-.02,.45),(sg*W*.46,yt,-1.6),(sg*W*.46,yb,-1.72)],.030,'cark',7) for sg in (-1,1)]; g.box(W*.98,.05,2.15,'canvas',0,yt+.02,-.58); [g.box(.5,.5,.5,'cark',sg*.38,yb+.05,z_) for sg in (-1,1) for z_ in (-.1,-1.1)]; g.lathe([[.38,-.10],[.38,.10],[.20,.12],[0,.12]],'tyrem',(0,yb+.02,-L/2-.12),22,rotX(-np.pi/2))
    if kind=='pickup': g.box(W-.20,.05,1.75,'cark',0,yb-.28,-1.60); [g.box(.07,.40,1.85,body,sg*(W/2-.05),yb+.02,-1.62) for sg in (-1,1)]; g.box(W-.1,.40,.07,body,0,yb+.02,-L/2+.06)
    if kind=='truck': g.box(W+.10,.14,4.7,'crate',0,y0+.30,-1.25); [g.box(.07,.95,4.7,'crate',sg*(W/2+.02),y0+.85,-1.25) for sg in (-1,1)]; [g.tube([(sg*(W/2),y0+1.3,z),(sg*(W/2),2.7,z),(sg*(W/2)*.7,3.15,z),(0,3.3,z)],.03,'cark',5) for sg in (-1,1) for z in np.linspace(-3.5,1.0,5)]; X=[[(x,y,z) for x,y in ((-W/2-.04,y0+1.1),(-W/2-.02,2.72),(-W/2*.70,3.18),(0,3.34),(W/2*.70,3.18),(W/2+.02,2.72),(W/2+.04,y0+1.1))] for z in np.linspace(-3.55,1.05,14)]; g.grid(np.array(X),'canvas')
    if kind=='taxi': g.box(.42,.16,.20,'cl3',0,yt+.10,-.1)
    for z in (zf,zr)+((zr+1.15,) if kind=='truck' else ()): [_wheel(g,sg*(W/2-.10),z,wr,.22 if kind!='truck' else .30) for sg in (-1,1)]; [g.lathe([[wr*1.12,-.14],[wr*1.24,-.14],[wr*1.24,.02]],'cark',(sg*(W/2-.12),wr,z),24,rotZ(np.pi/2),cap=False) for sg in (-1,1)] if kind!='truck' else None
    for sg in (-1,1): g.lathe([[0,.05],[.075,.04],[.10,0]],'lampw' if lights else 'headl',(sg*W*.36,yb-.27,L/2-.01),16,rotX(np.pi/2),cap=False); g.box(.20,.09,.03,'taill',sg*W*.37,yb-.24,-L/2-.005)
    g.box(W*.92,.10,.10,'chrome' if kind=='old' else 'cark',0,y0-.16,L/2+.05); g.box(W*.92,.10,.10,'chrome' if kind=='old' else 'cark',0,y0-.16,-L/2-.05); g.box(W*.46,.15,.03,'cark',0,yb-.30,L/2+.0); kind=='old' and [g.box(W*.44,.018,.04,'chrome',0,yb-.35+.05*k,L/2+.02) for k in range(3)]; return g.pack()
def plane(M,kind='prop',body='alu',L=14.,lit=False,gear=False):
    """an aeroplane, nose towards +z, y=0 at the middle of the body. kinds: prop (two engines), jet (airliner: L=30..45), small. lit: windows shine; gear: wheels down, then it stands on the ground at y=.111*L (jet: .097*L)"""
    g=Geo(M); r=L*dict(prop=.062,jet=.050,small=.055)[kind]; big=kind=='jet'; hy=L*(.097 if big else .111); PR_=[[0,-.5],[.20,-.485],[.45,-.40],[.86,-.22],[1.,-.05],[1.,.22],[.90,.34],[.62,.43],[.30,.485],[0,.5]] if not big else [[0,-.5],[.16,-.49],[.42,-.42],[.80,-.27],[1.,-.13],[1.,.36],[.95,.405],[.80,.447],[.55,.478],[.28,.495],[0,.5]]
    rz=lambda z: float(np.interp(z/L,[q[1] for q in PR_],[q[0] for q in PR_]))*r; zz=np.unique(np.r_[np.linspace(-.5,.5,41),[q[1] for q in PR_]]); g.lathe([[max(0.,rz(q*L)),q*L] for q in zz],body,(0,0,0),34,rotX(np.pi/2)); sp=L*(.62 if not big else .50); sw=L*(.02 if not big else .24); dy=.09 if kind!='small' else .06
    def wing(x0,x1,z0,c0,c1,y0,dy_,sw_,th=.012,vert=False):
        for sg in ((-1,1) if not vert else (1,)):
            X=[]
            for f in np.linspace(0,1,9): x=x0+(x1-x0)*f; c=c0+(c1-c0)*f; zc=z0-sw_*f; q=np.linspace(0,2*np.pi,21); X.append([(sg*x,y0+dy_*f+L*th*(1-.6*f)*np.sin(a)*(1+.5*np.cos(a)),zc+c/2*np.cos(a)) if not vert else (L*th*(1-.5*f)*np.sin(a),y0+x,zc+c/2*np.cos(a)) for a in q])
            g.grid(np.array(X),body)
    wing(0,sp,L*.07,L*.20,L*.085,-r*.35,L*dy*.5,sw); wing(0,L*.19,-L*.43,L*.10,L*.055,r*.25,0,L*.04); wing(0,L*.17,-L*.42,L*.14,L*.07,r*.4,0,L*.07,.010,True); wm='litw' if lit else 'windark'
    if kind!='small':
        ww,wh,st,zs=(.012*L,.022*L,.045*L,(-.16,.30)) if L<20 else (.25,.37,.56,(-.30,.36))
        for sg in (-1,1):
            for z in np.arange(L*zs[0],L*zs[1],st):
                R=rz(z); yy=r*.26
                if R>yy*1.2: xx=np.sqrt(R*R-yy*yy); g.box(.05 if L>=20 else .012*L,wh,ww,wm,sg*(xx-.004*L*(L<20)),yy,z,rotZ(-sg*np.arcsin(yy/R)*-1.))
        for z in ((L*.392,-L*.315) if big else ()): R=rz(z); g.box(2*R*.995,1.75,.86,'cark',0,r*.02,z); g.box(2*R*1.004,1.66,.78,body,0,r*.02,z)   # doors
    a0,a1,z0_,z1_=(.62,np.pi-.62,.432,.452) if big else (.35,np.pi-.35,.345,.425); X=[[((rz(q*L)*1.012+.004)*np.cos(a),(rz(q*L)*1.012+.004)*np.sin(a),q*L) for a in np.linspace(a0,a1,15)] for q in np.linspace(z0_,z1_,6)]; g.grid(np.array(X),'glassw' if not lit else 'litc')
    [g.box(.05,.05+rz(z1_*L)*.0,L*(z1_-z0_)*1.1,body,(rz(.5*(z0_+z1_)*L)+.02)*np.cos(a),(rz(.5*(z0_+z1_)*L)+.02)*np.sin(a),.5*(z0_+z1_)*L,rotX(np.arctan2(rz(z0_*L)-rz(z1_*L),(z1_-z0_)*L)*np.sin(a))) for a in np.linspace(a0,a1,5)[1:-1]] if big else None
    def prop(x,y,z,R): g.lathe([[0,.06*R],[.09*R,.02*R],[.10*R,-.1*R]],'cark',(x,y,z),14,rotX(np.pi/2)); [g.box(.10*R,R*.94,.02*R,'cark',x+np.sin(a)*R*.5,y+np.cos(a)*R*.5,z,rotZ(-a)) for a in (.4,.4+2.094,.4+4.189)]
    if kind=='small': prop(0,0,L*.505,L*.10)
    else:
        for sg in (-1,1): x=sg*sp*.36; y=-r*.30+(0 if kind=='prop' else -r*.95); z=L*(.16 if kind=='prop' else .05); g.lathe([[0,-L*.10],[r*.36,-L*.07],[r*.52,0],[r*.50,L*.055],[r*.42,L*.065]],body,(x,y,z),24,rotX(np.pi/2)); prop(x,y,z+L*.072,L*.115) if kind=='prop' else g.lathe([[0,.03*L],[r*.10,.0],[r*.40,.0]],'cark',(x,y,z+L*.058),22,rotX(np.pi/2),cap=False)
    if gear:
        wr=L*(.017 if big else .032)
        for x,z in ((0,L*(.39 if big else -.40)),(-L*(.075 if big else .20),L*.02),(L*(.075 if big else .20),L*.02)):
            w=wr*(.8 if x==0 else 1.); g.tube([(x,-r*.5,z),(x,-hy+w,z)],.010*L*(1 if big else .8),'chrome',9); [g.lathe([[w*.4,-w*.28],[w*.92,-w*.28],[w,-w*.15],[w,w*.15],[w*.92,w*.28],[w*.4,w*.28]],'tyrem',(x+k*w*.62,-hy+w,z),20,rotZ(np.pi/2),cap=True) for k in ((-1,1) if big else (0,))]
    return g.pack()
def sculpt(parts,h=.045,k=.055):
    """a smooth statue from round rods: parts = (x,y,z,r, x,y,z,r); neighbouring rods melt together"""
    P=np.array(parts,float); lo=np.minimum(P[:,:3]-P[:,3:4],P[:,4:7]-P[:,7:8]).min(0)-3*h; hi=np.maximum(P[:,:3]+P[:,3:4],P[:,4:7]+P[:,7:8]).max(0)+3*h; n=np.ceil((hi-lo)/h).astype(int)+1; G=np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij'),-1).astype(np.float32); S=np.zeros(G.shape[:3],np.float32)
    for q in P: a,b=q[:3],q[4:7]; d=b-a; l=float(d@d)+1e-9; t=np.clip(((G-a)@d)/l,0,1); D=np.linalg.norm(G-(a+t[...,None]*d),axis=-1)-(q[3]+(q[7]-q[3])*t); S+=np.exp(-np.clip(D/k,-30,30))
    F=-k*np.log(S+1e-20); ins=F<0; C=[(a,b,c) for a in (0,1) for b in (0,1) for c in (0,1)]; c8=np.stack([F[a:n[0]-1+a,b:n[1]-1+b,c:n[2]-1+c] for a,b,c in C],-1); act=(c8<0).any(-1)&(c8>=0).any(-1); I=np.argwhere(act); v=c8[act]; pos=np.zeros((len(I),3)); cnt=np.zeros(len(I))
    for i in range(8):
        for j in range(i+1,8):
            if sum(abs(np.subtract(C[i],C[j])))!=1: continue
            m=(v[:,i]<0)!=(v[:,j]<0); t=v[m,i]/(v[m,i]-v[m,j]); pos[m]+=np.array(C[i])+t[:,None]*np.subtract(C[j],C[i]); cnt[m]+=1
    V=lo+h*(I+pos/cnt[:,None]); idx=-np.ones(act.shape,int); idx[act]=np.arange(len(I)); T=[]
    for ax in range(3):
        a=np.moveaxis(ins,ax,0); b=np.moveaxis(idx,ax,0); s=a[:-1]!=a[1:]; e=np.argwhere(s[:,1:-1,1:-1])+[0,1,1]; q=[b[e[:,0],e[:,1]+p,e[:,2]+r] for p,r in ((-1,-1),(0,-1),(0,0),(-1,0))]; Q=np.stack(q,1); Q=Q[(Q>=0).all(1)]; T+=[Q[:,[0,1,2]],Q[:,[0,2,3]]]
    T=np.concatenate(T).astype(np.int32); gr=np.stack(np.gradient(F,h),-1); g3=[cv2_interp(gr[...,i],(V-lo)/h) for i in range(3)]; N=np.stack(g3,1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl=(fn*N[T[:,0]]).sum(1)<0; T[fl]=T[fl][:,[0,2,1]]; return V.astype(np.float32),N.astype(np.float32),T
def cv2_interp(F,P): from scipy.ndimage import map_coordinates; return map_coordinates(F,P.T,order=1,mode='nearest')
_M=lambda L: L+[(-a,b,c,r,-d,e,f,q) for a,b,c,r,d,e,f,q in L if a!=0 or d!=0]
ANIMALS=dict(
 camel=_M([(0,1.46,-.52,.33,0,1.44,.50,.34),(0,1.34,-.10,.36,0,1.32,.30,.35),(0,1.70,-.10,.27,0,1.93,-.12,.13),(0,1.42,-.74,.26,0,1.44,-.5,.30),(0,1.34,.66,.26,0,1.38,.4,.3),(0,1.44,.78,.20,0,1.26,1.16,.140),(0,1.26,1.16,.140,0,1.52,1.52,.115),(0,1.52,1.52,.115,0,2.00,1.68,.092),(0,2.07,1.70,.112,0,2.02,1.96,.080),(0,2.02,1.96,.080,0,1.955,2.12,.066),(.075,2.17,1.66,.024,.105,2.23,1.63,.012),(.17,1.20,.56,.130,.16,.74,.55,.075),(.16,.74,.55,.078,.155,.62,.555,.066),(.155,.62,.555,.056,.15,.14,.55,.042),(.15,.05,.55,.058,.15,.045,.66,.060),(.18,1.26,-.62,.185,.17,.88,-.70,.092),(.17,.88,-.70,.080,.16,.64,-.86,.056),(.16,.64,-.86,.054,.155,.14,-.77,.040),(.155,.05,-.76,.055,.155,.045,-.66,.058),(0,1.44,-.98,.036,0,1.00,-1.08,.018),(0,1.00,-1.08,.020,0,.86,-1.08,.034)]),
 horse=_M([(0,1.22,-.55,.27,0,1.20,.42,.27),(0,1.13,-.05,.29,0,1.14,.30,.28),(0,1.26,-.68,.25,0,1.24,-.45,.27),(0,1.14,.55,.24,0,1.24,.40,.25),(0,1.34,.55,.19,0,1.72,.92,.115),(0,1.72,.92,.115,0,1.92,1.04,.095),(0,1.93,1.05,.110,0,1.80,1.24,.085),(0,1.80,1.24,.080,0,1.58,1.42,.062),(.05,2.02,1.00,.022,.06,2.12,.99,.010),(0,1.52,.62,.05,0,1.98,.92,.045),(.14,1.02,.50,.120,.13,.62,.50,.064),(.13,.62,.50,.062,.125,.16,.50,.040),(.125,.05,.53,.052,.125,.04,.57,.050),(.15,1.10,-.62,.175,.14,.72,-.66,.080),(.14,.72,-.66,.066,.135,.54,-.80,.050),(.135,.54,-.80,.048,.13,.16,-.72,.038),(.13,.05,-.70,.050,.13,.04,-.66,.050),(0,1.32,-.92,.05,0,.95,-1.06,.065),(0,.95,-1.06,.065,0,.55,-1.04,.030)]),
 cow=_M([(0,1.02,-.62,.29,0,1.02,.50,.29),(0,.92,-.10,.34,0,.94,.25,.32),(0,1.22,.42,.20,0,1.30,.36,.10),(0,1.12,-.78,.23,0,1.08,-.5,.28),(0,1.06,.66,.22,0,1.18,.98,.145),(0,1.20,1.02,.135,0,1.08,1.30,.090),(0,1.08,1.30,.088,0,1.02,1.38,.078),(.08,1.30,1.00,.026,.22,1.44,1.00,.020),(.22,1.44,1.00,.020,.22,1.62,1.04,.009),(.10,1.22,.98,.030,.24,1.18,.96,.022),(.15,.86,.48,.110,.14,.48,.48,.060),(.14,.48,.48,.056,.135,.10,.48,.040),(.135,.04,.50,.048,.135,.04,.54,.045),(.16,.90,-.66,.150,.15,.56,-.68,.072),(.15,.56,-.68,.060,.145,.42,-.78,.050),(.145,.42,-.78,.046,.14,.10,-.72,.036),(.14,.04,-.70,.046,.14,.04,-.66,.044),(0,1.16,-1.0,.03,0,.60,-1.06,.016),(0,.60,-1.06,.018,0,.48,-1.06,.034)]),
 goat=_M([(0,.62,-.30,.145,0,.62,.24,.145),(0,.58,0,.165,0,.58,.1,.16),(0,.68,.30,.11,0,.88,.46,.072),(0,.90,.48,.075,0,.84,.62,.045),(.03,.97,.45,.014,.06,1.08,.36,.006),(.05,.92,.44,.014,.13,.88,.42,.008),(.075,.52,.24,.055,.07,.26,.24,.028),(.07,.26,.24,.026,.07,.04,.24,.022),(.08,.56,-.32,.080,.075,.32,-.36,.034),(.075,.32,-.36,.028,.07,.04,-.34,.022),(0,.72,-.44,.02,0,.76,-.52,.012)]))
_an={}
def animal(M,kind='camel',mat='beast',load=None):
    """a standing animal, head towards +z. load: 'pack' (sacks and mats) or 'saddle'"""
    if kind not in _an: _an[kind]=sculpt(ANIMALS[kind],.040 if kind!='goat' else .020,.045 if kind!='goat' else .022)
    v,n,t=_an[kind]; g=Geo(M); g.raw(v,t,mat,n=n); top=1.62 if kind=='camel' else 1.42 if kind=='horse' else 1.3
    if load=='pack': [g.lathe([[0,-.52],[.20,-.47],[.27,-.2],[.27,.2],[.20,.47],[0,.52]],'sack',(sg*.50,top-.32,-.12),16,rotX(np.pi/2)) for sg in (-1,1)]; [g.tube([(-.72,top-.30,z),(-.45,top+.16,z),(0,top+(.44 if kind=='camel' else .02),z),(.45,top+.16,z),(.72,top-.30,z)],.022,'rope',6) for z in (-.42,.18)]; [g.lathe([[.10,-.75],[.11,0],[.10,.75]],'mat1',(sg*.33,top+.12,-.12),12,rotX(np.pi/2)) for sg in (-1,1)]
    if load=='saddle': u=np.linspace(-1,1,13); g.grid(np.array([[(np.sin(a*1.15)*.40,top-.08+.16*np.cos(a*1.3)-(.02 if abs(a)<.5 else 0),z) for a in u] for z in np.linspace(-.42,.34,7)]),'cl1'); g.lathe([[.22,0],[.24,.07],[.10,.14],[0,.15]],'leather',(0,top+.10,-.02),18,sz=1.4)
    return g.pack()
def smooth_(P,n=4):   # a soft profile through the given points
    P=np.asarray(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2): u=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u**2+(-a+3*b-3*c+d)*u**3))
    o=np.vstack(o+[P[-1:]]); o[:,0]=np.maximum(o[:,0],0); return o.tolist()
def jar(g,x,z,h=.6,y=0.,mat='clay'): g.lathe(smooth_([[.18*h,0],[.34*h,.16*h],[.42*h,.45*h],[.34*h,.74*h],[.15*h,.88*h],[.16*h,.96*h],[.21*h,h],[.13*h,.99*h]]),mat,(x,y,z),30)
def basket(g,x,z,r=.32,h=.30,y=0.,fill='fruit',rng=None):
    g.lathe([[r*.75,0],[r*.95,h*.5],[r,h],[r*.94,h],[r*.88,h*.7]],'basket',(x,y,z),20); q=rng or np.random.default_rng(int(abs(x*50)+abs(z*70)))
    if fill: [g.lathe([[0,-.062],[.05,-.038],[.064,0],[.05,.038],[0,.062]],fill,(x+a*np.cos(b),y+h*.92+.05*(1-a/r),z+a*np.sin(b)),9) for a,b in zip(q.uniform(0,r*.75,16),q.uniform(0,6.28,16))]
def sacks(g,x,z,n=5,y=0.,seed=0): r=np.random.default_rng(seed+5); [g.lathe(smooth_([[0,0],[.20,.02],[.27,.16],[.27,.40],[.20,.58],[.07,.64],[.10,.72],[0,.72]]),'sack',(x+r.uniform(-.55,.55),y,z+r.uniform(-.45,.45)),26,rotZ(r.uniform(-.12,.12))) for _ in range(n)]
def clothrolls(g,x,y,z,n=7,L=.9,seed=0): r=np.random.default_rng(seed+2); [g.lathe([[0,-L/2],[.075,-L/2],[.080,0],[.075,L/2],[0,L/2]],f'cl{int(r.integers(1,6))}',(x+(k%4)*.17-.26+(.085 if k>=4 else 0),y+.08+(.145 if k>=4 else 0),z+r.uniform(-.05,.05)),12,rotX(np.pi/2)) for k in range(n)]
def stall(g,x,z,ry=0.,seed=0,y=0.,w=2.6,kind=None):   # a market stand with an awning; its front looks along +z
    r=np.random.default_rng(seed+11); L=Loc(g,(x,y,z),ry); c=f'cl{int(r.integers(1,6))}'; [L.tube([(sx*w/2,0,sz),(sx*w/2,2.35 if sz<0 else 1.98,sz)],.035,'beam',7) for sx in (-1,1) for sz in (-.8,.9)]; u=np.linspace(-1,1,15); L.grid(np.array([[(a*(w/2+.22),2.42-.25*(b+.8)-.07*np.sin(np.pi*(b+.8)/1.9)*np.cos(a*3)-.05*np.abs(np.sin(a*7)),b) for a in u] for b in np.linspace(-.95,1.15,9)]),c); L.grid(np.array([[(a*(w/2+.22),1.93-.05*np.abs(np.sin(a*7))-d*(.24+.03*np.sin(a*21)),1.15) for a in u] for d in (0,1)]),c)
    L.box(w,.07,.95,'crate',0,.78,.25); [L.box(.07,.78,.07,'beam',sx*(w/2-.1),.39,sz) for sx in (-1,1) for sz in (-.15,.65)]; k=kind or ['cloth','fruit','pots'][int(r.integers(3))]
    if k=='cloth': [clothrolls(g,*L.at((a,.815,.25)),7,.8,seed+i) for i,a in enumerate((-w*.30,.0,w*.30))]
    elif k=='fruit': [basket(g,L.at((a,0,b))[0],L.at((a,0,b))[2],.24,.20,y+.815,'fruit' if i%2 else 'leaf2',r) for i,(a,b) in enumerate(((-w*.34,.1),(-w*.12,.35),(w*.12,.1),(w*.34,.35)))]
    else: [jar(g,L.at((a,0,b))[0],L.at((a,0,b))[2],r.uniform(.28,.5),y+.815) for a,b in zip(np.linspace(-w*.42,w*.42,7),r.uniform(.0,.5,7))]
    sacks(g,*(L.at((-w*.62,0,.7))[[0,2]]),3,y,seed); basket(g,*(L.at((w*.62,0,.9))[[0,2]]),.34,.32,y,'fruit' if k!='fruit' else None,r)
def fire(g,x,z,s=1.,y=0.,seed=0,i=0):   # a small camp fire; call it every frame with i so that it lives
    r=np.random.default_rng(seed); [g.tube([(x+.34*s*np.cos(a),y+.05*s,z+.34*s*np.sin(a)),(x-.06*s*np.cos(a),y+.20*s,z-.06*s*np.sin(a))],.045*s,'ember' if k%2 else 'beam',7) for k,a in enumerate(np.linspace(0,6.28,7)[:-1])]; [g.lathe([[.0,0],[.11*s,.04*s],[.10*s,.12*s],[0,.15*s]],'rock',(x+.52*s*np.cos(a),y,z+.52*s*np.sin(a)),8,smooth=False) for a in np.linspace(0,6.28,11)[:-1]]
    for k in range(6): a=r.uniform(0,6.28); d=r.uniform(0,.13)*s; h=(.34+.26*np.sin(i*.31+k*1.7)*np.sin(i*.17+k)+.12*r.uniform())*s*(1.25 if k==0 else 1.); w=.085*s; sx=.05*s*np.sin(i*.23+k*2.1); P=[(x+d*np.cos(a),y+.08*s,z+d*np.sin(a)),(x+d*np.cos(a)+sx*.3,y+.08*s+h*.4,z+d*np.sin(a)),(x+d*np.cos(a)*.6+sx,y+.08*s+h*.8,z+d*np.sin(a)*.6),(x+sx*1.8,y+.08*s+h*1.12,z)]; g.tube(P,[w*.8,w,w*.5,.004],'fire2' if k%2 else 'fire',8)
def lantern(g,x,y,z,s=1.,mat='lampw'): g.lathe([[.085*s,0],[.085*s,.025*s]],'brass',(x,y,z),14); g.lathe([[.055*s,.03*s],[.070*s,.10*s],[.055*s,.17*s]],mat,(x,y,z),14,cap=False); g.lathe([[.085*s,.175*s],[.05*s,.21*s],[.02*s,.23*s],[0,.235*s]],'brass',(x,y,z),14); [g.tube([(x+.075*s*np.cos(a),y+.02*s,z+.075*s*np.sin(a)),(x+.075*s*np.cos(a),y+.18*s,z+.075*s*np.sin(a))],.006*s,'brass',5) for a in np.linspace(0,6.28,5)[:-1]]; g.tube([(x-.05*s,y+.22*s,z),(x,y+.32*s,z),(x+.05*s,y+.22*s,z)],.006*s,'brass',5)
def streetlamp(g,x,z,h=4.2,y=0.,on=True,arm=(1,0)):   # gives back the place of the light, under the lantern
    a=np.array([arm[0],0,arm[1]],float); a/=np.linalg.norm(a)+1e-9; g.lathe([[.16,0],[.16,.25],[.09,.4],[.06,1.],[.05,h]],'iron',(x,y,z),12); P=np.array([x,y+h,z]); e=P+a*.62; g.tube([tuple(P),tuple(P+[0,.28,0]+a*.2),tuple(P+[0,.36,0]+a*.45),tuple(e+[0,.26,0])],.03,'iron',7); g.lathe([[.20,-.02],[.16,.10],[.05,.20],[.03,.28]],'iron',tuple(e),14,cap=False); g.lathe([[0,-.13],[.09,-.10],[.12,-.02],[.10,.03]],'lampw' if on else 'headl',tuple(e),14,cap=False); return e-[0,.20,0]
# ---------------------------------------------------------------- inside
def room(g,w=8.,d=7.,h=3.4,style='plaster',window='left',lit='day',carpet=False,wall=None,floor=None,open_front=True):
    """a room: x from -w/2 to w/2, z from -d/2 (back wall) to d/2 (open side, the camera looks in from there). window: 'left','back','right' or None
    styles: plaster, coral (old coast house with niches), mud, palace (columns, arches), office, cell, modern, hall. gives back the centre of the window"""
    W={'plaster':'plaster','coral':'coral','mud':'mudw','palace':'marb','office':'plaster','cell':'concrete','modern':'uniw','hall':'render'}[style]; W=wall or W; F_=floor or {'plaster':'floorw','coral':'coral2','mud':'earth','palace':'tile','office':'floorw','cell':'concrete','modern':'floorw','hall':'floorw'}[style]; x0,x1,z0,z1=-w/2,w/2,-d/2,d/2; e_=.25; g.quad((x0-e_,0,z1+e_),(x1+e_,0,z1+e_),(x1+e_,0,z0-e_),(x0-e_,0,z0-e_),F_); C_='ceil' if style not in ('mud','coral') else 'beam'; g.quad((x0-e_,h,z0-e_),(x1+e_,h,z0-e_),(x1+e_,h,z1+e_),(x0-e_,h,z1+e_),'ceil'); ww,wh,wy=(1.3,1.9,1.95) if style not in ('cell','mud') else (.7,.6,2.35); wn=dict(left=((x0,wy,0),1),right=((x1,wy,0),-1),back=((0,wy,z0),0)).get(window)
    def wall_(side):
        ax=side in ('left','right'); L=d if ax else w; P=(lambda u,v: (x0 if side=='left' else x1,v,u)) if ax else (lambda u,v: (u,v,z0)); a,b=-L/2-e_,L/2+e_; flip=side=='left'
        def q(u0,v0,u1,v1): p=[P(u0,v0),P(u1,v0),P(u1,v1),P(u0,v1)]; g.quad(*(p[::-1] if flip else p),W)
        if window==side: q(a,-e_,b,wy-wh/2); q(a,wy+wh/2,b,h+e_); q(a,wy-wh/2,-ww/2,wy+wh/2); q(ww/2,wy-wh/2,b,wy+wh/2)
        else: q(a,-e_,b,h+e_)
        o_=.14; W_o=(lambda u,v: (x0-o_ if side=='left' else x1+o_,v,u)) if ax else (lambda u,v: (u,v,z0-o_)); gb=lambda u0,v0,u1,v1: g.quad(W_o(u0,v0),W_o(u1,v0),W_o(u1,v1),W_o(u0,v1),'gobo')   # an unseen outer shell that keeps the light out of the corners
        if window==side: k_=.10; gb(a-.3,-e_,b+.3,wy-wh/2-k_); gb(a-.3,wy+wh/2+k_,b+.3,h+.6); gb(a-.3,wy-wh/2-k_,-ww/2-k_,wy+wh/2+k_); gb(ww/2+k_,wy-wh/2-k_,b+.3,wy+wh/2+k_)
        else: gb(a-.3,-e_,b+.3,h+.6)
    [wall_(s_) for s_ in ('left','right','back')]; g.quad((x0-.6,h+.15,z0-.6),(x1+.6,h+.15,z0-.6),(x1+.6,h+.15,z1+.3),(x0-.6,h+.15,z1+.3),'gobo')
    if wn:
        (cx,cy,cz),sg=wn; T=.34; rt=None if window=='back' else rotY(np.pi/2); out=np.array([-1,0,0]) if window=='left' else np.array([1,0,0]) if window=='right' else np.array([0,0,-1]); al=np.array([0,0,1.]) if window!='back' else np.array([1.,0,0]); c=np.array([cx,cy,cz])+out*T/2
        for s_ in (-1,1): p=c+al*s_*(ww/2+.03); g.box(.09,wh+.1,T,'dark' if style!='modern' else 'uniw',*p,rt); p=c+[0,s_*(wh/2+.03),0]; g.box(ww+.14,.09,T,'dark' if style!='modern' else 'uniw',*p,rt)
        if style=='cell': [g.box(.03,wh,.03,'iron',*(c+al*k*.13)) for k in range(-2,3)]
        else: g.box(.05,wh,.05,'dark',*c); g.box(ww,.05,.05,'dark',*(c+[0,.2,0]),rt)
        o=c+out*.5; q=[o+al*a*(ww/2+.7)+np.array([0,b*(wh/2+.7),0]) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]; g.quad(*[tuple(p) for p in q],'winglass' if lit=='day' else 'windark')
    if style in ('mud','coral'): [g.tube([(x0,h-.09,z),(x1,h-.09,z)],.075,'beam',7) for z in np.arange(z0+.4,z1,.75)]
    if style in ('plaster','office','hall'): g.box(w,1.0,.05,'wains',0,.5,z0+.025); g.box(w,.06,.08,'dark',0,1.03,z0+.04); [g.box(.05,1.0,d,'wains',s_*(w/2-.025),.5,0) for s_ in (-1,1) if not (window in ('left','right') and (s_<0)==(window=='left') and False)]; [g.box(.08,.06,d,'dark',s_*(w/2-.04),1.03,0) for s_ in (-1,1)]
    if style=='coral':
        for k,x in enumerate(np.linspace(x0+1.1,x1-1.1,5)):   # niches with lamps and jars
            if window=='back' and abs(x)<1.1: continue
            g.box(.62,.95,.05,'coral2',x,1.75,z0+.01); [g.box(.09,1.1,.12,'coral',x+s_*.36,1.75,z0+.05) for s_ in (-1,1)]; g.box(.82,.12,.14,'coral',x,2.30,z0+.06); g.box(.74,.05,.16,'beam',x,1.29,z0+.08); jar(g,x+.02,z0+.12,.34,1.32,['clay','brass','clay','gildw','brass'][k])
    if style=='palace':
        for x in np.linspace(x0+1.,x1-1.,5): g.lathe([[.26,0],[.26,.12],[.19,.2],[.17,h-.75],[.24,h-.6],[.30,h-.5],[.30,h-.42]],'marb',(x,0,z0+1.1),24)
        X=np.linspace(x0+1.,x1-1.,5)
        for a,b in zip(X[:-1],X[1:]): t=np.linspace(0,np.pi,19); m=(a+b)/2; R=(b-a)/2-.12; P=[(m+R*np.cos(q),h-.45+R*.42*np.sin(q),z0+1.1) for q in t]; g.tube(P,.10,'gildw',8)
        g.box(w,.42,.5,'marb',0,h-.05,z0+1.1)
    if style=='cell': [g.tube([(x,0,z1-.6),(x,h,z1-.6)],.022,'iron',7) for x in np.arange(x0+.1,x1,.16)] if not open_front else None
    if carpet: rug(g,0,.2,min(w*.6,4.2),min(d*.5,2.8))
    return (np.array(wn[0]) if wn else None)
def rug(g,x,z,w=3.2,d=2.1,ry=0.,y=.006,mat='carpet'):   # a woven carpet: borders, a field of small diamonds
    L=Loc(g,(x,y,z),ry); o='carpet2' if mat=='carpet' else 'carpet'; L.box(w,.018,d,mat,0,.009,0); a,b=w-.16,d-.16
    for i,m in enumerate(('wovg',o,'wovg',mat)): L.box(a,.004,b,m,0,.0195+.0012*i,0); q=(.05,.26,.05,0)[i]; a-=q; b-=q
    nx,nz=max(2,int(a/.42)),max(1,int(b/.42)); [L.box(.11,.004,.11,('wovg',o)[(i+k)%2],-a/2+(i+.5)*a/nx,.0245,-b/2+(k+.5)*b/nz,rotY(np.pi/4)) for i in range(nx) for k in range(nz)]; [L.box(.022,.006,d*.98,'cl4',s_*(w/2+.012),.006,0) for s_ in (-1,1)]
def cushion(g,x,z,w=.8,d=.42,h=.20,ry=0.,y=0.,mat='cl1',rot=None): 
    L=Loc(g,(x,y,z),ry); th=np.linspace(0,2*np.pi,28,endpoint=False); f=lambda t: np.sign(np.cos(t))*np.abs(np.cos(t))**.45; q=lambda t: np.sign(np.sin(t))*np.abs(np.sin(t))**.45; X=np.array([np.stack([f(th)*w/2*np.cos(p)**.5,h/2+h/2*np.sin(p)+0*th,q(th)*d/2*np.cos(p)**.5],-1) for p in np.linspace(-np.pi/2+.02,np.pi/2-.02,9)]); X=X if rot is None else (X-[0,h/2,0])@rot.T+[0,h/2,0]; L.grid(X,mat,closed=True)
def majlis(g,w=6.,z=-2.6,mat='cl1',y=0.):   # low seats along the back wall with cushions
    g.box(w,.24,.85,'crate',0,y+.12,z); [cushion(g,x,z,1.15,.84,.16,0,y+.24,mat) for x in np.arange(-w/2+.6,w/2,1.18)]; [cushion(g,x,z-.30,.72,.46,.17,0,y+.52,f'cl{2+k%4}',rotX(1.15)) for k,x in enumerate(np.arange(-w/2+.45,w/2,.82))]
def table(g,x,z,w=1.6,d=.8,h=.76,ry=0.,mat='desk',y=0.): L=Loc(g,(x,y,z),ry); L.box(w,.05,d,mat,0,h-.025,0); L.box(w-.12,.09,d-.12,mat,0,h-.09,0); [L.box(.07,h-.05,.07,'dark',sx*(w/2-.07),(h-.05)/2,sz*(d/2-.07)) for sx in (-1,1) for sz in (-1,1)]
def chair(g,x,z,ry=0.,y=0.,mat='dark',back=True):   # somebody who sits at (x,z) with yaw ry faces +z of the chair
    L=Loc(g,(x,y,z),ry); L.box(.46,.045,.44,mat,0,.455,0); [L.box(.042,.455,.042,mat,sx*.19,.225,sz*.18) for sx in (-1,1) for sz in (-1,1)]
    if back: [L.box(.042,.56,.036,mat,sx*.19,.73,-.20) for sx in (-1,1)]; L.box(.44,.09,.03,mat,0,.97,-.205); [L.box(.032,.36,.02,mat,dx,.75,-.203) for dx in (-.11,0,.11)]
def throne(g,x,z,ry=0.,y=0.): L=Loc(g,(x,y,z),ry); L.box(2.4,.18,1.9,'marb',0,.09,.1); L.box(.95,.46,.80,'gildw',0,.41,0); L.box(.80,.12,.68,'cl1',0,.68,.02); L.box(.98,1.45,.14,'gildw',0,1.35,-.40); L.box(.72,1.10,.05,'cl1',0,1.35,-.32); [L.box(.13,.42,.72,'gildw',s_*.47,.85,0) for s_ in (-1,1)]; [L.lathe([[0,-.09],[.09,0],[0,.09]],'gildw',(s_*.46,2.14,-.40),14) for s_ in (-1,1)]
def bed(g,x,z,ry=0.,y=0.,mat='cl4'): L=Loc(g,(x,y,z),ry); L.box(1.0,.30,2.0,'dark',0,.27,0); L.box(1.04,.8,.07,'dark',0,.55,-1.02); L.box(1.04,.5,.07,'dark',0,.4,1.02); cushion(g,*L.at((0,0,.05))[[0,2]],.98,1.95,.24,ry,y+.40,mat); cushion(g,*L.at((0,0,-.78))[[0,2]],.72,.38,.16,ry,y+.60,'uniw')
def shelves(g,x,z,w=2.6,h=3.2,ry=0.,y=0.,seed=0):
    L=Loc(g,(x,y,z),ry); r=np.random.default_rng(seed+2); n=int(h/.55); [L.box(w,.045,.34,'dark',0,.12+i*(h-.2)/n,0) for i in range(n+1)]; [L.box(.05,h,.36,'dark',s_*w/2,h/2,0) for s_ in (-1,1)]; L.box(w,h,.03,'dark',0,h/2,-.17)
    for i in range(n):
        u=-w/2+.05
        while u<w/2-.1: b=r.uniform(.03,.08); hh=min(r.uniform(.28,.44),(h-.2)/n-.07); u+=.12 if r.random()<.08 else 0; L.box(b*.93,hh,.22,['book1','book2','book3','book4'][int(r.integers(4))],u+b/2,.145+i*(h-.2)/n+hh/2,.02); u+=b
def podium(g,x,z,ry=0.,y=0.): L=Loc(g,(x,y,z),ry); L.box(.72,1.10,.50,'wood',0,.55,0); L.box(.82,.06,.60,'dark',0,1.13,.03,rotX(.22)); L.tube([(0,1.14,-.1),(0,1.34,-.02),(0,1.44,.06)],.010,'iron',6); L.lathe([[0,-.035],[.026,-.02],[.026,.03],[0,.045]],'iron',(0,1.46,.07),10)
def benches(g,rows=5,w=5.,z0=0.,dz=1.1,x=0.,y=0.): [(g.box(w,.05,.36,'wood',x,y+.45,z0+k*dz),g.box(w,.40,.04,'wood',x,y+.74,z0+k*dz-.20),[g.box(.06,.45,.32,'dark',x+s_*w*.46,y+.22,z0+k*dz) for s_ in (-1,0,1)]) for k in range(rows)]
def wall_poster(g,x,y,z,w=.8,h=1.1,mat='blank',ry=0.): L=Loc(g,(x,y,z),ry); L.box(w,h,.012,mat,0,0,0)
