"""Nalka Gudaha: a blue room with light in it, bodies as dark shapes with a line of light, handwriting like neon: what goes on inside a person."""
from studio.blad import *; from studio.blad import _stars,_fillpoly,_live,_frame,_photo
from studio import old as O
from studio.skill import Skill
FG,HK='familjen-grotesk-700','hanken-grotesk-700'
SK=Skill('nalka-gudaha','Nalka Gudaha','2D',('hanken-grotesk-700','familjen-grotesk-700'),'plain',accent='#8FDCFF',run=1,rs=1.,first=1.6,
  look='drawn: a deep blue to cyan room with light in it; people as dark shapes with a fine white line of light round them, light inside the chest and the head; handwriting that shines like a neon tube; red only for what hurts',
  good='the mind, feelings, worry, sleep, relations, who you are, advice for the soul',second=('#6FE0CF',),colours='the light takes your first cold colour (blue, green, violet); red stays for what hurts',place=sheet_,
  into=(circle((540,900),'#CFEFFF',10.),1.3),turn=lambda F,i:((soft(22),1.10) if i%3 else (circle(((690,820),(400,1000))[i//3%2] if F.tall else ((1180,540),(760,540))[i//3%2],'#CFEFFF',9.),1.25)))
pic=SK.pic; SMP=skia.SamplingOptions(skia.CubicResampler.Mitchell()); GO=bez(.45,.0,.25,1.); DRIFT=bez(.35,.1,.45,1.); RED='#FF5E6C'
def tone(F):
    g=cold_(F,'#8FDCFF'); q=[F.tint(c,F.two.index(b[0]),.9) if F.two and (b:=[c_ for c_ in F.two if lch(c_)[1]>.03 and 150<lch(c_)[2]<315]) else c for c in ('#1787BE','#0B5E92','#063052','#021224')]; return Tone(n='neon',bg=q,glow=g,ink='#FFFFFF',acc=RED,body='#03101E',warm='#E6F8FF',low='#063052',f=(FG,HK),h=232.)
def txt_(cv,s,f,z,x,y,pt,al='l',tr=0.): cv.drawPath(tpath(s,f,z,x,y,al,tr),pt)
def neon(S,B,pa,w=5.,k=1.,c=None,core='#FFFFFF'):
    """a line that shines"""
    c=c or B.T.glow; S.lt.drawPath(pa,stroke(c,w*1.7,.62*k)); S.cv.drawPath(pa,stroke(core,w,k))
def bust(name,z,x,y,cut=-.60,flip=False):
    """a head with shoulders as a closed line: z pixels for one head height, x the middle, y the lower edge"""
    Q=np.array(people_()[name],float); Q=Q[Q[:,1]>=cut] if name=='side' else Q; return Q*([-z if flip else z,-z] if name=='side' else [z,z])+[x,y+(cut*z if name=='side' else 0)]
def bodyfill(cv,B,pa,y0,y1): C=B.T; cv.drawPath(pa,fill('#000000',.42,MaskFilter=bmask(34))); cv.drawPath(pa,skia.Paint(AntiAlias=True,Shader=lin((0,y0),(0,y1),[cmix(C.bg[2],C.body,.15),cmix(C.bg[3],C.body,.5),C.body],[0,.5,1])))
def tangle(cx,cy,R,t,N=70,m=110,seed=0.,wild=1.):
    """a knot of threads that turns in itself: (N,m,2)"""
    s=np.linspace(0,1,m)[None]; i=np.arange(N)[:,None]/N; b=np.floor(i*4); w=i*4-b; a=2*np.pi*(s*1.55+b*.27)+w*.55+seed; k=t*.72; x=.60*np.cos(a+k*.7+b)+.40*np.cos(2.31*a-k+b*1.7+w*1.3)+.16*wild*np.sin(4.1*a+k*1.3+w*2); y=.60*np.sin(1.27*a-k*.5+b*2.1)+.40*np.sin(2.05*a+k*.8+w*1.5)+.15*wild*np.cos(3.7*a-k*1.1+b); return np.stack([cx+x*R,cy+y*R],-1)
def threads(S,z,cols,al=.22,w=1.3,cut=None):
    """many fine lines with light"""
    n=len(cols); m=z.shape[1]
    for j,c in enumerate(cols):
        P_=skia.Path(); [P_.addPoly([skia.Point(float(a),float(b)) for a,b in q[:max(2,int(m*(cut if cut is not None else 1.)))]],False) for q in z[j::n]]; S.lt.drawPath(P_,stroke(c,w,al)); S.cv.drawPath(P_,stroke(c,w,al))
def words(B,S,p,t,t1,line=True,ty=None,size=None,side='l',mw=None):
    """the large neon word and its small line, in the place the format gives"""
    W,H,C=B.W,B.H,B.T; w,l=p.o.get('word') or '',p.o.get('line') or ''
    if B.tall: y=ty or H*(.215 if l else .195); w and B.script(S,w,W/2,y,size or 250,t,t1-.05,1.1,W*.84); l and big_(S.cv,l,C.f[1],fit(l,C.f[1],62,W*.84),W/2,y+H*.062,t,max(t1+.4,p.T('line',.6)),C.ink,'c',shade=.4)
    else: y=ty or H*.42; w and B.script(S,w,W*.06,y,size or 270,t,t1-.05,1.1,mw or W*.42,'l'); l and big_(S.cv,l,C.f[1],fit(l,C.f[1],66,mw or W*.40),W*.066,y+H*.13,t,max(t1+.4,p.T('line',.6)),C.ink,'l',shade=.4)
def _front(): return np.array(people_()['front'])
def _inside(N=176,m=56):
    """the ways of the light inside a body, from the chest to the edge; units = one head"""
    r=np.random.RandomState(4); F_=_front(); i=np.linspace(8,len(F_)-9,N).astype(int); k=.80+.185*r.rand(N)**.6; O=[]; s=np.linspace(0,1,m)[:,None]
    for (x,y),q in zip(F_[i],k):
        if y<-.45: c=np.array([-.0,-.962]); e=c+(np.array([x,y])-c)*q; p1=np.array([np.clip(e[0]*.16,-.17,.17),-.29]); p2=np.array([e[0]*.62,min(-.619,e[1]+.28)])
        else: c=np.array([0,.183]); e=c+(np.array([x,y])-c)*q; p1=np.array([e[0]*.34,-.178*(1 if y<.132 else .2)]); p2=e+np.array([-e[0]*.30,-.112])
        O.append(3*(1-s)**2*s*p1+3*(1-s)*s*s*p2+s**3*e)
    return np.array(O),r.rand(N),r.rand(N)
@pic('what is inside a person: the soul, faith in oneself, character, who you really are, feelings, strength','the outline of a person is drawn in light; in the chest a light goes on and runs through the whole body',least=3.0,word=('gudaha',12),line=('',26),group='qof',snd=(('word','shimmer-short-soft',-.1,-11.),))
def gudaha(B,p):
    W,H,C=B.W,B.H,B.T; s=412. if B.tall else 432.; hc=np.array([W/2,H*.655] if B.tall else [W*.700,H*.755]); O=_front()*s+hc; t1=min(p.T('word',.35),p.end-1.65); T_,r1,r2=_inside(); N,m=T_.shape[:2]; u=np.linspace(0,1,m)[None]; v_=np.linspace(0,1,60)[:,None]; O=np.vstack([np.array([O[0][0]-6,H+50])*(1-v_)+O[0]*v_,O,O[-1]*(1-v_)+np.array([O[-1][0]+6,H+50])*v_]); body=poly([tuple(q) for q in O],True)
    G=[np.where(r1<.34)[0],np.where((r1>=.34)&(r1<.67))[0],np.where(r1>=.67)[0]]; cl=[('#FFFFFF',.62),(cmixs(C.glow,'#FFFFFF',.5),.52),(C.glow,.42)]
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; k=P(t,p.t0+.30,1.7,SOFT); li=P(t,t1-.30,1.7,SOFT); cv.drawPath(body,fill('#000000',.42,MaskFilter=bmask(40))); cv.drawPath(body,skia.Paint(AntiAlias=True,Shader=lin((0,hc[1]-1.6*s),(0,H),[cmix(C.bg[2],C.body,.15),cmix(C.bg[3],C.body,.5),C.body],[0,.5,1])))
        if li>0:
            q=T_*s+hc; am=np.sin(np.pi*u)*7; q[...,0]+=am*np.sin(u*7+r1[:,None]*6.28+t*.9); q[...,1]+=am*.7*np.cos(u*6+r2[:,None]*6.28+t*.7); st=np.linspace(0,1,12); al=lambda b:[b*(1-.60*x**1.2)*(.55+.45*max(0,math.cos(2*math.pi*(x*1.5-(t-t1)*.55)))**2) for x in st]; n=np.clip(((li*1.45-.35*r2)*m).astype(int),0,m)
            for g,(c,b) in zip(G,cl):
                P_=skia.Path(); [P_.addPoly([skia.Point(float(x),float(y)) for x,y in q[i][:n[i]]],False) for i in g if n[i]>2]; pa=stroke(c,1.7); pa.setShader(rad(tuple(hc),1.75*s,[(c,a) for a in al(b)],list(st))); lt.drawPath(P_,pa); cv.drawPath(P_,pa)
            f=li*(1+.05*math.sin(t*3.6)); [lt.drawCircle(*map(float,hc),R,skia.Paint(Shader=rad(tuple(hc),R,[(c,a*f),(c,a*.35*f),(c,0.)],[0,.45,1]))) for R,c,a in ((s*.62,C.glow,.62),(s*.27,'#FFFFFF',1.))]; cv.drawCircle(*map(float,hc),s*.085*f,fill('#FFFFFF',li,MaskFilter=bmask(7)))
        if k>0:
            pa=poly([tuple(q) for q in O[:max(3,int(len(O)*k))]]); lt.drawPath(pa,stroke(C.glow,8.,.60)); cv.drawPath(pa,stroke('#FFFFFF',5.4)); x,y=O[min(len(O)-1,int(len(O)*k))]; k<1 and lt.drawCircle(float(x),float(y),13,fill('#FFFFFF'))
        ink=C.ink if C.dark else C.body
        if B.tall: p.o['line'] and big_(cv,p.o['line'],C.f[1],fit(p.o['line'],C.f[1],66,W*.84),W/2,H*.080,t,p.t0+.55,ink,'c',shade=.4 if C.dark else 0); B.script(S,p.o['word'],W/2,H*(.218 if p.o['line'] else .185),260,t,t1-.05,1.15,W*.80)
        else: p.o['line'] and big_(cv,p.o['line'],C.f[1],fit(p.o['line'],C.f[1],70,W*.40),W*.055,H*.32,t,p.t0+.55,ink,'l',shade=.4 if C.dark else 0); B.script(S,p.o['word'],W*.06,H*.56,290,t,t1-.05,1.15,W*.38,'l')
        return B.out(S,B.bg((hc[0]/W,(hc[1]-s*.55)/H),1.0 if B.tall else .66),.50,.55,1.0)
    return paint
_WN=(-4.4,.15,1.95,1.25,3.45); _DL=(.80,-.335,.20)
class _Eye:
    """an eye in a room: x right, y up, z into the picture (metres)"""
    def __init__(s,p,l,k,cx,cy): s.p=np.array(p,float); f=np.array(l,float)-s.p; s.f=f/np.linalg.norm(f); r=np.cross([0,1,0],s.f); s.r=r/np.linalg.norm(r); s.u=np.cross(s.f,s.r); s.k,s.cx,s.cy=k,cx,cy
    def __call__(s,q): q=np.atleast_2d(np.asarray(q,float))-s.p; z=q@s.f; return np.c_[s.cx+q@s.r/z*s.k,s.cy-q@s.u/z*s.k],z
    def rays(s,w,h,sc): X,Y=np.meshgrid((np.arange(w,dtype=np.float32)+.5)*sc,(np.arange(h,dtype=np.float32)+.5)*sc); a,b=(X-s.cx)/s.k,-(Y-s.cy)/s.k; return [np.float32(s.r[i])*a+np.float32(s.u[i])*b+np.float32(s.f[i]) for i in range(3)]
def _window(x,y,z,soft=.0):
    """how much light of the window reaches these points"""
    t=(x-_WN[0])/_DL[0]; yy=y-_DL[1]*t; zz=z-_DL[2]*t; e=.018+soft*t; o=1.
    for v,a,b in ((zz,_WN[1],_WN[2]),(yy,_WN[3],_WN[4])): g=np.clip((v-a)/e+.5,0,1)*np.clip((b-v)/e+.5,0,1); d=(b-a)/3; q=np.abs((v-a)/d-np.round((v-a)/d))*d; o=o*g*np.where((v>a+d*.5)&(v<b-d*.5),np.clip((q-.035)/e+.5,0,1),1.)
    return o*(t>0)
@pic('alone, at night, to think, sadness, doubt, waiting, a quiet moment, somebody nobody asks about','a dark room; the light of one window falls on the floor, somebody sits alone in it',least=2.8,word=('keligaa',12),line=('',24),group='dareen')
def keli(B,p):
    W,H,C=B.W,B.H,B.T; t1=min(p.T('word',.25),p.end-1.65); tall=B.tall; XP,ZP,ZW=1.42,1.55,4.3; lg=cmixs(C.glow,'#FFFFFF',.35) if C.dark else '#FFF0D6'; hue=C.bg if C.dark else [hx(.60,.105,55.),hx(.36,.070,42.),hx(.215,.045,34.),hx(.115,.024,30.)]; r=np.random.RandomState(3); D_=np.c_[r.rand(240)*7-3.6,r.rand(240)*3.2,r.rand(240)*4.6-1.2]; dm,dh=r.rand(240),r.rand(240)*6.28; n0=cv2.resize(tex.fb(256,sc=4,oc=5,seed=12),(W//4,H//4),interpolation=cv2.INTER_CUBIC); th=[np.array(q) for q in people_()['thinker']]; ch=[np.array(q) for q in people_()['chair']]
    def paint(t):
        k=P(t,p.t0,9.,DRIFT); E=_Eye((mix(.70,1.02,k),1.52,mix(-5.0,-4.6,k)),(mix(.82,1.06,k),1.40,3.),1760,W*.47,H*.60) if tall else _Eye((mix(-.35,.10,k),mix(1.55,1.50,k),mix(-5.0,-4.55,k)),(mix(.05,.16,k),mix(1.42,1.38,k),3.),1500,W*.5,H*.53); w,h=W//4,H//4; d=E.rays(w,h,4.); a,b,c=[float(v) for v in E.p]; tf=np.where(d[1]<-1e-4,-b/np.minimum(d[1],-1e-4),1e6); tw_=np.where(d[2]>1e-4,(ZW-c)/np.maximum(d[2],1e-4),1e6); wall=tw_<tf; hit=np.minimum(tf,tw_); on_=P(t,p.t0+.2,1.6,SOFT)
        be=np.zeros((h,w),np.float32); n=24; j=(tex.fb(64,sc=30,oc=1,seed=2)[np.arange(h)%64][:,np.arange(w)%64])
        for i in range(n): u=1.6+(i+j)/n*7.4; q=_window(a+d[0]*u,b+d[1]*u,c+d[2]*u,.012); be+=q*(u<hit)*(b+d[1]*u>0)
        be=cv2.GaussianBlur(be/n*7.4,(0,0),1.6); X,Y,Z=a+d[0]*hit,b+d[1]*hit,c+d[2]*hit; fall=np.exp(-((X+1.4)/4.6)**2)*np.where(wall,np.exp(-((Y-.9)/2.6)**2),np.exp(-((Z-2.2)/3.4)**2)); base=np.where(wall[...,None],bgr(hue[1]),bgr(hue[2])).astype(np.float32); im=base*(.20+.72*fall)[...,None]*(.84+.32*n0)[...,None]; im*=np.where(wall,1,np.clip((Z+3.2)/4.2,.15,1))[...,None]; im*=(1-.32*(np.exp(-np.abs(Z-ZW)*7)*(~wall)+np.exp(-np.maximum(Y,0)*9)*wall))[...,None]; im+=be[...,None]*np.float32(bgr(hue[0]))*.42*on_; S=B.sheet(); w2,h2=S.W,S.H; im=cv2.resize(im,(w2,h2),interpolation=cv2.INTER_CUBIC)
        dd=E.rays(w2//2,h2//2,2./B.q); tf=np.where(dd[1]<-1e-4,-b/np.minimum(dd[1],-1e-4),1e6); fl=_window(a+dd[0]*tf,0.,c+dd[2]*tf,.006)*(tf<1e5)*(c+dd[2]*tf<ZW); fl=cv2.resize(fl.astype(np.float32),(w2,h2),interpolation=cv2.INTER_LINEAR); sh=Sheet(w2,h2); sh.cv.scale(B.q,B.q)
        for q in th+ch: g=np.c_[XP+q[:,0]+q[:,1]*2.39,np.zeros(len(q)),ZP+q[:,1]*.597]; sh.cv.drawPath(poly([tuple(v) for v in E(g)[0]],True),fill('#FFFFFF',1.,MaskFilter=bmask(3)))
        sh.sa.flushAndSubmit(); fl=fl*(1-.90*sh.a[...,3].astype(np.float32)/255); im+=fl[...,None]*np.float32(bgr(lg))*.80*on_; cv,lt=S.cv,S.lt; q_=E([(XP,0,ZP)]); x0,y0=map(float,q_[0][0]); m=E.k/float(q_[1][0]); cv.drawOval(skia.Rect.MakeLTRB(x0-.55*m,y0-.045*m,x0+.40*m,y0+.05*m),fill('#000000',.55,MaskFilter=bmask(9)))
        def body(Q,c0,c1,rm):
            P_=skia.Path(); [P_.addPoly([skia.Point(x0+float(v[0])*m,y0-float(v[1])*m) for v in q],True) for q in Q]; cv.drawPath(P_,skia.Paint(AntiAlias=True,Shader=lin((x0-.6*m,y0-1.2*m),(x0+.3*m,y0),[c0,c1]))); B.rim(cv,P_,C.glow if C.dark else '#FFC98A',.75*rm*on_,-7,-3,3.4); B.rim(cv,P_,'#FFFFFF' if C.dark else '#FFF0D6',.95*rm*on_,-2.6,-1.4,1.); return P_
        body(ch,cmix(hue[2],hue[3],.6),hue[3],.5); body(th,cmix(hue[1],hue[3],.72),cmix(hue[3],'#000000',.4),1.)
        g=D_.copy(); g[:,0]+=.10*np.sin(t*.35+dh); g[:,1]=(g[:,1]+t*.018*(.5+dm))%3.2; xy,z=E(g); wi=_window(g[:,0],g[:,1],g[:,2]); [lt.drawCircle(float(x),float(y),(.8+1.9*u)*5/zz,fill(lg,.50*on_*(.5+.5*math.sin(t*1.3+v)))) for (x,y),zz,u,v,o in zip(xy,z,dm,dh,wi) if o>.5 and zz>.8 and 0<x<W and 0<y<H]
        ink='#FFFFFF' if C.dark else '#FFF4E2'; scr=lambda x,y,z,mw,al:B.script(S,p.o['word'],x,y,z,t,t1-.05,1.15,mw,al) if C.dark else big_(cv,p.o['word'],C.f[0],fit(p.o['word'],C.f[0],z*.72,mw),x,y,t,t1,ink,al,shade=.4)
        if tall: scr(W/2,H*.205,290,W*.84,'c'); p.o['line'] and big_(cv,p.o['line'],C.f[1],fit(p.o['line'],C.f[1],64,W*.84),W/2,H*.285,t,p.T('line',.6),ink,'c',shade=.4)
        else: scr(W*.06,H*.36,300,W*.44,'l'); p.o['line'] and big_(cv,p.o['line'],C.f[1],fit(p.o['line'],C.f[1],72,W*.40),W*.066,H*.52,t,p.T('line',.6),ink,'l',shade=.4)
        return B.out(S,im,.35,.45)
    return paint
@pic('thoughts, the mind, the soul, worry and confusion, or calm and clearness; how somebody feels inside','a line of light runs along and lifts into a head; inside it thoughts turn like a storm, or lie quiet',least=3.0,word=('nafta',12),line=('',26),mood=('jahawareer',10),group='fikir')
def madax(B,p):
    W,H,C=B.W,B.H,B.T; tall=B.tall; Zh=560. if tall else 560.; cx=W*(.52 if tall else .70); by=H*.735 if tall else H*.93; Q=np.array(people_()['side']); Q=Q[Q[:,1]>=-.60]*[Zh,-Zh]+[cx,by-.60*Zh]; Q[:,1]=np.minimum(Q[:,1],by); t1=min(p.T('word',.20),p.end-1.9); t2=max(p.t0+1.4,p.T('mood',.5) if False else t1+.5); calm=like(p.o['mood'],'degan')>.7 or like(p.o['mood'],'deggan')>.7 or like(p.o['mood'],'nabad')>.7; n=len(Q); v=np.linspace(0,1,n); flat=np.c_[mix(Q[0,0],Q[-1,0],v),np.full(n,by)]; c=np.array([cx+Zh*.02,by-1.13*Zh]); R=Zh*.355; N=34 if calm else 92; s=np.linspace(0,1,120)[None]; i=np.arange(N)[:,None]/N
    def silk(t):
        if calm: y=(np.arange(N)[:,None]+.5)/N*2-1; x=s*2-1; return np.stack([c[0]+x*R*1.75*np.ones((N,1)),c[1]+(y*1.45+.012*np.sin(6*x+t*.8+y*9))*R],-1)
        b=np.floor(i*4); w=i*4-b; a=2*np.pi*(s*1.55+b*.27)+w*.55; k=t*.72; x=.60*np.cos(a+k*.7+b)+.40*np.cos(2.31*a-k+b*1.7+w*1.3)+.16*np.sin(4.1*a+k*1.3+w*2); y=.60*np.sin(1.27*a-k*.5+b*2.1)+.40*np.sin(2.05*a+k*.8+w*1.5)+.15*np.cos(3.7*a-k*1.1+b); return np.stack([c[0]+x*R*1.06,c[1]+y*R],-1)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; e=np.array([P(t,p.t0+.75+.45*(2*q-1)**2,1.35,GO) for q in v])[:,None]; q=flat*(1-e)+Q*e; x1=mix(-40,W+40,P(t,p.t0+.15,1.5,GO)); L=np.vstack([[[-60,by]],q,[[W+60,by]]]); g=poly([tuple(a) for a in L]+[(W+60,H+60),(-60,H+60)],True); cv.drawPath(g,fill('#000000',.40,MaskFilter=bmask(34))); cv.drawPath(g,skia.Paint(AntiAlias=True,Shader=lin((0,by-1.6*Zh),(0,H),[cmix(C.bg[2],C.body,.10),cmix(C.bg[3],C.body,.4),C.body],[0,.45,1]))); gr=P(t,t2-.35,1.7,SOFT)
        if gr>0:
            z=silk(t); hd=poly([tuple(a) for a in q],True); lt.save(); lt.clipPath(hd,True); cv.save(); cv.clipPath(hd,True); m=z.shape[1]
            for j in range(3): c0=('#FFFFFF',cmixs(C.glow,'#FFFFFF',.45),C.glow)[j]; P_=skia.Path(); [P_.addPoly([skia.Point(float(a),float(b)) for a,b in z[k][:max(2,int(m*clamp(gr*1.35-.35*k/N)))]],False) for k in range(j,N,3)]; pa=stroke(c0,2.1 if calm else 1.25); al=(.62 if calm else .20)*(1-.18*j); pa.setShader(rad(tuple(c),R*1.75,[(c0,al),(c0,al),(c0,0.)],[0,.58,.90])); lt.drawPath(P_,pa); cv.drawPath(P_,pa)
            lt.restore(); cv.restore()
        cv.save(); lt.save(); [a.clipRect(skia.Rect.MakeLTRB(-10,0,x1,H)) for a in (cv,lt)]; pa=poly([tuple(a) for a in L]); lt.drawPath(pa,stroke(C.glow,8.,.60)); cv.drawPath(pa,stroke('#FFFFFF' if C.dark else C.body,5.2)); cv.restore(); lt.restore(); x1<W and lt.drawCircle(x1,by,13,fill('#FFFFFF'))
        ink=C.ink if C.dark else C.body
        if tall: B.script(S,p.o['word'],W/2,H*(.225 if p.o['line'] else .20),260,t,t1-.05,1.15,W*.82); p.o['line'] and big_(cv,p.o['line'],C.f[1],fit(p.o['line'],C.f[1],62,W*.84),W/2,H*.105,t,p.t0+.5,ink,'c',shade=.4 if C.dark else 0)
        else: B.script(S,p.o['word'],W*.06,H*.46,300,t,t1-.05,1.15,W*.42,'l'); p.o['line'] and big_(cv,p.o['line'],C.f[1],fit(p.o['line'],C.f[1],70,W*.42),W*.066,H*.24,t,p.t0+.5,ink,'l',shade=.4 if C.dark else 0)
        return B.out(S,B.bg((cx/W,(by-Zh*.9)/H),1.05 if tall else .70),.48,.5,1.05)
    return paint
@pic('two sides: good and bad, light and dark, peace and trouble, before and after, the one kind of people and the other','the picture is parted by a line of light: morning on one side, storm on the other; somebody stands between them',least=3.0,good=('wanaag',12),bad=('xumaan',12),group='kala')
def labada(B,p):
    W,H,C=B.W,B.H,B.T; tg,tb=p.T('good',.20),p.T('bad',.55); cx=W/2; hz=H*(.63 if B.tall else .74); q=min(1.,B.q); w,h=int(round(W*q)),int(round(H*q)); y,x=np.mgrid[0:h,0:w].astype(np.float32); l=glaze(w,h,[(0.,'#FFFFFF'),(.18,'#DDF5FF'),(.55,'#8FD3F2'),(1.,'#3F9CCB')],(.24,hz/H-.03),.75 if B.tall else .42,3); n=cv2.resize(tex.fb(512,sc=3,oc=6,seed=21,ax=.6,ay=1.7),(w,h),interpolation=cv2.INTER_CUBIC)[...,None]; d=glaze(w,h,[(0.,cmix(C.bg[1],'#3B4A60',.5) if C.dark else '#4A5870'),(.6,'#1B2434'),(1.,'#0A0E18')],(.80,.30),.9,5)*(.55+.95*n); wt=lambda a,c0,c1:None
    for a,c0,c1 in ((l,'#5FB4DC','#1C6A98'),(d,'#141C2A','#05080E')): k=np.clip((y-hz*q)/(h-hz*q),0,1)[...,None]; m=(y>hz*q)[...,None]; a[:]=np.where(m,(bgr(c0)*(1-k)+bgr(c1)*k)*(.94+.12*n),a)
    r=np.random.RandomState(4); G=[(r.rand(),r.rand()**1.5,r.rand(),r.rand()) for _ in range(120)]; bolt=[]; bx,by=W*.80,H*(.10 if B.tall else .04)
    while by<hz-20: bolt.append((bx,by)); by+=26+40*r.rand(); bx+=(r.rand()-.52)*62
    who='w0' if B.r.rand()<.5 else 'm2'; hh=500 if B.tall else 480
    def paint(t):
        e=P(t,p.t0+.3,1.3,SOFT); sx=int(round(w*(.5+.06*math.sin((t-p.t0)*.35)*0))); bg=np.concatenate([l[:,:sx],d[:,sx:]],1).copy(); a=P(t,tb-.35,.9,SOFT); f=max(0.,1-abs((t-tb-.12)/.16))+.6*max(0.,1-abs((t-tb-.42)/.12)); bg[:,sx:]=bg[:,sx:]*(.42+.58*a)*(1+1.2*f); b=P(t,tg-.35,.9,SOFT); bg[:,:sx]*=(.62+.38*b); S=B.sheet(); cv,lt=S.cv,S.lt; sy=hz-W*(.10 if B.tall else .055)-40*b; cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,0,cx,hz)); cv.drawCircle(W*.24,sy,W*(.085 if B.tall else .045),fill('#FFFFFF',.55+.45*b)); cv.restore(); lt.drawCircle(W*.24,sy,W*(.085 if B.tall else .045),fill('#FFFFFF',.5*b))
        for a_,b_,c_,e_ in G:
            y_=hz+8+(H-hz)*b_; x_=W*.24+(a_-.5)*W*(.10+.5*b_); x_<cx-8 and lt.drawRRect(rr(x_-18-30*b_,y_,36+60*b_,2+3*b_,2),fill('#FFFFFF',.5*b*max(0,math.sin(t*(1+c_)+e_*20))))
            if a>0: rx=cx+a_*W*.5; ry=((c_*H+t*(900+500*e_))%(H*1.1)); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(cx,0,W,H)); cv.drawLine(rx,ry,rx-9,ry+44,stroke('#C9DAF0',1.8,.34*a)); cv.restore()
        f>0 and (lt.drawPath(poly(bolt),stroke('#DCE8FF',6,min(1,f))),lt.drawPath(poly(bolt),stroke('#FFFFFF',2.6,min(1,f)))); lt.drawLine(cx,0,cx,H,stroke('#FFFFFF',3.,.85*e)); pa=xform(shade_of(who,hh),1,1,cx,hz+(150 if B.tall else 120)); cv.drawPath(pa,fill('#0B0810')); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,0,cx,H)); B.rim(cv,pa,'#FFFFFF',.5+.5*b,-8,-7,4.); B.rim(cv,pa,'#FFFFFF',.7*b,-3,-3,1.2); cv.restore(); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(cx,0,W,H)); B.rim(cv,pa,'#8FB2E8',.35+.4*a+f*.6,8,-7,4.); cv.restore()
        yb=H*(.20 if B.tall else .24); z=min(fit(p.o['good'],C.f[0],130,W*.42),fit(p.o['bad'],C.f[0],130,W*.42)); big_(cv,p.o['good'],C.f[0],z,W*.25,yb,t,tg,'#06304F','c',shade=0.); big_(cv,p.o['bad'],C.f[0],z,W*.75,yb,t,tb,'#E8EEF8','c',shade=.6); return B.out(S,bg,.4,.35)
    return paint
@pic('he says something himself that counts: his promise, his advice, his question to you (only with the speaker)','his picture becomes a glowing screen in a dark room; his voice sends rings of light over the floor, his word stands above',least=3.0,word=('dhageyso',14),line=('',24),group='isaga',him=True,live=True,wet=LIVE)
def wejiga(B,p):
    W,H,C=B.W,B.H,B.T; t1=p.T('word',.35); tall=B.tall; cw,ch=(W*.80,H*.555) if tall else (W*.50,H*.66); cx,cy=(W/2,H*.500) if tall else (W*.665,H*.455); fy=cy+ch/2+(95 if tall else 90); e0,e1=(C.glow,C.acc) if C.dark else (C.acc,C.warm)
    def paint(t):
        k=_live(B,p,t); u=t-p.t0; S=B.sheet(); cv,lt=S.cv,S.lt; a=P(k,.35,.65,LIN)
        for i in range(26):
            r=(i+(u*.55)%1)*(62 if tall else 74)+130; al=a*max(0.,1-r/(26*(62 if tall else 74)+130))**1.35; al>.01 and (cv.drawOval(skia.Rect.MakeLTRB(cx-r,fy-r*.255,cx+r,fy+r*.255),stroke(cmix(e0,C.bg[1],i/34),mix(4.2,1.6,i/26),al)),i<9 and lt.drawOval(skia.Rect.MakeLTRB(cx-r,fy-r*.255,cx+r,fy+r*.255),stroke(e0,2.4,al*.42)))
        x0,y0,x1,y1=mix(0,cx-cw/2,k),mix(0,cy-ch/2,k),mix(W,cx+cw/2,k),mix(H,cy+ch/2,k); R=skia.Rect.MakeLTRB(x0,y0,x1,y1); rd=mix(0,58,min(1,k*1.6)); q=skia.Path(); q.addRoundRect(R,rd,rd); f=_frame(B,t,k); lt.save(); lt.clipRect(skia.Rect.MakeLTRB(x0-150,y0-150,x1+150,y1+150)); k>.02 and lt.drawPath(q,stroke(e0,20,.55*a,MaskFilter=bmask(16))); lt.restore(); cv.drawPath(q,fill('#000000',.5*a,MaskFilter=bmask(30))); cv.save(); cv.clipPath(q,True); _photo(B,f,cv,x0,y0,x1-x0,y1-y0,k); cv.restore(); pn=stroke(e0,6.,a); pn.setShader(skia.GradientShader.MakeSweep(cx,cy,[skia.Color4f(*[v/255. for v in rgb255(c)],a).toColor() for c in (e0,'#FFFFFF',e0,e1,e0,'#FFFFFF',e0)],[0,.14,.30,.5,.66,.84,1.])); k>.02 and cv.drawPath(q,pn); m=skia.Path(); m.addRoundRect(R,rd,rd); lt.setMatrix(lt.getTotalMatrix()); pc=skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kClear); q2=skia.Path(); q2.addRoundRect(skia.Rect.MakeLTRB(x0+3,y0+3,x1-3,y1-3),rd,rd); lt.drawPath(q2,pc)
        cv.saveLayerAlpha(None,int(255*P(k,.45,.5,LIN)))
        if tall: B.big(S,p.o['word'],W/2,cy-ch/2-(118 if p.o['line'] else 74),150,t,t1,W*.84); p.o['line'] and B.lab(S,p.o['line'],W/2,cy-ch/2-58,t,p.T('line',.6),34,'c',None,W*.8)
        else: B.big(S,p.o['word'],W*.055,H*.50,170,t,t1,W*.33,'l'); p.o['line'] and B.lab(S,p.o['line'],W*.058,H*.58,t,p.T('line',.6),32,'l',None,W*.33)
        cv.restore()
        return B.out(S,B.bg((cx/W,.62),1.05 if tall else .72,stops=[(0.,C.bg[1]),(.42,C.bg[2]),(1.,C.bg[3])] if C.dark else None,key=2),.45,.5)
    return paint
@pic('two ways, two sides, good and bad, what you want and what you need, right and wrong (only with the speaker)','he stands between two fields: quiet lines on one side, a red tangle on the other, a word on each',least=3.2,good=('wanaag',12),bad=('xumaan',12),group='kala',him=True,live=True,wet=LIVE)
def dhexda(B,p):
    W,H,C=B.W,B.H,B.T; tg,tb=p.T('good',.25),p.T('bad',.62); tall=B.tall; a0=H*.265 if tall else W*.31; N=78; s=np.linspace(0,1,150)[None]; j=np.arange(N)[:,None]/N; LX,LY=(W,a0) if tall else (a0,H)
    def calm(t):
        n=30; q=np.arange(n)[:,None]; x=-20+s*(LX+40); y=(LY*.12+q*(LY*.80/n) if tall else LY*.20+q*(LY*.56/n)); return np.stack([np.broadcast_to(x,(n,150)),y+15*np.sin(x/125+t*.9+q*.15)*np.sin(np.pi*(q+1)/(n+1))],-1)
    def tangle(t): b=np.floor(j*4); v=j*4-b; a=2*np.pi*(s*1.55+b*.27)+v*.55; k=t*.75; R=min(LX,LY)*(.40 if tall else .36); x=.60*np.cos(a+k*.7+b)+.40*np.cos(2.31*a-k+b*1.7+v*1.3)+.16*np.sin(4.1*a+k*1.3+v*2); y=.60*np.sin(1.27*a-k*.5+b*2.1)+.40*np.sin(2.05*a+k*.8+v*1.5)+.15*np.cos(3.7*a-k*1.1+b); return np.stack([(W*.775 if tall else W-a0/2)+x*R*1.06,(H-a0*.47 if tall else H*.47)+y*R],-1)
    RD,RD2='#FF6A5E','#C41E33'; dk=C.bg if C.dark else ['#94614A','#603C34','#38221F','#1B0F0E']
    def paint(t):
        k=_live(B,p,t); S=B.sheet(); cv,lt=S.cv,S.lt; g,b=P(t,tg-.35,1.3,SOFT),P(t,tb-.35,1.3,SOFT); c0=(W*.5,a0*.5) if tall else (a0*.45,H*.47); c1=(W*.775,H-a0*.47) if tall else (W-a0/2,H*.47); cv.drawCircle(*c0,LX*.8,skia.Paint(Shader=rad(c0,LX*.8,[(dk[0],.95*g),(dk[1],.5*g),(dk[1],0.)],[0,.5,1]))); cv.drawCircle(*c1,LX*.7,skia.Paint(Shader=rad(c1,LX*.7,[('#6A1420',.80*b),('#3A0C18',.4*b),('#3A0C18',0.)],[0,.5,1])))
        for q,al,cs in ((calm(t),.50*P(t,p.t0+.4,1.4,SOFT),('#FFFFFF',C.glow)),(tangle(t),.25*P(t,p.t0+.7,1.6,SOFT),(RD,'#FF8A7E'))):
            for z in range(2): P_=skia.Path(); [P_.addPoly([skia.Point(float(x),float(y)) for x,y in l],False) for l in q[z::2]]; pa=stroke(cs[z],1.6,al); lt.drawPath(P_,pa); cv.drawPath(P_,pa)
        y0,y1=(mix(-10,a0,k),mix(H+10,H-a0,k)) if tall else (mix(-10,a0,k),mix(W+10,W-a0,k)); R=skia.Rect.MakeLTRB(0,y0,W,y1) if tall else skia.Rect.MakeLTRB(y0,0,y1,H); f=_frame(B,t,k)
        for d in (90,34): cv.drawRect(skia.Rect.MakeLTRB(R.left()-(0 if tall else d),R.top()-(d if tall else 0),R.right()+(0 if tall else d),R.bottom()+(d if tall else 0)),fill('#000000',.28*min(1,k*2),MaskFilter=bmask(d*.5)))
        lt.save(); lt.clipRect(R); lt.clear(0); lt.restore(); cv.save(); cv.clipRect(R); r=R; _photo(B,f,cv,r.left(),r.top(),r.width(),r.height(),k); cv.restore(); w_=min(1.,k*3)
        for v,c,o in ((y0,'#FFFFFF',1.),(y1,cmixs('#FFFFFF','#FF7A6E',b),1.)): L=(0,v,W,v) if tall else (v,0,v,H); lt.drawLine(*L,stroke(c,7,.55*w_)); cv.drawLine(*L,stroke(c,4.5,w_))
        cv.saveLayerAlpha(None,int(255*P(k,.45,.5,LIN)))
        if tall: big_(cv,p.o['good'],C.f[0],fit(p.o['good'],C.f[0],170,W*.8),W*.07,a0-54,t,tg,'#FFFFFF','l',shade=.6); big_(cv,p.o['bad'],C.f[0],fit(p.o['bad'],C.f[0],150,W*.47),W*.07,H-a0+158,t,tb,'#FFB0A6','l',shade=.7)
        else: big_(cv,p.o['good'],C.f[0],fit(p.o['good'],C.f[0],120,a0-120),60,H*.855,t,tg,'#FFFFFF','l',shade=.6); big_(cv,p.o['bad'],C.f[0],fit(p.o['bad'],C.f[0],120,a0-120),W-60,H*.855,t,tb,'#FFB0A6','r',shade=.7)
        cv.restore()
        return B.out(S,B.bg((.5,.5),1.2,stops=[(0.,dk[2]),(1.,dk[3])],key=3),.45,.45)
    return paint

# ================================================================ who you are
CW,CH=1000,630; SL=(54,150,300,366); HG='hanken-grotesk-600-normal'; HB='hanken-grotesk-700-normal'; _O={}
def cardbase(ttl='KAARKA AQOONSIGA'):
    """everything printed on the card except the live picture and the handwritten name"""
    if ttl in _O: return _O[ttl]
    S=2; a,s,cv=O.vp.surf(CW*S,CH*S); cv.scale(S,S); r=skia.RRect.MakeRectXY(skia.Rect.MakeWH(CW,CH),38,38); cv.save(); cv.clipRRect(r,True)
    cv.drawRect(skia.Rect.MakeWH(CW,CH),skia.Paint(Shader=lin((0,0),(CW,CH),['#F4FBFE','#D6EDF8','#A8D6EC'],[0,.5,1])))
    for k in range(6): cv.drawPath(O.ticket.rosette(760,430,120+k*34,30,16,3+k),stroke('#0F6FA3',.8,.20))
    for y in (180,300,420,540):
        for p in O.ticket.guilloche(CW/2,y,CW+60,60,6,16,26): cv.drawPath(p,stroke('#18A3D0',.7,.16))
    cv.drawRect(skia.Rect.MakeWH(CW,112),skia.Paint(Shader=lin((0,0),(CW,0),['#0A3A63','#062542','#0B4C7E'],[0,.55,1]))); cv.drawRect(skia.Rect.MakeXYWH(0,112,CW,5),fill('#7FD6FF'))
    for rr_ in (13,22,31): cv.drawCircle(76,56,rr_,stroke('#CFEFFF',2.0,.9))
    cv.drawLine(45,56,107,56,stroke('#CFEFFF',2,.9)); cv.drawOval(skia.Rect.MakeLTRB(63,25,89,87),stroke('#CFEFFF',2,.9))
    txt_(cv,ttl,HB,min(38,38*600/max(1.,tw(ttl,HB,38,.075))),128,70,fill('#FFFFFF'),'l',.075); txt_(cv,'ID CARD',HB,25,CW-48,66,fill('#CFEFFF'),'r',.16)
    lab=lambda x,y,q:txt_(cv,q,HB,19,x,y,fill('#2C6E97'),'l',.16)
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
    for i in range(2): txt_(cv,('AQOONSI<<<<<<<<<<','<<<<<<<<<<<<<<<<<')[i],HG,22,398,478+i*32,fill('#17486B',.55),'l',.10)
    cv.drawRRect(rr(SL[0]-7,SL[1]-7,SL[2]+14,SL[3]+14,20),fill('#0B4C7E',.9)); cv.drawRRect(rr(SL[0],SL[1],SL[2],SL[3],14),fill('#0C78AD'))
    for i in range(9): cv.drawCircle(64+i*16,560,3.6,fill('#17486B',.55))
    cv.restore(); s.flushAndSubmit(); _O[ttl]=O.vp.img(a); return _O[ttl]
def passport(ttl='BAASABOOR'):
    if ('p',ttl) in _O: return _O['p',ttl]
    S=2; w_,h_=470,650; a,s,cv=O.vp.surf(w_*S,h_*S); cv.scale(S,S); r=skia.RRect.MakeRectXY(skia.Rect.MakeWH(w_,h_),26,26); cv.save(); cv.drawRect(skia.Rect.MakeWH(w_,h_),skia.Paint(Shader=lin((0,0),(w_,h_),['#123E6C','#0A2A4C','#061B33'],[0,.5,1])))
    n=O.vp.fbm(h_,w_,150,3,9); g=np.dstack([np.full((h_,w_),255,np.uint8)]*3+[np.clip((n-.45)*70,0,13).astype(np.uint8)]); g[...,:3]=(g[...,:3].astype(np.float32)*g[...,3:]/255).astype(np.uint8); cv.drawImage(O.vp.img(g),0,0)
    cv.drawRect(skia.Rect.MakeXYWH(0,0,26,h_),skia.Paint(Shader=lin((0,0),(26,0),[('#000000',.45),('#000000',0)])))
    G='#D8C88E'; txt_(cv,ttl,HB,min(42,42*380/max(1.,tw(ttl,HB,42,.12))),w_/2,118,fill(G),'c',.12); cx,cy=w_/2,318
    for q in (96,): cv.drawCircle(cx,cy,q,stroke(G,4)); 
    for f in (.35,.72): cv.drawOval(skia.Rect.MakeLTRB(cx-96*f,cy-96,cx+96*f,cy+96),stroke(G,2.6))
    cv.drawLine(cx,cy-96,cx,cy+96,stroke(G,2.6))
    for d in (-52,0,52): x=math.sqrt(96**2-d*d); cv.drawLine(cx-x,cy+d,cx+x,cy+d,stroke(G,2.6))
    cv.drawRRect(rr(cx-38,520,76,46,8),stroke(G,4)); cv.drawCircle(cx,543,11,stroke(G,4)); cv.drawLine(cx-38,543,cx-11,543,stroke(G,4)); cv.drawLine(cx+11,543,cx+38,543,stroke(G,4)); cv.restore(); s.flushAndSubmit(); _O['p',ttl]=(O.vp.img(a),w_,h_); return _O['p',ttl]
def paper_doc(ttl='SHARCI'):
    if ('d',ttl) in _O: return _O['d',ttl]
    S=2; w_,h_=520,700; a,s,cv=O.vp.surf(w_*S,h_*S); cv.scale(S,S); r=skia.RRect.MakeRectXY(skia.Rect.MakeWH(w_,h_),8,8); cv.save(); cv.drawRect(skia.Rect.MakeWH(w_,h_),skia.Paint(Shader=lin((0,0),(w_,h_),['#FFFFFF','#EDF6FB','#CFE4F0'],[0,.55,1])))
    txt_(cv,ttl,HB,min(54,54*420/max(1.,tw(ttl,HB,54,.05))),50,108,fill('#0A2A4C'),'l',.05); cv.drawRect(skia.Rect.MakeXYWH(50,130,120,7),fill('#18A3D0')); R=np.random.RandomState(3)
    for i in range(12): y=190+i*28; cv.drawRRect(rr(50,y,(420 if (i+1)%4 else 250)-R.rand()*30,9,4.5),fill('#7FA3BC',.62))
    cx,cy=392,590; cv.drawPath(O.ticket.rosette(cx,cy,48,7,22,1),stroke('#C8262F',3,.85)); cv.drawCircle(cx,cy,38,stroke('#C8262F',2.4,.85)); cv.drawCircle(cx,cy,30,stroke('#C8262F',1.4,.85)); cv.drawPath(spline([(cx-14,cy+1),(cx-4,cy+12),(cx+16,cy-13)]),stroke('#C8262F',5,.85))
    cv.drawPath(spline([(56,606),(84,570),(96,612),(122,566),(140,610),(168,592),(210,600)]),stroke('#0A2A4C',3.4,.9)); cv.drawLine(50,626,230,626,stroke('#7FA3BC',2,.7))
    cv.drawRect(skia.Rect.MakeWH(w_,h_),skia.Paint(Shader=lin((0,330),(0,372),[('#0A2A4C',0),('#0A2A4C',.10),('#FFFFFF',.35),('#FFFFFF',0)],[0,.48,.52,1]))); cv.restore(); s.flushAndSubmit(); _O['d',ttl]=(O.vp.img(a),w_,h_); return _O['d',ttl]
def put(cv,im,w_,h_,cx,cy,sc,rx,ry,rz,r=26,al=1.0,lift=1.0):
    """object in space with a soft shadow; returns its matrix"""
    M=O.ticket.persp(rx,ry,rz,sc,cx,cy,w_,h_); cv.save(); cv.concat(M); q=rr(0,0,w_,h_,r)
    for d,b,o in ((60*lift,46,.42),(14*lift,12,.40)): cv.save(); cv.translate(d*.45,d); cv.drawRRect(q,fill('#010812',o*al,MaskFilter=bmask(b))); cv.restore()
    if im is not None: cv.save(); cv.clipRRect(rr(1,1,w_-2,h_-2,max(1,r-1)),True); cv.scale(.5,.5); cv.drawImage(im,0,0,SMP,skia.Paint(Alphaf=float(al))); cv.restore(); cv.drawRRect(rr(1,1,w_-2,h_-2,max(1,r-1)),stroke('#E6F5FE',1.5,.28*al))
    cv.restore(); return M
@pic('identity, a passport, papers, permission to stay, who you are on paper, a name','a card with a photo flies in between a passport and a document over deep blue; the name is written on it by hand',least=3.0,group='qoraal',snd=(('name','writing-pen-write',.0,-6.),),name=('Magacaaga',18),title=('KAARKA AQOONSIGA',20),others=(['BAASABOOR','SHARCI'],(12,1,2)),word=('',16))
def kaarar(B,p):
    O.use(B.W,B.H); W,H,C=B.W,B.H,B.T; t1=p.T('name',.35); im=cardbase(p.o['title'].upper()); V=(p.o['others']+[''])[:2]; pp=passport(V[0].upper()) if V[0] else None; dc=paper_doc(V[1].upper()) if V[1] else None; F=B.F; c0=(W*.5,H*.47) if B.tall else (W*.52,H*.47); k0=.86 if B.tall else .92; r=R_(5)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0; L=p.end-p.t0+1.2; e=lambda d:P(t,p.t0+d,1.25,bez(.25,.8,.3,1.)); k=P(t,p.t0,L,SOFT)
        if pp: a=e(.10); q=(W*(.20 if B.tall else .165),H*(.245 if B.tall else .45)); put(cv,pp[0],pp[1],pp[2],mix(-W*.4,q[0],a),q[1]+10*math.sin(t*.7),.80 if B.tall else .86,5,16-8*k,-11+3*k,26)
        if dc: a=e(.22); q=(W*(.80 if B.tall else .885),H*(.735 if B.tall else .50)); put(cv,dc[0],dc[1],dc[2],mix(W*1.4,q[0],a),q[1]+10*math.sin(t*.7+2),.78 if B.tall else .84,4,-16+8*k,9-3*k,8)
        a=e(.30); sc=k0*(1.02+.05*k); M=put(cv,None,CW,CH,c0[0],mix(H*1.35,c0[1],a)+8*math.sin(t*.6+1),sc,6-3*k,-13+12*k,-3+1.5*k,38,lift=1.4); cv.save(); cv.concat(M); cv.save(); cv.clipRRect(rr(0,0,CW,CH,38),True); cv.drawImageRect(im,skia.Rect.MakeWH(CW,CH),SMP); cv.restore(); cv.save(); cv.clipRRect(rr(*SL,14),True)
        if B.speaker: f=F.foot(int(round(t*F.fps))); fx,fy=F.face; z=SL[3]/(min(F.W,F.H)*.92); I=skia.Image.fromarray(np.ascontiguousarray(np.dstack([f,np.full(f.shape[:2],255,np.uint8)])),colorType=skia.kBGRA_8888_ColorType); cv.translate(SL[0]+SL[2]/2-fx*z,SL[1]+SL[3]*.43-fy*z); cv.scale(z,z); cv.drawImage(I,0,0,SMP)
        else: cv.drawRect(skia.Rect.MakeXYWH(*SL),skia.Paint(Shader=lin((0,SL[1]),(0,SL[1]+SL[3]),['#59B8E6','#0C5F92']))); Q=bust('front',150,SL[0]+SL[2]/2,SL[1]+SL[3]*.70); cv.drawPath(poly([tuple(v) for v in Q],True),fill('#07243C'))
        cv.restore(); St,wd=hand(p.o['name'],120.); kk=min(1.,520/max(1,wd)); q=SOFT(clamp((t-t1)/1.2)); tot=sum(max(1e-3,float(np.hypot(*np.diff(s_,axis=0).T).sum())) for s_ in St); go=tot*q
        for s_ in St:
            l=max(1e-3,float(np.hypot(*np.diff(s_,axis=0).T).sum()))
            if go<=0: break
            n=len(s_) if go>=l else max(2,int(len(s_)*go/l)); cv.drawPath(poly([(400+float(a_)*kk,286+float(b_)*kk) for a_,b_ in s_[:n]]),stroke('#0A3A63',6.2)); go-=l
        g=-300+u*420; cv.save(); cv.clipRRect(rr(0,0,CW,CH,38),True); cv.drawRect(skia.Rect.MakeWH(CW,CH),skia.Paint(Shader=lin((g,0),(g+300,150),[('#FFFFFF',0.),('#FFFFFF',.40),('#FFFFFF',0.)]))); cv.restore(); cv.restore()
        for i in range(40): x,y,m=r.rand() if 0 else (i*.618)%1,(i*.377+t*.012)%1,(i*.271)%1; lt.drawCircle(W*x,H*(1-y),1.2+2.6*m,fill(C.glow,.22*m))
        p.o['word'] and B.script(S,p.o['word'],W*.06,H*(.795 if B.tall else .125),200 if B.tall else 130,t,p.T('word',.6),1.0,W*((.52 if dc else .8) if B.tall else .30),'l'); return B.out(S,B.bg((.5,.42),1.05 if B.tall else .72),.35,.45)
    return paint
@pic('how you see yourself, self-respect, a mirror, the picture others have of you, honesty with oneself','somebody stands dark before a mirror; the mirror shows him drawn in light, with a light in the chest',least=3.0,group='qof',word=('naftaada',14),line=('',26))
def muraayad(B,p):
    W,H,C=B.W,B.H,B.T; t1=min(p.T('word',.35),p.end-1.5); mx,my,mw,mh=(W*.5,H*.525,W*.60,H*.405) if B.tall else (W*.70,H*.475,W*.255,H*.74); z=mw*.36; hc=(mx,my+mh*.18); T_,r1,r2=_inside(); N,m=T_.shape[:2]; Fr=_front(); sil=bust('front',(W*.40 if B.tall else W*.165),mx-(mw*.62 if B.tall else mw*.72),H*(.955 if B.tall else 1.0))
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; e=P(t,p.t0,1.1,ENTER); li=P(t,t1-.4,1.6,SOFT); u=t-p.t0; R=rr(mx-mw/2,my-mh/2,mw,mh,mw*.5 if B.tall else mw*.46); cv.drawRRect(R,fill('#010812',.5,MaskFilter=bmask(40))); cv.drawRRect(R,skia.Paint(AntiAlias=True,Shader=rad((mx,my-mh*.1),mh*.72,[cmix(C.bg[0],'#FFFFFF',.10),C.bg[0],C.bg[1],C.bg[2]],[0,.3,.7,1]))); cv.save(); cv.clipRRect(R,True); lt.save(); lt.clipRRect(R,True); Q=Fr*z+np.array([hc[0],hc[1]]); b=poly([tuple(v) for v in Q],True); bodyfill(cv,B,b,hc[1]-1.6*z,my+mh/2)
        if li>0:
            q=T_*z+np.array(hc); n=np.clip(((li*1.45-.35*r2)*m).astype(int),0,m); P_=skia.Path(); [P_.addPoly([skia.Point(float(x),float(y)) for x,y in q[i][:n[i]]],False) for i in range(N) if n[i]>2]; pa=stroke(C.glow,1.5); pa.setShader(rad(hc,1.7*z,[('#FFFFFF',.6),(C.glow,.42),(C.glow,.10)],[0,.4,1])); cv.drawPath(P_,pa); lt.drawPath(P_,pa); f=li*(1+.05*math.sin(t*3.6)); lt.drawCircle(*hc,z*.62,skia.Paint(Shader=rad(hc,z*.62,[(C.glow,.7*f),(C.glow,.22*f),(C.glow,0.)],[0,.45,1]))); cv.drawCircle(*hc,z*.09*f,fill('#FFFFFF',li,MaskFilter=bmask(5)))
        neon(S,B,trim(poly([tuple(v) for v in Q]),0,max(.002,P(t,p.t0+.4,1.4,SOFT))),4.2); g=(u*120)%(mw*3)-mw; cv.drawRect(skia.Rect.MakeLTRB(mx-mw,my-mh,mx+mw,my+mh),skia.Paint(Shader=lin((mx-mw+g,0),(mx-mw+g+mw*.5,mw*.3),[('#FFFFFF',0.),('#FFFFFF',.10),('#FFFFFF',0.)]))); cv.restore(); lt.restore(); fr=skia.Path(); fr.addRRect(R); neon(S,B,trim(fr,0,max(.002,e)),6.)
        b=poly([tuple(v+[u*3,0]) for v in sil],True); lt.drawPath(b,fill('#000000')); cv.drawPath(b,skia.Paint(AntiAlias=True,Shader=lin((0,sil[:,1].min()),(0,H),[cmix(C.bg[3],'#000000',.35),'#010409']))); B.rim(cv,b,C.glow,.75,8,-6,5.); words(B,S,p,t,t1); return B.out(S,B.bg((mx/W,my/H),1.0 if B.tall else .66),.45,.5,1.05)
    return paint
@pic('two people, love, friendship, marriage, talking to each other; or a break between them','two heads of light look at each other, a thread of light runs between them; on the word it glows, or it tears',least=2.8,group='qof',word=('xiriir',14),line=('',26),way=('xir',3))
def labaqof(B,p):
    W,H,C=B.W,B.H,B.T; t1=min(p.T('word',.45),p.end-1.4); z=W*(.40 if B.tall else .215); yb=H*(.735 if B.tall else .97); dx=W*(.275 if B.tall else .165); cx=W*(.5 if B.tall else .69); tear=str(p.o['way']).lower().startswith('go'); a_=bust('side',z,cx-dx,yb,flip=False); b_=bust('side',z,cx+dx,yb,flip=True); ya=yb-.60*z-.56*z
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; e=P(t,p.t0+.1,1.4,SOFT); k=P(t,t1-.3,1.0,SOFT)
        for Q in (a_,b_): pa=poly([tuple(v) for v in Q],True); bodyfill(cv,B,pa,yb-1.6*z,yb); neon(S,B,trim(poly([tuple(v) for v in Q]),0,max(.002,e)),4.6,1-(.35*k if tear else 0))
        cv.drawRect(skia.Rect.MakeLTRB(0,yb-z*.25,W,H),skia.Paint(Shader=lin((0,yb-z*.25),(0,yb),[(C.bg[2],0.),(C.bg[2],1.)]))); x0,x1=cx-dx+z*.44,cx+dx-z*.44; s=np.linspace(0,1,90); gr=P(t,p.t0+.7,1.0,SOFT)
        for j in range(26):
            v=j/25-.5; y=ya+z*.10*np.sin(np.pi*s)*v*5*(1-.6*k*(not tear))+z*.05*np.sin(s*9+t*1.6+j)*np.sin(np.pi*s)+z*.16*np.sin(np.pi*s)*(.3 if not tear else .3+.5*k); x=x0+(x1-x0)*s
            if tear and k>0: g=.5*k; dn=k*z*.55*np.clip(1-np.abs(s-.5)*2.4,0,1)**1.4; y=y+dn; ok=np.abs(s-.5)>=.02+.10*g
            else: ok=s<=gr
            al=(.20+.55*(k if not tear else 1-k))*(.5+.5*math.sin(j*1.7+t))*.7+.10; c=cmixs(C.glow,RED,k*.85) if tear else C.glow
            for part in ((s<.5)&ok,(s>=.5)&ok) if tear and k>0 else (ok,):
                if part.sum()>2: pa=poly(list(zip(map(float,x[part]),map(float,y[part])))); lt.drawPath(pa,stroke(c,1.6,al)); cv.drawPath(pa,stroke(cmixs(c,'#FFFFFF',.5),1.3,al))
        if not tear:
            for j in range(7): q=(t*.36+j/7)%1; q<=gr and lt.drawCircle(x0+(x1-x0)*q,ya+z*.05*math.sin(math.pi*q),3+5*k,fill('#FFFFFF',.8*(.4+.6*k)*math.sin(math.pi*q)))
        words(B,S,p,t,t1,mw=None if B.tall else W*.345); return B.out(S,B.bg((cx/W,ya/H),1.0 if B.tall else .66),.5,.55,1.05)
    return paint
# ================================================================ what weighs and what heals
@pic('many thoughts at once, worries, what goes round in the head, things you think about at night','a dark head; threads of light rise from it to words that hang around it, each glows when it is said',least=3.0,group='fikir',snd=(('words','click-tap-soft',.0,-10.),),words=(['shaqo','lacag','qoys'],(13,2,5)),line=('',26))
def fikrado(B,p):
    W,H,C=B.W,B.H,B.T; V=p.o['words']; n=len(V); T=p.Ts('words',.15,.78); z=W*(.46 if B.tall else .235); cx,yb=(W*.5,H*.80) if B.tall else (W*.5,H*1.0); hd=bust('side',z,cx-z*.02,yb); top=(cx,yb-.60*z-1.28*z); P2=[(W*a,H*b) for a,b in ({1:[(.5,.165)],2:[(.27,.215),(.73,.175)],3:[(.25,.255),(.50,.145),(.75,.235)],4:[(.225,.305),(.31,.175),(.70,.155),(.785,.290)],5:[(.215,.335),(.27,.225),(.50,.135),(.73,.210),(.79,.325)]} if B.tall else {1:[(.76,.33)],2:[(.225,.36),(.775,.30)],3:[(.21,.52),(.255,.22),(.77,.34)],4:[(.20,.56),(.25,.24),(.75,.22),(.80,.54)],5:[(.185,.70),(.20,.42),(.29,.165),(.74,.23),(.80,.54)]})[n]]
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; pa=poly([tuple(v) for v in hd],True); bodyfill(cv,B,pa,yb-1.6*z,yb); neon(S,B,trim(poly([tuple(v) for v in hd]),0,max(.002,P(t,p.t0,1.3,SOFT))),4.8); lt.drawCircle(top[0],top[1]+z*.28,z*.52,skia.Paint(Shader=rad((top[0],top[1]+z*.28),z*.52,[(C.glow,.42),(C.glow,.12),(C.glow,0.)],[0,.45,1]))); threads(S,tangle(top[0],top[1]+z*.36,z*.24,t,46,100),('#FFFFFF',C.glow),.20,1.1)
        for i,(q,(x,y),t_) in enumerate(zip(V,P2,T)):
            y+=9*math.sin(t*.8+i*1.9); x+=5*math.sin(t*.6+i); on_=P(t,t_-.35,.8,SOFT); a=P(t,t_-.1,.6,ENTER); hot=a*(1-.45*(P(t,T[i+1]-.1,.7,SOFT) if i<n-1 else 0)); s=np.linspace(0,1,60)
            if on_<=0: continue
            zf=fit(q,FG,92 if B.tall else 86,W*(.40 if B.tall else .24)); wd=tw(q,FG,zf); x=clamp(x,wd/2+48,W-wd/2-48); ey=y+zf*.46; sd=1 if x>=top[0] else -1; far=abs(x-top[0])>wd*.55; x_=x-sd*(wd*.5+14) if far else x; ey=y-zf*.24 if far else ey
            for j in range(9): v=(j-4)/4; qx=(1-s)**3*top[0]+3*(1-s)**2*s*(top[0]+(x-top[0])*.10+26*v)+3*(1-s)*s*s*((x_-sd*W*.10 if far else x_)+34*v+18*math.sin(t+j))+s**3*x_; qy=(1-s)**3*top[1]+3*(1-s)**2*s*(top[1]-(top[1]-ey)*.55)+3*(1-s)*s*s*(ey+(0 if far else (top[1]-ey)*.35)+22*v)+s**3*ey; m=max(2,int(60*on_)); l=poly(list(zip(map(float,qx[:m]),map(float,qy[:m])))); lt.drawPath(l,stroke(C.glow,1.6,.26+.30*hot)); cv.drawPath(l,stroke('#FFFFFF',1.2,.18+.30*hot))
            cv.save(); [cv.drawPath(tpath(q,FG,zf,x,y+(1-a)*18,'c'),fill('#021224',.6*a,MaskFilter=bmask(14))),cv.drawPath(tpath(q,FG,zf,x,y+(1-a)*18,'c'),fill(cmixs(C.glow,'#FFFFFF',.35+.65*hot),a*(.62+.38*hot)))]; lt.drawPath(tpath(q,FG,zf,x,y+(1-a)*18,'c'),fill(C.glow,.42*hot)); cv.restore()
        p.o['line'] and big_(cv,p.o['line'],HK,fit(p.o['line'],HK,60 if B.tall else 48,W*(.84 if B.tall else .5)),W/2 if B.tall else W*.05,H*(.068 if B.tall else .078),t,p.t0+.4,C.ink,'c' if B.tall else 'l',shade=.4); return B.out(S,B.bg((cx/W,(yb-z)/H),1.05 if B.tall else .72),.5,.55,1.05)
    return paint
@pic('love, pain, a broken heart, healing, feelings, a heart that beats, mercy','a heart of fine threads of light beats; jab = it tears on the word, bogso = a torn heart closes again, garaac = it only beats',least=2.8,group='dareen',snd=lambda S,p,e,F:S.row('foley-fabric-touch',[p.t0+.7+i*.98 for i in range(int(max(1,(p.end-p.t0-1.)/.98)))],db=-11.),word=('qalbi',14),line=('',26),way=('garaac',7))
def qalbi(B,p):
    W,H,C=B.W,B.H,B.T; t1=min(p.T('word',.40),p.end-1.4); way=str(p.o['way']).lower()[:3]; cx,cy,R=(W*.5,H*.505,W*.355) if B.tall else (W*.70,H*.49,H*.36); a=np.linspace(0,2*np.pi,220); hx_,hy_=16*np.sin(a)**3/16.5,-(13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a))/16.5; r=R_(4); zz=[(0.,-.80),(.10,-.52),(-.09,-.28),(.12,-.02),(-.07,.24),(.08,.50),(0.,.98)]
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; e=P(t,p.t0,1.5,SOFT); ph=((t-p.t0-.7)/.98)%1.; bt=math.exp(-((ph-.06)/.05)**2)+.6*math.exp(-((ph-.24)/.06)**2); k=P(t,t1-.12,.9,ENTER); gap=k if way=='jab' else (1-SOFT(k)) if way=='bog' else 0.; sc=R*(1+.045*bt*(1-.6*gap)); red=gap*.75; col=cmixs(C.glow,RED,red); lt.drawCircle(cx,cy,R*1.5,skia.Paint(Shader=rad((cx,cy),R*1.5,[(col,.14+.20*bt),(col,.06),(col,0.)],[0,.5,1])))
        for sg in ((-1,1) if gap>.01 else (0,)):
            [c.save() for c in (cv,lt)]
            if sg: z=[(cx+x*sc,cy+y*sc) for x,y in zz]; far=cx+sg*W; cl=poly(z+[(far,cy+sc*1.4),(far,cy-sc*1.4)],True); [(c.translate(sg*gap*R*.095,gap*R*.02),c.translate(cx,cy+sc),c.rotate(sg*gap*5.),c.translate(-cx,-cy-sc),c.clipPath(cl,True)) for c in (cv,lt)]
            N=40
            for j in range(N): q=(j+1)/N; w=.030*np.sin(a*5+j*.45+t*1.1)+.022*np.sin(a*9-j*.7-t*.8); x=cx+hx_*sc*q*(1+w*(1-q*.55)); y=cy+hy_*sc*q*(1+w*(1-q*.55))-sc*.05*(1-q); m=max(2,int(220*clamp(e*1.35-.35*(1-q)))); pa=poly(list(zip(map(float,x[:m]),map(float,y[:m]))),m>=220); ed=j==N-1; c=cmixs(col,'#FFFFFF',.55 if ed else .15); lt.drawPath(pa,stroke(c,7. if ed else 1.5,.62 if ed else .20+.20*bt)); cv.drawPath(pa,stroke('#FFFFFF' if ed else c,5.2 if ed else 1.3,1. if ed else .40))
            [c.restore() for c in (cv,lt)]
        if gap>.01 or way=='bog':
            q=[(cx+x*sc,cy+y*sc) for x,y in zz]; f=k if way=='jab' else SOFT(k); pa=trim(poly(q),0,max(.002,f if way=='jab' else 1.)); g=math.exp(-max(0.,t-t1)*1.6)*(t>t1-.15); lt.drawPath(pa,stroke('#FFFFFF' if way=='bog' else RED,9,(.8*g+.15) if way=='bog' else .5*g)); way=='bog' and cv.drawPath(pa,stroke('#FFFFFF',4.,.35+.65*f))
        words(B,S,p,t,t1); return B.out(S,B.bg((cx/W,cy/H),.92 if B.tall else .62),.5,.42,1.05)
    return paint
