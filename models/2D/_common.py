from vp import *; from tl import TL,FPS
import tl
FOOT={}
def footage(key,T,f):
    """speaker frame (BGR 1080x1920) for cleaned frame f"""
    i=T.src[max(0,min(T.n-1,f))]+1; k=(key,i)
    if k not in FOOT:
        FOOT.clear(); a=cv2.imread('f%s/%05d.jpg'%(key,i))
        if key=='b' and 675<=i<=686:   # a glitch effect sits in the source here: replaced by a soft dissolve
            u=(i-674)/13.; u=u*u*(3-2*u); a=cv2.addWeighted(cv2.imread('fb/00674.jpg'),1-u,cv2.imread('fb/00687.jpg'),u,0)
        if a.shape[1]!=W: h=round(a.shape[0]*W/a.shape[1]); a=cv2.resize(a,(W,h),interpolation=cv2.INTER_CUBIC)[(h-H)//2:(h-H)//2+H]
        FOOT[k]=a
    return FOOT[k]
def bgra(a): return np.dstack([a,np.full(a.shape[:2],255,np.uint8)]) if a.shape[2]==3 else a
def on(a):
    """canvas over an existing BGRA array"""
    s=skia.Surface(a,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType); return s,s.getCanvas()
def blend(a,b,m):
    """a*(1-m)+b*m, m float (H,W) or scalar"""
    if np.isscalar(m):
        return cv2.addWeighted(a[...,:3],1-m,b[...,:3],m,0)
    m3=cv2.merge([m,m,m]).astype(np.float32); return cv2.convertScaleAbs(a[...,:3].astype(np.float32)*(1-m3)+b[...,:3].astype(np.float32)*m3)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
LN=(('lnum',True),('kern',True),('liga',True))
PILL=dict(g=('#6C3BFF','#C21BD6'),glow='#8A3BFF',ga=.55,txt=None)
def capt(cv,lines,t,y,size=52,fn='montserrat-600-normal',kf=None,kc='#FFC98A',ks=1.0,c='#FFFFFF',hold=.18,maxw=930,mode='wave',cx=W/2,alpha=1.0,gap=.27,shadow=.62,pill=False):
    """caption lines: [[ (word,t0,t1,key) ... ]]; letters drop in as they are said, the next line replaces the last"""
    for li,L in enumerate(lines):
        a=L[0][1]-.06; b=lines[li+1][0][1]-.06 if li+1<len(lines) else 1e9; e=min(b,L[-1][2]+.85)
        if not a<=t<e: continue
        runs=[(w,kf if (k and kf) else fn,size*(ks if k else 1),kc if k else c,t0,t1) for w,t0,t1,k in L]; ws=[tw(w,f,s,0,LN) for w,f,s,_,_,_ in runs]; sp=size*gap*(1.35 if pill else 1); tot=sum(ws)+sp*(len(ws)-1); z=min(1,maxw/tot); x=cx-tot*z/2
        ex=1-P(t,e-.13,.13,LIN); cv.save(); cv.translate(x,y); cv.scale(z,z); X=0
        for (w,f,s,col,t0,t1),ww,k_ in zip(runs,ws,[q[3] for q in L]):
            if pill and k_:
                q=P(t,t0-.07,.42,OUT)*ex*alpha
                if q>0: g=skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(X-s*.26,-s*.90,X-s*.26+(ww+s*.52)*mix(.35,1,P(t,t0-.07,.42,OUT)),s*.32),s*.36,s*.36); cv.drawRRect(g,fill(PILL['glow'],PILL['ga']*q,MaskFilter=blurmask(16))); cv.drawRRect(g,skia.Paint(AntiAlias=True,Alphaf=q,Shader=lin((X,0),(X+ww,0),list(PILL['g']))))
            gl,_=glyphs(w,f,s,X,0,'l',0,LN); n=len(gl); d=min(t1-t0,.5); onp=pill and k_ and PILL['txt']; col=PILL['txt'] if onp else col
            for i,g in enumerate(gl):
                k=P(t,t0-.05+d*.75*i/max(1,n),.34,OUT)
                if k<=0: continue
                gp=gpath(f,g[0])
                if gp is None: continue
                cv.save(); cv.translate(g[2],g[3]-(1-k)*22); cv.scale(s/1000,s/1000); al=k*ex*alpha
                if not onp: cv.drawPath(gp,fill('#05030A',shadow*al,MaskFilter=blurmask(150))); cv.save(); cv.translate(0,34); cv.drawPath(gp,fill('#05030A',shadow*.8*al,MaskFilter=blurmask(42))); cv.restore()
                cv.drawPath(gp,fill(col,al)); cv.restore()
            X+=ww+sp
        cv.restore()
