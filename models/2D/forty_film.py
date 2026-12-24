from lightB import *
T=tl.B; UB='unbounded-600-normal'; UB4='unbounded-400-normal'; ON='onest-700-normal'; ONM='onest-500-normal'
def w(n,near=None):
    c=[a for x,a,b in T.w if x==n]; return c[0] if near is None else min(c,key=lambda v:abs(v-near))
def big(cv,s,x,y,t,t0,size,c='#FFFFFF',align='l',f=UB,out=None,step=.026,d=.8,track=-.02,paint=None): return wave_text(cv,s,f,size,x,y,t,t0,paint or (lambda a:fill(c,a)),align,track,step=step,d=d,rise=.24,blur=10,out=out)
def lab(cv,s,x,y,t,t0,size=34,c='#CDB9FF',align='l',out=None): return wave_text(cv,s,ONM,size,x,y,t,t0,lambda a:fill(c,a),align,0,step=.014,d=.6,rise=.2,blur=6,out=out)
PILL.update(g=('!#FFD3A0','!#FFB06A'),glow='!#E98A3A',ga=.34,txt='!#1C0C07')
_S={}
CAPS=cap_lines(T,0,['Sanadka waxaa','ka harsan','in ka yar [40]','[maalmood]'])+cap_lines(T,16.8,['waxaa roon marka','muuqaalkaan','in adiga markiin','ku wada [hadalno]'])+cap_lines(T,33.5,['Sababta aan [erayga]','ugu bilaabayna','waxaa u weeye','xilliyadaha markii','la soo gaaro','[sanad] [walba]','[dhammaadkiisa]'])+cap_lines(T,53.4,['iyo ma taqaanaa','[walwal]','arrinkaas uu markiin','uu kuu [keenay]'])
CAPF=cap_lines(T,7.2,['isla markaasna','aad dareemeyso','_qorshayaal','_hadafyo _iyo','_yoolal _waaweyn','oo aad horey','u [degsatay]','in aysan weli','kuu [xaqiiqoobin]','isla markaasna','aad ku jirto _shalay'])
CAPF=[[q for q in l if not q[0].startswith('_')] for l in CAPF]; CAPF=[l for l in CAPF if l]
CAPC=cap_lines(T,20.9,['Haddaba isku soo','noqo [wanaagsan]','marka ugu horreysa','waxaan rabaa inaan','ku [xasuusiyo]'])
CAPV=cap_lines(T,39.6,['waxaa laga yaabaa','inay kasoo hor baxaan','[muuqaallo] farabadan','inaad aragtid','oo looga [hadlaayo]'])
# ------------------------------------------------------------------ 1 the year as 365 bars of light, fewer than 40 still lit
ND=365; LEFT=39
def ring_scene(t,t0=3.42):
    lf=t-t0; k=P(t,t0,4.4,bez(.3,.05,.3,1)); cam=Cam((0,mix(1.25,6.3,k),mix(-7.4,-14.3,k)),(0,mix(.5,-.1,k),mix(0,.3,k)),mix(52,50,k),cy=mix(930,1010,k)); hor=int(min(700,cam.horizon()))
    B=room(t,560,.95,cx=540,soft=520.); L,s,cv=lsurf(); R,s2,c2=lsurf(); rot=mix(-.62,-.16,P(t,t0,5.2,bez(.25,.1,.3,1)))+.02*lf; RD=3.62
    th=lambda i:-math.pi/2+rot+2*math.pi*(i-(ND-LEFT*.5))/ND*-1*-1   # 0 = 1 Jan; runs clockwise seen from above
    ii=np.arange(ND); an=np.array([th(i) for i in ii]); ps=np.stack([RD*np.cos(an),0*an,RD*np.sin(an)],-1); gr=np.array([P(t,t0+.10+i*.0034,1.0,OUT) for i in ii]); lit=ii>=ND-LEFT; dly=P(t,w('dib',5.6)-.2,.9,SOFT)
    h=np.where(lit,1.05+.06*np.sin(ii*.7+t*2.2),.50+.05*np.sin(ii*.35-t*1.4))*gr; up=ps.copy(); up[:,1]=h; dn=ps.copy(); dn[:,1]=-h; A,z=cam(ps); U,_=cam(up); D_,_=cam(dn)
    for i in np.argsort(-z):
        kz=cam.k/z[i]; fa=clamp((19.5-z[i])/8.5,.16,1); wd=(.030 if lit[i] else .021)*kz
        if lit[i]: f=(i-(ND-LEFT))/LEFT; c=cmix('#FF6A2E','#FFC06A',f); al,co=.95,cmix('#FFD9A0','#FFF6E6',f)
        else: c=cmix('#4A28C8','#A964FF',fa); al,co=(.34+.58*fa)*(1-.30*dly),None
        for cv_,e in ((cv,U),(c2,D_)):
            cv_.drawLine(*map(float,(*A[i],*e[i])),stroke(c,max(.9,wd),al)); co and cv_.drawLine(*map(float,(*A[i],*e[i])),stroke(co,max(.7,wd*.45),al))
    # inner track, months, and you: the light that stayed behind
    def arc(r,i0,i1,y=.01,n=90): q=np.array([th(v) for v in np.linspace(i0,i1,n)]); p,zz=cam(np.stack([r*np.cos(q),0*q+y,r*np.sin(q)],-1)); return p,zz
    p,_=arc(2.98,0,ND,n=200); tk=P(t,t0+.5,1.3,DRAW); cv.drawPath(trim(poly(p.tolist()),0,tk),stroke('#8A4BFF',2.2,.55))
    for m in range(12):
        q=th(m*30.4); a_,_z=cam(np.array([[2.87*math.cos(q),.01,2.87*math.sin(q)],[3.09*math.cos(q),.01,3.09*math.sin(q)]])); cv.drawLine(*map(float,(*a_[0],*a_[1])),stroke('#C9A6FF',2.6,.8*P(t,t0+.6+m*.05,.6)))
    o1=P(t,w('dareemeyso',4.4)-.25,.8); td=ND-LEFT; iy=mix(td-3,205,P(t,w('dib',5.6)-.55,1.75,INOUT)); 
    if o1>0:
        if dly>0:
            p,_=arc(2.98,iy,td); pa=poly(p.tolist()); cv.drawPath(pa,stroke('#FF4FC8',20,.32*dly,MaskFilter=blurmask(12))); cv.drawPath(pa,stroke('#FF7AD8',6.5,dly,PathEffect=skia.DashPathEffect.Make([2,17],-t*22)))
        q=th(td); a_,zz=cam(np.array([[2.98*math.cos(q),.03,2.98*math.sin(q)]])); cv.drawCircle(*map(float,a_[0]),13,fill('#FFFFFF',o1)); cv.drawCircle(*map(float,a_[0]),24,stroke(AMB,4,.9*o1))
        q=th(iy); a_,zz=cam(np.array([[2.98*math.cos(q),.24,2.98*math.sin(q)],[2.98*math.cos(q),-.24,2.98*math.sin(q)]])); r=min(30,.150*cam.k/float(zz[0])); orb(cv,*map(float,a_[0]),r,'#FF4FC8',o1); orb(c2,*map(float,a_[1]),r,'#FF4FC8',o1*.9)
    out=comp(B,L,R,None,.36,8,(.30,.34,.40)); s,cv=on(out)
    e=P(t,w('dib',5.6)-.2,.8,SOFT); 
    lab(cv,'in ka yar',92,214,t,t0+.35,44,'#FFD9A8'); big(cv,'40',80,484,t,t0+.42,300,paint=lambda a_:skia.Paint(AntiAlias=True,Shader=lin((0,-760),(0,0),[(HOT,a_),('#FFBE6E',a_),('#FF7A3A',a_)],[0,.5,1]))); lab(cv,'maalmood',mix(610,610,k),484,t,t0+.62,60,'#FFD9A8')
    big(cv,'dib u dhac',540,1610,t,w('dib',5.6)-.05,134,'#FFFFFF','c'); return out
