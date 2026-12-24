"""The scenes: what is shown, where and when. Every scene is drawn by the world of the video, so it never looks the same twice.
Each text or thing appears on the word that names it (found in the speech by itself, or "at": "@word" / seconds)."""
from .g import *
from . import shapes as Z
DRAW=bez(.42,.02,.28,1)
def norm(x): return re.sub(r"[^\w']+",'',str(x).lower()).replace("'",'').replace('’','')
def same(a,b):
    """a written word against a spoken one: 1912 = 1912-kii, hadaf = hadafka"""
    if not a or not b: return False
    if a==b: return True
    n=min(len(a),len(b)); d=a[0].isdigit() or b[0].isdigit()
    return (n>=4 or (d and n>=1)) and (a.startswith(b) or b.startswith(a)) and abs(len(a)-len(b))<=(4 if not d else 6)
class Box:
    def __init__(s,x,y,w,h): s.x,s.y,s.w,s.h=float(x),float(y),float(w),float(h); s.cx,s.cy=x+w/2,y+h/2; s.x1,s.y1=x+w,y+h; s.tall=h>w*.92
    def sub(s,a,b,c,d): return Box(s.x+s.w*a,s.y+s.h*b,s.w*(c-a),s.h*(d-b))
class Beat:
    """one scene with its times. t0 = in, t1 = leaves"""
    def __init__(s,d,t0,t1,words,seed,first=True,last=True): s.d=d; s.t0,s.t1=t0,t1; s.W=[w for w in words if t0-.35<=w['a']<t1+.05]; s.seed=seed; s.v=int(d.get('v',seed%3)); s.dur=.62; s.out=(t1-.02,.5)
    def g(s,k,x=None): v=s.d.get(k); return x if v in (None,'') else v
    def o(s,t): return SOFT((t-s.t1)/s.dur)
    def sec(s,x,dflt):
        if x is None: return dflt
        if isinstance(x,(int,float)): return float(x)
        m=re.match(r'@(.+?)([+-]\d*\.?\d+)?$',str(x).strip()); q=norm(m.group(1)) if m else ''; c=[w['a'] for w in s.W if same(q,norm(w['w']))]; return (c[0] if c else dflt)+float(m.group(2) or 0) if m else dflt
    def times(s,txt,dflt,step=.10,after=-1e9):
        """when each word of a text is said; words that are not said follow their neighbours"""
        tk=[norm(x) for x in str(txt).split()]; o=[None]*len(tk); j=0; sp=[norm(w['w']) for w in s.W]
        for i,q in enumerate(tk):
            for n in range(j,len(sp)):
                if s.W[n]['a']>=after and same(q,sp[n]): o[i]=s.W[n]['a']-.05; j=n+1; break
        if all(v is None for v in o): return [None if dflt is None else dflt+i*step for i in range(len(tk))]
        f=next(i for i,v in enumerate(o) if v is not None)
        for i in range(f-1,-1,-1): o[i]=max(s.t0,o[i+1]-step)
        for i in range(f+1,len(o)):
            if o[i] is None: o[i]=o[i-1]+step
            o[i]=max(o[i],o[i-1]+.03)
        return o
    def order(s,items,a=.12,b=.72):
        """the times of things that are named one after the other"""
        o=[]; n=len(items)
        for j,i in enumerate(items): o.append(max(s.when(i,s.n(j,n,a,b),(o[-1]+.12) if o else -1e9),(o[-1]+.25) if o else -1e9))
        return o
    def when(s,it,dflt,after=-1e9):
        """time of an item: its own "at", or the word of its label"""
        if isinstance(it,dict):
            if it.get('at') is not None: return s.sec(it['at'],dflt)
            q=it.get('label') or it.get('n') or ''
        else: q=it or ''
        t=s.times(q,None,0,after) if q else [None]
        if t[0] is None and after>0: t=s.times(q,None,0) if q else [None]; t=[None] if t[0] is not None and t[0]<after else t
        return dflt if t[0] is None else t[0]
    def n(s,i,n,a=.12,b=.72):
        """default time of item i of n"""
        return s.t0+.25+(s.t1-s.t0)*(a+(b-a)*(i/max(1,n-1) if n>1 else 0))-.25*(i==0)
def wrap(txt,font,size,maxw,track,lines):
    ws=str(txt).split(); L=[[]]
    for q in ws:
        if L[-1] and tw(' '.join(L[-1]+[q]),font,size,track)>maxw: L.append([])
        L[-1].append(q)
    return L if len(L)<=lines and all(tw(' '.join(l),font,size,track)<=maxw*1.001 for l in L) else None
def flow(w,b,txt,x,y,maxw,size,align='l',tone='main',font=None,lines=2,lead=1.02,at=None,rev=None,least=.42):
    """a text in one to three lines, every word on its own moment. y = top. returns the height used"""
    if not txt: return 0
    f=font or w.big; tr=w.track if font is None else -.005; txt=str(txt).upper() if (w.upper and font is None) else str(txt); sz=size; L=None
    while L is None and sz>size*least: L=wrap(txt,f,sz,maxw,tr,lines); sz=sz if L else sz*.94
    if L is None: L=[str(txt).split()]; sz=fit(txt,f,sz,maxw,tr)
    T=b.times(txt,at if at is not None else b.t0+.2,.09,at-.12 if at is not None else -1e9); ch=capheight(f,sz); y0=y+ch; i=0; sp=tw('a a',f,sz,tr)-2*tw('a',f,sz,tr)-tr*sz*0
    for n,l in enumerate(L):
        ww=[tw(q,f,sz,tr) for q in l]; tot=sum(ww)+sp*(len(l)-1); X=x-(tot if align=='r' else tot/2 if align=='c' else 0)
        for q,v in zip(l,ww): w.word(q,X,y0+n*sz*lead,sz,T[i],'l',tone,b.out,f,track=tr,rev=rev,d=.8); X+=v+sp; i+=1
    return ch+(len(L)-1)*sz*lead+sz*.10
def tall(w,b,txt,size,maxw,font=None,lines=2,lead=1.02,least=.42):
    """height that flow() will use"""
    if not txt: return 0
    f=font or w.big; tr=w.track if font is None else -.005; txt=str(txt).upper() if (w.upper and font is None) else str(txt); sz=size; L=None
    while L is None and sz>size*least: L=wrap(txt,f,sz,maxw,tr,lines); sz=sz if L else sz*.94
    if L is None: L=[1]; sz=fit(txt,f,sz,maxw,tr)
    return capheight(f,sz)+(len(L)-1)*sz*lead+sz*.10
def words(w,b,R,big,small,align='l',size=None,mid=False,tone='main',above=False,small2=None):
    """a big line and a quieter one; mid = centred in the height of R"""
    S=G.S; size=size or min(R.w*.21,(176 if G.TALL else 158)*S)
    for _ in range(9):
        ss=clamp(size*.36,46*S,62*S); gap=size*.24; hb=tall(w,b,big,size,R.w); hs=tall(w,b,small,ss,R.w,w.small,2,1.16); H=hb+(gap+hs if small else 0)
        if H<=R.h: break
        size*=.92
    y=R.y+(R.h-H)/2 if mid else R.y; x=R.x if align=='l' else R.x1 if align=='r' else R.cx
    if hasattr(w,'hush'): w.hush(R.x-50*S,y-50*S,R.x1+50*S,y+H+50*S)
    w.flush()
    if above and small: h=flow(w,b,small,x,y,R.w,ss,align,'dim',w.small,2,1.16); y+=h+gap; flow(w,b,big,x,y,R.w,size,align,tone); return y+hb
    h=flow(w,b,big,x,y,R.w,size,align,tone); 
    if small: y+=h+gap; flow(w,b,small,x,y,R.w,ss,align,'dim',w.small,2,1.16,at=b.t0+.75); h=hs
    return y+h
def hush(w,R,p=40):
    if hasattr(w,'hush'): w.hush(R.x-p*G.S,R.y-p*G.S,R.x1+p*G.S,R.y1+p*G.S)
def thing(w,b,t,spec,cx,cy,px,at,tone='main',dim=0.,d=1.25,seed=0,floaty=1.0,metre=False):
    """one thing round a centre; people stand on cy + px/2"""
    if spec is None: return
    sh=Z.get(spec,seed+b.seed); k=P(t,at-.12,d,DRAW)
    if k<=0: return
    dx,dy=math.sin(t*.55+seed)*5*G.S*floaty,math.sin(t*.8+seed*2.1)*6*G.S*floaty
    if sh.foot is not None or sh.key[:4] in('head','bust'):
        x0,y0,x1,y1=sh.box(); z=px/1.78 if metre and sh.key[:2]=='p:' else px/max(.2,y1-y0,(x1-x0)*.85); w.shape(sh,cx-(x0+x1)/2*z,cy+px/2-y1*z,z,k,tone,dim,b.o(t))
    else: w.shape(sh,cx+dx,cy+dy,px,k,tone,dim,b.o(t))
def roll(w,b,txt,x,y,size,t0,align='l',tone='main',f=None):
    """a number whose digits turn softly into place"""
    w.flush(); f=f or w.big; tr=w.track; gl,W_=glyphs(txt,f,size,x,y,align,tr); ch=capheight(f,size); t=w.t; n=len(gl); c=w.tcol(tone); sc,sa=w.shade(); o=P(t,b.out[0],b.out[1],SOFT); adv=[(gl[i+1][2] if i+1<n else gl[0][2]+W_)-g[2] for i,g in enumerate(gl)]
    for i,(g,ch_) in enumerate(zip(gl,txt)):
        a=P(t,t0+i*.05,.55)*(1-o)
        if a<=.004: continue
        if not ch_.isdigit(): p=tpath(ch_,f,size,g[2],y); w.cv.drawPath(p,fill(c,a)); continue
        k=P(t,t0+i*.05,1.55,bez(.2,.7,.2,1)); d=int(ch_); st=4 if i or n==1 else 2; v=(1-k)*-st; j=math.floor(v); q=v-j; h=ch*1.42; w.cv.save(); w.cv.clipRect(skia.Rect.MakeLTRB(g[2]-size*.2,y-ch*1.20,g[2]+adv[i]+size*.2,y+ch*.20))
        for m,off in ((j,-q*h),(j+1,(1-q)*h)):
            u=clamp(1-abs(off)/h*1.25)
            if m>0 or u<=.01: continue
            s_=str((d+m)%10); gw=tw(s_,f,size); z=min(1.,max(.55,adv[i]/max(1,gw))) if m!=0 else 1.; X=g[2]+(adv[i]-gw*z)/2 if m!=0 else g[2]; p=xform(tpath(s_,f,size,0,0),z,1,X,y+off); sa>0 and w.cv.drawPath(p,fill(sc,sa*a*u*.8,MaskFilter=bmask(size*.10))); w._letter(xform(p,1000/size,1000/size,0,0),c,a*u,0,size,g,tone,1.) if w.key=='nal' and False else w.cv.drawPath(p,fill(c if w.key!='nal' else w.P.ac2,a*u))
        w.cv.restore()
    if getattr(w,'log',None) is not None and t>t0+.5 and o<=0: w.log.append((txt,gl[0][2],y-ch,gl[0][2]+W_,y,size))
    return W_
