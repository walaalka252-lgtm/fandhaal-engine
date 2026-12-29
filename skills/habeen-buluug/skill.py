"""Habeen Buluug: a drawn documentary: deep blue night, one warm light, stars, sea; classic letters, old papers, ships, maps."""
from studio.blad import *; from studio.blad import _stars,_fillpoly
from studio import old as O, more as _more
from studio.places import spot
from studio.skill import Skill
BO,BI,CAP='bodoni-moda-500','bodoni-moda-400i','hanken-grotesk-700'
SK=Skill('habeen-buluug','Habeen Buluug','2D',('hanken-grotesk-700',BI),'line',accent='#FFC98A',run=1,rs=1.,first=1.6,
  look='drawn: a deep blue night with stars and one warm amber light; classic high-contrast letters (Bodoni) with a slanted second voice, small capitals in amber; old paper, engraving, sea that mirrors',
  good='documentary, true events, investigation, news, ships and the sea, places, what happened when',colours='the warm light and the small capitals take your first colour if it is warm; the night stays blue',place=sheet_,
  into=(circle((540,900),'#9DB8E8',12.),1.3),turn=lambda F,i:((soft(20),1.10) if i%3 else (circle(((420,760),(690,1040))[i//3%2] if F.tall else ((760,520),(1180,560))[i//3%2],'#9DB8E8',10.),1.25)))
pic=SK.pic; IV='#F4EDE1'
def tone(F):
    am=warm_(F,'#FFC98A'); return Tone(n='habeen',bg=['#2C62B8','#16366F','#0A1836','#040A17'],glow='#BFD4FF',ink=IV,acc=am,body='#050912',warm=am,low='#0A1736',f=(BO,CAP,BI),h=258.)
_Z={}
def ready(B):
    """the drawn parts of the ship film know the size of this film"""
    if _Z.get('size')!=(B.W,B.H): _Z.clear(); _Z['size']=(B.W,B.H); O.use(B.W,B.H)
def over(B,S,a,glow=.45,wide=.45,gain=1.):
    """the sheet with letters and light laid over a finished picture (BGR)"""
    w,h=S.W,S.H; bg=a[...,:3] if a.shape[1]==w and a.shape[0]==h else cv2.resize(a[...,:3],(w,h),interpolation=cv2.INTER_AREA); return B.out(S,bg.astype(np.float32),glow,wide,gain)
def night_sea(B,yh,key='s',cam=5.,emb=.0,glow='#7A5BFF',n=900,wind=5.5,cols=('#03030B','#080619','#150E42','#33238C')):
    ready(B); k=(key,yh)
    if k not in _Z: _Z[k]=(O.sea.Sky(yh,glow=glow,emb=emb,n=int(n*B.W/1080),cols=cols,pos=(0,.40,.78,1)),O.sea.Sea(yh,cam=cam,wind=wind,tile=52.,seed=3))
    return _Z[k]
def bgra_(a): return np.ascontiguousarray(np.dstack([a[...,:3],np.full(a.shape[:2],255,np.uint8)]))
def canvas_(a): sf=skia.Surface(a,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType); return sf,sf.getCanvas()
def dark_foot(cv,B,h=520,al=.8,top=False): cv.drawRect(skia.Rect.MakeWH(B.W,h) if top else skia.Rect.MakeLTRB(0,B.H-h,B.W,B.H),skia.Paint(Shader=lin((0,0),(0,h),[('#040814',al),('#040814',0.)]) if top else lin((0,B.H-h),(0,B.H),[('#040814',0.),('#040814',al)])))
def _atlas(w=6144):
    """land and coast on a flat sheet"""
    from studio.earth import coastlines; h=w//2; L=skia.Path()
    for r in coastlines('50m'):
        q=[list(r[0])]
        for x,y in r[1:]:
            while x-q[-1][0]>180: x-=360
            while x-q[-1][0]<-180: x+=360
            q.append([x,y])
        if abs(q[-1][0]-q[0][0])>180: b=-90 if np.mean([v[1] for v in q])<0 else 90; q+=[[q[-1][0],b],[q[0][0],b]]
        for k in (-360,0,360): L.addPoly([skia.Point((x+k+180)/360*w,(90-y)/180*h) for x,y in q],True)
    L.setFillType(skia.PathFillType.kEvenOdd); o=[]
    for pa in (fill('#FFFFFF'),stroke('#FFFFFF',2.8)): a=np.zeros((h,w,4),np.uint8); s,cv=on(a); cv.drawPath(L,pa); s.flushAndSubmit(); o.append(a[...,3].copy())
    return tuple(o)
@pic('the world, far countries, a journey, migration, trade between places, where something is known','a globe engraved in fine lines turns in the night; a golden way goes from place to place',least=3.4,places=(['Muqdisho','London'],(40,1,3)),label=('',18),group='meel',snd=(('places','click-rocker-soft',.0,-8.),))
def dunida(B,p):
    from studio.places import spot; from studio.earth import ll; W,H,C=B.W,B.H,B.T; Q=[spot(x) for x in (p.o['places'] if not(len(p.o['places'])==3 and isinstance(p.o['places'][1],(int,float))) else [p.o['places']])]; T=p.Ts('places',.12,.62); land,coast=_atlas(); w=land.shape[1]; R=478. if B.tall else 430.; gx,gy=(W/2,H*.455) if B.tall else (W*.64,H*.52); q0=B.q; n=int(2*R*q0)+8; yy,xx=np.mgrid[0:n,0:n].astype(np.float32); X,Y=(xx-n/2+.5)/(R*q0),-(yy-n/2+.5)/(R*q0); r2=X*X+Y*Y; Zz=np.sqrt(np.clip(1-r2,0,1)); rr_=np.sqrt(r2); A=np.clip((1-rr_)*R*q0+.5,0,1); l=np.array([-.45,.62,.64]); l/=np.linalg.norm(l); D=np.clip(X*l[0]+Y*l[1]+Zz*l[2],0,1)[...,None]; nz=tex.fb(512,1024,sc=7,oc=5,seed=4); gold=C.acc if C.n in('habeen','dab') else '#FFC27A'
    b=[bgr(x) for x in ((C.bg[3],C.bg[1]) if C.dark else ('#1E2A44','#51739A'))]; ld=[bgr(x) for x in ((cmixs(C.bg[2],C.bg[1],.2),cmixs(C.bg[1],C.bg[0],.8)) if C.dark else ('#6E4A4E','#E9BE8C'))]; hl,cl=bgr(cmixs(C.glow,'#FFFFFF',.15)),bgr(cmixs(C.glow,'#FFFFFF',.55)); P3=[ll(q[1],q[2]) for q in Q]; c0=sum(P3); c0=c0/np.linalg.norm(c0); lo,la=math.degrees(math.atan2(c0[0],c0[2])),math.degrees(math.asin(clamp(c0[1],-1,1)))
    def way(a,b_): w_=math.acos(clamp(float(a@b_),-1,1)); k=np.linspace(0,1,110)[:,None]; return (np.sin((1-k)*w_)*a+np.sin(k*w_)*b_)/max(1e-6,math.sin(w_))*(1+.03*w_**1.2*np.sin(np.pi*k))
    WY=[way(a,b_) for a,b_ in zip(P3,P3[1:])]; OUT=[]      # a name stands on the outer side of its place
    _e=np.array([math.cos(math.radians(lo)),0,-math.sin(math.radians(lo))]); _m=np.cross(ll(lo,la),_e); FL=np.array([[v@_e,-(v@_m)] for v in P3],float)
    for i,v in enumerate(FL): d=v-FL.mean(0) if len(FL)>1 else np.array([.6,-1.]); d=d/max(1e-6,np.hypot(*d)); OUT.append((float(np.clip(d[0]*1.2,-1,1)),-1. if d[1]<=(.15 if i else 0) else 1.))
    def paint(t):
        u=t-p.t0; z=GO(clamp(u/3.4)); lon,lat=lo+58*(1-z)-u*.9+3.,la*.78+4; a,e_=math.radians(lon),math.radians(lat); f=ll(lon,lat); e=np.array([math.cos(a),0,-math.sin(a)]); m=np.cross(f,e); G=[X*float(e[i])+Y*float(m[i])+Zz*float(f[i]) for i in range(3)]; uu=((np.arctan2(G[0],G[2])/(2*np.pi)+.5)*w).astype(np.float32); vv=((.5-np.arcsin(np.clip(G[1],-1,1))/np.pi)*w/2).astype(np.float32); s_=lambda x:cv2.remap(x,uu,vv,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype(np.float32)[...,None]/255; la_,co=s_(land),s_(coast); st=w/360*1.25; wv=np.clip(.35+(cv2.remap(nz,(uu/w*1023),(vv/w*2*511),cv2.INTER_LINEAR)-.38)*2.6,.12,1.); ht=np.clip(1.85*wv-np.abs(((vv/st)%1)-.5)*3.6+.35,0,1)[...,None]; gd=(np.clip(1.4-np.abs(((uu/w*24)%1)-.5)*-2-0,0,0)); gr=np.maximum(np.clip(1-np.minimum((uu/w*24)%1,1-(uu/w*24)%1)*w/24/3.2,0,1),np.clip(1-np.minimum((vv/w*24)%1,1-(vv/w*24)%1)*w/24/3.2,0,1))[...,None]
        im=(b[0]*(1-D)+b[1]*D); im=im+gr*hl*.10; im=im*(1-la_)+(ld[0]*(1-D)+ld[1]*D)*la_; im+=la_*ht*hl*(.06+.52*D); im+=co*cl*(.12+.55*D); im+=(np.clip(rr_,0,1)**5)[...,None]*hl*.42*(.30+.70*D); im=np.dstack([np.clip(im,0,255)*A[...,None],A*255]).astype(np.uint8); S=B.sheet(); cv,lt=S.cv,S.lt; k=.965+.035*z+.004*u; C.dark and _stars(B,S,t,170,1.)
        cv.drawCircle(gx,gy,R*1.62,skia.Paint(Shader=rad((gx,gy),R*1.62,[(C.glow if C.dark else '#FFF6E0',.0),(C.bg[0] if C.dark else '#FFF6E0',.62),(C.bg[0] if C.dark else '#FFF6E0',.20),(C.bg[0] if C.dark else '#FFF6E0',0.)],[.52,.61,.76,1.]))); cv.save(); lt.save()
        for c_ in (cv,lt): c_.translate(gx,gy); c_.scale(k,k)
        i_=skia.Image.fromarray(np.ascontiguousarray(im),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType); cv.drawImageRect(i_,skia.Rect.MakeLTRB(-n/2/q0,-n/2/q0,n/2/q0,n/2/q0),skia.SamplingOptions(skia.FilterMode.kLinear)); pj=lambda q:(float(q@e)*R,-float(q@m)*R,float(q@f))
        for i,wy in enumerate(WY):
            g=P(t,T[i]+.35,max(.9,min(2.2,T[i+1]-T[i]+.1)),SOFT); q=[pj(v) for v in wy[:max(2,int(110*g))]]; q=[(x,y) for x,y,z_ in q if z_>-.02 or math.hypot(x,y)>R]
            if g>0 and len(q)>1: pa=poly(q); lt.drawPath(pa,stroke(gold,7.,.55)); cv.drawPath(pa,stroke('#FFE9C8',5.,1.,PathEffect=skia.DashPathEffect.Make([2.,13.],0))); lt.drawCircle(*q[-1],8,fill('#FFE9C8',1-P(g,.97,.03)))
        L_=[]
        for i,(q,v) in enumerate(zip(Q,P3)):
            x,y,z_=pj(v); o=P(t,T[i],.7,ENTER)*clamp(z_*6); pu=(t*.55+i*.4)%1
            if o>0: lt.drawCircle(x,y,34,skia.Paint(Shader=rad((x,y),34,[(gold,.8*o),(gold,0.)]))); cv.drawCircle(x,y,8,fill('#FFF1DA',o)); cv.drawCircle(x,y,10+22*pu,stroke('#FFE2B0',2.4,(1-pu)*o)); L_.append((q[0],x*k+gx,y*k+gy,T[i],o))
        cv.restore(); lt.restore(); ys=[a_[2] for a_ in L_]
        for i,(nm,x,y,ti,o) in enumerate(L_):
            mx=sum(a_[1] for a_ in L_)/len(L_) if len(Q)>1 else gx-R*.4; my=sum(a_[2] for a_ in L_)/len(L_) if len(Q)>1 else gy; sx,sy=OUT[i]; z_=fit(nm,C.f[0],104,W*.42 if B.tall else W*.24); wd=tw(nm,C.f[0],z_); ex,ey=x+sx*(120 if B.tall else 100),y+sy*(150 if B.tall else 120); low=not B.tall and ey+z_>H*.85; ex,ey=(x+(1 if sx>=0 else -1)*150,H*.85-z_*.92) if low else (ex,ey); X0=clamp(ex-wd/2+(1 if sx>=0 else -1)*wd*.5 if low else ex-wd/2+sx*wd*.38,50,W-50-wd); kk=P(t,ti+.1,.7,SOFT); cv.drawLine(x+(ex-x)*.12,y+(ey-y)*.12,x+(ex-x)*(.12+.82*kk),y+(ey-y)*(.12+.82*kk),stroke('#FFE2B0',2.6,.9*kk)); big_(cv,nm,C.f[0],z_,X0,ey+(z_*.92 if sy>0 else -14),t,ti+.25,'#FFFFFF','l',shade=.75)
        if p.o['label']: B.tall and B.big(S,p.o['label'],W/2,H*.125,150,t,p.t0+.8,W*.84) or not B.tall and B.big(S,p.o['label'],W*.06,H*.50,170,t,p.t0+.8,W*.32,'l')
        return B.out(S,B.bg((gx/W,gy/H),1.15,stops=[(0.,C.bg[2]),(.5,cmixs(C.bg[2],C.bg[3],.5)),(1.,C.bg[3])] if C.dark else None,key=1),.40,.40,1.1)
    return paint
@pic('goals, great plans, ambition, something hard that is climbed, the top','mountains in the haze; a flag goes up on one summit after another, the sun rises behind the highest',least=3.2,peaks=(['qorshe','hadaf','yool'],(14,1,3)),word=('',14),group='jid')
def buuro(B,p):
    W,H,C=B.W,B.H,B.T; T=p.Ts('peaks',.12,.72); n=len(T); tall=B.tall; base=H*(.845 if tall else .93); hh=H*(.455 if tall else .60); PX={1:[.56],2:[.29,.68],3:[.19,.47,.765]}[n]; PH={1:[1.],2:[.60,1.],3:[.47,.70,1.]}[n]; HW={1:[.62],2:[.40,.52],3:[.30,.38,.48]}[n] if tall else {1:[.34],2:[.25,.30],3:[.20,.23,.27]}[n]; last=T[-1]; sun=(min(.90,PX[-1]+(.20 if n<3 else .125) if tall else PX[-1]+.105)*W,base-hh*.90)
    def side(r,x0,y0,hw,sg,m=15):
        s_=np.linspace(0,1,m); x=x0+sg*hw*(s_**.88+np.r_[0,(r.rand(m-1)-.5)*.055]); y=y0+(base+60-y0)*(s_+np.r_[0,(r.rand(m-1)-.5)*.030]); return np.c_[x,y]
    M=[]
    for i,(x,h,w_) in enumerate(zip(PX,PH,HW)):
        r=np.random.RandomState(70+i*7+B.F.sd%50); x0,y0,hw=x*W,base-hh*h,w_*W; L,R_=side(r,x0,y0,hw,-1),side(r,x0,y0,hw,1); m=15; s_=np.linspace(0,1,m); zz=np.cumsum((r.rand(m)-.5)*.11); K=np.c_[x0+hw*(zz*np.linspace(.4,1,m)+.05*s_),y0+(base+60-y0)*s_]; K[0]=(x0,y0); sp=[]
        for sg,E in ((-1,L),(1,R_)):
            for q in range(6): a=1+int(r.rand()*7); b=min(m-1,a+2+int(r.rand()*4)); f=.35+.55*r.rand(); e=K[b]+(E[min(m-1,b+1)]-K[b])*f; sp.append((sg,[tuple(K[a]),tuple(K[a]+(E[a]-K[a])*f*.8),tuple(e),tuple(K[b])],r.rand()))
        M.append((x0,y0,L,R_,K,sp))
    far=[B.ridge(11+7*k,base-hh*(.42-.17*k),H*.085,rough=.9)*[1.4,1]-[W*.2,0] for k in range(2)]; near=B.ridge(47,base+H*.02,H*.040)*[1.4,1]-[W*.2,0]; lit=cmixs(C.warm,C.bg[0],.42) if C.dark else '#F6C9A0'; dk=cmixs(C.body,C.bg[2],.55) if C.dark else '#74404A'
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0; up=P(t,p.t0+.3,5.,SOFT); C.dark and _stars(B,S,t,120,.45); sx,sy=sun[0]+u*2,sun[1]+150-150*up; R=W*(.38 if tall else .20); cv.drawCircle(sx,sy,R,skia.Paint(Shader=rad((sx,sy),R,[(C.glow,.80),(C.glow,.26),(C.glow,0.)],[0,.42,1]))); lt.drawCircle(sx,sy,R*.24,fill(C.glow,.85)); cv.drawCircle(sx,sy,R*.24,fill('#FFFFFF' if not C.dark else cmixs(C.glow,'#FFFFFF',.5)))
        for q,a,px in ((far[0],.62,.25),(far[1],.38,.45)): cv.save(); cv.translate(-u*4*px,u*2*px); y0=float(q[:,1].min()); cv.drawPath(_fillpoly(q,H+40),skia.Paint(AntiAlias=True,Shader=lin((0,y0),(0,base),[cmix(cmixs(C.bg[2],C.bg[3],.4),C.bg[0],a),cmix(C.bg[1],C.bg[0],.35)]))); cv.restore()
        for i,(x0,y0,L,R_,K,sp) in enumerate(M):
            cv.save(); lt.save()
            for c in (cv,lt): c.translate(-u*3.4*(.6+.2*i),u*1.8)
            sg=-1 if sx<x0-5 else 1; A=lin((0,y0),(0,base),[lit,cmixs(C.bg[1],C.bg[0],.35),cmixs(C.bg[2],C.bg[1],.4)],[0,.42,1]); Bk=lin((0,y0),(0,base),[cmixs(dk,C.bg[1],.25),dk,cmixs(C.bg[2],C.bg[1],.25)],[0,.5,1]); fl=skia.Path(); fl.addPoly([skia.Point(*map(float,q)) for q in np.vstack([L[::-1],R_[1:]])]+[skia.Point(float(R_[-1][0]),H+40),skia.Point(float(L[-1][0]),H+40)],True); cv.drawPath(fl,skia.Paint(AntiAlias=True,Shader=Bk)); E=L if sg<0 else R_; g=poly([tuple(q) for q in np.vstack([K,E[::-1]])],True); cv.drawPath(g,skia.Paint(AntiAlias=True,Shader=A)); cv.save(); cv.clipPath(fl,True)
            for s1,q,v in sp: on_=s1==sg; cv.drawPath(poly(q,True),fill(dk if on_ else cmixs(C.bg[1],C.bg[0],.5),(.16+.26*v) if on_ else .10+.16*v))
            cv.restore(); B.rim(cv,fl,C.warm,.85,sg*5,-7,3.); fk=P(t,T[i],.8,ENTER); m=100 if tall else 84; ink=C.ink if C.dark else C.body
            if fk>0: cv.drawLine(x0,y0+5,x0,y0-m*fk,stroke(ink,5.)); w_=66*P(t,T[i]+.25,.7,ENTER); a=np.linspace(0,1,14); pt=[(x0+3+w_*v,y0-m+4+5*math.sin(v*5-t*4)*v) for v in a]+[(x0+3+w_*v,y0-m+42+5*math.sin(v*5-t*4)*v) for v in a[::-1]]; w_>3 and cv.drawPath(poly(pt,True),fill(C.acc if C.n!='neon' else '#FFFFFF'))
            cv.restore(); lt.restore(); y1=base-hh*(.20-.09*i); cv.drawRect(skia.Rect.MakeLTRB(0,y1-H*.12,W,H),skia.Paint(Shader=lin((0,y1-H*.12),(0,y1+H*.10),[(cmixs(C.bg[1],C.bg[0],.35),0.),(cmixs(C.bg[1],C.bg[0],.30),.50),(cmixs(C.bg[2],C.bg[1],.5),.0)],[0,.55,1]))); z=fit(p.o['peaks'][i],C.f[0],62 if tall else 54,W*(.40 if n<3 else .33)); wd=tw(p.o['peaks'][i],C.f[0],z); big_(cv,p.o['peaks'][i],C.f[0],z,clamp(x0,wd/2+46,W-wd/2-46),y0-m-34+u*1.8,t,T[i]+.15,ink,'c',shade=.55 if C.dark else 0.)
        cv.save(); cv.translate(-u*7,u*3); q=near; g=_fillpoly(q,H+40); cv.drawPath(g,skia.Paint(AntiAlias=True,Shader=lin((0,base),(0,H),[cmixs(C.body,C.bg[2],.35),C.body]))); B.rim(cv,g,C.warm,.30,0,-5,3.); cv.restore()
        if p.o['word']: B.big(S,p.o['word'],W*.07,H*(.150 if tall else .19),150,t,p.t0+.8,W*(.74 if tall else .44),'l')
        return B.out(S,B.bg((sun[0]/W,sun[1]/H),1.1 if tall else .8),.35,.5)
    return paint
@pic('a city, a town, a country, a home, a neighbourhood, a market place, where somebody lives; a place that grows','houses at the water at night; window after window lights up, the name stands above',least=2.8,name=('Muqdisho',14),kicker=('',18),line=('',22),group='meel',snd=(('name','click-rocker-soft',.0,-9.),))
def magaalo(B,p):
    W,H,C=B.W,B.H,B.T; tall=B.tall; t1=min(p.T('name',.25),p.t0+1.6); hz=H*(.640 if tall else .72); r=np.random.RandomState(B.F.sd%997+3); warm='#FFD08A' if C.n!='dab' else '#FFC27A'; L=[]
    for j,(sc,n) in enumerate(((.62,16 if tall else 26),(.84,11 if tall else 19),(1.12,7 if tall else 13))):
        x=-60.; row=[]
        while x<W+60: w=(110+130*r.rand())*sc; h=(112+215*r.rand()**1.7)*sc*(1. if tall else .9)*(1.12-.4*abs((x+w/2)/W-.52)); row.append((x,w,h,r.randint(4),r.rand(),[(a,b,r.rand(),r.rand()) for a in range(int(w/(30*sc))) for b in range(int(h/(44*sc)))])); x+=w+(4+14*r.rand())*sc
        L.append((sc,row))
    def town(cv,lt,t,mir=False):
        g=P(t,p.t0+.35,max(1.8,min(3.8,(p.b-p.a)*.7)),LIN)
        for j,(sc,row) in enumerate(L):
            c0=cmixs(C.body,C.bg[1] if C.dark else C.bg[2],(.78,.46,.16)[j]); y0=hz-(26,12,0)[j]
            for x,w,h,k,v,win in row:
                x_=x-(t-p.t0)*(1.5+2.*j); R=skia.Rect.MakeLTRB(x_,y0-h,x_+w,hz+4); cv.drawRect(R,skia.Paint(AntiAlias=True,Shader=lin((0,y0-h),(0,hz),[cmixs(c0,C.bg[0],.10),c0]))); cv.drawRect(skia.Rect.MakeLTRB(x_-4*sc,y0-h-9*sc,x_+w+4*sc,y0-h),fill(cmixs(c0,C.bg[0],.16)))
                if k==0: cv.drawRect(skia.Rect.MakeXYWH(x_+w*.58,y0-h-40*sc,30*sc,32*sc),fill(c0)); cv.drawRect(skia.Rect.MakeXYWH(x_+w*.58-3*sc,y0-h-44*sc,36*sc,6*sc),fill(cmixs(c0,C.bg[0],.16)))
                elif k==1: cv.drawLine(x_+w*.3,y0-h,x_+w*.3,y0-h-70*sc,stroke(c0,3*sc)); [cv.drawLine(x_+w*.3-(16-4*z)*sc,y0-h-(66-13*z)*sc,x_+w*.3+(16-4*z)*sc,y0-h-(66-13*z)*sc,stroke(c0,2.2*sc)) for z in range(3)]
                elif k==2: cv.drawRect(skia.Rect.MakeLTRB(x_+w*.12,y0-h-34*sc,x_+w*.62,y0-h),fill(c0))
                for a,b,q,e in win:
                    on_=clamp((g*1.25-q)*7)*(q<.74); X,Y=x_+(12+a*30)*sc,y0-h+(18+b*44)*sc
                    if Y+22*sc>hz-8: continue
                    cv.drawRRect(rr(X,Y,14*sc,21*sc,7*sc if k==3 else 1.5),fill(cmix(cmixs(c0,'#000000',.28 if C.dark else .10),warm,on_*(.62+.38*e)*(.95+.05*math.sin(t*(1+3*e)+q*30))))); lt is not None and on_>0 and e>.35 and lt.drawRect(skia.Rect.MakeXYWH(X,Y,14*sc,21*sc),fill(warm,(.30 if C.dark else .12)*on_*e))
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0; C.dark and _stars(B,S,t,170,hz/H*.8); cv.drawRect(skia.Rect.MakeLTRB(0,hz-520,W,hz),skia.Paint(Shader=lin((0,hz-520),(0,hz),[(C.glow,0.),(C.glow,.30)]))); mx,my=W*(.80 if tall else .84),H*(.33 if tall else .20); mr=W*(.052 if tall else .028); lt.drawCircle(mx,my,mr,fill('#FFF3D8' if C.dark else '#FFFFFF',.8)); cv.drawCircle(mx,my,mr,fill('#FFF3D8' if C.dark else '#FFFFFF')); town(cv,lt,t); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,hz,W,H)); cv.drawRect(skia.Rect.MakeLTRB(0,hz,W,H),skia.Paint(Shader=lin((0,hz),(0,H),[cmixs(C.bg[2],C.bg[1],.7),C.bg[3] if C.dark else C.bg[2]]))); cv.translate(0,2*hz); cv.scale(1,-1); cv.saveLayer(None,skia.Paint(Alphaf=.52,ImageFilter=skia.ImageFilters.Blur(3.2,11))); town(cv,None,t); cv.restore(); cv.restore()
        cv.drawRect(skia.Rect.MakeLTRB(0,hz,W,H),skia.Paint(Shader=lin((0,hz),(0,H),[(C.bg[3] if C.dark else C.bg[2],.10),(C.bg[3] if C.dark else C.bg[2],1.)]))); r_=np.random.RandomState(3)
        for i in range(90): a,b,e=r_.rand(3); y=hz+5+(H*.92-hz)*b**1.7; w_=(8+70*b)*(.5+e); lt.drawRRect(rr(a*W-w_/2+6*math.sin(t*.6+i),y,w_,1.4+2.6*b,1),fill(warm,.30*(1-b)*max(0,math.sin(t*(1+e)+i*2.1))*P(t,p.t0+.8,2.,SOFT)))
        cv.drawRect(skia.Rect.MakeLTRB(0,hz-3,W,hz+3),fill(cmixs(C.body,C.bg[1],.3))); yb=H*(.215 if tall else .24); al,xx=('c',W/2) if tall else ('l',W*.06); z=B.big(S,p.o['name'],xx,yb,220 if tall else 200,t,t1,W*(.86 if tall else .6),al); p.o['kicker'] and B.lab(S,p.o['kicker'],xx+(0 if tall else 4),yb-capheight(C.f[0],z)-46,t,p.t0+.7,36,al,None,W*.8); p.o['line'] and B.script(S,p.o['line'],xx,yb+130,116,t,min(p.T('line',.6),p.end-1.5),1.1,W*.7,al)
        return B.out(S,B.bg((.5,hz/H),1.0 if tall else .7,1.2),.35,.42)
    return paint
def _walk(): return json.load(open(os.path.join(HERE,'..','maps','walk.json')))
def _go(kind,ph,k,x,y,d=1):
    p=skia.Path(); [p.addPoly([skia.Point(float(x+a*k*d),float(y-b*k)) for a,b in q],True) for q in _walk()[kind][int(ph*12)%12]]; return p
@pic('a long way, a journey on foot, patience, old times, trade before ships and cars, livestock, the desert, going on and on','camels and their men walk along the edge of a dune against a great low sun',least=2.8,word=('safar',14),line=('',22),group='safar')
def safar(B,p):
    W,H,C=B.W,B.H,B.T; tall=B.tall; t1=p.T('word',.25); d=1 if B.r.rand()<.6 else -1; by=H*(.685 if tall else .78); k=92. if tall else 80.; sx,sy,R=W*(.5 if tall else .64),by-(330 if tall else 260),W*(.30 if tall else .155); q=np.linspace(-.1,1.1,220); crest=lambda x:by+34*np.sin(x/W*3.1+.6)+12*np.sin(x/W*7.7+2)
    D1=[np.c_[q*W,by-(150-60*j)*(1 if tall else .8)+(46-10*j)*np.sin(q*(4.1-j*.9)+j*1.7+1)] for j in range(2)]; D2=np.c_[q*W,crest(q*W)]; D3=np.c_[q*W,by+H*.10+60*np.sin(q*2.6+2.2)]; n=5 if tall else 7; gap=250 if tall else 262; speed=30.
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; u=t-p.t0; C.dark and _stars(B,S,t,130,.45); rs=P(t,p.t0,3.,SOFT); cv.drawCircle(sx,sy,R*2.1,skia.Paint(Shader=rad((sx,sy),R*2.1,[(C.glow,.60*rs),(C.glow,.18*rs),(C.glow,0.)],[0,.5,1]))); top=cmixs(C.glow,'#FFFFFF',.25); cv.drawCircle(sx,sy,R,skia.Paint(AntiAlias=True,Shader=lin((0,sy-R),(0,sy+R),[top,cmixs(C.acc if C.n in('dab','subax') else C.glow,C.bg[0],.45)])))
        for j,D in enumerate(D1): y0=float(D[:,1].min()); cv.drawPath(_fillpoly(D+[-u*(2+2*j)*d,0],H+20),skia.Paint(AntiAlias=True,Shader=lin((0,y0),(0,by+60),[cmixs(C.bg[1],C.bg[0],.62-.25*j),cmixs(C.bg[2],C.bg[1],.75-.25*j)])))
        cv.drawRect(skia.Rect.MakeLTRB(0,by-150,W,by+40),skia.Paint(Shader=lin((0,by-150),(0,by+40),[(C.glow,0.),(C.glow,.20)])))
        x0=W*(.5+(.30 if tall else .34)*d)+d*(u*speed-60)
        for i in range(n):
            x=x0-d*i*gap; y=float(crest(x))+3; ph=(u*speed/(1.62*k)+i*.37)%1
            if -260<x<W+260:
                g=_go('awr',ph,k,x,y,d); cv.drawPath(g,fill(C.body)); B.rim(cv,g,C.warm,.80,(-5 if x<sx else 5),-6,2.4)
                if i%2==0: xm=x+d*(210 if i==0 else 150)*k/92; ym=float(crest(xm))+3; g=_go('nin',(ph*1.6+.2)%1,k*1.02,xm,ym,d); cv.drawPath(g,fill(C.body)); B.rim(cv,g,C.warm,.80,(-5 if xm<sx else 5),-6,2.4)
                if i<n-1: a,b=(x-d*.62*k,y-1.60*k),(x-d*gap+d*1.72*k,float(crest(x-d*gap))-1.95*k); r_=skia.Path(); r_.moveTo(*a); r_.quadTo((a[0]+b[0])/2,max(a[1],b[1])+.35*k,*b); cv.drawPath(r_,stroke(C.body,2.6))
        g=_fillpoly(D2,H+20); cv.drawPath(g,skia.Paint(AntiAlias=True,Shader=lin((0,by-40),(0,H),[cmixs(C.body,C.bg[1],.42),cmixs(C.body,C.bg[2],.2),C.body],[0,.4,1]))); B.rim(cv,g,C.warm,.55,0,-6,3.); g=_fillpoly(D3+[u*7*d,0],H+20); cv.drawPath(g,skia.Paint(AntiAlias=True,Shader=lin((0,by+H*.05),(0,H),[cmixs(C.body,C.bg[2],.30),C.body]))); B.rim(cv,g,C.warm,.25,0,-5,3.)
        for i in range(34): a=(i*.61803)%1; b=(i*.7548)%1; xx=((a*W*1.2-u*d*(14+20*b))%(W*1.2))-W*.1; lt.drawCircle(xx,float(crest(xx))-6-34*b*b,1.2+1.8*b,fill(C.glow,.26*(.5+.5*math.sin(t*(1+b)+i))))
        yb=H*(.185 if tall else .22); al,xx=('c',W/2) if tall else ('l',W*.06); B.big(S,p.o['word'],xx,yb,200 if tall else 180,t,t1,W*(.84 if tall else .46),al); p.o['line'] and B.lab(S,p.o['line'],xx+(0 if tall else 4),yb+100,t,p.T('line',.6),36,al,None,W*(.8 if tall else .46)); return B.out(S,B.bg((sx/W,sy/H),1.05 if tall else .75),.35,.45)
    return paint

# ================================================================ papers
@pic('a person, his name, who he was, a ticket, a permit, a letter, a document; where and when','an old printed paper turns into the light over a dark sea chart: his name, his country and the year are written on it by hand, a stamp comes down',least=3.0,group='qoraal',snd=(('name','writing-pen-write',.0,-5.),('stamp','foley-stone-touch',.0,-5.)),name=('Cabdi Xasan',22),head=('WARQADDA SAFARKA',26),title=('SAFAR',12),labels=(['magaca','dalka','sanadka'],(16,3,3)),values=(['Soomaaliya','1960'],(16,2,2)),stamp=('LA AQBALAY',12),ship=('maya',4))
def tigidh(B,p):
    ready(B); W,H=B.W,B.H; T=O.ticket; o=dict(head=p.o['head'],name=p.o['title'],labels=p.o['labels'],stub='LAMBAR',sub='%s · %04d'%(p.o['title'],1000+B.F.sd%8999),ship=str(p.o['ship']).lower() not in('maya','no','')); im,shp=T.base(o); lay_=chart_(B,'Soomaaliya' if not o['ship'] else 'London',26.); tn=p.T('name',.20); t2=p.T('values',.52); ts=max(t2+.7,p.T('stamp',.72)); s0=(.90 if B.tall else .66); INK='#16264A'
    def paint(t):
        a=lay_(t); S=B.sheet(); cv=S.cv; u=t-p.t0; e=P(t,p.t0,1.5,ENTER); k=P(t,p.t0,p.end-p.t0+1.4,SOFT); rx,ry,rz=mix(16,-3,e)+2*math.sin(u*.5),mix(-34,-6,e)+10*k,mix(-9,-2.4,e)+2.4*k; sc=s0*mix(.80,1.,e)*(1+.05*k); M=T.persp(rx,ry,rz,sc,W/2,H*(.47 if B.tall else .52),T.TW,T.TH); cv.save(); cv.concat(M); cv.drawPath(shp,fill('#01040C',.62,MaskFilter=bmask(34))); cv.save(); cv.clipPath(shp,True); cv.drawImageRect(im,skia.Rect.MakeWH(T.TW,T.TH),skia.SamplingOptions(skia.CubicResampler.Mitchell()))
        T.script(cv,p.o['name'],112,744,min(150,150*600/max(1,tw(p.o['name'],'mr-de-haviland-400-normal',150))),SOFT(clamp((t-tn)/1.25)),col=INK); V=(p.o['values']+['',''])[:2]
        for i,(x,w_) in enumerate(((120,300),(480,270))): V[i] and T.script(cv,V[i],x,900,min(118,118*w_/max(1,tw(V[i],'mr-de-haviland-400-normal',118))),SOFT(clamp((t-t2-.45*i)/.8)),col=INK)
        T.stamp(cv,642,1148,P(t,ts,.34,bez(.3,0,.4,1.)),ring=p.o['stamp'],word=p.o['stamp']); g=-300+u*190; cv.drawRect(skia.Rect.MakeWH(T.TW,T.TH),skia.Paint(Shader=lin((g,0),(g+360,220),[('#FFFFFF',0.),('#FFFFFF',.15),('#FFFFFF',0.)]))); cv.drawRect(skia.Rect.MakeWH(T.TW,T.TH),skia.Paint(Shader=lin((0,0),(T.TW,T.TH),[('#FFF2D8',.10),('#0A1836',.0),('#0A1836',.34)],[0,.45,1]))); cv.restore(); cv.restore(); return over(B,S,a,.2,.2)
    return paint
def chart_(B,where,span=30.):
    """a sea chart in the dark: the coast glows, lines of the wind, a rose. -> f(t) picture"""
    n,lo,la=where if isinstance(where,tuple) else spot(where); W,H=B.W,B.H; q=W/span if B.tall else W/(span*1.7); X=lambda a,b:(W*.5+(a-lo)*q,H*.46-(b-la)*q*1.02); a=np.zeros((H,W,4),np.uint8); a[...,3]=255; sf,cv=canvas_(a); cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=rad((W*.62,H*.30),max(W,H)*.95,['#15305F','#0B1B3C','#050C1C']))); land=skia.Path()
    for pl in _more.land()['land']:
        for ring in (pl[:1] if isinstance(pl[0][0],(list,tuple)) else [pl]):
            Q=[X(x,y) for x,y in ring]
            if any(-200<x<W+200 and -200<y<H+200 for x,y in Q): land.addPoly([skia.Point(float(x),float(y)) for x,y in Q],True)
    cv.drawPath(land,fill('#1B3A6C',.55)); cv.save(); cv.clipPath(land,True); [cv.drawLine(-200+i*13,0,-200+i*13-H*.45,H,stroke('#6F9BE0',1.0,.13)) for i in range(int((W+H)/13))]; cv.restore(); cv.drawPath(land,stroke('#7FAAF0',9,.16,MaskFilter=bmask(7))); cv.drawPath(land,stroke('#A9C6F5',1.8,.75))
    for ox,oy,s_ in ((W*.20,H*.80,1.),(W*.86,H*.17,.8)):
        for i in range(32): an=2*math.pi*i/32+.12; cv.drawLine(ox,oy,ox+3000*math.cos(an),oy+3000*math.sin(an),stroke('#7FA4EC',1.1 if i%8 else 1.8,.07 if i%4 else .14))
        [cv.drawCircle(ox,oy,r*s_,stroke('#8FB2F2',1.3,.40)) for r in (70,78,120)]
        for i in range(8): an=2*math.pi*i/8+.12; L=(118 if i%2==0 else 70)*s_; f=lambda sg:poly([(ox+L*math.cos(an),oy+L*math.sin(an)),(ox+13*s_*math.cos(an+.75*sg),oy+13*s_*math.sin(an+.75*sg)),(ox,oy)],True); cv.drawPath(f(1),fill('#A9C6FF',.42)); cv.drawPath(f(-1),stroke('#A9C6FF',1.1,.5))
    for g in range(-180,181,5):
        x=X(g,0)[0]; -9<x<W+9 and cv.drawLine(x,0,x,H,stroke('#7FA4EC',1.,.10)); y=X(0,g)[1]; abs(g)<=80 and -9<y<H+9 and cv.drawLine(0,y,W,y,stroke('#7FA4EC',1.,.10))
    sf.flushAndSubmit(); im=a[...,:3].copy(); f=lambda t:im; f.X=X; f.q=q; return f
@pic('where it happened, a place, a country, the way from one place to another, a border, a region','a sea chart at night: the coast glows, an amber ring opens on the place, its name in large letters; with two places a line runs from one to the other',least=2.8,group='meel',snd=(('places','click-rocker-soft',.0,-8.),),places=(['Berbera'],(26,1,3)),kicker=('',22),line=('',24))
def khariidad(B,p):
    Q=[spot(x) for x in p.o['places']]; W,H,C=B.W,B.H,B.T; T=p.Ts('places',.15,.60); lo=[q[1] for q in Q]; la=[q[2] for q in Q]; sp=max(26. if len(Q)==1 else 10.,(max(lo)-min(lo))*1.9,(max(la)-min(la))*(1.45 if B.tall else 3.6)*(1 if B.tall else 1.)); mid=('',(max(lo)+min(lo))/2,(max(la)+min(la))/2); f=chart_(B,mid,sp); X=f.X; im=f(0); P_=[X(q[1],q[2]) for q in Q]; big1=len(Q)==1
    def paint(t):
        u=t-p.t0; k=P(t,p.t0,p.end-p.t0+1.4,SOFT); z=1.06+.10*k; cx,cy=P_[-1] if big1 else (W/2,H*.46); ax,ay=mix(W/2,cx,.35*k),mix(H/2,cy,.35*k); M=np.float32([[z,0,W/2-ax*z],[0,z,H/2-ay*z]]); a=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); g=lambda q:(q[0]*z+W/2-ax*z,q[1]*z+H/2-ay*z); S=B.sheet(); cv,lt=S.cv,S.lt; G=[g(q) for q in P_]
        for i in range(len(G)-1):
            (x0,y0),(x1,y1)=G[i],G[i+1]; e=P(t,T[i]+.25,max(.8,T[i+1]-T[i]),SOFT); d=math.hypot(x1-x0,y1-y0); mx,my=(x0+x1)/2-(y1-y0)*.16,(y0+y1)/2+(x1-x0)*.16; n=max(2,int(60*e)); pt=[((1-s)**2*x0+2*s*(1-s)*mx+s*s*x1,(1-s)**2*y0+2*s*(1-s)*my+s*s*y1) for s in np.linspace(0,e,n)] if e>0 else []
            if e>0: pa=poly(pt); cv.drawPath(pa,stroke(C.acc,4.,.95,PathEffect=skia.DashPathEffect.Make([16,11],0))); lt.drawPath(pa,stroke(C.acc,5.,.35)); hx,hy=pt[-1]; lt.drawCircle(hx,hy,9,fill('#FFE6BE',.9*(e<1)))
        for i,(x,y) in enumerate(G):
            e=P(t,T[i]-.15,.7,ENTER)
            if e<=0: continue
            for j in range(3): v=((t-T[i])*.42+j/3)%1; lt.drawCircle(x,y,14+v*(96 if big1 else 62),stroke(C.acc,3.2*(1-v)+.4,.55*(1-v)*e))
            cv.drawCircle(x,y,13*e,fill(C.acc)); cv.drawCircle(x,y,5.5*e,fill('#FFF6E6')); lt.drawCircle(x,y,34,skia.Paint(Shader=rad((x,y),34,[(C.acc,.7*e),(C.acc,0.)])))
            if not big1: z_=fit(Q[i][0],BO,86 if B.tall else 74,W*.44); w_=tw(Q[i][0],BO,z_); B.big(S,Q[i][0],clamp(x,w_/2+50,W-w_/2-50),y-44 if i%2==0 else y+44+z_*.72,z_,t,T[i]+.05,W*.46)
        if big1:
            y=H*(.755 if B.tall else .80); dark_foot(cv,B,H*.52,.86); p.o['kicker'] and B.lab(S,p.o['kicker'],W/2,y-150,t,T[0],34,'c'); B.big(S,Q[0][0],W/2,y,190 if B.tall else 170,t,T[0]+.10,W*.84); n_,a_,b_=Q[0]; s_=p.o['line'] or '%.1f° %s   %.1f° %s'%(abs(b_),'W' if b_>=0 else 'K',abs(a_),'B' if a_>=0 else 'G'); B.slant(S,s_,W/2,y+92,62,t,T[0]+.55,W*.8)
        elif p.o['line']: dark_foot(cv,B,H*.3,.8); B.slant(S,p.o['line'],W/2,H*(.80 if B.tall else .88),84,t,p.T('line',.7),W*.84)
        return over(B,S,a,.5,.45)
    return paint
@pic('what somebody said or wrote, a message, a telegram, a letter, a quotation, a witness','an old telegram lies in the lamp light; its words are typed letter by letter, a name stands below',least=3.0,group='qoraal',snd=lambda S,p,e,F:S.row('click-tick-crisp',[p.t0+.7+i*.115 for i in range(int(clamp((p.end-p.t0-1.6)/.115,6,26)))],db=-13.,cut=.5) if hasattr(S,'row') else None,text=('Waan nabad galnay. Markabku wuu degay.',120),name=('',26),head=('TELEGARAAM',18),date=('',20))
def telegaraam(B,p):
    ready(B); W,H=B.W,B.H; w,h=(900,1010) if B.tall else (1180,700); q=2; a_=np.zeros((h*q,w*q,4),np.uint8); sf,cv=canvas_(a_); cv.scale(q,q); pa=O.ticket.paper(w,h,seed=5); sh=skia.Path(); r=R_(4); pt=[(x,3+5*r.rand()) for x in np.linspace(0,w,46)]+[(w-3*r.rand(),y) for y in np.linspace(8,h-8,30)]+[(x,h-3-3*r.rand()) for x in np.linspace(w,0,46)]+[(3*r.rand(),y) for y in np.linspace(h-8,8,30)]; sh=poly(pt,True); cv.save(); cv.clipPath(sh,True); cv.drawImageRect(skia.Image.fromarray(np.ascontiguousarray(pa if pa.shape[2]==4 else bgra_(pa)),colorType=skia.kBGRA_8888_ColorType),skia.Rect.MakeWH(w,h),skia.SamplingOptions(skia.CubicResampler.Mitchell())); IK='#1A2744'; hd=p.o['head'].upper(); cv.drawPath(tpath(hd,'bodoni-moda-700-normal',fit(hd,'bodoni-moda-700-normal',84,w*.62,.06),w/2,128,'c',.06),fill(IK)); [cv.drawLine(60,y,w-60,y,stroke(IK,t_,.85)) for y,t_ in ((154,3.2),(162,1.),(218,1.))]
    lb=lambda s,x,y,al:cv.drawPath(tpath(s.upper(),CAP,19,x,y,al,.22),fill(IK,.8)); lb('Lambar %d'%(100+B.F.sd%899),66,198,'l'); lb(p.o['date'] or 'Degdeg',w-66,198,'r'); n=max(3,int((h-330)/92)); [cv.drawLine(60,218+92*(i+1),w-60,218+92*(i+1),stroke(IK,1.1,.40,PathEffect=skia.DashPathEffect.Make([2,5],0))) for i in range(n)]; cv.restore(); sf.flushAndSubmit(); im=skia.Image.fromarray(np.ascontiguousarray(a_),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType); f='courier-prime-700'; tx=p.o['text']; z=56.
    def wrap_(z):
        L,c=[],''
        for wd in tx.split():
            if tw((c+' '+wd).strip(),f,z)<=w-136: c=(c+' '+wd).strip()
            else: L.append(c); c=wd
        return L+[c]
    while len(wrap_(z))>n-(1 if p.o['name'] else 0) and z>26: z-=2
    L=wrap_(z); N=sum(len(l) for l in L); t0=p.t0+.55 if p.t0>0 else .25; t1=min(p.b+.1,p.end-.9); ch=chart_(B,'Soomaaliya',44.)
    def paint(t):
        a=ch(t); S=B.sheet(); cv=S.cv; u=t-p.t0; k=P(t,p.t0,p.end-p.t0+1.4,SOFT); e=P(t,p.t0,1.2,ENTER); cv.save(); cv.translate(W/2,H*(.455 if B.tall else .49)+40*(1-e)); cv.rotate(-2.6+1.6*k); z0=(1.0 if B.tall else 1.08)*(.95+.07*k); cv.scale(z0,z0); cv.translate(-w/2,-h/2); cv.save(); cv.translate(10,26); cv.drawPath(sh,fill('#01040C',.6,MaskFilter=bmask(28))); cv.restore(); cv.drawImageRect(im,skia.Rect.MakeWH(w,h),skia.SamplingOptions(skia.CubicResampler.Mitchell())); m=int(N*clamp((t-t0)/max(.4,t1-t0))+.5) if t>t0 else 0; y=218+92-20
        for l in L:
            s_=l[:m]; m-=len(s_); s_ and cv.drawPath(tpath(s_,f,z,68,y,'l'),fill('#141E38',.94)); m<=0 and len(s_) and t<t1 and cv.drawRect(skia.Rect.MakeXYWH(68+tw(s_,f,z)+3,y-z*.62,z*.5,z*.74),fill('#141E38',.55*(math.sin(t*16)>0))); y+=92
            if m<=0: break
        if p.o['name'] and t>t1-.1: O.ticket.script(cv,p.o['name'],w-90-min(420,tw(p.o['name'],'mr-de-haviland-400-normal',112)),h-56,min(112,112*420/max(1,tw(p.o['name'],'mr-de-haviland-400-normal',112))),SOFT(clamp((t-t1+.1)/.8)),col='#16264A')
        cv.drawPath(sh,skia.Paint(AntiAlias=True,Shader=rad((w*.30,h*.16),w*1.05,[('#FFD9A0',.20),('#0A1836',.05),('#0A1836',.46)],[0,.45,1]))); cv.restore(); return over(B,S,a,.2,.2)
    return paint
# ================================================================ the sea
def dhow_(cv,S,B,x,y,s,d,t,al=1.):
    """a dark dhow with a lantern, foot of the hull at x,y"""
    C=B.T; hull=lambda s:(lambda q:(q.moveTo(-150*s,-46*s),q.cubicTo(-90*s,-10*s,70*s,-6*s,176*s,-74*s),q.cubicTo(150*s,-20*s,120*s,12*s,84*s,14*s),q.lineTo(-104*s,14*s),q.cubicTo(-132*s,4*s,-146*s,-20*s,-150*s,-46*s),q.close(),q)[-1])(skia.Path()); sail=lambda s:(lambda q:(q.moveTo(-20*s,-330*s),q.cubicTo(70*s,-250*s,120*s,-150*s,136*s,-74*s),q.cubicTo(60*s,-60*s,-40*s,-58*s,-112*s,-66*s),q.cubicTo(-70*s,-150*s,-40*s,-240*s,-20*s,-330*s),q.close(),q)[-1])(skia.Path()); cv.save(); cv.translate(x,y); cv.rotate(1.4*math.sin(t*.9)); cv.scale(d,1); cv.drawLine(-20*s,-20*s,-6*s,-338*s,stroke('#0A1020',7*s)); sp=sail(s); cv.drawPath(sp,skia.Paint(AntiAlias=True,Shader=lin((-60*s,-330*s),(80*s,-60*s),['#3A5688','#1B2C52','#0E1730']))); [cv.drawLine(-20*s+i*22*s,-330*s+i*36*s,-100*s+i*34*s,-66*s,stroke('#0A1328',1.4,.35)) for i in range(6)]; B.rim(cv,sp,'#CFE0FF',.75,7,-5,3.); hp=hull(s); cv.drawPath(hp,skia.Paint(AntiAlias=True,Shader=lin((0,-70*s),(0,14*s),['#22314F','#0B1222']))); B.rim(cv,hp,C.warm,.65,0,-5,2.4); cv.restore(); lx,ly=x-d*128*s,y-92*s; cv.drawLine(lx,ly,lx,ly+44*s,stroke('#0A1020',3.)); cv.drawCircle(lx,ly,5.,fill('#FFF1DA')); cv.drawCircle(lx,ly,46*s,skia.Paint(Shader=rad((lx,ly),46*s,[(C.warm,.75),(C.warm,0.)]),BlendMode=skia.BlendMode.kPlus))
@pic('a date, a night, a year, a number, how it began, on the sea, silence before it happens','the night sea mirrors the stars; a large number or word hangs in the sky, a ship goes by under it: markab (old steamer), doon (dhow) or maya (only the sea)',least=2.8,group='tiro',snd=lambda S,p,e,F:S.air(p.t0+.1,min(p.end,p.t0+2.8),db=-14.),number=('14',10),line=('Abriil',22),kicker=('habeenkii',22),ship=('markab',7))
def badda(B,p):
    W,H,C=B.W,B.H,B.T; yh=int(H*(.625 if B.tall else .70)); sk,se=night_sea(B,yh,'badda'); t1=p.T('number',.18); kind=str(p.o['ship']).lower(); im,(ox,oy),_l=O.ship.draw_ship(12); k=(820. if B.tall else 760.)/(269*12); shp=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); I_=skia.Image.fromarray(np.ascontiguousarray(shp),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType); d=1 if B.r.rand()<.5 else -1
    def paint(t):
        u=t-p.t0; a,cv=sk.draw(t,dx=-u*2.2); L=p.end-p.t0+1.
        if kind not in('maya','no',''):
            x0=W/2-(60-u*(120/L))*d
            if kind=='doon': dhow_(cv,None,B,x0,yh+6,.88 if B.tall else .80,d,t)
            else:
                cv.save(); cv.translate(x0,yh+3+1.4*math.sin(t*.9)); cv.scale(d,1); w_=269*12*k
                for i,fx in enumerate((82.,117.,152.5,187.)):
                    for j in range(20): age=(j/20+t*.05+i*.13)%1; r=3+age*42; cv.drawCircle(-w_/2+fx*12*k-age*250-age*age*70,-43*12*k-age*62-9*math.sin(age*5+i),r,fill('#6F92D0',.10*(1-age)**1.3*min(1,age*9),MaskFilter=bmask(3+age*13)))
                cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-w_,-900,w_,2)); cv.drawImage(I_,-w_/2-ox*k,-oy*k,skia.SamplingOptions(skia.CubicResampler.Mitchell())); cv.restore(); cv.drawOval(skia.Rect.MakeLTRB(-w_*.36,-28*12*k,w_*.36,6),fill('#FFB060',.16,MaskFilter=bmask(26),BlendMode=skia.BlendMode.kPlus)); cv.restore()
        cv.flush(); a=np.ascontiguousarray(a); a[yh:,:,:3]=se.draw(a[...,:3],t,amp=.9,drift=(u*.4,-t*1.1),tint=(38,20,10)); O.sea.fog(a,yh-150,min(H,yh+110),t,.40,(214,150,170),sp=8); S=B.sheet(); y=H*(.355 if B.tall else .44); nb=str(p.o['number']); z=B.big(S,nb,W/2,y,440 if B.tall and len(nb)<4 else 300 if B.tall else 330,t,t1,W*.86); p.o['kicker'] and B.lab(S,p.o['kicker'],W/2,y-capheight(BO,z)-46,t,max(p.t0+.3,t1-.5),34,'c',None,W*.8); p.o['line'] and B.slant(S,p.o['line'],W/2,y+(118 if B.tall else 108),120 if B.tall else 104,t,min(p.T('line',.5),p.end-1.3),W*.8); return over(B,S,a,.4,.35)
    return paint