def pick(T,spec,keys=()):
    """spec: list of caption lines 'word word [key] ..' matched in order against the word list from index i0"""
    pass
def porthole(cv,cx,cy,R,al=1.0,rim=58,bolts=12,ang=0.):
    """steel ship's window ring with violet rim light and a warm side"""
    if al<=0: return
    layer(cv,al); 
    ring=lambda a,b:skia.Op(circ(cx,cy,b),circ(cx,cy,a),skia.PathOp.kDifference_PathOp)
    cv.drawPath(ring(R-2,R+rim+14),fill('#04030A',.75,MaskFilter=blurmask(26)))
    sw=skia.GradientShader.MakeSweep(cx,cy,[ci(c) for c in ('#5B4FB0','#F0B97A','#8E7FE0','#2A2163','#191240','#4A3F9C','#C9BEFF','#7467CC','#2A2163','#5B4FB0')],[0,.07,.16,.28,.42,.55,.66,.76,.90,1])
    cv.drawPath(ring(R,R+rim),skia.Paint(AntiAlias=True,Shader=sw)); cv.drawPath(ring(R,R+rim),skia.Paint(AntiAlias=True,Shader=rad((cx,cy),R+rim,[('#05030F',.85),('#05030F',.05),('#FFFFFF',.10),('#05030F',.55)],[R/(R+rim),(R+rim*.25)/(R+rim),(R+rim*.6)/(R+rim),1])))
    cv.drawCircle(cx,cy,R+rim-1,stroke('#D9D0FF',2,.55)); cv.drawCircle(cx,cy,R+1.5,stroke('#0A0720',5,.9)); cv.drawCircle(cx,cy,R+6,stroke('#CFC4FF',1.6,.55))
    for i in range(bolts):
        a=ang+2*math.pi*i/bolts; x,y=cx+(R+rim*.55)*math.cos(a),cy+(R+rim*.55)*math.sin(a); r=rim*.17
        cv.drawCircle(x,y+2,r+2.5,fill('#05030F',.65)); cv.drawCircle(x,y,r,skia.Paint(AntiAlias=True,Shader=rad((x-r*.35,y-r*.4),r*1.7,['#F1EAFF','#8E80DE','#2A2163'],[0,.45,1]))); cv.drawLine(x-r*.55,y,x+r*.55,y,stroke('#1A1240',1.8,.8))
    cv.restore()
def circ(x,y,r): p=skia.Path(); p.addCircle(float(x),float(y),float(r)); return p
def leader(cv,x0,y0,x1,y1,k,c='#FFC98A',w=2.2):
    """thin annotation line with a small ring at the start"""
    if k<=0: return
    p=skia.Path(); p.moveTo(x0,y0); p.lineTo(x1,y1); r=6*min(1,k*2.2); cv.drawCircle(x0,y0,r,stroke(c,w)); cv.drawCircle(x0,y0,r*.38,fill(c)); d=math.hypot(x1-x0,y1-y0); s=(r+1)/d; cv.drawPath(trim(p,s,mix(s,1,DRAW(k))),stroke(c,w,.95))
def cap_lines(T,t0,spec):
    """spec: list of lines; tokens in order of speech from the first word at/after t0. '[x]' = key word, 'x*6' = x covers six spoken words"""
    i=next(k for k,(x,a,b) in enumerate(T.w) if a>=t0-.02); out=[]
    for ln in spec:
        L=[]
        for tok in ln.split():
            n=1; 
            if '*' in tok: tok,n=tok.split('*'); n=int(n)
            key=tok.startswith('['); tok=tok.strip('[]').replace('~',' '); L.append((tok,T.w[i][1],T.w[i+n-1][2],key)); i+=n
        out.append(L)
    return out

def blurdis(a,b,k,sig=22,dim=.35):
    """outgoing picture melts (blur + dim) while the next one comes in sharp"""
    if k<=0: return a[...,:3]
    if k>=1: return b[...,:3]
    x=a[...,:3]; q=min(1,k*1.5)
    if q>.02: x=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA); x=cv2.GaussianBlur(x,(0,0),.3+sig*q/4); x=cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC) if q>.25 else cv2.addWeighted(a[...,:3],1-q*4,cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC),q*4,0)
    x=cv2.convertScaleAbs(x,alpha=1-dim*q); return cv2.addWeighted(x,1-k,b[...,:3],k,0)