@pic('from worry to calm, anger and peace, a storm inside that lies down; or calm that turns to storm','lines of light over the whole breadth: first a red storm, on the second word they lie down calm and blue (or the other way round)',least=3.0,group='dareen',snd=lambda S,p,e,F:S.air(p.t0+.1,min(p.end,p.t0+2.8),db=-11.),first=('walaac',14),then=('degganaan',14),start=('duufaan',8))
def mawjad(B,p):
    W,H,C=B.W,B.H,B.T; ta=p.T('first',.12); tb=max(ta+1.1,p.T('then',.58)); storm=not str(p.o['start']).lower().startswith('deg'); n=54 if B.tall else 46; cy=H*(.56 if B.tall else .60); sp=H*(.38 if B.tall else .50); x=np.linspace(-30,W+30,150); r=R_(7); ph=r.rand(n,6)*6.28; fq=.6+r.rand(n,3)*1.0
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; k=SOFT(clamp((t-tb+.45)/1.5)); st=(1-k) if storm else k; e=P(t,p.t0,1.0,ENTER); u=x/W*6.28; env_=np.exp(-((x-W*.5)/(W*.42))**2)
        for lv,(c0,c1,al) in enumerate(((C.glow,RED,.34),('#FFFFFF','#FFB3B8',.26))):
            P_=skia.Path()
            for i in range(lv,n,2 if lv==0 else 3): v=i/(n-1)-.5; y0=cy+v*sp; A=sp*.36*st; y=y0+env_*(A*(np.sin(u*fq[i,0]*1.6+ph[i,0]+t*2.4)*.55+np.sin(u*fq[i,1]*3.3+ph[i,1]-t*3.3)*.34+np.sin(u*fq[i,2]*6.1+ph[i,2]+t*4.6)*.20)-v*sp*.55*st)+sp*.013*np.sin(u*1.4+v*5+t*.9)*(1-st); P_.addPoly([skia.Point(float(a),float(b)) for a,b in zip(x[:max(2,int(150*e))],y)],False)
            c=cmixs(c0,c1,st); lt.drawPath(P_,stroke(c,1.7,al)); cv.drawPath(P_,stroke(c,1.6,al+.16))
        bg=B.bg((.5,cy/H),1.05 if B.tall else .8)
        if st>.01: bg=bg*(1-.45*st)+np.float32(bgr('#3A0A18'))*.42*st
        y=H*(.235 if B.tall else .23); a=1-P(t,tb-.35,.45,SOFT)
        if a>0: cv.saveLayerAlpha(None,int(255*a)); lt.saveLayerAlpha(None,int(255*a)); B.script(S,p.o['first'],W/2,y,250 if B.tall else 230,t,ta-.05,.95,W*.82,col=cmixs(C.glow,RED,.8) if storm else None); cv.restore(); lt.restore()
        B.script(S,p.o['then'],W/2,y,250 if B.tall else 230,t,tb-.02,1.0,W*.82,col=None if storm else cmixs(C.glow,RED,.8)); return B.out(S,bg,.5,.55)
    return paint