@pic('the greatest, the largest, a famous ship, power, pride, it comes nearer','the bow of a great steamer comes towards us out of the night, its name in gold, its lights in the water; large words stand above it',least=2.8,group='safar',snd=lambda S,p,e,F:S.air(p.t0+.1,min(p.end,p.t0+3.),db=-12.),word=('ugu weynaa',18),line=('',22),kicker=('markabkii',22),name=('TITANIC',12))
def markab(B,p):
    ready(B); W,H,C=B.W,B.H,B.T; t1=p.T('word',.25); L=p.end-p.t0+1.2; Bw=O.bow; name=p.o['name'].upper(); k0=.42*B.r.rand()
    def paint(t):
        if Bw.NAME[0]!=name: Bw.NAME[0]=name; Bw._B=None
        k=bez(.30,.10,.45,1)(clamp((t-p.t0+.3)/(L+.6))); pos=(mix(-10.5,-19.5,k),mix(2.1,3.4,k),mix(-34,-51,k)); look=(mix(-3.0,-5.7,k),mix(25.0,26.5,k),mix(23,30,k)); cam=Bw.Cam(pos,look,60 if B.tall else 44,W/2 if B.tall else W*.70,H/2 if B.tall else H*.56); yh=int(round(cam.horizon())); yh=max(40,min(H-60,yh)); key='bsky'
        if key not in _Z: _Z[key]=O.sea.Sky(1700,glow='#7A5BFF',emb=0,n=int(1500*W/1080),cols=('#03030B','#080619','#150E42','#33238C'),pos=(0,.40,.78,1)) if B.tall else O.sea.Sky(H,glow='#7A5BFF',emb=0,n=1500,cols=('#03030B','#080619','#150E42','#33238C'),pos=(0,.40,.78,1))
        sk=_Z[key]; dy=sk.yh-yh; a=np.zeros((H,W,4),np.uint8); a[...,3]=255
        if B.tall: a[:yh+2,:,:3]=np.vstack([sk.im,np.zeros((max(0,dy+yh+2-sk.im.shape[0]),W,3),np.uint8)])[dy:dy+yh+2]
        else: a[:yh+2,:,:3]=cv2.resize(sk.im[max(0,dy):dy+yh+2],(W,yh+2)) if dy>=0 else cv2.resize(sk.im,(W,yh+2))
        sf,cv=canvas_(a)
        for x,y,m,ph,sp in sk.st:
            Y=y-dy
            if 0<Y<yh-6: q=(.72+.28*math.sin(ph+t*sp*2.1))*(.18+.82*m)*clamp((yh-Y)/240,.10,1); cv.drawCircle(x,Y,.7+1.5*m,fill('#EFF4FF',q))
        PP,_=cam(np.array([[0,10,60.]])); x0=float(PP[0,0])
        for r,cc,sy in ((980,[('#5F8CF0',.60),('#3B66D0',.24),('#3B66D0',0.)],.62),(720,[('#FF9A5A',.42),('#FF6A3A',.12),('#FF5A1F',0.)],.26)): cv.save(); cv.clipRect(skia.Rect.MakeWH(W,yh+2)); cv.translate(x0,yh); cv.scale(1,sy); cv.drawCircle(0,0,r,skia.Paint(Shader=rad((0,0),r,cc,[0,.45,1]),BlendMode=skia.BlendMode.kPlus)); cv.restore()
        mir=np.zeros_like(a); mir[...,3]=255; hh=min(yh,H-yh); mir[yh:yh+hh,:,:3]=a[yh-hh:yh,:,:3][::-1]; mir[yh+hh:]=mir[yh+hh-1:yh+hh]; s2,c2=canvas_(mir); Bw.draw_bow(c2,cam,flip=True); s2.flushAndSubmit()
        for i,z in enumerate((82,116.5,152.)):
            for j in range(22): age=(j/22+t*.045+i*.17)%1; q,_=cam(np.array([[1.5+age*30,43.5+age*22+2.2*math.sin(age*6+i),z+4+age*50]])); r=(12+age*140)*(1-.18*i); cv.drawCircle(float(q[0,0]),float(q[0,1]),r,fill('#5878C8',.055*(1-age)**1.2*min(1,age*9),MaskFilter=bmask(r*.42),BlendMode=skia.BlendMode.kPlus))
        sk_=('sea',yh)
        if sk_ not in _Z:
            for q in [q for q in _Z if isinstance(q,tuple) and q[0]=='sea']: _Z.pop(q)
            _Z[sk_]=O.sea.Sea(yh,cam=3.2,wind=6.5,tile=46.,seed=3)
        sf.flushAndSubmit(); a[yh:,:,:3]=_Z[sk_].draw_m(mir[...,:3],t,amp=1.0,drift=(0,-t*2.2),n=7); zz=np.linspace(0,60,46)
        def wake(sd):
            for q in range(3): y2=.9*np.exp(-zz/7)*(1-.2*q)+.10; off=.22+q*.75*(1-np.exp(-zz/9))+zz*.05*q; d,zc=cam(np.stack([sd*(Bw.hb_(zz,0*zz)+off),y2*(1-.3*q),zz],-1)); f=1-np.arange(len(zz))/len(zz); cv.drawPath(O.vp.ribbon(d,(.62-.14*q)*cam.k/zc*(.25+.75*f)),fill('#E2ECFF',(.50,.24,.15)[q],MaskFilter=bmask(2.0+q*1.8)))
        wake(1); Bw.draw_bow(cv,cam); wake(-1); sf.flushAndSubmit(); O.sea.fog(a,max(0,yh-170),min(H,yh+130),t,.42,(235,130,150),sp=9); S=B.sheet(); al='l'; x=W*.075 if B.tall else W*.06; y=H*(.185 if B.tall else .44); dark_foot(S.cv,B,H*(.36 if B.tall else .0)+1,.70,True); z=150 if B.tall else 140; p.o['kicker'] and B.lab(S,p.o['kicker'],x+4,y-z*.86-34,t,max(p.t0+.3,t1-.4),32,al,None,W*.6); B.big(S,p.o['word'],x,y,z,t,t1,W*(.86 if B.tall else .46),al); p.o['line'] and B.slant(S,p.o['line'],x,y+z*.86,112,t,p.T('line',.6),W*(.86 if B.tall else .46),al); return over(B,S,a,.4,.35)
    return paint
