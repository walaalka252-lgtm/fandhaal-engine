#!/usr/bin/env python3
"""python3 motion.py FILM.mp4 [--film films/a.py] [--sheet out]: looks at the film WHILE IT MOVES, every frame of it.
How fast the picture moves, how long it is out of focus, where it jumps, where it stands dead still. --sheet draws every way from one picture to the next, ten pictures a second"""
import sys,os,argparse
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import cv2,numpy as np
LIM=dict(speed=1.10,jump=2.6,blur=.28)
KEPT={'2D':dict(speed=1.60,blur=8.),'2.5D':dict(speed=2.70,blur=8.),'3D':dict(speed=1.10,blur=14.)}      # measured in the eleven kept films: drawn 0.9-2.1, from above 1.5-2.9 (short, between two things), places 0.5-1.25; one blur in so many seconds
def limit(F):
    k=[KEPT[q] for q in (getattr(F,'kind',None) or F.D.get('kind') or '3D').split('+') if q in KEPT] or [KEPT['3D']]; return dict(speed=max(q['speed'] for q in k),blur=max(2,int(round(F.dur/min(q['blur'] for q in k)))))
       # widths of the film a second; how much more than its neighbours one frame may move; sharpness against the film's own
def frames(p,w=216):
    c=cv2.VideoCapture(p); fps=c.get(5) or 30; o=[]
    while True:
        ok,im=c.read()
        if not ok: break
        o.append(cv2.resize(im,(w,int(w*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA))
    return o,fps
def measure(L,fps):
    """speed (widths a second, of the part that has edges), difference to the frame before, sharpness; without the lowest third of the middle where the subtitles stand"""
    S=[];D=[];Z=[];a=None
    for im in L:
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); h,w=g.shape; g=g[:int(h*.76)]
        l=np.abs(cv2.Laplacian(g,cv2.CV_32F)); Z.append(float(np.percentile(l,92)))
        if a is None: S.append(0.);D.append(0.)
        else:
            f=cv2.calcOpticalFlowFarneback(a,g,None,.5,4,25,3,5,1.1,0); m=np.hypot(f[...,0],f[...,1]); k=cv2.blur(l,(9,9)); k=k>np.percentile(k,45); S.append(float(np.percentile(m[k],70))/w*fps); D.append(float(np.abs(g.astype(np.float32)-a).mean()))
        a=g
    return np.array(S),np.array(D),np.array(Z)
def runs(k,gap=2,least=1):
    o=[];i=0;n=len(k)
    while i<n:
        if k[i]:
            j=i
            while j+1<n and k[j+1:j+1+gap].any(): j+=1
            if j-i+1>=least: o.append((i,j))
            i=j+1
        else: i+=1
    return o
def report(p,src=None):
    """src = the footage: a cut that was in it already is not a jump of the film"""
    L,fps=frames(p); S,D,Z=measure(L,fps); s=np.convolve(S,np.ones(3)/3,'same'); n=len(S)
    ref=np.array([np.percentile(Z[max(0,i-int(1.6*fps)):i+int(1.6*fps)],85) for i in range(n)]); bl=[(a/fps,(b+1)/fps) for a,b in runs(Z<ref*.45,3,3)]
    fast=[(a/fps,(b+1)/fps,float(s[a:b+1].max())) for a,b in runs(s>LIM['speed'],3,3)]
    J=[i/fps for i in range(2,n-2) if D[i]>5 and D[i]>LIM['jump']*max(D[i-1],D[i+1],.6)]
    if src and J:
        c=cv2.VideoCapture(src); g=c.get(5) or fps; w_=lambda im:cv2.resize(im,(96,170),interpolation=cv2.INTER_AREA).astype(np.float32)
        def cut(t):
            for n_ in range(max(1,int(t*g)-2),int(t*g)+3):
                c.set(1,n_-1); a,A=c.read(); b,B=c.read()
                if a and b and float(np.abs(w_(A)-w_(B)).mean())>5: return True
            return False
        J=[t for t in J if not cut(t)]
    still=[(a/fps,(b+1)/fps) for a,b in runs(D<.06,1,int(1.2*fps))]
    return dict(L=L,fps=fps,S=s,D=D,Z=Z,blur=bl,fast=fast,jump=J,still=still)
def show(r,name=''):
    f=lambda q:', '.join(q) or 'none'; print('%s  %.1f s'%(name,len(r['S'])/r['fps'])); print('  speed: middle %.2f, fastest %.2f widths/s | faster than %.2f: %s'%(np.median(r['S']),r['S'].max(),LIM['speed'],f(['%.1f-%.1f s (%.1f)'%q for q in r['fast']])))
    print('  out of focus: %d times, %.1f s in all: %s'%(len(r['blur']),sum(b-a for a,b in r['blur']),f(['%.1f-%.1f'%q for q in r['blur']]))); print('  jumps: %s | dead still: %s'%(f(['%.2f'%q for q in r['jump']]),f(['%.1f-%.1f'%q for q in r['still']])))
def ways(F):
    """every way from one picture to the next as (from, to, how, touches the speaker). how = camera, cut, or the name of the turn"""
    nm=lambda f:'water' if isinstance(f,(tuple,list)) or f is None else getattr(f,'__qualname__','own').split('.')[0]; o=[]; sh=F.shots
    for i,q in enumerate(sh):
        S=F.stage(q); him=getattr(S,'him',None) is not None; L=getattr(getattr(S,'path',None),'L',None) if him else None; fr=getattr(S,'_fr',None)
        if q['a']>.01 and not q['frm']:
            if q['wet'][0]: o.append((q['a'],q['a']+q['turn'],nm(q['wet'][0]),not F.faceless))
            elif not him: o.append((q['a'],q['a']+.85,'haze',not F.faceless))
        if L: o+=[(g[0],g[0]+g[1],'camera',True) for j,g in enumerate(L) if (g[2] is fr or (L[j-1][2] is fr if j else (q['a']>.01 and not q['frm'] or q['a']<=0)))]
        if q['b']<F.dur-.05:
            if q['into']:
                nx=F.stage(sh[i+1]) if i+1<len(sh) else None; full=bool(nx is not None and getattr(nx,'him',None) is not None and getattr(nx,'path',None) and hasattr(nx,'_fr') and getattr(nx.path,'a',None) is nx._fr and (not nx.path.L or nx.path.L[0][0]>q['b']-.05)); o.append((q['b']-q['into'],q['b'],'cut' if q['into']<.1 else nm(q['soak']),full))
            elif q['wet'][1]: o.append((q['b']-q['turn'],q['b'],nm(q['wet'][1]),not F.faceless))
            elif not him: o.append((q['b']-.85,q['b'],'haze',not F.faceless))
    return sorted(set(o))
BLUR=('soft','lens','haze')
def judge(F,W,r=None):
    """what the owner of Fandhaal sent back: a blur over the speaker's face, ways of half a second, one way used again and again, too many places"""
    o=[]; lim=limit(F)
    for a,b,h,face in W:
        if h=='cut': o.append('%.1f s: a hard cut. Let the camera go there, or open the next picture out of a thing (circle)'%a)
        elif face and h in BLUR: o.append('%.1f s: "%s" goes over the speaker. He must never be blurred: put S.screen(…) into the place and let the camera draw back from him (S.go), or circle(at)'%(a,h))
        elif h=='camera' and b-a<1.9: o.append('%.1f s: the camera leaves or reaches the speaker in %.1f s. Take 2.0 to 2.6 s'%(a,b-a))
        elif h!='camera' and b-a<1.0: o.append('%.1f s: "%s" takes %.1f s. Take 1.1 to 1.5 s'%(a,h,b-a))
    n=sum(h in BLUR for _,_,h,_ in W)
    if not F.faceless and n>lim['blur']: o.append('%d blurs in one film: at most %d. Stay in one place and let the camera travel'%(n,lim['blur']))
    P_=len(F.shots); m=max(2,int(round(F.dur/6.5)))
    if P_>m: o.append('%d places in %.0f s: at most %d. Two sentences can live in one place; what changes is the thing, not the place'%(P_,F.dur,m))
    if r:
        o+=['%.1f-%.1f s: the picture runs (%.1f widths a second, at most %.1f): give this move more time or less way'%(*q,lim['speed']) for q in r['fast'] if q[2]>lim['speed']]+['%.2f s: the picture jumps'%q for q in r['jump']]+['%.1f-%.1f s: nothing moves at all'%q for q in r['still']]
        if not F.faceless and len(r['blur'])>lim['blur']: o.append('the picture is out of focus %d times'%len(r['blur']))
    return o
def sheet(r,ways,out):
    """every way as one row: from .3 s before it to .3 s after it, ten a second"""
    L,fps=r['L'],r['fps']; rows=[]; m=20
    for a,b,*_ in ways:
        q=[]; st=max(.1,(b-a+.6)/m)
        for i in range(m):
            t=a-.3+i*st; n=int(round(t*fps)); im=L[min(max(n,0),len(L)-1)].copy() if t<=b+.35 else np.zeros_like(L[0]); im=cv2.resize(im,(120,int(120*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(im,'%.1f'%t,(3,13),0,.42,(0,0,0),3); cv2.putText(im,'%.1f'%t,(3,13),0,.42,(255,255,255),1); q.append(im)
        rows.append(np.hstack(q))
    if rows: cv2.imwrite(out,np.vstack(rows),[1,88]); print('LOOK AT',out)
if __name__=='__main__':
    A=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('mp4',nargs='+'); o=A.parse_args()
    for p in o.mp4: show(report(p),p)