@pic('breathe, rest, calm down, a pause, relax, sleep, meditation','circles of light open and close like a breath; one word when they open, one when they close',least=3.6,group='dareen',snd=lambda S,p,e,F:S.air(p.t0+.2,min(p.end,p.t0+3.),db=-10.),first=('neefso',12),then=('sii daa',12),line=('',26))
def neefso(B,p):
    W,H,C=B.W,B.H,B.T; ta=p.t0+.35; tb=max(ta+1.4,min(p.T('then',.52),p.end-1.4)); cx,cy=W*(.5 if B.tall else .70),H*(.485 if B.tall else .50); R=W*.245 if B.tall else H*.255; xw,al,mw_=(W/2,'c',W*.8) if B.tall else (W*.06,'l',W*.36)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; o=SOFT(clamp((t-ta)/max(.8,tb-ta))) if t<tb else 1-SOFT(clamp((t-tb)/max(1.2,p.end+.4-tb))); k=.30+.70*o; e=P(t,p.t0,.8,ENTER); rot=(t-p.t0)*8+60*o; lt.drawCircle(cx,cy,R*2.6*k,skia.Paint(Shader=rad((cx,cy),max(1.,R*2.6*k),[(C.glow,.36*e),(C.glow,.12*e),(C.glow,0.)],[0,.5,1])))
        for j in range(8): a=math.radians(rot+j*45); x,y=cx+R*.92*k*math.cos(a),cy+R*.92*k*math.sin(a); q=skia.Paint(AntiAlias=True,Shader=rad((x,y),R*k,[(C.glow,.05*e),(C.glow,.16*e),('#FFFFFF',.26*e)],[0,.72,1])); lt.drawCircle(x,y,R*k,q); cv.drawCircle(x,y,R*k,stroke('#FFFFFF',2.,.55*e))
        for j in range(3): v=((t*.22+j/3)%1); cv.drawCircle(cx,cy,R*(2.05*k+1.1*v),stroke(C.glow,2.,.35*(1-v)*e))
        cv.drawCircle(cx,cy,R*.18*k,fill('#FFFFFF',.95*e)); lt.drawCircle(cx,cy,R*.30*k,fill('#FFFFFF',.5*e)); a=1-P(t,tb-.30,.40,SOFT); y=H*(.205 if B.tall else .54); z=230 if B.tall else 260
        if a>0: cv.saveLayerAlpha(None,int(255*a)); lt.saveLayerAlpha(None,int(255*a)); B.script(S,p.o['first'],xw,y,z,t,ta,.95,mw_,al); cv.restore(); lt.restore()
        B.script(S,p.o['then'],xw,y,z,t,tb-.05,1.0,mw_,al); p.o['line'] and big_(cv,p.o['line'],HK,fit(p.o['line'],HK,62,W*.84 if B.tall else mw_),xw,H*(.815 if B.tall else .68),t,p.T('line',.4),C.ink,al,shade=.4); return B.out(S,B.bg((cx/W,cy/H),1.0 if B.tall else .7),.5,.6)
    return paint
