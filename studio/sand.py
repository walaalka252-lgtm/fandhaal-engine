"""Sand in the light of the moon: what is drawn in it, what lies on it, what the wind does with it"""
from .more import *
from .papers import *
@tex.keep
def _dry(col,ripple=1.,seed=1,n=2048):
    f=lambda sc,oc,k,**q:tex.fb(n,sc=sc,oc=oc,seed=seed+k,**q); y,x=np.mgrid[0:n,0:n].astype(np.float32)/n; ph=2*np.pi*(y*27+x*4+1.9*(f(3,3,0)-.5)*2+.62*(f(9,3,11)-.5)*2); s_=np.sin(ph); r=np.where(s_>0,np.abs(s_)**.8,-np.abs(s_)**1.3)+.22*np.sin(2*ph+.9); am=np.clip((f(4,3,5)-.36)*2.6,.06,1.15); g=f(340,2,2); g2=f(110,3,3); h=5.4*ripple*r*am+1.7*(g-.5)+1.7*(g2-.5)+3.; rs=np.random.RandomState(seed); sp=cv2.GaussianBlur((rs.rand(n,n)>.9988).astype(np.float32),(0,0),.7); dk=cv2.GaussianBlur((rs.rand(n,n)>.9975).astype(np.float32),(0,0),.8); k=.92+.34*(g-.5)+.16*(f(5,4,7)-.5)+.17*r*ripple*am+sp*2.6-dk*1.0; C=np.clip(bgr8(col).astype(np.float32)*k[...,None],0,255).astype(np.uint8); M=np.zeros((n,n,4),np.uint8); M[...,0]=np.clip(222-150*sp*2,46,255); return C,h.astype(np.float32),M
def sand(col='#8C9DA6',ripple=.55,seed=1): return Ground(*_dry(col,ripple,seed),1.)
class Dunes:
    """long soft hills under everything. amp in units, size of one tile"""
    def __init__(s,amp=46.,size=5200.,seed=3): s.N=(tex.fb(512,sc=2,oc=3,seed=seed,gain=.38)-.5)*2*amp; s.k=512/size
    def at(s,x0,y0,p,w,h): X=((np.arange(0,w,8)/p+x0)*s.k)%512; Y=((np.arange(0,h,8)/p+y0)*s.k)%512; q=cv2.remap(s.N,*np.meshgrid(X.astype(np.float32),Y.astype(np.float32)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); return cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC)
def layers(S,*f):
    """several things that change the surface, one after another"""
    def go(hh,c,m,x0,y0,p,t):
        for q in f: hh,c,m=q(hh,c,m,x0,y0,p,t)
        return hh,c,m
    S.after=go; return S
def dunes(d,flat=(1250.,900.)):
    """hills, but level where his picture lies"""
    def f(hh,c,m,x0,y0,p,t):
        h,w=hh.shape; X,Y=np.meshgrid((np.arange(0,w,8)/p+x0)/flat[0],(np.arange(0,h,8)/p+y0)/flat[1]); k=np.clip((np.hypot(X,Y)-1.)/1.1,0,1).astype(np.float32); k=cv2.resize(k*k*(3-2*k),(w,h),interpolation=cv2.INTER_LINEAR); return hh+np.maximum(d.at(x0,y0,p,w,h)+30.,0)*p*k,c,m
    return f
class Moonlight:
    """where the light of the moon falls: a wide pool that goes with the camera, slow clouds, shadows of people"""
    def __init__(s,S,pool=1250.,low=.26,shades=None,cloud=.35): s.S,s.pool,s.low,s.sh,s.cl=S,pool,low,shades,cloud; s.N=tex.fb(256,sc=3,oc=3,seed=21)
    def __call__(s,x0,y0,p,w,h,t):
        c=s.S.cam(t); X=(np.arange(0,w,8)/p+x0).astype(np.float32); Y=(np.arange(0,h,8)/p+y0).astype(np.float32); XX,YY=np.meshgrid(X,Y); P_=s.pool/max(.35,c.zoom)*.8; d=np.hypot((XX-c.x)/(P_*1.35),(YY-c.y)/P_); g=s.low+(1-s.low)*np.exp(-d**2*.9); k=256/5200.; q=cv2.remap(s.N,((XX+t*60)*k)%256,((YY+t*22)*k)%256,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); g=g*(1-s.cl*np.clip((q-.45)*3.2,0,1)); G=cv2.resize(g.astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR); return G*s.sh(x0,y0,p,w,h,t) if s.sh else G
