"""Living things as bodies, grown from bones and muscles (smooth unions of round cones, then a skin): camel(phase) a dromedary that walks, sheep(phase) the white sheep with the black head, herder(phase) a man with a stick, all looking to +x, feet on y=0, metres.
Every function -> Mesh (uv: u = along the body, v = height), cached on disk."""
from .lume import *
import hashlib
from skimage import measure
KD=os.path.join(os.path.dirname(HERE),'cache','herd'); os.makedirs(KD,exist_ok=True)
def rcone(P_,a,b,ra,rb):
    """distance to a round cone (P_: (n,3))"""
    a,b=np.asarray(a,np.float32),np.asarray(b,np.float32); ba=b-a; l2=float(ba@ba)
    if l2<1e-9: return np.linalg.norm(P_-a,axis=1)-max(ra,rb)
    rr=ra-rb; a2=l2-rr*rr; il=1/l2; pa=P_-a; y=pa@ba; z=y-l2; q=pa*l2-y[:,None]*ba; x2=(q*q).sum(1); y2=y*y*l2; z2=z*z*l2
    if a2<=0: return np.minimum(np.linalg.norm(P_-a,axis=1)-ra,np.linalg.norm(P_-b,axis=1)-rb)
    k=np.sign(rr)*rr*rr*x2; o=(np.sqrt(x2*a2*il)+y*rr)*il-ra; m=np.sign(z)*a2*z2>k; o=np.where(m,np.sqrt(x2+z2)*il-rb,o); m2=(np.sign(y)*a2*y2<k)&~m; return np.where(m2,np.sqrt(x2+y2)*il-ra,o)
def ell(P_,c,r,rot=0.):
    """distance (about) to an ellipsoid, turned around z"""
    p=P_-np.asarray(c,np.float32)
    if rot: a=math.radians(rot); x,y=p[:,0]*math.cos(a)+p[:,1]*math.sin(a),-p[:,0]*math.sin(a)+p[:,1]*math.cos(a); p=np.stack([x,y,p[:,2]],1)
    r=np.asarray(r,np.float32); k0=np.linalg.norm(p/r,axis=1); k1=np.linalg.norm(p/(r*r),axis=1); return k0*(k0-1)/np.maximum(k1,1e-6)
def smin(a,b,k):
    if k<=0: return np.minimum(a,b)
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*h*k/6
class Flesh:
    """add parts with their softness k, then skin()"""
    def __init__(s): s.q=[]
    def cone(s,a,b,ra,rb,k=.06): s.q.append(('c',a,b,ra,rb,k)); return s
    def chain(s,pts,k=.06):
        """[(x,y,z,r)…]"""
        for p,q in zip(pts[:-1],pts[1:]): s.cone(p[:3],q[:3],p[3],q[3],k)
        return s
    def egg(s,c,r,rot=0.,k=.08): s.q.append(('e',c,r,rot,k)); return s
    def field(s,P_):
        d=None
        for q in s.q: e=rcone(P_,*q[1:5]) if q[0]=='c' else ell(P_,*q[1:4]); d=e.astype(np.float32) if d is None else smin(d,e.astype(np.float32),q[-1])
        return d
    def skin(s,lo,hi,h=.02,soft=.8,after=None,cut=None):
        lo,hi=np.array(lo,float),np.array(hi,float); n=np.ceil((hi-lo)/h).astype(int)+1; ax=[lo[i]+np.arange(n[i])*h for i in range(3)]; X,Y,Z=np.meshgrid(*ax,indexing='ij'); P_=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1).astype(np.float32); D=np.empty(len(P_),np.float32)
        for i in range(0,len(P_),400000): D[i:i+400000]=s.field(P_[i:i+400000]) if after is None else after(P_[i:i+400000],s.field(P_[i:i+400000]))
        D=D.reshape(n)
        if soft>0:
            from scipy.ndimage import gaussian_filter; D=gaussian_filter(D,soft)
        v,f,nn,_=measure.marching_cubes(D,0.); v=v*h+lo; g=np.stack(np.gradient(D,h),-1); i=np.clip(((v-lo)/h).round().astype(int),0,np.array(n)-1)
        from scipy.ndimage import map_coordinates; c=((v-lo)/h).T; N_=np.stack([map_coordinates(g[...,k],c,order=1) for k in range(3)],1); N_/=np.maximum(np.linalg.norm(N_,axis=1,keepdims=True),1e-9); a=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); t=(a*N_[f[:,0]]).sum(1).mean(); f=f if t>0 else f[:,::-1]; return Mesh(v,N_,np.stack([v[:,0],v[:,1]],1),f)
