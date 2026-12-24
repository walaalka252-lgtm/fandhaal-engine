"""Titanic (full, calm): a night in 1912. The lamps of the ship tell it: round windows write the year; the light of the door takes the passengers in; the ship shines; the lights go out; one lantern stays with the women and children"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from studio.ships import *; from studio.ships import _side; from studio.turns import *; from studio.folk import WHO
def tall(k): u=WHO[k]; return (1.62 if u['body'] in('dress','jilbab') else 1.74)*u.get('size',1.)
F=Film('films/titanic.json',font=('young-serif-400','young-serif-400'),style='line',accent='#FFB866'); w=F.w; frame,N,W,H,SRC=F.frame,F.N,F.W,F.H,F.SRC
EASY=bez(.45,.04,.30,1.); SLOW=bez(.40,.02,.36,1.); GO=bez(.42,.0,.42,1.); ZIN=lambda f,e=GO:(lambda k:1-(f**(1-e(clamp(k)))-1)/(f-1)); ZOUT=lambda f,e=GO:(lambda k:(f**e(clamp(k))-1)/(f-1))      # an even way out of a small window and into it
SER='young-serif-400'; WARM='#FFC27A'; ICE='#9FC2E8'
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
    """he speaks in a round brass window. c = its middle, r0 = its radius"""
    k=r0/.312; put=(lambda m,sk,at,**q:n.put(m,sk,at,**q)) if n is not None else (lambda m,sk,at,**q:S.add(m,sk,at,**q)); a=put(card(.70*k,.70*k),Skin(img=np.zeros((8,8,4),np.uint8),emit=1.,rough=.2,cut=True),(c[0],c[1],z+.004),shadow=False); a.w,a.h=.50*k*W/H,.50*k; _yy,_xx=np.mgrid[-.35:.35:1344j,-.35:.35:1344j]; MK=((np.hypot(_xx,_yy)<.312*1.03)*255).astype(np.uint8); BR_=Skin(br,rough=.27,metal=1.); f_=him_h or 1.
    def show(f):
        h_=int(960*f_); w_=h_*540//960; q=cv2.resize(f,(w_,h_),interpolation=cv2.INTER_AREA); n_=1344; fy=int(n_/2-F.face[1]/H*h_*.92) if him_h else (n_-h_)//2; px=(n_-w_)//2
        if h_>n_ or him_h: y0=max(0,-fy); q=q[y0:y0+n_]; py=max(0,fy); q=q[:n_-py]; o=cv2.copyMakeBorder(q,py,n_-q.shape[0]-py,max(0,px),n_-w_-max(0,px),cv2.BORDER_REFLECT_101) if px>=0 else cv2.copyMakeBorder(q[:,-px:-px+n_],py,n_-q.shape[0]-py,0,0,cv2.BORDER_REFLECT_101)
        else: o=cv2.copyMakeBorder(q,fy,n_-h_-fy,px,n_-w_-px,cv2.BORDER_REFLECT_101)
        b=cv2.GaussianBlur(cv2.resize(o,(n_//8,n_//8),interpolation=cv2.INTER_AREA),(0,0),12); b=cv2.resize(b,(n_,n_),interpolation=cv2.INTER_CUBIC); x=np.clip((np.abs(np.arange(n_)-n_/2)-(w_/2-30))/70.,0,1)[None,:,None].astype(np.float32); yy_=np.arange(n_); y_=np.clip((yy_-(min(n_,fy+h_)-18))/60.,0,1)[:,None,None].astype(np.float32); o=o.astype(np.float32)*(1-x)+b.astype(np.float32)*x*.55; o=o*(1-y_)+b.astype(np.float32)*y_*.18; a.skin.paint(np.ascontiguousarray(np.dstack([o.clip(0,255).astype(np.uint8),MK])))
    a.show=show; R=r0; put(lathe([(R*.985,0),(R*1.06,0),(R*1.24,.018*k),(R*1.22,.055*k),(R*1.05,.070*k),(R*.985,.060*k)],80).moved(rot=(90,0,0)),BR_,(c[0],c[1],z+.002)); put(merge(*[(lathe([(1e-4,0),(.018*k,0),(.016*k,.010*k),(1e-4,.014*k)],14).moved(rot=(90,0,0)),(R*1.145*math.sin(v),R*1.145*math.cos(v),.055*k)) for v in np.linspace(0,2*np.pi,13)[:-1]]),BR_,(c[0],c[1],z)); return a
DIG={'1':('00100','01100','00100','00100','00100','00100','01110'),'9':('01110','10001','10001','01111','00001','00001','01110'),'2':('01110','10001','00001','00110','01000','10000','11111')}
G=.62; DX=lambda c:(c-5)*G; DY=lambda r:10.3-(r-7)*G      # the net of the round windows: 11 columns, 15 rows; he is in the middle one
def wall12():
    sk_=sky('#03060D','#070F1F','#12233E',ground='#05070B',stars=0.,k=.55); S=World(F,sky=sk_,env=sk_.env(1.5),fill=1.25,shine=1.2,fog=.012,fogc='#0B1424',low=5.); Sstars(S,k=1.6);
    # ---- the side of the ship
    hs=plates('#1C2536'); S.add(wall(40,15.9),hs,(0,0,0)); S.add(box(40,.14,.10,.02),paint('#C9A45A',.4,.4),(0,15.3,.04)); S.add(wall(40,2.2),paint('#E8E4DA',.5,.2),(0,15.9,-.02)); S.add(merge(*[(card(.44,.62),(x*.95,16.9,.0)) for x in range(-14,15) if (x*7)%5]),glow('#FFC47C',1.5),shadow=False); S.add(merge(*[(rodm(.022,1.05,8),(x*.9,18.1,-.10)) for x in range(-14,15)],(box(27,.05,.05,.01),(0,19.1,-.10)),(box(27,.025,.025,.005),(0,18.7,-.10))),paint('#E8E4DA',.5,.2))
    cells=[(c,r) for r in range(-1,16) for c in range(-5,16)]; on_=set(); order={}
    for d,(ch,c0,r0) in enumerate((('1',0,0),('9',6,0),('1',0,8),('2',6,8))):
        for r in range(7):
            for c in range(5):
                if DIG[ch][r][c]=='1': on_.add((c0+c,r0+r)); order[(c0+c,r0+r)]=(d,r)
    PN=pane(); P_=[(DX(c),DY(r)) for c,r in cells if (c,r)!=(5,7)]; S.add(portrings(P_),Skin('#B98F48',rough=.30,metal=1.)); S.add(discs([(DX(c),DY(r)) for c,r in cells if (c,r)!=(5,7)]),Skin('#0C1626',rough=.10,coat=.9))
    T1=lambda d,r:1.10+d*.40+r*.05; low_=lambda t:1.
    for d in range(4):
        for r in range(7):
            q=[k for k,v in order.items() if v==(d,r)]
            if q: i=S.add(panes([(DX(c),DY(rr)) for c,rr in q],.132),PN,shadow=False); S.ticks.append(lit(i,lambda t,d=d,r=r:P(t,T1(d,r),.50,SLOW)*low_(t))); 
    [S.lamp((DX(2+6*(d%2)),DY(3+8*(d//2)),1.3),'#FFB45E',1.,4.2).__setitem__('dim',lambda t,d=d:1.5*P(t,T1(d,3),.7,SLOW)*low_(t)) for d in range(4)]
    # ---- he, behind the middle window
    a=window_him(S,(DX(5),DY(7)),.312,br='#E2A65E'); S.him=a; S.lamp((DX(5),DY(7),.9),'#FFCFA0',.7,2.2)
    S.sun((.4,-.65,-.75),'#7FA2D8',.55,.03,9.,(0,10,1)); S.sres=1536; S.near=.12; S.look=dict(vig=.30,bloom=.13,exp=1.12,con=1.06); S.sway=(.004,.30); e1=Eye((.0,10.1,20.6),(0,10.12,0),36,0,20.6,.0); e1b=Eye((.0,10.0,22.2),(0,10.05,0),36,0,22.2,.0); S.go((.50,2.95,e1,dict(ease=ZOUT(22,bez(.40,.02,.55,1.)))),(3.2,2.2,e1b,dict(ease=GO))); return S
def quay():
    sk_=sky('#03060D','#070F1F','#12233E',ground='#05070B',stars=0.,k=.55); S=World(F,sky=sk_,env=sk_.env(1.5),fill=1.25,shine=1.2,fog=.012,fogc='#0B1424',low=5.); Sstars(S,k=1.6); S.mirror=0.
    # ---- the side of the ship
    hs=plates('#1C2536'); S.add(wall(40,15.9),hs,(0,0,0)); S.add(box(40,.14,.10,.02),paint('#C9A45A',.4,.4),(0,15.3,.04)); S.add(wall(40,2.2),paint('#E8E4DA',.5,.2),(0,15.9,-.02)); S.add(merge(*[(card(.44,.62),(x*.95,16.9,.0)) for x in range(-14,15) if (x*7)%5]),glow('#FFC47C',1.5),shadow=False); S.add(merge(*[(rodm(.022,1.05,8),(x*.9,18.1,-.10)) for x in range(-14,15)],(box(27,.05,.05,.01),(0,19.1,-.10)),(box(27,.025,.025,.005),(0,18.7,-.10))),paint('#E8E4DA',.5,.2))
    cells=[(c,r) for r in range(-1,16) for c in range(-5,16) if not(1.2<DX(c)<2.9 and DY(r)<5.9)]; on_=set(); order={}
    for d,(ch,c0,r0) in enumerate((('1',0,0),('9',6,0),('1',0,8),('2',6,8))):
        for r in range(7):
            for c in range(5):
                if DIG[ch][r][c]=='1': on_.add((c0+c,r0+r)); order[(c0+c,r0+r)]=(d,r)
    PN=pane(); P_=[(DX(c),DY(r)) for c,r in cells if (c,r)!=(5,7)]; S.add(portrings(P_),Skin('#B98F48',rough=.30,metal=1.)); S.add(discs([(DX(c),DY(r)) for c,r in cells if (c,r)!=(5,7)]),Skin('#0C1626',rough=.10,coat=.9))
    T1=lambda d,r:-9.; low_=lambda t:.34
    for d in range(4):
        for r in range(7):
            q=[k for k,v in order.items() if v==(d,r)]
            if q: i=S.add(panes([(DX(c),DY(rr)) for c,rr in q],.132),PN,shadow=False); S.ticks.append(lit(i,lambda t,d=d,r=r:P(t,T1(d,r),.16)*low_(t))); 
    [S.lamp((DX(2+6*(d%2)),DY(3+8*(d//2)),1.3),'#FFB45E',1.,4.2).__setitem__('dim',lambda t,d=d:1.5*P(t,T1(d,3),.3)*low_(t)) for d in range(4)]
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
        n=Sfolk(S,k,move=f,walk=lambda t,u0=u0:(u0*50+(t-5.4)*2.0),**q); n.hsc=1
    o=Sfolk(S,'officer',at=(dx+.42,dy+.02,.42),rot=-38,arm=None)
    # ---- Hosono: from behind, then he takes his case and goes
    X0=np.array([-.10,0,4.60]); PT=[X0,np.array([-1.10,0,3.75]),A_+side*.05,A_+(B_-A_)*.37]; CU=np.r_[0,np.cumsum([float(np.linalg.norm(b-a)) for a,b in zip(PT,PT[1:])])]; go=lambda t:CU[-1]*P(t,6.70,4.3,lambda k:0. if k<=0 else 1. if k>=1 else (k*k*2.2 if k<.2 else .088+(k-.2)*1.14)); pos=lambda q:np.array([np.interp(q,CU,[p[j] for p in PT]) for j in range(3)]); st=lambda t:go(t)*1.5; hd=lambda q:float(np.interp(q,[0,.3,CU[1],CU[2]-.2,CU[2]+.2,9],[180,228,228,215,122,122]))
    hz=Sfolk(S,'hosono',move=lambda t:(tuple(pos(go(t))+[0,.012*abs(math.sin(math.pi*st(t))),0]),(0,hd(go(t))+mix(10,-8,P(t,3.6,1.8,SOFT))*(1-P(t,6.0,.8,SOFT)),0),1.),walk=st)
    def carry(t):      # beside him on the ground, then in his hand
        q=go(t); a=math.radians(hd(q)); p=pos(q); k=P(t,5.9,1.3,SOFT); h_=np.array([-.38*math.cos(a),0,.38*math.sin(a)]); g0=np.array([.52,0,4.72]); c=g0*(1-k)+(p+h_+[0,.34,0])*k; return (tuple(c),(0,mix(-4,hd(q)-180,k),0),1.)
    hz.lamp((.15,.92,.55),'#FFC98F',lambda t:.9*P(t,6.3,1.),1.1); cs_=Nest(S,move=carry); case(cs_)
    for x,z,h_,c in ((1.35,3.7,.42,'#5A4432'),(1.62,3.55,.30,'#3E4A52'),(-1.75,4.4,.46,'#6A4A30')): S.add(box(.72,h_,.42,.02),paint(c,.5,.2),(x,0,z),(0,18*x,0)); S.add(merge((box(.74,.03,.44,.006),(0,h_*.30,0)),(box(.74,.03,.44,.006),(0,h_*.72,0)),(box(.05,h_+.01,.44,.006),(-.22,0,0)),(box(.05,h_+.01,.44,.006),(.22,0,0))),paint('#2A2018',.5,.2),(x,0,z),(0,18*x,0))
    S.add(barrel(),wood('#6A4A30'),(2.35,0,3.2)); [Sfolk(S,k,at=(x,0,z),rot=a,**q) for k,x,z,a,q in (('dame2',1.05,2.7,196,dict(arm='up')),('gent',1.75,2.35,188,{}),('girl',1.42,2.62,186,{}),('miss',2.15,2.75,205,{}),('gent2',-3.0,3.0,140,{}),('dame3',-2.55,3.35,150,{}))]; S.add(merge(*[tube(sag((sx*3.35,.42,1.35),(sx*7.5,9.5,.1),30,.9),.035,8) for sx in (-1,1)]),flat('#B9A98C',.9)); S.lamp((.95,1.25,6.1),'#FFC58A',1.5,2.6).__setitem__('dim',lambda t:P(t,2.9,.9,SOFT)*(1-P(t,6.2,1.,SOFT))); S.spot((2.4,4.4,7.2),(-.1,.9,4.4),34,'#FFCB92',6.4,.5,.10,8.); S.spot((-3.2,5.5,5.5),(0,.6,2.2),60,'#FFC080',3.2,.6,.12,9.); r=R_(5); fg=r.rand(90,4); S.dust(lambda t:np.c_[(fg[:,0]*12-6+t*.12)%12-6,fg[:,1]*4.5+.1,fg[:,2]*7+.8,.4+.6*fg[:,3]],'#BFD3EC',.012,.35)
    S.sun((.4,-.65,-.75),'#7FA2D8',.55,.03,9.,(0,3,2)); S.sres=1536; S.near=.12; S.look=dict(vig=.30,bloom=.13,exp=1.12,con=1.06); S.sway=(.004,.30)
    c0=Eye((.52,.92,8.35),(.26,.90,4.65),32,0,3.65,.020); c1=Eye((.50,.70,7.35),(.36,.70,4.70),32,0,2.62,.024); e4=Eye((-1.10,1.60,8.3),(-.30,2.05,1.2),42,0,6.0,.012); e4b=Eye((-.80,1.86,8.5),(-.10,2.30,1.2),42,0,6.4,.008); S.path=Trip(c0,(2.9,2.9,c1,dict(ease=GO)),(5.40,3.6,e4,dict(ease=GO)),(9.0,1.3,e4b,dict(ease=GO))); return S
def case(n):
    """the suitcase with his name"""
    lea=paint('#7A4A28',.42,.28); dk=paint('#3A2212',.4,.3); br=gold('#C9A048'); n.put(box(.62,.42,.19,.02),lea); n.put(merge(*[(box(.045,.428,.198,.006),(x,-.003,0)) for x in (-.215,.215)],*[(box(.07,.07,.205,.012),(sx*.285,y,0)) for sx in (-1,1) for y in (0,.352)]),dk); n.put(merge(*[(box(.05,.045,.012,.004),(x,.300,.100)) for x in (-.215,.215)],*[(box(.016,.055,.016,.003),(x,.295,.102)) for x in (-.215,.215)]),br); n.put(tube(smooth3([(-.09,.42,0),(-.085,.465,0),(0,.480,0),(.085,.465,0),(.09,.42,0)],20),.012,10),dk); from PIL import Image,ImageDraw,ImageFont
    q=1000; im=Image.new('RGB',(int(.345*q*2),int(.215*q*2)),(236,224,200)); d=ImageDraw.Draw(im); d.rectangle((10,10,im.width-11,im.height-11),outline=(120,40,30),width=5); f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc',92,index=0); d.text((im.width/2,im.height-82),'細野 正文',font=f,fill=(40,30,28),anchor='mm'); a=np.asarray(im)[...,::-1].copy(); r=np.ascontiguousarray(np.dstack([a,np.full(a.shape[:2],255,np.uint8)])); sf,cv=on(r)
    for i,(tx,y) in enumerate((('MASABUMI',122),('HOSONO',238))): cv.drawPath(tpath(tx,SER,90 if i==0 else 104,im.width/2,y,'c',.02),fill('#1F2A44'))
    sf.flushAndSubmit(); n.put(card(.345,.215),Skin(img=np.ascontiguousarray(r[...,:3].copy()),rough=.7),(0,.215,.0965),(0,0,-2.5),shadow=False)
# ------------------------------------------------ the famous ship
def sea(seed=3,fog=.004,deep='#0A1C2E',amp=.9,sz=9.):
    sk=sky('#03060D','#081226','#1A3050',ground='#04070D',stars=0.,k=.8); S=World(F,sky=sk,env=sk.env(1.6),fill=1.5,shine=1.2,fog=fog,fogc='#0E1A2E'); Sstars(S,1100,.05,1.7); S.mirror=0.; wt=water(None,deep,size=sz,rough=.05,amp=amp,mirror=.95,seed=seed); S.add(floor(200,200),wt); S.ticks.append(wt.tick); S.look=dict(vig=.30,bloom=.13,exp=1.12,con=1.06); S.sway=(.003,.30); return S
def himwin(S,n,hx=10.62,hy=1.30,r=.12):
    """his round window in the side of the ship"""
    e_=.02; z0=float(_side(hx,hy)); nn=unit((-(float(_side(hx+e_,hy))-z0)/e_,-(float(_side(hx,hy+e_))-z0)/e_,1.)); q=Nest(S,tuple(np.array([hx,hy,z0])+nn*.012),(-math.degrees(math.asin(nn[1])),math.degrees(math.atan2(nn[0],nn[2])),0)); S.him=window_him(S,(0,0),r,.0,q,br='#E6A35E'); S.lamp(tuple(np.array([hx,hy,z0])+nn*.40),'#FFCFA0',.35,.8); S.near=.03; f=S.front(); S._fr=f; return q,f,nn
def bow():
    S=sea(); S.sun((-.35,-.55,-.75),'#8FB2E6',.60,.03,18.,(4,1,0)); n=Sliner(S,name='TITANIC',on=lambda s_,rw,t:1.); q,f,nn=himwin(S,n)
    S.path=Trip(Eye((18.9,1.05,9.6),(9.2,2.25,0),44,0,14.,.0),(7.9,2.0,Eye((17.7,.82,7.3),(11.0,2.10,.3),45,0,8.,.0),dict(ease=GO)),(9.45,1.95,f,dict(ease=ZIN(24,bez(.45,.02,.45,1.))))); return S

# ------------------------------------------------ the situation changes
def sinks():
    S=sea(5); th=lambda t:1.2+5.4*bez(.35,.0,.55,1.)(clamp((t-50.6)/4.2)); off=lambda s,rw:51.55+s*.20+(rw%4)*.06; S.sun((-.35,-.55,-.75),'#8FB2E6',.60,.03,18.,(4,1,0)); on=lambda s,rw,t:1. if s>6 else 1-smooth((t-off(s,rw))/.7)
    Sliner(S,name='TITANIC',move=lambda t:((0,-.10*th(t),0),(0,0,-th(t)),1.),on=on)
    # a white rocket over the bridge, slowly
    T=52.55; top=np.array([5.2,8.9,.5]); a0=np.array([5.6,2.7,.4]); ps=lambda t:a0+(top-a0)*(1-(1-clamp((t-51.0)/1.55))**2)
    S.draw(lambda t:None if not 51.0<t<53.2 else np.c_[np.array([ps(q) for q in np.linspace(max(51.0,min(t,T)-.55),min(t,T),18)]),np.linspace(0,1,18)],'#FFE7C0',.042,lambda t:2.8*(1-clamp((t-T)/.6))); r=R_(3); d=r.randn(150,3); d/=np.linalg.norm(d,axis=1)[:,None]; sp=.45+.55*r.rand(150)
    S.dust(lambda t:None if t<T else np.c_[top+d*(sp*2.6*(1-math.exp(-(t-T)*1.5)))[:,None]-[0,.22*(t-T)**2,0],(.7+.3*np.sin(t*7+np.arange(150)))*np.clip(1.2-(t-T)*.42,0,1)],'#F4F8FF',.045,3.0); f_=S.lamp(tuple(top-[0,.4,-1.5]),'#DCE8FF',6.,22.,.3); f_['dim']=lambda t:0. if t<T else smooth((t-T)/.35)*math.exp(-(t-T)*.7)
    S.path=Trip(Eye((23.2,2.5,18.4),(1.1,2.7,0),36,0,28.,.0),(50.6,4.0,Eye((22.4,2.1,17.3),(.6,2.45,0),35,1.2,28.,.0),dict(ease=GO))); S.near=.2; return S
# ------------------------------------------------ the boats go down; women and children first
def boats():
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
    window_him(S,(.20,5.52),.52,.02,G_,1.55); cov=G_.put(discs([(.20,5.52)],.525,.030),Skin('#0C1626',rough=.10,coat=.9,soft=True,al=.97),shadow=False); S.ticks.append(lambda t:(cov.skin.k.__setitem__('al',.97*(1-P(t,55.35,1.1,SOFT))),setattr(cov,'on',cov.on and t<56.45))); S.rides=lambda t:((-3.5,by(t)-.1,.25),(3.5,by(t)+2.75,2.7))
    def path(t):
        y=by(t); a=Eye((3.3,y+1.2,11.4),(.35,y+2.55,1.0),42,3.0,10.6,.0); b=Eye((-.58,y+2.10,8.7),(.08,y+1.72,1.4),33,1.2,7.3,.008); c=Eye((-.30,y+2.00,7.5),(.07,y+1.62,1.4),32,.8,6.1,.008); u=P(t,53.55,2.6,GO); v=GO(clamp((t-55.7)/2.6)); return Eye.mix(Eye.mix(a,b,u),c,v) if u>0 else a
    S.path=path; return S
# ------------------------------------------------ a servant of the government of Japan
def flag(w_,h_,t,n=(34,18)):
    u=np.linspace(0,1,n[0]); v=np.linspace(0,1,n[1]); U,V_=np.meshgrid(u,v); a=.16*U**.8; z=a*w_*(.55*np.sin(U*7.5-t*5.2)+.35*np.sin(U*12.5-t*7.9+V_*1.6)); x=U*w_*.97; y=-V_*h_-.05*h_*U*(1+.4*np.sin(t*2.1)); return grid(np.stack([x,y,z],-1),np.stack([U,V_],-1))
def ministry():
    sk=sky('#0E1C38','#2A3F68','#C98A6A',ground='#1A1A22',stars=0.,k=.62); S=World(F,sky=sk,env=sk.env(1.3),fill=1.0,shine=1.,fog=.006,fogc='#2A3A5A'); Sstars(S,250,.04,.7); br=brick('#7E4938','#A89484',1.15,3); st=plaster('#E4DACB',size=1.6); cp=Skin('#3E5A58',rough=.5,metal=.2); S.mirror=0.; S.add(floor(40,24).moved((0,0,8)),cobble('#7C7A7E',size=2.2,wet=.8))
    S.add(wall(16.4,8.6),br,(0,0,-.05)); S.add(merge((box(16.8,.34,.30,.03),(0,0,.02)),(box(16.8,.22,.36,.03),(0,4.15,.02)),(box(17.,.36,.60,.04),(0,8.45,.05)),(box(16.9,.12,.44,.02),(0,8.22,.04))),st); S.add(merge(*[(box(.34,.30,.14,.02),(sx*q,y,.02)) for sx in (-1,1) for q in (3.05,8.05) for y in np.arange(.45,8.1,.62)]),st)
    P_=[(x,y) for y in (1.15,5.05) for x in (-7.2,-5.85,-4.5,4.5,5.85,7.2)]+[(x,5.05) for x in (-2.0,2.0)]; S.screen(2.24,at=(0,6.24,.0),emit=1.); S.add(merge(*[(box(.17,2.40,.30,.02),(sx*.725,5.06,.02)) for sx in (-1,1)],(box(1.86,.24,.40,.03),(0,7.42,.04)),(box(1.70,.14,.55,.02),(0,4.98,.12))),st); S.cut(poly([(-105,0),(0,-46),(105,0)],True),.20,.01,st,at=(0,7.89,.02)); S.add(merge(*[(rodm(.020,.44,8),(x,5.12,.36)) for x in np.linspace(-.80,.80,11)],(box(1.70,.035,.05,.008),(0,5.56,.36))),iron('#1E2126')); S.add(merge(*[(box(1.02,.12,.24,.02),(x,y-.12,.06)) for x,y in P_],*[(box(.13,1.95,.16,.02),(x+sx*.46,y,.04)) for x,y in P_ for sx in (-1,1)],*[(box(1.20,.20,.26,.03),(x,y+1.93,.06)) for x,y in P_]),st); S.add(merge(*[(box(.045,1.95,.05,.005),(x,y,.02)) for x,y in P_],*[(box(.80,.045,.05,.005),(x,y+k*.62,.02)) for x,y in P_ for k in (1,2)]),paint('#EDE6DA',.4,.3))
    for i,(x,y) in enumerate(P_):      # in every window somebody at work
        T=11.95+.10*((i*7)%len(P_)); g=S.add(card(.80,1.95),glow('#FFC67E',1.45),(x,y+.975,-.005),shadow=False); S.ticks.append(lit(g,lambda t,T=T:P(t,T,.60,SLOW))); S.add(card(.80,1.95),Skin('#141C2C',rough=.12,coat=.9),(x,y+.975,-.012)); 
        fp=one_(oval_(0,-62,8.5,10.5),spl([(-19,-4),(-17,-34),(-8,-47),(8,-47),(17,-34),(19,-4)]),rrp(-34,-8,68,7,2),rrp(12,-30,17,3,1) if i%3 else rrp(-28,-22,14,14,1)); S.cut(fp,.004,.0105,flat('#1B1512'),at=(x,y+.52,.004),shadow=False)
    # the porch
    SG=Skin('#B7AC9D',rough=.85); S.add(stairs(7,5.2,.15,.36),SG,(0,0,1.0)); S.add(box(5.0,1.05,1.0,.02),SG,(0,0,.45)); S.add(merge(*[(column(2.55,.19),(x,1.05,.70)) for x in (-1.95,-.85,.85,1.95)]),plaster('#EDE5D8',size=1.)); S.add(merge((box(4.7,.34,1.15,.03),(0,3.60,.42)),(box(5.0,.11,1.35,.02),(0,3.93,.45))),st); S.cut(poly([(-235,0),(0,-78),(235,0)],True),.30,.01,st,at=(0,4.44,.62)); g=S.add(card(1.30,2.10),glow('#FFCE8C',1.6),(0,2.10,.06),shadow=False); S.add(merge((box(.12,2.15,.14,.01),(-.70,1.05,.08)),(box(.12,2.15,.14,.01),(.70,1.05,.08)),(box(1.6,.16,.18,.01),(0,3.18,.08)),(box(.04,2.05,.06,.004),(0,1.05,.07))),wood('#5A3420')); S.lamp((0,2.6,1.3),'#FFC27A',3.2,4.0)
    # the roof, the flag
    S.add(merge((box(16.2,1.25,.6,.05),(0,8.8,-.55)),(box(3.8,2.3,.8,.05),(0,8.8,-.35)),(box(4.1,.22,1.1,.03),(0,11.05,-.35))),cp); S.add(merge((box(.9,1.5,.1,.02),(0,9.1,.06)),),st); S.add(card(.62,1.15),glow('#FFC67E',1.3),(0,9.85,.125),shadow=False)
    fl=np.zeros((400,600,3),np.uint8); fl[:]=(236,242,245); cv2.circle(fl,(300,200),120,(48,24,188),-1,cv2.LINE_AA); fp_=Skin(img=np.ascontiguousarray(fl),rough=.85,through=.35,two=True); it=S.add(flag(2.9,1.95,0.),fp_,(-2.75,10.05,2.0)); S.ticks.append(lambda t:setattr(it,'mesh',flag(2.9,1.95,t))); S.add(rodm(.045,10.4,14),paint('#EDE6DA',.4,.4),(-2.80,0,2.0)); S.add(ballm(.10,16),gold(),(-2.80,10.45,2.0))
    # a cherry tree, its petals
    t_,_=tree(4.6,'bare',4); S.add(t_,wood('#3A2A26','#1E1614',.8),(3.35,0,4.1)); r=R_(12); C=[(3.0,3.5,4.2,.85),(3.9,3.9,3.9,.9),(3.3,4.5,4.0,.85),(2.4,4.1,4.4,.65),(4.4,3.2,4.3,.7),(3.4,2.95,4.7,.55)]; L_=np.vstack([np.array([x,y,z])+(lambda q:q/np.linalg.norm(q,axis=1)[:,None]*(r.rand(len(q),1)**.45))(r.randn(520,3))*R*np.array([1.15,.8,.9]) for x,y,z,R in C]); S.add(leaves(L_,.125,3),Skin(img=leafpic('broad','#F3B9C4','#D98A9E'),cut=True,through=.6,rough=.7)); fg=r.rand(46,5); S.add(leaves(np.zeros((1,3)),.05,1),Skin('#F3B9C4')).on=False
    pt=S.add(leaves(np.zeros((1,3)),.07,1),Skin(img=leafpic('broad','#F8C6D0','#E39AAC'),cut=True,through=.5,rough=.7)); S.ticks.append(lambda t:setattr(pt,'mesh',leaves(np.c_[(fg[:,0]*9-5.5+(3.8-t*.55*(1+fg[:,3])))%9-4.6,(fg[:,1]*6-t*.75*(1+.6*fg[:,4]))%6,2.2+fg[:,2]*6+.2*np.sin(t*2+fg[:,3]*9)],.075,5)))
    # the servants of the government go up the steps
    for k,x0,z0,a,q in (('hosono',.10,7.5,180,dict(bag='#3A2A20')),('hosono',-1.35,5.9,176,dict(hat='top',a='#1E222C',hc='#101116')),('hosono',1.45,5.2,186,dict(hat=None,a='#3A3F4A')),('hosono',-.75,3.3,180,dict(a='#2E2A2A',bag='#5A4432')),('hosono',2.3,6.9,200,dict(hat='bowler',a='#4A4A52'))):
        def mv(t,x0=x0,z0=z0,a=a): z=z0-(t-11.4)*.72; y=float(np.interp(z,[.8,1.0,1.0+7*.36,9],[1.05,1.05,0,0])); return (x0,y+.012*abs(math.sin((t-11.4)*5.4)),z),(0,a,0),1.
        Sfolk(S,k,move=mv,walk=lambda t,z0=z0:(t-11.4)*1.7+z0,**q)
    for x in (-2.75,2.75): S.add(merge((box(.5,.9,.5,.03),(x,0,3.9)),(box(.62,.10,.62,.02),(x,.9,3.9))),SG); S.add(lathe([(1e-4,0),(.10,0),(.17,.10),(.19,.26),(.16,.42),(.09,.50),(1e-4,.50)],30),Skin('#FFE2B4',emit=1.5,rough=.8),(x,1.02,3.9),shadow=False); S.lamp((x,1.35,4.2),'#FFB45A',1.7,2.8)
    S.sun((.55,-.40,-.72),'#FFC4A2',.80,.03,12.,(0,4,2)); S.spot((1.5,5.5,13.),(0,1.2,6.5),40,'#FFD2A0',3.,.6,.1,14.); S.near=.12; S.look=dict(vig=.26,bloom=.12,exp=1.12,con=1.05); S.sway=(.003,.3)
    S.go((11.42,2.25,Eye((-1.0,3.0,19.2),(-.22,5.05,0),36,0,19.,.0),dict(ease=ZOUT(5.6))),(13.3,2.2,Eye((-1.2,2.9,20.3),(-.25,5.1,0),36,0,19.,.0),dict(ease=GO))); return S
def oval_(x,y,a,b): p=skia.Path(); p.addOval(skia.Rect.MakeLTRB(x-a,y-b,x+a,y+b)); return p
def one_(*q): p=skia.Path(); [p.addPath(a) for a in q]; return skia.Simplify(p)
def spl(p): return spline(p,True,.8)
# ================================================ the full film: seven more pictures
# ------------------------------------------------ his work is done; he looks for the way home
def _sph(lo,la,r): a,b=math.radians(lo),math.radians(la); return np.array([r*math.cos(b)*math.sin(a),r*math.sin(b),r*math.cos(b)*math.cos(a)])
def _way(n=70):
    """from Southampton to the west, to Japan: (longitude, latitude, how high above the ground)"""
    P_=[(-1.4,50.9),(-74.,40.7),(-122.4,37.8),(-220.3,35.7)]; o=[]
    for (a,b),(c,d) in zip(P_,P_[1:]):
        for u in np.linspace(0,1,n,endpoint=False): o.append((mix(a,c,u),mix(b,d,u)+9.*math.sin(math.pi*u)*(abs(c-a)/98.),1.012+.050*math.sin(math.pi*u)))
    return np.array(o+[(P_[-1][0],P_[-1][1],1.012)])
WAYH=_way()
def desk():
    S=World(F,env=around('#2B3A5C','#1C222E','#120E0C',.75,[((.55,.55,.45),12,16,'#FFCB90',2.2),((-.8,.35,.3),16,20,'#7C9CD6',.9)]),fill=.95,shine=1.2); wd=wood('#5A3622','#2A160C',1.4,seed=3,gloss=.55); S.add(floor(12,10),boards('#4A3020'),(0,0,2)); S.add(wall(9,4.6),plaster('#3C4A52',old=.0),(0,0,-2.4)); S.add(merge(*[(box(.70,1.15,.05,.02),(x,.28,-2.36)) for x in np.arange(-3.2,3.3,.86)],(box(9,.10,.09,.02),(0,1.52,-2.35)),(box(9,.22,.07,.02),(0,0,-2.36))),paint('#2C3A3E',.5,.15))
    # the window and the night
    im=np.zeros((300,200,3),np.uint8); im[:]=grad_('#0A1730','#2C4C78',300)[:,None]; r=R_(4); [cv2.circle(im,(int(200*r.rand()),int(230*r.rand())),1,(230,220,205),-1) for _ in range(34)]; WX=.16; S.add(card(1.25,1.95),Skin(img=np.ascontiguousarray(im),emit=.9,rough=.2,coat=.6),(WX,2.62,-2.33),shadow=False); S.add(merge(*[(box(.075,2.10,.09,.01),(WX+sx*.66,1.58,-2.30)) for sx in (-1,1)],*[(box(1.40,.075,.09,.01),(WX,y,-2.30)) for y in (1.56,3.60)],(box(.035,1.95,.05),(WX,1.64,-2.30)),*[(box(1.25,.035,.05),(WX,1.64+k*.65,-2.30)) for k in (1,2)]),paint('#D9CDB8',.45,.2)); [S.add(drape(.52,2.45,6,.07,s_+3),velvet('#6A2A2C'),(WX+s_*.90,1.35,-2.18)) for s_ in (-1,1)]
    # the desk
    D=Nest(S,(0,.76,0)); D.put(box(2.9,.075,1.15,.02),wd,(0,-.075,0)); D.put(box(2.7,.62,.95,.02),wd,(0,-.70,0)); D.put(box(.92,.008,.56,.003),paint('#2C4A3C',.7,.05),(-.44,0,.20)); br=gold('#C99A48')
    # what was his work: the last folder is closed
    cols=('#8A5A3A','#4A5A66','#7A3A34','#5A6246','#8A6A3E'); W_=.46; [D.put(box(W_,.046,.34,.008),paint(c,.6,.1),(-.42+.012*math.sin(i*2.1),i*.047,.20),(0,3*math.sin(i*1.7),0)) for i,c in enumerate(cols)]; [D.put(box(W_-.012,.032,.332,.003),Skin('#EFE6D2',rough=.9),(-.413+.012*math.sin(i*2.1),i*.047+.006,.210),(0,3*math.sin(i*1.7),0)) for i in range(5)]; op=lambda t:P(t,15.35,1.25,EASY); y1=.237; H_=D.nest(move=lambda t:((-.42-W_/2,y1+.006,.20),(0,0,122*(1-op(t))),1.)); H_.put(box(W_,.011,.34,.004).moved((W_/2,0,0)),paint('#A3472F',.55,.15)); H_.put(tube([(W_*.72,.012,-.165),(W_*.72,.013,.165)],.005,6),paint('#E9D9B8',.6)); D.put(box(W_-.03,.010,.32,.002),Skin('#F4ECDA',rough=.9),(-.42,y1-.004,.20)); [D.put(box(.30-.09*(i%3==2),.0015,.010),flat('#3A3A40',.9),(-.44-.045*(i%3==2),y1+.0065,.085+i*.033)) for i in range(8)]
    # the lamp goes low when the work is over
    on_=lambda t:1-.55*P(t,16.3,1.3,SOFT); L=D.nest((-.60,0,-.20)); L.put(lathe([(1e-4,0),(.10,0),(.105,.012),(.08,.032),(.022,.045),(.015,.10),(.015,.40),(1e-4,.41)],40),br); a=np.linspace(-1.35,1.35,20); X=np.linspace(-.17,.17,5); L.put(grid(np.array([[(x,.42+.100*math.cos(v)-.02,.092*math.sin(v)) for x in X] for v in a])),paint('#2F6B4A',.15,.9).but(two=True,emit=0.)); gl=L.put(box(.29,.020,.045,.008),glow('#FFE0A8',3.2),(0,.395,0),shadow=False); S.ticks.append(lit(gl,on_)); D.lamp((-.52,.27,.14),'#FFC98A',lambda t:2.3*on_(t),1.5); D.lamp((-.35,.60,.75),'#FFC07A',lambda t:.9*on_(t),1.8)
    # he himself, behind his desk: he looks at the globe
    Sfolk(S,'hosono',move=lambda t:((-.17,0,-.86),(0,14+20*P(t,16.6,1.8,SOFT),.5*math.sin(t*.8)),1.74),arm='hold')
    # the globe turns to the west; a light travels home
    R=.31; at_=(.36,.76,.10); k_=lambda t:bez(.36,.02,.40,1.)(clamp((t-16.75)/3.0)); lo=lambda t:mix(-1.4,-220.3,k_(t)); fr=lambda t:mix(-26.,-213.,bez(.36,.02,.40,1.)(clamp((t-16.65)/3.15))); G_=Sglobe(S,at_,0,R,spin=lambda t:-fr(t),sea='#1E4E74',earth='#D8B878',lon=0.); c=np.array([at_[0],at_[1]+R*1.62,at_[2]])
    def line(t):
        if t<16.75: return None
        W_=WAYH[WAYH[:,0]>=lo(t)-1e-6]
        if len(W_)<2: return None
        return np.array([np.r_[c+_sph(a-fr(t),b,R*h_),clamp(1.25-abs(a-fr(t))/95.)] for a,b,h_ in W_])
    S.draw(line,'#FFB24A',.0075,2.6); S.dust(lambda t:None if t<16.7 else np.r_[c+_sph(lo(t)-fr(t),np.interp(-lo(t),-WAYH[:,0],WAYH[:,1]),R*(np.interp(-lo(t),-WAYH[:,0],WAYH[:,2])+.006)),1.][None],'#FFE6B8',.015,3.4)
    def ring_(t):
        k=(t-19.05)/1.6
        if not 0<k<1: return None
        o=[]
        for v in np.linspace(0,2*np.pi,40): o.append(np.r_[c+_sph(-220.3-fr(t)+(2+15*k)*math.cos(v)/math.cos(math.radians(35.7)),35.7+(2+15*k)*math.sin(v),R*1.014),1-k])
        return np.array(o)
    S.draw(ring_,'#FFD08A',.005,2.0); S.lamp((.52,2.05,1.10),'#FFD0A0',1.5,2.0); S.lamp((-.55,2.05,.10),'#FFC890',1.1,1.5); S.lamp((1.1,1.8,.2),'#86A8E0',.7,2.0)
    S.sun((-.45,-.55,-.70),'#8FB0E8',.35,.04,4.,(0,1,0)); S.near=.10; S.look=dict(vig=.32,bloom=.12,exp=1.12,con=1.06); S.sway=(.003,.3); A=Eye((-.22,1.66,2.35),(-.34,1.05,.05),35,0,2.4,.012); B_=Eye((.06,1.55,4.10),(.06,1.27,-.15),35,0,4.0,.008); C=Eye((.12,1.52,3.70),(.12,1.27,-.15),35,0,3.6,.008); S.path=Trip(A,(16.05,2.7,B_,dict(ease=EASY)),(18.7,2.6,C,dict(ease=GO))); return S
def grad_(a,b,n): u=np.linspace(0,1,n)[:,None]; return (bgr(a)*(1-u)+bgr(b)*u).astype(np.uint8)
# ------------------------------------------------ the day she leaves Southampton
def pier():
    sk=sky('#5E86AE','#A9C2D2','#F6DDB8',ground='#8A8C8E',clouds=.55,cloud='#FFF6EA',sun=((-.55,.42,-.72),'#FFE9C4',2.4,3.2),seed=4,k=.95); S=World(F,sky=sk,env=sk.env(1.0),fill=.75,shine=1.,fog=.0045,fogc='#C6D2D8'); S.mirror=-1.2; wt=water(None,'#2F5A6C',size=7.,rough=.08,amp=.9,mirror=.85,seed=6); S.add(floor(260,200,1,-1.2),wt); S.ticks.append(wt.tick)
    Sliner(S,name='TITANIC',move=lambda t:((-8.5+(t-20.)*1.05,-1.2,-33.),(0,-57,0),3.05),on=lambda s,r,t:.55)
    pl=boards('#8A6E50','#4A3626',1.8,6); S.add(box(16,.35,9.,.02),pl,(0,-.35,4.6)); S.add(merge(*[(lathe([(1e-4,0),(.13,0),(.12,.05),(.085,.10),(.085,.30),(.14,.37),(.14,.44),(1e-4,.48)],24),(x,0,.55)) for x in (-3.1,-1.05,1.05,3.1)]),iron('#23262B')); S.add(merge(*[(box(.30,2.2,.30,.03),(x,-2.3,.35)) for x in np.arange(-6,6.1,1.5)]),wood('#4A3626','#2A1C12',1.))
    # the gate of the harbour: its name, the day
    wp=paint('#F1EBDD',.45,.2); nv=paint('#1E3350',.4,.3)
    GX=1.40
    for sx in (-1,1): S.add(merge((box(.17,4.95,.17,.02),(sx*GX,0,1.7)),(box(.30,.42,.30,.03),(sx*GX,0,1.7)),(box(.26,.10,.26,.02),(sx*GX,4.92,1.7))),wp); S.add(ballm(.10,20),gold(),(sx*GX,5.12,1.7)); S.add(tube([(sx*(GX-.08),4.00,1.7),(sx*(GX-.30),4.22,1.7),(sx*(GX-.50),4.34,1.7)],.035,10),wp)
    S.add(box(2.90,.56,.12,.03),nv,(0,4.32,1.7)); S.add(merge((box(2.98,.06,.16,.02),(0,4.28,1.7)),(box(2.98,.06,.16,.02),(0,4.88,1.7))),wp); n=Sword(S,'SOUTHAMPTON',at=(0,4.50,1.80),h=.188,font=SER,depth=.05,skin=gold('#EBC477'),how='still',track=.05)
    a=printed(230,62,lambda cv:(cv.drawRRect(rr(1.5,1.5,227,59,5),fill('#F6EFDF')),cv.drawRRect(rr(4,4,222,54,4),stroke('#1E3350',1.2)),cv.drawPath(tpath('10 ABRIIL 1912',SER,27.,115,40.5,'c',.05),fill('#1E3350'))),4.); b=Nest(S,move=lambda t:((0,3.80,1.72),(2.2*math.sin(t*1.1),0,0),1.)); b.put(card(2.02,.545),Skin(img=np.ascontiguousarray(a),cut=True,rough=.5,coat=.2),(0,-.33,.018)); b.put(box(1.98,.505,.03,.01),wp,(0,-.5825,0)); [b.put(rodm(.010,.46,8),iron('#23262B'),(sx*.84,-.06,0)) for sx in (-1,1)]
    Sflags(S,(-6.,6.2,.9),(-1.40,5.05,1.7),12,.35,.20,cols=('#B5342C','#F1E7D2','#1E3F6E','#E3B24A')); Sflags(S,(1.40,5.05,1.7),(6.,6.2,.9),12,.35,.20,cols=('#1E3F6E','#F1E7D2','#B5342C','#E3B24A'))
    P_=[('gent',-1.62,3.05,176,None),('dame',-1.02,3.30,170,'up'),('boy',-.55,2.70,182,'up'),('worker',-.12,3.42,186,None),('dame2',.40,3.00,190,'up'),('girl',.86,2.72,186,'up'),('gent2',1.28,3.36,184,'up'),('miss',1.75,2.95,196,None),('dame3',-2.25,3.45,166,'up'),('gent',2.35,3.40,196,'up'),('dame2',-1.95,4.75,172,'up'),('worker',1.62,4.85,188,'up'),('dame',.72,4.60,184,None)]
    for i,(k,x,z,r_,ar) in enumerate(P_): Sfolk(S,k,move=lambda t,x=x,z=z,r_=r_,i=i:((x,0,z),(0,r_,(2.4 if P_[i][4] else .8)*math.sin(t*(1.7+.13*(i%4))+i*1.9)),1.),arm=ar)
    for x,z,h_,c in ((-2.9,5.0,.44,'#6A4A30'),(-3.1,4.9,.26,'#3E4A52'),(2.95,5.2,.46,'#5A4432')): S.add(box(.74,h_,.44,.02),paint(c,.5,.2),(x,0,z),(0,14*x,0))
    S.sun((.52,-.50,-.62),'#FFEBCB',2.05,.03,7.,(0,1,2.5)); S.near=.2; S.look=dict(vig=.18,bloom=.07,exp=.94,con=1.08); S.sway=(.003,.25); A=Eye((0,3.40,8.05),(0,3.72,1.7),40,0,6.3,.010); B_=Eye((.0,2.35,10.7),(-.02,2.62,1.7),42,0,10.2,.002); C=Eye((-.10,2.28,10.35),(-.06,2.66,1.7),42,0,9.8,.002); S.path=Trip(A,(21.1,3.2,B_,dict(ease=EASY)),(24.1,3.2,C,dict(ease=GO))); return S
# ------------------------------------------------ the largest and the newest in the world: small houses, and one lamp after the other
def dusk():
    sk=sky('#0F1D3A','#3E527E','#F0A468',ground='#151A22',stars=.35,clouds=.25,cloud='#C98A8A',seed=7,k=.62); S=World(F,sky=sk,env=sk.env(1.2),fill=1.05,shine=1.1,fog=.0035,fogc='#4A4E68'); S.mirror=0.; wt=water(None,'#12263A',size=6.,rough=.05,amp=.7,mirror=.95,seed=8); S.add(floor(160,120),wt); S.ticks.append(wt.tick); on=lambda s,r,t:.05+.95*P(t,27.35+.15*s+.045*(r%8),.75,SLOW); Sliner(S,name='TITANIC',on=on,move=lambda t:((-2.2+.10*(t-26.),0,0),(0,0,0),1.))
    S.add(box(40,.16,2.7,.02),concrete('#5A5A60',size=1.2),(0,-.02,4.55)); r=R_(5); rf=('#6A3A30','#4A4E58','#5A4434','#6E4A3A'); wl=('#D9C3A0','#B98468','#C9B8A6','#A8705A','#D3CDBE')
    for i,x in enumerate(np.arange(-5.6,9.8,.78)): q=.115+.03*r.rand(); fl=1+r.randint(2); Shouse(S,at=(float(x),.14,3.95+.35*r.rand()),rot=float(-4+8*r.rand()),w=4.6,h=2.9*fl+.5,d=4.,floors=fl,cols=2+r.randint(2),wallskin=plaster(wl[i%5]),roof=paint(rf[i%4],.7,.1),k=1.5,sc=float(q),seed=i+3)
    S.add(merge((box(.36,1.05,.36,.01),(4.55,.14,4.22)),(box(.42,.045,.42,.008),(4.55,1.17,4.22)),(box(.40,.04,.40,.008),(4.55,.70,4.22))),plaster('#B4A48E')); S.add(lathe([(.290,0),(.20,.24),(.012,.86),(1e-4,.87)],4).moved(rot=(0,45,0)),paint('#39414E',.6,.15),(4.55,1.21,4.22)); S.add(merge((box(.014,.17,.014,.002),(4.55,2.06,4.22)),(box(.085,.014,.014,.002),(4.55,2.15,4.22))),gold('#D9AE5A')); S.add(merge((card(.075,.20),(4.55,.94,4.405)),(card(.075,.20),(4.55,.45,4.405))),glow('#FFC67E',1.8),shadow=False)
    [S.add(ballm(.026,10),glow('#FFD9A0',5.),(x,.52,5.55),shadow=False) or S.add(rodm(.008,.38,6),iron('#1C1F24'),(x,.14,5.55)) or S.lamp((x,.56,5.6),'#FFBE73',.55,1.3) for x in (-1.4,.9,3.2,5.6)]
    S.sun((.45,-.32,-.82),'#FFB98A',.75,.03,14.,(2,1,1)); S.near=.15; S.look=dict(vig=.24,bloom=.13,exp=1.12,con=1.06); S.sway=(.003,.3); A=Eye((7.2,1.05,12.6),(5.6,2.28,0),37,0,13.,.0); B_=Eye((2.6,1.25,13.2),(1.4,2.42,0),37,0,13.5,.0); S.path=Trip(A,(25.7,5.2,B_,dict(ease=GO))); return S
# ------------------------------------------------ very cold, and very still
def calm():
    S=sea(9,.0035,'#0A1A2C',.30,12.); S.sun((-.35,-.55,-.75),'#8FB2E6',.62,.03,18.,(4,1,0)); n=Sliner(S,name='TITANIC',on=lambda s_,rw,t:1.); q,f,nn=himwin(S,n); r0=.12
    # frost grows from the brass to the middle; it stays away from him
    N_=640; yy,xx=np.mgrid[-1:1:N_*1j,-1:1:N_*1j].astype(np.float32); d=np.hypot(xx,yy); an=np.arctan2(yy,xx); f1=cv2.resize(tex.fb(512,sc=9,oc=6,seed=5,gain=.62),(N_,N_)); fe=cv2.resize(tex.fb(256,sc=4,oc=3,seed=9),(N_,N_)); ray=np.abs(np.sin(an*19+f1*7))*.5+np.abs(np.sin(an*41+f1*13+2))*.5; it=q.put(card(2*r0*1.02,2*r0*1.02),Skin(img=np.zeros((8,8,4),np.uint8),cut=False,soft=True,rough=.9,emit=.55),(0,0,.012),shadow=False)
    def fr(t):
        g=P(t,30.6,2.3,SLOW); e=1.02-.33*g; a=np.clip((d-e-.20*(fe-.5)-.16*(ray-.5))/.16,0,1)*np.clip((1.0-d)*30,0,1)*(.45+.66*f1); c=np.full((N_,N_,3),(255,246,232),np.uint8); it.skin.A=pyr(np.ascontiguousarray(np.dstack([c,(a.clip(0,1)*235).astype(np.uint8)])))
    S.ticks.append(lambda t:fr(t) if t<33.6 else None)
    # ice hangs from the ring, snow lies on it
    r=R_(8); sp=[]; ls=[]
    for v in np.arange(math.radians(206),math.radians(334),.052):
        L_=(.010+.040*r.rand()**2.2)*(.45+.55*abs(math.sin(v))); w0=.0026+.0026*r.rand(); c_=r0*1.215; sp.append((lathe([(1e-4,.004),(w0,.004),(w0*.9,-L_*.18),(w0*.55,-L_*.62),(1e-4,-L_)][::-1],9),(c_*math.cos(v+.016*(r.rand()-.5)),c_*math.sin(v),.012+.008*r.rand())))
    V_=np.linspace(math.radians(14),math.radians(166),120); nz=np.interp(np.linspace(0,63,120),np.arange(64),cv2.GaussianBlur(r.rand(64).reshape(1,-1).astype(np.float32),(0,0),1.3).ravel()); hh=np.sin((V_-V_[0])/(V_[-1]-V_[0])*np.pi)**.45*(.006+.013*nz); wz=.013+.004*np.roll(nz,17); A_=np.linspace(-.55*np.pi,.55*np.pi,17); ls=grid(np.array([[((r0*1.205+h_*math.cos(a)-.002)*math.cos(v),(r0*1.205+h_*math.cos(a)-.002)*math.sin(v),.013+w_*math.sin(a)) for v,h_,w_ in zip(V_,hh,wz)] for a in A_]))
    q.put(merge(*sp),Skin('#DDEBFA',rough=.10,coat=1.,emit=.05,through=.3)); q.put(ls,Skin('#F4F8FF',rough=.85,sheen=.3,two=True))
    q.lamp((-.10,.20,.34),'#CFE0FF',.40,.8)
    near_=Eye(tuple(f.at+(f.at-f.to)*1.95),tuple(f.to),f.fov,0,f.focus*2.95,.0)
    S.path=lambda t:f if t<30.65 else Eye.mix(f,near_,ZOUT(2.95,bez(.36,.0,.52,1.))((t-30.65)/2.75)); return S
def still():
    S=sea(9,.0030,'#0A1A2C',.26,13.); S.sun((-.35,-.55,-.75),'#8FB2E6',.60,.03,18.,(0,1,0)); Sliner(S,name='TITANIC',on=lambda s_,rw,t:1.,move=lambda t:((.42*(t-33.6),0,0),(0,0,0),1.))
    S.near=.2; A=Eye(*ST_[0]); C=Eye(*ST_[1]); S.path=Trip(A,(32.2,3.4,C,dict(ease=GO))); return S
ST_=(((-21.8,1.75,12.2),(1.0,2.80,0),44,0,22.,.0),((-20.6,1.70,12.7),(1.5,2.72,0),44,0,22.,.0))      # from behind: she sails away from us, quietly
# ------------------------------------------------ what they believed: a ship that cannot sink stands in a bottle on the table
def bottle():
    S=World(F,env=around('#3A2E26','#2A211C','#14100E',.85,[((.4,.75,.5),12,16,'#FFD9A4',2.8),((-.75,.45,.4),10,14,'#FFC88A',1.6)]),fill=.95,shine=1.25); S.add(wall(9,4.8),wood('#6A4028','#341B0E',1.5,seed=6,gloss=.4),(0,0,-2.6)); S.add(floor(9,8),velvet('#5A1E24',1.2),(0,0,.5)); wh=paint('#E9DFC9',.45,.25); gd=gold('#C99A48')
    for x in (-1.25,1.25):      # tall windows with the night sea
        im=np.zeros((360,160,3),np.uint8); im[:]=grad_('#081226','#1E3C63',360)[:,None]; r=R_(int(x*4)+9); [cv2.circle(im,(int(160*r.rand()),int(250*r.rand())),1,(235,225,210),-1) for _ in range(46)]; im[262:]=grad_('#0C1D33','#050B16',98)[:,None]; S.add(card(1.0,2.25),Skin(img=np.ascontiguousarray(im),emit=.95,rough=.15,coat=.8),(x,2.05,-2.55),shadow=False); S.add(merge(*[(box(.08,2.4,.10,.01),(x+s_*.54,.86,-2.52)) for s_ in (-1,1)],(box(1.2,.09,.12,.01),(x,.84,-2.51)),(box(1.2,.12,.14,.02),(x,3.18,-2.50)),(box(.03,2.25,.05),(x,.93,-2.53)),*[(box(1.0,.03,.05),(x,.93+k*.56,-2.53)) for k in (1,2,3)]),wh)
    S.add(merge(*[(column(3.5,.10),(x,0,-2.35)) for x in (-2.15,0,2.15)]),wh); [S.add(ballm(.075,20),glow('#FFDCA6',3.2),(x+s_*.13,2.45,-2.16),shadow=False) for x in (0,) for s_ in (-1,1)]; S.lamp((0,2.45,-1.9),'#FFC98A',1.3,2.2)
    # the table
    y0=.80; S.add(lathe([(1e-4,0),(.95,0),(.965,.015),(.955,.035),(1e-4,.036)],80),wood('#7A4A2A','#3A1E10',1.1,seed=8,gloss=.7),(0,y0-.036,0)); u=np.linspace(0,2*np.pi,181); k=.5+.5*np.sin(u*15); P_=np.array([[((.985+.05*v+.035*v*q_)*math.sin(a),y0-.004-.44*v,(.985+.05*v+.035*v*q_)*math.cos(a)) for a,q_ in zip(u,k)] for v in np.linspace(0,1,6)]); S.add(grid(P_),linen('#EFE6D4',.5,.1)); S.add(lathe([(.62,.0),(.985,.0),(.99,.004)],80),linen('#F4ECDC',.5,.0),(0,y0+.002,0))
    B_=Nest(S,(0,y0,.10)); cr=wood('#5A3018','#2A140A',.7,seed=5,gloss=.8)
    for x in (-.25,.25): B_.put(box(.05,.105,.30,.012),cr,(x,0,0)); B_.put(box(.05,.05,.08,.012),cr,(x,.10,.12)); B_.put(box(.05,.05,.08,.012),cr,(x,.10,-.12))
    B_.put(merge((box(.55,.030,.05,.008),(0,.03,.11)),(box(.55,.030,.05,.008),(0,.03,-.11))),cr); a=printed(120,30,lambda cv:(cv.drawRect(skia.Rect.MakeWH(120,30),fill('#C99A48')),cv.drawRect(skia.Rect.MakeXYWH(2,2,116,26),stroke('#5A3A12',.8)),cv.drawPath(tpath('TITANIC',SER,16,60,20.8,'c',.18),fill('#3A220A'))),6.); B_.put(card(.23,.0575),Skin(img=np.ascontiguousarray(a[...,:3]),rough=.25,metal=.6,coat=.5),(0,.052,.1365)); cy,R=.275,.170; prof=[(1e-4,-.44),(R*.80,-.437),(R*.95,-.422),(R,-.390),(R,.225),(R*.96,.270),(R*.72,.325),(R*.40,.372),(.050,.405),(.046,.520),(.054,.524),(.054,.548),(.046,.552),(.040,.552)]; B_.put(lathe(prof,64).moved(rot=(0,0,-90)),glass('#A9C4CC',.055),(0,cy,0),shadow=False); [B_.put(merge(*[(ballm(1.,16),(x,cy+R*math.cos(v)*.985,R*math.sin(v)*.985),(math.degrees(v),0,0),(L_,.0012,w)) for x,v,L_,w in P_]),Skin('#FFFFFF',emit=.55,rough=.9,al=.42,soft=True),shadow=False) for P_ in ([(-.06,.62,.27,.010),(.17,.62,.035,.009),(-.10,.80,.20,.004)],)]; B_.put(lathe([(1e-4,0),(.038,0),(.043,.075),(1e-4,.078)],24).moved(rot=(0,0,-90)),Skin('#B98A5A',rough=.9),(.500,cy,0))
    # its small sea, its small ship
    lv=-.060; wz=math.sqrt(R*R-lv*lv)*.975; X=np.linspace(-.415,.300,90); Z_=np.linspace(-wz,wz,24)
    def sea_(t): XX_,ZZ_=np.meshgrid(X,Z_); e=np.clip((.32-XX_)/.10,0,1)**.5*np.clip((XX_+.43)/.05,0,1)**.5; y=.0045*(np.sin(XX_*38+t*1.5)+.6*np.sin(ZZ_*52-t*1.2+XX_*21)); return grid(np.stack([XX_,cy+lv+y,ZZ_*e],-1),np.stack([XX_,ZZ_],-1),True)
    w_=B_.put(sea_(0.),Skin('#154A68',rough=.16,coat=.6)); S.ticks.append(lambda t:setattr(w_,'mesh',sea_(t))); an=np.linspace(math.acos(clamp(-lv/R)),-math.acos(clamp(-lv/R)),26); e=np.clip((.32-X)/.10,0,1)**.5*np.clip((X+.43)/.05,0,1)**.5; B_.put(grid(np.stack([np.stack([X,cy-R*.972*math.cos(v)*(.35+.65*e)+lv*(1-e)*.65,R*.972*math.sin(v)*e],-1) for v in an]),None),Skin('#0E3048',rough=.18,coat=.6,two=True))
    m=B_.nest(move=lambda t:((-.035,cy+lv+.004+.0015*math.sin(t*1.3),0),(0,0,.9*math.sin(t*1.05)),.0232)); Sliner_in(S,m); B_.lamp((-.05,cy+.05,.22),'#FFC98A',.5,.5)
    # those who believe it
    for k,x,z,r_,q in (('gent2',-.52,-1.10,18,{}),('dame',-.10,-1.42,4,dict(arm='hold')),('gent',.34,-1.12,-12,{}),('dame2',.80,-1.05,-24,dict(arm='hold')),('dame3',-.98,-.90,38,{}),('officer',1.25,-.70,-44,{})): Sfolk(S,k,move=lambda t,x=x,z=z,r_=r_,k=k:((x,0,z),(0,r_+2.5*math.sin(t*.7+x*5),.5*math.sin(t*.9+x*3)),tall(k)),**q)
    [S.add(ballm(.028,14),glow('#FFDFA8',5.),(x,3.15+.05*math.sin(x*9),-.5+z),shadow=False) for x in np.linspace(-.5,.5,7) for z in (-.2,.2)]; S.spot((.35,3.5,1.5),(0,1.0,0),40,'#FFDCAE',6.5,.5,.10,6.); S.lamp((-.7,1.7,1.1),'#FFC98A',1.0,2.3); S.lamp((.2,1.75,-.35),'#FFD2A0',1.2,1.7); S.near=.08; S.look=dict(vig=.32,bloom=.13,exp=1.12,con=1.06); S.sway=(.003,.3); A=Eye((-.30,1.58,3.95),(-.02,1.32,0),34,0,3.85,.012); C=Eye((.05,1.38,2.85),(.0,1.19,.05),34,0,2.75,.012); S.path=Trip(A,(34.4,5.6,C,dict(ease=GO))); return S
def Sliner_in(S,m):
    """the ship as a small thing that belongs to something else"""
    n=Sliner(S,name='TITANIC',smoke=False,on=lambda s_,r,t:1.); n.base=lambda t=None:m.base(t); return n
# ------------------------------------------------ the night of the 14th of April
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
def berg():
    S=sea(11,.006,'#081624',.45,10.); T=44.30; u_=lambda t:t-T
    def X(t): u=t-T; return -.55+(1.10*u if u<0 else 1.10*(1-math.exp(-u*.75))/.75)
    n=Sliner(S,name='TITANIC',on=lambda s_,rw,t:1.,move=lambda t:((X(t),0,-.62),(0,0,.20*math.sin((t-T)*5.)*math.exp(-max(0,t-T)*1.3) if t>T else 0.),1.)); BX,BZ=9.6,2.62; m,im=icemesh([(.0,.0,5.9,1.),(-1.15,.75,3.7,1.),(1.15,.55,3.1,1.1),(.25,1.35,2.5,1.),(-1.6,-.5,2.2,1.)]); S.add(m,Skin(img=im,rough=.42,coat=.30,through=.10,emit=.03),(BX,-.30,BZ)); m2,im2=icemesh([(0,0,1.25,1.),(-.9,.5,.8,1.),(.95,-.4,.6,1.)],8,1.9,1.5,150); S.add(m2,Skin(img=im2,rough=.42,coat=.3,emit=.03),(15.0,-.24,4.30),(0,30,0)); m3,im3=icemesh([(0,0,.8,1.),(.7,.3,.5,1.)],12,1.4,1.1,120); S.add(m3,Skin(img=im3,rough=.42,coat=.3,emit=.03),(16.6,-.22,-.55),(0,75,0),.62)
    S.sun((-.50,-.62,-.34),'#D3E2F8',1.25,.03,14.,(10,1.5,1.5)); lp=S.lamp((0,1.8,2.2),'#FFB765',2.6,4.6); S.ticks.append(lambda t:lp.__setitem__('at',np.array([X(t)+8.4,2.7,.55]))); lp2=S.lamp((0,1.8,2.2),'#FFB765',1.5,3.6); S.ticks.append(lambda t:lp2.__setitem__('at',np.array([X(t)+10.6,1.1,.75])))
    r=R_(12)      # ice breaks off and falls, slowly
    for i in range(46):
        s=.028+.095*r.rand()**1.8; a,b,c,d_,e=r.rand(5); t0=T-.05+1.5*a; x0=9.2+2.2*b; y0=1.9+1.9*c*(1-.3*b); z0=1.02+.42*e; g_=1.15
        S.add(rock(1.,seed=i+2,n=9,flat=.8),Skin('#EAF3FB',rough=.35,coat=.5,emit=.05),move=lambda t,s=s,t0=t0,x0=x0,y0=y0,z0=z0,d_=d_,e=e:(lambda u:None if u<0 or y0-.5*g_*u*u<-.1 else ((x0+.30*u*(d_-.3),y0-.5*g_*u*u,z0-.55*u*(.3+e)),(110*u*d_,80*u*e,60*u),s*min(1.,.35+u*3)))(t-t0))
    S.dust(lambda t:None if t<T else (lambda u,q:np.c_[9.0+2.6*q[:,0]+.35*(q[:,1]-.5)*u*5,1.6+1.9*q[:,2]-.30*(u*(.4+q[:,3]))**2,.95+.5*q[:,4],np.clip(1.1-u*.50*(.6+q[:,3]),0,1)*np.clip((u*1.4-q[:,0])*3,0,1)])(t-T,ICE_),'#E8F4FF',.016,1.0)
    S.near=.1; S.look=dict(vig=.32,bloom=.13,exp=1.14,con=1.07); A=Eye((25.2,1.75,5.1),(8.4,2.95,1.05),43,0,16.,.0); C=Eye((23.0,1.55,4.75),(8.9,2.70,1.05),43,0,14.,.0); S.path=Trip(A,(40.9,5.8,C,dict(ease=GO))); return S
# ------------------------------------------------ nothing is seen above; below the water comes, slowly
def cut_():
    sk=sky('#03060D','#081226','#16294A',ground='#04070D',stars=0.,k=.7); S=World(F,sky=sk,env=around('#3A3C48','#2A2622','#141210',.8,[((.3,.8,.5),14,18,'#FFD9A4',2.0),((-.7,.3,.5),10,14,'#9FC2E8',.8)]),fill=.9,shine=1.1); Sstars(S,500,.045,1.4,low=6.); st=Skin('#2A3342',rough=.40,metal=.35,coat=.3); ed=paint('#B5432F',.45,.25); wt_=paint('#E6E0D2',.5,.2); D0=-1.7
    # floors and walls of steel; where the ship is cut open the edge is red
    for y,h_ in ((-.62,.22),(2.42,.18),(5.30,.18)): S.add(box(7.4,h_,1.9,.0),st,(0,y,D0/2)); S.add(box(7.4,h_,.03,.0),ed,(0,y,.10))
    for x in (-3.05,-1.0,1.0,3.05): S.add(box(.10,2.82,1.8,.0),st,(x,-.40,D0/2)); S.add(box(.10,2.82,.03,.0),ed,(x,-.40,.10))
    for x in (-3.05,3.05): S.add(box(.12,2.70,1.8,.0),wt_,(x,2.60,D0/2)); S.add(box(.12,2.70,.03,.0),ed,(x,2.60,.10))
    S.add(wall(7.4,2.85),plates('#3A4352',4,512,3.2,1.6),(0,-.40,D0)); S.add(merge(*[(box(.07,2.82,.09,.0),(x,-.40,D0+.06)) for x in np.arange(-2.7,2.9,.44)]),st); S.add(wall(6.1,2.72),paint('#D9CDB4',.55,.15),(0,2.60,D0)); S.add(wall(7.4,1.5),paint('#E3DFD6',.5,.2),(0,5.48,D0-1.2)); S.add(merge(*[(box(.62,.78,.03,.01),(x,2.76,D0+.02)) for x in np.arange(-2.6,2.7,.74)],(box(6.1,.07,.06,.01),(0,3.62,D0+.02)),(box(6.1,.12,.07,.01),(0,2.60,D0+.02)),(box(6.1,.14,.10,.02),(0,5.16,D0+.03))),paint('#7A5236',.45,.35)); S.add(box(5.9,.012,1.6),velvet('#6A2028',1.),(0,2.60,D0/2))
    S.add(wall(7.4,4.2),plates('#4A2A28',7,512,4.2,2.1),(0,-4.82,.10)); S.add(box(7.4,.10,.06,.0),ed,(0,-1.62,.11))
    # above: the lamps burn, they talk, they dance. he in the round window
    S.him=None; w_=window_him(S,(0,4.36),.50,D0+.03,None,1.62); S.lamp((0,4.36,D0+.9),'#FFCFA0',.6,1.6)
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
# ------------------------------------------------ the film
SUB=lambda t:1660; FO=soft(16)
F.shoot(wall12,.45,4.30,SUB,into=1.05,soak=FO); F.shoot(quay,4.30,9.10,SUB,into=1.10,soak=FO); F.shoot(bow,9.10,11.42,SUB)
F.shoot(ministry,11.42,15.10,SUB,into=1.10,soak=FO); F.shoot(desk,15.10,20.75,SUB,into=1.10,soak=FO); F.shoot(pier,20.75,26.75,SUB,into=1.10,soak=FO); F.shoot(dusk,26.75,30.60,SUB,wet=(None,FO),turn=1.05)
F.shoot(calm,30.60,33.05,SUB,into=1.05,soak=FO); F.shoot(still,33.05,35.35,SUB,into=1.10,soak=FO); F.shoot(bottle,35.35,40.55,SUB,wet=(None,FO),turn=1.10)
F.shoot(berg,41.25,46.55,SUB,wet=(FO,None),turn=1.10,into=1.05,soak=FO); F.shoot(cut_,46.55,51.75,SUB,into=1.05,soak=FO); F.shoot(sinks,51.75,53.75,SUB,into=1.0,soak=FO); F.shoot(boats,53.75,F.dur+1,SUB)
F.say(['Sanadkii [1912-kii,]','nin [Jabaaniis] ah','oo la oranjirey','_Masabumi _Hosono','ayaa ka mid noqday','[rakaabkii] saarnaa','markabkii [caanka] ahaa','ee _Titanic.','Hosono wuxuu ahaa','[shaqaale] ka tirsan','dawladda [Japan.]','Markii uu shaqadiisii','[dhammaystay,]',"wuxuu [go'aansaday]",'inuu [Titanic] ku safro,','si uu ugu laabto','[dhulkiisa.]','10-kii Abriil 1912-kii,','Titanic wuxuu ka [shiraacday]','magaalada Southampton','ee [Ingiriiska,]','isagoo ahaa markabkii','ugu [weynaa]','uguna [casrisanaa]','[dunida] waqtigaas.','Jawigu wuxuu ahaa mid','aad u [qabow,]','safarkuna wuxuu u socday','si [degan.]','Rakaabkuna waxay','[rumaysnaayeen]','in Titanic uu yahay','markab aan [waligiis]','[degi] [karin.]','Habeenkii','[14-kii] [Abriil,]','Titanic wuxuu si','[lama~filaan]*2 ah ugu dhacay','[buur] [baraf] oo weyn.','Inkastoo [dhaawacu]','markii hore uusan muuqan,','[biyihii] ayaa si tartiib ah','u bilaabay inay markabka','[soo] [galaan.]','Markii ay xaaladdu','[isbedeshay,]','doomihii [badbaadada]','ayaa la dejiyay,','waxaana mudnaanta','la siiyay','[haweenka] iyo [carruurta.]'])
if __name__=='__main__': F.main()
