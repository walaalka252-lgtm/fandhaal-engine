#!/usr/bin/env python3
"""a storyboard as one picture for a phone: the chosen moments of a film
python3 board.py films/a.py board-1.jpg --number 1 --name "Subaxda" --kind 3D --line "One short line in the person's language: what this design is" --at 3.6 8.2 13.4 21.0"""
import sys,os,argparse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cv2,numpy as np
from roll import load; from studio.film import *
A=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('film'); A.add_argument('out'); A.add_argument('--number',default='1'); A.add_argument('--name',default=''); A.add_argument('--kind',default=''); A.add_argument('--line',default=''); A.add_argument('--colours',default=''); A.add_argument('--at',nargs='+',type=float,required=True); o=A.parse_args()
P_=load(o.film); F=P_.F; tall=F.H>F.W; one=not tall and len(o.at)<3; w=1000 if tall else 1700 if one else 1240; NC=1 if one else 2; NR=(len(o.at)+NC-1)//NC; M_,G,top=64,40,372; h=int(w*F.H/F.W); W=2*M_+NC*w+(NC-1)*G; H=top+NR*h+(NR-1)*G+M_+10; ink='#FFF6E4'; gr=cmix(F.col.shade,'#05070C',.35); col=[c.strip() for c in o.colours.split(',') if c.strip()] or [F.col.main[1],F.col.other[2],F.accent or F.col.accent,F.col.warm]; big=F.f2 if F.f2!=F.f1 else F.f1
a=np.zeros((H,W,4),np.uint8); a[...,:3]=bgr8(gr); a[...,3]=255; s,cv=on(a); put=lambda t,f,z,x,y,c,tr=0.:cv.drawPath(tpath(t,f,z,x,y,'l',tr),fill(c)); wide=W-2*M_-len(col)*104-60
put('STORYBOARD '+o.number+('   ·   '+o.kind if o.kind else ''),F.f1,30,M_+4,92,col[-1],.24); z=min(132.,132.*wide/max(1.,tw(o.name,big,132.))); put(o.name,big,z,M_,212,ink)
L=['']
for q in o.line.split():      # one or two lines
    if tw((L[-1]+' '+q).strip(),F.f1,40)>W-2*M_ and len(L)<2: L.append('')
    L[-1]=(L[-1]+' '+q).strip()
for i,l in enumerate(L): z=min(40.,40.*(W-2*M_)/max(1.,tw(l,F.f1,40.))); put(l,F.f1,z,M_+4,284+i*54,cmix(ink,gr,.25))
for i,q in enumerate(col): x=W-M_-44-(len(col)-1-i)*104; cv.drawCircle(x,138,44,fill(q)); cv.drawCircle(x,138,44,stroke(ink,2,.22))
for i,t in enumerate(o.at):
    im=cv2.resize(P_.frame(int(round(t*F.fps))),(w,h),interpolation=cv2.INTER_AREA); x,y=M_+(i%NC)*(w+G),top+(i//NC)*(h+G); b=np.ascontiguousarray(np.dstack([im,np.full((h,w),255,np.uint8)])); cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,w,h),34,34),True); cv.drawImage(skia.Image.fromarray(b,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kOpaque_AlphaType),x,y); cv.restore()
s.flushAndSubmit(); cv2.imwrite(o.out,a[...,:3],[1,92]); print('LOOK AT',o.out,'then send it')