def kept(name,fn,*key):
    f=os.path.join(KD,name+'-'+hashlib.md5(repr(key).encode()).hexdigest()[:10]+'.npz')
    if os.path.exists(f): z=np.load(f); m=Mesh(z['P'],z['N'],z['T'],z['I']); m.O=z['O'] if 'O' in z.files else None; return m
    m=fn(); openness([m],nd=64,res=420,up=.12); np.savez(f,P=m.P,N=m.N,T=m.T,I=m.I,O=m.O); return m
def bend_(a,c,l1,l2,sgn):
    """the joint between a and c with bones l1, l2 (in the x,y plane), bent forward (+1) or backward (-1)"""
    a,c=np.array(a,float),np.array(c,float); d=c-a; L=min(np.linalg.norm(d),(l1+l2)*.9995); u=d/max(np.linalg.norm(d),1e-9); x=(l1*l1-l2*l2+L*L)/(2*L); y=math.sqrt(max(l1*l1-x*x,0)); return a+u*x+np.array([-u[1],u[0]])*y*sgn
def step_(p,stride,lift,duty=.64):
    """where the foot is in the step p 0..1: on the ground it goes back, then it swings forward"""
    p=p%1.
    if p<duty: k=p/duty; return stride*(.5-k),0.
    k=(p-duty)/(1-duty); e=k*k*(3-2*k); return stride*(-.5+e),lift*math.sin(math.pi*k)**1.2
