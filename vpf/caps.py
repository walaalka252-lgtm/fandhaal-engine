"""Subtitles in the hand of each world: small, calm, one word of the line stands out."""
from .g import *
from .words import STOP,norm
WEAK=STOP|{'waxa','hor','dib','aad'}
def lines(W,skip,keys,maxch,gap=.45):
    """W words, skip = indexes that the scenes already write, keys = indexes that stand out. -> [[words]]"""
    L=[]; cur=[]
    def close():
        nonlocal cur
        if cur: L.append(cur)
        cur=[]
    for i,w in enumerate(W):
        if i in skip: close(); continue
        n=sum(len(q['w'])+1 for q in cur); mx=maxch if not isinstance(maxch,list) else min(maxch[i],maxch[cur[0]['i']]) if cur else maxch[i]
        if cur and (w['a']-cur[-1]['b']>gap or n+len(w['w'])>mx or re.search(r'[.!?…]$',cur[-1]['w']) or (re.search(r'[,;:]$',cur[-1]['w']) and n>mx*.45)):
            t=[]
            while len(cur)>2 and norm(cur[-1]['w']) in WEAK and w['a']-cur[-1]['b']<.25 and not re.search(r'[.,!?…]$',cur[-1]['w']): t.insert(0,cur.pop())
            close(); cur=t
        cur.append(dict(w,i=i))
    close(); o=[]
    for l in L:
        inner=(l[0]['i']-1 in skip) or (l[-1]['i']+1 in skip)
        if inner and (len(l)<2 or sum(len(q['w']) for q in l)<6): continue
        o.append(l)
    for l in o:
        for q in l: q['k']=q['i'] in keys
    return o
def draw(w,L,t,cx,y,maxw,size,al=1.0,on_pic=True,cloud=False):
    P_=w.P; S=G.S; st=w.caps
    for j,l in enumerate(L):
        a=l[0]['a']-.06; nx=L[j+1][0]['a']-.06 if j+1<len(L) else 1e9; e=min(nx,l[-1]['b']+.75)
        if not a<=t<e: continue
        out=1-P(t,e-.14,.14,LIN); wh='#FFFFFF' if on_pic or w.dk else P_.tx; ac=P_.ac if (w.dk or not on_pic) else P_.ac2; dk_=P_.k0 if w.dk else hx(.16,.02,P_.h1); f0=w.small; items=[]
        for q in l:
            k=q['k']; f=(w.alt if (k and st=='ital' and w.alt) else w.big if (k and st=='bold') else f0); z=size*(1.14 if k and st=='ital' and w.alt else 1.06 if k and st=='bold' else 1.); tx=q['w'].strip('“”"'); items.append((tx,f,z,k,q['a'],q['b'],tw(tx,f,z,-.005)))
        sp=size*.27; pad=size*.24 if st=='pill' else 0; tot=sum(i[6] for i in items)+sp*(len(items)-1)+pad*2*sum(1 for i in items if i[3]); z=min(1.,maxw/tot); w.flush(); cv=w.cv; cv.save(); cv.translate(cx-tot*z/2,y); cv.scale(z,z); X=0
        if cloud: g_=P(t,a,.35,LIN)*out*al; cv.drawRRect(rr(-size*.45,-size*.98,tot+size*.9,size*1.42,size*.7),fill(dk_,.50*g_,MaskFilter=bmask(size*.40)))
        if not on_pic and not w.dk: g_=P(t,a,.3,LIN)*out*al; cv.drawRRect(rr(-size*.35,-size*.92,tot+size*.7,size*1.30,size*.6),fill(P_.at(1.),.80*g_,MaskFilter=bmask(size*.30)))
        for i,(tx,f,fs,k,t0,t1,ww) in enumerate(items):
            e_=P(t,t0-.05,.34,ENTER); A=e_*out*al; x0=X
            if k and st=='pill':
                pw=ww+2*pad; g=P(t,t0-.05,.45,ENTER); A>0 and cv.drawRRect(rr(X,-size*.86,pw*g,size*1.20,size*.26),fill(ac,A)); X+=pad
            if A>.003:
                dim=.62 if st=='glow' and t>t1+.12 and not k else 1.; c=(dk_ if st=='pill' else ac if st in('ital','glow','bold') else wh) if k else wh; p=tpath(tx,f,fs,X,(1-e_)*size*.30,'l',-.005)
                if not (k and st=='pill'): cv.drawPath(p,fill(dk_ if (on_pic or w.dk) else '#FFFFFF',.62*A,MaskFilter=bmask(size*.16))); cv.drawPath(p,fill(dk_ if (on_pic or w.dk) else '#FFFFFF',.40*A,MaskFilter=bmask(size*.05)))
                if st=='glow' and k: cv.drawPath(p,fill(ac,.45*A,MaskFilter=bmask(size*.22),BlendMode=PLUS))
                cv.drawPath(p,fill(c,A*dim))
                if k and st=='line': u=np.linspace(0,1,30); g=P(t,t0+.08,max(.45,t1-t0),SOFT); q=trim(poly(np.c_[X-3+(ww+6)*u,size*.24+size*.07*np.sin(u*3+.5)-size*.05*u]),0,g); cv.drawPath(q,stroke(dk_,size*.17,.4*A,MaskFilter=bmask(size*.08))); cv.drawPath(q,stroke(ac if P_.two else P_.gl if w.dk else ac,size*.095,A))
            X+=ww+(pad if k and st=='pill' else 0)+sp
        cv.restore()
