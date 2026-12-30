# hands.py - what the gold arrow does on the table. Never the same way twice running: it brings a picture and pins it, turns one over, pulls a sheet away,
# pushes one in, takes photographs off a pile, taps, runs along a line, goes round a word. Which one comes where is worked out for the whole film (acts).
from sheets import *
PICS='turn pin pull push pile tap'.split()        # how the picture into the next film comes
PAPS='pull turn slide'.split()                    # what is done to a paper before it is read
PNTS='tap along ring'.split()                     # how the arrow shows a word or a place
ALL=set(PICS+PAPS+PNTS+['none'])
OFF=[[2.2,2.4,6.2],[9.2,2.5,3.0],[-9.4,2.5,2.6],[-2.4,2.4,6.2],[8.2,2.6,5.0]]
def acts(film):   # {(part,'pic'): way, (part,stop): way}; what the plan says goes first, the rest is dealt so that every way comes once before one comes again
    if hasattr(film,'_acts'): return film._acts
    r=np.random.default_rng(film.seed+5); A=[list(r.permutation(x)) for x in (PICS,PAPS,PNTS)]; used=[[],[],[]]; o={}
    def deal(j,want=None,ok=None):
        if want: used[j].append(want); return want
        L=[a for a in A[j] if ok is None or a in ok]; w=min(L,key=lambda a: (used[j].count(a),a in used[j][-1:],L.index(a))); used[j].append(w); return str(w)
    P=film.parts
    for k,p in enumerate(P):
        if p['kind']!='table': continue
        out=k>0; n=0; S=p['stops']
        for i,q in enumerate(S):
            w=q.get('arrow')
            if w: o[k,i]=w; w in PAPS and used[1].append(w); w in PNTS and used[2].append(w); n+=1; continue
            if q['kind'] in ('note','telegram','ledger','graph','letter','dossier','plan','front','calendar') and not (i==0 and out) and n<1: o[k,i]=deal(1,ok=('pull','slide') if q['kind']=='front' else None); n+=1
            else: o[k,i]='point'
        if k+1<len(P): o[k,'pic']=deal(0,p.get('picture'))
        for i,q in enumerate(S):
            if o[k,i]=='point': o[k,i]=deal(2)
    film._acts=o; return o
class Turn:   # a sheet that turns over where it lies: e 0 = face down, 1 = face up
    def __init__(s,c,yaw,w,sd): s.c=np.array(c,float); a,b=np.cos(yaw),np.sin(yaw); s.R=np.array([[a,0,b],[0,1,0],[-b,0,a]]); s.w,s.sd=w,sd   # columns: width, up, height
    def go(s,P,e,n=False):
        th=np.pi*(1-e); q=(np.asarray(P,float)-(0 if n else s.c))@s.R; c,z=np.cos(th),np.sin(th)*s.sd; x,y=q[...,0].copy(),q[...,1].copy()
        if not n: y=y+.16*s.w*np.sin(th)*((2*x/s.w)**2-.33)*(1 if e<.5 else -1)*abs(np.cos(th))**.5
        X=x*c-y*z; Y=x*z+y*c
        if not n: Y=Y+np.sin(th)*s.w*.47+.05*(1-e)
        q[...,0],q[...,1]=X,Y; return q@s.R.T+(0 if n else s.c)
    def mesh(s,d,e): return d if e>=1 else [s.go(d[0],e).astype(np.float32),s.go(d[1],e,True).astype(np.float32)]+list(d[2:])
def shifted(d,c,o,a=0.,tilt=0.):   # moved by o, turned by a about c
    R=rotY(a)@rotX(tilt); c=np.array(c,float); return [((d[0]-c)@R.T+c+o).astype(np.float32),(d[1]@R.T).astype(np.float32)]+list(d[2:])