def camel(ph=0.,still=False,h=.021,neck=0.):
    """ph = where it is in its step (0..1), camels move both legs of one side together. neck: head higher (+) or lower (-)"""
    def make():
        F_=Flesh(); bob=0. if still else .018*math.sin(4*math.pi*ph); nd=neck+(0. if still else .035*math.sin(4*math.pi*ph+.8)); Y=lambda y:y+bob
        F_.egg((.02,Y(1.37),0),(.74,.385,.335),-3,.10).egg((.40,Y(1.27),0),(.36,.36,.30),20,.12).egg((-.52,Y(1.44),0),(.40,.30,.27),10,.12).cone((-.55,Y(1.46),0),(-.86,Y(1.42),0),.22,.13,.10).egg((.46,Y(1.50),0),(.27,.25,.20),0,.12).cone((.42,Y(1.00),0),(.46,Y(.95),0),.10,.085,.06)
        F_.egg((-.07,Y(1.66),0),(.44,.27,.225),-3,.16).cone((-.05,Y(1.80),0),(-.12,Y(1.985),0),.205,.115,.12)
        N=[(.48,1.42,0,.245),(.70,1.30,0,.205),(.92,1.29+nd*.2,0,.165),(1.09,1.42+nd*.45,0,.138),(1.19,1.62+nd*.7,0,.120),(1.25,1.84+nd*.9,0,.106),(1.28,2.03+nd,0,.098)]; F_.chain([(x,Y(y),z,r) for x,y,z,r in N],.11); e=lambda x,y:(x,Y(y+nd))
        H_=[(1.27,2.10,.108),(1.40,2.145,.104),(1.53,2.10,.086),(1.66,2.035,.074),(1.735,1.985,.060)]
        for a,b in zip(H_[:-1],H_[1:]): F_.cone((*e(a[0],a[1]),0),(*e(b[0],b[1]),0),a[2],b[2],.035)
        F_.cone((*e(1.36,2.03),0),(*e(1.66,1.935),0),.066,.044,.03).cone((*e(1.70,1.965),0),(*e(1.755,1.925),0),.045,.033,.02)
        for z in (-1,1): F_.cone((*e(1.415,2.215),.055*z),(*e(1.49,2.19),.060*z),.036,.028,.025).cone((*e(1.255,2.17),.075*z),(*e(1.215,2.265),.105*z),.030,.016,.02).cone((*e(1.70,2.035),.036*z),(*e(1.73,2.015),.036*z),.026,.020,.02)
        for z,off in ((.155,0.),(-.155,.5)):
            q=(ph+off)%1; fx,fy=(0.,0.) if still else step_(q,.62,.12); sx=.47; f=(.45+fx+(.03*z/.155 if still else 0),.075+fy); f2=(f[0]-.035,f[1]+.085); el=(.42+fx*.12,Y(1.06)); kn=bend_(el,f2,.50,.46,1.); a=math.atan2(f2[1]-kn[1],f2[0]-kn[0])
            F_.cone((sx,Y(1.44),z*.92),(el[0],el[1],z),.165,.118,.08).cone((el[0],el[1],z),(kn[0],kn[1]+.03,z),.112,.064,.035).egg((kn[0]+.008,kn[1],z),(.066,.082,.060),0,.03).cone((kn[0],kn[1]-.04,z),(f2[0],f2[1],z),.052,.040,.02).cone((f2[0],f2[1],z),(f[0]+.01,f[1]-.02,z),.046,.046,.02).egg((f[0]+.045,f[1]-.034,z),(.118,.046,.088),0,.03)
            q=(ph+off+.08)%1; fx,fy=(0.,0.) if still else step_(q,.62,.12); f=(-.64+fx,.075+fy); f2=(f[0]-.045,f[1]+.10); st=(-.42+fx*.25,Y(1.06)); hk=bend_(st,f2,.52,.50,-1.)
            F_.cone((-.60,Y(1.42),z*.90),(st[0],st[1],z),.215,.142,.10).cone((st[0],st[1],z),(hk[0]+.02,hk[1]+.03,z),.130,.054,.035).egg((hk[0],hk[1],z),(.050,.070,.046),20,.025).cone((hk[0],hk[1]-.03,z),(f2[0],f2[1],z),.044,.037,.02).cone((f2[0],f2[1],z),(f[0]+.01,f[1]-.02,z),.043,.044,.02).egg((f[0]+.045,f[1]-.036,z),(.112,.043,.084),0,.03)
        sw=0. if still else .04*math.sin(2*math.pi*ph); F_.chain([(-.93,Y(1.47),0,.040),(-1.01,Y(1.28),sw*.5,.026),(-1.02,Y(1.02),sw,.022),(-1.01,Y(.86),sw*1.2,.036),(-1.0,Y(.76),sw*1.2,.016)],.02); return F_.skin((-1.25,-.03,-.52),(1.95,2.52,.52),h)
    return kept('camel',make,'v5',round(ph%1,4),still,h,neck)
def camel_face(ph=0.,still=False,neck=0.):
    """what the skin cannot hold: eyes, eyelids, nostrils, mouth (dark, a little wet)"""
    bob=0. if still else .018*math.sin(4*math.pi*ph); nd=neck+(0. if still else .035*math.sin(4*math.pi*ph+.8)); e=lambda x,y,z:(x,y+bob+nd,z); q=[]
    for z in (-1,1): q.append(ballm(.021,12).moved(e(1.462,2.152,.082*z),(0,0,0),(1.25,.85,.7))); q.append(tube([e(1.432,2.172,.078*z),e(1.460,2.181,.085*z),e(1.492,2.176,.080*z)],.0045,6)); q.append(tube([e(1.700,2.035,.050*z),e(1.722,2.022,.052*z),e(1.738,2.004,.044*z)],[.004,.008,.004],6)); q.append(tube([e(1.768,1.952,.012*z),e(1.735,1.952,.044*z),e(1.68,1.968,.058*z),e(1.60,1.992,.070*z)],[.0028,.0036,.0034,.0016],6))
    return merge(*q)
