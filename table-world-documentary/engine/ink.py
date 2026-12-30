# ink.py - the hand that writes: real strokes of an old copperplate hand, ink that follows the point of the pen
from base import *
_J=json.load(open(os.path.join(paths.DATA,'pen_letters.json')))
ACC={'\u0301':[[-110,330],[60,470]],'\u0300':[[60,330],[-110,470]],'\u0302':[[-150,340],[-20,450],[110,340]],'\u0303':[[-170,360],[-80,420],[40,350],[130,410]],'\u0308':None,'\u0307':None,'\u0327':[[0,-20],[40,-120],[-60,-190]],'\u030c':[[-150,450],[-20,340],[110,450]]}
def glyphs(t,font='scripts'):   # letters with accents are put together from the letter and its sign
    G=_J[font]; x=0.; o=[]
    for c in t:
        d=unicodedata.normalize('NFKD',c); b=d[0]; b={'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\u2013':'-','\u2014':'-','\u00b7':'.'}.get(b,b); g=G.get(b) or G[' ']; o+=[np.array(s,float)+[x,0] for s in g['s']]
        for a in d[1:]:
            top=max((p[1] for s in g['s'] for p in s),default=500); m=x+g['a']*.5
            if a in ('\u0308',): o+=[np.array([[m+q,top+90],[m+q+14,top+104]]) for q in (-90,60)]
            elif a in ACC and ACC[a]: o.append(np.array(ACC[a],float)+[m,(top-300) if a!='\u0327' else 0])
        x+=g['a']
    return o
def strokes(t,size,font='scripts',sp=0.):   # one text as a list of smooth strokes (x right, y down, baseline 0), size = height of a capital
    o=[]
    for s in glyphs(t,font):
        p=np.array(s,float)*[1,-1]*size/1000.*1.32
        if len(p)<2: continue
        if len(p)>2:   # through the points with a smooth curve
            q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); r=[]
            for i in range(1,len(q)-2):
                a,b,c,d=q[i-1:i+3]; n=max(2,int(np.linalg.norm(c-b)/(size*.018))); u=np.linspace(0,1,n,endpoint=False)[:,None]; r.append(.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u**2+(-a+3*b-3*c+d)*u**3))
            p=np.vstack(r+[p[-1:]])
        else: n=max(2,int(np.linalg.norm(p[1]-p[0])/(size*.018))); p=p[0]+(p[1]-p[0])*np.linspace(0,1,n+1)[:,None]
        o.append(p)
    return o
def width_of(S): return max(p[:,0].max() for p in S)-min(p[:,0].min() for p in S)
class Ink:   # strokes on one sheet of paper: every point knows when the nib was there
    def __init__(s): s.S=[]
    def write(s,t,x,y,size,t0,t1,w=6.,col=(13,16,34),font='scripts',center=False,up=2.2):
        S=strokes(t,size,font); x-=width_of(S)/2 if center else 0; L=[np.hypot(*np.diff(p,axis=0).T).sum()+size*.10 for p in S]; g=[0]+[np.linalg.norm(S[i][0]-S[i-1][-1])*.55+size*.05 for i in range(1,len(S))]; T=sum(L)+sum(g); k=(t1-t0)/T; c=t0
        for p,l,h in zip(S,L,g): c+=h*k; s.S.append(dict(p=p+[x,y],t0=c,t1=c+l*k,w=w,col=col,cal=1)); c+=l*k
        return x,x+width_of(S)
    def line(s,p,t0,t1,w=7.,col=(196,26,20)): s.S.append(dict(p=np.asarray(p,float),t0=t0,t1=t1,w=w,col=col,cal=0))
    def bake(s,h,w):   # coverage, colour and time maps in small boxes
        s.B=[]
        for q in s.S:
            p=q['p']; d=np.diff(p,axis=0); l=np.hypot(*d.T); a=np.r_[0,np.cumsum(l)]/max(1e-6,l.sum()); q['a']=a; pad=int(q['w']*1.6+6); x0,y0=np.maximum(np.floor(p.min(0)).astype(int)-pad,0); x1,y1=np.minimum(np.ceil(p.max(0)).astype(int)+pad,[w,h]); 
            if x1<=x0 or y1<=y0: continue
            dn=np.clip(d[:,1]/np.maximum(l,1e-6),-1,1); wd=q['w']*(.52+.72*np.clip(dn,0,1)**1.2) if q['cal'] else np.full(len(l),q['w']*1.)*(1+.10*np.sin(a[:-1]*31)); wd=np.convolve(np.r_[[wd[0]]*3,wd,[wd[-1]]*3],np.ones(7)/7,'valid') if len(wd)>1 else wd; S=3; m=np.zeros(((y1-y0)*S,(x1-x0)*S),np.uint8); T=np.full((y1-y0,x1-x0),1e9,np.float32); o=np.array([x0,y0])
            for i in range(len(l)-1,-1,-1):
                A,B_=(p[i]-o),(p[i+1]-o); cv2.line(m,tuple(np.round(A*S*8).astype(int)),tuple(np.round(B_*S*8).astype(int)),255,max(1,int(round(wd[i]*S))),cv2.LINE_AA,3); cv2.line(T,tuple(np.round(A*8).astype(int)),tuple(np.round(B_*8).astype(int)),float(q['t0']+(q['t1']-q['t0'])*eg2(a[i])),int(wd[i]*1.5+5),cv2.LINE_8,3)
            m=cv2.resize(m,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA).astype(np.float32)/255; n=noise(y1-y0,x1-x0,7,2,int(x0+y0))if min(y1-y0,x1-x0)>8 else 1.; s.B.append((x0,y0,x1,y1,m*(.80+.30*n),T,np.array(q['col'],np.float32),q['t0']))
    def draw(s,im,base,t):
        for x0,y0,x1,y1,m,T,c,t0 in s.B: im[y0:y1,x0:x1]=base[y0:y1,x0:x1]
        for x0,y0,x1,y1,m,T,c,t0 in s.B:
            if t<t0: continue
            a=np.clip(m*np.clip(t-T+.6,0,1),0,1)[...,None]; r=im[y0:y1,x0:x1].astype(np.float32); im[y0:y1,x0:x1]=np.clip(r*(1-a*.975)+c*a*.975,0,255).astype(np.uint8)
    def clean(s,im,base):   # take all ink off again
        for x0,y0,x1,y1,m,T,c,t0 in s.B: im[y0:y1,x0:x1]=base[y0:y1,x0:x1]
    def drawover(s,im,t):   # ink on a page that was just painted anew
        for x0,y0,x1,y1,m,T,c,t0 in s.B:
            if t<t0: continue
            a=np.clip(m*np.clip(t-T+.6,0,1),0,1)[...,None]; r=im[y0:y1,x0:x1].astype(np.float32); im[y0:y1,x0:x1]=np.clip(r*(1-a*.975)+c*a*.975,0,255).astype(np.uint8)
_u2=np.linspace(0,1,1001); _p2=.14; _v2=np.where(_u2<_p2,.35+.65*_u2/_p2,np.where(_u2>1-_p2,.35+.65*(1-_u2)/_p2,1.)); _c2=np.concatenate([[0],np.cumsum((_v2[1:]+_v2[:-1])/2)]); _c2/=_c2[-1]
def eg2(a): return float(np.interp(a,_c2,_u2))   # when the nib has done part a of the way
def eg2i(u): return float(np.interp(u,_u2,_c2))
