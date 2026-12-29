"""More things: a picture frame, planks, lists, plates, maps, plans, water on paper, and the sea from above"""
from .film import *
from vpf import shapes as Z
@tex.keep
def _planks(col,dark,n=1540,seed=2,k=3):
    C,H_,M=tex.wood(col,dark,seed=seed,gloss=.36); r=np.random.RandomState(seed); O=np.zeros((n,n,3),np.uint8); h=np.zeros((n,n),np.float32); m=np.zeros((n,n,4),np.uint8); w=n//k
    for i in range(k):
        R=slice(i*w,(i+1)*w if i<k-1 else n); q=R.stop-R.start; oy,ox=r.randint(1536),r.randint(1536); a=tex.cut(C.transpose(1,0,2),q,n,ox,oy).astype(np.float32)*(.80+.34*r.rand()); O[R]=np.clip(a,0,255); y=np.minimum(np.arange(q),np.arange(q)[::-1])[:,None].astype(np.float32); h[R]=tex.cut(H_.T,q,n,ox,oy)*1.3-3.4*np.exp(-(y/3.2)**2)*1.0; m[R]=tex.cut(M.transpose(1,0,2),q,n,ox,oy); O[R]=(O[R]*(1-.62*np.exp(-(y/2.6)**2))[...,None]).astype(np.uint8)
    return O,h+3.6,m
def planks(col='#5F3D24',dark='#28150A',seed=2,k=3): return Ground(*_planks(col,dark,1540,seed,k),1.1)
def screen(t,o,w,h,r,q,top=31.,coat=.34):
    """makes a thing show his picture: him.show(frame), him.o"""
    t.scr=rrpath(o,o,w,h,r); t.sm=t.solid(t.scr,top,.5,'bevel',col='#000000',rough=.12,emit=1.,coat=coat); t.o=o; t.S0=t.C.copy(); t.sk=(t.sm.astype(np.float32)/255)[...,None]
    def show(fr):
        W_,H_=int(w*q),int(h*q); f=fr if fr.shape[:2]==(H_,W_) else cv2.resize(fr,(W_,H_),interpolation=cv2.INTER_AREA); i=int(o*q); R=(slice(i,i+H_),slice(i,i+W_)); a=t.sk[R]; t.C[R]=(t.S0[R]*(1-a)+f[...,:3]*a+.5).astype(np.uint8); t.mip=None
    t.show=show; return t
def picture(w=1080,h=1920,b=104,col='#5A3219',dark='#241006',lip=GOLD,q=1.,**k):
    """an old frame with glass; the picture in it moves"""
    t=Thing(w+2*b,h+2*b,q,**k); y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32); d=np.minimum(np.minimum(x,t.pw-1-x),np.minimum(y,t.ph-1-y))/q; side=np.minimum(x,t.pw-1-x)<np.minimum(y,t.ph-1-y); C,H_,_=tex.wood(col,dark,seed=17,ring=.7); a=tex.cut(C,t.ph,t.pw); a2=tex.cut(C.transpose(1,0,2),t.ph,t.pw,200,90); t.C=np.where(side[...,None],a,a2).astype(np.uint8); prof=[(0,2),(5,34),(16,50),(34,56),(48,50),(60,40),(70,42),(76,40),(80,47),(90,47),(96,36),(104,31),(9999,31)]; t.H=np.interp(d,[p[0] for p in prof],[p[1] for p in prof]).astype(np.float32); t.A[:]=255; t.mat(None,.26,0.,0.,.55); m=(d>78)&(d<101); t.C[m]=bgr8(lip); t.M[m]=[48,255,0,0]; m=(d>58)&(d<63); t.C[m]=bgr8(lip); t.M[m]=[60,255,0,0]; m=np.abs(np.where(side,y-np.clip(y,x,t.ph-1-x),x-np.clip(x,y,t.pw-1-y)))<0; return screen(t,b,w,h,3,q)
