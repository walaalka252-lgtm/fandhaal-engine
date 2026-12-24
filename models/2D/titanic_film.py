import vp, pack; vp.use(pack.PA)
from common import *; from ticket import *; from globe import *; from sea import *; from bow import *; from ship import *; import ice as ICE; import boats as BT
T=tl.A; IV='#F4EDE1'; AM='#FFC98A'; LV='#CFC4FF'; RM='bodoni-moda-500-normal'; IT='bodoni-moda-400-italic'; SC='hanken-grotesk-600-normal'
def w(n,k=0): return [a for x,a,b in T.w if x==n][k]
def caps(cv,s,x,y,t,t0,size=27,c=LV,align='l',out=None,tr=.26,al=.95): return wave_text(cv,s,SC,size,x,y,t,t0,lambda a:fill(c,a*al),align,tr,step=.018,d=.6,rise=.2,blur=6,out=out)
def disp(cv,s,x,y,t,t0,size,f=RM,c=IV,align='l',out=None,step=.032,d=.85): 
    wave_text(cv,s,f,size,x,y+3,t,t0,lambda a:fill('#04030C',a*.6,MaskFilter=blurmask(120)),align,-.012,step=step,d=d,out=out)
    return wave_text(cv,s,f,size,x,y,t,t0,lambda a:fill(c,a),align,-.012,step=step,d=d,out=out)
_S={}
# ------------------------------------------------------------------ 1 ticket
def chart_bg():
    if 'ch' not in _S:
        global_m=maps() if 'mp' not in _S else _S['mp']; _S['mp']=global_m; import globe; globe._M=global_m; m=global_m; Wm,Hm=m['w'],m['h']
        c=np.float32([[-64,59],[8,59],[8,28]]); src=np.float32([[(lo+180)/360*Wm,(90-la)/180*Hm] for lo,la in c]); dst=np.float32([[-160,60],[1330,-120],[1500,1980]]); M=cv2.getAffineTransform(src,dst)
        coast=cv2.warpAffine(m['coast'],M,(W,H),flags=cv2.INTER_AREA).astype(np.float32)/255; land=cv2.warpAffine(m['land'],M,(W,H),flags=cv2.INTER_AREA).astype(np.float32)/255; ht=cv2.warpAffine(cv2.GaussianBlur(m['hatch'],(0,0),1),M,(W,H)).astype(np.float32)/255
        im=np.zeros((H,W,3),np.float32); im[:]=BG(40,14,15); im+=land[...,None]*BG(26,12,13)+(land*ht)[...,None]*BG(34,20,20)+coast[...,None]*BG(120,78,86)
        a=bgra(np.clip(im,0,255).astype(np.uint8)); s,cv=on(a); r=np.random.RandomState(1)
        for ox,oy in ((250,1500),(900,420)):
            for i in range(32): an=2*math.pi*i/32+.12; cv.drawLine(ox,oy,ox+2600*math.cos(an),oy+2600*math.sin(an),stroke('#8E80F0',1.2 if i%8 else 2.0,.11 if i%4 else .20))
            for q in (70,78,120): cv.drawCircle(ox,oy,q,stroke('#8E80F0',1.4,.35))
            for i in range(8): an=2*math.pi*i/8+.12; L=118 if i%2==0 else 70; cv.drawPath(poly([(ox+L*math.cos(an),oy+L*math.sin(an)),(ox+13*math.cos(an+.75),oy+13*math.sin(an+.75)),(ox,oy)],True),fill('#A99AF5',.40)); cv.drawPath(poly([(ox+L*math.cos(an),oy+L*math.sin(an)),(ox+13*math.cos(an-.75),oy+13*math.sin(an-.75)),(ox,oy)],True),stroke('#A99AF5',1.2,.45))
        cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=rad((900,260),1500,[('#FFB067',.34),('#8A5BFF',.16),('#05030F',.0)],[0,.38,1]),BlendMode=skia.BlendMode.kPlus))
        cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=rad((620,800),1350,[('#05030F',0),('#05030F',.30),('#05030F',.90)],[0,.55,1]))); _S['ch']=img(a.copy())
    return _S['ch']
def ticket_scene(cv,t,bgk=1.0):
    """drawn over whatever is on the canvas; bgk = how much of the chart table has faded in"""
    t0=5.42; k=P(t,t0,1.40,bez(.30,.14,.18,1)); tn=w('titanic'); f=P(t,tn-.75,1.9,SOFT); ex=P(t,9.48,1.30,SOFT); lf=t-t0
    if bgk>0: 
        cv.save(); cv.translate(W/2,H/2); z=1.06+.012*lf; cv.scale(z,z); cv.translate(-W/2-6*lf,-H/2); cv.drawImage(chart_bg(),0,0,CUB,skia.Paint(Alphaf=bgk)); cv.restore()
    cy=mix(H+820,930,k)+f*150-ex*1920; M=persp(mix(24,6.5,k)-f*3+ex*12,mix(-20,-7,k)+1.6*lf*k-f*1.5,mix(-13,-4.2,k)+.55*lf*k+ex*5,mix(.92,.97,k)+.010*lf+f*.045,536+4*math.sin(lf*.7),cy,TW,TH)
    im,sh=base(); cv.save(); cv.concat(M)
    for d,s_,a in ((70,60,.55),(16,14,.5)): cv.save(); cv.translate(-d*.35,d); cv.drawPath(sh,fill('#02010A',a,MaskFilter=blurmask(s_))); cv.restore()
    cv.save(); cv.scale(.5,.5); cv.drawImage(im,0,0,LIN_S); cv.restore()
    a=P(t,5.80,.95,LIN); script(cv,'Masabumi Hosono',132,740,134,a*1.0); script(cv,'Jabaan',134,898,108,P(t,7.05,.42,LIN)); script(cv,'1912',496,898,108,P(t,7.55,.36,LIN)); stamp(cv,652,1118,P(t,w('rakaabkii')-.02,.42,OUT))
    g=P(t,tn-.05,1.0,DRIFT)
    if 0<g<1:   # foil light over the name of the ship
        p=tpath('TITANIC','bodoni-moda-700-normal',128,TW/2,272,'c',.07); x=mix(60,TW+60,g); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((x-190,160),(x+60,260),[('#FFB65C',0),('#FFC477',.95),('#FFF0D0',1),('#FFB65C',0)],[0,.55,.75,1])))
    if g>0: cv.drawPath(tpath('TITANIC','bodoni-moda-700-normal',128,TW/2,272,'c',.07),fill('#B8622A',.55*g))
    cv.save(); cv.clipPath(sh,True); cv.drawRect(skia.Rect.MakeWH(TW,TH),skia.Paint(Shader=lin((TW,0),(0,TH),['#FFFFFF','#E3D6F2','#8F80C8'],[0,.42,1]),BlendMode=skia.BlendMode.kMultiply))
    x=mix(-300,TW+500,P(t,t0+.35,2.6,DRIFT)); cv.drawRect(skia.Rect.MakeWH(TW,TH),skia.Paint(Shader=lin((x-240,0),(x+140,170),[('#FFFFFF',0),('#FFF3DC',.17),('#FFFFFF',0)]),BlendMode=skia.BlendMode.kPlus)); cv.restore(); cv.drawPath(sh,stroke('#FFF6E4',1.6,.5)); cv.restore()
# ------------------------------------------------------------------ 2 globe
RT=[ll(-1.4,50.9),ll(-40,48),ll(-73,40.8)]; R2=[ll(-73,40.8),ll(-122.4,37.8),ll(-170,48),ll(140,35.6)]
def chain(P_,n=60):
    o=[]
    for a,b in zip(P_[:-1],P_[1:]): o+=[slerp(a,b,i/n) for i in range(n)]
    return o+[P_[-1]]
def smoothchain(P_): 
    p=np.array(chain(P_)); 
    for _ in range(120): p[1:-1]=(p[:-2]+2*p[1:-1]+p[2:])/4
    return p/np.linalg.norm(p,axis=1,keepdims=True)
