"""Dhoobo iyo Dahab: painted porcelain and gold on a dark glossy table. What breaks is joined again with gold; vessels, a boat, small figures, tiles with words."""
from studio.room import *; from studio.room import _mul,_roundfoot
from studio import clay as _clay
from studio.clay import *; from studio.clay import Sheet_,Form
from studio.skill import Skill
from scipy.interpolate import PchipInterpolator
MAR='marcellus-400'; SANS='rethink-sans-700'
SK=Skill('dhoobo-dahab','Dhoobo iyo Dahab','3D',(SANS,SANS),'line',accent='#F2BC55',run=1,rs=1.,first=1.7,
  look='white porcelain painted in cobalt blue and wine red with thin gold, on a dark plum table that shines like water; a white window light, a red lamp on the right and a blue one on the left; things break into pieces and gold joins them again',
  good='advice for life, feelings, failure and beginning again, habits, patience, faith, family',second=('#1F7A5C', '#B5452A'),colours='cobalt takes your first colour, wine red the second; porcelain, gold and the dark table stay',place=whole,
  into=(circle((540,900),'#E9B24A',13.),1.3),turn=lambda F,i:((soft(18),1.10) if i%2==0 else (circle(((420,1000),(690,940))[i//2%2] if F.tall else ((760,560),(1160,560))[i//2%2],'#E9B24A',12.),1.25)))
pic=SK.pic; one=lambda *q:(lambda p:([p.addPath(a) for a in q],p)[1])(skia.Path())
F=None; W,H=1080,1920; NOW=[None]; WF=[1.,(0,0,0),(0,0,0)]; HIM=[False]; PLUM,INKP,RED,BLU='#3A2636','#1A0E16','#FF2C5E','#4A86E8'; COB0,WINE0=COB,WINE; TY=0.; TZ=0.; _K={}
_World,_Eye=World,Eye
def World(F_,**k): S=_World(F_,**k); return Later(S,NOW[0]) if NOW[0] else S
def Eye(at,to,fov=35,*a):
    k,da,dt=WF; return _Eye(tuple(float(x+y) for x,y in zip(at,da)),tuple(float(x+y) for x,y in zip(to,dt)),fov*k,*a)
Eye.mix=_Eye.mix
def begin(D,*K,rate=1.,stop=None,tall=(1.,(0,0,0),(0,0,0)),wide=(1.,(0,0,0),(0,0,0))):
    """the seconds of the film for this picture; the lens for each format; the colours of the painting"""
    global F,W,H,COB,WINE,RED,BLU,_K
    if F is not D.F: _K={}
    F=D.F; W,H=F.W,F.H; NOW[0]=warp(*K,rate=rate,stop=stop) if K else None; WF[:]=list(tall if D.tall else wide); HIM[0]=D.him; COB,WINE=F.tint(COB0,0,.8),F.tint(WINE0,1,.8); RED,BLU=F.tint('#FF2C5E',1,.6),F.tint('#4A86E8',0,.6); return NOW[0]
def Shift(S,o): return S
def P1(c,w_,h_,cols): [c.drawPath(xform(petal(w_*k,h_*g),1,1,0,-h_*o),fill(col)) for k,g,o,col in zip((1.,.74,.46,.20),(1.,.84,.62,.34),(0,.045,.10,.20),cols)]
def petals(s,hh,n,w_,h_,cols=None,between=True):
    cols=cols or (COB,WHITE,WINE,WHITE); s.around(n,hh,lambda c:P1(c,w_,h_,cols))
    if between: s.around(n,hh,lambda c:(c.drawCircle(0,-h_*.72,.20*w_/1.75,fill(COB)),c.drawPath(xform(leaf(h_*.36,w_*.15),1,1,0,-h_*.24,-90),fill(cols[2] if cols[2]!=WHITE else COB))),off=.5)
def diamonds(s,hh,n,a=.92,b=1.05,c1=None,c2=None):
    c1,c2=c1 or WINE,c2 or COB; d=lambda x,y:poly([(0,-y),(x,0),(0,y),(-x,0)],True); s.around(n,hh,lambda c:(c.drawPath(d(a,b),fill(c1)),c.drawPath(d(a*.6,b*.6),fill(WHITE)),c.drawPath(d(a*.3,b*.3),fill(c2)))); s.around(n,hh,lambda c:(c.drawPath(poly([(-a*.46,-b*1.1),(a*.46,-b*1.1),(0,-b*.6)],True),fill(c2)),c.drawPath(poly([(-a*.46,b*1.1),(a*.46,b*1.1),(0,b*.6)],True),fill(c2))),off=.5)
def vines(s,hh,n,A=.85,l=1.55,w_=.46,lw=.12): s.cv.save(); s.cv.translate(0,s.y(hh)); vine(s.cv,s.W,n,A,COB,WINE,l=l,w=w_,lw=lw); s.cv.restore()
def stars(s,hh,n,R): 
    s.around(n,hh,lambda c:rosette(c,R,COB,WINE)); k=R/5.1; s.around(n,hh,lambda c:([c.drawPath(xform(leaf(3.3*k,.78*k),1,1,0,0,a),fill(COB)) for a in (-90,90)],[c.drawPath(xform(leaf(2.1*k,.50*k),1,1,0,sg*1.0*k,a),fill(WINE)) for sg in (-1,1) for a in (sg*90-48,sg*90+48)],c.drawCircle(0,0,.50*k,fill(WHITE)),c.drawCircle(0,0,.36*k,fill(WINE)),[c.drawCircle(0,q,.17*k,fill(WINE)) for q in (-4.0*k,4.0*k)]),off=.5)
def hoop(s,hh,k=1.,up=False): a=[(0,.20),(.32,.07)]; [s.line(hh,w_*k,dy=(-d if up else d)*k) for d,w_ in a]; s.gold(hh,.16*k,dy=(.55 if not up else -.55)*k)
def p_ashuun(s): s.gold(.994,.42); s.line(.962,.10); s.line(.948,.05); petals(s,.806,14,1.75,4.3); s.line(.798,.20); s.gold(.781,.16); s.line(.768,.07); diamonds(s,.722,26); s.line(.680,.07); s.gold(.668,.16); s.line(.652,.20); vines(s,.585,9); s.line(.522,.20); s.line(.508,.07); stars(s,.375,8,5.1); s.line(.243,.07); s.line(.229,.20); s.gold(.212,.16); petals(s,.030,20,2.6,5.6,(COB,WHITE,COB,WINE)); s.line(.024,.16); s.gold(.012,.20)
def p_koob(s): s.gold(.985,.30); s.line(.93,.12); diamonds(s,.80,15,.72,.80); s.line(.67,.12); stars(s,.44,7,2.3); s.line(.215,.12); s.gold(.19,.12); petals(s,.02,14,1.3,1.6,(COB,WHITE,WINE,WHITE),False)
def p_dhiil(s): s.gold(.985,.26); s.line(.93,.10); petals(s,.845,12,1.0,1.6,(WINE,WHITE,COB,WHITE),False); s.gold(.805,.18); s.line(.785,.12); s.line(.735,.10); petals(s,.625,10,1.5,3.6); hoop(s,.60); vines(s,.52,6,.6,1.2,.36,.10); s.line(.455,.14); stars(s,.335,6,3.1); s.line(.215,.14); diamonds(s,.155,16,.74,.80); s.gold(.10,.16); s.line(.075,.18); s.line(.03,.10)
def p_bowl(s): s.gold(.975,.34); s.line(.90,.14); vines(s,.80,11,.55,1.1,.34,.09); s.line(.69,.12); petals(s,.20,22,2.3,5.4); s.line(.175,.16); s.gold(.14,.14); s.line(.06,.14)
def p_bottle(s): s.gold(.99,.26); s.line(.955,.09); petals(s,.70,8,.85,4.2,(COB,WHITE,WINE,WHITE)); s.line(.685,.14); s.gold(.665,.12); s.line(.60,.10); diamonds(s,.535,18,.62,.70); s.line(.475,.12); stars(s,.30,7,3.2); s.line(.165,.12); petals(s,.05,16,1.4,2.5,(COB,WHITE,COB,WINE)); s.gold(.028,.14)
def p_burner(s): s.gold(.97,.30); diamonds(s,.865,20,.80,.86); s.line(.77,.14); petals(s,.60,16,1.1,2.4,(WINE,WHITE,COB,WHITE)); s.gold(.565,.14); s.line(.44,.12); petals(s,.10,14,1.5,3.6); s.line(.085,.16); s.gold(.045,.18)
def raw(form,h,paint,q=22.,n=112,m=120,wall_=.010,seed=1):
    """a vessel that is raw clay on one side and painted porcelain on the other: turn it by 180 degrees"""
    me,sk,F_=turned(form,h,paint,q,n,m,wall_,seed=seed); A,B,M=sk.A[0].copy(),sk.B[0].copy(),sk.Mt[0].copy(); hh,ww=A.shape[:2]; e=int(hh*7/8); r=np.random.RandomState(seed); f=cv2.resize(tex.fb(1024,sc=6,oc=6,seed=seed+20),(ww//2,e)); g=cv2.resize(tex.fb(1024,sc=70,oc=3,seed=seed+21),(ww//2,e)); y=np.arange(e,dtype=np.float32); rg=sum(np.interp(y,np.linspace(0,e,k),r.rand(k))*a for k,a in ((26,.8),(90,.6),(260,.5)))[:,None]; T_=np.clip(.70+.30*(f-.5)+.16*(g-.5)+.075*(rg-.95),.2,1.2)
    A[:e,:ww//2]=np.clip(np.array(bgr8('#B67A5E'),np.float32)*T_[...,None],0,255); B[:e,:ww//2]=f*3.+g*2.6+rg*5.; M[:e,:ww//2]=(225,0,0,0); return me,Skin(img=A,bump=B,bk=.00016,mat=M,coat=1.,rough=.15,two=True),F_
def boxlight(d,c,w_,h_,soft=.05,roll=0.):
    f=unit(c); r=unit(np.cross([0,1,0],f)); u=np.cross(f,r); a=math.radians(roll); r,u=r*math.cos(a)+u*math.sin(a),u*math.cos(a)-r*math.sin(a); z=d@f; x,y=(d@r)/np.maximum(z,1e-3),(d@u)/np.maximum(z,1e-3); return (z>0)*(1-sstep(w_-soft,w_+soft,np.abs(x)))*(1-sstep(h_-soft,h_+soft,np.abs(y)))
def his_light(k=.62):
    """what the glaze mirrors: a window of white light, his crimson lamp on the right, his blue one on the left"""
    def f(d):
        y=d[...,1:2]; o=bl('#2A2230',.55)+(bl('#4A4660',.55)-bl('#2A2230',.55))*np.clip(y,0,1)**.8+(bl('#160E16',.6)-bl('#2A2230',.55))*np.clip(-y,0,1)**.5
        for c,w_,h_,col,s,ro in (((-.75,.75,.65),.42,.62,'#F3F1FF',5.2,8),((.95,.25,.05),.30,.95,RED,3.4,0),((-.95,.10,-.30),.25,.9,'#3E74C8',2.4,0),((.35,.95,.25),.5,.18,'#FFE9D2',2.6,20),((.1,.35,-1.),1.2,.10,'#C04A78',1.0,0)): o=o+boxlight(d,c,w_,h_,.06,ro)[...,None]*bl(col,s)
        return o*k
    return Env(f)
GOLDS=lambda:Skin('#FFC25A',rough=.27,metal=.86,emit=.13,coat=.3)
def lacquer(): return Skin(INKP,rough=.17,coat=.7,mirror=.48)
def plumwall(w_,h_,q=150):
    """his wall: blue dusk on the left, crimson on the right"""
    n,m=int(w_*q*.5),int(h_*q*.5); x=np.linspace(0,1,n)[None,:,None]; y=np.linspace(0,1,m)[:,None,None]; a,b,c=[np.array(bgr8(v),np.float32) for v in (F.tint('#34405C',0,.95),'#3E2F40',F.tint('#74213A',1,.9))]; C=a+(b-a)*np.clip(x/.55,0,1)+(c-b)*np.clip((x-.50)/.5,0,1)**1.5; g=tex.fb(1024,sc=5,oc=6,seed=4); C=C*(.86+.30*(cv2.resize(g,(n,m))[...,None]-.35))*(1.05-.35*y); return Skin(img=np.ascontiguousarray(np.clip(C,0,255).astype(np.uint8)),bump=cv2.resize(g,(n,m)),bk=.006,rough=.88)
def lights(S,at=lambda t:(0.,.2,.1),reach=1.5,key=1.0,red=1.75,blue=1.65,dim=lambda t:1.):
    """the same three lamps everywhere; they go with the camera"""
    L=[S.sun((.52,-.72,-.62),'#FFF3E8',key,.045,reach),S.sun((-.80,-.42,.46),RED,red,.03,reach),S.sun((.80,-.40,.52),BLU,blue,.03,reach)]
    for l in L: l['dim']=dim
    S.ticks.append(lambda t:[l.__setitem__('at',np.asarray(at(t),float)) for l in L]); return L
def tile_(n,w_,h_,txt,size,at=(0,0,0),track=.12,q=26.):
    """a small porcelain tile with a gold rim and a word in blue, standing on `at`"""
    n.put(box(w_,h_,.007,.0028),paint('#F6F1EA',.16,.95),at); im=np.ascontiguousarray(printed(w_*100,h_*100,lambda cv:(cv.drawRect(skia.Rect.MakeWH(w_*100,h_*100),fill(WHITE)),cv.drawRect(skia.Rect.MakeXYWH(.42,.42,w_*100-.84,h_*100-.84),stroke(GOLD,.16)),cv.drawPath(tpath(txt,MAR,size,w_*50,h_*50+size*.355,'c',track),fill(COB))),q)[...,:3]); n.put(card(w_-.004,h_-.004),Skin(img=im,rough=.15,coat=1.),(at[0],at[1]+h_/2,at[2]+.0041),shadow=False)
XS=(-1.04,-.71,-.37,0.,.37,.71,1.04); FLOOR=-3.2; HERO=.46; T_REL,T_HIT=9.92,10.95; Z1=.115; PIV=Z1+.069
def hero(seed=3,parts=26):
    if ('h',seed) not in _K: _K[('h',seed)]=Vessel('ashuun',HERO,p_ashuun,parts,seed=seed)
    return _K[('h',seed)].again()
def tip(t):
    """the jar that stands too high: it leans over the edge, lets go, falls"""
    lean=1.18*bez(.62,.0,.86,.55)(clamp((t-9.10)/(T_REL-9.10)))
    if t<=T_REL: return _mul(place_((XS[2],0,PIV),(math.degrees(lean),0,0)),place_((0,0,-(PIV-Z1))))
    u=(t-T_REL)/(T_HIT-T_REL); a=1.18+1.45*u; c0=(place_((0,0,PIV),(math.degrees(1.18),0,0))@np.array([0,.21,-(PIV-Z1),1.])); c=np.array([XS[2],c0[1]*(1-u)-0.0,c0[2]+.34*u]); R=place_((0,0,0),(math.degrees(a),0,9*u))[:,:3]; return np.c_[R,c-R@np.array([0,.21,0])+np.array([0,(FLOOR+.17)*(.12*u+.88*u*u),0])]
def glow_on(S,skin,f,lo=.13):
    """gold that begins to shine: f(t) 0..1"""
    S.ticks.append(lambda t:skin.k.__setitem__('em',lo+f(t)))
def broken(S,V,at,rot,t1,seam=None,r=.0020,far=.075,up=.05,grow=.9,also=0,show=lambda t:True,face=(0,0,1)):
    """a thing of pieces: one is missing until t1, then it comes home and the gold runs"""
    f=np.asarray(rotv([0,-math.radians(rot),0])@np.asarray(face,float)); sc=[(V.mid[i]*[1,0,1])@f/(np.linalg.norm(V.mid[i]*[1,0,1])+.02*V.h)-abs(V.mid[i][1]/V.h-.56)*.9 if V.mesh[i] is not None else -9 for i in range(V.n)]; lost=int(np.argmax(sc)); B0=place_(at,(0,rot,0)); seam=seam or GOLDS(); g=(V.mid*[1,0,1]); g=g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6)
    def pose(i,t):
        gap=.0032*(V.h/.2)**.5*(1-P(t,t1+.10,.75,GO)); k=1-P(t,t1-.45,1.0,EASY) if i==lost else 0.; q=np.c_[np.eye(3),V.mid[i]+g[i]*(gap+far*k)+[0,up*k+.004*k*math.sin(t*1.9+rot),0]]
        if k>0: q[:,:3]=rotv(np.array([.30,.40,-.25])*k)
        return q
    V.put(S,pose=pose,base=lambda t:B0 if show(t) else None); c=V.mid[lost]; d_=[float(np.linalg.norm(surface(V.F,q[:,0],q[:,1])[0].mean(0)-c)) for _,q in V.lines]; mx=max(d_+[1e-6]); V.seams(S,seam,r,lambda j,t:P(t,t1+.05+grow*.75*d_[j]/mx,.70,GO)); glow_on(S,seam,lambda t:.40*P(t,t1,.4,GO)*(1-P(t,t1+1.0,1.2,GO))); return V
def spotlit(S,x,t1,y=.36,col='#FFE9CC',k=.56,r=.62,dx=-.07):
    l=S.lamp((x+dx,TY+y,TZ+.30),col,k,r); l['dim']=lambda t:.16+.84*P(t,t1-.10,.65,GO); return l
def p_aqal(s):
    n=16; s.cv.drawRect(skia.Rect.MakeLTRB(-1,s.y(.10),s.W+1,s.y(.004)),fill(COB)); s.gold(.115,.24); diamonds(s,.205,26,1.05,1.15); s.line(.30,.22); s.gold(.325,.18); petals(s,.375,18,1.9,3.6,(WINE,WHITE,COB,WHITE)); s.line(.60,.24); s.gold(.625,.16); s.around(22,.70,lambda c:(c.drawPath(poly([(-1.1,.9),(0,-.9),(1.1,.9)],True),fill(COB)),c.drawPath(poly([(-.55,.62),(0,-.30),(.55,.62)],True),fill(WHITE)))); s.line(.795,.20); s.gold(.815,.16); s.around(14,.90,lambda c:c.drawPath(poly([(0,-1.0),(.85,0),(0,1.0),(-.85,0)],True),fill(WINE))); s.line(.955,.26)
    c=s.cv; c.save(); c.translate(s.W*.25,s.y(.004)); w_,h_=4.6,9.2; dr=lambda a,b:(lambda p:(p.moveTo(-a,0),p.lineTo(-a,-b*.55),p.cubicTo(-a,-b*.95,-a*.4,-b,0,-b*1.04),p.cubicTo(a*.4,-b,a,-b*.95,a,-b*.55),p.lineTo(a,0),p.close(),p)[-1])(skia.Path()); c.drawPath(dr(w_*.72,h_*1.06),fill(WHITE)); c.drawPath(dr(w_*.62,h_),fill(WINE)); c.drawPath(dr(w_*.50,h_*.93),fill(WHITE)); c.drawPath(dr(w_*.44,h_*.89),fill('#1B1420')); c.restore(); g=s.gv; g.save(); g.translate(s.W*.25,s.y(.004)); g.drawPath(dr(w_*.72,h_*1.06),stroke('#FFFFFF',.20)); g.restore()
def p_world(s):
    from studio import more as _m
    X=lambda lo:((.25-(lo-34)/360)%1.)*s.W; Y=lambda la:(90-la)/180*s.H; c=s.cv
    for la in range(-60,61,30): c.drawRect(skia.Rect.MakeLTRB(-1,Y(la)-.03,s.W+1,Y(la)+.03),fill(WINE,.55))
    for lo in range(0,360,30): c.drawRect(skia.Rect.MakeLTRB(X(lo)-.03,0,X(lo)+.03,s.H),fill(WINE,.55))
    for pl in _m.land()['land']:
        for ring_ in (pl[:1] if isinstance(pl[0][0],(list,tuple)) else [pl]):
            q=np.array(ring_,float); x=(.25-(q[:,0]-34)/360)*s.W; y=Y(q[:,1])
            for d in (-s.W,0,s.W): p_=poly(list(zip((x+d).tolist(),y.tolist())),True); c.drawPath(p_,fill(COB)); s.gv.drawPath(p_,stroke('#FFFFFF',.075))
def figure(S,at,kind,h,rot=0.,sc=1.):
    """a porcelain figure: father (macawis, white shirt, koofiyad), mother (garbasaar), child"""
    n=Nest(S,at,rot,sc); sk=paint({'aabbo':'#7A4A30','hooyo':'#84523A','gabadh':'#8A583E','wiil':'#7E4E34'}[kind],.20,.75); C=h
    def band(cv,W_,y,hh,f,m): [ (cv.save(),cv.translate((i+.5)*W_/m,y),f(cv),cv.restore()) for i in range(m)]
    if kind in('hooyo','gabadh'):
        a,b=(COB,WINE) if kind=='hooyo' else (WINE,COB); f_=[(0,0),(.205,0),(.216,.010),(.212,.10),(.196,.24),(.178,.40),(.168,.52),(.172,.62),(.160,.69),(.118,.752),(.100,.79),(.108,.85),(.112,.90),(.098,.955),(.060,.99),(.004,1.)]
        def pt(s):
            W_=s.W; s.cv.drawRect(skia.Rect.MakeWH(W_,s.H),fill(a)); y=s.y(.02); s.gold(.030,.16); s.gold(.135,.09); s.around(14,.082,lambda c:(c.drawPath(poly([(0,-.42),(.36,0),(0,.42),(-.36,0)],True),fill(WHITE)),c.drawPath(poly([(0,-.20),(.17,0),(0,.20),(-.17,0)],True),fill(b))))
            for r_,(hh,m) in enumerate(((.21,9),(.31,9),(.41,8),(.51,8),(.61,8))): s.around(m,hh,lambda c:([(c.save(),c.rotate(q*72),c.drawPath(xform(petal(.20,.34),1,1,0,-.06),fill(WHITE)),c.restore()) for q in range(5)],c.drawCircle(0,0,.075,fill(GOLD))),off=.5*(r_%2))
            s.gold(.715,.10)
    else:
        f_=[(0,0),(.128,0),(.140,.010),(.142,.10),(.146,.24),(.140,.40),(.128,.505),(.132,.52),(.150,.62),(.158,.70),(.128,.755),(.062,.785),(.046,.80),(.044,.835),(.004,.84)]
        def pt(s):
            W_=s.W; y0,y1=s.y(.50),s.y(0.); s.cv.drawRect(skia.Rect.MakeLTRB(0,y0,W_,y1),fill('#F0E6DC')); k=7
            for i in range(k*2): s.cv.drawRect(skia.Rect.MakeXYWH(i*W_/(2*k),y0,W_/(2*k)*.46,y1-y0),fill(COB if i%2 else WINE,.92))
            for j in range(6): s.cv.drawRect(skia.Rect.MakeXYWH(0,y0+(j+.35)*(y1-y0)/6,W_,(y1-y0)/6*.30),fill(COB,.62)); s.cv.drawRect(skia.Rect.MakeXYWH(0,y0+(j+.80)*(y1-y0)/6,W_,.05),fill(WHITE))
            s.gold(.505,.12); s.line(.52,.05); [s.gv.drawCircle(W_*.25,s.y(q),.055,fill('#FFFFFF')) for q in (.57,.62,.67)]; s.cv.drawRect(skia.Rect.MakeXYWH(W_*.25-.03,s.y(.755),.06,s.y(.535)-s.y(.755)),fill(COB)); s.line(.752,.10)
    me,skn,_=turned(f_,C,pt,q=60.,n=72,m=90,wall_=.004,seed=3); n.put(me,skn)
    if kind in('hooyo','gabadh'): n.put(ballm(1.,30).moved(sc=(.066*C,.080*C,.040*C)),sk,(0,.878*C,.078*C)); n.put(tube([(.072*C*math.cos(q),(.878+.088*math.sin(q))*C,(.086-.012*abs(math.cos(q)))*C) for q in np.linspace(0,2*np.pi,30)],.0050*C,6),GOLDS())
    else:
        n.put(ballm(1.,34).moved(sc=(.074*C,.088*C,.078*C)),sk,(0,.905*C,0)); n.put(ballm(1.,16).moved(sc=(.016*C,.020*C,.016*C)),sk,(0,.895*C,.078*C)); n.put(lathe([(1e-4,.050),(.058,.048),(.070,.036),(.077,.0),(.080,-.012),(.072,-.012)],40).moved(sc=C),paint(WHITE,.18,.9),(0,.952*C,0)); n.put(tube([(.0795*C*math.cos(q),.948*C,.0795*C*math.sin(q)) for q in np.linspace(0,2*np.pi,40)],.0060*C,6),paint(COB,.2,.8)); n.put(tube([(.0745*C*math.cos(q),.975*C,.0745*C*math.sin(q)) for q in np.linspace(0,2*np.pi,40)],.0035*C,6),GOLDS())
        if kind=='aabbo': n.put(ballm(1.,20).moved(sc=(.050*C,.036*C,.030*C)),paint('#1D1512',.35,.4),(0,.852*C,.052*C))
        w_=paint(WHITE,.16,.9)
        for sg in (-1,1): n.put(tube([(sg*.140*C,.700*C,.0),(sg*.178*C,.600*C,.030*C),(sg*.165*C,.510*C,.090*C),(sg*.075*C,.490*C,.142*C)],[.040*C,.036*C,.031*C,.027*C],14),w_); n.put(ballm(.030*C,16),sk,(sg*.050*C,.488*C,.148*C))
    return n
def round_card(R0,n=72): a=np.linspace(0,2*np.pi,n+1); P_=np.vstack([[0,0,0],np.stack([R0*np.cos(a),R0*np.sin(a),a*0],1)]); T_=np.c_[.5+P_[:,0]/R0*.5,.5-P_[:,1]/R0*.5]; I_=np.c_[np.zeros(n,int),1+np.arange(n),2+np.arange(n)]; return Mesh(P_,np.tile([0,0,1.],(len(P_),1)),T_,I_)
def smooth3(q,n):
    q=np.asarray(q,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,d[-1],n); return np.stack([PchipInterpolator(d,q[:,i])(u) for i in range(3)],1)
def lantern(S,V,f):
    """light comes through the porcelain"""
    q=V.skin.but(); M=V.skin.Mt[0].copy(); h=M.shape[0]; y=np.linspace(1.15,.55,h)[:,None]; M[...,2]=np.clip(205*y*(1-M[...,1]/255.),0,255); q.Mt=pyr(np.ascontiguousarray(M)); q.k['em']=.001
    for i in V.items:
        if i is not None: i.skin=q
    S.ticks.append(lambda t:q.k.__setitem__('em',max(.001,f(t)))); return q
BL,BB,BH=2.5,.86,.40
def hull(u,v,off=0.):
    """a point of the boat's side: u -1 (stern) .. 1 (bow), v 0 (keel) .. 1 (rim)"""
    u,v=np.asarray(u,float),np.asarray(v,float); b=BB/2*(1-np.abs(u)**2.5)**.80; rim=BH*(1+.30*np.abs(u)**2.2+.42*np.clip(u,0,1)**2.6); keel=BH*(.0+.34*np.abs(u)**4); y=keel+(rim-keel)*v; x=BL/2*u*(.80+.20*v)+BL*.055*np.clip(u,0,1)**3*v; return x,y,(b+off)*np.clip(v,1e-4,1)**.52
def boat(S,move):
    n=Nest(S,move=move); u=np.linspace(-1,1,90); v=np.linspace(0,1,26); U,V_=np.meshgrid(u,v); X,Y,Z=hull(U,V_)
    def pt(cv):
        W_,D_=250.,60.; cv.drawRect(skia.Rect.MakeWH(W_,D_),fill(WHITE)); cv.drawRect(skia.Rect.MakeXYWH(0,D_*.66,W_,D_),fill(COB)); cv.drawRect(skia.Rect.MakeXYWH(0,D_*.63,W_,.9),fill(GOLD)); cv.drawRect(skia.Rect.MakeXYWH(0,1.2,W_,1.3),fill(WINE)); cv.drawRect(skia.Rect.MakeXYWH(0,3.1,W_,.35),fill(COB)); cv.drawRect(skia.Rect.MakeXYWH(0,D_*.36,W_,.5),fill(COB)); cv.drawRect(skia.Rect.MakeXYWH(0,D_*.39,W_,1.2),fill(WINE))
        for i in range(27):
            x=(i+.5)*W_/27; cv.save(); cv.translate(x,D_*.205); d=lambda a,b:poly([(0,-b),(a,0),(0,b),(-a,0)],True); cv.drawPath(d(3.9,6.0),fill(COB)); cv.drawPath(d(2.7,4.2),fill(WHITE)); cv.drawPath(d(1.6,2.5),fill(WINE)); cv.restore()
            for sy in (-1,1): cv.save(); cv.translate(x+W_/54,D_*.205+sy*3.9); cv.drawPath(poly([(-1.7,sy*1.7),(1.7,sy*1.7),(0,-sy*1.7)],True),fill(WINE)); cv.restore()
        for i in range(20): cv.save(); cv.translate((i+.5)*W_/20,D_*.60); cv.drawPath(petal(5.4,8.2),fill(COB)); cv.drawPath(xform(petal(3.8,6.2),1,1,0,-.6),fill(WHITE)); cv.drawPath(xform(petal(2.0,3.6),1,1,0,-1.2),fill(WINE)); cv.restore()
    im=np.ascontiguousarray(printed(250,60,pt,9.)[...,:3]); hs=Skin(img=im,rough=.15,coat=1.,two=False); T_=np.stack([(U+1)/2,1-V_],-1); ins=paint('#EFE7DB',.22,.8)
    for sd in (1,-1): n.put(grid(np.stack([X,Y,Z*sd],-1)[::-1],T_[::-1],sd<0),hs); Xi,Yi,Zi=hull(U,V_,-.022); n.put(grid(np.stack([Xi,Yi+.012*(1-V_),np.maximum(Zi,0)*sd],-1)[::-1],T_[::-1],sd>0),ins); n.put(tube(np.stack([X[-1],Y[-1]+.004,Z[-1]*sd],-1),.0145,10),GOLDS())
    for x_ in (-.66,-.33,.33,.66): hw=float(hull(x_/(BL/2)*1.06,.62)[2]); n.put(box(.10,.018,hw*2*.80,.004).moved((x_,BH*.66,0)),paint('#C9A27A',.3,.6))
    n.put(box(BL*.50,.014,BB*.34,.004).moved((0,BH*.22,0)),paint('#B98F68',.35,.5))
    mx=.36; n.put(tube([(mx,BH*.10,0),(mx+.10,1.62,0)],[.024,.016],14),paint(WHITE,.16,.95)); [n.put(tube([(mx+.10*q+.026*math.cos(a),BH*.1+(1.52)*q,.026*math.sin(a)) for a in np.linspace(0,2*np.pi,24)],.005,6),GOLDS()) for q in (.22,.5,.8,.99)]
    P0,P1_,P2=np.array([1.16,.66,.03]),np.array([-.56,2.02,.03]),np.array([-.92,.66,.20]); n.put(tube([P0+(P1_-P0)*q-[0,.05*math.sin(math.pi*q),0] for q in np.linspace(-.03,1.03,24)],[.015]*24,10),paint('#C9A27A',.3,.6)); a,b=np.meshgrid(np.linspace(0,1,40),np.linspace(0,1,34)); top=P0[None,None]+(P1_-P0)[None,None]*a[...,None]-np.stack([a*0,.05*np.sin(np.pi*a),a*0],-1); bot=P0[None,None]+(P2-P0)[None,None]*a[...,None]; Q=top*(1-b[...,None])+bot*b[...,None]; Q[...,2]+=.23*np.sin(np.pi*np.clip(a,0,1)**.8)*np.sin(np.pi*b**.85)
    def sl(cv): cv.drawRect(skia.Rect.MakeWH(100,100),fill('#F7F0E6')); [cv.drawRect(skia.Rect.MakeXYWH(0,y,100,h_),fill(c)) for y,h_,c in ((8,2.2,COB),(12,.8,WINE),(80,.8,WINE),(83,3.,COB))]; cv.save(); cv.translate(60,45); cv.scale(1.,1.25); rosette(cv,15,COB,WINE); cv.restore()
    n.put(grid(Q,np.stack([a,b],-1)),Skin(img=np.ascontiguousarray(printed(100,100,sl,12.)[...,:3]),rough=.42,coat=.25,through=.40,two=True)); n.put(merge(tube([P1_,(-.98,BH*1.2,0)],.0035,5),tube([P2,(-.86,BH*1.25,.06)],.0035,5),tube([(mx+.10,1.62,0),(1.20,BH*1.55,0)],.0035,5)),flat('#C9B79A')); return n
def jar_at(S,mat,em=None,on=lambda t:True,seam=None):
    sg=seam or GOLDS(); V=hero(5,24); V.put(S,base=lambda t:mat(t) if on(t) else None); V.seams(S,sg,.0027); 
    if em: glow_on(S,sg,lambda t:1.4*em(t)); lantern(S,V,lambda t:.40*em(t))
    return V
def sea_(sky_,col,size=3.0,amp=1.,seed=5,fog=.02,fogc='#2A1E3A',k=1.):
    S=World(F,sky=sky_,env=sky_.env(k),fill=.9,shine=1.1,fog=fog,fogc=fogc); S.mirror=0.; wt=water(None,col,size=size,rough=.07,amp=amp,mirror=.92,seed=seed); S.add(floor(120,120),wt); S.ticks.append(wt.tick); S.look=dict(vig=.24,bloom=.09,exp=1.05,con=1.06); S.ao=(.30,.7); S.sway=(.004,.30); return S
def rock(r0,seed): m=ballm(1.,30); q=m.P.copy(); r=np.random.RandomState(seed); d=sum(np.sin(q@r.randn(3)*f+r.rand()*6)*a for f,a in ((1.7,.16),(3.1,.10),(6.,.05),(11.,.025))); P_=q*(1+d)[:,None]*np.array([1.15,.86,1.])*r0; I_=m.I; nn=np.zeros_like(P_); fc=np.cross(P_[I_[:,1]]-P_[I_[:,0]],P_[I_[:,2]]-P_[I_[:,0]]); [np.add.at(nn,I_[:,k],fc) for k in range(3)]; nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); s_=np.sign((nn*P_).sum(1).mean()); return Mesh(P_,nn*s_,m.T,I_)

def plate_(n,R1,R0,mid=None,at=(0,0,0),coat=1.):
    """a painted porcelain plate that looks at us, its foot at `at`; mid(cv) draws its middle (centimetres)"""
    n.put(lathe([(1e-4,-.010),(R1*.6,-.012),(R1-.006,-.004),(R1,.002),(R1-.004,.006),(R0+.004,-.001),(1e-4,-.001)],72).moved(rot=(90,0,0)),paint(WHITE,.15,1.),(at[0],at[1]+R1,at[2])); D_=2*R1*100; q=clamp(900/D_,8.,26.)
    def rim(cv):
        cv.translate(D_/2,D_/2); a,b=R0*100,R1*100; m=22; g=(b-a)/4.7
        for i in range(m): cv.save(); cv.rotate(i*360/m); cv.drawPath(xform(petal(2.3*g*(b/16.5)**.4,b-a-.9*g),1,1,0,-a-.35*g),fill(COB)); cv.drawPath(xform(petal(1.45*g,(b-a-.9*g)*.74),1,1,0,-a-.55*g),fill(WHITE)); cv.drawPath(xform(petal(.80*g,(b-a-.9*g)*.46),1,1,0,-a-.80*g),fill(WINE)); cv.rotate(180/m); cv.drawCircle(0,-b+1.15*g,.20*g,fill(WINE)); cv.restore()
        cv.drawCircle(0,0,b-.32*g,stroke(COB,.12*g)); mid and mid(cv)
    im=np.ascontiguousarray(printed(D_,D_,rim,q)); n.put(round_card(R1-.004),Skin(img=im,cut=True,rough=.15 if coat>.5 else .6,coat=coat),(at[0],at[1]+R1,at[2]+.0066),shadow=False); [n.put(tube([(a*math.cos(q_),a*math.sin(q_),0) for q_ in np.linspace(0,2*np.pi,80)],w_*(R1/.165)**.6,8),GOLDS(),(at[0],at[1]+R1,at[2]+z_)) for a,w_,z_ in ((R1-.002,.0030,.004),(R0,.0026,.008))]
def stand_(n,k=1.):
    n.put(merge(*[tube([(sx*.055*k,-.004,.030*k),(sx*.060*k,.012,.032*k),(sx*.060*k,.006,.006),(sx*.062*k,.10*k,-.014),(sx*.050*k,.008,-.070*k)],.0034*k,8) for sx in (-1,1)],tube([(-.06*k,.008,.004),(.06*k,.008,.004)],.0030*k,8)),GOLDS())
def his_plate(S,at,R1=.165,R0=.118,tilt=-7.,rot=0.,move=None,stand=True,coat=1.):
    """a plate on its stand; in it he goes on speaking"""
    n=Nest(S,at,(tilt,rot,0),1.,move); plate_(n,R1,R0,None,coat=coat); it=n.put(round_card(R0-.001),Skin(img=np.zeros((8,8,3),np.uint8),emit=1.,rough=.3),(0,R1,.0074),shadow=False); real=S.S if isinstance(S,Later) else S; F_=F
    def tk(t):
        f=F_.foot(int(round(t*F_.fps))); fx,fy=F_.face; r=min(F_.W,F_.H)*.42; x0=int(clamp(fx-r,0,max(0,F_.W-2*r))); y0=int(clamp(fy-r*.90,0,max(0,F_.H-2*r))); it.skin.paint(cv2.resize(f[y0:int(y0+2*r),x0:int(x0+2*r)],(720,720),interpolation=cv2.INTER_AREA))
    real.ticks.append(tk); stand and stand_(n,R1/.165); return n
def word_plate(n,R1,R0,txt,coat=1.):
    """a plate with a word in its middle instead of him"""
    L=txt.split() if len(txt)>9 and ' ' in txt else [txt]; L=[' '.join(L[:(len(L)+1)//2]),' '.join(L[(len(L)+1)//2:])] if len(L)>1 else L; plate_(n,R1,R0,lambda cv:(cv.drawCircle(0,0,R0*88,stroke(GOLD,R0*1.4)),[cv.drawPath(tpath(x,MAR,(z:=min(fit(y,MAR,R0*62,R0*150,.06) for y in L)),0,(i-(len(L)-1)/2)*z*1.12+z*.36,'c',.06),fill(cmix(COB,'#000022',.35))) for i,x in enumerate(L)]),coat=coat)
def rosette_plate(n,R1,R0): plate_(n,R1,R0,lambda cv:(rosette(cv,R0*70,COB,WINE)))
def room(D,dim=lambda t:1.,at=(0.,.12,0.),reach=1.3,key=.80,red=1.7,blue=1.6,plates=True,seed=0):
    """the dark glossy table, his wall of blue dusk and crimson, plates on it far out of focus"""
    S=World(F,env=his_light(),fill=1.,shine=1.); S.mirror=0.; S.look=dict(vig=.20,bloom=.085,exp=1.,con=1.05); S.sway=(.0022,.22); S.ao=(.30,.80); S.near=.05; S.add(floor(9.,2.4).moved((0,0,.72)),lacquer()); S.add(box(9.,.02,.03,.004),paint('#241019',.24,.6),(0,-.021,-.47)); S.add(card(9.,5.2),plumwall(9.,5.2),(0,.9,-1.26)); lights(S,at if callable(at) else (lambda t:at),reach,key,red,blue,dim); r=R_((D.F.sd*7+seed+3)%(2**31))
    if plates:
        P_=[(-.40,.86,.15),(.02,1.06,.19),(.43,.84,.14),(-.30,1.32,.12),(.36,1.34,.13)] if D.tall else [(-1.35,.62,.17),(-.80,.82,.13),(.78,.80,.15),(1.32,.60,.18),(1.72,.90,.12),(-1.80,.92,.12)]
        for x,y,R in P_: n=Nest(S,(x+.03*r.randn(),y-R,-1.22)); rosette_plate(n,R,R*.60)
        for x in ((-.34,.34) if D.tall else (-1.05,1.05)): S.spot((x*1.2,1.9,-.3),(x,.9,-1.2),46,'#FFE3C4',1.3,.8,.08,3.,shadow=False)
    a=r.rand(46,4); S.dust(lambda t:np.c_[(a[:,0]*2.4-1.2+.012*t)%2.4-1.2,(a[:,1]*1.3+.010*t)%1.3,a[:,2]*1.2-.5,.35+.65*a[:,3]],'#FFD9A0',.0016,.55); return S
def sign(S,txt,at,w,h,t=None,rot=0.,lean=-9.,now=False,ink=None):
    """a porcelain tile with a gold rim and a word; at second t it stands up from the table"""
    f=lambda q:1. if t is None else P(q,t-.35,.75,B); n=Nest(S,move=lambda q:(at,(mix(-88,lean,f(q)),rot,0),1.)); z=fit(txt,MAR,h*56,w*100-3.2,.05); n.put(box(w,h,.009,.0032),paint('#F6F1EA',.16,.95)); im=np.ascontiguousarray(printed(w*100,h*100,lambda cv:(cv.drawRect(skia.Rect.MakeWH(w*100,h*100),fill(WHITE)),cv.drawRect(skia.Rect.MakeXYWH(.55,.55,w*100-1.1,h*100-1.1),stroke(GOLD,.22)),cv.drawPath(tpath(txt,MAR,z,w*50,h*50+z*.36,'c',.05),fill(ink or COB))),26.)[...,:3]); n.put(card(w-.004,h-.004),Skin(img=im,rough=.15,coat=1.),(0,h/2,.0051),shadow=False); return n
def fitw(txt,h,most): return min(most,max(h*1.5,tw(txt,MAR,h*56,.05)/100+.045))
def go(S,p,*K,start=-.2):
    """the camera: from the first Eye through (second, seconds, Eye)"""
    S.path=Trip(K[0],*K[1:]); return S


KV=[('koob',.150,p_koob),('dhiil',.40,p_dhiil),('ashuun',.44,p_ashuun),('baaquli',.150,p_bowl),('qullad',.43,p_bottle),('girgire',.235,p_burner),('ashuun',.40,p_ashuun)]
@pic('something breaks, a loss, a failure, the end of something, a fall, disappointment','a painted jar stands too high, leans over the edge, falls deep down and breaks into pieces on a floor of tiles',least=3.4,group='jab',snd=lambda S,p,e,F:(S('break',e.get('broken',p.t0+2.),db=-5.),S('stone-touch',e.get('broken',p.t0+2.)+.10,db=-9.)),broken=('jabay',14))
def jab(D,p):
    t1=min(max(p.t0+2.1,p.T('broken',.5)),p.end-.9); begin(D,(t1-3.2 if t1-3.2<p.t0 else p.t0,7.75),(t1,10.95),rate=.80,stop=14.6,tall=(1.36,(0,0,0),(0,0,0))); S=World(F,env=his_light(),fill=1.,shine=1.); S.mirror=0.; S.look=dict(vig=.20,bloom=.075,exp=1.,con=1.05); S.sway=(.0025,.22); S.ao=(.30,.80); S.near=.05; zb=-.62; S.add(card(9.,7.6),plumwall(9.,7.6),(0,-.2,zb)); lac=lacquer(); dW,dC=F.tint('#5A2440',1,.9),F.tint('#2E3A66',0,.9)
    S.add(floor(3.6,.215-zb).moved((0,0,(.215+zb)/2)),lac); S.add(box(3.6,.050,.215-zb,.004),paint('#241019',.24,.6),(0,-.0505,(.215+zb)/2)); S.add(box(3.6,.009,.004,.001),GOLDS(),(0,-.016,.2165),shadow=False); V1=hero()
    for x,k in ((XS[1],1),(XS[3],3),(XS[4],4),(XS[0],0)): nm,h_,pt=KV[k]; me,sk,_=turned(nm,h_,pt,seed=5+k); S.add(me,sk,(x,0,-.06),(0,30*k,0))
    M0=tip(T_HIT); P_=np.vstack([V1.pts[i]+V1.mid[i] for i in range(V1.n) if V1.mesh[i] is not None]); M0=M0.copy(); M0[1,3]=-(P_@M0[1,:3]).min(); fl=_K.setdefault('fall1',Fall(V1,M0,(0,-4.6,.25),(1.5,0,.3),burst=1.05,seed=2)); uu=lambda t:(lambda q:.26*q+.40*q*q)(max(0.,t-T_HIT)); S0=place_((0,FLOOR,0)); V1.put(S,pose=lambda i,t:None if t<T_HIT else fl.pose(i,uu(t)),base=lambda t:tip(t) if t<T_HIT else S0)
    def star_floor(cv):
        c=130.; cv.drawRect(skia.Rect.MakeWH(260,260),fill('#2C1A28')); cv.translate(c,c)
        for R_0,col in ((126,'#C9A05A'),(124.6,'#33202F'),(98,'#C9A05A'),(97,'#241722'),(60,'#C9A05A'),(59.2,'#36223A')): cv.drawCircle(0,0,R_0,fill(col))
        for i in range(24): cv.save(); cv.rotate(i*15); cv.drawPath(xform(petal(22,24),1,1,0,-99),fill(dW if i%2 else dC)); cv.drawPath(xform(petal(13,16),1,1,0,-101),fill('#B9A7A8')); cv.drawPath(xform(petal(6.5,9),1,1,0,-102.5),fill(dW)); cv.restore()
        for i in range(16): cv.save(); cv.rotate(i*22.5+11.25); d_=lambda a,b:poly([(0,-b),(a,0),(0,b),(-a,0)],True); cv.drawPath(xform(d_(9.5,15),1,1,0,-78.5),fill(cmix(dW,'#FF6A8A',.25))); cv.drawPath(xform(d_(6,9.6),1,1,0,-78.5),fill('#B9A7A8')); cv.drawPath(xform(d_(3,5),1,1,0,-78.5),fill(dC)); cv.restore()
        cv.drawPath(starp(57,16,.72),fill(dC)); cv.drawPath(starp(49,16,.70),fill('#B9A7A8')); cv.drawPath(starp(45,16,.68),fill(dW))
        for i in range(16): cv.save(); cv.rotate(i*22.5); cv.drawPath(xform(petal(8.5,24),1,1,0,-9),fill('#B9A7A8')); cv.drawPath(xform(petal(4.6,15),1,1,0,-12),fill(dC)); cv.restore()
        cv.drawCircle(0,0,8.4,fill('#C9A05A')); cv.drawCircle(0,0,7.2,fill(dW))
    fx,fz=XS[2],.62; im=np.ascontiguousarray(printed(260,260,star_floor,7.)[...,:3]); g=cv2.resize(tex.fb(1024,sc=9,oc=6,seed=12),(im.shape[1],im.shape[0])); im=np.clip(im*(.80+.42*(g[...,None]-.5)),0,255).astype(np.uint8); fm=floor(5.2,5.2); fm.T=np.ascontiguousarray((fm.P[:,[0,2]]/5.2+.5).astype(np.float32)); S.add(fm,Skin(img=im,bump=g,bk=.004,rough=.30,coat=.35),(fx,FLOOR,fz)); S.add(floor(16,12),paint('#1E1019',.4,.3),(0,FLOOR-.004,1.))
    pit=lambda t:P(t,7.6,1.4,GO); p1=S.spot((fx-.9,FLOOR+3.4,fz+1.1),(fx,FLOOR,fz),46,'#FFEBD6',2.75,.75,.07,7.); p2=S.spot((fx+2.4,FLOOR+1.0,fz-1.5),(fx,FLOOR+.1,fz),52,RED,4.6,.7,.05,7.); p3=S.spot((fx-2.5,FLOOR+1.0,fz-1.3),(fx,FLOOR+.1,fz),52,BLU,4.8,.7,.05,7.); [q.__setitem__('dim',pit) for q in (p1,p2,p3)]; top=lambda t:1-.999*P(t,10.6,.8,GO); lights(S,lambda t:(XS[2],.1,.1),1.75,.86,1.55,1.55,top); l=S.lamp((XS[2]-.05,.62,.42),'#FFEBD2',.55,1.1); l['dim']=top; lr=S.lamp((XS[2]-.30,.40,.36),RED,1.6,.62); lr['dim']=top
    B_=Eye((XS[2]+.16,.52,1.95),(XS[2],.24,Z1),30,0,1.85,.010); star=np.array([XS[2],FLOOR,fz])
    def above(t):
        k=bez(.45,.0,.38,1.)(clamp((t-10.25)/2.6)); k2=GO(clamp((t-12.5)/2.4)); at=np.array([star[0]+.42*k**3+.03*k2,mix(1.62,FLOOR+.60+(.35 if D.tall else 0),k)+.10*k2,mix(1.02,fz+1.70,k**.85)+.40*k2]); v=star-at; a=math.atan2(at[2]-star[2],at[1]-star[1])+math.radians(mix(9.9,2.6,k)); d_=np.array([(star[0]-at[0])/max(.1,at[2]-star[2])*math.sin(a),-math.cos(a),-math.sin(a)]); ds=float(np.linalg.norm(v)); return Eye(at,at+unit(d_)*ds,mix(47,30,k),0.,ds if t>10.3 else mix(ds,1.8,1-clamp((t-9.6)/.7)),mix(.007,.012,k))
    J=np.array([XS[2],.20,Z1]); T1_,T2_=7.9,9.6
    def way(t):
        if t<T1_: return B_
        if t>=T2_: return above(t)
        C=above(T2_); q=GO(clamp((t-T1_)/(T2_-T1_))); at=B_.at*(1-q)+C.at*q; k1=GO(clamp((t-T1_)/1.15)); k2=GO(clamp((t-T1_-.6)/(T2_-T1_-.6))); d0,dj,dc=unit(B_.to-B_.at),unit(J-at),unit(C.to-C.at); d_=unit(unit(d0*(1-k1)+dj*k1)*(1-k2)+dc*k2); ds=float(np.linalg.norm(J-at)); return _Eye(at,at+d_*ds,mix(B_.fov,C.fov,q),0.,mix(B_.focus,C.focus,q),mix(B_.blur,C.blur,q))
    w0=[*WF]; S.path=lambda t:(WF.__setitem__(slice(None),w0),way(t))[1]; return S      # the lens of this picture, also when the next one is already being built


@pic('repair, healing, to build again, patience, what makes you stronger, scars that become beautiful','the pieces of a jar lie on the table, rise and find each other; on the word liquid gold runs through the cracks',least=3.8,group='jab',snd=lambda S,p,e,F:(S.row('cup-touch',[p.t0+.7+i*.22 for i in range(5)],db=-10.),S('shimmer-short-soft',e.get('mended',p.t0+2.6),db=-9.)),mended=('dib u dhis',14),word=('',18))
def dahab(D,p):
    t2=min(max(p.t0+2.2,p.T('mended',.6)),p.end-1.0); begin(D,(p.t0,15.15),(t2,19.9),(t2+1.3,21.6),rate=.8,stop=24.5,tall=(1.30,(0,.02,0),(0,.015,0))); S=room(D,lambda t:1-.30*P(t,21.6,1.4,GO))
    V=hero(5,24); JP=np.array([0.,0.,0.]); M0=place_((0,0,0),(52,20,24)); P_=np.vstack([V.pts[i]+V.mid[i] for i in range(V.n) if V.mesh[i] is not None]); M0[1,3]=-(P_@M0[1,:3]).min(); fl=_K.setdefault('fall2',Fall(V,M0,(0,-1.6,0),(1.,0,.2),burst=.60,seed=6,hop=.2)); g_=gather(V,lambda i:fl.pose(i,2.6),15.72,1.85,.46,.10)
    front=int(np.argmax([(V.mid[i][2]*1.2+V.mid[i][0]*-.25-abs(V.mid[i][1]-.27)*1.3) if V.mesh[i] is not None else -9 for i in range(V.n)])); out=V.mid*[1,0,1]; out/=np.maximum(np.linalg.norm(out,axis=1,keepdims=True),1e-6); r=R_(3); sh_=r.randn(V.n,3)
    last_=lambda t:P(t,20.75,1.10,EASY)      # the last piece comes home on "beddelaan"
    def pose(i,t):
        if t<15.72+.02:
            q=fl.pose(i,2.6); k=smooth((t-14.95)/.6)      # they are not dead: they tremble
            if k>0: q=q.copy(); q[1,3]+=.0035*k*(1+math.sin(t*9+i*2.1))*.5; q[:,:3]=rotv(sh_[i]*.012*k*math.sin(t*11+i))@q[:,:3]
            return q
        q=g_(i,t); gap=.0046*P(t,17.0,.8,GO)*(1-P(t,21.0,.95,GO))
        if q is None: q=np.c_[np.eye(3),V.mid[i]+out[i]*gap+[0,(V.mid[i][1]-.2)*gap*2.0,0]]
        if i==front:
            k=P(t,15.85,1.65,GO)*(1-last_(t)); q=q.copy(); q[:,3]+=rotv([0,-math.radians(ry(t)),0])@np.array([.150,.050+.006*math.sin(t*1.7),.105])*k; q[:,:3]=rotv(np.array([.25,.50,-.20])*k)@q[:,:3]
        return q
    ry=lambda t:20+26*GO(clamp((t-17.3)/5.2)); V.put(S,pose=pose,base=lambda t:place_(tuple(JP),(0,ry(t) if t>17.3 else 20,0))); sg=GOLDS()
    cen=surface(V.F,np.array(2.75),np.array(.34))[0]; far=[float(np.linalg.norm(q[len(q)//2,:0] if False else surface(V.F,q[:,0],q[:,1])[0].mean(0)-cen)) for _,q in V.lines]; mx=max(far)
    t0s=[19.70+1.45*(d/mx)**.9 for d in far]; seam_grow=lambda j,t:P(t,t0s[j],.80,GO); V.seams(S,sg,.0027,seam_grow); glow_on(S,sg,lambda t:.42*P(t,19.6,.5,GO)*(1-P(t,21.8,1.2,GO)))
    def tips(t):      # molten gold at the ends that still run
        o=[]; B=V.base(t)
        if B is None or not 19.6<t<22.3: return None
        for j,(ab,q,P0,rr) in enumerate(V.geo):
            k=seam_grow(j,t)
            if .01<k<.995: p=P0[min(len(P0)-1,int(k*(len(P0)-1)))]; o.append((*(B[:,:3]@p+B[:,3]),math.sin(math.pi*k)**.5))
        return np.array(o) if o else None
    S.dust(tips,'#FFC46A',.0055,1.6); S.dust(tips,'#FFE9C0',.0022,3.5)
    ig=S.lamp((0,.24,0),'#FFB85A',1.,.62); ig['dim']=lambda t:.55*P(t,19.8,1.2,GO)*(1-.6*P(t,22.0,1.5,GO))
    if p.o['word']: w=fitw(p.o['word'],.085,.33 if D.tall else .36); sign(S,p.o['word'],(0,0,.30) if D.tall else (.37,0,.16),w,.085,20.2,rot=0 if D.tall else -14)
    S.path=Trip(Eye((-.62,.47,1.52),(-.02,.16,0),27,0,1.6,.010),(15.2,3.6,Eye((-.42,.36,1.30),(-.01,.235,0),27,0,1.33,.010),dict(ease=GO)),(18.9,4.8,Eye((-.10,.33,1.40),(0,.225,0),27,0,1.38,.010),dict(ease=GO))); return S
@pic('something breaks and is made whole again in one sentence: a failure and a new beginning, a broken heart or plan','a jar on the table falls over and breaks; then the pieces come back and gold holds them',least=4.6,group='jab',snd=lambda S,p,e,F:(S('break',e.get('broken',p.t0+1.),db=-5.),S.row('cup-touch',[e.get('mended',p.t0+3.)-.1+i*.2 for i in range(5)],db=-10.),S('shimmer-short-soft',e.get('mended',p.t0+3.)+1.2,db=-9.)),broken=('jabay',14),mended=('dib u dhis',14))
def dheri(D,p):
    begin(D,tall=(1.30,(0,-.04,0),(0,-.05,0)),wide=(1.,(0,-.02,0),(0,-.03,0))); t1=max(p.t0+.9,min(p.T('broken',.22),p.end-3.9)); t2=max(t1+1.25,min(p.T('mended',.62),p.end-2.65)); S=room(D); V=hero(3,26); th=math.radians(16); M0=np.c_[rotv(np.array([0,0,-th])),[0,.0,0]]; Q=np.vstack([V.pts[i]+V.mid[i] for i in range(V.n) if V.mesh[i] is not None]); M0[1,3]=-(Q@M0[1,:3]).min(); fl=Fall(V,M0,(0,-2.4,.1),(.9,0,.3),burst=.42,seed=2); u=lambda t:(lambda q:.34*q+.46*q*q)(max(0.,t-t1)); td=1.55; g_=gather(V,lambda i:fl.pose(i,u(t2-.15)),t2-.15,td); lift=lambda t:.14*bez(.3,0,.4,1.)(clamp((t-t1+.75)/.50))*(1-clamp((t-t1+.16)/.16)**2)
    def base(t):
        if t>=t1: return place_((0,0,0))
        k=clamp((t-t1+.40)/.40); return np.c_[rotv(np.array([0,0,-th*k*k])),[0.,lift(t)+(M0[1,3]*k*k),0]]
    V.put(S,pose=lambda i,t:None if t<t1 else fl.pose(i,u(t)) if t<t2-.15 else g_(i,t),base=base); d_=[abs(float(surface(V.F,q[:,0],q[:,1])[0].mean(0)[1])-.16) for _,q in V.lines]; mx=max(d_+[1e-6]); sg=GOLDS(); V.seams(S,sg,.0030,lambda j,t:P(t,t2+td*.80+.45*d_[j]/mx,.55,GO) if t>t2 else 0.); glow_on(S,sg,lambda t:.5*P(t,t2+td*.8,.4,GO)*(1-.7*P(t,t2+td+1.,1.2,GO))); ig=S.lamp((0,.24,0),'#FFB85A',.6,.7); ig['dim']=lambda t:P(t,t2+td*.8,.8,GO)
    A,B_=p.o['broken'],p.o['mended']; at=(0,0,.32) if D.tall else (.345,0,.16); a=sign(S,A,at,fitw(A,.085,.33),.085,t1+.1,rot=0 if D.tall else -14,ink=WINE); mv=a.mv if hasattr(a,'mv') else None; f0=a.move; a.move=lambda t:(lambda q:(q[0],(q[1][0]-79*P(t,t2-.35,.6,EASY),q[1][1],0),q[2]))(f0(t)) if t<t2+.4 else None; sign(S,B_,at,fitw(B_,.085,.33),.085,t2+.75,rot=0 if D.tall else -14); L=p.end-p.t0+1.2; S.path=Trip(Eye((-.34,.42,1.62),(0,.20,0),27,0,1.62,.010),(p.t0-.2,L,Eye((.12,.34,1.34),(0,.205,0),27,0,1.33,.010),dict(ease=GO))); return S
@pic('a number of things: seven habits, three reasons, five steps, many kinds; what comes now','a row of raw clay vessels; one after another turns round and is painted porcelain, each with its number',least=3.2,group='tiro',snd=(('number','cup-touch',.10,-6.),),number=('7',2),word=('',20))
def safka(D,p):
    begin(D,tall=(1.05,(0,-.05,0),(0,-.06,0))); n=max(1,min(7,int(re.sub(r'\D','','0'+p.o['number'])) or 3)); tq=p.T('number',.30); S=World(F,env=his_light(),fill=1.,shine=1.); S.look=dict(vig=.20,bloom=.085,exp=1.,con=1.05); S.sway=(.0022,.22); S.ao=(.30,.80); S.mirror=0.; S.near=.05; S.add(card(9.,5.6),plumwall(9.,5.6),(0,.9,-.42)); lac=lacquer(); rows=({1:[1],2:[2],3:[1,2],4:[2,2],5:[2,1,2],6:[2,2,2],7:[2,3,2]}[n] if D.tall else [n] if n<5 else [(n+1)//2,n//2]); hs=.60; Y=[(len(rows)-1-j)*hs for j in range(len(rows))]; i=0; order=[2,4,1,3,5,0,6]
    for j,(m,y) in enumerate(zip(rows,Y)):
        sw=1.12 if D.tall else max(1.4,max(rows)*.40+.3); S.add(box(sw,.030,.42,.004),lac.but(mirror=0.) if y>0 else lac,(0,y-.030,-.21)); S.add(box(sw,.007,.004,.001),GOLDS(),(0,y-.018,.0015),shadow=False); y==0 and S.add(floor(sw,.42).moved((0,0,-.21)),lac)
        for c in range(m):
            nm,h_,pt=KV[order[i]]; x=(c-(m-1)/2)*(.335 if D.tall else .38); t=max(p.t0+.45,tq-.30)+i*min(.32,max(.14,(p.hi-tq)/max(1,n))); me,sk,_=raw(nm,h_*.94,pt,seed=5+order[i]); S.add(me,sk,move=lambda q,x=x,y=y,t=t:((x,y,-.17),(0,180*P(q,t,1.05,EASY)-math.degrees(math.atan2(x,2.4)),0),1.)); a=Nest(S,move=lambda q,x=x,y=y,t=t:((x,y,-.020),(mix(-88,-10,P(q,t+.45,.6,B)),0,0),1.)); tile_(a,.072,.072,str(i+1),5.4,q=30.); l=S.lamp((x-.05,y+.42,.34),'#FFEBD2',.55,.80); l['dim']=lambda q,t=t:.10+.90*P(q,t,.7,GO); i+=1
    if p.o['word']: w=fitw(p.o['word'],.10,.80 if D.tall else 1.2); sign(S,p.o['word'],(0,Y[-1]-.215 if D.tall else -.20,.06),w,.10,None,lean=-4.); S.lamp((0,Y[-1]-.02,.45),'#FFEBD2',.35,.6)
    lights(S,lambda t:(0,Y[0]/2+.1,0),2.0 if D.tall else 2.4,.55,1.5,1.45); c=Y[0]/2+(.22 if D.tall else .17)-(.05 if p.o['word'] else 0); hh=(Y[0]+.72+(.16 if p.o['word'] else 0)); d=max(hh/2/.325,(1.10 if D.tall else max(1.4,max(rows)*.40+.3))/2/(.325*W/H)); L=p.end-p.t0+1.2; S.path=Trip(Eye((-.30,c+.22,d*1.12),(0,c,-.15),36,0,d*1.1,.008),(p.t0-.2,L,Eye((.16,c+.12,d*.98),(0,c,-.15),36,0,d,.008),dict(ease=GO))); return S

def guri_(S,QX,T):
    show=lambda t:True
    broken(S,Vessel('aqal',.170,p_aqal,17,seed=8,nt=220,nv=110,q=20.),(QX-.02,TY,TZ-.13),0,T,r=.0021,far=.07,up=.06,show=show,face=(-.55,0,1)); [figure(S,(QX+dx,TY,TZ+dz),k,h,ro) for dx,dz,k,h,ro in ((-.105,.125,'aabbo',.150,14),(.040,.150,'hooyo',.138,-6),(-.032,.185,'gabadh',.088,4))]; spotlit(S,QX,T-.05)
def lacag_(S,DX,T):
    show=lambda t:True
    bw=broken(S,Vessel('baaquli',.105,p_bowl,14,seed=4,nt=220,nv=100,q=22.),(DX,TY,TZ),0,T,r=.0017,far=.065,up=.055,show=show,face=(-.2,0,1)); r=R_(5); cm=coin3(.0205,.0036); cg=Skin('#FFC25A',rough=.30,metal=.80,emit=.16,coat=.2); q=[]
    for i in range(46): a,d,l=r.rand()*6.28,.070*math.sqrt(r.rand()),0; hh=.058+.030*(1-(d/.074)**2)*r.rand()**.6+.0; q.append((cm,(DX+d*math.cos(a),TY+hh,TZ+d*math.sin(a)),((r.rand()-.5)*50,r.rand()*360,(r.rand()-.5)*50)))
    for i in range(7): q.append((cm,(DX+.118+r.randn()*.0012,TY+i*.0037,TZ+.085+r.randn()*.0012)))
    for i in range(4): q.append((cm,(DX+.074+r.randn()*.0012,TY+i*.0037,TZ+.118+r.randn()*.0012)))
    q.append((cm,(DX-.085,TY,TZ+.125))); S.add(merge(*q),cg); spotlit(S,DX,T-.08)
def adduun_(S,WX,T):
    show=lambda t:True
    wv=Vessel('kubad',.215,p_world,20,seed=12,nt=260,nv=130,q=30.,wall_=.007); broken(S,wv,(WX,TY+.052,TZ-.05),0,T,r=.0019,far=.085,up=.05,show=show,face=(-.7,0,1)); foot,fs,_=turned([(0,0),(.40,0),(.44,.06),(.40,.16),(.20,.34),(.14,.52),(.22,.74),(.40,.92),(.42,1.)],.066,lambda s:(s.line(.12,.10),s.gold(.93,.14),petals(s,.18,12,.62,.9,(COB,WHITE,WINE,WHITE),False)),q=40.,n=60,m=40,wall_=.005); S.add(foot.moved(sc=(1.9,1,1.9)),fs,(WX,TY,TZ-.05)); R_g=.1075; S.add(tube([(R_g*1.10*math.sin(a),R_g*1.10*math.cos(a),0) for a in np.linspace(-.05,math.pi+.05,60)],.0040,10),GOLDS(),(WX,TY+.052+R_g,TZ-.05),(0,-18,0)); spotlit(S,WX,T-.02)
def cilmi_(S,BX,T):
    show=lambda t:True
    Y0=TY
    for i,(w_,h_,d_,ro,a,b) in enumerate(((.215,.034,.150,4,COB,WINE),(.195,.030,.138,-7,WINE,COB),(.178,.030,.126,3,COB,WINE))):
        def cover(cv,w_=w_,d_=d_,a=a,b=b): W_,D_=w_*100,d_*100; cv.drawRect(skia.Rect.MakeWH(W_,D_),fill(a)); cv.drawRect(skia.Rect.MakeXYWH(.9,.9,W_-1.8,D_-1.8),stroke(GOLD,.14)); cv.save(); cv.translate(W_/2,D_/2); rosette(cv,min(W_,D_)*.30,WHITE,b); cv.restore()
        def spine(cv,w_=w_,h_=h_,a=a,b=b): W_,H_=w_*100,h_*100; cv.drawRect(skia.Rect.MakeWH(W_,H_),fill(a)); [cv.drawRect(skia.Rect.MakeXYWH(x-.10,0,.20,H_),fill(GOLD)) for x in (W_*.12,W_*.30,W_*.70,W_*.88)]; cv.save(); cv.translate(W_/2,H_/2); cv.drawPath(poly([(0,-.95),(1.5,0),(0,.95),(-1.5,0)],True),fill(WHITE)); cv.drawPath(poly([(0,-.45),(.75,0),(0,.45),(-.75,0)],True),fill(b)); cv.restore()
        n=Nest(S,(BX,Y0,TZ-.03),ro); pc=paint(a,.17,.95); n.put(box(w_,.0045,d_,.0018),pc); n.put(box(w_,.0045,d_,.0018),pc,(0,h_-.0045,0)); n.put(box(w_,h_,.0052,.0022),pc,(0,0,d_/2-.0024)); n.put(box(w_-.010,h_-.007,d_-.012,.001),paint('#EFE6D8',.5,.2),(0,.0035,-.003)); n.put(card(w_-.004,h_-.004),Skin(img=np.ascontiguousarray(printed(w_*100,h_*100,spine,40.)[...,:3]),rough=.15,coat=1.),(0,h_/2,d_/2+.0004),shadow=False); n.put(card(w_-.004,d_-.004),Skin(img=np.ascontiguousarray(printed(w_*100,d_*100,cover,24.)[...,:3]),rough=.15,coat=1.),(0,h_+.0003,0),(-90,0,0),shadow=False)
        z_=d_/2+.0016; rr_=R_(20+i); ln=[[(-w_*.33+rr_.randn()*.004,.001,z_),(-w_*.29,h_*.4,z_),(-w_*.21,h_*.62,z_),(-w_*.17,h_+.0012,z_),(-w_*.10,h_+.0016,d_*.28),(-w_*.16,h_+.0016,d_*.02),(-w_*.05,h_+.0016,-d_*.20)],[(-w_*.21,h_*.62,z_),(-w_*.05,h_*.50,z_),(w_*.06,h_*.72,z_),(w_*.12,h_+.0012,z_),(w_*.22,h_+.0016,d_*.22)],[(w_*.06,h_*.72,z_),(w_*.20,h_*.35,z_),(w_*.27,.001,z_)]]; sg=GOLDS(); glow_on(S,sg,lambda t:.40*P(t,T,.4,GO)*(1-P(t,T+1.05,1.2,GO)))
        for j,q in enumerate(ln):
            pth=smooth3(q,46); it=n.put(tube(pth,.0015*(1+.35*np.interp(np.arange(46),np.linspace(0,46,9),rr_.rand(9))),7),sg,shadow=False); full=it.mesh.I
            def gr(t,it=it,full=full,j=j,i=i):
                k=P(t,T-.05+.14*i+.16*j,.75,GO); it.vis=k>.01; a_=max(1,int(k*45)); m_=Mesh.__new__(Mesh); m_.P,m_.N,m_.T=it.mesh.P,it.mesh.N,it.mesh.T; nn=45*7; m_.I=np.ascontiguousarray(full[np.r_[np.arange(a_*7),nn+np.arange(a_*7)]]); it.mesh=m_; it.on=it.on and k>.01
            S.ticks.append(gr)
        Y0+=h_+.0006
    cap=Nest(S,(BX+.004,Y0,TZ-.03),32); cp=paint('#2A3C86',.20,.85); cap.put(lathe([(1e-4,0),(.047,0),(.050,.004),(.046,.032),(1e-4,.034)],50),cp); cap.put(box(.140,.0052,.140,.0022),cp,(0,.032,0)); cap.put(merge(tube([(0,.0385,0),(.035,.0405,.028),(.066,.0385,.056),(.0715,.030,.0615),(.072,.010,.062)],.0016,8),(ballm(.0050,14),(0,.0388,0)),(lathe([(1e-4,0),(.0060,0),(.0045,.014),(.0020,.020),(1e-4,.021)],16),(.072,-.010,.062))),GOLDS()); spotlit(S,BX,T)

WAX=dict(guri=(guri_,.34,.17),lacag=(lacag_,.30,.12),adduun=(adduun_,.30,.27),cilmi=(cilmi_,.30,.15))
@pic('what can go wrong or be healed in life: the home, money, learning, the whole world','small porcelain things with one piece missing: a house with a family, a bowl of coins, a globe, books; each gets its piece and its gold on its word',least=3.2,group='waxyaabo',snd=(('things','cup-touch',.05,-6.),),things=(['guri','lacag','cilmi'],(7,1,4)),labels=([],(14,0,4)))
def noloshaada(D,p):
    begin(D); V=[x for x in p.o['things'] if x in WAX] or ['guri']; n=len(V); T=p.Ts('labels' if len(p.o['labels'])==n else 'things',.12,.68); S=room(D,at=lambda t:(S_[0](t),.1,0) if S_ else (0,.1,0)); S_=[]; st=.52 if D.tall else .46; X=[i*st for i in range(n)]
    for i in range(n):
        for x,z,k in (((X[i]+.27,-.30,(4,1,5)[i%3]),) if D.tall else ((X[i]+.23,-.34,(4,1,5)[i%3]),)): S.add(*turned(*KV[k],seed=5+k)[:2],(x,0,z))
        if D.tall and i: q=Nest(S,(X[i]-.05,.80-.16,-1.22)); rosette_plate(q,.17,.10); q=Nest(S,(X[i]+.36,1.02-.13,-1.22)); rosette_plate(q,.14,.084)
    for i,(k,x,t) in enumerate(zip(V,X,T)):
        f,wd,h=WAX[k]; f(S,x,t); l=p.o['labels'][i] if len(p.o['labels'])==n else ''
        if l: sign(S,l,(x,0,.265),fitw(l,.060,.34),.060,t+.1)
    if D.tall or n>3:
        dz=lambda i:max(.98,WAX[V[i]][1]*3.35) if D.tall else 1.22; E=lambda i,k=1.:Eye((X[i]-.09,.34,dz(i)*k),(X[i],.150 if D.tall else .125,0),36 if D.tall else 30,0,dz(i)*k,.010); path=[E(0,1.12)]; path+=[(p.t0-.2,max(.6,T[0]-p.t0+.4),E(0))]+[(max(T[i-1]+.25,T[i]-1.15),1.25,E(i),dict(ease=GO)) for i in range(1,n)]; S.path=Trip(*path); xc=lambda t:float(S.path(t).to[0])
    else: c=(X[0]+X[-1])/2; S.path=Trip(Eye((c-.42,.52,2.0),(c,.13,0),30,0,2.,.010),(p.t0-.2,p.end-p.t0+1.2,Eye((c+.14,.42,1.62),(c,.125,0),30,0,1.62,.010),dict(ease=GO))); xc=lambda t:c
    S_.append(xc); return S
@pic('hope, faith, the light inside you, strength, trust, prayer answered, a good heart','a jar with golden cracks begins to glow from inside; its light falls on a small family',least=3.0,group='ilays',snd=(('word','shimmer-short-soft',.0,-9.),),word=('rajo',18),family=('haa',4))
def ilays(D,p):
    begin(D,tall=(1.30,(0,-.02,.05),(0,-.035,0))); t1=max(p.t0+.9,p.T('word',.45)); li=lambda t:P(t,t1-.2,1.3,GO); S=room(D,lambda t:1-.58*li(t)); sg=GOLDS(); V=hero(5,24); V.put(S,base=lambda t:place_((.06,0,0),(0,46.,0))); V.seams(S,sg,.0026); lantern(S,V,lambda t:.52*li(t)); glow_on(S,sg,lambda t:1.9*li(t)); JX=.06; i1=S.lamp((JX,.20,0),'#FFB45A',2.6,.80); i1['dim']=lambda t:.07+.93*li(t); i2=S.lamp((JX-.02,.50,.02),'#FFC070',.8,.9); i2['dim']=li; b_=S.spot((JX,.30,0),(JX-.02,1.4,0),30,'#FFC477',2.2,.95,.05,1.6,beam=.55,shadow=False); b_['dim']=li; i3=S.lamp((JX-.15,.17,.20),'#FFB868',1.9,.62); i3['dim']=lambda t:.05+.95*li(t)
    fam=str(p.o['family']).lower() not in('maya','no',''); fam and [figure(S,(JX+dx,0,dz),k,h,ro) for dx,dz,k,h,ro in ((-.270,.12,'aabbo',.175,30),(-.185,.185,'hooyo',.160,22),(-.245,.235,'gabadh',.104,32))]; V0=np.vstack([p_[2][::3] for p_ in V.geo]); B=place_((JX,0,0),(0,46.,0)); Pq=V0@B[:,:3].T+B[:,3]; S.dust(lambda t:Pq if li(t)>.01 else None,'#FFB85A',.004,lambda t:.34*li(t)); w=p.o['word']; w and sign(S,w,(-.03,0,.34) if D.tall else (.46,0,.14),fitw(w,.080,.33),.080,t1+.15,rot=0 if D.tall else -14); L=p.end-p.t0+1.2; S.path=Trip(Eye((-.52,.42,1.55),(-.03,.22,0),27,0,1.6,.010),(p.t0-.2,L,Eye((-.16,.33,1.38),(-.02 if D.tall else .08,.215,0),27,0,1.38,.010),dict(ease=GO))); return S


@pic('a hard time, a journey, storm, courage; you are carried on or you go under','a porcelain boat with the golden jar in it on a dark sea at the red evening; if there is a word for sinking, it goes under on it',least=2.8,group='bad',snd=lambda S,p,e,F:S.air(p.t0+.1,min(p.end,p.t0+3.),db=-10.),sink=('',14))
def doon(D,p):
    if p.o['sink']: t1=max(p.t0+1.2,p.T('sink',.55)); begin(D,(p.t0,34.75-(t1-p.t0)),(t1,34.75),rate=.9,stop=36.9,tall=(1.62,(0,.10,0),(0,.20,0)))
    else: begin(D,(p.t0,28.),rate=1.,stop=34.4,tall=(1.62,(0,.10,0),(0,.20,0)))
    a0=float(NOW[0](p.t0))-.2
    sk=sky('#0A0F28','#262450','#A8304E',ground='#100E1E',stars=.0,clouds=.72,cloud='#7A5A82',sun=((.80,.06,-.60),'#FF4E66',.30,2.2),seed=9,k=.80,curve=.36); S=sea_(sk,'#10183A',3.6,.95,5,.022,'#3A2646',1.25); dn=lambda t:bez(.50,.0,.50,1.)(clamp((t-34.55)/2.2))
    def mv(t): k=dn(t); q=t*1.9; return (.10*math.sin(t*.7)-.10*k,-.085+.030*math.sin(q)-1.75*k**1.35,0),(5*math.sin(q*.8+.6)+10*k,-24+3*math.sin(t*.5),3.6*math.sin(q*.62)+24*k**.9),1.
    bt=boat(S,mv); jar_at(S,lambda t:(lambda B:_mul(B,place_((-.14,BH*.235,0),(0,40,0))))(place_(*mv(t))),lambda t:.10); r=R_(3)
    S.sun((.50,-.60,-.62),'#D9E0FF',.95,.04,2.6,(0,.5,0)); S.sun((-.86,-.28,-.10),'#FF4A68',2.1,.04,2.6,(0,.5,0)); S.sun((.7,-.35,.6),BLU,1.3,.04,2.6,(0,.5,0)); drops=r.rand(420,4)
    def spray(t): d=drops.copy(); u=(d[:,3]+t*.55)%1.; P_=np.stack([-4.5+9*d[:,0]+1.4*u,2.6-3.0*u*(.8+.4*d[:,1]),-1.6+4.2*d[:,2],np.full(len(d),1.)],1); return P_
    S.dust(spray,'#C9CFF0',.0035,.30); ring=np.linspace(0,2*np.pi,200)
    for j in range(3):      # rings around the boat that goes down
        def rg(t,j=j): k=clamp((t-34.9-.42*j)/2.2); return None if not 0<k<1 else np.stack([BL*.50*np.cos(ring)*(1+.55*k),ring*0+.004,.50*np.sin(ring)*(1+1.1*k),np.full(200,.9*(1-k)**1.4*min(1.,k*6))],1)
        S.draw(rg,'#C9CFF0',.017,.34,one=True)
    S.path=Trip(Eye((-.75,.90,5.35),(.04,.80,0),30,0,5.3,.012),(a0,(3.6 if p.o['sink'] else 6.),Eye((-.28,.56,4.05),(.03,.46,0),30,0,4.0,.012),dict(ease=GO))); return S

@pic('despair, deep trouble, it goes down and down; and if there is a word for it: up again to the light','the golden jar sinks through deep blue water between stones, bubbles and rays of light; on the word it shines and rises',least=3.2,group='bad',snd=lambda S,p,e,F:S.air(p.t0+.1,min(p.end,p.t0+3.),db=-9.),up=('',14))
def biyaha(D,p):
    if p.o['up']: t1=max(p.t0+1.4,p.T('up',.6)); begin(D,(p.t0,max(35.7,39.0-(t1-p.t0)*1.1)),(t1,39.0),rate=.8,stop=40.5,tall=(1.32,(0,0,0),(0,0,0)))
    else: begin(D,(p.t0,35.7),rate=.72,stop=38.7,tall=(1.32,(0,0,0),(0,0,0)))
    top=lambda d:np.clip(d[...,1:2],0,1); dk=lambda t:1-.62*P(t,37.35,1.3,GO)+.62*P(t,39.0,.9,GO); up=lambda t:P(t,38.95,1.0,GO)
    env=Env(lambda d:bl('#0A1838',.8)+(bl('#7FB2E8',1.7)-bl('#0A1838',.8))*top(d)**2.2+np.clip(-d[...,1:2],0,1)*0); S=World(F,env=env,fill=1.25,shine=1.,fog=.175,fogc='#102248'); S.look=dict(vig=.30,bloom=.12,exp=1.12,con=1.06); S.ao=(.30,.7); S.sway=(.006,.30); S.dim=dk; S.fogc='#12264C'
    f1=tex.fb(1024,sc=7,oc=3,seed=31); f2=tex.fb(1024,sc=11,oc=3,seed=32); c1=np.clip(1-np.abs(f1-.5)*13,0,1)**1.6; c2=np.clip(1-np.abs(f2-.5)*13,0,1)**1.6; ca=np.clip(c1*.75+c2*.6,0,1); im=np.clip(np.array(bgr8('#2C5FA8'),np.float32)*(.55+.45*f1[...,None])+np.array([255,248,236],np.float32)*ca[...,None]*.95,0,255).astype(np.uint8); sf=Skin(img=im,emit=1.5,rough=.9,size=6.,two=True); g=floor(70,70); S.add(g,sf,(0,2.7,0),(180,0,0),shadow=False); S.ticks.append(lambda t:(sf.off.__setitem__(0,.013*t),sf.off.__setitem__(1,.019*t)))
    S.add(card(90,60),glow('#0B1836',1.),(0,-6,-26),shadow=False); cau=np.ascontiguousarray(cv2.resize(cv2.cvtColor((np.clip(.10+ca,0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR),(512,512),interpolation=cv2.INTER_AREA)); r=R_(6)
    for x,z_,a,k in ((-1.7,-1.2,18,5.),(.5,-.6,15,7.),(2.3,-1.9,17,4.6),(-.3,.7,11,5.)): S.spot((x*1.35,3.6,z_-.7),(x*.45,-2.4,z_*.4+.2),a,'#BFE0FF',k,.75,.10,9.,beam=.055,shadow=True,img=cau)
    S.sun((.30,-.92,-.30),'#CFE4FF',1.25,.08,1.8,(0,.2,0)); S.sun((-.85,-.15,.35),'#FF4A78',.55,.04,1.6,(0,.2,0)); S.air=(30,11.,.55,.8)
    sink=lambda t:1.18-1.62*bez(.30,.10,.45,1.)(clamp((t-35.4)/3.6)); ris=lambda t:2.55*bez(.62,.0,.80,.72)(clamp((t-39.0)/1.35))
    def jm(t): a=clamp((t-35.4)/3.6); return place_((.05*math.sin(t*.9),sink(t)+ris(t)-.23,.10),(16*math.sin(t*.62+.4)*(1-.8*up(t)),40+18*(t-36),13*math.sin(t*.51)*(1-.8*up(t))+10*(1-up(t))))
    jl=lambda t:.10+.90*up(t); jar_at(S,jm,jl); l=S.lamp((0,0,0),'#FFBE72',2.4,1.5); S.ticks.append(lambda t:(l.__setitem__('at',jm(t)@np.array([0,.25,0,1.])),l.__setitem__('dim',jl(t))))
    boat(S,lambda t:((-1.55-.12*(t-36),.55-.62*(t-35.6)*.62,-2.3),(20+6*(t-36),30+3*(t-36),-32-7*(t-36)),1.))
    sk_=[Skin(c,img=None,rough=.86) for c in ('#2B2A38','#352C3C','#23283A')]
    for i,(x,z_,r0,t0,v0) in enumerate(((-.98,.05,.28,35.70,.86),(.92,-.50,.36,35.90,.84),(.22,-1.45,.44,35.50,.80),(1.42,.40,.22,36.20,.92),(-.56,.62,.17,36.55,.94),(-1.95,-1.2,.40,36.10,.76),(2.15,-1.6,.46,36.35,.78),(-.10,-.95,.30,37.0,.86))): ax=r.randn(3)*16; S.add(rock(r0,40+i),sk_[i%3],move=lambda t,x=x,z_=z_,t0=t0,v0=v0,ax=ax:((x+.05*math.sin(t+x),2.9-v0*(t-t0)*1.05,z_),tuple(ax*(t-t0)),1.) if t>t0-.25 else None)
    b=r.rand(260,4)
    def bub(t): j=jm(t)[:,3]; u=(b[:,3]+t*(.22+.12*b[:,0]))%1.; rr=.10+.55*u*b[:,1]; a=b[:,2]*6.28+t*.6; return np.stack([j[0]+rr*np.cos(a)*.7,j[1]+.30+2.3*u,j[2]+rr*np.sin(a)*.7,np.clip(1.2-u,0,1)*(.35+.65*b[:,0])],1)
    S.dust(bub,'#CFE6FF',.0052,.55); S.dust(lambda t:np.c_[(b[:,:3]-.5)*[6,4.6,4]+[.05*math.sin(t*.4),.03*math.sin(t*.3),0],.3+.7*b[:,3]],'#BFD8F5',.0032,.34)
    S.path=Trip(Eye((.06,.70,2.62),(-.10,.62,0),32,0,2.55,.013),(36.0,2.9,Eye((-.16,-.24,2.28),(-.08,-.33,0),32,0,2.2,.013),dict(ease=GO)),(38.95,1.45,Eye((-.05,1.55,2.30),(-.02,1.72,0),32,0,2.2,.013),dict(ease=bez(.55,.02,.75,.75)))); return S

@pic('a new day, relief, it is over, a new beginning, you made it, thank God','at sunrise the golden jar comes up out of the sea, drops fly, rings run over the water; beside it he in a plate or a plate with a word',least=2.8,group='ilays',snd=lambda S,p,e,F:S('shimmer-short-soft',p.t0+.8,db=-9.),word=('Waaberi',16))
def waaberi(D,p):
    begin(D,(p.t0,39.35),(p.t0+1.1,40.0),rate=.55,stop=43.6,tall=(1.72,(-.04,.05,0),(-.11,.07,0)))
    sk=sky('#3B3F78','#B0587E','#FFC384',ground='#3A2436',stars=.0,clouds=.55,cloud='#FFB9A6',sun=((.185,.035,-.98),'#FFC27A',2.6,3.0),seed=4,k=.90); S=sea_(sk,'#33305C',2.8,.62,8,.006,'#E59A86',1.0); S.look=dict(vig=.18,bloom=.11,exp=1.0,con=1.05)
    y_=lambda t:-.52+.44*bez(.16,.72,.30,1.)(clamp((t-39.72)/1.15))+.012*math.sin((t-40)*2.6); jm=lambda t:place_((-.33,y_(t),.0),(3.*math.sin((t-39.7)*2.3)*math.exp(-(t-39.7)*.5),32+9*(t-40),4.2*math.sin((t-39.7)*1.9+1)*math.exp(-max(0,t-39.7)*.45))); jl=lambda t:1.-.35*P(t,40.3,.8,GO); jar_at(S,jm,jl); l=S.lamp((-.33,.05,.02),'#FFBE72',2.1,1.2); l['dim']=jl
    S.sun((-.42,-.24,.70),'#FFC58A',2.5,.04,1.5,(-.2,.2,0)); S.sun((.62,-.52,-.58),'#E9E4FF',.62,.05,1.5,(-.2,.2,0)); mvp=lambda t:((.46 if not D.tall else .20,-.105+.055*P(t,39.7,1.5,GO)+.006*math.sin(t*1.7),-.55 if not D.tall else -.75),(0,-6,0),1.); his_plate(S,(0,0,0),R1=.305,R0=.222,tilt=0,move=mvp,stand=False,coat=.15) if HIM[0] else word_plate(Nest(S,move=mvp),.305,.222,p.o['word'] or ' ',.12)
    r=R_(8); n=420; a=r.rand(n)*6.28; v=np.stack([np.cos(a)*(.25+.75*r.rand(n))*.55,1.15+1.35*r.rand(n)**1.3,np.sin(a)*(.25+.75*r.rand(n))*.55],1); t0=39.80+.30*r.rand(n)**1.5; p0=np.stack([-.33+np.cos(a)*.15,a*0,np.sin(a)*.15],1)
    def drops(t): u=np.maximum(0,t-t0)*.62; P_=p0+v*u[:,None]; P_[:,1]-=4.9*u*u; k=(t>t0)&(P_[:,1]>0); return np.c_[P_,(.35+.65*r2)*k][k] if k.any() else None
    r2=r.rand(n); S.dust(drops,'#FFE6CC',.0042,1.5); ring=np.linspace(0,2*np.pi,200)
    for j in range(4):
        def rg(t,j=j): k=clamp((t-39.86-.26*j)/1.9); q=.15+.95*k**.8; return None if not 0<k<1 else np.stack([-.33+q*np.cos(ring),ring*0+.003,q*np.sin(ring),np.full(200,(1-k)**1.5*min(1.,k*8))],1)
        S.draw(rg,'#FFE3C6',.0068,.42,one=True)
    W0=lambda i:lambda t:(lambda B,q:np.array([(*(B[:,:3]@(q+[0,-.16*((t*1.3+i*.37)%1),0])+B[:,3]),1.)]) if t<41 else None)(jm(t),np.array([.17*math.cos(i*1.9),.20+.02*(i%3),.17*math.sin(i*1.9)]))
    S.path=Trip(Eye((-.02,.27,2.02),(.035,.215,-.1),30,0,2.0,.010),(39.5,2.2,Eye((.02,.30,1.86),(.055,.205,-.1),30,0,1.85,.010),dict(ease=bez(.30,.2,.4,1.)))); return S

# ================================================================ more things on the same table
@pic('little by little, saving, to collect, a habit that grows, a sum of money','golden coins fall one after another into a painted bowl until it is full; a tile counts',least=3.0,group='tiro',snd=lambda S,p,e,F:S.row('cup-touch',[p.t0+.7+i*max(.16,(e.get('to',p.end-.8)-p.t0-.8)/9) for i in range(9)],db=-9.),to=('1000',10),word=('',18))
def buuxin(D,p):
    begin(D,tall=(1.22,(0,.03,0),(0,.02,0))); t1=max(p.t0+1.6,p.T('to',.7)); S=room(D); me,sk,_=turned('baaquli',.20,p_bowl,q=26.,n=120,m=110,seed=4); S.add(me,sk); r=R_(5); R=.185; cm=coin3(.034,.006); cg=Skin('#FFC25A',rough=.30,metal=.80,emit=.16,coat=.2); N_=120; Q=[]
    for i in range(N_): k=i/N_; a,d=r.rand()*6.283,R*(.34+.60*k**.6)*math.sqrt(r.rand()); y=.030+.135*k**.75+.050*k*(1-(d/R)**2); Q.append((d*math.cos(a),y,d*math.sin(a),((r.rand()-.5)*46,r.rand()*360,(r.rand()-.5)*46),max(p.t0+.35,.0)+(t1-p.t0-.35)*k))
    for x,y,z,ro,t0 in Q: S.add(cm,cg,move=lambda t,x=x,y=y,z=z,ro=ro,t0=t0:None if t<t0-.55 else ((x*.75+x*.25*clamp((t-t0+.55)/.55),y+.62*(1-clamp((t-t0+.55)/.55)**2),z),(ro[0]+(1-clamp((t-t0+.55)/.55))*420,ro[1],ro[2]),1.),shadow=False)
    [S.add(merge(*[(cm,(x+r.randn()*.002,i*.0062,z+r.randn()*.002)) for i in range(m)]),cg) for x,z,m in ((.27,.10,6),(-.25,.14,3),(.215,.20,2))]; m=re.search(r'[\d.,]+',p.o['to']); v1=float(re.sub(r'[^\d]','',m.group(0)) or 0) if m else 0; pre,post=(p.o['to'][:m.start()],p.o['to'][m.end():]) if m else (p.o['to'],''); w,h=.36,.115; n=Nest(S,(0,0,.33) if D.tall else (.46,0,.14),(-9,0 if D.tall else -14,0)); n.put(box(w,h,.009,.0032),paint('#F6F1EA',.16,.95)); it=n.put(card(w-.004,h-.004),Skin(img=np.zeros((8,8,3),np.uint8),rough=.15,coat=1.),(0,h/2,.0051),shadow=False); st={'v':None}
    def up(t):
        k=GO(clamp((t-p.t0-.4)/(t1-p.t0-.4))); v=v1 if k>=.999 else round(v1*k,-int(max(0,math.floor(math.log10(max(v1,1)))-1))); s=pre+('{:,.0f}'.format(v) if ',' in p.o['to'] or v1>=10000 else '%.0f'%v)+post
        if s==st['v']: return
        st['v']=s; z=min(fit(s,MAR,h*62,w*100-5,.04),fit(p.o['to'],MAR,h*62,w*100-5,.04)); it.skin.paint(np.ascontiguousarray(printed(w*100,h*100,lambda cv:(cv.drawRect(skia.Rect.MakeWH(w*100,h*100),fill(WHITE)),cv.drawRect(skia.Rect.MakeXYWH(.55,.55,w*100-1.1,h*100-1.1),stroke(GOLD,.22)),cv.drawPath(tpath(s,MAR,z,w*50,h*50+z*.36,'c',.04),fill(COB))),22.)[...,:3]))
    S.ticks.append(up); up(p.t0); p.o['word'] and sign(S,p.o['word'],(0,.0,.47) if D.tall else (-.44,0,.12),fitw(p.o['word'],.062,.33),.062,t1+.1,rot=0 if D.tall else 14); spotlit(S,0,p.t0+.4,y=.55,k=.8,r=.9); L=p.end-p.t0+1.2; S.path=Trip(Eye((-.44,.62,1.56),(0,.14,0),30,0,1.65,.010),(p.t0-.2,L,Eye((.12,.50,1.28),(0,.145,0),30,0,1.35,.010),dict(ease=GO))); return S
@pic('one strong word, a feeling, an advice in one word','letters of white porcelain with golden edges come down on the table one after another and shine in it',least=2.6,group='eray',snd=(('word','cup-touch',.25,-4.),),word=('SABIR',10),line=('',24))
def eray(D,p):
    begin(D); S=room(D); wd=p.o['word'].upper(); t1=p.T('word',.22); f=SANS; L_=wd.split() if D.tall and ' ' in wd else [wd]; k=1/70.; W_=lambda s:(tw(s,f,100.)+4.*(len(s)-1))*k; w=.485 if D.tall else 1.28; y=.075 if p.o['line'] else 0.; hs=[min(.26 if D.tall else .34,w/W_(q)) for q in L_]
    for j,(q,h) in reversed(list(enumerate(zip(L_,hs)))):
        g=Sword(S,q,(0,y,-.03*(len(L_)-1-j)),h,f,h*.22,paint(WHITE,.14,1.),'drop',t1-.25+.30*j,step=min(.09,.6/max(1,len(q))),d=.62,track=.04); gs=GOLDS(); [setattr(i,'skin',gs) for i in g.L if not i.skin.cut]; y+=h+.035
    if p.o['line']: sign(S,p.o['line'],(0,0,.26),fitw(p.o['line'],.055,.36 if D.tall else .7),.055,max(t1+.6,p.T('line',.65)))
    for x,z,k in (((-.29,-.34,4),(.33,-.42,1)) if D.tall else ((-.86,-.12,1),(.84,-.16,4),(-1.10,.10,0))): nm,h_,pt=KV[k]; me,sk,_=turned(nm,h_,pt,seed=5+k); S.add(me,sk,(x,0,z))
    spotlit(S,0,p.t0+.3,y=.55,k=.7,r=.9); L=p.end-p.t0+1.2; c=max(.16,y*.5+.05); q=1. if D.tall else 1.04; S.path=Trip(Eye((-.34,.40,1.72*q),(0,c,0),36,0,1.75,.010),(p.t0-.2,L,Eye((.16,.30,1.45*q),(0,c,0),36,0,1.46,.010),dict(ease=GO))); return S
WHO9=('aabbo','hooyo','wiil','gabadh')
@pic('family, parents, children, people who are close or far from each other, marriage, neighbours','small porcelain figures on the shining table; on the word they come together or go apart',least=2.8,group='qof',snd=(('word','cup-touch',.2,-7.),),who=(['aabbo','hooyo','gabadh'],(7,1,5)),word=('qoys',18),way=('isu',4))
def qoys(D,p):
    begin(D); S=room(D); V=[x if x in WHO9 else 'aabbo' for x in p.o['who']]; n=len(V); t1=max(p.t0+.9,p.T('word',.5)); near=str(p.o['way']).lower()!='kala'; HT=dict(aabbo=.36,hooyo=.33,wiil=.22,gabadh=.21); gp=[.0]
    for a,b in zip(V,V[1:]): gp.append(gp[-1]+(.150 if a in('aabbo','hooyo') and b in('aabbo','hooyo') else .125))
    X=np.array(gp)-gp[-1]/2; far=1.85 if D.tall else 2.6; k_=lambda t:P(t,t1-.35,1.25,EASY); s_=(lambda t:mix(far,1.,k_(t))) if near else (lambda t:mix(1.,far,k_(t)))
    for i,(k,x) in enumerate(zip(V,X)): nn=figure(S,(0,0,0),k,HT[k]); zz=.055*(-1)**i+(.06 if k in('wiil','gabadh') else 0); nn.move=lambda t,x=x,zz=zz,i=i:((float(x)*s_(t),.006*abs(math.sin(t*6+i))*(math.sin(math.pi*k_(t))),zz),(0,(-x*60 if near else x*130*k_(t)),0),1.)
    w=p.o['word']; w and sign(S,w,(0,0,.30),fitw(w,.075,.34),.075,t1+.45); l=S.lamp((0,.46,.30),'#FFE0B0',.75,.9); l['dim']=lambda t:.35+.65*(k_(t) if near else 1-k_(t)); nm,h_,pt=KV[4]; me,sk,_=turned(nm,h_,pt,seed=9); S.add(me,sk,(-.24 if D.tall else -.70,0,-.34)); nm,h_,pt=KV[1]; me,sk,_=turned(nm,h_,pt,seed=6); S.add(me,sk,(.25 if D.tall else .72,0,-.30)); L=p.end-p.t0+1.2; S.path=Trip(Eye((-.30,.40,1.50),(0,.185,0),36,0,1.52,.010),(p.t0-.2,L,Eye((.12,.30,1.28),(0,.18,0),36,0,1.28,.010),dict(ease=GO))); return S
@pic('growth, to learn, to raise a child, patience, a small beginning, a plan that bears fruit','a small tree with golden leaves grows out of a painted pot, on its word it is full',least=2.8,group='geed',snd=lambda S,p,e,F:S('foley-paper-slide',e.get('word',p.t0+1.8)-.5,db=-12.),word=('koboc',18))
def geed(D,p):
    begin(D,tall=(1.06,(0,-.05,0),(0,-.065,0)),wide=(1.,(0,-.03,0),(0,-.04,0))); S=room(D); t1=max(p.t0+1.4,p.T('word',.6)); g=lambda t:bez(.30,.05,.35,1.)(clamp((t-p.t0-.2)/(t1-p.t0+.5))); me,sk,_=turned('dheri',.20,p_bowl,q=26.,n=110,m=100,seed=8); S.add(me,sk); S.add(lathe([(1e-4,.172),(.105,.172)],40),Skin('#3A2418',rough=.95)); r=R_(6); st=Skin('#5E7A3C',rough=.5,coat=.3); gd=Skin('#F2B94A',rough=.28,metal=.75,emit=.10,two=True); gr=paint('#6E9A48',.3,.5,two=True)
    tr=np.array([[0,.17,0],[.012,.26,.006],[-.010,.36,.0],[.008,.46,-.004],[0,.56,0]]); q=smooth3(tr,60); br=[]
    for i in range(11): u=.28+.66*i/10; a=i*2.399; b=q[int(u*59)]; l=.155*(1.15-.75*u)+.02; d=np.array([math.cos(a),.62,math.sin(a)*.85]); br.append((u,np.array([b,b+d*l*.5+[0,.012,0],b+d*l])))
    tk=S.add(tube(q,.007,8),st); lf=ribbon3() if False else None
    bi=[S.add(tube(smooth3(b,14),.0032,6),st,shadow=False) for _,b in br]; m0=puff(xform(leaf(100,40),1,1,-50,0),.00060,.022); lv=[]
    for j,(u,b) in enumerate(br):
        for k in range(4): e=b[2]*(1-k*.20)+b[0]*(k*.20)+r.randn(3)*.010; lv.append((u+.10+.05*k,S.add(m0,gd if (j+k)%3 else gr,shadow=(k%2==0)),e,(r.rand()*50-60,math.degrees(math.atan2(b[2][0],b[2][2]))-90+60*(r.rand()-.5),r.rand()*70-35)))
    def tick(t):
        k=g(t); n=max(2,int(k*59)); tk.mesh=tube(q[:n+1],np.linspace(.0085,.0035,n+1)*min(1.,.4+k),8)
        for (u,b),i in zip(br,bi): z=clamp((k-u)/.22); i.on=z>.03; i.on and setattr(i,'mesh',tube(smooth3(b,14)*1.*z+b[0]*(1-z),.0032*z+.0004,6))
    S.ticks.append(tick); tick(p.t0)
    for u,i,e,ro in lv: i.move=lambda t,u=u,e=e,ro=ro:(lambda z:None if z<=.02 else (tuple(e+[0,.003*math.sin(t*1.3+e[0]*40),0]),(ro[0],ro[1],ro[2]+4*math.sin(t*1.1+e[2]*30)),z))(B(clamp((g(t)-u)/.16)))
    w=p.o['word']; w and sign(S,w,(0,0,.27) if D.tall else (.40,0,.14),fitw(w,.080,.33),.080,t1+.1,rot=0 if D.tall else -14); spotlit(S,0,p.t0+.3,y=.62,k=.9,r=1.); L=p.end-p.t0+1.2; S.path=Trip(Eye((-.34,.42,1.42),(0,.26,0),36,0,1.45,.010),(p.t0-.2,L,Eye((.14,.40,1.32),(0,.315,0),36,0,1.33,.010),dict(ease=GO))); return S
@pic('time, waiting, it passes, days and years, patience, do not waste it','an hourglass of glass and gold with golden sand between two vessels; a tile says how long',least=2.6,group='tiro',snd=lambda S,p,e,F:S('sand-fall',p.t0+.5,db=-7.,cut=max(1.2,min(3.,p.end-p.t0-.8))),number=('',10),word=('waqti',18))
def wakhti(D,p):
    begin(D,tall=(1.05,(0,-.045,0),(0,-.06,0))); S=room(D); L=p.end-p.t0+1.2; t1=p.T('word',.45); Shourglass(S,(0,0,0),12.,.52,run=lambda t:clamp((t-p.t0+.4)/(L+1.2)),sand='#F2C15A',skin=GOLDS()); [S.add(*turned(*KV[k],seed=5+k)[:2],(x,0,z)) for k,x,z in (((3,-.24,.10),(1,.25,-.20)) if D.tall else ((1,-.46,-.08),(4,.48,-.10),(3,-.30,.20)))]; a,b=p.o['number'],p.o['word']; a and sign(S,a,(.03,0,.30) if D.tall else (.34,0,.24),fitw(a,.115,.33),.115,t1-.1,rot=0 if D.tall else -12); b and sign(S,b,(.03,0,.44 if a else .30) if D.tall else ((.34,0,.37) if a else (.34,0,.24)),fitw(b,.065,.33),.065,t1+.15,rot=0 if D.tall else -12); l=S.lamp((0,.26,.22),'#FFC46A',.8,.7); S.path=Trip(Eye((-.36,.44,1.46),(0,.22,0),36,0,1.5,.010),(p.t0-.2,L,Eye((.14,.34,1.24),(0,.225,0),36,0,1.24,.010),dict(ease=GO))); return S
@pic('two ways, two people, two answers: what breaks you and what holds you, before and after, wrong and right','two jars side by side: one dull with pieces missing, one whole with golden veins; the light goes from one to the other',least=3.0,group='kala',snd=(('good','shimmer-short-soft',.0,-10.),),bad=('quus',14),good=('dulqaad',14))
def kala(D,p):
    begin(D,tall=(1.,(0,0,0),(0,0,0))); t0,t1=p.t0+.4,max(p.t0+1.5,p.T('good',.58)); S=room(D); dx=.134 if D.tall else .36; sc=.70 if D.tall else 1.; V=hero(3,26); lost={int(i) for i in np.argsort([-(V.mid[i][2]*1.2+V.mid[i][0]*.3-abs(V.mid[i][1]-.26)*.9) if V.mesh[i] is not None else 9 for i in range(V.n)])[:4]}; fl=[(.10,.0,.17,(80,20,10)),(-.02,.0,.20,(95,60,0)),(.16,.0,.10,(70,120,20)),(-.14,.0,.15,(88,200,0))]; dl=V.skin.but(); dl.k['co']=.1; dl.k['ro']=.6; dl.col=dl.col*.62
    def pose(i,t):
        if i in lost: a=fl[sorted(lost).index(i)]; return np.c_[rotv(np.radians(np.array(a[3],float))),[a[0],.012,a[2]]]
        q=np.c_[np.eye(3),V.mid[i]+(V.mid[i]*[1,0,1])*.022]; return q
    V.put(S,pose=pose,base=lambda t:place_((-dx,0,-.02),(0,14,0),sc)); [setattr(i,'skin',dl) for i in V.items if i is not None]; V2=hero(5,24); V2.put(S,base=lambda t:place_((dx,0,-.02),(0,46+8*P(t,t1,2.,GO),0),sc)); sg=GOLDS(); V2.seams(S,sg,.0028); glow_on(S,sg,lambda t:1.1*P(t,t1-.1,.9,GO)); lantern(S,V2,lambda t:.22*P(t,t1-.1,.9,GO)); l=S.lamp((dx-.05,.40,.36),'#FFE3B8',1.2,.75); l['dim']=lambda t:.18+.82*P(t,t1-.1,.8,GO); m=S.lamp((-dx-.05,.40,.36),'#CFDCFF',.8,.75); m['dim']=lambda t:1-.62*P(t,t1-.1,.8,GO)
    for x,s_,t,c in ((-dx,p.o['bad'],t0,WINE),(dx,p.o['good'],t1,COB)): s_ and sign(S,s_,(x,0,.27),min(fitw(s_,.068,.44),.205 if D.tall else .5),.068,t,ink=c)
    L=p.end-p.t0+1.2; S.path=Trip(Eye((-.30,.42,1.72),(-.03,.19,0),36 if D.tall else 32,0,1.75,.010),(p.t0-.2,L,Eye((.16,.34,1.44),(.03 if not D.tall else .0,.165,0),36 if D.tall else 32,0,1.45,.010),dict(ease=GO))); return S
@pic('step by step, a way up, to reach something, levels, one after another','painted porcelain steps rise on the table; a small figure goes up one step on each word',least=3.2,group='jaranjar',snd=(('steps','cup-touch',.05,-6.),),steps=(['bilow','joogtee','guul'],(12,2,4)),who=('wiil',7))
def jaranjar(D,p):
    begin(D); V=p.o['steps']; n=len(V); T=p.Ts('steps',.12,.72); S=room(D); w,d,h=(.190,.24,.105) if D.tall else (.33,.27,.095); x0=-(n-1)/2*w
    def edge(cv,W_,H_,t): cv.drawRect(skia.Rect.MakeWH(W_,H_),fill(WHITE)); cv.drawRect(skia.Rect.MakeXYWH(0,.35,W_,.45),fill(COB)); cv.drawRect(skia.Rect.MakeXYWH(0,H_-.9,W_,.55),fill(COB)); cv.drawRect(skia.Rect.MakeXYWH(0,1.0,W_,.16),fill(GOLD)); z=fit(t,MAR,4.4,W_-2.2,.03); cv.drawPath(tpath(t,MAR,z,W_/2,6.2+z*.0,'c',.03),fill(COB)); y=8.3; m=int(W_/1.7); [(cv.save(),cv.translate((i+.5)*W_/m,y),cv.drawPath(poly([(0,-.62),(.50,0),(0,.62),(-.50,0)],True),fill(WINE)),cv.drawPath(poly([(0,-.28),(.22,0),(0,.28),(-.22,0)],True),fill(WHITE)),cv.restore()) for i in range(m) if H_>10]
    for i,(s_,t) in enumerate(zip(V,T)):
        hh=h*(i+1); x=x0+i*w; m=Nest(S,move=lambda q,x=x,t=t,hh=hh,i=i:((x,-hh*1.02*(1-P(q,t-.75,.9,EASY)) if i else 0.,-.02),(0,0,0),1.)); m.put(box(w-.006,hh,d,.004),paint('#F6F1EA',.16,.95)); im=np.ascontiguousarray(printed((w-.010)*100,hh*100-.4,lambda cv,s_=s_,hh=hh:edge(cv,(w-.010)*100,hh*100-.4,s_),24.)[...,:3]); m.put(card(w-.010,hh-.004),Skin(img=im,rough=.15,coat=1.),(0,hh/2,d/2+.0006),shadow=False); m.put(box(w-.002,.0035,d+.004,.001),GOLDS(),(0,hh-.0035,0)); l=S.lamp((x-.03,hh+.32,.30),'#FFE9CC',.45,.6); l['dim']=lambda q,t=t:.12+.88*P(q,t-.1,.6,GO)
    k=p.o['who'] if p.o['who'] in WHO9 else 'wiil'; HT=dict(aabbo=.25,hooyo=.235,wiil=.18,gabadh=.175); f=figure(S,(0,0,0),k,HT[k])
    def mv(t):
        x,y=x0-.02-w*(.75 if D.tall else .95),0.
        for i in range(n): q=P(t,T[i]-.12,.62,bez(.4,0,.4,1.)); x1,y1=x0+i*w,h*(i+1); x,y=mix(x,x1,q),mix(y,y1,clamp(q*1.35) if q<1 else 1.)+.050*math.sin(math.pi*q)
        return (x,y,.03),(0,40-30*P(t,T[-1]+.2,.8,GO),0),1.
    f.move=mv; c=h*n*.5+.09; L=p.end-p.t0+1.2; dd=max((h*n+.36)/2/.325,(n+(.30 if D.tall else 1.))*w/2/(.325*W/H)); S.path=Trip(Eye((-.40,c+.24,dd*1.14),(-.03,c-.02,0),36,0,dd*1.14,.009),(p.t0-.2,L,Eye((.16,c+.16,dd),(-.02,c,0),36,0,dd,.009),dict(ease=GO))); return S
@pic('a secret, the answer, a gift, something precious inside, a surprise, what matters most','a small chest of cobalt and gold opens on the word, light comes out, a word rises from it',least=2.6,group='ilays',snd=(('word','shimmer-short-soft',-.35,-5.),('word','shimmer-short-soft',.1,-10.)),word=('sirta',14))
def sanduuq(D,p):
    begin(D); S=room(D); t1=max(p.t0+.9,p.T('word',.45)); o=lambda t:P(t,t1-.45,1.05,EASY); Schest(S,(0,0,0),-14.,.40,open=o,skin=paint(COB,.16,.95),band=GOLDS(),inside='#FFD27A',k=3.4); i=S.lamp((0,.24,.02),'#FFC46A',2.2,.8); i['dim']=o; b=S.spot((0,.18,0),(0,1.2,0),34,'#FFD28A',2.0,.9,.05,1.5,beam=.45,shadow=False); b['dim']=o; r=R_(4); a=r.rand(60,4); S.dust(lambda t:None if o(t)<.05 else np.c_[(a[:,0]-.5)*.34*(1+(t-t1)*.10*a[:,1]),.20+((a[:,1]+(t-t1)*.10*(.5+a[:,3]))%1.)*.55,(a[:,2]-.5)*.22,o(t)*(.3+.7*a[:,3])],'#FFD88A',.0026,1.7)
    wd=p.o['word'].upper(); k=1/70.; W_=(tw(wd,SANS,100.)+4.*(len(wd)-1))*k; h=min(.115,(.44 if D.tall else .72)/W_); g=Sword(S,wd,(0,0,0),h,SANS,h*.20,paint(WHITE,.14,1.),'still',track=.04); gs=GOLDS(); [setattr(q,'skin',gs) for q in g.L if not q.skin.cut]; n=Nest(S,move=lambda t:((0,mix(.10,.47,P(t,t1,1.0,EASY))+.006*math.sin(t*1.5),mix(0,.05,P(t,t1,1.0,EASY))),(0,0,0),max(.02,P(t,t1,.9,EASY))) if t>t1 else None); ride(g,n,(0,0,0)); [S.add(*turned(*KV[k_],seed=5+k_)[:2],(x,0,z)) for k_,x,z in (((0,-.27,.12),(5,.27,-.12)) if D.tall else ((1,-.56,-.10),(4,.58,-.10),(0,.40,.18)))]; L=p.end-p.t0+1.2; S.path=Trip(Eye((-.34,.52,1.52),(0,.20,0),36,0,1.55,.010),(p.t0-.2,L,Eye((.14,.42,1.34),(0,.30,0),36,0,1.36,.010),dict(ease=GO))); return S
# ================================================================ he is in the picture
@pic('the speaker says something himself: who he is, what he went through, a question to those who watch','he goes on speaking in a painted plate with a golden rim that stands on the table between vessels; a tile with his name or the subject',him=True,least=2.4,group='isaga',snd=(('name','cup-touch',.0,-7.),),name=('',24))
def isaga(D,p):
    begin(D); S=room(D,seed=5); R=.275 if D.tall else .30; his_plate(S,(0 if D.tall else -.12,.006,-.02),R,R*.74,tilt=-5.); [S.add(*turned(*KV[k],seed=5+k)[:2],(x,0,z)) for k,x,z in (((3,-.26,.24),(5,.28,.20),(1,.30,-.34),(4,-.31,-.36)) if D.tall else ((2,-.72,-.10),(4,.52,-.12),(0,.34,.16),(3,-.50,.20)))]; nm=p.o['name']; nm and sign(S,nm,(0 if D.tall else -.12,0,.30),fitw(nm,.080,.38 if D.tall else .50),.080,p.T('name',.3)); S.lamp((-.05,.62,.55),'#FFF1E0',.35,.9); L=p.end-p.t0+1.2; c=.255 if D.tall else .24; S.path=Trip(Eye((-.30,.42,1.78),(0,c,0),36,0,1.8,.009),(p.t0-.2,L,Eye((.12,.33,1.52),(0,c,0),36,0,1.52,.009),dict(ease=GO))); return S
@pic('call to action: follow, share, write to us, think about it','he speaks in the plate; tiles with golden rims stand up before him on their words',him=True,least=2.6,group='isaga',snd=(('lines','cup-touch',.0,-4.),),lines=(['RAAC','LA WADAAG'],(16,1,3)))
def raac(D,p):
    begin(D); S=room(D,seed=6); V=p.o['lines']; T=p.Ts('lines',.25,.8); R=.235 if D.tall else .29; x=0. if D.tall else -.42; bh=.028+.112*len(V); his_plate(S,(x,bh if D.tall else .006,-.10),R,R*.74,tilt=-4.,stand=not D.tall)
    x2,y2=(0.,0.) if D.tall else (.42,.05); S.add(box(.50,bh+y2,.22,.006),paint(COB,.16,.95),(x2,0,-.10)); S.add(box(.51,.006,.23,.002),GOLDS(),(x2,bh+y2-.004,-.10))
    if not D.tall: S.add(*turned(*KV[3],seed=8)[:2],(x2,bh+y2,-.12))
    if D.tall: stand_(Nest(S,(0,bh+.006,-.10)),R/.165)
    for i,(q,t) in enumerate(zip(V,T)): h=.094; w=.46; at=(x2,y2+.012+.112*(len(V)-1-i),.018); sign(S,q.upper(),at,w,h,t,lean=-1.)
    S.lamp((-.05,.62,.55),'#FFF1E0',.35,.9); [S.add(*turned(*KV[k],seed=5+k)[:2],(x_,0,z)) for k,x_,z in (((1,-.33,-.30),(4,.33,-.32)) if D.tall else ((2,-1.02,-.16),(4,.92,-.24)))]; L=p.end-p.t0+1.2; c=(bh+2*R)/2+(.01 if len(V)<3 else -.075) if D.tall else .22; S.path=Trip(Eye((-.24,.52,1.86),(0,c,0),36,0,1.9,.009),(p.t0-.2,L,Eye((.10,.44,1.66),(0,c,0),36,0,1.66,.009),dict(ease=GO))); return S
def test(F,L):
    for p in L:
        if p.n=='noloshaada':
            for x in p.o['things']:
                if x not in WAX: raise Bad('picture %d (noloshaada): things = '%(p.i+1)+', '.join(WAX))
        if p.n=='qoys' and any(x not in WHO9 for x in p.o['who']): raise Bad('picture %d (qoys): who = '%(p.i+1)+', '.join(WHO9))
SK.more='"who" (qoys, jaranjar): aabbo, hooyo, wiil, gabadh. "way" (qoys): isu = they come together, kala = they go apart. "things" (noloshaada): guri, lacag, adduun, cilmi. "family" (ilays): haa or maya. jab = only broken, dahab = only joined again, dheri = both in one picture.'
