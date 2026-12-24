"""Ready pictures in space (3D): bright stages, a dark shining table, a wall of oak. Every picture is a place of its own with one large thing that does something on the word.
Made from the films the owner of Fandhaal chose; the words, things, colours and the speaker are slots."""
from .plan import *
from .food import *
from .turns import soft
F_=dict(muuqaal=('unbounded-600','onest-700'),habeen=('marcellus-400','urbanist-500'),geedo=('big-shoulders-display-800','sofia-sans-condensed-600'))
_run=P
class Goob:
    """the colours and materials of a place; called like P(t,t0,d,ease) it is the usual 0..1"""
    def __call__(s,*a): return _run(*a)
def _pal(F,sd,G):
    """colours of the place from the footage (or the sent colours)"""
    c=F.col; r=np.random.RandomState(sd%(2**31)); h1=c.h1; o=c.second if c.light or chroma_(c.second)>.045 else c.other[2]; h2=_hue(o); P=Goob(); P.h=G.get('hue') if G.get('hue') is not None else (h2 if c.light else h1); P.h=float(P.h); pk=lambda h:h>300 or h<38; P.h=P.h if not pk(P.h) else (h1 if c.light else h2) if not pk(h1 if c.light else h2) else 78.      # no pink rooms: the other colour of the footage, or cream
    H_=P.h; P.wall=hx(.86,.052,H_); P.w0=hx(.915,.034,H_); P.w1=hx(.80,.082,H_-6); P.floor=hx(.835,.064,H_); P.cream='#FFF4E8' if not 180<H_<300 else '#F6F7FB'; P.gold='#E9B64E'; P.dark=hx(.235,.045,H_); P.deep=hx(.38,.085,H_); d_=abs((h2-H_+180)%360-180); a=h2 if d_>38 and not c.light else (28.,H_+185,20.)[r.randint(3)]%360; a=a if not 95<a<200 else 45.; a=24. if a>305 or a<14 else a; P.acc=hx(.64 if not 60<a<100 else .74,.165,a); P.acc2=hx(.50,.13,(H_+150)%360); P.r=r; P.warm='#FFE0AE'
    P.n0,P.n1,P.n2=hx(.30,.050,h1),hx(.27,.045,(h1+25)%360),hx(.33,.105,h2 if abs((h2-h1+180)%360-180)>35 else (h1+60)%360); P.rimA=hx(.62,.19,h2 if abs((h2-h1+180)%360-180)>35 else (h1+75)%360); P.rimB=hx(.62,.15,h1 if 180<h1<310 else 255.); P.table=hx(.235,.075,h2 if abs((h2-h1+180)%360-180)>35 else h1); return P
def chroma_(c):
    from vpf.g import rgb2lch; return float(rgb2lch(np.array(bgr8(c)[::-1],float)/255.)[1])
def _hue(c):
    import colorsys; b,g,r=[v/255. for v in bgr8(c)]; return colorsys.rgb_to_hls(float(r),float(g),float(b))[0]*360
SETS=('muuqaal','habeen','geedo')
SET_SAY=dict(muuqaal='a bright stage, waves of colour with light behind them, gold rims',habeen='a dark table that mirrors, a coloured wall far out of focus',geedo='a wall of oak slats in daylight, cream, brass')
# ---------------------------------------------------------------- the places
def _set(F,name,sd,G):
    P=_pal(F,sd,G)
    if name=='muuqaal':
        S=World(F,env=around('#FFFAF6','#EFE2DA','#B79A90',.92,[((-.55,.72,.55),13,14,'#FFFFFF',3.4),((.85,.35,.5),8,16,'#FFE6CC',1.5)]),fill=.44,shine=.80); S.add(wall(16,9),P2_(P.wall,.8,0),(0,0,-1.95)); n=7
        for i in range(n):
            x=np.linspace(-4.6,4.6,190); ph=i*1.35+P.r.rand()*.4; yy=.95+i*.50+.105*np.sin(x*1.75+ph)+.045*np.sin(x*3.1-ph*1.4); c=cmix(P.w0,P.w1,i/(n-1)); zz=-1.75-.03*i; v=np.linspace(0,1,5); P_=np.stack([np.repeat(x[None],5,0),yy[None]+.62*v[:,None],zz+.13*(1-v[:,None])**1.6+0*x[None]],-1); S.add(grid(P_[::-1]),P2_(c,.62,.08)); lo=np.stack([np.repeat(x[None],3,0),np.repeat(yy[None],3,0)-np.array([0,.006,0])[:,None],zz+.13-np.array([0,.03,.13])[:,None]+0*x[None]],-1); S.add(grid(lo),P2_(c,.6)); S.add(tube(np.c_[x,yy-.012,np.full_like(x,zz+.030)],.011,6),glow(P.warm,2.3),shadow=False)
        [S.lamp((x,.95+j*1.02+.02,-1.41),'#FFD9A6',.42,1.05) for j in range(3) for x in ((-.75,.75) if F.tall else (-2.1,-.7,.7,2.1))]; a=np.linspace(0,np.pi/2,14); S.add(grid(np.stack([np.stack([np.full(14,x),.42-.42*np.sin(a),-1.40-.42*np.cos(a)+0*a],-1) for x in np.linspace(-8,8,3)],1)),P2_(P.floor,.55,.15)); S.add(floor(16,9),P2_(P.floor,.50,.20),(0,0,3.1)); S.sun((.50,-.80,-.62),'#FFF6EC',1.70,.034,3.4 if F.tall else 4.6); S.look=dict(vig=.10,bloom=.04,exp=.93,con=1.12); S.sway=(.003,.22); S.ao=(.28,.80)
        P.stand=P2_(P.cream,.42,.25); P.letter=P2_(P.acc,.22,.7); P.letter2=P2_(P.deep,.3,.5); P.ink=P.dark; P.plate=P.dark; P.plateink='#FFE7B4'
    elif name=='habeen':
        def f(d):
            y=d[...,1:2]; o=bl(P.n1,.55)+(bl(P.n0,.75)-bl(P.n1,.55))*np.clip(y,0,1)**.8+(bl('#140E14',.6)-bl(P.n1,.55))*np.clip(-y,0,1)**.5
            for c,w_,h_,col,s,ro in (((-.75,.75,.65),.42,.62,'#F3F1FF',5.2,8),((.95,.25,.05),.30,.95,P.rimA,3.4,0),((-.95,.10,-.30),.25,.9,P.rimB,2.4,0),((.35,.95,.25),.5,.18,'#FFE9D2',2.6,20)): o=o+_boxlight(d,c,w_,h_,.06,ro)[...,None]*bl(col,s)
            return o*.62
        S=World(F,env=Env(f),fill=.62,shine=1.); q=int(150*.5); n,m=12*q,6*q; x=np.linspace(0,1,n)[None,:,None]; y=np.linspace(0,1,m)[:,None,None]; a,b,c=[np.array(bgr8(v),np.float32) for v in (P.n0,P.n1,P.n2)]; C=a+(b-a)*np.clip(x/.55,0,1)+(c-b)*np.clip((x-.50)/.5,0,1)**1.5; g=tex.fb(1024,sc=5,oc=6,seed=4); g=cv2.resize(g,(n,m)); C=C*(.90+.34*(g[...,None]-.35))*(1.12-.35*y); S.add(card(12,6),Skin(img=np.ascontiguousarray(np.clip(C,0,255).astype(np.uint8)),bump=g,bk=.006,rough=.88),(0,2.4,-3.4))
        for a_,b_,n_ in (((-3.8,3.75,-3.15),(1.4,3.45,-3.2),13),((-1.0,3.15,-3.1),(4.0,3.80,-3.1),13)): Sbulbs(S,a_,b_,n=n_,drop=.42,col='#FFC27A',k=5.5,r=.045,light=0.)
        S.mirror=0.; S.add(floor(14,7),Skin(P.table,rough=.17,coat=.7,mirror=.48),(0,0,.2)); S.sun((.52,-.72,-.62),'#FFF3E8',1.15,.045,3.6); S.sun((-.80,-.42,.46),P.rimA,1.75,.03,3.6); S.sun((.80,-.40,.52),P.rimB,1.65,.03,3.6); S.look=dict(vig=.26,bloom=.07,exp=1.02,con=1.06); S.sway=(.003,.22); S.ao=(.5,.8)
        P.stand=paint('#F6F1EA',.16,.95); P.letter=Skin('#FFC25A',rough=.27,metal=.86,emit=.16,coat=.3); P.letter2=paint('#F6F1EA',.16,.95); P.ink=P.deep; P.plate='#F6F1EA'; P.plateink=hx(.36,.11,P.h if 200<P.h<300 else 262.); P.cream='#F6F1EA'
    else:
        S=World(F,env=around('#FFFBF4','#EADCC8','#A98F72',.95,[((-.6,.7,.5),12,14,'#FFFFFF',3.2),((.8,.4,.5),8,16,'#FFEBD2',1.6)]),fill=.50,shine=.9); o=oak(size=1.3); S.add(wall(16,7),paint('#241A12',.8,0),(0,0,-1.62)); w=9.6; n=64; S.add(merge(*[(box(.098,5.4,.05,.008),((i-(n-1)/2)*.150,0,-1.56)) for i in range(n)]),o); S.add(floor(16,9),boards('#D9B88F','#A67C54',1.7),(0,0,2.6)); S.add(box(16,.10,.05,.01),o,(0,0,-1.50)); S.sun((.55,-.72,-.60),'#FFF3E0',2.05,.022,3.6 if F.tall else 4.8); S.look=dict(vig=.14,bloom=.05,exp=.95,con=1.10); S.sway=(.003,.22); S.ao=(.42,.82)
        P.stand=Skin('#F7EBD6',rough=.25,coat=.5); P.letter=Skin('#F6BD55',rough=.30,metal=.72,emit=.14,coat=.35); P.letter2=paint('#2F5B45',.3,.5); P.ink='#2B2018'; P.plate='#17130F'; P.plateink='#F0C262'; P.cream='#F7EBD6'; P.acc='#C0452E'; P.deep='#2F5B45'; P.gold='#D8A43E'
    P.f=F_[name]; S.P=P; return S
