# rooms.py - rooms with walls that have a thickness, papered and panelled, with real windows and doors; the view outside is painted here too
import numpy as np, cv2
from shape import *; from things import picmat, nv
from stuff import tn
def base(M):   # colours every room and thing may use
    a=M.add; n=M.n
    if 'bulb' not in n: a('bulb',(.2,.2,.2),.5,.04,em=(15.,10.6,6.2),type=9); a('bulbc',(.2,.2,.2),.5,.04,em=(12.,13.,13.6),type=9); a('glass',(.006,.008,.008),.04,.05,type=21); a('glasst',(.012,.012,.010),.04,.05,type=21)
    import autos; autos.carbase(M)
    if 'gobo' not in n: a('gobo',(0,0,0),1,0,type=10)
    if 'clay' not in n: a('clay',(.34,.15,.075),.8,.04)
    return M
def view(kind='city',seed=0,W=1024,H=640,night=False):   # what is seen through a window: soft, far away
    r=np.random.default_rng(seed); y=np.linspace(0,1,H)[:,None,None]; hz=int(H*(.60 if kind!='sea' else .56))
    top,low=(np.array([118,158,206]),np.array([214,224,226])) if not night else (np.array([10,16,32]),np.array([34,38,56])); im=(top*(1-np.clip(y/.62,0,1))+low*np.clip(y/.62,0,1))*np.ones((1,W,1)); c=tn(1024,520,5,seed+3,(1.6,.6))[:H,:W] if W<=1024 else None; im=im+np.clip(c-.52,0,1)[...,None]*(260 if not night else 26); im=im.astype(np.float32)
    def tree(x,b,s,cl):
        for _ in range(26): cv2.circle(im,(int(x+r.normal(0,.30*s)),int(b-s*r.uniform(.45,1.05))),int(s*r.uniform(.12,.26)),(np.array(cl)*r.uniform(.72,1.25)).tolist(),-1,cv2.LINE_AA)
        cv2.line(im,(int(x),int(b)),(int(x),int(b-.5*s)),(np.array(cl)*.5).tolist(),max(1,int(s*.06)),cv2.LINE_AA)
    if kind=='sea': im[hz:]=(np.array([58,112,136]) if not night else np.array([12,20,34]))*(1+.35*(np.linspace(0,1,H-hz)[:,None,None]-.5))+(r.random((H-hz,W,1))-.5)*14; [cv2.ellipse(im,(int(r.uniform(0,W)),hz+int(r.uniform(4,40))),(int(r.uniform(14,40)),3),0,0,360,(226,220,206),-1,cv2.LINE_AA) for _ in range(5)]; [tree(x,H,H*.62,(52,86,40)) for x in (W*.06,W*.95)]
    else:
        P=dict(city=((206,186,160),(188,150,124),(216,206,190),(170,132,108),(196,176,150)),town=((224,212,188),(210,190,158),(196,170,134),(232,224,206)),garden=((214,204,186),))[kind]
        for lay,(b,sc,hz_) in enumerate(((hz+10,.45,.70),(hz+46,.75,.42),(hz+120,1.25,.12))):
            x=-40.
            if kind=='garden' and lay: [tree(xx,b+20*lay,(110+90*lay)*r.uniform(.8,1.2),(64,96,44) if not night else (12,20,14)) for xx in np.arange(0,W+80,62+30*lay)+r.uniform(-20,20)]; cv2.rectangle(im,(0,int(b+20*lay)),(W,H),(np.array([96,124,58])*(.25 if night else 1.)).tolist(),-1); continue
            while x<W+40:
                w,h=r.uniform(60,130)*sc,r.uniform(70,170)*sc*(1. if kind=='city' else .62); cl=np.array(P[int(r.integers(len(P)))])*r.uniform(.86,1.08); cl=cl*(1-hz_*.6)+low*hz_*.6 if not night else cl*.10+np.array([6,8,14]); cv2.rectangle(im,(int(x),int(b-h)),(int(x+w),H),cl.tolist(),-1)
                if kind=='city' and r.random()<.7: cv2.fillConvexPoly(im,np.array([(x-3*sc,b-h),(x+w+3*sc,b-h),(x+w*.8,b-h-24*sc),(x+w*.2,b-h-24*sc)],np.int32),(np.array([150,74,52])*(1-hz_*.5)+low*hz_*.5 if not night else np.array([14,10,12])).tolist(),cv2.LINE_AA)
                n=max(2,int(w/(17*sc)))
                for i in range(n):
                    for j in range(int(h/(24*sc))): lit=night and r.random()<.38; cv2.rectangle(im,(int(x+(i+.3)*w/n),int(b-h+(j+.35)*24*sc)),(int(x+(i+.72)*w/n),int(b-h+(j+.85)*24*sc)),((np.array([255,190,104])*r.uniform(.6,1.)) if lit else cl*.62).tolist(),-1)
                x+=w+r.uniform(0,6)
            if lay==1 and kind!='garden': [tree(r.uniform(0,W),b+30,60*r.uniform(.8,1.4),(70,98,52) if not night else (10,16,12)) for _ in range(9)]
        cv2.rectangle(im,(0,int(hz+120)),(W,H),(np.array([150,142,130])*(.12 if night else 1.)).tolist(),-1) if kind!='garden' else None
    if not night: g_=im.mean(-1,keepdims=True); im=im*.62+g_*.38; k=np.clip(1-np.abs(np.arange(H)-hz)/(H*.5),0,1)[:,None,None]*.30+.10; im=im*(1-k)+np.array([222,226,224])*k   # far away and in the light: pale
    return np.clip(cv2.GaussianBlur(im,(0,0),1.6),0,255).astype(np.uint8)
