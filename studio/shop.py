"""A room in daylight and a small business: slatted light wood, sun through palm leaves, a pot in which something grows, coins, a shop on a phone, a labyrinth, a bar that fills, a sign on the door"""
from .more import *
def V3(*a): return np.array(a,float)
# ---------------------------------------------------------------- the table and the sun
@tex.keep
def oak(col='#E2B78E',dark='#B9865A',n=1536,seed=4,rough=.46):
    """light oak: straight fibres, soft year rings, fine pores"""
    y,x=np.mgrid[0:n,0:n].astype(np.float32)/n; w=tex.fb(n,sc=2,oc=3,seed=seed,ax=.5,ay=1.)*2-1; w2=tex.fb(n,sc=5,oc=3,seed=seed+1,ax=.25,ay=3.)*2-1; u=(x*14+w*1.7+w2*.35); v=(u-np.floor(u)); ring=np.clip(v**3.2,0,1)*np.clip((1-v)*9,0,1); fi=tex.fb(n,sc=110,oc=3,seed=seed+2,ax=.42,ay=34.); po=np.clip((tex.fb(n,sc=260,oc=2,seed=seed+3,ax=.62,ay=11.)-.63)*4.5,0,1)*(.35+.65*ring); la=tex.fb(n,sc=3,oc=3,seed=seed+5,ax=.4,ay=2.4)
    k=np.clip(.10+.34*ring+.46*(fi-.5)+.34*(la-.5)+.42*po,0,1); c0,c1=bgr8(col).astype(np.float32),bgr8(dark).astype(np.float32); C=(c0+(c1-c0)*k[...,None])*(1.02-.10*po[...,None]); h=.16*fi-.10*ring-.34*po; M=np.zeros((n,n,4),np.uint8); M[...,0]=np.clip((rough+.10*(fi-.5)+.20*po)*255,0,255); return np.clip(C,0,255).astype(np.uint8),h.astype(np.float32),M
@tex.keep
def _slats(col,dark,gapc,n,k,gap,deep,seed):
    C,H_,M=oak(col,dark,n,seed); r=np.random.RandomState(seed); O=np.zeros((n,n,3),np.uint8); h=np.zeros((n,n),np.float32); m=np.zeros((n,n,4),np.uint8); w=n/k; g=bgr8(gapc).astype(np.float32)
    for i in range(k):
        a,b=int(round(i*w)),int(round((i+1)*w)); q=b-a; oy,ox=r.randint(n),r.randint(n); x=np.arange(q,dtype=np.float32); d=np.minimum(x,q-1-x)-gap/2; e=np.clip(d/5.,0,1); up=np.sqrt(np.clip(1-(1-e)**2,0,1)); on_=np.clip(d+.5,0,1); t=tex.cut(C,n,q,oy,ox).astype(np.float32)*(.93+.11*r.rand())*np.array([1+.03*(r.rand()-.5),1,1],np.float32); O[:,a:b]=np.clip(g*(1-on_)[None,:,None]+t*on_[None,:,None]*(.84+.16*up)[None,:,None],0,255); h[:,a:b]=(up*deep)[None]+tex.cut(H_,n,q,oy,ox)*1.2*on_[None]; m[:,a:b]=tex.cut(M,n,q,oy,ox); m[:,a:b][:,on_<.5]=(235,0,0,0)
    return O,h,m
def slats(col='#DBBD98',dark='#AF8A62',gapc='#17100B',k=7,gap=26,deep=20.,seed=4,n=1536,q=1.15): return Ground(*_slats(col,dark,gapc,n,k,gap,deep,seed),q)
def frond_art(L=620,n=25,seed=1,wide=.37,leaf=.036,droop=.10):
    """one palm leaf as an alpha map, stem at the bottom in the middle -> map (uint8), h, w"""
    r=np.random.RandomState(seed); W_=int(L*(wide*2+.16)); H_=int(L*1.06); a=np.zeros((H_,W_,4),np.uint8); sf,cv=on(a); cx=W_/2; st=lambda s:np.array([cx+droop*L*(s**2)*(1 if seed%2 else -1),H_-6-s*L*.90])
    cv.drawPath(ribbon(np.array([st(s) for s in np.linspace(0,1,30)]),np.linspace(L*.020,L*.004,30)),fill('#FFFFFF'))
    for i in range(n):
        s=.10+.90*(i/(n-1)); ln=L*wide*1.12*math.sin(math.pi*(.17+.76*s))**.8
        for sd in (-1,1):
            an=math.radians(mix(66,16,s**1.1)+r.randn()*2.6); p0=st(min(1,s+.006*sd)); l=ln*(.92+.16*r.rand()); u=np.linspace(0,1,14); bx,by=sd*math.sin(an),-math.cos(an); bend=.16*l*u**2; P_=np.c_[p0[0]+bx*l*u,p0[1]+by*l*u+bend]; wd=L*leaf*np.sin(np.pi*np.clip(u*.86+.10,0,1))**.75*(1-.25*s); wd[-1]=.4; cv.drawPath(ribbon(P_,wd),fill('#FFFFFF'))
    sf.flushAndSubmit(); return a[...,3].copy()
