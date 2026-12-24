"""The real earth at night: relief, coast, atmosphere, places and ways of light on it.
e=Earth(W,H); pic=e.draw((lon,lat,roll),centre=(x,y),R=900,…) -> light b,g,r,a; e.at(lon,lat,lift) -> x,y,z(>0 = in front); e.way((lon,lat),(lon,lat),lift) -> points of a bow above the ground.
Pictures: Natural Earth relief and coast (public domain), NASA city lights (public domain)."""
from .lume import *
import json
EA=os.path.join(os.path.dirname(HERE),'assets','earth')
def ll(lon,lat): a,b=np.radians(lon),np.radians(lat); return np.stack([np.cos(b)*np.sin(a),np.sin(b),np.cos(b)*np.cos(a)],-1)
@functools.lru_cache(2)
def coastlines(res='50m'):
    """rings of the land as lists of (lon,lat)"""
    j=json.load(open(os.path.join(EA,'land-%s.json'%res))); sc,tr=np.array(j['transform']['scale']),np.array(j['transform']['translate']); arcs=[np.cumsum(np.array(a,float),0)*sc+tr for a in j['arcs']]; o=[]
    for g in j['objects']['land']['geometries']:
        for p in ([g['arcs']] if g['type']=='Polygon' else g['arcs']):
            for r in p: q=[arcs[i] if i>=0 else arcs[~i][::-1] for i in r]; o.append(np.vstack([a if k==0 else a[1:] for k,a in enumerate(q)]))
    return o
