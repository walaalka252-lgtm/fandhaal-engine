"""Miis Habeen: one desk at night. A warm lamp, dark leather or old planks, paper, ink, brass; everything that is said happens on the desk by hand."""
from studio.desk import *
from studio.skill import Skill
SK=Skill('miis-habeen','Miis Habeen','2.5D',('hanken-grotesk-700','playfair-display-500i'),'gold',accent='#F4CD72',run=4,rs=1.,
  look='a desk at night seen from above: dark green leather (or old planks with blue moonlight from a window), a warm lamp, cream paper, handwriting in ink, brass, gold letters',
  good='plans, time, deadlines, history, a person, a journey, advice that goes deep',colours='the leather (or the enamel plates on wood) takes your first colour, stamps and threads the second; lamp, paper, ink and brass stay',place=place)
pic=SK.pic; PENAWAY=((215,300,150),(900,380,330))
def table(F,at,r):
    """design "ground": "maqaar" (leather, a phone) or "alwaax" (planks, an old picture frame)"""
    g=F.design.get('ground') or ('maqaar','alwaax')[int(F.design.get('seed',0))%2==0 and int(F.design.get('seed',0))>0]; W,H=F.W,F.H; him=not F.faceless
    if g=='alwaax':
        S=Place(F,planks('#553723','#1E110B'),(picture(W,H,b=104) if F.tall else picture(W,H,b=90)) if him else False,off=(600,-820,1150),reach=1650.,light=1.30,cool=0.); S.extra=lambda t:[dict(far=1,at=(-.80,-.42,.55),col=lig('#5E8FE0',.62),size=.22)]; b=F.tint('#10264C',0); L=Look(paper='#EFE5CF',ink='#1B2440',a=F.tint('#A32A1C',1),b=b,good='#2F5B4A',bad='#A32A1C',pencol='#1C2E55',dark=True,decor=(compass_,magnifier_,watch_,glasses_,pen_))
    else:
        col=F.tint('#175040',0); S=Place(F,ground('leather',col,seed=1),phone(W,H) if him else False); S.dim=lambda t:.86; S.reach=2100.; L=Look(paper='#F1E9D8',ink='#10211C',a=F.tint('#A32A1C',1),b=cmix(col,'#000000',.25),good='#1F6B52',bad='#A32A1C',pencol=cmix(col,'#000000',.06),dark=True,leather=col,decor=(cup_,glasses_,watch_,pen_,magnifier_))
    L.wood=g=='alwaax'; L.S=S; return L
def compass_(D,x,y,ro,i): c=compass(430,x=x,y=y); D.S.add(c,c.needle)
def magnifier_(D,x,y,ro,i): D.add(magnifier(420,x=x,y=y,rot=ro*2))
def watch_(D,x,y,ro,i):
    w=watch(430,1.6,x=x,y=y,rot=ro); D.S.add(w)
    for L_,wd,a in ((104,7,300),(150,5.4,60)): h=watch_hand(L_,wd); h.x,h.y,h.rot,h.z=x,y,a+ro,22; D.S.add(h)
compass_.size,magnifier_.size,watch_.size=260,300,250
_tick=tick_
@pic('a number of days, weeks, years; a date; a deadline','calendar and pocket watch',number=('40',6),word=('maalmood',14),top=('waxaa haray',24),half=(700, 1050),wide=(1250, 640),group='waqti',snd=(('number','page',.05,-3.),))
def kalandar(D,p):
    n=str(p.o['number']); L=D.L; col=L.b if L.dark else cmix(L.b,'#000000',.15); m=re.fullmatch(r'\d{1,4}',n); X,Y=D.loc(*((0,-330) if D.tall else (-560,0))); ro=-3.5+7*D.r.rand()*.5; t0=p.T('number',.35); w_=p.o['word']
    q=dict(top=p.o['top'] or ' ',word_=w_ or ' ',col=col); a=calendar(n,x=X,y=Y,rot=ro,**q); a.z=49.6; b=calendar_base(a,cmix(col,'#000000',.1)); D.add(*b[:2],a)
    if m: up=calendar(str(int(n)+1),x=X,y=Y,rot=ro,seed=6,**q); up.z=51.4; D.add(up); up.up=lambda t:None; D.S.fly.append(Fly(up,lambda t:tear(up,(t-t0)/1.45))); D.tick(lambda t:setattr(up,'on',t<t0))
    D.add(b[2]); wx,wy=D.loc(*((90,1100) if D.tall else (700,120))); W0=watch(760,x=wx,y=wy,rot=11,col=L.metal); cr=crown(W0,L.metal); al=math.radians(11); R=W0.w/2+92; cr.x,cr.y=wx+R*math.sin(al),wy-R*math.cos(al); ch=chain([(cr.x+20,cr.y-60),(cr.x+200,cr.y-130),(cr.x+360,cr.y+40),(cr.x+300,cr.y+330),(cr.x+470,cr.y+620),(cr.x+390,cr.y+980)],col=L.metal); D.add(ch,cr,W0); hh,mh=watch_hand(186,9.5),watch_hand(272,7.2); t1=t0+.2
    def turn(t): k=bez(.45,0,.25,1)(clamp((t-t1)/2.2)); g=-22+(t-t1)*1.2+400*k; mh.rot=11+g; hh.rot=11-118+g/12.
    for h_,z in ((hh,23),(mh,27)): h_.x,h_.y,h_.z=wx,wy,z
    hh.up=turn; D.add(hh,mh)
    if D.tall: D.view(0,0,-330,1000,1330)
    else: D.view(0,60,40,2150,1240)
    D.decor(*(((-560,820),(760,-1100)) if D.tall else ((1450,-640),(-1500,640))))
@pic('time that runs, an hour, early or late, to hurry, a moment','a large pocket watch whose hands run',word=('',16),time=('10:10',5),half=(700, 860),wide=(1200, 760),group='waqti',snd=(('word','time-clock',-.2,-9.),))
def waqti(D,p):
    L=D.L; X,Y=D.loc(0,-170 if D.tall else 0); t1=p.t0+1.0; tw0=p.T('word',.4) if p.o['word'] else t1; m=re.match(r'(\d+)[:.](\d+)',p.o['time']); h_,mi=(int(m.group(1))%12,int(m.group(2))) if m else (10,10); W0=watch(1000,2.,x=X,y=Y,rot=8,col=L.metal); cr=crown(W0,L.metal); a=math.radians(8); R=W0.w/2+100; cr.x,cr.y=X+R*math.sin(a),Y-R*math.cos(a); ch=chain([(cr.x+20,cr.y-70),(cr.x+190,cr.y-190),(cr.x+430,cr.y-150),(cr.x+640,cr.y-40),(cr.x+900,cr.y-150),(cr.x+1300,cr.y-60)],col=L.metal); D.add(ch,cr,W0); hh,mh=watch_hand(245,12),watch_hand(358,9)
    for q,z in ((hh,24),(mh,28)): q.x,q.y,q.z=X,Y,z
    e=max(1.6,min(3.2,p.hi-t1)); 
    def turn(t): k=bez(.40,0,.25,1)(clamp((t-t1)/e)); M_=(h_*60+mi)-(1-k)*320+(t-t1-e)*.3*(t>t1+e); mh.rot=8-90+M_*6; hh.rot=8-90+M_*.5
    hh.up=turn; D.add(hh,mh)
    if p.o['word']: D.leaf(p.o['word'],230,*((X,Y+800) if D.tall else (X+1080,Y+60)),tw0,1020 if D.tall else 860)
    D.view(0,*((0,-120,1180,1500) if D.tall else (380 if p.o['word'] else 0,0,2300,1330)),tilt=14); D.decor(*(((-690,-960),) if D.tall else ((-1250,480),)))