def sheep(ph=0.,still=False,h=.013,head=0.):
    """the white sheep with the black head and the fat tail (the head is where uv.u > .30: dress it dark with two skins: sheep_parts)"""
    def make():
        F_=Flesh(); bob=0. if still else .008*math.sin(4*math.pi*ph); Y=lambda y:y+bob; F_.egg((-.01,Y(.51),0),(.37,.190,.175),2,.06).egg((-.20,Y(.525),0),(.20,.182,.175),0,.06).egg((.20,Y(.50),0),(.17,.17,.13),0,.06).egg((-.38,Y(.48),0),(.085,.12,.11),-10,.05).cone((-.42,Y(.42),0),(-.43,Y(.33),0),.045,.020,.03)
        F_.chain([(.26,Y(.56),0,.105),(.37,Y(.66+head*.5),0,.078),(.43,Y(.74+head),0,.066)],.04).chain([(.44,Y(.775+head),0,.062),(.53,Y(.745+head),0,.052),(.61,Y(.70+head),0,.036)],.02)
        for z in (-1,1): F_.cone((.415,Y(.795+head),.040*z),(.375,Y(.745+head),.140*z),.026,.020,.015)
        for z,off in ((.075,0.),(-.075,.5)):
            for x0,o2,k in ((.20,0.,1.),(-.24,.5,-1.)): fx,fy=(0.,0.) if still else step_((ph+off+o2)%1,.22,.05); f=(x0+fx,.02+fy); t=(x0+fx*.15,Y(.40)); j=bend_(t,(f[0],f[1]+.05),.20,.165,k); F_.cone((x0,Y(.46),z),(t[0],t[1],z),.070,.050,.03).cone((t[0],t[1],z),(j[0],j[1],z),.044,.024,.015).cone((j[0],j[1],z),(f[0],f[1]+.03,z),.022,.017,.01).cone((f[0],f[1]+.02,z),(f[0]+.015,f[1]-.002,z),.020,.022,.008)
        def wool(P_,d): m=np.clip((.30-P_[:,0])/.05,0,1)*np.clip((P_[:,1]-.36)/.06,0,1); n=np.sin(P_[:,0]*78+np.sin(P_[:,1]*60)*1.3)*np.sin(P_[:,1]*82+np.sin(P_[:,2]*70))*np.sin(P_[:,2]*76+P_[:,0]*21); return d-m*(.010+.007*n)
        return F_.skin((-.56,-.03,-.24),(.70,.98,.24),h,.7,wool)
    return kept('sheep',make,'v5',round(ph%1,4),still,h,head)
def split(m,f):
    """a mesh cut in two along f(points)=0, exactly: -> (where f>0, where f<0)"""
    v=f(m.P).astype(np.float64); P_,N_,T_=[m.P],[m.N],[m.T]; O_=[m.O if getattr(m,'O',None) is not None else np.ones(len(m.P),np.float32)]; A,B=[],[]; s=v[m.I]>0; k=s.sum(1); A.append(m.I[k==3]); B.append(m.I[k==0]); n=len(m.P)
    for w,(X,Y) in ((1,(A,B)),(2,(B,A))):
        t=m.I[k==w]; g=s[k==w] if w==1 else ~s[k==w]
        if not len(t): continue
        i=g.argmax(1); r=np.arange(len(t)); a,b_,c=t[r,i],t[r,(i+1)%3],t[r,(i+2)%3]; e=[]
        for q in (b_,c): u=(v[a]/(v[a]-v[q]))[:,None]; P_.append(m.P[a]*(1-u)+m.P[q]*u); N_.append(m.N[a]*(1-u)+m.N[q]*u); T_.append(m.T[a]*(1-u)+m.T[q]*u); O_.append(O_[0][a]*(1-u[:,0])+O_[0][q]*u[:,0]); e.append(np.arange(n,n+len(t))); n+=len(t)
        X.append(np.stack([a,e[0],e[1]],1)); Y.append(np.stack([e[0],b_,c],1)); Y.append(np.stack([e[0],c,e[1]],1))
    P_,N_,T_,O_=np.vstack(P_),np.vstack(N_),np.vstack(T_),np.concatenate(O_); o=[]
    for q in (A,B): I_=np.vstack(q); u,j=np.unique(I_,return_inverse=True); h=Mesh(P_[u],N_[u],T_[u],j.reshape(-1,3)); h.O=np.ascontiguousarray(O_[u],np.float32); o.append(h)
    return o
