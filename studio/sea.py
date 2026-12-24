"""The sea at night from above: a great ship with its wake and smoke, ice, small boats with people"""
from .more import *
def beam(u):
    """half the breadth of a liner along its length (0 stern, 1 bow), 0..1"""
    u=np.asarray(u,float); return np.clip(np.sin(np.pi*np.clip(u,0,1)),0,1)**.36*np.where(u>.70,np.sqrt(np.clip((1-u)/.30,0,1))**.9,1)*np.where(u<.10,.55+.45*np.sin(np.clip(u,0,.1)/.10*np.pi/2),1)
def beampath(L,B,x0,y0,u0=0.,u1=1.,ins=0.,cap=None):
    u=np.linspace(u0,u1,160); b=np.maximum(beam(u)*B/2-ins,.2); b=b if cap is None else np.minimum(b,cap*B/2); x=x0+L*u; return poly(np.vstack([np.c_[x,y0-b],np.c_[x,y0+b][::-1]]),True)
def liner(L=1500.,q=1.5,lights=1.,**k):
    """a liner of 1912 seen from above, bow towards +x. The middle of the thing is the middle of the ship"""
    B=L*.1167; m=26.; t=Thing(L+2*m,B+2*m,q,**k); c=B/2+m; X=lambda u:m+L*u; f=L/1500.; r=np.random.RandomState(3); warm='#FFC872'
    hull=t.solid(beampath(L,B,m,c),62*f,5*f,'bevel',col='#1A1D24',rough=.35,coat=.35); t.solid(beampath(L,B,m,c,0,1,2.2*f),64*f,2*f,'bevel',col='#E7E0CF',rough=.5); dk=t.solid(beampath(L,B,m,c,0,1,5.4*f),58*f,1.*f,'bevel',col='#A98457',rough=.6)
    def planks_(cv,al=.30):
        y=c-B/2
        while y<c+B/2: cv.drawLine(m,y,m+L,y,stroke('#4A3018',.55*f,al)); y+=2.5*f
        for i in range(int(L/(9*f))): x=m+i*9*f; y=c-B/2+B*r.rand(); cv.drawLine(x,y,x,y+2.5*f,stroke('#3A2412',.7*f,.5))
    t.draw(planks_,dk); wh='#EDE7DA'; roof='#D9D1BF'; box=lambda u0,u1,b,h,col,e=2.5,**kk:t.solid(rrpath(X(u0),c-b*B/2,L*(u1-u0),b*B,9*f),h*f,e*f,'bevel',col=col,rough=.55,**kk)
    # forecastle: capstans, anchors, breakwater, hatches
    for u,b,h in ((.955,0,10),(.93,.20,8),(.93,-.20,8),(.905,.0,12)): t.bit(cpath(X(u),c+b*B/2,4.6*f),(62+h)*f,1.6*f,'bevel',col='#C8BBA0',rough=.35,metal=.4)
    for s_ in (-1,1): t.bit(poly([(X(.872),c),(X(.862),c+s_*.44*B/2),(X(.857),c+s_*.44*B/2),(X(.866),c)],True),76*f,1.2*f,'bevel',col=wh); t.bit(poly([(X(.968),c+s_*2*f),(X(.942),c+s_*.2*B),(X(.939),c+s_*.2*B),(X(.962),c+s_*2*f)],True),66*f,.8*f,'bevel',col='#3B352C',rough=.4,metal=.6)
    for u,a in ((.842,.30),(.815,.26),(.115,.28),(.085,.22),(.055,.18)): t.bit(rrpath(X(u)-13*f,c-a*B/2,26*f,a*B,3*f),74*f,2*f,'bevel',col='#8D7A5C',rough=.7); t.bit(rrpath(X(u)-10*f,c-a*B/2+3*f,20*f,a*B-6*f,2*f),75*f,1*f,'bevel',col='#5C4E3A',rough=.8)
    # decks
    box(.13,.80,.80,88,wh); a=t.solid(rrpath(X(.13)+2.4*f,c-.80*B/2+2.4*f,L*.67-4.8*f,.80*B-4.8*f,8*f),86*f,1*f,'bevel',col='#B08C5F',rough=.6); t.draw(planks_,a); box(.235,.755,.60,112,wh); a=t.solid(rrpath(X(.235)+2.4*f,c-.60*B/2+2.4*f,L*.52-4.8*f,.60*B-4.8*f,7*f),110*f,1*f,'bevel',col='#B8946A',rough=.6); t.draw(planks_,a)
    for u0,u1,b,h in ((.722,.752,.62,124),(.60,.70,.34,126),(.485,.575,.32,124),(.375,.455,.32,124),(.262,.345,.36,122),(.155,.215,.40,100)): box(u0,u1,b,h,wh); box(u0+.004,u1-.004,b-.06,h+1.4,roof,1.4)
    t.bit(rrpath(X(.742),c-.98*B/2,8*f,.98*B,3*f),126*f,2*f,'bevel',col=wh)      # the bridge with its wings
    # glass roofs with light below
    for u,ax,ay in ((.628,15,10),(.412,13,9),(.300,16,7)): t.bit(rrpath(X(u)-ax*f,c-ay*f,2*ax*f,2*ay*f,5*f),132*f,3*f,'bevel',col=warm,rough=.2,emit=.85*lights,coat=.5); [t.bit(rrpath(X(u)-ax*f+i*2*ax*f/5-.5*f,c-ay*f,1.*f,2*ay*f,.3),133*f,.5,'bevel',col='#6A563A') for i in range(1,5)]
    # boats under canvas, eight on each side
    for i in range(16):
        u=(.655+.0,.622,.589,.556,.415,.382,.349,.316)[i%8]; s_=-1 if i<8 else 1; x,y=X(u)+3*f,c+s_*.73*B/2; o=skia.Path(); o.addOval(skia.Rect.MakeLTRB(x-20*f,y-5.6*f,x+20*f,y+5.6*f)); t.bit(o,119*f,5*f,'round',col='#F2EEE4',rough=.6); o=skia.Path(); o.addOval(skia.Rect.MakeLTRB(x-17*f,y-3.9*f,x+17*f,y+3.9*f)); t.bit(o,121*f,4*f,'round',col='#BFAE8E',rough=.8)
        for d in (-13,13): t.bit(rrpath(x+d*f-.8*f,y-6.4*f,1.6*f,12.8*f,.6),121.5*f,.6*f,'bevel',col='#8E7A58')
    # ventilators and lamps along the decks
    for i in range(46):
        u=.27+.46*r.rand(); y=c+(.20+.08*r.rand())*B*(1 if i%2 else -1)
        if min(abs(u-(.369+j*.107-.0)) for j in range(4))<.012: continue
        t.bit(cpath(X(u),y,(2.2+1.6*r.rand())*f),(120+16*r.rand())*f,1.6*f,'round',col='#E9DDBE',rough=.35)
    for s_ in (-1,1):
        for i in range(58): u=.138+i*.0114; t.bit(rrpath(X(u)-1.6*f,c+s_*.70*B-1.5*f if 0 else c+s_*(.372*B)-1.5*f,3.2*f,3.*f,1*f),91*f,.6*f,'bevel',col=warm,emit=lights)
        for i in range(44): u=.243+i*.0116; t.bit(rrpath(X(u)-1.4*f,c+s_*(.268*B)-1.3*f,2.8*f,2.6*f,1*f),114*f,.6*f,'bevel',col=warm,emit=lights)
    for u in (.865,.90,.10,.07,.145,.79): t.bit(cpath(X(u),c+.12*B*(1 if u>.5 else -1),1.8*f),70*f if u<.13 or u>.81 else 94*f,.8*f,'round',col=warm,emit=lights)
    # four funnels
    for j in range(4):
        x=X(.369+j*.107); a_,b_=17.5*f,21.5*f; ov=lambda a,b,dx=0.:(lambda p:(p.addOval(skia.Rect.MakeLTRB(x+dx-a,c-b,x+dx+a,c+b)),p)[1])(skia.Path()); t.solid(ov(a_+7*f,b_+7*f),134*f,3*f,'bevel',col=wh); t.solid(ov(a_,b_),214*f,1.5*f,'bevel',col='#C8863C',rough=.42,coat=.2); t.solid(ov(a_-1.6*f,b_-1.6*f),216*f,1.*f,'bevel',col='#14110F',rough=.6); t.solid(ov(a_-4.4*f,b_-4.4*f),168*f,2*f,'bevel',col='#050403',rough=.9)
    # masts and wires
    for u in (.838,.143): t.bit(cpath(X(u),c,2.6*f),230*f,1.4*f,'round',col='#D9B679',rough=.4)
    t.lights=[((u-.5)*L,s_*.42*B) for u in (.18,.34,.50,.66,.80) for s_ in (-1,1)]; t.L,t.B=L,B; return t