GC=(540,905)
def globe_view(t):
    a=P(t,13.4,3.2,DRIFT); b=P(t,15.7,3.7,INOUT); return mix(-4,-22,a)+mix(0,-134,b)+min(0,-(t-19)*2.0),mix(46,43,a)+mix(0,-4,b)
def space_bg():
    if 'sp' not in _S:
        a,s,cv=surf(); cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=lin((0,0),(0,H),['#05040F','#0D0A2C','#0A0722','#04030B'],[0,.45,.75,1]))); r=np.random.RandomState(9)
        for _ in range(420): x,y,m=r.rand()*W,r.rand()*H,r.rand()**4; cv.drawCircle(x,y,.7+1.3*m,fill('#EDE8FF',.18+.6*m))
        cx,cy=GC; cv.drawCircle(cx,cy,900,skia.Paint(Shader=rad((cx,cy),900,[('#6C3BFF',.85),('#6C3BFF',.62),('#5A35E0',.22),('#6C3BFF',0)],[0,.50,.66,1])))
        for q in (560,640,730,840): cv.drawCircle(cx,cy,q,stroke('#A99AF5',1.2,.12))
        _S['sp']=img(a.copy())
    return _S['sp']
def globe_scene(cv,t,al=1.0):
    if 'G' not in _S: _S['G']=Globe(456); _S['r1']=smoothchain(RT); _S['r2']=smoothchain(R2)
    G=_S['G']; lon,lat=globe_view(t); cx,cy=GC; jp=P(t,w('laabto'),.9,SOFT); z=1+.012*(t-13.6)
    cv.drawImage(space_bg(),0,0); cv.save(); cv.translate(cx,cy); cv.scale(z,z); cv.translate(-cx,-cy)
    g=G.draw(lon,lat,0,jp); cv.drawImage(img(g),cx-g.shape[1]/2,cy-g.shape[0]/2,CUB)
    def pts(p,lift): return [G.proj(q,lon,lat,0,cx,cy,1+lift*math.sin(math.pi*i/(len(p)-1))) for i,q in enumerate(p)]
    k1=P(t,w("go'aansaday")+.1,1.75,INOUT); k2=P(t,w('safro')-.05,1.5,INOUT)
    p1=pts(_S['r1'],.055); p2=pts(_S['r2'],.075)
    def line(p,k,dash):
        n=k*(len(p)-1); q=[(x,y) for i,(x,y,z_) in enumerate(p) if i<=n and z_>-.02]
        if len(q)<2: return None
        s=poly(q); eff=dict(PathEffect=skia.DashPathEffect.Make([3,13],0)) if dash else {}
        cv.drawPath(s,stroke('#FFB65C',14,.30,MaskFilter=blurmask(10),BlendMode=skia.BlendMode.kPlus)); cv.drawPath(s,stroke('#FFD9A0',5.0 if dash else 4.4,1,**eff)); return q[-1]
    e2=line(p2,k2,True) if k2>0 else None; e1=line(p1,k1,False) if k1>0 else None
    x,y,zf=p1[0]; pu=.5+.5*math.sin(t*3.2); a0=clamp(zf*6)*P(t,14.0,.5)
    cv.drawCircle(x,y,10+16*pu,stroke('#FFC98A',2,(1-pu)*.8*a0)); cv.drawCircle(x,y,8,fill('#FFE7C4',a0)); cv.drawCircle(x,y,22,fill('#FFB65C',.4*a0,MaskFilter=blurmask(10),BlendMode=skia.BlendMode.kPlus))
    if e1 and k2<.6:  # the ship rides the head of the line
        if 'si' not in _S: a_,o,_=draw_ship(3.0,pad=(3,3,62,1)); _S['si']=(img(a_),o)
        im,o=_S['si']; X,Y=e1; n=int(k1*(len(p1)-1)); q=p1[max(0,n-5)]; an=math.degrees(math.atan2(Y-q[1],X-q[0]))+180 if n>5 else 0; an=((an+180)%360)-180
        so=.205; cv.drawCircle(X,Y,64,fill('#8A6BFF',.55*P(k1,.03,.2)*(1-P(k2,.25,.3)),MaskFilter=blurmask(26),BlendMode=skia.BlendMode.kPlus)); cv.save(); cv.translate(X,Y); cv.rotate(clamp(an,-32,32)); cv.scale(-so,so); cv.saveLayer(None,skia.Paint(Alphaf=P(k1,.03,.2)*(1-P(k2,.25,.3)))); cv.drawImage(im,-(o[0]+135*3),-o[1]-8,LIN_S); cv.restore(); cv.restore()
        cv.drawCircle(X,Y,30,fill('#FFB65C',.35,MaskFilter=blurmask(12),BlendMode=skia.BlendMode.kPlus))
    if e1 and w('titanic',1)-.1<t<18.6: q=1-P(t,17.75,.5,SOFT); disp(cv,'Titanic',min(e1[0]+22,1040-tw('Titanic',IT,58)),e1[1]+92,t,w('titanic',1)-.05,58,IT,IV,'l',(17.7,.45))
    if e2: cv.drawCircle(*e2,6,fill('#FFF0D8')); cv.drawCircle(*e2,20,fill('#FFB65C',.5,MaskFilter=blurmask(9),BlendMode=skia.BlendMode.kPlus))
    jx,jy,jz=G.proj(ll(138.2,36.6),lon,lat,0,cx,cy)
    if jp>0 and jz>0: cv.drawCircle(jx,jy,64,fill('#FFA64A',.50*jp,MaskFilter=blurmask(30),BlendMode=skia.BlendMode.kPlus))
    cv.restore()
    # annotations in his words
    o1=(w('wuxuu',1)-.02,.5); x,y,_=p1[0]; k=P(t,w('shaqadiisii')-.1,.7); 
    if t<o1[0]+.7:
        layer(cv,1-P(t,*o1,SOFT)); leader(cv,x+4,y-9,x+40,392,k); caps(cv,'SHAQADIISII',x-10,268,t,w('shaqadiisii'),28,AM,'c'); disp(cv,'dhammaystay',x-14,352,t,w('dhammaystay')-.05,92,IT,IV,'c'); cv.restore()
    k=P(t,w('dhulkiisa')-.2,.7); 
    if k>0: X,Y=(jx-cx)*z+cx,(jy-cy)*z+cy; leader(cv,X+20,Y+26,X+92,Y+196,k); caps(cv,'DHULKIISA',X+96,Y+248,t,w('dhulkiisa')-.05,26,AM); disp(cv,'Jabaan',X+90,Y+350,t,w('dhulkiisa')+.05,118,RM)
    return ((jx-cx)*z+cx,(jy-cy)*z+cy)
