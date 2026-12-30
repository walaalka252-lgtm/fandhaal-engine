"""The way from a talk to a film: what suits this talk, the check of a plan, the storyboard sheet, the film while it moves."""
import os, sys, re, json, math, base64, html
import numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import render, menu, chrome
WEB=render.WEB
def lead(D,again=0):
    """another talk gets other scenes: which ones carry this film. Drawn from its words"""
    o=[]; rnd=lambda k:np.random.RandomState((D['seed']+again*101+k)%2**31)
    if not D.get('wide'):      # one set of scenes for both storyboards: they share them out, so that the two show different things
        L=[q for q in menu.look(D,'A') if q not in('talk','end')]; rnd(0).shuffle(L); n=(len(L)+1)//2
        return '\n'.join('  storyboard %d ("world":"%s"): build it on  %s'%(i+1,k,', '.join(q)) for i,(k,q) in enumerate((('A',L[:n]),('B',L[n:]))))+'\n  (a scene of the other list only when a sentence truly needs it'+(')' if D['machine']==1 else '; talk and end belong to both)')
    for k in 'AB':
        L=[q for q in menu.look(D,k) if q!='talk']; rnd(7 if k=='B' else 0).shuffle(L); o.append('  look %s (storyboard %d): build it on  %s'%(k,'AB'.index(k)+1,', '.join(L)))
    return '\n'.join(o)
def minutes(D):
    # measured on two processors: seconds for a frame of the footage (light, cutting him out) and for a picture of the film
    n=os.cpu_count() or 2; q=int(D.get('rate') or 30)/30.; k=max(.45,2./n) if n>1 else 1.8; return D['nf']*((.30 if D.get('face') else .0)+.17*q)*k/60
# ---------------------------------------------------------------- the plan against the talk
nz=lambda w:re.sub(r'(.)\1+',r'\1',re.sub(r'[^\w]','',str(w).lower()))
NUM=dict(eber=0,hal=1,kow=1,laba=2,labo=2,sadex=3,sadax=3,sadexda=3,afar=4,shan=5,lix=6,todoba=7,todobo=7,sided=8,sideed=8,sagaal=9,sagal=9,toban=10,labaatan=20,labatan=20,sodon=30,afartan=40,konton=50,lixdan=60,todobaatan=70,todobatan=70,sideetan=80,sidetan=80,sagaashan=90,sagashan=90,boqol=100,kun=1000,milyan=10**6,malyan=10**6,bilyan=10**9,one=1,two=2,three=3,four=4,five=5,six=6,seven=7,eight=8,nine=9,ten=10,hundred=100,thousand=1000,million=10**6)
def numbers(D):
    """every number that is said, as digits or as words"""
    W=[w[0] for w in D['words']]; o=set()
    for w in W: o|={re.sub(r'\D','',x) for x in re.findall(r'\d[\d.,]*',w)}
    o|={''.join(re.findall(r'\d+',' '.join(W[i:i+3]))) for i in range(len(W))}
    run=[]
    def close():
        if not run: return
        t=c=0
        for v in run:
            if v>=1000: t+=max(1,c)*v; c=0
            elif v==100: c=max(1,c)*100
            else: c+=v
        o.add(str(t+c)); [o.add(str(v)) for v in run]
    for w in W+['.']:
        k=nz(w); k=k if k in NUM else next((k[:-n] for n in (1,2,3) if k[:-n] in NUM),None) if len(k)>4 else k if k in NUM else None
        if k in NUM: run.append(NUM[k])
        elif nz(w) not in('iyo','oo','and','ee'): close(); run=[]
    return o
