# scenes.py - 45 sets that work, all with the same tools you have.   grep -n "^def" scenes.py   shows the list; read the two or three
# nearest to your scene to see how a place is built, lit and filmed. Then build your own: other place, other hour, other side of the
# camera, other people. Never take one over unchanged. (Skin and colour look come from the film plan: skin=, look=.)   Order: rooms, streets and land, sea, near things, nowhere, the three worlds.
from kit import *
import geomap as GM

def wallmap(box=(38,-6,58,16),W=900,pal='teal'):   # a printed map for a wall: box west,south,east,north
    return np.asarray(GM.chart(GM.Map(box,W),pal))[...,:3].astype(np.uint8)

# ------------------------------------------------------------------------------------------------ rooms
def office_75(s):   # a director in his office in the seventies: green wall, map, sun through shutters, a fan
    s.air('room_day'); g=s.g; g.bev=.003
    ow=dict(side='left',u=.35,y=.95,w=1.25,h=1.45); od=dict(side='back',u=2.0,y=0,w=.92,h=2.1)            # openings: one window, one door
    W=walls(g,6.4,5.4,3.1,'wash:green','tile_cross','paint:226-222-208',op=(ow,od),dado='walnut',dado_h=.92,skirt='walnut',cornice='paint:226-222-208',panels=.8)
    win,_=window(g,W['left'],ow,'paint:70-104-98',bars=(1,1),pic='town',em=2.6,far=7.); shutters(g,W['left'],ow); door(g,W['back'],od,'walnut')
    frame(g,-.55,1.86,-2.69,1.15,1.05,pic=wallmap(),mat='walnut',mount=.05); clock(g,1.02,2.35,-2.69,r=.16,h=9,m=40,mat='walnut_gloss'); frame(g,3.19,1.75,-.8,.62,.46,-np.pi/2,view('sea',2),gilt=True)
    desk(g,0,-.75,w=1.9,d=.88,mat='walnut_gloss',pad='leather_green'); office_chair(g,0,-1.55,0.,mat='leather_brown')
    bank_lamp(g,.72,-.72,.76,.15,on=.9); telephone(g,-.70,-.86,.76,.35,mat='gloss:150-34-26'); papers(g,.02,-.62,.764,.06,6,seed=2); bookpile(g,-.62,-.52,.76,.3,3,5); mug(g,.42,-.50); ashtray(g,.46,-.86)
    cabinet(g,2.85,-1.75,-np.pi/2); radio(g,2.83,-1.72,1.32,-np.pi/2+.25); plant(g,-2.72,-2.25,1.55,seed=4,kind='broad',pot='gloss:rust'); wood_chair(g,1.25,.75,np.pi+.45); coat_stand(g,2.75,.9,coat=None)
    q=np.array(win); s.lamp(q+[-3.6,3.0,.9],q+[.6,-.55,-.25],520,(1.,.86,.64),9,18,r=.20,vol=.7,res=2048,bias=.012)       # the sun, from outside through the window
    s.softbox((1.6,2.7,2.6),(-.3,1.1,-1.2),2.2,1.5,4.6,(1.,.93,.82)); s.lamp((1.9,2.6,2.5),(-.3,1.2,-1.3),30,(1.,.92,.80),20,46,r=.45,vol=0,res=1536,bias=.008)   # soft light from the camera side
    s.lamp((.72,1.06,-.72),(.72,0,-.70),1.6,(1.,.80,.50),40,75,r=.05,vol=0,shadow=0)                           # the desk lamp
    H=s.person('suit','write',(0,0,-1.50),0.,seed=3,av='bm3',hair='curl',haircol='black',glasses='square',stache='brush',clip='m_sit_table_idle_neutral_02',f0=60,dress=dict(top='windowpane:camel,brown',shirt='plain:white',tie='plain:rust',trousers='plain:brown'))
    s.person('modern','stand',(-1.35,0,-1.35),.95,seed=7,av='ma14',hair='short',dress=dict(top='plain:white',trousers='twill:charcoal'))
    f=fan(s.M); s.move(lambda i: put(f,(.3,3.1,.2),i*.26))
    s.cam((1.55,1.42,2.35),(-.22,1.18,-1.2),(1.25,1.40,2.05),(-.22,1.18,-1.25),fov=40,focus=H,lens=.010)

def tea_house(s):   # evening in a tea house: three men round a brass table under one lamp
    s.air('room_night'); g=s.g; g.bev=.003; ow=dict(side='back',u=1.55,y=.9,w=1.1,h=1.35)
    W=walls(g,6.2,5.,3.,'lime:aqua','tile_star','teak_boards',op=(ow,),dado='tile_star',dado_h=1.05,skirt='teak',cornice=None,rail='teak')
    window(g,W['back'],ow,'teak',bars=(1,1),pic=view('town',4,night=True),em=.55,far=6.); shutters(g,W['back'],ow,'paint:44-84-96'); [g.box(6.2,.14,.12,'teak',0,2.9,z) for z in np.arange(-2.2,2.6,.9)]
    b=pendant(g,.05,-.55,2.95,1.15,.21,'gloss:44-84-96'); s.lamp(b,(b[0],0,b[2]),7.5,(1.,.74,.42),38,72,r=.10,vol=.8,res=1536,bias=.008); s.glow_(b,.8,(1.,.74,.44))
    s.softbox((-2.4,2.6,2.6),(0,.9,-.5),1.8,1.3,2.4,(1.,.80,.58)); s.softbox((2.8,2.2,2.0),(0,.9,-.5),1.,1.6,1.6,(.55,.72,1.))
    low_table(g,0,-.55,.52,.44); teapot(g,.10,-.62,.445,1.1,'gloss:190-150-60'); [tea_glass(g,x,z,.445) for x,z in ((-.28,-.42),(.32,-.36),(.0,-.92),(-.18,-.80))]; [stool(g,x,z,.44,seed=k) for k,(x,z) in enumerate(((-1.12,-.62),(1.12,-.70),(-.15,-1.72)))]
    L=Loc(g,(-1.5,1.65,-2.42)); L.box(1.7,.035,.22,'teak'); [jug(L,(-.7+.28*i,.018,0),.26,i) for i in range(6)]; frame(g,-.05,2.05,-2.49,.46,.34,pic=view('sea',7),mat='teak'); [jar(g,x,z,h) for x,z,h in ((-2.6,-2.0,.8),(-2.15,-2.2,.55))]
    s.person('macawiis','sit',(1.12,0,-.70),-1.5,seed=21,hair='short',beard='beard',hat='kufi',dress=dict(top='linen:cream',skirt='tartan:rust,teal,mustard',over='check:white,rust')); s.person('khamiis','sit',(-.15,0,-1.72),.05,seed=22,beard='longbeard',haircol='henna',hat='kufi',dress=dict(top='linen:white',trousers='linen:white')); s.person('macawiis','sit',(-1.12,0,-.62),1.45,seed=24,hair='curl',beard=None,hat='',over=(),dress=dict(top='plain:rust',skirt='plaid:navy,sky,white'))
    s.cam((-.75,1.42,2.75),(.08,.92,-.9),(-.35,1.38,2.45),(.08,.92,-.95),fov=39,focus=(0,1.0,-.8),lens=.012)

def living_70(s):   # a family before the television, wallpaper and lamp of the seventies
    s.air('room_night'); g=s.g; g.bev=.003; ow=dict(side='back',u=-1.55,y=.85,w=1.5,h=1.35)
    W=walls(g,6.4,5.4,2.8,'paper_oval:mustard','parquet_block','paint:220-206-176',op=(ow,),skirt='teak',cornice=None); window(g,W['back'],ow,'teak',bars=(1,0),pic=view('city',8,night=True),em=.6,far=7.)
    [curtain(g,-1.55+a*.95,-2.58,w=.62,h=2.35,mat='plain:orange',folds=6,seed=k) for k,a in enumerate((-1,1))]; rail(g,-1.55,2.42,-2.58,2.7); rug(g,-.1,.2,3.0,2.2,mat='carpet_oval')
    armchair(g,.95,-1.75,0.,mat='velvet:olive',seats=3); cushion2(g,.25,.62,-1.72,'velvet:orange',rot=rotX(-.35)@rotZ(.2)); low_table(g,.75,-.55,.46,.36,mat='teak',leg='teak'); teapot(g,.72,-.62,.365,.9,'gloss:rust'); [mug(g,x,z,.365,'gloss:orange',.7) for x,z in ((.98,-.44),(.52,-.40))]; plant(g,-2.75,-2.2,1.5,seed=6,kind='broad',pot='gloss:cream')
    frame(g,1.0,1.75,-2.69,.62,.46,pic=view('garden',9),mat='teak'); frame(g,1.85,1.82,-2.69,.30,.38,pic=view('sea',3),gilt=True); clock(g,.25,1.85,-2.69,.14,h=8,m=15,mat='teak')
    b=shade_lamp(g,2.62,-2.05,h=1.55,on=1.5,col=(1.,.70,.36)); s.lamp(b,None,5.,(1.,.72,.42),60,88,r=.12,vol=.3,res=1024,bias=.01); s.glow_(b,2.2,(1.,.72,.42))
    t=tvset(g,-1.35,1.95,ry=np.pi-.42,pic=view('sea',1),em=1.4); s.lamp((t[0],t[1]+.1,t[2]),(.9,.9,-1.7),15,(.55,.78,1.),40,74,r=.25,vol=.6,res=1024,bias=.01)
    s.lively=[lambda j: light(2,(t[0]+.2,t[1]+.2,t[2]-.2),(0,1,0),tuple(np.array([.55,.78,1.])*(1.5+.35*np.sin(j*.21)+.25*np.sin(j*.57+1))),0,90,.1,vol=0,shadow=0)]   # the flicker of the screen: a lamp that changes with the frame
    s.person('khamiis','sit',(1.55,-.02,-1.62),-.55,seed=41,hat='',beard='beard',haircol='grey',dress=dict(top='linen:beige',trousers='linen:beige')); s.person('hijab','sit',(.92,-.02,-1.62),-.60,seed=42,av='fa6',dress=dict(top='plain:rust',scarf='plain:mustard',trousers='plain:brown')); s.person('boy','sit',(.30,.04,-1.60),-.7,seed=43,scale=.92,dress=dict(top='stripe:cream,red',trousers='denim:blue'))
    s.cam((-1.15,1.50,1.35),(.92,.86,-1.7),(-.92,1.46,1.15),(.92,.86,-1.7),fov=42,focus=3.3,lens=.010); s.look='seventies'

