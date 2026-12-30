"""Places in space (3D) for the skills. A skill gives the place (light, walls, matter, colours); its pictures stand in it.
Later: a scene of a kept film, written for the seconds of that film, plays at the seconds of the sentence. Hall: stations side by side in ONE place, the camera goes from one to the next, he hangs above and goes along."""
import types
from .plan import *
from .kit import *
from .kit import _mul
from .food import podium,cake,sandwich,donut,croissant,coffee,juice,prism,crumb
from .turns import soft,circle
from .world import World,Eye,Trip,_Light
from . import tex
P2_=lambda c,r=.6,k=.15:Skin(c,rough=r,coat=k)
EASY=bez(.45,.04,.30,1.); SLOW=bez(.40,.02,.36,1.); GO=bez(.42,.0,.42,1.)
def B(q): q=clamp(q); return 1+1.75*(q-1)**3+.75*(q-1)**2      # arrives with a small swing
def P_(t,t0,d=.8): return ENTER(clamp((t-t0)/d))
one=lambda *q:(lambda p:([p.addPath(a) for a in q],p)[1])(skia.Path())
crc=lambda x,y,r:(lambda p:(p.addCircle(x,y,r),p)[1])(skia.Path())
zrod=lambda r,l,b=.0:rodm(r,l,28,b).moved(rot=(90,0,0))      # a pin that looks at us
def ncut(n,S,path,depth,k,face,at=(0,0,0),rot=(0,0,0),move=None,**q):
    g=S.cut(path,depth,k,face,**q)
    for i in g.L: i.lo=(at,rot,1.); i.mv=move; n.L.append(i)
    return g
def face_(n,w_,h_,draw,at,q=5.,bg='#EFE1CE',rough=.25,emit=0.,move=None,rot=(0,0,0),shadow=False,coat=.5):
    """a printed plate: draw(cv) in centimetres, 0,0 = its middle"""
    def d(cv): cv.translate(w_*50,h_*50); draw(cv)
    a=printed(w_*100,h_*100,d,q,bg)[...,:3]; return n.put(card(w_,h_),Skin(img=np.ascontiguousarray(a),rough=rough,coat=coat,emit=emit),at,rot,move=move,shadow=shadow)
def disc_(n,r,draw,at,rot=(0,0,0),q=9.,rough=.3,metal=0.,emit=0.,coat=.4,move=None):
    """a round printed plate: draw(cv) in centimetres, 0,0 = its middle"""
    w=2*r*100; im=np.ascontiguousarray(printed(w,w,lambda cv:(cv.translate(w/2,w/2),cv.clipPath(crc(0,0,w/2),True),draw(cv)),q)); return n.put(card(2*r,2*r),Skin(img=im,cut=True,rough=rough,metal=metal,emit=emit,coat=coat),at,rot,move=move,shadow=False)
def lit(it,f,base=.0):
    """a skin that is switched: f(t) 0..1"""
    it.skin=it.skin.but(); e=it.skin.k['em'] or 1.; c=it.skin.col.copy(); it.S_=lambda t:(it.skin.k.__setitem__('em',e*(base+(1-base)*f(t))),setattr(it.skin,'col',c*(.22+.78*f(t)))); return it.S_
def oval_(x,y,a,b): p=skia.Path(); p.addOval(skia.Rect.MakeLTRB(x-a,y-b,x+a,y+b)); return p
# ---------------------------------------------------------------- the seconds of a film -> the seconds of a sentence
def warp(*K,rate=1.,stop=None):
    """keys (second now, second in the film), rising. After the last key it goes on with `rate` and never beyond `stop`"""
    A=np.array(sorted(K),float)
    def f(t):
        if t<=A[0,0]: return float(A[0,1]+(t-A[0,0]))
        if t>=A[-1,0]:
            v=A[-1,1]+(t-A[-1,0])*rate
            if stop is None or v<stop-.6: return float(v)
            x=(v-stop+.6)/.6; return float(stop-.6+.6*(1-math.exp(-x)))      # it comes to rest
        return float(np.interp(t,A[:,0],A[:,1]))
    f.K=A; return f
def back(f):
    """second of the film -> second now"""
    A=f.K; return lambda v:float(A[0,0]+(v-A[0,1])) if v<=A[0,1] else float(A[-1,0]+(v-A[-1,1])) if v>=A[-1,1] else float(np.interp(v,A[:,1],A[:,0]))
class _Ticks:
    def __init__(s,L,f): s.L,s.f=L,f
    def append(s,g): s.L.append(lambda t:g(s.f(t)))
    def insert(s,i,g): s.L.insert(i,lambda t:g(s.f(t)))
    def __iadd__(s,q): [s.append(g) for g in q]; return s
