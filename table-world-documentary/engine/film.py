# film.py - reads the plan of a film (film.py in the project folder), cuts it into parts and hands out pictures
import os,sys,json,re,functools; import numpy as np, cv2
FPS=24; PRE,POST=28,20
def srt(path):   # [(start,end,text)]
    t=open(path,encoding='utf-8-sig').read().replace('\r',''); o=[]; T=lambda s: (lambda h,m,x: int(h)*3600+int(m)*60+float(x.replace(',','.')))(*s.strip().split(':'))
    for b in re.split(r'\n\s*\n',t):
        m=re.search(r'(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)[^\n]*\n(.*)',b,re.S)
        if m: o.append((T(m[1]),T(m[2]),re.sub(r'<[^>]+>','',' '.join(m[3].split()))))
    return o
SURF_ORDER='wood leather slate linen felt oxblood concrete oak cork cloth greenleather stone walnut bluefelt plaster marble canvas ebony redfelt steel oldwall'.split()
MAP_ORDER='teal sepia night desert olive ink atlas rose blueprint'.split()
KINDS='map note letter front telegram ledger plan calendar dossier timeline graph slate book album poster cards'.split()
NAMES=dict(surface=SURF_ORDER,light='lamp morning dusk moon study storm'.split(),line='amber red gold blue green white'.split(),frame='white cream black grey'.split()); PROPS='compass magnifier ruler books coins key candle cup hourglass glasses rope opener stampblock envelope'.split()
def times_in(x):   # every second that is written in a stop
    if isinstance(x,dict):
        for k,v in x.items():
            if k in ('at','mark_at','sign_at','path_at','path_end') and v is not None: yield k,float(v)
            elif k in ('lines',): yield from times_in(v)
            elif k in ('marks','route','cross','fill','rows','total','stamp','items','points','pawns') and v:
                for q in ([v] if k in ('total','stamp') else v):
                    j=dict(marks=3,route=2,cross=2,fill=1,rows=2,total=2,stamp=1,items=2,points=2,pawns=2)[k]
                    if isinstance(q,(list,tuple)) and len(q)>j and q[j] is not None: yield k,float(q[j])
    elif isinstance(x,(list,tuple)):
        for q in x: yield from times_in(q)
def look_over(k,p,t0,t1):   # wrong names and times are said at once, in plain words
    stop=lambda t: (_ for _ in ()).throw(SystemExit(f'part {k+1}: {t}'))
    if p.get('kind') not in ('table','film'): stop("kind must be 'table' or 'film'")
    if p['kind']=='film': return
    for n,ok in NAMES.items():
        if p.get(n) and p[n] not in ok: stop(f'{n} {p[n]!r} does not exist; there are: '+' '.join(ok))
    [stop(f'prop {q!r} does not exist; there are: '+' '.join(PROPS)) for q in p.get('props') or () if q not in PROPS]
    if p.get('map') and p['map'].get('pal') and p['map']['pal'] not in MAP_ORDER: stop(f"map colours {p['map']['pal']!r} do not exist; there are: "+' '.join(MAP_ORDER))
    if p.get('picture') and p['picture'] not in 'pin turn pull push pile tap'.split(): stop(f"picture {p['picture']!r} does not exist; there are: pin turn pull push pile tap")
    if not p.get('stops'): stop('a table part needs "stops"')
    for i,q in enumerate(p['stops']):
        if q.get('kind') not in KINDS: stop(f"stop {i+1}: kind {q.get('kind')!r} does not exist; there are: "+' '.join(KINDS))
        if q.get('arrow') and q['arrow'] not in 'pull turn slide tap along ring none'.split(): stop(f"stop {i+1}: arrow {q['arrow']!r} does not exist; there are: pull turn slide tap along ring none")
        if 'at' not in q: stop(f"stop {i+1} ({q['kind']}) has no 'at'")
        if i and q['at']<=p['stops'][i-1]['at']: stop(f"stop {i+1} ({q['kind']}) must come later than stop {i}")
        if q['kind']=='map' and not p.get('map'): stop('a stop is a map, but the part has no map=dict(box=...)')
        for n,v in times_in(q):
            if not t0-.6<=v<=t1+.1: stop(f"stop {i+1} ({q['kind']}): {n} {v:.1f}s lies outside the part ({t0:.1f}-{t1:.1f}s); all times are seconds of the whole film")
