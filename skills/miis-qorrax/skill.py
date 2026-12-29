"""Miis Qorrax: light oak boards in the morning sun, palm shadows, kraft paper, gold and a little pink. A business that is run from a table."""
from studio.desk import *
from studio.skill import Skill
SK=Skill('miis-qorrax','Miis Qorrax','2.5D',('hanken-grotesk-700','playfair-display-500i'),'gold',accent='#F2C35B',run=4,rs=1.,
  look='light oak boards in the morning sun, moving palm shadows, kraft paper, gold, a little pink and leaf green; everything is seen from above',
  good='online business, selling, money, a shop, a product, advice for work',second=('#D9795B', '#1F5E5B'),colours='the pink (awning, watch strap, pen, labels) and the leaf green (button, floor of the maze, tick) take your colours; boards, sun, gold and kraft stay',place=place)
pic=SK.pic; PINK,GREEN,INK,KRAFT='#E3A59C','#4C6A40','#3A2A1E','#C99F70'
def table(F,at,r):
    S=Place(F,slats(),phone(F.W,F.H,rim='#D8BFA2',rough=.40,coat=.10,gloss=.25) if not F.faceless else False,sun=(-.62,-.50,.66),light=2.0); S.look=dict(vig=.16,bl=.035); S.air=.40; S.glow=1.13; S.hmax=300.; lv=[]
    for i,(x,y) in enumerate(at):
        q=(((-1200,1120,52,1800),(1170,-1530,214,1700)),((-1200,900,22,2000),(940,-150,262,1300)),((1200,1350,300,1900),(900,-700,262,1500)),((-1500,900,30,1900),(1250,-1100,205,1600)))[(i+r.randint(4))%4]; lv+=[(x+a,y+b,d,l) for a,b,d,l in q]
    S.gobo=Palms(*lv,soft=7,dark=.84); L=Look(paper='#F6E9D6',ink=INK,kraft=KRAFT,a=F.tint(PINK,0),b=F.tint(GREEN,1),good=F.tint(GREEN,1),bad='#B9503F',decor=(leafy_,cup_,parcel_,earring_,glasses_)); L.pencol=cmix(L.a,'#000000',.06); L.S=S; return L
GOODS=dict(saacad='a watch',koob='a cup of coffee',ookiyaale='glasses',kareem='a jar of cream',hilqado='earrings',xirmo='a parcel',geed='a plant',kaadh='a bank card')
def good(k,L,w=360,h=330):
    q=dict(w=w,h=h); z=min(w/360,h/330)
    if k=='saacad': wd=watch(330,1.6,x=0,y=0); hh=[watch_hand(88,8),watch_hand(122,6)]; hh[0].rot,hh[1].rot=-60.,30.; [setattr(o,'z',22+i*3) for i,o in enumerate(hh)]; return photo([strap(980,170,L.a),wd,*hh],'#F1E3D0',zoom=.52*z,roll=-14,**q)
    if k=='koob': return photo(list(cup(330,'#F6EFE4','#3A1D0E',GOLD,1.6,x=0,y=0,rot=30)),'#BFC9A8',zoom=.50*z,**q)
    if k=='ookiyaale': return photo([spectacles(620,GOLD,2.,x=0,y=0,rot=-12)],cmix(L.a,'#FFFFFF',.35),zoom=.50*z,**q)
    if k=='kareem': return photo(list(bottle(320,'#A9683C',GOLD)),'#E5CFA9',zoom=.60*z,**q)
    if k=='hilqado': return photo([earring(300,x=-150,y=0,rot=8),earring(300,x=165,y=10,rot=-10)],'#D9C9B4',zoom=.50*z,**q)
    if k=='xirmo': return photo([parcel(470,370,130,x=0,y=0,rot=-10)],'#CBD5CF',zoom=.52*z,**q)
    if k=='geed': return photo([*pot(430,x=0,y=0),leafy(560,x=0,y=0,rot=30)],'#E9DDC8',zoom=.52*z,**q)
    return photo([minicard(0,x=0,y=0,rot=-12.)],'#EADFCB',zoom=.55*z,**q)
def goods_(D,V):
    if any(k not in GOODS for k in V): D.F.warn.append('%s: a thing of the shop is one of %s'%(D.p.n,', '.join(GOODS)))
    return [k if k in GOODS else 'xirmo' for k in V]
SK.more='GOODS for "goods": '+', '.join('%s %s'%q for q in GOODS.items())
def two(s,c='|'):
    a=[x.strip() for x in str(s).split(c)]; return a[0],(a[1] if len(a)>1 else '')
PENAWAY=((215,300,150),(900,380,330))
# ================================================================ money
@pic('money that is put in and grows, a small beginning, patience, learning that bears fruit, profit','a coin is planted in a pot, a plant with coins grows out of it, a paper label',least=2.8,half=(700,980),wide=(1050,640),group='lacag',snd=(('word','money-coin-drop',.55,-9.),('word','foley-paper-touch',.0,-7.)),word=('lacag',14),money=('yes',3),amount=('$',2))
def geed(D,p):
    L=D.L; px,py=D.loc(*((-20,-330) if D.tall else (-430,-10))); t0=min(p.T('word',.18),p.t0+1.35); gr=max(t0+.55,min(p.hi-1.2,p.a+.50*(p.b-p.a))); S=D.S; sa,po=pot(640,x=px,y=py); D.add(sa,po)
    if p.o['money']!='no': co=coin(196,p.o['amount'] or '$',x=px-4,y=py+14); co.H+=np.linspace(-26,26,co.pw)[None].astype(np.float32); co.sink=True; D.add(co); D.tick(lambda t:(setattr(co,'on',t>=t0),setattr(co,'z',po.top+10-13*smooth((t-t0-.06)/.42)))); toss(S,coin(196,p.o['amount'] or '$'),t0,px-4,py+14,po.top+24,floor=po.top)
    w_=max(560,min(900,300+62*len(p.o['word']))); T=Tag(w_,262,L.paper,x=px+(110 if D.tall else 860),y=py+(650 if D.tall else 60),rot=-7 if D.tall else 5); D.add(T); D.add(cord([T.at(*T.hole),(px-250,py+500),(px-300,py+300),(px-262,py+190)] if D.tall else [T.at(*T.hole),(px+430,py+170),(px+350,py+130),(px+292,py+70)],5.,'#B98C5C',z=8.)); A=D.write(T,p.o['word'],158,172,142,t0+.25,w_-230,wd=11.); Page(T,A); D.pen(T,[A],away=PENAWAY)
    pl=Plant(S,px,py,po.top,gr,max(.9,min(1.6,p.end-gr-.5))); p.o['money']!='no' and pl.coins([gr+.55+i*.10 for i in range(8)],p.o['amount'] or '$',d=158); D.view(0,*((40,-40,1120,1330) if D.tall else (60,0,2050,1080)),tilt=15); D.decor(*(((-600,860),(640,-1050)) if D.tall else ((1250,-560),(-1480,470))))
@pic('money that is counted, earned, saved, paid; a price; a salary','coins fall into rows, a label with the amount',least=2.8,half=(620,900),wide=(1000,720),group='lacag',snd=(('amount','money-coin-stack',.0,-6.),),amount=('$1,000',10),word=('',16),sym=('$',2))
def lacag(D,p):
    L=D.L; X,Y=D.loc(0,-260 if D.tall else -40); t0=p.t0+1.0; t1=p.T('amount',.45); r=D.r; n=4 if D.tall else 6; rows=3; k=0; tot=n*rows
    for j in range(rows):
        for i in range(n):
            x,y=X+(i-(n-1)/2)*258+(r.rand()-.5)*14,Y+(j-1)*262+(r.rand()-.5)*14; c=coin(226,p.o['sym'] or '$',L.metal,2.2); c.rot=(r.rand()-.5)*50; ti=t0+(min(p.hi,t1+.9)-t0)*k/tot; toss(D.S,c,ti,x,y,0.,d=.42,high=620,come=(160.,-240.),turns=.8,stay=True)
            if r.rand()<.55: c2=coin(226,p.o['sym'] or '$',L.metal,2.2); c2.rot=(r.rand()-.5)*60; toss(D.S,c2,ti+.55,x+12,y-10,13.,d=.42,high=620,come=(160.,-240.),turns=.8,stay=True)
            k+=1
    w_=max(620,min(1050,300+78*len(p.o['amount']))); T=Tag(w_,290,L.paper,x=X+(40 if D.tall else 60),y=Y+(690 if D.tall else 640),rot=-5); D.add(T); I=[D.write(T,p.o['amount'],165,196,170,t1,w_-240,wd=13.)]; Page(T,*I); D.pen(T,I,away=PENAWAY)
    if p.o['word']: D.tag(p.o['word'],X-(120 if D.tall else 640),Y-(640 if D.tall else 600),p.t0+.9,rot=4)
    D.view(0,0,-140 if D.tall else 20,1180 if D.tall else 1900,1560 if D.tall else 1350,tilt=14); D.decor(*(((-650,900),(660,-1180)) if D.tall else ((-1350,470),(1330,-500))))