class Later:
    """a World whose things live in the seconds of a film: f(second now) = second of the film. done() gives the real World"""
    def __init__(s,S,f,ox=0.): s.__dict__.update(S=S,f=f,ox=ox,ticks=_Ticks(S.ticks,f),n_=(len(S.lamps),),look=S.look)      # ox: how far to the right all of it stands
    def __getattr__(s,n):
        v=getattr(World,n,None); return types.MethodType(v,s) if isinstance(v,types.FunctionType) else getattr(s.__dict__['S'],n)
    def add(s,mesh,skin,at=(0,0,0),rot=(0,0,0),sc=1.,shadow=True,move=None,inmirror=True): return World.add(s.S,mesh,skin,s._at(at),rot,sc,shadow,s._mv(move),inmirror)
    def _at(s,at): return (at[0]+s.ox,at[1],at[2]) if s.ox else at
    def _mv(s,move):
        if move is None: return None
        f,o=s.f,s.ox
        def g(t):
            q=move(f(t)); return q if q is None or not o else ((q[0][0]+o,q[0][1],q[0][2]),*q[1:])
        return g
    def board(s,*a,**k): k['at'],k['move']=s._at(k.get('at',(0,0,0))),s._mv(k.get('move')); return World.board(s.S,*a,**k)
    def cut(s,path,depth=.06,k=.01,face=None,side=None,bevel=3.,top=2.5,q=None,at=(0,0,0),rot=(0,0,0),sc=1.,back=True,img=None,move=None,shadow=True,tx=None): return World.cut(s.S,path,depth,k,face,side,bevel,top,q,s._at(at),rot,sc,back,img,s._mv(move),shadow,tx)
    def relief(s,th,k=.001,at=(0,0,0),*a,**q): q['move']=s._mv(q.get('move')); return World.relief(s.S,th,k,s._at(at),*a,**q)
    def lamp(s,at,*a,**k): return World.lamp(s.S,s._at(at),*a,**k)
    def draw(s,pts,*a,**k): f=s.f; k={q:((lambda t,v=v:v(f(t))) if q=='k' and callable(v) else v) for q,v in k.items()}; return World.draw(s.S,(lambda t:pts(f(t))) if callable(pts) else pts,*a,**k)
    def dust(s,pts,*a,**k): f=s.f; k={q:((lambda t,v=v:v(f(t))) if q in('k','r') and callable(v) else v) for q,v in k.items()}; return World.dust(s.S,(lambda t:pts(f(t))) if callable(pts) else pts,*a,**k)
    def done(s):
        S,f,d=s.S,s.f,s.__dict__
        for l in S.lamps[d['n_'][0]:]:
            if callable(l.get('dim')): l['dim']=(lambda t,g=l['dim']:g(f(t)))
        for n in ('look','sway','ao','near_','mirror','air','fill','shine','fog','fogc','low','sky','env','him','sres','fine','glowk','near'):
            if n in d: setattr(S,n,d[n])
        if 'fade' in S.look and callable(S.look['fade']): S.look=dict(S.look,fade=(lambda t,g=S.look['fade']:g(f(t))))
        for n in ('path','zoom','dim','rides','low_','turn'):
            if n in d: g=d[n]; setattr(S,n,(lambda t,g=g:g(f(t))) if callable(g) else g)
        if 'on_' in d: g=d['on_']; S.on_=lambda t:g(f(t))
        if d.get('over'): o=d['over']; S.over=lambda im,e,t:o(im,e,f(t))
        return S
def his(S,im,e,t,F=None):
    """he is always the untouched picture; only what stands before him comes from the space"""
    F=F or S.film; W,H=S.W,S.H; q,z=S.proj(e,(lambda M,w_,h_:np.array([(-w_,h_,0),(w_,h_,0),(w_,-h_,0),(-w_,-h_,0)])@M[:,:3].T+M[:,3])(S.him.mat(),S.him.w/2,S.him.h/2))
    if (z<.1).any() or q[:,0].max()<0 or q[:,0].min()>W or q[:,1].max()<0 or q[:,1].min()>H: return im
    M=cv2.getPerspectiveTransform(np.float32([(0,0),(W,0),(W,H),(0,H)]),np.float32(q)); f=cv2.warpPerspective(F.foot(int(round(t*F.fps))),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); iz=np.linalg.lstsq(np.c_[q,np.ones(4)],1/z,rcond=None)[0]; d=1/(iz[0]*np.arange(W,dtype=np.float32)[None]+iz[1]*np.arange(H,dtype=np.float32)[:,None]+iz[2]); m=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(m,np.int32(np.round(q*16)),255,cv2.LINE_AA,4); dp=S.dep if S.dep.shape==(H,W) else cv2.resize(S.dep,(W,H),interpolation=cv2.INTER_NEAREST); fr=(dp<d-.03).astype(np.uint8)*255; fr=cv2.GaussianBlur(cv2.dilate(fr,np.ones((3,3),np.uint8)),(0,0),.8); a=(m.astype(np.float32)/255*(1-fr.astype(np.float32)/255))[...,None]; return cv2.convertScaleAbs(im.astype(np.float32)*(1-a)+f.astype(np.float32)*a)
