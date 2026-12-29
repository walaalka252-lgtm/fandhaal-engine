"""Things with moving parts for a World. Every S…(S,at,rot,…) puts itself into the space and gives back a Nest (.move=f(t), .sc, .on, .put(mesh,skin,at,rot,sc,move) for more parts).
Where it says open, grow, level, time …: a number or f(t), usually lambda t: P(t,w('word')-.1,1.2,SOFT) (0 -> 1 on the word)."""
from .sets import *
from . import more as _more
fn=lambda v:v if callable(v) else (lambda t:v)
def _mul(A,B): return np.c_[A[:,:3]@B[:,:3],A[:,:3]@B[:,3]+A[:,3]]
def ride(n,M,at,rot=0.,sc=1.):
    """n stands on M and goes and turns with it; its own place, size and movement (a cup that turns, a phone whose middle is its foot) stay"""
    rot=rot if isinstance(rot,(tuple,list)) else (0,rot,0)
    def f(t=None):
        Q=M.base(t); q=(n.at,n.rot,n.sc) if n.move is None else n.move(n.t if t is None else t)
        return None if Q is None or q is None else _mul(_mul(Q,place_(at,rot,sc)),place_(*q))
    n.base=f
class Nest:
    """parts that belong together: put(mesh,skin,at,rot,sc,move=f(t)->(at,rot,sc) or None); the whole moves with .move=f(t)->(at,rot,sc) or None"""
    def __init__(s,S,at=(0,0,0),rot=0.,sc=1.,move=None): s.S=S; s.at=at; s.rot=rot if isinstance(rot,(tuple,list)) else (0,rot,0); s.sc=sc; s.move=move; s.L=[]; s.lamps=[]; s.on=True; S.ticks.append(s.tick); s.t=0.
    def base(s,t=None):
        q=(s.at,s.rot,s.sc) if s.move is None else s.move(s.t if t is None else t)
        if q is None: return None
        M=place_(*q); o=s.S.ox
        if o: M=np.array(M); M[0,3]+=o
        return M
    def put(s,mesh,skin,at=(0,0,0),rot=(0,0,0),sc=1.,move=None,**k): i=s.S.add(mesh,skin,**k); i.lo=(at,rot,sc); i.mv=move; s.L.append(i); s._one(i,s.base(0.),0.); return i
    def _one(s,i,B,t):
        q=i.lo if i.mv is None else i.mv(t); i.on=bool(s.on and B is not None and q is not None)
        if i.on: i.M=_mul(B,place_(*q))
    def nest(s,at=(0,0,0),rot=(0,0,0),sc=1.,move=None):
        """a part that carries parts (a lid with a lock on it)"""
        n=Nest.__new__(Nest); n.S=s.S; n.at,n.rot,n.sc=at,rot if isinstance(rot,(tuple,list)) else (0,rot,0),sc; n.move=None; n.L=[]; n.lamps=[]; n.on=True; n.t=0.; n.up=s; n.mv=move
        def base(t=None):
            B=s.base(t); q=(n.at,n.rot,n.sc) if n.mv is None else n.mv(n.t if t is None else t); return None if B is None or q is None else _mul(B,place_(*q))
        n.base=base; s.S.ticks.append(n.tick); return n
    def lamp(s,at,col='#FFD9A0',k=1.,reach=1.5):
        """k may be f(t)"""
        l=s.S.lamp((0,0,0),col,1.,reach); s.lamps.append((l,np.asarray(at,float),fn(k),l['col'].copy())); return l
    def where(s,p,t=None): B=s.base(t); return None if B is None else B[:,:3]@np.asarray(p,float)+B[:,3]
    def tick(s,t):
        s.t=t; B=s.base(t); [s._one(i,B,t) for i in s.L]
        for l,p,k,c in s.lamps: l['at']=B[:,:3]@p+B[:,3] if B is not None else np.array([0,-99.,0]); l['col']=c*(max(0.,k(t)) if s.on and B is not None else 0.)
def printed(w,h,draw,q=2.,bg=None):
    """a picture drawn with skia: draw(cv) in units (w x h) -> b,g,r,a"""
    a=np.zeros((int(h*q),int(w*q),4),np.uint8); 
    if bg: a[:]=(*[int(v) for v in bgr8(bg)],255)
    sf,cv=on(a); cv.scale(q,q); draw(cv); sf.flushAndSubmit(); return a
def puff(path,k=.01,deep=.12,q=None,n=110,flat_=.55):
    """any shape blown up like a cushion (a heart, a star, a drop, a cloud, a letter): path (y down), k metres a unit, deep = thickness. Its edge is the edge of the path itself, not of a raster"""
    from scipy.spatial import cKDTree
    b=path.getBounds(); q=q or n/max(b.width(),b.height()); m,cx,cy,w,h=pathmask(path,q*3,3/q); M_,N_=m.shape; mm,nn=int(M_/3)+1,int(N_/3)+1; d=cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5)/(q*3); R=max(1e-3,float(d.max()))*flat_; small=lambda a:cv2.resize(a.astype(np.float32),(nn,mm),interpolation=cv2.INTER_AREA); u=np.clip(small(d)/R,0,1); A=small(m/255.); z=np.sqrt(np.clip(1-(1-u)**2,0,1))
    ds=cv2.GaussianBlur(small(d),(0,0),1.3); gy,gx=np.gradient(ds); L_=np.maximum(np.hypot(gx,gy),1e-6); gx,gy=gx/L_,gy/L_; x,y=np.meshgrid(np.linspace(-w/2,w/2,nn),np.linspace(-h/2,h/2,mm))
    C=[]; it=skia.PathMeasure(path,False)
    while True:
        l=it.getLength()
        if l>0: C+=[(o.x()-cx,o.y()-cy) for o in (it.getPosTan(t_)[0] for t_ in np.linspace(0,l,max(24,int(l*q*4))))]
        if not it.nextContour(): break
    C=np.array(C,np.float32); inside=A>=.5; near=cv2.dilate(inside.astype(np.uint8),np.ones((3,3),np.uint8))>0; rim=near&~inside; _,i_=cKDTree(C).query(np.c_[x[rim],y[rim]]); x=x.astype(np.float32); y=y.astype(np.float32); x[rim],y[rim]=C[i_].T; u=np.where(rim,0,u); z=np.where(rim,0,z); z=np.where(inside,np.maximum(z,.10),z)
    P_=np.stack([x*k,-y*k,z*deep/2],-1); uv=np.stack([P_[...,0]-P_[...,0].min(),P_[...,1].max()-P_[...,1]],-1); a=grid(P_,uv); Q=P_.copy(); Q[...,2]*=-1; c=grid(Q,uv,True); c.I=np.ascontiguousarray(c.I[:,[0,2,1]])
    e=(1-u)/max(R*k,1e-6); f=np.maximum(z,.02)/(deep/2); N_=np.stack([-gx*e,gy*e,f],-1); N_/=np.maximum(np.linalg.norm(N_,axis=-1,keepdims=True),1e-9); a.N=np.ascontiguousarray(N_.reshape(-1,3),np.float32); N_=N_*[1,1,-1]; c.N=np.ascontiguousarray(N_.reshape(-1,3),np.float32); ok=near.ravel(); ins=inside.ravel()
    for g in (a,c): g.I=np.ascontiguousarray(g.I[ok[g.I].all(1)&ins[g.I].any(1)])
    return merge(a,c)
def heart(s=100.): p=skia.Path(); p.moveTo(0,.36*s); p.cubicTo(-.62*s,-.06*s,-.50*s,-.52*s,-.22*s,-.50*s); p.cubicTo(-.08*s,-.49*s,0,-.38*s,0,-.28*s); p.cubicTo(0,-.38*s,.08*s,-.49*s,.22*s,-.50*s); p.cubicTo(.50*s,-.52*s,.62*s,-.06*s,0,.36*s); p.close(); return p
def star_(s=100.,n=5,k=.45): return poly([(s*(1 if i%2==0 else k)*math.sin(i*math.pi/n),-s*(1 if i%2==0 else k)*math.cos(i*math.pi/n)) for i in range(2*n)],True)
def arrow_(s=100.,w=.34): return poly([(-s,-w*s*.5),(0,-w*s*.5),(0,-w*s*1.15),(s*.72,0),(0,w*s*1.15),(0,w*s*.5),(-s,w*s*.5)],True)
# ---------------------------------------------------------------- doors, boxes, locks
def Sdoor(S,at=(0,0,0),rot=0.,w=.95,h=2.1,skin=None,open=0.,frame=None,light=None,k=3.,side=1,panels=(2,3),deg=108):
    """a door in its frame; open 0..1; light = colour of what is behind it (falls through as it opens). side 1: hinge on the left"""
    n=Nest(S,at,rot); sk=skin or paint('#2E5E6E',.42,.25); fr=frame or wood('#8A5B38'); o=fn(open); n.put(merge(*[(box(.11,h+.11,.16,.012),(sx*(w/2+.055),0,0)) for sx in (-1,1)],(box(w+.26,.13,.18,.014),(0,h,0)),(box(w,.02,.16,.004),(0,0,0))),fr); a,b=panels; pw,ph=(w-.10)/a,(h-.12)/b; q=[(box(w-.012,h-.012,.045,.006),(w/2,.006,0))]
    for i in range(a):
        for j in range(b):
            x,y=.05+pw*(i+.5),.06+ph*j
            for z in (.024,-.024): q+=[(box(pw-.07,.022,.014,.004),(x,y+.035,z)),(box(pw-.07,.022,.014,.004),(x,y+ph-.057,z)),(box(.022,ph-.07,.014,.004),(x-pw/2+.046,y+.035,z)),(box(.022,ph-.07,.014,.004),(x+pw/2-.046,y+.035,z)),(box(pw-.16,ph-.16,.016,.007),(x,y+.08,z))]
    mv=lambda t:((-side*w/2,0,.02),(0,-deg*o(t) if side>0 else 180+deg*o(t),0),1.); L=n.nest(move=mv); L.put(merge(*q),sk); g=gold('#C9A048'); [L.put(merge((lathe([(1e-4,0),(.028,0),(.028,.006),(.010,.010),(.010,.035),(.024,.042),(.030,.056),(.024,.070),(1e-4,.074)],24).moved(rot=(z*90,0,0)),(w-.075,h*.47,z*.022)),(box(.045,.16,.006,.002),(w-.075,h*.47-.09,z*.026))),g) for z in (1,-1)]; [n.put(rodm(.012,.10,10),g,(-side*w/2,y,.03)) for y in (.25,h/2,h-.3)]
    if light: n.put(card(w,h),glow(light,1.15),(0,h/2,-.30),shadow=False); B=n.base(0.); p,q_=B[:,:3]@V(0,h*.62,-2.2)+B[:,3],B[:,:3]@V(0,-.1,1.6)+B[:,3]; l=S.spot(p,q_,46,light,k,.25,.05,7.,.0012); c=l['col'].copy(); S.ticks.append(lambda t:l.__setitem__('col',c*(.02+.98*clamp(o(t)*1.4))))
    n.leaf=L; return n