def _boxlight(d,c,w_,h_,soft=.05,roll=0.):
    sst=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); f=unit(c); r=unit(np.cross([0,1,0],f)); u=np.cross(f,r); a=math.radians(roll); r,u=r*math.cos(a)+u*math.sin(a),u*math.cos(a)-r*math.sin(a); z=d@f; x,y=(d@r)/np.maximum(z,1e-3),(d@u)/np.maximum(z,1e-3); return (z>0)*(1-sst(w_-soft,w_+soft,np.abs(x)))*(1-sst(h_-soft,h_+soft,np.abs(y)))
class Stagehand:
    """one picture in space: the place, the times, the camera"""
    def __init__(s,F,p,k):
        s.F,s.p,s.tall=F,p,F.tall; G=F.design; nm=G.get('set') or ''; nm=nm if nm in SETS else (('muuqaal','geedo') if F.col.light else ('habeen','muuqaal'))[F.sd%2]; s.S=_set(F,nm,F.sd+7,G); s.nm=nm; s.P=s.S.P; s.r=np.random.RandomState((F.sd+31*k)%(2**31)); s.ys=None; p.R['fn'](s,p)
        if isinstance(s.S.path,Trip) and s.S.path.L==(): s.cam()
    def cam(s,a=None,b=None,fov=30.,t1=None):
        """from a to b, slowly, over the whole picture. a,b=(at,to)"""
        T=s.p; d=6.05; sd=1 if s.r.rand()<.5 else -1
        a=a or ((.42*sd,1.86,d+.55),(0,1.30,0)); b=b or ((-.22*sd,1.50,d-.30),(0,1.36,0)); bl_=.026 if s.nm=='habeen' else .007; f=lambda q:Eye(q[0],q[1],fov,0,None,bl_); L=T.end+1.2-T.t0; s.S.path=Trip(f(a),(T.t0-.2,L+.6,f(b),dict(ease=SOFT)))
    def word(s,txt,at,h,w,t,how='stand',skin=None,font=None,step=None):
        """a word of real letters, made to fit w metres; at = the middle of its foot"""
        f=font or s.P.f[0]; k=1/70.; W_=(tw(txt,f,100.)+3.*(len(txt)-1))*k; h=min(h,w/max(W_,.01)); return Sword(s.S,txt,at,h,f,h*.24,skin or s.P.letter,how,t,step=step or min(.07,.6/max(1,len(txt))),d=.60)
    def kicker(s,txt,at,w,t,h=.105,col=None):
        """a small line of printed letters that stands in the air above a word"""
        P=s.P; f=P.f[1]; W_=tw(txt.upper(),f,h*100/.72,.16)/100; h=h*min(1.,w/W_); W_=min(W_,w); im=printed(W_*100+6,h*100+6,lambda cv:cv.drawPath(tpath(txt.upper(),f,h*100/.72,W_*50+3,h*100+3,'c',.16),fill(col or (P.ink if s.nm!='habeen' else '#FFE2B0'))),12.); k=Nest(s.S,move=lambda q:((at[0],at[1]-.10*(1-P_(q,t,.7)),at[2]),(0,0,0),1.) if q>t else None); k.put(card(W_+.06,h+.06),Skin(img=im,cut=True,rough=.6,emit=.35 if s.nm=='habeen' else 0.,two=True),(0,h/2,0),shadow=False); return k
    def side(s,names,t):
        """two smaller things on side stands, half out of the picture: the stage is never empty"""
        L=list(names)[:2]; D_=['geed','kubbad']; s.r.shuffle(D_)
        while len(L)<2: L.append(next(q for q in D_ if q not in L))
        x=.80 if s.tall else 0.; ps=[(-x,0,-.72,.34,.50),(x+.03,0,-.60,.38,.32)] if s.tall else [(-2.35,0,-.70,.40,.50),(-.05,0,-.85,.36,.34)]
        for (a,b,c,r_,h_),n in zip(ps,L): m=s.podium(r_,h_,(a,b,c)); thing(s.S,n,(a,h_,c),.52,s.P,t+.3)
    def word_on(s,n,txt,h,w):
        """a number or a word of real letters that rides on something"""
        f=s.P.f[0]; W_=(tw(txt,f,100.)+3.*(len(txt)-1))/70.; h=min(h,w/max(W_,.01)); g=Sword(s.S,txt,(0,0,0),h,f,h*.24,s.P.letter,'still'); ride(g,n,(0,0,0)); return g
    def podium(s,r=.80,h=.20,at=(0,0,0)):
        m=Nest(s.S,at); m.put(podium(r,h),s.P.stand); m.put(lathe([(r+.012,h*.42),(r+.022,h*.42+.004),(r+.022,h*.42+.020),(r+.012,h*.42+.024)],72),gold(s.P.gold)); return m
    def plate(s,txt,at,w,t=None,h=.17,col=None,ink=None,n=None,size=None,z=0.):
        """a small plate with a word; comes up at t"""
        P=s.P; f=P.f[1] if s.nm!='habeen' else P.f[0]; w=max(.34,min(w,tw(txt,f,h*52,.06)/100+.16)); N_=n or Nest(s.S,at,move=(lambda t_:((at[0],at[1]-.32*(1-P_(t_,t,.7)),at[2]),(0,0,0),1.) if t_>t else None) if t is not None else None); N_.put(box(w,h,.020,.008),paint(col or P.plate,.25,.5)); fz=fit(txt,f,h*52,w*100-9,.06); face_(N_,w-.012,h-.012,lambda cv:cv.drawPath(tpath(txt,f,fz,0,fz*.355,'c',.06),fill(ink or P.plateink)),(0,h/2,.0105),14.,col or P.plate,.28); return N_
