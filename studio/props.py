"""Things for a table, ready to be written on. Every one is a Thing: move it, turn it, light it."""
from .stage import *
from . import tex
import re
GOLD='#E6BC5C'; STEEL='#C9CDD2'; INK='#13231F'
def rrpath(x,y,w,h,r): p=skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(float(x),float(y),float(w),float(h)),float(r),float(r)); return p
def cpath(x,y,r): p=skia.Path(); p.addCircle(float(x),float(y),float(r)); return p
def brushed(th,m,ax=.1,ay=9.,k=.22,seed=5): th.H+=(tex.fb(th.ph,th.pw,sc=8,oc=4,seed=seed,ax=ax,ay=ay)-.5)*k*(m>127); return th
# ---- paper
def sheet(w,h,col='#F3ECDC',lines=0,top=170,margin=0,r=6,thick=1.6,q=1.5,seed=3,age=.35,wave=1.8,rule='#8DA79C',**k):
    """a sheet of paper; lines = distance of the ruled lines"""
    t=Thing(w,h,q,**k); C,H_=tex.paper(w,h,q,col,seed,age,wave); m=t.solid(rrpath(1,1,w-2,h-2,r),thick,1.,'bevel',tex=C,rough=.86); t.H+=H_*(m>127)
    if lines:
        def f(cv):
            y=top
            while y<h-60: cv.drawLine(40,y,w-40,y,stroke(rule,2.2,.55)); y+=lines
            if margin: cv.drawLine(margin,0,margin,h,stroke('#B4553F',1.8,.45))
        t.draw(f,m)
    return t
def stack(t,n=5,step=3.2,over=7.):
    """the edges of many sheets under a thing: call it with the sheet, returns the block to put below"""
    b=Thing(t.w+2*over,t.h+2*over,t.q,t.x,t.y,t.rot,0.); r=np.random.RandomState(4)
    for i in range(n): d=over*i/n; b.solid(rrpath(d+r.rand()*1.5,d+r.rand()*1.5,b.w-2*d-2*r.rand(),b.h-2*d-2*r.rand(),6),step*(i+1),.8,'bevel',col=('#E9E0CB','#DDD2B8','#EFE7D5')[i%3],rough=.9)
    return b
# ---- handwriting: single-line letters written by a nib
_PF={}
def penfont(n):
    if n in _PF: return _PF[n]
    s=open(os.path.join(HERE,'..','pen',n+'.svg'),encoding='utf8').read(); up=float(re.search(r'units-per-em="([\d.]+)"',s).group(1)); d0=float(re.search(r'<font[^>]*horiz-adv-x="([\d.]+)"',s).group(1)); G_={}
    for m in re.finditer(r'<glyph\b([^>]*)/?>',s,re.S):
        t=m.group(1); u=re.search(r'unicode="([^"]*)"',t); d=re.search(r'\bd="([^"]*)"',t,re.S); x=re.search(r'horiz-adv-x="([\d.]+)"',t)
        if u:
            k=u.group(1); k=chr(int(k[3:-1],16)) if k.startswith('&#x') else {'&quot;':'"','&amp;':'&','&lt;':'<','&gt;':'>','&apos;':"'"}.get(k,k)
            if len(k)==1: G_[k]=(d.group(1) if d else '',float(x.group(1)) if x else d0)
    _PF[n]=(up,G_); return _PF[n]
def flat(p,step):
    """a path as polylines with even steps"""
    o=[]; m=skia.PathMeasure(p,False)
    while True:
        L=m.getLength()
        if L>0: n=max(2,int(L/step)+1); o.append(np.array([[*(lambda q:(q.x(),q.y()))(m.getPosTan(L*i/(n-1))[0])] for i in range(n)]))
        if not m.nextContour(): break
    return o
def hand(txt,size=100.,font='EMSAllure',step=1.6,join=.05):
    """-> strokes in writing order (points in units, baseline 0), width"""
    up,G_=penfont(font); x=0; S_=[]; txt=str(txt)
    for a,b in (('’',"'"),('‘',"'"),('“','"'),('”','"'),('–','-'),('—','-'),('…','...')): txt=txt.replace(a,b)
    for i_,ch in enumerate(txt):
        if i_ and txt[i_-1]=='w' and ch in 'lbdhk': x+=up*.12      # so that a w does not melt into a tall letter
        if ch=='€' and '€' not in G_:      # a C with two strokes
            for q in flat(svgp(G_['C'][0]),step*up/size): S_.append(np.c_[q[:,0]+x,-q[:,1]]*size/up)
            w_=G_['C'][1]; S_+=[np.c_[np.linspace(x-w_*.10,x+w_*.62,16),np.full(16,-y_)]*size/up for y_ in (up*.30,up*.42)]; x+=w_; continue
        if ch not in G_: x+=up*.3; continue
        d,adv=G_[ch]
        if d:
            for q in flat(svgp(d),step*up/size): S_.append(np.c_[q[:,0]+x,-q[:,1]]*size/up)
        x+=adv
    O=[]
    for q in S_:
        if O and np.hypot(*(O[-1][-1]-q[0]))<join*size: O[-1]=np.vstack([O[-1],q])
        else: O.append(q)
    from scipy.ndimage import gaussian_filter1d as gf
    return [np.c_[gf(q[:,0],1.4,mode='nearest'),gf(q[:,1],1.4,mode='nearest')] if len(q)>8 else q for q in O],x*size/up
