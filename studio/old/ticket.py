from .vp import *; from .ship import draw_ship
INK='#33287A'; RED='#B8402E'
_T={}
def paper(w,h,seed=3):
    n=fbm(h,w,3,6,seed); f=fbm(h,w,90,3,seed+4); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); e=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy)); ed=np.exp(-e/90)
    b=np.array((203,226,240),np.float32); d=np.array((150,184,212),np.float32); k=np.clip((n-.40)*1.1+ed*.55,0,1)[...,None]; im=b*(1-k)+d*k+((f-.5)*22)[...,None]
    r=np.random.RandomState(2); 
    for _ in range(90):
        x,y=r.randint(0,w),r.randint(0,h); cv2.circle(im,(x,y),r.randint(1,3),tuple((d*.82).tolist()),-1,cv2.LINE_AA)
    return np.clip(im,0,255).astype(np.uint8)
def guilloche(cx,cy,w,h,n=9,per=26,amp=11,phase=0.):
    ps=[]
    for k in range(n):
        p=skia.Path(); m=240
        for i in range(m+1):
            x=cx-w/2+w*i/m; y=cy+math.sin(i/m*per*2*math.pi/2+k*2*math.pi/n+phase)*amp*math.cos(i/m*per*.31*math.pi+k)*.9
            (p.moveTo if i==0 else p.lineTo)(x,y)
        ps.append(p)
    return ps
def rosette(cx,cy,R,r,n,k):
    p=skia.Path(); m=1400
    for i in range(m+1):
        a=2*math.pi*i/m; q=R+r*math.sin(n*a)*math.cos(k*a); (p.moveTo if i==0 else p.lineTo)(cx+q*math.cos(a),cy+q*math.sin(a))
    return p
TW,TH=860,1290
def engr(cv):
    """instead of the ship: a globe between two rosettes"""
    cx,cy,R=TW/2,434,92
    for i in range(-5,6): w=abs(math.cos(i*math.pi/12))*R; cv.drawOval(skia.Rect.MakeLTRB(cx-abs(math.sin(i*math.pi/12))*R,cy-R,cx+abs(math.sin(i*math.pi/12))*R,cy+R),stroke(INK,1.0,.8)); y=cy+math.sin(i*math.pi/12)*R; cv.drawLine(cx-w,y,cx+w,y,stroke(INK,1.0,.7))
    cv.drawCircle(cx,cy,R,stroke(INK,2.4,.95)); cv.drawCircle(cx,cy,R+10,stroke(INK,1.0,.8))
    for x in (cx-220,cx+220): cv.drawPath(rosette(x,cy,58,26,16,1),stroke(INK,1.1,.85)); cv.drawPath(rosette(x,cy,34,14,10,1),stroke(INK,1.0,.8)); cv.drawCircle(x,cy,88,stroke(INK,1.0,.55))