def school(s):   # a class room, chalk on the board, children from behind
    s.air('room_day'); g=s.g; g.bev=.003; ow=[dict(side='left',u=u,y=.95,w=1.25,h=1.45) for u in (-1.9,0.,1.9)]
    W=walls(g,7.,7.,3.2,'wash:206-176-120','tile:196-168-128,150-92-60','teak_boards',op=ow,dado='paint:82-112-104',dado_h=1.2,skirt=None,cornice=None,rail='paint:60-84-78'); wins=[window(g,W['left'],o,'paint:60-84-78',bars=(1,1),pic='town',em=2.4,far=7.)[0] for o in ow]; [shutters(g,W['left'],o,'paint:60-84-78') for o in ow]
    chalk=written(['1 + 1 = 2','A  B  C  D'],1200,560,size=120,paper=(38,58,50),col=(222,224,214),fold=False,bold=1.2)
    L=Loc(g,(.2,1.72,-3.46)); L.box(3.1,1.42,.05,'pine',0,0,0,r=.01); L.picture(3.0,1.32,picmat(g,chalk,rough=.85),(0,0,.028)); L.box(3.0,.03,.09,'pine',0,-.70,.05); desk(g,1.9,-2.35,w=1.3,d=.65,mat='pine',pad=None); bookpile(g,2.2,-2.3,.76,.2,3,2); clock(g,2.75,2.45,-3.47,.16,h=8,m=5,kind=1)
    for r in range(3):
        for c in range(3): q=Loc(g,(-1.75+c*1.5,0,-.75+r*1.15)); q.box(1.05,.03,.42,'pine',0,.66,-.42,rotX(.08),r=.006); q.box(1.05,.03,.30,'pine',0,.40,.02,r=.006); [(q.box(.03,.66,.42,'pine',a*.50,.33,-.42),q.box(.03,.40,.28,'pine',a*.50,.20,.02)) for a in (-1,1)]
    for w in wins: q=np.array(w); s.lamp(q+[-4.2,3.8,1.2],q+[.6,-.62,-.25],640,(1.,.86,.62),10,18,r=.2,vol=.8,res=1536,bias=.012)
    s.softbox((2.2,3.,3.),(0,1.,-1.),2.6,1.8,6.5,(1.,.94,.82)); s.lamp((2.4,3.0,1.6),(.4,1.3,-2.8),44,(1.,.92,.78),18,42,r=.4,vol=0,res=1536,bias=.01)
    seats=[(r,c,d) for r in range(3) for c in range(3) for d in (-1,1)]; [s.person('girl' if k%3==0 else 'boy','sit',(-1.75+c*1.5+d*.25,-.06,-.72+r*1.15),np.pi,seed=70+k,scale=.80) for k,(r,c,d) in enumerate(seats) if k not in (9,13,17)]
    H=s.person('khamiis','talk',(.55,0,-2.55),.25,seed=90,hero=True); s.cam((1.15,1.55,3.3),(.1,1.15,-2.4),(.75,1.50,2.8),(.1,1.15,-2.4),fov=43,focus=H,lens=.010); s.look='dust'

def ward(s):   # a hospital room in the morning: somebody waits beside a bed
    s.air('room_day'); g=s.g; g.bev=.003; ow=[dict(side='left',u=u,y=.95,w=1.2,h=1.6) for u in (-1.3,1.1)]
    W=walls(g,6.2,6.,3.1,'wash:mint','tile:200-196-184,150-160-152','paint:226-226-216',op=ow,dado='tile_white',dado_h=1.35,skirt='tile_grey',cornice=None,rail='paint:120-150-140'); wins=[window(g,W['left'],o,'paint:white',bars=(1,2),pic='garden',em=2.2,far=7.)[0] for o in ow]
    hbed(g,-.2,-1.75); drip(g,.55,-2.45); hbed(g,2.0,-1.75,sheet='plain:cream'); side_table(g,.92,-2.6,r=.22,h=.66,mat='gloss:cream'); tea_glass(g,.88,-2.55,.66); [curtain(g,1.15,-2.1+.42*k,.44,2.05,.35,np.pi/2,'plain:mint',5,seed=k) for k in range(3)]; g.tube([(1.15,2.42,-2.9),(1.15,2.42,-.6)],.012,'steel_brushed',8)
    clock(g,.35,2.35,-2.98,.17,h=7,m=25,mat='gloss:cream'); wood_chair(g,-1.35,-1.35,np.pi/2+.2,mat='paint:white',seat='plain:teal')
    for w in wins: q=np.array(w); s.lamp(q+[-4.4,3.6,1.2],q+[.6,-.55,-.3],560,(1.,.88,.68),10,19,r=.2,vol=.7,res=2048,bias=.012)
    s.softbox((1.6,2.9,2.4),(-.2,1.,-1.6),2.4,1.4,2.6,(1.,.97,.90))
    s.person('suit','read',(.70,0,-.75),-2.5,seed=5,av='mm3',hair='short',haircol='grey',glasses='square',dress=dict(top='plain:white',shirt='plain:sky',tie='plain:navy',trousers='twill:charcoal'))   # figure mm3 wears a long coat: white = a doctor
    s.person('hijab','sit',(-1.32,.0,-1.35),np.pi/2-.1,seed=42,av='fa6',dress=dict(top='plain:wine',scarf='plain:camel',skirt='plain:charcoal',trousers='plain:charcoal')); s.cam((1.55,1.52,2.35),(-.35,.95,-1.6),(1.2,1.48,1.95),(-.35,.95,-1.6),fov=41,focus=3.6,lens=.010)

def court(s):   # a court room: the judge high up, a man waits
    s.air('room_day'); g=s.g; g.bev=.004; ow=[dict(side='left',u=u,y=1.5,w=1.2,h=2.2) for u in (-1.6,1.4)]
    W=walls(g,8.,8.,4.3,'wash:cream','parquet_dark','paint:228-220-200',op=ow,dado='walnut_panel',dado_h=2.0,skirt='walnut',cornice='walnut',rail='walnut'); wins=[window(g,W['left'],o,'walnut',bars=(1,3),pic='city',em=2.4,far=8.)[0] for o in ow]
    g.box(5.2,.34,1.9,'walnut_boards',0,.17,-3.0,r=.01); g.box(4.4,1.02,.10,'walnut_panel',0,.85,-2.35,r=.006); g.box(4.7,.06,.62,'walnut_gloss',0,1.38,-2.52,r=.010); [g.box(.10,1.02,.55,'walnut',a*2.2,.85,-2.62) for a in (-1,1)]
    office_chair(g,0,-3.15,0.,.34,mat='leather_red',metal='brass_brushed'); bank_lamp(g,1.3,-2.55,1.41,on=1.0); bookpile(g,-1.4,-2.55,1.41,.2,4,3); papers(g,.05,-2.45,1.415,.05,4,seed=2); mic(g,.42,-2.52,1.41); clock(g,0,3.25,-3.97,.24,h=9,m=12,mat='brass_brushed')
    L=Loc(g,(-2.35,0,.35),.35); L.box(1.6,.05,.72,'walnut_gloss',0,.76,0,r=.006); [L.box(.07,.74,.07,'walnut',a*.70,.37,b*.28) for a in (-1,1) for b in (-1,1)]; sheet(g,-2.3,.45,printed([('KIIS','417')],head='MAXKAMAD'),.21,.79,.4)
    [g.box(.05,.95,.05,'walnut',x,.475,1.9) for x in np.arange(-3.9,3.95,.26)]; g.box(8.,.07,.10,'walnut_gloss',0,.98,1.9,r=.012)                                                  # the barrier near the camera gives depth
    for w in wins: q=np.array(w); s.lamp(q+[-4.8,4.6,1.4],q+[.7,-.62,-.25],900,(1.,.86,.64),9,18,r=.2,vol=.9,res=2048,bias=.014)
    s.softbox((2.6,4.,2.6),(0,1.2,-2.),2.8,1.8,6.0,(1.,.94,.84)); s.lamp((2.2,3.9,1.4),(0,1.5,-2.8),60,(1.,.92,.78),18,40,r=.4,vol=0,res=1536,bias=.01)
    s.person('suit','sit',(0,.36,-3.10),0.,seed=61,av='bm2',hair='side',haircol='white',glasses='round',dress=dict(top='plain:black',shirt='plain:white',tie='plain:white',trousers='plain:black')); s.person('suit','calm',(-.55,0,-.45),np.pi-.12,seed=62,av='bm3',hero=True); s.person('police','stand',(2.55,0,-1.5),np.pi+1.1,seed=63); s.person('suit','talk',(-2.0,0,-1.0),np.pi-.7,seed=64,av='bm4',hair='back',haircol='dark',dress=dict(top='twill:navy',trousers='twill:navy'))
    s.cam((2.6,1.62,3.6),(-.10,1.35,-2.),(2.1,1.58,3.0),(-.1,1.35,-2.),fov=41,focus=(0,1.4,-1.8),lens=.010)

