# stuff.py - what things are made of: woods, cloths, wallpapers, tiles, bricks ... all drawn by numbers, seamless, with relief. A name is enough: g.box(..,'walnut').
import numpy as np, cv2, zlib
def _r(seed): return np.random.default_rng(seed)
def tn(n,s,o=4,seed=0,ax=(1,1)):   # seamless noise 0..1, s: size of the largest spots in pixels (ax: stretch of width and height)
    r=_r(seed); a=np.zeros((n,n),np.float32); k=1.; t=0
    for i in range(o):
        h=max(1,int(round(n/(s*ax[1])*2**i))); w=max(1,int(round(n/(s*ax[0])*2**i)))
        if h>n//2 or w>n//2: h,w=min(h,n//2),min(w,n//2)
        q=r.random((h,w)).astype(np.float32); q=np.pad(q,((2,2),(2,2)),'wrap'); b=cv2.resize(q,None,fx=n/w,fy=n/h,interpolation=cv2.INTER_CUBIC); y,x=int(round(2*n/h)),int(round(2*n/w)); a+=k*b[y:y+n,x:x+n]; t+=k; k*=.5
    return a/t
def wb(a,s): p=int(s*3)+2; return cv2.GaussianBlur(np.pad(a,((p,p),(p,p))+((0,0),)*(a.ndim-2),'wrap'),(0,0),s)[p:-p,p:-p]   # blur across the seam
def relief(h,k=1.):   # height (pixels) -> picture of normals
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*k; z=np.ones_like(h); l=np.sqrt(dx*dx+dy*dy+1); return np.clip((np.stack([-dx,dy,z],-1)/l[...,None]*.5+.5)*255+.5,0,255).astype(np.uint8)
def rgb(c): return np.array(c,np.float32)
def pic(a): return np.clip(a,0,255).astype(np.uint8)
def grid(n): y,x=np.mgrid[0:n,0:n].astype(np.float32)/n; return x,y
def mixc(a,b,w): w=np.asarray(w)[...,None]; return a*(1-w)+b*w
# ---------------------------------------------------------------- woods: grain runs along u (x of the picture)
WOOD=dict(oak=((176,132,84),(116,78,44)),walnut=((104,68,42),(46,28,17)),mahogany=((118,50,30),(52,18,11)),pine=((204,164,110),(158,108,62)),teak=((150,98,54),(84,48,24)),ebony=((44,33,28),(16,12,10)),cherry=((158,86,50),(92,42,23)),grey=((132,122,110),(78,70,62)))
def wood(kind='oak',n=1024,seed=0,boards=1):
    a,b=[rgb(c) for c in WOOD[kind]]; x,y=grid(n); r=_r(seed+5); w=tn(n,520,3,seed+1,(1.6,.35)); q=tn(n,300,4,seed+2,(2.6,.10)); f=tn(n,120,3,seed+3,(3.2,.022)); v=y*boards; k=np.floor(v).astype(int)%boards; sh=r.random(boards)[k]; ph=(r.random(boards)*7)[k]
    rings=.5+.5*np.sin(2*np.pi*((y*boards)*3.+w*3.4+ph)); rings=np.sign(rings-.5)*np.abs(rings*2-1)**1.4*.5+.5; g=np.clip(.50*rings+.75*(q-.25)+.30*(f-.35),0,1); c=mixc(a,b,g)*(1+.22*(sh-.5))[...,None]*(.90+.24*f)[...,None]; pore=(f>.62)*(f-.62)*4; c=c*(1-.35*np.clip(pore,0,1))[...,None]; h=-pore*1.4-.6*g
    if boards>1: e=np.abs(v-np.round(v))*n/boards; c=c*(1-.72*np.exp(-(e/1.7)**2))[...,None]; h=h-5*np.exp(-(e/2.)**2)
    return dict(c=pic(c),n=relief(wb(h,.7),.55),r=.40+.35*g,size=1.2)
def parquet(kind='oak',n=1024,seed=0,style='herring'):
    s=wood(kind,n,seed)['c'].astype(np.float32); W=wood(kind,n,seed+9)['c'].astype(np.float32); x,y=grid(n); r=_r(seed); m=8
    if style=='herring':   # planks of 1 to 4 laid as bones
        u,v=x*m,y*m; i,j=np.floor(u).astype(int),np.floor(v).astype(int); L=4; d=(i-j)%(2*L); hor=d<L; lx=np.where(hor,(d+(u-i)),(v-j)); 
        a=np.where(hor,d+(u-i),(2*L-1-d)+(v-j)); bb=np.where(hor,v-j,u-i); px=np.where(hor,i-d,i); py=np.where(hor,j,j-(2*L-1-d)); idk=((px%m)*31+(py%m)*17+hor*7)%97; e=np.minimum(np.minimum(a,L-a),np.minimum(bb,1-bb))*n/m; T=r.random((97,3)).astype(np.float32)
        sx=((a/L*.45+T[idk,0])*n).astype(np.float32)%n; sy=((bb*.11+T[idk,1])*n).astype(np.float32)%n; c=cv2.remap(s,sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)*(.80+.38*T[idk,2])[...,None]
    else:
        u,v=x*4,y*4; i,j=np.floor(u).astype(int),np.floor(v).astype(int); hor=(i+j)%2==0; fu,fv=u-i,v-j; a=np.where(hor,fu,fv); b=np.where(hor,fv,fu)*5; k=np.floor(b).astype(int); idk=(i*7+j*13+k*29+hor*3)%97; T=r.random((97,3)).astype(np.float32); bb=b-k; e=np.minimum(np.minimum(a*5,5-a*5),np.minimum(bb,1-bb))*n/20; sx=((a*.35+T[idk,0])*n).astype(np.float32)%n; sy=((bb*.08+T[idk,1])*n).astype(np.float32)%n; c=cv2.remap(s,sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)*(.80+.38*T[idk,2])[...,None]
    g=np.exp(-(e/1.3)**2); return dict(c=pic(c*(1-.62*g)[...,None]),n=relief(wb(-3.*g+T[idk,2]*1.2,.7),.5),r=.42+.2*tn(n,200,3,seed+4),size=1.05 if style=='herring' else 1.6)