# ------------------------------------------------------------------ 3 bow
def bow_scene(t):
    t0=25.7; k=P(t,t0,5.2,bez(.30,.10,.35,1)); lf=t-t0
    pos=(mix(-8.5,-19.5,k),mix(1.9,3.4,k),mix(-30,-51,k)); look=(mix(-2.3,-5.7,k),mix(25.0,26.5,k),mix(22,30,k)); cam=Cam(pos,look,60); yf=cam.horizon(); yh=int(round(yf))
    if 'bsky' not in _S: _S['bsky']=Sky(1700,glow='#7A5BFF',emb=0,n=1500,cols=('#03030B','#080619','#150E42','#33238C'),pos=(0,.40,.78,1)); 
    a=np.zeros((H,W,4),np.uint8); a[...,3]=255; dy=1700-yh; a[:yh+2,:,:3]=_S['bsky'].im[dy:dy+yh+2]; s,cv=on(a)
    for x,y,m,ph,sp in _S['bsky'].st:
        Y=y-dy
        if 0<Y<yh-6: q=(.72+.28*math.sin(ph+t*sp*2.1))*(.18+.82*m)*clamp((yh-Y)/240,.10,1); (m>.55) and cv.drawCircle(x,Y,(.7+1.5*m)*4.5,fill('#A99AFF',q*.22,MaskFilter=blurmask(4),BlendMode=skia.BlendMode.kPlus)); cv.drawCircle(x,Y,.7+1.5*m,fill('#F2EEFF',q))
    PP,_=cam(np.array([[0,10,60.]])); x0=float(PP[0,0]); y0=yh
    for r,cc,sy in ((980,[('#8A63FF',.66),('#6C3BFF',.26),('#6C3BFF',0)],.62),(720,[('#FF9A5A',.60),('#FF6A3A',.17),('#FF5A1F',0)],.26)):
        cv.save(); cv.clipRect(skia.Rect.MakeWH(W,yh+2)); cv.translate(x0,y0); cv.scale(1,sy); cv.drawCircle(0,0,r,skia.Paint(Shader=rad((0,0),r,cc,[0,.45,1]),BlendMode=skia.BlendMode.kPlus)); cv.restore()
    mir=np.zeros_like(a); mir[...,3]=255; hh=min(yh,H-yh); mir[yh:yh+hh,:,:3]=a[yh-hh:yh,:,:3][::-1]; mir[yh+hh:]=mir[yh+hh-1:yh+hh]; s2,c2=on(mir); draw_bow(c2,cam,flip=True)
    for i,z in enumerate((82,116.5,152.)):
        for j in range(22):
            age=(j/22+t*.045+i*.17)%1; q,_=cam(np.array([[1.5+age*30,43.5+age*22+2.2*math.sin(age*6+i),z+4+age*50]])); r=(12+age*140)*(1-.18*i); cv.drawCircle(float(q[0,0]),float(q[0,1]),r,fill('#6A58D8',.055*(1-age)**1.2*min(1,age*9),MaskFilter=blurmask(r*.42),BlendMode=skia.BlendMode.kPlus))
    key=('sea',yh); 
    if key not in _S: 
        for q in [q for q in _S if isinstance(q,tuple) and q[0]=='sea']: _S.pop(q)
        _S[key]=Sea(yh,cam=3.2,wind=6.5,tile=46.,seed=3)
    a[yh:,:,:3]=_S[key].draw_m(mir[...,:3],t,amp=1.0,drift=(0,-t*2.2),n=7)
    zz=np.linspace(0,60,46)
    def wake(sd):
        for q in range(3):
            y2=.9*np.exp(-zz/7)*(1-.2*q)+.10; off=.22+q*.75*(1-np.exp(-zz/9))+zz*.05*q; d,zc=cam(np.stack([sd*(hb_(zz,0*zz)+off),y2*(1-.3*q),zz],-1)); f=1-np.arange(len(zz))/len(zz)
            cv.drawPath(ribbon(d,(.62-.14*q)*cam.k/zc*(.25+.75*f)),fill('#E9E2FF',(.50,.24,.15)[q],MaskFilter=blurmask(2.0+q*1.8)))
            if q==0: cv.drawPath(ribbon(d,.20*cam.k/zc*(.2+.8*f)),fill('#FFFFFF',.5,MaskFilter=blurmask(1.0)))
    wake(1); draw_bow(cv,cam); wake(-1); fog(a,yh-170,min(H,yh+130),t,.46,(235,130,150),sp=9); 
    cv.drawRect(skia.Rect.MakeWH(W,620),skia.Paint(Shader=lin((0,0),(0,620),[('#04030B',.72),('#04030B',0)])))
    caps(cv,'MARKABKII',88,226,t,w('markabkii',1)-.05,30,AM); disp(cv,'ugu weynaa',82,352,t,w('ugu',1)-.05,132); disp(cv,'uguna casrisanaa',82,484,t,w('uguna')-.03,106,IT)
    return a
# ------------------------------------------------------------------ 4 calm, cold sea
def frost():
    if 'fr' not in _S:
        r=np.random.RandomState(12); a,s,cv=surf()
        def fern(x,y,an,L,w_,d):
            if L<8 or d>4: return
            n=int(L/8)+2; px,py=x,y
            for i in range(n):
                an+=r.randn()*.05; nx,ny=px+math.cos(an)*L/n,py+math.sin(an)*L/n; f=1-i/n; cv.drawLine(px,py,nx,ny,stroke('#FFFFFF',max(.55,w_*f),.16+.40*f)); px,py=nx,ny
                if i>0 and d<4:
                    for sd in (-1,1):
                        if r.rand()<.86: fern(px,py,an+sd*(1.04+r.randn()*.08),L*.36*f*(.55+.7*r.rand()),w_*.55*f,d+1)
        for i in range(96):
            e=r.randint(4); u=r.rand(); x,y,an=[(u*W,-6,1.57),(u*W,H+6,-1.57),(-6,u*H,0),(W+6,u*H,3.14)][e]; fern(x,y,an+r.randn()*.75,70+r.rand()**2*260,2.6,0)
        g=a[...,3].astype(np.float32)/255; g=np.clip(g+cv2.GaussianBlur(g,(0,0),5)*.35,0,1); ed=np.minimum(np.minimum(XX,W-XX)*1.2,np.minimum(YY,H-YY)*.72); n=fbm(H//4,W//4,7,5,3); n=cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC); hz=np.clip(1-ed/190+(n-.5)*1.1,0,1)**2.0; sp=(np.random.RandomState(3).rand(H,W)>.9965).astype(np.float32); sp=cv2.GaussianBlur(sp,(0,0),.8)*3.0; _S['fr']=(np.clip(g+sp*(hz>.12),0,1),ed+(n-.5)*150,hz)
    return _S['fr']
def frost_on(a,k):
    if k<=0: return
    g,d,b=frost(); m=np.clip((k*400-d)/110,0,1); f=np.clip(g*m*.62+b*np.clip((k*330-d)/170,0,1)*.46,0,1)[...,None]; c=BG(255,222,208); a[...,:3]=np.clip(a[...,:3]*(1-f)+c*f,0,255).astype(np.uint8)
def calm_scene(t):
    yh=1206; S=3.45; lf=t-29.6
    if 'cs' not in _S:
        _S['cs']=Sky(yh,seed=21,glow='#7E5CFF',emb=.42,milky=.75,n=1200); _S['cw']=Sea(yh,seed=5,wind=4.2,tile=70.); b,o,l=draw_ship(12); _S['csh']=(cv2.resize(b,None,fx=S/12,fy=S/12,interpolation=cv2.INTER_AREA),o[0]*S/12,o[1]*S/12,l)
    im,ox,oy,l=_S['csh']; a,cv=_S['cs'].draw(t,dx=-lf*1.5); X=40+lf*16; yw=yh+10; I=img(im)
    for i,x in enumerate(FUN[1:]):
        for j in range(30):
            age=(j/30+t*.05+i*.13)%1; px=X+(x-3.7)*S-age*330-age*age*90; py=yw-43*S-age*66-14*math.sin(age*5+i); r=4+age*44; cv.drawCircle(px,py,r,fill('#8A7BD8',.13*(1-age)**1.3*min(1,age*9),MaskFilter=blurmask(4+age*16)))
    def ship(c):
        c.drawImage(I,X-ox,yw-oy,CUB)
        F,M=(227-(60-14.5)*.11,60),(46-(58-12)*.11,58); rg=stroke('#A99AF5',1.1,.5); pt=lambda x,y:(X+x*S,yw-y*S)
        for p,q in (((F[0]+.6,55),(M[0]+.6,53)),): c.drawPath(spline([pt(*p),pt((p[0]+q[0])/2,(p[1]+q[1])/2-9),pt(*q)]),rg)
        for p,q in ((F,(266,19)),(F,(207,22)),(M,(4,17)),(M,(60,17))): c.drawLine(*pt(p[0],p[1]-7),*pt(*q),rg)
        for x,y,q in l:
            if q>1.0: c.drawCircle(X+x*S,yw-y*S,3.2+q*.7,fill('#FFB860',.10,MaskFilter=blurmask(5),BlendMode=skia.BlendMode.kPlus))
        c.drawOval(skia.Rect.MakeXYWH(X+40*S,yw-34*S,175*S,40*S),fill('#FFB060',.15,MaskFilter=blurmask(34),BlendMode=skia.BlendMode.kPlus))
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,0,W,yw)); ship(cv); cv.restore()
    calm=P(t,w('safarkuna'),1.3,SOFT); src=a[...,:3].copy(); src[:,:]=src; wv=_S['cw'].draw(src,t,amp=mix(.62,.20,calm),drift=(t*.6,0),n=9,smear=mix(1.0,.55,calm)); top=a[yh-2:yw].copy(); a[yh:,:,:3]=wv; s2,cv=on(a)
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,yh-1,W,yw)); cv.drawImage(I,X-ox,yw-oy,CUB); cv.restore(); fog(a,yh-110,yh+100,t,.26,(255,150,160))
    k=P(t,30.75,1.35,SOFT)*(1-P(t,32.35,1.5,SOFT)); frost_on(a,k)
    disp(cv,'aad u',540,560,t,w('aad')-.05,84,RM,IV,'c',(32.15,.6)); disp(cv,'qabow',540,712,t,w('qabow')-.05,176,IT,'#EAF0FF','c',(32.2,.6))
    disp(cv,'si',540,560,t,w('si',1)-.05,84,RM,IV,'c'); disp(cv,'degan',540,712,t,w('degan')-.06,176,IT,'#E4DCFF','c')
    return a

