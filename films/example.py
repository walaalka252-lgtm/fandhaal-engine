"""An example that runs: the three ways to make a picture (3D, 2.5D, 2D), one for each sentence. It shows HOW the engine is called. Never use its pictures again: yours are made for your sentences.
python3 run.py still films/example.py out.jpg 3.6 8.2 13.4"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from studio.folk import *; from studio.turns import *                 # 3D: world, kit, sets, skins, folk
from studio.shop import *                                             # 2.5D: stage, props, more, papers, sea, sand, shop
from studio.draw import Drawn,Sheet,glaze                             # 2D
from studio.letters import *
HERE=os.path.dirname(os.path.abspath(__file__))
F=Film(os.path.join(HERE,'example.json'),font=('hanken-grotesk-700','young-serif-400'),style='gold',accent='#F2B25C'); w=F.w; frame,N,W,H,SRC=F.frame,F.N,F.W,F.H,F.SRC
SOFT=bez(.42,.0,.42,1.); SLOW=bez(.40,.02,.36,1.); BIG='young-serif-400'; CREAM,AMBER,INK='#FFF3DF','#F2B25C','#0B1626'

# 1 -- 3D. "Every morning a new door opens": a wall in the blue of the early hour; on the word the door opens and its light runs over the floor to us
def morning():
    S=World(F,env=around('#6F8CA6','#3E4E60','#1C222B',.75),fill=.42,fog=.012,fogc='#6F8CA6')
    S.add(wall(14,9),plaster('#5F7C92',3.,2,1.,.25),(0,0,-1.47),shadow=False); S.add(floor(14,12),stones('#66747E','#2C343C',2.2),(0,0,4.8)); S.add(box(2.1,.16,.9,.02),concrete('#8C98A0'),(0,0,-.8))
    Sdoor(S,(0,.16,-1.12),w=1.15,h=2.35,skin=paint('#B4502C',.36,.4),frame=wood('#6E4526'),open=lambda t:P(t,w('furma')-.35,2.4,SOFT),light='#FFCF8E',k=9.)
    Splant(S,(-1.05,0,-.55),h=.95,pot='#C98A52',seed=3); Slantern(S,(.98,.0,-.55),k=1.1,reach=1.3)
    S.sun((.5,-.7,-.55),'#A9C6E6',.55,.05,6.); S.sway=(.004,.25); S.look=dict(vig=.28,bloom=.12,exp=1.05,con=1.06)
    S.go((0,0,Eye((1.05,1.95,7.9),(.0,2.0,-1),34)),(.4,5.6,Eye((.30,1.70,6.7),(.0,1.92,-1),34),dict(ease=SLOW)))
    def draw(cv,t,at): label(cv,'Subax kasta',W/2,420,t,w('Subax'),AMBER,34,align='c'); word(cv,'albaab cusub',BIG,132,W/2,566,t,w('albaab'),CREAM,'c')
    return write(S,draw)

# 2 -- 2.5D. "But time waits for nobody": a watch lies on a warm stone, seen from above, in the low sun between the shadows of palm leaves; only its hands go on
def stone():
    S=Place(F,ground('stone','#C9A47E'),him=False,sun=(-.62,-.46,.46),light=1.9); S.look=dict(vig=.22)
    c=watch(700,x=0,y=130,rot=-14); hands=[watch_hand(200,15),watch_hand(262,11)]
    for h,z in zip(hands,(30,34)): h.x,h.y,h.z=0,130,z
    S.add(c,*hands); t0=w('waqtigu')
    S.ticks.append(lambda t:[setattr(h,'rot',a+v*(t-t0)) for h,a,v in zip(hands,(-122,38),(3.,36.))])
    S.gobo=Palms((-760,-1120,138,1700),(820,-900,214,1500),soft=20,dark=.66)
    S.way=Way(Cam(-60,-60,.92,6,2),(t0-.8,4.6,Cam(30,40,1.05,9,-1)))
    def draw(cv,t,at): word(cv,'waqtigu',BIG,150,W/2,400,t,t0,'#3A2413','c',shade=0.); label(cv,'ma sugo cidna',W/2,480,t,w('sugo'),'#5A3A1E',34,align='c')
    return write(S,draw)

# 3 -- 2D. "A small step brings you to a large mountain": drawn layers in deep blue, one small light that climbs the ridge
RID=[(-20,1500),(160,1420),(300,1290),(430,1230),(560,1060),(660,980),(760,800),(850,690)]
def mountain(t):
    S=Sheet(W,H); g=SLOW(clamp((t-w('tallaabo')+.1)/4.2)); up=-26*g
    r=np.random.RandomState(2); [S.lt.drawCircle(W*r.rand(),1000*r.rand()**1.6,.8+1.5*r.rand(),fill('#CFE2FF',.15+.45*r.rand())) for _ in range(90)]
    for y,c,seed,v in ((1040,'#2F527C',3,10),(1210,'#20426A',5,18)):      # far ranges: the farther, the paler and the slower
        q=np.random.RandomState(seed); S.cv.drawPath(spline([(-40,H),(-40,y)]+[(x-v*g,y-120*q.rand()) for x in range(40,W+80,150)]+[(W+40,y),(W+40,H)],True,.45),fill(c))
    M=[(x,y+up) for x,y in RID]; big=spline([(-20,H)]+M+[(930,800+up),(1010,980+up),(1110,1100+up),(1110,H)],True,.12)
    S.cv.drawPath(big,skia.Paint(AntiAlias=True,Shader=lin((0,650),(0,1750),['#3E6E9E','#1B375A','#0C1B30']))); S.cv.save(); S.cv.clipPath(big,skia.ClipOp.kIntersect,True)
    S.cv.drawPath(spline([(850,660+up),(884,860+up),(812,1040+up),(900,1240+up),(800,1500+up),(880,H),(1200,H),(1200,600)],True,.25),fill('#0A182B',.62))      # the side away from the light
    S.cv.drawPath(poly([(850,660+up),(700,930+up),(742,905+up),(752,980+up),(800,900+up),(822,975+up),(884,860+up)],True),skia.Paint(AntiAlias=True,Shader=lin((0,690),(0,990),['#F2F7FF','#8FB2D6'])))      # snow
    [S.cv.drawPath(poly([(x,y+up),(x+a_,y+b_+up),(x+a_*.35,y+b_*1.25+up)],True),fill('#5C8CBC',.16)) for x,y,a_,b_ in ((560,1070,90,190),(430,1240,120,170),(690,1010,60,240),(300,1300,150,220))]; S.cv.restore()
    m=skia.PathMeasure(spline(M,False,.12),False); p=m.getPosTan(m.getLength()*(.10+.88*g))[0]; S.lt.drawCircle(p.x(),p.y()-15,15,fill('#FFE3B0')); S.lt.drawCircle(p.x(),p.y()-15,7,fill('#FFFFFF'))      # one small light goes up
    return S.done(glaze(W,H,[(0,'#3C6A98'),(.45,'#1C3C62'),(1,'#081221')],at=(.72,.34),r=1.35,seed=4),glow=.7,wide=.9)
def peak():
    def draw(cv,t,at): label(cv,'tallaabo yar',96,440,t,w('tallaabo'),AMBER,34); word(cv,'buur weyn',BIG,148,90,590,t,w('buur'),CREAM)
    return write(Drawn(F,mountain),draw)

F.shoot(morning,0.,4.75,1690,into=1.,soak=soft(16)); F.shoot(stone,4.75,9.55,1690,into=1.,soak=soft(16)); F.shoot(peak,9.55,F.dur+.1,1690)
F.say(['Subax kasta','[albaab] cusub','ayaa furma,','laakiin [waqtigu]','ma sugo cidna.','[Tallaabo] yar ayaa','buur weyn ku [geysa.]'])
if __name__=='__main__': F.main()