def base(o):
    """the ticket; o: head, name, labels (3), stub, sub, ship"""
    key=repr(sorted(o.items()))
    if key in _T: return _T[key]
    S=2; w,h=TW*S,TH*S; a,s,cv=surf(w,h); cv.scale(S,S)
    shape=skia.Path(); r=30; notch=(TH-262)
    shape.addRect(skia.Rect.MakeWH(TW,TH)); cut=skia.Path()
    for x,y in ((0,0),(TW,0),(0,TH),(TW,TH)): cut.addCircle(x,y,r)
    for x in (0,TW): cut.addCircle(x,notch,24)
    shape=skia.Op(shape,cut,skia.PathOp.kDifference_PathOp)
    cv.save(); cv.clipPath(shape,True); cv.drawImageRect(img(paper(TW,TH)),skia.Rect.MakeWH(TW,TH),CUB)
    # under-print
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(52,52,TW-52,notch-26))
    for k in range(3): cv.drawPath(rosette(TW/2,820,250+k*56,46,24,5+k),stroke(INK,.55,.17))
    for k in range(4): cv.drawPath(rosette(TW/2,820,96+k*40,26,18,4+k),stroke(INK,.55,.15))
    cv.restore()
    # borders
    for i,wd in ((34,3.2),(42,1.0),(76,1.0),(82,2.0)):
        q=skia.Path(); q.addRoundRect(skia.Rect.MakeLTRB(i,i,TW-i,notch-i+14),16,16); cv.drawPath(q,stroke(INK,wd,.95))
    for y in (59,notch-45):
        for p in guilloche(TW/2,y,TW-150,30,7,30,12): cv.drawPath(p,stroke(INK,.8,.75))
    for x in (59,TW-59):
        cv.save(); cv.translate(x,(notch)/2+7); cv.rotate(90)
        for p in guilloche(0,0,notch-190,30,7,38,12): cv.drawPath(p,stroke(INK,.8,.75))
        cv.restore()
    for x in (59,TW-59):
        for y in (59,notch-45):
            cv.drawCircle(x,y,22,fill('#EFE3CB')); cv.drawPath(rosette(x,y,13,6,8,1),stroke(INK,1.0,.95)); cv.drawCircle(x,y,21,stroke(INK,1.4,.95)); cv.drawCircle(x,y,4,fill(INK))
    # heading
    text(cv,o['head'].upper(),'hanken-grotesk-600-normal',min(21,21*560/max(1,tw(o['head'].upper(),'hanken-grotesk-600-normal',21,.42))),TW/2,140,fill(INK,.9),'c',.42)
    cv.drawLine(150,160,TW-150,160,stroke(INK,1.1,.8)); 
    z=min(128,128*610/max(1,tw(o['name'].upper(),'bodoni-moda-700-normal',128,.07))); text(cv,o['name'].upper(),'bodoni-moda-700-normal',z,TW/2,226+z*.36,fill(INK),'c',.07)
    cv.drawLine(150,298,TW-150,298,stroke(INK,1.1,.8)); cv.drawLine(150,303,TW-150,303,stroke(INK,2.4,.8))
    # engraving
    if o['ship']:
        e,o_,_=draw_ship(6.0,pad=(4,4,64,0),style='ink'); k=.415; im=img(e); cv.save(); X=TW/2-(o_[0]+269*6/2)*k; Y=520; cv.translate(X,Y-o_[1]*k); cv.scale(k,k); cv.drawImage(im,0,0,CUB); cv.restore()
    else: engr(cv)
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(98,312,TW-98,556))
    R=np.random.RandomState(3)
    for j in range(10):
        y=516+j*4.2; p=skia.Path(); 
        for i in range(161):
            x=98+(TW-196)*i/160; yy=y+math.sin(i*.42+j*1.7)*1.5+math.sin(i*.17+j)*1.1; (p.moveTo if i==0 else p.lineTo)(x,yy)
        cv.drawPath(p,stroke(INK,1.15-j*.06,.8-j*.04))
    for j in range(12):   # engraved sky lines
        y=330+j*7.5; x0=110+R.rand()*180; x1=x0+90+R.rand()*320; cv.drawLine(x0,y,min(x1,TW-110),y,stroke(INK,.8,.30))
    cv.restore(); cv.drawLine(98,566,TW-98,566,stroke(INK,1.1,.8))
    # fields
    lab=lambda x,y,s:text(cv,s,'hanken-grotesk-600-normal',19,x,y,fill(INK,.85),'l',.30)
    lab(118,622,o['labels'][0].upper()); cv.drawLine(118,762,TW-118,762,stroke(INK,1.4,.7,PathEffect=skia.DashPathEffect.Make([2,5],0)))
    lab(118,812,o['labels'][1].upper()); cv.drawLine(118,914,430,914,stroke(INK,1.4,.7,PathEffect=skia.DashPathEffect.Make([2,5],0)))
    lab(478,812,o['labels'][2].upper()); cv.drawLine(478,914,TW-118,914,stroke(INK,1.4,.7,PathEffect=skia.DashPathEffect.Make([2,5],0)))
    # stub
    cv.drawLine(34,notch,TW-34,notch,stroke(INK,3,.6,cap='round',PathEffect=skia.DashPathEffect.Make([.1,12],0)))
    text(cv,o['stub'].upper(),'bodoni-moda-700-normal',min(84,84*380/max(1,tw(o['stub'].upper(),'bodoni-moda-700-normal',84,.03))),96,notch+138,fill(INK),'l',.03); text(cv,o['sub'].upper(),'hanken-grotesk-600-normal',min(20,20*400/max(1,tw(o['sub'].upper(),'hanken-grotesk-600-normal',20,.30))),100,notch+186,fill(INK,.85),'l',.30)
    q=skia.Path(); q.addRoundRect(skia.Rect.MakeLTRB(34,notch+34,TW-34,TH-34),12,12); cv.drawPath(q,stroke(INK,2,.9)); 

    cv.restore(); s.flushAndSubmit(); sh=skia.Path(shape); _T[key]=(img(a),sh); return _T[key]
