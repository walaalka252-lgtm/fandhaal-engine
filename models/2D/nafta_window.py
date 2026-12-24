from core3 import *; from shapes import pth; from ticket import persp,guilloche,rosette
CW,CH=1000,630; SL=(54,150,300,366)     # card and its photo window
HG='hanken-grotesk-600-normal'; HB='hanken-grotesk-700-normal'
_O={}
def cardbase():
    """everything printed on the card except the live picture and the handwritten name"""
    if 'c' in _O: return _O['c']
    S=2; a,s,cv=surf(CW*S,CH*S); cv.scale(S,S); r=skia.RRect.MakeRectXY(skia.Rect.MakeWH(CW,CH),38,38); cv.save(); cv.clipRRect(r,True)
    cv.drawRect(skia.Rect.MakeWH(CW,CH),skia.Paint(Shader=lin((0,0),(CW,CH),['#F4FBFE','#D6EDF8','#A8D6EC'],[0,.5,1])))
    for k in range(6): cv.drawPath(rosette(760,430,120+k*34,30,16,3+k),stroke(W2,.8,.20))
    for y in (180,300,420,540):
        for p in guilloche(CW/2,y,CW+60,60,6,16,26): cv.drawPath(p,stroke(W3,.7,.16))
    cv.drawRect(skia.Rect.MakeWH(CW,112),skia.Paint(Shader=lin((0,0),(CW,0),['#0A3A63','#062542','#0B4C7E'],[0,.55,1]))); cv.drawRect(skia.Rect.MakeXYWH(0,112,CW,5),fill(L2))
    for rr_ in (13,22,31): cv.drawCircle(76,56,rr_,stroke(P1,2.0,.9))
    cv.drawLine(45,56,107,56,stroke(P1,2,.9)); cv.drawOval(skia.Rect.MakeLTRB(63,25,89,87),stroke(P1,2,.9))
    text(cv,'KAARKA AQOONSIGA',HB,38,128,70,fill(WH),'l',.075); text(cv,'ID CARD',HB,25,CW-48,66,fill(P1),'r',.16)
    lab=lambda x,y,q:text(cv,q,HB,19,x,y,fill('#2C6E97'),'l',.16)
    lab(398,182,'MAGACA'); cv.drawLine(398,300,930,300,stroke('#2C6E97',2,.55)); lab(398,346,'DHALASHADA'); lab(680,346,'LAMBARKA')
    for x0,g in ((400,(2,2,4)),(682,(3,3,3))):
        x=x0
        for n in g:
            for _ in range(n): cv.drawCircle(x+7,378,6,fill('#17486B',.85)); x+=20
            x+=15
    # chip
    cv.drawRRect(rr(812,424,124,94,16),skia.Paint(AntiAlias=True,Shader=lin((812,424),(936,518),['#EFE3B8','#C9BB88','#9C8C58','#E2D5A4'],[0,.4,.7,1]))); 
    for q in ((812,455,850,455),(812,487,850,487),(898,455,936,455),(898,487,936,487),(850,424,850,518),(898,424,898,518)): cv.drawLine(*q,stroke('#6F6236',2,.75))
    cv.drawRRect(rr(850,452,48,38,8),stroke('#6F6236',2,.75))
    # signature, code lines
    for i in range(2): text(cv,('AQOONSI<<<<<<<<<<','<<<<<<<<<<<<<<<<<')[i],HG,22,398,478+i*32,fill('#17486B',.55),'l',.10)
    cv.drawRRect(rr(SL[0]-7,SL[1]-7,SL[2]+14,SL[3]+14,20),fill('#0B4C7E',.9)); cv.drawRRect(rr(SL[0],SL[1],SL[2],SL[3],14),fill('#0C78AD'))
    for i in range(9): cv.drawCircle(64+i*16,560,3.6,fill('#17486B',.55))
    cv.restore(); s.flushAndSubmit(); _O['c']=img(a); return _O['c']
