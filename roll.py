"""python3 roll.py FILM.py OUT.mp4 [--budget seconds] [--jobs n]: draws a film piece by piece. Run it again to go on where it stopped"""
import sys,os,time,json,hashlib,subprocess,importlib.util
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
def load(p):
    if p.endswith('.json'):      # a small plan with ready pictures
        import types; from studio.plan import film,Bad
        try: F=film(p)
        except Bad as e: raise SystemExit('CHANGE THE PLAN  '+str(e))
        return types.SimpleNamespace(F=F,frame=F.frame,N=F.N,W=F.W,H=F.H,SRC=F.SRC,FPS=F.fps,w=F.w)
    m=importlib.util.spec_from_file_location('film_',p); q=importlib.util.module_from_spec(m); m.loader.exec_module(q); return q
STEP=int(os.environ.get('HAL_STEP','1'))      # 2: a quick draft with every second picture
def pipe(F,out,crf): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%(F.W,F.H),'-r','%g'%(getattr(F,'FPS',30)/STEP),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int','-c:v','libx264','-preset','veryfast','-crf',str(crf),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','60',out],stdin=subprocess.PIPE)
def piece(p,n0,n1,out):
    """the pictures, still without subtitles, almost without loss; beside them where the subtitles of each frame stand"""
    import cv2,numpy as np; cv2.setNumThreads(1); F=load(p); tmp='%s.%d.tmp.mp4'%(out,os.getpid()); boss=os.getppid(); e=pipe(F,tmp,10); G=getattr(F,'F',None); L=[]
    if G is not None: G.bare=True
    for n in range(n0,n1,STEP):
        if os.getppid()!=boss: e.kill(); os.path.exists(tmp) and os.remove(tmp); os._exit(1)      # the one who asked is gone
        e.stdin.write(cv2.cvtColor(np.ascontiguousarray(F.frame(n)),cv2.COLOR_BGR2RGB).tobytes()); L.append(getattr(G,'at_',None))
    e.stdin.close(); e.wait(); json.dump(L,open(out+'.json','w')); os.replace(tmp,out)
def words(p,n0,n1,src,out):
    """the subtitles go on the finished pictures: a matter of seconds, so a word can be changed at any time"""
    import cv2,numpy as np; cv2.setNumThreads(1); F=load(p); G=F.F; tmp='%s.%d.tmp.mp4'%(out,os.getpid()); L=json.load(open(src+'.json')); e=pipe(F,tmp,CRF); d=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE); k=F.W*F.H*3
    for n in range(n0,n1,STEP):
        b=d.stdout.read(k)
        if len(b)<k: e.kill(); raise SystemExit('piece %s is too short'%src)
        im=np.frombuffer(b,np.uint8).reshape(F.H,F.W,3); im=G.written(im,n,*L[(n-n0)//STEP]) if L[(n-n0)//STEP] else im; e.stdin.write(cv2.cvtColor(np.ascontiguousarray(im),cv2.COLOR_BGR2RGB).tobytes())
    e.stdin.close(); e.wait(); os.replace(tmp,out)
CRF=21 if float(os.environ.get('E1_SIZE','1'))<1 else 17      # --quick: also a smaller file, easy to send to a phone
def _voice(F):
    """the voice is copied as it is; only a sound that an mp4 cannot hold (wav, ogg, mp3 of a phone) becomes AAC"""
    c=subprocess.run(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=codec_name','-of','csv=p=0',F.SRC],stdout=subprocess.PIPE,text=True).stdout.strip().split('\n')[0]; return ['-c:a','copy'] if c in('aac','') else ['-c:a','aac','-b:a','256k','-ar','48000']
def two(t):
    """a film file = its pictures and its subtitles: only what belongs to the pictures makes them be drawn again"""
    if t.lstrip().startswith('{'): q=json.loads(t); k=q.pop('keys',None); return json.dumps(q,sort_keys=True),json.dumps(k)
    import re; o=[]; w=[]; i=0; L=t.split('\n')
    while i<len(L):
        if re.match(r'\s*F\.say\(',L[i]):
            d=0
            while True:
                w.append(L[i]); d+=L[i].count('(')-L[i].count(')'); i+=1
                if d<=0 or i>=len(L): break
            continue
        (w if re.match(r'\s*(_capt=|F\.capt=)',L[i]) else o).append(L[i]); i+=1
    return '\n'.join(o),'\n'.join(w)
def _few(a):
    import cv2; cv2.setNumThreads(1); p,L,w=a; F=load(p); F.F.rs=.5; o=[]
    for n in L: f=cv2.resize(F.frame(n),(w,int(w*F.H/F.W)),interpolation=cv2.INTER_AREA); cv2.putText(f,'%.2f'%(n/F.F.fps),(4,14),0,.42,(0,0,0),3); cv2.putText(f,'%.2f'%(n/F.F.fps),(4,14),0,.42,(255,255,255),1); o.append(f)
    return o
def strip(p,out,a,b,step):
    """how it moves: small pictures one after another"""
    import cv2,numpy as np; from multiprocessing import get_context; F=load(p); L=[int(round(t*F.F.fps)) for t in np.arange(a,b,step)]; L=[n for n in L if n<F.N]; w=200 if F.H>F.W else 340; j=min(2,os.cpu_count() or 1); h=(len(L)+j-1)//j
    with get_context('spawn').Pool(j) as P: o=sum(P.map(_few,[(p,L[i*h:(i+1)*h],w) for i in range(j) if L[i*h:(i+1)*h]]),[])
    c=10 if F.H>F.W else 6; o+=[np.zeros_like(o[0])]*((-len(o))%c); cv2.imwrite(out,np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)]),[1,86]); print('LOOK AT',out); return 0