class Film:
    def __init__(s,path):
        s.path=os.path.abspath(path); s.dir=os.path.dirname(s.path); g={'__file__':s.path}; exec(compile(open(s.path,encoding='utf-8').read(),s.path,'exec'),g); d=s.d=g['FILM']; s.seed=int(d.get('seed') or sum(ord(c)*(i+3) for i,c in enumerate(d.get('title','film')))%9973); s.work=os.path.join(s.dir,'work'); s.cache=os.path.join(s.work,'cache'); os.makedirs(s.cache,exist_ok=True);  s.tag=d.get('tag') or d.get('title','')[:14]
        f=lambda n: n if not n or os.path.isabs(n) else os.path.join(s.dir,n); s.voice=f(d.get('voice')); s.srt=srt(f(d['srt'])) if d.get('srt') and os.path.exists(f(d['srt'])) else []; end=d.get('end') or (s.srt[-1][1]+1.2 if s.srt else None)
        if end is None: raise SystemExit('FILM needs "end" (seconds) or an srt')
        s.end=float(end); from_=__import__('grade').LOOKS; s.look3=lambda k: s.parts[k].get('look') or d.get('look'); s.skin=lambda k: s.parts[k].get('skin') or d.get('skin')
        for q in [d]+[x for x in d['parts'] if x.get('kind')=='film']:
            if isinstance(q.get('skin'),str) and q['skin'] not in ('white','brown','olive','light','porcelain','pearl','bronze','ebony','clay'): raise SystemExit(f"skin {q['skin']!r} does not exist; there are: white brown olive light, or porcelain pearl bronze ebony clay")
            if q.get('look') and q['look'] not in from_: raise SystemExit(f"look {q['look']!r} does not exist; there are: "+' '.join(from_))
        s.fast=bool(d['fast']) if d.get('fast') is not None else s.end>150; s.samples=int(d.get('samples',6 if s.fast else 10)); P=d['parts']; s.parts=[]; f0=0
        for k,p in enumerate(P):
            t0=float(p.get('start',0 if k==0 else None)); t1=float(P[k+1]['start']) if k+1<len(P) else s.end; f1=int(round(t1*FPS)); q=dict(p,t0=t0,t1=t1,f0=f0,n=f1-f0,k=k)
            look_over(k,p,t0,t1)
            if q['n']<48: raise SystemExit(f'part {k+1} is shorter than 2 seconds')
            if q['kind']=='film':
                sh=[(a,b) if isinstance(a,str) else a for a,b in p['shots']]; c=[int(round(float(b)*FPS))-f0 for _,b in sh]; c[0]=-PRE; e=c[1:]+[q['n']+POST]; q['cuts']=[dict(name=a,a=x+PRE,n=y-x) for (a,_),x,y in zip(sh,c,e)]
                if min(y['n'] for y in q['cuts'])<24: raise SystemExit(f'part {k+1}: a shot is shorter than one second')
            s.parts.append(q); f0=f1
        s.total=f0; s._mem={}; kinds=[(x['kind'],k+1) for k,p in enumerate(s.parts) if p['kind']=='table' for x in p['stops'] if x['kind']!='map']; most=1+len(kinds)//14; dup={a for a,_ in kinds if sum(b==a for b,_ in kinds)>most}; s.notes=[f'paper kind "{a}" is used too often: parts '+', '.join(str(k) for b,k in kinds if b==a) for a in sorted(dup)]
        for a,b in zip(s.parts[:-1],s.parts[1:]):
            if a['kind']==b['kind']: raise SystemExit(f"parts {a['k']+1} and {b['k']+1} are both '{a['kind']}': table and film must alternate")
        T=[p for p in s.parts if p['kind']=='table']; r=np.random.default_rng(s.seed); used=lambda n: [p[n] if isinstance(p.get(n),str) else None for p in T]; PRL='compass magnifier ruler books coins key candle cup hourglass glasses rope opener envelope stampblock'.split(); r.shuffle(PRL); s._look={}
        so=[x for x in SURF_ORDER if x not in used('surface')]; h=so[:12]; r.shuffle(h); so=h+so[12:]; mo=[x for x in MAP_ORDER if x not in [p.get('map',{}).get('pal') for p in T if p.get('map')]]; r.shuffle(mo); lo=['lamp','morning','dusk','study','moon','storm']; li=['amber','red','gold','blue','white','green']
        for j,p in enumerate(T): m=p.get('map') or {}; s._look[p['k']]=dict(surface=p.get('surface') or so[j%len(so)],map=m.get('pal') or mo[j%len(mo)],light=p.get('light') or lo[(j+s.seed)%4],line=p.get('line') or li[(j+s.seed)%3],frame=p.get('frame') or ['white','cream','white','grey'][(j+s.seed)%4],props=p.get('props') or [PRL[(4*j+i)%len(PRL)] for i in range(4)])
        srf=[v['surface'] for v in s._look.values()]; dup=[a for a in set(srf) if srf.count(a)>1]; dup and s.notes.append('table surface used twice: '+', '.join(dup))
    def look(s,k): return s._look[k]
    def words(s,a,b): t=' '.join(x[2] for x in s.srt if x[1]>a and x[0]<b); return t or s.d.get('text') or s.d.get('title','')
    def file(s,k,i): return os.path.join(s.work,f'film{k+1:02d}',f'{int(i):05d}.jpg')
    def pic(s,k,i):   # a finished picture of a film part (RGB); before it is made: a still of the shot, or a grey card with its name
        i=int(np.clip(i,0,s.parts[k]['n']+PRE+POST-1)); key=(k,i)
        if key in s._mem: return s._mem[key]
        rd=lambda p: cv2.imread(p) if os.path.exists(p) else None; im=rd(s.file(k,i)); c=[c for c in s.parts[k]['cuts'] if c['a']<=i][-1]
        if im is None: im=rd(os.path.join(s.work,'look',c['name']+'.jpg')); im=None if im is None else cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA)
        if im is None:
            im=np.zeros((720,1280,3),np.uint8)+58; im[:]=(np.linspace(40,110,1280)[None,:,None]).astype(np.uint8); cv2.putText(im,c['name'],(80,390),2,2.4,(210,220,230),3,cv2.LINE_AA)
        im=im[...,::-1].copy()
        if len(s._mem)>40: s._mem.pop(next(iter(s._mem)))
        s._mem[key]=im; return im
    def mix(s,k,x):   # between two frames, but never over a cut
        a=int(x); f=x-a; A=s.pic(k,a)
        if f<.03 or any(c['a']==a+1 for c in s.parts[k]['cuts']): return A
        return cv2.addWeighted(A,1-f,s.pic(k,a+1),f,0)
    def any(s,j):   # some moment of the film, for the pictures that lie about
        F=[p for p in s.parts if p['kind']=='film']
        if not F: return np.zeros((720,1280,3),np.uint8)+80
        r=np.random.default_rng(s.seed*13+j); p=F[int(r.integers(len(F)))]; c=p['cuts'][int(r.integers(len(p['cuts'])))]; return s.pic(p['k'],c['a']+int(r.uniform(.25,.8)*c['n']))
    def ready(s,k): p=s.parts[k]; return all(os.path.exists(s.file(k,i)) for i in range(p['n']+PRE+POST))
