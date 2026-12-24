"""A business online: her own wall of light oak is the table, her plant throws its shadow, her gold and her pink come back in the things. She is the phone that lies there; first everything is stuck, then the same things work."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from studio.shop import *
F=Film(os.path.join(os.path.dirname(os.path.abspath(__file__)),'dukaan.json'),rs=1.3,font=('hanken-grotesk-700','playfair-display-500i')); w=F.w; frame,N,W,H,SRC=F.frame,F.N,F.W,F.H,F.SRC
TABLE=slats(); PINK='#E3A59C'; GREEN='#4C6A40'; INK='#3A2A1E'; KRAFT='#C99F70'
def goods():
    wd=watch(330,1.6,x=0,y=0); hh=[watch_hand(88,8),watch_hand(122,6)]; hh[0].rot,hh[1].rot=-60.,30.; [setattr(q,'z',22+i*3) for i,q in enumerate(hh)]
    return [(photo([strap(980,170,PINK),wd,*hh],'#F1E3D0',zoom=.52,roll=-14),'Saacad','$35'),(photo(list(cup(330,'#F6EFE4','#3A1D0E',GOLD,1.6,x=0,y=0,rot=30)),'#BFC9A8',zoom=.50),'Koob','$8'),(photo([spectacles(620,GOLD,2.,x=0,y=0,rot=-12)],'#E9BDB2',zoom=.50),'Ookiyaale','$15'),(photo(list(bottle(320,'#A9683C',GOLD)),'#E5CFA9',zoom=.60),'Kareem','$22')]
def place():
    S=Place(F,TABLE,phone(W,H,rim='#D8BFA2',rough=.40,coat=.10,gloss=.25),sun=(-.62,-.50,.66),light=2.0); S.look=dict(vig=.16,bl=.035); S.air=.40; S.glow=1.13; S.hmax=300.
    S.gobo=Palms((-2700,500,52,1800),(-330,-2150,214,1700),(-2700,2700,22,2000),(-560,1650,262,1300),(1150,1350,300,1900),(900,-700,262,1500),(-1500,3700,30,1900),soft=7,dark=.84)
    # money in the soil, and nobody knows how it grows
    px,py=-1500.,-620.; sa,po=pot(640,x=px,y=py); S.add(sa,po); tc=w('lacagta',3.5); co=coin(196,x=px-4,y=py+14); co.H+=np.linspace(-26,26,co.pw)[None].astype(np.float32); co.sink=True; S.add(co)
    def seed(t): co.on=t>=tc; co.z=po.top+10-13*smooth((t-tc-.06)/.42)
    S.ticks.append(seed); toss(S,coin(196),tc,px-4,py+14,po.top+24,floor=po.top); T=tag(690,262,'#F6E9D6',x=px+130,y=py+640,rot=-7); S.add(T); S.add(cord([T.at(*T.hole),(px-250,py+500),(px-300,py+300),(px-262,py+190)],5.,'#B98C5C',z=8.)); tq=w('qaabka',2.9); A=writing(T,'qaabka?',158,170,142,tq-.10,.72,11.,INK); Page(T,A); toss(S,badge(158),w('doontaa',16.5)+.20,*T.at(604,126),T.z+4,d=.40,high=620,come=(260.,-160.),lean=(0.,0.),turns=1.,stay=True); pen=fountain_pen('#D9948B'); S.fly.append(Fly(pen,penman(pen,T,[A],away=((215,300,150),(900,380,330)),az=40,el=57,early=1.1)))
    tf=w("faa'iidi",16.); pl=Plant(S,px,py,po.top,tf-.42,1.15); pl.coins([tf+.10+i*.085 for i in range(8)],d=158); S.add(earring(230,x=px+590,y=py+60,rot=20),earring(230,x=px+585,y=py+400,rot=-34))
    # a shop online that has no place to go
    sx,sy=-1500.,1800.; tb,tu=w('business',5.6),w('upload-gareyso',7.); tk=w('bilaabi',17.7); Z=Shop(dict(open=tb-.45,tiles=[tb+.05+i*.15 for i in range(4)],press=tu+.02,stuck=(tu+.36,.64),done=(tk-.62,tk-.05)),dict(name='Dukaankayga',button='Upload',stuck='Xagee?',done='Waa furan yahay'),goods(),x=sx,y=sy,rot=2.); S.add(Z.th)
    DoorSign(S,'XIRAN','FURAN',tk-.04,x=sx-10,y=sy-985,rot=-3.,w=800,h=330,nail=(0.,-300.),lift=165.); S.add(parcel(420,330,130,label='XAMUUL 01',x=sx-690,y=sy+300,rot=-9)); S.add(parcel(330,270,100,label='XAMUUL 02',x=sx+625,y=sy+560,rot=14,seed=9))
    # lost: a labyrinth
    mx,my=-50.,2790.; cs=((4,1),(2,3),(4,3)); M=Maze(7,seed=79,x=mx,y=my,rot=-3,start=(1,0),marks=[(q,'?') for q in cs],goal=(6,6)); S.add(M.t); wy,st=M.way((1,0),*cs); j,m_,u_=w('jahwareersan',8.),w('meel',8.8),w('upload-gareyso',9.5); g_=w('garaneynin',10.1); R=Roll([M.t.at(*M.xy(*q)) for q in wy],[(j-.42,0),(m_+.06,st[1]),(u_+.10,st[2]),(g_+.16,st[3])]); orb(S,lambda t:(*R.pos(t),M.floor),98,floor=M.floor); Page(M.t,Trail(M.t,R,M.back)); S.add(leafy(1500,x=mx+800,y=my+960,rot=-58)); S.add(parcel(430,330,120,label='XAMUUL 03',x=mx-640,y=my+1250,rot=16,seed=10))
    # this video, as a bar that fills
    Bar(S,lambda t:clamp(t/19.70 if t<18 else .91371+(t-18)*.0557),x=0,y=1190,done=19.52,b='0:20')
    # the way
    v,d=w('video-gan',14.),w('dhammaado',19.4); S.go((1.84,1.35,Cam(px+30,py+205,.82,15,-4)),(4.72,1.25,Cam(sx,sy-6,.765,11,2)),(7.60,1.20,Cam(mx,my+30,.735,15,3)),(10.30,1.25,None),(v-.10,1.05,Cam(0,505,.750,10,-1.5)),(15.02,1.15,Cam(px+30,py+172,.88,17,4)),(16.98,1.05,Cam(sx+4,sy-44,.785,12,-2.2)),(18.42,1.15,Cam(0,515,.755,9,1.2))); S.push=.030; S.turn=.5; S.zoom=lambda t:smooth((t-v-.30)/.75)*(1-smooth((t-15.3)/.5))+smooth((t-18.6)/.8); S.near_=(1.10,.40); return S
Y=lambda t:1600. if t<5.12 else 1650. if t<8.77 else 1600. if t<13.9 else 1215. if t<15. else 1745. if t<15.65 else 1600. if t<16.92 else 1705. if t<18.33 else 1215.
F.shoot(place,1.86,11.55,Y); F.shoot(place,13.87,F.dur+1,Y)
F.say(["Ma rabtaa inaad","lacag [sameyso,]","laakiin aad garaneynin","_x lacagta loo sameeyo?","Ma rabtaa","business [online]","inaad upload-gareyso,","laakiin ku [jahwareersan] tahay","meel aad ku upload-gareyso,","aad garaneynin?","Haddii su'aashaadu","[haa] tahay,","please and please","video-gan [dhammeyso,]","oo wax badan","waad ka [faa'iidi] doontaa,","shaqadana waad [bilaabi] doontaa","marka muuqaalkan","kuu [dhammaado.]"])
if __name__=='__main__': F.main()
