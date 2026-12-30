# Dan Cooper, 24 November 1971. One set for each place, seen from two or three sides, and single things from near
from kit import *
COOPER=dict(seed=3,av='bm5',hair='back',haircol='dark',hat='',dress=dict(top='twill:black',trousers='twill:black',shirt='plain:white',tie='plain:black'))   # the same man in every shot

def _cabin(s,people=((1,-1),(1,-3),(2,2),(2,-2),(3,1),(4,-1),(4,3),(3,-3)),evening=False):   # the inside of the jet: rust seats, wood, warm light
    s.air('room_day'); g=s.g; g.bev=.003; S=cabin(g,8,mat='tweed:rust,brown,orange',curtain_='plain:olive',win='evening' if evening else 'day',em=1.5 if not evening else 1.1)
    for z in (1.5,-1.7,-4.6): s.lamp((0,2.08,z),(0,.4,z-1.),2.8,(1.,.88,.70),40,80,r=.3,vol=.3,res=1024,bias=.01)
    s.softbox((-.3,1.95,2.7),(.3,1.,0),.9,.5,2.2,(1.,.92,.80))
    for k,(r,q) in enumerate(people): s.person('suit' if k%3 else 'modern','sit',S(r,q),0.,seed=20+k,ratio=.5)
    s.look='seventies'; return S

def cabin_note(s):   # he hands a small folded paper to the steward
    S=_cabin(s); e,p=hold(notes_hand(s.M,written('',300,380),.10),'R',tilt=(-.5,0)); H=s.person('suit','sit',S(0,1),.10,glasses='dark',edit=both(e,lambda q,i: (reach(q,'R',(-.36,1.0,.40)),look(q,-.42,-.10))),props=p,**COOPER); s.person('officer','stand',(.02,0,.72),1.75,hat='',seed=5,dress=dict(top='twill:navy',trousers='twill:navy'),edit=lambda q,i: nod(q,.28))
    s.cam((-.52,1.50,2.9),(.30,1.05,.2),(-.40,1.44,2.6),(.32,1.05,.2),fov=40,focus=H,lens=.010)

def words(s):   # the paper lies on the case on his knees
    S=_cabin(s,()); g=s.g; x,y,z=S(0,1); attache(g,x,z+.33,.565,0.); sheet(g,x+.01,z+.345,written(['Bam ayaan','sitaa'],620,400,size=86,seed=4,bold=2.0,col=(20,22,46)),.170,.666,.08,curl=.007); s.person('suit','sit',(x,y,z),0.,edit=lambda q,i: (reach(q,'R',(-.225,.715,.27)),reach(q,'L',(.225,.71,.27))),**COOPER)
    s.lamp((x-.35,1.75,z+1.0),(x,.66,z+.34),1.9,(1.,.88,.70),16,40,r=.10,vol=0,res=1024,bias=.004); s.cam((x-.12,1.34,z+.94),(x+.0,.69,z+.30),(x-.07,1.20,z+.80),(x+.0,.69,z+.32),fov=30,focus=.74,lens=.005)

def window_face(s):   # his face beside the window, the light of the evening
    S=_cabin(s,((1,3),(1,1)),True); H=s.person('suit','sit',S(0,3),-.18,glasses='dark',edit=lambda q,i: look(q,.42-.0025*i,-.02),**COOPER); x,y,z=S(0,3); s.cam((x-1.05,1.24,z+1.10),(x+.02,1.12,z-.03),(x-.92,1.22,z+1.00),(x+.03,1.12,z-.03),fov=32,focus=H,lens=.010); s.softbox((x+.30,1.30,z+.45),(x,1.15,z),.30,.42,5.,(.62,.78,1.)); s.lamp((x-1.2,1.7,z+1.3),(x,1.12,z),3.4,(1.,.80,.56),14,34,r=.25,vol=0,res=1024,bias=.005)

