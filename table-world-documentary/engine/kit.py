# kit.py - the film set for the 3D parts. A shot is a function def name(s): ... that fills a Shot; see references/shots-3d.md
import os,sys,time,json,hashlib,fcntl; import numpy as np, cv2
from scene import *; from grade import finish; import people as PP, classic as CL, sets as ST, wear, light as LT, folk as FK, things as TH, rooms as RM
from people import *; from sets import *
from classic import smoke, funnelsmoke
from base import noise
from shape import Mats, Geo, arc, curve
from rooms import view, wall, window, door, facade, signpic
from things import *
from nature import *; from nature import rainfall
from details import *
from autos import auto
from planes import jet, stairfoot, airseat, cabin
from sets import tree as _tree, bush as _bush, car as _car
import paths, worlds as WD
from worlds import disc,pin,thread,pencil,coin,ring,casing,wedge,paper,cotton,tableprop,walkers,Town
def tree(g,x,z,kind='acacia',h=6.,y=0.,seed=0,near=.6):   # acacia palm round fir cypress dead. near 1: within ten metres of the camera, .3: far away
    if kind in ('acacia','palm','round'): return tree2(g,x,z,kind,h,y,seed,near)
    if kind=='fir': return fir(g,x,z,h,y,seed,near)
    return _tree(g,x,z,kind,h,y,seed)
def bush(g,x,z,r=.6,y=0.,seed=0,mat=None,near=1.): return bush2(g,x,z,r,y,seed,mat=='dry',near) if mat in (None,'leaf','dry') else _bush(g,x,z,r,y,seed,mat)
def car(M,kind='sedan',body='carw',lights=False,**k):   # sedan old jeep van taxi (new, with seats and glass) pickup truck 1912 (simple); body: a colour of the old list or a stuff like 'gloss:green'
    n=dict(sedan='sedan70',old='old50',jeep='jeep',van='van',taxi='sedan70').get(kind,kind if kind in ('sedan70','wagon70','old50','modern') else None); c=dict(carw='gloss:cream',carr='gloss:red',cark='gloss:black',carb='gloss:blue',carg='gloss:green').get(body,body)
    if n is None: return _car(M,kind,body if body[:3]=='car' else 'carb',lights)
    return auto(M,n,c if kind!='taxi' or body!='carw' else 'gloss:206-160-40',lights=lights,taxi=kind=='taxi',**k)
