"""From a plan to pictures: the page is opened in Chrome, every frame is one second of its clock, ffmpeg makes the film."""
import os, sys, re, json, gzip, time, math, shutil, hashlib, subprocess, base64
import numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); WEB=os.path.join(ROOT,'web'); sys.path.insert(0,HERE)
import chrome
UIC=['thumbs-up','message-circle','arrow-up','arrow-down','chevron-right','chevron-left','plus','search','file-text','play','sparkles','target','clipboard-list','trending-up','calendar','clock','heart','send','bookmark']      # the small signs on cards that look like screens
ALWAYS=['point','check','x','star','user','bulb','arrow-right','arrow-up','map-pin','flag','quote']
def lib(n):
    global _L
    try: _L
    except NameError: _L={}
    if n not in _L: _L[n]=json.load(gzip.open(os.path.join(ROOT,'assets',n),'rt',encoding='utf8'))
    return _L[n]
def walk(v,f,k=''):
    if isinstance(v,dict): [walk(x,f,q) for q,x in v.items()]
    elif isinstance(v,list): [walk(x,f,k) for x in v]
    elif isinstance(v,str): f(k,v)
def read(p):
    """a plan, its film.json beside it"""
    if not os.path.exists(p): raise SystemExit('There is no '+p)
    try: L=json.load(open(p,encoding='utf8'))
    except json.JSONDecodeError as e: raise SystemExit('%s is not correct JSON: line %d, column %d: %s'%(p,e.lineno,e.colno,e.msg))
    d=os.path.dirname(os.path.abspath(p)); q=os.path.join(d,'film.json')
    if not os.path.exists(q): raise SystemExit('There is no film.json beside the plan: run listen first')
    return json.load(open(q,encoding='utf8')),L,d
def thing(b,size=760):
    """a small picture of a thing made large: clean edge, clear inside"""
    import base64; q=cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_UNCHANGED)
    if q is None or q.ndim<3 or q.shape[2]<4: return 'data:image/webp;base64,'+base64.b64encode(b).decode()
    f=cv2.bilateralFilter(q[...,:3],5,16,3); q=np.dstack([f,q[...,3]]).astype(np.float32); a=q[...,3:]/255; c=q[...,:3]*a; k=size/float(max(q.shape[:2])); wh=(int(q.shape[1]*k),int(q.shape[0]*k)); A=cv2.resize(a,wh,interpolation=cv2.INTER_CUBIC); C=cv2.resize(c,wh,interpolation=cv2.INTER_CUBIC)/np.maximum(A,.02)[...,None]; C=np.clip(C,0,255); C=np.clip(C+.55*(C-cv2.GaussianBlur(C,(0,0),3.2)),0,255); A=np.clip((A-.5)*1.9+.5,0,1)
    ok,o=cv2.imencode('.webp',np.dstack([C,A*255]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86]); return 'data:image/webp;base64,'+base64.b64encode(o.tobytes()).decode()
def data(D,L,d,tag):
    """film + plan + the drawings it names, as a script for the page"""
    ic=lib('icons.json.gz'); ar=lib('art.json.gz'); I={};A={};miss=[]
    def one(k,v):
        if k not in('icon','art','thing','things','by','icons') or not v or v[0]=='<': return
        if k=='icons' and not v.startswith('icon:') and v in ic: I[v]=ic[v][1:]; return
        n=v[5:] if v.startswith('icon:') else v
        if k!='icon' and not v.startswith('icon:') and n in ar: A[n]=ar[n][1]
        elif n in ic: I[n]=ic[n][1:]
        elif n in ar: A[n]=ar[n][1]
        else: miss.append(v)
    walk(L,one); [I.setdefault(n,ic[n][1:]) for n in ALWAYS+UIC if n in ic]
    TH={}                                   # the same things as solid objects, for the looks that show them so
    if A and D.get('machine') in (2,3,4,5):
        import zipfile,base64; z=zipfile.ZipFile(os.path.join(HERE,'..','assets','things.zip')); have=set(z.namelist()); TH={n:thing(z.read(n+'.webp')) for n in A if n+'.webp' in have}
    L=clips(D,json.loads(json.dumps(L)),d); F=dict(D,dir='file://'+d,icons=I,art=A,things=TH)
    if L.get('own') and not os.path.isabs(L['own']): L['own']=os.path.join(d,L['own'])
    p=os.path.join(d,'.%s.js'%tag); open(p,'w',encoding='utf8').write('window.FILM=%s;window.PLAN=%s;'%(json.dumps(F,ensure_ascii=False).replace('</','<\\/'),json.dumps(L,ensure_ascii=False).replace('</','<\\/'))); return p,miss
