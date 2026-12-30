"""Orange Clay 3D: small worlds of clay, seen from above: an island with a way, blocks that are piled up, a market, a town that grows, a bell. Everything stands in one warm light on a ground of cream."""
import types
from studio.side import *
from studio.room import Skin,box,rodm,ballm,tube,lathe,grid,merge,around,floor,World,Eye,THINGS3,THING_SAY,Nest,shine,gold,puff,podium,Sscales,Sdomino,Splant,Schest,_jar,_house,card
from studio.kit import Sstall
from studio.folk import Sfolk
from studio.skill import Skill
OF,OS='outfit-700','outfit-600-normal'
GREEN='#5F9A2E'; _TX={}
def bumpy():
    """clay: soft dents of fingers"""
    if 'b' not in _TX: _TX['b']=tex.fb(256,sc=5,oc=3,seed=5).astype(np.float32)
    return _TX['b']
def clay(c,rough=.62,coat=.16,b=.0075): return Skin(c,rough=rough,coat=coat,sheen=.04,bump=bumpy(),bk=b,size=.62)
def dots(c,c2):
    if (c,c2) not in _TX: a=np.zeros((96,96,3),np.uint8); a[:]=np.array(bgr(c),np.uint8); cv2.circle(a,(48,48),4,tuple(float(v) for v in bgr(c2)),-1,cv2.LINE_AA); _TX[(c,c2)]=a
    return _TX[(c,c2)]
MOOD=dict(maaha='orange',burburi='white',shay='white',gambaleel='white',kaydi='white',miisaan='white')
SKY=dict(cream=('#FBE8D3','#F6DCC0'),white=('#FFF8F1','#F9E6D4'),orange=('#C2600F','#B45208'))
def ground(B,S,t):
    """the world of clay is the ground of the page"""
    if B.S is None: k='cream'; haze(S.cv,B.W*.1,B.H*.1,B.W*.8,cmix(B.T.acc,'#FFFFFF',.55),.45); haze(S.cv,B.W*.95,B.H*.95,B.W*.7,cmix(B.T.acc,'#FFFFFF',.6),.40); return page(B,['#FFF6EC','#FDEEDD','#FBE8D3','#F7DDC3'])
    im=cv2.resize(B.S.picture(t),(S.W,S.H),interpolation=cv2.INTER_AREA if B.S.W>S.W else cv2.INTER_CUBIC); m=B.mk; k=0.      # between two worlds the lens goes out of focus and back; he stays sharp
    if B.speaker and m.go_in: k=max(k,1-clamp((t-B.p.t0-.12)/.75))
    if B.speaker and m.go_out and m.t1<B.F.dur: k=max(k,clamp((t-m.t1+OUT_+.10)/.62))
    if k>.02: w=S.W//4; q=cv2.resize(im,(w,S.H//4),interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(q,(0,0),.3+S.W/1080*4.5*smooth(k)); q=cv2.resize(q,(S.W,S.H),interpolation=cv2.INTER_CUBIC); im=mix8(im,q,min(1.,k*4))
    return im.astype(np.float32)
def window(B,S,q,r_,k,t,front):
    cv=S.cv; a=min(1.,k*1.6)
    if not front:
        if r_[4]>4: cv.save(); cv.translate(0,16*a); cv.drawPath(q,fill(cmix(B.T.acc,'#000000',.18),a)); cv.restore()
        soft_(cv,q,32,34,.30*a,'#7A3A10'); return
    r_[4]>4 and cv.drawPath(q,stroke('#FFF6EC',9,a))
def turn0(F,i): return (soft(24),1.0) if i%2 else (circle((540,900) if F.tall else (960,520),'#F47A22',16.),1.15)
SK=Skill('orange-clay','Orange Clay 3D','2D',(OS,OS),'pill',accent='#E2570C',run=1,rs=1.,first=1.6,
  look='small worlds of clay in 3D seen from above, on a ground of cream or bright orange: islands with a way, blocks, trees, little people, a market, a town; black round letters, one word on an orange stroke; white boards with a cursor',
  good='explaining, business, saving money, family and community, plans, step by step advice, stories for everyone',second=('#2C9A8B',),colours='the orange clay takes your first colour; cream, green and people stay',place=None,into=LIVE,turn=over,turn0=turn0,ground=ground,window=window,test=None,sub='pill',
  subs=lambda F:dict(bg='#FFFFFF',fg='#1D1511',key=F.tint('#E2570C',0,.85),r=.24,a=1.,cursor=F.tint('#E2570C',0,.85)))
pic=pics(SK)
def tone(F): a=F.tint('#F26A1B',0,.85); return Tone(n='clay',bg=['#FBE8D3']*4,glow=a,ink='#1D1511',acc=F.tint('#E2570C',0,.85),body='#1D1511',warm=a,low=cmix(a,'#000000',.3),f=(OF,OS),dark=False,caps=False)
class Dhoobo(Side):
    still=True; S=None
    def world(s,g,c=(0,.35,0),sw=4.4,sh=2.7,yaw=(38,28),pitch=30.,fov=17.,ground_=None):
        """a world whose middle c lies in the middle of the area g and whose sw x sh metres just fit into it"""
        F=s.F; q=s.q; W,H=int(s.W*q)//4*4,int(s.H*q)//4*4; md=MOOD.get(s.p.n,'cream'); hu=lambda x:F.tint(x,0,.92); a,b=SKY[md]; a,b=(hu(a),hu(b)) if md=='orange' else (a,b)
        S=World(types.SimpleNamespace(W=W,H=H,fps=F.fps,tall=F.tall,sd=F.sd),env=around('#FFFDF8','#FBE9DA' if md!='orange' else '#F9B98A','#E9B48E',1.02,[((-.55,.75,.45),13,13,'#FFFFFF',3.2),((.8,.4,.5),8,15,'#FFE0C0',1.4)]),fill=.50,shine=.45); S.look=dict(vig=.06,bloom=.03,exp=1.0,con=1.08); S.sway=(.0025,.22); S.ao=(.35,.75)
        S.add(floor(500,500),Skin(img=dots(a,b),rough=.95,size=.34)); S.sun((.55,-.90,-.42),'#FFF4E6',1.72,.045,max(sw,sh)*.85,at=c); k=min(g.w/sw,g.h/sh); Vh=s.H/k; d=Vh/2/math.tan(math.radians(fov/2)); ox,oy=(g.cx-s.W/2)/k,(g.cy-s.H/2)/k; t0,t1=s.p.t0,s.mk.t1 if hasattr(s.mk,'t1') else s.p.end+1
        def eye(t): u=clamp((t-t0)/max(1.,t1-t0)); y=math.radians(mix(yaw[0],yaw[1],u*(2-u)*.6+u*.4)); p=math.radians(pitch+2.5*u); dd=d*(1.03-.05*u); f=-np.array([math.sin(y)*math.cos(p),math.sin(p),math.cos(y)*math.cos(p)]); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); up=np.cross(r,f); m=np.asarray(c,float)-r*ox+up*oy; return Eye(m-f*dd,m,fov,0.,dd,.0)
        S.path=eye; s.S=S; P_=types.SimpleNamespace(acc=hu('#C05A0E'),acc2='#D93A22',deep=hu('#96400A'),cream='#FFF3E4',gold='#F2B33A',dark='#2A1710',w0='#FBDACD',w1='#F0A9AE',warm='#FFE0AE',wall='#F5C9BE',floor=a); s.P_=P_; return S,P_
    def at(s,p,t):
        S=s.S; e=S.eye(t); q=S.proj(e,[tuple(float(v) for v in p)])[0][0]; return float(q[0])*s.W/S.W,float(q[1])*s.H/S.H
