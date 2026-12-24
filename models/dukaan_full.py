"""Dukaan (full, calm): one wall machine in her own bright room. How money is made = a machine nobody explains; a business goes up in a lift and does not know which door; the switch says HAA; then the machine runs and the shop opens"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from studio.kit import *; from studio.kit import _mul; from studio.turns import *
F=Film('films/dukaan.json',font=('big-shoulders-display-800','big-shoulders-display-800'),style='box',accent='#C98A1E'); w=F.w; frame,N,W,H,SRC=F.frame,F.N,F.W,F.H,F.SRC
BIG='big-shoulders-display-800'; GRN,GRD,AMB,CRE,INK,ORA='#2C5A3E','#1D3A2A','#D98A18','#EFE1CE','#1A1612','#C24A22'
def OAK(size=1.2,seed=1): return wood('#C9A078','#A67C54',size,seed=seed,gloss=.38)
one=lambda *q:(lambda p:([p.addPath(a) for a in q],p)[1])(skia.Path())
crc=lambda x,y,r:(lambda p:(p.addCircle(x,y,r),p)[1])(skia.Path())
EASY=bez(.45,.04,.30,1.); SLOW=bez(.40,.02,.36,1.)
def B(q): q=clamp(q); return 1+1.75*(q-1)**3+.75*(q-1)**2      # arrives with a small swing
def ncut(n,S,path,depth,k,face,at=(0,0,0),rot=(0,0,0),move=None,**q):
    g=S.cut(path,depth,k,face,**q)
    for i in g.L: i.lo=(at,rot,1.); i.mv=move; n.L.append(i)
    return g
def face_(n,w_,h_,draw,at,q=5.,bg=CRE,rough=.25,emit=0.,move=None,rot=(0,0,0),shadow=False):
    """a printed plate: draw(cv) in centimetres, 0,0 = its middle"""
    def d(cv): cv.translate(w_*50,h_*50); draw(cv)
    a=printed(w_*100,h_*100,d,q,bg)[...,:3]; return n.put(card(w_,h_),Skin(img=np.ascontiguousarray(a),rough=rough,coat=.5,emit=emit),at,rot,move=move,shadow=shadow)
def lettering(txt,size,y=0.,col=INK,font=BIG,track=.03): return lambda cv:cv.drawPath(tpath(txt,font,size,0,y+size*.36,'c',track),fill(col))
def lit(it,f,base=.0):
    """a skin that is switched: f(t) 0..1"""
    it.skin=it.skin.but(); e=it.skin.k['em'] or 1.; c=it.skin.col.copy(); it.S_=lambda t:(it.skin.k.__setitem__('em',e*(base+(1-base)*f(t))),setattr(it.skin,'col',c*(.22+.78*f(t)))); return it.S_
ICO=dict(globe=lambda:one(crc(0,0,5),oval_(0,0,2.2,5),poly([(-5,0),(5,0)]),poly([(-4.3,-2.6),(4.3,-2.6)]),poly([(-4.3,2.6),(4.3,2.6)])),play=lambda:poly([(-3,-4.4),(4.6,0),(-3,4.4)],True),cam=lambda:one(rrp(-5,-3.4,10,7.4,1.6),crc(0,.3,2.2),poly([(-2,-3.4),(-1.2,-4.8),(1.2,-4.8),(2,-3.4)])),chat=lambda:one(rrp(-5,-4.4,10,7,2.2),poly([(-2.2,2.6),(-3.2,5.2),(.6,2.6)])),cart=lambda:one(poly([(-5.4,-3.8),(-3.8,-3.8),(-2.2,2.),(3.8,2.),(5,-2.2),(-3.3,-2.2)]),crc(-1.4,4.1,.9),crc(3.,4.1,.9)),pin=lambda:one(pinp(),crc(0,-1.6,1.6)),phone=lambda:one(rrp(-2.8,-5,5.6,10,1.2),poly([(-.8,3.6),(.8,3.6)])),star=lambda:star_(5.4,5,.45))
def oval_(x,y,a,b): p=skia.Path(); p.addOval(skia.Rect.MakeLTRB(x-a,y-b,x+a,y+b)); return p
def pinp(): p=skia.Path(); p.moveTo(0,5.4); p.cubicTo(-1.6,2.6,-4.2,.8,-4.2,-1.6); p.arcTo(skia.Rect.MakeLTRB(-4.2,-5.8,4.2,2.6),180,180,False); p.cubicTo(4.2,.8,1.6,2.6,0,5.4); p.close(); return p
zrod=lambda r,l,b=.0:rodm(r,l,28,b).moved(rot=(90,0,0))      # a pin that looks at us
def doll(n,at,h,rot=0.,dress='#C99F77',scarf='#15131A',move=None):
    """you: a wooden figure without a face, covered"""
    m=n.nest(at,rot,1.,move); r=h*.22; m.put(lathe([(1e-4,0),(r*1.10,0),(r*1.14,.02*h),(r*1.06,h*.18),(r*.90,h*.40),(r*.70,h*.58),(1e-4,h*.60)],40),paint(dress,.40,.35)); m.put(lathe([(r*1.02,h*.36),(r*1.08,h*.375),(r*1.02,h*.46),(r*.80,h*.585),(r*.66,h*.66),(r*.78,h*.76),(r*.80,h*.83),(r*.68,h*.93),(r*.36,h*.995),(1e-4,h*1.01)],44),paint(scarf,.55,.12).but(two=True)); m.put(ballm(1.,28).moved(sc=(r*.50,h*.112,r*.30)),paint('#7C4C30',.40,.25),(0,h*.795,r*.585)); return m
def awning(w_,d_,h_,cols,n=12,drop=.12,seed=0):
    u=np.linspace(0,1,8*n+1); v=np.linspace(0,1,9); U,V_=np.meshgrid(u,v); P_=np.stack([(U-.5)*w_,-h_*V_-.10*h_*np.sin(np.pi*V_),V_*d_],-1); fl=np.stack([(U-.5)*w_,-h_-drop*V_*(.72+.28*np.abs(np.cos(U*np.pi*n))),np.full_like(U,d_)+.004*np.sin(U*40)],-1); return merge(grid(P_,np.stack([U,V_],-1),True),grid(fl,np.stack([U,V_],-1))),Skin(img=stripes(cols,n),rough=.85,through=.3,two=True)
RC=.058
WAY=np.array([(-.62,4.4),(-.62,3.42),(-.62,3.08),(-.60,3.03),(.16,2.89),(.235,2.85),(.25,2.76),(.22,2.72),(-.52,2.58),(-.595,2.54),(-.61,2.45),(-.58,2.41),(-.26,2.35),(-.20,2.31),(-.19,2.20)]); CUM=np.r_[0,np.cumsum(np.hypot(*np.diff(WAY,axis=0).T))]
def onway(s): return float(np.interp(s,CUM,WAY[:,0])),float(np.interp(s,CUM,WAY[:,1]))
S_GATE=float(np.interp(.55,[0,1],[CUM[7],CUM[8]])); S_END=float(CUM[-1])
def gz(t):      # the height of the machine: up, away, up again
    if t<6.2: return -1.25*(1-P(t,.80,1.55,EASY))
    if t>15.0: return -1.25*(1-P(t,15.15,1.65,EASY))
    return None
def turn(t): return P(t,16.80,2.25,bez(.42,.0,.42,1.))      # it turns round: on its back is the shop
def stand(t):
    y=gz(t)
    if y is None: return None
    k=turn(t); return ((0,y-.08,.12+.92*math.sin(math.pi*k)),(0,180*k,0),1.)
run=lambda t:0. if t<14 else max(0.,(t-15.5))*.62
def machine(S):
    M=Nest(S,move=stand); go=lambda t:P(t,15.7,.9,SLOW); T0=lambda t:t>14
    oak=OAK(1.3,4); brass=gold('#D8A43E'); blk=paint('#17130F',.35,.3); en=Skin(CRE,rough=.22,coat=.55)
    M.put(box(1.88,2.14,.36,.03),oak,(0,1.14,0)); M.put(box(1.96,.055,.44,.02),oak,(0,3.27,0)); M.put(box(1.70,1.32,.03,.03),en,(0,1.93,.18)); M.put(merge((box(1.74,.022,.035,.008),(0,3.245,.18)),(box(1.74,.022,.035,.008),(0,1.915,.18)),(box(.022,1.35,.035,.008),(-.86,1.915,.18)),(box(.022,1.35,.035,.008),(.86,1.915,.18)),*[(lathe([(1e-4,0),(.017,0),(.014,.010),(1e-4,.013)],16).moved(rot=(90,0,0)),(x,y,.196)) for x in (-.815,.815) for y in (1.965,3.195)]),brass)
    M.put(merge(*[(box(.052,.64,.03,.006),((i-10.5)*.082,1.18,.205)) for i in range(22)]),oak); M.put(box(1.80,.66,.02),blk,(0,1.18,.185)); [M.put(tube([(-.795,3.19,.235),(-.795,2.62,.235),(-.795,2.16,.235),(-.795,2.06,.235),(-.77,2.035,.235)],.016,10),copper()),M.put(merge(*[(rodm(.024,.035,16,.004),(-.795,y,.235)) for y in (3.15,2.72,2.30,2.10)]),brass),M.put(merge((lathe([(.034,-.006),(.044,-.006),(.044,.006),(.034,.006)],28).moved(rot=(90,0,0)),(-.795,2.50,.275)),(box(.075,.008,.008),(-.795,2.496,.272)),(box(.008,.075,.008),(-.795,2.4625,.272))),paint('#AE2F1C',.3,.4)),M.put(tube([(-.62,3.27,.25),(-.62,3.09,.25)],.074,28),glass('#DCEBEA',al=.20),shadow=False),M.put(lathe([(.068,0),(.082,0),(.082,.022),(.068,.022)],36),brass,(-.62,3.085,.25))]
    # funnel, tube, rails
    M.put(lathe([(.075,0),(.075,.05),(.085,.055),(.215,.24),(.222,.262),(.210,.262),(.075,.075),(.066,0)],48),brass.but(two=True),(-.62,3.30,.14)); M.put(lathe([(.080,0),(.080,.03),(1e-4,.03)],40),brass,(-.62,3.28,.14))
    for a,b in ((3,4),(7,8),(11,12)):
        p,q=WAY[a],WAY[b]; d=q-p; L=float(np.hypot(*d)); an=math.degrees(math.atan2(d[1],d[0])) if d[0]>0 else math.degrees(math.atan2(-d[1],-d[0])); nrm=np.array([-math.sin(math.radians(an)),math.cos(math.radians(an))]); c=(p+q)/2-nrm*(RC+.012); M.put(merge((box(L+.05,.020,.012,.005),(0,-.010,.030)),(box(L+.05,.020,.012,.005),(0,-.010,-.022)),*[(zrod(.008,.075),(u*L*.42,-.012,-.045)) for u in (-1,0,1)]),brass,(float(c[0]),float(c[1]),.262),(0,0,an))
    M.put(merge((box(.020,.17,.05,.006),(.325,2.76,.255)),(box(.020,.17,.05,.006),(-.69,2.44,.255)),(box(.020,.12,.05,.006),(-.69,3.02,.255))),brass)
    # the gate that keeps the coin back
    gx,gy=onway(S_GATE); gx-=RC+.022; op=lambda t:0. if t<14 else P(t,14.,.6,SLOW); st=np.zeros((64,8,3),np.uint8); st[:]=[int(v) for v in bgr8('#F6EADB')]; [st.__setitem__(slice(i*16,i*16+8),[int(v) for v in bgr8('#AE2F1C')]) for i in range(4)]
    G_=M.nest(move=lambda t:((gx,gy+.17,.262),(0,0,-84*op(t)+(0 if t<4.9 or t>14 else 1.6*math.sin((t-4.9)*15)*math.exp(-(t-4.9)*4))),1.)); G_.put(box(.030,.235,.022,.004),Skin(img=np.ascontiguousarray(st),rough=.4,coat=.4),(0,-.225,0)); G_.put(zrod(.026,.05,.005),brass,(0,0,-.02)); l=G_.put(ballm(.024,16),glow('#FF5A3C',2.2),(0,.045,.01),shadow=False); s1=lit(l,lambda t:P(t,4.85,.35,SLOW)*(t<6.5)*(.75+.25*math.sin(t*6)),.05); S.ticks.append(s1)
    # wheels behind a round window
    M.put(lathe([(1e-4,0),(.275,0),(.275,.012),(1e-4,.012)],56).moved(rot=(90,0,0)),blk,(.54,2.86,.188)); M.put(lathe([(.262,0),(.292,0),(.292,.022),(.262,.028)],56).moved(rot=(90,0,0)),brass,(.54,2.86,.192)); jam=lambda t:9*math.exp(-max(0.,t-3.1)*1.5)*math.sin(max(0.,t-3.1)*5.6) if 3.1<t<6.5 else 0.
    for x,y,r,n,v,k in ((.475,2.905,.150,16,1.,gold('#D8A43E')),(.672,2.785,.0845,9,-16/9.,steel()),(.47,2.690,.0655,7,-16/7.,copper()),(.655,2.965,.056,6,-16/6.,steel())): ncut(M,S,gearpath(n,50.,min(.22,2.6/n*.9),.16,5 if r>.1 else 0),.030,r/50.,k,move=lambda t,x=x,y=y,v=v,n=n:((x,y,.205),(0,0,(9 if v<0 else 0)+v*(jam(t)+75*run(t)*min(1.,run(t)))),1.),bevel=1.6,top=1.2,q=6.)
    # three levers and what is written above them: ? ? ?  ->  1 2 3
    for i,x in enumerate((.36,.54,.72)):
        M.put(box(.040,.24,.012,.006),blk,(x,2.12,.196)); tl=(lambda t,i=i:38 if t>14 else -38+62*math.sin(math.pi*bez(.45,.05,.55,.95)(clamp((t-3.05-i*.42)/.95)))); L_=M.nest(move=lambda t,x=x,tl=tl:((x,2.24,.19),(tl(t),0,0),1.)); L_.put(rodm(.011,.17,12).moved(rot=(90,0,0)),steel()); L_.put(ballm(.032,20),paint(AMB,.25,.5),(0,0,.18))
        t1=2.35+i*.36; fl=lambda t,t1=t1,i=i:180*P(t,t1,.75,EASY) if t<10 else 180*(1-P(t,15.75+i*.24,.70,EASY)); p_=M.nest(move=lambda t,x=x,fl=fl:((x,2.475,.225),(fl(t),0,0),1.)); p_.put(lathe([(1e-4,-.006),(.068,-.006),(.070,0),(.068,.006),(1e-4,.006)],36).moved(rot=(90,0,0)),brass)
        def side(tx,col,bg): return np.ascontiguousarray(printed(13.,13.,lambda cv:(cv.drawCircle(6.5,6.5,6.2,fill(bg)),cv.drawPath(tpath(tx,BIG,10.5,6.5,10.2,'c'),fill(col))),12.))
        a=p_.put(card(.13,.13),Skin(img=side(' ','#FFFFFF',GRN),cut=True,rough=.25,coat=.5),(0,0,.0085),shadow=False); b=p_.put(card(.13,.13),Skin(img=side(str(i+1),'#FFFFFF',GRN),cut=True,rough=.25,coat=.5),(0,0,.0085),shadow=False,move=lambda t:((0,0,.0085),(0,0,0),1.) if t>14 else None); c=p_.put(card(.13,.13),Skin(img=side('?','#FFFFFF','#AE2F1C'),cut=True,rough=.25,coat=.5),(0,0,-.0085),(180,0,0),shadow=False); a.mv=lambda t:((0,0,.0085),(0,0,0),1.) if t<14 else None
        M.put(box(.012,.03,.02,.003),brass,(x-.082,2.46,.215)); M.put(box(.012,.03,.02,.003),brass,(x+.082,2.46,.215))
    # the counter
    val=lambda t:0. if t<14 else 4.+max(0.,(t-15.3))*5.2; odo(M,S,(.54,1.99,.20),.088,val)
    # the drawer where the money should come out
    tw_=.78; M.put(box(tw_,.19,.02,.01),blk,(-.33,2.00,.192)); M.put(merge((box(tw_,.022,.25,.005),(0,0,0)),(box(tw_,.085,.022,.006),(0,0,.115)),(box(.022,.085,.25,.006),(-tw_/2,0,0)),(box(.022,.085,.25,.006),(tw_/2,0,0))),paint(GRN,.35,.4),(-.33,1.955,.325)); M.put(box(tw_+.02,.014,.030,.004),brass,(-.33,2.036,.440)); gauge(M,S,(.17,2.10,.196),lambda t:(.05+.05*math.sin(t*5)*clamp((t-3.)/.6)*clamp((5.4-t)/.6) if t<14 else .12+.72*P(t,15.6,1.7,SLOW)))
    cm_=coin3(RC,.016).moved(rot=(90,0,0));
    from scipy.interpolate import PchipInterpolator; PC=PchipInterpolator([2.85,3.42,3.58,4.20,4.40,4.86],[.0,CUM[1],CUM[2],CUM[4],CUM[7],S_GATE]); PCH=lambda t:PC(min(t,4.86))
    def first(t):      # the one coin that is stuck
        if t<2.85 or t>6.5: return None
        s=float(PCH(t)); s-=.030*math.sin(clamp((t-4.86)/.55)*math.pi) if t>4.86 else 0.; x,y=onway(s); return (x,y,.250),(0,0,-(s-CUM[2])/RC*57.3*(1 if s<CUM[5] else -1)),1.
    M.put(cm_,brass,move=first); r=R_(8); n_=34
    for i in range(n_):      # and now they run
        t0=12.35+i*.190; px,pz,ly=-.33+(r.rand()-.5)*.62,.325+(r.rand()-.5)*.13,i//7; ax,az=(r.rand()-.5)*24,r.rand()*360
        def mv(t,t0=t0,px=px,pz=pz,ly=ly,ax=ax,az=az,i=i):
            u=t-t0
            if t<15.05 or u<0 or t0>16.50: return None      # no coin falls while it turns: nothing passes her face
            s=np.interp(u,[0,.40,.54,1.12,1.32,1.92,2.10,2.46,2.62],[.35,CUM[1],CUM[2],CUM[4],CUM[7],CUM[8],CUM[11],CUM[12],S_END]);
            if u<2.62: x,y=onway(s); return (x,y,.250),(0,0,-(s)/RC*57.3*(1 if s<CUM[5] or s>CUM[10] else -1)),1.
            v=clamp((u-2.62)/.34); y=1.99+ly*.021; return (mix(-.19,px,v),mix(2.20,y,v*v)+.05*math.sin(v*math.pi),mix(.250,pz,v)),(mix(0,-90+ax,v),0 if v<1 else 0,az*v),1.
        M.put(cm_,brass,move=mv)
    # LACAG on top, with its lamps
    n=Sword(S,'LACAG',h=.255,font=BIG,depth=.075,skin=gold('#F2B94C'),how='still'); ride(n,M,(.10,3.325,.02))
    for j,q in enumerate(n.L): q.mv=(lambda f,j=j:lambda t:(lambda p:((p[0][0],p[0][1]-.30*(1-P(t,1.18+(j//3)*.13,.95,B)) if t<6.5 else p[0][1],p[0][2]),p[1],p[2]))(f(t)))(q.mv)
    for i in range(17): x=-.80+i*.10; b=M.put(ballm(.0165,12),glow('#FFC765',2.6),(x,3.268+.03,.222),shadow=False); S.ticks.append(lit(b,lambda t,i=i:(0. if t<14 else go(t)*(.55+.45*math.sin(t*3.4-i*.55))),.10))
    M.put(merge(*[(lathe([(1e-4,0),(.022,0),(.020,.012),(1e-4,.014)],14).moved(rot=(90,0,0)),(-.80+i*.10,3.298,.203)) for i in range(17)]),brass)
    # the plant of her room
    pl=Splant(S,h=.34,pot='#EDE3D6',leaf='#3E7A47',n=17,seed=3,big=1.25); ride(pl,M,(.80,3.325,-.02),20); shop_back(S,M); return M
    # the crank
    K_=M.nest(move=lambda t:((.955,2.55,.05),(0,90,0),1.)); Kr=K_.nest(move=lambda t:((0,0,.02),(0,0,-(jam(t)*2+170*run(t)*min(1.,run(t)))),1.)); Kr.put(merge(box(.045,.30,.022,.008).moved((0,-.03,0))),steel()); Kr.put(rodm(.022,.12,16,.006).moved(rot=(90,0,0)),paint(AMB,.3,.5),(0,.25,.01)); return M
def ride(n,M,at,rot=0.):
    """n stands on M and goes and turns with it"""
    n.base=lambda t=None:(lambda Q:None if Q is None else _mul(Q,place_(at,(0,rot,0),1.)))(M.base(t))
def gauge(n,S,at,f):
    brass=gold('#D8A43E'); n.put(lathe([(.078,0),(.094,0),(.094,.026),(.078,.032)],44).moved(rot=(90,0,0)),brass,at)
    def d(cv): cv.translate(8.4,8.4); [cv.drawPath(poly([(6.2*math.cos(a),6.2*math.sin(a)),(7.6*math.cos(a),7.6*math.sin(a))]),stroke(INK if i<8 else '#AE2F1C',.55,cap='butt')) for i in range(11) for a in [math.radians(150+24*i)]]
    n.put(card(.168,.168),Skin(img=np.ascontiguousarray(printed(16.8,16.8,d,10.,'#F7EDDF')[...,:3]),rough=.2,coat=.6),(at[0],at[1],at[2]+.006),shadow=False); m=n.nest(move=lambda t:((at[0],at[1],at[2]+.012),(0,0,120-240*f(t)),1.)); m.put(box(.007,.072,.004,.001),paint('#AE2F1C',.3,.4),(0,-.012,0)); m.put(zrod(.012,.010,.002),brass,(0,0,0))
def odo(n,S,at,cell,val,k=4):
    """a counter whose figures roll"""
    q=40; h=int(q*1.5); a=np.zeros((h*11,q,3),np.uint8); a[:]=[int(v) for v in bgr8('#191511')]; r=np.ascontiguousarray(np.dstack([a,np.full(a.shape[:2],255,np.uint8)])); sf,cv=on(r); [cv.drawPath(tpath(str(i%10),BIG,46,q/2,i*h+h/2+17,'c'),fill('#F8EBD6')) for i in range(11)]; sf.flushAndSubmit(); sk=Skin(img=np.ascontiguousarray(r[...,:3].copy()),rough=.3,coat=.3); W_=cell*k*1.12+.03; n.put(box(W_+.03,cell*1.5+.05,.03,.012),gold('#D8A43E'),(at[0],at[1]-cell*.75-.025,at[2])); L=[n.put(card(cell,cell*1.5),sk,(at[0]+(i-(k-1)/2)*cell*1.12,at[1],at[2]+.0165),shadow=False) for i in range(k)]
    def tick(t):
        v=val(t)
        for i,it in enumerate(L):
            p=10**(k-1-i); x=v/p*10; f=math.floor(x); lo=x-f; lo=lo*lo*(3-2*lo); roll=0. if p==1 else f%10+(lo if p==10 else clamp((lo*(p/10)-(p/10-1))/1.)); u=roll/11; m=card(cell,cell*1.5); T=m.T.copy(); T[:,1]=u+T[:,1]/T[:,1].max()/11 if T[:,1].max()>0 else u; m.T=np.ascontiguousarray(T.astype(np.float32)); it.mesh=m
    S.ticks.insert(0,tick); tick(0.)
# ------------------------------------------------ the lift with the business on it
LX=2.45
DD=-.98
def yl(t): return mix(1.84,5.08+DD,SLOW(clamp((t-6.50)/2.55)))
spin=lambda t:24*math.sin((t-7.75)*2.5)*smooth((t-7.75)/.8)*smooth((10.4-t)/.8)
DOORS=[(x,y+DD,c,i,d) for x,y,c,i,d in [(-.84,4.86,'#B5532F','globe',1),(-.84,5.66,'#2F5B41','cart',1),(-.84,6.46,'#C98A1E','play',1),(-.29,6.98,'#1F4A5E','pin',1),(.29,6.98,'#7C3B52','chat',-1),(.84,6.46,'#5D6B2E','cam',-1),(.84,5.66,'#A36400','phone',-1),(.84,4.86,'#3A3530','star',-1)]]
SEQ=[(8.45,2),(9.05,5),(9.62,0)]      # three doors, one after another
def dopen(i):
    def f(t):
        o=0.
        for a,j in SEQ:
            if j==i: o=max(o,P(t,a-.05,.62,EASY)*(1-P(t,a+.80,.62,EASY)))
        return o*(1-P(t,10.0,.45,SLOW))
    return f
_AN=[0.]
for _s,_j in SEQ: _a=math.degrees(math.atan2(-(DOORS[_j][0]+.06),DOORS[_j][1]+.30-(6.32+DD))); _AN.append(_AN[-1]+((_a-_AN[-1]+180)%360-180))
def aim(t):
    """where the arrow points (degrees, 0 = up): up with the lift, slowly from door to door, then it sinks"""
    a=0.
    for (s1,_),a0,a1 in zip(SEQ,_AN,_AN[1:]): a+=(a1-a0)*P(t,s1-.45,.75,EASY)
    d=(180-a+180)%360-180; return a+d*P(t,10.0,.95,EASY)
def lift(S):
    en=Skin(CRE,rough=.24,coat=.5); brass=gold('#D8A43E'); oak=OAK(1.2,6); blk=paint('#17130F',.35,.3); X=LX; S.add(box(1.50,2.97,.03,.01),en,(X,.62,-.035)); n=Nest(S,(X,0,0))
    def scale(cv):
        for i in range(0,41): y=142-i*7.0; big=i%4==0; cv.drawLine(-14,y,-14+(11 if big else 6),y,stroke('#3A342B',.9 if big else .5,cap='butt')); big and cv.drawPath(tpath(str(i*5//2),BIG,9.5,0,y+3.3),fill('#3A342B'))
    face_(n,.36,2.94,scale,(-.545,2.10,-.018),6.);
    def up_(cv): cv.save(); cv.rotate(-90); cv.drawPath(tpath('UPLOAD',BIG,30,-96,11,'l',.10),fill(ORA)); cv.restore()
    face_(n,.32,2.94,up_,(.560,2.10,-.018),6.)
    S.add(merge((rodm(.020,4.57,18),(X-.425,.62,.10)),(rodm(.020,4.57,18),(X+.425,.62,.10)),*[(box(.05,.05,.12,.01),(X+sx*.425,y,.04)) for sx in (-1,1) for y in (.9,2.1,3.3,4.2,5.07)]),brass); S.add(tube([(X,.7,.02),(X,7.72+DD,.02)],.010,8),flat('#4A4036',.8))
    g=S.cut(gearpath(12,50.,.10,.18,5),.05,.150/50,brass,at=(X,7.72+DD,.03)); g.move=lambda t:((X,7.72+DD,.03),(0,0,-(yl(t)-1.84)/.15*57.3),1.); S.ticks.append(g.tick)
    for i in range(8): y=2.62+i*.40; q=poly([(-9,4),(0,-5),(9,4),(9,9),(0,0),(-9,9)],True); g=S.cut(q,.012,.01,glow('#E79A2A',1.3),at=(X,y,-.018)); [S.ticks.append(lit(k,lambda t,y=y:math.exp(-((yl(t)+1.55-y)/.75)**2)*smooth((t-6.4)/.6)*smooth((9.4-t)/.8)+.12,.0)) for k in g.L]
    P_=Nest(S,move=lambda t:((X,yl(t),.0),(0,0,0),1.)); P_.put(merge((box(1.02,.050,.52,.012),(0,-.05,.16))),oak); P_.put(merge((box(1.04,.016,.012,.004),(0,-.034,.425)),*[(box(.07,.20,.08,.012),(sx*.425,-.05,.10)) for sx in (-1,1)]),brass); P_.put(lathe([(1e-4,0),(.40,0),(.40,.016),(1e-4,.016)],60),blk,(0,0,.17))
    T=P_.nest(move=lambda t:((0,.016,.17),(0,spin(t),0),1.)); shop_small(S,T); doll(T,(.315,0,.165),.30,-14)
    # the arrow: up; it turns; it falls
    A=P_.nest(move=lambda t:((-.06,1.24,.06),(0,0,aim(t)),P(t,6.35,.80,B)) if t>6.35 else None); ncut(A,S,xform(arrow_(100,.40),1,1,0,0,-90),.045,.0030,paint(ORA,.25,.5),(0,.03,0)); A.put(zrod(.034,.10,.006),brass,(0,0,-.03)); P_.put(rodm(.013,.40,12),brass,(-.06,.84,-.05),move=lambda t:((-.06,.84,-.05),(0,0,0),1.) if t>6.35 else None)
    # the doors
    QM=Skin(img=np.ascontiguousarray(printed(80,112,lambda cv:cv.drawPath(tpath('?',BIG,92,40,88,'c'),fill('#FFC45A')),5.,'#2B1E14')[...,:3]),emit=.85,rough=.6); S.add(box(2.30,3.10,.03,.01),Skin('#EFE0CC',rough=.5),(X,4.62+DD,-.05))
    for i,(x,y,c,ic,sd) in enumerate(DOORS):
        o=dopen(i); d=Sdoor(S,(X+x,y,0),0,.80,1.12,paint(c,.30,.45),o,paint('#FBF3E6',.35,.4),side=sd,panels=(1,1)); d.sc=.5; d.put(card(.80,1.12),QM,(0,.56,-.012),shadow=False); d.lamp((0,.6,.55),'#FFC976',lambda t,o=o:.55*o(t),.8)
        p=ICO[ic](); lf=d.leaf; zz=1 if sd>0 else -1; lf.put(lathe([(1e-4,0),(.205,0),(.212,.008),(.205,.018),(1e-4,.018)],44).moved(rot=(90*zz,0,0)),gold('#D8A43E'),(.40,.68,.030*zz)); im=np.ascontiguousarray(printed(40.,40.,lambda cv,p=p:(cv.drawCircle(20,20,18.8,fill(CRE)),cv.drawPath(xform(p,2.05,2.05,20,20),stroke(INK,2.4) if ic not in ('play','star') else fill(INK))),6.)); lf.put(card(.40,.40),Skin(img=im,cut=True,rough=.25,coat=.5),(.40,.68,.0495*zz),(0,0 if sd>0 else 180,0),shadow=False)
def shop_small(S,n):
    gr=paint(GRN,.35,.35); oak=OAK(.8,2); brass=gold('#D8A43E'); n.put(box(.70,.64,.32,.012),gr,(-.06,0,-.05)); n.put(box(.76,.035,.38,.008),oak,(-.06,.64,-.05)); n.put(merge(box(.70,.04,.02,.004).moved((-.06,0,.115))),oak)
    n.put(card(.34,.27),glow('#FFDFA6',.95),(.055,.285,.113),shadow=False); n.put(merge((box(.38,.022,.05,.004),(.055,.140,.125)),(box(.38,.022,.03,.004),(.055,.42,.118)),(box(.022,.30,.03,.004),(-.125,.140,.118)),(box(.022,.30,.03,.004),(.235,.140,.118))),paint('#FBF3E6',.35,.4)); n.put(merge(box(.07,.09,.03,.006).moved((-.045,.162,.13)),box(.05,.06,.03,.006).moved((.17,.162,.13))),paint(ORA,.4,.3)); n.put(merge(box(.055,.12,.03,.006).moved((.035,.162,.13)),lathe([(1e-4,0),(.018,0),(.018,.06),(.008,.075),(.008,.10),(1e-4,.10)],16).moved((.11,.162,.13))),paint('#1F4A5E',.3,.4))
    n.put(box(.155,.40,.02,.006),oak,(-.265,.012,.115)); n.put(merge(*[(box(.10,.10,.10,.008),(x,y,-.265)) for x,y in ((-.28,0),(-.17,0),(-.225,.10))],*[(box(.30,.018,.012,.003),(.08,y,-.216)) for y in (.20,.26,.32,.38,.44)]),oak); n.put(ballm(.012,10),brass,(-.205,.20,.132)); m,sk=awning(.76,.15,.085,(CRE,ORA),12,.05); n.put(m,sk,(-.06,.535,.115))
    n.put(box(.66,.105,.024,.006),paint(INK,.3,.4),(-.06,.545,.118),move=None); face_(n,.64,.09,lettering('BUSINESS',8.6,0,'#FFE3AE',track=.10),(-.06,.598,.1315),10.,INK,.3,.55)
    R=n.nest(move=lambda t:((-.06,.675,-.02),(-88*(1-P(t,5.92,.80,EASY)),0,0),1.)); R.put(merge((rodm(.009,.07,8),(-.22,0,0)),(rodm(.009,.07,8),(.22,0,0))),brass); R.put(box(.60,.155,.026,.008),paint(INK,.3,.4),(0,.06,0)); q=face_(R,.58,.135,lettering('ONLINE',13,0,'#FFB53A',track=.14),(0,.138,.0145),9.,INK,.3,1.5); S.ticks.append(lit(q,lambda t:P(t,6.35,.45,SLOW),.10))
    return n
# ------------------------------------------------ HAA / MAYA; the board turns over: this video, finish it
def pbar(t): return float(np.interp(t,[13.6,14.0,15.2],[.10,.14,.52]))
def play_(bg,ok): return np.ascontiguousarray(printed(17.,17.,lambda cv:(cv.drawCircle(8.5,8.5,8.2,fill(bg)),cv.drawPath(poly([(4.6,8.8),(7.4,11.6),(12.6,5.6)]),stroke('#FFFFFF',1.9)) if ok else cv.drawPath(xform(poly([(-2.4,-3.6),(3.9,0),(-2.4,3.6)],True),1,1,8.5,8.5),fill('#FFFFFF'))),12.))
def rail(n,y,z,L,f,done,k=1.):
    """a bar that fills, with its knob; at the end the knob turns over and is a tick"""
    brass=gold('#D8A43E'); x0=-L/2; n.put(box(L+.10,.075*k,.012,.012),paint('#17130F',.3,.4),(0,y-.0375*k,z)); n.put(merge(*[(box(.006,.030*k,.004,.001),(x0+L*i/10,y-.088*k,z)) for i in range(11)]),brass); b=n.put(box(1.,.040*k,.012,.006),paint(AMB,.28,.5).but(emit=.35),move=lambda t:((x0+L*f(t)/2,y-.020*k,z+.006),(0,0,0),1.)); n.S.ticks.insert(0,lambda t:setattr(b,'mesh',box(max(.02,L*f(t)),.040*k,.012,.006)))
    K=n.nest(move=lambda t:((x0+L*f(t),y,z+.018),(0,180*done(t),0),k)); K.put(lathe([(1e-4,-.018),(.088,-.018),(.094,-.010),(.094,.010),(.088,.018),(1e-4,.018)],48).moved(rot=(90,0,0)),brass); K.put(card(.17,.17),Skin(img=play_(INK,False),cut=True,rough=.25,coat=.5),(0,0,.0195),shadow=False); K.put(card(.17,.17),Skin(img=play_(GRN,True),cut=True,rough=.25,coat=.5),(0,0,-.0195),(0,180,0),shadow=False)
def switch(S):
    up=lambda t:P(t,10.75,1.05,EASY)*(1-P(t,14.70,1.0,EASY)); th=w('haa',11.7)-.06; W_=Nest(S,move=lambda t:((0,3.29-1.45*(1-up(t)),.30),(180*P(t,12.72,1.10,EASY),0,0),1.) if 10.7<t<15.72 else None); en=Skin(CRE,rough=.22,coat=.55); brass=gold('#D8A43E'); oak=OAK(1.2,9); flip=lambda t:P(t,th,.55,EASY); on_=lambda t:P(t,th+.28,.40,SLOW)
    W_.put(box(1.56,.52,.06,.03),oak,(0,-.26,0)); W_.put(box(1.48,.44,.02,.02),en,(0,-.22,.030)); face_(W_,.62,.40,lettering('MAYA',25,0,'#3A342B'),(-.42,0,.0415),6.); face_(W_,.62,.40,lettering('HAA',25,0,'#8E8473'),(.42,0,.0415),6.); g=face_(W_,.62,.40,lettering('HAA',25,0,'#FFFFFF'),(.42,0,.0425),6.,GRN,.25,.28); g.skin=g.skin.but(soft=True); g.fl|=2; S.ticks.append(lambda t:(setattr(g,'on',on_(t)>.01 and 10.7<t<15.72),g.skin.k.__setitem__('al',on_(t))))
    W_.put(merge((lathe([(1e-4,0),(.075,0),(.075,.016),(.060,.024),(1e-4,.024)],40).moved(rot=(90,0,0)),(0,-.11,.040)),*[(box(.05,.055,.07,.006),(sx*.165,.035,.040)) for sx in (-1,1)]),brass); L_=W_.nest(move=lambda t:((0,-.11,.070),(0,0,mix(46,-46,flip(t))),1.)); L_.put(box(.032,.25,.022,.006),copper()); L_.put(lathe([(1e-4,0),(.020,0),(.034,.05),(.036,.09),(.026,.135),(1e-4,.145)],28),paint('#17130F',.25,.6),(0,.245,0)); W_.lamp((.42,.10,.40),'#FFE2B0',lambda t:.55*on_(t)*(1-P(t,12.7,.5)),1.1)
    R=W_.nest((0,0,0),(180,0,0)); R.put(box(1.48,.44,.02,.02),oak,(0,-.22,.024)); rail(R,.0,.046,1.24,pbar,lambda t:0.)
# ------------------------------------------------ on the back of the machine: the shop that opens
def shop_back(S,M):
    n=M.nest((0,0,0),(0,180,0)); gr=paint(GRN,.35,.35); gd=paint(GRD,.35,.35); oak=OAK(1.1,3); brass=gold('#D8A43E'); lt_=lambda t:P(t,18.10,.95,SLOW); op=lambda t:P(t,17.95,1.15,EASY); ow,oh,oy=1.52,.86,2.03
    n.put(merge((box(.185,2.10,.34,.012),(-.85,1.14,.34)),(box(.185,2.10,.34,.012),(.85,1.14,.34)),(box(1.88,.40,.34,.012),(0,2.88,.34)),(box(1.88,.86,.34,.012),(0,1.14,.34))),gr); n.put(merge(*[(box(.50,.56,.012,.006),(x,1.25,.512)) for x in (-.58,0,.58)]),gd); n.put(box(1.98,.055,.48,.012),oak,(0,1.985,.38)); n.put(box(1.98,.055,.46,.012),oak,(0,3.27,.30))
    bk=n.put(card(ow,oh),glow('#F8D9A4',.80),(0,oy+oh/2,.186),shadow=False); S.ticks.append(lit(bk,lt_,.12))
    for y in (.33,.60): n.put(box(ow,.018,.11,.004),oak,(0,oy+y,.245))
    r=R_(11); G_={}
    def g_(c,m): G_.setdefault(c,[]).append(m)
    pal=(ORA,'#D98E1F','#1F4A5E','#F1E2CC','#7C3B52','#5D6B2E')
    for y in (.348,.618):      # what the shop sells: boxes, bags, bottles, folded cloth
        x=-.70
        while x<.66:
            k=r.randint(4); c=pal[r.randint(6)]
            if k==0: a=.07+.04*r.rand(); g_(c,box(a,.07+.09*r.rand(),.07,.006).moved((x+a/2,oy+y,.245))); x+=a+.018
            elif k==1: a=.10; g_(c,box(a,.105,.045,.010).moved((x+a/2,oy+y,.245))); g_(c,tube([(x+a/2-.026,oy+y+.105,.245),(x+a/2-.022,oy+y+.150,.245),(x+a/2+.022,oy+y+.150,.245),(x+a/2+.026,oy+y+.105,.245)],.0045,6)); x+=a+.022
            elif k==2: [g_(c,lathe([(1e-4,0),(.021,0),(.022,.08),(.009,.105),(.009,.140),(1e-4,.140)],18).moved((x+.025+j*.052,oy+y,.245))) for j in range(2)]; x+=.116
            else: a=.125; [g_(pal[(j+r.randint(6))%6],box(a,.024,.08,.008).moved((x+a/2,oy+y+j*.025,.245))) for j in range(4)]; x+=a+.02
    [n.put(merge(*m),paint(c,.4,.3)) for c,m in G_.items()]
    doll(n,(-.05,oy-.02,.33),.60,0,move=lambda t:((-.05,oy-.02-.40*(1-P(t,18.45,1.0,EASY)),.33),(0,7*math.sin(t*1.5),0),1.) if t>18.3 else None)
    sl=np.zeros((512,8,3),np.uint8); y_=np.arange(512); v=.60+.40*np.abs(np.sin(y_/512*np.pi*14))**.6; sl[:]=(np.array(bgr('#D9CBB4'))[None,None]*v[:,None,None]).astype(np.uint8); sk=Skin(img=np.ascontiguousarray(sl),bump=(np.abs(np.sin(y_/512*np.pi*14))**.6)[:,None].repeat(8,1).astype(np.float32)*.012,rough=.4,metal=.15,coat=.2); it=n.put(card(ow,oh),sk,(0,oy+oh/2,.455)); e=n.put(box(ow,.032,.028,.006),brass)
    def tick(t): h_=max(.04,oh*(1-op(t))+.04); m=card(ow,h_); T=m.T.copy(); T[:,1]=T[:,1]/max(1e-6,T[:,1].max())*(h_/oh)+(1-h_/oh); m.T=np.ascontiguousarray(T.astype(np.float32)); it.mesh=m; it.lo=((0,oy+oh-h_/2,.455),(0,0,0),1.); e.lo=((0,oy+oh-h_,.460),(0,0,0),1.)
    S.ticks.insert(0,tick); m,k=awning(1.96,.30,.15,(CRE,ORA),14,.075); n.put(m,k,(0,2.935,.50))
    # above it: ONLINE; on its front the bar of this video, it comes to its end
    n.put(box(1.26,.33,.05,.02),paint(INK,.3,.4),(-.10,3.325,.06)); q=face_(n,1.18,.25,lettering('ONLINE',23,0,'#FFB53A',track=.16),(-.10,3.49,.0865),7.,'#2B251E',.3,1.5); S.ticks.append(lit(q,lambda t:.25+.75*lt_(t),.1)); f=lambda t:float(np.interp(t,[17.,18.4,19.62],[.52,.70,1.])); rail(n,3.075,.518,1.30,f,lambda t:P(t,19.55,.50,EASY),.86)
    # XIRAN -> FURAN
    fl=lambda t:180*P(t,18.80,.85,EASY); Q=n.nest(move=lambda t:((.665,1.93,.60),(0,fl(t),1.6*math.sin(t*2.2)),.86)); Q.put(box(.50,.21,.022,.012),oak,(0,-.30,0)); Q.put(merge(tube([(-.17,-.09,0),(0,.04,0),(.17,-.09,0)],.005,6)),brass); face_(Q,.455,.165,lettering('XIRAN',14.5,0,'#FFFFFF'),(0,-.195,.0118),9.,'#A33A24',.3); face_(Q,.455,.165,lettering('FURAN',14.5,0,'#FFFFFF'),(0,-.195,-.0118),9.,GRN,.3,.25,rot=(0,180,0))
    n.lamp((0,2.70,.36),'#FFC976',lambda t:1.7*lt_(t),1.4); n.lamp((0,2.45,.95),'#FFC976',lambda t:.45*lt_(t),1.3)
# ------------------------------------------------ her room goes on to the left and right of her picture
def space(top=4.72,her=True):
    S=World(F,env=around('#FFF9F0','#EADCCB','#B39070',1.05,[((-.5,.7,.6),14,18,'#FFFFFF',3.),((.8,.3,.6),9,20,'#FFE9CC',1.2),((.05,.12,1),16,20,'#FFF0D8',.9)]),fill=.56,shine=1.); S.add(wall(12,9.6),plaster('#EFE0CE',size=2.8,strong=.7),(0,0,-.10)); oak=OAK(1.1,8); q=[]
    for i in range(-44,45):
        x=i*.100
        if (her and abs(x)<.98) or (not her and abs(x-LX)<.77): continue
        q.append((box(.064,top,.028,.006),(x,0,-.075)))
    S.add(merge(*q),oak); S.add(box(9.2,top,.008),flat('#1C1611',.8),(0,0,-.096)); S.add(box(9.2,.045,.09,.008),oak,(0,top,-.05))
    if her: S.add(box(1.86,2.36,.04),oak,(0,.0,-.05)); S.screen(3.2,at=(0,4.0,0),emit=1.); S.add(merge((box(.07,3.5,.13,.012),(-.945,2.3,.0)),(box(.07,3.5,.13,.012),(.945,2.3,.0)),(box(1.96,.07,.13,.012),(0,5.60,.0))),wood('#8A5B36','#5E3A1F',1.2,seed=5,gloss=.4))
    S.sun((.50,-.62,-.72),'#FFF1DC',1.62,.030,3.6); S.look=dict(vig=.10,bloom=.05,exp=.95,con=1.06); S.sway=(.003,.22); S.ao=(.30,.80); S.ticks.append(lambda t:[l.__setitem__('at',np.asarray(S.eye(t).to,float)*[1,1,0]) for l in S.lamps if l['kind']==0]); return S
def first_():
    S=space(); machine(S); A=Eye((.26,3.20,7.62),(.0,3.07,0),30,0,7.6,.0); A1=Eye((.12,3.17,7.30),(.0,3.05,0),30,0,7.3,.0); S.go((1.45,2.15,A,dict(ease=EASY)),(3.62,2.4,A1,dict(ease=SLOW))); S.over=lambda im,e,t:real(S,im,e,t); return S
def lift_():
    S=space(4.72+DD,False); S.add(box(.50,.035,.22,.008),OAK(1.1,8),(1.22,2.95,.02)); Splant(S,(1.22,2.985,.03),30,.50,pot='#EDE3D6',leaf='#3E7A47',n=17,seed=7,big=1.2); lift(S); b=Eye((2.22,2.70,6.35),(LX,2.60,0),30,0,6.4,.0); c=Eye((2.56,4.72,7.30),(LX,4.76,0),30,0,7.3,.0); u=lambda t:(yl(t)-1.84)/(3.24+DD); c2=Eye((2.46,4.76,7.0),(LX,4.79,0),30,0,7.,.0); S.path=lambda t:Eye.mix(Eye.mix(b,c,u(t)),c2,SLOW(clamp((t-9.0)/2.4))) if t>9.0 else Eye.mix(b,c,u(t)); S.rides=lambda t:((LX-.62,yl(t)-.08,-.0),(LX+.62,yl(t)+1.6,.6)) if 6.4<t<9.3 else None; return S
def last_():
    S=space(); machine(S); switch(S); A=Eye((-.20,3.20,7.62),(0,3.06,0),30,0,7.6,.0); A1=Eye((-.05,3.16,7.24),(0,3.04,0),30,0,7.2,.0); S.go((15.05,2.0,A,dict(ease=EASY)),(17.05,3.35,A1,dict(ease=SLOW))); S.over=lambda im,e,t:real(S,im,e,t); return S
def real(S,im,e,t):
    """she is always the untouched picture; only what stands before her comes from the space"""
    q,z=S.proj(e,(lambda M,w_,h_:np.array([(-w_,h_,0),(w_,h_,0),(w_,-h_,0),(-w_,-h_,0)])@M[:,:3].T+M[:,3])(S.him.mat(),S.him.w/2,S.him.h/2))
    if (z<.1).any() or q[:,0].max()<0 or q[:,0].min()>W or q[:,1].max()<0 or q[:,1].min()>H: return im
    M=cv2.getPerspectiveTransform(np.float32([(0,0),(W,0),(W,H),(0,H)]),np.float32(q)); f=cv2.warpPerspective(F.foot(int(round(t*F.fps))),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); iz=np.linalg.lstsq(np.c_[q,np.ones(4)],1/z,rcond=None)[0]; d=1/(iz[0]*np.arange(W,dtype=np.float32)[None]+iz[1]*np.arange(H,dtype=np.float32)[:,None]+iz[2]); m=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(m,np.int32(np.round(q*16)),255,cv2.LINE_AA,4); dp=S.dep if S.dep.shape==(H,W) else cv2.resize(S.dep,(W,H),interpolation=cv2.INTER_NEAREST); fr=(dp<d-.03).astype(np.uint8)*255; fr=cv2.GaussianBlur(cv2.dilate(fr,np.ones((3,3),np.uint8)),(0,0),.8); a=(m.astype(np.float32)/255*(1-fr.astype(np.float32)/255))[...,None]; return cv2.convertScaleAbs(im.astype(np.float32)*(1-a)+f.astype(np.float32)*a)
F.shoot(first_,-1.,5.80,lambda t:1694,into=1.15,soak=soft(15)); F.shoot(lift_,5.80,11.25,lambda t:1694,into=1.10,soak=soft(15)); F.shoot(last_,11.25,20.4,lambda t:1694)
F.say(['Ma rabtaa inaad','[lacag] sameyso,','laakiin aad [garaneynin]','qaabka [lacagta]','loo sameeyo?','Ma rabtaa','[business] [online]','inaad [upload-gareyso,]','laakiin ku [jahwareersan] tahay','meel aad ku upload-gareyso,','aad [garaneynin?]',"Haddii su'aashaadu",'[haa] tahay,','please and please','video-gan [dhammeyso,]','oo wax badan','waad ka [faa\'iidi] doontaa,','shaqadana waad','[bilaabi] doontaa','marka muuqaalkan','kuu [dhammaado]'])
if __name__=='__main__': F.main()
