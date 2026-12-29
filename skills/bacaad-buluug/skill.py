"""Bacaad Buluug: sand at night under the moon. What is said is drawn into the sand; stones, footprints, long shadows, a light that runs in the grooves; the wind takes away what does not stay."""
from studio.desk import *
from studio.sand import Shades,Gust,bury,blow,silhouette,people_
from studio.skill import Skill
def wind(A,B,k): return blow(wind.F,A,B,k)
SK=Skill('bacaad-buluug','Bacaad Buluug','2.5D',('hanken-grotesk-700','playfair-display-500i'),'gold',accent='#FFDD93',run=3,rs=1.,
  look='blue sand at night in the light of the moon, seen from above: words and signs drawn with a white pencil, round stones, footprints, people with long shadows, light in the grooves',
  good='the soul, thoughts, faith in oneself, feelings, questions, calm talks',second=('#2E9A97', '#E0803A'),colours='the sand takes your first colour, the stones of the bad side and the lights the second; moon, white stones and pencil stay',place=place,turn=lambda F,i:(wind,1.5))
pic=SK.pic; PENAWAY=((520,-520,330),(560,420,330)); MOON=(-.76,-.52,.36); SD=math.degrees(math.atan2(-MOON[1],-MOON[0]))
STONE=('#46C4EE','#A9E4F8','#2E9FD2','#E6F4F8'); RED=('#D63A31','#8E1F22','#E8564A','#5A1A20')
def table(F,at,r):
    him=not F.faceless; col=F.tint('#2E86B6',0,.62); hi,lo=F.tint('#9FDCFF',0,.85),F.tint('#17598A',0,.85); S=Place(F,sand_(col,.8),phone(F.W,F.H) if him else False); S.air=0.; S.follow=0.; S.hmax=190.; S.dof=1.1; S.nears=[]; S.pre=[]; S.post=[]; S.dim=lambda t:1.; wind.F=F; F.sandcol=tuple(int(v) for v in bgr8(F.tint('#6AA2CE' if 0 else '#7FB0D8',0,.85)))
    glow=lig(F.tint('#A6E6FF',0,.9),.17)
    def lit(t):
        k=S.dim(t); S.lamps=[dict(far=1,at=MOON,col=lig('#DDEEF8')*3.0*k,size=.10,gobo=1)]+([dict(at=(S.him.x+x,S.him.y+y,150),col=glow,size=.6,reach=330.) for x,y in (((-1090,0),(1090,0),(-700,-680),(0,-690),(700,-680),(-700,680),(0,690),(700,680)) if not F.tall else ((-690,0),(690,0),(-690,-700),(690,-700),(-690,700),(690,700),(0,-1090),(0,1090)))] if S.him else []); [S.lamps.extend(f(t)) for f in S.nears]; S.env=(lig(lo,.17*k),lig('#0A1E30',.05),[dict(d=(-.6,-.5,.62),w=.30,h=.30,soft=.5,col=lig(hi,.9)),dict(d=(.34,-.40,.85),w=.26,h=.24,soft=.30,col=lig('#FFE6BC',1.5*k)),dict(d=(.5,.4,.75),w=.5,h=.4,soft=.6,col=lig(lo,.6))])
    S.lit=lit; hills=dunes(Dunes(40.,5200.,3),flat=(900.,1250.) if F.tall else (1250.,900.))
    def after(hh,c,m,x0,y0,p,t):
        for q in S.pre+[hills]+S.post: hh,c,m=q(hh,c,m,x0,y0,p,t)
        return hh,c,m
    S.after=after; S.who=[]; sh=Shades(S.who,SD,.90,2.6); S.gobo=Moonlight(S,1000. if F.tall else 820.,.08,lambda *a:sh(*a) if S.who else 1.); L=Look(paper='#F1EBDC',ink='#22303A',metal='#E6BC5C',night=True,dark=True,decor=(stones_,stones_,shell_)); L.S=S; L.sand=col; L.light=F.tint('#A8ECFF',1,.9) if F.two else '#A8ECFF'; L.red=RED if not F.two else tuple(F.tint(q,1,.85) for q in RED); L.blue=STONE if not F.two else tuple(F.tint(q,0,.9) for q in STONE); return L
def stones_(D,x,y,ro,i):
    for j in range(5): o=pebble(20+26*D.r.rand(),(D.L.blue+('#E9EEF0','#8FA3AE'))[D.r.randint(6)],i*7+j,1.); o.x,o.y=x+(D.r.rand()-.5)*340,y+(D.r.rand()-.5)*280; D.add(o)
def shell_(D,x,y,ro,i):
    a=np.linspace(0,1,200); c=Carve([np.c_[x+150*a*np.cos(a*17),y+150*a*np.sin(a*17)]],-9.,.1,w=16,depth=9); D.S.things.insert(0,c.t)
def ring(cx,cy,r,a0=-90.,n=150,turns=1.): a=np.radians(a0)+np.linspace(0,2*np.pi*turns,n); return np.c_[cx+r*np.cos(a),cy+r*np.sin(a)]
def tangle(cx,cy,r,seed=3,n=900,loops=17):
    q=np.random.RandomState(seed); u=np.linspace(0,1,n); x=sum(q.rand()*np.sin(2*np.pi*(f*u+q.rand())) for f in (3,5,7.5,loops)); y=sum(q.rand()*np.sin(2*np.pi*(f*u+q.rand())) for f in (3.5,5.5,8,loops+1.3)); z=np.c_[x,y]; z/=np.abs(z).max(0); d=np.hypot(*z.T); z*=(np.minimum(1,1/np.maximum(d,1e-6))*.86)[:,None]; return np.array([cx,cy])+z*r
def soft_(x): return x.capitalize() if x.isupper() and len(x)>3 else x
def words_(D,txt,z,x,y,t,maxw,d=None,align='c',lit=None,**k):
    """handwriting pressed into the sand, a little light runs in it (small words more, so that they are read); -> the groove and its breadth"""
    txt=soft_(str(txt)); z=D.fit(txt,z,maxw,'EMSAllure'); w=hwidth(txt,z); x0=x-(w/2 if align=='c' else w if align=='r' else 0); end=D.p.end-.45; d=d or min(1.4,.32+.085*len(txt)); t=max(min(t,end-min(d,.9)),D.p.t0+.3); q=carved(txt,z,x0,y,t,min(d,max(.4,end-t)),w=(10 if z<300 else 8)+z*.042,depth=min(15,8+z*.014),**k); D.S.things.insert(0,q.t); lit=(1. if z<=300 else .62) if lit is None else lit; lit and shine(D,q,lambda t_:lit,wide=.86); return q,w
def shine(D,c,k,col=None,wide=.9):
    """light in a groove: k(t) = how much of it"""
    g=Thing(c.t.w,c.t.h,c.t.q,c.t.x,c.t.y,drape=1.); g.C[:]=bgr8(col or D.L.light); g.mat(None,.5,0,1.,0); W0=np.exp(-(c.r/(c.w*.40*wide))**2); g.early=True; st=[None]
    def up(t):
        u=c.prog(t); q=(round(u,3),round(k(t),2)); g.on=u>0 and q[1]>.01
        if g.on and q!=st[0]: st[0]=q; g.A=(W0*np.clip((u-c.R)/.02+.5,0,1)*235*min(1.,q[1])).astype(np.uint8); g.mip=None
    g.up=up; D.S.add(g); return g
def pencil(D,cs): D.S.fly.append(Fly(q:=stylus(),drawer(q,cs,away=PENAWAY[0],leave=PENAWAY[1])))
def heap(D,x,y,rx,ry,h=60.,nz=33):
    """sand that lies over things and is blown away (or comes): k(t) 1 = covered"""
    N=tex.fb(256,sc=5,oc=4,seed=nz)
    def mk(k):
        def cover(X,Y,t):
            u=k(t)
            if u<=0: return None
            n=cv2.remap(N,(X*.055)%256,(Y*.085)%256,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); f=(X-x+rx)/(2*rx); g=np.clip((u*1.8-(1-f)-(n-.5)*.75)/.40,0,1); d=np.hypot((X-x)/rx,(Y-y)/ry); e=np.clip((1.25-d)/.45,0,1); return h*g*g*(3-2*g)*e*e*(3-2*e)
        D.S.pre.append(bury(D.S,cover))
    return mk
