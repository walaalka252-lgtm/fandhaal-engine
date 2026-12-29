from .vp import *
def hb_(z,y):
    y=np.asarray(y,float); z=np.asarray(z,float); L=104-40*np.clip(y/18.9,0,1)**1.25; u=np.clip((z-.9*(1-np.clip(y,0,19)/19))/L,0,1)
    b=14.1*(1-(1-u)**2.05); b*=1-.55*np.clip((z-205)/64,0,1)**2.0; return b
def top_(z):
    z=np.asarray(z,float); s=12.4+3.3*np.clip((151-z)/150,0,1)**2+2.0*np.clip((z-151)/118,0,1)**2
    return np.where(z<45.5,16.7+2.2*np.clip((45.5-z)/45.5,0,1)**1.6,np.where(z<61,s-1.2,s))
class Cam:
    def __init__(s,pos,look,fov=58,cx=None,cy=None,roll=0.0):
        cx=W/2 if cx is None else cx; cy=H/2 if cy is None else cy
        s.p=np.array(pos,float); f=np.array(look,float)-s.p; f/=np.linalg.norm(f); r=np.cross([0,1,0],f); r/=np.linalg.norm(r); u=np.cross(f,r)
        if roll: c,q=math.cos(roll),math.sin(roll); r,u=r*c+u*q,u*c-r*q
        s.R=np.stack([r,u,f]); s.k=H/2/math.tan(math.radians(fov/2)); s.cx,s.cy=cx,cy
    def __call__(s,P):
        q=(np.asarray(P,float)-s.p)@s.R.T; z=np.maximum(q[...,2],.5); return np.stack([s.cx+q[...,0]/z*s.k,s.cy-q[...,1]/z*s.k],-1),q[...,2]
    def horizon(s): f=s.R[2]; return s.cy+f[1]/math.hypot(f[0],f[2])*s.k
def norm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6)
KEY=norm(np.array([-.75,.55,-.55])); 
def shade(c0,c1,c2,l):   # l 0..1 -> dark, mid, light
    f=lambda h:np.array([int(mp(h)[i:i+2],16)/255 for i in (1,3,5)]); a,b,c=f(c0),f(c1),f(c2); l=np.clip(l,0,1)[...,None]
    return np.where(l<.5,a+(b-a)*l*2,b+(c-b)*(l*2-1))
