# wear.py - the wardrobe: head wear, hair, skirts and robes, sarongs, shawls, cloaks, moustaches, sticks and bags
from rigs import *
_hc={}; _shell={}
def headtri(av):
    """head triangles without loose hair pieces (pony tails, hair cards), and the anchor points of the face"""
    h=av.split('+')[-1]
    if h in _hc: return _hc[h]
    m=mesh(h,1.); S=skel(h); T=m['tri'][m['mat']==1]; u,i=np.unique(np.round(m['v'][np.unique(T)],5),axis=0,return_inverse=True); vi=np.unique(T); rm=np.zeros(len(m['v']),int); rm[vi]=i.reshape(-1); Q=rm[T]; par=np.arange(len(u))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for a,b,c in Q: a,b,c=f(a),f(b),f(c); par[b]=a; par[f(c)]=f(a)
    r=np.array([f(a) for a in range(len(u))]); lab=r[Q[:,0]]; big=np.bincount(lab).argmax(); bb=u[r==big]; lo,hi=bb.min(0),bb.max(0); keep=np.zeros(len(T),bool)
    for l in np.unique(lab):
        q=u[r==l]; keep[lab==l]=(l==big) or bool(np.all(q.min(0)>lo-.006) and np.all(q.max(0)<hi+.006) and q[:,2].mean()>.02)
    g=lambda b: S['P'][S['ix']['Bip01 '+b]]; eye=(g('REye')+g('LEye'))/2; top=bb[:,1].max(); sk=bb[bb[:,1]>eye[1]-.02]; c=np.array([0,eye[1]+.018,(sk[:,2].min()+sk[:,2].max())/2]); b_=bb[bb[:,1]>eye[1]-.12]
    if h[0]=='f' or h[:2] in ('bf','mf'):
        A=m['v'][T]; cen=A.mean(1); d=cen-c; r=np.linalg.norm(d,axis=1); d/=r[:,None]; E1,E2,A0=A[:,1]-A[:,0],A[:,2]-A[:,0],A[:,0]-c; r0=np.zeros(len(T)); K_=np.where(keep)[0]
        for k in range(0,len(T),256):
            q=d[k:k+256]; P=np.cross(q[:,None],E2[K_][None]); det=(E1[K_][None]*P).sum(-1); inv=1/np.where(np.abs(det)<1e-12,1e-12,det); Tv=-A0[K_]; uu=(Tv[None]*P).sum(-1)*inv; Qv=np.cross(Tv,E1[K_]); vv=(q[:,None]*Qv[None]).sum(-1)*inv; t=(E2[K_]*Qv).sum(-1)[None]*inv; ok=(uu>=-.02)&(vv>=-.02)&(uu+vv<=1.02)&(t>.045); r0[k:k+256]=np.where(ok,t,9).min(1)
        keep=keep&~((cen[:,2]<c[2]-.035)&(cen[:,1]>g('Neck')[1]-.34)&(r>r0+.007))
    _hc[h]=dict(T=T[keep],keep=keep,v=m['v'],n=m['n'],c=c,top=top,eye=eye,lip=g('MUpperLip'),mr=g('RMouthCorner'),ml=g('LMouthCorner'),nose=g('MNose'),neck=g('Neck'),main=u,lab=(r==big)); return _hc[h]
def ray(av,o,D):
    """distance from o to the skin along unit directions D (n,3), outermost hit"""
    H=headtri(av); A=H['v'][H['T'][:,0]]-o; E1=H['v'][H['T'][:,1]]-o-A; E2=H['v'][H['T'][:,2]]-o-A; out=np.zeros(len(D))
    for k in range(0,len(D),256):
        d=D[k:k+256]; P=np.cross(d[:,None],E2[None]); det=(E1[None]*P).sum(-1); inv=1/np.where(np.abs(det)<1e-12,1e-12,det); Tv=-A; u=(Tv[None]*P).sum(-1)*inv; Qv=np.cross(Tv,E1); v=(d[:,None]*Qv[None]).sum(-1)*inv; t=(E2*Qv).sum(-1)[None]*inv; ok=(u>=-.01)&(v>=-.01)&(u+v<=1.01)&(t>0); out[k:k+256]=np.where(ok,t,0).max(1)
    return out
def hairline(u): # elevation (deg) of the hairline, u = azimuth from the front
    a=np.abs(np.degrees((u+np.pi)%(2*np.pi)-np.pi)); return np.interp(a,[0,25,45,60,72,82,92,104,120,150,180],[47,45,38,26,8,-6,-4,-16,-27,-34,-36])