@pic('results that are compared: months, days, before and now, sales that rise or fall','rows of gold coins grow, each longer than the one before; a paper strip and a number at every row',least=3.4,half=(640,900),wide=(1050,640),group='lacag',snd=(('values','money-coin-drop',.10,-7.),),labels=(['Jan','Feb','Mar'],(10,2,4)),values=(['$200','$450','$900'],(8,2,4)),sym=('$',2))
def dakhli(D,p):
    L=D.L; V=p.o['values']; B=p.o['labels']; n=min(len(V),len(B)); V,B=V[:n],B[:n]; T=p.Ts('values',.12,.72); nu=[float(re.sub(r'[^\d.]','',v) or i+1) for i,v in enumerate(V)]; mx=max(nu); r=D.r; X,Y=D.loc(0,0); gx={2:470,3:370,4:290}[n]*(1. if D.tall else 1.32); d={2:300,3:270,4:226}[n]*(1. if D.tall else .92); H_=1080 if D.tall else 640; st=d*.36; N=max(2,int((H_-d)/st)+1); K=[max(1,int(round(N*v/mx))) for v in nu]; y0=Y+H_/2+(-40 if D.tall else -60)
    for i in range(n):
        x=X+(i-(n-1)/2)*gx; pace=min(.10,.85/K[i])
        for j in range(K[i]): c=coin(d,p.o['sym'] or '$',L.metal,2.); c.rot=(r.rand()-.5)*50; toss(D.S,c,T[i]+.05+j*pace,x+(r.rand()-.5)*14,y0-d/2-j*st,3.+j*4.,d=.36,high=430,come=(110.,-170.),turns=.6,stay=True)
        S_=sheet(gx*.80,150,L.paper,x=x,y=y0+125,rot=(r.rand()-.5)*5,q=1.5,seed=20+i,age=.4); S_.z=1.; D.add(S_); A=D.write(S_,B[i],gx*.40,102,112,max(p.t0+.5,T[i]-.55),gx*.68,align='c'); Page(S_,A); D.pen(S_,[A],away=PENAWAY) if i==0 else None
        w=min(gx*.98,max(250,120+62*len(V[i]))); T_=Tag(w,176,L.a if i==n-1 else L.paper,x=x+6,y=y0-d/2-(K[i]-1)*st-d*.5-118,rot=-5+5*r.rand()); T_.z=44.; z=fit(V[i],'bricolage-grotesque-800',98,w-128); T_.draw(lambda cv,v=V[i],z=z,w=w:cv.drawPath(tpath(v,'bricolage-grotesque-800',z,100+(w-124)/2,88+z*.35,'c'),fill(L.ink,.95)),T_.A); D.add(T_); drop(D,T_,T[i]+.15+K[i]*pace+.15,d=.40,h=260,spin=10.)
    D.view(0,0,-20 if D.tall else -20,max(1120,n*gx+90) if D.tall else 1900,H_+560,tilt=13); D.decor(*(((-690,-880),(700,-1050)) if D.tall else ((1230,460),(-1230,-420))))
@pic('a price, a discount, too dear and now cheap, what something costs','a large price label: the old price is crossed out by hand, the new one is written',least=2.8,half=(700,900),wide=(1050,620),group='lacag',snd=(('new','writing-pen-write',.05,-5.),),name=('Kabo',14),old=('$40',8),new=('$25',8),goods=('saacad',12))
def qiime(D,p):
    L=D.L; X,Y=D.loc(*((0,170) if D.tall else (260,0))); w,h=(1060,620); T=Tag(w,h,L.paper,x=X,y=Y,rot=-4,q=1.6); T.draw(lambda cv:(text(cv,p.o['name'],'playfair-display-700',fit(p.o['name'],'playfair-display-700',118,w-330),210,180,fill(L.ink,.96),'l'),cv.drawLine(212,222,w-90,222,stroke(L.ink,2.4,.45))),T.A); t2=p.T('new',.55); t1=min(max(p.lo,t2-1.15),p.T('old',.2)) if p.o['old'] else t2; I=[]; f='bricolage-grotesque-800'
    if p.o['old']: z=fit(p.o['old'],f,150,340); T.draw(lambda cv:cv.drawPath(tpath(p.o['old'],f,z,215,420,'l'),fill(L.ink,.80)),T.A); wd=tw(p.o['old'],f,z); I.append(Ink(T,[np.c_[np.linspace(190,240+wd,30),np.linspace(440,330,30)+6*np.sin(np.linspace(0,5,30))]],t1+.25,.32,w=15,col='#B9402F',nib=.7,wet=0)); I.append(Ink(T,[np.c_[np.linspace(196,236+wd,30),np.linspace(345,428,30)]],t1+.55,.28,w=13,col='#B9402F',nib=.7,wet=0)); nx,ny=215+wd+90,470
    else: nx,ny=230,480
    I.append(D.write(T,p.o['new'],nx,ny,250,t2,w-nx-70,wd=21.,col=L.good)); e=I[-1]; I.append(Ink(T,[np.c_[np.linspace(nx-10,min(w-70,nx+hwidth(p.o['new'],D.fit(p.o['new'],250,w-nx-70),L.pen)+20),40),ny+52+7*np.sin(np.linspace(0,6,40))]],e.t0+e.d+.12,.35,w=11,col=L.a)); Page(T,*I); D.add(T); D.pen(T,I,away=PENAWAY)
    g=goods_(D,[p.o['goods']])[0]; ph=sheet(560,620,'#FFFDF8',x=X+(-150 if D.tall else -920),y=Y-(700 if D.tall else 0),rot=5,q=1.5,seed=31,age=.05); ph.z=3.; a=img(np.dstack([cv2.resize(good(g,L,500,500),(750,750)),np.full((750,750),255,np.uint8)])); ph.draw(lambda cv:cv.drawImageRect(a,skia.Rect.MakeXYWH(30,30,500,500),skia.SamplingOptions(skia.FilterMode.kLinear)),ph.A); D.add(ph); D.add(cord([T.at(*T.hole),(X-600,Y-160),(X-560,Y-420),(X-400,Y-470)] if D.tall else [T.at(*T.hole),(X-560,Y+210),(X-690,Y+230),(X-740,Y+120)],5.,'#B98C5C',z=8.))
    D.view(0,0,-90 if D.tall else 0,1240 if D.tall else 2150,1560 if D.tall else 1080,tilt=14); D.decor(*(((600,-900),(-640,870)) if D.tall else ((1330,560),(-1420,-540))))
