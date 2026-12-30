# the 3D shots of "Muqdisho 1331"
from kit import *
IBN=dict(seed=41,hero=True,hat='turban',beard='beard',haircol='black',skin='olive',dress=dict(hat='linen:cream',sash='stripe:cream,navy'))   # the traveller: red robe, cream turban, short beard, a striped sash

def dhow_day(s):   # the dhow sails into the low sun
    s.air('gold',sun=(-.45,.20,-.86)); s.sea(calm=.11); P=s.rocking(dhow(s.M,17),(0,0,0),.10,speed=(.9,0,0)); s.move(lambda i: put(dhow(s.M,14),(-46+.05*i,0,-78),.1))
    s.aboard(P,[s.person('robe','stand',(4.9,1.45,.8),1.1,over=('sash',),**IBN)]+[s.person('robe','stand',(x,1.28,z),a,seed=50+k) for k,(x,z,a) in enumerate(((2.4,1.1,1.6),(-1.0,1.2,1.3),(-3.4,.9,.4)))]); s.cam((18,2.9,20),(1.5,4.0,0),(14.5,2.5,18.4),(3.0,3.8,0),fov=36,focus=(2,3,0),lens=.03)

def _deck(s):   # the deck of the dhow: planks, rail, mast, sail, ropes, jars, bales
    g=s.g; g.bev=.004; g.box(10,.10,4.4,'teak_boards',-1.5,-.05,-1.0); [g.box(10,.09,.07,'dhw2',-1.5,h,-3.0,r=.02) for h in (.45,.98)]; [g.box(.09,1.0,.09,'dhw2',x,.5,-3.0,r=.012) for x in np.arange(-6.2,3.4,.85)]; g.box(10,.34,.10,'dhw2',-1.5,.10,-3.06,r=.02)
    g.tube([(-1.9,0,-1.7),(-2.2,7,-1.8)],[.15,.12],'dhw2',16); [g.lathe([[.165,-.03],[.185,0],[.165,.03]],'canvas:camel',(-1.9-.045*h,h,-1.7-.015*h),20,cap=False) for h in np.arange(.9,1.3,.055)]; u=np.linspace(0,1,34); g.grid(np.array([[(-5.2+6.6*a+1.2*b,1.95+4.6*b,-2.3-1.1*np.sin(np.pi*a)*np.sin(np.pi*min(1,b+.15))) for a in u] for b in u]),'sail'); g.tube([(-5.4,1.88,-2.2),(1.6,1.92,-2.2)],.05,'dhw2',10)
    [g.tube(curve([(a,.98,-3.0),((a+b)/2,1.9,-2.7),(b,6.4,-1.9)],20),.012,'canvas:camel',6) for a,b in ((-4.6,-2.3),(.9,-2.1))]; [jar(g,x,z,h) for x,z,h in ((-3.4,-2.3,.62),(-3.95,-2.0,.5),(-3.1,-2.6,.45))]; sacks(g,1.7,-2.35,4,0,3); rug(g,-.2,-1.2,1.7,1.1,.12); basket(g,-4.5,-1.4,.28,.26); [g.lathe([[.10+.012*k,0],[.16+.012*k,.02],[.10+.012*k,.045]],'canvas:camel',(2.35,.045*k,-1.5),26,cap=False) for k in range(5)]

def on_deck(s):   # the traveller at the rail, the crew behind him, sun on the sail
    s.air('gold',sun=(.66,.34,.52)); s.sea(y=-1.6,calm=.11); _deck(s); H=s.person('robe','calm',(.05,0,-.25),.45,over=('sash',),edit=lambda p,i: look(p,-.25+.002*i,-.03),**IBN)
    s.person('macawiis','work',(-2.6,0,-2.2),2.6,seed=61,hat='',over=()); s.person('robe','stand',(-1.0,0,-2.35),.9,seed=62,over=()); s.person('khamiis','talk',(-3.6,0,-1.5),1.5,seed=63,over=()); s.person('macawiis','stand',(1.35,0,-2.5),-2.6,seed=64,over=())
    s.cam((1.35,1.50,2.25),(-.25,1.38,-.4),(1.10,1.48,2.05),(-.25,1.38,-.4),fov=36,focus=H,lens=.014); s.softbox((1.8,2.2,2.6),(0,1.4,-.2),1.2,1.,1.6,(1.,.86,.66))