def P_(t,t0,d=.8): return ENTER(clamp((t-t0)/d))
def place(F,R,k):
    p=R[0]
    def mk(): mk.d=Stagehand(F,p,k); return mk.d.S
    y0=1690. if F.tall else 1000.
    mk.him=False; mk.back=.55; mk.y=lambda t:(getattr(mk,'d',None) and mk.d.ys) or y0; return mk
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
# ================================================================ the things that can stand on a stage
def _gift(S,at,s,C,t0):
    n=Nest(S,at); w=.62*s; n.put(box(w,w*.72,w,.012),paint(C.acc,.35,.4)); [n.put(b,paint(C.cream,.3,.5),q) for b,q in ((box(w*.16,w*.725,w+.008,.004),(0,0,0)),(box(w+.008,w*.725,w*.16,.004),(0,0,0)))]; L=n.nest(move=lambda t:((0,w*.72+.30*s*P_(t,t0,1.0),-.22*s*P_(t,t0,1.0)),(-38*P_(t,t0,1.0),0,8*P_(t,t0,1.)),1.)); L.put(box(w*1.08,w*.17,w*1.08,.012),paint(C.acc,.35,.4)); [L.put(b,paint(C.cream,.3,.5)) for b in (box(w*.16,w*.174,w*1.09,.004),box(w*1.09,w*.174,w*.16,.004))]
    for sg in (-1,1): a=np.linspace(0,2*np.pi,40); q=np.c_[sg*(w*.20-w*.20*np.cos(a)),w*.17+w*.11+w*.13*np.sin(a),0*a]; L.put(tube(q,w*.035,10),paint(C.cream,.3,.5))
    l=n.lamp((0,w*.7,0),'#FFD488',lambda t:1.6*P_(t,t0,.8),1.4); return n
def _bulb(S,at,s,C,t0):
    n=Nest(S,at); g=n.put(lathe([(.05*s,.34*s),(.12*s,.42*s),(.26*s,.62*s),(.31*s,.80*s),(.27*s,.98*s),(.15*s,1.10*s),(1e-4,1.135*s)],56),glass('#FFF6E0',.20)); n.put(lathe([(1e-4,.02*s),(.06*s,.02*s),(.10*s,.07*s),(.115*s,.10*s),(.108*s,.13*s),(.118*s,.16*s),(.108*s,.19*s),(.118*s,.22*s),(.108*s,.25*s),(.118*s,.28*s),(.10*s,.33*s),(.05*s,.35*s)],48),gold('#D9B25E')); u=np.linspace(-1,1,60); fi=n.put(tube(np.c_[.11*s*u,(.74+.05*np.cos(u*14))*s,0*u],.008*s,8),glow('#FFC46A',7.),shadow=False); f=lit(fi,lambda t:P_(t,t0,.35)*(.94+.06*math.sin(t*23)),.04); S.ticks.append(f); hl=n.put(ballm(.215*s,40),Skin('#FFB24E',emit=2.2,al=.42,soft=True),(0,.78*s,0),shadow=False); S.ticks.append(lit(hl,lambda t:P_(t,t0,.5),0.)); S.ticks.append(lambda t:setattr(hl,'on',hl.on and t>t0)); [n.put(tube([(sg*.11*s,.74*s,0),(sg*.045*s,.36*s,0)],.005*s,6),steel()) for sg in (-1,1)]; n.lamp((0,.76*s,.1),'#FFC98A',lambda t:3.2*P_(t,t0,.5),3.2*s); return n
def _trophy(S,at,s,C,t0):
    n=Nest(S,at); g=gold('#EDB94E'); n.put(lathe([(1e-4,.0),(.21*s,.0),(.21*s,.10*s),(.17*s,.115*s),(1e-4,.115*s)],56),paint('#1A1416',.25,.6)); n.put(lathe([(1e-4,.115*s),(.13*s,.12*s),(.06*s,.18*s),(.04*s,.30*s),(.06*s,.38*s),(.20*s,.48*s),(.29*s,.66*s),(.31*s,.90*s),(.325*s,.92*s),(.30*s,.93*s),(.27*s,.70*s),(1e-4,.52*s)],72),g.but(two=True))
    for sg in (-1,1): a=np.linspace(-1.35,1.35,30); n.put(tube(np.c_[sg*(.27*s+.19*s*np.cos(a)),.72*s+.17*s*np.sin(a),0*a],.022*s,10),g)
    n.put(puff(star_(100.),.0021*s,.03*s),paint(C.acc,.3,.6),(0,.70*s,.285*s)); n.move=lambda t:(at,(0,-28+28*P_(t,t0-.2,1.4),0),1.); return n
def _house(S,at,s,C,t0):
    n=Nest(S,at); w,h,d=.86*s,.56*s,.66*s; n.put(box(w,h,d,.006),paint(C.cream,.6,.15)); n.put(gable(w,.34*s,d,.09*s,.03*s),paint(C.acc,.45,.25),(0,h,0)); n.put(box(.17*s,.30*s,.02,.004),paint(C.deep,.35,.4),(0,0,d/2)); n.put(ballm(.013*s,12),gold(),(.055*s,.15*s,d/2+.016))
    for x in (-.27*s,.27*s): n.put(box(.20*s,.20*s,.014,.003),paint('#FFFFFF',.4,.2),(x,.22*s,d/2)); g=n.put(card(.16*s,.16*s),glow('#FFD488',2.6),(x,.32*s,d/2+.009),shadow=False); S.ticks.append(lit(g,lambda t,x=x:P_(t,t0+(.25 if x>0 else 0),.5),.10)); n.put(merge((box(.008*s,.16*s,.004),(x,.24*s,d/2+.012)),(box(.16*s,.008*s,.004),(x,.316*s,d/2+.012))),paint('#FFFFFF',.4,.2))
    n.put(box(.11*s,.26*s,.11*s,.004),paint('#A8583C',.7,0),(.24*s,h+.10*s,-.06*s)); return n
def _heart(S,at,s,C,t0):
    n=Nest(S,at); n.put(puff(heart(100.),.0085*s,.30*s),paint(C.acc if _hue(C.acc)<30 or _hue(C.acc)>330 else '#D3263C',.16,.95),(0,.44*s,0)); beat=lambda t:(lambda u:.07*math.exp(-u*7)*math.sin(u*22)+.05*math.exp(-max(0,u-.28)*7)*(u>.28))((t-t0)%1.05) if t>t0 else 0.; n.move=lambda t:(at,(0,-16*math.cos((t-t0)*.7),0),1+beat(t)); return n
def _star(S,at,s,C,t0): n=Nest(S,at); n.put(puff(star_(100.),.0085*s,.22*s),gold('#F2BE50'),(0,.46*s,0)); n.move=lambda t:(at,(0,-50+50*P_(t,t0-.3,1.6)+6*math.sin(t*.8),0),1.); return n
def _lift(n,at,rot=0.): n.at=at; n.rot=(0,rot,0); return n
def _coins(S,at,s,C,t0):
    j=Sjar(S,at,0.,.80*s,.30*s,level=0.001,what=gold('#EDB94E'),lid=False); r=np.random.RandomState(4); g=Skin('#E79A22',rough=.30,metal=.82,emit=.05,coat=.3)
    for l in range(9):
        m=[(coin3(.085*s,.016*s).moved(rot=(r.randn()*16,r.rand()*360,r.randn()*16)),((.155*s*math.sqrt(r.rand()))*math.cos(q_),0,(.155*s*math.sqrt(r.rand()))*math.sin(q_))) for q_ in np.linspace(0,6.28,9)+r.rand()]; j.put(merge(*m),g,(0,(.045+.052*l)*s,0),move=lambda t,l=l:((0,(.045+.052*l)*s,0),(0,40*l,0),1.) if t>t0-.35+l*.17 else None)
    for i in range(12):
        a,q=r.rand()*6.28,.16*s*r.rand(); t1=t0-.15+i*.14; y1=(.12+.05*i)*s; n=Nest(S,move=lambda t,t1=t1,a=a,q=q,y1=y1:((at[0]+q*math.cos(a),at[1]+max(y1,1.55*s-4.2*max(0,t-t1+.45)**2),at[2]+q*math.sin(a)),((t-t1)*420%360,30*a,(t-t1)*200%360),1.) if -.45<t-t1<.16 else None); n.put(coin3(.085*s,.016*s),gold('#EDB94E'))
    return j
