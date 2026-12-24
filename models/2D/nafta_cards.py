from core3 import *; from core3 import _L; from shapes import PP,pth; from bow import Cam; import people
F32=lambda *v:np.ascontiguousarray(np.array(v,np.float32))
ZP=1.55; XP=1.42                        # where the person sits (metres)
WIN=(-4.4,.15,1.95,1.25,3.45,3,3,.07); DL=np.array([.80,-.335,.20]); DL=DL/np.linalg.norm(DL); ZW=4.3
def cam_at(t):
    k=P(t,46.4,7.6,DRIFT); q=P(t,55.05,3.0,bez(.45,.05,.45,1)); p=np.array([mix(-.35,.10,k),mix(1.55,1.50,k),mix(-5.0,-4.55,k)]); l=np.array([mix(.05,.16,k),mix(1.42,1.38,k),3.0]); return Cam(p,l,41.),q
def lightmap(cam,sc=2,ns=26):
    h,w_=H//sc,W//sc; a,b,d=(np.zeros((h,w_),np.float32) for _ in range(3)); _L.room(a,b,d,w_,h,float(sc),F32(*cam.p),np.ascontiguousarray(cam.R.astype(np.float32)).ravel(),F32(cam.k,cam.cx,cam.cy),F32(*WIN),F32(*DL),float(ZW),ns); return a,b,d
_S={}
def silh():
    """picture of the person used for the cast shadow; 400 px per metre"""
    if 's' not in _S:
        a,s,cv=surf(640,640); b,c,_=people.thinker(); cv.translate(380,560); cv.scale(400,-400); cv.drawPath(b,fill('#FFFFFF')); cv.drawPath(c,fill('#FFFFFF')); s.flushAndSubmit(); _S['s']=cv2.GaussianBlur(a[...,3],(0,0),2.2)
    return _S['s']
def dust(L,cam,t,al):
    if 'd' not in _S: r=np.random.RandomState(3); _S['d']=(np.c_[r.rand(260)*7-3.6,r.rand(260)*3.2,r.rand(260)*4.6-1.2],r.rand(260),r.rand(260)*6.28)
    p,m,ph=_S['d']; q=p.copy(); q[:,0]+=.10*np.sin(t*.35+ph); q[:,1]=(q[:,1]+t*.018*(.5+m))%3.2; P_,z=cam(q); tt=(q[:,0]-WIN[0])/DL[0]; yy=q[:,1]-DL[1]*tt; zz=q[:,2]-DL[2]*tt; ins=((yy>WIN[3])&(yy<WIN[4])&(zz>WIN[1])&(zz<WIN[2]))
    for (x,y),z_,m_,i,h_ in zip(P_,z,m,ins,ph):
        if i and z_>.6 and 0<x<W and 0<y<H: r_=(.6+1.7*m_)*5/z_; x0,x1,y0,y1=int(x-6),int(x+7),int(y-6),int(y+7)
        else: continue
        if x0<0 or y0<0 or x1>W or y1>H: continue
        g=np.exp(-((XX[y0:y1,x0:x1]-x)**2+(YY[y0:y1,x0:x1]-y)**2)/(2*(r_*.7+.4)**2)); L[y0:y1,x0:x1]+=g[...,None]*bgr3('#CFF1FF')*(.30*al*(.5+.5*math.sin(t*1.3+h_)))
