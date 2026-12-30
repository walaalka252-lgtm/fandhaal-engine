# worlds.py - three ways to look at a story: a model on a table (macro lens, dark room, one lamp), a whole town through a tilted lens, and one impossible big thing in an ordinary place.
# People stay as they are everywhere; the world round them, the size of things, the light and the lens are what changes.   See references/worlds.md
import numpy as np, cv2, ctypes as CT
from shape import *; from sets import put, add; import stuff as SF, props as PR, sets as ST, things as TH
from stuff import tn,rgb,pic,mixc,relief,wb,B,LIB,CC
from scene import light, rotX,rotY,rotZ
nv=lambda v: np.asarray(v,float)/np.linalg.norm(v)
ez=lambda u: (lambda u: u*u*(3-2*u))(min(1.,max(0.,u))); L3=lambda a,b,w: np.asarray(a,float)*(1-w)+np.asarray(b,float)*w
# ---------------------------------------------------------------- stuffs of models: cast metal, chipped enamel, plywood, card
def cast(col=(150,150,150),dark=.45,n=1024,seed=0,pits=.5):   # poured metal: soft dents, dark in the low places, rubbed bright on the high ones
    a=tn(n,300,5,seed+1); b=tn(n,46,4,seed+2); f=tn(n,7,2,seed+3); h=b*3.+a*4.; k=np.clip((b-.38)*3.2,0,1); o=rgb(col)*(dark+(1.05-dark)*k)[...,None]*(.86+.30*(a-.3)+.10*(f-.5))[...,None]; p=np.clip((tn(n,16,2,seed+5)-.80)*9,0,1)*pits; return dict(c=pic(o*(1-.5*p)[...,None]),n=relief(wb(h-p*3,1.4),.55),r=np.clip(.62-.30*k+.25*(f-.5)+.3*p,0,1),size=1.6)
def ironrust(n=1024,seed=0): a=tn(n,340,6,seed+1); b=tn(n,30,4,seed+2); m=np.clip((a-.47)*7,0,1); o=mixc(rgb((96,92,88))*(.6+.7*b)[...,None],rgb((150,78,42))*(.55+.8*b)[...,None],m); return dict(c=pic(o),n=relief(wb(b*4*m+a*2,.9),.7),r=np.clip(.45+.5*m,0,1),size=1.6)
def enamel(col=(60,110,70),n=1024,seed=0,chips=.5,under=(150,84,58)):   # thick model paint; chips let the ground colour through
    a=tn(n,260,5,seed+1); b=tn(n,22,3,seed+2); f=tn(n,90,3,seed+4); q=a*.55+b*.45; t=.735-.11*chips; m=np.clip((q-t)*26,0,1); rim=np.clip((q-t+.018)*26,0,1)-m; o=rgb(col)*(.93+.14*(f-.5))[...,None]; o=mixc(o*(1+.35*rim)[...,None],rgb(under)*(.6+.6*b)[...,None],m); return dict(c=pic(o),n=relief(wb(-m*3.2+f*.8,.8),.55),r=np.clip(.34+.5*m+.1*(f-.5),0,1),size=2.2)
def plyedge(n=512,seed=0): x,y=SF.grid(n); k=np.floor(y*10).astype(int); r=SF._r(seed); f=tn(n,60,3,seed+1,(3,.1)); o=mixc(rgb((196,154,104)),rgb((132,88,54)),(k%2)*.8)*(.8+.35*f)[...,None]; o=o*(1-.5*np.exp(-(np.abs(y*10-np.round(y*10))*n/10/1.5)**2))[...,None]; return dict(c=pic(o),n=relief(f*2,.4),r=.8,size=.9)
def bigwood(kind='walnut',n=2048,seed=0,boards=5): d=SF.wood(kind,n,seed,boards); f=tn(n,9,2,seed+8); d['c']=pic(d['c'].astype(np.float32)*(.92+.16*f)[...,None]); d['size']=17.; return d   # a table top seen by somebody as small as a pin
_c=dict(pewter=((186,184,180),.42),lead=((120,122,126),.45),iron=((94,92,92),.45),bronze=((168,112,66),.40),brass_cast=((206,158,82),.42),gold_cast=((226,176,88),.50),copper_cast=((196,116,76),.42),silver_cast=((216,214,208),.50))
for i,(k,(c,d)) in enumerate(_c.items()): LIB[k]=B(cast,dict(col=c,dark=d,seed=20+i),rough=.34,f0=.55,flags=1)
def smallsea(n=1024,seed=0,col=(24,132,142)): a=tn(n,300,5,seed+1); w=tn(n,60,4,seed+2,(2.2,.6)); f=tn(n,16,3,seed+3,(2.4,.7)); o=rgb(col)*(.62+.5*a+.35*(w-.4))[...,None]; k=np.clip((f*.6+w*.5-.66)*7,0,1); return dict(c=pic(mixc(o,rgb((190,226,222)),k*.75)),n=relief(wb(w*8+f*3,1.),.6),r=.35+.2*f,size=46.)
LIB['smallsea']=B(smallsea,rough=.3,f0=.04,flags=0); LIB['iron_rusty']=B(ironrust,rough=.72,f0=.06); LIB['plywood']=B(plyedge,rough=.85); [LIB.__setitem__('table_'+k,B(bigwood,dict(kind=k,seed=i+3),rough=.40,f0=.045,coat=.5,crough=.24,flags=1)) for i,k in enumerate(('walnut','oak','mahogany','teak','grey','ebony'))]
_look=SF.look
def look(name):   # enamel:green, enamel:176-40-30,.8 (chips), card:red, toy:blue
    if name in LIB: return _look(name)
    k,_,c=name.partition(':')
    if k in ('enamel','card','toy') and c:
        p=c.split(','); q=CC[p[0]] if p[0] in CC else tuple(float(v) for v in p[0].split('-')); sd=SF.zlib.crc32(name.encode())%97
        if k=='enamel': return (enamel,dict(col=q,chips=float(p[1]) if len(p)>1 else .45,seed=sd),dict(rough=.36,f0=.045,coat=.7,crough=.16,flags=1))
        if k=='card': return (SF.concrete,dict(col=q,seed=5),dict(rough=.92,f0=.03,size=1.2))
        return (None,dict(col=q),dict(rough=.42,f0=.045,coat=.35,crough=.30))
    return _look(name)
