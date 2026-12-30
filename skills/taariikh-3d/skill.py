"""Taariikh 3D: true stories as real places in space: night sea, lit round windows of brass, harbours, wet stone, lamps, a study with a globe; people without faces in the clothes of their time."""
from studio.room import *; from studio.room import _mul,_roundfoot
from studio.ships import *; from studio.ships import _side
from studio import folk as _folk, more as _more
from studio.places import spot,flag_art,flag_name,FLAGS
from studio.skill import Skill
SER='young-serif-400'; WARM='#FFC27A'; ICE='#9FC2E8'; BRASS='#D6A650'
SK=Skill('taariikh-3d','Taariikh 3D','3D',(SER,SER),'line',accent='#FFB866',run=1,rs=1.,first=1.7,
  look='real places in space at night or at dusk: deep blue air, one warm light (lamps, lit round windows of brass), wet stone, wood, brass, sea; small people without faces in the clothes of their time; classic serif letters on brass and stone',
  good='true stories, history, events, countries, journeys, disasters, famous people',second=('#FF8E5A',),colours='the warm light takes your first colour if it is warm; the night stays blue',place=whole,
  into=(circle((540,900),'#D6A650',15.),1.3),turn=lambda F,i:((soft(16),1.05) if i%3==0 else (circle(((420,820),(700,900))[i%2] if F.tall else ((760,520),(1180,540))[i%2],'#D6A650',13.),1.25) if i%3==1 else (soft(24),1.15)))
pic=SK.pic; ZIN=lambda f,e=GO:(lambda k:1-(f**(1-e(clamp(k)))-1)/(f-1)); ZOUT=lambda f,e=GO:(lambda k:(f**e(clamp(k))-1)/(f-1))
F=None; W,H=1080,1920; NOW=[None]; WF=[1.,(0,0,0),(0,0,0)]; SET=['soomaali']; HIM=[False]; SL={}; CYC=[0]
_World,_Eye=World,Eye
def World(F_,**k): S=_World(F_,**k); return Later(S,NOW[0]) if NOW[0] else S
def Eye(at,to,fov=35,*a):
    k,da,dt=WF; return _Eye(tuple(float(x+y) for x,y in zip(at,da)),tuple(float(x+y) for x,y in zip(to,dt)),fov*k,*a)
Eye.mix=_Eye.mix
def begin(D,*K,rate=.8,stop=None,wide=(.72,(0,0,0),(0,0,0)),people=None):
    """the seconds of the film for this picture; the lens for the wide format"""
    global F,W,H; F=D.F; W,H=F.W,F.H; NOW[0]=warp(*K,rate=rate,stop=stop) if K else None; WF[:]=[1.,(0,0,0),(0,0,0)] if D.tall else list(wide); HIM[0]=D.him; CYC[0]=0; SL.clear()
    if people: SET[0]=people if people in SETS else 'soomaali'
    return NOW[0]
SOM=dict(dame='gabadh',dame2='hooyo',dame3='gabadh2',miss='gabadh',gent='nin',gent2='oday',worker='nin_macawis',boy='wiil',girl='gabadh_yar',sailor='nin',officer='nin',hosono='nin')
ARB=dict(dame='abaya',dame2='abaya',dame3='abaya',miss='abaya',gent='thobe',gent2='thobe',worker='thobe',boy='wiil',girl='gabadh_yar',sailor='nin',officer='thobe',hosono='thobe')
SETS=dict(soomaali=SOM,carab=ARB,yurub={}); VEIL=('#3A5F58','#7A3340','#2E3A5E','#8A5A34','#1A1A22','#5A3A6A','#6A5A2E','#2F6A7A')
def Sfolk(S,kind='nin',*a,**q):
    m=SETS[SET[0]].get(kind)
    if m:
        [q.pop(k,None) for k in ('hat','a','hc','b','band','flower','hair','lip')]; kind=m; CYC[0]+=1
        if m in('gabadh','hooyo','gabadh2'): q['a']=VEIL[(CYC[0]*3+len(m))%8]; q['b']=cmix(q['a'],'#000000',.35)
        elif m=='nin': q['a']=('#E9E2D2','#C9D3DA','#D8C7A6','#B9C4B4')[CYC[0]%4]; q['b']=q['a']
    return _folk.Sfolk(S,kind,*a,**q)
def tall(k): k=SETS[SET[0]].get(k,k); u=_folk.WHO[k]; return (1.62 if u['body'] in('dress','jilbab') else 1.74)*u.get('size',1.)
PEO=dict(people=('soomaali',9)); PS='people = soomaali, carab or yurub: how the people look. '
def lit(it,f):
    it.skin=it.skin.but(); e=it.skin.k['em'] or 1.; c=it.skin.col.copy()
    def g(t): v=f(t); it.on=v>.012; it.skin.k.__setitem__('em',e*v); it.skin.col=c*(.05+.95*min(1.,v))
    return g
def along(m,a,b):
    """a shape made along x (its middle at 0) laid from a to b, its top up"""
    a,b=np.asarray(a,float),np.asarray(b,float); d=unit(b-a); z=unit(np.cross(d,[0,1,0])); y=np.cross(z,d); Q=np.stack([d,y,z],1); q=Mesh(m.P@Q.T.astype(np.float32)+((a+b)/2).astype(np.float32),m.N@Q.T.astype(np.float32),m.T,m.I); return q
def pane(col='#FFBE6A',k=1.9,n=96):
    """the light in a round window: bright in the middle, a cross of brass, a curtain"""
    y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; d=np.hypot(x,y); a=bgr(col)[None,None]*(1.0-.42*np.clip(d,0,1)**2.2)[...,None]; a*=np.where((np.abs(x)<.045)|(np.abs(y)<.045),.45,1.)[...,None]; return Skin(img=np.ascontiguousarray(np.dstack([a.clip(0,255).astype(np.uint8),(np.clip((1-d)*n/3,0,1)*255).astype(np.uint8)])),emit=k,rough=.3,cut=True)
def panes(P_,r=.15,z=.010):
    q=[]
    for x,y in P_: m=card(2*r,2*r); q.append((m,(x,y,z)))
    return merge(*q)
zr=lambda r,l,b=0.,n=28:rodm(r,l,n,b).moved(rot=(90,0,0))
def B(q): q=clamp(q); return 1+2.2*(q-1)**3+1.2*(q-1)**2
def plates(col='#1B2433',seed=2,n=512,wide=6.4,tall=3.2):
    """riveted plates of a ship: overlapping rows, joints, rivets, a little salt and rust"""
    h=n//2; yy,xx=np.mgrid[0:h,0:n].astype(np.float32); u,v=xx/n*wide,yy/h*tall; r=R_(seed); H_=np.zeros((h,n),np.float32); rows=2
    for j in range(rows):
        y0=j*tall/rows; d=(v-y0)%tall; H_+=np.where(d<tall/rows,.016*np.clip(1-d/.05,0,1)*0+.012*(d<.09),0)
        for i in range(2): xj=(i*wide/2+(j%2)*wide/4)%wide; H_+=np.where((v>=y0)&(v<y0+tall/rows)&(np.abs((u-xj+wide/2)%wide-wide/2)<.05),.010,0)
    for j in range(rows):
        for yo in (.030,.062): 
            d=np.hypot(((u+.05)%.10)-.05,((v-(j*tall/rows+yo)+tall/2)%tall-tall/2)); H_+=.007*np.clip(1-(d/.018)**2,0,1)
    f=tex.fb(n,sc=5,oc=5,seed=seed)[:h]; g=tex.fb(n,sc=22,oc=3,seed=seed+3)[:h]; a=bgr(col)[None,None]*(.72+.40*f+.22*g)[...,None]; k=np.clip((f-.60)*3.,0,1)*np.clip((g-.5)*3,0,1); a=a*(1-.35*k[...,None])+bgr('#5A3A2A')*.35*k[...,None]
    return Skin(img=np.ascontiguousarray(a.clip(0,255).astype(np.uint8)),bump=cv2.GaussianBlur(H_,(0,0),.7).astype(np.float32),rough=.42,coat=.25,size=(wide) )
def portrings(P_,r=.155): return merge(*[(lathe([(r*.86,0),(r*1.02,0),(r*1.28,.012),(r*1.24,.034),(r*1.02,.044),(r*.90,.036),(r*.86,.010)],22).moved(rot=(90,0,0)),(x,y,.0)) for x,y in P_])
def discs(P_,r=.15,z=.006): return merge(*[(lathe([(1e-4,0),(r,0),(r,.003),(1e-4,.003)],18).moved(rot=(90,0,0)),(x,y,z)) for x,y in P_])

def window_him(S,c,r0,z=.0,n=None,him_h=None,br='#D6A650'):
    """a round brass window. With a speaker he goes on speaking in it; without one it is lit from inside. c = its middle, r0 = its radius"""
    k=r0/.312; put=(lambda m,sk,at,**q:n.put(m,sk,at,**q)) if n is not None else (lambda m,sk,at,**q:S.add(m,sk,at,**q)); F_=F; BR_=Skin(br,rough=.27,metal=1.); R=r0
    if HIM[0]:
        a=put(card(2.06*r0,2.06*r0),Skin(img=np.zeros((8,8,4),np.uint8),emit=1.,rough=.2,cut=True),(c[0],c[1],z+.004),shadow=False); real=S.S if isinstance(S,Later) else S; real.ticks.append(lambda t:a.skin.paint(_roundfoot(F_,F_.foot(int(round(t*F_.fps))),1.22,620)))
    else: a=put(card(2.06*r0,2.06*r0),pane('#FFC47A',1.7,220),(c[0],c[1],z+.004),shadow=False)
    put(lathe([(R*.985,0),(R*1.06,0),(R*1.24,.018*k),(R*1.22,.055*k),(R*1.05,.070*k),(R*.985,.060*k)],80).moved(rot=(90,0,0)),BR_,(c[0],c[1],z+.002)); put(merge(*[(lathe([(1e-4,0),(.018*k,0),(.016*k,.010*k),(1e-4,.014*k)],14).moved(rot=(90,0,0)),(R*1.145*math.sin(v),R*1.145*math.cos(v),.055*k)) for v in np.linspace(0,2*np.pi,13)[:-1]]),BR_,(c[0],c[1],z)); return a
DIG=dict(zip('0123456789',(('01110','10001','10001','10001','10001','10001','01110'),('00100','01100','00100','00100','00100','00100','01110'),('01110','10001','00001','00110','01000','10000','11111'),('11111','00010','00100','00010','00001','10001','01110'),('00010','00110','01010','10010','11111','00010','00010'),('11111','10000','11110','00001','00001','10001','01110'),('00110','01000','10000','11110','10001','10001','01110'),('11111','00001','00010','00100','01000','01000','01000'),('01110','10001','10001','01110','10001','10001','01110'),('01110','10001','10001','01111','00001','00001','01110'))))
G=.62
def night(ground='#05070B',fog=.012,low=5.,mirror=None,k=.55,fill=1.25):
    sk_=sky('#03060D','#070F1F','#12233E',ground=ground,stars=0.,k=k); S=World(F,sky=sk_,env=sk_.env(1.5),fill=fill,shine=1.2,fog=fog,fogc='#0B1424',low=low); Sstars(S,k=1.6); S.look=dict(vig=.30,bloom=.13,exp=1.12,con=1.06); S.sway=(.004,.30); S.sres=1536; S.near=.12
    if mirror is not None: S.mirror=mirror
    return S
def brass(S,txt,at,w,h,n=None,size=None,rot=(0,0,0),sub='',move=None,ink='#2A1A08',col='#D8B062'):
    """a plate of brass with engraved letters"""
    N_=n or Nest(S,(0,0,0)); a=printed(w*100,h*100,lambda cv:(cv.drawRect(skia.Rect.MakeWH(w*100,h*100),skia.Paint(Shader=lin((0,0),(w*100,h*100),['#E9C67E','#C8983E','#E2BC70','#B98630'],[0,.4,.7,1]))),cv.drawRect(skia.Rect.MakeXYWH(w*2.4,w*2.4,w*95.2,h*100-w*4.8),stroke('#5A3A12',h*1.6,.8)),cv.drawPath(tpath(txt,SER,(z:=fit(txt,SER,size or h*(52 if not sub else 40),w*100-w*14,.05)),w*50,h*(50 if not sub else 40)+z*.36,'c',.05),fill(ink)),sub and cv.drawPath(tpath(sub,SER,(y:=fit(sub,SER,h*21,w*100-w*16,.06)),w*50,h*78,'c',.06),fill(ink,.85))),900./max(w*100,1.))
    N_.put(box(w+.02*w,h+.02*w,.03*max(w,.4),.006),gold('#C99A48'),(at[0],at[1]-h/2-.01*w,at[2]-.015*max(w,.4)),rot,move=move); return N_.put(card(w,h),Skin(img=np.ascontiguousarray(a[...,:3]),rough=.28,metal=.55,coat=.4),(at[0],at[1],at[2]+.004),rot,move=move,shadow=False)
def hull(S,y1=15.3,w=46):
    S.add(wall(w,y1+.6),plates('#1C2536'),(0,0,0)); S.add(box(w,.14,.10,.02),paint('#C9A45A',.4,.4),(0,y1,.04)); S.add(wall(w,2.2),paint('#E8E4DA',.5,.2),(0,y1+.6,-.02)); n=int(w/2/.95)-1; S.add(merge(*[(card(.44,.62),(x*.95,y1+1.6,.0)) for x in range(-n,n+1) if (x*7)%5]),glow('#FFC47C',1.5),shadow=False); S.add(merge(*[(rodm(.022,1.05,8),(x*.9,y1+2.8,-.10)) for x in range(-n,n+1)],(box(w*.96,.05,.05,.01),(0,y1+3.8,-.10)),(box(w*.96,.025,.025,.005),(0,y1+3.4,-.10))),paint('#E8E4DA',.5,.2))


