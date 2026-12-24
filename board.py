#!/usr/bin/env python3
"""a storyboard as one picture for a phone: four pictures of a plan, two by two
python3 board.py films/a.json board-1.jpg --number 1 --name "Subaxda" --line "One short line in the person's language: what this design is" [--pics 1 3 4 6]"""
import sys,os,argparse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def main():
    import cv2,numpy as np; from studio.film import fill,stroke,tpath,tw,cmix,on,bgr8,skia; from see import draw
    A=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('film'); A.add_argument('out'); A.add_argument('--number',default='1'); A.add_argument('--name',default=''); A.add_argument('--line',default=''); A.add_argument('--pics',nargs='+',type=int); o=A.parse_args()
    from roll import load; F=load(o.film).F; n=len(F.pics)
    if n<2: raise SystemExit('a storyboard needs at least 2 pictures in the plan')
    m=6 if n>4 else 4; k=[x-1 for x in (o.pics or [])][:m] or sorted({int(round(i*(n-1)/(m-1))) for i in range(m)}); k=[x for x in k if 0<=x<n]; k+=[x for x in range(n) if x not in k][:m-len(k)]; k=sorted(k)[:m]; T={i:[F.pics[i].end-.42] for i in k}; _,R=draw(o.film,[i+1 for i in k],.85,ts={i:T.get(i,[0.]) for i in range(n)}); K=(F.D.get('kind') or '')
    tall=F.tall; w=1000 if tall else 1240; M_,G,top=64,40,372; h=int(w*F.H/F.W); rows=(len(k)+1)//2; W=2*M_+2*w+G; H=top+rows*h+(rows-1)*G+M_+10; ink='#FFF6E4'; gr=cmix(F.col.shade,'#05070C',.35); a0=np.vstack([cv2.resize(R[i][0],(60,60),interpolation=cv2.INTER_AREA) for i in k]).reshape(-1,3).astype(np.float32); _,lb,c_=cv2.kmeans(a0,4,None,(3,20,1.),2,cv2.KMEANS_PP_CENTERS); c_=c_[np.argsort(c_.sum(1))]; col=['#%02X%02X%02X'%tuple(int(v) for v in q[::-1]) for q in c_]; big=F.f2 if F.f2!=F.f1 else F.f1
    a=np.zeros((H,W,4),np.uint8); a[...,:3]=bgr8(gr); a[...,3]=255; s,cv=on(a); put=lambda t,f,z,x,y,c,tr=0.:cv.drawPath(tpath(t,f,z,x,y,'l',tr),fill(c)); wide=W-2*M_-len(col)*104-60; put('STORYBOARD '+o.number+('   ·   '+K if K else ''),F.f1,30,M_+4,92,'#E9C27A',.24); z=min(132.,132.*wide/max(1.,tw(o.name,big,132.))); put(o.name,big,z,M_,212,ink); L=['']
    for q in o.line.split():
        if tw((L[-1]+' '+q).strip(),F.f1,40)>W-2*M_ and len(L)<2: L.append('')
        L[-1]=(L[-1]+' '+q).strip()
    for i,l in enumerate(L): z=min(40.,40.*(W-2*M_)/max(1.,tw(l,F.f1,40.))); put(l,F.f1,z,M_+4,284+i*54,cmix(ink,gr,.25))
    for i,q in enumerate(col): x=W-M_-44-(len(col)-1-i)*104; cv.drawCircle(x,138,44,fill(q)); cv.drawCircle(x,138,44,stroke(ink,2,.22))
    for j,i in enumerate(k):
        im=cv2.resize(R[i][0],(w,h),interpolation=cv2.INTER_AREA); x,y=M_+(j%2)*(w+G),top+(j//2)*(h+G); b=np.ascontiguousarray(np.dstack([im,np.full((h,w),255,np.uint8)])); cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,w,h),34,34),True); cv.drawImage(skia.Image.fromarray(b,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kOpaque_AlphaType),x,y); cv.restore()
    s.flushAndSubmit(); cv2.imwrite(o.out,a[...,:3],[1,90]); print('LOOK AT',o.out,'then send it'); [print('CHANGE  ',q) for q in F.warn]
if __name__=='__main__': main()