@pic('stages of life, growth from small to great, a long way, time that passes and builds','a line on paper that becomes a way: seed, shoot, young tree, great tree',start=('bilow',14),middle=('dulqaad',14),top=('guul',14),least=5.5,half=(800, 1450),wide=(1000, 1450),group='waqti',snd=(('start','writing-pen-write',.05,-5.),('middle','foley-wood-touch',.15,-8.),('top','foley-wood-touch',.15,-6.)))
def koritaan(D,p):
    L=D.L; X0,Y0=D.loc(0,0); N=sheet(1560,2900,L.paper,x=X0,y=Y0,rot=1.6,q=1.3,seed=15,age=.5,wave=3.); D.add(N); col=L.ink; I=[]; t0=min(p.T('start',.05),p.t0+1.2); t2=max(t0+2.4,min(p.hi,p.T('top',.85)+.3)); t1=t0+.7; A=D.write(N,p.o['start'],170,2380,262,t0,900,wd=17.); I.append(A); wx=hwidth(p.o['start'],D.fit(p.o['start'],262,900),L.pen); way=[(170+wx+70,2396),(1420,2330),(1462,2210),(1330,2095),(900,2052),(470,2020),(215,1905),(250,1760),(560,1695),(980,1678),(1330,1604),(1402,1450),(1210,1335),(770,1296),(330,1236),(172,1096),(330,964),(700,924),(1100,908),(1440,892)]; way=np.array(smoothway(way,520)); LN=Ink(N,[way],t1,t2-t1,w=11.,col=col,nib=.6,wet=.4); I.append(LN); when=lambda x,y:t1+(t2-t1)*float(np.argmin(np.hypot(way[:,0]-x,way[:,1]-y)))/len(way); M=[]; gr=('#3E7F57','#7FB07A','#C9A24A')
    X,Y=640,2034; ts=when(X,Y); u=np.linspace(0,2*np.pi,40); M+=[Ink(N,[np.c_[X+26*np.cos(u+1),Y+44+17*np.sin(u+1)]],ts,.35,w=8,col=col,wet=.3),wash(N,(X-60,Y+4,120,90),[(X,Y+44)],20,ts+.2,.6,('#8A5A2B','#B98A4A','#6B3F1D'),.85,3)]
    X,Y=1010,1674; ts=when(X,Y); st=np.array(smoothway([(X,Y),(X-10,Y-70),(X+6,Y-140)],24)); lf=lambda s_:np.array(smoothway([(X+4,Y-136),(X+s_*50,Y-186),(X+s_*112,Y-176),(X+s_*92,Y-136),(X+s_*44,Y-122),(X+6,Y-134)],40)); M+=[Ink(N,[st,lf(1),lf(-1)],ts,.65,w=8,col=col,wet=.3),wash(N,(X-150,Y-220,300,130),[(X+40,Y-152),(X+76,Y-158),(X-40,Y-152),(X-76,Y-158)],24,ts+.35,.8,gr,.9,5,grow=(X,Y-130))]
    for (X,Y,h_,sd_,dp,rad_,dd) in ((560,1266,330,4,5,20,.9),(800,914,740,11,8,32,1.1)):
        ts=when(X,Y)-(.0 if h_<500 else .30); S_,T_=_tree(X,Y,h_,sd_,dp); mx=max(d for _,d,_ in S_)
        for q_ in range(mx,-1,-1):
            q=[a for a,d,_ in S_ if d==q_]
            if q: M.append(Ink(N,q,ts+(mx-q_)*dd*.62/mx,dd*.42,w=max(4.2,(h_*.035)*(.66**(mx-q_))),col=col,wet=.25,gap=.02))
        P_=np.array([(a,b) for a,b,_ in T_]); x0,y0,x1,y1=P_[:,0].min()-90,P_[:,1].min()-90,P_[:,0].max()+90,P_[:,1].max()+90; M.append(wash(N,(x0,y0,x1-x0,y1-y0),P_,rad_,ts+dd*.45,1.3,gr,.92,sd_,grow=(X,Y-h_*.45)))
        if h_>500: r=np.random.RandomState(3); a=np.zeros((int(y1-y0),int(x1-x0)),np.uint8); [cv2.circle(a,(int(px-x0+(r.rand()-.5)*50),int(py-y0+22+(r.rand()-.5)*30)),int(13+6*r.rand()),255,-1,cv2.LINE_AA) for px,py in P_[r.choice(len(P_),26,False)]]; M.append(Print(N,(x0,y0,x1-x0,y1-y0),a,ts+dd+.35,.9,'#E0A32C',.93,grow=(X,Y-h_*.5),seed=8,rag=.10))
    I2=[D.write(N,p.o['middle'],760,1880,190,p.T('middle',.42),640),D.write(N,p.o['top'],815,1130,190,max(when(800,914),p.T('top',.8)),640)]; Page(N,*I,*M,*I2); D.pen(N,I,away=(620,-420,300)); e=max(t0+1.3,t2-1.7); D.ys['koritaan']=1800. if D.tall else 1010.
    if D.tall: D.view(0,0,820,1480,1050,tilt=11); D.view(t1+.25,20,60,1500,1500,10,1.6,d=max(1.6,(t2-t1)*.62)); D.view(e,20,-330,1500,1700,7,1.6,1.7)
    else: D.view(0,0,930,1700,1000,tilt=11); D.view(t1+.25,20,150,1750,1150,10,1.6,d=max(1.6,(t2-t1)*.62)); D.view(e,20,-760,1750,1180,7,1.6,1.7)
def _tree(x,y,h,seed=0,depth=8,lean=0.):
    r=np.random.RandomState(seed); S_=[]; L=[]
    def go(x,y,a,l,d):
        n=max(6,int(l/7)); c=(r.rand()-.5)*.5; u=np.linspace(0,1,n); an=a+c*(u-.5)*1.1; q=np.c_[x+np.cumsum(np.sin(an))*l/n,y-np.cumsum(np.cos(an))*l/n]; S_.append((q,d,l)); x2,y2=q[-1]
        if d<=0 or l<h*.030: L.append((x2,y2,d)); return
        if d<=3: L.append((x2,y2,d))
        k=2 if r.rand()<.62 else 3
        for i in range(k): go(x2,y2,a*.86+(i-(k-1)/2)*(.62+.24*r.rand())+(r.rand()-.5)*.2,l*(.70+.13*r.rand()),d-1)
    go(x,y,lean,h*.26,depth); return S_,L
def _cover(N,col): c=Thing(N.w+60,N.h+52,1.2,N.x,N.y,N.rot); C,H_,M_=tex.leather(col,seed=21); m=c.solid(rrpath(2,2,c.w-4,c.h-4,30),8,5,'bevel',tex=tex.cut(C,c.ph,c.pw),rough=.42); c.H+=tex.cut(H_,c.ph,c.pw)*.8*(m>127); return c
def _loops(N,n=17,col=GOLD):
    L=Thing(N.w,190,1.6,0,0,N.rot,16.); L.x,L.y=N.at(N.w/2,34)
    for i in range(n):
        x=70+i*(N.w-140)/(n-1); h_=skia.Path(); h_.addOval(skia.Rect.MakeXYWH(x-21,132,42,30)); L.bit(h_,1.,1.,'bevel',col='#0A1512',rough=.9)
        for dx in (-9,9): p=skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x+dx-4.5,20,9,128),4.5,4.5); L.bit(p,26,4.5,'round',col=col,rough=.2,metal=1.)
    return L
@pic('two to five things one after another: a list, a plan, steps, advice','notebook, written by hand',title=('',20),items=(['Qorshe','Hadaf','Shaqo'],(20,2,5)),end=('tick',5),least=4.0,half=(740, 840),wide=(860, 800),group='qoraal',snd=(('items','writing-pen-write',.05,-5.),))
def liis(D,p):
    L=D.L; it=p.o['items']; n=len(it); X,Y=D.loc(0,0); N=sheet(1320,1560,L.paper,lines=118,top=330,x=X,y=Y,rot=-2.2+4*D.r.rand(),q=1.4,seed=9,rule='#5F8073' if not L.night else '#6E8796'); N.z=17; D.add(_cover(N,cmix(L.b,'#000000',.2)),stack(N,6,2.8,7.),N,_loops(N,col=L.metal)); I=[]; T=p.Ts('items'); T0=p.o['title']
    if T0: I.append(D.write(N,T0,170,330,150,max(p.lo,T[0]-.95),980,d=.75,col=cmix(L.a,L.ink,.40))); 
    y0,st=(560,236) if n<=3 else (530,218) if n==4 else (505,190); z=156 if n<=3 else 146 if n==4 else 128
    for i,(q,t) in enumerate(zip(it,T)): y=y0+i*st; I+=[Ink(N,box_(150,y-z*.60,z*.58),t-.24,.22,w=9.,col=L.ink),D.write(N,q,318,y,z,t,880,wd=12.)]
    mk=[]; te=min(p.hi,T[-1]+.95)
    if p.o['end'] in('tick','cross'):
        for i in range(n): y=y0+i*st; a=te+i*.10; mk.append(Ink(N,_tick(158,y-z*.34,z*.78) if p.o['end']=='tick' else cross(150+z*.29,y-z*.31,z*.55,seed=i),a,.20,w=17,col=L.good if p.o['end']=='tick' else '#B02A1B',nib=.75,wet=0,k=.92))
    D.pen(N,I); Page(N,*I,*mk); D.view(0,0,10 if n<5 else 40,1400,1560 if D.tall else 1500); D.decor(*(((-900,1050),(860,-1150)) if D.tall else ((1230,320),(-1250,-420))))
@pic('one strong thought, a term, a quote; something that is promised','big handwriting on paper',word=('dib u dhac',16),line=('',26),half=(770, 850),wide=(1080, 650),group='qoraal',snd=(('word','writing-pen-write',.05,-5.),))
def qoraal(D,p):
    L=D.L; X,Y=D.loc(0,0); w,h=(1500,1650) if D.tall else (2100,1240)
    N=sheet(w,h,L.paper,x=X,y=Y,rot=1.6-3*D.r.rand(),q=1.3,seed=15,age=.45,wave=3.); D.add(N); t0=p.T('word',.2); z=D.fit(p.o['word'],330 if D.tall else 380,w-300); y=h*.50+z*.18 if p.o['line'] else h*.54+z*.2; A=D.write(N,p.o['word'],w/2,y,z,t0,w-300,align='c',wd=13.,d=min(1.5,.4+.09*len(p.o['word']))); I=[A]; ww=hwidth(p.o['word'],z,L.pen); lw=hwidth(p.o['line'],D.fit(p.o['line'],140,w-320),L.pen) if p.o['line'] else 0; u=np.linspace(0,1,60); I.append(Ink(N,[np.c_[w/2-ww*.46+ww*.92*u,y+z*.34+9*np.sin(u*6)]],t0+A.d+.12,.34,w=12,col=L.a))
    if p.o['line']: I.append(D.write(N,p.o['line'],w/2,y+z*.34+190,140,max(p.T('line',.65),t0+A.d+.55),w-320,align='c'))
    D.pen(N,I); Page(N,*I); D.view(0,0,30,min(1490,max(ww,lw)+330) if D.tall else min(1950,max(ww,lw)+600),980 if D.tall else 1080); D.decor(*(((-820,-950),(850,980)) if D.tall else ((-1300,-520),(1290,560))))
@pic('a person or a thing that is entered, chosen, approved; a document; a name with its place or job','a list, a name in ink, a stamp',title=('Liiska',16),name=('Magaca',18),stamp=('LA HELAY',12),least=3.2,half=(770, 900),wide=(950, 640),group='warqad',snd=(('name','writing-pen-write',.05,-5.),('stamp','book-place',.10,-4.)))
def diiwaan(D,p):
    L=D.L; X,Y=D.loc(0,-120 if D.tall else 0); L_,(x,y),rh=register(x=X,y=Y,rot=3-5*D.r.rand(),title=p.o['title'],sub=' ',col=L.paper,ink=L.ink); L_.z=2; D.add(L_); t1=p.T('name',.25); A=D.write(L_,p.o['name'],x,y,92,t1,720,wd=12.); ts=max(t1+A.d+.25,p.T('stamp',.7)); st=stamping(D.S,L_,p.o['stamp'].upper(),1165,y-18,min(560,130+58*len(p.o['stamp'])),140,ts,deg=-7,col=L.a if L.a.startswith('#A') else '#A32A1C'); Page(L_,A,st); D.pen(L_,[A],col=L.ink)
    vy=y-875; D.view(0,-20,vy-60 if D.tall else vy*.5,1330 if D.tall else 1650,1180 if D.tall else 1000); (p.end-p.t0>3.4) and D.view(min(t1+A.d*.6,ts-1.2) if ts-t1>1.6 else t1-.35,*((60,vy-20,1130,760) if D.tall else (60,vy-20,1400,760))); D.decor(*(((-860,900),(800,1050)) if D.tall else ((1250,-300),(-1270,420))))