# ---------------------------------------------------------------- cloth: size .20-.35 m, threads are seen near by
def weave(n=512,th=128,twill=False,seed=0):   # height of the threads
    x,y=grid(n); u,v=x*th,y*th; i,j=np.floor(u).astype(int),np.floor(v).astype(int); up=((i+j)%2==0) if not twill else ((i-j)%4<2); a=np.sin(np.pi*(u-i)); b=np.sin(np.pi*(v-j)); h=np.where(up,a*(.65+.35*b),b*(.65+.35*a)); r=_r(seed); h=h*(.8+.4*r.random(th)[i%th])*(.8+.4*r.random(th)[j%th]); return h.astype(np.float32),up,i,j
def cloth(kind='plain',col=(120,90,60),col2=None,col3=None,n=1024,seed=0):
    x,y=grid(n); c=rgb(col); c2=rgb(col2) if col2 is not None else c*.55; c3=rgb(col3) if col3 is not None else np.minimum(c*1.6+20,255); size=.30; fz=tn(n,26,3,seed+1); big=tn(n,400,3,seed+2)
    if kind in ('plain','linen','canvas'):
        h,up,i,j=weave(n,{'plain':170,'linen':120,'canvas':84}[kind],False,seed); r=_r(seed+3); sl=(tn(n,190,2,seed+5,(4,.03))+tn(n,190,2,seed+6,(.03,4))-1.)*(.5 if kind!='plain' else .28); o=c*(1+.20*(h-.6)+.16*sl+.08*(fz-.5))[...,None]
    elif kind=='twill': h,up,i,j=weave(n,170,True,seed); o=mixc(c,c2*.4+c*.6,(~up)*.55)*(1+.22*(h-.6)+.12*(fz-.5))[...,None]
    elif kind=='denim': h,up,i,j=weave(n,170,True,seed); o=mixc(c*.62,np.minimum(c*1.9+30,235),up*.34)*(1+.24*(h-.6)+.30*(tn(n,70,3,seed+7,(.05,3))-.5))[...,None]
    elif kind=='herringbone':
        h,_,i,j=weave(n,168,True,seed); w=12; z=((i//w)%2)*2-1; up=((i*z-j)%4<2); o=mixc(c,c2,(~up)*.75)*(1+.25*(h-.6)+.30*(fz-.5))[...,None]; h=h*.6+up*.4
    elif kind=='tweed':
        h,up,i,j=weave(n,140,False,seed); fl=tn(n,9,2,seed+8); o=mixc(c,c2,(~up)*.55)*(1+.25*(h-.6)+.22*(fz-.5))[...,None]; o=mixc(o,c3,np.clip((fl-.74)*8,0,1)*.55); o=mixc(o,c*.45,np.clip((.25-fl)*9,0,1)*.45)
    elif kind in ('plaid','check','tartan','windowpane'):
        h,up,i,j=weave(n,160,kind!='check',seed); P={'plaid':[(0,.5,.55),(.18,.03,.5),(.62,.10,.9),(.80,.02,1.)],'tartan':[(0,.30,.85),(.40,.04,.6),(.55,.18,.9),(.86,.03,1.)],'check':[(0,.5,.8)],'windowpane':[(.0,.035,.9)]}[kind]; k={'plaid':2,'tartan':2,'check':10,'windowpane':3}[kind]
        def bands(t): a=np.zeros((n,n,3),np.float32)+c; t=(t*k)%1; 
        def lay(t):
            a=np.zeros((n,n,3),np.float32)+c; t=(t*k)%1
            for q,(p,w,s) in enumerate(P): m=((t-p)%1)<w; a=np.where(m[...,None],a*(1-s)+(c2 if q%2==0 else c3)*s,a)
            return a
        o=np.where(up[...,None],lay(x),lay(y))*(1+.24*(h-.6)+.16*(fz-.5))[...,None]
    elif kind=='pinstripe': h,up,i,j=weave(n,170,True,seed); s=np.exp(-((((x*14)%1)-.5)*n/14/1.5)**2); o=mixc(c*(1+.2*(h-.6)+.12*(fz-.5))[...,None],c3,s*.75*(.6+.4*up))
    elif kind=='stripe': h,up,i,j=weave(n,160,False,seed); t=(x*9)%1; m=(t<.38)*1.+((t>.62)&(t<.70))*1.; o=mixc(c,c2,m)*(1+.22*(h-.6)+.12*(fz-.5))[...,None]
    elif kind=='corduroy': k=48; t=np.abs(np.sin(np.pi*x*k)); h=t**.7*3; o=c*(.45+.62*t**.8+.20*(fz-.5)+.10*(tn(n,14,2,seed+8,(.2,2.))-.5))[...,None]
    elif kind=='knit':
        k=52; u=x*k; i=np.floor(u); fu=u-i; v=y*k*.9+np.abs(fu-.5)*1.1; j=np.floor(v); fv=v-j; h=(np.sin(np.pi*np.clip(fv,0,1))**.6)*(np.sin(np.pi*fu)**.5)*3; o=c*(.52+.17*h+.22*(fz-.5))[...,None]
    elif kind=='velvet': h=fz*.5; o=c*(.82+.36*big+.14*(fz-.5))[...,None]
    elif kind=='towel': h=tn(n,12,2,seed+4)*3; o=c*(.70+.22*h*.5+.1*(fz-.5))[...,None]
    elif kind=='knitrib': k=40; t=np.abs(np.sin(np.pi*x*k)); h=t*3; o=c*(.55+.5*t+.2*(fz-.5))[...,None]
    o=o*(.95+.10*big)[...,None]; return dict(c=pic(o),n=relief(wb(h.astype(np.float32),.6),.75 if kind not in ('corduroy','knit','knitrib') else 1.1),size=size)
def leather(col=(92,46,24),n=1024,seed=0):
    r=_r(seed); m=46; g=np.stack(np.meshgrid(np.arange(m),np.arange(m)),-1).reshape(-1,2)+r.random((m*m,2))*.95; from scipy.spatial import cKDTree
    P=np.concatenate([g+np.array([a,b])*m for a in (-1,0,1) for b in (-1,0,1)]); x,y=grid(n); d,_=cKDTree(P).query(np.stack([x*m,y*m],-1).reshape(-1,2),k=2,workers=1); e=(d[:,1]-d[:,0]).reshape(n,n).astype(np.float32); h=np.clip(e*2.6,0,1)**.6; big=tn(n,360,4,seed+1); c=rgb(col); o=c*(.62+.36*h+.42*(big-.5)+.10*(tn(n,30,2,seed+2)-.5))[...,None]; return dict(c=pic(o),n=relief(wb(h*2.2,.8),.8),r=.62-.25*h+.2*(big-.5),size=.26)
# ---------------------------------------------------------------- walls
def _motif(n,cells,f):   # draws one cell with f(u,v) -> 0..1 (u,v -1..1), every second row half a step aside
    x,y=grid(n); v=y*cells[1]; j=np.floor(v); u=x*cells[0]+(j%2)*.5; i=np.floor(u); return f((u-i)*2-1,(v-j)*2-1)
def _aa(d,w): return np.clip(.5-d/w,0,1)   # soft inside of a signed distance
def _drop(u,v,cx,cy,a,L,w):   # a leaf: from (cx,cy) in direction a, length L, width w -> signed distance (about)
    c,s=np.cos(a),np.sin(a); p=(u-cx)*c+(v-cy)*s; q=-(u-cx)*s+(v-cy)*c; t=np.clip(p/L,0,1); return np.abs(q)-w*np.sin(np.pi*t**.75)*(1-.15*t)+np.where((p<0)|(p>L),np.minimum(np.abs(p),np.abs(p-L))+.02,0)
def _damask(u,v):
    u=np.abs(u); d=np.minimum.reduce([_drop(u,v,0,.78,-np.pi/2,1.05,.17)]+[_drop(u,v,.04,y0,a,L,w) for y0,a,L,w in ((.62,-.35,.55,.11),(.40,-.75,.66,.12),(.12,-1.02,.62,.11),(-.12,-1.22,.52,.09),(.70,.35,.40,.09))]); ring=np.abs(np.hypot(u/.80,(v-.02)/.98)-.93)-.045-.02*np.sin(np.arctan2(v,u)*14); e=np.hypot(u,v-.36)-.06; return np.maximum(_aa(d,.03),np.maximum(_aa(ring,.04)*.9,0))*(1-_aa(np.abs(d+.035)-.008,.02)*.7)*(1-_aa(e,.03))
def _fan(u,v): r=np.hypot(u,v-1); a=np.arctan2(u,1-v); d=np.minimum.reduce([np.abs(r-k)-.022 for k in (.95,.80,.62,.42)]); rays=np.abs(((a/np.pi*14)%1)-.5)*r*.45-.012; return np.maximum(_aa(d,.02),_aa(rays,.02)*((r<.62)&(r>.42)))
def _oval(u,v): r=np.hypot(u/.92,v/.98); return _aa(np.abs(r-.80)-.10,.03)+_aa(r-.44,.03)*.75-_aa(r-.22,.03)*.45
def _star(u,v):   # eight-pointed star and cross
    a=np.maximum(np.abs(u),np.abs(v)); b=(np.abs(u)+np.abs(v))/np.sqrt(2); s=np.minimum(a,b)-.62; return np.maximum(_aa(np.abs(s)-.03,.03),np.maximum(_aa(np.abs(np.minimum(a,b)-.36)-.018,.03)*.8,_aa(np.hypot(u,v)-.12,.03)*.8))
def _bloom(u,v): a=np.arctan2(v+.1,u); r=np.hypot(u,v+.1); p=r-.40*(1+.28*np.cos(5*a)); l=np.minimum(_drop(u,v,.05,.25,.7,.62,.10),_drop(u,v,-.05,.25,np.pi-.7,.62,.10)); st=np.abs(u-.10*np.sin(v*3))-.02+(v<.2)*.5; return np.maximum(_aa(p,.03)*(1-.5*_aa(np.abs(r-.13)-.02,.03)),np.maximum(_aa(l,.03),_aa(st,.03))*.8)
PAT=dict(damask=(_damask,(4,3)),fan=(_fan,(4,4)),oval=(_oval,(4,3)),star=(_star,(4,4)),bloom=(_bloom,(5,5)))
def wallpaper(kind='damask',col=(150,58,28),col2=(196,98,58),n=1024,seed=0,wear=.5):
    c,c2=rgb(col),rgb(col2); x,y=grid(n); f=tn(n,14,3,seed+1); b=tn(n,460,4,seed+2)
    if kind=='stripe': t=(x*6)%1; m=_aa(np.abs(t-.5)-.25,.02); m=m*(.85+.3*tn(n,200,3,seed+4,(.02,3)))
    elif kind=='flock': t=(x*9)%1; m=np.clip(.5+.9*np.sin(2*np.pi*t)+.9*(tn(n,60,3,seed+5,(.3,1.6))-.5),0,1)
    elif kind=='plain': m=np.zeros((n,n),np.float32)
    else: q,cells=PAT[kind]; m=np.clip(_motif(n,cells,q),0,1).astype(np.float32)
    o=mixc(np.zeros((n,n,3),np.float32)+c,c2,m)*(.90+.16*(f-.5)+.22*wear*(b-.5))[...,None]; return dict(c=pic(o),n=relief(wb(m*1.2+f*.6,.8),.5),r=.86-.18*m,size=1.1)
def bricks(col=(136,66,44),mortar=(150,142,130),n=1024,seed=0,rows=16,cols=5,rough=1.,vary=.35):
    r=_r(seed); x,y=grid(n); v=y*rows; j=np.floor(v).astype(int); u=x*cols+(j%2)*.5; i=np.floor(u).astype(int)%cols; fu,fv=u-np.floor(u),v-j; wob=(tn(n,40,3,seed+1)-.5)*.10; eu=np.minimum(fu,1-fu)*n/cols; ev=np.minimum(fv,1-fv)*n/rows; e=np.minimum(eu,ev)+wob*30; k=r.random((rows,cols,3)).astype(np.float32); T=k[j,i]; f=tn(n,20,4,seed+2); g=tn(n,120,3,seed+3); inside=np.clip((e-3.2)/2.2,0,1); c=rgb(col)*(1+vary*(T[...,:1]-.5)*1.6+.30*(f-.5)[...,None]+.22*(g-.5)[...,None])*(1+np.stack([.05*(T[...,1]-.5),-.03*(T[...,1]-.5),-.10*(T[...,1]-.5)],-1)); dark=(T[...,2]>.86); c=np.where(dark[...,None],c*.62,c); o=mixc(rgb(mortar)*(.75+.5*f)[...,None],c,inside); return dict(c=pic(o),n=relief(wb(inside*5+f*2.4*rough+T[...,0]*1.2,1.),.55),r=.92-.12*inside*f,size=1.2)
def tiles(col=(214,208,196),grout=(120,114,104),n=1024,seed=0,m=6,gl=.12,col2=None,style='plain'):
    r=_r(seed); x,y=grid(n); u,v=x*m,y*m; i,j=np.floor(u).astype(int)%m,np.floor(v).astype(int)%m; fu,fv=u-np.floor(u),v-np.floor(v); e=np.minimum(np.minimum(fu,1-fu),np.minimum(fv,1-fv))*n/m; T=r.random((m,m,2)).astype(np.float32)[j,i]; ins=np.clip((e-1.7)/1.6,0,1); f=tn(n,160,4,seed+2); c=np.zeros((n,n,3),np.float32)+rgb(col)
    if col2 is not None:
        if style=='check': c=np.where(((i+j)%2==0)[...,None],c,rgb(col2))
        elif style in ('star','fan','bloom','oval','cross'):
            q=dict(star=_star,fan=_fan,bloom=_bloom,oval=_oval,cross=lambda a,b: np.maximum(_aa(np.abs(np.hypot(np.abs(a)-1,np.abs(b)-1)-.72)-.10,.03),_aa(np.maximum(np.abs(a),np.abs(b))-.20,.03)))[style](fu*2-1,fv*2-1); c=mixc(c,rgb(col2),np.clip(q,0,1))
    c=c*(1+.10*(T[...,0]-.5)+.12*(f-.5))[...,None]; o=mixc(rgb(grout)*(.8+.4*tn(n,30,3,seed+5))[...,None],c,ins); return dict(c=pic(o),n=relief(wb(np.minimum(e,5.)*.8+T[...,1]*.6,1.),.55),r=np.clip(.95-ins*(.95-gl*4)+.10*(f-.5),0,1),size=1.2)
def marble(col=(222,216,206),vein=(120,112,104),n=1024,seed=0,k=1.):   # soft clouds and drawn-out veins that come and go
    y,x=np.mgrid[0:n,0:n].astype(np.float32); wx,wy=(tn(n,360,4,seed+1)-.5)*n*.34,(tn(n,360,4,seed+2)-.5)*n*.34; R=lambda a: cv2.remap(a,(x+wx+y*.0)%n,(y+wy)%n,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); A=R(tn(n,520,3,seed+3,(2.2,.55))); B=R(tn(n,260,3,seed+4,(2.6,.5))); C=tn(n,480,3,seed+5); v=(1-np.abs(2*A-1))**22; w=(1-np.abs(2*B-1))**30; m=np.clip(v*1.1*np.clip(C*2.6-.8,0,1)+w*.55*np.clip(1.7-C*2.4,0,1)+.20*np.clip(A-.35,0,1)+.16*(C-.4),0,1)*k; o=mixc(np.zeros((n,n,3),np.float32)+rgb(col),rgb(vein),cv2.GaussianBlur(m,(0,0),.8)); return dict(c=pic(o),r=.35+.1*m,size=1.9)
def terrazzo(col=(196,186,170),n=1024,seed=0,chips=((92,70,58),(230,224,214),(150,110,78),(60,60,62))):
    r=_r(seed); o=np.zeros((n,n,3),np.float32)+rgb(col)*(.94+.12*tn(n,300,3,seed+1))[...,None]
    for k in range(5200):
        x,y=r.integers(0,n,2); a=r.uniform(2,11); c=rgb(chips[r.integers(len(chips))])*r.uniform(.8,1.15); p=np.array([[np.cos(t)*a*r.uniform(.6,1.),np.sin(t)*a*r.uniform(.6,1.)] for t in np.linspace(0,2*np.pi,6,endpoint=False)]); 
        for dx in ((0,) if 12<x<n-12 else (0,-n,n)):
            for dy in ((0,) if 12<y<n-12 else (0,-n,n)): cv2.fillConvexPoly(o,cv2.convexHull(np.round((p+[x+dx,y+dy])*8).astype(np.int32)),c.tolist(),cv2.LINE_AA,3)
    return dict(c=pic(o),r=.35+.2*tn(n,80,3,seed+2),size=1.0)
def carpet(col=(96,30,26),col2=(158,118,74),n=1024,seed=0,style='plain'):
    f=tn(n,7,2,seed+1); g=tn(n,30,3,seed+2); b=tn(n,420,3,seed+3); x,y=grid(n); m=np.zeros((n,n),np.float32)
    if style!='plain': q,cells=PAT[style] if style in PAT else (lambda u,v: _aa(np.abs(np.abs(u)+np.abs(v)-.62)-.10,.05)+_aa(np.abs(u)+np.abs(v)-.22,.05),(6,6)); m=np.clip(_motif(n,cells,q),0,1).astype(np.float32); m=np.clip(m+(f-.5)*.5*(m>.02)*(m<.98),0,1)
    o=mixc(np.zeros((n,n,3),np.float32)+rgb(col),rgb(col2),m)*(.72+.55*f+.12*(g-.5)+.14*(b-.5))[...,None]; return dict(c=pic(o),n=relief(wb(f*5,.7),.8),size=1.2)
def concrete(col=(138,134,128),n=1024,seed=0,panel=False):
    a=tn(n,480,6,seed+1); b=tn(n,60,4,seed+2); f=tn(n,6,2,seed+3); st=tn(n,300,4,seed+4,(.2,2.)); o=rgb(col)*(.80+.42*(a-.5)+.20*(b-.5)+.12*(f-.5)+.20*(st-.5)+.20)[...,None]; h=b*2+f*.8; r=_r(seed); q=np.zeros((n,n),np.float32)
    for _ in range(260): cv2.circle(q,tuple(int(k) for k in r.integers(6,n-6,2)),int(r.uniform(1,4)),1.,-1,cv2.LINE_AA)
    o=o*(1-.35*q)[...,None]; h=h-3*q
    if panel: x,y=grid(n); e=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))*n; g=np.exp(-(e/3.)**2); o=o*(1-.6*g)[...,None]; h=h-6*g
    return dict(c=pic(o),n=relief(wb(h,.8),.6),r=.80+.15*(a-.5),size=2.0)
