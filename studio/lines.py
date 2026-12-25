"""The subtitles by themselves: the words parted at the breaths, one word of every second line stands out. F.say([...]) in the film file replaces them"""
import re
STOP=set('oo iyo ama waa waxa waxaa waxay waxuu wuxuu wuxu in inuu inay inaad inaan ay uu aan aad u ka ku la si ah eh ee e ayaa ayay ayuu ayaad ayaan baa buu bay baad marka markaa hadda haddii hadii kale mid kuu kaa laga lagu loo isla kasta ma maxaa maxay waad waan wuu way isku iska ilaa sida sidaa sidaas taas kaas tan kan kani tani dadka the a an of to and or is are in on for you your that this it with be we'.split())
CONJ=set('oo iyo ama laakiin lakiin laakin in inuu inay inaad inaan haddii hadii marka markaad markuu markay kadib kaddib ee si sida ilaa waa waxaa waxay wuxuu waxuu because and but so that when if or'.split())
norm=lambda x:re.sub(r"[^\w%$]",'',x.lower().replace("'",''))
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
def lines(words,tall):
    """the subtitles: 2 to 4 words upright, up to 38 letters across"""
    f=_breath(words); L=lambda i,j:sum(len(w['w']) for w in words[i:j])+j-i-1; return _cuts(words,5.,20.,13.,lambda i:f(i)*.9,L,24) if tall else _cuts(words,12.,40.,27.,lambda i:f(i)*.9,L,46)
def calm(W,q,tall):
    """a line whose last word would be gone at once is joined with the next one (or the one before), as long as it still fits"""
    L=lambda i,j:sum(len(w['w']) for w in W[i:j])+j-i-1; hard=27 if tall else 48; q=list(q); n=0
    end=lambda w:w['w'].rstrip('"”)')[-1:] in '.?!…'
    stand=lambda k:(W[q[k+1][0]]['a']-.06 if k+1<len(q) else W[-1]['b']+.4)-W[q[k][1]-1]['a']-.20
    while n<len(q):
        i,j=q[n]
        if stand(n)<.30:
            if n+1<len(q) and L(i,q[n+1][1])<=hard and not end(W[j-1]) and W[j-1]['w'][-1:] not in ',;:': q[n:n+2]=[(i,q[n+1][1])]; continue
            if n and L(q[n-1][0],j)<=hard and not end(W[i-1]): q[n-1:n+1]=[(q[n-1][0],j)]; n=max(0,n-1); continue
        n+=1
    return q
def auto(F):
    C=[]; since=9; W=F.words
    for i,j in calm(W,lines(W,F.tall),F.tall):
        ks=[]; c=[n for n in range(i,j) if norm(W[n]['w']) not in STOP and len(norm(W[n]['w']))>=6]; since+=1
        if c and since>1: ks=[max(c,key=lambda n:len(norm(W[n]['w'])))]; since=0
        C.append([(W[n]['w'],W[n]['a'],W[n]['b'],n in ks) for n in range(i,j)])
    F.CAPS=C; F._win=None; F.SPEC=[' '.join(('[%s]' if q[3] else '%s')%q[0].replace(' ','~') for q in L) for L in C]