def stars(s):   # night: the captain steers by the stars
    s.air('night',sun=(.35,.55,-.60),ev=1.6); s.sea(y=-1.6,calm=.08,scale=1.4); _deck(s); g=s.g; g.tube([(.25,.62,-1.15),(1.5,.95,-1.0),(2.6,1.05,-.9)],[.05,.04,.035],'dhw2',12); lantern(g,-1.0,1.03,-3.0,1.5)
    H=s.person('robe','stand',(-.05,0,-.75),.55,seed=71,hat='turban',beard='longbeard',haircol='grey',over=('shawl',),edit=lambda p,i: (look(p,.15,-.42+.0008*i),reach(p,'L',(.40,.98,.22)))); s.person('macawiis','crouch',(-2.7,0,-1.7),.9,seed=72,over=())
    s.lamp((-.95,1.25,-2.75),(-.1,1.2,-.9),4.,(1.,.62,.30),50,86,r=.06,vol=.3,res=1024,bias=.008); s.lamp((-1.5,1.9,1.6),(-.05,1.45,-.75),15.,(1.,.70,.40),16,38,r=.2,vol=0,res=1024,bias=.006); s.lamp((2.6,3.4,-2.6),(0,1.4,-.7),30,(.50,.72,1.),16,40,r=.2,vol=0,res=1024,bias=.008)
    s.cam((1.25,1.15,1.65),(-.10,1.62,-.9),(1.05,1.12,1.50),(-.10,1.66,-.9),fov=38,focus=H,lens=.012); s.look='bluenight'

def dhow_night(s):   # stars, lanterns, black water that mirrors them
    s.air('night',sun=(.35,.55,-.60)); s.sea(calm=.07,scale=1.6)
    def ship(M): g=Geo(M); add(g,dhow(M,17)); lantern(g,-6.6,2.75,1.1,2.4); lantern(g,3.6,2.2,1.15,2.0); return g.pack()
    P=s.rocking(ship(s.M),(0,0,0),-.12,speed=(.5,0,0)); s.aboard(P,[s.person('robe','stand',(-4.6,1.55,1.0),.25,over=('sash',),**IBN),s.person('robe','sit',(-1.6,1.05,.9),.3,seed=81,over=()),s.person('khamiis','crouch',(2.6,1.3,.9),-.5,seed=82)])
    s.lamp((-6.4,3.7,3.4),(-4.2,1.9,.4),17,(1.,.66,.34),vol=.2); s.lamp((3.8,3.2,3.2),(1.6,1.9,.3),12,(1.,.66,.34),vol=.2); s.lamp((9,11,-12),(0,4,0),420,(.40,.68,.92),inn=20,out=40,vol=0,res=2048,bias=.05); s.cam((-10,2.1,20),(-.5,3.7,0),(-7.6,1.9,18.4),(0,3.6,0),fov=37,focus=(0,3,0),lens=.03); s.look='bluenight'

def _shore(s,sun=(-.40,.50,.76)):   # the beach of the town: foam, wet sand, palms, white coral houses, dhows
    s.air('noon',sun=sun); g=s.g; s.sea(calm=.06,color=(.014,.062,.072)); y=ground(g,'sand2',size=320,flat=(0,-20,70),y=.7,bumps=.03,shore=2.6,seed=5); town(g,'coral',34,-30,95,-15,-70,9,(1,3),y=y,keep=((2,-8,9),)); f=lambda x,z: (x,float(y(x,z)),z)
    [tree(g,x,z,'palm',8.5,f(x,z)[1],k,.75) for k,(x,z) in enumerate(((9,-10),(12.5,-12),(24,-9),(-5,-14)))]; tufts(g,s.rng,60,(-8,12,-11,-4),(.10,.25),y); [s.thing(dhow(s.M,L,furled=fl),(x,-.05,z),a,roll=r_) for L,x,z,a,r_,fl in ((12,9,9.5,2.8,.04,True),(15,30,22,2.6,0,False),(13,52,17,.4,0,False))]; return y,f