# ---------------------------------------------------------------- the scenes
def eray(w,b,t,R):
    """a word that matters, with one thing beside it. big, small, thing, tone"""
    th=b.g('thing'); big,small=b.g('big'),b.g('small'); at=b.when(b.d.get('thing_at') and {'at':b.d['thing_at']} or big,b.t0+.2); at=min(at,b.t1-1.2); v=b.v
    if not th:
        if hasattr(w,'motif'): w.motif(P(t,b.t0,1.4)*(1-b.o(t)),(R.cy)/G.H,.12)
        Q=R.sub(.02,.08,.98,.92); y=words(w,b,Q,big,small,'c' if v!=0 else 'l',mid=True,size=min(R.w*.27,(230 if G.TALL else 200)*G.S)); k=P(t,at+.35,1.3,SOFT); x0=Q.x if v==0 else R.cx-R.w*.16; w.line([(x0,y+46*G.S),(x0+R.w*.16,y+40*G.S),(x0+R.w*.32,y+48*G.S)],k,4.5,'acc',1-b.o(t)); return
    pk=P(t,at-.35,1.5,DRAW)
    if R.tall:
        ph=min(R.w*.58,R.h*.44); top=v!=2; Q=R.sub(0,.0,1,.36) if top else R.sub(0,.66,1,1); cy=R.y+R.h*.715 if top else R.y+R.h*.30; cx=R.cx+(0,.06,-.06)[v]*R.w; b.g('stage',b.seed%4!=3) and Z.get(th,0).foot is None and w.stage(cx,cy,ph*.67,pk,b.o(t)); thing(w,b,t,th,cx,cy,ph,at,b.g('tone','main')); words(w,b,Q,big,small,'c' if v else 'l',mid=not top)
    else:
        L=v!=1; ph=min(R.w*.32,R.h*.60); cx=R.x+R.w*(.77 if L else .23); b.g('stage',b.seed%4!=3) and Z.get(th,0).foot is None and w.stage(cx,R.cy,ph*.67,pk,b.o(t)); thing(w,b,t,th,cx,R.cy+(0 if Z.get(th,0).foot is None else R.h*.06),ph,at,b.g('tone','main')); words(w,b,R.sub(.02,0,.54,1) if L else R.sub(.46,0,.98,1),big,small,'l',mid=True)
