"""Ships and a harbour as bodies (metres; the ship points to +x, y up, the water is y=0): sambuuq() a trading dhow with lateen sails, boxship() a container ship, crane() a harbour crane.
Every function -> dict part name -> Mesh (dress the parts yourself: solid(…) or etch(…) of studio/lume.py) and lines (rigging) as lists of points. uv of the hull: u metres along, v = number of the plank."""
from .lume import *
from .world import _octdirs
S_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def patch(P_,uv=None,flip=False): return grid(P_,uv,flip)
def spar(a,b,ra,rb=None,rm=None,n=10,bend=(0,0,0),k=14):
    """a tapered pole from a to b, a little bent"""
    a,b=np.array(a,float),np.array(b,float); t=np.linspace(0,1,k)[:,None]; p=a+(b-a)*t+np.array(bend,float)*np.sin(np.pi*t); t=t[:,0]; rb=ra if rb is None else rb; r=ra+(rb-ra)*t if rm is None else np.where(t<.45,ra+(rm-ra)*S_(0,.45,t),rm+(rb-rm)*S_(.45,1,t)); return tube(p,r,n)
def slab(a,b,w,h,up=(0,1,0)):
    """a beam with a rectangular section from a to b: w wide, h high"""
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); f=d/L; r=np.cross(f,up); r=r/np.linalg.norm(r) if np.linalg.norm(r)>1e-6 else V(0,0,1); u=np.cross(r,f); m=box(w,h,L); j=np.abs(m.N[:,1])>.9; m.T[j]=m.T[j][:,::-1]; R=np.stack([r,u,-f],1); P_=(m.P-[0,h/2,0])@R.T+(a+b)/2; N_=m.N@R.T; return Mesh(P_,N_,m.T,m.I)
# ------------------------------------------------------------ the dhow
class Hull:
    """a wooden hull as a surface P(s,v): s 0 stern..1 bow, v 0 keel..1 rail"""
    def __init__(h,L=1.): pass
    def ys(h,s): s=np.asarray(s,float); return 3.0+3.4*np.clip((s-.40)/.60,0,1)**2.2+2.3*np.clip((.36-s)/.36,0,1)**1.6
    def B(h,s): s=np.asarray(s,float); return np.where(s<.42,2.45+1.15*np.sin(np.pi/2*np.clip(s/.42,0,1)),3.6*(1-np.clip((s-.42)/.58,0,1)**2.35)**.80)
    def pt(h,s,v,side=1.,out=0.):
        s,v=np.broadcast_arrays(np.asarray(s,float),np.asarray(v,float)); xf=17.2+8.4*v**.86+1.0*v**4; xa=2.4-2.7*v; x=xa+(xf-xa)*s; yk=-1.6; y=yk+(h.ys(s)-yk)*v; mid=(1-(1-v)**2.7)**.60*(1-.05*np.clip((v-.72)/.28,0,1)**2); bow=v**1.05*(.50+.50*v); st=(1-(1-v)**1.55)**.95; w=S_(.50,1.,s); q=S_(.26,.0,s); f=mid*(1-w)+bow*w; f=f*(1-q)+st*q; z=(h.B(s)+out)*f+.07; return np.stack([x,y,z*side],-1)
    def band(h,v0,v1,m=10,n=90,side=1.,out=0.,planks=22.,s0=0.,s1=1.):
        s=np.linspace(s0,s1,n); v=np.linspace(v1,v0,m); SS,VV=np.meshgrid(s,v); P_=h.pt(SS,VV,side,out); return patch(P_,np.stack([P_[...,0],VV*planks],-1),side<0)
    def edge(h,v,side=1.,out=.0,n=80,s0=0.,s1=1.): return h.pt(np.linspace(s0,s1,n),np.full(n,v),side,out)