def roomscene(t,dim=1.0):
    """an empty room, light of one window, one person"""
    cam,_=cam_at(t); a,b,d=lightmap(cam); h,w_=a.shape; u=((np.arange(w_)+.5)*2-cam.cx)/cam.k; v=-((np.arange(h)+.5)*2-cam.cy)/cam.k; D=cam.R[0][None,None]*u[None,:,None]+cam.R[1][None,None]*v[:,None,None]+cam.R[2][None,None]; D=D/np.linalg.norm(D,axis=-1,keepdims=True); P_=cam.p+D*d[...,None]
    # his shadow: from each lit point look back towards the window
    tt=(P_[...,2]-ZP)/DL[2]; sx=P_[...,0]-DL[0]*tt-XP; sy=P_[...,1]-DL[1]*tt; sh=cv2.remap(silh(),(sx*400+380).astype(np.float32),(560-sy*400).astype(np.float32),cv2.INTER_LINEAR,borderValue=0).astype(np.float32)/255*(tt>0); sh=cv2.GaussianBlur(sh,(0,0),5.5,sigmaY=1.6)
    wall_=(P_[...,2]>ZW-.02); n=cv2.resize(noise(12,5),(w_,h)); base=np.where(wall_[...,None],bgr3('#0A3C60'),bgr3('#06243C')); fall=np.exp(-((P_[...,0]+1.4)/4.6)**2)*np.where(wall_,np.exp(-((P_[...,1]-.9)/2.6)**2),np.exp(-((P_[...,2]-2.2)/3.4)**2)); im=base*(.20+.80*fall)[...,None]*(.86+.28*n)[...,None]
    im=im*np.where(wall_,1,np.clip((P_[...,2]+3.2)/4.2,.15,1))[...,None]; ed=np.exp(-np.abs(P_[...,2]-ZW)*7)*(~wall_)+np.exp(-P_[...,1]*9)*wall_; im*=(1-.32*ed)[...,None]
    lit=a*(1-.93*sh); im+=lit[...,None]*bgr3('#8FDCF8')*np.where(wall_,3.0,1.42)[...,None]; be=cv2.GaussianBlur(b,(0,0),3); im+=be[...,None]*bgr3('#1C9AD0')*.30
    G=cv2.resize(im.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); L=fbuf(); dust(L,cam,t,dim); return cam,G+L
def person(cv,cam,t,al=1.0,rim=1.0,lineal=0.0):
    """the one who sits there: dark, with light from the window along the edges"""
    p,z=cam(np.array([[XP,0,ZP]])); X,Y=map(float,p[0]); s_=cam.k/float(z[0]); b,c,h_=people.thinker(); cv.save(); cv.translate(X,Y); cv.scale(s_,-s_)
    cv.drawOval(skia.Rect.MakeLTRB(-.55,-.045,.36,.045),fill(K0,.55*al,MaskFilter=blurmask(.03))); layer(cv,al)
    for q,c0,c1 in ((c,'#06263F','#02101E'),(b,'#0B3050','#020D19')): cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((-.6,1.2),(.3,.1),[c0,c1])))
    for q,wd in ((c,.5),(b,1.)):
        cv.save(); cv.clipPath(q,True)
        rz_=min(1.,(250/s_)**.75)
        for dx,dy,cc,a_,bl in ((.030*rz_,-.012*rz_,'#1AA8D2',.75,.012*rz_),(.011*rz_,-.005*rz_,'#DDF6FF',1.0,.0032*rz_)):
            m=skia.Matrix(); m.setTranslate(dx,dy); u=skia.Path(q); u.transform(m); r_=skia.Path(); r_.addRect(skia.Rect.MakeLTRB(-1.2,-.5,1,2)); inv=skia.Op(people._sc(r_,2000),people._sc(u,2000),skia.PathOp.kDifference_PathOp); cv.drawPath(people._sc(inv,1/2000),fill(cc,a_*rim*wd,MaskFilter=blurmask(bl)))
        cv.restore()
    cv.restore(); cv.restore(); return X,Y,s_,h_