def ransom(s):   # money and four parachutes under one lamp
    s.air('room_night'); g=s.g; g.bev=.002; RM.room(g,5.,5.,2.9,'paint:104-116-110','tile_grey','tile_ceil',dado='paint:58-72-68',dado_h=1.2,skirt='plastic:black',cornice=None); g.box(2.3,.045,1.0,'walnut_gloss',0,.74,-.4,r=.006); [g.box(.05,.72,.05,'satin:70-74-74',a*1.08,.36,-.4+b*.43) for a in (-1,1) for b in (-1,1)]
    money(g,-.40,-.30,.7625,.10,4,3,7,1); money(g,.24,-.10,.7625,-.25,2,1,4,4); attache(g,.62,-.42,.7625,-.35,1.75); money(g,.60,-.42,.785,-.35,2,3,3,7,messy=0); [parapack(g,-.98+.62*k,-1.50,.62,.10*(-1)**k,strap='canvas:beige') for k in range(4)]; g.box(2.9,.05,.60,'pine',0,.595,-1.50,r=.006); [g.box(.05,.57,.05,'pine',a*1.35,.285,-1.50+b*.24) for a in (-1,1) for b in (-1,1)]
    b=pendant(g,0,-.4,2.9,1.05,.24,'gloss:44-60-56'); s.lamp(b,(0,.7,-.6),2.6,(1.,.84,.60),44,74,r=.10,vol=.9,res=1536,bias=.006); s.glow_(b,.35,(1.,.84,.6)); s.softbox((-2.,2.2,1.8),(0,.7,-1.),1.2,1.2,2.0,(.7,.85,1.)); s.lamp((1.9,2.5,.9),(0,.8,-1.5),13.,(.80,.90,1.),20,44,r=.3,vol=0,res=1024,bias=.008); s.cam((-.62,1.50,.98),(.0,.80,-.75),(-.36,1.43,.84),(.03,.80,-.75),fov=43,focus=1.55,lens=.007); s.look='teal'

def _field(s,rainy=True):   # the airfield at night, wet
    s.air('night',sun=(.4,.6,.5),volDen=.004); g=s.g; g.quad((-300,0,300),(300,0,300),(300,0,-300),(-300,0,-300),'asphalt_wet'); [CL.lamp(g,x,-40,(0,2.),8.5,0.) for x in (-30,-10,10,30)]; [s.lamp((x,8.2,-37.6),(x*.7,0,-16),150,(1.,.80,.55),inn=30,out=66,shadow=0) for x in (-30,-10,10,30)]; [g.lathe([[0,.06],[.05,.05],[.06,0]],'lampw',(x,0,-52),10) for x in np.arange(-60,70,6)]; s.look='bluenight'
    if rainy: s.rain((-9,9,-.1,8,-12,3.4),900,8.)

def runway(s):   # the money is brought to the waiting jet
    _field(s); s.thing(jet(s.M,'tri',40,lit=True,gear=True,stairs=1.),(6,4.32,-21),-2.2); s.thing(auto(s.M,'sedan70','gloss:30-34-40',lights=True),(-5.4,0,-8.6),.55); s.lamp((-4.7,.7,-6.4),(-1.8,0,2.),60,(1.,.90,.70),12,32,r=.05,vol=.8,res=512,bias=.02,shadow=0)
    s.lamp((-14,9,6),(0,1.5,-10),300,(.80,.90,1.),inn=16,out=38,vol=.25,res=2048,bias=.03); e,p=carry(suitcase(s.M,.50,.44,.30,'canvas:camel')); H=s.person('suit','walk',(-1.5,0,-3.2),2.35,seed=12,av='bm3',hat='homburg',edit=e,props=p,dress=dict(top='twill:beige',trousers='twill:charcoal')); s.person('police','stand',(-3.9,0,-6.2),.7,seed=15); s.person('police','stand',(-6.9,0,-7.2),1.0,seed=16); s.lamp((1.8,3.,.6),(-1.5,1.2,-3.2),30,(1.,.82,.60),16,36,r=.3,vol=0,res=1024,bias=.01)
    s.cam((-6.6,1.65,4.6),(.4,2.5,-8),(-5.5,1.55,3.9),(.8,2.5,-8),fov=42,focus=H,lens=.016)

def set_free(s):   # the travellers come down the stairs and walk away
    _field(s); s.thing(jet(s.M,'tri',40,lit=True,gear=True,stairs=1.),(0,4.32,-22.5),np.pi+.20); s.lamp((-.2,4.6,-8.2),(.0,.0,-3.),120,(1.,.78,.48),24,58,r=.2,vol=1.,res=1024,bias=.02); s.lamp((5,4.5,6),(0,1.2,-.6),190,(.74,.86,1.),16,40,r=.3,vol=0,res=1536,bias=.012); s.lamp((-5,3.,5.5),(0,1.2,-.6),90,(1.,.80,.56),16,40,r=.3,vol=0,res=1536,bias=.012)
    e,p=carry(suitcase(s.M,.46,.33,.16)); s.person('suit','walk',(.55,0,.6),.10,seed=31,av='bm2',hat='homburg',edit=e,props=p,dress=dict(top='herringbone:camel,brown',trousers='twill:brown')); s.person('modern','walk',(-.75,0,-.6),.05,seed=32,hair='wave',haircol='brown',dress=dict(top='tweed:olive,brown,camel',trousers='denim:blue')); s.person('suit','walk',(1.6,0,-1.8),-.05,seed=33,av='bm4',dress=dict(top='plaid:rust,brown,mustard',trousers='twill:beige')); s.person('hijab','walk',(-1.9,0,-2.4),.15,seed=34,av='fa6',dress=dict(top='plain:wine',scarf='plain:cream',skirt='plain:charcoal',trousers='plain:charcoal')); s.person('worker','walk',(.3,0,-3.6),0.,seed=35); s.crowd(7,(-2.5,2.8,-8.2,-4.6),(('suit',.6),('worker',.4)),(('walk',1.),),face=None,wild=.15)
    s.cam((-1.5,1.05,5.6),(.15,1.75,-6),(-1.1,1.05,5.1),(.2,1.75,-6),fov=40,focus=5.2,lens=.018)

