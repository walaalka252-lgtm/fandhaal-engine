"""People for a World: small sculptures without features in the face. Who they are is seen in what they wear, their hair and their skin.
THE RULE: in a story people look like their origin and their time (Europeans European, Arabs Arab, Somalis Somali, a Japanese man Japanese). When it is not a story
(product, advertisement, motivation, advice) people look Somali and women are covered. Nobody real is drawn as a portrait; no prophet, no companion, nobody praying.
Sfolk(S,'dame',at=(x,y,z),rot=degrees,h=1.68) -> Nest (.move=f(t), .put(...) for more). rot 0: looks at us, 180: we see the back, 90: looks to the right."""
from .kit import *
LIGHT='#EFC8AC'; TAN='#D9A77E'; ASIA='#E6BC94'; BROWN='#7C4C30'; DARK='#5A3620'
# kind: body (coat, dress, robe, shirt, jilbab, thobe), a colour, b second colour, legs, skin, hair, hat, size
WHO=dict(
  # Europe and America, about 1912
  dame=dict(body='dress',a='#6A2A34',b='#E9DCC6',skin=LIGHT,hair='#8A5A32',hat='wide',hc='#3A1C22',band='#D9B48A',flower='#E7D9C6'),
  dame2=dict(body='dress',a='#2F4A5A',b='#DDE3E0',skin=LIGHT,hair='#C89A55',hat='wide',hc='#E8DCC4',band='#2F4A5A',flower='#C46A5A'),
  dame3=dict(body='dress',a='#4E5B3A',b='#EADFC8',skin=LIGHT,hair='#5A3420',hat='plume',hc='#2E3524',band='#C9A46A',flower='#F2E8D6'),
  miss=dict(body='dress',a='#A98A63',b='#F1E6D4',skin=LIGHT,hair='#B5652F',hat='small',hc='#7A5A3A',band='#F1E6D4',flower=None),
  gent=dict(body='coat',a='#23262E',b='#EDE6DA',legs='#1A1C22',skin=LIGHT,hair='#6A4526',hat='bowler',hc='#17181D',lip='#6A4526'),
  gent2=dict(body='coat',a='#4A3A2C',b='#EDE6DA',legs='#2A221C',skin=LIGHT,hair='#A8A29A',hat='top',hc='#121318',lip='#A8A29A'),
  worker=dict(body='jacket',a='#5A4A3A',b='#B9A48A',legs='#33302C',skin=LIGHT,hair='#8A5A32',hat='cap',hc='#4A4238'),
  boy=dict(body='jacket',a='#2F3E58',b='#EDE6DA',legs='#2F3E58',skin=LIGHT,hair='#C89A55',hat='cap',hc='#3A4660',size=.70,shorts=True),
  girl=dict(body='short',a='#C9B08A',b='#F4ECDD',legs='#EFE6D8',skin=LIGHT,hair='#D0A45C',hat='straw',hc='#E3C994',band='#8A2F3A',size=.66,braids=True),
  sailor=dict(body='jacket',a='#16203A',b='#16203A',legs='#16203A',skin=LIGHT,hair='#6A4526',hat='navy',hc='#0F1730'),
  officer=dict(body='coat',a='#10182C',b='#EDE6DA',legs='#10182C',skin=LIGHT,hair='#6A4526',hat='officer',hc='#F1EDE4',band='#10182C',gold=True),
  hosono=dict(body='coat',a='#2A2D36',b='#F1EBDF',legs='#1B1D24',skin=ASIA,hair='#0E0D10',hat='bowler',hc='#14151A',lip='#0E0D10'),
  # Somalia
  nin=dict(body='shirt',a='#E9E2D2',b='#E9E2D2',legs='#3A3F4A',skin=BROWN,hair='#15110F',hat=None),
  nin_macawis=dict(body='shirt',a='#EFE8D8',b='#EFE8D8',skin=BROWN,hair='#15110F',hat='koofi',hc='#F2EBDD',wrap=('#7A3B2E','#D9A24A','#2F4A44')),
  oday=dict(body='shirt',a='#F2ECDF',b='#F2ECDF',skin=DARK,hair='#E8E4DC',hat='koofi',hc='#C9A46A',beard='#EDE8DE',wrap=('#2F4A5A','#C9B48A','#5A2F34'),shawl='#E9DEC8',stick=True),
  gabadh=dict(body='jilbab',a='#3A5F58',b='#2A4742',skin=BROWN),
  hooyo=dict(body='jilbab',a='#7A3340',b='#5A2530',skin=DARK),
  gabadh2=dict(body='jilbab',a='#1A1A22',b='#C39A6E',skin=BROWN),
  gabadh_yar=dict(body='jilbab',a='#C98A4E',b='#8A5A34',skin=BROWN,size=.66),
  wiil=dict(body='shirt',a='#D9763E',b='#D9763E',legs='#3A4660',skin=BROWN,hair='#15110F',hat=None,size=.68),
  # Arabs
  thobe=dict(body='thobe',a='#F3EFE6',b='#F3EFE6',skin=TAN,hair='#17120F',hat='ghutra',hc='#F6F2EA',beard='#17120F'),
  abaya=dict(body='jilbab',a='#15151B',b='#15151B',skin=TAN),
)
def _el(r,h,d,at,n=26): return ballm(1.,n).moved(at,(0,0,0),(r,h,d))
def _limb(p,r): return tube(np.asarray(p,float),r,12)
def Sfolk(S,kind='nin',at=(0,0,0),rot=0.,h=None,move=None,sit=False,walk=None,bag=None,belt=None,arm=None,sc=1.,**over):
    """sit: only the upper body (somebody in a boat, behind a table); walk=f(t) steps (1 = one step), bag = colour of a suitcase in the right hand, belt = colour of a life jacket, arm='up' waves / 'hold' both hands in front"""
    q=dict(WHO[kind],**over); H_=(h or (1.62 if q['body'] in('dress','jilbab') else 1.74)*q.get('size',1.)); n=Nest(S,at,rot,H_*sc,move); kid=q.get('size',1.)<.8; cl=lambda c,g=.0:Skin(c,rough=.86,sheen=.25,coat=g); a,b,sk=cl(q['a']),cl(q['b']),Skin(q['skin'],rough=.52,coat=.10); bd=q['body']; z=.70; hy=.925 if not kid else .905; hr=1. if not kid else 1.26      # a child: a larger head
    el=lambda pr,m=40:lathe(pr,m).moved(sc=(1,1,z)); st=walk or (lambda t:0.); sw=lambda t,s:20*math.sin(math.pi*st(t))*s if walk else 0.
    # below
    if not sit:
        if bd in('coat','jacket','shirt') and 'wrap' not in q or bd=='short':
            lg=cl(q['legs']); sh=paint('#17120F',.35,.4); kn=.30 if q.get('shorts') or bd=='short' else 0.
            for s_ in (-1,1):
                L_=n.nest(move=lambda t,s_=s_:((s_*.045,.50,0),(-sw(t,s_),0,0),1.)); L_.put(_limb([(0,0,0),(.004*s_,-.24,.006),(.004*s_,-.475,0)],[.050,.040,.032]),lg if not q.get('shorts') else Skin(q['skin'],rough=.5)); L_.put(_el(.030,.022,.060,(.004*s_,-.480,.022),18),sh)
                if q.get('shorts'): L_.put(_limb([(0,0,0),(.003*s_,-.22,.004)],[.054,.050]),lg); L_.put(_limb([(.004*s_,-.36,.003),(.004*s_,-.475,0)],[.036,.033]),cl('#EDE6DA'))
        elif 'wrap' in q:
            c=q['wrap']; im=np.zeros((64,96,3),np.uint8); im[:]=bgr8(c[0]); [im.__setitem__((slice(None),slice(i*24,i*24+5)),bgr8(c[1])) for i in range(4)]; [im.__setitem__((slice(j*21+6,j*21+10),slice(None)),bgr8(c[2])) for j in range(3)]; n.put(el([(1e-4,.045),(.098,.045),(.102,.06),(.098,.30),(.092,.50),(1e-4,.51)]),Skin(img=np.ascontiguousarray(im),size=.30/1.,rough=.9)); [n.put(_el(.028,.016,.062,(s_*.050,.018,.030),16),Skin(q['skin'],rough=.55)) for s_ in (-1,1)]
    # the body
    if bd=='dress':
        lo=.40 if sit else 0.; pr=[(.158,.0),(.162,.012),(.140,.12),(.120,.28),(.103,.44),(.088,.555),(.080,.60)]; pr=[p for p in pr if p[1]>=lo]; n.put(el([(1e-4,pr[0][1])]+pr+[(1e-4,.605)],56),a); n.put(el([(.082,.585),(.090,.60),(.090,.625),(.082,.635)]),cl(cmix(q['a'],'#000000',.45))); n.put(el([(1e-4,.60),(.081,.605),(.094,.67),(.103,.735),(.098,.785),(.070,.822),(.036,.845),(1e-4,.846)]),a); n.put(el([(.040,.812),(.050,.822),(.040,.868),(.030,.872)]),b); n.put(_limb([(-.030,.835,.045),(-.020,.76,.074),(0,.69,.076),(.020,.76,.074),(.030,.835,.045)],.011),b); [n.put(_el(.0065,.0065,.0065,(0,y,.075),10),gold('#D9B25A')) for y in (.665,.645)]
        if not sit: n.put(el([(.165,.006),(.168,.016),(.162,.034),(.158,.034)]),cl(cmix(q['a'],'#000000',.35)))
    elif bd=='coat':
        lo=.40 if sit else .26; n.put(el([(1e-4,lo),(.120,lo),(.122,lo+.015),(.110,.44),(.100,.56),(.108,.66),(.122,.745),(.116,.792),(.080,.826),(.036,.846),(1e-4,.846)],48),a); n.put(_limb([(-.026,.838,.050),(-.018,.77,.080),(0,.68,.083),(.018,.77,.080),(.026,.838,.050)],.010),cl(cmix(q['a'],'#000000',.35))); n.put(el([(.036,.826),(.041,.836),(.038,.872),(.030,.874)]),b); n.put(box(.026,.05,.012,.004).moved((0,.775,.074)),b); n.put(box(.012,.045,.010,.003).moved((0,.790,.082)),cl('#1A1418'))
        for y in (.62,.56,.50): n.put(_el(.008,.008,.006,(.014,y,.075 if y>.5 else .078),10),gold('#C9A048') if q.get('gold') else paint('#17120F',.3,.4))
    elif bd in('jacket','shirt'):
        lo=.46; n.put(el([(1e-4,lo),(.100,lo),(.102,lo+.01),(.100,.56),(.108,.66),(.120,.745),(.114,.792),(.078,.826),(.036,.846),(1e-4,.846)],48),a); n.put(el([(.036,.826),(.040,.836),(.036,.866),(.030,.868)]),b)
    elif bd=='short':
        n.put(el([(1e-4,.34 if not sit else .42),(.135,.34 if not sit else .42),(.138,.36 if not sit else .43),(.110,.52),(.098,.62),(.108,.72),(.104,.775),(.070,.815),(.036,.838),(1e-4,.838)],48),a); n.put(el([(.045,.79),(.088,.792),(.092,.80),(.040,.842)]),b)
    elif bd=='thobe': n.put(el([(1e-4,.02),(.118,.02),(.120,.03),(.106,.30),(.100,.56),(.112,.70),(.118,.765),(.108,.800),(.074,.830),(.036,.848),(1e-4,.848)],52),a)
    elif bd=='jilbab': lo=.40 if sit else 0.; n.put(el([(1e-4,lo),(.150,lo),(.154,lo+.012),(.140,.22) if lo<.2 else (.128,.45),(.122,.50),(1e-4,.55)],52),b)
    # arms
    if bd!='jilbab':
        w_=.100 if bd in('dress','short') else .116; r0=.034 if bd!='coat' else .038; y0=.775; ends=dict(hold=[(.150,.63,.03),(.050,.600,.105)],up=[(.175,.86,.03),(.150,1.03,.05)]).get(arm)
        for s_ in (-1,1):
            e=ends if ends and (arm!='up' or s_>0) else [(.146 if bd!='dress' else .130,.635,-.004),(.140 if bd!='dress' else .135,.500,.030)]; A_=n.nest(move=lambda t,s_=s_:((0,y0,0),(sw(t,s_)*.7,0,0),1.)); pts=[(s_*w_*.82,.008,0),(s_*w_*1.06,-.03,0)]+[(s_*x,y-y0,v) for x,y,v in e]; A_.put(tube(smooth3(pts,18),np.interp(np.linspace(0,1,18),[0,.15,.5,1.],[r0*.8,r0*1.05,r0*.92,r0*.72]),12),a); x,y,v=pts[-1]; A_.put(_el(.022,.026,.020,(x,y-.018 if arm!='up' or s_<0 else y+.020,v+.002),16),sk if bd!='dress' else cl(q['b']))
            if s_>0 and bag: A_.put(merge((box(.26,.180,.075,.012),(x+.012,y-.245,v)),(tube([(x-.028,y-.066,v),(x-.024,y-.042,v),(x+.050,y-.042,v),(x+.054,y-.066,v)],.007,8),(0,0,0))),paint(bag,.42,.25)); A_.put(merge(*[(box(.020,.184,.079,.004),(x+.012+u,y-.247,v)) for u in (-.085,.085)]),paint(cmix(bag,'#000000',.55),.4,.3))
    if belt:
        bl_=cl(belt)
        for s_ in (-1,1):
            for zz in (1,-1): n.put(merge(*[(box(.062,.072,.040,.010),(s_*.040,.620+j*.078,zz*.078)) for j in range(2)]),bl_)
        n.put(merge(_limb([(-.055,.76,.082),(-.070,.822,.0),(-.055,.76,-.082)],.010),_limb([(.055,.76,.082),(.070,.822,.0),(.055,.76,-.082)],.010)),bl_)
    # head, hair, hat
    n.put(_limb([(0,.82,0),(0,.885,.004)],.030),sk); K=n.nest((0,hy,.006),0.,hr)
    if bd=='jilbab':
        n.put(el([(.128,.40),(.134,.415),(.130,.52),(.124,.62),(.120,.72),(.104,.790),(.074,.838),(.058,.868),(1e-4,.90)],52),a); K.put(_el(.060,.080,.068,(0,.004,-.010),30),a); K.put(_el(.042,.053,.050,(0,-.004,.0235),26),sk); K.put(_limb([(-.044,.030,.030),(-.030,.052,.044),(0,.060,.050),(.030,.052,.044),(.044,.030,.030)],.0075),a); return n
    K.put(_el(.047,.064,.056,(0,0,0),30),sk); K.put(_el(.0075,.013,.012,(0,-.004,.056),12),sk);
    ha=Skin(q['hair'],rough=.62,sheen=.35) if q.get('hair') else None; fem=bd in('dress','short')
    if ha and fem and not q.get('braids'): K.put(_el(.060,.056,.064,(0,.018,-.014),28),ha); K.put(_el(.030,.028,.026,(0,-.018,-.070),18),ha); [K.put(_el(.018,.030,.026,(s_*.045,-.002,.002),14),ha) for s_ in (-1,1)]
    elif ha and fem: K.put(_el(.054,.060,.062,(0,.010,-.012),28),ha); [K.put(_limb([(s_*.046,-.010,-.010),(s_*.060,-.060,.004),(s_*.058,-.115,.018)],[.018,.016,.010]),ha) for s_ in (-1,1)]
    elif ha: K.put(_el(.0505,.052,.058,(0,.018,-.008),28),ha); K.put(_el(.046,.040,.034,(0,-.014,-.030),20),ha)
    if q.get('lip'): K.put(_el(.020,.0060,.010,(0,-.024,.0525),14),Skin(q['lip'],rough=.7))
    if q.get('beard'): K.put(_el(.038,.034,.040,(0,-.046,.022),20),Skin(q['beard'],rough=.8))
    if not kid or True: [K.put(_el(.007,.014,.010,(s_*.047,-.004,.000),10),sk) for s_ in (-1,1)] if not fem else None
    ht=q.get('hat'); hc=cl(q['hc'],.05) if ht else None; bn=cl(q.get('band') or cmix(q.get('hc','#000000'),'#000000',.4)) if ht else None
    if ht in('wide','plume','small','straw'):
        R=dict(wide=.150,plume=.120,small=.092,straw=.108)[ht]; u=np.linspace(0,2*np.pi,73); rr_=np.array([0.,.34,.40,.70,.94,1.]); up_=np.array([.0,.0,.004,.006,.016,.012]) if ht!='small' else np.array([0,0,-.004,-.014,-.022,-.026]); P_=np.stack([np.stack([R*r_*np.sin(u),y_+ (.012*np.cos(2*u+.6)*r_**2 if ht!='straw' else 0*u),R*r_*np.cos(u)*.96],-1) for r_,y_ in zip(rr_,up_)]); br=grid(P_); Q_=n.nest; T=K.nest((0,.048,-.004),(-7 if ht!='small' else 4,0,-6 if ht in('wide','plume') else 0)); T.put(br,hc.but(two=True)); T.put(br.moved((0,-.004,0)),hc.but(two=True)); cr=.058 if ht!='small' else .056; ch=dict(wide=.046,plume=.056,small=.050,straw=.036)[ht]; T.put(lathe([(cr,.0),(cr*1.02,ch*.75),(cr*.86,ch),(1e-4,ch*1.04)],36),hc); T.put(lathe([(cr*1.03,.002),(cr*1.06,.004),(cr*1.06,.020),(cr*1.03,.022)],36),bn)
        if ht=='wide' and q.get('flower'): r=R_(3); fl=cl(q['flower']); [T.put(_el(.016,.013,.016,(cr*math.sin(v)*1.05,.022+.008*r.rand(),cr*math.cos(v)*1.05),12),fl if i%3 else bn) for i,v in enumerate(np.linspace(-.3,1.7,7))]
        if ht=='plume': pt=np.array([(.050,.02,.03),(.075,.075,.0),(.060,.115,-.045),(.010,.120,-.090),(-.040,.095,-.115)]); T.put(tube(smooth3(pt,22),np.interp(np.linspace(0,1,22),[0,.3,.8,1],[.006,.020,.017,.005]),10),cl(q['flower']))
    elif ht=='bowler': K.put(lathe([(.056,.046),(.094,.044),(.098,.050),(.093,.054),(.060,.052),(.060,.056),(.058,.082),(.046,.104),(.024,.114),(1e-4,.116)],40).moved(sc=(1,1,1.08)),hc); K.put(lathe([(.0605,.053),(.0622,.054),(.0615,.070),(.060,.071)],36).moved(sc=(1,1,1.08)),bn)
    elif ht=='top': K.put(lathe([(.056,.046),(.090,.046),(.094,.052),(.089,.055),(.058,.053),(.0565,.130),(.060,.158),(.056,.162),(1e-4,.162)],40).moved(sc=(1,1,1.08)),Skin(q['hc'],rough=.35,sheen=.5,coat=.2)); K.put(lathe([(.0585,.054),(.0600,.055),(.0595,.072),(.0580,.073)],36).moved(sc=(1,1,1.08)),bn)
    elif ht=='cap': K.put(_el(.070,.022,.074,(0,.054,.004),26),hc); K.put(_el(.048,.007,.034,(0,.040,.052),18),hc)
    elif ht=='navy': K.put(lathe([(.053,.036),(.055,.038),(.055,.060),(.072,.072),(.068,.080),(1e-4,.082)],36),hc)
    elif ht=='officer': K.put(lathe([(.054,.036),(.056,.038),(.056,.058),(.053,.059)],36),bn); K.put(lathe([(.055,.057),(.074,.072),(.070,.082),(1e-4,.084)],36),hc); K.put(_el(.046,.006,.030,(0,.036,.050),18),paint('#0B0D12',.2,.8)); K.put(_el(.010,.010,.006,(0,.050,.057),12),gold())
    elif ht=='koofi': K.put(lathe([(.053,.026),(.055,.028),(.052,.078),(.046,.084),(1e-4,.085)],36),hc)
    elif ht=='ghutra': K.put(_el(.062,.074,.070,(0,.010,-.008),28),hc); n.put(el([(.110,.70),(.116,.71),(.100,.79),(.070,.85),(.058,.89)],40),hc.but(two=True)); K.put(_el(.043,.055,.044,(0,-.006,.026),24),sk); [K.put(tube([(.061*math.sin(v),y,.066*math.cos(v)-.008) for v in np.linspace(0,2*np.pi,40)],.0055,8),cl('#101014')) for y in (.044,.054)]
    if q.get('shawl'): n.put(_limb([(-.10,.80,.03),(-.02,.76,.088),(.07,.66,.085),(.10,.56,.06)],[.022,.030,.030,.020]),cl(q['shawl']))
    if q.get('stick') and not sit: n.put(_limb([(-.175,0,.09),(-.170,.50,.08),(-.165,.56,.075)],.0075),wood('#6A4428'))
    n.head=K; return n
def smooth3(p,n):
    """n points on a soft curve through p"""
    from scipy.interpolate import CubicSpline; p=np.asarray(p,float); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; return CubicSpline(u/u[-1],p)(np.linspace(0,1,n))