@pic('a name, a brand, a company, a channel, a person who is introduced','raised letters on an enamel plate, a picture frame',name=('MAGACA',12),sub=('',22),half=(700, 860),wide=(980, 560),group='qof',snd=(('name','foley-wood-touch',.1,-5.),))
def magac(D,p):
    L=D.L
    X,Y=D.loc(0,-260 if D.tall else -60); t0=min(p.T('name',.2),p.t0+1.3); w_=1180 if D.tall else 1650; n=nameplate(p.o['name'].upper(),w_,430,col=L.b,metal=L.metal,x=X,y=Y,rot=-3.); D.add(n); C0,M0,H0=n.C.copy(),n.M.copy(),n.H.copy(); sh=np.linspace(-.25,1.25,n.pw)[None]
    def gl(t): k=clamp((t-t0)/1.2); n.on=True; b=np.exp(-((sh-(-.3+1.6*k))/.07)**2)*(0<k<1); n.C=np.clip(C0.astype(np.float32)*(1+1.1*b[...,None]),0,255).astype(np.uint8) if 0<k<1 else C0; n.mip=None if 0<k<=1.0 else n.mip
    D.tick(gl)
    if p.o['sub']: T=tag(max(620,min(1080,300+50*len(p.o['sub']))),240,L.paper,x=X+60,y=Y+480,rot=4); D.add(T); t2=max(min(p.T('sub',.6),t0+3.),t0+.5); A=D.write(T,p.o['sub'],150,158,126,t2,T.w-210); Page(T,A); D.pen(T,[A],away=((215,300,150),(900,380,330))); D.slide(T,A.t0-1.15,0,1500)
    D.view(0,0,-150 if D.tall else 40,w_+90,1000,tilt=16); D.decor(*(((-520,-760),(690,900),(-600,800)) if D.tall else ((-1250,480),(1240,-470),(1160,520))))
@pic('people, a community, followers, a family, everyone against one, alone and then together','game figures of wood gather around a golden one',word=('',16),count=('many',5),half=(980, 1050),wide=(1300, 760),group='qof',snd=(('word','wood-tick',.1,-8.),('word','wood-tick',.37,-9.)))
def dadka(D,p):
    L=D.L; X,Y=D.loc(0,-140 if D.tall else -20); r=D.r; t0=p.T('word',.35) if p.o['word'] else p.t0+1.1; t0=min(max(t0,p.t0+.95),p.hi-.6); te=t0; t0=min(t0,p.t0+1.7)
    def pawn(d,col,metal,ro): R=d/2; return turned(d,[(0,R*1.9),(R*.28,R*1.84),(R*.48,R*1.55),(R*.55,R*1.2),(R*.50,R*1.08),(R*.60,R*1.0),(R*.62,R*.7),(R*.80,R*.45),(R*.93,R*.34),(R,R*.05)],1.9,col,ro,metal,.35 if metal<.5 else 0.)
    me=pawn(250,L.metal,1.,.2); me.x,me.y=X,Y; D.add(me); W=[]; cols=['#C99F70','#B98350','#E2C39A','#8A5A34',L.a,L.b] if L.dark else ['#8A5A34','#6B4226','#B98350',L.a,L.b,'#E9DCC6']; few=p.o['count']=='few'; k=0; Q=[]
    for R,n in ((330,7),(560,12),(800,17)) if not few else ((360,6),):
        for i in range(n):
            a=i*2*math.pi/n+R*.01+.16*r.randn(); x,y=X+R*(1. if D.tall else 1.35)*math.cos(a),Y+R*(1.10 if D.tall else .72)*math.sin(a); 
            if any((x-u)**2+(y-v)**2<186**2 for u,v in Q) or (p.o['word'] and y<Y-(1010 if D.tall else 700)+150): continue
            Q.append((x,y)); o=pawn(150+26*r.rand(),cols[r.randint(len(cols))],0.,.34); o.q1=np.array([x,y]); d=np.array([math.cos(a),math.sin(a)]); o.q0=o.q1+d*(700+300*r.rand())+np.array([-d[1],d[0]])*200*r.randn(); o.t0=t0-.35+(.9+max(0.,te-t0)*.85)*r.rand()+R*.0006; o.d=1.1+.5*r.rand(); W.append(o); D.add(o); k+=1
    def f(t):
        for o in W: u=clamp((t-o.t0)/o.d); e=1-(1-u)**2.4; q=o.q0*(1-e)+o.q1*e; o.x,o.y=q; o.z=5*abs(math.sin(u*math.pi*3))*(1-u); o.on=u>0
    D.tick(f)
    if p.o['word']: D.leaf(p.o['word'],210,X,Y-(1010 if D.tall else 700),t0+.3)
    D.view(0,0,-190 if D.tall else -130,1240 if D.tall else 2100,1900 if D.tall else 1520,tilt=20)
def _type(cv,ls,x,y,step,col,z=46,al=.85):
    for i,q in enumerate(ls): text(cv,q,'newsreader-500',z,x,y+i*step,fill(col,al),'l')
@pic('to look closely, to find, a detail, a secret, research, the truth behind something','a reading glass passes over a page and stops on a word',word=('runta',14),title=('',20),least=3.2,half=(740, 880),wide=(1070, 660),group='raadin',snd=(('word','foley-glass-slide',-.6,-8.),))
def raadi(D,p):
    L=D.L; X,Y=D.loc(0,-60 if D.tall else 0); w,h=(1400,1700) if D.tall else (2100,1250); N=sheet(w,h,L.paper,x=X,y=Y,rot=-1.6+3*D.r.rand(),q=1.5,seed=33,age=.5,wave=3.); r=D.r; ink=L.ink; rows=13 if D.tall else 9; y0=330 if p.o['title'] else 210; st=(h-y0-110)/(rows-1); jr=int(rows*.52); f='young-serif-400'; z=fit(p.o['word'],f,104,310,0); ww=tw(p.o['word'],f,z); wx=w*.5-ww/2; B={}
    def g(cv):
        if p.o['title']: text(cv,p.o['title'],'playfair-display-700',fit(p.o['title'],'playfair-display-700',118,w-300),w/2,200,fill(ink,.92),'c'); cv.drawLine(w/2-190,246,w/2+190,246,stroke(ink,2.4,.6))
        for j in range(rows):
            y=y0+j*st; x=130.
            while x<w-150:
                L_=min(60+150*r.rand(),w-130-x)
                if not(j==jr and x<wx+ww+34 and x+L_>wx-34): cv.drawRRect(rr(x,y-15,L_,17,6),fill(ink,.30 if r.rand()<.85 else .5))
                x+=L_+24
        text(cv,p.o['word'],f,z,wx,y0+jr*st+z*.28,fill(cmix(L.b,'#000000',.15),.97),'l')
    N.draw(g,N.A); D.add(N); t1=max(p.t0+1.9,p.T('word',.5)); M=magnifier(620 if D.tall else 640,x=0,y=0,rot=38.,z=30.,col=L.metal); D.add(M); cx,cy=N.at(w*.5,y0+jr*st); a=math.radians(M.rot); c0=(M.h/2,M.h/2); ox=(c0[0]-M.w/2)*math.cos(a)-(c0[1]-M.h/2)*math.sin(a); oy=(c0[0]-M.w/2)*math.sin(a)+(c0[1]-M.h/2)*math.cos(a); way=smoothway([(cx+520,cy+900),(cx+280,cy-470),(cx-330,cy-240),(cx,cy)] if D.tall else [(cx+900,cy+620),(cx+640,cy-330),(cx-420,cy-200),(cx,cy)],80)
    def go(t): k=bez(.42,0,.30,1)(clamp((t-p.t0-.55)/max(.8,t1-p.t0-.45))); i=k*79; j=int(min(78,i)); q=way[j]*(1-(i-j))+way[j+1]*(i-j); M.x,M.y=q[0]-ox,q[1]-oy
    D.tick(go); D.over.append(lambda x,c,t:glass_(D.S,M,x,c,c0,M.h/2*.86,1.75)); und=Ink(N,[np.c_[np.linspace(wx-10,wx+ww+10,40),y0+jr*st+z*.50+5*np.sin(np.linspace(0,5,40))]],t1+.15,.35,w=9,col=L.a); Page(N,und); D.view(0,0,-150 if p.o['title'] and D.tall else -90,1300 if D.tall else 2000,1300 if D.tall else 1230,tilt=12); (p.end-t1>1.6) and D.view(t1-.35,20,(y0+jr*st-h/2)-60+(0 if D.tall else 40),900 if D.tall else 1450,700 if p.o['title'] and D.tall else 820,tilt=15); D.decor(*(((-800,1030),(820,-1120)) if D.tall else ((-1320,560),(1320,-560))))
@pic('a direction, a goal, which way to take, a decision, leadership','a brass compass turns to a word on paper',word=('hadaf',12),others=([],(12,0,3)),half=(700, 860),wide=(1250, 700),group='raadin',snd=(('word','click-latch-soft',.55,-6.),))
def jiheeye(D,p):
    L=D.L; X,Y=D.loc(0,-120 if D.tall else 0); t1=max(p.t0+1.5,p.T('word',.5)); C=compass(900,x=X,y=Y,col=L.metal); n=C.needle; D.add(C); W_=[p.o['word']]+list(p.o['others']); al=[-62,118,28,208] if D.tall else [-24,156,24,204]; R=(760,690) if D.tall else (1010,500); I=[]; ts_=[]
    for i,q in enumerate(W_): a=math.radians(al[i]); w_=max(420,min(660,200+58*len(q))); T=tag(w_,230,L.paper if i else cmix(L.paper,L.a,.0),x=X+R[0]*math.cos(a)*(.62 if D.tall else 1.),y=Y+R[1]*math.sin(a),rot=(D.r.rand()-.5)*10); D.add(T); A=D.write(T,q,150,152,124,min(t1-.25,p.t0+1.5) if i==0 else p.t0+.8+.35*i,w_-205,col=L.ink); Page(T,A); ts_.append((T,A))
    [D.pen(T,[A],away=((215,300,150),(900,380,330))) for T,A in ts_[:1]]; up0=n.up
    def turn(t): tg=math.degrees(math.atan2(ts_[0][0].y-Y,ts_[0][0].x-X)); k=t-t1; g=tg+(-250 if k<0 else 0); s_=1-math.exp(-max(0,k)*2.6)*math.cos(max(0,k)*7.5); n.x,n.y=X,Y; n.rot=(tg-235+14*math.sin(t*2.1)) if k<=0 else tg-235*(1-s_)*1.0
    n.up=turn; D.add(n); D.view(0,0,-120 if D.tall else 0,1230 if D.tall else 2350,1500 if D.tall else 1250,tilt=14); D.decor(*(((560,980),) if D.tall else ((-1300,-560),(1290,570))))