@pic('what is bought or paid in all, costs, a bill, the sum of several things','a till receipt runs out, its lines are printed one after another, the sum is ringed with a pen',least=3.4,half=(620,960),wide=(1000,640),group='lacag',snd=(('items','playing-card-slide',.0,-9.),('total','writing-marker-write',.1,-7.)),title=('RASIIDH',14),items=(['Kabo | $25','Shaati | $18'],(26,1,5)),total=('$43',9),word=('Wadarta',12))
def rasiidh(D,p):
    L=D.L; V=[two(x) for x in p.o['items']]; n=len(V); T=p.Ts('items',.08,.58,gap=.3); te=max(T[-1]+.55,min(p.hi-.3,p.T('total',.75))); w=760; h=470+n*118+330; X,Y=D.loc(*((0,-60) if D.tall else (0,20))); k0=1.0 if D.tall else min(1.,1050/h); N=sheet(w,h,'#FFFDF6',x=X,y=Y,rot=-2.5,q=1.5 if D.tall else 1.3,seed=44,age=.10,wave=2.); N.sc=k0; mono='hanken-grotesk-700'; g='jetbrains-mono-700' if 0 else mono
    def f(cv): text(cv,p.o['title'].upper(),'playfair-display-700',fit(p.o['title'].upper(),'playfair-display-700',92,w-160),w/2,150,fill(L.ink,.95),'c'); [cv.drawLine(70,q,w-70,q,stroke(L.ink,3,.55,PathEffect=skia.DashPathEffect.Make([14,10],0))) for q in (215,h-300)]; r_=np.random.RandomState(4); x=150.; [None for _ in ()]; 
    N.draw(f,N.A); r_=np.random.RandomState(4); x=160.
    def code(cv):
        x=170.
        while x<w-170: b=3+7*r_.rand(); cv.drawRect(skia.Rect.MakeXYWH(x,h-118,b,64),fill(L.ink,.88)); x+=b+4+6*r_.rand()
    N.draw(code,N.A); C0=N.C.copy(); st={'k':None}
    def up(t):
        k=sum(t>=q for q in T)+(t>=te-.35)
        if k==st['k']: return
        st['k']=k; N.C=C0.copy()
        def d(cv):
            for i,(a,b) in enumerate(V):
                if t<T[i]: break
                y=318+i*118; zb=fit(b,g,62,240); zz=fit(a,g,62,w-160-tw(b,g,zb)-30); text(cv,a,g,zz,76,y,fill(L.ink,.92),'l'); b and text(cv,b,g,zb,w-76,y,fill(L.ink,.92),'r')
            if t>=te-.35: zw=fit(p.o['word'],'playfair-display-700',74,max(150,min(300,w-236-tw_))); text(cv,p.o['word'],'playfair-display-700',zw,76,h-190,fill(L.ink,.96),'l'); text(cv,p.o['total'],'bricolage-grotesque-800',fit(p.o['total'],'bricolage-grotesque-800',104,300),w-86,h-182,fill(L.ink,.97),'r')
        N.draw(d,N.A); pg.C0=N.C.copy(); pg.key=None
    z=fit(p.o['total'],'bricolage-grotesque-800',104,300); tw_=tw(p.o['total'],'bricolage-grotesque-800',z); a=np.linspace(-2.3,4.5,70); rg=Ink(N,[np.c_[w-86-tw_/2+(tw_/2+58)*np.cos(a)*(1+.03*a/6),h-214+88*np.sin(a)*(1+.05*a/6)]],te+.10,.55,w=12,col=L.a if chroma(L.a)>.05 else '#B9503F',nib=.7); pg=Page(N,rg); u0=N.up
    def both(t): up(t); u0(t)
    N.up=both; D.add(N); D.pen(N,[rg]); y0=N.y; D.tick(lambda t:setattr(N,'y',y0-(1-E_(t,p.t0+.35,1.2))*(h*.72 if D.tall else 700)) if p.t0>0 else None); D.view(0,0,-40 if D.tall else 10,1080 if D.tall else 1900,h*k0+120,tilt=11); D.decor(*(((-640,900),(620,-1000),(640,620)) if D.tall else ((-900,-300),(940,380),(-960,520))))
def chroma(c): return lch(c)[1]
# ================================================================ the shop
@pic('a shop on the phone, selling online, a product page, an app that is built or uploaded','a phone with a shop: awning, four products, a button that fills; parcels, the sign of the shop above it',least=3.0,half=(740,1250),wide=(1300,800),group='dukaan',snd=(('button','click-tap-soft',.10,-2.),('done','click-latch-soft',.10,-4.)),name=('Dukaankayga',14),goods=(['saacad','koob','ookiyaale','kareem'],(12,4,4)),names=([],(12,0,4)),prices=([],(7,0,4)),button=('Upload',12),done=('Wuu furan yahay',16),sign=('XIRAN',9),sign2=('FURAN',9))
def dukaan(D,p):
    L=D.L; g=goods_(D,p.o['goods']); nm=list(p.o['names'])+['']*4; pr_=list(p.o['prices'])+['']*4; x,y=D.loc(*((0,110) if D.tall else (-260,0))); a=min(p.T('name',.12),p.t0+.95); te=max(a+1.0,min(p.T('button',.46),p.hi-1.6)); dn=max(te+.85,min(p.T('done',.82),p.hi-.70)); Z=Shop(dict(open=a-.15,tiles=[a+.30+i*.16 for i in range(4)],press=te,stuck=(dn-.01,.98),done=(dn,dn+.35)),dict(name=p.o['name'],button=p.o['button'],stuck=' ',done=p.o['done']),[(good(k,L),nm[i],pr_[i]) for i,k in enumerate(g)],x=x,y=y,rot=2.,a=L.a,b=L.good); D.add(Z.th)
    if p.o['sign']: sx,sy=D.loc(*((-10,-875) if D.tall else (820,-120))); DoorSign(D.S,p.o['sign'],p.o['sign2'] or p.o['sign'],dn-.05,x=sx,y=sy,rot=-3.,w=800,h=330,nail=(0.,-300.),lift=165.,cols=(L.bad,L.good))
    q=D.loc(*((-690,410) if D.tall else (700,430))); D.add(parcel(420,330,130,label='',col=L.kraft,x=q[0],y=q[1],rot=-9)); q=D.loc(*((625,670) if D.tall else (1220,330))); D.add(parcel(330,270,100,label='',col=L.kraft,x=q[0],y=q[1],rot=14,seed=9))
    D.view(0,0,-60 if D.tall else 0,940 if D.tall else 2350,2050 if D.tall else 1480,tilt=11)
@pic('closed and then open; before and after; no and then yes; a beginning','the sign on a shop door turns over',half=(700,760),wide=(1050,620),group='dukaan',snd=(('back','creak',.05,-8.),('back','wood-tick',.75,-4.)),front=('XIRAN',11),back=('FURAN',11))
def calaamad(D,p):
    L=D.L; X,Y=D.loc(0,-40); t0=max(p.t0+1.6,p.T('back',.6)); DoorSign(D.S,p.o['front'].upper(),p.o['back'].upper(),t0,x=X,y=Y,rot=-3.,w=1060,h=440,nail=(0.,-400.),lift=240.,cols=(L.bad,L.good)); D.view(0,0,-150,1240 if D.tall else 1900,1050,tilt=9); D.decor(*(((-560,560),(620,-900),(420,820)) if D.tall else ((-1050,420),(1080,-380),(960,560))))
