"""Painted porcelain: turned vessels, the painting on them, the way they break and the gold that joins them again.
V=Vessel(profile,h,paint,parts=26)          a vessel that can come apart: V.put(S,at,…) puts its pieces into a World; V.pose=f(i,t) -> 3x4 matrix of piece i (None: where it belongs)
V.seams(S,…,grow=f(j,t))                    the gold in its cracks, 0..1 of the length of crack j
turned(profile,h,paint)                     the same thing in one piece (mesh, skin)
drop(V,…)                                   what happens when it falls: where every piece lies at every moment"""
from .kit import *
from .kit import _mul
from scipy.interpolate import PchipInterpolator
COB,WINE,GOLD,WHITE='#22418C','#A3143F','#E9B24A','#F6F1EA'
# ---------------------------------------------------------------- outlines (radius, height), 1 = as high as the vessel
FORMS=dict(
 ashuun=[(0,0),(.150,0),(.168,.010),(.172,.026),(.190,.050),(.268,.150),(.338,.280),(.366,.420),(.352,.550),(.290,.670),(.200,.752),(.150,.800),(.136,.850),(.142,.905),(.172,.965),(.190,.992),(.186,1.)],
 dhiil=[(0,0),(.150,0),(.176,.012),(.186,.060),(.196,.200),(.206,.340),(.200,.480),(.176,.600),(.146,.690),(.132,.740),(.150,.775),(.196,.800),(.204,.830),(.196,.880),(.160,.950),(.146,.990),(.140,1.)],
 baaquli=[(0,0),(.300,0),(.330,.030),(.336,.110),(.400,.160),(.620,.330),(.790,.560),(.880,.800),(.930,.970),(.925,1.)],
 koob=[(0,0),(.240,0),(.262,.020),(.268,.075),(.330,.120),(.440,.280),(.480,.480),(.480,.700),(.500,.880),(.530,.985),(.522,1.)],
 dheri=[(0,0),(.260,0),(.300,.020),(.420,.120),(.560,.300),(.600,.480),(.560,.660),(.440,.800),(.370,.860),(.380,.920),(.440,.985),(.434,1.)],
 qullad=[(0,0),(.130,0),(.146,.010),(.150,.030),(.170,.060),(.240,.170),(.262,.290),(.236,.410),(.160,.520),(.098,.620),(.080,.740),(.082,.860),(.104,.960),(.124,.993),(.120,1.)],
 aqal=[(0,0),(.930,0),(.950,.010),(.955,.060),(.945,.220),(.890,.440),(.780,.640),(.610,.810),(.400,.930),(.200,.988),(.060,1.),(.004,1.)],
 kubad=[(.5*math.sin(math.radians(q)),.5-.5*math.cos(math.radians(q))) for q in range(0,181,6)],
 girgire=[(0,0),(.330,0),(.350,.020),(.346,.060),(.270,.170),(.170,.330),(.140,.450),(.160,.560),(.270,.700),(.380,.810),(.420,.900),(.424,.985),(.416,1.)])
class Form:
    """the outline as a curve: at(v) -> radius, height, normal; v = 0 at the middle of the foot .. 1 at the rim, along the wall"""
    def __init__(s,name,h):
        p=np.array(FORMS[name] if isinstance(name,str) else name,float); ball=name=='kubad'; q=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,q[-1],900); a=np.stack([PchipInterpolator(q,p[:,0])(u),PchipInterpolator(q,p[:,1])(u)],1); a=np.stack([np.convolve(np.pad(a[:,i],9,'edge'),np.hanning(19)/np.hanning(19).sum(),'valid') for i in (0,1)],1); a[0]=p[0]; a[-1]=p[-1]; a=np.stack([.5*np.sin(np.linspace(0,np.pi,900)),.5-.5*np.cos(np.linspace(0,np.pi,900))],1) if ball else a; s.p=a*h; s.h=h; L=np.r_[0,np.cumsum(np.hypot(*np.diff(s.p,axis=0).T))]; s.L=L[-1]; s.v=L/L[-1]; d=np.gradient(s.p,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); s.n=np.stack([d[:,1],-d[:,0]],1); s.R=float(s.p[:,0].max())
    def at(s,v): return [np.interp(v,s.v,a) for a in (s.p[:,0],s.p[:,1],s.n[:,0],s.n[:,1])]
    def v_of(s,y): return float(np.interp(y*s.h,np.maximum.accumulate(s.p[:,1]),s.v))
