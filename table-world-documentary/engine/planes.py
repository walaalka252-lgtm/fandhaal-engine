# planes.py - airliners from outside and inside: body with stripe, windows, doors, engines; cabin with real seats, racks and curtains
import numpy as np; from shape import *; from things import curtain, picmat, rail
def _rr(w,h,r,n=6):   # outline of a window with round corners, from its middle
    o=[]; 
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)): o+=[(cx+r*np.cos(np.radians(a0+a)),cy+r*np.sin(np.radians(a0+a))) for a in np.linspace(0,90,n)]
    return np.array(o)
def pane(L,w,h,r,mat,pos,rot=None,z=0.):   # a flat piece with round corners
    P=_rr(w,h,r); R=np.eye(3) if rot is None else rot; V=np.concatenate([[[0,0,z]],np.c_[P,np.full(len(P),z)]]); n=len(P); L.raw([np.asarray(pos)+R@v for v in V],[[0,1+i,1+(i+1)%n] for i in range(n)],mat,n=[(L.R@R)@np.array([0,0,1.])]*len(V),uv=np.r_[[[.5,.5]],P/[w,h]+.5])
def ringframe(L,w,h,r,b,mat,pos,rot=None,t=.02):   # the frame round it: b wide, t thick, with a rounded edge
    R=np.eye(3) if rot is None else rot; A=_rr(w,h,r); B=_rr(w+2*b,h+2*b,r+b); X=[]
    for P,z in ((A,-t*.3),(A,t*.6),(A*.55+B*.45,t),(B,t*.55),(B,-t*.2)): X.append([np.asarray(pos)+R@np.array([p[0],p[1],z]) for p in P])
    L.grid(np.array(X),mat,closed=True)