@pic('goods: what is sold, sent, brought, ordered, packed; what is inside','boxes with a word on each slide onto the table one after another',least=2.8,half=(640,980),wide=(1330,560),group='dukaan',snd=(('items','foley-card-slide',-.25,-4.),('items','foley-wood-touch',.12,-9.)),items=(['badeeco','amaah','macmiil'],(12,1,3)))
def badeeco(D,p):
    L=D.L; T=p.Ts('items',.06,.60); V=p.o['items']; n=len(V); w,h=(840,500) if D.tall else (800,520); at=({1:[(0,-60)],2:[(-70,-340),(80,280)],3:[(-80,-620),(90,-30),(-50,560)]} if D.tall else {1:[(0,0)],2:[(-470,-20),(470,40)],3:[(-900,-10),(0,40),(900,-30)]})[n]; cs=(L.kraft,cmix(L.kraft,'#8A5A34',.35),cmix(L.kraft,'#F2D9B4',.35)); f='sofia-sans-condensed-900'
    for i,(tx,(u,v)) in enumerate(zip(V,at)):
        X,Y=D.loc(u,v); b=parcel(w,h,150,col=cs[i],tape='#E9D3A8',x=X,y=Y,rot=(-3.5,2.5,-2.)[i],seed=8+i); tx=tx.upper(); z=fit(tx,f,190,w-150,.03); m=b.mask(rrpath(6,6,w-12,h-12,8))
        def art(cv,tx=tx,z=z): cv.drawPath(tpath(tx,f,z,w/2,h*.40,'c',.03),fill('#2A1A10',.84)); [cv.drawPath(q,stroke('#2A1A10',7,.70)) for q in (poly([(w*.10,h*.88),(w*.10,h*.68)]),poly([(w*.075,h*.735),(w*.10,h*.68),(w*.125,h*.735)]),poly([(w*.155,h*.88),(w*.155,h*.68)]),poly([(w*.13,h*.735),(w*.155,h*.68),(w*.18,h*.735)]))]; cv.drawRRect(rr(w*.70,h*.68,w*.22,h*.19,8),stroke('#2A1A10',5,.62)); [cv.drawRect(skia.Rect.MakeXYWH(w*.72+q*9.2,h*.71,(3,5,2,6)[q*7%4],h*.13),fill('#2A1A10',.72)) for q in range(16)]
        b.draw(art,m); D.add(b); sx=(1 if i%2==0 else -1)*(1500 if D.tall else 0); sy=0 if D.tall else -1300
        def go(t,b=b,X=X,Y=Y,i=i,sx=sx,sy=sy,r0=b.rot): e=P(t,T[i]-.75,1.15,ENTER) if not(i==0 and T[0]-p.t0<1.4) else 1.; b.on=e>0; b.x,b.y,b.rot=X+sx*(1-e),Y+sy*(1-e),r0+(1-e)*7
        D.tick(go)
    ex=[abs(u)+w/2 for u,_ in at]; ey=[abs(v)+h/2 for _,v in at]; D.view(0,0,0,2*max(ex)+60,2*max(ey)+80,tilt=15); D.decor(*(((560,-860),(-560,930)) if D.tall else ((-1500,470),(1480,-470))))
@pic('many orders, many customers, demand that grows, success, a busy day','one parcel, then more and more of them until the table is full; a label counts them',least=3.2,half=(700,1000),wide=(1200,680),group='dukaan',snd=(('number','foley-wood-touch',-.2,-7.),),number=('24',6),word=('dalab',12))
def dalabyo(D,p):
    L=D.L; X,Y=D.loc(0,0); r=D.r; t1=p.T('number',.45); W_,H_=(620,960) if D.tall else (1150,600); cx,cy=X,Y+(60 if D.tall else 40); Q=[]; box=lambda x,y,w,h:any(abs(x-a)<(w+c)/2*.94 and abs(y-b)<(h+d)/2*.94 for a,b,c,d in Q); tw_,th_=(760,400); Q.append((cx,cy,tw_+30,th_+20)); cols=(L.kraft,cmix(L.kraft,'#8A5A34',.30),cmix(L.kraft,'#F2D9B4',.35),L.a)
    for _ in range(900):
        w,h=220+190*r.rand(),180+140*r.rand(); x,y=X+(r.rand()*2-1)*W_,Y+(r.rand()*2-1)*H_
        if box(x,y,w,h): continue
        Q.append((x,y,w,h))
        if len(Q)>(19 if D.tall else 24): break
    a=p.t0+.75; e=max(a+1.,min(p.hi,t1+.5)); O=sorted(Q[1:],key=lambda q:math.hypot(q[0]-cx,q[1]-cy))
    for i,(x,y,w,h) in enumerate(O): b=parcel(int(w),int(h),70+60*r.rand(),col=cols[0 if i%5 else 3] if i%2==0 else cols[1+i%2],label='' if i%3==0 else None,x=x,y=y,rot=(r.rand()-.5)*16,seed=60+i,q=1.3); D.add(b); drop(D,b,a+(e-a)*(i/len(O))**.62 if i else p.t0-1.,d=.5,h=460,come=((x-cx)*.35,(y-cy)*.35-80),spin=(r.rand()-.5)*50)
    T=Tag(tw_,th_,L.paper,x=cx,y=cy,rot=-4,q=1.7); T.z=40.; D.add(T); n=num(p.o['number']); f='bricolage-grotesque-800'; C0=T.C.copy(); st={'v':None}; N_=int(float(re.sub(r'[^\d]','',n))) if n and len(re.sub(r'[^\d]','',n))<7 else None; z0=fit(p.o['number'],f,215,tw_-300); wd=p.o['word']; A0=T.up
    def cnt(t):
        k=clamp((t-a)/max(.3,min(e,t1+.35)-a)); v=p.o['number'] if N_ is None or k>=1 else p.o['number'].replace(n,format(int(round(1+(N_-1)*k**1.6)),',' if ',' in n else ''))
        if v==st['v']: return
        st['v']=v; T.C=C0.copy(); T.draw(lambda cv:(cv.drawPath(tpath(v,f,z0,tw_/2+45,(215 if wd else 270),'c'),fill(L.ink,.96)),wd and text(cv,wd,'playfair-display-500i',fit(wd,'playfair-display-500i',104,tw_-250),tw_/2+45,330,fill(L.good,.97),'c')),T.A)
    T.up=cnt; cnt(-9.); D.view(0,0,40,1180 if D.tall else 2150,1700 if D.tall else 1180,tilt=13)
@pic('photos of a product, what you have, content, a catalogue, choosing a product','instant photos of real things fall onto the table, a name written under each',least=2.8,half=(680,960),wide=(1250,620),group='dukaan',snd=(('goods','foley-card-slide',-.05,-4.),),goods=(['saacad','kareem'],(12,1,3)),names=(['Saacad','Kareem'],(12,0,3)))
def sawir(D,p):
    L=D.L; g=goods_(D,p.o['goods']); n=len(g); nm=(list(p.o['names'])+['']*3)[:n]; T=p.Ts('names' if len(p.o['names'])==n else 'goods',.08,.62); w,h=(720,860) if n==1 else (600,720); at=({1:[(0,-20)],2:[(-230,-400),(230,370)],3:[(-240,-620),(250,-20),(-210,590)]} if D.tall else {1:[(0,0)],2:[(-420,-20),(420,30)],3:[(-820,-10),(0,40),(820,-20)]})[n]; I=[]; P_=[]; s=w-80
    for i,(k,(u,v),t) in enumerate(zip(g,at,T)):
        x,y=D.loc(u,v); N=sheet(w,h,'#FFFDF8',x=x,y=y,rot=(-5,4,-3)[i],q=1.6,seed=71+i,age=.04); N.z=4.; a=good(k,L,s,s); a=img(np.dstack([cv2.resize(a,(int(s*1.6),)*2),np.full((int(s*1.6),)*2,255,np.uint8)])); N.draw(lambda cv,a=a:cv.drawImageRect(a,skia.Rect.MakeXYWH(40,40,s,s),skia.SamplingOptions(skia.FilterMode.kLinear)),N.A); D.add(N); drop(D,N,max(p.t0-1. if i==0 else 0.,t-.30) if i else min(t-.3,p.t0+.55),d=.60,h=420,come=((-1)**i*220,-260),spin=(-1)**i*18.)
        if nm[i]: A=D.write(N,nm[i],w/2,h-52,112,t+.12,w-90,align='c'); Page(N,A); I.append(A); P_.append((N,A))
    [D.pen(N,[A],away=PENAWAY) for N,A in P_[-1:]]; ex=max(abs(u) for u,_ in at)+w/2; ey=max(abs(v) for _,v in at)+h/2; D.view(0,0,0,2*ex+90,2*ey+90,tilt=13); D.decor(*(((560,-960),(-600,1000)) if D.tall else ((-1380,480),(1380,-470))))