class Palms:
    """the shadow of palm leaves in the sun, moved by a little wind. leaves: (x, y of the stem's foot, degrees, length)"""
    def __init__(s,*leaves,soft=15.,dark=.80,sway=1.5,seed=1):
        s.L=[]; s.d,s.sway=dark,sway; r=np.random.RandomState(seed)
        for i,(x,y,rot,L) in enumerate(leaves): a=frond_art(seed=i%4+seed); f=a.shape[0]/1.06/L; a=cv2.GaussianBlur(a,(0,0),max(.8,soft*f)); s.L.append((a,x,y,rot,1/f,r.rand(3)))
    def __call__(s,x0,y0,p,w,h,t):
        d=4; o=np.ones((h//d+1,w//d+1),np.float32); k=p/d
        for a,x,y,rot,f,q in s.L:
            an=math.radians(rot+s.sway*(math.sin(t*(.62+.25*q[0])+q[1]*6.3)+.45*math.sin(t*(1.31+.3*q[1])+q[2]*6.3))); z=f*k; hh,ww=a.shape; co,si=math.cos(an)*z,math.sin(an)*z; X,Y=(x-x0)*k,(y-y0)*k; M=np.float32([[co,-si,X-co*ww/2+si*(hh-6)],[si,co,Y-si*ww/2-co*(hh-6)]]); L=hh*z
            if X+L<0 or X-L>o.shape[1] or Y+L<0 or Y-L>o.shape[0]: continue
            m=cv2.warpAffine(a,M,(o.shape[1],o.shape[0]),flags=cv2.INTER_LINEAR).astype(np.float32)/255; o*=1-s.d*m
        return cv2.resize(o,(w,h),interpolation=cv2.INTER_LINEAR)

# ---------------------------------------------------------------- gold
def coin(d=170,sym='$',col=GOLD,q=3.,rough=.24,**k):
    R=d/2; t=turned(d,[(0,8.5),(R*.70,8.5),(R*.735,11.4),(R*.955,12.),(R*.985,9.5),(R,5)],q,col,rough,1.,**k); y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32); an=np.arctan2(y-t.ph/2,x-t.pw/2); r=t.R/R; t.H+=((r>.945)&(r<1))*1.1*np.sin(an*84)+1.5*np.exp(-((r-.845)/.030)**2)*(np.sin(an*44)>.1)+4.6*(1-np.minimum(r,1)**2)+.17*(tex.fb(t.ph,t.pw,sc=26,oc=3,seed=9)-.5)
    if sym: t.solid(tpath(sym,'playfair-display-700',d*.60,R,R+d*.205,'c'),3.4,2.2,'bevel',add=True,keep=True)
    lo=np.clip((t.H-8.-4.6*(1-np.minimum(r,1)**2))/4.5,0,1); t.C=np.clip(t.C*(.66+.34*lo)[...,None]*np.array([.86,.95,1.]),0,255).astype(np.uint8) if sym else t.C; return t
def orb(place,where,d=92,col=GOLD,rough=.12,metal=1.,coat=0.,floor=0.,q=2.6,on=None):
    """a ball in the air or on a surface: where(t) -> x,y,z of its lowest point"""
    t=Thing(d,d,q); y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32); R=t.pw/2; rr_=np.hypot(x-R+.5,y-R+.5)/R; t.H=(d/2*np.sqrt(np.clip(1-np.minimum(rr_,.985)**2,0,1))).astype(np.float32); t.A=(np.clip((1-rr_)*R+.5,0,1)*255).astype(np.uint8); t.C[:]=bgr8(col); t.mat(None,rough,metal,0.,coat)
    def net(tm):
        if on and not on(tm): return None
        x,y,z=where(tm); c=place.cam(tm); O,r_,dn,f,*_=c.geo(place.W,place.H); o=np.array([x,y,z+d/2.]); a=o-O; a=a/np.linalg.norm(a); U=r_-a*(r_@a); U/=np.linalg.norm(U); V=np.cross(a,U); V=V if V@dn>0 else -V; h=d/2; return np.array([[o-U*h-V*h,o+U*h-V*h],[o-U*h+V*h,o+U*h+V*h]])
    fl=Fly(t,net,soft=.35,floor=floor); place.fly.append(fl); return fl
def disc(o,n,h,spin=0.):
    """the net of something flat and round: middle, direction it faces, half its size"""
    n=np.asarray(n,float)/np.linalg.norm(n); U=np.cross([0,1,0],n); U/=np.linalg.norm(U); V=np.cross(n,U); c,s=math.cos(spin),math.sin(spin); U,V=U*c+V*s,V*c-U*s; o=np.asarray(o,float); return np.array([[o-U*h-V*h,o+U*h-V*h],[o-U*h+V*h,o+U*h+V*h]])
def toss(place,th,t0,x,y,z,d=.46,high=760.,come=(120.,-260.),lean=(-.27,0.),turns=.75,floor=0.,stay=False):
    """a flat thing (a coin) that comes down through the air and lands at t0. stay: from then on it lies there"""
    if stay:
        th.x,th.y,th.z=x,y,z; place.add(th); place.ticks.append(lambda t:setattr(th,'on',t>=t0))
    def net(t):
        k=(t-t0+d)/d
        if not 0<k<1: return None
        e=1-k*k; a=e*turns*2*math.pi; n=np.array([lean[0]*(1-e)+math.sin(a)*.9,lean[1]*(1-e)+.35*math.sin(a*.7),max(.12,abs(math.cos(a)))]); return disc((x+come[0]*e,y+come[1]*e,z+high*e),n,th.w/2)
    fl=Fly(th,net,soft=.8,floor=floor); place.fly.append(fl); return fl
def ball(d=92,col=GOLD,rough=.13,metal=1.,coat=0.,q=2.4,**k):
    R=d/2.; u=np.linspace(0,1,40); return turned(d,[(R*math.sin(a*math.pi/2),R+R*math.cos(a*math.pi/2)) for a in u],q,col,rough,metal,coat,**k)
def badge(d=150,col='#46633B',mark='#FFF6E6',q=3.,**k):
    """an enamel badge with a gold rim and a tick: solved"""
    R=d/2; t=turned(d,[(0,13),(R*.76,13),(R*.80,16),(R*.94,17),(R*.985,13),(R,6)],q,GOLD,.2,1.,**k); m=(np.clip((R*.79-t.R)*q+.5,0,1)*255).astype(np.uint8); kk=(m.astype(np.float32)/255)[...,None]; t.C=(t.C*(1-kk)+bgr8(col)*kk).astype(np.uint8); t.mat(m,.22,0.,0.,.8); p=skia.Path(); p.moveTo(R-d*.17,R+d*.01); p.lineTo(R-d*.045,R+d*.135); p.lineTo(R+d*.195,R-d*.145); o=skia.Path(); stroke('#FFFFFF',d*.092).getFillPath(p,o); t.solid(o,16.,2.5,'bevel',col=mark,rough=.3,coat=.4); return t
def earring(d=190,col='#E3B552',q=2.6,**k):
    """a flower of gold wire with drops"""
    t=Thing(d,d*1.9,q,**k); c=d/2; r=d*.36
    for i in range(8):
        a=i*math.pi/4; e=skia.Path(); e.addOval(skia.Rect.MakeXYWH(-d*.105,-d*.15,d*.21,d*.30)); o=xform(e,1,1,c+r*.86*math.sin(a),c-r*.86*math.cos(a),math.degrees(a)); n=xform(e,.62,.62,c+r*.86*math.sin(a),c-r*.86*math.cos(a),math.degrees(a)); t.solid(skia.Op(o,n,skia.PathOp.kDifference_PathOp),13,5,'round',col=col,rough=.2,metal=1.); t.solid(cpath(c+r*.90*math.sin(a),c-r*.90*math.cos(a),d*.036),13,5,'round',col=col,rough=.16,metal=1.)
    t.solid(cpath(c,c,d*.125),17,9,'round',col=col,rough=.18,metal=1.); [t.solid(cpath(c+d*.155*math.cos(i*math.pi/6),c+d*.155*math.sin(i*math.pi/6),d*.026),14,4,'round',col=col,rough=.16,metal=1.) for i in range(12)]
    for i,(dx,l) in enumerate(((-.24,.36),(-.12,.52),(0,.66),(.12,.52),(.24,.36))):
        y0=c+r*(1.02 if abs(dx)<.2 else .9); n=int(l*d/(d*.045))
        for j in range(n): t.solid(cpath(c+dx*d*(1+.10*j/n),y0+d*.08+j*d*.045,d*.0255),9,4,'round',col=col,rough=.2,metal=1.)
        t.solid(cpath(c+dx*d*1.1,y0+d*.08+l*d+d*.02,d*.056),15,7,'round',col=col,rough=.14,metal=1.)
    return t
