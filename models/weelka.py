"""Weelka (the vessel): painted porcelain in the colours of his room. Seven raw vessels turn and are painted; two of them are the same: one stands high, falls and stays in pieces; the pieces of the other find each other and gold holds them.
Whatever broke (home, money, the world, learning) stands on the same table with gold in its cracks. The boat goes down, the water closes, and it comes up again"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from studio.clay import *; from studio.kit import _mul; from studio.turns import *
F=Film('films/f.json',font=('rethink-sans-700','rethink-sans-700'),style='line',accent='#F2BC55',last=1234); w=F.w; frame,N,W,H,SRC=F.frame,F.N,F.W,F.H,F.SRC
F._c=cv2.VideoCapture('films/in_i.mp4')
EASY=bez(.45,.04,.30,1.); SLOW=bez(.40,.02,.36,1.); GO=bez(.42,0,.42,1.)
MAR='marcellus-400'; PLUM,INKP,RED,BLU='#3A2636','#1A0E16','#FF2C5E','#4A86E8'
one=lambda *q:(lambda p:([p.addPath(a) for a in q],p)[1])(skia.Path())
# ------------------------------------------------ the painting
def P1(c,w_,h_,cols): [c.drawPath(xform(petal(w_*k,h_*g),1,1,0,-h_*o),fill(col)) for k,g,o,col in zip((1.,.74,.46,.20),(1.,.84,.62,.34),(0,.045,.10,.20),cols)]
def petals(s,hh,n,w_,h_,cols=(COB,WHITE,WINE,WHITE),between=True):
    s.around(n,hh,lambda c:P1(c,w_,h_,cols))
    if between: s.around(n,hh,lambda c:(c.drawCircle(0,-h_*.72,.20*w_/1.75,fill(COB)),c.drawPath(xform(leaf(h_*.36,w_*.15),1,1,0,-h_*.24,-90),fill(cols[2] if cols[2]!=WHITE else COB))),off=.5)
def diamonds(s,hh,n,a=.92,b=1.05,c1=WINE,c2=COB):
    d=lambda x,y:poly([(0,-y),(x,0),(0,y),(-x,0)],True); s.around(n,hh,lambda c:(c.drawPath(d(a,b),fill(c1)),c.drawPath(d(a*.6,b*.6),fill(WHITE)),c.drawPath(d(a*.3,b*.3),fill(c2)))); s.around(n,hh,lambda c:(c.drawPath(poly([(-a*.46,-b*1.1),(a*.46,-b*1.1),(0,-b*.6)],True),fill(c2)),c.drawPath(poly([(-a*.46,b*1.1),(a*.46,b*1.1),(0,b*.6)],True),fill(c2))),off=.5)
def vines(s,hh,n,A=.85,l=1.55,w_=.46,lw=.12): s.cv.save(); s.cv.translate(0,s.y(hh)); vine(s.cv,s.W,n,A,l=l,w=w_,lw=lw); s.cv.restore()
def stars(s,hh,n,R): 
    s.around(n,hh,lambda c:rosette(c,R)); k=R/5.1; s.around(n,hh,lambda c:([c.drawPath(xform(leaf(3.3*k,.78*k),1,1,0,0,a),fill(COB)) for a in (-90,90)],[c.drawPath(xform(leaf(2.1*k,.50*k),1,1,0,sg*1.0*k,a),fill(WINE)) for sg in (-1,1) for a in (sg*90-48,sg*90+48)],c.drawCircle(0,0,.50*k,fill(WHITE)),c.drawCircle(0,0,.36*k,fill(WINE)),[c.drawCircle(0,q,.17*k,fill(WINE)) for q in (-4.0*k,4.0*k)]),off=.5)
def hoop(s,hh,k=1.,up=False): a=[(0,.20),(.32,.07)]; [s.line(hh,w_*k,dy=(-d if up else d)*k) for d,w_ in a]; s.gold(hh,.16*k,dy=(.55 if not up else -.55)*k)
def p_ashuun(s): s.gold(.994,.42); s.line(.962,.10); s.line(.948,.05); petals(s,.806,14,1.75,4.3); s.line(.798,.20); s.gold(.781,.16); s.line(.768,.07); diamonds(s,.722,26); s.line(.680,.07); s.gold(.668,.16); s.line(.652,.20); vines(s,.585,9); s.line(.522,.20); s.line(.508,.07); stars(s,.375,8,5.1); s.line(.243,.07); s.line(.229,.20); s.gold(.212,.16); petals(s,.030,20,2.6,5.6,(COB,WHITE,COB,WINE)); s.line(.024,.16); s.gold(.012,.20)
def p_koob(s): s.gold(.985,.30); s.line(.93,.12); diamonds(s,.80,15,.72,.80); s.line(.67,.12); stars(s,.44,7,2.3); s.line(.215,.12); s.gold(.19,.12); petals(s,.02,14,1.3,1.6,(COB,WHITE,WINE,WHITE),False)
def p_dhiil(s): s.gold(.985,.26); s.line(.93,.10); petals(s,.845,12,1.0,1.6,(WINE,WHITE,COB,WHITE),False); s.gold(.805,.18); s.line(.785,.12); s.line(.735,.10); petals(s,.625,10,1.5,3.6); hoop(s,.60); vines(s,.52,6,.6,1.2,.36,.10); s.line(.455,.14); stars(s,.335,6,3.1); s.line(.215,.14); diamonds(s,.155,16,.74,.80); s.gold(.10,.16); s.line(.075,.18); s.line(.03,.10)
def p_bowl(s): s.gold(.975,.34); s.line(.90,.14); vines(s,.80,11,.55,1.1,.34,.09); s.line(.69,.12); petals(s,.20,22,2.3,5.4); s.line(.175,.16); s.gold(.14,.14); s.line(.06,.14)
def p_bottle(s): s.gold(.99,.26); s.line(.955,.09); petals(s,.70,8,.85,4.2,(COB,WHITE,WINE,WHITE)); s.line(.685,.14); s.gold(.665,.12); s.line(.60,.10); diamonds(s,.535,18,.62,.70); s.line(.475,.12); stars(s,.30,7,3.2); s.line(.165,.12); petals(s,.05,16,1.4,2.5,(COB,WHITE,COB,WINE)); s.gold(.028,.14)
def p_burner(s): s.gold(.97,.30); diamonds(s,.865,20,.80,.86); s.line(.77,.14); petals(s,.60,16,1.1,2.4,(WINE,WHITE,COB,WHITE)); s.gold(.565,.14); s.line(.44,.12); petals(s,.10,14,1.5,3.6); s.line(.085,.16); s.gold(.045,.18)
def raw(form,h,paint,q=22.,n=112,m=120,wall_=.010,seed=1):
    """a vessel that is raw clay on one side and painted porcelain on the other: turn it by 180 degrees"""
    me,sk,F_=turned(form,h,paint,q,n,m,wall_,seed=seed); A,B,M=sk.A[0].copy(),sk.B[0].copy(),sk.Mt[0].copy(); hh,ww=A.shape[:2]; e=int(hh*7/8); r=np.random.RandomState(seed); f=cv2.resize(tex.fb(1024,sc=6,oc=6,seed=seed+20),(ww//2,e)); g=cv2.resize(tex.fb(1024,sc=70,oc=3,seed=seed+21),(ww//2,e)); y=np.arange(e,dtype=np.float32); rg=sum(np.interp(y,np.linspace(0,e,k),r.rand(k))*a for k,a in ((26,.8),(90,.6),(260,.5)))[:,None]; T_=np.clip(.70+.30*(f-.5)+.16*(g-.5)+.075*(rg-.95),.2,1.2)
    A[:e,:ww//2]=np.clip(np.array(bgr8('#B67A5E'),np.float32)*T_[...,None],0,255); B[:e,:ww//2]=f*3.+g*2.6+rg*5.; M[:e,:ww//2]=(225,0,0,0); return me,Skin(img=A,bump=B,bk=.00016,mat=M,coat=1.,rough=.15,two=True),F_
# ------------------------------------------------ light and room
def boxlight(d,c,w_,h_,soft=.05,roll=0.):
    f=unit(c); r=unit(np.cross([0,1,0],f)); u=np.cross(f,r); a=math.radians(roll); r,u=r*math.cos(a)+u*math.sin(a),u*math.cos(a)-r*math.sin(a); z=d@f; x,y=(d@r)/np.maximum(z,1e-3),(d@u)/np.maximum(z,1e-3); return (z>0)*(1-sstep(w_-soft,w_+soft,np.abs(x)))*(1-sstep(h_-soft,h_+soft,np.abs(y)))
def his_light(k=.62):
    """what the glaze mirrors: a window of white light, his crimson lamp on the right, his blue one on the left"""
    def f(d):
        y=d[...,1:2]; o=bl('#2A2230',.55)+(bl('#4A4660',.55)-bl('#2A2230',.55))*np.clip(y,0,1)**.8+(bl('#160E16',.6)-bl('#2A2230',.55))*np.clip(-y,0,1)**.5
        for c,w_,h_,col,s,ro in (((-.75,.75,.65),.42,.62,'#F3F1FF',5.2,8),((.95,.25,.05),.30,.95,RED,3.4,0),((-.95,.10,-.30),.25,.9,'#3E74C8',2.4,0),((.35,.95,.25),.5,.18,'#FFE9D2',2.6,20),((.1,.35,-1.),1.2,.10,'#C04A78',1.0,0)): o=o+boxlight(d,c,w_,h_,.06,ro)[...,None]*bl(col,s)
        return o*k
    return Env(f)
GOLDS=lambda:Skin('#FFC25A',rough=.27,metal=.86,emit=.13,coat=.3)
def lacquer(): return Skin(INKP,rough=.17,coat=.7,mirror=.48)
def plumwall(w_,h_,q=150):
    """his wall: blue dusk on the left, crimson on the right"""
    n,m=int(w_*q*.5),int(h_*q*.5); x=np.linspace(0,1,n)[None,:,None]; y=np.linspace(0,1,m)[:,None,None]; a,b,c=[np.array(bgr8(v),np.float32) for v in ('#34405C','#3E2F40','#74213A')]; C=a+(b-a)*np.clip(x/.55,0,1)+(c-b)*np.clip((x-.50)/.5,0,1)**1.5; g=tex.fb(1024,sc=5,oc=6,seed=4); C=C*(.86+.30*(cv2.resize(g,(n,m))[...,None]-.35))*(1.05-.35*y); return Skin(img=np.ascontiguousarray(np.clip(C,0,255).astype(np.uint8)),bump=cv2.resize(g,(n,m)),bk=.006,rough=.88)
def flatwall(w_,h_): g=card(w_,h_); return g
def frames(S,L,z):
    """pictures on his wall, far out of focus"""
    for x,y,a,b,col,fr in L: S.add(box(a+.045,b+.045,.022,.006),paint(fr,.4,.3),(x,y-b/2-.022,z)); S.add(card(a,b),Skin(col,rough=.55,coat=.2),(x,y,z+.0235))
def lights(S,at=lambda t:(0.,.2,.1),reach=1.5,key=1.0,red=1.75,blue=1.65,dim=lambda t:1.):
    """the same three lamps everywhere; they go with the camera"""
    L=[S.sun((.52,-.72,-.62),'#FFF3E8',key,.045,reach),S.sun((-.80,-.42,.46),RED,red,.03,reach),S.sun((.80,-.40,.52),BLU,blue,.03,reach)]
    for l in L: l['dim']=dim
    S.ticks.append(lambda t:[l.__setitem__('at',np.asarray(at(t),float)) for l in L]); return L
def tile_(n,w_,h_,txt,size,at=(0,0,0),track=.12,q=26.):
    """a small porcelain tile with a gold rim and a word in blue, standing on `at`"""
    n.put(box(w_,h_,.007,.0028),paint('#F6F1EA',.16,.95),at); im=np.ascontiguousarray(printed(w_*100,h_*100,lambda cv:(cv.drawRect(skia.Rect.MakeWH(w_*100,h_*100),fill(WHITE)),cv.drawRect(skia.Rect.MakeXYWH(.42,.42,w_*100-.84,h_*100-.84),stroke(GOLD,.16)),cv.drawPath(tpath(txt,MAR,size,w_*50,h_*50+size*.355,'c',track),fill(COB))),q)[...,:3]); n.put(card(w_-.004,h_-.004),Skin(img=im,rough=.15,coat=1.),(at[0],at[1]+h_/2,at[2]+.0041),shadow=False)
def real(S,im,e,t,items=None):
    """he is always the untouched picture; only what stands before him comes from the space. Out of focus when the camera looks at something nearer"""
    f0=None
    for it in (items or [S.him]):
        if not it.on: continue
        M_=it.mat(); q,z=S.proj(e,np.array([(-it.w/2,it.h/2,0),(it.w/2,it.h/2,0),(it.w/2,-it.h/2,0),(-it.w/2,-it.h/2,0)])@M_[:,:3].T+M_[:,3])
        if (z<.1).any() or q[:,0].max()<0 or q[:,0].min()>W or q[:,1].max()<0 or q[:,1].min()>H: continue
        if f0 is None: f0=F.foot(int(round(t*F.fps)))
        M=cv2.getPerspectiveTransform(np.float32([(0,0),(W,0),(W,H),(0,H)]),np.float32(q)); f=cv2.warpPerspective(f0,M,(W,H),flags=cv2.INTER_CUBIC if abs(q[1,0]-q[0,0])>W*.9 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); zm=float(z.mean()); c=e.blur*(H/2/math.tan(math.radians(e.fov/2)))*abs(zm-e.focus)/(zm*e.focus) if e.blur>0 else 0.; lm=it.dim(t) if hasattr(it,'dim') else 1.
        iz=np.linalg.lstsq(np.c_[q,np.ones(4)],1/z,rcond=None)[0]; d=1/(iz[0]*np.arange(W,dtype=np.float32)[None]+iz[1]*np.arange(H,dtype=np.float32)[:,None]+iz[2]); m=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(m,np.int32(np.round(q*16)),255,cv2.LINE_AA,4); dp=S.dep if S.dep.shape==(H,W) else cv2.resize(S.dep,(W,H),interpolation=cv2.INTER_NEAREST); fr=(dp<d-.02).astype(np.uint8)*255
        if c>1.2: return im      # the space itself draws him softly
        fr=cv2.GaussianBlur(cv2.dilate(fr,np.ones((3,3),np.uint8)),(0,0),.8); a=(m.astype(np.float32)/255*(1-fr.astype(np.float32)/255))[...,None]*(1-clamp((c-.3)/.9)); im=cv2.convertScaleAbs(im.astype(np.float32)*(1-a)+f.astype(np.float32)*lm*a)
    return im
# ------------------------------------------------ 1. seven; two; one of them falls
XS=(-1.04,-.71,-.37,0.,.37,.71,1.04); FLOOR=-3.2; HERO=.46; T_REL,T_HIT=9.92,10.95; Z1=.115; PIV=Z1+.069
_K={}
def hero(seed=3,parts=26):
    if ('h',seed) not in _K: _K[('h',seed)]=Vessel('ashuun',HERO,p_ashuun,parts,seed=seed)
    return _K[('h',seed)].again()
def tip(t):
    """the jar that stands too high: it leans over the edge, lets go, falls"""
    lean=1.18*bez(.62,.0,.86,.55)(clamp((t-9.10)/(T_REL-9.10)))
    if t<=T_REL: return _mul(place_((XS[2],0,PIV),(math.degrees(lean),0,0)),place_((0,0,-(PIV-Z1))))
    u=(t-T_REL)/(T_HIT-T_REL); a=1.18+1.45*u; c0=(place_((0,0,PIV),(math.degrees(1.18),0,0))@np.array([0,.21,-(PIV-Z1),1.])); c=np.array([XS[2],c0[1]*(1-u)-0.0,c0[2]+.34*u]); R=place_((0,0,0),(math.degrees(a),0,9*u))[:,:3]; return np.c_[R,c-R@np.array([0,.21,0])+np.array([0,(FLOOR+.17)*(.12*u+.88*u*u),0])]
def first_():
    S=World(F,env=his_light(),fill=1.,shine=1.); S.mirror=0.; S.look=dict(vig=.20,bloom=.075,exp=1.,con=1.05); S.sway=(.0025,.22); S.ao=(.30,.80); zb=-.62; S.add(card(9.,7.6),plumwall(9.,7.6),(0,-.2,zb)); lac=lacquer()
    S.add(floor(3.6,.215-zb).moved((0,0,(.215+zb)/2)),lac); S.add(box(3.6,.050,.215-zb,.004),paint('#241019',.24,.6),(0,-.0505,(.215+zb)/2)); S.add(box(3.6,.009,.004,.001),GOLDS(),(0,-.016,.2165),shadow=False)
    s_=S.screen(.66,at=(0,.872,zb+.035),emit=1.); bw=.034; fr=paint('#F4EEE6',.16,.9)      # his picture hangs on the wall in a frame of painted tiles
    hw,hh=s_.w/2,s_.h/2
    def tile(L_): return lambda cv:(cv.drawRect(skia.Rect.MakeWH(L_,bw*100),fill(WHITE)),[cv.drawRect(skia.Rect.MakeXYWH(0,y,L_,.22),fill(COB)) for y in (.22,bw*100-.44)],[(cv.save(),cv.translate(x,bw*50),cv.drawPath(poly([(0,-.95),(.80,0),(0,.95),(-.80,0)],True),fill(WINE)),cv.drawPath(poly([(0,-.45),(.38,0),(0,.45),(-.38,0)],True),fill(WHITE)),cv.restore()) for x in np.arange(1.1,L_,2.2)],[(cv.save(),cv.translate(x,bw*50),cv.drawCircle(0,0,.26,fill(COB)),cv.restore()) for x in np.arange(2.2,L_,2.2)])
    for L_,at,rot in ((2*hw+2*bw,(0,s_.at[1]+hh+bw/2,0),0),(2*hw+2*bw,(0,s_.at[1]-hh-bw/2,0),0),(2*hh,(-hw-bw/2,s_.at[1],0),90),(2*hh,(hw+bw/2,s_.at[1],0),90)):
        im=np.ascontiguousarray(printed(L_*100,bw*100,tile(L_*100),14.)[...,:3]); S.add(box(L_,bw,.030,.004).moved((0,-bw/2,-.015)),fr,(at[0],at[1],zb+.034),(0,0,rot)); S.add(card(L_,bw),Skin(img=im,rough=.14,coat=1.),(at[0],at[1],zb+.0495),(0,0,rot))
    for a,b in ((hw,hh),(hw+bw,hh+bw)): r_=.0035; S.add(merge(*[(box(2*a+.007,.007,.007,.002).moved((0,-.0035,0)),(0,s_.at[1]+sy*b,zb+.050)) for sy in (-1,1)],*[(box(.007,2*b+.007,.007,.002).moved((0,-b-.0035,0)),(sx*a,s_.at[1],zb+.050)) for sx in (-1,1)]),gold())
    frames(S,[(-1.55,1.05,.34,.62,'#15141B','#0E0D12'),(-1.08,1.33,.26,.30,'#8E93B4','#6A6E8A'),(1.12,1.22,.30,.52,'#131218','#0C0B10'),(1.58,1.02,.36,.50,'#A89AA6','#5A4636'),(-1.98,1.18,.24,.40,'#C22E6E','#6A1C4A')],zb+.01)
    K=[('koob',.150,p_koob),('dhiil',.40,p_dhiil),None,('baaquli',.150,p_bowl),None,('qullad',.43,p_bottle),('girgire',.235,p_burner)]; V1=hero()
    tn=lambda i:4.42+.085*abs(i-3)*2; yw=[-math.degrees(math.atan2(x,2.78-(Z1 if K[i] is None else .02))) for i,x in enumerate(XS)]; rot=lambda i,t:yw[i]+180*P(t,tn(i),1.15,EASY)      # they turn: raw clay in front, painted porcelain behind
    for i,x in enumerate(XS):
        if K[i] is None: me,sk,_=raw('ashuun',HERO,p_ashuun,seed=2); it=S.add(me,sk,move=lambda t,i=i,x=x:((x,0,Z1),(0,rot(i,t)+(0 if i==2 else 0),0),1.) if (i==4 or t<6.6) else None)
        else: nm,h_,pt=K[i]; me,sk,_=raw(nm,h_,pt,seed=5+i); S.add(me,sk,move=lambda t,i=i,x=x:((x,0,.02 if i!=3 else .09),(0,rot(i,t),0),1.) if t<11.6 else None)
    # the first one, from now on in pieces that still hold
    M0=tip(T_HIT); P_=np.vstack([V1.pts[i]+V1.mid[i] for i in range(V1.n) if V1.mesh[i] is not None]); M0=M0.copy(); M0[1,3]=-(P_@M0[1,:3]).min(); fl=_K.setdefault('fall1',Fall(V1,M0,(0,-4.6,.25),(1.5,0,.3),burst=1.05,seed=2)); uu=lambda t:(lambda q:.26*q+.40*q*q)(max(0.,t-T_HIT)); S0=place_((0,FLOOR,0)); a0=tip(6.); yaw=place_((0,0,0),(0,180+yw[2],0))
    V1.put(S,pose=lambda i,t:None if t<T_HIT else fl.pose(i,uu(t)),base=lambda t:None if t<6.6 else tip(t)@np.vstack([yaw,[0,0,0,1]]) if t<T_HIT else S0)
    # brass: what the row is; one, two
    def flap(t,x,a,b=99.):      # a line grows on the edge of the shelf, then it folds down towards us and is a small tile
        if not a<t<b+.80: return None
        return (x,-.006,.2205),(-88*(1-P(t,a+.14,.80,EASY)+P(t,b,.72,EASY)),0,0),max(.002,P(t,a,.36,GO)-P(t,b+.42,.36,GO))
    tile_(Nest(S,move=lambda t:flap(t,0,3.36,5.55)),.52,.066,'TODDOBADA CAADO',3.5,(0,-.066,0))
    for i,(x,n_) in enumerate(((XS[2]-.075,'1'),(XS[4]+.075,'2'))): tile_(Nest(S,move=lambda t,x=x,i=i:flap(t,x,6.06+i*.26) if t<11.2 else None),.094,.094,n_,7.0,(0,-.094,0))
    # far below: a floor of tiles around a star
    def star_floor(cv):
        c=130.; cv.drawRect(skia.Rect.MakeWH(260,260),fill('#2C1A28')); cv.translate(c,c)
        for R_0,col in ((126,'#C9A05A'),(124.6,'#33202F'),(98,'#C9A05A'),(97,'#241722'),(60,'#C9A05A'),(59.2,'#36223A')): cv.drawCircle(0,0,R_0,fill(col))
        for i in range(24): cv.save(); cv.rotate(i*15); cv.drawPath(xform(petal(22,24),1,1,0,-99),fill('#5A2440' if i%2 else '#2E3A66')); cv.drawPath(xform(petal(13,16),1,1,0,-101),fill('#B9A7A8')); cv.drawPath(xform(petal(6.5,9),1,1,0,-102.5),fill('#5A2440')); cv.restore()
        for i in range(16): cv.save(); cv.rotate(i*22.5+11.25); d_=lambda a,b:poly([(0,-b),(a,0),(0,b),(-a,0)],True); cv.drawPath(xform(d_(9.5,15),1,1,0,-78.5),fill('#8A2A4C')); cv.drawPath(xform(d_(6,9.6),1,1,0,-78.5),fill('#B9A7A8')); cv.drawPath(xform(d_(3,5),1,1,0,-78.5),fill('#2E3A66')); cv.restore()
        cv.drawPath(starp(57,16,.72),fill('#2E3A66')); cv.drawPath(starp(49,16,.70),fill('#B9A7A8')); cv.drawPath(starp(45,16,.68),fill('#5A2440'))
        for i in range(16): cv.save(); cv.rotate(i*22.5); cv.drawPath(xform(petal(8.5,24),1,1,0,-9),fill('#B9A7A8')); cv.drawPath(xform(petal(4.6,15),1,1,0,-12),fill('#2E3A66')); cv.restore()
        cv.drawCircle(0,0,8.4,fill('#C9A05A')); cv.drawCircle(0,0,7.2,fill('#5A2440'))
    fx,fz=XS[2],.62; im=np.ascontiguousarray(printed(260,260,star_floor,7.)[...,:3]); g=cv2.resize(tex.fb(1024,sc=9,oc=6,seed=12),(im.shape[1],im.shape[0])); im=np.clip(im*(.80+.42*(g[...,None]-.5)),0,255).astype(np.uint8); fm=floor(5.2,5.2); fm.T=np.ascontiguousarray((fm.P[:,[0,2]]/5.2+.5).astype(np.float32)); S.add(fm,Skin(img=im,bump=g,bk=.004,rough=.30,coat=.35),(fx,FLOOR,fz)); S.add(floor(16,12),paint('#1E1019',.4,.3),(0,FLOOR-.004,1.))
    low=lambda t:1-.66*P(t,12.25,1.25,GO); pit=lambda t:P(t,7.4,1.4,GO)
    S.dim=lambda t:1-.63*P(t,12.10,1.25,GO); p1=S.spot((fx-.9,FLOOR+3.4,fz+1.1),(fx,FLOOR,fz),46,'#FFEBD6',2.55,.75,.07,7.); p2=S.spot((fx+2.4,FLOOR+1.0,fz-1.5),(fx,FLOOR+.1,fz),52,RED,5.2,.7,.05,7.); p3=S.spot((fx-2.5,FLOOR+1.0,fz-1.3),(fx,FLOOR+.1,fz),52,BLU,4.8,.7,.05,7.); p1['dim']=lambda t:pit(t)*low(t); p2['dim']=lambda t:pit(t)*(1-.80*P(t,12.25,1.25,GO)); p3['dim']=lambda t:pit(t)*(1-.25*P(t,12.25,1.25,GO))
    top=lambda t:1-.999*P(t,10.6,.8,GO); L=lights(S,lambda t:(0,.1,.1),1.75,.86,1.55,1.55,lambda t:(.30+.70*P(t,2.0,1.4,GO))*top(t))
    for i,x in enumerate(XS):      # one lamp after the other
        t1=2.12+.215*i; l=S.lamp((x-.05,.62 if i in(1,2,4,5) else .40,.42),'#FFEBD2',.44,.95); l['dim']=lambda t,i=i,t1=t1:P(t,t1,.55,GO)*((1. if i in (2,4) else 1-.93*P(t,5.75,.9,GO)))*top(t)
    lr=S.lamp((XS[2]-.30,.40,.36),RED,2.0,.62); lr['dim']=lambda t:P(t,6.35,.7,GO)*top(t); lb=S.lamp((XS[4]+.30,.40,.36),BLU,2.9,.62); lb['dim']=lambda t:P(t,6.57,.7,GO)*top(t)*(1-P(t,7.6,1.2,GO))
    A=Eye((0,.62,2.90),(0,.376,-.585),30,0,2.80,.010); B_=Eye((0,.605,2.66),(0,.415,-.585),30,0,2.55,.010); star=np.array([XS[2],FLOOR,fz])
    def above(t):
        """over the edge, then down after it: the place of the blow stays where it is in the picture"""
        k=bez(.45,.0,.38,1.)(clamp((t-10.25)/2.6)); k2=GO(clamp((t-12.5)/2.4)); at=np.array([star[0]+.42*k**3+.03*k2,mix(1.62,FLOOR+.60,k)+.10*k2,mix(1.02,fz+1.70,k**.85)+.40*k2]); v=star-at; a=math.atan2(at[2]-star[2],at[1]-star[1])+math.radians(mix(9.9,2.6,k)); d_=np.array([(star[0]-at[0])/max(.1,at[2]-star[2])*math.sin(a),-math.cos(a),-math.sin(a)]); ds=float(np.linalg.norm(v)); return Eye(at,at+unit(d_)*ds,mix(47,30,k),0.,ds if t>10.3 else mix(ds,1.8,1-clamp((t-9.6)/.7)),mix(.007,.012,k))
    S.go((1.62,2.65,A,dict(ease=bez(.46,.03,.36,1.))),(5.35,1.75,B_,dict(ease=GO))); tr=S.path; J=np.array([XS[2],.20,Z1]); T1=7.25; T2=9.50
    def way(t):
        if t<T1: return tr(t)
        if t>=T2: return above(t)
        C=above(T2); q=GO(clamp((t-T1)/(T2-T1))); at=B_.at*(1-q)+C.at*q; k1=GO(clamp((t-T1)/1.15)); k2=GO(clamp((t-T1-.75)/(T2-T1-.75))); d0,dj,dc=unit(B_.to-B_.at),unit(J-at),unit(C.to-C.at); d_=unit(unit(d0*(1-k1)+dj*k1)*(1-k2)+dc*k2); ds=float(np.linalg.norm(J-at)); return Eye(at,at+d_*ds,mix(30,C.fov,q),0.,mix(B_.focus,C.focus,q),mix(B_.blur,C.blur,q))
    S.path=way; S.over=lambda im,e,t:real(S,im,e,t); return S
F.shoot(first_,1.62,14.20,into=1.05,soak=soft(13))
# ------------------------------------------------ 2. on the table before him the pieces find each other; what else broke stands beside it
TY=.53; TZ=.60; JX=.60
def table(S,x0,x1): S.mirror=TY; S.add(floor(x1-x0,1.55).moved(((x0+x1)/2,TY,.20+.775)),lacquer()); S.add(box(x1-x0,.045,.03,.004),paint('#241019',.24,.6),((x0+x1)/2,TY-.0452,.205))
def his_wall(S,x0=-3.,x1=6.,z=-.66): w_=x1-x0; S.add(card(w_,4.2),plumwall(w_,4.2),((x0+x1)/2,1.2,z)); return z
def glow_on(S,skin,f,lo=.13):
    """gold that begins to shine: f(t) 0..1"""
    S.ticks.append(lambda t:skin.k.__setitem__('em',lo+f(t)))
def jar_whole(S,at,rot,seam,on=lambda t:True,seed=5):
    """the jar with gold in its cracks, all of it there"""
    V=hero(seed,24); V.put(S,base=lambda t:place_(at,(0,rot(t) if callable(rot) else rot,0)) if on(t) else None); V.seams(S,seam,.0026); return V
def second_():
    S=World(F,env=his_light(),fill=1.,shine=1.); S.look=dict(vig=.20,bloom=.075,exp=1.,con=1.05); S.sway=(.0022,.22); S.ao=(.30,.80); s_=S.screen(1.6,at=(0,.95,-.6),emit=1.); table(S,-3.,6.); z=his_wall(S)
    frames(S,[(2.05,1.62,.50,.70,'#131218','#0C0B10'),(2.80,1.46,.42,.56,'#3A2C3E','#5A4636'),(3.42,1.74,.40,.44,'#4A4C66','#3A3C50'),(4.1,1.4,.5,.7,'#C22E6E','#6A1C4A')],z+.01)
    V=hero(5,24); JP=np.array([JX,TY,TZ]); M0=place_((0,0,0),(52,20,24)); P_=np.vstack([V.pts[i]+V.mid[i] for i in range(V.n) if V.mesh[i] is not None]); M0[1,3]=-(P_@M0[1,:3]).min(); fl=_K.setdefault('fall2',Fall(V,M0,(0,-1.6,0),(1.,0,.2),burst=.60,seed=6,hop=.2)); g_=gather(V,lambda i:fl.pose(i,2.6),15.72,1.85,.46,.10)
    front=int(np.argmax([(V.mid[i][2]*1.2+V.mid[i][0]*-.25-abs(V.mid[i][1]-.27)*1.3) if V.mesh[i] is not None else -9 for i in range(V.n)])); out=V.mid*[1,0,1]; out/=np.maximum(np.linalg.norm(out,axis=1,keepdims=True),1e-6); r=R_(3); sh_=r.randn(V.n,3)
    last_=lambda t:P(t,20.75,1.10,EASY)      # the last piece comes home on "beddelaan"
    def pose(i,t):
        if t<15.72+.02:
            q=fl.pose(i,2.6); k=smooth((t-14.95)/.6)      # they are not dead: they tremble
            if k>0: q=q.copy(); q[1,3]+=.0035*k*(1+math.sin(t*9+i*2.1))*.5; q[:,:3]=rotv(sh_[i]*.012*k*math.sin(t*11+i))@q[:,:3]
            return q
        q=g_(i,t); gap=.0046*P(t,17.0,.8,GO)*(1-P(t,21.0,.95,GO))
        if q is None: q=np.c_[np.eye(3),V.mid[i]+out[i]*gap+[0,(V.mid[i][1]-.2)*gap*2.0,0]]
        if i==front:
            k=P(t,15.85,1.65,GO)*(1-last_(t)); q=q.copy(); q[:,3]+=rotv([0,-math.radians(ry(t)),0])@np.array([.150,.050+.006*math.sin(t*1.7),.105])*k; q[:,:3]=rotv(np.array([.25,.50,-.20])*k)@q[:,:3]
        return q
    ry=lambda t:20+26*GO(clamp((t-17.3)/5.2)); V.put(S,pose=pose,base=lambda t:place_(tuple(JP),(0,ry(t) if t>17.3 else 20,0)) if t<24.6 else None); sg=GOLDS()
    cen=surface(V.F,np.array(2.75),np.array(.34))[0]; far=[float(np.linalg.norm(q[len(q)//2,:0] if False else surface(V.F,q[:,0],q[:,1])[0].mean(0)-cen)) for _,q in V.lines]; mx=max(far)
    t0s=[19.70+1.45*(d/mx)**.9 for d in far]; seam_grow=lambda j,t:P(t,t0s[j],.80,GO); V.seams(S,sg,.0027,seam_grow); glow_on(S,sg,lambda t:.42*P(t,19.6,.5,GO)*(1-P(t,21.8,1.2,GO)))
    def tips(t):      # molten gold at the ends that still run
        o=[]; B=V.base(t)
        if B is None or not 19.6<t<22.3: return None
        for j,(ab,q,P0,rr) in enumerate(V.geo):
            k=seam_grow(j,t)
            if .01<k<.995: p=P0[min(len(P0)-1,int(k*(len(P0)-1)))]; o.append((*(B[:,:3]@p+B[:,3]),math.sin(math.pi*k)**.5))
        return np.array(o) if o else None
    S.dust(tips,'#FFC46A',.0055,1.6); S.dust(tips,'#FFE9C0',.0022,3.5)
    ig=S.lamp((JX,TY+.24,TZ),'#FFB85A',1.,.62); ig['dim']=lambda t:.55*P(t,19.8,1.2,GO)*(1-P(t,22.0,1.5,GO)); L=lights(S,lambda t:(S.path(t).to[0],TY+.1,TZ),1.35,.80,1.7,1.6,lambda t:1-.52*P(t,21.9,1.4,GO))
    more_(S)
    D1=Eye((.17,.885,1.66),(.575,.765,TZ),27,0,1.13,.010); D2=Eye((.10,.845,1.36),(.600,.752,TZ),25,0,.91,.010); E1=Eye((1.56,.905,2.00),(1.66,.668,TZ),30,0,1.42,.010); E2=Eye((2.44,.89,1.97),(2.41,.664,TZ),30,0,1.39,.010)
    S.go((17.35,2.10,D1,dict(ease=GO)),(19.30,2.75,D2,dict(ease=GO)),(21.50,3.15,E1,dict(ease=GO)),(23.95,5.8,E2,dict(ease=bez(.36,.10,.58,.94)))); S.over=lambda im,e,t:real(S,im,e,t); return S
# what else can break: the home, money, the world, learning. Each gets its last piece and its light on its word
QX,DX,HX,WX,BX=1.36,1.735,2.045,2.375,2.735
def broken(S,V,at,rot,t1,seam=None,r=.0020,far=.075,up=.05,grow=.9,also=0,show=lambda t:True,face=(0,0,1)):
    """a thing of pieces: one is missing until t1, then it comes home and the gold runs"""
    f=np.asarray(rotv([0,-math.radians(rot),0])@np.asarray(face,float)); sc=[(V.mid[i]*[1,0,1])@f/(np.linalg.norm(V.mid[i]*[1,0,1])+.02*V.h)-abs(V.mid[i][1]/V.h-.56)*.9 if V.mesh[i] is not None else -9 for i in range(V.n)]; lost=int(np.argmax(sc)); B0=place_(at,(0,rot,0)); seam=seam or GOLDS(); g=(V.mid*[1,0,1]); g=g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6)
    def pose(i,t):
        gap=.0032*(V.h/.2)**.5*(1-P(t,t1+.10,.75,GO)); k=1-P(t,t1-.45,1.0,EASY) if i==lost else 0.; q=np.c_[np.eye(3),V.mid[i]+g[i]*(gap+far*k)+[0,up*k+.004*k*math.sin(t*1.9+rot),0]]
        if k>0: q[:,:3]=rotv(np.array([.30,.40,-.25])*k)
        return q
    V.put(S,pose=pose,base=lambda t:B0 if show(t) else None); c=V.mid[lost]; d_=[float(np.linalg.norm(surface(V.F,q[:,0],q[:,1])[0].mean(0)-c)) for _,q in V.lines]; mx=max(d_+[1e-6]); V.seams(S,seam,r,lambda j,t:P(t,t1+.05+grow*.75*d_[j]/mx,.70,GO)); glow_on(S,seam,lambda t:.40*P(t,t1,.4,GO)*(1-P(t,t1+1.0,1.2,GO))); return V
def spotlit(S,x,t1,y=.36,col='#FFE9CC',k=.56,r=.62,dx=-.07):
    l=S.lamp((x+dx,TY+y,TZ+.30),col,k,r); l['dim']=lambda t:.16+.84*P(t,t1-.10,.65,GO); return l
def p_aqal(s):
    n=16; s.cv.drawRect(skia.Rect.MakeLTRB(-1,s.y(.10),s.W+1,s.y(.004)),fill(COB)); s.gold(.115,.24); diamonds(s,.205,26,1.05,1.15); s.line(.30,.22); s.gold(.325,.18); petals(s,.375,18,1.9,3.6,(WINE,WHITE,COB,WHITE)); s.line(.60,.24); s.gold(.625,.16); s.around(22,.70,lambda c:(c.drawPath(poly([(-1.1,.9),(0,-.9),(1.1,.9)],True),fill(COB)),c.drawPath(poly([(-.55,.62),(0,-.30),(.55,.62)],True),fill(WHITE)))); s.line(.795,.20); s.gold(.815,.16); s.around(14,.90,lambda c:c.drawPath(poly([(0,-1.0),(.85,0),(0,1.0),(-.85,0)],True),fill(WINE))); s.line(.955,.26)
    c=s.cv; c.save(); c.translate(s.W*.25,s.y(.004)); w_,h_=4.6,9.2; dr=lambda a,b:(lambda p:(p.moveTo(-a,0),p.lineTo(-a,-b*.55),p.cubicTo(-a,-b*.95,-a*.4,-b,0,-b*1.04),p.cubicTo(a*.4,-b,a,-b*.95,a,-b*.55),p.lineTo(a,0),p.close(),p)[-1])(skia.Path()); c.drawPath(dr(w_*.72,h_*1.06),fill(WHITE)); c.drawPath(dr(w_*.62,h_),fill(WINE)); c.drawPath(dr(w_*.50,h_*.93),fill(WHITE)); c.drawPath(dr(w_*.44,h_*.89),fill('#1B1420')); c.restore(); g=s.gv; g.save(); g.translate(s.W*.25,s.y(.004)); g.drawPath(dr(w_*.72,h_*1.06),stroke('#FFFFFF',.20)); g.restore()
def p_world(s):
    from studio import more as _m
    X=lambda lo:((.25-(lo-34)/360)%1.)*s.W; Y=lambda la:(90-la)/180*s.H; c=s.cv
    for la in range(-60,61,30): c.drawRect(skia.Rect.MakeLTRB(-1,Y(la)-.03,s.W+1,Y(la)+.03),fill(WINE,.55))
    for lo in range(0,360,30): c.drawRect(skia.Rect.MakeLTRB(X(lo)-.03,0,X(lo)+.03,s.H),fill(WINE,.55))
    for pl in _m.land()['land']:
        for ring_ in (pl[:1] if isinstance(pl[0][0],(list,tuple)) else [pl]):
            q=np.array(ring_,float); x=(.25-(q[:,0]-34)/360)*s.W; y=Y(q[:,1])
            for d in (-s.W,0,s.W): p_=poly(list(zip((x+d).tolist(),y.tolist())),True); c.drawPath(p_,fill(COB)); s.gv.drawPath(p_,stroke('#FFFFFF',.075))
def figure(S,at,kind,h,rot=0.,sc=1.):
    """a porcelain figure: father (macawis, white shirt, koofiyad), mother (garbasaar), child"""
    n=Nest(S,at,rot,sc); sk=paint({'aabbo':'#7A4A30','hooyo':'#84523A','gabadh':'#8A583E','wiil':'#7E4E34'}[kind],.20,.75); C=h
    def band(cv,W_,y,hh,f,m): [ (cv.save(),cv.translate((i+.5)*W_/m,y),f(cv),cv.restore()) for i in range(m)]
    if kind in('hooyo','gabadh'):
        a,b=(COB,WINE) if kind=='hooyo' else (WINE,COB); f_=[(0,0),(.205,0),(.216,.010),(.212,.10),(.196,.24),(.178,.40),(.168,.52),(.172,.62),(.160,.69),(.118,.752),(.100,.79),(.108,.85),(.112,.90),(.098,.955),(.060,.99),(.004,1.)]
        def pt(s):
            W_=s.W; s.cv.drawRect(skia.Rect.MakeWH(W_,s.H),fill(a)); y=s.y(.02); s.gold(.030,.16); s.gold(.135,.09); s.around(14,.082,lambda c:(c.drawPath(poly([(0,-.42),(.36,0),(0,.42),(-.36,0)],True),fill(WHITE)),c.drawPath(poly([(0,-.20),(.17,0),(0,.20),(-.17,0)],True),fill(b))))
            for r_,(hh,m) in enumerate(((.21,9),(.31,9),(.41,8),(.51,8),(.61,8))): s.around(m,hh,lambda c:([(c.save(),c.rotate(q*72),c.drawPath(xform(petal(.20,.34),1,1,0,-.06),fill(WHITE)),c.restore()) for q in range(5)],c.drawCircle(0,0,.075,fill(GOLD))),off=.5*(r_%2))
            s.gold(.715,.10)
    else:
        f_=[(0,0),(.128,0),(.140,.010),(.142,.10),(.146,.24),(.140,.40),(.128,.505),(.132,.52),(.150,.62),(.158,.70),(.128,.755),(.062,.785),(.046,.80),(.044,.835),(.004,.84)]
        def pt(s):
            W_=s.W; y0,y1=s.y(.50),s.y(0.); s.cv.drawRect(skia.Rect.MakeLTRB(0,y0,W_,y1),fill('#F0E6DC')); k=7
            for i in range(k*2): s.cv.drawRect(skia.Rect.MakeXYWH(i*W_/(2*k),y0,W_/(2*k)*.46,y1-y0),fill(COB if i%2 else WINE,.92))
            for j in range(6): s.cv.drawRect(skia.Rect.MakeXYWH(0,y0+(j+.35)*(y1-y0)/6,W_,(y1-y0)/6*.30),fill(COB,.62)); s.cv.drawRect(skia.Rect.MakeXYWH(0,y0+(j+.80)*(y1-y0)/6,W_,.05),fill(WHITE))
            s.gold(.505,.12); s.line(.52,.05); [s.gv.drawCircle(W_*.25,s.y(q),.055,fill('#FFFFFF')) for q in (.57,.62,.67)]; s.cv.drawRect(skia.Rect.MakeXYWH(W_*.25-.03,s.y(.755),.06,s.y(.535)-s.y(.755)),fill(COB)); s.line(.752,.10)
    me,skn,_=turned(f_,C,pt,q=60.,n=72,m=90,wall_=.004,seed=3); n.put(me,skn)
    if kind in('hooyo','gabadh'): n.put(ballm(1.,30).moved(sc=(.066*C,.080*C,.040*C)),sk,(0,.878*C,.078*C)); n.put(tube([(.072*C*math.cos(q),(.878+.088*math.sin(q))*C,(.086-.012*abs(math.cos(q)))*C) for q in np.linspace(0,2*np.pi,30)],.0050*C,6),GOLDS())
    else:
        n.put(ballm(1.,34).moved(sc=(.074*C,.088*C,.078*C)),sk,(0,.905*C,0)); n.put(ballm(1.,16).moved(sc=(.016*C,.020*C,.016*C)),sk,(0,.895*C,.078*C)); n.put(lathe([(1e-4,.050),(.058,.048),(.070,.036),(.077,.0),(.080,-.012),(.072,-.012)],40).moved(sc=C),paint(WHITE,.18,.9),(0,.952*C,0)); n.put(tube([(.0795*C*math.cos(q),.948*C,.0795*C*math.sin(q)) for q in np.linspace(0,2*np.pi,40)],.0060*C,6),paint(COB,.2,.8)); n.put(tube([(.0745*C*math.cos(q),.975*C,.0745*C*math.sin(q)) for q in np.linspace(0,2*np.pi,40)],.0035*C,6),GOLDS())
        if kind=='aabbo': n.put(ballm(1.,20).moved(sc=(.050*C,.036*C,.030*C)),paint('#1D1512',.35,.4),(0,.852*C,.052*C))
        w_=paint(WHITE,.16,.9)
        for sg in (-1,1): n.put(tube([(sg*.140*C,.700*C,.0),(sg*.178*C,.600*C,.030*C),(sg*.165*C,.510*C,.090*C),(sg*.075*C,.490*C,.142*C)],[.040*C,.036*C,.031*C,.027*C],14),w_); n.put(ballm(.030*C,16),sk,(sg*.050*C,.488*C,.148*C))
    return n
def round_card(R0,n=72): a=np.linspace(0,2*np.pi,n+1); P_=np.vstack([[0,0,0],np.stack([R0*np.cos(a),R0*np.sin(a),a*0],1)]); T_=np.c_[.5+P_[:,0]/R0*.5,.5-P_[:,1]/R0*.5]; I_=np.c_[np.zeros(n,int),1+np.arange(n),2+np.arange(n)]; return Mesh(P_,np.tile([0,0,1.],(len(P_),1)),T_,I_)
def his_plate(S,at,R1=.165,R0=.118,tilt=-7.,rot=0.,move=None,stand=True,coat=1.):
    """a plate on its stand; in it he lives"""
    n=Nest(S,at,(tilt,rot,0),1.,move); n.put(lathe([(1e-4,-.010),(R1*.6,-.012),(R1-.006,-.004),(R1,.002),(R1-.004,.006),(R0+.004,-.001),(1e-4,-.001)],72).moved(rot=(90,0,0)),paint(WHITE,.15,1.),(0,R1,0)); q=26.; D_=2*R1*100
    def rim(cv):
        cv.translate(D_/2,D_/2); a,b=R0*100,R1*100; m=22
        for i in range(m): cv.save(); cv.rotate(i*360/m); cv.drawPath(xform(petal(2.3,b-a-.9),1,1,0,-a-.35),fill(COB)); cv.drawPath(xform(petal(1.45,(b-a-.9)*.74),1,1,0,-a-.55),fill(WHITE)); cv.drawPath(xform(petal(.80,(b-a-.9)*.46),1,1,0,-a-.80),fill(WINE)); cv.rotate(180/m); cv.drawCircle(0,-b+1.15,.20,fill(WINE)); cv.restore()
        cv.drawCircle(0,0,b-.32,stroke(COB,.12))
    im=np.ascontiguousarray(printed(D_,D_,rim,q)); r_=round_card(R1-.004); n.put(r_,Skin(img=im,cut=True,rough=.15 if coat>.5 else .6,coat=coat),(0,R1,.0066),shadow=False); [n.put(tube([(a*math.cos(q_),a*math.sin(q_),0) for q_ in np.linspace(0,2*np.pi,80)],w_,8),GOLDS(),(0,R1,z_)) for a,w_,z_ in ((R1-.002,.0030,.004),(R0,.0026,.008))]
    it=n.put(round_card(R0-.001),Skin(img=np.zeros((8,8,3),np.uint8),emit=1.28,rough=.3),(0,R1,.0074),shadow=False); fx,fy=F.face; rr_=372
    def show(f): x0,y0=int(clamp(fx-rr_,0,W-2*rr_)),int(clamp(fy+26-rr_*.92,0,H-2*rr_)); it.skin.paint(cv2.resize(f[y0:y0+2*rr_,x0:x0+2*rr_],(640,640),interpolation=cv2.INTER_AREA))
    it.show=show
    if stand: n.put(merge(*[tube([(sx*.055,-.004,.030),(sx*.060,.012,.032),(sx*.060,.006,.006),(sx*.062,.10,-.014),(sx*.050,.008,-.070)],.0034,8) for sx in (-1,1)],tube([(-.06,.008,.004),(.06,.008,.004)],.0030,8)),GOLDS())
    return n
def more_(S):
    show=lambda t:21.2<t<31; dimmer=[l for l in S.lamps if l['kind']==0]
    broken(S,Vessel('aqal',.170,p_aqal,17,seed=8,nt=220,nv=110,q=20.),(QX-.02,TY,.47),0,24.05,r=.0021,far=.07,up=.06,show=show,face=(-.55,0,1)); [figure(S,(QX+dx,TY,TZ+dz),k,h,ro) for dx,dz,k,h,ro in ((-.105,.125,'aabbo',.150,14),(.040,.150,'hooyo',.138,-6),(-.032,.185,'gabadh',.088,4))]; spotlit(S,QX,24.00)
    bw=broken(S,Vessel('baaquli',.105,p_bowl,14,seed=4,nt=220,nv=100,q=22.),(DX,TY,TZ),0,24.88,r=.0017,far=.065,up=.055,show=show,face=(-.2,0,1)); r=R_(5); cm=coin3(.0205,.0036); cg=Skin('#FFC25A',rough=.30,metal=.80,emit=.16,coat=.2); q=[]
    for i in range(46): a,d,l=r.rand()*6.28,.070*math.sqrt(r.rand()),0; hh=.058+.030*(1-(d/.074)**2)*r.rand()**.6+.0; q.append((cm,(DX+d*math.cos(a),TY+hh,TZ+d*math.sin(a)),((r.rand()-.5)*50,r.rand()*360,(r.rand()-.5)*50)))
    for i in range(7): q.append((cm,(DX+.118+r.randn()*.0012,TY+i*.0037,TZ+.085+r.randn()*.0012)))
    for i in range(4): q.append((cm,(DX+.074+r.randn()*.0012,TY+i*.0037,TZ+.118+r.randn()*.0012)))
    q.append((cm,(DX-.085,TY,TZ+.125))); S.add(merge(*q),cg); spotlit(S,DX,24.80)
    his_plate(S,(HX,TY+.004,.52),rot=0.); l=S.lamp((HX-.10,TY+.36,TZ+.35),'#FFF1E0',.26,.6)
    wv=Vessel('kubad',.215,p_world,20,seed=12,nt=260,nv=130,q=30.,wall_=.007); broken(S,wv,(WX,TY+.052,.55),0,26.92,r=.0019,far=.085,up=.05,show=show,face=(-.7,0,1)); foot,fs,_=turned([(0,0),(.40,0),(.44,.06),(.40,.16),(.20,.34),(.14,.52),(.22,.74),(.40,.92),(.42,1.)],.066,lambda s:(s.line(.12,.10),s.gold(.93,.14),petals(s,.18,12,.62,.9,(COB,WHITE,WINE,WHITE),False)),q=40.,n=60,m=40,wall_=.005); S.add(foot.moved(sc=(1.9,1,1.9)),fs,(WX,TY,.55)); R_g=.1075; S.add(tube([(R_g*1.10*math.sin(a),R_g*1.10*math.cos(a),0) for a in np.linspace(-.05,math.pi+.05,60)],.0040,10),GOLDS(),(WX,TY+.052+R_g,.55),(0,-18,0)); spotlit(S,WX,26.90)
    # books, and on them the cap of somebody who has learnt
    Y0=TY
    for i,(w_,h_,d_,ro,a,b) in enumerate(((.215,.034,.150,4,COB,WINE),(.195,.030,.138,-7,WINE,COB),(.178,.030,.126,3,COB,WINE))):
        def cover(cv,w_=w_,d_=d_,a=a,b=b): W_,D_=w_*100,d_*100; cv.drawRect(skia.Rect.MakeWH(W_,D_),fill(a)); cv.drawRect(skia.Rect.MakeXYWH(.9,.9,W_-1.8,D_-1.8),stroke(GOLD,.14)); cv.save(); cv.translate(W_/2,D_/2); rosette(cv,min(W_,D_)*.30,WHITE,b); cv.restore()
        def spine(cv,w_=w_,h_=h_,a=a,b=b): W_,H_=w_*100,h_*100; cv.drawRect(skia.Rect.MakeWH(W_,H_),fill(a)); [cv.drawRect(skia.Rect.MakeXYWH(x-.10,0,.20,H_),fill(GOLD)) for x in (W_*.12,W_*.30,W_*.70,W_*.88)]; cv.save(); cv.translate(W_/2,H_/2); cv.drawPath(poly([(0,-.95),(1.5,0),(0,.95),(-1.5,0)],True),fill(WHITE)); cv.drawPath(poly([(0,-.45),(.75,0),(0,.45),(-.75,0)],True),fill(b)); cv.restore()
        n=Nest(S,(BX,Y0,.57),ro); pc=paint(a,.17,.95); n.put(box(w_,.0045,d_,.0018),pc); n.put(box(w_,.0045,d_,.0018),pc,(0,h_-.0045,0)); n.put(box(w_,h_,.0052,.0022),pc,(0,0,d_/2-.0024)); n.put(box(w_-.010,h_-.007,d_-.012,.001),paint('#EFE6D8',.5,.2),(0,.0035,-.003)); n.put(card(w_-.004,h_-.004),Skin(img=np.ascontiguousarray(printed(w_*100,h_*100,spine,40.)[...,:3]),rough=.15,coat=1.),(0,h_/2,d_/2+.0004),shadow=False); n.put(card(w_-.004,d_-.004),Skin(img=np.ascontiguousarray(printed(w_*100,d_*100,cover,24.)[...,:3]),rough=.15,coat=1.),(0,h_+.0003,0),(-90,0,0),shadow=False)
        z_=d_/2+.0016; rr_=R_(20+i); ln=[[(-w_*.33+rr_.randn()*.004,.001,z_),(-w_*.29,h_*.4,z_),(-w_*.21,h_*.62,z_),(-w_*.17,h_+.0012,z_),(-w_*.10,h_+.0016,d_*.28),(-w_*.16,h_+.0016,d_*.02),(-w_*.05,h_+.0016,-d_*.20)],[(-w_*.21,h_*.62,z_),(-w_*.05,h_*.50,z_),(w_*.06,h_*.72,z_),(w_*.12,h_+.0012,z_),(w_*.22,h_+.0016,d_*.22)],[(w_*.06,h_*.72,z_),(w_*.20,h_*.35,z_),(w_*.27,.001,z_)]]; sg=GOLDS(); glow_on(S,sg,lambda t:.40*P(t,28.05,.4,GO)*(1-P(t,29.1,1.2,GO)))
        for j,q in enumerate(ln):
            pth=smooth3(q,46); it=n.put(tube(pth,.0015*(1+.35*np.interp(np.arange(46),np.linspace(0,46,9),rr_.rand(9))),7),sg,shadow=False); full=it.mesh.I
            def gr(t,it=it,full=full,j=j,i=i):
                k=P(t,28.0+.14*i+.16*j,.75,GO); it.vis=k>.01; a_=max(1,int(k*45)); m_=Mesh.__new__(Mesh); m_.P,m_.N,m_.T=it.mesh.P,it.mesh.N,it.mesh.T; nn=45*7; m_.I=np.ascontiguousarray(full[np.r_[np.arange(a_*7),nn+np.arange(a_*7)]]); it.mesh=m_; it.on=it.on and k>.01
            S.ticks.append(gr)
        Y0+=h_+.0006
    cap=Nest(S,(BX+.004,Y0,.57),32); cp=paint('#2A3C86',.20,.85); cap.put(lathe([(1e-4,0),(.047,0),(.050,.004),(.046,.032),(1e-4,.034)],50),cp); cap.put(box(.140,.0052,.140,.0022),cp,(0,.032,0)); cap.put(merge(tube([(0,.0385,0),(.035,.0405,.028),(.066,.0385,.056),(.0715,.030,.0615),(.072,.010,.062)],.0016,8),(ballm(.0050,14),(0,.0388,0)),(lathe([(1e-4,0),(.0060,0),(.0045,.014),(.0020,.020),(1e-4,.021)],16),(.072,-.010,.062))),GOLDS()); spotlit(S,BX,28.05)
def smooth3(q,n):
    q=np.asarray(q,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,d[-1],n); return np.stack([PchipInterpolator(d,q[:,i])(u) for i in range(3)],1)
F.shoot(second_,14.20,30.55,into=1.0,soak=soft(13))
# ------------------------------------------------ 3. in those there is no despair: light inside
def lantern(S,V,f):
    """light comes through the porcelain"""
    q=V.skin.but(); M=V.skin.Mt[0].copy(); h=M.shape[0]; y=np.linspace(1.15,.55,h)[:,None]; M[...,2]=np.clip(205*y*(1-M[...,1]/255.),0,255); q.Mt=pyr(np.ascontiguousarray(M)); q.k['em']=.001
    for i in V.items:
        if i is not None: i.skin=q
    S.ticks.append(lambda t:q.k.__setitem__('em',max(.001,f(t)))); return q
def third_():
    S=World(F,env=his_light(),fill=1.,shine=1.); S.look=dict(vig=.20,bloom=.085,exp=1.,con=1.05); S.sway=(.0,.22); S.ao=(.30,.80); S.screen(1.6,at=(0,.95,-.6),emit=1.); table(S,-3.,3.); his_wall(S,-3.,3.); sg=GOLDS(); V=jar_whole(S,(JX,TY,TZ),46.,sg,seed=5); li=lambda t:P(t,32.50,1.20,GO); lantern(S,V,lambda t:.52*li(t))
    glow_on(S,sg,lambda t:1.9*li(t)); i1=S.lamp((JX,TY+.20,TZ),'#FFB45A',2.6,.80); i1['dim']=lambda t:.07+.93*li(t); i2=S.lamp((JX-.02,TY+.50,TZ+.02),'#FFC070',.8,.9); i2['dim']=li; b_=S.spot((JX,TY+.30,TZ),(JX-.02,TY+1.4,TZ),30,'#FFC477',2.2,.95,.05,1.6,beam=.55,shadow=False); b_['dim']=li; i3=S.lamp((JX-.15,TY+.17,TZ+.20),'#FFB868',1.9,.62); i3['dim']=lambda t:.05+.95*li(t)
    [figure(S,(JX+dx,TY,TZ+dz),k,h,ro) for dx,dz,k,h,ro in ((-.330,.10,'aabbo',.175,30),(-.245,.165,'hooyo',.160,22),(-.300,.205,'gabadh',.104,32))]
    V0=np.vstack([p_[2][::3] for p_ in V.geo]); B=place_((JX,TY,TZ),(0,46.,0)); Pq=V0@B[:,:3].T+B[:,3]; S.dust(lambda t:Pq if li(t)>.01 else None,'#FFB85A',.004,lambda t:.34*li(t)); lights(S,lambda t:(JX-.2,TY+.1,TZ),1.0,.80,1.7,1.6,lambda t:1-.58*li(t)); S.go((90,1,None)); S.over=lambda im,e,t:real(S,im,e,t); return S
F.shoot(third_,30.55,34.45,into=1.10,soak=soft(13))
# ------------------------------------------------ 4. the boat, the deep, and up again
BL,BB,BH=2.5,.86,.40
def hull(u,v,off=0.):
    """a point of the boat's side: u -1 (stern) .. 1 (bow), v 0 (keel) .. 1 (rim)"""
    u,v=np.asarray(u,float),np.asarray(v,float); b=BB/2*(1-np.abs(u)**2.5)**.80; rim=BH*(1+.30*np.abs(u)**2.2+.42*np.clip(u,0,1)**2.6); keel=BH*(.0+.34*np.abs(u)**4); y=keel+(rim-keel)*v; x=BL/2*u*(.80+.20*v)+BL*.055*np.clip(u,0,1)**3*v; return x,y,(b+off)*np.clip(v,1e-4,1)**.52