# ================================================================ words
@pic('one strong thought, a term, a quote, a question, a name','a white pencil draws the word into the sand, stones lie around it',half=(700,760),wide=(1050,620),group='eray',snd=(('word','writing-chalk-write',.05,-7.),),word=('nafta',14),line=('',26))
def eray(D,p):
    X,Y=D.loc(0,-60); t0=min(p.T('word',.18),p.t0+1.5) if p.t0>0 else p.T('word',.10); a,w=words_(D,p.o['word'],470,X,Y+(10 if p.o['line'] else 90),t0,1120 if D.tall else 1700); L_=[a]; w2=w
    if p.o['line']: b,w2=words_(D,p.o['line'],180,X,Y+270,max(p.T('line',.65),a.t0+a.d+.12),1120 if D.tall else 1500); L_.append(b)
    pencil(D,L_); r=D.r; R=max(w,w2)/2
    for i in range(16): o=pebble(22+34*r.rand(),(D.L.blue+('#E9EEF0','#C9D3D8'))[r.randint(6)],i,1.); an=i*2*math.pi/16+.3*r.rand(); o.x,o.y=X+(R+190+150*r.rand())*math.cos(an),Y+60+((600 if D.tall else 470)+130*r.rand())*math.sin(an); D.add(o)
    D.view(0,0,-40,min(1280,max(w,w2)+190) if D.tall else min(2050,max(w,w2)+800),900,tilt=16)
@pic('a number, how many, how long, a year, a share','the number is drawn large and deep, light begins to run in its groove',half=(700,800),wide=(1050,620),group='eray',snd=(('number','writing-chalk-write',.05,-7.),),number=('3',7),word=('',18))
def tiro(D,p):
    X,Y=D.loc(0,-40); n=str(p.o['number']); t0=min(p.T('number',.2),p.t0+1.5) if p.t0>0 else p.T('number',.1); z=D.fit(n,980 if len(n)<3 else 760,1050 if D.tall else 1500,'EMSAllure'); w=hwidth(n,z); a=carved(n,z,X-w/2,Y+z*.22,t0,1.2,w=20+z*.040,depth=20); D.S.things.insert(0,a.t); g=lambda t:smooth((t-t0-.9)/.9)*(1+.05*math.sin(t*5)); shine(D,a,g,wide=.8); D.S.nears.append(lambda t:[dict(at=(X,Y,260),col=lig(D.L.light,.75*g(t)),size=.6,reach=620.,spec=.3)] if g(t)>.01 else []); L_=[a]
    if p.o['word']: b,_=words_(D,p.o['word'],210,X,Y+z*.22+330,max(p.T('word',.55),t0+1.25),1050); L_.append(b)
    pencil(D,L_); D.view(0,0,40 if p.o['word'] else -60,1230 if D.tall else 2000,1300 if D.tall else 1150,tilt=14); D.decor(*(((-520,-880),(560,900)) if D.tall else ((-1100,-380),(1130,420))))
@pic('what was and is no more, to forget, to let go, and then something new','a word stands in the sand, the wind wipes it away, a new word is written in its place',least=4.0,half=(700,760),wide=(1050,620),group='eray',snd=lambda S,p,e,F:(S.bed('wind',e.get('new',p.t0+2)-1.5,e.get('new',p.t0+2)+.4,db=2.,fade=(.7,.8)),S('writing-chalk-write',e.get('new',p.t0+2)+.05,db=-7.,cut=1.1)),old=('cabsi',12),new=('kalsooni',12))
def masax(D,p):
    X,Y=D.loc(0,-20); t2=max(p.t0+2.6,p.T('new',.62)); tw=t2-1.25; a,w=words_(D,p.o['old'],430,X,Y+70,p.t0+.45 if p.t0>0 else -3.,1050 if D.tall else 1500,lit=0); a.fade=lambda t:1-smooth((t-tw-.15)/.95); b,w2=words_(D,p.o['new'],450,X,Y+80,t2,1080 if D.tall else 1600,lit=0); g=lambda t:smooth((t-t2-b.d*.6)/.9); shine(D,b,g); pencil(D,([a] if p.t0>0 else [])+[b]); gu=Gust(lambda t:.95*math.sin(math.pi*clamp((t-tw+.35)/1.75))**1.4 if tw-.35<t<tw+1.4 else 0.,col=tuple(D.F.sandcol)); D.over.append(lambda x,c,t:gu(x,t,c)); D.view(0,0,-20,min(1280,max(w,w2)+200) if D.tall else 1900,900,tilt=15); D.decor(*(((-520,-760),(560,780),(480,-700)) if D.tall else ((-1050,-400),(1080,430),(980,-430))))
@pic('something hidden that is found, a secret, a treasure, the truth, your worth','the wind blows the sand away and golden letters lie there',least=3.0,half=(700,760),wide=(1050,620),group='eray',snd=lambda S,p,e,F:S.bed('wind',e.get('word',p.t0+2)-1.1,e.get('word',p.t0+2)+.9,db=2.,fade=(.7,.8)),word=('QIIMO',10),line=('',26))
def qarsoon(D,p):
    X,Y=D.loc(0,-40); t1=max(p.t0+1.5,p.T('word',.45)); w=p.o['word'].upper(); f='bricolage-grotesque-800'; z=fit(w,f,420,1000 if D.tall else 1500); g=letters(w,z,f,top=40,edge=13,q=1.7,col=D.L.metal); g.x,g.y=X,Y; g.rot=-2; D.add(g); W_=tw(w,f,z)/2; heap(D,X,Y,W_+330,430.,78.)(lambda t:1-smooth((t-t1+1.0)/1.7)); gu=Gust(lambda t:.9*math.sin(math.pi*clamp((t-t1+1.25)/2.3))**1.4 if t1-1.25<t<t1+1.05 else 0.,col=tuple(D.F.sandcol)); D.over.append(lambda x,c,t:gu(x,t,c)); D.S.nears.append(lambda t:[dict(at=(X-200,Y-160,420),col=lig('#FFDCA0',.9*smooth((t-t1+.2)/.9)),size=.5,reach=700.)])
    if p.o['line']: b,_=words_(D,p.o['line'],180,X,Y+z*.5+230,max(p.T('line',.7),t1+.7),1080); pencil(D,[b])
    D.view(0,0,40 if p.o['line'] else 0,1240 if D.tall else 2000,1000,tilt=16); D.decor(*(((-540,-760),(560,820)) if D.tall else ((-1100,-400),(1120,430))))