def herder(ph=0.,still=False,h=.016,stick=True,lamp=False,wrap=True):
    """a man of the caravan: long cloth to the shins, a shawl over the shoulder, a turban; stick on the shoulder or a lamp in the hand (its place: LAMP)"""
    def make():
        F_=Flesh(); L=[]; bob=0. if still else .012*math.cos(4*math.pi*ph)
        for z,off in ((.085,0.),(-.085,.5)):
            fx,fy=((.05*z/.085),0.) if still else step_((ph+off)%1,.62,.09,.60); f=(fx,.07+fy); hip=(0.,.92+bob); kn=bend_(hip,f,.45,.44,1.); L.append((kn,f)); F_.cone((hip[0],hip[1],z),(kn[0],kn[1],z),.085,.058,.04).cone((kn[0],kn[1],z),(f[0],f[1],z),.054,.034,.02).cone((f[0]-.03,f[1]-.045,z),(f[0]+.17,f[1]-.055,z),.032,.024,.015)
        Y=lambda y:y+bob; kx=max(q[0][0] for q in L); kn=min(q[0][0] for q in L); hem=.40
        F_.cone((0,Y(1.0),0),(0,Y(1.26),0),.150,.160,.08).cone((-.015,Y(1.335),.155),(-.015,Y(1.335),-.155),.078,.078,.09).cone((-.005,Y(1.38),0),(.015,Y(1.52),0),.066,.060,.04).egg((.025,Y(1.605),0),(.094,.118,.082),0,.02).cone((.09,Y(1.575),0),(.115,Y(1.57),0),.020,.012,.02)
        for i in range(9): a=i/8; x=mix(kn,kx,a); F_.cone((x*.35,Y(.98),0),(mix(kn*1.15-.02,kx*1.10+.02,a),Y(hem),0),.150,.105,.05)
        F_.egg((.0,Y(1.695),0),(.118,.070,.105),8,.02).egg((-.06,Y(1.66),0),(.065,.085,.085),20,.02)
        a1,a2=(-.05+.14*math.sin(2*math.pi*ph),.0) if not still else (.02,0.)
        if lamp: F_.cone((0,Y(1.40),.17),(.16,Y(1.20),.24),.060,.048,.03).cone((.16,Y(1.20),.24),(.40,Y(1.30),.20),.046,.034,.02)
        else: F_.cone((0,Y(1.40),.17),(a1,Y(1.13),.24),.060,.048,.03).cone((a1,Y(1.13),.24),(a1*1.8+.10,Y(.92),.23),.045,.034,.02)
        if stick: F_.cone((0,Y(1.40),-.17),(.10,Y(1.16),-.25),.060,.048,.03).cone((.10,Y(1.16),-.25),(.17,Y(1.43),-.21),.045,.034,.02)
        else: F_.cone((0,Y(1.40),-.17),(-a1,Y(1.13),-.24),.060,.048,.03).cone((-a1,Y(1.13),-.24),(-a1*1.8+.10,Y(.92),-.23),.045,.034,.02)
        if wrap: F_.cone((.05,Y(1.44),.10),(-.06,Y(1.06),-.16),.070,.075,.04).cone((-.05,Y(1.42),.13),(-.14,Y(.98),.12),.060,.050,.05)
        def folds(P_,d): a=np.arctan2(P_[:,2],P_[:,0]*.6+1e-6); m=np.clip((1.02-P_[:,1])/.2,0,1)*np.clip((P_[:,1]-.36)/.08,0,1); return d-m*.010*np.sin(a*9+P_[:,1]*5)
        return F_.skin((-.75,-.03,-.40),(.62,1.86,.40),h,.7,folds)
    return kept('herder',make,'v5',round(ph%1,4),still,h,stick,lamp,wrap)