@pic('a hidden danger, what nobody saw, the truth under the surface, a small part is seen and the great part not','a mountain of ice in the night sea; the picture sinks under the water line and shows how large it is below; a ship comes near',least=3.4,group='dhacdo',snd=lambda S,p,e,F:S.air(p.t0+.6,min(p.end,p.t0+3.6),db=-10.),word=('halista',14),line=('oo qarsoon',22),ship=('haa',4))
def qarsoon(B,p):
    ready(B); W,H,C=B.W,B.H,B.T; ww,hh,WL=max(1700,W+300),2900,1250; tw_=p.T('word',.55); L=p.end-p.t0+1.
    if 'ice' not in _Z:
        R=O.ice.ramp; im=np.zeros((hh,ww,3),np.float32); y=np.arange(hh,dtype=np.float32); im[:WL]=R(y[:WL]/WL,['#03030B','#08061B','#171047','#4430AE'],[0,.42,.80,1])[:,None]; q=(y[WL:]-WL)/(hh-WL); im[WL:]=R(q,['#6A55F0','#3E2FB4','#1B1366','#0A0730','#04030F'],[0,.10,.34,.68,1])[:,None]; xx=np.arange(ww,dtype=np.float32)[None]; yy=y[:,None]; g=np.exp(-((xx-560)/620)**2-((yy-WL)/170)**2); g[WL:]*=.55; im+=g[...,None]*O.vp.BG(190,92,120)*.45; b,_=O.ice.berg(); b2,o,l=O.ship.draw_ship(12); k=2.62/12; _Z['ice']=(np.clip(im,0,255).astype(np.uint8),O.vp.img(b),O.vp.img(cv2.resize(b2,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)),o[0]*k,o[1]*k)
    D,berg,shp,ox,oy_=_Z['ice']; r=R_(8); st=[(r.rand()*ww,(r.rand()**1.2)*WL*.97,r.rand()**5,r.rand()*6.28,.4+r.rand()*1.3) for _ in range(int(1300*W/1080))]; mo=[(r.rand()*ww,WL+30+r.rand()*1650,r.rand(),r.rand()*6.28,.5+r.rand()) for _ in range(260)]; BX=620 if B.tall else 960; y0,y1=((WL-1010),(WL-590)) if B.tall else ((WL-690),(WL-330))
    def paint(t):
        u=t-p.t0; k=SOFT(clamp((t-p.t0-.7)/max(1.6,min(3.2,L*.7)))); cx=mix(40,250,P(t,p.t0,L,SOFT)) if B.tall else mix(20,190,P(t,p.t0,L,SOFT)); cy=mix(y0,y1,k)+10*math.sin(u*.4); z=.90 if B.tall else .66; w_,h_=W/z,H/z; M=np.float32([[z,0,-cx*z],[0,z,-cy*z]]); a=bgra_(cv2.warpAffine(D,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)); sf,cv=canvas_(a); cv.save(); cv.scale(z,z); wy=WL-cy
        for x,y,m,ph,sp in st:
            X,Y=x-cx*.94-20,y-cy*.97
            if -4<X<w_+4 and 0<Y<wy-5: cv.drawCircle(X,Y,.8+1.7*m,fill('#EFF4FF',(.72+.28*math.sin(ph+t*sp*2.1))*(.18+.82*m)*clamp((wy-Y)/240,.10,1)))
        if wy<h_:
            cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,max(0,wy),w_,h_))
            for i in range(11): x=60+i*210-cx*.8+math.sin(t*.35+i*1.9)*26; wd=46+30*math.sin(i*2.3+1); al=.10+.06*math.sin(t*.7+i*1.3); l_=900+160*math.sin(i*3.1); cv.drawPath(poly([(x-wd*.5,wy),(x+wd*.5,wy),(x+wd*2.3-190,wy+l_),(x-wd*1.8-190,wy+l_)],True),skia.Paint(AntiAlias=True,Shader=lin((0,wy),(0,wy+l_),[('#A9C4FF',al*1.4),('#7FA4FF',al*.5),('#3B66D0',0.)]),MaskFilter=bmask(26),BlendMode=skia.BlendMode.kPlus))
            cv.restore()
        bx,by=BX-cx,WL-330-cy; cv.drawImage(berg,bx,by,skia.SamplingOptions(skia.CubicResampler.Mitchell())); [cv.drawOval(skia.Rect.MakeXYWH(bx+90-i*26,wy-9-i*5,860+i*52,18+i*10),stroke('#DCE8FF',2.2-i*.5,.42-.12*i,MaskFilter=bmask(1.6+i*1.6))) for i in range(3)]
        if str(p.o['ship']).lower() not in('maya','no',''):
            S_=2.62; X=mix(-640,-520,clamp(u/L))+BX-cx+0; cv.save(); cv.translate(X,wy+3+1.6*math.sin(t*.9))
            for i,x in enumerate((117.,152.5,187.)):
                for j in range(18): age=(j/18+t*.05+i*.13)%1; cv.drawCircle((x-3.7)*S_-age*300-age*age*80,-43*S_-age*54-12*math.sin(age*5+i),4+age*38,fill('#7F9AD8',.12*(1-age)**1.3*min(1,age*9),MaskFilter=bmask(4+age*14)))
            cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-60,-900,900,0)); cv.drawImage(shp,-ox,-oy_,skia.SamplingOptions(skia.CubicResampler.Mitchell())); cv.restore(); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-60,0,900,80)); cv.drawImage(shp,-ox,-oy_,skia.SamplingOptions(skia.CubicResampler.Mitchell()),skia.Paint(Alphaf=.42)); cv.restore(); cv.drawOval(skia.Rect.MakeXYWH(40*S_,-34*S_,175*S_,40*S_),fill('#FFB060',.17,MaskFilter=bmask(28),BlendMode=skia.BlendMode.kPlus)); cv.restore()
        pa=skia.Path(); [(pa.moveTo if i==0 else pa.lineTo)(i*10,wy+2.2*math.sin(i*.21+t*1.5)+1.5*math.sin(i*.47-t*1.1)) for i in range(int(w_/10)+2)]; cv.drawPath(pa,stroke('#E2ECFF',2.6,.75)); cv.drawPath(pa,stroke('#7FA8FF',12,.40,MaskFilter=bmask(8),BlendMode=skia.BlendMode.kPlus))
        for x,y,m,ph,sp in mo:
            X_,Y_=x-cx*(.8+.5*m)+9*math.sin(ph+t*.5),y-cy*(.9+.25*m)-t*4*sp
            if 0<X_<w_ and wy+16<Y_<h_: cv.drawCircle(X_,Y_,.9+2.0*m,fill('#CFE0FF',(.16+.34*m)*(.6+.4*math.sin(ph+t*sp))))
        cv.restore(); sf.flushAndSubmit(); S=B.sheet(); dark_foot(S.cv,B,H*.34,.85*P(t,tw_-.3,.8,SOFT)); y=H*(.825 if B.tall else .86); a1,b1=p.o['word'],p.o['line']; B.big(S,a1,W*(.5 if B.tall else .06),y,150 if B.tall else 130,t,tw_,W*(.86 if B.tall else .42),'c' if B.tall else 'l'); b1 and B.slant(S,b1,W*(.5 if B.tall else .06),y+(112 if B.tall else 96),104 if B.tall else 88,t,max(tw_+.4,p.T('line',.7)),W*(.86 if B.tall else .42),'c' if B.tall else 'l'); return over(B,S,a,.35,.35)
    return paint