def surface(F,th,v,off=0.):
    r,y,nr,ny=F.at(v); c,s_=np.cos(th),np.sin(th); P_=np.stack([(r+nr*off)*c,y+ny*off,(r+nr*off)*s_],-1); return P_,np.stack([nr*c,ny,nr*s_],-1)
# ---------------------------------------------------------------- the painting: drawn on the unrolled wall
class Sheet_:
    """the unrolled wall: x 0..W around, y 0 at the rim .. H at the foot, in centimetres of the widest place. .c colours, .m gold, .h heights"""
    def __init__(s,F,q=26.):
        s.F=F; s.W=2*math.pi*F.R*100; s.H=F.L*100; s.q=q; s.w,s.hh=int(s.W*q),int(s.H*q); s.a=np.zeros((s.hh,s.w,4),np.uint8); s.g=np.zeros((s.hh,s.w,4),np.uint8); s.sa,s.cv=on(s.a); s.sg,s.gv=on(s.g); [c.scale(q,q) for c in (s.cv,s.gv)]
    def y(s,hh): return (1-s.F.v_of(hh))*s.H      # height 0..1 of the vessel -> y on the sheet
    def sx(s,hh): r=float(np.interp(s.F.v_of(hh),s.F.v,s.F.p[:,0])); return s.F.R/max(1e-4,r)      # how much wider things must be drawn there to look right
    def line(s,hh,w=.10,col=COB,dy=0.): y=s.y(hh)+dy; s.cv.drawRect(skia.Rect.MakeLTRB(-1,y-w/2,s.W+1,y+w/2),fill(col))
    def gold(s,hh,w=.12,dy=0.): y=s.y(hh)+dy; s.gv.drawRect(skia.Rect.MakeLTRB(-1,y-w/2,s.W+1,y+w/2),fill('#FFFFFF'))
    def around(s,n,hh,f,off=0.,dy=0.,gold=False):
        """n times the same motif around: f(cv) draws it around 0,0 in centimetres"""
        k=s.sx(hh); y=s.y(hh)+dy; c=s.gv if gold else s.cv
        for i in range(-1,n+1): c.save(); c.translate((i+.5+off)*s.W/n,y); c.scale(k,1.); f(c); c.restore()
    def done(s,white=WHITE,seed=1,aged=.5):
        """-> colour, heights, material (rough, metal, -, varnish)"""
        s.sa.flushAndSubmit(); s.sg.flushAndSubmit(); h,w=s.a.shape[:2]; A=s.a[...,3:].astype(np.float32)/255; f=tex.fb(1024,sc=5,oc=5,seed=seed); f=cv2.resize(f,(w,h)); g=cv2.resize(tex.fb(1024,sc=34,oc=4,seed=seed+3),(w,h)); C=np.array(bgr8(white),np.float32)*(1-.035*aged*(f[...,None]-.5)*2); ink=s.a[...,:3].astype(np.float32)/np.maximum(A,1e-3)*(A>0); al=A*np.clip(.80+.34*(g[...,None]-.42),.55,1.); C=C*(1-al)+ink*al; G=s.g[...,3:].astype(np.float32)/255; C=C*(1-G)+np.array(bgr8(GOLD),np.float32)*(.90+.2*(g[...,None]-.5))*G; M=np.zeros((h,w,4),np.uint8); G=G[...,0]; M[...,0]=np.clip((38+20*(g-.5))*(1-G)+(56+40*(g-.5))*G,0,255); M[...,1]=G*235; M[...,3]=np.clip(225*(1-G)+90*G,0,255); H_=.6*f+cv2.GaussianBlur(A[...,0],(0,0),2.)*.9+cv2.GaussianBlur(G,(0,0),2.)*2.2; return np.clip(C,0,255).astype(np.uint8),H_.astype(np.float32),M
