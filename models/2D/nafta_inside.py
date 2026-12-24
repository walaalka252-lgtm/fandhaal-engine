from core3 import *; from shapes import pth; import scF; from scipy.interpolate import splprep,splev
# his own outline, traced from the footage at 40.2 s (footage pixels), from the left arm over the cap to the right arm
OUTL=[(508,930),(512,840),(520,745),(534,662),(556,590),(596,543),(664,521),(742,502),(806,486),(838,470),(832,440),(816,412),(806,384),(797,352),(786,315),(781,284),(788,266),(798,256),(800,205),(812,146),(840,88),(886,51),(942,37),(992,39),(1036,57),(1078,86),(1106,126),(1118,172),(1124,226),(1125,264),(1130,284),(1124,318),(1112,362),(1101,398),(1085,430),(1078,456),(1104,470),(1166,483),(1240,492),(1300,503),(1346,541),(1386,592),(1414,655),(1428,745),(1436,840),(1440,930)]
def smooth_(p,n=520,s=60):
    p=np.array(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T)**.6)]; tck,_=splprep(p.T,u=d/d[-1],s=s,k=3); x,y=splev(np.linspace(0,1,5000),tck); L=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]; v=np.linspace(0,L[-1],n); return np.c_[np.interp(v,L,x),np.interp(v,L,y)]
OL=smooth_(OUTL)
_OF={}
def off(f):
    """how far his head has moved since the traced frame"""
    f=int(max(1165,min(1262,f)))
    if not _OF:
        g=lambda i:cv2.GaussianBlur(cv2.cvtColor(footage(i),cv2.COLOR_BGR2GRAY),(0,0),2).astype(np.float32); T0_=g(1205)[40:340,800:1120]; o=[]
        for i in range(1165,1263): r=cv2.matchTemplate(g(i)[0:420,740:1180],T0_,cv2.TM_CCOEFF_NORMED); _,_,_,p=cv2.minMaxLoc(r); o.append((p[0]-60,p[1]-40))
        o=np.array(o,float); o=np.c_[gaussian_filter1d(o[:,0],2.2),gaussian_filter1d(o[:,1],2.2)]
        for i in range(1165,1263): _OF[i]=o[i-1165]
    return _OF[f]
def mapm(M,q):
    m=np.array([M[i] for i in range(9)]).reshape(3,3); h=np.c_[q,np.ones(len(q))]@m.T; return h[:,:2]/h[:,2:]
HE=np.array([958.,648.])     # where the light sits
def tree():
    r=np.random.RandomState(4); N=190; i=np.linspace(8,len(OL)-9,N).astype(int); tg=OL[i]; k=.80+.185*r.rand(N)**.6; nx=950.; ny=500.; O=[]; s=np.linspace(0,1,120)[:,None]
    for (x,y),q in zip(tg,k):
        if y<470: c=np.array([948.,270.]); e=c+(np.array([x,y])-c)*q; p1=np.array([nx+(e[0]-nx)*.16,ny+34]); p2=np.array([nx+(e[0]-nx)*.62,min(ny-95,e[1]+110)]); p1[0]=np.clip(p1[0],884,1012); 
        else: c=np.array([958.,720.]); e=c+(np.array([x,y])-c)*q; p1=HE+np.array([(e[0]-HE[0])*.34,-70*(1 if y<700 else .2)]); p2=e+np.array([-(e[0]-HE[0])*.30,-44])
        O.append((1-s)**3*HE+3*(1-s)**2*s*p1+3*(1-s)*s*s*p2+s**3*e)
    return np.array(O),r.rand(N),r.rand(N)