# ================================================================ people who buy
@pic('a talk with a customer, a question and an answer, a message, an order that comes in','a phone with a chat: messages come one after another, the answer is typed',least=3.2,half=(700,1000),wide=(1100,760),group='dadka',snd=(('msgs','pop-small-bubble',.0,-7.),),who=('Macmiil',16),msgs=(['Qiimihiisu waa imisa?','>Waa $15','Waan rabaa!'],(40,2,4)))
def fariin(D,p):
    L=D.L; V=[str(v) for v in p.o['msgs']]; T=p.Ts('msgs',.06,.74,gap=.7); w,h=760,1420; f='hanken-grotesk-700'; ink='#2A211A'; B=[]; y=330.
    for v in V:
        me=v.startswith('>'); tx=v.lstrip('> ').strip(); z=54; ln=wrap(tx,f,z,470); bw=max(tw(q,f,z) for q in ln)+76; bh=len(ln)*70+52; B.append((me,ln,z,bw,bh,y)); y+=bh+44
    y0=min(0.,1235-y) if y>1235 else 0.; shift=lambda t:sum(P(t,T[i]-.05,.45,SOFT)*max(0.,(b[5]+b[4]+60)-1235)-(P(t,T[i-1]-.05,.45,SOFT)*max(0.,(B[i-1][5]+B[i-1][4]+60)-1235) if i else 0.)*P(t,T[i]-.05,.45,SOFT) for i,b in enumerate(B))
    def scr(cv,t):
        cv.drawRect(skia.Rect.MakeWH(w,h),skia.Paint(Shader=lin((0,0),(0,h),['#FBEFE0','#F3E2CC']))); sh=max([0.]+[P(t,T[i]-.05,.45,SOFT)*max(0.,(b[5]+b[4]+60)-1235) for i,b in enumerate(B)]); cv.save(); cv.translate(0,-sh)
        for i,(me,ln,z,bw,bh,yy) in enumerate(B):
            ty=0. if me else P(t,T[i]-.75,.25,ENTER)*(1-P(t,T[i]-.08,.10,LIN)); k=P(t,T[i],.32,ENTER)
            if ty>0 and i and k<=0: cv.drawRRect(rr(46,yy,150,84,42),fill('#FFFFFF',ty)); [cv.drawCircle(88+j*34,yy+42+6*math.sin(t*9-j),9,fill(ink,.45*ty)) for j in range(3)]
            if k<=0: continue
            x=w-46-bw if me else 46; ox=x+bw if me else x; cv.save(); cv.translate(ox,yy+bh); cv.scale(.72+.28*k,.72+.28*k); cv.translate(-ox,-yy-bh); cv.drawRRect(rr(x,yy+7,bw,bh,40),fill('#7A5A40',.20*k,MaskFilter=bmask(10))); cv.drawRRect(rr(x,yy,bw,bh,40),fill(L.good if me else '#FFFFFF',k)); [text(cv,q,f,z,x+38,yy+78+j*70,fill('#FFFDF6' if me else ink,k),'l') for j,q in enumerate(ln)]; cv.restore()
        cv.restore(); cv.drawRect(skia.Rect.MakeWH(w,262),fill('#FFF9F0')); cv.drawLine(0,262,w,262,stroke('#7A5A40',2,.25)); bar_(cv,w); cv.drawCircle(104,176,54,fill(L.a)); text(cv,p.o['who'][:1].upper(),'playfair-display-700',62,104,198,fill('#FFFFFF'),'c'); text(cv,p.o['who'],f,fit(p.o['who'],f,56,480),184,176,fill(ink),'l'); cv.drawCircle(194,212,9,fill('#5E9B57')); text(cv,'online',f,32,214,222,fill(ink,.60),'l'); cv.drawRect(skia.Rect.MakeLTRB(0,1250,w,h),fill('#FFF9F0')); cv.drawRRect(rr(40,1284,w-190,92,46),fill('#F0E2CE')); cv.drawCircle(w-82,1330,48,fill(L.good)); cv.drawPath(poly([(w-98,1308),(w-58,1330),(w-98,1352),(w-90,1330)],True),fill('#FFFFFF'))
        me=[i for i,b in enumerate(B) if b[0]]; i=next((i for i in me if T[i]-.8<t<T[i]),None)
        if i is not None: q=' '.join(B[i][1]); n=int(len(q)*clamp((t-T[i]+.8)/.72)); text(cv,q[:n],f,fit(q,f,44,500),74,1346,fill(ink,.92),'l')
    x,y=D.loc(*((0,40) if D.tall else (-120,0))); Tel(D,scr,x,y,rot=2.5,bg='#FBEFE0',live=lambda t:T[0]-1.<t<T[-1]+.8); q=D.loc(*((-660,-640) if D.tall else (780,-300))); D.add(parcel(430,340,120,label='',col=L.kraft,x=q[0],y=q[1],rot=-12)); D.view(0,0,40 if D.tall else 0,960 if D.tall else 2000,1640 if D.tall else 1500,tilt=11); D.decor(*(((640,640),(-650,760)) if D.tall else ((-1050,330),(830,430))))