@pic('a big amount, a percentage, a result; or something that falls apart','raised metal letters',number=('100%',7),word=('',16),falls=('',18),half=(700, 860),wide=(1050, 620),group='tiro',snd=(('number','book-place',.35,-6.),))
def tirada(D,p):
    L=D.L; t0=min(p.T('number',.25),p.t0+1.25); n=str(p.o['number']); z=fit(n,L.fonts[3],640 if D.tall else 620,(900 if p.o['falls'] else 1120) if D.tall else 1500,-.02); X,Y=D.loc(0,-120 if D.tall else -90); br=max(t0+1.,p.T('falls',.75)) if p.o['falls'] else None
    fall_apart(D.S,n,z,X,Y+z*.02,t0,br,font=L.fonts[3],col=L.metal,step=.07)
    if p.o['word']: tw0=max(t0+.35,p.T('word',.45)); D.leaf(p.o['word'],190,X,Y+z*.62+(190 if br else 40),tw0,1050,.9)
    r=D.r; cs=[]
    for i in range(9):      # coins or pebbles around it
        a=i*2*math.pi/9+.3*r.rand(); R=(760+190*r.rand(),720+260*r.rand()) if D.tall else (1100+190*r.rand(),560+120*r.rand()); o=coin(120+50*r.rand(),None if L.night else '$',L.metal) if not L.night else pebble(34+20*r.rand(),('#E9EEF0','#8FA3AE',L.a)[i%3],i); o.x,o.y=X+R[0]*math.cos(a),Y+R[1]*math.sin(a); o.rot=r.rand()*360; D.add(o)
    D.decor(*(((-720,-1010),(700,1000)) if D.tall else ((-1500,-560),(1480,620)))); D.view(0,0,-20,1230 if D.tall else 1900,1000)
PLACES={k:v for k,v in (l.split(':') for l in 'afrika:20,4 africa:20,4 geeskaafrika:46.5,7.5 bariga:42,3 carabta:46,23 jasiiraddacarabta:46,23 carab:46,23 aasiya:86,30 asia:86,30 yurub:12,49 europe:12,49 ameerika:-98,39 mareykanka:-98,39 maraykanka:-98,39 usa:-98,39 hindiya:78,22 india:78,22 shiinaha:104,34 china:104,34 jabaan:138,36 japan:138,36 kuuriya:128,36.5 indooneesiya:113,-1 malaysia:102,4 turkiga:35,39 ingiriiska:-1.6,52.6 britain:-1.6,52.6 faransiiska:2.4,46.6 jarmalka:10.4,51 talyaaniga:12.6,42.6 isbaanishka:-3.7,40 iswiidhan:15.5,62 noorweey:9,61 kanada:-100,56 canada:-100,56 braziil:-52,-10 ustaraaliya:134,-25 koonfurafrika:24,-29 masar:30,27 suudaan:30,15.5 itoobiya:39.6,9 keeniya:37.8,.4 soomaaliya:46,5.5 somalia:46,5.5 somaliland:45.5,9.8 puntland:49.5,9.2 yaman:47.5,15.6 cumaan:57,21 imaaraadka:54.3,24 sucuudiga:45,24 ciiraaq:43.7,33 iran:53,32 suuriya:38.5,35 falastiin:35.2,31.9 bakistaan:69,30 badweyntahindiya:70,-5 baddacas:38.5,20 baddacad:50,12 kaliforniya:-119.5,37 koonfurtaafrika:24,-29 nayjeeriya:8,9.5 marooko:-6.5,32 berbera:45.01,10.44 hargeysa:44.06,9.56 muqdisho:45.34,2.05 kismaayo:42.54,-0.36 boosaaso:49.18,11.28 garoowe:48.48,8.41 burco:45.53,9.52 boorama:43.18,9.94 jabuuti:43.15,11.59 baydhabo:43.65,3.11 gaalkacyo:47.43,6.77 diridhaba:41.87,9.59 jigjiga:42.79,9.35 addisababa:38.75,9.03 nairobi:36.82,-1.29 mombasa:39.66,-4.04 daressalaam:39.28,-6.8 kampala:32.58,0.35 kigali:30.06,-1.95 khartoum:32.56,15.5 qaahira:31.24,30.04 cairo:31.24,30.04 maka:39.83,21.42 makkah:39.83,21.42 mecca:39.83,21.42 madina:39.61,24.47 jidda:39.17,21.54 riyadh:46.72,24.69 dubai:55.27,25.2 abudhabi:54.37,24.45 doha:51.53,25.29 kuwait:47.98,29.37 sanca:44.21,15.35 cadan:45.03,12.79 aden:45.03,12.79 yemen:44.21,15.35 baqdaad:44.39,33.31 dimishiq:36.29,33.51 quddus:35.21,31.77 beirut:35.5,33.89 amman:35.93,31.95 istanbul:28.98,41.01 ankara:32.86,39.93 tehran:51.39,35.69 athens:23.73,37.98 roma:12.5,41.9 rome:12.5,41.9 milano:9.19,45.46 madrid:-3.7,40.42 lisbon:-9.14,38.72 paris:2.35,48.86 london:-0.13,51.51 southampton:-1.4,50.9 dublin:-6.26,53.35 amsterdam:4.9,52.37 brussels:4.35,50.85 berlin:13.4,52.52 hamburg:9.99,53.55 frankfurt:8.68,50.11 munich:11.58,48.14 vienna:16.37,48.21 zurich:8.54,47.38 copenhagen:12.57,55.68 stockholm:18.07,59.33 oslo:10.75,59.91 helsinki:24.94,60.17 warsaw:21.01,52.23 moscow:37.62,55.76 kyiv:30.52,50.45 newyork:-74.0,40.71 washington:-77.04,38.91 minneapolis:-93.27,44.98 columbus:-83.0,39.96 seattle:-122.33,47.61 losangeles:-118.24,34.05 sanfrancisco:-122.42,37.77 chicago:-87.63,41.88 toronto:-79.38,43.65 ottawa:-75.7,45.42 mexico:-99.13,19.43 havana:-82.38,23.13 riodejaneiro:-43.17,-22.91 saopaulo:-46.63,-23.55 buenosaires:-58.38,-34.6 lagos:3.38,6.52 accra:-0.19,5.6 dakar:-17.47,14.72 casablanca:-7.59,33.57 tunis:10.18,36.81 tripoli:13.19,32.89 capetown:18.42,-33.92 johannesburg:28.05,-26.2 mumbai:72.88,19.08 delhi:77.21,28.61 karachi:67.0,24.86 kabul:69.21,34.56 dhaka:90.41,23.81 colombo:79.86,6.93 bangkok:100.5,13.76 kualalumpur:101.69,3.14 singapore:103.82,1.35 jakarta:106.85,-6.21 manila:120.98,14.6 hongkong:114.17,22.32 guangzhou:113.26,23.13 shanghai:121.47,31.23 beijing:116.41,39.9 seoul:126.98,37.57 tokyo:139.69,35.68 osaka:135.5,34.69 sydney:151.21,-33.87 melbourne:144.96,-37.81 somaliya:46.0,5.5 soomaaliya:46.0,5.5 somalia:46.0,5.5 somaliland:44.8,9.7 itoobiya:39.6,8.6 kenya:37.9,0.5 masar:30.8,26.8 egypt:30.8,26.8 sacuudi:44.5,24.0 turkiga:35.2,39.0 turkey:35.2,39.0 talyaaniga:12.6,42.8 italy:12.6,42.8 faransiiska:2.4,46.6 france:2.4,46.6 jarmalka:10.4,51.1 germany:10.4,51.1 ingiriiska:-1.5,52.6 england:-1.5,52.6 maraykanka:-98.0,39.5 america:-98.0,39.5 usa:-98.0,39.5 shiinaha:104.0,35.5 china:104.0,35.5 jabaan:138.2,36.6 japan:138.2,36.6 hindiya:78.9,21.8 india:78.9,21.8 ruushka:60.0,58.0 russia:60.0,58.0 kanada:-100.0,56.0 canada:-100.0,56.0 iswiidhan:15.5,61.0 sweden:15.5,61.0 norway:9.0,61.0 africa:18.0,4.0 yurub:14.0,49.0 aasiya:90.0,35.0'.split())}
def spot(x):
    """a place: its name, or ["name", longitude, latitude] -> name, lon, lat"""
    if isinstance(x,(list,tuple)) and len(x)==3: return str(x[0]),float(x[1]),float(x[2])
    k=re.sub(r'[^a-z]','',str(x).lower()); k=k if k in PLACES else next((q for q in PLACES if like(q,k)>.88),None)
    if k is None: raise Bad('khariidad: I do not know the place "%s". Write ["%s", longitude, latitude]'%(x,x))
    a,b=PLACES[k].split(','); return str(x),float(a),float(b)