def thoughts(L,X,Y,s_,t,k1,k2,al=1.0):
    """what goes on in someone who is alone: threads that rise and fill the room. k1 first thread, k2 the whole cloud"""
    hx,hy=X-.27*s_,Y-1.24*s_; N=150; M=170; i=np.arange(N); s=np.linspace(0,1,M)[None]; b=(i%5)[:,None]; v=((i//5)/(N/5)-.5)[:,None]; on_=np.clip((k1*6-(i/ N*0+ (i%5)*0))/1,0,1); grow=np.where(i<16,k1,k2*np.clip(1.25-.25*(i/N),0,1))[:,None]
    a_=s**1.25*(1+.0*v); sm=np.where(i<16,.42,1.)[:,None]; xx=hx+40*s-120*np.sin(s*2.2+b*.3)*s+(26+360*a_)*sm*np.sin(s*(3.4+b*.75)+b*1.9-t*.55+v*1.25)*s**.55+v*130*s*sm; yy=hy-14-(600*s**.92)+(20+92*a_)*np.sin(s*(5.2+b*.6)+b*2.3+t*.62+v*1.8)*s**.6+v*60*s
    ga=np.clip((grow*1.12-s)/.16,0,1); fl=.60+.40*np.sin(2*np.pi*(s*1.5-t*.42)+b); alp=(.10+.30*(1-s)**.6)*ga*fl*al*np.where(i<16,1.2,1.)[:,None]; q=(i/N)[:,None]; silk(L,np.stack([xx,yy],-1),alp,1.15,bgr3(WH)*(1-q*.7)+bgr3(L2)*(q*.7)); return hx,hy
def alone(t):
    cam,G=roomscene(t); a=bgra(u8(film(G))); s,cv=on(a); X,Y,s_,h_=person(cv,cam,t); L=fbuf(); k1=P(t,w('naftaada',48.1)-.1,1.5,SOFT); k2=P(t,w('sideed',50.8)-.25,2.5,bez(.4,0,.25,1)); 
    if k1>0: hx,hy=thoughts(L,X,Y,s_,t,k1,k2); g=np.exp(-((XX-hx)**2+(YY-hy)**2)/(2*(13+5*k2)**2)); L+=(g*.62*k1)[...,None]*bgr3('#DDF6FF'); a=bgra(u8(film(a[...,:3].astype(np.float32)+L+bloom(L,(.42,.42,.40),(2.4,9,26))))); s,cv=on(a)
    o=(53.10,.5); pen(cv,'keligaa',118,400,232,P(t,w('keligaa',47.5)-.16,1.05,SOFT),w_=8.4,ga=.42,al=1-P(t,53.15,.6,SOFT)); o1=(49.62,.35); disp(cv,'naftaada maxay',128,560,t,w('naftaada',48.1)-.05,78,WH,'l',DS,o1); disp(cv,'qabataa?',128,648,t,w('qabataa')-.05,78,WH,'l',DS,o1); disp(cv,'sideed',128,560,t,w('sideed',50.8)-.05,78,WH,'l',DS,o); disp(cv,'u fekertaa?',128,648,t,w('u',52)-.05,78,WH,'l',DS,o)
    return a
# ---- the same person, now with people all around
CR=None
def crowd_list():
    global CR
    if CR is None:
        r=np.random.RandomState(21); o=[]
        for (z0,z1,n,xw) in ((5.2,9.5,26,8.2),(2.7,4.6,11,5.0)):
            for i in range(n):
                z=z0+(z1-z0)*r.rand(); x=-xw+2*xw*(i+.5+.55*(r.rand()-.5))/n
                if z<4.6 and abs(x-XP)<.55: x+=.9*np.sign(x-XP+1e-3)
                o.append((x,z,'wmkwqmwo'[r.randint(8)],r.randint(9),(r.rand()-.5)*.16,r.rand()))
        for x,z,k,sd in ((-2.25,-.75,'m',2),(-1.15,.35,'w',1),(3.05,-.35,'k',3),(2.62,.75,'w',4),(-3.0,.8,'k',1)): o.append((x,z,k,sd,(.03 if x<0 else -.03),.5))
        CR=sorted([q+(.93+.13*r.rand(),) for q in o],key=lambda q:-q[1])
    return CR
def env():
    if 'env' not in _S:
        import soundfile as sf; x,sr=sf.read('c.wav'); n=sr/30; e=np.array([np.sqrt(np.mean(x[int(i*n):int((i+1)*n)]**2)+1e-9) for i in range(T.n)]); e=np.clip((20*np.log10(e)+46)/32,0,1); _S['env']=np.convolve(np.r_[e[:3],e,e[-3:]],[.08,.2,.44,.2,.08],'same')[3:-3]
    return _S['env']
def crowd(t,fr):
    """dark figures in the blue haze; the camera goes to the one who sits, into the head: there is the voice"""
    cam,q=cam_at(t); k=P(t,53.15,1.35,SOFT)
    # the way to the head: dolly in, keep the head in view
    hd=np.array([XP-.285,1.215,ZP]); p0=cam.p; f0=cam.R[2]; goal=hd+np.array([.0,.0,-.55]); e=q; dz=(1-(1-e)**1.0); p=p0+(goal-p0)*(1-(.115)**dz)/(1-.115); d=hd-p; d/=np.linalg.norm(d); f=f0*(1-smooth(e*1.6))+d*smooth(e*1.6); cam=Cam(p,p+f,41.)
    hor=cam.horizon(); G=wall(t,.42,clamp(hor/H-.10,.1,.9),.62,.50,.92,seed=11,lo=.05); fl=np.clip((YY-hor)/(H-hor+1),0,1)[...,None]; G=G*(1-.80*fl**.55)
    if k<1: _,R=roomscene(t); G=R*(1-k)+G*k
    a=bgra(u8(film(G))); s,cv=on(a); done=False; env_=env(); ev=float(np.mean(env_[max(0,int(t*30)-2):int(t*30)+1]))
    def sitter():
        nonlocal a,s,cv
        X,Y,s_,h_=person(cv,cam,t,1.0,1-.45*k); L=fbuf(); li=1-.0*k; hx,hy=X-.27*s_,Y-1.24*s_
        if q<.02: thoughts(L,X,Y,s_,t,1,1,(1-P(t,53.1,1.0,SOFT))); g=np.exp(-((XX-hx)**2+(YY-hy)**2)/(2*18**2)); L+=(g*.62*(1-P(t,53.1,1.0,SOFT)))[...,None]*bgr3('#DDF6FF')
        # the thread inside: moves with the voice that is heard
        il=P(t,53.9,1.1,SOFT)*(1-P(t,55.80,.60,LIN))
        if il>0:
            n=26; M=90; u=np.linspace(-1,1,M)[None]; j=(np.arange(n)/n-.5)[:,None]; am=(.18+.95*ev)*np.cos(u*np.pi/2)**1.3; cx,cy=X-.262*s_,Y-1.225*s_; R=.088*s_; px=cx+u*R*np.ones((n,1)); py=cy+R*.62*am*np.sin(u*5.2+t*6.0+j*2.2)*(.35+1.3*np.abs(j))+j*R*.5; silk(L,np.stack([px,py],-1),.55*il*np.cos(u*np.pi/2)**.7,max(1.,1.0*s_/230.),bgr3(WH)[None]*np.ones((n,1)))
        if L.any(): a=bgra(u8(film(a[...,:3].astype(np.float32)+L+bloom(L,(.42,.42,.40),(2.4,9,26))))); s,cv=on(a)
    for x,z,kd,sd,vx,u,hs_ in crowd_list():
        if z<ZP and not done: sitter(); done=True
        dl=.50*(1-clamp((z+1)/10)) if z>ZP else .25; o=P(t,53.20+dl+.25*u,1.15,SOFT)*(1-(P(q,.10,.40,LIN) if z<ZP else 0))
        if o<=0: continue
        x_=x+vx*(t-55); P_,zz=cam(np.array([[x_,0,z]])); zz=float(zz[0])
        if zz<.45: continue
        sc=cam.k/zz; X,Y=map(float,P_[0]); 
        if X<-1.2*sc or X>W+1.2*sc: continue
        hz=1-math.exp(-max(0,zz-4.2)/5.6); hc=G[int(clamp(hor-40,5,H-5)),int(clamp(X,5,W-5))][::-1]/255.; c0=np.array([2,14,26])/255.; c=c0*(1-hz)+hc*hz*.92; bl=(abs(zz-(ZP-cam.p[2]))/zz)*.011*(1.9 if z<ZP else .8); pa=people.stand(kd,sd); cv.save(); cv.translate(X,Y); cv.scale(sc*hs_,-sc*hs_); pt=skia.Paint(Color4f=skia.Color4f(float(c[0]),float(c[1]),float(c[2]),float(o)),AntiAlias=True)
        if bl*sc>.8: pt.setMaskFilter(blurmask(bl))
        cv.drawPath(pa,pt); cv.restore()
    if not done: sitter()
    # inside the head: he, saying it
    if t>55.75:
        P_,zz=cam(np.array([[XP,0,ZP]])); X,Y=map(float,P_[0]); s_=cam.k/float(zz[0]); h=people.thinker()[2]; O=np.c_[X+h[:,0]*s_,Y-h[:,1]*s_]; pin=P(t,55.80,.60,LIN); cen=O[(h[:,1]>1.12)].mean(0); hs0=.262*s_
        g_=P(t,56.15,2.05,bez(.40,.05,.55,1)); hs=math.exp(mix(math.log(hs0),math.log(max(hs0,1560.)),g_)); big=hs/hs0; m_=smooth(clamp(math.log(hs/170.)/math.log(900./170.))); cc=cen*(1-m_)+np.array([W/2,H*.49])*m_; O=cc+(O-cen)*big; z=min(1.,max(hs/900.,.05)); mf=smooth(clamp((hs-760)/520)); fx,fy=960,mix(292,540,mf); gx,gy=mix(cc[0],W/2,mf),mix(cc[1]-.02*hs,H/2,mf); g=pth(O,True); op=pth(O)
        out=P(t,57.42,.80,SOFT)
        if out>0: a=bgra(blend(a,fr,float(out))); s,cv=on(a)
        layer(cv,pin); cv.save(); cv.clipPath(g,True); cv.drawPath(g,fill(D1)); cv.translate(float(gx),float(gy)); cv.scale(z,z); cv.translate(-fx,-fy); cv.drawImage(img(fr),0,0,CUB); cv.restore(); yb=float(O[:,1].max()); nb=(1-P(t,57.0,.5,LIN))
        if nb>0: cv.save(); cv.clipPath(g,True); cv.drawRect(skia.Rect.MakeLTRB(0,yb-.34*hs,W,yb+4),skia.Paint(Shader=lin((0,yb-.30*hs),(0,yb-.02*hs),[('#0B3050',0),('#0B3050',nb)]))); cv.restore()
        ln=1-P(t,57.62,.60,LIN)
        if ln>0: wl=clamp(hs/90,1.2,5.0); cv.drawPath(op,stroke(L2,wl*3.2,.42*ln,MaskFilter=blurmask(wl*2.2),BlendMode=skia.BlendMode.kPlus)); cv.drawPath(op,stroke(WH,wl,ln))
        cv.restore()
    o=1-P(t,53.15,.6,SOFT); 
    if o>0: pen(cv,'keligaa',118,400,232,1,w_=8.4,ga=.42,al=o); disp(cv,'sideed',128,560,t,w('sideed',50.8)-.05,78,WH,'l',DS,(53.10,.5)); disp(cv,'u fekertaa?',128,648,t,w('u',52)-.05,78,WH,'l',DS,(53.10,.5))
    return a
if __name__=='__main__':
    import sys,time
    o=[]
    for t in map(float,sys.argv[2:]): t0=time.time(); o.append(alone(t) if t<53.1 else crowd(t,footage(t*30))); print(t,round(time.time()-t0,2))
    sheet(o,sys.argv[1],.66 if len(o)<=4 else .42,2 if len(o)<=4 else 3)