cast,crowd,Per=FK.cast,FK.crowd,FK.Per   # the people of the old engine are not used any more
from rooms import room as walls   # the new room: its walls come back by name, for window(), door() and what hangs on them
W_,H_=1280,720; FPS=24
nv=lambda v: np.asarray(v,float)/np.linalg.norm(v)
ez=lambda u: (lambda u: u*u*(3-2*u))(min(1.,max(0.,u))); L3=lambda a,b,w: np.asarray(a,float)*(1-w)+np.asarray(b,float)*w
# ---------------------------------------------------------------- the time of day: sky, haze, light and finish that belong together
_A=dict(fogK=.010,fogY0=0.,fogMax=.93,cloud=.60,cloudScale=.42,sunGlow=0.,skyDirn=.35,volK=.02,volY0=0.,volG=.60,volMax=150.,shipR=0.)
AIR=dict(
 gold=dict(kw=dict(_A,sky=((.17,.225,.28),(.30,.31,.30),(.075,.060,.045)),fog=((.37,.37,.345),(.078,.132,.170)),fogDen=.0026,sunTint=(.95,.60,.30),volDen=.005),sun=(-.70,.36,.58),col=(4.5,3.9,3.15),gr=dict(ev=1.)),
 noon=dict(kw=dict(_A,sky=((.42,.52,.64),(.50,.53,.54),(.17,.14,.105)),fog=((.44,.48,.50),(.12,.21,.33)),fogDen=.0011,sunTint=(.35,.30,.22),volDen=.0012,cloud=.45),sun=(-.42,.80,.44),col=(4.3,4.0,3.5),gr=dict(ev=.90,con=1.28)),
 desert=dict(kw=dict(_A,sky=((.36,.40,.45),(.48,.44,.37),(.17,.12,.075)),fog=((.56,.47,.35),(.17,.25,.33)),fogDen=.0036,sunTint=(.85,.62,.36),volDen=.0030,cloud=.25),sun=(-.62,.46,.56),col=(4.7,4.0,3.0),gr=dict(ev=.92)),
 dawn=dict(kw=dict(_A,sky=((.13,.17,.24),(.23,.205,.215),(.045,.040,.040)),fog=((.44,.33,.29),(.10,.15,.23)),fogDen=.0040,sunTint=(1.0,.52,.32),volDen=.0055,cloud=.55),sun=(.78,.17,.48),col=(3.3,2.3,1.65),gr=dict(ev=1.15)),
 dusk=dict(kw=dict(_A,sky=((.062,.075,.125),(.140,.098,.098),(.028,.021,.020)),fog=((.36,.165,.095),(.036,.046,.095)),fogDen=.0032,sunTint=(1.15,.44,.16),volDen=.0035,cloud=.75),sun=(-.80,.12,.55),col=(2.3,1.05,.50),gr=dict(ev=1.28,con=1.32)),
 overcast=dict(kw=dict(_A,sky=((.40,.44,.48),(.34,.355,.365),(.080,.076,.068)),fog=((.31,.32,.32),(.18,.205,.23)),fogDen=.0045,sunTint=(0,0,0),volDen=0.,cloud=.45),sun=(-.45,.70,.50),col=(.95,.95,.95),soft=.16,gr=dict(ev=1.02,sat=.98)),
 storm=dict(kw=dict(_A,sky=((.13,.155,.18),(.115,.13,.14),(.025,.026,.026)),fog=((.115,.135,.145),(.040,.055,.068)),fogDen=.0080,sunTint=(0,0,0),volDen=0.,cloud=.95),sun=(-.50,.62,.40),col=(.62,.70,.78),soft=.12,gr=dict(ev=1.42,sat=.95,con=1.36)),
 void=dict(kw=dict(_A,sky=((.006,.007,.008),(.005,.006,.007),(.003,.003,.003)),fog=((.0016,.0018,.0020),(.0008,.0009,.0010)),fogDen=.004,sunTint=(0,0,0),volDen=.006,volK=0.,cloud=0.,skyDirn=0.),room=1,gr=dict(ev=1.35,con=1.30,vig=.46,toe=.005)),
 night=dict(kw=dict(_A,sky=((.018,.034,.046),(.020,.034,.042),(.004,.006,.007)),fog=((.018,.033,.040),(.006,.013,.019)),fogDen=.0022,sunTint=(0,0,0),volDen=.0018,volMax=60.,cloud=0.,skyDirn=0.,fogMax=.9),sun=(-.46,.62,.46),col=(.20,.34,.46),soft=.04,gr=dict(ev=1.50,con=1.33,sat=1.05,vig=.42,toe=.006),stars=1.),
 room_day=dict(kw=dict(_A,sky=((.135,.150,.160),(.115,.120,.118),(.085,.060,.038)),fog=((.090,.086,.076),(.075,.074,.069)),fogDen=.016,fogK=0.,sunTint=(0,0,0),volDen=.0095,volK=0.,volTint=(1.,.90,.74),cloud=0.,skyDirn=0.),room=1,gr=dict(ev=1.30,vig=.32)),
 room_night=dict(kw=dict(_A,sky=((.026,.025,.024),(.020,.017,.014),(.014,.010,.007)),fog=((.020,.0160,.0110),(.014,.0110,.0080)),fogDen=.013,fogK=0.,sunTint=(0,0,0),volDen=.0075,volK=0.,volTint=(1.,.92,.78),cloud=0.,skyDirn=0.),room=1,gr=dict(ev=1.42,con=1.32,vig=.40,toe=.006)))