def petal(w,h,k=.5): p=skia.Path(); p.moveTo(0,-h); p.cubicTo(w*.62,-h*.62,w*.62,-h*.10,w*.30,0); p.lineTo(-w*.30,0); p.cubicTo(-w*.62,-h*.10,-w*.62,-h*.62,0,-h); p.close(); return p
def starp(r,n=8,k=.62,a=0.): return poly([(math.cos(math.pi*i/n+a)*(r if i%2==0 else r*k),math.sin(math.pi*i/n+a)*(r if i%2==0 else r*k)) for i in range(2*n)],True)
def leaf(l,w): p=skia.Path(); p.moveTo(0,0); p.cubicTo(l*.30,-w,l*.72,-w*.8,l,0); p.cubicTo(l*.72,w*.8,l*.30,w,0,0); p.close(); return p
def rosette(cv,R,a=COB,b=WINE,gold=None):
    """a star of eight with a flower in it"""
    cv.drawPath(starp(R,8,.76),stroke(a,.10)); cv.drawPath(starp(R*.86,8,.76),fill(a))
    for i in range(8): cv.save(); cv.rotate(i*45); cv.drawPath(xform(petal(R*.30,R*.62),1,1,0,-R*.12),fill(WHITE)); cv.drawPath(xform(petal(R*.15,R*.36),1,1,0,-R*.22),fill(b)); cv.restore()
    cv.drawCircle(0,0,R*.155,fill(WHITE)); cv.drawCircle(0,0,R*.095,fill(b))
def vine(cv,W,n,A,col=COB,berry=WINE,lw=.085,l=1.05,w=.30):
    """a stem in waves around the whole wall, leaves and berries on it"""
    p=skia.Path(); X=np.linspace(-1,W+1,900); Y=A*np.sin(X/W*n*2*math.pi); p.moveTo(float(X[0]),float(Y[0])); [p.lineTo(float(x),float(y)) for x,y in zip(X[1:],Y[1:])]; cv.drawPath(p,stroke(col,lw))
    m=n*6
    for i in range(m):
        x=(i+.5)/m*W; y=A*math.sin(x/W*n*2*math.pi); d=math.degrees(math.atan(A*n*2*math.pi/W*math.cos(x/W*n*2*math.pi))); sg=1 if i%2 else -1; cv.save(); cv.translate(x,y); cv.rotate(d+sg*52); cv.drawPath(leaf(l,w),fill(col)); cv.drawLine(l*.12,0,l*.80,0,stroke(WHITE,.045)); cv.restore()
        if i%6==2: q=-math.copysign(1,math.sin(x/W*n*2*math.pi)); [cv.drawCircle(x+dx,y+q*(.62+dy),.17,fill(berry)) for dx,dy in ((-.2,0),(.2,0),(0,.32))]
# ---------------------------------------------------------------- in one piece
def atlas(C,H_,M,raw='#D9C6AE'):
    """the painted wall above, plain glaze (left) and the raw break (right) in the lowest eighth"""
    h,w=C.shape[:2]; e=h//7; A=np.empty((h+e,w,3),np.uint8); A[:h]=C; f=cv2.resize(tex.fb(512,sc=60,oc=4,seed=9),(w,e)); A[h:]=np.clip(np.array(bgr8(WHITE),np.float32)*np.array((.955,.97,.985),np.float32),0,255); r=w//2; A[h:,r:]=np.clip(np.array(bgr8(raw),np.float32)*(.72+.5*f[:,r:,None]),0,255); B=np.zeros((h+e,w),np.float32); B[:h]=H_; B[h:,r:]=f[:,r:]*3.; N_=np.zeros((h+e,w,4),np.uint8); N_[:h]=M; N_[h:]=(40,0,0,215); N_[h:,r:]=(215,0,0,0); return A,B,N_,h/(h+e)
