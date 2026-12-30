"""A small plan becomes a film. The plan (JSON) says only: which skill, which kind of picture for which sentence, and the words in it.
Places, light, camera, the moment of every event, the subtitles and the sounds are made here and in the skill."""
import json,os,sys,re,math,difflib,hashlib
import numpy as np
from .film import *
from . import skill as SKL
STOP=set('oo iyo ama waa waxa waxaa waxay waxuu wuxuu wuxu in inuu inay inaad inaan ay uu aan aad u ka ku la si ah eh ee e ayaa ayay ayuu ayaad ayaan baa buu bay baad marka markaa hadda haddii hadii kale mid kuu kaa laga lagu loo isla kasta ma maxaa maxay waad waan wuu way isku iska ilaa sida sidaa sidaas taas kaas tan kan kani tani dadka the a an of to and or is are in on for you your that this it with be we'.split())
CONJ=set('oo iyo ama laakiin lakiin laakin in inuu inay inaad inaan haddii hadii marka markaad markuu markay kadib kaddib ee si sida ilaa waa waxaa waxay wuxuu waxuu because and but so that when if or'.split())
norm=lambda x:re.sub(r"[^\w%$]",'',x.lower().replace("'",''))
flat_=lambda x:re.sub(r'(.)\1+',r'\1',norm(x))
def like(a,b):
    a,b=flat_(a),flat_(b)
    if not a or not b: return 0.
    if a==b: return 1.
    if min(len(a),len(b))>=4 and (a.startswith(b) or b.startswith(a)): return .92
    return difflib.SequenceMatcher(None,a,b).ratio() if max(len(a),len(b))>=4 else 0.
def _cuts(words,lo,hi,mid,score,size,hard):
    """the best places to part the words: short enough, long enough, at a breath"""
    n=len(words); best=[0.]+[1e9]*n; pre=[0]*(n+1)
    for j in range(1,n+1):
        for i in range(j-1,-1,-1):
            z=size(i,j)
            if z>hard and j-i>1: break
            c=best[i]+((z-mid)/(mid-lo if z<mid else hi-mid))**2+(0. if j==n else -score(j-1))
            if c<best[j]: best[j]=c; pre[j]=i
    o=[]; j=n
    while j>0: o.append((pre[j],j)); j=pre[j]
    return o[::-1]
def _breath(words):
    def f(i):
        x=words[i]['w'].rstrip('"”)'); g=max(0.,words[i+1]['a']-words[i]['b']); return (2.6 if x[-1:] in '.?!…' else 1.1 if x[-1:] in ',;:' else 0.)+min(1.6,g/.30)+(.55 if norm(words[i+1]['w']) in CONJ else 0.)-(.9 if norm(words[i]['w']) in CONJ else .6 if norm(words[i]['w']) in STOP else 0.)
    return f
def parts(words):
    """the sentences of the film, numbered from 1: [(first word, last word+1, from, to, text)]"""
    q=_cuts(words,2.,6.4,4.,_breath(words),lambda i,j:words[j-1]['b']-words[i]['a'],8.2); return [(i,j,words[i]['a'],words[j-1]['b'],' '.join(w['w'] for w in words[i:j])) for i,j in q]
def lines(words,tall):
    """the subtitles: 2 to 4 words upright, up to 38 letters across"""
    f=_breath(words); L=lambda i,j:sum(len(w['w']) for w in words[i:j])+j-i-1; return _cuts(words,5.,20.,13.,lambda i:f(i)*.9,L,24) if tall else _cuts(words,12.,40.,27.,lambda i:f(i)*.9,L,46)