def free():
    try: return next(int(l.split()[1])/1e6 for l in open('/proc/meminfo') if l.startswith('MemAvailable'))
    except Exception: return 8.
def main():
    a=sys.argv
    if "--quick" in a: a.remove("--quick"); os.environ["E1_SIZE"]=".75"
    opt=lambda k,d:float(a[a.index(k)+1]) if k in a else d; p,out=a[1:3]; bud,jobs=opt('--budget',0),int(opt('--jobs',os.cpu_count() or 1)); F=load(p); N=F.N; wd=os.path.splitext(out)[0]+'.work'; os.makedirs(wd,exist_ok=True); st=90
    pic,say=two(open(p,encoding='utf8').read()); h=hashlib.sha1(pic.encode()+os.environ.get('E1_SIZE','1').encode()+b''.join(open(os.path.join(HERE,'studio',x),'rb').read() for x in sorted(os.listdir(os.path.join(HERE,'studio'))) if x.endswith(('.py','.c')))).hexdigest()[:8]; J=[(n,min(N,n+st),os.path.join(wd,'%s-%05d.mp4'%(h,n))) for n in range(0,N,st)]; q=[j for j in J if not os.path.exists(j[2])]; t0=time.time(); print('%s: %d of %d pieces'%(h,len(q),len(J)),flush=True); R=[]; bad={}; d=0; tot=len(q); last=0
    while q or R:
        while q and len(R)<jobs and not(bud and time.time()-t0>bud) and (not R or (free()>2.4 and time.time()-last>4)): j=q.pop(0); R.append((j,time.time(),subprocess.Popen([sys.executable,os.path.abspath(__file__),'--piece',p,str(j[0]),str(j[1]),j[2]]))); last=time.time()
        for r in R[:]:
            c=r[2].poll()
            if c is None: continue
            R.remove(r)
            if os.path.exists(r[0][2]): d+=1; print('  %d/%d  frame %d  %.0f s  (%.0f s)'%(d,tot,r[0][0],time.time()-t0,time.time()-r[1]),flush=True)
            else:
                bad[r[0][0]]=bad.get(r[0][0],0)+1; print('  frame %d stopped (%s): again'%(r[0][0],c),flush=True); jobs=max(1,jobs-1) if c in(-9,137) else jobs
                if bad[r[0][0]]>2: print('GAVE UP at frame %d'%r[0][0]); return 1
                q.insert(0,r[0])
        if bud and time.time()-t0>bud and not R: break
        time.sleep(.3)
    if any(not os.path.exists(j[2]) for j in J): print('RESUME: run the same command again'); return 0
    if hasattr(F,'F'):      # now the words
        h2=hashlib.sha1((h+say+str(CRF)+json.dumps(F.F.words,sort_keys=True)).encode()).hexdigest()[:8]; K=[(n,m,s_,os.path.join(wd,'w%s-%05d.mp4'%(h2,n))) for n,m,s_ in J]; q=[k for k in K if not os.path.exists(k[3])]; R=[]; t1=time.time()
        while q or R:
            while q and len(R)<jobs: k=q.pop(0); R.append(subprocess.Popen([sys.executable,os.path.abspath(__file__),'--words',p,str(k[0]),str(k[1]),k[2],k[3]]))
            for r in R[:]:
                if r.poll() is not None:
                    R.remove(r)
                    if r.returncode: return 1
            time.sleep(.1)
        print('subtitles written (%.0f s)'%(time.time()-t1),flush=True); J=[(n,m,o_) for n,m,_,o_ in K]
    open(os.path.join(wd,'list.txt'),'w').write(''.join("file '%s'\n"%os.path.basename(j[2]) for j in J)); r=subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',os.path.join(wd,'list.txt'),'-i',F.SRC,'-map','0:v','-map','1:a?','-c:v','copy']+_voice(F)+['-movflags','+faststart',out]); print('DONE %s (%.0f s)'%(out,time.time()-t0),flush=True)
    if os.path.exists(os.path.splitext(p)[0]+'_sound.py'): subprocess.run([sys.executable,os.path.join(HERE,'sound.py'),'mix',p,out,os.path.splitext(out)[0]+'-sound.mp4'])      # the same film with its sounds, beside the one with the voice only
    return r.returncode
if __name__=='__main__':
    if sys.argv[1]=='--piece': piece(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
    elif sys.argv[1]=='--words': words(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6])
    else: sys.exit(main())