def turned(form,h,paint,q=22.,n=96,m=110,wall_=.011,white=WHITE,seed=1):
    F=Form(form,h); sh=Sheet_(F,q); paint(sh); C,H_,M=sh.done(white,seed); A,B,N_,k=atlas(C,H_,M); sk=Skin(img=A,bump=B,bk=.00016,mat=N_,coat=1.,rough=.15,two=True); th,v=np.linspace(0,2*np.pi,n+1),np.linspace(0,1,m+1); T_,V_=np.meshgrid(th,v); P_,N1=surface(F,T_,V_); a=grid(P_,np.stack([T_/(2*np.pi),(1-V_)*k],-1),True); a.N=np.ascontiguousarray(N1.reshape(-1,3),np.float32); v2=np.linspace(.02,1,m//2+1); T2,V2=np.meshgrid(th,v2); P2,N2=surface(F,T2,V2,-wall_); b=grid(P2,np.stack([T2*0+.25,V2*0+(k+1)/2],-1)); b.N=np.ascontiguousarray(-N2.reshape(-1,3),np.float32); lp=np.linspace(0,1,6); r0,y0,_,_=F.at(np.ones(1)); ring=np.stack([np.stack([(P_[-1]*(1-u)+P2[-1]*u)+[0,wall_*.45*math.sin(math.pi*u),0]],0)[0] for u in lp]); c=grid(ring,np.stack([np.repeat(th[None]/(2*np.pi),6,0),np.full((6,n+1),.004)],-1),True); return merge(a,b,c),sk,F
# ---------------------------------------------------------------- broken
class Vessel:
    """a vessel made of pieces. parts = how many; seed = how it breaks"""
    def __init__(s,form,h,paint,parts=24,seed=3,q=26.,nt=300,nv=170,wall_=.012,white=WHITE,rough=.020,low=.10):
        F=s.F=Form(form,h); s.h=h; sh=Sheet_(F,q); paint(sh); A,B,N_,k=atlas(*sh.done(white,seed)); s.skin=Skin(img=A,bump=B,bk=.00016,mat=N_,coat=1.,rough=.15,two=True); R=np.random.RandomState(seed)
        # the middles of the pieces: spread evenly over the wall, smaller ones where it hits
        vv=np.linspace(0,1,400); w=np.interp(vv,F.v,F.p[:,0]); c=np.cumsum(w)/w.sum(); best=None
        P_=[]
        while len(P_)<parts:
            cand=[]
            for _ in range(26): v=float(np.interp(R.rand(),c,vv)); th=R.rand()*2*np.pi; p=surface(F,np.array(th),np.array(v))[0]; d=min([np.linalg.norm(p-q_)/(.62+.75*q_[1]/h) for q_ in P_] or [9]); cand.append((d/(.62+.75*p[1]/h),tuple(p)))
            P_.append(np.array(max(cand,key=lambda u:u[0])[1]))
        s.seed_=S_=np.array(P_); fr=[R.randn(3,3)*q_ for q_ in (9.,21.,47.)]; ph=[R.rand(3)*6.28 for _ in range(3)]
        def warp(P): return P+sum(np.sin(P/h*0.45@m_.T*1.0+p_)*rough*h*a for m_,p_,a in zip(fr,ph,(1.6,.7,.32)))
        th=np.linspace(0,2*np.pi,nt+1)[:-1]; v=np.linspace(.0,1.,nv+1); T_,V_=np.meshgrid(th,v); P0,_=surface(F,T_,V_); D=np.linalg.norm(warp(P0)[:,:,None]-S_[None,None],axis=-1); tc,vc=T_[:-1]+np.pi/nt,(V_[:-1]+V_[1:])/2; Pc,_=surface(F,tc,vc); Dc=np.linalg.norm(warp(Pc)[:,:,None]-S_[None,None],axis=-1); lab=Dc.argmin(-1); s.lab=lab      # (nv,nt)
        # corners on a border move onto the border: clean edges
        a=np.stack([np.roll(np.vstack([lab[:1],lab]),1,1),np.vstack([lab[:1],lab]),np.roll(np.vstack([lab,lab[-1:]]),1,1),np.vstack([lab,lab[-1:]])],-1); T2,V2=T_.copy(),V_.copy(); e=1e-3
        for i,j in np.argwhere(a.max(-1)!=a.min(-1)):
            q_=np.unique(a[i,j])
            if len(q_)!=2 or i in(0,): continue
            x,y=T_[i,j],V_[i,j]
            for _ in range(3):
                g=lambda x_,y_:(lambda p:float(np.linalg.norm(p-S_[q_[0]])-np.linalg.norm(p-S_[q_[1]])))(warp(surface(F,np.array(x_),np.array(min(1.,max(0.,y_))))[0])); g0=g(x,y); gx,gy=(g(x+e,y)-g0)/e,(g(x,y+e)-g0)/e
                if i==nv: gy=0.
                m2=(gx*nt/(2*np.pi))**-0*(gx*gx*(2*np.pi/nt)**2+gy*gy*(1/nv)**2)
                if m2<1e-14: break
                x-=np.clip(g0*gx*(2*np.pi/nt)**2/m2,-.6*2*np.pi/nt,.6*2*np.pi/nt); y-=np.clip(g0*gy*(1/nv)**2/m2,-.6/nv,.6/nv)
            T2[i,j]=np.clip(x,T_[i,j]-.72*2*np.pi/nt,T_[i,j]+.72*2*np.pi/nt); V2[i,j]=np.clip(y,V_[i,j]-.72/nv,min(1.,V_[i,j]+.72/nv)) if i<nv else 1.
        T3=np.c_[T2,T2[:,:1]+2*np.pi]; V3=np.c_[V2,V2[:,:1]]; Po,No=surface(F,T3,V3); w_=np.minimum(wall_,np.interp(V3,F.v,F.p[:,0])*.6)[...,None]; Pi=Po-No*w_; s.T3,s.V3,s.Po,s.No=T3,V3,Po,No; s.k=k; s.mesh,s.mid,s.pts=[],[],[]; W1=nt+1; idx=np.arange((nv+1)*W1).reshape(nv+1,W1); uo=np.stack([T3/(2*np.pi),np.clip((1-V3)*k,.0015,k-.0015)],-1).reshape(-1,2); PO,NO,PI=Po.reshape(-1,3),No.reshape(-1,3),Pi.reshape(-1,3)
        for k_ in range(parts):
            ii,jj=np.nonzero(lab==k_)
            if not len(ii): s.mesh.append(None); s.mid.append(np.zeros(3)); s.pts.append(np.zeros((1,3))); continue
            q4=np.stack([idx[ii,jj],idx[ii,jj+1],idx[ii+1,jj],idx[ii+1,jj+1]],1); u_,inv=np.unique(q4,return_inverse=True); inv=inv.reshape(q4.shape); n=len(u_); mid=PO[u_].mean(0)
            Ia=np.vstack([inv[:,[0,2,1]],inv[:,[1,2,3]]]); Ib=np.vstack([inv[:,[0,1,2]],inv[:,[1,3,2]]])+n; X=[PO[u_]-mid,PI[u_]-mid]; Nn=[NO[u_],-NO[u_]]; Uu=[uo[u_],np.tile([.2,(k+1)/2],(n,1))]; I_=[Ia,Ib]; m=2*n
            for (da,db),(e0,e1),back in (((0,-1),(0,2),1),((0,1),(1,3),0),((-1,0),(0,1),0),((1,0),(2,3),1)):      # the break: from the outer to the inner wall
                ni=ii+da; nj=(jj+db)%nt; ot=np.where((ni<0),k_,np.where(ni>=nv,-2,lab[np.clip(ni,0,nv-1),nj])); b_=ot!=k_
                if not b_.any(): continue
                rim=(ot[b_]==-2); A_,B_=q4[b_][:,e0],q4[b_][:,e1]; a0,b0,a1,b1=PO[A_],PO[B_],PI[A_],PI[B_]; nn=np.cross(b0-a0,a1-a0); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); nn=nn if back==0 else -nn; c_=len(A_); nn=np.where(rim[:,None],[0,1,0],nn); L_=(T3.reshape(-1)[A_]*3+V3.reshape(-1)[A_]*7)%.4; uv=lambda z,y_:np.where(rim[:,None],np.stack([T3.reshape(-1)[A_]/(2*np.pi),np.full(c_,.004)],1),np.stack([.55+z,np.full(c_,y_)],1)); X+=[a0-mid,b0-mid,a1-mid,b1-mid]; Nn+=[nn]*4; Uu+=[uv(L_,k+(1-k)*.35),uv(L_+.006,k+(1-k)*.35),uv(L_,k+(1-k)*.65),uv(L_+.006,k+(1-k)*.65)]; j_=np.arange(c_); I_+=[np.vstack([np.c_[m+j_,m+c_+j_,m+2*c_+j_],np.c_[m+c_+j_,m+3*c_+j_,m+2*c_+j_]])]; m+=4*c_
            s.mesh.append(Mesh(np.vstack(X),np.vstack(Nn),np.vstack(Uu),np.vstack(I_))); s.mid.append(mid); g=PO[u_]-mid; s.pts.append(np.vstack([g[::max(1,len(g)//60)],(PI[u_]-mid)[::max(1,len(g)//20)]]))
        s.n=parts; s.mid=np.array(s.mid); s._seams(nt,nv); s.items=None
    def again(s):
        """the same vessel for another place"""
        import copy; q=copy.copy(s); q.items=None; return q
    def put(s,S,at=(0,0,0),rot=0.,sc=1.,pose=None,base=None):
        """pose(i,t) -> 3x4 matrix in the space of the vessel (its foot at 0,0,0) for the piece i, or None: where it belongs. base(t) -> 3x4 matrix of the whole"""
        s.base=base or (lambda t,M=place_(at,(0,rot,0),sc):M); s.pose=pose or (lambda i,t:None); s.items=[S.add(m,s.skin) if m is not None else None for m in s.mesh]
        def tick(t):
            B=s.base(t)
            for i,it in enumerate(s.items):
                if it is None: continue
                it.on=B is not None
                if B is None: continue
                q=s.pose(i,t); it.M=_mul(B,np.c_[np.eye(3),s.mid[i]] if q is None else q)
        s.tick=tick; S.ticks.append(tick); return s
    # the cracks as lines, for the gold
    def _seams(s,nt,nv):
        lab=s.lab; E={}; idx=lambda i,j:i*nt+(j%nt)
        for i in range(nv):
            for j in range(nt):
                a=lab[i,j]
                b=lab[i,(j+1)%nt]
                if a!=b: E.setdefault((min(a,b),max(a,b)),[]).append((idx(i,j+1),idx(i+1,j+1)))
                if i+1<nv and lab[i+1,j]!=a: b=lab[i+1,j]; E.setdefault((min(a,b),max(a,b)),[]).append((idx(i+1,j),idx(i+1,j+1)))
        T,V_=s.T3[:,:-1].reshape(-1),s.V3[:,:-1].reshape(-1); s.lines=[]
        for ab,L in E.items():
            G_={}
            for a,b in L: G_.setdefault(a,[]).append(b); G_.setdefault(b,[]).append(a)
            left=set(G_)
            while left:
                ends=[p for p in left if len([q for q in G_[p] if q in left])<=1] or [next(iter(left))]; p=ends[0]; path=[p]; left.discard(p)
                while True:
                    nx=[q for q in G_[path[-1]] if q in left]
                    if not nx: break
                    path.append(nx[0]); left.discard(nx[0])
                if len(path)<5: continue
                th=np.unwrap(T[path]); v=V_[path]; g=np.exp(-.5*(np.arange(-4,5)/1.7)**2); g/=g.sum(); sm=lambda z:np.r_[z[0],np.convolve(np.pad(z,4,'edge'),g,'valid')[1:-1],z[-1]]; s.lines.append((ab,np.stack([sm(th),sm(v)],1)))
    def seams(s,S,skin=None,r=.0021,grow=None,seed=5,base=None,inside=False,lift=.35):
        """gold in the cracks. grow(j,t) 0..1. -> items"""
        skin=skin or gold('#F2BC55',rough=.16); R=np.random.RandomState(seed); out=[]; s.geo=[]
        for j,(ab,q) in enumerate(s.lines):
            m=len(q); P_,N_=surface(s.F,q[:,0],q[:,1]); k=np.interp(np.arange(m),np.linspace(0,m,max(3,m//7)),R.rand(max(3,m//7))); rr=r*(.62+.85*k); P_=P_+N_*(rr[:,None]*(lift-.35)*0-r*.25); me=tube(P_,rr,8); it=S.add(me,skin,shadow=False); it.full=me.I; it.rows=m; out.append(it); s.geo.append((ab,q,P_,rr))
        s.gold=out; g=grow or (lambda j,t:1.); b=base or (lambda t:s.base(t))
        def tick(t):
            B=b(t)
            for j,it in enumerate(out):
                k=clamp(g(j,t)); it.on=B is not None and k>.002
                if not it.on: continue
                it.M=B; a=max(1,int(math.ceil(k*(it.rows-1)))); n8=8; q=it.full; nn=(it.rows-1)*n8
                if k<1: rows=np.r_[np.arange(a*n8),nn+np.arange(a*n8)]; m_=Mesh.__new__(Mesh); m_.P,m_.N,m_.T,m_.I=it.mesh.P,it.mesh.N,it.mesh.T,np.ascontiguousarray(q[rows]); it.mesh=m_
                elif len(it.mesh.I)!=len(q): m_=Mesh.__new__(Mesh); m_.P,m_.N,m_.T,m_.I=it.mesh.P,it.mesh.N,it.mesh.T,q; it.mesh=m_
        S.ticks.append(tick); return out
# ---------------------------------------------------------------- how it falls, how it comes together again
def rotv(v):
    """a turn around the axis v by |v| radians"""
    a=float(np.linalg.norm(v)); 
    if a<1e-9: return np.eye(3)
    x,y,z=np.asarray(v,float)/a; K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def vrot(R):
    c=clamp((np.trace(R)-1)/2,-1.,1.); a=math.acos(c)
    if a<1e-6: return np.zeros(3)
    if a>math.pi-1e-3: w,v=np.linalg.eigh((R+R.T)/2); return v[:,int(np.argmax(w))]*a
    return np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*math.sin(a))*a
class Fall:
    """the pieces of V hit a floor at y=0. M0 = 3x4 matrix of the vessel at the moment of the blow, v0 its speed (m/s), burst = how far they fly. pose(i,u): piece i, u seconds after the blow (real time: slow it down yourself)"""
    def __init__(s,V,M0,v0=(0,-4.,0),w0=(0,0,0),burst=1.1,secs=2.6,seed=2,hop=.34,fr=.55,hz=720,drag=1.2):
        R=np.random.RandomState(seed); n=V.n; s.hz=120; st=hz//s.hz; N=int(secs*hz); s.C,s.R=np.zeros((n,N//st+1,3)),np.zeros((n,N//st+1,3,3)); M0=np.asarray(M0,float); A=M0[:,:3]; k=np.linalg.norm(A[:,0]); A=A/k; s.k=k; cen=M0[:,3]+A@(np.mean([m for m,q in zip(V.mid,V.mesh) if q is not None],0)*k); dt=1./hz; g=np.array([0,-9.81,0])
        for i in range(n):
            if V.mesh[i] is None: continue
            P=V.pts[i]*k; I=np.einsum('ij,ij->',P,P)*np.eye(3)/len(P)-P.T@P/len(P)+np.eye(3)*1e-6; Ii=np.linalg.inv(I); c=M0[:,3]+A@(V.mid[i]*k); Rt=A.copy(); o=c-cen; hgt=max(0.,c[1]); out=np.array([o[0],0,o[2]]); out/=max(1e-3,np.linalg.norm(out)); near=math.exp(-hgt/.16); v=np.asarray(v0,float)*(1-near)*.80+np.cross(w0,o)*.4+out*burst*(.35+.9*R.rand())*(.55+.75*near)+np.array([0,abs(v0[1])*hop*near*(.35+R.rand()),0])+R.randn(3)*.16*burst; w=np.cross([0,1,0],out)*(2.+7.*R.rand())*burst*.7+R.randn(3)*2.4*burst; s.C[i,0],s.R[i,0]=c,Rt; calm=0
            for q in range(1,N+1):
                if calm<60:
                    v=v+g*dt; v*=1-drag*.10*dt; w*=1-drag*.5*dt; c=c+v*dt; Rt=rotv(w*dt)@Rt; X=P@Rt.T; y=X[:,1]+c[1]; lo=y.min()
                    if lo<.0:
                        for j in np.argsort(y)[:3]:
                            if y[j]>=.0008: continue
                            r=X[j]; vp=v+np.cross(w,r); vn=vp[1]
                            if vn<0:
                                RI=Rt@Ii@Rt.T; kn=1+np.cross(RI@np.cross(r,[0,1,0]),r)[1]; e=.22 if vn<-.5 else 0.; jn=-(1+e)*vn/kn; J=np.array([0,jn,0]); tg=vp.copy(); tg[1]=0; tl=np.linalg.norm(tg)
                                if tl>1e-6: T_=tg/tl; kt=1+T_@np.cross(RI@np.cross(r,T_),r); J-=T_*min(fr*jn,tl/kt)
                                v=v+J; w=w+RI@np.cross(r,J)
                        c[1]-=lo*.6
                        if np.dot(v,v)+np.dot(w,w)*.004<.010: v*=.90; w*=.90
                    calm=calm+1 if np.dot(v,v)<2e-4 and np.dot(w,w)<.02 else 0
                if q%st==0: s.C[i,q//st],s.R[i,q//st]=c,Rt
        s.V=V; s.N=N//st
    def at(s,i,u): q=clamp(u*s.hz,0,s.N); a=int(q); b=min(s.N,a+1); f=q-a; c=s.C[i,a]*(1-f)+s.C[i,b]*f; R0=s.R[i,a]; return c,rotv(vrot(s.R[i,b]@R0.T)*f)@R0 if f>1e-3 else R0
    def pose(s,i,u): c,R=s.at(i,u); return np.c_[R*s.k,c]
    def knocks(s,least=.12):
        """every time a piece strikes the floor or tips over: [(seconds after the blow, piece, how hard 0..1, where)]. The sounds of the film use the same blows that are seen"""
        o=[]; big=max(float((q.max(0)-q.min(0)).max()) for q,m in zip(s.V.pts,s.V.mesh) if m is not None)
        for i,m in enumerate(s.V.mesh):
            if m is None: continue
            v=np.diff(s.C[i,:,1])*s.hz; j=v[1:]-v[:-1]+9.81/s.hz; W=np.einsum('nij,nkj->nik',s.R[i,1:],s.R[i,:-1]); w=np.arccos(np.clip((np.trace(W,axis1=1,axis2=2)-1)/2,-1,1))*s.hz; j=np.maximum(j,.012*np.abs(np.diff(w))); size=float((s.V.pts[i].max(0)-s.V.pts[i].min(0)).max())/big; last=-1.
            for k in np.argsort(-j)[:14]:
                u=(k+1)/s.hz
                if j[k]<least or any(abs(u-q[0])<.035 for q in o if q[1]==i): continue
                o.append((u,i,min(1.,j[k]/3.)*(.35+.65*size),s.C[i,k+1].copy(),size))
        return sorted(o,key=lambda q:q[0])
def homes(V,t0,d,spread=.42,ease=None,near=.97):
    """when each piece of a `gather` is back in its place: [(second, piece)] (for the sounds)"""
    ease=ease or bez(.45,.02,.30,1.); y=V.mid[:,1]; o=(y-y.min())/max(1e-6,y.max()-y.min()); r=np.random.RandomState(4); o=np.clip(o*.82+r.rand(V.n)*.18,0,1); u=next(q for q in np.linspace(0,1,400) if ease(q)>=near); return sorted((float(t0+o[i]*d*spread+u*d*(1-spread)),i) for i in range(V.n) if V.mesh[i] is not None)
def gather(V,start,t0,d,spread=.42,arc=.16,ease=None,turn=0.):
    """from where the pieces lie (start(i) -> 3x4 in the space of the vessel) back to where they belong. t0, d = when and how long; the lowest come first; arc = how high they fly. -> f(i,t)"""
    ease=ease or bez(.45,.02,.30,1.); y=V.mid[:,1]; o=(y-y.min())/max(1e-6,y.max()-y.min()); r=np.random.RandomState(4); o=np.clip(o*.82+r.rand(V.n)*.18,0,1); S0=[np.asarray(start(i),float) if V.mesh[i] is not None else None for i in range(V.n)]; Q=[None if a is None else vrot(a[:,:3]/np.linalg.norm(a[:,0])) for a in S0]
    def f(i,t):
        if S0[i] is None: return None
        k=ease(clamp((t-t0-o[i]*d*spread)/(d*(1-spread))))
        if k>=1: return None
        a=S0[i]; c=a[:,3]*(1-k)+V.mid[i]*k; e=math.sin(math.pi*k); out=V.mid[i]*[1,0,1]; l=np.linalg.norm(out); c=c+np.array([0,arc*(.5+o[i]),0])*e+(out/l if l>1e-6 else out)*arc*.55*e; sc=np.linalg.norm(a[:,0]); return np.c_[rotv(Q[i]*(1-k))*(sc*(1-k)+k),c]
    return f