def cover(kind,w,h,seed,words):   # a sheet that lies over another one: no invented words on it
    q=200; H,W=int(h*q),int(w*q); c=dict(kraft=(182,142,96),tissue=(222,214,198),blot=(96,120,104),folder=(204,176,122),news=(208,200,180))[kind]; a=age(f32(H,W,c),seed,1.2,.8)
    if kind=='kraft':   # the back of an envelope
        m=np.zeros((H,W),np.float32); [cv2.line(m,p,(W//2,int(H*.56)),1.,3,cv2.LINE_AA) for p in ((0,0),(W,0))]; [cv2.line(m,p,(int(W*f),int(H*.50)),1.,2,cv2.LINE_AA) for p,f in (((0,H),.42),((W,H),.58))]; a=a*(1-.38*cv2.GaussianBlur(m,(0,0),1.2))[...,None]; T=np.zeros((H,W),np.float32); cv2.fillPoly(T,[np.array([[0,0],[W,0],[W//2,int(H*.56)]])],1.); a=a*(1+.07*T)[...,None]
    elif kind=='news': P=Print_(H,W); n=3; g=(W-120)//n; [P.column(60+j*g,70,g-26,H-60,words,26,k=j*60) for j in range(n)]; a=fold(P.on(a,(46,42,42),seed),[('y',.5)])
    elif kind=='blot': a=a*(1+.35*np.clip(nz(H,W,240,3,seed+5)-.55,0,1))[...,None]
    elif kind=='tissue': a=fold(a,[('x',.5),('y',.5)])
    return u8(a)
class Hands:   # mixed into the world of a table part
    def sheet_act(s,q):   # which act this paper really gets
        sh=q['sh']; w=acts(s.film).get((s.k,q['i']))
        if w not in PAPS: return None
        a0=min([p['t0'] for p in sh.pens] or [1e9]); t1=min(sh.first-3,q['arr']+16)
        if getattr(sh,'ghost',False) or getattr(sh,'hump',False) or set(sh.prop)&{'frame','bookbody','nails','block'} or a0<sh.first+70 or t1<(60 if not s.out else EXIT_+70): return None
        if w=='turn' and sh.w>8: w='pull'
        q['act']=w; q['act_t']=(t1-(46 if w!='turn' else 40),t1); return w
    def cov(s,pos,yaw,w,h,seed,k=None):
        B=s.B; k=k or ['kraft','news','tissue','folder','blot'][(s.film.seed+s.k*2+seed)%5]; keep=B.g; B.g=Geo(B.M); at=B.sheet(B.tex(cover(k,w,h,seed+s.film.seed%50,s.film.words(s.p['t0'],s.p['t1']).split() or ['...']),.9,.03,bump=.35),w,h,pos,yaw,(.05,.07,.10,.06),.010,seed=seed+3,n=22); d=B.g.pack(); B.g=keep; return d,at
    def still(s,pos,yaw,w,j):   # another photograph of the film, for the pile
        B=s.B; keep=B.g; B.g=Geo(B.M); h=w*PAR; at=B.sheet(B.tex(photo(s.other(j),w,h,AB2,seed=j+9,W=900),.42,.045,bump=.08),w,h,pos,yaw,(.03,.04,.06,.05),.006,seed=j,n=16); d=B.g.pack(); B.g=keep; return d,at
    def other(s,j):   # a moment of another shot than the one that comes
        F=s.film; C=[(p['k'],c) for p in F.parts if p['kind']=='film' for c in p['cuts']]; nx=F.parts[s.k+1]['cuts'][0]['name']; L=[x for x in C if x[1]['name']!=nx] or C; k,c=L[(s.k*3+j*2+F.seed)%len(L)]; return F.pic(k,c['a']+int(.55*c['n']))
    def off(s,j): return np.array(OFF[(s.film.seed+s.k*2+j)%len(OFF)])
    def away(s,d,c,dr,t0,t1,grab,j,spin=.25,lift=.55):   # the arrow takes a sheet at grab and draws it out of the picture
        dr=np.array([dr[0],0,dr[1]],float); dr/=np.linalg.norm(dr); c=np.array(c,float)
        def pose(t): u=np.clip((t-t0)/(t1-t0),0,1); e=u*u*(3-2*u)*.35+u**2.2*.65; return dr*15.*e+[0,lift*np.sin(np.pi*min(1,u*1.2)*.5)+.02,0],spin*e
        def mesh(t):
            if t>=t1: return None
            if t<=t0: return d
            o,a=pose(t); return shifted(d,c,o,a,.02*np.sin(t*.3))
        def tip(t): o,a=pose(max(t,t0)); return rotY(a)@(grab-c)+c+o+[0,.12,0]
        s.moves.append((t0-1e5,t1,mesh)); s.ges.append((t0-32,t1,s.enter(tip,t0,32,s.off(j))))
    def enter(s,f,t0,T,off): return lambda t: (f(t) if t>=t0 else (lambda e: f(t0)+off*(1-e)+[0,.25*np.sin(np.pi*e),0])(eg((t-t0+T)/T)),None,0.)
    def leave(s,p,t1,T,off): return lambda t: (np.asarray(p)+np.asarray(off)*eg((t-t1)/T),None,0.)
    def set_acts(s):   # all gestures of this part, after everything lies in its place
        s.ges=[]; s.moves=[]; s.busy=[]; r=np.random.default_rng(s.film.seed*11+s.k)
        for q in s.sheets:
            if 'act' not in q: continue
            sh=q['sh']; t0,t1=q['act_t']; at=q['at_']; sg=1 if (s.film.seed+q['i']+s.k)%2 else -1; c=at(.5,.5); w=q['act']
            if w=='turn':
                T=Turn(c,q['yaw'],sh.w,sg); e=lambda t,t0=t0,t1=t1: eg((t-t0)/(t1-t0)) if t<t1 else 1.; g=at(.985 if sg>0 else .015,.46)
                q['pose']=e; q['T']=T; f=lambda t,T=T,e=e,g=g: T.go(g,e(t))+[0,.13,0]; s.ges+=[(t0-32,t1,s.enter(f,t0,32,s.off(q['i']))),(t1,t1+40,s.leave(g+[0,.13,0],t1,40,s.off(q['i']+1)))]
            elif w=='pull': d,a2=s.cov((c[0],c[1]+(.035 if not set(sh.prop)&{'clip','seal'} else .21),c[2]),q['yaw']+.03*sg,sh.w*1.04,sh.h*1.04,q['i']+4); s.away(d,c,(sg,.30),t0,t1+10,a2(.42 if sg>0 else .58,.20),q['i'])
            elif w=='slide':
                dr=np.array([sg*1.,0,.22]); q['o']=lambda t,t0=t0,t1=t1,dr=dr: dr*15.*(1-eg((t-t0)/(t1-t0))) if t<t1 else 0*dr; g=at(1.0 if sg>0 else 0.,.42)+[sg*.05,.08,0]; f=lambda t,o=q['o'],g=g: g+o(t)
                s.ges+=[(t0,t1,lambda t,f=f: (f(t),None,0.)),(t1,t1+40,s.leave(g,t1,40,np.array([sg*9.2,2.4,2.4])))]
        s.picture_act(); s.points()
    def picture_act(s):
        D=s.DI
        if D is None: s.pm=None; return
        s.pm=w=acts(s.film).get((s.k,'pic'),'pin'); a,b=s.ta,s.tb; f=D.f; sg=1 if s.host['side']=='r' else -1; D.flip=None
        if w=='pin': return s.ges.append((a,b+92,s.arrow))
        D.mesh(1e6); c=np.array(f[:3]); at=D.at_; off=s.off(3)
        if w=='turn':
            D.ta,D.tb=-9e3,-8e3; T=D.flip=Turn(at(.5,.5),f[4],f[3],-sg); D.back=s.backside(D); e=D.fe=lambda t: eg((t-a-34)/(b-a-34)) if t<b else 1.; g=at(.015 if sg>0 else .985,.44); tip=lambda t: T.go(g,e(t))+[0,.13,0]; s.ges+=[(a+2,b,s.enter(tip,a+34,32,off)),(b,b+44,s.leave(g+[0,.13,0],b,44,s.off(1)))]
        elif w=='pull': D.ta,D.tb=-9e3,-8e3; d,a2=s.cov((c[0],c[1]+.045,c[2]),f[4]-.04*sg,f[3]*1.05,f[3]*PAR*1.08,9,'kraft' if s.k%2==0 else None); s.away(d,c,(sg,.35),a+36,b+16,a2(.36 if sg>0 else .64,.17),4,-.2*sg)
        elif w=='pile':
            D.ta,D.tb=-9e3,-8e3; d1,a1=s.still((c[0]+.10,c[1]+.045,c[2]-.06),f[4]-.10*sg,f[3]*1.02,1); d2,a2=s.still((c[0]-.06,c[1]+.085,c[2]+.05),f[4]+.07*sg,f[3]*1.02,2); m=(a+b)/2+10; s.away(d2,c,(sg,.55),a+14,m+6,a2(.45 if sg>0 else .55,.14),2,.3*sg); s.away(d1,c,(sg*.8,-.6),m+20,b+28,a1(.45 if sg>0 else .55,.80),1,-.3*sg); k=[g for g in s.ges if g[0]==m+20-32]; s.ges=[g for g in s.ges if g not in k]; p0=np.array(a1(.45 if sg>0 else .55,.80))+[0,.15,0]; tip=k[0][2]; s.ges.append((m+6,b+28,lambda t: tip(t) if t>=m+20 else (p0+np.array([sg*6.8,1.9,1.6])*(1-eg((t-m-6)/14.)),None,0.)))
        elif w=='push':   # flat over the table from below, the arrow behind it
            D.a=np.array(f)+[sg*1.6,.03,11.5,0,sg*.20]; D.md=np.array(f)+[sg*.3,.03,4.4,0,sg*.05]; tip=lambda t: (D.mesh(min(t,b)),D.at_(.5-.10*sg,0.)+[0,.10,.05])[1]; e0=tip(b); s.ges+=[(a,b,lambda t: (tip(t),None,0.)),(b,b+44,s.leave(e0,b,44,np.array([sg*2.4,2.4,6.2])))]
        elif w=='tap':   # it comes down alone; the arrow only shows it
            D.tb=b-26; p=at(.5 if s.host.get('inbox') else .62,.06)+[0,.16,0]; s.ges.append((b-52,b+58,s.tapper(p,b-18,off,s.off(1),2)))
    def tapper(s,p,t0,off,off2,n=2,E=40):   # comes, touches n times, goes
        p=np.asarray(p,float); T=n*15.
        def f(t):
            if t<t0: e=eg((t-t0+34)/34.); return p+[0,.42*e,0]+off*(1-e),None,0.
            if t<t0+T: return p+[0,.42*abs(np.cos(np.pi*(t-t0)/15.)),0],None,0.
            e=eg((t-t0-T)/E); return p+[0,.42,0]+off2*e,None,0.
        return f
    def target(s,q):   # what is worth showing at a stop: (a, b on the table, frame)
        sh=q['sh']
        if sh is None:
            m=[(s.F(x[3]),s.W2(x[1],x[2])) for x in aslist(q['spec'].get('marks')) if len(x)>3 and x[3] is not None]
            if not m: return None
            t,p=m[-1]; p=np.array([p[0]+.10,.62,p[1]+.16]); return p,p,t,.45
        if getattr(sh,'ghost',False): return None
        at=lambda x,y: q['at_'](x/sh.W,1-y/sh.H)+[0,.10,0]
        if sh.steps: u,v,t=sh.steps[-1]; p=q['at_'](u,1-.86)+[0,.10,0]; return p,p,t,.4
        B=[b for b in sh.keys.B if -1e8<b[3]<1e8 and b[2].shape[1]<sh.W*.2]
        if B: l=max(B,key=lambda b: b[3]); L=[b for b in B if abs(b[1]-l[1])<4]; y=max(b[1]+b[2].shape[0]*.80 for b in L); return at(min(b[0] for b in L),y),at(max(b[0]+b[2].shape[1] for b in L),y),l[3],.42
        S=[k for k in sh.ink.S if k['t0']>-5e3 and k.get('cal')]
        if S: e=max(k['t1'] for k in S); L=[k for k in S if k['t0']>e-46]; P=np.vstack([k['p'] for k in L]); y=np.percentile(P[:,1],96)+14; return at(P[:,0].min(),y),at(P[:,0].max(),y),e,.42
        return None
    def points(s):
        for q in s.stops:
            w=acts(s.film).get((s.k,q['i'])); w='tap' if q['sh'] is None and w=='along' else w
            if w in PAPS and q.get('act') is None: w=PNTS[(s.k+q['i'])%3]   # this paper cannot be moved: the arrow shows a word instead
            if w not in PNTS or (q['sh'] is not None and q['sh'].pens): continue
            g=s.target(q)
            if g is None: continue
            a,b,t,ry=g; t=max(t+4,q['arr']+16); T=dict(tap=30,along=38,ring=44)[w]; lim=min(q['dep']+(6 if q['sh'] is not None else 60),(min([x[0] for x in s.ges if x[0]>s.ta-9]+[s.ta+40]) if s.DI is not None else s.N))
            if q['sh'] is None: t=g[2]
            E=26 if q is s.host else 40; bad=lambda T: t+T+(26 if q is s.host else 14)>lim or any(x0<t+T+E and t-34<x1 for x0,x1,_ in s.ges) or any(p[0]-62<t+T+30 and t-34<p[1]+30 for p in s.pens)
            if bad(T): w,T='tap',30
            if bad(T): continue
            o1,o2=s.off(q['i']),s.off(q['i']+2)
            if w=='tap': f=s.tapper((a+b)/2 if np.linalg.norm(b-a)<2 else b*.8+a*.2,t,o1,o2,2,E)
            else:
                if w=='along': way=lambda u,a=a,b=b: L3(a,b,u)
                else: c=(a+b)/2-[0,0,ry*.62]; rx=np.linalg.norm(b-a)/2+.42; way=lambda u,c=c,rx=rx,ry=ry: c+[rx*np.sin(np.pi*2*u),.02,(ry+.12)*np.cos(np.pi*2*u)]
                def f(t_,way=way,t=t,T=T,o1=o1,o2=o2,E=E):
                    if t_<t: e=eg((t_-t+34)/34.); return way(0.)+o1*(1-e),None,0.
                    if t_<t+T: return way(eg((t_-t)/T)),None,0.
                    return way(1.)+o2*eg((t_-t-T)/E),None,0.
            q['shown']=w; s.ges.append((t-34,t+T+E,f))
    def gest(s,t):
        for a,b,f in s.ges:
            if a<=t<b: return f(t)
        if s.DI is not None and s.pm=='pin' and t>=s.tb+92: return s.arrow(t)
        return None,None,1.
    def paperdyn(s,t):   # papers and covers on their way
        o=[f(t) for a,b,f in s.moves if a<=t<b]
        for q in s.sheets:
            if 'dm' not in q: continue
            d=q['dm']; o.append(q['T'].mesh(d,q['pose'](t)) if q['act']=='turn' else shifted(d,(0,0,0),q['o'](t)) if t<q['act_t'][1] else d)
        return [x for x in o if x is not None]
    def backside(s,D):   # the back of a photograph: a line down the middle, four lines for an address, the empty place of a stamp
        q=230; w,h=D.f[3],D.f[3]*PAR; H,W=int(h*q),int(w*q); a=age(f32(H,W,(224,212,184)),s.film.seed+3,1.2,.8); m=np.zeros((H,W),np.float32); cv2.line(m,(int(W*.50),int(H*.14)),(int(W*.50),int(H*.86)),.8,3,cv2.LINE_AA); [cv2.line(m,(int(W*.56),int(H*f)),(int(W*.93),int(H*f)),.7,2,cv2.LINE_AA) for f in (.52,.62,.72,.82)]; cv2.rectangle(m,(int(W*.80),int(H*.12)),(int(W*.93),int(H*.36)),.8,2,cv2.LINE_AA); cv2.circle(m,(int(W*.70),int(H*.26)),int(H*.13),.35,2,cv2.LINE_AA); [cv2.line(m,(int(W*(.52+.02*k)),int(H*(.20+.04*k))),(int(W*(.84+.02*k)),int(H*(.17+.04*k))),.28,2,cv2.LINE_AA) for k in range(4)]
        n=(.75+.5*nz(H,W,30,3,9))[...,None]; a=a*(1-m[...,None]*n)+np.array((96,72,58),np.float32)*m[...,None]*n; B=s.B; keep=B.g; B.g=Geo(B.M); tx=B.tex(np.ascontiguousarray(u8(a)[:,::-1]),.9,.03,bump=.25); B.sheet(tx,w*.998,h*.998,(D.f[0],D.f[1]-.022,D.f[2]),D.f[4],(.0,.0,.0,.0),.0,seed=2,n=16); d=B.g.pack(); B.g=keep; o=d[4]==B.M[tx]; d[3],d[4]=d[3][o],d[4][o]; d[1]=-d[1]; return d
    def picmesh(s,t):
        D=s.DI; d=D.mesh(t)
        if getattr(D,'flip',None) is None: return d
        e=D.fe(t); return d if e>=1 else _join(D.flip.mesh(d,e),D.flip.mesh(D.back,e))
_join=lambda *g: __import__('base').join(*g)
EXIT_=90; AB2=.045; PAR=.91*9/16+.09
