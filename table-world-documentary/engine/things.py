# things.py - furniture and things with real detail; every one stands on y=0 (or on the height you give), its front looks along +z before turning. Colours are names from stuff.py or your own.
import numpy as np, cv2
from shape import *
nv=lambda v: np.asarray(v,float)/np.linalg.norm(v)
def picmat(g,im,name=None,**l):   # a picture (RGB array) as a colour of its own; em=.. makes it shine (screens)
    M=g.m; name=name or f'pic{len(M.a)}'; em=l.pop('em',0.); i=M.add(name,(1.,1.,1.),l.pop('rough',.5),l.pop('f0',.04),em=(em,)*3,type=9 if em else 0); M.x[i]=dict(atex=M.X.pic(im),**l); return name
# ---------------------------------------------------------------- chairs
def office_chair(g,x,z,ry=0.,y=0.,mat='leather_black',metal='steel_brushed',high=True,seed=0):
    L=Loc(g,(x,y,z),ry); h=.46
    for k in range(5): a=k*2*np.pi/5+.3+seed; d=np.array([np.sin(a),0,np.cos(a)]); L.tube([(0,.13,0),tuple(d*.17+[0,.125,0]),tuple(d*.30+[0,.085,0])],[.028,.022,.016],metal,8); L.lathe([[.0,-.018],[.026,-.018],[.030,-.010],[.030,.010],[.026,.018],[0,.018]],'plastic:black',tuple(d*.30+[0,.032,0]),14,rotY(a)@rotZ(np.pi/2)); L.lathe([[.020,0],[.022,.03],[.012,.045]],'plastic:black',tuple(d*.30+[0,.05,0]),12)
    L.tube([(0,.13,0),(0,.30,0)],.026,'plastic:black',12); L.tube([(0,.28,0),(0,h-.07,0)],.014,metal,12); L.box(.30,.03,.26,'plastic:black',0,h-.075,0,r=.008); L.soft(.52,.10,.50,mat,0,h-.01,.02,r=.045,puff=.022); H=.74 if high else .46
    bk=rotX(-.14); L.soft(.50,H,.09,mat,0,h+.10+H/2,-.27-.07*(H/2+.05),bk,r=.042,puff=.028)
    if high: [L.soft(.46,.022,.03,mat,0,h+.12+f*H,-.225-.14*(f*H),bk,r=.010) for f in (.30,.56,.80)]
    for s in (-1,1): P=curve([(s*.20,h-.05,.02),(s*.29,h-.03,.03),(s*.305,h+.10,.05),(s*.30,h+.20,.10),(s*.30,h+.215,-.02),(s*.29,h+.205,-.17),(s*.23,h+.16,-.26)],26); L.tube(P,.014,metal,10); L.soft(.060,.028,.25,'plastic:black',s*.30,h+.235,.02,r=.013)
def wood_chair(g,x,z,ry=0.,y=0.,mat='walnut',seat='leather_brown',style=0):   # a dining chair with a bent back
    L=Loc(g,(x,y,z),ry); h=.455
    for s in (-1,1): L.tube([(s*.20,0,.19),(s*.195,h-.03,.17)],[.013,.019],mat,10); L.tube(curve([(s*.19,0,-.24),(s*.185,h*.6,-.19),(s*.185,h,-.19),(s*.19,h+.22,-.225),(s*.195,h+.42,-.29)],18),np.linspace(.014,.013,18)+.006*np.sin(np.linspace(0,np.pi,18)),mat,10); L.tube([(s*.195,h-.05,.17),(s*.19,h-.05,-.19)],.013,mat,8); L.tube([(s*.197,.16,.18),(s*.188,.16,-.21)],.009,mat,8)
    L.tube([(-.195,h-.05,.17),(.195,h-.05,.17)],.013,mat,8); L.tube([(-.188,h-.05,-.19),(.188,h-.05,-.19)],.013,mat,8); L.soft(.44,.05,.42,seat,0,h,-.01,r=.022,puff=.018)
    u=np.linspace(-1,1,13); tops=((h+.40,.10),) if style==0 else ((h+.40,.055),(h+.27,.045),(h+.15,.045))
    for yy,w in tops: X=[[(x_*.205,yy+dy*w/2,-.215-.62*(yy-h)*.18-.018+.035*(1-x_*x_)*-1+o_) for x_ in u] for dy,o_ in ((-1,0),(1,0),(1,.018),(-1,.018),(-1,0))]; L.grid(np.array(X),mat,smooth=False)
def stool(g,x,z,h=.46,y=0.,mat='pine',seed=0): L=Loc(g,(x,y,z),seed*1.7); L.lathe([[0,h-.035],[.155,h-.035],[.165,h-.025],[.165,h-.008],[.155,h],[0,h]],mat,seg=28); [L.tube([(np.cos(a)*.17,0,np.sin(a)*.17),(np.cos(a)*.11,h-.03,np.sin(a)*.11)],[.013,.017],mat,8) for a in np.arange(4)*np.pi/2+.4]; [L.tube([(np.cos(a)*.145,h*.42,np.sin(a)*.145),(np.cos(a+np.pi/2)*.145,h*.42,np.sin(a+np.pi/2)*.145)],.008,mat,6) for a in np.arange(4)*np.pi/2+.4]
def armchair(g,x,z,ry=0.,y=0.,mat='leather_brown',leg='walnut',w=.86,seats=1,piping=None):   # armchair, or a sofa with several seats
    L=Loc(g,(x,y,z),ry); W=w+(seats-1)*.62; iw=W-.36
    L.soft(W-.04,.22,.78,mat,0,.23,0,r=.035); [L.soft(iw/seats-.01,.17,.66,mat,-iw/2+(i+.5)*iw/seats,.40,.07,r=.055,puff=.035) for i in range(seats)]
    [L.soft(iw/seats-.01,.50,.19,mat,-iw/2+(i+.5)*iw/seats,.66,-.255,rotX(-.17),r=.070,puff=.045) for i in range(seats)]; L.soft(W-.02,.70,.16,mat,0,.50,-.345,rotX(-.10),r=.060)
    for s in (-1,1): L.soft(.19,.42,.80,mat,s*(W/2-.095),.39,.0,r=.060); L.lathe([[0,-.40],[.085,-.40],[.098,-.385],[.102,0],[.098,.385],[.085,.40],[0,.40]],mat,(s*(W/2-.095),.60,.0),24,rotX(np.pi/2))
    for sx in (-1,1):
        for sz in (-1,1): L.lathe([[.014,0],[.026,.10],[.030,.13]],leg,(sx*(W/2-.10),0,sz*.31),12)
def cushion2(g,x,y,z,mat='velvet:rust',s=.42,rot=None): g.soft(s,s,.10,mat,x,y,z,rot,r=.045,puff=.055)
# ---------------------------------------------------------------- tables and cupboards
def desk(g,x,z,ry=0.,y=0.,w=1.7,d=.82,h=.76,mat='mahogany_gloss',body=None,handle='brass_brushed',pad='leather_green',legs=False):   # writing desk with two drawer boxes; the one who sits is at -z
    L=Loc(g,(x,y,z),ry); body=body or mat; L.box(w,.036,d,mat,0,h-.018,0,r=.006); L.box(w-.05,.018,d-.05,body,0,h-.045,0,r=.003)
    if pad: L.box(w*.46,.004,d*.56,pad,0,h+.002,-.08,r=.0015)
    if legs: [L.tube([(sx*(w/2-.07),0,sz*(d/2-.07)),(sx*(w/2-.09),h-.05,sz*(d/2-.09))],[.016,.026],body,12) for sx in (-1,1) for sz in (-1,1)]; L.box(w-.20,.11,d-.20,body,0,h-.105,0,r=.004); [(L.box(.44,.085,.016,body,s*.36*w/1.7*1.0,h-.105,-(d/2-.10)-.004,r=.004),L.lathe([[.004,0],[.006,.012],[.013,.018],[.010,.026],[0,.028]],handle,(s*.36*w/1.7,h-.105,-(d/2-.10)-.012),12,rotX(-np.pi/2))) for s in (-1,1)]; return
    b=.44
    for s in (-1,1):
        cx=s*(w/2-b/2-.03); L.box(b,h-.12,d-.10,body,cx,(h-.055)/2+.032,0,r=.004); L.box(b+.02,.06,d-.08,body,cx,.03,0,r=.004); L.box(b-.10,h-.24,.010,body,cx,(h-.05)/2+.03,d/2-.047,r=.004)
        for k in range(3): hh=(h-.17)/3; yy=.085+hh*(k+.5); L.box(b-.05,hh-.02,.018,body,cx,yy,-(d/2-.05)-.006,r=.005); L.tube(arc((cx,yy,-(d/2-.05)-.016),.045,200,340,9)*[1,1,1]+[0,.012,0],.0042,handle,8); [L.lathe([[0,0],[.010,0],[.010,.004],[.005,.008]],handle,(cx+a*.043,yy,-(d/2-.05)-.013),10,rotX(-np.pi/2)) for a in (-1,1)]
    L.box(w-2*b-.05,h-.16,.020,body,0,(h-.05)/2+.05,d/2-.10,r=.003); L.box(w-2*b-.07,.085,.018,body,0,h-.105,-(d/2-.05),r=.004)