def plaster(col=(206,190,164),n=1024,seed=0,wear=.45,patch=(168,146,118)):   # old wall: brushed lime, stains, places where the coat has gone
    a=tn(n,500,6,seed+1); b=tn(n,120,5,seed+2,(1.6,.7)); f=tn(n,8,2,seed+3); s=tn(n,340,4,seed+4,(.16,2.4)); q_=.45+.55*min(1.,wear*2.2); o=rgb(col)*(.95+.24*q_*(a-.5)+.15*q_*(b-.5)+.06*(f-.5)-.30*wear*np.clip(s-.55,0,1)*2)[...,None]; q=tn(n,300,6,seed+6); m=np.clip((q-(.83-.12*wear))*22,0,1)*.75*(wear>.02); o=mixc(o,rgb(patch)*(.70+.6*b)[...,None],m); e=np.clip(m-wb(m,3.),0,1); o=o*(1-.35*e)[...,None]; return dict(c=pic(o),n=relief(wb(b*4+f*1.0-m*4,1.),.6),r=.90+.0*a,size=2.4)
def asphalt(col=(74,73,72),n=1024,seed=0,wet=0.):   # wet: how much of it lies under water
    f=tn(n,5,2,seed+1); g=tn(n,11,2,seed+2); a=tn(n,420,5,seed+3); p=np.clip((tn(n,380,4,seed+9)-(.74-.34*wet))*9,0,1) if wet else 0*a; o=rgb(col)*(.62+.50*f+.35*(g-.5)+.55*(a-.5))[...,None]; o=np.where((g>.80)[...,None],o*1.45,o); o=o*(1-.45*p)[...,None]; return dict(c=pic(o),n=relief(wb((f*3+g*3)*(1-.93*p),.6),.8),r=(.62+.5*(a-.3))*(1-p),size=1.6 if not wet else 3.2)
