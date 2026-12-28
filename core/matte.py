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
class Light:
    """The room goes dark, he stays lit. Nothing is cut out and nothing behind him is replaced: it is the footage itself, only its light changes, so that hair, fingers and glasses keep their real edge"""
    def __init__(s,D):
        s.M=Matte(D); s.m=None; s.n=-9; W,H=D['sw'],D['sh']; L=(D.get('col') or {}).get('dark',.35); s.f=float(np.clip(.50+(.35-L)*1.6,.42,.90)); x=np.linspace(-1,1,W,dtype=np.float32)[None,:]; y=np.linspace(-1,1,H,dtype=np.float32)[:,None]; s.vig=(1-.55*np.abs(x)**2.2)*np.ones((H,1),np.float32); s.low=1-.28*np.clip((y-.3)/.7,0,1)
        # the tone of the one who is lit, as a table: a little more depth, never flat
        z=np.linspace(0,1,1024,dtype=np.float32)**1.1; s.tone=z*z*(3-2*z)*.25+z*.75
    def mask(s,rgb,n):
        """soft and inside of the body; counted on every second picture, the one between takes the last"""
        if s.m is not None and n is not None and n-s.n==1: s.n=-9; return s.m
        H,W=rgb.shape[:2]; a=cv2.resize(s.M.alpha(rgb,n),(W//4,H//4),interpolation=cv2.INTER_AREA); k=W/1920.; e=cv2.GaussianBlur(a,(0,0),4.5*k); m=np.clip((e-.44)/.5,0,1)*np.minimum(1,a*1.02); m=m*m*(3-2*m); w=cv2.GaussianBlur(a,(0,0),34*k)
        g=cv2.resize(cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY),(W//2,H//2),interpolation=cv2.INTER_AREA).astype(np.float32)/255; m=cv2.resize(m,(W//2,H//2),interpolation=cv2.INTER_CUBIC); r=(max(3,int(9*k)),)*2; gm=cv2.blur(g,r); pm=cv2.blur(m,r); A=(cv2.blur(g*m,r)-gm*pm)/(cv2.blur(g*g,r)-gm*gm+.0009); B=pm-A*gm
        A=cv2.resize(cv2.blur(A,r),(W,H)); B=cv2.resize(cv2.blur(B,r),(W,H)); G=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY).astype(np.float32)/255; s.m=(np.clip(A*G+B,0,1),cv2.resize(w,(W,H))); s.n=n if n is not None else -9; return s.m
    def __call__(s,rgb,n=None):
        m,w=s.mask(rgb,n); z=rgb.astype(np.float32)*(1/255.); l=z.mean(2); k=(1-.42*l)*(.80+.55*w)*s.vig*s.f; o=np.empty_like(z); p=s.tone[(z*1023).astype(np.int16)]; pl=p.mean(2)
        for c,(rt,pt) in enumerate(((.952,.97),(1.071,.98),(1.286,1.))): o[...,c]=((l+(z[...,c]-l)*.6)*rt*k*(1-m)+(pl+(p[...,c]-pl)*.82)*pt*m)*s.low
        return (np.clip(o,0,1)*255+.5).astype(np.uint8)