# ---------------------------------------------------------------- what grows
def pot(d=640,col='#F4F0E8',soil='#3A281B',q=1.5,x=0.,y=0.,seed=3,level=150.,stripe=None):
    """a white pot on its saucer, full of soil -> saucer, pot. pot.top = how high the soil is"""
    R=d/2; sa=turned(d*1.36,[(0,12),(R*1.06,12),(R*1.13,16),(R*1.25,32),(R*1.30,37),(R*1.335,33),(R*1.36,14)],q,col,.24,0.,.7,x=x,y=y); D=d*1.10; t=turned(D,[(0,level),(R*.855,level),(R*.865,level+4),(R*.885,level+42),(R*.910,level+52),(R*.945,level+54),(R*.975,level+46),(R*.990,level+30),(R*1.045,level*.62),(R*1.075,level*.36),(R*1.10,12)],q,col,.24,0.,.8,x=x,y=y); n=t.ph; m=t.R<R*.868; c=D/2
    a,b=tex.cells(n,int(2600*(q/1.5)**2),seed); g=np.exp(-(a/(7.5*q))**2); f=tex.fb(n,sc=5,oc=5,seed=seed); f2=tex.fb(n,sc=46,oc=3,seed=seed+1); a2,_=tex.cells(n,300,seed+2); big=np.exp(-(a2/(15*q))**4)*(f2>.38); h=level-16+15*g*(.4+.9*f2)+22*f+13*big; edge=np.clip((R*.868-t.R)/26,0,1); t.H=np.where(m,h-9*(1-edge),t.H).astype(np.float32); s0=bgr8(soil).astype(np.float32); C=s0*(.50+.62*g*f2+.55*f+.25*big)[...,None]*(.72+.28*edge)[...,None]; t.C[m]=np.clip(C,0,255).astype(np.uint8)[m]; t.M[m]=(228,0,0,0); r=np.random.RandomState(seed)
    for _ in range(46):
        w=r.rand()**.6*R*.80; an=r.rand()*6.28; X,Y=c+w*math.cos(an),c+w*math.sin(an); z=3.2+6.5*r.rand()**2; pp=poly([(X+z*(1+.35*r.rand())*math.cos(v),Y+z*(1+.35*r.rand())*math.sin(v)) for v in np.linspace(0,6.28,8)[:-1]],True); mm=t.mask(pp)>127; t.H[mm]+=z*.9; t.C[mm]=bgr8('#E9E2D4')
    if stripe: s_=(t.R>R*.912)&(t.R<R*.972); t.C[s_]=bgr8(stripe); t.M[s_]=(46,255,0,0)
    t.top=float(level); t.rad=R*.85; t.mip=None; return sa,t
def leaf_art(L=430,w=210,col='#3F7A45',dark='#1F4A2A',rib='#A8C98A',q=1.5,seed=1,glow=.08):
    """one broad glossy leaf, foot at the top, tip at the bottom"""
    t=Thing(w,L,q); u=np.linspace(0,1,90); v_=np.clip((u-.13)/.87,0,1); wd=w*.96*(np.sin(np.pi*v_**.74)**.86)*(1-.10*v_); wd=np.maximum(wd,np.where(u<.2,w*.045,0)); wd[-1]=.6; m=t.mask(ribbon(np.c_[np.full(90,w/2),u*L],wd)); y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32); v=(x/t.pw-.5)*2; U=y/t.ph; f=tex.fb(t.ph,t.pw,sc=4,oc=4,seed=seed); a=np.abs(v)*w/2; s_=(U*L-a*.80-a*a/(w*2.6))/(L*.092); fr=np.abs(s_-np.round(s_))*L*.092; ve=np.exp(-(fr/2.2)**2)*np.clip(1-a/(w*.47),0,1)*(U>.14); r_=np.exp(-(a/(1.6+2.6*(1-U)))**2); pf=np.sin(np.clip(s_-np.floor(s_),0,1)*np.pi)
    c0,c1=bgr8(col).astype(np.float32),bgr8(dark).astype(np.float32); k=np.clip(.50*np.exp(-(U/.30)**2)+.36*(f-.30)+.16*np.abs(v),0,1); C=c0+(c1-c0)*k[...,None]; rb=bgr8(rib).astype(np.float32); C=C+(rb-C)*np.clip(.26*ve+.66*r_,0,1)[...,None]; t.C=np.clip(C,0,255).astype(np.uint8); t.A=m; t.H=(1.9*pf*(1-r_)-1.0*ve+2.2*r_+5.*(f-.5)).astype(np.float32); t.mat(None,.36,0.,glow,.30); return t
class Plant:
    """leaves (and coins) that grow out of a pot from t0 for d seconds. leaves: n"""
    def __init__(s,place,x,y,z,t0,d=1.2,n=21,L=455,w=205,seed=2,cols=(('#557A45','#2A4A2C'),('#476B40','#213E28'),('#86A65A','#4A7038')),wind=1.,early=None):
        r=np.random.RandomState(seed); s.t0,s.d,s.wind,s.early=t0,d,wind,early; A=[leaf_art(L,w,a,b,seed=i+1) for i,(a,b) in enumerate(cols)]; s.F=[]; G=2.39996; o=[]
        for i in range(n): q=i/(n-1); o.append(dict(az=i*G+r.randn()*.12,el=mix(20,74,q**.9)+r.randn()*4,bend=mix(40,58,1-q)+r.randn()*6,L=mix(1.0,.46,q**1.2)*(.90+.2*r.rand()),k0=(1-q)*.0+q*.42+r.rand()*.10,ph=r.rand()*6.3,r=mix(16,3,q),a=A[2 if q>.70 else (i+int(r.rand()*2))%2],q=q))
        for p in o: f=Fly(p['a'],s.net(p,x,y,z,L,w),soft=.9,floor=z*.55 if p['q']<.5 else z); place.fly.append(f); s.F.append(f)
        s.x,s.y,s.z,s.place,s.r=x,y,z,place,r
    def grow(s,t,k0): return ENTER(clamp((t-s.t0-k0*s.d)/(s.d*(1-k0*.55))))
    def net(s,p,x,y,z,L,w):
        def f(t):
            k=s.grow(t,p['k0'])
            if k<=.02: return None
            sw=s.wind*(.020*math.sin(t*1.25+p['ph'])+.012*math.sin(t*2.3+p['ph']*2)); az=p['az']+sw; e0=math.radians(mix(86,p['el'],smooth(k)))+sw*.6; bd=math.radians(p['bend'])*k; ln=L*p['L']*k; n=11; u=np.linspace(0,1,n); el=e0-bd*u; dr=np.cumsum(np.r_[0,np.cos((el[1:]+el[:-1])/2)])*ln/(n-1); dz=np.cumsum(np.r_[0,np.sin((el[1:]+el[:-1])/2)])*ln/(n-1); c,si=math.cos(az),math.sin(az); wd=w*p['L']**.6*min(1.,k*1.3); v=np.linspace(-.5,.5,5); X=x+c*(p['r']+dr)[:,None]-si*wd*v[None]; Y=y+si*(p['r']+dr)[:,None]+c*wd*v[None]; Z=z+dz[:,None]+np.abs(v)[None]*wd*.42*np.cos(el)[:,None]; return np.stack([X,Y,Z],-1)
        return f
    def coins(s,times,sym='$',d=150,ring=(.30,.78),R=430,z=230,seed=5):
        """gold coins that open between the leaves, one at each time"""
        r=np.random.RandomState(seed); C=coin(d,sym,q=2.2); n=len(times)
        for i,t0 in enumerate(times):
            a=i*2.39996+.7; rr_=R*mix(ring[0],ring[1],((i*.618)%1)); px,py,pz=s.x+rr_*math.cos(a),s.y+rr_*math.sin(a),s.z+z*(1.15-.55*rr_/R)+r.rand()*40; ta,te=math.radians(206)+(r.rand()-.5)*1.5,math.radians(9+12*r.rand()); ph=r.rand()*6.3
            def f(t,t0=t0,px=px,py=py,pz=pz,ta=ta,te=te,ph=ph):
                k=clamp((t-t0)/.42)
                if k<=0: return None
                g=1+2.2*(k-1)**3+1.2*(k-1)**2; sp=(1-ENTER(k))*2.6; e=te+.05*math.sin(t*1.6+ph)+sp; return disc((px+4*math.sin(t*1.25+ph),py+4*math.cos(t*1.1+ph),pz-60*(1-ENTER(k))),(math.sin(e)*math.cos(ta),math.sin(e)*math.sin(ta),math.cos(e)),d/2*max(.02,g))
            fl=Fly(C,f,soft=.9,floor=s.z+40); s.place.fly.append(fl); s.F.append(fl)
        return s

