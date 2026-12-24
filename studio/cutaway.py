"""The world cut open and seen from the side: sky, the line of the water, the deep below it, the ground with its layers. Drawn, not built: every picture is a painting in layers that moves.
B=Deep(W,H,wl,hour) hour 0 night … 1 first light … 2 sunrise … 3 morning; a=B.back(t) (float b,g,r 0..255); wet(a,sheet,…) lays things under water; B.front(a,t) = line of the water, rays, dust. y down, pixels of the film."""
from .draw import *
HOURS=[dict(sky=((0,'#02040C'),(.40,'#071030'),(.74,'#12305F'),(.92,'#2F66A0'),(1.,'#7FB2D8')),sea=((0,'#3C82BC'),(.05,'#1C5490'),(.18,'#0E3263'),(.42,'#071B3C'),(.75,'#030B1C'),(1.,'#02060F')),stars=1.,cloud=('#0A1836','#3E6FA6'),line='#CFE8FF',ray='#7FB8F0',rk=.30,glow=('#8EC4F0',.72,.30)),
 dict(sky=((0,'#07122C'),(.34,'#123252'),(.60,'#3C6A7E'),(.80,'#C99B7C'),(.93,'#F6BE8A'),(1.,'#FFE0AE')),sea=((0,'#6FB3B4'),(.05,'#2C7F96'),(.18,'#14506F'),(.42,'#0A2C4A'),(.75,'#051628'),(1.,'#030B16')),stars=.35,cloud=('#1D3A55','#FFB98A'),line='#FFE9C8',ray='#FFD9A0',rk=.34,glow=('#FFC48A',.30,.42)),
 dict(sky=((0,'#1C4F74'),(.30,'#4E8FA6'),(.58,'#BCC9B6'),(.80,'#F7D3A0'),(1.,'#FFF1CC')),sea=((0,'#86D8CC'),(.05,'#38A6AC'),(.18,'#177086'),(.42,'#0B4260'),(.75,'#06233A'),(1.,'#041422')),stars=0.,cloud=('#7E9AA0','#FFE3B4'),line='#FFFBEA',ray='#FFF0C4',rk=.46,glow=('#FFE2A8',.55,.50)),
 dict(sky=((0,'#1E74B4'),(.38,'#55AAD6'),(.72,'#A9DCEA'),(1.,'#F3FBF2')),sea=((0,'#9CF0E6'),(.05,'#43C2C6'),(.18,'#1A8FAC'),(.42,'#0E5C86'),(.75,'#083556'),(1.,'#052034')),stars=0.,cloud=('#A9CBDC','#FFFFFF'),line='#FFFFFF',ray='#E8FFF6',rk=.50,glow=('#FFFFFF',.40,.45))]
def ramp(v,st):
    p=[q[0] for q in st]; c=[bgr(q[1]) for q in st]; return np.stack([np.interp(v,p,[q[i] for q in c]) for i in range(3)],-1).astype(np.float32)