def prison(s):   # behind bars: cold light from a high window, one man
    s.air('room_night'); g=s.g; g.bev=.003; ow=dict(side='back',u=.1,y=2.15,w=1.0,h=.55)
    W=walls(g,3.6,3.8,3.1,'lime:grey,charcoal','concrete_floor','concrete_t',op=(ow,),skirt=None,cornice=None); window(g,W['back'],ow,'satin:50-54-54',bars=(6,0),sill=False,glass=False,pic=view('city',3,night=True),em=.5,casing=False); bars(g,-1.8,1.8,1.55,3.1,door=(-.1,.95))
    L=Loc(g,(-1.22,0,-.55)); L.soft(.80,.12,1.95,'canvas:beige',0,.46,0,r=.04,puff=.02); L.soft(.60,.10,.36,'canvas:cream',0,.56,-.72,r=.04,puff=.03); [L.box(.04,.44,.04,'satin:60-64-64',a*.38,.22,b*.92) for a in (-1,1) for b in (-1,1)]; [L.box(.03,.04,1.9,'satin:60-64-64',a*.40,.40,0) for a in (-1,1)]
    s.lamp((.1,4.2,-4.6),(.1,.4,.5),420,(.62,.80,1.),7,13,r=.10,vol=1.3,res=2048,bias=.012); s.softbox((1.9,2.4,3.4),(0,1.2,0),1.4,1.2,3.0,(1.,.80,.56)); s.lamp((1.7,2.6,3.6),(.35,1.35,1.),44,(1.,.80,.56),14,34,r=.2,vol=0,res=1024,bias=.006)
    H=s.person('modern','stand',(.42,0,1.18),.12,seed=7,hero=True,hair='curl',haircol='black',beard='beard',edit=lambda p,i: (reach(p,'R',(-.30,1.30,.30)),reach(p,'L',(.24,1.22,.30)),nod(p,.12))); s.cam((-.55,1.45,3.9),(.22,1.30,.4),(-.25,1.42,3.6),(.25,1.30,.4),fov=36,focus=H,lens=.010); s.look='teal'

def speech(s):   # he speaks, the hall listens: seen from the last rows
    s.air('room_night'); g=s.g; g.bev=.003; walls(g,11.,12.,5.,'wash:brown','carpet_red','paint:60-46-38',skirt='walnut',cornice=None); [curtain(g,-4.6+k*1.02,-4.9,1.08,4.6,.6,mat='velvet:wine',folds=6,depth=.10,seed=k) for k in range(10)]; g.box(10.8,.62,2.6,'walnut_boards',0,.31,-4.6,r=.01)
    L=Loc(g,(0,.62,-3.75)); L.box(.80,1.08,.48,'walnut_panel',0,.54,0,r=.01); L.box(.92,.05,.60,'walnut_gloss',0,1.10,.02,rotX(.20),r=.01); [mic(g,x,-3.62,1.74,0.,.24) for x in (-.12,.12)]
    P=[(-4.0+c*.98+(r%2)*.12,-.9+r*1.05) for r in range(5) for c in range(9)]; [(g.soft(.56,.10,.50,'velvet:red',x,.44,z,r=.04,puff=.02,k=3,n=3),g.soft(.56,.52,.10,'velvet:red',x,.74,z+.27,rotX(.12),r=.04,puff=.02,k=3,n=3),g.box(.05,.62,.46,'walnut',x-.31,.31,z)) for x,z in P]
    s.lamp((-2.6,4.8,2.2),(0,1.9,-3.85),150,(1.,.90,.72),5,12,r=.08,vol=1.2,res=1536,bias=.012)                                                                                  # the spot light
    s.softbox((0,4.8,-2.6),(0,.9,2.2),6.,1.2,1.5,(1.,.80,.58)); s.lamp((-3.5,4.7,-3.2),(.4,1.,2.2),120,(1.,.82,.60),24,60,r=.4,vol=.15,res=1536,bias=.012); s.lamp((3.,4.6,.6),(0,1.9,-3.9),60,(.70,.84,1.),8,20,r=.2,vol=0,res=1024,bias=.01); [s.lamp((x,.8,-5.4),(x*.96,3.4,-4.95),5.,(1.,.62,.36),40,76,r=.2,vol=0,shadow=0) for x in (-3.4,-1.1,1.1,3.4)]
    H=s.person('suit','speech',(0,.62,-4.12),0.,seed=201,av='bm5',hero=True,hair='back',haircol='dark'); [s.person(('suit','modern','khamiis','hijab','suit')[k%5],'sit',(x,-.02,z-.02),np.pi,seed=210+k,ratio=.35) for k,(x,z) in enumerate(P) if (k*7)%11>2]
    s.cam((1.7,1.55,4.75),(-.05,1.72,-3.9),(1.2,1.55,4.15),(-.05,1.72,-3.9),fov=36,focus=H,lens=.014); s.look='amber'

def bank_hall(s):   # the hall of a bank: marble, counter, strong room, sun from high windows
    s.air('room_day'); g=s.g; g.bev=.003; ow=[dict(side='left',u=u,y=1.1,w=1.3,h=2.6) for u in (-2.6,0.,2.6)]
    W=walls(g,9.,9.,4.6,'wash:cream','tile:206-198-184,60-66-66','paint:236-228-210',op=ow,dado='marble_green',dado_h=1.15,skirt='marble_dark'); wins=[window(g,W['left'],o,'paint:60-52-44',bars=(1,3),pic='city',em=1.9,far=8.)[0] for o in ow]
    counter(g,.9,-1.7,5.4,n=4); [g.lathe([[.34,0],[.34,.16],[.25,.24],[.225,3.7],[.30,3.85],[.36,4.0],[.36,4.12]],'marble',(x,0,z),40,cap=False) for x,z in ((-2.3,-3.2),(-2.3,.4),(3.6,-3.2))]; vault(g,1.6,-4.46,0.,0.,.95); clock(g,-.6,3.2,-4.48,.32,h=8,m=52,mat='brass_brushed')
    [(pendant(g,x,-1.7,4.6,1.5,.20,'brass_brushed'),s.lamp((x,3.05,-1.7),(x,0,-1.7),16,(1.,.80,.52),36,66,r=.12,vol=.4,res=1024,bias=.01)) for x in (-1.,1.,3.)]
    for w in wins[1:]: q=np.array(w); s.lamp(q+[-4.6,5.0,1.4],q+[.6,-.6,-.2],1150,(1.,.86,.64),9,17,r=.24,vol=.9,res=2048,bias=.014)
    s.softbox((2.5,4.2,3.6),(0,1.2,-1.),3.,1.6,4.4,(1.,.95,.86)); H=s.person('suit','stand',(-.35,0,.1),np.pi-.25,seed=51,av='bm5',hair='back',haircol='dark',dress=dict(top='pinstripe:navy',trousers='pinstripe:navy')); s.person('officer','stand',(3.55,0,-.3),-1.9,seed=52); s.person('suit','calm',(1.55,.0,-2.35),0.,seed=53,av='bm2',glasses='round',dress=dict(top='twill:charcoal'))
    s.cam((-1.0,1.55,3.9),(.55,1.55,-2.),(-.55,1.52,3.1),(.62,1.55,-2.),fov=42,focus=H,lens=.012)

def archive(s):   # deep in an archive: somebody looks for one box
    s.air('room_night'); g=s.g; g.bev=.002; walls(g,5.2,15.,2.75,'wash:grey','concrete_floor','tile_ceil',skirt='paint:70-76-76',cornice=None); [rack(g,sg*1.78,3.0-k*2.1,-sg*np.pi/2,w=2.0,h=2.35,d=.52,seed=k*2+(sg>0)) for k in range(5) for sg in (-1,1)]
    T=[tube_light(g,0,2.6-k*2.9,2.75,1.25,np.pi/2,on=2.6) for k in range(4)]; [s.lamp((x,2.62,z),(x,0,z),5.2,(.88,1.,.97),50,80,r=.30,vol=.35,res=1024,bias=.010) for x,_,z in T]; cardboard(g,.62,1.35,.2); cardboard(g,.95,.65,-.3,files=False,seed=3)
    s.lamp((-1.3,2.4,3.0),(-.4,1.45,.1),30,(1.,.88,.70),16,36,r=.3,vol=0,res=1024,bias=.008); H=s.person('hijab','stand',(-.42,0,.15),.75,seed=31,av='fa6',dress=dict(top='plain:teal',scarf='linen:cream',skirt='plain:charcoal',trousers='plain:charcoal')); s.cam((.35,1.48,4.7),(-.12,1.32,-1.),(.22,1.46,3.9),(-.12,1.32,-1.),fov=36,focus=H,lens=.016); s.look='teal'

def control_room(s):   # a night watch before the radar
    s.air('room_night'); g=s.g; g.bev=.003; walls(g,7.,6.,2.9,'paint:58-74-74','tile_grey','tile_ceil',dado='paint:40-52-54',dado_h=1.1,skirt='plastic:black',cornice=None,rail='steel_brushed'); [console(g,-1.75+k*1.62,-1.55,1.55,0.,seed=k,screens=2 if k!=1 else 1,em=1.7) for k in range(3)]
    L=Loc(g,(0,2.02,-2.96)); L.box(3.3,1.45,.04,'plastic:black',r=.01); L.picture(3.15,1.34,picmat(g,wallmap((25,-12,65,20)),em=.55,rough=.3),(0,0,.024)); [clock(g,-2.35,2.35-.42*k,-2.95,.15,h=[9,14,18][k],m=20,mat='plastic:black') for k in range(3)]
    [s.lamp((x,1.15,-1.2),(x*.9,1.3,.4),2.4,(.42,1.,.62),40,75,r=.12,vol=.3,res=768,bias=.01) for x in (-1.75,-.13,1.5)]; s.softbox((0,2.7,-1.2),(0,.7,-1.4),3.6,.5,2.6,(.7,.9,1.)); s.softbox((2.8,2.3,2.4),(0,1.,-.6),1.2,1.2,3.4,(1.,.72,.45)); s.lamp((2.4,2.5,2.2),(-.1,1.2,-.4),32,(1.,.74,.46),16,38,r=.25,vol=0,res=1024,bias=.008)
    office_chair(g,-.13,-.62,np.pi,high=False); H=s.person('officer','sit',(-.13,0,-.58),np.pi,seed=61,hat='',hair='short',dress=dict(top='twill:navy',trousers='twill:navy',small='twill:navy')); s.person('officer','stand',(1.35,0,-.35),np.pi+.5,seed=62,av='po1',hat='',dress=dict(top='plain:sky',trousers='twill:navy',small='twill:navy')); s.cam((-1.7,1.55,2.3),(.12,1.28,-1.5),(-1.35,1.5,1.9),(.12,1.28,-1.5),fov=42,focus=H,lens=.012); s.look='teal'