def wall(g,p0,p1,h,mat,op=(),dado=None,dado_h=1.0,skirt='paint:white',cornice='paint:white',rail=None,panels=None,out=None,T=.24,back=True):
    """one wall from p0 to p1 (x,z) seen from inside with p0 on the left; op: openings (dict u from the left edge to its middle, y, w, h). gives back its own frame: x along the wall, y up, z into the room"""
    a,b=np.array(p0,float),np.array(p1,float); L_=np.linalg.norm(b-a); d=(b-a)/L_; R=np.stack([[d[0],0,d[1]],[0,1,0],np.cross([d[0],0,d[1]],[0,1,0])],1); L=Loc(g,(a[0],0,a[1]),R=R); cuts=sorted(op,key=lambda o:o['u'])
    def rect(u0,v0,u1,v1):
        if u1-u0<1e-4 or v1-v0<1e-4: return
        def q(v0,v1,m): 
            if v1-v0<1e-4: return
            i=g.m[m]; z=g.m.size.get(i); P=[(u0,v0,0),(u1,v0,0),(u1,v1,0),(u0,v1,0)]; V=np.array([L.at(p) for p in P]); n=np.tile(R[:,2],(4,1)); g.raw(V,[[0,1,2],[0,2,3]],m,n=n,uv=np.array([[p[0]+a[0]*.0,p[1]] for p in P],np.float32))
        if dado and v0<dado_h: q(v0,min(v1,dado_h),dado); q(max(v0,dado_h),v1,mat)
        else: q(v0,v1,mat)
        if back: k=.02; g.quad(*[tuple(L.at(p)) for p in ((u0-k,v0-k,-.06),(u1+k,v0-k,-.06),(u1+k,v1+k,-.06),(u0-k,v1+k,-.06))],'gobo')
    br=sorted({0.,L_}|{min(L_,max(0.,o['u']+q*o['w']/2)) for o in cuts for q in (-1,1)})   # strip by strip, whatever stands over each other in it
    for u0,u1 in zip(br[:-1],br[1:]):
        m=(u0+u1)/2; y=0.
        for y0,y1 in sorted((o['y'],o['y']+o['h']) for o in cuts if abs(m-o['u'])<o['w']/2): rect(u0,y,u1,y0); y=max(y,y1)
        rect(u0,y,u1,h)
    if back: [g.quad(*[tuple(L.at(p)) for p in ((u-.03,-.1,-.06),(u-.03,-.1,-.7),(u-.03,h+.1,-.7),(u-.03,h+.1,-.06))],'gobo') for u in (0,L_)]
    def along(y,hh,dd,m,r=.004,floor=False):   # a moulding that stops at doors
        x=0.
        for o in [o for o in cuts if o['y']<y+hh and o['y']+o['h']>y]+[None]:
            e=L_ if o is None else o['u']-o['w']/2-.07
            if e-x>.02: L.box(e-x,hh,dd,m,(x+e)/2,y+hh/2,dd/2-.002,r=r)
            if o is not None: x=o['u']+o['w']/2+.07
    if skirt: along(0,.13,.020,skirt,.006); along(0,.022,.034,skirt,.006)
    if dado: rail=rail or dado; along(dado_h-.03,.055,.030,rail,.008); along(dado_h+.018,.018,.044,rail,.006)
    if panels:   # raised fields in the panelling
        n=max(1,int(round(L_/panels))); w=L_/n
        for k in range(n):
            u=(k+.5)*w
            if any(abs(u-o['u'])<o['w']/2+w/2+.02 and o['y']<dado_h for o in cuts): continue
            y0,y1=.20,dado_h-.09; m=dado or mat; [L.box(w-.14,.022,.016,m,u,yy,.007,r=.006) for yy in (y0,y1)]; [L.box(.022,y1-y0,.016,m,u+s*(w/2-.08),(y0+y1)/2,.007,r=.006) for s in (-1,1)]; L.box(w-.24,y1-y0-.10,.012,m,u,(y0+y1)/2,.004,r=.005)
    if cornice: along(h-.05,.05,.085,cornice,.012); along(h-.085,.035,.050,cornice,.010); along(h-.125,.018,.022,cornice,.005)
    L.len=L_; return L