def updo(av,na=160,nv=22,style=0,seed=0):
    """hair rolled up and away from the face over a pad, knot at the back of the crown"""
    k=(av.split('+')[-1],na,nv,style,seed)
    if k in _shell: return _shell[k]
    H=headtri(av); rng=np.random.default_rng(seed+77); c=H['c']; u=np.linspace(0,2*np.pi,na,endpoint=False); e0=np.radians(hairline(u)); w=np.linspace(0,1,nv)**1.25; E=e0[None]+(np.pi/2-e0[None])*w[:,None]; U=np.broadcast_to(u,E.shape)
    D=np.stack([np.sin(U)*np.cos(E),np.sin(E),np.cos(U)*np.cos(E)],-1); R=ray(av,c,D.reshape(-1,3)).reshape(E.shape); m=R[R>.03].mean(); R=np.where(R<.03,m,R)
    for _ in range(3): R=.25*np.roll(R,1,1)+.5*R+.25*np.roll(R,-1,1)
    a=np.abs((u+np.pi)%(2*np.pi)-np.pi); T=np.interp(np.degrees(a),[0,40,80,110,150,180],[.030,.034,.036,.033,.026,.024] if style==0 else [.020,.024,.028,.028,.026,.024]); rise=1-np.exp(-w/.10); dome=np.interp(w,[0,.35,.7,1.],[1.,1.05,.78,.62]); t=T[None]*(rise*dome)[:,None]
    ph=u*1.; n1=np.sin(ph*23+1.3+2.2*w[:,None])+.6*np.sin(ph*41+4+1.4*np.sin(3*u)[None]); n2=np.sin(ph*67+2*w[:,None]+.8*np.sin(5*u)[None]) if na>=120 else 0; t=t*(1+.055*n1*rise[:,None]+.035*n2*rise[:,None])+.0015
    X=c+D*(R+t)[...,None]; X[0]=c+D[0]*(R[0]-.004)[...,None]; parts=[_gr(X,True)]
    # knot: a flattened coil
    d=np.array([0,np.sin(.62),-np.cos(.62)]); o=c+d*(ray(av,c,d[None])[0]+.030); n_=18 if na<120 else 40; th=np.linspace(0,2*np.pi,n_,endpoint=False); ps=np.linspace(-np.pi/2,np.pi/2,9 if na<120 else 20); P_,T_=np.meshgrid(ps,th,indexing='ij'); rr=.047*(1+.07*np.sin(3*T_+7*P_)+.03*np.sin(11*T_+16*P_)); Y=np.stack([rr*np.cos(P_)*np.cos(T_),rr*np.sin(P_)*.80,rr*np.cos(P_)*np.sin(T_)],-1); a_=np.cross([0,1,0],d); an=np.arccos(d[1]); Y=Y@axis(a_,an).T+o; parts.append(_gr(Y,True)); _shell[k]=_join(parts); return _shell[k]
def _gr(X,closed=False):
    """grid of points -> (v,n,t) with smooth normals pointing outwards"""
    a,b=X.shape[:2]; I=np.arange(a*b).reshape(a,b); jb=np.arange(b) if closed else np.arange(b-1); q=np.stack([I[:-1][:,jb],I[:-1][:,(jb+1)%b],I[1:][:,(jb+1)%b],I[1:][:,jb]],-1).reshape(-1,4); t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); v=X.reshape(-1,3); n=vnorm(v,t); s=np.sign(((v-v.mean(0))*n).sum()) or 1.; return v,n*s,t.astype(np.int32)
def _join(P):
    V=[];N=[];T=[];c=0
    for v,n,t in P: V.append(v);N.append(n);T.append(t+c);c+=len(v)
    return np.concatenate(V),np.concatenate(N),np.concatenate(T)
def _mv(p,pos=(0,0,0),R=None):
    v,n,t=p
    if R is not None: v=v@R.T; n=n@R.T
    return v+np.asarray(pos),n,t
def _lathe(prof,seg,sx=1.,sz=1.,f=None):
    prof=np.asarray(prof,float); a=np.linspace(0,2*np.pi,seg,endpoint=False); X=np.stack([np.outer(prof[:,0],np.sin(a))*sx,np.repeat(prof[:,1:2],seg,1),np.outer(prof[:,0],np.cos(a))*sz],-1)
    if f is not None: X=f(X,np.broadcast_to(a,X.shape[:2]),np.repeat(prof[:,:1],seg,1))
    return _gr(X,True)
