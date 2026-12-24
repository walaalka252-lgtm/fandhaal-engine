"""What stands in a space. Small letters: a shape (Mesh) that you add yourself with a skin. Functions that begin with S: they put a whole thing, with its skins, into the space and give back what can move.
All sizes in metres, all things stand on 0,0,0 and face us (+z)."""
from .skins import *
from .sand import silhouette
R_=np.random.RandomState
def P2(d): p=skia.Path(); d(p); return p
def cm(path): return dict(path=path,k=.01)
# ---------------------------------------------------------------- cloth
def drape(w,h,folds=9,deep=.07,seed=1,n=(26,120),gather=1.,t=0.,wind=0.,foot=.0,flare=.25):
    """a hanging curtain, top at y=h; gather <1: pulled together; wind moves it (t = time)"""
    r=R_(seed); u,v=np.meshgrid(np.linspace(-.5,.5,n[1]),np.linspace(0,1,n[0])); ph=r.rand(4)*6.3; a=2*np.pi*folds*(u+.5)+.55*np.sin(3.1*(u+.5)*2+ph[0])+.35*np.sin(7*(u+.5)+ph[1]); k=(.55+flare*2*v**1.2*.6)*(1+.6*(1/max(.2,gather)-1)); z=deep*k*(np.sin(a)+.22*np.sin(2*a+ph[2]+v*1.3)); x=w*gather*u*(1+flare*.10*v)+deep*.35*np.cos(a)*k; z=z+wind*v**1.5*(np.sin(u*5+t*1.7+ph[3])+.5*np.sin(u*11-t*2.6))*.10; y=h*(1-v)+foot*np.sin(a*.5)*v; return grid(np.stack([x,y,z],-1),np.stack([u*w*1.9,v*h],-1))
def sheet_(w,h,t=0.,wind=.12,n=(30,44),seed=1,belly=.10):
    """washing, a sail, a banner: held at the top, moved by the wind"""
    u,v=np.meshgrid(np.linspace(-.5,.5,n[1]),np.linspace(0,1,n[0])); s=seed*1.7; z=wind*v**1.15*(np.sin(u*3.1+t*1.9+s)+.55*np.sin(u*7.3-t*2.9+v*3+s*2)+.35*np.sin(v*6-t*3.7+s))+belly*np.sin(np.pi*v)*np.cos(np.pi*u); y=h*(1-v)-.03*np.cos(u*2*np.pi*1.)*(1-v)*0-abs(wind)*.10*v*np.cos(t*1.9+s); return grid(np.stack([u*w,y,z],-1))
def redo(item,mesh): item.mesh=mesh
# ---------------------------------------------------------------- buildings
def house(w=4.,h=6.,d=3.,floors=2,cols=3,ww=.72,wh=1.15,door=1,recess=.16,seed=1,first=.9,trim=.07,ledge=.06):
    """a house front with real window holes -> dict of shapes: walls, trims, lit, dark (panes), door"""
    r=R_(seed); fh=h/floors; cw=w/cols; W_,T_,L_,D_,O_=[],[],[],[],[]; t=.22; zf=d/2
    W_.append((box(w,h,d-t),(0,0,-t/2)))
    for f in range(floors):
        y0=f*fh; wy=y0+(fh-wh)*.52
        for c in range(cols):
            x=(c-(cols-1)/2)*cw; isd=f==0 and door is not None and c==door; a,b,yy=(ww*1.18,min(fh*.78,wh*1.72),y0) if isd else (ww,wh,wy); L=(cw-a)/2
            W_+=[(box(L,fh,t),(x-cw/2+L/2,y0,zf-t/2)),(box(L,fh,t),(x+cw/2-L/2,y0,zf-t/2)),(box(a,y0+fh-yy-b,t),(x,yy+b,zf-t/2))]
            if yy-y0>.01: W_.append((box(a,yy-y0,t),(x,y0,zf-t/2)))
            q=(card(a,b),(x,yy+b/2,zf-recess)); (O_ if isd else L_ if r.rand()<.62 else D_).append(q)
            T_+=[(box(a+2*trim,trim,.09,.01),(x,yy+b,zf+.02)),(box(trim,b,.07,.01),(x-a/2-trim/2,yy,zf+.02)),(box(trim,b,.07,.01),(x+a/2+trim/2,yy,zf+.02))]
            if not isd: T_+=[(box(a+4*trim,trim*.9,.20,.01),(x,yy-trim*.9,zf+.06)),(box(.045,b,.04),(x,yy,zf-recess+.03)),(box(a,.045,.04),(x,yy+b*.55,zf-recess+.03))]
        if f: T_.append((box(w+.10,ledge*1.6,.16,.015),(0,y0-ledge*.8,zf+.02)))
    T_.append((box(w+.22,.16,d+.22,.02),(0,h,0))); T_.append((box(w+.12,.30,.10,.02),(0,0,zf+.03))); g=lambda q:merge(*q) if q else None; return dict(walls=wrap(g(W_)),trims=g(T_),lit=g(L_),dark=g(D_),door=g(O_),w=w,h=h,d=d)
def gable(w,h,d,over=.25,t=.09):
    """a pitched roof (stands on the wall)"""
    a=math.atan2(h,w/2); l=math.hypot(w/2,h)+over; q=box(l,t,d+2*over,.01); s=lambda m:(q,(m*(math.cos(a)*(l/2-over*.0)-w/2*0)-m*0,h-math.sin(a)*l/2,0),(0,0,-m*math.degrees(a))); tri=np.array([(-w/2,0,0),(w/2,0,0),(0,h,0)]); e=[Mesh(tri+[0,0,z],[[0,0,1 if z>0 else -1]]*3,tri[:,:2],[[0,1,2]]) for z in (d/2,-d/2)]; return merge(s(1),s(-1),*e)