# ------------------------------------------------------------------ 5 iceberg (world taller than the frame, one long tilt)
WL=1180; BX=452
def deep_bg():
    """world picture 1700 x 2900: night above the waterline, deep water below"""
    if 'dp' not in _S:
        ww,hh=1700,2900; im=np.zeros((hh,ww,3),np.float32); y=np.arange(hh,dtype=np.float32)
        im[:WL]=ramp_(y[:WL]/WL,['#03030B','#08061B','#171047','#4430AE'],[0,.42,.80,1])[:,None]; q=(y[WL:]-WL)/(hh-WL); im[WL:]=ramp_(q,['#6A55F0','#3E2FB4','#1B1366','#0A0730','#04030F'],[0,.10,.34,.68,1])[:,None]
        xx=np.arange(ww,dtype=np.float32)[None]; yy=y[:,None]; g=np.exp(-((xx-560)/620)**2-((yy-WL)/170)**2); g[WL:]*=.55; im+=g[...,None]*BG(190,92,120)*.55
        n1=fbm(hh//6,ww//6,4,6,33); n2=fbm(hh//6,ww//6,9,4,37); mw=np.clip((n1-.40)*2.4,0,1)*np.clip(1.2-n2,0,1); mw=cv2.resize(mw,(ww,hh),interpolation=cv2.INTER_CUBIC); mw[WL:]=0; im+=mw[...,None]*BG(96,50,62)*.55
        _S['dp']=np.clip(im,0,255).astype(np.uint8); b,_=ICE.berg(); _S['bg']=b; r=np.random.RandomState(8); _S['dst']=[(r.rand()*1700,(r.rand()**1.2)*WL*.97,r.rand()**5,r.rand()*6.28,.4+r.rand()*1.3) for _ in range(1500)]
        _S['mo']=[(r.rand()*1700,WL+30+r.rand()*1650,r.rand(),r.rand()*6.28,.5+r.rand()) for _ in range(260)]
        b2,o,l=draw_ship(12); k=2.62/12; _S['ish']=(cv2.resize(b2,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),o[0]*k,o[1]*k,l)
    return _S['dp']
def ramp_(x,cols,pos): return ICE.ramp(np.asarray(x,np.float32),cols,pos)
def berg_scene(t):
    D=deep_bg(); S=2.62; hit=w('dhacay')+.02; tl_=P(t,hit+.10,2.55,INOUT); cx=mix(0,352,P(t,41.6,4.2,INOUT)); cy=mix(0,770,tl_)+mix(-46,0,P(t,39.6,4.2,DRIFT)); 
    ix,iy=int(math.floor(cx)),int(math.floor(cy+60)); src=D[max(0,iy-60):max(0,iy-60)+H,ix:ix+W]; oy=cy; a=bgra(cv2.warpAffine(D,np.float32([[1,0,-cx],[0,1,-cy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)); s,cv=on(a); wy=WL-cy
    if wy>0:
        for x,y,m,ph,sp in _S['dst']:
            X,Y=x-cx*.94-20,y-cy*.97
            if -4<X<W+4 and 0<Y<wy-5: q=(.72+.28*math.sin(ph+t*sp*2.1))*(.18+.82*m)*clamp((wy-Y)/240,.10,1); (m>.55) and cv.drawCircle(X,Y,(.7+1.5*m)*4.5,fill('#A99AFF',q*.22,MaskFilter=blurmask(4),BlendMode=skia.BlendMode.kPlus)); cv.drawCircle(X,Y,.7+1.5*m,fill('#F2EEFF',q))
    # date hangs in the sky
    if cy<760:
        ty=430-cy*1.12; o_=1-P(t,43.3,1.2,SOFT)*.0; caps(cv,'HABEENKII',540-cx*.5,ty-150,t,w('habeenkii')-.05,30,AM,'c'); disp(cv,'14',540-cx*.5,ty+205,t,w('afar')-.05,430,RM,IV,'c',None,.09,1.0); disp(cv,'Abriil',540-cx*.5,ty+330,t,w('abriil',1)-.05,120,IT,'#E4DCFF','c')
    # light shafts
    if wy<H:
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,max(0,wy),W,H))
        for i in range(9):
            x=80+i*190-cx*.8+math.sin(t*.35+i*1.9)*26; wd=46+30*math.sin(i*2.3+1); al=.10+.06*math.sin(t*.7+i*1.3); L=900+160*math.sin(i*3.1)
            cv.drawPath(poly([(x-wd*.5,wy),(x+wd*.5,wy),(x+wd*2.3-190,wy+L),(x-wd*1.8-190,wy+L)],True),skia.Paint(AntiAlias=True,Shader=lin((0,wy),(0,wy+L),[('#B9A8FF',al*1.5),('#8E7BFF',al*.5),('#6C3BFF',0)]),MaskFilter=blurmask(26),BlendMode=skia.BlendMode.kPlus))
        cv.restore()
    # berg: hidden in the dark until the ship's lights reach it
    rv=P(t,w('lama')-.25,1.35,SOFT); b=_S['bg']; bx,by=BX-cx,WL-330-cy; vis=mix(.10,1,rv)
    d_=1-vis; hz=RF(.070,.056,.250); pt=skia.Paint(ColorFilter=skia.ColorFilters.Matrix([vis,0,0,float(hz[0])*d_,0, 0,vis,0,float(hz[1])*d_,0, 0,0,vis,float(hz[2])*d_,0, 0,0,0,1,0]))
    if 'bim' not in _S: _S['bim']=img(b)
    cv.drawImage(_S['bim'],bx,by,CUB,pt)
    for i in range(3): cv.drawOval(skia.Rect.MakeXYWH(bx+90-i*26,wy-9-i*5,860+i*52,18+i*10),stroke('#D9D0FF',2.2-i*.5,(.42-.12*i)*vis,MaskFilter=blurmask(1.6+i*1.6)))
    # ship
    im,ox,oy_,l=_S['ish']; if_=lambda q:q
    bow=BX+142; ap=clamp((t-39.4)/(hit-39.4)); xb=mix(118,bow,1-(1-ap)**1.18) if t<hit else bow+7*(1-math.exp(-(t-hit)*1.6)); X=xb-268.6*S-cx; yb=wy+3+1.6*math.sin(t*.9)
    cv.save(); cv.translate(X+134*S,yb); cv.rotate(-.35*P(t,hit,1.6,SOFT)+.12*math.sin(t*.8)); cv.translate(-134*S,0)
    for i,x in enumerate(FUN[1:]):
        for j in range(26):
            age=(j/26+t*.05+i*.13)%1; r=4+age*38; cv.drawCircle((x-3.7)*S-age*300-age*age*80,-43*S-age*54-12*math.sin(age*5+i),r,fill('#8A7BD8',.12*(1-age)**1.3*min(1,age*9),MaskFilter=blurmask(4+age*14)))
    I_=img(im); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-60,-900,900,0)); cv.drawImage(I_,-ox,-oy_,CUB); cv.restore(); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-60,0,900,80)); cv.drawImage(I_,-ox,-oy_,CUB,skia.Paint(Alphaf=.42)); cv.restore(); rg=stroke('#A99AF5',1.0,.5); F,M=(221.5,60),(41,58); pt_=lambda x,y:(x*S,-y*S); cv.drawPath(spline([pt_(221.6,55),pt_(131,47.5),pt_(41.6,53)]),rg)
    for p,q in ((F,(266,19)),(F,(207,22)),(M,(4,17)),(M,(60,17))): cv.drawLine(*pt_(p[0],p[1]-7),*pt_(*q),rg)
    cv.drawOval(skia.Rect.MakeXYWH(40*S,-34*S,175*S,40*S),fill('#FFB060',.17,MaskFilter=blurmask(28),BlendMode=skia.BlendMode.kPlus)); cv.restore()
    # water over everything below the line: tint on the ship's hull, bright surface line, reflections
    p=skia.Path(); 
    for i in range(109): xw=i*10; yw=wy+2.2*math.sin(xw*.021+t*1.5)+1.5*math.sin(xw*.047-t*1.1); (p.moveTo if i==0 else p.lineTo)(xw,yw)
    cv.drawPath(p,stroke('#E9E2FF',2.6,.75)); cv.drawPath(p,stroke('#A98BFF',12,.40,MaskFilter=blurmask(8),BlendMode=skia.BlendMode.kPlus))
    for i in range(26): xq=X+(52+i*6.0)*S; ln=26+20*math.sin(i*2.1+t*1.7); 0<xq<W and cv.drawLine(xq,wy+34,xq+3*math.sin(i+t*2),wy+34+ln,stroke('#FFB860',3.0,.20*(1-tl_*.6),MaskFilter=blurmask(3),BlendMode=skia.BlendMode.kPlus))
    # contact: slow ring in the water, warm glow, chips sinking
    h=t-hit; gx,gy=bow-cx+4,wy
    if h>0:
        g=math.exp(-h*1.5)*min(1,h*6); cv.drawCircle(gx,gy-14,230,skia.Paint(Shader=rad((gx,gy-14),230,[('#FFC27A',.75*g),('#FF7A3A',.25*g),('#FF5A1F',0)],[0,.35,1]),BlendMode=skia.BlendMode.kPlus))
        for i in range(3):
            q=P(h,i*.30,2.4,OUT); q>0 and cv.drawOval(skia.Rect.MakeXYWH(gx-q*(330+i*60),gy-q*13,q*(660+i*120),q*26),stroke('#E9E2FF',2.4,.65*(1-q)))
        r=np.random.RandomState(4)
        for i in range(34):
            vx,vy,sz,d=r.randn()*42-26,38+r.rand()*92,3+r.rand()**2*13,r.rand()*.5; q=h-d
            if q<=0: continue
            up=i%3==0; x=gx+vx*q*(1.2 if up else .9); y=gy+(-(150+60*r.rand())*q+118*q*q if up else vy*q*(1-.10*q)); an=r.rand()*6+q*(.5+r.rand())
            if up and y>gy: y=gy+(y-gy)*.25
            pts=[(x+sz*math.cos(an+k*1.57+r.rand()*.5)*(1 if k%2 else .7),y+sz*math.sin(an+k*1.57)*(1 if k%2 else .75)) for k in range(4)]; al=min(1,q*4)*clamp(2.4-q*.75); cv.drawPath(poly(pts,True),fill('#F4F0FF' if up else '#A9A0FF',.9*al))
    for x,y,m,ph,sp in _S['mo']:
        X_,Y_=x-cx*(.8+.5*m)+9*math.sin(ph+t*.5),y-cy*(.9+.25*m)-t*4*sp
        if 0<X_<W and wy+16<Y_<H: cv.drawCircle(X_,Y_,.9+2.0*m,fill('#CFC6FF',(.16+.34*m)*(.6+.4*math.sin(ph+t*sp))))
    bt=w('buur'); 
    if t>bt-.1:
        cv.drawRect(skia.Rect.MakeLTRB(0,H-620,W,H),skia.Paint(Alphaf=P(t,bt-.1,.8,SOFT),Shader=lin((0,H-620),(0,H),[('#04030F',0),('#04030F',.86)]))); y=1700
        x1=tw('buur baraf ',RM,96,-.012); full=x1+tw('oo weyn',IT,96,-.012); x0=540-full/2; disp(cv,'buur baraf',x0,y,t,bt-.04,96); disp(cv,'oo weyn',x0+x1,y,t,w('oo',1)-.05,96,IT,'#E4DCFF')
    return a

