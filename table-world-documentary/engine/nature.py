# nature.py - woods and weather: firs with real needles, ferns, fallen branches, tall grass, rain and snow
import numpy as np; from shape import *; from things import greens, _leaves, tree2, bush2, tufts
def _greens2(M):
    greens(M)
    if 'fir' not in M.n:
        for n,c in (('fir',(.024,.052,.026)),('fir2',(.044,.080,.034)),('fern',(.060,.105,.026)),('fern2',(.095,.130,.034)),('reed',(.150,.130,.060)),('reed2',(.095,.105,.040))): M.x[M.add(n,c,.55,.04)]=dict(trans=.45)
        M.make('barkf','walnut',tone=(.62,.52,.46),size=.45)
def _needles(B,D,side,L,m,r,w=.0022,up=.0):   # needles or small leaves on both sides of many twigs: B begin, D direction, side, length L of the twig; m pairs each -> places, triangles, normals
    k=len(B); s=(np.arange(m)+.5)/m; s=s[None,:,None]; P=B[:,None]+D[:,None]*L[:,None,None]*s; o=[]
    for sg in (-1,1):
        E=side[:,None]*sg*.82+D[:,None]*.62+r.normal(0,.14,(k,m,3))+[0,up,0]; E/=np.linalg.norm(E,axis=2,keepdims=True); l=(.052+.020*r.random((k,m,1)))*np.minimum(1,1.35-s); W=D[:,None]*w; o.append(np.stack([P-W,P+W,P+E*l],2))
    return np.concatenate(o,1).reshape(-1,3)
def fir(g,x,z,h=12.,y=0.,seed=0,near=1.):
    """a fir or spruce. near 1: stands within ten metres of the camera (single needles), .5 middle, .2 far (whole sprays)"""
    _greens2(g.m); r=np.random.default_rng(seed+11); k=h/12; g.tube([(x,y-.2,z),(x+r.uniform(-.1,.1)*k,y+h*.5,z),(x,y+h*.985,z)],[.19*k+.02,.11*k,.012],'barkf',10)
    lv=np.arange(h*r.uniform(.10,.16),h*.975,.36*k**.5+.02*k); B0=[];D0=[];U0=[];L0=[]
    for q in lv:
        t=q/h; n=int(r.integers(5,8)) if t<.93 else 4; a=r.uniform(0,6.28)+np.arange(n)*6.283/n+r.normal(0,.16,n); l=(h*.215*(1-t)**.85+.10*k)*r.uniform(.72,1.12,n); B0.append(np.stack([np.full(n,x),np.full(n,y+q)+r.uniform(-.08,.08,n),np.full(n,z)],1)); D0.append(np.stack([np.cos(a),0*a,np.sin(a)],1)); L0.append(l); U0.append(np.full(n,.30-.62*(1-t)**.7)+r.normal(0,.05,n))
    B0,D0,L0,U0=np.concatenate(B0),np.concatenate(D0),np.concatenate(L0),np.concatenate(U0); up=np.array([0,1.,0]); at=lambda s: B0+D0*(L0*s*(1-.05*s))[:,None]+up*(L0*(U0*s+.26*s*s*(U0<.1)))[:,None]
    if near>.3:
        for i in range(len(B0)): g.tube([tuple(at(s)[i]) for s in (0,.5,1.)],[.016*k+.006,.010*k,.003],'barkf',4)
    S=np.linspace(.12,.97,int(9 if near>.3 else 6)); T=[]; sd=np.cross(D0,up)
    for s in S:
        p=at(s); d=at(min(1.,s+.02))-at(s-.02); d/=np.linalg.norm(d,axis=1,keepdims=True)
        for sg in (-1,1): e=d*.62+sd*sg*.80-up*(.10+.10*r.random((len(p),1))); e/=np.linalg.norm(e,axis=1,keepdims=True); T.append((p,e,L0*.40*(1.12-s)*r.uniform(.8,1.15,len(p))+.05*k))
    T.append((at(.80),(lambda q: q/np.linalg.norm(q,axis=1,keepdims=True))(at(1.)-at(.80)),L0*.26))
    P=np.concatenate([q[0] for q in T]); E=np.concatenate([q[1] for q in T]); L_=np.concatenate([q[2] for q in T]); out=P-np.array([x,0,z]); out[:,1]=0; out/=np.linalg.norm(out,axis=1,keepdims=True)+1e-6; side=np.cross(E,up); side/=np.linalg.norm(side,axis=1,keepdims=True)+1e-6; nn=out*.55+up*.75+r.normal(0,.12,(len(P),3)); nn/=np.linalg.norm(nn,axis=1,keepdims=True); mc=np.where(r.random(len(P))<.62,g.m['fir'],g.m['fir2']).astype(np.int32)
    if near>.75:   # single needles, and a thin dark leaf under them that closes the gaps
        m=int(np.clip(21*k**.5,12,26)); v=_needles(P,E,side,L_,m,r,.0062*k**.5); c=len(P); v=(v.reshape(c,2*m,3,3)-P[:,None,None])*[1,1,1]+P[:,None,None]; v=v.reshape(-1,3); t=np.arange(len(v)).reshape(-1,3); g.raw(v,t,np.repeat(mc,2*m),n=np.repeat(nn,6*m,0),uv=np.zeros((len(v),2)))
    w=L_*(.035 if near>.75 else .24 if near>.3 else .50)+(.004 if near>.75 else .012 if near>.3 else .03*k); q=P+E*(L_*.5)[:,None]-up*.02; v=np.stack([P,q+side*w[:,None],P+E*(L_*1.02)[:,None]-up*(L_*.07)[:,None],q-side*w[:,None]],1).reshape(-1,3); i=np.arange(len(P))[:,None]*4; g.raw(v,np.concatenate([i+[0,1,2],i+[0,2,3]]),np.tile(np.full(len(P),g.m['fir'],np.int32) if near>.75 else mc,2),n=np.repeat(nn,4,0),uv=np.zeros((len(v),2)))