class Ink:
    """writing that appears on a thing while it is written. strokes: points in units of the thing; from t0 for d seconds"""
    def __init__(s,th,strokes,t0,d,w=5.,col=INK,nib=.38,ang=42.,gap=.10,k=.94,wet=.9,rough=.5):
        s.th,s.t0,s.d,s.col,s.k,s.wet=th,t0,d,bgr8(col).astype(np.float32),k,wet; s.S=strokes; L=[float(np.hypot(*np.diff(q,axis=0).T).sum())+1e-3 for q in strokes]; tot=sum(L); air=gap*tot/max(1,len(L)); full=tot+air*(len(L)-1); a=0; s.T=[]
        for l in L: s.T.append((a/full,(a+l)/full)); a+=l+air
        P_=np.vstack(strokes); m=w*2+4; x0,y0,x1,y1=P_[:,0].min()-m,P_[:,1].min()-m,P_[:,0].max()+m,P_[:,1].max()+m; q=th.q; s.i0,s.j0=int(max(0,x0*q)),int(max(0,y0*q)); s.i1,s.j1=int(min(th.pw,x1*q)),int(min(th.ph,y1*q)); W_,H_=s.i1-s.i0,s.j1-s.j0; a=np.zeros((H_,W_,4),np.uint8); sf,cv=on(a); s.R=np.full((H_,W_),9.,np.float32); r=np.random.RandomState(7)
        L_={id(p):l for p,l in zip(strokes,L)}
        for p,(u0,u1) in zip(strokes,s.T):
            p_=p*q-[s.i0,s.j0]; n=len(p_); dv=np.gradient(p_,axis=0) if n>2 else np.repeat((p_[-1:]-p_[:1]),n,0); an=np.degrees(np.arctan2(dv[:,1],dv[:,0])); wd=w*q*(nib+(1-nib)*np.abs(np.sin(np.radians(an+ang))))*(1+.10*np.sin(np.arange(n)*.11+r.rand()*6)); e=np.minimum(np.arange(n),np.arange(n)[::-1])/max(3,w*q*.8); wd=wd*np.clip(.55+.45*e,.55,1) if n>4 and L_[id(p)]>w*1.2 else np.full(n,w*q*1.22)      # a dot is round and as thick as the line
            cv.drawPath(ribbon(p_,wd),fill('#FFFFFF')); [cv.drawCircle(float(p_[i,0]),float(p_[i,1]),float(wd[i]/2),fill('#FFFFFF')) for i in (0,-1)]
            for i in range(n-1): v=u0+(u1-u0)*(i+1)/n; cv2.line(s.R,tuple(int(c) for c in p_[i]),tuple(int(c) for c in p_[i+1]),float(v),int(w*q*1.6)+2) if s.R[int(clamp(p_[i,1],0,H_-1)),int(clamp(p_[i,0],0,W_-1))]>v else None
        sf.flushAndSubmit(); n=tex.fb(max(8,H_),max(8,W_),sc=24,oc=3,seed=9); s.A=a[...,3].astype(np.float32)/255*(.86+.14*n); s.E=np.clip(s.A-cv2.GaussianBlur(s.A,(0,0),w*q*.16),0,1); s.done=False
    def prog(s,t): return clamp((t-s.t0)/s.d)
    def tip(s,t):
        """where the nib is, and whether it touches"""
        u=s.prog(t)
        for i,(p,(a,b)) in enumerate(zip(s.S,s.T)):
            if u<=b or i==len(s.S)-1:
                if u>=a: k=(clamp((u-a)/(b-a)))*(len(p)-1); j=int(k); q=p[min(j,len(p)-1)]*(1-(k-j))+p[min(j+1,len(p)-1)]*(k-j); return q,0.
                p0=s.S[i-1][-1]; b0=s.T[i-1][1]; k=smooth((u-b0)/max(1e-6,a-b0)); return p0*(1-k)+p[0]*k,math.sin(math.pi*k)
        return s.S[-1][-1],0.
    def put(s,C,M,t):
        u=s.prog(t)
        if u<=0: return
        R=(slice(s.j0,s.j1),slice(s.i0,s.i1)); g=np.clip((u-s.R)/.004+.5,0,1) if u<1 else 1.; a=(s.A*g*s.k)[...,None]; C[R]=(C[R]*(1-a)+s.col*(1-.25*s.E[...,None])*a+.5).astype(np.uint8)
        if s.wet>0:
            w=np.clip(1-(t-(s.t0+s.R*s.d))/s.wet,0,1)*(s.A>.4)*g
            if w.max()>.02: m=M[R]; m[...,3]=np.maximum(m[...,3],(w*52).astype(np.uint8)); m[...,0]=np.where(w>.05,120,m[...,0]); M[R]=m
