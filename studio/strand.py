"""What lies on the beach: old things from the sea, goods, prints of animals, boats and a port from above. Units as in Place."""
from .shore import *
from .props import *
def el(cx,cy,a,b=None): p=skia.Path(); b=b or a; p.addOval(skia.Rect.MakeLTRB(cx-a,cy-b,cx+a,cy+b)); return p
def stain(t,col,k,seed=1,sc=7,at=.52,m=None):
    """patches of another colour (salt, moss, sand that sticks)"""
    n=tex.fb(t.ph,t.pw,sc=sc,oc=5,seed=seed); a=np.clip((n-at)*6,0,1)*k; a=a*(t.A>0) if m is None else a*(m>0); t.C=np.clip(t.C*(1-a[...,None])+bgr8(col)*a[...,None],0,255).astype(np.uint8); t.mip=None; return t
def amphora(L=560.,q=1.6,col='#C58F6C',seed=2,**k):
    """an old jar from the sea, half in the sand; its neck points to the left, two handles"""
    B=L*.46; m=34.; t=Thing(L+2*m,B+2*m,q,**k); c=B/2+m; P_=[(0.,.135),(.016,.158),(.040,.150),(.058,.108),(.10,.098),(.16,.100),(.205,.125),(.245,.215),(.30,.345),(.37,.440),(.46,.492),(.55,.500),(.64,.478),(.73,.420),(.81,.335),(.88,.235),(.935,.140),(.965,.095),(.99,.080),(1.,.055)]
    u=np.linspace(0,1,260); w=np.interp(u,[a for a,_ in P_],[b for _,b in P_]); w=np.convolve(np.pad(w,6,'edge'),np.hanning(15)[1:-1]/np.hanning(15).sum(),'valid')*B; x=m+u*L; body=poly(np.vstack([np.c_[x,c-w],np.c_[x,c+w][::-1]]),True)
    for sg in (-1,1):
        h=spline([(m+L*.040,c+sg*B*.10),(m+L*.050,c+sg*B*.235),(m+L*.095,c+sg*B*.300),(m+L*.165,c+sg*B*.300),(m+L*.225,c+sg*B*.262),(m+L*.272,c+sg*B*.225)]); M=t.mask(h,mode='stroke',w=B*.088); t.solid(M,B*.060,B*.044,'round',col=cmix(col,'#5A3420',.16),rough=.85,base=B*.045)
        g=t.mask(h,mode='stroke',w=B*.012); t.H-=2.4*(g/255.)
    M=t.mask(body); y,xx=np.mgrid[0:t.ph,0:t.pw].astype(np.float32); X=xx/t.q; Y=y/t.q-c; W_=np.interp(X,x,w).astype(np.float32); r=np.clip(1-(Y/np.maximum(W_,1e-3))**2,0,1); ins=M>127; n=tex.fb(t.ph,t.pw,sc=8,oc=5,seed=seed); n2=tex.fb(t.ph,t.pw,sc=70,oc=3,seed=seed+1); X_=X-m
    H_=np.sqrt(r)*W_*.86+B*.03; ring=np.zeros_like(X)
    for v,d_,w_ in ((.232,2.6,2.2),(.262,1.8,1.8),(.40,1.6,1.8),(.418,1.6,1.8),(.70,1.4,1.8)): ring-=d_*np.exp(-((X_-v*L)/w_)**2)
    H_+=ring+.55*np.sin(X_*.42+n*3)*(X_>.25*L)+1.5*(n2-.5)+2.2*(n-.5); t.H=np.where(ins,np.maximum(H_,0),t.H).astype(np.float32); t.A=np.maximum(t.A,M)
    f=(.86+.26*n+.10*(n2-.5)+.022*np.sin(X_*.42+n*3)+.05*ring)[...,None]; t.C=np.where(ins[...,None],np.clip(bgr8(col).astype(np.float32)*f,0,255),t.C).astype(np.uint8); t.mat(M,.80); t.solid(el(m+L*.004,c,L*.010,B*.115),B*.07,3,'pit',col='#3A2218',keep=True); stain(t,'#EFE3CC',.60,seed+4,6,.50); stain(t,'#D9BC94',.55,seed+8,11,.54); stain(t,'#7C6A55',.35,seed+6,7,.62); t.sink=True; t.L=L; return t