def passport():
    if 'p' in _O: return _O['p']
    S=2; w_,h_=470,650; a,s,cv=surf(w_*S,h_*S); cv.scale(S,S); r=skia.RRect.MakeRectXY(skia.Rect.MakeWH(w_,h_),26,26); cv.save(); cv.drawRect(skia.Rect.MakeWH(w_,h_),skia.Paint(Shader=lin((0,0),(w_,h_),['#123E6C','#0A2A4C','#061B33'],[0,.5,1])))
    n=fbm(h_,w_,150,3,9); g=np.dstack([np.full((h_,w_),255,np.uint8)]*3+[np.clip((n-.45)*70,0,13).astype(np.uint8)]); g[...,:3]=(g[...,:3].astype(np.float32)*g[...,3:]/255).astype(np.uint8); cv.drawImage(img(g),0,0)
    cv.drawRect(skia.Rect.MakeXYWH(0,0,26,h_),skia.Paint(Shader=lin((0,0),(26,0),[('#000000',.45),('#000000',0)])))
    G='#D8C88E'; text(cv,'BAASABOOR',HB,42,w_/2,118,fill(G),'c',.12); cx,cy=w_/2,318
    for q in (96,): cv.drawCircle(cx,cy,q,stroke(G,4)); 
    for f in (.35,.72): cv.drawOval(skia.Rect.MakeLTRB(cx-96*f,cy-96,cx+96*f,cy+96),stroke(G,2.6))
    cv.drawLine(cx,cy-96,cx,cy+96,stroke(G,2.6))
    for d in (-52,0,52): x=math.sqrt(96**2-d*d); cv.drawLine(cx-x,cy+d,cx+x,cy+d,stroke(G,2.6))
    cv.drawRRect(rr(cx-38,520,76,46,8),stroke(G,4)); cv.drawCircle(cx,543,11,stroke(G,4)); cv.drawLine(cx-38,543,cx-11,543,stroke(G,4)); cv.drawLine(cx+11,543,cx+38,543,stroke(G,4)); cv.restore(); s.flushAndSubmit(); _O['p']=(img(a),w_,h_); return _O['p']
def paper_doc():
    if 'd' in _O: return _O['d']
    S=2; w_,h_=520,700; a,s,cv=surf(w_*S,h_*S); cv.scale(S,S); r=skia.RRect.MakeRectXY(skia.Rect.MakeWH(w_,h_),8,8); cv.save(); cv.drawRect(skia.Rect.MakeWH(w_,h_),skia.Paint(Shader=lin((0,0),(w_,h_),['#FFFFFF','#EDF6FB','#CFE4F0'],[0,.55,1])))
    text(cv,'SHARCI',HB,54,50,108,fill('#0A2A4C'),'l',.05); cv.drawRect(skia.Rect.MakeXYWH(50,130,120,7),fill(W3)); R=np.random.RandomState(3)
    for i in range(12): y=190+i*28; cv.drawRRect(rr(50,y,(420 if (i+1)%4 else 250)-R.rand()*30,9,4.5),fill('#7FA3BC',.62))
    cx,cy=392,590; cv.drawPath(rosette(cx,cy,48,7,22,1),stroke('#C8262F',3,.85)); cv.drawCircle(cx,cy,38,stroke('#C8262F',2.4,.85)); cv.drawCircle(cx,cy,30,stroke('#C8262F',1.4,.85)); cv.drawPath(spline([(cx-14,cy+1),(cx-4,cy+12),(cx+16,cy-13)]),stroke('#C8262F',5,.85))
    cv.drawPath(spline([(56,606),(84,570),(96,612),(122,566),(140,610),(168,592),(210,600)]),stroke('#0A2A4C',3.4,.9)); cv.drawLine(50,626,230,626,stroke('#7FA3BC',2,.7))
    cv.drawRect(skia.Rect.MakeWH(w_,h_),skia.Paint(Shader=lin((0,330),(0,372),[('#0A2A4C',0),('#0A2A4C',.10),('#FFFFFF',.35),('#FFFFFF',0)],[0,.48,.52,1]))); cv.restore(); s.flushAndSubmit(); _O['d']=(img(a),w_,h_); return _O['d']
