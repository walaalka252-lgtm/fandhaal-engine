"""python3 see.py films/a.json OUT.jpg [numbers of pictures]   draws every ready picture of a plan, once in the middle and once at its end: LOOK at it"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def moments(p): m=p.t0+.62*(p.end-p.t0); return [m,p.end-.30]
def one(a):
    import cv2; cv2.setNumThreads(1); from roll import load; path,k,ts,rs=a; M=load(path); F=M.F; F.rs=rs; o=[]
    for t in ts: f=F.frame(int(round(t*F.fps))); o.append(f)
    return k,o
def draw(path,only=None,rs=.6,w=None,ts=None):
    from multiprocessing import get_context; from roll import load; M=load(path); F=M.F; J=[(path,i,ts[i] if ts else moments(p),rs) for i,p in enumerate(F.pics) if not only or i+1 in only]
    with get_context('spawn').Pool(max(1,min(2,os.cpu_count() or 1,int(os.sysconf('SC_AVPHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')/1.8e9))),maxtasksperchild=4) as P: R=dict(P.map(one,J,chunksize=1))
    return F,R
def main():
    import cv2,numpy as np; path,out=sys.argv[1:3]; only=[int(x) for x in sys.argv[3:]]; F,R=draw(path,only); tall=F.tall; w=300 if tall else 620; o=[]
    for i,L in sorted(R.items()):
        p=F.pics[i]; c=[]
        for f,t in zip(L,moments(p)): g=cv2.resize(f,(w,int(w*F.H/F.W)),interpolation=cv2.INTER_AREA); c.append(g)
        q=np.hstack(c); b=np.full((26,q.shape[1],3),24,np.uint8); cv2.putText(b,'%d  %s  sentence %s  %.1f-%.1f s'%(i+1,p.n,p.d.get('s'),p.t0,p.end),(8,18),0,.5,(230,230,230),1,cv2.LINE_AA); o.append(np.vstack([b,q]))
    n=4 if tall else 2; o+=[np.zeros_like(o[0])]*((-len(o))%n); cv2.imwrite(out,np.vstack([np.hstack(o[a:a+n]) for a in range(0,len(o),n)]),[1,88]); print('LOOK AT',out)
    for q in F.warn: print('CHANGE  ',q)
if __name__=='__main__': main()