def coin(R=40.,q=2.4,col='#E3CE97',mark='dhow',seed=1,**k):
    m=5.; t=Thing(2*R+2*m,2*R+2*m,q,**k); c=R+m; r_=np.random.RandomState(seed); n=26; p=spline([(c+R*(.965+.05*r_.rand())*math.cos(i*2*math.pi/n),c+R*(.965+.05*r_.rand())*math.sin(i*2*math.pi/n)) for i in range(n)],True); t.solid(p,7.,2.2,'bevel',col=col,rough=.34,metal=.22,coat=.25)
    ring=skia.Op(el(c,c,R*.88),el(c,c,R*.82),skia.PathOp.kDifference_PathOp); t.solid(ring,1.6,1.,'bevel',add=True,keep=True)
    for i in range(40): a=i*2*math.pi/40; t.bit(el(c+R*.90*math.cos(a),c+R*.90*math.sin(a),R*.022),1.2,1.,'round',add=True,keep=True)
    f=R/40.
    if mark=='dhow': hull=poly([(c-20*f,c+8*f),(c-12*f,c+16*f),(c+13*f,c+16*f),(c+24*f,c+3*f),(c+4*f,c+9*f)],True); sail=poly([(c-16*f,c+4*f),(c+8*f,c-26*f),(c+13*f,c+3*f)],True); [t.solid(z,2.6,1.6,'bevel',add=True,keep=True) for z in (hull,sail)]; t.solid(ribbon(np.array([(c-26*f,c+21*f),(c-12*f,c+19*f),(c+2*f,c+22*f),(c+16*f,c+19*f),(c+27*f,c+21*f)]),np.full(5,2.2*f)),1.6,1.,'round',add=True,keep=True)
    elif mark=='star': t.solid(poly([(c+(17 if i%2==0 else 7)*f*math.sin(i*math.pi/5),c-(17 if i%2==0 else 7)*f*math.cos(i*math.pi/5)) for i in range(10)],True),2.8,2.,'bevel',add=True,keep=True)
    nz=tex.fb(t.ph,t.pw,sc=6,oc=4,seed=seed+3); lo=np.clip(1-(t.H-6)/3.,0,1)*(t.A>0); t.C=np.clip(t.C*(1-.42*lo*(.4+nz))[...,None],0,255).astype(np.uint8); stain(t,'#6E7F6E',.40,seed+9,6,.60); return t
def cowrie(L=58.,q=2.4,col='#EADCC4',seed=1,**k):
    m=5.; t=Thing(L+2*m,L*.68+2*m,q,**k); cx,cy=L/2+m,L*.34+m; p=spline([(m,cy),(m+L*.16,cy-L*.25),(m+L*.50,cy-L*.335),(m+L*.86,cy-L*.22),(m+L,cy),(m+L*.86,cy+L*.22),(m+L*.50,cy+L*.335),(m+L*.16,cy+L*.25)],True); M=t.solid(p,L*.30,L*.3,'round',col=col,rough=.16,coat=.9); r_=np.random.RandomState(seed); y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32)/q; d=np.exp(-((y-cy)/(L*.11))**2)*np.clip(1-np.abs(x-cx)/(L*.45),0,1); t.C=np.clip(t.C*(1-d[...,None]*.30*np.float32([1.,.75,.45])),0,255).astype(np.uint8)
    for i in range(22): a,b=r_.rand(),r_.rand()*2-1; t.bit(el(m+L*(.12+.76*a),cy+b*L*.26,1.2+1.6*r_.rand()),.01,1.,'bevel',col='#A5764A',add=True,rough=.16,coat=.9)
    return t