def cobble(col=(120,112,102),n=1024,seed=0,m=9,wet=0.):
    r=_r(seed); x,y=grid(n); v=y*m; j=np.floor(v).astype(int); w=(tn(n,200,3,seed+1)-.5)*.35; u=x*m*.75+(j%2)*.5+w*0; i=np.floor(u).astype(int); mm=int(round(m*.75)); u=x*mm+(j%2)*.5; i=np.floor(u).astype(int)%mm; fu,fv=u-np.floor(u),v-j; T=r.random((m,mm,3)).astype(np.float32)[j,i]; p=((np.abs(fu*2-1))**(3.2)+(np.abs(fv*2-1))**(3.2))**(1/3.2)+(tn(n,50,3,seed+3)-.5)*.16; dome=np.clip((.93-p)/.5,0,1)**.55; f=tn(n,14,3,seed+4); o=mixc(rgb((52,46,40))*(.7+.6*f)[...,None],rgb(col)*(.78+.50*(T[...,0]-.5)+.4*(f-.5)+.22)[...,None]*(1+np.stack([.08*(T[...,1]-.5),0*f,-.10*(T[...,1]-.5)],-1)),np.clip(dome*3,0,1)); return dict(c=pic(o),n=relief(wb(dome*(13 if not wet else 7)+f*1.6*(1-wet),1.1),.6),r=(.80-.25*dome) if not wet else .10+.30*(1-dome)+.25*f,size=1.35)
