"""Eight worlds. A world is a material: it decides how light, lines, things, people, words and the speaker's picture are drawn.
The scenes only say what is where and when, so the same scene is another picture in every world."""
from .g import *
from . import shapes as Z
FW,FH=1.0,1.0
class World:
    key='base'; name=''; modes=('dark','light'); caps='line'; reveal='soft'; track=-.015; upper=False; rad=30
    pairs=[('familjen-grotesk-700','familjen-grotesk-500',None)]
    def __init__(s,P,seed=0,pair=None):
        s.P=P; s.seed=seed; s.r=np.random.RandomState(seed*31+7); s.dk=P.mode=='dark'; p=s.pairs[(seed//3 if pair is None else pair)%len(s.pairs)]; s.big,s.small,s.alt=p[:3]; s.flip=1 if s.r.rand()<.5 else -1; s.pl=[]; s.L=None; s.face=None; s.camera(); s.z=1.; s._in=False; s.init()
    def init(s): pass
    # -- a slow camera over the things (words stay where they are)
    def camera(s,z=1.,dx=0.,dy=0.,cx=0.,cy=0.): s.cam=(z,dx,dy,cx,cy)
    def eye(s,x,y,dim=0.): z,dx,dy,cx,cy=s.cam; f=1-.62*dim; q=1+(z-1)*f; return (x-cx)*q+cx+dx*f,(y-cy)*q+cy+dy*f,q
    def campath(s,p):
        z,dx,dy,cx,cy=s.cam
        if (z,dx,dy)==(1.,0.,0.): return p
        return xform(p,z,z,cx*(1-z)+dx,cy*(1-z)+dy)
    # -- time
    def pulse(s,t,d=2.4):
        """light answers the words that matter"""
        return sum(a*math.exp(-(t-t0)*d)*smooth((t-t0)/.22) for t0,a in s.pl if t0<=t<t0+3)
    def start(s,t): s.t=t; s.a=bgra(u8(s.ground(t))); s.s,s.cv=on(s.a); s.L=None
    def light(s):
        if s.L is None: s.L=fbuf()
        return s.L
    def col(s,h): return bgr(h) if s.dk else 255-bgr(h)
    def flush(s):
        if s.L is None: return
        s.s.flushAndSubmit(); x=s.a[...,:3].astype(np.float32); x=film(x+s.L+bloom(s.L)) if s.dk else np.clip(x-s.L,0,255); s.a=bgra(u8(x)); s.s,s.cv=on(s.a); s.L=None
    air=0.
    def front(s,t):
        """soft specks close to the lens, drifting"""
        if s.air<=0: return
        if not hasattr(s,'_fr'): q=np.random.RandomState(s.seed+77); n=int(15*G.ax*G.ay); s._fr=(q.rand(n,2)*[1.2,1.2]-.1,q.rand(n),q.rand(n)*6.3)
        p,z,h=s._fr; x=((p[:,0]+t*(.004+.010*z)*(1 if s.flip>0 else -1)+.1)%1.2-.1)*G.W/4; y=((p[:,1]-t*(.006+.012*z)+.1)%1.2-.1)*G.H/4; L=np.zeros((G.qh,G.qw,3),np.float32); dots(L,np.c_[x,y],(2.5+13*z**2)*G.S,s.air*.72*(1.12-z)*(.6+.4*np.sin(t*.7+h)),bgr(s.P.mu if s.dk else '#FFFFFF')); s.flush(); s.s.flushAndSubmit(); s.a=bgra(cv2.add(s.a[...,:3],u8(up(cv2.GaussianBlur(L,(0,0),2.6*G.S))))); s.s,s.cv=on(s.a)
    def done(s): s.flush(); s.s.flushAndSubmit(); return s.a[...,:3]
    def put(s,rgba,x,y,al=1.0,mode=None):
        """a premultiplied BGRA picture at x,y (subpixel), in the scale of the camera"""
        p=skia.Paint(Alphaf=float(clamp(al)))
        if mode: p.setBlendMode(mode)
        s.cv.save(); s.cv.translate(float(x),float(y)); s.cv.scale(s.z,s.z); s.cv.drawImage(img(rgba),0,0,BIL if s.z<=1 else CUB,p); s.cv.restore()
    # -- ground helpers (quarter size)
    def glow(s,t,lx,ly,sx,sy,amp,lo,nz,seed=3,sc=3): n=noise(seed+s.seed%50,t,sc); return amp*np.exp(-((G.qx-lx)/sx)**2-((G.qy-ly)/sy)**2)+(n-.5)*nz+lo
    def paint(s,v,lut=None,sig=3): return up(cv2.GaussianBlur(s.P.map(v,lut),(0,0),sig))
    def ground(s,t): return s.paint(s.glow(t,.4,.4,.6,.6,.5,.05,.12))
    # -- things
    def shape(s,sh,cx,cy,px,k,tone='main',dim=0.,out=0.,z=0): raise NotImplementedError
    def line(s,pts,k,w=5.,tone='main',a=1.0,k0=0.): 
        """a way, an edge, a curve: drawn from its start"""
        p=poly(pts) if not isinstance(pts,skia.Path) else pts; s._glowline(p if s._in else s.campath(p),k0,k,w,tone,a)
    def deep(s,dim): return s.P.at(clamp((.10+.34*dim)*(.7+.6*s.P.key))) if s.dk else s.P.at(clamp(.12+.62*dim))
    def stage(s,cx,cy,r,k,out=0.): pass
    def shine(s,cx,cy,r,a):
        s.flush(); c=s.P.ac; s.dk and s.cv.drawCircle(cx,cy,r*3.2,skia.Paint(Shader=rad((cx,cy),r*3.2,[(c,.42*a),(c,.10*a),(c,0)],[.25,.55,1]),BlendMode=PLUS)); s.cv.drawCircle(cx,cy,r,skia.Paint(AntiAlias=True,Shader=rad((cx-r*.3,cy-r*.35),r*1.5,[(cmix(s.P.ac2,'#FFFFFF',.45 if s.dk else .1),a),(c,a)])))
    def _glowline(s,p,k0,k,w,tone,a=1.0,tip=True):
        if k<=k0 or a<=0: return
        q=trim(p,k0,k); c=s.P.tone(tone); g=c if tone in('acc','bad') else s.P.gl; w=w*G.S
        if s.dk: s.cv.drawPath(q,stroke(g,w*2.8,.45*a,MaskFilter=bmask(w*1.9),BlendMode=PLUS)); s.cv.drawPath(q,stroke(cmix(c,'#FFFFFF',.35 if tone in('acc','bad') else 0),w,a))
        else: s.cv.drawPath(q,stroke(c,w,a))
        if tip and k<1: x,y,_,_=at(p,k); s.dot(x,y,w*3.4,a)
    def dot(s,x,y,r,a=1.0,tone='main'):
        c=s.P.tone(tone)
        if s.dk: s.cv.drawCircle(float(x),float(y),float(r),skia.Paint(AntiAlias=True,Shader=rad((x,y),r,[('#FFFFFF',.95*a),(s.P.gl if tone=='main' else c,.5*a),(s.P.gl if tone=='main' else c,0)],[0,.35,1]),BlendMode=PLUS))
        else: s.cv.drawCircle(float(x),float(y),float(r)*.45,fill(c,a))
    def threads(s,pts,al,wd,tone='main',mixto=None):
        """fine strands: pts n,m,2"""
        n=len(pts); c=np.repeat(s.col(s.P.tone(tone))[None],n,0)
        if mixto: q=np.linspace(0,1,n)[:,None]; c=c*(1-q*.8)+s.col(mixto)*(q*.8)
        silk(s.light(),pts.astype(np.float32),np.asarray(al)*(1. if s.dk else 1.25),wd*G.S,c)
    # -- words
    def shade(s): return (s.P.sh,.55) if s.dk else (s.P.tone('main'),0.)
    def tcol(s,tone): return s.P.tx if tone=='main' else s.P.mu if tone=='dim' else s.P.tone(tone)
    def word(s,txt,x,y,size,t0,align='l',tone='main',out=None,font=None,step=None,d=.85,track=None,maxw=None,rev=None,k=None):
        """display text that arrives letter by letter in the way of this world; out=(t,dur) leaves softly. returns the width"""
        s.flush(); f=font or s.big; tr=s.track if track is None else track
        if s.upper and font is None: txt=txt.upper()
        if maxw: size=fit(txt,f,size,maxw,tr)
        if getattr(s,'log',None) is not None and s.t>t0+.5 and not (out and s.t>out[0]): w_=tw(txt,f,size,tr); x_=x-(w_ if align=='r' else w_/2 if align=='c' else 0); s.log.append((txt,x_,y-size*.74,x_+w_,y+size*.20,size))
        gl,w=glyphs(txt,f,size,x,y,align,tr); n=max(1,len(gl)); st=step if step is not None else min(.034,.62/n); c=s.tcol(tone); sc,sa=s.shade(); r=rev or s.reveal
        for i,g in enumerate(gl):
            q=P(s.t,t0+i*st,d,ENTER) if k is None else clamp(k*1.6-i/n*.6)
            if q<=0: continue
            o=P(s.t,out[0]+i*st*.3,out[1],SOFT) if out else 0.; al=min(1,q*1.3)*(1-o)
            if al<=.004: continue
            gp=gpath(f,g[0])
            if gp is None: continue
            s.cv.save(); dy=0; b=0; z=1.
            if r=='soft': dy=(1-q)*size*.20-o*size*.14; b=((1-q)+o)*size*.075
            elif r=='focus': b=((1-q)+o)*size*.14; z=1+.10*(1-q)
            elif r=='rise': dy=(1-q)*size*.55-o*size*.3; b=((1-q)+o)*size*.05
            elif r=='track': b=((1-q)+o)*size*.04
            gx=g[2]+((i-(n-1)/2)*(1-q)*size*.10 if r=='track' else 0); s.cv.translate(gx,g[3]+dy); s.cv.scale(size/1000*z,size/1000*z)
            if sa>0: s.cv.drawPath(gp,fill(sc,sa*al,MaskFilter=bmask(95)))
            s._letter(gp,c,al,b*1000/size,size,g,tone,q); s.cv.restore()
        return w
    def _letter(s,gp,c,al,b,size,g,tone,q):
        p=fill(c,al)
        if b>4: p.setMaskFilter(bmask(b))
        s.cv.drawPath(gp,p)
    def say(s,txt,x,y,size,t0,align='l',tone='main',out=None,maxw=None,font=None,**k): return s.word(txt,x,y,size,t0,align,tone,out,font or s.small,maxw=maxw,rev=k.pop('rev','soft'),track=k.pop('track',-.005),**k)
    # -- the speaker's live picture in a window of this world
    def place(s,box,k,full=None):
        """rect, zoom and offset of the picture at k (0 = full frame, 1 = in the window)"""
        x,y,w,h=box; fx,fy,fh=s.face or (G.W*.5,G.H*.36,G.H*.22); zf,hi=(.34,.39) if w>.98*G.W else (.46,.44); z=max(w/G.W,h/G.H,min(zf*h/fh,1.15*max(w/G.W,h/G.H)*1.9)); cx,cy=x+w/2,y+h*hi; ox=clamp(cx-fx*z,x+w-G.W*z,x); oy=clamp(cy-fy*z,y+h-G.H*z,y); return (mix(0,x,k),mix(0,y,k),mix(G.W,w,k),mix(G.H,h,k)),mix(1,z,k),mix(0,ox,k),mix(0,oy,k)
    def wpath(s,R,k): x,y,w,h=R; return rrp(x,y,w,h,mix(0,s.rad*G.S,min(1,k*2.2)))
    def window(s,fr,box,k,al=1.0):
        s.flush(); R,z,ox,oy=s.place(box,k); p=s.wpath(R,k); s.under(p,R,k,al); s.cv.save(); s.cv.clipPath(p,True)
        if al<1: s.cv.saveLayerAlpha(None,int(255*al))
        s.cv.translate(ox,oy); s.cv.scale(z,z); s.cv.drawImage(img(fr),0,0,CUB if .98<z else BIL); 
        if al<1: s.cv.restore()
        s.cv.restore(); s.over(p,R,k,al); s.win=R; return R
    def under(s,p,R,k,al): s.cv.drawPath(p,fill(s.P.sh,.5*min(1,k*2)*al,MaskFilter=bmask(34*G.S)))
    def over(s,p,R,k,al): pass
    def panel(s,x,y,w,h,r,a,tone='main',plain=False):
        """a surface to write on"""
        if a<=0: return
        s.flush(); p=rrp(x,y,w,h,r); P_=s.P; k=s.key; acc=tone=='acc'
        if not plain: s.cv.drawPath(p,fill(P_.sh,(.45 if s.dk else .20)*a,MaskFilter=bmask(26*G.S)))
        if k=='galaas':
            s.s.flushAndSubmit(); q=soften(s.a[...,:3],22*G.S); s.cv.save(); s.cv.clipPath(p,True); s.cv.drawImage(img(q),0,0,BIL,skia.Paint(Alphaf=float(a))); s.cv.drawPath(p,fill(P_.ac if acc else '#FFFFFF',(.34 if acc else .13 if s.dk else .42)*a)); s.cv.restore(); s.cv.drawPath(p,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=2*G.S,Shader=lin((x,y),(x+w*.6,y+h),[('#FFFFFF',.8*a),('#FFFFFF',.12*a),('#FFFFFF',.4*a)])))
        elif k=='maalin' and s.dk and plain:      # a raised tile in the same sunlight
            s.cv.save(); s.cv.clipPath(p,skia.ClipOp.kDifference,True); s.cv.drawPath(xform(p,1,1,7*G.S,12*G.S),fill(P_.sh,.60*a,MaskFilter=bmask(15*G.S))); s.cv.restore(); s.cv.drawPath(p,skia.Paint(AntiAlias=True,BlendMode=PLUS,Shader=lin((x,y),(x+w*.55,y+h),[(P_.at(.60),.42*a),(P_.at(.60),.12*a)]))); s.cv.drawPath(p,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=2.2*G.S,Shader=lin((x,y),(x+w,y+h*.8),[('#FFFFFF',.60*a),('#FFFFFF',.06*a),('#FFFFFF',.02*a)])))
        elif k=='maalin' or not s.dk: s.cv.drawPath(p,fill(cmix('#FFFFFF',P_.ac,.30) if acc and not s.dk else P_.ac if acc else P_.at(1.) if not s.dk else cmix(P_.at(.66),P_.tx,.30) if plain else cmix(P_.at(clamp(s.v0[0]+(.30 if plain else .06))) if hasattr(s,'v0') else P_.at(.4),P_.k1,.12 if plain else .30),a)); s.cv.drawPath(p,stroke('#FFFFFF',1.6*G.S,.35*a))
        else: s.cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((0,y),(0,y+h),[(cmix(P_.at(.42),P_.ac,.55) if acc else cmix(P_.at(.34),P_.figt,.5),a),(cmix(P_.at(.24),P_.ac,.32) if acc else cmix(P_.at(.18),P_.k1,.5),a)]))); s.cv.drawPath(p,stroke(P_.ac if acc or k=='nal' else P_.gl,1.8*G.S,.75*a))
    # -- between him full frame and the world, and back
    def cross(s,fr,gr,k,t): return mix8(fr,gr,smooth(k))
    def back(s,fr,gr,k,t): return s.cross(gr,fr,k,t)