class Carve:
    """a line pressed into the sand while it is drawn: a groove with a small bank on both sides. pts in units of the place. .t = Thing (relief)"""
    def __init__(s,strokes,t0,d,w=20.,depth=11.,bank=.42,q=1.,gap=.06,e=None,soft=.012,seed=5,fade=None,pad=None,when=None):
        s.t0,s.d,s.e,s.fade=t0,d,e or LIN,fade; s.S=[np.asarray(p_,float) for p_ in strokes]; P_=np.vstack(s.S); m=pad or w*2.4+8; a=P_.min(0)-m; b=P_.max(0)+m; t=s.t=Thing(b[0]-a[0],b[1]-a[1],q,(a[0]+b[0])/2,(a[1]+b[1])/2); t.relief=True; t.A[:]=255; L=[float(np.hypot(*np.diff(p_,axis=0).T).sum())+1e-3 for p_ in s.S]; tot=sum(L); air=gap*tot/max(1,len(L)); full=tot+air*(len(L)-1); x=0; s.T=[]
        for l in L: s.T.append((x/full,(x+l)/full)); x+=l+air
        if when: s.T=[((a_-t0)/d,(b_-t0)/d) for a_,b_ in when]      # every stroke has its own time
        ln=np.full((t.ph,t.pw),255,np.uint8); pr=np.zeros((t.ph,t.pw),np.float32)
        for p_,(u0,u1) in zip(s.S,s.T):
            z=(p_-a)*q; n=len(z)
            for i in range(n-1): A_,B_=tuple(int(round(v)) for v in z[i]),tuple(int(round(v)) for v in z[i+1]); cv2.line(ln,A_,B_,0,1); cv2.line(pr,A_,B_,float(u0+(u1-u0)*(i+1)/n),1)
        d_,lb=cv2.distanceTransformWithLabels(ln,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); z=ln==0; val=np.zeros(int(lb.max())+1,np.float32); val[lb[z]]=pr[z]; s.R=val[lb]; r=d_/q; nz=tex.fb(t.ph,t.pw,sc=max(4,int(t.w/16)),oc=3,seed=seed); r=r*(1+.16*(nz-.5)); s.r=r; s.H0=(-depth*np.exp(-(r/(w*.46))**2)+bank*depth*np.exp(-((r-w*.86)/(w*.30))**2)*(.7+.6*nz)).astype(np.float32); s.w=w; s.soft=soft; s.k=None; t.early=True; t.up=s.up; s.up(-1e9)
    def prog(s,t): return float(s.e(clamp((t-s.t0)/s.d))) if t>=s.t0 else 0.
    def up(s,t):
        u=s.prog(t); f=1. if s.fade is None else float(s.fade(t)); k=(round(u,4),round(f,3))
        if k==s.k: return
        s.k=k; s.t.on=u>0 and f>.01
        if s.t.on: s.t.H=s.H0*f if u>=1 else s.H0*np.clip((u-s.R)/s.soft+.5,0,1)*f; s.t.mip=None
    def tip(s,t):
        u=s.prog(t)
        for i,(p,(a,b)) in enumerate(zip(s.S,s.T)):
            if u<=b or i==len(s.S)-1:
                if u>=a: k=clamp((u-a)/(b-a))*(len(p)-1); j=int(k); return p[min(j,len(p)-1)]*(1-(k-j))+p[min(j+1,len(p)-1)]*(k-j),0.
                p0,b0=s.S[i-1][-1],s.T[i-1][1]; k=smooth((u-b0)/max(1e-6,a-b0)); return p0*(1-k)+p[0]*k,math.sin(math.pi*k)
        return s.S[-1][-1],0.
def carved(txt,size,x,y,t0,d,rot=0.,font='EMSAllure',**k):
    """handwriting in the sand; x,y = where the line of writing begins"""
    S_,_=hand(txt,size,font); a=math.radians(rot); R=np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]]); return Carve([p@R+[x,y] for p in S_],t0,d,**k)
def width(txt,size,font='EMSAllure'): return hand(txt,size,font)[1]
def stylus(L=900.,col='#F3F5F7'):
    """the white pencil he holds"""
    p=[(0,1.2,'#D9DEE3',.3,0,.5),(34,9.,col,.22,0,.9),(60,13.6,col,.22,0,.9),(74,14.,'#C4CBD2',.2,1,0),(80,14.,col,.2,0,1.),(L-150,14.,col,.2,0,1.),(L-146,14.2,'#C9D0D6',.18,1,0),(L-132,14.2,col,.2,0,1.),(L-14,13.,col,.2,0,1.),(L,5.,col,.2,0,1.)]; return rod(L,p,2.)
