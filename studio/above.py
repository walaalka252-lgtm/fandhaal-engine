"""Living things, ships and cranes seen straight from above on a lit surface: a body (mesh) becomes a Thing (colour, height) and its true long shadow on the ground.
v=View([(mesh,'#colour',M),…],box=(x0,x1,z0,z1),u=units per metre,sun=(x,y,z)) -> v.thing, v.shade; C=Casts(S,[…]) puts the shadows on the ground. metres: x right, y up, z towards the lower edge of the picture"""
from .strand import *
from .lume import Lume,solid,pure,openness
from .world import Eye
from .kit import merge
def m4(at=(0,0,0),yaw=0.,sc=1.):
    a=math.radians(yaw); c,s=math.cos(a)*sc,math.sin(a)*sc; return np.array([[c,0,s,at[0]],[0,sc,0,at[1]],[-s,0,c,at[2]],[0,0,0,1.]])
def _look(L,box,q,D=600.):
    x0,x1,z0,z1=box; W,H=int(round((x1-x0)*q)),int(round((z1-z0)*q)); L.W,L.H=W,H; e=Eye(((x0+x1)/2,D,(z0+z1)/2+D*1e-5),((x0+x1)/2,0,(z0+z1)/2),2*math.degrees(math.atan(H/2/(q*D)))); return e,D
class View:
    def __init__(s,parts,box,u=200.,q=1.5,sun=(-.62,-.46,.46),flat=.30,ss=2,rough=.9,coat=0.,grain=0.,ao=True,gsc=1.,shade=True,low=0.,wires=(),foot=0.):
        """flat: how much of the real height is kept for the relief (the shadow on the ground is the true one)"""
        k=q*u; s.box,s.u=box,u; L=Lume(8,8); L.sky=L.gnd=pure('#FFFFFF'); L.rimc=pure('#000000')
        for m,c,M in parts: b=L.add(m,c if not isinstance(c,str) else solid(c,amb=1.)); b['M']=np.eye(4)[:4] if M is None else M
        e,D=_look(L,box,k); a,d=L.draw(e,ss=ss); al=np.clip(a[...,3],0,1); rgb=a[...,:3]/np.maximum(al[...,None],1e-3); t=s.thing=Thing((box[1]-box[0])*u,(box[3]-box[2])*u,q); n=(t.ph,t.pw); fit=lambda v:cv2.resize(v,(t.pw,t.ph)) if v.shape[:2]!=n else v
        t.C=fit((np.clip(np.where(rgb<=.0031308,rgb*12.92,1.055*np.maximum(rgb,1e-6)**(1/2.4)-.055),0,1)*255).astype(np.uint8)); t.A=fit((al*255).astype(np.uint8)); h=np.where(d<1e8,D-d,0); h=np.where(al>.02,h,0).astype(np.float32); t.H=fit(cv2.GaussianBlur(np.maximum(h-foot,0)+(h>0)*.02,(0,0),.7)*u*flat); t.mat(None,rough,0,0,coat); t.top=float(h.max())
        if grain>0: t.H+=(tex.fb(t.ph,t.pw,sc=max(8,int(t.w/7*gsc)),oc=3,seed=4)-.5)*grain*2*(t.A>0)*np.clip((t.C.max(-1).astype(np.float32)-70)/60,.12,1)
        t.z=low; s.shade=None; s.parts,s.wires,s.sun,s.top,s.k=parts,wires,sun,t.top,k; s.turned={}
        if shade: s.shade=s.shade_at(0.); s.off=s.shade.off
    def shade_at(s,rot):
        """the shadow when the body is turned by rot degrees on the ground (kept for every 6 degrees)"""
        g=int(round(rot/6.))%60
        if g in s.turned: return s.turned[g]
        a=-math.radians(g*6.); u,box,k=s.u,s.box,s.k; X,Y=s.sun[0]*math.cos(a)-s.sun[1]*math.sin(a),s.sun[0]*math.sin(a)+s.sun[1]*math.cos(a); sx,sz=-X/s.sun[2],-Y/s.sun[2]; top=s.top+.05; b2=(box[0]+min(0,sx*top)-.1,box[1]+max(0,sx*top)+.1,box[2]+min(0,sz*top)-.1,box[3]+max(0,sz*top)+.1); Sh=np.array([[1,sx,0,0],[0,.0005,0,0],[0,sz,1,0],[0,0,0,1.]]); L2=Lume(8,8); w_=solid('#FFFFFF')
        for m,c,M in s.parts: b=L2.add(m,w_); b['M']=Sh@(np.eye(4) if M is None else np.vstack([M,[0,0,0,1]]) if len(M)==3 else M)
        for P_,r_ in s.wires: q_=np.asarray(P_,float); L2.wire(np.c_[q_[:,0]+sx*q_[:,1],0*q_[:,0],q_[:,2]+sz*q_[:,1]],r_,1.,pure('#FFFFFF'),1.)
        e2,_=_look(L2,b2,k*.5); a2,_=L2.draw(e2,ss=2,depth=False); m_=(np.clip(a2[...,3],0,1)*255).astype(np.uint8); st=Thing((b2[1]-b2[0])*u,(b2[3]-b2[2])*u,k/u*.5); st.A=cv2.resize(m_,(st.pw,st.ph)); st.off=(((b2[0]+b2[1])-(box[0]+box[1]))/2*u,((b2[2]+b2[3])-(box[2]+box[3]))/2*u); s.turned[g]=st; return st