def clips(D,L,d):
    """pictures and films that the person gave: a name beside the plan or a full path. A film is taken apart once"""
    for s in L.get('scenes') or []:
        for it in (s.get('items') or []) if isinstance(s.get('items'),list) else []:
            if not isinstance(it,dict): continue
            for k in ('img','clip'):
                v=it.get(k)
                if not v: continue
                p=v if os.path.isabs(v) else os.path.join(d,v)
                if not os.path.exists(p): raise SystemExit('There is no file %s (the "%s" of an item: a full path, or a file beside the plan)'%(p,k))
                if k=='img':
                    h=hashlib.sha1((p+str(os.path.getmtime(p))).encode()).hexdigest()[:10]; q=os.path.join(d,'g',h+'.jpg'); os.makedirs(os.path.dirname(q),exist_ok=True)
                    if not os.path.exists(q):
                        from PIL import Image,ImageOps; im=ImageOps.exif_transpose(Image.open(p)); bg=Image.new('RGB',im.size,'#fff'); r=im.convert('RGBA'); bg.paste(r,mask=r.split()[3]); bg.thumbnail((1920,1920)); bg.save(q,quality=92)
                    it['img']='g/%s.jpg'%h; it['ar']=1
                else:
                    h=hashlib.sha1((p+str(os.path.getmtime(p))+str(it.get('from',0))).encode()).hexdigest()[:10]; q=os.path.join(d,'g',h)
                    if not os.path.exists(os.path.join(q,'00001.jpg')):
                        os.makedirs(q,exist_ok=True); r=subprocess.run(['ffmpeg','-v','error','-y','-ss',str(float(it.get('from',0) or 0)),'-t','9','-i',p,'-an','-vf',"fps=30,scale='min(1280,iw)':-2",'-q:v','3',os.path.join(q,'%05d.jpg')],stderr=subprocess.PIPE,text=True)
                        if not os.path.exists(os.path.join(q,'00001.jpg')): raise SystemExit('The film %s cannot be read: %s'%(p,r.stderr[-200:]))
                    it['clip']='g/'+h; it['nf']=len(os.listdir(q))
    return L
def find_art(words,n=14):
    """names of drawings for a word"""
    o=[]
    for f,pre in (('art.json.gz',''),('icons.json.gz','icon:')):
        L=lib(f)
        for k,v in L.items():
            t=(k.replace('-',' ')+' '+v[0]).lower().split(); s=0
            for w in words:
                w=w.lower(); s+=6 if w in k.split('-') else 3 if w in t else 1 if any(x.startswith(w) for x in t) and len(w)>3 else 0
            if s: o.append((s-(.4 if pre else 0)-len(k)*.01,pre+k))
    return [k for _,k in sorted(o,reverse=True)[:n]]
def gl(D,L): return False      # nothing needs three dimensions of the browser: the globe and the solid things are drawn flat
class Film:
    def __init__(s,plan,quiet=False):
        s.D,s.L,s.d=read(plan); s.plan=plan; s.tag=re.sub(r'\W','_',os.path.splitext(os.path.basename(plan))[0]); s.js,miss=data(s.D,s.L,s.d,s.tag); s.miss='NO DRAWING of this name: '+', '.join(sorted(set(miss)))+'  (python3 run.py art WORD finds names; or draw it yourself as <svg>…</svg>)' if miss else ''
        if miss and not quiet: print(s.miss)
        s.P=None
    def open(s):
        s.P=chrome.Page('file://'+os.path.join(WEB,'film.html')+'?d='+s.js,s.D['W'],s.D['H'],gl=gl(s.D,s.L)); s.info=json.loads(s.P.eval('ready.then(r=>JSON.stringify(r))')); return s
    def needs(s):
        q=json.loads(s.P.eval('JSON.stringify(needs())')); nf=s.D['nf']; I=lambda t:min(nf,max(1,int(round(t*30))+1)); f=set();c=set()
        for a,b in q['f']: f|=set(range(I(a),I(b)+1))
        for a,b in q['c']: c|=set(range(I(a),I(b)+1))
        f|={I(t) for t in q['z']}; c|={I(t) for t in q['y']}; return f,c
    def at(s,t): s.P.eval('seek(%f)'%t); return s.P.shot(95)
    def best(s):
        """for every scene the second at which everything stands"""
        return json.loads(s.P.eval('JSON.stringify(SC.map(s=>{const e=Math.max(s.t0+.2,(s.next?s.next.t0-s.next.td*.6-(window.BASE?.5:0):DUR)-.14);return s.good?Math.max(s.t0+.2,Math.min(e,s.good)):e}))'))
    def frames_at(s,T):
        """the footage frames that only these seconds need"""
        q=json.loads(s.P.eval('''JSON.stringify((L=>{const f=[],c=[];for(const t of L)for(const[s]of on(t))for(const m of s.mes)if(!m.clip)(m.cut?c:f).push(FN(m.at(t)));return[f,c]})(%s))'''%json.dumps(list(T)))); return set(q[0]),set(q[1])
    def close(s):
        if s.P: s.P.close(); s.P=None