@pic('a year, a number the story is about; the beginning of the story, a date','the round windows in the side of a great ship light up one after another and write the number (at most 4 figures)',least=3.2,group='tiro',snd=(('year','click-rocker-soft',-.9,-7.),),year=('1912',4),word=('',22))
def sannad(D,p):
    tY=p.T('year',.30)+.35; begin(D,(p.t0,.5),(max(p.t0+1.6,tY),2.75),rate=.55,stop=5.4); n=re.sub(r'\D','',p.o['year'])[:4] or '1'; S=night(); hull(S); rows=[n[:2],n[2:]] if D.tall and len(n)==4 else [n]; C=max(6*len(q)-1 for q in rows); RW=8*len(rows)-1; cy=9.9 if len(rows)>1 else 10.8; DX=lambda c:(c-(C-1)/2)*G; DY=lambda r:cy-(r-(RW-1)/2)*G; wd=p.o['word']
    e1=int(9/G) if D.tall else int(13/G); hole=lambda c,r:(len(rows)>1 and r==7 and (abs(DX(c))<(1.9 if wd else .9))) or (len(rows)==1 and wd and r in(RW+1,RW+2) and abs(DX(c))<2.4); cells=[(c,r) for r in range(-int((14.7-DY(0))/G),RW+int((DY(RW)-.8)/G)) for c in range(-e1+C//2,C//2+e1) if not hole(c,r)]; order={}
    for j,q in enumerate(rows):
        for i,ch in enumerate(q):
            for r in range(7):
                for c in range(5):
                    if DIG[ch][r][c]=='1': order[(6*i+c,8*j+r)]=(sum(len(x) for x in rows[:j])+i,r)
    P_=[(DX(c),DY(r)) for c,r in cells]; S.add(portrings(P_),Skin('#B98F48',rough=.30,metal=1.)); S.add(discs(P_),Skin('#0C1626',rough=.10,coat=.9)); PN=pane(); T1=lambda d,r:1.10+d*(1.6/max(1,len(n)))+r*.05
    for d in range(len(n)):
        for r in range(7):
            q=[k for k,v in order.items() if v==(d,r)]
            if q: i=S.add(panes([(DX(c),DY(rr)) for c,rr in q],.132),PN,shadow=False); S.ticks.append(lit(i,lambda t,d=d,r=r:P(t,T1(d,r),.50,SLOW)))
        c0=[k for k,v in order.items() if v[0]==d]; S.lamp((float(np.mean([DX(c) for c,_ in c0])),float(np.mean([DY(r) for _,r in c0])),1.3),'#FFB45E',1.,4.2).__setitem__('dim',lambda t,d=d:1.5*P(t,T1(d,3),.7,SLOW))
    if len(rows)>1 and not wd: window_him(S,(DX(5),DY(7)),.40,br='#E2A65E'); S.lamp((DX(5),DY(7),.9),'#FFCFA0',.7,2.2)
    if wd: brass(S,wd,(0,DY(7) if len(rows)>1 else DY(RW+1.5),.06),3.3 if len(rows)>1 else 4.2,.62 if len(rows)>1 else .8); S.lamp((0,(DY(7) if len(rows)>1 else DY(RW+1.5))+.3,1.2),'#FFCFA0',.9,2.4)
    asp=W/H; fv=36.; tn=math.tan(math.radians(fv/2)); d=max((RW+(3.6 if len(rows)>1 else 6.5))*G/2/tn,(C+1.8)*G/2/tn/asp); WF[:]=[1.,(0,0,0),(0,0,0)]; S.sun((.4,-.65,-.75),'#7FA2D8',.55,.03,9.,(0,10,1)); cq=cy-(.85 if wd and len(rows)==1 else 0.); E=lambda k,x=0,y=0:Eye((x,cq+y,d*k),(x*.4,cq+y*.3,0),fv,0,d*k,.0); S.path=Trip(E(.42,-1.2,.3),(.45,2.75,E(1.),dict(ease=ZOUT(3.,bez(.40,.02,.50,1.)))),(3.1,2.6,E(1.05),dict(ease=GO))); return S


def case(n,name,sub):
    """the suitcase with a name"""
    lea=paint('#7A4A28',.42,.28); dk=paint('#3A2212',.4,.3); br=gold('#C9A048'); n.put(box(.62,.42,.19,.02),lea); n.put(merge(*[(box(.045,.428,.198,.006),(x,-.003,0)) for x in (-.215,.215)],*[(box(.07,.07,.205,.012),(sx*.285,y,0)) for sx in (-1,1) for y in (0,.352)]),dk); n.put(merge(*[(box(.05,.045,.012,.004),(x,.300,.100)) for x in (-.215,.215)],*[(box(.016,.055,.016,.003),(x,.295,.102)) for x in (-.215,.215)]),br); n.put(tube(smooth3([(-.09,.42,0),(-.085,.465,0),(0,.480,0),(.085,.465,0),(.09,.42,0)],20),.012,10),dk)
    if not name: return
    L=name.upper().split(); L=[L[0],' '.join(L[1:])] if len(L)>1 else [L[0]]; L=L+([sub] if sub and len(L)<3 else []); a=printed(34.5,21.5,lambda cv:(cv.drawRect(skia.Rect.MakeXYWH(.6,.6,33.3,20.3),stroke('#78281E',.3)),[cv.drawPath(tpath(x,SER,(z:=fit(x,SER,(6.8,5.8,4.4)[len(L)-1],29,.02)),17.25,21.5*(i+.5+.16*(len(L)==1)*0)/len(L)+z*.36+(.6 if len(L)>1 and i==0 else -.4 if len(L)>1 else 0),'c',.02),fill('#1F2A44')) for i,x in enumerate(L)]),20.,'#ECE0C8'); n.put(card(.345,.215),Skin(img=np.ascontiguousarray(a[...,:3].copy()),rough=.7),(0,.215,.0965),(0,0,-2.5),shadow=False)
@pic('somebody goes away, leaves, travels, flees; the harbour, a ship is boarded','a night quay of wet stone: people go up to the lit door of a ship; one stands with his suitcase (his name on it), takes it and goes',least=3.6,group='safar',snd=lambda S,p,e,F:S('stone-touch',p.t0+1.4,db=-6.),name=('',18),from_=('',14),**PEO)
def dekedda(D,p):
    begin(D,(p.t0,3.2),(p.t0+1.6,5.5),rate=.85,stop=10.6,wide=(.70,(0,-.05,0),(.35,-.15,0)),people=p.o['people']); S=night(); hull(S); S.mirror=0.; r0=R_(5); cells=[(c,r) for r in range(-1,16) for c in range(-14,26)]; DX=lambda c:(c-5)*G; DY=lambda r:10.3-(r-7)*G; cells=[q for q in cells if not(1.2<DX(q[0])<2.9 and DY(q[1])<5.9)]; P_=[(DX(c),DY(r)) for c,r in cells]; S.add(portrings(P_),Skin('#B98F48',rough=.30,metal=1.)); S.add(discs(P_),Skin('#0C1626',rough=.10,coat=.9)); on_=[q for q in P_ if r0.rand()<.55]; i=S.add(panes(on_,.132),pane(k=1.1),shadow=False); [S.lamp((x,y,1.3),'#FFB45E',.5,4.2) for x in (-3.,0.,3.) for y in (6.5,)]
    # ---- the quay
    S.add(floor(40,12).moved((0,0,7.2)),cobble('#6A6F7C',size=2.4,wet=1.)); S.add(box(40,.55,.5,.04),concrete('#6A6E76'),(0,-.42,1.15)); S.add(merge(*[(lathe([(1e-4,0),(.16,0),(.15,.05),(.10,.10),(.10,.34),(.17,.42),(.17,.50),(.10,.56),(1e-4,.57)],26),(x,0,1.35)) for x in (-3.4,3.3)]),iron('#1E2126'))
    Smast(S,(-2.55,0,2.6),4.3,.60,k=8.,beam=.004,side=1,reach=6.5,light='#FFC27A'); Smast(S,(3.9,0,3.0),4.3,.60,k=6.,beam=.005,side=-1,reach=6.,light='#FFC27A')
    # ---- the way in
    A_,B_=np.array([-1.75,.06,2.75]),np.array([1.62,3.52,.55]); L=float(np.linalg.norm(B_-A_)); side=unit(np.cross(B_-A_,[0,1,0])); S.add(along(box(L,.08,1.05,.01).moved((0,-.08,0)),A_,B_),wood('#6E4E34','#3A2718',1.2)); S.add(along(merge(*[(box(.05,.018,1.0,.003),(-L/2+.25+i*.34,0,0)) for i in range(int(L/.34))]),A_,B_),wood('#5A3E28'))
    for z_ in (-.50,.50): S.add(merge(*[(rodm(.017,.95,8),tuple(A_+(B_-A_)*(i/6.)+side*z_)) for i in range(7)]),paint('#E8E4DA',.4,.3)); [S.add(tube([A_+side*z_+[0,u,0],B_+side*z_+[0,u,0]],.014,8),paint('#E8E4DA',.4,.3)) for u in (.93,)]; S.add(merge(*[(ballm(.034,12),tuple(A_+(B_-A_)*(i/6.)+side*z_+[0,1.0,0])) for i in range(7)]),glow('#FFC06A',2.6),shadow=False)
    [S.lamp(tuple(A_+(B_-A_)*u+side*.5+[0,1.15,0]),'#FFB765',1.1,1.9) for u in (.10,.40,.70)]
    dx,dy=2.05,3.50; S.add(card(1.15,2.05),glow('#FFCE8A',1.9),(dx,dy+1.02,.012),shadow=False); S.cut(xform(arch(1.0,2.0,.12,.12),1,1,0,0),.10,.01,paint('#D8D2C2',.45,.3),at=(dx,dy+1.06,.02)); S.lamp((dx-.1,dy+1.3,1.1),'#FFBE73',3.2,4.4); S.spot((dx,dy+1.6,.1),(-.6,1.2,1.9),75,'#FFC27A',5.,.5,.10,6.,beam=.010); Slantern(S,(dx+.80,dy+2.05,.32),'#FFB45A',2.2,1.6)
    up=lambda t,u:A_+(B_-A_)*u; who=[('dame',1.02,{}),('gent2',.90,{}),('girl',.80,{}),('dame3',.70,dict(arm='hold')),('worker',.57,dict(bag='#5A4432')),('dame2',.45,{}),('boy',.37,{})]
    for i,(k,u0,q) in enumerate(who):
        f=lambda t,u0=u0,i=i:(lambda u:None if u>1.04 or u<0 else (tuple(up(t,u)+side*(.12 if i%2 else -.12)+[0,.012*abs(math.sin(u*46)),0]),(0,122+(6 if i%2 else -6),0),1.))(u0-.24+(t-5.4)*.070)
        Sfolk(S,k,move=f,walk=lambda t,u0=u0:(u0*50+(t-5.4)*2.0),**q)
    Sfolk(S,'officer',at=(dx+.42,dy+.02,.42),rot=-38,arm=None)
    # ---- Hosono: from behind, then he takes his case and goes
    X0=np.array([-.10,0,4.60]); PT=[X0,np.array([-1.10,0,3.75]),A_+side*.05,A_+(B_-A_)*.37]; CU=np.r_[0,np.cumsum([float(np.linalg.norm(b-a)) for a,b in zip(PT,PT[1:])])]; go=lambda t:CU[-1]*P(t,6.70,4.3,lambda k:0. if k<=0 else 1. if k>=1 else (k*k*2.2 if k<.2 else .088+(k-.2)*1.14)); pos=lambda q:np.array([np.interp(q,CU,[p[j] for p in PT]) for j in range(3)]); st=lambda t:go(t)*1.5; hd=lambda q:float(np.interp(q,[0,.3,CU[1],CU[2]-.2,CU[2]+.2,9],[180,228,228,215,122,122]))
    hz=Sfolk(S,'hosono',move=lambda t:(tuple(pos(go(t))+[0,.012*abs(math.sin(math.pi*st(t))),0]),(0,hd(go(t))+mix(10,-8,P(t,3.6,1.8,SOFT))*(1-P(t,6.0,.8,SOFT)),0),1.),walk=st)
    def carry(t):      # beside him on the ground, then in his hand
        q=go(t); a=math.radians(hd(q)); p=pos(q); k=P(t,5.9,1.3,SOFT); h_=np.array([-.38*math.cos(a),0,.38*math.sin(a)]); g0=np.array([.52,0,4.72]); c=g0*(1-k)+(p+h_+[0,.34,0])*k; return (tuple(c),(0,mix(-4,hd(q)-180,k),0),1.)
    hz.lamp((.15,.92,.55),'#FFC98F',lambda t:.9*P(t,6.3,1.),1.1); cs_=Nest(S,move=carry); case(cs_,p.o['name'],p.o['from_'])
    for x,z,h_,c in ((1.35,3.7,.42,'#5A4432'),(1.62,3.55,.30,'#3E4A52'),(-1.75,4.4,.46,'#6A4A30')): S.add(box(.72,h_,.42,.02),paint(c,.5,.2),(x,0,z),(0,18*x,0)); S.add(merge((box(.74,.03,.44,.006),(0,h_*.30,0)),(box(.74,.03,.44,.006),(0,h_*.72,0)),(box(.05,h_+.01,.44,.006),(-.22,0,0)),(box(.05,h_+.01,.44,.006),(.22,0,0))),paint('#2A2018',.5,.2),(x,0,z),(0,18*x,0))
    S.add(barrel(),wood('#6A4A30'),(2.35,0,3.2)); [Sfolk(S,k,at=(x,0,z),rot=a,**q) for k,x,z,a,q in (('dame2',1.05,2.7,196,dict(arm='up')),('gent',1.75,2.35,188,{}),('girl',1.42,2.62,186,{}),('miss',2.15,2.75,205,{}),('gent2',-3.0,3.0,140,{}),('dame3',-2.55,3.35,150,{}))]; S.add(merge(*[tube(sag((sx*3.35,.42,1.35),(sx*7.5,9.5,.1),30,.9),.035,8) for sx in (-1,1)]),flat('#B9A98C',.9)); S.lamp((.95,1.25,6.1),'#FFC58A',1.5,2.6).__setitem__('dim',lambda t:P(t,2.9,.9,SOFT)*(1-P(t,6.2,1.,SOFT))); S.spot((2.4,4.4,7.2),(-.1,.9,4.4),34,'#FFCB92',6.4,.5,.10,8.); S.spot((-3.2,5.5,5.5),(0,.6,2.2),60,'#FFC080',3.2,.6,.12,9.); r=R_(5); fg=r.rand(90,4); S.dust(lambda t:np.c_[(fg[:,0]*12-6+t*.12)%12-6,fg[:,1]*4.5+.1,fg[:,2]*7+.8,.4+.6*fg[:,3]],'#BFD3EC',.012,.35)
    S.sun((.4,-.65,-.75),'#7FA2D8',.55,.03,9.,(0,3,2)); c0=Eye((.52,.92,8.35),(.26,.90,4.65),32,0,3.65,.020); c1=Eye((.50,.70,7.35),(.36,.70,4.70),32,0,2.62,.024); e4=Eye((-1.10,1.60,8.3),(-.30,2.05,1.2),42,0,6.0,.012); e4b=Eye((-.80,1.86,8.5),(-.10,2.30,1.2),42,0,6.4,.008); S.path=Trip(c0,(2.9,2.9,c1,dict(ease=GO)),(5.40,3.6,e4,dict(ease=GO)),(9.0,1.3,e4b,dict(ease=GO))); return S

def sea(seed=3,fog=.004,deep='#0A1C2E',amp=.9,sz=9.):
    sk=sky('#03060D','#081226','#1A3050',ground='#04070D',stars=0.,k=.8); S=World(F,sky=sk,env=sk.env(1.6),fill=1.5,shine=1.2,fog=fog,fogc='#0E1A2E'); Sstars(S,1100,.05,1.7); S.mirror=0.; wt=water(None,deep,size=sz,rough=.05,amp=amp,mirror=.95,seed=seed); S.add(floor(200,200),wt); S.ticks.append(wt.tick); S.look=dict(vig=.30,bloom=.13,exp=1.12,con=1.06); S.sway=(.003,.30); return S

def himwin(S,n,hx=10.62,hy=1.30,r=.12):
    """the round window in the side of the ship, close to the bow"""
    e_=.02; z0=float(_side(hx,hy)); nn=unit((-(float(_side(hx+e_,hy))-z0)/e_,-(float(_side(hx,hy+e_))-z0)/e_,1.)); q=Nest(S,tuple(np.array([hx,hy,z0])+nn*.012),(-math.degrees(math.asin(nn[1])),math.degrees(math.atan2(nn[0],nn[2])),0)); window_him(S,(0,0),r,.0,q,br='#E6A35E'); S.lamp(tuple(np.array([hx,hy,z0])+nn*.40),'#FFCFA0',.35,.8); return q,nn
@pic('a ship, a journey over the sea, something great and famous, pride','a great steamer with a thousand lit windows on the calm night sea, its name in gold at the bow',least=2.8,group='safar',snd=lambda S,p,e,F:S.air(p.t0+.2,min(p.end,p.t0+2.6),db=-13.),name=('TITANIC',12))
def markab(D,p):
    begin(D,(p.t0,0.),rate=1.,wide=(.80,(-1.2,.1,1.2),(-1.6,.1,0))); L=p.end-p.t0+1.2; S=sea(); S.sun((-.35,-.55,-.75),'#8FB2E6',.60,.03,18.,(4,1,0)); k=int(D.r.rand()*2) if not D.him else 0; n=Sliner(S,name=p.o['name'].upper(),on=lambda s_,rw,t:1.,move=(lambda t:((.16*t,0,0),(0,0,.22*math.sin(t*.7)),1.)) if k else None); (himwin(S,n) if D.him else None); S.near=.1
    if k: S.path=Trip(Eye((-21.8,1.75,12.2),(1.0,2.80,0),44,0,22.,.0),(-.2,L,Eye((-19.6,1.70,12.9),(2.0,2.70,0),44,0,22.,.0),dict(ease=GO)))
    else: S.path=Trip(Eye((18.9,1.05,9.6),(9.2,2.25,0),44,0,14.,.0),(-.2,L,Eye((17.5,.80,7.1),(11.0,2.05,.3),45,0,8.,.0),dict(ease=GO)))
    return S

def flag(w_,h_,t,n=(34,18)):
    u=np.linspace(0,1,n[0]); v=np.linspace(0,1,n[1]); U,V_=np.meshgrid(u,v); a=.16*U**.8; z=a*w_*(.55*np.sin(U*7.5-t*5.2)+.35*np.sin(U*12.5-t*7.9+V_*1.6)); x=U*w_*.97; y=-V_*h_-.05*h_*U*(1+.4*np.sin(t*2.1)); return grid(np.stack([x,y,z],-1),np.stack([U,V_],-1))

def window_big(S):
    """the large window over the porch: he, or a lit room with somebody at work"""
    w,h=1.26,2.24
    if HIM[0]:
        a=S.add(card(w,h),Skin(img=np.zeros((8,8,3),np.uint8),emit=1.,rough=.3),(0,6.24,.0),shadow=False); real=S.S if isinstance(S,Later) else S; F_=F
        def tk(t): f=F_.foot(int(round(t*F_.fps))); fx,fy=F_.face; hh=min(F_.H,F_.H*.92); ww=hh*w/h; x0=int(clamp(fx-ww/2,0,max(0,F_.W-ww))); y0=int(clamp(fy-hh*.40,0,F_.H-hh)); a.skin.paint(cv2.resize(f[y0:int(y0+hh),x0:int(x0+ww)],(480,int(480*h/w)),interpolation=cv2.INTER_AREA))
        real.ticks.append(tk)
    else: S.add(card(w,h),glow('#FFC67E',1.45),(0,6.24,-.005),shadow=False); S.add(merge((box(.05,h,.05,.005),(0,5.12,.02)),*[(box(w,.045,.05,.005),(0,5.12+k*.74,.02)) for k in (1,2)]),paint('#EDE6DA',.4,.3)); S.cut(one_(oval_(0,-62,8.5,10.5),spl([(-19,-4),(-17,-34),(-8,-47),(8,-47),(17,-34),(19,-4)]),rrp(-40,-8,80,7,2)),.004,.0125,flat('#1B1512'),at=(0,5.66,.004),shadow=False)

def one_(*q): p=skia.Path(); [p.addPath(a) for a in q]; return skia.Simplify(p)
def spl(p): return spline(p,True,.8)
def dowladda_(p):
    sk=sky('#0E1C38','#2A3F68','#C98A6A',ground='#1A1A22',stars=0.,k=.62); S=World(F,sky=sk,env=sk.env(1.3),fill=1.0,shine=1.,fog=.006,fogc='#2A3A5A'); Sstars(S,250,.04,.7); br=brick('#7E4938','#A89484',1.15,3); st=plaster('#E4DACB',size=1.6); cp=Skin('#3E5A58',rough=.5,metal=.2); S.mirror=0.; S.add(floor(40,24).moved((0,0,8)),cobble('#7C7A7E',size=2.2,wet=.8))
    S.add(wall(16.4,8.6),br,(0,0,-.05)); S.add(merge((box(16.8,.34,.30,.03),(0,0,.02)),(box(16.8,.22,.36,.03),(0,4.15,.02)),(box(17.,.36,.60,.04),(0,8.45,.05)),(box(16.9,.12,.44,.02),(0,8.22,.04))),st); S.add(merge(*[(box(.34,.30,.14,.02),(sx*q,y,.02)) for sx in (-1,1) for q in (3.05,8.05) for y in np.arange(.45,8.1,.62)]),st)
    P_=[(x,y) for y in (1.15,5.05) for x in (-7.2,-5.85,-4.5,4.5,5.85,7.2)]+[(x,5.05) for x in (-2.0,2.0)]; window_big(S); S.add(merge(*[(box(.17,2.40,.30,.02),(sx*.725,5.06,.02)) for sx in (-1,1)],(box(1.86,.24,.40,.03),(0,7.42,.04)),(box(1.70,.14,.55,.02),(0,4.98,.12))),st); S.cut(poly([(-105,0),(0,-46),(105,0)],True),.20,.01,st,at=(0,7.89,.02)); S.add(merge(*[(rodm(.020,.44,8),(x,5.12,.36)) for x in np.linspace(-.80,.80,11)],(box(1.70,.035,.05,.008),(0,5.56,.36))),iron('#1E2126')); S.add(merge(*[(box(1.02,.12,.24,.02),(x,y-.12,.06)) for x,y in P_],*[(box(.13,1.95,.16,.02),(x+sx*.46,y,.04)) for x,y in P_ for sx in (-1,1)],*[(box(1.20,.20,.26,.03),(x,y+1.93,.06)) for x,y in P_]),st); S.add(merge(*[(box(.045,1.95,.05,.005),(x,y,.02)) for x,y in P_],*[(box(.80,.045,.05,.005),(x,y+k*.62,.02)) for x,y in P_ for k in (1,2)]),paint('#EDE6DA',.4,.3))
    for i,(x,y) in enumerate(P_):      # in every window somebody at work
        T=11.95+.10*((i*7)%len(P_)); g=S.add(card(.80,1.95),glow('#FFC67E',1.45),(x,y+.975,-.005),shadow=False); S.ticks.append(lit(g,lambda t,T=T:P(t,T,.60,SLOW))); S.add(card(.80,1.95),Skin('#141C2C',rough=.12,coat=.9),(x,y+.975,-.012)); 
        fp=one_(oval_(0,-62,8.5,10.5),spl([(-19,-4),(-17,-34),(-8,-47),(8,-47),(17,-34),(19,-4)]),rrp(-34,-8,68,7,2),rrp(12,-30,17,3,1) if i%3 else rrp(-28,-22,14,14,1)); S.cut(fp,.004,.0105,flat('#1B1512'),at=(x,y+.52,.004),shadow=False)
    # the porch
    SG=Skin('#B7AC9D',rough=.85); S.add(stairs(7,5.2,.15,.36),SG,(0,0,1.0)); S.add(box(5.0,1.05,1.0,.02),SG,(0,0,.45)); S.add(merge(*[(column(2.55,.19),(x,1.05,.70)) for x in (-1.95,-.85,.85,1.95)]),plaster('#EDE5D8',size=1.)); S.add(merge((box(4.7,.34,1.15,.03),(0,3.60,.42)),(box(5.0,.11,1.35,.02),(0,3.93,.45))),st); S.cut(poly([(-235,0),(0,-78),(235,0)],True),.30,.01,st,at=(0,4.44,.62)); g=S.add(card(1.30,2.10),glow('#FFCE8C',1.6),(0,2.10,.06),shadow=False); S.add(merge((box(.12,2.15,.14,.01),(-.70,1.05,.08)),(box(.12,2.15,.14,.01),(.70,1.05,.08)),(box(1.6,.16,.18,.01),(0,3.18,.08)),(box(.04,2.05,.06,.004),(0,1.05,.07))),wood('#5A3420')); S.lamp((0,2.6,1.3),'#FFC27A',3.2,4.0)
    # the roof, the flag
    S.add(merge((box(16.2,1.25,.6,.05),(0,8.8,-.55)),(box(3.8,2.3,.8,.05),(0,8.8,-.35)),(box(4.1,.22,1.1,.03),(0,11.05,-.35))),cp); S.add(merge((box(.9,1.5,.1,.02),(0,9.1,.06)),),st); S.add(card(.62,1.15),glow('#FFC67E',1.3),(0,9.85,.125),shadow=False)
    fl=flag_art(p.o['flag']); fp_=Skin(img=np.ascontiguousarray(fl),rough=.85,through=.35,two=True); it=S.add(flag(2.9,1.95,0.),fp_,(-2.75,10.05,2.0)); S.ticks.append(lambda t:setattr(it,'mesh',flag(2.9,1.95,t))); S.add(rodm(.045,10.4,14),paint('#EDE6DA',.4,.4),(-2.80,0,2.0)); S.add(ballm(.10,16),gold(),(-2.80,10.45,2.0))
    # a cherry tree, its petals
    t_,_=tree(4.6,'bare',4); S.add(t_,wood('#3A2A26','#1E1614',.8),(3.35,0,4.1)); r=R_(12); C=[(3.0,3.5,4.2,.85),(3.9,3.9,3.9,.9),(3.3,4.5,4.0,.85),(2.4,4.1,4.4,.65),(4.4,3.2,4.3,.7),(3.4,2.95,4.7,.55)]; L_=np.vstack([np.array([x,y,z])+(lambda q:q/np.linalg.norm(q,axis=1)[:,None]*(r.rand(len(q),1)**.45))(r.randn(520,3))*R*np.array([1.15,.8,.9]) for x,y,z,R in C]); S.add(leaves(L_,.125,3),Skin(img=leafpic('broad','#F3B9C4','#D98A9E'),cut=True,through=.6,rough=.7)); fg=r.rand(46,5); S.add(leaves(np.zeros((1,3)),.05,1),Skin('#F3B9C4')).on=False
    pt=S.add(leaves(np.zeros((1,3)),.07,1),Skin(img=leafpic('broad','#F8C6D0','#E39AAC'),cut=True,through=.5,rough=.7)); S.ticks.append(lambda t:setattr(pt,'mesh',leaves(np.c_[(fg[:,0]*9-5.5+(3.8-t*.55*(1+fg[:,3])))%9-4.6,(fg[:,1]*6-t*.75*(1+.6*fg[:,4]))%6,2.2+fg[:,2]*6+.2*np.sin(t*2+fg[:,3]*9)],.075,5)))
    # the servants of the government go up the steps
    for k,x0,z0,a,q in (('hosono',.10,7.5,180,dict(bag='#3A2A20')),('hosono',-1.35,5.9,176,dict(hat='top',a='#1E222C',hc='#101116')),('hosono',1.45,5.2,186,dict(hat=None,a='#3A3F4A')),('hosono',-.75,3.3,180,dict(a='#2E2A2A',bag='#5A4432')),('hosono',2.3,6.9,200,dict(hat='bowler',a='#4A4A52'))):
        def mv(t,x0=x0,z0=z0,a=a): z=z0-(t-11.4)*.72; y=float(np.interp(z,[.8,1.0,1.0+7*.36,9],[1.05,1.05,0,0])); return (x0,y+.012*abs(math.sin((t-11.4)*5.4)),z),(0,a,0),1.
        Sfolk(S,k,move=mv,walk=lambda t,z0=z0:(t-11.4)*1.7+z0,**q)
    for x in (-2.75,2.75): S.add(merge((box(.5,.9,.5,.03),(x,0,3.9)),(box(.62,.10,.62,.02),(x,.9,3.9))),SG); S.add(lathe([(1e-4,0),(.10,0),(.17,.10),(.19,.26),(.16,.42),(.09,.50),(1e-4,.50)],30),Skin('#FFE2B4',emit=1.5,rough=.8),(x,1.02,3.9),shadow=False); S.lamp((x,1.35,4.2),'#FFB45A',1.7,2.8)
    S.sun((.55,-.40,-.72),'#FFC4A2',.80,.03,12.,(0,4,2)); S.spot((1.5,5.5,13.),(0,1.2,6.5),40,'#FFD2A0',3.,.6,.1,14.); S.near=.12; S.look=dict(vig=.26,bloom=.12,exp=1.12,con=1.05); S.sway=(.003,.3)
    S.path=Trip(Eye((-1.6,2.6,13.6),(-.6,5.6,0),36,0,13.,.0),(11.42,3.6,Eye((-1.2,2.9,20.3),(-.25,5.1,0),36,0,19.,.0),dict(ease=GO))); return S

@pic('a government, a ministry, a country, a king or a president, an order from above, an office','a great old building of brick and stone at dusk: lamps go on in the windows, the flag of the country waves, people go up the steps',least=3.2,group='dowlad',snd=lambda S,p,e,F:S.row('click-rocker-soft',[p.t0+.7+i*.16 for i in range(5)],db=-12.),flag=('soomaaliya',30),word=('',22),**PEO)
def dowladda(D,p):
    begin(D,(p.t0,11.42),rate=.8,stop=17.5,wide=(.90,(.6,.3,0),(.3,.15,0)),people=p.o['people']); S=dowladda_(p); wd=p.o['word']
    if wd: S.add(box(3.7,.42,.06,.02),paint('#1E2A44',.4,.3),(0,3.56,1.01)); g=Sword(S,wd.upper(),at=(0,3.655,1.05),h=min(.24,.24*3.3/max(.1,(tw(wd.upper(),SER,100.)+6*len(wd))/70.*.24)),font=SER,depth=.04,skin=gold('#EBC477'),how='still',track=.05)
    return S

def grad_(a,b,n): u=np.linspace(0,1,n)[:,None]; return (bgr(a)*(1-u)+bgr(b)*u).astype(np.uint8)
def _sph(lo,la,r): a,b=math.radians(lo),math.radians(la); return np.array([r*math.cos(b)*math.sin(a),r*math.sin(b),r*math.cos(b)*math.cos(a)])

def study():
    """a study at night: green desk, brass lamp, a window with stars. -> S, D (what stands on the desk; its top is y=0), the lamp"""
    S=World(F,env=around('#2B3A5C','#1C222E','#120E0C',.75,[((.55,.55,.45),12,16,'#FFCB90',2.2),((-.8,.35,.3),16,20,'#7C9CD6',.9)]),fill=.95,shine=1.2)
    wd=wood('#5A3622','#2A160C',1.4,seed=3,gloss=.55); S.add(floor(12,10),boards('#4A3020'),(0,0,2)); S.add(wall(9,4.6),plaster('#3C4A52',old=.0),(0,0,-2.4)); S.add(merge(*[(box(.70,1.15,.05,.02),(x,.28,-2.36)) for x in np.arange(-3.2,3.3,.86)],(box(9,.10,.09,.02),(0,1.52,-2.35)),(box(9,.22,.07,.02),(0,0,-2.36))),paint('#2C3A3E',.5,.15))
    im=np.zeros((300,200,3),np.uint8); im[:]=grad_('#0A1730','#2C4C78',300)[:,None]; r=R_(4); [cv2.circle(im,(int(200*r.rand()),int(230*r.rand())),1,(230,220,205),-1) for _ in range(34)]; WX=.16; S.add(card(1.25,1.95),Skin(img=np.ascontiguousarray(im),emit=.9,rough=.2,coat=.6),(WX,2.62,-2.33),shadow=False); S.add(merge(*[(box(.075,2.10,.09,.01),(WX+sx*.66,1.58,-2.30)) for sx in (-1,1)],*[(box(1.40,.075,.09,.01),(WX,y,-2.30)) for y in (1.56,3.60)],(box(.035,1.95,.05),(WX,1.64,-2.30)),*[(box(1.25,.035,.05),(WX,1.64+k*.65,-2.30)) for k in (1,2)]),paint('#D9CDB8',.45,.2)); [S.add(drape(.52,2.45,6,.07,s_+3),velvet('#6A2A2C'),(WX+s_*.90,1.35,-2.18)) for s_ in (-1,1)]
    D=Nest(S,(0,.76,0)); D.put(box(2.9,.075,1.15,.02),wd,(0,-.075,0)); D.put(box(2.7,.62,.95,.02),wd,(0,-.70,0)); D.put(box(.92,.008,.56,.003),paint('#2C4A3C',.7,.05),(-.44,0,.20)); br=gold('#C99A48')
    L=D.nest((-1.02,0,-.24)); L.put(lathe([(1e-4,0),(.10,0),(.105,.012),(.08,.032),(.022,.045),(.015,.10),(.015,.40),(1e-4,.41)],40),br); a=np.linspace(-1.35,1.35,20); X=np.linspace(-.17,.17,5); L.put(grid(np.array([[(x,.42+.100*math.cos(v)-.02,.092*math.sin(v)) for x in X] for v in a])),paint('#2F6B4A',.15,.9).but(two=True,emit=0.)); L.put(box(.29,.020,.045,.008),glow('#FFE0A8',3.2),(0,.395,0),shadow=False); D.lamp((-.92,.27,.10),'#FFC98A',2.1,1.5); D.lamp((-.40,.62,.75),'#FFC07A',1.05,1.9)
    S.lamp((.52,2.05,1.10),'#FFD0A0',1.5,2.0); S.lamp((-.55,2.05,.10),'#FFC890',1.1,1.5); S.lamp((1.1,1.8,.2),'#86A8E0',.7,2.0); S.sun((-.45,-.55,-.70),'#8FB0E8',.35,.04,4.,(0,1,0)); S.near=.10; S.look=dict(vig=.32,bloom=.12,exp=1.12,con=1.06); S.sway=(.003,.3); return S,D
def route(Q):
    """places -> the way over the globe: longitude (unwound), latitude, height"""
    o=[]; lo=[Q[0][1]]
    for a,b in zip(Q,Q[1:]): d=(b[1]-a[1]+180)%360-180; lo.append(lo[-1]+d)
    for i in range(len(Q)-1):
        n=70
        for u in np.linspace(0,1,n,endpoint=False): s_=math.hypot(lo[i+1]-lo[i],Q[i+1][2]-Q[i][2]); o.append((mix(lo[i],lo[i+1],u),mix(Q[i][2],Q[i+1][2],u)+min(9.,s_*.10)*math.sin(math.pi*u),1.012+min(.075,.004+s_*.0007)*math.sin(math.pi*u)))
    return np.array(o+[(lo[-1],Q[-1][2],1.012)]),lo
@pic('a journey between countries, where somebody went, came from, far away, abroad','a globe on a desk by the lamp turns; a line of light travels from place to place, somebody stands behind it',least=3.4,group='safar',snd=lambda S,p,e,F:S.air(p.t0+.8,min(p.end,p.t0+3.2),db=-12.),places=(['Berbera','London'],(40,2,4)),who=('gent',8),**PEO)
def safar(D,p):
    Q=[spot(x) for x in p.o['places']]; T=p.Ts('places',.10,.62); begin(D,(p.t0,0.),rate=1.,wide=(.80,(.10,-.12,-.30),(.05,-.10,0)),people=p.o['people']); t0=p.t0; T=[max(.7,x-t0) for x in T]; T=[T[0]]+[max(T[i],T[0]+.9*i) for i in range(1,len(T))]; S,D_=study(); R=.36; at_=(.24,.76,.10); WY,lo=route(Q); m=len(Q)-1; k_=lambda t:sum(P(t,T[i]+.15,max(.8,T[i+1]-T[i]),SOFT) for i in range(m))/m*(len(WY)-1); pos=lambda t:np.array([np.interp(k_(t),np.arange(len(WY)),WY[:,j]) for j in range(3)]); fr=lambda t:float(np.interp(k_(t),np.arange(len(WY)),cv2.GaussianBlur(np.r_[np.full(40,WY[0,0]),WY[:,0],np.full(40,WY[-1,0])].reshape(1,-1).astype(np.float32),(0,0),18)[0,40:-40]))+4.; Sglobe(S,at_,0,R,spin=lambda t:-fr(t),sea='#1E4E74',earth='#D8B878',lon=0.); c=np.array([at_[0],at_[1]+R*1.62,at_[2]])
    def line(t):
        k=k_(t)
        if k<1: return None
        q=WY[:int(k)+1]; return np.array([np.r_[c+_sph(a-fr(t),b,R*h_),clamp(1.25-abs(a-fr(t))/95.)] for a,b,h_ in q])
    S.draw(line,'#FFB24A',.0085,2.6); S.dust(lambda t:np.r_[c+_sph(pos(t)[0]-fr(t),pos(t)[1],R*(pos(t)[2]+.006)),1.][None],'#FFE6B8',.016,3.4)
    for i,(nm,a,b) in enumerate(Q):
        def ring_(t,i=i,b=b):
            k=(t-T[i]-(.0 if i==0 else .1))/1.5
            if k<0: return None
            k=min(1.,k); g=3.2+(9*k if k<1 else 0); o=[]
            for v in np.linspace(0,2*np.pi,32): o.append(np.r_[c+_sph(lo[i]-fr(t)+g*math.cos(v)/max(.3,math.cos(math.radians(b))),b+g*math.sin(v),R*1.014),1-k if k<1 else .8])
            return np.array(o)
        S.draw(ring_,'#FFD08A',.0055,2.0)
        w=(.385 if len(Q)<3 else .28) if D.tall else (.50 if len(Q)<4 else .40); q=D_.nest(move=lambda t,i=i:(((-.01 if D.tall else -.35)+(i-(len(Q)-1)/2)*(w+.045),-.26*(1-P(t,T[i]-.45,.9,EASY)) if i else 0,.46),(-16,0,0),1.)); q.put(box(w,.17,.022,.006),gold('#C99A48')); brass(S,nm,(0,.085,.0135),w-.03,.14,n=q)
    q=p.o['who']; q=q if q in _folk.WHO else 'gent'; Sfolk(S,q,move=lambda t:((-.40,0,-.86),(0,20+12*math.sin(t*.35),.5*math.sin(t*.8)),1.74),arm='hold'); L=p.end-p.t0+1.2; S.path=Trip(Eye((-.40,1.78,3.05),(-.08,1.18,.0),36,0,3.,.010),(-.2,L,Eye((.16,1.58,2.72),(.02,1.20,.0),36,0,2.7,.010),dict(ease=GO))); return S


@pic('a town, a harbour, a place somebody comes to; its name; the day something began','a wooden pier in the sun of early morning: a high gate with the name of the place, a plate with the date, flags; people wave, a ship goes by',least=3.2,group='meel',snd=(('date','wood-tick',.0,-4.),),name=('BERBERA',14),date=('',20),ship=('',12),**PEO)
def iridda(D,p):
    begin(D,(p.t0,20.75),rate=.8,stop=27.5,wide=(.95,(0,.0,0),(0,-.15,0)),people=p.o['people'])
    sk=sky('#5E86AE','#A9C2D2','#F6DDB8',ground='#8A8C8E',clouds=.55,cloud='#FFF6EA',sun=((-.55,.42,-.72),'#FFE9C4',2.4,3.2),seed=4,k=.95); S=World(F,sky=sk,env=sk.env(1.0),fill=.75,shine=1.,fog=.0045,fogc='#C6D2D8'); S.mirror=-1.2; wt=water(None,'#2F5A6C',size=7.,rough=.08,amp=.9,mirror=.85,seed=6); S.add(floor(260,200,1,-1.2),wt); S.ticks.append(wt.tick)
    Sliner(S,name=p.o['ship'].upper(),move=lambda t:((-8.5+(t-20.)*1.05,-1.2,-33.),(0,-57,0),3.05),on=lambda s,r,t:.55)
    pl=boards('#8A6E50','#4A3626',1.8,6); S.add(box(16,.35,9.,.02),pl,(0,-.35,4.6)); S.add(merge(*[(lathe([(1e-4,0),(.13,0),(.12,.05),(.085,.10),(.085,.30),(.14,.37),(.14,.44),(1e-4,.48)],24),(x,0,.55)) for x in (-3.1,-1.05,1.05,3.1)]),iron('#23262B')); S.add(merge(*[(box(.30,2.2,.30,.03),(x,-2.3,.35)) for x in np.arange(-6,6.1,1.5)]),wood('#4A3626','#2A1C12',1.))
    # the gate of the harbour: its name, the day
    wp=paint('#F1EBDD',.45,.2); nv=paint('#1E3350',.4,.3)
    GX=1.40
    for sx in (-1,1): S.add(merge((box(.17,4.95,.17,.02),(sx*GX,0,1.7)),(box(.30,.42,.30,.03),(sx*GX,0,1.7)),(box(.26,.10,.26,.02),(sx*GX,4.92,1.7))),wp); S.add(ballm(.10,20),gold(),(sx*GX,5.12,1.7)); S.add(tube([(sx*(GX-.08),4.00,1.7),(sx*(GX-.30),4.22,1.7),(sx*(GX-.50),4.34,1.7)],.035,10),wp)
    S.add(box(2.90,.56,.12,.03),nv,(0,4.32,1.7)); S.add(merge((box(2.98,.06,.16,.02),(0,4.28,1.7)),(box(2.98,.06,.16,.02),(0,4.88,1.7))),wp); NM=p.o['name'].upper(); n=Sword(S,NM,at=(0,4.50,1.80),h=min(.27,.188*2.62/max(.1,(tw(NM,SER,100.)+5*len(NM)+3*(len(NM)-1))/70.*.188)),font=SER,depth=.05,skin=gold('#EBC477'),how='still',track=.05)
    p.o['date']=p.o['date'] or ' '; a=printed(230,62,lambda cv:(cv.drawRRect(rr(1.5,1.5,227,59,5),fill('#F6EFDF')),cv.drawRRect(rr(4,4,222,54,4),stroke('#1E3350',1.2)),cv.drawPath(tpath(p.o['date'].upper(),SER,(z:=fit(p.o['date'].upper(),SER,27.,200,.05)),115,31+z*.36,'c',.05),fill('#1E3350'))),4.); b=Nest(S,move=lambda t:((0,3.80,1.72),(2.2*math.sin(t*1.1),0,0),1.) if p.o['date'].strip() else None); b.put(card(2.02,.545),Skin(img=np.ascontiguousarray(a),cut=True,rough=.5,coat=.2),(0,-.33,.018)); b.put(box(1.98,.505,.03,.01),wp,(0,-.5825,0)); [b.put(rodm(.010,.46,8),iron('#23262B'),(sx*.84,-.06,0)) for sx in (-1,1)]
    Sflags(S,(-6.,6.2,.9),(-1.40,5.05,1.7),12,.35,.20,cols=('#B5342C','#F1E7D2','#1E3F6E','#E3B24A')); Sflags(S,(1.40,5.05,1.7),(6.,6.2,.9),12,.35,.20,cols=('#1E3F6E','#F1E7D2','#B5342C','#E3B24A'))
    P_=[('gent',-1.62,3.05,176,None),('dame',-1.02,3.30,170,'up'),('boy',-.55,2.70,182,'up'),('worker',-.12,3.42,186,None),('dame2',.40,3.00,190,'up'),('girl',.86,2.72,186,'up'),('gent2',1.28,3.36,184,'up'),('miss',1.75,2.95,196,None),('dame3',-2.25,3.45,166,'up'),('gent',2.35,3.40,196,'up'),('dame2',-1.95,4.75,172,'up'),('worker',1.62,4.85,188,'up'),('dame',.72,4.60,184,None)]
    for i,(k,x,z,r_,ar) in enumerate(P_): Sfolk(S,k,move=lambda t,x=x,z=z,r_=r_,i=i:((x,0,z),(0,r_,(2.4 if P_[i][4] else .8)*math.sin(t*(1.7+.13*(i%4))+i*1.9)),1.),arm=ar)
    for x,z,h_,c in ((-2.9,5.0,.44,'#6A4A30'),(-3.1,4.9,.26,'#3E4A52'),(2.95,5.2,.46,'#5A4432')): S.add(box(.74,h_,.44,.02),paint(c,.5,.2),(x,0,z),(0,14*x,0))
    S.sun((.52,-.50,-.62),'#FFEBCB',2.05,.03,7.,(0,1,2.5)); S.near=.2; S.look=dict(vig=.18,bloom=.07,exp=.94,con=1.08); S.sway=(.003,.25); A=Eye((0,3.40,8.05),(0,3.72,1.7),40,0,6.3,.010); B_=Eye((.0,2.35,10.7),(-.02,2.62,1.7),42,0,10.2,.002); C=Eye((-.10,2.28,10.35),(-.06,2.66,1.7),42,0,9.8,.002); S.path=Trip(A,(21.1,3.2,B_,dict(ease=EASY)),(24.1,3.2,C,dict(ease=GO))); return S
class _N:
    """a Nest that is written to like a World"""
    def __init__(s,n): s.n=n
    def add(s,m,sk,at=(0,0,0),rot=(0,0,0),**k): return s.n.put(m,sk,at,rot,**k)
def tower(S,at=(4.55,.14,4.22),kind='yurub',k=1.):
    """a clock tower (yurub) or a minaret (others)"""
    if k!=1.: q=Nest(S,at,0.,k); S=_N(q); at=(0,0,0)
    x,y,z=at
    if kind=='yurub': S.add(merge((box(.36,1.05,.36,.01),(x,y,z)),(box(.42,.045,.42,.008),(x,y+1.03,z)),(box(.40,.04,.40,.008),(x,y+.56,z))),plaster('#B4A48E')); S.add(lathe([(.290,0),(.20,.24),(.012,.86),(1e-4,.87)],4).moved(rot=(0,45,0)),paint('#39414E',.6,.15),(x,y+1.07,z)); S.add(merge((card(.075,.20),(x,y+.80,z+.185)),(card(.075,.20),(x,y+.31,z+.185))),glow('#FFC67E',1.8),shadow=False); return
    pl=plaster('#E9DFCB'); S.add(merge((lathe([(1e-4,0),(.150,0),(.150,.10),(.122,.12),(.116,1.10),(.170,1.16),(.170,1.20),(.100,1.21),(.094,1.58),(.120,1.61),(.120,1.64),(1e-4,1.65)],28),(x,y,z)),*[(rodm(.006,.10,6),(x+.158*math.cos(v),y+1.20,z+.158*math.sin(v))) for v in np.arange(16)*math.pi/8]),pl); S.add(lathe([(.105,0),(.112,.05),(.085,.14),(.03,.21),(1e-4,.25)],28),Skin('#3E7A6A',rough=.35,coat=.4),(x,y+1.64,z)); S.add(merge((rodm(.006,.16,6),(x,y+1.88,z)),(ballm(.016,10),(x,y+2.0,z))),gold('#D9AE5A')); S.add(merge(*[(card(.045,.13),(x,y+q,z+.121)) for q in (.35,.72,1.36)]),glow('#FFC67E',1.8),shadow=False)
    S.add(box(1.25,.52,.85,.012),pl,(x-.95,y,z)); S.add(merge(*[(box(.05,.07,.05,.004),(x-1.53+i*.105,y+.52,z+.39)) for i in range(12)]),pl); S.add(ballm(1.,30).moved((x-.95,y+.52,z),(0,0,0),(.30,.34,.30)),Skin('#3E7A6A',rough=.35,coat=.4)); S.add(merge((rodm(.006,.14,6),(x-.95,y+.84,z)),(ballm(.016,10),(x-.95,y+.95,z))),gold('#D9AE5A')); S.add(merge(*[(card(.085,.20),(x-1.40+i*.225,y+.22,z+.43)) for i in range(5)]),glow('#FFC67E',1.7),shadow=False)
def xeeb(D,p):
    """a white town on the coast: flat roofs, a minaret, boats with one sail"""
    begin(D,(p.t0,0.),rate=1.,wide=(.74,(0,.05,0),(0,-.55,0)),people=p.o['people']); sk=sky('#0F1D3A','#3E527E','#F0A468',ground='#151A22',stars=.35,clouds=.25,cloud='#C98A8A',seed=7,k=.62); S=World(F,sky=sk,env=sk.env(1.2),fill=1.05,shine=1.1,fog=.006,fogc='#4A4E68'); S.mirror=0.; wt=water(None,'#12263A',size=6.,rough=.05,amp=.7,mirror=.95,seed=8); S.add(floor(160,120),wt); S.ticks.append(wt.tick); r=R_(11); gy=lambda z:float(np.interp(z,[-6.,-2.5,4.3,5.3,5.9],[3.0,2.1,.32,.12,-.10])); X=np.linspace(-26,26,160); Z_=np.linspace(-9,6.2,60); XX_,ZZ_=np.meshgrid(X,Z_); S.add(grid(np.stack([XX_,np.interp(ZZ_,[-6.,-2.5,4.3,5.3,5.9],[3.0,2.1,.32,.12,-.10])+.05*np.sin(XX_*2.1+ZZ_*3)+.03*np.sin(XX_*5.),ZZ_],-1),np.stack([XX_,ZZ_],-1),True),Skin('#A88C68',rough=.95,bump=tex.fb(256,sc=14,oc=4,seed=4),bk=.02,size=2.)); W3={0:[],1:[],2:[]}; G4={0:[],1:[],2:[],3:[]}; dk=[]; bm=[]
    for z0 in (4.0,2.55,1.1,-.4,-1.9):
        x=-9.5+r.rand()
        while x<9.5:
            w=.80+.62*r.rand(); h=.52+.42*r.rand()+(.30 if r.rand()<.25 else 0); d=.80; z=z0+.25*(r.rand()-.5); y=gy(z)-.12; c=r.randint(3)
            if not(abs(x+w/2-1.0)<1.15 and z0 in(2.55,1.1)):
                W3[c].append((box(w,h+.12,d,.014),(x+w/2,y,z))); zf=z+d/2; yt=y+h+.12; W3[c]+=[(box(w,.055,.05,.006),(x+w/2,yt,zf-.025)),(box(.05,.055,d,.006),(x+.025,yt,z)),(box(.05,.055,d,.006),(x+w-.025,yt,z))]; k=int(w/.13); W3[c]+=[(box(.055,.05,.05,.006),(x+.05+j*(w-.10)/max(1,k-1),yt+.055,zf-.025)) for j in range(k)]; m=max(1,int(w/.34)); fl=2 if h>.80 else 1; bm+=[(rodm(.014,.09,8).moved(rot=(90,0,0)),(x+.09+j*(w-.18)/max(1,m*2-1),yt-.05,zf+.03)) for j in range(m*2)]
                for f_ in range(fl):
                    for j in range(m):
                        wx=x+w*(j+.5)/m; wy=y+.12+(.20 if fl==1 else .16)+f_*.36
                        if f_==0 and j==m//2: dk.append((card(.13,.30),(wx,y+.27,zf+.004))); dk.append((lathe([(1e-4,0),(.065,0),(.065,.003),(1e-4,.003)],16).moved(rot=(90,0,0)),(wx,y+.42,zf+.001))); continue
                        (G4[r.randint(4)] if r.rand()<.72 else dk).append((card(.095,.15),(wx,wy+.06,zf+.005)))
            x+=w+(.03 if r.rand()<.7 else .28)
    [S.add(merge(*q),plaster(c)) for q,c in zip(W3.values(),('#EFE7D6','#E3D6BC','#D8C6A6'))]; S.add(merge(*dk),flat('#2A2430',.9),shadow=False); S.add(merge(*bm),wood('#6A4A30','#3A2818',.5),shadow=False)
    for j,q in G4.items(): i=S.add(merge(*q),glow('#FFC67E',2.0),shadow=False); S.ticks.append(lit(i,lambda t,j=j:.10+.90*P(t,.35+.62*j,.7,SLOW)))
    tower(S,(1.95,gy(1.8)-.1,1.8),'soomaali',1.75); [S.lamp((x,gy(z)+.75,z+.7),'#FFBE73',lm,2.2).__setitem__('dim',lambda t,j=j:P(t,.35+.5*j,.8,SOFT)) for j,(x,z,lm) in enumerate(((1.6,2.2,1.5),(-1.4,4.0,1.0),(3.6,4.0,1.0),(-.6,1.1,1.0),(4.4,1.0,.9)))]
    x=np.linspace(-60,60,120)
    for j,(z,h_,c) in enumerate(((-34,6.4,'#2C3554'),(-20,5.0,'#232C48'))): y=h_*(.60+.40*np.sin(x*.13+j*2)+.18*np.sin(x*.41+j)); S.add(grid(np.stack([np.stack([x,y,x*0+z],-1),np.stack([x,x*0-.5,x*0+z],-1)])),flat(c,.95))
    for bx,bz,rt,sc in ((-1.35,7.6,16,.36),(2.1,8.6,168,.40),(5.6,7.2,10,.34),(-5.2,7.9,150,.34)): Sdhow(S,(bx,0,bz),rt,sc,move=lambda t,bx=bx,bz=bz,rt=rt,sc=sc:((bx,.014*math.sin(t*1.1+bx),bz),(0,rt,1.8*math.sin(t*.9+bx)),sc)); S.lamp((bx,.7,bz+.4),'#FFBE73',.8,1.5)
    for i,(k,x,z,rt) in enumerate((('dame',-.55,5.15,20),('worker',-.30,5.25,-30),('gent2',.95,5.05,10),('boy',1.12,5.3,-60),('dame2',2.75,5.2,40),('gent',3.0,5.3,-40),('worker',-2.2,5.2,80))): Sfolk(S,k,h=.36*(.68 if k=='boy' else 1.),at=(x,gy(z)-.01,z),rot=rt)
    if p.o['name']: w=1.45; S.add(merge(*[(box(.055,.80,.055,.008),(.15+s_*w*.42,.05,5.75)) for s_ in (-1,1)]),wood('#5A4030','#2E1E14',.6)); n=Nest(S,(.15,.74,5.80)); brass(S,p.o['name'].upper(),(0,0,0),w,.34,n=n); S.lamp((.15,1.2,6.5),'#FFCF98',1.0,1.4)
    S.sun((.45,-.32,-.62),'#FFB98A',1.0,.03,9.,(1,1,2)); S.near=.15; S.look=dict(vig=.24,bloom=.13,exp=1.12,con=1.06); S.sway=(.003,.3); L=p.end-p.t0+1.2; S.path=Trip(Eye((4.6,1.75,14.6),(1.5,1.85,1.),37,0,13.,.0),(-.2,L,Eye((.2,1.95,13.4),(.75,1.95,1.),37,0,12.,.0),dict(ease=GO))); return S
@pic('a town or a village, long ago, how people lived, evening; the news goes round','a small town by the sea at dusk: one lamp after another goes on, boats lie on the water; with a ship behind it if there is one in the story',least=2.8,group='meel',snd=lambda S,p,e,F:S.row('click-rocker-soft',[p.t0+.7+i*.22 for i in range(6)],db=-13.),ship=('',12),name=('',16),**PEO)
def magaalo(D,p):
    ps=p.o['people']
    if ps!='yurub' and not p.o['ship']: return xeeb(D,p)
    begin(D,(p.t0,25.9),rate=1.,stop=32.,wide=(.62,(.6,-.05,0),(.5,-.62,0)),people=ps)
    sk=sky('#0F1D3A','#3E527E','#F0A468',ground='#151A22',stars=.35,clouds=.25,cloud='#C98A8A',seed=7,k=.62); S=World(F,sky=sk,env=sk.env(1.2),fill=1.05,shine=1.1,fog=.0035,fogc='#4A4E68'); S.mirror=0.; wt=water(None,'#12263A',size=6.,rough=.05,amp=.7,mirror=.95,seed=8); S.add(floor(160,120),wt); S.ticks.append(wt.tick); on=lambda s,r,t:.05+.95*P(t,27.35+.15*s+.045*(r%8),.75,SLOW); p.o['ship'] and Sliner(S,name=p.o['ship'].upper(),on=on,move=lambda t:((-2.2+.10*(t-26.),0,0),(0,0,0),1.))
    S.add(box(40,.16,2.7,.02),concrete('#5A5A60',size=1.2),(0,-.02,4.55)); r=R_(5); rf=('#6A3A30','#4A4E58','#5A4434','#6E4A3A'); wl=('#D9C3A0','#B98468','#C9B8A6','#A8705A','#D3CDBE')
    if ps!='yurub': rf=('#CDBFA4',)*4; wl=('#EFE7D6','#E3D3B4','#DCC9A2','#F1EADB','#D9BC8E')
    for i,x in enumerate(np.arange(-9.2,13.4,.78)):
        if ps!='yurub' and 2.6<x<5.: continue
        q=.115+.03*r.rand(); fl=1+r.randint(2); lamps(S,x,r) if i%3==0 else None; Shouse(S,at=(float(x),.14,3.95+.35*r.rand()),rot=float(-4+8*r.rand()),w=4.6,h=2.9*fl+.5,d=4.,floors=fl,cols=2+r.randint(2),wallskin=plaster(wl[i%5]),roof=paint(rf[i%4],.7,.1),k=1.5,sc=float(q),seed=i+3)
    tower(S,(4.55 if ps=='yurub' else 4.75,.14,4.22),ps)
    [S.add(ballm(.026,10),glow('#FFD9A0',5.),(x,.52,5.55),shadow=False) or S.add(rodm(.008,.38,6),iron('#1C1F24'),(x,.14,5.55)) or S.lamp((x,.56,5.6),'#FFBE73',.55,1.3) for x in (-1.4,.9,3.2,5.6)]
    extra(S,p,ps); S.sun((.45,-.32,-.82),'#FFB98A',.75,.03,14.,(2,1,1)); S.near=.15; S.look=dict(vig=.24,bloom=.13,exp=1.12,con=1.06); S.sway=(.003,.3); sh=bool(p.o['ship']); A=Eye((7.2,1.05,12.6),(5.6,2.28,0),37,0,13.,.0) if sh else Eye((6.6,1.10,10.6),(5.0,1.55,3.),33,0,7.,.0); B_=Eye((2.6,1.25,13.2),(1.4,2.42,0),37,0,13.5,.0) if sh else Eye((3.2,1.30,10.0),(2.9,1.62,3.),33,0,6.6,.0); S.path=Trip(A,(25.7,5.4,B_,dict(ease=GO))); return S
def lamps(S,x,r):
    """one more warm window light in a street"""
    S.lamp((float(x),.60,5.05),'#FFBE73',.45,1.2)
def extra(S,p,ps):
    """hills behind the town, boats before it, the name on a board"""
    x=np.linspace(-60,60,120); r=R_(8)
    for j,(z,h_,c) in enumerate(((-34,4.6,'#2C3554'),(-22,3.0,'#232C48'),(-11,1.75,'#1B2439'))):
        if p.o['ship'] and j==2: continue
        y=h_*(.55+.45*np.sin(x*.13+j*2)+.18*np.sin(x*.41+j)); y=np.maximum(y,.1); S.add(grid(np.stack([np.stack([x,y,x*0+z],-1),np.stack([x,x*0-.5,x*0+z],-1)])),flat(c,.95))
    for bx,bz,rt,sc in ((-.9,7.2,18,.24),(6.2,7.6,160,.26),(2.35,8.0,-12,.20)):
        if ps=='yurub' and bx>0: continue
        Sdhow(S,(bx,.0,bz),rt,sc*1.35,move=lambda t,bx=bx,bz=bz,rt=rt,sc=sc:((bx+.03*t%1*0,.012*math.sin(t*1.1+bx),bz),(0,rt,1.6*math.sin(t*.9+bx)),sc*1.35)); S.lamp((bx,.55,bz+.3),'#FFBE73',.5,1.1)
    if p.o['name']:
        w=1.25; bx=2.9 if W>H else 2.28; S.add(merge(*[(box(.05,.95,.05,.008),(bx+s_*w*.42,.14,5.62)) for s_ in (-1,1)]),wood('#5A4030','#2E1E14',.6)); n=Nest(S,(bx,.86,5.66)); brass(S,p.o['name'].upper(),(0,0,0),w,.30,n=n); S.lamp((bx,1.25,6.3),'#FFCF98',.9,1.3)


def Sliner_in(S,m,name):
    n=Sliner(S,name=name,smoke=False,on=lambda s_,r,t:1.); n.base=lambda t=None:m.base(t); return n
@pic('what people believed, a promise, a proud claim, a dream, a famous thing everybody talks about','a small ship in a glass bottle on a round table in a lamplit saloon, its name on a brass plate; people stand round it',least=3.0,group='qof',snd=lambda S,p,e,F:S('cup-touch',p.t0+.8,db=-8.),name=('TITANIC',14),**PEO)
def dhalo(D,p):
    begin(D,(p.t0,34.6),rate=.85,stop=40.8,wide=(.80,(0,-.03,-.25),(0,-.02,0)),people=p.o['people'])
    S=World(F,env=around('#3A2E26','#2A211C','#14100E',.85,[((.4,.75,.5),12,16,'#FFD9A4',2.8),((-.75,.45,.4),10,14,'#FFC88A',1.6)]),fill=.95,shine=1.25); S.add(wall(9,4.8),wood('#6A4028','#341B0E',1.5,seed=6,gloss=.4),(0,0,-2.6)); S.add(floor(9,8),velvet('#5A1E24',1.2),(0,0,.5)); wh=paint('#E9DFC9',.45,.25); gd=gold('#C99A48')
    for x in (-1.25,1.25):      # tall windows with the night sea
        im=np.zeros((360,160,3),np.uint8); im[:]=grad_('#081226','#1E3C63',360)[:,None]; r=R_(int(x*4)+9); [cv2.circle(im,(int(160*r.rand()),int(250*r.rand())),1,(235,225,210),-1) for _ in range(46)]; im[262:]=grad_('#0C1D33','#050B16',98)[:,None]; S.add(card(1.0,2.25),Skin(img=np.ascontiguousarray(im),emit=.95,rough=.15,coat=.8),(x,2.05,-2.55),shadow=False); S.add(merge(*[(box(.08,2.4,.10,.01),(x+s_*.54,.86,-2.52)) for s_ in (-1,1)],(box(1.2,.09,.12,.01),(x,.84,-2.51)),(box(1.2,.12,.14,.02),(x,3.18,-2.50)),(box(.03,2.25,.05),(x,.93,-2.53)),*[(box(1.0,.03,.05),(x,.93+k*.56,-2.53)) for k in (1,2,3)]),wh)
    S.add(merge(*[(column(3.5,.10),(x,0,-2.35)) for x in (-2.15,0,2.15)]),wh); [S.add(ballm(.075,20),glow('#FFDCA6',3.2),(x+s_*.13,2.45,-2.16),shadow=False) for x in (0,) for s_ in (-1,1)]; S.lamp((0,2.45,-1.9),'#FFC98A',1.3,2.2)
    # the table
    y0=.80; S.add(lathe([(1e-4,0),(.95,0),(.965,.015),(.955,.035),(1e-4,.036)],80),wood('#7A4A2A','#3A1E10',1.1,seed=8,gloss=.7),(0,y0-.036,0)); u=np.linspace(0,2*np.pi,181); k=.5+.5*np.sin(u*15); P_=np.array([[((.985+.05*v+.035*v*q_)*math.sin(a),y0-.004-.44*v,(.985+.05*v+.035*v*q_)*math.cos(a)) for a,q_ in zip(u,k)] for v in np.linspace(0,1,6)]); S.add(grid(P_),linen('#EFE6D4',.5,.1)); S.add(lathe([(.62,.0),(.985,.0),(.99,.004)],80),linen('#F4ECDC',.5,.0),(0,y0+.002,0))
    B_=Nest(S,(0,y0,.10)); cr=wood('#5A3018','#2A140A',.7,seed=5,gloss=.8)
    for x in (-.25,.25): B_.put(box(.05,.105,.30,.012),cr,(x,0,0)); B_.put(box(.05,.05,.08,.012),cr,(x,.10,.12)); B_.put(box(.05,.05,.08,.012),cr,(x,.10,-.12))
    B_.put(merge((box(.55,.030,.05,.008),(0,.03,.11)),(box(.55,.030,.05,.008),(0,.03,-.11))),cr); a=printed(120,30,lambda cv:(cv.drawRect(skia.Rect.MakeWH(120,30),fill('#C99A48')),cv.drawRect(skia.Rect.MakeXYWH(2,2,116,26),stroke('#5A3A12',.8)),cv.drawPath(tpath(p.o['name'].upper(),SER,(z:=fit(p.o['name'].upper(),SER,16,96,.18)),60,15+z*.36,'c',.18),fill('#3A220A'))),6.); B_.put(card(.23,.0575),Skin(img=np.ascontiguousarray(a[...,:3]),rough=.25,metal=.6,coat=.5),(0,.052,.1365)); cy,R=.275,.170; prof=[(1e-4,-.44),(R*.80,-.437),(R*.95,-.422),(R,-.390),(R,.225),(R*.96,.270),(R*.72,.325),(R*.40,.372),(.050,.405),(.046,.520),(.054,.524),(.054,.548),(.046,.552),(.040,.552)]; B_.put(lathe(prof,64).moved(rot=(0,0,-90)),glass('#A9C4CC',.055),(0,cy,0),shadow=False); [B_.put(merge(*[(ballm(1.,16),(x,cy+R*math.cos(v)*.985,R*math.sin(v)*.985),(math.degrees(v),0,0),(L_,.0012,w)) for x,v,L_,w in P_]),Skin('#FFFFFF',emit=.55,rough=.9,al=.42,soft=True),shadow=False) for P_ in ([(-.06,.62,.27,.010),(.17,.62,.035,.009),(-.10,.80,.20,.004)],)]; B_.put(lathe([(1e-4,0),(.038,0),(.043,.075),(1e-4,.078)],24).moved(rot=(0,0,-90)),Skin('#B98A5A',rough=.9),(.500,cy,0))
    # its small sea, its small ship
    lv=-.060; wz=math.sqrt(R*R-lv*lv)*.975; X=np.linspace(-.415,.300,90); Z_=np.linspace(-wz,wz,24)
    def sea_(t): XX_,ZZ_=np.meshgrid(X,Z_); e=np.clip((.32-XX_)/.10,0,1)**.5*np.clip((XX_+.43)/.05,0,1)**.5; y=.0045*(np.sin(XX_*38+t*1.5)+.6*np.sin(ZZ_*52-t*1.2+XX_*21)); return grid(np.stack([XX_,cy+lv+y,ZZ_*e],-1),np.stack([XX_,ZZ_],-1),True)
    w_=B_.put(sea_(0.),Skin('#154A68',rough=.16,coat=.6)); S.ticks.append(lambda t:setattr(w_,'mesh',sea_(t))); an=np.linspace(math.acos(clamp(-lv/R)),-math.acos(clamp(-lv/R)),26); e=np.clip((.32-X)/.10,0,1)**.5*np.clip((X+.43)/.05,0,1)**.5; B_.put(grid(np.stack([np.stack([X,cy-R*.972*math.cos(v)*(.35+.65*e)+lv*(1-e)*.65,R*.972*math.sin(v)*e],-1) for v in an]),None),Skin('#0E3048',rough=.18,coat=.6,two=True))
    m=B_.nest(move=lambda t:((-.035,cy+lv+.004+.0015*math.sin(t*1.3),0),(0,0,.9*math.sin(t*1.05)),.0232)); Sliner_in(S,m,p.o['name'].upper()); B_.lamp((-.05,cy+.05,.22),'#FFC98A',.5,.5)
    # those who believe it
    for k,x,z,r_,q in (('gent2',-.52,-1.10,18,{}),('dame',-.10,-1.42,4,dict(arm='hold')),('gent',.34,-1.12,-12,{}),('dame2',.80,-1.05,-24,dict(arm='hold')),('dame3',-.98,-.90,38,{}),('officer',1.25,-.70,-44,{})): Sfolk(S,k,move=lambda t,x=x,z=z,r_=r_,k=k:((x,0,z),(0,r_+2.5*math.sin(t*.7+x*5),.5*math.sin(t*.9+x*3)),tall(k)),**q)
    [S.add(ballm(.028,14),glow('#FFDFA8',5.),(x,3.15+.05*math.sin(x*9),-.5+z),shadow=False) for x in np.linspace(-.5,.5,7) for z in (-.2,.2)]; S.spot((.35,3.5,1.5),(0,1.0,0),40,'#FFDCAE',6.5,.5,.10,6.); S.lamp((-.7,1.7,1.1),'#FFC98A',1.0,2.3); S.lamp((.2,1.75,-.35),'#FFD2A0',1.2,1.7); S.near=.08; S.look=dict(vig=.32,bloom=.13,exp=1.12,con=1.06); S.sway=(.003,.3); A=Eye((-.30,1.58,3.95),(-.02,1.32,0),34,0,3.85,.012); C=Eye((.05,1.38,2.85),(.0,1.19,.05),34,0,2.75,.012); S.path=Trip(A,(34.4,5.6,C,dict(ease=GO))); return S
def icemesh(peaks,seed=3,a=2.7,b=2.4,n=330):
    """an iceberg: every peak = many cut planes, below them cliffs; snow above, blue in the cracks. peaks = [(x,z,height,steepness)] -> mesh, picture"""
    m=int(n*b/a); x,z=np.meshgrid(np.linspace(-a,a,n),np.linspace(-b,b,m)); r=R_(seed); Y=np.full(x.shape,-3.)
    f=cv2.resize(tex.fb(512,sc=6,oc=6,seed=seed,gain=.55),(n,m)); g=cv2.resize(tex.fb(512,sc=18,oc=4,seed=seed+4,gain=.55),(n,m)); wx=x+.20*(f-.5); wz=z+.20*(g-.5)
    for px,pz,ph,sl in peaks:
        y=np.full(x.shape,float(ph))+.22*(x-px)*(r.rand()-.5)
        for ring_,(s0,s1,o0,o1) in enumerate(((.5,1.1,-.10,.05),(1.4,2.6,.10,.42),(4.2,9.,.62,1.0))):
            k=(5,8,9)[ring_]
            for i in range(k): v=(i+.8*r.rand())/k*2*np.pi+ring_; s_=sl*mix(s0,s1,r.rand()); o=mix(o0,o1,r.rand())*(.55+.16*ph); y=np.minimum(y,ph-s_*((wx-px)*math.cos(v)+(wz-pz)*math.sin(v)-o))
        Y=np.maximum(Y,y)
    ri=1-np.abs(2*f-1); Y=Y+.16*(ri-.6)+.10*(g-.5); cr=np.clip((ri-.93)/.05,0,1); Y=Y-.10*cr; lay=.035*np.sin(Y*9+f*5); Y=(Y+lay).clip(-1.2,99).astype(np.float32)
    P_=np.stack([x,Y,z],-1); M_=grid(P_,np.stack(np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,m)),-1),True); gy,gx=np.gradient(Y,2*b/m,2*a/n); st=np.hypot(gx,gy); up=1/np.sqrt(1+st**2); s_=np.clip((up-.30)/.42,0,1)[...,None]; cv_=np.clip((cv2.GaussianBlur(Y,(0,0),5)-Y)*5.,0,1)[...,None]; lo=np.clip((.9-Y)/.9,0,1)[...,None]
    c=bgr('#7FB0D2')*(1-s_)+bgr('#F3F8FC')*s_; c=c*(1-cv_*.75)+bgr('#2F78AE')*cv_*.75; c=c*(1-lo*.45)+bgr('#3C86A8')*lo*.45; c=c*(.86+.26*g[...,None]); c=np.where(cr[...,None]>.4,c*.6+bgr('#2A74B4')*.4,c); return M_,np.ascontiguousarray(cv2.resize(c.clip(0,255).astype(np.uint8),(1024,int(1024*b/a)),interpolation=cv2.INTER_CUBIC))
