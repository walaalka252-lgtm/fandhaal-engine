# geomap.py - paper maps from real data (Natural Earth coast lines, public relief), drawn in many different ways
from ink import *
import gzip
_T=None
def _data():
    global _T
    if _T is None:
        t=json.loads(gzip.open(os.path.join(paths.DATA,'map','countries.json.gz')).read()); sc,tr=np.array(t['transform']['scale']),np.array(t['transform']['translate']); arc=[np.cumsum(np.array(a,float),0)*sc+tr for a in t['arcs']]; ring=lambda r: np.concatenate([(arc[i] if i>=0 else arc[~i][::-1])[(0 if k==0 else 1):] for k,i in enumerate(r)])
        _T=[(g['properties'].get('name'),[[ring(r) for r in pl] for pl in ([g['arcs']] if g['type']=='Polygon' else g['arcs'] if g['type']=='MultiPolygon' else [])]) for g in t['objects']['countries']['geometries']]
    return _T
def countries(): return sorted(n for n,_ in _data() if n)
my=lambda lat: np.degrees(np.log(np.tan(np.pi/4+np.radians(np.clip(lat,-84,84))/2)))
_im={}
def _img(n):
    if n not in _im: _im[n]=cv2.imread(os.path.join(paths.DATA,'map',n),0)
    return _im[n]
