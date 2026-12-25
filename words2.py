"""Two or three transcriptions of the same voice against each other. A film was made about a wrong word once ("cagsi meesid" instead of "lacag sameysid"): one listening is not enough"""
import re,difflib,unicodedata
from collections import defaultdict
def read(p):
    t=open(p,encoding='utf8',errors='replace').read().replace('\r',''); o=[]
    for m in re.finditer(r'(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)[^\n]*\n(.*?)(?=\n\s*\n|\Z)',t,re.S):
        g=m.groups(); f=lambda q:int(q[0])*3600+int(q[1])*60+int(q[2])+int(q[3].ljust(3,'0')[:3])/1000; o.append((f(g[:4]),f(g[4:8]),' '.join(g[8].split())))
    return o
def key(w):
    """spelling that sounds the same becomes the same: doubled letters, w/y glides, endings of the person"""
    w=re.sub(r"[^a-z0-9]",'',unicodedata.normalize('NFKD',w.lower())); w=re.sub(r'(.)\1+',r'\1',w); return re.sub(r'(ayso|eyso|aysid|eysid|aso|eso)$','ays',w).replace('aw','ow').replace('laki','laki').replace('lakin','lakin')
def near(a,b): a,b=key(a),key(b); return 1. if a==b else difflib.SequenceMatcher(None,a,b).ratio()
def align(A,B):
    """word by word; a gap costs"""
    n,m=len(A),len(B); D=[[0.]*(m+1) for _ in range(n+1)]
    for i in range(n+1):
        for j in range(m+1):
            if i or j: D[i][j]=min(([D[i-1][j]+.62] if i else [])+([D[i][j-1]+.62] if j else [])+([D[i-1][j-1]+1.15*(1-near(A[i-1],B[j-1]))] if i and j else []))
    i,j=n,m; o=[None]*n
    while i and j:
        if abs(D[i][j]-(D[i-1][j-1]+1.15*(1-near(A[i-1],B[j-1]))))<1e-9: o[i-1]=B[j-1]; i-=1; j-=1
        elif abs(D[i][j]-(D[i-1][j]+.62))<1e-9: i-=1
        else: j-=1
    return o
def vote(P_,out):
    L=[read(p) for p in P_]; T=[[w for _,_,s in q for w in s.split()] for q in L]; k=max(range(len(T)),key=lambda i:sum(near(w,x) if x else 0 for j in range(len(T)) if j!=i for w,x in zip(T[i],align(T[i],T[j])))/max(1,len(T[i]))); base=T[k]; others=[align(base,T[j]) for j in range(len(T)) if j!=k]; res=list(base); unsure=[]
    for i,w in enumerate(base):
        q=[o[i] for o in others]; agree=sum(x is not None and near(w,x)>=.60 for x in q)
        if agree>=max(1,(len(q)+1)//2): continue
        c=[x for x in q if x]; pair=next((x for a,x in enumerate(c) if any(near(x,y)>=.60 for y in c[a+1:])),None)
        if pair: res[i]=pair; unsure.append((i,w,'-> '+pair+' (two others say so)'))
        else: unsure.append((i,w,'? others: '+' / '.join(x or '-' for x in q)))
    n=0; S=[]; w_at={}
    for a,b,s in L[k]:
        m=len(s.split()); [w_at.__setitem__(n+j,a+(b-a)*j/max(1,m)) for j in range(m)]; S.append((a,b,' '.join(res[n:n+m]))); n+=m
    f=lambda t:'%02d:%02d:%02d,%03d'%(int(t//3600),int(t//60%60),int(t%60),int(round(t%1*1000))%1000)
    open(out,'w',encoding='utf8').write(''.join('%d\n%s --> %s\n%s\n\n'%(i+1,f(a),f(b),s) for i,(a,b,s) in enumerate(S)))
    print('BEST LISTENING: %s'%P_[k]); print('\n'.join('  NOT SURE  %5.1f s  "%s" %s'%(w_at.get(i,0),w,x) for i,w,x in unsure) or '  all agree'); print('wrote '+out+'\nREAD every sentence as a listener: does it say something that a person would say, and does it fit the sentence before? A word marked ? that carries the meaning: listen again (one more transcription), or ask the person about this ONE word. Never draw a word that is not sure.'); print('\n'.join('  '+s for _,_,s in S)); return 0
