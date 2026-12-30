# sheets.py - the papers of the table world. Every kind is its own design; a film uses a kind only once.
# A sheet gives: its picture (img), its size in table units (w,h), ink that writes itself or is written by the feather, a place for a living picture (box), and what must stay readable.
from ink import *
from base import noise as nz
INKC=dict(ink=(16,18,34),red=(190,20,16),blue=(24,44,104),white=(240,238,226),chalk=(228,230,222),brown=(66,38,20),green=(20,74,48))
def f32(h,w,c): return np.zeros((h,w,3),np.float32)+np.array(c,np.float32)
def u8(a): return np.clip(a,0,255).astype(np.uint8)
def age(a,seed,k=1.,edge=1.):   # an old sheet: clouds of tone, fibres, dark rim
    h,w=a.shape[:2]; a=a*(1+.16*k*(nz(h,w,700,4,seed)-.5)+.09*k*(nz(h,w,5,2,seed+1)-.5))[...,None]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); e=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy))/min(w,h)+.03*(nz(h,w,160,3,seed+3)-.5); a=a-np.clip(.05-e,0,1)[...,None]*np.array([420,560,760],np.float32)*edge; return a
def fold(a,L):   # creases: ('x'|'y', place 0..1)
    h,w=a.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    for ax,f in L: d=np.abs((yy/h if ax=='y' else xx/w)-f)*(h if ax=='y' else w); a=a+(np.exp(-(d/2.4)**2)*26-np.exp(-((d-9)/7)**2)*13)[...,None]
    return a
def width_t(t,font,s,sp=0.): f=FT_(font,s); return sum(f.getlength(c)+sp for c in t)-sp if sp else f.getlength(t)
def fits(t,font,wd,mx,sp=0.):
    s=mx
    while s>9 and width_t(t,font,s,sp)>wd: s-=2 if s>40 else 1
    return s
class Print_:   # printing with type: collects letters in a mask, then prints them with uneven ink
    def __init__(s,h,w): s.p=Image.new('L',(w,h),0); s.d=ImageDraw.Draw(s.p); s.w,s.h=w,h
    def text(s,t,font,x,y,size,al=235,sp=0.,anchor='l',wd=None):   # y = top of the letters; wd: shrink to this width
        size=fits(t,font,wd,size,sp) if wd else size; f=FT_(font,size); W1=width_t(t,font,size,sp); x=x-W1/2 if anchor=='c' else x-W1 if anchor=='r' else x
        if sp:
            for c in t: s.d.text((x,y),c,font=f,fill=al); x+=f.getlength(c)+sp
        else: s.d.text((x,y),t,font=f,fill=al)
        return size
    def rule(s,x0,y0,x1,y1,w=3,al=215): s.d.line([x0,y0,x1,y1],fill=al,width=w)
    def box(s,x0,y0,x1,y1,w=3,al=215,fill=None): s.d.rectangle([x0,y0,x1,y1],outline=al if w else None,width=w,fill=fill)
    def column(s,x,y,w,y1,words,size=31,font='old-standard-tt-400',k=0,al=222,lead=1.17,just=True):   # real words, set like a book
        f=FT_(font,size); lh=int(size*lead); first=True; n=len(words); rg=np.random.default_rng(int(x+y))
        while y<y1-lh and n:
            ln=[]; ind=size if first else 0; first=False
            while f.getlength(' '.join(ln+[words[k%n]]))+ind<w: ln.append(words[k%n]); k+=1
            if not ln: k+=1; continue
            end=ln[-1][-1] in '.!?' and rg.random()<.35; tot=sum(f.getlength(q) for q in ln); gap=f.getlength(' ') if end or len(ln)<2 or not just else (w-ind-tot)/(len(ln)-1); cx=x+ind
            for q in ln: s.d.text((cx,y),q,font=f,fill=al); cx+=f.getlength(q)+gap
            y+=lh; first=bool(end)
        return k,y
    def on(s,a,col=(34,31,30),seed=7,rough=.34,soft=.7):
        m=np.asarray(s.p).astype(np.float32)/255; n=.82+rough*(nz(s.h,s.w,6,2,seed)-.5)+.20*(nz(s.h,s.w,500,3,seed+1)-.5); m=np.clip(cv2.GaussianBlur(m,(0,0),soft)*n,0,1)[...,None]; return a*(1-m)+np.array(col,np.float32)*m