def side_table(g,x,z,r=.26,h=.55,y=0.,mat='walnut_gloss'): L=Loc(g,(x,y,z)); L.lathe([[0,h-.022],[r-.01,h-.022],[r,h-.014],[r,h-.006],[r-.008,h],[0,h]],mat,seg=40); L.lathe([[.016,.10],[.020,.22],[.013,h*.6],[.022,h-.02]],mat,seg=16); [L.tube(curve([(0,.16,0),(np.cos(a)*r*.45,.11,np.sin(a)*r*.45),(np.cos(a)*r*.85,.012,np.sin(a)*r*.85)],10),[.016]*4+[.014]*3+[.012]*3,mat,8) for a in np.arange(3)*2.094]
def cabinet(g,x,z,ry=0.,y=0.,w=.48,h=1.32,d=.60,n=4,mat='paint_green',handle='steel_brushed'):   # steel filing cabinet
    L=Loc(g,(x,y,z),ry); L.box(w,h-.04,d,mat,0,h/2+.02,0,r=.006); L.box(w-.04,.05,d-.05,'paint:black',0,.025,0)
    for k in range(n): hh=(h-.10)/n; yy=.07+hh*(k+.5); L.box(w-.035,hh-.018,.014,mat,0,yy,d/2+.005,r=.004); L.box(.16,.012,.026,handle,0,yy+hh*.10,d/2+.022,r=.005); L.box(.075,.040,.004,handle,0,yy+hh*.27,d/2+.014); L.box(.064,.030,.003,'paint:cream',0,yy+hh*.27,d/2+.0165)
BOOK=('142-40-30','36-62-92','58-88-60','176-132-60','88-30-44','214-202-176','54-50-48','150-84-44','104-112-120','186-160-116','32-74-78','120-24-20')
def books(g,at,w,h=.26,d=.19,seed=0,fill=.93,R=None,mats=None):   # a row of books from place `at` (left lower front) to the right along +x
    r=np.random.default_rng(seed); L=Loc(g,at,R=np.eye(3) if R is None else R); x=0.; mats=mats or [f'linen:{c}' for c in BOOK]; run=None
    while x<w*fill:
        if r.random()<.10 and x<w*.7: n=int(r.integers(2,5)); yy=0.; ww=r.uniform(.20,.26); [(lambda t,m,q: (L.box(ww-q,t,d*.9,m,x+ww/2,yy_+t/2,-d*.47,rotY(r.uniform(-.06,.06)),r=.002)))(t,mats[int(r.integers(len(mats)))],r.uniform(0,.03)) for t,yy_ in zip(*(lambda T:(T,np.r_[0,np.cumsum(T)[:-1]]))(r.uniform(.020,.045,n)))]; x+=ww+.01; continue
        if run is None or r.random()<.45: run=(mats[int(r.integers(len(mats)))],r.uniform(.68,.98),r.uniform(.018,.046),r.uniform(.78,1.))
        m,hh,t,dd=run; hh=h*hh*(1+.0*r.random()); lean=rotZ(-r.uniform(.10,.20)) if r.random()<.05 else None
        if x+t>w: break
        L.box(t-.0012,hh,d*dd,m,x+t/2,hh/2,-d*dd/2-.004,lean,r=.0022)
        if t>.022: [L.box(t-.0002,.0045,.002,'metal:206-160-82' if r.random()<.5 else 'paint:cream',x+t/2,hh*f,-.0035,lean) for f in ((.80,.72) if r.random()<.6 else (.84,.16))]; r.random()<.5 and L.box(t*.62,hh*.20,.0016,'paint:cream' if r.random()<.5 else 'paint:black',x+t/2,hh*.52,-.0032,lean)
        x+=t+(.03 if lean is not None else .0004)
def bookcase(g,x,z,ry=0.,y=0.,w=2.4,h=2.3,d=.30,mat='walnut',rows=6,cols=3,seed=0,fill=.93,extra=True):
    L=Loc(g,(x,y,z),ry); r=np.random.default_rng(seed); L.box(w,.09,d,mat,0,.045,0,r=.004); L.box(w+.05,.05,d+.04,mat,0,h-.025,.01,r=.008); L.box(w,h-.1,.012,mat,0,h/2,-d/2+.006); hh=(h-.16)/rows; cw=w/cols
    for c in range(cols+1): L.box(.028,h-.10,d,mat,-w/2+c*cw+(.014 if c==0 else -.014 if c==cols else 0),h/2+.02,0,r=.003)
    for k in range(rows):
        yy=.09+k*hh; k and L.box(w-.03,.022,d-.012,mat,0,yy+.011,.004,r=.003); b=yy+(.022 if k else 0)
        for c in range(cols):
            x0=-w/2+c*cw+.024; q=r.random(); sd=int(r.integers(1e6))
            if extra and q<.10: jug(L,(x0+cw*.3,b,.0),.75*hh,sd); books(g,L.at((x0+cw*.55,b,d*.40)),cw*.38,hh-.05,d*.72,sd,fill,L.R)
            elif extra and q<.17: box_file(L,x0+.02,b,d*.34,n=int(r.integers(3,6)),h=min(.30,hh-.05)); 
            else: books(g,L.at((x0,b,d*.40)),cw-.05,hh-.045,d*.74,sd,fill if q<.75 else r.uniform(.55,.85),L.R)
def jug(L,p,h=.24,seed=0): k=['clay','brass_brushed','gloss:teal','gloss:cream','gloss:rust'][seed%5]; pr=[[0,0],[.20,0],[.30,.12],[.36,.34],[.30,.60],[.14,.76],[.13,.88],[.18,1.],[.15,.99]] if seed%2 else [[0,0],[.16,0],[.20,.05],[.34,.30],[.38,.50],[.28,.74],[.20,.80],[.22,.92],[.19,.92]]; c=curve(pr,28); L.lathe(c*h,k if k!='clay' or 'clay' in L.g.m.n else 'paint:rust',p,28,cap=False)
def box_file(L,x,y,z,n=4,h=.30,seed=0):
    for i in range(n): t=.062; L.box(t-.003,h,.25,['paint:charcoal','paint:blue','paint:grey'][seed%3],x+i*t+t/2,y+h/2,z-.13,r=.003); L.box(t*.62,h*.30,.002,'paint:cream',x+i*t+t/2,y+h*.62,z-.004); L.lathe([[.009,-.002],[.011,0],[.009,.002]],'steel_brushed',(x+i*t+t/2,y+h*.20,z-.003),12,rotX(np.pi/2),cap=False)
def cardboard(g,x,z,ry=0.,y=0.,w=.40,h=.27,d=.33,files=True,seed=0):   # a box for papers, open or with a lid
    L=Loc(g,(x,y,z),ry); m='paint:176-132-88'; t=.005
    for s in (-1,1): L.box(t,h,d,m,s*(w/2-t/2),h/2,0); L.box(w,h,t,m,0,h/2,s*(d/2-t/2)); L.soft(.09,.030,.004,'paint:black',0,h*.70,s*(d/2+.0006),r=.0018)
    L.box(w,t,d,m,0,t/2,0); r=np.random.default_rng(seed)
    if files: [L.box(w-.035,h-.04+r.uniform(-.02,.025),.004+.004*r.random(),['paint:cream','paint:white','paint:beige'][int(r.integers(3))],r.uniform(-.004,.004),h/2,-d/2+.02+k*(d-.04)/15,rotX(r.uniform(-.05,.05))) for k in range(16)]
    else: L.box(w+.012,.05,d+.012,m,0,h-.012,0,r=.003)
# ---------------------------------------------------------------- lamps: each gives back the place of its bulb
def tulip_lamp(g,x,z,y=.76,ry=0.,k=1.,metal='brass_brushed',on=1.6):   # own design: a bowed stem, a glass bell that hangs
    L=Loc(g,(x,y,z),ry); L.lathe(np.array([[0,0],[.075,0],[.080,.006],[.074,.014],[.052,.020],[.030,.028],[.014,.045]])*k,metal,seg=36); P=curve([(0,.03,0),(-.02,.16,0),(-.03,.30,0),(.02,.42,0),(.11,.44,0),(.155,.385,0)],36)*k; L.tube(P,np.linspace(.0085,.006,36)*k,metal,12); c=P[-1]; L.lathe(np.array([[.010,.035],[.026,.020],[.030,.0]])*k,metal,tuple(c),24); th=np.linspace(0,2*np.pi,49); X=[]
    for f in np.linspace(0,1,12): q=(.028+.055*np.sin(f*1.9)**1.1+.018*f**4)*(1+.10*f**6*np.cos(6*th))*k; X.append(np.stack([c[0]+q*np.cos(th),c[1]-.012*k-.115*k*f*(1+.05*f**5*np.cos(6*th)),c[2]+q*np.sin(th)],-1))
    sh=f'shade{on:.2f}'; 
    if sh not in g.m.n: i=g.m.add(sh,(.80,.76,.68),.45,.045,em=(on*1.0,on*.80,on*.52),type=22,p=(-.035,.06,0,0)); g.m.x[i]=dict(trans=.6)
    X=np.array(X); v=(X[...,1]-c[1]); L.grid(X,sh,uv=np.stack([0*v,v],-1)); b=(c[0],c[1]-.065*k,c[2]); L.lathe([[0,-.022*k],[.016*k,-.012*k],[.018*k,.004*k],[.010*k,.024*k],[0,.026*k]],'bulb',b,14); return tuple(L.at(b))
def bank_lamp(g,x,z,y=.76,ry=0.,on=1.2,shade='30-110-66',metal='brass_brushed'):   # the long glass shade of banks and libraries
    L=Loc(g,(x,y,z),ry); L.soft(.20,.022,.12,metal,0,.011,0,r=.010); L.lathe([[.018,.02],[.010,.05],[.008,.22],[.012,.27],[.008,.30]],metal,seg=16); L.tube([(-.10,.30,0),(.10,.30,0)],.005,metal,8); m=f'bshade:{shade}:{on}'
    if m not in g.m.n: c=(np.array([float(v) for v in shade.split('-')])/255)**2.2; i=g.m.add(m,tuple(c),.12,.06,em=tuple(c*on*3.0),type=22,p=(.0,.10,0,0)); g.m.x[i]=dict(coat=1.,crough=.05,flags=1)
    a=np.linspace(-.35,np.pi+.35,15); X=np.array([[(u*.125,.300+.058*np.sin(q)*(1-.10*abs(u)**6),.058*1.25*np.cos(q)*(1-.10*abs(u)**6)) for u in np.linspace(-1,1,13)] for q in a]); L.grid(X,m,uv=np.stack([X[...,0],X[...,1]-.33],-1)); X2=X*[.985,1,.93]-[0,.004,0]; L.grid(X2,'glow:cream',uv=np.zeros(X2.shape[:2]+(2,))); return tuple(L.at((0,.285,0)))
