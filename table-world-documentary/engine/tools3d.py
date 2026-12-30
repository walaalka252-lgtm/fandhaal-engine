# tools3d.py - the feather pen, its ink bottle, the layered gold arrow and the marks of the map, all built as geometry
from base import *
def add_mats(M):
    for i,c in enumerate(((.046,.014,.018),(.056,.0175,.022),(.067,.0215,.027),(.080,.027,.033),(.098,.035,.041))): M.add(f'qf{i}',c,.52,.055)
    M.add('qs',(.60,.47,.42),.42,.06); M.add('qs2',(.70,.58,.52),.40,.06); M.add('qg',(.30,.125,.042),.40,.07); M.add('qgd',(.10,.036,.014),.45,.06); M.add('qn',(.52,.53,.55),.20,.50); M.add('qk',(.010,.010,.012),.35,.05); M.add('qfl',(.16,.10,.095),.7,.03)
    M.add('bot',(.020,.021,.024),.22,.09); M.add('ink',(.004,.005,.012),.05,.06)
    M.add('cg',(.56,.255,.045),.42,.060); M.add('cg2',(.50,.215,.036),.42,.09)
    M.add('mr',(.62,.018,.014),.16,.07,em=(.05,.001,.001)); M.add('mg',(.86,.52,.10),.20,.18); M.add('mb',(.05,.24,.55),.18,.08); M.add('mw',(.80,.78,.73),.35,.05); M.add('mxr',(.66,.016,.012),.20,.07,em=(.16,.004,.003))
    M.add('ln',(.0,.0,.0),1.,.0,em=(5.2,1.75,.42)); M.add('lh',(.0,.0,.0),1.,.0,em=(9.,5.2,2.6))
def _ribs(C,W,Nn,mat):   # a flat strip: centre line C (n,3), half width vectors W (n,3), normals
    n=len(C); V=np.empty((2*n,3)); V[0::2]=C-W; V[1::2]=C+W; i=np.arange(n-1)*2; T=np.concatenate([np.stack([i,i+1,i+3],1),np.stack([i,i+3,i+2],1)]); return V,np.repeat(Nn,2,0),T,np.full(len(T),mat)