def sandy(col=(206,166,114),n=1024,seed=0,ripple=.6):
    x,y=grid(n); w=tn(n,300,4,seed+1); t=np.sin(2*np.pi*(y*14+w*3.2)); h=(t*.5+.5)**1.3*5*ripple*np.clip(tn(n,420,3,seed+2)*2-.5,0,1); f=tn(n,4,2,seed+3); o=rgb(col)*(.86+.22*(f-.5)+.18*(w-.5)+.02*h)[...,None]; return dict(c=pic(o),n=relief(wb(h+f*1.4,.8),.7),size=2.2)
def meadow(col=(70,92,38),col2=(120,132,58),soil=(74,58,40),n=1024,seed=0,moss=0.):   # short grass or a forest floor: thousands of strokes, bare places
    r=_r(seed); a=tn(n,380,5,seed+1); b=tn(n,90,4,seed+2); o=(rgb(soil)*(.75+.5*(b-.5)+.3*tn(n,8,2,seed+3))[...,None]).astype(np.float32); h=np.zeros((n,n),np.float32); N=26000; P=r.integers(0,n,(N,2)); A=r.uniform(0,6.28,N); L=r.uniform(7,20,N)*(1 if not moss else .8); T=r.random(N); K=a[P[:,1],P[:,0]]
    for i in range(N):
        if K[i]<.36 and T[i]<.75: continue
        c=rgb(col)*(1-T[i])+rgb(col2)*T[i]; c=c*(.62+.62*r.random()); p=P[i]; q=p+np.array([np.cos(A[i]),np.sin(A[i])])*L[i]
        for dx in ((0,) if 24<p[0]<n-24 else (-n,0,n)):
            for dy in ((0,) if 24<p[1]<n-24 else (-n,0,n)): e=((int(p[0]+dx),int(p[1]+dy)),(int(q[0]+dx),int(q[1]+dy))); cv2.line(o,*e,tuple(float(v) for v in c),1+(i%3==0),cv2.LINE_AA); cv2.line(h,*e,float(.25+.75*i/N),1+(i%3==0),cv2.LINE_AA)
    if moss: m=np.clip((tn(n,240,5,seed+7)-.52)*7,0,1)*moss*1.5; m=np.clip(m,0,1); f=tn(n,10,3,seed+8); o=mixc(o,rgb((78,98,36))*(.55+.8*f)[...,None],m); h=h*(1-m)+m*(f*.8+.5)
    return dict(c=pic(o*(.82+.42*(a-.3))[...,None]),n=relief(wb(h*3.2,.7),.7),size=1.3)