THINGS3=dict(      # name=(function(S,at,size,palette,second of the event), height at size 1)
  qahwe=(lambda S,at,s,C,t:coffee(Nest(S,at),1.7*s),1.05),keeg=(lambda S,at,s,C,t:cake(Nest(S,at,-14.),1.42*s),1.0),sanwij=(lambda S,at,s,C,t:sandwich(Nest(S,at,-8.),1.02*s),1.0),donut=(lambda S,at,s,C,t:donut(Nest(S,at,10.),1.5*s),.42),cabitaan=(lambda S,at,s,C,t:juice(Nest(S,at),1.12*s),1.1),rooti=(lambda S,at,s,C,t:croissant(Nest(S,at,-20.),1.35*s),.45),
  hadiyad=(lambda S,at,s,C,t:_gift(S,at,1.05*s,C,t),.95),nal=(lambda S,at,s,C,t:_bulb(S,at,1.0*s,C,t),1.13),koob=(lambda S,at,s,C,t:_trophy(S,at,1.12*s,C,t),1.05),guri=(lambda S,at,s,C,t:_house(S,at,1.12*s,C,t),1.0),wadne=(lambda S,at,s,C,t:_heart(S,at,1.05*s,C,t),.92),xiddig=(lambda S,at,s,C,t:_star(S,at,1.05*s,C,t),.95),lacag=(lambda S,at,s,C,t:_coins(S,at,1.15*s,C,t),.95),
  quful=(lambda S,at,s,C,t:Slock(S,at,-8.,.92*s,open=lambda q:P_(q,t,.7)),1.0),furaha=(lambda S,at,s,C,t:Skey(S,(at[0],at[1]+.55*s,at[2]),(0,0,58.),1.15*s),1.1),miisaan=(lambda S,at,s,C,t:Sscales(S,at,0.,1.12*s,tilt=lambda q:-13*P_(q,t-.2,1.6)),1.12),saacad=(lambda S,at,s,C,t:Sclock(S,(at[0],at[1]+.52*s,at[2]),0.,.50*s,time=lambda q:9.2+max(0,q-t+.6)*.8,legs=True),1.04),waqti=(lambda S,at,s,C,t:Shourglass(S,at,0.,1.08*s,run=lambda q:clamp(.12+(q-t+1.)*.11)),1.08),
  buug=(lambda S,at,s,C,t:Sbook(S,at,-10.,.62*s,.84*s,open=lambda q:.12+.88*P_(q,t-.5,1.3),tilt=34.,turn=(t+.9,t+1.5)),.55),geed=(lambda S,at,s,C,t:Splant(S,at,0.,1.15*s,grow=lambda q:.12+.88*P_(q,t-.3,2.0)),1.15),codbaahiye=(lambda S,at,s,C,t:Smic(S,at,18.,1.20*s),1.2),dunida=(lambda S,at,s,C,t:Sglobe(S,at,0.,.44*s,spin=lambda q:15.*(q-t-1.0),sea=C.deep,lon=40.),1.15),taleefan=(lambda S,at,s,C,t:Sphone(S,(at[0],at[1]+.60*s,at[2]),-14.,1.16*s,img=_feed(C)),1.18),laptop=(lambda S,at,s,C,t:Slaptop(S,at,-12.,1.05*s,open=lambda q:.15+.85*P_(q,t-.4,1.2),img=_feed(C,True)),.75),
  baabuur=(lambda S,at,s,C,t:Scar(S,at,-24.,1.22*s,col=C.acc),.55),diyaarad=(lambda S,at,s,C,t:Splane(S,(at[0],at[1]+.62*s,at[2]),0.,1.25*s,stripe=C.acc,move=lambda q:((at[0]+1.6*(1-P_(q,t-.6,1.8)),at[1]+.62*s+.8*(1-P_(q,t-.6,1.8))+.03*math.sin(q*1.7),at[2]),(6*math.sin(q*.9),200,8*(1-P_(q,t-.6,1.8))),1.)),.9),doon=(lambda S,at,s,C,t:Sdhow(S,at,-20.,.38*s,lamp=False),1.2),sanduuq=(lambda S,at,s,C,t:Schest(S,at,-8.,1.02*s,open=lambda q:P_(q,t-.2,1.1)),.95),shumac=(lambda S,at,s,C,t:Scandle(S,at,.85*s,.11*s,on=lambda q:P_(q,t,.5),reach=3.),1.0),dhalo=(lambda S,at,s,C,t:Sjar(S,at,0.,.95*s,.32*s,level=lambda q:.75*P_(q,t-.4,1.6),what=paint(C.acc,.5,.3)),.95),kubbad=(lambda S,at,s,C,t:_balls(S,at,s,C),.9))
THING_SAY='qahwe coffee, keeg cake, sanwij sandwich, donut, cabitaan a drink, rooti croissant, hadiyad a gift that opens, nal a bulb that lights (idea), koob a cup of victory, guri a house, wadne a heart, xiddig a star, lacag a jar that fills with coins, quful a lock that opens, furaha a key, miisaan scales, saacad a clock, waqti an hourglass, buug a book that opens, geed a plant that grows, codbaahiye a microphone, dunida a globe, taleefan a phone, laptop, baabuur a car, diyaarad a plane, doon a dhow, sanduuq a chest with light in it, shumac a candle, dhalo a jar'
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
# ================================================================ the pictures
@pic('3D','one thing that carries the sentence: a product, a gift, an idea, a house, a lock, a book, time, love, success … (see THINGS); two smaller things beside it','a stage, one large thing that does something on the word, two small ones, a word of real letters',least=2.6,thing=('hadiyad',12),word=('',12),label=('',22),beside=([],(12,0,2)))
def saxan(D,p):
    S,P=D.S,D.P; x=0. if D.tall else -1.18; t0=min(p.T('word',.35) if p.o['word'] else p.t0+1.2,max(p.lo+.6,p.hi-.7)); D.podium(.78,.22,(x,0,.06)); nm=p.o['thing']; H_=THINGS3.get(nm,(0,1.))[1]; thing(S,nm,(x,.22,.08),1.24/max(.92,H_) if H_>.6 else 1.38,P,t0); D.side(p.o['beside'],t0); w=p.o['word']
    if w: t1=max(p.t0+.75,t0-.35); D.word(w,(0,1.86 if p.o['label'] else 1.98,-1.05) if D.tall else (1.30,.86,-.55),.50,1.86 if D.tall else 2.30,t1); p.o['label'] and D.kicker(p.o['label'],(0,2.53,-1.05) if D.tall else (1.30,1.62,-.55),1.9,t1+.45)
    D.cam(((.42,1.92,6.55),(0,1.26,0)),((-.20,1.52,5.80),(0,1.32,0))) if D.tall else D.cam(((.5,1.75,6.5),(0,1.05,0)),((-.2,1.42,5.8),(0,1.04,0)),27.)
def _roundfoot(F,f,z,n=520,cy=.44):
    fx,fy=F.face; r=min(F.W,F.H)/2/z; k=n/(2*r); a=cv2.warpAffine(f,np.float32([[k,0,n/2-fx*k],[0,k,n*cy-fy*k]]),(n,n),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); y,x=np.mgrid[0:n,0:n]+.5; return np.ascontiguousarray(np.dstack([a,(np.clip(n/2-1-np.hypot(x-n/2,y-n/2)+.5,0,1)*255).astype(np.uint8)]))
def _window(D,at,r):
    """a round window in which he goes on speaking"""
    S,P,F=D.S,D.P,D.F; S.add(lathe([(r-.01,0),(r+.075,0),(r+.085,.012),(r+.085,.10),(r+.06,.125),(r+.015,.125),(r-.01,.09)],96).moved(rot=(90,0,0)),P.stand,(at[0],at[1],at[2]-.02)); S.add(lathe([(r+.012,.0),(r+.020,.0),(r+.020,.010),(r+.012,.010)],96).moved(rot=(90,0,0)),gold(P.gold),(at[0],at[1],at[2]+.106)); h=S.add(card(2*r,2*r),Skin(img=np.zeros((8,8,4),np.uint8),cut=True,emit=1.,rough=.4),(at[0],at[1],at[2]+.02),shadow=False); S.ticks.append(lambda t:h.skin.paint(_roundfoot(F,F.foot(int(round(t*F.fps))),1.16,560 if D.tall else 620)))