def register(w=1500,h=1750,title='Liiska rakaabka',sub='TITANIC',col='#EADFC4',ink='#2B2A35',rows=13,at=6,cols=(.10,.62,.82),heads=('Lr.','Magaca','Fasalka','Tigidh'),q=1.3,seed=41,**k):
    """a printed list filled in by hand; row `at` is left empty. -> sheet, (x,y) where the writing of that row begins, row height"""
    t=sheet(w,h,col,q=q,seed=seed,age=.75,wave=3.,**k); y0=390; rh=(h-y0-90)/rows; r=np.random.RandomState(seed); a,b=80,w-80
    def f(cv):
        text(cv,sub,'playfair-display-700',118,w/2,150,fill(ink,.92),'c',.16); text(cv,title,'playfair-display-500i',62,w/2,238,fill(ink,.90),'c'); cv.drawLine(w/2-210,268,w/2+210,268,stroke(ink,1.6,.7)); cv.drawLine(w/2-160,276,w/2+160,276,stroke(ink,1.,.6)); cv.drawRect(skia.Rect.MakeLTRB(a,y0-86,b,h-88),stroke(ink,3.,.85)); cv.drawRect(skia.Rect.MakeLTRB(a+9,y0-77,b-9,h-97),stroke(ink,1.,.75)); cv.drawLine(a,y0,b,y0,stroke(ink,2.6,.85))
        X=[a]+[a+c*(b-a) for c in cols]+[b]; [cv.drawLine(x,y0-86,x,h-88,stroke(ink,1.4,.7)) for x in X[1:-1]]; [text(cv,s_,'hanken-grotesk-700',27,(x0+x1)/2,y0-32,fill(ink,.9),'c',.08) for s_,x0,x1 in zip(heads,X,X[1:])]
        for i in range(rows+1): y=y0+rh*i; cv.drawLine(a+9,y,b-9,y,stroke('#6A7A92',1.3,.5))
        for i in range(rows):
            if i==at: continue
            y=y0+rh*(i+.70); c='#3A3F58'; text(cv,str(211+i),'instrument-serif-400i',44,(X[0]+X[1])/2,y,fill(c,.72),'c'); x=X[1]+36
            for _ in range(2 if i%3 else 3):
                L=min(130+r.rand()*170,X[2]-40-x)
                if L<70: break
                p=scribble(x,y-2,L,44,int(r.randint(1e6))); cv.drawPath(poly(p),stroke(c,3.1,.66)); x=float(p[:,0].max())+34
            text(cv,('1','2','3','2')[r.randint(4)],'instrument-serif-400i',46,(X[2]+X[3])/2,y,fill(c,.70),'c'); p=scribble(X[3]+26,y-2,min(120,X[4]-X[3]-60),36,int(r.randint(1e6))); cv.drawPath(poly(p),stroke(c,2.8,.6))
        text(cv,str(211+at),'instrument-serif-400i',44,(X[0]+X[1])/2,y0+rh*(at+.70),fill('#3A3F58',.72),'c')
    t.draw(f,t.A); return t,(a+cols[0]*(b-a)+34,y0+rh*(at+.72)),rh
def nameplate(txt,w=1500,h=400,col='#10264C',metal=GOLD,font='playfair-display-700',q=1.5,ink=None,**k):
    """raised metal letters (ink: painted ones, for a small plate or little light) on an enamel plate with a metal rim"""
    t=Thing(w,h,q,**k); t.solid(rrpath(2,2,w-4,h-4,46),26,12,'bevel',col=metal,rough=.22,metal=1.); i=t.solid(rrpath(26,26,w-52,h-52,30),20,4,'bevel',col=col,rough=.16,coat=.9); n=tex.fb(t.ph,t.pw,sc=9,oc=4,seed=5); t.H+=n*1.1*(i>127); z=fit(txt,font,h*.62,w-300,.10); m=t.solid(tpath(txt,font,z,w/2,h/2+capheight(font,z)/2,'c',.10),40,9,'bevel',col=ink or metal,rough=.42 if ink else .20,metal=0. if ink else 1.,base=0.); ink or brushed(t,m,k=.14)
    t.solid(rrpath(40,40,w-80,h-80,22),1,1,'bevel') if 0 else None
    for x in (74,w-74):
        for y in (74,h-74): t.solid(cpath(x,y,19),34,10,'round',col=metal,rough=.2,metal=1.); t.bit(xform(rrpath(-13,-2.4,26,4.8,1.5),1,1,x,y,40),26,1,'bevel',col='#4A3412',rough=.5,metal=.6)
    return t