# ================================================================ signs
SIGNS=dict(duufaan='a tangle, storm, confusion',laalaad='a pendulum that swings, not decided',degan='raked sand with one stone, calm',wareeg='a spiral',wadne='a heart',xiddig='a star',su_aal='a question mark',il='an eye',qorrax='a sun',geed='a small tree')
SK.more='SIGNS for "signs": '+', '.join('%s %s'%q for q in SIGNS.items())
def sign(D,k,x,y,R,t):
    k=k.replace("'",'_'); S=D.S; g=lambda P_,d=1.3,w=15.,e=None:S.things.insert(0,Carve([np.asarray(q,float) for q in P_],t,d,w=w,depth=10,e=e or (lambda u:u)).t)
    pa=lambda p,n=160:[(lambda m,L:np.array([(lambda q:(q.x(),q.y()))(m.getPosTan(L*i/(n-1))[0]) for i in range(n)]))(*(lambda m:(m,m.getLength()))(skia.PathMeasure(p,False)))]
    if k=='duufaan': g([tangle(x,y,R*.86)],1.55,13)
    elif k=='laalaad':
        u=np.linspace(0,1,520); tau=u*13.2; q=np.exp(-u*.55); pd=np.c_[x+R*.84*q*np.sin(tau+.2),y+R*.70*q*np.sin(tau*1.5+1.1)]; b=Carve([pd],t,2.0,w=11,depth=9,e=lambda k_:1-(1-k_)**1.35); S.things.insert(0,b.t); bob=turned(92,[(0,78),(9,76),(20,62),(33,44),(41,26),(45,12)],2.,D.L.red[0],.14,0.,1.); D.add(bob)
        def swing(tt): (bob.x,bob.y),_=b.tip(max(tt,b.t0))
        D.tick(swing)
    elif k=='degan':
        yy=np.arange(-R*.80,R*.81,R*.80/6); st=pebble(54*R/318,'#E9EEF0',4); st.x,st.y=x+70*R/318,y+30*R/318; P_=[]
        for v in yy: h=math.sqrt(max(1,(R*.86)**2-v*v)); q=np.c_[np.linspace(x-h,x+h,90),np.full(90,y+v)]; d=q-[st.x,st.y]; n=np.hypot(*d.T); m=np.maximum(0,R*.42-n)[:,None]; P_.append(q+d/np.maximum(n,1)[:,None]*m*np.array([0,.9]))
        g(P_,1.15,17); D.add(st)
    elif k=='wareeg': a=np.linspace(0,1,420); g([np.c_[x+R*.84*(1-a)*np.cos(a*22),y+R*.84*(1-a)*np.sin(a*22)]],1.4,15)
    elif k=='wadne': g(pa(xform(heart_(R*1.35),1,1,x,y+R*.12)),1.1,20)
    elif k=='xiddig': g(pa(xform(star5(R*.82),1,1,x,y+R*.05)),1.1,18)
    elif k=='su_aal': g([smoothway([(x-R*.36,y-R*.28),(x-R*.20,y-R*.62),(x+R*.22,y-R*.60),(x+R*.36,y-R*.24),(x+R*.06,y+.04*R),(x+.0*R,y+R*.30)],90)],.9,24); q=pebble(R*.12,D.L.red[0],3,1.); q.x,q.y=x,y+R*.60; D.add(q)
    elif k=='il': u=np.linspace(0,np.pi,60); g([np.c_[x-R*.80*np.cos(u),y-R*.46*np.sin(u)],np.c_[x+R*.80*np.cos(u),y+R*.46*np.sin(u)],ring(x,y,R*.26)],1.1,17); q=pebble(R*.15,D.L.blue[0],3,1.); q.x,q.y=x,y; D.add(q)
    elif k=='qorrax': g([ring(x,y,R*.36)]+[np.c_[np.linspace(x+R*.48*math.cos(a),x+R*.80*math.cos(a),14),np.linspace(y+R*.48*math.sin(a),y+R*.80*math.sin(a),14)] for a in np.linspace(0,2*np.pi,12,endpoint=False)],1.2,16); q=pebble(R*.20,'#FFC25A',3,1.); q.x,q.y=x,y; D.add(q)
    elif k=='geed':
        S_,T_=tree_(x,y+R*.72,R*1.5,5,4); g([a for a,_,_ in S_],1.2,11); [(lambda o:(setattr(o,'x',a),setattr(o,'y',b),D.add(o)))(pebble(10+7*D.r.rand(),D.L.blue[i%4],i,1.)) for i,(a,b,_) in enumerate(T_[::2])]
    else: D.F.warn.append('saddex: a sign is one of %s'%', '.join(SIGNS))
def tree_(x,y,h,seed=0,depth=8):
    r=np.random.RandomState(seed); S_=[]; L=[]
    def go(x,y,a,l,d):
        n=max(6,int(l/7)); c=(r.rand()-.5)*.5; u=np.linspace(0,1,n); an=a+c*(u-.5)*1.1; q=np.c_[x+np.cumsum(np.sin(an))*l/n,y-np.cumsum(np.cos(an))*l/n]; S_.append((q,d,l)); x2,y2=q[-1]
        if d<=0 or l<h*.030: L.append((x2,y2,d)); return
        if d<=3: L.append((x2,y2,d))
        k=2 if r.rand()<.62 else 3
        for i in range(k): go(x2,y2,a*.86+(i-(k-1)/2)*(.62+.24*r.rand())+(r.rand()-.5)*.2,l*(.70+.13*r.rand()),d-1)
    go(x,y,0.,h*.26,depth); return S_,L
@pic('two or three states, kinds, stages: how somebody feels, how a thing can be','rings are drawn in the sand, in each one a sign; a word beside it',least=4.0,half=(700,1000),wide=(1350,640),group='calaamad',snd=(('names','writing-chalk-write',.05,-8.),),names=(['jahawareer','isbedbedel','deggan'],(12,2,3)),signs=(['duufaan','laalaad','degan'],(9,2,3)))
def saddex(D,p):
    V=p.o['names']; G=(list(p.o['signs'])+['wareeg']*3)[:len(V)]; n=len(V); T=p.Ts('names',.08,.66); R=(232 if n==3 else 300) if D.tall else 318; cs=[]
    for i,(q,g,t) in enumerate(zip(V,G,T)):
        if D.tall: x,y=D.loc(-300 if i%2==0 else 300,(i-(n-1)/2)*(R*2+44)-60); tx,ty,al,mw=(x+R+44,y+45,'l',590) if i%2==0 else (x-R-44,y+45,'r',590)
        else: x,y=D.loc((i-(n-1)/2)*800,-120); tx,ty,al,mw=x,y+R+215,'c',720
        c=Carve([ring(x,y,R)],t-.45,.75,w=22,depth=10,e=SOFT); D.S.things.insert(0,c.t); sign(D,g,x,y,R,t); b,_=words_(D,q,215,tx,ty,t+.05,mw,align=al); cs.append(b)
    pencil(D,cs); D.view(0,0,-60 if D.tall else -10,1170 if D.tall else (2400 if n==3 else 1750),n*(R*2+44)+20 if D.tall else 1060,tilt=14)
