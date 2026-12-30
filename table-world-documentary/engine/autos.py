# autos.py - motor vehicles with real panels, glass one can look through, seats, chrome. Own shapes: no make is copied. Front towards +z, wheels on y=0; finished arrays, place them with put()
import numpy as np
from shape import *
K_=dict(   # length, half width, wheel radius, wheel places, then the side line: z, bottom, top of the body, share of the width; cabin: belt height, roof height, screen foot/top, rear top/foot
 sedan70=dict(L=4.45,W=.835,r=.315,zf=1.33,zr=-1.25,ex=(5.5,4.2),line=[(2.225,.40,.735,.90),(2.17,.33,.775,.955),(2.05,.27,.795,.985),(1.45,.24,.835,1.),(.78,.24,.875,1.),(0,.235,.885,1.),(-.9,.24,.89,1.),(-1.35,.25,.885,1.),(-2.0,.29,.862,.985),(-2.17,.36,.835,.95),(-2.225,.44,.80,.90)],cab=(.885,1.415,.80,.20,-.82,-1.30),lean=.125,mid=-.30,lamps='round2',grill='bars'),
 wagon70=dict(L=4.60,W=.84,r=.315,zf=1.38,zr=-1.30,ex=(5.5,4.2),line=[(2.30,.40,.735,.90),(2.24,.33,.775,.955),(2.12,.27,.795,.985),(1.5,.24,.835,1.),(.82,.24,.875,1.),(0,.235,.885,1.),(-.9,.24,.89,1.),(-1.6,.25,.89,1.),(-2.12,.29,.885,.985),(-2.25,.36,.86,.96),(-2.30,.44,.82,.92)],cab=(.89,1.44,.84,.24,-1.92,-2.16),lean=.115,mid=-.28,lamps='square',grill='bars'),
 old50=dict(L=4.65,W=.86,r=.345,zf=1.42,zr=-1.30,ex=(3.4,2.7),line=[(2.32,.46,.72,.60),(2.24,.36,.86,.80),(2.05,.29,.955,.92),(1.5,.26,1.00,.985),(.85,.26,1.02,1.),(0,.255,1.02,1.),(-.9,.26,1.01,1.),(-1.4,.28,.97,.98),(-1.95,.32,.86,.90),(-2.2,.40,.72,.74),(-2.32,.48,.62,.54)],cab=(1.01,1.56,.72,.30,-.72,-1.42),lean=.20,mid=-.22,lamps='round1',grill='oval'),
 jeep=dict(L=4.35,W=.83,r=.39,zf=1.28,zr=-1.20,ex=(9.,8.),line=[(2.175,.62,.98,.90),(2.14,.56,1.03,.96),(2.0,.50,1.055,1.),(1.4,.47,1.075,1.),(.70,.46,1.09,1.),(0,.46,1.10,1.),(-1.0,.46,1.10,1.),(-1.7,.48,1.10,1.),(-2.10,.52,1.10,1.),(-2.15,.58,1.08,.98),(-2.175,.66,1.04,.94)],cab=(1.10,1.80,.66,.52,-1.98,-2.10),lean=.045,mid=-.25,lamps='round1',grill='slots'),
 van=dict(L=4.45,W=.86,r=.325,zf=1.20,zr=-1.20,ex=(6.,5.),line=[(2.225,.40,.96,.86),(2.17,.34,1.06,.93),(2.05,.28,1.10,.975),(1.5,.25,1.115,1.),(.7,.25,1.12,1.),(0,.25,1.12,1.),(-1.,.25,1.12,1.),(-1.6,.26,1.12,1.),(-2.08,.30,1.11,.98),(-2.18,.37,1.08,.95),(-2.225,.46,1.02,.90)],cab=(1.115,1.93,2.06,1.80,-2.02,-2.17),lean=.075,mid=.95,lamps='round1',grill=None),
 modern=dict(L=4.65,W=.90,r=.345,zf=1.42,zr=-1.38,ex=(4.2,3.2),line=[(2.325,.40,.66,.78),(2.24,.31,.72,.90),(2.05,.25,.785,.965),(1.5,.22,.865,1.),(.95,.22,.93,1.),(0,.22,.965,1.),(-.9,.22,.985,1.),(-1.5,.23,.985,.99),(-2.05,.28,.965,.95),(-2.24,.35,.92,.89),(-2.325,.45,.84,.78)],cab=(.975,1.44,1.08,.16,-.78,-1.72),lean=.19,mid=-.36,lamps='slim',grill='mesh'))