def Swindow(S,at=(0,1.,0),rot=0.,w=.9,h=1.2,open=1.,light='#BFE0FF',k=1.1,skin=None,frame=None,bars_=(2,3),img=None):
    """a window with wooden shutters that open (0..1); behind it light or a picture (img)"""
    n=Nest(S,at,rot); sk=skin or paint('#3F87A6',.5,.2); fr=frame or paint('#F4EEE0',.5,.2); o=fn(open); n.put(card(w,h),glow(light,k) if img is None else Skin(img=img,emit=k),(0,h/2,.006),shadow=False); a,b=bars_; n.put(merge(*[(box(.05,h+.1,.09,.008),(sx*(w/2+.025),-.05,0)) for sx in (-1,1)],(box(w+.1,.05,.09,.008),(0,h,0)),(box(w+.22,.05,.16,.012),(0,-.05,.03)),*[(box(.028,h,.035,.004),(-w/2+w*i/a,0,.024)) for i in range(1,a)],*[(box(w,.028,.035,.004),(0,h*i/b-.014,.024)) for i in range(1,b)]),fr); m=planksw(w/2-.005,h,4,seed=3)
    for sx in (-1,1): n.put(merge((m,(-sx*(w/4),0,0)),(box(w/2-.03,.06,.03,.004),(-sx*w/4,h*.18,.02)),(box(w/2-.03,.06,.03,.004),(-sx*w/4,h*.78,.02))),sk,move=lambda t,sx=sx:((sx*w/2,0,.06),(0,sx*(8+158*o(t)),0),1.))
    return n
def Schest(S,at=(0,0,0),rot=0.,w=.9,open=0.,skin=None,band=None,inside='#FFD27A',k=2.6,full=True):
    """a chest; open 0..1; inside = the light that comes out; full: gold in it"""
    n=Nest(S,at,rot); h,d=w*.46,w*.62; sk=skin or wood('#7A4B28','#3A2010',.8); bd=band or iron('#4A4640'); t=.03*w/.9; o=fn(open); n.put(merge((planksw(w,h,4,.006,t,False,2),(0,0,d/2-t/2)),(planksw(w,h,4,.006,t,False,5),(0,0,-d/2+t/2)),(planksw(d-2*t,h,4,.006,t,False,3),(-w/2+t/2,0,0),(0,90,0)),(planksw(d-2*t,h,4,.006,t,False,4),(w/2-t/2,0,0),(0,90,0)),(box(w-.01,.02,d-.01),(0,.01,0))),sk)
    B=[(box(.055*w,h+.012,d+.018,.006),(x*w,-.004,0)) for x in (-.36,.36)]; hol=[(box(.055*w,h+.014,.010,.003),(x*w,-.004,z*(d/2+.004))) for x in (-.36,.36) for z in (-1,1)]+[(box(w+.02,.05*w,.010,.003),(0,h-.055*w,z*(d/2+.005))) for z in (-1,1)]; n.put(merge(*hol),bd); r=d/2; A=np.linspace(0,np.pi,25)
    def shell(w_,r0,r1,caps=True): P_=np.array([[(x,r1*math.sin(a)*.82,-r1*math.cos(a)) for a in A] for x in (-w_/2,w_/2)]); Q_=np.array([[(x,r0*math.sin(a)*.82,-r0*math.cos(a)) for a in A] for x in (-w_/2,w_/2)]); L_=np.r_[0,np.cumsum(np.hypot(*np.diff(P_[0][:,1:],axis=0).T))]; uv=np.stack([np.stack([L_,L_*0+x],-1) for x in (0,w_)]); e=[grid(np.array([[(x,q*math.sin(a)*.82,-q*math.cos(a)) for a in A] for q in ((1e-3,r1) if x<0 else (r1,1e-3))]),np.array([[(q*math.cos(a),q*math.sin(a)) for a in A] for q in (1e-3,r1)])) for x in (-w_/2,w_/2)]; return merge(grid(P_,uv,True),grid(Q_,uv),*(e if caps else ()))
    L=n.nest(move=lambda t:((0,h,-d/2),(-104*o(t),0,0),1.)); L.put(shell(w,r-t,r),sk,(0,0,d/2)); [L.put(shell(.055*w,r+.001,r+.010,False),bd,(x*w,0,d/2)) for x in (-.36,.36)]; L.put(merge((box(.11*w,.13*w,.02,.006),(0,-.08*w,d+.004)),(rodm(.016*w,.02,14).moved(rot=(90,0,0)),(0,-.035*w,d+.018))),gold('#C9A048'))
    if full: r_=R_(4); y,x=np.mgrid[0:26,0:40]; u,v=x/39.*2-1,y/25.*2-1; H_=h*(.62+.24*(1-u*u)*(1-v*v))+.012*w*r_.rand(26,40); n.put(grid(np.stack([u*(w/2-t),H_,v*(d/2-t)],-1),None,True),gold()); c=coin3(.055*w); n.put(merge(*[(c,((r_.rand()-.5)*(w-.22*w),h*(.80+.10*r_.rand()),(r_.rand()-.5)*(d-.22*w)),(r_.rand()*50-25,r_.rand()*360,r_.rand()*50-25)) for _ in range(34)]),gold())
    if inside: n.lamp((0,h*1.10,.02),inside,lambda t:k*clamp(o(t)*1.5),1.5*w/.9)
    n.lid=L; return n
def coin3(r=.05,t=None): t=t or r*.16; return lathe([(1e-4,0),(r*.97,0),(r,t*.2),(r,t*.8),(r*.97,t),(r*.86,t),(r*.83,t*.86),(1e-4,t*.86)],40)
def Scoins(S,at=(0,0,0),n=12,r=.05,skin=None,t0=None,step=.07,seed=1,lean=.12):
    """a pile of coins; t0: they fall one after the other"""
    N_=Nest(S,at); rr_=R_(seed); m=coin3(r); t_=r*.16; sk=skin or gold()
    for i in range(n):
        x,z,a=(rr_.rand()-.5)*r*lean*2,(rr_.rand()-.5)*r*lean*2,rr_.rand()*360
        def mv(t,i=i,x=x,z=z,a=a):
            if t0 is None: return (x,i*t_,z),(0,a,0),1.
            u=(t-t0-i*step)/.34
            if u<0: return None
            e=min(1.,u*u); b=0. if u<1 else .022*math.exp(-(u-1)*5)*abs(math.sin((u-1)*7)); return (x,i*t_+(1-e)*1.1+b,z),((1-e)*60,a+(1-e)*120,0),1.
        N_.put(m,sk,move=mv)
    return N_
def Slock(S,at=(0,0,0),rot=0.,s=.3,open=0.,skin=None,bow=None):
    """a padlock (its foot at `at`), open 0..1"""
    n=Nest(S,at,rot); b=skin or gold('#D9A648'); o=fn(open); p=skia.Path(); p.addRRect(rr(-50,-42,100,84,16)); h=skia.Path(); h.addCircle(0,-6,9); h.addPath(poly([(-4,0),(4,0),(8,24),(-8,24)],True)); m,_,_,w_,h_=pathmask(p,4.); k=s/100.; fz=S.cut(p,s*.36,k,b,bevel=7,top=5); [setattr(i,'mv',None) or setattr(i,'lo',((0,s*.42,-s*.18),(0,0,0),1.)) or n.L.append(i) for i in fz.L]; n.put(card(s*.17,s*.36),Skin(img=printed(100,212,lambda cv:(cv.scale(5.6,5.6),cv.translate(9,20),cv.drawPath(h,fill('#070605')))),cut=True,rough=.9),(0,s*.40,s*.1865)); n.put(lathe([(.10*s,0),(.13*s,.01*s),(.13*s,.02*s),(.10*s,.026*s)],30).moved(rot=(90,0,0)),b,(0,s*.47,s*.18)); a=np.linspace(np.pi,0,22); U=[(-.30*s,-.30*s,0),(-.30*s,0,0)]+[(.30*s*math.cos(v),.12*s+.30*s*math.sin(v),0) for v in a]+[(.30*s,.02*s,0)]
    n.put(tube(U,.062*s,16),bow or steel(rough=.2),move=lambda t:((-.30*s*0,s*.80+.17*s*smooth(o(t)*2),0),(0,0,0),1.) if o(t)<.5 else ((-.30*s+.30*s*math.cos(math.radians(130*smooth(o(t)*2-1))),s*.97,-.30*s*math.sin(math.radians(130*smooth(o(t)*2-1)))),(0,130*smooth(o(t)*2-1),0),1.)); return n