class Bad(Exception): pass
class Pic:
    """one picture of the plan and the seconds in which its sentence is spoken"""
    def __init__(s,F,P,d,i,R):
        s.F,s.i,s.d=F,i,d; s.n=d.get('pic','')
        if s.n not in R: raise Bad('picture %d: there is no "%s". Take one of: %s'%(i+1,s.n,', '.join(sorted(R))))
        s.R=R[s.n]; s.fam=s.R['fam']; q=str(d.get('s','')).replace(' ',''); m=re.fullmatch(r'(\d+)(?:-(\d+))?',q)
        if not m: raise Bad('picture %d (%s): "s" is the number of its sentence, "3" or "3-4"'%(i+1,s.n))
        a,b=int(m.group(1)),int(m.group(2) or m.group(1)); n=len(P)
        if not 1<=a<=b<=n: raise Bad('picture %d (%s): there are the sentences 1 to %d, not %s'%(i+1,s.n,n,q))
        s.s0,s.s1=a,b; s.i0,s.i1=P[a-1][0],P[b-1][1]; s.a,s.b=P[a-1][2],P[b-1][3]; s.o={}; s.bad=[]
        for k,v in s.R['slots'].items():
            x=d.get(k,v[0]); lim=v[1]
            if isinstance(v[0],list):
                x=[x] if isinstance(x,str) else list(x)
                if not isinstance(lim,int):      # (letters, at least, at most)
                    c,mn,mx=lim
                    if not mn<=len(x)<=mx: s.bad.append('"%s" takes %d to %d entries'%(k,mn,mx)); x=(x+v[0])[:max(mn,min(mx,len(x)))]
                    for y in x:
                        if len(str(y))>c: s.bad.append('"%s": "%s" is longer than %d letters'%(k,y,c))
            elif isinstance(x,(str,int,float)) and isinstance(lim,int):
                x=str(x)
                if len(x)>lim: s.bad.append('"%s": "%s" is longer than %d letters'%(k,x,lim))
            s.o[k]=x
        for k in d:
            if k not in s.R['slots'] and k not in('pic','s','at','note_'): s.bad.append('it has no "%s" (it has: %s)'%(k,', '.join(s.R['slots']) or 'nothing'))
        s.at=d.get('at') or {}; s.ev={}
    def find(s,txt):
        """(second, how sure) at which these words are said inside the picture"""
        W=s.F.words[s.i0:s.i1]; q=[x for x in re.split(r'\s+',str(txt)) if norm(x)]
        if not q or not W: return None
        best=(0.,None)
        for i in range(len(W)):
            c=[like(a,W[i+k]['w']) if i+k<len(W) else 0. for k,a in enumerate(q)]; v=sum(c)/len(c); v=max(v,(c[0] if len(q)>1 and len(norm(q[0]))>4 else 0)*.86,0.)
            if v>best[0]+1e-6: best=(v,W[i]['a'])
        if best[0]<.72:      # one strong word of it is enough
            for x in sorted(q,key=lambda x:-len(norm(x))):
                if len(norm(x))<4 or norm(x) in STOP: continue
                c=[(like(x,w['w']),w['a']) for w in W]; m=max(c)
                if m[0]>=.80: return m[1]
            return None
        return best[1]
    def T(s,key,share=.3,early=.10):
        """the second of an event: the word of that slot, or the word the plan names in "at", or a share of the sentence"""
        x=s.at.get(key); t=s.find(x) if x else None
        if t is None: v=s.o.get(key,key); t=s.find(v if isinstance(v,str) else ' '.join(map(str,v)) if isinstance(v,list) else key)
        if t is None: t=s.a+share*(s.b-s.a)
        t=min(max(t-early,s.lo),s.hi)
        if not s.ev and (s.fam!='3D' or s.R.get('soon')): t=min(t,max(s.lo,s.t0+(s.R.get('soon') or 2.5)))
        s.ev.setdefault(key,round(t,3)); return t
    def Ts(s,key,lo=.10,hi=.80,gap=.42,early=.08):
        """the seconds of the entries of a list, in order"""
        V=s.o[key]; n=len(V); A=s.at.get(key); t=[s.find(A[i] if isinstance(A,list) and i<len(A) else v) for i,v in enumerate(V)]
        for i in range(n):      # only what rises counts
            if t[i] is not None and any(u is not None and u>=t[i] for u in t[:i]): t[i]=None
        P_=[(-1,s.a+lo*(s.b-s.a)-.01)]+[(i,u) for i,u in enumerate(t) if u is not None]+[(n,max(s.a+hi*(s.b-s.a),max([u for u in t if u is not None] or [0])+gap))]
        if all(u is None for u in t): t=[s.a+(lo+(hi-lo)*(i+.0)/max(1,n-1 if n>1 else 1))*(s.b-s.a) for i in range(n)]
        else: t=[u if u is not None else float(np.interp(i,[p[0] for p in P_],[p[1] for p in P_])) for i,u in enumerate(t)]
        t=[min(max(u-early,s.lo),s.hi) for u in t]
        if t and not s.ev: t[0]=min(t[0],max(s.lo,s.t0+(s.R.get('soon') or 2.5)))
        for i in range(1,n): t[i]=max(t[i],t[i-1]+min(gap,max(.16,(s.hi-s.lo)/max(1,n))))
        s.ev[key]=[round(float(u),3) for u in t]; return t
