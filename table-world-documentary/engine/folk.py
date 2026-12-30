# folk.py - the people of the films: smooth faces without features like shop-window figures, real cut and cloth, hair of single strands. They move with real captures.
import numpy as np, cv2, os, json, functools
from scipy.spatial import cKDTree
import people as PP, wear, stuff as SF
from rigs import *; from people import SKIRT, TOP, tess, bulge, POSE, RATE, merge
from wear import gown, ring, _gr, _join, _mv
from shape import Mats
CD=os.path.join(paths.DATA,'cloth')
SZ=json.load(open(os.path.join(CD,'size.json')))
W_=lambda c: tuple((np.array(c,float)/255)**2.2)
# ---------------------------------------------------------------- the head: one smooth egg with a chin, on a smooth neck (places from the head bone, metres)
_PF=np.array([(-.012,.012,.040,-.004),(-.004,.030,.078,-.030),(.006,.041,.096,-.046),(.020,.0485,.105,-.058),(.045,.0580,.1105,-.071),(.075,.0665,.1130,-.084),(.105,.0725,.1130,-.0930),(.135,.0752,.1100,-.0960),(.160,.0725,.1010,-.0915),(.182,.0620,.0830,-.0760),(.198,.0450,.0590,-.0540),(.208,.0260,.0340,-.0300),(.2125,.0001,.0082,.0078)])
SEXK=lambda av: .87 if av[0]=='c' else .935 if av[0]=='f' or av[:2]=='bf' else 1.
def _pch(x,X,Y):   # soft interpolation without overshoot
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(X,Y,axis=0)(x)
@functools.lru_cache(16)
def egg(na=64,ny=44):
    q=(1-np.cos(np.linspace(0,np.pi,ny)))/2; ys=_PF[0,0]+(_PF[-1,0]-_PF[0,0])*q; P=_pch(ys,_PF[:,0],_PF[:,1:]); th=np.linspace(0,2*np.pi,na,endpoint=False); s,c=np.sin(th),np.cos(th); zc=.008; X=[]
    for y,(a,f,b) in zip(ys,P): e=2/2.18; x=a*np.sign(s)*np.abs(s)**e; z=zc+np.where(c>0,(f-zc),(zc-b))*np.sign(c)*np.abs(c)**np.where(c>0,2/2.32,1.); X.append(np.stack([x,0*x+y,z],-1))
    return _gr(np.array(X),True)
@functools.lru_cache(4)
def neckpart(na=40,fem=0.):
    T=np.array([(-.150,.105,.080,-.046),(-.118,.080,.068,-.036),(-.085,.0605,.061,-.025),(-.050,.0555,.0585,-.015),(-.010,.0545,.0570,-.004),(.030,.0535,.0560,.004),(.060,.050,.052,.008)]); ys=np.linspace(T[0,0],T[-1,0],15); P=_pch(ys,T[:,0],T[:,1:]); th=np.linspace(0,2*np.pi,na,endpoint=False); k=1-.13*fem; X=np.array([np.stack([a*k*np.sin(th),0*th+y,z+b*k*np.cos(th)],-1) for y,(a,b,z) in zip(ys,P)]); v,n,t=_gr(X,True); y=v[:,1]; ss=lambda a,b,x: (lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); wh=ss(-.050,.015,y); wsp=ss(-.070,-.125,y); return v,n,t,np.stack([wsp,(1-wh)*(1-wsp),wh*(1-wsp)],1)
_tree=None
def _surf():
    global _tree
    if _tree is None: v,n,t=egg(120,80); _tree=(cKDTree(v),v,n,t)
    return _tree
def _angle(p): c=np.array([0,.112,.010]); d=p-c; return np.arctan2(d[...,0],d[...,2]),np.degrees(np.arctan2(d[...,1],np.hypot(d[...,0],d[...,2])))
def _line(u,style):   # how low the hair grows, by direction (degrees above the middle of the head)
    a=np.abs(np.degrees((u+np.pi)%(2*np.pi)-np.pi)); X=[0,25,45,60,72,82,95,108,125,150,180]
    if style=='balding': return np.interp(a,[0,45,60,72,85,100,125,150,180],[96,96,70,34,16,14,10,8,6])
    if style=='bob': return np.interp(a,X,[46,44,38,26,10,-8,-16,-22,-32,-40,-42])
    return np.interp(a,X,[45,44,41,30,12,-8,-14,-14,-24,-34,-36])
def oct_(n): n=n/(np.abs(n).sum(1,keepdims=True)+1e-9); x,y,z=n.T; f=z<0; X=np.where(f,(1-np.abs(y))*np.where(x>=0,1,-1),x); Y=np.where(f,(1-np.abs(x))*np.where(y>=0,1,-1),y); return np.stack([X*.5+.5,Y*.5+.5],1).astype(np.float32)
HAIR={'black':(.0105,.0090,.0082),'dark':(.030,.018,.0115),'brown':(.075,.040,.021),'chestnut':(.125,.050,.022),'grey':(.24,.235,.225),'white':(.56,.55,.53),'blond':(.40,.25,.105),'henna':(.34,.085,.014),'red':(.26,.075,.020)}
STY=dict(   # n strands, length, pieces, thickness of the hair layer, width of a strand
 side=(6200,.082,8,.019,.00095),back=(5800,.080,8,.0125,.00095),short=(6500,.020,4,.0085,.00085),crop=(7000,.007,2,.0045,.00085),curl=(5200,.030,10,.016,.00080),afro=(8000,.075,13,.052,.00085),wave=(5600,.135,11,.024,.00100),balding=(3600,.022,4,.008,.00085),beard=(3000,.026,5,.013,.00085),longbeard=(3600,.080,8,.020,.00090),goatee=(1100,.030,5,.013,.00085),bob=(6200,.19,12,.022,.00100),stubble=(4200,.004,1,.002,.00075))