class Xariiq(World):
    """a line of light draws everything; dark shapes with a lit edge on a softly lit wall"""
    key='xariiq'; air=0.16; name='Xarriiqda iftiinka'; caps='line'; pairs=[('familjen-grotesk-700','familjen-grotesk-500','pen'),('instrument-sans-700','instrument-sans-500','pen'),('hanken-grotesk-700','hanken-grotesk-500','pen')]; rad=26
    def init(s): s.lx,s.ly=(.34,.42) if s.flip>0 else (.66,.42); s.ph=s.r.rand()*6
    def ground(s,t): k=s.P.key; p=s.pulse(t); v=s.glow(t,s.lx+.02*math.sin(t*.2),s.ly,.62/min(1.25,G.ax),.60/min(1.3,G.ay),(.42+.42*k)*(1+.10*p),.03+.05*k,.14) if s.dk else s.glow(t,s.lx,.36,.85,.70,.62,.36,.16); return s.paint(v)
    def motif(s,a=1.0,y=.5,amp=.10):
        """threads that drift behind the words"""
        n,m=46,110; u=np.linspace(-.05,1.05,m)[None]; i=np.arange(n)[:,None]/n; t=s.t*.22; Y=y+amp*np.sin(u*5+t+i*1.1+s.ph)+.5*amp*np.sin(u*9-t*1.3+i*2.2); s.threads(np.stack([u*G.W*np.ones((n,1)),Y*G.H],-1),.050*a*np.sin(np.pi*np.clip(u,0,1))*np.ones((n,1)),1.0,mixto=s.P.gl)
    def stage(s,cx,cy,r,k,out=0.):
        """a slow turning veil of threads"""
        n,m=64,120; u=np.linspace(0,2*np.pi,m)[None]; i=np.arange(n)[:,None]/n; t=s.t*.16; q=r*(1.02+.13*np.sin(u*3+t*2+i*2.6+s.ph)+.09*np.sin(u*5-t*3+i*4.1)+.20*i); g=np.clip(k*1.5-i*.5,0,1); s.threads(np.stack([cx+q*np.cos(u+t),cy+q*np.sin(u+t)*.96],-1),.085*g*(1-out)*np.ones((n,m)),1.0,mixto=s.P.ac)
    def shape(s,sh,cx,cy,px,k,tone='main',dim=0.,out=0.,z=0):
        if k<=0 or out>=1: return
        if sh.key=='disc': return s.shine(cx,cy,px*.5,ENTER(clamp(k))*(1-out))
        s.flush(); a=(1-out)*(1-.5*dim); lw=clamp(px*.012,2.2*G.S,5.4*G.S)*(1-.4*dim)
        if sh.fill is not None:
            f=xform(sh.fill,px,px,cx,cy); b=f.getBounds(); q=smooth(k*1.5)*(1-out); g=s.P.at(.30+.35*s.P.key); s.cv.drawPath(f,fill(s.P.k0,.42*q*(1-dim),MaskFilter=bmask(26*G.S)))
            if s.dk: s.cv.drawPath(f,skia.Paint(AntiAlias=True,Shader=lin((0,b.top()),(0,b.bottom()),[(cmix(s.P.figt,g,dim*.85),q),(cmix(s.P.figb,g,dim*.65),q)])))
            else: s.cv.drawPath(f,fill(cmix('#FFFFFF',s.P.at(.6),.55+.45*dim),q*.92))
        e=xform(sh.edge(),px,px,cx,cy); s._glowline(e,0,k,lw/G.S,tone,a,tip=dim<.3)
        p=s.pulse(s.t,1.6)
        if p>.03 and k>=1 and dim<.3 and s.dk: s.cv.drawPath(e,stroke(s.P.gl,lw*3,.5*p*a,MaskFilter=bmask(lw*3),BlendMode=PLUS))
    def under(s,p,R,k,al): super().under(p,R,k,al)
    def over(s,p,R,k,al):
        x,y,w,h=R; a=min(1,k*1.6)*al
        for X in (x,x+w): q=poly([(X,y+h*(1-clamp(k*1.4))),(X,y+h)]) if X==x else poly([(X,y),(X,y+h*clamp(k*1.4))]); s._glowline(q,0,1,3.2,'main',a,tip=False)
    def cross(s,fr,gr,k,t):
        """a ring of light opens and the other picture is behind it"""
        fx,fy,fh=(s.face or (G.W*.5,G.H*.4,G.H*.2)); fy=min(fy+1.45*fh,G.H*.92); d=np.hypot(G.XX-fx,(G.YY-fy)*1.03); m_=math.hypot(max(fx,G.W-fx),max(fy,G.H-fy))+520*G.S; u=(-150*G.S+m_*float(bez(.45,.04,.50,1)(k)))-d; m=sstep(0,300*G.S,u); h=np.exp(-(np.minimum(u,0)/(210*G.S))**2)*np.exp(-(np.maximum(u,0)/(560*G.S))**2)*(.74 if s.dk else .55)*smooth(k/.2)*(1-smooth((k-.62)/.38)); g=np.exp(-(u/(150*G.S))**2)[...,None]; x=fr[...,:3].astype(np.float32)*(1-m)[...,None]+gr[...,:3].astype(np.float32)*m[...,None]; c1,c2=(bgr(cmix(s.P.gl,s.P.at(.95),.45)),bgr(cmix(s.P.ac2,'#FFFFFF',.55)) if s.P.two else bgr(s.P.ln)) if s.dk else (bgr(s.P.at(.9)),bgr('#FFFFFF')); return u8(x*(1-h[...,None])+(c1*(1-g)+c2*g)*h[...,None])
