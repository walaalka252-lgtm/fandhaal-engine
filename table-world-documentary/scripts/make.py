#!/usr/bin/env python3
"""make.py - everything that is done with a film project, one command at a time (see SKILL.md)
  setup                          compile the renderer, make the clouds, check the tools
  new DIR                        a new project folder with a film.py and shots.py to fill in
  align VOICE TEXT OUT.srt       no srt? words of the narration + the voice -> an srt with times from the pauses
  pace TEXT OUT.srt              no voice yet? times as if the text were read calmly
  when DIR "words"               at which second the words are spoken (from the srt)
  plan DIR                       read the plan: times, warnings, how fast the camera is
  shots DIR [name ...]           three small pictures of every 3D shot -> work/look_shots_N.jpg (only what was changed is made anew)
  table DIR PART [sec ...]       pictures of a table part at these seconds -> work/look_table_PART.jpg
  render DIR [--minutes 9]       make the frames with all cores; stops in time, call it again until it says READY
  join DIR [--out FILE]          frames + voice -> mp4
  check DIR [FILE]               looks for jumps, frozen pictures and wrong length; contact sheets of the finished film"""
import sys,os,time,json,subprocess,shutil,re,glob
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ENG=os.path.join(ROOT,'engine'); sys.path.insert(0,ENG)
def need():
    miss=[]
    for m,p in (('numpy','numpy'),('cv2','opencv-python-headless'),('PIL','pillow'),('scipy','scipy')):
        try: __import__(m)
        except ImportError: miss.append(p)
    if miss: print('installing',*miss,flush=True); subprocess.run([sys.executable,'-m','pip','install','--quiet','--break-system-packages',*miss],check=True)
    if not shutil.which('ffmpeg'):
        try: import imageio_ffmpeg
        except ImportError: subprocess.run([sys.executable,'-m','pip','install','--quiet','--break-system-packages','imageio-ffmpeg'],check=True)
def ff():
    if shutil.which('ffmpeg'): return 'ffmpeg'
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
def length(f):   # seconds of a sound or film
    r=subprocess.run([ff(),'-hide_banner','-i',f],capture_output=True,text=True).stderr; m=re.search(r'Duration: (\d+):(\d+):([\d.]+)',r); return int(m[1])*3600+int(m[2])*60+float(m[3]) if m else None
def film(d):
    import film as F; p=d if d.endswith('.py') else os.path.join(d,'film.py'); return F.Film(p)
