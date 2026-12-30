"""Warshadda: one sunny wall of plaster and oak on which machines hang: enamel, brass, levers, gauges, gears, counters, a lift. Whatever is said is done by a machine."""
from studio.room import *; from studio.room import _mul
from studio.skill import Skill
BIG='big-shoulders-display-800'
SK=Skill('warshadda','Warshadda','3D',(BIG,BIG),'box',accent='#C98A1E',run=4,rs=1.,first=1.6,
  look='a bright wall of cream plaster and light oak in the sun; machines of cream enamel, brass, dark green and orange hang on it: levers, gauges, wheels, counters, small doors; heavy narrow letters',
  good='steps, how something works, a system, money, results, before and after',second=('#234B73', '#D9822B'),colours='the green enamel takes your first colour, orange and amber the second; oak, plaster, cream and brass stay',place=hall,step=(2.7,4.6),lead=1.25,dy=.42)
pic=SK.pic; CRE,INK='#EFE1CE','#1A1612'; GRN,GRD,AMB,ORA='#2C5A3E','#1D3A2A','#D98A18','#C24A22'; SL=dict(top='LACAG')
def paints(F):
    global GRN,GRD,AMB,ORA
    GRN,GRD,AMB,ORA=F.tint('#2C5A3E',0),F.tint('#1D3A2A',0),F.tint('#D98A18',1),F.tint('#C24A22',1)
def OAK(size=1.2,seed=1): return wood('#C9A078','#A67C54',size,seed=seed,gloss=.38)
def lettering(txt,size,y=0.,col=INK,font=BIG,track=.03): return lambda cv:cv.drawPath(tpath(txt,font,size,0,y+size*.36,'c',track),fill(col))
ICO=dict(globe=lambda:one(crc(0,0,5),oval_(0,0,2.2,5),poly([(-5,0),(5,0)]),poly([(-4.3,-2.6),(4.3,-2.6)]),poly([(-4.3,2.6),(4.3,2.6)])),play=lambda:poly([(-3,-4.4),(4.6,0),(-3,4.4)],True),cam=lambda:one(rrp(-5,-3.4,10,7.4,1.6),crc(0,.3,2.2),poly([(-2,-3.4),(-1.2,-4.8),(1.2,-4.8),(2,-3.4)])),chat=lambda:one(rrp(-5,-4.4,10,7,2.2),poly([(-2.2,2.6),(-3.2,5.2),(.6,2.6)])),cart=lambda:one(poly([(-5.4,-3.8),(-3.8,-3.8),(-2.2,2.),(3.8,2.),(5,-2.2),(-3.3,-2.2)]),crc(-1.4,4.1,.9),crc(3.,4.1,.9)),pin=lambda:one(pinp(),crc(0,-1.6,1.6)),phone=lambda:one(rrp(-2.8,-5,5.6,10,1.2),poly([(-.8,3.6),(.8,3.6)])),star=lambda:star_(5.4,5,.45))
def pinp(): p=skia.Path(); p.moveTo(0,5.4); p.cubicTo(-1.6,2.6,-4.2,.8,-4.2,-1.6); p.arcTo(skia.Rect.MakeLTRB(-4.2,-5.8,4.2,2.6),180,180,False); p.cubicTo(4.2,.8,1.6,2.6,0,5.4); p.close(); return p
def doll(n,at,h,rot=0.,dress='#C99F77',scarf='#15131A',move=None):
    """you: a wooden figure without a face, covered"""
    m=n.nest(at,rot,1.,move); r=h*.22; m.put(lathe([(1e-4,0),(r*1.10,0),(r*1.14,.02*h),(r*1.06,h*.18),(r*.90,h*.40),(r*.70,h*.58),(1e-4,h*.60)],40),paint(dress,.40,.35)); m.put(lathe([(r*1.02,h*.36),(r*1.08,h*.375),(r*1.02,h*.46),(r*.80,h*.585),(r*.66,h*.66),(r*.78,h*.76),(r*.80,h*.83),(r*.68,h*.93),(r*.36,h*.995),(1e-4,h*1.01)],44),paint(scarf,.55,.12).but(two=True)); m.put(ballm(1.,28).moved(sc=(r*.50,h*.112,r*.30)),paint('#7C4C30',.40,.25),(0,h*.795,r*.585)); return m
def awning(w_,d_,h_,cols,n=12,drop=.12,seed=0):
    u=np.linspace(0,1,8*n+1); v=np.linspace(0,1,9); U,V_=np.meshgrid(u,v); P_=np.stack([(U-.5)*w_,-h_*V_-.10*h_*np.sin(np.pi*V_),V_*d_],-1); fl=np.stack([(U-.5)*w_,-h_-drop*V_*(.72+.28*np.abs(np.cos(U*np.pi*n))),np.full_like(U,d_)+.004*np.sin(U*40)],-1); return merge(grid(P_,np.stack([U,V_],-1),True),grid(fl,np.stack([U,V_],-1))),Skin(img=stripes(cols,n),rough=.85,through=.3,two=True)