@pic('inside something that is going wrong, damage, it fills up, slowly it gets worse, nobody notices','an old steamer cut open: lit cabins, boilers, cargo; on the word water comes in and fills one room after another',least=4.0,group='dhacdo',snd=lambda S,p,e,F:S.air(e.get('word',p.t0+1.4),min(p.end,e.get('word',p.t0+1.4)+3.),db=-9.),word=('biyaha',14),kicker=('dhaawaca',20))
def jarjar(B,p):
    W,H,C=B.W,B.H,B.T; yh=int(H*(.46 if B.tall else .52)); sk,se=night_sea(B,yh,'jarjar',emb=.12); t1=max(p.t0+1.0,p.T('word',.35)); L=max(2.6,p.end-t1+.4)
    def paint(t):
        a,cv=sk.draw(t); u=t-p.t0; cv.drawRect(skia.Rect.MakeLTRB(0,yh,W,H),skia.Paint(Shader=lin((0,yh),(0,H),['#2E57B0','#142C66','#081433','#030815'],[0,.22,.6,1]))); s_=(W/1080.)*(1.0 if B.tall else .80); cv.save(); cv.translate(0 if B.tall else W*.18,yh-430*s_); cv.scale(s_,s_); O.cut.cut_scene(cv,(t-t1+.1)/L if t>t1-.1 else 0.,t,P(t,t1-.7,.9),P(t,p.t0,p.end-p.t0+1.4,SOFT)); cv.restore(); r=R_(3)
        for i in range(70): x,y,m=r.rand()*W,yh+40+r.rand()*(H-yh-40),r.rand(); cv.drawCircle(x+6*math.sin(t*.5+i),(y-t*6*(.4+m)-yh)%(H-yh)+yh,.8+1.8*m,fill('#CFE0FF',.10+.25*m))
        cv.flush(); S=B.sheet(); y=H*(.735 if B.tall else .885); p.o['kicker'] and B.lab(S,p.o['kicker'],W/2 if B.tall else W*.06,y-(156 if B.tall else 128),t,max(p.t0+.3,t1-.8),34,'c' if B.tall else 'l'); B.big(S,p.o['word'],W/2 if B.tall else W*.06,y,180 if B.tall else 150,t,t1,W*.84,'c' if B.tall else 'l'); return over(B,S,np.ascontiguousarray(a),.35,.35)
    return paint