def sail(T,C,A,K,belly=2.6,n=44,m=40,open_=1.2,roach=1.7):
    """a lateen sail: T tack, C clew, A fore end of the yard, K peak. u from the fore edge to the after edge, v from the foot to the yard"""
    T,C,A,K=[np.array(q,float) for q in (T,C,A,K)]; u,v=np.meshgrid(np.linspace(0,1,n),np.linspace(1,0,m)); U,V_=u[...,None],v[...,None]; foot=T+(C-T)*U+V(0,1,0)*roach*np.sin(np.pi*U**.9); head=A+(K-A)*U; P_=foot*(1-V_)+head*V_; w=np.linalg.norm(C-T); P_[...,0]+=np.sign((T-C)[0])*.055*w*np.sin(np.pi*v)*u**3; P_[...,2]+=belly*np.sin(np.pi*np.clip(u,0,1)**.78)**.95*np.sin(np.pi*np.clip(v,0,1)**.80)**.85+open_*u**2*(1-v)*np.clip(v*4+.25,0,1); r=np.random.RandomState(3); q=np.sin(u*2*np.pi*11+v*1.2)*.018+np.sin(v*9+u*17)*.02; P_[...,2]+=q*w*.045*np.sin(np.pi*v)
    return patch(P_,np.stack([u*w,v*w],-1))