def Shouse(S,at=(0,0,0),rot=0.,w=4.,h=6.,d=3.,wallskin=None,trim='#EFE6D6',win='#FFC978',k=1.6,roof=None,doorcol='#4A2F20',sc=1.,**q):
    """a whole house: lit windows shine (k). roof: None (flat), or a skin (pitched)"""
    H_=house(w,h,d,**q); G_=[]; a=lambda m,s,**z:G_.append(S.add(m,s,at,(0,rot,0),sc,**z)) if m is not None else None; a(H_['walls'],wallskin or plaster('#D9B48A')); a(H_['trims'],paint(trim,.5,.1)); a(H_['lit'],glow(win,k),shadow=False); a(H_['dark'],Skin('#141A22',rough=.08,coat=1.),shadow=False); a(H_['door'],paint(doorcol))
    if roof is not None: m=gable(w+.1,h*.30,d); G_.append(S.add(m.moved((0,h+.14,0)),roof,at,(0,rot,0),sc))
    return Group(G_).set(at,(0,rot,0),sc)
def arch(w=1.2,h=2.3,side=.5,top=.5): 
    """a wall with an arched opening, as a path in cm (use S.cut(arch(...),depth=…,k=.01))"""
    W_,H_=w+2*side,h+top; p=skia.Path(); p.addRect(skia.Rect.MakeLTRB(-W_*50,-H_*100,W_*50,0)); o=skia.Path(); r=w*50; o.moveTo(-r,2); o.lineTo(-r,-(h*100-r)); o.arcTo(skia.Rect.MakeLTRB(-r,-h*100,r,-h*100+2*r),180,180,False); o.lineTo(r,2); o.close(); return skia.Op(p,o,skia.PathOp.kDifference_PathOp)
def stairs(n=8,w=2.,rise=.17,run=.29,r=.015): return merge(*[(box(w,rise*(i+1),run,r),(0,0,-i*run)) for i in range(n)])
def column(h=3.,r=.18,n=32): return lathe([(1e-4,0),(r*1.7,0),(r*1.7,.10),(r*1.35,.14),(r*1.42,.20),(r*1.05,.26),(r,.34),(r*.94,h*.5),(r*.86,h-.36),(r*1.05,h-.30),(r*1.0,h-.24),(r*1.5,h-.10),(r*1.6,h-.09),(r*1.6,h),(1e-4,h)],n)
def railing(w=3.,h=.9,n=16,t=.022): return merge((box(w,.045,.05,.01),(0,h,0)),(box(w,.03,.03,.005),(0,.10,0)),*[(box(t,h,t),(x,0,0)) for x in np.linspace(-w/2+t,w/2-t,n)])
def planksw(w,h,n,gap=.012,t=.04,up=True,seed=1):
    """boards side by side (a fence, a door, a wall of slats)"""
    r=R_(seed); q=[]
    for i in range(n): b=(w if up else h)/n; c=(i+.5)*b-(w if up else h)/2; q.append((box(b-gap,h+(r.rand()-.5)*.02,t,.006),(c,0,(r.rand()-.5)*.012)) if up else (box(w,b-gap,t,.006),(0,i*b,(r.rand()-.5)*.01)))
    return merge(*q)
def city(n=70,area=(26,16),h=(1.5,7.),seed=1,clear=1.8,street=None):
    """many simple towers -> walls, lit windows"""
    r=R_(seed); W_,L_=[],[]
    for i in range(n):
        x,z=(r.rand()-.5)*area[0],-r.rand()*area[1]; 
        if abs(x)<clear: x+=math.copysign(clear,x)
        a,b,c=.8+1.3*r.rand(),h[0]+(h[1]-h[0])*r.rand()**1.7,.8+1.*r.rand(); W_.append((box(a,b,c,.02),(x,0,z))); nx,ny=max(2,int(a/.26)),max(3,int(b/.34))
        for j in range(ny):
            for k in range(nx):
                if r.rand()<.36: L_.append((card(a/nx*.52,b/ny*.46),(x+(k-(nx-1)/2)*a/nx*.94,(j+.55)*b/ny,z+c/2+.006)))
        if r.rand()<.4: W_.append((box(.05,.5+r.rand(),.05),(x,b,z)))
    return wrap(merge(*W_)),merge(*L_)
# ---------------------------------------------------------------- nature
def leafpic(kind='broad',col='#4C7A3C',dark='#2A4A26',n=128):
    """a small leaf (or needles) with transparency"""
    a=np.zeros((n,n,4),np.uint8); sf,cv=on(a); u=np.linspace(0,1,30)
    if kind=='broad': cv.drawPath(ribbon(np.c_[np.full(30,n/2),n*.04+u*n*.92],n*.62*np.sin(np.pi*np.clip(u,0,1)**.8)**.8+1),skia.Paint(AntiAlias=True,Shader=lin((0,0),(0,n),[(dark,1),(col,1)]))); cv.drawLine(n/2,n*.04,n/2,n*.94,stroke(cmix(col,'#FFFFFF',.35),n*.022))
    elif kind=='small':
        for i in range(9): y=n*(.08+.10*i); [cv.drawOval(skia.Rect.MakeXYWH(n/2+sg*n*.21-n*.17,y-n*.045,n*.34,n*.09),fill(cmix(col,dark,.5*((i+sg)%2)))) for sg in (-1,1)]
        cv.drawLine(n/2,0,n/2,n*.96,stroke(dark,n*.02))
    else: [cv.drawLine(n/2,n*(.05+.9*i/22),n/2+sg*n*.40,n*(.05+.9*i/22)-n*.16,stroke(cmix(col,dark,(i%3)/2),n*.030)) for i in range(23) for sg in (-1,1)]; cv.drawLine(n/2,0,n/2,n,stroke('#5A3E26',n*.03))
    sf.flushAndSubmit(); a[...,:3][a[...,3]<8]=bgr8(cmix(col,dark,.5)); return a
