"""Colours. Either measured in the footage (the room, the clothes, the lamps, never the skin) or sent by the person.
One ground ramp (dark to bright, along the hues of the room), one accent ramp, and the few named colours the worlds use."""
import re
from .g import *
NAMES={'madow':'#0B0D12','black':'#0B0D12','caddaan':'#F6F4EF','cad':'#F6F4EF','white':'#F6F4EF','cream':'#F3E9D6','casaan':'#D8362F','casan':'#D8362F','guduud':'#D8362F','red':'#D8362F','buluug':'#1E5FD8','bluug':'#1E5FD8','blue':'#1E5FD8','navy':'#0E2350','cirka':'#7CC4F2','sky':'#7CC4F2','turquoise':'#19B5C6','cagaar':'#1E9450','cagaaran':'#1E9450','green':'#1E9450','jaalle':'#F4C32C','huruud':'#F4C32C','yellow':'#F4C32C','liimi':'#F28A22','oranji':'#F28A22','orange':'#F28A22','bunni':'#7B4B2A','boroon':'#7B4B2A','brown':'#7B4B2A','casuus':'#EE7FA8','basali':'#EE7FA8','pink':'#EE7FA8','carwaajis':'#7A3FE4','guduudan':'#7A3FE4','purple':'#7A3FE4','violet':'#7A3FE4','dahab':'#D9AE4A','dahabi':'#D9AE4A','gold':'#D9AE4A','qalin':'#BFC6CE','silver':'#BFC6CE','dambas':'#8A9099','danbas':'#8A9099','grey':'#8A9099','gray':'#8A9099','teal':'#0F7C7A','maroon':'#7E1F2B','beige':'#E4D5B7'}
def _wq(v,w,q): i=np.argsort(v); c=np.cumsum(w[i]); return float(np.interp(q*c[-1],c,v[i])) if len(v) and c[-1]>0 else 0.
def _hue(h,w): r=np.radians(h); return float(math.degrees(math.atan2((np.sin(r)*w).sum(),(np.cos(r)*w).sum()))%360) if w.sum()>0 else 0.
def _family(L,C,h,w,h0,wide=32,cmin=.016):
    d=(np.abs((h-h0+180)%360-180)<wide)&(C>cmin)&(w>0)
    if d.sum()<8: return None
    l,c,hh,ww=L[d],C[d],h[d],w[d]; m=_wq(l,ww,.6); br=l>m; hm=_hue(hh,ww*c); return dict(h=hm,hd=_hue(hh[~br],(ww*c)[~br]) if (~br).sum()>5 else hm,hl=_hue(hh[br],(ww*c)[br]) if br.sum()>5 else hm,C=_wq(c,ww,.85),C9=_wq(c[br],ww[br],.92) if br.sum()>5 else _wq(c,ww,.92),L=_wq(l,ww,.5),L9=_wq(l,ww,.96),area=float(ww.sum()/w.sum()))