class Keys:   # letters that appear one after the other, as if typed or stamped
    def __init__(s): s.B=[]
    def type(s,t,font,x,y,size,t0,dt=1.6,col=(38,34,32),sp=0.,anchor='l',wd=None,seed=0):
        size=fits(t,font,wd,size,sp) if wd else size; f=FT_(font,size); r=np.random.default_rng(seed+len(t)); W1=width_t(t,font,size,sp) if sp else sum(f.getlength(c) for c in t); x=x-W1/2 if anchor=='c' else x-W1 if anchor=='r' else x; H=int(size*1.5); x0=x
        for i,c in enumerate(t):
            w=int(f.getlength(c))+8
            if c!=' ': im=Image.new('L',(w+8,H),0); ImageDraw.Draw(im).text((4+r.uniform(-.5,.5),r.uniform(-.8,.8)),c,font=f,fill=int(r.uniform(205,255))); m=cv2.GaussianBlur(np.asarray(im).astype(np.float32)/255,(0,0),.6); s.B.append((int(round(x-4)),int(round(y)),m,t0+i*dt,np.array(col,np.float32)))
            x+=f.getlength(c)+sp
        return x0,x,t0+len(t)*dt
    def strip(s,x,y,w,h,t0,col=(238,230,208)):   # a strip of paper that is glued on before it is typed
        s.B.append((int(x)+5,int(y)+7,np.full((h,w),.34,np.float32),t0,np.array((30,20,12),np.float32))); s.B.append((int(x),int(y),np.ones((h,w),np.float32),t0,np.array(col,np.float32)))
    def stamp(s,t,font,cx,cy,size,t0,col=(178,28,22),ang=-9.,seed=0,box=True,wd=None):   # a rubber stamp, all at once
        size=fits(t,font,wd,size) if wd else size; f=FT_(font,size); w=int(f.getlength(t)); W,H=w+int(size*1.3),int(size*1.75); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); d.text((W/2-w/2,H*.13),t,font=f,fill=255); box and d.rectangle([5,5,W-6,H-6],outline=255,width=max(4,int(size*.07))); D_=int(np.hypot(W,H))+8; q=np.zeros((D_,D_),np.float32); q[(D_-H)//2:(D_-H)//2+H,(D_-W)//2:(D_-W)//2+W]=np.asarray(im).astype(np.float32)/255; q=cv2.warpAffine(q,cv2.getRotationMatrix2D((D_/2,D_/2),-ang,1),(D_,D_),flags=cv2.INTER_LINEAR); n=nz(D_,D_,9,3,seed+5); q=q*np.clip((n-.22)*3.4,.0,1)*(.70+.5*nz(D_,D_,70,2,seed)); s.B.append((int(cx-D_/2),int(cy-D_/2),np.clip(q,0,1)*.86,t0,np.array(col,np.float32)))
    def draw(s,im,base,t,clean=True):
        if clean:
            for x,y,m,t0,c in s.B: y0,x0=max(0,y),max(0,x); im[y0:y+m.shape[0],x0:x+m.shape[1]]=base[y0:y+m.shape[0],x0:x+m.shape[1]]
        for x,y,m,t0,c in s.B:
            a=min(1.,max(0.,(t-t0)/2.5+.0))
            if a<=0: continue
            y0,x0=max(0,y),max(0,x); q=im[y0:y+m.shape[0],x0:x+m.shape[1]]; k=(m[y0-y:y0-y+q.shape[0],x0-x:x0-x+q.shape[1]]*a)[...,None]; q[:]=u8(q.astype(np.float32)*(1-k)+c*k)
def dur(t,by='self'): return int(12+(3.3 if by=='pen' else 2.7)*len(t))
def aslist(x): return [] if x is None else list(x) if isinstance(x,(list,tuple)) else [x]
class Sheet:
    w,h,q=6.2,4.4,250; rough,bump,al=.90,.28,1.08; curl=(.05,.03,.02,.07); wave=.006; dark=False; prop=()   # prop: things that belong to this paper
    zoom=None     # height of the resting camera; None = worked out from the size
    side=None     # where a picture is laid: 'r' or 'l'; None = chosen
    lap=.72       # how far a picture on the right side lies over the paper
    def __init__(s,spec,F,rng,body=''):
        s.spec,s.F,s.r=spec,F,rng; s.seed=int(rng.integers(1,9999)); s.body=(spec.get('body') or body or spec.get('text') or '...').split(); s.ink=Ink(); s.keys=Keys(); s.pens=[]; s.glows=[]; s.marks=[]; s.box=None; s.free=[]; s.last=0; s.first=1e9; s.steps=[]; s.W,s.H=int(round(s.w*s.q)),int(round(s.h*s.q)); s.img=u8(s.draw()); s.ink.bake(*s.img.shape[:2]); s.last=max([s.last]+[k['t1'] for k in s.ink.S]+[b[3]+3 for b in s.keys.B if b[3]<1e8]); s.first=min([s.first]+[k['t0'] for k in s.ink.S if k['t0']>-5e3]+[b[3] for b in s.keys.B if b[3]>-1e8])
    def at_(s,k,d=None): v=s.spec.get(k,d); return s.F(v) if v is not None else None
    def hand(s,t,x,y,size,at,by='self',col=None,center=False,wd=None,w=None,font='scripts'):   # handwriting; at = film second of the first letter (None: it is already there)
        col=INKC.get(col,col) if isinstance(col,str) else col or INKC['chalk' if s.dark else 'ink']; size=min(size,size*(wd/max(1.,width_of(strokes(t,size,font))) if wd else 1)); t0=s.F(at) if at is not None else -1e4; n=len(s.ink.S); d=dur(t,by); x0,x1=s.ink.write(t,x,y,size,t0,t0+(d if at is not None else 10),w=w or max(2.6,size*.068),col=col,center=center,font=font)
        if by=='pen' and at is not None: s.pens+=s.ink.S[n:]
        return x0,x1,t0+d
    def under(s,x0,x1,y,at,by='pen',col='red',w=11.,amp=6.):
        n=len(s.ink.S); t0=s.F(at); s.ink.line([[x,y+amp*np.sin(x*.006+1)] for x in np.linspace(x0,x1,max(12,int((x1-x0)/14)))],t0,t0+int(16+(x1-x0)/70),w=w,col=INKC.get(col,col)); by=='pen' and s.pens.extend(s.ink.S[n:])
    def circle(s,cx,cy,rx,ry,at,by='pen',col='red',w=9.):
        n=len(s.ink.S); t0=s.F(at); a=np.linspace(-2.3,4.35,70); k=1+.05*np.sin(a*1.7+1); s.ink.line(np.stack([cx+rx*k*np.cos(a),cy+ry*(k+.03*(a-1))*np.sin(a)],1),t0,t0+30,w=w,col=INKC.get(col,col)); by=='pen' and s.pens.extend(s.ink.S[n:])
    def lines(s,L,x,y,wd,size,gap,col=None):   # a few written lines, one under the other: text, or dict(text,at,by,size,mark,mark_at)
        for l in L:
            l=dict(text=l) if isinstance(l,str) else l; k=l.get('size',1.); by=l.get('by','self'); n0=len(s.ink.S); x0,x1,te=s.hand(l['text'],x,y,size*k,l.get('at'),by,l.get('col',col),wd=wd); pt=np.vstack([q['p'] for q in s.ink.S[n0:]]); ya,yb=pt[:,1].min(),pt[:,1].max()
            if l.get('mark'): ma=l.get('mark_at'); ma=ma if ma is not None else (l['at']+dur(l['text'],by)/24.+.35 if l.get('at') is not None else s.spec['at']+.6); (s.circle((x0+x1)/2,(ya+yb)/2,min((x1-x0)/2*1.10+size*.45,wd/2+size*.62),(yb-ya)/2*1.42+size*k*.12,ma) if l['mark']=='ring' else s.under(x0-8,x1+16,y+size*k*.42,ma))
            y+=gap*k
        return y
    def draw(s): raise NotImplementedError
# ================================================================ the kinds
class Note(Sheet):   # a page from an exercise book, a pad or a plain sheet: at most three short written lines
    def draw(s):
        st=s.spec.get('paper') or ['ruled','squared','plain','legal','air'][int(s.r.integers(5))]; base=dict(ruled=(232,223,200),squared=(228,226,210),plain=(230,216,186),legal=(236,216,132),air=(214,222,226))[st]; a=age(f32(s.H,s.W,base),s.seed); a=fold(a,[('y',.5)] if st!='legal' else [])
        if st in ('ruled','legal'):
            for y in range(230,s.H-20,113): a[y:y+2]=a[y:y+2]*.80+np.array([116,140,160],np.float32)*.20
            a[:,113:115]=a[:,113:115]*.5+np.array([190,70,60],np.float32)*.5
        if st=='squared': a[::52]=a[::52]*.86+np.array([110,140,170],np.float32)*.14; a[:,::52]=a[:,::52]*.86+np.array([110,140,170],np.float32)*.14
        if st=='air':
            yy,xx=np.mgrid[0:s.H,0:s.W]; e=np.minimum(np.minimum(xx,s.W-xx),np.minimum(yy,s.H-yy)); k=((xx+yy)//46)%4; m=(e<24)&(k!=1)&(k!=3); a[m]=a[m]*.35+np.where((k==0)[...,None],np.array([176,44,40],np.float32),np.array([40,66,128],np.float32))[m]*.65
        if st=='legal': a[:150]=a[:150]*.25+np.array([112,44,34],np.float32)*.75*(1+.2*(nz(150,s.W,9,2,3)-.5))[...,None]
        L=aslist(s.spec.get('lines')); n=max(1,len(L)); s.lines(L,150,int(s.H*(.30 if n==3 else .38 if n==2 else .42)),s.W-250,(128 if n>1 else 150),s.H*(.265 if n==3 else .31)); return a
class Letter(Sheet):   # an old letter: place and date, small lines already written, and the words that matter written large
    w,h=5.4,6.9; prop=('seal','envelope')
    def draw(s):
        a=fold(age(f32(s.H,s.W,(228,212,176)),s.seed,1.3),[('y',.333),('y',.667),('x',.5)]); sp=s.spec; s.hand(sp.get('place','') or ' ',s.W-120-min(560,width_of(strokes(sp.get('place') or 'a',52))),190,52,None,wd=640); y=310; w=s.body; k=0; L=aslist(sp.get('lines')); nb=2 if len(L)>1 else 3
        def small(y,n,k):
            for i in range(n):
                ln='' 
                while len(ln)<34: ln+=w[k%len(w)]+' '; k+=1
                s.hand(ln.strip()[:46],110,y,40,None,wd=s.W-230); y+=76
            return y,k
        y,k=small(y,nb,k); y+=70
        for l in L[:3]: y=s.lines([l],120,y+30,s.W-240,100,150); y+=8
        y,k=small(y+10,max(0,min(6,int((s.H-330-y)//76))),k); sg=sp.get('sign'); sg and s.hand(sg,s.W*.52,s.H-150,74,sp.get('sign_at'),wd=s.W*.40); return a
class Front(Sheet):   # an invented newspaper page with the living picture in it
    w,h,q=7.87,10.66,305; bump,rough,al,wave=.10,.88,1.,.012; curl=(.08,.10,.10,.12)
    def draw(s):
        sp=s.spec; W,H=s.W,s.H; a=age(f32(H,W,(206,198,178)),s.seed,.8); a=fold(a,[('y',.5)]); P=Print_(H,W); B='old-standard-tt-700'; I='old-standard-tt-400i'; m=80; st=int(s.r.integers(3)) if sp.get('design') is None else sp['design']; bx_w=int(W*.54); bx_h=int(round(bx_w*9/16)); x0=(W-bx_w)//2 if st==0 else m+10 if st==1 else W-m-10-bx_w; y0=int(H*.47); s.box=(x0,y0,bx_w,bx_h); s.words_=s.body
        P.rule(m,96,W-m,96,5); P.text(sp['name'],B,W/2,108,230,anchor='c',wd=2000*W/2400); P.rule(m,404,W-m,404,3); P.text(sp.get('date',''),I,W/2,412,52,anchor='c',wd=W*.6); P.rule(m,488,W-m,488,6); P.rule(m,498,W-m,498,2); c3=(W-2*m-60)//3; hd=aslist(sp.get('heads')) or []
        k=0
        for q in range(3): x=m+20+q*(c3+20); y=540; h_=hd[q] if q<len(hd) else None; y=y+(P.text(h_,B,x+c3/2,y,54,anchor='c',wd=c3*.94)*1.2 if h_ else 0); k,_=P.column(x,y,c3-10,y0-565,s.body,31,k=k); q and P.rule(x-12,540,x-12,y0-560,2,165)
        P.text(sp.get('over',''),B,W/2,y0-512,60,anchor='c',sp=13,wd=W*.6); z=P.text(sp['headline'],B,W/2,y0-430,214,anchor='c',wd=W-2*m-240); hy=y0-430+int(z*1.18); sp.get('sub') and P.text(sp['sub'],I,W/2,y0-186,100,anchor='c',wd=W*.72); P.rule(m,y0-46,W-m,y0-46,3); xa=m+10; xb=W-m-10
        if x0-80-xa>200: k,_=P.column(xa,y0,x0-80-xa,H-90,s.body,31,k=k)
        if xb-(x0+bx_w+80)>200: k,_=P.column(x0+bx_w+80,y0,xb-(x0+bx_w+80),H-90,s.body,31,k=k)
        P.rule(x0,y0+bx_h+84,x0+bx_w,y0+bx_h+84,2); h2=bx_w//2-16; [P.column(x0+j*(h2+32),y0+bx_h+102,h2,H-90,s.body,31,k=k+90*j) for j in (0,1)]; a=P.on(a,seed=s.seed); w1=width_t(sp['headline'],B,z)
        if sp.get('mark_at') is not None: s.under(W/2-w1/2-10,W/2+w1/2+10,hy+8,sp['mark_at'],w=13)
        s.rest=(W/2,(y0-430+y0+bx_h)/2); s.free=[(W/2-w1/2,y0-520,W/2+w1/2,y0-60)]; s.zoom=9.4; return a
class Telegram(Sheet):   # a form with strips that are typed while we look
    w,h=7.0,4.7; prop=('stampdeco',)
    def draw(s):
        sp=s.spec; W,H=s.W,s.H; a=age(f32(H,W,(222,196,138)),s.seed,1.1); a=fold(a,[('x',.5)]); P=Print_(H,W); B='zilla-slab-700'; P.box(46,46,W-47,H-47,4,200); P.box(58,58,W-59,H-59,2,170); P.text(sp['head'],B,W/2,74,120,anchor='c',sp=22,wd=W*.60); P.rule(58,226,W-59,226,3); y=236
        for i,t in enumerate(aslist(sp.get('fields'))[:3]): P.text(t,'zilla-slab-500i',90+i*(W-160)/3,y+2,50,wd=(W-240)/3)
        P.rule(58,300,W-59,300,3); a=P.on(a,(58,34,22),s.seed); L=aslist(sp.get('lines'))[:4]; nl=max(1,len(L)); hh=min({1:290,2:225}.get(nl,175),(H-430)//nl); y=350+int(max(0,H-430-hh*nl)*.42)
        for i,l in enumerate(L):
            l=dict(text=l) if isinstance(l,str) else l; sz=fits(l['text'].upper(),'special-elite-400',W-330,int(hh*.56)); x=100+int(s.r.uniform(0,26))+(60 if nl<3 else 0); wd=int(sum(FT_('special-elite-400',sz).getlength(c) for c in l['text'].upper()))+50; s.keys.strip(x,y+10,wd,hh-26,s.F(l['at'])-10 if l.get('at') is not None else -1e9); _,xe,te=s.keys.type(l['text'].upper(),'special-elite-400',x+24,y+10+(hh-26-sz*1.05)/2,sz,s.F(l['at']) if l.get('at') is not None else -1e9,1.5,seed=i)
            if l.get('mark'): s.under(x+10,xe+14,y+hh-22,l.get('mark_at') or l['at']+len(l['text'])*1.5/24+.4)
            y+=hh
        return a
class Ledger(Sheet):   # an account book page: names, figures, a total
    w,h=6.6,5.2; bump=.22
    def draw(s):
        sp=s.spec; W,H=s.W,s.H; a=age(f32(H,W,(226,222,200)),s.seed); cx=int(W*.55); R=aslist(sp.get('rows'))[:6]; rh=int((H-330)/max(3,len(R)+(1 if sp.get('total') else 0))); P=Print_(H,W); P.text(sp.get('head',''),'cormorant-garamond-700',W/2,70,92,anchor='c',wd=W*.8); a=P.on(a,(52,44,60),s.seed)
        for y in range(236,H-60,rh): a[y:y+3]=a[y:y+3]*.6+np.array([90,120,150],np.float32)*.4
        for x,c in ((96,(180,60,50)),(cx,(90,120,150)),(cx+8,(90,120,150))): a[190:H-60,x:x+3]=a[190:H-60,x:x+3]*.5+np.array(c,np.float32)*.5
        y=236
        for l in R: sz=min(92,rh*.50); s.hand(str(l[0]),130,y+rh*.70,sz,l[2] if len(l)>2 else None,wd=cx-170); s.hand(str(l[1]),cx+50,y+rh*.70,sz,(l[2]+dur(str(l[0]))/24.) if len(l)>2 and l[2] is not None else None,wd=W*.86-cx-50); y+=rh
        t=sp.get('total')
        if t: a[y-6:y-1]=(60,50,50); x0,x1,te=s.hand(str(t[0]),130,y+rh*.72,min(110,rh*.6),t[2] if len(t)>2 else None,wd=cx-170); x0,x1,te=s.hand(str(t[1]),cx+50,y+rh*.72,min(120,rh*.64),t[2]+dur(str(t[0]))/24. if len(t)>2 else None,'pen','red',wd=W*.86-cx-50); s.under(x0-6,x1+14,y+rh*.92,(t[2] if len(t)>2 else sp['at'])+dur(str(t[0]))/24.+dur(str(t[1]),'pen')/24.+.3)
        return a
class Plan(Sheet):   # a blueprint; lines draw themselves, a light walks through it, pawns stand on it
    w,h=7.4,5.2; bump,al=.18,1.15; dark=True; prop=('ruler',)
    def draw(s):
        sp=s.spec; W,H=s.W,s.H; c0=dict(blue=(30,70,122),green=(26,78,62),grey=(60,66,74),brown=(92,62,40))[sp.get('tone','blue')]; a=age(f32(H,W,c0),s.seed,1.2,.25); a=fold(a,[('x',.333),('x',.667),('y',.5)]); a[::50]*=1.10; a[:,::50]*=1.10; a[::250]*=1.12; a[:,::250]*=1.12; P=Print_(H,W); P.box(40,40,W-41,H-41,5,230); P.box(52,52,W-53,H-53,2,190); P.text(sp.get('head',''),'share-tech-mono-400',W-90,H-140,58,anchor='r',wd=W*.5); a=P.on(a,(226,236,240),s.seed,.2)
        t0=s.F(sp['at'])-10; X=lambda u,v:(90+u*(W-180),90+v*(H-250)); k=0
        for rm in aslist(sp.get('rooms')) or s.auto():
            u,v,w,h=rm[:4]; p=[X(u,v),X(u+w,v),X(u+w,v+h),X(u,v+h),X(u,v)]; q=np.concatenate([np.linspace(p[i],p[i+1],12) for i in range(4)]); s.ink.line(q,t0+k*7,t0+k*7+26,w=7.,col=(228,238,242))
            if len(rm)>4 and rm[4]: x,y=X(u+w/2,v+h/2); s.keys.type(rm[4],'share-tech-mono-400',x,y-22,42,t0+k*7+20,1.2,(222,232,238),anchor='c',wd=w*(W-180)*.86)
            k+=1
        for u,v,at,*c in aslist(sp.get('pawns')): s.marks.append(((90+u*(W-180))/W,1-(90+v*(H-250))/H,c[0] if c else 'red',s.F(at),.62,'pawn'))
        if sp.get('path'): s.glows.append(dict(p=[((90+u*(W-180))/W,1-(90+v*(H-250))/H) for u,v in [q[:2] for q in sp['path']]],t=[s.F(q[2]) if len(q)>2 else None for q in sp['path']],t0=s.F(sp.get('path_at',sp['at']+1.)),t1=s.F(sp.get('path_end',sp['at']+4.))))
        return a
    def auto(s):
        r=s.r; o=[(0,0,1,1)]; x=0.
        while x<.99: w=min(1-x,float(r.uniform(.18,.34))); w=1-x if 1-x-w<.12 else w; h=float(r.uniform(.38,.62)); o+=[(x,0,w,h),(x,h+.10,w,1-h-.10)]; x+=w
        return o
class Calendar(Sheet):   # a tear-off calendar: one day fills the page, the feather puts a ring round it
    w,h=3.9,4.7; q=290; zoom=8.7; lap=.26; curl=(.02,.02,.16,.22); prop=('block',)
    def draw(s):
        sp=s.spec; W,H=s.W,s.H; a=age(f32(H,W,(236,230,212)),s.seed,.7); c=dict(red=(170,34,28),blue=(36,62,110),black=(38,36,38),green=(30,84,58))[sp.get('tone') or ['red','blue','black','green'][int(s.r.integers(4))]]; a[:int(H*.21)]=np.array(c,np.float32)*(1+.12*(nz(int(H*.21),W,8,2,3)-.5))[...,None]; P=Print_(H,W); P.text(sp['month'],'montserrat-800',W/2,H*.045,int(H*.12),255,anchor='c',sp=8,wd=W*.86); m=np.asarray(P.p).astype(np.float32)[...,None]/255; a=a*(1-m)+np.array([244,238,222],np.float32)*m; P=Print_(H,W); z=P.text(str(sp['day']),'old-standard-tt-700',W/2,H*.235,int(H*.52),240,anchor='c',wd=W*.8); P.text(sp.get('week',''),'cormorant-garamond-600i',W/2,H*.80,int(H*.085),225,anchor='c',wd=W*.8); P.rule(W*.2,H*.92,W*.8,H*.92,3,160); P.text(str(sp.get('year','')),'montserrat-600',W/2,H*.925,int(H*.05),200,anchor='c'); a=P.on(a,(30,28,30),s.seed,.15)
        if sp.get('mark_at') is not None: s.circle(W/2,H*.545,W*.40,H*.235,sp['mark_at'],w=12)
        return a
class Dossier(Sheet):   # a file: typed lines, a stamp, a clip
    w,h=6.8,5.0; bump=.32; prop=('clip',)
    def draw(s):
        sp=s.spec; W,H=s.W,s.H; a=age(f32(H,W,(196,160,104)),s.seed,1.3,.6); r=np.random.default_rng(s.seed); x0,y0,x1,y1=70,100,W-90,H-60; a[y0+8:y1+10,x0+8:x1+10]*=.62; pg=age(f32(y1-y0,x1-x0,(232,224,204)),s.seed+3,.9); a[y0:y1,x0:x1]=pg; P=Print_(H,W); P.text(sp.get('tab',''),'special-elite-400',120,26,54,230,wd=W*.5); zh=P.text(sp['head'],'special-elite-400',x0+70,y0+50,92,240,wd=x1-x0-140); sp.get('mark_at') is not None and s.under(x0+62,x0+82+width_t(sp['head'],'special-elite-400',zh),y0+50+zh*1.20,sp['mark_at'],w=10.,amp=4.); P.rule(x0+70,y0+160,x1-70,y0+160,4,200); a=P.on(a,(36,32,30),s.seed); y=y0+200; R=aslist(sp.get('rows'))[:6]; rh=min(168 if len(R)<4 else 132,(y1-y-40)//max(1,len(R))); fz=int(min(96,rh*.56)); y+=10
        for l in R:
            l=(l,'') if isinstance(l,str) else l; at=l[2] if len(l)>2 else None; t0=s.F(at) if at is not None else -1e9; _,xe,te=s.keys.type(str(l[0]),'special-elite-400',x0+70,y,fz,t0,1.3,(120,40,34) if l[1] else (40,36,34),wd=(x1-x0)*(.34 if l[1] else .86)); l[1] and s.keys.type(str(l[1]),'special-elite-400',x0+70+(x1-x0)*.37,y,fz+2,te if at is not None else -1e9,1.3,wd=(x1-x0)*.54,seed=3); y+=rh
        st=sp.get('stamp'); st and s.keys.stamp(st[0],'zilla-slab-700',W*.68,H*.80,130,s.F(st[1]),ang=float(r.uniform(-14,-6)),wd=W*.42,seed=s.seed); return a
class Timeline(Sheet):   # a long strip: years stand up one after the other while a light runs along it
    w,h=13.5,2.9; q=210; curl=(.10,.12,.08,.10); travel=True; side='r'; lap=.30
    def __init__(s,spec,*a,**k): s.w=2.9*max(3,min(6,len(aslist(spec.get('items')))))+1.6; Sheet.__init__(s,spec,*a,**k)   # as long as it has years
    def draw(s):
        sp=s.spec; W,H=s.W,s.H; c=dict(cream=(228,216,186),grey=(196,198,196),black=(38,38,42),blue=(196,208,216))[sp.get('tone') or ['cream','grey','blue'][int(s.r.integers(3))]]; s.dark=sum(c)<200; a=age(f32(H,W,c),s.seed,1.,.5); a=fold(a,[('x',f) for f in (.2,.4,.6,.8)]); P=Print_(H,W); yl=int(H*.60); P.rule(60,yl,W-60,yl,5,200); I=aslist(sp['items']); n=len(I)
        for i in range(0,int((W-120)/28)+1): P.rule(60+i*28,yl-(20 if i%5==0 else 10),60+i*28,yl,2,150)
        a=P.on(a,(230,228,220) if s.dark else (44,40,40),s.seed,.2); X=[W*(.10+.80*i/max(1,n-1)) for i in range(n)]
        for x,it in zip(X,I): t0=s.F(it[2]); s.keys.type(str(it[0]),'marcellus-400',x,H*.13,112,t0-6,2.2,(236,232,220) if s.dark else (28,26,30),anchor='c',wd=W*.80/max(2,n)*.9); it[1] and s.hand(it[1],x,H*.89,54,it[2]+.4,center=True,wd=W*.80/max(2,n)*.92); s.marks.append((x/W,1-yl/H,it[3] if len(it)>3 else 'red',t0,.50,'drop')); s.steps.append((x/W,.5,t0))
        s.glows.append(dict(p=[(.045,1-yl/H)]+[(x/W,1-yl/H) for x in X]+([(.955,1-yl/H)] if sp.get('go_on') else []),t=[s.F(I[0][2])-40]+[s.F(i[2]) for i in I]+([s.F(I[-1][2])+60] if sp.get('go_on') else []))); return a
class Graph(Sheet):   # squared paper: a shining line climbs or falls through the points
    w,h=6.9,5.0; bump=.18; lap=.40
    def draw(s):
        sp=s.spec; W,H=s.W,s.H; a=age(f32(H,W,(222,228,214)),s.seed,.8,.7); 
        for k,c in ((25,.10),(125,.26)): a[::k]=a[::k]*(1-c)+np.array([80,130,110],np.float32)*c; a[:,::k]=a[:,::k]*(1-c)+np.array([80,130,110],np.float32)*c
        P=Print_(H,W); x0,y0,x1,y1=190,150,W-110,H-190; P.rule(x0,y0-30,x0,y1,6,235); P.rule(x0,y1,x1+40,y1,6,235); P.text(sp.get('head',''),'zilla-slab-700',W/2,44,74,anchor='c',wd=W*.8); a=P.on(a,(36,40,44),s.seed,.2); D=sp['points']; v=np.array([float(p[1]) for p in D]); lo,hi=min(0,v.min()),v.max(); X=np.linspace(x0+70,x1-20,len(D)); Y=y1-(v-lo)/(hi-lo+1e-9)*(y1-y0-150)-14
        for x,y,p in zip(X,Y,D): t0=s.F(p[2]); s.hand(str(p[0]),x,y1+86,56,None,center=True,wd=(x1-x0)/len(D)*.95); p[3:] and s.keys.type(str(p[3]),'zilla-slab-700',min(x,W-130-width_t(str(p[3]),'zilla-slab-700',64)/2),max(100,y-165),64,t0,1.6,(170,30,24),anchor='c'); s.marks.append((x/W,1-y/H,'red',t0,.34,'ball'))
        s.glows.append(dict(p=[(x/W,1-y/H) for x,y in zip(X,Y)],t=[s.F(p[2]) for p in D],smooth=False)); return a
class Slate(Sheet):   # a school slate in a wooden frame; chalk writes by itself
    w,h=7.0,4.9; rough,bump,al=.75,.20,1.05; curl=(0,0,0,0); wave=0.; dark=True; prop=('frame','chalk')
    def draw(s):
        W,H=s.W,s.H; c=dict(black=(44,48,50),green=(34,62,52),grey=(66,70,76))[s.spec.get('tone') or ['black','green','grey'][int(s.r.integers(3))]]; a=f32(H,W,c)*(1+.35*(nz(H,W,900,4,s.seed)-.5)+.12*(nz(H,W,4,2,s.seed+1)-.5))[...,None]; sm_=cv2.resize(nz(H//6,W,300,3,s.seed+4),(W,H)); a+=np.clip(sm_-.52,0,1)[...,None]*60; L=aslist(s.spec.get('lines')); n=max(1,len(L))
        for l in L:
            if isinstance(l,dict): l['by']='self'
        s.lines(L,170,int(H*(.32 if n==3 else .40 if n==2 else .56)),W-330,(122 if n>1 else 146),H*(.25 if n==3 else .30),col='chalk'); return a
    def under(s,*a,**k): k['by']='self'; k['col']='chalk'; Sheet.under(s,*a,**k)
    def circle(s,*a,**k): k['by']='self'; k['col']='chalk'; Sheet.circle(s,*a,**k)
class Book(Sheet):   # an open book: words on one page, the living picture on the other
    w,h,q=9.8,6.9,230; bump,al=.10,1.02; curl=(.04,.04,.05,.05); wave=.0; prop=('bookbody',); hump=True
    def draw(s):
        sp=s.spec; W,H=s.W,s.H; a=age(f32(H,W,(228,218,194)),s.seed,.8,.7); xx=np.abs(np.arange(W)-W/2)/W; a*=(1-.42*np.exp(-(xx/.018)**1.2)-.12*np.exp(-(xx/.07)**2))[None,:,None]; P=Print_(H,W); L=sp.get('side','r')=='r'; px,tx=(W//2+90,90) if L else (90,W//2+90); pw=W//2-180; bh=int(pw*9/16); by=int(H*.17); s.box=(px,by,pw,bh); z=P.text(sp['head'],'cormorant-garamond-700',tx+pw/2,150,120,anchor='c',wd=pw); P.rule(tx+pw*.35,150+z*1.35,tx+pw*.65,150+z*1.35,3); y=int(190+z*1.4); k=0; key=sp.get('key')
        if key: k,y=P.column(tx,y,pw,y+240,s.body,38,'cormorant-garamond-500',lead=1.2); y+=24; f='cormorant-garamond-700i'; ks=fits(key,f,pw-10,76); P.text(key,f,tx+pw/2,y,ks,anchor='c'); w1=width_t(key,f,ks); ym=y+int(ks*1.2); y+=int(ks*1.6); sp.get('mark_at') is not None and s.under(tx+pw/2-w1/2,tx+pw/2+w1/2,ym,sp['mark_at'],w=8.,amp=4.); s.free.append((tx,y-150,tx+pw,y))
        P.column(tx,y,pw,H-150,s.body,38,'cormorant-garamond-500',k=k,lead=1.2); sp.get('cap') and P.text(sp['cap'],'cormorant-garamond-500i',px+pw/2,by+bh+62,46,anchor='c',wd=pw); P.column(px,by+bh+(150 if sp.get('cap') else 84),pw,H-150,s.body,38,'cormorant-garamond-500',k=k+60,lead=1.2); [P.text(str(n),'cormorant-garamond-600',x,H-110,40,anchor='c') for x,n in ((W*.25,sp.get('page',112)),(W*.75,sp.get('page',112)+1))]; s.zoom=12.2; return P.on(a,(38,32,30),s.seed,.2)
class Album(Sheet):   # a black page of a photograph album
    w,h,q=9.2,6.6,220; bump,al,rough=.30,1.10,.92; dark=True
    def draw(s):
        sp=s.spec; W,H=s.W,s.H; c=dict(black=(40,38,38),brown=(74,56,42),green=(40,58,50))[sp.get('tone') or ['black','brown','green'][int(s.r.integers(3))]]; a=f32(H,W,c)*(1+.22*(nz(H,W,500,4,s.seed)-.5)+.25*(nz(H,W,3,2,s.seed+1)-.5))[...,None]; a[:,:int(W*.035)]*=.6; r=s.r; L=bool(r.integers(2)); pw=int(W*.52); ph=int(pw*9/16); bx=int(W*.42) if L else int(W*.07); by=int(H*.13); m=int(pw*.045)
        a[by-m:by+ph+m,bx-m:bx+pw+m]=age(f32(ph+2*m,pw+2*m,(232,226,210)),3,.5,.2); s.box=(bx,by,pw,ph); s.slots=[]; ox=int(W*.07) if L else int(W*.66); sw=int(W*.27)
        for i in range(2): sh_=int(sw*9/16); y=int(H*(.14+.36*i)); mm=int(sw*.05); a[y-mm:y+sh_+mm,ox-mm:ox+sw+mm]=age(f32(sh_+2*mm,sw+2*mm,(226,218,200)),7+i,.6,.2); s.slots.append((ox,y,sw,sh_))
        for (x,y,w,h) in [s.box]+s.slots:
            q=int(w*.075); mm=int(w*.05)
            for cx,cy,dx,dy in ((x-mm,y-mm,1,1),(x+w+mm,y-mm,-1,1),(x+w+mm,y+h+mm,-1,-1),(x-mm,y+h+mm,1,-1)): cv2.fillPoly(a,[np.array([[cx-4*dx,cy-4*dy],[cx+q*dx,cy-4*dy],[cx-4*dx,cy+q*dy]],np.int32)],tuple(float(v)*.75 for v in c),cv2.LINE_AA)
        s.lines(aslist(sp.get('lines'))[:2],bx,int(H*.83),pw,92,H*.12,col='white'); s.zoom=11.4; return a
class Poster(Sheet):   # a printed notice nailed up: big wood type
    w,h=5.0,6.9; bump=.34; curl=(.10,.14,.20,.12); lap=.34; prop=('nails',)
    def draw(s):
        sp=s.spec; W,H=s.W,s.H; c=dict(cream=(224,204,160),yellow=(222,184,96),red=(168,52,40),blue=(150,176,190))[sp.get('tone') or ['cream','yellow','blue'][int(s.r.integers(3))]]; a=age(f32(H,W,c),s.seed,1.5,1.4); a=fold(a,[('y',.5),('x',.5)]); P=Print_(H,W); F_=['zilla-slab-700','sanchez-400','montserrat-900','old-standard-tt-700']; r=s.r; j=int(r.integers(4)); P.box(50,50,W-51,H-51,9,235); P.box(70,70,W-71,H-71,2,220); LL=[(l if isinstance(l,tuple) else (l,1.)) for l in aslist(sp['lines'])[:6]]; tall=sum(int(fits(t,F_[(j+i)%4],W-220,int(250*k))*1.28)+12+(22 if i in (0,2) else 0) for i,(t,k) in enumerate(LL)); y=int(max(110,(H-tall)*.46))
        yc=[]
        for i,l in enumerate(LL): t,k=(l if isinstance(l,tuple) else (l,1.)); z=P.text(t,F_[(j+i)%4],W/2,y,int(250*k),245,anchor='c',wd=W-220); yc.append((z,y+z*.62,width_t(t,F_[(j+i)%4],z))); y+=int(z*1.28)+12; i in (0,2) and (P.rule(W*.30,y,W*.70,y,4),)[0]; y+=22 if i in (0,2) else 0
        a=P.on(a,(40,30,28) if sum(c)>300 else (240,226,196),s.seed,.7)
        if sp.get('mark_at') is not None: z,ym,wd=yc[sp['mark_line']-1] if sp.get('mark_line') else max(yc); s.circle(W/2,ym,min(W*.46,wd/2*1.06+46),z*.66+16,sp['mark_at'],w=13)   # a ring round the biggest line (or line number mark_line)
        return a
class Cards(Sheet):   # numbers on cards that are dealt one after the other
    w,h=9.4,4.4; al=1.1; ghost=True; lap=-.12   # the sheet itself is not drawn, only its cards
    def draw(s):
        I=aslist(s.spec['items'])[:4]; n=len(I); s.cards=[]; q=300; T=['cream','white','black','red','kraft']; j=int(s.r.integers(5)); C=dict(cream=(232,220,190),white=(236,236,232),black=(40,40,44),red=(150,34,28),kraft=(190,150,100)); cw=min(3.3,8.8/n-.25); ch=cw*1.28
        for i,it in enumerate(I):
            w_,h_=int(cw*q),int(ch*q); c=C[T[j]] if n<3 or i!=n-1 else C[T[(j+3)%5]]; a=age(f32(h_,w_,c),s.seed+i,.9,.5); P=Print_(h_,w_); fc=(236,228,210) if sum(c)<300 else (30,28,32); z=P.text(str(it[0]),['old-standard-tt-700','montserrat-900','zilla-slab-700','marcellus-400'][j%4],w_/2,h_*.20,int(h_*.42),245,anchor='c',wd=w_*.86); P.rule(w_*.28,h_*.70,w_*.72,h_*.70,4,170); P.text(it[1],'cormorant-garamond-700i',w_/2,h_*.74,int(h_*.115),235,anchor='c',wd=w_*.86); P.box(26,26,w_-27,h_-27,3,150); s.cards.append(dict(img=u8(P.on(a,fc,s.seed,.2)),u=(i+.5)/n,w=cw,h=ch,t=s.F(it[2]))); s.first=min(s.first,s.F(it[2])); s.last=max(s.last,s.F(it[2])+34)
        s.zoom=9.6; return f32(8,8,(0,0,0))
KINDS=dict(note=Note,letter=Letter,front=Front,telegram=Telegram,ledger=Ledger,plan=Plan,calendar=Calendar,dossier=Dossier,timeline=Timeline,graph=Graph,slate=Slate,book=Book,album=Album,poster=Poster,cards=Cards)
# ================================================================ what the table is made of
def surface(kind,seed=0,h=1500,w=2700):
    """a picture of the table top (or wall); tiles are mirrored so that no joint is seen"""
    r=np.random.default_rng(seed); n=lambda s_,o=4,k=0: nz(h,w,s_,o,seed*7+k)[...,None]; vs=lambda d,k: cv2.resize(nz(h,max(8,w//d),22,4,seed+k),(w,h),interpolation=cv2.INTER_CUBIC)[...,None]
    if kind in ('wood','walnut','oak','ebony'):
        c=dict(wood=(92,56,34),walnut=(74,44,30),oak=(138,100,62),ebony=(46,36,32))[kind]; a=f32(h,w,c)*(1+1.15*(vs(46,0)-.5))*(1+.5*(n(900,4,1)-.5)); y=0
        while y<h: t=int(r.uniform(.17,.24)*h); a[y:y+t]*=r.uniform(.82,1.12); a[max(0,y-3):y+3]*=.35; y+=t
        return u8(a),dict(rough=.40,f0=.05,bump=.30,al=.60)
    if kind in ('leather','oxblood','greenleather'):
        c=dict(leather=(88,58,38),oxblood=(96,30,28),greenleather=(34,62,48))[kind]; g=n(7,2,2); g2=n(16,2,3); a=f32(h,w,c)*(1+.5*(n(800,4,1)-.5))*(1-.55*np.clip(np.abs(g-.5)*-6+.62,0,1))*(1+.25*(g2-.5)); return u8(a),dict(rough=.42,f0=.05,bump=.55,al=.75)
    if kind in ('felt','bluefelt','redfelt'):
        c=dict(felt=(34,76,54),bluefelt=(34,48,82),redfelt=(104,30,34))[kind]; a=f32(h,w,c)*(1+.30*(n(700,4,1)-.5))*(1+.55*(n(3,2,2)-.5))*(1+.18*(n(40,3,3)-.5)); return u8(a),dict(rough=.95,f0=.02,bump=.35,al=.85)
    if kind in ('linen','canvas','cloth'):
        c=dict(linen=(168,154,128),canvas=(122,110,86),cloth=(70,76,92))[kind]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); wv=(np.sin(xx*1.05)*np.sin(yy*.52)*.5+np.sin(yy*1.05)*np.sin(xx*.52)*.5)[...,None]; a=f32(h,w,c)*(1+.13*wv)*(1+.28*(n(600,4,1)-.5))*(1+.16*(vs(90,3)-.5)); return u8(a),dict(rough=.95,f0=.02,bump=.30,al=.62)
    if kind in ('slate','concrete','stone','marble'):
        c=dict(slate=(86,94,100),concrete=(124,122,116),stone=(128,116,98),marble=(176,172,164))[kind]; a=f32(h,w,c)*(1+.45*(n(900,5,1)-.5)+.20*(n(30,3,2)-.5)+.14*(n(4,2,3)-.5)); v=np.abs(nz(h,w,520,5,seed+9)-.5)[...,None]; a*=1-(.55 if kind=='marble' else .30)*np.exp(-(v/.012)**1.2); return u8(a),dict(rough=.30 if kind=='marble' else .62,f0=.05,bump=.25,al=.55 if kind=='marble' else .70)
    if kind=='cork':
        a=np.zeros((h,w,3),np.float32); q=np.random.default_rng(seed+3)
        def grains(k):   # every grain has its own tone
            m=np.full((h,w),255,np.uint8); m[q.integers(0,h,k),q.integers(0,w,k)]=0; _,lb=cv2.distanceTransformWithLabels(m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); return lb
        lb=grains(52000); c=q.normal(1.,.105,(lb.max()+1,1))*np.array([[160,118,78]],float); d=q.random(lb.max()+1)<.055; c[d]*=.58; d=q.random(lb.max()+1)<.07; c[d]*=1.16; a=c.astype(np.float32)[lb]; e=((lb!=np.roll(lb,1,0))|(lb!=np.roll(lb,1,1))).astype(np.float32); a*=1-.20*e[...,None]; a*=1+.30*(n(700,4,1)-.5)+.22*(n(26,3,2)-.5); a=cv2.GaussianBlur(a,(0,0),.7); return u8(a),dict(rough=.94,f0=.03,bump=.60,al=.64)
    if kind in ('plaster','oldwall'):
        a=plaster(h,w,seed).astype(np.float32); a=a*(np.array([.98,.90,.76],np.float32) if kind=='oldwall' else 1.); return u8(a),dict(rough=.92,f0=.03,bump=.45,al=.62)
    if kind=='steel': g=cv2.resize(nz(h,max(8,w//120),3,2,seed),(w,h))[...,None]; a=f32(h,w,(118,122,126))*(1+.30*(g-.5))*(1+.25*(n(900,4,1)-.5)); return u8(a),dict(rough=.34,f0=.30,bump=.08,al=.50)
    raise KeyError(kind)
SURFACES='wood walnut oak ebony leather oxblood greenleather felt bluefelt redfelt linen canvas cloth slate concrete stone marble cork plaster oldwall steel'.split()