def twin(v):
    """another one with the same pictures: its own place"""
    import copy; o=copy.copy(v); o.thing=copy.copy(v.thing); o.shade=copy.copy(v.shade) if v.shade else None; return o
class Casts:
    """true shadows on the ground: S.gobo. who = Views; other = a further gobo. free=True: bodies get no shadow at all; on=[(view,height in metres,[views that throw their shadow on it])]: what lies high gets its shadow at the right place"""
    def __init__(s,who,soft=2.2,dark=.92,other=None,free=True,on=()): s.who,s.soft,s.dark,s.other,s.free,s.on=who,soft,dark,other,free,on
    def put(s,A,im,X,Y,rot,z,how):
        a=math.radians(rot); co,si=math.cos(a)*z,math.sin(a)*z; hw,hh=im.shape[1]/2.,im.shape[0]/2.; ex,ey=abs(co)*hw+abs(si)*hh,abs(si)*hw+abs(co)*hh; i0,i1,j0,j1=int(max(0,X-ex-1)),int(min(A.shape[1],X+ex+2)),int(max(0,Y-ey-1)),int(min(A.shape[0],Y+ey+2))
        if i1<=i0 or j1<=j0: return
        T=np.float32([[co,-si,X-co*hw+si*hh-i0],[si,co,Y-si*hw-co*hh-j0]]); A[j0:j1,i0:i1]=how(A[j0:j1,i0:i1],cv2.warpAffine(im,T,(i1-i0,j1-j0),flags=cv2.INTER_LINEAR))
    def shadows(s,A,who,x0,y0,p,d,up=0.):
        for v in who:
            b=v.thing
            if v.shade is None or not b.on or b.al<=0: continue
            q=v.shade_at(b.rot) if abs(b.rot)>9 else v.shade; sx,sz=-v.sun[0]/v.sun[2]*up*v.u,-v.sun[1]/v.sun[2]*up*v.u; a=math.radians(b.rot); ox,oy=q.off if hasattr(q,'off') else v.off; X=(b.x+(ox*math.cos(a)-oy*math.sin(a))*b.sc-sx-x0)*p/d; Y=(b.y+(ox*math.sin(a)+oy*math.cos(a))*b.sc-sz-y0)*p/d; z=b.sc*p/d/q.q; lv=0 if z>.62 else 1 if z>.31 else 2 if z>.155 else 3; s.put(A,q.level(lv)[3],X,Y,b.rot,z*2**lv,lambda o,n,al=b.al:np.maximum(o,cv2.convertScaleAbs(n,alpha=al)))
        return A
    def mask(s,A,v,x0,y0,p,d,how):
        b=v.thing; z=b.sc*p/d/b.q; lv=0 if z>.62 else 1 if z>.31 else 2 if z>.155 else 3; s.put(A,b.level(lv)[3],(b.x-x0)*p/d,(b.y-y0)*p/d,b.rot,z*2**lv,how); return A
    def __call__(s,x0,y0,p,w,h,t):
        d=2; n=(h//d+1,w//d+1); A=s.shadows(np.zeros(n,np.uint8),s.who,x0,y0,p,d)
        if s.free: [s.mask(A,v,x0,y0,p,d,lambda o,m:np.minimum(o,255-m)) for v in s.who if v.thing.on and v.thing.al>0]
        for v,up,by in s.on:
            M=s.mask(np.zeros(n,np.uint8),v,x0,y0,p,d,lambda o,m:m); B=s.shadows(np.zeros(n,np.uint8),by,x0,y0,p,d,up) if by else np.zeros(n,np.uint8); A=np.where(M>90,B,A)
        A=cv2.GaussianBlur(A,(0,0),max(.5,s.soft*p/d)).astype(np.float32)/255; G=1-s.dark*cv2.resize(A,(w,h)); return G if s.other is None else G*s.other(x0,y0,p,w,h,t)