def leaves(P_,size,seed=1,up=.35,spread=1.):
    """many leaves at points (n,3): one shape, use with Skin(img=leafpic(...),cut=True,through=.6)"""
    r=R_(seed); n=len(P_); d=r.randn(n,3); d[:,1]=d[:,1]*spread+up; d/=np.linalg.norm(d,axis=1,keepdims=True); a=r.randn(n,3); a-=d*(a*d).sum(1,keepdims=True); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(d,a); s=(size*(.7+.6*r.rand(n)))[:,None]; Q=np.stack([P_-a*s*.5,P_+a*s*.5,P_+a*s*.5+b*s,P_-a*s*.5+b*s],1).reshape(-1,3); N_=np.repeat(d*.55+unit3(P_-P_.mean(0))*.9,4,0); N_/=np.linalg.norm(N_,axis=1,keepdims=True); T_=np.tile([[0,0],[1,0],[1,1],[0,1]],(n,1)); k=np.arange(n)[:,None]*4; return Mesh(Q,N_,T_,np.vstack([k+[0,1,2],k+[0,2,3]]))
def unit3(a): return a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-6)
def branch(p,d,l,r,lev,rn,wood_,tips,bend=.28,split=(2,4),shrink=.72,open_=.62):
    n=7; q=[p]; dd=d
    for i in range(n): dd=unit(dd+rn.randn(3)*bend*.35+np.array([0,.05,0])); q.append(q[-1]+dd*l/n)
    q=np.array(q); wood_.append(tube(q,np.linspace(r,r*.62,n+1),7 if lev>1 else 5))
    if lev<=0: tips.append(q[-1]); tips.append(q[n//2]); return
    for _ in range(rn.randint(*split)): a=unit(np.cross(dd,rn.randn(3))); branch(q[-1],unit(dd+a*open_*(.7+.6*rn.rand())),l*shrink*(.8+.4*rn.rand()),r*.62,lev-1,rn,wood_,tips,bend,split,shrink,open_)
def tree(h=3.,kind='round',seed=1,leaf=.16,many=2600):
    """round, acacia, bare, pine -> wood, leaves (None for bare)"""
    r=R_(seed); W_,T_=[],[]
    if kind=='pine':
        W_.append(rodm(h*.02,h*.96,8)); P_=[]
        for i in range(many): y=r.rand()**.8; a=r.rand()*6.28; q=(1-y)*h*.27*(.35+.65*r.rand())*(1-.25*((y*11)%1)); P_.append((q*math.cos(a),h*(.10+.90*y)-q*.25,q*math.sin(a)))
        return merge(*W_),leaves(np.array(P_),leaf,seed,.1,.3)
    lev=4 if kind=='bare' else 3; branch(V(0,0,0),V(.03,1,0),h*(.42 if kind!='acacia' else .50),h*.035,lev,r,W_,T_,open_=.62 if kind!='acacia' else .85,shrink=.72 if kind!='acacia' else .62); 
    if kind=='bare': return merge(*W_),None
    T_=np.array(T_); P_=T_[r.randint(len(T_),size=many)]+r.randn(many,3)*(h*.062 if kind=='round' else h*.050)
    if kind=='acacia': y=np.median(T_[:,1])+h*.10; P_[:,1]=y+(P_[:,1]-y)*.30; P_[:,[0,2]]*=1.35
    return merge(*W_),leaves(P_,leaf,seed)
def palm(h=4.,n=17,L=1.9,seed=1,lean=.5):
    """-> trunk, leaves (skin: Skin(img=frondpic(),cut=True,through=.5))"""
    r=R_(seed); u=np.linspace(0,1,24); p=np.c_[lean*u**2,h*u,.15*np.sin(u*3)]; tr=tube(p,.13-.05*u+.012*(np.arange(24)%2),10); F_=[]
    for i in range(n):
        a=i*2.39996+r.rand()*.3; e=1.05-1.35*(i/n)+r.randn()*.08; s=np.linspace(0,1,12); L_=L*(.85+.3*r.rand()); el=e-1.75*s**1.3; dr=np.cumsum(np.cos(el))*L_/12; dy=np.cumsum(np.sin(el))*L_/12; c,q=math.cos(a),math.sin(a); w=L_*.36; rows=[]
        for j in range(12): m=p[-1]+[c*dr[j],dy[j],q*dr[j]]; rows.append([m+np.array([-q,0,c])*w*v+np.array([0,-abs(v)*w*.5*(.3+s[j]),0]) for v in (-.5,-.25,0,.25,.5)])
        F_.append(grid(np.array(rows),np.stack(np.meshgrid(np.linspace(0,1,5),np.linspace(1,0,12)),-1)))
    return tr,merge(*F_)
_FR={}
def frondpic(col='#4E7A44',dark='#27482A'):
    if (col,dark) not in _FR:
        from .shop import frond_art; a=frond_art(520,30,2,.36,.036,0.); f=tex.fb(a.shape[0],a.shape[1],sc=9,oc=3,seed=2)[...,None]; C=bgr8(dark)*(1-f)+bgr8(col)*f; _FR[(col,dark)]=np.ascontiguousarray(np.dstack([np.clip(C,0,255).astype(np.uint8),a]))
    return _FR[(col,dark)]
def grass(n=6000,area=(6,4),h=.16,seed=1,at=(0,0,0),lean=.35,ground=None):
    """blades; ground(x,z) = height under them"""
    r=R_(seed); x,z=(r.rand(n)-.5)*area[0]+at[0],(r.rand(n)-.5)*area[1]+at[2]; y=np.zeros(n) if ground is None else ground(x,z); a=r.rand(n)*6.28; l=h*(.5+r.rand(n)); w=h*.045*(.7+.6*r.rand(n)); c,s=np.cos(a),np.sin(a); b=r.rand(n)*6.28; dx,dz=np.cos(b)*l*lean,np.sin(b)*l*lean; o=np.stack([x,y,z],1); e=np.stack([c*w,0*w,s*w],1); m=np.stack([dx*.35,l*.62,dz*.35],1); t=np.stack([dx,l*.98,dz],1); Q=np.stack([o-e,o+e,o+m+e*.7,o+m-e*.7,o+t],1).reshape(-1,3); N_=np.tile([[0,.8,.6]],(5*n,1)); T_=np.tile([[0,1],[1,1],[1,.4],[0,.4],[.5,0]],(n,1)); k=np.arange(n)[:,None]*5; return Mesh(Q,N_,T_,np.vstack([k+[0,1,2],k+[0,2,3],k+[3,2,4]]))
def land(fn,w=30.,d=24.,n=160,at=(0,0)):
    """hills: fn(x,z) -> height"""
    x,z=np.meshgrid(np.linspace(-w/2,w/2,n)+at[0],np.linspace(-d/2,d/2,n)+at[1]); return grid(np.stack([x,fn(x,z),z],-1),np.stack([x,z],-1),True)
def hills(seed=1,h=1.2,size=9.,flat=1.5,oc=5):
    """a function (x,z) -> height for land(): flat near the middle"""
    a=tex.fb(512,sc=3,oc=oc,seed=seed,gain=.46)
    def f(x,z): u,v=np.mod(np.asarray(x)/size/3+.13,1)*511,np.mod(np.asarray(z)/size/3+.37,1)*511; q=cv2.remap(a,np.atleast_2d(u).astype(np.float32),np.atleast_2d(v).astype(np.float32),cv2.INTER_CUBIC).reshape(np.shape(u)); d=np.hypot(x,z); return (q-.42)*h*2.2*np.clip((d-flat)/(flat*2+.01),0,1)
    return f
def rock(r=.4,seed=1,n=26,flat=.7): a=tex.fb(64,sc=3,oc=4,seed=seed); m=ballm(1.,n); p=m.P; u=((np.arctan2(p[:,0],p[:,2])/6.2832+.5)*63).astype(int); v=((p[:,1]*.5+.5)*63).astype(int); k=.62+.76*a[v,u]; p2=p*k[:,None]*r*[1,flat,1]; return remesh(Mesh(p2,m.N,m.T,m.I))
def remesh(m,smooth=True):
    a=np.cross(m.P[m.I[:,1]]-m.P[m.I[:,0]],m.P[m.I[:,2]]-m.P[m.I[:,0]]); N_=np.zeros_like(m.P); [np.add.at(N_,m.I[:,i],a) for i in range(3)]; key=np.round(m.P*1e4).astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); s=np.zeros((inv.max()+1,3)); np.add.at(s,inv,N_); N_=s[inv]; l=np.linalg.norm(N_,axis=1,keepdims=True); N_=N_/np.maximum(l,1e-12); sg=np.sign((N_*m.N).sum(1).mean()) or 1; return Mesh(m.P,N_*sg,m.T,m.I)
def cloudpic(seed=1,n=256,soft=1.): f=tex.fb(n,sc=4,oc=5,seed=seed); y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; d=np.clip(1-np.hypot(x,y*1.35),0,1); a=np.clip((d*1.5+f*1.1-1.05)*2.2,0,1); g=np.clip(.72+.5*(f-.45)-.25*y,0,1); return np.ascontiguousarray(np.dstack([np.clip(g[...,None]*255,0,255).astype(np.uint8).repeat(3,-1),(a*255*soft).astype(np.uint8)]))
# ---------------------------------------------------------------- people
WHO=('m0','w0','m1','w1','m2','w2','m3','w3','m4','k0','k1','k2')
def Speople(S,at,col='#20242C',depth=.05,h=1.7,skin=None,who=None):
    """figures cut out of a board. at=[(x,z) or (x,z,turn) …] -> list of groups"""
    o=[]
    for i,q in enumerate(at):
        n=who[i%len(who)] if who else WHO[i%len(WHO)]; p=silhouette(n); m,mx,my,w_,h_=pathmask(xform(p,100,100,0,0),2.); k=.01*h/1.72; o.append(S.board(m,2.,k,depth,skin or flat(col,.8),at=(q[0],h_*k/2-.03*0,q[1]),rot=(0,q[2] if len(q)>2 else 0.,0)))
    return o
def crowd(n=60,area=(12,8),h=1.7,seed=1,rows=None):
    """many people far away as one shape (cut-out cards) -> mesh, skin(col)"""
    r=R_(seed); N=len(WHO); T=[pathmask(xform(silhouette(q),100,100,0,0),1.6) for q in WHO]; hh=max(t[0].shape[0] for t in T); ww=max(t[0].shape[1] for t in T); A_=np.zeros((hh,ww*N),np.uint8)
    for i,t in enumerate(T): a=t[0]; x=i*ww+(ww-a.shape[1])//2; A_[hh-a.shape[0]:,x:x+a.shape[1]]=a
    Q=[]; k=h/1.72*.01/1.6; W_,H_=ww*k,hh*k
    for _ in range(n): i=r.randint(N); c=card(W_,H_); c.T[:,0]=(c.T[:,0]+i)/N; Q.append((c,((r.rand()-.5)*area[0],H_/2*(z:=.92+.16*r.rand())-.04,-r.rand()*area[1]),(0,(r.rand()-.5)*30,0),z))
    im=np.ascontiguousarray(np.dstack([np.full((hh,ww*N,3),255,np.uint8),A_])); return merge(*Q),(lambda col='#1B2028',**kk:Skin(col,img=im,cut=True,two=True,rough=.85,**kk))
def Speg(S,at=(0,0,0),h=.62,col='#3E6E8E',scarf=None,skin='#8A5A3A',rot=0.,cap=None):
    """a wooden peg doll (nobody's face): body, head, scarf or cap"""
    r=h*.22; G_=[S.add(lathe([(1e-4,0),(r*.98,0),(r,.02*h),(r*.98,h*.20),(r*.80,h*.46),(r*.50,h*.60),(r*.42,h*.65),(1e-4,h*.66)],36),paint(col,.38,.4),at,(0,rot,0)),S.add(ballm(r*.70,28),paint(skin,.36,.3),(at[0],at[1]+h*.80,at[2]),(0,rot,0))]
    if scarf: G_.append(S.add(lathe([(r*1.02,h*.47),(r*.86,h*.58),(r*.74,h*.66),(r*.80,h*.80),(r*.74,h*.90),(r*.45,h*.985),(1e-4,h*1.0)],36),paint(scarf,.5,.15).but(two=True),(at[0],at[1],at[2]-r*.10),(-9,rot,0)))
    if cap: G_.append(S.add(lathe([(r*.74,h*.86),(r*.72,h*.93),(r*.55,h*.985),(1e-4,h*1.0)],32),paint(cap,.5,.15).but(two=True),(at[0],at[1]+.005,at[2]),(0,rot,0)))
    return G_
# ---------------------------------------------------------------- light one can see
def sag(a,b,n=24,drop=.3): u=np.linspace(0,1,n)[:,None]; return V(*a)*(1-u)+V(*b)*u-np.array([[0,drop,0]])*(4*u*(1-u))
def Sbulbs(S,a,b,n=11,drop=.35,col='#FFC46A',k=2.6,r=.035,on=None,light=.0,cable='#16181C'):
    """a string of lamps from a to b; on(i,t) 0..1 switches them"""
    p=sag(a,b,64,drop); S.add(tube(p,.007,6),flat(cable)); q=sag(a,b,n+2,drop)[1:-1]; o=[]
    for i,c in enumerate(q): S.add(rodm(r*.55,r*1.0,10),flat('#22252A',.4),tuple(c-[0,r*.9,0])); g=glow(col,k); it=S.add(ballm(r,14),g,tuple(c-[0,r*1.8,0]),shadow=False); it.c0=g.col.copy(); o.append(it); light and S.lamp(c-[0,r*1.8,0],col,light,1.2)
    if on: S.ticks.append(lambda t:[setattr(it.skin,'col',it.c0*max(.03,on(i,t))) for i,it in enumerate(o)])
    return o
def Slampshade(S,at,r=.28,col='#20242A',light='#FFCB84',k=5.,ang=95.,cord=2.,beam=.0,reach=3.2,**q):
    """a hanging lamp with its cone of light -> the light (a dict: ['dim']=f(t) switches it)"""
    x,y,z=at; S.add(lathe([(r,0),(r*.93,r*.25),(r*.62,r*.62),(r*.22,r*.80),(r*.16,r*1.05),(1e-4,r*1.06)],40),paint(col,.3,.5).but(two=True),at); S.add(tube([(x,y+r,z),(x,y+r+cord,z)],.008,6),flat('#101114')); b=S.add(ballm(r*.26,16),glow(light,k*.9),(x,y+r*.18,z),shadow=False); l=S.spot((x,y+r*.42,z),(x,y-1,z),ang,light,k,.45,.06,reach,beam,**q); c=b.skin.col.copy(); S.ticks.append(lambda t:setattr(b.skin,'col',c*max(.02,l.get('dim',lambda t:1.)(t) if callable(l.get('dim')) else l.get('dim',1.)))); return l
def bars(nx=3,ny=4,w=.10,n=256,soft=2.2):
    """the picture of a window for a lamp: S.spot(...,img=bars())"""
    a=np.zeros((int(n*1.4),n,3),np.uint8); H_,W_=a.shape[:2]
    for i in range(nx):
        for j in range(ny): x0,x1=(i+w/2)/nx*W_,(i+1-w/2)/nx*W_; y0,y1=(j+w/2)/ny*H_,(j+1-w/2)/ny*H_; a[int(y0):int(y1),int(x0):int(x1)]=255
    return cv2.GaussianBlur(cv2.copyMakeBorder(a,10,10,10,10,cv2.BORDER_CONSTANT),(0,0),soft)
def slats_(n=14,open_=.55,N=256): y=np.arange(int(N*1.2))/ (N*1.2)*n; m=((y-np.floor(y))<open_).astype(np.uint8)*255; return cv2.GaussianBlur(np.repeat(np.repeat(m[:,None],N,1)[...,None],3,-1),(0,0),1.6)
def leafshade(N=400,seed=1,n=5,soft=3.):
    """palm leaves in front of a lamp, as its picture"""
    from .shop import frond_art; r=R_(seed); o=np.full((N,N),255,np.float32)
    for i in range(n): a=frond_art(int(N*.8),26,i+seed,.36,.036); h,w=a.shape; M=cv2.getRotationMatrix2D((w/2,h),r.rand()*360,.8+.5*r.rand()); M[:,2]+=[r.rand()*N-w/2,r.rand()*N-h]; o*=1-cv2.warpAffine(a,M,(N,N)).astype(np.float32)/255*.9
    return np.ascontiguousarray(np.repeat(cv2.GaussianBlur(o,(0,0),soft)[...,None],3,-1).clip(0,255).astype(np.uint8))
# ---------------------------------------------------------------- things
def Sframe(S,img,w=.8,h=1.,at=(0,1.5,0),rot=(0,0,0),b=.06,col=None,mat_=.06,emit=0.,glassy=True):
    """a picture in a frame. img: a picture (bgr) or 'him' -> group"""
    sk=col or wood('#5A3A22',size=.7); q=merge((box(w+2*b,b,.05,.012),(0,h/2,0)),(box(w+2*b,b,.05,.012),(0,-h/2-b,0)),(box(b,h,.05,.012),(-w/2-b/2,-h/2,0)),(box(b,h,.05,.012),(w/2+b/2,-h/2,0))); G_=[S.add(q,sk,at,rot)]; G_.append(S.add(card(w,h).moved((0,0,-.012)),flat('#F2ECDF',.9),at,rot))
    if isinstance(img,str): i=S.screen(h-2*mat_ if (h-2*mat_)*S.W/S.H<=w-2*mat_ else (w-2*mat_)*S.H/S.W,emit=emit,at=at,rot=rot,coat=.3 if glassy else 0.,rough=.4); i.mesh=i.mesh.moved((0,0,-.008)); G_.append(i)
    elif img is not None: G_.append(S.add(card(w-2*mat_,h-2*mat_).moved((0,0,-.008)),Skin(img=np.ascontiguousarray(img),rough=.5,coat=.3 if glassy else 0.,emit=emit),at,rot))
    return Group(G_).set(at,rot)
def bulge(w,h,k=.05,n=14): u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(1,-1,n)); return grid(np.stack([u*w/2,v*h/2,k*(1-u*u)*(1-v*v)**.8+k*.0],-1))
def Stv(S,at=(0,0,0),w=.62,rot=0.,col='#C96F3B',tall=False,him=True,emit=1.25,legs=True):
    """an old television; tall = for an upright film"""
    a=S.H/S.W if him else .78; h=w*a; b=.075; x,y,z=at; e=.24 if legs else 0.; G_=[S.add(box(w+2*b+.0,h+2*b,.42,.05).moved((0,e,-.22)),paint(col,.34,.5),at,(0,rot,0)),S.add(box(w+.05,h+.05,.05,.03).moved((0,e+b-.025,-.03)),flat('#0B0C0E',.35,coat=.5),at,(0,rot,0))]; s=S.screen(h,at=(x,y,z),rot=(0,rot,0),emit=emit,him=him,mesh=bulge(w,h,.035).moved((0,e+b+h/2,.012)),coat=.55,rough=.2); s.mesh.P[:]=s.mesh.P; G_.append(s)
    if legs: G_.append(S.add(merge(*[(rodm(.014,.27,10),(sx*(w/2-.02),0,-.12-.2*(j)),(6 if j==0 else -6,0,-sx*8)) for sx in (-1,1) for j in (0,1)]),wood('#6B4528'),at,(0,rot,0)))
    G_.append(S.add(merge((tube([(-.02,0,0),(-.26,.42,-.02)],.004,6),(0,0,0)),(tube([(.02,0,0),(.28,.38,-.02)],.004,6),(0,0,0)),(ballm(.03,12),(0,.0,0))).moved((0,e+h+2*b,-.2)),steel(),at,(0,rot,0))); s.ctr=(0,e+b+h/2,.03); return s