# ------------------------------------------------------------------ 2 goals rise out of a field of light lines; the front line is the edge of his picture
def envelope():
    """loudness of his voice per cleaned frame, 0..1"""
    if 'env' not in _S:
        import soundfile as sf; x,sr=sf.read('b.wav'); n=sr//30; e=np.array([np.sqrt(np.mean(x[i*n:(i+1)*n]**2)+1e-9) for i in range(len(x)//n)]); e=np.clip((20*np.log10(e)+46)/32,0,1); e=np.r_[e,np.zeros(10)][T.src]; _S['env']=np.convolve(np.r_[e[:3],e,e[-3:]],[.08,.2,.44,.2,.08],'same')[3:-3]
    return _S['env']
PK=[(-1.55,5.2,1.75,'Qorshayaal','qorshayaal',8.5,.95),(.25,8.4,2.95,'Hadafyo','hadafyo',9.7,1.15),(1.75,12.6,5.05,'Yoolal waaweyn','yoolal',11.1,1.55)]
def ridge_h(t):
    """height field on a grid: rows = depth, cols = x"""
    if 'rg' not in _S:
        nz,nx=78,460; xs=np.linspace(-6.2,6.2,nx); zs=1.15+np.linspace(0,1,nz)**1.18*15.5; X,Z=np.meshgrid(xs,zs); n1=cv2.GaussianBlur(fbm(nz*5,nx,7,5,71),(0,0),2)[::5][:nz,:nx]; n2=cv2.GaussianBlur(fbm(nz*5,nx,22,4,72),(0,0),1.5)[::5][:nz,:nx]; _S['rg']=(xs,zs,X,Z,n1,n2)
    xs,zs,X,Z,n1,n2=_S['rg']; H_=.10*n1+.05*n2; dn=1-P(t,14.30,1.5,SOFT)
    for x0,z0,h,_,wd,nr,sx in PK:
        k=P(t,w(wd,nr)-.42,1.55,bez(.3,.0,.2,1))*dn; r_=np.sqrt(((X-x0)/sx)**2+((Z-z0)/(sx*1.25))**2)+(n1-.5)*.55+(n2-.5)*.16; g=np.exp(-np.clip(r_,0,9)**1.18*1.95); H_=H_+k*h*g*(1+.16*(n2-.5))+k*h*.17*np.exp(-r_**2*.9)*np.abs(n2-.5)*2
    return xs,zs,H_,dn
def field_scene(t,f,edge=0.0,only=False):
    """edge: 0 = split layout, 1 = line has risen to the top (speaker full)"""
    env=envelope(); lf=t-7.0; cam=Cam((mix(-.35,.45,P(t,7.0,8.5,DRIFT)),2.05+.10*lf*.3,-2.9+.05*lf),(0,1.62+.035*lf,8),60,cy=mix(690,-1500,edge)+0); xs,zs,H_,dn=ridge_h(t); nz=len(zs); hor=int(cam.horizon())
    B=room(t,min(1400,max(-400,hor)),1.05,cx=640,seed=5); L,s,cv=lsurf(); back=P(t,14.35,.8,SOFT); shift=back*(t-14.35)*1.9
    ev=float(np.mean(env[max(0,f-2):f+1])); dz=np.diff(zs).mean(); tips=[]
    for x0,z0,h,nm,wd,nr,sx in PK:
        i=int(np.argmin(np.abs(zs-z0))); j0=max(0,int(np.argmin(np.abs(xs-x0)))-34); j=j0+int(H_[i,j0:j0+68].argmax()); tips.append((xs[j],H_[i,j],zs[i],i))
    lay=skia.Paint()
    for r in range(nz-1,-1,-1):
        z=zs[r]+shift*(zs[r]/6.0) if back>0 else zs[r]
        if z>19: continue
        p,q=cam(np.stack([xs,H_[r],0*xs+z],-1)); d=clamp(1-(z-1.0)/17.0); y=H_[r]
        path=skia.Path(); path.addPoly([skia.Point(float(a),float(b)) for a,b in p],False); fl=skia.Path(path); fl.lineTo(float(p[-1,0]),H+200); fl.lineTo(float(p[0,0]),H+200); fl.close(); cv.drawPath(fl,fill('#000000',.90 if r else 1.0))
        top=float(y.max()); y0=float(p[:,1].min()); yb=float(p[:,1].max()); c0=cmix('#2A1488','#7A4BFF',d); g=lin((0,yb),(0,min(y0,yb-40-top*160)),[c0.toColor(),ci('#B05CFF',.55+.45*d),ci('#FF7AD8',.75+.25*d),ci('#FFD9A8',1.0)],[0,.30,.66,1]) if top>.35 else None
        wd_=mix(1.1,2.9,d**1.6); pt=stroke('#FFFFFF',wd_,.35+.65*d); 
        if g is not None: pt.setShader(g)
        else: pt=stroke(c0,wd_,(.30+.60*d))
        cv.drawPath(path,pt)
    # poles and hollow rings on the summits: not reached yet
    for (x,h,z,i),(x0,z0,_,nm,wd,nr,sx) in zip(tips,PK):
        k=P(t,w(wd,nr)+.35,.8,DRAW)*(1-P(t,14.1,.5,SOFT)); 
        if k<=0: continue
        a,zz=cam(np.array([[x,h,z],[x,h+.62*k*(z/7)**.5,z]])); u=P(t,w('xaqiiqoobin')-.2,.9,SOFT); X,Y=float(a[1,0]),float(a[1,1]); R_=mix(9,13,clamp((z-5)/6))*(1+.25*math.sin(math.pi*u)); cv.drawLine(*map(float,(*a[0],*a[1])),stroke('#FFE6C8',2.6,k)); cv.drawCircle(X,Y-R_,R_,stroke(cmix('#FFE6C8','#FF5A5A',u*.85),3.2,k))
    bl=bloom(L,(.34,.36,.40)); out=np.clip(film(B+L[...,:3].astype(np.float32)+bl),0,255).astype(np.uint8)
    out=bgra(out); s,cv=on(out)
    for (x,h,z,i),(x0,z0,_,nm,wd,nr,sx) in zip(tips,PK):
        a,zz=cam(np.array([[x,h+.62*(z/7)**.5,z]])); X,Y=float(a[0,0]),float(a[0,1]); sz={'Qorshayaal':52,'Hadafyo':58,'Yoolal waaweyn':66}[nm]; ww=tw(nm,UB,sz,-.02); X=clamp(X-(74 if nm=='Hadafyo' else 0),ww/2+44,W-ww/2-44); big(cv,nm,X,Y-46,t,w(wd,nr)-.04,sz,'#FFFFFF','c',out=(14.0,.5))
    # yesterday: the word leaves echoes that sink into the distance
    ts=w('shalay'); 
    if t>ts-.2:
        for q in range(4,-1,-1):
            k=P(t,ts-.05+q*.11,1.0,OUT); ex=1-P(t,16.18,.46,SOFT); dr=(t-ts)*26*q
            if k<=0: continue
            y=884-(q*150)*k-dr*.35
            if q==0: big(cv,'shalay',540,y,t,ts-.05,190,'#FFFFFF','c',out=(16.2,.45))
            else: cv.drawPath(tpath('shalay',UB,190,540,y,'c',-.02),stroke(cmix('#FF7AD8','#7A4BFF',(q-1)/3),2.6,(.80,.50,.28,.14)[q-1]*k*ex))
    # his picture below the front line, moving with his voice
    n=W//6+1; u=np.arange(n)*6.; amp=(10+58*ev)*(1-edge*.6); wv=(np.sin(u*.0125+t*2.3)*.55+np.sin(u*.031-t*3.7)*.30+np.sin(u*.071+t*5.9)*.15)*np.exp(-((u-540)/430)**2)*amp; ly=mix(1118,-260,edge)-wv
    m=np.clip((YY-np.interp(np.arange(W),u,ly)[None])/3+.5,0,1).astype(np.float32); fr=footage('b',T,f); z_=mix(1.24,1.0,edge); fx,fy=mix(548,540,edge),mix(1056,960,edge); cx,cy=540,mix(1532,960,edge); M=np.float32([[z_,0,cx-fx*z_],[0,z_,cy-fy*z_]]); im=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    sh=np.clip(1-(YY-np.interp(np.arange(W),u,ly)[None])/170,0,1)*(1-edge); im=np.clip(im.astype(np.float32)*(1-.62*sh[...,None])+sh[...,None]**2*BG(150,36,92)*.55,0,255).astype(np.uint8); out=bgra(blend(out,im,m)); s,cv=on(out)
    pl=skia.Path(); pl.addPoly([skia.Point(float(a),float(b)) for a,b in zip(u,ly)],False); cv.drawPath(pl,stroke('#C04BFF',34,.45,MaskFilter=blurmask(20),BlendMode=skia.BlendMode.kPlus)); cv.drawPath(pl,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=6,Shader=lin((0,0),(W,0),['#7A4BFF','#E05CFF','#FFB35A','#E05CFF','#7A4BFF'],[0,.3,.5,.7,1]))); cv.drawPath(pl,stroke('#FFFFFF',2.2,.85))
    return out