# ---------------------------------------------------------------- things of a small business
def tag(w=560,h=250,col='#F6E9D6',q=2.,seed=6,**k):
    """a paper label with a hole and a brass ring; writing goes from x=150"""
    t=Thing(w,h,q,**k); p=poly([(6,h*.30),(h*.30,6),(w-6,6),(w-6,h-6),(h*.30,h-6),(6,h*.70)],True); C,H_=tex.paper(w,h,q,col,seed,.35,1.6); m=t.solid(p,3.,1.2,'bevel',tex=C,rough=.85); t.H+=H_*(m>127); o,i=cpath(62,h/2,25),cpath(62,h/2,12.5); t.solid(skia.Op(o,i,skia.PathOp.kDifference_PathOp),7,4,'round',col=GOLD,rough=.22,metal=1.); ho=t.mask(i); t.C[ho>127]=(20,26,34); t.H[ho>127]=0
    def f(cv): cv.drawPath(poly([(20,h*.33),(h*.33,20),(w-20,20),(w-20,h-20),(h*.33,h-20),(20,h*.67)],True),stroke('#B9926A',2.,.55))
    t.draw(f,m); t.hole=(62,h/2); return t
def cord(pts,r=5.,col='#C9A06C',z=4.,q=1.6): """a string that already lies there"""; T=Thread(pts,-9.,.1,r=r,col=col,z=z,q=q); T.up(0.); T.t.up=None; return T.t
def parcel(w=430,h=330,top=130,col='#C99F70',tape='#E7C79C',label=None,q=1.5,seed=8,**k):
    """a cardboard box, taped, with a label"""
    t=Thing(w,h,q,**k); f=tex.fb(t.ph,t.pw,sc=4,oc=5,seed=seed); fl=tex.fb(t.ph,t.pw,sc=70,oc=2,seed=seed+1,ax=.3,ay=8.); m=t.solid(rrpath(2,2,w-4,h-4,9),top,15,'bevel',col=col,rough=.82); t.C=np.clip(t.C.astype(np.float32)*(.86+.22*f+.09*(fl-.5))[...,None],0,255).astype(np.uint8); t.H+=(1.2*(f-.5)+.5*fl)*(m>127)
    y=np.abs((np.arange(t.ph)/q-h/2))[:,None]; t.H-=4.*np.exp(-(y/2.2)**2)*(m>127); tp=t.mask(rrpath(2,h/2-29,w-4,58,2)); kk=(tp.astype(np.float32)/255*.80)[...,None]; t.C=(t.C*(1-kk)+bgr8(tape).astype(np.float32)*kk).astype(np.uint8); t.mat(tp,.24,0,0,.45); t.H+=.8*(tp>127)
    if label is not None:
        t.bit(rrpath(w*.56,h*.10,w*.36,h*.34,4),top+1.4,1.,'bevel',col='#FBF6EC',rough=.7); r=np.random.RandomState(seed)
        def g(cv):
            x0,y0,ww,hh=w*.56,h*.10,w*.36,h*.34; (text(cv,label,'hanken-grotesk-700',fit(label,'hanken-grotesk-700',26,ww-24),x0+12,y0+32,fill('#1E1712',.95),'l') if label else cv.drawRRect(rr(x0+12,y0+18,ww*.5,12,6),fill('#1E1712',.8))); X=x0+12
            while X<x0+ww-14: b=1.2+3.6*r.rand(); cv.drawRect(skia.Rect.MakeXYWH(X,y0+46,b,hh-58),fill('#1E1712',.92)); X+=b+1.4+3.*r.rand()
        t.draw(g,m)
    return t
def leafy(L=900,rot=0.,cols=('#4C6A40','#3C5836','#5D7A4A'),rib='#9DB27A',q=1.2,seed=1,n=21,wide=.40,**k):
    """a real palm leaf that lies on the table: every leaflet is its own"""
    r=np.random.RandomState(seed); W_,H_=L*(wide*2+.2),L*1.06; t=Thing(W_,H_,q,rot=rot,**k); cx=W_/2; sg=1 if seed%2 else -1; st=lambda s:np.array([cx+.09*L*(s**2)*sg,H_-8-s*L*.90]); t.H[:]=0; f=tex.fb(t.ph,t.pw,sc=6,oc=4,seed=seed)
    for i in range(n):
        s=.10+.90*(i/(n-1)); ln=L*wide*1.1*math.sin(math.pi*(.17+.76*s))**.8
        for sd in (-1,1):
            an=math.radians(mix(64,15,s**1.1)+r.randn()*3.); p0=st(min(1,s+.008*sd)); l=ln*(.92+.16*r.rand()); u=np.linspace(0,1,22); bx,by=sd*math.sin(an),-math.cos(an); P_=np.c_[p0[0]+bx*l*u,p0[1]+by*l*u+.17*l*u**2]; wd=L*.030*np.sin(np.pi*np.clip(u*.88+.07,0,1))**.7*(1-.25*s); wd[-1]=.5; b=ribbon(P_,wd); c_=cols[r.randint(3)]; t.bit(b,6+6*r.rand(),L*.012,'round',col=c_,rough=.34,coat=.18); t.draw_=None
            rb.append((P_[:-2],s)) if (rb:=t.__dict__.setdefault('ribs',[])) is not None else None
    def g(cv): [cv.drawPath(ribbon(p,np.linspace(2.4,.8,len(p))),fill(rib,.55)) for p,_ in t.ribs]
    A0=t.A.copy(); t.draw(g,t.A); t.C=np.clip(t.C.astype(np.float32)*(.80+.42*f)[...,None],0,255).astype(np.uint8); t.bit(ribbon(np.array([st(v) for v in np.linspace(0,1,40)]),np.linspace(L*.020,L*.005,40)),20,5,'round',col='#8C9C5C',rough=.4,coat=.1); t.mip=None; return t