class Page:
    """keeps a thing up to date with what is written, stamped or coloured on it"""
    def __init__(s,th,*marks): s.th,s.marks=th,list(marks); s.C0,s.M0=th.C.copy(),th.M.copy(); s.H0=th.H.copy() if any(hasattr(m,'high') for m in marks) else None; s.key=None; th.up=s.up
    def add(s,*m): s.marks+=m; s.key=None; return m[0]
    def up(s,t):
        k=tuple(round(m.prog(t),4) if t<m.t0+m.d+1.2 else 2. for m in s.marks)
        if k==s.key and all(x in (0.,2.) for x in k): return
        s.key=k; s.th.C=s.C0.copy(); s.th.M=s.M0.copy(); [m.put(s.th.C,s.th.M,t) for m in s.marks]
        if s.H0 is not None: s.th.H=s.H0.copy(); [m.high(s.th.H,t) for m in s.marks if hasattr(m,'high')]
        s.th.mip=None
class Print:
    """an inked stamp or a painted colour that comes at once (or grows from a point). im = alpha map in thing units box x,y,w,h"""
    def __init__(s,th,box,alpha,t0,d=.12,col='#9A2B1E',k=.86,grow=None,seed=3,rag=.35,sm=.5):
        s.th,s.t0,s.d,s.k=th,t0,d,k; x,y,w,h=[int(round(v*th.q)) for v in box]; s.R=(slice(max(0,y),min(th.ph,y+h)),slice(max(0,x),min(th.pw,x+w))); a=cv2.resize(alpha,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255; a=a[max(0,-y):h-max(0,y+h-th.ph),max(0,-x):w-max(0,x+w-th.pw)]; H_,W_=a.shape; n=tex.fb(H_,W_,sc=max(4,W_//14),oc=4,seed=seed); s.A=a*np.clip(1-rag*np.clip((n-.42)*4,0,1),0,1); s.col=np.asarray(col if not isinstance(col,str) else bgr8(col),np.float32); s.col=s.col if s.col.ndim==1 else s.col[max(0,-y):h-max(0,y+h-th.ph),max(0,-x):w-max(0,x+w-th.pw)]; s.g=None; s.sm=sm
        if grow is not None: yy,xx=np.mgrid[0:H_,0:W_].astype(np.float32); gx,gy=(grow[0]*th.q-s.R[1].start),(grow[1]*th.q-s.R[0].start); d_=np.hypot(xx-gx,yy-gy); d_/=d_[a>.02].max() if (a>.02).any() else 1; s.g=d_*.75+tex.fb(H_,W_,sc=5,oc=4,seed=seed+1)*.5
    def prog(s,t): return clamp((t-s.t0)/s.d)
    def put(s,C,M,t):
        u=s.prog(t)
        if u<=0: return
        a=s.A*s.k*(u if s.g is None else np.clip((u*1.35-s.g)/.16,0,1)); C[s.R]=(C[s.R].astype(np.float32)*(1-a[...,None])+(s.col if s.col.ndim==1 else s.col)*a[...,None]*(1 if s.sm==0 else 1)+.5).astype(np.uint8) if s.sm!=2 else (C[s.R].astype(np.float32)*(1-a[...,None]*(1-s.col/255.))+.5).astype(np.uint8)
# ---- metal and glass
def letters(txt,size,font='bricolage-grotesque-800',col=GOLD,top=26,edge=11,rough=.22,metal=1.,q=2.,track=0.,**k):
    """words as real bodies"""
    w=tw(txt,font,size,track)+60; h=size*1.25; t=Thing(w,h,q,**k); m=t.solid(tpath(txt,font,size,w/2,size*.95,'c',track),top,edge,'bevel',col=col,rough=rough,metal=metal); return brushed(t,m,k=.16) if metal>.5 else t
def turned(n,prof,q=2.,col=GOLD,rough=.2,metal=1.,coat=0.,**k):
    """a round thing seen from above; prof: [(radius, height)...] from the middle to the rim (units)"""
    t=Thing(n,n,q,**k); y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32); r=np.hypot(x-t.pw/2+.5,y-t.ph/2+.5)/q; R,Z=zip(*prof); t.H=np.interp(r,R,Z).astype(np.float32)*(r<R[-1]); m=(np.clip((R[-1]-r)*q+.5,0,1)*255).astype(np.uint8); t.A=m; t.C[:]=bgr8(col); t.mat(None,rough,metal,0,coat); t.R=r; return t
def rod(L,prof,q=2.,**k):
    """a turned thing lying down (pen, candle, bottle). prof: [(x, radius, colour, rough, metal, coat)...] from the tip; colour and material hold until the next entry"""
    rm=max(p[1] for p in prof); t=Thing(L+8,2*rm+8,q,**k); x=(np.arange(t.pw)/q-4).astype(np.float32); r=np.interp(x,[p[0] for p in prof],[p[1] for p in prof]).astype(np.float32); r[(x<0)|(x>L)]=0; y=np.abs((np.arange(t.ph)-t.ph/2+.5)/q)[:,None].astype(np.float32); in_=np.clip((r[None]-y)*q+.5,0,1); t.A=(in_*255).astype(np.uint8); t.H=np.sqrt(np.maximum(r[None]**2-y**2,0))*(r>0); t.r=r; ix=np.clip(np.searchsorted([p[0] for p in prof],x,side='right')-1,0,len(prof)-1)
    for i,p in enumerate(prof): c=ix==i; t.C[:,c]=bgr8(p[2]); t.M[:,c]=[int(v*255) for v in (p[3],p[4],0,p[5])]
    return t
def fountain_pen(body='#0D3B2F',L=820.):
    g=GOLD; p=[(0,1.,g,.22,1,0),(6,3.2,g,.22,1,0),(40,12,g,.22,1,0),(78,17,g,.22,1,0),(92,17.5,'#101312',.25,0,.8),(150,20,'#101312',.25,0,.8),(196,24,'#101312',.25,0,.8),(200,27,g,.18,1,0),(216,27,body,.2,0,1),(330,30.5,body,.2,0,1),(470,31,body,.2,0,1),(560,30,g,.18,1,0),(574,31.5,g,.18,1,0),(580,31,body,.2,0,1),(760,26,body,.2,0,1),(790,24,g,.18,1,0),(806,20,g,.18,1,0),(820,8,g,.18,1,0)]; t=rod(L,p,2.); q=t.q; m=t.pw; y0=t.ph/2
    for x0,x1,w_ in ((12,66,1.1),): i0,i1=int((x0+4)*q),int((x1+4)*q); t.C[int(y0-w_*q/2):int(y0+w_*q/2)+1,i0:i1]=(20,26,30); t.M[int(y0-w_*q/2):int(y0+w_*q/2)+1,i0:i1,1]=0
    cv2.circle(t.C,(int(70*q),int(y0)),int(3.4*q),(18,22,26),-1,cv2.LINE_AA); t.H[:,:int(92*q)]*=.45; return t
def held(th,tip,az=-38.,el=40.,lift=0.):
    """a rod held in a hand: tip = (x,y) on the surface, az = direction of its tail (degrees), el = how steep"""
    a,e=math.radians(az),math.radians(el); X=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]); Y=np.array([-math.sin(a),math.cos(a),0.]); O=np.array([tip[0],tip[1],2.5+lift]); L,w=th.w,th.h; return np.array([[O+X*(u*L-4)+Y*(v-.5)*w for u in np.linspace(0,1,7)] for v in (0,1)])