@pic('rescue, women and children first, those who were saved, who got away, solidarity','a lifeboat with women and children is let down on its ropes along the lit side of a ship, a lantern in it',least=3.4,group='dhacdo',snd=lambda S,p,e,F:S('foley-wood-slide',p.t0+.7,db=-8.),word=('haweenka',14),line=('iyo carruurta',22),kicker=('',22))
def doonyo(B,p):
    ready(B); W,H,C=B.W,B.H,B.T; BT=O.boats; t1=p.T('word',.35); L=p.end-p.t0+1.; X=W/2; e_=bez(.38,.05,.45,.95)
    def paint(t):
        a,s,cv=O.vp.surf(); cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=lin((0,0),(0,900),['#030815','#0F2350']))); r=R_(4)
        for _ in range(160): x,y,m=r.rand()*W,r.rand()*420,r.rand()**4; cv.drawCircle(x,y,.7+1.4*m,fill('#EDF3FF',.2+.6*m))
        k=e_(clamp((t-p.t0+.2)/(L+.4))); off=mix(-120,1150,k); BT.hullside(cv,off,-2.6*k,t); top=(.245,.44) if B.tall else (.30,.52); by=mix(H*top[0],H*top[1],k)+3*math.sin(t*.9); Lb=(790 if B.tall else 720); sc=Lb/430
        for x in (X-168*sc,X+168*sc):
            for q in (-7,0,7): cv.drawLine(x+q*.5,-10,x+q,by-26*sc-52,stroke('#E9CF9C',3.0,.95))
            y1=by-26*sc; cv.drawRRect(rr(x-13,y1-66,26,38,9),fill('#6B4A3A')); cv.drawRRect(rr(x-13,y1-66,26,38,9),stroke('#E9CF9C',2.2,.9)); cv.drawCircle(x,y1-47,6,fill('#E9CF9C')); cv.drawLine(x,y1-30,x,y1+6,stroke('#E9CF9C',4))
        cv.save(); cv.translate(X,by-900); cv.rotate(.14*math.sin(t*.85)); cv.translate(-X,-(by-900)); BT.lifeboat(cv,X,by,Lb,.35+.65*P(t,t1-.12,.8,SOFT),.30+.70*P(t,t1+.3,.7,SOFT),1.0,0,t); cv.restore(); s.flushAndSubmit(); S=B.sheet(); dark_foot(S.cv,B,H*(.46 if B.tall else .42),.92); y=H*(.755 if B.tall else .84); p.o['kicker'] and B.lab(S,p.o['kicker'],W/2,y-150,t,p.t0+.6,32,'c'); B.big(S,p.o['word'],W/2,y,150 if B.tall else 130,t,t1,W*.86); p.o['line'] and B.slant(S,p.o['line'],W/2,y+(124 if B.tall else 104),116 if B.tall else 92,t,p.T('line',.6),W*.86); return over(B,S,a,.35,.3)
    return paint