# ---------------------------------------------------------------- things that can stand anywhere: thing(S,name,at,size,C,second of its event). C = colours: acc, acc2, deep, cream, gold, w0, w1
def goldface(r,mark='star'):
    """the gold side of a round plate (centimetres), with a sign: star, tick, cup, heart, or letters"""
    def f(cv):
        cv.drawCircle(0,0,r*100,skia.Paint(AntiAlias=True,Shader=lin((-r*70,-r*80),(r*70,r*80),['#FFE7A6','#F0BC52','#D8942C','#FBD98A'],[0,.38,.72,1]))); cv.drawCircle(0,0,r*88,stroke('#9A6218',.5,.8)); cv.drawCircle(0,0,r*81,stroke('#FFF0C4',.35,.8)); [cv.drawCircle(r*94*math.cos(a),r*94*math.sin(a),.34,fill('#9A6218',.6)) for a in np.linspace(0,2*np.pi,44,endpoint=False)]
        if mark=='cup': cv.drawPath(xform(cup_(),r*13.5,r*13.5,r*3.,r*6.),stroke('#7A430F',r*6.))
        elif mark=='tick': cv.drawPath((lambda q:([getattr(q,n)(r*a,r*b) for n,a,b in (('moveTo',-36,4),('lineTo',-10,32),('lineTo',42,-30))],q)[1])(skia.Path()),stroke('#7A430F',r*13.))
        elif mark=='heart': b=heart(r*88.); cv.drawPath(xform(b,1,1,0,r*4),fill('#8A3A12',.9))
        elif mark=='star': cv.drawPath(xform(star_(r*100.),1,1,0,r*2),fill('#8A4E12',.9))
        else: z=fit(mark,'unbounded-600',r*92,r*130); cv.drawPath(tpath(mark,'unbounded-600',z,0,z*.35,'c'),fill('#7A430F'))
    return f
def shine(col='#F7BC45',**k): return Skin(col,**{**dict(rough=.17,metal=.66,coat=.75,emit=.05),**k})      # polished, warm; also in a bright room
def nested(S,g,at,lo):
    """what was cut out of a board or built as a group, as one part that can be carried; lo = (at, rot, size) inside"""
    n=Nest(S,at)
    for q in g.L: q.lo=lo; q.mv=None; n.L.append(q)
    return n
def _gift(S,at,s,C,t0):
    n=Nest(S,at); w=.62*s; n.put(box(w,w*.72,w,.012),paint(C.acc,.35,.4)); [n.put(b,paint(C.cream,.3,.5),q) for b,q in ((box(w*.16,w*.725,w+.008,.004),(0,0,0)),(box(w+.008,w*.725,w*.16,.004),(0,0,0)))]; L=n.nest(move=lambda t:((0,w*.72+.30*s*P_(t,t0,1.0),-.22*s*P_(t,t0,1.0)),(-38*P_(t,t0,1.0),0,8*P_(t,t0,1.)),1.)); L.put(box(w*1.08,w*.17,w*1.08,.012),paint(C.acc,.35,.4)); [L.put(b,paint(C.cream,.3,.5)) for b in (box(w*.16,w*.174,w*1.09,.004),box(w*1.09,w*.174,w*.16,.004))]
    for sg in (-1,1): a=np.linspace(0,2*np.pi,40); q=np.c_[sg*(w*.20-w*.20*np.cos(a)),w*.17+w*.11+w*.13*np.sin(a),0*a]; L.put(tube(q,w*.035,10),paint(C.cream,.3,.5))
    l=n.lamp((0,w*.7,0),'#FFD488',lambda t:1.6*P_(t,t0,.8),1.4); return n
def _bulb(S,at,s,C,t0):
    n=Nest(S,at); g=n.put(lathe([(.05*s,.34*s),(.12*s,.42*s),(.26*s,.62*s),(.31*s,.80*s),(.27*s,.98*s),(.15*s,1.10*s),(1e-4,1.135*s)],56),glass('#FFC458',.40)); n.put(lathe([(1e-4,.02*s),(.06*s,.02*s),(.10*s,.07*s),(.115*s,.10*s),(.108*s,.13*s),(.118*s,.16*s),(.108*s,.19*s),(.118*s,.22*s),(.108*s,.25*s),(.118*s,.28*s),(.10*s,.33*s),(.05*s,.35*s)],48),gold('#D9B25E')); u=np.linspace(-1,1,60); fi=n.put(tube(np.c_[.11*s*u,(.74+.05*np.cos(u*14))*s,0*u],.008*s,8),glow('#FFC46A',7.),shadow=False); f=lit(fi,lambda t:P_(t,t0,.35)*(.94+.06*math.sin(t*23)),.04); S.ticks.append(f); hl=n.put(ballm(.215*s,40),Skin('#FFB24E',emit=2.2,al=.42,soft=True),(0,.78*s,0),shadow=False); S.ticks.append(lit(hl,lambda t:P_(t,t0,.5),0.)); S.ticks.append(lambda t:setattr(hl,'on',hl.on and t>t0)); [n.put(tube([(sg*.11*s,.74*s,0),(sg*.045*s,.36*s,0)],.005*s,6),steel()) for sg in (-1,1)]; n.lamp((0,.76*s,.1),'#FFC98A',lambda t:1.3*P_(t,t0,.5),2.4*s); return n