@pic('3D','he presents something: what he offers, what you get, who he is; two or three things under him (only with the speaker)','he goes on speaking in a round window; things on stands come up on their words',things=(['hadiyad','taleefan','buug'],(12,1,3)),labels=([],(12,0,3)),name=('',18))
def muraayad(D,p):
    S,P=D.S,D.P; L=p.o['things']; n=len(L); lb=p.o['labels']; T=p.Ts('labels' if len(lb)==n else 'things',.12,.70); _window(D,(0,2.32,-1.35) if D.tall else (-1.55,1.55,-1.0),.84 if D.tall else .98)
    xs=[0.] if n==1 else [-.42,.42] if n==2 else [-.62,0.,.62]; xs=xs if D.tall else [x*1.12+1.15 for x in xs]
    for i,(x,a,t) in enumerate(zip(xs,L,T)):
        z=.30 if (n==3 and i==1) else .0; r_=.46 if n==1 else .36 if n==2 else .285; h_=.50 if (n==3 and i==1) else .72; m=Nest(S,move=lambda q,x=x,z=z,t=t:((x,-1.65*(1-P_(q,t-.15,.9)),z),(0,0,0),1.)); m.put(podium(r_,h_),P.stand); m.put(lathe([(r_+.010,h_*.42),(r_+.018,h_*.42+.004),(r_+.018,h_*.42+.018),(r_+.010,h_*.42+.022)],64),gold(P.gold)); q=THINGS3.get(a,(0,1.))[1]; k=(.92 if n==1 else .66 if n==2 else .54)/max(.8,q); g=thing(S,a,(0,0,0),1.,P,t+.45); ride(g,m,(0,h_,0),(0,0,0),k) if isinstance(g,Nest) else None
        if len(lb)==n: D.plate(lb[i],(0,h_*.5-.09,r_+.018),r_*1.9,None,h=.15,n=m.nest((0,h_*.5-.09,r_+.018)))
    if p.o['name']: D.plate(p.o['name'],(0,1.36,-1.16) if D.tall else (-1.55,.38,-.86),1.5,p.t0+1.,h=.19)
    D.cam(((.30,1.95,6.75),(0,1.52,0)),((-.18,1.62,6.10),(0,1.50,0))) if D.tall else D.cam(((.45,1.8,6.7),(0,1.18,0)),((-.2,1.5,6.0),(0,1.16,0)),27.)
PICS['muraayad']['him']=True
@pic('3D','counting up to a goal: days in a row, steps, how much is done, a loyalty card, the last one is the reward','a card with round windows; one after the other turns to gold, the last one opens',least=4.0,title=('HORUMAR',12),sub=('',18),count=('9',1),final=('GUUL',6),mark=('star',5))
def kaarka(D,p):
    S,P=D.S,D.P; x0=0. if D.tall else 0.; D.podium(.80,.16,(x0,0,0)); CW,CH,RS,RB=1.30,2.18,.148,.245; n=max(1,min(9,int(num_(p.o['count']) or 9))); rw=((1,),(2,),(3,),(2,2),(3,2),(3,3),(2,3,2),(3,2,3),(3,3,3))[n-1]; y0_,dy_=((.15,0.),(.30,.42),(.425,.372))[len(rw)-1]; POS=[((q-(m-1)/2)*.405,y0_-dy_*j) for j,m in enumerate(rw) for q in range(m)]; POS=list(enumerate(POS))+[(9,(0.,-.785))]; t0=p.t0+1.0; te=max(t0+1.2,min(p.hi-.7,p.T('final',.72))); tk=[t0+(te-t0-.45)*i/max(1,n-1) if n>1 else t0 for i in range(n)]
    fl=lambda i,t:P(t,tk[i],.75,SLOW) if i<n else P(t,te,1.0,EASY) if i==9 else 0.; M=Nest(S,move=lambda t:((x0,1.30,.10),(-3,2.6*math.sin((t-p.t0)*.55),0),1.)); M.put(box(CW,CH,.045,.022),paint(P.dark if D.nm!='geedo' else '#17130F',.34,.45),(0,-CH/2,-.0225)); M.put(box(CW+.012,CH+.012,.020,.010),gold(P.gold),(0,-CH/2-.006,-.0225)); bg=P.dark if D.nm!='geedo' else '#17130F'; UB_=P.f[0]; z=fit(p.o['title'].upper(),UB_,17.5,CW*100-16,.06)
    def deco(cv): cv.drawRRect(rr(-CW*50+3.6,-CH*50+3.6,CW*100-7.2,CH*100-7.2,8.),stroke(P.gold,.42,.75)); cv.drawPath(tpath(p.o['title'].upper(),UB_,z,0,-79.,'c',.06),fill('#FFE7B4')); p.o['sub'] and cv.drawPath(tpath(p.o['sub'].upper(),P.f[1],fit(p.o['sub'].upper(),P.f[1],6.6,CW*100-22,.30),0,-67.,'c',.30),fill(P.w1 if D.nm!='geedo' else '#E8D9BE'))
    face_(M,CW-.05,CH-.05,deco,(0,0,.0235),8.,bg,.34,coat=.45); nu=lambda i:(lambda cv:(cv.drawCircle(0,0,40,fill(cmix(bg,'#FFFFFF',.10))),cv.drawCircle(0,0,RS*100-1.3,stroke('#D9A24C',.45,.55)),cv.drawPath(tpath(str(i+1),UB_,11.,0,3.9,'c'),fill('#E9B64E')))); mk=p.o['mark'] if p.o['mark'] in('star','tick','cup','heart') else 'star'
    for i,(x,y) in POS:
        r=RB if i==9 else RS; M.put(lathe([(r-.004,0),(r+.020,0),(r+.024,.006),(r+.022,.016),(r+.006,.022),(r-.004,.018)],72).moved(rot=(90,0,0)),gold(P.gold),(x,y,.022)); g=M.put(lathe([(r+.026,.0),(r+.032,.0),(r+.032,.004),(r+.026,.004)],72).moved(rot=(90,0,0)),glow('#FFD27A',3.),(x,y,.0245),shadow=False); on_=(lambda t,i=i:P(t,tk[i],.3,SOFT)-P(t,tk[i]+.5,.8,SOFT)) if i<n else (lambda t:P(t,te+.3,.5,SOFT)) if i==9 else (lambda t:0.); S.ticks.append(lit(g,on_,0.)); S.ticks.append(lambda t,g=g,on_=on_:setattr(g,'on',g.on and on_(t)>.01)); M.put(rodm(r-.004,.006,48).moved(rot=(90,0,0)),paint('#120810',.7,0),(x,y,.0235)); Q=M.nest(move=lambda t,i=i,x=x,y=y:((x,y,.036),(0,180*fl(i,t),0),1.+(.07*smooth((fl(9,t)-.5)/.5) if i==9 else 0.))); Q.put(rodm(r-.010,.014,56,.003).moved(rot=(90,0,0)),gold(P.gold),(0,0,-.007))
        if i<9: disc_(Q,r-.012,nu(i),(0,0,.0078)); disc_(Q,r-.012,goldface(r-.012,mk),(0,0,-.0078),(0,180,0),rough=.22,metal=.55,coat=.5)
        else:
            ft=p.o['final'].upper(); fz=fit(ft,UB_,14.2,RB*200-9.); disc_(Q,r-.013,lambda cv:(cv.drawCircle(0,0,40,fill(cmix(bg,'#FFFFFF',.10))),cv.drawCircle(0,0,RB*100-1.8,stroke('#D9A24C',.5,.6)),cv.drawPath(xform(star_(24.),1,1,0,.6),fill('#E9B64E'))),(0,0,.0090)); disc_(Q,r-.013,lambda cv:(cv.drawCircle(0,0,40,fill(P.acc)),cv.drawCircle(0,0,RB*100-2.4,stroke('#FFF2E4',.6,.95)),cv.drawPath(tpath(ft,UB_,fz,0,fz*.35,'c'),fill('#FFFFFF'))),(0,0,-.0090),(0,180,0),emit=.25,rough=.3)
    if not D.tall: D.side([],t0)
    D.cam(((.34,1.75,6.35),(0,1.24,0)),((-.16,1.44,5.70),(0,1.26,0)),30. if D.tall else 27.)