def boat(S,move):
    n=Nest(S,move=move); u=np.linspace(-1,1,90); v=np.linspace(0,1,26); U,V_=np.meshgrid(u,v); X,Y,Z=hull(U,V_)
    def pt(cv):
        W_,D_=250.,60.; cv.drawRect(skia.Rect.MakeWH(W_,D_),fill(WHITE)); cv.drawRect(skia.Rect.MakeXYWH(0,D_*.66,W_,D_),fill(COB)); cv.drawRect(skia.Rect.MakeXYWH(0,D_*.63,W_,.9),fill(GOLD)); cv.drawRect(skia.Rect.MakeXYWH(0,1.2,W_,1.3),fill(WINE)); cv.drawRect(skia.Rect.MakeXYWH(0,3.1,W_,.35),fill(COB)); cv.drawRect(skia.Rect.MakeXYWH(0,D_*.36,W_,.5),fill(COB)); cv.drawRect(skia.Rect.MakeXYWH(0,D_*.39,W_,1.2),fill(WINE))
        for i in range(27):
            x=(i+.5)*W_/27; cv.save(); cv.translate(x,D_*.205); d=lambda a,b:poly([(0,-b),(a,0),(0,b),(-a,0)],True); cv.drawPath(d(3.9,6.0),fill(COB)); cv.drawPath(d(2.7,4.2),fill(WHITE)); cv.drawPath(d(1.6,2.5),fill(WINE)); cv.restore()
            for sy in (-1,1): cv.save(); cv.translate(x+W_/54,D_*.205+sy*3.9); cv.drawPath(poly([(-1.7,sy*1.7),(1.7,sy*1.7),(0,-sy*1.7)],True),fill(WINE)); cv.restore()
        for i in range(20): cv.save(); cv.translate((i+.5)*W_/20,D_*.60); cv.drawPath(petal(5.4,8.2),fill(COB)); cv.drawPath(xform(petal(3.8,6.2),1,1,0,-.6),fill(WHITE)); cv.drawPath(xform(petal(2.0,3.6),1,1,0,-1.2),fill(WINE)); cv.restore()
    im=np.ascontiguousarray(printed(250,60,pt,9.)[...,:3]); hs=Skin(img=im,rough=.15,coat=1.,two=False); T_=np.stack([(U+1)/2,1-V_],-1); ins=paint('#EFE7DB',.22,.8)
    for sd in (1,-1): n.put(grid(np.stack([X,Y,Z*sd],-1)[::-1],T_[::-1],sd<0),hs); Xi,Yi,Zi=hull(U,V_,-.022); n.put(grid(np.stack([Xi,Yi+.012*(1-V_),np.maximum(Zi,0)*sd],-1)[::-1],T_[::-1],sd>0),ins); n.put(tube(np.stack([X[-1],Y[-1]+.004,Z[-1]*sd],-1),.0145,10),GOLDS())
    for x_ in (-.66,-.33,.33,.66): hw=float(hull(x_/(BL/2)*1.06,.62)[2]); n.put(box(.10,.018,hw*2*.80,.004).moved((x_,BH*.66,0)),paint('#C9A27A',.3,.6))
    n.put(box(BL*.50,.014,BB*.34,.004).moved((0,BH*.22,0)),paint('#B98F68',.35,.5))
    mx=.36; n.put(tube([(mx,BH*.10,0),(mx+.10,1.62,0)],[.024,.016],14),paint(WHITE,.16,.95)); [n.put(tube([(mx+.10*q+.026*math.cos(a),BH*.1+(1.52)*q,.026*math.sin(a)) for a in np.linspace(0,2*np.pi,24)],.005,6),GOLDS()) for q in (.22,.5,.8,.99)]
    P0,P1_,P2=np.array([1.16,.66,.03]),np.array([-.56,2.02,.03]),np.array([-.92,.66,.20]); n.put(tube([P0+(P1_-P0)*q-[0,.05*math.sin(math.pi*q),0] for q in np.linspace(-.03,1.03,24)],[.015]*24,10),paint('#C9A27A',.3,.6)); a,b=np.meshgrid(np.linspace(0,1,40),np.linspace(0,1,34)); top=P0[None,None]+(P1_-P0)[None,None]*a[...,None]-np.stack([a*0,.05*np.sin(np.pi*a),a*0],-1); bot=P0[None,None]+(P2-P0)[None,None]*a[...,None]; Q=top*(1-b[...,None])+bot*b[...,None]; Q[...,2]+=.23*np.sin(np.pi*np.clip(a,0,1)**.8)*np.sin(np.pi*b**.85)
    def sl(cv): cv.drawRect(skia.Rect.MakeWH(100,100),fill('#F7F0E6')); [cv.drawRect(skia.Rect.MakeXYWH(0,y,100,h_),fill(c)) for y,h_,c in ((8,2.2,COB),(12,.8,WINE),(80,.8,WINE),(83,3.,COB))]; cv.save(); cv.translate(60,45); cv.scale(1.,1.25); rosette(cv,15,COB,WINE); cv.restore()
    n.put(grid(Q,np.stack([a,b],-1)),Skin(img=np.ascontiguousarray(printed(100,100,sl,12.)[...,:3]),rough=.42,coat=.25,through=.40,two=True)); n.put(merge(tube([P1_,(-.98,BH*1.2,0)],.0035,5),tube([P2,(-.86,BH*1.25,.06)],.0035,5),tube([(mx+.10,1.62,0),(1.20,BH*1.55,0)],.0035,5)),flat('#C9B79A')); return n