# ------------------------------------------------------------------ 6 cut-away of the hull filling, speaker in the ship's window
BK=[269,258,243.5,229,212,194,176,157.5,139]   # bulkheads from the bow (m from the stern)
def cut_static():
    """drawn once: sections of the forward half, warm cabins, boilers, cargo"""
    if 'cut' in _S: return _S['cut']
    S=7.7; w_,h_=1300,760; a,s,cv=surf(w_,h_); X0,Y0=-134*S,430; X=lambda x:X0+x*S; Yy=lambda y:Y0-y*S; R=np.random.RandomState(5)
    cv.save(); cv.translate(X0,Y0); cv.scale(S,-S); HP=hull_path(); cv.drawPath(HP,skia.Paint(AntiAlias=True,Shader=lin((0,19),(0,-10.5),['#2A2163','#191247','#0E0A2C']))); cv.clipPath(HP,True)
    dk=[-6.2,-2.6,1.0,4.1,7.2,10.2]
    for i in range(len(BK)-1):
        x1,x0=BK[i],BK[i+1]
        # hold / boiler space
        cv.drawRect(skia.Rect.MakeLTRB(x0+.25,-10.1,x1-.25,-2.8 if i<4 else 0.8),skia.Paint(Shader=lin((0,1),(0,-10),['#332878','#17103F'])))
        if i>=4:
            for k in range(3):
                cxb=x0+(x1-x0)*(k+.5)/3; cv.drawCircle(cxb,-6.6,2.55,fill('#0B0826')); cv.drawCircle(cxb,-6.6,2.55,stroke('#9A8CF0',.17,.8)); cv.drawCircle(cxb,-6.6,2.0,stroke('#6C5CD0',.10,.7))
                for q in (-.9,0,.9): cv.drawCircle(cxb+q,-7.7,.40,fill('#FF9A4A')); cv.drawCircle(cxb+q,-7.7,.95,fill('#FF7A2A',.35,MaskFilter=blurmask(.5),BlendMode=skia.BlendMode.kPlus))
                cv.drawLine(cxb,-4.0,cxb,.6,stroke('#6C5CD0',.55,.55))
        elif i>0:
            for k in range(9):
                bw,bh=1.5+R.rand()*1.6,1.1+R.rand()*1.2; bx_=x0+.6+R.rand()*(x1-x0-1.2-bw); lv=[-10.1,-6.1][k%2]; q=skia.Rect.MakeXYWH(bx_,lv,bw,bh); cv.drawRect(q,fill('#8A5A34' if k%3 else '#5C4FB0',.75)); cv.drawRect(q,stroke('#D9A46B' if k%3 else '#A99AF5',.07,.7)); cv.drawLine(bx_,lv,bx_+bw,lv+bh,stroke('#D9A46B',.05,.4))
    for j,(y0,y1) in enumerate(zip(dk[1:],dk[2:]+[13.2])):
        x=139.
        while x<264:
            wd=2.6+R.rand()*3.2
            if j<1 and x<212: x+=wd; continue
            on=R.rand()<(.74 if j>1 else .45); q=skia.Rect.MakeLTRB(x+.12,y0+.14,x+wd-.12,y1-.14)
            cv.drawRect(q,skia.Paint(Shader=lin((0,y1),(0,y0),[('#FFDFA6',.95),('#D98A4A',.62)]) if on else lin((0,y1),(0,y0),['#2B2166','#1A1348'])))
            if on:
                t_=R.randint(4); c_=fill('#5A2F2A',.85); b=y0+.14
                if t_==0: cv.drawRect(skia.Rect.MakeXYWH(x+.4,b,1.6,.55),c_); cv.drawRect(skia.Rect.MakeXYWH(x+.4,b,.14,1.05),c_)
                elif t_==1: cv.drawRect(skia.Rect.MakeXYWH(x+.7,b+.75,1.1,.13),c_); cv.drawRect(skia.Rect.MakeXYWH(x+1.18,b,.13,.8),c_)
                elif t_==2: cv.drawCircle(x+wd*.6,b+1.55,.24,c_); cv.drawRRect(rr(x+wd*.6-.32,b,.64,1.3,.25),c_)
            x+=wd
    for y in dk: cv.drawLine(130,y,270,y,stroke('#B3A6FF',.16,.8))
    for x in BK[1:]: cv.drawLine(x,-10.5,x,4.1 if x<250 else 7.2,stroke('#EDE6FF',.34,.95))
    cv.restore()
    cv.save(); cv.translate(X0,Y0); cv.scale(S,-S); cv.drawPath(HP,stroke('#EDE6FF',.34,.95))
    # deck houses, funnels, mast in the same line style
    for (x0,x1,y0,y1) in ((139,206.5,13.1,15.7),(139,205.5,15.7,18.7),(139,204,18.7,20.9),(170,203,20.9,23.2),(196,205.5,20.9,24)): cv.drawRect(skia.Rect.MakeLTRB(x0,y0,x1,y1),fill('#231B58')); 
    for y0,y1,xs,wd in ((13.6,15.3,np.arange(140,205,2.3),1.35),(16.2,18.2,np.arange(140,204,2.0),1.3),(21.5,22.7,np.arange(172,195,2.2),1.1),(22.0,23.4,np.arange(197,205,1.4),.95)):
        for x in xs: cv.drawRect(skia.Rect.MakeXYWH(float(x),y0,wd,y1-y0),fill('#FFD08A' if R.rand()<.86 else '#120D34',.95))
    for (x0,x1,y0,y1) in ((139,206.5,13.1,15.7),(139,205.5,15.7,18.7),(139,204,18.7,20.9),(170,203,20.9,23.2),(196,205.5,20.9,24)): cv.drawRect(skia.Rect.MakeLTRB(x0,y0,x1,y1),stroke('#EDE6FF',.2,.85))
    for x in FUN[2:]:
        cv.drawPath(funnel(x),skia.Paint(AntiAlias=True,Shader=lin((x-3.8,20),(x+3.8,20),['#3E2230','#B06B3C','#F0B06A','#9B5B3A','#3C2032'],[0,.3,.55,.8,1]))); cv.drawPath(funband(x,37.6,42.75),fill('#0B0820')); cv.drawPath(funnel(x),stroke('#EDE6FF',.2,.8))
    cv.drawLine(227,16.6,222.4,58,stroke('#CFC4FF',.42)); cv.drawLine(222.9,48,266,19,stroke('#A99AF5',.12,.8)); cv.drawLine(223,48,206,24,stroke('#A99AF5',.12,.8)); cv.restore()
    _S['cut']=(img(a),S,X0,Y0,w_,h_); return _S['cut']