SF.look=look
AIRS=dict(
 table=dict(kw=dict(sky=((.052,.049,.046),(.036,.030,.026),(.020,.014,.010)),fog=((.014,.010,.008),(.008,.007,.006)),fogDen=.0035,fogK=0.,fogY0=0.,fogMax=.95,sunTint=(0,0,0),volDen=.0040,volK=.02,volY0=0.,volG=.6,volMax=60.,volTint=(1.,.90,.76),cloud=0.,cloudScale=.4,sunGlow=0.,skyDirn=0.,shipR=0.),room=1,gr=dict(ev=1.35,con=1.24,sat=1.06,vig=.40,mist=.16)),
 table_cold=dict(kw=dict(sky=((.036,.044,.054),(.026,.031,.037),(.012,.013,.015)),fog=((.008,.011,.014),(.005,.007,.009)),fogDen=.0035,fogK=0.,fogY0=0.,fogMax=.95,sunTint=(0,0,0),volDen=.0045,volK=.02,volY0=0.,volG=.6,volMax=60.,volTint=(.86,.94,1.),cloud=0.,cloudScale=.4,sunGlow=0.,skyDirn=0.,shipR=0.),room=1,gr=dict(ev=1.4,con=1.26,sat=.98,vig=.44,mist=.16)),
 model=dict(kw=dict(sky=((.62,.70,.80),(.60,.62,.62),(.26,.25,.23)),fog=((.60,.66,.72),(.4,.5,.6)),fogDen=0.,fogK=0.,fogY0=0.,fogMax=.5,sunTint=(.1,.1,.08),volDen=0.,volK=0.,volY0=0.,volG=.6,volMax=60.,cloud=0.,cloudScale=.4,sunGlow=0.,skyDirn=.2,shipR=0.),sun=(-.50,.74,.40),col=(4.4,4.0,3.4),soft=.05,gr=dict(ev=.92,con=1.24,sat=1.34,vig=.16,mist=.06)),
 model_gold=dict(kw=dict(sky=((.40,.46,.56),(.46,.42,.38),(.20,.16,.12)),fog=((.6,.5,.4),(.3,.35,.4)),fogDen=0.,fogK=0.,fogY0=0.,fogMax=.5,sunTint=(.4,.26,.12),volDen=0.,volK=0.,volY0=0.,volG=.6,volMax=60.,cloud=0.,cloudScale=.4,sunGlow=0.,skyDirn=.2,shipR=0.),sun=(-.74,.42,.34),col=(5.0,3.6,2.1),soft=.05,gr=dict(ev=.98,con=1.26,sat=1.28,vig=.20,mist=.10)),
 model_night=dict(kw=dict(sky=((.030,.040,.066),(.034,.040,.058),(.010,.010,.013)),fog=((.03,.03,.05),(.01,.015,.03)),fogDen=0.,fogK=0.,fogY0=0.,fogMax=.5,sunTint=(0,0,0),volDen=0.,volK=0.,volY0=0.,volG=.6,volMax=60.,cloud=0.,cloudScale=.4,sunGlow=0.,skyDirn=0.,shipR=0.),sun=(-.46,.66,.42),col=(.22,.30,.44),soft=.05,gr=dict(ev=1.5,con=1.26,sat=1.30,vig=.24,mist=.24,thr=.6,bloom=.30)))
def lensblur(im,dep,c,T=1,rmax=30.):   # c: size of the blur in pixels at every place, minus = nearer than the sharp place
    import base; K=rmax*4.; d=1/np.clip(1-c/K,.02,60).astype(np.float32); H,W=dep.shape; im=np.ascontiguousarray(im,np.float32); d=np.ascontiguousarray(d,np.float32); o=np.empty_like(im); p=lambda a:a.ctypes.data_as(CT.c_void_p); base._LD2.dof2(W,H,p(im),p(d),p(o),CT.c_float(K/(H*.5)),CT.c_float(1.),CT.c_float(1.),CT.c_float(rmax),T); return o