def beach(s):   # the judge and his people receive the guest where the boats land
    y,f=_shore(s); s.cam((-7.0,2.1,-1.2),(3.2,1.45,.6),(-5.9,2.0,-1.1),(3.4,1.45,.6),fov=40,focus=(.3,2,-1.7),lens=.016); s.person('robe','stand',f(-.55,-1.5),1.75,over=('sash',),**IBN); s.person('king','talk',f(1.25,-2.0),-1.50,seed=8,skin='brown'); s.person('khamiis','stand',f(1.9,-3.2),-1.2,seed=9); s.person('robe','stand',f(2.2,-1.0),-1.75,seed=10,over=())
    s.crowd(24,(3.0,13,-8.5,.2),(('robe',.35),('khamiis',.25),('macawiis',.2),('jilbab',.2)),face=(-.5,-1.6),y=y); s.thing(animal(s.M,'camel',load='pack'),f(5.2,-6.6),-1.1); s.look='film'

def judge(s):   # the judge of the town, near, over the shoulder of the guest
    y,f=_shore(s,(-.55,.46,.10)); J=s.person('king','talk',f(1.05,-2.0),-1.35,seed=8,skin='brown'); s.person('robe','stand',f(-.30,-1.72),1.65,over=('sash',),**IBN); s.person('khamiis','stand',f(2.2,-2.8),-1.3,seed=9); s.person('robe','stand',f(2.6,-1.4),-1.6,seed=10,over=()); s.crowd(10,(3.4,9,-6,-.6),(('robe',.4),('khamiis',.3),('jilbab',.3)),face=(-.5,-1.6),y=y)
    h=f(1.05,-2.0)[1]; s.cam((-1.45,h+1.62,-.15),(.75,h+1.42,-2.05),(-1.28,h+1.60,-.28),(.78,h+1.42,-2.05),fov=34,focus=J,lens=.012); s.look='film'

def honour(s):   # guests were honoured: rice, fruit and sweet milk are set before him
    s.air('room_day'); g=s.g; g.bev=.003; ow=dict(side='left',u=.2,y=1.0,w=1.1,h=1.7); W=walls(g,6.4,5.4,3.6,'lime:cream','tile_cross','teak_boards',op=(ow,),dado='tile_star',dado_h=.9,skirt='wash:stone',cornice=None); lattice(g,W['left'],ow); W['left'].picture(7,5,picmat(g,view('town',5),em=2.2),(ow['u']+2.7 if '_' not in ow else ow['u'],2.,-3.))
    q=W['left'].at((ow['u'],1.9,0)); s.lamp(q+np.array([-4.2,3.4,1.2]),q+np.array([1.2,-1.0,-.35]),900,(1.,.84,.60),8,16,r=.05,vol=.9,res=2048,bias=.010); s.softbox((1.8,3.2,2.8),(0,.8,-1.),2.2,1.5,5.0,(1.,.95,.86)); s.lamp((1.6,2.8,1.8),(-.1,.8,-1.2),20,(1.,.88,.68),18,42,r=.4,vol=0,res=1024,bias=.008)
    rug(g,0,-.9,3.4,2.6); majlis(g,5.2,-2.2,seed=2); low_table(g,0,-.85,.62,.30,mat='teak_gloss'); [(g.lathe(curve([[0,0],[.05,.004],[r*.72,r*.30],[r,r*.62],[r*.97,r*.66],[r*.66,r*.34],[0,.03]],26),m,(x,.306,z),34,cap=False),fill(g,x,z,r)) for x,z,r,m,fill in ((0,-.86,.20,'brass_brushed',_rice),(-.30,-.68,.115,'gloss:70-110-100',_dates),(.29,-.66,.125,'clay',_mango),(.16,-1.16,.10,'gloss:200-184-150',_milk),(-.22,-1.14,.105,'clay',_banana))]; jar(g,.62,-1.55,.34); [jar(g,x,z,h) for x,z,h in ((2.6,-2.3,.9),(2.15,-2.45,.6))]
    s.person('robe','crouch',(-.98,0,-.82),1.35,over=(),**IBN); s.person('king','sit',(.42,-.04,-1.98),-.1,seed=8,skin='brown'); s.person('khamiis','crouch',(1.02,0,-.70),-1.35,seed=12); s.cam((.55,1.50,1.45),(.0,.66,-1.1),(.40,1.42,1.28),(.0,.66,-1.1),fov=42,focus=(0,.5,-.95),lens=.008); s.look='film'
