"""The calls every film needs, with a grey box instead of a picture. Copy this file to films/a.py, throw the box away and put your own things in.
It shows how the pieces go together; how good a picture must be is shown in refs/, and how one is built in models/"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from studio.folk import *; from studio.turns import *                 # 3D: World, bodies, skins, things with moving parts, people, Eye Trip
from studio.film import Place,Way,ground; from studio.stage import Thing,Cam      # 2.5D: a surface seen from above
from studio.draw import Drawn,Sheet,glaze                              # 2D: drawn pictures
F=Film(os.path.join(os.path.dirname(os.path.abspath(__file__)),'my.json'),font=('hanken-grotesk-700','young-serif-400'),style='gold',accent='#F2B25C')      # my.json comes from: run.py listen
w=F.w; frame,N,W,H,SRC=F.frame,F.N,F.W,F.H,F.SRC; SUB=1690 if H>W else 1000                                          # w('word',near) = the second of a word
SLOW=bez(.40,.02,.36,1.); GO=bez(.42,.0,.42,1.); SOFT=bez(.35,.0,.25,1.); FO=circle((540,900))
T1=4.0      # the second in which it happens: later T1=w('word',4.)

def label(txt,w_=.62,h_=.16,ink='#2A1B10',paper_='#CDBE9F',q=900):
    """words belong on things: a small printed plate"""
    a=printed(int(w_*q),int(h_*q),lambda cv:(cv.drawRect(skia.Rect.MakeWH(w_*q,h_*q),fill(paper_)),cv.drawRect(skia.Rect.MakeXYWH(9,9,w_*q-18,h_*q-18),stroke(ink,3)),cv.drawPath(tpath(txt,'young-serif-400',h_*q*.52,w_*q/2,h_*q*.68,'c',.06),fill(ink))),1.)
    return Skin(img=np.ascontiguousarray(a[...,:3]),rough=.8)

def one():      # a 3D picture
    S=World(F,env=around('#8FA3B5','#5A5F66','#3A332C',.55,[((.5,.7,.5),12,16,'#FFD9A4',2.4)]),fill=.55,shine=1.1,fog=.010,fogc='#1B2430')
    S.add(floor(12,10),concrete('#6E6A64')); S.add(wall(12,6),plaster('#8A7F72'),(0,0,-2.6))
    S.add(box(1.1,.8,.8,.02),paint('#8B8F94',.5,.2),(0,0,0))                                                          # <- your thing: 8 to 40 parts in true proportions
    S.add(card(.62,.16),label('QORAAL'),(0,.42,.405))
    S.add(box(1.14,.06,.84,.02),paint('#6F757C',.45,.3),move=lambda t:((0,.80+.42*P(t,T1-.1,1.1,SOFT),0),(0,0,0),1.))        # <- what happens, on its word
    S.spot((2.4,3.6,2.6),(0,.4,0),36,'#FFDDB0',5.2,.5,.10,8.); S.lamp((-1.8,1.6,-1.4),'#7FA8FF',1.6,4.)                # the key, and the other temperature from behind
    if not F.faceless: S.screen(3.2,at=(0,2.9,-1.2),emit=1.)                                                            # the speaker hangs in the place; the camera leaves and reaches him, no blur
    S.look=dict(vig=.28,bloom=.12,exp=1.08,con=1.06)
    A=Eye((-.9,1.25,3.6),(0,.52,0),36,0,3.6,.010); B=Eye((.35,1.05,2.7),(0,.62,0),36,0,2.6,.010); 
    if F.faceless: S.path=Trip(A,(T1-2.,4.5,B,dict(ease=GO)))
    else: S.go((1.1,2.3,Eye((.55,2.05,5.1),(0,1.95,-.6),42,0,5.2,.0),dict(ease=GO)),(T1-.4,2.6,Eye((.30,1.75,4.3),(0,1.70,-.6),42,0,4.3,.0),dict(ease=GO)),(7.2,2.6,None,dict(ease=GO)))      # his face and the thing are in the picture together
    return S

F.shoot(one,0.,F.dur+.1,SUB)                       # faceless: pictures must cover every second
if __name__=='__main__': F.main()