class Deep:
    def __init__(s,W,H,wl,hour=0,seed=3,deep=1500.,sun=.62,clouds=1.,floor=None):
        s.W,s.H,s.wl,s.h=W,H,wl,HOURS[hour]; s.deep=deep; s.seed=seed; s.sx=sun*W; y=np.arange(H,dtype=np.float32); r=np.random.RandomState(seed); P=s.h
        sky=ramp(np.clip(y/max(1,wl),0,1),P['sky'])[:,None].repeat(W,1); X=np.arange(W,dtype=np.float32)[None]; Y=y[:,None]
        gc,gk,gr=P['glow']; d=np.hypot((X-s.sx)/(W*.62),(Y-wl)/(wl*gr*1.25+60)); sky+=(bgr(gc)*.62*np.exp(-d*d*1.6)[...,None]*gk)*(1-sky/255*.55)
        if clouds>0:
            n=tex.fb(512,1024,sc=5,oc=7,seed=seed+11,gain=.55,ax=2.6,ay=.9); n2=tex.fb(512,1024,sc=9,oc=6,seed=seed+12,ax=3.4,ay=.8); u=(X/W*.55*1024)%1024; v=np.clip(Y/max(1,wl),0,1.2); vv=(v**1.6)*470; f=lambda N,o:cv2.remap(N,((u+o)%1023).astype(np.float32).repeat(H,0),(vv%511).astype(np.float32).repeat(W,1),cv2.INTER_LINEAR); c=f(n,0)*.6+f(n2,300)*.4; up=cv2.GaussianBlur(np.roll(c,int(14),0),(0,0),5); a=np.clip((c-.50+.10*v)*4.6,0,1)*np.clip(v*2.2,0,1)*np.clip((1.02-v)*7,0,1)*clouds; lit=np.clip(.50+(c-up)*9.+.35*(v-.5),0,1)[...,None]; col=bgr(P['cloud'][0])*(1-lit)+bgr(P['cloud'][1])*lit; near=np.exp(-((X-s.sx)/(W*.5))**2)[...,None]; col=col*(.80+.35*near); sky=sky*(1-a[...,None]*.80)+col*a[...,None]*.80
        s.sky=sky; s.st=None
        if P['stars']>0:
            k=int(620*P['stars']); s.st=np.c_[r.rand(k)*W,r.rand(k)**1.25*wl*.93,.5+1.3*r.rand(k)**4,(.25+.75*r.rand(k)**2)*P['stars'],r.rand(k)*6.28,.6+1.6*r.rand(k)]
        # water: the deep, and the under side of the surface that runs away to the horizon
        z=np.clip((y-wl)/deep,0,1); s.sea=ramp(z,P['sea'])[:,None].repeat(W,1); dn=np.hypot((X-s.sx)/(W*.75),(Y-wl)/(deep*.42)); s.sea+=(bgr(P['ray'])*.20*np.exp(-dn*dn*1.3)[...,None])*(Y>=wl)[...,None]; big=cv2.resize(tex.fb(256,sc=3,oc=4,seed=seed+3),(W,H),interpolation=cv2.INTER_CUBIC); s.sea*=(.93+.14*big)[...,None]
        s.N=tex.fb(1024,sc=16,oc=5,seed=seed+4,ax=1.,ay=1.); s.R=tex.fb(1024,64,sc=26,oc=4,seed=seed+5)[:,0]; yy=np.maximum(Y-wl,1.); s.pd=(150./yy).repeat(W,1); s.pu=((X-W*.5)/yy)*.55; s.ce=np.exp(-(yy/115.)**1.2)*(Y>wl)
        s.RY,s.RX=np.mgrid[0:H//2,0:W//2].astype(np.float32); src=(s.sx,wl-560.); s.an=np.arctan2(s.RX*2-src[0],s.RY*2-src[1]).astype(np.float32); s.fa=(np.clip((s.RY*2-wl)/26.,0,1)*np.exp(-np.maximum(s.RY*2-wl,0)/(deep*.46))).astype(np.float32); k=230; s.du=np.c_[r.rand(k)*W,wl+r.rand(k)*(H-wl),.7+2.2*r.rand(k)**3,.15+.6*r.rand(k),r.rand(k)*6.28,r.rand(k)]
    def line(s,t,x=None):
        """height of the water at every column"""
        x=np.arange(s.W,dtype=np.float32) if x is None else np.asarray(x,np.float32); return s.wl+4.6*np.sin(x*.0131+t*.9)+2.6*np.sin(x*.0302-t*1.25+1)+1.3*np.sin(x*.071+t*1.9+2)
    def back(s,t):
        a=s.sky.copy()
        if s.st is not None:
            q=s.st; tw_=.62+.38*np.sin(t*q[:,5]+q[:,4])
            for (x,y,r_,b,_,_),k in zip(q,tw_): a_=b*k; X,Y=int(x),int(y); R=2 if r_<1.2 else 4; y0,y1,x0,x1=max(0,Y-R),min(s.H,Y+R+1),max(0,X-R),min(s.W,X+R+1); g=np.exp(-((np.arange(x0,x1)[None]-x)**2+(np.arange(y0,y1)[:,None]-y)**2)/(r_*r_*.55)); a[y0:y1,x0:x1]+=g[...,None]*a_*np.float32([255,244,232])
        L=s.line(t); Y=np.arange(s.H,dtype=np.float32)[:,None]; m=np.clip(Y-L[None]+.5,0,1)[...,None]; sea=s.sea.copy(); f=lambda k,ox,oy:cv2.remap(s.N,((s.pu*k*60+ox)%1024).astype(np.float32),((s.pd*k*90+oy)%1024).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); n=f(1.,t*9,t*26)*.55+f(2.3,-t*14,t*31+200)*.45; w=np.clip((n-.50)*5.2,-1,1); sea+=(w*s.ce)[...,None]*bgr(s.h['line'])*.30; return a*(1-m)+sea*m
    def rays(s,a,t,k=1.):
        """light that falls into the water, over everything that lies there"""
        u=(s.an*400.+512.); f=lambda sc,v:np.interp((u*sc+v*t)%1024,np.arange(1024),s.R).astype(np.float32); r=np.clip(f(1.,7.)*.55+f(2.7,-11.)*.45-.44,0,1)*3.2; g=cv2.resize(cv2.GaussianBlur(r*s.fa,(0,0),1.6),(s.W,s.H),interpolation=cv2.INTER_LINEAR)[...,None]*s.h['rk']*k; a+=bgr(s.h['ray'])*g*(1-np.clip(a/255,0,1)*.6); return a
    def front(s,a,t,rays=1.,dust=1.,line=1.):
        if rays>0: a=s.rays(a,t,rays)
        q=s.du; x=(q[:,0]+9*np.sin(t*.31+q[:,4])+t*5*(q[:,5]-.4))%s.W; y=s.wl+(q[:,1]-s.wl-t*4*q[:,5]+6*np.sin(t*.5+q[:,4]*2))%(s.H-s.wl); c=bgr(s.h['line'])
        for X,Y,r_,b in zip(x,y,q[:,2],q[:,3]):
            R=int(r_*2.2+1); x0,x1,y0,y1=max(0,int(X)-R),min(s.W,int(X)+R+1),max(0,int(Y)-R),min(s.H,int(Y)+R+1)
            if x1>x0 and y1>y0: a[y0:y1,x0:x1]+=np.exp(-((np.arange(x0,x1)[None]-X)**2+(np.arange(y0,y1)[:,None]-Y)**2)/(r_*r_))[...,None]*b*.42*dust*c
        L=s.line(t)[None]; y0,y1=int(s.wl-40),int(min(s.H,s.wl+90)); Y=np.arange(y0,y1,dtype=np.float32)[:,None]; d=Y-L; X=np.arange(s.W,dtype=np.float32)[None]; g=np.exp(-((X-s.sx)/(s.W*.42))**2); br=(.62+.55*g)*line; e=(np.exp(-(d/1.5)**2)*1.05+np.exp(-(np.abs(d)/7.))*.34+np.exp(-np.maximum(d,0)/26.)*(d>0)*.16)*br; a[y0:y1]+=e[...,None]*c; return a
def wet(a,S,B,t,tint=1.,fog=900.,shift=7.):
    """lay a painted sheet on the picture: what is under the water takes its colour the deeper it lies. The air part stays as it is"""
    S.sa.flushAndSubmit(); S.sb.flushAndSubmit(); L=B.line(t); Y=np.arange(B.H,dtype=np.float32)[:,None]; m=np.clip(Y-L[None]+.5,0,1); al=S.a[...,3:4].astype(np.float32)/255; o=S.a[...,:3].astype(np.float32); k=(m*(1-np.exp(-np.maximum(Y-L[None],0)/fog))*.86+m*.16)*tint; k=np.clip(k,0,1)[...,None]; mul=bgr(B.h['sea'][1][1])/np.maximum(bgr(B.h['sea'][1][1]).max(),1); o2=o*(.42+.75*mul)*(1-k)+B.sea*al*k; o=o*(1-m[...,None])+o2*m[...,None]; return a*(1-al)+o
def lamp(a,S,near=.55,wide=.55,gain=1.15):
    """what shines on a sheet, with its glow, added to the picture"""
    W,H=S.W,S.H; S.sb.flushAndSubmit(); L=S.b[...,:3]; q=cv2.resize(L,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); g=cv2.GaussianBlur(q,(0,0),2.4)*near+cv2.GaussianBlur(q,(0,0),8.)*near*.8; r=cv2.resize(q,(W//16,H//16),interpolation=cv2.INTER_AREA); g+=cv2.resize(cv2.GaussianBlur(r,(0,0),7.)*wide+cv2.GaussianBlur(r,(0,0),18.)*wide*.7,(W//4,H//4),interpolation=cv2.INTER_CUBIC); return a+cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)+L*gain
# ---------------------------------------------------------------- drawn matter
def shade2(c,k): return cmix(c,'#FFFFFF',k) if k>0 else cmix(c,'#000000',-k)
def lumps(cv,lt,pts,cols,seed=1,lit=(-.45,-.8),shine=.55,line='#2A1206'):
    """pieces of resin seen from the side: every one with its own light. pts=[(x,y,size)] from the back to the front"""
    r=np.random.RandomState(seed)
    for x,y,s_ in pts:
        n=5+r.randint(3); a0=r.rand()*6.28; q=[(x+s_*(.74+.34*r.rand())*math.cos(a0+i*2*math.pi/n),y+s_*(.66+.30*r.rand())*math.sin(a0+i*2*math.pi/n)) for i in range(n)]; p=spline(q,True,.42); c=cols[r.randint(len(cols))]; cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=rad((x+lit[0]*s_*.55,y+lit[1]*s_*.45),s_*1.75,[shade2(c,.42),c,shade2(c,-.52)],[0,.42,1.]))); cv.drawPath(p,stroke(line,max(.8,s_*.05),.55)); cv.drawPath(spline([(x+lit[0]*s_*.62-s_*.16,y+lit[1]*s_*.42+s_*.10),(x+lit[0]*s_*.50,y+lit[1]*s_*.56),(x+lit[0]*s_*.18,y+lit[1]*s_*.60)]),stroke('#FFFFFF',s_*.11,shine)); lt is not None and lt.drawCircle(x+lit[0]*s_*.4,y+lit[1]*s_*.4,s_*.14,fill(c,.35))
def mound(x,y,w,h,s_,seed=1,dens=1.):
    """places for a heap: its foot in the middle at x,y; w wide, h high"""
    r=np.random.RandomState(seed); o=[]; rows=max(2,int(h/(s_*.92))+1)
    for j in range(rows):
        k=j/max(1,rows-1); ww=w*.5*math.sqrt(max(0,1-k**1.7)); n=max(1,int(2*ww/(s_*1.12)*dens))
        for i in range(n): o.append((x+(-ww+2*ww*(i+.5)/n)+r.randn()*s_*.16,y-k*(h-s_*.6)-s_*.25+r.randn()*s_*.12,s_*(.72+.5*r.rand())))
    return o
def sack2(cv,x,y,w,h,col='#C9A56E',seed=1,open_=True,tie='#6B3A1E',light=(-1,-.4)):
    """a sack of coarse cloth standing at x,y (middle of the foot). -> the opening (x0,x1,y)"""
    r=np.random.RandomState(seed); a=w/2; t=h*(.0 if open_ else .0); p=skia.Path(); p.moveTo(x-a*.80,y); p.cubicTo(x-a*1.18,y-h*.20,x-a*1.10,y-h*.70,x-a*.80,y-h*.94); p.lineTo(x+a*.80,y-h*.94); p.cubicTo(x+a*1.12,y-h*.68,x+a*1.16,y-h*.22,x+a*.80,y); p.close()
    cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((x-a*1.1,y-h*.6),(x+a*1.1,y-h*.3),[shade2(col,.18),col,shade2(col,-.55)],[0,.40,1.]))); cv.save(); cv.clipPath(p,True)
    for i in range(int(w/3.2)): u=x-a*1.2+i*3.2; cv.drawLine(u,y-h,u+math.sin(i)*2,y,stroke('#3A220E',.7,.20))
    for i in range(int(h/3.4)): v=y-i*3.4; cv.drawLine(x-a*1.2,v,x+a*1.2,v+math.sin(i*1.3)*1.5,stroke('#FFE9C0',.6,.13))
    for i in range(5): u=x+a*(-.7+1.4*r.rand()); cv.drawPath(spline([(u,y-h*.92),(u+a*.10*r.randn(),y-h*.55),(u+a*.16*r.randn(),y-h*.12)]),stroke('#2A1608',2.2,.28,MaskFilter=bmask(1.4)))
    cv.drawRect(skia.Rect.MakeLTRB(x-a*1.2,y-h*.16,x+a*1.2,y),skia.Paint(Shader=lin((0,y-h*.16),(0,y),[('#000000',0.),('#000000',.42)]))); cv.restore()
    if open_:
        q=skia.Path(); q.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x-a*.92,y-h*1.04,x+a*.92,y-h*.86),h*.09,h*.09)); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((x-a,0),(x+a,0),[shade2(col,.34),shade2(col,.08),shade2(col,-.42)],[0,.45,1.]))); cv.drawPath(q,stroke('#3A220E',1.2,.45))
    else:
        q=spline([(x-a*.80,y-h*.94),(x-a*.22,y-h*1.02),(x-a*.42,y-h*1.22),(x,y-h*1.16),(x+a*.40,y-h*1.24),(x+a*.22,y-h*1.02),(x+a*.80,y-h*.94)],True); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((x-a,0),(x+a,0),[shade2(col,.2),shade2(col,-.4)]))); cv.drawLine(x-a*.26,y-h*1.02,x+a*.26,y-h*1.02,stroke(tie,h*.055))
    return x-a*.86,x+a*.86,y-h*.98
def basket2(cv,x,y,w,h,col='#C08A4A',band='#8E2F22',seed=1):
    """a woven basket standing at x,y, wider at the top -> opening"""
    a=w/2; p=skia.Path(); p.moveTo(x-a*.72,y); p.cubicTo(x-a*.90,y-h*.35,x-a*.98,y-h*.7,x-a,y-h); p.lineTo(x+a,y-h); p.cubicTo(x+a*.98,y-h*.7,x+a*.90,y-h*.35,x+a*.72,y); p.close(); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((x-a,0),(x+a,0),[shade2(col,.22),col,shade2(col,-.58)],[0,.38,1.]))); cv.save(); cv.clipPath(p,True); n=max(4,int(h/7.))
    for j in range(n):
        v=y-h+(j+.5)*h/n; m_=int(w/8.)+1
        for i in range(m_+1): u=x-a+(i+(.5 if j%2 else 0))*w/m_; b=band if (j in (2,n-3)) and i%2==0 else None; b and cv.drawOval(skia.Rect.MakeLTRB(u-4.6,v-h/n*.52,u+4.6,v+h/n*.52),fill(b,.85)); cv.drawArc(skia.Rect.MakeLTRB(u-4.6,v-h/n*.55,u+4.6,v+h/n*.55),200,140,False,stroke('#FFE4B0',.9,.30)); cv.drawArc(skia.Rect.MakeLTRB(u-4.6,v-h/n*.55,u+4.6,v+h/n*.55),20,140,False,stroke('#2A1406',1.1,.50))
    cv.restore(); cv.drawPath(p,stroke('#2A1406',1.2,.5)); r_=rr(x-a*1.03,y-h*1.05,w*1.03,h*.13,h*.06); cv.drawRRect(r_,skia.Paint(AntiAlias=True,Shader=lin((x-a,0),(x+a,0),[shade2(col,.45),shade2(col,.12),shade2(col,-.4)],[0,.4,1.]))); return x-a*.94,x+a*.94,y-h