def drawer(pen,carves,away=(620,-420,300),az=-38,el=44,sink=-4.,leave=None):
    """the pencil goes from one line in the sand to the next. away = from where it comes, leave = where it goes at the end"""
    leave=leave or away
    C=sorted(carves,key=lambda c:c.t0)
    def net(t):
        pr=nx=None
        for c in C:
            if t<c.t0: nx=c; break
            if t<=c.t0+c.d: q,l=c.tip(t); return held(pen,q,az,el,sink+l*26)
            pr=c
        if (pr is None and t<nx.t0-.8) or (nx is None and t>pr.t0+pr.d+.8): return None
        far=lambda e,q,v=away:(q[0]+v[0]*e,q[1]+v[1]*e,sink+v[2]*e)
        if pr is None: x,y,z=far(1-smooth((t-(nx.t0-.8))/.8),nx.tip(nx.t0)[0])
        elif nx is None: x,y,z=far(smooth((t-pr.t0-pr.d)/.8),pr.tip(1e9)[0],leave)
        else: a,b=pr.tip(1e9)[0],nx.tip(nx.t0)[0]; g=nx.t0-pr.t0-pr.d; k=clamp((t-pr.t0-pr.d)/g); u=smooth(k); (x,y)=a*(1-u)+b*u; z=sink+math.sin(math.pi*k)*min(150,60+100*g)
        return held(pen,(x,y),az,el,z)
    return net
def pebble(r_,col,seed=1,glass=0.,q=1.6,**k):
    r=np.random.RandomState(seed); n=9; t=Thing(2.5*r_+6,2.5*r_+6,q,**k); c=t.w/2; a=.72+.28*r.rand(); p=spline([(c+r_*(.90+.16*r.rand())*math.cos(i*2*math.pi/n),c+r_*a*(.90+.16*r.rand())*math.sin(i*2*math.pi/n)) for i in range(n)],True); m=t.solid(p,r_*.92,r_,'round',col=col,rough=.16 if glass else .5,coat=.9 if glass else .25,emit=.10*glass); f=tex.fb(t.ph,t.pw,sc=5,oc=4,seed=seed+2); t.C=np.clip(t.C*(.78+.44*f)[...,None],0,255).astype(np.uint8); return t
def bury(S,cover):
    """sand over the things: cover(x,y,t) -> how high it lies (units) above the bare surface, x,y = maps"""
    def f(hh,c,m,x0,y0,p,t):
        w,h=hh.shape[1],hh.shape[0]; X,Y=np.meshgrid((np.arange(0,w,4)/p+x0).astype(np.float32),(np.arange(0,h,4)/p+y0).astype(np.float32)); q=cover(X,Y,t)
        if q is None: return hh,c,m
        q=cv2.resize(np.asarray(q,np.float32),(w,h),interpolation=cv2.INTER_LINEAR)*p; b,bc,bm=S.base; top=b+q; k=np.clip((top-hh)/(1.6*p)+.5,0,1)*(q>.05*p); K=k[...,None]; return np.maximum(hh,np.where(q>.05*p,top,hh)),(c*(1-K)+bc*K).astype(np.uint8),(m*(1-K)+bm*K).astype(np.uint8)
    return f
class Gust:
    """sand in the wind, over the picture. k(t) = how much; dir = degrees"""
    def __init__(s,k,dir=8.,speed=2600.,col=(236,214,176)):
        s.k,s.v,s.a,s.col=k,speed,math.radians(dir),np.array(col,np.float32); s.n=512; a=tex.fb(s.n,sc=60,oc=3,seed=5,ax=7.,ay=.55); s.N=np.clip((a-.60)*5.5,0,1); s.F=tex.fb(s.n,sc=5,oc=4,seed=8,ax=2.6,ay=.8)
    def __call__(s,x,t,cam=None):
        k=s.k(t)
        if k<=.005: return x
        H,W=x.shape[:2]; h,w=H//2,W//2; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); c,q=math.cos(s.a),math.sin(s.a); u,v=xx*c+yy*q,-xx*q+yy*c; f=lambda N,sx,sp:cv2.remap(N,((u-s.v*sp*t*.5)*sx)%s.n,(v*sx*1.2)%s.n,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); a=f(s.N,.50,1.)*.55+f(s.N,.30,1.45)*.45; b=np.clip((f(s.F,.42,.62)-.40)*2.4,0,1); A=np.clip(a*(.35+.9*b)+.42*b*k,0,1)*k; return x*(1-(A:=cv2.resize(A,(W,H),interpolation=cv2.INTER_LINEAR)[...,None])*.86)+s.col*A*.86