# ---------------------------------------------------------------- the colours
def lch(c):
    from vpf.g import rgb2lch
    v=np.array([int(c[i:i+2],16) for i in (1,3,5)],float)/255.; q=rgb2lch(v); return float(q[0]),float(q[1]),float(q[2])
def tint_(own,by,keep=.72):
    """the skill's own colour takes the hue of the person's colour and keeps (nearly) its own brightness, so that the light still fits"""
    L0,C0,_=lch(own); L1,C1,h1=lch(by); C=min(.20,max(C0*.8,min(C1,C0*1.5+.03))) if C1>.02 else C1; return hx(L0*keep+L1*(1-keep),C,h1)
def two_(F,P):
    """the person's two colours, or None = the skill's own"""
    c=(P.get('design') or {}).get('colours') or F.D.get('tint') or 'own'
    if isinstance(c,str) and c in('own','skill',''):      # the skill's own colours; an even seed (the second storyboard) takes its second pair, unless "skill" is asked for
        q=getattr(F.sk,'second',None); return (list(q)*2)[:2] if q and c!='skill' and int((P.get('design') or {}).get('seed',0))%2==0 and int((P.get('design') or {}).get('seed',0))>0 else None
    if c=='footage': return [F.col.second,F.col.other[2]] if not F.faceless else None
    q=re.findall(r'#[0-9a-fA-F]{6}',str(c))
    if not q: raise Bad('"colours": own, footage, or one to three like ["#0B2A4A","#F2B25C"]')
    return (q*2)[:3] if len(q)>1 else [q[0],q[0]]
def said_(p):
    """when the last word of a picture is said (None: none of its words is said)"""
    t=[]
    for k,v in p.o.items():
        for x in (v if isinstance(v,list) else [v]):
            if isinstance(x,str) and norm(x):
                u=p.find(x)
                if u is not None: t.append(u)
    for v in p.at.values():
        for x in (v if isinstance(v,list) else [v]):
            u=p.find(x) if isinstance(x,str) else None
            if u is not None: t.append(u)
    return max(t) if t else None
class Film_(Film):
    two=None
    def tint(s,own,i=0,keep=.72): return own if not s.two else tint_(own,s.two[min(i,len(s.two)-1)],keep)