def seal_art(txt,d=300,rays=36):
    """a round seal"""
    a=np.zeros((d*2,d*2,4),np.uint8); sf,cv=on(a); cv.scale(2,2); c=d/2; [cv.drawCircle(c,c,r,stroke('#FFFFFF',w)) for r,w in ((c-9,9),(c-24,3))]; [cv.drawLine(c+(c-34)*math.cos(i*2*math.pi/rays),c+(c-34)*math.sin(i*2*math.pi/rays),c+(c-56)*math.cos(i*2*math.pi/rays),c+(c-56)*math.sin(i*2*math.pi/rays),stroke('#FFFFFF',4)) for i in range(rays)]; z=fit(txt,'playfair-display-700',d*.27,d-130,.06); text(cv,txt,'playfair-display-700',z,c,c+capheight('playfair-display-700',z)/2,fill('#FFFFFF'),'c',.06); [cv.drawLine(c-d*.24,c+s*d*.17,c+d*.24,c+s*d*.17,stroke('#FFFFFF',3)) for s in (-1,1)]; sf.flushAndSubmit(); return a[...,3]
def portrait(w=430,h=560,ink='#1D1714',col='#E9DCC0',q=2.,hat=True,**k):
    """a cut-paper portrait of the time: a head from the side in an oval"""
    t=sheet(w,h,'#F3EBDA',q=q,seed=51,age=.6,wave=1.2,thick=3.,**k); hd=Z.get('head').area(); b=hd.getBounds()
    def f(cv):
        o=skia.Rect.MakeLTRB(44,48,w-44,h-70); cv.save(); p=skia.Path(); p.addOval(o); cv.clipPath(p,True); cv.drawPaint(skia.Paint(Shader=rad((w*.42,h*.38),h*.62,[(col,1),('#CDB88F',1),('#9C8158',1)],[0,.6,1]))); s=(h*.62)/b.height(); q_=xform(hd,s,s,w*.49-(b.left()+b.width()/2)*s,h*.545-(b.top()+b.height()/2)*s); cv.drawPath(q_,fill(ink))
        if hat:      # a bowler: the brim sits just above the brow
            u=lambda x,y:((x-17)*w/430.,y*h/560.); cv.drawPath(spline([u(170,190),u(169,146),u(194,103),u(252,86),u(310,101),u(340,142),u(345,190)],False),fill(ink)); br=spline([u(136,176),u(150,188),u(200,196),u(262,198),u(330,194),u(372,186),u(386,172)]); q2=skia.Path(); skia.Paint(Style=skia.Paint.kStroke_Style,StrokeWidth=11*w/430.,StrokeCap=skia.Paint.kRound_Cap).getFillPath(br,q2); cv.drawPath(q2,fill(ink)); cv.drawPath(spline([u(172,176),u(255,181),u(343,175)]),stroke('#5C4A3C',2.2,.7))
        sh=spline([(w*.10,h*.98),(w*.16,h*.80),(w*.30,h*.735),(w*.50,h*.715),(w*.68,h*.745),(w*.84,h*.82),(w*.90,h*.98)]); sh.lineTo(w*.9,h); sh.lineTo(w*.1,h); cv.drawPath(sh,fill(ink)); cv.restore(); cv.drawOval(o,stroke('#7C623C',3,.9)); cv.drawOval(skia.Rect.MakeLTRB(35,39,w-35,h-61),stroke('#7C623C',1.2,.8))
    t.draw(f,t.A); return t
def clipwire(x,y,rot=0.,col=STEEL,s=1.):
    """a paper clip"""
    t=Thing(70*s,190*s,2.2,x,y,rot,0.); p=spline([(20,120),(20,40),(35,18),(50,40),(50,150),(36,172),(22,150)]) if 0 else None; a=skia.Path(); a.moveTo(24,130); a.lineTo(24,42); a.arcTo(skia.Rect.MakeLTRB(24,20,50,64),180,180,False); a.lineTo(50,146); a.arcTo(skia.Rect.MakeLTRB(14,120,50,176),0,180,False); a.lineTo(14,44); q=skia.Path(); skia.Paint(Style=skia.Paint.kStroke_Style,StrokeWidth=5.6,StrokeCap=skia.Paint.kRound_Cap).getFillPath(a,q); t.solid(xform(q,s,s,0,0),9,2.8,'round',col=col,rough=.2,metal=1.); return t
