"""The person without the room: MODNet (Apache 2.0) on a crop around the body, steady in time, with the colours of the edge cleaned of the old background."""
import os, sys
import numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); MODEL=os.path.join(os.path.dirname(HERE),'assets','models','modnet.onnx')
class Matte:
    def __init__(s,D,size=512):
        s.D=D; s.prev=None; s.pn=-9; s.net=None; s.size=size; s.g=None; s.gp=None; s.still=D.get('_still')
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
        s.prev=a; s.pn=n if n is not None else -9; o=np.zeros((h,w),np.float32); o[y:y+ch,x:x+cw]=cv2.resize(a,(cw,ch),interpolation=cv2.INTER_CUBIC); o=np.clip(o,0,1); return s.only(rgb,o,n)
    def only(s,rgb,a,n=None):
        """a chair, a lamp or a shelf that the first model takes for a part of him goes: a second model says roughly where a person is, and what was learned about the still room decides"""
        h,w=a.shape; m=None; a0=a
        try:
            if s.g is None: s.g=Where(s.D)
            m=s.g(rgb); m=m if s.gp is None or s.gp.shape!=m.shape else .6*m+.4*s.gp; s.gp=m; q=cv2.dilate((m>.34).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,9))); q=cv2.GaussianBlur(q,(0,0),1.3); b=cv2.resize(a,(q.shape[1],q.shape[0]),interpolation=cv2.INTER_AREA)
            if float((b*np.minimum(1,q*1.6)).sum())>=.80*float(b.sum()): a=a*np.clip(cv2.resize(q,(w,h),interpolation=cv2.INTER_LINEAR)*1.7-.35,0,1)      # else the two do not agree: the first one is right more often
        except Exception: m=None
        if s.still is not None:
            k,ks,P,E,U=s.still; H,W=k.shape; z=cv2.resize(rgb,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32); near=1-np.clip((np.abs(z-P).max(-1)-11)/13,0,1)
            if m is None: v=np.ones_like(k)
            else:      # sure in the room, careful at the hair: there the second model is never exact
                v=cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),2.2); t=head(s.D,n,W,H); v=1-np.clip((v-(.72+.27*np.clip((k-.34)/.66,0,1)-.50*t))/.20,0,1)      # where nobody is seen most of the time, the still room is believed more than the model
            q=np.maximum(np.clip(k*3,0,1)*near*v,ks*near)
            if n is not None:      # beside the head only: where he hardly ever is, and in the colour of the thing behind him
                f=s.D['face']; x_,y_=spot(s.D,n); x0,y0=float(np.median(f['x'])),float(np.median(f['y'])); g=float(f['h'])*H; e_=cv2.warpAffine(cv2.dilate(E,np.ones((3,3),np.uint8)),np.float32([[1,0,(x_-x0)*W],[0,1,(y_-y0)*H]]),(W,H),borderMode=cv2.BORDER_REPLICATE); Y=np.abs((np.arange(H,dtype=np.float32)-(y_*H+.12*g))/g); q=np.maximum(q,np.clip((.42-e_)/.25,0,1)*np.clip((30-np.abs(z-U).max(-1))/10,0,1)*np.clip((.62-Y)/.12,0,1)[:,None])
            q=np.clip((cv2.GaussianBlur(q,(0,0),2.0)-.22)/.42,0,1); a=a*(1-cv2.resize(q,(w,h),interpolation=cv2.INTER_LINEAR)); u=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)); th=np.clip(cv2.dilate(cv2.morphologyEx((u>.5).astype(np.float32),cv2.MORPH_OPEN,e),np.ones((3,3),np.uint8)),0,1); zone=cv2.dilate(np.maximum(np.clip(k*3,0,1),ks),np.ones((9,9),np.uint8))*(1-(head(s.D,n,W,H) if m is not None else 0))      # thin rests of it go
            nl,lb,st,_=cv2.connectedComponentsWithStats((th>.5).astype(np.uint8),connectivity=8)
            if nl>2: big=1+int(np.argmax(st[1:,4])); zone=np.maximum(zone,cv2.dilate(((lb>0)&(lb!=big)).astype(np.float32),np.ones((5,5),np.uint8))); th=(lb==big).astype(np.float32)
            a=a*np.clip(1-cv2.resize(cv2.GaussianBlur(np.clip(zone,0,1)*(1-cv2.dilate(th,np.ones((3,3),np.uint8))),(0,0),1.),(w,h),interpolation=cv2.INTER_LINEAR)*1.2,0,1)
        # a small hole in his body that only the second look made is closed again
        H=256; W=max(8,int(w*H/h)); u=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); nl,lb,st,_=cv2.connectedComponentsWithStats((u<.6).astype(np.uint8),connectivity=4); g=float(s.D['face']['h'])*H if s.D.get('face') else .25*H; y=float(np.median(s.D['face']['y']))*H if s.D.get('face') else .4*H; z=np.zeros((H,W),np.uint8)
        for j in range(1,nl):
            if st[j,1]>y+.9*g and st[j,4]<.07*g*g: z[lb==j]=1
        if z.any(): a=np.maximum(a,cv2.resize(cv2.GaussianBlur(cv2.dilate(z,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),1.2),(w,h),interpolation=cv2.INTER_LINEAR))
        return a
    def cut(s,rgb,n=None,look=None,a=None):
        """RGBA uint8. look = the same picture in other light: its colours are taken, the edge is found in the footage itself"""
        a=s.alpha(rgb,n) if a is None else a; rgb=rgb if look is None else look; a=np.clip((a-.10)/.86,0,1); a=a*a*(3-2*a)*.5+a*.5; r=max(3,int(rgb.shape[0]/150)); sm=cv2.resize(rgb,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).astype(np.float32); sa=cv2.resize(a,(sm.shape[1],sm.shape[0]),interpolation=cv2.INTER_AREA); w=(sa>.96).astype(np.float32)
        num=cv2.boxFilter(cv2.boxFilter(sm*w[...,None],-1,(2*r+1,)*2),-1,(2*r+1,)*2); den=cv2.boxFilter(cv2.boxFilter(w,-1,(2*r+1,)*2),-1,(2*r+1,)*2); f=np.where(den[...,None]>.004,num/np.maximum(den,1e-4)[...,None],sm); f=cv2.resize(f,(rgb.shape[1],rgb.shape[0]),interpolation=cv2.INTER_LINEAR)
        e=np.clip((.97-a)/.5,0,1)[...,None]*(a>0)[...,None]; o=rgb*(1-e)+f*e; return np.dstack([np.clip(o,0,255).astype(np.uint8),(a*255).astype(np.uint8)])