def Skey(S,at=(0,1,0),rot=(0,0,0),s=.4,skin=None,move=None):
    """an old key; it lies along x, its bit to the right"""
    p=skia.Path(); [p.addCircle(-62+dx,dy,17) for dx,dy in ((-14,0),(0,-14),(0,14))]; p=skia.Simplify(p); q=skia.Path(); [q.addCircle(-62+dx,dy,8.5) for dx,dy in ((-14,0),(0,-14),(0,14))]; p=skia.Op(p,q,skia.PathOp.kDifference_PathOp); r=skia.Path(); r.addRect(skia.Rect.MakeXYWH(-50,-5,118,10)); r.addRect(skia.Rect.MakeXYWH(-44,-9,7,18)); r.addRect(skia.Rect.MakeXYWH(40,3,10,24)); r.addRect(skia.Rect.MakeXYWH(56,3,11,19)); r.addRect(skia.Rect.MakeXYWH(40,16,20,6)); return S.cut(skia.Op(p,skia.Simplify(r),skia.PathOp.kUnion_PathOp),s*.05,s/170.,skin or gold(),bevel=3.4,top=3.,at=at,rot=rot,move=move)
# ---------------------------------------------------------------- measure and time
def Sscales(S,at=(0,0,0),rot=0.,h=1.,tilt=0.,skin=None):
    """scales; tilt = degrees (plus: the right side goes down). .pan(side,t) = where the pan is (side -1, 1), to put things on it"""
    n=Nest(S,at,rot); g=skin or gold(); ti=fn(tilt); L=h*.46; top=h*.90; n.put(lathe([(1e-4,0),(h*.20,0),(h*.21,h*.02),(h*.17,h*.05),(h*.06,h*.08),(h*.030,h*.14),(h*.022,h*.5),(h*.034,h*.54),(h*.022,h*.58),(h*.018,h*.88),(h*.040,h*.92),(h*.012,h*.97),(1e-4,h)],48),g); n.put(merge(tube([(-L,h*.02,0),(-L*.5,h*.035,0),(0,0,0),(L*.5,h*.035,0),(L,h*.02,0)],[h*.012,h*.016,h*.022,h*.016,h*.012],12),*[(ballm(h*.018,14),(sx*L,h*.02,0)) for sx in (-1,1)]),g,move=lambda t:((0,top,0),(0,0,-ti(t)),1.)); m=lathe([(1e-4,-h*.05),(h*.10,-h*.040),(h*.17,-h*.012),(h*.185,0),(h*.178,.002),(h*.165,-h*.006),(h*.10,-h*.032),(1e-4,-h*.042)],44); c=h*.44
    def end(sx,t): a=math.radians(-ti(t)); x,y=sx*L,h*.02; return V(x*math.cos(a)-y*math.sin(a),top+x*math.sin(a)+y*math.cos(a),0)
    n.pan=lambda sx,t:n.where(end(sx,t)-V(0,c,0),t)
    for sx in (-1,1): n.put(m,g,move=lambda t,sx=sx:(tuple(end(sx,t)-V(0,c,0)),(0,0,0),1.)); n.put(merge(*[tube([(0,0,0),(h*.178*math.sin(a),-c,h*.178*math.cos(a))],h*.0035,5) for a in (0,2.09,4.19)]),g,move=lambda t,sx=sx:(tuple(end(sx,t)),(0,0,0),1.))
    return n
def _face(face,ink,roman):
    def d(cv):
        cv.translate(200,200); cv.drawCircle(0,0,199,fill(face)); [(cv.save(),cv.rotate(i*6),cv.drawLine(0,-186,0,-(172 if i%5 else 164),stroke(ink,2.2 if i%5 else 6,cap='butt')),cv.restore()) for i in range(60)]
        for i in range(12): a=(i+1)*math.pi/6; t='I II III IIII V VI VII VIII IX X XI XII'.split()[i] if roman else str(i+1); p=tpath(t,'playfair-display-700' if roman else 'urbanist-800',34 if roman else 42,0,14,'c'); cv.save(); cv.translate(137*math.sin(a),-137*math.cos(a)); cv.drawPath(p,fill(ink)); cv.restore()
    return printed(400,400,d,2.)
def Sclock(S,at=(0,1.5,0),rot=0.,r=.3,time=10.15,face='#F6F0E2',ink='#1B1A1C',rim=None,roman=False,legs=False):
    """a clock (middle at `at`); time = hours, a number or f(t): lambda t: 9+t*.4 runs fast"""
    n=Nest(S,at,rot); h_=fn(time); g=rim or gold(); n.put(lathe([(r*.98,0),(r*.98,r*.10),(r*1.02,r*.20),(r*1.10,r*.22),(r*1.17,r*.16),(r*1.18,0),(1e-4,-.004)],72).moved(rot=(90,0,0)),g); n.put(card(2*r,2*r),Skin(img=_face(face,ink,roman),cut=True,rough=.5,coat=.15),(0,0,r*.07)); ha=lambda L,w_:merge(box(w_,L,.006,.002).moved((0,-L*.16,0)),(rodm(w_*1.3,.010,16).moved(rot=(90,0,0)),(0,0,-.002))); hk=Skin(ink,rough=.3,coat=.4); n.put(ha(r*.66,r*.055),hk,move=lambda t:((0,0,r*.10),(0,0,-(h_(t)%12)*30),1.)); n.put(ha(r*.98,r*.036),hk,move=lambda t:((0,0,r*.125),(0,0,-(h_(t)%1)*360),1.)); n.put(ha(r*1.02,r*.012),Skin('#C2412E',rough=.4),move=lambda t:((0,0,r*.145),(0,0,-math.floor(t)*6-6*bez(.3,1.8,.5,1)(clamp((t%1)/.18))),1.))
    a=np.linspace(0,2*np.pi,49); v=np.linspace(1e-3,1,8); n.put(grid(np.stack([r*.99*v[:,None]*np.cos(a),r*.99*v[:,None]*np.sin(a),np.repeat((r*.21-r*.05*v**2)[:,None],49,1)],-1)),glass('#FFFFFF',.05),shadow=False)
    if legs: n.put(merge(*[(rodm(r*.05,r*.42,12),(sx*r*.62,-r*1.36,0),(0,0,-sx*22)) for sx in (-1,1)],*[(lathe([(1e-4,0),(r*.30,.0),(r*.26,r*.16),(r*.10,r*.24),(1e-4,r*.25)],26),(sx*r*.55,r*1.02,0),(0,0,-sx*30)) for sx in (-1,1)]),g)
    return n
def Shourglass(S,at=(0,0,0),rot=0.,h=.6,run=.3,sand='#E9C07A',skin=None):
    """an hourglass; run 0..1 = how much has fallen through"""
    n=Nest(S,at,rot); o=fn(run); sk=skin or wood('#6E4326'); R=h*.21; hh=h*.40; y0=h/2; prof=lambda y:R*(.055+.945*np.clip(np.sin(np.clip(np.abs(y)/hh,0,1)*np.pi*.56),0,1)**1.15); Y=np.linspace(-hh,hh,41); n.put(lathe([(float(prof(y)),float(y+y0)) for y in Y],44,180),glass('#EAF4F4',.13)); n.put(merge(*[(lathe([(1e-4,0),(R*1.28,0),(R*1.34,h*.012),(R*1.34,h*.040),(R*1.24,h*.056),(1e-4,h*.060)],40),(0,y,0)) for y in (h*.04,h*.90)],*[(lathe([(R*.07,0),(R*.13,h*.08),(R*.07,h*.16),(R*.10,h*.40),(R*.07,h*.64),(R*.13,h*.72),(R*.07,h*.80)],16),(R*1.12*math.sin(a),h*.10,R*1.12*math.cos(a))) for a in (.5,2.6,4.7)]),sk); s_=sandy(sand,ripples=False); a=np.linspace(0,hh,60); vol=np.cumsum(prof(a)**2); vol/=vol[-1]; full=.62
    top=n.put(ballm(.01),s_); low=n.put(ballm(.01),s_); st=n.put(rodm(R*.030,hh*.98,8),s_,(0,y0-hh*.98,0))
    def tick(t):
        k=clamp(o(t)); yt=float(np.interp((1-k)*full,vol,a)); ys=np.linspace(.002,max(.004,yt),14); top.mesh=lathe([(1e-4,.0)]+[(float(prof(y))*.95,float(y)) for y in ys]+[(float(prof(ys[-1]))*.45,float(ys[-1]-.10*R*(k>0)*(k<1))),(1e-4,float(ys[-1]-.34*R*(k>0)*(k<1)))],36,60).moved((0,y0,0)); yl=float(np.interp(1-k*full*.86,vol,a)); q=np.linspace(hh,max(yl,.02),12); heap=min(.42*R,(yl-.02)*.8)*min(1.,k*6); low.mesh=lathe([(1e-4,-hh)]+[(float(prof(y))*.95,float(-y)) for y in q]+[(float(prof(q[-1]))*.5,float(-q[-1]+heap*.42)),(1e-4,float(-q[-1]+heap))],36,60).moved((0,y0,0)); top.lo=((0,0,0),(0,0,0),1. if k<.995 else .001); low.lo=((0,0,0),(0,0,0),1. if k>.004 else .001); st.lo=((0,y0-hh*.98,0),(0,0,0),1. if .001<k<.995 else .001)
    S.ticks.insert(len(S.ticks)-1,tick); tick(0.); return n