def jar2(cv,x,y,w,h,col='#A8593A',seed=1,ring=True):
    """a clay jar standing at x,y"""
    a=w/2; L=[(.42,0),(.62,-.05),(.90,-.26),(1.,-.46),(.92,-.66),(.62,-.80),(.36,-.86),(.32,-.93),(.46,-1.)]; p=spline([(x-a*u,y+h*v) for u,v in L],False); q=skia.Path(p); q.lineTo(x+a*L[-1][0],y+h*L[-1][1]); [None]; b=[(x+a*u,y+h*v) for u,v in L[::-1]]; q.addPath(spline(b,False),skia.Path.kExtend_AddPathMode); q.close(); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((x-a,0),(x+a,0),[shade2(col,.30),col,shade2(col,-.62)],[0,.36,1.]))); cv.save(); cv.clipPath(q,True)
    for i in range(9): v=y-h*(.10+.09*i); cv.drawPath(spline([(x-a,v-4),(x,v+3),(x+a,v-4)]),stroke('#2A0E06',1.,.16))
    ring and [cv.drawPath(spline([(x-a,y-h*v-4),(x,y-h*v+4),(x+a,y-h*v-4)]),stroke('#F1D9A8',2.,.55)) for v in (.60,.66)]; cv.restore(); cv.drawPath(q,stroke('#240C05',1.2,.55)); cv.drawPath(spline([(x-a*.62,y-h*.30),(x-a*.70,y-h*.46),(x-a*.58,y-h*.62)]),stroke('#FFFFFF',a*.10,.22,MaskFilter=bmask(1.6)))
def lantern2(cv,lt,x,y,k,on_=1.,t=0.):
    """a brass lantern hanging from x,y; k = its height"""
    a=k*.26; cv.drawLine(x,y,x,y+k*.22,stroke('#1A120A',k*.03)); fl=on_*(1+.07*math.sin(t*7.1+x)*math.sin(t*3.3)); cv.drawRRect(rr(x-a*.86,y+k*.36,a*1.72,k*.50,k*.05),fill('#FFD98E',.92)); lt.drawRRect(rr(x-a*.80,y+k*.38,a*1.60,k*.46,k*.05),fill('#FFB04A',.80*fl)); lt.drawOval(skia.Rect.MakeLTRB(x-k*.045,y+k*.46,x+k*.045,y+k*.74),fill('#FFF3D0',fl)); br=skia.Paint(AntiAlias=True,Shader=lin((x-a*1.2,0),(x+a*1.2,0),['#5A3A14','#F2C669','#A87428','#3E260C'],[0,.32,.62,1.]))
    cv.drawPath(poly([(x-a*.5,y+k*.20),(x+a*.5,y+k*.20),(x+a*1.12,y+k*.36),(x-a*1.12,y+k*.36)],True),br); cv.drawRect(skia.Rect.MakeLTRB(x-a*1.12,y+k*.86,x+a*1.12,y+k*.97),br); [cv.drawRect(skia.Rect.MakeLTRB(u-k*.016,y+k*.36,u+k*.016,y+k*.86),br) for u in (x-a*.86,x-a*.28,x+a*.28,x+a*.86)]; cv.drawCircle(x,y+k*.165,k*.045,stroke('#C9963E',k*.028))
# ---------------------------------------------------------------- living things from the side, as pictures
def side(parts,box,q,sun=((.70,.66,.30),'#FFE0B0',1.05),fill_=('#6FA4BC','#8A5A34',.62),rim=('#FFF0D2',1.25),ss=3,extra=()):
    """bodies (mesh, colour, matrix) seen exactly from the side -> picture b,g,r,a (premultiplied, 8 bit). box=(x0,x1,y0,y1) metres, q pixels per metre"""
    from .lume import Lume,solid,pure,screen; from .world import Eye
    W,H=int(round((box[1]-box[0])*q)),int(round((box[3]-box[2])*q)); L=Lume(W,H); L.sun(sun[0],sun[1],sun[2],wrap=.25); L.sky=pure(fill_[0],fill_[2]); L.gnd=pure(fill_[1],fill_[2]*.55); L.rimc=pure(rim[0],rim[1]); L.rimd=(.5,.6,-.6)
    for m,c,M in parts: b=L.add(m,solid(c,rim=.9,rimp=2.6,spec=.05) if isinstance(c,str) else c); b['M']=b['M'] if M is None else M
    D=400.; e=Eye(((box[0]+box[1])/2,(box[2]+box[3])/2,D),((box[0]+box[1])/2,(box[2]+box[3])/2,0),2*math.degrees(math.atan(H/2/(q*D)))); a,_=L.draw(e,ss=ss,depth=False); al=np.clip(a[...,3:4],0,1); c=screen(np.dstack([a[...,:3]/np.maximum(al,1e-3)])); o=np.dstack([(c*al+.5).astype(np.uint8),(al[...,0]*255+.5).astype(np.uint8)]); return np.ascontiguousarray(o)
def stamp(cv,im,x,y,k=1.,flip=False,al=1.,rot=0.):
    """lay a picture down: x,y = the middle of its foot"""
    h,w=im.shape[:2]; cv.save(); cv.translate(x,y); rot and cv.rotate(rot); cv.scale(-k if flip else k,k); cv.drawImage(img(im),-w/2,-h,LIN_S if 'LIN_S' in globals() else skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear),skia.Paint(Alphaf=float(al))); cv.restore()
# ---------------------------------------------------------------- a trading dhow cut across
SECT=[(.0,-2.30),(.20,-2.26),(.42,-2.10),(1.25,-1.80),(2.30,-1.16),(3.02,-.20),(3.36,.82),(3.43,1.72),(3.32,2.52),(3.22,3.08)]
def sect(side_=1.,ins=0.,n=160,top=1.):
    """half of the section from the keel up: points in metres, ins = how far inside"""
    p=np.array(SECT); from scipy.interpolate import CubicSpline; u=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; f=CubicSpline(u,p); q=f(np.linspace(0,u[-1]*top,n)); d=np.gradient(q,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); nrm=np.c_[-d[:,1],d[:,0]]; q=q+nrm*ins; q[:,0]=np.maximum(q[:,0],0.); return q*(side_,1)
def sail_piece(cv,pts,seams,light,cols=('#FFF3D6','#F2D3A0','#B98652'),n=9):
    """a piece of a wide sail with the light behind it: outline points, seams=[(x0,y0,x1,y1,bend)…]"""
    p=spline(pts,True,.5); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=rad(light,620,list(cols),[0,.55,1.]))); cv.save(); cv.clipPath(p,True)
    for i,(x0,y0,x1,y1,b) in enumerate(seams):
        q=spline([(x0,y0),((x0+x1)/2+b,(y0+y1)/2),(x1,y1)]); cv.drawPath(q,stroke('#7A4A20',26.,.10,MaskFilter=bmask(11))); cv.drawPath(q,stroke('#6A3E1A',1.6,.42)); q2=skia.Path(q); q2.offset(5,0); cv.drawPath(q2,stroke('#6A3E1A',.9,.30)); q2.offset(9,0); cv.drawPath(q2,stroke('#FFFFFF',9.,.14,MaskFilter=bmask(5)))
    cv.restore(); cv.drawPath(p,stroke('#6A3E1A',3.,.55)); return p