TR=None
def inner(t,fr):
    """the card is gone, only his outline is left, and what is inside it"""
    global TR
    if TR is None: TR=tree()
    f=t*30; body=1-P(t,39.10,.85,SOFT); ph=1-P(t,39.95,.65,SOFT); a,M,(px,py,z,fx,fy)=scF.ident(t,fr,body,ph); s,cv=on(a); d=off(f)
    mp_=lambda q:mapm(M,np.c_[px+(q[:,0]+d[0]*(1-P(t,40.4,.8))-fx)*z,py+(q[:,1]+d[1]*(1-P(t,40.4,.8))-fy)*z]); O=mp_(OL); sil=P(t,39.95,.65,SOFT); 
    if sil>0:
        g=pth(O,True); g2=pth(np.vstack([O,[O[-1,0],H+60],[O[0,0],H+60]]),True); cv.drawPath(g2,fill(K0,.50*sil,MaskFilter=blurmask(44))); cv.drawPath(g2,skia.Paint(AntiAlias=True,Alphaf=float(sil),Shader=lin((0,120),(0,1080),['#0A3354','#041E35','#010B16'],[0,.45,1])))
    li=P(t,40.45,1.55,SOFT); L=fbuf()
    if li>0:
        T_,r1,r2=TR; N,m=T_.shape[:2]; s_=np.linspace(0,1,m)[None]; q=T_.copy(); amp=np.sin(np.pi*s_)**1.0*7; q[...,0]+=amp*np.sin(s_*7+r1[:,None]*6.28+t*.9); q[...,1]+=amp*.7*np.cos(s_*6+r2[:,None]*6.28+t*.7); p=mp_(q.reshape(-1,2)).reshape(N,m,2)
        gr=np.clip((li*1.45-s_)/.35,0,1); pu=.52+.48*np.clip(np.cos(2*np.pi*(s_*.95-(t-40.4)*.62+r1[:,None]*.10)),0,1)**2; al=.62*gr*pu*(1-.55*s_**1.5)*(.7+.6*r2[:,None]); q_=r1[:,None]; silk(L,p,al,mix(1.0,1.35,r2)[:,None],bgr3(WH)*(1-q_*.62)+bgr3(L2)*(q_*.62))
        hx_,hy=mp_(HE[None])[0]; R=(38+6*math.sin(t*3.9))*li; e=np.exp(-((XX-hx_)**2+(YY-hy)**2)/(2*R*R+1)); L+=(e*.95*li)[...,None]*bgr3('#EAF9FF')+(np.exp(-((XX-hx_)**2+(YY-hy)**2)/(2*(R*3.4)**2+1))*.38*li)[...,None]*bgr3(L2)
        x=film(a[...,:3].astype(np.float32)+L+bloom(L,(.42,.42,.40),(2.4,9,28))); a=bgra(u8(x)); s,cv=on(a)
    k=P(t,39.22,1.35,SOFT)
    if k>0:
        O2=np.vstack([O,[[O[-1,0]+2,H+60]]]) if k>=1 else O; O2=np.vstack([[[O[0,0]-2,H+60]],O2]) if k>=1 else O2; g=trim(pth(O),0,k) if k<1 else pth(O2); cv.drawPath(g,stroke(L2,16,.42,MaskFilter=blurmask(11),BlendMode=skia.BlendMode.kPlus)); cv.drawPath(g,stroke(WH,5.0,1))
        if k<1: x,y=O[int(k*(len(O)-1))]; cv.drawCircle(float(x),float(y),30,skia.Paint(Shader=rad((float(x),float(y)),30,[(WH,1),(L2,.5),(L2,0)],[0,.35,1])))
    lab=lambda q,x,y,wd,near,sz,c=WH,f=DM:disp(cv,q,x,y,t,w(wd,near)-.05,sz,c,'l',f)
    x=104; disp(cv,'aqoonsigaaga',x,318,t,w('aqoonsigaaga')+.02,70,WH,'l',DS); disp(cv,'dhabta ahi',x,398,t,w('dhabta')-.05,70,WH,'l',DS); lab('waa waxa',x,520,'waa',41.0,50,P1); pen(cv,'gudaha',x+16,706,186,P(t,w('gudaha')-.16,.95,SOFT),w_=8.0,ga=.42); lab('aad ka tahay',x,842,'aad',41.9,50,P1)
    return a
if __name__=='__main__':
    import sys,time
    o=[]
    for t in map(float,sys.argv[2:]): t0=time.time(); o.append(inner(t,footage(t*30))); print(t,round(time.time()-t0,2))
    sheet(o,sys.argv[1],.66 if len(o)<=4 else .42,2 if len(o)<=4 else 3)