def folder(w=1250,h=1500,col='#C9A56B',q=1.2,**k):
    t=Thing(w,h,q,**k); C,H_=tex.paper(w,h,q,col,seed=61,age=.8,wave=2.); p=skia.Path(); p.addPath(rrpath(2,70,w-4,h-72,14)); p=skia.Op(p,rrpath(90,8,420,110,18),skia.PathOp.kUnion_PathOp); m=t.solid(p,5,2.,'bevel',tex=C,rough=.8); t.H+=H_*(m>127); return t
# ---------------------------------------------------------------- maps
_LAND={}
def land(fine=False):
    """the coasts of the world: fine only around Europe"""
    n='land-10m' if fine else 'land-50m'
    if n not in _LAND: import gzip; _LAND[n]=json.load(gzip.open(os.path.join(HERE,'..','maps',n+'.json.gz')))
    return _LAND[n]
class Chart:
    """a sea chart on paper. lon0 = the middle; P.xy(lon,lat) -> units on the sheet"""
    def __init__(s,w=2600,h=1750,lon0=-90.,span=300.,lat=(-36.,72.),paper='#E8DCC0',sea=None,landc='#D3BD8E',ink='#4A3A28',q=1.1,seed=71,folds=(4,2),**k):
        s.w,s.h,s.lon0,s.span=w,h,lon0,span; m=70; y_=lambda a:math.log(math.tan(math.pi/4+math.radians(a)/2)); s.y0,s.y1=y_(lat[0]),y_(lat[1]); s.m=m; t=s.t=sheet(w,h,paper,q=q,seed=seed,age=.7,wave=3.4,**k); P=skia.Path()
        for pl in land(span<60)['land']:
            for rg in pl:
                o=[rg[0][:]]
                for a in rg[1:]: x=a[0]; x-=360*round((x-o[-1][0])/360); o.append([x,a[1]])
                for k_ in (-360,0,360):
                    X=[(a[0]+k_,clamp(a[1],-80,83)) for a in o]
                    if max(x for x,_ in X)<lon0-span/2-5 or min(x for x,_ in X)>lon0+span/2+5: continue
                    Q=np.array([s.xy(*a) for a in X]); keep_=np.r_[True,np.hypot(*np.diff(Q,axis=0).T)>.0]; P.addPoly([skia.Point(float(a),float(b)) for a,b in Q[keep_]],True) if np.ptp(Q,0).max()>5 else None
        fr=skia.Path(); fr.addRect(skia.Rect.MakeLTRB(m,m,w-m,h-m)); L=P; lm=t.mask(L); z=int(m*q); lm[:z]=0; lm[-z:]=0; lm[:,:z]=0; lm[:,-z:]=0; s.L=L
        def f(cv):
            sea and cv.drawPath(fr,fill(sea,.34)); cv.save(); cv.clipPath(fr,True); [cv.drawPath(L,stroke('#5F7F8C',w_,a_)) for w_,a_ in ((26,.10),(16,.14),(8,.18))]; cv.drawPath(L,fill(landc,.92)); cv.save(); cv.clipPath(L,True); [cv.drawLine(x,0,x-h*.5,h,stroke(ink,1.,.13)) for x in range(0,int(w+h*.5),13)]; cv.restore(); cv.drawPath(L,stroke(ink,2.,.85)); cv.restore()
            for lo in range(-360,361,15):
                x,_=s.xy(lo,0)
                if m<x<w-m: cv.drawLine(x,m,x,h-m,stroke(ink,1.,.26))
            for la in range(-60,80,15):
                _,y=s.xy(lon0,la)
                if m<y<h-m: cv.drawLine(m,y,w-m,y,stroke(ink,1.,.26))
            cv.drawRect(skia.Rect.MakeLTRB(m,m,w-m,h-m),stroke(ink,3.4,.9)); cv.drawRect(skia.Rect.MakeLTRB(m-18,m-18,w-m+18,h-m+18),stroke(ink,1.4,.9)); n=int(span/5)
            for i in range(0,n,2): x0=m+(w-2*m)*i/n; [cv.drawRect(skia.Rect.MakeLTRB(x0,y,x0+(w-2*m)/n,y+9),fill(ink,.85)) for y in (m-13.5,h-m+4.5)]
        t.draw(f,t.A); t.H+=cv2.GaussianBlur((lm>127).astype(np.float32),(0,0),1.6)*2.1
        a,b=folds; X=np.arange(t.pw,dtype=np.float32); Y=np.arange(t.ph,dtype=np.float32); fo=np.zeros((t.ph,t.pw),np.float32)
        for i in range(1,a): c=t.pw*i/a; fo+=((-1)**i)*3.2*np.exp(-np.abs(X-c)/34.)[None]
        for i in range(1,b): c=t.ph*i/b; fo+=((-1)**(i+1))*3.2*np.exp(-np.abs(Y-c)/34.)[:,None]
        t.H+=fo+3.; w_=np.clip(np.abs(fo)/3.2-.86,0,1)[...,None]*3; t.C=(t.C*(1-.16*np.clip(w_,0,1))+np.array([225,238,246],np.float32)*.16*np.clip(w_,0,1)).astype(np.uint8); t.mip=None
    def xy(s,lon,lat):
        y=math.log(math.tan(math.pi/4+math.radians(lat)/2)); return s.m+(s.w-2*s.m)*((lon-s.lon0)/s.span+.5),s.h-s.m-(s.h-2*s.m)*(y-s.y0)/(s.y1-s.y0)