RC=.058
WAY=np.array([(-.62,4.4),(-.62,3.42),(-.62,3.08),(-.60,3.03),(.16,2.89),(.235,2.85),(.25,2.76),(.22,2.72),(-.52,2.58),(-.595,2.54),(-.61,2.45),(-.58,2.41),(-.26,2.35),(-.20,2.31),(-.19,2.20)]); CUM=np.r_[0,np.cumsum(np.hypot(*np.diff(WAY,axis=0).T))]
def onway(s): return float(np.interp(s,CUM,WAY[:,0])),float(np.interp(s,CUM,WAY[:,1]))
S_GATE=float(np.interp(.55,[0,1],[CUM[7],CUM[8]])); S_END=float(CUM[-1])
run=lambda t:0. if t<14 else max(0.,(t-15.5))*.62
def machine(S):
    M=Nest(S,(0,0,0)); go=lambda t:P(t,15.7,.9,SLOW); T0=lambda t:t>14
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
    n=Sword(S,SL['top'],h=min(.255,.255*.90/max(.2,(tw(SL['top'],BIG,100.)+3*len(SL['top']))*.255/70.)),font=BIG,depth=.075,skin=gold('#F2B94C'),how='still'); ride(n,M,(max(.10,-.27+n.w/2),3.325,.02))
    for j,q in enumerate(n.L): q.mv=(lambda f,j=j:lambda t:(lambda p:(p[0],p[1],p[2]))(f(t)))(q.mv)
    for i in range(17): x=-.80+i*.10; b=M.put(ballm(.0165,12),glow('#FFC765',2.6),(x,3.268+.03,.222),shadow=False); S.ticks.append(lit(b,lambda t,i=i:(0. if t<14 else go(t)*(.55+.45*math.sin(t*3.4-i*.55))),.10))
    M.put(merge(*[(lathe([(1e-4,0),(.022,0),(.020,.012),(1e-4,.014)],14).moved(rot=(90,0,0)),(-.80+i*.10,3.298,.203)) for i in range(17)]),brass)
    # the plant of her room
    pl=Splant(S,h=.34,pot='#EDE3D6',leaf='#3E7A47',n=17,seed=3,big=1.25); ride(pl,M,(.80,3.325,-.02),20); return M
    # the crank
    K_=M.nest(move=lambda t:((.955,2.55,.05),(0,90,0),1.)); Kr=K_.nest(move=lambda t:((0,0,.02),(0,0,-(jam(t)*2+170*run(t)*min(1.,run(t)))),1.)); Kr.put(merge(box(.045,.30,.022,.008).moved((0,-.03,0))),steel()); Kr.put(rodm(.022,.12,16,.006).moved(rot=(90,0,0)),paint(AMB,.3,.5),(0,.25,.01)); return M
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
def shop_small(S,n):
    gr=paint(GRN,.35,.35); oak=OAK(.8,2); brass=gold('#D8A43E'); n.put(box(.70,.64,.32,.012),gr,(-.06,0,-.05)); n.put(box(.76,.035,.38,.008),oak,(-.06,.64,-.05)); n.put(merge(box(.70,.04,.02,.004).moved((-.06,0,.115))),oak)
    n.put(card(.34,.27),glow('#FFDFA6',.95),(.055,.285,.113),shadow=False); n.put(merge((box(.38,.022,.05,.004),(.055,.140,.125)),(box(.38,.022,.03,.004),(.055,.42,.118)),(box(.022,.30,.03,.004),(-.125,.140,.118)),(box(.022,.30,.03,.004),(.235,.140,.118))),paint('#FBF3E6',.35,.4)); n.put(merge(box(.07,.09,.03,.006).moved((-.045,.162,.13)),box(.05,.06,.03,.006).moved((.17,.162,.13))),paint(ORA,.4,.3)); n.put(merge(box(.055,.12,.03,.006).moved((.035,.162,.13)),lathe([(1e-4,0),(.018,0),(.018,.06),(.008,.075),(.008,.10),(1e-4,.10)],16).moved((.11,.162,.13))),paint('#1F4A5E',.3,.4))
    n.put(box(.155,.40,.02,.006),oak,(-.265,.012,.115)); n.put(merge(*[(box(.10,.10,.10,.008),(x,y,-.265)) for x,y in ((-.28,0),(-.17,0),(-.225,.10))],*[(box(.30,.018,.012,.003),(.08,y,-.216)) for y in (.20,.26,.32,.38,.44)]),oak); n.put(ballm(.012,10),brass,(-.205,.20,.132)); m,sk=awning(.76,.15,.085,(CRE,ORA),12,.05); n.put(m,sk,(-.06,.535,.115))
    n.put(box(.66,.105,.024,.006),paint(INK,.3,.4),(-.06,.545,.118),move=None); face_(n,.64,.09,lettering(SL.get('shop','DUKAAN'),min(8.6,8.6*50/max(1.,tw(SL.get('shop','DUKAAN'),BIG,8.6,.10)*100/100*1.)) if 0 else fit(SL.get('shop','DUKAAN'),BIG,8.6,58,.10),0,'#FFE3AE',track=.10),(-.06,.598,.1315),10.,INK,.3,.55)
    R=n.nest(move=lambda t:((-.06,.675,-.02),(-88*(1-P(t,5.92,.80,EASY)),0,0),1.)); R.put(merge((rodm(.009,.07,8),(-.22,0,0)),(rodm(.009,.07,8),(.22,0,0))),brass); R.put(box(.60,.155,.026,.008),paint(INK,.3,.4),(0,.06,0)); q=face_(R,.58,.135,lettering(SL.get('sign','ONLINE'),fit(SL.get('sign','ONLINE'),BIG,13,52,.14),0,'#FFB53A',track=.14),(0,.138,.0145),9.,INK,.3,1.5); S.ticks.append(lit(q,lambda t:P(t,6.35,.45,SLOW),.10))
    return n
def play_(bg,ok): return np.ascontiguousarray(printed(17.,17.,lambda cv:(cv.drawCircle(8.5,8.5,8.2,fill(bg)),cv.drawPath(poly([(4.6,8.8),(7.4,11.6),(12.6,5.6)]),stroke('#FFFFFF',1.9)) if ok else cv.drawPath(xform(poly([(-2.4,-3.6),(3.9,0),(-2.4,3.6)],True),1,1,8.5,8.5),fill('#FFFFFF'))),12.))
def rail(n,y,z,L,f,done,k=1.):
    """a bar that fills, with its knob; at the end the knob turns over and is a tick"""
    brass=gold('#D8A43E'); x0=-L/2; n.put(box(L+.10,.075*k,.012,.012),paint('#17130F',.3,.4),(0,y-.0375*k,z)); n.put(merge(*[(box(.006,.030*k,.004,.001),(x0+L*i/10,y-.088*k,z)) for i in range(11)]),brass); b=n.put(box(1.,.040*k,.012,.006),paint(AMB,.28,.5).but(emit=.35),move=lambda t:((x0+L*f(t)/2,y-.020*k,z+.006),(0,0,0),1.)); n.S.ticks.insert(0,lambda t:setattr(b,'mesh',box(max(.02,L*f(t)),.040*k,.012,.006)))
    K=n.nest(move=lambda t:((x0+L*f(t),y,z+.018),(0,180*done(t),0),k)); K.put(lathe([(1e-4,-.018),(.088,-.018),(.094,-.010),(.094,.010),(.088,.018),(1e-4,.018)],48).moved(rot=(90,0,0)),brass); K.put(card(.17,.17),Skin(img=play_(INK,False),cut=True,rough=.25,coat=.5),(0,0,.0195),shadow=False); K.put(card(.17,.17),Skin(img=play_(GRN,True),cut=True,rough=.25,coat=.5),(0,0,-.0195),(0,180,0),shadow=False)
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
    n.put(box(1.26,.33,.05,.02),paint(INK,.3,.4),(-.10,3.325,.06)); q=face_(n,1.18,.25,lettering(SL['name'],fit(SL['name'],BIG,23,108,.16),0,'#FFB53A',track=.16),(-.10,3.49,.0865),7.,'#2B251E',.3,1.5); S.ticks.append(lit(q,lambda t:.25+.75*lt_(t),.1)); pass
    # XIRAN -> FURAN
    fl=lambda t:180*P(t,18.80,.85,EASY); Q=n.nest(move=lambda t:((.665,1.93,.60),(0,fl(t),1.6*math.sin(t*2.2)),.86)); Q.put(box(.50,.21,.022,.012),oak,(0,-.30,0)); Q.put(merge(tube([(-.17,-.09,0),(0,.04,0),(.17,-.09,0)],.005,6)),brass); face_(Q,.455,.165,lettering(SL['front'],fit(SL['front'],BIG,14.5,41),0,'#FFFFFF'),(0,-.195,.0118),9.,'#A33A24',.3); face_(Q,.455,.165,lettering(SL['back'],fit(SL['back'],BIG,14.5,41),0,'#FFFFFF'),(0,-.195,-.0118),9.,GRN,.3,.25,rot=(0,180,0))
    n.lamp((0,2.70,.36),'#FFC976',lambda t:1.7*lt_(t),1.4); n.lamp((0,2.45,.95),'#FFC976',lambda t:.45*lt_(t),1.3)

class Colours_: pass
def counter(n,S,at,cell,val,k):
    """a counter whose figures roll and stop exactly on the number"""
    q=40; h=int(q*1.5); a=np.zeros((h*11,q,3),np.uint8); a[:]=[int(v) for v in bgr8('#191511')]; r=np.ascontiguousarray(np.dstack([a,np.full(a.shape[:2],255,np.uint8)])); sf,cv=on(r); [cv.drawPath(tpath(str(i%10),BIG,46,q/2,i*h+h/2+17,'c'),fill('#F8EBD6')) for i in range(11)]; sf.flushAndSubmit(); sk=Skin(img=np.ascontiguousarray(r[...,:3].copy()),rough=.3,coat=.3); W_=cell*k*1.12+.03; n.put(box(W_+.03,cell*1.5+.05,.03,.012),gold('#D8A43E'),(at[0],at[1]-cell*.75-.025,at[2])); L=[n.put(card(cell,cell*1.5),sk,(at[0]+(i-(k-1)/2)*cell*1.12,at[1],at[2]+.0165),shadow=False) for i in range(k)]
    def tick(t):
        v=val(t)
        for i,it in enumerate(L):
            e=k-1-i; w=v/10**e; f=math.floor(w+1e-6); lo=w-f; roll=f%10+(max(0.,lo) if e==0 else clamp((lo*10**e-(10**e-1))/1.)); u=(roll%10)/11; m=card(cell,cell*1.5); T=m.T.copy(); T[:,1]=u+T[:,1]/max(1e-6,T[:,1].max())/11; m.T=np.ascontiguousarray(T.astype(np.float32)); it.mesh=m
    S.ticks.insert(0,tick); tick(0.)