def jar_at(S,mat,em=None,on=lambda t:True,seam=None):
    sg=seam or GOLDS(); V=hero(5,24); V.put(S,base=lambda t:mat(t) if on(t) else None); V.seams(S,sg,.0027); 
    if em: glow_on(S,sg,lambda t:1.4*em(t)); lantern(S,V,lambda t:.40*em(t))
    return V
T_IN,T_OUT=36.05,40.0      # the water closes; the water opens
def sea_(sky_,col,size=3.0,amp=1.,seed=5,fog=.02,fogc='#2A1E3A',k=1.):
    S=World(F,sky=sky_,env=sky_.env(k),fill=.9,shine=1.1,fog=fog,fogc=fogc); S.mirror=0.; wt=water(None,col,size=size,rough=.07,amp=amp,mirror=.92,seed=seed); S.add(floor(120,120),wt); S.ticks.append(wt.tick); S.look=dict(vig=.24,bloom=.09,exp=1.05,con=1.06); S.ao=(.30,.7); S.sway=(.004,.30); return S
def storm_():
    sk=sky('#0A0F28','#262450','#A8304E',ground='#100E1E',stars=.0,clouds=.72,cloud='#7A5A82',sun=((.80,.06,-.60),'#FF4E66',.30,2.2),seed=9,k=.80,curve=.36); S=sea_(sk,'#10183A',3.6,.95,5,.022,'#3A2646',1.25); dn=lambda t:bez(.50,.0,.50,1.)(clamp((t-34.55)/2.2))
    def mv(t): k=dn(t); q=t*1.9; return (.10*math.sin(t*.7)-.10*k,-.085+.030*math.sin(q)-1.75*k**1.35,0),(5*math.sin(q*.8+.6)+10*k,-24+3*math.sin(t*.5),3.6*math.sin(q*.62)+24*k**.9),1.
    bt=boat(S,mv); jar_at(S,lambda t:(lambda B:_mul(B,place_((-.14,BH*.235,0),(0,40,0))))(place_(*mv(t))),lambda t:.10); r=R_(3)
    S.sun((.50,-.60,-.62),'#D9E0FF',.95,.04,2.6,(0,.5,0)); S.sun((-.86,-.28,-.10),'#FF4A68',2.1,.04,2.6,(0,.5,0)); S.sun((.7,-.35,.6),BLU,1.3,.04,2.6,(0,.5,0)); drops=r.rand(420,4)
    def spray(t): d=drops.copy(); u=(d[:,3]+t*.55)%1.; P_=np.stack([-4.5+9*d[:,0]+1.4*u,2.6-3.0*u*(.8+.4*d[:,1]),-1.6+4.2*d[:,2],np.full(len(d),1.)],1); return P_
    S.dust(spray,'#C9CFF0',.0035,.30); ring=np.linspace(0,2*np.pi,200)
    for j in range(3):      # rings around the boat that goes down
        def rg(t,j=j): k=clamp((t-34.9-.42*j)/2.2); return None if not 0<k<1 else np.stack([BL*.50*np.cos(ring)*(1+.55*k),ring*0+.004,.50*np.sin(ring)*(1+1.1*k),np.full(200,.9*(1-k)**1.4*min(1.,k*6))],1)
        S.draw(rg,'#C9CFF0',.017,.34,one=True)
    S.path=Trip(Eye((-.55,.86,5.15),(.04,.80,0),30,0,5.1,.012),(33.3,3.6,Eye((-.28,.56,4.05),(.03,.46,0),30,0,4.0,.012),dict(ease=GO))); return S
