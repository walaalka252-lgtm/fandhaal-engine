"""Titanic: a chart table at night. He is the picture in the frame; the story is told by the papers of 1912, and by the sea seen from above."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from studio.sea import *
F=Film(os.path.join(os.path.dirname(os.path.abspath(__file__)),'titanic.json'),font=('hanken-grotesk-700','playfair-display-500i')); w=F.w; frame,N,W,H,SRC=F.frame,F.N,F.W,F.H,F.SRC
T0=planks('#553723','#1E110B'); INK='#1B2440'
def table(him=None,x=0,**k):
    """the chart table: amber lamp from the right, blue night from the window on the left, like in his room"""
    S=Place(F,T0,him or picture(),off=(600,-820,1150),reach=1650.,light=1.30,cool=0.,**k); S.extra=lambda t:[dict(far=1,at=(-.80,-.42,.55),col=lig('#5E8FE0',.62),size=.22)]; return S
def place1():
    S=table()
    L,(x,y),rh=register(x=-1560,y=-760,rot=3.); L.z=2; S.add(L); t1=w('Masabumi',4.3); A=writing(L,'Masabumi Hosono',x,y,92,t1-.08,1.05,8.5,INK); st=stamping(S,L,'RAKAAB',1205,y-18,400,140,w('rakaabkii',6.8),deg=-7,col='#A32A1C'); Page(L,A,st); pen=fountain_pen('#1C2E55'); S.fly.append(Fly(pen,penman(pen,L,[A])))
    S.add(nameplate('TITANIC',1560,410,x=-1620,y=480,rot=-3.)); C=compass(470,x=-2560,y=300); S.add(C,C.needle); M=magnifier(430,x=-700,y=930,rot=-34); S.add(M)
    fo=folder(1240,1480,x=-1700,y=1760,rot=4.); S.add(fo); sh=sheet(1080,1330,'#EFE5CF',q=1.3,seed=63,age=.6,wave=2.4,x=-1690,y=1790,rot=2.6,z=6.); S.add(sh); th=w('shaqaale',11.4); tj=w('Japan',12.9)
    def f(cv): text(cv,'HOSONO','playfair-display-700',94,560,330,fill(INK,.94),'l',.04); cv.drawLine(560,362,1000,362,stroke(INK,2,.7)); [cv.drawLine(80,y_,1000,y_,stroke('#7B86A0',1.5,.45)) for y_ in range(760,1280,86)]
    sh.draw(f,sh.A); B=[writing(sh,'shaqaale',560,500,116,th-.06,.62,10.,INK),writing(sh,'dawladda Jabaan',90,900,128,w('dawladda',12.4)-.10,.95,12.,INK)]; se=Print(sh,(700,1000,300,300),seal_art('JABAAN',300),tj+.10,.05,'#A32A1C',.9,seed=9); Page(sh,*B,se); po=portrait(x=0,y=0,rot=-3.); po.x,po.y=sh.at(290,350); po.z=8; S.add(po); cl=clipwire(0,0,-4); cl.x,cl.y=sh.at(270,70); cl.z=12; S.add(cl); hd=handle(300,1.6); S.add(hd)
    def grip(t): a_=smooth((t-tj-.10+.62)/.60); b_=smooth((t-tj-.26)/.62); e=(1-a_)+b_; hd.on=0<a_ and b_<1; X,Y=sh.at(850,1150); hd.x,hd.y=X+e*1500,Y+e*420; hd.z=8+e*260; hd.sc=1+.35*e
    S.ticks.append(grip); return S
# ---------------- the way home: a chart, a thread, a small ship of brass
ROUTE=[(-1.4,50.7),(-8,49.6),(-25,48.5),(-48,43.5),(-73.6,40.5)]; HOME=[(-74.5,40.8),(-88,43.2),(-105,44.5),(-124,42.5),(-150,45.5),(-180,44.),(-205,39.5),(-220.0,35.8)]
def token(L=150,col=GOLD):
    """a ship seen from above, a finger long"""
    t=Thing(L+10,54,3.); u=np.linspace(0,1,40); wd=20*np.sin(np.pi*np.clip(u*1.02,0,1))**.42*np.where(u>.62,np.sqrt(np.clip((1-u)/.38,0,1)),1); p=poly(np.vstack([np.c_[5+u*L,27-wd],np.c_[5+u*L,27+wd][::-1]]),True); t.solid(p,16,5,'bevel',col=col,rough=.2,metal=1.); t.solid(rrpath(30,19,L*.50,16,5),24,3,'bevel',col=col,rough=.2,metal=1.); [t.bit(cpath(46+i*19,27,5.4),38,2.4,'bevel',col='#8A5A1E',rough=.3,metal=1.) for i in range(4)]; return t
def sail(place,tk,th,t0=None,ahead=0.):
    def f(t): x,y,a=th.tip(t); tk.x,tk.y,tk.rot=x,y,a; tk.on=t>(t0 or th.t0-1.2)
    place.add(tk); place.ticks.append(f)
def place2():
    S=place1(); C=Chart(2900,1900,x=2380,y=-250,rot=-2.5); m=C.t; m.z=2; S.add(m); f_=lambda a:[m.at(*C.xy(*q)) for q in a]
    def g(cv):
        x,y=C.xy(-126,-19); rose(cv,x,y,205)
        for tx_,lo,la,z in (('Badweynta|Atlaantigga',-44,28,66),('Badweynta|Baasifigga',-168,7,74)):
            for i,q in enumerate(tx_.split('|')): x,y=C.xy(lo,la); text(cv,q,'playfair-display-500i',z,x,y+i*z*1.05,fill('#4A3A28',.80),'c',.05)
    m.draw(g,m.A); t1=w('Titanic',17.1); A=Thread(f_(ROUTE),t1-.35,1.15,r=6.5); B=Thread(f_(HOME),w('laabto',18.8)-.55,1.25,r=6.5); S.add(A.t,B.t); tk=token(170)
    def tip(t): x,y,a=(A if t<B.t0 else B).tip(t); tk.x,tk.y,tk.rot=x,y,a+(180 if 0 else 0); tk.z=10
    S.add(tk); S.ticks.append(tip); a,b=f_([(-1.4,50.7)])[0],f_([(-220.0,35.8)])[0]; pin(S,*a,t1-.45); pin(S,*b,w('dhulkiisa',19.)-.02,'#E0A32C',30); L=C.xy(-219,30.); Page(m,writing(m,'dhulkiisa',L[0]+50,L[1]+90,156,w('dhulkiisa',19.)-.06,.55,12.,INK)); K=compass(430,x=1130,y=980); S.add(K,K.needle)
    ce=f_([(-52,44)])[0]; cj=f_([(-196,38)])[0]; S.go((3.05,1.45,Cam(-1540,-600,.80,12,3)),(7.35,1.55,Cam(-1600,430,.74,20,-4)),(9.55,1.45,Cam(-1680,1780,.86,10,3)),(13.28,1.45,Cam(-20,-60,.80,6,-1.2)),(15.40,1.60,Cam(ce[0],ce[1]+40,.92,18,5)),(17.95,1.35,Cam(cj[0],cj[1]+60,.86,14,2)),(19.50,1.35,None)); return S
F.shoot(place2,3.07,20.80,lambda t:-62*smooth((t-3.4)/.5)*(1-smooth((t-7.5)/.6))+mix(1700,1610,smooth((t-13.9)/.8)*(1-smooth((t-15.6)/.8))))
# ---------------- Southampton, and the plan of the greatest ship
def ship_plan(w=2300,h=2050,**k):
    """white lines on blue paper: side and top of a liner with four funnels -> sheet, strokes in the order they are drawn, x of the bulkheads, hull"""
    t=sheet(w,h,'#1D4A86',q=1.15,seed=81,age=.55,wave=3.,**k); n=tex.fb(t.ph,t.pw,sc=7,oc=5,seed=8); t.C=np.clip(t.C.astype(np.float32)*(.80+.42*n)[...,None],0,255).astype(np.uint8)
    def f(cv):
        [cv.drawLine(x,60,x,h-60,stroke('#9CC4EC',1.,.16)) for x in range(60,w,64)]; [cv.drawLine(60,y,w-60,y,stroke('#9CC4EC',1.,.16)) for y in range(60,h,64)]; cv.drawRect(skia.Rect.MakeLTRB(54,54,w-54,h-54),stroke('#D8E9FA',3.2,.85)); cv.drawRect(skia.Rect.MakeLTRB(66,66,w-66,h-66),stroke('#D8E9FA',1.2,.7)); cv.drawRect(skia.Rect.MakeLTRB(w-690,h-290,w-66,h-66),stroke('#D8E9FA',2.2,.85)); cv.drawLine(w-690,h-180,w-66,h-180,stroke('#D8E9FA',1.4,.8)); text(cv,'TITANIC','playfair-display-700',74,w-378,h-206,fill('#EAF4FF',.95),'c',.14); text(cv,'1912','hanken-grotesk-700',42,w-378,h-108,fill('#EAF4FF',.9),'c',.30)
    t.draw(f,t.A); X0,X1=190.,w-190.; L=X1-X0; X=lambda u:X0+L*u; y0=860.; S_=[]; ln=lambda *p:np.array(smoothway(p,max(8,int(np.hypot(*np.diff(np.array(p,float),axis=0).T).sum()/9)))); sg=lambda a,b:np.array([np.linspace(a[0],b[0],max(6,int(math.hypot(b[0]-a[0],b[1]-a[1])/9))),np.linspace(a[1],b[1],max(6,int(math.hypot(b[0]-a[0],b[1]-a[1])/9)))]).T
    keel=y0+150; dk=y0; bow=(X(1.),dk-34); hull=np.vstack([ln((X(.0),dk-20),(X(.012),dk+40),(X(.045),dk+82),(X(.06),keel-6)),sg((X(.06),keel),(X(.955),keel)),ln((X(.955),keel),(X(.978),keel-40),(X(.988),dk+20),bow)]); sheer=ln(bow,(X(.86),dk-8),(X(.5),dk),(X(.12),dk-4),(X(0.),dk-20)); S_+=[('hull',[hull]),('hull',[sheer]),('water',[sg((X(-.03),dk+66),(X(1.03),dk+66))])]
    dq=[sg((X(.13),dk-34),(X(.80),dk-34)),sg((X(.13),dk-34),(X(.13),dk)),sg((X(.80),dk-34),(X(.80),dk)),sg((X(.24),dk-66),(X(.745),dk-66)),sg((X(.24),dk-66),(X(.24),dk-34)),sg((X(.745),dk-66),(X(.745),dk-34)),sg((X(.30),dk-90),(X(.73),dk-90)),sg((X(.30),dk-90),(X(.30),dk-66)),sg((X(.73),dk-90),(X(.73),dk-66))]; S_.append(('deck',dq))
    fu=[]
    for i in range(4): a=.355+i*.107; fu+=[sg((X(a),dk-90),(X(a-.012),dk-262)),sg((X(a-.012),dk-262),(X(a+.022),dk-262)),sg((X(a+.022),dk-262),(X(a+.034),dk-90)),sg((X(a-.0105),dk-226),(X(a+.0245),dk-226))]
    S_.append(('funnel',fu)); S_.append(('mast',[sg((X(.86),dk-8),(X(.838),dk-372)),sg((X(.165),dk-6),(X(.143),dk-352)),sg((X(.838),dk-372),(X(.143),dk-352)),sg((X(.838),dk-372),bow),sg((X(.143),dk-352),(X(0.),dk-20))])); bh=[.115,.185,.25,.325,.40,.47,.54,.61,.68,.745,.80,.85,.895,.94]; S_.append(('bulk',[sg((X(b),dk),(X(b),keel)) for b in bh])); po=[]
    for r_ in range(2): po+=[np.c_[X(.16+i*.0245)+5*np.cos(np.linspace(0,6.6,9)),dk+18+r_*24+5*np.sin(np.linspace(0,6.6,9))] for i in range(26)]
    S_.append(('port',po)); yp=y0+620; u=np.linspace(0,1,120); hw=112*np.clip(np.sin(np.pi*np.clip(u,0,1))**.36,0,1)*np.where(u>.70,np.sqrt(np.clip((1-u)/.30,0,1))**.9,1)*np.where(u<.10,.55+.45*np.sin(u/.10*np.pi/2),1); top=[np.c_[X(u),yp-hw],np.c_[X(u),yp+hw][::-1],sg((X(-.03),yp),(X(1.03),yp))]; top+=[np.c_[X(.369+i*.107)+21*np.cos(np.linspace(0,6.4,26)),yp+27*np.sin(np.linspace(0,6.4,26))] for i in range(4)]; top+=[np.array([(X(a),yp-b),(X(c),yp-b),(X(c),yp+b),(X(a),yp+b),(X(a),yp-b)],float) for a,c,b in ((.13,.80,84),(.24,.745,62),(.86,.90,30),(.05,.09,40))]; top=[q if len(q)>12 else np.vstack([sg(q[i],q[i+1]) for i in range(len(q)-1)]) for q in top]
    for i in range(8):
        for s_ in (-1,1): top.append(np.c_[X(.265+i*.062)+30*np.cos(np.linspace(0,6.4,18)),yp+s_*74+8*np.sin(np.linspace(0,6.4,18))])
    S_.append(('top',top)); return t,S_,[X(b) for b in bh],(hull,sheer,X,dk,keel,yp)
GEO={}
def plan(S,x,y,rot=-1.2,tb=None):
    """the plan of the ship on the table; tb = when it is drawn (None: it is already there)"""
    B,D,bh,geo=ship_plan(x=x,y=y,rot=rot); B.z=2; S.add(B); wh='#EAF4FF'; J=[]; T_=dict(hull=(0.,1.15),water=(.7,.5),deck=(.45,.8),funnel=(.7,.9),mast=(1.1,.7),bulk=(.9,.8),port=(1.1,.9),top=(1.3,1.2)); W_={'hull':8.,'top':5.5,'port':3.6}
    for n_,q in D: a,d=T_[n_]; J.append(Ink(B,q,(tb+a) if tb else -9.,d,w=W_.get(n_,5.),col=wh,nib=.8,wet=0,gap=.02))
    for u,v in ((60,70),(2240,60),(70,1990),(2235,1985)): q=turned(150,[(0,46),(30,46),(44,40),(66,34),(72,20)],1.8,GOLD,.2,1.); q.x,q.y=B.at(u,v); S.add(q)
    return B,J,bh,geo,wh
def place3():
    S=table(); C=Chart(2300,2300,lon0=-7.,span=34.,lat=(42.,60.),x=-2060,y=-900,rot=3.,seed=77,folds=(2,3)); m=C.t; m.z=2; S.add(m); X=C.xy(-1.4,50.85); ts=w('Southampton',24.5); tg=w('shiraacday',23.6)
    def g(cv): x,y=C.xy(-15.5,46.2); rose(cv,x,y,230); x,y=C.xy(-15.5,54.2); text(cv,'Badweynta','playfair-display-500i',88,x,y,fill('#4A3A28',.8),'c',.05); text(cv,'Atlaantigga','playfair-display-500i',88,x,y+96,fill('#4A3A28',.8),'c',.05); x,y=C.xy(-1.6,53.1); text(cv,'INGIRIISKA','hanken-grotesk-700',50,x,y,fill('#4A3A28',.72),'c',.22)
    m.draw(g,m.A); px,py=m.at(*X); th=Thread([m.at(*C.xy(*q)) for q in ((-1.35,50.72),(-1.9,50.35),(-4.6,49.7),(-7.5,49.6),(-11.5,50.1),(-17.5,51.0))],tg-.1,3.9,r=7.5,e=lambda k:k*.35+.65*k*k*(3-2*k)); S.add(th.t); tk=token(250); tk.z=10; sail(S,tk,th,-1); pin(S,px,py,ts-.12,'#A62A1C',34)
    la=sheet(980,250,'#F4EBD6',q=1.6,seed=91,age=.7,wave=3.,thick=2.4,x=px-250,y=py+400,rot=-4.,z=7.); S.add(la); lk=[None]
    A=writing(la,'Southampton',58,170,176,ts-.10,.80,13.,INK); Page(la,A); pen=fountain_pen('#1C2E55'); S.fly.append(Fly(pen,penman(pen,la,[A])))
    B,J,bh,geo,wh=plan(S,-2200,1700,tb=25.55); hull,sheer,X_,dk,keel,yp=geo; J+=[writing(B,'ugu weynaa',300,262,184,w('ugu',27.4)-.08,.60,13.,wh),writing(B,'uguna casrisanaa',800,420,146,w('uguna',28.)-.06,.85,11.,wh)]; Page(B,*J)
    M=magnifier(470,x=-560,y=1500,rot=28); S.add(M); a0,b0=B.at(X_(.52),760); a1,b1=B.at(X_(.50),yp); GEO['ship']=(a1,b1,B.rot,X_(1.)-X_(0.))
    S.go((22.40,1.55,Cam(px-230,py+150,.80,17,5)),(25.55,1.40,Cam(a0-300,b0+20,.72,13,-3)),(26.75,1.45,Cam(a0,b0-40,.545,9,-1)),(28.22,1.55,Cam(a1,b1,.60,0,B.rot+90))); return S
F.shoot(place3,22.42,30.75,lambda t:1700,into=1.35,soak=(540,960))
# ---------------- the sea
def night(S,moon=1.1,sky=.30,at=(-.62,-.42,.62)):
    """moonlight on water; the lamps of ships and boats come from S.near(t)"""
    S.near=lambda t:[]; S.hmax=250.; S.follow=0.; S.dof=1.; S.air=0.
    def lit(t): S.lamps=[dict(far=1,at=at,col=lig('#9CC6F8',moon),size=.09)]+list(S.near(t)); S.env=(lig('#24507E',sky),lig('#0A1A30',.05),[dict(d=(-.42,-.50,.80),w=.30,h=.30,soft=.55,col=lig('#7FB2F0',.55)),dict(d=(.5,.35,.75),w=.5,h=.4,soft=.6,col=lig('#1C3E70',.35))])
    S.lit=lit; return S
def lamps_of(sh,k=.8): return [dict(at=(*turn(sh,x,y),150),col=lig('#FFB45E',k),size=.6,reach=95.) for x,y in sh.lights]
FR=Frost(W,H)
def place4():
    calm=lambda t:mix(.95,.34,smooth((t-w('safarkuna',32.4)+.2)/1.5)); v=130.; S=night(Place(F,Water('#0A2A4A',amp=calm,seed=3,flow=lambda t:(0.,-v*t)),him=False)); x,y,ro,L=GEO.get('ship') or (0,0,0,1920.); sh=liner(L*.60/.77,q=1.6,x=0,y=0,rot=-90.); wk=Wake(sh,v,k=.95); wk.on=lambda t:mix(1.,.62,smooth((t-32.4)/1.5)); S.add(wk.t,sh); S.ticks.append(wk.tick); S.near=lambda t:lamps_of(sh,.8)
    c0=Cam(0,0,.77); S.way=Way(c0,(30.05,3.4,Cam(-60,-250,1.06,31,17)),(33.2,2.6,Cam(-20,-170,1.0,24,11))); tq=w('qabow',31.6); S.over=lambda x,c,t:FR(smoke(S,sh,c,t,x,(-60,420),k=.36),smooth((t-tq+.75)/1.2)*(1-.55*smooth((t-33.0)/1.4))); return S
F.shoot(place4,30.75,35.45,lambda t:1700,wet=(None,(600,-260)))
# ---------------- the fourteenth of April
def place5():
    v=185.; tc=w('dhacay',44.3)+.22; ty=-3150.; S=night(Place(F,Water('#071F3C',amp=.42,seed=3,crest=2.9,flow=lambda t:(0.,0.)),him=False),1.2); S.hmax=430.; a14=w('14-kii',40.7); g1,l1=ice_letters('14',1000,215,-130,a14-.12,.75); g2,l2=ice_letters('Abriil',385,215,610,w('Abriil',41.6)-.12,.65,font='playfair-display-500i')
    sh=liner(1500.,x=-430.,rot=-90.); wk=Wake(sh,v,k=1.); by=lambda t:ty-(t-tc)*v*(1. if t<tc else .82)
    def sail_(t): sh.y=by(t)+sh.L/2-150
    un,ic=berg(1800,1650,x=0,y=ty-150,rot=24.); a=math.radians(ic.rot); q=np.array([(ic.at(*p_)) for p_ in ic.pts]); near_=q[np.abs(q[:,1]-ty)<190]; dx=(sh.x+sh.B/2-4)-near_[:,0].min(); ic.x+=dx; un.x+=dx; cx,cy=sh.x+sh.B/2,ty; S.add(un,g1,g2,wk.t,sh,ic,l1,l2); r_=np.random.RandomState(8); fl=[]
    for i in range(44):
        R=12+48*r_.rand()**2.2; b=i<26; f=floe(R,i); f.p0=(cx+30*r_.rand(),cy+260*(r_.rand()-.5)) if b else (ic.x+(r_.rand()-.5)*3000,ty+(r_.rand()-.42)*3300); f.v=((60+330*r_.rand())*(-1 if r_.rand()<.30 else 1)*.7,(r_.rand()-.35)*430); f.s=r_.rand(2); f.b=b; f.z=16.; fl.append(f)
        if not b and abs(f.p0[0]-sh.x)<230: f.p0=(f.p0[0]+520,f.p0[1])
        S.add(f)
    def ice_(t):
        for f in fl:
            if f.b: k=t-tc-.10*f.s[0]; f.on=k>0; e=1-math.exp(-max(0,k)*1.25); f.x,f.y=f.p0[0]+f.v[0]*e,f.p0[1]+f.v[1]*e; f.z=16+26*max(0,1-((k-.32)/.32)**2)*f.s[1]*(k<.64); f.rot=f.s[0]*360+180*e*(f.s[1]-.5)
            else: f.x,f.y=f.p0[0]+6*math.sin(t*.5+f.s[0]*9),f.p0[1]+6*math.cos(t*.4+f.s[1]*9); f.rot=f.s[0]*360+4*math.sin(t*.3+f.s[1]*7)
        k=smooth((t-tc)/1.6); ic.rot=24+2.2*k; un.rot=ic.rot; un.al=.55+.45*smooth((t-w('weyn',45.2)+.35)/.7); un.sc=1+.10*smooth((t-w('weyn',45.2)+.35)/.9)
    S.ticks+=[sail_,wk.tick,ice_]; S.near=lambda t:lamps_of(sh,.8); rg=Rings([(cx-20,cy-60,tc,1.),(cx,cy+120,tc+.35,.8),(cx+10,cy-220,tc+.7,.7)],3.,260.); S.after=rg
    S.way=Way(Cam(200,130,.86,14,-4),(39.9,2.1,Cam(190,60,.90,12,-3)),(42.0,2.1,Cam(-60,-2850,.50,15,3)),(44.05,1.5,Cam(-210,-3060,.86,30,-7))); w0=S.way; S.way=lambda t:(lambda c,k:Cam(c.x+7*k*math.sin(t*41),c.y+6*k*math.sin(t*47+1),c.zoom,c.tilt,c.roll))(w0(t),0. if t<tc else math.exp(-(t-tc)*4.2)*min(1,(t-tc)*14)); return S
F.shoot(place5,39.72,46.30,lambda t:mix(1700,1775,smooth((t-45.35)/.55)),into=.95,soak=(500,860),wet=((540,1990),None))
# ---------------- water comes into the plan
def place6():
    S=table(); S.zoom=lambda t:1.; S.near_=(1.22,.235); B,J,bh,geo,wh=plan(S,-330,-2160); hull,sheer,X_,dk,keel,yp=geo; hp=skia.Path(); hp.addPoly([skia.Point(float(a),float(b)) for a,b in np.vstack([hull,sheer[1:]])],True); ed=bh[-6:]+[X_(1.02)]; rm=[]
    for a,b in zip(ed[:-1],ed[1:]): rm.append((skia.Op(hp,rrpath(a+3,dk-60,b-a-6,keel-dk+60,2),skia.PathOp.kIntersect_PathOp),keel,dk-6))
    t0=w('biyihii',48.2); te=w('galaan',50.6); n=len(rm); fl=Flood(B,rm[::-1],[t0-.05+(te-t0-.15)*i/(n-1) for i in range(n)],.85); bx,by=X_(.95),keel+20; tb=t0+.6; al=np.zeros((460,1000),np.uint8); cv2.ellipse(al,(620,170),(330,150),0,0,360,255,-1); al=cv2.GaussianBlur(al,(0,0),26); wet=Print(B,(bx-620,by-170,1000,460),al,tb,2.6,'#7F97A8',.85,grow=(bx,by),seed=4,rag=.1,sm=2); Page(B,*J,wet,fl)
    red=[np.array([(X_(u0)+(X_(u1)-X_(u0))*k,keel-46+3*math.sin(k*9)) for k in np.linspace(0,1,9)]) for u0,u1 in ((.955,.935),(.925,.90),(.888,.86),(.846,.82),(.806,.775),(.76,.735))]
    M=magnifier(520,x=0,y=0,rot=38.,z=30.); S.add(M); ta=w('dhaawacu',46.3)
    def look(t):
        k=smooth((t-ta+.55)/1.0); g=smooth((t-ta-.35)/1.1); o=smooth((t-w('muuqan',47.46)-.02)/.75); u=mix(.955,.80,g); x,y=B.at(X_(u),keel-60); a=math.radians(M.rot); cx,cy=(264-M.w/2),0.; M.x=x-(cx*math.cos(a)-cy*math.sin(a))+900*(1-k)+1100*o; M.y=y-(cx*math.sin(a)+cy*math.cos(a))+300*(1-k)+420*o; M.on=o<1
    S.ticks.append(look); S.over=lambda x,c,t:lens(S,M,x,c,(264,264),260*.88,1.6) if M.on else x
    S.way=Way(Cam(40,-1330,.60,8,1),(45.4,3.0,Cam(60,-1345,.625,7,.4)),(48.3,3.6,Cam(110,-1370,.665,6,-.6))); GEO['bow']=B.at(X_(.90),keel-40); S.low=lambda t:1.; return S
F.shoot(place6,46.30,52.55,lambda t:mix(1775,1700,smooth((t-51.45)/.85)),into=1.35,soak=lambda t:(700,470))
# ---------------- the boats
def rower(S,b,n=2,L_=300.,sp=1.5,ph=0.):
    O=[]
    for i in range(2*n): o=oar(L_); o.sg=1 if i%2 else -1; o.u=-.17+.30*(i//2); O.append(o); S.add(o)
    def f(t):
        a=16*math.sin(t*sp+ph); l=12+10*math.cos(t*sp+ph)
        for o in O: X,Y=turn(b,o.u*b.L,o.sg*b.B*.42); o.rot=b.rot+o.sg*(100+a); c=math.radians(o.rot); o.x,o.y=X+math.cos(c)*L_*.40,Y+math.sin(c)*L_*.40; o.z=44+l; o.on=b.on
    S.ticks.append(f)
def place7():
    S=night(Place(F,Water('#061A33',amp=.24,seed=5,crest=3.3,speed=.8),him=False),.80,.30); S.hmax=430.; sd=shipside(5200,900,x=-812,y=0); S.add(sd); X0=-812+sd.edge; rp=np.random.RandomState(14)
    for i in range(46): kd=('man','man','woman','man','shawl','man','sailor')[rp.randint(7)]; yy=-1500+i*66.+rp.randn()*20; person(sd,450+sd.edge-rp.choice([34,74,118])-8*rp.rand(),2600+yy,1.2,kd,rp.randn()*22,i+300,243.,False)
    sd.mip=None; td=w('dejiyay',54.1); BX=X0+66+94; bs=[]
    for i,(y,t0,t1,sd_) in enumerate(((330.,52.2,td+.05,3),(-560.,52.7,td+.75,7),(1680.,51.7,53.3,12))):
        b=lifeboat(sd_,x=BX,y=y,rot=-90.); b.t=(t0,t1); bs.append(b); S.add(b)
        for sg in (-1,1): d=davit(x=X0+66,y=y+sg*225,z=236.); S.add(d)
    W_=['sailor','woman','girl','shawl','woman','child','woman','shawl','girl','woman','child','shawl','woman','woman','sailor']; far=[lifeboat(21,x=560,y=-330,rot=-52.,crew=W_),lifeboat(25,x=395,y=520,rot=-24.),lifeboat(29,x=900,y=-1500,rot=-70.)]; S.add(*far); p0=[(b.x,b.y,b.rot) for b in far]; [rower(S,b,2,300.,1.5,i*1.3) for i,b in enumerate(far)]
    def f(t):
        for b in bs: k=smooth((t-b.t[0])/(b.t[1]-b.t[0])); b.z=mix(212.,3.,k); b.rot=-90+1.1*math.sin(t*1.7+b.y)*(.4+.6*(1-k))
        for b,(x,y,ro) in zip(far,p0): c=math.radians(ro); d=(t-54.)*26.; b.x,b.y=x+math.cos(c)*d,y+math.sin(c)*d; b.rot=ro+1.2*math.sin(t*.9+x)
    S.ticks.insert(0,f); f(54.); ct=[(k_*2*math.pi/1.5-(i*1.3)/1.5+.5,i) for i in range(3) for k_ in range(11,15)]; S.after=Rings([(b.x,b.y+sg*150,b.t[1]-.12,.55) for b in bs for sg in (-1,1)]+[(*turn(far[i],u*far[i].L+(t_-54)*26,sg*far[i].B*.42+sg*250),t_,.26) for t_,i in ct for u in (-.17,.13) for sg in (-1,1)],2.4,210.)
    def near(t):
        L=[dict(at=(X0+30,y,390),col=lig('#FFB862',.95),size=.6,reach=300.) for y in (-900,-100,700,1500)]
        for b in far+bs: L+=[dict(at=(*turn(b,*b.lamp),b.z+225),col=lig('#FFB45E',2.1),size=.10,reach=310.),dict(at=(*turn(b,30,0),b.z+300),col=lig('#FFC68A',.95),size=.6,reach=230.)]
        return L
    S.near=near
    def ropes(x,c,t):
        P_=[]
        for b in bs:
            for sg in (-1,1): P_+=[(X0+66+300-165,b.y+sg*225,292.),(b.x,b.y+sg*225,b.z+58)]
        q,_=S.project(c,P_); m=np.zeros(x.shape[:2],np.uint8); [cv2.line(m,tuple(int(v*8) for v in q[i]),tuple(int(v*8) for v in q[i+1]),255,2,cv2.LINE_AA,3) for i in range(0,len(q),2)]; a=m[...,None].astype(np.float32)/255; return x*(1-a)+np.array((120,165,196),np.float32)*a
    S.over=ropes; wh_=w('haweenka',56.4); wc=w('carruurta',57.2); fb_=far[0]; hx_,hy_=560+math.cos(math.radians(-52))*62,-330+math.sin(math.radians(-52))*62; S.way=Way(Cam(-40,-60,.66,7,0),(51.0,3.6,Cam(-10,-90,.70,6,-2)),(54.45,1.75,Cam(hx_,hy_,1.78,5,34)),(56.75,1.6,Cam(hx_+40,hy_-52,2.15,5,40))); return S
F.shoot(place7,52.55,F.dur+1,lambda t:1700)
F.say(['Sanadkii [1912-kii,]','nin [Jabaaniis] ah','oo la oran~jirey','_Masabumi _Hosono','ayaa ka mid noqday','[rakaabkii] saarnaa','markabkii [caanka] ahaa','_ee _Titanic','Hosono wuxuu ahaa','_shaqaale ka tirsan','_dawladda _Jabaan','Markii uu [shaqadiisii]','dhammaystay,',"wuxuu [go'aansaday]",'inuu [Titanic] ku safro,','si uu ugu laabto','_dhulkiisa','[10-kii] [Abriil] 1912-kii,','Titanic wuxuu ka [shiraacday]','magaalada _Southampton','ee [Ingiriiska,]','isagoo ahaa markabkii','_ugu _weynaa','_uguna _casrisanaa','[dunida] waqtigaas.','Jawigu wuxuu ahaa mid','aad u [qabow,]','safarkuna wuxuu u socday','si [degan.]','Rakaabkuna waxay','[rumaysnaayeen]','in Titanic uu yahay','markab aan [waligiis]','[degi] [karin.]','Habeenkii','_14-kii _Abriil','Titanic wuxuu si [lama] [filaan] ah','ugu dhacay','[buur] [baraf] oo weyn.','Inkastoo [dhaawacu]','markii hore uusan [muuqan,]','[biyihii] ayaa si tartiib ah','u bilaabay inay markabka','[soo] [galaan.]','Markii ay xaaladdu [isbedeshay,]','doomihii [badbaadada]','ayaa la dejiyay,','waxaana [mudnaanta] la siiyay','[haweenka] iyo [carruurta.]'])
if __name__=='__main__': F.main()