@pic('a burden, worry you carry, tiredness, guilt; and to let go of it','somebody walks bent under a great red knot of threads; on the second word it falls from the back and he stands up straight',least=3.0,group='dareen',snd=lambda S,p,e,F:S('stone-touch',e['free']+.35,db=-5.) if 'free' in e else None,load=('walwal',14),free=('iska dhig',14))
def culays(B,p):
    W,H,C=B.W,B.H,B.T; ta=p.T('load',.15); two=bool(p.o['free']); tb=max(ta+1.1,p.T('free',.62)) if two else 1e9; fy=H*(.735 if B.tall else .85); hm=H*(.255 if B.tall else .47); R=hm*.42; x0=W*(.56 if B.tall else .66); L=p.end-p.t0+1.
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0; k=SOFT(clamp((t-tb+.05)/.9)) if two else 0.; e=P(t,p.t0,1.0,ENTER); go=(u*W*.012); x=x0-W*.05+go+W*.03*k; bend=mix(27,2,k)+1.2*math.sin(t*3.2)*(1-k); st=.5+.5*math.sin(t*3.2); cv.drawRect(skia.Rect.MakeLTRB(0,fy,W,H),skia.Paint(Shader=lin((0,fy),(0,H),[C.bg[2],C.bg[3]]))); cv.drawLine(0,fy,W,fy,stroke('#FFFFFF',2.4,.7)); lt.drawLine(0,fy,W,fy,stroke(C.glow,5,.45)); q=xform(shade_of('s3',hm),1,1,0,0); an=math.radians(bend); bx,by=x+hm*(.80*math.sin(an)-.13*math.cos(an)),fy-hm*(.80*math.cos(an)+.13*math.sin(an))-R*.42
        if k>0: f=clamp((t-tb)/.62); bx=mix(bx,x-hm*.62-W*.05*k,clamp(k*1.2)); by=mix(by,fy-R*.86,f*f); 
        gr=1+.05*math.sin(t*2.6); dim=1-.72*(SOFT(clamp((t-tb-.7)/1.6)) if two else 0); lt.drawCircle(bx,by,R*2.2,skia.Paint(Shader=rad((bx,by),R*2.2,[(RED,.46*e*dim),(RED,.12*e*dim),(RED,0.)],[0,.45,1]))); threads(S,tangle(bx,by,R*.92*gr*e,t*(1 if k<1 else .3),84,110),(RED,'#FF9AA2','#FFD6D9'),.30*dim*e,1.5); cv.save(); cv.translate(x,fy+4); cv.rotate(bend); lt.save(); lt.translate(x,fy+4); lt.rotate(bend); lt.drawPath(q,fill('#000000')); lt.restore(); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((0,-hm),(0,0),[cmix(C.bg[3],C.body,.3),'#010409']))); B.rim(cv,q,C.glow,.9,6,-6,3.6); B.rim(cv,q,'#FFFFFF',.7,2.4,-2.6,1.); cv.restore()
        y=H*(.225 if B.tall else .30); al,xx,mw,z=('c',W/2,W*.82,240) if B.tall else ('l',W*.06,W*.40,240); a=1-P(t,tb-.35,.45,SOFT) if two else 1.
        if a>0: cv.saveLayerAlpha(None,int(255*a)); lt.saveLayerAlpha(None,int(255*a)); B.script(S,p.o['load'],xx,y,z,t,ta-.05,.95,mw,al,col=cmixs(C.glow,RED,.8)); cv.restore(); lt.restore()
        two and B.script(S,p.o['free'],xx,y,z,t,tb-.02,1.0,mw,al); return B.out(S,B.bg((x0/W,.55),1.05 if B.tall else .72),.5,.55)
    return paint