@pic('two sides of something: good and bad, what to keep and what to leave, right and wrong','many stones lie mixed; they part, blue ones into rings on one side, red ones into a jagged star on the other',least=4.0,half=(760,1150),wide=(1350,700),group='calaamad',snd=(('good','writing-chalk-write',.05,-7.),('bad','writing-chalk-write',.05,-7.)),good=('wanaag',14),bad=('xumaan',14))
def kala(D,p):
    L=D.L; r=np.random.RandomState(12); s=.84 if D.tall else 1.; CB,CR=(D.loc(-290,-390),D.loc(290,330)) if D.tall else (D.loc(-590,-90),D.loc(590,-60)); tg=max(p.t0+1.9,p.T('good',.35)); tb=max(tg+.5,p.T('bad',.70)); tp=max(p.t0+.75,min(tg-.75,p.a+.2)) if p.t0>0 else .5; A_=[CB]+[(CB[0]+s*q*math.cos(i*2*math.pi/n+q),CB[1]+s*q*math.sin(i*2*math.pi/n+q)) for q,n in ((112,6),(218,12),(322,18)) for i in range(n)]; B_=scatter(31,*CR,300*s,285*s,72*s,5); nb=len(A_); cx,cy=(CB[0]+CR[0])/2,(CB[1]+CR[1])/2; mx=scatter(nb+len(B_),cx,cy,430 if D.tall else 560,480 if D.tall else 400,60,9); r.shuffle(mx); P_=[]; tr=[]; wn=[]
    for i,(q0,q1) in enumerate(zip(mx,A_+B_)):
        b=i<nb; o=pebble((27+9*r.rand()) if b else (24+17*r.rand()),L.blue[r.randint(4)] if b else L.red[r.randint(4)],i,1.); d=1.05+.55*r.rand(); t0=tp+.55*r.rand(); m=((q0[0]+q1[0])/2+(r.rand()-.5)*160,(q0[1]+q1[1])/2+(r.rand()-.5)*200); o.W,o.t0,o.d,o.r0,o.r1=smoothway([q0,m,q1],60),t0,d,r.rand()*360,(r.rand()-.5)*500; P_.append(o); tr.append(o.W); wn.append((t0,t0+d)); D.add(o)
    T0,T1=min(a for a,_ in wn),max(b for _,b in wn); D.S.things.insert(0,Carve(tr,T0,T1-T0,w=26,depth=5.5,bank=.35,q=.8,when=wn,soft=.02).t)
    def move(t):
        for o in P_: k=clamp((t-o.t0)/o.d); k=1-(1-k)**2.2; j=k*59; a=int(min(58,j)); q=o.W[a]*(1-(j-a))+o.W[a+1]*(j-a); o.x,o.y=q; o.rot=o.r0+o.r1*k
    D.tick(move)
    for i,q in enumerate((56,166,271,378)): D.S.things.insert(0,Carve([ring(*CB,q*s,-90+i*70)],max(T1-.6,tg-.75)+.14*i,.80,w=23,depth=8,e=SOFT).t)
    zz=[]
    for i in range(17):
        a=i*2*math.pi/17+r.rand()*.3; q=[(CR[0]+60*math.cos(a),CR[1]+60*math.sin(a))]
        for j in range(6): b=a+(.34 if j%2 else -.34)*(.6+.8*r.rand()); R=s*(110+j*58+20*r.rand()); q.append((CR[0]+R*math.cos(b),CR[1]+R*.93*math.sin(b)))
        q=np.array(q); zz.append(np.vstack([np.c_[np.linspace(u[0],v[0],12),np.linspace(u[1],v[1],12)] for u,v in zip(q[:-1],q[1:])]))
    tz=max(T1-.5,tb-.42); D.S.things.insert(0,Carve(zz,tz,.95,w=17,depth=10,q=.9,when=[(tz+.35*r.rand(),tz+.57+.35*r.rand()) for _ in zz]).t); g1,_=words_(D,p.o['good'],215,*((CB[0]+s*430,CB[1]+50) if D.tall else (CB[0],CB[1]+s*560)),tg,490 if D.tall else 900,align='l' if D.tall else 'c'); g2,_=words_(D,p.o['bad'],215,*((CR[0]-s*450,CR[1]+50) if D.tall else (CR[0],CR[1]+s*560)),tb,490 if D.tall else 900,align='r' if D.tall else 'c'); pencil(D,[g1,g2]); D.view(0,0,-30,1240 if D.tall else 2300,1480 if D.tall else 1230,tilt=13)
@pic('a circle that goes round and round: habits, a routine, a cycle, one thing leads to the other','a ring is drawn, stones stand on it, a word at each; a golden ball runs round',least=3.8,half=(720,900),wide=(1150,680),group='calaamad',snd=(('words','writing-chalk-write',.05,-8.),),words=(['caado','ficil','natiijo'],(12,3,4)))
def goobo(D,p):
    V=p.o['words']; n=len(V); T=p.Ts('words',.08,.70); X,Y=D.loc(0,-20); R=370 if D.tall else 360; c=Carve([ring(X,Y,R)],p.t0+.35 if p.t0>0 else -1.,1.5,w=30,depth=13,e=SOFT); D.S.things.insert(0,c.t); cs=[]; A=[-90,30,150] if n==3 else [-90,0,90,180]
    for i,(q,t,a) in enumerate(zip(V,T,A)):
        r_=math.radians(a); x,y=X+R*math.cos(r_),Y+R*math.sin(r_); o=pebble(62,(D.L.blue[3],D.L.blue[0],D.L.red[0],'#FFC25A')[i%4],30+i,1.); o.x,o.y=x,y; D.add(o); drop(D,o,max(p.t0+.6,t-.10),d=.40,h=380)
        if n==3: tx,ty,al=((X,Y-R-120,'c'),(X+(290 if D.tall else 700),Y+R*.5+(405 if D.tall else 60),'c'),(X-(290 if D.tall else 700),Y+R*.5+(405 if D.tall else 60),'c'))[i]
        elif D.tall: tx,ty,al=((X,Y-R-120,'c'),(X+R-80,Y+135,'r'),(X,Y+R+210,'c'),(X-R+80,Y-45,'l'))[i]
        else: tx,ty,al=((X,Y-R-110,'c'),(X+R+110,Y+55,'l'),(X,Y+R+200,'c'),(X-R-110,Y+55,'r'))[i]
        b,_=words_(D,q,205,tx,ty,t,(520 if n==3 else 470) if D.tall and (n==3 and i or n==4 and i%2) else 640,align=al); cs.append(b)
    a0=T[0]+.3; orb(D.S,lambda t:(X+R*math.cos(math.radians(-90)+max(0,t-a0)*1.15),Y+R*math.sin(math.radians(-90)+max(0,t-a0)*1.15),0.),84,floor=0.,on=(lambda t:t>a0-.2) if 1 else None); pencil(D,cs); D.view(0,0,60 if n==3 else 20,1180 if D.tall else 2200,1380 if D.tall else 1230,tilt=14); D.decor(*(((-560,-880),(570,930)) if D.tall else ((-1200,-430),(1200,430))))