def fern(g,x,z,s=.6,y=0.,seed=0,n=11):   # a rosette of fronds
    _greens2(g.m); r=np.random.default_rng(seed+5); B=[];D=[];S=[];L=[];up=np.array([0,1.,0])
    for q in range(n):
        a=q*2.4+r.uniform(-.3,.3); l=s*r.uniform(.8,1.15); t=np.linspace(0,1,17); d=np.array([np.cos(a),0,np.sin(a)]); C=np.array([x,y,z])+d*(l*t*.92)[:,None]+up*(l*(1.05*t-1.02*t**2))[:,None]; g.tube([tuple(c) for c in C[::4]],[.006*s/.6]*4+[.002],'fern2',4); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); sd=np.cross(T,up); sd/=np.linalg.norm(sd,axis=1,keepdims=True)
        for sg in (-1,1): B.append(C[2:]); D.append(sd[2:]*sg*.93+T[2:]*.35-up*.12); S.append(T[2:]); L.append(l*.30*np.sin(np.pi*np.clip(t[2:]*.93+.05,0,1))**.7)
    B,D,S,L=(np.concatenate(q) for q in (B,D,S,L)); D/=np.linalg.norm(D,axis=1,keepdims=True); q=B+D*(L*.42)[:,None]; w=L*.17; v=np.stack([B,q+S*w[:,None],B+D*L[:,None],q-S*w[:,None]],1).reshape(-1,3); nn=np.cross(D,S); nn*=np.sign(nn[:,1:2]+1e-9); i=np.arange(len(B))[:,None]*4; g.raw(v,np.concatenate([i+[0,1,2],i+[0,2,3]]),np.tile(np.where(r.random(len(B))<.6,g.m['fern'],g.m['fern2']),2).astype(np.int32),n=np.repeat(nn,4,0),uv=np.zeros((len(v),2)))