def dhow_section(S,cx,wl,k,t,warm=1.,ruby=1.,seed=3):
    """the hull cut across, two rooms full of goods, the deck. draws on S.cv (matter) and S.lt (light)"""
    cv,lt=S.cv,S.lt; X=lambda x:cx+x*k; Y=lambda y:wl-y*k; P_=lambda q:[(X(a),Y(b)) for a,b in q]; r=np.random.RandomState(seed); deck=1.42
    inn=np.vstack([sect(-1,.30)[::-1],sect(1,.30)]); inn=inn[inn[:,1]<deck+.02]; room=poly(P_(inn),True)
    # the rooms: boards far behind, light from the lanterns
    cv.save(); cv.clipPath(room,True); cv.drawRect(skia.Rect.MakeLTRB(X(-3.6),Y(deck),X(3.6),Y(-2.4)),fill('#120805'))
    for sg,c0,c1,c2,al in ((-1,'#FFB55C','#8A4716','#241006',warm),(1,'#FF8A54','#7E2614','#200806',ruby)):
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(min(X(0),X(sg*3.6)),Y(deck),max(X(0),X(sg*3.6)),Y(-2.4))); cv.drawRect(skia.Rect.MakeLTRB(X(-3.6),Y(deck),X(3.6),Y(-2.4)),skia.Paint(Shader=rad((X(sg*1.42),Y(.62)),k*2.5,[(c0,.95*al),(c1,.95*al),(c2,1.)],[0,.34,1.]))); cv.restore()
    for i in range(18): y=deck-.06-i*.21; cv.drawLine(X(-3.5),Y(y),X(3.5),Y(y),stroke('#1C0B04',2.2,.50)); cv.drawLine(X(-3.5),Y(y)+2,X(3.5),Y(y)+2,stroke('#FFC27A',.9,.13))
    for x in (-2.55,-1.75,-.95,.95,1.75,2.55): cv.drawRect(skia.Rect.MakeLTRB(X(x)-.075*k,Y(deck),X(x)+.075*k,Y(-2.3)),skia.Paint(Shader=lin((X(x)-.075*k,0),(X(x)+.075*k,0),[('#2A1206',.85),('#A8622A',.55),('#1C0B04',.85)]))); cv.drawRect(skia.Rect.MakeLTRB(X(x)+.075*k,Y(deck),X(x)+.13*k,Y(-2.3)),fill('#0C0402',.35))
    cv.restore()
    G=('#F6C877','#E9A94A','#FFDF9E','#D98C2E','#FBE7BC'); M=('#A23A1E','#C2552C','#7A2413','#D0703E','#5E170C'); sh=-.13
    # what lies on the floor of the hold and on the shelf
    def left():
        for x,w,h,s_ in ((-2.02,.62,.70,3),(-1.42,.66,.78,4)): sack2(cv,X(x),Y(-1.42 if x<-1.8 else -1.72),w*k,h*k,'#BE9A62',s_,False)
        a,b,y=sack2(cv,X(-.72),Y(-1.86),.74*k,.86*k,'#C9A56E',5); lumps(cv,lt,mound((a+b)/2,y+6,(b-a),.36*k,.105*k,7),G,8)
        for x,w,h,s_ in ((-2.36,.92,.52,1),(-1.24,1.10,.60,2)): a,b,y=basket2(cv,X(x),Y(sh),w*k,h*k); lumps(cv,lt,mound((a+b)/2,y+7,(b-a),(.40 if s_==2 else .32)*k,.115*k,s_),G,s_+20)
        a,b,y=sack2(cv,X(-.42),Y(sh),.46*k,.62*k,'#CDAA74',9); lumps(cv,lt,mound((a+b)/2,y+5,(b-a),.24*k,.09*k,12),G,31)
    def right():
        for x,w,h,c in ((1.96,.52,.74,'#A8593A'),(1.40,.58,.86,'#8E4630'),(.80,.60,.92,'#B86A44')): jar2(cv,X(x),Y(-1.40 if x>1.8 else -1.70 if x>1.1 else -1.92),w*k,h*k,c)
        a,b,y=basket2(cv,X(1.10),Y(sh),1.10*k,.60*k,'#A8713A','#2E4A5E'); lumps(cv,lt,mound((a+b)/2,y+7,(b-a),.40*k,.115*k,41),M,42,shine=.42,line='#1A0604'); a,b,y=basket2(cv,X(2.32),Y(sh),.92*k,.52*k,'#A8713A','#2E4A5E'); lumps(cv,lt,mound((a+b)/2,y+7,(b-a),.32*k,.115*k,43),M,44,shine=.42,line='#1A0604')
        a,b,y=sack2(cv,X(.42),Y(sh),.46*k,.62*k,'#B08A5C',12); lumps(cv,lt,mound((a+b)/2,y+5,(b-a),.24*k,.09*k,45),M,46,shine=.42,line='#1A0604')
    cv.save(); cv.clipPath(room,True); lt.save(); lt.clipPath(room,True); left(); right()
    wood=lambda a,b,c='#A86E3A':skia.Paint(AntiAlias=True,Shader=lin((0,a),(0,b),[shade2(c,.34),c,shade2(c,-.45)],[0,.35,1.]))
    cv.drawRect(skia.Rect.MakeLTRB(X(-3.4),Y(sh),X(3.4),Y(sh-.13)),wood(Y(sh),Y(sh-.13))); cv.drawRect(skia.Rect.MakeLTRB(X(-3.4),Y(sh-.13),X(3.4),Y(sh-.34)),skia.Paint(Shader=lin((0,Y(sh-.13)),(0,Y(sh-.34)),[('#000000',.55),('#000000',0.)])))
    lt.restore(); cv.restore()
    # ribs and planks: the cut wood is bright
    for sg in (-1,1):
        a,b=sect(sg,.17,220),sect(sg,.31,220); rb=poly(P_(np.vstack([a,b[::-1]])),True); cv.drawPath(rb,skia.Paint(AntiAlias=True,Shader=lin((X(sg*.2),0),(X(sg*3.4),0),['#7A4A24','#9A6232','#6B3E1C']))); cv.drawPath(rb,stroke('#2A1206',1.4,.7)); cv.drawPath(poly(P_(b)),stroke('#FFD79A',1.6,.40))
        a,b=sect(sg,0.,400),sect(sg,.165,400); cv.drawPath(poly(P_(np.vstack([a,b[::-1]])),True),fill('#2A1408')); l=np.r_[0,np.cumsum(np.hypot(*np.diff(a,axis=0).T))]; n=int(l[-1]/.245)
        for i in range(n):
            u0,u1=(i+.035)*l[-1]/n,(i+.965)*l[-1]/n; j=(l>=u0)&(l<=u1); q=poly(P_(np.vstack([a[j],b[j][::-1]])),True); c=cmix('#E2AE70','#C98A4C',r.rand()); m=(a[j].mean(0)+b[j].mean(0))/2; cv.drawPath(q,fill(c)); cv.save(); cv.clipPath(q,True); ox,oy=X(m[0])+r.randn()*14,Y(m[1])+(16+14*r.rand())*(1 if r.rand()<.5 else -1); [cv.drawCircle(ox,oy,4.+g*3.1,stroke('#7A4218',1.,.42)) for g in range(14)]; cv.drawPath(poly(P_(a[j])),stroke('#FFFFFF',3.,.0)); cv.restore(); cv.drawPath(q,stroke('#3A1C0A',1.5,.85)); cv.drawPath(poly(P_(b[j])),stroke('#FFE7BE',1.4,.55))
        o=sect(sg,-.012,300); cv.drawPath(poly(P_(o)),stroke('#1A0C06',5.,.95))
    kq=poly(P_([(-.24,-2.62),(.24,-2.62),(.27,-2.14),(-.27,-2.14)]),True); cv.drawPath(kq,fill('#C98A4C')); cv.save(); cv.clipPath(kq,True); [cv.drawCircle(X(.05),Y(-2.36),3+g*4.2,stroke('#7A4218',1.2,.5)) for g in range(14)]; cv.restore(); cv.drawPath(kq,stroke('#1A0C06',2.6,.9))
    # deck: beam, ends of the deck planks, the mast
    e=float(np.interp(deck,sect(1,.30)[:,1],sect(1,.30)[:,0])); cv.drawRect(skia.Rect.MakeLTRB(X(-e),Y(deck),X(e),Y(deck-.20)),wood(Y(deck),Y(deck-.20),'#A46A36')); [cv.drawLine(X(-e+.1+r.rand()*5.4),Y(deck-.03-.14*r.rand()),X(-e+.6+r.rand()*5.4),Y(deck-.03-.14*r.rand()),stroke('#4A2610',1.,.30)) for _ in range(26)]
    n=int(2*e/.21)
    for i in range(n): x=-e+(i+.5)*2*e/n; q=skia.Rect.MakeLTRB(X(x-e/n)+1.2,Y(deck+.115),X(x+e/n)-1.2,Y(deck)); cv.drawRect(q,fill(cmix('#E8B97C','#CF9152',r.rand()))); cv.drawRect(q,stroke('#3A1C0A',1.2,.7))
    cv.drawLine(X(-e),Y(deck+.12),X(e),Y(deck+.12),stroke('#FFF0CC',2.2,.9)); cv.drawRect(skia.Rect.MakeLTRB(X(-e),Y(deck-.20),X(e),Y(deck-.44)),skia.Paint(Shader=lin((0,Y(deck-.20)),(0,Y(deck-.44)),[('#000000',.50),('#000000',0.)])))
    w=.17; cv.drawRect(skia.Rect.MakeLTRB(X(-w),Y(deck+.10),X(w),Y(-2.12)),skia.Paint(AntiAlias=True,Shader=lin((X(-w),0),(X(w),0),['#E8A85E','#7A4418','#3A1C0A','#B0602E'],[0,.36,.62,1.]))); [cv.drawLine(X(-w+.05+.06*i),Y(deck),X(-w+.05+.06*i)+2*math.sin(i),Y(-2.1),stroke('#2A1206',1.,.30)) for i in range(5)]
    for x,kk in ((-1.36,.50),(1.36,.50)): lantern2(cv,lt,X(x),Y(deck-.20),kk*k,(warm if x<0 else ruby),t)
    for sg in (-1,1):      # the rail
        q=rr(X(sg*3.13)-.21*k,Y(3.19),.42*k,.13*k,6); cv.drawRRect(q,fill('#E8B97C')); cv.drawRRect(q,stroke('#3A1C0A',1.6,.8))
    return dict(deck=Y(deck+.12),e=e*k,X=X,Y=Y)
# ---------------------------------------------------------------- a container ship cut across
CARGO=('#C8452F','#E3A43C','#F1E7D2','#1F6396','#2A8E86','#8797A2','#A63D52')
def _door(cv,x,y,w,h,c,r):
    """the end of a closed container: two doors, four bars"""
    cv.drawRect(skia.Rect.MakeXYWH(x,y,w,h),skia.Paint(AntiAlias=True,Shader=lin((x,y),(x+w*.6,y+h),[shade2(c,.16),c,shade2(c,-.26)],[0,.4,1.]))); dk=shade2(c,-.42); li=shade2(c,.34)
    for i in range(1,8): v=y+h*(.06+.88*i/8); cv.drawLine(x+w*.07,v,x+w*.93,v,stroke(dk,.9,.35))
    cv.drawRect(skia.Rect.MakeXYWH(x+w*.045,y+h*.05,w*.91,h*.90),stroke(dk,1.5,.8)); cv.drawLine(x+w*.5,y+h*.05,x+w*.5,y+h*.95,stroke('#120C08',2.,.8))
    for u in (.17,.36,.64,.83): cv.drawLine(x+w*u,y+h*.07,x+w*u,y+h*.93,stroke(li,2.4,.85)); cv.drawLine(x+w*u+1.6,y+h*.07,x+w*u+1.6,y+h*.93,stroke('#120C08',1.,.45)); cv.drawRect(skia.Rect.MakeXYWH(x+w*u-2.4,y+h*(.52 if u in(.36,.64) else .56),w*.085*(1 if u<.5 else -1)+2.4,3.),fill(li,.9))
    cv.drawRect(skia.Rect.MakeXYWH(x+w*.56,y+h*.13,w*.22,2.2),fill('#FFFFFF' if c!='#F1E7D2' else '#4A4038',.7)); cv.drawRect(skia.Rect.MakeXYWH(x+w*.56,y+h*.18,w*.14,1.8),fill('#FFFFFF' if c!='#F1E7D2' else '#4A4038',.55))
    for a,b in ((0,0),(1,0),(0,1),(1,1)): cv.drawRect(skia.Rect.MakeXYWH(x+a*(w-5.5),y+b*(h-5.5),5.5,5.5),fill(shade2(c,-.35)))