def Sbars(S,vals,at=(0,0,0),w=.36,gap=.14,h=1.,t0=None,step=.18,skins=None,hot=None,rot=0.,d=None):
    """towers whose heights are numbers (h metres = the largest); t0: they rise one after the other; hot = the one that shines"""
    n=Nest(S,at,rot); m=max(vals); x0=-(len(vals)-1)*(w+gap)/2; sk=skins or [concrete('#B9B2A6',seed=i+1) for i in range(len(vals))]
    for i,v in enumerate(vals): H_=h*v/m; k=(lambda t,i=i:P(t,t0+i*step,.9,bez(.2,.9,.25,1))) if t0 is not None else (lambda t:1.); n.put(box(w,H_,d or w,.012),sk[i%len(sk)] if i!=hot else glow('#FFC46A',1.2),move=lambda t,i=i,k=k,H_=H_:((x0+i*(w+gap),-H_*(1-k(t))-.002,0),(0,0,0),1.) if k(t)>0 else None)
    return n
# ---------------------------------------------------------------- paperless words: letters that are things
def Sword(S,txt,at=(0,0,0),h=.5,font='bricolage-grotesque-800',depth=None,skin=None,how='stand',t0=0.,step=.06,d=.55,rot=0.,track=.03,align='c',on=None,spread=None):
    """every letter is a thing; at = foot of the word. how: stand (gets up from the ground), drop (falls), turn (turns its face to us), ropes (let down on ropes), rise (comes out of the ground), slide, light (is lit: use skin=glow), still.
    skin = one, or a list for the letters. -> Nest with .x (middle of every letter), .w"""
    n=Nest(S,at,rot); z=100.; k=h/ (z*.70); adv=[]; X=0.; dp=depth or h*.22; sk=skin or wood('#B98A56'); xs=[]
    for i,c in enumerate(txt): X=tw(txt[:i],font,z) if i else 0.; w_=tw(c,font,z); xs.append((X+w_/2+track*z*i)*k)
    W_=(tw(txt,font,z)+track*z*(len(txt)-1))*k; o=0. if align=='l' else W_/2; n.x=[x-o for x in xs]; n.w=W_; j=-1
    for i,c in enumerate(txt):
        if c==' ': continue
        j+=1; p=tpath(c,font,z,0,0,'c'); b=p.getBounds(); cx,cy=(b.left()+b.width()/2)*k,-(b.top()+b.height()/2)*k; g=S.cut(p,dp,k,sk[j%len(sk)] if isinstance(sk,(list,tuple)) else sk,bevel=2.6,top=1.8); a0=t0+j*step; x=xs[i]-o
        def mv(t,x=x,cx=cx,cy=cy,a0=a0,j=j):
            u=(t-a0)/d; e=ENTER(clamp(u)); B=lambda q:1+2.2*(q-1)**3+1.2*(q-1)**2 if q<1 else 1.
            if how=='still': return (x+cx,cy,-dp/2),(0,0,0),1.
            if how!='light' and u<=0: return None
            if how=='stand': a=-90*(1-B(clamp(u))); r_=math.radians(a); return (x+cx,cy*math.cos(r_)+dp/2*math.sin(r_)*0,cy*math.sin(r_)-dp/2*math.cos(r_)),(a,0,0),1.
            if how=='drop': q=clamp(u); f=q*q*2.4; f=min(1.,f); b_=0. if q*q*2.4<1 else .10*h*math.exp(-(u-.645)*6)*abs(math.sin((u-.645)*9)); return (x+cx,cy+(1-f)*h*5+b_,-dp/2),(0,0,(1-f)*(14 if j%2 else -14)),1.
            if how=='turn': return (x+cx,cy,-dp/2),(0,-180*(1-B(clamp(u))),0),1.
            if how=='ropes': s_=math.exp(-max(0.,u-.7)*2.2)*math.sin(t*5.+j)*5*clamp(u*2); return (x+cx+math.sin(math.radians(s_))*.1*h,cy+(1-e)*h*6,-dp/2),(0,0,s_),1.
            if how=='rise': return (x+cx,cy-(1-e)*h*1.15,-dp/2),(0,0,0),1.
            if how=='slide': return (x+cx+(1-e)*h*7*(1 if j%2 else -1),cy,-dp/2),(0,(1-e)*70,0),1.
            return (x+cx,cy,-dp/2),(0,0,0),1.
        for q in g.L: q.mv=mv; q.lo=((0,0,0),(0,0,0),1.); n.L.append(q)
        if how=='light':
            for q in g.L: q.skin=q.skin.but(); e0=q.skin.k['em'] or 1.; c0=q.skin.col.copy(); S.ticks.append(lambda t,q=q,e0=e0,c0=c0,a0=a0:(q.skin.k.__setitem__('em',e0*P(t,a0,.18)),setattr(q.skin,'col',c0*(.10+.90*P(t,a0,.18)))))
        if how=='ropes': n.put(rodm(h*.012,h*9,6),flat('#CDBB98'),move=lambda t,mv=mv,x=x,cx=cx,cy=cy:(lambda q:None if q is None else ((q[0][0],q[0][1]+h*.30,-dp/2),(0,0,q[1][2]*.12),1.))(mv(t)))
    return n