@pic('trust, quality, what customers say, a good name, reputation','gold stars are laid on a card one by one, a customer has written a line',least=3.0,half=(700,760),wide=(1050,560),group='dadka',snd=(('stars','wood-tick',.05,-6.),),stars=('5',1),word=('Aad u fiican',22),who=('Macmiil',16))
def xiddigo(D,p):
    L=D.L; X,Y=D.loc(0,0); w,h=(1080,1060) if D.tall else (1500,900); N=sheet(w,h,'#FFFBF2',x=X,y=Y,rot=-2.5,q=1.5,seed=81,age=.12,wave=2.4); n=max(1,min(5,int(num(p.o['stars']) or 5))); tq=p.T('word',.55); t0=min(p.t0+1.0,tq-.2) if p.t0>0 else .5; ts=[t0+i*max(.13,min(.24,(tq-t0)/5)) for i in range(5)]; p.ev['stars']=[round(q,3) for q in ts[:n]]; d=172 if D.tall else 210; gx=lambda i:w/2+(i-2)*d*1.10; gy=250 if D.tall else 230
    N.draw(lambda cv:([cv.drawPath(xform(star5(d*.48),1,1,gx(i),gy),stroke(L.ink,3.,.30)) for i in range(5)],cv.drawLine(w*.5-150,h*.80-70,w*.5+150,h*.80-70,stroke(L.ink,2.4,.45)),text(cv,p.o['who'],'playfair-display-500i',fit(p.o['who'],'playfair-display-500i',78,w-300),w/2,h*.80+30,fill(L.ink,.85),'c')),N.A); D.add(N); ln=wrap(p.o['word'],'hanken-grotesk-700',10,w*.030*(1 if D.tall else 1.25)) if len(p.o['word'])>12 else [p.o['word']]; ln=[' '.join(ln[:len(ln)//2]),' '.join(ln[len(ln)//2:])] if len(ln)>2 else ln; I=[D.write(N,q,w/2,h*(.565 if len(ln)>1 else .52)+j*135-(40 if len(ln)>1 else 0),138 if len(ln)>1 else 165,tq+j*.7,w-160,align='c',wd=13.) for j,q in enumerate(ln)]; Page(N,*I); D.pen(N,I)
    for i in range(n): s=Thing(d*1.04,d*1.04,2.); s.solid(xform(star5(d*.50),1,1,d*.52,d*.54),24,22,'bevel',col=L.metal,rough=.20,metal=1.); s.x,s.y=N.at(gx(i),gy); s.rot=(D.r.rand()-.5)*14-2.5; s.z=2.; D.add(s); drop(D,s,ts[i]+.12,d=.42,h=380,spin=90.,come=(70,-160))
    D.view(0,0,0,1230 if D.tall else 1900,1180 if D.tall else 1060,tilt=15); D.decor(*(((-520,-860),(560,880)) if D.tall else ((-1130,-420),(1130,430))))
@pic('advertising, social media, a post, likes, followers, somebody sees your product','a phone with a post of a product; the likes run up, small hearts jump out of it',least=3.0,half=(700,1000),wide=(1100,760),group='dadka',snd=(('likes','click-tap-soft',.0,-4.),),name=('dukaankayga',16),goods=('kareem',12),likes=('1,240',8),word=('',18))
def dhejis(D,p):
    L=D.L; g=goods_(D,[p.o['goods']])[0]; w,h=760,1420; a=good(g,L,700,700); a=img(np.dstack([a,np.full((700,700),255,np.uint8)])); t1=p.T('likes',.40); f='hanken-grotesk-700'; ink='#2A211A'; n=int(re.sub(r'\D','',p.o['likes']) or 1240); fmt=lambda v:format(v,',') if n>999 else str(v)
    def scr(cv,t):
        bar_(cv,w); cv.drawCircle(92,162,46,fill(L.a)); cv.drawCircle(92,162,46,stroke(GOLD,5)); text(cv,p.o['name'][:1].upper(),'playfair-display-700',52,92,180,fill('#FFFFFF'),'c'); text(cv,p.o['name'],f,fit(p.o['name'],f,48,420),160,178,fill(ink),'l'); cv.drawRRect(rr(w-198,130,164,64,32),fill(ink)); text(cv,'Follow',f,34,w-116,174,fill('#FFF7EC'),'c'); k=P(t,p.t0+.35,1.2,SOFT) if p.t0>0 else 1.; cv.save(); cv.clipRect(skia.Rect.MakeXYWH(0,236,w,760)); z=1.06-.06*k; cv.translate(w/2,616); cv.scale(z,z); cv.drawImageRect(a,skia.Rect.MakeXYWH(-w/2,-380,w,760),skia.SamplingOptions(skia.FilterMode.kLinear)); cv.restore(); o=P(t,t1,.30,ENTER); s=74*(1+.35*math.sin(math.pi*clamp((t-t1)/.34))); cv.drawPath(xform(heart_(s),1,1,82,1078),fill('#D9483B',o)) if o>0 else None; cv.drawPath(xform(heart_(74),1,1,82,1078),stroke(ink,5.5,1-o)); cv.drawPath(xform(rrp(58),1,1,190,1070),stroke(ink,5.5)); cv.drawPath(poly([(262,1048),(320,1048),(284,1098),(278,1072)],True),stroke(ink,5.5)); v=int(n*clamp((t-t1)/1.5)**.55) if t>t1 else 0; text(cv,fmt(max(v,n//40))+' ❤' if 0 else fmt(max(v,n//40)),'bricolage-grotesque-800',86,46,1212,fill(ink),'l'); q=tw(fmt(max(v,n//40)),'bricolage-grotesque-800',86); text(cv,'likes',f,44,46+q+22,1210,fill(ink,.65),'l'); p.o['word'] and text(cv,p.o['word'],f,fit(p.o['word'],f,46,w-92),46,1290,fill(ink,.9),'l'); [cv.drawRRect(rr(46,1330+j*32,(420,260)[j],13,6),fill(ink,.16)) for j in (0,1)]
    rrp=lambda s:(lambda q:(q.addRoundRect(skia.Rect.MakeXYWH(-s/2,-s/2,s,s*.82),s*.4,s*.4),q.moveTo(-s*.2,s*.30),q.lineTo(-s*.26,s*.56),q.lineTo(s*.06,s*.32),q)[-1])(skia.Path()); x,y=D.loc(*((0,30) if D.tall else (0,0))); T_=Tel(D,scr,x,y,rot=-2.5,live=lambda t:t<p.t0+1.8 or t1-.1<t<t1+1.7); r=D.r
    for i in range(16):
        s=80+70*r.rand(); H_=Thing(s,s,2.); H_.solid(xform(heart_(s*.92),1,1,s/2,s*.56),18,16,'round',col=('#D9483B',L.a,'#D9483B','#C8402F')[i%4],rough=.22,coat=.7); an=(r.rand()*2-1)*(1.25 if D.tall else 1.5)-math.pi/2+(math.pi if i%4==3 else 0); R=(600+240*r.rand(),830+290*r.rand()) if D.tall else (760+520*r.rand(),560+150*r.rand()); jump(D,H_,t1+.12+i*.075,T_.th.at(130,1120),(x+R[0]*math.cos(an)*(1 if i%2 else -1),y+R[1]*math.sin(an)) if D.tall else (x+(1 if i%2 else -1)*(560+640*r.rand()),y+(r.rand()*2-1)*560),d=.85,h=430,rot=(120.*(1 if i%2 else -1),(r.rand()-.5)*70))
    D.view(0,0,30 if D.tall else 0,980 if D.tall else 2000,1640 if D.tall else 1500,tilt=11); D.decor(*(((-640,900),(650,-900)) if D.tall else ((-1080,-330),(1080,380))))
@pic('sending, delivery, a way from here to there, bringing something to somebody','a street plan on paper; a small van drives from the shop to the house and leaves a line behind it',least=3.4,half=(700,980),wide=(1150,680),group='dadka',snd=(('end','click-latch-soft',.1,-5.),),start=('Dukaanka',14),end=('Guriga',14))
def gaarsiin(D,p):
    L=D.L; X,Y=D.loc(0,0); w,h=(1240,1760) if D.tall else (2150,1220); N=sheet(w,h,'#F4EAD8',x=X,y=Y,rot=1.5,q=1.25,seed=90,age=.18,wave=3.); r=np.random.RandomState(12); u=78.; gx=np.linspace(.02,.98,5 if D.tall else 8)*w; gy=np.linspace(.02,.98,7 if D.tall else 5)*h
    def plan(cv):
        cv.drawRect(skia.Rect.MakeWH(w,h),fill('#E9DCC4')); 
        for i in range(len(gx)-1):
            for j in range(len(gy)-1):
                a,b,c,d=gx[i]+u/2,gy[j]+u/2,gx[i+1]-u/2,gy[j+1]-u/2; k=r.rand(); col='#F7EFDF' if k<.70 else cmix(L.good,'#F7EFDF',.62); cv.drawRRect(rr(a,b,c-a,d-b,16),fill(col))
                if k<.70:
                    for m in range(2):
                        for n in range(3 if D.tall else 2): bx,by=a+18+m*(c-a-36)/2,b+18+n*(d-b-36)/(3 if D.tall else 2); cv.drawRRect(rr(bx+4,by+4,(c-a-36)/2-12,(d-b-36)/(3 if D.tall else 2)-12,8),fill(('#E7D3B4','#DCC29C','#EBDCC2',cmix(L.a,'#F0E0CC',.55))[r.randint(4)]))
                else: [cv.drawCircle(a+30+(c-a-60)*r.rand(),b+30+(d-b-60)*r.rand(),16+12*r.rand(),fill(L.good,.42)) for _ in range(9)]
        for q in gx[1:-1]: cv.drawLine(q,0,q,h,stroke('#FFFFFF',3.,.9,PathEffect=skia.DashPathEffect.Make([22,20],0)))
        for q in gy[1:-1]: cv.drawLine(0,q,w,q,stroke('#FFFFFF',3.,.9,PathEffect=skia.DashPathEffect.Make([22,20],0)))
    N.draw(plan,N.A); D.add(N); G=[(1,5),(1,4),(2,4),(2,3),(3,3),(3,1)] if D.tall else [(1,3),(2,3),(2,2),(4,2),(4,1),(6,1)]; pts=[(gx[i],gy[j]) for i,j in G]; P_=[]
    for a,b in zip(pts,pts[1:]): m=max(8,int(math.hypot(b[0]-a[0],b[1]-a[1])/9)); P_+=[(a[0]+(b[0]-a[0])*k/m,a[1]+(b[1]-a[1])*k/m) for k in range(m)]
    P_=np.array(P_+[pts[-1]]); K=np.ones(17)/17; P_=np.c_[np.convolve(np.pad(P_[:,0],8,'edge'),K,'valid'),np.convolve(np.pad(P_[:,1],8,'edge'),K,'valid')]; a=p.t0+1.0 if p.t0>0 else .5; e=max(a+1.5,min(p.hi,p.T('end',.8)+.1)); go=lambda t:bez(.42,.0,.45,1.)(clamp((t-a)/(e-a))); line=Ink(N,[P_],a,e-a,w=17,col=L.a if chroma(L.a)>.05 else '#B9503F',nib=.95,wet=0,k=.92,gap=0.); line.prog=lambda t:go(t); Page(N,line); V=Thing(250,132,2.,z=2.,sc=1.22); V.solid(rrpath(2,4,246,124,26),66,18,'bevel',col='#FFFDF8',rough=.3,coat=.5); V.solid(rrpath(168,14,46,104,14),58,4,'bevel',col='#22303A',rough=.12,coat=.8); V.solid(rrpath(20,22,128,88,10),70,6,'bevel',col=L.a,rough=.4,coat=.3); V.solid(rrpath(222,16,18,30,8),60,5,'round',col='#FFE9B0',rough=.2,emit=.3); V.solid(rrpath(222,86,18,30,8),60,5,'round',col='#FFE9B0',rough=.2,emit=.3); V.solid(xform(heart_(46),1,1,84,68),76,5,'bevel',col='#FFFFFF',rough=.4) if 0 else None
    def drive(t): k=go(t)*(len(P_)-1); i=int(min(len(P_)-2,k)); q=P_[i]+(P_[i+1]-P_[i])*(k-i); b=P_[min(len(P_)-1,i+9)]-P_[max(0,i-3)]; V.x,V.y=N.at(*q); g=math.degrees(math.atan2(b[1],b[0]))+N.rot; V.rot=g
    D.tick(drive); D.add(V); drive(0.)
    for (x,y),tx,t,c,sg in ((pts[0],p.o['start'],a-.35,L.good,1),(pts[-1],p.o['end'],e-.15,'#B9503F',-1)):
        px,py=N.at(x,y); pin(D.S,px+(0 if sg>0 else 0),py+(60 if sg>0 else -60),t,c,34); w_=max(460,min(760,250+56*len(tx))); T=Tag(w_,200,L.paper,x=px+(w_*.30 if D.tall else 60),y=py+(210 if sg>0 else -215),rot=-3*sg); T.z=20.; D.add(T); A=D.write(T,tx,138,134,116,t+.12,w_-190); Page(T,A); D.pen(T,[A],away=PENAWAY)
    D.view(0,0,0,1260 if D.tall else 2050,1720 if D.tall else 1180,tilt=14)
# ================================================================ thoughts and advice
@pic('two to five things one after another: steps, advice, a plan, what you need','a clipboard with a list, written by hand, every line is ticked',least=4.0,half=(740,960),wide=(860,800),group='talo',snd=(('items','writing-pen-write',.05,-5.),),title=('',18),items=(['Sawir nadiif','Qiime cad','Jawaab degdeg'],(20,2,5)),end=('tick',5))
def liis(D,p):
    L=D.L; it=p.o['items']; n=len(it); X,Y=D.loc(0,30); w,h=1220,1640; B=Thing(w+130,h+210,1.1,x=X,y=Y-20,rot=-2.+3.*D.r.rand()); C,H_,_=tex.wood('#B98A5C','#8C6038',seed=5,gloss=.3); m=B.solid(rrpath(3,3,B.w-6,B.h-6,46),22,8,'bevel',tex=tex.cut(C,B.ph,B.pw),rough=.45,coat=.15); D.add(B); N=sheet(w,h,'#FFFBF2',x=X,y=Y+40,rot=B.rot,q=1.4,seed=9,age=.10); N.z=24.; D.add(N); cl=Thing(460,190,1.8,*B.at(B.w/2,92),rot=B.rot,z=26.); cl.solid(rrpath(4,70,452,112,26),34,14,'bevel',col='#C9CDD0',rough=.24,metal=1.); cl.solid(rrpath(140,4,180,96,40),40,16,'round',col='#D7DADC',rough=.2,metal=1.); D.add(cl); I=[]; T=p.Ts('items'); T0=p.o['title']; y0,st=(560,300) if n<=3 else (500,262) if n==4 else (470,226); z=158 if n<=3 else 146 if n==4 else 130
    if T0: I.append(D.write(N,T0,w/2,300,165,max(p.lo,T[0]-.95),w-240,d=.75,col=cmix(L.a,L.ink,.45),align='c'))
    else: y0-=110
    for i,(q,t) in enumerate(zip(it,T)): y=y0+i*st; I+=[Ink(N,box_(130,y-z*.60,z*.58),t-.24,.22,w=9.,col=L.ink),D.write(N,q,290,y,z,t,w-370,wd=12.)]
    mk=[]
    if p.o['end']=='tick':
        for i in range(n): y=y0+i*st; mk.append(Ink(N,tick_(138,y-z*.34,z*.80),min(p.end-.5,max(T[i]+.75,(T[i+1]-.45) if i+1<n else p.hi+.05)),.20,w=17,col=L.good,nib=.75,wet=0,k=.95))
    D.pen(N,I); Page(N,*I,*mk); D.view(0,0,20,1380,1700 if D.tall else 1640); D.decor(*(((-860,1050),(840,-1150)) if D.tall else ((1230,320),(-1250,-420))))
@pic('two things against each other: right and wrong, good and bad, this or that','two paper cards taped to the table; a red cross falls on one, a green tick on the other',least=3.4,half=(700,960),wide=(1150,640),group='talo',snd=(('good','wood-tick',.55,-5.),('bad','wood-tick',.55,-5.)),bad=('Khalad',12),good=('Sax',12),bads=([],(18,0,3)),goods=([],(18,0,3)))
def kala(D,p):
    L=D.L; w,h=(960,720) if D.tall else (1000,980); S_=[]
    for i,(hd,its,col,mark) in enumerate(((p.o['bad'],p.o['bads'],'#B9503F',0),(p.o['good'],p.o['goods'],L.good,1))):
        x,y=D.loc(*(((-40,40)[i],(-410,410)[i]) if D.tall else ((-560,560)[i],(-10,20)[i]))); N=sheet(w,h,('#F3E3D2','#FFFBF2')[i],x=x,y=y,rot=(-2.4,1.8)[i],q=1.5,seed=50+i,age=(.45,.10)[i],wave=2.4); t0=p.T(('bad','good')[i],.10+.42*i); f='playfair-display-700'; z=fit(hd,f,185 if not its else 132,w-430); yy=(h*.56 if not its else 190); N.draw(lambda cv,hd=hd,z=z,col=col,yy=yy:(cv.drawRect(skia.Rect.MakeXYWH(0,0,22,h),fill(col)),text(cv,hd,f,z,90,yy,fill(L.ink,.95),'l')),N.A); D.add(N); tp=tape(250,76,cmix(L.a,'#F6E9D6',.35)); tp.x,tp.y=N.at(w*.5,6); tp.rot=N.rot+3; tp.z=3.; D.add(tp); J=[]; TT=[p.find(q) for q in its]
        for j,q in enumerate(its): J.append(D.write(N,q,96,330+j*(132 if D.tall else 175),112,min(p.hi-.3,max(p.t0+1.1,(TT[j]-.08) if TT[j] else t0+.45+.5*j)),w-190,d=min(.6,.2+.05*len(q))))
        Page(N,*J); J and D.pen(N,J); b=badge(230,col,'#FFF6E6') if mark else _crossed(230,col); b.x,b.y=N.at(w-150,150 if its else h*.47); b.rot=N.rot; b.z=2.; D.add(b); drop(D,b,min(p.hi+.1,max(t0+.55,(J[-1].t0+J[-1].d) if J else 0)+.15),d=.44,h=420,come=(120,-200),spin=70.)
    D.view(0,0,-10,1160 if D.tall else 2250,1660 if D.tall else 1180,tilt=12); D.decor(*(((620,-930),(-620,930)) if D.tall else ((-1290,-560),(1300,560))))
def _crossed(d,col):
    """a round badge with a cross"""
    t=Thing(d,d,2.4); t.solid(cpath(d/2,d/2,d/2-3),20,10,'bevel',col=col,rough=.30,coat=.5); a=skia.Path(); k=d*.19; [(a.moveTo(d/2-k*s,d/2-k),a.lineTo(d/2+k*s,d/2+k)) for s in (1,-1)]; q=skia.Path(); stroke('#FFFFFF',d*.105).getFillPath(a,q); t.solid(q,24,3,'bevel',col='#FFF6E6',rough=.35,coat=.4); return t
@pic('confusion, searching for the way, a difficult choice, a question without answer; with found: the way is found','a wooden labyrinth on green felt, a golden ball that runs into dead ends',least=3.2,half=(760,980),wide=(1350,730),group='talo',snd=(('word','wood-tick',.0,-7.),),word=('Xagee?',12),found=('',12))
def jahwareer(D,p):
    L=D.L; x,y=D.loc(0,-90 if D.tall else 0); cs=((4,1),(2,3),(4,3)); M=Maze(7,seed=79,x=x,y=y,rot=-3,start=(1,0),marks=[(q,'?') for q in cs],goal=(6,6),floor=L.b); D.add(M.t); a=p.t0+1.0; e=p.hi; wy,st=M.way((1,0),*cs) if not p.o['found'] else M.way((1,0),(4,1),(2,3),(6,6)); n=3; ks=[(a,0)]+[(a+(e-a)*(i+1)/n,st[i+1]) for i in range(n)]
    R=Roll([M.t.at(*M.xy(*q)) for q in wy],ks); orb(D.S,lambda t:(*R.pos(t),M.floor),98,floor=M.floor); Page(M.t,Trail(M.t,R,M.back))
    if p.o['word']: w=max(520,min(960 if D.tall else 800,290+62*len(p.o['word']))); D.tag(p.o['word'],x+(170 if D.tall else 1461-w/2),y+(880 if D.tall else 40),p.T('word',.45),w=w)
    if p.o['found']: b=badge(190,L.good); toss(D.S,b,e-.15,*M.t.at(*M.xy(6,6)),M.t.z+70,d=.4,high=620,come=(260.,-160.),lean=(0.,0.),turns=1.,stay=True)
    D.view(0,0,0,1480 if D.tall else 2550,1560 if D.tall else 1430,tilt=15); D.decor(*(((760,-1130),(-760,1130)) if D.tall else ((1240,-560),(-1240,560))))
@pic('one strong word, a name, a brand, a command','wooden letter blocks fall into a row one after another and form the word; a line by hand under it',least=2.6,half=(700,760),wide=(1150,560),group='talo',snd=(('word','wood-tick',.10,-5.),),word=('IIBSO',12),line=('',24))
def eray(D,p):
    L=D.L; W_=p.o['word'].upper(); wd=W_.split() if ' ' in W_ else [W_]; mx=6 if D.tall else 12; rows=[]
    for q in wd: rows+=[q] if len(q)<=mx else [q[:(len(q)+1)//2],q[(len(q)+1)//2:]]
    n=max(len(q) for q in rows); s=min(290 if D.tall else 300,(1090 if D.tall else 1900)/n*.93); X,Y=D.loc(0,-60 if p.o['line'] else 0); t1=p.T('word',.25); tot=sum(len(q) for q in rows); k=0; r=D.r; pw,ph_=max(900,n*s*1.05+110),len(rows)*s*1.1+(560 if D.tall else 420); cd=sheet(pw,ph_,cmix(L.a,'#FFF6EA',.30),x=X,y=Y+(30 if p.o['line'] else 0),rot=-1.5,q=1.3,seed=77,age=.05,wave=2.); D.add(cd); [D.add(q) for q in (tape(230,74,x=cd.at(120,20)[0],y=cd.at(120,20)[1],rot=-38,z=2.),tape(230,74,x=cd.at(pw-120,ph_-20)[0],y=cd.at(pw-120,ph_-20)[1],rot=-40,z=2.))]; C,H_,_=tex.wood('#EBCFA4','#C49A6A',seed=12,gloss=.3); f='bricolage-grotesque-800'
    for j,q in enumerate(rows):
        for i,ch in enumerate(q):
            b=Thing(s,s,1.7); u=int(200+400*r.rand()); b.z=2.; b.solid(rrpath(4,4,s-8,s-8,s*.12),64,s*.055,'bevel',tex=tex.cut(C,b.ph,b.pw,u%300,(u*3)%300),rough=.42,coat=.12); g=tpath(ch,f,s*.66,s/2,s/2+s*.235,'c'); b.solid(g,-7,3,'pit',col=(L.good if (j*7+i)%5==1 else L.ink) if (j*7+i)%5!=3 else cmix(L.a,L.ink,.25),rough=.5); b.x,b.y=X+(i-(len(q)-1)/2)*s*1.045+(r.rand()-.5)*8,Y+(j-(len(rows)-1)/2)*s*1.10+(r.rand()-.5)*8; b.rot=(r.rand()-.5)*6; D.add(b); drop(D,b,t1-.15+k*min(.11,.9/tot),d=.42,h=420,come=((r.rand()-.5)*260,-200),spin=(r.rand()-.5)*60); k+=1
    if p.o['line']: D.tag(p.o['line'],X+30,Y+len(rows)*s*.55+210,max(t1+.6,p.T('line',.6)),rot=-3,least=700)
    D.view(0,0,40 if p.o['line'] else 0,max(1000,n*s*1.05+170),1250 if D.tall else 1050,tilt=15); D.decor(*(((-640,-820),(640,860)) if D.tall else ((-1000,-480),(1020,470))))
# ================================================================ he is in the picture
@pic('this video: watch it to the end, its length','he on a phone, under it the bar of the video as a real thing with a gold ball',him=True,group='isaga')
def dhammee(D,p):
    S=D.S; F=D.F; du=F.dur; m='%d:%02d'%(int(du)//60,int(round(du))%60); Bar(S,lambda t:clamp(t/du),x=0,y=1190 if D.tall else 760,L=1010 if D.tall else 1500,done=du-.7,b=m); D.S.zoom=lambda t:smooth((t-p.t0-.3)/.8)*(1-smooth((t-p.end+.3)/.8)); S.near_=(1.10,.40); D.ys['dhammee']=1215. if D.tall else 745.
    D.legs.append((D.leave,1.2,Cam(0,505,.750,10,-1.5) if D.tall else Cam(0,205,.70,9,-1.))); D.first=False
@pic('call to action: follow, like, comment, share, subscribe, write to me, link','he on a phone, enamel buttons under it are pressed on the word',him=True,group='isaga',snd=(('buttons','click-tap-medium',.18,-2.),),buttons=(['FOLLOW'],(12,1,3)))
def raac(D,p):
    L=D.L; S=D.S; B_=p.o['buttons']; T=p.Ts('buttons',.35,.8); n=len(B_); cols=[L.bad,L.good,'#2E5E8C']
    for i,(q,t) in enumerate(zip(B_,T)):
        w_=min(980 if n==1 else 900 if D.tall else 760,300+88*len(q)); h=230; x,y=((0,1190+i*262) if n>1 else (0,1230)) if D.tall else ((i-(n-1)/2)*(w_+70),800); b=Thing(w_,h,1.7,x,y,(D.r.rand()-.5)*3,2.); b.solid(rrpath(2,2,w_-4,h-4,h/2),26,11,'bevel',col='#FFFFFF',rough=.3,coat=.5); z=fit(q.upper(),'bricolage-grotesque-800',128,w_-150,.02); c=Thing(w_,h,1.7,x,y,b.rot,2.); c.solid(rrpath(2,2,w_-4,h-4,h/2),26,11,'bevel',col=cols[i%3],rough=.28,coat=.55)
        for o,co in ((b,cols[i%3]),(c,'#FFFFFF')): o.solid(tpath(q.upper(),'bricolage-grotesque-800',z,w_/2,h/2+z*.355,'c',.02),30,3,'bevel',col=co,rough=.3,coat=.4); D.add(o)
        def f(t,b=b,c=c,t0=t): pr=math.sin(math.pi*clamp((t-t0)/.34)); b.on=t<t0+.17; c.on=not b.on; b.z=c.z=2-16*pr; b.sc=c.sc=1-.035*pr
        D.tick(f)
    c=Cam(0,440+90*n,.735-.035*n,10,-1.5) if D.tall else Cam(0,215,.70,9,-1.); D.S.zoom=lambda t:smooth((t-p.t0-.3)/.8)*(1-smooth((t-p.end+.3)/.8)); S.near_=(1.10,.40); D.legs.append((D.leave,1.2,c)); D.first=False; D.ys['raac']=1240.-60*n if D.tall else 705.