def scene(F,n,him):
    """her room of the film goes on to the left and the right"""
    paints(F); tall=F.tall; step=SK.step[0 if tall else 1]; x0,x1=-3.4-(2.2 if not tall else 0),(n-1)*step+3.4+(2. if not tall else 0); top=4.72; S=World(F,env=around('#FFF9F0','#EADCCB','#B39070',1.05,[((-.5,.7,.6),14,18,'#FFFFFF',3.),((.8,.3,.6),9,20,'#FFE9CC',1.2),((.05,.12,1),16,20,'#FFF0D8',.9)]),fill=.56,shine=1.); cx,w=(x0+x1)/2,x1-x0; S.add(wall(w+4,9.6,2),plaster('#EFE0CE',size=2.8,strong=.7),(cx,0,-.10)); oak=OAK(1.1,8); m=int((x1-x0)/.1)
    S.add(merge(*[(box(.064,top+1.3,.028,.006),(x0+i*.1,-1.3,-.075)) for i in range(m)]),oak); S.add(box(w,top+1.3,.008),flat('#1C1611',.8),(cx,-1.3,-.096)); S.add(box(w,.045,.09,.008),oak,(cx,top,-.05))
    if him: h,at=(3.2,(0,4.0,0)) if tall else (1.62,(-1.72,2.42,0)); S.screen(h,at=at,emit=1.); fr=wood('#8A5B36','#5E3A1F',1.2,seed=5,gloss=.4); hw=h*F.W/F.H/2; e=.045; f=Nest(S,move=lambda t:(tuple(S.him.move(t)[0]) if S.him.move else at,(0,0,0),1.)); f.put(merge((box(.07,h+.18,.13,.012),(-hw-e,-h/2-.09,0)),(box(.07,h+.18,.13,.012),(hw+e,-h/2-.09,0)),(box(2*hw+.16,.07,.13,.012),(0,h/2,0)),(box(2*hw+.16,.07,.13,.012),(0,-h/2-.07,0))),fr); n>1 and S.add(tube([(x0,at[1]+h/2+.16,.04),(x1,at[1]+h/2+.16,.04)],.022,12),gold('#D8A43E'))
    if not tall:      # a shelf with a plant between the machines
        for k in range(n+1): X=-step/2+k*step+(0 if not him else 1.); (him and k==0) or (S.add(box(1.05,.035,.24,.008),oak,(X,1.62,.05)),Splant(S,(X-.22,1.655,.05),30,.46,pot='#EDE3D6',leaf='#3E7A47',n=17,seed=7+k,big=1.2),Sjar(S,(X+.24,1.655,.05),0.,.30,.10,level=.8,what=paint((ORA,GRN,AMB)[k%3],.4,.4)))
    if tall and not him:      # a long shelf under the machines
        S.add(box(w,.040,.26,.008),oak,(cx,.50,.06)); r=R_(3)
        for i in range(int(w/.42)):
            X=x0+.3+i*.42; k=i%5; k==0 and Splant(S,(X,.54,.06),30,.40,pot='#EDE3D6',leaf='#3E7A47',n=15,seed=7+i,big=1.1); k==1 and Sjar(S,(X,.54,.06),0.,.30,.095,level=.8,what=paint((ORA,GRN,AMB)[i%3],.4,.4)); k==2 and S.add(merge(*[(box(.045+.02*r.rand(),.20+.08*r.rand(),.16,.004),(X-.13+j*.062,.54,.05)) for j in range(5)]),paint((GRN,'#7C3B52','#1F4A5E')[i%3],.5,.2)); k==3 and S.add(box(.26,.16,.18,.008),OAK(.8,2),(X,.54,.06)); k==4 and S.add(merge(*[(coin3(.055,.012),(X+.004*j,.54+j*.013,.07)) for j in range(9)],*[(coin3(.055,.012),(X+.13,.54+j*.013,.05)) for j in range(5)]),gold('#D8A43E'))
    S.sun((.50,-.62,-.72),'#FFF1DC',1.62,.030,3.6 if tall else 4.4); S.look=dict(vig=.14,bloom=.04,exp=.80,con=1.12); S.ao=(.30,.80); S.ticks.append(lambda t:[l.__setitem__('at',np.asarray(S.eye(t).to,float)*[1,1,0]) for l in S.lamps if l['kind']==0]); C=Colours_(); C.acc,C.acc2,C.deep,C.cream,C.gold,C.w0,C.w1=ORA,AMB,GRN,CRE,'#D8A43E','#F3E7D6','#E9C9A2'; S.P=C; return S
Z=.115
def board_(D,w=1.74,y0=1.10,y1=3.20,col=None,trim=True):
    """the enamel board of a machine; its front lies at z = Z"""
    M=D.M; ox=D.ox; h=y1-y0; oak=OAK(1.3,4); M.put(box(w+.13,h+.13,.12,.03),oak,(ox,y0-.065,.02)); M.put(box(w,h,.05,.03),Skin(col or CRE,rough=.22,coat=.55),(ox,y0,.085)); br=gold('#D8A43E')
    if trim: M.put(merge((box(w+.03,.022,.035,.008),(ox,y1-.012,.10)),(box(w+.03,.022,.035,.008),(ox,y0-.01,.10)),(box(.022,h,.035,.008),(ox-w/2,y0,.10)),(box(.022,h,.035,.008),(ox+w/2,y0,.10)),*[(lathe([(1e-4,0),(.017,0),(.014,.010),(1e-4,.013)],16).moved(rot=(90,0,0)),(ox+sx*(w/2-.055),y,Z)) for sx in (-1,1) for y in (y0+.055,y1-.055)]),br)
def top_(D,txt,y,t,w=1.7,h=.26,skin=None):
    """big letters of brass that stand on a board"""
    k=1/70.; W_=(tw(txt,BIG,100.)+3.*(len(txt)-1))*k; h=min(h,w/max(.01,W_)); n=Sword(D.S,txt,h=h,font=BIG,depth=.075,skin=skin or gold('#F2B94C'),how='stand',t0=t-.1,step=min(.06,.5/max(1,len(txt)))); ride(n,D.M,(D.ox,y,.06)); return n
def label(D,txt,x,y,w,h=.20,t=None,bg=None,ink='#FFFFFF',emit=0.,move=None):
    """an enamel label with a word; with t: it flips to its word at second t"""
    bg=bg or GRN; n=D.M.nest(move=move) if move else D.M.nest(move=(lambda q:((D.ox+x,y,Z+.022),(180*(1-P(q,t-.12,.62,EASY)),0,0),1.)) if t is not None else (lambda q:((D.ox+x,y,Z+.022),(0,0,0),1.))); n.put(box(w,h,.022,.010),paint(bg,.25,.5),(0,-h/2,0)); z=fit(txt,BIG,h*78,w*100-9,.03); face_(n,w-.02,h-.02,lettering(txt,z,0,ink),(0,0,.0120),9.,bg,.25,emit); n.put(card(w-.02,h-.02),paint('#3A342B',.4,.3),(0,0,-.0120),(0,180,0)); return n