class Quill:   # local frame: y along the shaft from the point, x across, z to the eye
    L=5.9
    def __init__(s,M,seed=4):
        r=np.random.default_rng(seed); L=s.L; P=[]; s.cen=lambda u: np.stack([.62*np.maximum(0,u-.16)**2*L*.42,u*L,.30*np.sin(np.pi*np.clip(u,0,1))**1.0*.55],-1)
        def tan(u): d=s.cen(u+.004)-s.cen(u-.004); return d/np.linalg.norm(d,axis=-1,keepdims=True)
        def tube(us,rs,mat,k=14,flat=1.):
            us=np.asarray(us,float); C=s.cen(us); T=tan(us); S=np.cross(T,[0,0,1.]); S/=np.linalg.norm(S,axis=1,keepdims=True); Z=np.cross(S,T); th=np.linspace(0,2*np.pi,k,endpoint=False); c,q=np.cos(th),np.sin(th); rs=np.asarray(rs,float)[:,None,None]; V=C[:,None]+rs*(c[None,:,None]*S[:,None]+flat*q[None,:,None]*Z[:,None]); N=c[None,:,None]*S[:,None]+q[None,:,None]*Z[:,None]; n=len(us); I=np.arange(n*k).reshape(n,k); j=np.arange(k); Q=np.stack([I[:-1][:,j],I[:-1][:,(j+1)%k],I[1:][:,(j+1)%k],I[1:][:,j]],-1).reshape(-1,4); T2=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); P.append((V.reshape(-1,3),np.broadcast_to(N,V.shape).reshape(-1,3),T2,np.full(len(T2),M[mat])))
        ur=np.linspace(.150,.995,60); tube(ur,np.interp(ur,[.15,.20,.28,.5,.8,1.],[.068,.082,.074,.048,.026,.008]),'qs'); tube(np.linspace(.082,.162,14),.093+.006*np.sin(np.linspace(0,np.pi,14)),'qg',18)
        for a in (.083,.090,.153,.160): tube([a-.0022,a-.0012,a+.0012,a+.0022],[.090,.102,.102,.090],'qgd',18)
        # steel nib: a bent leaf with a slit
        un=np.linspace(0,.088,16); hw=np.interp(un,[0,.004,.020,.040,.060,.088],[.006,.014,.040,.070,.080,.072]); C=s.cen(un); 
        for s0,s1 in ((-1.,-.06),(.06,1.)):
            g=np.linspace(s0,s1,7); V=C[:,None]+np.stack([hw[:,None]*g[None],np.zeros((16,7)),hw[:,None]*.62*np.sqrt(np.maximum(0,1-g[None]**2*.96))],-1); N=np.stack([g*1.0,g*0,np.sqrt(np.maximum(.05,1-g**2))],-1); N/=np.linalg.norm(N,axis=1,keepdims=True); N=np.broadcast_to(N[None],V.shape); I=np.arange(16*7).reshape(16,7); Q=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4); T2=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); P.append((V.reshape(-1,3),N.reshape(-1,3),T2,np.full(len(T2),M['qn'])))
        V=C+[0,0,-.004]; P.append(_ribs(V,np.stack([hw*.9,hw*0,hw*0],1),np.tile([0,0,1.],(16,1)),M['qk']))
        # the vane: every barb is its own thin curved strip, in locks with slits between them
        wr=lambda u: np.interp(u,[.27,.31,.36,.45,.56,.70,.81,.90,.96,1.],[.10,.40,.66,.86,.94,.92,.80,.58,.34,.10]); wl=lambda u: np.interp(u,[.27,.32,.40,.50,.62,.76,.86,.94,1.],[.05,.22,.40,.50,.55,.52,.42,.27,.08])
        for sd,wf,nb in ((1,wr,230),(-1,wl,230)):
            i=0; lock=np.zeros(nb,int); cut=[]
            while i<nb: m=int(r.integers(7,24)); lock[i:i+m]=len(cut); cut.append((i,min(nb,i+m),.25*r.uniform()+(.95 if r.uniform()<.30 else 0))); i+=m
            for i in range(nb):
                u0=.272+(.988-.272)*(i+.5)/nb; a,b,dp=cut[lock[i]]; q=(i-a+.5)/(b-a)*2-1; th=np.radians(np.interp(u0,[.27,.45,.8,1.],[58,44,33,16]))-.21*dp*q-.012*r.normal(); w=wf(u0)*(1+.022*r.normal())*(1-.34*dp*abs(q)**3); l=w/np.sin(max(.30,th)); k=6; e=np.linspace(0,1,k); T=tan(np.array([u0]))[0]; S=np.cross(T,[0,0,1.])*sd; S/=np.linalg.norm(S)
                ang=th*(1-.42*e**1.3); dl=l/(k-1); st=np.cumsum(np.r_[0,np.full(k-1,dl)]); D=np.cos(ang)[:,None]*T+np.sin(ang)[:,None]*S; C=s.cen(np.array([u0]))[0]+np.vstack([[0,0,0],np.cumsum((D[1:]+D[:-1])/2*dl,0)]); o=np.abs(st*np.sin(th)); C[:,2]+=-.16*o**1.7+.007*np.sin(i*1.9)+.05*o*(1 if sd>0 else .5); X=np.cross(D,[0,0,1.]); X/=np.linalg.norm(X,axis=1,keepdims=True); hb=(.988-.272)*s.L/nb*np.sin(th)*np.array([1.5,2.1,2.2,1.9,1.15,.20]); tl=.20*(1 if i%2 else -1)+.13*r.normal(); N=np.array([0,0,1.])+X*tl+S*(.34*o[:,None]); N/=np.linalg.norm(N,axis=1,keepdims=True); m=int(np.clip(1.5+1.05*r.normal()+(.9 if i%7==0 else 0),0,4)); P.append(_ribs(C,X*hb[:,None],N,M[f'qf{m}']))
        for i in range(46):   # down at the foot of the vane
            sd=1 if i%2 else -1; u0=r.uniform(.235,.300); T=tan(np.array([u0]))[0]; S=np.cross(T,[0,0,1.])*sd; k=9; e=np.linspace(0,1,k); l=r.uniform(.22,.60); a=np.radians(r.uniform(52,105))-r.uniform(-1.,1.7)*e**1.4; dl=l/(k-1); D=np.cos(a)[:,None]*T+np.sin(a)[:,None]*S; C=s.cen(np.array([u0]))[0]+np.vstack([[0,0,0],np.cumsum(D[1:]*dl,0)]); C[:,2]+=.12*r.normal()*e; X=np.cross(D,[0,0,1.]); P.append(_ribs(C,X*(.0085*(1-.7*e))[:,None],np.tile([0,0,1.],(k,1)),M['qf1' if i%3 else 'qfl']))
        o=0; T=[]; 
        for p in P: T.append(p[2]+o); o+=len(p[0])
        s.V=np.concatenate([p[0] for p in P]).astype(np.float32); s.N=np.concatenate([p[1] for p in P]).astype(np.float32); s.T=np.concatenate(T).astype(np.int32); s.mk=np.concatenate([p[3] for p in P]).astype(np.int32); s.U=np.zeros((len(s.V),2),np.float32)
    def at(s,tip,ax,face,bend=(0,0)):   # ax: from the point to the end; face: which way the flat of the feather looks; bend: how much the air pushes the vane (x, z of the local frame)
        ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); f=np.asarray(face,float); f=f-ax*(f@ax); f/=np.linalg.norm(f); x=np.cross(ax,f); R=np.stack([x,ax,f],1).astype(np.float32); V=s.V.copy(); q=np.maximum(0,V[:,1]/s.L-.2)**2; V[:,0]+=q*bend[0]; V[:,2]+=q*bend[1]; return [(V@R.T+np.asarray(tip,np.float32)).astype(np.float32),(s.N@R.T).astype(np.float32),s.U,s.T,s.mk]