def _trophy(S,at,s,C,t0):
    n=Nest(S,at); g=shine(); n.put(lathe([(1e-4,.0),(.21*s,.0),(.21*s,.10*s),(.17*s,.115*s),(1e-4,.115*s)],56),paint('#1A1416',.25,.6)); n.put(lathe([(1e-4,.115*s),(.13*s,.12*s),(.06*s,.18*s),(.04*s,.30*s),(.06*s,.38*s),(.20*s,.48*s),(.29*s,.66*s),(.31*s,.90*s),(.325*s,.92*s),(.30*s,.93*s),(.27*s,.70*s),(1e-4,.52*s)],72),g.but(two=True))
    for sg in (-1,1): a=np.linspace(-1.35,1.35,30); n.put(tube(np.c_[sg*(.27*s+.19*s*np.cos(a)),.72*s+.17*s*np.sin(a),0*a],.022*s,10),g)
    n.put(puff(star_(100.),.0021*s,.03*s),paint(C.acc,.3,.6),(0,.70*s,.285*s)); n.move=lambda t:(at,(0,-28+28*P_(t,t0-.2,1.4),0),1.); return n
def _house(S,at,s,C,t0):
    n=Nest(S,at); w,h,d=.86*s,.56*s,.66*s; n.put(box(w,h,d,.006),paint(C.cream,.6,.15)); n.put(gable(w,.34*s,d,.09*s,.03*s),paint(C.acc,.45,.25),(0,h,0)); n.put(box(.17*s,.30*s,.02,.004),paint(C.deep,.35,.4),(0,0,d/2)); n.put(ballm(.013*s,12),gold(),(.055*s,.15*s,d/2+.016))
    for x in (-.27*s,.27*s): n.put(box(.20*s,.20*s,.014,.003),paint('#FFFFFF',.4,.2),(x,.22*s,d/2)); g=n.put(card(.16*s,.16*s),glow('#FFD488',2.6),(x,.32*s,d/2+.009),shadow=False); S.ticks.append(lit(g,lambda t,x=x:P_(t,t0+(.25 if x>0 else 0),.5),.10)); n.put(merge((box(.008*s,.16*s,.004),(x,.24*s,d/2+.012)),(box(.16*s,.008*s,.004),(x,.316*s,d/2+.012))),paint('#FFFFFF',.4,.2))
    n.put(box(.11*s,.26*s,.11*s,.004),paint('#A8583C',.7,0),(.24*s,h+.10*s,-.06*s)); return n
def _heart(S,at,s,C,t0):
    n=Nest(S,at); n.put(puff(heart(100.),.0085*s,.30*s),paint('#D3263C',.16,.95),(0,.44*s,0)); beat=lambda t:(lambda u:.07*math.exp(-u*7)*math.sin(u*22)+.05*math.exp(-max(0,u-.28)*7)*(u>.28))((t-t0)%1.05) if t>t0 else 0.; n.move=lambda t:(at,(0,-16*math.cos((t-t0)*.7),0),1+beat(t)); return n
def _star(S,at,s,C,t0): n=Nest(S,at); n.put(puff(star_(100.,5,.48),.0050*s,.20*s),shine(),(0,.45*s,0)); n.move=lambda t:(at,(0,-50+50*P_(t,t0-.3,1.6)+6*math.sin(t*.8),0),1.); return n
def _lift(n,at,rot=0.): n.at=at; n.rot=(0,rot,0); return n
def _mic(S,at,s,C,t0):
    n=Nest(S,at); g=shine(); q=lambda *P:lathe([(a*s,b*s) for a,b in P],56); y,x=np.mgrid[0:256,0:256]; w_=np.maximum(np.sin(x*np.pi/16)**6,np.sin(y*np.pi/16)**6)
    n.put(q((1e-4,0),(.25,0),(.257,.018),(.24,.045),(.055,.060),(.034,.085),(.034,.36),(1e-4,.36)),g); m=n.nest((0,.34*s,0),move=lambda t:((0,.34*s,0),(10+2*math.sin(t*1.1),-16+10*math.sin((t-t0)*.7),0),1.)); m.put(q((1e-4,0),(.09,0),(.150,.045),(.165,.10),(.165,.30),(1e-4,.30)),paint(C.deep,.22,.8)); m.put(q((.164,.29),(.180,.295),(.180,.325),(.164,.33)),g); m.put(q((.158,.32),(.170,.38),(.170,.56),(.150,.67),(.095,.745),(1e-4,.775)),Skin(img=(70+175*w_)[...,None].repeat(3,-1).astype(np.uint8),bump=w_.astype(np.float32),bk=.004*s,size=.20*s,rough=.28,metal=.6,coat=.3)); m.put(q((.170,.46),(.180,.463),(.180,.483),(.170,.486)),g); return n
def _coins(S,at,s,C,t0):
    """three stacks of gold coins that grow coin by coin"""
    n=Nest(S,at); r=np.random.RandomState(4); g=shine('#FFBE33',metal=.55,emit=.06); m=coin3(.19*s,.062*s); q=0
    for x,z,k in ((-.21,.02,5),(.20,-.10,9),(.13,.27,3)):
        for i in range(k):
            a=t0-.45+.055*q+.02*i; q+=1; y=(.031+.064*i)*s; dx,dz=(r.rand(2)-.5)*.030*s; ro=r.rand()*360; n.put(m,g,move=lambda t,x=x,z=z,y=y,dx=dx,dz=dz,ro=ro,a=a:(lambda u:None if u<=0 else ((x*s+dx,y+max(0.,1-u*u)*.75*s,z*s+dz),(0,ro,0),1.))(clamp((t-a)/.26)))
    return n