BODY=[(0,-.5),(.10,-.488),(.26,-.455),(.50,-.40),(.78,-.31),(.95,-.22),(1.,-.14),(1.,.37),(.975,.405),(.90,.438),(.74,.468),(.50,.488),(.26,.4975),(0,.5)]
def jet(M,kind='tri',L=40.,top='gloss:226-226-220',stripe='gloss:rust',belly='steel_brushed',lit=False,gear=False,stairs=0.):
    """a jet airliner of the sixties to eighties, nose towards +z, y=0 at the middle of the body; own design without a name. kind: tri (three engines at the tail), twin or quad (under the wings).
    gear: it stands on the ground when its y is .108*L. stairs 0..1: the stairs under the tail (tri) are let down"""
    g=Geo(M); r=L*.0465; zz=np.unique(np.r_[np.linspace(-.5,.5,61),[q[1] for q in BODY]]); rad=np.interp(zz,[q[1] for q in BODY],[q[0] for q in BODY])*r; cy=np.where(zz<-.14,(-.14-zz)*.10*L*.62,0.)-np.where(zz>.40,(zz-.40)*.09*L,0.); Rz=lambda z: float(np.interp(z/L,zz,rad)); Cy=lambda z: float(np.interp(z/L,zz,cy)); W=lambda a,z: np.array([Rz(z)*np.cos(a),Cy(z)+Rz(z)*np.sin(a),z])
    for a0,a1,m,k in ((-.02,np.pi+.02,top,30),(-.02,-.30,stripe,5),(np.pi+.02,np.pi+.30,stripe,5),(-.30,-np.pi+.30,belly,26)): A=np.linspace(a0,a1,k); g.grid(np.array([[(q*np.cos(a),c+q*np.sin(a),z*L) for z,q,c in zip(zz,rad,cy)] for a in A]),m)
    G_=Loc(g,(0,0,0)); g.m.n.get('jetwin') or g.m.add('jetwin',(.010,.012,.015),.10,.06); wm='jetlit' if lit else 'jetwin'; g.m.n.get('jetdim') or g.m.add('jetdim',(.05,.05,.05),.3,.05,em=(.34,.27,.17),type=9); g.m.n.get('jetlit') or g.m.add('jetlit',(.1,.08,.05),.5,.04,em=(1.9,1.22,.58),type=9)
    for z in np.arange(-.29*L,.345*L,.86):   # windows with their frames
        for sg in (-1,1): a=.16 if sg>0 else np.pi-.16; p=W(a,z); Q=rotY(sg*np.pi/2)@rotX(-.16); pane(G_,.25,.37,.10,wm,p+Q@np.array([0,0,.012]),Q)
    for z in (.385*L,-.335*L,.02*L):   # doors: a fine dark seam and a handle
        for sg in ((-1,1) if z!=.02*L else ()): 
            a=.05 if sg>0 else np.pi-.05; q=np.concatenate([_rr(.95,1.9,.14),_rr(.95,1.9,.14)[:1]]); y0=Cy(z)+.12; P=[(sg*np.sqrt(max(Rz(z+u)**2-(v+.12)**2,.01))*1.0025,y0+v,z+u) for u,v in q]; g.tube(P,.011,'paint:60-62-64',4); g.box(.03,.06,.20,'steel_brushed',sg*Rz(z)*1.003,y0-.02,z+.2)
    for k,(a0,a1) in enumerate(((.26,.72),(.76,1.20),(1.23,np.pi-1.23),(np.pi-1.20,np.pi-.76),(np.pi-.72,np.pi-.26))):   # the eyes of the cockpit
        z0,z1=.4445*L,.4640*L; X=[[W(a,z)*[1.004,1.004,1]+[0,.012,.0] for a in np.linspace(a0,a1,8)] for z in np.linspace(z0+(0 if k in (1,2,3) else -.002*L),z1,6)]; g.grid(np.array(X),'jetwin' if not lit else 'jetdim')
    def wing(x0,x1,z0,c0,c1,y0,dy,sw,th,vert=False,mat='satin:176-180-182',sgs=(-1,1)):
        for sg in (sgs if not vert else (1,)):
            X=[]
            for f in np.linspace(0,1,14):
                x=x0+(x1-x0)*f; c=c0+(c1-c0)*f**.8; zc=z0-sw*f; q=np.linspace(0,2*np.pi,29); s_=np.cos(q); t_=th*c*np.sin(q)*(.50+.38*s_+.12*s_*s_)*(1.+.0*f); X.append([(sg*x,y0+dy*f+b,zc+c/2*a) if not vert else (b,y0+x,zc+c/2*a) for a,b in zip(s_,t_)])
            X=np.array(X); c_=X[-1].mean(0); X=np.concatenate([X,(X[-1]*.55+c_*.45+[(.03*L*.1*sg if not vert else 0),(.03*L*.1 if vert else 0),0])[None],np.repeat(c_[None],29,0)[None]]); g.grid(X,mat); [g.tube([tuple(X[i][k]*[1,1,1]+[0,.004,0]) for i in range(1,13)],.012,'paint:96-100-102',4) for k in ((9,) if not vert else ())]
    T=kind=='tri'; wing(r*.5,L*.41,L*(-.02 if T else .06),L*.20,L*.055,-r*.62,L*.036,L*.20,.105)
    if T:
        wing(0,L*.165,-L*.415,L*.17,L*.115,r*.55,0,L*.085,.085,True,mat=top); wing(0,L*.155,-L*.515,L*.095,L*.045,r*.55+L*.166,0,L*.055,.09,mat=top)
        for sg in (-1,1): x=sg*(r*1.50); y,z=r*.42,-L*.30; _engine(g,x,y,z,r*.46,L*.115,top,lit); g.box(r*.62,r*.12,L*.055,top,sg*r*1.02,y,z)
        g.lathe([[r*.30,.0],[r*.42,.02*L],[r*.46,.05*L],[r*.44,.075*L]],top,(0,r*1.18,-L*.335),30,rotX(np.pi/2),cap=False); g.lathe([[0,.0],[r*.43,.0]],'paint:20-20-22',(0,r*1.18,-L*.270),30,rotX(np.pi/2),cap=False); g.lathe([[r*.26,0],[r*.34,.05*L]],'metal:120-116-110',(0,r*.30,-L*.515),26,rotX(np.pi/2),cap=False)
        if stairs>0:
            z0,y0=-L*.395,Cy(-L*.395)-Rz(-L*.395)*.80; an=.18+.80*stairs; n=14; l=L*.123; d=np.array([0,-np.sin(an),-np.cos(an)]); up=np.array([0,np.cos(an),-np.sin(an)]); p0=np.array([0,y0,z0]); g.box(1.02,.05,l*1.02,'satin:120-124-126',*(p0+d*l/2-up*.07),rotX(-an)); [g.box(.90,.035,.26,'steel_brushed',*(p0+d*l*(k+.5)/n+up*.05),r=.006) for k in range(n)]; [(g.tube([tuple(p0+d*l*f+up*(.80 if 0<i<4 else .0)+[sg*.50,0,0]) for i,f in enumerate((.02,.06,.5,.94,.99))],.018,'steel_brushed',8),[g.tube([tuple(p0+d*l*f+[sg*.50,0,0]),tuple(p0+d*l*f+up*.80+[sg*.50,0,0])],.012,'steel_brushed',6) for f in (.3,.6)]) for sg in (-1,1)]
            g.quad((-.50,y0+.02,z0+.06),(.50,y0+.02,z0+.06),(.50,y0+.26,z0-L*.062),(-.50,y0+.26,z0-L*.062),'jetlit' if lit else 'paint:18-18-20')
    else:
        wing(0,L*.17,-L*.41,L*.16,L*.06,r*.55,0,L*.085,.085,True,mat=top); wing(0,L*.17,-L*.44,L*.105,L*.045,r*.25,L*.012,L*.065,.09,mat=top)
        for sg in (-1,1):
            for x,z in (((L*.150,L*.075),) if kind=='twin' else ((L*.135,L*.085),(L*.245,L*.025))): y=-r*.62+L*.036*(x/L/.41)-r*.62; _engine(g,sg*x,y,z,r*.52,L*.10,top,lit); g.box(.16,r*.50,L*.075,'satin:176-180-182',sg*x,y+r*.55,z-L*.03)
    for x,m,c in ((-L*.41,'navr',(2.6,.2,.12)),(L*.41,'navg',(.15,2.2,.5))): g.m.n.get(m) or g.m.add(m,(.1,.1,.1),.4,.04,em=c if lit else (0,0,0),type=9 if lit else 0); g.soft(.12,.07,.16,m,x*1.012,-r*.62+L*.036,-L*(.205 if T else .125),r=.03)
    if gear:
        hy=L*.108
        for x,z,w in ((0,L*.36,L*.0105),(-L*.066,-L*.045,L*.0145),(L*.066,-L*.045,L*.0145)):
            g.tube([(x,-r*.7,z),(x,-hy+w,z)],L*.0042,'steel_brushed',10); g.tube([(x,-r*.8,z-L*.018),(x,-hy+w*2.6,z)],L*.0022,'steel_brushed',8); [_tyre(g,x+k*w*.72,-hy+w,z+dz,w) for k in (-1,1) for dz in ((-w*1.15,w*1.15) if x and L>38 else (0,))]; g.box(.04,.7,.9,top,x+(.35 if x>=0 else -.35),-r*1.05,z+.2)
    return g.pack()