def tiro(w,b,t,R):
    """a number that counts up, with as many marks as it says. n, unit, small, count, as ring|bars|dots"""
    n=str(b.g('n','')); m=re.match(r'([\d.,]+)(.*)',n); at=b.when({'n':n,'at':b.d.get('at_n')},b.t0+.2); S=G.S; val=float(m.group(1).replace(',','')) if m else None; k=P(t,at-.05,1.25,SOFT); year=val and 1500<val<2100 and '.' not in n and ',' not in n
    if val is not None: q=val*k if not year else val-round((1-k)*38); s_=('{:,.%df}'%(len(m.group(1).split('.')[1]) if '.' in m.group(1) else 0)).format(q) if ',' in m.group(1) or '.' in m.group(1) else str(int(round(q))); s_+=m.group(2)
    else: s_=n
    cnt=int(b.g('count',int(val) if val and val<=100 else 0)); kind=b.g('as',('ring','bars','dots')[b.seed%3]); o=b.o(t); K=P(t,at,1.9,SOFT); mark=int(b.g('mark',0))
    A=R.sub(0,.42,1,1) if R.tall else R.sub(.48,0,1,1); T_=R.sub(0,0,1,.40) if R.tall else R.sub(.02,0,.47,1)
    if cnt>1:
        ky='tick:%s:%d'%(kind,cnt)
        if ky not in Z._S:
            p=skia.Path(); 
            if kind=='ring':
                for i in range(cnt): a=2*math.pi*i/cnt-math.pi/2; e=.018 if cnt>24 else .026; q=rrp(-e/2,-.5,e,.15,e/2); m_=skia.Matrix(); m_.setRotate(math.degrees(a)+90); q.transform(m_); p.addPath(q)
            elif kind=='bars':
                g=1./cnt
                for i in range(cnt): h=.22+.20*math.sin(i*.9)**2+.10*math.sin(i*.37); p.addPath(rrp(-.5+i*g+g*.2,.25-h,g*.6,h,g*.28))
            else:
                c=max(2,int(math.ceil(math.sqrt(cnt*1.5)))); r=int(math.ceil(cnt/c)); g=1./c
                for i in range(cnt): p.addPath(rrp(-.5+(i%c)*g+g*.16,-.5*r*g+(i//c)*g+g*.16,g*.68,g*.68,g*.22))
            Z._S[ky]=Z.Shape(ky,p,p,lw=.02)
        w.shape(Z._S[ky],A.cx,A.cy,min(A.w*.86,A.h*.92),K,b.g('tone','main'),0,o)
    elif b.g('thing'): thing(w,b,t,b.g('thing'),A.cx,A.cy,min(A.w*.7,A.h*.8),at+.2)
    f=w.big; sz=min(R.w*(.40 if R.tall else .25),300*S); sz=fit(n,f,sz,T_.w*(1. if not b.g('unit') or not R.tall else .62),w.track); al='l'; un,sm=b.g('unit'),b.g('small'); hs=60*S if sm else 0; y=T_.y+(T_.h-(capheight(f,sz)+hs+(0 if R.tall else 70*S)))/2; hush(w,Box(T_.x,y-20*S,T_.w,sz+hs+80*S)); w.flush()
    if sm: flow(w,b,sm,T_.x,y,T_.w,46*S,'l','dim',w.small,1); y+=hs+18*S
    y+=capheight(f,sz); 
    roll(w,b,n,T_.x,y,sz,at-.05,'l','acc' if w.P.two else 'main')
    if un: (flow(w,b,un,T_.x+tw(n,f,sz,w.track)+26*S,y-capheight(w.small,64*S),T_.w,64*S,'l','main',w.small,1) if R.tall else flow(w,b,un,T_.x+4*S,y+38*S,T_.w,70*S,'l','main',w.small,1))
STATES=('duufaan','lulasho','degan','nuur','buuq','madhan')
def _state(j,t,c,R,g):
    """threads inside a head: storm, swing, stillness, light, noise"""
    N,M={'duufaan':(96,150),'lulasho':(70,170),'degan':(32,90),'nuur':(90,60),'buuq':(16,200)}[j]; s=np.linspace(0,1,M)[None]; i=np.arange(N)[:,None]/N; I=np.ones((N,1)); c1=0
    if j=='duufaan': B=np.floor(i*4); v=i*4-B; a=2*np.pi*(s*1.55+B*.27)+v*.55; k=t*.95; x=.60*np.cos(a+k*.7+B)+.40*np.cos(2.31*a-k+B*1.7+v*1.3)+.16*np.sin(4.1*a+k*1.3+v*2); y=.60*np.sin(1.27*a-k*.5+B*2.1)+.40*np.sin(2.05*a+k*.8+v*1.5)+.15*np.cos(3.7*a-k*1.1+B); al=.20*np.sin(np.pi*s)**.5*I; w_=1.15
    elif j=='lulasho': a=2*np.pi*s+.25; z=.16+.92*i; r=.34*np.sin(t*1.5-i*1.5); X=np.sin(a)*z*1.04; Y=.70*np.sin(2*a)*z*(1+.16*np.sin(t*1.5+1.2)); x=X*np.cos(r)-Y*np.sin(r); y=(X*np.sin(r)+Y*np.cos(r))*1.1; al=.27*(.45+.55*np.abs(np.sin(a+t*1.1)))*I; w_=1.15
    elif j=='degan': Y=(np.arange(N)[:,None]+.5)/N*2-1; x=(s*2-1)*1.75*I; y=Y*1.35+.010*np.sin(6*x+t*.8+Y*9); al=np.full((N,M),.62); w_=1.5
    elif j=='nuur': a=2*np.pi*i+.15*np.sin(t*.4+i*9); r=(.10+1.05*s*(.72+.28*np.sin(i*77)**2)); x=np.cos(a)*r+.10*np.sin(s*5+t+i*20)*s; y=np.sin(a)*r+.10*np.cos(s*5-t+i*20)*s; al=.42*(1-s)**.7*(.6+.4*np.sin(t*1.8-s*6+i*4))*I; w_=1.3
    else: x=(s*2-1)*1.05*I; e=np.exp(-(x/.62)**2); y=e*(.42*np.sin(x*17+t*4+i*2.1)*np.sin(t*1.7+i*3)+.30*np.sin(x*31-t*5+i*5))*(.45+.55*i); al=.34*(1-np.abs(s*2-1)**3)*I; w_=1.5
    q=np.clip((g*1.35-i*.35),0,1); al=al*np.clip(q*1.15-(s if j not in('degan','buuq') else np.abs(s*2-1))+.15*q,0,.16)/.16*(q>0); return np.stack([x*R,y*R],-1)+np.array(c),al,w_
def _inside(w,path,fn,soft=5):
    """light that only shows inside a shape"""
    keep=w.L; w.L=None; fn(); L=w.L; w.L=keep
    if L is None: return
    m=np.zeros((G.H,G.W,4),np.uint8); s,cv=on(m); cv.drawPath(path,fill('#FFFFFF')); s.flushAndSubmit(); m=np.clip(cv2.GaussianBlur(m[...,3],(0,0),soft*G.S).astype(np.float32)/255*1.6-.55,0,1); L*=m[...,None]; w.L=L if keep is None else keep+L
def headwith(w,b,t,cx,by,H_,state,at,tone='main',face=1,label=None,dim=0.):
    """a head from the side with a state inside. by = where the neck ends"""
    sh=Z.head(face); z=H_/1.60; k=P(t,at-.1,1.3,DRAW); o=b.o(t); w.shape(sh,cx,by-.60*z,z,k,tone,dim,o)
    if k<=0 or state in(None,'madhan'): return
    c=(cx-.02*face*z,by-.60*z-.55*z); g=P(t,at+.35,1.45,SOFT)*(1-o)
    if g<=0: return
    if state in STATES:
        def f(): p,al,ww=_state(state,t,c,z*.345,g); w.threads(p,al*(1-o),ww,tone,w.P.gl)
        q=xform(sh.fill,z,z,cx,by-.60*z); c2=skia.Path(); c2.addRect(skia.Rect.MakeLTRB(cx-z,by-1.7*z,cx+z,c[1]+.44*z)); q2=skia.Op(q,c2,skia.PathOp.kIntersect_PathOp); w.flush(); _inside(w,w.campath(q2),f)
    else: thing(w,b,t,state,c[0],c[1],z*.52,at+.4,'acc')
def maskax(w,b,t,R):
    """one to three heads and what is inside them. heads [{state, label}], big, small"""
    hs=b.g('heads') or [{'state':b.g('state','duufaan')}]; n=len(hs); tx=b.g('big') or b.g('small')
    if R.tall: A=R.sub(0,.30 if tx else .05,1,1); T_=R.sub(0,0,1,.26)
    else: A=R.sub(0,.26 if tx and n>1 else .02,1,1) if n>1 else R.sub(.46,.02,1,1); T_=R.sub(.04,0,.96,.22) if n>1 else R.sub(.02,0,.50,1)
    H_=min(A.h*(.92 if not any('label' in h for h in hs) else .80),A.w/n*1.32); by=A.y+A.h*(.97 if not any('label' in h for h in hs) else .85)
    AT=b.order(hs,.02,.40)
    for i,h in enumerate(hs):
        cx=A.x+A.w*(i+.5)/n; at=AT[i]; f=1 if n>1 or b.v%2 else -1; headwith(w,b,t,cx+(0 if n>1 else 0),by,H_,h.get('state','duufaan'),at,h.get('tone','main'),f)
    for i,h in enumerate(hs):
        if h.get('label'): cx=A.x+A.w*(i+.5)/n; flow(w,b,h['label'],cx,by+20*G.S,A.w/n*.94,50*G.S,'c','main',w.small,2,at=AT[i])
    if tx: words(w,b,T_,b.g('big'),b.g('small'),'c' if n>1 or R.tall else 'l',mid=not(R.tall),size=min(T_.w*.17,130*G.S))
def laba(w,b,t,R):
    """two sides of one thing. left/right {label, small, thing|state, tone}, title"""
    L,Q=b.g('left',{}),b.g('right',{}); S=G.S; ti=b.g('title'); o=b.o(t); A=R.sub(0,.16 if ti else 0,1,1); stack=R.tall and b.v==2; k=P(t,b.t0+.1,1.2,SOFT)
    if stack: w.line([(A.x+A.w*.06,A.cy),(A.x+A.w*.94,A.cy)],k,3.2,'main',.8*(1-o)); cells=(A.sub(0,0,1,.47),A.sub(0,.53,1,1))
    else: w.line([(A.cx,A.y+A.h*.10),(A.cx,A.y+A.h*.92)],k,3.2,'main',.8*(1-o)); cells=(A.sub(0,0,.47,1),A.sub(.53,0,1,1))
    AT=b.order([L,Q],.05,.45)
    for i,(d,c) in enumerate(((L,cells[0]),(Q,cells[1]))):
        at=AT[i]; tn=d.get('tone','main' if i==0 else 'acc'); ft=d.get('thing') and Z.get(d['thing']).foot is not None; ph=min(c.w*((1.35 if ft else .72) if not stack else .34),c.h*(.60 if ft else .56) if not stack else c.h*.80); cx,cy=(c.cx,c.y+c.h*.36) if not stack else (c.x+c.w*.24,c.cy)
        if d.get('state') in STATES and d.get('state')!='madhan':
            g=P(t,at-.1,1.5,SOFT)*(1-o); g>0 and (w.flush(),(lambda q:w.threads(q[0],q[1]*1.0,q[2],tn))(_state(d['state'],t,(cx,cy),ph*.46,g)))
        elif d.get('thing'):
            if at-b.t0>1.1 and t<at+1.: thing(w,b,t,d['thing'],cx,cy,ph,b.t0+.35+.2*i,'dim',.80,seed=i)       # waits in the dark until it is named
            thing(w,b,t,d['thing'],cx,cy,ph,at,tn,seed=i)
    for i,(d,c) in enumerate(((L,cells[0]),(Q,cells[1]))):
        at=AT[i]; tn=d.get('tone','main' if i==0 else 'acc'); sz=min(c.w*(.20 if not stack else .13),96*S); y=c.y+c.h*(.70 if not stack else .36); x,al,mw=(c.cx,'c',c.w*.98) if not stack else (c.x+c.w*.46,'l',c.w*.54); hush(w,Box(x-(mw/2 if al=='c' else 0),y,mw,sz*1.6)); w.flush(); h=flow(w,b,d.get('label'),x,y,mw,sz,al,tn if tn in('bad','acc') else 'main',None,2,at=at); d.get('small') and flow(w,b,d['small'],x,y+h+18*S,mw,40*S,al,'dim',w.small,2,at=at+.3)
    if ti: words(w,b,R.sub(0,0,1,.13),ti,None,'c',size=min(R.w*.11,92*S))
def liis(w,b,t,R):
    """two to six things one after the other. items [{label, thing}], title, as jaranjar|saf|wareeg|buuro"""
    it=[i if isinstance(i,dict) else {'label':i} for i in b.g('items',[])]; n=max(1,len(it)); S=G.S; ti=b.g('title') or b.g('big'); o=b.o(t); A=R.sub(0,(.24 if R.tall else .22) if ti else 0,1,1); ths=any(i.get('thing') for i in it); kind=b.g('as') or (['jaranjar','saf','buuro'] if n<=4 else ['saf','wareeg'])[b.seed%(3 if n<=4 else 2)]
    at=b.order(it)
    if kind=='jaranjar':      # steps that go up
        cw=A.w/n
        for j,i in enumerate(it):
            u=j/max(1,n-1); x=A.x+cw*(j+.5); y=A.y+A.h*mix(.90,.50 if R.tall else .46,u); k=P(t,at[j]-.15,1.0,DRAW); ph=min(cw*(.80 if i.get('thing') and Z.get(i['thing']).foot is None else 1.35),A.h*.40); w.line([(x-cw*.44,y),(x+cw*.44,y)],k,5,'acc' if j==n-1 else 'main',1-o); i.get('thing') and thing(w,b,t,i['thing'],x,y-ph/2-(4 if Z.get(i['thing']).foot is not None else 16)*S,ph,at[j],i.get('tone','main'),seed=j,floaty=0 if Z.get(i['thing']).foot is not None else .5,metre=True)
        for j,i in enumerate(it): u=j/max(1,n-1); x=A.x+cw*(j+.5); y=A.y+A.h*mix(.90,.50 if R.tall else .46,u); flow(w,b,i.get('label'),x,y+26*S,cw*.94,min(cw*.20,46*S),'c','main',w.small,2,1.1,at=at[j])
    elif kind=='saf':         # a column of rows
        two=n>4 and not R.tall; m=(n+1)//2 if two else n; rh=min(A.h/m,(250 if n<=3 else 205)*S if R.tall else (220 if n<=3 else 180)*S); y0=A.cy-rh*m/2; f=.78*rh; X0=A.x+A.w*(.02 if not two else 0)
        def cell(j): return (X0+(A.w*.52 if two and j>=m else 0),y0+rh*((j%m if two else j)+.5))
        for j,i in enumerate(it):
            x,y=cell(j); k=P(t,at[j]-.15,1.1,DRAW); i.get('thing') and thing(w,b,t,i['thing'],x+f/2,y,f,at[j],i.get('tone','main'),seed=j,floaty=.4)
            if not i.get('thing'): w.dot(x+f*.35,y,17*S*k,(1-o)*k,'acc')
        for j,i in enumerate(it): x,y=cell(j); lx=x+f*(1.22 if ths else .75); sz=min(rh*.40,68*S); mw=(A.w*.48 if two else A.w)-f*1.25; hh=tall(w,b,i.get('label'),sz,mw,None,2); flow(w,b,i.get('label'),lx,y-hh/2+4*S,mw,sz,'l','main',None,2,at=at[j])
    elif kind=='wareeg':      # round a middle
        rx,ry=min(A.w*.40,A.h*.40),min(A.w*.40,A.h*.40)
        if not R.tall: rx=min(A.w*.36,A.h*.72)
        f=min(.62*ry,190*S)
        q=[(A.cx+rx*math.cos(a),A.cy+ry*math.sin(a)) for a in [-math.pi/2+2*math.pi*j/n+.04*math.sin((t-b.t0)*.3) for j in range(n)]]; u=np.linspace(-.5*np.pi,1.5*np.pi,601); X,Y=A.cx+rx*np.cos(u),A.cy+ry*np.sin(u); off=np.zeros(601,bool); ring=skia.Path()
        for (x,y),i in zip(q,it):      # the ring keeps clear of every thing and its name
            l=str(i.get('label') or ''); lw=min(f*1.7,tw(l,w.small,42*S,-.005))/2+38*S; off|=(abs(X-x)<f*.54)&(Y>y-f*.68)&(Y<y+f*.34); off|=(abs(X-x)<lw)&(Y>y+f*.34-34*S)&(Y<y+f*.34+tall(w,b,l,42*S,f*1.7,w.small,2,1.1)+30*S) if l else False
        for r in np.split(np.arange(601),np.flatnonzero(np.diff(off.astype(np.int8)))+1): len(r)>3 and not off[r[0]] and ring.addPath(poly(np.c_[X[r],Y[r]]))
        n>1 and w.line(ring,P(t,b.t0+.1,2.0,SOFT),2.6,'main',.6*(1-o))
        for j,i in enumerate(it): thing(w,b,t,i.get('thing') or 'circle',q[j][0],q[j][1]-f*.18,f*.72,at[j],i.get('tone','main'),seed=j,floaty=.4)
        for j,i in enumerate(it): flow(w,b,i.get('label'),q[j][0],q[j][1]+f*.34,f*1.7,42*S,'c','main',w.small,2,1.1,at=at[j])
    else:                     # peaks of a land, each with its flag
        base=A.y+A.h*.96; pts=[]; xs=np.linspace(A.x-60*S,A.x1+60*S,260); y=np.zeros_like(xs); hh=[]
        for j in range(n): c=A.x+A.w*(j+.62)/(n+.2); h=A.h*mix(.42,.74,(j+1)/n) if b.v!=1 else A.h*(.42+.30*((j*7+b.seed)%3)/2); e=P(t,at[j]-.2,1.5,SOFT)*(1-o); hh.append((c,h,e)); y=np.maximum(y,h*e*np.exp(-np.abs((xs-c)/(A.w*.115))**1.55))
        for q in range(9 if R.tall else 8): f=1-q/9.; w.line(np.c_[xs,base+q*7*S-y*f**1.25-(6*np.sin(xs*.02/S+q+t*.6))*S],P(t,b.t0,1.4,SOFT),2.6 if q else 4,'main',(1-o)*(1-.085*q),0.)
        for j,(c,h,e) in enumerate(hh):
            k=P(t,at[j]+.35,.9,DRAW); w.line([(c,base-h),(c,base-h-62*S)],k,3,'acc',1-o); k>0 and w.dot(c,base-h-62*S,15*S*k,1-o,'acc')
        for j,(c,h,e) in enumerate(hh): f=min(A.w/n*.22,52*S); mw=A.w/n*1.15; lx=clamp(c,A.x+mw*.42,A.x1-mw*.42); hl=tall(w,b,it[j].get('label'),f,mw,None,2); flow(w,b,it[j].get('label'),lx,base-h-90*S-hl,mw,f,'c','main',None,2,at=at[j])
    if ti: words(w,b,R.sub(0,0,1,.18),ti,b.g('small'),'l' if kind in('saf','jaranjar') else 'c',size=min(R.w*.13,112*S))
def goob(w,b,t,R):
    """a place. place buuro|ciid|magaalo|miyi|bad, thing or person in it, big, small, sky qorrax|dayax"""
    pl=b.g('place','ciid'); S=G.S; W_,H_=G.W,G.H; o=b.o(t); z=max(W_*.62,H_*.44); gy=R.y1-(R.h*.05); sd=b.seed; k=P(t,b.t0-.1,1.9,SOFT); pan=(t-b.t0)*9*S
    sx=R.x+R.w*(.74 if b.v!=1 else .26); sky=b.g('sky')
    if sky: r=(92 if sky=='dayax' else 120)*S; q=skia.Path(); q.addCircle(0,0,.5); ky='disc'; Z._S.setdefault(ky,Z.Shape(ky,q,q,lw=.02)); w.shape(Z._S[ky],sx,mix(gy-R.h*.30,R.y+R.h*.36,P(t,b.t0,3.2,ENTER)),r*2,P(t,b.t0,1.4),'acc',0,o)
    if pl=='bad':
        for q in range(7): y=gy-R.h*.20+q*R.h*.040; a=(5+q*2.0)*S; xs=np.linspace(-20,W_+20,120); w.line(np.c_[xs,y+a*np.sin(xs*(.013-.0011*q)/S+t*(.9+.12*q)+q*1.7)],P(t,b.t0-.1+.06*q,1.5,SOFT),2.4+.5*q,'main',(1-o)*(.40+.09*q),0.)
        hy=gy-R.h*.20
    else:
        for l,(dm,dy,sp) in enumerate(((.78,-.20,.35),(.42,-.09,.65),(0,.02,1.))): sh=Z.place(pl,sd,2-l); w.shape(sh,W_/2-pan*sp*.5+(12*l-12)*S,gy+R.h*dy+(1-k)*90*S*(l+1),z,k,'main',dm,o)
        hy=gy+R.h*.02
    th=b.g('thing') or b.g('who')
    if th:
        at=b.when(b.d.get('thing_at') and {'at':b.d['thing_at']} or '',b.t0+.5); foot=Z.get(th,sd).foot is not None; ph=R.h*(.40 if foot else .36) if R.tall else R.h*.46; x=R.x+R.w*((.5,.70,.30)[b.v] if R.tall else (.70,.66,.32)[b.v]); y=hy-ph/2+(R.h*.012 if foot else -R.h*.02 if pl!='bad' else math.sin(t*.9)*7*S+ph*.10); thing(w,b,t,th,x,y,ph,at,b.g('tone','main'),seed=1,floaty=0 if foot else .6)
    if b.g('big'): words(w,b,R.sub(.0,.02,1,.36) if R.tall else (R.sub(.02,.06,.56,.62) if b.v!=2 else R.sub(.44,.06,.98,.62)),b.g('big'),b.g('small'),'l' if not R.tall or b.v==0 else 'c')
def dad(w,b,t,R):
    """many people, one of them stands out. big, small, who"""
    S=G.S; o=b.o(t); gy=R.y1+(R.h*.02); sd=b.seed; pan=(t-b.t0)*S; hm=R.h*(.40 if R.tall else .52); xc=R.x+R.w*((.5,.62,.38)[b.v])
    for l,(sc,dm,dy,sp) in enumerate(((.50,.82,-.150,4),(.70,.55,-.075,8))): z=hm*sc/1.75; w.shape(Z.crowd(sd+l,int(G.W/z/.60),G.W/z*1.15),G.W/2-pan*sp,gy+R.h*dy,z,P(t,b.t0-.1+.15*l,1.5,SOFT),'dim' if w.key in('xiddig','habeen') else 'main',dm,o)
    z=hm/1.75; at=b.when(b.d.get('thing_at') and {'at':b.d['thing_at']} or '',b.t0+.7); thing(w,b,t,'qof:'+b.g('who','taagan'),xc,gy-hm/2,hm,at,'acc',seed=2,floaty=0)
    if b.g('front',True): z2=hm*1.55/1.75; w.shape(Z.crowd(sd+5,max(2,int(G.W/z2/.9)),G.W/z2*1.2,hole=.95),xc-pan*15,gy+R.h*.26,z2,P(t,b.t0+.1,1.6,SOFT),'main',.25,o)
    if b.g('big') or b.g('small'): words(w,b,R.sub(0,.0,1,.34) if R.tall else R.sub(.02,.0,.98,.32),b.g('big'),b.g('small'),'c')
def qof(w,b,t,R):
    """one person and a thought. who fadhi|socda|naag|carruur…, big, small, think true"""
    S=G.S; o=b.o(t); who=b.g('who','fadhi'); L=b.v!=1; hm=R.h*(.42 if R.tall else .60); x=R.x+R.w*((.60 if L else .40) if R.tall else (.76 if L else .24)); gy=R.y1-R.h*.03; at=b.t0+.15; w.line([(R.x+R.w*(0 if R.tall else .5 if L else 0),gy),(R.x+R.w*(1 if R.tall else 1 if L else .5),gy)],P(t,b.t0,1.4,SOFT),3,'main',.7*(1-o)); thing(w,b,t,'qof:'+who,x,gy-hm/2,hm,at,'main',seed=0,floaty=0)
    if not b.g('think',True): w.stage(x,gy-hm*.52,hm*.52,P(t,b.t0+.1,1.6,DRAW),o)
    if b.g('think',True):
        g=P(t,b.t0+.9,2.2,SOFT)*(1-o)
        if g>0:
            sh=Z.person(who if who in Z.PEOPLE else 'taagan',b.seed); x0,y0,x1,y1=sh.box(); zz=hm/(y1-y0); hx_=x+((-.26 if who=='fadhi' else 0)-(x0+x1)/2*0)*zz*(1 if who!='fadhi' else .55); hy=gy-hm+.10*zz; N,M=40,90; s=np.linspace(0,1,M)[None]; i=np.arange(N)[:,None]/N; top=hm*1.05; X=hx_+(i-.5)*s**1.7*hm*1.25+np.sin(s*5-t*.9+i*4)*s*30*S; Y=hy-s*top+np.sin(i*17+t*.6)*s*14*S; w.flush(); w.threads(np.stack([X,Y],-1),.30*np.clip((g*1.25-s)/.25,0,1)*(1-s)**.8*(.6+.4*np.sin(t*1.5-s*7+i*5)),1.3,'main',w.P.gl)
    T_=R.sub(0,.0,1,.46) if R.tall else (R.sub(.02,.08,.52,.92) if L else R.sub(.48,.08,.98,.92)); words(w,b,T_,b.g('big'),b.g('small'),'l' if L or not R.tall else 'r',mid=not R.tall)
def jid(w,b,t,R):
    """a way from one point to another. stops [labels or {label, thing}], thing or who that travels, big"""
    st=[i if isinstance(i,dict) else {'label':i} for i in b.g('stops',[])] or [{'label':b.g('from','')},{'label':b.g('to','')}]; n=len(st); S=G.S; o=b.o(t); ti=b.g('big') or b.g('title'); A=R.sub(0,.24 if ti else 0,1,1); at=b.order(st,.02,.70)
    if R.tall: xs=[A.x+A.w*(.24 if j%2==0 else .70) for j in range(n)]; ys=[A.y+A.h*mix(.90,.12,j/max(1,n-1)) for j in range(n)]
    else: xs=[A.x+A.w*mix(.08,.90,j/max(1,n-1)) for j in range(n)]; ys=[A.y+A.h*(.70 if j%2==0 else .40)-A.h*.06*j/n for j in range(n)]
    q=[(xs[0]-(120 if not R.tall else 60)*S,ys[0]+(50 if not R.tall else 130)*S)]+list(zip(xs,ys))+[(xs[-1]+110*S,ys[-1]-70*S)]; p=spline(q,False,1.0); Ls=[]
    for j in range(n): c=spline(q[:j+2],False,1.0); Ls.append(sum(lens(c)))
    tot=sum(lens(p)); fr=[l/tot for l in Ls]; T_=[b.t0]+[a+.25 for a in at]+[b.t1+.4]; F=[0]+fr+[1.]; i_=max(0,min(len(T_)-2,sum(1 for a in T_ if a<=t)-1)); k=mix(F[i_],F[i_+1],float(SOFT(clamp((t-T_[i_])/max(.5,T_[i_+1]-T_[i_]))))) if i_<len(T_)-2 or t<b.t1 else 1.
    dash=skia.Path(p); w.line(dash,P(t,b.t0,2.2,SOFT),2.0,'main',.35*(1-o)); w.line(p,k,6,'acc',1-o)
    for j,i in enumerate(st):
        e=P(t,at[j]-.05,.8,ENTER); e>0 and w.dot(xs[j],ys[j],26*S*e,1-o,'acc' if j==n-1 else 'main'); i.get('thing') and thing(w,b,t,i['thing'],xs[j],ys[j]-(130 if not R.tall else 0)*S,150*S,at[j],seed=j,floaty=.4) if not R.tall else (i.get('thing') and thing(w,b,t,i['thing'],xs[j]+(-1 if j%2 else 1)*0,ys[j]-110*S,150*S,at[j],seed=j,floaty=.4))
    tr=b.g('thing') or (b.g('who') and 'qof:'+b.g('who'))
    if tr: x,y,_,_=at_(p,k); f=(150 if Z.get(tr).foot is None else 210)*S; thing(w,b,t,tr,x,y-f*.62,f,b.t0+.1,'main',floaty=0,seed=0)
    for j,i in enumerate(st): (flow(w,b,i.get('label'),xs[j]+(48*S if j%2==0 else -48*S),ys[j]-22*S,A.w*.52 if j%2==0 else A.w*.60,54*S,'l' if j%2==0 else 'r','main',None,2,at=at[j]) if R.tall else flow(w,b,i.get('label'),xs[j],ys[j]+46*S,A.w/n*.95,52*S,'c','main',None,2,at=at[j]))
    if ti: words(w,b,R.sub(0,0,1,.18),ti,b.g('small'),'l',size=min(R.w*.13,112*S))
at_=at
# ---- the globe
CITY={'soomaaliya':(5.5,46.2),'somalia':(5.5,46.2),'muqdisho':(2.05,45.32),'hargeysa':(9.56,44.06),'garoowe':(8.40,48.48),'kismaayo':(-.36,42.55),'boosaaso':(11.28,49.18),'baydhabo':(3.11,43.65),'jabuuti':(11.6,43.1),'itoobiya':(9.,39.5),'adisababa':(9.03,38.74),'keenya':(.2,37.9),'nayroobi':(-1.29,36.82),'yaman':(15.4,47.),'sacuudi':(24.,45.),'makka':(21.42,39.83),'madiina':(24.47,39.61),'imaaraadka':(24.,54.),'dubai':(25.2,55.27),'turkiga':(39.,35.),'istanbuul':(41.01,28.98),'masar':(26.8,30.8),'qaahira':(30.04,31.24),'suudaan':(15.,30.),'ingiriiska':(53.,-1.5),'landhan':(51.5,-.13),'london':(51.5,-.13),'southampton':(50.9,-1.4),'mareykanka':(39.8,-98.6),'maraykanka':(39.8,-98.6),'newyork':(40.71,-74.),'minneapolis':(44.98,-93.27),'kanada':(56.,-106.),'jarmalka':(51.,10.),'berlin':(52.52,13.4),'faransiiska':(46.6,2.4),'talyaaniga':(42.8,12.8),'rooma':(41.9,12.5),'iswiidhan':(62.,15.),'noorweey':(61.,9.),'ruushka':(60.,90.),'shiinaha':(35.,104.),'jabaan':(36.2,138.3),'jabbaan':(36.2,138.3),'japan':(36.2,138.3),'tokyo':(35.68,139.7),'hindiya':(21.,78.),'baakistaan':(30.,69.),'koonfurafrika':(-29.,24.),'ustaraaliya':(-25.,134.),'malaysiya':(4.2,102.),'afrika':(3.,20.),'yurub':(50.,15.),'aasiya':(40.,90.)}
_LD={}
def _landdata():
    if not _LD:
        j=json.loads(gzip.open(os.path.join(AS,'land.json.gz')).read()); _LD['v']=[_xyz(np.array(r)[:,1],np.array(r)[:,0]) for r in j['land'] if len(r)>5]; _LD['c']={norm(k):(float(np.mean([q[1] for q in max(v,key=len)])),float(np.mean([q[0] for q in max(v,key=len)]))) for k,v in j['countries'].items()}; m=np.zeros((360,720),np.uint8); cv2.fillPoly(m,[np.int32((np.array(r)+[180,0])*[2,-2]+[0,180]) for r in j['land']],255); n=15000; i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=math.pi*(1+5**.5)*i; la,lo=90-np.degrees(ph),np.degrees(th)%360-180; on_=m[np.clip(((90-la)*2).astype(int),0,359),np.clip(((lo+180)*2).astype(int),0,719)]>0; _LD['d']=_xyz(la[on_],lo[on_])
    return _LD
def _xyz(la,lo): la,lo=np.radians(la),np.radians(lo); return np.stack([np.cos(la)*np.sin(lo),np.sin(la),np.cos(la)*np.cos(lo)],-1)
def geo(p):
    if p.get('lat') is not None: return float(p['lat']),float(p['lon'])
    n=norm(p.get('name') or p.get('label') or '').replace("'",''); D={**_landdata()['c'],**CITY}; c=[k for k in D if k==n] or [k for k in D if len(n)>4 and (k.startswith(n[:6]) or n.startswith(k[:6]))]; return D[c[0]] if c else (5.5,46.2)
def _rot(v,la,lo): a,b=math.radians(lo),math.radians(la); x=v[...,0]*math.cos(a)-v[...,2]*math.sin(a); z=v[...,0]*math.sin(a)+v[...,2]*math.cos(a); y=v[...,1]*math.cos(b)-z*math.sin(b); z2=v[...,1]*math.sin(b)+z*math.cos(b); return np.stack([x,y,z2],-1)
def dunida(w,b,t,R):
    """the globe turns to the places that are named. points [{name, lat, lon}], arcs true, big, small"""
    D=_landdata(); pt=b.g('points',[{'name':'Soomaaliya'}]); n=len(pt); G_=[geo(p) for p in pt]; at=[b.when(p if 'label' in p or 'at' in p else {'label':p.get('name'),'at':p.get('at')},b.n(j,n,.02,.6)) for j,p in enumerate(pt)]; S=G.S; o=b.o(t); k=P(t,b.t0-.05,1.5,SOFT); tx=b.g('big') or b.g('small'); P_=w.P
    if R.tall: r=min(R.w*.47,R.h*(.33 if tx else .44)); cx,cy=R.cx,R.y1-r-R.h*.04
    else: r=min(R.h*.46,R.w*.30); cx,cy=(R.x1-r-R.w*.03 if b.v!=1 else R.x+r+R.w*.03) if tx else R.cx,R.cy
    la,lo=G_[0][0]*.7,G_[0][1]-24*(1-P(t,b.t0,3.2,ENTER))
    for j in range(1,n): e=P(t,at[j]-.75,1.7,SOFT); la=mix(la,G_[j][0]*.7,e); d=((G_[j][1]-lo+180)%360)-180; lo=lo+d*e
    lo+=2.2*(t-b.t0)*.5; w.flush(); a=k*(1-o); w.cv.save(); disc=skia.Path(); disc.addCircle(cx,cy,r); hush(w,Box(cx-r,cy-r,2*r,2*r),10); 
    w.cv.drawPath(disc,fill(P_.gl,.28*a,MaskFilter=bmask(46*S))) if w.dk else w.cv.drawPath(disc,fill(P_.sh,.22*a,MaskFilter=bmask(30*S)))
    w.cv.drawPath(disc,skia.Paint(AntiAlias=True,Shader=rad((cx-r*.35,cy-r*.45),r*1.5,[(P_.at(.42 if w.dk else .95),a),(P_.k1 if w.dk else P_.at(.45),a)]))); L=skia.Path(); land=w.key not in('xiddig','nal')
    if land:
        for v in D['v']:
            q=_rot(v,la,lo); z=q[:,2]
            if (z<=0).all(): continue
            h=np.maximum(np.hypot(q[:,0],q[:,1]),1e-6); f=np.where(z<0,1/h,1.); L.addPoly([skia.Point(float(x),float(y)) for x,y in zip(cx+q[:,0]*f*r,cy-q[:,1]*f*r)],True)
        w.cv.save(); w.cv.clipPath(disc,True); w.cv.drawPath(L,skia.Paint(AntiAlias=True,Shader=rad((cx-r*.35,cy-r*.45),r*1.7,[(P_.gl if w.dk else P_.figt,a*(.95 if w.key!='habeen' else .55)),(P_.at(.35) if w.dk else P_.k0,a*.8)]))); 
        if w.key in('habeen','dun','khad'):
            w.cv.clipPath(L,True)
            for q in range(int(2*r/(7*S))): y=cy-r+q*7*S; w.cv.drawLine(cx-r,y,cx+r,y,stroke(P_.ln if w.dk else P_.k0,2.2*S,.55*a))
        w.cv.restore(); w.cv.drawPath(L,stroke(P_.ln if w.dk else P_.k0,1.2*S,.42*a))
    w.cv.drawPath(disc,stroke(P_.ln if w.dk else P_.k0,2.4*S,.8*a)); w.cv.restore()
    if not land: q=_rot(D['d'],la,lo); q=q[q[:,2]>.02]; dots(w.light(),np.c_[cx+q[:,0]*r,cy-q[:,1]*r],(1.1+3.0*q[:,2])*S*(r/420/S)**.5,a*(.35+.65*q[:,2]),w.col(P_.gl if w.key=='xiddig' else P_.ac))
    pr=lambda g:_rot(_xyz(np.array(g[0]),np.array(g[1])),la,lo)
    if b.g('arcs',True):
        for j in range(1,n):
            A_,B_=_xyz(np.array(G_[j-1][0]),np.array(G_[j-1][1])),_xyz(np.array(G_[j][0]),np.array(G_[j][1])); om=math.acos(clamp(float(A_@B_),-1,1)); u=np.linspace(0,1,70)[:,None]
            if om<.02: continue
            q=(np.sin((1-u)*om)*A_+np.sin(u*om)*B_)/math.sin(om)*(1+.16*min(1,om)*np.sin(np.pi*u)); q=_rot(q,la,lo); vis=(q[:,2]>0)|(np.hypot(q[:,0],q[:,1])>1); seg=np.c_[cx+q[:,0]*r,cy-q[:,1]*r]; e=P(t,at[j]-.75,1.5,SOFT); m=int(e*69)+1; keep=np.where(vis[:m])[0]
            if len(keep)>2: w.line(seg[keep[0]:keep[-1]+1],1.,5,'acc',1-o)
    for j,p in enumerate(pt):
        q=pr(G_[j]); e=P(t,at[j]-.1,.8)
        if q[2]>.05 and e>0: x,y=cx+q[0]*r,cy-q[1]*r; w.dot(x,y,26*S*e,1-o,'acc'); rr_=(20+34*((t*.55+j*.3)%1))*S; w.flush(); w.cv.drawCircle(float(x),float(y),float(rr_),stroke(P_.ac,2*S,(1-((t*.55+j*.3)%1))*.7*e*(1-o))); nm=p.get('label') or p.get('name'); lf=x>cx+r*.25; flow(w,b,nm,x+(-30 if lf else 30)*S,y-18*S,r,48*S,'r' if lf else 'l','main',None,1,at=at[j]) if (j==n-1 or t<at[j+1]-.2) else None
    if tx: words(w,b,R.sub(0,0,1,.28) if R.tall else (R.sub(.02,0,.42,1) if b.v!=1 else R.sub(.58,0,.98,1)),b.g('big'),b.g('small'),'c' if R.tall and b.v else 'l',mid=not R.tall)
def waqti(w,b,t,R):
    """time. as saacad|jadwal|qorrax|sanad, big, small, days, mark"""
    kind=b.g('as','saacad'); S=G.S; o=b.o(t); tx=b.g('big') or b.g('small'); k=P(t,b.t0-.05,1.4,DRAW); A=(R.sub(0,.34,1,1) if tx else R) if R.tall else (R.sub(.50,0,1,1) if b.v!=1 else R.sub(0,0,.50,1)) if tx else R; T_=R.sub(0,0,1,.30) if R.tall else (R.sub(.02,0,.48,1) if b.v!=1 else R.sub(.54,0,.98,1)); r=min(A.w,A.h)*.40; cx,cy=A.cx,A.cy; u=clamp((t-b.t0)/max(1,b.t1-b.t0))
    if kind in('saacad','clock'):
        ky='clockface'
        if ky not in Z._S:
            p=skia.Path(); p.addCircle(0,0,.5)
            for i in range(12): a=i*math.pi/6; l=.075 if i%3==0 else .04; p.moveTo(math.cos(a)*(.44-l),math.sin(a)*(.44-l)); p.lineTo(math.cos(a)*.44,math.sin(a)*.44)
            Z._S[ky]=Z.Shape(ky,None,p,lw=.022)
        w.shape(Z._S[ky],cx,cy,2*r,k,'main',0,o); h=float(b.g('hour',10))+mix(0,b.g('hours',1.6),DRIFT(u))*(-1 if b.g('back') else 1); e=P(t,b.t0+.55,.9)*(1-o)
        for ang,l,ww,tn in ((h*30,.50,10,'main'),((h%1)*360,.74,6.5,'acc')): a=math.radians(ang-90); w.line([(cx,cy),(cx+math.cos(a)*r*l*e,cy+math.sin(a)*r*l*e)],1.,ww,tn,min(1,e*1.5)) if e>.02 else None
        w.dot(cx,cy,24*S*e,1-o,'acc')
    elif kind in('jadwal','calendar'):
        n=int(b.g('days',30)); m=int(b.g('mark',n)); c=7; rw=int(math.ceil(n/c)); g=min(A.w*.92/c,A.h*.86/rw); x0,y0=A.cx-g*c/2,A.cy-g*rw/2; on_=mix(0,m,P(t,b.t0+.5,max(1.2,(b.t1-b.t0)*.62),DRIFT)); p1,p2=skia.Path(),skia.Path()
        for i in range(n): q=rrp(x0+(i%c)*g+g*.10,y0+(i//c)*g+g*.10,g*.80,g*.80,g*.20); (p2 if i<on_-1 else p1).addPath(q)
        w.flush(); P_=w.P; a=k*(1-o); w.cv.drawPath(p1,stroke(P_.ln if w.dk else P_.k0,2.2*S,.45*a)); w.cv.drawPath(p2,fill(P_.ac,.95*a)); w.dk and w.cv.drawPath(p2,fill(P_.ac,.35*a,MaskFilter=bmask(14*S),BlendMode=PLUS)); i=int(on_); f_=on_-i
        if i<n: w.cv.drawPath(rrp(x0+(i%c)*g+g*.10,y0+(i//c)*g+g*.10,g*.80,g*.80,g*.20),fill(P_.ac,.95*a*f_))
    elif kind in('qorrax','sun'):
        rx=A.w*.42; ry=A.h*.62; by=A.y+A.h*.80; arc=np.array([(cx-rx*math.cos(a),by-ry*math.sin(a)) for a in np.linspace(.0,math.pi,120)]); w.line(arc,k,2.6,'main',.6*(1-o)); w.line([(A.x,by),(A.x1,by)],k,4,'main',1-o); a=mix(.10,.93,DRIFT(u))*math.pi; w.dot(cx-rx*math.cos(a),by-ry*math.sin(a),110*S*P(t,b.t0+.3,1.),1-o,'acc')
    else:
        A=R; yr=b.g('big'); sz=min(R.w*(.40 if R.tall else .25),360*S); sz=fit(str(yr or ''),w.big,sz,R.w*.94,w.track) if yr else sz; ch=capheight(w.big,sz); y=R.y+R.h*(.60 if R.tall else .74); hush(w,Box(R.cx-R.w*.42,y-190*S-ch,R.w*.84,ch+60*S)); g=150*S; sh=mix(0,g*b.g('years',8)*(-1 if b.g('back') else 1),SOFT(clamp((t-b.t0-.2)/2.4))); p=skia.Path()
        for i in range(-20,40): x=A.cx+i*g/4-(sh%g); (x>R.x-60*S and x<R.x1+60*S) and (p.moveTo(x,y-(46 if i%4==0 else 22)*S),p.lineTo(x,y+(46 if i%4==0 else 22)*S))
        w.line(p,k,3,'main',.7*(1-o)); w.line([(A.cx,y-95*S),(A.cx,y+95*S)],k,6,'acc',1-o); hy=y-170*S
        if yr:
            at=b.when({'n':yr},b.t0+.3); roll(w,b,str(yr),A.cx,hy,sz,at-.5,'c','acc' if w.P.two else 'main')
        if b.g('small'): flow(w,b,b.g('small'),A.cx,hy-ch-120*S,R.w*.9,64*S,'c','main',w.small,2,1.15)
        return
    if tx: words(w,b,T_,b.g('big'),b.g('small'),'c' if R.tall and b.v else 'l',mid=not R.tall)
def koboc(w,b,t,R):
    """growth or fall. dir up|down, as xariiq|tiirar, big, small, value"""
    S=G.S; o=b.o(t); dn=b.g('dir','up') in('down','hoos'); tx=b.g('big') or b.g('small'); A=(R.sub(0,.36,1,.98) if tx else R.sub(0,.06,1,.98)) if R.tall else (R.sub(.40,.04,1,.98) if tx and b.v!=1 else R.sub(0,.04,.60,.98) if tx else R); T_=R.sub(0,0,1,.32) if R.tall else (R.sub(.02,0,.38,1) if b.v!=1 else R.sub(.63,0,1,1)); at=b.sec(b.g('grow_at'),b.t0+.35); k=P(t,at,min(3.,max(1.6,(b.t1-b.t0)*.55)),SOFT); kind=b.g('as',('xariiq','tiirar')[b.seed%2]); w.line([(A.x,A.y1),(A.x1,A.y1)],P(t,b.t0,1.2,SOFT),3,'main',.6*(1-o)); r=np.random.RandomState(b.seed+3)
    if kind=='tiirar':
        n=7 if R.tall else 9; g=A.w/n
        for i in range(n): v=(.16+.80*(i/(n-1))**1.5) if not dn else (.96-.80*(i/(n-1))**.8); v*=1+.05*math.sin(i*2.1); e=P(t,at+i*.11,1.2,SOFT)*(1-o); q=rrp(-.5,-v,1.,v,.12); ky='bar%d%d%d'%(n,i,dn); f=.62*g; h=A.h*.94*v*e; tn='bad' if dn and i==n-1 else 'acc' if i==n-1 else 'main'; w.flush(); p=rrp(A.x+g*(i+.5)-f/2,A.y1-h,f,h,min(f*.24,14*S)); c=w.P.tone(tn) if tn!='main' else w.P.gl; h>2 and (w.dk and w.cv.drawPath(p,fill(c,.30,MaskFilter=bmask(16*S),BlendMode=PLUS)),w.cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((0,A.y1-h),(0,A.y1),[(c,1),(cmix(c,w.P.at(.12) if w.dk else w.P.at(.8),.70),1)]))))
    else:
        u=np.linspace(0,1,160); y=(u**1.75*.80+.10+.035*np.sin(u*11+b.seed)+.022*np.sin(u*23)) if not dn else (.92-.80*u**.72+.035*np.sin(u*11+b.seed)*(1-u*.4)); q=np.c_[A.x+u*A.w*.93,A.y1-y*A.h*.94]; N=26; s=np.arange(N)[:,None]/N; m=max(2,int(k*159)); Y=q[None,:,1]+(A.y1-q[None,:,1])*s; al=np.where(np.arange(160)[None]<=k*159,.16*(1-s)*(1-o),0); w.threads(np.stack([np.repeat(q[None,:,0],N,0),Y],-1),al,1.2,'bad' if dn else 'acc'); w.line(q,k,7,'bad' if dn else 'acc',1-o)
        if b.g('value') and k>.03: i=int(k*159); x,yy=q[i]; flow(w,b,b.g('value'),min(x,A.x1-60*S),yy-120*S,A.w*.5,84*S,'c','main',None,1,at=b.when({'n':b.g('value')},at+1.))
    if tx: words(w,b,T_,b.g('big'),b.g('small'),'l',mid=not R.tall)
def gudaha(w,b,t,R):
    """what is inside a person: an outline from the front, a light in the chest, threads to the edge. big, small"""
    S=G.S; o=b.o(t); tx=b.g('big') or b.g('small'); H_=R.h*(.66 if tx else .86) if R.tall else min(R.h*.96,R.w*(.44 if tx else .60)); cx=R.cx if R.tall else R.x+R.w*(.74 if b.v!=1 else .26); by=R.y1+(0 if R.tall else R.h*.03); z=H_/1.02; sh=Z.bust(); k=P(t,b.t0-.05,1.5,DRAW); w.shape(sh,cx,by,z,k,'main',0,o); li=P(t,b.sec(b.g('light_at'),b.t0+1.0),1.7,SOFT)*(1-o)
    if li>0:
        w.flush(); r=np.random.RandomState(4); e=np.array([(q.x(),q.y()) for q in [at_pt(sh.line,f) for f in np.linspace(.03,.97,150)]]); h=np.array([0.,-.17]); s=np.linspace(0,1,90)[:,None]; O=[]
        for i,(x,y) in enumerate(e):
            kk=.80+.18*r.rand()**.6; en=(np.array([0,-.78])+(np.array([x,y])-np.array([0,-.78]))*kk) if y<-.45 else np.array([x*kk,y*.96]); p1=np.array([en[0]*.14,-.36]) if y<-.45 else np.array([en[0]*.35,-.26]); p2=np.array([en[0]*.55,-.50]) if y<-.45 else np.array([en[0]*.75,en[1]-.05]); O.append((1-s)**3*h+3*(1-s)**2*s*p1+3*(1-s)*s*s*p2+s**3*en)
        q=np.array(O); r1=r.rand(len(q))[:,None]; q=q+np.stack([np.sin(s[:,0]*7+r1*6.28+t*.9),np.cos(s[:,0]*6+r1*9+t*.7)],-1)*.008*np.sin(np.pi*s[:,0])[None,:,None]; sv=s[:,0][None]; gr=np.clip((li*1.45-sv)/.35,0,1); pu=.5+.5*np.clip(np.cos(2*np.pi*(sv*.95-t*.62+r1*.10)),0,1)**2; w.threads(q*z+[cx,by],.60*gr*pu*(1-.5*sv**1.5),1.25,'main',w.P.gl); w.dot(cx,by-.17*z,(150+18*math.sin(t*2.6))*S*li*(z/760/S),1.,'acc' if w.P.two else 'main'); w.dot(cx,by-.17*z,64*S*li*(z/760/S),1.,'main')
    if tx: words(w,b,R.sub(0,0,1,.28) if R.tall else (R.sub(.02,.05,.50,.95) if b.v!=1 else R.sub(.50,.05,.98,.95)),b.g('big'),b.g('small'),'c' if R.tall and b.v else 'l',mid=not R.tall)
def at_pt(p,f): m=skia.PathMeasure(p,False); return m.getPosTan(clamp(f)*m.getLength())[0]
def weedh(w,b,t,R):
    """a sentence of his, word by word as he says it. text, by"""
    S=G.S; al=('l','c','l')[b.v]; Q=R.sub(.02,.06,.98,.94); sz=min(R.w*(.17 if R.tall else .105),(150 if G.TALL else 132)*S); ln=5 if R.tall else 3; H_=tall(w,b,b.g('text'),sz,Q.w,None,ln,1.10,.34); y=Q.y+(Q.h-H_)/2; hush(w,Box(Q.x,y,Q.w,H_)); hasattr(w,'motif') and w.motif(P(t,b.t0,1.4)*(1-b.o(t))*.8,Q.cy/G.H,.16); w.flush(); h=flow(w,b,b.g('text'),Q.x if al=='l' else Q.cx,y,Q.w,sz,al,'main',None,ln,1.10,least=.34)
    if b.g('by'): flow(w,b,b.g('by'),Q.x if al=='l' else Q.cx,y+h+46*S,Q.w,46*S,al,'acc',w.small,1,at=b.t0+1.)
def xidhiidh(w,b,t,R):
    """a middle and what hangs on it. center {label, thing}, items [{label, thing}]"""
    it=[i if isinstance(i,dict) else {'label':i} for i in b.g('items',[])]; n=max(1,len(it)); S=G.S; o=b.o(t); c=b.g('center',{}); c=c if isinstance(c,dict) else {'label':c}; at=b.order(it,.2,.7); rx,ry=R.w*(.36 if R.tall else .37),R.h*(.37 if R.tall else .36); a0=-math.pi/2+(0 if n%2 else math.pi/n)+(.3 if b.v==1 else 0); q=[(R.cx+rx*math.cos(a0+2*math.pi*j/n)+8*S*math.sin(t*.6+j),R.cy+ry*math.sin(a0+2*math.pi*j/n)+8*S*math.cos(t*.5+j*2)) for j in range(n)]; f=min(R.w*.30,R.h*.26,250*S)
    for j,(x,y) in enumerate(q):
        L=math.hypot(x-R.cx,y-R.cy); u0,u1=f*.62/L,1-f*.40/L; p=[(mix(R.cx,x,u0),mix(R.cy,y,u0)),(mix(R.cx,x,u1),mix(R.cy,y,u1))]; w.line(p,P(t,at[j]-.35,.9,SOFT),3.4,'main',.8*(1-o)); g=(t*.42+j*.37)%1; t>at[j]+.7 and w.dot(mix(p[0][0],p[1][0],g),mix(p[0][1],p[1][1],g),15*S,(1-o)*math.sin(math.pi*g),'acc')
    thing(w,b,t,c.get('thing') or 'circle',R.cx,R.cy-(f*.10 if c.get('label') else 0),f*(.86 if c.get('thing') else 1.),b.t0+.15,'acc')
    for j,i in enumerate(it): i.get('thing') and thing(w,b,t,i['thing'],q[j][0],q[j][1]-f*.10,f*.52,at[j],i.get('tone','main'),seed=j,floaty=.4)
    c.get('label') and flow(w,b,c['label'],R.cx,R.cy+(f*.42 if c.get('thing') else -f*.10),f*(1.5 if c.get('thing') else .86),52*S,'c','main',None,2,at=b.t0+.3)
    for j,i in enumerate(it): flow(w,b,i.get('label'),q[j][0],q[j][1]+(f*.22 if i.get('thing') else -f*.10),f*1.35,44*S,'c','main',w.small,2,1.1,at=at[j])
def miisaan(w,b,t,R):
    """two things on a scale. left, right {label, thing}, heavier left|right, tilt_at '@word'"""
    S=G.S; o=b.o(t); A=R.sub(0,.06,1,.96); cx=A.cx; top=A.y+A.h*.14; L=A.w*(.36 if R.tall else .30); at=b.sec(b.g('tilt_at'),b.t0+1.2); s=-1 if b.g('heavier','right')=='left' else 1; e=P(t,at,2.0,bez(.4,0,.2,1)); a=math.radians(s*mix(0,11,e)+.7*math.sin(t*.9)*(1-.5*e)); k=P(t,b.t0-.05,1.3,DRAW); by=A.y1-A.h*.02; w.line([(cx,by),(cx,top)],k,8,'main',1-o); w.line([(cx-A.w*.10,by),(cx+A.w*.10,by)],k,8,'main',1-o); AT=b.order([b.g('left',{}),b.g('right',{})],.05,.35); E=[(cx-L*math.cos(a),top-L*math.sin(a)),(cx+L*math.cos(a),top+L*math.sin(a))]; w.line([E[0],(cx,top),E[1]],k,7,'main',1-o); w.dot(cx,top,30*S*k,1-o,'acc'); pw=L*.56; dp=A.h*.34
    for i,(d,(x,y)) in enumerate(zip((b.g('left',{}),b.g('right',{})),E)): Y=y+dp; w.line([(x-pw/2,Y),(x,y),(x+pw/2,Y)],P(t,b.t0+.35,1.,SOFT),2.6,'main',.7*(1-o)); w.line(spline([(x-pw/2,Y),(x,Y+pw*.16),(x+pw/2,Y)]),P(t,b.t0+.45,1.,SOFT),6,'acc' if (i*2-1)==s else 'main',1-o); d.get('thing') and thing(w,b,t,d['thing'],x,Y-pw*.40,pw*.62,AT[i],d.get('tone','main'),floaty=0)
    for i,(d,(x,y)) in enumerate(zip((b.g('left',{}),b.g('right',{})),E)): flow(w,b,d.get('label'),clamp(x,A.x+A.w*.22,A.x1-A.w*.22),y+dp+pw*.16+34*S,A.w*.46,66*S,'c','main',None,2,at=AT[i])
def dhis(w,b,t,R):
    """pieces that build something up. items [labels], big"""
    it=[i if isinstance(i,dict) else {'label':i} for i in b.g('items',[])]; n=max(1,len(it)); S=G.S; o=b.o(t); ti=b.g('big') or b.g('title'); A=R.sub(0,.26 if ti else .04,1,.98); g=14*S; h=min((A.h-g*(n-1))/n,170*S); at=b.order(it); w.line([(A.x,A.y1),(A.x1,A.y1)],P(t,b.t0,1.1,SOFT),4,'main',1-o)
    for j,i in enumerate(it):
        e=P(t,at[j]-.25,1.05,SOFT); ww=A.w*mix(.96,.60,j/max(1,n-1)) if b.v!=1 else A.w*.86; x=A.cx-ww/2+(0 if b.v!=1 else (-1)**j*A.w*.05); y=A.y1-(j+1)*h-j*g-(1-e)*130*S
        if e<=0: continue
        w.panel(x,y,ww,h,24*S,min(1,e*1.4)*(1-o),'acc' if j==n-1 else 'main'); lb=i.get('label'); f=min(h*.40,64*S); hh=tall(w,b,lb,f,ww*.86,None,1); w.cv.save(); w.cv.translate(0,0); flow(w,b,lb,x+ww/2,y+h/2-hh/2+4*S,ww*.86,f,'c','main',None,1,at=at[j]+.05); w.cv.restore()
    if ti: words(w,b,R.sub(0,0,1,.20),ti,b.g('small'),'c',size=min(R.w*.13,112*S))
def kaar(w,b,t,R):
    """something to read: as ogeysiis (a note on the phone), fariin (a chat), warqad (a paper). title, text, items, thing"""
    S=G.S; o=b.o(t); kind=b.g('as','ogeysiis'); at=b.t0+.1
    if kind in('fariin','chat'):
        it=[i if isinstance(i,dict) else {'text':i} for i in b.g('items',[])]; n=max(1,len(it)); f=(60 if R.tall else 54)*S; mw=min(R.w*.80,900*S); T_=[]; y=0
        for j,i in enumerate(it): tx=i.get('text') or i.get('label') or ''; L=next((l for l in (wrap(tx,w.small,f,mw-84*S,-.005,q) for q in (1,2,3)) if l),[tx.split()]); hh=len(L)*f*1.22+46*S; ww=max(tw(' '.join(l),w.small,f,-.005) for l in L)+88*S; T_.append((tx,y,ww,hh)); y+=hh+26*S
        y0=R.cy-y/2
        for j,(i,(tx,yy,ww,hh)) in enumerate(zip(it,T_)):
            a=b.when({'label':tx,'at':i.get('at')},b.n(j,n)); e=P(t,a-.15,.8,ENTER)
            if e<=0: continue
            me=i.get('me',j%2==1); x=R.x1-ww if me else R.x; Y=y0+yy+(1-e)*40*S; w.panel(x,Y,ww,hh,34*S,e*(1-o),'acc' if me else 'main'); flow(w,b,tx,x+44*S,Y+34*S,mw-84*S,f,'l','main',w.small,3,1.22,at=a)
        return
    ww=min(R.w*(1. if R.tall else .70),1080*S); f=(82 if R.tall else 74)*S; th=b.g('thing'); it=b.g('items',[]); tl=R.w and (ww-(210 if th else 100)*S); h1=tall(w,b,b.g('title'),f,tl,None,2); h2=tall(w,b,b.g('text'),54*S,tl,w.small,3,1.2) if b.g('text') else 0; H_=h1+(h2+26*S if h2 else 0)+len(it)*78*S+128*S; H_=max(H_,240*S); x,y=R.cx-ww/2 if R.tall or b.v==0 else R.x+R.w*(.02 if b.v==1 else .32),R.cy-H_/2; e=P(t,at-.1,1.05,SOFT); y+=(1-e)*90*S+4*S*math.sin(t*.8)
    if e<=0: return
    w.panel(x,y,ww,H_,(44 if kind!='warqad' else 10)*S,min(1,e*1.3)*(1-o),'main'); th and thing(w,b,t,th,x+112*S,y+min(H_/2,120*S),118*S,at+.25,'acc',floaty=0); X=x+(200 if th else 52)*S; y+=54*S; h=flow(w,b,b.g('title'),X,y,tl,f,'l','main',None,2,at=at+.25); y+=h+26*S
    if b.g('text'): y+=flow(w,b,b.g('text'),X,y,tl,52*S,'l','dim',w.small,3,1.2,at=at+.6)+26*S
    for j,i in enumerate(it): a=b.when(i,b.n(j,len(it))); lb=i.get('label') if isinstance(i,dict) else i; w.dot(X+14*S,y+22*S,24*S*P(t,a,.7),1-o,'acc'); flow(w,b,lb,X+54*S,y,tl-60*S,48*S,'l','main',w.small,1,at=a); y+=78*S
def albaab(w,b,t,R):
    """a door that opens and lets the light in. big, small, open_at"""
    S=G.S; o=b.o(t); tx=b.g('big') or b.g('small'); H_=R.h*(.60 if tx else .84) if R.tall else R.h*.86; W_=H_*.50; cx=R.cx if R.tall else R.x+R.w*(.74 if b.v!=1 else .26); y1=R.y1-R.h*.02; x0,y0=cx-W_/2,y1-H_; k=P(t,b.t0-.05,1.3,DRAW); e=P(t,b.sec(b.g('open_at'),b.t0+1.0),2.4,bez(.4,0,.2,1)); w.flush(); P_=w.P; a=k*(1-o); c=P_.ac if P_.two else P_.gl; d=W_*(1-.80*e); w.cv.save(); w.cv.drawRect(skia.Rect.MakeXYWH(x0,y0,W_,H_),skia.Paint(AntiAlias=True,Shader=lin((x0,0),(x0+W_,0),[(cmix(c,'#FFFFFF',.20),a*min(1,e*3)),(cmix(c,'#FFFFFF',.72),a*min(1,e*3))]))); w.cv.save(); w.cv.clipRect(skia.Rect.MakeXYWH(x0,y0,W_,H_)); w.cv.drawCircle(x0+W_*.62,y0+H_*.42,H_*.55,skia.Paint(Shader=rad((x0+W_*.62,y0+H_*.42),H_*.55,[('#FFFFFF',.80*e*a),(c,0)]))); w.cv.drawRect(skia.Rect.MakeXYWH(x0,y1-H_*.16,W_,H_*.16),skia.Paint(Shader=lin((0,y1-H_*.16),(0,y1),[(c,0),(cmix(c,P_.k1,.35),.75*e*a)]))); w.cv.restore(); wd=poly([(x0+d,y1),(x0+W_,y1),(x0+W_+W_*1.5*e,min(G.H,y1+R.h*.40)),(x0+d-W_*.4*e,min(G.H,y1+R.h*.40))],True); w.cv.drawPath(wd,skia.Paint(AntiAlias=True,Shader=lin((0,y1),(0,y1+R.h*.40),[(c,.55*e*a),(c,0)]),MaskFilter=bmask(14*S))); w.cv.drawRect(skia.Rect.MakeXYWH(x0,y0,W_,H_),fill(c,.40*e*a,MaskFilter=bmask(70*S),BlendMode=PLUS if w.dk else skia.BlendMode.kSrcOver)); q=H_*.075*e; leaf=poly([(x0,y0),(x0+d,y0-q),(x0+d,y1+q),(x0,y1)],True); w.cv.drawPath(leaf,skia.Paint(AntiAlias=True,Shader=lin((x0,0),(x0+d,0),[(P_.figt,a),(P_.figb if w.dk else cmix(P_.figt,'#FFFFFF',.25),a)]))); w.cv.restore(); w.line(poly([(x0,y0),(x0+d,y0-q),(x0+d,y1+q),(x0,y1)],True),k,3.2,'main',1-o); w.line([(x0-10*S,y1),(x0-10*S,y0-10*S),(x0+W_+10*S,y0-10*S),(x0+W_+10*S,y1)],k,5,'main',1-o); k>=1 and w.dot(x0+d*.86,y1-H_*.46,22*S,1-o,'acc')
    if tx: words(w,b,R.sub(0,0,1,.30) if R.tall else (R.sub(.02,0,.50,1) if b.v!=1 else R.sub(.50,0,.98,1)),b.g('big'),b.g('small'),'c' if R.tall and b.v else 'l',mid=not R.tall)
def cod(w,b,t,R):
    """his voice as a line that moves with it. big, small"""
    S=G.S; o=b.o(t); env=getattr(w,'env',None) or (lambda x:.5+.5*math.sin(x*7)*math.sin(x*2.3)); n=220; u=np.linspace(0,1,n); cy=R.y+R.h*(.66 if (b.g('big') or b.g('small')) else .5); X=R.x+u*R.w; v=np.array([env(t-(abs(q-.5)*1.6)) for q in u]); k=P(t,b.t0,1.3,SOFT); A=R.h*.17
    for i in range(5): f=1-i*.17; w.line(np.c_[X,cy+A*f*v*np.sin(u*46*(1+.10*i)+t*(5.-.5*i)+i)*np.sin(np.pi*u)**.8],k,5.5-i*.8,'acc' if i==0 else 'main',(1-o)*(1-.19*i),0.)
    if b.g('big') or b.g('small'): words(w,b,R.sub(0,0,1,.36),b.g('big'),b.g('small'),'c')
PLAY=svgp('M-.4-.5L.5 0L-.4 .5Z')
def muuqaallo(w,b,t,R):
    """many videos, his among them (needs me: dhex). items: labels on the others"""
    S=G.S; o=b.o(t); g=26*S; bx=w.slot; cw,ch=bx.w,bx.h; k=P(t,b.t0-.1,1.5,SOFT); C=w.P; hi=C.tx if w.dk else '#FFFFFF'; lo=C.figt if w.dk else C.at(.30); up_=cmix(lo,C.at(.70) if w.dk else C.at(.62),.45); nx=int(G.W/2/(cw+g))+1; ny=int(G.H/2/(ch+g))+1; q=0
    for i in range(-nx,nx+1):
        for j in range(-ny,ny+1):
            if i==0 and j==0: continue
            dy=((t-b.t0)*(30 if i%2 else -24)*S)*(1 if i else 0); x,y=bx.x+i*(cw+g)*mix(1.5,1,k),bx.y+j*(ch+g)*mix(1.35,1,k)+dy+(ch*.24 if i%2 else 0)
            if x>G.W or x+cw<0 or y>G.H or y+ch<0: continue
            a=k*(1-o)*(.95-.14*(abs(i)+abs(j))); w.panel(x,y,cw,ch,24*S,a,'main',True); r=(i*7+j*13+b.seed)%5
            if a<=.05: continue
            sh=Z.get(('bust','qof:naag','bust','qof:nin','bust')[r],i+j); z=ch*(.42 if r in(0,2,4) else .92); p=xform(sh.area(),z,z,x+cw/2,y+ch*(1. if r in(0,2,4) else 1.90)); cv=w.cv; cv.save(); cv.clipPath(rrp(x,y,cw,ch,24*S),True)
            cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((x+cw*.2,y+ch*.40),(x+cw*.6,y+ch),[(up_,.96*a),(lo,.96*a)]))); cv.drawPath(p,skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=3.4*S,Shader=lin((x+cw*.15,y+ch*.45),(x+cw*.80,y+ch*.80),[(hi,.62*a),(hi,.10*a),(hi,0)])))
            cv.drawRect(skia.Rect.MakeXYWH(x,y+ch*.74,cw,ch*.26),skia.Paint(Shader=lin((0,y+ch*.74),(0,y+ch),[(C.k0 if w.dk else lo,0),(C.k0 if w.dk else lo,.55*a)]))); u=(t*.045+.37*i+.61*j+.11*b.seed)%1.; bw=cw-56*S; by=y+ch-34*S; cv.drawRRect(rr(x+28*S,by,bw,6*S,3*S),fill('#FFFFFF',.30*a)); cv.drawRRect(rr(x+28*S,by,max(6*S,bw*u),6*S,3*S),fill(C.ac if w.dk else C.ac2,.95*a)); cv.drawPath(xform(PLAY,24*S,24*S,x+40*S,by-26*S),fill('#FFFFFF',.80*a)); cv.restore()
SCENES={f.__name__:f for f in (eray,tiro,maskax,laba,liis,goob,dad,qof,jid,dunida,waqti,koboc,gudaha,weedh,xidhiidh,miisaan,dhis,kaar,albaab,cod,muuqaallo)}