SK.place=None
def clayplace(F,R,k):
    b=beside(F,R,k); p=R[0]
    def mk(): mk.d=Dhoobo(F,p,k,mk); return Drawn(F,mk.d.film_)
    for n in ('him','live','back','L','prev','p','film','place'): setattr(mk,n,getattr(b,n))
    mk.y=lambda t:mix(1560. if F.tall else 1000.,p.lay['sub'][0],inn_(mk,t)) if not F.faceless else p.lay['sub'][0]; return mk
SK.place=clayplace
def test(F,L):
    beside_test(F,L)
    for p in L:
        for k in ('thing','a_thing','b_thing'):
            if p.o.get(k) and p.o[k] not in THINGS3: raise Bad('picture %d (%s): there is no thing "%s". Take one of: %s'%(p.i+1,p.n,p.o[k],', '.join(THINGS3)))
SK.more='THINGS for "thing", "a_thing", "b_thing": '+THING_SAY
# ---------------------------------------------------------------- parts
def ttl(B,cv,x,A,t,t0,size=130,al=None,**k):
    o=MOOD.get(B.p.n)=='orange'; return title(B,cv,x,A,t,t0,size,al or ('l' if A.w<A.h*2.2 and not B.tall else 'c'),'m',col='#FFFFFF' if o else B.T.ink,acc='#FFFFFF' if o else B.T.ink,mark=cmix(B.T.warm,'#FFFFFF',.18) if not o else cmix(B.T.low,'#000000',.1),how='up',**k)
def parts_(B,p,key='word',top=.22,left=.34):
    """where the letters stand and where the world"""
    A=B.A
    if not p.o.get(key): return None,A
    return A.cut(left,.02,True) if A.wide else A.cut(top,.0,False)
def label(B,cv,txt,x,y,z,k,A=None,dark=False,mw=420):
    """a white board with an orange point"""
    if k<=.01 or not txt: return
    zz=fit(txt,OS,z,mw); w=tw(txt,OS,zz)+z*2.0; h=z*1.95; A=A or B.A; x=clamp(x,A.x+w/2,A.x1-w/2); y=clamp(y,A.y+h/2,A.y1-h/2); cv.save(); cv.translate(x,y); cv.scale(k,k); q=rrp(-w/2,-h/2,w,h,h*.34); soft_(cv,q,10,16,.24,'#7A3A10'); cv.drawPath(q,fill(B.T.ink if dark else '#FFFFFF')); cv.drawCircle(-w/2+z*.62,0,z*.19,fill(B.T.warm)); put_(cv,txt,OS,zz,-w/2+z*1.12,zz*.35,'#FFFFFF' if dark else B.T.ink,'l'); cv.restore()
def UP(t,t0,d=.75): return P(t,t0,d,POP)
def grow(t0,at,rot=(0,0,0),d=.75):
    """a thing that springs out of the ground"""
    def f(t): k=UP(t,t0,d); return None if k<=.01 else (at,rot,k)
    return f
def island(S,P_,w,d,h=.30,at=(0,0,0),move=None,r=.10):
    n=Nest(S,at); n.put(box(w,h,d,r),clay(P_.acc),(0,0,0)); n.put(box(w+.02,.07,d+.02,.034),clay('#FFF4E8',.7,.08),(0,h-.03,0)); n.move=move; n.top=h+.04; return n
def tree(S,at,h=.6,t0=0.,seed=0):
    n=Nest(S,at); r=np.random.RandomState(seed); n.put(rodm(h*.055,h*.5,14,.004),clay('#9A5F34')); g=clay(cmix(GREEN,'#FFFFFF' if seed%2 else '#2E7A2A',.12),.6,.2,.012); n.put(merge((ballm(h*.27,26),(0,h*.68,0)),(ballm(h*.19,20),(h*.15,h*.55,h*.06)),(ballm(h*.18,20),(-h*.14,h*.56,-h*.05)),(ballm(h*.17,20),(.0,h*.60,h*.16))),g); n.move=grow(t0,at,(0,seed*50,0)); return n
def strip(pts,w,y): q=curve(pts,90); d=np.gradient(q,axis=0); n=np.c_[-d[:,1],d[:,0]]/np.maximum(1e-6,np.hypot(d[:,0],d[:,1]))[:,None]; u=np.linspace(-1,1,5); G=q[:,None,:]+n[:,None,:]*(u[None,:,None]*w/2); P3=np.stack([G[...,0],np.broadcast_to(y+.022*(1-np.abs(u)**4),G.shape[:2]),G[...,1]],-1); return grid(P3,None,False),q
def way(S,pts,w,y,c,c2):
    m,q=strip(pts,w,y); S.add(m,Skin(c,rough=.8,two=True)); n=13; S.add(merge(*[(box(.030,.008,.11,.003).moved((x,y+.022,z),(0,90-a,0)),(0,0,0)) for x,z,a in [along(q,(i+.5)/n) for i in range(n)]]),Skin(c2,rough=.7)); return q
