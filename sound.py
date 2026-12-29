"""The sounds of a film. Every sound belongs to a thing that is seen, lands on the frame on which it happens, and stays under the voice. The voice itself is never touched. No music, no booms.

python3 sound.py list [word …]                         what the kit has (388 recorded and made sounds, CC0) and when each one lands
python3 sound.py mix films/a.json IN.mp4 OUT.mp4       a plan: every ready picture knows its sounds, nothing to write
python3 sound.py mix films/X.py IN.mp4 OUT.mp4         puts films/X_sound.py under the voice of IN.mp4 (the picture is copied)
python3 sound.py sheet films/X.py VIDEO.mp4 out.jpg    the frame of every sound: is it the right thing, at the right moment?

films/X_sound.py:
    def sounds(S,M):                 # S = this, M = the film module (its times), M.F.w('word',near) = when a word is said
        S('wood-touch',2.30,x=300)               a sound of the kit; its point of contact lies on second 2.30; x = where it is on the picture (pixels)
        S('paper-slide',4.1,db=-3,rate=.9)       softer, a little lower and slower
        S.air(1.45,3.6)                          a slow move of the camera or of a large thing: air that swells and sinks with its speed
        S.roll(3.6,4.2,x=(300,700))              something round that rolls
        S.row('data-tick',[5.1,5.3,5.5],db=-6)   the same small sound again and again, never twice exactly alike
        S.bed('sea',10.,16.)                     a place that is heard: sea, wind, rain, fire, crowd of leaves; very low
        S.hit('brass',7.2,size=.3)               a thing the kit does not have: wood, brass, steel, glass, stone, clay; size in metres
        S('cup-tick',7.4)                        a family of recordings (cup-tick-1 … -5): another one every time. Also cup-touch, cup-knock, wood-tick, step-wood|stone|carpet|grass|snow, creak, cloth, page, book-place
        S.shatter(10.95,spread=1.2)              porcelain or glass breaks; back=True: its pieces come together
"""
import sys,os,json,math,subprocess,importlib.util
import numpy as np
from scipy import signal
HERE=os.path.dirname(os.path.abspath(__file__)); KIT=os.path.join(HERE,'assets','sfx'); SR=48000
UNDER=0.                                                # the whole layer of sounds against the levels of the kit (made for a voice at -16 LUFS)
HEAVY=('booms-and-bass','cinematic-hits','logo-stings','celebration','risers-and-fallers')      # not in this style: heavy, or music
TUNES=('notification-success','notification-failure','notification-error','tone-','phone-ring')
_K=None
def kit():
    global _K
    if _K is None:
        _K={}
        for f in ('sounds.json','more.json'):
            if os.path.exists(os.path.join(KIT,f)): _K.update({q['id']:q for q in json.load(open(os.path.join(KIT,f),encoding='utf8'))['sounds']})
    return _K
def find(name):
    k=kit()
    if name in k: return name
    if name+'-1' in k: return name+'-1'
    c=[i for i in k if i.endswith('-'+name)] or [i for i in k if all(p in i.split('-') for p in name.split('-'))]
    if not c: raise SystemExit('no sound %r. python3 sound.py list WORD'%name)
    return min(c,key=len)
def lufs(x):
    """loudness (BS.1770, gated) of float samples (n,2) at 48 kHz"""
    b1,a1=[1.53512485958697,-2.69169618940638,1.19839281085285],[1.,-1.69065929318241,.73248077421585]; b2,a2=[1.,-2.,1.],[1.,-1.99004745483398,.99007225036621]
    y=signal.lfilter(b2,a2,signal.lfilter(b1,a1,x,axis=0),axis=0)**2; n=int(.4*SR); h=n//4; c=np.vstack([np.zeros((1,y.shape[1])),np.cumsum(y,axis=0,dtype=np.float64)]); i=np.arange(0,max(1,len(y)-n),h); p=((c[np.minimum(i+n,len(y))]-c[i])/n).sum(1); L=-.691+10*np.log10(np.maximum(p,1e-12)); k=L>-70
    if not k.any(): return -99.
    r=-.691+10*np.log10(p[k].mean())-10; k&=L>r; return float(-.691+10*np.log10(p[k].mean()))