class Habeen(World):
    """an engraving by night: every thing is cut in fine lines, stars above, a low haze on the horizon"""
    key='habeen'; air=0.20; name='Farshaxanka habeenka'; caps='ital'; reveal='focus'; pairs=[('bodoni-moda-500','montserrat-600','bodoni-moda-400i'),('playfair-display-700','onest-500','playfair-display-500i'),('cormorant-garamond-600','hanken-grotesk-500','cormorant-garamond-500i')]; track=-.005
    def init(s):
        s.yh=.60 if G.TALL else .66; s.lx=.5-.16*s.flip; n=int(240*G.ax*G.ay); s.st=np.c_[s.r.rand(n)*G.W,s.r.rand(n)**1.25*G.H*s.yh]; s.sr=(.8+1.9*s.r.rand(n)**3)*G.S; s.sp=s.r.rand(n)*6
    def ground(s,t):
        p=s.pulse(t); k=s.P.key
        if s.dk: v=s.glow(t,s.lx,s.yh,.75,.17,(.62+.22*k)*(1+.12*p),.045,.12); n=noise(9+s.seed%7,t,5); v*=.70+.60*n; w=np.clip((G.qy-s.yh)/(1-s.yh),0,1); sh=(noise(4,t*2.4,2)-.5); v=np.where(G.qy>s.yh,v*(.62+.38*(1-w))+np.sin(G.qy*G.qh*(1.9-.9*w)+sh*7+t*1.1)*.030*np.exp(-((G.qx-s.lx)/.42)**2)*(1-w*.7),v)
        else: v=s.glow(t,s.lx,.40,.9,.8,.35,.60,.05)
        x=s.paint(v,sig=1.6 if s.dk else 3)
        if s.dk: L=np.zeros_like(x); dots(L,s.st,s.sr*2.0,.55+.35*np.sin(t*1.2+s.sp),bgr(s.P.mu)); x=x+L
        else: x=x*(1-s.guil(t)[...,None]*.085)
        return x
    def stage(s,cx,cy,r,k,out=0.):
        """a rosette, as on a banknote"""
        s.flush(); a=k*(1-out); u=np.linspace(0,2*np.pi,720)
        for j in range(9): ph=s.t*(.05 if j%2 else -.04)+j*.35; q=r*(.80+.045*j)*(1+.075*np.sin(u*12+ph*6+j*.9)); s.cv.drawPath(trim(poly(np.c_[cx+q*np.cos(u+ph),cy+q*np.sin(u+ph)],True),0,clamp(k*1.3-j*.03)),stroke(s.P.ac if j%4==0 else s.P.gl if s.dk else s.P.ln,1.3*G.S,(.42 if s.dk else .34)*a))
    def guil(s,t):
        """the fine waves of a banknote"""
        if not hasattr(s,'_g'): X,Y=G.XX/G.S,G.YY/G.S; q=Y+16*np.sin(X/90)+9*np.sin(X/37+1); s._g=np.clip(1-np.abs((q/15)%1-.5)*7,0,1).astype(np.float32)
        return s._g
    def shape(s,sh,cx,cy,px,k,tone='main',dim=0.,out=0.,z=0):
        if k<=0 or out>=1: return
        s.flush(); r=sh.relief(px); m=r['m']; h_,w_=m.shape; Y,X=np.mgrid[0:h_,0:w_].astype(np.float32); a=(1-out)*(1-.45*dim); la=-.55*s.flip; lit=np.clip(.50+.62*(r['nx']*la*1.1-r['ny']*.75)+.10*(r['h']-.5),0,1); lit=lit*(1-.35*dim); sp=clamp(px*.0135,5.2*G.S,8.5*G.S); ph=(Y+r['y0']+r['h']*sp*1.5+.10*(X+r['x0']))/sp; f=np.abs(ph-np.floor(ph)-.5)*2; th=(.16+.80*lit) if s.dk else (.92-.72*lit); ln=np.clip((th-f)*sp*.5+.5,0,1); u=X/max(1,w_-1)*.75+Y/max(1,h_-1)*.25; rv=sstep(0,.22,k*1.22-u); c0,c1=(s.P.gl,s.P.ln if tone=='main' else s.P.tone(tone)) if s.dk else (s.P.tone(tone),s.P.k0); q=lit[...,None]; col=bgr(c0)*(1-q)+bgr(c1)*q; cov=ln*m*rv*a; base=m*sstep(0,.35,k)*a; bg=bgr(cmix(s.P.k1,s.P.at(.35),dim*.8)) if s.dk else bgr(s.P.at(.97)); al=np.maximum(base*(.92 if s.dk else .80),cov); o=np.empty((h_,w_,4),np.float32); o[...,:3]=(bg*(1-ln[...,None]*rv[...,None])+col*(ln*rv)[...,None])*al[...,None]; o[...,3]=al*255; X0,Y0=cx+r['x0']*s.z,cy+r['y0']*s.z; pz=px*s.z
        if s.dk and dim<.5: f_=xform(sh.area(),pz,pz,cx,cy); s.cv.drawPath(f_,fill(s.P.gl,.20*a*k,MaskFilter=bmask(30*G.S)))
        s.put(np.clip(o,0,255).astype(np.uint8),X0,Y0); e=xform(sh.area() if sh.fill is None else sh.edge(),pz,pz,cx,cy); s.cv.drawPath(trim(e,0,k),stroke(c1 if s.dk else s.P.k0,1.7*G.S,.85*a))
    def _glowline(s,p,k0,k,w,tone,a=1.0,tip=True):
        if k<=k0 or a<=0: return
        q=trim(p,k0,k); c=s.P.tone(tone); w=max(1.6,w*.55)*G.S; s.dk and s.cv.drawPath(q,stroke(s.P.gl,w*3,.35*a,MaskFilter=bmask(w*3),BlendMode=PLUS)); s.cv.drawPath(q,stroke(c,w,a)); s.cv.save(); s.cv.drawPath(q,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w*5,Color4f=C4(c,.35*a),PathEffect=skia.DashPathEffect.Make([1.6*G.S,7*G.S],0))); s.cv.restore()
        if tip and k<1: x,y,_,_=at(p,k); s.dot(x,y,w*7,a)
    def wpath(s,R,k):
        x,y,w,h=R; e=min(1,k*1.5); p=skia.Path(); r=mix(0,min(w,h)/2,e*e); p.addRRect(rr(x,y,w,h,r)); return p
    def over(s,p,R,k,al):
        x,y,w,h=R; a=clamp((k-.35)/.65)*al
        if a<=0: return
        b=skia.Rect.MakeXYWH(x,y,w,h)
        for i,(d,lw,o) in enumerate(((0,3.2,1),(9,1.2,.8),(15,1.2,.55),(30,2.0,.75))): q=skia.Path(); q.addRRect(rr(x-d*G.S,y-d*G.S,w+2*d*G.S,h+2*d*G.S,min(w,h)/2+d*G.S)); s.cv.drawPath(trim(q,0,clamp((k-.2)*1.5)),stroke(s.P.ac if i in(0,) else s.P.gl if s.dk else s.P.ln,lw*G.S,o*a))
        q=skia.Path(); q.addRRect(rr(x-22*G.S,y-22*G.S,w+44*G.S,h+44*G.S,min(w,h)/2+22*G.S)); s.cv.drawPath(q,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=11*G.S,Color4f=C4(s.P.gl if s.dk else s.P.ln,.55*a),PathEffect=skia.DashPathEffect.Make([1.5*G.S,6.5*G.S],s.t*4)))
    def back(s,fr,gr,k,t): return s.cross(fr,gr,1-k,t)
    def cross(s,fr,gr,k,t):
        """he turns into an engraving, the engraving into the night"""
        e=smooth(clamp(k/.45)); q=smooth(clamp((k-.42)/.50)); 
        if e<=0: return fr[...,:3]
        g=cv2.GaussianBlur(cv2.cvtColor(fr[...,:3],cv2.COLOR_BGR2GRAY),(0,0),2.2*G.S).astype(np.float32)/255; g=np.clip((g-.02)*1.55,0,1)**.72; sp=9.*G.S; ph=(G.YY+g*sp*2.2+.10*G.XX)/sp; f=np.abs(ph-np.floor(ph)-.5)*2; th=(.06+.94*g) if s.dk else (1.0-.95*g); ln=np.clip((th-f)*sp*.5+.5,0,1); c=s.P.map(np.clip(.46+.80*g,0,1))*1.12+12 if s.dk else np.broadcast_to(bgr(s.P.k0),fr.shape[:2]+(3,)); bg=bgr(s.P.k1) if s.dk else bgr(s.P.at(.97)); x=bg*(1-ln[...,None])+c*ln[...,None]; x=mix8(fr,u8(x),e); return mix8(x,gr,q)