def shard(s=120.,q=2.,seed=1,col='#EDEFEA',blue='#2C4F9A',**k):
    """a piece of old painted pottery"""
    r_=np.random.RandomState(seed); m=6.; t=Thing(s+2*m,s+2*m,q,**k); c=s/2+m; n=5+r_.randint(3); a0=r_.rand()*6; P_=[(c+s/2*(.62+.38*r_.rand())*math.cos(a0+i*2*math.pi/n),c+s/2*(.62+.38*r_.rand())*math.sin(a0+i*2*math.pi/n)) for i in range(n)]; p=poly(P_,True); M=t.solid(p,9.,2.2,'bevel',col='#CDB79A',rough=.8); M2=t.mask(xform(p,.93,.93,c*.07,c*.07)); y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32)/q; t.H+=np.where(M>127,6*(1-((x-c)**2+(y-c)**2)/(s*s*.3)),0); t.mat(M2,.14,0,0,.9); kk=(M2/255.)[...,None]; t.C=(t.C*(1-kk)+bgr8(col)*kk).astype(np.uint8); ox,oy=c+s*(r_.rand()-.5)*1.1,c+s*.75
    def pat(cv):
        for i,(R,w_) in enumerate(((.42,2.2),(.47,5.),(.55,1.6),(.86,1.6),(.92,4.))): cv.drawCircle(ox,oy,s*R,stroke(blue,w_,.86))
        for i in range(26): a=i*2*math.pi/26; cv.save(); cv.translate(ox+s*.70*math.cos(a),oy+s*.70*math.sin(a)); cv.rotate(math.degrees(a)+90); cv.drawPath(poly([(0,-9),(5,0),(0,11),(-5,0)],True),fill(blue,.80)); cv.drawCircle(0,-13,2.,fill(blue,.7)); cv.restore()
    t.draw(pat,M2); stain(t,'#C9B48E',.55,seed+3,7,.58); return t
def pressed(txt,font,size,x,y,align='l',track=0.,depth=13.,edge=9.,q=1.3,bank=2.6,rot=0.,seed=3):
    """letters that are pressed into the sand: hollow with a soft edge and a low bank around them. x,y = where the line of letters begins (or its middle)"""
    w_=tw(txt,font,size,track); W_,H_=w_+90,size*1.55; t=Thing(W_,H_,q); p=tpath(txt,font,size,45,size*1.12,'l',track); M=t.mask(p); b=(M>127).astype(np.uint8); d=cv2.distanceTransform(b,cv2.DIST_L2,5)/q; do=cv2.distanceTransform(1-b,cv2.DIST_L2,5)/q; n=tex.fb(t.ph,t.pw,sc=max(6,int(W_/14)),oc=3,seed=seed); u=np.clip(d/edge,0,1); h=-depth*(u*u*(3-2*u))**.8*(.9+.2*n)+bank*np.exp(-((do-4.5)/4.2)**2)*(b==0)*(.6+.8*n); t.H=cv2.GaussianBlur(h.astype(np.float32),(0,0),.9*q); t.A[:]=255; t.relief=True; a=math.radians(rot); ox=(0 if align=='l' else -w_/2 if align=='c' else -w_); lx,ly=ox-45+W_/2,-size*1.12+H_/2; t.x,t.y=x+lx*math.cos(a)-ly*math.sin(a),y+lx*math.sin(a)+ly*math.cos(a); t.rot=rot; t.H0=t.H.copy(); return t
def appear(t,t0,d=.9,sweep=True):
    """what is pressed in comes out from left to right"""
    X=np.linspace(0,1,t.pw,dtype=np.float32)[None]; key=[None]
    def up(tm):
        k=clamp((tm-t0)/d); q=round(k,3)
        if q==key[0]: return
        key[0]=q; t.on=k>0; t.H=t.H0 if k>=1 else t.H0*np.clip((k*1.35-X)/.35,0,1)**1.2; t.mip=None
    t.early=True; t.up=up; up(-1e9); return t