def check(plan,page=True):
    """what is wrong with a plan. An empty list: nothing"""
    D,L,d=render.read(plan); m=D['machine']; w=str(L.get('world','A')).upper(); o=[]; C=menu.look(D,w)
    if not C: return ['WORLD     "world" is "A" or "B"']
    Q=L.get('scenes') or []
    if not Q: return ['EMPTY     the plan has no "scenes"']
    own=set()
    if L.get('own'):
        p=L['own'] if os.path.isabs(L['own']) else os.path.join(d,L['own'])
        if not os.path.exists(p): return ['OWN       there is no '+p]
        own=set(re.findall(r'\b(\w+)\s*(?:\(\s*sc\s*,|=\s*\(\s*sc\s*,)',open(p,encoding='utf8').read()))
    n=len(D['words']); say=numbers(D); last=-1; face=bool(D.get('face')); T=[]
    for i,s in enumerate(Q):
        k=s.get('do'); z='scene %d (%s)'%(i+1,k)
        if k not in C and k not in own: o.append('NO SCENE  %s: this look has %s'%(z,' '.join(C)+(' '+' '.join(own) if own else ''))); continue
        if i and 'w' not in s and 'at' not in s: o.append('NO WORD   %s: "w" is missing (the number of the word on which it begins)'%z)
        a=int(s.get('w',0) or 0)
        if a>=n: o.append('NO WORD   %s: "w":%d, the talk has the words 0 to %d'%(z,a,n-1)); continue
        if 'at' not in s:
            if a<=last and i: o.append('ORDER     %s begins on word %d, the scene before it on %d'%(z,a,last))
            last=a
        T.append((0. if i==0 else s.get('at',max(0.,D['words'][a][1]-.12)),s))
        if k in own: continue
        p,sl,it,_,_=C[k]; big=str(s.get('big','')); bad=[q for q in s if q not in sl.split() and q not in menu.COMMON]
        if bad: o.append('SLOT      %s has no slot %s. It has: %s'%(z,', '.join(bad),sl or 'none'))
        for x in s.get('items') or []:
            if not isinstance(x,dict): o.append('ITEM      %s: an item is {"t":"…"}'%z); break
            b=[q for q in x if q not in it.split()]
            if b: o.append('ITEM      %s: an item has no %s. It has: %s'%(z,', '.join(b),it)); break
        if k=='deck' and not face and any(isinstance(x,dict) and not x.get('card') for x in s.get('items') or []): o.append('NO CARD   %s: without a person every item needs its "card":{…} (the upright picture)'%z)
        if p==1 and not face: o.append('NO PERSON %s needs a person in the footage'%z)
        tx=' '.join(str(s.get(q,'')) for q in ('title','big','small','sub','count','lead','text','tag','behind','over','front','floor','message','name'))
        tx+=' '+' '.join('%s %s %s %s'%(x.get('t',''),x.get('s',''),x.get('big',''),x.get('n','')) for x in s.get('items') or [] if isinstance(x,dict))
        for v in re.findall(r'\d[\d.,]*',re.sub(r'\D(\d)\D','  ',tx) if k in('steps','list') and not D.get('wide') else tx):
            q=re.sub(r'\D','',v)
            if len(q)>1 and q not in say and not(k in('calendar','days','behind','wall') and int(q)<32): o.append('NOT SAID  %s shows %s: is it said? Nothing is invented'%(z,v))
        lim={3:{'tall':9,'upright':12,'neon':10,'focus':14},5:{'giant':10,'dark':10,'stage':10,'signs':9,'shape':10,'studio':11,'front':12}}.get(m,{}).get(k); lw=max((len(re.sub(r'\W','',x)) for x in big.split('|')),default=0)
        if lim and lw>lim: o.append('TOO LONG  %s: "%s" has %d letters, at most %d. Another word of the sentence, or another scene'%(z,big,lw,lim))
        if max((len(x.split()) for x in big.split('|')),default=0)>(4 if k=='end' or m==2 else 3): o.append('TOO MUCH  %s: "big" is one word or one number'%z)
        if big and k not in('end','studio') and 'at' not in s and big.split('|')[0].split():      # a picture whose word comes much later stands empty until then
            v=nz(big.split('|')[0].split()[0]); e=next((int(x.get('w',n) or 0) for x in Q[i+1:] if 'w' in x),n); hit=next((q for q in range(a,min(e,n)) if nz(D['words'][q][0])==v),None)
            if hit is not None and D['words'][hit][1]-D['words'][a][1]>1.3: o.append('LATE      %s: "%s" is said %.1f s after the scene begins. Let the scene begin on word %d'%(z,big.split('|')[0],D['words'][hit][1]-D['words'][a][1],max(a,hit-1)))
    dur=D['dur']; T.sort(key=lambda q:q[0]); kinds=[s.get('do') for _,s in T]
    for i,(a,s) in enumerate(T):
        b=T[i+1][0] if i+1<len(T) else dur; z='scene %d (%s) %.1f-%.1f s'%(i+1,s.get('do'),a,b)
        need=menu.least(D,s.get('do')) or (.9 if s.get('do')=='talk' else 1.8)
        if s.get('do')=='deck': need=max(need,1.15*len(s.get('items') or []))
        if b-a<need-.12: o.append('TOO SHORT %s: %.1f s, this picture needs at least %.1f. Let it begin earlier or stay longer, or leave it out'%(z,b-a,need))
        if b-a>({1:11,2:9,3:7.5,4:8,5:6}[m] if s.get('do')=='talk' else {1:8.5,2:8,3:6,4:7,5:5}[m]): o.append('TOO LONG  %s: %.0f seconds with one picture. Give a sentence in it its own scene'%(z,b-a))
        if i and kinds[i]==kinds[i-1] and kinds[i]!='talk': o.append('TWICE     %s: the same kind as the one before'%z)
    if face and T:
        P=[(a,(T[i+1][0] if i+1<len(T) else dur),s) for i,(a,s) in enumerate(T)]; see=lambda s:s.get('do') in own or C.get(s.get('do'),(0,))[0] or (m==1 and not D.get('wide') and s.get('do') in('orbit','tick','lesson'))
        if not see(P[0][2]): o.append('BEGINNING the film begins with a picture: the speaker is seen first, for 2 to 3 seconds')
        sh=sum(b-a for a,b,s in P if see(s))/dur; lo={1:.42,2:.30,3:.60,4:.45,5:.42}[m]
        if sh<lo: o.append('SPEAKER   he is seen %d %% of the time; at least %d %%'%(sh*100,lo*100))
    V=[k for k in kinds if k!='talk']
    if D.get('wide'):
        y=[x.get('t','') for z in L['scenes'] if z.get('do') in ('float','row','pair','link','screen','whole') for x in z.get('items') or [] if isinstance(x,dict) and not x.get('kind') and (x.get('icon') or str(x.get('art','')).startswith('icon:'))]
        if len(y)>1: o.append('SYMBOLS   %s: a card with only a symbol looks poor. Give it a "kind" (menu 1 --format 16:9), what the person sent, or "me"'%', '.join(y))
    if len(V)>=6 and len(set(V))<max(4,min(8,len(V)*.5)): o.append('VARIETY   %d pictures, only %d kinds: %s'%(len(V),len(set(V)),' '.join(V)))
    if dur>14 and len(V)<dur/{1:11,2:8,3:5,4:7,5:4}[m]: o.append('FEW       %d pictures in %.0f seconds: this machine shows a new one every %d to %d seconds'%((len(V),dur)+{1:(3,7),2:(3,6),3:(2,4),4:(3,5),5:(1,3)}[m]))
    if page and not any(x.startswith(('NO ','WORLD','EMPTY')) for x in o):
        f=render.Film(plan,quiet=True)
        if f.miss: o.append(f.miss)
        f.open()
        try:
            hit={}
            for i,(k,a,b,tr) in enumerate(f.info['scenes']):
                for t in (a+(b-a)*.5,a+(b-a)*.72,max(a+.2,b-(.85 if D.get('wide') else .45))):
                    f.P.eval('seek(%f)'%t)
                    for x in json.loads(f.P.eval('JSON.stringify(audit())')):
                        if x[0]==i+1: q=(x[0],x[1],x[2],x[3]); hit[q]=hit.get(q,0)+1
            for (i,k,w_,t),c in hit.items():
                if c>1 or w_=='ON THE FACE': o.append({'OUT':'OUTSIDE   scene %d (%s): "%s" runs out of the picture. Shorter words','ON EACH OTHER':'COVERED   scene %d (%s): letters on letters: %s. Shorter words','ON THE FACE':'FACE      scene %d (%s): "%s" stands on his face'}[w_]%(i,k,t))
            if f.P.log: o.append('PAGE      '+' | '.join(str(x) for x in f.P.log[:3])[:500])
        finally: f.close()
    return o