def _plate(M,z0,h,sc,mat,side):   # one arrow plate with a soft edge
    a=np.radians(24.5); K=[(0,0,.030),(np.cos(a),np.sin(a),.040),(.615,0,.030),(np.cos(a),-np.sin(a),.040)]; out=[]
    for i,(x,y,r) in enumerate(K):   # rounded corners
        p=np.array([x,y]); A=np.array(K[i-1][:2])-p; B_=np.array(K[(i+1)%4][:2])-p; A/=np.linalg.norm(A); B_/=np.linalg.norm(B_); w=np.arccos(np.clip(A@B_,-1,1))/2; d=min(r/np.tan(w),.10); p0,p1=p+A*d,p+B_*d
        for e in np.linspace(0,1,8): out.append((1-e)**2*p0+2*e*(1-e)*p+e*e*p1)
    O=np.array(out); c=np.array([.45,0]); n=len(O); d=np.roll(O,-1,0)-np.roll(O,1,0); nn=np.stack([d[:,1],-d[:,0]],1); nn/=np.linalg.norm(nn,axis=1,keepdims=True); nn*=np.sign(((O-c)*nn).sum(1).mean()); b=.016; R=[(O-nn*b*2.0,h,0.,1.),(O-nn*b*.6,h-b*.35,.55,.83),(O,h-b*1.6,1.,.15),(O,b*1.6,1.,-.1),(O-nn*b,0,.6,-.8)]; V=[];N=[]
    for q,z,s_,u_ in R: V.append(np.c_[q,np.full(n,z0+z)]); N.append(np.c_[nn*s_,np.full(n,u_)])
    V.append(np.array([[c[0],c[1],z0+h]])); N.append(np.array([[0,0,1.]])); V=np.concatenate(V)*sc; N=np.concatenate(N); N/=np.linalg.norm(N,axis=1,keepdims=True); j=np.arange(n); k=(j+1)%n; T=[]; mk=[]
    for q in range(4): A=q*n; T+=[np.stack([A+j,A+k,A+n+k],1),np.stack([A+j,A+n+k,A+n+j],1)]; mk+=[np.full(2*n,M[mat if q<1 else side])]
    T.append(np.stack([np.full(n,5*n),k,j],1)); mk.append(np.full(n,M[mat])); return V,N,np.concatenate(T),np.concatenate(mk)