def flagpole(S,P_,at,h,t0):
    n=Nest(S,at); n.put(rodm(.020,h,14,.004),clay('#FFF4E8')); n.put(ballm(.045,18),shine(),(0,h+.02,0)); u=np.linspace(0,1,14); v=np.linspace(0,1,5)
    def m(t): U,V_=np.meshgrid(u,v); return grid(np.stack([.02+U*h*.52,h*.96-V_*h*.34,.045*np.sin(U*6-t*5)*U],-1))
    it=n.put(m(0),Skin(P_.acc,rough=.5,coat=.2,two=True)); S.ticks.append(lambda t:setattr(it,'mesh',m(t))); n.move=grow(t0,at); return n
def person(B,S,P_,at=(0,0,0),rot=0.,h=.62,move=None,walk=None,kind=None,arm=None,**k):
    kind=kind or ('gabadh' if (B.F.sd//7)%3==0 else 'nin'); c=dict(a=P_.acc,b=cmix(P_.acc,'#000000',.25)) if kind in('gabadh','gabadh_yar') else dict(a=P_.acc,b=P_.acc,legs='#2A2E45') if kind=='nin' else {}; c.update(k); return Sfolk(S,kind,at,rot,h=h,move=move,walk=walk,arm=arm,**c)
def walk_(q,y,T,K,h,rot0=None):
    """somebody goes along the points q; T seconds, K shares: -> (move, steps, share)"""
    s_=lambda t:float(np.interp(t,T,K))
    def mv(t): u=s_(t); x,z,a=along(q,u); return (x,y,z),(0,90-a,0),h
    L=float(np.hypot(*np.diff(q,axis=0).T).sum()); return mv,(lambda t:s_(t)*L/(h*.42)),s_
def H1(kind='nin'): return 1.62 if kind in('gabadh','hooyo') else 1.74
# ================================================================ islands
@pic('a way to a goal, a plan with stations, a journey, how far you are','an island of clay with a winding way; a little person walks it past boards and trees up to the flag',least=3.0,word=('Yoolal [waaweyn]',24),stops=(['Qorshe','Shaqo'],(14,0,3)),goal=('Hadaf',14),group='go',snd=(('goal','foley-wood-touch',.0,-8.),))
def jid(B,p):
    a,g=parts_(B,p); tw_=p.T('word',.10); st=p.o['stops']; T_=p.Ts('stops',.25,.62) if st else []; t1=max(p.T('goal',.78),(T_[-1] if T_ else 0)+.4); S,Q=B.world(g,(0,.30,0),4.7,3.05); I=island(S,Q,4.3,2.7); y=I.top; q=way(S,[(-1.85,.85),(-1.15,.55),(-.75,-.35),(.15,-.45),(.55,.45),(1.25,.35),(1.62,-.55)],.36,y,'#E9B08A','#FFFFFF'); S.add(box(.95,.26,.85,.06),clay('#FFE3CB'),(1.62,y,-.72)) ; flagpole(S,Q,(1.72,y+.26,-.85),.85,B.t0+.5); [tree(S,(x,y,z),h,B.t0+.15+.07*i,i) for i,(x,z,h) in enumerate(((-1.8,-.9,.75),(-.2,-1.05,.62),(-.1,.95,.60),(1.75,.95,.70),(-1.0,1.05,.5),(.65,-1.0,.5)))]; n=len(st); K=[.30+.30*i for i in range(n)]; h=.74; mv,sp,s_=walk_(q,y+.02,[B.t0+.55]+list(T_)+[t1],[.02]+K+[.97],h); person(B,S,Q,h=1.,move=lambda t:(mv(t)[0],mv(t)[1],h/1.0),walk=sp)
    def paint(S_,t):
        cv=S_.cv; a and ttl(B,cv,p.o['word'],a,t,tw_); z=min(g.w*.045,g.h*.075,44)
        for i,w in enumerate(st): x,zz,_=along(q,K[i]); X,Y=B.at((x,y+.98,zz),t); label(B,cv,w,X,Y,z,UP(t,T_[i]-.05,.5),g,False,g.w*.26)
        X,Y=B.at((1.72,y+1.42,-.85),t); label(B,cv,p.o['goal'],X,Y,z,UP(t,t1-.1,.5),g,True,g.w*.26)
    return paint
@pic('levels, stages of life, one step higher, growth in steps','blocks of clay rise out of the island like a stair; a little person jumps up, on every level the tree is larger',least=2.9,word=('Heerarka [nolosha]',24),items=(['Heer 1','Heer 2','Heer 3'],(14,3,4)),group='liis',snd=(('items','foley-wood-touch',.0,-8.),))
def heerar(B,p):
    a,g=parts_(B,p); tw_=p.T('word',.08); T_=p.Ts('items',.15,.82); n=len(T_); S,Q=B.world(g,(0,1.0,0),4.5,3.9,(-34,-24)); I=island(S,Q,4.1,2.5); y=I.top; w=3.7/n; X=[-1.85+w*(i+.5) for i in range(n)]; H_=[.12+.46*i for i in range(n)]; c=['#FFE3CB','#EDBE96','#D98A4C',Q.acc]
    for i in range(n):
        def mv(t,i=i): k=UP(t,(T_[i]-.45) if i else B.t0+.05,.8); return None if k<=.01 else ((X[i],y-.02,0),(0,0,0),(1.,max(.01,k),1.))
        m=box(w*.96,H_[i],1.9,.07); it=S.add(m,clay(c[(4-n)+i] if i<n-1 else Q.acc)); f0=np.array(m.P); 
        def tk(t,it=it,f0=f0,i=i): k=UP(t,(T_[i]-.45) if i else B.t0+.05,.8); it.on=k>.01; it.at=(X[i],y-.02-(1-max(0,k))*H_[i],0)
        S.ticks.append(tk); tree(S,(X[i]+w*.22,y+H_[i],-.55),.45+.22*i,T_[i]+.10,i)
    h=.74
    def mv(t):
        s=0.; j=0.
        for i in range(1,n): q=clamp((t-T_[i]-.05)/.6); s+=smooth(q); j=max(j,math.sin(math.pi*q) if 0<q<1 else 0)
        i=min(n-2,int(s)); f=s-i; return (mix(X[i],X[i+1],f)-w*.12,y+mix(H_[i],H_[i+1],f)+.42*j,.35),(0,25,0),h
    person(B,S,Q,h=1.,move=mv)
    def paint(S_,t):
        cv=S_.cv; a and ttl(B,cv,p.o['word'],a,t,tw_); z=min(g.w*.044,g.h*.07,42)
        for i in range(n): x,Y=B.at((X[i],y+H_[i]*.45,.98),t); label(B,cv,p.o['items'][i],x,Y,z,UP(t,T_[i],.5),g)
    return paint
@pic('things that move apart, a gap, separation, distance between two, people who do not agree','one island breaks in two, its halves drift away from each other; a person on one side, a house on the other',least=2.7,word=('Kala [fogaansho]',24),a=('Adiga',14),b=('Riyadaada',14),group='kala',snd=(('word','stone-touch',.0,-5.),))
def kalago(B,p):
    a,g=parts_(B,p); t1=p.T('word',.3); ta,tb=p.T('a',.4),p.T('b',.65); S,Q=B.world(g,(0,.40,0),5.0,2.9,(20,10)); k_=lambda t:P(t,t1,1.3,EASY); sh=lambda t:.03*math.sin(t*50)*max(0,1-abs(t-t1)/.4)
    for s_ in (-1,1):
        I=island(S,Q,1.95,2.1,.34); I.move=lambda t,s_=s_:((s_*(1.0+.50*k_(t))+sh(t),0,0),(0,-s_*7*k_(t),-s_*2.*k_(t)),1.); y=I.top; z=[(-.35,.72),(-.18,.40),(-.38,.05),(-.12,-.35),(-.32,-.75)]; I.put(merge(*[(box(.16,.36,.40,.05).moved((0,0,0),(0,20*(i%2*2-1),0)),(-s_*(.95+(.05 if (i+(s_>0))%2 else -.02)),-.01,-.84+.42*i)) for i in range(5)]),clay(cmix(Q.acc,'#7A2A08',.18)))
        if s_<0: h=.80; person(B,S,Q,h=1.,move=lambda t:((-(1.05+.50*k_(t))+sh(t),y,.25),(0,60,0),h)); [setattr(tr,'move',(lambda t,x=x,z=z,o=o:None if UP(t,B.t0+.2)<.01 else ((-(1.+.50*k_(t))+x,y,z),(0,o,0),UP(t,B.t0+.2)))) for tr,x,z,o in ((tree(S,(0,0,0),.62,0,1),-.55,-.55,20),(tree(S,(0,0,0),.45,0,2),-.62,.55,70))]
        else: H_=_house(S,(0,0,0),.95,Q,B.t0+.3); H_.move=lambda t:((1.05+.50*k_(t),y,-.1),(0,-28,0),max(.01,UP(t,B.t0+.25)))
    def paint(S_,t):
        cv=S_.cv; a and ttl(B,cv,p.o['word'],a,t,t1); z=min(g.w*.046,g.h*.075,44); x,Y=B.at((-(1.05+.5*k_(t)),1.42,.25),t); label(B,cv,p.o['a'],x,Y,z,UP(t,ta,.5),g); x,Y=B.at((1.05+.5*k_(t),1.75,0),t); label(B,cv,p.o['b'],x,Y,z,UP(t,tb,.5),g,True)
    return paint
@pic('community, a town, many customers, a family that grows, society, the market place grows','an empty island; house after house springs up, trees and little people between them',least=2.8,word=('Bulshada',20),group='shay',snd=lambda S,p,e,F:S.row('foley-wood-touch',[p.t0+.7+i*.28 for i in range(6)],db=-10.))
def xaafad(B,p):
    a,g=parts_(B,p); t1=p.T('word',.3); S,Q=B.world(g,(0,.40,0),4.9,3.2); I=island(S,Q,4.5,3.0); y=I.top; way(S,[(-2.1,.25),(-.8,.35),(.6,.1),(2.1,.30)],.42,y,'#E9B08A','#FFFFFF'); A_=[(-1.5,-.75,.95,20),(-.35,-.9,1.15,-10),(.95,-.85,.95,12),(1.75,-.5,.7,-24),(-1.55,1.05,.75,30),(.35,1.05,.80,-15),(1.6,1.0,.95,20)]; d=max(.9,min(2.4,p.end-B.t0-1.4))/len(A_)
    for i,(x,z,h,r) in enumerate(A_): H_=_house(S,(0,0,0),h*.80,Q,B.t0+.3+i*d); H_.move=grow(B.t0+.25+i*d,(x,y,z),(0,r,0),.8)
    [tree(S,(x,y,z),h,B.t0+.5+.22*i,i) for i,(x,z,h) in enumerate(((-.95,-1.2,.6),(.35,-1.2,.55),(-.65,1.15,.55),(1.0,1.25,.45),(2.0,-1.15,.6),(-2.0,.75,.45)))]; r=np.random.RandomState(4)
    for i,k in enumerate(('nin','gabadh','wiil','hooyo','oday')): x0=-1.5+.72*i; s_=1 if i%2 else -1; mv=lambda t,x0=x0,s_=s_,i=i:None if UP(t,B.t0+.9+.25*i,.5)<.02 else ((x0+s_*.11*(t-B.t0-1.),y+.02,.28+.13*((i%2)*2-1)),(0,90*s_,0),max(.02,UP(t,B.t0+.9+.25*i,.5))*(.56 if k!='wiil' else .56)); Sfolk(S,k,(0,0,0),0.,h=1.,move=mv,walk=lambda t:t*.11/.24,**(dict(a=Q.acc,b=Q.acc) if i==0 else {}))
    def paint(S_,t): a and ttl(B,S_.cv,p.o['word'],a,t,t1)
    return paint
@pic('buying and selling, a shop, customers come, business, trade, prices','a market stall with a striped roof; the seller waits, customers walk up one after another',least=2.8,word=('Ganacsi',20),label=('',18),group='shay',snd=(('word','foley-wood-touch',.0,-9.),))
def suuq(B,p):
    a,g=parts_(B,p); t1=p.T('word',.3); S,Q=B.world(g,(0,.62,0),4.3,3.0,(30,18)); I=island(S,Q,4.0,2.8); y=I.top; st=Sstall(S,(0,0,0),0.,1.75,1.45,.85,(Q.acc,'#FFF4E8'),clay('#C98B4E')); st.move=grow(B.t0+.1,(-.35,y,-.35)); C=[Q.acc,'#FFD9A8','#5F9A2E','#F2B33A']
    fr=Nest(S,(-.35,y,-.35)); [fr.put(ballm(.075,16),clay(C[(i+j)%4],.4,.4),(-.66+.22*i,.62+.0*j,-.10+.20*j)) for i in range(7) for j in range(2)]; fr.move=grow(B.t0+.35,(-.35,y,-.35)); [fr.put(ballm(.075,16),clay(C[(i)%4],.4,.4),(-.55+.22*i,.73,0)) for i in range(6)]
    person(B,S,Q,h=1.,kind='gabadh',move=lambda t:None if t<B.t0+.2 else ((-.35,y,-.95),(0,0,0),.86*max(.02,UP(t,B.t0+.2)))); E=[('nin',(.05,.55),0.),('hooyo',(-.75,.62),.5),('oday',(.80,.75),1.)]
    for k,(x,z),o in E:
        t0=B.t0+.6+o; f=lambda t,t0=t0:P(t,t0,1.7,LIN); mv=lambda t,x=x,z=z,f=f,t0=t0:None if t<t0-.3 else ((mix(x+1.7,x,f(t)),y,mix(1.1,z,f(t))),(0,-105 if f(t)<1 else mix(-105,-178,P(t,t0+1.7,.5)),0),.86*max(.02,UP(t,t0-.3,.4))); Sfolk(S,k,(0,0,0),0.,h=1.,move=mv,walk=lambda t,f=f:f(t)*4.6,**(dict(a='#FFF4E8',b='#FFF4E8') if k=='nin' else {}))
    [tree(S,(x,y,z),h,B.t0+.15,i) for i,(x,z,h) in enumerate(((1.65,-1.0,.85),(-1.7,-1.0,.7),(-1.7,1.05,.5)))]
    def paint(S_,t): cv=S_.cv; a and ttl(B,cv,p.o['word'],a,t,t1); x,Y=B.at((-.35,y+1.72,-.35),t); label(B,cv,p.o['label'],x,Y,min(g.w*.05,g.h*.08,48),UP(t,p.T('label',.6),.5),g,True)
    return paint
# ================================================================ single things
@pic('one thing that carries the sentence: a clock, money, a house, a book, a phone, a gift, love … (see THINGS)','the thing springs up on a round stone of clay, a wheel of rays turns on the ground under it',least=2.4,word=('Dib u [dhac]',22),thing=('saacad',12),group='shay',snd=(('word','foley-wood-touch',.0,-8.),))
def shay(B,p):
    a,g=parts_(B,p,'word',.24,.42); t1=p.T('word',.3); S,Q=B.world(g,(0,.62,0),2.5,2.1,(26,10),20.); nm=p.o['thing']; h=THINGS3[nm][1]; k=UPT(B.t0+.05); r=S.add(merge(*[(box(.17,.012,.85,.004).moved((math.sin(q)*1.30,.004,math.cos(q)*1.30),(0,math.degrees(q),0)),(0,0,0)) for q in np.linspace(0,2*np.pi,16,endpoint=False)]),Skin(cmix(Q.acc,'#FFE3CB',.55),rough=.9),shadow=False); r.move=lambda t:((0,0,0),(0,t*9,0),max(.01,k(t))); b=S.add(podium(.72,.17,'#FFF4E8'),clay(Q.acc),(0,0,0)); b.move=lambda t:((0,0,0),(0,0,0),max(.01,k(t))); z=1.18/max(.85,h) if h>.6 else 1.35; T_=THINGS3[nm][0](S,(0,.17,0),z,Q,t1); m0=getattr(T_,'move',None)
    def paint(S_,t): a and ttl(B,S_.cv,p.o['word'],a,t,t1,150)
    return paint
def UPT(t0,d=.8): return lambda t:UP(t,t0,d)
@pic('attention, a reminder, wake up, important, listen','a golden bell swings and rings, rings of sound go out from it',least=2.4,word=('Xusuusnow',20),group='eray',snd=(('word','foley-metal-tick',.0,-4.),))
def gambaleel(B,p):
    a,g=parts_(B,p,'word',.24,.42); t1=p.T('word',.25); S,Q=B.world(g,(0,.80,0),2.4,2.2,(16,-10),14.); b=S.add(podium(.62,.14),clay(Q.acc),(0,0,0)); f=S.add(tube(np.array([(-.62,.14,0),(-.62,1.20,0),(-.50,1.52,0),(0,1.62,0),(.50,1.52,0),(.62,1.20,0),(.62,.14,0)]),.050,14),clay('#FFF4E8')); sw=lambda t:(22*math.exp(-max(0,t-t1)*.45)*math.sin((t-t1)*7.4) if t>t1 else 2*math.sin(t*2)); n=Nest(S,(0,1.56,0)); n.move=lambda t:((0,1.56,0),(0,0,sw(t)),1.); n.put(lathe([(1e-4,-.10),(.07,-.10),(.16,-.17),(.21,-.34),(.24,-.56),(.30,-.72),(.40,-.82),(.41,-.86),(.38,-.88),(.30,-.80),(1e-4,-.72)],64),shine()); n.put(tube(np.array([(-.07,-.11,0),(-.07,-.02,0),(0,.02,0),(.07,-.02,0),(.07,-.11,0)]),.026,10),shine()); c=Nest(S,(0,0,0)); c.move=lambda t:((0,1.46,0),(0,0,sw(t-.10)*1.25),1.); c.put(rodm(.022,.70,10),shine('#C98B2E'),(0,-.72,0)); c.put(ballm(.10,24),clay(Q.acc,.35,.5),(0,-.84,0))
    def paint(S_,t):
        cv=S_.cv; a and ttl(B,cv,p.o['word'],a,t,t1,150); x,Y=B.at((0,1.0,0),t); R=min(g.w,g.h)*.24
        for s_ in (-1,1):
            for j in range(3): u=((t-t1)*.9+j/3.)%1.; al=math.sin(math.pi*u)*P(t,t1,.2)*math.exp(-max(0,t-t1-2.4)*.8); r=R*(1.10+.65*u); al>.02 and cv.drawArc(skia.Rect.MakeLTRB(x-r,Y-r,x+r,Y+r),-26 if s_>0 else 154,52,False,stroke(B.T.warm,mix(16,7,u),al))
    return paint
@pic('two that are not the same, one is not the other, a mistake people make','on bright orange: two things and between them the clay sign ≠; one gets a tick, the other a cross',least=2.7,a=('Dib u dhac',16),b=('Dhammaad',16),a_thing=('waqti',12),b_thing=('quful',12),same=('no',3),group='kala',snd=(('a','foley-wood-touch',.0,-8.),('b','foley-wood-touch',.0,-8.)))
def maaha(B,p):
    A=B.A; ta,tb=p.T('a',.2),p.T('b',.6); up=A.h>A.w*1.05; c=[(-1.25,0,0),(1.25,0,0)] if not up else [(-.0,0,-1.45),(.0,0,1.35)]; S,Q=B.world(A,(0,.50,0),4.3 if not up else 2.3,2.3 if not up else 3.5,(12,-4),20. if not up else 36.); st=clay('#FFF4E8')
    for i,(x,nm,t0) in enumerate(((c[0],p.o['a_thing'],ta),(c[1],p.o['b_thing'],tb))): b=S.add(podium(.62,.15),st,x); b.move=grow(B.t0+.05+.1*i,x); h=THINGS3[nm][1]; THINGS3[nm][0](S,(x[0],.15,x[2]),1.0/max(.85,h),Q,t0)
    n=Nest(S,(0,.55,0)); cp=lambda l,r:merge((tube(np.array([(-l,0,0),(l,0,0)]),r,18),(0,0,0)),(ballm(r,18),(-l,0,0)),(ballm(r,18),(l,0,0))); n.put(cp(.24,.062),st,(0,.13,0)); n.put(cp(.24,.062),st,(0,-.13,0)); no=p.o['same'].lower() not in('haa','yes','ha'); no and n.put(cp(.34,.062),clay('#FFE3CB'),(0,0,.05),(0,0,62)); n.move=lambda t:None if UP(t,(ta+tb)/2)<.02 else ((0,.72 if not up else .34,0 if not up else -.12),(-8 if not up else -30,0,0),UP(t,(ta+tb)/2)*(1.15 if not up else .95))
    def paint(S_,t):
        cv=S_.cv; z=min(A.w*.05,A.h*.075,52)
        for i,(x,w,t0) in enumerate(((c[0],p.o['a'],ta),(c[1],p.o['b'],tb))):
            X,Y=B.at((x[0],-.10,x[2]+.70),t); label(B,cv,w,X,Y+z*.2,z*1.1,UP(t,t0,.5),None,False,A.w*.30); X,Y=B.at((x[0]+.55,1.18,x[2]),t); k=UP(t,t0+.45,.45); r=z*.75; ok=i==0 or not no
            if k>.01: cv.save(); cv.translate(X,Y); cv.scale(k,k); soft_(cv,crc_(0,0,r),8,12,.25); cv.drawCircle(0,0,r,fill('#FFFFFF' if ok else '#D92B20')); cv.drawPath(poly([(-r*.42,0),(-r*.1,r*.34),(r*.46,-r*.32)]) if ok else (lambda q:(q.moveTo(-r*.34,-r*.34),q.lineTo(r*.34,r*.34),q.moveTo(r*.34,-r*.34),q.lineTo(-r*.34,r*.34),q)[-1])(skia.Path()),stroke('#2E9E4F' if ok else '#FFFFFF',r*.24)); cv.restore()
    return paint
def crc_(x,y,r): q=skia.Path(); q.addCircle(x,y,r); return q
@pic('stop it, forbidden, this does not work, cancelled, a plan that failed','a thing stands there; a large red cross of clay falls on it and squeezes it flat',least=2.4,word=('Ha [samayn]',20),thing=('taleefan',12),group='eray',snd=(('word','stone-touch',.10,-4.),))
def burburi(B,p):
    a,g=parts_(B,p,'word',.24,.42); t1=p.T('word',.4); S,Q=B.world(g,(0,.62,0),2.5,2.1,(14,0),16.); b=S.add(podium(.78,.16),clay(Q.acc),(0,0,0)); nm=p.o['thing']; h=THINGS3[nm][1]; THINGS3[nm][0](S,(0,.16,0),1.05/max(.85,h),Q,B.t0+.3); red=clay('#B01C14',.35,.5); cp=lambda l,r:merge((tube(np.array([(-l,0,0),(l,0,0)]),r,22),(0,0,0)),(ballm(r,22),(-l,0,0)),(ballm(r,22),(l,0,0))); n=Nest(S,(0,0,0)); n.put(cp(.62,.125),red,(0,0,0),(0,0,47)); n.put(cp(.62,.125),red,(0,0,.02),(0,0,-47))
    def mv(t): k=clamp((t-t1+.18)/.30); return None if k<=0 else ((0,.74+.05*math.sin(max(0,t-t1-.12)*26)*math.exp(-max(0,t-t1-.12)*7),mix(3.6,.55,k*k)),(-10,(1-k)*60,(1-k)*-70),mix(1.7,1.,k))
    n.move=mv
    def paint(S_,t):
        cv=S_.cv; a and ttl(B,cv,p.o['word'],a,t,t1,150); x,Y=B.at((0,.74,.5),t); u=(t-t1-.10)/.7; 0<u<1 and [cv.drawCircle(x,Y,min(g.w,g.h)*(.26+.30*u+.08*j),stroke('#DE2A22',10*(1-u)+1,.55*(1-u))) for j in range(2)]
    return paint
@pic('growing, patience, investing, learning: what you give today becomes large','a plant grows out of a pot of clay, leaf after leaf, until it stands high',least=2.6,word=('Koritaan',20),label=('',24),group='eray',snd=lambda S,p,e,F:S.air(e.get('word',p.t0+1.)-.2,e.get('word',p.t0+1.)+1.6,db=-14.))
def koritaan(B,p):
    a,g=parts_(B,p,'word',.22,.40); t1=p.T('word',.3); S,Q=B.world(g,(0,.98,0),2.5,2.35,(30,0),16.); S.add(podium(.85,.14),clay('#FFF4E8'),(0,0,0)); pt=Splant(S,(0,.14,0),0.,1.75,lambda t:.05+.95*P(t,max(B.t0+.2,t1-.5),2.0,EASY),pot=Q.acc,leaf='#5FA62E',n=17,big=1.05)
    [S.add(ballm(.05+.02*(i%3),16),clay(('#EDBE96',Q.acc,'#5F9A2E')[i%3]),(1.0*math.cos(i*1.05+.4),.05,1.0*math.sin(i*1.05+.4))) for i in range(6)]
    def paint(S_,t): cv=S_.cv; a and ttl(B,cv,p.o['word'],a,t,t1,150); p.o['label'] and label(B,cv,p.o['label'],g.cx,g.y1-46,min(48,g.h*.07),UP(t,p.T('label',.7),.5),g)
    return paint
@pic('saving money, a sum that grows, gathering little by little, a budget','coins fall into a jar of glass and fill it; the number above counts up',least=2.7,number=('$500',9),label=('kayd',18),group='tiro',snd=lambda S,p,e,F:S.row('foley-metal-tick',[e.get('number',p.t0+1.)-.5+i*.17 for i in range(7)],db=-10.))
def kaydi(B,p):
    A=B.A; b,g=A.cut(.42,.02,True) if A.wide else A.cut(.27,.0,False); t1=p.T('number',.35); S,Q=B.world(g,(0,.62,0),2.4,2.05,(22,4),17.); S.add(podium(.75,.12),clay(Q.acc),(0,0,0)); from studio.room import Sjar,glass,coin3; lv=lambda t:.10+.68*P(t,t1-.4,1.7,EASY); h=1.12; r=.42; gl=S.add(lathe([(r*.96,.0),(r,.03),(r,.90*h),(r*.96,.94*h)],64),glass('#A9CDD6',.30),(0,.12,0)); Rc=np.random.RandomState(9); cn=coin3(.115)
    for j_ in range(70):
        ly=j_//5; a_=j_*2.4+Rc.rand(); q_=.24*(.35+.65*Rc.rand()) if j_%5 else .03; y_=.14+.052*ly; S.add(cn,shine(),move=lambda t,q_=q_,a_=a_,y_=y_,j_=j_,o=(Rc.uniform(-16,16),Rc.uniform(0,360),Rc.uniform(-16,16)):None if lv(t)<.10+.68*j_/70. and j_>9 else ((q_*math.cos(a_),y_,q_*math.sin(a_)),o,1.))
    S.add(lathe([(r*.93,.93*h),(r*1.03,.93*h),(r*1.05,.965*h),(r*1.03,1.0*h),(r*.93,1.0*h),(r*.93,.93*h)],56),clay('#FFF4E8'),(0,.12,0)); R=np.random.RandomState(3); C=[(R.uniform(-.17,.17),R.uniform(-.17,.17),R.uniform(0,360)) for _ in range(12)]
    for i,(x,z,o) in enumerate(C):
        def mv(t,i=i,x=x,z=z,o=o): u=(t-(t1-.75)-i*.16)/.55; return None if u<=0 or u>=1 else ((x,mix(2.35,.12+h*(.12+.70*lv(t)),u*u),z),(o+u*420,o,u*200),1.)
        S.add(coin3(.10),shine(),move=mv)
    [S.add(coin3(.13),shine(),(x,.0+.022*j,z)) for x,z,m in ((1.05,.25,4),(.90,.62,2),(-1.0,.45,5)) for j in range(m)]
    def paint(S_,t): cv=S_.cv; z=min(b.h*(.60 if not A.wide else .30),b.w*.36); q=count_(p.o['number'],P(t,t1-.5,1.7,EASY)); zz=fit(p.o['number'],OF,z,b.w); y=b.cy+(0 if A.wide else zz*.10); put_(cv,q,OF,zz,b.cx if not A.wide else b.x,y,B.T.ink,'c' if not A.wide else 'l',P(t,B.t0+.2,.4)); p.o['label'] and put_(cv,p.o['label'],OS,fit(p.o['label'],OS,zz*.40,b.w),b.cx if not A.wide else b.x,y+zz*.50,B.T.acc,'c' if not A.wide else 'l',P(t,p.T('label',.6),.5))
    return paint
@pic('weighing one against the other, balance, justice, what is worth more','scales of clay: first level, then the side that counts goes down; a word on each side',least=2.7,a=('Raaxo',14),b=('Mustaqbal',14),group='kala',snd=(('b','foley-metal-tick',.0,-8.),))
def miisaan(B,p):
    A=B.A; ta,tb=p.T('a',.2),p.T('b',.6); S,Q=B.world(A,(0,.92,0),3.0,2.6,(8,-6),12.); S.add(podium(.95,.14),clay(Q.acc),(0,0,0)); tl=lambda t:-8*P(t,ta,1.1,SOFT)+24*P(t,tb,1.4,bez(.3,1.3,.5,1.)); sc=Sscales(S,(0,.14,0),0.,1.72,tilt=tl,skin=shine('#C98B2E'))
    for s_,t0,rr_,c in ((-1,ta,.13,'#5F9A2E'),(1,tb,.21,Q.acc)): S.add(ballm(rr_,30),clay(c),move=lambda t,s_=s_,t0=t0,rr_=rr_:None if t<t0-.4 else ((lambda q:(q[0],q[1]+rr_-.01+(1-fall_(t,t0-.4,.5))*1.6,q[2]))(sc.pan(s_,t)),(0,0,0),1.))
    def paint(S_,t):
        cv=S_.cv; z=min(A.w*.058,A.h*.075,60)
        for s_,w,t0,dk in ((-1,p.o['a'],ta,False),(1,p.o['b'],tb,True)): X,Y=B.at(sc.pan(s_,t)-np.array([0,.30,-.1]),t); label(B,cv,w,X,Y,z,UP(t,t0,.5),None,dk)
    return paint
# ================================================================ what follows from what
@pic('one thing leads to the next, cause and effect, a small beginning with a large end','stones of clay in a long curve; the first is pushed and all fall, the last one is large',least=2.8,a=('Tallaabo yar',18),b=('Natiijo weyn',18),group='go',snd=lambda S,p,e,F:S.row('foley-wood-touch',[e.get('a',p.t0+1.)+.1+i*.12 for i in range(12)],db=-11.))
def silsilad(B,p):
    A=B.A; ta,tb=p.T('a',.2),p.T('b',.7); S,Q=B.world(A,(.1,.40,.1),4.3,2.5,(30,16),30.); n=13; q=curve([(-1.75,.75),(-1.1,-.50),(-.1,-.60),(.50,.30),(1.45,.55)],200); P0=[along(q,i/(n-1))[:2] for i in range(n)]; st=clamp((tb-ta-.2)/n,.075,.14)
    for i in range(n): S.add(rodm(.24,.03,30,.008),clay('#FFE3CB'),(P0[i][0],0,P0[i][1])) if i%2 else None
    for i in range(n):
        x,z,_=along(q,i/(n-1)); a=along(q,min(1,i/(n-1)+.01))[2]; ya=90-a; s=.62+.55*(i/(n-1))**1.6; w,h,d=.44*s,.80*s,.12; end=90. if i==n-1 else 68.; sk=clay(Q.acc if i==n-1 else cmix('#FFF4E8',Q.acc,.75*(i/(n-1))))
        def mv(t,x=x,z=z,ya=ya,i=i,end=end): u=clamp((t-ta-.10-i*st)/(.36 if i<n-1 else .5)); r=math.radians(ya); return (x+math.sin(r)*.05,.03,z+math.cos(r)*.05),(end*u*u,ya,0),1.
        S.add(merge((box(w,h,d,.03),(0,0,-d/2))),sk,move=mv)
    fg=Nest(S,(0,0,0)); fg.put(ballm(.13,24),clay('#B01C14',.35,.5)); a0=along(q,0.); fg.move=lambda t:None if t<ta-.55 or t>ta+1.2 else ((a0[0]-1.0*(1-smooth((t-ta+.55)/.65))-.16,.34,a0[1]+.55*(1-smooth((t-ta+.55)/.65))+.12),(0,0,0),max(.01,1-P(t,ta+.6,.4)))
    def paint(S_,t): cv=S_.cv; z=min(A.w*.052,A.h*.07,50); X,Y=B.at((-1.9,.95,.75),t); label(B,cv,p.o['a'],X,Y,z,UP(t,ta,.5)); X,Y=B.at((1.75,1.05,.55),t); label(B,cv,p.o['b'],X,Y,z*1.15,UP(t,tb,.5),None,True)
    return paint
@pic('foundations, building something, what must come first, parts that carry each other','blocks of clay fall one on another, each with its word; the topmost carries a flag',least=2.9,items=(['Qorshe','Dadaal','Joogtayn'],(14,3,5)),word=('',22),group='liis',snd=(('items','stone-touch',.05,-7.),))
def dhismo(B,p):
    a,g=parts_(B,p); T_=p.Ts('items',.10,.80); n=len(T_); h=.46; S,Q=B.world(g,(0,.14+h*n*.5+.15,0),2.9 if not B.A.wide else 3.6,.14+h*n+1.0,(24,8),18.); S.add(podium(1.15,.14),clay('#FFF4E8'),(0,0,0)); c=[Q.acc,'#EDBE96','#FFF4E8','#D98A4C',Q.acc]
    for i in range(n):
        w=1.75-.16*i; y=.14+h*i
        def mv(t,i=i,y=y): u=t-(T_[i]-.38); return None if u<=0 else ((0,mix(y+2.6,y,fall_(t,T_[i]-.38,.5)),0),(0,(i%2*2-1)*4+(1-min(1,u/.4))*30,0),1.)
        S.add(box(w,h*.97,1.05-.08*i,.09),clay(c[i%5]),move=mv)
    f=flagpole(S,Q,(0,.14+h*n,0),.72,T_[-1]+.35)
    def paint(S_,t):
        cv=S_.cv; a and ttl(B,cv,p.o['word'],a,t,p.T('word',.05)); z=min(g.w*.055,g.h*.068,52)
        for i in range(n): X,Y=B.at((0,.14+h*(i+.5),.53-.04*i),t); k=UP(t,T_[i]+.02,.45); w=p.o['items'][i]; bw_=(1.75-.16*i)*.40; zz=fit(w,OF,z*1.15,B.at((bw_,.14+h*(i+.5),.53-.04*i),t)[0]-B.at((-bw_,.14+h*(i+.5),.53-.04*i),t)[0]); zz=min(zz,abs(B.at((0,.14+h*(i+.9),.5),t)[1]-B.at((0,.14+h*(i+.1),.5),t)[1])*.72); lt_=c[i%5] in('#FFF4E8','#EDBE96'); k>.01 and (cv.save(),cv.translate(X,Y),cv.scale(k,k),put_(cv,w,OF,zz,0,zz*.35,B.T.ink if lt_ else '#FFFFFF'),cv.restore())
    return paint
@pic('a chance, something hidden with great value, a prize, a surprise','a chest opens, warm light comes out and golden stars rise from it',least=2.6,word=('Fursad',20),label=('',24),group='shay',snd=(('word','foley-wood-touch',-.1,-6.),))
def fursad(B,p):
    a,g=parts_(B,p,'word',.23,.40); t1=p.T('word',.35); S,Q=B.world(g,(0,.80,0),2.7,2.25,(24,6),20.); I=S.add(podium(1.05,.14),clay('#FFF4E8'),(0,0,0)); Schest(S,(0,.14,0),0.,1.35,open=lambda t:P(t,t1-.25,1.1,bez(.3,1.2,.5,1.)),skin=clay(Q.acc),band=shine()); R=np.random.RandomState(8)
    for i in range(7):
        q=(R.uniform(-.75,.75),R.uniform(1.25,1.95),R.uniform(-.2,.3)); m=puff(poly([(100*(1 if j%2==0 else .48)*math.sin(j*math.pi/5),-100*(1 if j%2==0 else .48)*math.cos(j*math.pi/5)) for j in range(10)],True),.0011,.055)
        def mv(t,i=i,q=q): k=P(t,t1+.05+.07*i,1.0,POP); return None if k<=.01 else ((q[0]*k,mix(.55,q[1],k)+.04*math.sin(t*1.6+i),q[2]*k+.1),(0,t*70+i*50,8*math.sin(t+i)),.35+.75*min(1,k))
        S.add(m,shine(),move=mv)
    def paint(S_,t): cv=S_.cv; a and ttl(B,cv,p.o['word'],a,t,t1,150); p.o['label'] and label(B,cv,p.o['label'],g.cx,g.y1-46,min(48,g.h*.07),UP(t,p.T('label',.7),.5),g)
    return paint
@pic('he says something himself that counts: his promise, his advice, his opinion (only with the speaker)','he is large in the picture on a thick orange edge; large black letters above him, one word on an orange stroke',least=2.6,word=('ka [bilow] halkan',28),group='isaga',him=True,lay=('weyn',),layw=('weyn',),snd=(('word','foley-wood-touch',.0,-10.),))
def isaga(B,p):
    t1=p.T('word',.3); return lambda S,t:ttl(B,S.cv,p.o['word'],B.A,t,t1,190,'c' if B.tall else 'l')
