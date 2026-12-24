"""Ships for a World. Sliner = an ocean steamer of about 1912 (1 unit = 10 m, bow to +x, water at y = 0): hull, decks, four funnels, masts, boats, lit windows in sections that can be switched.
Slifeboat = an open boat with ropes, people can sit in it (use Sfolk(...,sit=True))."""
from .folk import *
L2=13.45
def _b(x):
    """half the width of the deck at x"""
    x=np.asarray(x,float); u=np.clip(x/L2,-1,1); return 1.40*np.where(u>0,np.clip(1-np.abs(u)**3.0,0,1)**.92,np.clip(1-np.abs(u)**5.5,0,1)**.62)+.012
def _top(x): u=np.asarray(x,float)/L2; return 1.86+.40*np.clip(u,0,1)**2.4+.26*np.clip(-u,0,1)**2.4
def _side(x,y):
    """z of the ship's side at x and height y: straight above the water, round below; the bow is thin low down"""
    x=np.asarray(x,float); y=np.asarray(y,float); v=np.clip((y+1.05)/1.35,0,1)**.42; u=np.clip(x/L2,0,1); fl=1-.42*np.clip((u-.55)/.45,0,1)**1.3*np.clip(1-(y+.2)/2.4,0,1); return _b(x)*v*fl
def on_side(P_,r,z=.006,h=None):
    """small squares lying on the ship's side"""
    h=h or r; q=[]
    for x,y in P_: xs=np.array([x-r,x+r]); q.append(grid(np.array([[(a,y+h,float(_side(a,y+h))+z) for a in xs],[(a,y-h,float(_side(a,y-h))+z) for a in xs]]),np.array([[(0,0),(1,0)],[(0,1),(1,1)]],float)))
    return merge(*q)
def round_(col='#FFC57A',k=2.2,n=48):
    y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; d=np.hypot(x,y); a=np.zeros((n,n,4),np.uint8); a[...,:3]=(bgr(col)[None,None]*(1.06-.35*np.clip(d,0,1)**2)[...,None]).clip(0,255); a[...,3]=(np.clip((1-d)*n/4,0,1)*255); return Skin(img=np.ascontiguousarray(a),emit=k,cut=True,rough=.4)
