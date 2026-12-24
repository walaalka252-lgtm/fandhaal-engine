"""Nafta iyo aqoonsiga: sand at night. He is the screen of a tablet that lies in it; what the soul is, is drawn in the sand, and the wind takes away what is only a name."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from studio.sand import *
from studio.sea import person
F=Film(os.path.join(os.path.dirname(os.path.abspath(__file__)),'nafta.json'),last=1765,font=('hanken-grotesk-700','playfair-display-500i')); w=F.w; frame,N,W,H,SRC=F.frame,F.N,F.W,F.H,F.SRC
SAND=sand('#2E86B6',.8); MOON=(-.76,-.52,.36); CY=lig('#DDEEF8',1.); DN=Dunes(40.,5200.,3)
def desert(him=None,moon=2.9,at=MOON,glow=1.):
    """the sand under the moon; the screen of his tablet lights what is near"""
    S=Place(F,SAND,phone(W,H) if him is None else him); S.air=.0; S.follow=0.; S.hmax=150.; S.dof=1.1; S.near=lambda t:[]
    def lit(t):
        k=S.dim(t); S.lamps=[dict(far=1,at=at,col=CY*moon*k,size=.10,gobo=1)]+([dict(at=(S.him.x+x,S.him.y+y,150),col=lig('#A6E6FF',.17*glow),size=.6,reach=330.) for x,y in ((-1090,0),(1090,0),(-700,-680),(0,-690),(700,-680),(-700,680),(0,690),(700,680))] if S.him else [])+list(S.near(t)); S.env=(lig('#17598A',.13*k),lig('#0A1E30',.05),[dict(d=(-.6,-.5,.62),w=.30,h=.30,soft=.5,col=lig('#9FDcFF',.9)),dict(d=(.34,-.40,.85),w=.26,h=.24,soft=.30,col=lig('#FFE6BC',1.5*k)),dict(d=(.5,.4,.75),w=.5,h=.4,soft=.6,col=lig('#174D7A',.4))])
    S.lit=lit; S.hills=dunes(DN); layers(S,S.hills); S.gobo=Moonlight(S,690.,.05); return S
# ---------------- three states of the soul
def ring(cx,cy,r,a0=-90.,n=150,turns=1.): a=np.radians(a0)+np.linspace(0,2*np.pi*turns,n); return np.c_[cx+r*np.cos(a),cy+r*np.sin(a)]
def tangle(cx,cy,r,seed=3,n=900,loops=17):
    q=np.random.RandomState(seed); u=np.linspace(0,1,n); x=sum(q.rand()*np.sin(2*np.pi*(f*u+q.rand())) for f in (3,5,7.5,loops)); y=sum(q.rand()*np.sin(2*np.pi*(f*u+q.rand())) for f in (3.5,5.5,8,loops+1.3)); z=np.c_[x,y]; z/=np.abs(z).max(0); d=np.hypot(*z.T); z*=(np.minimum(1,1/np.maximum(d,1e-6))*.86)[:,None]; return np.array([cx,cy])+z*r
def placeA():
    S=desert(); cy=-1330.; t1=w('Nafeheennu',6.0); t3=w('saddex',8.5); X=(-800.,0.,800.); R=318.
    nm=carved('nafta',430,-width('nafta',430)/2,-1870,t1+.35,1.15,w=25,depth=14); S.add(nm.t); pen=stylus(); S.fly.append(Fly(pen,drawer(pen,[nm])))
    for i,x in enumerate(X): c=Carve([ring(x,cy,R)],t3-.30+.22*i,.75,w=22,depth=10,e=SOFT); S.add(c.t)
    a=Carve([tangle(X[0],cy,R*.86)],t3+.05,1.55,w=13,depth=10,e=lambda k:k**.8); S.add(a.t)
    u=np.linspace(0,1,520); tau=u*13.2; q=np.exp(-u*.55); pd=np.c_[X[1]+R*.84*q*np.sin(tau*1.0+.2),cy+R*.70*q*np.sin(tau*1.5+1.1)]; b=Carve([pd],w('xaaladood',8.95)-.15,2.0,w=11,depth=9,e=lambda k:1-(1-k)**1.35); S.add(b.t); bob=turned(92,[(0,78),(9,76),(20,62),(33,44),(41,26),(45,12)],2.,'#D2342C',.14,0.,1.); S.add(bob)
    def swing(t): (bob.x,bob.y),_=b.tip(max(t,b.t0)); bob.on=t>t3-1.2
    S.ticks.append(swing); yy=np.arange(-R*.80,R*.81,R*.80/6); cl=Carve([np.c_[np.linspace(X[2]-math.sqrt(max(1,(R*.86)**2-v*v)),X[2]+math.sqrt(max(1,(R*.86)**2-v*v)),60),np.full(60,cy+v)] for v in yy],t3+.22,1.15,w=17,depth=9,gap=0.); 
    st=pebble(54,'#E9EEF0',4); st.x,st.y=X[2]+70,cy+30; r_=lambda:np.hypot(*np.meshgrid((np.arange(cl.t.pw)/cl.t.q-cl.t.w/2+cl.t.x-st.x),(np.arange(cl.t.ph)/cl.t.q-cl.t.h/2+cl.t.y-st.y)));  d=r_().astype(np.float32); k=np.clip((168-d)/26,0,1); cl.H0=cl.H0*(1-k)+(-9*np.cos((d-58)*2*np.pi/40.)*.75)*k*np.clip((d-40)/14,0,1); cl.R=np.clip((np.arange(cl.t.pw)/cl.t.pw)[None].astype(np.float32)*.96+.02*np.sin(np.arange(cl.t.ph)*.2)[:,None].astype(np.float32),0,1); cl.soft=.05; S.add(cl.t,st)
    def string(x,c,t):
        if not bob.on: return x
        p_,z=S.project(c,[(bob.x+(X[1]-bob.x)*k_,bob.y+(cy-bob.y)*k_,78+1000*k_) for k_ in np.linspace(0,1,13)]); m=np.zeros(x.shape[:2],np.uint8); [cv2.line(m,tuple(int(v*8) for v in p_[i]),tuple(int(v*8) for v in p_[i+1]),int(255*(1-i/12)**1.3),2,cv2.LINE_AA,3) for i in range(12)]; a=m[...,None].astype(np.float32)/255*.8; return x*(1-a)+np.array((235,214,190),np.float32)*a
    S.over=string; S.go((5.88,1.45,Cam(0,-1760,.80,16,-2)),(7.75,1.35,Cam(0,-1420,.71,20,1)),(10.10,1.35,None)); return S
F.shoot(placeA,5.90,11.48,lambda t:1000)
# ---------------- what the soul wants: mixed, then parted
def placeB():
    S=desert(); S.near_=(1.22,.40,.285); S.zoom=lambda t:smooth((t-16.3)/1.3)*(1-smooth((t-28.1)/1.0)); r_=np.random.RandomState(12); CB,CR=(-2700.,-70.),(-1590.,-30.); A_=[(CB[0],CB[1])]+[(CB[0]+q*math.cos(i*2*math.pi/n+q),CB[1]+q*math.sin(i*2*math.pi/n+q)) for q,n in ((112,6),(218,12),(322,18)) for i in range(n)]; B_=scatter(33,*CR,300,285,72,5); nb,nr=len(A_),len(B_); mx=scatter(nb+nr,-2130,-30,560,400,66,9); r_.shuffle(mx); tp=w('kala',22.8)-.15; P_=[]; tr=[]; wn=[]
    for i,(q0,q1) in enumerate(zip(mx,A_+B_)):
        blue=i<nb; R=(27+9*r_.rand()) if blue else (24+17*r_.rand()); o=pebble(R,('#46C4EE','#A9E4F8','#2E9FD2','#E6F4F8')[r_.randint(4)] if blue else ('#D63A31','#8E1F22','#E8564A','#5A1A20')[r_.randint(4)],i,1.); d=1.05+.55*r_.rand(); t0=tp+.55*r_.rand(); m_=((q0[0]+q1[0])/2+(r_.rand()-.5)*160,(q0[1]+q1[1])/2+(r_.rand()-.5)*(300 if not blue else 190)); W_=smoothway([q0,m_,q1],60); o.W,o.t0,o.d,o.r0,o.r1=W_,t0,d,r_.rand()*360,(r_.rand()-.5)*500; P_.append(o); tr.append(W_); wn.append((t0,t0+d)); S.add(o)
    T0,T1=min(a for a,_ in wn),max(b for _,b in wn); trk=Carve(tr,T0,T1-T0,w=26,depth=5.5,bank=.35,q=.8,when=wn,soft=.02); S.things.insert(1,trk.t)
    def move(t):
        for o in P_: k=clamp((t-o.t0)/o.d); k=1-(1-k)**2.2 if k<1 else 1.; j=k*59; a=int(min(58,j)); q=o.W[a]*(1-(j-a))+o.W[a+1]*(j-a); o.x,o.y=q; o.rot=o.r0+o.r1*k
    S.ticks.append(move); tg,tb=w('wanaagsan',25.),w('xun',27.6)
    for i,q in enumerate((56,166,271,378)): c=Carve([ring(*CB,q,-90+i*70)],tg-.75+.16*i,.85,w=23,depth=8,e=SOFT); S.things.insert(1,c.t)
    zz=[]
    for i in range(17):
        a=i*2*math.pi/17+r_.rand()*.3; q=[(CR[0]+60*math.cos(a),CR[1]+60*math.sin(a))]
        for j in range(6): b=a+(.34 if j%2 else -.34)*(.6+.8*r_.rand()); R=110+j*58+20*r_.rand(); q.append((CR[0]+R*math.cos(b),CR[1]+R*.93*math.sin(b)))
        q=np.array(q); zz.append(np.vstack([np.c_[np.linspace(a_[0],b_[0],12),np.linspace(a_[1],b_[1],12)] for a_,b_ in zip(q[:-1],q[1:])]))
    zc=Carve(zz,tb-.42,.95,w=17,depth=10,q=.9,when=[(tb-.42+.35*r_.rand(),tb+.15+.35*r_.rand()) for _ in zz]); S.things.insert(1,zc.t); pen=stylus(); g1=carved('wax wanaagsan',205,CB[0]-width('wax wanaagsan',205)/2,CB[1]+585,w('wax',24.84)-.10,1.10,w=17,depth=11); g2=carved('wax xun',205,CR[0]-width('wax xun',205)/2,CR[1]+585,w('wax',27.39)-.10,.75,w=17,depth=11); S.add(g1.t,g2.t); S.fly.append(Fly(pen,drawer(pen,[g1,g2],away=(520,-520,330),az=-34,leave=(-260,760,300))))
    tf=w('fahanto',17.8); nz=tex.fb(256,sc=5,oc=4,seed=33)
    def cover(X,Y,t):
        u=clamp((t-tf+.75)/1.9)
        if u>=1: return None
        n=cv2.remap(nz,(X*.06)%256,(Y*.09)%256,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); f=(X+3000)/2200.; k=np.clip((u*1.75-f-(n-.5)*.7)/.42,0,1); e=np.clip((-1120-X)/620,0,1); return 66*(1-k*k*(3-2*k))*e*e*(3-2*e)
    layers(S,bury(S,cover),S.hills); gu=Gust(lambda t:.95*math.sin(math.pi*clamp((t-tf+1.0)/2.5))**1.5 if tf-1<t<tf+1.5 else 0.); S.over=lambda x,c,t:gu(x,t,c)
    S.go((16.15,1.55,Cam(-1545,25,.575,13,1)),(20.2,3.4,Cam(-1600,20,.60,15,.3)),(23.95,1.45,Cam(CB[0]+10,CB[1]+170,.86,17,-2)),(26.10,1.45,Cam(CR[0]-10,CR[1]+165,.86,17,2)),(28.05,1.35,None)); return S
F.shoot(placeB,16.17,29.42,lambda t:mix(1000,1012,smooth((t-16.3)/.8)))
# ---------------- what is only a name, and what is inside
# his own outline in the footage at 40.2 s, from one arm over the cap to the other
HIS=[(508,930),(512,840),(520,745),(534,662),(556,590),(596,543),(664,521),(742,502),(806,486),(838,470),(832,440),(816,412),(806,384),(797,352),(786,315),(781,284),(788,266),(798,256),(800,205),(812,146),(840,88),(886,51),(942,37),(992,39),(1036,57),(1078,86),(1106,126),(1118,172),(1124,226),(1125,264),(1130,284),(1124,318),(1112,362),(1101,398),(1085,430),(1078,456),(1104,470),(1166,483),(1240,492),(1300,503),(1346,541),(1386,592),(1414,655),(1428,745),(1436,840),(1440,930)]
def placeC():
    S=desert(); X0=2330.; tp,ts,ti,tm=w('aqoonsiyada',32.2),w('sharciyada',34.55),w('ID',35.3),w('wixii',36.3); r_=np.random.RandomState(5)
    pp=passport(x=X0-560,y=-90,rot=-9.,z=4); le=letter(x=X0+520,y=-60,rot=6.,z=4); mc=[minicard(0,x=X0-250,y=330,rot=-13.,z=3),minicard(1,x=X0+290,y=350,rot=9.,z=3)]; ic=idcard(x=X0,y=30,rot=-3.,z=16.); D_=[(pp,tp-.30),(mc[0],tm-.05),(mc[1],tm+.18),(le,ts-.30),(ic,ti-.28)]
    for o,_ in D_: S.add(o); o.p=(o.x,o.y,o.rot,o.z)
    nx=X0-width('Magacaaga',300)/2; tn=w('magacaaga',37.27); nm=carved('Magacaaga',300,nx,800,tn-.15,.80,w=21,depth=12); S.things.insert(1,nm.t); pen=stylus(); S.fly.append(Fly(pen,drawer(pen,[nm],away=(520,-520,330)))); tw_=w('laga',38.2)-.45
    def f(t):
        for o,t0 in D_: k=clamp((t-t0)/.62); e=1-ENTER(k); o.on=k>0; o.x,o.y,o.rot,o.z=o.p[0]+210*e,o.p[1]-560*e,o.p[2]+24*e,o.p[3]+30*min(1,e*1.6); o.sc=1+.20*e; o.al=min(1.,k*5)
        if ic.on and t<tw_+2.4: ic.show(F.foot(int(round(t*30))),F.face)
    S.ticks.append(f); nz=tex.fb(256,sc=5,oc=4,seed=35)
    def cover(X,Y,t):
        u=clamp((t-tw_)/2.05)
        if u<=0: return None
        n=cv2.remap(nz,(X*.055)%256,(Y*.085)%256,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); f_=(X-X0+1250)/2600.; k=np.clip((u*1.8-f_-(n-.5)*.75)/.40,0,1); return 44*k*k*(3-2*k)*np.clip((X-X0+1500)/300,0,1)*(lambda e:e*e*(3-2*e))(np.clip((X0+1370-X)/480,0,1))
    gu=Gust(lambda t:math.sin(math.pi*clamp((t-tw_+.35)/2.9))**1.3 if tw_-.35<t<tw_+2.55 else 0.)
    # the one inside: a body pressed into the sand, a light in the chest that runs out along fine lines
    BX=5080.; O=smoothway([(x-974+BX,y-520) for x,y in HIS],420); HE=np.array([958.-974+BX,648.-520]); ta,tg=w('aqoonsigaaga',39.2),w('gudaha',41.5); ol=Carve([O],ta+.02,1.55,w=27,depth=14,e=lambda k:k*.4+.6*k*k*(3-2*k),soft=.008); S.things.insert(1,ol.t); S.fly.append(Fly(stylus(),drawer(pen,[ol],away=(560,-520,330)))); i_=np.linspace(8,len(O)-9,170).astype(int); lines=[]; sg=np.linspace(0,1,70)[:,None]; nk=np.array([BX-24.,-20.])
    for q_,kk in zip(O[i_],.80+.16*r_.rand(170)**.6):
        if q_[1]<-50: c=np.array([948.-974+BX,270.-520]); e=c+(q_-c)*kk; p1=np.array([nk[0]+(e[0]-nk[0])*.16,nk[1]+34]); p2=np.array([nk[0]+(e[0]-nk[0])*.62,min(nk[1]-95,e[1]+110)]); p1[0]=np.clip(p1[0],nk[0]-66,nk[0]+62)
        else: c=np.array([958.-974+BX,200.]); e=c+(q_-c)*kk; p1=HE+np.array([(e[0]-HE[0])*.34,-70*(1 if q_[1]<180 else .2)]); p2=e+np.array([-(e[0]-HE[0])*.30,-44])
        lines.append((1-sg)**3*HE+3*(1-sg)**2*sg*p1+3*(1-sg)*sg*sg*p2+sg**3*e)
    ly=Carve(lines,tg-.55,1.55,w=7,depth=3.6,bank=.15,q=1.2,soft=.05,when=[(tg-.55+.10*r_.rand(),tg+.45+.50*r_.rand()) for _ in lines]); S.things.insert(2,ly.t); gl=Thing(ly.t.w,ly.t.h,1.2,ly.t.x,ly.t.y,drape=1.); gl.C[:]=bgr8('#7FDCFF'); gl.mat(None,.5,0,1.,0); G0=np.exp(-(ly.r/2.6)**2)*(.35+.65*np.clip(1-ly.R*.6,0,1)); co=Thing(640,640,1.,*HE,drape=1.); co.C[:]=bgr8('#D8F7FF'); co.mat(None,.5,0,1.,0); y2,x2=np.mgrid[0:co.ph,0:co.pw].astype(np.float32); C0=np.exp(-(np.hypot(x2-320,y2-320)/40.)**1.7)+.34*np.exp(-(np.hypot(x2-320,y2-320)/120.)**1.5); gl.early=co.early=True
    def glow(t): return smooth((t-tg+.60)/.8)*(1+.05*math.sin(t*9))
    def upg(t):
        k=glow(t); u=(t-ly.t0)/ly.d; gl.on=k>.01
        if gl.on: pu=.62+.38*np.cos(2*np.pi*(ly.R*1.6-(t-tg)*.75)); gl.A=(np.clip(G0*pu*np.clip((u-ly.R)/.05+.5,0,1)*k,0,1)*250).astype(np.uint8); gl.mip=None
    def upc(t):
        k=glow(t); co.on=k>.01
        if co.on: co.A=(np.clip(C0*k,0,1)*255).astype(np.uint8); co.mip=None
    gl.up=upg; co.up=upc; S.add(gl,co); S.near=lambda t:[dict(at=(*HE,90),col=lig('#7FE6FF',1.25*glow(t)),size=.6,reach=240.,spec=.3),dict(at=(*HE,300),col=lig('#8AE8FF',.7*glow(t)),spec=.3,size=.6,reach=640.)] if t>tg-.7 else []
    gw=carved('gudaha',235,BX-590-width('gudaha',235),110,tg-.10,.75,w=18,depth=11); S.things.insert(1,gw.t); g2=Thing(gw.t.w,gw.t.h,1.,gw.t.x,gw.t.y,drape=1.); g2.C[:]=bgr8('#A8ECFF'); g2.mat(None,.5,0,1.,0); W0=np.exp(-(gw.r/6.4)**2); g2.early=True
    def upw(t): u=gw.prog(t); g2.on=u>0; g2.A=(W0*np.clip((u-gw.R)/.012+.5,0,1)*235).astype(np.uint8) if g2.on else g2.A; g2.mip=None
    g2.up=upw; S.add(g2)
    layers(S,bury(S,cover),S.hills); S.over=lambda x,c,t:gu(x,t,c); S.go((30.92,1.55,Cam(X0-120,-10,.86,15,-2)),(33.6,2.2,Cam(X0-10,40,.80,16,0)),(36.45,1.25,Cam(X0,335,.70,18,1.5)),(39.05,1.75,Cam(BX-350,-10,.86,10,-1)),(41.0,2.0,Cam(BX-415,-14,.90,7,0))); S.chest=tuple(HE); return S
def door(A,B,k):
    """the light opens and he is there"""
    S=F.live.get(placeC) if hasattr(F,'live') else None; X,Y=(1500,560)
    if S is not None: (X,Y),=S.project(S.cam(42.9),[(*S.chest,0.)])[0]
    yy,xx=np.mgrid[0:H//2,0:W//2].astype(np.float32); d=np.hypot(xx*2-X,(yy*2-Y)*1.06); R=-170+2700*float(bez(.45,.04,.52,1)(clamp(k))); u=R-d; m=np.clip(u/320,0,1); m=m*m*(3-2*m); h=np.exp(-(np.minimum(u,0)/220)**2)*np.exp(-(np.maximum(u,0)/640)**2)*.90*float(smooth(clamp(k/.22)))*(1-float(smooth(clamp((k-.62)/.38)))); up=lambda q:cv2.resize(q.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; m,h=up(m),up(h); g=up(np.exp(-(u/160)**2)); return cv2.convertScaleAbs((A*(1-m)+B*m)*(1-h)+(bgr('#46B2DF')*(1-g)+bgr('#D2F3FF')*g)*h)
F.shoot(placeC,30.94,43.30,lambda t:1000,wet=(None,door))
# ---------------- alone, and among many
SD=math.degrees(math.atan2(-MOON[1],-MOON[0]))
def someone(kind,seed,s_=2.0,sit=False):
    t=Thing(64*s_,64*s_,2.0); person(t,t.w/2,t.h/2,s_*.92,kind,0.,seed,0.,sit); t.H*=.40; return t
def him_(s_=2.3):
    """the one it is about: black shirt, black cap, seen from above"""
    t=Thing(64*s_,64*s_,2.2); q=s_*.92; el=lambda a,b,cx=0,cy=0,ro=0:xform((lambda p:(p.addOval(skia.Rect.MakeLTRB(cx-a,cy-b,cx+a,cy+b)),p)[1])(skia.Path()),q,q,t.w/2,t.h/2,ro); B=lambda p,h,th,col,sh='round',**k:t.bit(p,th*q,4*q,sh,col=col,base=(h-th)*q,**{'rough':.7,**k})
    B(el(9.8,18.6,-1,0),34,13,'#16181C'); [B(xform((lambda p:(p.addOval(skia.Rect.MakeLTRB(-10.5,-4.6,10.5,4.6)),p)[1])(skia.Path()),q,q,t.w/2+8*q,t.h/2+sg*13*q,-sg*24),28,8,'#1B1E23') for sg in (-1,1)]; B(el(9.4,9.2),51,10,'#0D0F12',rough=.5); B(el(6.6,7.6,8.6,0),45,3,'#121418','bevel',rough=.4); B(el(1.3,1.3),52,1.6,'#2A2E34'); t.H*=.40; return t
def walk(pts,t0,d): W_=smoothway(pts,90); return (lambda t:(lambda k,j:(*(W_[int(min(88,j))]*(1-(j-int(min(88,j))))+W_[int(min(88,j))+1]*(j-int(min(88,j)))),k))(*(lambda k:(k,k*89))(1-(1-clamp((t-t0)/d))**1.7)))
def placeD():
    S=desert(False,moon=3.1); S.hmax=170.; PX,PY=330.,30.; me=him_(); me.x,me.y=PX,PY; me.rot=158.; S.add(me); r_=np.random.RandomState(21); t1,t2,t3,t4=w('keligaa',47.5),w('fekertaa',51.1),w('dad',53.9),w('gudaha',56.2)
    # his way here: footprints
    way=smoothway([(-2300,-900),(-1400,-560),(-700,-120),(-120,150),(PX-40,PY+14)],56); fp=Thing(2900,1500,.9,-1000,-300); fp.relief=True; fp.A[:]=255; foot_=np.zeros((fp.ph,fp.pw),np.float32)
    for i in range(1,55):
        d=way[i]-way[i-1]; a=math.atan2(d[1],d[0]); sg=1 if i%2 else -1; x,y=way[i]+sg*17*np.array([-math.sin(a),math.cos(a)]); u,v=(x-fp.x+fp.w/2)*fp.q,(y-fp.y+fp.h/2)*fp.q
        for dx,rx,ry in ((-7,8.5,6.5),(8,11.5,7.8)): cv2.ellipse(foot_,(int((u+dx*math.cos(a)*fp.q)*8),int((v+dx*math.sin(a)*fp.q)*8)),(int(rx*fp.q*8),int(ry*fp.q*8)),math.degrees(a),0,360,1.,-1,cv2.LINE_AA,3)
    b_=cv2.GaussianBlur(foot_,(0,0),1.8); fp.H=(-9*b_+5*np.clip(cv2.GaussianBlur(foot_,(0,0),6)*1.9-b_*1.6,0,1)).astype(np.float32); S.things.insert(0,fp)
    kg=carved('keligaa',470,-1120,-190,t1-.10,1.25,w=27,depth=15); S.things.insert(1,kg.t); pen=stylus(); S.fly.append(Fly(pen,drawer(pen,[kg],away=(620,-420,300))))
    # how he thinks: rings that run out from him in the sand
    ts=[t2-.60+.34*i for i in range(6)]; rg=[]
    for i,t0 in enumerate(ts): R=92+i*62; c=Carve([np.array([PX,PY])+np.c_[R*np.cos(np.linspace(0,2*np.pi,200)+i),R*np.sin(np.linspace(0,2*np.pi,200)+i)]],t0,.75,w=24,depth=8.5*(1-.06*i),bank=.5,q=.8,e=SOFT); S.things.insert(1,c.t); rg.append(c)
    # the many
    who=[]; kinds=['man','woman','shawl','man','man','woman','sailor','man','shawl','woman']; sil={'man':['m0','m2','m3','m4','q0','q1'],'sailor':['m1','m4'],'woman':['w0','w1','w2'],'shawl':['w1','w3','w2']}; n=0; Q=[]
    for R,m_ in ((560,7),(790,11),(1040,15),(1310,17)):
        for i in range(m_):
            a=i*2*math.pi/m_+R*.013+.22*r_.randn(); rr_=R+46*r_.randn(); x,y=PX+rr_*1.12*math.cos(a),PY+rr_*.80*math.sin(a)
            if any((x-u)**2+(y-v)**2<118**2 for u,v in Q): continue
            Q.append((x,y)); kd=kinds[n%10]; o=someone(kd,400+n,1.9+.16*r_.rand()); out=np.array([x-PX,(y-PY)*1.3]); out=out/np.linalg.norm(out); st=np.array([x,y])+out*(620+420*r_.rand())+np.array([-out[1],out[0]])*160*r_.randn(); o.go=walk([tuple(st),((st[0]+x)/2+60*r_.randn(),(st[1]+y)/2+60*r_.randn()),(x,y)],t3-1.05+.75*r_.rand(),1.9+.7*r_.rand()); o.i=n; o.dk=1.; S.add(o); who.append((o,sil[kd][r_.randint(len(sil[kd]))])); n+=1
    def f(t):
        for o,_ in who:
            x,y,k=o.go(t); x2,y2,_=o.go(t+.05); o.on=k>0; mv=math.hypot(x2-x,y2-y); a=math.degrees(math.atan2(y2-y,x2-x)) if mv>.25 else o.rot; tgt=math.degrees(math.atan2(PY-y,PX-x)); ph=t*7+o.i; o.x,o.y=x+0*math.sin(ph),y+1.6*math.sin(ph)*min(1,mv/4); o.rot=tgt+7*math.sin(ph)*min(1,mv/5)
        me.rot=158.+3*math.sin(t*.6)
    S.ticks.append(f); LS=440.; sh=[dict(p=silhouette('m0'),at=lambda t:(PX,PY),s=LS/1.74*1.06,w=215.)]+[dict(p=silhouette(nm),at=(lambda o:lambda t:(o.x,o.y))(o),s=LS/1.74*(.92+.12*((o.i*37)%10)/10),w=195.,k=(lambda o:lambda t:1. if o.on else 0.)(o)) for o,nm in who]; S.gobo=Moonlight(S,820.,.07,Shades(sh,SD,.90,2.6))
    # his own voice, felt in the sand around him
    import subprocess as sp
    au=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',SRC,'-ac','1','-ar','3000','-f','f32le','-'],stdout=sp.PIPE).stdout,np.float32); en=np.sqrt(np.convolve(au**2,np.ones(180)/180,'same')); en=np.clip(en/np.percentile(en,96),0,1.2)
    def voice(hh,c,m,x0,y0,p,t):
        k=smooth((t-t4+.55)/.6)
        if k<=0: return hh,c,m
        h,w_=hh.shape; X,Y=np.meshgrid((np.arange(0,w_,2)/p+x0-PX).astype(np.float32),(np.arange(0,h,2)/p+y0-PY).astype(np.float32)); d=np.hypot(X,Y); q=en[np.clip(((t-d/900.)*3000).astype(np.int32),0,len(en)-1)]; z=11.*k*q*np.sin(d*2*np.pi/46.)*np.exp(-(d/430.)**2)*np.clip((d-60)/50,0,1); return hh+cv2.resize(z.astype(np.float32),(w_,h),interpolation=cv2.INTER_LINEAR)*p*(hh<60*p),c,m
    layers(S,S.hills,voice); S.near=lambda t:[dict(at=(PX,PY,170),col=lig('#CFF5FF',.55*smooth((t-t4+.5)/.7)*(.55+.6*en[int(min(len(en)-1,max(0,t*3000)))])),size=.6,reach=330.)] if t>t4-.5 else []
    S.way=Way(Cam(-60,-40,.76,10,-2),(46.6,4.4,Cam(-110,-20,.80,8,1.5)),(50.4,3.0,Cam(PX-140,PY+60,.96,7,0)),(53.0,2.4,Cam(PX-20,PY+60,.63,4,-2)),(55.4,2.0,Cam(PX,PY+40,.94,3,1))); return S
wind=lambda A,B,k:blow(F,A,B,k)
F.shoot(placeD,46.42,58.05,lambda t:1000,wet=(wind,wind))
F.say(['Asalaamu calaykum','waraxmatullaahi wabarakaatuh','asxaabtayda [dhammaantiin]','meel kasta oo~aad','[dunida] ka joogtaan','isku~soo noqod [wanaagsan]','waxaan idiin rajeynayaa','[khayr] iyo [barwaaqo]','_Nafaheennu waxay leeyihiin','[saddex] [xaaladood] bay maraan','[Saddexdan] [xaaladood]','qof kasta oo inaga mid ah','inaynu [baranno]','isuna [fiirsanno]','waa [lagama] [maarmaan]','Markaad [naftaada] [fahanto]','macneheedu waa in','waxyaabaha naftaada','ay [rabto]','ay kuu [kala] [baxaan]','inay yihiin','_wax _wanaagsan','iyo inay yihiin','_wax _xun','Qof kasta oo inaga mid ah','[aqoonsi] baynu leenahay','marka laga soo tago','[aqoonsiyada] dawladuhu ay bixiyaan','[sharciyada,]','[ID] [card-yada]','iyo wixii la mid ah','_magacaaga','xataa','markii laga soo tago','[aqoonsigaaga] [dhabta] ahi','waa waxa _gudaha','aad ka tahay','Allaah subxaanahu','wa~tacaalaa ka~sokow','cid ogi aysan jirin','[adiga] maahane','Markaad [keligaa] tahay','naftaada [maxay] qabataa?','Markaad keligaa tahay','sideed u [fekertaa?]','Markaad keligaa tahay','iyadoo [dad] [fara] [badani]','ay ku ag joogaan','oo markaad [gudaha]','iskala [hadleyso]','sideed isu la [hadashaa?]'])
if __name__=='__main__': F.main()