def rose(cv,x,y,r,ink='#4A3A28'):
    """a compass rose, printed"""
    [cv.drawCircle(x,y,a*r,stroke(ink,b,.8)) for a,b in ((1.,2.2),(.93,1.),(.62,1.2))]; [cv.drawLine(x+r*.93*math.cos(i*math.pi/36),y+r*.93*math.sin(i*math.pi/36),x+r*(.86 if i%2 else .80)*math.cos(i*math.pi/36),y+r*(.86 if i%2 else .80)*math.sin(i*math.pi/36),stroke(ink,1.2,.7)) for i in range(72)]
    for n,l,w_ in ((8,.58,.10),(4,.90,.14)):
        for i in range(n):
            a=i*2*math.pi/n+(math.pi/8 if n==8 else 0)-math.pi/2 if n==8 else i*math.pi/2; c,s_=math.cos(a),math.sin(a); tip=(x+r*l*c,y+r*l*s_); [cv.drawPath(poly([tip,(x+r*w_*(c-sg*s_),y+r*w_*(s_+sg*c)),(x,y)],True),fill(ink,.92 if sg>0 else .25)) for sg in (-1,1)]; cv.drawPath(poly([tip,(x+r*w_*(c+s_),y+r*w_*(s_-c)),(x,y),(x+r*w_*(c-s_),y+r*w_*(s_+c))],True),stroke(ink,1.2,.9))
class Thread:
    """a thread that is laid along a way from t0 for d seconds -> Thing (add it), .tip(t) -> x,y,angle in the place"""
    def __init__(s,pts,t0,d,r=5.,col='#A62A1C',z=6.,q=1.3,twist=True,e=None):
        P_=smoothway(pts,max(60,int(np.hypot(*np.diff(np.array(pts,float),axis=0).T).sum()/6))); s.P,s.t0,s.d,s.e=P_,t0,d,e or SOFT; a=P_.min(0)-40; b=P_.max(0)+40; t=s.t=Thing(b[0]-a[0],b[1]-a[1],q,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,z); g=poly(P_-a); pa=skia.Path(); skia.Paint(Style=skia.Paint.kStroke_Style,StrokeWidth=2*r,StrokeCap=skia.Paint.kRound_Cap).getFillPath(g,pa); m=t.solid(pa,r*1.9,r,'round',col=col,rough=.75); s.R=np.full((t.ph,t.pw),9.,np.float32); n=len(P_)
        for i in range(n-1): p0,p1=(P_[i]-a)*q,(P_[i+1]-a)*q; cv2.line(s.R,tuple(int(v) for v in p0),tuple(int(v) for v in p1),float((i+1)/n),int(2*r*q)+4)
        if twist: t.H+=1.1*np.sin(s.R*n*2.2)*(m>127)
        s.A0=t.A.copy(); s.k=None; t.up=s.up; s.up(-1)
    def up(s,t):
        k=float(s.e(clamp((t-s.t0)/s.d))) if t>=s.t0 else -1.
        if k!=s.k: s.k=k; s.t.A=(s.A0*np.clip((k-s.R)*400+.5,0,1)).astype(np.uint8); s.t.mip=None
    def tip(s,t): k=float(s.e(clamp((t-s.t0)/s.d))); i=int(clamp(k*(len(s.P)-1),0,len(s.P)-2)); p,q=s.P[i],s.P[min(len(s.P)-1,i+3)]; return p[0],p[1],math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
