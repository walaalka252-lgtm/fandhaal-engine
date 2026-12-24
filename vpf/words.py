"""What is said and when: the SRT gives the words, the sound gives the moment of each one."""
import re, os, subprocess, tempfile, wave, json
import numpy as np
SR=16000
STOP=set('''waa iyo oo ah ka ku u la in inuu inay inaad inaan inaynu ayaa baa waxa waxaa waxay wuxuu waxaan waxaad ee kale haddii hadda marka markaad markii sida sidaas kaas taas tan kan wax qof aad uu ay aan ma mid laakiin sidoo kadib
 kuwa kuwaas halkan halkaas maxaa sababta runtii aniga adiga isaga iyada annaga idinka iyaga isku iska kuu kaa loo lagu laga soo sii si wuu way waan waad waxba hal labo ah oo ama mise se na soo wada kala ugu uga kuma yahay tahay ahay yihiin ahaa ahayd leh jira jirta jiro jirin noqday noqon karo kartaa karaa doonaa doona isla dhan badan yar maahan maaha
 the and a to of in is it that for on you i we they this with be are was have not but so if at as my your his her our me do does did can will just'''.split())
def parse(txt):
    o=[]; f=lambda s:(lambda h,m,x:int(h)*3600+int(m)*60+float(x.replace(',','.')))(*s.strip().split(':'))
    for bl in re.split(r'\n\s*\n',txt.replace('\r','').replace('\ufeff','').strip()):
        m=re.search(r'(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)[^\n]*\n(.*)',bl,re.S)
        if m:
            t=re.sub(r'<[^>]+>|\{[^}]*\}','',' '.join(m.group(3).split()))
            if t: o.append((f(m.group(1)),f(m.group(2)),t))
    return o
def norm(x): return re.sub(r"[^\w']+",'',str(x).lower()).replace("'",'').replace('’','')
C={'b':'B','t':'T','j':'JH','x':'HH','d':'D','r':'R','s':'S','g':'G','f':'F','q':'K','k':'K','l':'L','m':'M','n':'N','w':'W','h':'HH','y':'Y','v':'V','p':'P','z':'Z'}
V={'aa':'AA','a':'AH','ee':'EH','e':'EH','ii':'IY','i':'IH','oo':'OW','o':'AO','uu':'UW','u':'UH'}; DI={'aay':'AY','eey':'EY','ooy':'OY','ay':'EY','ey':'EY','aw':'AW','ow':'OW','oy':'OY'}
NUM={'0':'EH B ER','1':'K OW','2':'L AH B AH','3':'S AH D EH','4':'AH F AH R','5':'SH AH N','6':'L IH HH','7':'T AO D AO B AH','8':'S IH D EH D','9':'S AH G AH L'}
def g2p(w):
    """somali spelling to the phones the acoustic model knows"""
    w=re.sub(r"[^\w]",'',w.lower()); i=0; o=[]
    while i<len(w):
        d=next((w[i:i+L] for L in (3,2) if w[i:i+L] in DI and (i+L>=len(w) or w[i+L] not in 'aeiou')),None)
        if d: o.append(DI[d]); i+=len(d); continue
        s=w[i:i+2]
        if s in('sh','dh','kh','gh'): o.append({'sh':'SH','dh':'D','kh':'K','gh':'G'}[s]); i+=2
        elif s in V: o.append(V[s]); i+=2
        elif w[i] in V: o.append(V[w[i]]); i+=1
        elif w[i].isdigit(): o+=NUM[w[i]].split(); i+=1
        elif w[i] in C: i+=1+(len(w)>i+1 and w[i+1]==w[i]); o.append(C[w[i-1]])
        else: i+=1
    return o or ['AH']
def sound(path):
    r=subprocess.run(['ffmpeg','-v','error','-i',path,'-vn','-ac','1','-ar',str(SR),'-f','s16le','-'],stdout=subprocess.PIPE); return np.frombuffer(r.stdout,np.int16)
def envelope(x,hz=50):
    n=SR//hz; m=len(x)//n; e=np.sqrt((x[:m*n].astype(np.float32).reshape(m,n)**2).mean(1)); e=np.convolve(e,np.hanning(7)/np.hanning(7).sum(),'same'); e=np.clip((e-np.percentile(e,8))/max(1,np.percentile(e,96)-np.percentile(e,8)),0,1)**.7; return lambda t:float(np.interp(t*hz,np.arange(m),e)) if m else 0.