def arm_lamp(g,x,z,y=.76,ry=0.,mat='gloss:black',on=2.,a1=.9,a2=-.55):   # a jointed work lamp
    L=Loc(g,(x,y,z),ry); L.lathe([[0,0],[.085,0],[.090,.008],[.086,.020],[.030,.030],[0,.030]],mat,seg=32); p=np.array([0,.03,0.]); q=p+.32*np.array([np.sin(a1-np.pi/2+.35),np.cos(a1-np.pi/2+.35),0]); e=q+.30*np.array([np.sin(np.pi/2+a2),np.cos(np.pi/2+a2),0]); [L.tube([tuple(p+[0,0,s]),tuple(q+[0,0,s])],.0045,'steel_brushed',8) for s in (-.012,.012)]; [L.tube([tuple(q+[0,0,s]),tuple(e+[0,0,s])],.0045,'steel_brushed',8) for s in (-.012,.012)]; [L.lathe([[0,-.020],[.013,-.020],[.013,.020],[0,.020]],mat,tuple(c),14,rotX(np.pi/2)) for c in (p,q,e)]; R=rotZ(.35); L.lathe([[.020,.05],[.030,.045],[.034,.02],[.060,-.03],[.080,-.075],[.078,-.075],[.055,-.028],[.028,.02]],mat,tuple(e+R@np.array([.02,-.01,0])),32,R,cap=False); b=e+R@np.array([.02,-.035,0]); L.lathe([[0,-.030],[.022,-.016],[.024,.004],[.012,.026]],'bulb',tuple(b),14,R); return tuple(L.at(b))
def shade_lamp(g,x,z,y=0.,h=1.6,r=.22,on=1.0,col=(1.,.78,.48),stand='brass_brushed',base='marble_dark',tall=True):   # floor lamp, or a table lamp (tall=False)
    L=Loc(g,(x,y,z)); m=f'lshade{on:.2f}{r:.2f}{col[1]:.2f}'; H=.62*r/.22*.46
    if m not in g.m.n: g.m.add(m,(.72,.64,.50),.9,.03,em=tuple(np.array(col)*on),type=22,p=(H*.45,H*.55,0,0)); 
    if tall: L.lathe([[0,0],[.14,0],[.15,.010],[.145,.026],[.03,.036],[0,.036]],base,seg=36); L.tube([(0,.03,0),(0,h-H*.4,0)],.009,stand,12); L.lathe([[.009,h*.52],[.018,h*.53],[.018,h*.545],[.009,h*.555]],stand,seg=16)
    else: L.lathe(curve([[0,0],[.075,0],[.080,.012],[.045,.030],[.050,.09],[.085,.17],[.070,.26],[.026,h-H-.03],[.012,h-H*.5]],30),base,seg=32,cap=False)
    y0=h-H; th=np.linspace(0,2*np.pi,41); X=np.array([np.stack([(r*(1-.30*f))*np.cos(th),y0+H*f+0*th,(r*(1-.30*f))*np.sin(th)],-1) for f in np.linspace(0,1,8)]); L.grid(X,m,uv=np.stack([0*X[...,1],X[...,1]-y0],-1)); [L.tube(np.stack([(q)*np.cos(th),yy+0*th,(q)*np.sin(th)],-1),.0035,stand,6) for q,yy in ((r,y0),(r*.70,y0+H))]; b=(0,y0+H*.45,0); L.lathe([[0,-.03],[.026,-.012],[.028,.008],[.012,.035]],'bulb',b,14); return tuple(L.at(b))
def pendant(g,x,z,y=2.9,drop=.7,r=.20,mat='gloss:black',on=2.,inner=True):   # a hanging lamp with a metal bell
    L=Loc(g,(x,y,z)); L.tube([(0,0,0),(0,-drop+.10,0)],.004,'paint:black',6); L.lathe([[0,0],[.045,0],[.04,-.02],[0,-.03]],mat,seg=20); c=np.array([[.018,.12],[.03,.10],[.035,.06],[.09,.02],[.16,-.05],[.20,-.12]])*[r/.2,1]; L.lathe(curve(c,20),mat,(0,-drop,0),40,cap=False); inner and L.lathe(curve(c*[.97,1]-[0,.004],20),'glow:cream',(0,-drop,0),40,cap=False); b=(0,-drop-.045,0); L.lathe([[0,-.035],[.026,-.016],[.028,.006],[.014,.04]],'bulb',b,16); return tuple(L.at(b))
def tube_light(g,x,z,y=2.9,L_=1.2,ry=0.,on=3.2,mat='paint:white'): L=Loc(g,(x,y,z),ry); L.box(L_+.04,.045,.11,mat,0,-.022,0,r=.006); g.m.n.get('tubeon') or g.m.add('tubeon',(.6,.62,.62),.4,.04,em=(on*.96,on,on*.98),type=9); [L.tube([(-L_/2,-.06,s*.028),(L_/2,-.06,s*.028)],.013,'tubeon',10) for s in (-1,1)]; return tuple(L.at((0,-.08,0)))
# ---------------------------------------------------------------- on the wall
def frame(g,x,y,z,w=.5,h=.4,ry=0.,pic=None,mat='walnut',mount=.04,rim=.035,gilt=False):   # a framed picture; pic: a name of a colour or a picture array
    L=Loc(g,(x,y,z),ry); m='brass_brushed' if gilt else mat; W,H=w+2*mount,h+2*mount; p=pic if isinstance(pic,str) or pic is None else picmat(g,pic,rough=.35)
    for s in (-1,1): L.box(W+2*rim,rim,.028,m,0,s*(H/2+rim/2),.014,r=.007); L.box(rim,H,.028,m,s*(W/2+rim/2),0,.014,r=.007)
    L.box(W,H,.006,'paint:cream',0,0,.004); p and L.picture(w,h,p,(0,0,.0085)); return L
def clock_face(n=512,kind=0,h=10,m=9,s=None):   # a dial: own drawings
    im=np.full((n,n,3),(236,230,214),np.uint8); c=n//2; q=lambda a,r:(int(c+np.sin(a)*r*n),int(c-np.cos(a)*r*n)); ink=(30,28,26)
    for k in range(60): a=k*np.pi/30; five=k%5==0; cv2.line(im,q(a,.445),q(a,.39 if five else .425),ink,7 if five else 2,cv2.LINE_AA)
    if kind==0: [cv2.putText(im,t,(int(c+np.sin(k*np.pi/6)*.32*n)-12*len(t),int(c-np.cos(k*np.pi/6)*.32*n)+14),cv2.FONT_HERSHEY_TRIPLEX,1.25,ink,2,cv2.LINE_AA) for k,t in ((12,'12'),(3,'3'),(6,'6'),(9,'9'),(1,'1'),(2,'2'),(4,'4'),(5,'5'),(7,'7'),(8,'8'),(10,'10'),(11,'11'))]
    ah,am=(h%12+m/60)*np.pi/6,m*np.pi/30; cv2.line(im,q(ah+np.pi,.05),q(ah,.23),ink,13,cv2.LINE_AA); cv2.line(im,q(am+np.pi,.06),q(am,.36),ink,8,cv2.LINE_AA)
    if s is not None: a=s*np.pi/30; cv2.line(im,q(a+np.pi,.08),q(a,.38),(170,36,24),3,cv2.LINE_AA)
    cv2.circle(im,(c,c),12,ink,-1,cv2.LINE_AA); return im