def dhow_top(L=96.,q=3.,sail='#F6EFDF',hull='#8A5A36',seed=1,**k):
    """a trading dhow from above, bow towards +x; its sail stands high, so its shadow tells the sail"""
    B=L*.30; m=L*.16; t=Thing(L+2*m,B+2*m+L*.30,q,**k); c=t.h/2; r_=np.random.RandomState(seed); f=L/96.
    u=np.linspace(0,1,80); b=B/2*np.where(u<.62,.62+.38*np.sin(np.clip(u/.62,0,1)*np.pi/2),np.cos(np.clip((u-.62)/.38,0,1)*np.pi/2)**.8); P_=lambda ins:poly(np.vstack([np.c_[m+L*u,c-np.maximum(b-ins,.2)],np.c_[m+L*u,c+np.maximum(b-ins,.2)][::-1]]),True)
    t.solid(P_(0),11*f,2*f,'bevel',col=cmix(hull,'#1E100A',.35),rough=.6,coat=.2); t.solid(P_(1.0*f),12*f,1.*f,'bevel',col='#D9C39A',rough=.6); d=t.solid(P_(2.6*f),7*f,1.*f,'bevel',col=hull,rough=.7)
    def planks(cv): [cv.drawLine(m,c+i*2.4*f,m+L,c+i*2.4*f,stroke('#3A2012',.5*f,.55)) for i in range(-8,9)]; [cv.drawLine(m+L*v,c-B/2,m+L*v,c+B/2,stroke('#3A2012',.7*f,.5)) for v in (.2,.34,.52,.66,.8)]
    t.draw(planks,d); t.solid(rrpath(m+L*.03,c-B*.27,L*.17,B*.54,2*f),15*f,1.4*f,'bevel',col='#A87446',rough=.6)
    for i in range(9): x,y=m+L*(.26+.34*r_.rand()),c+(r_.rand()-.5)*B*.5; t.bit(el(x,y,3.1*f,2.6*f),12*f,2.4*f,'round',col=('#C9A878','#B98B5C','#E2D3B4','#7E3323','#2F4E6E')[r_.randint(5)],rough=.9)
    v=np.linspace(0,1,60); X=m+L*(.93-.80*v); Y=c+B*(.10+.95*np.sin(v*np.pi)**.9*.62+.16*v); w_=(1.6+5.2*np.sin(np.clip(v*1.05,0,1)*np.pi)**.7)*f; s_=ribbon(np.c_[X,Y],w_); M=t.mask(s_); yy,xx=np.mgrid[0:t.ph,0:t.pw].astype(np.float32); vv=np.clip((.93-(xx/t.q-m)/L)/.80,0,1); hs=(16+62*vv**.85)*f; i=M>90; t.H=np.where(i,hs,t.H).astype(np.float32); kk=(M/255.)[...,None]; t.C=(t.C*(1-kk)+bgr8(sail)*(.86+.14*np.cos(vv*22)[...,None])*kk).astype(np.uint8); t.A=np.maximum(t.A,M); t.mat(M,.8); t.L=L; return t
class Sail:
    """a boat that goes along a way: pts of the place, from t0 for d seconds up to the share `to`; .thing, .wake(t)"""
    def __init__(s,thing,pts,t0,d,to=1.,e=None,wake=(3.,.034,.50),keep_=1.):
        s.t=thing; q=np.asarray(pts,float); n=240; u=np.linspace(0,1,len(q)); from scipy.interpolate import CubicSpline; f=CubicSpline(u,q); P_=f(np.linspace(0,1,n)); l=np.r_[0,np.cumsum(np.hypot(*np.diff(P_,axis=0).T))]; s.L=l[-1]; g=np.linspace(0,s.L,n); s.P=np.c_[np.interp(g,l,P_[:,0]),np.interp(g,l,P_[:,1])]; s.t0,s.d,s.to,s.e,s.w,s.keep=t0,d,to,e or bez(.42,0,.42,1.),wake,keep_; thing.up=s.up; thing.early=True
    def at(s,t): return s.to*s.e(clamp((t-s.t0)/s.d))
    def up(s,t):
        k=s.at(t); j=k*(len(s.P)-1); i=int(min(j,len(s.P)-2)); a=s.P[i]*(1-(j-i))+s.P[i+1]*(j-i); b=s.P[min(i+3,len(s.P)-1)]-s.P[max(0,i-2)]; s.t.x,s.t.y=float(a[0]),float(a[1]); s.t.rot=math.degrees(math.atan2(b[1],b[0]))+1.6*math.sin(t*1.3+s.L); s.t.on=t>=s.t0-.02
    def wake(s,t):
        k=s.at(t); n=int(k*(len(s.P)-1)); return (s.P[max(0,n):None:-1] if n<len(s.P) else s.P[::-1],*s.w)
