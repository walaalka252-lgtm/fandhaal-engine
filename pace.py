"""python3 pace.py FILM.mp4 [limit]: how fast the picture moves. Prints the seconds in which more than half of the picture moves faster than `limit` (widths of the film a second). Calm film: under .60; a cut or a flash counts once"""
import sys,cv2,numpy as np
def run(p,lim=.60,w=192):
    c=cv2.VideoCapture(p); fps=c.get(5) or 30; a=None; o=[]; n=0; L=max(c.get(3),1)
    while True:
        ok,im=c.read()
        if not ok: break
        g=cv2.cvtColor(cv2.resize(im,(w,int(w*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
        if a is not None: f=cv2.calcOpticalFlowFarneback(a,g,None,.5,4,21,3,5,1.1,0); m=np.hypot(f[...,0],f[...,1]); t=cv2.blur(np.abs(cv2.Laplacian(g,cv2.CV_32F)),(9,9)); k=t>np.percentile(t,40); o.append((n/fps,float(np.percentile(m[k],60))/w*fps,float(np.abs(g.astype(np.float32)-a).mean())))
        a=g; n+=1
    return np.array(o)
if __name__=='__main__':
    o=run(sys.argv[1],); lim=float(sys.argv[2]) if len(sys.argv)>2 else .60; v=o[:,1]; k=v>lim; i=0; out=[]
    while i<len(v):
        if k[i]:
            j=i
            while j+1<len(v) and (k[j+1] or (j+2<len(v) and k[j+2])): j+=1
            out.append('%.2f-%.2f (%.1f)'%(o[i,0],o[j,0],v[i:j+1].max())); i=j+1
        else: i+=1
    print('fastest %.2f | mean %.2f | too fast: %s'%(v.max(),v.mean(),', '.join(out) or 'nothing'))