def Sliner(S,at=(0,0,0),rot=0.,sc=1.,move=None,name='',on=None,smoke=True,sections=10,both=False):
    """on(s,row,t) 0..1: the lamps of section s (0 = the bow … sections-1 = the stern) in row 0..7 (0 = lowest)"""
    n=Nest(S,at,rot,sc,move); on=on or (lambda s,r,t:1.); hc=Skin('#121823',rough=.34,coat=.45); wh=Skin('#E9E6DE',rough=.55); buff=Skin('#C48A4C',rough=.5,coat=.15); blk=Skin('#14161B',rough=.5); x=np.r_[np.linspace(-L2,-10,16),np.linspace(-9.5,8.5,26),np.linspace(9,L2,34)]; vs=np.r_[np.linspace(0,.30,9),np.linspace(.36,1.,14)]
    def strip(y0,y1,sk,m=14,z=.0):
        for sd in (1,-1):
            Y=np.stack([_f(y0,x)*(1-v)+_f(y1,x)*v for v in np.linspace(1,0,m)]); X=np.repeat(x[None],m,0); Zz=_side(X,Y)*sd+z*sd; n.put(grid(np.stack([X,Y,Zz],-1),np.stack([X,-Y],-1),sd<0),sk)
    _f=lambda q,x_:q(x_) if callable(q) else np.full_like(x_,q); strip(-1.05,.05,Skin('#6A2A22',rough=.5),10); strip(.05,lambda q:_top(q)-.33,hc,16); strip(lambda q:_top(q)-.33,lambda q:_top(q)-.305,Skin('#C9A24A',rough=.4,metal=.4),2,.004); strip(lambda q:_top(q)-.305,_top,wh,4)
    dk=np.stack([np.stack([x,_top(x)-.02,-_b(x)],-1),np.stack([x,_top(x)-.02,_b(x)],-1)]); n.put(grid(dk,np.stack([np.stack([x,x*0],-1),np.stack([x,x*0+2],-1)])),wood('#8A6E50','#5A4632',1.0))
    # the white decks
    for y0,h,a,b,zz in ((1.84,.26,-6.6,6.6,1.24),(2.10,.26,-6.2,6.3,1.20),(2.36,.24,-5.9,6.1,1.12)):
        n.put(box(b-a,h-.035,2*zz,.05).moved(((a+b)/2,y0,0)),wh); n.put(box(b-a+.16,.035,2*zz+.18,.012).moved(((a+b)/2,y0+h-.035,0)),wh)
    n.put(box(.55,.20,1.30,.04).moved((6.05,2.62,0)),wh); n.put(box(.62,.03,1.95,.01).moved((6.05,2.80,0)),wh); n.put(box(2.6,.30,.030,.01).moved((-9.6,1.95,0)),wh); n.put(box(1.7,.26,1.4,.03).moved((-9.4,2.02,0)),wh)
    # funnels, masts, ropes
    fy=2.60; fh=1.95
    for i,fx in enumerate((4.55,1.50,-1.55,-4.60)):
        m=lathe([(.375,0),(.375,.05),(.355,.06),(.355,fh*.76)],44).moved(sc=(1.08,1,.86)); k=lathe([(.357,fh*.76),(.362,fh*.77),(.362,fh*.99),(.345,fh),(.31,fh*.99),(.30,fh*.7)],44).moved(sc=(1.08,1,.86)); n.put(m,buff,(fx,fy,0),(0,0,7)); n.put(k,blk.but(two=True),(fx,fy,0),(0,0,7)); n.put(rodm(.018,fh*.8,8),gold('#B98F48'),(fx+.40,fy+.1,0),(0,0,7))
    for mx,mh in ((9.35,4.6),(-9.0,4.3)): n.put(lathe([(1e-4,0),(.055,0),(.030,mh*.7),(.014,mh),(1e-4,mh)],14),Skin('#A8743E',rough=.5),(mx,1.9,0),(0,0,5))
    n.put(lathe([(1e-4,0),(.085,0),(.09,.10),(.08,.10),(.075,.02)],20),blk,(9.28,3.55,0)); rp=[tube([(9.35-.40,6.45,0),(4.2,4.62,0)],.005,4),tube([(9.35-.40,6.45,0),(-9.38,6.1,0)],.004,4),tube([(9.35-.36,6.1,0),(13.2,2.35,0)],.005,4),tube([(-9.36,6.0,0),(-13.2,2.2,0)],.005,4)]+[tube([(9.2,5.0,0),(8.3+u*.25,2.0,sd*1.15)],.004,4) for u in range(3) for sd in (1,-1)]; n.put(merge(*rp),flat('#2A2C32'),shadow=False)
    rl=[box(.006,.10,.006).moved((float(q),float(_top(q)),float(sd*_b(q)*.985))) for q in np.arange(7.2,13.35,.24) for sd in (1,-1)]+[tube([(float(q),float(_top(q))+u,float(sd*_b(q)*.985)) for q in np.linspace(7.0,13.40,28)],.004,4) for u in (.05,.10) for sd in (1,-1)]; n.put(merge(*rl),wh,shadow=False)
    # boats
    u=np.linspace(-1,1,17); v=np.linspace(0,1,7); U,V_=np.meshgrid(u,v); hb=.13*(1-np.abs(U)**2.6)**.8; bt=lambda sd:grid(np.stack([U*.42,-.17*V_**1.3*(1-.45*np.abs(U)**3)+.03*U**2,sd*hb*(1-V_**2.4)],-1),None,sd>0); cap_=grid(np.stack([np.stack([u*.42,.03*u**2+.002,-hb[0]],-1),np.stack([u*.42,.03*u**2+.002,hb[0]],-1)])); one_=merge(bt(1),bt(-1),cap_); P_=[(a,2.86,sd*1.18) for a in (5.2,4.25,3.3,2.35,-2.4,-3.35,-4.3,-5.25) for sd in (1,-1)]; n.put(merge(*[(one_,p) for p in P_]),wh.but(two=True)); n.put(merge(*[tube([(p[0]+e*.33,2.60,p[2]*.93),(p[0]+e*.33,2.95,p[2]*.95),(p[0]+e*.30,3.02,p[2])],.010,6) for p in P_ for e in (-1,1)]),wh)
    # anchor, the lamps
    n.put(merge(box(.05,.24,.03,.004).moved((12.05,1.42,float(_side(12.05,1.5))+.012)),box(.20,.045,.035,.004).moved((12.05,1.40,float(_side(12.05,1.4))+.014))),iron('#2A2D33')); r=R_(7); xs=lambda a,b,d:np.arange(a,b,d); sec=lambda q:int(np.clip((L2-q)/(2*L2)*sections,0,sections-1)); Lp={}
    for j,(y,a,b,d,off) in enumerate(((.62,-10.6,10.4,.27,.28),(.90,-11.2,11.0,.25,.22),(1.18,-11.6,11.3,.25,.18),(1.44,-11.2,11.0,.30,.15))):
        for q in xs(a,b,d):
            if r.rand()>off: Lp.setdefault((sec(q),j),[]).append((float(q),y))
    win=round_('#FFC57A',2.0)
    for (s_,j),P_ in Lp.items(): i=n.put(on_side(P_,.034),win,shadow=False); S.ticks.append(_sw(i,lambda t,s_=s_,j=j:on(s_,j,t)))
    wn=glow('#FFC87E',1.9)
    for j,(y,a,b,d,zz) in enumerate(((1.92,-6.4,6.4,.17,1.245),(2.18,-6.0,6.1,.17,1.205),(2.43,-5.7,5.9,.22,1.125))):
        Q={}
        for q in xs(a,b,d):
            if r.rand()>.10: Q.setdefault(sec(q),[]).append(float(q))
        for s_,P_ in Q.items():
            for sd in ((1,-1) if both else (1,)): i=n.put(merge(*[(card(.085,.105 if j<2 else .12),(q,y+.055,sd*zz),(0,0 if sd>0 else 180,0)) for q in P_]),wn,shadow=False); S.ticks.append(_sw(i,lambda t,s_=s_,j=j:on(s_,j+4,t)))
    fr=n.put(merge(*[(card(.10,.12),(6.33,2.72,z_),(0,90,0)) for z_ in np.linspace(-.52,.52,7)],*[(card(.09,.10),(6.62,1.96+k*.26,z_),(0,90,0)) for k in range(2) for z_ in np.linspace(-1.0,1.0,9)]),wn,shadow=False); S.ticks.append(_sw(fr,lambda t:on(sec(6.3),7,t))); tl=n.put(merge(*[(ballm(.030,10),p) for p in ((9.30,4.35,.06),(6.05,2.98,.95),(6.05,2.98,-.95),(-13.2,2.45,0))]),glow('#FFE2B0',5.),shadow=False); S.ticks.append(_sw(tl,lambda t:on(3,7,t)))
    if name:      # golden letters on both sides of the bow
        q=260; w_=tw(name,'young-serif-400',100)*1.16; a=np.zeros((int(1.5*q),int(w_/100*q*1.06),4),np.uint8); a[...,:3]=[int(v) for v in bgr8('#F2C46A')]; sf,cv=on_(a); cv.scale(q/100,q/100); cv.drawPath(tpath(name,'young-serif-400',100,w_*.53,112,'c',.10),fill('#F7D080')); sf.flushAndSubmit(); h_=.30; wd=h_*a.shape[1]/a.shape[0]*1.0; x1=12.62; X=np.linspace(x1-wd,x1,40)
        for sd in (1,-1): Y=np.linspace(1.90,1.90-h_,6); XX_,YY_=np.meshgrid(X,Y); YY_=YY_+(_top(XX_)-_top(x1))*.8; n.put(grid(np.stack([XX_,YY_,sd*(_side(XX_,YY_)+.012)],-1),np.stack([(XX_-X[0])/wd if sd>0 else 1-(XX_-X[0])/wd,(Y[0]-np.repeat(Y[:,None],40,1))/h_],-1),sd<0),Skin(img=np.ascontiguousarray(a),cut=True,rough=.3,metal=.0,emit=.85),shadow=False)
    if smoke:
        N_=160; y,x=np.mgrid[-1:1:N_*1j,-1:1:N_*1j]; d=np.hypot(x,y); f=tex.fb(N_,sc=4,oc=5,seed=8); a_=np.clip(1-d,0,1)**1.15*np.clip((f-.30)*2.1,0,1); c=np.dstack([np.full((N_,N_,3),205,np.uint8),(a_*255).astype(np.uint8)]); sk=Skin(img=np.ascontiguousarray(c),soft=True,rough=1.,emit=.05); r2=R_(9)
        for f_,fx in enumerate((4.35,1.30,-1.75)):
            for k in range(15):
                ph=k/15.+f_*.021; a_,b_=r2.rand(2)
                def mv(t,fx=fx,ph=ph,a_=a_,b_=b_): u=(ph+t*.045)%1.; return (fx-.10-u*4.6,4.60+.35*u**.5+u*1.7+.10*math.sin(t*.5+a_*9),(b_-.5)*.5*u),(0,0,a_*360+t*9*(b_-.5)),.55+2.6*u
                i=n.put(card(1.,1.),sk.but(al=.34),move=mv,shadow=False)
    n.sections=sections; return n