def books(w=1.2,h=.26,d=.19,seed=1,lean=.12):
    """a row of books -> list of (mesh, colour)"""
    r=R_(seed); x=-w/2; o=[]; C_=('#7A2E2A','#27465E','#B98A3E','#3F5A3E','#6B4A66','#D9CBB0','#1F2A33','#A5532F','#4F6F7A')
    while x<w/2-.05:
        t=.018+.034*r.rand(); hh=h*(.74+.26*r.rand()); a=(r.rand()<lean)*-(6+8*r.rand()); o.append((box(t,hh,d*(.8+.2*r.rand()),.003),(x+t/2+(math.sin(math.radians(-a))*hh*.5 if a else 0),0,0),(0,0,a),C_[r.randint(len(C_))])); x+=t+.0015+(math.sin(math.radians(-a))*hh if a else 0)
    return o
def Sshelf(S,at=(0,0,0),w=1.3,h=2.2,n=6,d=.26,skin=None,seed=1,fill=.8,rot=0.,back=True):
    """a bookcase full of books; .floors = heights of the boards"""
    sk=skin or wood('#6B4528','#2A170C',1.1); t=.028; q=[(box(t,h,d),(-w/2-t/2,0,0)),(box(t,h,d),(w/2+t/2,0,0))]+[(box(w,t,d),(0,i*(h-t)/n,0)) for i in range(n+1)]; back and q.append((box(w,h,.012),(0,0,-d/2))); S.add(merge(*q),sk,at,(0,rot,0)); by={}; r=R_(seed)
    for i in range(n):
        if r.rand()<fill:
            for m,p,a,c in books(w*(.62+.34*r.rand()),h/n*.80,d*.72,seed*31+i): by.setdefault(c,[]).append((m,(p[0]-w*.02,p[1]+i*(h-t)/n+t,0),a))
    for c,v in by.items(): S.add(merge(*v),Skin(c,rough=.62,coat=.06),at,(0,rot,0))
    return [i*(h-t)/n+t for i in range(n)]