def sultan_hall(s):   # the hall of a sultan six hundred years ago, sun through carved screens
    s.air('room_day'); g=s.g; g.bev=.003; ow=[dict(side='left',u=u,y=1.15,w=1.35,h=2.1) for u in (-2.4,0.,2.4)]; W=walls(g,9.,9.,4.5,'lime:cream','tile_cross','teak_boards',op=ow,dado='tile_star',dado_h=1.0,skirt='wash:stone',cornice='wash:stone',rail='wash:stone'); L=W['left']; L.picture(9,6,picmat(g,view('sea',5),em=2.0),(ow[1]['u'],2.5,-3.2))
    for o in ow: lattice(g,L,o); q=L.at((o['u'],2.2,0)); s.lamp(q+np.array([-4.4,4.4,1.7]),q+np.array([.8,-.8,-.3]),1000,(1.,.84,.60),8,16,r=.05,vol=.9,res=2048,bias=.010)
    arcade(g,-4.3,4.3,-2.3,5,3.45); [g.box(9.,.18,.16,'teak',0,4.40,z) for z in np.arange(-1.6,4.4,1.1)]; g.box(3.4,.30,1.9,'marble',0,.15,-3.35,r=.02); g.box(2.2,.34,.95,'teak_gloss',0,.47,-3.6,r=.02); g.soft(2.1,.16,.9,'velvet:wine',0,.70,-3.6,r=.06,puff=.03); [cushion2(g,x,1.0,-3.95,mt,.46,rotX(-.25)) for x,mt in ((-.7,'velvet:mustard'),(0,'velvet:green'),(.7,'velvet:mustard'))]
    rug(g,0,-.4,2.3,3.6); [rug(g,a*2.6,.2,1.7,2.8,mat='carpet_blue') for a in (-1,1)]; [(lantern(g,x,3.0,.2,2.6),g.tube([(x,3.6,.2),(x,4.4,.2)],.008,'brass_brushed',6),s.glow_((x,3.1,.2),1.8)) for x in (-1.5,1.5)]; jar(g,3.5,-3.4,1.1); jar(g,-3.5,-3.5,.9)
    s.softbox((2.6,4.1,3.6),(0,1.1,-2.4),2.6,1.6,4.4,(1.,.90,.74)); s.lamp((2.2,3.8,.8),(0,1.3,-3.2),46,(1.,.88,.70),16,36,r=.3,vol=0,res=1024,bias=.01)
    s.person('robe','sit',(0,.33,-3.52),0.,seed=71,hat='turban',beard='beard',over=('cloak','sash'),dress=dict(top='linen:cream',skirt='linen:cream',sash='stripe:mustard,wine',hat='linen:white',over='velvet:green')); s.person('robe','talk',(-.25,0,-.75),np.pi+.12,seed=72,hero=True,over=('shawl',)); [s.person('robe','stand',(x,0,z),a,seed=73+k) for k,(x,z,a) in enumerate(((-1.75,-2.0,1.2),(-2.45,-1.1,1.4),(1.8,-1.9,-1.2),(2.5,-.9,-1.5)))]
    s.cam((1.15,1.62,4.05),(-.10,1.42,-2.9),(.75,1.58,3.2),(-.10,1.42,-2.9),fov=42,focus=(0,1.3,-2.6),lens=.012); s.look='amber'

def airport_hall(s):   # a waiting hall of the seventies, a man before the board
    s.air('room_day'); g=s.g; g.bev=.003; walls(g,9.,8.,3.6,'wash:cream','terrazzo','tile_ceil',skirt='walnut',cornice=None)
    L=Loc(g,(-1.2,2.35,-3.96)); L.box(2.5,1.45,.06,'plastic:black',r=.01); L.picture(2.4,1.36,picmat(g,flapboard([('214','CADDIS','14:50'),('117','NAYROOBI','15:20'),('042','JABBUUTI','16:05'),('321','CADAN','16:40')],head='BIXITAAN'),em=.9),(0,0,.034)); seatrow(g,1.9,-1.6,4); seatrow(g,-3.0,-1.2,3); counter(g,-1.2,-2.4,3.0,n=2,mat='teak_panel',top='gloss:cream',glass=False)
    s.softbox((2,3.3,2.5),(0,1,-1),3.,2.,3.,(1.,.95,.88)); s.lamp((3.,3.3,2.4),(-.4,.8,-1.6),60,(1.,.9,.75),24,50,r=.5,vol=0,res=1536,bias=.01); H=s.person('suit','stand',(-.9,0,-.9),np.pi+.2,seed=3,av='bm5',hair='back',haircol='dark',dress=dict(top='twill:black',trousers='twill:black')); s.cam((1.6,1.6,3.6),(-.3,1.35,-2.),(1.2,1.55,3.1),(-.3,1.35,-2.),fov=42,focus=H,lens=.01); s.look='seventies'

# ------------------------------------------------------------------------------------------------ streets and land
def night_street(s):   # rain has fallen, shops still shine, a taxi waits
    s.air('night',volDen=.004); g=s.g; g.bev=.004; g.quad((-30,0,20),(30,0,20),(30,0,-70),(-30,0,-70),'asphalt_wet')
    for sg in (-1,1): g.box(3.2,.15,90,'tile_grey',sg*6.0,.075,-30,r=.02); g.box(.18,.16,90,'concrete_t',sg*4.35,.08,-30,r=.02)
    [facade(g,7.6*sg,-3-k*7.2,sg,seed=k+10*(sg>0),shop=True,lit=.45) for sg in (-1,1) for k in range(7)]; s.streetlamps([(a*4.7,z) for z in (-2,-17,-33) for a in (-1,1)],5.4,.15,i=26.)
    s.thing(car(s.M,'taxi','gloss:206-160-40',True),(2.35,0,-6.2),.04); s.thing(car(s.M,'wagon70','gloss:60-86-104'),(-3.1,0,-12.5),np.pi); [s.lamp((2.35+a*.55,.64,-4.0),(2.35+a*.6,.0,1.5),46,(1.,.90,.70),12,30,r=.05,vol=.5,res=512,bias=.02,shadow=0) for a in (-1,1)]
    H=s.person('suit','stand',(-.25,0,.15),.55,seed=11,av='mm3',hair='short',haircol='black',hat='',dress=dict(top='tweed:camel,brown,cream',shirt='plain:white',trousers='twill:charcoal',tie='plain:wine')); s.person('hijab','walk',(5.6,.15,-3.4),-2.9,seed=5); s.person('modern','stand',(5.9,.15,-8.6),-1.2,seed=9); s.person('macawiis','stand',(-5.7,.15,-7.),1.3,seed=12)
    s.lamp((-1.6,3.4,2.2),(-.25,1.35,.1),26,(1.,.80,.56),18,40,r=.3,vol=0,res=1024,bias=.008); s.lamp((2.2,2.9,-2.4),(-.25,1.45,.1),30,(.55,.75,1.),14,34,r=.2,vol=0,res=1024,bias=.008); s.cam((-1.15,1.35,4.6),(.35,1.25,-5),(-.75,1.32,3.7),(.35,1.25,-5),fov=38,focus=H,lens=.018)

def car_night(s):   # two men in a car, the city slides by
    s.air('night',volDen=.002); g=s.g; s.thing(car(s.M,'sedan70','gloss:150-120-70',seat='leather:120-44-30')); g.quad((-14,0,30),(14,0,30),(14,0,-60),(-14,0,-60),'asphalt_wet'); r=np.random.default_rng(5)
    [s.M.add(f'bl{k}',(.2,.2,.2),.5,.04,em=c,type=9) for k,c in enumerate(((3.4,1.9,.6),(3.2,.5,.25),(.5,1.6,2.8),(2.6,2.5,2.1),(.4,2.2,1.0)))]; G=Geo(s.M); [G.box(r.uniform(.25,1.1),r.uniform(.25,.8),.05,f'bl{int(r.integers(5))}',r.uniform(3.5,9)*sg,r.uniform(1.5,7),-r.uniform(4,70)) for sg in (-1,1) for _ in range(26)]; Q=G.pack(); s.move(lambda i: put(Q,(0,0,-7.+i*.085)))   # the car stands, the lights move
    s.lamp((.0,2.6,4.2),(.1,1.0,.0),24,(.72,.86,1.),12,30,r=.4,vol=0,res=1024,bias=.006); s.lamp((1.7,1.35,2.6),(.3,1.05,-.1),7.,(1.,.72,.42),18,44,r=.2,vol=0,res=1024,bias=.006); s.softbox((0,1.95,3.),(0,1.05,0),1.6,.5,1.5,(.8,.9,1.)); s.softbox((-2.2,1.3,.2),(0,1.,0),.6,.9,1.2,(1.,.62,.32))
    wheel=lambda p,i: [reach(p,sd,(x,.91,.43)) for sd,x in (('R',-.14),('L',.14))]; s.person('suit','sit',(.36,-.105,-.02),0.,seed=101,av='bm2',hair='side',haircol='dark',scale=.95,edit=wheel,dress=dict(top='corduroy:rust',shirt='plain:cream',tie='plain:brown')); s.person('suit','sit',(-.36,-.105,-.02),.35,seed=102,av='bm5',hair='wave',haircol='black',stache='chevron',scale=.95,dress=dict(top='tweed:olive,brown,camel',shirt='check:cream,rust'))
    s.cam((-.28,1.33,3.25),(.02,1.03,.0),(.05,1.33,3.15),(.02,1.03,.0),fov=33,focus=3.1,lens=.010); s.look='bluenight'