def pin(place,x,y,t0,col='#A62A1C',r=24,z=4.):
    """a pin that is pressed in at t0"""
    t=turned(2*r+4,[(0,66),(r*.35,64),(r*.7,54),(r*.92,38),(r,18)],2.4,col,.16,0.,.95,x=x,y=y,z=z); place.add(t)
    def f(tm): k=clamp((tm-t0+.30)/.30); t.on=k>0; e=1-ENTER(k); t.sc=1+e*.6; t.z=z+e*130; t.x=x+e*46; t.y=y-e*64
    place.ticks.append(f); return t
def compass(d=520,q=1.8,col=GOLD,**k):
    """a brass compass; .needle turns by itself"""
    R=d/2; t=turned(d+4,[(0,18),(R*.80,18),(R*.82,22),(R*.84,46),(R*.90,56),(R*.96,48),(R,8)],q,col,.18,1.,**k); c=t.w/2; m=t.mask(cpath(c,c,R*.81)); kk=(m.astype(np.float32)/255)[...,None]; t.C=(t.C*(1-kk)+bgr8('#EFE6CE')*kk).astype(np.uint8); t.mat(m,.3,0,0,1.); t.draw(lambda cv:rose(cv,c,c,R*.76,'#3A2C1C'),m); n=Thing(R*1.36,46,2.4,t.x,t.y,0.,t.z+26); u=n.w/2
    for sg,cl_ in ((1,'#9A2A1C'),(-1,'#E6E2D8')): p=poly([(u,8),(u+sg*(u-6),23),(u,38)],True); n.solid(p,5,3,'bevel',col=cl_,rough=.25,metal=.5)
    n.solid(cpath(u,23,9),9,5,'round',col=col,rough=.2,metal=1.); t.needle=n; n.up=lambda tm:setattr(n,'rot',-64+9*math.sin(tm*1.15)*math.exp(-((tm*1.15)%9)*.12)+2*math.sin(tm*2.7)); return t
def magnifier(d=520,q=1.6,col=GOLD,**k):
    """a reading glass: ring, lens, wooden grip"""
    L=d*1.0; t=Thing(d+L+20,d+8,q,**k); c=(d/2+4,d/2+4); R=d/2; o=cpath(*c,R); i=cpath(*c,R*.88); m=t.mask(i); t.A=np.maximum(t.A,(m*.14).astype(np.uint8)); t.C[m>127]=bgr8('#EAF2F4'); t.M[m>127]=[14,0,0,255]; y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32); r=np.hypot(x/q-c[0],y/q-c[1])/(R*.88); t.H=np.where(m>127,26+22*np.sqrt(np.clip(1-r**2,0,1)),t.H); C,_,_=tex.wood('#6A3A1C','#2C1408',seed=19); g=rrpath(d+30,d/2-22,L-24,52,24); gm=t.solid(g,44,24,'round',tex=tex.cut(C.transpose(1,0,2),t.ph,t.pw),rough=.25,coat=.7); t.solid(rrpath(d-6,d/2-13,52,34,8),36,12,'round',col=col,rough=.2,metal=1.); t.solid(skia.Op(o,i,skia.PathOp.kDifference_PathOp),48,R*.055,'round',col=col,rough=.17,metal=1.); return t