def build():
    """list of (pts Nx3, rgb, alpha, bias) polygons plus lines/lights of the ship seen from ahead"""
    G=[]; LN=[]; LT=[]; R=np.random.RandomState(4)
    zs=np.r_[np.linspace(0,8,9),np.linspace(10,45.4,16),45.6,np.linspace(48,60.8,6),61.2,np.linspace(66,262,30)]
    for sd in (-1,1):
        for i in range(len(zs)-1):
            z0,z1=zs[i],zs[i+1]; T0,T1=float(top_(z0+1e-3)),float(top_(z1-1e-3)); n=12
            for j in range(n):
                f0,f1=j/n,(j+1)/n; P=np.array([[sd*hb_(z0,T0*f0),T0*f0,z0],[sd*hb_(z1,T1*f0),T1*f0,z1],[sd*hb_(z1,T1*f1),T1*f1,z1],[sd*hb_(z0,T0*f1),T0*f1,z0]])
                nn=norm(np.cross(P[2]-P[0],P[1]-P[3])); nn=nn*np.sign(nn[0]*sd+1e-9) if abs(nn[0])>1e-6 else nn
                l=max(0,float(nn@KEY)); amb=.16+.20*f1; far=clamp(z0/150)
                c=shade('#070515','#1B1448','#6152CF',np.array((.05+.17*f1**1.5)+l*(.34+.30*f1))); c=c*(1-.30*far)+RF(.16,.11,.42)*far*.50
                if f1<=.09: c=c*.6+RF(.16,.03,.08)*.4
                G.append((P,c,1.0,0.0))
        for f,wd,al,col in ((1.0,.24,.95,'#F3EBFF'),(.955,.14,.8,'#E8B261'),(.80,.05,.30,'#8E80F0'),(.62,.05,.26,'#8E80F0'),(.44,.05,.22,'#8E80F0'),(.27,.05,.2,'#8E80F0')):
            for a,b in ((0,45.4),(45.7,60.9),(61.3,250)):
                q=np.linspace(a,b,26); y=top_(q)*f; LN.append((np.stack([sd*(hb_(q,y)+.05),y,q],-1),wd,col,al))
        for yy,z0,z1,st,on in ((10.4,18,250,2.3,.86),(7.5,24,240,2.9,.74),(4.8,32,225,3.4,.6)):
            for z in np.arange(z0,z1,st):
                if R.rand()<on and int(z*1.3)%8: LT.append((np.array([sd*(float(hb_(z,yy))+.08),yy+(float(top_(z))-13)*.25,z]),.30,'p',R.rand()))
        # anchor
        LT.append((np.array([sd*(float(hb_(9.0,12.4))+.15),12.4,9.0]),.42,'a',0))
    def box(x0,x1,y0,y1,z0,z1,cf,sidec,topc=(.30,.25,.62)):
        F=np.array([[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0]]); G.append((F,RF(*cf),1,.2))
        for x,cc in ((x0,sidec[0]),(x1,sidec[1])): 
            for a,b in zip(np.linspace(z0,z1,9)[:-1],np.linspace(z0,z1,9)[1:]): G.append((np.array([[x,y0,a],[x,y0,b],[x,y1,b],[x,y1,a]]),RF(*cc),1,0))
        G.append((np.array([[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]]),RF(*topc),1,0))
    f_=(.50,.45,.86); sl=((.62,.56,.98),(.25,.20,.52))
    box(-13.6,13.6,13.3,16.2,61.5,215,f_,sl); box(-13.4,13.4,16.2,19.3,63.0,212,(.56,.50,.92),sl); box(-10.6,10.6,19.3,21.9,66,205,(.50,.44,.85),sl); box(-14.4,14.4,21.6,22.2,65.2,69,(.60,.54,.95),sl); box(-7.6,7.6,21.9,24.6,65.8,76,(.62,.56,.97),sl)
    for xb in (-13.4,13.4): box(xb-1.0,xb+1.0,22.2,24.6,65.2,68,(.66,.60,1.0),sl)
    def fw(x,y,z,w,h): LT.append((np.array([x,y,z-.06]),(w,h),'f',R.rand()))
    for x in np.arange(-12.4,12.5,1.55): fw(x,14.9,61.5,.72,1.0)
    for x in np.arange(-12.2,12.3,1.35): fw(x,17.9,63.0,.80,1.15)
    for x in np.arange(-6.8,6.9,1.05): fw(x,23.5,65.8,.72,.85)
    for x in np.arange(-9.6,9.7,1.6): 
        if abs(x)>1: fw(x,20.6,66,.55,.7)
    for sd in (-1,1):
        for z in np.arange(65,205,1.9): LT.append((np.array([sd*13.68,14.9,z]),(.85,1.0),'s',R.rand())); LT.append((np.array([sd*13.48,17.9,z]),(.95,1.2),'s',R.rand()))
        for z in np.arange(80,200,9.8):  # lifeboats
            P=np.array([[sd*12.6,20.0,z],[sd*12.9,21.4,z-.6],[sd*12.9,21.5,z+8.4],[sd*12.6,20.0,z+7.6]]); G.append((P,RF(.86,.82,1.0) if sd<0 else RF(.40,.35,.70),1,.4))
    rk=.166
    for k,z in enumerate((82.,116.5,152.,187.)):
        th=np.linspace(0,2*np.pi,25); y0,y1,yb=20.,42.6,37.7
        for a,b in zip(th[:-1],th[1:]):
            m=(a+b)/2; nn=np.array([math.cos(m),0,math.sin(m)]); 
            if nn[2]>.55: continue
            l=max(0,-nn[0]*.80-nn[2]*.45); rimr=max(0,nn[0]-.55)
            for ya,ybb,cs in ((y0,yb,('#2E1626','#A8602F','#FFC27A')),(yb,y1,('#07060B','#1D173C','#5B4FB8'))):
                n=5 if ya==y0 else 2
                for j in range(n):
                    A,B=mix(ya,ybb,j/n),mix(ya,ybb,(j+1)/n); p=lambda t,y:[3.0*math.cos(t),y,z+3.75*math.sin(t)+(y-20)*rk]
                    c=shade(*cs,np.array(.10+.72*l+.10*(j/n)))+RF(.25,.18,.6)*rimr*.55; c=c*(1-.13*k)+RF(.18,.12,.42)*.13*k
                    G.append((np.array([p(a,A),p(b,A),p(b,B),p(a,B)]),c,1,0))
        G.append((np.array([[3.0*math.cos(t),y1,z+3.75*math.sin(t)+(y1-20)*rk] for t in th[:-1]]),RF(.04,.03,.08),1,0))
    # mast, stays
    mt=lambda y:np.array([0,y,42+(y-17)*.11]); LN.append((np.array([mt(17),mt(60)]),.62,'#6F62B4',1)); LN.append((np.array([mt(17)-[.15,0,0],mt(60)-[.05,0,0]]),.2,'#D9D0FF',.8))
    LN.append((np.array([mt(30.6)-[0,0,.3],mt(32.6)-[0,0,.3]]),2.5,'#6A5EB2',1)); LN.append((np.array([mt(32.5)-[0,0,.4],mt(32.8)-[0,0,.4]]),2.7,'#D9D0FF',.9))
    for q in ([0,18.6,3],[-6,17.4,22],[6,17.4,22],[-9.5,16.7,40],[9.5,16.7,40]): LN.append((np.array([mt(48),np.array(q,float)]),.07,'#B3A8FF',.55))
    for x in (-2.2,2.2): LN.append((np.array([mt(54)+[x*.4,0,0],np.array([x,52,225.])]),.07,'#B3A8FF',.35))
    LT.append((mt(41)-[0,0,.5],.5,'m',1)); LT.append((np.array([-14.6,23.4,65]),.42,'g',1)); LT.append((np.array([14.6,23.4,65]),.42,'r',1))
    return G,LN,LT