def heap(t,pts,cols,seed=1,rough=.3,coat=.6,emit=.0,facet=.35,mask=None):
    """many lumps, every one a body of its own that meets its neighbours: pts=[(x,y,size,base)]"""
    r_=np.random.RandomState(seed); q=t.q; M=np.float32([rough*255,0,emit*255,coat*255])
    for x,y,s_,b in pts:
        R=s_*1.25; i0,i1,j0,j1=int(max(0,(x-R)*q)),int(min(t.pw,(x+R)*q+1)),int(max(0,(y-R)*q)),int(min(t.ph,(y+R)*q+1))
        if i1<=i0 or j1<=j0: continue
        yy,xx=np.mgrid[j0:j1,i0:i1].astype(np.float32); a=r_.rand()*6.28; u=((xx/q-x)*math.cos(a)+(yy/q-y)*math.sin(a))/s_; v=(-(xx/q-x)*math.sin(a)+(yy/q-y)*math.cos(a))/(s_*(.66+.30*r_.rand())); k=1+.10*np.sin(np.arctan2(v,u)*3+a*5)+.06*np.sin(np.arctan2(v,u)*5+a*9); d=np.hypot(u,v)*k; n=r_.randn(3,2)*facet; f=np.minimum.reduce([1.02+n[i,0]*u+n[i,1]*v for i in range(3)]); z=np.minimum(np.sqrt(np.clip(1-d*d,0,1)),f)*s_*.86; h=b+z; R_=(slice(j0,j1),slice(i0,i1)); w=(d<1)&(h>t.H[R_])
        if mask is not None: w&=mask[R_]
        c=bgr8(cols[r_.randint(len(cols))]).astype(np.float32)*(.90+.2*r_.rand()); g=(.80+.28*np.clip(z/(s_*.86),0,1))[...,None]; t.H[R_]=np.where(w,h,t.H[R_]); t.C[R_]=np.where(w[...,None],np.clip(c*g,0,255),t.C[R_]).astype(np.uint8); t.M[R_]=np.where(w[...,None],M,t.M[R_]).astype(np.uint8)
    t.mip=None; return t
def basket(R=128.,what='foox',q=1.7,seed=1,col='#C49A5E',**k):
    """a wide woven basket from above, heaped. what: foox (tears of frankincense), malmal (myrrh), buun (coffee), xawaash (a hill of yellow spice)"""
    m=10.; t=Thing(2*R+2*m,2*R+2*m,q,**k); c=R+m; r_=np.random.RandomState(seed); y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32)/q; dx,dy=x-c,y-c; r=np.hypot(dx,dy); a=np.arctan2(dy,dx); ra=R*(1+.012*np.sin(a*3+seed)+.008*np.sin(a*7)); A=np.clip((ra-r)*q+.5,0,1); w0=.80*R
    n=int(2*math.pi*R/9.); rings=5; v=np.clip((r-w0)/(R-w0),0,1)*rings; i=np.floor(v); f=v-i; ph=a*n/2+i*math.pi/2*1.0; st=np.sin(ph+f*1.5); hr=34*np.clip(np.sin(np.clip((r-w0)/(R-w0),0,1)*np.pi),0,1)**.6+5.*np.sqrt(np.clip(1-(2*f-1)**2,0,1))+2.6*np.abs(st)**.6; rim=(r>w0); alt=((np.floor(ph/math.pi)+i)%4<1)&(i%2==1); cc=np.where(alt[...,None],bgr8('#8E2F22').astype(np.float32),bgr8(col).astype(np.float32))*(.70+.34*np.sqrt(np.clip(1-(2*f-1)**2,0,1))*(.75+.25*np.abs(st)))[...,None]
    base=np.clip(1-(r/w0)**2,0,1); inn=26+34*base**.8; t.H=np.where(rim,hr,inn).astype(np.float32); t.A=(A*255).astype(np.uint8); fl={'foox':'#D9B26C','malmal':'#4A1C12','buun':'#3A2114','xawaash':'#E0A02C'}[what]; t.C=np.clip(np.where(rim[...,None],cc,bgr8(fl).astype(np.float32)*(.80+.25*tex.fb(t.ph,t.pw,sc=40,oc=3,seed=seed)[...,None])),0,255).astype(np.uint8); t.mat(None,.8)
    if what=='xawaash': t.H=np.where(rim,hr,24+52*np.clip(1-r/w0,0,1)+1.6*(tex.fb(t.ph,t.pw,sc=60,oc=3,seed=9)-.5)).astype(np.float32); return t
    P_={'foox':(330,(9,25),('#EBC98C','#DDB066','#F3DEAE','#C99546','#E7C07A','#F6E7C2'),.20,.80,.05),'malmal':(330,(9,24),('#7A2C1A','#96401F','#5A1C10','#A34C28','#6B2415','#451710'),.24,.75,.02),'buun':(900,(6,9),('#4E2E1A','#5E3A22','#3C2212','#6B4428'),.40,.30,0.)}[what]; o=[]
    for j in range(P_[0]): rr_=(w0-10)*math.sqrt(r_.rand()); th=r_.rand()*6.283; o.append((c+rr_*math.cos(th),c+rr_*math.sin(th),P_[1][0]+(P_[1][1]-P_[1][0])*r_.rand()**1.5,16+44*max(0,1-(rr_/w0)**2)**.8+7*r_.rand()))
    return heap(t,o,P_[2],seed+3,P_[3],P_[4],P_[5],mask=~rim)
