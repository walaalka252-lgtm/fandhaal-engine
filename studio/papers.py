"""What says who someone is: passport, card, papers"""
from .more import *
def globe(cv,x,y,r,col,sw=3.):
    cv.drawCircle(x,y,r,stroke(col,sw)); cv.drawLine(x-r,y,x+r,y,stroke(col,sw*.8)); cv.drawLine(x,y-r,x,y+r,stroke(col,sw*.8))
    for k in (.38,.74): cv.drawOval(skia.Rect.MakeLTRB(x-r*k,y-r,x+r*k,y+r),stroke(col,sw*.8))
    for v in (-.52,.52): q=r*math.sqrt(1-v*v); cv.drawLine(x-q,y+v*r,x+q,y+v*r,stroke(col,sw*.8))
def alpha_(t,fn):
    """what fn draws, as a coverage map of the thing"""
    a=np.zeros((t.ph,t.pw,4),np.uint8); sf,cv=on(a); cv.scale(t.pw/t.w,t.ph/t.h); fn(cv); sf.flushAndSubmit(); return a[...,3].copy()
def passport(w=600,h=840,col='#143A5E',title='BAASABOOR',q=1.6,**k):
    """a closed passport: grained cover, gold pressed into it, the edges of the pages"""
    t=Thing(w+10,h+10,q,**k); t.solid(rrpath(6,6,w,h,24),14,2,'bevel',col='#E8E1D0',rough=.8); C,H_,M=tex.leather(col,seed=5); m=t.solid(rrpath(3,3,w-2,h-2,26),20,5,'bevel',tex=tex.cut(C,t.ph,t.pw),rough=.42,coat=.18); t.H+=tex.cut(H_,t.ph,t.pw)*.55*(m>127); t.H-=2.6*np.exp(-((np.arange(t.pw)/q-40)/7.)**2)[None].astype(np.float32)*(m>127)
    def f(cv):
        z=fit(title,'hanken-grotesk-700',64,w-150,.12); text(cv,title,'hanken-grotesk-700',z,w/2+12,150,fill('#FFFFFF'),'c',.12); globe(cv,w/2+12,h*.47,138,'#FFFFFF',6.); cv.drawRRect(rr(w/2+12-46,h-150,92,56,12),stroke('#FFFFFF',5)); cv.drawCircle(w/2+12,h-122,13,stroke('#FFFFFF',5)); cv.drawLine(w/2+12-46,h-122,w/2+12-13,h-122,stroke('#FFFFFF',5)); cv.drawLine(w/2+12+13,h-122,w/2+12+46,h-122,stroke('#FFFFFF',5))
    a=alpha_(t,f); k_=(a.astype(np.float32)/255); t.C=(t.C*(1-k_[...,None])+bgr8('#E9C678')*k_[...,None]).astype(np.uint8); t.mat(a,.26,1.,0,0); t.H-=1.4*k_; return t
def idcard(w=860,h=540,q=1.6,top='KAARKA AQOONSIGA',name=None,col='#0C4F86',**k):
    """a card of plastic with a chip; .show(frame) puts a living picture in the photo"""
    t=Thing(w+8,h+8,q,**k); m=t.solid(rrpath(4,4,w,h,34),9,3,'bevel',col='#DDEBF2',rough=.22,coat=.9); r=np.random.RandomState(3)
    def f(cv):
        cv.drawRect(skia.Rect.MakeWH(w+8,h+8),skia.Paint(Shader=lin((0,0),(w,h),['#EAF6FB','#CFE6F1','#E6EEF6'],[0,.55,1]))); u=np.linspace(0,1,90)
        for i in range(26): cv.drawPath(poly(np.c_[u*w,h*.62+math.sin(i*.24)*70+58*np.sin(u*7+i*.19)+i*5-60]),stroke('#5FA6C9',1.1,.35))
        cv.drawRect(skia.Rect.MakeLTRB(0,0,w+8,100),fill(col)); globe(cv,62,53,24,'#FFFFFF',2.6); text(cv,top,'hanken-grotesk-700',36,104,66,fill('#FFFFFF'),'l',.06); text(cv,'ID CARD','hanken-grotesk-700',26,w-36,63,fill('#FFFFFF',.85),'r',.10); ink='#23455C'
        for tx,x,y in (('MAGACA',344,160),('DHALASHADA',344,292),('LAMBARKA',560,292)): text(cv,tx,'hanken-grotesk-700',19,x,y,fill(ink,.75),'l',.10)
        cv.drawLine(344,252,w-46,252,stroke(ink,2,.45)); [cv.drawCircle(350+i*20+(14 if i>1 else 0)+(14 if i>3 else 0),326,5.4,fill(ink,.8)) for i in range(8)]; [cv.drawCircle(566+i*20+(14 if i>2 else 0)+(14 if i>5 else 0),326,5.4,fill(ink,.8)) for i in range(9)]
        for j in range(2): text(cv,'<'.join(['AQOONSI']+['']*17),'hanken-grotesk-500' if 0 else 'hanken-grotesk-700',22,344,404+j*38,fill(ink,.42),'l',.16)
        cv.drawRRect(rr(40,132,264,330,18),fill('#0B2B45')); [cv.drawCircle(52+i*18,498,4.2,fill(ink,.6)) for i in range(12)]
    t.draw(f,m); t.bit(rrpath(w-168,360,118,92,16),11.,2.5,'bevel',col='#E6BE66',rough=.25,metal=1.); [t.bit(p_,9.4,.6,'bevel',col='#7A5A22',rough=.4,metal=1.) for p_ in (rrpath(w-168,390,40,2.4,1),rrpath(w-168,420,40,2.4,1),rrpath(w-90,390,40,2.4,1),rrpath(w-90,420,40,2.4,1),rrpath(w-128,362,2.4,88,1),rrpath(w-92,362,2.4,88,1))]
    B=t.C.copy(); x0,y0,x1,y1=[int(v*q) for v in (46,138,298,456)]; mk=cv2.resize(alpha_(t,lambda cv:cv.drawRRect(rr(46,138,252,318,14),fill('#FFFFFF')))[y0:y1,x0:x1],(x1-x0,y1-y0)).astype(np.float32)[...,None]/255
    def show(fr,face,z=1.5):
        """fr = his picture now, face = (x,y) middle of the face in it"""
        W_,H_=(x1-x0),(y1-y0); s_=H_/(fr.shape[0]*.86)*z*.72; ph_=cv2.warpAffine(fr,np.float32([[s_,0,W_/2-face[0]*s_],[0,s_,H_*.40-face[1]*s_]]),(W_,H_),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); t.C[y0:y1,x0:x1]=(B[y0:y1,x0:x1]*(1-mk)+ph_*mk).astype(np.uint8); t.mip=None
    t.show=show; return t