# ---------------------------------------------------------------- the storyboard, as the person sees it
def board(plan,out,no=0,n=6):
    D,L,d=render.read(plan); m=D['machine']; w=str(L.get('world','A')).upper(); name,LK=menu.names(D); ti,sub,bg,ink,acc=LK[w]; C=menu.look(D,w); no=no or 'AB'.index(w)+1; tall=D['H']>D['W']; f=render.Film(plan).open()
    try:
        sc=f.info['scenes']; best=f.best(); src=json.loads(f.P.eval('JSON.stringify(SC.map(s=>({do:s.do,note:s.note||"",board:s.board||0})))')); pick=[i for i,s in enumerate(src) if s['board']]
        if not pick:
            pick=[0]; seen={src[0]['do']}
            for i,s in enumerate(src):
                if len(pick)<n and s['do'] not in seen: pick.append(i); seen.add(s['do'])
            for i in range(len(src)):
                if len(pick)<min(n,len(src)) and i not in pick and src[i]['do']!='talk': pick.append(i)
        pick=sorted(pick)[:n+2]; T=[best[i] for i in pick]; a,b=f.frames_at(T); q=json.loads(f.P.eval('JSON.stringify(needs())')); I=lambda t:min(D['nf'],max(1,int(round(t*30))+1)); a|={I(t) for t in q['z']}; b|={I(t) for t in q['y']}; render.take(D,d,a,b,log=lambda *x:0)
        P=[f.at(t) for t in T]; own=json.loads(f.P.eval('JSON.stringify((()=>{const g=c=>{const q=lch(c),k=Math.min(q.c,.05);return P0.n?P0.n(q.L,k):hex(q.L,k,P0.h??q.h)};return{bg:g(%s),acc:(P0.acc||"")}})())'%json.dumps(bg)))
    finally: f.close()
    if re.match(r'#[0-9a-f]{6}$',str(own.get('acc',''))): bg,acc=own['bg'],own['acc']
    k=len(P); col=(k if k<5 else 3 if k<7 else 4) if tall else (2 if k>1 else 1); W=1800 if tall else 1800; line=lambda i:src[i]['note'] or (C.get(src[i]['do']) or (0,0,0,0,''))[4]
    cell=''.join('<div class=c><img src="data:image/jpeg;base64,%s"><div class=x><b>%d</b><span>%s</span></div></div>'%(base64.b64encode(p).decode(),j+1,html.escape(line(i))) for j,(i,p) in enumerate(zip(pick,P)))
    pg='<!doctype html><meta charset=utf8><link rel=stylesheet href="file://%s/fonts.css"><style>*{box-sizing:border-box;margin:0}html,body{width:%dpx;background:%s}body{color:%s;font-family:Inter,sans-serif;padding:64px 56px 60px;letter-spacing:-.015em}.k{font-size:38px;font-weight:700;color:%s}h1{font-size:88px;letter-spacing:-.045em;line-height:1.05;margin-top:6px;font-weight:800}p{font-size:38px;opacity:.74;margin:10px 0 46px;font-weight:500}.g{display:grid;grid-template-columns:repeat(%d,1fr);gap:34px 28px}img{width:100%%;display:block;border-radius:24px;box-shadow:0 16px 40px rgba(0,0,0,.32)}.x{display:flex;gap:14px;margin-top:20px;font-size:%dpx;line-height:1.25;font-weight:500}.x b{color:%s;font-size:%dpx;line-height:1.05;font-weight:800}</style><body><div class=k>%s · Storyboard %d</div><h1>%s</h1><p>%s</p><div class=g>%s</div>'%(WEB,W,bg,ink,acc,col,32 if col<4 else 30,acc,42 if col<4 else 38,html.escape(name.split(' · ')[0]),no,html.escape(ti),html.escape(sub),cell)
    h=os.path.join(d,'.board.html'); open(h,'w',encoding='utf8').write(pg); p=chrome.Page('file://'+h,W,1200)
    try:
        p.eval('Promise.all([...document.fonts].map(f=>f.load().catch(()=>0))).then(()=>document.fonts.ready).then(()=>1)'); H=int(p.eval('document.body.offsetHeight')); p.call('Emulation.setDeviceMetricsOverride',width=W,height=H,deviceScaleFactor=1,mobile=False); open(out,'wb').write(p.shot(90))
    finally: p.close(); os.remove(h)
    return [(i+1,sc[i][0],round(t,1)) for i,t in zip(pick,T)]