def turn(th,px,py):
    """a point relative to the middle of a thing -> place"""
    a=math.radians(th.rot); return th.x+(px*math.cos(a)-py*math.sin(a))*th.sc,th.y+(px*math.sin(a)+py*math.cos(a))*th.sc
class Wake:
    """foam behind and beside a ship: Thing .t, follows the ship. speed = units per second"""
    def __init__(s,ship,speed=150.,L=2600.,W=1050.,q=.62,col='#DCEAF2',k=1.):
        s.ship,s.v,s.k0=ship,speed,k; t=s.t=Thing(L,W,q,z=1.2,drape=1.); t.C[:]=bgr8(col); t.mat(None,.62,0,0,0); y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32); d=(L-x/q)-10; y=y/q-W/2; B=ship.B; l=ship.L; a=np.zeros_like(x); b=np.abs(y); be=d-l*.985
        w=B*(.30+.62*(1-np.exp(-np.maximum(be,0)/900.))); s.core=np.clip((w-b)/(w*.55),0,1)*np.exp(-np.maximum(be,0)/1150.)*(be>-8)*.95+.55*np.exp(-((b-w*.92)/(14+be*.03))**2)*np.exp(-np.maximum(be,0)/1500.)*(be>0)
        arm=B*.10+np.maximum(d,0)*.315; hw=6+np.maximum(d,0)*.040; s.arm=(np.exp(-((b-arm)/hw)**2)*.85+.40*np.exp(-((b-arm*.72)/(hw*1.3))**2)*(d>240))*np.exp(-np.maximum(d,0)/780.)*(d>0); hu=np.interp(d/l,1-np.linspace(1,0,200),beam(np.linspace(1,0,200)))*B/2*(d>0)*(d<l*1.02); s.side=np.exp(-(np.maximum(b-hu,0)/(5+d*.010))**2)*(d>0)*(d<l*1.02)*.85; n=1024; s.N1=tex.fb(n,sc=34,oc=5,seed=71,gain=.62); s.N2=tex.fb(n,sc=70,oc=3,seed=72); s.X,s.Y=x,(y+W/2)*q; s.n=n; s.on=lambda t:1.
    def tick(s,t):
        sh=s.ship; T=s.t; a=math.radians(sh.rot); T.rot=sh.rot; o=sh.L/2-T.w/2+10; T.x,T.y=sh.x+o*math.cos(a)*sh.sc,sh.y+o*math.sin(a)*sh.sc; T.sc=sh.sc; k=s.on(t)*s.k0; T.on=k>.01 and sh.on
        if not T.on: return
        o=s.v*t*T.q; f=lambda N,sx,dx:cv2.remap(N,(s.X*sx+dx)%s.n,(s.Y*sx*1.25)%s.n,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); n1=f(s.N1,1.,o); n2=f(s.N2,1.7,o*1.7+90*t); m=n1*.62+n2*.38; e=np.clip(s.core+s.arm+s.side,0,1); T.A=(np.clip((m-(.70-.42*e))*5.2,0,1)*np.clip(e*1.5,0,1)*235*k).astype(np.uint8); T.H=T.A.astype(np.float32)*.012; T.mip=None