def reeds(g,rng,n,area,h=(.8,1.6),y=0.,keep=()):   # tall grass or reeds; y may be the height function of the ground
    _greens2(g.m); x0,x1,z0,z1=area; V=[];K=[];N=[]
    for _ in range(n):
        a,b=rng.uniform(x0,x1),rng.uniform(z0,z1)
        if any(np.hypot(a-p,b-q)<r_ for p,q,r_ in keep): continue
        yy=float(y(a,b)) if callable(y) else y; m=int(rng.integers(4,8)); an=rng.uniform(0,6.28,m); H=rng.uniform(*h)*rng.uniform(.6,1.,m); d=np.stack([np.cos(an),0*an,np.sin(an)],1); s=np.stack([-np.sin(an),0*an,np.cos(an)],1); b0=np.array([a,yy-.02,b])+d*rng.uniform(0,.06,m)[:,None]; le=rng.uniform(.10,.42,m); w=.0055*s*(1+H[:,None]*.4); q=[b0-w,b0+w,b0+d*(le*H*.30)[:,None]+[0,1,0]*(H*.62)[:,None]+w*.8,b0+d*(le*H*.30)[:,None]+[0,1,0]*(H*.62)[:,None]-w*.8,b0+d*(le*H)[:,None]+[0,1,0]*(H*(1-.25*le))[:,None]]; V.append(np.stack(q,1).reshape(-1,3)); K.append(np.where(rng.random(m)<.6,g.m['reed'],g.m['reed2'])); N.append(np.repeat(d*.5+[0,.8,0],5,0))
    if V: V=np.concatenate(V); K=np.concatenate(K).astype(np.int32); i=np.arange(len(K))[:,None]*5; N=np.concatenate(N); g.raw(V,np.concatenate([i+[0,1,2],i+[0,2,3],i+[3,2,4]]),np.tile(K,3),n=N/np.linalg.norm(N,axis=1,keepdims=True),uv=np.zeros((len(V),2)))
def litter(g,rng,n,area,y=0.,keep=()):   # fallen branches and stones on the ground of a wood
    _greens2(g.m); x0,x1,z0,z1=area
    for _ in range(n):
        a,b=rng.uniform(x0,x1),rng.uniform(z0,z1)
        if any(np.hypot(a-p,b-q)<r_ for p,q,r_ in keep): continue
        yy=float(y(a,b)) if callable(y) else y; l=rng.uniform(.3,1.4); w=rng.uniform(0,6.28); d=np.array([np.cos(w),0,np.sin(w)]); p=np.array([a,yy+.015,b]); g.tube([tuple(p),tuple(p+d*l*.5+[0,rng.uniform(.0,.05),0]),tuple(p+d*l+[0,rng.uniform(0,.08),0])],[.018*l+.004,.012*l+.003,.004],'barkf',5)
        if rng.random()<.6: q=p+d*l*.45; e=np.array([np.cos(w+.8),.2,np.sin(w+.8)]); g.tube([tuple(q),tuple(q+e*l*.35)],[.007*l+.002,.002],'barkf',4)
def rainfall(M,i,box,n=700,seed=2,v=9.,snow=False,wind=.03,w=.0024):
    """drops (or flakes) for frame i inside box (x0,x1,y0,y1,z0,z1); use s.rain() and s.snow()"""
    r=np.random.default_rng(seed); x,z,p=r.uniform(box[0],box[1],n),r.uniform(box[4],box[5],n),r.uniform(0,1,n); h=box[3]-box[2]; t=i/24; g=Geo(M)
    if snow: u=r.uniform(.7,1.3,n)*v; y=box[3]-((p*h+t*u)%h); x=x+.25*np.sin(t*.9+p*40)+wind*t*4%1; s=r.uniform(.006,.016,n); a=np.stack([x,y,z],1); V=np.stack([a+[-1,0,0]*s[:,None],a+[0,-1,0]*s[:,None],a+[1,0,0]*s[:,None],a+[0,1,0]*s[:,None]],1).reshape(-1,3); m='flake'
    else: y=box[3]-((p*h+t*v)%h); l=r.uniform(.20,.42,n); a=np.stack([x,y,z],1); d=np.stack([np.full(n,wind*10)*l,l,0*l],1); e=np.array([[w,0,0]]); V=np.stack([a-e,a+e,a+d+e,a+d-e],1).reshape(-1,3); m='drop'
    j=np.arange(n)[:,None]*4; g.raw(V,np.concatenate([j+[0,1,2],j+[0,2,3]]),m,n=np.tile([[0,.35,.94]],(4*n,1)),uv=np.zeros((4*n,2))); return g.pack()