_dis=None
def between(p,a,q):
    """his outline in a picture between two whose outlines are known: both are moved along with what is seen and laid together. None when too much moved. p,q = (picture, outline), a = the picture between"""
    global _dis
    if _dis is None: _dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    h,w=a.shape[:2]; k=480./max(h,w); iw,ih=int(w*k),int(h*k); g=[cv2.cvtColor(cv2.resize(x,(iw,ih),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY) for x in (p[0],a,q[0])]; X,Y=np.meshgrid(np.arange(iw,dtype=np.float32),np.arange(ih,dtype=np.float32)); W2,H2=w//2,h//2; o=np.zeros((H2,W2),np.float32); sm=[cv2.resize(x[1],(W2,H2),interpolation=cv2.INTER_AREA) for x in (p,q)]; bd=cv2.resize(((sm[0]>.04)&(sm[0]<.97)).astype(np.float32),(iw,ih),interpolation=cv2.INTER_AREA)>.05
    if not bd.any(): return None
    bd=cv2.dilate(bd.astype(np.uint8),np.ones((5,5),np.uint8))>0
    for i,(r,al) in enumerate(((g[0],sm[0]),(g[2],sm[1]))):
        f=_dis.calc(g[1],r,None); mx,my=X+f[...,0],Y+f[...,1]; e=np.abs(cv2.remap(r,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)-g[1])[bd]
        if float(np.percentile(e,96))>26 or float(np.abs(f[bd]).max())>.05*max(iw,ih): return None
        F=cv2.resize(f,(W2,H2),interpolation=cv2.INTER_LINEAR)*(W2/iw); XX,YY=np.meshgrid(np.arange(W2,dtype=np.float32),np.arange(H2,dtype=np.float32)); o+=.5*cv2.remap(al,XX+F[...,0],YY+F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return np.clip(cv2.resize(o,(w,h),interpolation=cv2.INTER_LINEAR),0,1)
class Where:
    """roughly: where is a person? In a wide picture the exact model looks at the square around him, the wide one at the rest"""
    def __init__(s,D):
        from vision import Segmenter; w,h=D['sw'],D['sh']; s.D=D; s.wide=w>h*1.15; s.a=Segmenter(False); s.b=Segmenter(True) if s.wide else None
    def __call__(s,rgb):
        if not s.wide: return s.a.raw(rgb)
        h,w=rgb.shape[:2]; W=int(256*w/h); o=cv2.resize(s.b.raw(rgb),(W,256),interpolation=cv2.INTER_LINEAR); x=float(np.median(s.D['face']['x'])) if s.D.get('face') else .5; cw=int(256*.60); x0=int(min(max(0,x*W-cw/2),W-cw)); X=int(x0*h/256.); m=cv2.resize(s.a.raw(rgb[:,X:X+int(cw*h/256.)]),(cw,256),interpolation=cv2.INTER_LINEAR); k=np.ones((1,cw),np.float32); e=np.linspace(0,1,22,dtype=np.float32)
        if x0>0: k[0,:22]=e
        if x0<W-cw: k[0,-22:]=e[::-1]
        o[:,x0:x0+cw]=m*k+o[:,x0:x0+cw]*(1-k); return o
def head(D,n,W,H):
    """1 on the hair and the upper face, 0 elsewhere, soft"""
    f=D['face']; i=min(len(f['x'])-1,max(0,int(round((int(n)-1)/30./f.get('dt',.2))))) if n is not None else None; x=float(f['x'][i] if i is not None else np.median(f['x']))*W; y=float(f['y'][i] if i is not None else np.median(f['y']))*H; q=float(f['h'])*H; o=np.zeros((H,W),np.float32); cv2.ellipse(o,(int(x),int(y-.72*q)),(int(.57*q),int(.50*q)),0,0,360,1.,-1); return cv2.GaussianBlur(o,(0,0),max(1.,.03*q))
def spot(D,n):
    f=D['face']; i=min(len(f['x'])-1,max(0,int(round((int(n)-1)/30./f.get('dt',.2))))); return float(f['x'][i]),float(f['y'][i])
def still_room(D,d):
    """what stands still behind him and is taken for a part of him (the wing of a chair, a lamp): its place and its colours. Two maps: where the second model sees no person, and what rises over his shoulders and never moves. None when the camera moves"""
    p=os.path.join(d,'still.npz')
    try:
        if os.path.exists(p):
            q=np.load(p)
            if 'u' in q: return (q['k'],q['s'],q['c'],q['e'],q['u']) if max(q['k'].max(),q['s'].max())>0 else None
        w,h=D['sw'],D['sh']; s=640./max(w,h); iw,ih=int(w*s)//2*2,int(h*s)//2*2; K=np.zeros((ih,iw),np.float32); KS=np.zeros((ih,iw),np.float32); P=np.zeros((ih,iw,3),np.float32); c=cv2.VideoCapture(D.get('src') or D['video']); n=int(c.get(7)); M=Matte({k:v for k,v in D.items() if k!='_still'}); M.only=lambda r,a,n=None:a; A=[]; C=[]; R=[]; J=[]; E=np.ones((ih,iw),np.float32); U=np.zeros((ih,iw,3),np.float32)
        if not D.get('hdr') and n>=60:
            G=Where(D)
            for i in np.linspace(.03*n,.97*n,26):
                c.set(1,int(i)); ok,im=c.read()
                if not ok: continue
                im=cv2.cvtColor(cv2.resize(im,(iw,ih),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB); A.append(M.alpha(im,None)); J.append(int(i)); R.append(cv2.GaussianBlur(cv2.resize(G(im),(iw,ih),interpolation=cv2.INTER_CUBIC),(0,0),2.2)); C.append(im.astype(np.float32))
        if len(A)>=14:
            A=np.array(A); C=np.array(C); R=np.array(R); N=len(A); no=R<.60; cnt=no.sum(0); P=np.median(C,0).astype(np.float32); B=np.where(no[...,None],C,np.nan)
            import warnings
            with warnings.catch_warnings(): warnings.simplefilter('ignore'); Q=np.nan_to_num(np.nanmedian(B,0)).astype(np.float32)
            P=np.where((cnt>=3)[...,None],Q,P); dist=np.abs(C-P[None]).max(-1); st=float(np.median(dist[no])) if no.any() else 99.
            if st<9:
                near=dist<14; m=((cnt>=max(3,.12*N))&((A*near).max(0)>.15)&((near&no).sum(0)>=3)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); m=cv2.dilate(m,np.ones((3,3),np.uint8)); K=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)*np.clip(.34+.66*(cv2.GaussianBlur((cnt/float(N)).astype(np.float32),(0,0),1.5)-.35)/.30,.34,1.)
                # a shoulder never rises outwards: what stands over it and never moves is no part of him
                f=D['face']; q=float(f['h'])*ih; fx=float(np.median(f['x']))*iw; fy=float(np.median(f['y']))*ih; a=(A*(1-np.minimum(1,K*3)*near*(R<.86))).mean(0); still=near.mean(0)>.72; ks=np.zeros((ih,iw),np.uint8); y0=int(max(0,fy-.2*q)); Y=np.arange(ih)
                def line(sg):
                    o=[]; x=int(round(fx+sg*.70*q))
                    while 0<=x<iw: c_=np.where(a[y0:,x]>.45)[0]; o.append(y0+int(c_[0]) if len(c_) else ih); x+=sg
                    return np.array(o,np.float32)
                Yy={sg:line(sg) for sg in (-1,1)}; up=lambda z:len(z)>3 and float((np.maximum.accumulate(z)-z)[:int(1.6*q)].max())>.035*q
                for sg in (-1,1):
                    z=Yy[sg]; o=Yy[-sg]
                    if not up(z): continue
                    e=np.maximum.accumulate(z); d0=int(np.argmax(e-z>.030*q)); d0=int(np.argmax(z[:d0+1]==e[d0])); e0=float(z[d0]); D_=np.arange(len(z)); ref=e0+.30*(D_-d0)
                    if not up(o) and len(o)>d0+3: oo=np.concatenate([o,np.full(max(0,len(z)-len(o)),o[-1] if len(o) else e0)])[:len(z)]; ref=np.clip(oo-.02*q,ref,e0+.95*(D_-d0))
                    for d_ in range(d0,len(z)):
                        if d_>d0+.25*q and z[d_]>=ref[d_]: break      # back on the shoulder
                        if z[d_]<ref[d_]-1: ks[int(z[d_]):int(min(ih,ref[d_])),int(round(fx+sg*(.70*q)))+sg*d_]=1
                ks=ks&still.astype(np.uint8); ks=cv2.morphologyEx(ks,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); nl,lb,sta,_=cv2.connectedComponentsWithStats(ks,connectivity=8)
                for j in range(1,nl):
                    if sta[j,4]<.010*q*q: ks[lb==j]=0
                if ks.any(): KS=cv2.GaussianBlur(cv2.dilate(ks,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),1.6)
                # the shape of his head as it is most of the time, and the colour of what stands beside it: a rest of the chair at the ear is found with both
                x0,y0_=float(np.median(f['x'])),float(np.median(f['y'])); fp=c.get(5) or 30.; L=[]
                for a_,j in zip(A*(1-np.minimum(1,np.maximum(K*3,KS))*near*(R<.86)),J):
                    x_,y_=spot(D,j/fp*30+1); L.append(cv2.warpAffine(a_.astype(np.float32),np.float32([[1,0,(x0-x_)*iw],[0,1,(y0_-y_)*ih]]),(iw,ih),borderMode=cv2.BORDER_REPLICATE))
                E=np.percentile(np.array(L),62,axis=0).astype(np.float32); v=((K>.5)&(cnt>=.3*N)).astype(np.float32)
                if v.sum()>30: z=.10*q; b=cv2.GaussianBlur(v,(0,0),z); U=np.where((b>.02)[...,None],cv2.GaussianBlur(P*v[...,None],(0,0),z)/np.maximum(b,1e-4)[...,None],-999).astype(np.float32)
                else: U[:]=-999
        np.savez(p,k=K,s=KS,c=P,e=E,u=U); return (K,KS,P,E,U) if max(K.max(),KS.max())>0 else None
    except Exception as e: print('the still room could not be read (%s)'%str(e)[:80]); return None
class Light:
    """The room goes dark, he stays lit. Nothing is cut out and nothing behind him is replaced: it is the footage itself, only its light changes, so that hair, fingers and glasses keep their real edge"""
    def __init__(s,D):
        s.M=Matte(D); s.m=None; s.n=-9; W,H=D['sw'],D['sh']; L=(D.get('col') or {}).get('dark',.35); s.f=float(np.clip(.50+(.35-L)*1.6,.42,.90)); x=np.linspace(-1,1,W,dtype=np.float32)[None,:]; y=np.linspace(-1,1,H,dtype=np.float32)[:,None]; s.vig=(1-.55*np.abs(x)**2.2)*np.ones((H,1),np.float32); s.low=1-.28*np.clip((y-.3)/.7,0,1)
        # the tone of the one who is lit, as a table: a little more depth, never flat
        z=np.linspace(0,1,1024,dtype=np.float32)**1.1; s.tone=z*z*(3-2*z)*.25+z*.75
    def mask(s,rgb,n,al=None):
        """soft and inside of the body; counted on every second picture, the one between takes the last"""
        if al is None and s.m is not None and n is not None and n-s.n==1: s.n=-9; return s.m
        H,W=rgb.shape[:2]; a=cv2.resize(s.M.alpha(rgb,n) if al is None else al,(W//4,H//4),interpolation=cv2.INTER_AREA); k=W/1920.; e=cv2.GaussianBlur(a,(0,0),4.5*k); m=np.clip((e-.44)/.5,0,1)*np.minimum(1,a*1.02); m=m*m*(3-2*m); w=cv2.GaussianBlur(a,(0,0),34*k)
        g=cv2.resize(cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY),(W//2,H//2),interpolation=cv2.INTER_AREA).astype(np.float32)/255; m=cv2.resize(m,(W//2,H//2),interpolation=cv2.INTER_CUBIC); r=(max(3,int(9*k)),)*2; gm=cv2.blur(g,r); pm=cv2.blur(m,r); A=(cv2.blur(g*m,r)-gm*pm)/(cv2.blur(g*g,r)-gm*gm+.0009); B=pm-A*gm
        A=cv2.resize(cv2.blur(A,r),(W,H)); B=cv2.resize(cv2.blur(B,r),(W,H)); G=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY).astype(np.float32)/255; s.m=(np.clip(A*G+B,0,1),cv2.resize(w,(W,H))); s.n=n if n is not None else -9; return s.m
    def __call__(s,rgb,n=None,al=None):
        m,w=s.mask(rgb,n,al); z=rgb.astype(np.float32)*(1/255.); l=z.mean(2); k=(1-.42*l)*(.80+.55*w)*s.vig*s.f; o=np.empty_like(z); p=s.tone[(z*1023).astype(np.int16)]; pl=p.mean(2)
        for c,(rt,pt) in enumerate(((.952,.97),(1.071,.98),(1.286,1.))): o[...,c]=((l+(z[...,c]-l)*.6)*rt*k*(1-m)+(pl+(p[...,c]-pl)*.82)*pt*m)*s.low
        return (np.clip(o,0,1)*255+.5).astype(np.uint8)

def oklab(L,C,h):
    a=C*np.cos(np.radians(h)); b=C*np.sin(np.radians(h)); l=(L+.3963377774*a+.2158037573*b)**3; m=(L-.1055613458*a-.0638541728*b)**3; s=(L-.0894841775*a-1.291485548*b)**3
    r=np.array([4.0767416621*l-3.3077115913*m+.2309699292*s,-1.2684380046*l+2.6097574011*m-.3413193965*s,-.0041960863*l-.7034186147*m+1.707614701*s]); r=np.clip(r,0,1); return np.where(r<=.0031308,12.92*r,1.055*r**(1/2.4)-.055).astype(np.float32)
class Room(Light):
    """The room takes one colour, as if it were lit so: its dark places stay dark, its light places glow. He keeps his own colours. The footage itself, nothing is put behind him"""
    def __init__(s,D,hue,keep=.30,deep=1.,person=1.):
        super().__init__(D); W,H=D['sw'],D['sh']; dark=(D.get('col') or {}).get('dark',.35); g=float(np.clip(.45/max(.12,dark),.8,2.0)); s.keep=keep; s.person=person
        x=np.linspace(0,1,1024,dtype=np.float32); t=np.clip(x*g*deep,0,1)**1.18; P=[(0,.085,.026,hue-4),(.14,.255,.095,hue-6),(.36,.455,.160,hue-3),(.62,.645,.205,hue+6),(1.,.84,.150,hue+22)]; c=np.array([oklab(a[1],a[2],a[3]) for a in P]); s.map=np.stack([np.interp(t,[a[0] for a in P],c[:,k]) for k in range(3)],1).astype(np.float32)
        yy=np.linspace(0,1,H,dtype=np.float32)[:,None]; xx=np.linspace(-1,1,W,dtype=np.float32)[None,:]; s.v2=(1-.22*np.abs(xx)**2.4)*(1-.35*np.clip((yy-.55)/.45,0,1))
        fy=yy*H/float(max(W,H)); fx=xx*W/float(max(W,H)); q=lambda x0,y0,a,b:np.exp(-((fx-x0)/a)**2-((fy-y0)/b)**2); w_=W/float(max(W,H)); fd=.62*q(-w_,.10,.55*w_+.12,.34)+.50*q(w_,.16,.50*w_+.12,.30); s.amb=(fd[...,None]*oklab(.40,.150,hue-3)).astype(np.float32)      # a lamp on the wall, left and right above
        z=np.linspace(0,1,1024,dtype=np.float32); s.tone=np.clip((z**1.08)*.72+(z*z*(3-2*z))*.32-.012,0,1)
    def __call__(s,rgb,n=None,al=None):
        m,w=s.mask(rgb,n,al); z=rgb.astype(np.float32)*(1/255.); l=z@np.array([.2126,.7152,.0722],np.float32); b=s.map[np.clip(l*1023,0,1023).astype(np.int16)]; o=np.empty_like(z); p=s.tone[(z*1023).astype(np.int16)]; pl=p.mean(2); lb=b@np.array([.2126,.7152,.0722],np.float32); q=lb/np.maximum(l,.02)
        for c in range(3): bg=(b[...,c]*(1-s.keep)+z[...,c]*q*s.keep)*s.v2; bg=bg+s.amb[...,c]*(.35+1.3*np.minimum(l,.5))*(1-bg); o[...,c]=bg*(1-m)+(pl+(p[...,c]-pl)*.90)*s.person*m
        return (np.clip(o,0,1)*255+.5).astype(np.uint8)
class Plain(Light):
    """the footage as it is, only a little more depth"""
    def __call__(s,rgb,n=None,al=None):
        if not hasattr(s,'lut'): z=np.linspace(0,1,256); q=z*z*(3-2*z)*.18+z*.82; s.lut=(np.clip(q*1.02,0,1)*255+.5).astype(np.uint8)
        return cv2.LUT(rgb,s.lut)
class Film(Light):
    """The dark room of a documentary: the room sinks into a deep teal, the light stands on him, his skin stays warm. The footage itself, nothing is put behind him"""
    def __init__(s,D,hue=196.):
        super().__init__(D); W,H=D['sw'],D['sh']; dark=(D.get('col') or {}).get('dark',.35); g=float(np.clip(.40/max(.12,dark),.62,1.6)); x=np.linspace(0,1,1024,dtype=np.float32); t=np.clip(x*g,0,1)**1.12
        P=[(0,.070,.012,hue),(.12,.185,.030,hue),(.34,.320,.046,hue),(.62,.470,.056,hue-4),(1.,.66,.050,hue-8)]; c=np.array([oklab(a[1],a[2],a[3]) for a in P]); s.map=np.stack([np.interp(t,[a[0] for a in P],c[:,k]) for k in range(3)],1).astype(np.float32)
        yy=np.linspace(0,1,H,dtype=np.float32)[:,None]; xx=np.linspace(-1,1,W,dtype=np.float32)[None,:]; s.v2=(1-.36*np.abs(xx)**2.2)*(1-.40*np.clip((yy-.50)/.50,0,1)); s.fall=(1-.14*np.clip((yy-.52)/.48,0,1))
        z=np.linspace(0,1,1024,dtype=np.float32); y=z**1.10; s.tone=np.clip(y*y*(3-2*y)*.42+y*.58,0,1)*.965; s.sh=oklab(.40,.050,hue)
    def __call__(s,rgb,n=None,al=None):
        m,w=s.mask(rgb,n,al); z=rgb.astype(np.float32)*(1/255.); l=z@np.array([.2126,.7152,.0722],np.float32); b=s.map[np.clip(l*1023,0,1023).astype(np.int16)]; o=np.empty_like(z); p=s.tone[(z*1023).astype(np.int16)]; pl=p.mean(2); lb=b@np.array([.2126,.7152,.0722],np.float32); q=np.minimum(lb/np.maximum(l,.02),1.); sh=np.clip(1-pl/.34,0,1)**1.4*.34
        for c in range(3): bg=(b[...,c]*.74+z[...,c]*q*.26)*s.v2; v=(pl+(p[...,c]-pl)*.88)*s.fall; o[...,c]=bg*(1-m)+(v*(1-sh)+(v+s.sh[c]*pl*.9)*sh)*m
        return (np.clip(o,0,1)*255+.5).astype(np.uint8)
def light_of(D):
    """the light in which this machine shows him"""
    k=D.get('lit')
    if k=='room': return Room(D,D['hue'],*D.get('room',(.30,1.,1.)))
    if k=='film': return Film(D,D.get('hue',196.))
    return Plain(D) if k=='plain' else Light(D)