def num_(x): m=re.search(r'\d+',str(x)); return m.group(0) if m else None
@pic('3D','choosing among several things: everything you like, a menu, services, possibilities; one of them is lifted out','a round stand turns, three to six things pass, the last one named rises',least=3.6,things=(['qahwe','keeg','donut','cabitaan'],(12,3,6)),word=('',12))
def wareeg(D,p):
    S,P=D.S,D.P; L=p.o['things']; n=len(L); x0=0. if D.tall else -1.05; T=p.Ts('things',.10,.62); tl=max(p.t0+2.0,min(p.hi-.6,T[-1]+.35)); turn=lambda t:-24+(360.*(n-1)/n+24)*bez(.30,.05,.45,1.)(clamp((t-p.t0-.2)/max(1.2,tl-p.t0-.2))); T_=Nest(S,move=lambda t:((x0,0,0),(0,-turn(t),0),1.)); R0=.94 if D.tall else 1.16; T_.put(podium(R0,.14),P.stand); T_.put(lathe([(R0+.012,.055),(R0+.022,.059),(R0+.022,.075),(R0+.012,.079)],96),gold(P.gold)); up=lambda t:P(t,tl,1.2,EASY); cc=(P.acc,P.w1,P.gold,P.cream,P.deep,P.acc2)
    for i,k in enumerate(L):
        a=math.radians(360./n*i); R=R0*.68; h0=.20; r_=min(.27,.62*R*math.sin(math.pi/n)*1.35); last=i==n-1; q=T_.nest(move=lambda t,i=i,a=a,last=last:((R*math.sin(a),.14+(.30*up(t) if last else -.075*up(t)),R*math.cos(a)),(0,360./n*i,0),1.+(.16*up(t) if last else -.06*up(t)))); q.put(lathe([(1e-4,-.62),(r_,-.62),(r_,h0-.02),(r_-.01,h0-.004),(r_-.03,h0),(1e-4,h0)],56),paint(cc[i%6],.42,.25)); H_=THINGS3.get(k,(0,1.))[1]; g=thing(S,k,(0,0,0),1.,P,tl+.2); ride(g,q,(0,h0,0),(0,0,0),r_*2.5/max(.62,H_)) if isinstance(g,Nest) else None
    if p.o['word']: D.word(p.o['word'],(0,1.95,-1.15) if D.tall else (1.45,.80,-.55),.52,2.08 if D.tall else 2.05,max(p.t0+.8,p.T('word',.3)))
    k_=S.spot((x0+.9,4.2,3.2),(x0,.95,.80),22,'#FFF0D8',4.2,.6,.10,7.); k_['dim']=lambda t:up(t); D.cam(((0,2.55,6.8),(0,1.20,0)),((0,2.15,5.7),(0,1.24,0))) if D.tall else D.cam(((0,2.4,6.9),(0,.98,0)),((0,2.0,6.1),(0,1.0,0)),27.)
@pic('3D','yes or no, on or off, before and now, a decision that turns: the lever goes from one word to the other','an enamel board with two words, a brass lever, lamps',first=('MAYA',9),second=('HAA',9),word=('',14))
def haamaya(D,p):
    S,P=D.S,D.P; w,h=(1.58,1.10) if D.tall else (2.70,1.28); y0=.92 if D.tall else .52; t0=max(p.t0+1.45,min(p.hi-.6,p.T('second',.55))); k=lambda t:bez(.55,0,.30,1.)(clamp((t-t0)/.62)); oak_=oak(size=1.2); B=Nest(S,(0,y0,-.30)); B.put(box(w+.16,h+.16,.16,.02),oak_ if D.nm=='geedo' else paint(P.dark,.35,.4),(0,-.08,-.09)); B.put(box(w+.03,h+.03,.02,.008),gold(P.gold),(0,-.015,-.004)); pn=paint(P.cream,.24,.5); f=P.f[0]
    B.put(box(w,h,.02,.01),pn,(0,0,.008)); zz=min(fit(p.o['first'].upper(),f,34.,w*46.),fit(p.o['second'].upper(),f,34.,w*46.)); col=P.ink if D.nm!='habeen' else P.plateink
    for i,(tx,sg) in enumerate(((p.o['first'],-1),(p.o['second'],1))):
        im=np.ascontiguousarray(printed(w*49,zz*1.25,lambda cv,tx=tx:cv.drawPath(tpath(tx.upper(),f,zz,w*24.5,zz*.95,'c'),fill(col)),9.)); q=B.put(card(w*.49,zz*.0125),Skin(img=im,cut=True,rough=.4),(sg*w*.25,h*.62,.0225),shadow=False); on_=(lambda t:1-k(t)) if i==0 else k; b=q.skin.col.copy(); S.ticks.append(lambda t,q=q,on_=on_,b=b:q.skin.k.__setitem__('al',.22+.78*on_(t)) if 'al' in q.skin.k else None); l=B.put(ballm(.052,28),glow('#FFB04A' if i==0 else '#8CE07A',3.6),(sg*w*.25,h*.90,.055),shadow=False); B.put(lathe([(.050,-.02),(.070,-.02),(.070,.016),(.054,.022)],40).moved(rot=(90,0,0)),gold(P.gold),(sg*w*.25,h*.90,.035)); S.ticks.append(lit(l,on_,.10)); B.lamp((sg*w*.25,h*.90,.35),'#FFB65A' if i==0 else '#A6F08C',(lambda t,on_=on_:.75*on_(t)),.9)
    B.put(box(w*.52,.075,.03,.012),paint('#17130F',.35,.3),(0,h*.14,.022)); B.put(lathe([(1e-4,0),(.105,0),(.105,.03),(.085,.045),(1e-4,.05)],56).moved(rot=(90,0,0)),gold(P.gold),(0,h*.14+.037,.03)); L_=B.nest(move=lambda t:((0,h*.14+.037,.075),(0,0,(-44+88*(1-k(t)))+(2.2*math.sin((t-t0-.62)*30)*math.exp(-(t-t0-.62)*7) if t>t0+.62 else 0.)),1.)); L_.put(rodm(.024,h*.44,20,.004),steel()); L_.put(ballm(.078,40),paint(P.acc,.16,.95),(0,h*.46,0))
    if p.o['word']: D.word(p.o['word'],(0,y0+h+.20,-.36),.40,2.0 if D.tall else 3.0,p.t0+.9)
    else: S.look=S.look
    D.podium(1.06 if D.tall else 1.5,.16,(0,0,-.10)); [D.S.add(rodm(.035,y0-.24,20),gold(P.gold),(sg*w*.34,.16,-.36)) for sg in (-1,1)]; D.cam(((.40,1.80,6.5),(0,1.34,0)),((-.18,1.50,5.75),(0,1.36,0))) if D.tall else D.cam(((.5,1.6,6.5),(0,1.08,0)),((-.2,1.35,5.7),(0,1.08,0)),27.)
@pic('3D','chances, ways that open, the right door, a new beginning, what waits behind a decision','three doors with words; the right one opens and light falls out',least=2.8,doors=(['shaki','fursad','cabsi'],(9,3,3)),open=('2',1))
def albaabbo(D,p):
    S,P=D.S,D.P; T=p.Ts('doors',.05,.35); o=max(1,min(3,int(num_(p.o['open']) or 2)))-1; t0=max(p.t0+1.6,min(p.hi-.8,max(T[o]+.25,p.a+.45*(p.b-p.a)))); dx=.72 if D.tall else 1.36; w,h=(.60,1.62) if D.tall else (.84,1.78); cs=(P.deep,P.acc,cmix(P.deep,P.acc2,.5)); fr=paint(P.cream,.35,.35)
    for i,tx in enumerate(p.o['doors']):
        x=(i-1)*dx; z=-.72+(.10 if i!=1 else 0); Sdoor(S,(x,.12,z),0. if i==1 else (9 if i==0 else -9),w,h,paint(cs[(i+(0 if o==1 else 1))%3] if i!=o else P.acc,.28,.5),open=(lambda t:.92*P(t,t0,1.35,EASY)) if i==o else 0.,frame=fr,light='#FFD890',k=5.2,side=1 if i<2 else -1); D.plate(tx,(x,h+.30,z+.06),dx*.98,T[i],h=.21)
    l=S.spot(((o-1)*dx,1.35,-1.4),((o-1)*dx*1.2,0,1.5),58,'#FFD890',7.5,.5,.10,7.,beam=.03); l['dim']=lambda t:P(t,t0+.15,1.2,SOFT); S.add(box(3.4 if D.tall else 5.4,.12,1.3,.02),P.stand,(0,0,-.72)); S.add(box(3.41 if D.tall else 5.41,.012,1.31,.004),gold(P.gold),(0,.055,-.72)); D.cam(((.40,1.70,7.3),(0,1.22,0)),((-.14,1.42,6.5),(0,1.22,0))) if D.tall else D.cam(((.5,1.6,6.6),(0,1.02,0)),((-.2,1.35,5.8),(0,1.04,0)),27.)