class Nal(World):
    """a dark room lit by small lamps: things are strings of bulbs, people stand under a lamp, the floor keeps the light"""
    key='nal'; air=0.10; name='Nalalka'; modes=('dark',); caps='pill'; reveal='rise'; pairs=[('unbounded-600','onest-500',None),('urbanist-800','urbanist-500',None),('syne-800','onest-500',None)]; track=-.03; rad=38
    def init(s): s.yh=.64 if G.TALL else .68; s.cx=.5+.10*s.flip*(0 if G.TALL else 1); n=16; s.bk=np.c_[s.r.rand(n)*G.W,s.r.rand(n)*G.H*.62]; s.br=(16+70*s.r.rand(n)**2)*G.S; s.bp=s.r.rand(n)*6
    def ground(s,t):
        p=s.pulse(t); k=s.P.key; n=noise(6,t,3); g=np.exp(-((G.qy-s.yh)/.15)**2)*np.exp(-((G.qx-s.cx)/.62)**2)*(.30+.22*k)*(1+.30*p)*(.7+.6*n); f=np.where(G.qy>s.yh,.10*np.exp(-((G.qy-s.yh)/.16))*np.exp(-((G.qx-s.cx)/.5)**2),0); x=s.paint(.015+.03*k+g+f); L=np.zeros_like(x); q=s.bk+np.c_[np.sin(t*.11+s.bp)*26,np.cos(t*.09+s.bp)*20]*G.S; s_=np.zeros((G.qh,G.qw,3),np.float32); dots(s_,q/4,s.br/4,.050+.030*np.sin(t*.5+s.bp),bgr(s.P.ac)); return x+up(cv2.GaussianBlur(s_,(0,0),1.6*G.S))
    def start(s,t):
        super().start(t); y=(s.yh+.135)*G.H; c=s.P.aat(.62)
        for i in range(9): u=((i+t*.10)%9)/9; r=(.04+.62*u)*G.W*(1.0 if G.TALL else .62); s.cv.drawOval(skia.Rect.MakeLTRB(s.cx*G.W-r,y-r*.21,s.cx*G.W+r,y+r*.21),stroke(c,1.5*G.S,.42*math.sin(math.pi*u)**1.2*(1+.8*s.pulse(t))))
    def stage(s,cx,cy,r,k,out=0.):
        s.flush(); a=k*(1-out); s.cv.drawCircle(cx,cy,r*1.25,skia.Paint(Shader=rad((cx,cy),r*1.25,[(s.P.ac,.26*a),(s.P.ac,.07*a),(s.P.ac,0)],[0,.5,1]),BlendMode=PLUS)); y=min(cy+r*1.18,G.H-40)
        for j in range(5): q=r*(.35+.26*j)*k; s.cv.drawOval(skia.Rect.MakeLTRB(cx-q,y-q*.17,cx+q,y+q*.17),stroke(s.P.aat(.6),1.5*G.S,(.5-.08*j)*a))
    def bulbs(s,p,step,k,a,tone,r=3.3):
        q,f=sample(p,step); on_=np.clip((k*1.22-f)/.14,0,1); on_=on_*on_*(3-2*on_)*(.94+.06*np.sin(s.t*2.2+f*60)); c=bgr(s.P.ac if tone in('main','acc') else s.P.tone(tone)); w=bgr(s.P.tx); L=s.light(); dots(L,q,3.2*r*G.S,.42*on_*a,c); dots(L,q,8.*r*G.S,.050*on_*a,c); dots(L,q,1.15*r*G.S,1.0*on_*a,w*.75+c*.25)
    def shape(s,sh,cx,cy,px,k,tone='main',dim=0.,out=0.,z=0):
        if k<=0 or out>=1: return
        if sh.key=='disc': return s.shine(cx,cy,px*.5,ENTER(clamp(k))*(1-out))
        a=(1-out)*(1-.55*dim); b=sh.box()
        if sh.fill is not None:
            s.flush(); f=xform(sh.fill,px,px,cx,cy); B=f.getBounds(); q=smooth(k*1.4)*(1-out); mx,top=(B.left()+B.right())/2,B.top(); hgt=B.height()
            if dim<.3 and hgt<G.H*.6 and B.width()<hgt*1.6 and sh.key[:2] in('p:','he','bu'):       # a lamp of its own
                ly=top-.20*hgt; w=.62*hgt; cone=poly([(mx-10*G.S,ly),(mx+10*G.S,ly),(mx+w*.62,B.bottom()),(mx-w*.62,B.bottom())],True); s.cv.drawPath(cone,skia.Paint(AntiAlias=True,Shader=lin((0,ly),(0,B.bottom()),[(s.P.ac,.42*q),(s.P.ac,.02*q)]),MaskFilter=bmask(14*G.S),BlendMode=PLUS)); s.lamp(mx,ly,.10*hgt,q); s.cv.drawOval(skia.Rect.MakeLTRB(mx-w*.60,B.bottom()-w*.085,mx+w*.60,B.bottom()+w*.085),fill(s.P.ac,.30*q,MaskFilter=bmask(12*G.S)))
            s.cv.drawPath(f,skia.Paint(AntiAlias=True,Shader=lin((0,B.top()),(0,B.bottom()),[(cmix(cmix(s.P.k1,s.P.aat(.42),.55),s.P.at(.25),dim*.7),q),(cmix(s.P.k0,s.P.at(.18),dim*.8),q)]))); e=xform(sh.edge(),px,px,cx,cy); s.cv.drawPath(trim(e,0,k),skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=clamp(px*.008,1.8*G.S,3.4*G.S),Shader=lin((0,B.top()),(0,B.top()+hgt*.85),[(s.P.ac2 if tone!='bad' else s.P.bad,a),(s.P.aat(.5),.18*a)])))
            return
        e=xform(sh.edge(),px,px,cx,cy); st=clamp(px*.045,13*G.S,21*G.S); kk=min(1,k*1.2); s.cv.drawPath(e,stroke(s.P.aat(.45),2.2*G.S,.55*a*smooth(kk*2))); top=cy+b[1]*px
        if dim<.3 and px>150*G.S:
            for sx in (.28,.72): X=cx+mix(b[0],b[2],sx)*px; s.cv.drawLine(X,0,X,top+.16*(b[3]-b[1])*px,stroke(s.P.aat(.5),1.4*G.S,.30*a*smooth(kk*2)))
        s.bulbs(e,st,k,a,tone,clamp(px/150/G.S,1.9,3.5))
    def lamp(s,x,y,r,q):
        s.cv.drawLine(x,0,x,y-r*.5,stroke(s.P.aat(.5),1.6*G.S,.5*q)); s.cv.drawPath(spline([(x-r,y),(x-r*.55,y-r*.42),(x-r*.16,y-r*.72),(x+r*.16,y-r*.72),(x+r*.55,y-r*.42),(x+r,y),(x,y+r*.10)],True),fill(cmix(s.P.ac2,s.P.ac,.35),q)); s.cv.drawCircle(x,y,r*2.4,skia.Paint(Shader=rad((x,y),r*2.4,[(s.P.ac,.50*q),(s.P.ac,0)]),BlendMode=PLUS))
    def _glowline(s,p,k0,k,w,tone,a=1.0,tip=True):
        if k<=k0 or a<=0: return
        q=trim(p,k0,k); c=s.P.ac if tone=='main' else s.P.tone(tone); w=w*.8*G.S; s.cv.drawPath(q,stroke(c,w*3.4,.40*a,MaskFilter=bmask(w*2.4),BlendMode=PLUS)); s.cv.drawPath(q,stroke(cmix(c,'#FFFFFF',.35),w,a))
        if tip and k<1: x,y,_,_=at(p,k); s.dot(x,y,w*4.2,a,'acc')
    def _letter(s,gp,c,al,b,size,g,tone,q):
        if size>66*G.S and tone in('main','acc'):
            s.cv.drawPath(gp,fill(s.P.ac,.30*al,MaskFilter=bmask(70),BlendMode=PLUS)); p=skia.Paint(AntiAlias=True,Shader=lin((0,-760),(0,60),[(s.P.tx if tone=='main' else s.P.ac2,al),(s.P.ac2 if tone=='main' else s.P.ac,al)])); b>4 and p.setMaskFilter(bmask(b)); s.cv.drawPath(gp,p)
        else: super()._letter(gp,c,al,b,size,g,tone,q)
    def under(s,p,R,k,al): super().under(p,R,k,al); x,y,w,h=R; a=clamp((k-.3)/.7)*al; a>0 and s.cv.drawOval(skia.Rect.MakeLTRB(x-w*.10,y+h-w*.05,x+w*1.10,y+h+w*.13),fill(s.P.ac,.34*a,MaskFilter=bmask(30*G.S)))
    def window(s,fr,box,k,al=1.0):
        R=super().window(fr,box,k,al); x,y,w,h=R; a=clamp((k-.45)/.55)*al
        if a>0 and y+h<G.H-20:      # its reflection on the floor
            z=.26*h; s.cv.save(); s.cv.clipRect(skia.Rect.MakeXYWH(x,y+h+6*G.S,w,z)); s.cv.saveLayer(None,None); s.cv.translate(0,2*(y+h)+6*G.S); s.cv.scale(1,-1); s.cv.clipPath(s.wpath(R,k),True); _,q,ox,oy=s.place(box,k); s.cv.translate(ox,oy); s.cv.scale(q,q); s.cv.drawImage(img(fr),0,0,BIL,skia.Paint(Alphaf=.34*a)); s.cv.resetMatrix(); s.cv.drawRect(skia.Rect.MakeXYWH(x,y+h,w,z+8),skia.Paint(Shader=lin((0,y+h),(0,y+h+z),[('#000000',1),('#000000',0)]),BlendMode=skia.BlendMode.kDstIn)); s.cv.restore(); s.cv.restore()
        return R
    def over(s,p,R,k,al): x,y,w,h=R; a=clamp(k*1.5)*al; s.cv.drawPath(p,stroke(s.P.ac,7*G.S,.35*a,MaskFilter=bmask(8*G.S),BlendMode=PLUS)); s.cv.drawPath(p,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=2.6*G.S,Shader=lin((x,y),(x+w*.3,y+h),[(s.P.ac2,a),(s.P.aat(.5),.7*a)])))
    def back(s,fr,gr,k,t): return s.cross(fr,gr,1-k,t)
    def cross(s,fr,gr,k,t):
        """the lights of his room go down, only a glow stays, the other lights come up"""
        e=smooth(clamp(k/.66)); q=smooth(clamp((k-.24)/.70)); g=np.exp(-((G.qy-s.yh)/.24)**2)*np.exp(-((G.qx-s.cx)/.55)**2); m=up((1-.90*e*(1-.60*g)).astype(np.float32)); x=fr[...,:3].astype(np.float32)*m[...,None]; return u8(x*(1-q)+gr[...,:3].astype(np.float32)*q)