# ------------------------------------------------------------------ 3 his picture as a screen standing on black glass, his voice runs over the floor
from ticket import persp
def card(cv,fr,k,cx,cy,cw,ch,z,fx,fy,r,rx,ry,rz,al=1.0,edge=1.0,flip=False,cap=None,line=True):
    """live picture on a rounded plate in space"""
    M=persp(rx,ry,rz,1.0,cx,cy,cw,ch); cv.save(); cv.concat(M)
    if flip: cv.translate(0,ch*2+14); cv.scale(1,-1)
    p=skia.Path(); p.addRoundRect(skia.Rect.MakeWH(cw,ch),r,r); 
    if al<1: layer(cv,al)
    cv.save(); cv.clipPath(p,True); cv.translate(cw/2,ch/2); cv.scale(z,z); cv.translate(-fx,-fy); cv.drawImage(img(fr),0,0,CUB); cv.restore()
    if cap: cap(cv)
    if edge>0 and line:
        g=skia.GradientShader.MakeSweep(cw/2,ch/2,[ci(c) for c in ('#E05CFF','#FFB35A','#E05CFF','#7A4BFF','#4A2AD0','#7A4BFF','#E05CFF')],[0,.14,.30,.5,.66,.84,1]); q=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=5.5,Shader=g,Alphaf=edge); cv.drawPath(p,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=26,Shader=g,Alphaf=.42*edge,MaskFilter=blurmask(17),BlendMode=skia.BlendMode.kPlus)); cv.drawPath(p,q); cv.drawPath(p,stroke('#FFFFFF',1.8,.65*edge))
    if al<1: cv.restore()
    cv.restore()