@pic('depression, hopelessness, deep down, no way out; and help, a hand, light from above','somebody small stands at the bottom of a deep shaft; light falls in from far above, on the word a ladder of light comes down',least=3.0,group='dareen',word=('rajo',14),line=('',26),ladder=('haa',4))
def god(B,p):
    W,H,C=B.W,B.H,B.T; t1=min(p.T('word',.50),p.end-1.4); cx=W*(.5 if B.tall else .70); fy=H*(.755 if B.tall else .90); w0,w1=(W*.135,W*.325) if B.tall else (W*.050,W*.150); yt=H*(.30 if B.tall else .02); lad=str(p.o['ladder']).lower() not in('maya','no',''); hm=H*(.090 if B.tall else .165); r=R_(5); br=[(r.rand(),r.rand(),r.rand()) for _ in range(110)]; ds=[(r.rand(),r.rand(),r.rand()) for _ in range(60)]
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; e=P(t,p.t0,1.2,ENTER); k=P(t,t1-.3,1.3,SOFT); wx=lambda y,s:cx+s*mix(w0,w1,clamp((y-yt)/(fy-yt))**.8); cv.drawRect(skia.Rect.MakeWH(W,H),fill('#010812',.78)); Y=np.linspace(yt-40,fy,40); sh=poly([(wx(y,-1),float(y)) for y in Y]+[(wx(y,1),float(y)) for y in Y[::-1]],True); cv.drawPath(sh,skia.Paint(AntiAlias=True,Shader=lin((0,yt),(0,fy),[cmix(C.bg[0],'#FFFFFF',.35),C.bg[1],cmix(C.bg[2],C.bg[3],.4),cmix(C.bg[2],C.bg[3],.65)],[0,.22,.7,1]))); cv.save(); cv.clipPath(sh,True); y=yt
        while y<fy: hh=mix(16,54,clamp((y-yt)/(fy-yt))); cv.drawPath(spline([(wx(y,-1),y),(cx,y+hh*.55),(wx(y,1),y)],False,1.),stroke('#CFEFFF',1.4,.16)); y+=hh
        for a_,b_,c_ in br: y=yt+(fy-yt)*a_**.8; s=(b_*2-1); q=mix(.4,1.4,a_); cv.drawRRect(rr(cx+s*(wx(y,1)-cx)-20*q,y,40*q,15*q,3),fill('#CFEFFF' if c_>.5 else '#010812',.05+.05*c_))
        cv.restore(); lt.drawOval(skia.Rect.MakeLTRB(cx-w0*2.4,yt-w0*1.1,cx+w0*2.4,yt+w0*.9),skia.Paint(Shader=rad((cx,yt),w0*2.4,[('#FFFFFF',.75*e),(C.glow,.30*e),(C.glow,0.)],[0,.4,1]))); cv.drawOval(skia.Rect.MakeLTRB(cx-w0,yt-w0*.26,cx+w0,yt+w0*.26),fill('#FFFFFF',.95*e)); cn=poly([(cx-w0*.8,yt),(cx+w0*.8,yt),(cx+w1*.72,fy),(cx-w1*.72,fy)],True); lt.drawPath(cn,skia.Paint(AntiAlias=True,Shader=lin((0,yt),(0,fy),[('#FFFFFF',.34*(.5+.5*k)*e),(C.glow,.16*(.4+.6*k)*e),(C.glow,.07*(.3+.7*k)*e)],[0,.4,1]),MaskFilter=bmask(18)))
        for a_,b_,c_ in ds: v=(a_+t*.020*(.5+c_))%1; y=yt+(fy-yt)*v; s=(b_*2-1)*.65; lt.drawCircle(cx+s*(wx(y,1)-cx)+6*math.sin(t+c_*9),y,1+2.2*c_,fill('#FFFFFF',.4*(.3+.7*k)*math.sin(math.pi*v)))
        lt.save(); lt.translate(cx,fy); lt.scale(1,.18); lt.drawCircle(0,0,w1*.9,skia.Paint(Shader=rad((0,0),w1*.9,[(C.glow,.55*(.35+.65*k)),(C.glow,.14*(.35+.65*k)),(C.glow,0.)],[0,.5,1]))); lt.restore(); px=cx-w1*.20; q=xform(shade_of('m1',hm),1,1,px,fy+hm*.05); cv.drawOval(skia.Rect.MakeLTRB(px-hm*.22,fy-hm*.02,px+hm*.22,fy+hm*.09),fill('#010409',.6,MaskFilter=bmask(6))); lt.drawPath(q,fill('#000000')); cv.drawPath(q,fill('#010409')); B.rim(cv,q,'#E6F8FF',.5+.5*k,0,-4,2.)
        if lad and k>0:
            lx=cx+w1*.22; yb=mix(yt,fy-6,SOFT(k)); sw=6*math.sin(t*1.7)*(1-.5*k); wr=lambda y:mix(w0*.16,w1*.13,clamp((y-yt)/(fy-yt)))
            for s in (-1,1): pa=poly([(cx+w0*.1+s*wr(yt),yt),(mix(cx+w0*.1,lx,clamp((yb-yt)/(fy-yt)))+sw+s*wr(yb),yb)]); neon(S,B,pa,3.6)
            y=yt+14
            while y<yb: f=(y-yt)/(fy-yt); m=mix(cx+w0*.1,lx,f)+sw*f; neon(S,B,poly([(m-wr(y),y),(m+wr(y),y)]),mix(1.6,3.6,f)); y+=mix(15,46,f)
        words(B,S,p,t,t1,ty=H*(.165 if B.tall else .46),size=240); return B.out(S,B.bg((cx/W,.3),1.0 if B.tall else .7),.5,.6)
    return paint