from .stage import on as on_
def Sstars(S,n=900,r=.045,k=1.,D=85.,seed=2,low=2.,col='#DCE8FF'):
    """a clear night: fine points far away (use it with sky(stars=0))"""
    q=R_(seed); a=q.rand(n)*2*np.pi; h=np.arcsin(np.clip(math.sin(math.radians(low))+(1-math.sin(math.radians(low)))*q.rand(n),0,1)); P_=np.c_[D*np.cos(h)*np.sin(a),D*np.sin(h),-D*np.cos(h)*np.cos(a),.12+.88*q.rand(n)**5]; w_=q.rand(n)*6
    S.dust(lambda t:np.c_[P_[:,:3]+S.eye(t).at*[1,0,1],P_[:,3]*(.82+.18*np.sin(t*2.3+w_*9))],col,r,k)
def _sw(it,f):
    it.skin=it.skin.but(); e=it.skin.k['em'] or 1.; c=it.skin.col.copy()
    def g(t):
        v=f(t); it.skin.k.__setitem__('em',e*v); it.skin.col=c*(.04+.96*min(1.,v))
    return g
def Slifeboat(n,L=5.6,w_=1.7,h=.92,col='#EDE8DC'):
    """an open boat (its keel at y=0, along x) put into a Nest: planks, rim, seats, ropes to lower it are yours"""
    u=np.linspace(-1,1,41); m=15; q=np.linspace(0,1,m); U,V_=np.meshgrid(u,q); half=w_/2*(1-np.abs(U)**2.7)**.74; sheer=h+.20*np.abs(u)**2.4; rise=.30*np.abs(u)**4; y=rise+(sheer-rise)*V_; z=half*np.clip(V_,0,1)**.46; X=U*L/2*(1-.05*(1-V_)); r=Skin(col,rough=.5,coat=.2)
    bm=np.zeros((256,64),np.float32); bm[:]=((np.arange(256)%32)/32.)[:,None]*.014; sk=Skin(img=np.full((256,64,3),bgr8(col),np.uint8),bump=bm,rough=.5,coat=.2,size=None); L_=np.stack([(U+1)/2*6,1-V_],-1)
    for sd in (1,-1): n.put(grid(np.stack([X,y,z*sd],-1)[::-1],L_[::-1],sd<0),sk); n.put(grid(np.stack([X,y+.0,(z-.03)*sd],-1)[::-1],L_[::-1],sd>0),wood('#8A6A48','#5A4028',.9)); n.put(tube(np.stack([u*L/2,sheer,half[-1]*sd],-1),.034,10),wood('#7A4E2C','#4A2C18',.6)); n.put(tube(np.stack([u*L/2,sheer-.17,half[-1]*sd*1.0+.012*sd],-1),.016,8),Skin('#B9A98C',rough=.8))
    for x_ in (-1.7,-.85,0.,.85,1.7): hw=float(w_/2*(1-abs(x_/(L/2))**2.7)**.74); n.put(box(.24,.035,hw*2*.70,.006).moved((x_,h*.52,0)),wood('#9A7850','#6A4E30',.7))
    n.sheer=lambda x_:h+.20*abs(x_/(L/2))**2.4; return n