AIR.update(WD.AIRS)
class Shot(WD.Worlds):
    def __init__(s,n,name='',seed=1):
        s.n=n; s.sec=n/FPS; s.name=name; s.X=Tex(); s.M=M=CL.mats(Mats(s.X)); s.g=Geo(M); s.rng=np.random.default_rng(seed); s.seed=seed; ST.mats(M); CL.lacq(M); a=M.add; s._mats(); RM.base(M); s._stuffs(); s.bk=None; s.back=None; s.look=None; s.people=[]; s.moving=[]; s.lights=[]; s.puffs=[]; s.air_=None; s.kw={}; s.gr={}; s.N=20; s.C=None; s.fov=34.; s.focus=None; s.lens=.03; s.soft=0.; s.water=None; s.box_=None
    def _mats(s):   # one-colour people, lacquer, stone: tones measured for this look
        M=s.M; S=lambda n,al,r=.6,f=.04,t=0,p=(0,0,0,0): M.a.__setitem__(M[n],(al,r,f,(0,0,0),t,-1,p)) if n in M.n else M.add(n,al,r,f,type=t,p=p)
        S('hos',(.33,.021,.015),.60,.036,8); S('man',(.40,.388,.366),.55,.04,8); S('man2',(.265,.258,.246),.55,.04,8); S('woman',(.52,.503,.475),.55,.04,8); S('dark_',(.055,.055,.060),.55,.04,8); S('gold_',(.42,.27,.10),.45,.06,8); S('blue_',(.05,.12,.24),.55,.04,8); S('green_',(.045,.16,.09),.55,.04,8)
        S('hull',(.0085,.0095,.0105),.24,.055,4); S('white',(.62,.592,.545),.5,.04,4); S('white2',(.66,.632,.585),.5); S('buff',(.56,.27,.065),.45,.045); S('leather',(.17,.055,.020),.34,.05); S('leather2',(.060,.028,.014),.35,.05); S('wall',(.14,.105,.080),.9,.04,5); S('wall2',(.17,.125,.092),.9,.04,5); S('roof',(.105,.052,.036),.75,.04,6,(.42,0,0,0)); S('stone',(.130,.121,.108),.70,.035,1,(1.75,.40,1.,0)); S('coping',(.20,.185,.16),.75,.04,5); S('iron',(.014,.015,.016),.32,.06); S('win',(.012,.015,.018),.07,.10); S('port',(.012,.015,.018),.07,.10); S('windark',(.012,.014,.017),.08,.10); S('glow',(.10,.085,.07),.9); S('lampglass',(.42,.43,.42),.25,.05); S('deck',(.27,.165,.085),.62,.04,2,(.55,0,0,0)); S('black',(.010,.0105,.011),.35,.05); S('water',(.020,.036,.042),.08,.04,3); S('crate',(.27,.155,.070),.75,.04,2,(.19,0,0,0)); S('canvas',(.44,.41,.34),.85); S('plaster',(.43,.375,.295),.92,.04,5); S('wains',(.150,.088,.050),.5,.04,2,(.42,0,0,0)); S('floorw',(.150,.088,.050),.5,.05,2,(.19,1,0,0)); S('desk',(.150,.078,.040),.42,.05,2,(.24,0,0,0)); S('dark',(.045,.030,.020),.6); S('ceil',(.36,.33,.28),.95); M.a[M['winglass']]=((.1,.1,.1),.5,.04,(1.10,1.15,1.18),9,-1,(0,0,0,0)); S('rim',(.50,.33,.13),.50,.10); S('steelg',(.050,.056,.058),.42,.06); S('barrel',(.17,.105,.06),.7,.04,2,(.09,1,0,0)); S('lampc',(.45,.43,.38),.12,.10); S('oar',(.20,.125,.065),.6); M.add('lant',(.1,.1,.1),.5,em=(11,6.6,2.9),type=9); M.add('ice',(.50,.60,.66),.45,.05); M.add('gobo',(0,0,0),1,0,type=10); M.add('screen',(.02,.02,.02),.2,.05,em=(.42,.60,.78))
    def _stuffs(s):   # the plain colours of the older sets get a real surface
        M=s.M; L=dict(brick='brick',brickz='brick',render=('lime_white',(.80,.78,.74)),render2=('lime_white',(.62,.66,.72)),coral=('lime',(1.10,1.10,1.06)),coral2=('lime',(.86,.80,.70)),ochre='lime_ochre',mudw='mudplaster',concrete='concrete_t',asphalt='asphalt_t',plaster=('lime_in',(.95,.88,.76)),floorw=('teak_boards',(.80,.74,.70)),wains=('mahogany',(.95,1.05,1.05)),desk='walnut_gloss',wood='walnut',crate=('pine_boards',(.62,.56,.50)),door='teak',beam=('grey',(.55,.45,.36)),carpet='carpet_red',carpet2='carpet_blue',canvas='canvas:beige',leather='leather_brown',leather2='leather:52-28-16',marb='marble',cl1='plain:red',cl2='plain:blue',cl3='plain:mustard',cl4='linen:cream',cl5='plain:green',sack='canvas:camel',sail='canvas:cream',sailr='canvas:rust',sand='sand_t',sand2=('sand_t',(.84,.82,.82)),earth='earth_t',grass='grass_t',dry='grass_dry',snow='snow_t',barrel='oak',dhw='teak',gildw=('brass_brushed',(.95,.85,.60)))
        for k,v in L.items():
            if k not in M.n: continue
            n,t=(v,None) if isinstance(v,str) else v; s._lazy=getattr(s,'_lazy',{}); s._lazy[k]=(n,t)
        M.lazy=s._lazy
    def color(s,name,rgb,rough=.6,f0=.04):   # a new colour, or another tone for one that exists
        M=s.M
        getattr(M,'lazy',{}).pop(name,None)
        if name in M.n: q=M.a[M.n[name]]; M.x.pop(M.n[name],None); M.a[M[name]]=(tuple(rgb),rough,f0,*q[3:])
        else: M.add(name,tuple(rgb),rough,f0)
        return name
    # ---- weather and light
    def air(s,kind='gold',sun=None,haze=1.,ev=None,**kw):   # sun: direction TO the sun; haze: more or less of it
        A=AIR[kind]; s.air_=kind; s.kw={**A['kw'],**kw}; s.kw['fogDen']*=haze; s.kw['volDen']*=haze; s.gr={**A['gr'],**({'ev':ev} if ev else {})}; s.sd=nv(sun if sun is not None else A['sun']) if 'sun' in A else None
        if s.sd is not None: s.kw['sunDir']=tuple(s.sd)
        if kind=='room_night': s.M.a[s.M['winglass']]=((.02,.02,.03),.5,.04,(.040,.062,.100),9,-1,(0,0,0,0))   # night stands behind the window
        return s
    def lit_windows(s,k=1.):   # ship and house windows shine (night)
        M=s.M; M.a[M['win']]=((.02,.02,.02),.3,.04,(k*1.35,k*.80,k*.33),9,-1,(-1.,0,0,0)); M.a[M['port']]=((.02,.02,.02),.3,.04,(1.7*k,.98*k,.40*k),9,-1,(0,0,0,0)); M.a[M['glow']]=((.1,.07,.04),.9,.04,(.34*k,.19*k,.075*k),0,-1,(0,0,0,0)); M.a[M['lampglass']]=((.1,.1,.1),.5,.04,(14,8.6,3.9),9,-1,(0,0,0,0))
    def lamp(s,p,to=None,i=30.,col=(1.,.70,.40),inn=26,out=58,r=.10,vol=.8,shadow=1,res=1024,bias=.02):   # a warm lamp; to: what it shines on (None: straight down)
        p=np.array(p,float); d=(np.array(to,float)-p) if to is not None else np.array([0,-1.,0]); s.lights.append(light(0,tuple(p),tuple(d),tuple(np.array(col)*i),inn,out,r,vol=vol,res=res,shadow=shadow,bias=bias))
    def glow_(s,p,i=2.,col=(1.,.62,.30)): s.lights.append(light(2,tuple(p),(0,1,0),tuple(np.array(col)*i),0,90,.05,vol=0,shadow=0))   # light in all directions, no shadow
    def face(s,who,side=1.,i=1.,col=(1.,.90,.78),rim=(.80,.93,1.),d=2.6):   # soft key light and a thin cool edge light for a person near the camera (who: Per or place of the head)
        h=who.where(0)+[0,1.55*getattr(who,'scale',1.),0] if hasattr(who,'where') else np.array(who,float); e=np.array(s.C(0)[0]); v=nv((e-h)*[1,0,1]); r=np.array([v[2],0,-v[0]]); k=h+v*d*.72+r*side*d*.62+[0,d*.30,0]; b=h-v*d*.95-r*side*d*.55+[0,d*.55,0]; day=s.air_ in ('gold','noon','desert','overcast','dawn'); q=(6. if day else 9.)*i; s.lights.append(light(0,tuple(k),tuple(h-k),tuple(np.array(col)*q*d*d/6.8),15,38,.35,vol=0,res=1024,bias=.009)); s.lights.append(light(0,tuple(b),tuple(h-b),tuple(np.array(rim)*q*1.5*d*d/6.8),15,38,.25,vol=0,res=1024,bias=.010))
    def window_light(s,win,to=(0,.6,0),i=1.,col=(1.,.84,.62),dist=8.5,up=2.9):   # sun through a window (room_day) or moon (room_night)
        w=np.array(win,float); out=nv([w[0],0,0]) if abs(w[0])>.5 and abs(w[0])>=abs(w[2])*.6 else np.array([0,0,-1.]); n=s.air_=='room_night'; p=w+out*dist+[0,up,0]+np.array([-out[2],0,out[0]])*-1.1; k=(dist**2+up**2)*(1.9 if not n else .22)*i; c=np.array(col) if not n else np.array([.42,.66,.95]); s.lights.append(light(0,tuple(p),tuple(w-p+[0,-.05,0]),tuple(c*k*5.),9,17,.32,vol=.75,res=2048,bias=.018)); s.lights.append(light(0,tuple(w+out*1.0+[0,.2,0]),tuple(-out+[0,-.26,0]),tuple(np.array([.80,.93,1.])*(22. if not n else 3.0)*i),44,80,.9,vol=0,res=1024,bias=.03)); s.lights.append(light(0,(-np.sign(w[0]+1e-6)*2.6,3.0,3.8),(np.sign(w[0]+1e-6)*2.2,-1.7,-4.6),tuple((np.array([1.,.88,.72])*26. if not n else np.array([.62,.72,.95])*2.2)*i),34,66,.9,vol=0,res=1024,bias=.03))
    def streetlamps(s,places,h=4.2,y=0.,i=34.,col=(1.,.70,.40),shadow=2):   # places (x,z) or (x,z,armx,armz); lantern and light together; the first ones throw shadows
        for k,p in enumerate(places): a=p[2:4] if len(p)>3 else (-np.sign(p[0]) or 1.,0); e=streetlamp(s.g,p[0],p[1],h,y,True,a); s.lamp(e,None,i*(h/4.2)**2,col,shadow=int(k<shadow),out=66,inn=20)
    def carried(s,who,off=(-.40,.75,.15),i=9.,col=(1.,.62,.30)):   # the light of a lantern that is carried by somebody (off: place beside the person, in the person's own space)
        s.lively=getattr(s,'lively',[])+[lambda j: light(2,tuple(who.where(j)+rotY(who.yaw)@np.array(off,float)),(0,1,0),tuple(np.array(col)*i*(1+.05*np.sin(j*.7))),0,90,.08,vol=0,shadow=0)]
    # ---- camera: every way is slow
    def cam(s,p0,t0,p1=None,t1=None,fov=None,focus=None,lens=None):   # from p0 looking at t0 to p1 looking at t1; focus: metres, a point, or a person
        p1=p0 if p1 is None else p1; t1=t0 if t1 is None else t1; n=float(s.n); w=lambda i: .30*i/n+.70*ez(i/n); s.C=lambda i: (tuple(L3(p0,p1,w(i))),tuple(L3(t0,t1,w(i)))); s.fov=fov or s.fov; s.focus=focus if focus is not None else s.focus; s.lens=lens if lens is not None else s.lens
    def orbit(s,c,r,h,a0,a1,look=None,fov=None,focus=None,lens=None):   # round a point: angles in degrees, 0 = from +z
        look=c if look is None else look; n=float(s.n); w=lambda i: .30*i/n+.70*ez(i/n); s.C=lambda i: (lambda a: ((c[0]+r*np.sin(a),h,c[2]+r*np.cos(a)),tuple(look)))(np.radians(a0+(a1-a0)*w(i))); s.fov=fov or s.fov; s.focus=focus if focus is not None else s.focus; s.lens=lens if lens is not None else s.lens
    def path(s,f,fov=None,focus=None,lens=None): s.C=f; s.fov=fov or s.fov; s.focus=focus if focus is not None else s.focus; s.lens=lens if lens is not None else s.lens
    # ---- who and what
    def person(s,role,pose='stand',at=(0,0,0),yaw=0.,hero=False,color=None,seed=None,**k):   # role: see people.ROLES, pose: see people.POSE; more of Per by name (hat, skirt, over, edit, props, rate, ratio ...)
        p=FK.cast(s.M,s.X,role,pose,at,yaw,color or ('hos' if hero else None),s.seed*50+len(s.people) if seed is None else seed,**k); s.people.append(p); return p
    def crowd(s,n,area,roles=(('khamiis',.5),('macawiis',.2),('jilbab',.3)),poses=(('stand',.7),('talk',.3)),face=None,seed=None,**k): q=FK.crowd(s.M,s.X,n,area,roles,poses,face,s.C(0)[0] if s.C else None,s.seed*7+len(s.people) if seed is None else seed,**k); s.people+=q; return q
    def move(s,f): s.moving.append(f)   # f(i) -> arrays (from put(), pack()) for frame i
    def thing(s,q,pos=(0,0,0),yaw=0.,roll=0.,pitch=0.,k=1.): add(s.g,put(q,pos,yaw,roll,pitch,k))
    def sea(s,y=0.,calm=.12,scale=1.,color=(.020,.036,.042),size=3000.,glint=False,mirror=True):   # calm: height of the waves (.05 still .. .3 rough); glint: lamps are drawn out on the water (night)
        s.M.a[s.M['water']]=(tuple(color),.08,.04,(0,0,0),3,-1,(0,0,0,0)); s.M.x[s.M['water']]=dict(flags=int(mirror)); s.g.quad((-size,y,size),(size,y,size),(size,y,-size),(-size,y,-size),'water'); s.water=dict(wave=calm,waveScale=scale); s.glint=glint; s.sea_y=y
    def rocking(s,q,pos,yaw=0.,roll=.035,pitch=.015,heave=.12,speed=(0,0,0),T=5.2,seed=0):   # a ship or boat that lives on the waves; speed in metres a second
        def f(i): t=i/FPS; w=2*np.pi/T; return put(q,np.array(pos,float)+np.array(speed,float)*t+[0,heave*np.sin(w*t+seed),0],yaw,roll*np.sin(w*t*.83+1+seed),pitch*np.sin(w*t+2+seed))
        s.move(f); return lambda i: (lambda t,w: (np.array(pos,float)+np.array(speed,float)*t+[0,heave*np.sin(w*t+seed),0],rotY(yaw)@rotZ(pitch*np.sin(w*t+2+seed))@rotX(roll*np.sin(w*t*.83+1+seed))))(i/FPS,2*np.pi/T)
    def aboard(s,place,who):   # people (Per) whose own places are given on the deck of a rocking ship
        for p in who: p in s.people and s.people.remove(p)
        def f(i): o,R=place(i); q=PP.merge([p.at(i) for p in who]); return [(q[0]@R.T+o).astype(np.float32),(q[1]@R.T).astype(np.float32)]+q[2:]
        s.move(f)
    def clouds(s,n=40,box=(-90,90,-120,40),y=-20.,r=(9,16),lit=(.62,.64,.66),dens=.55,seed=0,wind=(0,0,0)):   # a field of clouds, to fly over or under; box (x0,x1,z0,z1), y their height, lit their colour
        q=np.random.default_rng(s.seed+seed); C=[((q.uniform(box[0],box[1]),y+q.uniform(-1,1)*r[0]*.35,q.uniform(box[2],box[3])),q.uniform(*r),dens*q.uniform(.7,1.2),q.uniform(0,90),tuple(np.array(lit)*q.uniform(.82,1.12)),.20) for _ in range(n)]; w=np.array(wind,float); s.puffs.append(lambda i: [(tuple(np.array(c[0])+w*i/FPS),*c[1:]) for c in C])
    def campfire(s,x,z,k=1.,y=0.,i=9.): s.move(lambda j: (lambda g: (blaze(g,x,z,k,y,s.seed,j),g.pack())[1])(Geo(s.M))); s.fires=getattr(s,'fires',[])+[(x,y+.55*k,z,i*k)]
    def rain(s,box=(-7,7,-1,8,-9,4),n=1500,v=9.,wind=.03):   # falling rain in a box (x0,x1,y0,y1,z0,z1) round what is seen; wants a lamp behind or beside it
        s.M.add('drop',(.42,.46,.50),.35,.05) if 'drop' not in s.M.n else 0; s.M.x[s.M.n['drop']]=dict(trans=.9); s.falls=getattr(s,'falls',[])+[lambda i: rainfall(s.M,i,box,n,s.seed,v,False,wind)]
    def snow(s,box=(-8,8,-1,8,-14,5),n=2600,v=.9,wind=.1): s.M.add('flake',(.80,.82,.86),.8,.03) if 'flake' not in s.M.n else 0; s.M.x[s.M.n['flake']]=dict(trans=.6); s.falls=getattr(s,'falls',[])+[lambda i: rainfall(s.M,i,box,n,s.seed,v,True,wind)]
    # ---- making the picture
    def ready(s):
        if s.C is None: raise SystemExit(f'shot {s.name}: no camera (s.cam, s.orbit or s.path)')
        if s.air_ is None: s.air('gold')
        for p in s.people:   # who comes near is made finely
            if hasattr(p,'near'): p.near(min(float(np.linalg.norm(np.array(s.C(i)[0])-p.where(i)-[0,1.4,0])) for i in (0,s.n/2,s.n))*np.tan(np.radians(s.fov)/2)/.306)
        far=[p for p in s.people if getattr(p,'far',False)]; s.near_=[p for p in s.people if not getattr(p,'far',False)]
        for p in far: add(s.g,p.at(0))
        s.st=s.g.pack(); s.st=None if s.st[0] is None else s.st; e,t=s.C(0); e,t=np.array(e),np.array(t); f=s.focus; f=f.where(0)+[0,1.5*f.scale,0] if hasattr(f,'where') else f; s.fo=(lambda i: float(np.linalg.norm(np.array(f(i),float)-np.array(s.C(i)[0])))) if callable(f) else (lambda i: float(np.linalg.norm(np.array(s.focus.where(i))+[0,1.5*s.focus.scale,0]-np.array(s.C(i)[0])))) if hasattr(s.focus,'where') else (lambda i: float(np.linalg.norm(np.array(f,float)-np.array(s.C(i)[0])))) if f is not None and np.ndim(f)==1 else (lambda i: float(f) if f is not None else float(np.linalg.norm(np.array(s.C(i)[1])-np.array(s.C(i)[0])))); d=s.fo(0); c=e+(t-e)/np.linalg.norm(t-e)*d
        A=AIR[s.air_]; room=A.get('room'); half=(s.box_[1] if s.box_ else float(np.clip(d*1.7,6.5,95.))) if not room else (s.box_[1] if s.box_ else 7.5); s.c=np.array(s.box_[0],float) if s.box_ else np.array([c[0],max(0.,c[1]*.6),c[2]]) if not room else np.array([0,1.5,-.5]); s.half=half
        L=list(s.lights)
        if s.sd is not None and not room: near=float(np.clip(d*.55,2.2,42.)); L=suns(s.sd,A['col'],s.c if d>8 else c,near,max(near*3.2,min(150.,half*2.0)),A.get('soft',.03),bias=max(.010,near*.0011),fbias=.06+half*.0022)+L
        if s.water and getattr(s.g,'shore',None): hf_,z0=s.g.shore; x0=float(e[0]+(t[0]-e[0])*.5)-75.; u,v=np.meshgrid(x0+(np.arange(1024)+.5)*150/1024,z0-24+(np.arange(512)+.5)*48/512); y_=np.asarray(hf_(u,v))-s.sea_y; q=np.clip((y_+2.6)/3.2*255,0,255).astype(np.uint8); s.kw['shore']=(s.X.pic(np.repeat(q[...,None],3,2)),(x0,z0-24,150.,48.)); s.kw['seaY']=float(s.sea_y)
        s.L=L; s.kwA={k:v for k,v in dict(s.kw,lens=s.lens).items()}; s.key=abs(hash((s.name,s.n)))%100000+1; s.bright=1.; return s
    def softbox(s,p,to,w=1.2,h=1.2,i=3.,col=(1.,.90,.78)):   # a big soft lamp that is not seen: it lights by the bounced light and shines in glossy things. i: how bright its face is
        p,to=np.array(p,float),np.array(to,float); d=nv(to-p); a=np.cross([0,1,0] if abs(d[1])<.98 else [0,0,1],d); a/=np.linalg.norm(a); b=np.cross(d,a); m=f'softbox{len(s.M.a)}'; s.M.add(m,(0,0,0),1,0,em=tuple(np.array(col)*i),type=23); s.g.raw([p-a*w/2-b*h/2,p+a*w/2-b*h/2,p+a*w/2+b*h/2,p-a*w/2+b*h/2],[[0,1,2],[0,2,3]],m,n=[d]*4)
    def _box(s,D):   # where the moving things are, over the whole shot
        lo,hi=np.full(3,1e9),np.full(3,-1e9)
        for q in D:
            if q is not None: lo=np.minimum(lo,q[0].min(0)); hi=np.maximum(hi,q[0].max(0))
        return None if lo[0]>1e8 else np.concatenate([np.maximum(lo-.35,[-400,lo[1]+.03,-400]),hi+.35])
    def bake(s,talk=False):   # the bounced light of the shot: made once, kept in a file that all processes share
        if s.bk is not None: return s.bk
        st=s.st if s.st is not None else [np.zeros((3,3),np.float32),np.tile(np.float32([[0,1,0]]),(3,1)),np.zeros((3,2),np.float32),np.zeros((1,3),np.int32),np.zeros(1,np.int32)]; s.st=st; F=[0,s.n//2,s.n]; cams=[s.C(i) for i in F]; D=[s.dyn(i,False) for i in F]; s.box=s._box(D); sky=s.kwA['sky']; ex=LT.matarr(s.M); la=np.array(list(s.L),dtype=lightT); h=hashlib.md5(); [h.update(np.ascontiguousarray(a).tobytes()) for a in (st[0],st[3],st[4],ex,la,np.array(cams),np.array(s.box if s.box is not None else [0.]),np.array(sky))]; h.update(b'v6'); d=os.path.join(paths.CACHE,'light'); os.makedirs(d,exist_ok=True); f=os.path.join(d,h.hexdigest()+'.bin')
        with open(os.path.join(d,'lock'),'w') as lk:
            fcntl.flock(lk,fcntl.LOCK_EX)
            if os.path.exists(f): p=LT.params(st,None,s.M,s.L,cams[0],tex=s.X); s.bk=LT.L.lux_load(LT.C.byref(p),f.encode())
            if not s.bk:
                size=float(np.max(s.box[3:]-s.box[:3])) if s.box is not None else 1.; s.bk=LT.bake(st,s.M,s.L,cams,box=s.box,tex=s.X,sky=sky,T=os.cpu_count() or 1,talk=talk,step=max(.35,size/18),**{k:s.kwA[k] for k in ('skyDirn','sunDir','sunTint','fog') if k in s.kwA}); LT.L.lux_save(s.bk,(f+'.t').encode()); os.replace(f+'.t',f)
                old=sorted((os.path.join(d,q) for q in os.listdir(d) if q.endswith('.bin')),key=os.path.getmtime)[:-40]; [os.remove(q) for q in old]
        return s.bk
    def __del__(s):   # the light of the shot lies outside Python: give it back
        try: s.bk and LT.L.lux_free(s.bk); s.bk=None
        except Exception: pass
    def dyn(s,i,falls=True):   # everything that moves, for frame i; rain and snow come last and take no part in the soft shadows
        q=[p.at(i) for p in s.near_]+[f(i) for f in s.moving]; s.solid=sum(len(a[0]) for a in q); q+=[f(int(i)) for f in getattr(s,'falls',[])] if falls else []; return PP.merge(q) if q else None
    def raw(s,i,W=W_,H=H_,N=None,T=1,key=None):
        s.bake(); L=list(s.L); fov=float(s.fov2(i)) if s.fov2 else s.fov; up0=UP[0]; UP[0]=s.upat(i)
        for x,y,z,k in getattr(s,'fires',[]): L.append(light(2,(x+.03*np.sin(i*.9),y+.04*np.sin(i*.7),z),(0,1,0),tuple(np.array([1.,.46,.15])*k*(1+.10*np.sin(i*.37)+.07*np.sin(i*.83+1))),0,90,.12,vol=0,shadow=0))
        L+=[f(i) for f in getattr(s,'lively',[])]
        d0=s.dyn(i); d1=s.dyn(i+.5) if d0 is not None else None; d1=d1[0] if d1 is not None and len(d1[0])==len(d0[0]) else None; kw=dict(s.kwA,focus=s.fo(i))
        if s.water: kw.update(s.water,time=i/FPS)
        if d0 is not None and s.solid: lo,hi=d0[0][:s.solid].min(0),d0[0][:s.solid].max(0); hf=float(np.linalg.norm((hi-lo))/2)+.1; kw['ao']=((lo+hi)/2,min(hf,30.),1024,max(.008,min(hf,30.)*.0024),max(1.4,min(hf,30.)*.10))
        pf=[q for f in s.puffs for q in f(i)] or None; fires=bool(getattr(s,'fires',[])); r=LT.render(s.st,d0,s.M,L,s.C(i),bk=s.bk,cam2=s.C(i+.5),dyn2=d1,tex=s.X,W=W,H=H,N=N or s.N,T=T,fov=fov,key=(-1 if fires else s.key) if key is None else key,KL=min(8,N or s.N),volN=4,volSteps=8,puffs=pf,back=s.back,fgDist=kw['focus']*1.42 if s.soft else 0,**kw); im,dep=r[0],r[1]; UP[0]=up0
        if s.macro or s.tilt_: im=s.optics(im,np.where(dep<=0,1e4,dep).astype(np.float32),i,fov,kw['focus'],T)
        if s.soft: w=np.clip(1-r[2]*12,0,1); sg=s.soft*W/1280; a=cv2.GaussianBlur(im*w[...,None],(0,0),sg); b=cv2.GaussianBlur(w,(0,0),sg)[...,None]; k=w[...,None]; im=im*(1-k)+a/np.maximum(b,1e-3)*k
        elif s.lens>0 and not s.macro: f=kw['focus']; w=np.clip((dep-f*2.6)/(f*4),0,1); w=cv2.GaussianBlur(w.astype(np.float32),(0,0),2)[...,None]; im=im*(1-w)+cv2.GaussianBlur(im,(0,0),2.0*W/1280)*w
        if AIR[s.air_].get('stars') and dep.max()>800: im=im+_stars(H,W,s.seed)*(dep>float(dep.max())*.98)[...,None]*(1+.10*np.sin(i*.13))
        if s.water and getattr(s,'glint',None): im=_glint(im,dep,s,i)
        return im
    def frame(s,i,W=W_,H=H_,N=None,T=1,key=None):
        if N is None and W==W_:   # made a little smaller with fewer samples, then enlarged and sharpened: the eye sees no difference, the time is half (fast: a third)
            w,h,n=(960,540,max(9,int(s.N*.6))) if getattr(s,'fast',False) else (1120,630,max(10,int(s.N*.7))); im=cv2.resize(s.raw(i,w,h,n,T,key).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); im=np.maximum(im+(im-cv2.GaussianBlur(im,(0,0),1.3))*.35,0); return finish(im,seed=i,look=s.look,**s.gr)
        return finish(s.raw(i,W,H,N,T,key).astype(np.float32),seed=i,look=s.look,**s.gr)
_st={}
def _stars(H,W,seed,n=560):
    if (H,W,seed) not in _st: r=np.random.default_rng(seed); q=np.zeros((H,W),np.float32); x,y=r.integers(0,W,n),(r.uniform(0,.70,n)*H).astype(int); q[y,x]=np.minimum(r.pareto(2.2,n)*.05+.02,.8); _st[(H,W,seed)]=(cv2.GaussianBlur(q,(0,0),.75*W/1280)*3.1)[...,None]*np.array([.85,.95,1.],np.float32)
    return _st[(H,W,seed)]
def _glint(im,dep,s,t,k=.55):   # lamps drawn out on calm water, only where water is seen
    H,W=dep.shape; e,f=np.array(s.C(t)[0]),np.array(s.C(t)[1])-np.array(s.C(t)[0]); f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); tn=np.tan(np.radians(s.fov)/2); g=nv(f*[1,0,1]); hz=int(np.clip(H*(.5-(g@u)/((g@f)*tn)*.5),10,H-10)); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); D=f+r*((xx+.5-W/2)/(H/2)*tn)[...,None]-u*((yy+.5-H/2)/(H/2)*tn)[...,None]; D/=np.linalg.norm(D,axis=2,keepdims=True); q=(s.sea_y-e[1])/np.minimum(D[...,1],-1e-4); wat=((D[...,1]<-1e-3)&(np.abs(dep-q)<.02*q+.25)).astype(np.float32); wat=cv2.GaussianBlur(wat,(0,0),1.2*W/1280); L=np.clip(im-.10,0,6)*(1-wat)[...,None]; L=L*np.clip((im[...,0:1]-im[...,2:3])*4,0,1); o=np.zeros_like(im)
    for q,g_ in ((1.,1.),(.55,.7),(1.7,.6)): h2=min(hz,int((H-hz)/q)); src=cv2.resize(L[hz-h2:hz][::-1],(W,max(1,int(h2*q)))); o[hz:hz+len(src)]+=src[:H-hz]*g_
    o=cv2.GaussianBlur(cv2.blur(o,(int(13*W/1280)|1,int(70*H/720)|1)),(0,0),1.6*W/1280)*np.exp(-np.clip(np.arange(H)-hz,0,None)/(.22*H))[:,None,None].astype(np.float32)*1.5; F=lambda q: cv2.resize(np.random.default_rng(q).random((H//3,W//26)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); a=t/14.; b=int(a); u=ez(a-b); n=(F(90+b)*(1-u)+F(91+b)*u)/np.sqrt(u*u+(1-u)**2)*.5+.25*(1-1/np.sqrt(u*u+(1-u)**2))+.25; return im+o*np.clip((n-.45)*4.6,0,1.4)[...,None]*k*wat[...,None]
def load(path):
    """the shots of a project: every function in shots.py that takes one argument s"""
    g={'__file__':path,'__name__':'shots'}; exec(compile(open(path,encoding='utf-8').read(),path,'exec'),g); return g
def make(g,name,n,look=None,skin=None):   # look: the colours of the film, when the shot does not say its own; skin: the skin of its people
    if name not in g: raise SystemExit(f'shots.py has no function {name}(s)')
    s=Shot(n,name,seed=sum(ord(c)*(i+1) for i,c in enumerate(name))%997+1); s.M.skin=skin or 'white'; g[name](s); s.look=s.look or look; return s.ready()