def _spread(ws,a,b,x):
    """without the aligner: the words share the voiced part of their line by their length"""
    n=SR//50; s=x[int(a*SR):int(b*SR)].astype(np.float32); m=len(s)//n; v=np.ones(max(1,m))
    if m>4: e=np.sqrt((s[:m*n].reshape(m,n)**2).mean(1)); v=(e>max(np.percentile(e,12)*2.2,e.max()*.07)).astype(float)+.03
    c=np.r_[0,np.cumsum(v)]/v.sum(); L=np.array([len(w)+1.5 for w in ws],float); q=np.r_[0,np.cumsum(L)]/L.sum(); T=a+np.interp(q,c,np.linspace(0,b-a,len(c))); return [(w,float(T[i]),float(T[i+1])) for i,w in enumerate(ws)]
def _align(x,ws,t0,t1):
    """the moment of every word. The width of the search matters: too wide and the numbers run over, so several are tried"""
    from pocketsphinx import Decoder,get_model_path
    d=tempfile.mktemp('.dict'); open(d,'w').write(''.join('w%d %s\n'%(i,' '.join(g2p(w))) for i,w in enumerate(ws)))
    try:
        for bm in (1e-48,1e-60,1e-40,1e-72,1e-30):
            q=Decoder(hmm=os.path.join(get_model_path(),'en-us','en-us'),dict=d,lm=None,logfn=os.devnull,beam=bm,wbeam=bm,pbeam=bm); q.set_align_text(' '.join('w%d'%i for i in range(len(ws)))); q.start_utt(); q.process_raw(x[int(t0*SR):int(t1*SR)].tobytes(),full_utt=True); q.end_utt()
            if q.hyp() is None: continue
            o=[(ws[int(s.word[1:].split('(')[0])],t0+s.start_frame/100,t0+(s.end_frame+1)/100) for s in q.seg() if re.match(r'w\d',s.word)]
            if len(o)==len(ws): return o
        return None
    finally: os.remove(d)
def timed(video,cues,log=print):
    """[{w, a, b, c}]: every word with its start, end and line"""
    x=sound(video); dur=len(x)/SR; out=[]; ok=True
    if cues and cues[-1][1]>dur+.6: k=dur/cues[-1][1]; cues=[(p*k,q*k,t) for p,q,t in cues]; log('words: the SRT is longer than the footage (%.1f s), its times are only a hint now'%(dur/k))
    try: import pocketsphinx
    except Exception: ok=False; log('words: no aligner here, the times inside a line are estimated (pip install pocketsphinx makes them exact)')
    bl=[]; cur=[]
    for i,c in enumerate(cues):
        if cur and dur>32 and (c[1]-cues[cur[0]][0]>19 or c[0]-cues[cur[-1]][1]>1.2): bl.append(cur); cur=[]
        cur.append(i)
    if cur: bl.append(cur)
    for B in bl:
        ws=[(w,i) for i in B for w in cues[i][2].split() if norm(w)]; a,b=(0.,dur) if dur<=32 else (cues[B[0]][0],cues[B[-1]][1]); r=None      # a short film is heard in one go
        if ok and ws:
            try: r=_align(x,[w for w,_ in ws],max(0,a-.45),min(dur,b+.55))
            except Exception as e: log('words: aligner failed (%s)'%str(e)[:60])
        if r is None: r=[]; [r.extend(_spread([w for w,j in ws if j==i],cues[i][0],cues[i][1],x)) for i in B if any(j==i for _,j in ws)]
        for (w,p,q),(_,i) in zip(r,ws): out.append(dict(w=w,a=round(p,2),b=round(q,2),c=i))
    for p,q in zip(out,out[1:]): q['a']=max(q['a'],p['a']+.02); p['b']=min(p['b'],q['a'])
    return out,dur
def weight(w,cnt):
    n=norm(w); return 0 if n in STOP or len(n)<3 and not n.isdigit() else (len(n)**.8+(6 if any(c.isdigit() for c in n) else 0)+(2.5 if w[:1].isupper() else 0)+1.2*min(3,cnt.get(n,1)-1))
