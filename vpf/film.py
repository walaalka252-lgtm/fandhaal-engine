"""The film: which part is him, which part is the world, and how one becomes the other. frame(n, picture) is a pure function."""
from .g import *
from . import look,worlds,scenes,caps,words as Wo,pace,media
Box=scenes.Box
IN,OUT_=1.2,1.05
MOVES={'eray','maskax','laba','liis','goob','dad','qof','jid','gudaha','xidhiidh','miisaan'}      # the scenes the slow camera works on
def slots(w,me):
    """where the scene, his window and the subtitles go"""
    S=G.S; k=w.key; bx=lambda *a:Box(*[v*S for v in a])
    if G.TALL:
        H_=G.H/S; f=H_/1920.
        if me=='hoos':
            b={'habeen':(190,1005,700,700),'nal':(110,1010,860,600),'maalin':(165,1000,750,720),'xiddig':(110,1000,860,700),'dun':(0,1035,1080,H_-1035)}.get(k,(72,1005,936,705)); return bx(72,150,936,800),bx(*b),(540*S,(b[1]+b[3]-86 if k!='dun' else 1640)*S,b[2]*(.86 if k!='habeen' else .72)*S,True)
        if me=='kor':
            b={'habeen':(230,150,620,620),'nal':(110,160,860,560),'maalin':(165,150,750,660),'dun':(72,150,936,640)}.get(k,(72,150,936,660)); y=b[1]+b[3]+70; return bx(72,y,936,1420-y),bx(*b),(540*S,1500*S,900*S,False)
        if me=='weyn': b={'habeen':(130,430,820,980),'nal':(110,300,860,1010)}.get(k,(100,300,880,1130)); return bx(72,120,936,150),bx(*b),(540*S,(b[1]+b[3]-92)*S,b[2]*.86*S,True)
        if me=='yar': return bx(72,160,936,880),bx(330,1130,420,420),(540*S,1650*S,880*S,False)
        if me=='dhex': return bx(0,0,1080,H_),bx(305,535,470,770),(540*S,1226*S,430*S,True)
        return bx(72,170,936,1190),None,(540*S,1490*S,900*S,False)
    W_=G.W/S
    if me in('midig','hoos'): w0=540; x=W_-110-w0; b=(x,110,w0,800) if k!='nal' else (x,110,w0,700); return bx(100,104,x-190,770),bx(*b),((100+(x-190)/2)*S,1000*S,(x-190)*S,False)
    if me in('bidix','kor'): w0=540; b=(110,110,w0,800) if k!='nal' else (110,110,w0,700); return bx(730,104,W_-840,770),bx(*b),((730+(W_-840)/2)*S,1000*S,(W_-840)*S,False)
    if me=='weyn': return bx(100,40,W_-200,80),bx(W_/2-560,130,1120,730) if k!='nal' else bx(W_/2-520,130,1040,660),(W_/2*S,1000*S,1200*S,False)
    if me=='yar': return bx(100,96,W_-610,800),bx(W_-460,330,350,350),((100+(W_-610)/2)*S,1000*S,(W_-620)*S,False)
    if me=='dhex': return bx(0,0,W_,1080),bx(W_/2-190,200,380,640),(W_/2*S,790*S,340*S,True)
    return bx(110,96,W_-220,810),None,(W_/2*S,1000*S,1500*S,False)