# ================================================================ numbers and time
@pic('how many people, the dead and the saved, one part of all, a share, statistics','a field of small lights, one for each; on the word a part of them goes out (or lights up), the number stands large above',least=3.0,group='tiro',snd=(('number','foley-stone-touch',.0,-7.),),number=('1500',9),of=('2200',9),word=('qof ayaa dhimatay',30),kicker=('',22),way=('dam',4))
def tirada(B,p):
    W,H,C=B.W,B.H,B.T; g=lambda s:float(re.sub(r'[^\d.]','',str(s)) or 0); a_,b_=g(p.o['number']),max(1.,g(p.o['of']) or g(p.o['number'])); part=clamp(a_/b_); N=int(clamp(b_,60,1500 if B.tall else 1800)); cols=30 if B.tall else 60; rows=int(math.ceil(N/cols)); gx=(W*.84)/(cols-1); gy=min(gx,H*(.40 if B.tall else .40)/max(1,rows-1)); x0=W*.08; y0=H*(.46 if B.tall else .47); r=R_(3); X=np.array([(x0+(i%cols)*gx,y0+(i//cols)*gy) for i in range(N)]); o=r.permutation(N); rk=np.empty(N); rk[o]=np.arange(N)/N; t1=p.T('number',.30); lit=str(p.o['way']).lower()!='shid'; ph=r.rand(N)*6.28
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; _stars(B,S,t,90,.36,4,.5); k=SOFT(clamp((t-t1+.1)/max(.9,min(2.0,p.end-t1-.6)))); on_=P(t,p.t0,1.0,SOFT); off=np.clip((k*(part+.04)-rk)/.04,0,1) if part>0 else np.zeros(N); br=(1-off) if lit else off; tw__=.86+.14*np.sin(t*1.7+ph)
        for lv in range(5):
            m=(np.floor(br*4.99).astype(int)==lv)
            if not m.any(): continue
            v=lv/4; pts=[skia.Point(float(x),float(y)) for x,y in X[m]]; q=skia.Paint(AntiAlias=True,StrokeWidth=float(gx*.36*(.7+.3*v)),StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(*[*(int(cmixs('#2A4A86',C.warm,v)[i:i+2],16)/255 for i in (1,3,5)),float(on_*(.55+.45*v))])); cv.drawPoints(skia.Canvas.kPoints_PointMode,pts,q)
            if v>.4: q=skia.Paint(AntiAlias=True,StrokeWidth=float(gx*.42),StrokeCap=skia.Paint.kRound_Cap,Color4f=skia.Color4f(1.,.72,.40,float(.30*v*on_))); lt.drawPoints(skia.Canvas.kPoints_PointMode,pts,q)
        y=H*(.30 if B.tall else .33); nb=str(p.o['number']); m_=re.search(r'\d[\d,. ]*',nb); s_=nb
        if m_ and k<1: v=int(round(a_*k)); s_=nb[:m_.start()]+(('{:,}'.format(v)) if ',' in m_.group(0) else str(v))+nb[m_.end():]
        z=fit(nb,BO,330 if B.tall else 300,W*.86); t>t1-.4 and cv.drawPath(tpath(s_,BO,z,W/2,y,'c'),fill(IV,P(t,t1-.4,.5))); p.o['kicker'] and B.lab(S,p.o['kicker'],W/2,y-capheight(BO,z)-46,t,p.t0+.4,34,'c'); B.slant(S,p.o['word'],W/2,y+(96 if B.tall else 84),88 if B.tall else 76,t,t1+.2,W*.86); return B.out(S,B.bg((.5,.62),1.1 if B.tall else .8,1.2),.55,.45)
    return paint
@pic('an exact time, an hour, minutes, how long it took, the clock runs','a large clock of fine lines in the starry night; its amber hands run to the time of the story',least=2.8,group='tiro',snd=lambda S,p,e,F:S('time-clock',p.t0+.6,db=-9.,cut=max(.8,min(2.8,e.get('time',p.t0+2.)-p.t0-.4))),time=('2:20',7),word=('',22),kicker=('',22))
def saacad(B,p):
    W,H,C=B.W,B.H,B.T; m=re.search(r'(\d{1,2})\D+(\d{2})',p.o['time']) or re.search(r'(\d{1,2})',p.o['time']); h1=(int(m.group(1))+(int(m.group(2))/60. if m.lastindex and m.lastindex>1 else 0)) if m else 12.; t1=max(p.t0+1.2,p.T('time',.45)); cx,cy,R=(W*.5,H*.375,W*.385) if B.tall else (W*.29,H*.50,H*.37); RO='XII I II III IV V VI VII VIII IX X XI'.split(); tx,ty=(W/2,H*.735) if B.tall else (W*.735,H*.56)
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; _stars(B,S,t,170,.95,6,.75); u=t-p.t0; e=P(t,p.t0,1.4,ENTER); cv.drawCircle(cx,cy,R*1.10,skia.Paint(Shader=rad((cx,cy),R*1.10,[('#0A1836',.75),('#0A1836',.62),('#0A1836',0.)],[0,.88,1])))
        for r,w_,a_ in ((1.,3.,.95),(.965,1.2,.55),(.80,1.2,.45),(.30,1.,.35)): cv.drawPath(trim(oval_(cx,cy,R*r,R*r),0,max(.002,e)),stroke('#C9DAFF',w_,a_))
        for i in range(60): an=i*math.pi/30; q=clamp(e*1.3-i/200.); r0=.965-(.055 if i%5==0 else .028)*q; cv.drawLine(cx+R*.965*math.sin(an),cy-R*.965*math.cos(an),cx+R*r0*math.sin(an),cy-R*r0*math.cos(an),stroke('#DCE8FF',3. if i%5==0 else 1.3,.85))
        for i,s_ in enumerate(RO): an=i*math.pi/6; cv.save(); cv.translate(cx+R*.875*math.sin(an),cy-R*.875*math.cos(an)); cv.rotate(i*30 if not 3<i<9 else i*30+180); cv.drawPath(tpath(s_,BO,R*.125,0,R*.043,'c'),fill(IV,.95*P(t,p.t0+.25+.05*i,.5))); cv.restore()
        for i in range(24): an=i*math.pi/12; cv.drawLine(cx+R*.30*math.sin(an),cy-R*.30*math.cos(an),cx+R*.78*math.sin(an),cy-R*.78*math.cos(an),stroke('#7FA4EC',.9,.14))
        v=h1-mix(2.6,0.,bez(.35,.02,.25,1.)(clamp((t-p.t0)/(t1-p.t0)))); ah,am=v*math.pi/6,(v%1)*2*math.pi
        for an,l_,w_ in ((ah,.50,15),(am,.755,10)):
            x1,y1=cx+R*l_*math.sin(an),cy-R*l_*math.cos(an); nx,ny=math.cos(an),math.sin(an); q=poly([(cx-R*.10*math.sin(an),cy+R*.10*math.cos(an)),(cx+nx*w_*.62+R*l_*.28*math.sin(an),cy+ny*w_*.62-R*l_*.28*math.cos(an)),(x1,y1),(cx-nx*w_*.62+R*l_*.28*math.sin(an),cy-ny*w_*.62-R*l_*.28*math.cos(an))],True); cv.drawPath(q,fill(C.warm)); lt.drawPath(q,fill(C.warm,.55))
        sc=(t*6)*math.pi/180*1.; cv.drawLine(cx-R*.12*math.sin(sc),cy+R*.12*math.cos(sc),cx+R*.80*math.sin(sc),cy-R*.80*math.cos(sc),stroke('#DCE8FF',2.,.7)); cv.drawCircle(cx,cy,13,fill(C.warm)); cv.drawCircle(cx,cy,5,fill('#0A1020')); lt.drawCircle(cx,cy,R*.6,skia.Paint(Shader=rad((cx,cy),R*.6,[(C.warm,.16),(C.warm,0.)])))
        p.o['kicker'] and B.lab(S,p.o['kicker'],tx,ty-(210 if B.tall else 180),t,p.t0+.6,34,'c',None,W*.42 if not B.tall else 900); B.big(S,p.o['time'],tx,ty,230 if B.tall else 220,t,t1-.25,W*(.84 if B.tall else .40)); p.o['word'] and B.slant(S,p.o['word'],tx,ty+(104 if B.tall else 96),92,t,max(t1+.2,p.T('word',.6)),W*(.84 if B.tall else .40)); return B.out(S,B.bg((cx/W,cy/H),.95 if B.tall else .62,1.1),.5,.45)
    return paint
@pic('what happened when, one event after another, the course of it, years','a line of light with the years on it; at each word a lamp goes on, the year stands large, what happened in small letters beside it',least=3.4,group='tiro',snd=(('events','click-rocker-soft',.0,-7.),),events=(['1912|markabku wuu shiraacday','1914|dagaalkii koowaad'],(44,2,4)),kicker=('',22))
def taariikho(B,p):
    W,H,C=B.W,B.H,B.T; V=[(q.split('|')+[''])[:2] for q in p.o['events']]; n=len(V); T=p.Ts('events',.08,.76)
    if B.tall: X=[W*.17]*n; Y=[H*(.235+(.50 if n>2 else .34)*i/max(1,n-1)) for i in range(n)]
    else: X=[W*(.13+.74*i/max(1,n-1)) if n>1 else W*.5 for i in range(n)]; Y=[H*.60]*n
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; _stars(B,S,t,150,.9,7,.6); u=t-p.t0; m=interp(t,[p.t0]+T,[0.]+[ (i+.0)/max(1,n-1) if n>1 else 1. for i in range(n)]); A,Z=(X[0],Y[0]),(X[-1],Y[-1]); cv.save(); lt.save(); [c.translate(0,-u*5) if B.tall else c.translate(-u*6,0) for c in (cv,lt)]; a0=(A[0],-60) if B.tall else (-60,A[1]); z0=(Z[0],H+60) if B.tall else (W+60,Z[1]); cv.drawLine(*a0,*z0,stroke('#5E86D0',2.,.45)); hx,hy=mix(A[0],Z[0],m),mix(A[1],Z[1],m); cv.drawLine(*a0,hx,hy,stroke(C.warm,4.,.95)); lt.drawLine(*a0,hx,hy,stroke(C.warm,6.,.38)); lt.drawCircle(hx,hy,9,fill('#FFF0D6',.9))
        for i,((yr,ev),x,y,t_) in enumerate(zip(V,X,Y,T)):
            e=P(t,t_-.12,.6,ENTER); cv.drawCircle(x,y,15,fill('#0A1836')); cv.drawCircle(x,y,15,stroke(cmixs('#5E86D0',C.warm,e),3.4)); e>0 and (cv.drawCircle(x,y,8*e,fill(C.warm)),lt.drawCircle(x,y,64,skia.Paint(Shader=rad((x,y),64,[(C.warm,.62*e),(C.warm,0.)]))))
            if B.tall: B.big(S,yr,x+74,y+44,140 if n<4 else 118,t,t_-.05,W*.66,'l'); ev and wraps(S,ev,CAP2,46,x+78,y+112 if n<4 else y+100,W*.68,t,t_+.18,'l')
            else: w_=W*.74/max(1,n-1)-40 if n>1 else W*.7; w_=min(w_,560); B.big(S,yr,x,y-62,140 if n<4 else 112,t,t_-.05,w_,'c'); ev and wraps(S,ev,CAP2,40,x,y+84,w_,t,t_+.18,'c')
        cv.restore(); lt.restore(); p.o['kicker'] and B.lab(S,p.o['kicker'],W*.17+74 if B.tall else W/2,H*(.115 if B.tall else .20),t,p.t0+.3,34,'l' if B.tall else 'c'); return B.out(S,B.bg((.30 if B.tall else .5,.45),1.1 if B.tall else .8),.5,.45)
    return paint
CAP2='hanken-grotesk-500'
def interp(t,X,Y):
    for i in range(1,len(X)):
        if t<X[i]: return mix(Y[i-1],Y[i],SOFT(clamp((t-max(X[i-1],X[i]-1.1))/max(.2,min(1.1,X[i]-X[i-1])))))
    return Y[-1]
def wraps(S,txt,f,z,x,y,w,t,t0,al,col='#D6E2FA',lh=1.18):
    """a small text in as many lines as it needs, line after line out of the haze"""
    L,c=[],''
    for wd in txt.split():
        if tw((c+' '+wd).strip(),f,z)<=w: c=(c+' '+wd).strip()
        else: L.append(c); c=wd
    L=[q for q in L+[c] if q]
    for i,q in enumerate(L):
        k=P(t,t0+i*.14,.6,ENTER)
        if k>0: S.cv.drawPath(tpath(q,f,min(z,fit(q,f,z,w)),x,y+i*z*lh+(1-k)*14,al),fill(col,k))
    return len(L)
@pic('the person of the story, a witness, a hero, a lonely decision, who it was','somebody stands at the rail of a ship against the moon and the shining sea; the name in large letters',least=2.8,group='qof',snd=(('name','foley-stone-touch',.05,-9.),),name=('Cabdi',18),role=('',30),who=('nin',5))
def qof(B,p):
    W,H,C=B.W,B.H,B.T; yh=int(H*(.55 if B.tall else .62)); sk,se=night_sea(B,yh,'qof',emb=0.,wind=4.); t1=p.T('name',.35); w=str(p.o['who']).lower(); nm={'nin':'m1','oday':'m3','naag':'w1','gabadh':'w0','wiil':'k0','inan':'k1'}.get(w,'m1'); mx,my,R=(W*.60,H*.335,W*.27) if B.tall else (W*.70,H*.36,H*.24); px=W*(.52 if B.tall else .665); hgt=H*(.36 if B.tall else .56)
    def paint(t):
        u=t-p.t0; a,cv=sk.draw(t); k=P(t,p.t0,p.end-p.t0+1.4,SOFT); cv.drawCircle(mx,my,R*2.6,skia.Paint(Shader=rad((mx,my),R*2.6,[('#8FB4FF',.50),('#5F8CF0',.16),('#5F8CF0',0.)],[.36,.6,1]),BlendMode=skia.BlendMode.kPlus)); cv.drawCircle(mx,my,R,skia.Paint(AntiAlias=True,Shader=rad((mx-R*.3,my-R*.3),R*1.5,['#F6F4EA','#D8E0EE','#9FB6DC']))); r=R_(5); cv.save(); cv.clipPath(oval_(mx,my,R,R),True); [cv.drawCircle(mx+(r.rand()*2-1)*R*.8,my+(r.rand()*2-1)*R*.8,R*(.05+.16*r.rand()),fill('#8FA6CC',.10+.12*r.rand(),MaskFilter=bmask(7))) for _ in range(16)]; cv.restore(); cv.flush(); a=np.ascontiguousarray(a); a[yh:,:,:3]=se.draw(a[...,:3],t,amp=.8,drift=(0,-t*.7),tint=(38,20,10)); O.sea.fog(a,yh-120,min(H,yh+100),t,.30,(214,150,170),sp=6); S=B.sheet(); cv=S.cv; y=H*(.735 if B.tall else .80); cv.save(); z=1+.05*k; cv.translate(px,y); cv.scale(z,z); cv.translate(-px,-y); hz=hgt
        for q in (0,1): yy=y-hz*(.50-.17*q); cv.drawLine(-60,yy,W+60,yy,stroke('#060C1A',13 if q==0 else 7)); cv.drawLine(-60,yy-5,W+60,yy-5,stroke('#8FB4FF',1.8,.5))
        B.man(S,nm,px,y+4,hz,lit=.95,rimcol='#CFE0FF',side=-1); [cv.drawLine(x,y-hz*.52,x,y+20,stroke('#060C1A',11)) for x in np.arange(-20,W+60,W*.23 if B.tall else W*.13)]; cv.drawRect(skia.Rect.MakeLTRB(-60,y,W+60,H+80),skia.Paint(Shader=lin((0,y),(0,y+260),['#0A1428','#040914']))); cv.drawLine(-60,y,W+60,y,stroke('#6F92D0',2.,.6)); cv.restore(); yt=H*(.84 if B.tall else .52); al,x=('c',W/2) if B.tall else ('l',W*.07); B.big(S,p.o['name'],x,yt,170 if B.tall else 180,t,t1,W*(.86 if B.tall else .44),al); p.o['role'] and B.slant(S,p.o['role'],x,yt+(92 if B.tall else 96),74,t,t1+.35,W*(.86 if B.tall else .44),al); return over(B,S,a,.35,.35)
    return paint
# ================================================================ he is in the picture
def porthole(cv,cx,cy,R,rim,warm):
    """a ring of blue steel with rivets"""
    ring=lambda a,b:skia.Op(oval_(cx,cy,b,b),oval_(cx,cy,a,a),skia.PathOp.kDifference_PathOp); cv.drawPath(ring(R-2,R+rim+14),fill('#02050E',.8,MaskFilter=bmask(26))); sw=skia.GradientShader.MakeSweep(cx,cy,[fill(c).getColor() for c in ('#4F72B8',warm,'#8FB0EE','#1C356C','#0F2046','#3D5FA6','#CFE0FF','#6C90D6','#1C356C','#4F72B8')],[0,.07,.16,.28,.42,.55,.66,.76,.90,1]); cv.drawPath(ring(R,R+rim),skia.Paint(AntiAlias=True,Shader=sw)); cv.drawCircle(cx,cy,R+rim-1,stroke('#DCE8FF',2,.55)); cv.drawCircle(cx,cy,R+1.5,stroke('#030814',5,.9)); cv.drawCircle(cx,cy,R+6,stroke('#CFE0FF',1.6,.55))
    for i in range(12): an=i*math.pi/6+.26; x,y=cx+(R+rim*.55)*math.cos(an),cy+(R+rim*.55)*math.sin(an); cv.drawCircle(x+1.5,y+2.5,rim*.19,fill('#02050E',.7,MaskFilter=bmask(3))); cv.drawCircle(x,y,rim*.17,skia.Paint(AntiAlias=True,Shader=rad((x-2,y-3),rim*.22,['#E9F1FF','#7F9FDC','#22407E'])))
def deepwall(B,cx,cy,R,key):
    """steel plates under water with stars above the line, a glow round the window"""
    if key not in _Z:
        W,H=B.W,B.H; a=np.zeros((H,W,4),np.uint8); a[...,3]=255; sf,cv=canvas_(a); cv.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=lin((0,0),(0,H),['#030815','#0A1A3C','#1B3F86','#102A5E','#071530','#030815'],[0,.20,.40,.52,.72,1]))); g=230
        for y in range(int(cy%g)-g,H+g,g): cv.drawLine(0,y,W,y,stroke('#7FA4EC',1.6,.18)); [cv.drawCircle(x,y+12,2.2,fill('#8FB2F2',.22)) for x in range(8,W,20)]
        for x in range(int(cx%310)-155,W+310,310): cv.drawLine(x,0,x,H,stroke('#7FA4EC',1.4,.12)); [cv.drawCircle(x+12,y,2.2,fill('#8FB2F2',.18)) for y in range(10,H,20)]
        cv.drawCircle(cx,cy,R*2.1,skia.Paint(Shader=rad((cx,cy),R*2.1,[('#5F8CF0',.50),('#3B66D0',.16),('#3B66D0',0.)],[.42,.66,1]),BlendMode=skia.BlendMode.kPlus)); sf.flushAndSubmit(); _Z[key]=a[...,:3].copy()
    return _Z[key]
@pic('the speaker says something himself: what he found, a question to those who watch, who he is','he goes on speaking in a round window of steel in the side of a ship at night, large words below',him=True,least=2.4,group='isaga',snd=(('word','foley-stone-touch',.0,-9.),),word=('',18),line=('',26))
def isaga(B,p):
    ready(B); W,H,C=B.W,B.H,B.T; cx,cy,R=(W/2,H*.385,W*.36) if B.tall else (W*(.5 if not p.o['word'] else .30),H*.485,H*.335); im=deepwall(B,cx,cy,R,('wall',cx)); t1=p.T('word',.35)
    def paint(t):
        S=B.sheet(); cv=S.cv; k=P(t,p.t0,p.end-p.t0+1.4,SOFT); r=R_(3); [cv.drawCircle(r.rand()*W+8*math.sin(t*.5+i),(r.rand()*H-t*9*(.4+r.rand()))%H,.8+1.9*r.rand(),fill('#CFE0FF',.12+.22*r.rand())) for i in range(60)]; z=1+.035*k; cv.save(); cv.translate(cx,cy); cv.scale(z,z); cv.translate(-cx,-cy); B.him(S,t,cx,cy,R,1.20); porthole(cv,cx,cy,R,R*.17,C.warm); cv.restore(); wd,ln=p.o['word'],p.o['line']; tx,ty,al,mw=(W/2,H*.755,'c',W*.86) if B.tall else (W*.57,H*.52,'l',W*.38); wd and B.big(S,wd,tx,ty,170,t,t1,mw,al); ln and B.slant(S,ln,tx,ty+(108 if wd else 0),98,t,p.T('line',.55),mw,al); return over(B,S,im,.4,.4)
    return paint
@pic('call to action: follow, share, write to us, watch the next part','he speaks in the round window; lines of light with the words run out beside or below it on their words',him=True,least=2.6,group='isaga',snd=(('lines','click-rocker-soft',.0,-6.),),lines=(['raac','la wadaag'],(18,1,3)),kicker=('',22))
def raac(B,p):
    ready(B); W,H,C=B.W,B.H,B.T; V=p.o['lines']; n=len(V); T=p.Ts('lines',.25,.8); cx,cy,R=(W/2,H*.325,W*.31) if B.tall else (W*.29,H*.49,H*.32); im=deepwall(B,cx,cy,R,('wall',cx)); Y=[H*(.66+(.105)*i) for i in range(n)] if B.tall else [H*(.52+(i-(n-1)/2)*.19) for i in range(n)]
    def paint(t):
        S=B.sheet(); cv,lt=S.cv,S.lt; k=P(t,p.t0,p.end-p.t0+1.4,SOFT); r=R_(3); [cv.drawCircle(r.rand()*W+8*math.sin(t*.5+i),(r.rand()*H-t*9*(.4+r.rand()))%H,.8+1.9*r.rand(),fill('#CFE0FF',.12+.22*r.rand())) for i in range(60)]; z=1+.03*k; cv.save(); cv.translate(cx,cy); cv.scale(z,z); cv.translate(-cx,-cy); B.him(S,t,cx,cy,R,1.20); porthole(cv,cx,cy,R,R*.17,C.warm); cv.restore(); x=W*.12 if B.tall else W*.56
        for q,t_,y in zip(V,T,Y): e=P(t,t_-.1,.9,ENTER); x1=x+W*(.76 if B.tall else .37)*e; e>0 and (cv.drawLine(x,y+30,x1,y+30,stroke(C.warm,3.4,.95)),lt.drawLine(x,y+30,x1,y+30,stroke(C.warm,5,.35)),lt.drawCircle(x1,y+30,8,fill('#FFF0D6',.8*(1-P(t,t_+.8,.5)))),cv.drawCircle(x,y+30,9,fill(C.warm))); B.big(S,q,x,y,120 if B.tall else 116,t,t_,W*(.76 if B.tall else .37),'l')
        p.o['kicker'] and B.lab(S,p.o['kicker'],x+3,Y[0]-150,t,p.t0+.4,32,'l'); return over(B,S,im,.45,.4)
    return paint
def test(F,L):
    for p in L:
        if p.n=='khariidad': [spot(x) for x in p.o['places']]
        if p.n=='dunida': [spot(x) for x in p.o['places']]
SK.more='"who" (qof): nin, oday, naag, gabadh, wiil. "events" (taariikho): "1960|xorriyadda" = year | what happened. "way" (tirada): dam = that part goes out, shid = that part lights up. "ship": markab, doon or maya in badda; haa or maya in tigidh and qarsoon.'