ICE_=np.random.RandomState(4).rand(150,5)

@pic('a hidden danger, a warning, the moment it strikes, an accident at sea','a ship glides through the night into a mountain of ice; on the word ice breaks off and falls',least=3.2,group='dhacdo',snd=lambda S,p,e,F:(S('stone-touch',e.get('hit',p.t0+2.2),db=-3.),S('stone-slide',e.get('hit',p.t0+2.2)+.15,db=-7.)),hit=('ku dhacay',16),name=('TITANIC',12))
def baraf(D,p):
    t1=max(p.t0+1.4,p.T('hit',.45)); begin(D,(p.t0,44.3-min(3.0,t1-p.t0)),(t1,44.3),rate=.75,stop=47.6,wide=(.74,(-1.,.2,.6),(.6,-.5,0)))
    S=sea(11,.006,'#081624',.45,10.); T=44.30; u_=lambda t:t-T
    def X(t): u=t-T; return -.55+(1.10*u if u<0 else 1.10*(1-math.exp(-u*.75))/.75)
    n=Sliner(S,name=p.o['name'].upper(),on=lambda s_,rw,t:1.,move=lambda t:((X(t),0,-.62),(0,0,.20*math.sin((t-T)*5.)*math.exp(-max(0,t-T)*1.3) if t>T else 0.),1.)); BX,BZ=9.6,2.62; m,im=icemesh([(.0,.0,5.9,1.),(-1.15,.75,3.7,1.),(1.15,.55,3.1,1.1),(.25,1.35,2.5,1.),(-1.6,-.5,2.2,1.)]); S.add(m,Skin(img=im,rough=.42,coat=.30,through=.10,emit=.03),(BX,-.30,BZ)); m2,im2=icemesh([(0,0,1.25,1.),(-.9,.5,.8,1.),(.95,-.4,.6,1.)],8,1.9,1.5,150); S.add(m2,Skin(img=im2,rough=.42,coat=.3,emit=.03),(15.0,-.24,4.30),(0,30,0)); m3,im3=icemesh([(0,0,.8,1.),(.7,.3,.5,1.)],12,1.4,1.1,120); S.add(m3,Skin(img=im3,rough=.42,coat=.3,emit=.03),(16.6,-.22,-.55),(0,75,0),.62)
    S.sun((-.50,-.62,-.34),'#D3E2F8',1.25,.03,14.,(10,1.5,1.5)); lp=S.lamp((0,1.8,2.2),'#FFB765',2.6,4.6); S.ticks.append(lambda t:lp.__setitem__('at',np.array([X(t)+8.4,2.7,.55]))); lp2=S.lamp((0,1.8,2.2),'#FFB765',1.5,3.6); S.ticks.append(lambda t:lp2.__setitem__('at',np.array([X(t)+10.6,1.1,.75])))
    r=R_(12)      # ice breaks off and falls, slowly
    for i in range(46):
        s=.028+.095*r.rand()**1.8; a,b,c,d_,e=r.rand(5); t0=T-.05+1.5*a; x0=9.2+2.2*b; y0=1.9+1.9*c*(1-.3*b); z0=1.02+.42*e; g_=1.15
        S.add(rock(1.,seed=i+2,n=9,flat=.8),Skin('#EAF3FB',rough=.35,coat=.5,emit=.05),move=lambda t,s=s,t0=t0,x0=x0,y0=y0,z0=z0,d_=d_,e=e:(lambda u:None if u<0 or y0-.5*g_*u*u<-.1 else ((x0+.30*u*(d_-.3),y0-.5*g_*u*u,z0-.55*u*(.3+e)),(110*u*d_,80*u*e,60*u),s*min(1.,.35+u*3)))(t-t0))
    S.dust(lambda t:None if t<T else (lambda u,q:np.c_[9.0+2.6*q[:,0]+.35*(q[:,1]-.5)*u*5,1.6+1.9*q[:,2]-.30*(u*(.4+q[:,3]))**2,.95+.5*q[:,4],np.clip(1.1-u*.50*(.6+q[:,3]),0,1)*np.clip((u*1.4-q[:,0])*3,0,1)])(t-T,ICE_),'#E8F4FF',.016,1.0)
    S.near=.1; S.look=dict(vig=.32,bloom=.13,exp=1.14,con=1.07); A=Eye((25.2,1.75,5.1),(8.4,2.95,1.05),43,0,16.,.0); C=Eye((23.0,1.55,4.75),(8.9,2.70,1.05),43,0,14.,.0); S.path=Trip(A,(40.9,5.8,C,dict(ease=GO))); return S

