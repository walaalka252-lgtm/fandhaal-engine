# details.py - things for near pictures: written and printed papers, money, cases, tape machines, boards, hospital things. They stand on the height y you give, front along +z
import numpy as np, cv2, os, paths
from PIL import Image, ImageDraw, ImageFont
from shape import *; from things import picmat, nv
F_=lambda n,s: ImageFont.truetype(paths.font(n),int(s))
def _sheet(W,H,col,seed=0,k=1.): 
    from stuff import tn; r=np.random.default_rng(seed); n=512; a=cv2.resize(tn(n,300,5,seed+1),(W,H)); f=cv2.resize(tn(n,6,2,seed+2),(W,H)); o=np.array(col,np.float32)*(.93+.10*k*(a-.5)*2+.03*(f-.5))[...,None]; y,x=np.mgrid[0:H,0:W]; e=np.minimum(np.minimum(x,W-x),np.minimum(y,H-y))/min(W,H); return o*(1-.16*k*np.exp(-e*16))[...,None]
def written(lines,W=900,H=600,size=None,col=(24,28,70),paper=(236,229,208),seed=0,ruled=False,fold=True,bold=1.):   # a sheet with handwriting, as a picture: use it with picmat, notes(), or in a hand
    from ink import Ink; lines=[lines] if isinstance(lines,str) else list(lines); im=_sheet(W,H,paper,seed); n=len(lines); size=size or min(H/(n*2.3+.8),W/(max(len(q) for q in lines)*.62+1))
    if ruled: [cv2.line(im,(0,int(y)),(W,int(y)),(150,170,196),2,cv2.LINE_AA) for y in np.arange(H*.16,H,size*1.05)]
    if fold: x=W//2; im[:,x-1:x+1]*=.90; im[:,x+1:x+5]*=1.04; y=H//2; im[y-1:y+1]*=.92; im[y+1:y+5]*=1.03
    im=np.clip(im,0,255).astype(np.uint8); I=Ink(); [I.write(q,W/2,H*(k+1)/(n+1)+size*.36,size,0,1,w=max(3,size*.055*bold),col=col,center=True) for k,q in enumerate(lines) if q.strip()]; I.bake(H,W); I.drawover(im,9.); return im