class Map:   # Mercator window: lon0,lon1,lat0,lat1; W pixels wide
    def __init__(s,box,W=2856):
        lon0,lat0,lon1,lat1=box; s.box=box; s.a=(lon0,lon1,my(lat0),my(lat1)); s.k=W/(lon1-lon0); s.W=W; s.H=int(round((s.a[3]-s.a[2])*s.k)); land=np.zeros((s.H,s.W),np.uint8); s.P={}
        for n,pls in _data():
            for pl in pls:
                for off in (0,360,-360):
                    q=[s.px(r+[off,0]) for r in pl]; b=q[0]
                    if b[:,0].max()<-40 or b[:,0].min()>s.W+40 or b[:,1].max()<-40 or b[:,1].min()>s.H+40: continue
                    s.P.setdefault(n,[]).append(q); cv2.fillPoly(land,[np.round(r.clip(-3e4,6e4)*16).astype(np.int32) for r in q],255,cv2.LINE_AA,4)
        s.land=land.astype(np.float32)/255; lon=np.linspace(s.a[0],s.a[1],s.W); lat=np.degrees(2*np.arctan(np.exp(np.radians(np.linspace(s.a[3],s.a[2],s.H))))-np.pi/2); s._ll=(lon,lat)
        g=s.look('relief.jpg').astype(np.float32)/255; w=26*s.W/2856; s.rg=np.clip((g-cv2.GaussianBlur(g,(0,0),w))*2.2+.5,0,1); s.g=g
    def px(s,q): q=np.asarray(q,float); return np.stack([(q[...,0]-s.a[0])*s.k,(s.a[3]-my(q[...,1]))*s.k],-1)
    def look(s,n): im=_img(n); h,w=im.shape; lon,lat=s._ll; mx=(((lon+180)%360)/360*w-.5).astype(np.float32); m_=((90-lat)/180*h-.5).astype(np.float32); return cv2.remap(im,np.repeat(mx[None],s.H,0),np.repeat(m_[:,None],s.W,1),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    def floor(s): r=s.look('etopo.jpg').astype(np.float32)/255; r=cv2.GaussianBlur(r,(0,0),max(.6,s.k/15*.5)); lo=cv2.GaussianBlur(r,(0,0),min(90,s.k*2.2)); return np.clip((r-lo)*3.0,-.6,.6),lo
    def lines(s,th=2,skip=(('Somaliland','Somalia'),)):   # borders between countries; pairs in skip are drawn as one country
        m=np.zeros((s.H,s.W),np.uint8); g={a:b for a,b in skip}; F={}
        for n,L in s.P.items(): F.setdefault(g.get(n,n),[]).extend(L)
        for n,L in F.items():
            f=np.zeros((s.H,s.W),np.uint8); [cv2.fillPoly(f,[np.round(r.clip(-3e4,6e4)*8).astype(np.int32) for r in q],255,cv2.LINE_AA,3) for q in L]
            if n in g.values(): f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
            c,_=cv2.findContours((f>127).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); cv2.drawContours(m,c,-1,255,th,cv2.LINE_AA)
        m[:2]=0;m[-2:]=0;m[:,:2]=0;m[:,-2:]=0; return m.astype(np.float32)/255
    def coast(s,th=3): c,_=cv2.findContours((s.land>.5).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); m=np.zeros((s.H,s.W),np.uint8); cv2.drawContours(m,c,-1,255,th,cv2.LINE_AA); m[:3]=0;m[-3:]=0;m[:,:3]=0;m[:,-3:]=0; return m.astype(np.float32)/255
    def fill(s,names):
        m=np.zeros((s.H,s.W),np.uint8); names=[names] if isinstance(names,str) else list(names); names+=['Somaliland'] if 'Somalia' in names and 'Somaliland' in s.P and 'Somaliland' not in names else []
        for n in names:
            if n not in s.P: raise KeyError(f'no country {n!r} in this map; there are: '+', '.join(map(str,s.P)))
            for q in s.P[n]: cv2.fillPoly(m,[np.round(r.clip(-3e4,6e4)*16).astype(np.int32) for r in q],255,cv2.LINE_AA,4)
        return m.astype(np.float32)/255
def grid(s,step): 
    m=np.zeros((s.H,s.W),np.uint8); [cv2.line(m,(int((x-s.a[0])*s.k),0),(int((x-s.a[0])*s.k),s.H),255,1) for x in np.arange(np.ceil(s.a[0]/step)*step,s.a[1],step)]; [cv2.line(m,(0,int((s.a[3]-my(y))*s.k)),(s.W,int((s.a[3]-my(y))*s.k)),255,1) for y in np.arange(-80,81,step)]; return m.astype(np.float32)/255
def spline(P,n=26):   # smooth curve through the given places
    P=np.asarray(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2): t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    return np.vstack(o+[P[-1:]])
#            sea             land            coast           text            margin          line of the grid  relief waves
PAL=dict(
 teal=dict(sea=(72,98,106),land=(198,178,138),coast=(30,28,28),text=(24,30,36),rim=(214,200,166),grid=(222,226,214),wave=1),
 sepia=dict(sea=(196,176,138),land=(150,112,70),coast=(62,40,24),text=(58,36,22),rim=(222,204,164),grid=(120,92,60),wave=1),
 night=dict(sea=(26,38,62),land=(74,84,100),coast=(168,176,190),text=(206,212,220),rim=(38,46,64),grid=(120,136,160),wave=0),
 olive=dict(sea=(132,142,128),land=(164,152,106),coast=(40,42,30),text=(36,38,28),rim=(196,188,150),grid=(70,76,54),wave=0),
 desert=dict(sea=(116,154,152),land=(214,164,104),coast=(92,52,28),text=(74,42,26),rim=(230,206,162),grid=(238,226,196),wave=1),
 ink=dict(sea=(226,218,198),land=(208,196,168),coast=(26,24,26),text=(26,24,26),rim=(232,224,204),grid=(150,140,120),wave=1),
 blueprint=dict(sea=(30,66,116),land=(52,96,150),coast=(226,236,242),text=(228,238,244),rim=(26,56,100),grid=(150,180,210),wave=0),
 atlas=dict(sea=(168,196,202),land=(186,196,142),coast=(70,86,80),text=(40,52,60),rim=(230,226,206),grid=(120,150,158),wave=0),
 rose=dict(sea=(170,158,150),land=(196,132,112),coast=(82,34,34),text=(70,28,32),rim=(226,208,190),grid=(110,70,66),wave=1))
def chart(mp,pal='teal',names=(),busy=(),borders=False,rose=None,step=None,seed=0):
    """the picture of the map. names: (text, lon, lat, size=1., style 'big'|'land'|'sea'|'town'); busy: places (lon,lat) that must stay free of the compass"""
    C=PAL[pal]; h,w=mp.H,mp.W; u=w/2856.; a_=lambda c: np.array(c,np.float32); dark=sum(C['sea'])<260; sf,sl=mp.floor(); kz=min(1.,(55/max(20.,mp.k/u))**.8)*(1. if sum(C['sea'])<330 else .42); lo_=np.clip(cv2.GaussianBlur(sl,(0,0),16)-sl.mean(),-.3,.5); sea=a_(C['sea'])*np.clip(1+1.05*kz*sf+.75*(kz if sum(C['sea'])>330 else 1.)*lo_,.45,1.9)[...,None]; kr=min(1.,(90/max(30.,mp.k/u))**.5); land=a_(C['land'])*np.clip(.62+.36*(1-kr)+.72*kr*mp.rg,.45,1.25)[...,None]; L=mp.land[...,None]; a=sea*(1-L)+land*L; sh=cv2.GaussianBlur(mp.land,(0,0),9); a+=np.clip(sh-mp.land,0,1)[...,None]*(a_((60,66,58)) if not dark else a_((26,34,50)))
    if C['wave']:
        for d in (7,13,20): e=cv2.dilate((mp.land>.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*d+1,2*d+1))); c=np.abs(cv2.Laplacian(e*255,cv2.CV_16S)).astype(np.float32)>50; a=a*(1-.26*cv2.GaussianBlur(c.astype(np.float32),(0,0),.7)[...,None]*(1-L))
    cl=np.clip(np.maximum(mp.coast(3),mp.lines(2)*.7 if borders else 0),0,1)[...,None]; a=a*(1-cl*.86)+a_(C['coast'])*cl*.86; sp=mp.a[1]-mp.a[0]; step=step or (1 if sp<9 else 2 if sp<22 else 5 if sp<100 else 10); gr=grid(mp,step)[...,None]; a=a*(1-gr*.16)+a_(C['grid'])*gr*.16
    # the compass goes to the emptiest place, on the sea if there is one
    R=int(205*u); B=[mp.px(b) for b in busy]+[mp.px((n[1],n[2])) for n in names]; best=None
    if rose is None or rose:
        lm=cv2.boxFilter(mp.land,-1,(2*R,2*R))
        for x in range(R+110,w-R-109,max(20,R//4)):
            for y in range(R+110,h-R-109,max(20,R//4)):
                d=min([np.hypot(*(b-(x,y))) for b in B] or [999]); s_=min(d,3.2*R)/R-1.6*lm[y,x]-(4 if d<1.5*R else 0)
                if best is None or s_>best[0]: best=(s_,x,y)
        if best and best[0]>.4:
            cx,cy=best[1:]; ov=np.zeros((h,w),np.uint8)
            for k in range(32): an=k*np.pi/16; cv2.line(ov,(cx,cy),(int(cx+4000*np.sin(an)),int(cy-4000*np.cos(an))),46 if k%2==0 else 26,1,cv2.LINE_AA)
            [cv2.circle(ov,(cx,cy),max(2,int(r)),225,t,cv2.LINE_AA) for r,t in ((R,4),(R-16*u,2),(R-70*u,2),(26*u,3))]
            for k in range(72): an=k*np.pi/36; r0=R-16*u; r1=r0-(16 if k%2==0 else 9)*u; cv2.line(ov,(int(cx+r0*np.sin(an)),int(cy-r0*np.cos(an))),(int(cx+r1*np.sin(an)),int(cy-r1*np.cos(an))),215,2,cv2.LINE_AA)
            a=a*(1-ov[...,None]/255.*.78)+a_(C['text'])*ov[...,None]/255.*.78; ca,cb=(C['coast'],C['rim'])
            for k,rr,ww in [(j,R*.66,15*u) for j in range(1,16,2)]+[(j,R*.82,20*u) for j in range(2,16,4)]+[(j,R*1.12,27*u) for j in range(0,16,4)]:
                an=k*np.pi/8; tip=(cx+rr*np.sin(an),cy-rr*np.cos(an)); q=lambda s:(cx+ww*np.sin(an+s*np.pi/4)*1.35,cy-ww*np.cos(an+s*np.pi/4)*1.35)
                for s,c in ((1,ca),(-1,cb)): P=np.round(np.array([tip,q(s),(cx,cy)])*16).astype(np.int32); cv2.fillPoly(a,[P],tuple(map(float,c)),cv2.LINE_AA,4); cv2.polylines(a,[P],True,tuple(map(float,C['coast'])),2,cv2.LINE_AA,4)
    im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im)
    def put(t,lon,lat,f,s,sp,al,c=True): f=FT_(f,s); W1=[f.getlength(q)+sp for q in t]; x,y=mp.px((lon,lat)); X=(x-sum(W1)/2 if c else x+18*u)+np.r_[0,np.cumsum(W1)[:-1]]; [d.text((X_,y-s*.6),q,font=f,fill=al) for q,X_ in zip(t,X)]
    ST=dict(big=('marcellus-400',82,24,235),land=('marcellus-400',52,12,235),sea=('cormorant-garamond-600i',64,4,225),town=('cormorant-garamond-700i',42,0,250))
    for n in names:
        t,lon,lat=n[:3]; k=n[3] if len(n)>3 else 1.; st=n[4] if len(n)>4 else 'land'; f,s,sp_,al=ST[st]; put(t,lon,lat,f,int(s*k*u),sp_*k*u,al,st!='town')
        if st=='town': x,y=mp.px((lon,lat)); d.ellipse([x-6*u,y-6*u,x+6*u,y+6*u],fill=235)
    m=np.asarray(im).astype(np.float32)[...,None]/255*(.78+.4*(noise(h,w,6,2,5)-.5))[...,None]; a=a*(1-m)+a_(C['text'])*m
    n=noise(h,w,900,5,11+seed); a*=(1+.20*(n-.5))[...,None]; a+=(noise(h,w,4,2,12)[...,None]-.5)*13; st=np.clip(noise(h,w,330,4,13+seed)-.60,0,1)[...,None]; a=a*(1-st*1.1)+(a_((150,128,88)) if not dark else a_(C['sea'])*1.3)*st*1.1; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); b=74*u
    for ax,f in (('x',.25),('x',.5),('x',.75),('y',.5)): dd=np.abs((yy/h if ax=='y' else xx/w)-f)*(h if ax=='y' else w); a+=(np.exp(-(dd/2.6)**2)*30-np.exp(-((dd-9)/7)**2)*15)[...,None]*(.5 if dark else 1.)
    e=np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,h-1-yy)); cr=a_(C['rim'])*(1+.16*(n-.5))[...,None]; k=np.clip((b-e)/1.2+.5,0,1)[...,None]; a=a*(1-k)+cr*k; dg=step/2 if step<5 else step/5; lx=(np.floor(mp._ll[0]/dg).astype(int)%2==0)[None,:]; ly=(np.floor(mp._ll[1]/dg).astype(int)%2==0)[:,None]; zb=np.where((yy<b)|(yy>h-b),lx,ly); band=((e>b-26*u)&(e<b-10*u)&zb).astype(np.float32); ln=((np.abs(e-(b-8*u))<1.6)|(np.abs(e-(b-28*u))<1.6)|(np.abs(e-(b-40*u))<2.6)).astype(np.float32); q=np.clip(cv2.GaussianBlur(np.maximum(band,ln),(0,0),.7),0,1)[...,None]*.85; a=a*(1-q)+a_(C['coast'])*q; ed=np.clip(1-e/(26+20*noise(h,w,120,3,15)),0,1)[...,None]; a*=1-.45*ed; return np.clip(a,0,255).astype(np.uint8)