def pebbles(col=(134,126,116),n=1024,seed=0,small=0.):   # gravel, or dry earth with small stones
    r=_r(seed); o=(rgb(col)*(.55+.5*tn(n,6,2,seed+1)+.30*(tn(n,300,5,seed+2)-.5))[...,None]).astype(np.float32); h=tn(n,9,3,seed+3)*.8; N=int(5200*(1-.82*small)); X=r.integers(0,n,(N,2)); R=np.sort(r.gamma(3.,1.6,N)+2.)
    for i in range(N):
        c=rgb(col)*(.75+.55*r.random())*(1+np.array([.06,0,-.08])*(r.random()-.3)); rr=R[i]; ax=(int(rr*r.uniform(.8,1.25)),int(rr*r.uniform(.6,.95))); an=float(r.uniform(0,180)); p=X[i]
        for dx in ((0,) if 20<p[0]<n-20 else (-n,0,n)):
            for dy in ((0,) if 20<p[1]<n-20 else (-n,0,n)): q=(int(p[0]+dx),int(p[1]+dy)); cv2.ellipse(o,(q[0]+1,q[1]+1),ax,an,0,360,tuple(float(v)*.45 for v in c),-1,cv2.LINE_AA); cv2.ellipse(o,q,ax,an,0,360,tuple(float(v) for v in c),-1,cv2.LINE_AA); cv2.ellipse(h,q,ax,an,0,360,float(1+rr*.35),-1,cv2.LINE_AA)
    return dict(c=pic(o),n=relief(wb(h,1.4),.9),size=1.5 if small else 1.)