def over_clouds(s):   # the jet rises over the clouds again
    s.air('night',sun=(-.5,.7,-.3),haze=.5); s.clouds(60,(-130,130,-200,26),-24,(13,24),(.055,.080,.115),.5); q=jet(s.M,'tri',40,lit=True); s.move(lambda i: put(q,(-5+.07*i,-1+.012*i,-6),np.pi/2-.42,-.15,.05)); s.cam((22,2.2,37),(-1,1.,-4),(21,1.6,36),(4,1.6,-5),fov=37,focus=42.); s.lamp((-40,46,-30),(0,0,-6),6200,(.55,.75,1.),inn=16,out=34,vol=0,res=2048,bias=.06); s.lamp((40,10,40),(0,0,-6),1500,(.45,.62,.95),inn=16,out=34,vol=0,shadow=0); s.look='bluenight'

def jump(s):   # the stairs are down, rain, nothing below
    s.air('night',sun=(-.4,.5,.6),volDen=.0035,ev=1.25); fy,fz=stairfoot(40,.8); s.thing(jet(s.M,'tri',40,lit=True,stairs=.8),(0,3.4-fy,-fz),0.); y0=3.42
    H=s.person('suit','stand',(0,y0,.06),np.pi,clip='m_idle_nervous_01',f0=60,edit=lambda q,i: (nod(q,.35),reach(q,'R',(-.46,1.00,.05)),reach(q,'L',(.46,1.00,.05))),**COOPER); g=Geo(s.M); parapack(g,0,0,0.,np.pi,strap='canvas:beige'); s.thing(g.pack(),(0,y0+.92,.06),0.)
    s.lamp((0,6.6,3.0),(0,3.4,-.6),150,(1.,.74,.44),inn=26,out=60,vol=1.1,res=1024,bias=.02); s.lamp((-5,7,-7),(0,4.4,.4),110,(.62,.78,1.),vol=0,res=1536,bias=.02); s.lamp((10,10,-9),(0,7.,12),420,(.45,.62,.95),vol=0,inn=20,out=50,res=2048,bias=.05); s.rain((-6,6,-1,10,-4.4,6),1500,10.)
    s.cam((3.0,2.8,-6.2),(.05,4.9,1.2),(2.5,2.9,-5.6),(.05,4.85,1.2),fov=40,focus=H,lens=.016); s.look='bluenight'

def wood(s):   # soldiers search a wood in the fog
    s.air('overcast',haze=2.6,ev=1.45); g=s.g; y=ground(g,'forest_t',hills=5,seed=8,flat=(0,0,5),bumps=.10); r=s.rng; P=[]
    while len(P)<42:
        x,z=r.uniform(-30,34),r.uniform(-52,3)
        if (abs(x-.5)>3.2 or z<-13) and all((x-a)**2+(z-b)**2>7 for a,b in P): P.append((x,z)); d=np.hypot(x+1,z-6); fir(g,x,z,r.uniform(11,19),float(y(x,z)),len(P),1. if d<13 else .5 if d<26 else .2)
    [fern(g,x,z,sz,float(y(x,z)),k) for k,(x,z,sz) in enumerate(((-1.5,2.9,.7),(2.3,2.2,.8),(-2.9,.6,.8),(3.4,-1.,.7),(-3.6,-3.,.8),(1.9,3.4,.5),(4.2,-4.,.8),(-1.9,-5.5,.7),(2.6,-7.,.8)))]; litter(g,r,40,(-6,6,-12,4),y); tufts(g,r,60,(-6,6,-9,4),(.08,.22),y,False); rocks(g,r,[(x,float(y(x,z)),z) for x,z in ((-2.3,1.6),(3.0,.4))],(.15,.3))
    s.cam((-1.2,1.5,6.4),(.5,1.5,-4),(-.7,1.45,5.6),(.6,1.5,-4),fov=36,focus=7.5,lens=.012); [s.person('soldier_old','walk',(x,float(y(x,z)),z),a,seed=k) for k,(x,z,a) in enumerate(((.1,-1.2,.1),(-2.0,-4.2,.0),(2.4,-4.8,-.1),(.6,-9.,.1),(-3.6,-8.5,.0)))]; s.look='teal'