def seed_of(D): return int(hashlib.sha1(' '.join(w['w'] for w in D['words'][:40]).encode()).hexdigest()[:8],16)
def film(path):
    """the plan films/a.json -> the film"""
    P=json.load(open(path,encoding='utf8')); base=os.path.dirname(os.path.abspath(path)); vo=os.path.join(base,P.get('voice','my.json'))
    if not os.path.exists(vo): raise Bad('"voice" names the file that `run.py listen` made, for example "my.json"')
    D=json.load(open(vo,encoding='utf8')); SK=SKL.load(P.get('skill') or D.get('skill') or ''); G=P.get('design') or {}; sd=int(G.get('seed',0))*7919+seed_of(D)
    if P.get('own'): SKL.own(SK,os.path.join(base,P['own']))
    PI=SK.PICS; F=Film_(vo,font=SK.font,style=SK.style,rs=float(G.get('rs') or min(SK.rs,SK.rs*float(os.environ.get('E1_SIZE','1'))))); F.sd=sd; F.design=G; F.plan_=P; F.sk=SK; F.fam=F.kind=SK.fam; F.two=two_(F,P); ac=SK.accent; F.accent=ac(F) if callable(ac) else F.tint(ac,1,.85) if ac else None; F.col.shade=getattr(SK,'shade',None) or F.col.shade
    if getattr(SK,'cream',None): F.cream=SK.cream
    S_=parts(F.words); F.parts_=S_; L=[Pic(F,S_,d,i,PI) for i,d in enumerate(P.get('pictures') or [])]; L.sort(key=lambda p:p.a); F.pics=L; F.warn=[]
    if not L: raise Bad('the plan has no pictures')
    for p,q in zip(L,L[1:]):
        if q.s0<=p.s1: raise Bad('the pictures "%s" and "%s" stand on the same sentence %d'%(p.n,q.n,q.s0))
    for p in L: F.warn+=['picture %d (%s, sentence %s): %s'%(p.i+1,p.n,p.d.get('s'),b) for b in p.bad]
    getattr(SK,'test',None) and SK.test(F,L)      # things and places that nobody knows are said before anything is drawn
    for i,p in enumerate(L):
        for q in L[max(0,i-1):i]:
            if q.n==p.n: F.warn.append('picture %d and %d are both "%s", one after the other: take another kind for one of them'%(q.i+1,p.i+1,p.n))
        far=[q for q in L[:max(0,i-1)] if q.n==p.n and p.a-q.b<35.]
        if far: F.warn.append('"%s" stands at %.0f s and again at %.0f s: take another kind of picture'%(p.n,far[-1].a,p.a))
    T25=SK.fam=='2.5D'; first=0. if F.faceless else SK.first; lead=getattr(SK,'lead',.95 if T25 else .85)
    # which pictures follow each other without him between them
    runs=[]
    for i_,p in enumerate(L):
        p.t0=max(first,p.a-lead) if not F.faceless or p is not L[0] else 0.
        p.said=said_(p)
        if i_: q=L[i_-1]; p.t0=max(p.t0,min(q.b+.06,p.a-.45),min(q.said+.95,p.a-.05) if q.said is not None else 0.)      # the last word of the sentence before is still seen in its picture, and what it brings has a second to be looked at
        if runs and SK.run>1 and (F.faceless or p.t0-runs[-1][-1].b<2.4) and len(runs[-1])<SK.run and not(p.R.get('him') and any(q.R.get('him') for q in runs[-1])) and not(p.R.get('alone') or runs[-1][-1].R.get('alone')): runs[-1].append(p)
        else: runs.append([p])
    seen=0.
    for i,R in enumerate(runs):
        nx=runs[i+1][0] if i+1<len(runs) else None; gone=0. if F.faceless else R[-1].b-seen; near=nx is not None and (F.faceless or nx.t0-R[-1].b<(1.45 if gone>6. else 2.0)); R[-1].near=near
        if not near or any(p.R.get('him') for p in R): seen=R[-1].b+(0. if near else 1.)      # he should come back every 8 to 10 seconds
        for a,b in zip(R,R[1:]):      # a picture that would be too short gets a little of the next one's time
            if b.t0-a.t0<a.R['least']: b.t0=max(b.t0,min(b.a-.05,a.t0+a.R['least']))
            a.end=b.t0
        e=R[-1]
        if nx is not None and near and nx.t0-e.t0<e.R['least']: nx.t0=max(nx.t0,min(nx.a-.05,e.t0+e.R['least']))
        e.end=(nx.t0 if near else max(e.b+.05,min(max(e.b,(e.said or 0.)+1.),nx.t0-2.6),min(e.b+1.,e.t0+e.R['least'],nx.t0-2.9))) if nx is not None else (F.dur if F.dur-e.b<2.2 or F.faceless else max(e.b+.05,min(e.b+1.,e.t0+e.R['least'])))
        for p in R: p.lo=p.t0+(1.0 if T25 else .8) if p.t0>0 else .15; p.hi=max(p.lo+.1,min(p.end-(1.15 if p.R.get('out') else 1.25 if p.end>=F.dur-.05 else .70),p.b+.2))
        for p in R:
            z=p.end-p.t0; mn=p.R.get('least',2.5)
            if z<mn-.05: F.warn.append('picture %d (%s, sentence %s) is seen only %.1f s and needs %.1f: give it two sentences ("s":"%d-%d")%s'%(p.i+1,p.n,p.d.get('s'),z,mn,p.s0,min(len(S_),p.s1+1),'' if F.faceless else ' or leave him there'))
            if p.R.get('him') and F.faceless: raise Bad('"%s" shows the speaker: there is only a voice. Take another picture'%p.n)
    if not F.faceless:      # how long is he not seen?
        a=None
        for R in runs:
            for p in R:
                if p.R.get('him'): a=None; continue
                a=p if a is None else a
                if p is R[-1] and not p.near:
                    if p.end-a.t0>11.: F.warn.append('from %.1f to %.1f s he is not seen (more than 11 s): leave out the picture of one sentence in between, or take one that shows him (%s)'%(a.t0,p.end,', '.join(n for n,q in PI.items() if q.get('him'))))
                    a=None
    if F.faceless and SK.fam=='2D' and L: L[0].t0=-.9      # a drawn film without a speaker: its first picture has already begun when the film begins
    F.runs=runs; from .turns import soft
    sf=lambda q:q if q is not None else (soft(16),1.0)
    for i,R in enumerate(runs):
        mk=(R[0].R.get('place') or SK.place)(F,R,i); nx=runs[i+1][0] if i+1<len(runs) else None; e=R[-1]; last=e.end>=F.dur-.01; near=e.near; tn=sf(SK.turn(F,i) if callable(SK.turn) else SK.turn); it=R[0].R.get('wet') or sf(SK.into(F,i) if callable(SK.into) else SK.into)
        t1=F.dur+1 if last else nx.t0+tn[1] if near else e.end+mk.back; mk.R=R; mk.k=i; mk.t1=t1; mk.go_in=i>0 and runs[i-1][-1].near; mk.go_out=near or last
        F.shoot(mk,max(0.,R[0].t0),t1,mk.y,into=tn[1] if near and not last else 0.,soak=tn[0] if near and not last else None,**(dict(wet=(None,soft(16)),turn=1.0) if mk.him and mk.far else {} if mk.him else dict(wet=it[0],turn=it[1])))
    say(F,P); nm=os.path.splitext(os.path.basename(path))[0]; q=dict(P); q.pop('keys',None); hs=hashlib.sha1((json.dumps(q,sort_keys=True)+str(os.path.getmtime(vo))).encode()).hexdigest()[:8]; ef=lambda k:os.path.join(base,'.%s.%s.%d.ev'%(nm,hs,k))
    def built(mk):      # a place is there: its events are known (for the sounds)
        if hasattr(mk,'R') and not os.path.exists(ef(mk.k)): t='%s.%d'%(ef(mk.k),os.getpid()); f=open(t,'w'); json.dump({str(p.i):p.ev for p in mk.R},f); f.close(); os.replace(t,ef(mk.k))
    def events():
        o={}
        for q in F.shots:
            mk=q['mk']
            if not os.path.exists(ef(mk.k)): F.stage(q)
            o.update(json.load(open(ef(mk.k))))
        return o
    F.built,F.events=built,events; return F
def say(F,P):
    """the subtitles, and which word stands out"""
    W=F.words; K=[x for x in (P.get('keys') or [])]; hot=set()
    for k in K:
        q=[x for x in str(k).split() if norm(x)]
        for i in range(len(W)-len(q)+1):
            if q and all(like(a,W[i+j]['w'])>=.86 for j,a in enumerate(q)): hot|=set(range(i,i+len(q)))
    C=[]; since=9
    for i,j in lines(W,F.tall):
        ks=[n for n in range(i,j) if n in hot]
        if not K and not ks:      # nobody chose: the longest word of every second line
            c=[n for n in range(i,j) if norm(W[n]['w']) not in STOP and len(norm(W[n]['w']))>=6]; since+=1
            if c and since>1: ks=[max(c,key=lambda n:len(norm(W[n]['w'])))]; since=0
        C.append([(W[n]['w'],W[n]['a'],W[n]['b'],n in ks) for n in range(i,j)])
    F.CAPS=C; F._win=None; F.SPEC=[' '.join(('[%s]' if q[3] else '%s')%q[0].replace(' ','~') for q in L) for L in C]