class Maalin(World):
    """a wall in daylight: the sun comes through a window, things rise out of the plaster and throw soft shadows"""
    key='maalin'; air=0.13; name='Iftiinka maalinta'; caps='bold'; reveal='soft'; pairs=[('bricolage-grotesque-800','bricolage-grotesque-600','instrument-serif-400i'),('young-serif-400','hanken-grotesk-500',None),('epilogue','hanken-grotesk-500',None)][:2]; rad=34
    def init(s):
        h,w=int(G.qh*1.5),int(G.qw*1.5); Y,X=np.mgrid[0:h,0:w].astype(np.float32); u=G.H/4*1.0; th=math.radians(17*s.flip); x=(X-w/2)*math.cos(th)+(Y-h/2)*math.sin(th); y=-(X-w/2)*math.sin(th)*.4+(Y-h/2)*math.cos(th); pw,ph=max(G.qw,G.qh)*.21,max(G.qw,G.qh)*.25; g=np.zeros((h,w),np.float32)
        for i in range(-1,2):
            for j in range(-2,2): g=np.maximum(g,((np.abs(x-(i*pw*1.10))<pw/2)&(np.abs(y-(j+.5)*ph*1.08)<ph/2)).astype(np.float32))
        lf=fbm(h,w,5,3,s.seed+4); lf=sstep(.50,.66,lf); s.gob=cv2.GaussianBlur(g*(1-.62*lf*sstep(-w*.1,w*.5,x*s.flip+y*.4)),(0,0),4.2*G.S); s.v0=(.15+.42*s.P.key,.27+.10*s.P.key) if s.dk else (.46,.46); r=np.random.RandomState(8); s.tex=cv2.GaussianBlur(r.randn(G.H,G.W).astype(np.float32),(0,0),1.3); s.tex=1+.020*s.tex/s.tex.std()+.012*(cv2.resize(fbm(G.qh,G.qw,14,4,5),(G.W,G.H))-.5); s.ld=(.62*s.flip,-.78)
    def ground(s,t):
        h,w=s.gob.shape; dx,dy=(w-G.qw)/2+math.sin(t*.09+1)*16*G.S+s.flip*t*.55,(h-G.qh)/2+math.cos(t*.07)*11*G.S; m=cv2.warpAffine(s.gob,np.float32([[1,0,dx],[0,1,dy]]),(G.qw,G.qh),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); s.sun=m; v=s.v0[0]+s.v0[1]*m*(.94+.06*math.sin(t*.4))*(1+.06*s.pulse(t))+(noise(3,t,2,3)-.5)*.05; return s.paint(v,sig=1.2)*s.tex[...,None]
    def stage(s,cx,cy,r,k,out=0.):
        """a round hollow in the wall"""
        s.flush(); a=ENTER(k)*(1-out); R=r*1.12; p=skia.Path(); p.addCircle(cx,cy,R); s.cv.drawPath(p,fill(s.lit(.04 if s.dk else .10),.62*a)); s.cv.save(); s.cv.clipPath(p,True); q=skia.Path(p); q.offset(-s.ld[0]*26*G.S*a,-s.ld[1]*26*G.S*a); q.toggleInverseFillType(); s.cv.drawPath(q,fill(s.P.sh,.55*a,MaskFilter=bmask(22*G.S))); s.cv.restore(); s.cv.save(); s.cv.clipPath(p,skia.ClipOp.kDifference,True); q=skia.Path(p); q.offset(-s.ld[0]*4*G.S,-s.ld[1]*4*G.S); s.cv.drawPath(q,stroke('#FFFFFF',3*G.S,(.30 if s.dk else .8)*a,MaskFilter=bmask(2*G.S))); s.cv.restore()
    def lit(s,dv=.0): return s.P.at(clamp(s.v0[0]+dv))
    def shape(s,sh,cx,cy,px,k,tone='main',dim=0.,out=0.,z=0):
        if k<=0 or out>=1: return
        s.flush(); r=sh.relief(px,pad=.16); m=r['m']; e=ENTER(clamp(k))*(1-out); a=smooth(clamp(k*2.6))*(1-out); H=e*(1-.5*dim); lx,ly=s.ld; lam=np.clip(1+(.46 if sh.fill is None else .34)*(-(r['nx']*lx+r['ny']*ly))*H,.45,1.38); base=(s.deep(dim) if sh.key[:2]=='l:' else (cmix(s.lit(.34),s.P.tx,.10) if s.dk and sh.key[:2] in('p:','cr','c:') else cmix(s.P.figt,s.lit(.12),.35) if s.dk else s.P.figt) if sh.fill is not None and tone=='main' else cmix(s.lit(.55),s.P.ln if s.dk else '#FFFFFF',.24) if tone=='main' else s.P.tone(tone)); base=cmix(base,s.lit(.12),dim*.72) if dim and sh.key[:2]!='l:' else base; col=np.clip(bgr(base)*lam[...,None]+np.clip(lam-1.10,0,1)[...,None]*190,0,255); d=clamp(px*(.050 if sh.fill is None else .030),7*G.S,26*G.S)*H; sh_=cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,-lx*d],[0,1,-ly*d]]),(m.shape[1],m.shape[0])),(0,0),max(1.,d*.55)); far=cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,-lx*d*2.2],[0,1,-ly*d*2.2]]),(m.shape[1],m.shape[0])),(0,0),max(1.5,d*1.3)); sa=np.clip(.40*sh_+.20*far,0,.6)*a*(1-.5*dim); al=np.maximum(m*a,0); A=al+sa*(1-al); o=np.empty(m.shape+(4,),np.float32); o[...,:3]=col*al[...,None]+bgr(s.P.sh)*.55*(sa*(1-al))[...,None]; o[...,3]=A*255; s.put(np.clip(o,0,255).astype(np.uint8),cx+r['x0']*s.z,cy+r['y0']*s.z)
    def _glowline(s,p,k0,k,w,tone,a=1.0,tip=True):
        if k<=k0 or a<=0: return
        q=trim(p,k0,k); c=s.P.tx if tone=='main' else s.P.tone(tone); w=w*1.15*G.S; s.cv.save(); s.cv.translate(-s.ld[0]*5*G.S,-s.ld[1]*6*G.S); s.cv.drawPath(q,stroke(s.P.sh,w,.30*a,MaskFilter=bmask(4*G.S))); s.cv.restore(); s.cv.drawPath(q,stroke(c,w,a))
        if tip and k<1: x,y,_,_=at(p,k); s.cv.drawCircle(x,y,w*1.6,fill(c,a))
    def dot(s,x,y,r,a=1.0,tone='main'): s.cv.drawCircle(float(x)+4*G.S,float(y)+5*G.S,float(r)*.5,fill(s.P.sh,.3*a,MaskFilter=bmask(4*G.S))); s.cv.drawCircle(float(x),float(y),float(r)*.5,fill(s.P.ac if tone=='main' else s.P.tone(tone),a))
    def shade(s): return s.P.sh,0.
    def _letter(s,gp,c,al,b,size,g,tone,q):
        if size>54*G.S: s.cv.save(); s.cv.translate(-s.ld[0]*46*q,-s.ld[1]*52*q); s.cv.drawPath(gp,fill(s.P.sh,(.30 if s.dk else .24)*al,MaskFilter=bmask(26))); s.cv.restore()
        super()._letter(gp,c,al,b,size,g,tone,q)
    def threads(s,pts,al,wd,tone='main',mixto=None): c=s.P.tone(tone); s.flush(); [s.cv.drawPath(poly(q),stroke(c,1.6*G.S,clamp(float(np.max(np.asarray(al)))*.9))) for q in pts[::2]]
    def wpath(s,R,k):
        x,y,w,h=R; e=min(1,k*1.6); rt=mix(0,min(w/2,h*.48),e*e*(3-2*e)); rb=mix(0,18*G.S,e); q=skia.RRect(); q.setRectRadii(skia.Rect.MakeXYWH(x,y,w,h),[skia.Point(rt,rt),skia.Point(rt,rt),skia.Point(rb,rb),skia.Point(rb,rb)]); p=skia.Path(); p.addRRect(q); return p
    def under(s,p,R,k,al): pass
    def over(s,p,R,k,al):
        a=clamp(k*1.5)*al; s.cv.save(); s.cv.clipPath(p,True)
        for d,b,o in ((22,20,.55),(9,7,.45)): q=skia.Path(p); q.offset(-s.ld[0]*d*G.S,-s.ld[1]*d*G.S); q.toggleInverseFillType(); s.cv.drawPath(q,fill(s.P.k0,o*a,MaskFilter=bmask(b*G.S)))
        s.cv.restore(); s.cv.save(); q=skia.Path(p); s.cv.clipPath(p,skia.ClipOp.kDifference,True); q.offset(-s.ld[0]*3*G.S,-s.ld[1]*3.4*G.S); s.cv.drawPath(q,stroke('#FFFFFF',3*G.S,(.42 if s.dk else .85)*a,MaskFilter=bmask(1.4*G.S))); s.cv.restore()
    def cross(s,fr,gr,k,t):
        """the sun passes over him and the wall is there"""
        u=(G.XX/G.W if s.flip>0 else 1-G.XX/G.W)*.72*G.ax+(G.YY/G.H)*.40*G.ay; top=.72*G.ax+.40*G.ay; w=.34; c=mix(-w,top+w*1.3,float(DRIFT(k)))-u; m=sstep(-.02,w*.75,c); h=np.exp(-((c-w*.34)/(w*.46))**2)*.90; x=fr[...,:3].astype(np.float32)*(1-m)[...,None]+gr[...,:3].astype(np.float32)*m[...,None]; hi=bgr(s.P.at(1.0))*.25+np.array([236,246,255],np.float32)*.75; return u8(x+(hi-x)*h[...,None])
class Galaas(World):
    """thick glass over slow colours: everything bends the light behind it"""
    key='galaas'; name='Galaaska'; caps='glow'; reveal='track'; pairs=[('outfit-700','outfit-500',None),('manrope-800','manrope-600',None),('rethink-sans-700','rethink-sans-500',None)]; rad=62; track=-.02
    def init(s):
        p=62.*G.S; u=((G.XX/p)%1)*2-1; s.ribx=(G.XX+p*1.25*u*np.abs(u)).astype(np.float32); s.ribh=(np.clip(np.abs(u)-.86,0,1)/.14)**2; s.p=p; s.b=s.r.rand(4)*6; s.side=s.flip
    def ground(s,t):
        p=s.pulse(t); k=s.P.key; n=noise(11,t*1.6,2,4); a,b=.5+.34*math.sin(t*.16+s.b[0]),.36+.22*math.cos(t*.13+s.b[1]); c,d=.5-.34*math.sin(t*.12+s.b[2]),.72+.18*math.sin(t*.15+s.b[3]); g1=np.exp(-((G.qx-a)*G.ax/.52)**2-((G.qy-b)*G.ay/.60)**2); g2=np.exp(-((G.qx-c)*G.ax/.46)**2-((G.qy-d)*G.ay/.50)**2)
        if s.dk: v=.05+.10*k+(.44+.34*k)*g1*(1+.12*p)+.12*(n-.5); x=s.P.map(v); y=s.P.map(.18+.50*g2,s.P.alut); m=(g2*(.52 if s.P.two else .30))[...,None]
        else: v=.60+.34*g1+.10*(n-.5); x=s.P.map(v); y=np.broadcast_to(bgr(s.P.ac2),x.shape); m=(g2*.42)[...,None]
        return up(cv2.GaussianBlur((x*(1-m)+y*m).astype(np.float32),(0,0),7*G.S))
    def start(s,t):
        s.t=t; x=u8(s.ground(t)); s.plain=x; e=sstep(-.25,.35,(G.XX/G.W-.5)*s.side+.10*np.sin(G.YY/G.H*2+t*.2)) if not hasattr(s,'_e') else s._e; s._e=e; r=cv2.remap(x,s.ribx,G.YY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); y=r.astype(np.float32)*(1+.05*s.ribh)[...,None]+(10 if s.dk else -9)*s.ribh[...,None]; s.a=bgra(u8(x.astype(np.float32)*(1-e[...,None])+y*e[...,None])); s.s,s.cv=on(s.a); s.L=None
    def stage(s,cx,cy,r,k,out=0.):
        """a disc of clear glass"""
        q=skia.Path(); q.addCircle(0,0,.5); Z._S.setdefault('lens',Z.Shape('lens',q,q,lw=.02)); s.shape(Z._S['lens'],cx,cy,r*2.3,k,'main',.25,out)
    def shape(s,sh,cx,cy,px,k,tone='main',dim=0.,out=0.,z=0):
        if k<=0 or out>=1: return
        s.flush(); s.s.flushAndSubmit(); r=sh.relief(px,.052 if sh.fill is not None else None,pad=.12); h_,w_=r['m'].shape; e=ENTER(clamp(k))*(1-out); a=smooth(clamp(k*1.8))*(1-out)*(1-.45*dim); z=s.z; fx,fy=cx+r['x0']*z,cy+r['y0']*z; sx0,sy0,sx1,sy1=max(0,int(fx)),max(0,int(fy)),min(G.W,int(fx+w_*z)+2),min(G.H,int(fy+h_*z)+2)
        if sx1-sx0<3 or sy1-sy0<3: return
        A4=r.setdefault('A4',np.dstack([r['m'],r['nx'],r['ny'],r['h']]).astype(np.float32)); A4=cv2.warpAffine(A4,np.float32([[z,0,fx-sx0],[0,z,fy-sy0]]),(sx1-sx0,sy1-sy0),flags=cv2.INTER_LINEAR); m,nx,ny,h=[A4[...,i] for i in range(4)]; st=min(58*G.S,px*.16)*e; b=s.a[...,:3]; ref=cv2.remap(b,(G.XX[sy0:sy1,sx0:sx1]-nx*st),(G.YY[sy0:sy1,sx0:sx1]-ny*st),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32); d=-(nx*.62+ny*.78); sp=np.clip(d,0,1.4)**2.2*(185 if s.dk else 110); dk_=np.clip(-d,0,1.3)**1.6; t_=bgr(s.P.tone(tone)) if tone!='main' else np.array([255,255,255],np.float32); tq=(.44 if tone!='main' else (.27 if sh.fill is not None else .50) if s.dk else .40); ed=np.exp(-((h-.10)/.13)**2)*m; c=ref*(1-tq)+t_*tq+(sp+ed*(74 if s.dk else 30))[...,None]; c=c*(1-.30*dk_)[...,None]+(np.clip(-d-.45,0,1)*150)[...,None]; B=s.a[sy0:sy1,sx0:sx1,:3].astype(np.float32); o=min(px*.05,20*G.S)*e; shd=cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,o*.3],[0,1,o]]),(m.shape[1],m.shape[0])),(0,0),max(1.,o*.9))*(.36 if s.dk else .22)*a; B=B*(1-shd*(1-m))[...,None]+bgr(s.P.sh)*(shd*(1-m))[...,None]; M=(m*a)[...,None]; s.a[sy0:sy1,sx0:sx1,:3]=np.clip(B*(1-M)+c*M,0,255).astype(np.uint8); rim_=(sh.area(),clamp(px*.0055,1.3*G.S,2.2*G.S),(.62 if tone=='main' else .8)*a); s.s.notifyContentWillChange(skia.Surface.ContentChangeMode.kDiscard_ContentChangeMode) if hasattr(s.s,'notifyContentWillChange') else None; s.s,s.cv=on(s.a); s.cv.drawPath(xform(rim_[0],px*z,px*z,cx,cy),skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=float(rim_[1]),Shader=lin((cx-px*.5,cy-px*.5),(cx+px*.5,cy+px*.5),[('#FFFFFF' if tone=='main' or s.dk else s.P.tone(tone),rim_[2]),(cmix(s.P.gl,'#FFFFFF',.35),rim_[2]*.35),('#FFFFFF' if s.dk else s.P.gl,rim_[2]*.8)])))
    def _glowline(s,p,k0,k,w,tone,a=1.0,tip=True):
        if k<=k0 or a<=0: return
        q=trim(p,k0,k); c='#FFFFFF' if tone=='main' and s.dk else s.P.tone(tone); w=w*1.25*G.S; s.cv.drawPath(q,stroke(s.P.sh,w*1.6,.28*a,MaskFilter=bmask(7*G.S))); s.cv.drawPath(q,stroke(c,w,.55*a)); s.cv.drawPath(q,stroke('#FFFFFF' if s.dk else c,w*.36,.95*a))
        if tip and k<1: x,y,_,_=at(p,k); s.cv.drawCircle(x,y,w*1.5,fill(c,.9*a))
    def shade(s): return (s.P.sh,.36) if s.dk else (s.P.sh,0.)
    def over(s,p,R,k,al):
        x,y,w,h=R; a=clamp(k*1.6)*al; s.cv.save(); s.cv.clipPath(p,True); s.cv.drawPath(p,stroke('#FFFFFF',30*G.S,.16*a,MaskFilter=bmask(9*G.S))); s.cv.drawPath(p,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=9*G.S,Shader=lin((x,y),(x+w,y+h),[('#FFFFFF',.85*a),('#FFFFFF',.10*a),('#FFFFFF',.05*a),('#FFFFFF',.62*a)],[0,.30,.68,1]),MaskFilter=bmask(1.6*G.S))); s.cv.restore(); s.cv.drawPath(p,stroke('#FFFFFF',1.4*G.S,.55*a))
    def back(s,fr,gr,k,t): return s.cross(fr,gr,1-k,t)
    def cross(s,fr,gr,k,t):
        """a sheet of ribbed glass slides over him; behind it the colours stay"""
        e=float(DRIFT(clamp(k/.72))); q=smooth(clamp((k-.50)/.50)); u=G.XX/G.W if s.side>0 else 1-G.XX/G.W; m=sstep(-.02,.02,e*1.08-u); a=.35+.65*smooth(k/.5); X=(G.XX+(s.ribx-G.XX)*2.3*a).astype(np.float32); r=cv2.remap(soften(fr,10*G.S*a),X,G.YY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32); r=r*(1+.10*s.ribh)[...,None]+18*s.ribh[...,None]; ed=np.exp(-((e*1.08-u)/.006)**2)*(1 if e<1 else 0)*120; x=fr[...,:3].astype(np.float32)*(1-m)[...,None]+r*m[...,None]+ed[...,None]; return mix8(u8(x),gr,q)