def take(D,d,f,c,budget=0,log=print):
    """the frames of the footage as JPEG, the cut-out person as WebP. Only what is missing. True when all is there"""
    if D.get('faceless') and not D.get('sw'): return True
    import listen; from PIL import Image
    for q in 'fc': os.makedirs(os.path.join(d,q),exist_ok=True)
    F=lambda n:os.path.join(d,'f','%05d.jpg'%n); C=lambda n:os.path.join(d,'c','%05d.webp'%n); f={n for n in f if not os.path.exists(F(n))}; c={n for n in c if not os.path.exists(C(n))}; al=sorted(f|c)
    if not al: return True
    t0=time.time(); w,h=D['sw'],D['sh']; I=dict(hdr=D.get('hdr')); M=None
    if c or D.get('wide') or D.get('lit'): import matte
    if c and D.get('face'): D['_still']=matte.still_room(D,d)
    if c: M=matte.Matte(D)
    lit=matte.light_of(D) if (D.get('wide') and f) or D.get('lit') else None
    def put(n,a,al=None):
        if al is None and n in c: al=M.alpha(a,n)      # his outline is found once for the light and for the cut-out
        look=lit(a,n,al) if lit and (n in f or D.get('lit')) else a
        if n in f: cv2.imwrite(F(n),cv2.cvtColor(look,cv2.COLOR_RGB2BGR),[1,92 if D['nf']<4500 else 86])
        if n in c: q=M.cut(a,n,look if D.get('lit') else None,al); Image.fromarray(q).save(C(n)+'.tmp','WEBP',quality=88,method=0); os.replace(C(n)+'.tmp',C(n))
    def pull(ss,n):
        r=subprocess.run(['ffmpeg','-v','error','-ss','%.4f'%max(0,ss),'-i',D.get('src') or D['video'],'-an','-vf',listen.vf(I,w,h,30),'-frames:v',str(n),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE).stdout; return np.frombuffer(r,np.uint8)[:len(r)//(w*h*3)*(w*h*3)].reshape(-1,h,w,3)
    if len(al)<=70:
        for n in al:
            a=pull((n-1)/30.,1)
            if not len(a): a=pull(max(0,(n-1)/30.-.5),30)[-1:]
            if len(a): put(n,a[0])
        return True
    p=subprocess.Popen(['ffmpeg','-v','error','-i',D.get('src') or D['video'],'-an','-vf',listen.vf(I,w,h,30),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=w*h*3*2); S=set(al); n=0; k=0; last=None; end=max(al); done=True; old=None; wait=None; nb=0
    # every second outline is taken from the two beside it, when little moved: it saves a third of the time
    while n<end:
        b=p.stdout.read(w*h*3); n+=1
        if len(b)<w*h*3:
            if last is None: break
            if wait: put(*wait); wait=None
            a=last
            for m in range(n,end+1): m in S and put(m,a)
            break
        a=np.frombuffer(b,np.uint8).reshape(h,w,3); last=a
        if n in S:
            k+=1
            if n in c and wait is None and old and old[0]==n-1 and n+1 in c and n+1 in S: wait=(n,a); continue
            m=M.alpha(a,n) if n in c else None
            if wait: q=matte.between(old[1],wait[1],(a,m)) if m is not None else None; nb+=q is not None; put(wait[0],wait[1],q); wait=None
            put(n,a,m); old=(n,(a,m)) if m is not None else None
            if budget and time.time()-t0>budget and k<len(al): done=False; break
        elif wait: put(*wait); wait=None
    if wait: put(*wait)
    p.stdout.close(); p.kill(); p.wait(); log('footage: %d of %d frames%s, %.0f s'%(k,len(al),' (%d cut out, %d of them between two others)'%(len(c),nb) if c else '',time.time()-t0)); return done
def sheet(ims,out,cols,labels=None,w=None,gap=14,bg=(24,24,26)):
    """pictures in rows"""
    a=[cv2.imdecode(np.frombuffer(i,np.uint8),1) if isinstance(i,(bytes,bytearray)) else i for i in ims]; w=w or a[0].shape[1]; h=int(a[0].shape[0]*w/a[0].shape[1]); lh=34 if labels else 0; rows=math.ceil(len(a)/cols); o=np.full((rows*(h+lh+gap)+gap,cols*(w+gap)+gap,3),bg,np.uint8)
    for i,q in enumerate(a):
        y=gap+(i//cols)*(h+lh+gap); x=gap+(i%cols)*(w+gap); o[y+lh:y+lh+h,x:x+w]=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA)
        if labels: cv2.putText(o,labels[i],(x+4,y+24),cv2.FONT_HERSHEY_SIMPLEX,.62,(235,235,235),1,cv2.LINE_AA)
    cv2.imwrite(out,o,[1,88]); return out
def stills(plan,T,out,cols=None,w=None):
    """chosen seconds on one sheet; without seconds one per scene, where everything stands"""
    s=Film(plan).open()
    try:
        T=T or s.best(); f,c=s.frames_at(T); y=s.needs(); q=json.loads(s.P.eval('JSON.stringify(needs())')); I=lambda t:min(s.D['nf'],max(1,int(round(t*30))+1)); f|={I(t) for t in q['z']}; c|={I(t) for t in q['y']}; take(s.D,s.d,f,c,log=lambda *a:0); a=[]; bad=[]
        for t in T: a.append(s.at(t)); bad+=json.loads(s.P.eval('JSON.stringify(audit())'))
        tall=s.D['H']>s.D['W']; cols=cols or min(len(a),6 if tall else 3); sc=s.info['scenes']; name=lambda t:next(('%d %s'%(i+1,x[0]) for i,x in reversed(list(enumerate(sc))) if x[1]<=t+.001),'')
        sheet(a,out,cols,['%s  %.1fs'%(name(t),t) for t in T],w or (330 if tall else 620)); return s,T,bad
    finally: s.close()
def strip(plan,a,b,step,out,w=None):
    """the film from second a to second b, a small picture every step: how it moves"""
    T=[]; t=a
    while t<b-1e-6: T.append(round(t,3)); t+=step
    s=Film(plan).open()
    try:
        f,c=s.frames_at(T); q=json.loads(s.P.eval('JSON.stringify(needs())')); I=lambda t:min(s.D['nf'],max(1,int(round(t*30))+1)); f|={I(t) for t in q['z']}; c|={I(t) for t in q['y']}; take(s.D,s.d,f,c,log=lambda *a:0); tall=s.D['H']>s.D['W']; sheet([s.at(t) for t in T],out,10 if tall else 6,['%.2f'%t for t in T],w or (200 if tall else 340),gap=6)
    finally: s.close()
    return out
# ---------------------------------------------------------------- the film
CH=90      # frames in a piece
def rate(D): return int(D.get('rate') or 30)
def key(s): return hashlib.sha1((open(s.js,encoding='utf8').read()+''.join(str(os.path.getmtime(os.path.join(WEB,f))) for f in sorted(os.listdir(WEB)) if f.endswith(('.js','.css','.html')))).encode()).hexdigest()[:10]
PARENT=None
def gone(): return PARENT is not None and os.getppid()!=PARENT
def piece(s,k,n0,n1,tmp,scale=1.,crf=17):
    p=os.path.join(tmp,'%04d.mp4'%k); part=p+'.%d.part.mp4'%os.getpid(); vf='scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p'
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(rate(s.D)),'-c:v','mjpeg','-i','-','-vf',vf,'-c:v','libx264','-preset','veryfast','-crf',str(crf),'-profile:v','high','-g',str(2*rate(s.D)),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','30000',part],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    clip=None if scale==1 else (0,0,s.D['W'],s.D['H'],scale)
    for n in range(n0,n1):
        s.P.eval('seek(%.5f)'%(n/float(rate(s.D)))); e.stdin.write(s.P.shot(95 if scale==1 else 85,clip=clip))
        if n%10==0 and gone():      # the command that wanted this film was stopped: do not go on behind its back
            e.kill(); e.wait(); os.path.exists(part) and os.remove(part); raise SystemExit(3)
    e.stdin.close(); r=e.stderr.read().decode()
    if e.wait(): raise RuntimeError('ffmpeg: '+r[-400:])
    os.replace(part,p)
def room_for(g):
    """how many browsers draw at the same time: as many as there are processors (one more for flat pictures), and never more than the memory holds"""
    n=os.cpu_count() or 2
    try: n=len(os.sched_getaffinity(0))
    except Exception: pass
    try: m=int(re.search(r'MemAvailable:\s+(\d+)',open('/proc/meminfo').read())[1])/1e6
    except Exception: m=4.
    return max(1,min(4,n if g else n+1,int(m/(1.1 if g else .7))))
def worker(plan,tmp,todo,t_end,scale,who,jobs):
    global PARENT; PARENT=os.getppid(); s=Film(plan,quiet=True).open()
    try:
        for i,(k,a,b) in enumerate(todo):
            if i%jobs!=who: continue
            if time.time()>t_end: break
            piece(s,k,a,b,tmp,scale)
        if s.P.log: print('page: '+' | '.join(str(x) for x in s.P.log[:3])[:400])
    finally: s.close()
def film(plan,out,budget=0,jobs=0,scale=1.,sound=False,a=0.,b=None,log=print):
    """the finished film. With a budget it stops after so many seconds and goes on the next time"""
    t0=time.time(); s=Film(plan).open(); D=s.D
    try: f,c=s.needs(); info=s.info
    finally: s.close()
    N0=int(round(a*30)); N1=D['nf'] if b is None else min(D['nf'],int(round(b*30)))
    if a or b is not None: lo,hi=N0-25,N1+25; I={min(D['nf'],max(1,int(round(t*30))+1)) for t in D.get('stills',[])}; f={n for n in f if lo<=n<=hi or n in I}; c={n for n in c if lo<=n<=hi or n in I}
    if not take(D,s.d,f,c,budget*.9 if budget else 0,log): log('RESUME: run the same command again'); return False
    tmp=os.path.join(s.d,'.%s-%s-%g'%(s.tag,key(s),scale)); [shutil.rmtree(os.path.join(s.d,x),ignore_errors=True) for x in os.listdir(s.d) if x.startswith('.%s-'%s.tag) and os.path.isdir(os.path.join(s.d,x)) and os.path.join(s.d,x)!=tmp]; os.makedirs(tmp,exist_ok=True)
    q=rate(D)//30; nq=D['nf']*q; P=[(k,k*CH,min((k+1)*CH,nq)) for k in range(math.ceil(nq/CH))]; P=[p for p in P if p[2]>N0*q and p[1]<N1*q]; todo=[p for p in P if not os.path.exists(os.path.join(tmp,'%04d.mp4'%p[0]))]
    if todo:
        g=gl(D,s.L); jobs=jobs or room_for(g); jobs=min(jobs,len(todo)); t_end=t0+budget if budget else 1e18; code='import sys;sys.path.insert(0,%r);import render,json;render.worker(*json.loads(sys.argv[1]))'%HERE
        R=[subprocess.Popen([sys.executable,'-c',code,json.dumps([plan,tmp,todo,t_end,scale,i,jobs])],stderr=subprocess.PIPE,text=True) for i in range(jobs)]; err=[r.communicate()[1] for r in R]
        if any(r.returncode for r in R): raise SystemExit('drawing failed: '+'\n'.join(e[-1500:] for e in err if e))
    left=[p for p in P if not os.path.exists(os.path.join(tmp,'%04d.mp4'%p[0]))]; done=len(P)-len(left)
    if left: log('RESUME: %d of %d pieces are drawn (%.0f s). Run the same command again'%(done,len(P),time.time()-t0)); return False
    l=os.path.join(tmp,'l.txt'); open(l,'w').write(''.join("file '%04d.mp4'\n"%p[0] for p in P)); off=P[0][1]/(30.*q); L=(P[-1][2]-P[0][1])/(30.*q)
    wav=None
    if sound: import sound as Sn; wav=Sn.mix(D,info['sounds'],os.path.join(tmp,'mix.wav'),log)
    A=['-i',wav] if wav else ['-i',D['video']]; r=subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',l]+(['-ss','%.4f'%off] if off else [])+A+['-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-t','%.4f'%L,'-movflags','+faststart',out],stderr=subprocess.PIPE,text=True)
    if r.returncode: raise SystemExit('ffmpeg: '+r.stderr[-500:])
    log('DONE: %s  %.1f s, %.1f MB, drawn in %.0f s'%(out,L,os.path.getsize(out)/1e6,time.time()-t0)); return True