def window(g,L,o,frame='paint:white',bars=(1,2),sill=True,glass=True,pic=None,em=1.15,T=.22,casing=True,far=5.,open_=0.):
    """window in the opening o of the wall L; pic: a view (name for view(), picture array or colour) that shines in with strength em"""
    u,y,w,h=o['u'],o['y'],o['w'],o['h']; c=y+h/2; f=.055
    for s in (-1,1): L.box(.012,h,T,frame,u+s*(w/2-.004),c,-T/2,r=0); L.box(w,.012,T,frame,u,c+s*(h/2-.004),-T/2,r=0); L.box(f,h,.05,frame,u+s*(w/2-f/2),c,-T*.62,r=.006); L.box(w-2*f,f,.05,frame,u,c+s*(h/2-f/2),-T*.62,r=.006)
    nx,ny=bars; [L.box(.045 if nx==1 else .028,h-2*f,.045,frame,u-w/2+w*k/(nx+1),c,-T*.62,r=.006) for k in range(1,nx+1)]; [L.box(w-2*f,.026,.036,frame,u,y+h*k/(ny+1),-T*.62,r=.005) for k in range(1,ny+1)]
    if casing: [L.box(.085,h+.17,.026,frame,u+s*(w/2+.040),c,.012,r=.007) for s in (-1,1)]; L.box(w+.17,.085,.026,frame,u,y+h+.040,.012,r=.007)
    if sill: L.box(w+.24,.032,.15,frame,u,y-.010,.055,r=.010); L.box(w+.10,.05,.03,frame,u,y-.05,.012,r=.006)
    if glass: L.quad((u-w/2+f,y+f,-T*.62),(u+w/2-f,y+f,-T*.62),(u+w/2-f,y+h-f,-T*.62),(u-w/2+f,y+h-f,-T*.62),'glass')
    if pic is not None:
        m=pic if isinstance(pic,str) and pic in g.m.n else picmat(g,view(pic) if isinstance(pic,str) else pic,em=em); g.m.x.setdefault(g.m[m],{}); W=w+far*2.1; H=W*.62; yc=y+h*.5+H*.10
        L.picture(W,H,m,(u,yc,-far))
    return L.at((u,c,0)),L.R[:,2]
def door(g,L,o,mat='walnut',frame=None,handle='brass_brushed',open_=0.,glass=False,T=.20,dark=True):
    u,w,h=o['u'],o['w'],o['h']; frame=frame or mat
    for s in (-1,1): L.box(.02,h,T,frame,u+s*(w/2-.008),h/2,-T/2,r=0); L.box(.095,h+.095,.030,frame,u+s*(w/2+.045),(h+.095)/2,.014,r=.008)
    L.box(w,.02,T,frame,u,h-.008,-T/2,r=0); L.box(w+.19,.095,.030,frame,u,h+.045,.014,r=.008); D=Loc(g,L.at((u-w/2+.02,0,-.05)),R=L.R@rotY(open_)); W=w-.04; D.box(W,h-.03,.042,mat,W/2,(h-.03)/2+.008,0,r=.003)
    for yy,hh in ((h*.70,h*.42),(h*.24,h*.30)):
        if glass and yy>h*.5: D.quad((W*.18,yy-hh/2,.024),(W*.82,yy-hh/2,.024),(W*.82,yy+hh/2,.024),(W*.18,yy+hh/2,.024),'glass'); D.box(W*.64,hh,.044,'paint:190-196-190',W/2,yy,0)
        [D.box(W*.68,.024,.052,mat,W/2,yy+s*hh/2,0,r=.008) for s in (-1,1)]; [D.box(.024,hh,.052,mat,W/2+s*W*.34,yy,0,r=.008) for s in (-1,1)]; not glass and D.box(W*.58,hh-.09,.050,mat,W/2,yy,0,r=.008)
    for s in (-1,1): D.box(.042,.19,.007,handle,W-.065,h*.47,s*.024,r=.004); D.tube(curve([(W-.065,h*.485,s*.026),(W-.065,h*.485,s*.060),(W-.10,h*.485,s*.066),(W-.175,h*.480,s*.062)],16),.0085,handle,10)
    dark and L.quad((u-w,-.1,-1.1),(u+w,-.1,-1.1),(u+w,h+.3,-1.1),(u-w,h+.3,-1.1),'paint:30-26-22'); return D