def blaze(g,x,z,s=1.,y=0.,seed=0,i=0):   # a fire of split wood between stones; called anew for every frame i, so that it lives
    M=g.m; r=np.random.default_rng(seed); t=i/24.
    for n,c in (('fl1',(9.,5.4,1.9)),('fl2',(6.4,2.5,.50)),('fl3',(3.0,.72,.10)),('coal',(2.2,.40,.05))): M.n.get(n) or M.add(n,(.02,.01,.01),.9,.03,em=c,type=9)
    if 'barkf' not in M.n: _greens2(M)
    for k in range(7): a=k*.92+r.uniform(-.2,.2); d=np.array([np.cos(a),0,np.sin(a)]); o=np.array([x,y,z]); P=[tuple(o+d*.44*s+[0,.05*s,0]),tuple(o+d*.18*s+[0,.13*s,0]),tuple(o-d*.05*s+[0,.24*s,0])]; g.tube(P,[.050*s,.048*s,.040*s],'barkf',8); g.lathe([[0,0],[.043*s,0],[.040*s,.012*s]],'coal',P[2],8,cap=False)
    for k in range(13): a=k*2*np.pi/13+r.uniform(-.1,.1); q=r.uniform(.085,.13)*s; th=np.linspace(0,2*np.pi,11,endpoint=False); f=1+.16*r.normal(size=(6,11)); X=[np.stack([x+.58*s*np.cos(a)+q*np.cos(p)*f[j]*np.cos(th),y+q*.8*np.sin(p)*np.ones(11)+.02,z+.58*s*np.sin(a)+q*np.cos(p)*f[j]*np.sin(th)],-1) for j,p in enumerate(np.linspace(-.3,np.pi/2,6))]; g.grid(np.array(X),'stonewall',closed=True)
    for k in range(11):   # tongues: broad at the foot, drawn out and swaying above
        a=r.uniform(0,6.28); d=r.uniform(0,.17)*s*(k>1); ph=r.uniform(0,6.28); v=r.uniform(3.2,5.2); life=.72+.28*np.sin(t*v+ph)*np.sin(t*v*.61+ph*2); h=s*(.78 if k<2 else r.uniform(.34,.62))*life; w=s*(.105 if k<2 else r.uniform(.055,.085)); u=np.linspace(0,1,15); sw=.075*s*np.sin(t*4.1+ph+u*3.6)*u**1.3+.035*s*np.sin(t*7.3+ph*3+u*6.5)*u**1.6; sz=.060*s*np.cos(t*3.7+ph*2+u*3.1)*u**1.3
        c=np.stack([x+d*np.cos(a)*(1-.75*u)+sw,y+.09*s+h*u,z+d*np.sin(a)*(1-.75*u)+sz],1); R=w*(np.sin(np.pi*np.clip(u*.90+.10,0,1)**.62)**.9)*(1-.45*u)+.0015; th=np.linspace(0,2*np.pi,11); X=c[:,None]+np.stack([np.cos(th),0*th,np.sin(th)*.72],1)[None]*R[:,None,None]; m,n=X.shape[:2]; I=np.arange(m*n).reshape(m,n); T=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1); lv=np.repeat(np.repeat(np.arange(m-1)[:,None],n-1,1).reshape(-1),1)/(m-1); q=np.where(lv<.42,M['fl1'],np.where(lv<.72,M['fl2'],M['fl3'])).astype(np.int32); T=T.reshape(-1,4); N=np.repeat(np.stack([np.cos(th),0*th,np.sin(th)],1)[None],m,0).reshape(-1,3); g.raw(X.reshape(-1,3),np.concatenate([T[:,[0,1,2]],T[:,[0,2,3]]]),np.tile(q,2),n=N,uv=np.zeros((m*n,2)))
    for k in range(16): p=(t*r.uniform(.45,.9)+r.random())%1; q=np.array([x+(.12*np.sin(k*2.1+p*5)+.10*p)*s,y+(.3+1.9*p)*s,z+.12*np.cos(k*1.7+p*4)*s]); e=.0055*s*(1-p); g.raw([q+[-e,0,0],q+[0,-e,0],q+[e,0,0],q+[0,e,0]],[[0,1,2],[0,2,3]],'fl2',n=[[0,0,1.]]*4,uv=np.zeros((4,2)))