@pic('inside something: rich above and poor below, a danger that grows, water comes in, nobody notices','a ship cut open like a doll house: above they dance under lamps, below cases and barrels; on the word the water comes in and rises',least=4.4,group='dhacdo',snd=lambda S,p,e,F:S.air(e.get('water',p.t0+2.),min(p.end,e.get('water',p.t0+2.)+2.6),db=-9.),water=('biyaha',16),**PEO)
def gudaha(D,p):
    t1=max(p.t0+1.9,p.T('water',.45)); begin(D,(p.t0,47.2-min(2.6,t1-p.t0)),(t1,47.2),rate=.8,stop=52.4,wide=(.80,(0,-.35,0),(0,-.45,0)),people=p.o['people'])
    sk=sky('#03060D','#081226','#16294A',ground='#04070D',stars=0.,k=.7); S=World(F,sky=sk,env=around('#3A3C48','#2A2622','#141210',.8,[((.3,.8,.5),14,18,'#FFD9A4',2.0),((-.7,.3,.5),10,14,'#9FC2E8',.8)]),fill=.9,shine=1.1); Sstars(S,500,.045,1.4,low=6.); st=Skin('#2A3342',rough=.40,metal=.35,coat=.3); ed=paint('#B5432F',.45,.25); wt_=paint('#E6E0D2',.5,.2); D0=-1.7
    # floors and walls of steel; where the ship is cut open the edge is red
    for y,h_ in ((-.62,.22),(2.42,.18),(5.30,.18)): S.add(box(7.4,h_,1.9,.0),st,(0,y,D0/2)); S.add(box(7.4,h_,.03,.0),ed,(0,y,.10))
    for x in (-3.05,-1.0,1.0,3.05): S.add(box(.10,2.82,1.8,.0),st,(x,-.40,D0/2)); S.add(box(.10,2.82,.03,.0),ed,(x,-.40,.10))
    for x in (-3.05,3.05): S.add(box(.12,2.70,1.8,.0),wt_,(x,2.60,D0/2)); S.add(box(.12,2.70,.03,.0),ed,(x,2.60,.10))
    S.add(wall(7.4,2.85),plates('#3A4352',4,512,3.2,1.6),(0,-.40,D0)); S.add(merge(*[(box(.07,2.82,.09,.0),(x,-.40,D0+.06)) for x in np.arange(-2.7,2.9,.44)]),st); S.add(wall(6.1,2.72),paint('#D9CDB4',.55,.15),(0,2.60,D0)); S.add(wall(7.4,1.5),paint('#E3DFD6',.5,.2),(0,5.48,D0-1.2)); S.add(merge(*[(box(.62,.78,.03,.01),(x,2.76,D0+.02)) for x in np.arange(-2.6,2.7,.74)],(box(6.1,.07,.06,.01),(0,3.62,D0+.02)),(box(6.1,.12,.07,.01),(0,2.60,D0+.02)),(box(6.1,.14,.10,.02),(0,5.16,D0+.03))),paint('#7A5236',.45,.35)); S.add(box(5.9,.012,1.6),velvet('#6A2028',1.),(0,2.60,D0/2))
    S.add(wall(7.4,4.2),plates('#4A2A28',7,512,4.2,2.1),(0,-4.82,.10)); S.add(box(7.4,.10,.06,.0),ed,(0,-1.62,.11))
    # above: the lamps burn, they talk, they dance. he in the round window
    window_him(S,(0,4.36),.50,D0+.03); S.lamp((0,4.36,D0+.9),'#FFCFA0',.6,1.6)
    for x in (-1.95,1.95): S.add(merge(rodm(.012,.42,8).moved((x,4.86,-.95)),lathe([(.0,.0),(.16,.0),(.17,.012),(.05,.05),(1e-4,.05)],30).moved((x,4.82,-.95))),gold('#C99A48')); [S.add(ballm(.048,16),glow('#FFDCA6',4.2),(x+.14*math.cos(v),4.80,-.95+.14*math.sin(v)),shadow=False) for v in np.arange(5)*2*np.pi/5]; S.lamp((x*.85,4.45,-.35),'#FFC98A',2.1,2.7)
    cp=[(('gent',-1.62,-.78,1),('dame',-1.62,-.78,-1),15.),(('gent2',1.42,-.86,1),('dame2',1.42,-.86,-1),-13.)]
    for (k1,x,z,_a),(k2,_x,_z,_b),v in cp:
        for k,sg in ((k1,1),(k2,-1)): Sfolk(S,k,move=lambda t,x=x,z=z,sg=sg,v=v:((x+sg*.20*math.sin(math.radians(v*(t-45)+40)),2.61+.008*abs(math.sin(t*2.2)),z+sg*.20*math.cos(math.radians(v*(t-45)+40))),(0,v*(t-45)+40+(180 if sg>0 else 0),0),1.),arm='hold' if sg<0 else None)
    [Sfolk(S,k,move=lambda t,x=x,z=z,r_=r_:((x,2.61,z),(0,r_+4*math.sin(t*.6+x),0),1.),**q) for k,x,z,r_,q in (('dame3',-.42,-1.20,30,dict(arm='hold')),('gent',.26,-1.24,-32,{}),('miss',2.55,-.55,-60,{}),('gent2',-2.62,-.60,62,{}))]
    # the open deck, the night
    S.add(merge(*[(rodm(.02,.98,8),(x,5.48,-.02)) for x in np.arange(-3.4,3.5,.62)],(box(7.2,.05,.05,.01),(0,6.44,-.02)),(box(7.2,.022,.022,.004),(0,6.12,-.02)),(box(7.2,.022,.022,.004),(0,5.82,-.02))),wt_); [S.add(ballm(.05,14),glow('#FFDCA6',4.),(x,6.75,-2.75),shadow=False) for x in (-2.2,0,2.2)]; [S.lamp((x,6.6,-2.0),'#FFC27A',1.1,2.4) for x in (-2.2,2.2)]; S.add(lathe([(.62,0),(.62,3.),(.60,3.)],50),Skin('#C48A4C',rough=.5,coat=.15),(1.35,5.48,-3.6)); [Sfolk(S,k,at=(x,5.49,-.62),rot=r_) for k,x,r_ in (('officer',-1.15,150),('gent',.62,40))]
    # below: cases, sacks, barrels; the water
    L=(lambda t:1.62*bez(.40,.0,.75,.9)(clamp((t-47.2)/5.2)),lambda t:1.05*bez(.45,.0,.75,.9)(clamp((t-48.6)/4.6)),lambda t:.50*bez(.45,.0,.75,.9)(clamp((t-49.9)/4.0))); XR=((1.05,3.0),(-.95,.95),(-3.0,-1.05)); y0=-.40; lamp_=lambda x,f:(S.add(ballm(.045,14),glow('#FFC67E',4.),(x,2.10,-.90),shadow=False),S.add(rodm(.008,.24,6),iron('#1C1F24'),(x,2.14,-.90)),S.lamp((x,1.75,-.45),'#FFBE73',1.9,2.3)); [lamp_(x,1) for x in (-2.02,0.,2.02)]
    fl=lambda j,h_:(lambda t:max(0.,L[j](t)-h_)); tr=paint('#7A4A30',.45,.3); tk=paint('#3E4A5A',.45,.3); wd=wood('#8A5E3A','#4A2C18',.9)
    def fmove(j,x,z,h_,a,wt): return lambda t:((x+.03*math.sin(t*.7+x*3)*min(1.,L[j](t)*2),y0+fl(j,h_)(t)+.012*math.sin(t*1.5+x*5)*min(1.,fl(j,h_)(t)*9),z),(3*math.sin(t*.8+x)*min(1.,fl(j,h_)(t)*6),a+4*min(1.,fl(j,h_)(t)*2)*math.sin(t*.4+x),wt*min(1.,fl(j,h_)(t)*4)*math.sin(t*.9+z)),1.)
    for j,x,z,(w1,h1,d1),a,sk_ in ((0,1.62,-.70,(.70,.46,.44),12,tr),(0,2.45,-.95,(.62,.40,.42),-16,tk),(0,2.42,-.45,(.44,.34,.36),30,wd),(1,-.42,-.80,(.76,.52,.50),-9,wd),(1,.45,-.62,(.62,.42,.42),20,tr),(1,.10,-1.20,(.60,.60,.50),4,wd),(2,-2.45,-.85,(.70,.50,.46),14,tk),(2,-1.62,-.60,(.50,.38,.38),-22,wd)): m=Nest(S,move=fmove(j,x,z,h1*.62,a,3.)); m.put(box(w1,h1,d1,.015),sk_); m.put(merge((box(w1*.09,h1+.008,d1+.012,.003),(-w1*.30,-.002,0)),(box(w1*.09,h1+.008,d1+.012,.003),(w1*.30,-.002,0))),paint('#2A1C12',.5,.2) if sk_ is not wd else wood('#5A3A22','#2A180C',.8))
    for j,x,z in ((0,1.30,-1.20),(2,-2.10,-1.25)): S.add(barrel(.62,.22),wd,move=fmove(j,x,z,.40,0,5.))
    for (a,b),j in zip(XR,range(3)):
        g=S.add(box(1.,1.,1.),Skin('#12506E',rough=.08,coat=.7,al=.56,soft=True,two=True,emit=.03)); tp=S.add(floor(1.,1.,1),Skin('#2E7C9C',rough=.07,coat=1.,al=.66,soft=True,two=True,emit=.03),shadow=False); X=np.linspace(a+.06,b-.06,40); Z_=np.linspace(D0+.04,.085,14)
        ln=S.add(tube([(a,0,0),(b,0,0)],.01,5),Skin('#D9F0F6',rough=.4,emit=.35),shadow=False)
        def tick(t,g=g,tp=tp,a=a,b=b,j=j,X=X,Z_=Z_,ln=ln):
            h_=L[j](t); g.on=tp.on=ln.on=h_>.012
            if h_>.012: XX_,ZZ_=np.meshgrid(X,Z_); y=y0+h_+.012*np.sin(XX_*5.2+t*1.7+j)+.008*np.sin(ZZ_*7-t*1.3+XX_*3); tp.mesh=grid(np.stack([XX_,y,ZZ_],-1),np.stack([XX_,ZZ_],-1),True); g.mesh=box(b-a-.02,h_,-D0+.06).moved(((a+b)/2,y0,(D0+.085)/2)); ln.mesh=tube([(float(u),float(v),.088) for u,v in zip(X,y[-1])],.0075,5)
        S.ticks.insert(0,tick)
    # through thin gaps in the side the sea comes in; over the walls it goes on to the next room
    r=R_(6); jt=[(2.86,.62,-1.05),(2.86,.42,-.55),(2.86,.95,-1.35)]; qd=r.rand(260,5)
    def spray(t):
        k=P(t,47.0,.9,SOFT)
        if k<=0: return None
        o=[]
        for i,(a,b,c,d_,e) in enumerate(qd):
            x0,yy,z0=jt[i%3]; u=(a+t*.62)%1.; x=3.0-(.95+.35*b)*u; y=yy+.10*(c-.5)*u-1.05*u*u; z=z0+.22*(d_-.5)*u
            if y>y0+L[0](t)-.02: o.append((x,y,z,k*(1-u*.55)*(.4+.6*e)))
        return np.array(o) if o else None
    S.dust(spray,'#CFEBFA',.014,1.25); S.add(merge(*[(box(.03,.035,.34,.004),(2.985,y-.01,z)) for _,y,z in jt]),flat('#04080E',.9))
    S.sun((-.30,-.35,-.88),'#A9C2EC',.55,.04,8.,(0,2.4,0)); S.near=.12; S.look=dict(vig=.28,bloom=.12,exp=1.10,con=1.06); S.sway=(.003,.3); A=Eye((-.10,4.45,12.6),(0,4.20,-.6),30,0,13.,.0); A1=Eye((.0,4.30,12.1),(.05,4.02,-.6),30,0,12.6,.0); C=Eye((.55,2.05,11.4),(.50,1.62,-.6),30,0,12.,.0); C1=Eye((.60,1.75,10.5),(.62,1.28,-.6),30,0,11.,.0); S.path=Trip(A,(45.4,2.4,A1,dict(ease=GO)),(47.45,2.3,C,dict(ease=EASY)),(49.6,2.6,C1,dict(ease=GO))); return S

