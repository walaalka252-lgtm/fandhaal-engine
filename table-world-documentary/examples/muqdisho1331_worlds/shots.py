# shots.py - Muqdisho 1331 in three worlds: models on a map, a town through a tilted lens, one impossible coin
from kit import *
import geomap as GM
def seamap(box=(40,-3,74,26),W=3400,pal='teal',names=()): return np.asarray(GM.chart(GM.Map(box,W),pal,list(names)))[...,:3].astype(np.uint8)

def voyage_model(s):   # a model dhow on the map of its own voyage
    s.table('table_mahogany',seamap((40,-3,74,26),pal='teal',names=[('BADWEYNTA HINDIYA',60,6,1.,'sea')]),light='window',i=1.3); g=s.g; g.bev=.004; y=.14
    [g.box(.22,.62,.9,'mahogany_gloss',x,y+.31,-.6,r=.04) for x in (-1.5,1.5)]; g.box(4.4,.14,.8,'mahogany_gloss',0,y+.07,-.6,r=.04); s.thing(dhow(s.M,13.,'sail'),(0,y+.72,-.6),.25,k=.46)
    a=pin(g,-5.4,1.5,y=y); b=pin(g,5.2,2.3,'gloss:white',y=y); thread(g,a,b); disc(g,-3.6,3.2,.55,.11,'walnut',y); A=s.person('robe','stand',(-3.6,y+.11,3.2),2.7,seed=8); tableprop(g,'magnifier',6.8,5.0,.7,1.5,y); tableprop(g,'hourglass',-8.4,-4.8,.2,2.,y)
    s.slide((-.9,1.9,.2),16,13,24.,2.6,focus=(-1.6,2.,1.0)); s.roll(2,-1)
def harbour_1331(s):
    s.model('model_gold'); T=Town(s,4,2,seed=21,sea='front',old=True,style='coral',floors=(1,3),park=None,market=(1,1),cars=16,people=190); q=T.quay; B=dhow(s.M,17.,'sail'); [s.rocking(B,(x,-1.5,z),yw,heave=.10,speed=v,seed=k) for k,(x,z,yw,v) in enumerate(((-34,q+15,.15,(1.6,0,.1)),(4,q+30,2.95,(-1.4,0,0)),(40,q+13,.1,(1.1,0,0))))]; s.high((0,0,q-8),175,-20,37,az1=-11,band=.20)
def deck_night(s):   # fifteen nights: the captain and his guest on the model of their own deck, one lantern
    s.table('table_mahogany',seamap(pal='night'),air='table_cold',light='two',i=.8,cool=1.); g=s.g; g.bev=.004; y=.14
    y1=disc(g,0,0,2.9,.26,'walnut_gloss',y); [g.box(5.2,.10,.34,'teak_boards',0,y1+.05,z,r=.02) for z in np.arange(-1.4,1.5,.36)]; y2=y1+.10; g.lathe([[.15,0],[.12,5.2]],'teak',(.0,y2,-1.1),20,cap=False); g.lathe([[.32,0],[.34,.3],[.32,.62],[0,.62]],'barrel',(1.7,y2,-.8),22)
    A=s.person('robe','talk',(-.75,y2,.1),.9,seed=8); s.person('macawiis','calm',(.75,y2,.15),-.9,seed=5); g.lathe([[.10,0],[.12,.04],[.08,.08],[.09,.30],[.05,.36],[0,.38]],'brass_brushed',(1.7,y2+.62,-.8),20); s.glow_((1.55,y2+1.05,-.55),5.,(1.,.62,.28))
    a=pin(g,-4.2,2.2,y=y); b=pin(g,4.6,-1.8,'gloss:white',y=y); thread(g,a,b); tableprop(g,'compass',-5.6,-3.6,.4,1.6,y); coin(g,3.3,2.9,.55,'gold_cast',y)
    s.push((0,1.35,0),-12,10,13.5,11.2,focus=A); s.roll(-1.5,2); s.face(A,-1,2.2,d=4.)
def welcome(s):   # four merchants on a map, a coin and a pin as big as they are
    s.table('table_oak',seamap((40,-3,54,12),pal='desert',names=[('GEESKA AFRIKA',45.5,6.5,1.,'land')]),light='lamp'); g=s.g; g.bev=.004
    y=.16; [disc(g,x,z,.60,.12,'walnut_gloss',y-.02) for x,z in ((-1.5,.1),(-.2,-.5),(1.2,.0),(2.6,-.9))]
    A=s.person('robe','talk',(-1.5,y+.10,.1),1.1,seed=3); s.person('macawiis','calm',(-.2,y+.10,-.5),.1,seed=5); s.person('robe','stand',(1.2,y+.10,.0),-.8,seed=8); s.person('macawiis','stand',(2.6,y+.10,-.9),-1.1,seed=2)
    a=pin(g,-3.2,-1.6,y=y); b=pin(g,3.9,-2.6,y=y); thread(g,a,b); coin(g,.2,1.7,.55,'gold_cast',y); coin(g,.75,1.95,.5,'brass_cast',y+.0); coin(g,.35,1.75,.5,'gold_cast',y+.075)
    tableprop(g,'compass',-6.0,-4.6,.3,1.5,y); tableprop(g,'books',6.6,-7.6,-.35,2.2,-.04); pencil(g,-4.6,2.6,.5,y=y)
    s.arc((.3,1.0,-.2),-14,6,13,11.8,focus=A); s.roll(0,2.5); s.face(A,1,1.3,d=4.5)

def market_1331(s):
    s.model('model'); T=Town(s,3,3,seed=33,old=True,style='coral',floors=(1,3),park=None,market=(1,1),cars=16,people=240); s.high((0,0,0),128,18,46,az1=26,d1=112,band=.20)
def coin_1331(s):   # a gold coin stands behind the town
    s.air('dawn',haze=.7,ev=1.35); g=s.g; ground(g,'sand2',hills=1.,seed=4); town(g,'coral',46,-70,60,-34,-86,seed=3,floors=(1,3),keep=((6,-50,33),))
    def coin_(G): G.lathe([[0,.075],[.74,.075],[.80,.11],[.96,.11],[1.,.08],[1.,-.08],[.96,-.11],[.8,-.11],[.74,-.075],[0,-.075]],'gold_cast',(0,1.,0),96,rotX(np.pi/2),cap=False); [G.lathe([[.035,.07],[.05,.10],[.0,.115]],'gold_cast',(.66*np.sin(a),1+.66*np.cos(a),0),12,rotX(np.pi/2),cap=False) for a in np.arange(36)*np.pi/18]; G.lathe([[0,.12],[.10,.11],[.16,.075]],'gold_cast',(0,1,0),30,rotX(np.pi/2),cap=False); [G.box(.05,.34,.05,'gold_cast',.28*np.sin(a),1+.28*np.cos(a),.085,rotZ(-a),r=.02) for a in np.arange(8)*np.pi/4]
    s.giant(coin_,42.,(6,0,-60.),yaw=-.16,sink=5.,mark='sand2'); A=s.person('robe','stand',(-1.2,0,3.),3.0,seed=8); s.person('macawiis','stand',(.4,0,2.2),2.7,seed=5)
    [palm for palm in [tree(g,x,z,'palm',9,.3,k) for k,(x,z) in enumerate(((-13,-6),(14,-9),(-22,-16)))]]
    s.reveal((-2.2,1.55,5.6),(-.55,.45,2.4),(-2.4,2.3,17.),(1.,9.5,-30.),.2,.25,fov0=25,fov1=44,focus=22.,lens=0.)