def knob(D,x,y,f,on='#6FD07A',off='#6B4A3A',r=.034):
    """a small lamp in a brass ring: f(t) 0..1"""
    M=D.M; M.put(lathe([(r+.002,-.02),(r+.020,-.02),(r+.020,.010),(r+.004,.018)],32).moved(rot=(90,0,0)),gold('#D8A43E'),(D.ox+x,y,Z+.012)); l=M.put(ballm(r,20),glow(on,2.8),(D.ox+x,y,Z+.02),shadow=False); D.S.ticks.append(lit(l,f,.07)); M.lamp((D.ox+x,y,Z+.22),on,lambda t:.28*f(t),.5); return l
def test(F,L):
    for p in L:
        x=p.o.get('thing')
        if x and x not in THINGS3 and x!='dukaan': raise Bad('picture %d (%s): there is no thing "%s". Take dukaan or one of: %s'%(p.i+1,p.n,x,', '.join(THINGS3)))
        for x in p.o.get('signs',[]) if p.n=='albaabbo' else []:
            if x not in ICO: raise Bad('picture %d: a sign is one of %s'%(p.i+1,', '.join(ICO)))
SK.more='THINGS for "thing": dukaan a small shop, '+THING_SAY+'\nSIGNS for "signs": '+', '.join(ICO)
Hall.ox=property(lambda s:0. if (s.tall or not s.him) else 1.20)
# ================================================================ money and numbers
@pic('how something is made or earned: money, results; a system that runs, or that is stuck','a wall machine: a coin goes in, rolls over rails, wheels turn, the counter runs, coins fall into the drawer; with stuck: a gate stops it, red question marks',least=3.6,group='mishiin',snd=lambda S,p,e,F:S.row('money-coin-drop',[e.get('name',p.t0+1.4)+.9+.24*i for i in range(4)],db=-9.) if p.o['stuck']!='haa' else S('mechanical-switch-light',e.get('name',p.t0+1.4)+.6,db=-6.),name=('LACAG',9),stuck=('maya',4))
def mishiin(D,p):
    SL['top']=p.o['name'].upper(); t1=p.T('name',.30); st=p.o['stuck']=='haa'; f=warp((p.t0,.9),(t1,2.35),rate=1.,stop=6.1) if st else warp((p.t0,14.6),(t1,15.7),rate=1.,stop=20.3); L=Later(D.S,f,D.X+D.ox); M=machine(L); L.done(); D.look(3.62 if D.tall else 3.80,.92 if D.tall else 1.50,1.95)
@pic('a number that grows: money, people, days, views; how many in the end','a counter of black wheels runs up to the number, a crank turns',least=2.8,group='tiro',snd=(('number','mechanical-ratchet-light' if 0 else 'click-rocker-soft',-.6,-9.),),number=('10,000',9),word=('macmiil',16),sign=('',2))
def tiro(D,p):
    dg=re.sub(r'\D','',p.o['number']) or '0'; k=max(3,min(6,len(dg))); v=int(dg[-6:]); y0,y1=(1.42,2.98); board_(D,1.74,y0,y1); t1=max(p.t0+1.5,p.T('number',.45)); a=max(p.t0+.6,t1-1.5) if p.t0>0 else .2; val=lambda t:v*bez(.30,.0,.25,1.)(clamp((t-a)/(t1+.35-a))); cell=min(.30,1.42/(k*1.12)); cy=2.40; counter(D.M,D.S,(D.ox,cy,Z),cell,val,k); wd=p.o['word'].upper(); label(D,wd,0,1.70,min(1.5,.35+.105*len(wd)),.26,max(p.lo,p.T('word',.65))); K_=D.M.nest((D.ox+.93,cy,.08),(0,90,0)); Kr=K_.nest(move=lambda t:((0,0,.02),(0,0,-720*bez(.30,.0,.25,1.)(clamp((t-a)/(t1+.35-a)))),1.)); Kr.put(box(.045,.30,.022,.008),steel(),(0,-.03,0)); Kr.put(rodm(.022,.12,16,.006).moved(rot=(90,0,0)),paint(AMB,.3,.5),(0,.25,.01)); [knob(D,x,2.80,lambda t,i=i:P(t,t1+.1+.06*i,.25)*(.75+.25*math.sin(t*5+i)),'#FFC24A') for i,x in enumerate(np.linspace(-.62,.62,7))]
    if p.o['sign']: top_(D,p.o['sign'],y1+.05,p.t0+.5 if p.t0>0 else -1.)
    D.look(3.3 if p.o['sign'] else 3.1,1.3)
@pic('how much, how strong, how full: pressure, energy, risk, quality, level from low to high','a large gauge: the needle climbs from the green to the red, or falls back',least=2.8,group='tiro',snd=(('value','mechanical-ratchet-light' if 0 else 'click-rocker-soft',.0,-8.),),word=('CADAADIS',14),low=('yar',9),high=('badan',9),value=('85',3),before=('15',3))
def cabbir(D,p):
    M=D.M; ox=D.ox; R=.80; cy=2.16; oak=OAK(1.3,4); br=gold('#D8A43E'); nz=lambda x,d:clamp(float(re.sub(r'[^\d.]','',str(x)) or d)/100.); a,b=nz(p.o['before'],15),nz(p.o['value'],85); t1=p.T('value',.45); M.put(lathe([(1e-4,-.02),(R+.16,-.02),(R+.16,.05),(R+.10,.075),(1e-4,.075)],80).moved(rot=(90,0,0)),oak,(ox,cy,.02)); M.put(lathe([(R-.02,.07),(R+.055,.07),(R+.055,.11),(R+.02,.135),(R-.02,.12)],90).moved(rot=(90,0,0)),br,(ox,cy,.02))
    def d(cv):
        cv.drawCircle(0,0,R*100,fill('#F9F0E1')); 
        for i in range(60):
            u=i/60; an=150+240*u; col=cmix(cmix(GRN,'#FFFFFF',.12),AMB,min(1,u*2)) if u<.5 else cmix(AMB,'#B3301C',(u-.5)*2); q=skia.Path(); q.addArc(skia.Rect.MakeLTRB(-62,-62,62,62),an,4.6); cv.drawPath(q,stroke(col,15,cap='butt'))
        for i in range(41): an=math.radians(150+6*i); r1=50 if i%5 else 46; cv.drawLine(r1*math.cos(an),r1*math.sin(an),53*math.cos(an),53*math.sin(an),stroke(INK,2.2 if i%5==0 else 1.1))
        z=fit(p.o['word'].upper(),BIG,17,78,.04); cv.drawPath(tpath(p.o['word'].upper(),BIG,z,0,36,'c',.04),fill(INK)); [cv.drawPath(tpath(q.upper(),BIG,fit(q.upper(),BIG,12,30),x,58,'c'),fill(INK,.85)) for q,x in ((p.o['low'],-34),(p.o['high'],34))]
    disc_(M,R,d,(ox,cy,.132),q=6.,rough=.25); v=lambda t:a+(b-a)*(1-math.exp(-max(0,t-t1+.15)*2.3)*math.cos(max(0,t-t1+.15)*4.6))+.008*math.sin(t*7); N=M.nest(move=lambda t:((ox,cy,.150),(0,0,120-240*v(t)),1.)); N.put(D.S and box(.030,.60,.012,.004),paint('#B3301C',.3,.4),(0,-.10,0)); N.put(zrod(.075,.030,.006),br,(0,0,0)); D.S.add(card(2*R,2*R),glass('#FFFFFF',al=.05),(D.X+ox,cy,.20),shadow=False) if 0 else None; D.look(3.14,1.18,1.98)