@pic('it sinks, it ends, the last hours, the lights go out, a call for help','the ship leans, her windows go dark one part after another, a white rocket rises over the bridge',least=3.0,group='dhacdo',snd=lambda S,p,e,F:S('shimmer-short-soft',e.get('name',p.t0+1.6)+.6,db=-11.),name=('TITANIC',12))
def degid(D,p):
    begin(D,(p.t0,50.6),(p.t0+1.9,52.35),rate=.75,stop=55.2,wide=(.72,(0,0,0),(0,-.2,0)))
    S=sea(5); th=lambda t:1.2+5.4*bez(.35,.0,.55,1.)(clamp((t-50.6)/4.2)); off=lambda s,rw:51.55+s*.20+(rw%4)*.06; S.sun((-.35,-.55,-.75),'#8FB2E6',.60,.03,18.,(4,1,0)); on=lambda s,rw,t:1. if s>6 else 1-smooth((t-off(s,rw))/.7)
    Sliner(S,name=p.o['name'].upper(),move=lambda t:((0,-.10*th(t),0),(0,0,-th(t)),1.),on=on)
    # a white rocket over the bridge, slowly
    T=52.55; top=np.array([5.2,8.9,.5]); a0=np.array([5.6,2.7,.4]); ps=lambda t:a0+(top-a0)*(1-(1-clamp((t-51.0)/1.55))**2)
    S.draw(lambda t:None if not 51.0<t<53.2 else np.c_[np.array([ps(q) for q in np.linspace(max(51.0,min(t,T)-.55),min(t,T),18)]),np.linspace(0,1,18)],'#FFE7C0',.042,lambda t:2.8*(1-clamp((t-T)/.6))); r=R_(3); d=r.randn(150,3); d/=np.linalg.norm(d,axis=1)[:,None]; sp=.45+.55*r.rand(150)
    S.dust(lambda t:None if t<T else np.c_[top+d*(sp*2.6*(1-math.exp(-(t-T)*1.5)))[:,None]-[0,.22*(t-T)**2,0],(.7+.3*np.sin(t*7+np.arange(150)))*np.clip(1.2-(t-T)*.42,0,1)],'#F4F8FF',.045,3.0); f_=S.lamp(tuple(top-[0,.4,-1.5]),'#DCE8FF',6.,22.,.3); f_['dim']=lambda t:0. if t<T else smooth((t-T)/.35)*math.exp(-(t-T)*.7)
    S.path=Trip(Eye((23.2,2.5,18.4),(1.1,2.7,0),36,0,28.,.0),(50.6,4.0,Eye((22.4,2.1,17.3),(.6,2.45,0),35,1.2,28.,.0),dict(ease=GO))); S.near=.2; return S