LEV=[(48.10,2.2,3.6),(48.35,3.0,2.2),(48.75,3.1,1.3),(49.25,3.1,.2),(49.85,3.0,-1.4),(50.45,3.0,-4.2)]   # start, seconds, level (m) for the first six compartments
def cut_scene(cv,t,slide=0.):
    im,S,X0,Y0,w_,h_=cut_static(); dv=P(t,48.2,3.6,DRIFT); an=2.1*dv; z=1.0; px,py=0,300+slide
    cv.save(); cv.translate(px,py); cx_,cy_=X0+190*S,Y0-1*S; zk=1+.30*P(t,47.75,3.3,DRIFT); zx,zy=X0+262*S,Y0-6; cv.save(); cv.translate(zx,zy); cv.scale(zk,zk); cv.translate(-zx,-zy)
    cv.save(); cv.translate(cx_,cy_); cv.rotate(an); cv.translate(-cx_,-cy_+10*dv); cv.drawImage(im,0,0,CUB)
    cv.save(); cv.translate(X0,Y0); cv.scale(S,-S); cv.clipPath(hull_path(),True)
    for i,(t0,d,lv) in enumerate(LEV):
        k=P(t,t0,d,SOFT)
        if k<=0: continue
        x1,x0=BK[i],BK[i+1]; y=mix(-10.4,lv,k); sl=math.tan(math.radians(an)); p=skia.Path(); p.moveTo(x0+.17,-10.6); n=16
        for j in range(n+1): x=mix(x0+.17,x1-.17,j/n); p.lineTo(x,y+(x-(x0+x1)/2)*sl+.13*math.sin(x*1.9+t*3.1)*min(1,k*4)+.08*math.sin(x*3.7-t*2.3))
        p.lineTo(x1-.17,-10.6); p.close(); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((0,y),(0,-10.5),[('#D6E2FF',.96),('#7F9BFF',.93),('#3F4FF0',.93),('#2A2AC8',.95)],[0,.10,.45,1])))
        tp=skia.Path(); 
        for j in range(n+1): x=mix(x0+.17,x1-.17,j/n); yy=y+(x-(x0+x1)/2)*sl+.13*math.sin(x*1.9+t*3.1)*min(1,k*4)+.08*math.sin(x*3.7-t*2.3); (tp.moveTo if j==0 else tp.lineTo)(x,yy)
        cv.drawPath(tp,stroke('#9FB4FF',1.1,.55,MaskFilter=blurmask(.5),BlendMode=skia.BlendMode.kPlus)); cv.drawPath(tp,stroke('#FFFFFF',.26,.98)); r=np.random.RandomState(i+3)
        for b in range(9):
            q=(r.rand()+t*(.22+.2*r.rand()))%1; bx_=mix(x0+.8,x1-.8,r.rand())+.25*math.sin(t*2+b); by_=mix(-10.2,y-.3,q); by_<y-.4 and cv.drawCircle(bx_,by_,.10+.16*r.rand(),stroke('#E9ECFF',.07,.75))
        # inflow through the thin opening
        fl=min(1,k*8)*(1-P(t,t0+d*.8,.8)); ox=(x0+x1)/2+1.2; oy=-4.4
        if fl>0:
            for q in range(3): pp=skia.Path(); pp.moveTo(ox,oy); pp.quadTo(ox-1.6-q*.7,oy+.1,ox-2.2-q*.9+.2*math.sin(t*9+q),max(y,-10.3)); cv.drawPath(pp,stroke('#DDE2FF',.30-.07*q,.75*fl))
    cv.restore()
    # the damage: thin slits low on the side, hardly visible at first
    dm=P(t,w('dhaawacu')-.1,.9); hd=1-.62*P(t,w('muuqan')-.35,.8,SOFT)*(1-P(t,w('biyihii')-.1,.5))
    for i in range(6):
        x1,x0=BK[i],BK[i+1]; q0=X0+(mix(x0,x1,.18))*S; q1=X0+mix(x0,x1,.86)*S; yq=Y0+4.4*S; k=P(t,w('dhaawacu')-.1+i*.07,.6)
        if k>0: cv.drawLine(q1,yq,mix(q1,q0,k),yq+1.5*math.sin(i*2.1),stroke('#FFB65C',2.6,.95*hd)); cv.drawLine(q1,yq,mix(q1,q0,k),yq+1.5*math.sin(i*2.1),stroke('#FF8A3A',11,.45*hd,MaskFilter=blurmask(6),BlendMode=skia.BlendMode.kPlus))
    cv.restore()
    # sea level across the frame
    wy=Y0; p=skia.Path()
    for i in range(131): x=i*10-60; y=wy+2.4*math.sin(x*.02+t*1.4)+1.6*math.sin(x*.046-t); (p.moveTo if i==0 else p.lineTo)(x,y)
    q=skia.Path(p); q.lineTo(1300,wy+420); q.lineTo(-60,wy+420); q.close(); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((0,wy),(0,wy+400),[('#5B46E8',.34),('#3A2AB8',.26),('#0A0730',0)],[0,.35,1])))
    cv.drawPath(p,stroke('#E9E2FF',2.6,.8)); cv.drawPath(p,stroke('#A98BFF',12,.4,MaskFilter=blurmask(8),BlendMode=skia.BlendMode.kPlus))
    cv.restore()
    # his words as annotations
    o1=(w('biyihii')-.25,.45); pj=lambda x,y:(zx+(x-zx)*zk,zy+(y-zy)*zk); lx,ly=X0+221*S,Y0+4.4*S; al=1-P(t,*o1,SOFT)
    if al>0: layer(cv,al); leader(cv,*pj(X0+246*S,ly-4),X0+246*S-8,-30,P(t,w('dhaawacu')+.0,.75)); disp(cv,'dhaawaca',1016,-58,t,w('dhaawacu')+.04,88,IT,IV,'r'); cv.restore()
    tb=w('biyihii')
    if t>tb-.1: leader(cv,*pj(X0+250*S,Y0+5.4*S),X0+250*S-10,-30,P(t,tb+.08,.75),'#C9D2FF'); disp(cv,'biyaha',1016,-58,t,tb+.02,104,IT,'#DDE3FF','r')
    cv.restore()