def rock(r0,seed): m=ballm(1.,30); q=m.P.copy(); r=np.random.RandomState(seed); d=sum(np.sin(q@r.randn(3)*f+r.rand()*6)*a for f,a in ((1.7,.16),(3.1,.10),(6.,.05),(11.,.025))); P_=q*(1+d)[:,None]*np.array([1.15,.86,1.])*r0; I_=m.I; nn=np.zeros_like(P_); fc=np.cross(P_[I_[:,1]]-P_[I_[:,0]],P_[I_[:,2]]-P_[I_[:,0]]); [np.add.at(nn,I_[:,k],fc) for k in range(3)]; nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); s_=np.sign((nn*P_).sum(1).mean()); return Mesh(P_,nn*s_,m.T,I_)
def deep_():
    top=lambda d:np.clip(d[...,1:2],0,1); dk=lambda t:1-.62*P(t,37.35,1.3,GO)+.62*P(t,39.0,.9,GO); up=lambda t:P(t,38.95,1.0,GO)
    env=Env(lambda d:bl('#0A1838',.8)+(bl('#7FB2E8',1.7)-bl('#0A1838',.8))*top(d)**2.2+np.clip(-d[...,1:2],0,1)*0); S=World(F,env=env,fill=1.25,shine=1.,fog=.175,fogc='#102248'); S.look=dict(vig=.30,bloom=.12,exp=1.12,con=1.06); S.ao=(.30,.7); S.sway=(.006,.30); S.dim=dk; S.fogc='#12264C'
    f1=tex.fb(1024,sc=7,oc=3,seed=31); f2=tex.fb(1024,sc=11,oc=3,seed=32); c1=np.clip(1-np.abs(f1-.5)*13,0,1)**1.6; c2=np.clip(1-np.abs(f2-.5)*13,0,1)**1.6; ca=np.clip(c1*.75+c2*.6,0,1); im=np.clip(np.array(bgr8('#2C5FA8'),np.float32)*(.55+.45*f1[...,None])+np.array([255,248,236],np.float32)*ca[...,None]*.95,0,255).astype(np.uint8); sf=Skin(img=im,emit=1.5,rough=.9,size=6.,two=True); g=floor(70,70); S.add(g,sf,(0,2.7,0),(180,0,0),shadow=False); S.ticks.append(lambda t:(sf.off.__setitem__(0,.013*t),sf.off.__setitem__(1,.019*t)))
    S.add(card(90,60),glow('#0B1836',1.),(0,-6,-26),shadow=False); cau=np.ascontiguousarray(cv2.resize(cv2.cvtColor((np.clip(.10+ca,0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR),(512,512),interpolation=cv2.INTER_AREA)); r=R_(6)
    for x,z_,a,k in ((-1.7,-1.2,18,5.),(.5,-.6,15,7.),(2.3,-1.9,17,4.6),(-.3,.7,11,5.)): S.spot((x*1.35,3.6,z_-.7),(x*.45,-2.4,z_*.4+.2),a,'#BFE0FF',k,.75,.10,9.,beam=.055,shadow=True,img=cau)
    S.sun((.30,-.92,-.30),'#CFE4FF',1.25,.08,1.8,(0,.2,0)); S.sun((-.85,-.15,.35),'#FF4A78',.55,.04,1.6,(0,.2,0)); S.air=(30,11.,.55,.8)
    sink=lambda t:1.18-1.62*bez(.30,.10,.45,1.)(clamp((t-35.4)/3.6)); ris=lambda t:2.55*bez(.62,.0,.80,.72)(clamp((t-39.0)/1.35))
    def jm(t): a=clamp((t-35.4)/3.6); return place_((.05*math.sin(t*.9),sink(t)+ris(t)-.23,.10),(16*math.sin(t*.62+.4)*(1-.8*up(t)),40+18*(t-36),13*math.sin(t*.51)*(1-.8*up(t))+10*(1-up(t))))
    jl=lambda t:.10+.90*up(t); jar_at(S,jm,jl); l=S.lamp((0,0,0),'#FFBE72',2.4,1.5); S.ticks.append(lambda t:(l.__setitem__('at',jm(t)@np.array([0,.25,0,1.])),l.__setitem__('dim',jl(t))))
    boat(S,lambda t:((-1.55-.12*(t-36),.55-.62*(t-35.6)*.62,-2.3),(20+6*(t-36),30+3*(t-36),-32-7*(t-36)),1.))
    sk_=[Skin(c,img=tex.stone_() if False else None,rough=.86) for c in ('#2B2A38','#352C3C','#23283A')]
    for i,(x,z_,r0,t0,v0) in enumerate(((-.98,.05,.28,35.70,.86),(.92,-.50,.36,35.90,.84),(.22,-1.45,.44,35.50,.80),(1.42,.40,.22,36.20,.92),(-.56,.62,.17,36.55,.94),(-1.95,-1.2,.40,36.10,.76),(2.15,-1.6,.46,36.35,.78),(-.10,-.95,.30,37.0,.86))): ax=r.randn(3)*16; S.add(rock(r0,40+i),sk_[i%3],move=lambda t,x=x,z_=z_,t0=t0,v0=v0,ax=ax:((x+.05*math.sin(t+x),2.9-v0*(t-t0)*1.05,z_),tuple(ax*(t-t0)),1.) if t>t0-.25 else None)
    b=r.rand(260,4)
    def bub(t): j=jm(t)[:,3]; u=(b[:,3]+t*(.22+.12*b[:,0]))%1.; rr=.10+.55*u*b[:,1]; a=b[:,2]*6.28+t*.6; return np.stack([j[0]+rr*np.cos(a)*.7,j[1]+.30+2.3*u,j[2]+rr*np.sin(a)*.7,np.clip(1.2-u,0,1)*(.35+.65*b[:,0])],1)
    S.dust(bub,'#CFE6FF',.0052,.55); S.dust(lambda t:np.c_[(b[:,:3]-.5)*[6,4.6,4]+[.05*math.sin(t*.4),.03*math.sin(t*.3),0],.3+.7*b[:,3]],'#BFD8F5',.0032,.34)
    S.path=Trip(Eye((.06,.70,2.62),(-.10,.62,0),32,0,2.55,.013),(36.0,2.9,Eye((-.16,-.24,2.28),(-.08,-.33,0),32,0,2.2,.013),dict(ease=GO)),(38.95,1.45,Eye((-.05,1.55,2.30),(-.02,1.72,0),32,0,2.2,.013),dict(ease=bez(.55,.02,.75,.75)))); return S
def dawn_():
    sk=sky('#3B3F78','#B0587E','#FFC384',ground='#3A2436',stars=.0,clouds=.55,cloud='#FFB9A6',sun=((.185,.035,-.98),'#FFC27A',2.6,3.0),seed=4,k=.90); S=sea_(sk,'#33305C',2.8,.62,8,.006,'#E59A86',1.0); S.look=dict(vig=.18,bloom=.11,exp=1.0,con=1.05)
    y_=lambda t:-.52+.44*bez(.16,.72,.30,1.)(clamp((t-39.72)/1.15))+.012*math.sin((t-40)*2.6); jm=lambda t:place_((-.33,y_(t),.0),(3.*math.sin((t-39.7)*2.3)*math.exp(-(t-39.7)*.5),32+9*(t-40),4.2*math.sin((t-39.7)*1.9+1)*math.exp(-max(0,t-39.7)*.45))); jl=lambda t:1.-.35*P(t,40.3,.8,GO); jar_at(S,jm,jl); l=S.lamp((-.33,.05,.02),'#FFBE72',2.1,1.2); l['dim']=jl
    S.sun((-.42,-.24,.70),'#FFC58A',2.5,.04,1.5,(-.2,.2,0)); S.sun((.62,-.52,-.58),'#E9E4FF',.62,.05,1.5,(-.2,.2,0)); his_plate(S,(.46,-.055,-.55),R1=.305,R0=.222,tilt=0,move=lambda t:((.46,-.105+.055*P(t,39.7,1.5,GO)+.006*math.sin(t*1.7),-.55),(0,-6,0),1.),stand=False,coat=.15)
    r=R_(8); n=420; a=r.rand(n)*6.28; v=np.stack([np.cos(a)*(.25+.75*r.rand(n))*.55,1.15+1.35*r.rand(n)**1.3,np.sin(a)*(.25+.75*r.rand(n))*.55],1); t0=39.80+.30*r.rand(n)**1.5; p0=np.stack([-.33+np.cos(a)*.15,a*0,np.sin(a)*.15],1)
    def drops(t): u=np.maximum(0,t-t0)*.62; P_=p0+v*u[:,None]; P_[:,1]-=4.9*u*u; k=(t>t0)&(P_[:,1]>0); return np.c_[P_,(.35+.65*r2)*k][k] if k.any() else None
    r2=r.rand(n); S.dust(drops,'#FFE6CC',.0042,1.5); ring=np.linspace(0,2*np.pi,200)
    for j in range(4):
        def rg(t,j=j): k=clamp((t-39.86-.26*j)/1.9); q=.15+.95*k**.8; return None if not 0<k<1 else np.stack([-.33+q*np.cos(ring),ring*0+.003,q*np.sin(ring),np.full(200,(1-k)**1.5*min(1.,k*8))],1)
        S.draw(rg,'#FFE3C6',.0068,.42,one=True)
    W0=lambda i:lambda t:(lambda B,q:np.array([(*(B[:,:3]@(q+[0,-.16*((t*1.3+i*.37)%1),0])+B[:,3]),1.)]) if t<41 else None)(jm(t),np.array([.17*math.cos(i*1.9),.20+.02*(i%3),.17*math.sin(i*1.9)]))
    S.path=Trip(Eye((-.02,.27,2.02),(.035,.215,-.1),30,0,2.0,.010),(39.5,2.2,Eye((.02,.30,1.86),(.055,.205,-.1),30,0,1.85,.010),dict(ease=bez(.30,.2,.4,1.)))); return S
def waterline(up=False,seed=3):
    """the water comes up over the camera (or runs down from it)"""
    X=np.arange(W,dtype=np.float32); yy=np.arange(H,dtype=np.float32)[:,None]
    def f(A,B,k):
        k=clamp(k); e=k*k*(3-2*k); y0=(H*1.16-e*H*1.34) if not up else (-H*.16+e*H*1.34); L_=y0+34*np.sin(X/W*7.1+k*5.)+17*np.sin(X/W*15.3-k*7.+1)+8*np.sin(X/W*31+k*9.); d=yy-L_[None]; low,high=(B,A) if not up else (A,B)      # under the line is the deep, above it the air
        m=np.clip(d/5.+.5,0,1); wb=np.exp(-np.maximum(d,0)/70.)*(d>0); dx=(wb*26*np.sin(d/19.+X[None]/90.+k*12)).astype(np.float32); mx=np.broadcast_to(X[None],(H,W)).astype(np.float32); my=np.broadcast_to(yy,(H,W)).astype(np.float32); lo_=cv2.remap(low,mx+dx,my-wb.astype(np.float32)*30,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); hi=high.astype(np.float32); o=hi*(1-m[...,None])+lo_.astype(np.float32)*m[...,None]; g=np.exp(-((d-3)/5.5)**2)*.85+np.exp(-((d-16)/20.)**2)*.28*(d>-20); sh_=np.exp(-((d+10)/9.)**2)*.30; return cv2.convertScaleAbs(np.maximum(o*(1-sh_[...,None])+g[...,None]*np.array([255,240,226],np.float32)*.75,0))
    return f
F.shoot(storm_,34.45,36.75,into=1.25,soak=waterline()); F.shoot(deep_,36.75,40.60,into=1.15,soak=waterline(True)); F.shoot(dawn_,40.60,41.3)
_capt=F.capt      # his name stands on the left at the beginning: the first words go beside it
F.capt=lambda cv,t,y,size,al=1.,cloud=True,**k:_capt(cv,t,y,size,al,cloud,cx=1300 if t<1.94 else 800 if 28.63<=t<34.08 else None,**k)
F.say(['Maanta, mawduuceennu','waa [toddobada] caado','ee qofka noloshiisa','[beddesha.]','Isbeddelku waa [labo.]','Mid, isagoo meel [sare] jooga nolosha,','buu [hoos] u soo dhacaa,','kadibna waa [quustaa] oo dib uma soo noqdo.',
    'Dadka qaar isma [dhiibaan,]','way [soo~laabtaan.]*2','Wax kastoo noloshooda ka [kharribmay,]',"go'aan [adag] bay ku qaataan",'inay [beddelaan.]','Waxay doonto ha noqoto,','ama [qoys] ha noqoto,','ama [dhaqaale] ha noqoto,','ama hawlaha kale ee [dunida,]','kay doonto ha noqoto, [waxbarashadiisa,]',
    'wax uun baa laga yaabaa inay tahay.','Shaygay doontaba ha noqotee,','kuwaas [quusi] kuma jirto.','Waa laga yaabaa [doontu] inay la [degto,]','waa laga yaabaa','[dhibaatooyinka] adduunka inay [hafiyaan,]','laakiin [kor] bay u [soo~noqdaan.]*2'])
if __name__=='__main__': F.main()