# ---------------------------------------------------------------- things of a table, seen by the small ones: 1 metre here = 3 cm on the table
def disc(g,x,z,r=.62,h=.12,mat='walnut',y=0.): g.lathe([[0,0],[r*.94,0],[r,h*.18],[r,h*.42],[r*.95,h*.52],[r*.95,h*.72],[r*.91,h],[0,h]],mat,(x,y,z),52,cap=False); return y+h   # a turned wooden foot; gives back its height
def pin(g,x,z,mat='gloss:176-24-20',h=1.15,y=0.,tilt=(.10,.16),r=.17): R=rotX(tilt[0])@rotZ(tilt[1]); a=np.linspace(-np.pi/2,np.pi/2,22); g.lathe([[r*np.cos(t)+1e-5,h+r*np.sin(t)] for t in a],mat,(x,y,z),36,R,cap=False); g.lathe([[.002,-.05],[.020,.12],[.020,h]],'steel_brushed',(x,y,z),12,R); return np.array([x,y,z])+R@np.array([0,h-r*.95,0])
def thread(g,a,b,mat='plain:red',r=.022,sag=.05): a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); t=np.linspace(0,1,int(30+12*L))[:,None]; P=a+(b-a)*t; P[:,1]-=sag*L*np.sin(np.pi*t[:,0])*.5; g.tube(P,r,mat,10); [g.tube([p+r*1.4*np.array([np.cos(q)*1.6,(k/24-.5)*.9,np.sin(q)*1.6]) for k,q in enumerate(np.linspace(0,4*np.pi,24))],r,mat,8) for p in (a,b)]
def pencil(g,x,z,ry=0.,L=5.6,mat='enamel:mustard,.3',y=0.,r=.125): P=Loc(g,(x,y+r*.92,z),ry); R=rotZ(-np.pi/2); P.lathe([[0,0],[r,.0],[r,L*.80],[r*.97,L*.805]],mat,(-L/2,0,0),6,R,smooth=False); P.lathe([[r*.97,L*.80],[r*.26,L*.955]],'pine',(-L/2,0,0),24,R,cap=False); P.lathe([[r*.26,L*.955],[.012,L]],'plastic:charcoal',(-L/2,0,0),16,R,cap=False); P.lathe([[r*1.03,-.28],[r*1.06,-.2],[r*1.03,.04]],'brass_brushed',(-L/2,0,0),24,R,cap=False); P.lathe([[0,-.62],[r*.8,-.60],[r*.96,-.50],[r*.96,-.26]],'paint:pink',(-L/2,0,0),24,R,cap=False)
def coin(g,x,z,r=.42,mat='brass_cast',y=0.,lean=None): R=np.eye(3) if lean is None else rotZ(lean); g.lathe([[0,.045],[r*.80,.045],[r*.86,.075],[r*.97,.075],[r,.055],[r,.012],[r*.97,0],[0,0]],mat,(x,y,z),48,R,cap=False); return y+.075
def ring(g,x,z,r=.34,w=.12,mat='gold_cast',y=0.,flat=True): t=np.linspace(0,2*np.pi,61); g.tube([(x+r*np.cos(a),y+w*.5,z+r*np.sin(a)) for a in t] if flat else [(x+r*np.cos(a),y+r+w*.5+r*np.sin(a),z) for a in t],w*.5,mat,14)
def casing(g,x,z,ry=0.,L=1.5,r=.17,mat='brass_cast',y=0.,stand=False): R=np.eye(3) if stand else rotY(ry)@rotZ(-np.pi/2); g.lathe([[0,.02],[r*.9,.0],[r*1.06,.02],[r*1.06,.06],[r*.9,.09],[r,.13],[r*.97,L*.72],[r*.72,L*.80],[r*.70,L],[r*.60,L],[r*.60,L*.5]],mat,(x,y+(0 if stand else r*1.02),z),36,R,cap=False)   # an empty case
def wedge(g,x,z,w,h,ry=0.,y=0.,mat='card:cream',pic=None): L=Loc(g,(x,y,z),ry); m=mat if pic is None else TH.picmat(g,pic,rough=.85); L.quad((-w/2,.03,0),(w/2,.03,0),(w/2,h*.94,-h*.34),(-w/2,h*.94,-h*.34),m); L.quad((w/2,.03,-h*.68),(-w/2,.03,-h*.68),(-w/2,h*.94,-h*.34),(w/2,h*.94,-h*.34),mat)   # a folded card that stands
def paper(g,x,z,w=6.,d=8.5,ry=0.,pic=None,mat='card:cream',y=.0,curl=.35,fold=(),seed=0,n=60):   # a sheet as big as a room for the small ones; pic: a picture (array)
    r=np.random.default_rng(seed); u,v=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,n)); k=lambda a,b: np.clip(1-np.hypot((u-a)*w,(v-b)*d)/(.42*min(w,d)),0,1)**2; h=.02+curl*(r.uniform(.2,1)*k(0,0)+r.uniform(.2,1)*k(1,0)+r.uniform(.2,.8)*k(1,1)+r.uniform(.2,.8)*k(0,1))+.03*(np.sin(u*5+r.uniform(0,6))*np.sin(v*4+r.uniform(0,6))+1)
    for ax,f in fold: q=np.abs((u if ax=='x' else v)-f)*(w if ax=='x' else d); h=h+.10*np.exp(-(q/.55))*(1 if r.random()<.6 else -.12)
    a,b=np.cos(ry),np.sin(ry); X=(u-.5)*w; Z=(v-.5)*d; P=np.stack([x+a*X+b*Z,y+h,z-b*X+a*Z],-1); m=mat if pic is None else TH.picmat(g,np.ascontiguousarray(pic),rough=.88,f0=.03); g.grid(P,m,uv=np.stack([u,1-v],-1) if pic is not None else None); Q=P.copy(); Q[...,1]-=.035
    for e,f in ((P[0],Q[0]),(P[-1],Q[-1]),(P[:,0],Q[:,0]),(P[:,-1],Q[:,-1])): g.grid(np.stack([e,f]),'card:cream')
    return lambda p,q: np.array([x+a*(p-.5)*w+b*(q-.5)*d,y+float(h[int(np.clip(q*(n-1),0,n-1)),int(np.clip(p*(n-1),0,n-1))]),z-b*(p-.5)*w+a*(q-.5)*d])   # place on the sheet (0..1 from the left, 0..1 from the back)
def cotton(s,p,r=1.2,n=9,col=(.62,.56,.50),dens=1.1,seed=0,fire=None):   # smoke of cotton wool, as model makers do it: it stands still
    q=np.random.default_rng(seed); C=[]
    for i in range(n): a=i/n; o=np.array([q.uniform(-1,1)*(.35+.6*a),a*1.8+q.uniform(-.1,.2),q.uniform(-1,1)*(.35+.5*a)])*r; C.append((tuple(np.array(p,float)+o),float(r*(.42+.40*a)*q.uniform(.8,1.2)),dens*(1-.55*a),float(q.uniform(0,90)),tuple(np.array(fire if fire is not None and a<.25 else col)*q.uniform(.86,1.1)),.0))
    s.puffs.append(lambda i: C)
def tableprop(g,name,x,z,ry=0.,k=1.,y=0.,seed=1):   # compass magnifier ruler books coins key candle cup hourglass glasses rope opener stampblock envelope, in the size that fits the small people
    M=g.m
    if 'pbrass' not in M.n:
        PR.mats(M); [M.n.pop(a,None) for a in ('pbrass','psteel','pwood','pblack','pivory','pcover','pcover2','pcover3','pcup')]; M.lazy=getattr(M,'lazy',{}); M.lazy.update(pbrass=('brass_cast',None),psteel=('silver_cast',None),pwood=('mahogany_gloss',None),pblack=('gloss:black',None),pivory=('card:cream',None),pcover=('leather:104-30-26',None),pcover2=('leather:34-52-44',None),pcover3=('leather:44-44-70',None),pcup=('gloss:cream',None))
    G=Geo(M); f=PR.PROPS[name][0] if name in PR.PROPS else getattr(PR,name); f(G,(0,0,0),0.,np.random.default_rng(seed)); add(g,put(G.pack(),(x,y,z),ry,s=k))
# ---------------------------------------------------------------- a small town for the tilted lens
def _walker(M,top,low,head,skirt=True):
    G=Geo(M); G.lathe([[.0,0],[.24 if skirt else .13,.0],[.20 if skirt else .15,.55],[.17,.95]],low,(0,0,0),9,cap=False); G.lathe([[.17,.92],[.235,1.30],[.20,1.46],[.06,1.52]],top,(0,0,0),9,cap=False); a=np.linspace(-np.pi/2,np.pi/2,6); G.lathe([[.125*np.cos(t)+1e-4,1.64+.15*np.sin(t)] for t in a],head,(0,0,0),9,cap=False); return G.pack()