def _peaks(h,q,n,gap):
    H_=np.bincount((h//5).astype(int)%72,q,72); K=np.exp(-(np.arange(-8,9)/2.4)**2); s=np.convolve(np.r_[H_[-8:],H_,H_[:8]],K,'valid'); o=[]; top=s.max()
    while len(o)<n and s.max()>.03*top and top>0:
        i=int(np.argmax(s)); o.append(i*5+2.5)
        for j in range(72):
            if abs((j*5-i*5+180)%360-180)<gap: s[j]=0
    return o
def measure(frames,masks=None):
    """frames: small BGR pictures, masks: person 0..1 (or None) -> what the colours of this footage are"""
    P_=[]; W_=[]; B_=[]
    for i,f in enumerate(frames):
        f=cv2.resize(f,(160,max(8,int(160*f.shape[0]/f.shape[1]))),interpolation=cv2.INTER_AREA); f=cv2.bilateralFilter(f,5,18,3); v=rgb2lch(f[...,::-1].reshape(-1,3)/255.); m=cv2.resize(masks[i],(f.shape[1],f.shape[0]),interpolation=cv2.INTER_AREA).reshape(-1) if masks is not None else np.zeros(len(v),np.float32)
        skin=(m>.35)&(v[:,2]>18)&(v[:,2]<82)&(v[:,1]>.022)&(v[:,1]<.17)&(v[:,0]>.16)&(v[:,0]<.93); w=np.where(m>.5,.45,1.)*np.where((m>.12)&(m<.5),.3,1.)*np.where(skin,0,1); P_.append(v); W_.append(w); B_.append(np.where(m<.12,1.,0.))
    v=np.concatenate(P_).astype(np.float64); w=np.concatenate(W_); b=np.concatenate(B_); L,C,h=v.T; b=b if b.sum()>200 else np.ones_like(b); Lb,L10,L90=(_wq(L,b,q) for q in (.5,.1,.9))
    fam=[F for F in (_family(L,C,h,w,p) for p in _peaks(h,w*np.clip((C-.012)/.03,0,1),4,40)) if F and F['area']>.02]; fam.sort(key=lambda F:-F['area']*min(1,F['C']/.03))
    lit=w*(L>max(.5,Lb+.16))*(C>.07); lamp=[F for F in (_family(L,C,h,lit,p,24,.07) for p in _peaks(h,lit*C*L,3,36)) if F] if lit.sum()/w.sum()>.0008 else []
    for F in lamp: F['area']*=float(lit.sum()/w.sum())
    warm=((h<38)|(h>348))&(C>.12)&(w>0); red=_family(L,C,h,w*warm,24,24,.12) if (w*warm).sum()/w.sum()>.0006 else None; return dict(fam=fam,lamp=lamp,Lb=Lb,L10=L10,L90=L90,chroma=float((w*C).sum()/w.sum()),red=red)
def sent(txt):
    """colours the person sent: '#0E2A47, dahabi' or the path of a picture -> families"""
    txt=txt.strip()
    if os.path.exists(txt):
        im=cv2.imread(txt); im=cv2.resize(im,(220,max(8,int(220*im.shape[0]/im.shape[1]))),interpolation=cv2.INTER_AREA); px=im.reshape(-1,3).astype(np.float32); _,lb,ce=cv2.kmeans(px,6,None,(3,40,.5),3,cv2.KMEANS_PP_CENTERS); n=np.bincount(lb.ravel(),minlength=6); cs=['#%02X%02X%02X'%tuple(int(clamp(v,0,255)) for v in ce[i][::-1]) for i in np.argsort(-n) if n[i]>.02*len(px)]
    else:
        cs=[]
        for t in re.findall(r'#[0-9A-Fa-f]{6}|#[0-9A-Fa-f]{3}\b|[A-Za-z]+',txt):
            if t[0]=='#': cs.append(('#'+''.join(c*2 for c in t[1:]) if len(t)==4 else t).upper())
            elif t.lower() in NAMES: cs.append(NAMES[t.lower()])
    if not cs: raise SystemExit('No colour found in %r. Send hex codes (#0E2A47, #FFB35A), colour names, or a picture.'%txt)
    fam=[]
    for c in cs: l,ch,h=rgb2lch(rgb(c)/255.); fam.append(dict(h=float(h),hd=float(h),hl=float(h),C=float(ch),L=float(l),L9=float(l),area=1./len(cs),mass=float(ch),hex=c))
    return cs,fam
class Pal:
    """what the worlds paint with"""
    def __init__(s,m,user=None,mode=None,seed=0):
        Lb=m['Lb']; red=m.get('red'); s.src='footage'; sent_=None
        if user:
            cs,fam=sent(user) if isinstance(user,str) else user; s.src='sent'; chrom=[f for f in fam if f['C']>.035]; pale=[f for f in fam if f['L']>.86 and f['C']<=.06]
            if mode is None: mode='light' if (fam[0]['L']>.84 or (pale and len(chrom)<=1 and Lb>.55)) else 'dark'
            if mode=='dark': base=chrom or fam; g=next((f for f in base if f['L']<.5),base[0]); Lb=clamp(Lb,.16,.42)
            else: g=fam[0]; Lb=clamp(g['L'],.88,.95)
            a=max([f for f in chrom if f is not g and abs((f['h']-g['h']+180)%360-180)>14 or (f is not g and g['C']<.04)],key=lambda f:f['C'],default=None); red=next((f for f in chrom if f['h']<38 or f['h']>348),None); sent_=a
            if mode=='light' and g['C']<.02 and a: g=dict(g,h=a['h'],hd=a['h'],hl=a['h'],C=.022,C9=.03)
            for f in (g,a): f and f.setdefault('C9',f['C'])
        else:
            fam=m['fam']; g=fam[0] if fam else None; far=lambda f:abs((f['h']-g['h']+180)%360-180)>26; lamp=[f for f in m['lamp'] if not g or far(f)]; a=max(lamp,key=lambda f:f['C']*f['L9']*f['area']**.25,default=None)
            if a is None and g: a=max([f for f in fam[1:] if far(f) and f['C']>.06],key=lambda f:f['C'],default=None)
        s.mode=mode or ('light' if Lb>.69 else 'dark'); s.quiet=g is None or g['C']<.018
        if g is None: g=dict(h=a['h'] if a else 255.,C=.012,C9=.02,L=Lb,L9=.6); g['hd']=g['hl']=g['h']
        s.two=a is not None; s.h1=g['h']; s.c1=g['C']; hd,hl=g['hd'],g['hl']; cb=clamp(max(g['C9'],g['C']*1.35),0,.20); cb=cb if s.quiet else max(cb,.085); s.h2=a['h'] if a else (hl if not s.quiet else 65.); s.c2=clamp(max(a['C9'],a['C']) if a else cb*1.1,.085,.19); w=lambda k:(hd+(((hl-hd+180)%360)-180)*k)%360
        if s.mode=='dark':
            s.key=clamp((Lb-.12)/.36); lamp_=s.two and not user and Lb<.27 and g['C']<.05; lo,hi=mix(.080,.130,s.key),clamp(max(g['L9'],Lb+.20),.54,.80); cd=clamp(max(g['C'],.03 if not s.quiet else .006)*1.1,0,.13); H=lambda k:(w(k)+(((s.h2-w(k)+180)%360)-180)*.80*smooth((k-.18)/.6))%360 if lamp_ else w(k); c9=max(cb,s.c2*.85) if lamp_ else cb
            s.ground=[hx(mix(lo,hi,k**.92),mix(cd*.45,c9,smooth(k/.72))*(1-.12*max(0,k-.7)/.3),H(k)) for k in np.linspace(0,1,17)]; s.k0=hx(.052,min(.026,cd*.5),hd); s.k1=hx(.115,min(.045,cd*.7),hd); s.tx=hx(.985,.012,s.h2); s.mu=hx(.84,.035 if not s.quiet else .015,H(1)); s.ln=hx(.99,.018,s.h2)
            s.gl=hx(.76,clamp(c9*1.05,.05,.17),H(1)); s.ac=hx(clamp(a['L9'] if a else .82,.76,.86),s.c2,s.h2); s.ac2=hx(.90,s.c2*.55,s.h2); s.figt=hx(.24,min(.07,c9*.6),H(.35)); s.figb=hx(.075,min(.03,cd*.5),hd); s.sh=s.k0
        else:
            Lw=clamp(Lb,.80,.95); cw=clamp(g['C'],.004,.10); s.key=1.0; an=[(0,Lw-.17,cw*1.25),(.45,Lw-.045,cw*1.08),(.72,Lw+.012,cw*.85),(1,.985,cw*.28)]; kx=[q[0] for q in an]; s.ground=[hx(np.interp(k,kx,[q[1] for q in an]),np.interp(k,kx,[q[2] for q in an]),w(k)) for k in np.linspace(0,1,17)]; ci=clamp(max(cw*.9,.022),0,.07); hi_=s.h2 if s.quiet or cw<.02 else hd
            s.k0=hx(.20,ci,hi_); s.k1=hx(.30,ci*1.2,hi_); s.tx=hx(.215,ci*.9,hi_); s.mu=hx(.43,ci*.8,hi_); s.ln=hx(.31,max(ci*1.1,.55*s.c2 if s.two or user else 0),s.h2 if (s.two and cw<.03) else hi_); s.gl=hx(.55,clamp(max(cw*1.5,.08),0,.17),hi_); s.ac=hx(.56,clamp(s.c2*1.2,.12,.20),s.h2); s.ac2=hx(.72,s.c2*.8,s.h2); s.figt=hx(.40,ci*1.6,hi_); s.figb=hx(.25,ci*1.2,hi_); s.sh=hx(.34,ci*1.1,hi_)
        if sent_ is not None and 'hex' in sent_ and ((s.mode=='dark' and sent_['L']>.60) or (s.mode=='light' and .35<sent_['L']<.72)): s.ac=sent_['hex']
        s.bad=hx(.66 if s.mode=='dark' else .55,clamp(red['C9'] if 'C9' in red else red['C'],.15,.20),red['h']) if red else hx(.62 if s.mode=='dark' else .52,.17,27.); s.lut=s._lut(s.ground); s.alut=s._lut([s.k0,hx(.30,s.c2*.7,s.h2),hx(.52,s.c2,s.h2),s.ac,s.ac2,s.tx if s.mode=='dark' else s.ac2])
    def _lut(s,cs): x=np.linspace(0,1,len(cs)); q=np.array([bgr(c) for c in cs]); v=np.linspace(0,1,256); return np.stack([np.interp(v,x,q[:,i]) for i in range(3)],-1).astype(np.float32)
    def map(s,v,lut=None): return (s.lut if lut is None else lut)[(np.clip(v,0,1)*255).astype(np.int32)]
    def at(s,k): c=s.lut[int(clamp(k)*255)]; return '#%02X%02X%02X'%tuple(int(round(v)) for v in c[::-1])
    def aat(s,k): c=s.alut[int(clamp(k)*255)]; return '#%02X%02X%02X'%tuple(int(round(v)) for v in c[::-1])
    def tone(s,n): return {'main':s.ln,'acc':s.ac,'bad':s.bad,'good':s.ln if s.mode=='dark' else s.gl,'dim':s.mu}.get(n,s.ln)
    def swatch(s,path):
        a=np.zeros((230,1200,4),np.uint8); sf,cv=on(a); x=0
        for i in range(120): cv.drawRect(skia.Rect.MakeXYWH(i*10,0,10,80),fill(s.at(i/119))); cv.drawRect(skia.Rect.MakeXYWH(i*10,80,10,60),fill(s.aat(i/119)))
        for i,c in enumerate((s.k0,s.k1,s.figt,s.gl,s.ln,s.tx,s.mu,s.ac,s.ac2,s.bad)): cv.drawRect(skia.Rect.MakeXYWH(i*120,140,120,90),fill(c))
        sf.flushAndSubmit(); cv2.imwrite(path,a[...,:3])
def grab(video,n=18,t0=0.3,t1=None):
    """n small frames spread over the video"""
    c=cv2.VideoCapture(video); N=int(c.get(7)); o=[]
    for i in np.linspace(max(2,N*.02),max(3,N*.97),n).astype(int):
        c.set(1,int(i)); ok,f=c.read()
        if ok: k=360/min(f.shape[:2]); o.append(cv2.resize(f,None,fx=k,fy=k,interpolation=cv2.INTER_AREA))
    c.release(); return o
def people(frames):
    """person masks and the median face box (fractions of the frame), None without a face"""
    from .vision import Segmenter,FaceDetector
    try: sg=Segmenter(frames[0].shape[1]>frames[0].shape[0]); fd=FaceDetector()
    except Exception as e: print('look: no face model here (%s); the middle of the frame is used'%str(e)[:80]); return None,None
    M=[]; B=[]
    for f in frames:
        rgb_=cv2.cvtColor(f,cv2.COLOR_BGR2RGB); M.append(sg.alpha(rgb_,temporal=False,work=270)); d=fd.detect(rgb_)
        if d: h,w=f.shape[:2]; b=d['box']; B.append((b[0]/w,b[1]/h,b[2]/w,b[3]/h))
    return M,(np.median(np.array(B),0).tolist() if len(B)>=max(2,len(frames)//5) else None)
