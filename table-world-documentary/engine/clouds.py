# clouds.py - the clouds of the table world: baked volumes placed in the scene, with lens blur by distance and shadows
import os,numpy as np,cv2,ctypes as CT,time,paths
_L=paths.lib('vol'); _p=lambda a:a.ctypes.data_as(CT.c_void_p); LDIR=np.array([-7.2,18.,-9.6]); LDIR/=np.linalg.norm(LDIR)
SHP={0:(208,112,152),1:(232,72,160),2:(136,92,120)}; KIND=[0,0,0,0,0,1,1,1,2,2,2,2]; SEED=[3,8,21,34,52,66,71,93,105,112,119,133]; _G={}
def tidy(g):   # no loose crumbs round a cloud
    from scipy import ndimage as N; d=g[...,0]; l,n=N.label(d>14); z=np.bincount(l.ravel()); z[0]=0; bad=np.isin(l,np.where((z<.02*z.max())&(z>0))[0]); d[N.binary_dilation(bad,iterations=2)&~N.binary_dilation((l>0)&~bad,iterations=1)]=0; d[bad]=0
def grid(k):
    if k not in _G:
        nx,ny,nz=SHP[KIND[k]]; fn=os.path.join(paths.CACHE,f'cloud{k}.npy')
        if os.path.exists(fn): g=np.load(fn,mmap_mode='r')
        else: g=np.empty((nz,ny,nx,4),np.uint8); _L.vol_bake(nx,ny,nz,CT.c_uint32(SEED[k]),KIND[k],_p(LDIR.astype(np.float32)),_p(g),2); tidy(g); np.save(fn+f'.{os.getpid()}.npy',g); os.replace(fn+f'.{os.getpid()}.npy',fn)
        g=np.ascontiguousarray(g); c=np.empty(((nz+7)//8,(ny+7)//8,(nx+7)//8),np.uint8); _L.vol_coarse(nx,ny,nz,_p(g),_p(c)); _G[k]=(nx,ny,nz,g,c)
    return _G[k]
class Cl:   # k: which cloud, c: centre, w: width; st: stretch of height and depth; glow: how much it shines from inside
    __slots__=('k','c','w','st','yaw','ext','er','glow','ph','tag')
    def __init__(s,k,c,w,st=(1.,1.),yaw=0.,ext=9.,er=.42,glow=0.,ph=0.,tag=''): s.k,s.c,s.w,s.st,s.yaw,s.ext,s.er,s.glow,s.ph,s.tag=k,np.array(c,float),w,st,yaw,ext,er,glow,ph,tag
    def size(s): nx,ny,nz=SHP[KIND[s.k]]; return np.array([s.w,s.w*ny/nx*s.st[0],s.w*nz/nx*s.st[1]])
    def inst(s,c=None,glow=None): return np.array([*(s.c if c is None else c),*s.size(),s.yaw,s.ext,s.er,s.glow if glow is None else glow],np.float32)
def layer(cam,cl,dep,cols,lens,focus,frame=0,T=1,W=1280,H=720,fade=(.35,1.6)):   # cl: list of (inst array, k); cam: eye,r,u,f,tan -> premultiplied colour and cover
    e,r,u,f,tn=cam; CA=np.array([*e,*r,*u,*f,tn],np.float32); C=np.zeros((H,W,4),np.float32); D=[]
    for q,k in cl:
        d=float((q[:3]-e)@f); D.append((d,q,k))
    dep=None if dep is None else np.ascontiguousarray(dep,np.float32); cols=np.asarray(cols,np.float32)
    for d,q,k in sorted(D,key=lambda v:-v[0]):
        s=q[3:6]; rad=float(np.linalg.norm(s))*.5
        if d<-rad*.8: continue
        ex=np.array([[a,b,c] for a in (-.5,.5) for b in (-.5,.5) for c in (-.5,.5)])*s; cy,sy=np.cos(q[6]),np.sin(q[6]); P=np.stack([cy*ex[:,0]-sy*ex[:,2],ex[:,1],sy*ex[:,0]+cy*ex[:,2]],1)+q[:3]-e; z=P@f
        if z.min()>.12:
            X=W/2+P@r/(z*tn)*H/2; Y=H/2-P@u/(z*tn)*H/2; x0,x1,y0,y1=X.min(),X.max(),Y.min(),Y.max()
        else: x0,x1,y0,y1=0,W,0,H
        dn=max(d,.45); R=min(90.,abs(1-dn/focus)*lens/(dn*tn)*H/2); m=int(R*1.3)+2
        x0,y0,x1,y1=int(max(0,x0-m)),int(max(0,y0-m)),int(min(W,x1+m+1)),int(min(H,y1+m+1))
        if x1-x0<2 or y1-y0<2: continue
        sc=1 if R<3 else 2 if R<9 else 4; w,h=(x1-x0+sc-1)//sc,(y1-y0+sc-1)//sc; o=np.empty((h,w,4),np.float32); nx,ny,nz,g,co=grid(k)
        _L.vol_render(nx,ny,nz,_p(g),_p(co),_p(CA),W,H,x0,y0,w,h,sc,_p(dep) if dep is not None else None,_p(np.ascontiguousarray(q,np.float32)),_p(cols),_p(o),int(frame),T)
        if R>.8: o=cv2.GaussianBlur(o,(0,0),max(.5,R*.52/sc),borderType=cv2.BORDER_REPLICATE)
        if sc>1: o=cv2.resize(o,(w*sc,h*sc),interpolation=cv2.INTER_LINEAR)
        o=o[:y1-y0,:x1-x0]; v=C[y0:y1,x0:x1]; v*=1-o[...,3:4]; v+=o
    return C
def shadow(P,cl,steps=12,L=LDIR):   # P: (n,3) -> part of the lamp light that arrives
    P=np.ascontiguousarray(P,np.float32); t=np.ones(len(P),np.float32); l=L.astype(np.float32)
    for q,k in cl:
        nx,ny,nz,g,co=grid(k); _L.vol_shadow(nx,ny,nz,_p(g),_p(np.ascontiguousarray(q,np.float32)),_p(l),len(P),_p(P),_p(t),steps)
    return t
def camb(eye,yaw,pitch,roll=0.):   # pitch: 90 looks straight down, 0 along the table; yaw 0 looks to -z
    y,p=np.radians(yaw),np.radians(pitch); f=np.array([np.sin(y)*np.cos(p),-np.sin(p),-np.cos(y)*np.cos(p)]); r=np.array([np.cos(y),0,np.sin(y)]); u=np.cross(r,f); c,s=np.cos(roll),np.sin(roll); return np.array(eye,float),r*c+u*s,u*c-r*s,f
KEY=np.array([1.,.88,.72])*2.05; AH=np.array([.34,.42,.54])*.34; ALO=np.array([.07,.10,.14])*.42; GLOW=np.array([1.,.44,.12])*3.4
def cols(key=KEY,ah=AH,al=ALO,gl=GLOW,fog=(.010,.015,.020),fd=0.): return np.array([*key,*ah,*al,*gl,*LDIR,*fog,fd],np.float32)
def tone(y,ev=1.1,con=1.28,piv=.36):   # the film curve without the picture effects
    y=np.maximum(y*ev,0)*.62; y=np.clip(y*(2.51*y+.03)/(y*(2.43*y+.59)+.14),0,1); y=np.where(y<.0031308,y*12.92,1.055*np.power(np.maximum(y,1e-8),1/2.4)-.055); return np.where(y<piv,piv*np.power(np.maximum(y,1e-6)/piv,con),1-(1-piv)*np.power(np.maximum(1-y,1e-6)/(1-piv),con)).astype(np.float32)