@pic('a country, a city, a journey, where something comes from or goes to, trade, a sea','an old chart, a red thread from place to place, pins',places=(['Berbera','Cadan'],(40,1,4)),label=('',22),least=3.6,half=(1000, 1150),wide=(1370, 900),group='safar',snd=(('places','wood-tick',.12,-3.),))
def khariidad(D,p):
    L=D.L; Q=[spot(x) for x in (p.o['places'] if not(p.o['places'] and isinstance(p.o['places'][0],(int,float))) else [p.o['places']])]; T=p.Ts('places',.08,.62); lo=np.array([q[1] for q in Q]); la=np.array([q[2] for q in Q]); sl,sa=max(np.ptp(lo),4.),max(np.ptp(la),4.); span=max(sl*2.1,sa*2.5 if D.tall else sa*3.6,17. if len(Q)<2 else 13.); c0,c1=(lo.min()+lo.max())/2,(la.min()+la.max())/2; w,h=(1950,2250) if D.tall else (2700,1750); mer=lambda f:math.degrees(math.log(math.tan(math.radians(45+f/2)))); inv=lambda m:2*math.degrees(math.atan(math.exp(math.radians(m))))-90
    m=mer(np.clip(c1,-60,70)); hv=span*h/w*.5; X,Y=D.loc(0,-40); C=Chart(w,h,lon0=float(c0),span=float(span),lat=(float(inv(m-hv)),float(inv(m+hv))),x=X,y=Y,rot=-2.+4*D.r.rand(),seed=77,folds=(2,3) if D.tall else (4,2),paper=L.paper); t_=C.t; t_.z=2; D.add(t_); ink='#4A3A28'
    def g(cv): x,y=C.xy(c0+span*.36,float(inv(m-hv*.70))); rose(cv,x,y,190)
    t_.draw(g,t_.A); pt=[t_.at(*C.xy(q[1],q[2])) for q in Q]; I=[]; boxes=[]; uv=[np.array(C.xy(q[1],q[2])) for q in Q]
    for a,b in zip(uv,uv[1:]):      # the thread is in the way of the names
        d=b-a; n_=np.array([-d[1],d[0]])*.13*(1 if d[0]>0 else -1); boxes+=[(*((1-k)**2*a+2*k*(1-k)*((a+b)/2+n_*2)+k*k*b-22),44,44) for k in np.linspace(.12,.88,14)]
    for i,((n,a,b),(x,y),t) in enumerate(zip(Q,pt,T)):
        pin(D.S,x,y,t,'#C0392B' if i==0 else '#E0A32C',36); u,v=C.xy(a,b); z=D.fit(n,150,620); w_=hwidth(n,z,L.pen); c=[]
        for sd in (1,-1):
            for up in (-46,-190,155,275,20): bx=(u+60 if sd>0 else u-60-w_,v+up-z*.62,w_,z*.85); hit=sum(max(0,min(bx[0]+bx[2],q[0]+q[2])-max(bx[0],q[0]))*max(0,min(bx[1]+bx[3],q[1]+q[3])-max(bx[1],q[1])) for q in boxes+[(C.xy(q[1],q[2])[0]-60,C.xy(q[1],q[2])[1]-60,120,120) for q in Q]); out=max(0,60-bx[0])+max(0,bx[0]+bx[2]-w+60); c.append((hit+out*900+abs(up+46)*8+(300 if sd<0 else 0),sd,up,bx))
        _,sd,up,bx=min(c); boxes.append(bx); LB=(LB if i else [])+[bx]; I.append(D.write(t_,n,bx[0],v+up,z,t+.10,640,wd=13.,col='#2A1F14'))
    for i in range(len(pt)-1): a,b=np.array(pt[i]),np.array(pt[i+1]); d=b-a; n_=np.array([-d[1],d[0]])*.13; th=Thread([a,(a+b)/2+n_*(1 if d[0]>0 else -1),b],T[i]+.35,max(.7,min(1.6,T[i+1]-T[i]-.25)),r=8.,col='#A62A1C'); D.add(th.t)
    if p.o['label']: I.append(D.write(t_,p.o['label'],w/2,h*.115,150,max(p.t0+1.,T[0]-.2),w-420,align='c',col=ink))
    Page(t_,*I); D.pen(t_,I); D.view(0,0,-60,1430 if D.tall else 2050,1560 if D.tall else 1240,tilt=12)
    if len(Q)>1 and T[-1]-T[0]>1.6: q=[(u-50,v-50,100,100) for u,v in uv[-2:]]+LB[-2:]; a0,a1=min(z[0] for z in q),max(z[0]+z[2] for z in q); b0,b1=min(z[1] for z in q),max(z[1]+z[3] for z in q); e=t_.at((a0+a1)/2,(b0+b1)/2); D.view(T[-1]-.9,e[0]-D.X,e[1]-D.Y-40,max(1120 if D.tall else 1650,a1-a0+190),max(1150 if D.tall else 950,b1-b0+240),tilt=15)
    D.decor(*(((-880,1150),(900,-1250)) if D.tall else ((-1500,760),(1500,-820))))
@pic('social media, videos, trends, many people say the same, the feed; he among others','phones with videos lie around him, words run over all of them',words=(['cusub','trend'],(12,1,3)),group='isaga',snd=(('words','click-tap-soft',.05,-7.),),him=True,alone=True)
def taleefanno(D,p):
    L=D.L; S=D.S; r=D.r; T=p.Ts('words',.35,.8); O=[]; t0=p.t0+.45; ps=[(-1290,-260,-5,0),(1300,180,4,1),(-1240,1930,6,2),(60,2210,-3,3),(1330,2330,-7,4),(1360,-1990,5,5),(-1330,-2420,8,6),(-20,-2230,3,7),(-2560,-1330,-8,7),(-2500,860,5,1),(2570,-900,7,3),(2560,1270,-6,0)] if D.tall else [(-1720,-120,-4,1),(1720,90,5,0),(-900,1420,6,2),(300,1440,-4,3),(1500,1500,5,4),(-900,-1400,-5,5),(320,-1420,4,6),(1560,-1420,-6,7),(-2500,900,7,3),(2500,-800,-5,5)]; main=(cmix(L.b,'#000000',.2),cmix(L.b,'#FFFFFF',.12),L.metal,'#F6EFDF','#0B1012')
    for i,(x,y,a,n) in enumerate(ps): q=phone(1080,1920,q=.5); q.x,q.y,q.rot=x,y,a; q.sc=1. if D.tall else .62; q.k0=clip(n,main); q.t0=t0+.10*i+.05*r.rand(); q.last=None; q.pr=r.rand(); O.append(q); D.add(q)
    def tick(t):
        for i,q in enumerate(O):
            k=smooth((t-q.t0)/.45); st=(round(k,2),sum(t>=a+.03*i for a in T),int(t*5) if k>0 else 0)
            if st==q.last: continue
            q.last=st; a=cv2.convertScaleAbs(q.k0,alpha=k); a=np.ascontiguousarray(np.dstack([a,np.full(a.shape[:2],255,np.uint8)])); sf,cv=on(a)
            if k>0:
                for j,(tx,ta) in enumerate(zip(p.o['words'],T)):
                    if t>=ta+.03*i: z=fit(tx,'hanken-grotesk-700',74,420,-.02); yb=740+j*80; last=j==len(T)-1 and j>0; last and cv.drawRRect(rr(34,yb-z*.80,tw(tx,'hanken-grotesk-700',z,-.02)+40,z*1.08,18),fill('#A32A1C')); text(cv,tx,'hanken-grotesk-700',z,54 if last else 36,yb,fill('#FFFFFF'),'l',-.02)
                u=(q.pr+(t-t0)*.06)%1; cv.drawRRect(rr(34,938,472,7,3.5),fill('#FFFFFF',.35)); cv.drawRRect(rr(34,938,472*u,7,3.5),fill('#FFFFFF',.95))
            sf.flushAndSubmit(); q.show(a[...,:3])
    D.tick(tick); D.legs.append((D.leave,1.9,Cam(20,120,.37,9,4) if D.tall else Cam(0,60,.45,9,3))); D.legs.append((max(D.leave+2.,p.a+.45*(p.b-p.a)),max(1.8,p.end-p.a),Cam(-10,150,.33,8,-2.5) if D.tall else Cam(0,40,.40,8,-2.)))
    if D.F.faceless: 
        q=phone(1080,1920,q=.5); q.sc=1. if D.tall else .62; q.k0=clip(1,main); q.show(q.k0); D.add(q)
    D.ys['taleefanno']=1690. if D.tall else 1010.
def test(F,L):
    for p in L:
        if p.n=='khariidad': q=p.o['places']; [spot(x) for x in ([q] if len(q)==3 and isinstance(q[1],(int,float)) else q)]
@pic('two answers to a question, right and wrong, allowed and refused, a decision','two papers lie side by side; a stamp comes down on each: one green, one red',least=3.4,half=(700,900),wide=(1100,640),group='warqad',snd=(('good','book-place',.75,-5.),('bad','book-place',.75,-5.)),good=('Haa',12),bad=('Maya',12),goods=([],(16,0,3)),bads=([],(16,0,3)),stamps=(['LA OGGOL','LA DIIDAY'],(12,2,2)))
def kala(D,p):
    L=D.L; w,h=(610,1180) if D.tall else (980,1120)
    for i,(hd,its,col,dx) in enumerate(((p.o['good'],p.o['goods'],L.good,-1),(p.o['bad'],p.o['bads'],L.bad,1))):
        x,y=D.loc(dx*(w/2+18),(-60 if D.tall else 10)+dx*22); N=sheet(w,h,L.paper,x=x,y=y,rot=dx*1.6,q=1.5,seed=50+i,age=.4,wave=2.6); t0=p.T('good' if i==0 else 'bad',.12+.36*i); z=fit(hd,'playfair-display-700',150,w-120); N.draw(lambda cv,hd=hd,z=z,w=w:(text(cv,hd,'playfair-display-700',z,w/2,210,fill(L.ink,.95),'c'),cv.drawLine(w/2-120,262,w/2+120,262,stroke(L.ink,3,.7))),N.A); D.add(N); J=[]; T=[p.find(q) for q in its]
        for j,q in enumerate(its): J.append(D.write(N,q,60,420+j*150,112,min(p.hi-.25,max(p.t0+1.1,(T[j]-.08) if T[j] else t0+.30+min(.45,(p.hi-t0)/4)*j)),w-110,wd=11.,d=min(.6,.2+.05*len(q))))
        st=str(p.o['stamps'][i]).upper(); sw=min(w-70,150+54*len(st)); S_=stamping(D.S,N,st,w/2,h-(260 if its else 470),sw,min(200,sw*.34),min(p.hi+.05,max(t0+.62,(J[-1].t0+J[-1].d) if J else 0)+.15),deg=-8+3*i,col=col); Page(N,*J,S_); J and D.pen(N,J)
    D.view(0,0,-60 if D.tall else 10,1290 if D.tall else 2150,1290 if D.tall else 1230,tilt=11); D.decor(*(((-560,900),(580,920)) if D.tall else ((-1420,-560),(1420,560))))