# ================================================================ stones
@pic('two to five things one after another: steps, advice, reasons','flat stones with a word cut into each fall into the sand one after another like steps',least=3.6,half=(700,1000),wide=(1250,680),group='dhagax',snd=(('items','stone-touch',.02,-5.),),items=(['is baro','is aqbal','is hagaaji'],(16,2,5)),title=('',18))
def dhagax(D,p):
    V=p.o['items']; n=len(V); T=p.Ts('items',.08,.80); r=D.r; h=230 if n<=3 else 200 if n==4 else 178; gap=60 if n<=3 else 44; H_=n*h+(n-1)*gap; y0=(90 if p.o['title'] else 0); cols=2 if (not D.tall and n>3) else 1
    for i,(q,t) in enumerate(zip(V,T)):
        w=900 if D.tall else 860; x,y=D.loc((70 if i%2 else -70),y0-H_/2+h/2+i*(h+gap)) if D.tall else D.loc((-470 if i%2==0 else 470) if cols==2 else (60 if i%2 else -60),y0-H_*(.5 if cols==1 else .30)+h/2+(i//cols)*(h+gap)); b=Thing(w+20,h+20,1.6,x=x,y=y,rot=(r.rand()-.5)*4.4); a=np.linspace(0,2*np.pi,26)[:-1]; e=.30; P_=spline([(b.w/2+w/2*np.sign(math.cos(u))*abs(math.cos(u))**e*(.965+.035*r.rand()),b.h/2+h/2*np.sign(math.sin(u))*abs(math.sin(u))**e*(.94+.06*r.rand())) for u in a],True); m=b.solid(P_,58,26,'bevel',col=('#C9D6DD','#B7C7D0','#D6DEE2')[i%3],rough=.62,coat=.10); f=tex.fb(b.ph,b.pw,sc=7,oc=6,seed=40+i); b.C=np.clip(b.C.astype(np.float32)*(.80+.40*f)[...,None],0,255).astype(np.uint8); b.H+=(f-.5)*5*(m>127); fo='bricolage-grotesque-800'; z=fit(q,fo,118 if n<5 else 104,w-230); b.solid(tpath(q,fo,z,b.w/2+34,b.h/2+z*.35,'c'),-9,3,'pit',col='#27495E',rough=.7); b.solid(tpath(str(i+1),fo,96,86,b.h/2+34,'c'),-9,3,'pit',col=D.L.red[1],rough=.7); D.add(b); drop(D,b,t+.05,d=.46,h=430,come=((r.rand()-.5)*240,-200),spin=(r.rand()-.5)*30); rg=Carve([np.c_[x+(w/2+34)*np.sign(np.cos(np.linspace(0,6.3,90)))*np.abs(np.cos(np.linspace(0,6.3,90)))**.4,y+(h/2+30)*np.sign(np.sin(np.linspace(0,6.3,90)))*np.abs(np.sin(np.linspace(0,6.3,90)))**.4]],t+.03,.25,w=34,depth=9,e=lambda k:1.,soft=.9); D.S.things.insert(0,rg.t)
    if p.o['title']: X,Y=D.loc(0,y0-H_*(.5 if cols==1 else .30)-(110 if cols==1 else 125)); b,_=words_(D,p.o['title'],210,X,Y,max(p.lo,T[0]-.9),1050); pencil(D,[b])
    D.view(0,0,y0/2,1130 if D.tall else 2250 if cols==2 else 1900,H_+(420 if p.o['title'] else 230) if D.tall else 1150,tilt=14); D.decor(*(((-600,1050),(620,-1080)) if D.tall else ((-1250,470),(1250,-470))))
@pic('love, family, home, a question, the way to a goal: many small things become one shape','stones roll together and form a heart, a star, a house, a question mark or an arrow; light wakes in it',least=3.2,half=(700,860),wide=(1050,640),group='dhagax',snd=(('word','stone-touch',-.4,-7.),),shape=('wadne',7),word=('qoys',14))
def qaab(D,p):
    X,Y=D.loc(0,-150 if D.tall else 0); xo=0 if D.tall else -430; X+=xo; R=430 if D.tall else 420; k=p.o['shape']; P_={'wadne':xform(heart_(R*1.75),1,1,X,Y+R*.12),'xiddig':xform(star5(R),1,1,X,Y),'guri':poly([(X-R*.72,Y+R*.80),(X-R*.72,Y-R*.10),(X,Y-R*.80),(X+R*.72,Y-R*.10),(X+R*.72,Y+R*.80)],True),'falaar':poly([(X-R*.95,Y-R*.20),(X+R*.15,Y-R*.20),(X+R*.15,Y-R*.62),(X+R*.98,Y),(X+R*.15,Y+R*.62),(X+R*.15,Y+R*.20),(X-R*.95,Y+R*.20)],True)}.get(k)
    if P_ is None: P_=skia.Path(); P_.addPoly([skia.Point(float(a),float(b)) for a,b in smoothway([(X-R*.46,Y-R*.36),(X-R*.26,Y-R*.80),(X+R*.28,Y-R*.78),(X+R*.46,Y-R*.30),(X+R*.08,Y+R*.06),(X,Y+R*.42)],120)],False)
    m=skia.PathMeasure(P_,False); L_=m.getLength(); n=int(clamp(L_/82,16,46)); r=np.random.RandomState(7); Q=[(lambda q:(q.x(),q.y()))(m.getPosTan(L_*(i+.0)/(n if P_.isLastContourClosed() else n-1))[0]) for i in range(n)]; Q+=[(X,Y+R*.80)] if k not in('wadne','xiddig','guri','falaar') else []; t1=p.T('word',.45); t0=max(p.t0+.6,min(t1-.9,p.t0+1.5)) if p.t0>0 else .4; O=[]
    for i,(x,y) in enumerate(Q): o=pebble(33+13*r.rand(),(D.L.red[0],D.L.red[2],'#F2F5F6',D.L.red[0])[r.randint(4)] if k=='wadne' else (D.L.blue+('#FFC25A',))[r.randint(5)],60+i,1.); an=math.atan2(y-Y,x-X)+.7*(r.rand()-.5); q0=(X+(1150+500*r.rand())*math.cos(an),Y+(1250+500*r.rand())*math.sin(an)); o.W=smoothway([q0,((q0[0]+x)/2+120*r.randn(),(q0[1]+y)/2+120*r.randn()),(x,y)],50); o.t0=t0-.9+.9*r.rand(); o.d=1.5+.5*r.rand(); o.r0=r.rand()*360; O.append(o); D.add(o)
    def f(t):
        for o in O: u=clamp((t-o.t0)/o.d); e=1-(1-u)**2.3; j=e*49; a=int(min(48,j)); q=o.W[a]*(1-(j-a))+o.W[a+1]*(j-a); o.x,o.y=q; o.rot=o.r0+(1-e)*700
    D.tick(f); g=lambda t:smooth((t-t0-1.2)/.9)*(1+(.10*math.exp(-((t-t0)%1.1)*5) if k=='wadne' else .03*math.sin(t*4))); D.S.nears.append(lambda t:[dict(at=(X,Y,240),col=lig('#FFC79A' if k=='wadne' else D.L.light,1.1*g(t)),size=.6,reach=520.,spec=.4)] if g(t)>.01 else [])
    if p.o['word']: b,_=words_(D,p.o['word'],250,*((X,Y+R+330) if D.tall else (X+R+120,Y+80)),max(t1,t0+.9),1000 if D.tall else 900,align='c' if D.tall else 'l'); pencil(D,[b])
    D.view(0,xo+(0 if D.tall else 430),20 if D.tall else 0,1200 if D.tall else 2050,1420 if D.tall else 1130,tilt=15)
# ================================================================ people
def someone(kind,seed,s_=2.0,sit=False): t=Thing(64*s_,64*s_,2.0); person(t,t.w/2,t.h/2,s_*.92,kind,0.,seed,0.,sit); t.H*=.40; return t
SIL={'man':['m0','m2','m3','m4','q0','q1'],'sailor':['m1','m4'],'woman':['w0','w1','w2'],'shawl':['w1','w3','w2'],'child':['k1','k2'],'girl':['k1','k2']}
def shadow_(D,o,nm,k=1.,tall=1.): D.S.who.append(dict(p=silhouette(nm),at=lambda t:(o.x,o.y),s=440./1.74*tall,w=205.,k=lambda t:1. if o.on else 0.))
def steps(D,way,t0,d,w=None):
    """footprints that appear while somebody walks: way = points about 34 units apart"""
    P_=np.asarray(way,float); a=P_.min(0)-70; b=P_.max(0)+70; q=.9; T=Thing(b[0]-a[0],b[1]-a[1],q,(a[0]+b[0])/2,(a[1]+b[1])/2); T.relief=True; T.A[:]=255; f=np.zeros((T.ph,T.pw),np.float32); I=np.full((T.ph,T.pw),9.,np.float32); n=len(P_)
    for i in range(1,n):
        v=P_[i]-P_[i-1]; an=math.atan2(v[1],v[0]); sg=1 if i%2 else -1; x,y=P_[i]+sg*17*np.array([-math.sin(an),math.cos(an)]); u_,v_=(x-a[0])*q,(y-a[1])*q; cv2.circle(I,(int(u_),int(v_)),int(34*q),i/n,-1)
        for dx,rx,ry in ((-7,8.5,6.5),(8,11.5,7.8)): cv2.ellipse(f,(int((u_+dx*math.cos(an)*q)*8),int((v_+dx*math.sin(an)*q)*8)),(int(rx*q*8),int(ry*q*8)),math.degrees(an),0,360,1.,-1,cv2.LINE_AA,3)
    g=cv2.GaussianBlur(f,(0,0),1.8); H0=(-9*g+5*np.clip(cv2.GaussianBlur(f,(0,0),6)*1.9-g*1.6,0,1)).astype(np.float32); T.early=True; st=[None]
    def up(t):
        k=int(clamp((t-t0)/d)*n)
        if k==st[0]: return
        st[0]=k; T.H=H0*(I<k/n); T.mip=None
    T.up=up; up(-9.); D.S.things.insert(0,T); return T
def walker(D,kind,seed,way,t0,d,s_=2.2):
    o=someone(kind,seed,s_); P_=np.asarray(way,float); n=len(P_); D.add(o)
    def f(t): k=clamp((t-t0)/d)*(n-1); i=int(min(n-2,k)); q=P_[i]*(1-(k-i))+P_[i+1]*(k-i); v=P_[min(n-1,i+2)]-P_[max(0,i-1)]; mv=t0<t<t0+d; o.x,o.y=q[0],q[1]+(1.6*math.sin(t*7) if mv else 0); o.rot=math.degrees(math.atan2(v[1],v[0]))+(6*math.sin(t*7) if mv else 3*math.sin(t*.6))
    D.tick(f); f(t0-1); shadow_(D,o,SIL.get(kind,SIL['man'])[seed%len(SIL.get(kind,SIL['man']))]); return o
@pic('alone, with yourself, to think, silence, nobody understands you','one person stands in the sand, seen from above, with a long shadow; footprints lead to him; rings run out from him',least=3.0,half=(720,900),wide=(1250,680),group='qof',snd=(('word','writing-chalk-write',.05,-7.),),word=('keligaa',12),line=('',24),who=('nin',5))
def keligaa(D,p):
    L=D.L; PX,PY=D.loc(*((130,190) if D.tall else (520,40))); me=someone('shawl' if p.o['who'].startswith('na') else 'man',77,2.4); me.x,me.y,me.rot=PX,PY,200.; D.add(me); shadow_(D,me,'w1' if p.o['who'].startswith('na') else 'm0',tall=1.06); wy=smoothway([(PX-1500,PY+900),(PX-900,PY+640),(PX-420,PY+250),(PX-40,PY+14)],42); steps(D,wy,-99.,1.); t1=p.T('word',.18); a,w=words_(D,p.o['word'],440,*(D.loc(0,-560) if D.tall else D.loc(-540,60)),t1,1060 if D.tall else 1000); cs=[a]
    if p.o['line']: b,_=words_(D,p.o['line'],175,*(D.loc(0,-330) if D.tall else D.loc(-540,300)),max(p.T('line',.6),t1+a.d+.1),1060 if D.tall else 1000); cs.append(b)
    pencil(D,cs); te=t1+a.d*.7; [D.S.things.insert(0,Carve([ring(PX,PY,95+i*64,i*40)],te+.36*i,.75,w=24,depth=8.5*(1-.07*i),bank=.5,q=.8,e=SOFT).t) for i in range(5 if D.tall else 6)]; D.tick(lambda t:setattr(me,'rot',200.+4*math.sin(t*.6))); D.view(0,0,-90 if D.tall else 0,1230 if D.tall else 2250,1500 if D.tall else 1130,tilt=9)
@pic('many people, society, everybody around you, a community, friends who come, to be seen','people come from all sides over the sand and stand around one',least=3.4,half=(800,960),wide=(1350,700),group='qof',snd=(('word','writing-chalk-write',.05,-7.),),word=('dadka',12),many=('haa',4))
def dad(D,p):
    PX,PY=D.loc(0,60 if D.tall else 0); r=np.random.RandomState(21); me=someone('man',77,2.3); me.x,me.y=PX,PY; D.add(me); shadow_(D,me,'m0',tall=1.06); t0=max(p.t0+.6,p.T('word',.35)-.6) if p.o['word'] else p.t0+.7; kinds=['man','woman','shawl','man','man','woman','sailor','man','shawl','woman']; Q=[]; O=[]; n=0; yw=PY-(960 if D.tall else 640)
    for R,m in (((430,7),(640,11),(850,14)) if p.o['many']!='maya' else ((420,7),)):
        for i in range(m):
            a=i*2*math.pi/m+R*.013+.22*r.randn(); q=R+40*r.randn(); x,y=PX+q*(.86 if D.tall else 1.35)*math.cos(a),PY+q*(1.06 if D.tall else .72)*math.sin(a)
            if any((x-u)**2+(y-v)**2<118**2 for u,v in Q) or (p.o['word'] and y<yw+190): continue
            Q.append((x,y)); kd=kinds[n%10]; o=someone(kd,400+n,1.9+.16*r.rand()); d=np.array([x-PX,(y-PY)*1.1]); d/=np.linalg.norm(d); st=np.array([x,y])+d*(560+420*r.rand())+np.array([-d[1],d[0]])*150*r.randn(); o.W=smoothway([tuple(st),((st[0]+x)/2+60*r.randn(),(st[1]+y)/2+60*r.randn()),(x,y)],90); o.t0=t0-1.0+.75*r.rand(); o.d=1.9+.7*r.rand(); o.i=n; D.add(o); O.append(o); shadow_(D,o,SIL[kd][r.randint(len(SIL[kd]))],tall=.92+.12*r.rand()); n+=1
    def f(t):
        for o in O:
            k=1-(1-clamp((t-o.t0)/o.d))**1.7; j=k*89; i=int(min(88,j)); q=o.W[i]*(1-(j-i))+o.W[i+1]*(j-i); v=o.W[min(89,i+1)]-o.W[max(0,i-1)]; mv=k<.985; ph=t*7+o.i; tg=math.degrees(math.atan2(PY-q[1],PX-q[0])); o.on=k>0; o.x,o.y=q[0],q[1]+(1.6*math.sin(ph) if mv else 0); o.rot=tg+(7*math.sin(ph) if mv else 0)
        me.rot=158.+3*math.sin(t*.6)
    D.tick(f); f(p.t0)
    if p.o['word']: b,_=words_(D,p.o['word'],260,PX,yw+60,max(p.T('word',.35),p.t0+.9),1000); pencil(D,[b])
    D.view(0,0,-40 if p.o['word'] and D.tall else 40 if D.tall else -20,1330 if D.tall else 2450,1750 if D.tall else 1330,tilt=6)
@pic('a way from here to there, a journey, step by step, somebody who does not give up','somebody walks through the sand from one word to another and leaves footprints',least=3.6,half=(720,1000),wide=(1350,640),group='qof',snd=lambda S,p,e,F:S.row('step-grass',[p.t0+.9+.40*i for i in range(int(max(1,(p.end-p.t0-1.6)/.40)))],db=-13.),start=('bilow',12),end=('hadaf',12),who=('nin',5))
def raad(D,p):
    pts=[D.loc(*q) for q in (((-340,470),(-60,350),(320,230),(350,20),(-40,-120),(-280,-290),(40,-440)) if D.tall else ((-1080,240),(-700,330),(-330,60),(60,-80),(430,130),(760,150),(1060,-70)))]; wy=smoothway(pts,64 if D.tall else 74); a=p.t0+.55 if p.t0>0 else .2; te=max(a+2.0,min(p.hi+.1,p.T('end',.8)+.2)); steps(D,wy,a,te-a); walker(D,'shawl' if p.o['who'].startswith('na') else 'man',78,wy,a,te-a); b,_=words_(D,p.o['start'],230,*(D.loc(-150,700) if D.tall else D.loc(-1000,520)),max(p.t0+.4,p.T('start',.05)),800 if D.tall else 640); c,_=words_(D,p.o['end'],330,*(D.loc(60,-600) if D.tall else D.loc(950,-260)),te-.35,1000 if D.tall else 780,lit=0); g=lambda t:smooth((t-te-.2)/.8); shine(D,c,g); pencil(D,[b,c]); D.view(0,0,30 if D.tall else 40,1180 if D.tall else 2500,1600 if D.tall else 1150,tilt=9)
@pic('a choice, two ways, what if, a decision','a way in the sand parts; a word at the end of each; somebody walks and takes one',least=3.8,half=(760,1000),wide=(1300,680),group='qof',snd=(('left','writing-chalk-write',.05,-8.),('right','writing-chalk-write',.05,-8.)),left=('shaki',10),right=('kalsooni',10),take=('midig',6))
def wadiiqo(D,p):
    f=lambda *q:D.loc(*q); B=[f(0,760),f(-10,480),f(6,200)] if D.tall else [f(0,560),f(-10,380),f(6,170)]; Lf=B[1:]+([f(-90,20),f(-270,-190),f(-330,-470)] if D.tall else [f(-160,20),f(-520,-80),f(-920,-120)]); Rt=B[1:]+([f(100,20),f(290,-230),f(330,-600)] if D.tall else [f(170,20),f(530,-80),f(930,-120)]); t0=p.t0+.35 if p.t0>0 else -1.; [D.S.things.insert(0,c.t) for c in (Carve([smoothway(B[:1]+Lf,130)],t0,1.4,w=64,depth=13,q=.8),Carve([smoothway([B[1]]+Rt[1:],110)],t0+.5,1.2,w=64,depth=13,q=.8))]; tl,tr=p.T('left',.15),p.T('right',.40); a,_=words_(D,p.o['left'],230,*(f(-270,-590) if D.tall else f(-980,-290)),tl,540,lit=0 if not p.o['take'].startswith('mi') else None); b,_=words_(D,p.o['right'],230,*(f(290,-730) if D.tall else f(980,-290)),max(tr,tl+.6),620,lit=0 if p.o['take'].startswith('mi') else None); pencil(D,[a,b]); go=Rt if p.o['take'].startswith('mi') else Lf; wy=smoothway(B[:1]+go,56); ts=max(p.t0+.9,min(p.hi-2.0,tr+.2)); te=min(p.end+.6,ts+3.2); steps(D,wy,ts,te-ts); walker(D,'man',78,wy,ts,te-ts); g=lambda t:smooth((t-ts-1.6)/.9); shine(D,b if p.o['take'].startswith('mi') else a,g); D.view(0,0,-20 if D.tall else 60,1230 if D.tall else 2500,1640 if D.tall else 1230,tilt=10)
def _front(): return np.array(people_()['front'])
@pic('what is inside a person: the soul, faith in oneself, who you really are, strength','the outline of a person is drawn in the sand; a light wakes in the chest and runs out in fine lines',least=3.8,half=(720,1000),wide=(1250,700),group='qof',snd=(('word','shimmer-medium-soft',-.2,-12.),),word=('gudaha',12))
def gudaha(D,p):
    s=430. if D.tall else 400.; bx,by=D.loc(*((0,330) if D.tall else (440,170))); O=_front()*s+[bx,by]; O=np.vstack([[O[0][0]-4,O[0][1]+60],O,[O[-1][0]+4,O[-1][1]+60]]); O=np.array(smoothway([tuple(q) for q in O[::6]]+[tuple(O[-1])],420)); t1=max(p.t0+1.6,min(p.T('word',.45),p.end-1.7)); ol=Carve([O],p.t0+.35 if p.t0>0 else -.6,1.5,w=27,depth=14,e=lambda k:k*.4+.6*k*k*(3-2*k),soft=.008); D.S.things.insert(0,ol.t); HE=np.array([bx,by+.183*s-60]); r=np.random.RandomState(4); F_=_front(); i_=np.linspace(8,len(F_)-9,130).astype(int); sg=np.linspace(0,1,60)[:,None]; ln=[]
    for (x,y),q in zip(F_[i_],.80+.17*r.rand(130)**.6):
        c0=np.array([0.,-.962]) if y<-.45 else np.array([0.,.183]); e=c0+(np.array([x,y])-c0)*q; h=np.array([0.,.183-60/s]); p1,p2=(np.array([np.clip(e[0]*.16,-.17,.17),-.29]),np.array([e[0]*.62,min(-.619,e[1]+.28)])) if y<-.45 else (np.array([e[0]*.34,-.178*(1 if y<.132 else .2)]),e+np.array([-e[0]*.30,-.112])); ln.append(((1-sg)**3*h+3*(1-sg)**2*sg*p1+3*(1-sg)*sg*sg*p2+sg**3*e)*s+[bx,by])
    ly=Carve(ln,t1-.55,1.55,w=7,depth=3.6,bank=.15,q=1.1,soft=.05,when=[(t1-.55+.10*r.rand(),t1+.45+.50*r.rand()) for _ in ln]); D.S.things.insert(1,ly.t); gl=Thing(ly.t.w,ly.t.h,1.1,ly.t.x,ly.t.y,drape=1.); gl.C[:]=bgr8(D.L.light); gl.mat(None,.5,0,1.,0); G0=np.exp(-(ly.r/2.6)**2)*(.35+.65*np.clip(1-ly.R*.6,0,1)); co=Thing(640,640,1.,*HE,drape=1.); co.C[:]=bgr8('#EAFBFF'); co.mat(None,.5,0,1.,0); y2,x2=np.mgrid[0:co.ph,0:co.pw].astype(np.float32); d2=np.hypot(x2-320,y2-320); C0=np.exp(-(d2/40.)**1.7)+.34*np.exp(-(d2/120.)**1.5); gl.early=co.early=True; glow=lambda t:smooth((t-t1+.60)/.8)*(1+.05*math.sin(t*9))
    def upg(t):
        k=glow(t); u=(t-ly.t0)/ly.d; gl.on=k>.01
        if gl.on: pu=.62+.38*np.cos(2*np.pi*(ly.R*1.6-(t-t1)*.75)); gl.A=(np.clip(G0*pu*np.clip((u-ly.R)/.05+.5,0,1)*k,0,1)*250).astype(np.uint8); gl.mip=None
    def upc(t):
        k=glow(t); co.on=k>.01
        if co.on: co.A=(np.clip(C0*k,0,1)*255).astype(np.uint8); co.mip=None
    gl.up=upg; co.up=upc; D.S.add(gl,co); D.S.nears.append(lambda t:[dict(at=(*HE,90),col=lig(D.L.light,1.25*glow(t)),size=.6,reach=240.,spec=.3),dict(at=(*HE,300),col=lig(D.L.light,.7*glow(t)),spec=.3,size=.6,reach=640.)] if t>t1-.7 else [])
    w,_=words_(D,p.o['word'],330,*(D.loc(0,-640) if D.tall else D.loc(-620,120)),t1-.10,1000 if D.tall else 890,lit=0); shine(D,w,glow); pencil(D,([ol] if p.t0>0 else [])+[w]); D.view(0,0,-70 if D.tall else 0,1180 if D.tall else 2200,1700 if D.tall else 1230,tilt=8)
@pic('papers, names, what others know about you: identity, documents, what is only outside','passport, cards and papers with his picture fall into the sand; at the end the wind covers them',least=4.2,half=(760,980),wide=(1300,700),group='warqad',snd=lambda S,p,e,F:(S('playing-card-slide',p.t0+1.1,db=-4.),S('foley-paper-slide',p.t0+1.5,db=-6.),S.bed('wind',p.end-1.7,p.end,db=1.,fade=(.7,.5)) if p.o['wind']!='maya' else 0),card=('KAARKA AQOONSIGA',20),book=('BAASABOOR',12),paper=('SHARCI',12),name=('Magacaaga',14),wind=('haa',4))
def aqoonsi(D,p):
    F=D.F; X,Y=D.loc(0,-150 if D.tall else -90); f=(lambda a,b:(X+a,Y+b)); W_=[passport(title=p.o['book'].upper(),rot=-9.,z=4),letter(title=p.o['paper'].upper(),rot=6.,z=4),minicard(0,rot=-13.,z=3),minicard(1,rot=9.,z=3),idcard(top=p.o['card'].upper(),name=p.o['name'],rot=-3.,z=16.)]; A=((-300,-420),(330,-340),(-330,380),(330,430),(0,120)) if D.tall else ((-560,-60),(520,-40),(-250,330),(290,350),(0,30)); T0=p.t0+.95 if p.t0>0 else .3; te=[T0+q for q in (0.,.35,.7,.85,1.25)]; tn=max(T0+1.9,min(p.end-1.6,p.T('name',.6)))
    for o,(a,b) in zip(W_,A): o.x,o.y=f(a,b); o.p=(o.x,o.y,o.rot,o.z); D.add(o)
    ic=W_[4]
    def g(t):
        for o,t0 in zip(W_,te): k=clamp((t-t0)/.70); e=1-ENTER(k); o.on=k>0; o.x,o.y,o.rot,o.z=o.p[0]+210*e,o.p[1]-560*e,o.p[2]+24*e,o.p[3]+30*min(1,e*1.6); o.sc=1+.20*e; o.al=min(1.,k*5)
        if ic.on and not F.faceless: ic.show(F.foot(int(round(t*F.fps))),F.face)
    D.tick(g); g(p.t0); nm,_=words_(D,p.o['name'],300,X,Y+(900 if D.tall else 700),tn,1050); pencil(D,[nm])
    if p.o['wind']!='maya': tw=p.end-1.55; heap(D,X,Y+60,1000 if D.tall else 1450,900 if D.tall else 640,44.,35)(lambda t:smooth((t-tw)/1.9)*1.0); gu=Gust(lambda t:math.sin(math.pi*clamp((t-tw+.35)/2.6))**1.3 if tw-.35<t<tw+2.25 else 0.,col=tuple(F.sandcol)); D.over.append(lambda x,c,t:gu(x,t,c))
    D.view(0,0,10 if D.tall else 60,1290 if D.tall else 2200,1750 if D.tall else 1330,tilt=14)
@pic('something that grows out of little: patience, learning, a family, hope','a tree is drawn branch by branch, small stones become its leaves',least=3.6,half=(720,960),wide=(1150,700),group='dhagax',snd=(('word','writing-chalk-write',.05,-7.),),word=('dulqaad',14),line=('',22))
def geed(D,p):
    X,Y=D.loc(*((0,360) if D.tall else (420,470))); h=1050 if D.tall else 1000; S_,T_=tree_(X,Y,h,11,6); mx=max(d for _,d,_ in S_); a=p.t0+.45 if p.t0>0 else .1; du=max(1.6,min(3.0,(p.b-p.a)*.55)); st=[q for q,_,_ in S_]; wh=[(a+(mx-d)*du/(mx+1.),a+(mx-d)*du/(mx+1.)+du/(mx+1.)*1.5) for _,d,_ in S_]
    for dd in range(mx+1):
        q=[(s,w) for (s,d,_),w in zip(S_,wh) if d==dd]
        if q: D.S.things.insert(0,Carve([s for s,_ in q],min(w[0] for _,w in q),max(w[1] for _,w in q)-min(w[0] for _,w in q),w=9+6.5*dd,depth=7+1.6*dd,when=[w for _,w in q],soft=.05).t)
    r=D.r; r.shuffle(T_)
    for i,(x,y,_) in enumerate(T_[:52]): o=pebble(17+15*r.rand(),(D.L.blue[0],D.L.blue[1],'#FFC25A',D.L.blue[3])[i%4],i,1.); o.x,o.y=x+(r.rand()-.5)*34,y+(r.rand()-.5)*34; D.add(o); drop(D,o,a+du*.75+1.3*i/52,d=.34,h=240,come=(40,-90))
    b,_=words_(D,p.o['word'],270,*(D.loc(0,660) if D.tall else D.loc(-560,80)),p.T('word',.40),1000 if D.tall else 850); cs=[b]
    if p.o['line']: c,_=words_(D,p.o['line'],160,*(D.loc(0,860) if D.tall else D.loc(-560,290)),max(p.T('line',.7),b.t0+b.d+.1),1000 if D.tall else 850); cs.append(c)
    pencil(D,cs); D.view(0,0,30 if D.tall else 0,1200 if D.tall else 2150,1740 if D.tall else 1230,tilt=10)
# ================================================================ he is in the picture
@pic('who speaks; he himself; a quiet moment with him','he on a tablet in the sand, rings are drawn around it, his name under it',him=True,group='isaga',snd=(('name','writing-chalk-write',.05,-7.),),name=('',14),line=('',24))
def isaga(D,p):
    W,H=D.F.W/2+46,D.F.H/2+46; q=lambda g:np.array(smoothway([(-W-g,0),(-W-g,-H*.86-g*.6),(-W*.80-g*.5,-H-g),(0,-H-g),(W*.80+g*.5,-H-g),(W+g,-H*.86-g*.6),(W+g,0),(W+g,H*.86+g*.6),(W*.80+g*.5,H+g),(0,H+g),(-W*.80-g*.5,H+g),(-W-g,H*.86+g*.6),(-W-g,0)],240)); [D.S.things.insert(0,Carve([q(70+i*76)],p.t0+.5+.35*i,1.3,w=24,depth=10-1.6*i,q=.8,e=SOFT).t) for i in range(3)]; cs=[]; y0=H+(430 if D.tall else 380)
    if p.o['name']: a,_=words_(D,p.o['name'],280,0,y0,p.T('name',.35),1000); cs.append(a)
    if p.o['line']: b,_=words_(D,p.o['line'],150,0,y0+200,max(p.T('line',.6),p.t0+1.6),1100); cs.append(b)
    cs and pencil(D,cs); D.S.zoom=lambda t:smooth((t-p.t0-.3)/.8)*(1-smooth((t-p.end+.3)/.8)); D.S.near_=(1.10,.40); D.legs.append((D.leave,2.1,(Cam(0,500 if cs else 120,.68,10,-1.5) if D.tall else Cam(0,360,.56,9,-1.) if len(cs)>1 else Cam(0,300 if cs else 90,.62,9,-1.)))); D.first=False; D.ys['isaga']=1290. if D.tall and cs else 1665. if D.tall else 697. if len(cs)>1 else 745.
@pic('call to action: follow, like, comment, share, write to me','he on a tablet in the sand, flat stones under it sink on the word and light up',him=True,group='isaga',snd=(('buttons','stone-touch',.10,-3.),),buttons=(['FOLLOW'],(12,1,3)))
def raac(D,p):
    B_=p.o['buttons']; T=p.Ts('buttons',.35,.8); n=len(B_); r=D.r; fo='bricolage-grotesque-800'
    for i,(q,t) in enumerate(zip(B_,T)):
        w,h=min(920 if D.tall or n<3 else 700,330+92*len(q)),230; x,y=((0,1240+i*275)) if D.tall else ((i-(n-1)/2)*760,800); b=Thing(w+20,h+20,1.6,x=x,y=y,rot=(r.rand()-.5)*3); a=np.linspace(0,2*np.pi,26)[:-1]; e=.34; P_=spline([(b.w/2+w/2*np.sign(math.cos(u))*abs(math.cos(u))**e*(.97+.03*r.rand()),b.h/2+h/2*np.sign(math.sin(u))*abs(math.sin(u))**e*(.95+.05*r.rand())) for u in a],True); m=b.solid(P_,58,26,'bevel',col='#2C5871',rough=.5,coat=.22); f=tex.fb(b.ph,b.pw,sc=7,oc=6,seed=40+i); b.C=np.clip(b.C.astype(np.float32)*(.80+.40*f)[...,None],0,255).astype(np.uint8); z=fit(q.upper(),fo,128,w-150,.02); tp=tpath(q.upper(),fo,z,b.w/2,b.h/2+z*.355,'c',.02); b.solid(tp,-9,3,'pit',col='#9FC4D6',rough=.7); c=Thing(b.w,b.h,1.6,x=x,y=y,rot=b.rot,drape=1.); c.C[:]=bgr8(D.L.light); c.mat(None,.5,0,1.,0); M=c.mask(tp); c.early=True; D.add(b); D.S.add(c)
        def up(tt,c=c,M=M,t0=t): k=smooth((tt-t0)/.35); c.on=k>.01; c.A=(M*k).astype(np.uint8) if c.on else c.A; c.mip=None
        c.up=up; D.tick(lambda tt,b=b,t0=t:setattr(b,'z',-20*math.sin(math.pi*clamp((tt-t0)/.40)))); D.S.nears.append(lambda tt,x=x,y=y,t0=t:[dict(at=(x,y,200),col=lig(D.L.light,.8*smooth((tt-t0)/.4)),size=.6,reach=420.)] if tt>t0 else [])
    c=Cam(0,455+92*n,.71-.035*n,10,-1.5) if D.tall else Cam(0,255,.64,9,-1.); D.S.zoom=lambda t:smooth((t-p.t0-.3)/.8)*(1-smooth((t-p.end+.3)/.8)); D.S.near_=(1.10,.40); D.legs.append((D.leave,2.0,c)); D.first=False; D.ys['raac']=1240.-60*n if D.tall else 705.