def screen_scene(t,f,k,col=0.0):
    """k: 0 his full frame .. 1 screen in the room; col: 0..1 the screen folds into one line of light"""
    env=envelope(); lf=t-20.6; hor=1030; B=room(t,hor,1.15,cx=540,seed=9); L,s,cv=lsurf(); cam=Cam((0,2.5,-7.4),(0,.9,2),50,cy=1130)
    for i in range(46):   # rings his voice sends over the floor
        r=1.4+i*.22; fr_=f-int((r-1.4)/3.3*30); e=float(env[max(0,min(len(env)-1,fr_))]) if fr_>600 else 0; al=e**1.5*clamp(1.15-i/46)*P(k,.35,.65)*(1-col)
        if al<.02: continue
        th=np.linspace(0,2*math.pi,96); p,z=cam(np.stack([r*np.cos(th),0*th,r*.92*np.sin(th)],-1)); cv.drawPath(poly(p.tolist(),True),stroke(cmix('#FF7AD8','#6A3BFF',i/30),mix(3.4,1.4,i/46),al))
    out=comp(B,L,None,None,amt=(.4,.4,.45)); s,cv=on(out); fr=footage('b',T,f); q=P(k,0,1,LIN)
    cw,ch=mix(1080,860,q),mix(1920,1010,q)*(1-col)+6*col*0+max(0,col)*5; cw=mix(cw,1500,col**2); cx,cy=540,mix(mix(960,792,q),980,col); z=mix(1.0,1.06,q); fx,fy=mix(540,546,q),mix(960,1120,q); r=mix(0,58,min(1,q*1.6))*(1-col); ry=mix(0,-11+3.6*lf,q)*(1-col); rx=mix(0,2.0,q)*(1-col)
    if q>.4 and col<.6:
        R,s2,c2=lsurf(); card(c2,fr,k,cx,cy,cw,ch,z,fx,fy,r,rx,ry,0,1,1,True); y0=cy+ch/2; rr_=cv2.GaussianBlur(cv2.resize(R[...,:3],(W//3,H//3),interpolation=cv2.INTER_AREA),(0,0),2.6,sigmaY=5); rr_=cv2.resize(rr_,(W,H),interpolation=cv2.INTER_LINEAR).astype(np.float32); m=np.clip(1-(YY-y0)/430,0,1)**1.6*(YY>y0+3)*.42*P(q,.4,.6,LIN)*(1-min(1,col*1.7)); out[...,:3]=np.clip(out[...,:3]+rr_*m[...,None],0,255).astype(np.uint8); s,cv=on(out)
    cp=(lambda c:capt(c,CAPC,t,ch-74,50,ON,None,'#FFFFFF',1,maxw=cw-110,cx=cw/2,pill=True)) if q>.55 and col<.05 else (lambda c:c.drawRect(skia.Rect.MakeWH(cw,ch),fill('#F3C4FF',min(1,col**1.5*1.15)))) if col>0 else None
    if col<1:
        card(cv,fr,k,cx,cy,cw,max(5,ch),z,fx,fy,r,rx,ry,0,1,P(q,.05,.5)*1.0,cap=cp)
    return out
# ------------------------------------------------------------------ 4 the pulse: flat, then it beats again and strikes out "the end"
def beat(u,h=1.0):
    """one heartbeat over u 0..1 (P, QRS, T waves)"""
    g=lambda c,s_,a:a*np.exp(-((u-c)/s_)**2); return h*(g(.20,.045,.12)-g(.335,.016,.16)+g(.375,.017,1.0)-g(.415,.018,.34)+g(.62,.065,.22))
LY=980
def pulse_scene(t):
    B=room(t,LY,1.0,cx=540,seed=12); L,s,cv=lsurf(); xs=np.linspace(-30,1110,760); al=w('uma'); y=np.zeros_like(xs)
    hd=mix(-120,1320,clamp((t-al+.12)/1.55)) ; v=np.zeros_like(xs)
    for c0,h_ in ((300,.55),(735,1.0)): v+=beat((xs-(c0-190))/420.,h_)*((xs>c0-190)&(xs<c0+230))
    amp=np.where(xs<hd,1,0)*np.clip((hd-xs)/70,0,1); dc=1-.0*P(t,28.2,1.2); y=v*amp*225*dc; pr=1+.06*math.sin(t*9)
    base=P(t,25.0,.5); p=np.c_[xs,LY-y]; path=poly(p.tolist()); gd=lin((0,0),(W,0),['#7A4BFF','#E05CFF','#FFB35A','#FF6FC0','#7A4BFF'],[0,.30,.62,.82,1])
    cv.drawPath(path,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=9,StrokeJoin=skia.Paint.kRound_Join,Shader=gd)); cv.drawPath(path,stroke('#FFFFFF',3.6,.95))
    dx=mix(-40,1130,clamp((t-25.2)/2.45)) if t<al-.12 else hd
    if -30<dx<1100: orb(cv,dx,LY-float(np.interp(dx-8,xs,y)),12,AMB,1)
    R=np.zeros_like(L); hh=min(LY,H-LY); R[LY:LY+hh]=L[LY-hh:LY][::-1]; out=comp(B,L,R,LY,.34,8,(.24,.25,.30),560); s,cv=on(out)
    # strike through "dhammaad"
    big(cv,'dib u dhaca',540,LY-300,t,w('dib',25.9)-.05,138,'#FFFFFF','c'); lab(cv,'sidiisa uma ahan',540,LY+250,t,w('sidiisa')-.03,54,'#E9D6FF','c'); ts=w('dhammaad')
    st=P(t,ts+.20,.56,INOUT); dm=1-.66*P(t,ts+.42,.55,SOFT); y2=LY+420; ww=tw('dhammaad',UB,128,-.02)
    if t>ts-.1:
        layer(cv,dm); big(cv,'dhammaad',540,y2,t,ts-.05,128,'#FFFFFF','c',step=.02,d=.6); cv.restore()
        if st>0:
            x0,x1=540-ww/2-34,540+ww/2+34; u=np.linspace(0,1,260); yy=y2-44-beat((u-.30)/.46,.62)*150*((u>.30)&(u<.76)); q=trim(poly(np.c_[mix(x0,x1,u),yy].tolist()),0,st); cv.drawPath(q,stroke('#FF6A3A',30,.5,MaskFilter=blurmask(16),BlendMode=skia.BlendMode.kPlus)); cv.drawPath(q,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=10,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join,Shader=lin((x0,0),(x1,0),['#E05CFF','#FF8A4A','#FFC67A']))); cv.drawPath(q,stroke('#FFFFFF',3.4,.9))
    return out
# ------------------------------------------------------------------ 5 stages of life: the same person, step after step
import figs
ST=[('ilmo',.74,29.50),('carruur',1.00,30.10),('dhallin',1.32,30.85),('qof',1.48,31.48),('oday',1.36,32.08)]
SX,SY,SZ=.80,.82,.34
def lamp_path(): 
    p=skia.Path(); p.moveTo(-.055,.20); p.cubicTo(-.075,.10,-.235,.075,-.245,.005); p.cubicTo(-.250,-.045,-.115,-.075,-.075,-.150); p.cubicTo(-.060,-.180,-.030,-.190,0,-.190); p.cubicTo(.030,-.190,.060,-.180,.075,-.150); p.cubicTo(.115,-.075,.250,-.045,.245,.005); p.cubicTo(.235,.075,.075,.10,.055,.20); p.close(); return p
def steps_scene(t):
    k=P(t,28.95,3.9,bez(.35,.0,.25,1)); cam=Cam((mix(-1.30,.32,k),mix(1.05,2.60,k),mix(-3.1,-7.9,k)),(mix(-1.40,-.02,k),mix(.95,2.18,k),mix(1.6,2.6,k)),mix(50,49,k),cy=mix(1040,1040,k)); B=room(t,mix(1180,1120,k),.95,cx=mix(420,640,k),seed=15,soft=420.); L,s,cv=lsurf(); late=[]
    for i,(n,h,ta) in enumerate(ST):
        on_=P(t,ta-.55,1.0,ENTER); li=P(t,ta-.05,.85,SOFT); x,y,z=-1.62+i*SX,.16+i*SY,1.5+i*SZ; y0=y; y-=(1-on_)*.5
        if on_<=0: continue
        hw,hd,hh=.43,.40,.10; c=np.array([[x+sx*hw,y+sy,z+sz*hd] for sx in (-1,1) for sy in (0,-hh) for sz in (-1,1)]); p,zz=cam(c); g=lambda a:tuple(map(float,p[a])); top=poly([g(0),g(1),g(5),g(4)],True); fr=poly([g(0),g(4),g(6),g(2)],True)
        q,zl=cam(np.array([[x+.02,y0+h+.62,z],[x+.02,y0+h+6,z],[x,y,z]])); LX,LY_=map(float,q[0]); kl=cam.k/float(zl[0]); fl=on_*li*(.965+.035*math.sin(t*5.1+i*2)); gx,gy=map(float,q[2]); rx=.40*cam.k/float(zl[2]); ry=rx*.30
        # cable, lamp, cone of light, pool of light
        y9=LY_-.19*kl; pc=stroke('#FFFFFF',2.4); pc.setShader(lin((0,y9),(0,y9-330),[('#8A5AA8',.85*on_),('#5A3A78',0)])); cv.drawLine(LX,y9,LX,y9-330,pc)
        cn=poly([(LX-.10*kl,LY_+.10*kl),(LX+.10*kl,LY_+.10*kl),(gx+rx,gy+4),(gx-rx,gy+4)],True); cv.drawPath(cn,skia.Paint(AntiAlias=True,Shader=lin((0,LY_),(0,gy),[('#FFC98A',.50*fl),('#FF9A5A',.20*fl),('#FF7A3A',.10*fl)],[0,.5,1]),MaskFilter=blurmask(12)))
        cv.save(); cv.clipPath(top,True); cv.drawPath(top,skia.Paint(Shader=lin(g(0),g(5),[cmix('#160A2A','#3A1A70',li).toColor(),cmix('#100620','#1E0C40',li).toColor()]))); m=skia.Matrix(); m.setScale(1,ry/rx,gx,gy); cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=rad((gx,gy),rx*1.15,[('#FFD9A0',.85*fl),('#FF9A5A',.35*fl),('#FF7A3A',0)],[0,.5,1],m=m))); cv.restore()
        cv.drawPath(fr,skia.Paint(AntiAlias=True,Shader=lin(g(0),g(2),[cmix('#24104A','#6A30D8',li).toColor(),cmix('#0C0416','#1A0A36',li).toColor()]))); ec=cmix('#6A3BFF','#FFC98A',li*.8); cv.drawLine(*g(0),*g(4),stroke(ec,3.4,on_)); cv.drawPath(top,stroke(ec,1.6,.55*on_)); cv.drawPath(fr,stroke('#7A4BFF',1.6,.6*on_))
        cv.save(); cv.translate(LX,LY_); cv.scale(kl,-kl); lp=lamp_path(); m2=skia.Matrix(); m2.setScale(1,-1); lp.transform(m2); cv.drawPath(lp,skia.Paint(AntiAlias=True,Shader=lin((0,.19),(0,-.2),[cmix('#1E1230','#FFF4DC',li).toColor(),cmix('#140A22','#FFC27A',li).toColor(),cmix('#0E0618','#E8813A',li).toColor()]))); cv.drawPath(lp,stroke(cmix('#6A4A90','#FFE8C4',li),1.6/kl,.8*on_)); cv.restore()
        if fl>.02: cv.drawCircle(LX,LY_,.95*kl,skia.Paint(Shader=rad((LX,LY_),.95*kl,[('#FFB35A',.55*fl),('#FF8A3A',.16*fl),('#FF7A3A',0)],[0,.35,1]),BlendMode=skia.BlendMode.kPlus))
        f_,zf=cam(np.array([[x-.02,y+.004,z]])); late.append((n,h*cam.k/float(zf[0]),float(f_[0,0]),float(f_[0,1]),on_,li))
    out=comp(B,L,None,None,amt=(.12,.16,.24)); s,cv=on(out)
    for n,sc,X,Y,on_,li in late:
        pa=figs.fig(n); cv.save(); cv.translate(X,Y); cv.scale(sc,-sc); layer(cv,on_)
        cv.drawPath(pa,skia.Paint(AntiAlias=True,Shader=lin((0,1),(0,0),[cmix('#1C0E36','#4A2358',li).toColor(),cmix('#120722','#1E0C36',li).toColor()]))); cv.save(); cv.clipPath(pa,True)
        for dx,dy,cc,al,bl in ((-.020,-.030,'#FF9A5A',.75,.012),(-.009,-.014,'#FFE9C6',1.0,.0035)):   # light falls from the lamp: a warm rim along the top and right edges
            q=skia.Path(pa); m=skia.Matrix(); m.setTranslate(dx,dy); q.transform(m); r_=skia.Path(); r_.addRect(skia.Rect.MakeLTRB(-1,-1,1,2)); inv=skia.Op(figs._sc(r_,2000),figs._sc(q,2000),skia.PathOp.kDifference_PathOp); cv.drawPath(figs._sc(inv,1/2000),fill(cc,al*li,MaskFilter=blurmask(bl)))
        cv.restore(); cv.drawPath(pa,stroke('#8A5BFF',1.6/sc,.75*(1-li))); cv.restore(); cv.restore()
    th=w('heerar'); big(cv,'heerar',84,304,t,th-.05,150,'#FFFFFF'); big(cv,'kala duwan',84,428,t,w('kala',32.5)-.03,92,paint=lambda a_:fill('#FFC27A',a_)); lab(cv,'nolosha',88,150,t,w('nolosha')-.03,46,'#E3CCFF'); return out