# ================================================================ words and numbers
@pic('one word that counts, a feeling, a wish, a name for what one feels','a word in handwriting lights up like a neon tube on a dark wall, it flickers and then stays',least=2.6,group='eray',snd=lambda S,p,e,F:S('click-rocker-soft',e.get('word',p.t0+.8)+.05,db=-9.),word=('dulqaad',14),line=('',28),kicker=('',26))
def eray(B,p):
    W,H,C=B.W,B.H,B.T; t1=min(p.T('word',.22),p.end-1.4); cy=H*(.49 if B.tall else .56); g=W*(.115 if B.tall else .070); r=R_(9)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; k=P(t,p.t0,p.end-p.t0+1.4,SOFT); f=clamp((t-t1)/1.1); fl=1. if f>=1 else (.25+.75*(math.sin(t*61)>-.2)) if f>.72 else .9
        for y in range(0,int(H/(g*.42))+2):
            yy=y*g*.42; cv.drawLine(0,yy,W,yy,stroke('#010812',2.,.30))
            for x in range(-1,int(W/g)+2): xx=(x+(.5 if y%2 else 0))*g; cv.drawLine(xx,yy,xx,yy+g*.42,stroke('#010812',2.,.30))
        z=(330 if B.tall else 400); St,wd=pen_(p.o['word'],z); kk=min(1.,W*.80/max(1.,wd)); lt.drawCircle(W/2,cy-z*kk*.2,W*.62,skia.Paint(Shader=rad((W/2,cy-z*kk*.2),W*.62,[(C.glow,.17*f*fl),(C.glow,.06*f*fl),(C.glow,0.)],[0,.5,1]))); cv.save(); lt.save(); [(c.translate(W/2,cy),c.scale(1+.035*k,1+.035*k),c.translate(-W/2,-cy)) for c in (cv,lt)]
        if f>0: cv.save(); cv.translate(9,16); q=skia.Path(); [q.addPoly([skia.Point(float(a)*kk+W/2-wd*kk/2,float(b)*kk+cy) for a,b in s_],False) for s_ in St]; cv.drawPath(q,stroke('#010812',z*kk*.055,.5,MaskFilter=bmask(9))); cv.restore(); lt.saveLayerAlpha(None,int(255*fl)); B.script(S,p.o['word'],W/2,cy,z,t,t1-.05,1.1,W*.80); lt.restore()
        cv.restore(); lt.restore(); p.o['kicker'] and big_(cv,p.o['kicker'],HK,fit(p.o['kicker'],HK,64,W*.84),W/2,cy-z*kk*.72-60,t,p.t0+.3,C.ink,'c',shade=.4); p.o['line'] and big_(cv,p.o['line'],FG,fit(p.o['line'],FG,84 if B.tall else 76,W*.84),W/2,cy+z*kk*.50+70,t,p.T('line',.6),C.ink,'c',shade=.4); return B.out(S,B.bg((.5,cy/H-.03),.80 if B.tall else .62),.5,.45)
    return paint