def Sflap(S,rows,at=(0,1.5,0),rot=0.,cell=.16,cols=None,ink='#F5EFE0',body='#16181C',font='sofia-sans-condensed-600',case=None,speed=14.):
    """a board that flips its letters (airport). rows = one entry per line: a list of (from second, 'TEXT'); every cell runs through some letters before the right one"""
    AL=" ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'?!.,:+-%$"; rows=[[(-9.,q)] if isinstance(q,str) else sorted(q) for q in rows]; cols=cols or max(len(x) for r in rows for _,x in r); n=Nest(S,at,rot); cw,ch=cell,cell*1.45; R=len(rows); G=12; q=56.; ih=int(q*1.45); a=np.zeros((ih*4+0,int(q)*G,3),np.uint8); a[:]=[int(v) for v in bgr8(body)]; at_=np.ascontiguousarray(np.dstack([a,np.full(a.shape[:2],255,np.uint8)])); sf,cv=on(at_); [cv.drawPath(tpath(c,font,62,(i%G+.5)*q,(i//G)*ih+ih*.5+22,'c'),fill(ink)) for i,c in enumerate(AL)]; sf.flushAndSubmit(); A=at_[...,:3].copy(); sk=Skin(img=np.ascontiguousarray(A),rough=.38,coat=.12); W_,H_=cols*cw*1.10,R*ch*1.12
    n.put(box(W_+cw*.6,H_+ch*.4,cw*.7,cw*.06),case or metal('#5B6066'),(0,-H_/2-ch*.2,-cw*.50)); it=n.put(card(.01,.01),sk,shadow=False); idx=lambda c:max(0,AL.find(c.upper()))
    def seq(r,c,t):
        cur=0; prev=None; t1=-9.
        for a_,x in rows[r]:
            if t<a_+(r*.05+c*.045): break
            prev=cur if prev is None else idx(last[c]) if c<len(last) else 0; last=x; cur=idx(x[c]) if c<len(x) else 0; t1=a_+(r*.05+c*.045)
        if prev is None: return 0,0,1.
        m=(cur-prev)%len(AL); m=min(m,9) if m else 0; k=(t-t1)*speed
        if k>=m: return cur,cur,1.
        i=int(k); return (cur-m+i)%len(AL) if i else prev,(cur-m+i+1)%len(AL),k-i
    def quad(P_,T_,x,y,g,half,ang):
        u0,v0=(g%G)/G,(g//G)*ih/A.shape[0]; du,dv=1/G,ih/A.shape[0]; hh=ch/2; s=1 if half=='t' else -1; c_,s_=math.cos(ang),math.sin(ang); e=.012*cw
        ys=(e,hh); p=[(x-cw/2,ys[0]*c_*s,ys[0]*s_),(x+cw/2,ys[0]*c_*s,ys[0]*s_),(x+cw/2,ys[1]*c_*s,ys[1]*s_),(x-cw/2,ys[1]*c_*s,ys[1]*s_)]; m=v0+dv/2; f=lambda yy:m-s*yy/ch*dv; t_=[(u0,f(ys[0])),(u0+du,f(ys[0])),(u0+du,f(ys[1])),(u0,f(ys[1]))]; P_+=[(X,Y+y,Z+cw*.012) for X,Y,Z in p]; T_+=t_
    def tick(t):
        P_,T_=[],[]
        for r in range(R):
            y=H_/2-(r+.5)*ch*1.12
            for c in range(cols):
                x=(c-(cols-1)/2)*cw*1.10; a_,b_,k=seq(r,c,t); quad(P_,T_,x,y,b_,'t',0.); quad(P_,T_,x,y,a_ if k<1 else b_,'b',0.)
                if k<1:
                    an=math.pi*k
                    if an<math.pi/2: quad(P_,T_,x,y,a_,'t',an)
                    else: quad(P_,T_,x,y,b_,'b',math.pi-an)
        m=len(P_)//4; i=np.arange(m)[:,None]*4; I_=np.vstack([i+[0,1,2],i+[0,2,3]]); it.mesh=Mesh(P_,np.tile([0,0,1.],(len(P_),1)),T_,I_)
    S.ticks.insert(len(S.ticks)-1,tick); tick(0.); n.w,n.h=W_,H_; return n
# ---------------------------------------------------------------- what people hold, read, look at
def _rbox(w,h,d,r,k=.001): p=skia.Path(); p.addRRect(rr(-w/2/k,-h/2/k,w/k,h/k,r/k)); return p
def Sphone(S,at=(0,1.,0),rot=0.,h=1.,him=False,img=None,emit=1.15,col='#1B1D22',rim='#C9CDD3',move=None):
    """a telephone that stands or floats (middle at `at`), any size; him: he is on it; img = a picture (h,w,3) or f(t) -> picture"""
    n=Nest(S,at,rot,1.,move); w=h*(S.W/S.H if him and S.H>S.W else .49); b=h*.022; W_,H_=w+2*b,h+2*b; D=h*.050; k=h/1000.; p=_rbox(W_,H_,D,h*.075,k); m,_,_,_,_=pathmask(p,.9); n.put(sides(m,.9,k,D*.7,-D*.85),metal(rim)); [n.put(q,sk) for q,sk in ((_plate(m,.9,k,-D*.15),paint(col,.14,.9)),(_plate(m,.9,k,-D*.85,True),paint(col,.32,.4)))]
    if him: i=S.screen(h,emit=emit,rough=.12,coat=.5); i.lo=((0,0,-D*.15+.0008*h),(0,0,0),1.); i.mv=None; n.L.append(i); n._one(i,n.base(0.),0.); n.him=i
    else:
        i=n.put(card(w,h),Skin(img=np.zeros((8,8,3),np.uint8) if img is None or callable(img) else img,emit=emit,rough=.12,coat=.5),(0,0,-D*.15+.0008*h)); 
        if callable(img): S.ticks.append(lambda t:i.skin.paint(np.ascontiguousarray(img(t))))
    n.put(merge(box(w*.40,h*.20,h*.012,h*.0118).moved((-w*.24,h*.27,-D*.85-h*.006)),*[lathe([(1e-4,0),(h*.030,0),(h*.030,h*.010),(h*.024,h*.012),(1e-4,h*.009)],28).moved((-w*.24+sx*w*.09,h*.37+sy*h*.043,-D*.85-h*.011),(-90,0,0)) for sx,sy in ((-1,1),(-1,-1),(1,0))]),paint('#0E0F12',.16,.9)); n.screen=i; n.w=w; return n
def _plate(m,q,k,z,back=False):
    """a flat plate with the outline of a mask, cut into triangles"""
    cs,_=cv2.findContours((cv2.copyMakeBorder(m,2,2,2,2,cv2.BORDER_CONSTANT)>127).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=len)[:,0].astype(float)-2; c=c[::2]; h,w=m.shape; x=(c[:,0]-w/2+.5)/q*k; y=-(c[:,1]-h/2+.5)/q*k; n=len(x); P_=np.r_[[(0,0,z)],np.c_[x,y,np.full(n,z)]]; i=np.arange(n); I_=np.c_[np.zeros(n,int),1+(i+1)%n,1+i] if not back else np.c_[np.zeros(n,int),1+i,1+(i+1)%n]; return Mesh(P_,np.tile([0,0,-1. if back else 1.],(n+1,1)),P_[:,:2],I_)
def Slaptop(S,at=(0,0,0),rot=0.,w=.34,open=1.,img=None,emit=1.1,col='#B9BEC5',him=False):
    """a laptop, open 0..1 (its foot at `at`); img = picture or f(t); him: he is on its screen"""
    n=Nest(S,at,rot); d=w*.70; o=fn(open); m=metal(col); n.put(box(w,.016*w/.34,d,.006),m); q=[]; kx=w*.88/14
    for r in range(5):
        for c in range(14):
            if r==4 and 3<c<9: continue
            q.append((box(kx*.86,.0022,kx*.86,.0008),((c-6.5)*kx,.016*w/.34,-d*.40+r*kx*1.02+kx*.5)))
    q.append((box(kx*5*.97,.0022,kx*.86,.0008),(-.5*kx,.016*w/.34,-d*.40+4*kx*1.02+kx*.5))); n.put(merge(*q),paint('#24262B',.5,.1)); n.put(box(w*.30,.0008,d*.30,.0002),metal(col,rough=.14),(0,.016*w/.34,d*.28)); L=n.nest(move=lambda t:((0,.016*w/.34,-d/2+.004),(-112*o(t)+90,0,0),1.)); hh=d*.97; L.put(box(w,hh,.007,.003),m,(0,0,-.004)); L.put(card(w*.955,hh*.93),paint('#0B0C0E',.12,.9),(0,hh/2,.0004)); sw,sh=w*.925,hh*.86
    if him: i=S.screen(sh,emit=emit,rough=.12); i.lo=((0,hh*.51,.0010),(0,0,0),1.); i.mv=None; L.L.append(i)
    else:
        i=L.put(card(sw,sh),Skin(img=np.zeros((8,8,3),np.uint8) if img is None or callable(img) else img,emit=emit,rough=.12),(0,hh*.51,.0010))
        if callable(img): S.ticks.append(lambda t:i.skin.paint(np.ascontiguousarray(img(t))))
    n.lid=L; n.screen=i; return n
def Sbook(S,at=(0,0,0),rot=0.,w=.30,h=.42,open=1.,turn=(),cover='#8E2F2B',paper_='#F4ECDA',img=None,tilt=0.,lines=True):
    """a thick book lying open (tilt = degrees it is raised towards us); turn = seconds at which a leaf is turned; img(cv,w,h,side) may draw on the leaves"""
    n=Nest(S,at,(tilt,rot,0)); th=w*.11; o=fn(open); ck=Skin(cover,rough=.62,coat=.12); pk=Skin(paper_,rough=.9,two=True,through=.2); u=np.linspace(0,1,22)
    def prof(k): x=u*w; return x,th*(1-.18*np.exp(-u*9)*4*0)*(1-np.exp(-u*14))*(1-.10*u**2)*k+.004
    def art(side):
        def d(cv):
            r=R_(3+side); 
            if img: img(cv,300,420,side); return
            if lines: [cv.drawLine(38,60+i*17,38+(224 if i%6!=5 else 90+90*r.rand()),60+i*17,stroke('#5B5247',3.4,.50,cap='butt')) for i in range(20)]
        return printed(300,420,d,2.,paper_)[...,:3].copy()
    A=[Skin(img=art(i),rough=.9,two=True) for i in range(4)]
    for sx in (-1,1):
        x,y=prof(1.); g=lambda y_:np.stack([np.repeat((sx*x)[None],2,0),np.repeat(y_[None],2,0),np.repeat(np.array([[-h/2],[h/2]]),22,1)],-1); uv=np.stack([np.repeat((x/w if sx>0 else 1-x/w)[None],2,0),np.repeat(np.array([[0.],[1.]]),22,1)],-1); n.put(grid(g(y),uv,sx>0),A[0 if sx<0 else 1]); e=np.stack([np.stack([sx*x,y,x*0+h/2],-1),np.stack([sx*x,y*0,x*0+h/2],-1)]); n.put(grid(e),Skin('#E3D8C0',rough=.95,two=True)); n.put(grid(e*[1,1,-1]),Skin('#E3D8C0',rough=.95,two=True)); e=np.array([[(sx*w,y[-1],-h/2),(sx*w,y[-1],h/2)],[(sx*w,0,-h/2),(sx*w,0,h/2)]]); n.put(grid(e),Skin('#E3D8C0',rough=.95,two=True)); n.put(box(w*1.05,.006,h*1.05,.002),ck,(sx*w*.525,-.006,0))
    for j,t0 in enumerate(turn):
        a=n.put(ballm(.01),A[1]); b=n.put(ballm(.01),A[2])
        def tick(t,a=a,b=b,t0=t0):
            k=smooth(clamp((t-t0)/.95)); on_=0<k<1 
            a.lo=b.lo=((0,0,0),(0,0,0),1. if on_ else .0001)
            if not on_: return
            s=np.linspace(0,1,22); an=math.pi*k+(s-.35)*1.5*math.sin(math.pi*k)*(-1); dx=np.cos(an)*w/21; dy=np.sin(an)*w/21; x=np.r_[0,np.cumsum(dx[1:])]; y=np.maximum(np.r_[0,np.cumsum(dy[1:])]+th*.95,.004+th*.9*(1-np.exp(-np.abs(x)/w*14))); q=np.stack([np.repeat(x[None],2,0),np.repeat(y[None],2,0),np.repeat(np.array([[-h/2],[h/2]]),22,1)],-1); uv=np.stack([np.repeat(s[None],2,0),np.repeat(np.array([[0.],[1.]]),22,1)],-1); a.mesh=grid(q+[0,.0008,0],uv,True); b.mesh=grid(q-[0,.0008,0],np.stack([1-uv[...,0],uv[...,1]],-1),False)
        S.ticks.insert(0,tick)
    return n
def Splant(S,at=(0,0,0),rot=0.,h=.7,grow=1.,pot='#B5643C',leaf='#4C7A3C',n=15,seed=1,big=1.,potted=True):
    """a plant in a pot that grows: grow 0..1"""
    N_=Nest(S,at,rot); r=R_(seed); g=fn(grow); R=h*.20; ph=h*.30 if potted else 0.
    if potted: N_.put(lathe([(1e-4,0),(R*.70,0),(R*.96,ph*.78),(R*1.10,ph*.78),(R*1.12,ph),(R*1.0,ph),(R*.94,ph*.86),(1e-4,ph*.84)],44),plaster(pot,size=.6)); N_.put(lathe([(R*.95,ph*.85),(1e-4,ph*.92)],30),Skin('#3A2A1E',rough=1.))
    pts=np.array([(0,0,0),(.05*(r.rand()-.5),.34,.03),(.10*(r.rand()-.5),.68,-.02),(.10*(r.rand()-.5),1.,.02)])*(h*.95 if not potted else h*.70); from scipy.interpolate import CubicSpline; cs=CubicSpline([0,.34,.68,1.],pts); st=N_.put(ballm(.01),Skin('#5E7A3E',rough=.6)); lp=Skin(img=leafpic('broad',leaf,cmix(leaf,'#12200E',.55),256),cut=True,through=.55,rough=.42,coat=.12)
    m_,k_=14,7; v,u=np.meshgrid(np.linspace(0,1,m_),np.linspace(-.5,.5,k_),indexing='ij')
    for i in range(n):
        f=.22+.78*i/(n-1); az=i*137.5+r.rand()*20; L=h*(.30+.10*r.rand())*big*(1.15-.55*f); up=52-34*(1-f)+r.rand()*10; a=np.radians(up)-v*1.25; x=np.cumsum(np.cos(a),0)/m_*L; y=np.cumsum(np.sin(a),0)/m_*L; m=grid(np.stack([u*L*.62,y+np.abs(u)*L*.16,x],-1),np.stack([u+.5,1-v],-1))
        def mv(t,f=f,az=az,i=i):
            q=clamp((g(t)*1.18-f)/.22); 
            if q<=0: return None
            e=ENTER(q); p=cs(f)+[0,ph*.9,0]; return tuple(p),(-(1-e)*70+2.2*math.sin(t*1.3+i),az,2.*math.sin(t*1.1+i*2)),e
        N_.put(m,lp,move=mv)
    def tick(t): q=clamp(g(t)*1.12); s=np.linspace(0,max(.02,q),22); st.mesh=tube(cs(s)+[0,ph*.9,0],np.linspace(h*.012,h*.006,22),8)
    S.ticks.insert(0,tick); tick(0.); return N_
def Smic(S,at=(0,0,0),rot=0.,h=1.45,skin=None,lean=18):
    """a microphone on its stand"""
    n=Nest(S,at,rot); g=skin or steel(rough=.2); n.put(lathe([(1e-4,0),(.15,0),(.155,.010),(.12,.026),(.022,.034),(.013,.05),(.013,h*.60),(.019,h*.605),(.019,h*.66),(.010,h*.665),(.010,h),(1e-4,h)],40),g); m=n.nest((0,h,0),(lean,0,0)); m.put(lathe([(1e-4,-.02),(.020,-.02),(.024,.10),(.026,.115),(1e-4,.115)],32),paint('#17181B',.3,.4)); y,x=np.mgrid[0:256,0:256]; w_=np.maximum(np.sin(x*np.pi/8)**6,np.sin(y*np.pi/8)**6); m.put(ballm(.044,40).moved((0,.150,0),sc=(1,1.12,1)),Skin(img=(60+170*w_)[...,None].repeat(3,-1).astype(np.uint8),bump=w_.astype(np.float32),bk=.0012,size=.10,rough=.3,metal=.8)); m.put(lathe([(.045,.142),(.0475,.146),(.0475,.156),(.045,.160)],40),g); return n
def Sglobe(S,at=(0,0,0),rot=0.,r=.24,spin=14.,sea='#2A6C8C',earth='#D9B676',skin=None,stand=True,lon=0.):
    """a globe with the real coasts (its foot at `at`); spin = degrees a second or f(t) degrees; lon = what looks at us at 0"""
    n=Nest(S,at,rot); W_,H_=1024,512
    def d(cv):
        [cv.drawPath(poly([((x+180)/360*W_,(90-y)/180*H_) for x,y in ring_],True),fill(earth)) for pl in _more.land()['land'] for ring_ in (pl[:1] if isinstance(pl[0][0],(list,tuple)) else [pl])]; [cv.drawLine(0,y,W_,y,stroke('#FFFFFF',1.,.22)) for y in range(0,H_,43)]; [cv.drawLine(x,0,x,H_,stroke('#FFFFFF',1.,.22)) for x in range(0,W_,43)]
    a=printed(W_,H_,d,1.,sea)[...,:3].copy(); u=np.linspace(0,1,65); v=np.linspace(0,1,33); U,V_=np.meshgrid(u,v); lo,la=(U-.5)*2*np.pi,(0.5-V_)*np.pi; m=grid(np.stack([r*np.cos(la)*np.sin(lo),r*np.sin(la),r*np.cos(la)*np.cos(lo)],-1),np.stack([U,V_],-1)); m.N=np.ascontiguousarray(m.P/r); s_=fn(spin) if callable(spin) else (lambda t:spin*t); y0=r*1.62 if stand else 0.; n.ball=n.put(m,Skin(img=a,rough=.30,coat=.6),move=lambda t:((0,y0,0),(0,s_(t)-lon,0),1.))
    if stand: g=skin or gold(); an=np.radians(np.linspace(-90,90,40)); n.put(tube([(r*1.09*math.cos(q),y0+r*1.09*math.sin(q),0) for q in an],r*.035,10),g,(0,0,0),(0,0,0)); n.put(merge(lathe([(1e-4,0),(r*.62,0),(r*.66,r*.05),(r*.50,r*.12),(r*.12,r*.18),(r*.07,r*.30),(r*.10,r*.42),(r*.05,r*.52),(1e-4,r*.54)],44),(rodm(r*.03,r*.12,10),(0,y0+r*.99,0)),(rodm(r*.03,r*.12,10),(0,y0-r*1.12,0))),g)
    return n
# ---------------------------------------------------------------- outside
def Ssign(S,at=(0,0,0),rows=(('GUUL',20),('CABSI',-160)),h=2.4,skin=None,ink='#F7F1E2',cols=('#2F6B5E','#B5483A','#2E5E8C','#C98A2E'),t0=None,step=.5,font='sofia-sans-condensed-900',size=1.):
    """a signpost: rows = (text, degrees) from above; 0 = the arrow points right, 180 = left; t0: the boards swing round one after another"""
    n=Nest(S,at); n.put(merge(lathe([(.055,0),(.050,h),(.030,h+.05),(1e-4,h+.06)],20)),skin or wood('#7A5636'))
    for i,(tx_,a) in enumerate(rows):
        L=max(62.,tw(tx_,font,30)+26); left=90<abs(a)%360<270; p=poly([(-10,-15),(L-15,-15),(L,0),(L-15,15),(-10,15)],True); b=p.getBounds(); q=6.
        def d(cv,tx_=tx_,L=L,left=left): cv.translate(14,19); cv.drawRect(skia.Rect.MakeXYWH(-20,-24,L+30,60),fill('#FFFFFF')); (cv.save(),cv.translate(L/2-4,0),cv.scale(-1,1) if left else None,cv.drawPath(tpath(tx_,font,24,0,8.6,'c'),fill(ink)),cv.restore())
        c=cols[i%len(cols)]; m,mx,my,w_,h_=pathmask(p,q); im=printed(w_,h_,lambda cv,c=c,d=d:(cv.drawPaint(fill(c)),cv.translate(14,19),cv.save(),cv.translate(L/2-4,0),cv.scale(-1,1) if left else None,cv.drawPath(tpath(tx_,font,24,0,8.6,'c'),fill(ink)),cv.restore()),q)[...,:3]; k=.010*size; g=S.cut(p,.030,k,Skin('#FFFFFF',rough=.5,coat=.2),side=Skin(c,rough=.6),img=np.ascontiguousarray(im),bevel=1.6,top=1.2,q=q); y=h-.26-i*.36*size
        for z_ in g.L[2:]: z_.skin=Skin(img=np.ascontiguousarray(np.dstack([im,m])),cut=True,two=True,rough=.5)
        mv=lambda t,i=i,a=a,y=y,mx=mx,k=k:(tuple(place_((0,y,0),(0,a+(0 if t0 is None else (1-ENTER(clamp((t-t0-i*step)/.9)))*-200)+1.0*math.sin(t*1.1+i),0))@np.array([mx*k,0,.045,1.])),(0,a+(0 if t0 is None else (1-ENTER(clamp((t-t0-i*step)/.9)))*-200)+1.0*math.sin(t*1.1+i),0),1.) if t0 is None or t>t0+i*step else None
        for z_ in g.L: z_.mv=mv; z_.lo=((0,0,0),(0,0,0),1.); n.L.append(z_)
    return n
def Scar(S,at=(0,0,0),rot=0.,L=1.,col='#C8452F',drive=None,skin=None,lights=0.,kind='car'):
    """a small car (wooden toy or real size: L = length in metres), nose to +x; drive=f(t): metres it has gone; kind car, van, bus"""
    k=L/200.; d_=fn(drive) if drive is not None else None; a=math.radians(rot); n=Nest(S,at,rot); 
    if d_: n.move=lambda t:((at[0]+math.cos(a)*d_(t),at[1]+.004*L*math.sin(t*21)*0,at[2]-math.sin(a)*d_(t)),(0,rot,0),1.)
    p=skia.Path()
    if kind=='car': p.moveTo(-98,-22); p.cubicTo(-100,-48,-92,-52,-74,-54); p.cubicTo(-52,-86,-44,-88,-14,-88); p.cubicTo(16,-88,26,-84,44,-56); p.cubicTo(78,-52,96,-48,98,-24); p.lineTo(96,-14); p.lineTo(-96,-14); p.close(); gl=[[(-62,-56),(-46,-78),(-18,-79),(-18,-56)],[(-10,-56),(-10,-79),(12,-78),(32,-56)]]
    elif kind=='van': p.moveTo(-98,-20); p.lineTo(-98,-88); p.cubicTo(-98,-94,-94,-96,-88,-96); p.lineTo(40,-96); p.cubicTo(60,-94,72,-70,78,-54); p.cubicTo(96,-50,98,-44,98,-22); p.lineTo(96,-14); p.lineTo(-96,-14); p.close(); gl=[[(18,-56),(18,-84),(38,-84),(60,-56)]]
    else: p.addRRect(rr(-98,-100,196,86,12)); gl=[[(-90+i*30,-58),(-90+i*30,-86),(-66+i*30,-86),(-66+i*30,-58)] for i in range(6)]
    for x in (-56,56): h=skia.Path(); h.addCircle(x,-14,21); p=skia.Op(p,h,skia.PathOp.kDifference_PathOp)
    b=p.getBounds(); cx,cy=(b.left()+b.width()/2)*k,-(b.top()+b.height()/2)*k; w=L*.42; sk=skin or paint(col,.22,.7); g=S.cut(p,w,k,sk,bevel=5,top=4)
    for q in g.L: q.mv=None; q.lo=((cx,cy,-w/2),(0,0,0),1.); n.L.append(q)
    for z in (w/2+.0012*L,-w/2-.0012*L):
        for q in gl: P_=[(x*k,-y*k,z) for x,y in q]; n.put(grid(np.array([[P_[0],P_[3]],[P_[1],P_[2]]])),paint('#16242C',.08,1.).but(two=1))
    if kind=='car': n.put(merge(grid(np.array([[(15*k,79*k,-w*.42),(38*k,56*k,-w*.45)],[(15*k,79*k,w*.42),(38*k,56*k,w*.45)]])+[.004*L,.004*L,0]),grid(np.array([[(-49*k,79*k,-w*.42),(-67*k,56*k,-w*.45)],[(-49*k,79*k,w*.42),(-67*k,56*k,w*.45)]])+[-.004*L,.004*L,0])),paint('#16242C',.08,1.).but(two=1))
    wh=merge(lathe([(1e-4,0),(17*k,0),(17.5*k,2*k),(17.5*k,11*k),(17*k,13*k),(12*k,13*k),(1e-4,12*k)],32).moved(rot=(90,0,0)),); hb=lathe([(1e-4,0),(10*k,0),(10.5*k,1.5*k),(4*k,2.5*k),(1e-4,3.4*k)],24).moved(rot=(90,0,0))
    for x in (-56,56):
        for sz in (-1,1): mv=lambda t,x=x,sz=sz:((x*k,17*k,sz*(w/2-5*k)),(0,0 if sz>0 else 180,(-1 if sz>0 else 1)*(d_(t) if d_ else 0.)/(17*k)*57.3),1.); n.put(wh,Skin('#17181A',rough=.8),move=mv); n.put(hb.moved((0,0,13*k)),steel(rough=.2),move=mv)
    for sz in (-1,1): n.put(ballm(5.5*k,16).moved(sc=(.45,1,1)),glow('#FFF0C8',1.6+4*lights) if lights else paint('#FFF4D8',.1,1.),(97*k,38*k,sz*w*.34)); n.put(ballm(4.5*k,14).moved(sc=(.4,1,1.3)),glow('#FF4A38',1.4) if lights else paint('#B3261C',.12,1.),(-97.5*k,38*k,sz*w*.36))
    return n
def Splane(S,at=(0,2,0),rot=0.,L=1.,col='#F2EDE2',stripe='#C8452F',move=None,spin=900.):
    """a small aeroplane, nose to +x; move=f(t) -> ((x,y,z),(rx,ry,rz),1)"""
    n=Nest(S,at,rot,1.,move); r=L*.085; b=lathe([(1e-4,-L*.5),(r*.30,-L*.485),(r*.62,-L*.30),(r,-L*.02),(r*1.02,L*.18),(r*.90,L*.36),(r*.55,L*.45),(1e-4,L*.47)],36,80).moved(rot=(0,0,-90)); sk=paint(col,.25,.6); s2=paint(stripe,.25,.6); n.put(b,sk); wing=lambda sp,c0,c1,sw,th:grid(np.array([[(x0,y,z) for x0,y in ((c/2+s_,0),(c*.25+s_,th),(-c/2+s_,th*.25),(-c/2+s_,0),(c*.25+s_,-th*.6),(c/2+s_,0))] for z,c,s_ in ((-sp/2,c1,-sw),(-sp*.02,c0,0),(sp*.02,c0,0),(sp/2,c1,-sw))])); n.put(wing(L*1.05,L*.24,L*.13,L*.04,L*.016),s2.but(two=1),(L*.10,r*.55,0)); n.put(wing(L*.40,L*.13,L*.08,L*.04,L*.010),s2.but(two=1),(-L*.44,r*.35,0)); n.put(wing(L*.40,L*.14,L*.07,L*.07,L*.010).moved(rot=(90,0,0)),s2.but(two=1),(-L*.43,r*.30,0)); n.put(ballm(r*.72,20).moved(sc=(1.5,.8,.8)),paint('#16242C',.06,1.),(L*.20,r*.80,0)); n.put(merge(box(L*.012,L*.30,L*.030,.002).moved((0,-L*.15,0)),(rodm(L*.018,L*.03,12),(-.004*L,0,0),(0,0,-90))),paint('#2A2320',.4,.3),move=lambda t:((L*.480,0,0),(spin*t%360,0,0),1.)); return n
def Sbirds(S,n=7,way=lambda t:(-4+t*.8,4.,-6.),col='#0B0C10',size=.30,seed=1,spread=(1.6,.6,1.2)):
    """a flock of birds that follows way(t)"""
    r=R_(seed); q=r.rand(n,4); 
    def f(t):
        c=np.asarray(way(t),float); o=[]
        for i,(a,b,d,e) in enumerate(q): p=c+[(a-.5)*2*spread[0]+.15*math.sin(t*.7+i),(b-.5)*2*spread[1]+.10*math.sin(t*1.1+i*2),(d-.5)*2*spread[2]]; w=math.sin(t*(7+3*e)+i*1.7)*(.35+.65*(math.sin(t*.8+i)>-.3)); s=size*(.7+.5*e); o.append(np.array([p+[-s*.5,s*.30*w,0],p+[-s*.22,s*.17*w+s*.05,0],p,p+[s*.22,s*.17*w+s*.05,0],p+[s*.5,s*.30*w,0]]))
        return o
    return S.draw(f,col,size*.045,-0.0)
def Swheel(S,at=(0,0,0),rot=0.,r=3.,n=12,speed=9.,cols=('#D9573F','#F1C24B','#3E7C8C','#EFE6D2'),lit=True):
    """a big wheel"""
    N_=Nest(S,at,rot); y0=r*1.18; st=paint('#E9E3D4',.4,.3); k=r*.012; P_=[(tube(ring(q,72,(0,0,0),90),k*1.4,8),(0,0,z)) for q in (r,r*.80) for z in (-r*.07,r*.07)]+[(rodm(k*.8,r,6),(0,0,z),(0,0,i*360/n)) for i in range(n) for z in (-r*.07,r*.07)]; N_.put(merge(*P_),st,move=lambda t:((0,y0,0),(0,0,-speed*t),1.)); N_.put(merge(*[(rodm(k*3,y0*1.05,10),(sx*r*.42,0,sz*r*.16),(0,0,sx*21.5)) for sx in (-1,1) for sz in (-1,1)],(rodm(k*4,r*.40,14).moved((0,-r*.2,0)).moved(rot=(90,0,0)),(0,y0,0))),st); g=merge(lathe([(1e-4,0),(r*.050,0),(r*.085,r*.03),(r*.085,r*.075),(r*.078,r*.075),(1e-4,r*.02)],20),lathe([(r*.11,r*.17),(r*.07,r*.20),(1e-4,r*.225)],20),*[(rodm(k*.6,r*.18,6),(sx*r*.07,0,0)) for sx in (-1,1)])
    for i in range(n): N_.put(g,paint(cols[i%len(cols)],.3,.5),move=lambda t,i=i:((r*math.sin(math.radians(i*360/n+speed*t)),y0+r*math.cos(math.radians(i*360/n+speed*t))-r*.22,0),(0,0,3*math.sin(t+i)),1.))
    if lit: S.dust(lambda t:(lambda B:np.array([B[:,:3]@V(r*math.sin(a),y0+r*math.cos(a),r*.08)+B[:,3] for a in np.radians(np.arange(0,360,7.5)+speed*t)]))(N_.base(t)),'#FFD9A0',r*.012,2.6)
    return N_
def Sdomino(S,pts,t0=1.,size=(.24,.46,.07),skin=None,step=None,last=None,dots=True):
    """stones in a row, each pushes the next: pts = [(x,z)…] on the ground"""
    w,h,d=size; p=np.array(pts,float); m=len(p); dr=np.gradient(p,axis=0) if m>1 else np.array([[1,0.]]); gap=np.r_[np.linalg.norm(np.diff(p,axis=0),axis=1),h*2]; sk=skin or paint('#F2EDE2',.25,.5); n=Nest(S); st=step or .11
    for i in range(m):
        ya=math.degrees(math.atan2(dr[i][0],dr[i][1])); end=math.degrees(math.asin(clamp((gap[i]-d)/h,0,1))) if i<m-1 else 90.; end=min(90.,end+ (8 if i<m-1 else 0))
        def mv(t,i=i,ya=ya,end=end): u=clamp((t-t0-i*st)/(.42 if i<m-1 else .55)); a=end*u*u; s_=math.radians(a); return (p[i][0]+math.sin(math.radians(ya))*d/2*(1),0.,p[i][1]+math.cos(math.radians(ya))*d/2),(a,ya,0),1.
        q=[(box(w,h,d,.010),(0,0,-d/2))]; n.put(merge(*q),(last if last is not None and i==m-1 else sk),move=mv)
        if dots:
            r=R_(i+3); c=[(x,y) for x in (-.25,.25) for y in (.16,.30,.62,.80)]; c=[c[j] for j in r.permutation(8)[:r.randint(2,6)]]; n.put(merge(*[(rodm(w*.075,.0025,14).moved(rot=(-90,0,0)),(x*w,y*h,-d-.0002)) for x,y in c],(box(w*.8,.006,.002),(0,h*.49,-d-.001)),*[(rodm(w*.075,.0025,14).moved(rot=(90,0,0)),(x*w,y*h,.0002)) for x,y in c],(box(w*.8,.006,.002),(0,h*.49,.001))),paint('#1C1D20',.4,.2),move=mv)
    return n
# ---------------------------------------------------------------- vessels, light, food
def Sjar(S,at=(0,0,0),rot=0.,h=.34,r=None,level=.7,what=None,lid=True,shine=0.,skin=None):
    """a glass jar filled up to level (0..1, number or f(t)) with what = a skin; shine = light that comes from inside"""
    n=Nest(S,at,rot); r=r or h*.32; o=fn(level); g=[(1e-4,.0),(r*.90,0),(r,h*.05),(r,h*.70),(r*.92,h*.80),(r*.74,h*.86),(r*.74,h*.96)]; n.put(lathe(g,60),skin or glass('#E8F2EE',.12)); w_=what or gold(); c=n.put(ballm(.01),w_)
    if lid: n.put(lathe([(r*.80,h*.88),(r*.82,h*.90),(r*.82,h*1.0),(r*.78,h*1.015),(1e-4,h*1.015)],40),gold('#C9A048'))
    def tick(t): q=clamp(o(t)); yl=h*(.03+.70*q); c.mesh=lathe([(1e-4,h*.02),(r*.86,h*.02),(r*.945,min(yl*.99,h*.06)),(r*.945,yl),(r*.5,yl+h*.012),(1e-4,yl+h*.018)],40,50); c.lo=((0,0,0),(0,0,0),1. if q>.004 else .0001)
    S.ticks.insert(0,tick); tick(0.)
    if shine: n.lamp((0,h*.6,0),'#FFD28A',lambda t:shine*clamp(o(t)),h*5)
    return n
def Scandle(S,at=(0,0,0),h=.22,r=.032,on=1.,col='#F2E7D0',k=1.2,reach=1.8,dish=True):
    """a candle; on = 0..1 or f(t)"""
    n=Nest(S,at); o=fn(on); z=max(1.,h/.30); n.put(lathe([(1e-4,0),(r,0),(r*1.02,h*.96),(r*.94,h),(r*.55,h*.975),(1e-4,h*.965)],30),Skin(col,rough=.45,through=.5,coat=.2)); n.put(tube([(0,h*.96,0),(.002*z,h+.012*z,0),(.006*z,h+.022*z,0)],.0016*z,6),flat('#1A1512')); dish and n.put(lathe([(1e-4,-.004),(r*1.9,-.004),(r*2.3,.012),(r*2.2,.014),(r*1.8,.002),(1e-4,.002)],36),gold('#B98A3E')); fl=lathe([(1e-4,0),(r*.22,.010*z),(r*.30,.022*z),(r*.18,.044*z),(1e-4,.066*z)],18,90); mv=lambda t:None if o(t)<=.02 else ((.004*z+.002*z*math.sin(t*11),h+.012*z,0),(3*math.sin(t*9.),0,4*math.sin(t*7.3)),(1.,(.85+.18*math.sin(t*13+at[0]*9)+.08*math.sin(t*23))*o(t),1.)); n.put(fl,glow('#FFB04A',7.),move=mv,shadow=False); n.lamp((0,h+.06,0),'#FFB562',lambda t:k*o(t)*(1+.10*math.sin(t*9.1+at[0]*7)+.06*math.sin(t*15.7)),reach); return n
def Ssack(S,at=(0,0,0),h=.5,r=.28,what='#C9682E',cloth='#C8AE86',seed=1,heap=.24,rot=0.):
    """an open sack full of spice, grain, sugar … (what = its colour or a skin)"""
    n=Nest(S,at,rot); a=np.linspace(0,2*np.pi,73); y=np.linspace(0,1,20); q=tex.fb(64,sc=5,oc=3,seed=seed); A,Y=np.meshgrid(a,y); R=r*(.80+.34*np.sin(np.pi*np.clip(Y*.82+.10,0,1))**.8)*(1+.05*np.sin(A*7+Y*5+seed)+.10*(cv2.resize(q,(73,20))-.5)); R[:,-1]=R[:,0]; n.put(grid(np.stack([R*np.cos(A),Y*h,R*np.sin(A)],-1),np.stack([A*r,Y*h],-1)),linen(cloth,through=.05)); u=np.linspace(0,2*np.pi,73); e=R[-1]; n.put(tube(np.c_[e*1.03*np.cos(u),np.full(73,h)+.006*np.sin(u*9),e*1.03*np.sin(u)],r*.085,10),linen(cloth,through=.05)); s_=what if isinstance(what,Skin) else sandy(what,ripples=False,size=.8); n.put(lathe([(float(e.mean())*1.0,h*.95),(float(e.mean())*.6,h*.95+r*heap*.62),(1e-4,h*.95+r*heap)],48,60),s_); return n
def Sladder(S,at=(0,0,0),h=3.,w=.44,rot=(-12,0,0),skin=None): l=box(.05,h,.035,.008); return S.add(merge(*[(l,(sx*w/2,0,0)) for sx in (-1,1)],*[(box(w-.02,.03,.045,.006),(0,.26+i*.30,0)) for i in range(int((h-.35)/.30)+1)]),skin or wood('#A8763E','#5A3518',.9),at,rot)
def Sstall(S,at=(0,0,0),rot=0.,w=2.,h=2.3,d=1.1,cols=('#C8452F','#F4EBD8'),skin=None):
    """a market stall: table, posts, striped awning"""
    n=Nest(S,at,rot); sk=skin or wood('#8A5F3A'); n.put(merge(*[(box(.06,h if sz<0 else h*.90,.06,.008),(sx*(w/2-.04),0,sz*(d/2-.04))) for sx in (-1,1) for sz in (-1,1)],(planksw(w,d*.92,5,.006,.03,False,2).moved(rot=(90,0,0)),(0,.80,-d*.46)),(planksw(w-.06,.62,3,.01,.02,False,5),(0,.12,d/2-.05))),sk); u=np.linspace(0,1,49); v=np.linspace(0,1,10); U,V_=np.meshgrid(u,v); P_=np.stack([(U-.5)*w*1.10,h+.02-.34*V_-.05*np.sin(np.pi*V_),-d/2+V_*d*1.35],-1); fl=np.stack([(U-.5)*w*1.10,h-.32-.20*V_*(.82+.18*np.abs(np.cos(U*np.pi*8))),np.full_like(U,-d/2+d*1.35)+.01*np.sin(U*40)],-1); sk2=Skin(img=stripes(cols,16),rough=.9,through=.45,two=True); n.put(merge(grid(P_,np.stack([U,V_],-1),True),grid(fl,np.stack([U,V_],-1))),sk2); return n
def Sroom(S,w=4.2,h=2.8,d=5.,walls=None,ground_=None,window=None,ceiling=True,skirt='#EFE8DA'):
    """an empty room: floor, three walls, skirting; its back wall stands at z=-d/2. window=(x,y,w,h): a hole in the LEFT wall through which S.sun can fall"""
    wl=walls or plaster('#C9BCA6'); S.add(floor(w,d),ground_ or boards()); S.add(wall(w,h).moved((0,0,-d/2)),wl); S.add(wall(d,h).moved((w/2,0,0),(0,-90,0)),wl); 
    if window:
        x,y,a,b=window; k=100.; p=skia.Path(); p.addRect(skia.Rect.MakeXYWH(-d/2*k,-h*k,d*k,h*k)); q=skia.Path(); q.addRect(skia.Rect.MakeXYWH((x-a/2)*k,-(y+b)*k,a*k,b*k)); S.cut(skia.Op(p,q,skia.PathOp.kDifference_PathOp),.14,1/k,wl,bevel=.6,top=.5,at=(-w/2-.14,h/2,0),rot=(0,90,0)); S.add(merge(*[(box(.03,b,.05),(i*a/2,0,0)) for i in (-1,0,1)],*[(box(a,.03,.05),(0,j*b,0)) for j in (0,.5,.98)]),paint('#F4EEE0'),(-w/2-.05,y,-x),(0,90,0))
    else: S.add(wall(d,h).moved((-w/2,0,0),(0,90,0)),wl)
    if ceiling: S.add(card(w,d).moved((0,h,0),(90,0,0)),flat('#E8E1D2',.9)); S.add(merge((box(w+1.2,.10,d+1.2),(0,h+.004,0)),*[(box(.12,h,.12),(sx*(w/2+.075 if sx>0 else w/2+.075),0,-d/2-.02)) for sx in (-1,1)],(box(w+.6,h,.05),(0,0,-d/2-.04)),(box(.30,.12,d+.6),(-w/2-.07,h-.055,0) if window else (-w/2-.2,h,0))),flat('#8A8478',.9))      # nothing shines through the seams
    s_=paint(skirt,.5,.1); S.add(merge((box(w,.10,.018,.004),(0,0,-d/2+.01)),*[(box(d,.10,.018,.004),(sx*(w/2-.01),0,0),(0,90,0)) for sx in (-1,1)]),s_)