PC=(540,1262,306)
def pip_bg():
    if 'pb' not in _S:
        a,s,cv=surf(); cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=lin((0,0),(0,H),['#05040F','#100B32','#2E2090','#171050','#0A0726','#05040F'],[0,.20,.375,.47,.62,1]))); r=np.random.RandomState(19)
        for _ in range(260): x,y,m=r.rand()*W,r.rand()**1.2*690,r.rand()**4; cv.drawCircle(x,y,.7+1.4*m,fill('#EDE8FF',(.15+.7*m)*clamp((700-y)/200)))
        cv.save(); cv.translate(540,730); cv.scale(1,.24); cv.drawCircle(0,0,760,skia.Paint(Shader=rad((0,0),760,[('#8A63FF',.55),('#6C3BFF',.2),('#6C3BFF',0)],[0,.45,1]),BlendMode=skia.BlendMode.kPlus)); cv.restore()
        # riveted steel round the window
        for y in (1010,1262,1514,1766): cv.drawLine(0,y,W,y,stroke('#7C6EE0',1.6,.20)); [cv.drawCircle(x,y+12,2,fill('#8E80F0',.22)) for x in range(8,W,18)]
        cv.drawCircle(540,1262,620,skia.Paint(Shader=rad((540,1262),620,[('#6C3BFF',.42),('#6C3BFF',.14),('#6C3BFF',0)],[.45,.66,1]),BlendMode=skia.BlendMode.kPlus)); _S['pb']=img(a.copy())
    return _S['pb']
def speaker_circle(cv,fr,cx,cy,r,z,fx=556,fy=745):
    """live speaker inside a round window: r radius, z scale of his picture, (fx,fy) centre of the crop"""
    cv.save(); cv.clipPath(circ(cx,cy,r),True); cv.translate(cx,cy); cv.scale(z,z); cv.translate(-fx,-fy); cv.drawImage(img(fr),0,0,CUB); cv.restore()
# ------------------------------------------------------------------ 7 lifeboat, women and children first
def boat_scene(t):
    a,s,cv=surf(); cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=lin((0,0),(0,900),['#05040F','#1A1350']))); r=np.random.RandomState(4)
    for _ in range(160): x,y,m=r.rand()*W,r.rand()*420,r.rand()**4; cv.drawCircle(x,y,.7+1.4*m,fill('#EDE8FF',.2+.6*m))
    lo=P(t,w('doomihii')-.35,5.4,bez(.38,.05,.45,.95)); off=mix(-170,1290,lo)+18*(t-50.6); tl_=-4.2*P(t,w('markii',2)+.1,6.2,DRIFT); BT.hullside(cv,off,tl_,t)
    by=mix(470,905,P(t,w('doomihii')-.35,4.6,bez(.38,.05,.45,.95)))+3*math.sin(t*.9); sw=.55*math.sin(t*.85); L=780; sc=L/430
    # davits stay with the ship
    dy=-off+235
    if dy>-260:
        for x in (540-168*sc-4,540+168*sc-4):
            for c_,wd in (('#0A0720',20),('#CFC4FF',13),('#8478CE',6)): cv.drawPath(spline([(x-70,dy+120),(x-66,dy-60),(x-30,dy-128),(x+4,dy-126)]),stroke(c_,wd,1))
    cv.save(); cv.translate(540,by-900); cv.rotate(sw*.25); cv.translate(-540,-(by-900))
    for x in (540-168*sc,540+168*sc):
        y1=by-26*sc; ys=max(-10,dy-124) if dy>-260 else -10
        for q in (-7,0,7): cv.drawLine(x+q*.5,ys,x+q,y1-52,stroke('#E9CF9C',3.0,.95))
        cv.drawRRect(rr(x-13,y1-66,26,38,9),fill('#6B4A3A')); cv.drawRRect(rr(x-13,y1-66,26,38,9),stroke('#E9CF9C',2.2,.9)); cv.drawCircle(x,y1-47,6,fill('#E9CF9C')); cv.drawLine(x,y1-30,x,y1+6,stroke('#E9CF9C',4))
    wm=P(t,w('mudnaanta')-.1,1.4,SOFT)*.42+.58*P(t,w('haweenka')-.12,.8,SOFT); ch=P(t,w('mudnaanta')-.1,1.4,SOFT)*.30+.70*P(t,w('carruurta')-.12,.7,SOFT)
    BT.lifeboat(cv,540,by,L,max(.10,wm),max(.08,ch),1.0,0,t); cv.restore()
    dk=P(t,w('waxaana')-.3,1.2,SOFT); cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=lin((0,1180),(0,H),[('#07051A',0),('#07051A',.90),('#05040F',.97)],[0,.55,1]),Alphaf=dk)); cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=rad((560,by-40),1150,[('#05040F',0),('#05040F',.06),('#05040F',.66)],[0,.5,1]),Alphaf=.45+.55*dk))
    caps(cv,'MUDNAANTA',540,1452,t,w('mudnaanta')-.05,30,AM,'c'); disp(cv,'haweenka',540,1592,t,w('haweenka')-.05,142,RM,IV,'c'); disp(cv,'iyo carruurta',540,1728,t,w('iyo',6)-.05,118,IT,'#FFE2BC','c')
    return a

# ------------------------------------------------------------------ captions
CAPS=cap_lines(T,0,['Sanadkii [1912-kii,]*7','nin [Jabaaniis] ah','oo la oran jirey','[Masabumi] [Hosono]'])+cap_lines(T,10.2,['Hosono wuxuu ahaa','[shaqaale] ka tirsan','dawladda [Jabaan]'])+cap_lines(T,19.9,['[10-kii] [Abriil] 1912-kii,*8','Titanic wuxuu ka [shiraacday]','magaalada [Southampton]','ee Ingiriiska'])+cap_lines(T,34.5,['Rakaabkuna waxay','[rumaysnaayeen]','in Titanic uu yahay','markab aan [waligiis]','[degi] [karin]'])
CAPP=cap_lines(T,45.7,['Inkastoo [dhaawacu]','markii hore uusan [muuqan,]','[biyihii] ayaa si tartiib ah','u bilaabay inay markabka','[soo] [galaan]'])
KF='playfair-display-500-italic'
def full(f):
    """speaker full frame with only his captions"""
    a=bgra(footage('a',T,f)).copy(); return a