@pic('3D','different ways or answers, where to go, what matters more: words on a signpost','a signpost, its boards swing round one after another',least=2.8,words=(['GUUL','DADAAL','SABIR'],(10,2,4)))
def jidka(D,p):
    S,P=D.S,D.P; T=p.Ts('words',.10,.70); L=[w.upper() for w in p.o['words']]; n=len(L); D.podium(.80,.20,(0,0,0)); f=P.f[0] if D.nm!='habeen' else 'marcellus-400'; Ssign(S,(0,.20,0),tuple((w,14 if i%2==0 else -166) for i,w in enumerate(L)),2.35,skin=gold(P.gold) if D.nm!='geedo' else None,cols=(P.acc,P.deep,P.acc2,cmix(P.deep,'#000000',.2)),t0=T[0],step=max(.4,(T[-1]-T[0])/max(1,n-1)),font='sofia-sans-condensed-900',size=min(.90 if D.tall else 1.2,(1.06 if D.tall else 2.1)/(.010*max(62.,max(tw(w,'sofia-sans-condensed-900',30) for w in L)+26)))); D.side(['geed','kubbad'],p.t0+1.); D.cam(((.42,1.85,6.7),(0,1.38,0)),((-.20,1.55,5.95),(0,1.40,0))) if D.tall else D.cam(((.5,1.7,6.8),(0,1.18,0)),((-.2,1.45,6.0),(0,1.2,0)),27.)
@pic('3D','numbers that grow or fall, results, a comparison of amounts, years','towers rise one after another, the last one shines',least=3.0,values=(['20','45','90'],(6,2,5)),labels=([],(8,0,5)),word=('',14))
def tiirar(D,p):
    S,P=D.S,D.P; V=[float(re.sub(r'[^\d.]','',v) or 1) for v in p.o['values']]; n=len(V); T=p.Ts('values',.15,.72); yr=all(1900<=v<=2100 for v in V); V=[float(i+1) for i in range(n)] if yr else V; w=min(.46,1.60/(n*1.32)) if D.tall else min(.62,3.6/(n*1.4)); gap=w*.32; W_=n*w+(n-1)*gap; sk=[paint(q,.24,.6) for q in (P.deep,cmix(P.deep,P.w1,.45),P.w1,P.acc2,P.gold)]; H_=1.55 if D.tall else 1.35; mx=max(V); S.add(box(W_+.36,.14,w+.50,.02),P.stand,(0,0,0)); S.add(box(W_+.37,.012,w+.51,.004),gold(P.gold),(0,.062,0))
    for i,(v,t) in enumerate(zip(V,T)):
        x=-W_/2+w/2+i*(w+gap); hh=max(.10,H_*v/mx); last=i==n-1; g=lambda q,t=t:max(1e-3,EASY(clamp((q-t+.15)/.95))); m=S.add(box(w,1.,w,.02),paint(P.acc,.2,.7) if last else sk[i%5],move=lambda q,x=x,hh=hh,g=g:((x,.14,0),(0,0,0),(1.,hh*g(q),1.))); q_=Nest(S,move=lambda q,x=x,hh=hh,g=g,t=t:((x,.14+hh*g(q)+.05,.0),(0,0,0),1.) if q>t-.1 else None); D.word_on(q_,p.o['values'][i],.17 if last else .14,w*1.04)
        if len(p.o['labels'])==n: D.plate(p.o['labels'][i],(x,-.005,w/2+.30),w*1.2,t+.2,h=.115)
    if p.o['word']: D.word(p.o['word'],(0,2.20,-1.0) if D.tall else (0,2.05,-1.0),.40,2.0 if D.tall else 3.2,p.t0+.9)
    D.cam(((.75,2.05,6.4),(0,1.18,0)),((-.30,1.60,5.75),(0,1.22,0))) if D.tall else D.cam(((.8,1.9,6.5),(0,1.0,0)),((-.3,1.5,5.8),(0,1.02,0)),27.)
@pic('3D','news, a date and a place, a message that changes, an announcement, facts one after another','a board of letters that flip, as in an airport',least=3.0,rows=(['CUSUB','MAANTA'],(12,1,4)),head=('',16))
def loox(D,p):
    S,P=D.S,D.P; R=[r_.upper() for r_ in p.o['rows']]; n=len(R); T=p.Ts('rows',.12,.74); c=max(6,max(len(q) for q in R)); cell=min(.20,1.46/c) if D.tall else min(.26,3.0/c); B=Sflap(S,[[(0.,' '),(max(p.t0+.8,t-.55),q.center(c)[:c])] for q,t in zip(R,T)],(0,1.52 if D.tall else 1.22,-.18),0.,cell=cell,cols=c,ink='#FFF1D6',body='#17181C',speed=17.); hh=n*cell*1.65; y=(1.52 if D.tall else 1.22)+hh/2+.16
    if p.o['head']: D.word(p.o['head'],(0,y+.12,-.2),.26,1.62 if D.tall else 3.,p.t0+.8)
    [S.add(rodm(.018,.9,14),gold(P.gold),(sg*c*cell*.36,(1.52 if D.tall else 1.22)-hh/2-.72,-.24)) for sg in (-1,1)]; D.podium(.95 if D.tall else 1.5,.16,(0,0,-.1)); D.side([],p.t0+1.); D.cam(((.46,1.80,6.4),(0,1.36,0)),((-.22,1.50,5.6),(0,1.38,0))) if D.tall else D.cam(((.6,1.6,6.5),(0,1.1,0)),((-.25,1.35,5.6),(0,1.1,0)),27.)
@pic('3D','growth step by step, going up, uploading, progress, a business that rises','a lift of brass carries a thing up past the marks on the wall',least=3.2,thing=('guri',12),word=('HORUMAR',12),marks=(['0','50','100'],(6,3,3)))
def wiish(D,p):
    S,P=D.S,D.P; H_=3.6; t0=p.t0+.9; te=max(t0+2.0,min(p.hi+.2,p.end-.4)); up=lambda t:bez(.42,0,.30,1.)(clamp((t-t0)/(te-t0))); y=lambda t:.25+H_*up(t); w=1.22; rail=gold(P.gold)
    [S.add(rodm(.032,7.2,18),rail,(sg*w*.56,-.1,-.42)) for sg in (-1,1)]; pn=paint(P.cream,.4,.25); S.add(box(w*1.55,7.2,.05,.01),pn,(0,-.1,-.62)); M=Nest(S,move=lambda t:((0,y(t),0),(0,0,0),1.)); M.put(box(w*1.12,.09,.95,.02),P.stand); M.put(box(w*1.125,.014,.955,.004),rail,(0,.036,0)); [M.put(box(.10,.16,.16,.01),rail,(sg*w*.56,-.03,-.42)) for sg in (-1,1)]; q=THINGS3.get(p.o['thing'],(0,1.))[1]; g=thing(S,p.o['thing'],(0,0,0),1.,P,te-.5); ride(g,M,(0,.09,.02),(0,0,0),.92/max(.8,q)) if isinstance(g,Nest) else None; D.plate(p.o['word'].upper(),(0,-.19,.485),w*1.05,None,h=.19,n=M.nest((0,-.215,.485)))
    for i,m in enumerate(p.o['marks']):
        if not str(m).strip(): continue
        yy=.72+i*H_/2; D.word(m,(-.02 if 0 else 0,yy+.62,-.58),.26,.9,t0-.6+(te-t0)*i/2.,skin=P.letter2,how='still') if 0 else None; im=np.ascontiguousarray(printed(56,30,lambda cv,m=m:cv.drawPath(tpath(m,P.f[0],fit(m,P.f[0],22.,52.),28,22,'c'),fill(P.ink if D.nm!='habeen' else P.plateink)),9.)); S.add(card(.56,.30),Skin(img=im,cut=True,rough=.5),(0,yy+1.02,-.592),shadow=False)
    for i in range(34): S.add(box(.10 if i%4 else .20,.010,.004,.001),paint(P.ink,.5,.1),(-w*.70+(.05 if i%4 else .10),.30+i*.16,-.593))
    for i in range(9):      # arrows of light that run upwards
        a=S.cut(arrow_(100.),depth=.012,k=.0016,face=glow('#FFC46A',2.2),side=glow('#FFC46A',1.2),at=(w*.66,.55+i*.52,-.58),rot=(0,0,90),shadow=False); [S.ticks.append(lit(it,lambda t,i=i:.18+.82*max(0.,math.sin((t*2.2-i*.6)))**3,0.)) for it in a.L[:1]]
    d=6.0; f=lambda t:up(t)*H_; S.path=lambda t:Eye((.38-.55*clamp((t-p.t0)/(p.end-p.t0+1)),1.32+f(t-.12)*.985,d-.45*clamp((t-p.t0)/(p.end-p.t0+1))),(0,.98+f(t-.12)*.985,0),30 if D.tall else 25,0,None,.007 if D.nm!='habeen' else .02)