def _open(cv,lt,x,y,w,h,c,what,r,on_=1.):
    """a container that is cut: light inside, and what is in it"""
    cv.drawRect(skia.Rect.MakeXYWH(x,y,w,h),fill(c)); i=w*.055; a,b,W_,H_=x+i,y+i,w-2*i,h-2*i; cv.drawRect(skia.Rect.MakeXYWH(a,b,W_,H_),skia.Paint(AntiAlias=True,Shader=rad((a+W_/2,b+H_*.12),H_*1.15,[('#FFE7B4',1.),('#E9A552',1.),('#6E3A16',1.)],[0,.42,1.]))); lt.drawRect(skia.Rect.MakeXYWH(a,b,W_,H_),fill('#FFB04A',.13*on_)); [cv.drawLine(a+W_*k_/7,b,a+W_*k_/7,b+H_,stroke('#7A4418',.8,.28)) for k_ in range(1,7)]; lt.drawRect(skia.Rect.MakeXYWH(a+W_*.30,b,W_*.40,2.4),fill('#FFF1CC',.9*on_)); f=b+H_; X=lambda u:a+W_*u; Y=lambda v:f-H_*v; R=lambda u0,v0,u1,v1,col,rr_=1.5:cv.drawRRect(rr(X(u0),Y(v1),W_*(u1-u0),H_*(v1-v0),rr_),fill(col)); G=lambda u0,v0,u1,v1,col:cv.drawRRect(rr(X(u0),Y(v1),W_*(u1-u0),H_*(v1-v0),1.5),skia.Paint(AntiAlias=True,Shader=lin((X(u0),0),(X(u1),0),[shade2(col,.18),col,shade2(col,-.38)],[0,.4,1.])))
    if what=='car':
        q=str(('#C8452F','#F1E7D2','#1F6396','#2A8E86')[r.randint(4)]); G(.10,.16,.90,.44,q); cv.drawPath(poly([(X(.22),Y(.43)),(X(.32),Y(.70)),(X(.68),Y(.70)),(X(.78),Y(.43))],True),fill(q)); cv.drawPath(poly([(X(.28),Y(.44)),(X(.355),Y(.65)),(X(.645),Y(.65)),(X(.72),Y(.44))],True),fill('#1E2C36')); [cv.drawCircle(X(u),Y(.32),W_*.055,fill('#FFF7DC')) for u in (.20,.80)]; [cv.drawCircle(X(u),Y(.12),W_*.085,fill('#17130F')) for u in (.22,.78)]; R(.36,.22,.64,.32,'#17130F')
    elif what=='boxes':
        for u0,v0,u1,v1 in ((.06,0,.40,.34),(.42,0,.70,.28),(.72,0,.95,.40),(.10,.35,.36,.62),(.38,.29,.66,.56),(.68,.41,.92,.66),(.30,.63,.56,.84)): G(u0,v0,u1,v1,str(('#C98F52','#B87B40','#D9A566')[r.randint(3)])); R((u0+u1)/2-.02,v0,(u0+u1)/2+.02,v1,'#F1DDB2',0.)
    elif what=='sacks':
        for u,v in ((.22,0),(.52,0),(.80,0),(.36,.24),(.66,.24),(.50,.47)): q=skia.Path(); q.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(X(u-.165),Y(v+.25),X(u+.165),Y(v)),9,9)); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((X(u-.16),0),(X(u+.16),0),['#FFF6E0','#E9DABA','#A08A62'],[0,.45,1.]))); cv.drawPath(q,stroke('#6A4E2A',1.,.5)); R(u-.07,v+.09,u+.07,v+.15,'#2A8E86',1.)
    elif what=='fridge': G(.12,0,.48,.86,'#EDF1F0'); cv.drawLine(X(.12),Y(.56),X(.48),Y(.56),stroke('#5A6A70',1.6)); R(.41,.62,.44,.78,'#5A6A70'); R(.41,.34,.44,.50,'#5A6A70'); G(.55,.0,.90,.42,'#DDE4E4'); cv.drawCircle(X(.725),Y(.20),W_*.115,fill('#6E8C98')); cv.drawCircle(X(.725),Y(.20),W_*.115,stroke('#F8FAFA',2.6)); G(.55,.45,.90,.70,'#C98F52')
    elif what=='tv': G(.08,.0,.92,.16,'#8A5A30'); R(.14,.20,.86,.70,'#14181C',3.); cv.drawRRect(rr(X(.17),Y(.67),W_*.66,H_*.44,2),skia.Paint(AntiAlias=True,Shader=lin((X(.17),Y(.67)),(X(.83),Y(.23)),['#8FE0F0','#2F8CC0','#174A7A']))); R(.44,.15,.56,.21,'#14181C')
    elif what=='fruit':
        for u,v,cs_ in ((.05,.0,'#E98A2E'),(.52,.0,'#E9C63A'),(.05,.36,'#C8452F'),(.52,.36,'#8FB43A')):
            for i_ in range(3):
                for j in range(5): cv.drawCircle(X(u+.045+j*.085+(.04 if i_%2 else 0)),Y(v+.20+i_*.045),W_*.052,skia.Paint(AntiAlias=True,Shader=rad((X(u+.03+j*.085),Y(v+.23+i_*.045)),W_*.09,[shade2(cs_,.35),cs_,shade2(cs_,-.4)])))
            G(u,v,u+.44,v+.19,'#B07A44'); cv.drawLine(X(u),Y(v+.095),X(u+.44),Y(v+.095),stroke('#5A3416',1.4,.7))
    elif what=='cloth':
        for i_ in range(4):
            for j in range(4 if i_%2==0 else 3): u=.17+j*.225+(.11 if i_%2 else 0); q=str(('#A63D52','#1F6396','#E3A43C','#2A8E86','#F1E7D2')[r.randint(5)]); cv.drawCircle(X(u),Y(.115+i_*.195),W_*.108,fill(q)); [cv.drawCircle(X(u),Y(.115+i_*.195),W_*z,stroke('#1A120C',1.,.35)) for z in (.035,.06,.085)]; cv.drawCircle(X(u),Y(.115+i_*.195),W_*.018,fill('#3A2414'))
    elif what=='drums':
        for u,v in ((.20,0),(.50,0),(.80,0),(.35,.42),(.65,.42)): q=str(('#1F6396','#C8452F','#E3A43C')[r.randint(3)]); G(u-.135,v,u+.135,v+.40,q); [cv.drawLine(X(u-.135),Y(v+z),X(u+.135),Y(v+z),stroke('#1A120C',1.4,.45)) for z in (.13,.27)]
    elif what=='tyres':
        for i_,j in ((0,0),(1,0),(0,1),(1,1)): u,v=.28+j*.44,.21+i_*.42; cv.drawCircle(X(u),Y(v),W_*.20,fill('#1C1A1A')); cv.drawCircle(X(u),Y(v),W_*.165,stroke('#4A4644',1.6)); cv.drawCircle(X(u),Y(v),W_*.095,fill('#C9CFD2')); cv.drawCircle(X(u),Y(v),W_*.035,fill('#3A3A3C'))
    elif what=='bike':
        for u in (.24,.76): cv.drawCircle(X(u),Y(.22),W_*.17,stroke('#1A1614',4.)); cv.drawCircle(X(u),Y(.22),W_*.09,stroke('#8A9298',1.4))
        cv.drawPath(poly([(X(.24),Y(.22)),(X(.40),Y(.46)),(X(.66),Y(.46)),(X(.52),Y(.22)),(X(.40),Y(.46))]),stroke('#C8452F',5.)); cv.drawLine(X(.76),Y(.22),X(.64),Y(.62),stroke('#8A9298',3.)); cv.drawLine(X(.56),Y(.66),X(.72),Y(.62),stroke('#1A1614',3.4)); R(.28,.46,.50,.54,'#1A1614',3.); G(.44,.40,.66,.55,'#C8452F')
    cv.drawRect(skia.Rect.MakeXYWH(a,b,W_,H_),stroke('#2A1408',1.4,.6)); cv.drawRect(skia.Rect.MakeXYWH(x,y,w,h),stroke(shade2(c,-.4),1.4,.9))
