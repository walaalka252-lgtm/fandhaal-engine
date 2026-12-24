from vp import *; import json,glob
def topo(fn):
    j=json.load(open(fn)); sc,tr=j['transform']['scale'],j['transform']['translate']; arcs=[]
    for a in j['arcs']:
        x=y=0;o=[]
        for d in a: x+=d[0];y+=d[1];o.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
        arcs.append(o)
    def ring(r):
        o=[]
        for i in r: a=arcs[i] if i>=0 else arcs[~i][::-1]; o+=a if not o else a[1:]
        return o
    def polys(g): return [[ring(r) for r in p] for p in ([g['arcs']] if g['type']=='Polygon' else g['arcs'] if g['type']=='MultiPolygon' else [])]
    return j,polys
B_='nf/x/world-atlas-2.0.2/package/'
def maps(w=8192):
    """equirectangular masks: land, coast, japan, hatching"""
    h=w//2; X=lambda p:((p[0]+180)/360*w,(90-p[1])/180*h)
    def add(P_,r):
        o=[list(r[0])]
        for q in r[1:]:
            x=q[0]
            while x-o[-1][0]>180: x-=360
            while x-o[-1][0]<-180: x+=360
            o.append([x,q[1]])
        if abs(o[-1][0]-o[0][0])>180: s_=-90 if np.mean([q[1] for q in o])<0 else 90; o+=[[o[-1][0],s_],[o[0][0],s_]]
        for k in (-360,0,360): P_.addPoly([skia.Point(*X((q[0]+k,q[1]))) for q in o],True)
    j,pl=topo(B_+'land-50m.json'); L=skia.Path()
    for g in j['objects']['land']['geometries']:
        for p in pl(g):
            for r in p: add(L,r)
    L.setFillType(skia.PathFillType.kEvenOdd)
    j2,pl2=topo(B_+'countries-50m.json'); J=skia.Path(); C_=skia.Path()
    for g in j2['objects']['countries']['geometries']:
        for p in pl2(g):
            for r in p: (J if g['properties']['name']=='Japan' else C_).addPoly([skia.Point(*X(q)) for q in r],True)
    def m(f):
        a,s,cv=surf(w,h); f(cv); return a[...,3].copy()
    land=m(lambda c:c.drawPath(L,fill('#FFFFFF'))); coast=m(lambda c:c.drawPath(L,stroke('#FFFFFF',3.2))); jp=m(lambda c:c.drawPath(J,fill('#FFFFFF'))); jpc=m(lambda c:c.drawPath(J,stroke('#FFFFFF',4.5)))
    ht=np.zeros((h,w),np.uint8); st=w/360*1.05; yy=np.arange(h); ln=np.clip(1.15-np.abs(((yy/st)%1)-.5)*st/2.1*1.0,0,1); 
    n=fbm(h//8,w//8,14,5,4); n=cv2.resize(n,(w,h),interpolation=cv2.INTER_LINEAR); wv=np.clip(.35+(n-.38)*2.6,.12,1.0); ht=(np.clip(1.5*wv*1.25-np.abs(((yy[:,None]/st)%1)-.5)*3.6+.35,0,1)*255).astype(np.uint8)
    gr=m(lambda c:[c.drawLine(x*w/360,0,x*w/360,h,stroke('#FFFFFF',2.0)) for x in range(0,361,15)]+[c.drawLine(0,y*h/180,w,y*h/180,stroke('#FFFFFF',2.0)) for y in range(0,181,15)])
    return dict(land=land,coast=coast,jp=jp,jpc=jpc,hatch=ht,grat=gr,w=w,h=h)
_M=None
def ll(lon,lat): a,b=math.radians(lon),math.radians(lat); return np.array([math.cos(b)*math.sin(a),math.sin(b),math.cos(b)*math.cos(a)])
class Globe:
    def __init__(s,R=440,ss=2):
        global _M
        if _M is None: _M=maps()
        s.R=R; n=(R*2+8)*ss; s.n=n; yy,xx=np.mgrid[0:n,0:n].astype(np.float32); s.x=(xx-n/2+.5)/(R*ss); s.y=-(yy-n/2+.5)/(R*ss); r2=s.x**2+s.y**2; s.z=np.sqrt(np.clip(1-r2,0,1)); r=np.sqrt(r2); s.a=np.clip((1-r)*R*ss/1.6+.5,0,1); s.r=r; s.ss=ss
    def basis(s,lon,lat,roll=0.):
        a,b=math.radians(lon),math.radians(lat); f=ll(lon,lat); e=np.array([math.cos(a),0,-math.sin(a)]); n=np.cross(f,e); c,q=math.cos(math.radians(roll)),math.sin(math.radians(roll)); return e*c+n*q,n*c-e*q,f
    def draw(s,lon,lat,roll=0.,jp=0.,light=(-.45,.62,.64)):
        e,n,f=s.basis(lon,lat,roll); X=s.x*e[0]+s.y*n[0]+s.z*f[0]; Y=s.x*e[1]+s.y*n[1]+s.z*f[1]; Z=s.x*e[2]+s.y*n[2]+s.z*f[2]
        u=((np.arctan2(X,Z)/(2*np.pi)+.5)*_M['w']).astype(np.float32); v=((.5-np.arcsin(np.clip(Y,-1,1))/np.pi)*_M['h']).astype(np.float32)
        S=lambda k:cv2.remap(_M[k],u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype(np.float32)/255
        land,coast,ht,gr=S('land'),S('coast'),S('hatch'),S('grat'); l=np.array(light)/np.linalg.norm(light); d=np.clip(s.x*l[0]+s.y*l[1]+s.z*l[2],0,1); fres=np.clip(s.r,0,1)**5
        c=lambda h:np.array([int(mp(h)[i:i+2],16) for i in (5,3,1)],np.float32)
        sea=c('#0A0724')*(1-d[...,None])+c('#2A1D86')*d[...,None]; im=sea+gr[...,None]*c('#7C6BE8')*.20
        lc=c('#171046')*(1-d[...,None])+c('#4433B4')*d[...,None]; im=im*(1-land[...,None])+lc*land[...,None]; im+=(land*ht)[...,None]*c('#B7A9FF')*(.10+.62*d[...,None]); im+=coast[...,None]*c('#D9D0FF')*(.22+.62*d[...,None])
        if jp>0: 
            j=S('jp'); jc=S('jpc'); im=im*(1-j[...,None]*jp*.92)+c('#FFB65C')*j[...,None]*jp*1.05+jc[...,None]*c('#FFE2B0')*jp*.55
        im+=fres[...,None]*c('#8E74FF')*.62*(.35+.65*d[...,None]); o=np.dstack([np.clip(im,0,255)*s.a[...,None],s.a*255]); m=s.n//s.ss
        return cv2.resize(o,(m,m),interpolation=cv2.INTER_AREA).astype(np.uint8)
    def proj(s,p,lon,lat,roll,cx,cy,lift=1.0):
        e,n,f=s.basis(lon,lat,roll); return cx+float(p@e)*s.R*lift,cy-float(p@n)*s.R*lift,float(p@f)
def slerp(a,b,k):
    w=math.acos(clamp(float(a@b),-1,1)); return (math.sin((1-k)*w)*a+math.sin(k*w)*b)/math.sin(w)
if __name__=='__main__':
    import time; t=time.time(); G=Globe(); print('maps',time.time()-t); o=[]
    for lon,lat,j in ((-28,44,0),(-95,46,0),(-160,42,1)):
        t=time.time(); g=G.draw(lon,lat,0,j); print(time.time()-t); a,sf,cv=surf(1080,1080); cv.clear(C('#0A0720')); cv.drawCircle(540,540,620,skia.Paint(Shader=rad((540,540),620,[('#6C3BFF',.7),('#6C3BFF',.25),('#6C3BFF',0)],[.66,.76,1]))); cv.drawImage(img(g),540-g.shape[1]/2,540-g.shape[0]/2); o.append(a[...,:3].copy())
    cv2.imwrite('v.jpg',cv2.resize(np.hstack(o),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA),[1,92])
