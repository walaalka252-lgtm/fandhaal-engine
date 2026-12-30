# table.py - one world of the table film: papers, map, clouds, feather, gold arrow, living pictures and one unbroken camera.
# Everything is worked out from the film plan: the places of the papers, the way of the camera, the clouds that leave the words free.
from sheets import *; from grade import _vig
import geomap as GM, tools3d as QL, clouds as VC, props as PR, hands as HD
RAD=np.pi/180; DIVE=104; EXIT=90; PRE=28; POST=20; PICT=206; LAND=134   # frames: way into a picture, out of a picture, film frames kept before/after, picture comes, picture lies
LIGHTS=dict(   # the lamp over the table: key colour and strength, cool side light, sky, haze near and far, clouds (sun, sky, below, inner glow), picture finish
 lamp=dict(key=(1.,.81,.58),kp=1760,fill=(.56,.70,.84),fp=225,sky=((.068,.075,.084),(.050,.047,.044),(.024,.019,.014)),hz=((.013,.022,.031),(.006,.011,.017)),ck=(1.,.88,.72),ca=(.34,.42,.54),cl=(.07,.10,.14),cg=(1.,.44,.12),wa=dict()),
 morning=dict(key=(1.,.90,.76),kp=1850,fill=(.62,.76,.90),fp=300,sky=((.095,.108,.122),(.075,.076,.078),(.034,.030,.026)),hz=((.040,.050,.058),(.016,.024,.032)),ck=(1.,.94,.86),ca=(.46,.54,.64),cl=(.12,.15,.19),cg=(1.,.60,.25),wa=dict(ev=1.05)),
 dusk=dict(key=(1.,.70,.44),kp=1680,fill=(.52,.52,.78),fp=240,sky=((.070,.062,.080),(.056,.042,.042),(.026,.016,.012)),hz=((.034,.018,.022),(.012,.009,.017)),ck=(1.,.74,.54),ca=(.44,.36,.50),cl=(.11,.08,.14),cg=(1.,.36,.12),wa=dict(sat=1.02)),
 moon=dict(key=(.80,.88,1.),kp=1500,fill=(1.,.62,.34),fp=210,sky=((.050,.064,.090),(.038,.044,.056),(.018,.018,.022)),hz=((.012,.022,.040),(.005,.010,.021)),ck=(.78,.88,1.),ca=(.30,.40,.58),cl=(.06,.09,.15),cg=(1.,.52,.18),wa=dict(ev=1.10,sat=1.0)),
 study=dict(key=(1.,.86,.66),kp=1700,fill=(.90,.66,.42),fp=170,sky=((.064,.064,.062),(.050,.045,.039),(.026,.020,.014)),hz=((.024,.021,.017),(.011,.010,.009)),ck=(1.,.86,.70),ca=(.42,.42,.42),cl=(.10,.095,.09),cg=(1.,.50,.16),wa=dict()),
 storm=dict(key=(.92,.94,.96),kp=1500,fill=(.50,.66,.78),fp=260,sky=((.070,.080,.090),(.050,.054,.058),(.020,.020,.022)),hz=((.022,.028,.033),(.010,.014,.018)),ck=(.86,.90,.96),ca=(.30,.36,.44),cl=(.05,.07,.09),cg=(.9,.60,.35),wa=dict(sat=.94,con=1.32)))
LINE=dict(amber=((5.2,1.75,.42),(9.,5.2,2.6),(1.5,.62,.20),(2.6,.95,.24)),red=((5.4,.70,.26),(9.,3.4,1.9),(1.6,.24,.10),(2.7,.42,.18)),gold=((4.8,2.7,.60),(8.6,6.4,3.2),(1.4,.80,.22),(2.4,1.4,.36)),blue=((.60,2.2,5.2),(3.4,6.6,9.4),(.22,.66,1.5),(.40,1.2,2.6)),green=((.70,4.2,1.5),(3.6,8.8,5.2),(.24,1.3,.50),(.42,2.3,.90)),white=((3.4,3.4,3.3),(8.,8.,7.8),(1.0,1.0,1.0),(1.7,1.7,1.7)))
DROP=dict(red='mr',gold='mg',blue='mb',green='mgr',white='mw',black='mbk')
WALLS=('cork','plaster','oldwall')
def rest6(q): x,z,l,tx,tz,r=q; h=np.exp(l); return np.array([x+h*tx,np.log(.05+h),z+h*tz,np.degrees(np.arctan2(1,tz)),np.degrees(r),0.])
def eye6(x,z,h,pitch,yaw,D=None): D=h/np.tan(pitch*RAD) if D is None else D; return np.array([x-np.sin(yaw*RAD)*D,np.log(h),z+np.cos(yaw*RAD)*D,pitch,yaw,0.])
class Glow:   # a raised line that shines; its head runs along it
    def __init__(s,P,T,smooth=True,lift=.085,r=.021):   # P: places (n,3) or (n,2); T: frame at every place (None: in between)
        P=np.asarray(P,float); P=P if P.shape[1]==3 else np.stack([P[:,0],0*P[:,0],P[:,1]],1); n=len(P); Q=GM.spline(P,26) if smooth and n>2 else np.vstack([P[i]+(P[i+1]-P[i])*np.linspace(0,1,26,endpoint=False)[:,None] for i in range(n-1)]+[P[-1:]]); s.P=Q+[0,lift,0]; s.L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; s.E=s.L[-1]; a=np.array([s.L[min(len(s.L)-1,26*i)] for i in range(n)]); k=[i for i in range(n) if T[i] is not None]
        t=np.array([float(T[i]) for i in k]); v=a[k]
        for i in range(1,len(t)): t[i]=max(t[i],t[i-1]+6)
        from scipy.interpolate import PchipInterpolator as PI
        s.t0,s.t1=t[0],t[-1]; s.f=PI(np.r_[t[0]-60,t,t[-1]+60],np.r_[v[0],v,v[-1]]) if len(t)>2 else (lambda q: v[0]+(v[-1]-v[0])*eg((q-t[0])/(t[-1]-t[0]))); s.r=r
    def head(s,t): return 0. if t<=s.t0 else float(np.clip(s.f(min(t,s.t1)),0,s.E))
    def at(s,a): return np.array([np.interp(a,s.L,s.P[:,i]) for i in range(3)])
    def live(s,t): return .02<s.head(t)<s.E-.01
    def mesh(s,t,M):
        a=s.head(t)
        if a<.02: return None
        n=max(3,int(a/.05)); q=np.linspace(0,a,n); P=np.stack([np.interp(q,s.L,s.P[:,i]) for i in range(3)],1); P[:,1]+=.012*np.sin(q*5-t*.10); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; A=np.cross(T,[0,1.,0]); A/=np.linalg.norm(A,axis=1,keepdims=True)+1e-9; N=np.cross(A,T); th=np.linspace(0,2*np.pi,8,endpoint=False); r=s.r*np.clip(q/.1,.3,1); V=P[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*A[:,None]+np.sin(th)[None,:,None]*N[:,None]); I=np.arange(n*8).reshape(n,8); j=np.arange(8); f=np.stack([I[:-1][:,j],I[:-1][:,(j+1)%8],I[1:][:,(j+1)%8],I[1:][:,j]],-1).reshape(-1,4); T2=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]); NN=(V-P[:,None]).reshape(-1,3); NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9; o=[V.reshape(-1,3).astype(np.float32),NN.astype(np.float32),np.zeros((n*8,2),np.float32),T2.astype(np.int32),np.full(len(T2),M['ln'],np.int32)]
        if a>=s.E-.01: return o
        G=Geo(M); e=np.linspace(-np.pi/2,np.pi/2,10); G.lathe([[.050*np.cos(k)+1e-4,.050*np.sin(k)] for k in e],'lh',tuple(P[-1]),16,cap=False); return join(o,G.pack())
class Print:   # a photograph with a white border that lives
    ar=.91*9/16+.09
    def __init__(s,W,im,fin,seed,frame='white'):
        s.W=W; s.pw=1500; s.src=im; s.f=np.array(fin,float); s.seed=seed; base=dict(white=(232,226,210),cream=(226,208,168),black=(30,29,30),grey=(196,194,188))[frame]; o=age(f32(int(round(s.pw*s.ar)),s.pw,base),seed,.5,.25); s.A0=inlay(u8(o),im(0),int(round(s.pw*AB_))); s.ti=len(W.B.X.t); s.m=W.B.tex(s.A0,.42,.045,bump=.05,al=1.22); s.lut=None; s.last=None; s.ta,s.tb=-9e3,-8e3; s.g=(.012,.42); s.a=s.md=s.f
    def st(s,t):
        if t>=s.tb: return s.f.copy(),1.
        e=eg((t-s.ta)/(s.tb-s.ta)); q=(1-e)**2*s.a+2*e*(1-e)*s.md+e*e*s.f; q[3]=np.exp(np.log(s.a[3])*(1-e)+np.log(s.f[3])*e); return q,sm(e)
    def vis(s,t): return t>=s.ta
    def mesh(s,t):
        q,f=s.st(t); B=s.W.B; keep=B.g; B.g=Geo(B.M); w=q[3]; at=B.sheet(s.m,w,w*s.ar,(q[0],q[1],q[2]),q[4],tuple(np.array((.02,.02,.035,.035))*(1+2*(1-f))),.003+.010*(1-f),seed=s.seed,n=16); d=B.g.pack(); B.g=keep; an=.10*np.sin(np.pi*f)+.05*(1-f); c,z=np.cos(an),np.sin(an); X=d[0]-np.array(q[:3]); R=np.array([[c,-z,0],[z,c,0],[0,0,1]]); d[0]=(X@R.T+np.array(q[:3])).astype(np.float32); d[1]=(d[1]@R.T).astype(np.float32); s.at_=lambda u,v: (at(u,v)-np.array(q[:3]))@R.T+np.array(q[:3]); return d
    def tex(s,t):
        i=round(s.src.ix(t),2)
        if i!=s.last: s.last=i; im=s.src(t); s.W.B.X.t[s.ti]=np.ascontiguousarray(inlay(s.A0,im if s.lut is None else cv2.LUT(im,s.lut),int(round(s.pw*AB_))))
    def pose(s): f=s.f; return np.array([f[0],f[2],np.log(f[3]*.91*9/16/2/TF+f[1]+.02-.05),0.,0.,-f[4]])
    def quad(s,C,t): s.mesh(t); return corners(C,s.at_,AB_,AB_/s.ar)
class Src:   # which film picture is seen in a print at table time t
    def __init__(s,film,part,mode,N=0): s.film,s.p,s.mode,s.N=film,part,mode,N; s.n=film.parts[part]['n']+PRE+POST
    def ix(s,t):
        if s.mode=='in':
            T=t-(s.N-PRE); x=(T+7)/14.; return 0. if x<=0 else 14*(x**3-x**4/2) if x<1 else float(min(T,s.n-1))
        b=s.n-POST; x=np.clip(t/36.,0,1); return float(min(b+(max(0,min(t,36))-36*(x**3-x**4/2)),s.n-1))
    def __call__(s,t): return s.film.mix(s.p,s.ix(t))