@pic('who somebody was or is: his name, his work, for whom, from where','a cardboard file is open: a photo on a clip, a printed name, two lines written by hand, a wax-red seal',least=3.4,half=(740,900),wide=(1050,760),group='qof',snd=(('role','writing-pen-write',.05,-5.),('seal','book-place',.10,-4.)),name=('MAGACA',16),role=('shaqaale',18),of=('dawladda',22),seal=('RASMI',10),photo=('nin',8))
def faylka(D,p):
    L=D.L; X,Y=D.loc(0,0); fo=folder(1320,1560,x=X-10,y=Y-10,rot=3.,col=L.kraft); D.add(fo); w,h=1140,1400; N=sheet(w,h,L.paper,q=1.35,seed=63,age=.5,wave=2.4,x=X+20,y=Y+20,rot=1.4); N.z=6.; ph=p.o['photo']; pw=430 if ph!='maya' else 0; x0=120 if not pw else 600; ink=L.ink
    N.draw(lambda cv:(text(cv,p.o['name'].upper(),'playfair-display-700',fit(p.o['name'].upper(),'playfair-display-700',118,w-x0-70,.03),x0,330,fill(ink,.95),'l',.03),cv.drawLine(x0,366,w-80,366,stroke(ink,2.4,.7)),[cv.drawLine(90,y_,w-90,y_,stroke(ink,1.5,.28)) for y_ in range(820,1330,92)]),N.A); D.add(N); t1=p.T('role',.25); t2=max(t1+.6,p.T('of',.50)); A=D.write(N,p.o['role'],x0,520,140,t1,w-x0-80); B=D.write(N,p.o['of'],100,960,155,t2,w-200); ts=max(t2+B.d+.1,min(p.hi+.1,p.T('seal',.80))); se=Print(N,(w-430,1060,320,320),seal_art(p.o['seal'].upper(),320),ts,.05,L.a,.9,seed=9); Page(N,A,B,se); D.pen(N,[A,B])
    if pw: po=portrait(hat=ph=='koofi'); po.x,po.y=N.at(320,400); po.rot=N.rot-4; po.z=9.; D.add(po); cl=clipwire(0,0,-5); cl.x,cl.y=N.at(300,112); cl.z=14.; D.add(cl)
    hd=handle(320,1.6); D.add(hd); hx,hy=N.at(w-270,1220)
    def grip(t): a_=smooth((t-ts+.62)/.60); b_=smooth((t-ts-.16)/.62); e=(1-a_)+b_; hd.on=0<a_ and b_<1; hd.x,hd.y=hx+e*1500,hy+e*420; hd.z=8+e*260; hd.sc=1+.35*e
    D.tick(grip); D.view(0,0,-20,1360 if D.tall else 2000,1640 if D.tall else 1480,tilt=13); D.decor(*(((-820,-1030),(820,1060)) if D.tall else ((-1220,420),(1220,-420))))
@pic('news, a thing that happened, a year of history, what everybody talked about','an old newspaper slides under the lamp, its headline is underlined by hand',least=3.2,half=(780,980),wide=(1150,720),group='warqad',snd=(('head','foley-paper-slide',-.4,-4.),('word','writing-pen-write',.05,-7.)),name=('WARGEYSKA',16),date=('1912',18),head=('Wixii dhacay habeenkaas',44),word=('',16),photo=('markab',8))
def wargeys(D,p):
    L=D.L; X,Y=D.loc(0,0); w,h=(1440,1800) if D.tall else (2050,1330); N=sheet(w,h,'#E9DFC8',x=X,y=Y,rot=-2.2,q=1.25,seed=33,age=.85,wave=4.); ink='#1C1712'; f='playfair-display-700'; cw=w-180
    ln=wrap(p.o['head'],f,150 if D.tall else 165,cw); z=150 if D.tall else 165
    while len(ln)>(3 if D.tall else 2): z*=.93; ln=wrap(p.o['head'],f,z,cw)
    y1=420+len(ln)*z*1.05; r=np.random.RandomState(3); pos=[]
    def col_(cv,x,y,ww,n):
        for i in range(n):
            u=ww*(1 if (i+1)%7 else .55+.3*r.rand()); xx=x
            while xx<x+u-8: b=min(x+u-xx,18+54*r.rand()); cv.drawRRect(rr(xx,y+i*19,b,8,3),fill(ink,.50)); xx+=b+8
    def f_(cv):
        text(cv,p.o['name'],f,fit(p.o['name'],f,170,cw-120,.02),w/2,190,fill(ink,.95),'c',.02); [cv.drawLine(90,y,w-90,y,stroke(ink,s,.8)) for y,s in ((232,5),(242,1.6),(300,1.6))]; text(cv,p.o['date'],'newsreader-500',44,100,284,fill(ink,.9),'l'); text(cv,'LAMBARKA 1','newsreader-500',38,w-100,284,fill(ink,.8),'r')
        for i,q in enumerate(ln): yy=420+i*z*1.05; text(cv,q,f,z,w/2,yy,fill(ink,.96),'c'); pos.append((q,yy))
        pw,ph=(w-180,560) if D.tall else (w*.44,h-y1-90); px,py=90,y1-20; _press(cv,p.o['photo'],px,py,pw,ph,ink)
        if D.tall: [col_(cv,90+i*(cw+30)/3,py+ph+40,(cw-60)/3,int((h-py-ph-110)/19)) for i in range(3)]
        else: [col_(cv,px+pw+50+i*(w-px-pw-50-60)/2,py,(w-px-pw-50-90)/2-20,int((h-py-90)/19)) for i in range(2)]
    N.draw(f_,N.A); D.add(N); wd=p.o['word'] or max(p.o['head'].split(),key=len); t1=p.T('word',.55) if p.o['word'] else p.t0+.55*(p.end-p.t0); q=next(((a,b) for a,b in pos if norm(wd) in norm(a)),pos[-1]); fw=tw(q[0],f,z); i=q[0].lower().find(wd.lower()); i=max(0,i); a=w/2-fw/2+(tw(q[0][:i],f,z) if i else 0.); b=a+tw(q[0][i:i+len(wd)],f,z); I=[Ink(N,[np.c_[np.linspace(a-14,b+18,40),q[1]+z*.17+6*np.sin(np.linspace(0,5,40))]],t1,.45,w=15,col=L.a),Ink(N,[np.c_[np.linspace(b+10,a+6,40),q[1]+z*.26+5*np.sin(np.linspace(1,6,40))]],t1+.42,.35,w=12,col=L.a)]; Page(N,*I); D.pen(N,I); p.t0>0 and D.slide(N,p.t0+.05,1500 if D.r.rand()<.5 else -1500,260,1.2)
    D.view(0,0,-40 if D.tall else 0,1420 if D.tall else 2050,1560 if D.tall else 1230,tilt=12); (p.end-t1>1.2 and p.end-p.t0>4.2) and D.view(t1-1.2,0,(y1+300 if D.tall else y1+120)-h/2-(280 if D.tall else 200),1180 if D.tall else 1650,1150 if D.tall else 960,tilt=14); D.decor(*(((-930,1080),(900,-1150)) if D.tall else ((-1330,-560),(1330,560))))