_MP={}
def maps(px=10):
    """land mask, relief (1 = flat), city lights; px pixels per degree"""
    if px in _MP: return _MP[px]
    f=os.path.join(EA,'maps%d.npz'%px)
    if not os.path.exists(f):
        W,H=360*px,180*px; a=np.zeros((H,W,4),np.uint8); s,cv=on(a); P=skia.Path()
        for r in coastlines('10m'):
            q=[list(r[0])]
            for x,y in r[1:]:
                while x-q[-1][0]>180: x-=360
                while x-q[-1][0]<-180: x+=360
                q.append([x,y])
            if abs(q[-1][0]-q[0][0])>180: b=-90 if np.mean([v[1] for v in q])<0 else 90; q+=[[q[-1][0],b],[q[0][0],b]]
            for k in (-360,0,360): P.addPoly([skia.Point((x+k+180)*px,(90-y)*px) for x,y in q],True)
        P.setFillType(skia.PathFillType.kEvenOdd); cv.drawPath(P,fill('#FFFFFF')); s.flushAndSubmit(); land=a[...,3].copy()
        g=cv2.cvtColor(cv2.imread(os.path.join(EA,'relief.jpg')),cv2.COLOR_BGR2GRAY).astype(np.float32); m=cv2.resize(land,(g.shape[1],g.shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32)/255; w=cv2.GaussianBlur(m,(0,0),26)+1e-3; b=cv2.GaussianBlur(g*m,(0,0),26)/w; rel=np.clip(np.where(m>.5,g/np.maximum(b,20),1.),.4,1.6); rel=cv2.resize(rel,(W,H),interpolation=cv2.INTER_AREA)
        hh=cv2.cvtColor(cv2.imread(os.path.join(EA,'height.jpg')),cv2.COLOR_BGR2GRAY).astype(np.float32); hh=cv2.resize(cv2.GaussianBlur(hh,(0,0),.8),(W,H),interpolation=cv2.INTER_CUBIC); n=cv2.imread(os.path.join(EA,'night.jpg')).astype(np.float32); li=np.clip((n[...,2]-n[...,0]*.62-18)/95.,0,1); li=cv2.resize(li,(W,H),interpolation=cv2.INTER_CUBIC)
        d=cv2.distanceTransform((land<128).astype(np.uint8),cv2.DIST_L2,3)/px
        np.savez(f,land=land,rel=np.clip(rel*100,0,255).astype(np.uint8),hh=np.clip(hh,0,255).astype(np.uint8),li=np.clip(li*255,0,255).astype(np.uint8),shelf=np.clip(np.exp(-d/2.6)*255,0,255).astype(np.uint8))
    z=np.load(f); _MP[px]={k:z[k] for k in z.files}; return _MP[px]
class Earth:
    """look(…) = the ball from far away; fly(…) = from a height over a place towards another place (then the horizon bends and the far lands lie in the air)"""
    def __init__(s,W,H,px=10): s.W,s.H=W,H; s.M=maps(px); s.px=px; s.o=None
    def look(s,lon,lat,roll=0.,centre=None,R=900.):
        """what the picture is about: this place is in the middle of the ball, the ball lies at `centre`"""
        s.o=None; s.c=centre or (s.W/2,s.H/2); s.R=R; a,b=math.radians(lon),math.radians(lat); f=ll(lon,lat); e=np.array([math.cos(a),0,-math.sin(a)]); n=np.cross(f,e); c,q=math.cos(math.radians(roll)),math.sin(math.radians(roll)); s.e,s.n,s.f=e*c+n*q,n*c-e*q,f; return s
    def fly(s,over,up,to,fov=50.,roll=0.,at=(.5,.5)):
        """the eye is over the place `over`, `up` radii of the earth high, and looks at the place `to`, which lies at `at` in the picture"""
        s.o=ll(*over)*(1+up); f=unit(ll(*to)-s.o); r=unit(np.cross(f,ll(*over))); u=np.cross(r,f); a=math.radians(roll); s.e,s.n,s.f=r*math.cos(a)+u*math.sin(a),u*math.cos(a)-r*math.sin(a),f; s.k=s.H/2/math.tan(math.radians(fov/2)); s.c=(at[0]*s.W,at[1]*s.H); s.R=s.k; return s
    def at(s,lon,lat,lift=0.): lift=np.asarray(lift,float); return s.proj(ll(lon,lat)*(1+(lift[...,None] if lift.ndim else lift)))
    def proj(s,p):
        """-> x,y,z; z>0: it can be seen; with fly z = the size of things there (1 = at one radius away)"""
        p=np.asarray(p,float)
        if s.o is None: return np.stack([s.c[0]+p@s.e*s.R,s.c[1]-p@s.n*s.R,p@s.f],-1)
        q=p-s.o; z=q@s.f; d=np.linalg.norm(q,axis=-1); w=q/d[...,None]; b=-(w@s.o); m=np.sqrt(np.maximum(s.o@s.o-b*b,0)); hid=(m<.9995)&(d>b)&(b>0); vis=np.where((z>1e-3)&~hid,1/np.maximum(d,1e-3),-1.); return np.stack([s.c[0]+q@s.e/np.maximum(z,1e-3)*s.k,s.c[1]-q@s.n/np.maximum(z,1e-3)*s.k,vis],-1)
    def way(s,a,b,lift=.10,n=110):
        """points (x,y,z) of a bow of light from a to b, and of its shadow on the ground"""
        A,B=ll(*a),ll(*b); w=math.acos(clamp(float(A@B),-1,1)); k=np.linspace(0,1,n)[:,None]; p=(np.sin((1-k)*w)*A+np.sin(k*w)*B)/math.sin(w); return s.proj(p*(1+lift*np.sin(np.pi*k)**.9)),s.proj(p)
    def _field(s):
        W,H=s.W,s.H; Y,X=np.mgrid[0:H,0:W].astype(np.float32)
        if s.o is None: x=(X-s.c[0]+.5)/s.R; y=-(Y-s.c[1]+.5)/s.R; r2=x*x+y*y; r=np.sqrt(r2); z=np.sqrt(np.clip(1-r2,0,1)); return [x*float(s.e[i])+y*float(s.n[i])+z*float(s.f[i]) for i in range(3)],np.clip((1-r)*s.R+.5,0,1),np.maximum(r-1,0),z,None
        x=(X-s.c[0]+.5)/s.k; y=-(Y-s.c[1]+.5)/s.k; l=1/np.sqrt(x*x+y*y+1); d=[(x*float(s.e[i])+y*float(s.n[i])+float(s.f[i]))*l for i in range(3)]; b=-(d[0]*float(s.o[0])+d[1]*float(s.o[1])+d[2]*float(s.o[2])); oo=float(s.o@s.o); m2=oo-b*b; m=np.sqrt(np.maximum(m2,0)); pix=s.k/np.maximum(b,.05); A=np.where(b>0,np.clip((1-m)*pix+.5,0,1),0); t=b-np.sqrt(np.clip(1-m2,0,1)); G=[float(s.o[i])+t*d[i] for i in range(3)]; nz=np.clip(-(G[0]*d[0]+G[1]*d[1]+G[2]*d[2]),0,1); return G,A.astype(np.float32),np.where(b>0,np.maximum(m-1,0),9.).astype(np.float32),nz,t
    def draw(s,sea=('#020B12','#07303C'),land=('#04161D','#2C7F86'),air='#59C3D0',lights=0.,moon=(30.,45.),relief=1.,tall=.6,shelf=.35,lit='#FFB45E',haze=.0,pool=None,dawn=None):
        """moon = the place over which the light stands; pool=(lon,lat,degrees,least): the light gathers around a place; haze: the far lands go into the air; dawn=((lon,lat),colour,strength): there the day begins"""
        G,A,_,nz,dist=s._field(); mh,mw=s.M['land'].shape; W,H=s.W,s.H; u=((np.arctan2(G[0],G[2])/(2*np.pi)+.5)*mw).astype(np.float32); v=((.5-np.arcsin(np.clip(G[1],-1,1))/np.pi)*mh).astype(np.float32); S=lambda k:cv2.remap(s.M[k],u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype(np.float32); C=lambda c:np.float32(lin(c)); dot=lambda p:G[0]*float(p[0])+G[1]*float(p[1])+G[2]*float(p[2])
        m=S('land')/255; rel=S('rel')/100; hh=S('hh')/255; d=np.clip(dot(ll(*moon)),0,1)**.9
        if pool: q=np.degrees(np.arccos(np.clip(dot(ll(pool[0],pool[1])),-1,1))); d=d*(pool[3]+(1-pool[3])*np.exp(-(q/pool[2])**2))
        t=np.clip(d*(1+(rel-1)*2.6*relief)*(.55+tall*hh*2.4),0,1.7)[...,None]; ld=C(land[0])+(C(land[1])-C(land[0]))*t; w=d[...,None]*(1+shelf*(S('shelf')/255*(1-m))[...,None]*2); o=(C(sea[0])+(C(sea[1])-C(sea[0]))*w)*(1-m[...,None])+ld*m[...,None]
        if lights>0: o+=(S('li')/255)[...,None]**1.5*np.float32(pure(lit,2.2*lights))
        if dawn: q=np.clip(dot(ll(*dawn[0])),0,1)**5; o+=q[...,None]*np.float32(lin(dawn[1]))*dawn[2]*(.25+.75*m[...,None]*np.clip(rel[...,None]*1.2-.2,0,2))
        f=(1-nz)**4 if s.o is not None else np.clip(1-nz,0,1)**5; o+=f[...,None]*C(air)*(.55 if s.o is not None else (.18+.62*d)[...,None])
        if haze>0 and dist is not None: k=np.clip(1-np.exp(-np.maximum(dist-.25,0)*haze),0,1)[...,None]; o=o*(1-k)+C(air)*.42*k
        o*=A[...,None]; return np.dstack([o,A]).astype(np.float32)
    def halo(s,a,air='#59C3D0',k=.5,w=.05,dawn=None):
        """the air around the ball, painted on the sky before the ball. dawn=(x,colour,strength): the day begins at x (share of the width)"""
        _,_,q,_,_=s._field(); g=(np.exp(-q/(w*.18))*.60+np.exp(-q/w)*.40)*k; a+=g[...,None]*np.float32(lin(air))
        if dawn: X=np.arange(s.W,dtype=np.float32)[None]/s.W; h=np.exp(-((X-dawn[0])/.34)**2)*(np.exp(-q/(w*.30))*.7+np.exp(-q/(w*1.2))*.3)*dawn[2]; a+=h[...,None]*np.float32(lin(dawn[1]))
        return a
    def coast(s,cv,paint,res='50m',box=None):
        """the coast as an exact line. box=(lon0,lon1,lat0,lat1): only there"""
        P=skia.Path()
        for r in coastlines(res):
            if box is not None and not ((r[:,0]>box[0])&(r[:,0]<box[1])&(r[:,1]>box[2])&(r[:,1]<box[3])).any(): continue
            q=s.at(r[:,0],r[:,1]); v=q[:,2]>.02; i=0; n=len(q)
            while i<n:
                if not v[i]: i+=1; continue
                j=i
                while j+1<n and v[j+1]: j+=1
                if j>i: P.addPoly([skia.Point(float(a),float(b)) for a,b,_ in q[i:j+1]],False)
                i=j+1
        cv.drawPath(P,paint); return P