def room(g,w=6.,d=5.,h=2.9,mat='paper_damask:orange',floor='parquet',ceil='paint:232-224-206',op=(),front=False,**k):
    """four walls round (0,0,0): x from -w/2 to w/2, z from -d/2 (back) to d/2 (front, open unless front=True). op: openings, each with side= back left right front, u measured from the middle of that wall (to the right when you look at it)
    gives back the walls by name; use window(g,W['back'],o,..) and door(..) with the same o afterwards"""
    base(g.m); S=dict(back=((-w/2,-d/2),(w/2,-d/2),w),left=((-w/2,d/2),(-w/2,-d/2),d),right=((w/2,-d/2),(w/2,d/2),d),front=((w/2,d/2),(-w/2,d/2),w)); W={}
    e=.3; g.quad((-w/2-e,0,d/2+e),(w/2+e,0,d/2+e),(w/2+e,0,-d/2-e),(-w/2-e,0,-d/2-e),floor); g.quad((-w/2,h,-d/2),(w/2,h,-d/2),(w/2,h,d/2),(-w/2,h,d/2),ceil); g.quad((-w/2-.5,h+.06,-d/2-.5),(w/2+.5,h+.06,-d/2-.5),(w/2+.5,h+.06,d/2+.5),(-w/2-.5,h+.06,d/2+.5),'gobo')
    for s in ('back','left','right')+(('front',) if front else ()):
        q=[o for o in op if o['side']==s]
        for o in q: o['u']=o['u']+S[s][2]/2 if not o.get('_') else o['u']; o['_']=1
        W[s]=wall(g,S[s][0],S[s][1],h,mat if isinstance(mat,str) else mat.get(s,mat['back']),q,**k)
    return W

SIGN=('HUDHEEL','DUKAAN','FARMASHI','MAQAAXI','SAACADO','BUUGAAG','DHARKA','SAWIRRO')
def signpic(t,bg=(150,36,26),fg=(244,226,186),W=768,H=160,font='archivo-black'):   # a painted shop sign
    from base import FT_
    import paths, os
    from PIL import Image, ImageDraw
    f=[q[:-4] for q in os.listdir(os.path.join(paths.DATA,'fonts')) if q.endswith('.ttf')]; font=font if font in f else next((q for q in f if 'archivo' in q or 'anton' in q or 'oswald' in q or 'bebas' in q),f[0]); im=Image.new('RGB',(W,H),tuple(int(v) for v in bg)); d=ImageDraw.Draw(im); s=int(H*.66)
    while s>20 and FT_(font,s).getlength(t)>W*.86: s-=4
    d.text((W/2,H/2),t,font=FT_(font,s),fill=tuple(int(v) for v in fg),anchor='mm'); d.rectangle((8,8,W-9,H-9),outline=tuple(int(v) for v in fg),width=4); return np.array(im)