# ---------------------------------------------------------------- the film while it moves
def motion(plan,out,a=0.,b=None,step=0):
    """small pictures of the whole film, one after the other, and what an eye would find: nothing moves, nothing is there"""
    f=render.Film(plan).open(); D=f.D; b=min(b or D['dur'],D['dur']); step=step or max(.25,round((b-a)/240,2)); T=list(np.round(np.arange(a+step/2,b-.03,step),3)); o=[]; tall=D['H']>D['W']; w=150 if tall else 260; h=int(D['H']*w/D['W']); S=[]; F=[]
    try:
        x,y=f.frames_at(T); q=json.loads(f.P.eval('JSON.stringify(needs())')); I=lambda t:min(D['nf'],max(1,int(round(t*30))+1)); x|={I(t) for t in q['z']}; y|={I(t) for t in q['y']}; render.take(D,f.d,x,y)
        for t in T:
            f.P.eval('seek(%f)'%t); im=cv2.imdecode(np.frombuffer(f.P.shot(80,clip=(0,0,D['W'],D['H'],.35)),np.uint8),1); S.append(cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)); F.append(cv2.cvtColor(cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32))
        sc=f.info['scenes']
    finally: f.close()
    name=lambda t:next(('%d %s'%(i+1,s[0]) for i,s in reversed(list(enumerate(sc))) if s[1]<=t+.001),'')
    mv=[0]+[float(np.abs(cv2.GaussianBlur(F[i],(3,3),0)-cv2.GaussianBlur(F[i-1],(3,3),0)).mean()) for i in range(1,len(F))]; i=1
    while i<len(F):
        if mv[i]<.10:
            j=i
            while j+1<len(F) and mv[j+1]<.10: j+=1
            if (j-i+1)*step>=1.0: o.append('STILL     nothing moves from %.1f to %.1f s (%s)'%(T[i-1],T[j],name(T[i])))
            i=j+1
        else: i+=1
    e=[i for i,g in enumerate(F) if float(g.std())<3.2]; i=0
    while i<len(e):
        j=i
        while j+1<len(e) and e[j+1]==e[j]+1: j+=1
        if (e[j]-e[i]+1)*step>=.5: o.append('EMPTY     nothing is there from %.1f to %.1f s (%s)'%(T[e[i]],T[e[j]]+step,name(T[e[i]])))
        i=j+1
    cols=12 if tall else 8; per=cols*(8 if tall else 9); fs=[]; base=os.path.splitext(out)[0]
    for k in range(0,len(S),per):
        p='%s-%d.jpg'%(base,k//per+1); lab=[]
        for t in T[k:k+per]: lab.append('%.1f %s'%(t,name(t) if name(t)!=name(t-step) or t==T[k] else ''))
        A=S[k:k+per]; lh=20; g=5; rows=math.ceil(len(A)/cols); c=np.full((rows*(h+lh+g)+g,cols*(w+g)+g,3),(24,24,26),np.uint8)
        for i,im in enumerate(A):
            yy=g+(i//cols)*(h+lh+g); xx=g+(i%cols)*(w+g); c[yy+lh:yy+lh+h,xx:xx+w]=im; cv2.putText(c,lab[i],(xx+2,yy+15),cv2.FONT_HERSHEY_SIMPLEX,.40,(120,220,255) if lab[i].count(' ')>1 else (225,225,225),1,cv2.LINE_AA)
        cv2.imwrite(p,c,[1,88]); fs.append(p)
    return fs,o
def look(mp4,out,n=36):
    """the finished film on one sheet, and what a player finds in it"""
    import subprocess; r=json.loads(subprocess.run(['ffprobe','-v','error','-print_format','json','-show_streams','-show_format',mp4],stdout=subprocess.PIPE,text=True).stdout); v=next(s for s in r['streams'] if s['codec_type']=='video'); a=next((s for s in r['streams'] if s['codec_type']=='audio'),None); du=float(r['format']['duration']); tall=int(v['height'])>int(v['width']); w=170 if tall else 300; c=12 if tall else 6; n=min(n,max(6,int(du*1.5)))
    subprocess.run(['ffmpeg','-v','error','-y','-i',mp4,'-vf','fps=%f,scale=%d:-2,tile=%dx%d:padding=5'%(n/du,w,c,math.ceil(n/c)),'-frames:v','1',out]); return '%sx%s, %.2f s, %s frames a second, %s'%(v['width'],v['height'],du,v['r_frame_rate'].split('/')[0],'sound %.2f s'%float(a.get('duration') or du) if a else 'NO SOUND')