def phone(w=1080,h=1920,body='#14181A',q=1.,bez=30,rim='#8E9A96',rough=.26,coat=.34,gloss=1.,**k):
    """a phone as large as the film: its screen is the full frame. the screen is thing units (o,o)-(o+w,o+h)"""
    o=bez+16; t=Thing(w+2*o,h+2*o,q,**k); t.solid(rrpath(0,0,t.w,t.h,118),30,18,'bevel',col=rim,rough=rough,metal=1.); t.solid(rrpath(14,14,t.w-28,t.h-28,106),31,3,'bevel',col='#050708',rough=.12,coat=gloss); t.scr=rrpath(o,o,w,h,78); t.sm=t.solid(t.scr,31,.5,'bevel',col='#000000',rough=.12,emit=1.,coat=coat); t.o=o
    t.solid(rrpath(-2,430,10,150,5),20,4,'bevel',col=rim,rough=max(.3,rough),metal=1.); t.S0=t.C.copy(); t.sk=(t.sm.astype(np.float32)/255)[...,None]
    def show(fr):
        """fr: what the screen shows now"""
        W_,H_=int(w*q),int(h*q); f=fr if fr.shape[:2]==(H_,W_) else cv2.resize(fr,(W_,H_),interpolation=cv2.INTER_AREA); i=int(o*q); R=(slice(i,i+H_),slice(i,i+W_)); a=t.sk[R]; t.C[R]=(t.S0[R]*(1-a)+f[...,:3]*a+.5).astype(np.uint8); t.mip=None
    t.show=show; return t
# ---- a year, a day, an hour
def calendar(n,w=900,h=1120,top='ka haray sanadka',word_='maalmood',col='#0B3D2E',num='playfair-display-700',q=1.6,seed=5,bar=GOLD,**k):
    """one sheet of a tear-off calendar"""
    t=sheet(w,h,'#F6F0E2',q=q,seed=seed,age=.25,wave=2.4,thick=1.2,**k)
    def f(cv):
        cv.drawRect(skia.Rect.MakeXYWH(54,150,w-108,h-206),stroke(col,3.2,.9)); cv.drawRect(skia.Rect.MakeXYWH(66,162,w-132,h-230),stroke(col,1.2,.8))
        text(cv,top.upper(),'hanken-grotesk-700',fit(top.upper(),'hanken-grotesk-700',35,w-250,.20),w/2,232,fill(col,.95),'c',.20); cv.drawLine(w/2-150,262,w/2+150,262,stroke(col,1.6,.8))
        z=fit(str(n),num,640,w-210,-.02); text(cv,str(n),num,z,w/2,262+(h-262-250)/2+capheight(num,z)/2+18,fill(col,.97),'c',-.02)
        text(cv,word_,'playfair-display-500i',fit(word_,'playfair-display-500i',112,w-230),w/2,h-128,fill(col,.95),'c')
        for sx in (-1,1): x=w/2+sx*(w/2-104); [cv.drawCircle(x,h-104,r_,stroke(col,1.4,.8)) for r_ in (9,15)]
    t.draw(f,t.A); return t