def clock(g,x,y,z,r=.17,ry=0.,h=10,m=9,s=22,mat='gloss:black',kind=0): L=Loc(g,(x,y,z),ry); L.lathe([[r*.90,.034],[r*.94,.044],[r*1.02,.040],[r*1.06,.022],[r*1.04,0],[0,0]],mat,(0,0,0),56,rotX(np.pi/2),cap=False); L.disc(r*.895,picmat(g,clock_face(512,kind,h,m,s),rough=.5),(0,0,.033),seg=56)
def corkboard(g,x,y,z,w=1.2,h=.85,ry=0.,n=9,seed=0,pics=(),mat='pine'):   # a pin board with papers
    L=Loc(g,(x,y,z),ry); r=np.random.default_rng(seed); 
    if 'corkb' not in g.m.n: g.m.make('corkb','sand_t',tone=(.62,.44,.30),size=.8)
    L.box(w,h,.014,'corkb',0,0,.007); [L.box(w+.05,.028,.026,mat,0,s*(h/2+.012),.013,r=.004) for s in (-1,1)]; [L.box(.028,h,.026,mat,s*(w/2+.012),0,.013,r=.004) for s in (-1,1)]
    for k in range(n):
        a,b=((k%5)+.5)/5+r.uniform(-.05,.05),((k//5)+.5)/max(1,(n+4)//5)+r.uniform(-.06,.06); pw=r.uniform(.12,.20); ph=pw*r.uniform(.75,1.4); m=pics[k%len(pics)] if len(pics) and r.random()<.75 else ['paint:cream','paint:white','paint:yellow','paint:sky'][int(r.integers(4))]; q=(-w/2+a*w,-h/2+b*h,.016+.0012*k); R=rotZ(r.uniform(-.10,.10)); L.box(pw+.012,ph+.012,.001,'paint:white',*q,R); L.picture(pw,ph,m,(q[0],q[1],q[2]+.0012),R); L.lathe([[.003,0],[.007,.006],[.007,.010],[0,.012]],['gloss:red','gloss:yellow','gloss:blue'][k%3],(q[0],q[1]+ph*.44,q[2]+.001),12,rotX(np.pi/2))
def radiator(g,x,z,ry=0.,y=.10,w=.9,h=.56,mat='gloss:cream'): L=Loc(g,(x,y,z),ry); n=int(w/.065); [L.soft(.050,h,.11,mat,-w/2+(i+.5)*w/n,h/2,.08,r=.022,k=3,n=2) for i in range(n)]; [L.tube([(-w/2-.05,yy,.08),(w/2+.05,yy,.08)],.013,mat,8) for yy in (.06,h-.06)]; L.tube([(w/2+.05,.06,.08),(w/2+.05,-.1,.08)],.011,mat,8)
def curtain(g,x,z,w=.7,h=2.3,y=.05,ry=0.,mat='velvet:wine',folds=7,depth=.055,seed=0,gather=0.,trans=.25):   # a hanging cloth in folds; gather: how much it is drawn together half-way
    L=Loc(g,(x,y,z),ry); r=np.random.default_rng(seed); n=folds*14+1; u=np.linspace(0,1,n); ph=np.cumsum(1+.5*r.normal(size=n)*.4); ph=ph/ph[-1]*folds*2*np.pi; X=[]
    for f in np.linspace(0,1,15): k=1-gather*np.exp(-((f-.42)/.22)**2); a=depth*(.62+.38*(1-f))*(1+.12*np.sin(ph*.31+f*2)); X.append(np.stack([(u-.5)*w*k+a*.32*np.sin(2*ph),f*h+0*u,a*np.sin(ph+.5*np.sin(f*3+ph*.13))],-1))
    X=np.array(X); m=mat+'|hang'
    if m not in g.m.n: g.m.make(m,mat,trans=trans)
    U=np.stack([np.repeat((u*w*2.1)[None],15,0),X[...,1]],-1); L.grid(X,m,uv=U); return L
def rail(g,x,y,z,w=2.,ry=0.,mat='brass_brushed'): L=Loc(g,(x,y,z),ry); L.tube([(-w/2,0,0),(w/2,0,0)],.013,mat,10); [L.lathe([[0,-.03],[.024,-.015],[.024,.015],[0,.03]],mat,(s*(w/2+.02),0,0),14,rotZ(np.pi/2)) for s in (-1,1)]
def blind(g,x,y,z,w=1.2,h=1.4,ry=0.,open_=.6,mat='paint:cream',n=None):   # slats
    L=Loc(g,(x,y,z),ry); n=n or int(h/.042); [L.box(w,.0022,.044,mat,0,-h/2+(i+.5)*h/n,0,rotX(open_)) for i in range(n)]; [L.tube([(s*w*.36,-h/2,.0),(s*w*.36,h/2,.0)],.0016,mat,4) for s in (-1,1)]; L.box(w+.02,.035,.05,mat,0,h/2+.02,0,r=.005)
# ---------------------------------------------------------------- small things
def typewriter(g,x,z,y=.76,ry=0.,mat='gloss:46-60-58',paper=True):
    L=Loc(g,(x,y,z),ry); g.m.n.get('keyw') or g.m.make('keyw','gloss:cream'); L.soft(.36,.05,.34,mat,0,.035,0,r=.018); L.soft(.35,.085,.15,mat,0,.095,-.075,rotX(.12),r=.028); L.box(.24,.012,.10,'paint:black',0,.075,.075,rotX(.30))
    for r_ in range(4): [L.lathe([[0,.010],[.0075,.010],[.0085,.006],[.008,0]],'keyw' if not(r_==3 and c in(0,10)) else 'gloss:red',(-.125+c*.025+r_*.006,.068+.017*(3-r_),.025+.030*r_),12) for c in range(11 if r_<3 else 11)]
    L.soft(.13,.010,.018,'keyw',0,.060,.155,r=.004); L.tube([(-.20,.155,-.11),(.20,.155,-.11)],.021,'plastic:black',20); [L.lathe([[0,-.014],[.024,-.014],[.026,0],[.024,.014],[0,.014]],'plastic:black',(s*.215,.155,-.11),20,rotZ(np.pi/2)) for s in (-1,1)]; L.tube([(-.19,.165,-.075),(-.225,.185,-.05),(-.245,.19,-.02)],.004,'steel_brushed',8)
    if paper: u=np.linspace(-1,1,7); X=np.array([[(a*.105,.150+.024*np.sin(q)+max(0,f)*.19,-.11+.024*np.cos(q)*-1-max(0,f)*.05) for a in u] for q,f in ((-.6,0),(.2,0),(.9,.0),(1.3,.25),(1.45,.6),(1.5,1.))]); L.grid(X,'paint:white')
def telephone(g,x,z,y=.76,ry=0.,mat='gloss:black',off=False):   # with a dial
    L=Loc(g,(x,y,z),ry); X=[]
    for f,(w,d,h) in enumerate(((.20,.19,0.),(.20,.19,.018),(.185,.170,.05),(.140,.110,.090),(.120,.080,.105))): t=np.linspace(0,2*np.pi,33); e=.42; X.append(np.stack([w/2*np.sign(np.cos(t))*np.abs(np.cos(t))**e,h+0*t,-.012*f+d/2*np.sign(np.sin(t))*np.abs(np.sin(t))**e],-1))
    L.grid(np.array(X),mat); L.box(.12,.004,.08,mat,0,.104,-.048); R=rotX(np.pi/2-.62); L.lathe([[0,0],[.050,0],[.052,.004],[.048,.009],[.020,.010],[0,.011]],'steel_brushed',(0,.058,.050),36,rotX(.62)); [L.lathe([[0,0],[.0065,0],[.0065,.0015]],'paint:black',tuple(np.array([0,.058,.050])+rotX(.62)@np.array([.036*np.cos(a),.0098,.036*np.sin(a)])),12,rotX(.62)) for a in np.arange(10)*.52+.4]
    hp=np.array([0,.135,-.048]) if not off else np.array([.17,.030,.03]); Rh=np.eye(3) if not off else rotY(1.2); [L.box(.020,.030,.05,mat,s*.040,.115,-.048,r=.006) for s in (-1,1)] if not off else None; P=(curve([(-.095,-.008,0),(-.06,.014,0),(0,.020,0),(.06,.014,0),(.095,-.008,0)],20))@Rh.T+hp; L.tube(P,.0135,mat,12); [L.lathe([[0,.012],[.020,.012],[.027,-.002],[.029,-.020],[0,-.020]],mat,tuple(Rh@np.array([s*.098,-.010,0])+hp),22,Rh@rotZ(-s*.22)) for s in (-1,1)]
    a=np.linspace(0,26*np.pi,190); c=curve([(-.10,.02,-.05),(-.16,.008,.0),(-.20,.008,.07),(-.15,.010,.12)],190); L.tube(c+np.stack([.006*np.cos(a),.006+.006*np.sin(a),0*a],1),.0022,'plastic:black',5)
def papers(g,x,z,y=.76,ry=0.,n=6,mat='paint:white',seed=0,w=.21,h=.297,pics=()):   # loose sheets
    r=np.random.default_rng(seed); [Loc(g,(x+r.uniform(-.03,.03),y+.0012*k+.0006,z+r.uniform(-.03,.03)),ry+r.uniform(-.30,.30)).box(w,.0009,h,mat) for k in range(n)]
    if len(pics): L=Loc(g,(x,y+.0012*n+.0008,z),ry+.08); L.picture(w,h,pics[seed%len(pics)],(0,0,0),rotX(-np.pi/2))
def bookpile(g,x,z,y=.76,ry=0.,n=4,seed=0,mats=None):
    r=np.random.default_rng(seed+3); yy=y; mats=mats or [f'linen:{c}' for c in BOOK]
    for k in range(n): t=r.uniform(.020,.045); w,d=r.uniform(.17,.24),r.uniform(.13,.17); L=Loc(g,(x+r.uniform(-.012,.012),yy,z+r.uniform(-.012,.012)),ry+r.uniform(-.25,.25)); m=mats[int(r.integers(len(mats)))]; L.box(w,.0035,d,m,0,.0018,0,r=.001); L.box(w,.0035,d,m,0,t-.0018,0,r=.001); L.box(.004,t,d,m,-w/2+.002,t/2,0,r=.0015); L.box(w-.012,t-.007,d-.010,'paint:cream',.002,t/2,0); yy+=t
    return yy
def mug(g,x,z,y=.76,mat='gloss:cream',k=1.,ry=0.,full=True): L=Loc(g,(x,y,z),ry); L.lathe(np.array([[0,0],[.030,0],[.036,.006],[.039,.05],[.041,.092],[.038,.092],[.035,.05],[.032,.012],[0,.010]])*k,mat,seg=28,cap=False); L.tube(arc((.040*k,.048*k,0),.026*k,-80,80,12),.0045*k,mat,8); full and L.lathe([[0,.076*k],[.0365*k,.076*k]],'paint:46-24-12',seg=24,cap=False)
def tea_glass(g,x,z,y=.76,k=1.): L=Loc(g,(x,y,z)); L.lathe(np.array([[0,.002],[.018,.002],[.022,.03],[.020,.055],[.026,.082]])*k,'glasst',seg=22,cap=False); L.lathe(np.array([[0,.004],[.0165,.004],[.0205,.03],[.0185,.055],[.0215,.070],[0,.070]])*k,'gloss:150-52-14',seg=22,cap=False); L.lathe(np.array([[0,0],[.045,.002],[.052,.010],[.050,.010],[.040,.004]])*k,'gloss:white',seg=26,cap=False)
def ashtray(g,x,z,y=.76): Loc(g,(x,y,z)).lathe([[0,0],[.055,0],[.062,.010],[.060,.030],[.050,.030],[.046,.010],[0,.008]],'gloss:60-90-84',seg=30,cap=False)
def radio(g,x,z,y=.76,ry=0.,mat='walnut_gloss',w=.46): L=Loc(g,(x,y,z),ry); L.soft(w,.27,.20,mat,0,.145,0,r=.035); g.m.n.get('dialr') or g.m.add('dialr',(.2,.16,.08),.5,.04,em=(1.1,.72,.30),type=9); L.box(w*.56,.17,.006,'canvas:camel',-w*.15,.155,.100,r=.002); [L.box(w*.56,.004,.006,'brass_brushed',-w*.15,.09+k*.026,.104) for k in range(6)]; L.box(w*.22,.09,.006,'dialr',w*.30,.18,.100); [L.lathe([[0,.024],[.017,.024],[.020,.018],[.020,0]],'plastic:cream',(w*.30+s*.034,.085,.100),20,rotX(np.pi/2)) for s in (-1,1)]
def crt(g,x,z,y=.76,ry=0.,pic=None,em=1.2,mat='plastic:beige',w=.36,keyboard=True):   # a deep computer screen or television
    L=Loc(g,(x,y,z),ry); h=w*.86; L.lathe([[0,0],[.12,0],[.125,.012],[.07,.03],[.06,.05]],mat,seg=28); L.soft(w,h,.10,mat,0,.05+h/2,.10,r=.022); P=[(w*.47,h*.47,.06),(w*.40,h*.40,-.06),(w*.30,h*.30,-.20),(w*.27,h*.27,-.22)]; q=np.array([(-1,-1),(1,-1),(1,1),(-1,1)]); L.grid(np.array([[(a*A,.05+h/2+b*B,Z) for a,b in q] for A,B,Z in P]),mat,smooth=False,closed=True); L.box(w*.5,h*.5,.01,mat,0,.05+h/2,-.222)
    u=np.linspace(-1,1,13); sc=np.array([[(a*w*.39,.05+h*.53+b*h*.37,.152-.010*(a*a+b*b)) for a in u] for b in u]); im=pic if pic is not None else np.zeros((64,64,3),np.uint8)+np.array([8,26,20],np.uint8); m=im if isinstance(im,str) else picmat(g,im,em=em,rough=.08,f0=.05); L.grid(sc,m,uv=np.stack(np.meshgrid((u+1)/2,(u+1)/2),-1)); [L.box(w*.90,.012,.008,mat,0,.05+h*(.53+s*.40),.152,r=.003) for s in (-1,1)]
    if keyboard: keys(L,0,.30,mat)
    return L.at((0,.05+h/2,.2))
def keys(L,x,z,mat='plastic:beige',cap='plastic:cream',w=.44): L.soft(w,.024,.155,mat,x,.014,z,rotX(.05),r=.008); [[L.box(.0165,.009,.0165,cap,x-w/2+.028+c*.0195,.031+.003*(2-r_)*.5,z-.052+r_*.0205,r=.003) for c in range(20 if r_<5 else 0)] for r_ in range(5)]; L.box(.12,.009,.0165,cap,x-.02,.027,z+.052,r=.003)
def monitor(g,x,z,y=.76,ry=0.,pic=None,em=1.4,w=.56,mat='plastic:black',keyboard=True):   # flat screen
    L=Loc(g,(x,y,z),ry); h=w*.58; L.soft(.22,.012,.17,mat,0,.006,0,r=.005); L.box(.05,.16,.02,mat,0,.09,-.03,r=.005); L.soft(w,h,.028,mat,0,.15+h/2,0,r=.010); im=pic if pic is not None else np.zeros((16,16,3),np.uint8)+6; m=im if isinstance(im,str) else picmat(g,im,em=em,rough=.20,f0=.045); L.picture(w-.024,h-.030,m,(0,.153+h/2,.0148))
    if keyboard: keys(L,0,.22,mat,'plastic:charcoal')
    return L.at((0,.15+h/2,.1))
def laptop(g,x,z,y=.76,ry=0.,pic=None,em=1.4,mat='steel_brushed',open_=1.95): L=Loc(g,(x,y,z),ry); L.soft(.34,.014,.235,mat,0,.007,0,r=.005); L.box(.30,.001,.10,'plastic:black',0,.0145,-.035); [[L.box(.0165,.002,.0165,'plastic:charcoal',-.140+c*.0200,.0155,-.075+r_*.020,r=.0008) for c in range(15)] for r_ in range(5)]; R=rotX(-(open_-np.pi/2)); L.soft(.34,.225,.007,mat,*(R@np.array([0,.112,0])+[0,.012,-.118]),R,r=.003); im=pic if pic is not None else np.zeros((16,16,3),np.uint8)+10; m=im if isinstance(im,str) else picmat(g,im,em=em,rough=.2,f0=.045); L.picture(.322,.205,m,tuple(R@np.array([0,.112,.0042])+[0,.012,-.118]),R); return L.at((0,.15,.0))
def plant(g,x,z,h=1.1,y=0.,seed=0,pot='gloss:cream',kind='fern'):   # a plant in a pot
    L=Loc(g,(x,y,z)); r=np.random.default_rng(seed); ph=min(.32,h*.3); L.lathe([[0,0],[ph*.36,0],[ph*.50,ph*.96],[ph*.54,ph],[ph*.48,ph],[ph*.44,ph*.86],[0,ph*.86]],pot,seg=32,cap=False); L.lathe([[0,ph*.88],[ph*.45,ph*.88]],'paint:50-34-24',seg=20,cap=False)
    if 'leafg' not in g.m.n: i=g.m.add('leafg',(.045,.115,.030),.42,.045); g.m.x[i]=dict(trans=.5); i=g.m.add('leafg2',(.085,.165,.045),.42,.045); g.m.x[i]=dict(trans=.5)
    n=26 if kind=='fern' else 13
    for k in range(n):
        a=k*2.4+r.uniform(-.2,.2); up=r.uniform(.5,1.); D=np.array([np.cos(a),0,np.sin(a)]); S=np.array([-D[2],0,D[0]]); m='leafg' if r.random()<.6 else 'leafg2'
        if kind=='fern': Lh=(h-ph)*up; t=np.linspace(0,1,10); C=np.array([0,ph*.85,0])+np.outer(Lh*.62*t**1.2*r.uniform(.6,1.1),D)+np.outer(Lh*(1.25*t-.72*t**2.3),[0,1,0]); w=.055*h*np.sin(np.pi*np.clip(t*.93+.05,0,1))**.7*(1+.25*np.sin(t*40)); L.grid(np.array([C-S*w[:,None]-[0,1,0]*w[:,None]*.35,C,C+S*w[:,None]-[0,1,0]*w[:,None]*.35]).transpose(1,0,2),m)
        else: Lh=(h-ph)*up; b=np.array([0,ph*.85,0])+[0,Lh*.72,0]+D*Lh*.26; L.tube(curve([(0,ph*.85,0),tuple(np.array([0,ph*.85+Lh*.4,0])+D*.04),tuple(b)],8),.006,m,5); u=np.linspace(0,1,8); q=np.linspace(-1,1,5); X=[[b+D*(f*.26*h*.62)-np.array([0,1,0])*(f**2*.12*h)+S*(p*.085*h*np.sin(np.pi*min(1,f*.86+.07))**.6)+np.array([0,1,0])*(abs(p)*.012) for p in q] for f in u]; L.grid(np.array(X),m)
def coat_stand(g,x,z,y=0.,mat='walnut',coat='tweed:charcoal,black,brown',hat=True):
    L=Loc(g,(x,y,z)); L.tube([(0,.05,0),(0,1.72,0)],.018,mat,12); [L.tube(curve([(0,.25,0),(np.cos(a)*.14,.13,np.sin(a)*.14),(np.cos(a)*.25,.012,np.sin(a)*.25)],9),.013,mat,8) for a in np.arange(4)*np.pi/2]; [L.tube(curve([(0,1.62,0),(np.cos(a)*.08,1.62,np.sin(a)*.08),(np.cos(a)*.13,1.72,np.sin(a)*.13)],9),.010,mat,8) for a in np.arange(4)*np.pi/2+.5]
    if coat: th=np.linspace(0,2*np.pi,49); X=[]; 
    if coat: [X.append(np.stack([.06+(.055+.13*f**.6)*(1+.12*np.cos(5*th+f*2))*np.cos(th),1.64-1.08*f+0*th,.06+(.045+.085*f**.6)*(1+.12*np.cos(5*th+f*2))*np.sin(th)],-1)) for f in np.linspace(0,1,14)]; L.grid(np.array(X),coat)
def bin_(g,x,z,y=0.,mat='steel_brushed',h=.30): Loc(g,(x,y,z)).lathe([[0,0],[h*.34,0],[h*.44,h],[h*.46,h],[h*.45,h*.99],[h*.42,h*.96],[h*.33,h*.03]],mat,seg=30,cap=False)
def fan(M,r=.62,mat='gloss:cream',blade='walnut_gloss'):   # a ceiling fan: finished arrays, y=0 at the ceiling; turn it with put(q,pos,yaw)
    g=Geo(M); g.lathe([[0,0],[.055,0],[.05,-.04],[.014,-.06],[.012,-.30],[.03,-.32],[.075,-.34],[.09,-.38],[.075,-.43],[.03,-.45],[0,-.452]],mat,seg=32,cap=False)
    for a in np.arange(4)*np.pi/2: R=rotY(a)@rotX(.20); g.box(.10,.008,.03,'steel_brushed',*(rotY(a)@np.array([.12,-.385,0])),R); g.box(r-.14,.008,.115,blade,*(rotY(a)@np.array([.15+(r-.14)/2,-.385,0])),R,r=.003)
    return g.pack()
def shutters(g,L,o,mat='paint:58-96-92',angle=1.9,n=None):   # louvred shutters, open inwards along the wall; L: the wall, o: its opening
    u,y,w,h=o['u'],o['y'],o['w'],o['h']; W=w/2
    for s in (-1,1):
        D=Loc(g,L.at((u+s*w/2,y,.03)),R=L.R@rotY(-s*angle if s>0 else angle)); sx=-s; [D.box(.05,h,.030,mat,sx*x,h/2,0,r=.004) for x in (.025,W-.025)]; [D.box(W-.10,.06,.030,mat,sx*W/2,yy,0,r=.004) for yy in (.03,h/2,h-.03)]; k=n or int(h/.050); [D.box(W-.10,.004,.036,mat,sx*W/2,.07+(h-.14)*(i+.5)/k,0,rotX(.75)) for i in range(k)]
def wall_switch(g,L,u,y=1.25): L.box(.075,.075,.010,'plastic:cream',u,y,.005,r=.003); L.box(.022,.034,.012,'plastic:white',u,y,.011,rotX(.12),r=.002)
def low_table(g,x,z,r=.42,h=.38,y=0.,mat='brass_brushed',leg='walnut'): L=Loc(g,(x,y,z)); L.lathe([[0,h-.006],[r-.03,h-.006],[r-.01,h],[r,h+.012],[r+.004,h+.010],[r-.006,h-.008],[r-.03,h-.014],[0,h-.014]],mat,seg=48,cap=False); [L.tube([(np.cos(a)*r*.72,0,np.sin(a)*r*.72),(-np.cos(a)*r*.60,h-.012,-np.sin(a)*r*.60)],.011,leg,8) for a in np.arange(6)*np.pi/3]
def teapot(g,x,z,y=.4,k=1.,mat='gloss:teal'): L=Loc(g,(x,y,z)); L.lathe(curve([[0,0],[.055,0],[.075,.03],[.070,.085],[.040,.115],[.036,.120]],24)*k,mat,seg=30,cap=False); L.lathe(np.array([[.040,.118],[.034,.130],[.012,.138],[.010,.146],[.014,.152],[0,.158]])*k,mat,seg=24,cap=False); L.tube(curve([(.066,.04,0),(.105,.055,0),(.120,.095,0),(.140,.115,0)],14)*k,np.linspace(.014,.007,14)*k,mat,10); L.tube(curve([(-.060,.09,0),(-.115,.10,0),(-.115,.04,0),(-.070,.025,0)],16)*k,.006*k,mat,8)

# ---------------------------------------------------------------- stores, counters, machines
def rack(g,x,z,ry=0.,y=0.,w=1.8,h=2.3,d=.46,rows=6,mat='satin:92-104-100',seed=0,fill=.9,kind='boxes'):   # steel shelves with archive boxes, files or parcels
    L=Loc(g,(x,y,z),ry); r=np.random.default_rng(seed)
    for sx in (-1,1):
        for sz in (-1,1): L.box(.036,h,.036,mat,sx*(w/2-.018),h/2,sz*(d/2-.018),r=.002)
    [L.box(.03,.012,d,mat,s*(w/2-.02),yy,0) for s in (-1,1) for yy in (.35,h-.35)]
    for k in range(rows+1):
        yy=.10+k*(h-.14)/rows; L.box(w-.01,.026,d-.01,mat,0,yy,0,r=.003)
        if k==rows and r.random()<.4: continue
        xx=-w/2+.05; hh=(h-.14)/rows-.05
        while xx<w/2-.12:
            q=r.random()
            if q>fill: xx+=r.uniform(.10,.30); continue
            if kind=='boxes' and q<.62*fill: bw=r.uniform(.30,.36); bh=min(hh,r.uniform(.20,.27)); 
            elif q<.85*fill or kind=='files': n=int(r.integers(2,5)); n=min(n,int((w/2-.05-xx)/.064)); n>0 and box_file(Loc(g,L.at((0,0,0)),R=L.R),xx,yy+.013,d*.36,n,min(.30,hh),int(r.integers(3))); xx+=n*.064+.012; bw=0; 
            else: bw=r.uniform(.22,.34); bh=min(hh,r.uniform(.05,.14))
            if q<.62*fill and kind=='boxes' or bw:
                if xx+bw>w/2-.03: break
                m=['paint:170-140-100','paint:150-122-86','paint:186-158-116','paint:128-112-92'][int(r.integers(4))]; a=rotY(r.uniform(-.05,.05)); c=(xx+bw/2,yy+.013+bh/2,.02); L.box(bw,bh,d*.78,m,*c,a,r=.004); L.box(bw+.006,.045,d*.78+.006,m,c[0],yy+.013+bh-.018,c[2],a,r=.004); L.box(.10,.055,.002,'paint:cream',c[0],c[1]-.01,c[2]+d*.39+.003,a); xx+=bw+r.uniform(.008,.03)
def counter(g,x,z,w=3.6,ry=0.,y=0.,h=1.08,mat='mahogany_panel',top='marble_dark',glass=True,brass='brass_brushed',n=3,desks=True):   # a bank, post or hotel counter; the public stands at +z
    L=Loc(g,(x,y,z),ry); L.box(w,h-.05,.07,mat,0,(h-.05)/2,.30,r=.004); L.box(w+.10,.05,.62,top,0,h-.025,.06,r=.010); L.box(w,.12,.09,'marble_dark',0,.06,.31,r=.006); u=w/n
    for k in range(n): c=-w/2+(k+.5)*u; [L.box(u-.18,.022,.018,mat,c,yy,.342,r=.006) for yy in (.20,h-.17)]; [L.box(.022,h-.37,.018,mat,c+s*(u/2-.09),(h+.03)/2,.342,r=.006) for s in (-1,1)]; L.box(u-.30,h-.52,.012,mat,c,(h+.03)/2,.338,r=.008)
    if glass:
        for k in range(n+1): xx=-w/2+k*u; L.lathe([[.020,h],[.024,h+.02],[.014,h+.04],[.014,h+.84],[.022,h+.86],[.022,h+.89],[0,h+.90]],brass,(xx,0,.22),16)
        L.tube([(-w/2,h+.82,.22),(w/2,h+.82,.22)],.012,brass,8)
        for k in range(n): c=-w/2+(k+.5)*u; L.quad((c-u/2+.02,h+.20,.22),(c+u/2-.02,h+.20,.22),(c+u/2-.02,h+.80,.22),(c-u/2+.02,h+.80,.22),'glass'); L.tube([(c-u/2,h+.19,.22),(c+u/2,h+.19,.22)],.007,brass,6)
    return L
def console(g,x,z,w=1.5,ry=0.,y=0.,mat='satin:108-118-112',screens=2,seed=0,em=1.3,pics=()):   # a control desk with round or square screens, knobs and small lamps; who works at it sits at +z
    L=Loc(g,(x,y,z),ry); r=np.random.default_rng(seed); L.box(w,.70,.55,mat,0,.35,-.10,r=.010); L.box(w,.035,.42,mat,0,.735,.22,rotX(.10),r=.006); B=rotX(-.38); L.box(w,.66,.30,mat,0,1.04,-.20,B,r=.012); g.m.n.get('lampr') or [g.m.add(n,(.2,.2,.2),.4,.04,em=c,type=9) for n,c in (('lampr',(3.4,.25,.12)),('lampg',(.3,2.6,.5)),('lampy',(3.,1.9,.3)))]
    for k in range(screens):
        c=-w/2+w*(k+.5)/screens; m=pics[k%len(pics)] if len(pics) else picmat(g,radar(seed+k),em=em,rough=.08,f0=.05); q=np.array([0,1.07,-.20])+B@np.array([0,.02,.152]); R=.17 if screens>1 else .20; th=np.linspace(0,2*np.pi,41); g.tube([tuple(L.at((c+R*1.05*np.cos(a),*(q+B@np.array([0,R*1.05*np.sin(a),.006]))[1:]))) for a in th],.013,'plastic:black',8); L.disc(R,m,(c,q[1],q[2]+.003),B)
        for j in range(5): p=q+B@np.array([0,-.24,.004]); L.lathe([[0,.022],[.012,.022],[.015,.016],[.016,0]],'plastic:black',(c-.14+.07*j,p[1],p[2]),14,B@rotX(np.pi/2))
    for j in range(int(w/.07)):
        xx=-w/2+.06+j*.07; L.box(.032,.012,.032,['plastic:cream','plastic:grey','plastic:red'][int(r.integers(3))] if r.random()<.8 else 'lampy',xx,.757,.12,rotX(.10),r=.003); L.lathe([[0,.012],[.007,.010],[.009,0]],['lampr','lampg','lampy','plastic:grey'][int(r.integers(4))],(xx,.760,.20),10); r.random()<.5 and L.box(.010,.026,.010,'steel_brushed',xx,.765,.29,rotX(r.uniform(-.5,.5)))
def radar(seed=0,n=384):   # own drawing of a round radar picture
    r=np.random.default_rng(seed); y,x=np.mgrid[0:n,0:n].astype(np.float32)/n*2-1; R=np.hypot(x,y); a=np.arctan2(y,x); sw=((a-r.uniform(-3,3))%(2*np.pi))/(2*np.pi); g=np.maximum.reduce([np.exp(-((R-k)/.008)**2)*.5 for k in (.25,.5,.75,.97)]); g+=np.exp(-(np.minimum(np.abs(x),np.abs(y))/.006)**2)*.25; g+=np.clip(1-sw*3.2,0,1)**2*.55*(R<.97)
    for _ in range(9): p=r.uniform(-.7,.7,2); g+=np.exp(-((x-p[0])**2+(y-p[1])**2)/.0009)*r.uniform(.5,1.2)
    g=np.clip(g,0,1.2)*(R<.985); return np.clip(np.stack([g*60,30*(R<.985)+g*225,g*120+10],-1),0,255).astype(np.uint8)
def tvset(g,x,z,y=0.,ry=0.,pic=None,em=1.1,legs=True,mat='walnut_gloss'):   # a television of the sixties or seventies on thin legs
    L=Loc(g,(x,y,z),ry); y0=.38 if legs else 0.; L.soft(.78,.50,.40,mat,0,y0+.25,0,r=.022); legs and [L.tube([(sx*.30,y0,sz*.13),(sx*.35,0,sz*.17)],[.016,.009],'walnut',10) for sx in (-1,1) for sz in (-1,1)]; im=pic if pic is not None else np.zeros((48,64,3),np.uint8)+18; m=im if isinstance(im,str) else picmat(g,im,em=em,rough=.08,f0=.05); u=np.linspace(-1,1,13); L.soft(.54,.42,.02,'plastic:black',-.085,y0+.255,.198,r=.009); L.grid(np.array([[(-.085+a*.245*(1-.03*b*b),y0+.255+b*.185*(1-.03*a*a),.226-.016*(a*a+b*b)) for a in u] for b in u]),m,uv=np.stack(np.meshgrid((u+1)/2,(u+1)/2),-1)); L.box(.15,.40,.012,'canvas:camel',.285,y0+.255,.200,r=.003); [L.lathe([[0,.026],[.020,.026],[.024,.018],[.025,0]],'plastic:cream',(.285,y0+.38-.075*k,.206),18,rotX(np.pi/2)) for k in range(2)]; [L.tube([(-.05,y0+.50,0),(s*.24-.05,y0+.92,-.03)],[.004,.0025],'steel_brushed',6) for s in (-1,1)]; return tuple(L.at((-.085,y0+.255,.45)))
def bars(g,x0,x1,z,h=2.7,y=0.,mat='satin:50-54-54',step=.13,door=None):   # prison bars along x
    [g.tube([(x,y,z),(x,y+h,z)],.012,mat,8) for x in np.arange(x0,x1+.01,step)]; [g.box(x1-x0,.045,.014,mat,(x0+x1)/2,y+q,z,r=.003) for q in (.12,h*.5,h-.12)]
    if door: a,b=door; [g.box(.05,h-.1,.05,mat,q,y+h/2,z,r=.004) for q in (a,b)]; g.box(.14,.20,.06,mat,b-.11,y+1.05,z,r=.008)
def vault(g,x,z,ry=0.,y=0.,r=1.05,open_=0.,mat='steel_brushed'):   # the round door of a strong room
    L=Loc(g,(x,y+r+.12,z),ry); L.lathe([[r*1.24,-.10],[r*1.24,.05],[r*1.18,.10],[r*1.06,.10],[r*1.02,.02]],mat,(0,0,0),72,rotX(np.pi/2),cap=False); D=Loc(g,L.at((-r*1.12,0,.08)),R=L.R@rotY(-open_)); c=(r*1.12,0,0); D.lathe([[0,-.22],[r*.90,-.22],[r*.98,-.10],[r,.0],[r,.10],[r*.93,.16],[r*.60,.17],[r*.56,.20],[0,.20]],mat,c,72,rotX(np.pi/2),cap=False); [D.lathe([[0,.05],[.030,.05],[.034,.03],[.034,0]],'brass_brushed',(r*1.12+np.cos(a)*r*.80,np.sin(a)*r*.80,.16),18,rotX(np.pi/2)) for a in np.arange(16)*np.pi/8]; D.g.tube([tuple(D.at((r*1.12+.30*np.cos(a),.30*np.sin(a),.34))) for a in np.linspace(0,2*np.pi,33)],.018,'brass_brushed',10); [D.tube([(r*1.12,0,.20),(r*1.12+.30*np.cos(a),.30*np.sin(a),.34)],.013,'brass_brushed',8) for a in np.arange(5)*2*np.pi/5]; D.lathe([[0,.40],[.05,.39],[.06,.30],[.05,.20]],'brass_brushed',c,20,rotX(np.pi/2))
def lattice(g,L,o,mat='teak',step=.16,t=.018,z=-.10):   # a carved screen in an opening: sun falls through it in stars
    u,y,w,h=o['u'],o['y'],o['w'],o['h']; d=np.hypot(1,1)
    for s in (-1,1):
        n=int((w+h)/step)
        for k in range(-n,n+1):   # slanting laths, cut at the frame
            c=k*step; P=[]
            for a in ((-w/2,None),(w/2,None),(None,-h/2),(None,h/2)):
                if a[0] is not None: X=a[0]; Y=s*(X-c); ok=abs(Y)<=h/2
                else: Y=a[1]; X=s*Y+c; ok=abs(X)<w/2
                if ok: P.append((X,Y))
            if len(P)>=2: p,q=np.array(P[0]),np.array(P[-1]); l=np.linalg.norm(q-p); l>.03 and L.box(l,t,t*.9,mat,u+(p[0]+q[0])/2,y+h/2+(p[1]+q[1])/2,z+.004*s,rotZ(np.arctan2(q[1]-p[1],q[0]-p[0])),r=.002)
    [L.lathe([[0,-.012],[.026,-.012],[.026,.012],[0,.012]],mat,(u-w/2+(i+.5*(j%2))*step,y+j*step/2,z),8,rotX(np.pi/2)) for j in range(1,int(2*h/step)) for i in range(int(w/step)+1) if 0<(i+.5*(j%2))*step<w]; [L.box(.05,h,.06,mat,u+s*(w/2-.02),y+h/2,z,r=.006) for s in (-1,1)]; [L.box(w,.05,.06,mat,u,y+h/2+s*(h/2-.02),z,r=.006) for s in (-1,1)]
def arcade(g,x0,x1,z,n=5,h=3.6,r=.17,mat='lime:cream',trim='wash:stone',d=.34,top=.9):   # a row of columns with pointed arches
    w=(x1-x0)/n; yc=h-w*.62
    for k in range(n+1): x=x0+k*w; g.lathe(curve([[r*1.5,0],[r*1.5,.10],[r*1.15,.16],[r*1.25,.22],[r*.96,.30],[r*.86,yc-.42],[r*.98,yc-.34],[r*.92,yc-.28],[r*1.35,yc-.08],[r*1.5,yc]],44),trim,(x,0,z),32,cap=False); g.box(r*3.2,.10,d+.06,trim,x,yc+.05,z,r=.012)
    t=np.linspace(0,1,15); a=w/2-r*.9
    for k in range(n):
        c=x0+(k+.5)*w; X=np.concatenate([-a*np.cos(t*np.pi/2*.92)**.9,(a*np.cos(t[::-1][1:]*np.pi/2*.92)**.9)]); Y=np.concatenate([yc+.10+w*.60*np.sin(t*np.pi/2)**.9,(yc+.10+w*.60*np.sin(t[::-1][1:]*np.pi/2)**.9)]); 
        for sz in (-1,1): V=[];T=[]; m=len(X); V=[(c+x_,y_,z+sz*d/2) for x_,y_ in zip(X,Y)]+[(c+np.clip(x_*1.0,-w/2,w/2) if 0<i<m-1 else c+np.sign(x_)*w/2,h+top,z+sz*d/2) for i,(x_,y_) in enumerate(zip(X,Y))]; T=[[i,i+1,m+i+1] for i in range(m-1)]+[[i,m+i+1,m+i] for i in range(m-1)]; g.raw(V,T,mat,n=np.tile([[0,0,float(sz)]],(2*m,1)),uv=np.array(V)[:,:2]); [g.raw([(c+s*a,yc+.10,z+sz*d/2),(c+s*w/2,yc+.10,z+sz*d/2),(c+s*w/2,h+top,z+sz*d/2)],[[0,1,2]],mat,n=[[0,0,float(sz)]]*3) for s in (-1,1)]
        g.grid(np.array([[(c+x_,y_,z+q*d/2) for x_,y_ in zip(X,Y)] for q in (-1,1)]),trim); g.tube([(c+x_,y_,z+d/2+.004) for x_,y_ in zip(X,Y)],.022,trim,8)
    return h+top
# ---------------------------------------------------------------- green things with single leaves
def _leaves(g,C,R,n,m,rng,size=(.05,.09),sq=.7,up=.25):   # leaves on the shell of balls: C centres, R sizes
    C=np.asarray(C,float); R=np.broadcast_to(np.asarray(R,float),(len(C),)); k=rng.choice(len(C),n,p=R**2/np.sum(R**2)); d=rng.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); d[:,1]=np.where(d[:,1]<-.35,-d[:,1],d[:,1]); p=C[k]+d*(R[k]*rng.uniform(.62,1.05,n))[:,None]*[1,sq,1]; N=d+rng.normal(0,.55,(n,3))+[0,up,0]; N/=np.linalg.norm(N,axis=1,keepdims=True); a=np.cross(N,rng.normal(size=(n,3))); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(N,a); L_=rng.uniform(*size,n)[:,None]; w=L_*.36; V=np.stack([p-a*L_,p+b*w-N*.10*L_,p+a*L_,p-b*w-N*.10*L_],1).reshape(-1,3); i=np.arange(n)[:,None]*4; T=np.concatenate([i+[0,1,2],i+[0,2,3]]); O=np.repeat(d*.65+N*.35,4,0); O/=np.linalg.norm(O,axis=1,keepdims=True); mm=np.tile(np.where(rng.random(n)<.6,g.m[m],g.m[m+'2']),2); g.raw(V,T,mm.astype(np.int32),n=O,uv=np.zeros((len(V),2)))
def greens(M):
    if 'lf' not in M.n:
        for n,c in (('lf',(.040,.085,.024)),('lf2',(.075,.120,.030)),('lfd',(.075,.082,.030)),('lfd2',(.125,.120,.045)),('lfp',(.050,.095,.026)),('lfp2',(.095,.125,.036))): M.x[M.add(n,c,.50,.045)]=dict(trans=.55)
        M.make('barkt','grey',tone=(.55,.42,.32),size=.5); M.make('barkp','grey',tone=(1.05,.86,.66),size=.35)
def tree2(g,x,z,kind='acacia',h=6.,y=0.,seed=0,near=1.):   # trees with leaves: acacia palm round; near: 1 beside the camera, .4 farther away (fewer leaves)
    greens(g.m); r=np.random.default_rng(seed+3); P=lambda a:(x+a[0],y+a[1],z+a[2]); k=h/6
    if kind=='acacia':
        lean=r.uniform(-.5,.5,2); top=np.array([lean[0],h*.50,lean[1]]); g.tube(curve([P((0,-.1,0)),P(top*.45+[.10*k,0,0]),P(top)],10),np.linspace(.17,.11,10)*k,'barkt',12); C=[];R=[]
        for q in range(9): a=q*.71+r.uniform(-.2,.2); d=np.array([np.cos(a),0,np.sin(a)]); f=r.uniform(.22,.44); e=top+d*h*f+[0,h*r.uniform(.30,.37),0]; m=(top+e)/2+[0,h*.055,0]; g.tube(curve([P(top*r.uniform(.86,1.)),P(m),P(e)],9),np.linspace(.075,.018,9)*k,'barkt',7); [g.tube([P(m+(e-m)*q_),P(e+np.array([r.uniform(-.9,.9),r.uniform(.0,.35),r.uniform(-.9,.9)])*k)],[.024*k,.007*k],'barkt',5) for q_ in (.2,.5,.75)]; C+=[np.array(P(e+np.array([r.uniform(-1.,1.),r.uniform(-.05,.22),r.uniform(-1.,1.)])*k)) for _ in range(5)]; R+=list(r.uniform(.42,.72,5)*k)
        _leaves(g,C,R,int(9000*near),'lf',r,(.030*k,.060*k),.30,.5)
    elif kind=='palm':
        c=[np.array([.11*h*(t**2)*np.cos(seed),h*t,.11*h*(t**2)*np.sin(seed)]) for t in np.linspace(0,1,44)]; g.tube([P(q) for q in c],np.linspace(.17,.105,44)*h/7*(1+.07*np.abs(np.sin(np.arange(44)*np.pi/2))),'barkp',12); top=c[-1]; V=[];T=[];N=[];K=[]; o=0
        for q in range(19):
            a=q*2.4+r.uniform(-.2,.2); up=r.uniform(-.25,1.); L_=h*r.uniform(.36,.46); t=np.linspace(0,1,12); C=np.stack([top[0]+np.cos(a)*L_*t*(1-.14*t),top[1]+L_*(up*.62*t-(.55+.35*(1-up))*t**2.1),top[2]+np.sin(a)*L_*t*(1-.14*t)],1); g.tube([P(p_) for p_ in C],np.linspace(.022,.005,12)*h/7,'lfp2',5); sd=np.array([-np.sin(a),0,np.cos(a)]); n=int(34*max(.45,near)); s=np.linspace(.10,1.,n); B=np.stack([np.interp(s,t,C[:,j]) for j in range(3)],1); D=np.stack([np.interp(s,t,np.gradient(C[:,j],t)) for j in range(3)],1); D/=np.linalg.norm(D,axis=1,keepdims=True); l=h*.115*np.sin(np.pi*np.clip(s*.86+.10,0,1))**.6
            for sg in (-1,1): E=sd*sg*.80+D*.55-np.array([0,1,0])*(.30+.55*s[:,None])+r.normal(0,.07,(n,3)); E/=np.linalg.norm(E,axis=1,keepdims=True); tip=B+E*l[:,None]; w=D*(.011*h/7*2.0); mid=B+E*l[:,None]*.45; v=np.stack([B,mid+w,tip,mid-w],1).reshape(-1,3); nn=np.cross(E,D); nn*=np.sign(nn[:,1:2]+1e-9); i=np.arange(n)[:,None]*4+o; V.append(v); N.append(np.repeat(nn/np.linalg.norm(nn,axis=1,keepdims=True),4,0)); T+=[i+[0,1,2],i+[0,2,3]]; K+=[np.full(n,g.m['lfp' if (q+sg)%3 else 'lfp2'])]*2; o+=4*n
        V=np.concatenate(V)+[x,y,z]; g.raw(V,np.concatenate(T),np.concatenate(K).astype(np.int32),n=np.concatenate(N),uv=np.zeros((len(V),2)))
        for q in range(5): b=top+np.array([np.cos(q*1.3)*.17,-.16,np.sin(q*1.3)*.17])*h/7; g.lathe([[.085*np.cos(a)*h/7+1e-4,.10*np.sin(a)*h/7] for a in np.linspace(-np.pi/2,np.pi/2,8)],'paint:96-74-34',P(b),10)
    else:
        g.tube(curve([P((0,-.1,0)),P((.02*h,h*.22,0)),P((.05*h,h*.46,0))],9),np.linspace(.055,.032,9)*h,'barkt',12); C=[];R=[]
        for q in range(13): e=np.array([r.uniform(-.21,.21)*h,h*r.uniform(.52,.88),r.uniform(-.21,.21)*h]); g.tube(curve([P((.05*h,h*.42,0)),P((e+np.array([.05*h,h*.42,0]))/2+[0,.03*h,0]),P(e)],7),np.linspace(.018,.004,7)*h,'barkt',6); C.append(np.array(P(e))); R.append(h*r.uniform(.13,.21))
        _leaves(g,C,R,int(11000*near),'lf',r,(.012*h,.022*h),.85,.25)
def bush2(g,x,z,r=.6,y=0.,seed=0,dry=False,near=1.): greens(g.m); q=np.random.default_rng(seed); C=[(x+q.uniform(-.5,.5)*r,y+r*q.uniform(.25,.60),z+q.uniform(-.5,.5)*r) for _ in range(6)]; _leaves(g,C,r*q.uniform(.38,.58,6),int(1500*near),'lfd' if dry else 'lf',q,(.020,.045) if r<1 else (.04,.08),.8,.3)
def tufts(g,rng,n,area,h=(.10,.30),y=0.,dry=True,keep=()):   # tufts of grass; y may be the height function of the ground
    greens(g.m); V=[];T=[];N=[];K=[];o=0; x0,x1,z0,z1=area
    for _ in range(n):
        a,b=rng.uniform(x0,x1),rng.uniform(z0,z1)
        if any(np.hypot(a-p,b-q)<r_ for p,q,r_ in keep): continue
        yy=float(y(a,b)) if callable(y) else y; m=int(rng.integers(9,18)); H=rng.uniform(*h); an=rng.uniform(0,6.28,m); le=rng.uniform(.25,.75,m); l=H*rng.uniform(.6,1.1,m); d=np.stack([np.cos(an),0*an,np.sin(an)],1); s=np.stack([-np.sin(an),0*an,np.cos(an)],1); b0=np.array([a,yy-.01,b])+d*rng.uniform(0,.03,m)[:,None]; md=b0+d*(le*l*.35)[:,None]+[0,1,0]*(l*.62)[:,None]; tp=b0+d*(le*l)[:,None]+[0,1,0]*(l*(1-.35*le))[:,None]; w=(.0045+.006*H)*s; v=np.stack([b0-w,b0+w,md+w*.8,md-w*.8,tp],1).reshape(-1,3); i=np.arange(m)[:,None]*5+o; V.append(v); N.append(np.tile([[0,1.,0]],(5*m,1))+np.repeat(d,5,0)*.4); T+=[i+[0,1,2],i+[0,2,3],i+[3,2,4]]; K+=[np.full(m,g.m[('lfd' if dry else 'lf')+('2' if rng.random()<.5 else '')])]*3; o+=5*m
    if V: g.raw(np.concatenate(V),np.concatenate(T),np.concatenate(K).astype(np.int32),n=np.concatenate(N)/np.linalg.norm(np.concatenate(N),axis=1,keepdims=True),uv=np.zeros((o,2)))
def majlis(g,w=6.,z=-2.6,mat='velvet:wine',y=0.,base='teak',cushions=('velvet:mustard','velvet:green','linen:cream','velvet:navy','velvet:rust'),seed=0):   # low seats along the back wall with cushions: people sit at (x,.0,z+.15)
    r=np.random.default_rng(seed); n=max(1,int(round(w/1.5))); q=w/n; g.box(w,.26,.86,base,0,y+.13,z,r=.012); [g.soft(q-.03,.17,.80,mat,-w/2+(k+.5)*q,y+.345,z+.01,r=.055,puff=.035) for k in range(n)]
    m=max(2,int(w/.62)); [g.soft(.50,.42,.13,cushions[(k+seed)%len(cushions)],-w/2+(k+.5)*w/m+r.uniform(-.03,.03),y+.63,z-.27,rotX(-.24)@rotZ(r.uniform(-.06,.06)),r=.055,puff=.060) for k in range(m)]