def sambuuq(crew=True,cargo=True):
    """-> parts: bottom hull stripe rail inside deck stem trim spars mast sail mizzen lamps(list of places) wires(list of (points,width))"""
    h=Hull(); o={}; two=lambda f:merge(f(1.),f(-1.))
    o['bottom']=two(lambda q:h.band(0,.34,8,100,q)); o['hull']=two(lambda q:h.band(.34,.80,14,110,q)); o['stripe']=two(lambda q:h.band(.80,.875,3,110,q,.012)); o['rail']=two(lambda q:h.band(.875,1.,5,110,q,.0))
    ins=lambda q:h.band(.80,1.,4,100,q,-.16); o['inside']=two(ins)
    s=np.linspace(.012,.988,80); a,b=h.pt(s,np.full(80,.80),1.,-.14),h.pt(s,np.full(80,.80),-1.,-.14); k=np.linspace(0,1,8)[:,None,None]; D=a[None]*(1-k)+b[None]*k; o['deck']=patch(D,np.stack([D[...,2]*3.,D[...,0]],-1),True)
    DX,DY,DZ=a[:,0],a[:,1],np.abs(a[:,2])
    v=np.linspace(1.,.0,18); z=np.linspace(1,-1,16); Vv,Zz=np.meshgrid(v,z,indexing='ij'); Q=h.pt(np.zeros_like(Vv),Vv,1.); Q[...,2]*=Zz; o['transom']=patch(Q,np.stack([Zz*4,Vv*22],-1))
    rail=[]
    for q in (1.,-1.):
        rail.append(tube(h.edge(1.,q,.03),.09,8)); rail.append(tube(h.edge(.875,q,.125),.065,8)); rail.append(tube(h.edge(.80,q,.125),.07,8)); rail.append(tube(h.edge(.62,q,.115),.06,8))
    rail.append(tube(Q[0],.10,8)); o['trim']=merge(*rail)
    b0,b1=h.pt(1.,.0),h.pt(1.,1.); v=np.linspace(.18,1.,26); st=h.pt(np.ones(26),v); st[:,2]=0; tip=np.array([[27.6,7.05,0],[29.4,7.95,0],[30.6,8.7,0]]); st=np.vstack([st,tip]); o['stem']=tube(st,np.interp(np.linspace(0,1,len(st)),[0,.8,1],[.20,.24,.13]),10)
    o['rudder']=merge(slab((1.9,-1.4,0),(-.65,3.3,0),.16,1.0,(0,0,1)),spar((-.5,3.0,0),(1.9,4.4,0),.09,.07))
    # the raised cabin at the stern
    y=lambda q:float(h.ys(q)); cab=box(4.4,1.5,4.2,.08); o['cabin']=cab.moved((2.6,3.05,0),(0,0,-3)); o['posts']=merge(*[spar((x,y(.0)+.2-(x*.07),zz),(x,y(.0)+1.15-(x*.05),zz),.045) for x in np.linspace(-.1,3.6,7) for zz in (-2.35,2.35)],*[tube([(-.15,y(0)+1.15,zz),(3.7,y(0)+.95,zz)],.05,6) for zz in (-2.35,2.35)],tube([(-.15,y(0)+1.15,-2.35),(-.15,y(0)+1.15,2.35)],.05,6))
    M0,M1=V(15.6,1.8,0),V(18.4,16.2,0); m0,m1=V(5.3,3.6,0),V(7.0,13.4,0); o['mast']=merge(spar(M0,M1,.27,.14),spar(m0,m1,.17,.09),ballm(.2,12).moved(M1),ballm(.13,12).moved(m1))
    A,K=V(24.9,5.7,.55),V(6.2,27.6,.75); a_,k_=V(9.0,7.0,.4),V(-4.9,19.4,.5); o['spars']=merge(spar(A+(A-K)*.03,K+(K-A)*.03,.09,.07,.20,bend=(.55,.55,.25)),spar(a_+(a_-k_)*.03,k_+(k_-a_)*.03,.06,.05,.13,bend=(.35,.35,.15)))
    o['sail']=sail(V(23.9,4.7,.35),V(8.3,5.6,2.6),A+(K-A)*.015+V(0,0,.05),A+(K-A)*.985,2.9); o['mizzen']=sail(V(8.5,6.1,.3),V(-3.0,7.0,1.6),a_+(k_-a_)*.02,a_+(k_-a_)*.98,1.9,roach=1.1,open_=.9)
    W=[]
    for q in (1,-1):
        for x in (12.6,14.2,17.4): sx=(x+0.)/25.; e=h.pt(np.interp(x,[0,25.5],[.09,1.]),1.,q); W.append((np.array([M1-V(.25,1.2,0),e]),.035))
        for x in (3.4,6.6): e=h.pt(np.interp(x,[0,25.5],[.05,1.]),1.,q); W.append((np.array([m1-V(.2,.9,0),e]),.03))
    W+=[(np.array([M1-V(0,.4,0),V(26.2,6.6,0)]),.04),(np.array([M1-V(.1,.8,0),(A+K)/2+V(.6,.6,.2)]),.04),(np.array([V(8.3,5.6,2.6),V(3.2,5.0,2.5)]),.04),(np.array([K,V(1.1,6.0,1.7)]),.026),(np.array([A,V(26.6,6.9,0)]),.035),(np.array([V(-3.0,7.0,1.6),V(-.3,6.0,1.9)]),.03)]; o['wires']=W
    dk=lambda x:float(np.interp(x,DX,DY)); wd=lambda x:float(np.interp(x,DX,DZ))
    if cargo:
        r=np.random.RandomState(7); q=[]
        for i in range(30):
            x=r.uniform(8.8,13.4) if i<20 else r.uniform(18.6,20.8); w=max(0,1-abs(x-11.1)/3.4) if i<20 else .25; zz=r.uniform(-1,1)*(wd(x)-.75)*(.9 if i<14 else .5); q.append(ballm(1.,14).moved((x,dk(x)+.28+r.uniform(.2,.85)*w,zz),(0,r.uniform(0,180),r.uniform(-10,10)),(r.uniform(.42,.62),r.uniform(.26,.36),r.uniform(.34,.46))))
        for x,zz,yb,s_ in ((9.6,1.3,.3,1.),(10.9,-1.5,.35,.9),(12.9,1.4,.1,1.05),(19.4,.6,.0,.8)): q.append(box(1.1*s_,.75*s_,.8*s_,.03).moved((x,dk(x)+yb,zz),(0,r.uniform(-20,20),0)))
        for x,zz in ((8.3,.9),(8.0,-1.1),(13.9,-1.2),(18.2,.3)): q.append(lathe([(.001,0),(.22,0),(.36,.28),(.38,.52),(.24,.84),(.15,.93),(.19,1.0),(.001,1.0)],18).moved((x,dk(x),zz)))
        o['cargo']=merge(*q)
    if crew: o['crew']=merge(sailor_((2.0,4.62,-.6),0),sailor_((14.4,dk(14.4),1.5),1,-70),sailor_((17.0,dk(17.),-1.2),2,40),sailor_((21.6,dk(21.6),.2),3,10),sailor_((11.4,dk(11.4)+1.0,-.2),4,130))
    LP=[V(.35,7.35,-1.9),V(14.75,5.55,-.75),V(23.7,7.55,-.35)]; body=lathe([(.001,-.30),(.13,-.30),(.15,-.24),(.13,-.20),(.001,-.20)],12); cap_=lathe([(.001,.20),(.15,.20),(.10,.30),(.03,.36),(.03,.46),(.001,.46)],12); bars=merge(*[spar((.115*math.cos(a),-.21,.115*math.sin(a)),(.115*math.cos(a),.21,.115*math.sin(a)),.012,n=5,k=2) for a in np.linspace(0,2*np.pi,7)[:-1]])
    o['lantern']=merge(*[m.moved(p) for p in LP for m in (body,cap_,bars)],spar((.35,5.0,-2.0),(.35,8.0,-2.05),.045,.03),spar((24.0,5.8,0),(23.75,8.2,-.25),.05,.03),spar((15.9,6.15,0),(14.6,6.02,-.78),.035,.03)); o['flame']=merge(*[ballm(.085,12).moved(p,sc=(1,1.5,1)) for p in LP]); o['lamps']=LP; return o