@pic('rescue, those who were saved, women and children first, who had to stay, goodbye','a lifeboat full of people comes down the side of a ship on its ropes by the light of one lantern',least=4.0,group='dhacdo',snd=lambda S,p,e,F:S('foley-wood-slide',p.t0+.8,db=-8.),**PEO)
def doonyo(D,p):
    begin(D,(p.t0,52.6),rate=.9,stop=59.5,wide=(.72,(.2,0,0),(.2,-.1,0)),people=p.o['people'])
    sk=sky('#03060D','#081226','#16294A',ground='#04070D',stars=0.,k=.7); S=World(F,sky=sk,env=sk.env(1.5),fill=1.15,shine=1.2,fog=.010,fogc='#0C1628'); Sstars(S); S.mirror=0.; wt=water(None,'#0A1C2E',size=5.,rough=.05,amp=.8,mirror=.95); S.add(floor(80,60).moved((0,0,10)),wt); S.ticks.append(wt.tick); hs=plates('#1A2230',5); G_=Nest(S,rot=(0,0,-4.5)); G_.put(wall(44,13.),hs,(0,-3.,-.05)); G_.put(wall(44,2.4),paint('#E3DFD6',.5,.2),(0,10.0,-.04)); G_.put(box(44,.12,.12,.02),paint('#C9A45A',.4,.4),(0,9.95,.02)); PN=pane(); rr=R_(6); PO=[(x*1.15,y) for y in (3.7,5.55,7.4) for x in range(-14,15) if not(abs(x*1.15-.20)<.95 and y==5.55)]; G_.put(portrings(PO,.21),Skin('#B98F48',rough=.30,metal=1.)); lo=[p for p in PO if rr.rand()>.16]; G_.put(panes(lo,.182),PN,shadow=False); G_.put(discs([p for p in PO if p not in lo],.19),Skin('#0C1626',rough=.10,coat=.9))
    for x in (-2.9,-.6,1.7): G_.lamp((x,6.0,1.3),'#FFB45E',1.25,4.4)
    G_.put(merge(*[(rodm(.022,1.05,8),(x*.8,12.4,-.02)) for x in range(-14,15)],(box(24,.06,.06,.01),(0,13.42,-.02)),(box(24,.03,.03,.005),(0,12.95,-.02))),paint('#E8E4DA',.5,.2)); [G_.put(merge(tube(smooth3([(x,11.6,.02),(x,13.3,.10),(x,14.3,.75),(x,14.35,1.42)],22),.075,12),box(.10,.22,.10,.02).moved((x,14.12,1.42))),paint('#E8E4DA',.45,.3)) for x in (-2.35,2.35)]
    for i,(k,x) in enumerate((('gent',-3.3),('worker',-1.35),('gent2',-.45),('hosono',.55),('gent',1.45),('officer',3.25),('worker',-4.4),('gent2',4.3))): Sfolk(S,k,at=(x+1.02,12.42-x*.078,-.42),rot=8*math.sin(i*3))
    G_.lamp((0,14.0,1.2),'#FFC27A',2.6,4.6); by=lambda t:mix(9.6,3.0,P(t,51.9,4.5,lambda k:.6*k+.4*k*k*(3-2*k) if 0<k<1 else float(k>=1)))-.05*max(0.,t-56.4); zb=1.42
    M=Nest(S,move=lambda t:((0,by(t),zb),(1.0*math.sin(t*.9),0,-1.5+1.1*math.sin(t*.75)),1.)); Slifeboat(M,6.4,2.05,.95)
    for sx in (-1,1): S.ticks.append((lambda it,sx:lambda t:setattr(it,'mesh',tube([(sx*2.35,by(t)+1.02-sx*.05,zb),(sx*2.35+.02,by(t)+4.,zb),(sx*2.35+1.02,14.2-sx*.18,zb)],.022,6)))(S.add(tube([(0,0,0),(0,1,0),(0,2,0)],.02,6),flat('#C9B48C',.9)),sx)); M.put(merge(box(.10,.20,.14,.02).moved((sx*2.35,1.02,0)),tube([(sx*2.35,.55,-.10),(sx*2.35,1.02,0),(sx*2.35,.55,.10)],.018,6)),iron('#3A3530'))
    seat=[('dame',-.78,.22,8,1.),('girl',-.22,.50,-6,.0),('dame2',.46,.20,-8,1.),('boy',.92,.50,-10,.0),('dame3',1.32,.16,-16,1.),('miss',-1.52,.14,20,1.),('dame2',2.02,.05,-25,1.),('girl',-1.18,.52,14,.0),('dame3',-.16,-.46,6,1.),('miss',.92,-.48,-10,1.),('dame',-1.22,-.50,16,1.)]; lw=lambda t:.35+.65*P(t,56.0,1.0,SOFT); lk=lambda t:P(t,56.9,.9,SOFT)
    for i,(k,x,z,a,g) in enumerate(seat):
        over={} if i<8 else dict(a=('#5A3A4A','#3E4A5E','#4A5A48')[i-8]); kid=k in('girl','boy'); hh=None; y=.30 if not kid else .24; q=Sfolk(S,k,sit=True,h=1.04 if kid else None,arm='hold' if i in (0,4,8) else None,belt='#E9E0CE' if i in (2,5,9) else None,**over); q.move=lambda t,x=x,z=z,y=y,a=a,i=i:(lambda P_:(tuple(P_),(0,a+3*math.sin(t*.8+i),1.2*math.sin(t*1.1+i*2)-1.5),1.))(M.where((x,y,z),t))
    for sx,rt in ((-2.62,35),(2.62,-35)): q=Sfolk(S,'sailor',arm='up'); q.move=lambda t,sx=sx,rt=rt:(tuple(M.where((sx*.98,.28,0),t)),(0,rt,-1.5),1.)
    M.put(rodm(.014,1.20,8),wood('#6A4428'),(-.34,.70,-.10)); M.put(merge((lathe([(1e-4,0),(.062,0),(.066,.02),(.052,.03)],20),(-.34,1.88,-.10)),(lathe([(.052,.20),(.066,.21),(.030,.27),(.012,.30),(1e-4,.30)],20),(-.34,1.88,-.10)),*[(rodm(.005,.18,6),(-.34+.050*math.cos(v),1.90,-.10+.050*math.sin(v))) for v in np.linspace(0,2*np.pi,5)[:-1]]),iron('#2A2622')); M.put(lathe([(1e-4,0),(.036,.01),(.042,.09),(.030,.15),(1e-4,.17)],20),glow('#FFC266',6.),(-.34,1.91,-.10),shadow=False)
    M.lamp((-.30,2.08,.95),'#FFB968',lambda t:3.3*(.93+.07*math.sin(t*5)*math.sin(t*3.1))*lw(t),3.4); M.lamp((-.05,1.45,2.05),'#FFC68A',lambda t:.9*lw(t)+1.1*lk(t),2.2); S.sun((-.30,-.6,-.75),'#86A8DE',.55,.03,9.,(0,6,1)); S.near=.12; S.look=dict(vig=.32,bloom=.14,exp=1.15,con=1.06); S.sway=(.005,.35)
    window_him(S,(.20,5.52),.52,.02,G_); cov=G_.put(discs([(.20,5.52)],.525,.030),Skin('#0C1626',rough=.10,coat=.9,soft=True,al=.97),shadow=False); S.ticks.append(lambda t:(cov.skin.k.__setitem__('al',.97*(1-P(t,55.35,1.1,SOFT))),setattr(cov,'on',cov.on and t<56.45))); S.rides=lambda t:((-3.5,by(t)-.1,.25),(3.5,by(t)+2.75,2.7))
    def path(t):
        y=by(t); a=Eye((3.3,y+1.2,11.4),(.35,y+2.55,1.0),42,3.0,10.6,.0); b=Eye((-.58,y+2.10,8.7),(.08,y+1.72,1.4),33,1.2,7.3,.008); c=Eye((-.30,y+2.00,7.5),(.07,y+1.62,1.4),32,.8,6.1,.008); u=P(t,53.55,2.6,GO); v=GO(clamp((t-55.7)/2.6)); return Eye.mix(Eye.mix(a,b,u),c,v) if u>0 else a
    w0=[*WF]; S.path=lambda t:(WF.__setitem__(slice(None),w0),path(t))[1]; return S
# ================================================================ more places of the same night
def page(cv,w,h,side,o):
    """the leaves of the old book: left a drawing, right the name and the year of the story"""
    ink='#33261A'; cv.drawRect(skia.Rect.MakeXYWH(14,14,w-28,h-28),stroke(ink,1.1,.45)); cv.drawRect(skia.Rect.MakeXYWH(19,19,w-38,h-38),stroke(ink,.5,.4)); r=R_(5+side)
    if side in(0,2): engrave(cv,o.get('art','markab'),w,h,ink,o); return
    z=fit(o['title'],SER,40,w-64); L=[o['title']] if z>27 or ' ' not in o['title'] else two(o['title']); z=min(fit(q,SER,40,w-64) for q in L); y=92; [cv.drawPath(tpath(q,SER,z,w/2,y+i*z*1.12,'c'),fill(ink,.95)) for i,q in enumerate(L)]; y+=(len(L)-1)*z*1.12+26; cv.drawLine(w/2-40,y,w/2+40,y,stroke('#8A2F22',1.6,.9)); cv.drawPath(xform(star_(5.),1,1,w/2,y),fill('#8A2F22'))
    if o.get('year'): y+=48; cv.drawPath(tpath(o['year'],SER,(q:=fit(o['year'],SER,38,w-80)),w/2,y,'c',.06),fill('#8A2F22')); y+=16
    y+=22
    while y<h-40: cv.drawLine(34,y,34+(w-68)*(1. if r.rand()>.22 else .45+.4*r.rand()),y,stroke(ink,1.8,.34)); y+=11.5
def two(s):
    """a text in two lines of about the same length"""
    W_=s.split(); return min(([' '.join(W_[:i]),' '.join(W_[i:])] for i in range(1,len(W_))),key=lambda q:max(len(q[0]),len(q[1])))