def db(v): return 10**(v/20.)
def hann(n): return np.hanning(max(3,n))[:n].astype(np.float32)
def bands(x,fc,q=1.1):
    s=signal.butter(2,[max(20.,fc/2**(q/2)),min(SR*.48,fc*2**(q/2))],'band',fs=SR,output='sos'); return signal.sosfilt(s,x,axis=0)
class Sound:
    def __init__(s,dur,voice=-16.,W=1080,seed=0):
        s.dur=dur; s.n=int(dur*SR); s.W=W; s.g=voice+16.+UNDER; s.r=np.random.RandomState(seed+11); s.bus={k:np.zeros((s.n+3*SR,2),np.float32) for k in ('dry','room','hall')}; s.log=[]; s._f={}; s._fam={}; s._last={}; s.place='room'
    # ------------------------------------------------ putting things down
    def _pan(s,x):
        p=0. if x is None else np.clip((np.asarray(x,np.float32)/s.W*2-1)*.62,-.8,.8); a=(p+1)*math.pi/4; return np.stack([np.cos(a),np.sin(a)],-1)*math.sqrt(2)
    def _add(s,y,t,room,gain):
        i=int(round(t*SR)); y=y if y.ndim==2 else np.repeat(y[:,None],2,1); a=max(0,-i); b=min(len(y),s.n+3*SR-i)
        if b>a: s.bus[room or s.place][i+a:i+b]+=(y[a:b]*gain).astype(np.float32)
    def _load(s,name):
        if name not in s._f:
            import soundfile as sf
            x,sr=sf.read(os.path.join(KIT,kit()[name]['file']),dtype='float32',always_2d=True); assert sr==SR; s._f[name]=x
        return s._f[name]
    def _one(s,name):
        """'cup-tick' = one of cup-tick-1 … cup-tick-5, never the same twice in a row"""
        if name in kit() or name+'-1' not in kit(): return name
        q=s._fam.setdefault(name,[])
        if not q: L=[i for i in kit() if i.startswith(name+'-') and i[len(name)+1:].isdigit()]; s.r.shuffle(L); q.extend(L if not s._last.get(name)==L[0] or len(L)<2 else L[1:]+L[:1])
        s._last[name]=q.pop(0); return s._last[name]
    def __call__(s,name,t,db_=0.,x=None,rate=1.,room=None,low=None,heavy=False,cut=None,**k):
        """a sound of the kit whose point of contact lies on second t. db louder or softer; rate .8 = lower and slower; low = takes the brightness away above so many Hz; cut = at most so many seconds, then it fades"""
        db_=k.pop('db',db_); assert not k,k
        if name in s.MADE: return s.MADE[name](s,t,db_,x,rate,cut)
        name=find(s._one(name)); q=kit()[name]
        if not heavy and (q['category'] in HEAVY or name.startswith(TUNES) or name.startswith(('impact-heavy','impact-deep'))): raise SystemExit('%s is too heavy or it is music: sounds here are light and belong to things'%name)
        y=s._load(name)
        if abs(rate-1)>.004: y=signal.resample(y,max(8,int(len(y)/rate)),axis=0).astype(np.float32)
        if low: y=signal.sosfiltfilt(signal.butter(1,low,'low',fs=SR,output='sos'),y,axis=0).astype(np.float32) if len(y)>30 else y
        if cut and len(y)>cut*SR: m=int(cut*SR); y=y[:m].copy(); f=min(m,int(.12*SR)); y[-f:]*=np.linspace(1,0,f,dtype=np.float32)[:,None]**1.5
        p=s._pan(x); y=(y if y.shape[1]==2 else np.repeat(y,2,1))*p; s._add(y,t-q['sync']['at']/rate,room,db(db_+s.g)); s.log.append((t,name,db_,x)); return s
    # sounds that are not recorded but made here; they are called by their name like the others
    MADE={'stone-touch':lambda s,t,db_,x,r,c:s.hit('stone',t,.17/r,db_,x,soft=.75),'stone-slide':lambda s,t,db_,x,r,c:s.roll(t,t+(c or .9),db_,x,size=.35,wood=False),
          'sand-fall':lambda s,t,db_,x,r,c:s.air(t,t+(c or 1.8),db_,x,tone=1.7,peak=.35),'break':lambda s,t,db_,x,r,c:s.shatter(t,db_,x,n=34,spread=.8,low=.8/r)}
    def row(s,name,times,db=0.,x=None,rate=1.,loose=.045,**k):
        """again and again, a little different every time"""
        times=list(times); X=x if isinstance(x,(list,tuple,np.ndarray)) else [x]*len(times)
        for t,xx in zip(times,X): s(name,t+(s.r.rand()-.5)*.012,db=db-1.8*s.r.rand(),x=xx,rate=rate*(1+(s.r.rand()-.5)*2*loose),**k)
        return s
    # ------------------------------------------------ made here
    def noise(s,n): return s.r.randn(n,2).astype(np.float32)
    def _whoosh(s,name):
        """how loud each pitch is at each moment of a whoosh of the kit, smoothed: time runs -1 (begins) .. 0 (fastest) .. 1 (gone)"""
        k='~'+name
        if k not in s._f:
            from scipy.ndimage import gaussian_filter
            x=s._load(name).mean(1); y=kit()[name]['sync']['at']; f,t,Z=signal.stft(x,SR,nperseg=1024,noverlap=768); Q=gaussian_filter(np.abs(Z)**2,(2.2,3.0)); t=t-y; s._f[k]=(np.where(t<0,t/y,t/(len(x)/SR-y)),np.sqrt(Q))
        return s._f[k]
    def air(s,a,b,db_=0.,x=None,like='whoosh-slow-soft',peak=.5,tone=1.,room=None,**k):
        """a move from a to b: its air is loudest and brightest where the move is fastest (peak, a share of the time). x=(from,to): it passes from one side to the other. tone under 1 = darker, over 1 = brighter"""
        db_=k.pop('db',db_); assert not k,k; T_,Q=s._whoosh(find(like)); n=int((b-a)*SR); f,t,Z=signal.stft(s.noise(n+2048).T,SR,nperseg=1024,noverlap=768); u=t/(b-a); m=np.where(u<peak,(u-peak)/peak,(u-peak)/(1-peak)); j=np.arange(len(f))/tone; G=np.stack([np.interp(np.clip(m,-1,1),T_,Q[i]) for i in range(len(f))]); G=np.stack([np.interp(j,np.arange(len(f)),G[:,i],right=0.) for i in range(G.shape[1])],1); G*=np.clip((1-np.abs(m))/.10,0,1)
        c=Z.mean(0,keepdims=True); Z=(Z*.75+c*.75)*G[None]; y=signal.istft(Z,SR,nperseg=1024,noverlap=768)[1].T[:n].astype(np.float32); pk=np.sqrt(np.convolve((y**2).mean(1),np.ones(9600)/9600,'same').max()); y*=db(-27.)/max(1e-9,pk); q=int(.02*SR); y[:q]*=np.linspace(0,1,q)[:,None]; y[-q:]*=np.linspace(1,0,q)[:,None]
        x=x if x is not None else (s.W/2,s.W/2); x=x if isinstance(x,(tuple,list)) else (x,x); U=np.linspace(0,1,len(y),dtype=np.float32); y*=s._pan(x[0]+(x[1]-x[0])*(U*U*(3-2*U))); s._add(y,a,room or 'room',db(db_+s.g)); s.log.append((a+(b-a)*peak,'air %.2f-%.2f'%(a,b),db_,None)); return s
    def roll(s,a,b,db_=0.,x=None,size=.5,wood=True,room=None,**k):
        """something round that rolls: a coin, a ball, a marble on a rail"""
        db_=k.pop('db',db_); assert not k,k; n=int((b-a)*SR); u=np.linspace(0,1,n,dtype=np.float32); w=s.noise(n); m=w.mean(1,keepdims=True); y=sum(bands(m,c*(1.25-.5*size),.35)*g for c,g in ((1650,1.),(2450,.7),(3900,.35)))+(bands(m,430*(1.3-.6*size),.8)*1.5 if wood else 0.); sp=np.interp(u,[0,.12,.85,1],[.35,.8,1.,.9]); ph=np.cumsum(sp)*(11+9*(1-size))/SR*2*math.pi; y=y[:,0]*(1+.42*np.sin(ph)+.22*np.sin(ph*2.7+1))*sp; q=int(.035*SR); y[:q]*=np.linspace(0,1,q); y[-q:]*=np.linspace(1,0,q); pk=np.sqrt(np.convolve(y**2,np.ones(4800)/4800,'same').max()); y=(y*db(-33.)/max(1e-9,pk)).astype(np.float32); x=x if x is not None else (s.W/2,s.W/2); x=x if isinstance(x,(tuple,list)) else (x,x); s._add(y[:,None]*s._pan(x[0]+(x[1]-x[0])*u),a,room,db(db_+s.g)); s.log.append((a,'roll %.2f-%.2f'%(a,b),db_,x[0])); return s
    MAT=dict(wood=([1,2.57,4.95,7.4],[.060,.040,.025,.018],520,.55),brass=([1,1.48,2.09,2.76,3.9,5.4,7.1],[.9,.75,.6,.45,.3,.2,.12],900,.18),steel=([1,2.76,5.4,8.9],[.55,.38,.22,.12],1250,.20),glass=([1,2.32,4.25,6.63,9.4],[.60,.42,.25,.14,.08],1500,.14),stone=([1,1.9,3.1,4.6],[.035,.028,.02,.015],700,.80),clay=([1,1.72,2.9,4.3],[.11,.08,.05,.03],640,.45))
    def hit(s,mat,t,size=.2,db_=0.,x=None,room=None,soft=.5,**k):
        """a thing is touched. size in metres: large = lower and longer. soft 0..1: how soft the touch is"""
        db_=k.pop('db',db_); assert not k,k; R,D,f0,nz=s.MAT[mat]; f=f0*(.2/max(.02,size))**.72; d=(size/.2)**.45; n=int(min(3.,max(D)*d*6+.08)*SR); T=np.arange(n)/SR; y=np.zeros(n)
        for i,(r,q) in enumerate(zip(R,D)):
            if f*r<SR*.45: y+=np.sin(2*math.pi*f*r*(1+.004*(s.r.rand()-.5))*T+s.r.rand()*6.28)*np.exp(-T/(q*d))*(1/(1+i*(.5+1.1*soft)))
        c=s.r.randn(n)*np.exp(-T/.006)*nz*3; c=signal.sosfilt(signal.butter(1,5200-3600*soft,'low',fs=SR,output='sos'),c); at=int((.0006+.0035*soft)*SR); y=(y/max(1e-9,np.abs(y).max())+c*.5); y[:at]*=np.linspace(0,1,at)**.7; pk=np.sqrt((y[:int(.12*SR)]**2).mean()); y=(y*db(-27.)/pk).astype(np.float32); s._add(y[:,None]*s._pan(x),t,room,db(db_+s.g)); s.log.append((t,'%s %.2f m'%(mat,size),db_,x)); return s
    def shatter(s,t,db_=0.,x=None,n=60,spread=1.0,low=1.,slow=1.,what='cup',back=False,room=None,**k):
        """something of porcelain, clay or glass breaks on second t: the crack, then the pieces that spring and tick until they lie still (spread = how long). low under 1 = a larger, thicker thing. slow over 1 = slow motion. back=True: the pieces run together, faster and faster, and close softly on second t"""
        db_=k.pop('db',db_); assert not k,k; x=s.W/2 if x is None else x; L=int((spread*slow*1.5+.9)*SR); y=np.zeros((L,2),np.float32); at=int(.02*SR); q_=1/slow**.45
        def lay(name,u,g,rate,px):
            z=s._load(find(s._one(name))); z=signal.resample(z,max(16,int(len(z)/(rate*low*q_))),axis=0).astype(np.float32); i=at+int(u*SR); z=z[:max(0,L-i)]; y[i:i+len(z)]+=z*s._pan(px)*g
        if not back:
            for u,g,ra in ((0,1.,.80),(.004,.7,1.05),(.011,.5,.92)): lay(what+'-knock',u*slow,g,ra,x)
            for u,g,ra in ((.002,.8,1.05),(.009,.7,1.42),(.021,.55,1.80),(.034,.45,1.22)): lay(what+'-touch',u*slow,g,ra,x+(s.r.rand()-.5)*200)
            for i in range(16): lay(what+'-tick',.075*slow*s.r.rand()**1.3,.25+.4*s.r.rand(),1.25+1.9*s.r.rand(),x+(s.r.rand()-.5)*260)
            m=int(.05*SR); c=s.noise(m)*np.exp(-np.arange(m)/SR/.007)[:,None]; c=signal.sosfilt(signal.butter(2,2600.,'high',fs=SR,output='sos'),c,axis=0).astype(np.float32); y[at:at+m]+=c*.05
        for i in range(n):
            u=spread*slow*s.r.rand()**1.75; far=u/(spread*slow); g=(.22+.78*s.r.rand()**1.6)*math.exp(-1.9*far)*(.75 if back else 1.); ra=(1.1+1.5*s.r.rand()+.5*far); px=x+(s.r.rand()-.5)*(160+900*far); gap=.05+.10*s.r.rand(); nm=what+('-touch' if s.r.rand()<.22 else '-tick')
            for b in range(1+s.r.randint(0,4)):
                lay(nm,u,g,ra,px); u+=gap*slow; gap*=.60; g*=.50; ra*=1.02
        if back: y=y[::-1].copy(); at=L-at; z=s._load(find(s._one(what+'-touch'))); z=signal.resample(z,int(len(z)/(.82*low)),axis=0).astype(np.float32); m=min(len(z),L); y=np.vstack([y,np.zeros((m,2),np.float32)]); y[at:at+m]+=z[:m]*s._pan(x)*.9
        e=np.sqrt(np.convolve((y**2).mean(1),np.ones(5760)/5760,'same').max()); y*=db(-25.)/max(1e-9,e); s._add(y,t-at/SR,room,db(db_+s.g)); s.log.append((t,('joins' if back else 'breaks'),db_,x)); return s
    def pieces(s,hits,db_=0.,what='cup',low=1.,name='pieces',room=None,**k):
        """many small knocks as one sound: hits = [(second, how hard 0..1, size 0..1, x)], for example from Fall.knocks() and homes() of studio/clay.py: the blows that are heard are the blows that are seen"""
        db_=k.pop('db',db_); assert not k,k; hits=[q for q in hits if q[1]>.01]
        if not hits: return s
        t0=min(q[0] for q in hits)-.03; L=int((max(q[0] for q in hits)-t0+.8)*SR); y=np.zeros((L,2),np.float32)
        for t,g,size,x in hits: z=s._load(find(s._one(what+('-touch' if size>.72 else '-tick')))); ra=(2.35-1.25*size)*(1+.10*(s.r.rand()-.5))*low; z=signal.resample(z,max(16,int(len(z)/ra)),axis=0).astype(np.float32); i=int((t-t0-.004/ra)*SR); z=z[:max(0,L-i)]; y[i:i+len(z)]+=z*s._pan(x)*g**.8
        e=np.sqrt(np.convolve((y**2).mean(1),np.ones(5760)/5760,'same').max()); y*=db(-27.)/max(1e-9,e); s._add(y,t0,room,db(db_+s.g)); s.log.append((min(q[0] for q in hits),'%d %s'%(len(hits),name),db_,None)); return s
    def bed(s,kind,a,b,db_=0.,fade=(1.,1.),x=None,room='dry',**k):
        """a place that is heard, far under the voice"""
        db_=k.pop('db',db_); assert not k,k; n=int((b-a)*SR); T=np.arange(n)/SR; w=s.noise(n); low=lambda f,c=1:signal.butter(c,f,'low',fs=SR,output='sos'); slow=lambda f,sd:(lambda q:np.interp(T,np.arange(len(q))/f,q))(np.random.RandomState(sd).rand(int(T[-1]*f)+3))      # wanders between 0 and 1
        if kind=='sea': sw=.35+.65*(.5+.5*np.sin(2*math.pi*T/6.2+.6*np.sin(T/3.1)))**1.5; y=signal.sosfilt(low(420,2),w,axis=0)*(.5+.5*sw)[:,None]*2.4+bands(w,1900,1.8)*(sw**2.2)[:,None]*.32+bands(w[::-1],900,.9)*(slow(1.7,3)**3)[:,None]*.35
        elif kind=='wind': y=sum(bands(w,f,.5)*(slow(.55,i+2)**1.6)[:,None]*g for i,(f,g) in enumerate(((260,1.5),(430,1.2),(690,.7),(1080,.32))))
        elif kind=='rain': y=bands(w,5200,2.2)*.5+bands(w,1500,1.2)*.35; [y.__setitem__(slice(i,i+480),y[i:i+480]+(np.sin(2*math.pi*(1800+2600*s.r.rand())*T[:480])*np.exp(-T[:480]/.0022)*s.r.rand()*1.1)[:,None]*s._pan(s.r.rand()*s.W)) for i in (s.r.rand(int(26*(b-a)))*(n-600)).astype(int) if n>1200]
        elif kind=='fire': y=signal.sosfilt(low(260,1),w,axis=0)*1.4*(.6+.4*slow(3.,5))[:,None]; [y.__setitem__(slice(i,i+960),y[i:i+960]+(s.r.randn(960)*np.exp(-T[:960]/(.0012+.004*s.r.rand()))*s.r.rand()**2*6)[:,None]*s._pan(s.W*(.3+.4*s.r.rand()))) for i in (s.r.rand(int(9*(b-a)))*(n-1000)).astype(int) if n>2000]
        elif kind=='leaves': y=bands(w,3300,2.)*(slow(.8,4)**2)[:,None]*.6+bands(w[::-1],1500,1.4)*(slow(.6,9)**2)[:,None]*.3
        elif kind=='deep': y=signal.sosfilt(low(300,2),w,axis=0)*1.8+bands(w[::-1],430,.7)*(.35+.65*slow(.7,6))[:,None]*.9+bands(w,760,.6)*(slow(1.1,8)**2)[:,None]*.35      # under water
        elif kind=='hall': y=signal.sosfilt(low(330,2),w,axis=0)*1.4+bands(w,700,.8)*.10
        else: raise SystemExit('bed: sea deep wind rain fire leaves hall')
        y=np.asarray(y,np.float32); y*=db(-36.-(lufs(np.tile(y,(max(1,int(2*SR/n)+1),1))) if n<2*SR else lufs(y))); e=np.ones(n,np.float32); p,q=[max(2,min(n//2,int(f*SR))) for f in fade]; e[:p]*=np.sin(np.linspace(0,math.pi/2,p))**2; e[-q:]*=np.cos(np.linspace(0,math.pi/2,q))**2; s._add(y*e[:,None]*(s._pan(x) if x is not None else 1.),a,room,db(db_+s.g)); s.log.append((a,'%s %.1f-%.1f'%(kind,a,b),db_,None)); return s
    # ------------------------------------------------ together
    def _echo(s,x,T60,wet,pre,hi):
        n=int(T60*1.15*SR); r=np.random.RandomState(7); T=np.arange(n)/SR; i=r.randn(n,2)*np.exp(-6.9*T/T60)[:,None]; d=signal.sosfilt(signal.butter(1,hi,'low',fs=SR,output='sos'),i,axis=0); d=signal.sosfilt(signal.butter(1,220,'high',fs=SR,output='sos'),d,axis=0); d/=np.sqrt((d**2).sum(0)); d=np.vstack([np.zeros((int(pre*SR),2)),d]).astype(np.float32); m=x.mean(1,keepdims=True)*.6+x*.4; return x+signal.fftconvolve(m,d,axes=0)[:len(x)].astype(np.float32)*wet
    def layer(s,voice):
        """all sounds, held down where he speaks"""
        y=s.bus['dry']+s._echo(s.bus['room'],.32,.34,.006,5200)+s._echo(s.bus['hall'],1.5,.55,.022,3800); y=signal.sosfilt(signal.butter(2,85.,'high',fs=SR,output='sos'),y,axis=0).astype(np.float32)[:s.n]
        v=voice.mean(1); h=480; e=np.sqrt(np.maximum(1e-12,(v[:len(v)//h*h].reshape(-1,h)**2).mean(1))); L=20*np.log10(e); ref=np.percentile(L,85); a=np.clip((L-(ref-22))/14,0,1); o=np.zeros_like(a); c=0.
        for i in range(len(a)):      # opens slowly, closes quickly, and a little before the word
            q=a[min(len(a)-1,i+4)]; c+=(q-c)*(.35 if q>c else .045); o[i]=c
        k=np.interp(np.arange(s.n),np.arange(len(o))*h+h/2,o).astype(np.float32)[:,None]; mid=signal.sosfiltfilt(signal.butter(1,[900,4600],'band',fs=SR,output='sos'),y,axis=0).astype(np.float32); y=(y-mid)*db(1.)**(-2.5*k)+mid*db(1.)**(-4.5*k)
        av=np.abs(voice); top=max(.89,min(.99,float(np.percentile(av,99.99)))); room=np.maximum(top-av,.05); over=np.abs(y)/np.maximum(room,1e-4); g=np.minimum(1.,1/np.maximum(over.max(1),1e-6))
        if g.min()<1:
            from scipy.ndimage import minimum_filter1d,uniform_filter1d
            y*=uniform_filter1d(minimum_filter1d(g,2400),1200)[:,None]
        q=min(len(y),int(.30*SR)); y[-q:]*=np.linspace(1,0,q,dtype=np.float32)[:,None]**1.5      # nothing rings over the end
        s.k=k; return y
def module(p,name='film_'): m=importlib.util.spec_from_file_location(name,p); q=importlib.util.module_from_spec(m); m.loader.exec_module(q); return q
def soundfile_of(p): return os.path.splitext(p)[0]+'_sound.py'
def voice_of(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-map','0:a:0','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True); return np.frombuffer(r.stdout,np.float32).reshape(-1,2).copy()
def build(film,video):
    sys.path.insert(0,HERE)
    if film.endswith('.json'): from roll import load; from studio import sounds as q; M=load(film)      # a plan: its pictures know their sounds
    else: M=module(film); q=module(soundfile_of(film),'sound_')
    v=voice_of(video); dur=M.N/getattr(M,'FPS',M.F.fps); n=int(dur*SR); v=np.vstack([v,np.zeros((max(0,n-len(v)),2),np.float32)])[:max(n,1)]; S=Sound(dur,lufs(v),M.W); q.sounds(S,M); return S,M,v
def mix(film,video,out):
    import soundfile as sf
    S,M,v=build(film,video); y=S.layer(v); z=v+y; tmp=out+'.wav'; sf.write(tmp,z,SR,subtype='FLOAT'); r=subprocess.run(['ffmpeg','-v','error','-y','-i',video,'-i',tmp,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',out]); os.remove(tmp)
    Lv,Ly=lufs(v),lufs(y); print('%d sounds. voice %.1f LUFS, sounds %.1f LUFS (%.1f under it), highest sample %.2f'%(len(S.log),Lv,Ly,Lv-Ly,np.abs(z).max()))
    n=int(.4*SR); w=[]      # moments at which the sounds come too close to the voice
    for i in range(0,len(v)-n,n//4):
        b=-.691+10*math.log10(max(1e-12,2*float((y[i:i+n]**2).mean())))
        if b>Lv-(9. if S.k[i:i+n].mean()>.5 else 5.): w.append(i/SR)
    if '-v' in sys.argv:
        for t,nm,g,_ in sorted(S.log,key=lambda q:q[0]): i=max(0,int((t-.06)*SR)); q=y[i:i+int(.4*SR)]; print('  %6.2f  %-26s %+3.0f dB  %5.1f under the voice  %s'%(t,nm,g,Lv-(-.691+10*math.log10(max(1e-12,2*float((q**2).mean())))),'he speaks' if S.k[i:i+int(.3*SR)].mean()>.5 else ''))
    print('too loud at: '+' '.join('%.1f'%t for t in w[:20]) if w else 'nothing comes too close to the voice'); T=sorted(t for t,*_ in S.log); d=max((sum(1 for q in T if t<=q<t+1.) for t in T),default=0); print('densest second: %d sounds'%d); u=voice_of(out)[:len(v)]; m=min(len(u),len(v)); q=v[:m]; r_=u[:m]-y[:m]; print('voice in the film = voice of the footage: %.4f'%(float((q*r_).sum())/math.sqrt(float((q*q).sum())*float((r_*r_).sum())+1e-12))); return r.returncode
def sheet(film,video,out):
    import cv2
    S,M,v=build(film,video); c=cv2.VideoCapture(video); o=[]; w=250 if M.H>M.W else 420
    for t,name,g,x in sorted(S.log,key=lambda q:q[0]):
        c.set(0,max(0,t)*1000); ok,f=c.read()
        if not ok: continue
        k=w/f.shape[1]; f=cv2.resize(f,(w,int(f.shape[0]*k)),interpolation=cv2.INTER_AREA)
        if x is not None and not isinstance(x,(tuple,list)): cv2.line(f,(int(x*k),0),(int(x*k),f.shape[0]),(80,220,255),1)
        for a,(col,th) in enumerate((((0,0,0),4),((255,255,255),1))): cv2.putText(f,'%.2f %s'%(t,name[:26]),(4,16),0,.42,col,th,cv2.LINE_AA); cv2.putText(f,'%+.0f dB'%g,(4,32),0,.42,col,th,cv2.LINE_AA)
        o.append(f)
    n=8 if M.H>M.W else 5; o+=[np.zeros_like(o[0])]*((-len(o))%n); cv2.imwrite(out,np.vstack([np.hstack(o[i:i+n]) for i in range(0,len(o),n)]),[1,86]); print('LOOK AT',out,len(S.log),'sounds')
if __name__=='__main__':
    a=sys.argv[1:]
    if not a or a[0]=='list':
        for i,q in kit().items():
            if all(x in i or x in q['description'].lower() or x in q['tags'] for x in a[1:]): print('%-30s %.2f s, lands at %.2f  %s'%(i,q['duration'],q['sync']['at'],q['description']))
    elif a[0]=='mix': sys.exit(mix(*a[1:4]))
    elif a[0]=='sheet': sheet(*a[1:4])
    else: print(__doc__)