def printed(lines,W=900,H=1200,paper=(232,226,210),col=(34,32,32),seed=0,head=None,stamp=None,photo=None,font='special-elite-400',size=None,small=True):
    """a typed page: head (large), lines (text or (label,value)), stamp (a word in red, slanted), photo (picture array), small: grey filling lines that nobody reads"""
    im=Image.fromarray(np.clip(_sheet(W,H,paper,seed),0,255).astype(np.uint8)); d=ImageDraw.Draw(im); y=H*.07; s=size or W*.046; r=np.random.default_rng(seed)
    if head: hs=min(W*.10,W*1.45/max(6,len(head))); d.text((W*.08,y),head,font=F_('zilla-slab-700',hs),fill=col); y+=hs*1.35; d.line([(W*.08,y),(W*.92,y)],fill=col,width=max(2,W//300)); y+=s*.9
    if photo is not None: ph=Image.fromarray(np.asarray(photo)[...,:3].astype(np.uint8)).resize((int(W*.30),int(W*.36))); im.paste(ph,(int(W*.62),int(y))); d.rectangle([W*.62-6,y-6,W*.92+6,y+W*.36+6],outline=(250,248,242),width=8)
    for q in lines:
        if isinstance(q,(tuple,list)): d.text((W*.08,y),str(q[0]),font=F_(font,s*.72),fill=(110,104,98)); d.text((W*.08,y+s*.80),str(q[1]),font=F_(font,s*1.15),fill=col); y+=s*2.35
        else: d.text((W*.08,y),str(q),font=F_(font,s),fill=col); y+=s*1.45
    while small and y<H*.93:
        x=W*.08
        while x<W*(.92-.22*r.random()): w=W*r.uniform(.02,.09); d.rectangle([x,y+s*.30,min(x+w,W*.92),y+s*.52],fill=(150,144,136)); x+=w+W*.014
        y+=s*.95
    o=np.asarray(im).copy()
    if stamp: fs=W*.105; f=F_('zilla-slab-700',fs); w=d.textlength(stamp,font=f); L=Image.new('L',(int(w+fs),int(fs*1.7)),0); e=ImageDraw.Draw(L); e.rounded_rectangle([6,6,L.width-6,L.height-6],fs*.16,outline=255,width=max(5,int(fs*.08))); e.text((fs*.5,fs*.22),stamp,font=f,fill=255); L=L.rotate(13,expand=True,resample=Image.BICUBIC); m=np.asarray(L).astype(np.float32)/255*cv2.resize(r.random((40,60)).astype(np.float32),(L.width,L.height))**.35; x,y=int(W*.30),int(H*.50); h_,w_=min(m.shape[0],H-y),min(m.shape[1],W-x); q=o[y:y+h_,x:x+w_].astype(np.float32); m=m[:h_,:w_,None]*.82; o[y:y+h_,x:x+w_]=(q*(1-m)+np.array([164,30,24])*m).astype(np.uint8)
    return o
def sheet(g,x,z,pic,w=.21,y=.76,ry=0.,curl=.012,seed=0,rough=.8):   # a paper with a picture lies on a table, a little curled
    pic=np.asarray(pic); h=w*pic.shape[0]/pic.shape[1]; m=picmat(g,pic,rough=rough) if not isinstance(pic,str) else pic; L=Loc(g,(x,y,z),ry); r=np.random.default_rng(seed); n=9; u=np.linspace(-1,1,n); a,b,c=r.uniform(.3,1,3); X=np.array([[(p*w/2,.0015+curl*(a*np.clip(p*q,0,1)**2+b*np.clip(-p*q,0,1)**2*.6+c*.25*p*p),q*h/2) for p in u] for q in u]); uv=np.array([[(p*.5+.5,.5-q*.5) for p in u] for q in u]); L.grid(X,m,uv=uv); return m
def notes_hand(M,pic,w=.12,X=None):   # a small paper with a picture (written()) for the hand: arrays for hold()
    g=Geo(M); pic=np.asarray(pic); h=w*pic.shape[0]/pic.shape[1]; m=picmat(g,pic,rough=.85); u=np.linspace(-1,1,9); P=np.array([[(x*w/2,y*h/2+h*.42,.020*x*x-.012*y*y+.022) for x in u] for y in np.linspace(-1,1,7)]); uv=np.array([[(.5+x*.5,.5+y*.5) for x in u] for y in np.linspace(-1,1,7)]); g.grid(P,m,uv=uv); return g.pack()
def _note(tone=(150,166,140),seed=0,W=640,H=272):   # a bank note of no country: lines, rosettes, a number
    im=Image.fromarray(np.clip(_sheet(W,H,(224,224,204),seed,.6),0,255).astype(np.uint8)); d=ImageDraw.Draw(im); c=tuple(int(v*.62) for v in tone); t=np.linspace(0,2*np.pi,700)
    d.rectangle([14,14,W-14,H-14],outline=c,width=7); d.rectangle([26,26,W-26,H-26],outline=tone,width=3)
    for cx,R in ((W*.5,H*.40),(W*.13,H*.22),(W*.87,H*.22)):
        for k in range(5): q=R*(.62+.09*k+.12*np.sin(t*(9+2*k)+k)); d.line([(cx+a*1.25,H/2+b) for a,b in zip(q*np.cos(t),q*np.sin(t))],fill=tone if k%2 else c,width=2)
    for y in np.arange(40,H-30,9): d.line([(W*.22,y),(W*.33,y+6*np.sin(y))],fill=tone,width=2); d.line([(W*.67,y),(W*.78,y+6*np.sin(y))],fill=tone,width=2)
    f=F_('zilla-slab-700',74); d.text((W/2,H/2),'100',font=f,fill=c,anchor='mm'); f=F_('zilla-slab-700',34); [d.text((x,y),'100',font=f,fill=c,anchor='mm') for x in (66,W-66) for y in (48,H-48)]; return np.asarray(im)
def money(g,x,z,y=.76,ry=0.,nx=4,nz=2,n=6,seed=0,tone=(150,166,140),messy=.5):   # bundles of bank notes in stacks: nx beside each other, nz behind each other, up to n high
    M=g.m; k=f'note{tone}'; r=np.random.default_rng(seed)
    if k not in M.n:
        picmat(g,_note(tone),k,rough=.8); a=np.zeros((128,64,3),np.float32)+np.array([206,206,188]); q=np.random.default_rng(3); a*=(.72+.34*np.repeat(q.random((128,1)),64,1)+.05*q.random((128,64)))[...,None]; picmat(g,np.clip(a,0,255).astype(np.uint8),k+'s',rough=.9)
    L=Loc(g,(x,y,z),ry); w,h,d=.156,.020,.068
    for i in range(nx):
        for j in range(nz):
            m=n if messy<=0 else max(1,int(n-r.integers(0,max(1,int(n*messy)+1)))); 
            for q in range(m):
                R=rotY(r.normal(0,.045)); p=np.array([(i-(nx-1)/2)*(w+.010)+r.normal(0,.0025),(q+.5)*(h+.0008),(j-(nz-1)/2)*(d+.010)+r.normal(0,.0025)]); [L.raw([p+R@np.array(v) for v in V],[[0,1,2],[0,2,3]],k+'s',uv=[[0,0],[1,0],[1,1],[0,1]]) for V in (((-w/2,-h/2,d/2),(w/2,-h/2,d/2),(w/2,h/2,d/2),(-w/2,h/2,d/2)),((w/2,-h/2,-d/2),(-w/2,-h/2,-d/2),(-w/2,h/2,-d/2),(w/2,h/2,-d/2)),((w/2,-h/2,d/2),(w/2,-h/2,-d/2),(w/2,h/2,-d/2),(w/2,h/2,d/2)),((-w/2,-h/2,-d/2),(-w/2,-h/2,d/2),(-w/2,h/2,d/2),(-w/2,h/2,-d/2)))]; L.box(.030,h+.0012,d+.0012,'paint:234-226-204',*p,R)
                if q==m-1 or True: V=((-w/2,h/2,d/2),(w/2,h/2,d/2),(w/2,h/2,-d/2),(-w/2,h/2,-d/2)); L.raw([p+R@np.array(v) for v in V],[[0,1,2],[0,2,3]],k,uv=[[0,0],[1,0],[1,1],[0,1]])
def loose_notes(g,rng,n,area,y=0.,tone=(150,166,140),worn=0.):   # single notes on the ground or a table; y may be a height function
    M=g.m; k=f'note{tone}{worn}'; x0,x1,z0,z1=area
    if k not in M.n: a=_note(tone).astype(np.float32); from_=np.array([120,104,78.]); b=cv2.resize(np.random.default_rng(5).random((9,18)).astype(np.float32),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)[...,None]; a=a*(1-worn*.7*np.clip(b,0,1))+from_*worn*.7*np.clip(b,0,1); picmat(g,np.clip(a*(1-.25*worn),0,255).astype(np.uint8),k,rough=.9)
    for i in range(n):
        a,b=rng.uniform(x0,x1),rng.uniform(z0,z1); yy=(float(y(a,b)) if callable(y) else y)+.003+.0012*i; R=rotY(rng.uniform(0,6.28))@rotX(rng.normal(0,.10))@rotZ(rng.normal(0,.10)); u=np.linspace(-1,1,7); c,e=rng.normal(0,.010,2); X=np.array([[np.array([a,yy,b])+R@np.array([p*.078,.004+c*p*p+e*p*q+abs(c)+abs(e),q*.033]) for p in u] for q in (-1,-.33,.33,1)]); g.grid(X,k,uv=np.array([[(p*.5+.5,.5-q*.5) for p in u] for q in (-1,-.33,.33,1)]))
def attache(g,x,z,y=.76,ry=0.,open_=0.,mat='leather_black',w=.46,d=.33,h=.10,lining='plain:wine'):   # a flat case; open_ 0..1.9 (angle of the lid). Gives back a Loc with the inside bottom at y=0
    L=Loc(g,(x,y,z),ry); hb=h*.60 if open_<=.02 else h*.62; metal='steel_brushed'; t=.010
    if open_<=.02: L.soft(w,h,d,mat,0,h/2,0,r=.012,k=4,n=2)
    else:
        L.box(w,t,d,mat,0,t/2,0); [L.box(w,hb,t,mat,0,hb/2,s*(d/2-t/2),r=.004) for s in (-1,1)]; [L.box(t,hb,d,mat,s*(w/2-t/2),hb/2,0,r=.004) for s in (-1,1)]; L.box(w-.022,.003,d-.022,lining,0,t+.002,0); [L.box(w-.022,hb-t,.003,lining,0,hb/2+t/2,s*(d/2-t-.002)) for s in (-1,1)]; [L.box(.003,hb-t,d-.022,lining,s*(w/2-t-.002),hb/2+t/2,0) for s in (-1,1)]
        R=rotX(-open_); o=np.array([0,hb,-d/2]); hl=h-hb; put_=lambda a: o+R@np.array(a,float); L.box(w,t,d,mat,*put_((0,hl-t/2,d/2)),R,r=.004); [L.box(w,hl,t,mat,*put_((0,hl/2,q)),R) for q in (t/2,d-t/2)]; [L.box(t,hl,d,mat,*put_((s*(w/2-t/2),hl/2,d/2)),R) for s in (-1,1)]; L.box(w-.022,.003,d-.022,lining,*put_((0,hl-t-.002,d/2)),R); L.soft(w*.8,.012,d*.45,lining,*put_((0,hl-t-.008,d*.36)),R,r=.005)
    [L.box(w+.003,.007,.004,metal,0,hb,s*(d/2)) for s in (-1,1)]; [L.box(.004,.007,d+.003,metal,s*(w/2),hb,0) for s in (-1,1)]
    for s in (-1,1): L.box(.050,.030,.006,metal,s*w*.32,hb,d/2+.002,r=.002); L.box(.030,.012,.010,'steel_brushed',s*w*.32,hb-.004,d/2+.006,r=.002)
    L.tube(curve([(-.068,hb-.012,d/2),(-.066,hb-.010,d/2+.028),(-.045,hb-.008,d/2+.038),(.045,hb-.008,d/2+.038),(.066,hb-.010,d/2+.028),(.068,hb-.012,d/2)],22),.0085,mat,10); return Loc(g,tuple(L.at((0,t+.004,0))),ry)
def attache_hand(M,mat='leather_black',w=.46,h=.33,d=.10):   # the flat case for carry(): it hangs from the hand
    g=Geo(M); L=Loc(g,(0,-.075-h/2,0),0.,rotY(np.pi/2)@rotX(np.pi/2)); L.soft(w,d,h,mat,0,0,0,r=.012,k=4,n=2); [L.box(w+.003,.007,.004,'steel_brushed',0,.01,q*h/2) for q in (-1,1)]; [L.box(.004,.007,h+.003,'steel_brushed',q*w/2,.01,0) for q in (-1,1)]
    g.tube(curve([(0,-.078,-.068),(0,-.045,-.064),(0,-.030,-.045),(0,-.030,.045),(0,-.045,.064),(0,-.078,.068)],22),.0085,mat,10); [g.box(.012,.030,.050,'steel_brushed',0,-.088,q*w*.32) for q in (-1,1)]; return g.pack()
def parapack(g,x,z,y=0.,ry=0.,mat='canvas:86-88-58',strap='canvas:196-180-132',lying=False):   # a packed parachute with its straps
    L=Loc(g,(x,y,z),ry,None if not lying else rotY(ry)@rotX(-np.pi/2)); o=.30 if not lying else .0; L.soft(.38,.56,.20,mat,0,o,.11,r=.07,puff=.030); L.soft(.30,.30,.06,mat,0,o+.02,.225,r=.028,puff=.012); [L.box(.045,.60,.006,strap,s*.11,o,.262+.0*s,r=.002) for s in (-1,1)]; [L.box(.40,.040,.006,strap,0,o+q,.264) for q in (.19,-.17)]
    for s in (-1,1): L.tube(curve([(s*.11,o+.27,.03),(s*.13,o+.38,.06),(s*.17,o+.30,.20),(s*.19,o+.05,.27),(s*.17,o-.20,.22),(s*.12,o-.29,.08)],24),.013,strap,6); L.box(.055,.045,.012,'steel_brushed',s*.183,o+.10,.262,rotZ(s*.1),r=.003)
    L.tube(curve([(.06,o+.10,.275),(.03,o+.13,.31),(-.03,o+.13,.31),(-.06,o+.10,.275)],16),.008,'gloss:red',8); L.box(.14,.09,.003,'paint:beige',0,o-.05,.262)
def tie(g,x,z,y,ry=0.,mat='plain:black',R=None):   # a tie laid down: clip at the top
    L=Loc(g,(x,y,z),ry,R); t=np.linspace(0,1,26); c=np.stack([.035*np.sin(t*4.2),.010+.004*np.sin(t*9),-.22+.46*t],1); w=np.where(t<.90,.013+.024*t**1.4,np.maximum(.002,(1-t)/.10*.037)); X=np.array([[c[i]+np.array([s*w[i],.004*(1-s*s),0]) for s in (-1,-.4,.4,1)] for i in range(26)]); L.grid(X,mat); L.soft(.042,.022,.042,mat,0,.014,-.235,r=.010); L.box(.050,.004,.012,'steel_brushed',0,.018,-.262)
def taperec(g,x,z,y=.76,ry=0.,mat='satin:74-78-76'):   # a tape machine with two reels
    L=Loc(g,(x,y,z),ry); L.soft(.42,.13,.34,'walnut',0,.065,0,r=.012); L.box(.40,.012,.32,mat,0,.134,0,r=.004); 
    for s in (-1,1): c=(s*.095,.142,-.045); L.lathe([[0,.012],[.022,.012],[.024,0]],'steel_brushed',c,20); L.lathe([[.024,.004],[.074 if s<0 else .050,.004],[.074 if s<0 else .050,.010],[.024,.010]],'plastic:70-44-30',c,40); [L.box(.074,.0018,.022,'metal:200-202-204',c[0]+np.cos(a)*.052,c[1]+.013,c[2]+np.sin(a)*.052,rotY(-a)) for a in np.arange(3)*2.094+s]; L.lathe([[.080,.012],[.088,.012],[.088,.014],[.080,.014]],'metal:200-202-204',c,44)
    [L.box(.030,.018,.020,'plastic:cream' if k else 'gloss:red',-.10+k*.040,.147,.115,r=.003) for k in range(5)]; [L.lathe([[0,.02],[.014,.02],[.016,0]],'steel_brushed',(.14,.140,.085+k*.040),18) for k in range(2)]; L.box(.10,.026,.030,'steel_brushed',0,.150,.055,r=.005); L.lathe([[0,.002],[.030,.002],[.032,0]],'paint:beige',(.14,.140,.03),24)
def mic(g,x,z,y=.76,ry=0.,h=.26,mat='steel_brushed'): L=Loc(g,(x,y,z),ry); L.lathe([[0,.018],[.055,.016],[.062,0]],'gloss:black',seg=30); L.tube([(0,.01,0),(0,h*.70,-.01),(0,h*.86,.02)],.007,mat,10); L.soft(.052,.085,.040,'metal:150-152-154',0,h,.035,rotX(.25),r=.018); [L.box(.054,.004,.042,'gloss:black',0,h-.028+.014*k,.035-.0035*k,rotX(.25)) for k in range(5)]
def cctv(g,x,y,z,ry=0.,pitch=.35,mat='satin:206-206-200'): L=Loc(g,(x,y,z),ry); L.box(.10,.14,.02,mat,0,0,.01,r=.004); L.tube([(0,0,.02),(0,-.02,.14),(0,.03,.20)],.016,mat,12); R=rotX(pitch); q=lambda a: tuple(np.array([0,.06,.24])+R@np.array(a,float)); L.soft(.095,.095,.27,mat,*q((0,0,0)),R,r=.018); L.soft(.125,.012,.36,mat,*q((0,.058,.02)),R,r=.005); L.lathe([[.040,0],[.040,.03],[.034,.032],[.032,.012],[0,.012]],'gloss:black',q((0,0,.132)),26,R@rotX(np.pi/2),cap=False); g.m.n.get('redled') or g.m.add('redled',(.3,.02,.02),.4,.04,em=(3.,.12,.08),type=9); L.lathe([[0,.004],[.004,.002],[.004,0]],'redled',q((.034,-.036,.136)),10,R@rotX(np.pi/2))
def safe(g,x,z,y=0.,ry=0.,w=.62,h=.85,d=.55,open_=0.,mat='satin:58-72-68'):   # a steel safe with a dial; open_: angle of the door
    L=Loc(g,(x,y,z),ry); t=.05; [L.box(t,h,d,mat,s*(w/2-t/2),h/2,0,r=.006) for s in (-1,1)]; [L.box(w,t,d,mat,0,q,0,r=.006) for q in (t/2,h-t/2)]; L.box(w-.02,h-.02,t,mat,0,h/2,-d/2+t/2); L.box(w-2*t,.012,d-.12,'steel_brushed',0,h*.48,0); D=Loc(g,tuple(L.at((-w/2+.01,h/2,d/2-.02))),0.,rotY(ry-open_)); D.box(w-.02,h-.02,.060,mat,w/2-.01,0,.02,r=.008); D.box(w-.14,h-.14,.006,mat,w/2-.01,0,.053,r=.003); D.lathe([[0,.040],[.022,.040],[.026,.030],[.052,.028],[.055,0]],'steel_brushed',(w*.50,h*.12,.056),40,rotX(np.pi/2)); D.lathe([[0,.012],[.02,.012],[.022,0]],'steel_brushed',(w*.50,-h*.08,.056),20,rotX(np.pi/2)); [D.tube([(w*.50,-h*.08,.075),(w*.50+.075*np.cos(a),-h*.08+.075*np.sin(a),.085)],.008,'steel_brushed',8) for a in (.5,.5+2.094,.5+4.189)]; [L.box(.03,.09,.03,'steel_brushed',-w/2-.004,h/2+q,d/2,r=.004) for q in (-h*.3,h*.3)]
def flapboard(rows,W=1100,H=620,head='',col=(236,226,190)):   # the board of an airport or station: rows of short words; a picture for a lit or a plain sign
    im=Image.new('RGB',(W,H),(20,21,22)); d=ImageDraw.Draw(im); n=len(rows); top=int(H*.16) if head else int(H*.03); head and d.text((W*.03,H*.025),head,font=F_('zilla-slab-700',H*.095),fill=(232,196,70)); rh=(H-top)/n; cw=W/(max(sum(len(str(c))+1 for c in r) for r in rows)+1); f=F_('share-tech-mono-400',min(rh*.72,cw*1.72)); wd=[max(len(str(r[k])) for r in rows if k<len(r)) for k in range(max(len(r) for r in rows))]
    for i,r in enumerate(rows):
        x=cw*.5
        for k,c in enumerate(r):
            for ch in str(c).ljust(wd[k]): d.rounded_rectangle([x+1,top+i*rh+rh*.10,x+cw-2,top+(i+1)*rh-rh*.10],3,fill=(38,39,41)); d.text((x+cw/2,top+(i+.5)*rh),ch,font=f,fill=col,anchor='mm'); d.line([(x+1,top+(i+.5)*rh),(x+cw-2,top+(i+.5)*rh)],fill=(12,12,13),width=2); x+=cw
            x+=cw
    return np.asarray(im)
def seatrow(g,x,z,n=4,ry=0.,y=0.,mat='leather_black',metal='steel_brushed'):   # seats of a waiting hall
    L=Loc(g,(x,y,z),ry); w=.58; W=n*w; L.box(W,.05,.07,metal,0,.33,-.02,r=.006); [(L.tube([(q,.32,-.02),(q,.02,.20)],.018,metal,8),L.tube([(q,.32,-.02),(q,.02,-.24)],.018,metal,8)) for q in (-W/2+.25,W/2-.25)]
    for k in range(n): q=-W/2+(k+.5)*w; L.soft(.52,.09,.48,mat,q,.41,.02,rotX(-.06),r=.035,puff=.018); L.soft(.52,.44,.08,mat,q,.68,-.245,rotX(-.20),r=.035,puff=.018)
    for k in range(n+1): q=-W/2+k*w; L.tube(curve([(q,.34,.18),(q,.60,.20),(q,.62,.10),(q,.62,-.14),(q,.50,-.22)],18),.013,metal,8)
def dallah(g,x,z,y=.4,k=1.,mat='brass_brushed'): L=Loc(g,(x,y,z)); L.lathe(curve([[0,0],[.058,0],[.066,.02],[.056,.065],[.036,.105],[.040,.135],[.050,.150]],30)*k,mat,seg=32,cap=False); L.lathe(np.array([[.050,.150],[.040,.165],[.020,.185],[.010,.195],[.013,.210],[.006,.225],[0,.232]])*k,mat,seg=26); L.tube([np.array(q)*k for q in ((.045,.095,0),(.095,.125,0),(.125,.165,0),(.150,.160,0))],np.array([.014,.011,.008,.005])*k,mat,8); L.tube(curve([np.array(q)*k for q in ((-.045,.140,0),(-.095,.150,0),(-.105,.100,0),(-.080,.050,0),(-.058,.035,0))],20),.006*k,mat,8)
def hbed(g,x,z,ry=0.,y=0.,sheet='plain:white',metal='gloss:cream',up=.0):   # a hospital bed, head at -z
    L=Loc(g,(x,y,z),ry); 
    for s in (-1,1):
        L.tube([(-.44,0,s*.98),(-.44,.95 if s<0 else .75,s*.98),(.44,.95 if s<0 else .75,s*.98),(.44,0,s*.98)],.019,metal,10); [L.tube([(q,.40,s*.98),(q,.94 if s<0 else .74,s*.98)],.009,metal,6) for q in (-.29,-.145,0,.145,.29)]; L.tube([(s*.44,.42,-.98),(s*.44,.42,.98)],.016,metal,8)
    L.soft(.88,.16,1.90,'plain:cream',0,.52,0,r=.05,puff=.01); L.soft(.92,.07,1.35,sheet,0,.60,.28,r=.03,puff=.02); L.soft(.95,.30,1.20,sheet,0,.45,.36,r=.03); L.soft(.62,.13,.40,sheet,0,.665,-.70,rotX(.18),r=.055,puff=.045); [L.lathe([[0,-.012],[.03,-.012],[.034,0],[.03,.012],[0,.012]],'plastic:black',(a*.44,.034,b*.98),14,rotZ(np.pi/2)) for a in (-1,1) for b in (-1,1)]
def drip(g,x,z,y=0.): L=Loc(g,(x,y,z)); [L.tube([(0,.05,0),(.24*np.cos(a),.02,.24*np.sin(a))],.010,'steel_brushed',7) for a in np.arange(5)*1.257]; L.tube([(0,.04,0),(0,1.85,0)],.010,'steel_brushed',8); L.tube([(-.12,1.80,0),(-.12,1.86,0),(.12,1.86,0),(.12,1.80,0)],.007,'steel_brushed',7); L.lathe([[0,-.10],[.012,-.10],[.036,-.06],[.040,.06],[.022,.09],[0,.09]],'plastic:206-222-222',(.12,1.70,0),22,sx=1.,sz=.6); L.tube(curve([(.12,1.60,0),(.13,1.2,.06),(.20,.95,.20),(.36,.86,.30)],26),.0035,'plastic:206-222-222',6)