def _press(cv,k,x,y,w,h,ink):
    """a printed picture in dots: markab, magaalo, buuro, dad, lacag"""
    n=9.; W_,H_=int(w/n*4),int(h/n*4); a=np.zeros((H_,W_,4),np.uint8); a[...,3]=255; s,c=on(a); c.scale(W_/w,H_/h); c.drawRect(skia.Rect.MakeWH(w,h),skia.Paint(Shader=lin((0,0),(0,h),['#B9B9B9','#F4F4F4','#8C8C8C'],[0,.62,1]))); r=np.random.RandomState(7)
    if k=='magaalo':
        for j,(al,hh) in enumerate((('#8A8A8A',.62),('#4A4A4A',.48),('#161616',.34))):
            xx=-20.
            while xx<w: b=50+90*r.rand(); q=h*(hh*(.55+.6*r.rand())); c.drawRect(skia.Rect.MakeXYWH(xx,h-q,b,q+4),fill(al)); [c.drawRect(skia.Rect.MakeXYWH(xx+10+20*u,h-q+14+26*v,9,13),fill('#EDEDED',.75)) for u in range(int(b/22)) for v in range(int(q/34)) if r.rand()<.45 and j==2]; xx+=b+4
    elif k=='buuro': [c.drawPath(poly([(0,h)]+[(w*i/16,h-h*(.2+.18*j+.42*(1-j*.25)*abs(math.sin(i*.8+j*2.1))*(.6+.5*r.rand()))) for i in range(17)]+[(w,h)],True),fill(('#A5A5A5','#6C6C6C','#1E1E1E')[2-j])) for j in (2,1,0)]
    elif k=='dad':
        for j in range(3):
            for i in range(9): xx=w*(i+.5+(j%2)*.5)/9; yy=h*(.62+.17*j); s_=h*(.13+.02*j); c.drawCircle(xx,yy-s_*.9,s_*.42,fill(('#8D8D8D','#565656','#1B1B1B')[j])); c.drawRRect(rr(xx-s_*.62,yy-s_*.42,s_*1.24,h,s_*.5),fill(('#8D8D8D','#565656','#1B1B1B')[j]))
    elif k=='lacag':
        for i in range(26): xx,yy,s_=w*r.rand(),h*(.35+.62*r.rand()),h*(.10+.05*r.rand()); c.drawCircle(xx+5,yy+7,s_,fill('#3A3A3A',.7)); c.drawCircle(xx,yy,s_,fill('#E4E4E4')); c.drawCircle(xx,yy,s_*.78,stroke('#4A4A4A',5)); text(c,'$','playfair-display-700',s_*1.2,xx,yy+s_*.42,fill('#2A2A2A'),'c')
    else:
        c.drawRect(skia.Rect.MakeXYWH(0,h*.70,w,h*.3),fill('#6E6E6E')); [c.drawRRect(rr(w*r.rand(),h*(.72+.27*r.rand()),60+90*r.rand(),4,2),fill('#E9E9E9',.6)) for _ in range(60)]; X,Y_,L_=w*.12,h*.74,w*.74; q=skia.Path(); q.moveTo(X,Y_-h*.13); q.lineTo(X+L_*.97,Y_-h*.16); q.quadTo(X+L_*.955,Y_-h*.04,X+L_*.93,Y_+h*.02); q.lineTo(X+L_*.05,Y_+h*.02); q.close(); c.drawPath(q,fill('#141414')); c.drawRect(skia.Rect.MakeXYWH(X+L_*.17,Y_-h*.22,L_*.58,h*.075),fill('#E2E2E2')); c.drawRect(skia.Rect.MakeXYWH(X+L_*.24,Y_-h*.27,L_*.42,h*.055),fill('#C9C9C9')); [c.drawCircle(X+L_*(.20+.022*i),Y_-h*.185,3.2,fill('#2E2E2E')) for i in range(25)]
        for i in range(4): xx=X+L_*(.29+.105*i); c.drawPath(poly([(xx,Y_-h*.26),(xx-h*.02,Y_-h*.50),(xx+h*.055,Y_-h*.50),(xx+h*.07,Y_-h*.26)],True),fill('#3B3B3B')); [c.drawCircle(xx-h*.05-j*h*.07,Y_-h*(.55+.03*j+.02*r.rand()),h*(.035+.014*j),fill('#7D7D7D',.55)) for j in range(6)]
    s.flushAndSubmit(); g=cv2.resize(cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2GRAY),(max(1,int(w/n)),max(1,int(h/n))),interpolation=cv2.INTER_AREA).astype(np.float32)/255; cv.save(); cv.clipRect(skia.Rect.MakeXYWH(x,y,w,h),True); cv.drawRect(skia.Rect.MakeXYWH(x,y,w,h),fill('#D8CDB4')); P_=skia.Path()
    for j in range(g.shape[0]):
        for i in range(g.shape[1]): R=n*.74*math.sqrt(max(0.,1-g[j,i])); R>.6 and P_.addCircle(x+(i+.5+(j%2)*.5)*n,y+(j+.5)*n,R)
    cv.drawPath(P_,fill(ink,.86)); cv.restore(); cv.drawRect(skia.Rect.MakeXYWH(x,y,w,h),stroke(ink,2,.7))
@pic('a message, a promise, a secret, something somebody wrote to you, an invitation','an envelope with a wax seal; the letter comes out and its lines are written by hand',least=3.4,half=(700,980),wide=(1050,760),group='warqad',snd=(('lines','writing-pen-write',.05,-5.),),lines=(['Waan ku ballan','qaadayaa'],(22,1,3)),to=('Adiga',16),seal=('F',2))
def warqad(D,p):
    L=D.L; X,Y=D.loc(0,0); V=p.o['lines']; T=p.Ts('lines',.20,.70); w,h=1240,860; ey=Y+(430 if D.tall else 330); ex=X-(0 if D.tall else 260); E=Thing(w,h,1.3,x=ex,y=ey,rot=-3.); C,H_=tex.paper(w,h,1.3,'#D9C49C',8,.5,2.); m=E.solid(rrpath(3,3,w-6,h-6,10),5,2,'bevel',tex=C,rough=.84); E.H+=H_*(m>127)
    E.draw(lambda cv:([cv.drawPath(poly([(6,6),(w/2,h*.56),(w-6,6)]),stroke('#8E7447',3,.55)),cv.drawPath(poly([(6,h-6),(w*.42,h*.48)]),stroke('#8E7447',2.4,.5)),cv.drawPath(poly([(w-6,h-6),(w*.58,h*.48)]),stroke('#8E7447',2.4,.5))]),E.A); wl,hl=1080,(720 if len(V)<3 else 860); ly=ey-h/2-hl/2+(150 if D.tall else 230); N=sheet(wl,hl,L.paper,x=ex+20,y=ly,rot=-1.5,q=1.5,seed=71,age=.25,wave=2.6); N.z=2.; D.add(N); D.add(E); z=170 if len(V)<3 else 150; I=[D.write(N,q,90,(230 if len(V)>1 else 330)+i*(z*1.22),z,t,wl-170,wd=13.) for i,(q,t) in enumerate(zip(V,T))]; Page(N,*I); D.pen(N,I); t0=p.t0+.25 if p.t0>0 else -1.; D.tick(lambda t:setattr(N,'y',ly+(hl*.86)*(1-ENTER(clamp((t-t0)/1.1)))))
    A=D.write(E,p.o['to'],w*.52,h*.86,130,max(p.t0+.4,T[0]-.9) if p.t0>0 else .2,w*.42,col='#3A2A1E'); Page(E,A); s=turned(230,[(0,24),(70,24),(84,20),(92,25),(104,22),(114,6)],2.,L.a,.34,0.,.5); q=tpath(p.o['seal'].upper(),'playfair-display-700',118,115,157,'c'); s.solid(q,-6,3,'pit',col=cmix(L.a,'#000000',.25),rough=.4); s.x,s.y=E.at(w/2,h*.55); s.z=7.; s.rot=-9; D.add(s); D.view(0,0 if D.tall else -40,-10 if D.tall else -60,1330 if D.tall else 1900,1640 if D.tall else 1420,tilt=14); D.decor(*(((-760,-930),(780,1080)) if D.tall else ((1050,-260),(-1230,-470),(980,560))))
@pic('a plan, something that is designed or built, how a thing is made, a system','a blueprint draws itself in white lines on blue paper, words are written beside its parts',least=3.8,half=(900,1000),wide=(1250,760),group='safar',snd=(('*','writing-marker-write',-.2,-9.),('parts','writing-pen-write',.05,-7.)),title=('QORSHE',14),parts=(['bilow','dhexda','guul'],(14,0,4)),kind=('guri',7))
def naqshad(D,p):
    L=D.L; X,Y=D.loc(0,0); w,h=(1480,1960) if D.tall else (2350,1450); B=sheet(w,h,F_blue(D),q=1.15,seed=81,age=.55,wave=3.,x=X,y=Y,rot=-1.4); n=tex.fb(B.ph,B.pw,sc=7,oc=5,seed=8); B.C=np.clip(B.C.astype(np.float32)*(.80+.42*n)[...,None],0,255).astype(np.uint8); wh='#EAF4FF'
    def f(cv): [cv.drawLine(x,60,x,h-60,stroke('#9CC4EC',1.,.16)) for x in range(60,w,64)]; [cv.drawLine(60,y,w-60,y,stroke('#9CC4EC',1.,.16)) for y in range(60,h,64)]; [cv.drawRect(skia.Rect.MakeLTRB(i,i,w-i,h-i),stroke('#D8E9FA',s,.8)) for i,s in ((54,3.2),(66,1.2))]; cv.drawRect(skia.Rect.MakeLTRB(w-690,h-250,w-66,h-66),stroke('#D8E9FA',2.2,.85)); text(cv,p.o['title'].upper(),'playfair-display-700',fit(p.o['title'].upper(),'playfair-display-700',84,540,.10),w-378,h-132,fill(wh,.95),'c',.10)
    B.draw(f,B.A); B.z=2.; t0=(p.t0+.75) if p.t0>0 else .1; du=max(1.3,min(2.4,(p.b-p.a)*.55)); sg=lambda a,b:np.array([np.linspace(a[0],b[0],24),np.linspace(a[1],b[1],24)]).T; bx=lambda x,y,ww,hh:np.vstack([sg((x,y),(x+ww,y)),sg((x+ww,y),(x+ww,y+hh)),sg((x+ww,y+hh),(x,y+hh)),sg((x,y+hh),(x,y))]); cx,cy=w/2,h*(.45 if D.tall else .44); at=[]; S_=[]
    if p.o['kind']=='markab':
        L_=w*.80; x0,x1=cx-L_/2,cx+L_/2; hull=np.array(smoothway([(x0,cy-20),(x0+L_*.03,cy+90),(x0+L_*.07,cy+150),(x0+L_*.5,cy+158),(x1-L_*.06,cy+150),(x1-L_*.015,cy+30),(x1,cy-40)],120)); S_=[[hull,sg((x0,cy-20),(x1,cy-40))],[sg((x0+L_*.16,cy-26),(x0+L_*.18,cy-120)),sg((x0+L_*.18,cy-120),(x0+L_*.76,cy-130)),sg((x0+L_*.76,cy-130),(x0+L_*.78,cy-34))],[bx(x0+L_*(.28+i*.115),cy-330,56,200) for i in range(4)],[np.c_[x0+L_*(.12+i*.035)+9*np.cos(np.linspace(0,6.6,12)),cy+40+9*np.sin(np.linspace(0,6.6,12))] for i in range(22)],[sg((x0-60,cy+100),(x1+60,cy+100))]]; at=[(x0+L_*.10,cy+330),(x0+L_*.50,cy+430),(x0+L_*.72,cy-430),(x0+L_*.08,cy-430)]
    else:
        ww,hh=(1130,1050) if D.tall else (1500,820); x0,y0=cx-ww/2,cy-hh/2; T_=22
        S_=[[bx(x0,y0,ww,hh),bx(x0+T_,y0+T_,ww-2*T_,hh-2*T_)],[sg((x0+ww*.42,y0),(x0+ww*.42,y0+hh*.58)),sg((x0,y0+hh*.58),(x0+ww*.30,y0+hh*.58)),sg((x0+ww*.42,y0+hh*.58),(x0+ww,y0+hh*.58)),sg((x0+ww*.70,y0+hh*.58),(x0+ww*.70,y0+hh))],[np.c_[x0+ww*.30+ww*.12*np.sin(np.linspace(0,1.57,18)),y0+hh*.58+ww*.12*(1-np.cos(np.linspace(0,1.57,18)))-0],np.c_[x0+ww*.52+ww*.11*np.cos(np.linspace(0,1.57,18)),y0+hh-ww*.11*np.sin(np.linspace(0,1.57,18))]],[bx(x0+ww*.06,y0+hh*.08,ww*.16,hh*.20),bx(x0+ww*.50,y0+hh*.10,ww*.30,hh*.14),bx(x0+ww*.86,y0+hh*.70,ww*.08,hh*.18)]+[sg((x0+ww*(.45+.03*i),y0+hh*.62),(x0+ww*(.45+.03*i),y0+hh*.78)) for i in range(8)],[sg((x0,y0-70),(x0+ww,y0-70)),sg((x0,y0-90),(x0,y0-50)),sg((x0+ww,y0-90),(x0+ww,y0-50)),sg((x0-70,y0),(x0-70,y0+hh))]]; at=[(x0+ww*.04,y0+hh*.47),(x0+ww*.47,y0+hh*.45),(x0+ww*.04,y0+hh*.84),(x0+ww*.73,y0+hh*.95)]
    J=[Ink(B,q,t0+du*(.0,.28,.5,.62,.8)[i],du*(.5,.4,.35,.4,.25)[i],w=(8.,7.,5.5,4.6,4.)[i],col=wh,nib=.85,wet=0,gap=.03) for i,q in enumerate(S_)]; V=p.o['parts']; T=p.Ts('parts',.30,.80) if V else []; W_=[D.write(B,q,*at[i],150,max(t,t0+.5),w*.36,col=wh,wd=13.) for i,(q,t) in enumerate(zip(V,T))]; Page(B,*J,*W_); W_ and D.pen(B,W_); D.add(B)
    for u,v in ((60,70),(w-60,60),(70,h-60),(w-65,h-65)): q=turned(150,[(0,46),(30,46),(44,40),(66,34),(72,20)],1.8,GOLD,.2,1.); q.x,q.y=B.at(u,v); D.add(q)
    D.view(0,0,-90 if D.tall else -30,1420 if D.tall else 2100,1560 if D.tall else 1230,tilt=12); D.decor(*(((-1050,1180),(1050,-1180)) if D.tall else ((-1430,640),(1430,-640))))