@pic('a question to the viewer, a riddle, do you know, why, the beginning of a film','a question mark is drawn in light; the question is written word after word as it is said',least=2.8,group='eray',text=('Ma og tahay sababta?',70))
def suaal(B,p):
    W,H,C=B.W,B.H,B.T; ws=p.o['text'].split(); mw=W*(.84 if B.tall else .52); z=126. if B.tall else 112.
    def br(z):
        L=[[]]
        for w in ws:
            if L[-1] and tw(' '.join(L[-1]+[w]),FG,z)>mw: L.append([])
            L[-1].append(w)
        return L
    while (len(br(z))*z*1.12>H*(.30 if B.tall else .60) or max(tw(w,FG,z) for w in ws)>mw) and z>40: z-=4
    L=br(z); n=len(ws); W_=[w for w in B.F.words if p.a-.05<=w['a']<=p.b+.05]; a,b=max(p.t0+.25,p.lo-.4),min(p.b-.2,p.end-.7); T=[W_[i]['a'] for i in range(n)] if len(W_)==n else [a+(b-a)*i/max(1,n-1) for i in range(n)]; T=[max(p.t0+.2,x) for x in T]; qx,qy,R=(W*.5,H*.300,W*.20) if B.tall else (W*.205,H*.40,H*.185); q=spline([(qx-R*.92,qy-R*.10),(qx-R*.70,qy-R*.72),(qx-R*.02,qy-R*1.0),(qx+R*.74,qy-R*.70),(qx+R*.92,qy+R*.02),(qx+R*.56,qy+R*.62),(qx+R*.08,qy+R*1.05),(qx-.0*R,qy+R*1.62)],False,1.); x0=W*.08 if B.tall else W*.40; y0=H*(.665 if B.tall else .52)-(len(L)-1)*z*1.12*(.35 if B.tall else .5)+(0 if B.tall else z*.3)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; e=P(t,p.t0+.05,1.3,SOFT); lt.drawCircle(qx,qy+R*.4,R*2.7,skia.Paint(Shader=rad((qx,qy+R*.4),R*2.7,[(C.glow,.17*e),(C.glow,.05*e),(C.glow,0.)],[0,.5,1]))); [neon(S,B,trim(xform(q,1+.10*j,1+.10*j,-qx*.10*j,-(qy+R*.3)*.10*j),0,max(.002,e)),(13.,2.,1.4)[j],(1.,.45,.25)[j]) for j in range(3)]; d=P(t,p.t0+1.2,.4,ENTER); d>0 and (cv.drawCircle(qx,qy+R*2.12,R*.125*d,fill('#FFFFFF')),lt.drawCircle(qx,qy+R*2.12,R*.20*d,fill(C.glow,.7))); i=0
        for j,l in enumerate(L):
            wl=tw(' '.join(l),FG,z); x=W/2-wl/2 if B.tall else x0; y=y0+j*z*1.12
            for w in l: k=P(t,T[i]-.08,.5,ENTER); i+=1; k>0 and (cv.drawPath(tpath(w,FG,z,x,y+(1-k)*24,'l'),fill('#010812',.5*k,MaskFilter=bmask(14))),cv.drawPath(tpath(w,FG,z,x,y+(1-k)*24,'l'),fill('#FFFFFF',k)),lt.drawPath(tpath(w,FG,z,x,y+(1-k)*24,'l'),fill(C.glow,.5*math.exp(-max(0.,t-T[i-1])*4)*k))); x+=tw(w+' ',FG,z)
        return B.out(S,B.bg((qx/W,(qy+R*.4)/H),.92 if B.tall else .7),.5,.45)
    return paint