def airfield(s):   # a jet waits in the rain, somebody brings a case
    s.air('night',volDen=.004); g=s.g; g.quad((-300,0,300),(300,0,300),(300,0,-300),(-300,0,-300),'asphalt_wet'); [(CL.lamp(g,x,-40,(0,2.),8.5,0.),s.lamp((x,8.2,-37.6),(x*.7,0,-16),150,(1.,.80,.55),inn=30,out=66,shadow=0)) for x in (-30,-10,10,30)]; s.thing(jet(s.M,'tri',40,lit=True,gear=True,stairs=1.),(6,4.32,-21),-2.2); s.thing(car(s.M,'sedan70','gloss:30-34-40',True),(-5.4,0,-8.6),.55)
    s.lamp((-4.7,.7,-6.4),(-1.8,0,2.),60,(1.,.90,.70),12,32,r=.05,vol=.8,res=512,bias=.02,shadow=0); s.lamp((-14,9,6),(0,1.5,-10),300,(.80,.90,1.),inn=16,out=38,vol=.25,res=2048,bias=.03); s.lamp((1.8,3.,.6),(-1.5,1.2,-3.2),30,(1.,.82,.60),16,36,r=.3,vol=0,res=1024,bias=.01); s.rain((-9,9,-.1,8,-12,3.4),900,8.)
    e,p=carry(suitcase(s.M,.50,.44,.30,'canvas:camel')); H=s.person('suit','walk',(-1.5,0,-3.2),2.35,seed=12,av='bm3',hat='homburg',edit=e,props=p,dress=dict(top='twill:beige',trousers='twill:charcoal')); s.person('police','stand',(-3.9,0,-6.2),.7,seed=15); s.cam((-6.6,1.65,4.6),(.4,2.5,-8),(-5.5,1.55,3.9),(.8,2.5,-8),fov=42,focus=H,lens=.016); s.look='bluenight'

def wood(s):   # soldiers search a wood in the fog
    s.air('overcast',haze=2.6,ev=1.45); g=s.g; y=ground(g,'forest_t',hills=5,seed=8,flat=(0,0,5),bumps=.10); r=s.rng; P=[]; f=lambda x,z: (x,float(y(x,z)),z)
    while len(P)<42:
        x,z=r.uniform(-30,34),r.uniform(-52,3)
        if (abs(x-.5)>3.2 or z<-13) and all((x-a)**2+(z-b)**2>7 for a,b in P): P.append((x,z)); d=np.hypot(x+1,z-6); fir(g,x,z,r.uniform(11,19),f(x,z)[1],len(P),1. if d<13 else .5 if d<26 else .2)   # single needles only near the camera
    [fern(g,x,z,sz,f(x,z)[1],k) for k,(x,z,sz) in enumerate(((-1.5,2.9,.7),(2.3,2.2,.8),(-2.9,.6,.8),(3.4,-1.,.7),(-3.6,-3.,.8),(1.9,3.4,.5),(4.2,-4.,.8)))]; litter(g,r,40,(-6,6,-12,4),y); tufts(g,r,60,(-6,6,-9,4),(.08,.22),y,False); rocks(g,r,[f(-2.3,1.6),f(3.0,.4)],(.15,.3))
    [s.person('soldier_old','walk',f(x,z),a,seed=k) for k,(x,z,a) in enumerate(((.1,-1.2,.1),(-2.0,-4.2,.0),(2.4,-4.8,-.1),(.6,-9.,.1),(-3.6,-8.5,.0)))]; s.cam((-1.2,1.5,6.4),(.5,1.5,-4),(-.7,1.45,5.6),(.6,1.5,-4),fov=36,focus=7.5,lens=.012); s.look='teal'

def camp_dusk(s):   # nomads at sunset: mat houses, camels, a fire
    s.air('dusk',sun=(-.72,.16,.10)); g=s.g; y=ground(g,'sand2',hills=6,seed=14,bumps=.05); mountains(g,'rock',-150,h=26); f=lambda x,z:(x,float(y(x,z)),z); hut(g,2.9,-3.4,'aqal',1.,f(2.9,-3.4)[1],-.5,3); hut(g,-5.8,-8.5,'aqal',1.,f(-5.8,-8.5)[1],.4,4)
    [tree(g,x,z,'acacia',h,f(x,z)[1],k,n) for k,(x,z,h,n) in enumerate(((6.8,-7.5,6.4,.9),(-10,-15,7,.5),(15,-24,7,.35)))]; tufts(g,s.rng,170,(-9,9,-9,4),(.10,.30),y,keep=((0,0,1.6),)); rocks(g,s.rng,[f(-2.6,1.9),f(3.4,1.0),f(-3.4,.6)],(.10,.24)); [s.thing(animal(s.M,'camel'),f(x,z),a) for x,z,a in ((-3.6,-4.4,1.9),(-5.4,-5.2,1.5))]
    s.campfire(0,0,.8,f(0,0)[1],7.); s.person('macawiis','crouch',f(-1.05,-.25),1.25,seed=91,hair='short',beard='beard'); s.person('jilbab','stand',f(1.45,-1.0),-1.0,seed=92); s.person('khamiis','crouch',f(1.0,.25),-1.35,seed=93,hero=True,hat='kufi'); s.cam((-1.9,1.35,5.2),(.35,1.05,-1.2),(-1.4,1.30,4.6),(.35,1.05,-1.2),fov=39,focus=4.9,lens=.012); s.look='amber'

def desert_aqal(s):   # nomads by day: mat houses, camels, goats, dunes and far mountains
    s.air('desert'); y=ground(s.g,'sand',hills=7,seed=4); mountains(s.g,'rock',-170,h=30); f=lambda x,z:(x,float(y(x,z)),z); [hut(s.g,x,z,'aqal',1.,f(x,z)[1],ry,k) for k,(x,z,ry) in enumerate(((-5,-6,.6),(2,-10,-.2),(8,-7,-.7)))]; [tree(s.g,x,z,'acacia',6.5,f(x,z)[1],k) for k,(x,z) in enumerate(((-11,-14),(13,-18),(5,-26)))]; tufts(s.g,s.rng,160,(-12,12,-10,7),(.10,.30),y)
    [s.thing(animal(s.M,'camel',load='pack' if k==1 else None),f(x,z),a) for k,(x,z,a) in enumerate(((5.2,0,-1.2),(7.6,-2.4,-1.5)))]; [s.thing(animal(s.M,'goat'),f(x,z),a) for x,z,a in ((-3.2,.6,1.3),(-2.4,-.2,1.6),(-1.6,.8,1.1))]; s.person('jilbab','stand',f(.2,-.6),1.0); s.person('macawiis','talk',f(2.6,.6),-.6,hero=True); s.person('khamiis','stand',f(3.5,-.1),-1.0); s.cam((-4,2.1,12),(0,1.4,-5),(-2.5,2.0,11),(.5,1.4,-5),fov=36,focus=(1,1.4,1),lens=.016)

def coral_street(s):   # an old coast town at noon: market stands, palms, he goes away from us
    s.air('noon',sun=(-.35,.62,.70)); g=s.g; ground(g,'sand2',flat=(0,0,60)); street(g,'coral',6.5,4,-62,seed=3); [stall(g,x,z,a,k,kind=kd) for k,(x,z,a,kd) in enumerate(((-2.6,-6,1.3,'cloth'),(2.6,-10,-1.35,'fruit'),(-2.6,-14,1.4,'pots')))]; [tree(g,x,z,'palm',7,seed=k,near=.7) for k,(x,z) in enumerate(((-3,-18),(2.9,-24)))]; [jar(g,x,z,h) for x,z,h in ((-2.5,1.0,.6),(-2.1,.6,.45))]; sacks(g,2.4,.6,5,0,2)
    s.cam((.6,1.75,7.5),(0,1.9,-6),(.3,1.7,5.5),(0,1.9,-8),fov=38,focus=6.5,lens=.02); s.person('robe','walk',(-.3,0,0.2),np.pi-.1,hero=True); s.crowd(16,(-2.4,2.4,-30,-3),(('robe',.5),('jilbab',.3),('khamiis',.2)),keep=((-.3,0,2.),))

def lantern_alley(s):   # a man walks home with a lantern
    s.air('night',sun=(.30,.70,.35)); ground(s.g,'sand2',flat=(0,0,60)); street(s.g,'coral',4.2,5,-40,seed=21,floors=(1,2),lit=.12); e,p=hold(held_lantern(s.M)); H=s.person('robe','walk',(.15,0,-1.2),.12,hero=True,over=(),edit=e,props=p); s.carried(H,(-.42,.72,.12),4.5); s.cam((.9,1.5,4.6),(0,1.35,-2.),(.7,1.45,4.2),(0,1.35,-2.),fov=36,focus=H); s.person('khamiis','stand',(-1.5,0,-7),.6)