WHAT=('car','boxes','sacks','fridge','tv','fruit','cloth','drums','tyres','bike')
def box_section(S,cx,wl,k,t,cols=11,below=6,above=(3,5,5,6,5,6,6,5,5,4,2),seed=4,lit=lambda i,j:1.,open_=.46):
    """the hull of a container ship cut across, full of containers; some are cut as well. k = pixels per metre"""
    cv,lt=S.cv,S.lt; X=lambda x:cx+x*k; Y=lambda y:wl-y*k; r=np.random.RandomState(seed); cw,ch=2.50*k,2.62*k; hw=cols*2.50/2; ins=hw+.35; out=ins+2.0; bot=-10.6; fl=bot+1.55; dk=fl+below*2.62+.5
    def U(o,b,top,rad_): p=skia.Path(); p.moveTo(X(-o),Y(top)); p.lineTo(X(-o),Y(b+rad_)); p.cubicTo(X(-o),Y(b+rad_*.42),X(-o+rad_*.42),Y(b),X(-o+rad_),Y(b)); p.lineTo(X(o-rad_),Y(b)); p.cubicTo(X(o-rad_*.42),Y(b),X(o),Y(b+rad_*.42),X(o),Y(b+rad_)); p.lineTo(X(o),Y(top)); return p
    H_=U(out,bot,dk+.5,3.2); H_.close(); I_=U(ins,fl-.12,dk+.9,.5); I_.close(); ring=skia.Op(H_,I_,skia.PathOp.kDifference_PathOp); cv.save(); cv.clipPath(ring,True); cv.drawRect(skia.Rect.MakeLTRB(X(-out),Y(dk+1),X(out),Y(-.35)),skia.Paint(Shader=lin((X(-out),0),(X(out),0),['#17456E','#1F5F92','#123A5C'],[0,.12,1.]))); cv.drawRect(skia.Rect.MakeLTRB(X(-out),Y(.10),X(out),Y(-.35)),fill('#F4EAD4')); cv.drawRect(skia.Rect.MakeLTRB(X(-out),Y(-.35),X(out),Y(bot-.2)),skia.Paint(Shader=lin((0,Y(-.35)),(0,Y(bot)),['#C24A32','#8E2C1E'])))
    st=lambda c='#0C1A26',a=.55,w=2.:stroke(c,w,a)
    for y in np.arange(fl,dk+.5,1.05):
        for sg in (-1,1): cv.drawLine(X(sg*ins),Y(y),X(sg*out),Y(y),st()); cv.drawLine(X(sg*ins),Y(y)+2,X(sg*out),Y(y)+2,stroke('#FFFFFF',1.,.16))
    for x in np.arange(-out,out,1.25): cv.drawLine(X(x),Y(fl),X(x),Y(bot),st()); cv.drawLine(X(x)+2,Y(fl),X(x)+2,Y(bot),stroke('#FFFFFF',1.,.16))
    cv.restore(); cv.drawPath(H_,stroke('#0A141E',5.,.95)); 
    for sg in (-1,1): e=skia.Path(); q=U(out-.07,bot+.07,dk+.5,3.2); cv.save(); cv.clipRect(skia.Rect.MakeLTRB(min(X(0),X(sg*30)),0,max(X(0),X(sg*30)),4000)); cv.drawPath(q,stroke('#FFD9A8' if sg>0 else '#BFE4F2',2.,.75)); cv.restore()
    cv.save(); cv.clipPath(I_,True); cv.drawRect(skia.Rect.MakeLTRB(X(-ins),Y(dk+1),X(ins),Y(fl-1)),skia.Paint(Shader=lin((0,Y(dk)),(0,Y(fl)),['#3A2A1E','#120E0E']))); cv.restore(); cv.drawPath(U(ins,fl-.12,dk+.9,.5),stroke('#FFE2B4',1.8,.5))
    grid=[]; ord_=list(WHAT)*8; r.shuffle(ord_); n=0
    def cell(i,j,x,y):
        nonlocal n; c=CARGO[r.randint(len(CARGO))]
        if r.rand()<open_: _open(cv,lt,x,y,cw-3.2,ch-3.2,c,ord_[n%len(ord_)],r,lit(i,j)); n+=1
        else: _door(cv,x,y,cw-3.2,ch-3.2,c,r)
        cv.drawRect(skia.Rect.MakeXYWH(x,y,cw-3.2,ch-3.2),stroke('#0E0A08',1.6,.55))
    for j in range(below):
        for i in range(cols): cell(i,j,X(-hw)+i*cw+1.6,Y(fl)-(j+1)*ch+1.6)
    sh=skia.Paint(Shader=lin((0,Y(dk-.2)),(0,Y(dk-6)),[('#000000',.34),('#000000',0.)])); cv.save(); cv.clipPath(I_,True); cv.drawRect(skia.Rect.MakeLTRB(X(-ins),Y(dk-.2),X(ins),Y(dk-6)),sh); [cv.drawRect(skia.Rect.MakeLTRB(X(-hw)+i*cw-1.8,Y(dk),X(-hw)+i*cw+1.8,Y(fl)),fill('#D8A24A',.75)) for i in range(cols+1)]; cv.restore()
    hy=dk+.35; cv.drawRect(skia.Rect.MakeLTRB(X(-out-.25),Y(hy+.55),X(out+.25),Y(hy)),skia.Paint(AntiAlias=True,Shader=lin((0,Y(hy+.55)),(0,Y(hy)),['#F6ECD6','#B9A98C']))); cv.drawRect(skia.Rect.MakeLTRB(X(-out-.25),Y(hy+.55),X(out+.25),Y(hy)),stroke('#0A141E',2.,.8)); y0=hy+.62
    for i in range(cols):
        for j in range(above[i%len(above)]): cell(i,j+20,X(-hw)+i*cw+1.6,Y(y0)-(j+1)*ch+1.6)
    for sg in (-1,1): cv.drawLine(X(sg*(out+.05)),Y(hy+.55),X(sg*(out+.05)),Y(hy+1.75),stroke('#F6ECD6',3.)); cv.drawLine(X(sg*(out+.05)),Y(hy+1.7),X(sg*(out-1.0)),Y(hy+1.7),stroke('#F6ECD6',2.4))
    return dict(X=X,Y=Y,top=Y(y0),ch=ch,cw=cw,hw=hw,out=out,bot=Y(bot))
def crane_arm(S,x0,y0,x1,trolley,drop,k,t,col='#F0B43A',c='#C8452F'):
    """the arm of a quay crane coming in from the right at height y0, its carriage and a container on ropes"""
    cv,lt=S.cv,S.lt; h=2.6*k; dk=shade2(col,-.45); g=lambda a,b:skia.Paint(AntiAlias=True,Shader=lin((0,a),(0,b),[shade2(col,.35),col,dk],[0,.4,1.])); cv.drawRect(skia.Rect.MakeLTRB(x0,y0,x1,y0+.55*k),g(y0,y0+.55*k)); cv.drawRect(skia.Rect.MakeLTRB(x0+.4*k,y0+h-.5*k,x1,y0+h),g(y0+h-.5*k,y0+h)); n=int((x1-x0)/(1.9*k))
    for i in range(n+1): a=x0+.5*k+i*1.9*k; cv.drawLine(a,y0+.3*k,a+.95*k,y0+h-.3*k,stroke(col,.30*k)); cv.drawLine(a+.95*k,y0+h-.3*k,a+1.9*k,y0+.3*k,stroke(dk,.30*k))
    cv.drawRect(skia.Rect.MakeLTRB(x0-.1*k,y0-.1*k,x0+.45*k,y0+h+.1*k),g(y0,y0+h)); tx=trolley; cv.drawRRect(rr(tx-1.9*k,y0+h,3.8*k,.9*k,4),fill('#23303A')); cv.drawRRect(rr(tx+2.0*k,y0+h+.1*k,1.9*k,2.1*k,4),fill(col)); cv.drawRRect(rr(tx+2.2*k,y0+h+.9*k,1.5*k,1.0*k,3),fill('#9ADCEB')); y=y0+h+.9*k+drop
    for u in (-1.05,1.05): cv.drawLine(tx+u*k,y0+h+.9*k,tx+u*k*.96,y,stroke('#1C2A34',2.2,.9))
    cv.drawRRect(rr(tx-1.25*k,y,2.5*k,.42*k,3),g(y,y+.42*k)); _door(cv,tx-1.22*k,y+.44*k,2.44*k,2.58*k,c,np.random.RandomState(1)); cv.drawRect(skia.Rect.MakeXYWH(tx-1.22*k,y+.44*k,2.44*k,2.58*k),stroke('#0E0A08',1.8,.6))
    for i in range(3): X_=x0+1.6*k+i*(x1-x0)/3; lt.drawCircle(X_,y0+h+.25*k,.20*k,fill('#FFF1C8',.8)); cv.drawCircle(X_,y0+h+.25*k,.22*k,fill('#FFF6DC'))
# ---------------------------------------------------------------- the ground, cut: layers of time and what lies in them
class Ground2:
    """layers below the line top(x). cols from the top down, thick = their heights"""
    def __init__(s,W,H,top,cols,thick,seed=3,wave=14.,line='#FFD9A0',speck=.5,flat=None):
        """flat = the height of the first layer when the layers lie level and the coast cuts through them"""
        s.W,s.H=W,H; X=np.arange(W,dtype=np.float32); r=np.random.RandomState(seed); Y=np.arange(H,dtype=np.float32)[:,None]; f=lambda i,a,sc:(np.interp(X/W*255,np.arange(256),tex.fb(8,256,sc=sc,oc=4,seed=seed+i)[2])-.5)*2*a; s.L=[np.float32(top(X)) if callable(top) else np.float32(top+f(0,26,3))]
        for i,h in enumerate(thick): s.L.append(s.L[-1]*.0+np.float32(np.maximum((s.L[0] if flat is None else flat)+sum(thick[:i+1])+f(i+1,wave,3)+f(i+31,wave*.35,9),s.L[0] if flat is not None else -1e9)))
        n=cv2.resize(tex.fb(512,sc=6,oc=6,seed=seed+50),(W,H),interpolation=cv2.INTER_CUBIC); g=cv2.resize(tex.fb(1024,sc=170,oc=3,seed=seed+51),(W,H),interpolation=cv2.INTER_CUBIC); st=cv2.resize(tex.fb(512,sc=14,oc=5,seed=seed+52,ax=5.,ay=.5),(W,H),interpolation=cv2.INTER_CUBIC); o=np.zeros((H,W,3),np.float32); s.m=np.clip(Y-s.L[0][None]+.5,0,1)
        for i,c in enumerate(cols):
            m=np.clip(Y-s.L[min(i,len(s.L)-1)][None]+.5,0,1)[...,None]; q=bgr(c)*(.74+.30*n+.26*(g-.5)*speck*2+.34*(st-.5))[...,None]; o=o*(1-m)+q*m
        for i,l in enumerate(s.L):
            d=Y-l[None]; o*=(1-.42*np.exp(-np.maximum(d,0)/16.)*(d>0)*(i>0))[...,None]; o+=(np.exp(-(d/1.3)**2)*(.95 if i==0 else .42)+np.exp(-np.maximum(-d,0)/9.)*(d<0)*(d>-40)*(i>0)*.10)[...,None]*bgr(line)*.75
        a=np.zeros((H,W,4),np.uint8); sf,cv=on(a)
        for k in range(230):      # stones
            x=r.rand()*W; j=r.randint(len(cols)); l0=s.L[min(j,len(s.L)-1)][int(x)]; l1=s.L[j+1][int(x)] if j+1<len(s.L) else H; y=l0+10+(l1-l0-20)*r.rand(); R=2.5+9*r.rand()**3; p=spline([(x+R*(1.1+.5*r.rand())*math.cos(q*1.047),y+R*(.6+.3*r.rand())*math.sin(q*1.047)) for q in range(6)],True); c=cols[j]; cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((x,y-R),(x,y+R),[shade2(c,.34),shade2(c,-.30)]))); cv.drawPath(p,stroke('#0A0608',.9,.45))
        sf.flushAndSubmit(); al=a[...,3:4].astype(np.float32)/255; s.o=o*(1-al*.9)+a[...,:3]*.9
    def on(s,a,light=None):
        """laid over a picture; light(x,y) -> 0..: how bright"""
        o=s.o if light is None else s.o*light[...,None]; m=s.m[...,None]; return a*(1-m)+o*m
def relic(cv,x,y,rot=0.,k=1.):
    cv.save(); cv.translate(x,y); cv.rotate(rot); cv.scale(k,k)
def hole(cv,p,w=7.):
    """the dark place in the ground in which something lies"""
    cv.drawPath(p,stroke('#07050A',w*2.2,.42,MaskFilter=bmask(w*.8))); cv.drawPath(p,fill('#07050A',.55)); cv.drawPath(p,stroke('#07050A',w*.55,.55))