def engrave(cv,k,w,h,ink,o):
    """a drawing with a pen: markab, doon, magaalo, khariidad (needs where), qof"""
    x0,y0,ww,hh=34,46,w-68,h-120; cv.save(); cv.clipRect(skia.Rect.MakeXYWH(x0,y0,ww,hh)); s=lambda a=1.,t=1.:stroke(ink,t,a); r=R_(9); [cv.drawLine(x0,y0+i*5.2,x0+ww,y0+i*5.2,s(.13+.10*(i%2),.7)) for i in range(int(hh*.62/5.2))]; sy=y0+hh*.66; cx=x0+ww/2
    if k in('markab','doon'):
        for i in range(26): y=sy+i*4.6; cv.drawPath(spline([(x0-4+j*18,y+1.6*math.sin(j*1.3+i*1.9)) for j in range(16)],False,1.),s(.55-.012*i,.9))
        if k=='markab':
            b=poly([(cx-98,sy-22),(cx+104,sy-28),(cx+92,sy+3),(cx-90,sy+3)],True); cv.drawPath(b,fill(ink,.88)); [cv.drawRect(skia.Rect.MakeXYWH(cx-70+i*4,sy-34-i*7,140-i*14,7),fill('#EFE4CC')) or cv.drawRect(skia.Rect.MakeXYWH(cx-70+i*4,sy-34-i*7,140-i*14,7),s(.9,.8)) for i in range(2)]; [cv.drawCircle(cx-80+i*9,sy-13,1.5,fill('#EFE4CC')) for i in range(19)]; [(cv.drawRect(skia.Rect.MakeXYWH(cx-48+i*30,sy-78,12,37),fill(ink,.85)),cv.drawPath(spline([(cx-42+i*30,sy-80),(cx-58+i*30,sy-98),(cx-90+i*30,sy-104),(cx-128+i*30,sy-120)],False,1.),stroke(ink,7,.16))) for i in range(4)]; [cv.drawLine(cx+q,sy-28,cx+q+4,sy-112,s(.8,1.2)) for q in (-84,84)]
        else: cv.drawPath(spline([(cx-84,sy-16),(cx-20,sy+4),(cx+50,sy+2),(cx+100,sy-30),(cx+40,sy-14),(cx-40,sy-12)],True,.6),fill(ink,.88)); cv.drawPath(poly([(cx-80,sy-40),(cx+44,sy-170),(cx+66,sy-34)],True),fill('#EFE4CC')); cv.drawPath(poly([(cx-80,sy-40),(cx+44,sy-170),(cx+66,sy-34)],True),s(.9,1.4)); [cv.drawLine(cx-80+i*14,sy-40-i*14.6,cx-60+i*14,sy-38,s(.4,.8)) for i in range(9)]; cv.drawLine(cx+2,sy-10,cx+12,sy-140,s(.9,2.2))
    elif k=='khariidad':
        n,lo,la=spot(o.get('where') or 'Soomaaliya'); q=ww/34.; f=lambda a,b:(cx+(a-lo)*q,y0+hh/2-(b-la)*q); cv.drawRect(skia.Rect.MakeXYWH(x0,y0,ww,hh),fill('#E4D6B6'))
        for pl in _more.land()['land']:
            for ring in (pl[:1] if isinstance(pl[0][0],(list,tuple)) else [pl]):
                P2=[f(a,b) for a,b in ring]
                if any(x0-80<x<x0+ww+80 and y0-80<y<y0+hh+80 for x,y in P2): cv.drawPath(poly(P2,True),fill('#CDB98C')); cv.drawPath(poly(P2,True),s(.8,1.1))
        cv.drawCircle(cx,y0+hh/2,5.2,fill('#8A2F22')); cv.drawCircle(cx,y0+hh/2,11,stroke('#8A2F22',1.6)); cv.drawPath(tpath(n,SER,fit(n,SER,24,ww/2-22),cx+17,y0+hh/2+8,'l'),fill(ink))
    elif k=='qof': cv.drawPath(spline([(cx-92,sy+80),(cx-78,sy-20),(cx-30,sy-52),(cx+30,sy-52),(cx+78,sy-20),(cx+92,sy+80)],True,.5),fill(ink,.86)); cv.drawPath(oval_(cx,sy-104,36,46),fill('#C9A77C')); cv.drawPath(oval_(cx,sy-104,36,46),s(.9,1.4)); cv.drawPath(spline([(cx-38,sy-108),(cx-34,sy-150),(cx,sy-162),(cx+34,sy-150),(cx+38,sy-108),(cx,sy-134)],True,.7),fill(ink,.92))
    else:
        for i in range(9): bw=20+16*r.rand(); bh=36+70*r.rand(); bx=x0+4+i*(ww/9); cv.drawRect(skia.Rect.MakeXYWH(bx,sy-bh,bw,bh+70),fill('#E9DDC2')); cv.drawRect(skia.Rect.MakeXYWH(bx,sy-bh,bw,bh+70),s(.9,1.1)); [cv.drawRect(skia.Rect.MakeXYWH(bx+4+(j%2)*10,sy-bh+10+(j//2)*16,4.5,8),fill(ink,.8)) for j in range(6)]
        cv.drawRect(skia.Rect.MakeXYWH(cx+20,sy-150,17,220),fill('#E9DDC2')); cv.drawRect(skia.Rect.MakeXYWH(cx+20,sy-150,17,220),s(.9,1.1)); cv.drawPath(poly([(cx+18,sy-150),(cx+28.5,sy-178),(cx+39,sy-150)],True),fill(ink,.85))
    cv.restore(); cv.drawRect(skia.Rect.MakeXYWH(x0,y0,ww,hh),s(.8,1.2)); c_=o.get('cap') or ''; c_ and cv.drawPath(tpath(c_,SER,fit(c_,SER,17,ww),cx,y0+hh+27,'c'),fill(ink,.8))
ARTS=('markab','doon','magaalo','khariidad','qof')
@pic('the story begins, its name; a true story, a chapter, something written in history','an old book lies open on a desk by the lamp; a leaf turns: right the name and the year of the story, left a drawing',least=3.0,group='qoraal',snd=(('title','foley-paper-slide',-.55,-5.),),title=('Habeenkii Berbera',34),year=('',14),art=('markab',9),where=('',20))
def kitaab(D,p):
    begin(D,(p.t0,0.),rate=1.,wide=(.80,(0,0,0),(0,0,0))); S,D_=study(); t1=max(.55,p.T('title',.25)-p.t0-.55); o=dict(p.o,cap=''); BK=D_.nest((-.06,.012,.10)); b=Sbook(S,(0,0,0),0,.60,.84,1.,(t1,),'#6A2A24','#D8C7A2',img=lambda cv,w,h,sd:page(cv,w,h,sd,o),tilt=0.); ride(b,BK,(0,.05,.0),(24,-5,0)); BK.put(prism([(-.52,.40),(.52,.40),(.52,-.34),(-.52,-.34)],0,.02),wood('#5A3622','#2A160C',.6),(0,0,0)); BK.put(box(1.0,.30,.05,.01),wood('#5A3622','#2A160C',.6),(0,.0,-.34),(-24,0,0)); D_.lamp((.05,.95,.95),'#FFD9A8',.42,1.9)
    D_.put(lathe([(1e-4,0),(.055,0),(.060,.01),(.055,.075),(.030,.085),(.030,.10),(.036,.105)],28),glass('#2A3A4A',.5),(.86,0,.30)); D_.put(tube([(.86,.09,.30),(.90,.30,.24),(.98,.46,.18)],np.array([.004,.006,.012]),8),Skin('#EFE7D6',rough=.8)); L=p.end-p.t0+1.2; S.path=Trip(Eye((-.62,2.30,2.15),(-.34,.93,.10),36,-3,2.1,.010),(max(-.2,t1-.6),max(1.8,min(3.4,L-t1)),Eye((.30,2.12,1.72),(.25,.92,.10),36,1,1.7,.010),dict(ease=GO))) if D.tall else Trip(Eye((-.50,2.60,2.60),(-.06,.93,.08),36,-2,2.5,.008),(-.2,L,Eye((.08,2.35,1.98),(-.02,.92,.08),36,0,2.,.008),dict(ease=GO))); return S
def frontpage(o,w=62.,h=84.,q=15.):
    """the first page of an old newspaper, centimetres"""
    ink='#1C1712'; r=R_(7)
    def d(cv):
        nm=o['name'].upper(); cv.drawPath(tpath(nm,SER,(z:=fit(nm,SER,9.5,w-9,.02)),w/2,11.2,'c',.02),fill(ink)); cv.drawLine(3,13.6,w-3,13.6,stroke(ink,.35)); cv.drawLine(3,14.4,w-3,14.4,stroke(ink,.12)); dt=o['date']; dt and cv.drawPath(tpath(dt,SER,fit(dt,SER,2.7,w-20,.05),w/2,17.6,'c',.05),fill(ink)); cv.drawLine(3,19.1,w-3,19.1,stroke(ink,.2)); hd=o['head'].upper(); L=[hd] if len(hd)<13 or ' ' not in hd else two(hd); zz=min(fit(x,SER,13. if len(L)==1 else 9.6,w-7) for x in L); y=20.6
        for x in L: y+=zz*.98; cv.drawPath(tpath(x,SER,zz,w/2,y-zz*.10,'c'),fill(ink))
        y+=1.6; cv.drawLine(3,y,w-3,y,stroke(ink,.2)); y+=2.2; cols=4; cw=(w-6-(cols-1)*1.6)/cols; ph=min(27.,h-y-12); cv.save(); cv.translate(3+cw+1.6,y); k=(2*cw+1.6)/300.; cv.scale(k,k); cv.drawRect(skia.Rect.MakeXYWH(0,0,300,ph/k),fill('#CFC2A4')); cv.translate(0,-(420-ph/k)*.55); cv.clipRect(skia.Rect.MakeXYWH(0,(420-ph/k)*.55,300,ph/k)); engrave(cv,o.get('art','markab'),300,420,ink,o); cv.restore(); cv.drawRect(skia.Rect.MakeXYWH(3+cw+1.6,y,2*cw+1.6,ph),stroke(ink,.25))
        for c in range(cols):
            x=3+c*(cw+1.6); yy=y+(ph+2.2 if c in(1,2) else 0)
            while yy<h-3: cv.drawLine(x,yy,x+cw*(1. if r.rand()>.16 else .3+.5*r.rand()),yy,stroke(ink,.62,.42)); yy+=1.28
            c and cv.drawLine(x-.8,y,x-.8,h-3,stroke(ink,.08,.6))
    return np.ascontiguousarray(printed(w,h,d,q,'#D2C4A2')[...,:3])
@pic('news, the whole world heard it, the papers wrote, a scandal, a headline','an old newspaper lands on the desk under the lamp: its name, the date, a headline in heavy letters',least=2.8,group='qoraal',snd=(('head','foley-paper-slide',-.75,-3.),),head=('Markabkii wuu degay',34),name=('WARGEYSKA',16),date=('',24),art=('markab',9),where=('',20))
def wargeys(D,p):
    begin(D,(p.t0,0.),rate=1.,wide=(.80,(0,0,0),(0,0,0))); S,D_=study(); t1=max(.75,p.T('head',.25)-p.t0); w,h=.62*1.36,.84*1.36; im=frontpage(p.o); sk=Skin(img=im,rough=.85,two=True); nx,nz=26,34
    def sheet_(k,t): u,v=np.meshgrid(np.linspace(-.5,.5,nx),np.linspace(-.5,.5,nz)); a=1-k; y=.026+.005*np.sin(u*9+1)*np.sin(v*5)+a*(.16*np.sin((v+.5)*3.0+a*2)+.10*u*u*4)+.010*np.exp(-((u-.0)/.05)**2); return grid(np.stack([u*w,y,v*h],-1),np.stack([u+.5,v+.5],-1),True)
    K=lambda t:P(t,t1-.75,.95,EASY); it=D_.put(sheet_(1.,0),sk,move=lambda t:((.02+1.15*(1-K(t)),.42*math.sin(math.pi*K(t))*(1-K(t))+.0,.12+.35*(1-K(t))),(0,-7+46*(1-K(t)),0),1.)); S.ticks.append(lambda t:setattr(it,'mesh',sheet_(K(t),t)) if K(t)<1 or t<t1+.4 else None); D_.put(box(w*.98,.005,h*.98,.002),Skin('#BFB08E',rough=.9),(-.05,-.0,.16),(0,-15,0))
    D_.put(lathe([(1e-4,0),(.036,0),(.050,.05),(.054,.095),(.050,.095),(.034,.012),(1e-4,.010)],32),paint('#F1EADB',.25,.6),(.74,0,-.20)); D_.put(lathe([(1e-4,.075),(.047,.075)],24),Skin('#3A1E10',rough=.1,coat=1.),(.74,0,-.20)); D_.put(lathe([(1e-4,0),(.075,.004),(.090,.014)],32),paint('#F1EADB',.25,.6),(.74,0,-.20)); D_.lamp((.05,1.0,.80),'#FFD9A8',.50,2.0); L=p.end-p.t0+1.2; f=36 if D.tall else 33; S.path=Trip(Eye((.45,2.75,1.95),(.03,.76,.12),f,3,2.4,.008),(-.2,L,Eye((-.10,2.52,1.10),(.02,.76,.08),f,-2,2.0,.008),dict(ease=GO))); return S
def times(s):
    """'2:20' or '14.30' -> hours"""
    m=re.search(r'(\d{1,2})\D+(\d{2})',str(s)) or re.search(r'(\d{1,2})',str(s)); return (int(m.group(1))+(int(m.group(2))/60. if m.lastindex and m.lastindex>1 else 0.)) if m else 12.
@pic('an exact time, an hour of the night, waiting, how long it took','the lit clock of a stone tower at night, birds fly up; the hands run and stop at the time of the story',least=2.8,group='tiro',snd=lambda S,p,e,F:S('time-clock',p.t0+.7,db=-9.,cut=max(.8,min(2.8,e.get('time',p.t0+2.2)-p.t0-.5))),time=('2:20',7),word=('',22))
def saacad(D,p):
    begin(D,(p.t0,0.),rate=1.,wide=(.86,(0,0,0),(0,.0,0))); t1=max(1.5,p.T('time',.5)-p.t0); h1=times(p.o['time']); S=night(ground='#0A0D14',fog=.006,k=.75); st=concrete('#8A8C94',size=1.4); y0=6.0; r=1.02; S.add(box(3.3,9.6,2.6,.04),st,(0,-1.4,-1.35)); S.add(merge(*[(box(.30,.36,.10,.02),(sx*1.55,y,-.02)) for sx in (-1,1) for y in np.arange(-.6,7.9,.72)],(box(3.7,.22,2.9,.04),(0,8.2,-1.30)),(box(3.6,.12,2.8,.03),(0,4.35,-1.30)),(box(3.5,.10,2.7,.02),(0,7.62,-1.30))),concrete('#A2A3A8',size=1.)); S.add(merge(*[(box(.36,.42,.36,.03),(x,8.42,-.05)) for x in np.linspace(-1.5,1.5,5)]),st); S.add(lathe([(1.75,0),(.9,1.5),(.02,3.4),(1e-4,3.42)],4).moved(rot=(0,45,0)),paint('#2A3442',.6,.15),(0,8.42,-1.5))
    S.add(lathe([(r*1.16,0),(r*1.42,.02),(r*1.40,.10),(r*1.20,.14),(r*1.16,.10)],90).moved(rot=(90,0,0)),concrete('#B4B4B8',size=.8),(0,y0,.0)); f=lambda t:h1-mix(2.35,0.,bez(.35,.02,.25,1.)(clamp(t/t1))); ck=Sclock(S,(0,y0,.03),0,r,time=lambda t:f(t),face='#FFE9BE',roman=True,rim=gold('#C99A48')); g=max(ck.L,key=lambda i:0 if i.skin.A is None else 1); g.skin=g.skin.but(); g.skin.k['em']=.62; ck.L[-1].on=True; S.lamp((0,y0,1.5),'#FFC27A',2.0,4.2); S.lamp((0,y0-2.2,1.4),'#FFB765',.9,2.6)
    if p.o['word']: brass(S,p.o['word'],(0,3.72,.05),2.35,.56); S.lamp((0,4.1,1.1),'#FFCF98',.9,1.9)
    S.add(merge(*[(card(.32,.86),(sx*.62,2.35,.012)) for sx in (-1,1)]),glow('#FFC67E',1.5),shadow=False); Sbirds(S,9,lambda t:(-3.4+(t-t1*.4)*1.35,5.2+(t-t1*.4)*.42,1.6),size=.26,seed=3,spread=(1.4,.9,.8)); r_=R_(3)
    for i in range(-9,10):
        if abs(i)<2: continue
        w=1.4+.9*r_.rand(); hh=1.6+2.*r_.rand(); x=i*1.7; z=-3.-3*r_.rand(); S.add(box(w,hh+2,1.4,.02),flat('#141B2A',.95),(x,-2+0,z)); S.add(lathe([(w*.78,0),(1e-4,w*.62)],4).moved(rot=(0,45,0)),flat('#0E141F',.95),(x,hh,z)); S.add(merge(*[(card(.13,.20),(x+(j%2-.5)*w*.45,hh-.45-(j//2)*.55,z+.71)) for j in range(4) if r_.rand()>.35] or [(card(.01,.01),(x,0,z))]),glow('#FFC67E',1.6),shadow=False)
    S.sun((.45,-.5,-.75),'#8FB2E6',.75,.03,9.,(0,5,0)); L=p.end-p.t0+1.2; q=1. if D.tall else .92; S.path=Trip(Eye((-3.0,3.0,14.2*q),(-.05,6.5,0),38,2,14.,.0),(-.2,L,Eye((.9,4.2,10.4*q),(.0,6.15 if not p.o['word'] else 5.75 if D.tall else 5.42,0),38,-1,10.,.0),dict(ease=GO))); return S
@pic('the person of the story: who he or she was, a name, somebody alone','somebody stands under a street lamp in the night, wet stones shine, a plate of brass says the name',least=2.8,group='qof',snd=(('name','stone-touch',.10,-7.),),name=('Cabdi',20),role=('',28),who=('gent',8),**PEO)
def qof(D,p):
    begin(D,(p.t0,0.),rate=1.,wide=(.80,(.10,-.05,0),(.35,-.10,0)),people=p.o['people']); S=night(ground='#0A0D14',fog=.030,k=.7); S.mirror=0.; S.add(floor(60,40),cobble('#6A6F7C',size=2.0,wet=1.),(0,0,-6)); r=R_(4); t1=max(.8,p.T('name',.35)-p.t0)
    for i,x in enumerate(np.arange(-11.,11.1,2.75)): fl=2+r.randint(2); Shouse(S,at=(float(x),0,-5.6-1.2*r.rand()),rot=0,w=2.7,h=3.0*fl+.5,d=3.,floors=fl,cols=2,wallskin=plaster(('#8A7E72','#7A6A5E','#6E7480','#8E7A62')[i%4]),roof=paint('#2A303C',.7,.1),k=1.7,seed=i+2)
    Smast(S,(-.86,0,-.55),3.15,.62,k=6.,beam=.020,side=1,reach=5.5,light='#FFC27A'); Smast(S,(4.2,0,-3.2),3.6,.55,k=5.,beam=.008,side=-1,reach=5.,light='#FFC27A'); Smast(S,(-4.6,0,-3.4),3.6,.55,k=5.,beam=.008,side=1,reach=5.,light='#FFC27A'); k=p.o['who']; k=k if k in _folk.WHO else 'gent'; Sfolk(S,k,move=lambda t:((-.10,0,-.10),(0,-24+14*P(t,.6,3.,SOFT),.45*math.sin(t*.9)),1.76),bag='#5A4432' if SET[0]=='yurub' and k in('gent','hosono','worker') else None); S.lamp((-.6,1.7,1.5),'#FFC98A',2.2,2.8); S.lamp((.9,1.4,1.7),'#9FC2E8',.8,2.2); [S.lamp((x,2.4,-3.6),'#FFB765',1.4,4.) for x in (-2.2,2.2)]
    w=1.18; x=.10 if D.tall else 1.55; n=Nest(S,move=lambda t:((x,-.75*(1-P(t,t1-.65,1.0,EASY)),1.10 if D.tall else .35),(0,0 if D.tall else -12,0),1.)); sg=concrete('#6A6E78',size=.8); hb=.40; n.put(box(w+.16,hb+.10,.24,.02),sg,(0,0,0)); n.put(box(w+.26,.08,.34,.02),sg,(0,0,0)); brass(S,p.o['name'],(0,.08+hb/2,.135),w,hb*.80,n=n,sub=p.o['role']); n.lamp((0,.75,.75),'#FFCF98',.95,1.4)
    fg=r.rand(80,4); S.dust(lambda t:np.c_[(fg[:,0]*8-4+t*.10)%8-4,(fg[:,1]*4-t*.05)%4,fg[:,2]*4-1.,.4+.6*fg[:,3]],'#BFD3EC',.010,.35); S.sun((.4,-.65,-.75),'#7FA2D8',.45,.03,7.,(0,2,0)); L=p.end-p.t0+1.2; S.path=Trip(Eye((-1.1,1.15,7.9),(-.12,1.12,0),36,0,7.9,.008),(-.2,L,Eye((.42,1.00,6.2),(-.05,.98,0),36,0,6.2,.010),dict(ease=GO))); return S
def walkmesh(m,ph,stride=26.,hip=1.02,lift=.10):
    """a standing animal walks: its legs swing from the hip, the feet leave the ground"""
    P_=m.P.astype(np.float64); y=P_[:,1]; w=np.clip((hip+.10-y)/.42,0,1); w=w*w*(3-2*w); fr=P_[:,0]>.05; sd=P_[:,2]>0; o=P_.copy(); N_=m.N.astype(np.float64).copy()
    for f_ in (0,1):
        for s_ in (0,1):
            q=(fr==bool(f_))&(sd==bool(s_))&(w>0)&(np.abs(P_[:,0])<.95); u=(ph+(.0 if s_ else .5)+(.10 if f_ else 0.))%1.; a=math.radians(stride)*math.sin(2*math.pi*u); up=lift*max(0.,math.cos(2*math.pi*u)); x0=.42 if f_ else -.52; dx,dy=P_[q,0]-x0,P_[q,1]-hip; A_=a*w[q]; c,s=np.cos(A_),np.sin(A_); o[q,0]=x0+dx*c-dy*s; o[q,1]=hip+dx*s*.25+dy*c+up*w[q]*np.clip((hip-y[q])/hip,0,1)
    r=Mesh(o,N_,m.T,m.I); 
    if getattr(m,'O',None) is not None: r.O=m.O
    return r
@pic('a long way on foot, a caravan, nomads, trade long ago, flight, the desert','camels with loads go one behind another over the sand at dusk, men with lamps beside them, dunes and the last light behind',least=3.0,group='safar',snd=lambda S,p,e,F:S.air(p.t0+.2,min(p.end,p.t0+3.),db=-13.),name=('',16))
def geel(D,p):
    from studio import herd as _h; begin(D,(p.t0,0.),rate=1.,wide=(.66,(0,-.1,0),(0,-.75,0))); sk=sky('#0F1D3A','#4A5A86','#F2A463',ground='#2A2220',stars=.45,clouds=.22,cloud='#C98A8A',seed=7,k=.75); S=World(F,sky=sk,env=sk.env(1.2),fill=1.0,shine=1.,fog=.012,fogc='#6A5A62',low=9.); Sstars(S,300,.022,.6,low=9.); sa=Skin('#B08C68',img=np.clip((.84+.34*(tex.fb(512,sc=10,oc=5,seed=7,ax=1.,ay=3.)-.4))[...,None]*255,0,255).astype(np.uint8).repeat(3,-1),bump=tex.fb(512,sc=18,oc=4,seed=8,ax=.6,ay=4.),bk=3.2/512*1.6,size=3.2,rough=.95); dune=lambda x,z:.95*np.sin(x*.16+z*.10)+.42*np.sin(x*.37-z*.22+1.)+.16*np.sin(x*.9+z*.5); ln=lambda x:dune(x,0.)*np.exp(-0*x)
    X=np.linspace(-34,34,260); Z_=np.linspace(-46,14,190); XX_,ZZ_=np.meshgrid(X,Z_); Y=dune(XX_,ZZ_)+np.clip((-ZZ_-14)/30,0,1)*3.2*(1+.6*np.sin(XX_*.09+2)); S.add(grid(np.stack([XX_,Y,ZZ_],-1),np.stack([XX_,ZZ_],-1),True),sa); L=p.end-p.t0+1.2; v=.95; an=math.radians(52 if D.tall else 20); ca,sa_=math.cos(an),math.sin(an); at3=lambda s_,o=0.:(lambda x,z:(x,float(dune(x,z)),z))(-.2+s_*ca-o*sa_,s_*sa_+o*ca); hd=-math.degrees(an); cm=_h.camel(0.,True); cs=Skin('#B98A58',rough=.85,sheen=.3); ld=[_h.load(1),_h.load(2,1.,False)]; mt,sk1,sk2=cl_('#7A3340'),cl_('#C9A56B'),cl_('#8A5A34'); n=5; xs=[2.4-i*3.05 for i in range(n)]
    for i,x0 in enumerate(xs):
        at=lambda t,x0=x0:x0+v*(t-L*.5); sl=lambda s_:math.degrees(math.atan(at3(s_+.5)[1]-at3(s_-.5)[1])); M=Nest(S,move=lambda t,at=at:((lambda q:(q[0],q[1]+.03*math.sin(t*3.4+at(0)),q[2]))(at3(at(t))),(0,hd,sl(at(t))*.7),1.)); it=M.put(cm,cs); S.ticks.append(lambda t,it=it,i=i:setattr(it,'mesh',walkmesh(cm,t*.62+i*.37)))
        if i!=1: q=ld[i%2]; M.put(q['mat'],mt); M.put(q['sacks'],sk1 if i%2==0 else sk2); M.put(merge(*[tube(a,.012,6) for a in q['ropes']]),flat('#3A2A1C'))
        i<n-1 and S.ticks.append((lambda it,at,at2:lambda t:setattr(it,'mesh',tube(sag(tuple(np.array(at3(at(t)-1.0))+[0,1.45,0]),tuple(np.array(at3(at2(t)+1.75))+[0,1.95,0]),10,.22),.010,5)))(S.add(tube([(0,0,0),(0,.1,0)],.01,5),flat('#4A3620')),at,lambda t,x1=xs[i+1]:x1+v*(t-L*.5)))
        if i in(0,2,4):
            o=.95; hx=(1.9 if i==0 else -.4); SET[0]='soomaali'; Sfolk(S,('gent2','worker','worker')[i//2],move=lambda t,at=at,hx=hx,o=o:(at3(at(t)+hx,o),(0,90+hd,0),1.80),walk=lambda t,i=i:t*1.55+i*.3); Slantern_(S,lambda t,at=at,hx=hx,o=o:tuple(np.array(at3(at(t)+hx+.38,o+.22))+[0,.62,0]))
    S.sun((.40,-.26,-.55),'#FFB889',1.25,.03,9.,(0,1,0)); S.lamp((0,3.4,6.5),'#FFCBA0',1.1,10.); S.look=dict(vig=.26,bloom=.11,exp=1.10,con=1.06); S.sway=(.003,.3); S.near=.2; y=at3(0.)[1]
    if p.o['name']: x=1.35 if D.tall else 3.4; z=3.9; b=float(dune(x,z)); S.add(merge((box(.09,1.35,.09,.01),(x-.55,b-.1,z)),(box(.09,1.35,.09,.01),(x+.55,b-.1,z))),wood('#5A4030','#2E1E14',.6)); m=Nest(S,(x,b+.98,z+.07)); brass(S,p.o['name'].upper(),(0,0,0),1.45,.38,n=m); S.lamp((x,b+1.5,z+1.),'#FFCF98',.9,1.8)
    S.path=Trip(Eye((-1.9,y+1.9,14.6),(-.9,y+1.75,-1.),38,0,14.,.0),(-.2,L,Eye((1.2,y+1.6,13.2),(-.1,y+1.65,-.5),38,0,13.,.0),dict(ease=GO))); return S
def cl_(c): return Skin(c,rough=.9,sheen=.3)
def Slantern_(S,at):
    """a lantern that is carried: at(t) = its place"""
    a,b,c=lantern(); sk=gold('#B98A3E'); n=Nest(S,move=lambda t:(at(t),(0,0,5*math.sin(t*4.)),1.)); n.put(a,sk); n.put(c,sk); n.put(b,glass('#FFE2B0',.18)); n.put(ballm(.026,12).moved((0,.13,0),(0,0,0),(1,1.7,1)),glow('#FFB45A',7.),shadow=False); n.lamp((0,.18,.25),'#FFB45A',1.6,2.6); return n
@pic('an agreement, a law, a treaty, they signed, a decision, independence on paper','a document with a red seal on the green desk; people stand behind it; on the word a name is signed in ink',least=3.2,group='dowlad',snd=(('name','writing-pen-write',.0,-4.),('name','stone-touch',.95,-6.)),title=('HESHIIS',16),name=('Cabdi',16),date=('',22),flags=(['soomaaliya'],(30,0,2)),**PEO)
def heshiis(D,p):
    begin(D,(p.t0,0.),rate=1.,wide=(.88,(0,-.05,0),(0,.02,0)),people=p.o['people']); S,D_=study(); t1=max(1.1,p.T('name',.55)-p.t0); d1=.85; w,h=.60,.80; q=9.; ink='#241B12'; r=R_(3)
    def base(cv):
        cv.drawRect(skia.Rect.MakeXYWH(2,2,w*100-4,h*100-4),stroke('#8A6A2E',.5,.9)); cv.drawRect(skia.Rect.MakeXYWH(3,3,w*100-6,h*100-6),stroke('#8A6A2E',.18,.9)); cv.drawPath(tpath(p.o['title'].upper(),SER,(z:=fit(p.o['title'].upper(),SER,8.4,w*100-14,.04)),w*50,15.5,'c',.04),fill(ink)); cv.drawLine(w*50-9,18.6,w*50+9,18.6,stroke('#8A2F22',.4)); y=23.5; p.o['date'] and cv.drawPath(tpath(p.o['date'],SER,fit(p.o['date'],SER,3.6,40),w*50,24.2,'c',.03),fill(ink,.85))
        y=30.
        while y<56: cv.drawLine(7,y,7+(w*100-14)*(1. if r.rand()>.2 else .4+.5*r.rand()),y,stroke(ink,.55,.42)); y+=2.35
        cv.drawLine(7,70,37,70,stroke(ink,.18,.7))
    b0=printed(w*100,h*100,base,q,'#F1E6CC')[...,:3].copy(); pa=tpath(p.o['name'],'caveat-700' if font_has('caveat-700') else SER,(z:=fit(p.o['name'],'caveat-700' if font_has('caveat-700') else SER,12.,29)),8.5,68.6,'l'); sk=Skin(img=np.ascontiguousarray(b0),rough=.85,two=True); it=D_.put(box(w,.004,h,.001),Skin('#E9DDC0',rough=.9),(.02,.002,.18),(0,-3,0)); pg=D_.put(grid(np.array([[(-w/2,0,-h/2),(w/2,0,-h/2)],[(-w/2,0,h/2),(w/2,0,h/2)]],float),np.array([[(0,0),(1,0)],[(0,1),(1,1)]],float),True),sk,(.02,.0085,.18),(0,-3,0),shadow=False); st={'v':-1}
    def up(t):
        k=clamp((t-t1)/d1); v=int(k*24)
        if v==st['v']: return
        st['v']=v; a=np.dstack([b0,np.full(b0.shape[:2],255,np.uint8)]).copy(); sf,cv=on(np.ascontiguousarray(a)) if False else (None,None); buf=np.ascontiguousarray(a); sf,cv=on(buf); cv.scale(q,q); cv.save(); cv.clipRect(skia.Rect.MakeXYWH(0,55,8.5+31*k,30)); cv.drawPath(pa,fill('#1E3A6A')); cv.restore(); sf.flushAndSubmit(); sk.A=pyr(np.ascontiguousarray(buf[...,:3].copy()))
    S.ticks.append(up); up(0.); wax=Skin('#A3201E',rough=.28,coat=.6); s0=t1+d1+.1; sm=D_.nest(move=lambda t:((.20,.010,.42),(0,20,0),max(1e-3,P(t,s0,.35,B))) if t>s0 else None); sm.put(lathe([(1e-4,.012),(.040,.012),(.046,.018),(.058,.014),(.064,.004),(.060,0),(1e-4,0)],36),wax); sm.put(merge(*[(box(.022,.002,.17,.001),(sx*.020,.0,.09),(0,sx*12,0)) for sx in (-1,1)]),velvet('#A3201E')); hold=lambda t:(lambda k:(-.21+.31*k,.0085,.18+.283+.012*math.sin(k*40)))(clamp((t-t1)/d1)); away=lambda t:P(t,t1+d1+.02,.8,EASY); pn=D_.nest(move=lambda t:(tuple(np.array(hold(t))+np.array([.46,.12,-.10])*away(t)+np.array([.10,.10,.05])*(1-P(t,t1-.6,.6,EASY))),(0,0,-34),1.)); pn.put(tube([(0,0,0),(0,.05,0),(0,.30,0)],np.array([.001,.006,.007]),10),paint('#14161B',.2,.8)); pn.put(rodm(.0085,.05,12),gold('#C99A48'),(0,.09,0))
    fl=p.o['flags']; fl=[x for x in fl if x]
    for i,x in enumerate(fl): sx=(1,-1)[i] if len(fl)>1 else 1; X_=sx*1.02; y=1.98; S.add(rodm(.018,2.55,12),gold('#C99A48'),(X_,0,-1.75)); S.add(ballm(.045,14),gold('#C99A48'),(X_,2.58,-1.75)); fp_=Skin(img=flag_art(x),rough=.85,two=True); u,v=np.meshgrid(np.linspace(0,1,24),np.linspace(0,1,16)); S.add(grid(np.stack([X_-sx*u*.62*(1-.18*v),2.48-v*.95-.42*u**1.4,-1.75+.10*np.sin(u*9+v*2)+.05],-1),np.stack([u,v],-1)),fp_)
    L_=[('gent2',-.62,-1.05,16,{}),('gent',.02,-1.18,0,{}),('officer',.62,-1.05,-16,{})]+([('dame',-1.35,-1.35,24,dict(arm='hold')),('gent',1.38,-1.35,-24,{})] if not D.tall else [])
    for k,x,z,r0,qq in L_: Sfolk(S,k,move=lambda t,x=x,z=z,r0=r0:((x,0,z),(0,r0+2*math.sin(t*.6+x*4),.5*math.sin(t*.9+x*3)),tall(k)),**qq)
    D_.lamp((.05,.90,.62),'#FFD9A8',.55,1.8); S.lamp((.2,2.1,-.4),'#FFD2A0',1.4,2.0); L=p.end-p.t0+1.2; fv=38 if D.tall else 44; S.path=Trip(Eye((-.45,2.30,3.05),(-.02,1.17 if D.tall else 1.10,-.2),fv,0,3.1,.006),(-.2,L,Eye((.12,2.06,2.30),(.0,1.02 if D.tall else 1.02,-.05),fv,0,2.4,.008),dict(ease=GO))); return S
def font_has(n):
    try: tw('a',n,10.); return True
    except Exception: return False
@pic('how many people, the dead, the survivors, a large number, remembrance','small lamps float on a dark still sea, more and more of them; the number stands in brass letters on a stone',least=2.8,group='tiro',snd=(('number','stone-touch',.35,-5.),),number=('1500',9),word=('',22))
def tirada(D,p):
    begin(D,(p.t0,0.),rate=1.,wide=(.70,(0,0,0),(0,-.25,0))); t1=max(.8,p.T('number',.35)-p.t0); S=sea(7,.010,'#081624',.22,7.); r=R_(5); n=190; a=r.rand(n,5); pz=4.6-a[:,1]**1.15*24; px=(a[:,0]*2-1)*((1.6 if D.tall else 4.2)+(5.-pz)*(.24 if D.tall else .55)); ok=~((np.abs(px)<1.9)&(pz>-2.6)&(pz<1.6)); px,pz,a=px[ok],pz[ok],a[ok]; n=len(px); on_=.2+a[:,2]*2.6; m=merge(lathe([(1e-4,.0),(.095,.0),(.10,.02),(.082,.15),(.070,.15)],12)); ds=lathe([(1e-4,0),(.15,.0),(.16,.012),(1e-4,.013)],14)
    G4=[S.add(merge(*[(m,(float(px[i]),.02,float(pz[i]))) for i in range(j,n,4)]),glow('#FFB45E',2.6),shadow=False,move=lambda t,j=j:((0,.014*math.sin(t*1.1+j*1.6),0),(0,0,0),1.)) for j in range(4)]; [S.ticks.append(lit(g,lambda t,j=j:.25+.75*P(t,.2+j*.55,1.0,SOFT))) for j,g in enumerate(G4)]; [S.add(merge(*[(ds,(float(px[i]),.004,float(pz[i]))) for i in range(j,n,4)]),flat('#3A2A1C'),shadow=False,move=lambda t,j=j:((0,.014*math.sin(t*1.1+j*1.6),0),(0,0,0),1.)) for j in range(4)]
    q=np.argsort(np.hypot(px,pz-1.))[:9]; [S.lamp((float(px[i]),.45,float(pz[i])),'#FFB45E',.75,2.2) for i in q]; st=concrete('#5E636E',size=1.2); w=2.5 if D.tall else 4.2; nm=p.o['number']; k=1/70.; W_=(tw(nm,SER,100.)+4.*(len(nm)-1))*k; h=min(.92 if D.tall else 1.15,(w-.25)/W_); S.add(box(w+.35,.75,1.05,.03),st,(0,-.35,-.45)); S.add(box(w+.10,.22,.80,.02),st,(0,.40,-.45)); Sword(S,nm,(0,.62,-.42),h,SER,h*.20,gold('#E9B85E'),'rise' if False else 'stand',t1-.35,step=.09,d=.7,track=.04)
    if p.o['word']: brass(S,p.o['word'],(0,.17,.085),min(w,.55+.14*len(p.o['word'])),.30)
    S.lamp((-.9,2.1,1.6),'#FFCB92',2.2,3.6); S.lamp((1.2,1.2,1.8),'#FFB45E',1.3,2.8); S.sun((-.35,-.55,-.60),'#8FB2E6',.60,.03,10.,(0,1,0)); S.near=.1; L=p.end-p.t0+1.2; S.path=Trip(Eye((-1.5,3.7,9.6),(-.1,.95,-.9),36,0,9.6,.0),(-.2,L,Eye((.5,3.0,7.7),(.0,.95,-.6),36,0,7.8,.0),dict(ease=GO))); return S
@pic('independence, a country is born, victory, pride, a new beginning, a people','a flag goes up a high mast at sunrise; a crowd below lifts its arms',least=3.2,group='dowlad',snd=lambda S,p,e,F:S.air(p.t0+.6,min(p.end,p.t0+3.),db=-12.),flag=('soomaaliya',30),word=('',14),**PEO)
def calan(D,p):
    begin(D,(p.t0,0.),rate=1.,wide=(1.,(0,.0,0),(0,-.30,0)),people=p.o['people']); sk=sky('#24467A','#7FA0C4','#FFCB8E',ground='#3A3430',clouds=.45,cloud='#FFE2C2',sun=((.30,.16,-.94),'#FFE2B0',2.6,2.6),seed=5,k=.95); S=World(F,sky=sk,env=sk.env(1.1),fill=.85,shine=1.,fog=.006,fogc='#D8B898'); S.add(floor(120,90),Skin('#8A6E50',img=np.clip((.80+.45*(tex.fb(512,sc=14,oc=5,seed=4)-.4))[...,None]*255,0,255).astype(np.uint8).repeat(3,-1),size=5.,rough=.95),(0,0,-20)); t1=p.T('flag',.30)-p.t0; T0,D0=max(.3,t1-.5),max(1.8,min(3.6,(p.end-p.t0)*.62)); up=lambda t:mix(2.3,6.55,P(t,T0,D0,SOFT)); fl_=Skin(img=flag_art(p.o['flag']),rough=.85,through=.30,two=True); fx=-.62 if D.tall else -1.1; it=S.add(flag(2.35,1.55,0.),fl_,move=lambda t:((fx+.04,up(t),.0),(0,0,0),1.)); S.ticks.append(lambda t:setattr(it,'mesh',flag(2.35,1.55,t*.9))); S.add(rodm(.050,6.9,16),paint('#EFE9DC',.35,.5),(fx,0,0)); S.add(ballm(.11,18),gold(),(fx,6.97,0)); st=concrete('#A09888',size=1.); S.add(merge((box(1.5,.24,1.5,.02),(fx,0,0)),(box(1.0,.22,1.0,.02),(fx,.24,0))),st)
    if p.o['word']: S.add(box(1.9,.62,.30,.03),st,(fx+.25,0,.95)); brass(S,p.o['word'],(fx+.25,.33,1.11),1.70,.46)
    r=R_(6); ks=('gent','dame','worker','dame2','gent2','girl','gent','miss','boy','dame3'); m=0
    for j,(z,num) in enumerate(((2.3,5),(3.15,6),(4.15,7),(-1.4,7),(-2.4,8)) if D.tall else ((2.3,9),(3.2,10),(4.2,11),(-1.6,11),(-2.8,12))):
        for i in range(num):
            x=(i-(num-1)/2)*(.62 if D.tall else .74)+.18*(r.rand()-.5)+(.3 if j%2 else 0); m+=1
            if abs(x-fx)<.55 and abs(z)<2.45 : continue
            back=z>0; k=ks[(m*3)%10]; ar='up' if r.rand()<.55 else None; Sfolk(S,k,move=lambda t,x=x,z=z,m=m,back=back,ar=ar:((x,.035*abs(math.sin(t*2.6+m))*P(t,T0+D0*.7,.8) if ar else 0.,z),(0,(180 if back else 0)+12*math.sin(m*2.2),(3. if ar else .8)*math.sin(t*(1.8+.1*(m%4))+m*1.7)),tall(k)),arm=ar)
    x=np.linspace(-70,70,130)
    for z,h_,c in ((-52,7.,'#A88E92'),(-36,4.4,'#94787C')): y=h_*(.5+.5*np.sin(x*.10+z)+.16*np.sin(x*.33)); S.add(grid(np.stack([np.stack([x,np.maximum(y,.1),x*0+z],-1),np.stack([x,x*0-.5,x*0+z],-1)])),flat(c,.95))
    Sbirds(S,8,lambda t:(-4+(t-.5)*1.1,6.8+t*.30,-6.),size=.30,seed=4,spread=(1.8,.9,1.2)); S.sun((-.34,-.42,.60),'#FFD9A8',2.0,.03,8.,(0,1.5,1)); S.near=.15; S.look=dict(vig=.20,bloom=.09,exp=.98,con=1.07); S.sway=(.003,.3); L=p.end-p.t0+1.2; S.path=Trip(Eye((.9,1.55,10.4),(-.05,2.75,0),42,0,10.,.0),(-.2,L,Eye((-.5,1.75,11.6),(.1,3.75,0),42,0,11.,.0),dict(ease=GO))); return S
# ================================================================ he is in the picture
def shipside(S,r0=1.02,cy=6.9):
    hull(S,y1=11.6,w=34); r=R_(4); C=[((x+.5*(j%2))*1.02,cy+(j-5)*.98) for j in range(11) for x in range(-13,14)]; C=[(x,y) for x,y in C if .7<y<11.0]; return C,r
def ports(S,C,r,free):
    P_=[(x,y) for x,y in C if not free(x,y)]; S.add(portrings(P_,.21),Skin('#B98F48',rough=.30,metal=1.)); S.add(discs(P_,.20),Skin('#0C1626',rough=.10,coat=.9)); on_=[q for q in P_ if r.rand()<.62]; A_,B2=on_[::2],on_[1::2]; [S.add(panes(q,.182),pane(k=1.5),shadow=False) for q in (A_,)]; i=S.add(panes(B2,.182),pane(k=1.5),shadow=False); S.ticks.append(lit(i,lambda t:.35+.65*P(t,.5,1.4,SLOW)))
@pic('the speaker says something himself: who he is, what he thinks, a question to those who watch','he goes on speaking in the large round window of brass in the side of a ship at night; under it a plate with his name or the subject',him=True,least=2.4,group='isaga',snd=(('name','stone-touch',.0,-7.),),name=('',26),sub=('',30))
def isaga(D,p):
    begin(D,(p.t0,0.),rate=1.,wide=(.82,(0,0,0),(0,0,0))); S=night(); C,r=shipside(S); cy=7.35; R=.88 if D.tall else 1.10; nm=p.o['name']; ports(S,C,r,lambda x,y:math.hypot(x,y-cy)<R*1.24+.42 or (nm and abs(x)<1.6 and abs(y-(cy-R*1.24-.62))<.62)); window_him(S,(0,cy),R,.02); S.lamp((0,cy+.2,2.3),'#FFCFA0',.35,3.2)
    if nm: brass(S,nm,(0,cy-R*1.24-.62,.06),2.0 if D.tall else 2.45,.60,sub=p.o['sub']); S.lamp((0,cy-R*1.24-.2,1.3),'#FFCF98',1.0,2.2)
    for x in ((-1.32,1.32) if D.tall else (-2.6,2.6)): Slantern(S,(x,cy+.4,.34),'#FFB45A',2.0,2.0); S.add(box(.05,.05,.36,.01),iron('#1E2126'),(x,cy+.80,.18))
    S.sun((.4,-.65,-.75),'#7FA2D8',.55,.03,7.,(0,cy,1)); L=p.end-p.t0+1.2; d=7.0 if D.tall else 7.9 if nm else 6.6; y=cy-((.42 if D.tall else .84) if nm else 0.); S.path=Trip(Eye((-.7,y+.1,d+1.3),(0,y,0),36,0,d+1.3,.0),(-.2,L,Eye((.35,y,d),(0,y,0),36,0,d,.0),dict(ease=GO))); return S
@pic('call to action: follow, share, write to us, watch the next part','he speaks in the round window; plates of brass hang under it on chains and come down on their words',him=True,least=2.6,group='isaga',snd=(('lines','stone-touch',.20,-4.),),lines=(['RAAC','LA WADAAG'],(18,1,3)))
def raac(D,p):
    begin(D,(p.t0,0.),rate=1.,wide=(.86,(0,0,0),(0,0,0))); S=night(); C,r=shipside(S); V=p.o['lines']; T=[max(.6,t-p.t0) for t in p.Ts('lines',.25,.8)]; tl=D.tall; cx,cy=(0.,8.0) if tl else (-1.75,7.2); R=.90 if tl else 1.12; hh=.50 if tl else .56; xs=0. if tl else 1.75; ys=[(cy-R*1.24-.62-i*(hh+.20)) if tl else (cy+(len(V)-1)*.40-i*.82) for i in range(len(V))]; ports(S,C,r,lambda x,y:math.hypot(x-cx,y-cy)<R*1.24+.40 or (abs(x-xs)<1.75 and ys[-1]-.55<y<ys[0]+.55)); window_him(S,(cx,cy),R,.02); S.lamp((cx,cy+.2,2.3),'#FFCFA0',.35,3.2)
    for i,(q,t,y) in enumerate(zip(V,T,ys)): n=Nest(S,move=lambda t_,y=y,t=t:((xs,y+2.4*(1-P(t_,t-.75,1.05,B)),.16),(0,0,2.2*math.sin(t_*1.4+i)*math.exp(-max(0,t_-t)*.8)),1.) if t_>t-.75 else None); brass(S,q.upper(),(0,0,.0),2.05 if tl else 2.5,hh,n=n); n.lamp((0,.35,1.1),'#FFCF98',.75,1.9)
    S.sun((.4,-.65,-.75),'#7FA2D8',.55,.03,7.,(0,cy,1)); L=p.end-p.t0+1.2; y=(cy+R+ys[-1]-.3)/2-.10*len(V)-.05 if tl else cy; d=6.9+.62*len(V) if tl else 7.0; S.path=Trip(Eye((-.6,y+.2,d+.9),(0,y,0),36,0,d+.9,.0),(-.2,L,Eye((.3,y,d),(0,y,0),36,0,d,.0),dict(ease=GO))); return S
def test(F,L):
    for p in L:
        o=p.o
        for k in ('flag',): k in o and flag_name(o[k])
        for x in o.get('flags',[]): flag_name(x)
        if p.n=='safar': [spot(x) for x in o['places']]
        if o.get('where'): spot(o['where'])
        if 'people' in o and o['people'] not in SETS: raise Bad('picture %d (%s): people = soomaali, carab or yurub'%(p.i+1,p.n))
        if 'art' in o and o['art'] not in ARTS: raise Bad('picture %d (%s): art = one of %s'%(p.i+1,p.n,', '.join(ARTS)))
        if p.n=='sannad' and not re.sub(r'\D','',o['year']): raise Bad('picture %d (sannad): year needs a number'%(p.i+1))
SK.more='"people": soomaali (also for everybody of today), carab or yurub: people look like where the story happens. "who" (qof, safar): gent, gent2 (old man), worker, dame, dame2, girl, boy, officer. "art" (kitaab, wargeys): '+', '.join(ARTS)+' (khariidad needs "where"). Flags: '+' '.join(FLAGS)+', or stripes "#C8452F,#F4EBD8". markab, dhalo, baraf, gudaha, degid, doonyo are for stories with a ship.'