def euro_dusk(s):   # a European street in 1912 at dusk
    s.air('dusk'); s.g.quad((-60,0,60),(60,0,60),(60,0,-120),(-60,0,-120),'cobble_wet'); street(s.g,'europe',8,3,-70,seed=8,floors=(2,4),lit=.35); s.streetlamps([(a*3.1,z) for z in (0,-12,-25) for a in (-1,1)],3.8); s.thing(car(s.M,'1912'),(1.6,0,-8),.1); H=s.person('man1912','stand',(0,0,.4),.4,hero=True); s.lamp((-1.8,2.6,2.8),(0,1.4,.4),16,(1.,.80,.56),16,38,r=.3,vol=0,res=1024,bias=.008); s.cam((-1.5,1.7,6),(.3,1.8,-6),(-1.2,1.65,4.8),(.3,1.8,-7),fov=38,focus=H,lens=.016); s.crowd(8,(-3,3,-24,-4),(('man1912',.6),('woman1912',.4)))

def soldiers(s):   # soldiers of the world wars under a storm sky, smoke far away
    s.air('storm',ev=1.9); y=ground(s.g,'earth',hills=3,seed=6,bumps=.12); f=lambda x,z:(x,float(y(x,z)),z); [tree(s.g,x,z,'dead',7,f(x,z)[1],k) for k,(x,z) in enumerate(((-8,-9),(9,-14),(-15,-24)))]; tufts(s.g,s.rng,120,(-8,8,-8,4),(.10,.35),y); s.thing(car(s.M,'truck','carg'),(4.5,0,-7),-.5); H=s.person('soldier_old','stand',f(.1,.6),.1,hero=True); s.crowd(12,(-7,8,-18,-3),(('soldier_old',1.),),(('stand',.6),('walk',.4)),face=.3,y=y); s.puffs.append(lambda i: smoke(i,(12,1,-22),(-1.6,1.2,.2),12,8,1.2,6.,.6,(.05,.05,.05)))
    s.lamp((-2.4,3.,4.),(.1,1.4,.6),22,(1.,.92,.80),16,38,r=.4,vol=0,res=1024,bias=.008); s.cam((-2.2,1.5,6.2),(.6,1.4,-3),(-1.8,1.45,5.3),(.6,1.4,-4),fov=36,focus=H,lens=.016); s.look='teal'

def caravan(s):   # loaded camels in the dunes, the men stand against the low sun
    s.air('desert',sun=(.50,.20,-.84),haze=1.3); y=ground(s.g,'sand',size=420,hills=13,seed=11,flat=(0,0,9)); mountains(s.g,'rock',-190,h=26,seed=6); f=lambda x,z:(x,float(y(x,z)),z); [s.thing(animal(s.M,'camel',load=l),f(x,z),a) for x,z,a,l in ((-1.8,-3.2,1.5,'pack'),(2.4,-4.6,1.7,'pack'),(6.6,-6.4,1.6,'saddle'),(10.8,-9,1.75,'pack'),(15.5,-12.5,1.8,'pack'))]
    s.person('robe','stand',f(-.4,-1.6),.9,hero=True,over=()); s.person('macawiis','talk',f(1.0,-1.9),-1.2); s.person('robe','walk',f(5.0,-4.4),1.6); s.cam((-6.5,1.35,5.2),(1.6,1.75,-3.6),(-5.3,1.3,4.9),(2.2,1.75,-3.8),fov=38,focus=(-.4,1.5,-1.6),lens=.016)

def portrait_gold(s):   # a face near the camera, soft background
    s.air('gold'); ground(s.g,'sand2',size=120,flat=(0,0,60),y=.05); [house(s.g,x,-22-abs(x)*.4,7.5,7,1+k%2,'coral',0,k) for k,x in enumerate((-19,-11,-3,5,13,21))]; H=s.person('robe','calm',(0,.05,0),.35,hero=True,hat='turban',beard='beard',over=()); s.cam((.75,1.62,1.75),(0,1.60,0),(.55,1.60,1.62),(0,1.60,0),fov=30,focus=H,lens=.02); s.face(H,1.); s.soft=3.4

# ------------------------------------------------------------------------------------------------ the sea
def harbour_1331(s):   # a sandy harbour seven hundred years ago: ships, palms, white coral houses, traders
    s.air('gold',sun=(-.62,.42,.66)); g=s.g; s.sea(calm=.07,color=(.018,.050,.056)); y=ground(g,'sand',size=300,y=.75,shore=-6,sea='back',bumps=.05); f=lambda x,z:(x,float(y(x,z)),z); [s.thing(dhow(s.M,L,furled=k),(x,-.05,z),a) for L,k,x,z,a in ((16,True,-6.5,-14,.25),(13,False,13,-38,-.4),(18,True,17,-19,2.9),(12,False,-26,-60,.2))]; [house(g,x,z,w,7,fl,'coral',ry,k,f(x,z)[1]) for k,(x,z,w,fl,ry) in enumerate(((11.5,-3.5,7.5,2,-.5),(18.5,0.,7.5,3,-.7),(25,5,8,2,-.8)))]
    [tree(g,x,z,'palm',h,f(x,z)[1],k,n) for k,(x,z,h,n) in enumerate(((5.8,-4.2,6.6,1.),(-4.8,-1.8,7.4,1.),(12.5,3.2,7.,.8)))]; [CL.barrel(g,x,z,f(x,z)[1]) for x,z in ((2.1,.2),(2.65,-.1))]; sacks(g,1.75,1.4,6,f(1.75,1.4)[1],2); [jar(g,x,z,h,f(x,z)[1]) for x,z,h in ((2.9,1.0,.62),(3.35,.7,.5),(-2.3,2.4,.55))]; basket(g,-1.85,2.7,.30,.28,f(-1.85,2.7)[1]); tufts(g,s.rng,90,(-9,9,-3,4),(.08,.22),y,keep=((0,0,1.2),))
    s.cam((-1.35,2.37,5.6),(.55,2.17,-3.),(-.85,2.33,4.8),(.6,2.17,-3.),fov=38,focus=5.2,lens=.012); s.person('robe','stand',f(-.25,.2),.5,seed=81,hero=True,hat='turban',beard='beard',over=('shawl',)); s.person('robe','talk',f(1.0,-.5),-1.0,seed=82,hat='turban'); s.crowd(9,(2.5,9,-4.5,-1.),(('robe',.75),('jilbab',.25)),y=y); s.look='dust'

def beach(s):   # he is received where the boats land: foam, wet sand, a ship that mirrors in the water
    s.air('noon',sun=(-.40,.50,.76)); g=s.g; s.sea(calm=.06,color=(.014,.062,.072)); y=ground(g,'sand2',size=320,flat=(0,-20,70),y=.7,bumps=.03,shore=2.6,seed=5); f=lambda x,z:(x,float(y(x,z)),z); town(g,'coral',30,-30,95,-15,-70,9,(1,3),y=y,keep=((2,-8,9),)); [tree(g,x,z,'palm',8.5,f(x,z)[1],k,.7) for k,(x,z) in enumerate(((9,-10),(12.5,-12),(24,-9),(-5,-14)))]
    [s.thing(dhow(s.M,L,furled=fl),(x,-.05,z),a,roll=r_) for L,x,z,a,r_,fl in ((12,9,9.5,2.8,.04,True),(15,30,22,2.6,0,False),(13,52,17,.4,0,False))]; s.cam((-7.0,2.1,-1.2),(3.2,1.45,.6),(-5.6,2.0,-1.1),(3.4,1.45,.6),fov=40,focus=(.3,2,-1.7),lens=.016)
    s.person('robe','stand',f(-.55,-1.5),1.75,hero=True,hat='turban',over=()); s.person('king','talk',f(1.25,-2.0),-1.50,seed=8); s.crowd(20,(3.0,13,-8.5,.2),(('robe',.35),('khamiis',.25),('macawiis',.2),('jilbab',.2)),face=(-.5,-1.6),y=y); s.thing(animal(s.M,'camel',load='pack'),f(5.2,-6.6),-1.1)

def dhow_gold(s):   # a dhow sails into the low sun (sun in front of us: glow and dark shapes)
    s.air('gold',sun=(-.62,.15,-.77)); s.sea(calm=.10); P=s.rocking(dhow(s.M,17),(0,0,0),.15,speed=(.6,0,0)); s.aboard(P,[s.person('robe','stand',(4.6,1.45,.9),1.2,hero=True)]+[s.person('robe','stand',(x,1.3,z),1.2) for x,z in ((2.2,1.1),(-1.2,1.2),(3.2,-.7))]); s.cam((17,3.2,15),(1.,3.6,0),(14.5,2.9,14),(1.6,3.4,0),fov=36,focus=(2,3,0))

def aerial_town(s):   # a harbour town seen from the air
    s.air('gold'); s.sea(calm=.10); y=ground(s.g,'sand2',size=420,hills=6,flat=(0,-90,95),y=1.1,bumps=.05,shore=-24); town(s.g,'coral',70,-85,85,-34,-150,3,(1,3),y=y); [tree(s.g,x,z,'palm',9,float(y(x,z)),k,.3) for k,(x,z) in enumerate(((-30,-30),(-12,-31),(6,-29),(9,-32),(28,-30),(44,-33)))]; [s.thing(dhow(s.M,14),(x,0,z),a) for x,z,a in ((-22,8,.3),(12,18,-.4),(34,6,2.9))]; s.cam((-8,26,62),(0,2,-40),(-4,23,54),(0,2,-42),fov=36,focus=80,lens=.05)

def steamer_dusk(s):   # a great steamer at sea when the lamps are lit
    s.air('dusk',sun=(.55,.10,-.83)); s.lit_windows(.9); CL.ship(s.g,lit=.8); s.sea(calm=.16); s.box_=((0,15,0),150.); s.puffs.append(lambda i: funnelsmoke(i,wind=(-9,1.6,-2),lit=(.10,.075,.07),dens=.34)); s.cam((108,7,92),(20,17,0),(96,6.5,86),(24,17,0),fov=38,focus=110.,lens=.04)