def snowy(col=(226,232,240),n=1024,seed=0): a=tn(n,340,5,seed+1); f=tn(n,5,2,seed+2); o=rgb(col)*(.90+.10*a+.05*(f-.5))[...,None]; return dict(c=pic(o),n=relief(wb(a*22+f*.8,.9),.55),size=2.4)
def brushed(col=(160,160,160),n=512,seed=0): f=tn(n,200,4,seed,(3,.02)); return dict(c=pic(rgb(col)*(.86+.28*f)[...,None]),n=relief(f*1.4,.5),r=.7+.5*(f-.5),size=.5)
def rusty(col=(120,70,44),paint=(70,86,84),n=1024,seed=0): a=tn(n,360,6,seed+1); f=tn(n,20,4,seed+2); m=np.clip((a-.52)*12,0,1); o=mixc(rgb(paint)*(.86+.28*f)[...,None],rgb(col)*(.6+.8*f)[...,None],m); return dict(c=pic(o),n=relief(wb(f*3*m-m*2,.8),.6),r=.45+.5*m,size=1.4)
# ---------------------------------------------------------------- names. every entry: maker, its words, and how it takes the light
B=lambda f,_kw=None,**l: (f,_kw or {},l)
LIB={}
for k in WOOD: LIB[k]=B(wood,dict(kind=k),rough=.42,f0=.045); LIB[k+'_gloss']=B(wood,dict(kind=k),rough=.36,f0=.045,coat=1.,crough=.10,flags=1); LIB[k+'_boards']=B(wood,dict(kind=k,boards=8),rough=.46,f0=.045,flags=0); LIB[k+'_panel']=B(wood,dict(kind=k,boards=4),rough=.40,f0=.045)
LIB.update(parquet=B(parquet,dict(kind='oak'),rough=.34,f0=.045,coat=.6,crough=.20,flags=1),parquet_dark=B(parquet,dict(kind='walnut'),rough=.34,f0=.045,coat=.7,crough=.17,flags=1),parquet_block=B(parquet,dict(kind='teak',style='block'),rough=.36,f0=.045,coat=.6,crough=.20,flags=1),
 
 brick=B(bricks,rough=.9),brick_brown=B(bricks,dict(col=(104,72,54),mortar=(112,104,94),seed=3),rough=.9),brick_yellow=B(bricks,dict(col=(178,146,100),mortar=(150,140,122),seed=4),rough=.9),brick_white=B(bricks,dict(col=(206,200,190),mortar=(186,180,170),seed=5,vary=.12),rough=.85),stonewall=B(bricks,dict(col=(150,140,122),mortar=(116,106,92),seed=6,rows=9,cols=4,rough=2.2,vary=.45),rough=.92),coralwall=B(bricks,dict(col=(214,200,172),mortar=(196,180,150),seed=7,rows=7,cols=3,rough=2.6,vary=.30),rough=.94),
 tile_white=B(tiles,dict(col=(222,220,212)),rough=.42,f0=.045,flags=1),tile_metro=B(bricks,dict(col=(226,226,218),mortar=(150,146,138),seed=8,rows=16,cols=8,rough=.1,vary=.05),rough=.22,f0=.05,flags=1),tile_check=B(tiles,dict(col=(222,216,204),col2=(34,33,34),style='check',m=4,seed=1),rough=.32,f0=.045,flags=1),tile_star=B(tiles,dict(col=(214,198,166),col2=(38,74,86),style='star',m=4,seed=2),rough=.42,f0=.045,flags=1),tile_cross=B(tiles,dict(col=(206,186,150),col2=(134,52,34),style='cross',m=4,seed=3),rough=.42,f0=.045,flags=1),tile_bloom=B(tiles,dict(col=(222,212,190),col2=(62,92,70),style='bloom',m=4,seed=4),rough=.42,f0=.045,flags=1),tile_grey=B(tiles,dict(col=(150,144,136),grout=(98,94,88),m=3,seed=5),rough=.42,f0=.045,flags=1),tile_ceil=B(tiles,dict(col=(214,212,206),grout=(150,148,144),m=2,seed=6,gl=.24),rough=.9),
 marble=B(marble,rough=.22,f0=.05,flags=1),marble_dark=B(marble,dict(col=(44,42,42),vein=(170,160,146),seed=3,k=.8),rough=.20,f0=.05,flags=1),marble_green=B(marble,dict(col=(38,66,54),vein=(150,170,150),seed=4,k=.8),rough=.20,f0=.05,flags=1),terrazzo=B(terrazzo,rough=.36,f0=.045,flags=1),terrazzo_dark=B(terrazzo,dict(col=(86,80,76),seed=2),rough=.34,f0=.045,flags=1),
 carpet_red=B(carpet,dict(col=(116,34,30)),rough=.95,sheen=.5),carpet_grey=B(carpet,dict(col=(104,102,100),seed=2),rough=.95,sheen=.4),carpet_blue=B(carpet,dict(col=(38,58,88),seed=3),rough=.95,sheen=.5),carpet_oval=B(carpet,dict(col=(120,62,28),col2=(206,140,64),seed=4,style='oval'),rough=.95,sheen=.5),carpet_diamond=B(carpet,dict(col=(70,64,60),col2=(116,108,100),seed=5,style='diamond'),rough=.95,sheen=.4),carpet_damask=B(carpet,dict(col=(92,24,26),col2=(168,122,70),seed=6,style='damask'),rough=.95,sheen=.5),
 concrete_t=B(concrete,rough=.85),concrete_panel=B(concrete,dict(panel=True,seed=3),rough=.80),concrete_floor=B(concrete,dict(col=(120,117,112),seed=4),rough=.45,f0=.045,flags=1),lime_in=B(plaster,dict(col=(210,196,170),wear=0.,seed=9),rough=.93),lime=B(plaster,rough=.93),lime_blue=B(plaster,dict(col=(128,164,170),seed=2,patch=(196,186,164)),rough=.93),lime_green=B(plaster,dict(col=(134,152,120),seed=3,patch=(190,180,154)),rough=.93),lime_ochre=B(plaster,dict(col=(204,150,82),seed=4,patch=(200,186,160)),rough=.93),lime_rose=B(plaster,dict(col=(194,128,106),seed=5,patch=(204,190,166)),rough=.93),lime_white=B(plaster,dict(col=(224,218,204),seed=6,wear=.35,patch=(186,172,148)),rough=.93),mudplaster=B(plaster,dict(col=(160,112,70),seed=7,wear=.9,patch=(118,78,46)),rough=.95),
 asphalt_t=B(asphalt,rough=.80,f0=.045),asphalt_wet=B(asphalt,dict(col=(48,48,50),seed=2,wet=.62),rough=.30,f0=.055,flags=1),cobble=B(cobble,rough=.75),cobble_wet=B(cobble,dict(col=(84,80,76),seed=2,wet=1.),rough=.30,f0=.05,flags=1),sand_t=B(sandy,rough=.95,flags=16),grass_t=B(meadow,rough=.95,sheen=.3),grass_dry=B(meadow,dict(col=(150,126,70),col2=(196,170,108),soil=(120,92,60),seed=2),rough=.95,sheen=.3),forest_t=B(meadow,dict(col=(74,78,40),col2=(120,90,52),soil=(58,42,30),seed=3,moss=.55),rough=.95),gravel_t=B(pebbles,rough=.9),earth_t=B(pebbles,dict(col=(118,86,58),seed=2,small=1.),rough=.95),snow_t=B(snowy,rough=.8,sss=.2),steel_brushed=B(brushed,dict(col=(170,172,174)),rough=.30,f0=.55,flags=1),brass_brushed=B(brushed,dict(col=(206,160,82),seed=2),rough=.26,f0=.55,flags=1),rust=B(rusty,rough=.75,f0=.05),paint_green=B(rusty,dict(paint=(58,84,70),seed=3),rough=.6,f0=.05))
