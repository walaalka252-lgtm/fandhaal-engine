#!/usr/bin/env python3
"""python3 beside.py films/a.py OUT.jpg 3.4 8.1 13 21 --ref 08-titanic-3D 09-dukaan-3D
above: pictures from the kept films (refs/), below: yours, at the same size. LOOK at it after every round"""
import sys,os,argparse; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
def main():
    import cv2,numpy as np; from roll import load
    A=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('film'); A.add_argument('out'); A.add_argument('at',nargs='+',type=float); A.add_argument('--ref',nargs='+',default=['08-titanic-3D']); o=A.parse_args()
    M=load(o.film); L=[M.frame(int(round(t*M.F.fps)))[...,:3] for t in o.at]; tall=M.H>M.W; z=(576,1024) if tall else (1060,596); n=4 if tall else 2; L=[cv2.resize(q,z,interpolation=cv2.INTER_AREA) for q in L]
    R=[]
    for r in o.ref:
        p=os.path.join(HERE,'refs',os.path.basename(r).replace('.jpg','')+'.jpg')
        if not os.path.exists(p): raise SystemExit('no such sheet: %s. There are: %s'%(r,' '.join(sorted(f[:-4] for f in os.listdir(os.path.join(HERE,'refs')) if f.endswith('.jpg')))))
        R.append(cv2.imread(p))
    W=2304; fit=lambda a:cv2.copyMakeBorder(a,0,0,0,W-a.shape[1],cv2.BORDER_CONSTANT,value=(20,20,20)) if a.shape[1]<=W else cv2.resize(a,(W,int(a.shape[0]*W/a.shape[1])),interpolation=cv2.INTER_AREA)
    bar=lambda t:cv2.putText(np.full((44,W,3),20,np.uint8),t,(12,32),cv2.FONT_HERSHEY_SIMPLEX,1.,(235,235,235),2,cv2.LINE_AA)
    rows=[bar('KEPT: '+' '.join(o.ref))]+[fit(r) for r in R]+[bar('YOURS: '+' '.join('%g s'%t for t in o.at))]+[fit(np.hstack(L[i:i+n])) for i in range(0,len(L),n)]
    cv2.imwrite(o.out,np.vstack(rows),[1,88]); print('LOOK AT',o.out,'\nWrite down the three weakest points of each of your pictures against the kept ones, then change them.')
if __name__=='__main__': main()