def _bank(s,near=False):   # the river bank in the low sun
    s.air('gold',sun=(-.80,.30,.42),ev=.92); s.sea(calm=.035,scale=.8,color=(.022,.045,.040)); g=s.g; y=ground(g,'sand_t',size=260,y=.55,shore=-2.4,sea='back',seed=4,flat=(0,20,60),bumps=.05); r=s.rng; f=lambda x,z: (x,float(y(x,z)),z); g.box(260,3.,30,'grass_t',0,-.9,-88)
    [fir(g,x,z,h,.5,k,.2) for k,(x,z,h) in enumerate([(-40+k*4.6+r.uniform(-1.5,1.5),-74+r.uniform(-4,4),r.uniform(12,19)) for k in range(20)])]; mountains(g,'grass_t',-150,h=30); reeds(g,r,110,(3.2,9,-1.6,3.),(.7,1.5),y); reeds(g,r,50,(-9,-3.6,-1.4,1.),(.6,1.3),y); litter(g,r,14,(-4,5,-1.6,4),y); tufts(g,r,60,(-6,6,0,5),(.08,.2),y,keep=((.4,1.,.7),)); s.look='seventies'; return y,f

def river(s):   # a boy plays at the river
    y,f=_bank(s); s.person('boy','crouch',f(0,.7),.75,hat='',seed=2,dress=dict(top='stripe:cream,red',trousers='denim:blue')); loose_notes(s.g,s.rng,7,(.25,.75,.85,1.35),y,worn=.8); s.cam((2.7,1.35,4.5),(.0,.95,-.4),(2.2,1.3,4.1),(.05,.95,-.4),fov=37,focus=(.1,.9,.8),lens=.012)

def found(s):   # old notes in the sand, a small hand
    y,f=_bank(s); g=s.g; loose_notes(g,s.rng,13,(.10,.52,.80,1.10),y,worn=.6); s.person('boy','crouch',f(-.02,.52),.45,hat='',seed=2,dress=dict(top='stripe:cream,red',trousers='denim:blue'),edit=lambda q,i: (reach(q,'R',(.02,.06+.015*np.cos(i*.05),.44)),reach(q,'L',(.22,.16,.36)))); h=float(y(.4,1.)); s.cam((.74,h+.52,1.86),(.24,h+.07,.86),(.64,h+.44,1.70),(.24,h+.07,.86),fov=32,focus=1.10,lens=.007)

def empty_seat(s):   # what he left: a black tie on his seat
    S=_cabin(s,(),True); x,y,z=S(0,3); tie(s.g,x-.03,z+.03,.508,.55); s.softbox((x+.32,1.35,z+.35),(x,.6,z),.30,.42,6.,(.62,.78,1.)); s.lamp((x-.7,1.55,z+.9),(x,.5,z),2.0,(1.,.80,.56),18,42,r=.12,vol=.2,res=1024,bias=.005); s.cam((x-.86,1.36,z+1.02),(x+.04,.82,z+.02),(x-.74,1.28,z+.92),(x+.04,.80,z+.02),fov=42,focus=1.25,lens=.006)

def gone(s):   # he goes away into the fog
    s.air('dawn',sun=(.25,.16,-.95),haze=3.4,ev=.80); g=s.g; g.quad((-200,0,200),(200,0,200),(200,0,-300),(-200,0,-300),'asphalt_wet'); [g.box(3.,.16,120,'concrete_t',a*7.4,.08,-40,r=.02) for a in (-1,1)]; [CL.lamp(g,a*5.6,z,(-a*1.8,0),6.2,0.) for z in (-4,-20,-36,-52) for a in (-1,1)]
    [tree2(g,a*8.,z,'round',7.5,0.,k,.5) for k,(a,z) in enumerate(((-1,-10),(1,-14),(-1,-27),(1,-31),(-1,-45)))]; e,p=carry(attache_hand(s.M)); s.person('suit','walk',(.15,0,-1.),np.pi,edit=e,props=p,**COOPER); s.cam((-.9,1.35,5.2),(.1,1.55,-4),(-.6,1.4,4.6),(.1,1.6,-4),fov=33,focus=6.2,lens=.02); s.look='seventies'