class Khad(World):
    """ink in water: things bleed into being, edges stay soft and alive"""
    key='khad'; air=0.13; name='Khadda'; caps='ital'; reveal='focus'; pairs=[('fraunces-600','hanken-grotesk-500','fraunces-400i'),('dm-serif-display-400','outfit-500','dm-serif-display-400i'),('newsreader-500','onest-500','newsreader-400i')]; track=-.012; rad=20
    def init(s): s.n1=np.clip(cv2.resize(fbm(G.qh,G.qw,5,5,s.seed+2),(G.W,G.H),interpolation=cv2.INTER_CUBIC),0,1); s.n2=fbm(700,700,7,5,s.seed+5); s.up=s.r.rand()<.5
    def ground(s,t):
        k=s.P.key; a,b=noise(21,t*2.2,3,3),noise(22,t*2.0,3,3); n=noise(23+s.seed%9,t*1.5,2,5); n=cv2.remap(n,(G.qx*G.qw+(a-.5)*70*G.S).astype(np.float32),(G.qy*G.qh+(b-.5)*70*G.S).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); g=np.exp(-((G.qx-.5-.18*s.flip)*G.ax/.7)**2-((G.qy-.45)*G.ay/.8)**2); return s.paint(.03+.05*k+(.40+.34*k)*n**1.7*(.35+.65*g)*(1+.14*s.pulse(t)),sig=1.6) if s.dk else s.paint(.93-.34*n**1.8*(1.1-.6*g),sig=1.6)
    def stage(s,cx,cy,r,k,out=0.):
        """a drop that has spread"""
        q=skia.Path(); q.addCircle(0,0,.5); Z._S.setdefault('drop',Z.Shape('drop',q,q,lw=.02)); s.shape(Z._S['drop'],cx,cy,r*2.25,k*.74,'acc' if s.P.two else 'dim',.86,out)
    def shape(s,sh,cx,cy,px,k,tone='main',dim=0.,out=0.,z=0):
        if k<=0 or out>=1: return
        s.flush(); key=('ink',int(px)); r=sh.relief(px,pad=.14)
        if key not in sh._r:
            m=r['m']; h_,w_=m.shape; n=cv2.resize(s.n2,(max(h_,w_),)*2,interpolation=cv2.INTER_CUBIC)[:h_,:w_]; n3=cv2.resize(s.n2[::-1],(int(max(h_,w_)*2.2),)*2,interpolation=cv2.INTER_CUBIC)[:h_,:w_]; rough=sstep(.36,.62,cv2.GaussianBlur(m,(0,0),max(1.,px*.006))+(n3-.5)*.26); Y,X=np.mgrid[0:h_,0:w_].astype(np.float32); sh._r[key]=(rough,n,n3,(X/w_*.6+Y/h_*.4)*.55)
        m,n,n3,u=sh._r[key]; A=k*1.72-(n*.55+u); cov=sstep(0,.16,A)*m; o_=sstep(0,.2,out*1.35-(1-n)*.35) if out>0 else 0; cov=cov*(1-o_); rim=np.clip(4*cov*(1-cov),0,1)+sstep(.0,.05,A)*(1-sstep(.05,.24,A))*m; den=np.clip(.40+.52*n+.18*n3+.40*rim,0,1.05)*(1-.5*dim); land=sh.key[:2] in('l:','cr'); c=bgr(s.deep(dim) if land else s.P.tone(tone) if tone!='main' else s.P.ln if s.dk else s.P.k0); c2=bgr(s.deep(min(1,dim+.45)) if land else s.P.gl if tone=='main' else s.P.tone(tone)); den=np.clip(den+.35,0,1) if land else den; al=np.clip(cov*den,0,1); hal=cv2.GaussianBlur(cov,(0,0),max(2.,px*.028))*(.34 if s.dk else .22)*(1-.6*dim); q=(np.clip(1.25-n*1.5,0,1)*.62)[...,None]; col=c*(1-q)+c2*q; AA=al+hal*(1-al); o=np.empty(m.shape+(4,),np.float32); o[...,:3]=col*al[...,None]+c2*(hal*(1-al))[...,None]; o[...,3]=AA*255; s.put(np.clip(o,0,255).astype(np.uint8),cx+r['x0']*s.z,cy+r['y0']*s.z)
    def _glowline(s,p,k0,k,w,tone,a=1.0,tip=True):
        if k<=k0 or a<=0: return
        q=trim(p,k0,k); c=s.P.tone(tone) if tone!='main' else s.P.ln if s.dk else s.P.k0; w=w*1.2*G.S; e=skia.DiscretePathEffect.Make(9*G.S,1.6*G.S); s.cv.drawPath(q,stroke(s.P.gl,w*3.2,.26*a,MaskFilter=bmask(w*2.2))); s.cv.drawPath(q,stroke(c,w,.9*a,PathEffect=e)); s.cv.drawPath(q,stroke(c,w*.55,a))
    def dot(s,x,y,r,a=1.0,tone='main'): c=s.P.tone(tone) if tone!='main' else s.P.ln if s.dk else s.P.k0; s.cv.drawCircle(float(x),float(y),float(r)*.8,fill(c,.3*a,MaskFilter=bmask(r*.5))); s.cv.drawCircle(float(x),float(y),float(r)*.42,fill(c,a))
    def shade(s): return (s.P.sh,.42) if s.dk else (s.P.sh,0.)
    def window(s,fr,box,k,al=1.0):
        s.flush(); s.s.flushAndSubmit(); R,z,ox,oy=s.place(box,k); x,y,w,h=R; pic=cv2.warpAffine(fr[...,:3],np.float32([[z,0,ox],[0,z,oy]]),(G.W,G.H),flags=cv2.INTER_AREA if z<.9 else cv2.INTER_LINEAR); r=26*G.S*min(1,k*2); dx=np.abs(G.XX-(x+w/2))-(w/2-r); dy=np.abs(G.YY-(y+h/2))-(h/2-r); d=r-np.hypot(np.maximum(dx,0),np.maximum(dy,0))-np.minimum(np.maximum(dx,dy),0); e=smooth(clamp(k*1.7)); q=d-e*(74*G.S*(s.n1**1.4-.05)); m=(sstep(0,mix(1.5,10,e)*G.S,q)*al)[...,None]; rim=np.exp(-((q-9*G.S)/(17*G.S))**2)[...,None]*e*al*.42; b=s.a[...,:3].astype(np.float32); sh=(np.clip(sstep(-70*G.S,10*G.S,d),0,1)*(1-m[...,0])*.35*e*al)[...,None]; b=b*(1-sh)+bgr(s.P.sh)*sh; o=b*(1-m)+pic.astype(np.float32)*m; ink=bgr(s.P.gl if s.dk else s.P.k0); o=o*(1-rim)+ink*rim; s.a=bgra(u8(o)); s.s,s.cv=on(s.a); s.win=R; return R
    def cross(s,fr,gr,k,t):
        """ink floods the picture and clears again as the other world"""
        u=(G.YY/G.H if s.up else 1-G.YY/G.H) if G.TALL else (G.XX/G.W if s.up else 1-G.XX/G.W); A=float(LIN(k))*1.62-(s.n1*.50+u*.95)+.02; m=sstep(0,.085,A)[...,None]; rim=np.exp(-((A-.035)/.055)**2)[...,None]*.72; wash=np.clip(1-A/.55,0,1)[...,None]*.40*m; x=fr[...,:3].astype(np.float32)*(1-m)+gr[...,:3].astype(np.float32)*m; c=bgr(s.P.k0 if s.dk else s.P.k1); g=bgr(s.P.gl); x=x*(1-wash)+g*wash*.55+c*wash*.45; return u8(x*(1-rim)+c*rim)