def futa(w=560.,h=380.,q=1.6,seed=2,cols=('#9C2F2A','#EBDDBF','#1F3557','#D9A441'),**k):
    """hand-woven striped cloth lying on the ground: long folds, fringes at both ends"""
    m=34.; t=Thing(w+2*m,h+20,q,**k); y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32)/q; n=tex.fb(t.ph,t.pw,sc=3,oc=3,seed=seed); xx=x+10*(n-.5); yy=y+14*(tex.fb(t.ph,t.pw,sc=2,oc=3,seed=seed+1)-.5); r_=np.random.RandomState(seed); C=np.zeros((t.ph,t.pw,3),np.float32); C[:]=bgr8(cols[0]); v=yy-10
    for a,b,c_ in ((.06,.085,1),(.10,.115,2),(.125,.135,3),(.20,.29,2),(.225,.232,1),(.262,.268,3),(.36,.385,1),(.405,.415,1),(.47,.53,3),(.488,.495,0),(.507,.512,0),(.585,.61,1),(.71,.80,2),(.735,.742,1),(.772,.778,3),(.865,.875,3),(.885,.90,2),(.915,.94,1)): C=np.where(((v>a*h)&(v<b*h))[...,None],bgr8(cols[c_]).astype(np.float32),C)
    we=.88+.12*np.sin(xx*1.55)*np.sin(yy*1.55); C*=(we*(.90+.20*n))[...,None]; body=(x>m)&(x<w+m)&(v>0)&(v<h); fr=((x<=m)|(x>=w+m))&(v>0)&(v<h)&(np.sin(yy*.80+2*n)>.15)&(np.abs(x-(m if True else 0))<40)|((x>=w+m)&(v>0)&(v<h)&(np.sin(yy*.80+2*n)>.15)); t.A=cv2.GaussianBlur(((body|fr)*255).astype(np.uint8),(0,0),.7); fd=np.abs(np.sin(xx/w*9+n*7+yy/h*1.4))**2.2; t.H=(5+16*fd*np.clip(np.minimum(v,h-v)/40,0,1)+.9*np.sin(xx*1.55)*np.sin(yy*1.55)).astype(np.float32); t.H=np.where(fr,3.,t.H).astype(np.float32); t.C=np.clip(np.where(fr[...,None],bgr8(cols[1]).astype(np.float32)*.95,C),0,255).astype(np.uint8); t.mat(None,.88); return t
def bolt(L=300.,D=78.,q=1.7,cols=('#1F3557','#E9DCC0'),seed=1,n=7,**k):
    """a roll of cloth"""
    m=8.; t=Thing(L+2*m,D+2*m,q,**k); y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32)/q; c=D/2+m; r=np.clip(1-((y-c)/(D/2))**2,0,1); i=(r>0)&(x>m)&(x<m+L); t.A=cv2.GaussianBlur((i*255).astype(np.uint8),(0,0),.6); nz=tex.fb(t.ph,t.pw,sc=5,oc=4,seed=seed); t.H=(np.sqrt(r)*D*.46+.8*np.sin(x*1.4)*np.sin(y*1.4)+2.*(nz-.5)-2.4*np.exp(-((y-c-D*.18)/2.)**2)).astype(np.float32); u=((x-m)/L*n+.06*(nz-.5))%1; k_=((u>.62)&(u<.80))|((u>.86)&(u<.90)); C=np.where(k_[...,None],bgr8(cols[1]).astype(np.float32),bgr8(cols[0]).astype(np.float32)); t.C=np.clip(C*(.86+.12*np.sin(x*1.4)*np.sin(y*1.4)+.2*(nz-.5))[...,None],0,255).astype(np.uint8); t.mat(None,.85); return t