def amphora2(cv,x,y,L=200.,rot=0.,col='#C97F54',seed=1,light=(0,-1)):
    """an old jar from the side; its neck points to the left before it is turned"""
    B=L*.46; P_=[(0.,.135),(.016,.158),(.040,.150),(.058,.108),(.10,.098),(.16,.100),(.205,.125),(.245,.215),(.30,.345),(.37,.440),(.46,.492),(.55,.500),(.64,.478),(.73,.420),(.81,.335),(.88,.235),(.935,.140),(.965,.095),(.99,.080),(1.,.055)]; relic(cv,x,y,rot); u=np.linspace(0,1,80); w=np.interp(u,[a for a,_ in P_],[b for _,b in P_]); w=np.convolve(np.pad(w,3,'edge'),np.ones(7)/7,'valid')*B; X=(u-.5)*L; b=poly(np.vstack([np.c_[X,-w],np.c_[X,w][::-1]]),True)
    for sg in (-1,1): h=spline([(-.46*L,sg*B*.10),(-.45*L,sg*B*.25),(-.405*L,sg*B*.315),(-.335*L,sg*B*.315),(-.275*L,sg*B*.275),(-.228*L,sg*B*.225)]); cv.drawPath(h,stroke('#07050A',B*.14,.6)); cv.drawPath(h,stroke(shade2(col,-.25),B*.088)); cv.drawPath(h,stroke(shade2(col,.35 if sg<0 else .05),B*.03,.8))
    hole(cv,b); cv.drawPath(b,skia.Paint(AntiAlias=True,Shader=lin((0,-B/2),(0,B/2),[shade2(col,.42),col,shade2(col,-.62)],[0,.36,1.]))); cv.save(); cv.clipPath(b,True); r=np.random.RandomState(seed)
    for v in (-.268,-.238,-.10,-.085,.20): cv.drawLine(v*L,-B,v*L,B,stroke('#3A1A0C',1.6,.5)); cv.drawLine(v*L+2.,-B,v*L+2.,B,stroke('#FFE2BC',1.,.35))
    for i in range(40): cv.drawLine((-.22+i*.018)*L,-B,(-.22+i*.018)*L,B,stroke('#3A1A0C',.8,.13))
    for i in range(12): cv.drawCircle((r.rand()-.4)*L,(r.rand()-.5)*B*.9,L*(.02+.05*r.rand()),fill('#EBD9BC',.12,MaskFilter=bmask(L*.018)))
    cv.restore(); cv.drawPath(b,stroke('#2A1008',1.4,.7)); cv.drawPath(spline([(-.18*L,-B*.33),(0,-B*.43),(.18*L,-B*.36)]),stroke('#FFFFFF',B*.028,.45,MaskFilter=bmask(2.))); cv.restore()
def bowl2(cv,x,y,w=120.,rot=0.,col='#EEF2F0',blue='#2C5AA8',seed=1):
    """a painted bowl from the side"""
    h=w*.46; relic(cv,x,y,rot); p=skia.Path(); p.moveTo(-w/2,-h/2); p.cubicTo(-w*.44,h*.22,-w*.24,h*.42,-w*.15,h*.44); p.lineTo(-w*.15,h/2); p.lineTo(w*.15,h/2); p.lineTo(w*.15,h*.44); p.cubicTo(w*.24,h*.42,w*.44,h*.22,w/2,-h/2); p.close(); hole(cv,p); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((-w/2,0),(w/2,0),['#FFFFFF',col,'#7E93A2'],[0,.42,1.]))); cv.save(); cv.clipPath(p,True); [cv.drawLine(-w,-h/2+v,w,-h/2+v,stroke(blue,z,.9)) for v,z in ((h*.10,2.4),(h*.17,1.),(h*.62,1.),(h*.69,2.2))]
    for i in range(9): u=-w/2+(i+.5)*w/9; cv.drawCircle(u,-h*.10,w*.034,stroke(blue,1.8,.9)); cv.drawCircle(u,-h*.10,w*.010,fill(blue)); [cv.drawLine(u+w*.045*s_,-h*.10,u+w*.066*s_,-h*.17,stroke(blue,1.4,.8)) for s_ in (-1,1)]
    cv.restore(); e=skia.Path(); e.addOval(skia.Rect.MakeLTRB(-w/2,-h/2-w*.045,w/2,-h/2+w*.045)); cv.drawPath(e,fill('#C9D8DE')); cv.drawPath(e,stroke('#FFFFFF',2.,.9)); cv.drawPath(p,stroke('#0E1A2C',1.2,.6)); cv.restore()
def coins2(cv,x,y,r_=17.,n=7,seed=1,col='#E9BE5A'):
    """a few coins lying in the ground"""
    r=np.random.RandomState(seed)
    for i in range(n):
        a,b=x+(i-(n-1)/2)*r_*1.25+r.randn()*r_*.25,y+r.randn()*r_*.45; ro=r.rand()*180; e=.42+.55*r.rand(); cv.save(); cv.translate(a,b); cv.rotate(ro*.25-22); p=skia.Path(); p.addOval(skia.Rect.MakeLTRB(-r_,-r_*e,r_,r_*e)); cv.drawPath(p,stroke('#07050A',7.,.45,MaskFilter=bmask(3))); q=skia.Path(p); q.offset(0,r_*.18); cv.drawPath(q,fill(shade2(col,-.5))); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((-r_,-r_),(r_,r_),['#FFF0BE',col,shade2(col,-.35)],[0,.45,1.]))); cv.drawOval(skia.Rect.MakeLTRB(-r_*.72,-r_*e*.72,r_*.72,r_*e*.72),stroke(shade2(col,-.45),1.4,.7)); cv.drawPath(poly([(-r_*.36,r_*e*.18),(r_*.36,r_*e*.18),(r_*.20,r_*e*.36),(-r_*.24,r_*e*.36)],True),fill(shade2(col,-.45),.8)); cv.drawPath(poly([(-r_*.22,r_*e*.10),(r_*.10,-r_*e*.48),(r_*.14,r_*e*.10)],True),fill(shade2(col,-.45),.8)); cv.restore()
def stone_anchor(cv,x,y,w=110.,rot=0.,col='#8C8478'):
    """the anchor of long ago: a flat stone with holes for the rope and two stakes"""
    relic(cv,x,y,rot); h=w*1.15; p=spline([(-w*.18,-h*.5),(w*.20,-h*.48),(w*.46,h*.10),(w*.40,h*.46),(0,h*.5),(-w*.42,h*.45),(-w*.47,h*.08)],True); q=skia.Path(p)
    for a,b,c in ((0,-h*.30,w*.085),(-w*.17,h*.22,w*.07),(w*.17,h*.22,w*.07)): e=skia.Path(); e.addCircle(a,b,c); q=skia.Op(q,e,skia.PathOp.kDifference_PathOp)
    hole(cv,p); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((-w*.4,-h*.5),(w*.4,h*.5),[shade2(col,.40),col,shade2(col,-.52)],[0,.42,1.]))); cv.save(); cv.clipPath(q,True); r=np.random.RandomState(3); [cv.drawCircle((r.rand()-.5)*w,(r.rand()-.5)*h,1.+3*r.rand(),fill('#2A2622' if i%2 else '#E9E0CF',.35)) for i in range(70)]; cv.restore(); cv.drawPath(q,stroke('#14100E',1.6,.7)); cv.restore()
def shell2(cv,x,y,r_=40.,rot=0.,col='#D9C6A4'):
    """a coiled shell turned to stone"""
    relic(cv,x,y,rot); p=skia.Path(); p.addCircle(0,0,r_); hole(cv,p); a=np.linspace(0,2*math.pi*2.9,300); R=r_*(.10+.90*(a/a[-1])**1.25); s_=[(R[i]*math.cos(a[i]),R[i]*math.sin(a[i])) for i in range(300)]; cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=rad((-r_*.35,-r_*.4),r_*1.7,[shade2(col,.35),col,shade2(col,-.6)]))); [cv.drawLine(R[i]*math.cos(a[i]),R[i]*math.sin(a[i]),max(R[i]*.42,R[i]-r_*.30)*math.cos(a[i]+.10),max(R[i]*.42,R[i]-r_*.30)*math.sin(a[i]+.10),stroke('#4A3622',1.5,.55)) for i in range(60,300,5)]; cv.drawPath(poly(s_),stroke('#3A2816',3.,.9)); cv.drawPath(poly([(u-1.6,v-1.8) for u,v in s_]),stroke('#FFF6DE',1.2,.6)); cv.restore()
def fish(cv,x,y,L,al=.6,col='#BFE2FF',flip=False,wag=0.):
    p=skia.Path(); s_=-1 if flip else 1; q=[(L*.5,0),(L*.22,-L*.12),(-L*.18,-L*.09),(-L*.34,-L*.02+wag*L*.03),(-L*.52,-L*.13+wag*L*.08),(-L*.46,wag*L*.06),(-L*.52,L*.13+wag*L*.08),(-L*.34,L*.02+wag*L*.03),(-L*.18,L*.09),(L*.22,L*.12)]; cv.drawPath(spline([(x+s_*a,y+b) for a,b in q],True,.45),fill(col,al))
# ---------------------------------------------------------------- small worlds on the coast
def _win(cv,lt,x,y,w,h,arch=True,on_=1.,frame='#F4EAD6',c='#FFC46A'):
    """a window with light in it; x,y = the middle of its foot"""
    p=skia.Path(); p.moveTo(x-w/2,y); p.lineTo(x-w/2,y-h*(.62 if arch else 1)); (p.cubicTo(x-w/2,y-h*1.02,x+w/2,y-h*1.02,x+w/2,y-h*.62) if arch else p.lineTo(x+w/2,y-h)); p.lineTo(x+w/2,y); p.close(); frame and cv.drawPath(p,stroke(frame,max(1.4,w*.34)))
    cv.drawPath(p,fill(cmix('#1A2230',c,.25+.75*on_))); on_>0 and lt.drawPath(p,fill(c,.55*on_)); [cv.drawLine(x+w*u,y,x+w*u,y-h*.84,stroke('#3A2412',max(.6,w*.08),.75)) for u in (-.17,.17)]      # bars that stand, never a crossed window