class Xiddig(World):
    """thousands of points of light that gather into things and let go again"""
    key='xiddig'; air=0.22; name='Dhibcaha'; caps='glow'; reveal='track'; pairs=[('space-grotesk-700','space-grotesk-500',None),('syne-800','space-grotesk-500',None),('manrope-800','manrope-600',None)]; track=-.03; rad=40
    def init(s):
        s.yh=.60 if G.TALL else .63; Z_=np.linspace(1.0,2.75,34)**1.9; n=int(26*max(1,G.ax)); i=np.arange(-n,n+1); s.fz,s.fi=[v.ravel() for v in np.meshgrid(Z_,i,indexing='ij')]; n=int(120*G.ax*G.ay); s.st=np.c_[s.r.rand(n)*G.W,s.r.rand(n)*G.H*s.yh]; s.sp=s.r.rand(n)*6; s._pt={}
    def ground(s,t):
        p=s.pulse(t); k=s.P.key; v=s.glow(t,.5,s.yh+.05,.8,.20,(.16+.20*k)*(1+.2*p),.02+.05*k,.05) if s.dk else s.glow(t,.5,.4,.9,.8,.22,.72,.05); x=s.paint(v); z,i=s.fz,s.fi; am=(30+34*p)*G.S; X=G.W/2+i*86*G.S/z+0*t; Y=(s.yh+.01)*G.H+(G.H*(1-s.yh)*1.10)/z**.92-am/z*(np.sin(i*.42+t*.75)+np.sin(z*2.1-t*.9+i*.13)); r=(4.4/z**.62)*G.S; a=np.clip(1.15/z**.75,0,1)*np.clip(1-np.abs(X/G.W-.5)*1.1,.15,1)*(.55+.25*np.sin(i*.42+t*.75)); L=np.zeros_like(x); c=bgr(s.P.gl) if s.dk else 255-bgr(s.P.gl); dots(L,np.c_[X,Y],r*1.5,a*(.85 if s.dk else .5),c)
        if s.dk: dots(L,s.st,1.7*G.S,.35+.25*np.sin(t+s.sp),bgr(s.P.mu)); return x+L
        return np.clip(x-L,0,255)
    def stage(s,cx,cy,r,k,out=0.):
        """rings of points in orbit"""
        L=s.light()
        for j in range(4): n=60+22*j; u=np.arange(n)/n*2*np.pi+s.t*(.10-.045*j); q=r*(.98+.15*j)*(.7+.3*ENTER(clamp(k*1.3-j*.1))); al=(.55-.10*j)*clamp(k*1.6-j*.2)*(1-out)*(.55+.45*np.sin(u*3+s.t*.9+j)); dots(L,np.c_[cx+q*np.cos(u),cy+q*np.sin(u)*(1-.05*j)],(3.2-.4*j)*G.S,al,s.col(s.P.gl if j%2 else s.P.ac))
    def points(s,sh,px):
        k=(sh.key,int(px))
        if k not in s._pt:
            if len(s._pt)>40: s._pt.clear()
            r=sh.relief(px); st=clamp(px*.0185,(7.2 if sh.fill is not None else 6.0)*G.S,10.5*G.S); h_,w_=r['m'].shape; ys=np.arange(0,h_,st*.866); q=[]
            for j,y in enumerate(ys): xs=np.arange((j%2)*st/2,w_,st); q.append(np.c_[xs,np.full(len(xs),y)])
            q=np.concatenate(q); iy,ix=np.minimum(h_-1,q[:,1].astype(int)),np.minimum(w_-1,q[:,0].astype(int)); on_=r['m'][iy,ix]>.5; q,iy,ix=q[on_],iy[on_],ix[on_]; lit=np.clip(.55-.62*(r['nx'][iy,ix]*.5+r['ny'][iy,ix]*.8),.12,1.25); g=np.random.RandomState(len(q)+3); s._pt[k]=(q+[r['x0'],r['y0']],lit,st,g.rand(len(q)),g.rand(len(q)),g.rand(len(q)))
        return s._pt[k]
    def shape(s,sh,cx,cy,px,k,tone='main',dim=0.,out=0.,z=0):
        if k<=0 or out>=1: return
        q,lit,st,r1,r2,r3=s.points(sh,px); e=np.clip(k*1.85-r1*.55-(1-(q[:,1]-q[:,1].min())/max(1,np.ptp(q[:,1])))*.30,0,1); e=1-(1-e)**3; an=r2*6.283; rad_=(130+330*r3)*G.S; T=q*s.z+[cx,cy]; sx=T[:,0]+np.cos(an)*rad_*.8; sy=T[:,1]+np.abs(np.sin(an))*rad_*.9+80*G.S; sw=np.sin(np.pi*e)*34*G.S; X=sx+(T[:,0]-sx)*e+sw*np.cos(an+e*3); Y=sy+(T[:,1]-sy)*e+sw*np.sin(an+e*3)
        if out>0: o=np.clip(out*1.6-r1*.6,0,1)**1.6; X=X+np.cos(an)*150*o*G.S; Y=Y-(120+280*r3)*o*G.S; e=e*(1-o)
        p=s.pulse(s.t,1.8); X=X+np.sin(s.t*1.1+an)*1.1*G.S; Y=Y+np.cos(s.t*.9+an*2)*1.1*G.S; w=(.55+.75*lit*(1+.2*p)); c1=s.col(s.P.gl if tone=='main' else s.P.tone(tone)); c2=s.col(s.P.ln if tone in('main','good') else cmix(s.P.tone(tone),'#FFFFFF' if s.dk else s.P.k0,.35)); m=np.clip(lit-.25,0,1)[:,None]; mass=sh.key[:2] in('l:','cr'); c2=c1 if mass else c2; dots(s.light(),np.c_[X,Y],st*.60*w*(.78 if mass else 1),np.clip(e*(.92 if s.dk else 1.0)*(1-.62*dim)*(.34 if mass else 1.),0,1),c1*(1-m)+c2*m)
    def _glowline(s,p,k0,k,w,tone,a=1.0,tip=True):
        if k<=k0 or a<=0: return
        q,f=sample(p,9.5*G.S); on_=np.clip((k-f)/.03,0,1)*np.clip((f-k0)/.03+1,0,1); dots(s.light(),q,(2.0+w*.42)*G.S,on_*a*(.8+.2*np.sin(s.t*2-f*40)),s.col(s.P.tone(tone)))
        if tip and k<1: x,y,_,_=at(p,k); s.dot(x,y,w*4*G.S,a)
    def word(s,txt,x,y,size,t0,align='l',tone='main',out=None,font=None,**k):
        f=font or s.big; dt=s.t-t0
        if size>100*G.S and dt<1.7 and not out:
            tr=k.get('track',None); tr=s.track if tr is None else tr; sz=fit(txt,f,size,k['maxw'],tr) if k.get('maxw') else size; w=tw(txt,f,sz,tr); ky='w:%s:%s:%d'%(txt,f,sz)
            if ky not in Z._S: Z._S[ky]=Z.Shape(ky,tpath(txt,f,1000,0,0,'l',tr),None,lw=.03); Z._S[ky].fill=xform(Z._S[ky].fill,.001,.001,0,0); Z._S[ky]._u=None
            x0=x-(w if align=='r' else w/2 if align=='c' else 0); a=1-smooth((dt-.95)/.6)
            if a>0 and dt>0: s.shape(Z._S[ky],x0,y,sz,min(1,dt/1.15),tone,dim=(1-a)/.62 if a<1 else 0)
            t0=t0+.62; k['d']=.75; k['rev']='focus'
        return super().word(txt,x,y,size,t0,align,tone,out,font,**k)
    def hmask(s,R,k):
        """the edge of the picture breaks up into dots"""
        x,y,w,h=R; c=15.*G.S; r=mix(0,min(w,h)/2 if abs(w-h)<.12*max(w,h) else 70*G.S,min(1,k*1.5)); X=(np.floor(G.XX/c)+.5)*c; Y=(np.floor(G.YY/c)+.5)*c; dx=np.abs(X-(x+w/2))-(w/2-r); dy=np.abs(Y-(y+h/2))-(h/2-r); d=r-np.hypot(np.maximum(dx,0),np.maximum(dy,0))-np.minimum(np.maximum(dx,dy),0); b=mix(1,96*G.S,smooth(k*1.3)); q=np.clip(d/b,0,1)**.62*.80; u=np.hypot(G.XX-X,G.YY-Y)/c; return np.clip((q-u)*c*.8+.5,0,1)*(d>0)
    def window(s,fr,box,k,al=1.0):
        s.flush(); s.s.flushAndSubmit(); R,z,ox,oy=s.place(box,k); pic=cv2.warpAffine(fr[...,:3],np.float32([[z,0,ox],[0,z,oy]]),(G.W,G.H),flags=cv2.INTER_AREA if z<.9 else cv2.INTER_LINEAR); ky=tuple(round(v,1) for v in R)
        if getattr(s,'_wk',None)!=ky: s._wm=s.hmask(R,k); s._wk=ky
        m=(s._wm*al).astype(np.float32); s.a=bgra(mix8(s.a,pic,m)); s.s,s.cv=on(s.a); s.win=R; return R
    def back(s,fr,gr,k,t): return s.cross(fr,gr,1-k,t)
    def cross(s,fr,gr,k,t):
        """he comes apart into points and the points become the next picture"""
        c=int(round(18*G.S)); h,w=G.H//c+1,G.W//c+1
        if not hasattr(s,'_cr'): g=np.random.RandomState(4); s._cr=g.rand(h,w).astype(np.float32)*.45; fx,fy=(s.face or (G.W*.5,G.H*.4,0))[:2]; Y,X=np.mgrid[0:h,0:w]; dd=np.hypot(X*c-fx,Y*c-fy); s._cr=s._cr+(1-dd/dd.max())*.50; s._cu=np.hypot((G.XX%c)-c/2,(G.YY%c)-c/2)/c
        e=np.clip((k*1.95-s._cr)/.95,0,1).astype(np.float32); r=.76*(1-e*e*(3-2*e)); sm=cv2.resize(cv2.copyMakeBorder(fr[...,:3],0,h*c-G.H,0,w*c-G.W,cv2.BORDER_REFLECT),(w,h),interpolation=cv2.INTER_AREA); big=lambda a:np.repeat(np.repeat(a,c,0),c,1)[:G.H,:G.W]; R_=big(r); m=np.clip((R_-s._cu)*c*.8+.5,0,1).astype(np.float32); f=np.clip((big(e)-.02)/.16,0,1)[...,None]; x=fr[...,:3].astype(np.float32)*(1-f)+big(sm).astype(np.float32)*f*1.08; return mix8(gr,u8(x),m)
