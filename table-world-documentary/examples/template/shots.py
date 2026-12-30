# The 3D scenes: one function for each name in film.py (references/shots-3d.md, references/stuff.md; look at examples/scenes.py).
# Replace all of them. Places that serve several shots are helpers whose names begin with _ ; the main person is one fixed dict.
from kit import *
HERO=dict(seed=3,av='bm3',hair='side',haircol='black',beard=None,dress=dict(top='tweed:brown,black,camel',trousers='twill:charcoal',shirt='plain:cream',tie='plain:wine'))

def _office(s):   # a place: room, window, 10-20 things, sun from outside, soft light from the camera's side
    s.air('room_day'); g=s.g; g.bev=.003; ow=dict(side='left',u=.3,y=.95,w=1.25,h=1.45)
    W=walls(g,6.,5.,3.,'wash:green','parquet','paint:cream',op=(ow,),dado='walnut_panel',dado_h=.95); win,_=window(g,W['left'],ow,'paint:white',pic='town',em=2.4,far=7.)
    desk(g,0,-.8,mat='walnut_gloss'); office_chair(g,0,-1.6,mat='leather_brown'); bookcase(g,1.75,-2.3,0.,0.,2.2,2.3); bank_lamp(g,.62,-.8); telephone(g,-.62,-.9,.76,.3); papers(g,0,-.62,seed=2); bookpile(g,-.5,-.55,.76,.3,3); mug(g,.35,-.55); frame(g,-1.3,1.75,-2.49,.7,.5,pic=view('sea',2)); clock(g,-.35,2.3,-2.49); plant(g,-2.5,-2.0,1.4,kind='broad'); rug(g,0,.6,2.6,1.7)
    q=np.array(win); s.lamp(q+[-3.6,3.0,.9],q+[.6,-.55,-.25],520,(1.,.86,.64),9,18,r=.2,vol=.7,res=2048,bias=.012); s.softbox((1.6,2.7,2.6),(0,1.1,-1.2),2.2,1.5,4.6,(1.,.93,.82)); s.lamp((1.9,2.6,2.5),(0,1.2,-1.3),30,(1.,.92,.80),20,46,r=.45,vol=0,res=1536,bias=.008)

def scene_a(s):   # wide: where are we, who is it? (what the narration says here)
    _office(s); H=s.person('suit','desk',(0,0,-1.55),0.,**HERO); s.cam((1.55,1.45,2.25),(-.1,1.1,-1.3),(1.25,1.42,1.95),(-.1,1.1,-1.3),fov=41,focus=H,lens=.010)

def scene_b(s):   # near: the thing the words speak about
    _office(s); sheet(s.g,.02,-.60,written(['two or','three words'],620,400,size=84,bold=1.8),.17,.784,.1); s.lamp((.3,1.5,-.35),(0,.76,-.60),.8,(1.,.85,.62),20,44,r=.08,vol=0,res=1024,bias=.004); s.cam((.26,1.26,-.02),(0,.77,-.60),(.2,1.18,-.10),(0,.77,-.60),fov=34,focus=.74,lens=.006)

def scene_c(s):   # another place, another hour
    s.air('dusk',ev=1.4); g=s.g; ground(g,'sand2',flat=(0,0,60)); street(g,'coral',6.5,4,-50,seed=9,lit=.3); s.streetlamps([(2.7,1.5),(-2.7,-5),(2.7,-13)],3.4); [jar(g,x,z,h) for x,z,h in ((-2.4,2.2,.6),(-2.0,1.8,.45))]; tree(g,-2.9,-12,'palm',7,0,2)
    H=s.person('suit','walk',(0,0,.6),np.pi,**HERO); s.crowd(10,(-2,2,-24,-3),keep=((0,.6,2.),)); s.cam((.8,1.6,5.4),(0,1.6,-6),(.55,1.55,4.4),(0,1.6,-6),fov=38,focus=H,lens=.016)

def scene_d(s):   # the last picture
    s.air('night'); g=s.g; y=ground(g,'sand2',hills=4,seed=5); f=lambda x,z:(x,float(y(x,z)),z); tufts(g,s.rng,120,(-7,7,-8,4),(.10,.3),y,keep=((0,0,1.5),)); tree(g,5,-8,'acacia',6.5,f(5,-8)[1],3,.6); s.campfire(0,0,.8,f(0,0)[1],8.)
    s.person('khamiis','crouch',f(-1.1,-.3),1.2,seed=8); s.person('robe','stand',f(.6,-1.7),-.2,seed=9); s.cam((-1.8,1.3,5.2),(.1,.9,-.5),(-1.4,1.25,4.6),(.1,.9,-.5),fov=38,focus=5.,lens=.012)