def stairfoot(L=40.,stairs=1.): z=-L*.395; r=L*.0465*float(np.interp(-.395,[q[1] for q in BODY],[q[0] for q in BODY])); an=.18+.80*stairs; return (.395-.14)*.062*L-r*.80-np.sin(an)*L*.123+.10,z-np.cos(an)*L*.123*.96   # height and z of the lowest step of the stairs of jet('tri')
def _tyre(g,x,y,z,w): g.lathe([[w*.45,-w*.27],[w*.90,-w*.29],[w,-w*.17],[w,w*.17],[w*.90,w*.29],[w*.45,w*.27]],'plastic:26-26-27',(x,y,z),26,rotZ(np.pi/2)); g.lathe([[0,-w*.12],[w*.30,-w*.20],[w*.45,-w*.27],[w*.45,w*.27],[w*.30,w*.20],[0,w*.12]],'steel_brushed',(x,y,z),20,rotZ(np.pi/2))
def _engine(g,x,y,z,R,l,mat,lit=False):
    g.lathe([[R*.80,l*.47],[R*.90,l*.50],[R*.99,l*.485],[R*1.05,l*.40],[R*1.06,l*.10],[R*.95,-l*.28],[R*.78,-l*.44]],mat,(x,y,z),32,rotX(np.pi/2),cap=False); g.lathe([[R*.80,l*.47],[R*.80,l*.28],[0,l*.28]],'paint:34-34-36',(x,y,z),32,rotX(np.pi/2),cap=False); g.lathe([[0,l*.40],[R*.10,l*.36],[R*.20,l*.28]],'steel_brushed',(x,y,z),20,rotX(np.pi/2),cap=False); [g.box(R*.60,R*.035,R*.14,'steel_brushed',x+np.cos(a)*R*.48,y+np.sin(a)*R*.48,z+l*.30,rotZ(a)@rotX(.7)) for a in np.arange(22)*2*np.pi/22]; g.lathe([[R*.78,-l*.44],[R*.62,-l*.50],[R*.34,-l*.60],[0,-l*.68]],'metal:110-104-98',(x,y,z),26,rotX(np.pi/2),cap=False)