def smoke(S,ship,cam,t,x,wind=(-300,120),col=(150,136,128),k=.34,n=26,z0=225.,rise=60.):
    """what leaves the funnels: x = the picture so far (float) -> with smoke"""
    H,W=x.shape[:2]; h,w=H//4,W//4; A=np.zeros((h,w),np.float32); P_=[]
    for j in range(4):
        fx,fy=turn(ship,(.369+j*.107-.5)*ship.L,0)
        for i in range(n): a=((i+.5)/n+t*.085+j*.23)%1.; P_.append((fx+wind[0]*a*(1.6+a)+20*math.sin(i*2.1+t*.5)*a,fy+wind[1]*a*(1.6+a)+26*math.cos(i*1.7+t*.4)*a,z0+rise*a*4,14+150*a,(1-a)**1.5*min(1,a*10)))
    P_=np.array(P_); q,z=S.project(cam,P_[:,:3]); f=cam.geo(W,H)[4]
    for (X,Y),z_,r,a in zip(q/4,z,P_[:,3],P_[:,4]):
        R=r*f/z_/4
        if X<-R or X>w+R or Y<-R or Y>h+R or a<.01: continue
        x0,x1,y0,y1=int(max(0,X-R)),int(min(w,X+R+1)),int(max(0,Y-R)),int(min(h,Y+R+1)); yy,xx=np.mgrid[y0:y1,x0:x1]; d=((xx-X)**2+(yy-Y)**2)/(R*R); A[y0:y1,x0:x1]+=a*np.clip(1-d,0,1)**1.5*.34
    nz=cv2.resize(noise(41,t*.8,5),(w,h)); A=np.clip(A*(.55+.9*nz),0,1.6); A=1-np.exp(-A*1.3); A=cv2.resize(A,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*k; return x*(1-A)+np.array(col,np.float32)*A
class Frost:
    """ice that grows from the edges of the picture"""
    def __init__(s,W,H,seed=12): s.W,s.H,s.seed=W,H,seed; s.g=None
    def make(s):
        W,H=s.W,s.H; r=np.random.RandomState(s.seed); a=np.zeros((H,W,4),np.uint8); sf,cv=on(a)
        def fern(x,y,an,L,w_,d):
            if L<8 or d>4: return
            n=int(L/8)+2; px,py=x,y
            for i in range(n):
                an+=r.randn()*.05; nx,ny=px+math.cos(an)*L/n,py+math.sin(an)*L/n; f=1-i/n; cv.drawLine(px,py,nx,ny,stroke('#FFFFFF',max(.6,w_*f),.16+.42*f)); px,py=nx,ny
                if i>0 and d<4:
                    for sd in (-1,1):
                        if r.rand()<.86: fern(px,py,an+sd*(1.04+r.randn()*.08),L*.36*f*(.55+.7*r.rand()),w_*.55*f,d+1)
        for i in range(120): e=r.randint(4); u=r.rand(); x,y,an=[(u*W,-6,1.57),(u*W,H+6,-1.57),(-6,u*H,0),(W+6,u*H,3.14)][e]; fern(x,y,an+r.randn()*.75,80+r.rand()**2*290,2.9,0)
        sf.flushAndSubmit(); g=a[...,3].astype(np.float32)/255; g=np.clip(g+cv2.GaussianBlur(g,(0,0),5)*.35,0,1); YY,XX=np.mgrid[0:H,0:W].astype(np.float32); ed=np.minimum(np.minimum(XX,W-XX)*1.15,np.minimum(YY,H-YY)*(.72 if H>W else 1.)); n=cv2.resize(tex.fb(H//4,W//4,sc=7,oc=5,seed=3),(W,H),interpolation=cv2.INTER_CUBIC); hz=np.clip(1-ed/200+(n-.5)*1.1,0,1)**2; s.g,s.d,s.b=g,ed+(n-.5)*150,hz
    def __call__(s,x,k,col=(255,236,216)):
        if k<=0: return x
        if s.g is None: s.make()
        m=np.clip((k*430-s.d)/110,0,1); f=np.clip(s.g*m*.66+s.b*np.clip((k*360-s.d)/170,0,1)*.50,0,1)[...,None]; return x*(1-f)+np.array(col,np.float32)*f
# ---------------------------------------------------------------- ice
def crystal(n,m,q,cell=120.,seed=2,tilt=.55,asp=1.):
    """height of broken ice in units: planes that meet in sharp edges, and how near the next edge is"""
    from scipy.spatial import cKDTree
    r=np.random.RandomState(seed); w,h=m/q,n/q; k=max(6,int(w*h/cell**2)); p=np.c_[r.rand(k)*w*1.3-w*.15,r.rand(k)*h*1.3-h*.15]; g=r.randn(k,2)*tilt; o=r.rand(k)*cell*.8; T=cKDTree(p); d2=2; yy,xx=np.mgrid[0:n:d2,0:m:d2].astype(np.float32); X,Y=xx.ravel()/q,yy.ravel()/q; d,i=T.query(np.c_[X,Y],k=min(k,14),workers=2); v=d*.85+o[i]+g[i,0]*(X[:,None]-p[i,0])+g[i,1]*(Y[:,None]-p[i,1]); s=np.partition(v,1,1); sh=xx.shape; H_=-s[:,0].reshape(sh).astype(np.float32); e=(s[:,1]-s[:,0]).reshape(sh).astype(np.float32); H_-=H_.min(); return cv2.resize(H_,(m,n),interpolation=cv2.INTER_LINEAR),cv2.resize(e,(m,n),interpolation=cv2.INTER_LINEAR)
def berg(w=1700,h=1500,top=330.,seed=4,q=1.1,peaks=((.02,-.04,1.,.62),(-.34,.16,.66,.46),(.30,.22,.58,.42),(.22,-.34,.50,.40)),**k):
    """an iceberg from above -> what is under the water (add it first), the ice"""
    r=np.random.RandomState(seed); n_=64; an=np.arange(n_)*2*math.pi/n_; f1=np.interp(np.arange(n_),np.arange(0,n_+1,4),np.r_[(lambda v:np.r_[v,v[:1]])(r.rand(16))])-.5; R=.66*(1+.42*f1+.20*(np.interp(np.arange(n_),np.arange(0,n_+1,2),(lambda v:np.r_[v,v[:1]])(r.rand(32)))-.5)+.05*r.randn(n_)); P1=[(w/2+w/2*R[i]*math.cos(an[i]),h/2+h/2*R[i]*math.sin(an[i])) for i in range(n_)]
    t=Thing(w,h,q,**k); m=t.mask(poly(P1,True)); i_=m>127; d=cv2.distanceTransform(i_.astype(np.uint8),cv2.DIST_L2,5)/q; y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32); x=(x/q-w/2)/(w/2); y=(y/q-h/2)/(h/2); wx=(tex.fb(t.ph,t.pw,sc=4,oc=3,seed=seed+21)-.5)*.22; b0=np.zeros_like(x)
    for px,py,ph_,pr in peaks: b0=np.maximum(b0,ph_*np.clip(1-np.hypot(x+wx-px,y-wx-py)/pr,0,1)**.9)
    a,e=crystal(t.ph,t.pw,q,170.,seed+1,.42); b,e2=crystal(t.ph,t.pw,q,58.,seed+2,.5); c,e3=crystal(t.ph,t.pw,q,22.,seed+3,.5); n=tex.fb(t.ph,t.pw,sc=26,oc=4,seed=seed+5); u=np.clip(d/70,0,1); H_=14*np.clip(d/5,0,1)+top*b0*u**.6+(a/a.max())*105*u+b*.46*np.clip(d/30,0,1)+c*.20*np.clip(d/12,0,1)+n*3; t.H=np.where(i_,H_,0).astype(np.float32); lo=np.clip(1-(t.H-14)/80.,0,1); cr=np.exp(-e/6.)*.42+np.exp(-e2/2.6)*.34; k_=np.clip(.06+.50*lo+cr*.7+.25*(n-.5),0,1)[...,None]; t.C=np.clip(bgr8('#F6FAFD')*(1-k_)+bgr8('#58A9CC')*k_,0,255).astype(np.uint8); t.A=m; t.mat(None,.34,0,.07,.35); t.M[...,0]=np.clip(255*(.28+.35*n),0,255); t.M[...,2]=np.clip(255*(.05+.14*lo),0,255)
    u_=Thing(w*1.7,h*1.7,.5,t.x,t.y,t.rot,z=0.,drape=1.); g=lambda s_,j:poly([((x_-w/2)*s_*(1+j*r.rand())+w*.85,(y_-h/2)*s_*(1+j*r.rand())+h*.85) for x_,y_ in P1],True); m2=u_.mask(g(1.42,.16),30.).astype(np.float32)/255; s_=u_.mask(g(1.10,.06),14.).astype(np.float32)/255; nn,ee=crystal(u_.ph,u_.pw,.5,230.,seed+9,.4); f=np.clip(.30+.70*nn/nn.max(),0,1); kk=s_[...,None]; u_.C=np.clip((bgr8('#0F6E92').astype(np.float32)*(1-kk)+bgr8('#63D2E4').astype(np.float32)*kk)*f[...,None],0,255).astype(np.uint8); u_.A=(255*m2*(.50+.34*s_)*(.55+.45*f)).astype(np.uint8); u_.mat(None,.10,0,.22,.9); t.pts=P1; return u_,t
def floe(r_,seed,q=1.3,**k):
    """a small piece of ice"""
    r=np.random.RandomState(seed); n=r.randint(6,10); t=Thing(2*r_+8,2*r_+8,q,**k); c=t.w/2; p=poly([(c+r_*(.62+.38*r.rand())*math.cos((i+.4*r.rand())*2*math.pi/n),c+r_*(.62+.38*r.rand())*math.sin((i+.4*r.rand())*2*math.pi/n)) for i in range(n)],True); m=t.solid(p,8+r_*.16,3+r_*.07,'bevel',col='#EAF4F9',rough=.35,coat=.4,emit=.08); a,e=crystal(t.ph,t.pw,q,max(12,r_*.6),seed+1); t.H+=a*.10*(m>127); k_=np.clip(np.exp(-e/3.)*.6,0,1)[...,None]*(m>127)[...,None]; t.C=np.clip(t.C*(1-k_)+bgr8('#7DB9D4')*k_,0,255).astype(np.uint8); return t
def ice_letters(txt,size,x,y,t0,d=.8,rot=0.,font='playfair-display-700',top=44.,q=1.3,seed=9,track=0.,z=0.):
    """letters of ice that freeze out of the water"""
    w_=tw(txt,font,size,track)+90; t=Thing(w_,size*1.34,q,x,y,rot,z); p=tpath(txt,font,size,w_/2,size*1.0,'c',track); m=t.solid(p,top,10,'bevel',col='#EAF4F9',rough=.30,coat=.45,emit=.10); a,e=crystal(t.ph,t.pw,q,46.,seed); b,e2=crystal(t.ph,t.pw,q,18.,seed+1); i=(m>127); dd=np.clip(cv2.distanceTransform(i.astype(np.uint8),cv2.DIST_L2,5)/q/12,0,1); t.H+=(a*.24+b*.12)*dd*i; k_=np.clip(np.exp(-e/3.4)*.6+np.exp(-e2/2.)*.25+(1-dd)*.45,0,1)[...,None]*i[...,None]; t.C=np.clip(t.C*(1-k_)+bgr8('#6CB0D2')*k_,0,255).astype(np.uint8); n=tex.fb(t.ph,t.pw,sc=9,oc=5,seed=seed+4); A0=t.A.copy(); H0=t.H.copy(); key=[None]
    gl=Thing(w_+160,size*1.34+160,.6,x,y,rot,0.,drape=1.); g=gl.mask(xform(p,1,1,80,80),20.); gl.C[:]=bgr8('#3FB4D2'); gl.mat(None,.1,0,.30,.9); G0=g.astype(np.float32)*.80
    def up(tm):
        k=smooth(clamp((tm-t0)/d))
        if k!=key[0]: key[0]=k; t.A=(A0*np.clip((k*1.5-n-.05)/.22,0,1)).astype(np.uint8); t.H=H0*(.25+.75*k); t.mip=None
    t.up=up; gl.up=lambda tm:(setattr(gl,'A',(G0*smooth(clamp((tm-t0+.1)/d))).astype(np.uint8)),setattr(gl,'mip',None)); up(-1); gl.up(-1); return gl,t
# ---------------------------------------------------------------- boats
def boatpath(L,B,x0,y0,ins=0.):
    u=np.linspace(0,1,90); b=np.maximum((B/2)*np.sin(np.pi*u)**.62-ins,.3); x=x0+ins+(L-2*ins)*u; return poly(np.vstack([np.c_[x,y0-b],np.c_[x,y0+b][::-1]]),True)
COATS=('#3A2A3E','#5A3428','#2A3A4E','#6A4A34','#4A2430','#2E2A26','#3E4A3A','#7A5A44'); SHAWL=('#B7564A','#C9A06A','#7E93B8','#A8729A','#D8C8A8','#6E8F7A')
def person(t,x,y,s,kind,rot=0.,seed=0,base=30.,sit=True):
    """someone from above: lap (if sitting), shoulders, arms, head. kind: woman, shawl, child, girl, sailor, man. They look towards +x"""
    r=np.random.RandomState(seed); q=lambda p:xform(p,s,s,x,y,rot); el=lambda a,b,cx=0,cy=0:(lambda p:(p.addOval(skia.Rect.MakeLTRB(cx-a,cy-b,cx+a,cy+b)),p)[1])(skia.Path()); c=COATS[r.randint(len(COATS))]; sh=SHAWL[r.randint(len(SHAWL))]; k=.76 if kind in('child','girl') else 1.
    def B(p,h,th,col,e=4,shape='round',**kk): t.bit(q(p),th*s,e*s,shape,col=col,base=base+(h-th)*s,**{'rough':.8,**kk})
    lap=cmix(c,'#000000',.18)
    if sit: B(el(12*k,11*k,11*k,0),16*k,11,lap); [B(el(9*k,4.6*k,16*k,sg*5.4*k),18*k,7,lap) for sg in (-1,1)]
    B(el(9.6*k,18*k,-1,0),34*k,12,c); [B(xform(el(10.5*k,4.5*k),1,1,8*k,sg*12.5*k,-sg*26),27*k,7,c) for sg in (-1,1)]; sit and [B(el(2.6*k,2.4*k,17*k,sg*7.5*k),25*k,4,'#B98362') for sg in (-1,1)]
    if kind=='shawl': B(el(12.2,17.5,-2,0),37,12,sh); B(el(8.8,8.4,1.,0),50,12,sh); B(el(2.8,4.4,8.2,0),45,5,'#C08A68'); B(poly([(-9,-6),(-22,0),(-9,6)],True),33,6,sh)
    elif kind=='woman': h_=('#D8C39A','#7B566E','#4A5268','#CDBB9A','#9A4A44')[r.randint(5)]; B(el(16.5,17.2),46,3,h_,1.4,'bevel',rough=.7); B(el(9.4,9.4,-1,0),56,10,h_,rough=.7); o=skia.Op(el(10.8,10.8,-1,0),el(8.9,8.9,-1,0),skia.PathOp.kDifference_PathOp); B(o,49.5,3,sh,1.,'bevel',rough=.5); [B(el(3.,3.,-9+3.2*i,(9.5,12.,8.)[i]),52,5,('#E8D6C0','#C9544A','#E3B84E')[i]) for i in range(3)]
    elif kind=='man': h_=('#1C1A1E','#2C2622','#3A3230','#26303A')[r.randint(4)]; B(el(11.4,12.2),47,2.4,h_,1.2,'bevel',rough=.6); B(el(7.6,8.,0,0),55,8.5,h_,rough=.55); B(skia.Op(el(8.6,9.,0,0),el(7.2,7.6,0,0),skia.PathOp.kDifference_PathOp),49,2.2,'#0E0D10',1.,'bevel')
    elif kind=='sailor': B(el(9.2,9.2),50,9,'#1E2536',rough=.6); B(el(4.4,6.8,8.2,0),45,3,'#0E1016',1.4,'bevel',rough=.3); B(el(3.,3.),51,2,'#C9A24E',metal=.8,rough=.3)
    elif kind=='child': B(el(7.6,7.4),42,9,('#5A4030','#3A3030','#7A5638')[r.randint(3)],rough=.9); B(el(3.,4.8,6.8,0),38,3,'#2E2620',1.2,'bevel')
    else: B(el(7.4,7.2),42,9,'#5A3620',rough=.7); [B(el(4.2,2.4,-4.5,sg*8.2),36,4,'#5A3620') for sg in (-1,1)]; [B(xform(el(3.6,1.8,sg*2.6,0),1,1,-4.5,0,90),44,3,'#E2574C') for sg in (-1,1)]
def lifeboat(seed=1,L=620.,B=188.,q=1.7,crew=None,**k):
    """a boat of the ship with people in it, from above, bow towards +x -> Thing (.lamp = where the lantern stands)"""
    r=np.random.RandomState(seed); m=16.; t=Thing(L+2*m,B+2*m,q,**k); c=B/2+m; t.solid(boatpath(L,B,m,c),58,9,'bevel',col='#EFEBE0',rough=.45,coat=.3); t.solid(boatpath(L,B,m,c,5),61,3,'bevel',col='#8A5E36',rough=.4,coat=.3); f=t.solid(boatpath(L,B,m,c,11),16,3,'bevel',col='#9A7450',rough=.7)
    def boards(cv): [cv.drawLine(m,c+i*9.,m+L,c+i*9.,stroke('#4A3018',1.3,.55)) for i in range(-11,12)]
    t.draw(boards,f)
    for i in range(19): x=m+30+i*(L-60)/18.; hb=(B/2)*math.sin(math.pi*(x-m)/L)**.62-11; t.bit(rrpath(x-2,c-hb,4,2*hb,1),21,1.4,'bevel',col='#B08A60',rough=.6)
    S_=[m+L*u for u in (.17,.30,.43,.56,.69,.82)]
    for x in S_: hb=(B/2)*math.sin(math.pi*(x-m)/L)**.62-9; t.bit(rrpath(x-10,c-hb,20,2*hb,2),40,2.4,'bevel',col='#A87C50',rough=.55,coat=.2)
    kinds=crew or ['sailor','woman','shawl','child','woman','girl','shawl','woman','child','shawl','woman','girl','woman','shawl','sailor']; n=0; t.people=[]
    for i,x in enumerate(S_):
        hb=(B/2)*math.sin(math.pi*(x-m)/L)**.62-14; ys=[0.] if hb<46 else [-.46,.46] if hb<62 else [-.62,0.,.62]
        for v in ys:
            if n>=len(kinds): break
            kd=kinds[n]; n+=1; xx,yy=x+2+3*r.randn(),c+v*hb+2*r.randn(); person(t,xx,yy,1.16 if kd!='sailor' else 1.12,kd,8*r.randn()+(180 if kd=='sailor' and i>0 else 0),seed*31+n,36.); t.people.append((kd,xx-t.w/2,yy-t.h/2))
    for i in range(13):      # the rope along the side
        for sg in (-1,1): u=.10+.8*i/12; x=m+L*u; hb=(B/2)*math.sin(math.pi*u)**.62-2; t.bit(cpath(x,c+sg*hb,2.6),64,1.6,'round',col='#D9C08A')
    lx=m+L*.925; t.bit(rrpath(lx-9,c-9,18,18,4),84,3,'bevel',col='#C9983E',rough=.25,metal=1.); t.bit(cpath(lx,c,6.4),98,4,'round',col='#FFDF9E',emit=1.); t.lamp=(lx-t.w/2,0.); t.L,t.B=L,B; return t
def oar(L=330.,q=2.,**k):
    """points along +x from the grip"""
    t=Thing(L+8,34,q,**k); t.solid(rrpath(4,14.4,L-66,5.2,2.4),6,2.4,'round',col='#B98A56',rough=.5,coat=.3); t.solid(rrpath(L-72,9.6,72,14.8,6),5,3,'bevel',col='#C99B66',rough=.5,coat=.3); return t
def shipside(L=5200.,W=900.,q=.9,seed=6,**k):
    """the edge of the boat deck of a great ship from above: its right side is the side of the ship. Long along y"""
    t=Thing(W,L,q,**k); r=np.random.RandomState(seed); h=236.; e=W-70; t.solid(rrpath(-40,-40,e+40,L+80,2),h,3,'bevel',col='#12151B',rough=.4,coat=.3); t.solid(rrpath(-40,-40,e+34,L+80,2),h+7,3,'bevel',col='#E9E3D4',rough=.45); d=t.solid(rrpath(-40,-40,e+22,L+80,2),h,2,'bevel',col='#B48E62',rough=.6)
    def boards(cv):
        for i in range(int(W/13)): cv.drawLine(i*13.,0,i*13.,L,stroke('#4A3018',1.5,.5))
        for i in range(260): x=13*r.randint(int(W/13)); y=r.rand()*L; cv.drawLine(x,y,x+13,y,stroke('#4A3018',1.5,.5))
    t.draw(boards,d); wh='#EFEADD'; t.solid(rrpath(-40,-40,300,L+80,4),h+120,6,'bevel',col=wh,rough=.5); t.solid(rrpath(-40,-40,286,L+80,4),h+128,4,'bevel',col='#D6CFBE',rough=.6)
    for i in range(int(L/170)):
        y=60+i*170.; t.bit(rrpath(264,y,16,104,3),h+60,2,'bevel',col='#FFCF82',rough=.2,emit=1.)          # light from the windows on the deck
        t.bit(rrpath(60,y+10,120,84,8),h+142,5,'bevel',col='#FFD28A' if i%3 else '#8E9AA6',rough=.2,emit=.75 if i%3 else 0,coat=.5)
    for i in range(int(L/64)): y=20+i*64.; t.bit(cpath(e-4,y,5.5),h+46,3,'round',col=wh)
    t.bit(rrpath(e-7.5,-20,7,L+40,3),h+48,2.6,'round',col='#8A5A32',rough=.4,coat=.4); t.edge=e-W/2; return t
def davit(q=1.6,**k):
    """the bent arm that carries a boat, from above, reaching towards +x"""
    t=Thing(330,70,q,**k); t.solid(cpath(36,35,26),40,8,'round',col='#EDE7DA',rough=.4); t.solid(ribbon(np.array([(36,35),(120,35),(220,35),(300,35)],float),np.array([26,20,15,12.])),52,7,'round',col='#EDE7DA',rough=.35,coat=.3); t.solid(cpath(300,35,11),58,5,'round',col='#B9935A',rough=.3,metal=.8); return t
class Rings:
    """circles that run out over the water from where something touched it. at=[(x,y,t0,size)]"""
    def __init__(s,at,life=2.6,speed=230.): s.at,s.life,s.v=at,life,speed
    def __call__(s,hh,c,m,x0,y0,p,t):
        for x,y,t0,k in s.at:
            a=t-t0
            if not 0<a<s.life: continue
            R=s.v*a+20; X,Y=(x-x0)*p,(y-y0)*p; r=(R+150)*p; i0,i1,j0,j1=int(max(0,X-r)),int(min(hh.shape[1],X+r)),int(max(0,Y-r)),int(min(hh.shape[0],Y+r))
            if i1<=i0 or j1<=j0: continue
            yy,xx=np.mgrid[j0:j1,i0:i1].astype(np.float32); d=np.hypot(xx-X,yy-Y)/p; w=np.sin((d-R)*2*np.pi/58.)*np.exp(-((d-R+60)/85.)**2)*k*9.*(1-a/s.life)**1.4; q=hh[j0:j1,i0:i1]; low=np.clip((60*p-q)/(16*p),0,1); hh[j0:j1,i0:i1]=q+w*p*low
        return hh,c,m
class Flood:
    """real water that rises in the rooms of a plan. rooms=[(path, bottom, top)] in units of the thing, t0s = when each begins"""
    def __init__(s,th,rooms,t0s,d=.8,col='#1F93CC',h=7.,k=.74):
        s.th,s.rooms,s.t0s,s.dd,s.col,s.h,s.k=th,rooms,t0s,d,bgr8(col).astype(np.float32),h,k; s.t0=min(t0s); s.d=max(t0s)+d-s.t0; q=th.q; b=[r[0].getBounds() for r in rooms]; x0,y0,x1,y1=min(a.left() for a in b)-14,min(a.top() for a in b)-14,max(a.right() for a in b)+14,max(a.bottom() for a in b)+14; s.R=(slice(int(y0*q),int(y1*q)),slice(int(x0*q),int(x1*q))); s.m=[th.mask(r[0])[s.R].astype(np.float32)/255 for r in rooms]; n,m=s.m[0].shape; s.y=((np.arange(n)+s.R[0].start)/q)[:,None].astype(np.float32); s.x=((np.arange(m)+s.R[1].start)/q)[None].astype(np.float32); s.c=(None,None)
    def prog(s,t): return clamp((t-s.t0)/s.d)
    def area(s,t):
        if s.c[0]!=t:
            A=np.zeros(s.m[0].shape,np.float32)
            for m,(_,yb,yt),t0 in zip(s.m,s.rooms,s.t0s):
                k=clamp((t-t0)/s.dd)
                if k<=0: continue
                e=k*k*(3-2*k)*.6+.4*k; lv=yb-(yb-yt)*e+2.4*np.sin(s.x*.11+t*6)*(1-k)*min(1,k*8); A=np.maximum(A,m*np.clip((s.y-lv)/1.4+.5,0,1))
            s.c=(t,A)
        return s.c[1]
    def put(s,C,M,t):
        if t<=s.t0: return
        A=s.area(t)[...,None]; C[s.R]=(C[s.R]*(1-A*s.k)+s.col*A*s.k).astype(np.uint8); M[s.R]=(M[s.R]*(1-A)+np.array([30,0,34,22],np.float32)*A).astype(np.uint8)
    def high(s,H,t):
        if t<=s.t0: return
        A=s.area(t); d=cv2.distanceTransform((A>.5).astype(np.uint8),cv2.DIST_L2,3)/s.th.q; u=np.clip(d/7.,0,1); H[s.R]+=(s.h*np.sqrt(np.clip(1-(1-u)**2,0,1))+u*(.35*np.sin(s.x*.085+t*2.6+np.sin(s.y*.06+t*1.7))+.35*np.sin(s.y*.10-t*2.2+np.sin(s.x*.05-t))))*(A>.5)
def lens(S,gl,x,cam,c,r,power=1.55):
    """what a reading glass does to the picture x. c,r = middle and radius of the glass in units of the thing"""
    H,W=x.shape[:2]; p,_=S.project(cam,[(*gl.at(*c),30.),(*gl.at(c[0]+r,c[1]),30.),(*gl.at(c[0],c[1]+r),30.)]); X,Y=p[0]; R=(np.hypot(*(p[1]-p[0]))+np.hypot(*(p[2]-p[0])))/2; i0,i1,j0,j1=int(max(0,X-R)),int(min(W,X+R+1)),int(max(0,Y-R)),int(min(H,Y+R+1))
    if i1-i0<4 or j1-j0<4: return x
    yy,xx=np.mgrid[j0:j1,i0:i1].astype(np.float32); u,v=(xx-X)/R,(yy-Y)/R; d=np.hypot(u,v); f=1/power+(1-1/power)*np.clip(d,0,1)**5; q=cv2.remap(x.astype(np.float32),(X+(xx-X)*f).astype(np.float32),(Y+(yy-Y)*f).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); a=np.clip((1-d)*R/2,0,1)[...,None]; x=x.copy(); x[j0:j1,i0:i1]=x[j0:j1,i0:i1]*(1-a)+(q*(1-.18*np.clip(d-.7,0,1)[...,None]/.3)+6)*a; return x