def sailor_(at=(0,0,0),pose=0,yaw=0.,h=1.72):
    """a small man in a long cloth and a turban: for ships that are seen from far"""
    b=[lathe([(.001,0),(.25,0),(.23,.35),(.17,.86),(.20,.98),(.22,1.22),(.19,1.38),(.07,1.46),(.001,1.47)],16).moved(sc=(1,1,.68)),ballm(.112,14).moved((0,1.58,0),sc=(1,1.12,1)),ballm(.135,14).moved((0,1.665,0),sc=(1.05,.62,1.05))]
    arm=lambda sh,el,ha:tube(np.array([sh,el,ha],float),[.062,.055,.04],8)
    A_={0:[((.0,1.34,.2),(.24,1.14,.26),(.48,1.18,.12)),((.0,1.34,-.2),(.24,1.12,-.24),(.48,1.16,-.08))],1:[((0,1.34,.2),(.10,1.10,.33),(.26,.92,.22)),((0,1.34,-.2),(.22,1.42,-.34),(.42,1.66,-.30))],2:[((0,1.34,.2),(.05,1.06,.27),(.12,.80,.25)),((0,1.34,-.2),(.05,1.06,-.27),(.12,.80,-.25))],3:[((0,1.34,.2),(.30,1.40,.24),(.60,1.50,.18)),((0,1.34,-.2),(.02,1.06,-.27),(.06,.80,-.24))],4:[((0,1.34,.2),(.2,1.1,.25),(.36,1.0,.05)),((0,1.34,-.2),(.2,1.1,-.25),(.36,1.0,-.05))]}[pose]
    return merge(*b,*[arm(*q) for q in A_]).moved(at,(0,yaw,0),h/1.76)