# ------------------------------------------------------------------ 6 a wall of videos that all say the same thing; his own, live, in the middle
TWD,THD=432,768
def person_sil(kind):
    """head and shoulders with soft lines: 0 man, 1 woman with a scarf, 2 young man with a cap"""
    if kind==1: return figs.uni([spline([(216,172),(286,196),(312,270),(306,356),(322,440),(384,530),(414,660),(420,790),(12,790),(18,660),(48,530),(110,440),(126,356),(120,270),(146,196)],True)])
    ps=[figs.ell(216,296,66,86),spline([(178,350),(182,420),(150,462),(84,492),(44,560),(24,680),(20,790),(412,790),(408,680),(388,560),(348,492),(282,462),(250,420),(254,350)],True)]
    if kind==2: q=skia.Path(); q.addRoundRect(skia.Rect.MakeLTRB(148,204,284,276),46,46); q2=skia.Path(); q2.addRoundRect(skia.Rect.MakeLTRB(236,250,318,270),10,10); ps+=[q,q2]
    else: ps+=[figs.ell(216,250,70,56)]
    return figs.uni(ps)
def pl_(*pts): return poly([tuple(map(float,p)) for p in pts],True)
def tile(n):
    """one stylised year-end video, drawn once"""
    k=('tile',n)
    if k in _S: return _S[k]
    a,s,cv=surf(TWD,THD); r=np.random.RandomState(n+3); G=[('!#5E2016','!#8E4128','!#1A0A08'),('!#F2C296','!#C27A4A','!#4A2114'),('!#3B363D','!#5B545D','!#19161B'),('!#7A3320','!#B9653D','!#260E08'),('!#1E100E','!#4A281E','!#0D0706'),('!#E8D2C3','!#B3937F','!#4A3329'),('!#200A09','!#571B14','!#0C0403'),('!#5A281A','!#DE9A64','!#1B0B08')][n%8]
    cv.drawRect(skia.Rect.MakeWH(TWD,THD),skia.Paint(Shader=lin((0,0),(TWD*.6,THD),[G[0],G[1],G[2]],[0,.42,1]))); d=n%8
    if d in (0,1,5):
        kd={0:0,1:1,5:2}[d]; cv.drawCircle(216,300,230,skia.Paint(Shader=rad((216,300),230,[('#FFFFFF',.34),('#FFFFFF',0)]))); p=person_sil(kd); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((60,200),(380,700),['#2A0F50','#12061F']))); cv.save(); cv.clipPath(p,True); cv.drawPath(p,stroke('#FFD9A8',12,.55,MaskFilter=blurmask(6))); cv.restore()
        if kd==1: cv.drawOval(skia.Rect.MakeLTRB(160,226,272,382),fill('#6B3550'))
    elif d==2:   # clock close to midnight
        cv.drawCircle(216,300,140,stroke('#FFFFFF',10,.95)); [cv.drawLine(216+122*math.sin(i*math.pi/6),300-122*math.cos(i*math.pi/6),216+(104 if i%3 else 92)*math.sin(i*math.pi/6),300-(104 if i%3 else 92)*math.cos(i*math.pi/6),stroke('#FFFFFF',7,.9)) for i in range(12)]; cv.drawLine(216,300,216-22,300-62,stroke('#FFB35A',14)); cv.drawLine(216,300,216-14,300-98,stroke('#FFFFFF',9)); cv.drawCircle(216,300,12,fill('#FFB35A'))
    elif d==3:   # last page of the calendar
        cv.drawRRect(rr(76,170,280,280,30),fill('#FFFFFF',.96)); cv.drawRRect(rr(76,170,280,78,30),fill('#6C3BFF')); cv.drawRect(skia.Rect.MakeXYWH(76,216,280,32),fill('#6C3BFF')); text(cv,'Diseembar',UB,34,216,222,fill('#FFFFFF'),'c')
        for i in range(31): x,y=106+(i%7)*36.6,284+(i//7)*36; (cv.drawCircle(x,y,11,fill('#D8CCF2')) if i<21 else cv.drawCircle(x,y,12,fill('#FF7A3A')))
    elif d==4:   # hourglass
        for sg in (1,-1): p=skia.Path(); p.moveTo(126,300-sg*140); p.cubicTo(130,300-sg*60,196,300-sg*30,208,300); p.lineTo(224,300); p.cubicTo(236,300-sg*30,302,300-sg*60,306,300-sg*140); p.close(); cv.drawPath(p,fill('#FFFFFF',.10)); cv.drawPath(p,stroke('#FFFFFF',7,.9))
        for y in (156,444): cv.drawLine(108,y,324,y,stroke('#FFFFFF',14,.95))
        p=skia.Path(); p.moveTo(150,430); p.quadTo(216,330,282,430); p.close(); cv.drawPath(p,fill('#FFB35A')); cv.drawLine(216,300,216,372,stroke('#FFB35A',5)); p=skia.Path(); p.moveTo(184,262); p.lineTo(248,262); p.lineTo(220,296); p.lineTo(212,296); p.close(); cv.drawPath(p,fill('#FFB35A'))
    elif d==6:   # fireworks
        for cx,cy,R,c in ((150,230,120,'#FFFFFF'),(300,340,96,'#FFB35A'),(210,470,70,'#FF7AD8')):
            for i in range(22): an=i*2*math.pi/22+r.rand()*.1; q=R*(.7+.3*r.rand()); cv.drawLine(cx+q*.35*math.cos(an),cy+q*.35*math.sin(an),cx+q*math.cos(an),cy+q*math.sin(an),stroke(c,4.5,.92)); cv.drawCircle(cx+q*1.08*math.cos(an),cy+q*1.08*math.sin(an),4,fill(c))
    else:        # road into the next year
        p=pl_((190,250),(242,250),(420,768),(12,768)); cv.drawPath(p,fill('#1A0830',.85)); [cv.drawPath(pl_((216-3-q*7,270+q*q*90),(216+3+q*7,270+q*q*90),(216+5+q*10,300+q*q*110),(216-5-q*10,300+q*q*110)),fill('#FFFFFF',.9)) for q in (0,.9,1.6,2.1)]; cv.drawCircle(216,240,92,skia.Paint(AntiAlias=True,Shader=rad((216,240),92,['#FFF1DA','#FFB35A','#FF7A3A'],[0,.6,1])))
    cv.drawRect(skia.Rect.MakeWH(TWD,THD),skia.Paint(Shader=lin((0,430),(0,THD),[('#0A0512',0),('#0A0512',.80)])))
    x=388   # like, comment, share
    p=skia.Path(); p.moveTo(x,486); p.cubicTo(x-34,460,x-16,434,x,452); p.cubicTo(x+16,434,x+34,460,x,486); cv.drawPath(p,fill('#FFFFFF',.95)); cv.drawRRect(rr(x-19,510,38,30,12),fill('#FFFFFF',.95)); cv.drawPath(pl_((x-9,536),(x+3,536),(x-9,551)),fill('#FFFFFF',.95)); cv.drawPath(pl_((x-18,594),(x+20,574),(x+4,606),(x,594)),fill('#FFFFFF',.95)); _S[k]=img(a.copy()); return _S[k]
def quad(cam,x,y,z,w_,h_,ry=0.):
    c,s_=math.cos(ry),math.sin(ry); q=np.array([[x-c*w_/2,y+h_/2,z-s_*w_/2],[x+c*w_/2,y+h_/2,z+s_*w_/2],[x+c*w_/2,y-h_/2,z+s_*w_/2],[x-c*w_/2,y-h_/2,z-s_*w_/2]]); p,zz=cam(q); return p,float(zz.mean())
def qmat(p,w_,h_):
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[w_,0],[w_,h_],[0,h_]]),np.float32(p)); return skia.Matrix.MakeAll(*[float(v) for v in M.flatten()])
def wall_scene(t,f,k=1.0,ex=0.0):
    """k 0..1: his full frame shrinks into the middle tile; ex: the wall goes dark"""
    lf=t-39.4; B=room(t,960,.75*(1-ex),cx=540,seed=21); a=bgra(np.clip(B,0,255).astype(np.uint8)); s,cv=on(a); RR=4.6; an=mix(-.10,.12,P(t,39.4,7.6,DRIFT)); cam=Cam((mix(-.35,.30,P(t,39.4,7.6,DRIFT)),mix(.18,-.05,P(t,39.4,7.6,DRIFT)),mix(.85,-1.30,P(t,39.9,6.8,bez(.35,0,.35,1)))),(0,0,RR-.4),52); say=P(t,w('sanadkii',45.3)-.15,.7,SOFT); it=[]
    for c in range(-3,4):
        for r in range(-3,4):
            th=c*.268; off=((lf*.10*(1 if c%2 else -1)) if c else 0.); y=(r+(.5 if c%2 else 0))*1.98+off; x,z=RR*math.sin(th),RR*math.cos(th)
            if c==0 and r==0: continue
            it.append((x,y,z,-th*1.0,(c*3+r*2)%8,abs(c)+abs(r)*.7,(c*7+r*3)))
    it.sort(key=lambda q:-math.hypot(q[0],q[2])); wd=['sanadkii','wuu sii','dhammaanayaa']; tw_=[w('sanadkii',45.3),w('wuu',45.7),w('dhammaanayaa')]
    for x,y,z,ry,n,ds,sd in it:
        p,zz=quad(cam,x,y,z,1.09,1.94,ry); 
        if p[:,0].max()<-20 or p[:,0].min()>W+20 or p[:,1].max()<-20 or p[:,1].min()>H+20: continue
        o=P(t,39.35+ds*.16,1.1,SOFT); 
        if o<=0: continue
        al=o*mix(.50,.92,say)*(1-ex*.9); cv.save(); cv.concat(qmat(p,TWD,THD)); R_=rr(0,0,TWD,THD,34); cv.drawRRect(R_,fill('#000000',.5*o,MaskFilter=blurmask(24))); layer(cv,al); cv.clipRRect(R_,True); cv.drawImage(tile(n),0,0,LIN_S)
        pg=((lf*.09+sd*.137)%1); cv.drawRRect(rr(30,730,TWD-60,7,3.5),fill('#FFFFFF',.35)); cv.drawRRect(rr(30,730,max(8,(TWD-60)*pg),7,3.5),fill('#FFFFFF',.95))
        for i,(q,t0) in enumerate(zip(wd,tw_)):
            kk=P(t,t0-.05+ds*.03,.45,OUT)
            if kk>0: sz=50 if i<2 else 36; yb=606+i*50; (i==2) and cv.drawRRect(rr(30,yb-36,(tw(q,UB,sz,-.02)+28)*kk,50,14),fill('!#8A3A20',kk)); text(cv,q,UB,sz,42 if i==2 else 32,yb+(1-kk)*14,fill('#FFFFFF',kk),'l',-.02)
        cv.restore(); cv.drawRRect(R_,stroke('#C9A6FF',2.5,.35*al)); cv.restore()
    # his tile
    p,zz=quad(cam,0,0,RR,1.09,1.94); full_=np.float32([[0,0],[W,0],[W,H],[0,H]]); q=full_*(1-k)+p*k; z_=mix(1.0,1.50,k); fr=footage('b',T,f); cv.save(); cv.concat(qmat(q,W,H)); r=mix(0,84,min(1,k*2)); R_=rr(0,0,W,H,r)
    if k>0: cv.drawRRect(R_,fill('#B04BFF',.75*k*(1-ex),MaskFilter=blurmask(70))); cv.drawRRect(R_,fill('#05020A',.8*k*(1-ex),MaskFilter=blurmask(26)))
    layer(cv,1-ex); cv.save(); cv.clipRRect(R_,True); cv.translate(W/2,H/2); cv.scale(z_,z_); cv.translate(-mix(540,572,k),-mix(960,1130,k)); cv.drawImage(img(fr),0,0,CUB); cv.restore(); cv.save(); cv.clipRRect(R_,True); cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Alphaf=k,Shader=lin((0,1180),(0,H),[('#0A0512',0),('#0A0512',.80)])))
    if k>.6:
        kk=P(k,.6,.4,LIN); capt(cv,CAPV,t,1560,96,ON,None,'#FFFFFF',1,maxw=900,cx=W/2,pill=True,alpha=kk)
        for i,(w1,t0) in enumerate(zip(wd,tw_)):
            q1=P(t,t0-.05,.45,OUT)
            if q1>0: sz=122 if i<2 else 94; yb=1500+i*126; (i==2) and cv.drawRRect(rr(64,yb-92,(tw(w1,UB,sz,-.02)+68)*q1,126,34),skia.Paint(AntiAlias=True,Alphaf=q1,Shader=lin((64,0),(980,0),list(PILL['g'])))); text(cv,w1,UB,sz,98 if i==2 else 72,yb+(1-q1)*34,fill(PILL['txt'] if i==2 else '#FFFFFF',q1),'l',-.02)
        cv.drawRRect(rr(70,1812,W-140,16,8),fill('#FFFFFF',.35*kk)); cv.drawRRect(rr(70,1812,(W-140)*clamp((t-39.4)/8.2),16,8),fill('#FFB35A',kk))
    cv.restore(); cv.restore(); k>0 and cv.drawRRect(R_,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=13,Alphaf=k*(1-ex),Shader=lin((0,0),(W,H),['#7A4BFF','#E05CFF','#FFB35A']))); cv.restore()
    return a