def caps_full(cv,t,al=1.0): capt(cv,CAPS,t,1556,58,'montserrat-600-normal',KF,AM,1.16,alpha=al)
# ------------------------------------------------------------------ the edit
def ring_mask(cx,cy,r,soft): return np.clip((r-np.hypot(XX-cx,YY-cy))/soft+.5,0,1)
NZ=None
def frame(f):
    global NZ
    t=(f+.0)/FPS
    # 1 speaker -> ticket slides over him -> away upwards
    if t<5.40: a=full(f); s,cv=on(a); caps_full(cv,t); return a
    if t<6.45:
        k=P(t,5.42,1.0,SOFT); fr=full(f); s,cv=on(fr); caps_full(cv,t); b=cv2.GaussianBlur(cv2.resize(fr,(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),.3+13*k); b=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR) if k>.02 else fr
        a=bgra(cv2.convertScaleAbs(b[...,:3],alpha=1-.55*k)); s,cv=on(a); ticket_scene(cv,t,P(t,5.60,.85,SOFT)); return a
    if t<9.48: a,s,cv=surf(); ticket_scene(cv,t,1.0); return a
    if t<10.80:
        k=P(t,9.48,1.15,SOFT); a=full(f); s,cv=on(a); caps_full(cv,t); cv.drawRect(skia.Rect.MakeWH(W,H),fill('#05040F',.0+.85*(1-k))); ticket_scene(cv,t,1-k); return a
    # 2 speaker -> his frame closes to a round window that becomes the globe
    if t<13.34: a=full(f); s,cv=on(a); caps_full(cv,t); return a
    if t<14.75:
        k=P(t,13.34,1.15,INOUT); g=P(t,14.00,.70,SOFT); a,s,cv=surf(); globe_scene(cv,t); z_=1+.012*(t-13.6)
        if g<1:
            cx,cy=mix(540,GC[0],k),mix(960,GC[1],k); r=mix(1130,456*z_,k); fr=full(f); s2,c2=on(fr); caps_full(c2,t,1-P(t,13.34,.35,LIN)); layer(cv,1-g); 
            cv.save(); cv.clipPath(circ(cx,cy,r),True); qq=1-clamp((r-460)/70); zz=mix(1,.93,qq); fy=max(mix(960,800,k),(cy-max(0,cy-r))/zz+2); cv.translate(cx,cy); cv.scale(zz,zz); cv.translate(-mix(540,556,qq),-fy); cv.drawImage(img(fr),0,0,CUB); cv.restore(); cv.restore()
            if k>.25: cv.drawCircle(cx,cy,r,stroke('#B9A8FF',3,.8*(1-g)*P(k,.25,.5))); cv.drawCircle(cx,cy,r,stroke('#8A63FF',26,.35*(1-g)*P(k,.25,.5),MaskFilter=blurmask(14),BlendMode=skia.BlendMode.kPlus))
        return a
    if t<19.38: a,s,cv=surf(); globe_scene(cv,t); return a
    if t<20.64:
        a,s,cv=surf(); jx,jy=globe_scene(cv,t); k=smooth((t-19.38)/1.24); r=6+1520*(.35*k+.65*k**.62); fr=full(f); s2,c2=on(fr); caps_full(c2,t); m=ring_mask(jx,jy,r,46); b=blend(a,fr,m); e=np.exp(-((np.hypot(XX-jx,YY-jy)-r)/34)**2)*(1-k)*1.0; b=np.clip(b.astype(np.float32)+e[...,None]*BG(96,182,255)*.9,0,255).astype(np.uint8); return bgra(b)
    # 3 speaker -> sea mist rises, the ship stands in it
    if t<25.72: a=full(f); s,cv=on(a); caps_full(cv,t); return a
    if t<26.95:
        if NZ is None: n=fbm(H//4,W//4,3,5,77); NZ=cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC)
        k=P(t,25.72,1.2,SOFT); b=bow_scene(t); fr=full(f); s2,c2=on(fr); caps_full(c2,t,1-P(t,25.72,.3,LIN)); ed=mix(H+420,-420,k); m=np.clip((YY-ed+(NZ-.5)*620)/420,0,1); m=m*m*(3-2*m); c=blend(fr,b,m); ms=np.clip(1-np.abs(m-.5)*2,0,1)**1.2*.62; c=np.clip(c+(BG(255,176,176)-c)*ms[...,None]*.75,0,255).astype(np.uint8); return bgra(c)
    if t<29.72: return bow_scene(t)
    if t<30.50: return bgra(blurdis(bow_scene(t),calm_scene(t),float(P(t,29.72,.78,SOFT))))
    # 4 calm sea -> the horizon opens like an eye onto the speaker
    if t<33.96: return calm_scene(t)
    if t<35.16:
        k=P(t,33.96,1.18,DRIFT); a=calm_scene(t); fr=full(f); s2,c2=on(fr); caps_full(c2,t); yh=mix(1206,960,k); h=1250*k**1.12; m=np.clip((h-np.abs(YY-yh))/mix(24,190,k)+.5,0,1); c=blend(a,fr,m); e=np.exp(-((np.abs(YY-yh)-h)/mix(10,60,k))**2)*(1-k)**.8; return bgra(np.clip(c.astype(np.float32)+e[...,None]*BG(255,132,150)*.85,0,255).astype(np.uint8))
    # 5 speaker -> water rises over him -> night of the 14th
    if t<39.62: a=full(f); s,cv=on(a); caps_full(cv,t); return a
    if t<40.72:
        k=P(t,39.62,1.08,SOFT); b=berg_scene(t); fr=full(f); s2,c2=on(fr); caps_full(c2,t,1-P(t,39.72,.35,LIN)); ln=mix(H+90,-120,k)+26*np.sin(XX[0]*.0085+t*2.6)+13*np.sin(XX[0]*.019-t*3.4)+6*np.sin(XX[0]*.041+t*4.3); d=YY-ln[None]; m=np.clip(d/3+.5,0,1); en=P(k,.45,.55,LIN); un=np.clip(1-d/560,0,1)*(d>0)*(1-en); c=blend(fr,b,m*np.clip(d/520+.35+en,0,1)).astype(np.float32)
        c=c*(1-un[...,None]*.40)+BG(236,92,96)*un[...,None]*.40; g=(np.exp(-(d/5)**2)*.85+np.exp(-(np.abs(d)/34))*.30)*(1-P(k,.86,.14,LIN)); c+=g[...,None]*BG(255,226,226); return bgra(np.clip(c,0,255).astype(np.uint8))
    if t<45.45: return berg_scene(t)
    # 6 down into the dark: window with the speaker, the hull cut open above him
    def pip(slide=0.,o=1.):
        a,s,cv=surf(); cv.drawImage(pip_bg(),0,0); cut_scene(cv,t,slide*-.55); k=P(t,45.62,1.05,ENTER); cx,cy,r=PC; y=cy+(1-k)*560+slide*.4; speaker_circle(cv,footage('a',T,f),cx,y,r,.80); cv.drawCircle(cx,y,r,skia.Paint(AntiAlias=True,Shader=lin((cx-r,y-r),(cx+r*.2,y+r*.2),[('#FFFFFF',.13),('#FFFFFF',.03),('#FFFFFF',0)],[0,.35,.5]))); porthole(cv,cx,y,r,1,58,12,.26); capt(cv,CAPP,t,1716+(1-k)*560+slide*.4,54,'montserrat-600-normal',KF,AM,1.16,maxw=900); return a
    if t<46.25: return bgra(blurdis(berg_scene(t),pip(),float(P(t,45.45,.8,SOFT)),30,.55))
    if t<50.72: return pip()
    if t<51.55:
        k=P(t,50.72,.83,SOFT); a=pip(-220*k); b=boat_scene(t); M=np.float32([[1,0,0],[0,1,170*(1-k)]]); b=cv2.warpAffine(b[...,:3],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return bgra(blurdis(a,b,float(k),30,.5))
    return boat_scene(t)
def is_full(f):
    t=f/FPS; return t<5.40 or 10.80<=t<13.34 or 20.64<=t<25.72 or 35.16<=t<39.62