class World_(HD.Hands):
    def __init__(s,film,k,say=print):
        t0=time.time(); s.film=film; s.k=k; s.p=p=film.parts[k]; s.N=N=p['n']; s.P0=p['f0']; s.r=r=np.random.default_rng(film.seed*1009+k*131+7); s.say=say; s.warn=[]; s.F=lambda sec: float(sec)*FPS-s.P0; UP[0]=np.array([0,0,-1.]); B=s.B=Board(); M=s.M=B.M; s.X=B.X
        s.look=dict(film.look(k)); s.lt=LIGHTS[s.look['light']]; lc=LINE[s.look['line']]; QL.add_mats(M); PR.mats(M); M.a[M['ln']]=((0,0,0),1.,0.,lc[0],0,-1,(0,0,0,0)); M.a[M['lh']]=((0,0,0),1.,0.,lc[1],0,-1,(0,0,0,0)); s.halo,s.omni=lc[2],lc[3]; M.add('mgr',(.04,.36,.12),.18,.08); M.add('mbk',(.02,.02,.022),.18,.08)
        s.WA=dict(ev=1.10,con=1.28,sat=1.04,vig=.40,bloom=.055,thr=1.05,halo=(1.,.76,.55)); s.WA.update(s.lt['wa']); s.wall=s.look['surface'] in WALLS
        prev=film.parts[k-1] if k else None; nxt=film.parts[k+1] if k+1<len(film.parts) else None; s.out=prev is not None and prev['kind']=='film'; s.into=nxt is not None and nxt['kind']=='film'; s.DV0=N-DIVE if s.into else N-60
        # ---- the papers and the map
        s.mp=None; ms=p.get('map'); s.stops=[]; body=film.words(p['t0'],p['t1'])
        if ms:
            box=ms['box']; s.mp=GM.Map(box,W=2856 if ms.get('w',19)>14 else 2200); ar=s.mp.H/s.mp.W; s.MW=min(float(ms.get('w',19.)),13./ar); s.MH=s.MW*ar; s.pxm=s.mp.W/s.MW
        for i,sp in enumerate(p['stops']):
            kd=sp['kind']
            try: sh=None if kd=='map' else KINDS[kd](sp,s.F,np.random.default_rng(film.seed*77+k*13+i),body)
            except KeyError as e: raise SystemExit(f'part {k+1}, stop {i+1} ({kd}): the field {e} is missing (references/film-spec.md)')
            s.stops.append(dict(i=i,kind=kd,spec=sp,sh=sh,at=s.F(sp['at'])))
        s.sheets=[q for q in s.stops if q['sh'] is not None]; s.host=s.sheets[-1] if s.into and s.sheets else None
        if s.into and not s.sheets: raise SystemExit(f"part {k+1}: a table part before a film needs at least one paper where the picture is laid")
        if s.out and s.stops[0]['sh'] is None: raise SystemExit(f"part {k+1}: after a film the first stop must be a paper (the camera comes out of a picture on it)")
        s.times(); s.layout(); s.build(); s.path(); s.sky_(); s.quads()
        s.t_ready=time.time()-t0
    # ---------------------------------------------------------------- when the camera is where
    def times(s):
        N=s.N; S=s.stops
        for q in S:
            q['last']=q['sh'].last if q['sh'] is not None else max([s.F(x) for x in s.maptimes(q['spec'])] or [q['at']])+20; q['go']=bool(q['sh'] is None or getattr(q['sh'],'travel',False))   # go: the camera moves along instead of standing
        for i,q in enumerate(S):
            q['arr']=EXIT if (i==0 and s.out) else max(0.,q['at']-8.)
            if i==len(S)-1: q['dep']=s.DV0
        for i,q in enumerate(S[:-1]):
            n=S[i+1]; want=q['last']+12; lim=n['arr']-96; show=q['sh'] is not None and not q['go'] and not q['sh'].pens and HD.acts(s.film).get((s.k,i)) in HD.PNTS; want=max(want,min(want+58,lim)) if show else want; q['dep']=min(max(want,q['arr']+30),max(lim,q['arr']+10))
            if q['go']:
                lm=max([s.F(m[3])+66 for m in aslist(q['spec'].get('marks')) if len(m)>3 and m[3] is not None]+[q['last']-20+48]) if q['sh'] is None else q['last']-20+48; lm>n['arr']+4 and s.warn.append(f"the last mark of stop {i+1} ({q['kind']}) comes too late: the camera must be over stop {i+2} at {(n['arr']+s.P0)/FPS:.1f}s; make the mark {(lm-n['arr'])/FPS:.1f}s earlier (its name needs about 3 seconds)")
                continue
            if want>lim+1 and not n['go']: s.warn.append(f"stop {i+1} ({q['kind']}) ends at {(want+s.P0)/FPS:.1f}s but the camera must leave at {(lim+s.P0)/FPS:.1f}s: put stop {i+2} later, or its words earlier")
        if s.out and S[0]['sh'].first<EXIT-34: s.warn.append(f"stop 1 begins to write at {(S[0]['sh'].first+s.P0)/FPS:.1f}s while the camera is still leaving the picture (until {(EXIT-20+s.P0)/FPS:.1f}s)")
        if s.into:
            q=s.host; pe=max([a['t1'] for a in q['sh'].pens] or [-99]); s.tb=N-LAND; s.ta=N-PICT; lim=s.ta+(14 if pe>0 else 40)
            if pe>lim or q['last']>s.tb+10: s.warn.append(f"the last words of stop {q['i']+1} ({q['kind']}) end at {(max(pe,q['last'])+s.P0)/FPS:.1f}s; the picture comes at {(s.ta+s.P0)/FPS:.1f}s: finish them before that")
    def maptimes(s,sp): return [m[3] for m in aslist(sp.get('marks')) if len(m)>3 and m[3] is not None]+[c[2] for c in aslist(sp.get('cross'))]+[f[1] for f in aslist(sp.get('fill'))]+[q[2] for q in aslist(sp.get('route')) if len(q)>2 and q[2] is not None]
    def W2(s,lo,la): p=s.mp.px((lo,la)); return np.array([p[0]/s.pxm-s.MW/2,p[1]/s.pxm-s.MH/2])
    def mpx(s,x,z): return (x+s.MW/2)*s.pxm,(z+s.MH/2)*s.pxm
    # ---------------------------------------------------------------- where the papers lie
    def layout(s):
        r=np.random.default_rng(s.film.seed*31+s.k*17+int(s.p.get('arrange',0))); S=s.stops; PWF=3.8; ph=PWF*Print.ar; s.pic=None; imp=[]
        for q in S:
            if q['sh'] is None:
                sp=q['spec']; P=[s.W2(m[1],m[2]) for m in aslist(sp.get('marks'))]+[s.W2(c[0],c[1]) for c in aslist(sp.get('cross'))]; R=[s.W2(a[0],a[1]) for a in aslist(sp.get('route'))]
                if R: G=GM.spline(np.array(R)) if len(R)>2 else np.linspace(R[0],R[-1],30); imp+=list(np.asarray(G)[::6]); P=P or R
                if not P: P=[s.W2(np.mean([s.mp.box[0],s.mp.box[2]]),np.mean([s.mp.box[1],s.mp.box[3]]))]
                imp+=P+[a+np.array([1.4,.1]) for a in P]; q['P']=np.array(P); q['c']=q['P'].mean(0)
        imp=np.array(imp).reshape(-1,2); H=s.sheets
        for q in H:
            sh=q['sh']; q['side']=sh.side or ('r' if r.random()<.6 else 'l'); q['yaw']=float(r.uniform(.022,.055)*r.choice([-1,1])); host=q is s.host; wx=sh.w/2; q['ext']=[wx,wx,sh.h/2,sh.h/2]; q['inbox']=host and sh.box is not None and not (q is S[0] and s.out)
            if host and not q['inbox']: q['ext'][1 if q['side']=='r' else 0]+=PWF-.55
            if q is S[0] and s.out and sh.box is None: q['oside']='l' if getattr(sh,'travel',False) else ('l' if q['side']=='r' else 'r') if host else q['side']; q['ext'][1 if q['oside']=='r' else 0]+=PWF-.55
        def rect(q,x,z,m=0.): a=q['ext']; return (x-a[0]-m,x+a[1]+m,z-a[2]-m,z+a[3]+m)
        def leg(a,b): return max(60.,b['arr']-a['dep'])
        best=None; n=len(H)
        for tr in range(6000 if n>1 or s.mp is not None else 1):
            P=[]; c=0.
            if s.mp is not None: 
                for q in H: b=.5*s.MW+q['sh'].w*.35; d=.5*s.MH+q['sh'].h*.35; P.append((r.uniform(-b,b),r.uniform(-d,d)))
            else:
                x,z=0.,0.; P=[(0.,0.)]
                for a,b in zip(H[:-1],H[1:]): L=float(np.clip(leg(a,b)*.050,6.5,15.))*float(r.uniform(.85,1.35)); an=r.uniform(0,2*np.pi); x+=L*np.cos(an); z+=L*np.sin(an); P.append((x,z))
            R=[rect(q,*p_,.45) for q,p_ in zip(H,P)]
            for i in range(n):
                for j in range(i): a,b=R[i],R[j]; ox=min(a[1],b[1])-max(a[0],b[0]); oz=min(a[3],b[3])-max(a[2],b[2]); c+=40*ox*oz+20 if ox>0 and oz>0 else 0
                if len(imp): a=R[i]; c+=14*((imp[:,0]>a[0]-.3)&(imp[:,0]<a[1]+.3)&(imp[:,1]>a[2]-.3)&(imp[:,1]<a[3]+.3)).sum()
            seq=[(np.array(P[H.index(q)]) if q['sh'] is not None else None,q) for q in S]
            for (pa,a),(pb,b) in zip(seq[:-1],seq[1:]):
                pa=a['P'][-1] if pa is None else pa; pb=b['P'][0] if pb is None else pb; d=np.hypot(*(pb-pa)); want=(b['arr'] if b['sh'] is not None and a['sh'] is not None else max(b['arr'],0)); L=leg(a,b)*.052; c+=(max(0,d-L)/2.0)**2+(max(0,L*.45-d)/4.)**2
            if s.mp is not None: c+=sum(.05*max(0,abs(p_[0])-.5*s.MW)+.05*max(0,abs(p_[1])-.5*s.MH) for p_ in P)
            if best is None or c<best[0]: best=(c,P)
            if c<.35: break
        s.cost=best[0]
        for q,(x,z) in zip(H,best[1]): q['x'],q['z']=float(x),float(z)
        if s.cost>18: s.warn.append(f'the papers lie tight (cost {s.cost:.0f}); try another "arrange" number in this part, or fewer papers')
    def rest(s,q):   # the resting view over a paper: centre, height
        sh=q['sh']; x,z=q['x'],q['z']; w,h=sh.w,sh.h
        if q is s.host and not q['inbox']: d=1.32 if q['side']=='r' else -1.32; x+=d; w+=3.0
        elif q is s.stops[0] and s.out and sh.box is None: d=1.32 if q['oside']=='r' else -1.32; x+=d; w+=3.0
        if q is s.host and sh.w>10: sg=1 if q['side']=='r' else -1; x=q['x']+sg*(sh.w/2-1.7); w=9.6
        if hasattr(sh,'rest'): p=q['at_'](sh.rest[0]/sh.W,1-sh.rest[1]/sh.H); x,z=p[0]+(x-q['x'])*.8,p[2]
        if getattr(sh,'ghost',False): sg=(1 if q['side']=='r' else -1) if q is s.host else (1 if q['oside']=='r' else -1) if 'oside' in q else 0; hh=q is s.host; return np.array([q['x']+sg*(1.5 if hh else .45),z-.10,np.log(12.2 if hh else 10.6 if sg else 9.6),0,.21,0.])
        H=max(w/(2*TF*16/9*.84),h/(2*TF*.86)); H=sh.zoom*(1.04 if q is s.host else 1.) if sh.zoom else float(np.clip(H,7.6,12.6)); return np.array([x,z-.10,np.log(H),0,.21,0.])
    # ---------------------------------------------------------------- everything that is there
    def build(s):
        B,M,r,film=s.B,s.M,s.r,s.film; g=B.g; s.inks=[]; s.pens=[]; s.glows=[]; s.marks=[]; s.cross=[]; s.tags=[]; s.fills=[]; s.cards=[]; s.keep=[]; s.slips=[]
        if s.mp is not None:
            ms=s.p['map']; busy=[(m[1],m[2]) for q in s.stops if q['sh'] is None for m in aslist(q['spec'].get('marks'))]+[tuple(a[:2]) for q in s.stops if q['sh'] is None for a in aslist(q['spec'].get('route'))]
            for q in s.sheets:   # the compass is not put under a paper
                for u in (-.4,0,.4): x,z=q['x']+u*q['sh'].w,q['z']; lo=s.mp.a[0]+(x+s.MW/2)/s.MW*(s.mp.a[1]-s.mp.a[0]); la=np.degrees(2*np.arctan(np.exp(np.radians(s.mp.a[3]-(z+s.MH/2)*s.pxm/s.mp.k)))-np.pi/2); busy.append((float(lo),float(la)))
            key=json.dumps([ms['box'],s.look['map'],ms.get('names'),busy,ms.get('borders'),s.mp.W],default=str); import hashlib; fn=os.path.join(film.cache,'map_'+hashlib.md5(key.encode()).hexdigest()[:12]+'.png')
            if os.path.exists(fn): CH=cv2.imread(fn)[...,::-1].copy()
            else: CH=GM.chart(s.mp,s.look['map'],aslist(ms.get('names')),busy,bool(ms.get('borders')),seed=s.k); cv2.imwrite(fn+f'.{os.getpid()}.png',CH[...,::-1]); os.replace(fn+f'.{os.getpid()}.png',fn)
            s.CB=CH; s.tC=len(B.X.t); s.mapat=B.sheet(B.tex(CH.copy(),.82,.035,bump=.16,al=1.06),s.MW,s.MH,(0,.02,0),0.,(.10,.05,.03,.05),.008,seed=5,n=44); mink=Ink(); dk=sum(GM.PAL[s.look['map']]['sea'])<330
            for q in s.stops:
                if q['sh'] is not None: continue
                sp=q['spec']; R=aslist(sp.get('route'))
                if R:
                    P=[s.W2(a[0],a[1]) for a in R]; T=[s.F(a[2]) if len(a)>2 and a[2] is not None else None for a in R]
                    if T[0] is None: T[0]=(min([x for x in T if x is not None])-60) if any(x is not None for x in T) else s.F(sp['at'])
                    if T[-1] is None: T[-1]=max([x for x in T if x is not None])+(60 if len([x for x in T if x is not None])>1 else 110)
                    s.glows.append(Glow(P,T,lift=.10)); q['glow']=s.glows[-1]
                for m in aslist(sp.get('marks')):
                    nm,lo,la,at=m[:4]; c=m[4] if len(m)>4 else 'red'; p=s.W2(lo,la); t=s.F(at); s.marks.append((np.array([p[0],.04,p[1]]),DROP.get(c,c),.52,t,'drop'))
                    if nm:   # its name on a strip of paper beside it
                        wd=float(np.clip(width_of(strokes(nm,50))/220+.26,1.1,3.2)); allp=[s.W2(m2[1],m2[2]) for m2 in aslist(sp.get('marks'))]; line=q['glow'].P[::6][:,[0,2]] if 'glow' in q else np.zeros((0,2)); best=None
                        for (dx,dz) in ((wd/2+.36,.12),(-wd/2-.36,.12),(wd/2+.30,-.55),(-wd/2-.30,-.55),(wd/2+.30,.72),(-wd/2-.30,.72),(.05,.80),(.05,-1.75)):
                            x_,z_=p[0]+dx,p[1]+dz; rc=(x_-wd/2-.06,x_+wd/2+.06,z_-.33,z_+.33); inn=lambda P_,m=0.: sum(1 for v in P_ if rc[0]-m<v[0]<rc[1]+m and rc[2]-m<v[1]<rc[3]+m); c_=abs(dz)*.3+(3. if abs(x_)>s.MW/2-wd/2 or abs(z_)>s.MH/2-.4 else 0)+6*inn([v for v in allp if np.hypot(*(v-p))>.05],.25)+.35*inn(line)+sum(9 for r2 in s.tags if min(r2[1],rc[1])>max(r2[0],rc[0]) and min(r2[3],rc[3])>max(r2[2],rc[2]))+sum(9 for h_ in s.sheets if abs(x_-h_['x'])<h_['sh'].w/2+wd/2 and abs(z_-h_['z'])<h_['sh'].h/2+.3)
                            if best is None or c_<best[0]: best=(c_,x_,z_,rc)
                        _,x_,z_,rc=best; s.tags.append(rc); im=u8(age(f32(120,int(wd*220),(234,226,205)),int(t)%997,.6,.3)); ink=Ink(); sz=min(58,(wd*220-52)/width_of(strokes(nm,50))*50); ink.write(nm,wd*110,80,sz,t+10,t+10+dur(nm),w=5.2,col=INKC['ink'],center=True); ink.bake(120,int(wd*220)); ti=len(B.X.t); keep=B.g; B.g=Geo(M); at_=B.sheet(B.tex(im.copy(),.9,.03,bump=.25,al=1.08),wd,.545,(x_,.055,z_),float(r.uniform(-.09,.09)),(.02,.03,.02,.03),.003,seed=int(t)%97,n=12); d_=B.g.pack(); B.g=keep; s.slips.append((d_,np.array([x_,.055,z_]),t-4)); s.inks.append((ink,ti,im,None)); s.keep.append((t-6,t+120,np.array([at_(u_,.5) for u_ in (.06,.35,.65,.94)])))
                    s.keep.append((t-6,t+120,np.array([[p[0],.35,p[1]]])))
                for c in aslist(sp.get('cross')):
                    p=s.W2(c[0],c[1]); t=s.F(c[2]); s.cross.append((p,t)); s.keep.append((t-10,t+160,np.array([[p[0],.3,p[1]]])))
                    if len(c)>3 and c[3]: x,y=s.mpx(p[0]+.52,p[1]+.70); mink.write(c[3],x,y,43*s.mp.W/2856*1.15,t+8,t+8+dur(c[3]),w=6.,col=INKC['white' if dk else 'ink']); s.keep.append((t-6,t+160,np.array([[p[0]+.7+.6*j,.05,p[1]+.62] for j in range(4)])))
                for f in aslist(sp.get('fill')): m=s.mp.fill(f[0]); ys,xs=np.where(m>.02); b=(ys.min(),ys.max()+1,xs.min(),xs.max()+1); m=m[b[0]:b[1],b[2]:b[3]]; e=np.clip(cv2.dilate(m,np.ones((7,7)))-cv2.erode(m,np.ones((7,7))),0,1); s.fills.append((b,m[...,None]*.42+e[...,None]*.5,s.F(f[1]),np.array(dict(red=(196,40,28),gold=(226,160,44),blue=(44,92,168),green=(52,132,70),white=(240,236,224))[f[2] if len(f)>2 else 'red'],np.float32)))
            mink.bake(s.mp.H,s.mp.W); s.inks.append((mink,s.tC,s.CB,None))
        for n,q in enumerate(s.sheets):
            sh=q['sh']; y=.10+.012*n; q['ti']=len(B.X.t)
            if getattr(sh,'ghost',False): q['at_']=(lambda x,z,w,h: lambda u,v: np.array([x+(u-.5)*w,.12,z+(.5-v)*h]))(q['x'],q['z'],sh.w,sh.h); s.deal(q,sh); continue
            ln=[k for k in ((q['side'],) if q is s.host and not q['inbox'] else ())+((q.get('oside'),) if 'oside' in q else ()) if k]; cu=list(sh.curl); cu=[cu[0] if 'l' not in ln else .004,cu[1] if 'r' not in ln else .004,cu[2] if 'r' not in ln else .004,cu[3] if 'l' not in ln else .004]; prof=(lambda u,v: .42*(1-np.exp(-(np.abs(u-.5)/.030)**1.5))) if getattr(sh,'hump',False) else None; s.emptybox(q,sh); im=sh.img.copy(); mv=s.sheet_act(q) in ('turn','slide'); keep_=B.g
            if mv: B.g=Geo(M)
            q['at_']=B.sheet(B.tex(im,sh.rough,.03,bump=sh.bump,al=sh.al),sh.w,sh.h,(q['x'],y+(.02 if prof is None else 0),q['z']),q['yaw'],tuple(cu),sh.wave*(.5 if ln else 1.),seed=sh.seed%97,n=30 if prof is None else 61,prof=prof); sh.img=im.copy(); sh.ink.bake(*im.shape[:2])
            if mv:   # a paper that is turned or pushed carries its seal and its clip with it
                pr=sh.prop; sh.prop=tuple(x for x in pr if x in ('seal','clip')); s.extras(q,sh); sh.prop=tuple(x for x in pr if x not in ('seal','clip')); q['dm']=B.g.pack(); B.g=keep_
            if getattr(sh,'slots',None):   # small still pictures in an album
                for j,(x,yy,w,h) in enumerate(sh.slots): sh.img[yy:yy+h,x:x+w]=cv2.resize(film.any(s.k*7+j+3),(w,h),interpolation=cv2.INTER_AREA)
                B.X.t[q['ti']][:]=sh.img
            s.inks.append((sh.ink,q['ti'],sh.img,sh.keys)); s.pens+=[(a['t0'],a['t1'],a,q['at_'],sh.W,sh.H,q) for a in sh.pens]
            for u,v,c,t,sc,kind in sh.marks: s.marks.append((q['at_'](u,v),DROP.get(c,c),sc,t,kind))
            for gl in sh.glows: P=np.array([q['at_'](u,v) for u,v in gl['p']]); T=gl['t']; T=[gl['t0']]+list(T[1:-1])+[gl['t1']] if T[0] is None else T; s.glows.append(Glow(P,T,smooth=gl.get('smooth',True) and len(P)>2,lift=.05,r=.026 if gl.get('smooth',True) else .024)); q['glow']=s.glows[-1]
            s.extras(q,sh)
        s.pens.sort(key=lambda a:a[0]); s.rctl(); s.scene_(); s.pictures(); s.set_acts(); s.G0=B.g.pack()
    def emptybox(s,q,sh):   # the place of the picture: kept free for the next one, or a still
        if sh.box is None or (q is s.stops[0] and s.out): return
        x,y,w,h=sh.box
        if q['inbox']: a=sh.img[y:y+h,x:x+w].astype(np.float32); m=a.mean((0,1)); a[:]=m*.90+(a-m)*.25; cv2.rectangle(a,(0,0),(w-1,h-1),tuple(map(float,m*.62)),3); sh.img[y:y+h,x:x+w]=u8(a)
        else: sh.img[y:y+h,x:x+w]=cv2.resize(s.film.any(s.k*5+q['i']+1),(w,h),interpolation=cv2.INTER_AREA)
    def deal(s,q,sh):   # cards that come flying in
        for c in sh.cards:
            B=s.B; keep=B.g; B.g=Geo(B.M); p=q['at_'](c['u'],.5); yw=float(s.r.uniform(-.07,.07)); B.sheet(B.tex(c['img'],.75,.04,bump=.12,al=sh.al),c['w'],c['h'],(p[0],.10,p[2]+float(s.r.uniform(-.12,.12))),yw,(.02,.03,.03,.04),.003,seed=int(c['t'])%89,n=14); d=B.g.pack(); B.g=keep; s.cards.append((d,np.array([p[0],.1,p[2]]),c['t']))
    def cardmesh(s,c,t):
        d,p,t0=c; e=eg((t-t0+30)/38.)
        if e<=0: return None
        if e>=1: return d
        k=1-e; R=rotY(.9*k)@rotZ(-.55*k*(1-k)*3.0); X=(d[0]-p)@R.T.astype(np.float32); o=np.array([6.4*k,2.6*np.sin(np.pi*min(1,k*1.0)**.8)+.6*k,3.4*k]); return [(X+p+o).astype(np.float32),(d[1]@R.T).astype(np.float32)]+d[2:]
    def slipmesh(s,c,t):   # a strip of paper that falls into its place
        d,p,t0=c; e=eg((t-t0)/22.)
        if e<=0: return None
        if e>=1: return d
        k=1-e; R=rotY(.5*k)@rotX(-.7*k); X=(d[0]-p)@R.T.astype(np.float32)*(.55+.45*e); return [(X+p+np.array([.5*k,1.5*k*k+.25*np.sin(np.pi*e)*k,.5*k])).astype(np.float32),(d[1]@R.T).astype(np.float32)]+d[2:]
    def extras(s,q,sh):   # what belongs to a paper: seal, frame, clip, nails, book body
        g=s.B.g; at=q['at_']; r=s.r; pr=sh.prop; roomy=lambda x,z,m: not any(abs(x-a['x'])<a['sh'].w/2+m and abs(z-a['z'])<a['sh'].h/2+m for a in s.sheets) and not (q is s.host and (x-q['x'])*(1 if q['side']=='r' else -1)>0) and not (q.get('oside') and (x-q['x'])*(1 if q['oside']=='r' else -1)>0) and not (s.mp is not None and abs(x)<s.MW/2 and abs(z)<s.MH/2)
        if 'seal' in pr: PR.seal(g,at(.17,.085)+[0,0,0],0.,r)
        if 'envelope' in pr and not s.wall:
            for sg in (1,-1):
                x,z=q['x']+sg*(sh.w/2+1.9),q['z']-sh.h*.30
                if roomy(x,z,1.4): PR.envelope(g,(x,.04,z),float(r.uniform(-.5,.5)),r); break
        if 'frame' in pr:
            for u0,v0,u1,v1 in ((-.01,-.015,1.01,-.015),(-.01,1.015,1.01,1.015),(-.012,-.015,-.012,1.015),(1.012,-.015,1.012,1.015)): a,b=at(u0,v0),at(u1,v1); L=np.linalg.norm(b-a); d=(b-a)/L; g.box(L+.36,.26,.36,'pframe',*((a+b)/2+[0,.02,0]),rotY(np.arctan2(-d[2],d[0])))
        if 'chalk' in pr: a=at(.80,-.015)+[0,.19,0]; g.tube([a,a+[.75,.0,-.05]],.075,'pchalk',12); g.box(.95,.26,.42,'pblack',*(at(.24,-.012)+[0,.27,0]),rotY(.12))
        if 'clip' in pr: PR.clip_(g,tuple(at(.92,.985)),float(q['yaw']),1.5)
        if 'nails' in pr: [s.B.pin(at(u,v)+[0,.01,0],'steel',tilt=(0,0),r=.055) for u,v in ((.06,.96),(.94,.96),(.06,.04),(.94,.04))]
        if 'block' in pr: c=at(.5,.5); g.box(sh.w*.985,.075,sh.h*.985,'ppage',c[0],c[1]-.06,c[2],rotY(q['yaw'])); g.box(sh.w*1.02,.10,.42,'pblack',*(at(.5,1.03)+[0,.0,0]),rotY(q['yaw'])); [g.tube([at(u,1.03)+[0,.02,-.10],at(u,1.03)+[0,.16,0],at(u,1.03)+[0,.02,.14]],.035,'psteel',8) for u in (.2,.8)]
        if 'bookbody' in pr: c=at(.5,.5); [g.box(sh.w*.485,.40,sh.h*.985,'ppage',*(at(.5+sg*.254,.5)*[1,0,1]+[0,.29,0]),rotY(q['yaw'])) for sg in (-1,1)]; g.box(sh.w*1.03,.06,sh.h*1.04,['pcover','pcover2','pcover3'][int(r.integers(3))],c[0],.08,c[2],rotY(q['yaw']))
        if 'ruler' in pr and not s.wall and roomy(q['x'],q['z']+sh.h/2+.75,.3): PR.ruler(g,(q['x'],.03,q['z']+sh.h/2+.75),q['yaw']+.03,r)
        if 'stampdeco' in pr and not s.wall:
            for sg in (1,-1):
                x,z=q['x']+sg*(sh.w/2+1.3),q['z']+sh.h*.28
                if roomy(x,z,.9): PR.stampblock(g,(x,.02,z),.4*sg,r); break
    def rctl(s):   # rectangles where nothing may lie
        s.RCT=[]; 
        for q in s.sheets: sh=q['sh']; s.RCT.append((q['x']-sh.w/2+.28,q['x']+sh.w/2-.28,q['z']-sh.h/2+.25,q['z']+sh.h/2-.28))
    def pictures(s):
        film=s.film; s.DI=s.DO=None; PWF=3.8; r=s.r; s.hostbox=None; fr=s.look['frame']; Hq=s.host
        if s.out:
            q=s.stops[0]; sh=q['sh']; src=Src(film,s.k-1,'out')
            if sh.box is not None: x,y,w,h=sh.box; dw=w/sh.W*sh.w/(1-2*AB_)*1.006; c=q['at_']((x+w/2)/sh.W,1-(y+h/2)/sh.H); s.DO=Print(s,src,(c[0],c[1]+.050,c[2],dw,q['yaw']),5,fr)
            else: sg=1 if q['oside']=='r' else -1; s.DO=Print(s,src,(q['x']+sg*(sh.w/2+PWF/2-(sh.lap if sg>0 else min(.34,sh.lap))),.185,q['z']+float(r.uniform(-.5,.5)),PWF,float(-q['yaw']*1.2)),5,fr)
        if s.into:
            q=Hq; sh=q['sh']; sg=1 if q['side']=='r' else -1; z=q['z']+float(r.uniform(.55,1.05)); fw=PWF; f=(q['x']+sg*(sh.w/2+PWF/2-(sh.lap if sg>0 else min(.34,sh.lap))),.185+.012*s.sheets.index(q)+(.42 if getattr(sh,'hump',False) else 0),z,PWF,sg*float(r.uniform(.03,.06)))
            if q['inbox']: x,y,w,h=sh.box; fw=w/sh.W*sh.w/(1-2*AB_)*1.006; c=q['at_']((x+w/2)/sh.W,1-(y+h/2)/sh.H); f=(c[0],c[1]+.050,c[2],fw,q['yaw'])
            s.DI=D=Print(s,Src(film,s.k+1,'in',s.N),f,1,fr); D.ta,D.tb=s.ta,s.tb; way=['side','below','side','above'][int(r.integers(4))]
            if way=='side': D.a=np.array([f[0]+sg*5.9,2.6,f[2]+.6,5.9,-sg*.10]); D.md=np.array([f[0]+sg*2.7,2.9,f[2]-.5,4.8,-sg*.02]); D.g=(.012 if sg>0 else .988,.42)
            elif way=='below': D.a=np.array([f[0]-sg*2.0,2.7,f[2]+5.6,5.8,sg*.10]); D.md=np.array([f[0]+sg*.65,2.8,f[2]+2.6,4.8,sg*.03]); D.g=(.50,.985)
            else: D.a=np.array([f[0]+sg*2.4,2.8,f[2]-6.4,5.8,-sg*.08]); D.md=np.array([f[0]+sg*1.2,3.0,f[2]-2.9,4.8,0.]); D.g=(.50,.015)
            D.a[3]*=fw/PWF; D.md[3]*=fw/PWF; D.a[1]+=max(0.,f[1]-.25); D.md[1]+=max(0.,f[1]-.25); s.PN=np.array([f[0]-sg*.55,.12,f[2]-PWF*Print.ar/2-.55]) if not q['inbox'] else np.array([f[0]+sg*(fw/2+.50),f[1]-.05,f[2]-fw*Print.ar*.22]); s.goff=np.array([sg*2.2,2.4,5.6]) if way!='below' else np.array([sg*5.0,2.4,3.0]); HD.acts(film).get((s.k,'pic'))=='pin' and [s.B.pin(s.PN+[dx*sg,-.05,dz],tilt=(a,b),r=.11) for dx,dz,a,b in ((.46,.16,1.4,.5),(.18,-.42,1.45,-.7))]; s.spare=1
        for D in (s.DI,s.DO):
            if D is not None: D.mesh(1e6); P=np.array([D.at_(u,v) for u in (0,1) for v in (0,1)]); s.RCT.append((P[:,0].min()+.1,P[:,0].max()-.1,P[:,2].min()+.1,P[:,2].max()-.1))
    def scene_(s):   # the surface, and what lies about; some of it floats
        B,M,r,film=s.B,s.M,s.r,s.film; g=B.g; im,o=surface(s.look['surface'],film.seed+s.k); m=B.tex(im,o['rough'],o['f0'],bump=o['bump'],al=o['al'])
        for i,x0 in enumerate((-60,-28,4,36)): u=(0,1) if i%2==0 else (1,0); [g.raw([[x0,0,z0+22],[x0+32,0,z0+22],[x0+32,0,z0],[x0,0,z0]],[[0,1,2],[0,2,3]],m,n=[[0,1,0]]*4,uv=[[u[0],v[0]],[u[1],v[0]],[u[1],v[1]],[u[0],v[1]]]) for z0,v in ((-11,(0,1)),(11,(1,0)),(-33,(1,0)),(-55,(0,1)),(33,(0,1)))]
        R=[]   # taken places: x0,x1,z0,z1
        for q in s.sheets: a=q['ext']; R.append((q['x']-a[0]-.35,q['x']+a[1]+.35,q['z']-a[2]-.35,q['z']+a[3]+.35))
        C=[np.array([q['x'],q['z']]) for q in s.sheets]; K=[]
        if s.mp is not None:
            for q in s.stops:
                if q['sh'] is None: C.append(q['c']); K+=list(q['P'])+([np.array([p[0],p[2]]) for p in q['glow'].P[::12]] if 'glow' in q else [])
        def free(x,z,w,h,m=.15,onmap=False):
            a=(x-w/2-m,x+w/2+m,z-h/2-m,z+h/2+m)
            if any(min(a[1],b[1])>max(a[0],b[0]) and min(a[3],b[3])>max(a[2],b[2]) for b in R): return False
            if s.mp is not None and not onmap and abs(x)<s.MW/2+w/2-.8 and abs(z)<s.MH/2+h/2-.8: return False
            return not any(a[0]-1.<k[0]<a[1]+1.8 and a[2]-1.<k[1]<a[3]+1. for k in K)
        def place(w,h,far=(2.,11.),onmap=False):
            for _ in range(400):
                c=C[int(r.integers(len(C)))]; an=r.uniform(0,2*np.pi); d=r.uniform(*far)+3.; x,z=c[0]+d*np.cos(an)*1.25,c[1]+d*np.sin(an)
                if free(x,z,w,h,onmap=onmap): R.append((x-w/2,x+w/2,z-h/2,z+h/2)); return x,z
            return None
        L=['print']*6+['page','page','blank','card','print']
        for j,kd in enumerate(L):
            w=float(r.uniform(3.4,4.3)) if kd=='print' else 1.7 if kd=='card' else float(r.uniform(3.2,4.2)); h=w*Print.ar if kd=='print' else w*.6 if kd=='card' else w*1.28; p=place(w,h)
            if p is None: continue
            y=.05+.004*j if r.random()<(.45 if not s.wall else .9) else float(r.uniform(.45,1.5)); yw=float(r.uniform(.05,.20)*r.choice([-1,1])); cu=(.05,.05,.10,.09)
            if kd=='print': B.sheet(B.tex(photo(film.any(s.k*11+j),w,h,AB_,seed=j,W=900),.42,.045,bump=.08),w,h,(p[0],y,p[1]),yw,cu,.012,seed=j)
            elif kd=='page': b=age(f32(1300,1000,[(231,221,196),(214,200,168),(206,210,206)][int(r.integers(3))]),s.k*5+j,1.); P_=Print_(1300,1000); wd=film.words(0,1e9).split(); P_.column(110,150,780,1180,wd,30 if r.random()<.5 else 25,['old-standard-tt-400','special-elite-400','cormorant-garamond-600'][int(r.integers(3))],k=int(r.integers(max(1,len(wd))))); b=P_.on(b,(44,40,40),j); B.sheet(B.tex(u8(fold(b,[('y',.34),('y',.67)])),.9,.03,bump=.35),w,h,(p[0],y,p[1]),yw,(.04,.06,.14,.10),.012,seed=20+j)
            elif kd=='blank': B.sheet(B.tex(u8(fold(age(f32(1300,1000,(214,200,168)),33+j,1.3),[('y',.5)])),.9,.03,bump=.40),w,h,(p[0],y,p[1]),yw,(.04,.06,.14,.10),.012,seed=20+j)
            else: b=age(f32(540,900,(232,222,198)),j,.6,.4); P_=Print_(540,900); P_.text(str(s.p.get('tag') or film.tag),'special-elite-400',450,190,150,anchor='c',wd=780); B.sheet(B.tex(u8(P_.on(b,(150,24,20),j)),.9,.03,bump=.35),w,h,(p[0],y,p[1]),yw,(.05,.05,.08,.09),.01,seed=40+j)
        if not s.wall:
            for n in s.look['props']:
                f,rad=PR.PROPS[n]; p=place(rad*2,rad*2,(1.,7.)); p is not None and f(g,(p[0],0.02,p[1]),float(r.uniform(-1.,1.)),r)
            c=s.pens[0][6] if s.pens else None; s.ibt=None
            if c is not None and not s.out:
                for _ in range(300):
                    an=r.uniform(0,6.28); d=r.uniform(.5,1.6); sg=1 if r.random()<.5 else -1; x,z=c['x']+sg*(c['sh'].w/2+d+.6),c['z']-r.uniform(-.2,.5)*c['sh'].h
                    if free(x,z,2.0,2.0,onmap=True): QL.bottle(g,(x,0.02,z),.86); s.ibt=np.array([x,.62,z]); R.append((x-1,x+1,z-1,z+1)); break
            if s.ibt is None: p=place(2.,2.,(1.,6.)); p is not None and QL.bottle(g,(p[0],.02,p[1]),.82)
        else: s.ibt=None
        if s.mp is not None:
            for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1)):
                x,z=sx*(s.MW/2-.4),sz*(s.MH/2-.4)
                if free(x,z,.3,.3,.0,True): B.pin((x,.03,z),['pinb','pinr'][s.k%2],tilt=(-.1,.1*sx))
        if s.wall or r.random()<.7:   # thread between pins
            Y=[]
            for q in s.sheets:
                if not getattr(q['sh'],'ghost',False) and 'act' not in q: Y.append(B.pin(q['at_'](.5 if q['sh'].h>q['sh'].w else .94,.972)+[0,.03,0],tilt=(-.1,.1)))
            for _ in range(3): p=place(.4,.4,(1.,6.)); p is not None and Y.append(B.pin((p[0],.05,p[1]),tilt=(-.1,-.1)))
            for a,b in zip(Y[:-1],Y[1:]):
                mid=[(a+(b-a)*f) for f in np.linspace(.12,.88,9)]
                if not any(x0<m_[0]<x1 and z0<m_[2]<z1 for m_ in mid for (x0,x1,z0,z1) in s.RCT) and np.linalg.norm(b-a)<13: B.yarn(a,b,.05,seed=4,r=.022); [B.loop(q_-[0,.03,0]) for q_ in (a,b)]
    # ---------------------------------------------------------------- the feather
    def onpage(s,q,u): e=eg2i(u); p=np.array([np.interp(e,q[2]['a'],q[2]['p'][:,i]) for i in (0,1)]); return q[3](p[0]/q[4],1-p[1]/q[5])+[0,.02,0]
    def groups(s):
        G=[]
        for q in s.pens:
            if G and q[0]-G[-1][-1][1]<=110 and q[6] is G[-1][-1][6]: G[-1].append(q)
            else: G.append([q])
        o=[np.array(v) for v in ([1.2,2.0,-6.6],[5.6,2.2,-3.4],[3.4,2.2,-6.0],[-5.8,2.2,-3.2],[1.4,2.4,6.6])]; r=np.random.default_rng(s.film.seed+s.k); s.GR=[(g,o[int(r.integers(len(o)))],o[int(r.integers(4))]) for g in G]
    def nib(s,t):   # the way in and out goes on outside the picture until the shadow is gone too
        far=lambda off,d: (lambda u: np.asarray(off)*[1.9*u*u*(3-2*u),min(1.,1.9*u*u*(3-2*u)),1.9*u*u*(3-2*u)])(min(1.,d/62.))
        for n,(G,offo,offi) in enumerate(s.GR):
            a0=G[0][0]; bot=n==0 and s.ibt is not None; Ti=34. if bot else 62.; z1=G[-1][1]
            if n+1<len(s.GR) and t>z1+44 and t>=s.GR[n+1][0][0][0]-62: continue
            if t<a0-Ti: return (s.ibt.copy(),1.) if bot else (np.zeros(3),0.)
            if t<a0:
                b=s.onpage(G[0],0.); u=(t-a0+Ti)/Ti
                if bot: e=eg((u-.24)/.76); p=L3(s.ibt,b,e); p[1]=s.ibt[1]*(1-e)+b[1]*e+2.05*np.sin(np.pi*u**.62); return p,1.
                return b+far(offi,a0-t)+[0,.3*eg(1-u),0],1.
            if t>=z1:
                if t>=z1+65: return np.zeros(3),0.
                a=s.onpage(G[-1],1.); d=max(0.,t-z1-3.); return a+far(offo,d)+[0,.25*np.sin(np.pi*min(1.,d/40.)),0],1.
            for i,q in enumerate(G):
                if q[0]<=t<=q[1]: return s.onpage(q,(t-q[0])/(q[1]-q[0])),1.
                if i+1<len(G) and q[1]<t<G[i+1][0]: t1,t2=q[1],G[i+1][0]; u=(t-t1)/(t2-t1); e=u*u*(3-2*u); a,b=s.onpage(q,1.),s.onpage(G[i+1],0.); o=L3(a,b,e); o[1]+=np.sin(np.pi*u)*min(.10+.16*np.linalg.norm(a-b),1.4)*min(1,(t2-t1)/6.); return o,1.
        return np.zeros(3),0.
    def nibc(s,t):
        k=round(t*2)
        if k not in s._nb: s._nb[k]=s.nib(k/2.)
        return s._nb[k]
    def quillat(s,t):
        p,v=s.nibc(t)
        if v<=0: return None
        q=[s.nibc(t+d)[0] if s.nibc(t+d)[1]>0 else p for d in (-8,-5,-2,0,2,5,8)]; vel=np.clip((np.mean(q[4:],0)-np.mean(q[:3],0))/10.,-.16,.16); inb=1-sm((t-(s.GR[0][0][0][0]-34))/30.) if s.ibt is not None else 0.; a=np.array([.72,.60,-.36])+np.array([-.26*vel[0],0,-.24*vel[2]])+np.array([.020*np.sin(t*.11),0,.020*np.sin(t*.083+1)]); a=a*(1-inb)+np.array([.50,.80,-.26])*inb; return s.QU.at(p,a,np.array([-.25,1.,.42]),bend=(-1.0*vel[0]+.6*vel[2]+.05*np.sin(t*.07),.10*np.sin(t*.09)))
    # ---------------------------------------------------------------- the gold arrow: brings the picture, fetches the pin, presses it in, goes away
    def arrow(s,t):
        D=s.DI
        if D is None: return None,None,0.
        a,b=D.ta,D.tb; PN=s.PN
        if a<=t<b+92:
            D.mesh(min(t,b)); c=D.at_(*D.g)+[0,.13,0]
            if t<=b: return c,None,0.
            top=D.at_(.5,.965)+[0,.02,0]; g0=PN+[0,.24,0]; up_=np.array([0,.36,0])
            if t<=b+18: e=eg((t-b)/18.); return L3(c,g0,e)+[0,.55*np.sin(np.pi*e),0],PN.copy(),0.
            if t<=b+40: e=eg((t-b-18)/22.); p=L3(g0,top+up_+[0,.34,0],e)+[0,.75*np.sin(np.pi*e),0]; return p,p-up_,sm(e*1.4)
            if t<=b+48: e=sm((t-b-40)/8.); p=top+up_+[0,.34*(1-e),0]; return p,p-up_,1.
            if t<=b+52: return top+up_,top,1.
            e=eg((t-b-52)/38.); return L3(top+up_,top+s.goff,e),top,1.
        return None,(D.at_(.5,.965)+[0,.02,0] if t>=b+92 else None),1.
    def arrc(s,t):
        k=round(t*2)
        if k not in s._ac: s._ac[k]=s.gest(k/2.)
        return s._ac[k]
    def arrowat(s,t):
        p,pin,k=s.arrc(t); o=[]; B=s.B
        if p is not None: q=[s.arrc(t+d)[0] for d in (-5,-3,3,5)]; q=[p if i is None else i for i in q]; v=np.clip((np.mean(q[2:],0)-np.mean(q[:2],0))/8.,-.25,.25); o.append(s.AR.at(p,np.array([.44-.5*v[2],.06,.88+.5*v[0]]),np.array([.20-1.5*v[0],1.,.16-1.5*v[2]])))
        if pin is not None: keep=B.g; B.g=Geo(s.M); a=(1-k); B.pin(np.asarray(pin),tilt=(1.35*a-.10*k,.55*a+.08*k),r=.120); o.append(B.g.pack()); B.g=keep
        return join(*o) if o else None
    # ---------------------------------------------------------------- the camera
    def path(s):
        N=s.N; r=np.random.default_rng(s.film.seed*5+s.k*3+int(s.p.get('arrange',0))); s.QU=QL.Quill(s.M); s.AR=QL.Arrow(s.M,1.30); s._nb={}; s._ac={}; s.groups(); s.seg=[]; S=s.stops; sg=float(r.choice([-1,1]))   # segments: (t0,t1,kind,function)
        for q in s.sheets: q['Q']=s.rest(q)
        def vias(q):   # places the camera follows: marks on the map, steps of a strip
            o=[]
            if q['sh'] is None:
                T=[]
                for m in aslist(q['spec'].get('marks')): T.append((s.F(m[3]),s.W2(m[1],m[2])+[.55,0]))
                for c in aslist(q['spec'].get('cross')): T.append((s.F(c[2]),s.W2(c[0],c[1])+[.5,.1]))
                if not T and 'glow' in q: gl=q['glow']; T=[(gl.t0+(gl.t1-gl.t0)*f,gl.at(gl.head(gl.t0+(gl.t1-gl.t0)*f))[[0,2]]) for f in (.25,.65,1.)]
                if not T: T=[(q['at']+20,q['c'])]
                sp=float(q['spec'].get('near',1.)); T.sort(key=lambda a:a[0]); sprd=np.ptp(np.array([a[1] for a in T]),axis=0).max() if len(T)>1 else 0
                for i,(t,p) in enumerate(T): o.append([t,p[0],p[1],(5.5+.05*sprd)*sp,42.-3*(i%2),sg*(15.-6*i)])
            else:
                for u,v,t in q['sh'].steps: p=q['at_'](u,v); o.append([t,p[0],p[2]-.05,7.0,60.,sg*5])
            m=[]
            for v in o:   # marks that follow quickly are taken together
                if m and v[0]-m[-1][0]<44: m[-1][0]=(m[-1][0]+v[0])/2; m[-1][1]=(m[-1][1]+v[1])/2; m[-1][2]=(m[-1][2]+v[2])/2; m[-1][3]*=1.05
                else: m.append(v)
            return m
        keys=[]; i=0; t=0.; cur=None
        if s.out:
            q=S[0]
            if q['go']: u,v,_=q['sh'].steps[0]; p=q['at_'](u,v); Q0=np.array([p[0]+.55,p[2]-.10,np.log(7.6),0,.21,0.]); s.seg.append((0,EXIT,'path',Path(s.DO.pose(),Q0,Q0,0,EXIT,EXIT+1,EXIT+2))); cur=dict(Q=Q0,dep=EXIT); t=EXIT; i=0
            else: e=int(min(EXIT+22,q['dep']-1)); s.seg.append((0,e,'path',Path(s.DO.pose(),q['Q'],q['Q'],0,e,e+1,e+2))); cur=q; t=e; i=1
        free=[]   # list of (key times, keys) being collected
        def close(q):   # end a stretch at the rest over paper q
            nonlocal free,cur,t
            T=[a for a,_ in free]; K=[b for _,b in free]
            if len(T)==1:   # nothing on the way: two low places in between
                a,b=T[0],q['arr']; A,B_=cur['Q'][:2],q['Q'][:2]; y=sg*float(r.uniform(8,13)); d=np.hypot(*(B_-A)); h1=float(np.clip(122*d/(b-a),5.0,9.6)); p1=float(np.interp(h1,[5.,9.6],[50.,68.])); y*=float(np.interp(h1,[5.,9.6],[1.,.35])); T+=[a+(b-a)*.38,a+(b-a)*.69]; K+=[eye6(*(A+(B_-A)*.38),h1,p1,-y),eye6(*(A+(B_-A)*.72),h1*.90,p1-6.,-y*1.2)]
            T.append(q['arr']); K.append(rest6(q['Q'])); fix=[0]
            for a in range(1,len(T)): T[a]=max(T[a],T[a-1]+34)
            V0=np.array([.052*(-sg if False else 1),.0016,-.070,.045,-.01,0.])*0 if cur is not None else s.v0; s.seg.append((T[0],T[-1],'free',spl(T,K,V0))); cur=q; t=T[-1]; free=[]
        if cur is None:   # the opening: from far over the clouds
            q0=S[0]; c=q0['c'] if q0['sh'] is None else np.array([q0['x'],q0['z']]); yw=sg*31.; free=[(0.,eye6(c[0]*.6,c[1]*.6,6.4,8.,yw*1.06,20.0))]; s.v0=np.array([np.sin(yw*RAD)*.095,.0010,-np.cos(yw*RAD)*.095,.038,-.012*sg,0.])
        while i<len(S):
            q=S[i]
            if cur is not None and not free: free=[(cur['dep'],rest6(cur['Q']))]
            if q['go']:
                v=vias(q); 
                if not free and cur is None: pass
                first=len(free)==1 and cur is None
                if first and v and v[0][0]>150: f=v[0][0]; yw=sg*30.; p=np.array(v[0][1:3]); free+=[(f*.47,eye6(*(q['c'] if q['sh'] is None else p)*.8,7.2,14.,yw,12.6))]
                for a in v: free.append((a[0]+4,eye6(a[1],a[2],a[3],a[4],a[5])))
                if q['sh'] is not None and i==len(S)-1: q['arr']=min(max(free[-1][0]+90,q['arr']),s.DV0-10); close(q)
                elif i==len(S)-1: s.tailmap=q
            else:
                if len(free)==1 and cur is None: a=q['arr']; c=np.array([q['x'],q['z']]); yw=sg*30.; free+=[(a*.30,eye6(*(c*.85),7.2,14.,yw,12.0)),(a*.62,eye6(*(c+[-.6*sg,-.3]),5.7,30.,yw*.72))]
                close(q)
            i+=1
        if free and len(free)>1 or (free and cur is None):   # the last stop is the map: rest above it
            q=S[-1]; T=[a for a,_ in free]; K=[b for _,b in free]; Q=np.array([q['c'][0],q['c'][1],np.log(9.8),0,.24,0.]); e=min(T[-1]+110,s.DV0-6); T.append(max(e,T[-1]+40)); K.append(rest6(Q)); s.seg.append((T[0],T[-1],'free',spl(T,K,s.v0 if cur is None else 0.))); q['Q']=Q; cur=q
        s.cur=cur; s.dive=Path(cur['Q'],cur['Q'],s.DI.pose(),s.DV0-2,s.DV0-1,s.DV0,N) if s.DI is not None else None
        if not s.into: q=cur['Q']; e=rest6(q); s.seg.append((s.DV0-30,N+1,'free',spl((s.DV0-30,N+1),[e,e+np.array([0,np.log(1.32),3.4,-19.,0,0])],0.,np.array([0,.0016,.05,-.22,0,0]))))
    def drift(s,q,t,a,b):
        q=np.array(q,float); L=float(b-a)
        if L<30: return q
        k=sm((t-a)/36.)*(1-sm((t-b+24)/24.)); u=np.clip((t-a)/L,0,1); m=min(1.,L/200.); q[2]-=.040*m*k*np.sin(np.pi*u); q[0]+=.12*m*k*np.sin(np.pi*u); return q
    def cam3(s,t):   # eye, point looked at, up, height, free or not
        def from5(q): x,z,l,tx,tz,r=q; h=np.exp(l); return np.array([x+h*tx,.05+h,z+h*tz]),np.array([x,.05,z]),np.array([np.sin(r),0,-np.cos(r)]),h
        if s.dive is not None and t>=s.DV0: return (*from5(s.dive.par(t)),0)
        for a,b,k,f in s.seg:
            if a<=t<b or (t<a and a==s.seg[0][0]):
                if k=='path': return (*from5(f.par(t)),0)
                q=f(t); e,r,u,fw=VC.camb((q[0],np.exp(q[1]),q[2]),q[4],q[3],q[5]); d=min((e[1]-.05)/max(-fw[1],.02),40.); return e,e+fw*d,u,e[1]-.05,1
        # standing over a paper
        a=max([g[1] for g in s.seg if g[1]<=t] or [0]); b=min([g[0] for g in s.seg if g[0]>t]+[s.DV0]); q=None
        for g in s.stops:
            if 'Q' in g and g['arr']-60<=t and (q is None or g['arr']>q['arr']) and abs(a-g.get('arr',0))<2: q=g
        q=q or min([g for g in s.stops if 'Q' in g],key=lambda g: abs(g['arr']-a)); return (*from5(s.drift(q['Q'],t,a,b)),0)
    def cam(s,t): e,to,u,h,_=s.cam3(t); UP[0]=u; return tuple(e),tuple(to)
    def basisc(s,t): C=s.cam(t); e,r,u,f=basis_(*C); return e,r,u,f,TF
    def focus(s,t): e,to,u,h,fr=s.cam3(t); d=np.linalg.norm(to-e); return float(min(d,9.6 if t<200 and not s.out else 40.))
    def ground(s,t): e,to,u,h,_=s.cam3(t); f=(to-e)/np.linalg.norm(to-e); d=min(np.linalg.norm(to-e),10.5); p=e+f*d; return p[0],p[2],h
    def hot(s,t):   # the running light, if one runs
        for g in s.glows:
            if g.live(t): return g.at(g.head(t))
        return None
    def lights(s,t):
        x,z,h=s.ground(t); k=max(1.,h/10.); l=s.lt; L=[light(0,(x-7.2*k,18.0*k,z-9.6*k),(7.2*k,-18.0*k,9.6*k),tuple(np.array(l['key'])*l['kp']*k*k),20,40,.78*k,res=2048,bias=.03),light(0,(x+15.,9.,z+5.),(-15.,-9.,-5.),tuple(np.array(l['fill'])*l['fp']*min(k,1.5)),30,56,.7,res=256,shadow=0,bias=.04)]; q=s.hot(t)
        if q is not None: L.append(light(2,(q[0],.62,q[2]),(0,-1,0),s.omni,30,45,.05,res=64,shadow=0))
        return L
    def haze(s,t): e,to,u,h,_=s.cam3(t); p=np.degrees(np.arcsin(np.clip((e[1]-to[1])/np.linalg.norm(to-e),-1,1))); return .003+.017*sm((56-p)/44.)
    # ---------------------------------------------------------------- the clouds
    def scr(s,P,b): e,r,u,f,tn=b; q=np.atleast_2d(P)-e; z=q@f; zz=np.maximum(z,1e-3); return W_/2+q@r/(zz*tn)*H_/2,H_/2-q@u/(zz*tn)*H_/2,z
    def cpos(s,c,t): ph=c.ph; k=.35 if c.tag[:1]=='#' else 1.; return c.c+k*np.array([.16*np.sin(t*.011+ph)+.0011*(t-s.N*.5),.07*np.sin(t*.017+ph*2),.12*np.cos(t*.009+ph)])
    def sky_(s):
        import pickle; CL=s.CLD=[]; WIN=s.WIN=list(s.keep); L=np.linspace; N=s.N
        for i,q in enumerate(s.sheets):
            P=np.array([q['at_'](u,v)+[0,.02,0] for u in L(.05,.95,9) for v in L(.08,.93,7)]); a=max(0,q['arr']-46); WIN.append((a,q['dep']+(8 if q is not s.host else 60),P))
        if s.DI is not None: s.DI.mesh(1e6); WIN.append((s.tb-(26 if s.pm in ('pin','push','tap') else 96),N+1,np.array([s.DI.at_(u,v) for u in L(.05,.95,6) for v in L(.08,.92,5)])))
        if s.DO is not None: s.DO.mesh(1e6); WIN.append((0,min(s.stops[0]['dep']+10,EXIT+120),np.array([s.DO.at_(u,v) for u in L(.05,.95,6) for v in L(.08,.92,5)])))
        if s.ibt is not None and s.pens: WIN.append((s.pens[0][0]-60,s.pens[0][0]+20,s.ibt[None]+[0,.5,0]))
        TT=list(range(0,N+1,6)); BB={t:s.basisc(t) for t in TT}; HT={t:s.hot(t) for t in TT}; big=1e9
        MP=[(a,b,P) for a,b,P in WIN]
        def clear(c,pad=1.14):
            sz=c.size()*.5; w_=sz[0]
            if c.tag!='thru' and c.c[1]<3.4:
                for (x0,x1,z0,z1) in s.RCT:
                    if x0-w_*.42<c.c[0]<x1+w_*.42 and z0-w_*.30<c.c[2]<z1+w_*.30: return False
            pv=None
            for t in TT:
                b=BB[t]; cc=s.cpos(c,t); X,Y,z=s.scr(cc,b)
                if c.tag!='thru' and pv is not None and z[0]>.3 and pv[2]>.3 and ((0<X[0]<W_ and 0<Y[0]<H_) or (0<pv[0]<W_ and 0<pv[1]<H_)) and np.hypot(X[0]-pv[0],Y[0]-pv[1])/6.>25.: return False
                pv=(X[0],Y[0],z[0])
                if z[0]<.2:
                    if np.linalg.norm(cc-b[0])<max(sz)*1.05 and c.tag!='thru': return False
                    continue
                if c.tag=='thru': continue
                if np.linalg.norm(cc-b[0])<max(sz)*.80: return False
                rx=sz[0]*.92/(z[0]*TF)*H_/2; vy=abs(b[2][1])*sz[1]+np.hypot(b[2][0],b[2][2])*sz[2]; ry=vy*.92/(z[0]*TF)*H_/2
                if X[0]+rx*1.2<-40 or X[0]-rx*1.2>W_+40 or Y[0]+ry*1.2<-40 or Y[0]-ry*1.2>H_+40: continue
                P=[w[2] for w in MP if w[0]<=t<w[1]]
                if HT[t] is not None: P.append(HT[t][None])
                if P: x,y,zz=s.scr(np.vstack(P),b); ins=((x-X[0])/(rx*pad))**2+((y-Y[0])/(ry*pad))**2<1.; ins&=(zz>z[0]-sz[1]*.5)&(x>-40)&(x<W_+40)&(y>-40)&(y<H_+40)
                if P and ins.any(): return False
            return True
        key=f"v4_{s.film.seed}_{s.k}_{s.p.get('arrange',0)}_"+hashlib_(json.dumps([[q['x'],q['z'],q['arr'],q['dep']] for q in s.sheets]+[N,len(WIN),[list(map(float,(w[0],w[1],w[2].sum()))) for w in WIN]],default=float)); fn=os.path.join(s.film.cache,f'clouds_{key}.pkl')
        if os.path.exists(fn):
            for a in pickle.load(open(fn,'rb')): c=VC.Cl(*a[:3],st=a[3],ext=a[4],er=a[5],glow=a[6],ph=a[7],tag=a[8]); CL.append(c)
            return
        r=np.random.default_rng(s.film.seed*3+s.k*7+12); far=lambda p,w,m=.62: all(np.linalg.norm((np.array(p)-c.c)*[1,1.6,1])>m*(w+c.w)*.5 for c in CL); cnt={}
        def put(*a,**k): c=VC.Cl(*a,**k); ok=clear(c); ok and CL.append(c); return ok
        fr=[(a,b) for a,b,k,_ in s.seg if k=='free' and a<s.DV0-40]
        for n,(a,b) in enumerate(fr):   # beside, below and above the flight; one thin cloud right on the way
            opening=n==0 and not s.out; tm=a+(b-a)*(.15 if opening else .50); B0=s.basisc(tm); way=np.linalg.norm(s.basisc(tm+16)[0]-s.basisc(tm-16)[0]) if not opening else 9.
            if opening or way>1.9: CL.append(VC.Cl(3,B0[0]+B0[3]*.4+np.array([.2,-.35,0]),4.7 if opening else 2.3,st=(1.5,1.0),ext=.80 if opening else .60,er=.60,tag='thru'))
            for kind,m in (('side',12 if n==0 and not s.out else 8),('low',12 if n==0 and not s.out else 7),('over',4)):
                k=0
                for _ in range(1100):
                    if k>=m: break
                    t=r.uniform(a,a+(b-a)*.72); e,ri,u,f,_t=s.basisc(t); f0=np.array([f[0],0,f[2]]); f0/=np.linalg.norm(f0)+1e-9; d=r.uniform(4.0,10.5); w=r.uniform(3.0,6.0)
                    if kind=='side': q=r.choice([-1,1])*r.uniform(2.6,5.6); y=e[1]+r.uniform(-1.9,.6)
                    elif kind=='low': q=r.uniform(-5,5); y=e[1]-r.uniform(2.0,3.6)
                    else: q=r.uniform(-3.4,3.4); y=e[1]+r.uniform(2.0,3.4); d=r.uniform(8,14)
                    p=e+f0*d+ri*q; p[1]=max(1.3,y)
                    if far(p,w,.80) and put(int(r.choice([0,1,2,3,4,0,1,8,10])),p,w,st=(r.uniform(1.,1.35),r.uniform(.9,1.15)),glow=float(r.choice([0,0,0,1.,1.2])),ph=r.uniform(0,6),tag=kind): k+=1
                cnt[kind]=cnt.get(kind,0)+k
        E=np.array([BB[t][0] for t in TT]); c0=E.mean(0); k=0; e0,_,_,f_0,_=BB[TT[0]]; base=np.arctan2(f_0[0],-f_0[2])
        for _ in range(1500):   # the far field up to the dark
            if k>=(17 if not s.out else 10): break
            a=(base if not s.out else 0.)+r.uniform(-1.0,1.0); d=r.uniform(14,40); o=e0 if not s.out else c0; p=np.array([o[0]+d*np.sin(a),r.uniform(2.2,8.4),o[2]-d*np.cos(a)]); w=r.uniform(6,11.5)
            if far(p,w,.72) and put(int(r.integers(0,8)),p,w,st=(r.uniform(1.,1.3),1.),glow=float(r.choice([0,0,.9])),ph=r.uniform(0,6),tag='far'): k+=1
        cnt['far']=k; k=0; X=[q['x'] for q in s.sheets]+([-s.MW/2,s.MW/2] if s.mp is not None else []); Z=[q['z'] for q in s.sheets]+([-s.MH/2,s.MH/2] if s.mp is not None else []); bx=(min(X)-6.5,max(X)+6.5,min(Z)-5.5,max(Z)+5.5); area=(bx[1]-bx[0])*(bx[3]-bx[2])
        for _ in range(3500):   # low over the table
            if k>=int(np.clip(area/14.,14,34)): break
            p=np.array([r.uniform(*bx[:2]),r.uniform(.75,3.0),r.uniform(*bx[2:])]); w=r.uniform(2.0,4.3)
            if far(p,w,.78) and put(int(r.integers(0,12)),p,w,st=(r.uniform(.95,1.25),r.uniform(.9,1.2)),er=.32,glow=float(r.choice([0,0,0,.8])),ph=r.uniform(0,6),tag='sea'): k+=1
        cnt['sea']=k; rect=[(f'#s{n}',q['at_'],10,(1.6,3.3),(.05,.70)) for n,q in enumerate(s.sheets)]
        for nm,D in (('#DI',s.DI),('#DO',s.DO)):
            if D is not None: D.mesh(1e6); rect.append((nm,D.at_,7,(1.1,1.9),(.06,.40)))
        for nm,at,m,wr,of in rect:   # at the edges of papers and pictures
            k=0; W0,H0=np.linalg.norm(at(1,.5)-at(0,.5)),np.linalg.norm(at(.5,1)-at(.5,0))
            for _ in range(900):
                if k>=m: break
                q=r.uniform(0,2*(W0+H0)); u,v=(q/W0,1.) if q<W0 else (1.,1-(q-W0)/H0) if q<W0+H0 else (1-(q-W0-H0)/W0,0.) if q<2*W0+H0 else (0.,(q-2*W0-H0)/H0); p=at(u,v); d=np.array([np.sign(u-.5)*(abs(u-.5)>.49),0,-np.sign(v-.5)*(abs(v-.5)>.49)]); w=r.uniform(*wr); p=np.array([p[0],0,p[2]])+d*(w*.26+r.uniform(*of)); p[1]=.16+.13*w+r.uniform(0,.22)
                if far(p,w,.60) and put(int(r.choice([5,6,7,8,9,10,11])),p,w,st=(r.uniform(.9,1.25),r.uniform(.95,1.2)),er=.30,glow=float(r.choice([0,0,0,.7,.9])),ph=r.uniform(0,6),tag=nm): k+=1
            cnt[nm]=k
        s.cnt=cnt; pickle.dump([(c.k,tuple(c.c),c.w,c.st,c.ext,c.er,c.glow,c.ph,c.tag) for c in CL],open(fn+f'.{os.getpid()}','wb')); os.replace(fn+f'.{os.getpid()}',fn)
    def clouds_at(s,t):
        o=[]; hp=s.hot(t)
        for c in s.CLD:
            ph=c.ph; p=s.cpos(c,t); gl=c.glow*(.72+.38*np.sin(t*.060+ph*3))
            if hp is not None: gl+=1.05*np.exp(-(((p[0]-hp[0])**2+(p[2]-hp[2])**2+(p[1]*.7)**2)/3.4))
            if c.tag=='#DI': d=p-np.array([s.DI.f[0],p[1],s.DI.f[2]]); p=p+d/(np.linalg.norm(d)+1e-6)*.38*np.exp(-((t-s.tb)/16.)**2)
            o.append((c.inst(p,max(0.,gl)),c.k))
        return o
    # ---------------------------------------------------------------- one picture
    def setpages(s,t):
        T=s.X.t
        for ink,ti,base,keys in s.inks:
            if keys is not None and keys.B: ink.clean(T[ti],base); keys.draw(T[ti],base,t)
            elif keys is None and ti==getattr(s,'tC',-1) and s.fills: 
                ink.clean(T[ti],base)
                for b,m,t0,c in s.fills: k=sm((t-t0)/34.); q=T[ti][b[0]:b[1],b[2]:b[3]]; B0=base[b[0]:b[1],b[2]:b[3]]; q[:]=B0 if k<=0 else u8(B0.astype(np.float32)*(1-m*k)+c*m*k)
            if keys is not None and keys.B: ink.drawover(T[ti],t)
            elif s.fills and ti==getattr(s,'tC',-1): ink.drawover(T[ti],t)
            else: ink.draw(T[ti],base,t)
    def pop(s,t,t0,T=20.): u=np.clip((t-t0)/T,0,1); return float(1-np.exp(-6.2*u)*np.cos(7.2*u)*(1-u)) if u>0 else 0.
    def dyn(s,t,tools=True):
        o=[D.mesh(t) if D is s.DO else s.picmesh(t) for D in (s.DO,s.DI) if D is not None and D.vis(t)]+s.paperdyn(t)+[s.cardmesh(c,t) for c in s.cards]+[s.slipmesh(c,t) for c in s.slips]; M=s.M
        if tools: o+=[s.quillat(t) if s.pens else None,s.arrowat(t)]
        o+=[g.mesh(t,M) for g in s.glows]; G=Geo(M); any_=False
        for p,m,sc,a,kind in s.marks:
            k=s.pop(t,a)
            if k>.02: any_=True; (QL.marker if kind=='drop' else PR.pawn if kind=='pawn' else PR.ball)(G,(p[0],p[1]-.02,p[2]),m,(sc if kind!='pawn' else sc*1.5)*k)
        if any_: o.append(G.pack())
        for p,a in s.cross:
            k=s.pop(t,a,24.)
            if k>.02: o.append(QL.cross3(M,(p[0],.03+.5*(1-min(1,k)),p[1]),.12+1.2*(1-k),.98*k))
        for a,p,c in [(m[3]+6,(m[0][0],m[0][2]),m[1]) for m in s.marks if m[4]!='ball']+[(a+6,p,'mr') for p,a in s.cross]:
            for q in range(3):
                u=(t-a-q*26)/52.
                if 0<u<1: G=Geo(M); r0=.12+1.0*eg(u); w=.032*(1-u)**1.4; G.lathe([[r0-w,.085],[r0,.085+w*.7],[r0+w,.085]],'ln' if c in ('mr','mbk') else c,(p[0],0,p[1]),56,cap=False); o.append(G.pack())
        o=[q for q in o if q is not None]; return join(*o) if o else None
    def linehalo(s,t,dep):   # the glow round the shining lines, only where they are seen
        o=None; b=s.basisc(t)
        for g in s.glows:
            a=g.head(t)
            if a<.05: continue
            n=max(4,int(a/.035)); q=np.linspace(0,a,n); P=np.stack([np.interp(q,g.L,g.P[:,i]) for i in range(3)],1); X,Y,z=s.scr(P,b); d=np.linalg.norm(P-b[0],axis=1); vis=(z>.1)&(X>-60)&(X<W_+60)&(Y>-60)&(Y<H_+60); xi,yi=np.clip(X,0,W_-1).astype(int),np.clip(Y,0,H_-1).astype(int); vis&=dep[yi,xi]>d-.22
            if not vis.any(): continue
            px=g.r/(np.maximum(z,.1)*TF)*H_/2; mm=np.zeros((H_,W_),np.uint8)
            for i in range(n-1):
                if vis[i] and vis[i+1]: cv2.line(mm,(int(X[i]*8),int(Y[i]*8)),(int(X[i+1]*8),int(Y[i+1]*8)),255,max(1,int(round(px[i]*2))),cv2.LINE_AA,3)
            m=mm.astype(np.float32)/255; k=float(np.median(px[vis]))
            if a<g.E-.01 and vis[-1]: cv2.circle(m,(int(X[-1]*8),int(Y[-1]*8)),int(max(2.,px[-1]*3.2)*8),2.4,-1,cv2.LINE_AA,3)
            q=cv2.resize(m,(W_//2,H_//2),interpolation=cv2.INTER_AREA); a1=cv2.GaussianBlur(q,(0,0),1.6*k+.8); q4=cv2.resize(q,(W_//8,H_//8),interpolation=cv2.INTER_AREA); up=lambda v: np.maximum(cv2.resize(v,(W_,H_),interpolation=cv2.INTER_CUBIC),0); e=[up(a1),up(cv2.GaussianBlur(q4,(0,0),1.6*k+.7)),up(cv2.GaussianBlur(q4,(0,0),5.0*k+1.5))]; o=e if o is None else [np.maximum(x,y) for x,y in zip(o,e)]
        return o
    def rays(s,t): e,r,u,f,tn=s.basisc(t); yy,xx=np.mgrid[4:H_:8,4:W_:8].astype(np.float32); D=f+r*((xx+.5-W_/2)/(H_/2)*tn)[...,None]-u*((yy+.5-H_/2)/(H_/2)*tn)[...,None]; return e,D/np.linalg.norm(D,axis=2,keepdims=True)
    def shot(s,t,N=None,T=1,tools=True):
        s.setpages(t); [D.tex(t) for D in (s.DO,s.DI) if D is not None and D.vis(t)]; N=N or s.film.samples; d=s.dyn(t,tools); d2=s.dyn(t+.5,tools); d2=d2[0] if d is not None and d2 is not None and len(d2[0])==len(d[0]) else None; C2=s.cam(t+.5); LI=s.lights(t); C=s.cam(t); x,z,h=s.ground(t); fo=s.focus(t); fd=s.haze(t); l=s.lt
        im,dep=render(s.G0,d,s.M,LI,C,C2,d2,tex=s.X,W=W_,H=H_,N=N,T=T,fov=FV,lens=0,focus=fo,fogDen=fd,KL=N,key=-1,**{**KW,'fog':l['hz'],'fogMax':1.,'sky':l['sky'],'skyRes':4,'skyBias':.03,'skyC':(float(x),1.,float(z)),'skyHalf':float(max(9.,h*.95))}); dep=np.where(dep<=0,1e4,dep).astype(np.float32)
        s.cam(t); e,D=s.rays(t); P=(e+D*dep[4::8,4::8][...,None]).reshape(-1,3); CL=s.clouds_at(t); sh=(VC.shadow(P,[q for q in CL if q[0][1]<2.4])*(.60+.40*VC.shadow(P,[q for q in CL if q[0][1]>=2.4],steps=8))).reshape(H_//8,W_//8); sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),.8),(W_,H_),interpolation=cv2.INTER_LINEAR)[...,None]; im=im*(np.array([.30,.36,.43],np.float32)*(1-sh)+sh); hl=s.linehalo(t,dep); hc=np.array(s.halo,np.float32)
        if hl is not None: al=np.clip(im/(im.mean(2,keepdims=True)+.05),.4,1.8); im=im+hl[0][...,None]*hc+hl[1][...,None]*hc*np.array([.63,.50,.42],np.float32)+hl[2][...,None]*hc*np.array([.57,.39,.30],np.float32)*(.25+.55*al)*1.5
        fr=s.cam3(t)[4]; k=1. if fr else sm((h-4.2)/4.); return dof2(im.astype(np.float32),dep,.012+(.050 if fr else .060)*k,fo,T=T),dep,CL
    def cloudlay(s,o,t,dep,CL,T=1):
        b=s.basisc(t); fd=s.haze(t); _,_,_,h,fr=s.cam3(t); l=s.lt; C=VC.layer(b,CL,dep,VC.cols(np.array(l['ck'])*2.05,np.array(l['ca'])*.34,np.array(l['cl'])*.42,np.array(l['cg'])*3.4,fog=tuple(np.array(l['hz'][0])*1.25),fd=max(0.,fd-.003)),.055 if fr else .012+.060*sm((h-4.2)/4.),s.focus(t),frame=t,T=T); a=np.clip(C[...,3:4],0,1); c=C[...,:3]/np.maximum(C[...,3:4],1e-3); y=VC.tone(c); vg=_vig(H_,W_,.30)[...,None]; return np.clip((o.astype(np.float32)/255*(1-a)+y*vg*a)*255+.5,0,255).astype(np.uint8)
    def setup(s):   # which ink in the print gives which tone under this lamp
        D=s.DI or s.DO
        if D is None: return
        ys=np.repeat(np.repeat(np.linspace(0,255,64).astype(np.uint8)[None,:,None],36,0),3,2); ys=cv2.resize(ys,(1280,720),interpolation=cv2.INTER_NEAREST); t_=s.N-1 if D is s.DI else 0; D.tex(t_); D.last=round(D.src.ix(t_),2); s.X.t[D.ti]=np.ascontiguousarray(inlay(D.A0,ys,int(round(D.pw*AB_)))); im=grade(s.shot(t_,6,T=2,tools=False)[0],seed=1,**{**s.WA,'vig':0,'grain':0}); q=cv2.warpPerspective(im,cv2.getPerspectiveTransform(D.quad(s.cam(t_),t_).astype(np.float32),ID4),(W_,H_))[220:610].astype(np.float32); x=np.linspace(0,255,64); y=np.array([[np.median(q[:,int((i+.3)*20):int((i+.7)*20)+1,c]) for i in range(64)] for c in range(3)]); y=np.maximum.accumulate(y,1)+np.arange(64)*1e-3; T=np.arange(256); L=np.stack([np.interp(T*np.array([.985,.965,.93])[c],y[c],x) for c in range(3)],1); L=np.clip(.86*L+.14*T[:,None],0,255).astype(np.uint8)[None]
        for d in (s.DO,s.DI):
            if d is not None: d.lut=L; d.last=None
    def quads(s):   # where the picture stands at the border to the film, so that nothing jumps
        o={}
        if s.DI is not None: o['in']=s.DI.quad(s.cam(s.N-1),s.N-1).tolist()
        if s.DO is not None: o['out']=s.DO.quad(s.cam(0),0).tolist()
        s.Q=o; fn=os.path.join(s.film.cache,f'quad_{s.k}.json'); json.dump(o,open(fn+f'.{os.getpid()}','w')); os.replace(fn+f'.{os.getpid()}',fn)
    def frame(s,t,N=None,T=1):
        im,dep,CL=s.shot(t,N,T); o=grade(im,seed=t,**s.WA); o=s.cloudlay(o,t,dep,CL,T)
        if s.DI is not None and t>s.N-42: o=over_(o,s.DI.src(t),s.DI.quad(s.cam(t),t),sm((t-s.N+42)/40.))
        if s.DO is not None and t<44: o=over_(o,s.DO.src(t),s.DO.quad(s.cam(t),t),1-sm((t-2)/42.))
        e=1.
        if s.k==0: e=min(e,sm((t+1)/12.))
        if s.k==len(s.film.parts)-1: e=min(e,sm((s.N-t)/36.))
        return o if e>=1 else np.clip(o*e+.5,0,255).astype(np.uint8)
    def speeds(s,step=3):   # how fast the table and the near clouds run over the screen, pixels a frame
        o=[]
        for t in range(0,s.N-1,step):
            b1,b2=s.basisc(t),s.basisc(t+1); e,r,u,f,tn=b1; d=[]
            for X in np.linspace(-.9,.9,7):
                for Y in np.linspace(-.9,.9,5):
                    v=f+r*X*tn*16/9+u*Y*tn; k=(.05-e[1])/v[1] if v[1]<-1e-3 else 1e9
                    if k>60: continue
                    p=e+v*k; x,y,z=s.scr(p,b2); x0,y0,z0=s.scr(p,b1); d.append(np.hypot(x-x0,y-y0)[0])
            c=np.array([s.cpos(q,t) for q in s.CLD]).reshape(-1,3); x0,y0,z0=s.scr(c,b1); x,y,z=s.scr(c,b2); m=(z0>1.6)&(x0>0)&(x0<W_)&(y0>0)&(y0<H_)&np.array([q.tag!='thru' for q in s.CLD]); o.append((t,np.median(d) if d else 0,np.max(d) if d else 0,np.max(np.hypot(x-x0,y-y0)[m]) if m.any() else 0))
        o=np.array(o)
        for a,b,k,_ in s.seg:
            m=o[(o[:,0]>=a)&(o[:,0]<b)]
            if len(m) and k=='free' and m[:,1].max()>16.5: s.warn.append(f'the camera is fast between {(a+s.P0)/FPS:.1f}s and {(b+s.P0)/FPS:.1f}s ({m[:,1].max():.0f} pixels a frame; under 15 is calm): leave more time between the last word of one stop and the first of the next, or try another "arrange"')
        return o
def hashlib_(x): import hashlib; return hashlib.md5(x.encode()).hexdigest()[:12]
# ---------------------------------------------------------------- the calmest of several arrangements
def World(film,k,say=print,tries=7):
    """the world of table part k. Without "arrange" in the plan several arrangements of the papers are tried once and the one with the calmest camera is kept (work/cache)"""
    p=film.parts[k]
    if p.get('arrange') is not None: return World_(film,k,say)
    fn=os.path.join(film.cache,f'arrange_{k}_{hashlib_(json.dumps([p,film.seed],default=str,sort_keys=True))}.json')
    if os.path.exists(fn): p['arrange']=json.load(open(fn)); return World_(film,k,say)
    best=None
    for a in range(tries):
        p['arrange']=a; w=World_(film,k,say); v=float(w.speeds(6)[:,1].max()); w.warn=[x for x in w.warn if not x.startswith('the camera is fast')]; c=max(v,11.)+4*len(w.warn)+.15*max(0.,w.cost-6)
        if best is None or c<best[0]-.05: best=(c,a,w)
        del w
        if best[0]<=13.: break
    p['arrange']=best[1]; w=best[2]; w.quads(); q=fn+f'.{os.getpid()}'; json.dump(best[1],open(q,'w')); os.replace(q,fn); return w