# ------------------------------------------------------------------ 7 plans shoot up from January, then lose their light
def threads_scene(t):
    lf=t-46.9; cam=Cam((mix(-.5,.5,P(t,46.9,6.5,DRIFT)),mix(1.5,2.3,P(t,46.9,6.5,DRIFT)),mix(-7.4,-8.6,P(t,46.9,6.0,DRIFT))),(0,mix(2.2,1.75,P(t,50.3,2.5,SOFT)),2),54,cy=1010); hor=cam.horizon(); fa=P(t,w('inaysan',50.5)-.15,2.5,bez(.45,.0,.35,1)); fd=P(t,w('niyad')-.2,1.0,SOFT)
    B=room(t,1240,1.05*(1-.62*fd),cx=540,seed=27,soft=300.); L,s,cv=lsurf(); R,s2,c2=lsurf()
    if 'th' not in _S:
        r=np.random.RandomState(6); _S['th']=[(r.rand()*2*math.pi,.45+2.05*r.rand()**.7,2.3+2.9*r.rand(),r.rand()*.9,r.rand(),r.rand()) for _ in range(58)]
    u=np.linspace(0,1,34)
    for i,(ph,rad_,h,d,c,q) in enumerate(_S['th']):
        g=P(t,w('waxyaabihii')-.25+d*1.15,1.9,OUT); 
        if g<=0: continue
        fl=clamp((fa-.30*q)/(1-.30*q)); fl=fl*fl*(3-2*fl); v=u*g; sway=.05*math.sin(t*1.3+i)*(1-fl); r_=rad_*(v**1.7)*(1+.55*fl); hh=h*(1-(1-v)**1.9)*(1-fl*(.30+.70*v**1.2)); hh=np.maximum(hh-fl*v**3*.4*h,.015+.0*v); x=np.cos(ph)*r_+sway*v; zz=2+np.sin(ph)*r_*.9
        al=(1-.80*fl)*(1-.55*fd); col=cmix('#FFB35A','#E05CFF',c) if c>.35 else cmix('#7A4BFF','#E05CFF',c*2.8); col=cmix('#000000','#000000',0) if False else col
        for cv_,sg in ((cv,1),(c2,-1)):
            p,z=cam(np.stack([x,sg*hh,zz],-1)); wd=np.linspace(1.0,.35,len(u))*.030*cam.k/z; pa=ribbon(p,wd); cv_.drawPath(pa,skia.Paint(Color4f=skia.Color4f(col.fR,col.fG,col.fB,float(al*.62)),AntiAlias=True))
        p,z=cam(np.array([[x[-1],hh[-1],zz[-1]]])); tw_=.82+.18*math.sin(t*3+i*2.1); rr_=(.055+.035*q)*cam.k/float(z[0]); lt=(1-fl)**1.2*(1-.6*fd); X,Y=map(float,p[0])
        cv.drawCircle(X,Y,rr_,fill('#FFF1DA',max(.10,lt)*tw_)); lt>.05 and cv.drawCircle(X,Y,rr_*3.2,skia.Paint(Shader=rad((X,Y),rr_*3.2,[('#FFB35A',.55*lt),('#FFB35A',0)]),BlendMode=skia.BlendMode.kPlus))
    p,z=cam(np.array([[0,0,2.]])); X,Y=map(float,p[0]); o=P(t,46.95,.8); 
    for q in range(3): cv.drawOval(skia.Rect.MakeXYWH(X-70-q*46,Y-15-q*10,140+q*92,30+q*20),stroke('#FFB35A',3-q*.7,(.9-.27*q)*o*(1-.7*fd)))
    cv.drawCircle(X,Y,130,skia.Paint(Shader=rad((X,Y),130,[('#FFB35A',.7*o*(1-.75*fd)),('#FFB35A',0)]),BlendMode=skia.BlendMode.kPlus))
    out=comp(B,L,R,Y,.30,8,(.18,.21,.24),520); s,cv=on(out)
    o2=(w('inaysan',50.5)+.35,.6); lab(cv,'bilowgii sanadkii',540,Y+118,t,w('bilowgii')-.04,58,'#FFE0B8','c',(w('niyad')-.3,.5)); big(cv,'waxyaabihii',84,250,t,w('waxyaabihii')-.03,96,out=o2); big(cv,'badan',84,372,t,w('badan')-.03,124,out=o2,paint=lambda a_:skia.Paint(AntiAlias=True,Shader=lin((0,0),(900,0),[(AMB,a_),('#FF7AD8',a_)])))
    big(cv,'niyad jab',540,820,t,w('niyad')-.05,166,'#E9DDF7','c'); return out