def white_house(cv,lt,x,y,w,h,seed=1,t=0.,wall='#D9D3C6',floors=2,arcade=True,on_=1.):
    """an old house of the port: white coral stone, flat roof, arches below, shutters above. x = its left edge, y = the ground"""
    r=np.random.RandomState(seed); cv.drawRect(skia.Rect.MakeXYWH(x,y-h,w,h),skia.Paint(AntiAlias=True,Shader=lin((x,0),(x+w,0),[shade2(wall,-.34),wall,shade2(wall,.22)],[0,.62,1.]))); cv.drawRect(skia.Rect.MakeXYWH(x,y-h,w,h),skia.Paint(Shader=lin((0,y-h),(0,y),[('#FFFFFF',.10),('#1A2A40',.28)]))); n=max(2,int(w/19)); fh=h/floors
    for i in range(int(w/7.5)+1): cv.drawRect(skia.Rect.MakeXYWH(x+i*7.5-.4,y-h-5.5,4.6,5.5),fill(shade2(wall,.10 if i*7.5>w*.5 else -.16)))
    cv.drawRect(skia.Rect.MakeXYWH(x-1.5,y-h-1.2,w+3,2.6),fill(shade2(wall,.28)))
    for f in range(floors):
        for i in range(n):
            a=x+(i+.5)*w/n; b=y-f*fh-(0 if f==0 and arcade else fh*.22)
            if f==0 and arcade: _win(cv,lt,a,y,w/n*.56,fh*.74,True,(.35+.65*(r.rand()<.6))*on_,shade2(wall,.22),'#FFB45A')
            else: lt_=(r.rand()<.70)*on_; _win(cv,lt,a,b,w/n*.36,fh*.52,False,lt_,shade2(wall,.20)); [cv.drawRect(skia.Rect.MakeXYWH(a+s_*w/n*.30-w/n*.09,b-fh*.54,w/n*.18,fh*.54),fill('#2E7F86')) for s_ in (-1,1)]
        if f: cv.drawRect(skia.Rect.MakeXYWH(x-1,y-f*fh-1.2,w+2,2.2),fill(shade2(wall,.20)))
    cv.drawRect(skia.Rect.MakeXYWH(x+w-1.6,y-h,1.6,h),fill('#FFE9C8',.75))
def tower_house(cv,lt,x,y,w,h,seed=1,wall='#A8744C',on_=1.):
    """a high house of southern Arabia: clay walls, white bands, many small arched windows"""
    r=np.random.RandomState(seed); d=w*.05; p=poly([(x,y),(x+d,y-h),(x+w-d,y-h),(x+w,y)],True); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((x,0),(x+w,0),[shade2(wall,-.42),wall,shade2(wall,.26)],[0,.62,1.]))); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((0,y-h),(0,y),[('#FFFFFF',.06),('#141E30',.34)]))); fl=max(3,int(h/27)); fh=h/fl; n=max(2,int(w/16))
    for f in range(fl):
        b=y-f*fh; z=[(x+2+i*6.,b-fh+(2.2 if i%2 else -2.2)) for i in range(int(w/6))]; len(z)>1 and cv.drawPath(poly(z),stroke('#F3E9D8',1.7,.9)); cv.drawLine(x+1,b-fh+4.6,x+w-1,b-fh+4.6,stroke('#F3E9D8',1.2,.75))
        for i in range(n): a=x+(i+.5)*w/n; _win(cv,lt,a,b-fh*.18,w/n*.38,fh*.56,True,(r.rand()<.72)*on_ if f else (.2 if i!=n//2 else 1.)*on_,'#F3E9D8')
    [cv.drawRect(skia.Rect.MakeXYWH(x+d+i*8.4,y-h-5,5.2,5.4),fill('#F3E9D8' if i%2==0 else shade2(wall,.1))) for i in range(int((w-2*d)/8.4)+1)]; cv.drawLine(x+w-d,y-h,x+w,y,stroke('#FFE2B8',1.6,.75))
def stilt_house(cv,lt,x,y,w,h,roof='#7A5636',on_=1.,seed=1):
    """a wooden house on posts with a steep roof of leaves"""
    cv.save(); [cv.drawLine(x+w*u,y,x+w*u,y-h*.34,stroke('#4A3020',2.6)) for u in (.08,.30,.52,.74,.92)]; cv.drawRect(skia.Rect.MakeXYWH(x,y-h*.37,w,h*.05),fill('#8A5E3A')); cv.drawRect(skia.Rect.MakeXYWH(x+w*.06,y-h*.66,w*.88,h*.30),skia.Paint(Shader=lin((x,0),(x+w,0),['#4E3422','#8A5E3A','#A8764A']))); [cv.drawLine(x+w*.06+i*4,y-h*.66,x+w*.06+i*4,y-h*.37,stroke('#2E1C10',.8,.6)) for i in range(int(w*.88/4))]; [_win(cv,lt,x+w*u,y-h*.41,w*.13,h*.19,False,on_,'#C99660') for u in (.24,.50,.76)]
    p=skia.Path(); p.moveTo(x-w*.10,y-h*.60); p.cubicTo(x+w*.06,y-h*.70,x+w*.18,y-h*.86,x+w*.24,y-h*1.02); p.lineTo(x+w*.76,y-h*1.02); p.cubicTo(x+w*.82,y-h*.86,x+w*.94,y-h*.70,x+w*1.10,y-h*.60); p.close(); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((x,0),(x+w,0),[shade2(roof,-.45),roof,shade2(roof,.30)],[0,.6,1.]))); cv.clipPath(p,True); r=np.random.RandomState(seed); [cv.drawLine(x+w*(.5+(u-.5)*.6),y-h*1.02,x+w*(.5+(u-.5)*1.4),y-h*.58,stroke('#2A1A0E' if i%2 else '#E9C48E',1.,.35)) for i,u in enumerate(np.linspace(-.1,1.1,26))]; cv.restore()
def palm(cv,x,y,h,lean=.12,seed=1,col='#2E5A4A',trunk='#5A4030',t=0.,n=11,rim='#FFDFA8',date=False):
    r=np.random.RandomState(seed); tx,ty=x+lean*h,y-h; q=spline([(x,y),(x+lean*h*.35,y-h*.5),(tx,ty)]); cv.drawPath(q,stroke(trunk,max(2.,h*.045))); cv.drawPath(q,stroke(rim,max(.7,h*.010),.35))
    for i in range(n):
        a=math.radians(-200+220*i/(n-1)+8*r.randn())+.03*math.sin(t*1.2+i); L=h*(.38+.10*r.rand()); mx,my=tx+L*.55*math.cos(a),ty+L*.55*math.sin(a)-L*.10; ex,ey=tx+L*math.cos(a),ty+L*math.sin(a)*.72+L*.24; u=np.linspace(0,1,9)[:,None]; P_=(1-u)**2*np.array([tx,ty])+2*u*(1-u)*np.array([mx,my])+u*u*np.array([ex,ey]); d=np.gradient(P_,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); nn=np.c_[-d[:,1],d[:,0]]; wd=L*.10*np.sin(np.clip(u[:,0]*1.02+.03,0,1)*np.pi)**.6; cv.drawPath(poly(np.vstack([P_+nn*wd[:,None],(P_-nn*wd[:,None])[::-1]]),True),fill(shade2(col,.10*r.randn()))); cv.drawPath(poly(P_),stroke(rim,max(.6,h*.007),.40))
    date and [cv.drawCircle(tx+h*.05*math.cos(i*1.3),ty+h*(.05+.02*(i%3)),h*.022,fill('#C9702E')) for i in range(7)]
def acacia(cv,x,y,h,col='#3E6446',seed=1,rim='#FFDFA8'):
    r=np.random.RandomState(seed); W_=h*1.5
    for a,b,w in (((x,y),(x-h*.03,y-h*.42),.060),((x-h*.03,y-h*.40),(x-h*.34,y-h*.80),.034),((x-h*.03,y-h*.40),(x+h*.32,y-h*.82),.034),((x-h*.02,y-h*.46),(x-h*.05,y-h*.86),.028),((x-h*.16,y-h*.60),(x-h*.10,y-h*.86),.02),((x+h*.14,y-h*.61),(x+h*.08,y-h*.86),.02)): cv.drawPath(spline([a,((a[0]+b[0])/2+h*.03,(a[1]+b[1])/2),b]),stroke('#4A3426',h*w))
    for i in range(60): u=r.rand()*2-1; v=(1-u*u)**.5; X=x+u*W_*.46; Y=y-h*(.84+.13*v*r.rand()); s_=h*(.055+.06*r.rand()); cv.drawOval(skia.Rect.MakeLTRB(X-s_*1.5,Y-s_*.55,X+s_*1.5,Y+s_*.55),fill(shade2(col,-.25+.55*(y-h*.84-Y)/(h*.13)),.95))
    for i in range(26): u=r.rand()*2-1; X=x+u*W_*.44; Y=y-h*(.86+.12*(1-u*u)**.5); cv.drawOval(skia.Rect.MakeLTRB(X-h*.05,Y-h*.014,X+h*.05,Y+h*.006),fill(rim,.45))
def karst(cv,pts,base,c0,c1,seed=1):
    """steep green rocks that stand in the sea: pts=[(x,width,height)…]"""
    r=np.random.RandomState(seed)
    for x,w,h in pts: q=[(x-w/2,base),(x-w*.46,base-h*.40),(x-w*.36,base-h*.74),(x-w*.12,base-h*.97),(x+w*.10,base-h),(x+w*.32,base-h*.80),(x+w*.44,base-h*.42),(x+w/2,base)]; p=spline([(a+w*.03*r.randn(),b) for a,b in q]); p.close(); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((x-w/2,0),(x+w/2,0),[c0,c1]))); cv.save(); cv.clipPath(p,True); cv.drawRect(skia.Rect.MakeLTRB(x-w,base-h*.36,x+w,base),skia.Paint(Shader=lin((0,base-h*.36),(0,base),[('#FFD9A6',0.),('#FFD9A6',.42)]))); [cv.drawLine(x-w/2+w*r.rand(),base-h*r.rand(),x-w/2+w*r.rand(),base-h*r.rand()*.6,stroke('#0E2A30',1.2,.10)) for _ in range(14)]; cv.restore()