def calendar_base(t,body='#0D3B2F'):
    """block, clamp and board under a calendar sheet -> things from below to above"""
    b=Thing(t.w+120,t.h+190,1.5,t.x,t.y-14,t.rot,0.); C,H_,M_=tex.wood('#6B3D1E','#331A0B',seed=8); C=tex.cut(C,b.ph,b.pw); m=b.solid(rrpath(2,2,b.w-4,b.h-4,26),20,9,'bevel',tex=C,rough=.30,coat=.35); b.H+=tex.cut(H_,b.ph,b.pw)*.5*(m>127); s_=stack(t,7,4.2,6.); s_.z=20.
    c=Thing(t.w+46,118,2.,t.x,t.y-t.h/2+34,t.rot,50.); m=c.solid(rrpath(2,2,c.w-4,c.h-4,16),20,14,'bevel',col=GOLD,rough=.24,metal=1.); brushed(c,m,9.,.1,.18)
    for x in (70,c.w-70): c.solid(cpath(x,59,25),27,7,'bevel',col='#F0D08A',rough=.2,metal=1.); c.solid(rrpath(x-19,56,38,6,2),23,1,'bevel',col='#5C4218',rough=.4,metal=1.)
    return b,s_,c
def tear(t,k,seed=1):
    """net of a sheet that is torn off and flies away: k 0..1; None before and after"""
    if k<=0 or k>=1: return None
    m,n=15,9; v,u=np.mgrid[0:1:m*1j,0:1:n*1j]; X,Y=(u-.5)*t.w,(v-.5)*t.h; a=math.radians(t.rot); e=smooth(min(1,k*1.9)); g=max(0.,k-.30)/.70; up_=(v**1.7)*(250*e)+40*e; bend=60*math.sin(k*7+1)*np.sin(u*3.1+v*2)*e; Z=t.z+2+up_+bend*v+g*900*(.5+.5*(1-v))*g; Y=Y-(v**2)*150*e*(1-.3*g); r=math.radians(-34*g-6*e); cx,cy=-g*g*2300-60*e,-g*1150-30*e; X2=X*math.cos(r)-Y*math.sin(r)+cx; Y2=X*math.sin(r)+Y*math.cos(r)+cy; return np.stack([t.x+X2*math.cos(a)-Y2*math.sin(a),t.y+X2*math.sin(a)+Y2*math.cos(a),Z],-1)
def watch(d=760,q=2.,col=GOLD,dial='#F7F3E8',**k):
    """an open pocket watch; hands are made with watch_hand"""
    R=d/2; t=turned(d+4,[(0,20),(R*.80,20),(R*.815,24),(R*.83,44),(R*.88,54),(R*.93,50),(R*.975,34),(R,6)],q,col,.17,1.,**k); t.w=t.h=d+4; c=t.w/2
    m=t.mask(cpath(c,c,R*.812)); kk=(m.astype(np.float32)/255)[...,None]; t.C=(t.C*(1-kk)+bgr8(dial)*kk).astype(np.uint8); t.mat(m,.32,0.,0.,1.); y,x=np.mgrid[0:t.ph,0:t.pw].astype(np.float32); t.H+=np.where(t.R<R*.80,1.6*np.sqrt(np.clip(1-(t.R/(R*.80))**2,0,1)),0)
    def f(cv):
        for i in range(60):
            a=math.radians(i*6-90); r0,r1=(R*.70,R*.775) if i%5==0 else (R*.745,R*.775); cv.drawLine(c+r0*math.cos(a),c+r0*math.sin(a),c+r1*math.cos(a),c+r1*math.sin(a),stroke('#1C1712',4.2 if i%5==0 else 1.7,.95,cap='butt'))
        for r_ in (.785,.735): cv.drawCircle(c,c,R*r_,stroke('#1C1712',1.3,.8))
        for i in range(1,13): a=math.radians(i*30-90); z=R*.185; text(cv,str(i),'playfair-display-700',z,c+R*.575*math.cos(a),c+R*.575*math.sin(a)+z*.35,fill('#1C1712',.96),'c')
        y0=c+R*.285; cv.drawCircle(c,y0,R*.155,fill('#ECE5D3')); cv.drawCircle(c,y0,R*.155,stroke('#1C1712',1.6,.8)); [cv.drawLine(c+R*.125*math.cos(i*math.pi/6),y0+R*.125*math.sin(i*math.pi/6),c+R*.15*math.cos(i*math.pi/6),y0+R*.15*math.sin(i*math.pi/6),stroke('#1C1712',1.6,.8)) for i in range(12)]
    t.draw(f,m); return t
def crown(w,col=GOLD):
    """the winding crown and the ring of a watch lying next to it"""
    R=w.w/2; t=Thing(260,250,2.,w.x,w.y-R-92,w.rot,0.); m=t.solid(rrpath(104,150,52,100,10),30,12,'bevel',col=col,rough=.2,metal=1.); t.solid(rrpath(88,112,84,58,14),40,14,'bevel',col=col,rough=.22,metal=1.)
    for i in range(12): t.H[int(112*2):int(170*2),int((90+i*7)*2):int((90+i*7+2.4)*2)]-=5
    p=skia.Path(); p.addOval(skia.Rect.MakeLTRB(48,10,212,150)); q=skia.Path(); q.addOval(skia.Rect.MakeLTRB(74,34,186,134)); t.solid(skia.Op(p,q,skia.PathOp.kDifference_PathOp),24,12,'round',col=col,rough=.18,metal=1.); return t
