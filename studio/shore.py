"""The edge of the sea from above: sand, a wave that comes and goes, foam, water that gets deeper. Things that lie there (Thing) become wet, are covered, and are left behind.
S=Place(F,beach()); S.after=Shore(edge,reach=f(t)); units as in Place. edge(X,Y) -> how far a place lies inland of the middle line of the water (units, minus = in the sea), and how far along the coast."""
from .sand import *
def caustic(n=512,t=0.,it=5,k=8.,m=96):
    """light on the ground under moving water, a tile that repeats without a seam, 0..1"""
    a=_caustic(n,t,it,k,m); f=np.linspace(0,1,m,dtype=np.float32); f=f*f*(3-2*f); b=a[:,:n].copy(); b[:,:m]=a[:,:m]*f+a[:,n:n+m]*(1-f); c=b[:n].copy(); c[:m]=b[:m]*f[:,None]+b[n:n+m]*(1-f[:,None]); return c
def _caustic(n,t,it,k,m):
    y,x=np.mgrid[0:n+m,0:n+m].astype(np.float32)*(2*math.pi/n); px,py=x-250.,y-250.; ix,iy=px.copy(),py.copy(); c=np.ones_like(x)
    for q in range(it):
        a=t*(1-3.5/(q+1)); ix,iy=px+np.cos(a-ix)+np.sin(a+iy),py+np.sin(a-iy)+np.cos(a+ix); c+=1/np.hypot(px/(np.sin(ix+a)/.005+1e-6),py/(np.cos(iy+a)/.005+1e-6)+0.)
    c=1.17-(c/it)**1.4; return np.clip(np.abs(c)**k,0,1).astype(np.float32)
@tex.keep
def _beach(col='#D9BC8C',seed=4,n=2048):
    """dry sand: grains, small shells, soft waves left by water and wind"""
    f=lambda sc,oc,k,**q:tex.fb(n,sc=sc,oc=oc,seed=seed+k,**q); big=f(3,3,0); mid=f(14,4,1); g=f(420,2,2); g2=f(150,3,3); rp=f(26,3,9,ax=2.6,ay=.8); fi=cv2.GaussianBlur(np.random.RandomState(seed+30).randn(n,n).astype(np.float32),(0,0),.8)*1.7; h=15.*(big-.5)+5.*(mid-.5)+.55*fi+.8*(g-.5)+.7*(g2-.5)+2.2*(rp-.5)+9.
    r=np.random.RandomState(seed); P=lambda p,s:cv2.GaussianBlur((r.rand(n,n)>1-p).astype(np.float32),(0,0),s)*(6.3*s*s); wh,dk=P(.0011,.7),P(.0028,.62); k=.965+.045*fi+.11*(g-.5)+.07*(g2-.5)+.10*(mid-.5)+.07*(big-.5)+wh*.30-dk*.38; hue=(f(5,4,7)-.5)[...,None]*np.float32([-26,-4,14]); C=np.clip(bgr8(col).astype(np.float32)*k[...,None]+hue,0,255).astype(np.uint8); h+=wh*.8+dk*.5; M=np.zeros((n,n,4),np.uint8); M[...,0]=np.clip(232-60*wh,60,255); return C,h.astype(np.float32),M
def beach(col='#D9BC8C',seed=4): return Ground(*_beach(col,seed),1.)
@tex.keep
def _foam(seed=5,n=1024):
    """fields of foam: 1 where the walls between the bubbles stand, 0 in the middle of a hole; three sizes and the finest bubbles"""
    o=[]; q=tex.fb(n,sc=5,oc=4,seed=seed+9)-.5; q2=tex.fb(n,sc=5,oc=4,seed=seed+10)-.5; y,x=np.mgrid[0:n,0:n].astype(np.float32)
    for i,(k,w) in enumerate(((190,70.),(900,34.),(5200,14.))):
        a,b=tex.cells(n,k,seed+i); s=n/math.sqrt(k); r=np.clip(1-(b-a)/(s*.95),0,1); r=.62*r**1.5+.38*np.clip(a/(s*.72),0,1)**2; o.append(cv2.remap(r.astype(np.float32),(x+q*w*2)%n,(y+q2*w*2)%n,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP))
    g=.50*o[0]+.31*o[1]+.19*o[2]+.02*tex.fb(n,sc=60,oc=3,seed=seed+21); i=np.argsort(g.ravel()); e=np.empty(g.size,np.float32); e[i]=np.linspace(0,1,g.size,dtype=np.float32); r=np.random.RandomState(seed); fine=np.zeros((n,n),np.float32)
    for k,w in ((9000,1.),(26000,.7)): a,b=tex.cells(n,k,seed+30+k%7); fine+=w*np.clip(a/(n/math.sqrt(k)*.7),0,1)
    return e.reshape(n,n),cv2.GaussianBlur(fine/1.7,(0,0),.6)