def airseat(g,x,z,ry=0.,y=0.,mat='tweed:blue,navy,sky',cap='linen:cream',arms=(-1,1),metal='steel_brushed',lean=.13,pocket=True,fine=True):   # one seat of an aeroplane, bus or train; who sits here has yaw ry
    L=Loc(g,(x,y,z),ry); K={} if fine else dict(k=2,n=3); L.soft(.45,.14,.47,mat,0,.40,.01,r=.05,puff=.025,**K); q=rotX(-lean); L.soft(.44,.74,.13,mat,0,.80,-.25,q,r=.055,puff=.030,**K); L.soft(.455,.25,.150,cap,0,1.075,-.286,q,r=.058,puff=.030,**K); L.box(.40,.70,.02,'satin:58-60-64',0,.79,-.325,q,r=.01)
    if not fine:
        [L.box(.052,.045,.42,'plastic:54-52-50',a*.245,.635,.0) for a in arms]; [L.box(.022,.33,.022,metal,a*.17,.165,b) for a in (-1,1) for b in (-.18,.17)]; return
    if pocket: L.soft(.36,.24,.03,mat,0,.62,-.325,q,r=.012); L.box(.15,.18,.006,'paint:beige',.05,.76,-.333,q@rotZ(.05))
    for a in arms: L.soft(.052,.045,.42,'plastic:54-52-50',a*.245,.635,.0,r=.015); L.box(.034,.19,.05,metal,a*.245,.52,-.12,r=.005); L.box(.034,.10,.05,metal,a*.245,.57,.13,r=.005); L.box(.030,.012,.06,metal,a*.245,.661,.13,r=.003)
    for a in (-1,1): L.tube([(a*.17,.33,.18),(a*.17,.012,.16)],.012,metal,8); L.tube([(a*.17,.33,-.16),(a*.17,.012,-.20)],.012,metal,8)
    L.tube([(-.21,.33,.18),(.21,.33,.18)],.013,metal,8); L.tube([(-.21,.33,-.16),(.21,.33,-.16)],.013,metal,8)