def say(*a): print(*a,flush=True)
def sheet(ims,fn,cols,w=640,q=86):
    import cv2,numpy as np; o=[cv2.resize(i,(w,w*9//16),interpolation=cv2.INTER_AREA) if i.shape[1]!=w else i for i in ims]
    while len(o)%cols: o.append(o[0]*0)
    cv2.imwrite(fn,np.vstack([np.hstack(o[i:i+cols]) for i in range(0,len(o),cols)])[...,::-1],[1,q]); return fn
def tag(im,t): import cv2; im=im.copy(); cv2.rectangle(im,(5,5),(15+int(9.2*len(t)),27),(0,0,0),-1); cv2.putText(im,t,(10,21),0,.50,(255,240,120),1,cv2.LINE_AA); return im
# ---------------------------------------------------------------- commands
def setup(a):
    need(); import paths; t=time.time(); ok=paths.build(); import clouds; [clouds.grid(k) for k in range(len(clouds.KIND))]; v=subprocess.run([ff(),'-version'],capture_output=True,text=True).stdout.split('\n')[0]; say('renderer:','compiled here' if ok else 'ready-made library'); say(v[:60]); say('cores:',os.cpu_count(),'| ready in',round(time.time()-t,1),'s')
def new(a):
    d=a[0]; os.makedirs(d,exist_ok=True)
    for f in ('film.py','shots.py'):
        if not os.path.exists(os.path.join(d,f)): shutil.copyfile(os.path.join(ROOT,'examples','template',f),os.path.join(d,f))
    say('project:',d)
def align(a):   # sentences of the text are laid on the pauses of the voice (the best fit of all sentence ends together)
    import numpy as np; voice,txt,out=a[:3]; T=' '.join(open(txt,encoding='utf-8-sig').read().split()); L=length(voice); best=None
    for db in (-36,-32,-28):   # pauses: the noise limit that gives a sensible number of them
        r=subprocess.run([ff(),'-hide_banner','-i',voice,'-af',f'silencedetect=noise={db}dB:d=0.16','-f','null','-'],capture_output=True,text=True).stderr; S=[max(0.,float(x)) for x in re.findall(r'silence_start: (-?[\d.]+)',r)]; E=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',r)]; sp=[]; t=0.
        for s_,e in zip(S,E+[L]*(len(S)-len(E))): s_>t+.04 and sp.append((t,s_)); t=e
        t<L-.05 and sp.append((t,L)); q=sum(y-x for x,y in sp)/L
        if best is None or abs(q-.84)<abs(best[0]-.84): best=(q,sp)
    sp=best[1]; o,sure,n=lay(T,sp); f=lambda x: '%02d:%02d:%02d,%03d'%(x//3600,x//60%60,x%60,min(999,round(x%1*1000)))
    open(out,'w',encoding='utf-8').write('\n'.join(f'{i+1}\n{f(x)} --> {f(max(y,x+.3))}\n{t}\n' for i,(x,y,t) in enumerate(o))); say(f'{len(o)} lines, voice {L:.1f}s, {len(sp)} stretches of speech; {sure} of {n} sentence ends lie on a pause ->',out); sure<.7*n and say('! few sentences end on a pause: the text and the voice may not be the same; ask before you trust these times')
def lay(T,sp):   # text, stretches of speech [(from,to)] -> [(from,to,words)], sentence ends on a pause, sentences
    import numpy as np; A=np.array([x for x,_ in sp]); B=np.array([y for _,y in sp]); D=np.r_[0,np.cumsum(B-A)]; tot=D[-1]
    def real(u,end=False):   # speech time -> time in the file (end: the end of a stretch, not the beginning of the next)
        k=int(np.clip(np.searchsorted(D,u,'left' if end else 'right')-1,0,len(sp)-1)); return float(A[k]+u-D[k])
    num=lambda m: ' '*{1:5,2:10,3:20,4:30}.get(len(m[0]),8*len(m[0])); wt=lambda w: len(re.sub(r'\d+',num,w))+1
    sen=[x for x in re.split(r'(?<=[.!?…:;])\s+',T) if x.strip()]; W=np.array([sum(wt(w) for w in x.split()) for x in sen],float); v=tot/W.sum(); n=len(sen)
    C=[(0.,9.)]+[(D[k+1],A[k+1]-B[k]) for k in range(len(sp)-1)]+[(u,0.) for u in np.arange(.5,tot-.4,.5)]+[(tot,9.)]; C=sorted(C); U=np.array([c[0] for c in C]); G=np.array([c[1] for c in C]); pen=np.where(G<=0,3.2,1.9*np.clip(.50-G,0,.5)/.5); m=len(C); cost=np.full(m,1e9); cost[0]=0; back=[]
    for i in range(n):   # every sentence end takes a place; length must fit the number of letters, long pauses are liked
        d=U[None,:]-U[:,None]; w=v*W[i]; c=cost[:,None]+((d-w)/(.20*w+.35))**2+np.where(d<=.15,1e9,0); b=c.argmin(0); cost=c.min(0)+pen; back.append(b)
        if i<n-1: cost[-1]=1e9
    k=m-1; ends=[]
    for b in back[::-1]: ends.append(U[k]); k=b[k]
    ends=ends[::-1]; o=[]; u0=0.
    for x,ue in zip(sen,ends):
        w=x.split(); P=[]
        while w:   # long sentences become two or three lines, best after a comma
            if len(w)<=13: k=len(w)
            else: h=len(w)/2 if len(w)<=24 else 11; k=min(range(4,min(len(w)-3,17)),key=lambda q:abs(q-h)-(3 if w[q-1][-1] in ',;-' else 0))
            P.append(w[:k]); w=w[k:]
        s_=sum(wt(q) for p in P for q in p); c=0
        for p in P: a0=u0+(ue-u0)*c/s_; c+=sum(wt(q) for q in p); a1=u0+(ue-u0)*c/s_; o.append((real(a0),real(a1,True),' '.join(p)))
        u0=ue
    return o,sum(1 for e in ends if any(abs(e-q)<1e-6 for q in D)),n
def pace(a):   # no voice yet: times as if somebody read the text calmly
    T=' '.join(open(a[0],encoding='utf-8-sig').read().split()); t=.6; sp=[]
    for x in re.split(r'(?<=[.!?…:;])\s+',T): d=max(1.2,(len(x)+6*len(re.findall(r'\d',x)))/14.5); sp.append((t,t+d)); t+=d+.45
    o,_,_=lay(T,sp); f=lambda x: '%02d:%02d:%02d,%03d'%(x//3600,x//60%60,x%60,min(999,round(x%1*1000))); open(a[1],'w',encoding='utf-8').write('\n'.join(f'{i+1}\n{f(x)} --> {f(y)}\n{q}\n' for i,(x,y,q) in enumerate(o))); say(f'{len(o)} lines, {t:.0f} seconds ->',a[1])
def when(a):
    f=film(a[0]); q=' '.join(a[1:]).lower(); n=0
    for t0,t1,x in f.srt:
        i=x.lower().find(q)
        if i>=0: n+=1; say(f'{t0+(t1-t0)*i/max(1,len(x)):7.2f}s - {t0+(t1-t0)*(i+len(q))/max(1,len(x)):.2f}s   in: {x}')
    n or say('not found; the lines are:') or [say(f'{t0:7.2f} {t1:7.2f}  {x}') for t0,t1,x in f.srt]
def plan(a):
    f=film(a[0]); say(f'"{f.d.get("title")}" {f.end:.1f}s, {f.total} frames, seed {f.seed}'); L=length(f.voice) if f.voice and os.path.exists(f.voice) else None; L and abs(L-f.end)>1.5 and say(f'! the voice is {L:.1f}s long, the film {f.end:.1f}s'); [say('!',x) for x in f.notes]; bad=len(f.notes); any(p['kind']=='film' for p in f.parts) and not f.d.get('skin') and say("note: no skin= in FILM, so the people are white statues; for Somali, African, Arab or Asian people set skin='brown' or 'olive'"); any(p['kind']=='film' for p in f.parts) and not f.d.get('look') and say('note: no look= in FILM: the plain colours are used (film teal seventies bluenight amber dust bw)')
    from table import World; from hands import acts; fe=[]
    for p in f.parts:
        d=p['t1']-p['t0']; say(f"\npart {p['k']+1}  {p['t0']:.1f}-{p['t1']:.1f}s  {p['kind'].upper()}  {d:.1f}s")
        if p['kind']=='film':
            [say(f"   {c['name']:<18}{p['t0']+(c['a']-28)/24:7.1f}s  {c['n']/24:4.1f}s") for c in p['cuts']]; d>34 and say('   ! longer than 34 s: let the camera come out to the table in between'); [say(f"   ! shot {c['name']} is {c['n']/24:.1f}s; 2.4-5 s is good") for c in p['cuts'] if c['n']>24*7.5]; d>16 and len(p['cuts'])<d/5.2 and say(f"   ! only {len(p['cuts'])} shots in {d:.0f} s: show the places from more sides, and single things from near"); continue
        d>25 and say('   ! more than 25 s on the table'); d<9 and say('   ! less than 9 s on the table: too short for a way in and out'); w=World(f,p['k']); v=w.speeds(4); lk=w.look; say(f"   {lk['surface']}, light {lk['light']}, line {lk['line']}"+(f", map {lk['map']}" if w.mp is not None else '')+f"; camera at most {v[:,1].max():.0f} px a frame, {len(w.CLD)} clouds, {time.strftime('%M:%S',time.gmtime(w.t_ready))}")
        for q in w.stops: say(f"   {q['kind']:<10} camera there {(q['arr']+w.P0)/24:6.1f}-{(q['dep']+w.P0)/24:.1f}s, last word {(q['last']+w.P0)/24:.1f}s")
        A=acts(f); names=dict(pull='pulls a sheet away',turn='turns it over',slide='pushes it in',tap='taps',along='runs along the words',ring='goes round it'); L=[f"{q['kind']}: {names[q['act'] if 'act' in q else q['shown']]}" for q in w.stops if 'act' in q or 'shown' in q]+([f'the picture: {w.pm}'] if w.into else []); L and say('   the arrow  '+', '.join(L))
        if w.into: say(f"   picture comes {(w.ta+w.P0)/24:.1f}s, camera dives {(w.DV0+w.P0)/24:.1f}s, film from {p['t1']:.1f}s")
        [say('   !',x) for x in w.warn]; bad+=len(w.warn)
        fe.append(bool(w.pens))
    if fe and (not any(fe) or any(not x and not y for x,y in zip(fe[:-1],fe[1:]))): bad+=1; say('\n! the feather is missing in '+('this film' if not any(fe) else 'two table parts that follow each other')+": let it write (by='pen'), underline or ring something (mark, mark_at)")
    c=procs(); t=sum(((2.0 if f.fast else 3.0)*(p['n']+48)+12*c*len(p['cuts']) if p['kind']=='film' else (2.0 if f.fast else 2.4)*p['n']) for p in f.parts)/60/c; say(f"\nrendering will take about {t:.0f} minutes with {c} processes{' (fast way)' if f.fast else ''}")
    say(f'{bad} warnings' if bad else 'the plan is good')
def hints(s,q):   # what a look at the numbers already tells
    import numpy as np; o=[]; L=[(i.astype(np.float32)@np.array([.30,.59,.11],np.float32)) for i in q]; b=L[1]
    np.percentile(b,97)<62 and o.append('! very dark: more light (s.softbox, a lamp nearer, ev)'); b.mean()>205 and o.append('! very bright: ev lower'); 60<=b.mean()<=205 and (b>248).mean()>.07 and o.append('! burnt-out places: weaker or farther lamps'); b.mean()<60 and (b>248).mean()>.045 and o.append('! a lamp is much too strong for what lies under it (light falls with the square of the distance)'); float(np.abs(L[0]-L[2]).mean())<1.1 and o.append('! almost nothing moves')
    m=set(np.unique(s.st[4]).tolist()) if s.st is not None else set(); [m.update(np.unique(d[4]).tolist()) for d in (f(0) for f in s.moving) if d is not None and d[4] is not None]
    len(m)<8 and s.air_!='void' and not s.puffs and o.append(f'! an empty place ({len(m)} stuffs, good ones have 10-60): walls or land, 10-20 things of the story, something near the camera'); return ' '.join(o)
def shots(a):   # three pictures of every shot; what was not changed since the last time is taken from work/look
    mi=float(a[a.index('--minutes')+1]) if '--minutes' in a else 9.; a=[x for k,x in enumerate(a) if x!='--minutes' and (k==0 or a[k-1]!='--minutes')]; f=film(a[0]); import kit,cv2; g=kit.load(os.path.join(f.dir,'shots.py')); C=[(p,c) for p in f.parts if p['kind']=='film' for c in p['cuts']]; seen=set(); C=[x for x in C if not (x[1]['name'] in seen or seen.add(x[1]['name'])) and (len(a)<2 or x[1]['name'] in a[1:])]; D=os.path.join(f.work,'look'); os.makedirs(D,exist_ok=True); o=[]; t=time.time(); S=sigs(f); late=0
    bad=[x for x in a[1:] if x not in seen]; bad and say('! no such shot in the plan:',*bad)
    for p,c in C:
        n=c['name']; mark=S[f"film|{p['k']}|{c['a']}|{c['n']}"]; F=[os.path.join(D,f'{n}_{j}.png') for j in (1,2,3)]; mf=os.path.join(D,n+'.txt'); old=open(mf).read() if os.path.exists(mf) else ''
        if len(a)<2 and old==mark and all(os.path.exists(x) for x in F): o+=[tag(cv2.imread(x)[...,::-1],f'{n} {j+1}/3') for j,x in enumerate(F)]; continue
        if time.time()-t>mi*60-45: late+=1; continue
        t0=time.time()
        try: s=kit.make(g,n,c['n'],f.look3(p['k']),f.skin(p['k'])); fr=[int(c['n']*u) for u in (.08,.5,.95)]; q=[s.frame(i,960,540,10,os.cpu_count(),key=-1) for i in fr]
        except (Exception,SystemExit) as e:
            import traceback; L=[q for q in traceback.extract_tb(e.__traceback__) if q.filename.endswith('shots.py')]; say(f"! {n}: {type(e).__name__}: {e}"+(f" (shots.py line {L[-1].lineno})" if L else '')); continue
        cv2.imwrite(os.path.join(D,n+'.jpg'),cv2.resize(q[1],(1280,720),interpolation=cv2.INTER_CUBIC)[...,::-1],[1,90]); [cv2.imwrite(x,cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA)[...,::-1]) for x,i in zip(F,q)]; open(mf,'w').write(mark); o+=[tag(cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA),f'{n} {j+1}/3') for j,i in enumerate(q)]; say(n,f"{c['n']/24:.1f}s",'triangles',(len(s.st[3]) if s.st else 0),f'made in {time.time()-t0:.0f}s',hints(s,q)); s=None
    for i in range(0,len(o),12): say(sheet(o[i:i+12],os.path.join(f.work,f'look_shots_{i//12+1}.jpg'),3))
    late and say(f'{late} shots are still to do: call shots again')
def table(a):
    f=film(a[0]); k=int(a[1])-1; from table import World; w=World(f,k); w.setup(); p=f.parts[k]; T=[float(x) for x in a[2:]] or None
    if T is None:
        K=[8,40] if not w.out else [6,40]; [K.extend([int(q['arr'])+12,int(min(q['last']+6,w.N-1))]) for q in w.stops]; K+=[w.ta+45,w.tb+20,w.N-50] if w.into else [w.N-40]; K=sorted({int(np_clip(x,0,w.N-1)) for x in K})
        for x,y in zip(K[:-1],K[1:]): y-x>90 and K.append((x+y)//2)
        T=[(x+w.P0)/24 for x in sorted(set(K))]
    o=[]; [say('!',x) for x in w.warn]
    for t in T: j=int(np_clip(round(t*24)-w.P0,0,w.N-1)); o.append(tag(cv2_small(w.frame(j,N=6,T=os.cpu_count())),f'{(j+w.P0)/24:.1f}s'))
    say(sheet(o,os.path.join(f.work,f'look_table_{k+1}.jpg'),3))
def np_clip(x,a,b): return max(a,min(b,x))
def cv2_small(i): import cv2; return cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA)
# ---- frames: all film parts first (the table shows their pictures), then the table parts
def jobs(f):
    J=[]
    for p in f.parts:
        if p['kind']=='film':
            for c in p['cuts']: J+=[('film',p['k'],c['name'],c['a'],c['n'],i,min(i+8,c['n'])) for i in range(0,c['n'],8)]
    for p in f.parts:
        if p['kind']=='table': J+=[('table',p['k'],'',0,p['n'],i,min(i+8,p['n'])) for i in range(0,p['n'],8)]
    return J
def ffile(f,kind,k,i): return f.file(k,i) if kind=='film' else os.path.join(f.work,f'table{k+1:02d}',f'{i:05d}.jpg')
def left(f,j): kind,k,nm,a0,n,x,y=j; return [i for i in range(x,y) if not os.path.exists(ffile(f,kind,k,a0+i))]
def save(fn,im): import cv2; t=fn[:-4]+f'.{os.getpid()}.t.jpg'; cv2.imwrite(t,im[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,95,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); os.replace(t,fn)
def sigs(f):   # one mark for every shot and every table part: it changes when something in it changes
    import ast,hashlib; from hands import acts; h=lambda *q: hashlib.md5(json.dumps(q,default=str,sort_keys=True).encode()).hexdigest()[:16]; fn=os.path.join(f.dir,'shots.py'); T=ast.parse(open(fn,encoding='utf-8').read()).body if os.path.exists(fn) else []; D={}
    for n in T:
        for q in ([n.name] if hasattr(n,'name') else [t.id for g in getattr(n,'targets',[]) for t in ast.walk(g) if isinstance(t,ast.Name)]): D[q]=n
    def dep(n,seen):   # a shot and the helpers of the file that it uses
        if n in seen or n not in D: return
        seen[n]=ast.dump(D[n]); [dep(q.id,seen) for q in ast.walk(D[n]) if isinstance(q,ast.Name)]
    o={}
    for p in f.parts:
        if p['kind']=='film':
            for c in p['cuts']: e={}; dep(c['name'],e); o[f"film|{p['k']}|{c['a']}|{c['n']}"]=h(c['name'],e,'lux4',f.look3(p['k']),f.skin(p['k']),*(['fast'] if f.fast else []))
    cut=lambda k,j: (lambda c: o[f"film|{k}|{c['a']}|{c['n']}"])(f.parts[k]['cuts'][j]) if 0<=k<len(f.parts) else ''
    for p in f.parts:
        if p['kind']=='table': o[f"table|{p['k']}|0|{p['n']}"]=h({k:v for k,v in p.items() if k not in ('arrange','start')},p.get('arrange'),f.seed,f.samples,f.tag,f.look(p['k']),f.words(p['t0'],p['t1']),sorted((str(k[1]),v) for k,v in acts(f).items() if k[0]==p['k']),cut(p['k']-1,-1),cut(p['k']+1,0))
    return o
def fresh(f,forget=True):   # frames of shots and parts that were changed are made again
    fn=os.path.join(f.cache,'made_from.json'); new=sigs(f); old=json.load(open(fn)) if os.path.exists(fn) else {}; ex=lambda S: {(k.split('|')[0],int(k.split('|')[1]),i):k+v for k,v in S.items() for i in range(int(k.split('|')[2]),int(k.split('|')[2])+int(k.split('|')[3]))}; A,B=ex(old),ex(new); L=[q for q in A if B.get(q)!=A[q] and os.path.exists(ffile(f,q[0],q[1],q[2]))]
    if forget: [os.unlink(ffile(f,*q)) for q in L]; t=fn+f'.{os.getpid()}'; json.dump(new,open(t,'w')); os.replace(t,fn); L and say(f'{len(L)} frames are made again, because the plan or the shots were changed')
    return len(L)
def worker(a):
    d,until=a[0],float(a[1]); f=film(d); lk=os.path.join(f.work,'locks'); os.makedirs(lk,exist_ok=True); g=None; cur=(None,None); J=jobs(f); fl=[j for j in J if j[0]=='film']
    for j in J:
        if time.time()>until: return
        L=left(f,j)
        if not L: continue
        kind,k,nm,a0,n,x,y=j
        if kind=='table':
            while any(left(f,q) for q in fl):   # the other process still makes film pictures
                if time.time()>until: return
                time.sleep(1.5)
        try: os.close(os.open(os.path.join(lk,f'{kind}{k}_{a0+x}'),os.O_CREAT|os.O_EXCL|os.O_WRONLY))
        except FileExistsError: continue
        key=(kind,k,nm,a0)
        if cur[0]!=key:
            if kind=='film': import kit; g=g or kit.load(os.path.join(f.dir,'shots.py')); q=kit.make(g,nm,n,f.look3(k),f.skin(k)); q.fast=f.fast; cur=(key,q)
            else: from table import World; w=World(f,k); w.setup(); cur=(key,w)
            os.makedirs(os.path.dirname(ffile(f,kind,k,0)),exist_ok=True)
        for i in L:
            if time.time()>until: os.unlink(os.path.join(lk,f'{kind}{k}_{a0+x}')); return
            save(ffile(f,kind,k,a0+i),cur[1].frame(i))
def procs():   # as many processes as there are cores and memory (about 1.5 GB each)
    if os.environ.get('TW_PROCS'): return max(1,int(os.environ['TW_PROCS']))
    try: free=int(re.search(r'MemAvailable:\s+(\d+)',open('/proc/meminfo').read())[1])/1e6
    except Exception: free=8.
    n=len(os.sched_getaffinity(0)) if hasattr(os,"sched_getaffinity") else os.cpu_count() or 2; return max(1,min(8,n,int(free/1.7)))
def render(a):
    d=a[0]; mi=float(a[a.index('--minutes')+1]) if '--minutes' in a else 9.; f=film(d); fresh(f); J=jobs(f); tot=sum(j[6]-j[5] for j in J); n0=sum(len(left(f,j)) for j in J); lk=os.path.join(f.work,'locks'); t0=time.time(); until=t0+mi*60-25
    if os.path.isdir(lk): shutil.rmtree(lk)
    if n0==0: say('READY: all',tot,'frames are there'); return
    P=[subprocess.Popen([sys.executable,os.path.abspath(__file__),'worker',d,str(until)],stdout=open(os.path.join(f.work,f'log{i}.txt'),'w'),stderr=subprocess.STDOUT) for i in range(procs())]; [p.wait() for p in P]
    for i,p in enumerate(P):
        if p.returncode: say(f'process {i} failed:',open(os.path.join(f.work,f'log{i}.txt')).read()[-1500:])
    n1=sum(len(left(f,j)) for j in J); dt=time.time()-t0; done=n0-n1; say('READY: all',tot,'frames are there') if n1==0 else say(f'{tot-n1} of {tot} frames done; about {n1*dt/max(1,done)/60:.0f} minutes left: call render again')
def pictures(f):   # every frame of the film in order (RGB)
    import cv2,numpy as np; from base import ID4; E=1280,720; rd=lambda fn: cv2.imread(fn)[...,::-1]; sm=lambda u: (lambda u:u*u*(3-2*u))(min(1.,max(0.,u)))
    for p in f.parts:
        k,n=p['k'],p['n']
        if p['kind']=='table':
            for i in range(n): yield rd(ffile(f,'table',k,i))
            continue
        qd=lambda j,w: (lambda fn: np.float32(json.load(open(fn)).get(w)) if os.path.exists(fn) and json.load(open(fn)).get(w) else ID4)(os.path.join(f.cache,f'quad_{j}.json')); qa,qb=qd(k-1,'in'),qd(k+1,'out')
        for i in range(n):
            im=rd(f.file(k,i+28)); q=qa+(ID4-qa)*sm(i/40.)+(qb-ID4)*sm((i-n+44)/42.)
            if np.abs(q-ID4).max()>.35: im=cv2.warpPerspective(im,cv2.getPerspectiveTransform(ID4,np.float32(q)),E,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            e=min(sm((i+1)/12.) if k==0 else 1.,sm((n-i)/30.) if k==len(f.parts)-1 else 1.); yield im if e>=1 else np.clip(im*e+.5,0,255).astype(np.uint8)
def join(a):
    import cv2,numpy as np; f=film(a[0]); out=a[a.index('--out')+1] if '--out' in a else os.path.join(f.dir,'film.mp4'); m=sum(len(left(f,j)) for j in jobs(f)); 
    if m: raise SystemExit(f'{m} frames are missing: run render again')
    if fresh(f,False): raise SystemExit('film.py or shots.py were changed after the frames were made: run render again')
    K=np.array([[.2126*219/255,.7152*219/255,.0722*219/255],[-.1146*224/255,-.3854*224/255,.5*224/255],[.5*224/255,-.4542*224/255,-.0458*224/255]],np.float32); C=['-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']; v=f.voice and os.path.exists(f.voice); cap=int(min(float(f.d.get('kbit',2600)),max(700,float(f.d.get('mb',95))*8000/(f.total/24)*.94-192))); cmd=[ff(),'-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1280x720','-r','24',*C,'-i','-',*(['-i',f.voice,'-map','0:v','-map','1:a','-af','apad','-c:a','aac','-b:a','192k'] if v else []),'-t',f'{f.total/24:.3f}','-c:v','libx264','-preset','medium','-crf',str(f.d.get('crf',21)),'-maxrate',f'{cap}k','-bufsize',f'{2*cap}k','-pix_fmt','yuv420p',*C,'-movflags','+faststart',out]; p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for im in pictures(f): y=cv2.transform(im.astype(np.float32),K); Y=np.clip(y[...,0]+16.5,16,235).astype(np.uint8); c=np.clip(cv2.resize(y[...,1:],(640,360),interpolation=cv2.INTER_AREA)+128.5,16,240).astype(np.uint8); p.stdin.write(Y.tobytes()); p.stdin.write(c[...,0].tobytes()); p.stdin.write(c[...,1].tobytes())
    p.stdin.close(); r=p.wait(); say('film:' if r==0 else 'ffmpeg failed',out,f'{os.path.getsize(out)/1e6:.1f} MB, {length(out):.1f}s','' if v else '- without voice (no voice file)')
def check(a):
    import cv2,numpy as np; f=film(a[0]); fn=a[1] if len(a)>1 else os.path.join(f.dir,'film.mp4'); c=cv2.VideoCapture(fn); last=None; D=[]; S=[]; n=0; step=max(12,int(round(f.total/48)))
    while True:
        ok,im=c.read()
        if not ok: break
        q=cv2.resize(im,(160,90),interpolation=cv2.INTER_AREA).astype(np.float32); D.append(0. if last is None else float(np.abs(q-last).mean())); last=q
        if n%step==step//2: S.append(tag(cv2_small(im[...,::-1].copy()),f'{n/24:.1f}s'))
        n+=1
    cuts={int(p['f0']+x['a']-28) for p in f.parts if p['kind']=='film' for x in p['cuts'][1:]}; j=[i for i in range(2,n-1) if D[i]>4*max(D[i-1],D[i+1],.4) and min(abs(i-x) for x in cuts|{-99})>1]; fr=[i for i in range(8,n-8) if max(D[i-6:i+7])<.02]; L=length(f.voice) if f.voice and os.path.exists(f.voice) else None; say(f'{n} frames ({n/24:.1f}s), plan {f.total}',f'| voice {L:.1f}s' if L else ''); say('jumps outside the cuts:',[f'{i/24:.2f}s' for i in j][:12] or 'none'); say('frozen:',f'{len(fr)} frames, first at {fr[0]/24:.1f}s' if fr else 'none')
    for i in range(0,len(S),24): say(sheet(S[i:i+24],os.path.join(f.work,f'look_film_{i//24+1}.jpg'),4,480))
if __name__=='__main__':
    a=sys.argv[1:]; C=dict(setup=setup,new=new,align=align,pace=pace,when=when,plan=plan,shots=shots,table=table,render=render,worker=worker,join=join,check=check)
    if not a or a[0] not in C: print(__doc__); sys.exit(0 if not a else 2)
    C[a[0]](a[1:])