COL='red orange mustard yellow green teal blue sky violet pink white cream'.split()
def walkers(M,n=10,seed=0):   # little people in many colours: robes, headscarves, shirts
    r=np.random.default_rng(seed); M.make('wskin','toy:104-66-44') if 'wskin' not in M.n else 0; o=[]
    for i in range(n): c=f'toy:{COL[int(r.integers(len(COL)))]}'; d=f'toy:{COL[int(r.integers(len(COL)))]}'; w=r.random()<.5; o.append(_walker(M,c,c if w else d,c if w else 'wskin',w or r.random()<.5))
    return o
class Town:
    """streets in a grid with houses, trees, a park, parked and driving cars and people. nx x nz blocks of size bx x bz, streets of width rd; (0,0) is the middle. sea: 'front' puts a quay and water along +z. old=True: a town before cars: streets of sand, palms, camels"""
    palms=0.
    def __init__(s,S,nx=4,nz=3,bx=34.,bz=26.,rd=10.,style=('coral','europe','modern'),seed=1,park=(1,1),lit=0.,sea=None,floors=(2,4),cars=46,people=150,trees=.8,market=None,old=False):
        g=S.g; M=S.M; r=s.r=np.random.default_rng(seed); s.S=S; s.old=old; s.nx,s.nz,s.bx,s.bz,s.rd=nx,nz,bx,bz,rd; X0=-(nx*bx+(nx-1)*rd)/2; Z0=-(nz*bz+(nz-1)*rd)/2; s.X=[X0+i*(bx+rd)+bx/2 for i in range(nx)]; s.Z=[Z0+j*(bz+rd)+bz/2 for j in range(nz)]; s.palms=.45 if sea else .15; s.rx=[a+bx/2+rd/2 for a in s.X[:-1]]; s.rz=[a+bz/2+rd/2 for a in s.Z[:-1]]; W=nx*bx+(nx+1)*rd; D=nz*bz+(nz+1)*rd; s.W,s.D=W,D; s.rx=[X0-rd/2]+s.rx+[-X0+rd/2]; s.rz=[Z0-rd/2]+s.rz+[-Z0+rd/2]
        for k,c in dict(road=(.075,.076,.080),line=(.72,.72,.68),pave=(.44,.42,.38),lawn=(.105,.235,.045),path=(.52,.42,.29),kerb=(.60,.58,.54),townsea=(.03,.22,.26)).items(): M.add('t_'+k,c if not old else dict(road=(.50,.37,.22),pave=(.56,.43,.27),kerb=(.50,.38,.24)).get(k,c),.8 if k!='townsea' else .12,.03)
        g.box(W+2*rd,.5,D+2*rd if sea is None else D+rd,'t_road',0,-.25,0 if sea is None else -rd/2)
        for i,x in enumerate(s.X):
            for j,z in enumerate(s.Z):
                g.box(bx,.22,bz,'t_kerb',x,.11,z,r=.05); g.box(bx-.5,.05,bz-.5,'t_pave',x,.22,z)
                if park is not None and (i,j)==tuple(park): s.garden(g,x,z,r)
                elif market is not None and (i,j)==tuple(market): s.stalls(g,x,z,r)
                else: s.block(g,x,z,r,style if isinstance(style,str) else style[int(r.integers(len(style)))],lit,floors,trees)
        for x in (s.rx if not old else ()):   # white lines and crossings
            for z in np.arange(-D/2,D/2,6.): 
                if min(abs(z-q) for q in s.rz)>rd*.95: g.box(.22,.02,2.6,'t_line',x,.012,z)
        for z in (s.rz if not old else ()):
            for x in np.arange(-W/2,W/2,6.):
                if min(abs(x-q) for q in s.rx)>rd*.95: g.box(2.6,.02,.22,'t_line',x,.012,z)
        for x in (s.rx[1:-1] if not old else ()):
            for z in s.rz[1:-1]:
                for q in np.arange(-rd/2+.7,rd/2-.2,1.05): [g.box(.55,.02,2.3,'t_line',x+q,.013,z+sg*(rd/2+1.6)) for sg in (-1,1)]; [g.box(2.3,.02,.55,'t_line',x+sg*(rd/2+1.6),.013,z+q) for sg in (-1,1)]
        if sea: zq=D/2-rd/2+.5; g.box(W+2*rd,1.6,3.2,'t_kerb',0,-.75,zq,r=.1); g.quad((-900,-1.5,900),(900,-1.5,900),(900,-1.5,zq),(-900,-1.5,zq),'smallsea'); s.quay=zq+1.6; [g.lathe([[.22,0],[.20,.5],[.32,.6],[.30,.72],[0,.75]],'iron',(x,.05,zq+.9),12) for x in np.arange(-W/2,W/2,7.)]
        s.traffic(cars) if not old else s.caravans(min(cars,16)); s.crowd(people)
    def block(s,g,x,z,r,style,lit,fl,trees):
        bx,bz=s.bx,s.bz; n=max(2,int(bx/9.5)); w=(bx-3.)/n; d=(bz-5.)/2
        for sg in (-1,1):
            for i in range(n): ST.house(g,x-bx/2+1.5+(i+.5)*w,z+sg*(d/2+.9),w-.15 if style!='villa' else w-2.6,d-.6 if style!='villa' else d-3.,int(r.integers(fl[0],fl[1]+1)) if style!='villa' else int(r.integers(1,3)),style,0. if sg>0 else np.pi,int(r.integers(9999)),.22,lit) if (style!='coral') else s.roof(g,x-bx/2+1.5+(i+.5)*w,z+sg*(d/2+.9),w-.15,d-.6,int(r.integers(fl[0],fl[1]+1)),sg,r,lit)
        for q in np.arange(x-bx/2+2,x+bx/2-1,4.6): [s.tree(g,q+r.uniform(-.6,.6),z+sg*(bz/2-.9),r) for sg in (-1,1) if r.random()<trees*.75]
    def caravans(s,n):
        S,r=s.S,s.r; C=ST.animal(S.M,'camel'); Q=[(float(r.choice(s.rz[1:-1] or s.rz)),float(r.uniform(-s.W/2,s.W/2)),float(r.choice([-1,1])),float(r.uniform(1.6,2.2))) for _ in range(max(1,n//4))]
        S.move(lambda i: _merge([put(C,(((a+d*v*i/24.-k*4.4*d+s.W/2)%s.W)-s.W/2,0,z+d*1.4),np.pi/2 if d>0 else -np.pi/2,s=1.15) for z,a,d,v in Q for k in range(4)])) if n else None
    def roof(s,g,x,z,w,d,f,sg,r,lit):   # a white house of the coast; on its flat roof a tank, a stair house, washing, a rug
        H=ST.house(g,x,z,w,d,f,'coral',0. if sg>0 else np.pi,int(r.integers(9999)),.22,lit)+.42; k=r.random(3)*(1. if not s.old else [9.,1.,1.])
        if k[0]<.6: g.lathe([[.6,0],[.6,1.1],[.5,1.25],[0,1.3]],f'toy:{["blue","white","charcoal"][int(r.integers(3))]}',(x+w*.24,H,z-sg*d*.2),14,cap=False)
        if k[1]<.6: g.box(2.2,1.9,2.2,'lime:cream',x-w*.2,H+.95,z-sg*d*.18); g.box(.9,1.5,.06,'paint:58-96-92',x-w*.2,H+.75,z-sg*d*.18+sg*1.12)
        if k[2]<.7: [g.box(.9,.8,.04,f'toy:{COL[int(r.integers(len(COL)))]}',x-w*.3+q*1.05,H+.9,z+sg*d*.26) for q in range(int(w*.6))]
    def tree(s,g,x,z,r,h=None):   # a small round tree in three greens
        if s.old or r.random()<s.palms:   # a palm
            h=(h or r.uniform(2.6,4.2))*1.7; 'toy:brown' in g.m.n; g.lathe([[.22,0],[.14,h]],'toy:brown',(x,.2,z),7,cap=False); a0=r.uniform(0,6)
            for i in range(9): a=a0+i*.698; c,q=np.cos(a),np.sin(a); L=h*.36; P=[(0,.0),(.35,.16),(.7,.06),(1.,-.26)]; V=[]; [V.extend([(x+u*L*c-w_*q,.2+h+y*L,z+u*L*q+w_*c),(x+u*L*c+w_*q,.2+h+y*L,z+u*L*q-w_*c)]) for (u,y),w_ in zip(P,(.10,.30,.26,.03))]; g.raw(V,[t for k in range(3) for t in ([2*k,2*k+1,2*k+3],[2*k,2*k+3,2*k+2])],f'toy:{"olive" if i%2 else "green"}')
            return
        h=h or r.uniform(2.6,4.2); g.lathe([[.16,0],[.11,h*.55]],'t_bark' if 't_bark' in g.m.n else g.m.add('t_bark',(.10,.055,.03),.9,.03) and 't_bark' or 't_bark',(x,.2,z),7,cap=False); k=f't_leaf{int(r.integers(3))}'; k in g.m.n or g.m.add(k,[(.055,.165,.030),(.10,.23,.045),(.035,.115,.035)][int(k[-1])],.85,.03)
        for _ in range(7): a=r.uniform(0,6.28); q=r.uniform(.0,.30)*h; R=h*r.uniform(.17,.27); c=(x+q*np.cos(a),.2+h*r.uniform(.58,.88),z+q*np.sin(a)); t=np.linspace(-np.pi/2,np.pi/2,6); g.lathe([[R*np.cos(e)*r.uniform(.90,1.08)+1e-4,R*np.sin(e)] for e in t],k,c,8,cap=False,smooth=False)
    def garden(s,g,x,z,r):
        bx,bz=s.bx,s.bz; g.box(bx-4.,.12,bz-4.,'t_lawn',x,.27,z); [g.box(*q,'t_path',x,.30,z) for q in ((2.6,.12,bz-4),(bx-4,.12,2.6))]; g.lathe([[0,0],[4.2,0],[4.2,.10],[0,.10]],'t_path',(x,.29,z),40,cap=False); g.lathe([[2.6,0],[2.6,.7],[2.2,.7],[2.2,.45]],'concrete_t',(x,.3,z),40,cap=False); g.lathe([[0,.52],[2.25,.52]],'t_townsea',(x,.3,z),36,cap=False); g.lathe([[.25,.4],[.18,1.6],[.7,1.8],[.72,1.9],[.1,1.85],[.08,2.6],[0,2.7]],'concrete_t',(x,.3,z),18,cap=False)
        for _ in range(22):
            a,b=r.uniform(-bx/2+3,bx/2-3),r.uniform(-bz/2+3,bz/2-3)
            if abs(a)>2.2 and abs(b)>2.2 and np.hypot(a,b)>5.2: s.tree(g,x+a,z+b,r,r.uniform(3,5.2))
    def stalls(s,g,x,z,r):   # an open market: rows of awnings in two colours
        bx,bz=s.bx,s.bz
        for a in np.arange(-bx/2+4,bx/2-3,5.2):
            for b in np.arange(-bz/2+4,bz/2-3,5.6):
                c=COL[int(r.integers(9))]; L=Loc(g,(x+a,.24,z+b),float(r.choice([0,np.pi]))); 
                for i in range(6): u=-1.7+i*.5667; L.raw([(u,2.6,-1.2),(u+.5667,2.6,-1.2),(u+.5667,2.0,1.3),(u,2.0,1.3)],[[0,1,2],[0,2,3]],f'toy:{c}' if i%2 else 'toy:white')
                [L.box(.08,2.5,.08,'pine',u,1.25,v) for u in (-1.6,1.6) for v in (-1.1,1.2)]; L.box(3.1,.8,1.0,'pine_boards',0,.4,.4); [L.box(.42,.22,.7,f'toy:{COL[int(r.integers(9))]}',-1.25+k*.5,.92,.4,r=.06) for k in range(6)]
    def traffic(s,n):   # cars go round on the right side of every street; speeds like a model railway
        S,r=s.S,s.r; pool=[]; CL='red mustard yellow teal sky blue white cream orange green pink'.split()   # simple cars: from up there nobody sees more, and thirty fine ones would fill the memory
        for i in range(min(n,10)): c='tcar_'+CL[(i*3+int(s.W))%len(CL)]; c in S.M.n or S.M.make(c,'gloss:'+c[5:]); pool.append(_paint(ST.car(S.M,['sedan','old','van','jeep','sedan'][i%5],'carw'),S.M['carw'],S.M[c]))
        s.way=[]
        for i in range(n):
            q=pool[i%len(pool)]; al=r.random()<.55; L=(s.W if al else s.D); c=float(r.choice(s.rz if al else s.rx)); d=int(r.choice([-1,1])); v=float(r.uniform(5.5,8.5)); a0=r.uniform(0,L); s.way.append((q,al,c,d,v,a0,L))
        for i,w in enumerate(s.way):   # nobody drives through the one in front: same lane, same speed, and enough room
            for u in s.way[:i]:
                if u[1]==w[1] and u[2]==w[2] and u[3]==w[3]: k=sum(1 for t in s.way[:i] if t[1:4]==w[1:4]); s.way[i]=w=(w[0],w[1],w[2],w[3],u[4],u[5]+11.*k,w[6]); break
        def place(w,t): q,al,c,d,v,a0,L=w; a=(a0+v*t)%L-L/2; a*=d; o=s.rd*.24; return ((a,0,c+o*d),d*np.pi/2) if al else ((c-o*d,0,a),0. if d>0 else np.pi)
        s.place=place; S.move(lambda i: _merge([put(w[0],*place(w,i/24.)) for w in s.way])) if s.way else None
    def crowd(s,n):   # people on the pavements walk up and down
        S,r=s.S,s.r; P=walkers(S.M,12,int(r.integers(99))); Q=[]
        for i in range(n): x=float(r.choice(s.X)); z=float(r.choice(s.Z)); sg=r.choice([-1,1]); al=r.random()<.6; c=(z+sg*(s.bz/2-1.9)) if al else (x+sg*(s.bx/2-1.0)); Q.append((P[i%12],al,(x if al else z),c+r.uniform(-.5,.5),float(r.uniform(.9,1.7)*r.choice([-1,1])),float(r.uniform(0,60)),(s.bx if al else s.bz)-3))
        def f(i):
            t=i/24.; o=[]
            for q,al,m,c,v,a0,L in Q: a=(a0+v*t)%(2*L); b=a if a<L else 2*L-a; up=(a<L)==(v>0); b-=L/2; y=.25+.05*abs(np.sin(t*7+a0)); o.append(put(q,(m+b,y,c) if al else (c,y,m+b),0.))
            return _merge(o)
        S.move(f) if n else None
def _paint(q,a,b): q=list(q); q[4]=np.where(q[4]==a,b,q[4]).astype(np.int32); return q
def _merge(L):
    o=0; T=[]
    for p in L: T.append(p[3]+o); o+=len(p[0])
    return [np.concatenate([p[0] for p in L]),np.concatenate([p[1] for p in L]),np.concatenate([p[2] for p in L]),np.concatenate(T),np.concatenate([p[4] for p in L])]
# ---------------------------------------------------------------- the camera, the lens and the light: what a Shot learns
class Worlds:
    macro=None; tilt_=None; roll_=(0.,0.); far_=(); dust_=0; fov2=None
    # -- lens
    def lens_macro(s,f=5.6,mm=85,far=None): s.macro=mm/1000./f/2.*32.; s.fov=float(np.degrees(2*np.arctan(12./mm))); s.lens=0.; return s   # the blur of a macro lens over a model 1:32. f 4 very soft .. 11 much is sharp
    def lens_tilt(s,at=None,band=.16,blur=17.,mm=85,angle=0.): s.tilt_=dict(at=at,band=band,blur=blur,angle=angle); s.fov=float(np.degrees(2*np.arctan(12./mm))); s.lens=0.; return s   # one sharp strip; band: how much of the height is sharp; at: a place or f(i) that stays sharp; angle: how much the strip leans
    def roll(s,a,b=None): s.roll_=(a,a if b is None else b); return s   # the camera leans, in degrees (3-6 is tension)
    def rack(s,a,b,t0,T=1.4): A,B_=[(lambda p: (lambda i: p.where(i)+[0,1.5*p.scale,0]) if hasattr(p,'where') else (lambda i: np.array(p,float)))(p) for p in (a,b)]; s.focus=lambda i: L3(A(i),B_(i),ez((i/24.-t0)/T)); return s   # the sharpness goes from a to b
    # -- ways of the camera. az: degrees from the front (+z), el: degrees over the ground, d: metres away
    def _eye(s,to,az,el,d): a,e=np.radians(az),np.radians(el); return np.array(to,float)+d*np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)])
    def push(s,to,az,el,d0,d1,**k): s.cam(s._eye(to,az,el,d0),to,s._eye(to,az,el,d1),to,**k); return s
    def slide(s,to,az,el,d,by,**k): a=np.radians(az); r=np.array([np.cos(a),0,-np.sin(a)])*by/2; e=s._eye(to,az,el,d); t=np.array(to,float); s.cam(e-r,t-r*.7,e+r,t+r*.7,**k); return s
    def arc(s,to,az0,az1,el,d,el1=None,d1=None,**k): n=float(s.n); w=lambda i: .3*i/n+.7*ez(i/n); s.path(lambda i: (tuple(s._eye(to,az0+(az1-az0)*w(i),el+((el if el1 is None else el1)-el)*w(i),d*((1. if d1 is None else d1/d)**w(i)))),tuple(to)),**k); return s
    def reveal(s,p0,t0,p1,t1,hold=.28,rest=.24,fov0=None,fov1=None,**k):   # a still, honest detail; then the camera goes back (or up, or round) and shows what is wrong; then rest. The distance grows by the same share all the time
        p0,t0,p1,t1=[np.array(q,float) for q in (p0,t0,p1,t1)]; n=float(s.n); a,b=np.linalg.norm(p0-t0),np.linalg.norm(p1-t1); d0,d1=(p0-t0)/a,(p1-t1)/b
        def w(i): u=(i/n-hold)/max(1e-6,1-hold-rest); return ez(ez(u)*.5+u*.5 if 0<u<1 else u)
        def f(i): e=w(i); m=(b/a)**e; q=(m-1)/(b/a-1) if abs(b/a-1)>.02 else e; v=nv(L3(d0,d1,e)); t=L3(t0,t1,q)+np.array([.004,.002,0])*a*i/n; return tuple(t+v*a*m),tuple(t)
        s.path(f,**k); s.fov=fov0 or s.fov; s.fov2=(lambda i: (fov0 or s.fov)+((fov1 or fov0 or s.fov)-(fov0 or s.fov))*w(i)); return s
    # -- a model on a table
    def table(s,top='table_walnut',map=None,size=(30.,22.),ry=-.07,air='table',light='lamp',at=(0,0,0),i=1.,cool=.6):
        """the table under the small world. top: a stuff (table_walnut table_oak table_mahogany table_teak table_ebony, 'velvet:green', 'leather:40-58-48'); map: a picture (array) that lies on it as a folded sheet. light: lamp, window, pool, two"""
        s.air(air); g=s.g; M=s.M
        if top.startswith(('velvet','plain','linen','canvas','leather')): M.make('tabletop',top,size=SF.look(top)[2].get('size',.3)*9 if not top.startswith('leather') else 6.) if 'tabletop' not in M.n else 0; top='tabletop'
        g.box(74.,1.4,52.,top,0,-.74,-6.,r=.25,grain=0); s.sheet_=None
        if map is not None: s.sheet_=paper(g,0,0,size[0],size[1],ry,map,curl=.5,fold=(('x',.25),('x',.5),('x',.75),('y',.5)),seed=3,n=120)
        s.tablelight(light,at,i,cool); s.farlights(); s.dust(26); s.lens_macro(); return s
    def tablelight(s,kind='lamp',at=(0,0,0),i=1.,cool=.6):
        c=np.array(at,float); warm=(1.,.74,.44); cold=(.55,.72,1.)
        if kind=='lamp': s.lamp(c+[-9.5,8.6,3.2],c+[.4,.6,0],800*i,(1.,.80,.54),17,32,r=.55,vol=.40,res=2048,bias=.02); s.softbox(c+[-5.,5.,7.],c+[0,1,0],6.,4.,2.6*i,(1.,.84,.62)); s.lamp(c+[8.,5.5,-8.],c+[0,1.,0],330*cool*i,cold,16,34,r=.5,vol=0,res=1024,bias=.02); s.softbox(c+[9.,4.,-5.],c+[0,1,0],2.4,4.,1.8*cool*i,cold)
        elif kind=='window':   # morning light through a window: bright field with the shadow of the bars
            p=c+[-13.,12.,5.]; s.lamp(p,c+[0,.2,-.6],2300*i,(1.,.86,.66),12,19,r=.10,vol=.5,res=2048,bias=.09); d=nv(c-p); m=p+d*4.6; a=nv(np.cross([0,1,0],d)); b=np.cross(d,a); [s.g.raw([m+a*(u-w_)+b*(v-h_),m+a*(u+w_)+b*(v-h_),m+a*(u+w_)+b*(v+h_),m+a*(u-w_)+b*(v+h_)],[[0,1,2],[0,2,3]],'gobo') for u,v,w_,h_ in ((0,0,.09,1.3),(0,.05,1.3,.08),(1.35,0,.40,2.),(-1.35,0,.40,2.),(0,1.35,2.,.40),(0,-1.35,2.,.40))]; s.softbox(c+[-7.,6.,6.],c+[0,1,0],6.,4.5,2.6*i,(.84,.92,1.)); s.softbox(c+[8.,3.,2.],c+[0,1,0],4.,3.,1.6*i,(1.,.82,.6))
        elif kind=='pool': s.lamp(c+[.8,13.,.6],c+[0,0,0],760*i,(1.,.82,.56),15,25,r=.6,vol=.9,res=2048,bias=.02); s.softbox(c+[3.5,4.6,8.],c+[0,1,0],4.5,3.5,2.6*i,(1.,.86,.66)); s.lamp(c+[4.,5.,9.],c+[0,1.,0],95*i,(1.,.84,.62),14,34,r=.8,vol=0,res=1024,bias=.02); s.lamp(c+[7.,3.5,-9.],c+[0,1.,0],260*cool*i,cold,16,34,r=.5,vol=0,res=1024,bias=.02)
        elif kind=='two': s.lamp(c+[-8.,5.,-6.],c+[0,1.,0],560*i,warm,18,34,r=.5,vol=.5,res=2048,bias=.02); s.lamp(c+[8.5,6.,-4.],c+[0,1.,0],430*i,cold,18,34,r=.5,vol=.4,res=2048,bias=.02); s.softbox(c+[0.,6.,8.],c+[0,1,0],5.,3.5,2.4*i,(1.,.9,.8))
        else: raise SystemExit(f"table light '{kind}'? There are: lamp window pool two")
        return s
    def farlights(s,n=7,col=((1.,.60,.26),(1.,.72,.42),(1.,.50,.20),(.62,.76,1.)),i=1.,seed=None): r=np.random.default_rng((s.seed if seed is None else seed)+31); s.far_=[(float(r.uniform(-1.05,1.05)),float(r.uniform(.05,.42)),float(r.uniform(.45,1.)),tuple(np.array(col[int(r.integers(len(col)))])*r.uniform(.10,.42)*i)) for _ in range(n)]; return s   # lights of a town or a lamp far behind, out of focus
    def dust(s,n=30): s.dust_=n; return s
    # -- a whole town from above
    def model(s,air='model',half=150.): s.air(air); s.box_=((0,0,0),half); return s
    def high(s,to,d,az=20.,el=42.,az1=None,d1=None,el1=None,mm=85,band=.16,blur=17.,sharp=None): s.arc(to,az,az if az1 is None else az1,el,d,el1,d1); s.lens_tilt(sharp if sharp is not None else to,band,blur,mm); s.focus=float(d); return s   # to: what is looked at, d: metres away (110-260)
    # -- one thing far too big
    def giant(s,build,h,pos=(0,0,0),yaw=0.,sink=0.,mark='earth_t',ring_=.10):
        """build(g) draws a thing (standing on y=0 at 0,0 in its own real size); it is made h metres high and set into the place. sink: how deep it lies in the ground; mark: the stuff that it has pushed up round its foot (None: nothing)"""
        G=Geo(s.M); build(G); q=G.pack(); v=q[0]; k=h/float(v[:,1].max()-v[:,1].min()); c=(v.min(0)+v.max(0))/2; q[0]=(v-[c[0],v[:,1].min(),c[2]]).astype(np.float32); foot=q[0][q[0][:,1]<(v[:,1].max()-v[:,1].min())*.03]; R=float(np.percentile(np.hypot(foot[:,0],foot[:,2]),96))*k; add(s.g,put(q,(pos[0],pos[1]-sink,pos[2]),yaw,s=k))
        if mark:
            r=np.random.default_rng(s.seed+3); a=np.linspace(0,2*np.pi,72,endpoint=False); w=ring_*R+.12; n=1+.25*np.sin(a*3+1)+.18*np.sin(a*7+2); X=np.array([np.stack([pos[0]+(R+o*w*n)*np.cos(a),np.full(72,pos[1]+y*w*.42),pos[2]+(R+o*w*n)*np.sin(a)],-1) for o,y in ((-.35,.2),(.15,.9),(.6,1.),(1.3,.45),(2.6,.0),(2.8,-.2))]); X[1:4,:,1]*=1+.35*r.uniform(-1,1,(3,72)); s.g.grid(X,mark,closed=True)
            for _ in range(46): t=r.uniform(0,6.28); o=R+w*r.uniform(.8,4.); u=w*r.uniform(.05,.22); s.g.soft(u*1.4,u,u*1.2,mark,pos[0]+o*np.cos(t),pos[1]+u*.35,pos[2]+o*np.sin(t),rotY(t*3)@rotX(r.uniform(-.5,.5)),r=u*.3,k=3,n=2)
        return k
    # -- called by the Shot: roll of the camera and what the lens does with the finished picture
    def upat(s,i):
        a=np.radians(s.roll_[0]+(s.roll_[1]-s.roll_[0])*ez(i/float(s.n)))
        if abs(a)<1e-5: return np.array([0,1.,0])
        e,t=[np.array(q,float) for q in s.C(i)]; f=nv(t-e); r=nv(np.cross(f,[0,1.,0])); u=np.cross(r,f); return u*np.cos(a)+r*np.sin(a)
    def optics(s,im,dep,i,fov,fo,T=1):
        e_=cv2.erode(dep,np.ones((3,3),np.uint8)); dep=np.where(dep-e_>.02*dep,e_,dep); H,W=dep.shape   # the rim of a near thing belongs to it
        tn=np.tan(np.radians(fov)/2); k=W/1280.
        if s.tilt_ is not None:
            q=s.tilt_; at=q['at']; p=at(i) if callable(at) else at; p=np.array(s.C(i)[1] if p is None else p,float); e,r,u,f=_basis(s.C(i),s.upat(i)); z=(p-e)@f; y0=.5-(p-e)@u/(z*tn)*.5; x0=.5+(p-e)@r/(z*tn*W/H)*.5; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); v=(yy+.5)/H-y0-((xx+.5)/W-x0)*np.tan(np.radians(q['angle'])); b=q['band']/2; c=np.sign(v)*np.clip((np.abs(v)-b)/.36,0,1.6)**1.15*q['blur']*k*-1.; return lensblur(im,dep,c,T,30.*k)
        if s.macro:
            c=(1-fo/np.maximum(dep,.05))*s.macro/(fo*tn)*H*.5; cl=lambda c: np.clip(c,-28*k,24*k); o=lensblur(im,dep,cl(c),T,30.*k); return s._sparks(o,dep,i,fo,tn,k)
        return im
    def _sparks(s,o,dep,i,fo,tn,k):   # far lights as soft discs behind everything, dust in the air of the lamp
        H,W=dep.shape; e,r,u,f=_basis(s.C(i),s.upat(i)); mask=cv2.GaussianBlur((dep>max(fo*2.6,70.)).astype(np.float32),(0,0),9*k)
        def disc_(x,y,R,c,m=None,soft=1.):
            if x<-R or y<-R or x>W+R or y>H+R: return
            x0,x1,y0,y1=int(max(0,x-R-3)),int(min(W,x+R+4)),int(max(0,y-R-3)),int(min(H,y+R+4)); Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32); q=np.hypot(X-x,Y-y); a=np.clip((R-q)/soft,0,1)*(.78+.30*np.clip(q/R,0,1)**4); a=a if m is None else a*m[y0:y1,x0:x1]; o[y0:y1,x0:x1]+=a[...,None]*np.array(c,np.float32)
        A0=np.arctan2(*(lambda q: (q[0],-q[2]))(np.array(s.C(0)[1],float)-np.array(s.C(0)[0],float))); wd=np.arctan(tn*W/H)
        for a,b,sz,c in s.far_:   # they stand far away in one direction, a little over the edge of the table
            A=A0+a*wd*1.25; E=b*.42-.02; d=np.array([np.sin(A)*np.cos(E),np.sin(E),-np.cos(A)*np.cos(E)]); z=d@f
            if z>.2: disc_(W/2+d@r/(z*tn*W/H)*W*.5,H/2-d@u/(z*tn)*H*.5,(12+17*sz)*k,c,mask,2.2*k)
        if s.dust_:
            g=np.random.default_rng(s.seed+77); t=i/24.; c=np.array(s.C(0)[0],float); v0=np.array(s.C(0)[1],float)-c; v0/=np.linalg.norm(v0)
            for _ in range(s.dust_):
                p=c+v0*fo*g.uniform(.35,1.5)+g.uniform(-1,1,3)*[fo*.34,fo*.20,fo*.34]+np.array([.05*np.sin(t*.5+g.uniform(0,6)),.03*t*g.uniform(-.5,1),.05*np.cos(t*.4+g.uniform(0,6))]); b=g.uniform(.05,.24); z=(p-e)@f
                if z<.4: continue
                x=W/2+(p-e)@r/(z*tn*W/H)*W*.5; y=H/2-(p-e)@u/(z*tn)*H*.5; R=max(1.1*k,min(12*k,abs(1-fo/z)*s.macro/(fo*tn)*H*.5))
                if 0<=x<W and 0<=y<H and dep[int(y),int(x)]>z: disc_(x,y,R,np.array([1.,.80,.56])*b*min(1.,(2.6*k/R)**1.2),None,max(1.,R*.4))
        return o
def _basis(C,up): p,t=np.array(C[0],float),np.array(C[1],float); f=nv(t-p); r=nv(np.cross(f,up)); return p,r,np.cross(r,f),f