def open_boat(s):   # eight people in an open boat, only stars and one lantern
    s.air('night',sun=(.35,.55,.60)); s.sea(calm=.11,scale=1.5)
    def boat(M): g=Geo(M); CL.openboat(g,(0,.42,0),9.2,0.); lantern(g,-3.9,1.0,0,1.5); return g.pack()
    P=s.rocking(boat(s.M),(0,0,0),.18,roll=.05,heave=.10); s.aboard(P,[s.person('man1912','sit_think',(.5,.26,.45),.2,hero=True)]+[s.person(r,'sit',(x,.26,z),a) for r,x,z,a in (('woman1912',-.7,.4,.5),('man1912',-1.9,.5,.9),('woman1912',1.7,.35,-.5),('man1912',-.7,-.55,.6),('man1912',.5,-.6,-.2),('man1912',1.7,-.55,-.7),('woman1912',-1.9,-.5,.6))])
    s.lamp((-3.4,1.9,2.4),(-1.2,.9,.2),9,(1.,.66,.34),vol=.2); s.lamp((1.5,2.2,4.),(.6,1.2,.4),9,(.62,.80,1.),vol=0); s.cam((-3.0,1.9,8.6),(-.2,.65,0),(-2.4,1.75,7.8),(-.1,.65,0),fov=37,focus=(0,1,0))

# ------------------------------------------------------------------------------------------------ near things: hands, papers, money
def ransom(s):   # money and packs under one lamp
    s.air('room_night'); g=s.g; g.bev=.002; walls(g,5.,5.,2.9,'paint:104-116-110','tile_grey','tile_ceil',dado='paint:58-72-68',dado_h=1.2,skirt='plastic:black',cornice=None); g.box(2.3,.045,1.0,'walnut_gloss',0,.74,-.4,r=.006); [g.box(.05,.72,.05,'satin:70-74-74',a*1.08,.36,-.4+b*.43) for a in (-1,1) for b in (-1,1)]
    money(g,-.40,-.30,.7625,.10,4,3,7,1); money(g,.24,-.10,.7625,-.25,2,1,4,4); attache(g,.62,-.42,.7625,-.35,1.75); money(g,.60,-.42,.785,-.35,2,3,3,7,messy=0); [parapack(g,-.98+.62*k,-1.50,.62,.10*(-1)**k,strap='canvas:beige') for k in range(4)]; g.box(2.9,.05,.60,'pine',0,.595,-1.50,r=.006); [g.box(.05,.57,.05,'pine',a*1.35,.285,-1.50+b*.24) for a in (-1,1) for b in (-1,1)]
    b=pendant(g,0,-.4,2.9,1.05,.24,'gloss:44-60-56'); s.lamp(b,(0,.7,-.6),2.6,(1.,.84,.60),44,74,r=.10,vol=.9,res=1536,bias=.006); s.glow_(b,.35,(1.,.84,.6)); s.softbox((-2.,2.2,1.8),(0,.7,-1.),1.2,1.2,2.0,(.7,.85,1.)); s.lamp((1.9,2.5,.9),(0,.8,-1.5),13.,(.80,.90,1.),20,44,r=.3,vol=0,res=1024,bias=.008); s.cam((-.62,1.50,.98),(.0,.80,-.75),(-.36,1.43,.84),(.03,.80,-.75),fov=43,focus=1.55,lens=.007); s.look='teal'

def evidence(s):   # the desk of an investigator from near: file, note, tape machine
    s.air('room_night'); g=s.g; g.bev=.002; desk(g,0,0,w=1.8,d=.9,mat='walnut_gloss',pad='leather_green'); sheet(g,-.05,.08,written(['Berri','saacadda 5'],620,400,size=84,bold=1.8),.16,.765,.12); sheet(g,-.36,.00,printed([('MAGAC','lama yaqaan'),('TAARIIKH','24.11.1971')],head='FAYL 305',stamp='FURAN'),.22,.763,-.2); taperec(g,.48,-.12,.76,-.3); mic(g,.18,-.22,.76,.2); telephone(g,-.72,-.15,.76,.4); mug(g,.16,.22,.76); bank_lamp(g,-.12,-.30,.76,.0,on=.8)
    s.lamp((-.12,1.05,-.17),(-.1,.76,.1),.42,(1.,.80,.50),50,82,r=.06,vol=.2,res=1024,bias=.004)                  # a lamp 30 cm over the paper: a small number is enough
    s.softbox((1.5,2.,1.4),(0,.8,0),1.,1.,2.2,(.75,.86,1.)); s.cam((.28,1.28,.62),(-.08,.78,.02),(.18,1.22,.55),(-.08,.78,.02),fov=40,focus=.75,lens=.006); s.look='seventies'

# ------------------------------------------------------------------------------------------------ nowhere
def void(s):   # men in rings of light, black round them: for "one of them", "many", "nobody knew who"
    s.air('void'); g=s.g; g.quad((-60,0,40),(60,0,40),(60,0,-80),(-60,0,-80),'satin:92-94-98')
    for k in range(9): x=-7.+k*1.75; h=k==5; s.person('suit','stand',(x,0,-3.),1.25,seed=100+k,ratio=.6,dress=dict(top='plain:red' if h else 'plain:black',trousers='plain:black')); s.lamp((x+1.1,5.4,-3.9),(x-.10,0,-2.9),520 if h else 430,(1.,.86,.72) if h else (.86,.95,1.),7,9.5,r=.03,vol=.7,res=768,bias=.012)
    s.cam((-5.2,1.45,5.4),(.8,1.15,-3.),(-3.6,1.40,5.0),(1.2,1.15,-3.),fov=34,focus=(1.75,1.3,-3.),lens=.012); s.look='teal'

# ------------------------------------------------------------------------------------------------ the three worlds (references/worlds.md)
def seamap(box=(38,-6,58,16),W=3400,pal='sepia',names=()): return np.asarray(GM.chart(GM.Map(box,W),pal,list(names)))[...,:3].astype(np.uint8)   # a map as a picture, for s.table

def mini_council(s):   # four merchants on a map, a coin and a pin as big as they are
    s.table('table_walnut',seamap((40,-3,54,12),pal='desert',names=[('GEESKA AFRIKA',45.5,6.5,1.,'land')]),light='lamp'); g=s.g; g.bev=.004
    y=.16; [disc(g,x,z,.60,.12,'walnut_gloss',y-.02) for x,z in ((-1.5,.1),(-.2,-.5),(1.2,.0),(2.6,-.9))]
    A=s.person('robe','talk',(-1.5,y+.10,.1),1.1,seed=3); s.person('macawiis','calm',(-.2,y+.10,-.5),.1,seed=5); s.person('robe','stand',(1.2,y+.10,.0),-.8,seed=8); s.person('macawiis','stand',(2.6,y+.10,-.9),-1.1,seed=2)
    a=pin(g,-3.2,-1.6,y=y); b=pin(g,3.9,-2.6,y=y); thread(g,a,b); coin(g,.2,1.7,.55,'gold_cast',y); coin(g,.75,1.95,.5,'brass_cast',y+.0); coin(g,.35,1.75,.5,'gold_cast',y+.075)
    tableprop(g,'compass',-6.0,-4.6,.3,1.5,y); tableprop(g,'books',6.6,-7.6,-.35,2.2,-.04); pencil(g,-4.6,2.6,.5,y=y)
    s.arc((.3,1.0,-.2),-14,6,13,11.8,**dict(focus=A)); s.roll(0,2.5)

def mini_jeep(s):   # a chipped green jeep between brass cases, cotton smoke
    s.table('table_oak',light='two',i=1.1); g=s.g; g.bev=.004; y=disc(g,0,0,3.1,.32,'mahogany_gloss')
    s.thing(car(s.M,'jeep','enamel:green,.7',True),(0,y,0),-.85); casing(g,-3.0,2.9,.5,1.6,.24); casing(g,2.6,3.0,-.35,1.7,.25,'copper_cast'); casing(g,3.4,3.3,-.5,1.7,.25); casing(g,-4.4,1.0,1.2,1.6,.24)
    [disc(g,x,z,.55,.11,'walnut') for x,z in ((-3.9,-1.6),(3.9,-1.5),(4.9,-2.8))]; s.person('officer','stand',(-3.9,.11,-1.6),.9,seed=4); s.person('soldier','stand',(3.9,.11,-1.5),-.6,seed=6); s.person('soldier','stand',(4.9,.11,-2.8),-.9,seed=7)
    ring(g,-6.5,-6.,2.0,.5,'copper_cast',flat=False); ring(g,-2.4,-7.,2.2,.5,'copper_cast',flat=False); tableprop(g,'books',6.8,-8.,.2,2.3); cotton(s,(-2.6,.2,-3.),1.5,9,(.20,.17,.15),.7)
    s.push((0,1.2,0),-14,11,14.5,12.,focus=(-1.2,1.2,1.2)); s.roll(-1,2)

def tilt_town(s):   # a town in the morning, a red bus is the hero
    s.model('model'); T=Town(s,4,3,seed=4,market=(2,1),style=('coral','europe','villa','coral')); s.high((6,0,0),205,16,40,az1=24,band=.17)

def tilt_harbour(s):
    s.model('model_gold'); T=Town(s,4,2,seed=9,sea='front',style=('coral','coral','villa'),park=None,market=(1,1),cars=40); q=T.quay; B=dhow(s.M,16.,'sail'); [s.rocking(B,(x,-1.5,z),yw,heave=.10,speed=v) for x,z,yw,v in ((-30,q+16,.2,(1.2,0,.2)),(6,q+30,2.9,(-1.,0,0)),(38,q+14,.1,(.9,0,0)))]; s.high((2,0,q-4),190,-18,38,az1=-10,band=.18)