@pic('advice, signs, reasons, steps for the soul: two to five short items','the items stand in a row; round each a frame of light is drawn when it is said',least=3.0,group='eray',snd=(('items','click-tap-soft',.0,-9.),),items=(['Hadal','Nasasho','Duco'],(18,2,5)),word=('',14))
def liis(B,p):
    W,H,C=B.W,B.H,B.T; V=p.o['items']; n=len(V); T=p.Ts('items',.10,.80); wd_=bool(p.o['word']); y0,y1=(H*(.30 if wd_ else .23),H*.735) if B.tall else (H*(.33 if wd_ else .14),H*.88); st=(y1-y0)/n; hb=min(st*.76,190 if B.tall else 150); bw=W*(.84 if B.tall else .58); xm=W/2; r=R_(3)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; cur=max([i for i in range(n) if t>=T[i]-.1] or [-1])
        for i,(q,t_) in enumerate(zip(V,T)):
            y=y0+st*(i+.5); e=P(t,p.t0+.1+.10*i,.8,ENTER); on_=P(t,t_-.15,.8,SOFT); hot=on_*(1. if i==cur else .55); R=rr(xm-bw/2,y-hb/2,bw,hb,hb*.5)
            if e<=0: continue
            cv.drawRRect(R,fill('#010812',.34*e)); cv.drawRRect(R,skia.Paint(AntiAlias=True,Shader=lin((xm-bw/2,0),(xm+bw/2,0),[(C.glow,.22*hot),(C.glow,.04*hot)]))); cv.drawRRect(R,stroke('#CFEFFF',1.8,.28*e)); fr=skia.Path(); fr.addRRect(R); on_>0 and neon(S,B,trim(fr,0,max(.002,on_)),5.,.45+.55*hot); cv.drawCircle(xm-bw/2+hb*.5,y,hb*.27,fill(cmixs('#0B5E92','#FFFFFF',hot),e)); hot>0 and lt.drawCircle(xm-bw/2+hb*.5,y,hb*.36,fill(C.glow,.45*hot)); cv.drawPath(tpath(str(i+1),FG,hb*.36,xm-bw/2+hb*.5,y+hb*.125,'c'),fill(cmixs('#CFEFFF','#06304F',hot),e)); z=fit(q,FG,hb*.52,bw-hb*1.6); B.big(S,q,xm-bw/2+hb*1.0,y+z*.34,z,t,t_,bw,'l',col=cmixs('#A9D6EE','#FFFFFF',hot),shade=.3)
        wd_ and B.script(S,p.o['word'],W/2,H*(.205 if B.tall else .215),220 if B.tall else 190,t,p.t0+.3,1.0,W*.8); return B.out(S,B.bg((.5,.5),1.05 if B.tall else .8),.45,.5)
    return paint
@pic('how many of ten, a share of people, statistics about people, most, few','ten people stand as dark shapes; on the word as many of them light up as the number says',least=2.8,group='tiro',snd=(('number','click-rocker-soft',.0,-8.),),number=('8',2),of=('10',2),word=('qof',22),line=('',26))
def meeqo(B,p):
    W,H,C=B.W,B.H,B.T; g=lambda s:int(re.sub(r'\D','',str(s)) or 0); N=int(clamp(g(p.o['of']) or 10,2,20)); k_=int(clamp(g(p.o['number']),0,N)); t1=p.T('number',.35); nm=['m0','w0','m2','w1','m3','w2','m4','w3','m1','w0']; rows=(1 if N<=5 else 2 if N<=10 else 3) if B.tall else (1 if N<=10 else 2); per=int(math.ceil(N/rows)); hm=min(H*(.205 if B.tall else .36)*(1 if rows<3 else .72),W*.86/per/.36); y0=H*(.545 if rows>1 else .62) if B.tall else H*(.83 if rows==1 else .60)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; 
        for i in range(N):
            rw,c=divmod(i,per); m=min(per,N-rw*per); x=W/2+(c-(m-1)/2)*(W*.86/per); y=y0+rw*hm*1.16; e=P(t,p.t0+.05*i,.8,ENTER); on_=P(t,t1-.1+.07*i,.55,ENTER) if i<k_ else 0.; q=xform(shade_of(nm[i%10],hm*(.94+.06*((i*7)%3)/2)),1,1,x,y+(1-e)*40)
            if e<=0: continue
            lt.save(); lt.translate(x,y+4); lt.scale(1,.2); lt.drawCircle(0,0,hm*.32,skia.Paint(Shader=rad((0,0),hm*.32,[(C.glow,.5*on_),(C.glow,0.)]))); lt.restore(); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((0,y-hm),(0,y),[cmixs('#03182B','#FFFFFF',on_),cmixs('#020B16',C.glow,on_*.85)]),Alphaf=e)); on_>0 and lt.drawPath(q,fill(C.glow,.50*on_,MaskFilter=bmask(7))); on_<1 and B.rim(cv,q,'#CFEFFF',.55*e*(1-on_),4,-5,2.)
        z=300 if B.tall else 220; y=H*(.255 if B.tall else .245 if p.o['line'] else .30); nb=str(p.o['number']); w1=tw(nb,FG,z); s2=' / '+str(p.o['of']); w2=tw(s2,FG,z*.52); x=W/2-(w1+w2)/2; B.big(S,nb,x,y,z,t,t1-.05,W,'l'); lt.save(); t>t1 and lt.drawPath(tpath(nb,FG,z,x,y,'l',-.005),fill(C.glow,.35*math.exp(-(t-t1)*1.6)+.10)); lt.restore(); B.big(S,s2,x+w1,y,z*.52,t,t1+.1,W,'l',col=cmixs(C.glow,'#FFFFFF',.4)); l=p.o['word']; l and big_(cv,l,HK,fit(l,HK,72 if B.tall else 62,W*.84),W/2,y+(108 if B.tall else 90),t,t1+.2,C.ink,'c',shade=.4); p.o['line'] and big_(cv,p.o['line'],HK,fit(p.o['line'],HK,54 if B.tall else 46,W*.84),W/2,H*.826 if B.tall else y+(148 if l else 84),t,p.T('line',.65),cmixs(C.glow,'#FFFFFF',.5),'c',shade=.4); return B.out(S,B.bg((.5,.55),1.05 if B.tall else .8),.45,.5)
    return paint
@pic('call to action: follow, share, write to us, tell somebody about it','his picture stands as a screen with a frame of light in the blue room; the words are written below in neon',him=True,least=2.8,group='isaga',snd=(('lines','click-tap-soft',.0,-7.),),lines=(['raac','la wadaag'],(16,1,2)))
def raac(B,p):
    W,H,C=B.W,B.H,B.T; F=B.F; V=p.o['lines']; n=len(V); T=p.Ts('lines',.20,.65); T=[min(x,p.end-1.1) for x in T]; w,h,cx,cy=(W*.62,H*.375,W*.5,H*.325) if B.tall else (W*.36,H*.74,W*.27,H*.485)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; e=P(t,p.t0,1.0,ENTER); k=P(t,p.t0,p.end-p.t0+1.4,SOFT); v=talk(F,t); fy=cy+h/2
        for i in range(16): r=(.36+i*.20)*W*(.5 if B.tall else .30)*(1+.02*math.sin(t*2-i)); cv.drawOval(skia.Rect.MakeLTRB(cx-r,fy+60-r*.16,cx+r,fy+60+r*.16),stroke(C.glow,2.,(.34*(1-i/16))*(.35+.65*(.5+.5*math.sin(t*5-i*.9))*(.3+.7*v))*e))
        z=1+.03*k; [(c.save(),c.translate(cx,cy),c.scale(z,z),c.translate(-cx,-cy)) for c in (cv,lt)]; R=rr(cx-w/2,cy-h/2,w,h,44); cv.drawRRect(R,fill('#010812',.6,MaskFilter=bmask(40))); cv.save(); cv.clipRRect(R,True); _photo(B,F.foot(int(round(t*F.fps))),cv,cx-w/2,cy-h/2,w,h,1.); cv.restore(); fr=skia.Path(); fr.addRRect(R); neon(S,B,trim(fr,0,max(.002,e)),6.); [c.restore() for c in (cv,lt)]
        for i,(q,t_) in enumerate(zip(V,T)):
            if B.tall: B.script(S,q,W/2,H*(.665+.125*i),210 if n>1 else 250,t,t_-.05,1.0,W*.82)
            else: B.script(S,q,W*.50,H*(.40+.27*i if n>1 else .54),230,t,t_-.05,1.0,W*.44,'l')
        return B.out(S,B.bg((cx/W,cy/H),1.05 if B.tall else .75),.45,.5)
    return paint
SK.more='"way" (qalbi): garaac, jab or bogso; (labaqof): xir or go. "start" (mawjad): duufaan or deggan. "ladder" (god): haa or maya. "mood" (madax): jahawareer or deggan. In suaal "text" is the question itself.'