def other(n):
    k='o%d'%n
    if k in _O: return _O[k]
    S=2; w_,h_=640,404; a,s,cv=surf(w_*S,h_*S); cv.scale(S,S); r=skia.RRect.MakeRectXY(skia.Rect.MakeWH(w_,h_),28,28); cv.save(); c=[('#0F6FA3','#0A4A75','#18A3D0'),('#DCE9F1','#B9D3E2','#F4FAFD')][n]; ink='#E6F5FE' if n==0 else '#17486B'; cv.drawRect(skia.Rect.MakeWH(w_,h_),skia.Paint(Shader=lin((0,0),(w_,h_),[c[2],c[0],c[1]],[0,.45,1])))
    for q in range(5): cv.drawCircle(560,60,60+q*46,stroke(ink,1.4,.20))
    cv.drawRRect(rr(40,96,150,190,12),fill(ink,.25)); cv.drawCircle(115,166,34,fill(ink,.55)); p=skia.Path(); p.addOval(skia.Rect.MakeLTRB(55,212,175,360)); cv.save(); cv.clipRRect(rr(40,96,150,190,12),True); cv.drawPath(p,fill(ink,.55)); cv.restore()
    for i,l in enumerate((300,240,330,180)): cv.drawRRect(rr(226,112+i*46,l,14,7),fill(ink,.55 if i else .85))
    for i in range(34): cv.drawRect(skia.Rect.MakeXYWH(226+i*10,320,(2,5,3,6)[i*7%4],44),fill(ink,.6))
    cv.restore(); s.flushAndSubmit(); _O[k]=(img(a),w_,h_); return _O[k]
def put(cv,im,w_,h_,cx,cy,sc,rx,ry,rz,r=26,al=1.0,lift=1.0):
    """object in space with a soft shadow; returns its matrix"""
    M=persp(rx,ry,rz,sc,cx,cy,w_,h_); cv.save(); cv.concat(M); q=rr(0,0,w_,h_,r)
    for d,b,o in ((60*lift,46,.42),(14*lift,12,.40)): cv.save(); cv.translate(d*.45,d); cv.drawRRect(q,fill(K0,o*al,MaskFilter=blurmask(b))); cv.restore()
    if im is not None: cv.save(); cv.clipRRect(rr(1,1,w_-2,h_-2,max(1,r-1)),True); cv.scale(.5,.5); cv.drawImage(im,0,0,LIN_S,skia.Paint(Alphaf=float(al))); cv.restore(); cv.drawRRect(rr(1,1,w_-2,h_-2,max(1,r-1)),stroke('#E6F5FE',1.5,.28*al))
    cv.restore(); return M
def gleam(cv,M,w_,h_,r,x,a=.5):
    cv.save(); cv.concat(M); cv.clipRRect(rr(0,0,w_,h_,r),True); cv.drawRect(skia.Rect.MakeWH(w_,h_),skia.Paint(Shader=lin((x-190,0),(x+110,150),[('#FFFFFF',0),('#FFFFFF',a),('#FFFFFF',0)]),BlendMode=skia.BlendMode.kPlus)); cv.restore()
def path_m(v,ks):
    """keyed value: [(t0,d,to,ease)...] from v"""
    return v
T0=30.90
def pose(t):
    """card centre, scale, tilt"""
    k=P(t,T0,1.75,bez(.45,0,.15,1)); q=P(t,37.05,1.25,SOFT); g=P(t,38.95,1.75,INOUT); lf=t-T0
    cx=mix(mix(960,985,k),930,q); cy=mix(mix(540,500,k),500,q); sc=mix(mix(1080/SL[3],.86,k),1.06,q); rx,ry,rz=6*k*(1-q*.35),(-13+1.5*lf*.6)*k*(1-q*.45),-2.6*k*(1-.6*q); return k,q,g,cx,cy,sc*(1+.004*lf),rx,ry,rz