def drift(A,B):
    """how each point of one picture of him moves to the other: (for A, for B), at half size"""
    a,b=(cv2.cvtColor(cv2.resize(x,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in (A,B)); d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); return tuple(cv2.GaussianBlur(d.calc(x,y,None),(0,0),7) for x,y in ((b,a),(a,b)))
def bend(X,f,k):
    """the picture on its way, k of the drift"""
    h,w=X.shape[:2]; f=cv2.resize(f,(w,h),interpolation=cv2.INTER_LINEAR)*2.*float(k); y,x=np.mgrid[0:h,0:w].astype(np.float32); return cv2.remap(X,x+f[...,0],y+f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
class Part:
    def __init__(s,d,i,F):
        s.t0,s.te=float(d['from']),float(d['to']); s.t1=s.te if d.get('_join') else s.te+OUT_; s.me=d.get('me') or None; bs=d.get('beats') or []; W=F.W; s.beats=[]; T=[]
        for j,b in enumerate(bs):
            a=b.get('at',s.t0 if j==0 else None); a=scenes.Beat({},s.t0,s.t1,W,0).sec(a,s.t0+(s.te-s.t0)*j/len(bs)) if a is not None else s.t0+(s.te-s.t0)*j/len(bs); T.append(max(s.t0+.22,a-(.12 if j else 0)))
        for j,b in enumerate(bs): e=T[j+1]-.02 if j+1<len(bs) else s.te+.06; s.beats.append(scenes.Beat(b,T[j],e,W,F.seed*3+i*5+j*2,j==0,j==len(bs)-1))
        s.R,s.slot,s.cap=slots(F.w,s.me); s.link_in=s.link_out=False
class Film:
    def __init__(s,plan,base='.'):
        s.d=plan; p=lambda x:x if os.path.isabs(x) else os.path.join(base,x); s.video=p(plan['video']); s.i=media.probe(s.video) if not plan.get('faceless') else None; s.faceless=bool(plan.get('faceless')); s.dur=plan['dur']; s.fps=plan.get('fps',30); W_,H_=plan['size']; setup(W_,H_); s.n=int(round(s.dur*s.fps)); s.W=[dict(w) for w in plan['words']]; [w.update(b=p[0]) for w in s.W for p in plan.get('pauses',[]) if w['a']+.12<p[0]<w['b']]; s.seed=int(plan.get('seed',0)); s.kix=s.keyed(plan.get('key',[]))
        s.P=look.Pal(plan['look'],None if plan.get('colours','footage')=='footage' else p(plan['colours']) if os.path.exists(p(plan['colours'])) else plan['colours'],plan.get('mode'),s.seed); s.w=worlds.make(plan['world'],s.P,s.seed,plan.get('type')); s.w.log=None; s.geo(); s.parts=s.link(plan['parts']); s.w.pl=[(w['a'],1.) for i,w in enumerate(s.W) if i in s.kix and i-1 not in s.kix]; e=plan.get('env'); s.w.env=(lambda t:float(np.interp(t*25,np.arange(len(e)),e))) if e else None
        cov=set()
        for q in s.parts:
            for b in q.beats: cov|=s.covered(b)
        s.cov=cov; mc=[14 if any(q.me=='dhex' and q.t0<=w['a']<q.te for q in s.parts) else 24 if G.TALL else 34 for w in s.W]; s.lines=caps.lines(s.W,cov,s.kix,mc) if plan.get('captions',True) else []; y=G.YY/G.H; s.ft=(np.clip((y-.60)/.20,0,1)**1.4*.52 if G.TALL else np.clip((y-.72)/.28,0,1)**1.25*.70)[...,None].astype(np.float32); s.md=[(int(a*s.fps),int(math.ceil(b*s.fps)),None,None) for a,b in plan.get('mend',[])]; s.k0=bgr(s.P.k0 if s.P.mode=='dark' else hx(.10,.015,s.P.h1))
    def keyed(s,ks):
        """where the words and phrases that stand out are said"""
        o=set(); sp=[scenes.norm(w['w']) for w in s.W]
        for k in ks:
            q=[scenes.norm(x) for x in str(k).split()]; q=[x for x in q if x]
            for i in range(len(sp)-len(q)+1):
                if q and all(scenes.same(a,b) for a,b in zip(q,sp[i:i+len(q)])): o|=set(range(i,i+len(q)))
        return o
    def link(s,ps):
        """parts that follow each other without him in between stay in the world; a part that runs to the end stays to the end"""
        ps=[dict(p) for p in ps]; J=[]
        for a,b in zip(ps,ps[1:]):
            j=float(b['from'])-float(a['to'])<1.2; J.append(j)
            if j: a['to']=b['from']; a['_join']=True
        if ps and s.dur-float(ps[-1]['to'])<OUT_+.35: ps[-1]['to']=s.dur+.6; ps[-1]['_join']=True
        o=[Part(q,i,s) for i,q in enumerate(ps)]
        for i,j in enumerate(J):
            if j:
                a,b=o[i],o[i+1]; a.link_out=b.link_in=True; b.prev=a
                if a.beats: a.beats[-1].t1=a.t1-.05; a.beats[-1].out=(a.t1-.07,.5)
                if b.beats: b.beats[0].t0=max(b.t0-.1,b.beats[0].t0-.35)
        if o and o[-1].t1>s.dur: o[-1].link_out='end'
        return o
    def geo(s):
        """how the footage is cut to the frame, round his face"""
        if s.faceless: s.crop=None; return
        w,h=s.i['w'],s.i['h']; z=max(G.W/w,G.H/h); b=s.d.get('face') or [.4,.2,.6,.45]; fx,fy=(b[0]+b[2])/2*w*z,(b[1]+b[3])/2*h*z; sw,sh=int(math.ceil(w*z/2)*2),int(math.ceil(h*z/2)*2); x0,y0=int(clamp(fx-G.W/2,0,sw-G.W)),int(clamp(fy-G.H*(.36 if G.TALL else .40),0,sh-G.H)); s.crop=(sw,sh,x0,y0); s.w.face=(fx-x0,fy-y0,(b[3]-b[1])*h*z)
    def covered(s,b):
        """the words that a scene writes itself"""
        o=set(); tx=[]
        def walk(v,k=''):
            if isinstance(v,dict): [walk(x,y) for y,x in v.items()]
            elif isinstance(v,list): [walk(x,k) for x in v]
            elif isinstance(v,(str,int,float)) and k in('big','small','title','label','text','unit','n','items','stops','from','to','name','value','by'): tx.append(str(v))
        walk({k:v for k,v in b.d.items() if not k.startswith('_')}); ix={id(w):i for i,w in enumerate(s.W)}; L=[ix.get(id(w)) for w in b.W]; sp=[scenes.norm(w['w']) for w in b.W]
        for v in tx:
            j=0
            for q in v.split():
                q=scenes.norm(q)
                for n in range(j,len(sp)):
                    if scenes.same(q,sp[n]) and L[n] is not None: o.add(L[n]); j=n+1; break
        return o
    def full(s,fr,t,al=1.):
        """him, full frame, with only his words"""
        if s.lines: fr=cv2.convertScaleAbs(fr.astype(np.float32)*(1-s.ft)+s.k0*s.ft)
        w=s.w; w.t=t; w.a=bgra(fr); w.s,w.cv=on(w.a); w.L=None; w.open=False; S=G.S; caps.draw(w,s.lines,t,G.W/2,(1490 if G.TALL else 1000)*S,(900 if G.TALL else 1500)*S,(62 if G.TALL else 58)*S,al) if al>.02 else None; w.s.flushAndSubmit(); return w.a[...,:3]
    def part_at(s,t): return next((q for q in s.parts if q.t0<=t<q.t1),None)
    def mend(s,n,fr):
        """a broken moment of the footage: the last good picture melts into the next good one"""
        for i,(a,b,A,B) in enumerate(s.md):
            if a<=n<b:
                if A is None:
                    def g(k): p=s.reader(k,k+1); f=s.read(p).copy(); p.kill(); return f
                    keep=s.last if hasattr(s,'last') else None; A,B=g(max(0,a-1)),g(min(s.n-1,b)); B=(B,)+drift(A,B); s.md[i]=(a,b,A,B); s.last=keep
                k=smooth((n-a+1)/(b-a+1)); return mix8(bend(A,B[1],k),bend(B[0],B[2],1-k),smooth((k-.2)/.6))
        return fr
    def frame(s,n,fr):
        if s.md and fr is not None: fr=s.mend(n,fr)
        t=n/s.fps; q=s.part_at(t); w=s.w
        if q is None: return s.full(fr,t) if not s.faceless else grain(s.scene(s.parts[-1] if s.parts else None,t,None),n)
        ki=1. if q.link_in else clamp((t-q.t0)/IN); ko=0. if q.link_out else clamp((t-(q.t1-OUT_))/OUT_)
        if s.faceless: return grain(s.scene(q,t,None),n)
        if q.slot is not None: k=float(SOFT(ki))*(1-float(SOFT(ko))); f=(1-smooth(k*2.2)) if s.lines else 0.; fr=cv2.convertScaleAbs(fr.astype(np.float32)*(1-s.ft*f)+s.k0*(s.ft*f)) if f>.01 else fr; return s.scene(q,t,fr,k,(1. if not q.link_in else smooth((t-q.t0)/.7))*(1. if q.link_out is not True else 1-smooth((t-(q.t1-.6))/.6)))
        a=grain(s.scene(q,t,None),n)
        if ki<1: return w.cross(s.full(fr,t,1-clamp(ki/.14)).copy(),a,ki,t)
        if ko>0: return w.back(s.full(fr,t,clamp((ko-.86)/.14)).copy(),a,ko,t)
        return a
    def scene(s,q,t,fr,k=1.,wa=1.):
        w=s.w; w.slot=q.slot; bs=[(b,q.R) for b in q.beats if b.t0-.35<=t<=b.t1+b.dur+.02]
        if q.link_in and t<q.t0+.8: bs=[(b,q.prev.R) for b in q.prev.beats if t<=b.t1+b.dur+.02]+bs
        def go():
            for b,R in bs:
                if b.d['scene'] in MOVES: u=clamp((t-b.t0)/max(1.,b.t1-b.t0+b.dur)); m=(b.seed+b.v)%4; S_=G.S; w.camera(*((1+.065*u,0.,-10*S_*u) if m==0 else (1.065-.065*u,0.,8*S_*u) if m==1 else (1+.03*u,34*S_*(u-.5),0.) if m==2 else (1+.03*u,-34*S_*(u-.5),0.)),R.cx,R.cy+R.h*.10)
                else: w.camera()
                scenes.SCENES[b.d['scene']](w,b,t,R)
            w.camera()
        w.start(t); w.stage_=None; w.collect(go) if hasattr(w,'collect') else None; go(); w.front(t); S=G.S; cx,cy,mw,pic=q.cap; al=1.
        if q.slot is not None: b=q.slot; wa>0 and w.window(fr,(b.x,b.y,b.w,b.h),k,wa); al=clamp((k-.55)/.4)*wa
        w.flush()
        if s.lines:
            sz=(58 if G.TALL else 52)*S*(.86 if mw<600*S else 1.)
            caps.draw(w,s.lines,t,cx,cy,mw,sz,al,pic,pic and q.slot is not None)
            if q.slot is not None and k<.45: caps.draw(w,s.lines,t,G.W/2,(1490 if G.TALL else 1000)*S,(900 if G.TALL else 1500)*S,(62 if G.TALL else 58)*S,1-clamp(k/.4))
        return w.done()
    # -- footage in, film out
    def reader(s,n0,n1):
        if s.faceless: return None
        sw,sh,x0,y0=s.crop; t0=max(0,(n0-.3)/s.fps); vf=[]
        if s.i.get('hdr'): vf=['zscale=t=linear:npl=203','format=gbrpf32le','zscale=p=bt709','tonemap=hable:desat=0','zscale=t=bt709:m=bt709:r=tv']
        vf+=['fps=%g'%s.fps,'scale=%d:%d:flags=lanczos'%(sw,sh),'crop=%d:%d:%d:%d'%(G.W,G.H,x0,y0)]; return subprocess.Popen(['ffmpeg','-v','error','-nostdin']+(['-ss','%.4f'%t0] if n0 else [])+['-i',s.video,'-frames:v',str(n1-n0),'-an','-vf',','.join(vf),'-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=G.W*G.H*3)
    def read(s,p):
        b=p.stdout.read(G.W*G.H*3); 
        if len(b)==G.W*G.H*3: s.last=np.frombuffer(b,np.uint8).reshape(G.H,G.W,3)
        return s.last
    def still(s,t):
        n=int(clamp(round(t*s.fps),0,s.n-1)); fr=None
        if not s.faceless: p=s.reader(n,n+1); fr=s.read(p); p.kill()
        return s.frame(n,fr)
import subprocess,multiprocessing
def encode(path,w,h,fps,crf=20): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(w,h),'-r','%g'%fps,'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int','-c:v','libx264','-preset','medium','-crf',str(crf),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','60',path],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
def segment(a):
    """one piece of the film, in its own process; it stops when the program that asked for it is gone"""
    plan,base,n0,n1,out,crf=a; cv2.setNumThreads(1); F=Film(plan,base); p=F.reader(n0,n1); tmp='%s.%d.tmp.mp4'%(out,os.getpid()); e=encode(tmp,G.W,G.H,F.fps,crf); boss=multiprocessing.parent_process()
    for n in range(n0,n1):
        if boss is not None and not boss.is_alive(): e.kill(); p and p.kill(); os.path.exists(tmp) and os.remove(tmp); os._exit(1)
        e.stdin.write(np.ascontiguousarray(F.frame(n,F.read(p) if p else None)[...,:3]).tobytes())
    e.stdin.close(); e.wait(); p and p.kill(); os.replace(tmp,out); return n1-n0