def _jar(S,at,s,C,t0):
    h,r=.92*s,.33*s; n=Sjar(S,at,0.,h,r,level=lambda q:.80*P_(q,t0-.4,1.6),what=paint(C.acc,.35,.5),lid=False,skin=glass(cmix(C.deep,'#FFFFFF',.62),.22)); n.put(lathe([(1e-4,.795*h),(r*.95,.795*h),(r*.97,.81*h),(r*.97,.93*h),(r*.93,.95*h),(1e-4,.95*h)],56),shine()); return n
THINGS3=dict(      # name=(function(S,at,size,palette,second of the event), height at size 1)
  qahwe=(lambda S,at,s,C,t:coffee(Nest(S,at),1.7*s),1.05),keeg=(lambda S,at,s,C,t:cake(Nest(S,at,-14.),1.42*s),1.0),sanwij=(lambda S,at,s,C,t:sandwich(Nest(S,at,-8.),1.02*s),1.0),donut=(lambda S,at,s,C,t:donut(Nest(S,at,10.),1.12*s),.42),cabitaan=(lambda S,at,s,C,t:juice(Nest(S,at),1.12*s),1.1),rooti=(lambda S,at,s,C,t:croissant(Nest(S,at,-20.),1.35*s),.45),
  hadiyad=(lambda S,at,s,C,t:_gift(S,at,1.05*s,C,t),.95),nal=(lambda S,at,s,C,t:_bulb(S,at,1.0*s,C,t),1.13),koob=(lambda S,at,s,C,t:_trophy(S,at,1.12*s,C,t),1.05),guri=(lambda S,at,s,C,t:_house(S,at,1.12*s,C,t),1.0),wadne=(lambda S,at,s,C,t:_heart(S,at,1.05*s,C,t),.92),xiddig=(lambda S,at,s,C,t:_star(S,at,1.05*s,C,t),.95),lacag=(lambda S,at,s,C,t:_coins(S,at,1.15*s,C,t),.95),
  quful=(lambda S,at,s,C,t:Slock(S,at,-8.,.92*s,open=lambda q:P_(q,t,.7)),1.0),furaha=(lambda S,at,s,C,t:nested(S,Skey(S,(0,0,0),(0,0,0),1.15*s,shine()),(at[0],at[1]+.50*s,at[2]),((0,0,0),(0,0,-62.),1.)),1.1),miisaan=(lambda S,at,s,C,t:Sscales(S,at,0.,1.12*s,tilt=lambda q:-13*P_(q,t-.2,1.6)),1.12),saacad=(lambda S,at,s,C,t:Sclock(S,(at[0],at[1]+.52*s,at[2]),0.,.50*s,time=lambda q:9.2+max(0,q-t+.6)*.8,legs=True),1.04),waqti=(lambda S,at,s,C,t:Shourglass(S,at,0.,1.08*s,run=lambda q:clamp(.12+(q-t+1.)*.11)),1.08),
  buug=(lambda S,at,s,C,t:Sbook(S,at,-10.,.43*s,.58*s,open=lambda q:.12+.88*P_(q,t-.5,1.3),tilt=34.,turn=(t+.9,t+1.5)),.55),geed=(lambda S,at,s,C,t:Splant(S,at,0.,1.15*s,grow=lambda q:.12+.88*P_(q,t-.3,2.0)),1.15),codbaahiye=(lambda S,at,s,C,t:_mic(S,at,s,C,t),1.15),dunida=(lambda S,at,s,C,t:Sglobe(S,at,0.,.44*s,spin=lambda q:15.*(q-t-1.0),sea=C.deep,lon=40.),1.15),taleefan=(lambda S,at,s,C,t:Sphone(S,(at[0],at[1]+.60*s,at[2]),-14.,1.16*s,img=_feed(C)),1.18),laptop=(lambda S,at,s,C,t:Slaptop(S,at,-12.,1.05*s,open=lambda q:.15+.85*P_(q,t-.4,1.2),img=_feed(C,True)),.75),
  baabuur=(lambda S,at,s,C,t:Scar(S,at,-24.,1.04*s,col=C.acc),.55),diyaarad=(lambda S,at,s,C,t:Splane(S,(at[0],at[1]+.62*s,at[2]),0.,1.25*s,stripe=C.acc,move=lambda q:((at[0]+1.6*(1-P_(q,t-.6,1.8)),at[1]+.62*s+.8*(1-P_(q,t-.6,1.8))+.03*math.sin(q*1.7),at[2]),(6*math.sin(q*.9),200,8*(1-P_(q,t-.6,1.8))),1.)),.9),doon=(lambda S,at,s,C,t:nested(S,Sdhow(S,(0,0,0),0.,1.,lamp=False),at,((0,0,0),(0,-20.,0),.34*s)),1.15),sanduuq=(lambda S,at,s,C,t:Schest(S,at,-8.,1.02*s,open=lambda q:P_(q,t-.2,1.1)),.95),shumac=(lambda S,at,s,C,t:Scandle(S,at,.85*s,.11*s,on=lambda q:P_(q,t,.5),reach=3.),1.0),dhalo=(lambda S,at,s,C,t:_jar(S,at,s,C,t),.95),kubbad=(lambda S,at,s,C,t:_balls(S,at,s,C),.9))