ZG=1.16; GX,GY=1278.,532.          # where the photo ends up on the screen, footage scale
def ident(t,fr,body=1.0,photo=1.0):
    k,q,g,cx,cy,sc,rx,ry,rz=pose(t); G=wall(t,mix(.30,.20,g),mix(.36,.50,g),mix(.62,.60,g),mix(.66,.80,g),mix(.62,.74,g),seed=8,lo=.03); a=bgra(u8(G)); s,cv=on(a)
    ex=lambda d:P(t,36.95+d,1.15,bez(.55,0,.35,1))
    im,w_,h_=other(0); o=P(t,36.05,1.0,SOFT); e=ex(-.05); 0<o and e<1 and put(cv,im,w_,h_,mix(1080,1190,o*(1-e)),mix(548,770,o*(1-e)),.54,6,-10,9*o*(1-e),28)
    im,w_,h_=other(1); o=P(t,36.30,1.0,SOFT); e=ex(.02); 0<o and e<1 and put(cv,im,w_,h_,mix(860,700,o*(1-e)),mix(548,782,o*(1-e)),.53,6,-10,-10*o*(1-e),28)
    im,w_,h_=passport(); o=P(t,w('aqoonsiyada')-.12,1.25,ENTER); e=ex(0); 0<o and e<1 and put(cv,im,w_,h_,mix(-420,330,o)-e*900,mix(620,505,o)+e*60,.93,7,15-6*o,mix(-24,-9,o)-e*10,26)
    im,w_,h_=paper_doc(); o=P(t,w('sharciyada')-.12,1.25,ENTER); e=ex(.05); 0<o and e<1 and put(cv,im,w_,h_,mix(2360,1605,o)+e*900,mix(600,492,o)+e*40,.90,7,-22+6*o,mix(22,8,o)+e*10,8)
    # his card. the picture you were watching is the photo on it
    x0,y0,pw,ph=SL; px,py=x0+pw/2,y0+ph/2; z=ph/1080*mix(1,1.42,k); fx,fy=mix(960,962,k),mix(540,392,k); pk=1-k; sg=ZG/z*(1+.012*max(0,t-40.4)); sc=mix(sc,sg,g); rx,ry,rz=rx*(1-g),ry*(1-g),rz*(1-g)
    ox,oy=(CW/2-px)*sc,(CH/2-py)*sc; C0=(mix(cx,cx+ox,pk),mix(cy,cy+oy,pk)); CC=(mix(C0[0],GX+ox,g),mix(C0[1],GY+oy,g)); M=persp(rx,ry,rz,sc,CC[0],CC[1],CW,CH); ca=P(t,T0+.05,.75,LIN)*body
    if body>0:
        cv.save(); cv.concat(M)
        for d,b,o in ((64,50,.45),(14,12,.42)): cv.save(); cv.translate(d*.45,d); cv.drawRRect(rr(0,0,CW,CH,38),fill(K0,o*ca,MaskFilter=blurmask(b))); cv.restore()
        cv.save(); cv.clipRRect(rr(1.5,1.5,CW-3,CH-3,37),True); cv.scale(.5,.5); cv.drawImage(cardbase(),0,0,LIN_S,skia.Paint(Alphaf=float(body))); cv.restore(); cv.drawRRect(rr(1.5,1.5,CW-3,CH-3,37),stroke('#FFFFFF',2.2,.75*body))
        nm=P(t,T0+1.05,1.1,SOFT); un=P(t,w('markii',38)-.05,1.0,SOFT)
        if nm>0 and un<1: pen(cv,'Magacaaga',420,280,95,nm*(1-un) if un>0 else nm,c='#0A3A63',w_=5.2,glow_='#22BCE8',ga=.18+.5*(q*(1-un)),tip=un>0)
        cv.restore()
    if photo>0:   # live picture: full frame at first, narrows to the window
        cv.save(); cv.concat(M); ww=mix(1920/1080*ph,pw,k); r=mix(0,14,min(1,k*2)); layer(cv,photo) if photo<1 else cv.save(); cv.clipRRect(rr(px-ww/2,y0,ww,ph,r),True); cv.translate(px,py); cv.scale(z,z); cv.translate(-fx,-fy); cv.drawImage(img(fr),0,0,CUB if k<.5 or g>.2 else LIN_S); cv.restore(); cv.restore()
    if body>=1: gx=mix(-300,CW+500,P(t,w('aydhii')-.1,1.5,DRIFT)); gleam(cv,M,CW,CH,38,gx,.55)
    return a,M,(px,py,z,fx,fy)
if __name__=='__main__':
    import sys,time
    o=[]
    for t in map(float,sys.argv[2:]): t0=time.time(); a,_,_=ident(t,footage(t*30)); o.append(a); print(t,round(time.time()-t0,2))
    sheet(o,sys.argv[1],.66 if len(o)<=4 else .42,2 if len(o)<=4 else 3)