def line_edge(px,py,deg,bend=90.,seed=3,size=2600.):
    """a coast that runs through (px,py); deg = direction inland (0 = to the right, 90 = down)"""
    a=math.radians(deg); nx,ny=math.cos(a),math.sin(a); N=tex.fb(8,1024,sc=3,oc=4,seed=seed)[0] if False else tex.fb(1024,sc=4,oc=4,seed=seed)[0]
    def f(X,Y): u=-(X-px)*ny+(Y-py)*nx; s=(X-px)*nx+(Y-py)*ny; q=cv2.remap(N[None].repeat(3,0),((u/size*1024)%1023).astype(np.float32),np.ones_like(u),cv2.INTER_LINEAR); return s-(q-.5)*2*bend,u
    return f
class Shore:
    """reach(t): how far the edge of the water has run inland (units). surge(t): 0..1 how much it foams. old: further lines that earlier waves have left: [(reach,seed)]"""
    def __init__(s,edge,reach,surge=None,slope=.13,lobe=46.,foam=1.,sea=('#74E6E2','#17A7C2','#0B5F93'),clear=(46.,300.,380.),seed=2,past=16.,old=(),caus=1.,dry=7.,free=False,rise=0.,shelf=0.,low=1.,pool=1.,belts=((560.,.62,150.),(1150.,.8,210.)),wetcol=(.70,.61,.52),swell=1.,scale=1.):
        s.e,s.r,s.sl,s.lb,s.fk,s.clear,s.past,s.old,s.ck,s.dry,s.belts,s.wc,s.sw,s.sc,s.free,s.rise,s.shelf,s.low,s.pool=edge,reach,slope,lobe,foam,np.float32(clear[::-1]),past,old,caus,dry,belts,np.float32(wetcol[::-1]),swell,scale,free,rise,shelf,low,pool; s.wakes=None; s.words=None; s.late=[]; s.lift=12.; s.sg=surge or (lambda t:.6); s.sea=[bgr8(c).astype(np.float32) for c in sea]; s.F,s.B=_foam(5); s.N=tex.fb(1024,sc=5,oc=5,seed=seed); s.W=tex.fb(1024,sc=9,oc=5,seed=seed+1); s.k=None; s.seed=seed
    def lobes(s,u,i=0.):
        """round tongues of water, sharp towards the sea"""
        L=300.*s.sc; a=u/L+i*1.7; q=.55*np.abs(np.sin(a*1.3+.6*np.sin(a*.7+i)))**.75+.30*np.abs(np.sin(a*3.1+1.1*np.sin(a*1.1+2*i)+i))**.8+.15*np.abs(np.sin(a*7.3+i*3+np.sin(a*2.3)))**.8; return (q-.45)*2*s.lb
    def __call__(s,hh,c,m,x0,y0,p,t):
        h,w=hh.shape; X=((np.arange(w,dtype=np.float32))/p+x0)[None].repeat(h,0); Y=((np.arange(h,dtype=np.float32))/p+y0)[:,None].repeat(w,1); S,U=s.e(X,Y); S=S.astype(np.float32); U=U.astype(np.float32); sc=s.sc
        tl=lambda N,x,y,o=0.:cv2.remap(N,(x%1024).astype(np.float32),(y%1024).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        wob=(tl(s.N,U*.55/sc,S*.55/sc+t*6)-.5)*2*34*sc; lob=s.lobes(U)+wob; R=s.r(t); E=R+lob; a=E-S      # a > 0: under water
        ts=np.linspace(0,s.past,220); rs=np.array([s.r(t-q) for q in ts]); g=np.linspace(-1600*sc,1600*sc,900); tau=np.array([ts[np.argmax(rs>=v)] if (rs>=v).any() else 99. for v in g],np.float32); T=cv2.remap(tau[None].repeat(3,0),(((S-lob)+1600*sc)/(3200*sc)*899).astype(np.float32),np.ones_like(S),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); wet=np.exp(-np.maximum(T-.2,0)/s.dry)*(a<=0)+(a>0); film=np.exp(-np.maximum(T,0)/1.1)*(a<=0)
        if s.rise>0: k_=np.clip(np.maximum(S,0)/s.rise,0,1); hh=6*p*sc+(hh-6*p*sc)*k_*k_*(3-2*k_)*s.low
        base=hh/p; soft=cv2.GaussianBlur(hh,(0,0),max(.8,2.4*p)); hh=hh*(1-.55*wet)+soft*.55*wet
        col=c.astype(np.float32); uw=np.clip((a-6*sc)/(70*sc),0,1)[...,None]; wf=s.wc*(1-uw)+np.float32([.92,.90,.84])*uw; wc=col*(1-(1-wf)*wet[...,None]); wc*=(1+.05*(tl(s.W,X*.6,Y*.6)-.5)*2*wet)[...,None]
        # depth of the water over what lies there
        lv=s.sl*np.maximum(-S,0)*(1+s.shelf*np.clip(-S/(700*sc)-.4,0,3))+3.2*sc*(1-np.exp(-np.maximum(a,0)/(46*sc)))+s.sl*.35*np.maximum(R,0)*np.clip(a/(300*sc),0,1); D=np.maximum(lv+s.sw*2.6*(tl(s.N,U*1.1/sc-t*22,S*1.1/sc+t*40)-.5)*2*np.clip(a/(160*sc),0,1)*3-np.maximum(hh/p-9.,0)*.9,0)*(a>0)
        sl=tl(s.N,X*1.7/sc+t*26,Y*1.7/sc-t*17)-tl(s.N,X*1.7/sc+t*26+5,Y*1.7/sc-t*17+3); off=np.clip(D,0,60)*sl*14*p
        if D.max()>1: jj,ii=np.mgrid[0:h,0:w].astype(np.float32); wc=cv2.remap(wc.astype(np.float32),(ii+off).astype(np.float32),(jj+off*.7).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        q4=cv2.resize(np.minimum(hh,12.5*p),(max(2,w//4),max(2,h//4)),interpolation=cv2.INTER_AREA); lv2=cv2.resize(cv2.GaussianBlur(q4,(0,0),max(1.,9*p)),(w,h)); dp_=np.clip((lv2-hh)/p/max(.4,s.low)-2.2,0,8)/8*(a<=0)*(1-.55*wet); wc=wc*(1-dp_[...,None]*np.float32([.60,.52,.44]))
        if s.pool>0 and (a<=0).any():
            Pd=np.clip((lv2-hh)/p-3.2,0,9)*np.exp(-np.maximum(T-.3,0)/7.)*(a<=0)*s.pool; pk=np.clip(Pd/2.2,0,1)[...,None]; wc=wc*(1-pk*.62)+np.float32([214,206,176])*pk*.62; s.pk=pk[...,0]; hh=np.where(Pd>.4,cv2.GaussianBlur(hh+Pd*p,(0,0),1.6),hh)
        else: s.pk=np.zeros_like(S)
        ca=caustic(512,t*.55+3.); cu=cv2.remap(ca,((X*1.15/sc+D*.5)%512).astype(np.float32),((Y*1.15/sc)%512).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); ck=np.clip(D/9.,0,1)*np.exp(-D/115.)*s.ck; wc=wc*(1+(1.05*cu-.14)*ck)[...,None]
        Tr=np.exp(-D[...,None]/s.clear); k=np.clip(D/95.,0,1)[...,None]; k2=np.clip((D-80)/150.,0,1)[...,None]; sea=(s.sea[0]*(1-k)+s.sea[1]*k)*(1-k2)+s.sea[2]*k2; sea=sea*(1+.16*(tl(s.N,X*.35/sc+t*9,Y*.35/sc)-.5)*2)[...,None]; wc=wc*Tr+sea*(1-Tr)
        # foam: d = how much of the place it covers
        v=S-R*.86; q=tl(s.N,U*.4/sc,v*.4/sc+t*3)-.5; fu,fv=((U/sc+q*170)*1.05,(v/sc)*.80) if not s.free else ((X/sc+q*170)*1.05,(Y/sc+R*.8)*1.05); G=cv2.remap(s.F,((fu)%1024).astype(np.float32),((fv+t*5)%1024).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        sg=s.sg(t); aa=np.maximum(a,0)/sc; lo=tl(s.W,U*.22/sc+90,v*.5/sc) if not s.free else tl(s.W,X*.30/sc+90,Y*.30/sc); lo=np.clip((lo-.30)*2.4,.12,1.25); d=np.maximum(np.exp(-aa/(5+9*sg)),(.34+.34*sg)*np.exp(-aa/(120+210*sg))*lo)*(a>0)
        for b,kb,wb in s.belts: bb=(aa-b*(1.02-.42*sg))/wb; lz=np.exp(-np.where(bb<0,bb*bb*7,bb*bb)); d=np.maximum(d,kb*lz*np.clip(((tl(s.W,U*.30/sc+b,v*.30/sc) if not s.free else tl(s.W,X*.3/sc+b,Y*.3/sc))-.22)*2.6,.05,1.2)*(a>0))
        if s.words:
            wk=np.zeros((h,w,4),np.uint8); sf_,cv=on(wk); cv.scale(p,p); cv.translate(-x0,-y0); s.words(cv,t); sf_.flushAndSubmit(); wk=cv2.GaussianBlur(wk[...,3],(0,0),max(.5,1.1*p)).astype(np.float32)/255; d=np.maximum(d*(1-.9*cv2.GaussianBlur(wk,(0,0),6*p)),wk*(a>0))
        if s.wakes:
            wk=np.zeros((h,w,4),np.uint8); sf_,cv=on(wk); cv.scale(p,p); cv.translate(-x0,-y0)
            for pts,w0,gr,k_ in s.wakes(t):
                pts=np.asarray(pts,float); n_=len(pts)
                if n_<3: continue
                L_=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; f_=np.clip(L_/max(1.,L_[-1]),0,1); al=(1-f_)**1.15*k_
                for i in range(0,n_-1): c_=stroke('#FFFFFF',w0+gr*L_[i],float(al[i]),cap='round'); cv.drawLine(float(pts[i,0]),float(pts[i,1]),float(pts[i+1,0]),float(pts[i+1,1]),c_)
            sf_.flushAndSubmit(); wk=cv2.GaussianBlur(wk[...,3],(0,0),max(.6,1.4*p)).astype(np.float32)/255; d=np.maximum(d,wk*(a>0))
        d*=s.fk; Fm=np.clip((G-(1-d))/.055+.5,0,1)*np.clip(d*8,0,1); Fm=np.maximum(Fm,np.clip(1.2-aa/(2.4+3*sg),0,1)*(a>0)*min(1.,s.fk)); bub=cv2.remap(s.B,((fu*1.3)%1024).astype(np.float32),((fv*1.6)%1024).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); milk=(np.clip(d,0,1)*.42*(a>0))[...,None]; wc=wc*(1-milk)+np.float32([238,240,226])*milk
        # what is left on the sand after the water has gone: a few bubbles that burst, a thin bright line where it turned back
        lf=np.clip((G-.90-T*.03)/.06,0,1)*film*.7*(a<=0); Fm=np.maximum(Fm,lf); ln=np.zeros_like(S)
        for rr_,i in s.old: ln=np.maximum(ln,np.exp(-((S-rr_-s.lobes(U,i)-wob*.6)/(2.6*sc))**2)*(.30+.7*tl(s.W,U*.9/sc+40*i,S*.02+9*i)))
        ln*=(1-np.clip(wet*1.4,0,1))*(base<21.); wc=wc*(1-ln[...,None]*.22)+np.float32([214,232,240])*ln[...,None]*.30; hh=hh+ln*2.2*p
        hf=(3.6*Fm*(.45+.55*G)+.9*(bub-.5)*Fm)*p*sc**.5; top=lv*p*.0; hh=np.where(a>0,soft*.25+hh*.0+6*p+(tl(s.N,X*1.3/sc-t*30,Y*1.3/sc+t*22)-.5)*9*p*s.sw*np.clip(D/14,0.12,1),hh); hh=np.where((a>0)&(D<=.0),base*p,hh)+hf
        fk=Fm[...,None]; wc=wc*(1-fk*.97)+(np.float32([252,252,250])*(.93+.09*bub[...,None]))*fk*.97
        r=m[...,0].astype(np.float32); r=r*(1-wet*.62)*(1-film*.6); r=np.where(a>0,16+D*0,r)*(1-s.pk*.9); r=r*(1-Fm)+150*Fm; co=np.maximum(np.maximum(m[...,3],np.where(a>0,235,220*film+90*wet)),235*s.pk)*(1-Fm); m=m.copy(); m[...,0]=np.clip(r,8,255); m[...,3]=np.clip(co,0,255); m[...,1]=(m[...,1]*(1-Fm)).astype(np.uint8); s.a=a; s.p=(x0,y0,p); hh=(hh+s.lift*p).astype(np.float32); c=np.clip(wc,0,255).astype(np.uint8)
        for q in s.late:
            if q.up: q.up(t)
            if q.on and q.al>0: lay(q,hh,c,m,x0,y0,p,s.lift)
        return hh,c,m
class Chart:
    """a piece of the real earth laid out as a beach: the land is sand with its mountains, the sea is the sea. over=(lon,lat) of the middle, k = units per degree, turn = degrees by which north leans to the left"""
    def __init__(s,over,k=26.,turn=0.,w=1500.,h=2400.,smooth=1.1,tall=34.):
        s.o,s.k,s.a,s.w,s.h=over,k,math.radians(turn),w,h; from .earth import coastlines,maps; s.c=math.cos(math.radians(over[1])); a=np.zeros((int(h),int(w),4),np.uint8); sf,cv=on(a); P=skia.Path()
        for r in coastlines('10m'):
            r=np.asarray(r).copy(); j=np.diff(r[:,0]); r[1:,0]-=360*np.cumsum(np.round(j/360))
            for g in (-360,0,360):
                if r[:,0].min()+g>over[0]+75 or r[:,0].max()+g<over[0]-75: continue
                q=np.stack(s.at(r[:,0]+g,r[:,1]),1)+[w/2,h/2]
                if (q[:,0]<-50).all() or (q[:,0]>w+50).all() or (q[:,1]<-50).all() or (q[:,1]>h+50).all(): continue
                P.addPoly([skia.Point(float(x),float(y)) for x,y in q],True)
        P.setFillType(skia.PathFillType.kEvenOdd); cv.drawPath(P,fill('#FFFFFF')); sf.flushAndSubmit(); m=cv2.GaussianBlur(a[...,3].astype(np.float32)/255,(0,0),smooth); b=(m>.5).astype(np.uint8); n,lb,st,_=cv2.connectedComponentsWithStats(b)
        for i in range(1,n):
            if st[i,4]<26: b[lb==i]=0
        d=cv2.distanceTransform(b,cv2.DIST_L2,5)-cv2.distanceTransform(1-b,cv2.DIST_L2,5); s.S=cv2.GaussianBlur(d.astype(np.float32),(0,0),1.2); M=maps(24); Y,X=np.mgrid[0:int(h),0:int(w)].astype(np.float32); lo,la=s.back(X-w/2,Y-h/2); H_=cv2.remap(M['hh'].astype(np.float32),((lo+180)*24-.5).astype(np.float32),((90-la)*24-.5).astype(np.float32),cv2.INTER_CUBIC); H_=cv2.GaussianBlur(H_,(0,0),1.7); s.H=np.clip(H_/255.,0,1)**.8*tall*np.clip(s.S/14.,0,1)
    def at(s,lon,lat): e=(np.asarray(lon,float)-s.o[0])*s.c; n=np.asarray(lat,float)-s.o[1]; return (e*math.cos(s.a)-n*math.sin(s.a))*s.k,-(e*math.sin(s.a)+n*math.cos(s.a))*s.k
    def back(s,x,y): x,y=x/s.k,-y/s.k; e=x*math.cos(s.a)+y*math.sin(s.a); n=-x*math.sin(s.a)+y*math.cos(s.a); return s.o[0]+e/s.c,s.o[1]+n
    def edge(s):
        def f(X,Y): return cv2.remap(s.S,(X+s.w/2).astype(np.float32),(Y+s.h/2).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),(X*.8+Y*.6).astype(np.float32)
        return f
    def ground(s): t=Thing(s.w,s.h,1.); t.A[:]=255; t.H=s.H.astype(np.float32); t.relief=True; return t
def lay(q,hh,c,m,x0,y0,p,lift=0.):
    """a thing on a finished surface"""
    h,w=hh.shape; z=q.sc*p/q.q; lv=0 if z>.62 else 1 if z>.31 else 2 if z>.155 else 3; tc,th,tm,ta=q.level(lv); z*=2**lv; a=math.radians(q.rot); co,si=math.cos(a)*z,math.sin(a)*z; hw,hh_=tc.shape[1]/2.,tc.shape[0]/2.; X,Y=(q.x-x0)*p,(q.y-y0)*p; ex,ey=abs(co)*hw+abs(si)*hh_,abs(si)*hw+abs(co)*hh_; i0,i1,j0,j1=int(max(0,X-ex-1)),int(min(w,X+ex+2)),int(max(0,Y-ey-1)),int(min(h,Y+ey+2))
    if i1<=i0 or j1<=j0: return
    over_=getattr(q,'over',False); T=np.float32([[co,-si,X-co*hw+si*hh_-i0],[si,co,Y-si*hw-co*hh_-j0]]); sz=(i1-i0,j1-j0); f=cv2.INTER_AREA if z<.8 else cv2.INTER_LINEAR; wa=lambda v:cv2.warpAffine(v,T,sz,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); al=wa(ta).astype(np.float32)*(q.al/255.); R=(slice(j0,j1),slice(i0,i1)); k=al[...,None]; c[R]=(c[R]*(1-k)+wa(tc)*k+.5).astype(np.uint8); m[R]=(m[R]*(1-k)+wa(tm)*k+.5).astype(np.uint8); hh[R]=cv2.GaussianBlur(hh[R],(0,0),3*p)*al+hh[R]*(1-al)+wa(th)*p*q.sc*al if over_ else hh[R]*(1-al)+((q.z+lift)*p+wa(th)*p*q.sc)*al
def swash(times,lo=-260.,hi=300.,up=2.4,down=4.2):
    """waves: [(second when it begins to run up, how far)] -> reach(t), surge(t)"""
    U,D_=bez(.20,.62,.36,1.),bez(.45,.02,.60,.98)
    def reach(t):
        o=lo+18*math.sin(t*.9)
        for q in times:
            a,h=(q[0],q[1]) if isinstance(q,(tuple,list)) else (q,hi); k=(t-a)/up
            if 0<k<=1: o=max(o,lo+(h-lo)*U(k))
            elif k>1: o=max(o,h-(h-lo)*D_(clamp((t-a-up)/down)))
        return o
    def surge(t):
        o=.12
        for q in times: a=q[0] if isinstance(q,(tuple,list)) else q; k=(t-a)/up; o=max(o,clamp(k*3)*(1. if k<=1 else math.exp(-(t-a-up)/1.6))) if k>0 else o
        return o
    return reach,surge