def gearpath(teeth=16,r=50.,deep=.13,hole=.18,spokes=5):
    """a cog as a path (units)"""
    p=skia.Path(); n=teeth*8; ro,ri=r,r*(1-deep); pts=[]
    for i in range(teeth):
        for u,q in ((-.27,ri),(-.16,ro),(.16,ro),(.27,ri)): a=(i+u)/teeth*2*math.pi; pts.append((q*math.cos(a),q*math.sin(a)))
    p=poly(pts,True); h=skia.Path(); h.addCircle(0,0,r*hole)
    if spokes:
        for i in range(spokes):
            a0=(i+.14)/spokes*2*math.pi; a1=(i+.86)/spokes*2*math.pi; ra,rb=r*(hole+.16),r*(1-deep)*.82; q=[(rb*math.cos(v),rb*math.sin(v)) for v in np.linspace(a0,a1,14)]+[(ra*math.cos(v),ra*math.sin(v)) for v in np.linspace(a1,a0,10)]; h.addPath(poly(q,True))
    return skia.Op(p,h,skia.PathOp.kDifference_PathOp)
def Sgear(S,at=(0,1,0),r=.5,teeth=16,depth=.09,skin=None,speed=20.,spokes=5,phase=0.,rot=(0,0,0),run=None):
    """a turning cog (speed = degrees a second, minus = the other way; run(t) = seconds it has run). Two cogs fit when r/teeth is the same"""
    g=S.cut(gearpath(teeth,50.,min(.22,2.6/teeth*.9),.16,spokes),depth,r/50.,skin or gold(),bevel=1.6,top=1.2,q=6.,at=at,tx=lathed(seed=1+teeth%5) if skin is None or getattr(skin,'brushed',False) else None); axle=S.add(rodm(r*.12,depth*1.9,20,.01).moved((0,0,0),(90,0,0)),steel(),(at[0],at[1],at[2]-depth*.45),rot); g.move=lambda t:(at,(rot[0],rot[1],phase+speed*(run(t) if run else t)),1.); S.ticks.append(g.tick); return g