LAMP=V(.42,1.20,.20)
def herder_parts(m,ph=0.,still=False):
    """a herder in his parts: cloth, skin (face, hands, shins), turban, beard, eyes"""
    b=0. if still else .012*math.cos(4*math.pi*ph); c=lambda P_:np.maximum(np.minimum(np.minimum(P_[:,1]-b-1.478,1.668+.05*np.clip(P_[:,0],-1,1)-P_[:,1]+b),P_[:,0]+.075),np.maximum(.345-P_[:,1],np.minimum(np.abs(P_[:,2])-.185,np.maximum(.985+b-P_[:,1],np.minimum(P_[:,0]-.34,P_[:,1]-1.0)))))
    skin,rest=split(m,c); tur,cloth=split(rest,lambda P_:P_[:,1]-b-1.60); beard,face=split(skin,lambda P_:np.minimum(np.minimum(1.556+b-P_[:,1]+.25*np.clip(.06-P_[:,0],-1,1),P_[:,1]-b-1.495),P_[:,0]+.02)); eyes=merge(*[ballm(.0125,10).moved((.105,1.626+b,.036*z),(0,0,0),(.6,.8,1.25)) for z in (-1,1)],*[tube([(.103,1.645+b,.018*z),(.112,1.650+b,.036*z),(.098,1.642+b,.056*z)],.0055,6) for z in (-1,1)]); return dict(cloth=cloth,skin=face,turban=tur,beard=beard,eyes=eyes)
def stick(ph=0.,still=False): b=0. if still else .012*math.cos(4*math.pi*ph); return tube([(.62,1.27+b,-.19),(.17,1.45+b,-.215),(-.72,1.80+b,-.25)],[.014,.016,.012],8)
def load(seed=1,big=1.,sacks=True):
    """what a camel carries: a mat over the hump, two big sacks (or two pairs of round baskets) at its sides, a roll on top, ropes -> dict mat, sacks, ropes(list of points)"""
    def make():
        F_=Flesh(); r=np.random.RandomState(seed)
        for z in (-1,1):
            if sacks: F_.egg((.02,1.47,.40*z),(.47*big,.27*big,.165*big),r.uniform(-4,4),.03).egg((-.16,1.42,.42*z),(.25*big,.27*big,.17*big),0,.05).egg((.20,1.45,.42*z),(.24*big,.26*big,.165*big),0,.05)
            else:
                for x in (-.25,.24): F_.egg((x,1.42,.42*z),(.235*big,.265*big,.19*big),0,.015)
        F_.cone((-.33,1.83,.20),(-.33,1.83,-.20),.115*big,.115*big,.02).cone((.24,1.82,.20),(.24,1.82,-.20),.105*big,.105*big,.02)
        def cloth(P_,d): return d-.006*np.sin(P_[:,0]*38+P_[:,1]*9)*np.sin(P_[:,1]*31+P_[:,0]*5)
        return F_.skin((-.75,.95,-.72),(.75,2.12,.72),.018,.8,cloth)
    m=kept('load',make,'v2',seed,big,sacks)
    def mat():
        F_=Flesh(); F_.egg((-.05,1.66,0),(.52,.31,.268),-3,.16).cone((-.05,1.82,0),(-.12,2.0,0),.235,.145,.12).egg((.02,1.42,0),(.50,.36,.372),0,.1); f=F_.field
        F_.skin_=None; q=F_.skin((-.8,.9,-.6),(.8,2.3,.6),.022,.8,lambda P_,d:np.maximum(d,np.maximum(np.abs(P_[:,0]+.03)-.44,1.30-P_[:,1]))); return q
    o=dict(sacks=m,mat=kept('mat',mat,'v2')); R=[]
    for x in (-.20,.20): a=np.linspace(-1.05,1.05,26); R.append(np.stack([np.full(26,x),1.45+.52*np.cos(a*1.35)*1.0,.60*np.sin(a*1.35)],1))
    o['ropes']=R; return o