def _fine(pr,lod=0):
    pr=np.asarray(pr,float)
    if lod>1: return pr
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]; n=len(pr); t=np.linspace(0,d[-1],26 if lod==0 else 14); i=np.clip(np.searchsorted(d,t,side='right')-1,0,n-2); u=((t-d[i])/(d[i+1]-d[i]))[:,None]; g=np.gradient(pr,d,axis=0); h=(d[i+1]-d[i])[:,None]; a,b=pr[i],pr[i+1]; return (2*u**3-3*u**2+1)*a+(u**3-2*u**2+u)*h*g[i]+(-2*u**3+3*u**2)*b+(u**3-u**2)*h*g[i+1]
def _blob(o,r,seg=8,sq=(1,1,1),lump=0.,ph=0.):
    p=np.linspace(-np.pi/2,np.pi/2,max(4,seg//2+1)); t=np.linspace(0,2*np.pi,seg,endpoint=False); P,T=np.meshgrid(p,t,indexing='ij'); rr=r*(1+lump*np.sin(5*T+ph)*np.cos(P)**2+lump*.6*np.sin(3*P*2+ph)); return _gr(np.stack([rr*np.cos(P)*np.sin(T)*sq[0],rr*np.sin(P)*sq[1],rr*np.cos(P)*np.cos(T)*sq[2]],-1)+np.asarray(o),True)
def _tube(pts,r,seg=8,flat=1.):
    p=np.asarray(pts,float); n=len(p); T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; up=np.array([0,1,0.]) if abs(T[0,1])<.9 else np.array([1,0,0.]); r=np.broadcast_to(np.asarray(r,float),(n,)); X=[]
    for i in range(n): a=np.cross(T[i],up); a/=np.linalg.norm(a)+1e-9; b=np.cross(a,T[i]); up=b; th=np.linspace(0,2*np.pi,seg,endpoint=False); X.append(p[i]+r[i]*(np.outer(np.cos(th),a)+flat*np.outer(np.sin(th),b)))
    return _gr(np.array(X),True)
def _bow(o,s,seg=8,R=None):
    L=[]
    for sx in (-1,1):
        t=np.linspace(0,2*np.pi,12); X=np.stack([sx*s*(.55-.55*np.cos(t)),s*.42*np.sin(t),0*t],-1); w=s*.36; L.append(_gr(np.stack([X+[0,0,-w],X+[0,0,-w*.3],X+[0,0,w*.3],X+[0,0,w]]),True))
    L.append(_blob((0,0,0),s*.24,8)); q=_join(L); return _mv(q,o,R)
def plume(o,L=.34,seg=8,yaw=0.,rise=.05,drop=.10,w=.048):
    """ostrich feather lying along the brim and curling down at the tip"""
    n=30 if seg>6 else 9; s=np.linspace(0,1,n); c=np.stack([.05*np.sin(2.4*s),rise*np.sin(np.pi*np.minimum(1,s*1.2))-drop*s**2.4,-L*s*(1-.12*s**3)],-1); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); up=np.array([0,1.,0]); th=np.linspace(0,2*np.pi,22 if seg>6 else 8,endpoint=False); X=[]
    for i in range(n):
        a=np.cross(T[i],up); a/=np.linalg.norm(a); b=np.cross(a,T[i]); e=np.sin(np.pi*np.clip(s[i]*.90+.09,0,1))**.62; side=np.abs(np.cos(th)); brb=1+(.13*np.sin(s[i]*70+side*5)+.07*np.sin(s[i]*31+2))*side if seg>6 else 1.; X.append(c[i]+np.outer(np.cos(th)*w*e*brb,a)+np.outer(np.sin(th)*w*.36*e*(1+.25*np.cos(th)**2),b)-T[i]*(side**2*.022*e)[:,None])
    return _mv(_gr(np.array(X),True),o,rotY(yaw))
def hat(kind,lod=0,seed=0):
    """origin: the middle of the head opening. lod 0 = near"""
    rng=np.random.default_rng(seed*13+5); sg=(40,20,12)[lod]; P=[]; ph=rng.uniform(0,6)
    if kind in ('picture','cartwheel','straw'):
        R={'picture':.215,'cartwheel':.255,'straw':.185}[kind]; cr={'picture':.112,'cartwheel':.118,'straw':.098}[kind]; h={'picture':.115,'cartwheel':.095,'straw':.085}[kind]; un=.026 if kind!='straw' else .006; up=.05 if kind=='picture' else .012
        def f(X,a,r): k=np.clip((r-cr)/(R-cr),0,1); X=X.copy(); X[...,1]+=k**1.6*(un*np.sin(2*a+ph)+up*np.clip(np.sin(a-1.2),0,1)**2-.010); return X
        rr=np.linspace(cr-.012,R,6 if lod<2 else 3); P.append(_lathe([[x,.004] for x in rr]+[[R+.003,.0]]+[[x,-.004] for x in rr[::-1]],sg,1.,1.05,f)); s=np.linspace(0,1,6)
        P.append(_lathe(_fine([[cr-.004,-.004],[cr,.012],[cr*1.03,h*.45],[cr*1.02,h*.78],[cr*.86,h*.97],[cr*.5,h*1.05],[.001,h*1.06]],lod),sg,1.,1.06)); P.append(_lathe([[cr*1.02,.004],[cr*1.05,.006],[cr*1.055,.036],[cr*1.03,.040]],sg,1.,1.06))
        d=rng.integers(3) if kind!='straw' else 2
        if d==0: y_=rng.uniform(-.25,.05); P.append(plume((.085,h*.42,.10),.36,10 if lod==0 else 6,y_,.045,.085)); P.append(plume((.075,h*.62,.07),.30,10 if lod==0 else 6,y_+.38,.050,.05,.040)); P.append(_blob((.098,h*.36,.095),.022,10,(1,1,.7),.1))
        elif d==1:
            for k in range(11 if lod<2 else 6): a=rng.uniform(-.3,2.6); q=cr*1.10+rng.uniform(0,.022); P.append(_blob((q*np.sin(a),.028+rng.uniform(0,.045),q*np.cos(a)),rng.uniform(.020,.030),10 if lod==0 else 6,(1,.8,1),.22,rng.uniform(0,6)))
        else: P.append(_bow((cr*1.02*np.sin(1.2),.036,cr*1.05*np.cos(1.2)),.075 if kind!='straw' else .05,8,rotY(1.2)))
    elif kind=='toque':
        P.append(_lathe(_fine([[.098,-.012],[.110,.0],[.117,.030],[.116,.062],[.098,.092],[.055,.106],[.001,.109]],lod),sg,1.,1.06)); P.append(_lathe([[.111,.0],[.121,.004],[.126,.020],[.122,.036],[.116,.040]],sg,1.,1.06)); P.append(_mv(plume((0,0,0),.24,10 if lod==0 else 6,0.,.02,.07,.036),(.095,.060,.055),axis((1,0,0),-1.05)@rotY(.25))); P.append(_blob((.100,.052,.070),.021,10,(1,1,.7),.1))
    elif kind in ('bowler','homburg','top'):
        R,cl={'bowler':(.158,.022),'homburg':(.162,.018),'top':(.160,.022)}[kind]
        def f(X,a,r): k=np.clip((r-.10)/(R-.10),0,1); X=X.copy(); X[...,1]+=k**1.5*(cl*np.abs(np.sin(a))**2-.010*np.abs(np.cos(a))**2); return X
        P.append(_lathe([[.094,.004],[.125,.003],[R-.006,.005],[R,.010],[R+.002,.004],[R-.004,-.002],[.125,-.004],[.094,-.004]],sg,.93,1.12,f))
        if kind=='bowler': pr=[[.100,-.004],[.103,.012],[.106,.045],[.104,.078],[.094,.104],[.073,.123],[.040,.133],[.001,.136]]
        elif kind=='top': pr=[[.100,-.004],[.101,.02],[.097,.07],[.099,.125],[.106,.160],[.103,.164],[.001,.165]]
        else: pr=[[.100,-.004],[.103,.012],[.103,.055],[.097,.095],[.080,.118],[.058,.121],[.030,.108],[.001,.104]]
        P.append(_lathe(_fine(pr,lod),sg,.93,1.12)); P.append(_lathe([[.102,.004],[.1065,.005],[.1075 if kind!='top' else .1045,.034],[.103 if kind!='top' else .099,.037]],sg,.93,1.12))
        if lod<2: P.append(_bow((-.100,.020,0),.022,6,rotY(np.pi/2)))
    elif kind=='cap':
        def f(X,a,r): X=X.copy(); X[...,1]+=.018*np.cos(a)*-1*np.clip(r/.12,0,1); X[...,1]+=.0035*np.abs(np.sin(4*a))*np.clip(r/.10,0,1); return X
        P.append(_lathe(_fine([[.099,-.020],[.103,-.004],[.128,.010],[.138,.026],[.128,.044],[.090,.058],[.040,.064],[.001,.065]],lod),sg,.96,1.10,f)); P.append(_lathe([[.099,-.020],[.1045,-.018],[.1055,.004],[.103,.006]],sg,.95,1.08)); P.append(_blob((0,.066,0),.011,8,(1,.6,1)))
        a=np.linspace(-1.15,1.15,14 if lod<2 else 7); X=[]
        for k,(r0,y) in enumerate(((.100,-.012),(.128,-.016),(.150,-.026),(.153,-.030),(.128,-.021),(.100,-.018))): X.append(np.stack([np.sin(a)*r0*.93*(1-.0*a),y+0*a-.012*(np.abs(a)/1.15)**2*(r0-.1)/.05,np.cos(a)*r0*(1.06+.05*np.cos(a))],-1))
        P.append(_gr(np.array(X)))
    elif kind=='sailor':   # boys' and girls' round hat
        P.append(_lathe([[.090,.004],[.120,.006],[.150,.022],[.152,.020],[.120,.0],[.090,-.004]],sg,1,1.05)); P.append(_lathe([[.094,-.004],[.098,.02],[.094,.055],[.07,.072],[.001,.076]],sg,1,1.05)); P.append(_lathe([[.099,.004],[.102,.006],[.101,.026],[.097,.028]],sg,1,1.05)); P.append(_bow((0,.018,-.104),.045,6))
    elif kind=='turban':   # one long cloth wound round and round, with a loose end behind
        n=(170,90,44)[lod]; th=np.linspace(0,2*np.pi*5.2,n); q=th/th[-1]; r=np.interp(q,[0,.16,.42,.70,1.],[.090,.100,.102,.082,.046]); y=np.interp(q,[0,.20,.50,.80,1.],[-.018,.006,.046,.082,.104])+np.interp(q,[0,1],[.022,.007])*np.sin(th+ph); P.append(_tube(np.stack([r*np.sin(th),y,r*np.cos(th)*1.11],-1),np.interp(q,[0,.5,1.],[.020,.0235,.018])*(1+.08*np.sin(th*6.3)+.05*np.sin(th*15)),(14,9,6)[lod],1.10)); P.append(_lathe(_fine([[.096,-.012],[.097,.034],[.080,.078],[.043,.106],[.001,.114]],lod),sg,1.,1.10))
        if lod<2 and seed%2: e=np.linspace(0,1,9); u=np.linspace(-1,1,7); P.append(_gr(np.array([np.stack([u*(.030+.012*k)+.02,0*u+.02-.30*k,-.118*1.10-.010*np.sin(np.pi*k)-.012*k+.006*np.sin(u*5+k*3)],-1) for k in e])))
    elif kind=='kufi': P.append(_lathe([[.099,-.012],[.1035,-.008],[.1045,.020],[.1035,.050],[.096,.064],[.060,.070],[.001,.071]],sg,.97,1.10))
    elif kind=='fez': P.append(_lathe([[.100,-.012],[.1015,.0],[.096,.05],[.088,.100],[.084,.104],[.001,.105]],sg,.97,1.10)); P.append(_tube([(0,.106,0),(-.03,.112,-.05),(-.045,.09,-.095),(-.05,.03,-.112)],[.004,.004,.005,.011],7)); P.append(_blob((0,.107,0),.007,8))
    elif kind in ('helmet','brodie','cowboy'):
        if kind=='helmet': f=lambda X,a,r: X+np.stack([0*r,-.020*np.clip((r-.115)/.03,0,1)*(1-np.cos(2*a))*.5-.012*np.clip((r-.115)/.03,0,1)*np.clip(-np.cos(a),0,1),0*r],-1); P.append(_lathe(_fine([[.146,-.030],[.143,-.022],[.128,.010],[.122,.050],[.100,.092],[.060,.114],[.001,.121]],lod),sg,.94,1.10,f)); P.append(_lathe([[.146,-.030],[.140,-.032],[.120,.0]],sg,.94,1.10,f))
        elif kind=='brodie': P.append(_lathe(_fine([[.172,-.010],[.165,-.004],[.120,.014],[.110,.045],[.085,.078],[.045,.092],[.001,.095]],lod),sg,.96,1.08)); P.append(_lathe([[.172,-.010],[.165,-.013],[.118,.004]],sg,.96,1.08))
        else:
            f=lambda X,a,r: X+np.stack([0*r,.055*np.clip((r-.11)/.075,0,1)**1.4*np.abs(np.sin(a))**2-.014*np.clip((r-.11)/.075,0,1)*np.abs(np.cos(a)),0*r],-1); rr=np.linspace(.098,.185,6); P.append(_lathe([[x,.004] for x in rr]+[[.187,.0]]+[[x,-.004] for x in rr[::-1]],sg,.95,1.12,f)); P.append(_lathe(_fine([[.099,-.004],[.103,.012],[.100,.070],[.092,.112],[.062,.122],[.030,.108],[.001,.104]],lod),sg,.90,1.12)); P.append(_lathe([[.102,.004],[.1065,.006],[.105,.030],[.101,.032]],sg,.90,1.12))
    elif kind=='peaked':   # an officer's cap
        f=lambda X,a,r: X+np.stack([0*r,.020*np.cos(a)*np.clip(r/.13,0,1)*(X[...,1]>.03),0*r],-1); P.append(_lathe(_fine([[.099,-.022],[.1035,-.018],[.1040,.022],[.130,.048],[.136,.060],[.120,.072],[.060,.078],[.001,.078]],lod),sg,.96,1.08,f)); P.append(_blob((0,.022,.116),.012,8,(1,1.1,.5))); a=np.linspace(-1.1,1.1,14 if lod<2 else 7); X=[]
        for r0,y in ((.100,-.010),(.126,-.020),(.150,-.040),(.152,-.043),(.126,-.026),(.100,-.018)): X.append(np.stack([np.sin(a)*r0*.93,y+0*a-.010*(np.abs(a)/1.1)**2*(r0-.1)/.05,np.cos(a)*r0*(1.06+.05*np.cos(a))],-1))
        P.append(_gr(np.array(X)))
    elif kind=='crown':   # a plain ring with leaf points, no sign of any faith on it
        P.append(_lathe([[.106,-.010],[.111,-.008],[.112,.026],[.107,.028]],sg,.97,1.09))
        for k in range(10): a=2*np.pi*k/10; c,s=np.cos(a),np.sin(a); h=.042 if k%2==0 else .026; X=np.array([[(.109*s+w_*c*.026)*.97,y,(.109*c-w_*s*.026)*1.09] for y,w_ in ((.022,-1),(.022,1),(.022+h,.0))]); P.append((np.vstack([X,X*[1.03,1,1.03]]),np.repeat([[s,0,c]],6,0),np.array([[0,1,2],[3,4,5],[2,1,0],[5,4,3]],np.int32))); P.append(_blob((.109*s*.97,.024+h,.109*c*1.09),.008,8))
    return _join(P)
HATY=dict(turban=.058,kufi=.060,fez=.060,helmet=.094,brodie=.080,cowboy=.080,peaked=.072,crown=.060,picture=.066,cartwheel=.064,straw=.066,toque=.060,bowler=.080,homburg=.080,top=.078,cap=.084,sailor=.066)
def headwear(av,kind=None,hair=False,lod=0,seed=0,tilt=(0,0),stache=None,dy=0.):
    """everything fixed to the head: list of (v,n,t) in rest position"""
    H=headtri(av); o=[]
    if hair: o.append(updo(av,(160,72,40)[lod],(22,12,8)[lod],seed%2,seed%3))
    if kind:
        c=H['c']; kid=av[0]=='c'; yb=H['top']-HATY[kind]+dy+(.018 if hair else 0); z=c[2]; k=1.10 if hair else .92 if kid else .95 if kind=='cap' else 1.03 if kind in ('turban','crown') else 1.0
        q=hat(kind,lod,seed); o.append(_mv((q[0]*k,q[1],q[2]),(0,yb,z-(.012 if hair else -.004)),axis((1,0,0),(-.10 if hair else -.02)+tilt[0])@axis((0,0,1),tilt[1])))
    if stache: o.append(moustache(av,stache,lod))
    return _join(o) if o else None
def moustache(av,kind='chevron',lod=0):
    H=headtri(av); a=H['mr']; b=H['ml']; m=(a+b)/2; hw=abs(a[0]-b[0])/2; n=33 if lod==0 else 13; s=np.linspace(-1,1,n); w=dict(chevron=1.12,handlebar=1.42,brush=.72)[kind]; x=s*hw*w; yb=m[1]+.0125
    y=yb-.0050*np.abs(s)**1.5 if kind!='handlebar' else yb-.0075*np.sin(np.pi*np.clip(np.abs(s)*1.05,0,1))+.010*np.clip(np.abs(s)-.62,0,1)/.38
    D=np.stack([np.zeros(n)*0,np.zeros(n),np.ones(n)],-1); O=np.stack([x,y,np.full(n,-.05)],-1); z=np.array([ray(av,O[i],D[i:i+1])[0] for i in range(n)])-.05; z=np.where(np.abs(s)>.96,z,z); h=(.0068 if kind!='brush' else .0062)*np.clip(1-np.abs(s)**(3 if kind!='handlebar' else 1.6),.10,1); d=.0062*np.clip(1-np.abs(s)**2.6,.18,1); d=d*(1-.25*np.exp(-(s/.05)**2)); th=np.linspace(0,2*np.pi,14 if lod==0 else 7,endpoint=False); X=[]
    for i in range(n): k=1+.10*np.sin(9*th+s[i]*30); X.append(np.stack([np.full(len(th),x[i])+.0015*np.sin(5*th),y[i]+h[i]*np.cos(th)*k,z[i]+d[i]*np.sin(th)*k],-1))
    return _gr(np.array(X),True)
def collar(av,h=.055,seg=36,y0=None,r=.004):
    """high standing collar round the neck, fixed to the neck bone"""
    H=headtri(av); m=H['v'][np.unique(H['T'])]; y0=H['neck'][1]-.022 if y0 is None else y0; th=np.linspace(0,2*np.pi,seg,endpoint=False); D=np.stack([np.sin(th),np.cos(th)],-1); X=[]; zc=H['neck'][2]
    def rad(y):
        q=m[(np.abs(m[:,1]-y)<.016)]; q=q[np.hypot(q[:,0],q[:,2]-zc)<.085]; rr=((q[:,[0,2]]-[0,zc])@D.T).max(0) if len(q)>5 else np.full(seg,.055); return .25*np.roll(rr,1)+.5*rr+.25*np.roll(rr,-1)
    R0=np.minimum(rad(y0+.012),.078); R1=np.minimum(rad(y0+h),.066); tl=.012*np.cos(th)
    for f,k in ((-.25,.016),(0,.007),(.35,r),(.75,r),(1.,r+.0005),(1.02,r-.0025),(.6,r-.003)): R=(R0*(1-f)+R1*f)+k; X.append(np.stack([R*D[:,0],y0+h*f-tl*max(f,0),zc+R*D[:,1]],-1))
    return _gr(np.array(X),True)
def _band(p,y,lo,hi):
    """the points of a body near height y; wider when they do not go all the way round"""
    for k in range(5):
        b=p[(p[:,1]>y-lo)&(p[:,1]<y+hi)]
        if len(b)>7 and len(np.unique(((np.arctan2(b[:,0],b[:,2])+np.pi)/(np.pi/4)).astype(int)%8))>=5: return b
        lo+=.022; hi+=.022 if hi>.01 else 0
    return b
def gown(v,off,cls,seed=0,top=1.05,bot=.045,nr=22,na=64,hem=(.205,.262),fold=.026,nf=13,drape=1.,waist=None,inner=0.,more=None,sit=False):
    """long skirt: follows waist and hips, then falls straight in soft pleats to the ankle; the walking legs push it from inside"""
    rng=np.random.default_rng(seed+3); th=np.linspace(0,2*np.pi,na,endpoint=False); ph=np.linspace(0,2*np.pi,40,endpoint=False); D=np.stack([np.sin(ph),np.cos(ph)],-1); p=v-off; q=p[cls==0]; q2=p[(cls==0)|((cls==2)&(p[:,1]>(.16 if bot>.10 else .055)))] if sit else p[cls!=1]   # who sits: a long skirt lies over the feet, under a short one (sarong) flat feet come out in front
    if more is not None and len(more): m_=more-off; q2=np.concatenate([q2,m_]); q=np.concatenate([q,m_[m_[:,1]>.55]])   # what is really worn under it
    f=np.linspace(0,1,nr); ys=top+(bot-top)*f**.92; cosd=np.cos(ph[None]-th[:,None]); Rr=[]
    if waist: n1=max(3,nr//4); ys=np.r_[np.linspace(top,waist+.052,n1),waist+.018,waist-.018,waist-.052+(bot-waist+.052)*np.linspace(0,1,nr-n1)**.95]; nr=len(ys); f=np.clip((top-ys)/(top-bot),0,1)**(1/.92)   # rows where the sash lies
    for y in ys:
        s=q if y>.62 else q2; b=_band(s,y,.045,.045) if y<top-.06 else _band(s,y,.055,.002)
        h=(b[:,[0,2]]@D.T).max(0) if len(b) else np.full(len(ph),.05); Rr.append(np.where(cosd>.2,h[None]/np.maximum(cosd,.2),9).min(1))
    Rr=np.array(Rr); hip=int(np.argmin(np.abs(ys-.90)))
    # cloth cannot follow legs back inwards: below the hip it keeps falling at least straight down
    base=Rr[:hip+1].max(0)*np.ones((nr,1)); F=np.clip((ys-ys[hip])/(bot-ys[hip]),0,1)[:,None]; back=np.clip(-np.cos(th),0,1)**1.5; hemr=hem[0]+(hem[1]-hem[0])*back; fall=base*(1-F)+np.maximum(hemr,base[0]*.9)[None]*F; of=.0035+.0095*np.clip((top-ys)/.09,0,1)[:,None]; R2=np.where(ys[:,None]>ys[hip],Rr+of,np.maximum(Rr+of,fall))
    for _ in range(3): R2=np.vstack([R2[:1],.25*R2[:-2]+.5*R2[1:-1]+.25*R2[2:],R2[-1:]]); R2=.25*np.roll(R2,1,1)+.5*R2+.25*np.roll(R2,-1,1)
    wide_=np.maximum(Rr,np.maximum(np.roll(Rr,1,1),np.roll(Rr,-1,1))); R2=np.maximum(R2,np.where(ys[:,None]<ys[hip],wide_,Rr)+of*.7); R2[0]=Rr[0]+(.002 if top<1.15 and not waist else -.004);   # a heel is a sharp corner: the columns beside it must know of it
    if sit:
        for k in range(1,nr): R2[k]=np.maximum(R2[k],R2[k-1]*(1-.30*(ys[k-1]-ys[k])/max(top,.3)))   # from the knees it hangs down
    a=rng.uniform(0,6.28,4); amp=fold*np.clip((top-.10-ys)/(top-.10-bot),0,1)**.8*(1+.6*(ys<.35)*0); w=nf*th+a[0]+.7*np.sin(2*th+a[1])+.35*np.sin(3*f[:,None]*2+a[2]); pl=(1-np.abs(np.sin(w/2))**.75)*2-1; pl2=np.sin(2.3*nf*th+a[3]+1.2*f[:,None]); R2=R2+amp[:,None]*(.75*pl*-1*.6+.28*pl2+.35)
    if waist: g=np.exp(-(np.clip(np.abs(ys-waist)-.054,0,9)/.048)**2)[:,None]; R2=R2*(1-g)+(np.minimum(R2,Rr+.010+.004*np.cos(17*th+a[1])*(1-g)))*g   # drawn in by the sash
    X=np.stack([R2*np.sin(th),np.repeat(ys[:,None],na,1),R2*np.cos(th)],-1)
    X=X+off; vv,n,t=_gr(X,True); s=np.sign(((vv-off)*n*[1,0,1]).sum()); return vv,n*s,t
def ring(v,off,cls,y,w=.045,r=.012,na=40,band=.05):
    """belt or sash at height y"""
    th=np.linspace(0,2*np.pi,na,endpoint=False); D=np.stack([np.sin(th),np.cos(th)],-1); p=v-off; b=_band(p[cls==0],y,band,band)
    if len(b)<6: return None
    cosd=np.cos(th[None]-th[:,None]); h=(b[:,[0,2]]@D.T).max(0); R=np.where(cosd>.2,h[None]/np.maximum(cosd,.2),9).min(1); R=.25*np.roll(R,1)+.5*R+.25*np.roll(R,-1); X=[np.stack([(R+k)*np.sin(th),np.full(na,y+dy),(R+k)*np.cos(th)],-1)+off for dy,k in ((-w/2,.0),(-w/2+.004,r),(0,r*1.25),(w/2-.004,r),(w/2,.0))]; return _gr(np.array(X),True)
def sashends(g,off,y,th0=.42,L=.36,w=.052,na=6,nr=9,seed=0):
    """the knot of a sash and its two hanging ends; g: the points of the robe under it"""
    q=g-off; r=np.hypot(q[:,0],q[:,2]); a=np.arctan2(q[:,0],q[:,2]); rg=np.random.default_rng(seed+5); P=[]
    def out(y_,t): c=(np.abs(q[:,1]-y_)<.05)&(np.abs(a-t)<.22); return r[c].max() if c.sum()>1 else .16
    for k,(dt,l) in enumerate(((-.10,L),(.12,L*rg.uniform(.72,.9)))):
        ys=y-.012-np.linspace(0,l,nr); R=np.maximum.accumulate([out(v,th0+dt) for v in ys])+.010+.006*k; X=[]
        for i,(v,R_) in enumerate(zip(ys,R)): u=np.linspace(-1,1,na); f=i/(nr-1); ww=w*(.55+.45*min(1,f*3)); X.append(np.stack([(u*ww*.5+dt*.12+.012*np.sin(f*4+k)),np.full(na,v),.005*np.cos(u*7+k)*min(1,f*3)],-1)@rotY(th0).T+[np.sin(th0)*R_,0,np.cos(th0)*R_])
        P.append(_gr(np.array(X)+off))
    P.append(_blob(np.array([np.sin(th0)*(out(y,th0)+.022),y,np.cos(th0)*(out(y,th0)+.022)])+off,.024,12,(1.25,.95,.7),.10)); return _join(P)
def parasol(open_=True,R=.44,seg=8,lod=0):
    """origin at the grip, shaft along +y"""
    P=[]
    if open_:
        P.append(_tube([(0,-.10,0),(0,.4,0),(0,1.00,0)],[.007,.006,.005],6)); n=6 if lod<2 else 4; s=np.linspace(0,1,n); a=np.linspace(0,2*np.pi,seg*(4 if lod==0 else 2),endpoint=False); X=[]
        for q in s: sc=1-.075*np.abs(np.sin(a*seg/2))*q; X.append(np.stack([R*np.sin(q*1.25)/np.sin(1.25)*sc*np.sin(a),.95-.20*(1-np.cos(q*1.45))-.012*np.abs(np.sin(a*seg/2))*q,R*np.sin(q*1.25)/np.sin(1.25)*sc*np.cos(a)],-1))
        P.append(_gr(np.array(X),True)); P.append(_tube([(0,-.10,0),(0,-.135,.012),(0,-.142,.036),(0,-.125,.052)],.007,6))
    else: P.append(_tube([(0,.06,0),(0,.02,0),(0,-.10,0),(0,-.45,0),(0,-.72,0),(0,-.86,0)],[.008,.008,.017,.022,.012,.004],8)); P.append(_tube([(0,.06,0),(0,.10,.006),(0,.115,.03),(0,.10,.052)],.008,6))
    return _join(P)
def cane(L=.88): return _join([_tube([(0,.03,0),(0,-L*.5,0),(0,-L,0)],[.010,.009,.007],7),_blob((0,.035,0),.017,8)])
def reticule(): return _join([_blob((0,-.235,0),.085,12,(.55,1.,1.),.0),_tube([(0,-.17,-.045),(0,-.06,-.03),(0,-.005,0),(0,-.06,.03),(0,-.17,.045)],.004,5),_lathe([[.030,-.165],[.040,-.160],[.040,-.150],[.030,-.147]],10,.8,1.3)])

def shawl(v,cls,p,side='L',front=.84,back=.95,w=.17,na=11,seed=0,lift=.015):
    """a folded cloth over one shoulder, hanging in front and behind (v: posed skin, facing +z)"""
    sx=1. if side=='L' else -1.; o=p.pos(f'{side} UpperArm'); nk=p.pos('Neck'); xs=o[0]*.60+nk[0]*.40; k=v[:,1]<nk[1]+.02; q=v[(cls==0)&k]; near=q[np.abs(q[:,0]-xs)<.055]; ytop=near[:,1].max() if len(near)>3 else o[1]+.03; zt=near[near[:,1]>ytop-.05][:,2].mean() if len(near)>3 else o[2]; u=np.linspace(-1,1,na); X=[]; rg=np.random.default_rng(seed+9); ph=rg.uniform(0,6,2)
    def side_(y,s_):
        b=q[(np.abs(q[:,1]-y)<.05)&(np.abs(q[:,0]-xs)<.11)]; return zt+.10*s_ if len(b)<3 else (b[:,2].max() if s_>0 else b[:,2].min())
    yf=np.linspace(ytop-.035,front,15); zf=np.maximum.accumulate([side_(y,1) for y in yf]); yb=np.linspace(ytop-.035,back,13); zb=np.minimum.accumulate([side_(y,-1) for y in yb])
    path=[(y,z,1.) for y,z in zip(yf[::-1],zf[::-1])]+[(ytop-.004,zf[0]*.60+zt*.40,.5),(ytop+.004,zt,0.),(ytop-.004,zb[0]*.60+zt*.40,-.5)]+[(y,z,-1.) for y,z in zip(yb,zb)]; P=np.array(path); 
    for _ in range(2): P[1:-1,:2]=.25*P[:-2,:2]+.5*P[1:-1,:2]+.25*P[2:,:2]
    for k,(y,z,s_) in enumerate(P): t=k/(len(P)-1); f=.0065*(np.sin(u*8+ph[0]+t*2)+.6*np.sin(u*17+ph[1])); a=1-abs(s_); X.append(np.stack([xs+u*w*.5*(1-.08*np.sin(np.pi*t)),y+(lift+f)*a-.016*u*sx*a-.006*u**2*a,z+(lift+f)*s_-.010*u**2*s_],-1))
    return _gr(np.array(X))
def cloak(v,cls,off,top=None,bot=.10,seed=0,nr=20,na=56,open_=.62,flare=.09,p=None,wide=.36,more=None):
    """a mantle over both shoulders, open in front; it falls straight from the widest place. An arm that reaches far out comes through the front and pushes the edge of the cloth back"""
    rng=np.random.default_rng(seed+21); nf=96; tf=np.linspace(0,2*np.pi,nf,endpoint=False); ph=np.linspace(0,2*np.pi,48,endpoint=False); D=np.stack([np.sin(ph),np.cos(ph)],-1); top=(p.pos('Neck')[1]-off[1]+.012) if top is None else top; q=(v-off)[cls!=2]; arm=cls[cls!=2]==1
    if more is not None and len(more): q=np.concatenate([q,more-off]); arm=np.r_[arm,np.zeros(len(more),bool)]
    f=np.linspace(0,1,nr); ys=np.r_[top-np.linspace(0,.13,7),np.linspace(top-.20,bot,nr-7)]; cd=np.cos(ph[None]-tf[:,None]); R=[]; sm=lambda A: .25*np.roll(A,1,1)+.5*A+.25*np.roll(A,-1,1)
    for k,y in enumerate(ys):
        b=q[np.abs(q[:,1]-y)<(.018 if k<7 else .05)]; h=(b[:,[0,2]]@D.T).max(0) if len(b)>5 else np.full(len(ph),.06); R.append(np.where(cd>.25,h[None]/np.maximum(cd,.25),9).min(1))
    R=np.minimum(np.array(R),(wide+.30*np.clip((.75-ys)/.6,0,1))[:,None]); R=np.maximum.accumulate(R,0); f=np.clip((top-.13-ys)/(top-.13-bot),0,1); r=np.hypot(q[:,0],q[:,2]); th=np.arctan2(q[:,0],q[:,2])
    for _ in range(2): R=sm(np.vstack([R[:1],.25*R[:-2]+.5*R[1:-1]+.25*R[2:],R[-1:]]))
    R=R+.018+flare*f[:,None]**1.3; at_=lambda A,y,t: (lambda i,g,j,w: (A[i,j]*(1-w)+A[i,(j+1)%nf]*w)*(1-g)+(A[i+1,j]*(1-w)+A[i+1,(j+1)%nf]*w)*g)(*(lambda x: (np.minimum(x.astype(int),nr-2),x-np.minimum(x.astype(int),nr-2)))(np.interp(-y,-ys,np.arange(nr))),*(lambda x: (x.astype(int)%nf,x-np.floor(x)))((t%(2*np.pi))/(2*np.pi)*nf))
    E=np.full((2,nr),open_)
    for k,sg in enumerate((1,-1)):   # the two front edges, from the collar down
        a=arm&(th*sg>open_-.35)&(q[:,1]<top-.02)&(q[:,1]>bot)
        if a.sum()<5: continue
        o=r[a]-at_(R,q[a,1],th[a]); w=np.clip((o+.012)/.05,0,1); w=w*w*(3-2*w); c=w>0
        if not c.any(): continue
        need=np.minimum(th[a][c]*sg+.085/np.maximum(r[a][c],.12),2.5); y=q[a,1][c]; w=w[c]; dy=ys[:,None]-y[None]; E[k]=np.maximum(open_,(open_+(need-open_)[None]*w[None]*np.where(dy>0,np.clip(1-dy/.30,0,1),1.)).max(1))
        for _ in range(2): E[k]=np.r_[E[k][:1],.25*E[k][:-2]+.5*E[k][1:-1]+.25*E[k][2:],E[k][-1:]]
    u=np.linspace(0,1,na)[None]; T=E[0][:,None]+(2*np.pi-E[1]-E[0])[:,None]*u; free=np.where(th>0,th>np.interp(-q[:,1],-ys,E[0])-.05,-th>np.interp(-q[:,1],-ys,E[1])-.05)&(q[:,1]<top-.004)&(q[:,1]>bot)&(r>.05)
    for _ in range(2):   # nothing pokes through the cloth
        o=r+.010-at_(R,q[:,1],th); c=free&(o>0)&(o<.17)
        if not c.any(): break
        A=np.zeros_like(R); i=np.interp(-q[c,1],-ys,np.arange(nr)).astype(int); j=((th[c]%(2*np.pi))/(2*np.pi)*nf).astype(int)
        for a_ in (0,1):
            for b_ in (0,1): np.maximum.at(A,(np.minimum(i+a_,nr-1),(j+b_)%nf),o[c])
        A=np.maximum(A,.6*np.maximum(np.roll(A,1,1),np.roll(A,-1,1))); R=R+A
    a=rng.uniform(0,6,3); t0=open_+(2*np.pi-2*open_)*u; k_=1+.9*((E[0]+E[1])/(2*open_)-1)[:,None]*.35; fo=np.sin(11*t0+a[0]+.6*np.sin(3*t0+a[1]))*.024*f[:,None]**.6*k_+np.sin(23*t0+a[2])*.008*f[:,None]**.6; g=T/(2*np.pi)*nf; j=g.astype(int)%nf; w=g-np.floor(g); I=np.arange(nr)[:,None]; Q=R[I,j]*(1-w)+R[I,(j+1)%nf]*w+np.maximum(fo,-.004-.02*f[:,None])
    x=np.interp(-q[:,1],-ys,np.arange(nr)); i=np.minimum(x.astype(int),nr-2); g=x-i; e0=E[0][i]*(1-g)+E[0][i+1]*g; e1=E[1][i]*(1-g)+E[1][i+1]*g; z=((th%(2*np.pi))-e0)/(2*np.pi-e0-e1)*(na-1); ok=(z>=0)&(z<=na-1)&(q[:,1]<top-.004)&(q[:,1]>bot)&(r>.05); i,g,z,r_=i[ok],g[ok],z[ok],r[ok]; j=np.minimum(z.astype(int),na-2); h=z-j
    for _ in range(2):   # the same once more on the finished folds
        o=r_+.008-((Q[i,j]*(1-h)+Q[i,j+1]*h)*(1-g)+(Q[i+1,j]*(1-h)+Q[i+1,j+1]*h)*g); c=(o>0)&(o<.17)
        if not c.any(): break
        A=np.zeros_like(Q); [np.maximum.at(A,(i[c]+a_,j[c]+b_),o[c]) for a_ in (0,1) for b_ in (0,1)]; Q=Q+A
    X=np.stack([Q*np.sin(T),np.repeat(ys[:,None],na,1),Q*np.cos(T)],-1)+off; return _gr(X)