def watch_hand(L,w,kind='breguet',col='#17191C',q=3.):
    """points along +x from its turning point, which is the middle of the thing"""
    t=Thing(2*L+12,max(40,w*8),q); c=(t.w/2,t.h/2); p=skia.Path(); p.addPath(ribbon_path([(-L*.20,0),(L*.62,0),(L,0)],[w*1.1,w,.8]));
    if kind=='breguet': o=skia.Path(); o.addCircle(L*.66,0,w*1.9); i=skia.Path(); i.addCircle(L*.66,0,w*1.15); p=skia.Op(p,o,skia.PathOp.kUnion_PathOp); p=skia.Op(p,i,skia.PathOp.kDifference_PathOp)
    o=skia.Path(); o.addCircle(0,0,w*1.7); p=skia.Op(p,o,skia.PathOp.kUnion_PathOp); t.solid(xform(p,1,1,*c),4,1.6,'bevel',col=col,rough=.2,metal=.6); return t
def ribbon_path(p,w): from_=np.array(p,float); return ribbon(from_,w)
def chain(pts,link=30,col=GOLD,z=0.,q=2.):
    """links along a way -> one thing"""
    P_=np.array(pts,float); g=spline([tuple(a) for a in P_]); m=skia.PathMeasure(g,False); L=m.getLength(); x0,y0=P_.min(0)-120; x1,y1=P_.max(0)+120; t=Thing(x1-x0,y1-y0,q,(x0+x1)/2,(y0+y1)/2,0.,z); n=int(L/(link*.70)); H0=t.H.copy()
    for i in range(n):
        a,b=m.getPosTan(L*(i+.5)/n); an=math.degrees(math.atan2(b.y(),b.x())); flat_=i%2; o=skia.Path(); hw=link*.5; hh=link*(.30 if flat_ else .13); o.addRoundRect(skia.Rect.MakeLTRB(-hw,-hh,hw,hh),hh,hh)
        if flat_: j=skia.Path(); r_=link*.105; j.addRoundRect(skia.Rect.MakeLTRB(-hw+2*r_,-hh+2*r_,hw-2*r_,hh-2*r_),max(1,hh-2*r_),max(1,hh-2*r_)); o=skia.Op(o,j,skia.PathOp.kDifference_PathOp)
        t.bit(xform(o,1,1,a.x()-x0,a.y()-y0,an),6 if flat_ else 9,link*.11,'round',col=col,rough=.2,metal=1.)
    return t
def handle(d=330,q=1.6,**k):
    """the wooden grip of a stamp, seen from above"""
    R=d/2; t=turned(d+4,[(0,250),(R*.30,246),(R*.52,226),(R*.60,196),(R*.60,120),(R*.66,96),(R*.98,90),(R,80)],q,'#7A4522',.26,0.,.8,**k); C,H_,_=tex.wood('#8A5028','#472410',seed=11,ring=.8); C=tex.cut(C,t.ph,t.pw,300,200); m=t.A[...,None].astype(np.float32)/255; t.C=(C*m).astype(np.uint8); b=(t.R>R*.62)&(t.R<R*.70); t.C[b]=bgr8(GOLD); t.M[b]=[50,255,0,0]; return t
def stamp_art(txt,w,h,font='sofia-sans-condensed-900',frame=True):
    """alpha map of a rubber stamp"""
    a=np.zeros((int(h*2),int(w*2),4),np.uint8); sf,cv=on(a); cv.scale(2,2); z=fit(txt,font,h*.72,w-90,.04)
    if frame: cv.drawRRect(rr(9,9,w-18,h-18,18),stroke('#FFFFFF',11)); cv.drawRRect(rr(25,25,w-50,h-50,9),stroke('#FFFFFF',3.4))
    text(cv,txt,font,z,w/2,h/2+capheight(font,z)/2,fill('#FFFFFF'),'c',.04); sf.flushAndSubmit(); return a[...,3]
# ---- more of a desk
def cup(d=370,col='#F2EEE4',drink='#2A1408',rim=GOLD,q=1.6,**k):
    """a cup of coffee on its saucer, seen from above -> saucer, cup"""
    R=d/2; s_=turned(d*1.75,[(0,10),(R*.70,10),(R*.86,14),(R*1.60,30),(R*1.70,33),(R*1.74,26)],q,col,.22,0.,.9,**k); b=(s_.R>R*1.64); s_.C[b]=bgr8(rim); s_.M[b]=[46,255,0,0]
    c=turned(d+4,[(0,122),(R*.86,122),(R*.875,126),(R*.90,158),(R*.95,163),(R*.985,156),(R,60)],q,col,.2,0.,.9,**k); m=c.R<R*.866; y,x=np.mgrid[0:c.ph,0:c.pw].astype(np.float32); n=tex.fb(c.ph,c.pw,sc=5,oc=5,seed=12); e=np.clip((c.R/(R*.866)-.80)/.2,0,1)**2; f=np.clip(e*.9+.55*np.clip(n-.52,0,1)*2.2,0,1)[...,None]; D=bgr8(drink)*(1-f)+bgr8('#A8703A')*f; c.C[m]=D[m]; c.M[m]=[24,0,0,255]; b=(c.R>R*.935)&(c.R<R*.975); c.C[b]=bgr8(rim); c.M[b]=[46,255,0,0]; h_=Thing(190,130,q,**k); o=skia.Path(); o.addOval(skia.Rect.MakeLTRB(-40,18,150,112)); i=skia.Path(); i.addOval(skia.Rect.MakeLTRB(-20,38,122,92)); h_.solid(skia.Op(o,i,skia.PathOp.kDifference_PathOp),120,14,'round',col=col,rough=.2,coat=.9); a=math.radians(k.get('rot',0)); h_.x,h_.y=c.x+math.cos(a)*(R+62),c.y+math.sin(a)*(R+62); return s_,h_,c