# ------------------------------------------------------------------ the edit
def full(f): return bgra(footage('b',T,f)).copy()
def caps_full(cv,t,al=1.0): capt(cv,CAPS,t,1690,62,ON,None,'#FFFFFF',1,pill=True,alpha=al)
def frame(f):
    t=f/FPS
    if t<3.36: a=full(f); s,cv=on(a); caps_full(cv,t); return a
    if t<4.45:   # the lights of the year grow over him while his picture goes dark
        k=P(t,3.36,1.05,SOFT); fr=full(f); s,cv=on(fr); caps_full(cv,t,1-P(t,3.40,.4,LIN)); g=ring_scene(t); m=np.clip((YY-mix(H+300,-520,k))/420+.5,0,1); x=cv2.convertScaleAbs(fr[...,:3],alpha=1-.55*k); return bgra(blend(x,g,m*m*(3-2*m)))
    if t<6.98: return ring_scene(t)
    if t<7.95: k=P(t,6.98,.95,SOFT); b=field_scene(t,f); sh=int(520*(1-k)); b=np.vstack([np.repeat(b[:1],sh,0),b[:H-sh]]) if sh>0 else b; m=np.clip((YY-mix(H+60,-500,k))/440,0,1); return bgra(blend(blurdis(ring_scene(t),b,0,10,.2) if k<=0 else cv2.convertScaleAbs(ring_scene(t)[...,:3],alpha=1-.5*k),b,m*m*(3-2*m)))
    def fld(e=0.):
        a=field_scene(t,f,e); s,cv=on(a); cv.drawRect(skia.Rect.MakeLTRB(0,1600,W,H),skia.Paint(Alphaf=1-min(1,e*3),Shader=lin((0,1600),(0,H),[('#000000',0),('#000000',.62)]))); capt(cv,CAPF,t,1812,56,ON,None,'#FFFFFF',1,pill=True,alpha=1-min(1,e*4)); return a
    if t<16.38: return fld()
    if t<17.66: k=P(t,16.38,1.26,DRIFT); a=fld(k); s,cv=on(a); caps_full(cv,t,P(k,.42,.22,LIN)); return a
    if t<20.52: a=full(f); s,cv=on(a); caps_full(cv,t); return a
    if t<24.96: k=P(t,20.52,1.38,DRIFT); a=screen_scene(t,f,k); s,cv=on(a); k<.4 and caps_full(cv,t,1-P(k,0,.25,LIN)); return a
    if t<25.80: c=P(t,24.96,.80,bez(.5,0,.3,1)); a=screen_scene(t,f,1.0,c); return bgra(blend(a,pulse_scene(t),float(P(t,25.42,.36,SOFT))))
    if t<28.93: return pulse_scene(t)
    if t<29.62: return bgra(blurdis(pulse_scene(t),steps_scene(t),float(P(t,28.93,.69,SOFT)),26,.45))
    if t<33.06: return steps_scene(t)
    if t<34.42:  # a warm light passes and he is there
        k=P(t,33.06,1.34,DRIFT); a=steps_scene(t); fr=full(f); s,cv=on(fr); caps_full(cv,t); d=XX*.80+YY*.32; e=mix(-520,2000,k); m=np.clip((e-d)/620+.5,0,1); m=m*m*(3-2*m); c=blend(a,fr,m).astype(np.float32); g=np.exp(-((d-e)/330)**2)*math.sin(math.pi*clamp(k))**1.2; return bgra(np.clip(c+g[...,None]*BG(70,138,235)*.42,0,255).astype(np.uint8))
    if t<39.12: a=full(f); s,cv=on(a); caps_full(cv,t); return a
    if t<46.92: k=P(t,39.12,1.35,INOUT); a=wall_scene(t,f,k); s,cv=on(a); k<.3 and caps_full(cv,t,1-P(k,0,.2,LIN)); return a
    if t<47.72: k=P(t,46.92,.78,SOFT); return bgra(blurdis(wall_scene(t,f,1.0,k),threads_scene(t),float(k),26,.5))
    if t<52.98: return threads_scene(t)
    if t<54.10:  # his lamps come on first, then the room
        k=P(t,52.98,1.1,DRIFT); fr=full(f); lu=cv2.GaussianBlur(fr[...,:3].max(2).astype(np.float32)/255,(0,0),3); lu=np.clip(lu*1.15,0,1); m=np.clip((k*1.95-(1-lu))/.80,0,1); s,cv=on(fr); caps_full(cv,t,P(k,.25,.4,LIN)); a=cv2.convertScaleAbs(threads_scene(t)[...,:3],alpha=1-.85*P(k,0,.6)); return bgra(blend(a,fr,np.maximum(m,P(k,.72,.28)).astype(np.float32)))
    a=full(f); s,cv=on(a); caps_full(cv,t); return a
def is_full(f):
    t=f/FPS; return t<3.36 or 17.66<=t<20.52 or 34.42<=t<39.12 or t>=54.10