def hull(L=3.2,w=.9,h=.55,sheer=.45,n=(9,36)):
    """the body of a dhow, bow to +x"""
    u=np.linspace(0,1,n[1]); v=np.linspace(-1,1,2*n[0]+1); hw=w/2*np.sin(np.pi*np.clip(u*.92+.05,0,1))**.62*np.where(u>.75,np.clip((1-u)/.25,0,1)**.55,1); top=h*(1+.15*np.cos(u*6.28)*0)+sheer*((u-.42).clip(0)/.58)**2*1.3+.16*((.30-u).clip(0)/.30)**2; kee=.10*h*(u*0)+h*.9*((u-.70).clip(0)/.30)**2.2; X=(u-.5)*L+.30*((u-.8).clip(0)/.2)**2; P_=[]
    for q in v: s=abs(q); y=kee+(top-kee)*s**1.7; z=np.sign(q)*hw*np.sin(np.pi/2*min(1,s))**.8; P_.append(np.stack([X+.10*s*((u-.8).clip(0)/.2),y,z],-1))
    return grid(np.array(P_),np.stack(np.meshgrid(u*L,v*h),-1)[...,::-1]),X,top,hw
def Sdhow(S,at=(0,0,0),rot=0.,sc=1.,sail='#F1E7D2',him=False,wood_=None,lamp=True,move=None,emit=.0):
    """a dhow with its slanting sail; him=True: his picture is on the sail"""
    m,X,top,hw=hull(); sk=(wood_ or wood('#7A4B2A','#2E190D',1.1)).but(two=True); a=lambda q,s,**k:G_.append(S.add(q,s,at,(0,rot,0),sc,**k)); G_=[]; a(m,sk); rim=[tube(np.stack([X,top+.01,sg*hw],-1),.028,8) for sg in (-1,1)]; deck=grid(np.stack([np.stack([X,top*.80,sg*hw*.93],-1) for sg in (-1,1)])); a(merge(*rim),wood('#C98E52','#7A4B2A',.8)); a(deck,boards('#8A5F3C',size=.9).but(two=True)); a(tube([(.10,.3,0),(.22,2.9,0)],.035,10),wood('#8A5F3C')); y0,y1=V(-1.35,3.35,.05),V(1.55,1.15,.05); a(tube([y0,(y0+y1)/2+[0,.05,0],y1],np.array([.012,.03,.016]),8),wood('#8A5F3C'))
    u,v=np.meshgrid(np.linspace(0,1,24),np.linspace(0,1,20)); foot=V(-1.25,.95,.0); A_=y0+(y1-y0)*u[...,None]; B_=foot+(y1-foot)*u[...,None]; P_=A_*(1-v[...,None])+B_*v[...,None]; P_[...,2]+=.30*np.sin(np.pi*u)*np.sin(np.pi*np.clip(v,0,1)*.9)
    if him: s=S.screen(1.6,at=at,rot=(0,rot,0),emit=emit,mesh=None); G_.append(s); s.sc=sc
    a(grid(P_),linen(sail,size=.4,through=.55)); a(merge(tube([y0,(-1.5,.75,0)],.006,5),tube([(.22,2.9,0),(1.75,1.0,0)],.006,5),tube([(.22,2.9,0),(-1.5,.7,0)],.006,5)),flat('#3A2A1C'))
    if lamp: a(ballm(.05,12).moved((-1.45,1.15,0)),glow('#FFC66E',5.),shadow=False)
    g=Group(G_).set(at,(0,rot,0),sc); g.move=move; move and S.ticks.append(g.tick); return g