def _sec(k,z,n=17):   # half of the section at z, from the middle of the floor over the side to the middle of the top
    A=np.array(k['line'])[::-1]; b,t,w=[np.interp(z,A[:,0],A[:,j]) for j in (1,2,3)]; a=np.linspace(-np.pi/2,np.pi/2,n); e1,e2=k['ex']; x=k['W']*w*np.cos(a)**(2/e1); y=(b+t)/2+(t-b)/2*np.sign(np.sin(a))*np.abs(np.sin(a))**(2/e2); x=x*(1-.055*np.clip((y-.62)/.4,0,1)-.05*np.clip((.50-y)/.25,0,1)); return x,y
def side(k,z,y):   # how far out the body is at height y
    x,Y=_sec(k,z,41); return float(np.interp(y,Y,x))
def auto(M,kind='sedan70',body='gloss:176-62-40',roof=None,lights=False,seat='leather_brown',plate='wide',taxi=False,rack=False,dirt=0.):
    k=K_[kind]; g=Geo(M); L,W,r=k['L'],k['W'],k['r']; n=17; roof=roof or body; bk='plastic:black'; ch='metal:186-188-190'
    zz=np.unique(np.round(np.concatenate([np.linspace(-L/2,L/2,75),[a[0] for a in k['line']],[k['zf']+d for d in (-r*1.14,r*1.14)],[k['zr']+d for d in (-r*1.14,r*1.14)]]),4)); S=[_sec(k,z,n) for z in zz]; V=np.array([[(x,y,z) for x,y in zip(*q)] for q,z in zip(S,zz)]); N=np.zeros_like(V)
    I=np.arange(V.shape[0]*V.shape[1]).reshape(V.shape[:2]); q=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4); v=V.reshape(-1,3); c=v[q].mean(1); R=r*1.13; cut=np.zeros(len(q),bool)
    for zw in (k['zf'],k['zr']): cut|=(np.hypot(c[:,2]-zw,c[:,1]-r)<R)&(c[:,0]>W*.55)
    q=q[~cut]; t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); nn=vnorm(v,t); nn*=np.where((nn*(v-[0,.6,0])).sum(1,keepdims=True)<0,-1,1); uv=np.stack([v[:,2],v[:,1]],1)
    for sg in (1,-1): g.raw(v*[sg,1,1],t,body,n=nn*[sg,1,1],uv=uv)
    for e in (0,-1):   # front and back, a little domed
        P=V[e]; Q=np.concatenate([P,P[-2:0:-1]*[-1,1,1]]); m=np.array([0,P[:,1].mean(),P[0,2]]); sg=-1. if e==0 else 1.; F=np.array([1.,.93,.80,.55,.25,.0]); X=np.array([m+(Q-m)*f+[0,0,sg*.020*(1-f**4)] for f in F]); rad=(Q-m); rad/=np.linalg.norm(rad,axis=1,keepdims=True)+1e-9; nn=np.array([rad*.75*f**3+[0,0,sg] for f in F]); nn/=np.linalg.norm(nn,axis=2,keepdims=True); c_=len(Q); J=np.arange(len(F)*c_).reshape(len(F),c_); j=np.arange(c_); q=np.stack([J[:-1][:,j],J[:-1][:,(j+1)%c_],J[1:][:,(j+1)%c_],J[1:][:,j]],-1).reshape(-1,4); vv=X.reshape(-1,3); g.raw(vv,np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]),body,n=nn.reshape(-1,3),uv=vv[:,:2])
    # wheels, arches
    for zw in (k['zf'],k['zr']):
        for sg in (-1,1):
            a=np.linspace(-.30,np.pi+.30,25); P=np.array([(sg*(side(k,zw+R*np.cos(q_),max(.30,r+R*np.sin(q_)))+.004),r+R*np.sin(q_),zw+R*np.cos(q_)) for q_ in a]); g.tube(P,.014 if kind!='jeep' else .028,body if kind!='jeep' else bk,8); X=np.array([P*[1,1,1],P*[.62,1,1]]); g.grid(X,'paint:14-14-14')
            g.raw([(sg*W*.60,.12,zw-R),(sg*W*.60,.12,zw+R),(sg*W*.60,r+R,zw+R),(sg*W*.60,r+R,zw-R)],[[0,1,2],[0,2,3]],'paint:10-10-10'); wheel(g,sg*(side(k,zw,r+R*.9)-.105),zw,r,sg,kind)
    # cabin
    yb,yr,z0,z1,z2,z3=k['cab']; ln=k['lean']; wb=lambda z: side(k,z,yb-.04)-.045; wt=lambda z: wb(np.clip(z,min(z0,z3)+.1,max(z0,z3)-.1))-ln; lift=.035
    def pt(z,f,sg): return np.array([sg*(wb(z)*(1-f)+wt(z)*f),yb-.012+(yr-yb)*f,z])
    A0=lambda f,sg: np.array([sg*(wb(z0)*(1-f)+wt(z1)*f),yb-.012+(yr-lift-yb)*f,z0+(z1-z0)*f]); C0=lambda f,sg: np.array([sg*(wb(z3)*(1-f)+wt(z2)*f),yb-.012+(yr-lift-yb)*f,z3+(z2-z3)*f]); u=np.linspace(-1,1,13); bow=.075 if kind not in ('jeep',) else .012
    scr=lambda F,s_,f: np.array([[*(F(f,1)*[a,1,1]+[0,0,s_*bow*(1-a*a)])] for a in u]); g.grid(np.array([scr(A0,1,f) for f in np.linspace(.03,.97,6)]),'glass'); g.grid(np.array([scr(C0,-1,f) for f in np.linspace(.03,.97,6)]),'glass')
    zs=np.linspace(z1+.02,z2-.02,15); X=[[(a*(wt(z)+.012),yr-lift+.045*(1-a**4)-.030*(2*abs((z-(z1+z2)/2)/(z1-z2)))**3,z+(bow*.8*(1-a*a) if j==0 else -bow*.8*(1-a*a) if j==14 else 0)) for a in np.linspace(-1,1,17)] for j,z in enumerate(zs)]; g.grid(np.array(X),roof); g.grid(np.array(X)*[.97,1,.97]-[0,.03,0],'canvas:beige')
    for sg in (-1,1):
        pil=.030 if kind!='modern' else .034; g.tube([A0(f,sg) for f in np.linspace(0,1,6)],pil*.75,roof,8); g.tube([C0(f,sg) for f in np.linspace(0,1,6)],pil*1.5,roof,8); g.tube([A0(1,sg)]+[np.array([sg*(wt(z)+.008),yr-lift-.004,z]) for z in np.linspace(z1,z2,8)]+[C0(1,sg)],pil*.8,roof,8)
        ms=[k['mid']]+([-1.05] if kind in ('wagon70','jeep') else [-.55] if kind=='van' else []); B=[]
        for mz in ms: b0,b1=np.array([sg*wb(mz),yb-.01,mz]),np.array([sg*wt(mz),yr-lift,mz-.02]); g.box(.030,np.linalg.norm(b1-b0),.052,bk if kind=='modern' else roof,*((b0+b1)/2),rotZ(sg*np.arctan2(abs(b0[0]-b1[0]),b1[1]-b0[1]))); B.append((b0,b1))
        g.raw([A0(.02,sg),C0(.02,sg),C0(.97,sg),A0(.97,sg)],[[0,1,2],[0,2,3]],'glass'); bz=np.linspace(z0-.02,z3+.02,14); g.tube([(sg*(side(k,z,yb-.05)+.002),yb-.035,z) for z in bz],.0065,ch if kind!='modern' else bk,6)
        # doors, handles, mirror, trim
        doors=[k['mid'],z0-.08]+([k['mid']-.86] if kind in ('sedan70','wagon70','modern','old50') else [])
        for z in doors: g.tube([(sg*(side(k,z,y)+.0005),y,z-(.10*np.clip((.55-y)/.3,0,1) if z<k['mid']-.5 else 0)) for y in np.linspace(.30,yb-.03,12)],.0032,'paint:12-12-12',5)
        g.tube([(sg*(side(k,z,.305)+.0005),.305,z) for z in np.linspace(z0-.08,(doors[2] if len(doors)>2 else k['mid']),12)],.0030,'paint:12-12-12',5)
        for z in ([k['mid']+.10,k['mid']-.76] if len(doors)>2 else [k['mid']+.10]): x=side(k,z,yb-.13); g.box(.020,.020,.125,ch,sg*(x+.012),yb-.13,z,r=.006)
        x=side(k,z0-.10,yb-.06); g.tube([(sg*(x-.01),yb-.03,z0-.16),(sg*(x+.075),yb+.05,z0-.13)],.006,ch,6); g.soft(.115,.075,.028,ch if kind!='modern' else body,sg*(x+.10),yb+.075,z0-.13,r=.013); kind in ('sedan70','wagon70','old50') and g.tube([(sg*(side(k,z,.60)+.003),.60,z) for z in np.linspace(L/2-.32,-L/2+.32,24) if min(abs(z-k['zf']),abs(z-k['zr']))>R or .60>r+R+.0],.0055,ch,6)
    # front: lamps, grille, bumpers
    f=L/2; em='carlamp' if lights else 'carglass'; red='tailon' if lights else 'tailoff'; yl=.625 if kind not in ('jeep','van','old50','modern') else dict(jeep=.86,van=.70,old50=.70,modern=.62)[kind]
    zf_=lambda x,y: next((z for z in np.linspace(f+.01,f-.6,90) if side(k,z,y)>=abs(x)),f-.1)
    for sg in (-1,1):
        if k['lamps'] in ('round1','round2'):
            for x_ in ((.60 if kind!='old50' else .50,) if k['lamps']=='round1' else (.665,.475)): rr=.092 if k['lamps']=='round1' else .078; x=x_*W/.835; z=zf_(x+rr*.6,yl)+.012; g.lathe([[rr*1.16,-.05],[rr*1.16,.0],[rr*1.05,.016],[rr*.98,.010]],ch,(sg*x,yl,z),28,rotX(np.pi/2),cap=False); g.lathe([[rr,.006],[rr*.8,.020],[rr*.4,.030],[0,.033]],em,(sg*x,yl,z),28,rotX(np.pi/2),cap=False)
        elif k['lamps']=='square': z=zf_(W*.80,yl)+.004; g.soft(.27,.135,.04,ch,sg*W*.70,yl,z-.012,r=.018); g.soft(.245,.11,.04,em,sg*W*.70,yl,z-.006,r=.018)
        else: P=np.array([(sg*x,yl+.03*(x/W-.6)+dy,zf_(x+.02,yl)+.006) for dy in (-.030,.030) for x in np.linspace(W*.52,W*.90,9)]).reshape(2,9,3); g.grid(P,em); g.tube(P[0],.006,'plastic:black',6); g.tube(P[1],.006,'plastic:black',6)
        z=-f; zb=-next((q_ for q_ in np.linspace(f+.01,f-.6,90) if side(k,-q_,yl+.03)>=W*.80),f-.1); g.soft(.20 if kind!='modern' else .32,.12 if kind!='modern' else .06,.05,red,sg*W*(.72 if kind!='modern' else .66),yl+.03,zb+.010,r=.016)
        g.lathe([[0,.012],[.028,.010],[.030,0]],'paint:206-104-24',(sg*W*.80,yl-.135,zf_(W*.80,yl-.135)+.004),16,rotX(np.pi/2),cap=False)
    zg=f+.020
    if k['grill']=='bars': g.box(W*.86,.125,.02,'paint:14-14-14',0,yl,zg-.012); [g.box(W*.86,.007,.020,ch,0,yl-.052+.021*i,zg-.002) for i in range(6)]; [g.box(.012,.135,.026,ch,s*W*.43,yl,zg-.003) for s in (-1,1)]
    elif k['grill']=='oval': [g.tube(np.stack([W*.40*np.cos(a),yl-.05+.115*np.sin(a),np.full(33,zg+.012)],1),.010,ch,8) for a in (np.linspace(0,2*np.pi,33),)]; [g.box(.008,.20*np.sqrt(max(0,1-(x/(W*.40))**2)),.02,ch,x,yl-.05,zg+.005) for x in np.linspace(-W*.36,W*.36,11)]; g.box(W*.72,.18,.02,'paint:12-12-12',0,yl-.05,zg-.010)
    elif k['grill']=='slots': [g.box(.030,.20,.02,'paint:10-10-10',x,yl,zg+.0) for x in np.linspace(-W*.32,W*.32,8)]
    elif k['grill']=='mesh': g.box(W*.66,.15,.02,'paint:10-10-10',0,yl-.085,zg-.02); [g.box(W*.66,.006,.02,'plastic:black',0,yl-.15+.03*i,zg-.012) for i in range(5)]
    for sg,zb in ((1,f),(-1,-f)):
        yB=.44 if kind not in ('jeep',) else .60; w=W*1.0
        if kind in ('modern',): g.soft(W*1.55,.06,.05,'plastic:black',0,.30,sg*(f-.05),r=.02)
        else: P=curve([(-w,yB,zb-sg*.20),(-w*.985,yB,zb-sg*.02),(-w*.86,yB,zb+sg*.055),(0,yB,zb+sg*.075),(w*.86,yB,zb+sg*.055),(w*.985,yB,zb-sg*.02),(w,yB,zb-sg*.20)],40); [g.tube(P+[0,dy,0],.028,ch if kind!='jeep' else 'plastic:black',10) for dy in (-.022,.022)]; [g.box(.03,.09,.03,'plastic:black' if kind=='sedan70' else ch,x,yB,zb+sg*.098,r=.008) for x in (-W*.42,W*.42)]
        if plate: g.box(.36,.10,.006,'paint:cream' if sg>0 else 'paint:yellow',0,yB+(.085 if sg<0 else -.005),zb+sg*(.108 if kind not in ('modern',) else .02))
    # inside
    g.box(W*1.72,.06,L*.56,'carpet_grey',0,.30,-.20); dz=z0-.10; g.soft(W*1.74,.20,.26,bk,0,yb-.055,dz-.04,r=.05); sw=np.array([.36,yb+.035,dz-.30]); g.tube(sw+(np.stack([.185*np.cos(np.linspace(0,2*np.pi,33)),.185*np.sin(np.linspace(0,2*np.pi,33)),0*np.linspace(0,1,33)],1))@rotX(-.45).T,.011,bk,8); g.tube([tuple(sw),(.36,yb-.09,dz-.05)],.02,bk,8); [g.box(.17,.020,.012,bk,*(sw+rotX(-.45)@np.array([s*.095,0,0])),rotX(-.45)) for s in (-1,1)]
    for sx in (-1,1): seats(g,sx*.36,k['mid']+.40,yb,seat)
    if kind in ('sedan70','wagon70','old50','modern','jeep'): seats(g,0,k['mid']-.44,yb,seat,1.30)
    if kind=='van': [seats(g,0,z,yb,seat,1.35) for z in (.05,-.85)]
    g.soft(.17,.045,.02,bk,0,yr-.17,z1+.10,r=.008)
    if taxi: g.soft(.30,.12,.12,'signon' if lights else 'paint:yellow',0,yr+.075,(z1+z2)/2+.15,r=.02)
    if rack: [g.tube([(-W*.62,yr+.09,z),(W*.62,yr+.09,z)],.011,ch,8) for z in np.linspace(z1-.15,z2+.15,5)]; [g.tube([(s*W*.62,yr+.09,z1-.12),(s*W*.62,yr+.09,z2+.12)],.012,ch,8) for s in (-1,1)]; [g.tube([(s*W*.62,yr-.02,z),(s*W*.62,yr+.09,z)],.009,ch,6) for s in (-1,1) for z in (z1-.15,z2+.15)]
    return g.pack()
