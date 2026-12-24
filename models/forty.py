"""40 maalmood: one desk at night. The phone we were watching lies on it; everything he says happens on paper, in ink and in brass."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from studio.stage import *; from studio import tex; from studio.props import *; import json
setup(1080,1920); W,H=1080,1920
G0=Ground(*tex.leather('#175040'),1.5)
D=json.load(open('B.data.json')); WD=D['words']
FIX={'heerarka':'heerar','ladawoon':'kala duwan','muqaala':'muuqaallo','farabadan':'fara badan','loga':'looga','dhamaanaayaa':'dhammaanayaa'}
def w(n,near=0.):
    c=[q['a'] for q in WD if q['w'].strip('.,!?').lower()==n]; return min(c,key=lambda v:abs(v-near)) if c else near
ease=bez(.5,0,.2,1); glide=bez(.42,0,.28,1)
class Path_:
    """a camera that goes from place to place: (time it leaves, seconds, where to)"""
    def __init__(s,start,*legs): s.a,s.L=start,legs
    def __call__(s,t):
        c=s.a
        for t0,d,b in s.L:
            if t<=t0: break
            c=c.mix(b,glide(clamp((t-t0)/d)))
        return c
FULL=Cam(0,0,.989,0,0)      # the screen of the phone fills the frame
LAMP=lig('#FFDDB0',1.30); COOL=lig('#8FC4B6',.13)
ENV=(lig('#6B8F86',.15),lig('#1A120A',.05),[dict(d=(-.75,-.5,.55),w=.34,h=.5,soft=.12,col=lig('#CFE6DF',1.1)),dict(d=(.32,-.42,.85),w=.30,h=.30,soft=.35,col=lig('#FFE2B4',3.2)),dict(d=(-.2,.9,.4),w=.9,h=.2,soft=.3,col=lig('#6A4A22',.8))])
def writing(th,txt,x,y,size,t0,d,wd=7.5,col='#10211C',font='EMSAllure',**k): S_,w_=hand(txt,size,font); return Ink(th,[q+[x,y] for q in S_],t0,d,w=wd,col=col,**k)
def penman(pen,th,inks,away=(700,-300,260),az=-40,el=42):
    """the pen goes from one writing to the next; between them it waits above the paper"""
    def net(t):
        pr=None
        for i in inks:
            if t<i.t0: nx=i; break
            if t<=i.t0+i.d: (x,y),l=i.tip(t); X,Y=th.at(x,y); return held(pen,(X,Y),az,el,th.z+l*16)
            pr=i
        else: nx=None
        far=lambda e,q:(lambda c:(c[0]+away[0]*e,c[1]+away[1]*e,th.z+away[2]*e))(th.at(*q))
        if pr is None: q=nx.tip(nx.t0)[0]; e=1-smooth((t-(nx.t0-.75))/.75); x,y,z=far(e,q)
        elif nx is None: q=pr.tip(1e9)[0]; e=smooth((t-pr.t0-pr.d)/.8); x,y,z=far(e,q)
        else: a,b=pr.tip(1e9)[0],nx.tip(nx.t0)[0]; k=clamp((t-pr.t0-pr.d)/(nx.t0-pr.t0-pr.d)); u=smooth(k); q=a*(1-u)+b*u; x,y=th.at(*q); z=th.z+math.sin(math.pi*k)*min(90,40+80*(nx.t0-pr.t0-pr.d))
        return None if e_far(pr,nx,t) else held(pen,(x,y),az,el,z)
    def e_far(pr,nx,t): return (pr is None and t<nx.t0-.75) or (nx is None and t>pr.t0+pr.d+.8)
    return net
# ================= first place: the phone, the notebook above it, calendar and watch to the left
def place1():
    S=Stage(G0,W,H); P=phone(); S.phone=P; S.add(P)
    cx,cy=-1720,-1480; c39=calendar(39,x=cx,y=cy,rot=-3.5); c39.z=49.6; b=calendar_base(c39); c40=calendar(40,x=cx,y=cy,rot=-3.5,seed=6); c40.z=51.4; S.add(*b[:2],c39,c40,b[2]); t0=3.42
    f=Fly(c40,lambda t:tear(c40,(t-t0)/1.55)); c40.up=lambda t:None; S.c40,S.t0=c40,t0; S.fly.append(f)
    wx,wy=-1660,-330; W0=watch(780,x=wx,y=wy,rot=11); cr=crown(W0); a=math.radians(11); R=W0.w/2+92; cr.x,cr.y=wx+R*math.sin(a),wy-R*math.cos(a); ch=chain([(cr.x+20,cr.y-60),(cr.x+200,cr.y-130),(cr.x+360,cr.y+40),(cr.x+300,cr.y+330),(cr.x+470,cr.y+620),(cr.x+390,cr.y+980),(cr.x+620,cr.y+1250)]); S.add(ch,cr,W0)
    hh,mh,sh=watch_hand(186,9.5),watch_hand(272,7.2),watch_hand(48,2.4,'x'); y0=W0.w/2*.285; back=lambda t:P(t,w('dib',5.6)-.10,1.35,bez(.5,0,.3,1)) if 0 else 0
    def turn(t):
        k=bez(.45,0,.25,1)(clamp((t-(w('dib',5.6)-.12))/1.45)); m=-22-(t<5.4)*0+(t-3)*1.2*(1-k)-420*k; mh.rot=11+m; hh.rot=11-118+m/12.; sh.rot=11+t*6*6-(k*2200)
    for q,z in ((hh,23),(mh,27)): q.x,q.y,q.z=wx,wy,z
    sh.x,sh.y,sh.z=wx-y0*math.sin(a),wy+y0*math.cos(a),23; hh.up=lambda t:turn(t); S.add(hh,mh,sh)
    L=foil('dib u dhac',196,-1640,300,3,w('dib',5.6)-.05,1.0); S.add(L)
    # the notebook
    N=sheet(1320,1560,'#EDE4D0',lines=118,top=330,margin=0,x=30,y=-1870,rot=-2.2,q=1.4,seed=9,rule='#5F8073'); N.z=17; S.add(cover(N),stack(N,6,2.8,7.),N); [S.add(q) for q in loops(N)]
    I=[]; col='#10211C'
    for i,(q,t1,d) in enumerate((('Qorshayaal',w('qorshayaal',8.5)-.10,.95),('Hadafyo',w('hadafyo',9.7)-.10,.75),('Yoolal waaweyn',w('yoolal',11.1)-.12,1.25))): y=500+i*236; I+=[Ink(N,box_(150,y-92,92),t1-.40,.30,w=9.,col=col),writing(N,q,318,y,156,t1,d,13.)]
    tw_=w('weli',13.2); I+=[writing(N,'weli',190,1250,205,tw_-.08,.50,15.),Ink(N,[np.c_[np.linspace(170,520,40),1300+10*np.sin(np.linspace(0,5,40))]],tw_+.55,.28,w=11,col=col)]
    pen=fountain_pen('#0F5540'); S.fly.append(Fly(pen,penman(pen,N,I))); ts=w('shalaay',15.8); art=stamp_art('SHALAY',760,250); art=rotate(art,-9); St=Print(N,(560,1060,730,356),art,ts,.05,'#A32A1C',.90,seed=5); Page(N,*I,St); hd=handle(350,1.6); S.add(hd); hd.z=0
    def grip(t):
        a_=smooth((t-ts+.62)/.60)*1.0; b_=smooth((t-ts-.16)/.62); e=(1-a_)+b_; hd.on=0<a_ and b_<1; X,Y=N.at(925,1238); hd.x,hd.y=X+e*1500,Y+e*420; hd.z=6+e*260; hd.sc=1+.35*e; hd.rot=-11+e*22
    hd.up=None; S.grip=grip; S.N=N
    S.cam=Path_(FULL,(1.78,1.70,Cam(cx+10,cy-20,.90,13,3)),(3.60,1.95,Cam(wx+20,wy+130,.93,22,-6)),(6.86,1.45,Cam(20,-1140,.615,9,0)),(9.6,5.2,Cam(35,-1180,.655,13,-1.2)),(16.18,1.15,FULL)); S.off=(620,-900,1250); S.reach=2000.; S.dim=lambda t:1-.26*smooth((t-6.9)/1.4); S.zoom=lambda t:smooth((t-5.5)/.5)*(1-smooth((t-16.25)/1.0)); return S
def rotate(a,deg):
    h_,w_=a.shape; M=cv2.getRotationMatrix2D((w_/2,h_/2),-deg,1.); c,s=abs(M[0,0]),abs(M[0,1]); W_,H_=int(h_*s+w_*c),int(h_*c+w_*s); M[0,2]+=W_/2-w_/2; M[1,2]+=H_/2-h_/2; return cv2.warpAffine(a,M,(W_,H_))
def foil(txt,size,x,y,rot,t0,d,font='young-serif-400',q=1.6):
    """gold leaf pressed into the leather, letter by letter"""
    w_=tw(txt,font,size)+60; t=Thing(w_,size*1.5,q,x,y,rot); m=t.solid(tpath(txt,font,size,w_/2,size*1.0,'c'),2.4,2.,'bevel',col='#EBC064',rough=.30,metal=1.); t.H+=(tex.fb(t.ph,t.pw,sc=60,oc=3,seed=4)-.5)*1.1*(m>127); A0=t.A.copy(); X=np.linspace(0,1,t.pw,dtype=np.float32)[None]; key=[None]
    def up(tm):
        k=clamp((tm-t0)/d)
        if k==key[0]: return
        key[0]=k; t.on=k>0; t.A=(A0*np.clip((k*1.25-X)/.16,0,1)).astype(np.uint8); t.mip=None
    t.up=up; t.on=True; up(-1); t.on=True; return t
def cover(N,col='#0E3A2D'):
    c=Thing(N.w+60,N.h+52,1.2,N.x,N.y,N.rot); C,H_,M_=tex.leather(col,seed=21); m=c.solid(rrpath(2,2,c.w-4,c.h-4,30),8,5,'bevel',tex=tex.cut(C,c.ph,c.pw),rough=.42); c.H+=tex.cut(H_,c.ph,c.pw)*.8*(m>127); return c
def loops(N,n=17,col=GOLD):
    """the wire that holds the pages, along the top"""
    o=[]; a=math.radians(N.rot); L=Thing(N.w,190,1.6,0,0,N.rot,16.); L.x,L.y=N.at(N.w/2,34)
    for i in range(n):
        x=70+i*(N.w-140)/(n-1)
        for dx in (-9,9): p=skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x+dx-4.5,20,9,124),4.5,4.5); L.bit(p,26,4.5,'round',col=col,rough=.2,metal=1.)
        h_=skia.Path(); h_.addOval(skia.Rect.MakeXYWH(x-21,132,42,30)); L.bit(h_,1.,1.,'bevel',col='#0A1512',rough=.9)
        for dx in (-9,9): p=skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x+dx-4.5,20,9,128),4.5,4.5); L.bit(p,26,4.5,'round',col=col,rough=.2,metal=1.)
    return [L]
def lampfor(S,t,k=1.):
    c=S.cam(t-.18); o=S.off; k=k*(S.dim(t) if hasattr(S,'dim') else 1.); return [dict(at=(c.x+o[0],c.y+o[1],o[2]),col=LAMP*k,size=.07,reach=S.reach,gobo=1),dict(far=1,at=(-.8,-.55,.62),col=COOL,size=.25)]
# ================= second place: the phone, coffee and glasses; to the right the long sheet
def tree(x,y,h,seed=0,depth=8,lean=0.):
    """a tree as pen strokes, and where its leaves are"""
    r=np.random.RandomState(seed); S_=[]; L=[]
    def go(x,y,a,l,d):
        n=max(6,int(l/7)); c=(r.rand()-.5)*.5; u=np.linspace(0,1,n); an=a+c*(u-.5)*1.1; q=np.c_[x+np.cumsum(np.sin(an))*l/n,y-np.cumsum(np.cos(an))*l/n]; S_.append((q,d,l)); x2,y2=q[-1]
        if d<=0 or l<h*.030: L.append((x2,y2,d)); return
        if d<=3: L.append((x2,y2,d))
        k=2 if r.rand()<.62 else 3
        for i in range(k): go(x2,y2,a*.86+(i-(k-1)/2)*(.62+.24*r.rand())+(r.rand()-.5)*.2,l*(.70+.13*r.rand()),d-1)
    go(x,y,lean,h*.26,depth); return S_,L
def wash(th,box,pts,rad_,t0,d,cols,k=.80,seed=1,grow=None):
    """watercolour: soft leaves that run into each other"""
    x,y,w_,h_=box; r=np.random.RandomState(seed); a=np.zeros((int(h_),int(w_)),np.float32)
    for px,py in pts:
        for _ in range(3): c=(int(px-x+(r.rand()-.5)*rad_*1.6),int(py-y+(r.rand()-.5)*rad_*1.6)); cv2.ellipse(a,c,(int(rad_*(.45+.6*r.rand())),int(rad_*(.32+.45*r.rand()))),r.rand()*180,0,360,1.,-1,cv2.LINE_AA)
    a=cv2.GaussianBlur(a,(0,0),2.2); n=tex.fb(int(h_),int(w_),sc=9,oc=5,seed=seed+3); a=np.clip((a+(n-.5)*.5-.35)*3.2,0,1); e=np.clip(a-cv2.GaussianBlur(a,(0,0),9),0,1); al=np.clip(a*(.46+.42*n)+e*.55,0,1); q=th.q; H_,W_=int(round(h_*q)),int(round(w_*q)); m=cv2.resize(tex.fb(int(h_),int(w_),sc=6,oc=4,seed=seed+9),(W_,H_)); c0,c1,c2=[np.array(bgr8(c),np.float32) for c in cols]; C=c0+(c1-c0)*np.clip(m*2.4-.7,0,1)[...,None]; g=np.clip((m-.60)*7,0,1)[...,None]; C=C*(1-g)+c2*g; return Print(th,box,(al*255).astype(np.uint8),t0,d,C,k,grow=grow,seed=seed,rag=.12,sm=2)
def place2():
    S=Stage(G0,W,H); P=phone(); S.phone=P; S.add(P); C=cup(400,x=-930,y=-650,rot=200); S.add(*C); G=spectacles(740,x=-905,y=470,rot=-62); S.add(G); K=S.cup=C[2]
    DX,DY=2330,-300; N=sheet(1560,2900,'#F1E9D8',x=DX,y=DY,rot=1.6,q=1.3,seed=15,age=.5,wave=3.); N.z=0; S.N=N; S.add(N); col='#10211C'; I=[]; tb=w('dib',25.6); td=w('dhamaad',27.6)
    ln=[(1296,2408),(1262,2466),(1320,2440),(1440,2350),(1452,2190),(1290,2085),(900,2050),(470,2020),(215,1905),(250,1760),(560,1695),(980,1678),(1330,1604),(1402,1450),(1210,1335),(770,1296),(330,1236),(172,1096),(330,964),(700,924),(1100,908),(1410,892)]
    A=hand('dib u dhac',262,'EMSAllure'); wx=A[1]; sx=170; I.append(Ink(N,[q+[sx,2380] for q in A[0]],tb-.10,.95,w=17.,col=col)); dx,dy=sx+wx+38,2378
    dot=np.c_[dx+7*np.cos(np.linspace(0,9,30))*np.linspace(1,.2,30),dy+7*np.sin(np.linspace(0,9,30))*np.linspace(1,.2,30)]; I.append(Ink(N,[dot],tb+1.02,.16,w=21.,col=col,nib=.9)); ln=[(dx+2,dy+2),(dx+8,dy+30),(dx-10,dy+62),(dx-26,dy+80)]; I.append(Ink(N,[np.array([[*q] for q in splpts(ln,40)])],w('ma',27.3)+.02,.34,w=17.,col=col,nib=.55))
    way=[(dx+60,dy+18),(1420,2330),(1462,2210),(1330,2095),(900,2052),(470,2020),(215,1905),(250,1760),(560,1695),(980,1678),(1330,1604),(1402,1450),(1210,1335),(770,1296),(330,1236),(172,1096),(330,964),(700,924),(1100,908),(1440,892)]; way=np.array(splpts(way,520)); t1,t2=28.12,31.25; LN=Ink(N,[way],t1,t2-t1,w=11.,col=col,nib=.6,wet=.4); I.append(LN); S.LN=LN
    when=lambda x,y: t1+(t2-t1)*float(np.argmin(np.hypot(way[:,0]-x,way[:,1]-y)))/len(way)
    M=[]; gr=('#3E7F57','#7FB07A','#C9A24A')
    # a seed, a shoot, a young tree, a great tree
    X,Y=640,2034; ts=when(X,Y); sd=skia.Path(); u=np.linspace(0,2*np.pi,40); M.append(Ink(N,[np.c_[X+26*np.cos(u+1),Y+44+17*np.sin(u+1)]],ts,.35,w=8,col=col,wet=.3)); M.append(wash(N,(X-60,Y+4,120,90),[(X,Y+44)],20,ts+.2,.6,('#8A5A2B','#B98A4A','#6B3F1D'),.85,3)); M+=[Ink(N,[np.array(splpts([(X+dx_*.3,Y+60),(X+dx_,Y+92),(X+dx_*1.7,Y+120+abs(dx_)*.2)],16))],ts+.35,.35,w=5,col=col,wet=.3) for dx_ in (-22,3,26)]
    X,Y=1010,1674; ts=when(X,Y); st=np.array(splpts([(X,Y),(X-10,Y-70),(X+6,Y-140)],24)); lf=lambda s_:np.array(splpts([(X+4,Y-136),(X+s_*50,Y-186),(X+s_*112,Y-176),(X+s_*92,Y-136),(X+s_*44,Y-122),(X+6,Y-134)],40)); M+=[Ink(N,[st,lf(1),lf(-1)],ts,.65,w=8,col=col,wet=.3),wash(N,(X-150,Y-220,300,130),[(X+40,Y-152),(X+76,Y-158),(X-40,Y-152),(X-76,Y-158)],24,ts+.35,.8,gr,.9,5,grow=(X,Y-130))]
    for (X,Y,h_,sd_,dp,rad_,dd) in ((560,1266,330,4,5,20,.9),(800,914,740,11,8,32,1.0)):
        ts=when(X,Y)-(.0 if h_<500 else .25); S_,L=tree(X,Y,h_,sd_,dp); mx=max(d for _,d,_ in S_)
        for dd_ in range(mx,-1,-1):
            q=[a for a,d,_ in S_ if d==dd_]
            if q: M.append(Ink(N,q,ts+(mx-dd_)*dd*.62/mx,dd*.42,w=max(4.2,(h_*.035)*(.66**(mx-dd_))),col=col,wet=.25,gap=.02))
        P_=np.array([(a,b) for a,b,_ in L]); x0,y0,x1,y1=P_[:,0].min()-90,P_[:,1].min()-90,P_[:,0].max()+90,P_[:,1].max()+90; M.append(wash(N,(x0,y0,x1-x0,y1-y0),P_,rad_,ts+dd*.45,1.3,gr,.92,sd_,grow=(X,Y-h_*.45)))
        if h_>500:
            r=np.random.RandomState(3); a=np.zeros((int(y1-y0),int(x1-x0)),np.uint8); [cv2.circle(a,(int(px-x0+(r.rand()-.5)*50),int(py-y0+22+(r.rand()-.5)*30)),int(13+6*r.rand()),255,-1,cv2.LINE_AA) for px,py in P_[r.choice(len(P_),26,False)]]; M.append(Print(N,(x0,y0,x1-x0,y1-y0),a,ts+dd+.35,.9,'#E0A32C',.93,grow=(X,Y-h_*.5),seed=8,rag=.10))
    I2=[writing(N,'nolosha',700,1905,210,w('nolosha',29.2)-.06,.75,14.),writing(N,'heerar',815,1076,158,w('heerarka',31.8)-.10,.42,12.),writing(N,'kala duwan',760,1216,158,w('ladawoon',32.2)-.06,.55,12.)]; Page(N,*I,*M,*I2)
    pen=fountain_pen('#0F5540'); S.fly.append(Fly(pen,penman(pen,N,I,away=(620,-420,300)))); X_,Y_=N.at(772,2230)
    S.cam=Path_(FULL,(20.25,1.35,Cam(-215,-70,.665,15,3)),(24.45,1.25,Cam(X_,Y_,.80,11,-1.5)),(28.05,3.0,Cam(N.at(780,1440)[0],N.at(780,1440)[1],.735,10,1.6)),(30.9,1.7,Cam(N.at(780,1330)[0],N.at(780,1330)[1],.690,7,1.6)),(32.72,1.30,FULL)); S.off=(620,-900,1250); S.reach=2100.; S.dim=lambda t:mix(1.,.80,smooth((t-24.3)/1.2)); S.zoom=lambda t:0.; return S
def splpts(p,n):
    m=skia.PathMeasure(spline([tuple(map(float,q)) for q in p]),False); L=m.getLength(); return [(lambda q:(q.x(),q.y()))(m.getPosTan(L*i/(n-1))[0]) for i in range(n)]
# ================= third place: many phones, the list of the year, brass words when the lamp goes out
def place3():
    S=Stage(G0,W,H); P=phone(); S.phone=P; S.add(P); r=np.random.RandomState(6); S.others=[]
    say=[w('sanadkii',44.8),w('sii',45.4),w('dhamaanaayaa',45.6)]
    pos=[(-1290,-260,-5,0),(1300,180,4,1),(-1240,1930,6,2),(60,2210,-3,3),(1330,2330,-7,4),(1360,-1990,5,5),(-1330,-2420,8,6),(-2560,-1330,-8,7),(-2500,860,5,1),(2570,-900,7,3),(2560,1270,-6,0),(-2560,3000,3,4),(2600,3400,5,2),(90,4400,4,6),(-1250,4100,-4,5),(1350,4500,3,7)]
    for i,(x,y,a,n) in enumerate(pos):
        q=phone(1080,1920,q=.5); q.x,q.y,q.rot=x,y,a; im=clip(n); q.k0=im; q.t0=w('kaasoo',40.3)-.55+.17*i+.05*r.rand(); S.others.append(q); S.add(q); q.last=None; q.pr=r.rand()
    def tick(t):
        for i,q in enumerate(S.others):
            k=smooth((t-q.t0)/.45)*(1-.0); st=(round(k,2),sum(t>=a+.03*i for a in say),int(t*5) if k>0 else 0)
            if st==q.last: continue
            q.last=st; a=cv2.convertScaleAbs(q.k0,alpha=k); a=np.ascontiguousarray(np.dstack([a,np.full(a.shape[:2],255,np.uint8)])); sf,cv=on(a)
            if k>0:
                for j,(tx_,ta) in enumerate(zip(('sanadkii','wuu sii','dhammaanayaa'),say)):
                    if t>=ta+.03*i: z=70 if j<2 else 56; yb=770+j*72; j==2 and cv.drawRRect(rr(34,yb-54,tw(tx_,'hanken-grotesk-700',z,-.02)+40,74,18),fill('#A32A1C')); text(cv,tx_,'hanken-grotesk-700',z,54 if j==2 else 36,yb,fill('#FFFFFF'),'l',-.02)
                u=(q.pr+(t-39)*.06)%1; cv.drawRRect(rr(34,938,472,7,3.5),fill('#FFFFFF',.35)); cv.drawRRect(rr(34,938,472*u,7,3.5),fill('#FFFFFF',.95))
            sf.flushAndSubmit(); q.show(a[...,:3])
    S.tick=tick
    # the list
    N=sheet(1500,2050,'#EFE7D6',x=-20,y=-3420,rot=-1.4,q=1.3,seed=31,age=.45,wave=3.); S.N=N; S.add(cover(N,'#5A2A16') if 0 else N); col='#10211C'; I=[]; X_=[]; t1=w('waxyaabihi',46.9); n=9
    I.append(writing(N,'Bilowgii sanadka',190,250,172,t1-.75,1.0,15.)); I.append(Ink(N,[np.c_[np.linspace(180,1290,60),318+9*np.sin(np.linspace(0,6,60))]],t1+.30,.30,w=9,col=col))
    rs=np.random.RandomState(12); tx0=w('aysan',50.1)-.05
    for i in range(n):
        y=500+i*168; ta=t1+.42+i*.24; I.append(Ink(N,box_(190,y-74,78),ta,.13,w=8.5,col=col)); q=[]; x=340.
        for wd_ in range(2 if i%3 else 3):
            L=min(170+rs.rand()*240,1330-x)
            if L<90: break
            q.append(scribble(x,y-6,L,62,int(rs.randint(1e6)))); x=float(q[-1][:,0].max())+62
            if x>1240: break
        I.append(Ink(N,q,ta+.10,.30,w=8.5,col=col)); X_.append(Ink(N,cross(229,y-35,62,seed=i),tx0+i*.095,.15,w=17,col='#B02A1B',nib=.75,wet=0,k=.92))
    Page(N,*I,*X_); pen=fountain_pen('#0F5540'); S.fly.append(Fly(pen,penman(pen,N,I,away=(700,-380,320))))
    # brass words: the second one falls apart
    S.lt=[]; tn,tj=w('naya',51.9),w('jab',52.1); y=-1840; f='bricolage-grotesque-800'; z=330
    def lay(tx_,x0,y,t0,brk):
        x=x0
        for i,c in enumerate(tx_):
            q=letters(c,z,f,top=46,edge=15,q=1.6); wd_=tw(c,f,z,-.02); q.bx,q.by=x+wd_/2,y; q.t0=t0+i*.05; q.brk=brk; q.sd=r.rand(4); x+=wd_; S.lt.append(q); S.add(q)
        return x
    wt=tw('niyad',f,z,-.02); wj=tw('jab',f,z,-.02); lay('niyad',-wt/2-20,y-170,tn-.10,None); lay('jab',-wj/2-20,y+190,tj-.10,tj+.18); old=S.tick
    def tick2(t):
        old(t)
        for q in S.lt:
            k=ENTER(clamp((t-q.t0)/.40)); q.on=k>0; q.al=1.; q.sc=1.; q.z=(1-k)*0; q.x,q.y=q.bx,q.by+(1-k)*-0; q.al=k; q.rot=0
            if q.brk: b=bez(.2,.7,.3,1)(clamp((t-q.brk)/.75)); q.rot=(q.sd[0]-.5)*150*b; q.x+=(q.sd[1]-.5)*320*b; q.y+=(60+170*q.sd[2])*b
    S.tick=tick2; toff=tj+.12
    def dim(t): k=clamp((t-toff)/.55); fl=1. if t<toff else max(0.,(1-smooth(k)))*(.55+.45*math.sin(t*70)); return mix(1.,.62,smooth((t-38.9)/1.3))*(1 if t<46.2 else mix(1.,1.35,smooth((t-46.2)/1.)))*fl
    S.dimf=dim
    def lights_(t):
        c=S.cam(t-.18); k=dim(t); gl=smooth((t-39.2)/1.4); o=[dict(at=(c.x+620,c.y-900,1250),col=LAMP*k,size=.07,reach=2300.,gobo=1),dict(far=1,at=(-.8,-.55,.55),col=COOL*(1+2.4*smooth((t-toff)/.7)),size=.25)]
        near=sorted(S.others,key=lambda q:(q.x-c.x)**2+(q.y-c.y)**2)[:5]; o+=[dict(at=(q.x,q.y,420),col=lig('#CFE4DA',.30)*smooth((t-q.t0)/.45),size=.5,reach=620.,spec=.3) for q in near if t>q.t0]; o.append(dict(at=(0,-100,520),col=lig('#E8B48A',.30*gl),size=.5,reach=800.,spec=.3)); return o
    S.env_=lambda t:(ENV[0]*(.45+.55*dim(t)/1.1),ENV[1]*(.4+.6*dim(t)/1.1),[ENV[2][0],dict(ENV[2][1],col=ENV[2][1]['col']*(.10+.90*min(1.,dim(t)/.8))),dict(ENV[2][2],col=ENV[2][2]['col']*(.15+.85*min(1.,dim(t)/.8)))]); S.lights_=lights_; S.cam=Path_(FULL,(38.95,3.4,Cam(30,130,.335,8,5)),(42.4,3.9,Cam(-10,160,.30,8,-3)),(46.15,1.45,Cam(-20,-3400,.66,9,-1)),(50.95,1.35,Cam(-20,-1780,.80,17,2)),(52.62,1.35,FULL)); S.zoom=lambda t:0.; return S
PL={}
def reframe(f,k,z=1.34,face=(565,890),to=(540,590)):
    """he comes a little closer inside the screen of the phone"""
    if k<=0: return f
    q=mix(1,z,k); X,Y=mix(face[0],to[0],k),mix(face[1],to[1],k); tx=clamp(X-face[0]*q,W-W*q,0); ty=clamp(Y-face[1]*q,H-H*q,0); return cv2.warpAffine(f,np.float32([[q,0,tx],[0,q,ty]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def get(n):
    if n not in PL: PL[n]=globals()['place%d'%n]()
    return PL[n]
def shot(n,t,fr,rs=1.,dof=1.3,k=1.):
    S=get(n); S.rs=rs; S.phone.show(reframe(fr,S.zoom(t))) if fr is not None else None
    if n==1: S.c40.on=t<S.t0; S.grip(t)
    if hasattr(S,'tick'): S.tick(t)
    S.lamps=lampfor(S,t,k) if not hasattr(S,'lights_') else S.lights_(t); S.env=ENV if not hasattr(S,'env_') else S.env_(t); c=S.cam(t); o,d,D_=S.shoot(c,t); return S,c,develop(o,d,D_,dof=dof)
FT={}
MEND=((663,675),)       # a broken moment of the footage: one good picture turns into the next good one
def foot(t):
    n=int(round(t*30))
    for a,b in MEND:
        if a<=n<b:
            from vpf.film import drift,bend
            if ('m',a) not in FT: A,B=foot((a-1)/30.),foot(b/30.); FT[('m',a)]=(A,B)+drift(A,B)
            A,B,f0,f1=FT[('m',a)]; k=smooth((n-a+1)/(b-a+1)); return mix8(bend(A,f0,k),bend(B,f1,1-k),smooth((k-.2)/.6))
    if len(FT)>400: [FT.pop(q) for q in [q for q in FT if isinstance(q,int)][:200]]
    if n not in FT: c=FT.setdefault('c',cv2.VideoCapture('films/bc.mp4')); p_=FT.get('p',-9); p_==n or c.set(1,n); ok,f=c.read(); FT['p']=n+1; f=cv2.resize(f,(1080,1936),interpolation=cv2.INTER_LANCZOS4)[8:1928]; FT[n]=f
    return FT[n]
# ================= subtitles: cream, the word that matters in gold
def cap_lines(spec):
    """tokens in the order he speaks. 'x*3' covers three spoken words, [x] stands out, _x is already in the picture, ~ joins"""
    i=0; out=[]
    for ln in spec:
        L=[]; hid0=WD[i]['a']
        for k in ln.split():
            n=1
            if '*' in k: k,n=k.split('*'); n=int(n)
            hid=k.startswith('_'); k=k.strip('_'); key=k.startswith('['); k=k.strip('[]').replace('~',' '); hid or L.append((k,WD[i]['a'],WD[i+n-1]['b'],key)); i+=n
        out.append(L if L else WD[i-1 if n==1 else i-n]['a'] if len(ln.split())==1 else hid0)
    assert i==len(WD),(i,len(WD)); return out
CAPS=cap_lines(['Sanadka waxaa','ka harsan','in ka yar _40','_maalmood','Haddaba haddii','aad dareemeyso','_in _dib _u _dhac uu ku galay,','isla markaasna','aad dareemeyso','_q _h _i _y _w','oo aad horey','u [degsatay]','in aysan _weli','kuu [xaqiiqoobin]','isla markaasna','aad ku jirto _shalay','waxaa roon marka','muuqaalkaan','in adiga markiin','ku wada [hadalno]','Haddaba isku soo','noqo [wanaagsan]','Marka ugu horreysa','waxaan rabaa in aad','ku [xasuusiyo]','waxa la yiraahdo','_dib _u _dhaca','sidiisa ma ahan','[dhammaad]','_e _nolosha','_waxay _leedahay','_heerar _kala','Sababta aan [erayga]','ugu bilaabayna','waxaa u weeye','xilliyadaha markii','la soo gaaro','[sanad] [walba]','[dhammaadkiisa]','waxaa laga yaabaa','in ay kasoo hor baxaan','[muuqaallo] [fara~badan] _oo','looga [hadlaayo]','_s _w _s _d','waxyaabihii badan','oo aad [qorsheysatay]','_bilowgii _sanadkii','in aysan','ku [hagaagin]','isla markaasna','_niyad _jab','iyo ma taqaanaa','[walwal]','arrinkaas uu markiin','uu kuu [keenay]'])
F1,F2='hanken-grotesk-700','playfair-display-500i'
def capt(cv,t,y,size=57,cream='#FFF9EC',gold='#F4CD72',al=1.,cloud=True,cx=W/2,maxw=900):
    for i,L in enumerate(CAPS):
        if isinstance(L,float): continue
        a=L[0][1]-.06; nx=(CAPS[i+1] if isinstance(CAPS[i+1],float) else CAPS[i+1][0][1])-.06 if i+1<len(CAPS) else 1e9; e=min(nx,L[-1][2]+.70)
        if not a<=t<e: continue
        ink=CAPS[i][0][0]=='waxay'; it=[(k_,F2 if ky else F1,size*(1.20 if ky else 1.),(('#7A4A08' if ink else gold) if ky else '#10211C' if ink else cream),t0,t1) for k_,t0,t1,ky in L]; ws=[tw(k_,f,z,-.005) for k_,f,z,*_ in it]; sp=size*.27; tot=sum(ws)+sp*(len(ws)-1); z=min(1.,maxw/tot); out=1-P(t,e-.14,.14,LIN); cv.save(); cv.translate(cx-tot*z/2,y); cv.scale(z,z); X=0
        if cloud and not ink: cv.drawRRect(rr(-size*.5,-size*1.0,tot+size,size*1.46,size*.7),fill('#04100C',.46*P(t,a,.3,LIN)*out*al,MaskFilter=bmask(size*.42)))
        for (k_,f,zz,c,t0,t1),wd in zip(it,ws):
            q=P(t,t0-.05,.34,ENTER); A=q*out*al
            if A>.003: p=tpath(k_,f,zz,X,(1-q)*size*.28,'l',-.005); ink or (cv.drawPath(p,fill('#04100C',.62*A,MaskFilter=bmask(size*.16))),cv.drawPath(p,fill('#04100C',.40*A,MaskFilter=bmask(size*.05)))); cv.drawPath(p,fill(c,A))
            X+=wd+sp
        cv.restore()
# ================= air: dust in the light of the lamp, steam of the coffee
def dust(S,cam,t,rs=1.):
    L=np.zeros((H//4,W//4),np.float32); g=620.; i0,j0=int(math.floor(cam.x/g)),int(math.floor(cam.y/g)); n=int(math.ceil(960/cam.zoom/g))+1; P_=[]
    for i in range(i0-n,i0+n+1):
        for j in range(j0-n,j0+n+1):
            r=np.random.RandomState((i*7919+j*104729)&0x7fffffff); q=r.rand(3,5)
            for a in q: P_.append(((i+a[0])*g+40*math.sin(t*.30+a[3]*9),(j+a[1])*g-14*t+30*math.cos(t*.23+a[4]*9),60+a[2]*900,a[3]))
    P_=np.array(P_); q,z=S.project(cam,P_[:,:3]); D=cam.geo(W,H)[7]
    for (x,y),z_,m,h_ in zip(q/4,z,P_[:,3],P_[:,2]):
        if z_<200 or not(-10<x<W/4+10 and -10<y<H/4+10): continue
        R=(1.6+abs(z_-D)/D*26*(.6+m))*D/z_/4*1.6; R=min(R,14.); al=(.20+.5*m)*min(1.,5./(R*R+1.5)); x0,x1,y0,y1=int(max(0,x-R-2)),int(min(W//4,x+R+3)),int(max(0,y-R-2)),int(min(H//4,y+R+3))
        if x1<=x0 or y1<=y0: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; d=np.hypot(xx-x,yy-y); L[y0:y1,x0:x1]+=al*np.clip((R-d)/1.6+.5,0,1)*(.75+.35*np.clip(d/R,0,1))
    return cv2.resize(L,(W,H),interpolation=cv2.INTER_LINEAR)
def steam(S,cam,t):
    if not hasattr(S,'cup'): return None
    c=S.cup; p,_=S.project(cam,[(c.x,c.y,160),(c.x+190,c.y,160)]); R=abs(p[1,0]-p[0,0]); x,y=p[0]
    if not(-R*1.4<x<W+R*1.4 and -R*2<y<H+R*2): return None
    s_=4; h_,w_=H//s_,W//s_; yy,xx=np.mgrid[0:h_,0:w_].astype(np.float32); u,v=(xx*s_-x)/R,(yy*s_-y)/R; n=noise(31,t*1.1,3); n2=noise(47,t*1.5,5); n,n2=[cv2.resize(a,(w_,h_)) for a in (n,n2)]; k=np.exp(-((u-.12*np.sin(v*3+t))/.95)**2-((v+.45)/1.25)**2); return cv2.resize(np.clip((n*.6+n2*.4-.46)*3.4,0,1)*k,(W,H),interpolation=cv2.INTER_LINEAR)
SHOTS=((1,1.80,17.33),(2,20.25,34.02),(3,38.95,53.97))
def full(t):
    f=foot(t); m=_ft(); return cv2.convertScaleAbs(f.astype(np.float32)*(1-m)+np.array((10,13,8),np.float32)*m)
_FT=[None]
def _ft():
    if _FT[0] is None: y=np.arange(H,dtype=np.float32)[:,None,None]/H; _FT[0]=np.clip((y-.62)/.22,0,1)**1.3*.44
    return _FT[0]
GRN=[]
def grain(a,n,amt=2.4):
    if not GRN: r=np.random.RandomState(5); GRN.extend(np.clip(cv2.GaussianBlur(r.randn(H,W).astype(np.float32),(0,0),.75)*1.6*32+128,0,255).astype(np.uint8) for _ in range(6))
    return np.clip(a.astype(np.int16)+((GRN[(n//2)%6].astype(np.int16)-128)*amt/32.)[...,None],0,255).astype(np.uint8)
RS=.85; N=1706; SRC="bc.mp4"
def ycap(n,t): return {1:1640 if t<7.6 else 1788,2:1590 if t<24.9 else 1716,3:1668 if t<46.6 else 1760 if t<50.9 else 1690}[n]
def frame(n):
    t=n/30.; q=next((s for s in SHOTS if s[1]<=t<s[2]),None)
    if q is None: a=np.ascontiguousarray(np.dstack([full(t),np.full((H,W),255,np.uint8)])); sf,cv=on(a); capt(cv,t,1560,62,cloud=False); sf.flushAndSubmit(); return a[...,:3]
    k,a_,b_=q; S,c,im=shot(k,t,foot(t),RS)
    if RS!=1: im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC); im=cv2.addWeighted(im,1.28,cv2.GaussianBlur(im,(0,0),1.1),-.28,0)
    x=im.astype(np.float32); lit=S.dimf(t) if hasattr(S,'dimf') else 1.; d=dust(S,c,t); x+=d[...,None]*np.array((120,170,205),np.float32)*.42*min(1.,lit); st=steam(S,c,t)
    if st is not None: x+=st[...,None]*np.array((190,205,215),np.float32)*.26*(1-x/300.)
    if k==3:      # a quieter lower edge while the screens are all lit
        g_=smooth((t-39.6)/1.)*(1-smooth((t-46.2)/.6)); x=x*(1-g_*.66*np.clip((np.arange(H,dtype=np.float32)/H-.76)/.12,0,1)[:,None,None]**1.2)
    v=S.project(S.cam(t+.5/30),[(c.x,c.y,0.)])[0][0]-S.project(S.cam(t-.5/30),[(c.x,c.y,0.)])[0][0]; sp=float(np.hypot(*v))
    if sp>12:      # the camera moves fast: what it sees is drawn out a little
        L_=int(min(61,sp*.5))|1; K_=np.zeros((L_,L_),np.float32); d_=v/sp*(L_-1)/2; cv2.line(K_,tuple(int(round(z)) for z in (L_//2-d_[0],L_//2-d_[1])),tuple(int(round(z)) for z in (L_//2+d_[0],L_//2+d_[1])),1.,1,cv2.LINE_AA); x=cv2.filter2D(x,-1,K_/K_.sum(),borderType=cv2.BORDER_REPLICATE)
    im=grain(cv2.convertScaleAbs(np.maximum(x,0)),n); e=min(smooth((t-a_)/.36),smooth((b_-t)/.36))
    if e<1:      # leaving and arriving: his real picture lies exactly on the screen of the phone
        P=S.phone; o=P.o; q,_=S.project(c,[(*P.at(o+u,o+v),31.) for u,v in ((0,0),(W,0),(W,H),(0,H))]); M=cv2.getPerspectiveTransform(np.float32([(0,0),(W,0),(W,H),(0,H)]),np.float32(q)); f=cv2.warpPerspective(full(t),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); m=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(m,np.int32(np.round(q*16)),255,cv2.LINE_AA,4); m=cv2.GaussianBlur(m,(0,0),2).astype(np.float32)/255*(1-e); m=m if e>0 else np.ones_like(m); im=cv2.convertScaleAbs(im.astype(np.float32)*(1-m[...,None])+f.astype(np.float32)*m[...,None])
    a=np.ascontiguousarray(np.dstack([im,np.full((H,W),255,np.uint8)])); sf,cv=on(a); y=mix(1560,ycap(k,t),e); capt(cv,t,y,mix(62,57,e)); sf.flushAndSubmit(); return a[...,:3]
if __name__=='__main__':
    import time; o=[]; wd=int(sys.argv[2])
    for t in map(float,sys.argv[3:]): t0=time.time(); a=frame(int(round(t*30))); print('%.2f: %.1f s'%(t,time.time()-t0),end='  ',flush=True); a=cv2.resize(a,(wd,int(wd*H/W)),interpolation=cv2.INTER_AREA); cv2.putText(a,'%.2f'%t,(8,22),0,.6,(255,255,255),1); o.append(a)
    cv2.imwrite(sys.argv[1],np.hstack(o),[1,90]); print()