class Maze:
    """a wooden labyrinth with a ball. n x n cells. way(): the ball's way through dead ends"""
    def __init__(s,n=7,cell=186,wall=30,border=64,seed=3,floor='#4E6144',wood_=('#E6CBA4','#C29C70'),q=1.15,x=0.,y=0.,rot=0.,high=66,start=(0,0),goal=None,marks=()):
        r=np.random.RandomState(seed); s.n,s.c,s.b=n,cell,border; W_=n*cell+2*border; s.W=W_; op=set(); seen={start}; st=[start]
        while st:
            i=len(st)-1 if r.rand()<.58 else r.randint(len(st)); a=st[i]; nb=[(a[0]+dx,a[1]+dy) for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)) if 0<=a[0]+dx<n and 0<=a[1]+dy<n and (a[0]+dx,a[1]+dy) not in seen]
            if not nb: st.pop(i); continue
            b=nb[r.randint(len(nb))]; op.add(frozenset((a,b))); seen.add(b); st.append(b)
        s.op=op; t=s.t=Thing(W_,W_,q,x,y,rot); C,H_,M=oak(*wood_,1536,seed+5); C=tex.cut(C,t.ph,t.pw); hw=tex.cut(H_,t.ph,t.pw)
        fr=t.solid(rrpath(0,0,W_,W_,26),high+16,9,'bevel',tex=C,rough=.42,coat=.10); t.H+=hw*1.2; m=t.mask(rrpath(border-wall/2+6,border-wall/2+6,n*cell+wall-12,n*cell+wall-12,8))>127; nn=tex.fb(t.ph,t.pw,sc=170,oc=2,seed=seed); f2=tex.fb(t.ph,t.pw,sc=5,oc=4,seed=seed+1); t.H[m]=(12+1.5*nn)[m]; t.C[m]=np.clip(bgr8(floor).astype(np.float32)*(.72+.34*nn+.24*f2)[...,None],0,255).astype(np.uint8)[m]; t.M[m]=(236,0,0,0); s.floor=12.
        P0=lambda i:border+i*cell; wl=skia.Path()
        def seg(x0,y0,x1,y1): wl.addRoundRect(skia.Rect.MakeLTRB(min(x0,x1)-wall/2,min(y0,y1)-wall/2,max(x0,x1)+wall/2,max(y0,y1)+wall/2),7,7)
        for i in range(n):
            for j in range(n):
                if i<n-1 and frozenset(((i,j),(i+1,j))) not in op: seg(P0(i+1),P0(j),P0(i+1),P0(j+1))
                if j<n-1 and frozenset(((i,j),(i,j+1))) not in op: seg(P0(i),P0(j+1),P0(i+1),P0(j+1))
        wm=t.mask(wl); C2=tex.cut(C.transpose(1,0,2),t.ph,t.pw); t.solid(wm,high,8,'bevel',tex=np.clip(C2.astype(np.float32)*1.03,0,255).astype(np.uint8),rough=.40,coat=.10); s.wm=wm; t.mip=None
        for c_,txt in marks:
            X,Y=s.xy(*c_); a=t.mask(tpath(txt,'playfair-display-700',cell*.60,X,Y+cell*.21,'c')); k_=(a.astype(np.float32)/255)[...,None]; t.C=(t.C*(1-k_)+bgr8(GOLD)*k_).astype(np.uint8); t.mat(a,.24,1.); t.H=np.where(a>127,14.5,t.H).astype(np.float32)
        s.goal=goal
        if goal:
            X,Y=s.xy(*goal); R_=cell*.33; t.bit(cpath(X,Y,R_),17,4,'bevel',col=GOLD,rough=.2,metal=1.); t.bit(cpath(X,Y,R_*.80),5,3,'bevel',col='#241A12',rough=.7)
    def back(s,x,y):
        """a point of the place -> a point of the board"""
        t=s.t; a=math.radians(-t.rot); X,Y=x-t.x,y-t.y; return X*math.cos(a)-Y*math.sin(a)+t.w/2,X*math.sin(a)+Y*math.cos(a)+t.h/2
    def xy(s,i,j): return s.b+(i+.5)*s.c,s.b+(j+.5)*s.c
    def way(s,*cells):
        """cells to visit one after another -> all the cells the ball rolls through, and where in the list the stops are"""
        o=[cells[0]]; st=[0]
        for a,b in zip(cells,cells[1:]):
            pr={a:None}; q=[a]
            while q:
                c=q.pop(0)
                if c==b: break
                for d in ((1,0),(-1,0),(0,1),(0,-1)):
                    e=(c[0]+d[0],c[1]+d[1])
                    if e not in pr and frozenset((c,e)) in s.op: pr[e]=c; q.append(e)
            p=[]; c=b
            while c is not None: p.append(c); c=pr[c]
            o+=p[::-1][1:]; st.append(len(o)-1)
        return o,st
    def ends(s): return [(i,j) for i in range(s.n) for j in range(s.n) if sum((i,j) in e for e in s.op)==1]
class Roll:
    """a ball that rolls along points; keys: [(time, index of the point)]"""
    def __init__(s,pts,keys): P_=np.array(pts,float); s.P=smoothway(P_,len(P_)*30); L=np.r_[0,np.cumsum(np.hypot(*np.diff(P_,axis=0).T))]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(s.P,axis=0).T))]; s.at=[int(np.argmin(np.hypot(*(s.P-p).T)+1e3*(np.abs(d/d[-1]-l/L[-1])>.12))) for p,l in zip(P_,L)]; s.d=d; s.K=[(t,d[s.at[i]]) for t,i in keys]; s.S=d[-1]
    def go(s,t):
        K=s.K
        if t<=K[0][0]: return K[0][1]
        for (a,u),(b,v) in zip(K,K[1:]):
            if t<b: k=(t-a)/(b-a); return u+(v-u)*(k*k*(3-2*k)*.72+.28*(1-(1-k)**2))
        return K[-1][1]
    def pos(s,t): q=s.go(t); return float(np.interp(q,s.d,s.P[:,0])),float(np.interp(q,s.d,s.P[:,1]))