@pic('3D','weighing two things: more or less important, cheap and dear, this life and that, justice','brass scales, a word on each pan, one side sinks',least=2.8,left=('lacag',9),right=('wakhti',9),heavy=('right',5))
def miisaan(D,p):
    S,P=D.S,D.P; sg=-1 if p.o['heavy'].startswith('l') else 1; t1,t2=p.T('left',.15),p.T('right',.40); t0=max(p.t0+1.5,max(t1,t2)+.25); t0=min(t0,p.hi-.4); D.podium(.92,.20,(0,0,0)); h=1.42 if D.tall else 1.62; tl=lambda t:sg*14*(1-math.exp(-max(0,t-t0)*2.4)*math.cos(max(0,t-t0)*5.)); C=Sscales(S,(0,.20,0),0.,h,tilt=tl,skin=gold(P.gold))
    for tx,s_,t,co in ((p.o['left'],-1,t1,P.deep),(p.o['right'],1,t2,P.acc)):
        w=.40; m=Nest(S,move=lambda q,s_=s_,t=t:(tuple(np.asarray(C.pan(s_,q),float)+np.array([0,.9*(1-P_(q,t,.6))+.004,0])),(0,0,0),1.) if q>t-.05 else None); m.put(box(w,.28,.24,.018),paint(co,.22,.7)); f=P.f[0]; z=fit(tx,f,11.,w*100-6); face_(m,w-.03,.27,lambda cv,tx=tx,z=z:cv.drawPath(tpath(tx,f,z,0,z*.34,'c'),fill('#FFFFFF')),(0,.14,.1215),12.,co,.25)
    D.side([],p.t0+1.); D.cam(((.42,1.85,6.6),(0,1.28,0)),((-.20,1.52,5.75),(0,1.30,0))) if D.tall else D.cam(((.5,1.7,6.6),(0,1.12,0)),((-.2,1.42,5.8),(0,1.14,0)),27.)

GO=bez(.42,.0,.42,1.)
def _until(S,n,t9,d=.40):
    """the letters of a word go away at t9"""
    for j,q in enumerate(n.L):
        def mv(t,old=q.mv,j=j):
            r=old(t); k=SOFT(clamp((t-t9-.03*j)/d)); return None if r is None or k>=.995 else r if k<=0 else ((r[0][0],r[0][1]*(1-.6*k),r[0][2]),r[1],max(.01,1-k))
        q.mv=mv
def _painted(s):
    """the jar of the film of the seven habits: blue and wine petals, gold hoops"""
    from .clay import COB,WINE,WHITE,petal,leaf
    def P1(c,w_,h_,cols): [c.drawPath(xform(petal(w_*k*2.2,h_*g*2.2),1,1,0,-h_*o*2.2),fill(col)) for k,g,o,col in zip((1.,.74,.46,.20),(1.,.84,.62,.34),(0,.045,.10,.20),cols)]
    G,N_=s.gold,s.line
    class q_: pass
    q_.gold=lambda h,w:G(h,w*2.2); q_.line=lambda h,w:N_(h,w*2.2); A_=s.around; q_.around=lambda n,h,f,off=0.:A_(n,h,f,off=off); s=q_
    s.gold(.994,.42); s.line(.962,.10); s.line(.948,.05); s.around(12,.800,lambda c:P1(c,2.9,8.2,(COB,WHITE,WINE,WHITE))); s.around(12,.800,lambda c:(c.drawCircle(0,-13.4,.95,fill(COB)),c.drawPath(xform(leaf(7.2,1.25),1,1,0,-4.2,-90),fill(WINE))),off=.5); s.line(.798,.20); s.gold(.781,.16); s.line(.768,.07)
    s.around(10,.495,lambda c:P1(c,3.9,10.2,(WINE,WHITE,COB,WHITE))); s.around(10,.495,lambda c:(c.drawCircle(0,-17.,1.15,fill(COB)),c.drawPath(xform(leaf(9.4,1.6),1,1,0,-4.6,-90),fill(COB))),off=.5); s.line(.480,.14); s.gold(.465,.16); s.around(16,.19,lambda c:P1(c,2.1,5.6,(COB,WHITE,WINE,WHITE))); s.line(.185,.14); s.gold(.165,.14); s.line(.05,.20)
@pic('3D','something breaks and is made whole again: a failure, a broken heart or plan or habit, to start anew, repair, patience, change','a painted jar falls into pieces; then the pieces find each other and gold runs through the cracks',least=4.6,broken=('jab',12),mended=('dib u dhis',12))
def dheri(D,p):
    from .clay import Vessel,Fall,gather,homes,rotv,surface
    S,P=D.S,D.P; tall=D.tall; x=0. if tall else -1.05; y0=.16; t1=max(p.t0+.9,min(p.T('broken',.22),p.end-3.9)); t2=max(t1+1.25,min(p.T('mended',.62),p.end-2.65)); D.podium(1.18,y0,(x,0,0)); V=Vessel('ashuun',1.02,_painted,24,seed=3); th=math.radians(16); M0=np.c_[rotv(np.array([0,0,-th])),[0,.0,0]]; Q=np.vstack([V.pts[i]+V.mid[i] for i in range(V.n) if V.mesh[i] is not None]); M0[1,3]=-(Q@M0[1,:3]).min(); fl=Fall(V,M0,(0,-3.1,.1),(.9,0,.3),burst=.52,seed=2); u=lambda t:(lambda q:.34*q+.46*q*q)(max(0.,t-t1)); td=1.55; g_=gather(V,lambda i:fl.pose(i,u(t2-.15)),t2-.15,td)
    lift=lambda t:.30*bez(.3,0,.4,1.)(clamp((t-t1+.75)/.50))*(1-clamp((t-t1+.16)/.16)**2)
    def base(t):
        if t>=t1: return place_((x,y0,0))
        k=clamp((t-t1+.40)/.40); R=rotv(np.array([0,0,-th*k*k])); return np.c_[R,[x+0.,y0+lift(t)+(M0[1,3]*k*k),0]]
    def pose(i,t):
        if t<t1: return None
        if t<t2-.15: return fl.pose(i,u(t))
        return g_(i,t)
    V.put(S,pose=pose,base=base); c=np.array([0,.5,0]); d_=[abs(float(surface(V.F,q[:,0],q[:,1])[0].mean(0)[1])-.35) for _,q in V.lines]; mx=max(d_+[1e-6]); sk=gold(P.gold if D.nm!='habeen' else '#F0B95A'); V.seams(S,sk,.0085,lambda j,t:P(t,t2+td*.80+.45*d_[j]/mx,.55,GO) if t>t2 else 0.)
    A,B_=p.o['broken'],p.o['mended']; at,hh,ww=((0,1.98,-1.05),.44,1.84) if tall else ((1.22,.80,-.55),.50,2.05)
    wa=D.word(A,at,hh,ww,max(p.t0+.6,t1-.1)) if A else None; wb=D.word(B_,at,hh,ww,t2+.42) if B_ else None
    if wa is not None and wb is not None: _until(S,wa,t2-.22,.26)
    p.ev['fall'],p.ev['whole']=round(t1,3),round(t2+td*.8,3); D.cam(((.42,1.92,6.4),(0,1.18,0)),((-.20,1.50,5.6),(0,1.22,0))) if tall else D.cam(((.5,1.70,5.9),(0,.90,0)),((-.2,1.40,5.2),(0,.92,0)),27.)