def cabin(g,rows=9,z0=.67,front=3.2,pitch=.86,mat='tweed:blue,navy,sky',cap='linen:cream',wall='paint:214-206-190',carpet='carpet_grey',curtain_='plain:rust',win=None,em=1.6,keep=(),night=False,seats=3,fine=3):
    """the inside of an airliner of the seventies, aisle along z, everybody looks towards +z; the first row sits at z0-.35, the next ones behind it (towards -z). Gives back seat(row,place) -> (x,y,z) for a person; places -3 -2 -1 | 1 2 3 from the left window to the right.
    win: what is seen through the windows: 'day' 'evening' 'night' or a picture. light: s.lamp under the ceiling and s.softbox. keep: rows without seats"""
    G_=Loc(g,(0,0,0)); z1=z0-rows*pitch-1.; zf=z0+front; R=1.80; cy=.92; ri=lambda a: (R*np.cos(a),cy+1.24*np.sin(a)); M=g.m
    g.box(3.5,.05,zf-z1,carpet,0,-.025,(zf+z1)/2); 
    for a0,a1,m in ((-.72,.62,wall),(np.pi-.62,np.pi+.72,wall),(1.02,np.pi-1.02,'paint:226-222-212')): A=np.linspace(a0,a1,12); g.grid(np.array([[(*ri(a),z) for z in np.linspace(zf,z1,24)] for a in A]),m)
    M.n.get('cabsky') or picmat(g,_sky(kind=win) if isinstance(win,str) else win if win is not None else _sky(night),'cabsky',em=em if not night else .5); M.n.get('cablit') or M.add('cablit',(.6,.6,.58),.4,.04,em=(2.1,1.9,1.55),type=9)
    for sg in (-1,1):   # hat rack with a rounded edge, light under it, small service plates
        P=[(1.62,1.72),(1.30,1.60),(1.12,1.585),(1.03,1.63),(1.02,1.72),(1.08,1.79),(1.30,1.86),(1.10,1.96),(.95,2.05)]; X=np.array([[(sg*x,y,z) for z in (zf,z1)] for x,y in curve([(*p,0) for p in P],34)[:,:2]]); g.grid(X,'paint:206-200-186'); g.box(.018,.05,zf-z1,'steel_brushed',sg*1.018,1.68,(zf+z1)/2,r=.006); g.box(.05,.014,zf-z1,'cablit',sg*1.50,1.63,(zf+z1)/2)
        for k in range(rows): z=z0-k*pitch-.10; g.soft(.30,.022,.16,'plastic:200-196-186',sg*1.22,1.585,z,rotZ(sg*.14),r=.008); [g.lathe([[0,0],[.016,0],[.018,.006],[.010,.012]],'steel_brushed',(sg*(1.14+.08*j),1.575,z),12,rotX(np.pi)) for j in range(3)]
        for z in np.arange(z0+pitch*2.6,z1+.4,-pitch*.62):   # windows
            a=.20; x,y=ri(a if sg>0 else np.pi-a); Q=rotY(-sg*np.pi/2)@rotX(.287); p=np.array([x-sg*.012,y,z]); pane(G_,.25,.35,.10,'cabsky',p,Q,.004); ringframe(G_,.25,.35,.10,.045,'plastic:216-210-196',p,Q,.022); h=.35*[.12,.45,.12,.75,.2][int(abs(z*7))%5]; pane(G_,.245,h,.03,'plastic:226-220-206',p+Q@np.array([0,.175-h/2,0]),Q,.007)
        g.box(.05,.09,zf-z1,'steel_brushed',sg*1.755,.70,(zf+z1)/2)
    g.box(.62,.030,zf-z1,'cablit',0,2.155,(zf+z1)/2) if not night else g.box(.62,.030,zf-z1,'paint:200-196-186',0,2.155,(zf+z1)/2); [g.box(.04,.05,zf-z1,'paint:206-200-186',sg*.34,2.14,(zf+z1)/2,r=.01) for sg in (-1,1)]
    zz=z1+.02; [g.box(1.25,2.5,.05,'paper_oval:rust' if False else 'walnut',sg*1.12,1.1,zz) for sg in (-1,1)]; g.box(1.1,.40,.05,'walnut',0,2.02,zz); curtain(g,0,zz+.03,.98,1.82,.02,mat=curtain_,folds=9); M.n.get('exits') or M.add('exits',(.3,.1,.05),.5,.04,em=(2.0,.28,.10),type=9); g.box(.34,.10,.03,'exits',0,1.98,zz+.04)
    xs=(1.49,1.01,.53)[3-seats:] if seats==3 else (1.40,.90)[:seats]
    for k in range(rows):
        if k in keep: continue
        for sg in (-1,1): [airseat(g,sg*x,z0-k*pitch-.35,0.,0.,mat,cap,arms=((-1,1) if j==0 else ((-sg,) if sg>0 else (1,))),fine=k<fine) for j,x in enumerate(xs)]
    return lambda row,place: (float(np.sign(place)*xs[len(xs)-abs(int(place))]),-.02,z0-row*pitch-.35)
def _sky(night=False,kind=None):   # the sky as it is seen from high above: a floor of clouds, a bright edge
    import cv2; from stuff import tn; h,w=360,300; kind=kind or ('night' if night else 'day'); y,x=np.mgrid[0:h,0:w].astype(np.float32); hz=h*.46; T=dict(day=((74,122,182),(196,214,226),(250,250,250),(132,152,180)),evening=((44,58,104),(236,150,92),(238,176,140),(70,72,108)),night=((7,12,24),(26,36,54),(46,56,74),(12,17,28)))[kind]; T=[np.array(c,np.float32) for c in T]; k=np.clip((hz-y)/hz,0,1)[...,None]**.7; o=T[1]*(1-k)+T[0]*k; n=tn(1024,300,6,7); d=1/np.maximum((y-hz)/h,.012); u=((x-w/2)*d*.42+500)%1024; v=(d*46)%1024; c=cv2.remap(n,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); c=np.clip((c-.30)*1.9,0,1)[...,None]; f=T[3]*(1-c)+T[2]*c; far=np.exp(-np.clip(y-hz,0,None)/(h*.10))[...,None]; f=f*(1-far)+T[1]*far; o=np.where((y>hz)[...,None],f,o); return np.clip(cv2.GaussianBlur(o,(0,0),1.6),0,255).astype(np.uint8)
