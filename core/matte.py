"""The person without the room: MODNet (Apache 2.0) on a crop around the body, steady in time, with the colours of the edge cleaned of the old background."""
import os, sys
import numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); MODEL=os.path.join(os.path.dirname(HERE),'assets','models','modnet.onnx')
class Matte:
    def __init__(s,D,size=512):
        s.D=D; s.prev=None; s.pn=-9; s.net=None; s.size=size
        try:
            import onnxruntime as ort; o=ort.SessionOptions(); o.intra_op_num_threads=os.cpu_count() or 2; o.log_severity_level=3; s.net=ort.InferenceSession(MODEL,o,providers=['CPUExecutionProvider']); s.i=s.net.get_inputs()[0].name
        except Exception as e:
            from vision import Segmenter; print('cut-out: the simple model is used (%s)'%str(e)[:80]); s.seg=Segmenter(D['sw']>D['sh'])
    def crop(s,w,h):
        f=s.D['face']; x=float(np.median(f['x']))*w; y=float(np.median(f['y']))*h; q=f['h']*h; t=max(0,int(y-1.75*q)); hh=h-t; ww=min(w,max(int(hh*.8),int(5.2*q))); x0=int(min(max(0,x-ww/2),w-ww)); return x0,t,ww,hh
    def alpha(s,rgb,n=None):
        h,w=rgb.shape[:2]
        if s.net is None: return s.seg.alpha(rgb,temporal=False)
        x,y,cw,ch=s.crop(w,h); c=rgb[y:y+ch,x:x+cw]; k=s.size/max(cw,ch); iw,ih=max(64,int(round(cw*k/32))*32),max(64,int(round(ch*k/32))*32)
        q=cv2.resize(c,(iw,ih),interpolation=cv2.INTER_AREA).astype(np.float32)/127.5-1; a=s.net.run(None,{s.i:q.transpose(2,0,1)[None]})[0][0,0]; a=np.clip((a-.03)/.94,0,1)
        # only the one body: small islands beside it go
        m=(a>.35).astype(np.uint8); nl,lb,st,_=cv2.connectedComponentsWithStats(m,connectivity=8)
        if nl>2: big=1+int(np.argmax(st[1:,4])); a=a*cv2.dilate((lb==big).astype(np.uint8),np.ones((9,9),np.uint8))
        if n is not None and s.prev is not None and 0<n-s.pn<=2 and s.prev.shape==a.shape: d=np.abs(a-s.prev); a=np.where(d<.35,.62*a+.38*s.prev,a)
        s.prev=a; s.pn=n if n is not None else -9; o=np.zeros((h,w),np.float32); o[y:y+ch,x:x+cw]=cv2.resize(a,(cw,ch),interpolation=cv2.INTER_CUBIC); return np.clip(o,0,1)
    def cut(s,rgb,n=None):
        """RGBA uint8"""
        a=s.alpha(rgb,n); a=np.clip((a-.10)/.86,0,1); a=a*a*(3-2*a)*.5+a*.5; r=max(3,int(rgb.shape[0]/150)); sm=cv2.resize(rgb,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).astype(np.float32); sa=cv2.resize(a,(sm.shape[1],sm.shape[0]),interpolation=cv2.INTER_AREA); w=(sa>.96).astype(np.float32)
        num=cv2.boxFilter(cv2.boxFilter(sm*w[...,None],-1,(2*r+1,)*2),-1,(2*r+1,)*2); den=cv2.boxFilter(cv2.boxFilter(w,-1,(2*r+1,)*2),-1,(2*r+1,)*2); f=np.where(den[...,None]>.004,num/np.maximum(den,1e-4)[...,None],sm); f=cv2.resize(f,(rgb.shape[1],rgb.shape[0]),interpolation=cv2.INTER_LINEAR)
        e=np.clip((.97-a)/.5,0,1)[...,None]*(a>0)[...,None]; o=rgb*(1-e)+f*e; return np.dstack([np.clip(o,0,255).astype(np.uint8),(a*255).astype(np.uint8)])