# ------------------------------------------------------------ the port of today
class Steel:
    """the hull of a container ship: P(s,v) s 0 stern..1 bow, v 0 below the water..1 deck"""
    L0=176.; DECK=13.
    def ys(h,s): return h.DECK+4.4*S_(.845,.872,s)
    def pt(h,s,v,side=1.,out=0.):
        s,v=np.broadcast_arrays(np.asarray(s,float),np.asarray(v,float)); xf=h.L0+17.*np.clip(v,0,1.2)**1.35; xa=2.-4.*v; x=xa+(xf-xa)*s; y=-2.+(h.DECK+2.)*v+(h.ys(s)-h.DECK)*np.clip((v-.30)/.70,0,1)**1.3; bd=16.*(1-np.clip((s-.80)/.20,0,1)**2.7)**.60; bw=16.*(1-np.clip((s-.585)/.415,0,1)**2.)**.98*(1-.45*np.clip((.10-s)/.10,0,1)**2); z=bw+(bd-bw)*np.clip(v,0,1)**2.1+out; return np.stack([x,y,(z+.02)*side],-1)
    def band(h,v0,v1,m=10,n=120,side=1.,s0=0.,s1=1.,out=0.): s=s0+(s1-s0)*(1-(1-np.linspace(0,1,n))**1.35); v=np.linspace(v1,v0,m); A,B=np.meshgrid(s,v); P_=h.pt(A,B,side,out); return patch(P_,np.stack([P_[...,0],P_[...,1]],-1),side<0)
def boxship(seed=5,tiers=6):
    """-> parts: hull foot line rail deck house win funnel boxes(list of (mesh,colour number)) lamps(places) ; the bow at x=193"""
    h=Steel(); o={}; two=lambda f:merge(f(1.),f(-1.)); r=np.random.RandomState(seed); o['foot']=two(lambda q:h.band(0,.245,6,120,q)); o['hull']=two(lambda q:h.band(.245,1.,20,150,q)); o['line']=two(lambda q:h.band(.240,.258,2,120,q,out=.03))
    s=1-(1-np.linspace(0,1,140))**1.35; rl=[tube(h.pt(s,np.full(140,1.),q),.16,6) for q in (1.,-1.)]; o['rail']=merge(*rl); a,b=h.pt(s,np.full(140,.985),1.,-.2),h.pt(s,np.full(140,.985),-1.,-.2); k=np.linspace(0,1,4)[:,None,None]; o['deck']=patch(a[None]*(1-k)+b[None]*k,None,True)
    B=[[] for _ in range(6)]; lamps=[]; bays=[(146.6,8,3),(132.6,11,5),(118.4,12,6),(104.2,12,6),(90.,12,7),(75.8,12,6),(36.,12,7),(21.8,12,6),(8.,12,5)]
    one=box(12.1,2.52,2.38,.0)
    for x,rows,ti in bays:
        ti=max(1,ti+tiers-6)
        for i in range(rows):
            z=(i-(rows-1)/2)*2.48; n=ti-(r.rand()<.30)-(1 if (i in (0,rows-1) and r.rand()<.5) else 0); y=h.DECK+(1.2 if x<140 else 1.6)
            for j in range(int(n)): B[r.choice(6,p=[.26,.22,.13,.11,.10,.18])].append((one,(x,y+j*2.6,z)))
    o['boxes']=[(merge(*q),i) for i,q in enumerate(B) if q]
    y0=h.DECK; o['house']=merge(box(11.,27.,27.,.1).moved((55.,y0,0)),box(9.,3.2,34.5,.1).moved((56.5,y0+27.,0)),box(7.,1.0,25.,.1).moved((55.,y0+30.2,0)),box(1.2,8.,1.2).moved((55.,y0+31.,0)),box(.5,.5,7.).moved((55.,y0+36.,0))); o['funnel']=merge(box(7.,13.,7.,.5).moved((44.5,y0+20.,0)),box(7.,20.,10.,.3).moved((45.,y0,0)))
    f=[]
    for zz,hh,yy in ((0,26.,.7),): w=wall(26.,hh); f.append(w.moved((60.56,y0+yy,zz),(0,90,0)))
    f.append(wall(33.5,1.7).moved((61.06,y0+27.8,0),(0,90,0))); f+=[wall(10.4,26.).moved((55.,y0+.7,13.56*q),(0,0 if q>0 else 180,0)) for q in (1,-1)]; o['win']=merge(*f)
    o['mast']=merge(spar((181.,17.2,0),(181.,26.6,0),.38,.20),ballm(.55,16).moved((181.,27.0,0)),spar((181.,25.6,0),(174.6,17.4,2.6),.10,.10),spar((181.,25.6,0),(174.6,17.4,-2.6),.10,.10),spar((189.5,17.3,0),(189.5,20.4,0),.14,.12),ballm(.26,12).moved((189.5,20.6,0))); o['lamps']=[V(181.,27.2,0),V(189.5,20.7,0)]+[V(x+6.3,y0+1.6+ti*2.6+.9,q*13.6) for x,_,ti in bays[1:6] for q in (1,-1)]; return o