def spectacles(w=620,col=GOLD,q=2.,**k):
    """folded glasses with thin rims"""
    t=Thing(w,w*.52,q,**k); r=w*.185; y=w*.33
    def ring(x): a=skia.Path(); a.addRoundRect(skia.Rect.MakeLTRB(x-r*1.12,y-r*.92,x+r*1.12,y+r),r*.85,r*.85); b=skia.Path(); b.addRoundRect(skia.Rect.MakeLTRB(x-r*1.12+7,y-r*.92+7,x+r*1.12-7,y+r-7),r*.8,r*.8); return skia.Op(a,b,skia.PathOp.kDifference_PathOp),b
    for x in (w*.27,w*.73): o,i=ring(x); m=t.mask(i); t.A=np.maximum(t.A,(m*.16).astype(np.uint8)); t.C[m>127]=bgr8('#DDEBE6'); t.M[m>127]=[20,0,0,255]; t.H[m>127]=12
    st=lambda pts,wd: ribbon(np.array([[*(lambda q_:(q_.x(),q_.y()))(m_.getPosTan(m_.getLength()*j/40)[0])] for m_ in [skia.PathMeasure(spline(pts),False)] for j in range(41)]),np.full(41,wd))
    for p,h in ((st([(w*.27+r*1.0,y-r*.25),(w*.5,y-r*.55),(w*.73-r*1.0,y-r*.25)],8.),18),(st([(w*.07,y-r*.3),(w*.12,y-r*1.25),(w*.45,y-r*1.45),(w*.80,y-r*1.32)],8.),14),(st([(w*.93,y-r*.3),(w*.87,y-r*1.05),(w*.55,y-r*1.22),(w*.22,y-r*1.1)],8.),20)): t.solid(p,h,4,'round',col=col,rough=.2,metal=1.)
    for x in (w*.27,w*.73): t.solid(ring(x)[0],16,3.5,'round',col=col,rough=.18,metal=1.)
    return t
def cross(x,y,s,w=1.,seed=0):
    """two quick strokes of a red pencil"""
    r=np.random.RandomState(seed); j=lambda:(r.rand()-.5)*s*.28; f=lambda a,b:np.c_[np.linspace(a[0],b[0],26),np.linspace(a[1],b[1],26)]+np.c_[np.sin(np.linspace(0,3,26))*s*.06,np.cos(np.linspace(0,3,26))*s*.05]; return [f((x-s+j(),y-s*.8+j()),(x+s+j(),y+s*.8+j())),f((x+s+j(),y-s*.85+j()),(x-s+j(),y+s*.85+j()))]