def facade(g,x,z,sg=1,w=7.,floors=3,seed=0,shop=True,lit=.3,style=None,signs=SIGN,depth=6.,night=True):
    """one house front of a street, real relief: cornices, windows with frames and shutters, balcony, shop with a glass front, sign and awning. x: the line of the front, sg: +1 the house stands on the right side (its front looks to -x)"""
    r=np.random.default_rng(seed*31+5); M=g.m; st=style or ['lime:cream','lime:yellow','lime:aqua','brick_brown','lime:stone','lime:pink','brick'][int(r.integers(7))]; tr='paint:216-206-186' if not st.startswith('brick') else 'concrete_t'; wood=['paint:44-84-96','teak','paint:70-100-70','paint:120-44-32'][int(r.integers(4))]; H=3.6+3.1*floors
    # the wall as a plane with openings: wall() wants p0 on the left as seen from the street
    p0,p1=((x,z-w),(x,z)) if sg>0 else ((x,z),(x,z-w)); n=int(max(2,round(w/2.3))); op=[]
    for f in range(floors):
        for i in range(n): u=(i+.5)*w/n; op.append(dict(u=u,y=4.35+f*3.1,w=1.05,h=1.65,f=f,i=i))
    if shop: op.append(dict(u=w*.40,y=.42,w=w*.52,h=2.25,shop=1)); op.append(dict(u=w*.84,y=0,w=1.0,h=2.45,door=1))
    else: op+= [dict(u=(i+.5)*w/n,y=1.0,w=1.05,h=1.6,f=-1,i=i) for i in range(n) if i!=n//2]+[dict(u=(n//2+.5)*w/n,y=0,w=1.15,h=2.5,door=1)]
    L=wall(g,p0,p1,H,st,op,skirt=None,cornice=None,back=False); L.box(w,.62,.05,'concrete_t' if not st.startswith('brick') else 'concrete_t',w/2,.31,.018) if not shop else None
    for yy,hh,dd in ((3.45,.16,.16),(3.62,.06,.22),(H-.12,.24,.30),(H-.34,.12,.18)): L.box(w,hh,dd,tr,w/2,yy,dd/2-.01,r=.02)
    if 'litroom' not in M.n: M.add('litroom',(.2,.16,.1),.9,.03,em=(1.9,1.25,.62),type=9,p=(-1.,0,0,0)); M.add('litshop',(.2,.2,.2),.9,.03,em=(2.6,2.15,1.5),type=9); M.add('darkroom',(.012,.013,.016),.9,.03)
    for o in op:
        u,y,ww,hh=o['u'],o['y'],o['w'],o['h']
        if o.get('shop'):
            L.box(ww+.16,.08,.34,wood,u,y+hh+.03,-.05,r=.01); L.box(ww+.16,.42,.26,wood,u,y-.21,-.06,r=.01); [L.box(.09,hh,.10,wood,u+s*(ww/2),y+hh/2,-.03,r=.01) for s in (-1,1)]; [L.box(.05,hh,.07,wood,u-ww/2+ww*k/3,y+hh/2,-.04,r=.008) for k in (1,2)]; L.box(ww,.05,.07,wood,u,y+hh*.78,-.04,r=.008); L.quad((u-ww/2,y,-.05),(u+ww/2,y,-.05),(u+ww/2,y+hh,-.05),(u-ww/2,y+hh,-.05),'glass')
            D_=2.2; e='paint:206-190-160'; L.quad((u-ww/2-.3,0,-D_),(u+ww/2+.3,0,-D_),(u+ww/2+.3,y+hh+.4,-D_),(u-ww/2-.3,y+hh+.4,-D_),e); [L.quad((u+s*(ww/2+.3),0,-.12),(u+s*(ww/2+.3),0,-D_),(u+s*(ww/2+.3),y+hh+.4,-D_),(u+s*(ww/2+.3),y+hh+.4,-.12),e) for s in (-1,1)]; L.quad((u-ww/2-.3,.1,-.12),(u+ww/2+.3,.1,-.12),(u+ww/2+.3,.1,-D_),(u-ww/2-.3,.1,-D_),'teak_boards'); on=night and r.random()<max(.62,lit); L.quad((u-ww/2-.2,y+hh+.34,-D_+.2),(u+ww/2+.2,y+hh+.34,-D_+.2),(u+ww/2+.2,y+hh+.34,-.3),(u-ww/2-.2,y+hh+.34,-.3),'litshop' if on else 'darkroom')
            for k in range(3): L.box(ww*.92,.03,.34,wood,u,.62+k*.62,-D_+.25,r=.004); [L.box(r.uniform(.10,.26),(h_:=r.uniform(.14,.36)),.2,['plain:red','plain:mustard','plain:blue','plain:cream','plain:green','plain:rust'][int(r.integers(6))],u-ww*.42+ww*.84*(j+.5)/9,.64+k*.62+h_/2,-D_+.26,r=.01) for j in range(9)]
            L.box(ww*.8,.9,.5,wood,u,.52,-1.15,r=.01); t=signs[int(r.integers(len(signs)))]; bg=[(150,36,26),(30,70,88),(48,78,50),(196,140,44)][int(r.integers(4))]; m=picmat(g,signpic(t,bg),em=1.3 if on else 0.,rough=.4); L.box(ww+.3,.62,.06,wood,u,3.06,.05,r=.01); L.picture(ww+.2,.54,m,(u,3.06,.084))
            if r.random()<.6: X=[]; c=['stripe:cream,red','stripe:cream,green','stripe:mustard,cream','stripe:cream,navy'][int(r.integers(4))]; X=np.array([[(u+a*(ww/2+.15),2.76-.42*q-.05*np.sin(np.pi*q)+(-.12 if q==1 and b_ else 0),.06+1.15*q) for a in np.linspace(-1,1,13)] for q,b_ in ((0,0),(.25,0),(.5,0),(.75,0),(1,0),(1,1))]); m=c+'|awn'; m in M.n or M.make(m,c,trans=.5); L.grid(X,m); [L.tube([(u+s*(ww/2+.12),2.05,.05),(u+s*(ww/2+.12),2.32,1.18)],.012,'plastic:black',6) for s in (-1,1)]
        elif o.get('door'): L.box(ww+.24,.16,.20,tr,u,hh+.08,.03,r=.02); [L.box(.13,hh,.14,tr,u+s*(ww/2+.05),hh/2,.02,r=.015) for s in (-1,1)]; [(L.box(ww/2-.02,hh-.04,.05,wood,u+s*ww/4,hh/2,-.12,r=.006),[L.box(ww/2-.16,hh*.36,.03,wood,u+s*ww/4,hh*(.26+.46*k),-.09,r=.012) for k in (0,1)]) for s in (-1,1)]; L.box(ww+.3,.14,.5,'concrete_t',u,.07,.16,r=.015)
        else:
            on=r.random()<lit; L.quad((u-ww/2,y,-.16),(u+ww/2,y,-.16),(u+ww/2,y+hh,-.16),(u-ww/2,y+hh,-.16),'litroom' if on else 'darkroom'); on or L.quad((u-ww/2,y,-.12),(u+ww/2,y,-.12),(u+ww/2,y+hh,-.12),(u-ww/2,y+hh,-.12),'glass'); [L.box(.06,hh,.06,'paint:216-206-186',u+s*(ww/2-.03),y+hh/2,-.10,r=.006) for s in (-1,1)]; [L.box(ww,.06,.06,'paint:216-206-186',u,yy,-.10,r=.006) for yy in (y+.03,y+hh-.03,y+hh*.62)]; L.box(.04,hh,.05,'paint:216-206-186',u,y+hh/2,-.10,r=.006); L.box(ww+.30,.09,.20,tr,u,y-.05,.06,r=.015); L.box(ww+.26,.14,.12,tr,u,y+hh+.08,.04,r=.015)
            if not st.startswith('brick'):
                for s in (-1,1): c=u+s*(ww/2+.27); L.box(.50,hh+.04,.035,wood,c,y+hh/2,.035,r=.005); [L.box(.40,.012,.05,wood,c,y+.10+(hh-.2)*k/13,.05,rotX(.5)) for k in range(14)]
            if o.get('f')==0 and o['i']%2==seed%2: L.box(ww+.9,.12,.75,'concrete_t',u,y-.32,.36,r=.015); [L.tube([(u+a*(ww/2+.38),y-.26,.70),(u+a*(ww/2+.38),y+.62,.70)],.010,'plastic:black',6) for a in np.linspace(-1,1,13)]; [L.tube([(u-ww/2-.4,yy,.70),(u+ww/2+.4,yy,.70)],.016,'plastic:black',8) for yy in (y-.24,y+.62)]; [L.tube([(u+s*(ww/2+.38),y+.62,.70),(u+s*(ww/2+.38),y+.62,0)],.014,'plastic:black',6) for s in (-1,1)]
    d=depth; s=L; g.quad(*[tuple(L.at(p)) for p in ((0,0,-.2),(0,0,-d),(0,H,-d),(0,H,-.2))],st); g.quad(*[tuple(L.at(p)) for p in ((w,0,-d),(w,0,-.2),(w,H,-.2),(w,H,-d))],st); g.quad(*[tuple(L.at(p)) for p in ((0,H,0),(w,H,0),(w,H,-d),(0,H,-d))],'concrete_t'); return L