def crane(over=36.,h=42.,trolley=.55,drop=16.,load=True):
    """a quay crane; the edge of the quay is z=0, the boom reaches `over` metres out (+z) above the ship. -> steel (mesh), box (the container that hangs), lamps, wires"""
    q=[]; b=lambda a,c,w=1.3,hh=1.3:q.append(slab(a,c,w,hh,(0,1,0) if abs(c[1]-a[1])<abs(c[0]-a[0])+abs(c[2]-a[2]) else (1,0,0)))
    for x in (-9.,9.):
        b((x,3.2,-2.),(x,h,-2.),1.5,1.5); b((x,3.2,-28.),(x,h,-28.),1.5,1.5); b((x,h,-28.),(x,h,-2.),1.4,1.7); b((x,14.,-28.),(x,14.,-2.),1.2,1.4); b((x,h,-2.),(x*.45,h+24.,-6.),1.1,1.1); b((x,h,-28.),(x*.45,h+24.,-6.),.7,.7); b((x,14.,-27.),(x,h-1.,-3.),.55,.55)
    for z in (-2.,-28.): b((-9.,14.,z),(9.,14.,z),1.2,1.4); b((-9.,h,z),(9.,h,z),1.4,1.7); b((-10.5,3.0,z),(10.5,3.0,z),1.6,1.5)
    b((-4.05,h+24.,-6.),(4.05,h+24.,-6.),1.1,1.1)
    for x in (-3.1,3.1):
        b((x,h+1.6,-44.),(x,h+1.6,over),.8,2.2)
    for z in np.arange(-44.,over+.1,5.): b((-3.1,h+2.4,z),(3.1,h+2.4,z),.35,.35)
    q.append(box(8.6,4.6,11.,.1).moved((0,h+2.8,-36.))); tz=mix(-2.,over-4.,trolley); q.append(box(6.6,1.5,4.6,.1).moved((0,h-1.2,tz))); q.append(box(2.4,2.5,2.4,.1).moved((3.6,h-3.9,tz+1.4))); q.append(box(12.2,.6,2.4,.05).moved((0,h-drop+2.6,tz),(0,90 if False else 0,0)))
    W=[(np.array([V(x*1.,h+24.,-6.),V(x*.75,h+2.6,over*.62)]),.16) for x in (-3.9,3.9)]+[(np.array([V(x,h+24.,-6.),V(x*.75,h+2.6,over*.96)]),.14) for x in (-3.9,3.9)]+[(np.array([V(x,h+24.,-6.),V(x*.75,h+2.6,-42.)]),.14) for x in (-3.9,3.9)]+[(np.array([V(x,h-1.2,tz+z),V(x*1.6,h-drop+3.2,tz+z*.8)]),.06) for x in (-2.8,2.8) for z in (-1.1,1.1)]
    return dict(steel=merge(*q),box=box(12.1,2.52,2.38).moved((0,h-drop,tz)) if load else None,lamps=[V(x,h+.2,z) for x in (-3.6,3.6) for z in np.arange(-40.,over,5.7)]+[V(0,h-2.6,tz)],red=[V(-4,h+25.,-6.),V(4,h+25.,-6.),V(0,h+4.,over)],wires=W)