def box_(x,y,s): return [np.vstack([np.c_[np.linspace(x,x+s,14),np.linspace(y,y+1.5,14)],np.c_[np.linspace(x+s,x+s-1,14),np.linspace(y+1.5,y+s,14)],np.c_[np.linspace(x+s-1,x+1,14),np.linspace(y+s,y+s-1,14)],np.c_[np.linspace(x+1,x-1,14),np.linspace(y+s-1,y-3,14)]])]
# ---- small videos for the screens of phones
def clip(n,cols=('#0B3D2E','#1F6B52','#E6BC5C','#F6EFDF','#07110E'),w=540,h=960):
    a,s,cv=(lambda A:(A,)+on(A))(np.zeros((h,w,4),np.uint8)); r=np.random.RandomState(n+3); D,G,O,Wh,K=cols; d=n%8; bgs=[(G,D,K),(O,'#8A5A22','#2A1608'),('#2B3A38','#4C615C','#0E1514'),('#8FC7B0',G,D),('#123A44','#2C6E78','#06181C'),('#F0DFC0','#C49A5E','#4A3014'),('#081A1C','#0F3D40','#030A0B'),('#17454E','#E8B866','#0A1C20')][d]; cv.drawRect(skia.Rect.MakeWH(w,h),skia.Paint(Shader=lin((0,0),(w*.6,h),list(bgs),[0,.45,1])))
    from vpf import shapes as Z
    if d in (0,1,5):
        cv.drawCircle(w/2,h*.38,300,skia.Paint(Shader=rad((w/2,h*.38),300,[('#FFFFFF',.38),('#FFFFFF',0)]))); p=Z.get('bust' if d!=1 else 'qof:naag',n).area(); z=h*(.50 if d!=1 else .95); p=xform(p,z,z,w/2,h*(1.02 if d!=1 else 2.0)); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((0,h*.3),(0,h),[cmix(K,bgs[1],.35),K]))); cv.drawPath(p,stroke('#FFE9C4',5,.35,MaskFilter=bmask(3)))
    elif d==2:
        c=(w/2,h*.38); cv.drawCircle(*c,176,fill('#F6EFDF',.96)); cv.drawCircle(*c,176,stroke(O,14)); [cv.drawLine(c[0]+150*math.sin(i*math.pi/6),c[1]-150*math.cos(i*math.pi/6),c[0]+(126 if i%3 else 112)*math.sin(i*math.pi/6),c[1]-(126 if i%3 else 112)*math.cos(i*math.pi/6),stroke(K,8,.9)) for i in range(12)]; cv.drawLine(*c,c[0]-26,c[1]-78,stroke(K,16)); cv.drawLine(*c,c[0]-18,c[1]-122,stroke('#9A2B1E',9)); cv.drawCircle(*c,13,fill(K))
    elif d==3:
        cv.drawRRect(rr(90,190,360,360,36),fill('#FFFFFF',.97)); cv.save(); cv.clipRRect(rr(90,190,360,360,36),True); cv.drawRect(skia.Rect.MakeXYWH(90,190,360,96),fill('#9A2B1E')); cv.restore(); [cv.drawCircle(150+i*80,238,11,fill('#FFFFFF',.9)) for i in range(4)]; [cv.drawCircle(128+(i%7)*47,330+(i//7)*46,14 if i<21 else 15,fill('#CFD8D3' if i<21 else O)) for i in range(31)]
    elif d==4:
        for i in range(6): cv.drawPath(poly([(0,h*(.30+.09*i)+40*math.sin(i*2.)),(w*.3,h*(.24+.09*i)),(w*.62,h*(.33+.09*i)),(w,h*(.25+.09*i)),(w,h),(0,h)],True),fill(cmix('#7FB9C0',K,min(1,.2+.15*i)),.9))
        cv.drawCircle(w*.68,h*.17,64,fill('#F6EFDF',.95))
    elif d==6:
        for cx,cy,R,c in ((170,280,150,'#FFFFFF'),(370,430,124,O),(250,600,92,'#7FD6B8')):
            for i in range(24): an=i*2*math.pi/24+r.rand()*.1; q=R*(.7+.3*r.rand()); cv.drawLine(cx+q*.35*math.cos(an),cy+q*.35*math.sin(an),cx+q*math.cos(an),cy+q*math.sin(an),stroke(c,5,.92)); cv.drawCircle(cx+q*1.08*math.cos(an),cy+q*1.08*math.sin(an),4.6,fill(c))
    else:
        cv.drawCircle(w/2,h*.33,112,skia.Paint(AntiAlias=True,Shader=rad((w/2,h*.33),112,['#FFF6E2','#F2C14E','#D8893A'],[0,.6,1]))); cv.drawPath(poly([(w*.44,h*.34),(w*.56,h*.34),(w*1.02,h),(-w*.02,h)],True),fill('#0B1A1C',.92)); [cv.drawPath(poly([(w/2-4-q*8,h*(.37+q*q*.11)),(w/2+4+q*8,h*(.37+q*q*.11)),(w/2+6+q*11,h*(.41+q*q*.135)),(w/2-6-q*11,h*(.41+q*q*.135))],True),fill('#FFFFFF',.9)) for q in (0,.9,1.6,2.1)]
    cv.drawRect(skia.Rect.MakeWH(w,h),skia.Paint(Shader=lin((0,h*.52),(0,h),[(K,0),(K,.86)]))); x=w-52; y=h*.60; p=skia.Path(); p.moveTo(x,y+30); p.cubicTo(x-42,y,x-20,y-32,x,y-10); p.cubicTo(x+20,y-32,x+42,y,x,y+30); cv.drawPath(p,fill('#FFFFFF',.95)); cv.drawRRect(rr(x-24,y+66,48,38,15),fill('#FFFFFF',.95)); cv.drawPath(poly([(x-22,y+176),(x+26,y+150),(x+6,y+192),(x,y+176)],True),fill('#FFFFFF',.95)); s.flushAndSubmit(); return a[...,:3].copy()
def scribble(x,y,L,h=46.,seed=0):
    """handwriting too small to read: loops that rise and fall like letters"""
    r=np.random.RandomState(seed); n=max(3,int(L/(h*.52))); P_=[]; X=x
    for i in range(n):
        up=h*(r.choice([.50,.55,.60,1.05,1.0],p=[.3,.25,.2,.15,.1])); dn=h*(.42 if r.rand()<.12 else 0); wd=h*(.42+.22*r.rand()); u=np.linspace(0,2*np.pi,15)[:-1]; lp=wd*.42*(1 if r.rand()<.65 else .1); P_.append(np.c_[X+wd*u/(2*np.pi)-lp*np.sin(u)+(1-np.cos(u))*up*.10,y-up*(1-np.cos(u))/2+dn*np.clip(np.sin(u),0,1)*(u>np.pi)]); X+=wd
    q=np.vstack(P_); from scipy.ndimage import gaussian_filter1d as gf
    m=skia.PathMeasure(spline([tuple(a) for a in q]),False); l=m.getLength(); k=int(l/2.2); return np.array([(lambda v:(v.x(),v.y()))(m.getPosTan(l*i/(k-1))[0]) for i in range(k)])