class Trail:
    """the way a ball has rolled, left behind on a thing. A mark for Page()"""
    def __init__(s,th,roll,back,w=12.,col='#FFF3DF',k=.80,off=12.):
        """back: a point of the place -> a point of the thing (units)"""
        s.th,s.r,s.k=th,roll,k; s.t0,s.d=roll.K[0][0],roll.K[-1][0]-roll.K[0][0]; s.col=bgr8(col).astype(np.float32); P_=roll.P; dv=np.gradient(P_,axis=0); dv/=np.maximum(np.linalg.norm(dv,axis=1,keepdims=True),1e-6); o=np.c_[-dv[:,1],dv[:,0]]*off*np.clip(np.sin(roll.d/170.)[:,None]+.55,-1,1); Q=np.array([back(*p) for p in P_+o]); q=th.q; m=w*2+6; x0,y0=np.maximum(Q.min(0)-m,0); x1,y1=Q.max(0)+m; s.R=(slice(int(y0*q),int(min(th.ph,y1*q))),slice(int(x0*q),int(min(th.pw,x1*q)))); H_,W_=s.R[0].stop-s.R[0].start,s.R[1].stop-s.R[1].start; D=np.full((H_,W_),1e9,np.float32); a=np.zeros((H_,W_),np.uint8); pt=lambda p:(int((p[0]*q-s.R[1].start)*16),int((p[1]*q-s.R[0].start)*16))
        for i in range(len(Q)-2,-1,-1): cv2.line(D,pt(Q[i]),pt(Q[i+1]),float(roll.d[i]),int(w*q)+4,shift=4); cv2.line(a,pt(Q[i]),pt(Q[i+1]),255,int(max(1,w*q)),cv2.LINE_AA,4)
        n=tex.fb(H_,W_,sc=max(6,W_//16),oc=3,seed=5); s.A=cv2.GaussianBlur(a,(0,0),.9).astype(np.float32)/255*(.72+.5*n); s.D=D
    def prog(s,t): return s.r.go(t)/s.r.S
    def put(s,C,M,t):
        u=s.r.go(t)
        if u<=0: return
        g=np.clip(s.A*np.clip((u-30-s.D)/26,0,1)*s.k,0,1)[...,None]; C[s.R]=(C[s.R]*(1-g)+s.col*g+.5).astype(np.uint8)
# ---------------------------------------------------------------- a shop on a phone
def photo(things,col='#E8C9BE',w=360,h=330,zoom=.42,sun=(-.6,-.55,.60),tilt=0.,roll=0.,cy=0.,palm=None):
    """a small picture of real things on coloured paper, taken in the same sun"""
    S=Stage(Ground(np.zeros((64,64,3),np.uint8)+bgr8(col),np.zeros((64,64),np.float32),np.dstack([np.full((64,64),225,np.uint8)]+[np.zeros((64,64),np.uint8)]*3),1.),w*2,h*2); S.hmax=260; S.things=list(things); S.lamps=[dict(far=1,at=sun,col=lig('#FFF2E0')*1.75,size=.05,gobo=1)]; sk=lig('#DCE6EE'); S.env=(sk*.46,lig('#F3E3CC')*.4,[dict(d=(sun[0]*1.1,sun[1]*1.1,sun[2]*.9),w=.42,h=.6,soft=.05,col=lig('#FFF6E8')*2.6),dict(d=(-.1,.12,1.),w=.34,h=.34,soft=.55,col=lig('#FFF1DC')*.5),dict(d=(.6,.2,.95),w=.6,h=.5,soft=.45,col=sk*.5)]); S.gobo=palm
    o,d,D=S.shoot(Cam(0,cy,zoom*2,tilt,roll)); return cv2.resize(develop(o,d,D,0.,bl=.03,vig=.10),(w,h),interpolation=cv2.INTER_AREA)
def strap(L,w=150,col='#E8B9B0',q=1.5,**k):
    """a soft band of a watch"""
    t=Thing(w+4,L,q,**k); t.solid(rrpath(2,2,w,L-4,w*.42),16,12,'round',col=col,rough=.5,coat=.08); [t.solid(rrpath(w/2-9,L*.30+i*46,22,13,6),-7,4,'pit',keep=True) for i in range(int(L*.5/46))]; return t
def bottle(d=300,col='#B97F56',lid=GOLD,q=2.,**k):
    """a jar with a gold lid, from above"""
    R=d/2; return turned(d,[(0,170),(R*.62,170),(R*.66,164),(R*.68,130),(R*.70,112),(R*.88,104),(R*.98,84),(R,30)],q,col,.12,0.,1.,**k),turned(d*.70,[(0,176),(R*.52,176),(R*.60,170),(R*.655,150),(R*.70,120)],q,lid,.2,1.,**k)
class Shop:
    """a phone with an online shop. t: dict(open=…, tiles=[…], press=…, stuck=(time, share), done=(a,b)), words: dict(name, button, stuck, done), goods=[(picture, name, price)…]"""
    def __init__(s,t,words,goods,w=760,h=1420,q=1.15,paper='#FFF7EC',ink='#2A211A',a='#E3A59C',b='#4C6A40',body='#17181A',rim='#D8BFA2',**k):
        s.t,s.W,s.w,s.h,s.q=t,words,w,h,q; s.c=dict(paper=paper,ink=ink,a=a,b=b); s.th=phone(w,h,body,q,26,rim=rim,rough=.40,coat=.10,gloss=.25,**k); s.goods=[(img(np.dstack([cv2.resize(g,(int(330*q),int(300*q)),interpolation=cv2.INTER_AREA),np.full((int(300*q),int(330*q)),255,np.uint8)])),n,p) for g,n,p in goods]; s.key=None; s.th.early=True; s.th.up=s.up
    def share(s,t):
        T=s.t; a,k=T['stuck']; p=T['press']
        if t<p: return 0.
        if t<T['done'][0]: return k*ENTER(clamp((t-p)/(a-p)))
        return mix(k,1.,smooth(clamp((t-T['done'][0])/(T['done'][1]-T['done'][0]))))
    def up(s,t):
        T=s.t; key=None if (T['open']-.1<t<T['stuck'][0]+1.2 or T['done'][0]-.1<t<T['done'][1]+.9) else (t>T['open'],t>T['done'][0])
        if key is not None and key==s.key: return
        s.key=key; s.th.show(s.draw(t))
    def draw(s,t):
        w,h,q,c,T=s.w,s.h,s.q,s.c,s.t; a=np.zeros((int(h*q),int(w*q),4),np.uint8); sf,cv=on(a); cv.scale(a.shape[1]/w,a.shape[0]/h); cv.clear(C4(c['paper']).toColor()); ink=c['ink']; f1,f2='hanken-grotesk-700','playfair-display-700'
        # the goods
        for i,(g,n,pr) in enumerate(s.goods):
            k=ENTER(clamp((t-T['tiles'][i])/.42)); X,Y=34+(i%2)*356,476+(i//2)*392
            if k<=0: continue
            cv.save(); cv.translate(X+168,Y+190+(1-k)*46); z=.86+.14*k; cv.scale(z,z); cv.translate(-X-168,-Y-190); cv.drawRRect(rr(X,Y+6,336,376,30),fill('#7A5A40',.22*k,MaskFilter=bmask(11))); cv.drawRRect(rr(X,Y,336,376,30),fill('#FFFFFF',k)); cv.save(); cv.clipRRect(rr(X+10,Y+10,316,272,23),True); cv.drawImageRect(g,skia.Rect.MakeXYWH(X+3,Y-4,330,300),skia.SamplingOptions(skia.FilterMode.kLinear),skia.Paint(Alphaf=float(k))); cv.restore(); n and str(n).strip() and text(cv,n,f1,fit(str(n),f1,34,190),X+22,Y+344,fill(ink,.92*k),'l'); pr=str(pr or '').strip(); n=str(n or '').strip(); pw=tw(pr,f1,32)+30 if pr else 0; pr and (cv.drawRRect(rr(X+336-pw-14,Y+306,pw,52,26),fill(c['a'],.95*k)),text(cv,pr,f1,32,X+336-14-pw/2,Y+344,fill(ink,k),'c')); not pr and not n and [cv.drawRRect(rr(X+22,Y+312+j*24,150-60*j,11,5.5),fill(ink,.20*k)) for j in (0,1)]; cv.restore()
        # its name and the awning that comes down
        k0=ENTER(clamp((t-T['open']-.12)/.5)); text(cv,s.W['name'],f2,fit(s.W['name'],f2,88,w-90),w/2,428+(1-k0)*26,fill(ink,k0),'c')
        k=ENTER(clamp((t-T['open'])/.55)); dr=292*k; n=8; sw=w/n
        if k>0:
            pp=skia.Path(); pp.moveTo(0,-4); pp.lineTo(w,-4); pp.lineTo(w,dr); [pp.arcTo(skia.Rect.MakeXYWH((n-1-i)*sw,dr-sw/2,sw,sw),0,180,False) for i in range(n)]; pp.close(); cv.drawPath(xform(pp,1,1,0,14),fill('#6B4A34',.32,MaskFilter=bmask(13))); cv.save(); cv.clipPath(pp,True)
            for i in range(n): cv.drawRect(skia.Rect.MakeXYWH(i*sw,-4,sw+.6,dr+sw),fill(c['a'] if i%2==0 else '#FFFDF8')); cv.drawRect(skia.Rect.MakeXYWH(i*sw,-4,sw,dr+sw),skia.Paint(AntiAlias=True,Shader=lin((0,dr-sw*.9),(0,dr+sw*.5),[('#6B4A34',0.),('#6B4A34',.20)])))
            cv.drawRect(skia.Rect.MakeXYWH(0,0,w,dr+sw),skia.Paint(AntiAlias=True,Shader=lin((0,0),(0,dr),[('#FFFFFF',.22),('#FFFFFF',0.)]))); cv.restore()
        text(cv,'10:24',f1,36,56,66,fill(ink,.9),'l'); cv.drawRRect(rr(w-118,38,58,29,8),stroke(ink,3.4,.85)); cv.drawRRect(rr(w-112,44,38,17,4),fill(ink,.85)); cv.drawRRect(rr(w-57,47,5,12,2),fill(ink,.85))
        # the button that becomes a bar
        kb=ENTER(clamp((t-T['open']-.45)/.45)); X,Y,B,HB=34,1270,w-68,118; p=T['press']; ps=clamp((t-p+.12)/.12)*(1-clamp((t-p)/.22)); done=clamp((t-T['done'][1])/.22); st=clamp((t-T['stuck'][0])/.18)*(1-clamp((t-T['done'][0])/.15)); sh=math.sin((t-T['stuck'][0])*46)*7*math.exp(-(t-T['stuck'][0])*5.5) if t>T['stuck'][0] and t<T['done'][0] else 0.; z=(1-.045*ps)*(1+.05*math.sin(math.pi*clamp((t-T['done'][1])/.34)))
        cv.save(); cv.translate(w/2+sh,Y+HB/2+(1-kb)*60); cv.scale(z,z); cv.translate(-w/2,-Y-HB/2); base=c['b'] if t<p else '#E6DCCB'; R_=rr(X,Y,B,HB,HB/2); cv.drawRRect(rr(X,Y+9-6*ps,B,HB,HB/2),fill('#4A3524',.30*kb,MaskFilter=bmask(11))); cv.drawRRect(R_,fill(base,kb)); u=s.share(t)
        if t>=p:
            cv.save(); cv.clipRRect(R_,True); cb=cmix(c['b'],'#C4574A',st); cv.drawRect(skia.Rect.MakeXYWH(X,Y,B*u,HB),fill(cb)); lt=(t*1.1)%1.4-.2
            if not st and u<1: cv.drawRect(skia.Rect.MakeXYWH(X+B*u*lt-60,Y,120,HB),skia.Paint(AntiAlias=True,Shader=lin((X+B*u*lt-60,0),(X+B*u*lt+60,0),[('#FFFFFF',0.),('#FFFFFF',.28),('#FFFFFF',0.)])))
            cv.restore()
        def lab(txt,al,col,ic):
            if al<=0: return
            z=54; tw_=tw(txt,f1,z); x0=w/2-tw_/2+(38 if ic else 0); text(cv,txt,f1,z,x0,Y+HB/2+19,fill(col,al*kb),'l')
            if ic=='up': x,y=x0-54,Y+HB/2; P_=skia.Path(); P_.moveTo(x,y+22); P_.lineTo(x,y-22); P_.moveTo(x-17,y-5); P_.lineTo(x,y-22); P_.lineTo(x+17,y-5); cv.drawPath(P_,stroke(col,7.5,al*kb))
            if ic=='ok': x,y=x0-56,Y+HB/2; P_=skia.Path(); P_.moveTo(x-20,y+1); P_.lineTo(x-5,y+17); P_.lineTo(x+23,y-17); cv.drawPath(trim(P_,0,max(.02,done)),stroke(col,9,al*kb))
        g=clamp((t-p)/.16); lab(s.W['button'],1-g,'#FFFDF6','up')
        for side,col in ((True,'#FFFDF6'),(False,ink)): cv.save(); cv.clipRect(skia.Rect.MakeLTRB(X,Y-4,X+B*u,Y+HB+4) if side else skia.Rect.MakeLTRB(X+B*u,Y-4,X+B,Y+HB+4),True); lab('%d%%'%round(100*u),g*clamp(1-st*2.2)*(1-done),col,None); lab(s.W['stuck'],clamp(st*2-1),col,None); cv.restore()
        lab(s.W['done'],done,'#FFFDF6','ok'); cv.restore(); sf.flushAndSubmit(); return a[...,:3].copy()
class Bar:
    """the bar of a video as a real thing: a brass groove in dark wood, a gold ball that rolls with the time. share(t): 0..1"""
    def __init__(s,place,share,x=0.,y=0.,L=1010.,rot=0.,col='#33261D',a='0:00',b='0:20',ticks=20,done=None,q=1.6,ball_=84):
        w,h=L+250,214; t=s.t=Thing(w,h,q,x,y,rot); s.L,s.share,s.done,s.place=L,share,done,place; C,H_,_=tex.wood(col,'#1A120C',seed=21,gloss=.3); C=tex.cut(C.transpose(1,0,2),t.ph,t.pw); t.solid(rrpath(2,2,w-4,h-4,44),30,9,'bevel',tex=C,rough=.36,coat=.12); t.H+=tex.cut(H_.T,t.ph,t.pw)*.8; s.x0,s.y0=86.,h/2-16; g=54
        t.solid(rrpath(s.x0-g/2-7,s.y0-g/2-7,L+g+14,g+14,g),33,4,'bevel',col=GOLD,rough=.24,metal=1.); sl=rrpath(s.x0-g/2,s.y0-g/2,L+g,g,g/2); s.m=t.mask(sl); t.solid(s.m,10,8,'bevel',col='#17100B',rough=.5)
        yy=np.abs((np.arange(t.ph)+.5)/q-s.y0)[:,None]; t.H=np.where(s.m>127,10+20*np.clip(yy/(g/2),0,1)**2.2,t.H).astype(np.float32)
        s.yy=np.repeat(yy,t.pw,1).astype(np.float32)
        def f(cv):
            for i in range(ticks+1): X=s.x0+L*i/ticks; cv.drawLine(X,s.y0+52,X,s.y0+(70 if i%5==0 else 62),stroke('#E2BE76',3.2 if i%5==0 else 1.8,.95 if i%5==0 else .6))
            text(cv,a,'hanken-grotesk-700',38,s.x0-22,s.y0+108,fill('#EFD39A',.95),'l'); text(cv,b,'hanken-grotesk-700',38,s.x0+L+22,s.y0+108,fill('#EFD39A',.95),'r')
        t.draw(f,t.mask(rrpath(6,s.y0+44,w-12,h-s.y0-50,20))); s.cx=s.x0+L+92; o,i=cpath(s.cx,s.y0,42),cpath(s.cx,s.y0,34); t.solid(skia.Op(o,i,skia.PathOp.kDifference_PathOp),35,3,'bevel',col=GOLD,rough=.22,metal=1.); t.solid(i,24,3,'bevel',col='#211710',rough=.45)
        ck=skia.Path(); [getattr(ck,n_)(s.cx+a_,s.y0+b_) for n_,a_,b_ in (('moveTo',-15,1),('lineTo',-4,13),('lineTo',17,-12))]; pa=skia.Path(); stroke('#FFFFFF',8.5).getFillPath(ck,pa); s.ck=t.mask(pa); s.disc=t.mask(i); s.C0,s.M0,s.H0=t.C.copy(),t.M.copy(),t.H.copy(); k=(s.ck>127); s.C0[k]=bgr8('#6E563A'); s.H0[k]=20; t.up=s.up; s.k=None; s.ball=orb(place,lambda tm:(*t.at(s.x0+L*share(tm),s.y0),t.z+13),ball_,floor=t.z+26); place.add(t)
    def up(s,t):
        u=s.share(t); d=0. if s.done is None else smooth(clamp((t-s.done)/.30)); key=(round(u,4),round(d,3))
        if key==s.k: return
        s.k=key; T=s.t; q=T.q; C,M,H=s.C0.copy(),s.M0.copy(),s.H0.copy(); X=int((s.x0+s.L*u)*q); m=s.m[:,:X]>127; C[:,:X][m]=bgr8('#EDB94E'); M[:,:X][m]=(58,225,16,0); H[:,:X][m]=(12+17*np.sqrt(np.clip(1-(s.yy[:,:X][m]/27.)**2,0,1)))
        if d>0: k=(s.disc>127); C[k]=(C[k]*(1-d)+bgr8('#F6CD68')*d).astype(np.uint8); M[k]=(60,int(255*d),int(80*d),0); H[k]=H[k]*(1-d)+36*d; k=(s.ck>127); C[k]=bgr8('#2A1D12') if d>.5 else C[k]; M[k]=(120,0,0,0); H[k]=30
        T.C,T.M,T.H=C,M,H; T.mip=None
class DoorSign:
    """the sign on a shop door: at t0 it turns over"""
    def __init__(s,place,front,back,t0,x=0.,y=0.,w=860,h=350,rot=0.,cols=('#B9503F','#46633B'),d=.62,q=1.7,z=2.,lift=250.,nail=(0.,-330.)):
        s.p,s.t0,s.d,s.x,s.y,s.rot,s.w,s.h,s.z,s.lift=place,t0,d,x,y,rot,w,h,z,lift; s.T=[]
        for txt,c in ((front,cols[0]),(back,cols[1])):
            t=Thing(w,h,q,x,y,rot,z); f=tex.fb(t.ph,t.pw,sc=5,oc=4,seed=len(s.T)+4); m=t.solid(rrpath(2,2,w-4,h-4,40),17,9,'bevel',col=c,rough=.26,coat=.55); t.C=np.clip(t.C.astype(np.float32)*(.90+.18*f)[...,None],0,255).astype(np.uint8); o,i=rrpath(20,20,w-40,h-40,27),rrpath(27,27,w-54,h-54,22); t.solid(skia.Op(o,i,skia.PathOp.kDifference_PathOp),18.6,1.,'bevel',col=GOLD,rough=.25,metal=1.); z_=fit(txt,'bricolage-grotesque-800',250,w-150,.03); t.solid(tpath(txt,'bricolage-grotesque-800',z_,w/2,h/2+z_*.355,'c',.03),21.,3.,'bevel',col='#FFF6E6',rough=.30,coat=.5)
            for X in (w*.13,w*.87): o,i=cpath(X,52,17),cpath(X,52,8.5); t.solid(skia.Op(o,i,skia.PathOp.kDifference_PathOp),22,3,'round',col=GOLD,rough=.2,metal=1.); mm=t.mask(i)>127; t.C[mm]=(16,22,28); t.H[mm]=2; t.M[mm]=(220,0,0,0)
            t.mip=None; s.T.append(t); place.add(t)
        a=math.radians(rot); W_=lambda u,v:(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)); n=W_(*nail); L_=[cord([W_(sg*w*.37,52-h/2),W_(sg*w*.24,(52-h/2+nail[1])*.52+8),n],r=5.,col='#8C6A48',z=13.) for sg in (-1,1)]; place.add(*L_); pin(place,*n,-9.,GOLD,26,4.)
        s.F=[Fly(s.T[i],s.net(i),soft=.8,floor=0.) for i in (0,1)]; place.fly+=s.F; place.ticks.append(s.tick)
    def ang(s,t): k=clamp((t-s.t0)/s.d); k=k*k*(3-2*k); return math.pi*k+(.10*math.sin(math.pi*clamp((t-s.t0-s.d)/.22))*0)
    def tick(s,t): s.T[0].on=t<=s.t0; s.T[1].on=t>=s.t0+s.d
    def net(s,i):
        def f(t):
            if not s.t0<t<s.t0+s.d: return None
            th=s.ang(t); O=s.p.cam(t).geo(s.p.W,s.p.H)[0]; a=math.radians(s.rot); n_=np.array([math.sin(a)*math.sin(th),-math.cos(a)*math.sin(th),math.cos(th)])
            if (float(n_@(O-np.array([s.x,s.y,s.z+17+s.lift*math.sin(th)])))>0)!=(i==0): return None      # the side that the camera sees
            e=th if i==0 else th-math.pi; a=math.radians(s.rot); up_=s.lift*math.sin(th); v,u=np.mgrid[-.5:.5:5j,-.5:.5:5j]; Y=v*s.h*math.cos(e); Z=s.z+17+up_+v*s.h*math.sin(e)*(1 if i==0 else 1)+abs(s.h/2*math.sin(e))*.35; X=u*s.w; return np.stack([s.x+X*math.cos(a)-Y*math.sin(a),s.y+X*math.sin(a)+Y*math.cos(a),Z],-1)
        return f