# ------------------------------------------------------------ people of the caravan and the market
def man(ph=0.,still=False,lamp=False,stick=False,robe=1.,beard=True,h=.0115,look=0.):
    """a man of the coast long ago: long white cloth, a shawl over the shoulder, a turban with its end hanging down, a short beard. He walks to +x. -> dict skin, cloth, shawl, turban, beard, eyes; HAND/LAMP: man_places(ph)"""
    b=0. if still else .012*math.cos(4*math.pi*ph); Y=lambda y:y+b; L=[]; sw=0. if still else math.sin(2*math.pi*ph)
    for z,off in ((.085,0.),(-.085,.5)): fx,fy=((.05*z/.085),0.) if still else step_((ph+off)%1,.60,.08,.60); f=(fx,.07+fy); hip=(0.,.92+b); L.append((bend_(hip,f,.45,.44,1.),f,z))
    kx=max(q[0][0] for q in L); kn=min(q[0][0] for q in L); fx=max(q[1][0] for q in L); fn=min(q[1][0] for q in L)
    AR=dict(l=((0,1.425,.175),(.12,1.17,.245),(.36,1.225,.215)) if lamp else ((0,1.425,.175),(-.04+.10*sw,1.155,.245),(.05+.20*sw,.93,.225)),r=((0,1.425,-.175),(.09,1.18,-.255),(.17,1.42,-.215)) if stick else ((0,1.425,-.175),(-.04-.10*sw,1.155,-.245),(.05-.20*sw,.93,-.225)))
    cs_,sn_=math.cos(look),math.sin(look); T=lambda x,y,z:(.015+x*cs_+z*sn_,Y(1.60)+y,-x*sn_+z*cs_); C3=lambda a,c,r1,r2,F_,k: F_.cone(T(*a),T(*c),r1,r2,k)
    def skin():
        F_=Flesh(); F_.q.append(('c',T(-.012,.045,0),T(.020,.040,0),.094,.088,.03)); C3((.022,-.035,0),(.040,-.075,0),.066,.046,F_,.05); C3((-.03,-.03,0),(.0,-.06,0),.070,.052,F_,.04)
        C3((.092,.010,0),(.112,-.022,0),.011,.015,F_,.018); C3((.070,.032,.030),(.074,.034,-.030),.026,.026,F_,.020); C3((.078,-.052,.014),(.078,-.052,-.014),.014,.014,F_,.016)
        for z in (-1,1): C3((.050,-.022,.050*z),(.030,-.030,.058*z),.022,.020,F_,.03); C3((-.010,.012,.086*z),(-.014,-.020,.084*z),.014,.011,F_,.012); C3((.098,-.020,.012*z),(.092,-.022,.016*z),.008,.007,F_,.010)
        F_.cone((-.01,Y(1.43),0),(.012,Y(1.55),0),.056,.050,.03)
        for q in AR.values(): d=np.array(q[2])-np.array(q[1]); d/=np.linalg.norm(d); e=np.array(q[2]); p0=e-d*.10; F_.cone((p0[0],Y(p0[1]),p0[2]),(e[0],Y(e[1]),e[2]),.030,.024,.01).cone((e[0],Y(e[1]),e[2]),(e[0]+d[0]*.075,Y(e[1]+d[1]*.075),e[2]+d[2]*.075),.032,.022,.02)
        for k_,f,z in L: F_.cone((mix(k_[0],f[0],.42),mix(k_[1],f[1],.42),z),(f[0]-.01,f[1]+.01,z),.044,.030,.02).cone((f[0]-.045,f[1]-.035,z),(f[0]+.13,f[1]-.05,z),.030,.022,.015)
        return F_.skin((-.55,-.03,-.42),(.58,1.80,.42),h,.6)
    def cloth():
        F_=Flesh(); F_.cone((0,Y(1.0),0),(-.005,Y(1.28),0),.145,.155,.08).cone((-.015,Y(1.375),.150),(-.015,Y(1.375),-.150),.074,.074,.08).cone((-.01,Y(1.42),0),(.005,Y(1.475),0),.075,.062,.04)
        for q in AR.values(): a,c,e=[np.array(v,float) for v in q]; d=(e-c)/np.linalg.norm(e-c); m=c+d*.17; F_.cone((a[0],Y(a[1]-.015),a[2]),(c[0],Y(c[1]),c[2]),.070,.060,.05).cone((c[0],Y(c[1]),c[2]),(m[0],Y(m[1]),m[2]),.060,.070,.03)
        for i in range(11): a=i/10; F_.cone((mix(-.02,.03,a)+mix(kn,kx,a)*.25,Y(1.0),0),(mix(min(kn*1.1,fn*.80)-.01,max(kx*1.1,fx*.80)+.02,a),Y(.27),0),.150,.112*robe,.05)
        def folds(P_,d): y=P_[:,1]-b; a=np.arctan2(P_[:,2],P_[:,0]*.7+.02); m=np.clip((1.05-y)/.45,0,1); d=d-m*(.013*np.sin(a*7+y*3.+1.)+.008*np.sin(a*15-y*6.)); arm=np.clip((np.abs(P_[:,2])-.17)/.05,0,1)*np.clip((y-.95)/.1,0,1); d=d-arm*.005*np.sin(y*70+P_[:,0]*30); d=d-np.clip((y-1.05)/.1,0,1)*(1-arm)*.004*np.sin(P_[:,2]*46+y*22); return np.maximum(d,.275+.012*np.sin(a*7+1.)-y)
        return F_.skin((-.60,.18,-.42),(.62,1.60,.42),h,.6,folds)
    def shawl():
        F_=Flesh(); P_=[(.155,1.02,-.150),(.182,1.14,-.080),(.182,1.27,.0),(.140,1.395,.080),(.020,1.475,.125),(-.110,1.41,.125),(-.175,1.26,.09),(-.195,1.08,.05),(-.205,.90,.02),(-.21,.74,.0)]; r=[.050,.060,.066,.068,.064,.068,.076,.082,.086,.074]
        for i in range(len(P_)-1):
            for o in (-.045,.0,.045): F_.cone((P_[i][0],Y(P_[i][1]+o*.7),P_[i][2]+o),(P_[i+1][0],Y(P_[i+1][1]+o*.7),P_[i+1][2]+o),r[i]*.62,r[i+1]*.62,.03)
        def f(P_,d): return d-.006*np.sin(P_[:,2]*70+P_[:,1]*34)
        return F_.skin((-.36,.60,-.32),(.32,1.62,.36),h,.6,f)
    def turban():
        F_=Flesh()
        for (x,y,z),(rx,ry,rz),r_ in (((-.010,.074,0),(.114,.034,.106),6),((-.022,.106,.004),(.112,.040,.104),12),((-.036,.140,0),(.086,.040,.084),18)): F_.egg(T(x,y,z),(rx,ry,rz),r_,.012)
        C3((-.090,.085,.01),(-.118,-.03,.035),.036,.034,F_,.03); C3((-.118,-.03,.035),(-.150,-.24,.05),.034,.026,F_,.02); f=lambda P_,d:d-.0045*np.sin((P_[:,1]-Y(1.6))*150+np.arctan2(P_[:,2],P_[:,0]-.0)*2.5)*np.clip((P_[:,1]-Y(1.625))/.03,0,1)-.003*np.sin(P_[:,2]*120)*np.clip((Y(1.60)-P_[:,1])/.03,0,1); return F_.skin((-.30,Y(1.33),-.22),(.22,Y(1.86),.22),h*.8,.5,f)
    def beard_():
        F_=Flesh(); C3((.050,-.092,0),(.062,-.112,0),.036,.026,F_,.03)
        for z in (-1,1): C3((.040,-.082,.030*z),(.0,-.045,.066*z),.026,.013,F_,.02); C3((.0,-.045,.066*z),(-.012,-.005,.080*z),.012,.007,F_,.01); C3((.094,-.040,.006*z),(.080,-.050,.030*z),.008,.006,F_,.008)
        return F_.skin((-.20,Y(1.42),-.20),(.22,Y(1.66),.20),h*.6,.4)
    k=('v6',round(ph%1,4),still,lamp,stick,robe,h,round(look,3)); o=dict(skin=kept('m_skin',skin,*k),cloth=kept('m_cloth',cloth,*k),shawl=kept('m_shawl',shawl,*k),turban=kept('m_turban',turban,*k))
    if beard: o['beard']=kept('m_beard',beard_,*k)
    e=[]; [e.append(ballm(.0095,10).moved(T(.088,.008,.032*z),(0,0,0),(.55,.72,1.3))) for z in (-1,1)]; o['eyes']=merge(*e); return o
def man_places(ph=0.,still=False): """where his hands are: lamp hand (left, +z), the other hand"""; b=0. if still else .012*math.cos(4*math.pi*ph); sw=0. if still else math.sin(2*math.pi*ph); return dict(lamp=V(.42,1.235+b,.210),rope=V(.05-.20*sw,.88+b,-.22))