def Stable(S,at=(0,0,0),w=1.6,d=.8,h=.75,skin=None,rot=0.): sk=skin or wood('#7A5233'); return S.add(merge((box(w,.045,d,.012),(0,h-.045,0)),*[(box(.06,h-.045,.06,.008),(sx*(w/2-.07),0,sz*(d/2-.07))) for sx in (-1,1) for sz in (-1,1)],(box(w-.2,.09,.025),(0,h-.14,d/2-.07)),(box(w-.2,.09,.025),(0,h-.14,-d/2+.07))),sk,at,(0,rot,0))
def Schair(S,at=(0,0,0),rot=0.,skin=None): sk=skin or wood('#7A5233'); return S.add(merge((box(.42,.035,.42,.01),(0,.45,0)),*[(box(.035,.45,.035,.005),(sx*.18,0,sz*.18)) for sx in (-1,1) for sz in (-1,1)],*[(box(.035,.48,.03,.005),(sx*.18,.485,-.18),(-6,0,0)) for sx in (-1,1)],*[(box(.34,.05,.02,.005),(0,y,-.19-(y-.48)*.10)) for y in (.62,.76,.90)]),sk,at,(0,rot,0))
def crate(w=.6,h=.45,d=.45): t=.025; return merge((box(w-.04,h-.04,d-.04),(0,.02,0)),*[(box(w,h/4-.012,t,.004),(0,i*h/4,sz*(d/2-t/2))) for i in range(4) for sz in (-1,1)],*[(box(t,h/4-.012,d,.004),(sx*(w/2-t/2),i*h/4,0)) for i in range(4) for sx in (-1,1)],*[(box(.05,h,.03,.004),(sx*(w/2-.03),0,sz*(d/2+.004))) for sx in (-1,1) for sz in (-1,1)])
def barrel(h=.8,r=.27): return merge(lathe([(1e-4,0),(r*.82,0),(r*.86,.03),(r*.97,h*.3),(r,h*.5),(r*.97,h*.7),(r*.86,h-.03),(r*.82,h),(r*.78,h-.03),(1e-4,h-.03)],36)),merge(*[(lathe([(q,-.02),(q+.008,-.02),(q+.008,.02),(q,.02)],36),(0,y,0)) for y,q in ((h*.12,r*.90),(h*.33,r*.985),(h*.67,r*.985),(h*.88,r*.90))])
def lantern(): return lathe([(1e-4,0),(.10,0),(.11,.02),(.08,.05),(.065,.06),(.065,.065)],24),lathe([(.062,.06),(.075,.12),(.070,.20),(.05,.25)],24),lathe([(.055,.245),(.085,.26),(.03,.33),(.012,.345),(.012,.37),(1e-4,.37)],24)
def Slantern(S,at,col='#FFB45A',k=3.,reach=1.6): a,b,c=lantern(); sk=gold('#B98A3E'); S.add(a,sk,at); S.add(c,sk,at); S.add(b,glass('#FFE2B0',.18),at); f=S.add(ballm(.026,12).moved(sc=(1,1.7,1)),glow(col,7.),(at[0],at[1]+.135,at[2]),shadow=False); l=S.lamp((at[0],at[1]+.15,at[2]),col,k,reach); c0=l['col'].copy(); S.ticks.append(lambda t:l.__setitem__('col',c0*(1+.10*math.sin(t*9.1+at[0]*9)+.07*math.sin(t*14.7+at[2]*5)))); return l
def balloon(r=.6): return lathe([(r*.16,0),(r*.30,r*.28),(r*.72,r*.80),(r*.97,r*1.30),(r*.98,r*1.62),(r*.80,r*2.05),(r*.42,r*2.32),(1e-4,r*2.40)],48),merge((box(r*.30,r*.24,r*.30,.02),(0,-r*.62,0)),*[(tube([(sx*r*.13,-r*.38,sz*r*.13),(sx*r*.16,r*.04,sz*r*.16)],.006,5),(0,0,0)) for sx in (-1,1) for sz in (-1,1)])
def stripes(cols,n=24,size=512): a=np.zeros((8,size,3),np.uint8); [a.__setitem__((slice(None),slice(i*size//n,(i+1)*size//n)),bgr8(cols[i%len(cols)])) for i in range(n)]; return np.ascontiguousarray(a)
def pennants(a,b,n=16,drop=.35,h=.20): p=sag(a,b,n+1,drop); o=[]; 
def Sflags(S,a,b,n=16,drop=.35,h=.18,cols=('#D9573F','#F1C24B','#3E7C8C','#F3EAD8'),t=None):
    p=sag(a,b,n+1,drop); S.add(tube(sag(a,b,40,drop),.004,5),flat('#EDE6D8')); by={}
    for i in range(n): q,z=p[i],p[i+1]; m=(q+z)/2-[0,h,0]; m[2]+=.03*math.sin(i*2.1); by.setdefault(cols[i%len(cols)],[]).append(Mesh([q,z,m],[[0,.1,1]]*3,[[0,0],[1,0],[.5,1]],[[0,1,2]]))
    return [S.add(merge(*v),linen(c,through=.6)) for c,v in by.items()]
def Smast(S,at=(0,0,0),h=3.4,arm=.55,col='#1C2026',light='#FFD08A',k=4.,beam=.02,side=1,reach=4.): x,y,z=at; S.add(merge(lathe([(1e-4,0),(.10,0),(.10,.12),(.05,.20),(.036,.5),(.030,h),(1e-4,h)],16),tube([(0,h*.97,0),(side*arm*.5,h*1.05,0),(side*arm,h*1.0,0)],.018,8),(lathe([(.13,0),(.10,.07),(.03,.12),(1e-4,.12)],20),(side*arm,h*.95,0))),paint(col,.4,.3),at); S.add(ballm(.05,12),glow(light,k*1.6),(x+side*arm,y+h*.945,z),shadow=False); return S.spot((x+side*arm,y+h*.94,z),(x+side*arm,y,z),88,light,k,.6,.05,reach,beam)
# ---------------------------------------------------------------- lines of light (S.draw), points (S.dust)
def ring(r=1.,n=120,at=(0,0,0),tilt=0.,part=1.): a=np.linspace(0,2*np.pi*part,n); p=np.c_[r*np.cos(a),0*a,r*np.sin(a)]; c,s=math.cos(math.radians(tilt)),math.sin(math.radians(tilt)); return np.c_[p[:,0],p[:,1]*c-p[:,2]*s,p[:,1]*s+p[:,2]*c]+np.asarray(at)
def outline(txt,font='bricolage-grotesque-800',h=.5,at=(0,0,0),step=2.2):
    """the outline of a word as lines: neon"""
    m=pathmask(tpath(txt,font,100,0,0,'c'),4.)[0]; cs,_=cv2.findContours((m>127).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); H_,W_=m.shape; k=h/72./4; return [np.c_[(np.r_[c[:,0,0],c[:1,0,0]]-W_/2)*k,-(np.r_[c[:,0,1],c[:1,0,1]]-H_/2)*k,np.zeros(len(c)+1)][::2]+np.asarray(at) for c in cs if len(c)>12]
def script(txt,h=.4,at=(0,0,0),font='EMSAllure'):
    """a word as one written line (neon tube): list of points, in writing order"""
    S_,W_=hand(txt,100,font); k=h/70.; return [np.c_[(q[:,0]-W_/2)*k,-q[:,1]*k,0*q[:,0]]+np.asarray(at) for q in S_]
def upto(L,k,head=False):
    """a list of lines drawn up to the share k (0..1)"""
    if k<=0: return None
    l=[float(np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1).sum()) for q in L]; T=sum(l)*min(1,k); o=[]
    for q,a in zip(L,l):
        if T<=0: break
        if T>=a: o.append(q)
        else: d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1))]; n=int(np.searchsorted(d,T)); n=max(1,n); f=(T-d[n-1])/max(1e-9,d[min(n,len(d)-1)]-d[n-1]); e=q[n-1]*(1-f)+q[min(n,len(q)-1)]*f; o.append(np.vstack([q[:n],e]))
        T-=a
    return o or None
def ridges(fn,w=8.,z0=0.,z1=-9.,n=46,m=170):
    """a landscape of lines: fn(x,z) -> height -> list of lines from far to near"""
    x=np.linspace(-w/2,w/2,m); return [np.c_[x,fn(x,z),np.full(m,z)] for z in np.linspace(z1,z0,n)]
def snow(n=500,box_=(8,5,8),speed=(.1,-.5,0.),seed=1,at=(0,2.5,0),swirl=.12):
    """falling or rising points: f(t)"""
    r=R_(seed); p=r.rand(n,3); q=r.rand(n,2)*6.28; b=np.array(box_); v=np.array(speed)/b; k=.4+.6*r.rand(n)
    def f(t): a=np.mod(p+v*t*k[:,None],1.)-.5; o=a*b+np.asarray(at); o[:,0]+=swirl*np.sin(t*.9+q[:,0]); o[:,2]+=swirl*np.sin(t*.7+q[:,1]); return np.c_[o,k*np.clip((.5-np.abs(a[:,1]))*8,0,1)]
    return f