@functools.lru_cache(64)
def hair(style,lod=0,seed=0):
    """strands as thin ribbons round the egg: (v, direction of the strand, outward normal, triangles, tone 0..2) and the dark skin below them"""
    N,L,m,T,w=STY[style]; f=(1.,.42,.14)[lod]; N=int(N*f); w=w/np.sqrt(f)*(1. if lod==0 else 1.15); m=m if lod==0 else max(2,m*2//3); r=np.random.default_rng(seed*31+len(style)); tree,V,NN,TT=_surf(); cen=V[TT].mean(1); ar=np.linalg.norm(np.cross(V[TT[:,1]]-V[TT[:,0]],V[TT[:,2]]-V[TT[:,0]]),axis=1); u,e=_angle(cen); face=style in ('beard','longbeard','goatee'); au=np.abs(np.degrees((u+np.pi)%(2*np.pi)-np.pi))
    if face: ok=(e<np.interp(au,[0,18,40,65,80,96],[-33,-31,-30,-20,-4,6]))&(au<100)&(cen[:,1]>-.006)
    else: ok=e>_line(u,style)
    if style=='goatee': ok&=(au<24)&(e<-44)
    if style=='stubble': ok=(ok|(e>_line(u,'side')))&True
    K=np.where(ok)[0]; pr=ar[K]/ar[K].sum(); i=K[r.choice(len(K),N,p=pr)]; a=r.random((N,2)); s_=a.sum(1)>1; a[s_]=1-a[s_]; p=V[TT[i,0]]+(V[TT[i,1]]-V[TT[i,0]])*a[:,:1]+(V[TT[i,2]]-V[TT[i,0]])*a[:,1:]; _,j=tree.query(p); n=NN[j]; xp=.028 if seed%2==0 else -.028; lay=r.random(N)**.8; Ls=L*r.uniform(.72,1.12,N)
    ue,ee=_angle(p); fr=np.exp(-np.maximum(0,ee-_line(ue,style))/9.) if not face else 0*ee   # hair right at the edge is short and lies flat
    if not face: Ls=Ls*(1-.45*fr); lay=lay*(1-.75*fr)+.08
    def comb(p,n):
        x,y,z=p.T; top=np.clip((y-.120)/.05,0,1); o=np.zeros_like(p)
        if style=='side': sg=np.where(x>xp,1.,-1.); o[:,0]=sg*(1.1*top+.10); o[:,1]=-1.*(1-top)-.15; o[:,2]=-.42*top-.55*(1-top)+.0
        elif style=='back': o[:,0]=.20*np.sign(x)*(1-top); o[:,1]=-.45*(1-top); o[:,2]=-1.
        elif style in ('short','crop','balding'): o[:,0]=.25*np.sign(x)*top; o[:,1]=-.9*(1-top)-.1; o[:,2]=.35*top-.25*(1-top)
        elif style in ('wave','bob'): sg=np.tanh((x-xp)/.012); o[:,0]=sg*(.95*top)+.16*np.sign(x)*(1-top); o[:,1]=-1.*(1-top)-.25; o[:,2]=np.where(z>.03,.10,-.30)*top-.12*(1-top)
        elif face: o[:,1]=-1.; o[:,2]=.30; o[:,0]=-.25*np.sign(x)*np.clip(np.abs(x)/.05,0,1)
        else: o[:,1]=-.05
        return o-n*(o*n).sum(1,keepdims=True)
    st=dict(side=.50,back=.16,short=.80,crop=2.6,curl=.0,afro=0.,wave=.50,balding=.7,beard=1.0,longbeard=.7,goatee=.9,bob=.40,stubble=2.)[style]; jit=r.normal(0,1,(N,3)); P=[p-n*.0008]; h=Ls/m; coil=style in ('curl','afro'); ph=r.uniform(0,6.28,N); rc=.0030 if style=='curl' else .0036; up=n+jit*.30; up/=np.linalg.norm(up,axis=1,keepdims=True); q=p.copy(); d=None
    for k in range(1,m+1):
        if coil: g=k/m; reach_=T*lay*(1.-(1-g)**1.6)+.0012; b1=np.cross(up,[0,1,.2]); b1/=np.linalg.norm(b1,axis=1,keepdims=True)+1e-9; b2=np.cross(up,b1); an=ph+k*1.75; P.append(p+up*reach_[:,None]+(b1*np.cos(an)[:,None]+b2*np.sin(an)[:,None])*rc*(.5+g)); continue
        _,j=tree.query(q); nn=NN[j]; c=comb(V[j],nn); c=c/(np.linalg.norm(c,axis=1,keepdims=True)+1e-9)+jit*(.16 if style not in ('short','crop','balding','beard') else .34)*(1 if k<3 else .6); f_=np.exp(-(k-1)*.9)*st; dn=nn*f_+c+np.array([0,-.16 if style in ('wave','bob','longbeard','beard') else -.05,0]); dn/=np.linalg.norm(dn,axis=1,keepdims=True)+1e-9; d=dn if d is None else d*.35+dn*.65; q=q+d*h[:,None]; _,j=tree.query(q); sd=((q-V[j])*NN[j]).sum(1); want=.0010+T*lay*min(1.,k/2.2)*(1.-.35*max(0,(k/m-.6))/.4 if style not in ('wave','bob','longbeard') else 1.); below=V[j][:,1]<.004 if not face else np.zeros(N,bool); push=np.where(sd<want,want-sd,0)*(~below); q=q+NN[j]*push[:,None]
        if style in ('wave','bob'): q[:,1]+=0; wv=.0035*np.sin(ph*.4+k*1.3+q[:,0]*60); q=q+NN[j]*wv[:,None]*(k/m)
        P.append(q.copy())
    P=np.array(P); D=np.gradient(P,axis=0); D/=np.linalg.norm(D,axis=2,keepdims=True)+1e-9; _,j=tree.query(P.reshape(-1,3)); O=NN[j].reshape(P.shape); S=np.cross(D,O); S/=np.linalg.norm(S,axis=2,keepdims=True)+1e-9; tp=np.linspace(1,0,m+1); ww=(w*(.35+.65*np.minimum(1,tp*2.2)))[:,None,None]*(r.uniform(.8,1.25,N)[None,:,None])/2
    A,B=P-S*ww,P+S*ww; v=np.stack([A,B],2).transpose(1,0,2,3).reshape(-1,3); dv=np.repeat(D[:,:,None],2,2).transpose(1,0,2,3).reshape(-1,3); o=np.repeat(O[:,:,None],2,2).transpose(1,0,2,3).reshape(-1,3); b=np.arange(N)[:,None]*(m+1)*2+np.arange(m)[None]*2; b=b.reshape(-1); t=np.concatenate([np.stack([b,b+1,b+3],1),np.stack([b,b+3,b+2],1)]); tone=np.tile(np.repeat(r.integers(0,3,N),m),2)
    ce=(e[:]>(_line(u,style)+1.5)) if not face else ok; ct=TT[ce] if style!='stubble' else TT[:0]; cv=V+NN*(.0014+(.35*T if style in ('curl','afro') else .22*T if style in ('side','back','wave','bob') else .0)*np.clip((_angle(V)[1]-_line(_angle(V)[0],style))/22 if not face else 0*V[:,0],0,1))[:,None]; return dict(v=v.astype(np.float32),d=dv.astype(np.float32),o=o.astype(np.float32),t=t.astype(np.int32),tone=tone,cap=(cv.astype(np.float32),NN.astype(np.float32),ct.astype(np.int32)))
# ---------------------------------------------------------------- clothes: the real cut and folds of the figure, dyed and woven anew
_cl={}
def _maps(av):
    if av not in _cl: from PIL import Image; g=lambda s: np.array(Image.open(os.path.join(CD,f'{av}_{s}'))); _cl[av]=(g('d.jpg').astype(np.float32)/110,g('r.png'),g('c.jpg').astype(np.float32))
    return _cl[av]
def _tile(name,ppm):   # one stuff in the scale of the figure's picture
    f,kw,l=SF.look(name)
    if f is None: c=np.array(kw['col'],np.float32); return c[None,None]
    d=_tile.c.get((f.__name__,str(sorted(kw.items(),key=str)))) if hasattr(_tile,'c') else None
    if not hasattr(_tile,'c'): _tile.c={}
    if d is None: d=f(**kw); _tile.c[(f.__name__,str(sorted(kw.items(),key=str)))]=d
    n=max(8,int(round(ppm*d.get('size',1.)))); q=cv2.resize(d['c'],(n,n),interpolation=cv2.INTER_AREA).astype(np.float32); t=np.array(l.get('tone',(1,1,1)))**(1/2.2); return np.clip(q*t,0,255)
REG=dict(skin=1,top=2,shirt=3,trousers=4,shoes=5,tie=6,small=7)
def dress(M,X,av,spec,n=1024):
    """the picture of the clothes for figure av; spec: what every piece is made of, e.g. top='tweed:brown,black,camel', shirt=, trousers=, tie=, shoes= ; what is not named keeps its own colour"""
    k=('dress',av,n,tuple(sorted((a,b) for a,b in spec.items() if b))); T=X.__dict__.setdefault('made',{})
    if k in T: return T[k]
    D,R,C=_maps(av)
    if av in ('sm01','sm02') and spec.get('top'):
        from PIL import Image
        D=np.array(Image.open(os.path.join(CD,av+'_p.jpg'))).astype(np.float32)/110   # plain cloth
    D=cv2.resize(D,(n,n),interpolation=cv2.INTER_CUBIC if n>1024 else cv2.INTER_AREA) if n!=1024 else D; R=cv2.resize(R,(n,n),interpolation=cv2.INTER_NEAREST); base=cv2.resize(C,(n,n),interpolation=cv2.INTER_CUBIC); o=base.copy()
    for name,s in spec.items():
        if not s or name not in REG: continue
        t=_tile(s,n/SZ[av]); h,w=t.shape[:2]; q=t if h==1 else np.tile(t,(n//h+1,n//w+1,1))[:n,:n]; m=R==REG[name]; d=np.clip(D,.25,1.9)[...,None]**(1.15 if name!='tie' else .7); full=np.broadcast_to(q,(n,n,3))*d; o[m]=full[m]
    e=cv2.GaussianBlur(o,(0,0),.8*n/1024); edge=cv2.dilate((cv2.Laplacian(R.astype(np.float32),cv2.CV_32F)!=0).astype(np.uint8),np.ones((3,3),np.uint8))>0; o[edge]=e[edge]; T[k]=X.pic(np.clip(o,0,255).astype(np.uint8)); return T[k]
_rg={}
def _triregion(av,tri,uv):
    if av not in _rg: R=_maps(av)[1]; c=uv[tri]; n=R.shape[0]; P=np.concatenate([c.mean(1)[:,None],c*.6+c.mean(1,keepdims=True)*.4],1); q=R[np.clip(((1-P[...,1])*n).astype(int),0,n-1),np.clip((P[...,0]*n).astype(int),0,n-1)]; o=q[:,0].copy(); z=o==0; o[z]=q[z][:,1:].max(1); o[o==0]=2; _rg[av]=o
    return _rg[av]
SKIN=dict(white=('porcelain',),brown=('brown','bronze','brown','clay','brown','bronze','ebony'),olive=('olive','clay','olive','light'),light=('light','light','olive'))   # the skin of a whole film: natural tones that go together
def tone(M,seed): q=getattr(M,'skin',None) or 'white'; q=SKIN.get(q,(q,)) if isinstance(q,str) else tuple(q); return q[int(np.random.default_rng(seed*131+17).integers(len(q)))]
def skinmat(M,kind='porcelain'):
    k='skin_'+kind
    if k not in M.n:
        P=dict(porcelain=((.58,.545,.50),.40,.045,dict(sss=.9,coat=.55,crough=.17,flags=1)),pearl=((.50,.485,.465),.30,.40,dict(sss=.2,flags=1)),bronze=((.27,.155,.085),.36,.10,dict(sss=.4,coat=.6,crough=.16,flags=1)),ebony=((.060,.040,.031),.38,.05,dict(sss=.3,coat=.8,crough=.15,flags=1)),clay=((.40,.245,.165),.62,.04,dict(sss=.7,coat=.15,crough=.3)),brown=((.215,.125,.078),.42,.045,dict(sss=.6,coat=.5,crough=.18,flags=1)),olive=((.375,.240,.155),.46,.042,dict(sss=.8,coat=.35,crough=.22,flags=1)),light=((.520,.360,.265),.46,.042,dict(sss=.9,coat=.35,crough=.22,flags=1)))[kind]; M.x[M.add(k,*P[:3])]=dict(P[3])
    return M[k]
def hairmat(M,col='black',curl=False):   # curls hardly shine
    k='hair_'+col+('~' if curl else '')
    if k+'0' not in M.n:
        c=np.array(HAIR[col] if isinstance(HAIR.get(col),tuple) else col,float)
        for i,f in enumerate((.72,1.,1.45)): M.x[M.add(f'{k}{i}',tuple(np.minimum(c*f*(1.5 if curl else 1.),.8)),.30+.05*i,.046,type=20)]=dict(coat=.12 if curl else 1.)
        M.add(k+'c',tuple(c*.55),.75,.03)
    return [M[f'{k}{i}'] for i in range(3)],M[k+'c']
def cyl(v,t,c,r=.21):   # cloth laid round the body: metres round and metres up; the seam is behind
    x=v[:,0]-c[0]; a=np.arctan2(np.where(np.abs(x)<1e-6,0.,x),v[:,2]-c[2]); u=np.stack([a*r,v[:,1]],1); A=a[t]; w=(A.max(1)-A.min(1))>np.pi
    if not w.any(): return v,t,u,np.arange(len(v))
    tw=t[w]; neg=np.unique(tw[A[w]<0]); mp=np.arange(len(v)); mp[neg]=len(v)+np.arange(len(neg)); t=t.copy(); q=t[w]; s=A[w]<0; q[s]=mp[q[s]]; t[w]=q; ix=np.concatenate([np.arange(len(v)),neg]); u2=u[neg]+[2*np.pi*r,0]; return v[ix],t,np.concatenate([u,u2]),ix
class Per(PP.Per):
    """a person of the new kind. dress: dict of stuffs for top shirt trousers tie shoes skirt over hat; hair, haircol, beard; skin: porcelain pearl clay bronze brown ebony. Everything else as in people.Per"""
    def __init__(s,M,X,av,clip_,f0,mat='man',pos=(0,0,0),yaw=0.,rate=.22,hat=None,ratio=1.,edit=None,props=None,scale=1.,seed=0,stache=None,sash=None,tilt=(0,0),lod=None,top=None,skirt=None,over=(),dress_=None,hair_='side',haircol='dark',beard=None,skin='porcelain',keff=True,glasses=None,scarf=None,**_):
        s.M,s.X,s.clip,s.f0,s.rate,s.pos,s.yaw,s.ratio,s.edit,s.props,s.scale,s.seed=M,X,clip_,f0,rate,np.array(pos,float),yaw,ratio,edit,props,scale,seed; s.matn=mat; B=av.split('+')[0]; s.body=s.av=B; s.fem=B in TOP; s.kid=B[0]=='c'; s.lady=s.fem or B in ('cf2','fa6'); s.lod=(None if ratio>=1 else 1 if ratio>=.45 else 2) if lod is None else lod; s.over=tuple(over); s.skirt=SKIRT[skirt] if isinstance(skirt,str) else skirt; s.sash=sash; s.dr=dict(dress_ or {}); s.hat,s.stache,s.tilt,s.hairst,s.haircol,s.beard,s.skin,s.keff,s.glasses,s.scarf=hat,stache,tilt,hair_,haircol,beard,skin,keff,glasses,scarf; s.top=top or TOP.get(B); s.kh=SEXK(B); s.built=False; p=Pose(B,clip_,f0); s.base=p.pos('Pelvis')*[1,0,1]
    def near(s,d):   # how near the camera ever comes (in metres of a normal lens): decides how finely the person is made
        if s.lod is None: s.lod=0 if d<3.4 else 1 if d<10. else 2
    def _build(s):
        s.built=True; s.lod=0 if s.lod is None else s.lod; M,X,B,d,hat,L=s.M,s.X,s.body,s.dr,s.hat,s.lod
        T=topo(B); keep=(T['mat']==0); eq=(T['mat']==3); kf=(T['mat']==2)&s.keff; reg=_triregion(B,T['tri'][keep],T['uv']); tx=dress(M,X,B,{k:v for k,v in d.items() if k in REG},1024 if L<2 else 512); key=f'cl_{B}_{tx}'; nt=PP._tex(X,relief(B,0)) if L<2 else -1
        if key not in M.n: sh=SF.look(d['top'])[2].get('sheen',.35) if d.get('top') and SF.look(d['top']) else .3; i=M.add(key,(1.,1.,1.),.82,.036,ntex=nt); M.x[i]=dict(atex=tx,sheen=sh,bump=1.); i=M.add(key+'s',(1.,1.,1.),.38,.05,ntex=nt); M.x[i]=dict(atex=tx,coat=.6,crough=.20,bump=.7)
        sk=skinmat(M,s.skin); s.sk=sk; tri=T['tri'][keep]; tm=np.full(len(tri),M[key],np.int32); tm[reg==1]=sk; tm[reg==5]=M[key+'s']
        if kf.any():
            q=f'keff_{B}'
            if q not in M.n: M.x[M.add(q,(1.,1.,1.),.88,.035,ntex=PP._tex(X,relief(B,2)) if os.path.exists(relief(B,2)) else -1)]=dict(atex=PP._tex(X,os.path.join(CD,f'{B}_k.jpg')),sheen=.4)
            tri=np.concatenate([tri,T['tri'][kf]]); tm=np.concatenate([tm,np.full(kf.sum(),M[q],np.int32)])
        if eq.any():
            q=f'equ_{B}'
            if q not in M.n: M.x[M.add(q,(1.,1.,1.),.55,.045)]=dict(atex=PP._tex(X,os.path.join(CD,f'{B}_e.jpg')))
            tri=np.concatenate([tri,T['tri'][eq]]); tm=np.concatenate([tm,np.full(eq.sum(),M[q],np.int32)])
        s.hood=None; hide=None
        if s.lady and B!='fa10' and not hat and s.scarf is not False: s._hood(M,X,d)   # women without a hat wear a scarf
        if (s.skirt or (s.fem and B!='fa10')):   # what the long skirt covers is left out, so that nothing shows through it
            cl=mesh(B,1.)['cls']; tp=(s.skirt or {}).get('top',s.top or .95)*(1. if not s.kid else 1.); bt=(s.skirt or {}).get('bot',.045 if not s.kid else .32); y=mesh(B,1.)['v'][T['src']][tri]; c3=cl[T['src'][tri]]; hide=(y[...,1].max(1)<tp-.035)&(y[...,1].min(1)>bt+.05)&(c3!=1).all(1); tri=tri[~hide]; tm=tm[~hide]
        w,i=np.unique(tri,return_inverse=True); s.tri=i.reshape(-1,3).astype(np.int32); s.src=T['src'][w]; s.uv=T['uv'][w].astype(np.float32); s.tm=tm; s.sub=None
        if L==0:
            u,(t,a,b,c)=tess(s.tri); o=len(s.src); s.sub=(u,np.concatenate([np.stack(q,1) for q in ((t[:,0],a+o,c+o),(a+o,t[:,1],b+o),(c+o,b+o,t[:,2]),(a+o,b+o,c+o))]).astype(np.int32),np.concatenate([s.uv,(s.uv[u[:,0]]+s.uv[u[:,1]])/2]).astype(np.float32)); s.tm=np.tile(s.tm,4)
        s.hairs=None; s.hats=[]; own=B in ('fa10','fa6') or kf.any() or s.hood is not None
        covered=hat in ('turban','kufi','fez','peaked','cap','helmet','brodie','cowboy','bowler','homburg','top','crown','picture','cartwheel','straw','toque','sailor'); s.bald=s.hairst in (None,'bald') or own
        if not s.bald: s.hairs=(hair(s.hairst,min(2,L),s.seed%4),*hairmat(M,s.haircol,s.hairst in ('curl','afro','short','crop','balding')),hat if covered else None)
        s.beards=(hair(s.beard,min(2,L),s.seed%4),*hairmat(M,s.haircol,s.beard!='longbeard'),None) if s.beard else None
        if hat:
            c=np.array([0,.112,.010]); q=wear.hat(hat,min(2,L),s.seed); k=dict(turban=1.02,kufi=.965,cap=.95,crown=1.0,fez=.965).get(hat,.985); y=.2125-wear.HATY[hat]+(.006 if not s.bald else -.002); fx=dict(kufi=(.845,.985),fez=(.84,.97),turban=(.90,1.),cap=(.90,1.),peaked=(.90,1.),crown=(.88,1.)).get(hat,(.90,1.)); y+=dict(kufi=-.008,fez=-.012,turban=-.002,cap=-.004,peaked=.004).get(hat,-.002); q=_mv((q[0]*k*[fx[0],1,fx[1]],q[1]*[1/fx[0],1,1/fx[1]],q[2]),(0,y,c[2]),axis((1,0,0),-.07+s.tilt[0])@axis((0,0,1),s.tilt[1])); hm=d.get('hat') or dict(turban='linen:cream',kufi='linen:white',fez='plain:red',helmet='satin:olive',brodie='satin:olive',cowboy='leather_tan',peaked='twill:navy,black',crown='brass_brushed',cap='tweed:grey,charcoal,beige').get(hat,'plain:charcoal'); s.hats.append((q,M[hm],hat))
        if s.glasses: s.hats+=[(q,M[m],'glasses') for q,m in _glasses(s.glasses,M)]
        s.pm={k:M[v] if v else None for k,v in dict(skirt=d.get('skirt') or d.get('top') or 'plain:charcoal',over=d.get('over') or 'linen:cream',sash=d.get('sash') or 'plain:wine').items()}
        if s.stache and not s.beard and L<2: s.beards=(_stache(s.stache,s.seed%4),*hairmat(M,s.haircol),None)
    def _hood(s,M,X,d):   # the shoulder scarf of figure fa6 with its real folds, worn by every woman, dyed in the colour of d['scarf']
        T=topo('fa6'); m=mesh('fa6',1.); S6=skel('fa6'); S=skel(s.body); q=np.load(os.path.join(CD,'fa6_hood.npz'))['cloth']; k=np.where(T['mat']==1)[0]; k=k[np.unpackbits(q)[:len(k)]>0]; c=d.get('scarf') or 'linen:cream'; name=f'hood_{c}'
        if name not in M.n:
            from PIL import Image
            g=np.array(Image.open(os.path.join(CD,'fa6_hd.jpg'))).astype(np.float32)/110; t=_tile(c,1024/2.0); h,w=t.shape[:2]; q=np.broadcast_to(t if h==1 else np.tile(t,(1024//h+1,1024//w+1,1))[:1024,:1024],(1024,1024,3)); M.x[M.add(name,(1.,1.,1.),.86,.035,ntex=PP._tex(X,relief('fa6',1)))]=dict(atex=X.pic(np.clip(q*np.clip(g,.3,1.8)[...,None],0,255).astype(np.uint8)),sheen=.4,trans=.12)
        w,i=np.unique(T['tri'][k],return_inverse=True); src=T['src'][w]; f=SEXK(s.body)/.935; up=0. if s.body=='fa6' else .007; v=m['v'][src]+m['n'][src]*up; ix=m['idx'][src]; W=m['w'][src]; mp=np.array([S['ix'].get(n,S['ix']['Bip01 Spine2'] if 'Bip01 Spine2' in S['ix'] else S['ix']['Bip01 Spine1']) for n in S6['names']]); L=np.einsum('nkij,nkj->nki',np.transpose(S6['R'][ix],(0,1,3,2)),v[:,None]-S6['P'][ix])*f; Ln=np.einsum('nkij,nj->nki',np.transpose(S6['R'][ix],(0,1,3,2)),m['n'][src]); s.hood=(L,Ln,mp[ix],W,i.reshape(-1,3).astype(np.int32),T['uv'][w].astype(np.float32),M[name])
    def _hoodat(s,p):
        L,Ln,ix,W,t,uv,m=s.hood; R=p.R[ix]; v=((np.einsum('nkij,nkj->nki',R,L)+p.P[ix])*W[...,None]).sum(1); n=(np.einsum('nkij,nkj->nki',R,Ln)*W[...,None]).sum(1); return v,n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9),t,np.full(len(t),m,np.int32),uv
    def rest(s,kind='R'): return None
    def at(s,i):
        if not s.built: s._build()
        p=s.pose(i); v0,n0=p.skin(1.); v,n=v0[s.src],n0[s.src]; M=s.M; parts=[]; L=s.lod
        if s.sub is not None: m_,k_=bulge(v,n,s.sub[0]); parts.append((np.concatenate([v,m_]),np.concatenate([n,k_]),s.sub[1],s.tm,s.sub[2]))
        else: parts.append((v,n,s.tri,s.tm,s.uv))
        h=p.i('Head'); S=p.S; D=p.R[h]@S['R'][h].T; O=p.P[h]; k=s.kh; rig=lambda q: (q[0]*k@D.T+O,q[1]@D.T)
        e=egg(*((64,44),(40,26),(20,14))[L]); parts.append((*rig(e),e[2],np.full(len(e[2]),s.sk,np.int32),None)); nv_,nn,nt,nw=neckpart((40,28,16)[L],1. if s.fem or s.kid else 0.); V=0;N_=0; hp=S['P'][h]
        for q,b in enumerate(('Spine2' if 'Bip01 Spine2' in S['ix'] else 'Spine1','Neck','Head')): j=p.i(b); r=p.R[j]@S['R'][j].T; V=V+nw[:,q:q+1]*((nv_*k+hp-S['P'][j])@r.T+p.P[j]); N_=N_+nw[:,q:q+1]*(nn@r.T)
        parts.append((V,N_/(np.linalg.norm(N_,axis=1,keepdims=True)+1e-9),nt,np.full(len(nt),s.sk,np.int32),None))
        for H in (s.hairs,s.beards):
            if H is None: continue
            q,mats,cm,hatk=H; t,tone=q['t'],q['tone']
            if hatk: lim={'picture':.128,'cartwheel':.128,'straw':.128,'toque':.128,'sailor':.128,'turban':.135,'kufi':.140,'fez':.150,'peaked':.120,'cap':.118,'helmet':.098,'brodie':.118,'cowboy':.128,'bowler':.125,'homburg':.125,'top':.128,'crown':.145}[hatk]; kp=(q['v'][t][:,:,1].max(1)<lim); t=t[kp]; tone=tone[kp]
            parts.append((q['v']*k@D.T+O,q['d']@D.T,t,np.array(mats,np.int32)[tone],oct_(q['o']@D.T))); c=q['cap']; ct=c[2]; ct=ct if not hatk else ct[c[0][ct][:,:,1].max(1)<lim]; len(ct) and parts.append((*rig(c),ct,np.full(len(ct),cm,np.int32),None))
        for q,m,_ in s.hats: a=rig(q); u=np.stack([np.arctan2(q[0][:,0],q[0][:,2])*.11,q[0][:,1]],1); vv,tt,uu,ix=cyl(q[0],q[2],(0,0,0),.11); parts.append((a[0][ix],a[1][ix],tt,np.full(len(tt),m,np.int32),uu))
        if s.hood is not None: parts.append(s._hoodat(p))
        off=p.pos('Pelvis')*[1,0,1]+np.array([0,getattr(p,'y0',0.),0]); c=mesh(s.body,1.)['cls']; ns=dict(nr=(26,16,9)[L],na=(96,52,28)[L])
        def add(q,m,r=.21): vv,tt,uu,ix=cyl(q[0],q[2],off,r); parts.append((vv,q[1][ix],tt,np.full(len(tt),m,np.int32),uu))
        dy=float(np.clip(S['P'][S['ix']['Bip01 Pelvis']][1]-(p.pos('Pelvis')[1]-off[1]),0,.6)); dy=dy if dy>.12 else 0.   # who sits has the belt lower
        n0_=len(parts); cw=c[s.src]; cw=cw if s.sub is None else np.r_[cw,cw[s.sub[0][:,0]]]; G=parts[0][0]; gy=G[:,1]-off[1]; rest=mesh(s.body,1.)['v'][:,1]; lap=float((v0[(c==0)&(rest<.80)&(rest>.35),1]).max()-off[1]) if dy else 0.   # lap: the upper side of the thighs of who sits
        vG,cG=np.concatenate([v0,G]),np.r_[c,cw]
        worn=lambda top: G[(cw!=1)&((gy<.66)|((gy<top)&(gy>top-.25)))] if dy==0 else G[(cw!=1)&(gy<top)&(gy>top-.12)]
        hi=bool(s.skirt) and s.skirt.get('top',1.)>1.15; tie=bool(s.sash or 'sash' in s.over); ysh=(max(1.045-dy*.9,lap+.10 if dy else 0) if hi else (s.top or 1.0)+.01) if s.sash is None else s.sash
        if s.skirt:
            sk_={**s.skirt,'top':max(s.skirt.get('top',1.05)-dy,lap+.058 if dy else 0)}; add(gown(v0+(0 if dy==0 else (v0-off-[0,.5,0])*[.10,0,.06]),off,c,seed=s.seed,more=worn(sk_['top']),waist=ysh if hi and tie else None,sit=dy>0,**{**ns,**sk_,'nf':min(s.skirt.get('nf',11),(99,99,7)[L])}),s.pm['skirt'])
            if not hi: q=ring(vG,off,cG,sk_['top']-.004,.036,.007,(56,32,18)[L]); q and add(q,s.pm['skirt'])
        elif s.fem and s.body not in ('fa10',): tp=max(s.top-dy,lap+.058 if dy else 0); kw=dict(top=tp,seed=s.seed,nf=(13,12,9)[L],**ns); kw.update(dict(bot=.32,hem=(.20,.215),fold=.018) if s.kid else {}); add(gown(v0,off,c,more=worn(tp),sit=dy>0,**kw),s.pm['skirt']); q=ring(vG,off,cG,tp-.004,.036,.005,(56,32,18)[L]); q and add(q,s.pm['skirt'])
        if tie:
            g_=parts[n0_][0] if hi else None; q=ring(g_,off,np.zeros(len(g_)),ysh,.080,.012,(56,32,18)[L],.026) if hi else ring(vG,off,cG,ysh,.05,.010,(56,32,18)[L]); q and add(q,s.pm['sash'])
            if q and hi and L<2 and dy==0: add(wear.sashends(g_,off,ysh,.42 if s.seed%2 else -.42,seed=s.seed),s.pm['sash'],.06)
        if 'shawl' in s.over: q=wear.shawl(v0,c,p,'L' if s.seed%2==0 else 'R',seed=s.seed,na=(15,11,6)[L]); na=(15,11,6)[L]; b=len(q[0])//na; uv=np.stack(np.meshgrid(np.linspace(0,.30,na),np.linspace(0,1.1,b)),-1).reshape(-1,2); parts.append((q[0],q[1],q[2],np.full(len(q[2]),s.pm['over'],np.int32),uv))
        if 'cloak' in s.over:   # its own way round: the seam would jump from picture to picture
            na=(72,44,24)[L]; q=wear.cloak(vG,cG,off,seed=s.seed,nr=(26,18,13)[L],na=na,p=p,more=np.concatenate([a_[0] for a_ in parts[n0_:]]) if len(parts)>n0_ else None); d_=q[0]-off; parts.append((q[0],q[1],q[2],np.full(len(q[2]),s.pm['over'],np.int32),np.stack([np.unwrap(np.arctan2(d_[:,0],d_[:,2]).reshape(-1,na),axis=1).reshape(-1)*.30,q[0][:,1]],1)))
        if s.props:
            for q in s.props(p,i): m=q[3] if len(q)==5 else np.full(len(q[2]),s.pm['over'],np.int32); parts.append((q[0],q[1],q[2],m,q[4] if len(q)==5 else None))
        Ry=rotY(s.yaw); V=[];N=[];T=[];K=[];U=[];o=0
        for a in parts: V.append(a[0]*s.scale@Ry.T+s.pos); N.append(a[1]@Ry.T); T.append(np.asarray(a[2])+o); K.append(a[3]); U.append(a[4] if a[4] is not None else np.zeros((len(a[0]),2),np.float32)); o+=len(a[0])
        if len(parts)>3:   # the way outward of every strand turns with the person
            pass
        return [np.concatenate(z).astype(t) for z,t in ((V,np.float32),(N,np.float32),(U,np.float32),(T,np.int32),(K,np.int32))]
@functools.lru_cache(8)
def _stache(kind,seed=0):   # a moustache of strands on the smooth face
    r=np.random.default_rng(seed+50); tree,V,NN,_=_surf(); N=900; x=r.uniform(-1,1,N); w=dict(chevron=.031,handlebar=.036,brush=.017).get(kind,.030); y0=.052-.004*np.abs(x)**1.5+r.uniform(-.005,.005,N)*(1-np.abs(x)**3); p=np.stack([x*w,y0,np.full(N,.11)],1); _,j=tree.query(p); p=V[j]+NN[j]*.0005+np.stack([p[:,0]-V[j][:,0],p[:,1]-V[j][:,1],0*x],1)*.8; n=NN[j]; d=np.stack([np.sign(x)*(.55+.4*np.abs(x)),-.75+.5*np.abs(x)*(kind=='handlebar'),.10+0*x],1); d/=np.linalg.norm(d,axis=1,keepdims=True); P=[p]; m=3; L=.013*(1+.5*(kind=='handlebar')*np.abs(x))
    for k in range(1,m+1): P.append(P[-1]+(d+n*.25*(1-k/m)+r.normal(0,.12,(N,3)))*(L/m)[:,None])
    P=np.array(P); D=np.gradient(P,axis=0); D/=np.linalg.norm(D,axis=2,keepdims=True)+1e-9; O=np.repeat(n[None],m+1,0); S=np.cross(D,O); S/=np.linalg.norm(S,axis=2,keepdims=True)+1e-9; ww=.0005; v=np.stack([P-S*ww,P+S*ww],2).transpose(1,0,2,3).reshape(-1,3); g=lambda a: np.repeat(a[:,:,None],2,2).transpose(1,0,2,3).reshape(-1,3); b=(np.arange(N)[:,None]*(m+1)*2+np.arange(m)[None]*2).reshape(-1); t=np.concatenate([np.stack([b,b+1,b+3],1),np.stack([b,b+3,b+2],1)]); return dict(v=v.astype(np.float32),d=g(D).astype(np.float32),o=g(O).astype(np.float32),t=t.astype(np.int32),tone=np.tile(np.repeat(r.integers(0,3,N),m),2),cap=(V[:3].astype(np.float32),NN[:3].astype(np.float32),np.zeros((0,3),np.int32)))

# ---------------------------------------------------------------- who wears what. for every role some sets of clothes; one is taken by the number of the person
SUITS=['herringbone:grey,charcoal','tweed:brown,black,camel','pinstripe:navy','twill:charcoal','windowpane:camel,brown','twill:navy','plaid:camel,brown,cream','herringbone:brown,camel','twill:olive','tweed:grey,black,cream','corduroy:brown','twill:beige']
SHIRTS=['plain:white','plain:cream','stripe:white,sky','plain:sky','check:white,sky','plain:pink','stripe:cream,rust']; TIES=['plain:wine','stripe:navy,wine','plain:navy','stripe:olive,mustard','plain:rust','plaid:green,navy,yellow']
def _suit(r,same=True): a=SUITS[int(r.integers(len(SUITS)))]; return dict(top=a,trousers=a if same or r.random()<.6 else ['twill:charcoal','twill:beige','twill:navy'][int(r.integers(3))],shirt=SHIRTS[int(r.integers(len(SHIRTS)))],tie=TIES[int(r.integers(len(TIES)))])
_c=lambda r,L: L[int(r.integers(len(L)))]
WEAR=dict(   # role -> (clothes, hair, colour of the hair, beard)
 khamiis=lambda r:(dict(zip(('top','trousers'),(_c(r,['linen:white','linen:cream','linen:sky','linen:beige','linen:grey']),)*2),hat=_c(r,['linen:white','twill:wine','check:white,charcoal','twill:charcoal']),over=_c(r,['check:white,wine','plaid:cream,olive,brown','linen:camel'])),_c(r,['curl','short','short']),_c(r,['black','black','grey']),_c(r,[None,'beard','longbeard'])),
 robe=lambda r:(dict(top=(k:=_c(r,['linen:cream','linen:white','stripe:cream,rust','linen:camel','linen:grey','stripe:white,blue','linen:sky'])),skirt=k,hat=_c(r,['linen:white','linen:cream','linen:mustard','linen:rust','linen:olive']),over=_c(r,['plain:wine','stripe:cream,blue','plain:olive','plain:brown','stripe:mustard,wine']),sash={'linen:white':'stripe:mustard,wine','stripe:cream,rust':'plain:olive','linen:grey':'stripe:cream,rust','stripe:white,blue':'plain:navy','linen:sky':'stripe:cream,rust'}.get(k,'plain:wine')),'short',_c(r,['black','black','grey','white','henna']),_c(r,['beard','longbeard','beard'])),
 thobe=lambda r:(dict(top='linen:white',trousers='linen:white'),'short','black',_c(r,['beard','goatee',None])),
 macawiis=lambda r:(dict(top=_c(r,['plain:white','linen:cream','plain:sky','check:white,olive','stripe:white,blue']),skirt=_c(r,['plaid:green,navy,mustard','check:rust,cream','plaid:navy,sky,white','tartan:brown,olive,mustard','check:teal,mustard','plaid:wine,navy,cream']),hat='linen:white',over=_c(r,['check:white,rust','linen:cream','plaid:cream,brown,olive'])),_c(r,['curl','short']),_c(r,['black','black','grey','henna']),_c(r,[None,'beard','longbeard'])),
 king=lambda r:(dict(top='linen:cream',skirt='linen:cream',hat='linen:white',over='velvet:wine',sash='stripe:mustard,wine'),'short','black','longbeard'),
 monarch=lambda r:(dict(top='velvet:navy',trousers='twill:cream',shirt='plain:white',tie='plain:white',over='velvet:wine'),'wave','brown','beard'),
 jilbab=lambda r:(dict(zip(('top','trousers'),(_c(r,['plain:charcoal','plain:brown','plain:teal','plain:olive','plain:wine','plain:navy','plain:rust','plain:violet']),)*2)),None,'black',None),
 hijab=lambda r:(dict(scarf=_c(r,['linen:cream','plain:rust','plain:teal','plain:mustard','linen:white','plain:wine','stripe:cream,rust','plain:navy']),top=_c(r,['plain:olive','plain:teal','plain:pink','plain:rust','plain:navy','plain:brown']),trousers='plain:charcoal',skirt=_c(r,['plain:charcoal','plain:brown','plain:navy','plaid:wine,navy,mustard'])),None,'black',None),
 girl=lambda r:(dict(scarf=_c(r,['linen:white','linen:cream','plain:pink','plain:sky']),top=_c(r,['plain:pink','plain:sky','plain:yellow']),skirt=_c(r,['plain:navy','plain:wine','check:white,red'])),None,'black',None),
 boy=lambda r:(dict(top=_c(r,['check:white,blue','stripe:cream,red','plain:yellow','plain:sky']),trousers=_c(r,['twill:camel','denim:blue','twill:charcoal'])),'curl','black',None),
 suit=lambda r:(_suit(r),_c(r,['side','back','short','curl','balding','wave']),_c(r,['dark','brown','black','grey','dark']),_c(r,[None,None,None,'beard'])),
 modern=lambda r:(dict(top=_c(r,['check:white,blue','denim:blue','plain:olive','stripe:white,navy','plaid:rust,navy,cream','plain:white','linen:sky','twill:camel']),trousers=_c(r,['denim:navy','twill:camel','twill:charcoal','denim:blue']),shirt='plain:white'),_c(r,['short','curl','side','crop','wave']),_c(r,['black','dark','brown']),_c(r,[None,'beard',None])),
 worker=lambda r:(dict(top=_c(r,['denim:blue','twill:olive','twill:camel','canvas:grey']),trousers=_c(r,['denim:navy','twill:brown','canvas:charcoal']),hat='twill:olive'),_c(r,['short','crop','curl']),_c(r,['black','dark']),_c(r,[None,'beard'])),
 soldier=lambda r:(dict(hat='satin:olive'),'crop',_c(r,['black','dark']),_c(r,[None])),
 soldier_old=lambda r:(dict(top=(k:=_c(r,['twill:olive','twill:camel','twill:grey'])),trousers=k,small=k,hat='satin:olive'),'short',_c(r,['dark','brown','black']),None),
 officer=lambda r:(dict(top=(k:=_c(r,['twill:navy','twill:olive','twill:charcoal'])),trousers=k,shirt='plain:white',tie='plain:black',hat=k),'short',_c(r,['dark','grey','black']),None),
 police=lambda r:(dict(top='twill:sky',trousers='twill:navy',small='twill:navy',hat='twill:navy'),'short','black',None),
 man1912=lambda r:(_suit(r),_c(r,['side','back']),_c(r,['dark','brown','grey']),None),
 woman1912=lambda r:(dict(top=(k:=_c(r,['velvet:wine','plain:navy','plain:cream','velvet:green','plain:violet','plain:brown'])),skirt=k,hat=_c(r,['velvet:charcoal','linen:cream','velvet:wine'])),'bob',_c(r,['brown','chestnut','dark']),None),
 cowboy=lambda r:(dict(top=_c(r,['check:rust,cream','denim:blue','plain:brown']),trousers='denim:navy',hat='leather_tan'),_c(r,['wave','side']),_c(r,['brown','chestnut']),_c(r,['beard'])))
HERO=dict(hos='134-34-26',gold_='mustard',blue_='blue',green_='green',dark_='charcoal',man=None,man2=None,woman=None)   # the colour by which one person is known through the film
def heroic(d,role,col):   # the main piece of cloth in the colour of the hero, woven as before
    if col is None: return d
    d=dict(d); 
    for p in ('top','skirt') if d.get('skirt') and role not in ('macawiis','hijab','girl') else ('skirt','over') if role=='macawiis' else ('top',):
        k=(d.get(p) or 'twill:x').split(':')[0]; dk={'134-34-26':'70-18-18','mustard':'brown','blue':'navy','green':'olive','charcoal':'black'}.get(col,'charcoal'); d[p]=f'{k}:{col}'+(f',{dk},cream' if k in ('tweed','plaid','tartan','check','windowpane','herringbone','stripe') else '')
    if role in ('khamiis','jilbab') : d['trousers']=d['top'] if role=='jilbab' else d.get('trousers')
    return d
def cast(M,X,role,pose='stand',at=(0,0,0),yaw=0.,color=None,seed=0,ratio=1.,rate=None,dress=None,hair=0,haircol=None,beard=0,skin=None,**k):
    """one person by role and pose. dress: stuffs that replace those of the role, e.g. dict(top='tweed:brown,black,camel',tie='plain:rust'); hair, haircol, beard; color: 'hos' and the others of HERO or the name of a colour"""
    r=np.random.default_rng(seed*7919+13); R=PP.ROLES[role]; j=int(r.integers(len(R['av']))); av=k.pop('av',R['av'][j]); hat_=k.pop('hat',R['hat'][j%len(R['hat'])] if R.get('pair') else R['hat'][int(r.integers(len(R['hat'])))]) or None; L=POSE[pose][R['sex']]; c,a,b=L[int(r.integers(len(L)))]; f0=k.pop('f0',r.uniform(a,b)); c=k.pop('clip',c); lo,hi=RATE.get(pose,(.16,.28)); o=dict(hat=hat_,seed=int(r.integers(6)),scale=k.pop('scale',r.uniform(*R.get('scale',(.95,1.01)))))
    if R.get('skirt') and pose!='crouch': o['skirt']=R['skirt']
    if R.get('over') and pose!='crouch': o['over']=R['over'][int(r.integers(len(R['over'])))]
    d,h,hc,bd=WEAR[role](np.random.default_rng(seed*31+7)); d=heroic(d,role,HERO.get(color,color)); d.update(dress or {})
    if R.get('stache') and not bd: o['stache']=R['stache'][int(r.integers(len(R['stache'])))]
    o.update(dress_=d,hair_=h if hair==0 else hair,haircol=haircol or hc,beard=bd if beard==0 else beard,skin=(None if skin=='white' else skin) or (tone(M,seed) if skin!='white' else 'porcelain')); o.update(k); return Per(M,X,av,c,f0,'man',at,yaw,r.uniform(lo,hi) if rate is None else rate,ratio=ratio,**o)
def crowd(M,X,n,area,roles=(('khamiis',.5),('macawiis',.2),('jilbab',.3)),poses=(('stand',.7),('talk',.3)),face=None,eye=None,seed=1,gap=.8,keep=(),y=0.,near=5.,mid=14.,wild=.5):
    rng=np.random.default_rng(seed); o=[]; P=PP.spread(rng,n,area,gap,keep); rw=np.array([w for _,w in roles],float); pw=np.array([w for _,w in poses],float); C=[P[int(rng.integers(len(P)))] for _ in range(max(1,n//4))] if P else []
    for k,(x,z) in enumerate(P):
        d=9e9 if eye is None else float(np.hypot(x-eye[0],z-eye[2])); ra=1. if d<near else .5 if d<mid else .25; ra=ra if eye is not None else .5; ro=roles[rng.choice(len(roles),p=rw/rw.sum())][0]; ps=poses[rng.choice(len(poses),p=pw/pw.sum())][0]
        if face is None: c=min(C,key=lambda q:(q[0]-x)**2+(q[1]-z)**2 if (q[0]-x)**2+(q[1]-z)**2>.01 else 9e9); yw=np.arctan2(c[0]-x,c[1]-z)
        elif np.isscalar(face): yw=face
        else: yw=np.arctan2(face[0]-x,face[1]-z)
        q=cast(M,X,ro,ps,(x,y(x,z) if callable(y) else y,z),yw+rng.uniform(-wild,wild),seed=seed*1000+k,ratio=ra); q.far=d>22.; o.append(q)
    return o

def _glasses(kind,M):   # on the smooth face: round, square or dark
    from shape import Geo, arc, curve
    out=[]; dark=kind in ('dark','aviator'); g=Geo(M); y,z=.098,.128; r=.024 if kind!='square' else .023; me='brass_brushed' if kind in ('round','aviator') else 'plastic:black'
    for s in (-1,1):
        a=np.linspace(0,2*np.pi,33); e=.55 if kind=='square' else 1.; P=np.stack([s*.033+r*1.12*np.sign(np.cos(a))*np.abs(np.cos(a))**e,y+r*np.sign(np.sin(a))*np.abs(np.sin(a))**e-(.004*(kind=='aviator')*np.cos(a)*s*-1),z-.010*np.abs(np.cos(a)*s+.35)+0*a],1); g.tube(P,.0016 if me!='plastic:black' else .0026,me,8); g.tube(curve([(s*.060,y+.006,z-.014),(s*.077,y+.006,.06),(s*.0785,y+.004,.0),(s*.074,y-.016,-.022)],12),.0016,me,6)
        g.raw(np.vstack([P[:-1],[[s*.033,y,z-.001]]]),[[i,(i+1)%32,32] for i in range(32)],'gloss:10-10-12' if dark else 'glasst')
    g.tube(curve([(-.010,y+.004,z-.003),(0,y+.009,z+.001),(.010,y+.004,z-.003)],7),.0015,me,6); q=g.pack()
    for m in np.unique(q[4]): t=q[3][q[4]==m]; w,i=np.unique(t,return_inverse=True); nm=[k for k,v_ in M.n.items() if v_==m][0]; out.append(((q[0][w].astype(float),q[1][w].astype(float),i.reshape(-1,3).astype(np.int32)),nm))
    return out