THING_SAY='qahwe coffee, keeg cake, sanwij sandwich, donut, cabitaan a drink, rooti croissant, hadiyad a gift that opens, nal a bulb that lights (idea), koob a cup of victory, guri a house, wadne a heart, xiddig a star, lacag stacks of gold coins that grow, quful a lock that opens, furaha a key, miisaan scales, saacad a clock, waqti an hourglass, buug a book that opens, geed a plant that grows, codbaahiye a microphone, dunida a globe, taleefan a phone, laptop, baabuur a car, diyaarad a plane, doon a dhow, sanduuq a chest with light in it, shumac a candle, dhalo a jar'
def _balls(S,at,s,C):
    n=Nest(S,at); n.put(ballm(.34*s,48),paint(C.acc,.14,.95),(0,.34*s,0)); n.put(ballm(.17*s,40),Skin('#FFC25A',rough=.25,metal=.8,emit=.10,coat=.3),(.36*s,.17*s,.22*s)); n.put(ballm(.11*s,36),paint(C.cream,.2,.8),(-.34*s,.11*s,.26*s)); return n
def _feed(C,wide=False):
    w,h=(640,400) if wide else (400,800); a=np.zeros((h,w,4),np.uint8); a[...,3]=255; sf,cv=on(a); cv.drawRect(skia.Rect.MakeWH(w,h),skia.Paint(Shader=lin((0,0),(w*.4,h),[cmix(C.w0,'#FFFFFF',.3),C.w1])))
    if wide: cv.drawRRect(rr(24,24,150,h-48,18),fill('#FFFFFF',.85)); [cv.drawRRect(rr(44,60+i*46,90+20*(i%2),14,7),fill(C.deep,.5)) for i in range(6)]; [cv.drawRRect(rr(196+(i%2)*214,24+(i//2)*180,200,164,18),fill(('#FFFFFF',C.acc,C.deep,'#FFFFFF')[i],.95)) for i in range(4)]
    else: cv.drawRRect(rr(24,70,w-48,250,28),fill(C.acc)); cv.drawCircle(w/2,195,56,fill('#FFFFFF',.95)); cv.drawPath(poly([(w/2-16,167),(w/2+32,195),(w/2-16,223)],True),fill(C.acc)); [cv.drawRRect(rr(24,352+i*138,w-48,118,24),fill('#FFFFFF',.95)) for i in range(3)]; [(cv.drawCircle(82,411+i*138,32,fill((C.deep,C.acc,C.w1)[i])),cv.drawRRect(rr(134,388+i*138,180,16,8),fill(C.deep,.7)),cv.drawRRect(rr(134,418+i*138,120,14,7),fill(C.deep,.35))) for i in range(3)]
    sf.flushAndSubmit(); return a[...,:3].copy()
def thing(S,name,at,size,C,t0):
    if name not in THINGS3: raise Bad('there is no thing "%s". Take one of: %s'%(name,', '.join(THINGS3)))
    return THINGS3[name][0](S,at,size,C,t0)
def heights(n): return THINGS3[n][1]
# ---------------------------------------------------------------- stations side by side in one place
class Hall:
    """D for a picture: D.S the place, D.P its colours, D.X where this station stands (metres to the right), D.M the group everything of it is put into; D.eye(at,to,t,d) moves the camera (relative to the station)"""
    def __init__(s,F,R,k):
        s.F,s.tall=F,F.tall; him=s.him=not F.faceless; SK=F.sk; s.step=SK.step[0 if s.tall else 1]; s.S=S=SK.scene(F,len(R),him); s.P=S.P; s.r=np.random.RandomState((F.sd+97*k)%(2**31)); s.legs=[]; s.ys={}; S.sway=getattr(SK,'sway',(.003,.22)); n0=len(S.items)
        for i,p in enumerate(R):
            s.p=p; s.k=i; s.X=i*s.step; s.first=True; a,b=len(S.items),len(S.lamps); s.dy=getattr(SK,'dy',0.) if him and s.tall else 0.; s.M=Nest(S,(s.X,s.dy,0)); p.R['fn'](s,p); g=(-1. if i==0 and p.t0<=0 else p.t0-1.2 if i else -9.,p.end+2.6)
            for q in S.items[a:]: q.gate=q.gate or g
            for q in S.lamps[b:]: q.setdefault('gate',g)
            if s.first: s.look()
        L=s.legs
        if him:
            X=[(a,d,e.to[0]) for a,d,e in ((q[0],q[1],q[2]) for q in L)]; h0=S.him.at
            if len(R)>1:      # his picture hangs on a rail and goes along with the camera
                xs=[(p.t0-.05,2.3 if s.tall else 2.,i*s.step) for i,p in enumerate(R)]
                def go(t): x=h0[0]; [x:=mix(x,h0[0]+v,GO(clamp((t-a)/d))) for a,d,v in xs[1:]]; return (x,h0[1],h0[2]),(0,0,0),1.
                S.him.move=go
            last=R[-1]; S.over=lambda im,e,t:his(S,im,e,t)
            if last.end<F.dur-.01 and not last.near: L.append((last.end-.10,2.1,None,{}))
            S.go(*[(a,d,e,dict(ease=GO,**o)) for a,d,e,o in L])
            if len(R)>1 and L and L[-1][2] is None: a,d=L[-1][0],L[-1][1]; pa=S.path; S.path=_Home(pa,S,a,d)
        else:
            a,d,e,o=L[0]; S.path=Trip(e,*[(a,d,q,dict(ease=GO,**o)) for a,d,q,o in L[1:]])
    def eye(s,at,to,t=None,d=None,fov=None,**o):
        """the first view of a picture is reached when it begins; the next ones at second t, slowly, over d seconds"""
        X=s.X; e=Eye((at[0]+X,at[1],at[2]),(to[0]+X,to[1],to[2]),fov or (30. if s.tall else 27.),0,None,.0); p=s.p
        if s.first: s.legs.append((p.t0-.05,2.1 if (s.him and not s.legs) else (2.2 if s.him and s.tall else 1.9) if s.legs else 0.,e,o)); s.first=False; s.e0=e
        else: s.legs.append((t,d or max(1.5,p.end+.6-t),e,o))
        return e
    def look(s,top=3.3,low=1.05,w=1.9,drift=True):
        """the usual view of a machine that stands between the heights low and top: with him above it (upright) or beside it (across), or alone"""
        p=s.p; sg=1 if s.r.rand()<.5 else -1; H_=top-low; c=(top+low)/2
        if s.him:
            if s.tall: a,b=((.24*sg,3.20,7.62),(0,3.05,0)),((.10*sg,3.16,7.30),(0,3.03,0))
            else: a,b=((-.50+.12*sg,2.44,6.95),(-.52,2.24,0)),((-.50+.04*sg,2.40,6.72),(-.52,2.24,0))
        elif s.tall: d=max(H_/.70,(w+.16)*16/9)/2/math.tan(math.radians(15)); y=c-.045*d*.536; a,b=((.42*sg,y+.32,d*1.06),(0,y,0)),((-.18*sg,y+.12,d*.965),(0,y,0))
        else: d=max(H_/.80,w/1.5)/2/math.tan(math.radians(13.5)); y=c-.03*d*.48; a,b=((.55*sg,y+.26,d*1.05),(0,y,0)),((-.22*sg,y+.08,d*.96),(0,y,0))
        s.eye(*a); drift and s.eye(*b,t=p.t0+2.05,d=max(2.,p.end+1.-p.t0-2.05))
class _Home:
    """back to his picture, wherever it hangs now"""
    def __init__(s,path,S,a,d): s.p,s.S,s.a,s.d,s.L=path,S,a,d,path.L[:-1]; s.q=Trip(path.a,*s.L)
    def __call__(s,t): return s.q(t) if t<=s.a else s.q(t).mix(s.S.front(),GO(clamp((t-s.a)/s.d)))
def hall(F,R,k):
    def mk(): mk.d=Hall(F,R,k); return mk.d.S
    y0=1694. if F.tall else 1002.; mk.him=not F.faceless; mk.far=False; mk.back=2.0
    def y(t):
        d=getattr(mk,'d',None); v=y0
        if d is None: return v
        for p in R:
            if p.t0+.2<=t: v=mix(v,d.ys.get(p.n,y0),smooth((t-p.t0-.2)/.8))
        return v
    mk.y=y; return mk
# ---------------------------------------------------------------- one picture = one place
class Stagehand:
    """D for a picture that has a place of its own: D.S the place, D.P its colours and materials (stand, letter, letter2, ink, plate, plateink, cream, acc, deep, gold …), the camera, letters, stands, plates"""
    def __init__(s,F,p,k): s.F,s.p,s.k,s.tall=F,p,k,F.tall; s.him=not F.faceless; s.S=S=F.sk.scene(F,p); s.P=S.P; s.nm=getattr(S,'nm','muuqaal'); s.dark=getattr(S,'dark',False); s.r=np.random.RandomState((F.sd+31*k)%(2**31)); s.ys=None; S.path=None; p.R['fn'](s,p); S.path is None and s.cam()
    def cam(s,a=None,b=None,fov=30.,t1=None):
        """from a to b, slowly, over the whole picture. a,b=(at,to)"""
        T=s.p; d=6.05; sd=1 if s.r.rand()<.5 else -1
        a=a or ((.42*sd,1.86,d+.55),(0,1.30,0)); b=b or ((-.22*sd,1.50,d-.30),(0,1.36,0)); bl_=.026 if s.dark else .007; f=lambda q:Eye(q[0],q[1],fov,0,None,bl_); L=T.end+1.2-T.t0; s.S.path=Trip(f(a),(T.t0-.2,L+.6,f(b),dict(ease=SOFT)))
    def word(s,txt,at,h,w,t,how='stand',skin=None,font=None,step=None):
        """a word of real letters, made to fit w metres; at = the middle of its foot"""
        f=font or s.P.f[0]; k=1/70.; W_=(tw(txt,f,100.)+3.*(len(txt)-1))*k; h=min(h,w/max(W_,.01)); return Sword(s.S,txt,at,h,f,h*.24,skin or s.P.letter,how,t,step=step or min(.07,.6/max(1,len(txt))),d=.60)
    def kicker(s,txt,at,w,t,h=.105,col=None):
        """a small line of printed letters that stands in the air above a word"""
        P=s.P; f=P.f[1]; W_=tw(txt.upper(),f,h*100/.72,.16)/100; h=h*min(1.,w/W_); W_=min(W_,w); im=printed(W_*100+6,h*100+6,lambda cv:cv.drawPath(tpath(txt.upper(),f,h*100/.72,W_*50+3,h*100+3,'c',.16),fill(col or (P.ink if not s.dark else '#FFE2B0'))),12.); k=Nest(s.S,move=lambda q:((at[0],at[1]-.10*(1-P_(q,t,.7)),at[2]),(0,0,0),1.) if q>t else None); k.put(card(W_+.06,h+.06),Skin(img=im,cut=True,rough=.6,emit=.35 if s.dark else 0.,two=True),(0,h/2,0),shadow=False); return k
    def side(s,names,t):
        """two smaller things on side stands, half out of the picture: the stage is never empty"""
        L=list(names)[:2]; D_=['geed','kubbad']; s.r.shuffle(D_)
        while len(L)<2: L.append(next(q for q in D_ if q not in L))
        x=.80 if s.tall else 0.; ps=[(-x,0,-.72,.34,.50),(x+.03,0,-.60,.38,.32)] if s.tall else [(-2.35,0,-.70,.40,.50),(-.05,0,-.85,.36,.34)]
        for (a,b,c,r_,h_),n in zip(ps,L): m=s.podium(r_,h_,(a,b,c)); thing(s.S,n,(a,h_,c),.52,s.P,t+.3)
    def word_on(s,n,txt,h,w,skin=None):
        """a number or a word of real letters that rides on something"""
        f=s.P.f[0]; W_=(tw(txt,f,100.)+3.*(len(txt)-1))/70.; h=min(h,w/max(W_,.01)); g=Sword(s.S,txt,(0,0,0),h,f,h*.24,skin or s.P.letter,'still'); ride(g,n,(0,0,0)); return g
    def podium(s,r=.80,h=.20,at=(0,0,0)):
        m=Nest(s.S,at); m.put(podium(r,h),s.P.stand); m.put(lathe([(r+.012,h*.42),(r+.022,h*.42+.004),(r+.022,h*.42+.020),(r+.012,h*.42+.024)],72),gold(s.P.gold)); return m
    def plate(s,txt,at,w,t=None,h=.17,col=None,ink=None,n=None,size=None,z=0.):
        """a small plate with a word; comes up at t"""
        P=s.P; f=P.f[1] if not s.dark else P.f[0]; w=max(.34,min(w,tw(txt,f,h*52,.06)/100+.16)); N_=n or Nest(s.S,at,move=(lambda t_:((at[0],at[1]-.32*(1-P_(t_,t,.7)),at[2]),(0,0,0),1.) if t_>t else None) if t is not None else None); N_.put(box(w,h,.020,.008),paint(col or P.plate,.25,.5)); fz=fit(txt,f,h*52,w*100-9,.06); face_(N_,w-.012,h-.012,lambda cv:cv.drawPath(tpath(txt,f,fz,0,fz*.355,'c',.06),fill(ink or P.plateink)),(0,h/2,.0105),14.,col or P.plate,.28); return N_
    def eyes(s,a,b,fov=None,t=None,blur=.006):
        """slowly from a to b over the whole picture; a,b=(at,to)"""
        p=s.p; f=lambda q:Eye(q[0],q[1],fov or (30. if s.tall else 27.),0,None,blur); s.S.path=Trip(f(a),(p.t0-.2 if t is None else t,p.end+1.4-p.t0,f(b),dict(ease=SOFT)))
SOFT=bez(.42,.0,.42,1.)
def _roundfoot(F,f,z,n=520,cy=.44):
    """a round piece of the footage around the face"""
    fx,fy=F.face; r=min(F.W,F.H)/2/z; k=n/(2*r); a=cv2.warpAffine(f,np.float32([[k,0,n/2-fx*k],[0,k,n*cy-fy*k]]),(n,n),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); y,x=np.mgrid[0:n,0:n]+.5; return np.ascontiguousarray(np.dstack([a,(np.clip(n/2-1-np.hypot(x-n/2,y-n/2)+.5,0,1)*255).astype(np.uint8)]))
def stage(F,R,k):
    p=R[0]
    def mk(): mk.d=Stagehand(F,p,k); return mk.d.S
    y0=1690. if F.tall else 1000.; mk.him=False; mk.far=False; mk.back=F.sk.into[1] if isinstance(F.sk.into,tuple) else 1.25; mk.y=lambda t:(getattr(mk,'d',None) and mk.d.ys) or y0; return mk
# ---------------------------------------------------------------- a picture that builds its whole world itself: it returns the World (or a Later)
class Whole:
    def __init__(s,F,p,k): s.F,s.p,s.k,s.tall,s.him,s.ys=F,p,k,F.tall,not F.faceless,None; s.r=np.random.RandomState((F.sd+31*k)%(2**31))
def whole(F,R,k):
    p=R[0]
    def mk(): mk.d=D=Whole(F,p,k); S=p.R['fn'](D,p); return S.done() if isinstance(S,Later) else S
    y0=1690. if F.tall else 1000.; mk.him=False; mk.far=False; mk.back=F.sk.into[1] if isinstance(F.sk.into,tuple) else 1.25; mk.y=lambda t:(getattr(mk,'d',None) and mk.d.ys) or y0; return mk