def F_blue(D): return '#1D4A86' if not D.F.two else cmix(tint_('#1D4A86',D.F.two[0],.85),'#1D4A86',.25)
# ================================================================ the sea at night, seen from above
def sea_(F,R,k):
    p=R[0]
    def mk():
        S=Place(F,Water('#0A2A4A',amp=.62,seed=3,flow=lambda t:(0.,0.) if p.o['ship']=='maya' else (0.,-120.*t) if F.tall else (120.*t,0.)),him=False); S.hmax=430.; S.follow=0.; S.dof=1.; S.air=0.; S.near=lambda t:[]
        def lit(t): S.lamps=[dict(far=1,at=(-.62,-.42,.62),col=lig('#9CC6F8',1.15),size=.09)]+list(S.near(t)); S.env=(lig('#24507E',.30),lig('#0A1A30',.05),[dict(d=(-.42,-.50,.80),w=.30,h=.30,soft=.55,col=lig('#7FB2F0',.55)),dict(d=(.5,.35,.75),w=.5,h=.4,soft=.6,col=lig('#1C3E70',.35))])
        S.lit=lit; p.R['fn'](S,p); return S
    mk.him=False; mk.far=False; mk.back=1.35; mk.y=lambda t:1690. if F.tall else 1000.; return mk
@pic('a journey over the sea, a ship, migration, danger, the open sea, cold','a ship with lit windows on the dark sea, seen from above; with ice: an iceberg comes; the word lies on the water',least=3.4,group='safar',alone=True,place=sea_,wet=(((540,1990),(540,1990)),1.4),snd=lambda S,p,e,F:S.bed('sea',p.t0,p.end,db=-3.),ship=('markab',7),word=('',10),ice=('maya',4))
def badda(S,p):
    from studio.sea import liner,Wake,berg,floe,ice_letters,lifeboat
    F=S.film; tall=F.tall; T=p.end-p.t0; k=1. if tall else .86; n=[]
    if p.o['ship']=='doon':
        for i,(x,y,ro,cr) in enumerate(((0,0,-90,None),(620,-520,-78,None),(-560,560,-98,None)) if tall else ((0,0,0,None),(-760,-330,10,None),(700,380,-8,None))): b=lifeboat(3+i*4,x=x*k,y=y*k,rot=ro); n.append((b,x*k,y*k)); S.add(b)
        def f(t):
            for b,x,y in n: b.y=y-(14*(t-p.t0) if tall else 9*math.sin(t*.6+x)); b.x=x+(9*math.sin(t*.6+x) if tall else 14*(t-p.t0))
        S.ticks.append(f); S.near=lambda t:[dict(at=(b.x,b.y,300),col=lig('#FFC68A',1.1),size=.6,reach=330.) for b,_,_ in n]
    elif p.o['ship']!='maya':
        sh=liner(1500.*k,x=(-60 if p.o['ice']=='haa' else 0) if tall else 0,y=0 if tall or p.o['ice']!='haa' else 120,rot=-90. if tall else 0.); wk=Wake(sh,150.,k=.95); S.add(wk.t,sh); S.ticks.append(wk.tick); from studio.sea import turn as turn_; S.near=lambda t:[dict(at=(*turn_(sh,x,y),150),col=lig('#FFB45E',.8),size=.6,reach=95.) for x,y in sh.lights]
    if p.o['ice']=='haa':
        un,ic=berg(1500,1400,x=760*k if tall else 900,y=-900 if tall else -640,rot=24.); S.add(un,ic); r=np.random.RandomState(5); fl=[floe(14+40*r.rand()**2,i) for i in range(18)]
        for f_ in fl: f_.x,f_.y,f_.rot,f_.z=(r.rand()-.3)*2200,-2100+3300*r.rand(),r.rand()*360,16.; f_.y0,f_.x0=f_.y,f_.x; S.add(f_)
        def g(t):
            d=150*(t-p.t0)
            if tall: un.y=ic.y=-1500+d
            else: un.x=ic.x=1750-d
            for f_ in fl: f_.y=f_.y0+(d if tall else 0); f_.x=f_.x0-(0 if tall else d)
        S.ticks.append(g); g(p.t0)
    if p.o['word']: x,y=(-60,-1150) if tall else (0,-430); S.hmax=430.; z=min(330.,1500/max(1,len(p.o['word']))); a,b=ice_letters(p.o['word'],z,x if tall else x-0,y if p.o['ship']!='maya' else 0,p.T('word',.35),.8); S.add(a,b)
    y0=(-260 if tall else -150) if p.o['word'] and p.o['ship']!='maya' else -40; S.way=Way(Cam(120,y0+160,(.70 if tall else .72),14,-5),(p.t0-.2,T+1.4,Cam(-40,y0-60,(.80 if tall else .82),20,3)))
# ================================================================ he is in the picture
@pic('who speaks: his name and what he does; a person who is introduced','he in the frame (or on the phone) on the desk, under it an enamel plate with his name, a line in ink',him=True,group='isaga',snd=(('name','foley-wood-touch',.1,-5.),),name=('Magaca',16),role=('',24))
def isaga(D,p):
    L=D.L; S=D.S; t0=p.T('name',.3); y0=1250 if D.tall else 800; n=nameplate(p.o['name'].upper(),1080 if D.tall else 1300,330,col=L.b,metal=L.metal,x=0,y=y0,rot=-1.5); D.add(n); x,y=n.x,n.y
    def f(t): k=ENTER(clamp((t-t0+.25)/.9)); n.on=k>0; n.x,n.y=x,y+(1-k)*900
    D.tick(f)
    if p.o['role']: N=sheet(860,220,L.paper,x=40,y=y0+290,rot=2.,q=1.6,seed=91,age=.5,wave=2.6); N.z=2.; D.add(N); A=D.write(N,p.o['role'],430,142,122,max(p.T('role',.55),t0+.5),780,align='c'); Page(N,A); D.pen(N,[A],away=PENAWAY)
    c=Cam(0,560,.72,10,-1.5) if D.tall else Cam(0,300,.64,9,-1.); S.zoom=lambda t:smooth((t-p.t0-.3)/.8)*(1-smooth((t-p.end+.3)/.8)); S.near_=(1.10,.40); D.legs.append((D.leave,2.0,c)); D.first=False; D.ys['isaga']=1215. if D.tall else 905.
@pic('call to action: follow, like, comment, share, write to me','he in the frame, under it plates of enamel and brass that go down on the word',him=True,group='isaga',snd=(('buttons','click-tap-medium',.18,-2.),),buttons=(['FOLLOW'],(12,1,3)))
def raac(D,p):
    L=D.L; S=D.S; B_=p.o['buttons']; T=p.Ts('buttons',.35,.8); n=len(B_)
    for i,(q,t) in enumerate(zip(B_,T)):
        x,y=((0,1200+i*270) if n>1 else (0,1240)) if D.tall else ((i-(n-1)/2)*700,790); w_=min(960 if n==1 or D.tall else 660,340+92*len(q)); a,b=nameplate(q.upper(),w_,240,col=L.b,metal=L.metal,x=x,y=y,rot=-1.),nameplate(q.upper(),w_,240,col=L.a,metal=L.metal,x=x,y=y,rot=-1.); D.add(a); D.add(b)
        def f(t,a=a,b=b,t0=t): pr=math.sin(math.pi*clamp((t-t0)/.36)); a.on=t<t0+.18; b.on=not a.on; a.sc=b.sc=1-.04*pr
        D.tick(f)
    c=Cam(0,450+92*n,.72-.035*n,10,-1.5) if D.tall else Cam(0,250,.66,9,-1.); S.zoom=lambda t:smooth((t-p.t0-.3)/.8)*(1-smooth((t-p.end+.3)/.8)); S.near_=(1.10,.40); D.legs.append((D.leave,2.0,c)); D.first=False; D.ys['raac']=1240.-60*n if D.tall else 905.