def facing(sd,z,y,cam,s):
    e=.6; p=lambda a,b:np.array([sd*float(hb_(a,b)),b,a]); q=p(z,y); n=np.cross(p(z+e,y)-q,p(z,y+e)-q); n=n*(1 if n[0]*sd>=0 else -1) if abs(n[0])>1e-5 else n
    if z<1.5: n=n+np.array([0,0,-.02])
    return float(np.dot(n*s,cam.p-q*s))>0
_B=None; NAME=['TITANIC']
def draw_bow(cv,cam,flip=False,glowk=1.0,letters=1.0):
    global _B
    if _B is None:
        G,LN,LT=build(); V=np.concatenate([g[0] for g in G]); ix=np.cumsum([0]+[len(g[0]) for g in G]); _B=(G,LN,LT,V,ix,np.add.reduceat(V,ix[:-1])/np.diff(ix)[:,None])
    G,LN,LT,V,ix,ce=_B; s=np.array([1,-1,1]) if flip else np.array([1,1,1])
    P,z=cam(V*s); D=lambda q:np.linalg.norm(q*s-cam.p,axis=-1); items=[(d-G[i][3],0,i) for i,d in enumerate(D(ce))]
    for i,(pts,wd,c,al) in enumerate(LN):
        if len(pts)>4:
            for k in range(len(pts)-1):
                q=(pts[k]+pts[k+1])/2
                if facing(np.sign(q[0]) or 1,q[2],q[1],cam,s): items.append((-1e3+i*.01,1,(i,k)))
            continue
        dd=D((pts[1:]+pts[:-1])/2); items+=[(d-.8-(2.5 if len(pts)==2 else 0),1,(i,k)) for k,d in enumerate(dd)]
    for i,l in enumerate(LT):
        if l[2] in 'pa':
            if facing(np.sign(l[0][0]),l[0][2],l[0][1],cam,s): items.append((-1e3+5,2,i))
        elif l[2]=='s' and (cam.p[0]-l[0][0])*np.sign(l[0][0])<0: continue
        else: items.append((float(D(l[0]))-1.4,2,i))
    LP=[cam(l[0]*s) for l in LN]; TP=[cam(l[0]*s) for l in LT]; items.sort(key=lambda q:-q[0])
    for _,kd_,i in items:
        if kd_==0:
            p=P[ix[i]:ix[i+1]]
            if z[ix[i]:ix[i+1]].min()<1: continue
            c=np.clip(G[i][1],0,1); q=skia.Path(); q.addPoly([skia.Point(float(a),float(b)) for a,b in p],True); col=skia.Color4f(float(c[0]),float(c[1]),float(c[2]),1)
            cv.drawPath(q,skia.Paint(Color4f=col,AntiAlias=True,Style=skia.Paint.kStrokeAndFill_Style,StrokeWidth=.9)); continue
        if kd_==1:
            (i,k)=i; pts,wd,c,al=LN[i]; p,zz=LP[i]
            if zz[k:k+2].min()<1: continue
            cv.drawLine(float(p[k,0]),float(p[k,1]),float(p[k+1,0]),float(p[k+1,1]),stroke(c,max(.8,wd*cam.k/float(zz[k:k+2].mean())),al,cap='butt' if (al<.5 or wd>1.5) else 'round')); continue
        p3,sz,kd,r=LT[i]; p,z1=TP[i]
        if z1<1: continue
        k=cam.k/float(z1); x,y=float(p[0]),float(p[1]); col=cmix('#FFC06A','#FFF1D2',r)
        if kd=='p':
            cv.drawCircle(x,y,max(.8,sz*k),fill(col)); (sz*k>2.4) and cv.drawCircle(x,y,sz*k*2.6,fill('#FFB054',.16*glowk,MaskFilter=blurmask(sz*k*1.6),BlendMode=skia.BlendMode.kPlus))
        elif kd in 'fs':
            w_,h_=sz; w_=w_*k*(1 if kd=='f' else .30); h_=h_*k
            cv.drawRect(skia.Rect.MakeXYWH(x-w_/2,y-h_/2,w_,h_),fill(col,.95) if r<.9 else fill('#17123A',.9))
        elif kd=='a':
            cv.drawCircle(x,y,sz*k*.8,fill('#05040C')); q=1 if not flip else -1
            cv.drawLine(x,y,x,y+1.6*k*q,stroke('#7E72D6',.24*k,.95)); cv.drawPath(spline([(x-.72*k,y+1.05*k*q),(x,y+1.72*k*q),(x+.72*k,y+1.05*k*q)]),stroke('#7E72D6',.26*k,.95))
        else:
            cc={'m':'#FFFFFF','g':'#3BE08A','r':'#FF3B46'}[kd]; cv.drawCircle(x,y,sz*k*4.2,fill(cc,.42*glowk,MaskFilter=blurmask(sz*k*2.6),BlendMode=skia.BlendMode.kPlus)); cv.drawCircle(x,y,max(1.6,sz*k*.75),fill(cc)); cv.drawCircle(x,y,max(.8,sz*k*.35),fill('#FFFFFF'))
    if letters>0 and not flip:
        for sd in ((-1,) if cam.p[0]<-3 else (1,) if cam.p[0]>3 else ()):
            nz=min(1.65,1.65*8.6/max(.1,tw(NAME[0],'bodoni-moda-700-normal',1.65,.16))); t=tpath(NAME[0],'bodoni-moda-700-normal',nz,0,0,track=.16); w_=t.getBounds().right(); o=skia.Path(); zc=15.5
            n=t.countPoints(); 
            it=skia.Path.Iter(t,False); 
            def mp(p):
                u=(p.x()-w_/2)*.98; z=zc+(-u if sd<0 else u); y=13.6-p.y(); q,_=cam(np.array([sd*(float(hb_(z,y))+.12),y,z])); return float(q[0]),float(q[1])
            while True:
                v,pp=it.next()
                if v==skia.Path.kDone_Verb: break
                pp=list(pp)
                if v==skia.Path.kMove_Verb: o.moveTo(*mp(pp[0]))
                elif v==skia.Path.kLine_Verb: o.lineTo(*mp(pp[1]))
                elif v==skia.Path.kQuad_Verb: o.quadTo(*mp(pp[1]),*mp(pp[2]))
                elif v==skia.Path.kConic_Verb: o.quadTo(*mp(pp[1]),*mp(pp[2]))
                elif v==skia.Path.kCubic_Verb: o.cubicTo(*mp(pp[1]),*mp(pp[2]),*mp(pp[3]))
                elif v==skia.Path.kClose_Verb: o.close()
            cv.drawPath(o,fill('#F2C77A',.95*letters))
if __name__=='__main__':
    import time
    out=[]
    for pos,look,fov in (((-20,3.2,-44),(-7,23,30),60),((-26,3,-36),(-8,23,34),62),((-12,2.6,-46),(-3,24,20),58)):
        a,s,cv=surf(); cv.clear(C('#2A1C78')); c=Cam(pos,look,fov); t=time.time(); draw_bow(cv,c); print(time.time()-t,c.horizon()); out.append(cv2.resize(a[...,:3],None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA))
    cv2.imwrite('v.jpg',np.hstack(out),[1,92])