class Dun(World):
    """a landscape of fine level lines that swells into things"""
    key='dun'; name='Xarriiqaha dunta'; caps='line'; reveal='rise'; pairs=[('big-shoulders-display-800','rethink-sans-500',None),('archivo-900','archivo-600',None),('sofia-sans-condensed-900','sofia-sans-condensed-600',None)]; track=-.01; rad=24
    def init(s): s.ph=s.r.rand()*6; s.sp=(15.5 if G.TALL else 13.5)*G.S; s.hs=[]
    def start(s,t): s.t=t; s.L=None; s.H_=np.zeros((G.H//2,G.W//2),np.float32); s.T_=np.zeros((G.H//2,G.W//2,2),np.float32); s.open=True; s.drawn=False; s.hs=[]; s.a=np.zeros((G.H,G.W,4),np.uint8); s.a[...,3]=255; s.s,s.cv=on(s.a)
    def hush(s,x0,y0,x1,y1,a=1.0): s.hs.append((x0,y0,x1,y1,a))
    def collect(s,fn):
        s.gather=True; keep=(s.a,s.s,s.cv); s.a=np.zeros((8,8,4),np.uint8); s.s,s.cv=on(s.a)
        try: fn()
        finally: s.gather=False; s.a,s.s,s.cv=keep; s.L=None; s.log=[] if getattr(s,'log',None) is not None else None
        s.flush(); s.drawn=True
    def flush(s):
        if getattr(s,'gather',False): return
        if getattr(s,'open',False):
            s.open=False; t=s.t; p=s.pulse(t); k=s.P.key; n=noise(31+s.seed%9,t*2.4,2,3); n2=noise(17,t*1.8,4,2); ter=(n**2.2*.95+n2*.10); hs=np.zeros((G.qh,G.qw),np.float32)
            for x0,y0,x1,y1,a in s.hs: dx,dy=np.maximum(np.maximum(x0-G.qx*G.W,G.qx*G.W-x1),0),np.maximum(np.maximum(y0-G.qy*G.H,G.qy*G.H-y1),0); hs=np.maximum(hs,a*(1-sstep(0,190*G.S,np.hypot(dx,dy))))
            ter=ter*(1-.80*hs)*(150+40*p)*G.S; T=cv2.resize(ter.astype(np.float32),(G.W,G.H),interpolation=cv2.INTER_CUBIC); O=cv2.resize(s.H_,(G.W,G.H),interpolation=cv2.INTER_LINEAR); H=T*(1-np.clip(O/(24*G.S),0,.85))+O; ph=(G.YY+H)/s.sp; f=np.abs(ph-np.floor(ph)-.5)*2; sl=cv2.Sobel(cv2.GaussianBlur(H,(0,0),2),cv2.CV_32F,0,1,ksize=3)/8; den=np.clip(1+sl,.35,2.6); wd=1.9*G.S/s.sp*2*den; cov=np.clip((wd-f)*s.sp*.5/np.maximum(den,.6)+.5,0,1); hush=cv2.resize(hs,(G.W,G.H)); acc=cv2.resize(s.T_,(G.W,G.H),interpolation=cv2.INTER_LINEAR); up_=np.clip(T/(120*G.S),0,1); b=np.clip(.34+.62*up_+.26*np.clip(sl,-1,1),.12,1.)*(1-.62*hush)
            if s.dk: bg=s.paint(s.glow(t,.5,.55,.8,.6,(.10+.26*k)*(1+.2*p),.02+.04*k,.05)); c=s.P.lut[(np.clip(.34+.60*b,0,1)*255).astype(np.uint8)]; ob=np.clip(acc[...,0:1],0,1); ac=np.clip(acc[...,1:2],0,1); c=c*(1-ob)+(bgr(s.P.ln)*(1-ac)+bgr(s.P.ac)*ac)*ob; A=(cov*np.clip(.34+b*.85+acc[...,0]*.6,0,1)*(1-.45*hush))[...,None]; x=bg*(1-A)+c*A
            else: bg=s.paint(s.glow(t,.4,.35,.9,.8,.22,.70,.05)); ob=np.clip(acc[...,0:1],0,1); ac=np.clip(acc[...,1:2],0,1); c=bgr(s.P.gl)*(1-ob)+(bgr(s.P.k0)*(1-ac)+bgr(s.P.ac)*ac)*ob; A=(cov*np.clip(.22+b*.55+acc[...,0]*.6,0,1)*(1-.5*hush))[...,None]; x=bg*(1-A)+c*A
            s.a=bgra(u8(x)); s.s,s.cv=on(s.a)
        super().flush()
    def light(s):
        if getattr(s,'gather',False): return np.zeros((8,8,3),np.float32)
        if getattr(s,'open',False): s.flush()
        return super().light()
    def shape(s,sh,cx,cy,px,k,tone='main',dim=0.,out=0.,z=0):
        if k<=0 or out>=1: return
        if not s.open:
            if getattr(s,'drawn',False): return
            return Xariiq.shape(s,sh,cx,cy,px,k,tone,dim,out,z)
        r=sh.relief(px,.10 if sh.fill is not None else None); e=float(SOFT(clamp(k)))*(1-float(SOFT(clamp(out)))); a=e*(1-.55*dim); z=s.z; M=np.float32([[.5*z,0,(cx+r['x0']*z)/2],[0,.5*z,(cy+r['y0']*z)/2]]); sz=(G.W//2,G.H//2); hh=cv2.warpAffine(r['h'],M,sz,flags=cv2.INTER_AREA); m=cv2.warpAffine(r['m'],M,sz,flags=cv2.INTER_AREA); amp=clamp(px*.075,17*G.S,52*G.S)*a; s.H_=np.maximum(s.H_,hh*amp); s.T_[...,0]=np.maximum(s.T_[...,0],m*a); s.T_[...,1]=np.maximum(s.T_[...,1],m*a*(1. if tone in('acc','bad') else 0.))
    def _glowline(s,p,k0,k,w,tone,a=1.0,tip=True): s.flush(); Xariiq._glowline(s,p,k0,k,w*.8,tone,a,tip)
    def wpath(s,R,k):
        x,y,w,h=R
        if w<G.W*.9: return super().wpath(R,k)
        n=140; u=np.linspace(0,1,n); e=min(1,k*1.4); q=(np.sin(u*7+s.t*.35+s.ph)+.6*np.sin(u*15-s.t*.5)+.35*np.sin(u*31+s.t*.6))*15*G.S*e; top=y+q*(1 if y>4 else 0); s.ridge=np.c_[x+u*w,top]; return poly(np.vstack([s.ridge,[[x+w,y+h],[x,y+h]]]),True)
    def over(s,p,R,k,al):
        a=clamp(k*1.6)*al
        if R[2]>=G.W*.9 and R[1]>4: s._line(poly(s.ridge),4.2,a)
        else: s.cv.drawPath(p,stroke(s.P.ln if s.dk else s.P.k0,2.4*G.S,.8*a))
    def _line(s,q,w,a): s.dk and s.cv.drawPath(q,stroke(s.P.gl,w*4*G.S,.5*a,MaskFilter=bmask(9*G.S),BlendMode=PLUS)); s.cv.drawPath(q,stroke(s.P.ac2 if s.P.two and s.dk else s.P.ln if s.dk else s.P.k0,w*G.S,a))
    def back(s,fr,gr,k,t): return s.cross(fr,gr,1-k,t)
    def cross(s,fr,gr,k,t):
        """his picture is combed into lines, the lines settle into the land"""
        e=smooth(clamp(k/.40)); q=smooth(clamp((k-.46)/.54)); g=cv2.GaussianBlur(cv2.cvtColor(fr[...,:3],cv2.COLOR_BGR2GRAY),(0,0),5*G.S).astype(np.float32)/255; am=(96*(1-smooth(clamp((k-.30)/.55))))*G.S*e; ph=(G.YY+g*am)/s.sp; f=np.abs(ph-np.floor(ph)-.5)*2; cov=np.clip((.42-f)*s.sp*.5+.5,0,1); c=fr[...,:3].astype(np.float32)*1.15+10; bg=c*.10 if s.dk else 255-(255-c)*.12; x=bg*(1-cov[...,None])+c*cov[...,None]; return mix8(mix8(fr,u8(x),e),gr,q)
def _lens(c):
    """things, stages, points and threads are seen through the camera"""
    ras=c.__name__ in('Habeen','Maalin','Khad','Galaas','Xiddig','Dun')
    def wrap(n,o):
        def shape(s,sh,cx,cy,px,k,tone='main',dim=0.,out=0.,z=0):
            if s._in: return o(s,sh,cx,cy,px,k,tone,dim,out,z)
            x,y,q=s.eye(cx,cy,dim); s._in=True; s.z=q if ras else 1.
            try: return o(s,sh,x,y,px if ras else px*q,k,tone,dim,out,z)
            finally: s._in=False; s.z=1.
        def stage(s,cx,cy,rd,k,out=0.):
            if s._in or c.__name__ in('Galaas','Khad'): return o(s,cx,cy,rd,k,out)
            x,y,q=s.eye(cx,cy,.25); s._in=True
            try: return o(s,x,y,rd*q,k,out)
            finally: s._in=False
        def dot(s,x,y,rd,a=1.0,tone='main'):
            if s._in: return o(s,x,y,rd,a,tone)
            x,y,q=s.eye(x,y); s._in=True
            try: return o(s,x,y,rd*q,a,tone)
            finally: s._in=False
        def threads(s,pts,al,wd,tone='main',mixto=None):
            if not s._in: z,dx,dy,cx,cy=s.cam; pts=(np.asarray(pts,np.float32)-[cx,cy])*z+[cx+dx,cy+dy]
            return o(s,pts,al,wd,tone,mixto)
        return {'shape':shape,'stage':stage,'dot':dot,'threads':threads}[n]
    for n in('shape','stage','dot','threads'):
        if n in c.__dict__: setattr(c,n,wrap(n,c.__dict__[n]))
for _c in (World,Xariiq,Habeen,Nal,Maalin,Galaas,Khad,Xiddig,Dun): _lens(_c)
ALL={w.key:w for w in (Xariiq,Habeen,Nal,Maalin,Galaas,Khad,Xiddig,Dun)}
def make(key,P,seed=0,pair=None): return ALL[key](P,seed,pair)