class Arrow:   # local frame: x from the tip into the body, y across, z up
    def __init__(s,M,size=1.42,h=.058,gap=.030,n=4):
        P=[_plate(M,i*(h+gap),h,size,'cg','cg' if i==n-1 else 'cg2') for i in range(n)]; o=0; T=[]; s.H=(n*(h+gap)-gap)*size
        for p in P: T.append(p[2]+o); o+=len(p[0])
        s.V=np.concatenate([p[0] for p in P]).astype(np.float32); s.N=np.concatenate([p[1] for p in P]).astype(np.float32); s.T=np.concatenate(T).astype(np.int32); s.mk=np.concatenate([p[3] for p in P]).astype(np.int32); s.U=np.zeros((len(s.V),2),np.float32)
    def at(s,tip,ax,up): ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); up=np.asarray(up,float); up=up-ax*(up@ax); up/=np.linalg.norm(up); y=np.cross(up,ax); R=np.stack([ax,y,up],1).astype(np.float32); return [(s.V@R.T+np.asarray(tip,np.float32)).astype(np.float32),(s.N@R.T).astype(np.float32),s.U,s.T,s.mk]
BOT=[[0,0],[1.02,0],[1.10,.05],[1.12,.20],[1.05,.52],[.90,.86],[.77,1.08],[.74,1.15],[.84,1.20],[.86,1.26],[.80,1.31],[.70,1.34],[.68,1.52],[.76,1.57],[.77,1.66],[.70,1.71],[.60,1.71],[.57,1.62],[.56,1.30]]
def bottle(g,p,s=1.): g.lathe([[a*s,b*s] for a,b in BOT],'bot',p,48,cap=False); g.lathe([[0,1.30*s],[.58*s,1.30*s]],'ink',p,32,cap=False)
MK=[[0,0],[.03,.03],[.085,.20],[.16,.42],[.235,.62],[.275,.80],[.275,.92],[.235,1.05],[.16,1.13],[.07,1.17],[0,1.18]]
def marker(g,p,mat,s=1.,dot='mw'):   # a drop that stands on its point
    g.lathe([[a*s,b*s] for a,b in MK],mat,p,32,cap=False); g.lathe([[.118*s,1.152*s],[.112*s,1.178*s],[.05*s,1.192*s],[0,1.195*s]],dot,p,24,cap=False)
def cross3(M,p,yaw,s,mat='mxr',h=.17):   # a thick X that stands on the map
    G=Geo(M)
    for a in (yaw+np.pi/4,yaw-np.pi/4):
        c,q=np.cos(a),np.sin(a); L,w,b=.62*s,.105*s,.022*s; R=[(L,w,0),(L,w,h*s-b),(L-b,w-b,h*s)]; V=[];N=[]
        for l,ww,y in R:
            for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1)): X,Z=sx*l,sz*ww; V.append([p[0]+c*X+q*Z,p[1]+y,p[2]-q*X+c*Z])
        f=[]; 
        for k in range(2):
            for i in range(4): j=(i+1)%4; f.append([k*4+i,k*4+j,k*4+4+j,k*4+4+i])
        f.append([8,9,10,11])
        for q_ in f:
            v=[V[i] for i in q_]; n=np.cross(np.subtract(v[1],v[0]),np.subtract(v[2],v[0])); n=n/np.linalg.norm(n); m=np.mean(v,0)-np.array([p[0],p[1]+h*s*.4,p[2]]); n=n*(np.sign(n@m) or 1); G.raw(v,[[0,1,2],[0,2,3]],mat,n=[list(n)]*4)
    return G.pack()