@pic('progress: how far something is, almost done, watch to the end, how much is left','a bar on a green board fills, its knob rolls to the end and turns into a tick',least=2.6,group='tiro',snd=(('to','mechanical-slider-light',-.7,-8.),),word=('HORUMAR',14),start=('10',3),to=('100',3))
def horumar(D,p):
    y0,y1=1.52,2.66; board_(D,1.74,y0,y1,GRN); nz=lambda x,d:clamp(float(re.sub(r'[^\d.]','',str(x)) or d)/100.); a,b=nz(p.o['start'],10),nz(p.o['to'],100); t1=max(p.t0+1.7,p.T('to',.6)); t0=max(p.t0+.6,t1-1.6) if p.t0>0 else .2; f=lambda t:a+(b-a)*EASY(clamp((t-t0)/(t1-t0))); n=D.M.nest((D.ox,2.06,Z)); rail(n,.0,.012,1.36,f,lambda t:P(t,t1+.05,.55,EASY) if b>.985 else 0.,1.25); q=face_(D.M,.62,.30,lambda cv:None,(D.ox+.48,2.44,Z+.004),8.,INK,.3,.55); st={'v':None}
    def pc(t):
        v=int(round(f(t)*100))
        if v==st['v']: return
        st['v']=v; im=np.ascontiguousarray(printed(62,30,lambda cv:cv.drawPath(tpath('%d%%'%v,BIG,26,31,24.5,'c'),fill('#FFC24A')),8.,'#17130F')[...,:3]); q.skin.paint(im) if hasattr(q.skin,'paint') else setattr(q,'skin',Skin(img=im,rough=.3,coat=.5,emit=.8))
    D.S.ticks.append(pc); pc(p.t0); label(D,p.o['start']+'%',-.62,1.73,.26,.15,bg=GRD); label(D,p.o['to']+'%',.62,1.73,.30,.15,bg=GRD); top_(D,p.o['word'].upper(),y1+.055,p.T('word',.10) if p.t0>0 else -1.); D.look(3.05,1.42)
# ================================================================ decisions and ways
@pic('yes or no, on or off, before and now, a decision that turns something on','a board with two words and a brass lever: it goes from one to the other, a lamp lights',least=2.8,group='go_aan',snd=(('second','mechanical-switch-light',.10,-2.),),first=('MAYA',9),second=('HAA',9),word=('',14))
def haamaya(D,p):
    M=D.M; ox=D.ox; y0,y1=1.38,2.92; board_(D,1.74,y0,y1); br=gold('#D8A43E'); t1=max(p.t0+1.4,p.T('second',.55)); fl=lambda t:P(t,t1,.60,EASY); on_=lambda t:P(t,t1+.26,.40,SLOW); A,B_=p.o['first'].upper(),p.o['second'].upper(); z=min(fit(A,BIG,46,76),fit(B_,BIG,46,76)); a=face_(M,.82,.52,lettering(A,z,0,'#3A342B'),(ox-.42,2.34,Z+.002),6.); face_(M,.82,.52,lettering(B_,z,0,'#B7AB99'),(ox+.42,2.34,Z+.002),6.); g=face_(M,.82,.52,lettering(B_,z,0,'#FFFFFF'),(ox+.42,2.34,Z+.0035),6.,GRN,.25,.30); g.skin=g.skin.but(soft=True); g.fl|=2; D.S.ticks.append(lambda t:(setattr(g,'on',g.on and on_(t)>.01),g.skin.k.__setitem__('al',on_(t))))
    M.put(box(.012,.60,.008),paint('#C9B79E',.5,.2),(ox,2.06,Z)); M.put(merge((lathe([(1e-4,0),(.135,0),(.135,.024),(.110,.036),(1e-4,.036)],48).moved(rot=(90,0,0)),(ox,1.70,Z)),*[(box(.07,.08,.08,.008),(ox+sx*.30,1.86,Z+.02)) for sx in (-1,1)]),br); L_=M.nest(move=lambda t:((ox,1.70,Z+.045),(0,0,mix(48,-48,fl(t))),1.)); L_.put(box(.050,.40,.030,.008),copper()); L_.put(lathe([(1e-4,0),(.034,0),(.058,.08),(.062,.15),(.044,.225),(1e-4,.24)],32),paint('#17130F',.25,.6),(0,.38,0)); knob(D,-.42,2.72,lambda t:1-on_(t),'#FF6A4A'); knob(D,.42,2.72,on_); M.lamp((ox+.42,2.3,.6),'#FFE2B0',lambda t:.5*on_(t),1.1)
    if p.o['word']: top_(D,p.o['word'].upper(),y1+.055,p.t0+.8 if p.t0>0 else -1.)
    D.look(3.3 if p.o['word'] else 3.05,1.28)
@pic('many possibilities, platforms, where to begin, which way is right; one of them opens','eight small doors with signs: one after another opens and shuts, the right one stays open and shines',least=3.4,group='go_aan',snd=(('open','creak',.0,-9.),),signs=(['globe','cart','play','pin','chat','cam','phone','star'],(7,3,8)),open=('3',1),word=('',14))
def albaabbo(D,p):
    V=p.o['signs']; n=len(V); M=D.M; ox=D.ox; cols=['#B5532F',GRN,AMB,'#1F4A5E','#7C3B52','#5D6B2E','#A36400','#3A3530']; cs=3 if n in(3,5,6) else 4 if n>6 else 2; rows=(n+cs-1)//cs; cw,ch=1.66/cs,min(.86,1.95/rows); y1=3.14; y0=y1-rows*ch-.10; board_(D,1.80,y0,y1); o_=max(1,min(n,int(re.sub(r'\D','',p.o['open']) or 3)))-1; te=max(p.t0+1.9,p.T('open',.72)); a=p.t0+.75 if p.t0>0 else .3; seq=[(a+i*max(.35,(te-.5-a)/3),j) for i,j in enumerate([k for k in (1,n-1,n//2,0,2) if k!=o_][:3])]
    for i,k in enumerate(V):
        r_,c=divmod(i,cs); m=min(cs,n-r_*cs); x=ox+(c-(m-1)/2)*cw; y=y1-.09-(r_+1)*ch+.03; w_,h_=cw*.74,ch*.80
        def op(t,i=i): return .98*P(t,te-.05,.95,EASY) if i==o_ else .55*sum(P(t,s_,.50,EASY)*(1-P(t,s_+.62,.45,EASY)) for s_,j in seq if j==i)
        d=Sdoor(D.S,(0,0,0),0,.80,.80*h_/w_,paint(cols[i%8],.30,.45),op,paint('#FBF3E6',.35,.4),side=1 if c<cs/2 else -1,panels=(1,1)); ride(d,M,(x,y,Z),0,w_/.80); hh=.80*h_/w_; ins=np.ascontiguousarray(printed(80,hh*100,lambda cv,i=i:cv.drawPath(tpath('?',BIG,86,40,hh*50+30,'c'),fill('#FFC45A')) if i!=o_ else cv.drawPath(poly([(20,hh*50+2),(35,hh*50+18),(62,hh*50-20)]),stroke('#FFFFFF',11)),5.,'#2B1E14' if i!=o_ else GRN)[...,:3]); d.put(card(.80,hh),Skin(img=ins,emit=.9,rough=.6),(0,hh/2,-.012),shadow=False); d.lamp((0,.6,.55),'#FFC976',lambda t,op=op:.55*op(t),.8); zz=1 if c<cs/2 else -1; lf=d.leaf; q=ICO[k](); lf.put(lathe([(1e-4,0),(.225,0),(.232,.008),(.225,.018),(1e-4,.018)],44).moved(rot=(90*zz,0,0)),gold('#D8A43E'),(.40,hh*.58,.030*zz)); im=np.ascontiguousarray(printed(44.,44.,lambda cv,q=q,k=k:(cv.drawCircle(22,22,20.8,fill(CRE)),cv.drawPath(xform(q,2.3,2.3,22,22),stroke(INK,2.6) if k not in('play','star') else fill(INK))),6.)); lf.put(card(.44,.44),Skin(img=im,cut=True,rough=.25,coat=.5),(.40,hh*.58,.0495*zz),(0,0 if zz>0 else 180,0),shadow=False)
    if p.o['word']: top_(D,p.o['word'].upper(),y1+.055,p.t0+.8 if p.t0>0 else -1.)
    D.look(3.45 if p.o['word'] else 3.22,min(1.3,y0-.05),2.0)