def letter(w=640,h=880,title='SHARCI',q=1.4,**k):
    """an official paper: heading, lines too small to read, a seal and a signature"""
    t=sheet(w,h,'#F4F4F0',q=q,seed=31,age=.18,wave=2.6,**k); r=np.random.RandomState(6)
    def f(cv):
        globe(cv,86,96,30,'#0C4F86',3.); text(cv,title,'hanken-grotesk-700',62,138,118,fill('#12324A',.95),'l',.04); cv.drawLine(56,158,w-56,158,stroke('#1D7DB2',5,.9)); y=214
        while y<h-250:
            L=(w-112)*(1 if r.rand()<.8 else .55+.3*r.rand()); cv.drawRRect(rr(56,y,L,7,3.5),fill('#5B6B78',.42)); y+=34 if r.rand()<.86 else 60
        cv.drawLine(56,h-128,250,h-128,stroke('#12324A',2,.6)); cv.drawPath(poly(scribble(66,h-138,170,62,5)),stroke('#1C4E86',4.6,.9))
    t.draw(f,t.A); a=seal_art('SAX',230); Page(t,Print(t,(w-270,h-262,230,230),a,-9,.05,'#C23A30',.86,seed=4)); return t
def minicard(kind=0,w=470,h=296,q=1.6,**k):
    t=Thing(w+8,h+8,q,**k); m=t.solid(rrpath(4,4,w,h,24),8,3,'bevel',col='#1C86B4',rough=.2,coat=1.)
    def f(cv):
        if kind==0: cv.drawRect(skia.Rect.MakeWH(w+8,h+8),skia.Paint(Shader=lin((0,0),(w,h),['#1FA2CF','#0B4C7C']))); [cv.drawCircle(w*.86,h*.20,60+i*34,stroke('#FFFFFF',2,.22)) for i in range(7)]; [cv.drawCircle(48+i*17+(i//4)*16,h-84,5.4,fill('#EAF6FF',.95)) for i in range(16)]; cv.drawRRect(rr(44,h-50,150,8,4),fill('#EAF6FF',.7))
        else: cv.drawRect(skia.Rect.MakeWH(w+8,h+8),fill('#F1F3F1')); cv.drawRect(skia.Rect.MakeLTRB(0,0,w+8,70),fill('#C23A30')); cv.drawRRect(rr(32,96,96,118,10),fill('#B9C6CE')); cv.drawCircle(80,136,24,fill('#7C8E9A')); cv.drawOval(skia.Rect.MakeLTRB(44,166,116,232),fill('#7C8E9A')); [cv.drawRRect(rr(152,104+i*32,240-70*(i%2),9,4),fill('#5B6B78',.55)) for i in range(4)]; x=40; r=np.random.RandomState(8); 
        if kind:
            while x<w-40: q_=r.choice([2,3,5,7]); cv.drawRect(skia.Rect.MakeXYWH(x,h-54,float(q_),36),fill('#22303A')); x+=q_+r.choice([3,4,6])
    t.draw(f,m)
    if kind==0: t.bit(rrpath(44,92,66,50,9),10,2,'bevel',col='#E6BE66',rough=.25,metal=1.)
    return t