_PP=None
def people_():
    global _PP
    if _PP is None: _PP=json.load(open(os.path.join(HERE,'..','maps','people.json')))
    return _PP
def silhouette(name):
    """someone standing, metres, feet at 0,0, up = -y"""
    p=skia.Path(); [p.addPoly([skia.Point(float(x),float(-y)) for x,y in q],True) for q in people_()[name]]; return p
class Shades:
    """long shadows of people on the ground. who=[dict(p=path in metres, at=f(t)->(x,y), s=units per metre along the shadow, w=units per metre across, k=f(t))], dir = degrees where shadows fall"""
    def __init__(s,who,dir=38.,dark=.93,soft=3.2): s.who,s.a,s.dark,s.soft=who,math.radians(dir),dark,soft
    def __call__(s,x0,y0,p,w,h,t):
        d=2; a=np.zeros((h//d+1,w//d+1,4),np.uint8); sf,cv=on(a); cv.scale(p/d,p/d); cv.translate(-x0,-y0); c,q=math.cos(s.a),math.sin(s.a)
        for o in s.who:
            k=o['k'](t) if 'k' in o else 1.
            if k<=.01: continue
            X,Y=o['at'](t); m=skia.Matrix(); m.setAll(-q*o['w'],-c*o['s'],X,c*o['w'],-q*o['s'],Y,0,0,1); r=skia.Path(o['p']); r.transform(m); b=r.getBounds()
            if b.right()<x0 or b.left()>x0+w/p or b.bottom()<y0 or b.top()>y0+h/p: continue
            cv.drawPath(r,fill('#FFFFFF',k))
        sf.flushAndSubmit(); A=cv2.GaussianBlur(a[...,3],(0,0),max(.6,s.soft*p/d)).astype(np.float32)/255; return 1-s.dark*np.clip(cv2.resize(A,(w,h)),0,1)
def scatter(n,cx,cy,rx,ry,gap,seed=1):
    """n places in an oval, none too near another"""
    r=np.random.RandomState(seed); P_=[]; g=gap; k=0
    while len(P_)<n:
        a,b=r.rand(),math.sqrt(r.rand()); q=(cx+rx*b*math.cos(a*2*math.pi),cy+ry*b*math.sin(a*2*math.pi)); k+=1
        if all((q[0]-u)**2+(q[1]-v)**2>g*g for u,v in P_): P_.append(q)
        if k>4000: g*=.93; k=0
    return P_
def blow(F,A,B,k,seed=61,dir=1):
    """picture A is blown away by sand in the wind, B lies under it"""
    W,H=F.W,F.H; h,w=H//2,W//2; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); x=xx/w if dir>0 else 1-xx/w; k=clamp(k); u=k*1.85-.36; n=tex.fb(h,w,sc=4,oc=5,seed=seed,ax=1.8,ay=.9); a_=tex.fb(h,w,sc=26,oc=4,seed=seed+1,ax=5.,ay=1.1); b_=tex.fb(h,w,sc=90,oc=2,seed=seed+2,ax=6.,ay=.8); a_=np.roll(a_,int(k*w*1.5)*dir,1); b_=np.roll(b_,int(k*w*2.6)*dir,1); f=x*.84+(n-.5)*.62; m=np.clip((u-f)/.24,0,1); m=m*m*(3-2*m); d=u-f-.06; e=np.exp(-(np.where(d>0,d/.30,d/.13))**2)*np.clip(.42+(a_-.5)*1.5+(b_-.5)*1.0,0,1)*min(1.,math.sin(math.pi*k)*2.4); up=lambda q:cv2.resize(q.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); E=up(e); Y_,X_=np.mgrid[0:H,0:W].astype(np.float32); D_=up(cv2.GaussianBlur(np.exp(-(np.where(d>0,d/.45,d/.16))**2).astype(np.float32)*(.45+1.1*n),(0,0),15)); A=cv2.remap(A,X_-D_*64*dir,Y_-D_*26*np.sin(Y_/H*9.+k*5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); m,E=up(m)[...,None],E[...,None]; L=.62+.55*up(np.clip((a_-.35)*1.6,0,1))[...,None]; return cv2.convertScaleAbs((A*(1-m)+B*m)*(1-E*.94)+np.array(F.sandcol if hasattr(F,'sandcol') else (206,162,104),np.float32)*L*E*.94)