@pic('choosing out: what is good stays, what is bad goes; a filter, customers, ideas, habits','balls fall out of a funnel onto a flap: green ones roll to one side, red ones to the other',least=3.4,group='go_aan',snd=lambda S,p,e,F:S.row('wood-tick',[p.t0+1.2+.33*i for i in range(int(max(1,(p.end-p.t0-1.8)/.33)))],db=-10.),good=('SAX',10),bad=('KHALAD',10))
def shaandho(D,p):
    M=D.M; ox=D.ox; board_(D,1.74,1.10,3.06); br=gold('#D8A43E'); M.put(lathe([(.075,0),(.075,.06),(.085,.065),(.235,.26),(.242,.285),(.228,.285),(.075,.085),(.064,0)],48),br.but(two=True),(ox,3.02,.24)); M.put(merge(*[(box(.018,.62,.10,.005),(ox+sx*.085,2.42,Z+.05)) for sx in (-1,1)]),br); r=R_(5); n=22; a=p.t0+.55 if p.t0>0 else -1.2; good=[r.rand()<.55 for _ in range(n)]; T=[a+i*.33 for i in range(n)]; fl=lambda t:max([-1.]+[0.]*0) if 0 else next((34*(1 if good[i] else -1)*(1-2*0) for i in range(n-1,-1,-1) if t>T[i]+.18),34.)
    st=[34.]
    def ang(t): v=0.; [v:=mix(v,34.*(1 if good[i] else -1),P(t,T[i]+.20,.16,LIN)) for i in range(n) if t>T[i]]; return v
    F_=M.nest(move=lambda t:((ox,2.20,Z+.055),(0,0,ang(t)),1.)); F_.put(box(.60,.030,.11,.008),copper(),(0,-.015,0)); M.put(zrod(.040,.13,.008),br,(ox,2.20,Z))
    for sx,w_,c in ((-1,p.o['good'],GRN),(1,p.o['bad'],'#B3301C')): M.put(merge((box(.72,.022,.30,.006),(ox+sx*.45,1.36,Z+.14)),(box(.72,.30,.022,.006),(ox+sx*.45,1.36,Z+.29)),(box(.022,.30,.30,.006),(ox+sx*.45-.35,1.36,Z+.14)),(box(.022,.30,.30,.006),(ox+sx*.45+.35,1.36,Z+.14))),paint(c,.35,.4)); z=fit(w_.upper(),BIG,20,62,.03); face_(M,.66,.22,lettering(w_.upper(),z,0,'#FFFFFF'),(ox+sx*.45,1.51,Z+.302),9.,c,.3,.12)
    b=ballm(.062,24); cn=[0,0]
    for i in range(n):
        g=good[i]; k=cn[0 if g else 1]; cn[0 if g else 1]+=1; sx=-1 if g else 1; bx=ox+sx*(.20+.105*(k%5)+.03*r.rand()); by=1.44+.115*(k//5)+.02*r.rand(); bz=Z+.10+.09*(k%2)
        def mv(t,i=i,sx=sx,bx=bx,by=by,bz=bz):
            u=t-T[i]
            if u<0: return None
            if u<.30: y=3.0-9.*u*u*.98; return (ox,max(2.27,y),Z+.06),(0,0,0),1.
            if u<.62: q=(u-.30)/.32; return (ox+sx*.36*q,2.27-.24*q+.0,Z+.06),(0,0,-sx*400*q),1.
            q=clamp((u-.62)/.34); return (ox+sx*.36+(bx-ox-sx*.36)*q,mix(2.03,by,q*q),mix(Z+.06,bz,q)),(0,0,-sx*(400+300*q)),1.
        M.put(b,paint(GRN if g else '#C0391F',.18,.9),move=mv)
    D.look(3.34,1.02)
@pic('parts that work together: team, system, one thing moves the other, causes','toothed wheels with words on them: one begins to turn and drives the others',least=3.0,group='mishiin',snd=(('words','wood-tick',.05,-7.),),words=(['qorshe','shaqo','natiijo'],(10,2,3)))
def giiraan(D,p):
    M=D.M; ox=D.ox; V=p.o['words']; n=len(V); T=p.Ts('words',.08,.62); board_(D,1.80,1.04,3.22,'#E9D9C2'); G_=(((-.30,2.68),.44,16,1.),((.38,2.10),.46,17,-16/17.),((-.34,1.55),.42,15,16/15.)) if n==3 else (((-.26,2.62),.52,18,1.),((.24,1.66),.56,19,-18/19.)); sk=(gold('#D8A43E'),steel(),copper()); a=T[0]+.1; w_=lambda t:0. if t<a else 34*(t-a)*min(1.,(t-a)/1.2)
    for i,(((x,y),r,k,v),q,t) in enumerate(zip(G_,V,T)):
        ncut(M,D.S,gearpath(k,50.,.17,.0 if 0 else .16,0),.070,r/50.,sk[i],move=lambda t_,x=x,y=y,v=v,k=k,i=i:((ox+x,y,Z+.05),(0,0,v*w_(t_)+(180/k if i%2 else 0)),1.),bevel=1.6,top=1.2,q=6.); c=(GRN,ORA,INK)[i]; N=M.nest(move=lambda t_,x=x,y=y,t=t:((ox+x,y,Z+.165),(0,180*(1-P(t_,t-.15,.65,EASY)),0),1.)); N.put(lathe([(1e-4,-.012),(r*.70,-.012),(r*.72,0),(r*.70,.012),(1e-4,.012)],56).moved(rot=(90,0,0)),gold('#D8A43E')); disc_(N,r*.66,lambda cv,q=q,c=c,r=r:(cv.drawCircle(0,0,99,fill(c)),cv.drawPath(tpath(q.upper(),BIG,(z:=fit(q.upper(),BIG,r*46,r*66*1.78,.02)),0,z*.36,'c',.02),fill('#FFF6E6'))),(0,0,.0135),emit=.10,rough=.3); disc_(N,r*.66,lambda cv,c=c:cv.drawCircle(0,0,99,fill('#3A342B')),(0,0,-.0135),(0,180,0))
    D.look(3.28,.98,1.96)
@pic('two to five steps, things to do, advice: one after another is done','a board with numbered rows: at every word its plate turns over and its lamp goes on',least=3.4,group='liis',snd=(('items','click-snap-soft',.05,-4.),),items=(['Sawir nadiif','Qiime cad','Jawaab degdeg'],(18,2,5)),title=('',14))
def liis(D,p):
    V=p.o['items']; n=len(V); T=p.Ts('items',.08,.78); h={2:.44,3:.40,4:.36,5:.32}[n]; gp=.075; y1=3.10; y0=y1-n*(h+gp)-gp; board_(D,1.80,y0,y1)
    for i,(q,t) in enumerate(zip(V,T)):
        y=y1-gp-h/2-i*(h+gp); N=D.M.nest(move=lambda t_,y=y,t=t:((D.ox-.70,y,Z+.022),(180*(1-P(t_,t-.25,.60,EASY)),0,0),1.)); N.put(lathe([(1e-4,-.010),(h*.40,-.010),(h*.41,0),(h*.40,.010),(1e-4,.010)],48).moved(rot=(90,0,0)),gold('#D8A43E')); disc_(N,h*.36,lambda cv,i=i:(cv.drawCircle(0,0,99,fill(GRN)),cv.drawPath(tpath(str(i+1),BIG,h*46,0,h*16.6,'c'),fill('#FFFFFF'))),(0,0,.0115)); disc_(N,h*.36,lambda cv:(cv.drawCircle(0,0,99,fill('#B3301C')),cv.drawPath(tpath('?',BIG,h*46,0,h*16.6,'c'),fill('#FFFFFF'))),(0,0,-.0115),(180,0,0)); label(D,q.upper(),.055,y,1.20,h*.84,t,bg=(INK,GRN,INK,GRN,INK)[i] if 0 else INK,ink='#FFE9C4'); knob(D,.77,y,lambda t_,t=t:P(t_,t+.25,.25))
    if p.o['title']: top_(D,p.o['title'].upper(),y1+.055,p.T('title',.02) if p.t0>0 else -1.)
    D.look(3.42 if p.o['title'] else 3.18,min(1.25,y0-.05),1.98)
# ================================================================ up, open, light
@pic('growth step by step, going up, uploading, a level higher, a business that rises','a small lift on brass rods carries a thing up past the marks of a scale; arrows light up',least=3.0,group='kor',snd=(('*','mechanical-slider-light',.3,-8.),),thing=('dukaan',11),word=('HORUMAR',10),marks=(['0','50','100'],(5,3,3)))
def wiish(D,p):
    M=D.M; ox=D.ox; y0,y1=1.02,3.34; board_(D,1.80,y0,y1); br=gold('#D8A43E'); X=ox-.02; M.put(merge((rodm(.020,y1-y0-.10,18),(X-.40,y0+.05,.30)),(rodm(.020,y1-y0-.10,18),(X+.40,y0+.05,.30)),*[(box(.05,.05,.20,.01),(X+sx*.40,y,.20)) for sx in (-1,1) for y in (y0+.10,(y0+y1)/2,y1-.12)]),br); a=p.t0+.70 if p.t0>0 else .3; e=max(a+1.7,min(p.hi+.1,p.end-.5)); u=lambda t:bez(.42,0,.28,1.)(clamp((t-a)/(e-a))); yl=lambda t:mix(y0+.17,y1-.98,u(t)); M.put(tube([(X,y0+.2,.22),(X,y1-.10,.22)],.009,8),flat('#4A4036',.8)); g=D.S.cut(gearpath(12,50.,.10,.18,5),.05,.130/50,br); [setattr(i,'lo',((0,0,0),(0,0,0),1.)) or setattr(i,'mv',lambda t:((X,y1-.10,.24),(0,0,-(yl(t)-y0)/.13*57.3),1.)) or M.L.append(i) for i in g.L]
    def scale(cv):
        for i in range(21): y=100-i*10.0; big=i%10==0; cv.drawLine(-15,y,-15+(13 if big else 7),y,stroke('#3A342B',1.1 if big else .6,cap='butt'))
        [cv.drawPath(tpath(str(q),BIG,(z:=fit(str(q),BIG,16,22)),4,100-i*100+z*.36,'c'),fill('#3A342B')) for i,q in enumerate(p.o['marks'])]
    face_(M,.34,2.16,scale,(ox-.70,(y0+y1)/2,Z+.002),6.,CRE)
    def up_(cv): cv.save(); cv.rotate(-90); wd=p.o['word'].upper(); z=fit(wd,BIG,34,205,.08); cv.drawPath(tpath(wd,BIG,z,0,z*.36,'c',.08),fill(ORA)); cv.restore()
    face_(M,.34,2.16,up_,(ox+.70,(y0+y1)/2,Z+.002),6.,CRE)
    for i in range(6): y=y0+.42+i*.32; q=poly([(-9,4),(0,-5),(9,4),(9,9),(0,0),(-9,9)],True); g=D.S.cut(q,.012,.012,glow('#E79A2A',1.4)); [setattr(k,'lo',((X,y,Z+.002),(0,0,0),1.)) or setattr(k,'mv',None) or M.L.append(k) or D.S.ticks.append(lit(k,lambda t,y=y:math.exp(-((yl(t)+.75-y)/.38)**2)*smooth((t-a+.3)/.5)*(1-smooth((t-e)/.5))+.10,.0)) for k in g.L]
    P2=M.nest(move=lambda t:((X,yl(t),.0),(0,0,0),1.)); P2.put(box(.98,.050,.50,.012),OAK(1.2,6),(0,-.05,.34)); P2.put(merge((box(1.0,.016,.012,.004),(0,-.034,.595)),*[(box(.07,.20,.08,.012),(sx*.40,-.05,.30)) for sx in (-1,1)]),br); P2.put(lathe([(1e-4,0),(.36,0),(.36,.014),(1e-4,.014)],60),paint('#17130F',.35,.3),(0,0,.35)); sp=lambda t:12*math.sin((t-a)*1.7)*smooth((t-a)/.8)
    if p.o['thing']=='dukaan': L=Later(D.S,warp((p.t0,5.6),rate=1.),D.X); T_=Nest(L); ride(T_,P2,(0,.016,.35),0,.86); b0=T_.base; T_.base=lambda t=None:(lambda Q:None if Q is None else _mul(Q,place_((0,0,0),(0,sp(D.now),0),1.)))(b0(D.now)); D.now=p.t0; D.S.ticks.insert(0,lambda t:setattr(D,'now',t)); shop_small(L,T_); doll(T_,(.315,0,.165),.30,-14)
    else: h_=heights(p.o['thing']); q=thing(D.S,p.o['thing'],(0,0,0),1.,D.P,e-.4); ride(q,P2,(0,.016,.35),0,.62/max(.8,h_)) if isinstance(q,Nest) else None
    D.look(3.44,.96,1.98)
@pic('a shop or a page that opens, a beginning, something is ready, good news for customers','the shutter of a small shop goes up, light, shelves full of goods, somebody behind the counter; the sign turns from shut to open',least=3.4,group='kor',snd=(('back','mechanical-slider-light',-.9,-7.),('back','wood-tick',.55,-5.)),name=('ONLINE',12),front=('XIRAN',8),back=('FURAN',8))
def dukaanka(D,p):
    SL.update(name=p.o['name'].upper(),front=p.o['front'].upper(),back=p.o['back'].upper()); t1=max(p.t0+1.6,p.T('back',.5)); f=warp((p.t0,17.3 if p.t0>0 else 17.6),(t1,18.75),rate=1.,stop=26.); L=Later(D.S,f,D.X+D.ox); M0=Nest(L,(0,-.12,.05),180); shop_back(L,M0); L.done(); D.look(3.72,.82,2.02)
@pic('an idea, understanding, a solution, light goes on','a large bulb hangs on a cable; the switch clicks and its light falls over the wall, a plate shows the word',least=2.6,group='kor',snd=(('word','click-toggle-on-soft',-.05,-2.),),word=('FIKRAD',14),line=('',22))
def nal(D,p):
    M=D.M; ox=D.ox; t1=p.T('word',.40); br=gold('#D8A43E'); board_(D,1.74,1.90,3.22,GRD); B0=M.nest(move=lambda t:((ox,3.08,.36),(1.6*math.sin((t-p.t0)*1.5),0,2.2*math.sin((t-p.t0)*1.1)),1.)); M.put(merge((box(.16,.16,.02,.008),(ox,2.98,Z)),(rodm(.016,.26,14).moved(rot=(90,0,0)),(ox,3.08,Z))),br); s=1.06; B0.put(lathe([(.05*s,0),(.115*s,0),(.125*s,-.05*s),(.125*s,-.20*s),(.10*s,-.24*s),(.05*s,-.24*s)],44),br.but(two=True)); g=B0.put(lathe([(.09*s,-.22*s),(.13*s,-.30*s),(.27*s,-.48*s),(.325*s,-.68*s),(.30*s,-.86*s),(.19*s,-1.0*s),(1e-4,-1.05*s)],64),glass('#FFF6E0',.20),shadow=False); u=np.linspace(-1,1,60); fi=B0.put(tube(np.c_[.11*s*u,(-.64+.05*np.cos(u*14))*s,0*u],.010*s,8),glow('#FFC46A',7.),shadow=False); on_=lambda t:P(t,t1,.30)*(.95+.05*math.sin(t*23)); D.S.ticks.append(lit(fi,on_,.04)); hl=B0.put(ballm(.235*s,40),Skin('#FFB24E',emit=2.4,al=.42,soft=True),(0,-.66*s,0),shadow=False); D.S.ticks.append(lit(hl,on_,0.)); D.S.ticks.append(lambda t:setattr(hl,'on',hl.on and t>t1)); [B0.put(tube([(sg*.11*s,-.64*s,0),(sg*.045*s,-.24*s,0)],.006*s,6),steel()) for sg in (-1,1)]; B0.lamp((0,-.64,.34),'#FFE4BE',lambda t:1.7*on_(t),3.4); B0.lamp((0,-.62,-.12),'#FFE4BE',lambda t:.7*on_(t),1.4)
    wd=p.o['word'].upper(); y=1.60; w_=min(1.72,.42+.135*len(wd)); M.put(box(w_+.08,.44,.06,.02),OAK(1.2,9),(ox,y-.22,.05)); q=face_(M,w_,.36,lettering(wd,fit(wd,BIG,31,w_*100-14,.05),0,'#FFB53A',track=.05),(ox,y,Z+.0),8.,'#231C16',.3,1.7); D.S.ticks.append(lit(q,lambda t:P(t,t1+.10,.45,SLOW),.08)); M.put(box(.13,.20,.03,.010),Skin(CRE,rough=.22,coat=.55),(ox+.66,2.10,Z)); L_=M.nest(move=lambda t:((ox+.66,2.20,Z+.025),(mix(24,-24,P(t,t1-.06,.10)),0,0),1.)); L_.put(box(.045,.085,.022,.006),paint(INK,.3,.4),(0,-.042,0))
    if p.o['line']: label(D,p.o['line'],0,1.20,1.62,.22,max(t1+.6,p.T('line',.75)),bg=GRN)
    sd=D.S.lamps; D.look(3.24,1.06 if p.o['line'] else 1.30,1.95)
@pic('news, a date and a place, facts one after another, a message that changes','a black board of flaps as in a station: letters rattle and stop at the words',least=3.0,group='liis',snd=lambda S,p,e,F:[S.row('playing-card-slide',[t+.05,t+.15,t+.26,t+.38],db=-9.) for t in (e.get('rows') or [])],rows=(['CUSUB','MAANTA'],(12,1,4)),head=('',14))
def loox(D,p):
    R=[r_.upper() for r_ in p.o['rows']]; n=len(R); T=p.Ts('rows',.12,.74); c=max(6,max(len(q) for q in R)); cell=min(.24,1.60/c); hh=n*cell*1.65; y=2.28; B_=Sflap(D.S,[[(0.,' '),(max(p.t0+.7,t-.55) if p.t0>0 else max(.1,t-.55),q.center(c)[:c])] for q,t in zip(R,T)],(D.X+D.ox,y,.16),0.,cell=cell,cols=c,ink='#FFF1D6',body='#17181C',speed=17.); D.M.put(box(1.86,hh+.34,.08,.03),OAK(1.3,4),(D.ox,y-hh/2-.17,.03)); [knob(D,x,y+hh/2+.10,lambda t,i=i:.5+.5*math.sin(t*4+i*1.3),'#FFC24A',r=.022) for i,x in enumerate((-.6,-.3,0,.3,.6))] if 0 else None
    if p.o['head']: top_(D,p.o['head'].upper(),y+hh/2+.20,p.t0+.7 if p.t0>0 else -1.)
    D.look(max(3.0,y+hh/2+.62),min(1.45,y-hh/2-.2),1.96)
# ================================================================ he is in the picture
@pic('he speaks and names two or three things: what he offers, who he is, what matters','he on the wall, under him plates turn over one after another at his words',him=True,least=2.8,group='isaga',snd=(('words','click-snap-soft',.05,-4.),),words=(['khibrad','kalsooni','natiijo'],(14,1,3)))
def isaga(D,p):
    V=p.o['words']; n=len(V); T=p.Ts('words',.10,.75); h=.40; y1=2.36 if D.tall else 2.94; y0=y1-n*(h+.08)-.08; board_(D,1.80,y0,y1); D.ys['isaga']=1085. if D.tall else 1002.; [label(D,q.upper(),0,y1-.08-h/2-i*(h+.08),1.60,h*.86,t,bg=(GRN,ORA,INK)[i]) for i,(q,t) in enumerate(zip(V,T))]; D.look(2.4,1.05)
@pic('call to action: follow, like, comment, share, subscribe, write to me','he on the wall, under him large enamel buttons that are pressed on the word and light up',him=True,group='isaga',snd=(('buttons','click-tap-medium',.10,-2.),),buttons=(['FOLLOW'],(12,1,3)))
def raac(D,p):
    V=p.o['buttons']; n=len(V); T=p.Ts('buttons',.35,.8); h=.42; y1=2.36 if D.tall else 2.80; y0=y1-n*(h+.10)-.10; D.ys.update({'raac':1085.} if D.tall and n>2 else {}); board_(D,1.80,y0,y1,'#E9D9C2'); f='big-shoulders-display-800'
    for i,(q,t) in enumerate(zip(V,T)):
        y=y1-.10-h/2-i*(h+.10); w_=1.56; c=(ORA,GRN,AMB)[i]; pr=lambda t_,t=t:math.sin(math.pi*clamp((t_-t)/.40)); N=D.M.nest(move=lambda t_,y=y,pr=pr:((D.ox,y,Z+.05-.045*pr(t_)),(0,0,0),1.)); N.put(S_:=D.S and _pill(w_,h*.86,.09),paint(c,.22,.6)); z=fit(q.upper(),BIG,h*70,w_*100-40,.05); im=np.ascontiguousarray(printed(w_*92,h*80,lambda cv,q=q,z=z:cv.drawPath(tpath(q.upper(),BIG,z,w_*46,h*40+z*.36,'c',.05),fill('#FFF8EA')),9.)); k=N.put(card(w_*.92,h*.80),Skin(img=im,cut=True,rough=.3,emit=1.),(0,0,.0935),shadow=False); D.S.ticks.append(lit(k,lambda t_,t=t:.35+.65*P(t_,t+.12,.25),.1)); N.lamp((0,0,.5),'#FFE2B0',lambda t_,t=t:.5*P(t_,t+.12,.3),1.)
    D.look(2.4,1.05)
def _pill(w,h,d):
    k=.01; p=skia.Path(); p.addRRect(rr(-w/2/k,-h/2/k,w/k,h/k,h/2/k)); return prism_(p,k,d)
def prism_(p,k,d):
    """a body with this outline (centimetres), d metres deep, its back at z = 0"""
    m=skia.PathMeasure(p,False); L_=m.getLength(); n=72; Q=np.array([(lambda q:(q.x()*k,-q.y()*k))(m.getPosTan(L_*i/n)[0]) for i in range(n+1)]); c=Q[:-1].mean(0); R=[(1.,0.),(1.,d*.80),(.985,d*.93),(.955,d),(.0005,d)]; return grid(np.array([[(c[0]+(x-c[0])*s_,c[1]+(y-c[1])*s_,z) for x,y in Q] for s_,z in R]),None,True) if 0 else merge(grid(np.array([[(c[0]+(x-c[0])*s_,c[1]+(y-c[1])*s_,z) for x,y in Q] for s_,z in R])),grid(np.array([[(c[0]+(x-c[0])*s_,c[1]+(y-c[1])*s_,z) for x,y in Q] for s_,z in R])[::-1]))