def seats(g,x,z,yb,mat,w=.50): g.soft(w,.15,.50,mat,x,yb-.40,z,r=.055,puff=.02); g.soft(w,.62,.13,mat,x,yb-.06,z-.27,rotX(-.22),r=.055,puff=.02)
def wheel(g,x,z,r,sg,kind='sedan70'):
    w=.17 if kind not in ('jeep','modern') else .22; R=rotZ(-sg*np.pi/2); p=(x,r,z); g.lathe([[r*.62,-w/2],[r*.93,-w/2],[r*.985,-w*.40],[r,-w*.20],[r,w*.20],[r*.985,w*.40],[r*.93,w/2],[r*.62,w/2]],'tyre',p,44,R,cap=False)
    if kind=='modern': g.lathe([[r*.70,w*.40],[r*.66,w*.46],[r*.60,w*.30],[0,w*.05]],'paint:12-12-12',p,40,R,cap=False); [g.box(.030,.018,r*.52,'metal:170-172-176',*(np.array(p)+R@(rotY(a)@np.array([0,w*.42,r*.38]))),R@rotY(a),r=.005) for a in np.arange(10)*np.pi/5]; g.lathe([[r*.70,w*.36],[r*.71,w*.47],[r*.66,w*.47]],'metal:170-172-176',p,40,R,cap=False); g.lathe([[r*.16,w*.36],[r*.15,w*.48],[0,w*.49]],'metal:170-172-176',p,24,R,cap=False)
    else: m='metal:186-188-190'; pc='gloss:cream' if kind in ('old50','van') else m; g.lathe([[r*.64,w*.30],[r*.66,w*.47],[r*.62,w*.48],[r*.57,w*.30],[r*.44,w*.24],[r*.40,w*.36],[r*.30,w*.45],[r*.16,w*.49],[0,w*.50]],m if kind!='jeep' else 'gloss:cream',p,44,R,cap=False); [g.lathe([[.016,0],[.016,.004],[0,.004]],'paint:12-12-12',tuple(np.array(p)+R@(rotY(a)@np.array([0,w*.265,r*.505]))),10,R) for a in np.arange(12)*np.pi/6]
def carbase(M):   # colours of lamps and tyres
    n=M.n
    if 'carlamp' not in n: M.add('carlamp',(.5,.5,.5),.2,.05,em=(16.,14.5,11.),type=9); M.x[M.add('carglass',(.42,.43,.42),.10,.12)]=dict(coat=1.,crough=.04,flags=1); M.add('tailon',(.3,.01,.01),.3,.05,em=(5.5,.28,.12),type=9); M.x[M.add('tailoff',(.16,.008,.006),.16,.06)]=dict(coat=1.,crough=.06,flags=1); M.add('tyre',(.016,.016,.017),.82,.04); M.add('signon',(.5,.4,.1),.4,.04,em=(3.4,2.3,.55),type=9)
    return M