WP=dict(green=((22,74,48),(40,104,66)),red=((120,30,22),(168,62,40)),orange=((176,74,30),(222,132,76)),blue=((34,62,92),(66,102,134)),teal=((26,84,88),(62,130,126)),ochre=((176,124,48),(214,170,96)),cream=((206,190,156),(226,214,188)),brown=((92,58,36),(134,92,58)),rose=((158,88,82),(200,140,128)),grey=((120,118,114),(150,148,142)),mustard=((190,142,40),(120,72,26)))
CC=dict(red=(142,28,24),wine=(84,20,28),orange=(196,84,28),rust=(150,66,30),mustard=(198,146,44),yellow=(212,170,74),olive=(92,90,46),green=(44,86,56),teal=(34,92,96),blue=(44,74,122),navy=(28,38,62),sky=(120,158,188),violet=(84,60,106),brown=(96,64,42),camel=(176,134,88),beige=(202,184,152),cream=(224,212,186),white=(226,222,212),grey=(118,116,112),charcoal=(52,52,55),black=(24,24,26),pink=(204,130,120),mint=(146,176,150),aqua=(116,158,160),stone=(168,156,138),brick=(150,78,54),plum=(92,52,74))
KN=('plain','linen','canvas','twill','denim','herringbone','tweed','plaid','check','tartan','windowpane','pinstripe','stripe','corduroy','knit','velvet','towel','knitrib')
ALIAS=dict(leather_brown='leather:104-54-30',leather_black='leather:30-28-28',leather_tan='leather:158-98-54',leather_green='leather:34-62-48',leather_red='leather:118-26-22')
def look(name):   # name -> maker, words, light. cloth: 'tweed:brown', 'plaid:red,navy,yellow'; wallpaper: 'paper_damask:green'; a colour may be r-g-b (0..255)
    name=ALIAS.get(name,name)
    if name in LIB: return LIB[name]
    k,_,c=name.partition(':'); cs=[CC[q] if q in CC else tuple(float(v) for v in q.split('-')) for q in c.split(',')] if c and not k.startswith('paper_') else []
    if k in KN:
        l=dict(rough=.92 if k!='velvet' else .8,f0=.035,sheen=dict(velvet=1.3,corduroy=.9,tweed=.6,knit=.6,towel=.6).get(k,.35))
        if k in ('plain','linen','canvas','velvet','corduroy','knit','towel','knitrib') and len(cs)<2: c_=np.array(cs[0] if cs else (200,200,200),float); return (cloth,dict(kind=k,col=(200,200,200),seed=3),dict(l,tone=tuple((np.maximum(c_,6)/200)**2.2)))   # one picture for all plain colours
        kw=dict(kind=k,seed=zlib.crc32(name.encode())%97); kw.update({a:b for a,b in zip(('col','col2','col3'),cs)}); return (cloth,kw,l)
    if k in ('wash','lime') and cs: return (plaster,dict(col=cs[0],patch=cs[1] if len(cs)>1 else tuple(np.minimum(np.array(cs[0])*.55+90,235)),wear=0. if k=='wash' else .5,seed=zlib.crc32(name.encode())%97),dict(rough=.92))   # painted wall: wash clean, lime old
    if k=='tile' and len(cs)>1: return (tiles,dict(col=cs[0],col2=cs[1],style='check',m=4,seed=zlib.crc32(name.encode())%97),dict(rough=.34,f0=.045,flags=1))
    if k=='leather': return (leather,dict(col=(150,150,150)),dict(tone=tuple((np.maximum(np.array(cs[0] if cs else (104,54,30),float),5)/150)**2.2),rough=.54,f0=.05,coat=.35,crough=.32))
    if k.startswith('paper_'):
        w=c.split(','); a=WP[w[0]] if w[0] in WP else (tuple(float(v) for v in w[0].split('-')),tuple(float(v) for v in w[1].split('-'))); return (wallpaper,dict(kind=k[6:],col=a[0],col2=a[1],seed=zlib.crc32(name.encode())%97),dict(rough=.88,f0=.035))
    if k in ('paint','gloss','satin','metal','glow','plastic'): return (None,dict(col=cs[0] if cs else (200,200,200)),dict(paint=dict(rough=.75),satin=dict(rough=.45,f0=.045),gloss=dict(rough=.30,f0=.05,coat=1.,crough=.06,flags=1),metal=dict(rough=.28,f0=.60,flags=1),glow=dict(em=1.6),plastic=dict(rough=.38,f0=.045,coat=.5,crough=.16,flags=1))[k])
    return None