def _bits(g,x,z,r,n,size,mat,h,seed=1,sq=.8,L=1.): q=np.random.default_rng(seed); t=np.linspace(-np.pi/2,np.pi/2,7); [g.lathe([[size*np.cos(b)*sq+1e-4,size*np.sin(b)*L] for b in t],mat,(x+r*.62*np.sqrt(u)*np.cos(a),.306+h+size*.5*(1-u),z+r*.62*np.sqrt(u)*np.sin(a)),9,rotY(q.uniform(0,6))@rotX(q.uniform(.6,1.6))) for a,u in zip(q.uniform(0,6.28,n),q.uniform(0,1,n))]
_rice=lambda g,x,z,r: (g.lathe(curve([[0,.150],[.06,.142],[.12,.112],[.150,.080]],18),'plain:cream',(x,.306,z),30,cap=False),_bits(g,x,z,r,150,.0065,'plain:white',.115,3,.45,1.5))
_dates=lambda g,x,z,r: _bits(g,x,z,r,34,.017,'gloss:84-40-22',.045,4,.62,1.2)
_mango=lambda g,x,z,r: _bits(g,x,z,r,7,.040,'satin:214-146-40',.060,5,.80,1.12)
_milk=lambda g,x,z,r: g.lathe([[0,.052],[r*.80,.052]],'gloss:236-228-206',(x,.306,z),30,cap=False)
_banana=lambda g,x,z,r: [g.tube(curve([(x-.07,.365+.012*k,z-.035+.022*k),(x,.390+.012*k,z-.05+.022*k),(x+.07,.362+.012*k,z-.03+.022*k)],12),[.006]+[.017]*10+[.006],'satin:222-184-62',9) for k in range(4)]

def market(s):   # the cloth market in a narrow street
    s.air('gold',sun=(-.30,.55,.78),haze=1.4,ev=1.14); g=s.g; ground(g,'sand2',flat=(0,0,60)); street(g,'coral',6.8,5,-58,seed=12,floors=(1,3)); s.cam((1.0,1.66,5.6),(-.1,1.55,-6),(.75,1.62,4.6),(-.1,1.55,-7),fov=39,focus=4.6,lens=.018)
    s.person('robe','walk',(-.35,0,1.0),np.pi+.05,over=('sash',),rate=.26,**IBN); s.person('king','walk',(.55,0,.45),np.pi+.02,seed=8,rate=.25,skin='brown'); [stall(g,x,z,a,k+3,kind=kd) for k,(x,z,a,kd) in enumerate(((-2.6,-1.6,1.45,'cloth'),(2.65,-3.4,-1.5,'cloth'),(-2.6,-6.6,1.5,'pots'),(2.6,-9.2,-1.5,'fruit'),(-2.6,-12.4,1.5,'cloth')))]; [jar(g,x,z,h) for x,z,h in ((2.5,1.7,.62),(2.1,1.3,.45))]; sacks(g,-2.4,1.5,5,0,2)
    s.crowd(20,(-1.9,1.9,-26,-2.2),(('robe',.3),('khamiis',.25),('jilbab',.3),('macawiis',.15)),(('stand',.45),('talk',.3),('walk',.25)),keep=((0,.5,1.8),)); [tree(g,x,z,'palm',7.5,0,k,.6) for k,(x,z) in enumerate(((-2.9,-17),(2.9,-25)))]; s.look='amber'