def giant_cup(s):   # an ordinary street after rain, and a tea cup as high as a house
    s.air('overcast',haze=.8,ev=1.5); g=s.g; g.bev=.006; g.quad((-60,0,30),(60,0,30),(60,0,-120),(-60,0,-120),'asphalt_wet'); street(g,'coral',11.,6.,-46.,seed=5,floors=(1,3),far=False); street(g,'coral',30.,-52.,-100.,seed=8,floors=(1,3))
    s.giant(lambda G: mug(G,0,0,0.,'gloss:cream',1.,.5),13.,(0,0,-50.),sink=.25,mark='asphalt_t'); s.thing(car(s.M,'taxi'),(2.6,0,-9.),.05); A=s.person('macawiis','walk',(-1.6,0,-6.),2.9,seed=3); s.person('jilbab','walk',(-3.4,0,-13.),.2,seed=4); s.person('khamiis','stand',(4.6,0,-20),2.8,seed=6)
    s.reveal((-1.2,1.0,-3.4),(-1.7,.5,-6.),(.9,1.65,11.),(0.,5.2,-30.),.22,.22,fov0=26,fov1=40,focus=30.,lens=.0)

def mini_dhow(s):   # a model dhow on the map of its own voyage
    s.table('table_mahogany',seamap((40,-3,74,26),pal='teal',names=[('BADWEYNTA HINDIYA',60,6,1.,'sea')]),light='window'); g=s.g; g.bev=.004; y=.14
    [g.box(.22,.62,.9,'mahogany_gloss',x,y+.31,-.6,r=.04) for x in (-1.5,1.5)]; g.box(4.4,.14,.8,'mahogany_gloss',0,y+.07,-.6,r=.04); s.thing(dhow(s.M,13.,'sail'),(0,y+.72,-.6),.25,k=.46)
    a=pin(g,-5.4,1.5,y=y); b=pin(g,5.2,2.3,'gloss:white',y=y); thread(g,a,b); disc(g,-3.6,3.2,.55,.11,'walnut',y); A=s.person('robe','stand',(-3.6,y+.11,3.2),2.7,seed=8); tableprop(g,'magnifier',6.8,5.0,.7,1.5,y); tableprop(g,'hourglass',-8.4,-4.8,.2,2.,y)
    s.slide((-.9,1.9,.2),16,13,24.,2.6,focus=(-1.6,2.,1.0)); s.roll(2,-1)
def mini_deal(s):   # two men sign at a desk between pins, coins and an enormous pen
    s.table('velvet:green',light='pool'); g=s.g; g.bev=.004; y=disc(g,0,0,2.6,.22,'walnut_gloss')
    desk(g,0,0,y=y,w=1.8,d=.85,mat='mahogany_gloss'); office_chair(g,0,-.95,0.,y,mat='leather_brown'); office_chair(g,.15,1.05,np.pi,y,mat='leather_brown'); papers(g,-.1,.05,y+.76,.1,5,seed=3); bank_lamp(g,.62,-.05,y+.76,.2)
    A=s.person('suit','write',(0,y,-.90),0.,seed=5,av='bm2'); s.person('suit','desk',(.15,y,1.0),np.pi,seed=9,av='bm5')
    pin(g,-3.4,.9); pin(g,3.3,2.0,h=1.4); pin(g,3.8,-2.6,'gloss:176-24-20',1.7); [coin(g,-3.6+.12*i,-2.6+.06*i,.62,['gold_cast','brass_cast','silver_cast'][i%3],i*.075) for i in range(7)]; coin(g,-4.7,-1.6,.62,'gold_cast'); paper(g,4.8,3.8,5.,6.5,.35,seamap((38,-6,58,16),1400,'teal')); casing(g,-5.4,3.4,.6,1.9,.27)
    s.arc((0,1.1,0),34,14,15,11.5,focus=A); s.farlights(8)
def tilt_night(s):   # the market at night, every window lit
    s.model('model_night'); T=Town(s,4,3,seed=14,lit=.75,market=(2,1),park=(1,1),style=('coral','europe'),cars=46); g=s.g
    s.M.add('t_bulb',(1,1,1),1,0,em=(7.,4.6,2.2)); x0,z0=T.X[2],T.Z[1]
    for a in np.arange(-14,15,5.2):
        for b in np.arange(-10,11,2.8): g.box(.20,.20,.20,'t_bulb',x0+a,3.1,z0+b)
        s.lamp((x0+a,9.,z0),(x0+a,0,z0),150,(1.,.72,.42),40,72,r=.5,vol=0,shadow=0)
    for x in T.rx: 
        for z in np.arange(-T.D/2+4,T.D/2,16.): g.tube([(x+T.rd*.62,.2,z),(x+T.rd*.62,5.6,z)],.07,'iron',6); g.box(.55,.2,.55,'t_bulb',x+T.rd*.62,5.7,z)
    [s.lamp((x+T.rd*.3,10.,z),(x+T.rd*.2,0,z),130,(1.,.70,.40),40,74,r=.5,vol=0,shadow=0) for x in T.rx[1:4] for z in (-18,18)]
    s.high((T.X[2]-8,0,2),170,-22,44,az1=-14,band=.18)
def giant_key(s):   # a caravan passes a key as high as a tower
    s.air('desert',haze=1.2); g=s.g; ground(g,'sand2',hills=3.,seed=4); mountains(g,z=-170,h=26)
    def key(G): t=np.linspace(0,2*np.pi,60); G.tube([(.62*np.sin(a),3.5+.55*np.cos(a),0) for a in t],.13,'brass_cast',18); G.lathe([[.15,0],[.15,2.85],[.24,2.9],[.24,3.05],[.15,3.1]],'brass_cast',(0,0,0),30); [G.box(.62,.26,.16,'brass_cast',.38,y,0,r=.03) for y in (.35,.95)]; G.box(.34,.26,.16,'brass_cast',.28,.65,0,r=.03)
    s.giant(key,24.,(7,0,-46.),yaw=.5,sink=1.2,mark='sand2'); C=animal(s.M,'camel'); [s.move(lambda i,k=k: put(C,(-9.+k*3.4+i*.018,.0,-14.-k*1.2),np.pi/2)) for k in range(4)]; A=s.person('macawiis','walk',(-11.2+0,0,-12.6),1.57,seed=3); s.person('robe','walk',(-4.4,0,-15.),1.57,seed=6)
    s.reveal((-8.,1.2,-4.),(-9.,1.1,-14.),(-2.,1.7,16.),(1.,7.2,-30.),.2,.25,fov0=30,fov1=42,focus=24.,lens=.0)

def deck_night(s):   # fifteen nights: the captain and his guest on the model of their own deck, one lantern
    s.table('table_mahogany',seamap((40,-3,74,26),pal='night'),air='table_cold',light='two',i=.8,cool=1.); g=s.g; g.bev=.004; y=.14
    y1=disc(g,0,0,2.9,.26,'walnut_gloss',y); [g.box(5.2,.10,.34,'teak_boards',0,y1+.05,z,r=.02) for z in np.arange(-1.4,1.5,.36)]; y2=y1+.10; g.lathe([[.15,0],[.12,5.2]],'teak',(.0,y2,-1.1),20,cap=False); g.lathe([[.32,0],[.34,.3],[.32,.62],[0,.62]],'barrel',(1.7,y2,-.8),22)
    A=s.person('robe','talk',(-.75,y2,.1),.9,seed=8); s.person('macawiis','calm',(.75,y2,.15),-.9,seed=5); g.lathe([[.10,0],[.12,.04],[.08,.08],[.09,.30],[.05,.36],[0,.38]],'brass_brushed',(1.7,y2+.62,-.8),20); s.glow_((1.55,y2+1.05,-.55),5.,(1.,.62,.28))
    a=pin(g,-4.2,2.2,y=y); b=pin(g,4.6,-1.8,'gloss:white',y=y); thread(g,a,b); tableprop(g,'compass',-5.6,-3.6,.4,1.6,y); coin(g,3.3,2.9,.55,'gold_cast',y)
    s.push((0,1.35,0),-12,10,13.5,11.2,focus=A); s.roll(-1.5,2); s.face(A,-1,2.2,d=4.)
def coin_1331(s):   # a gold coin stands behind the town
    s.air('dawn',haze=.7,ev=1.35); g=s.g; ground(g,'sand2',hills=1.,seed=4); town(g,'coral',46,-70,60,-34,-86,seed=3,floors=(1,3),keep=((6,-50,33),))
    def coin_(G): G.lathe([[0,.075],[.74,.075],[.80,.11],[.96,.11],[1.,.08],[1.,-.08],[.96,-.11],[.8,-.11],[.74,-.075],[0,-.075]],'gold_cast',(0,1.,0),96,rotX(np.pi/2),cap=False); [G.lathe([[.035,.07],[.05,.10],[.0,.115]],'gold_cast',(.66*np.sin(a),1+.66*np.cos(a),0),12,rotX(np.pi/2),cap=False) for a in np.arange(36)*np.pi/18]; G.lathe([[0,.12],[.10,.11],[.16,.075]],'gold_cast',(0,1,0),30,rotX(np.pi/2),cap=False); [G.box(.05,.34,.05,'gold_cast',.28*np.sin(a),1+.28*np.cos(a),.085,rotZ(-a),r=.02) for a in np.arange(8)*np.pi/4]
    s.giant(coin_,42.,(6,0,-60.),yaw=-.16,sink=5.,mark='sand2'); A=s.person('robe','stand',(-1.2,0,3.),3.0,seed=8); s.person('macawiis','stand',(.4,0,2.2),2.7,seed=5)
    [palm for palm in [tree(g,x,z,'palm',9,.3,k) for k,(x,z) in enumerate(((-13,-6),(14,-9),(-22,-16)))]]
    s.reveal((-2.2,1.55,5.6),(-.55,.45,2.4),(-2.4,2.3,17.),(1.,9.5,-30.),.2,.25,fov0=25,fov1=44,focus=22.,lens=0.)