def script(cv,s,x,y,size,prog,rot=-2.5,col='#1B1450',al=1.0):
    """handwriting drawn left to right with a soft nib edge"""
    if prog<=0: return
    f='mr-de-haviland-400-normal'; w=tw(s,f,size); cv.save(); cv.translate(x,y); cv.rotate(rot); e=w*1.08*prog+20
    cv.saveLayer(); text(cv,s,f,size,0,0,fill(col,.95*al)); text(cv,s,f,size,.6,.4,stroke(col,1.3,.8*al))
    if prog<1: cv.drawRect(skia.Rect.MakeLTRB(-60,-size*1.2,w+200,size),skia.Paint(Shader=lin((e-46,0),(e,0),[('#000000',0),('#000000',1)]),BlendMode=skia.BlendMode.kDstOut))
    cv.restore(); cv.restore()
def stamp(cv,x,y,k,rot=-14,ring='LA AQBALAY',word='LA AQBALAY'):
    """round RAKAAB stamp pressed softly; k 0..1"""
    if k<=0: return
    cv.save(); cv.translate(x,y); cv.rotate(rot); sc=mix(1.28,1,k); cv.scale(sc,sc); a=min(1,k*1.4)*.88
    cv.saveLayer(None,skia.Paint(Alphaf=a,ImageFilter=skia.ImageFilters.Blur((1-k)*7+.25,(1-k)*7+.25)))
    for r,wd in ((118,6),(106,2.2),(74,2.2)): cv.drawCircle(0,0,r,stroke(RED,wd))
    ring=(ring.upper()+' · ')*2; n_=len(ring)
    for i,ch in enumerate(ring):
        g=face('hanken-grotesk-700-normal').shape(ch)[0][0]; an=-90+360*i/n_; cv.save(); cv.rotate(an+90); z_=min(26.,26.*20/n_); cv.translate(-g[3]*z_/2,-82); cv.scale(z_/1000,z_/1000); q=gpath('hanken-grotesk-700-normal',g[0]); q and cv.drawPath(q,fill(RED)); cv.restore()
    z=min(34,34*132/max(1,tw(word.upper(),'hanken-grotesk-700-normal',34,.04))); text(cv,word.upper(),'hanken-grotesk-700-normal',z,0,z*.36,fill(RED),'c',.04)
    n=_T.setdefault('sn',img(np.dstack([np.zeros((260,260,3),np.uint8),(np.clip((fbm(260,260,40,3,9)-.60)*5,0,1)*255).astype(np.uint8)]))); cv.drawImage(n,-130,-130,CUB,skia.Paint(BlendMode=skia.BlendMode.kDstOut))
    cv.restore(); cv.restore()
def persp(rx,ry,rz,scale,cx,cy,w,h,d=2600.,z=0.):
    T=lambda x,y,zz:np.array([[1,0,0,x],[0,1,0,y],[0,0,1,zz],[0,0,0,1.]])
    c,q=math.cos(math.radians(rx)),math.sin(math.radians(rx)); X=np.array([[1,0,0,0],[0,c,-q,0],[0,q,c,0],[0,0,0,1.]])
    c,q=math.cos(math.radians(ry)),math.sin(math.radians(ry)); Y=np.array([[c,0,q,0],[0,1,0,0],[-q,0,c,0],[0,0,0,1.]])
    c,q=math.cos(math.radians(rz)),math.sin(math.radians(rz)); Z=np.array([[c,-q,0,0],[q,c,0,0],[0,0,1,0],[0,0,0,1.]])
    PP=np.eye(4); PP[3,2]=-1/d; M=T(cx,cy,0)@PP@T(0,0,z)@X@Y@Z@np.diag([scale,scale,1,1.])@T(-w/2,-h/2,0); M=M[np.ix_([0,1,3],[0,1,3])]
    return skia.Matrix.MakeAll(*[float(v) for v in M.flatten()])
