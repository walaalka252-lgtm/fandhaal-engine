from .vp import *
from scipy.spatial import cKDTree
def facets(w,h,n,seed,tilt=1.0,jit=1.0,asp=1.0):
    """crystalline height field: lower envelope of random tilted planes -> normals"""
    r=np.random.RandomState(seed); p=np.c_[r.rand(n)*w*1.3-w*.15,(r.rand(n)*h*1.3-h*.15)]; g=r.randn(n,2)*tilt; o=r.rand(n)*jit*math.sqrt(w*h/n)
    T=cKDTree(p*[1,asp]); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); q=np.c_[xx.ravel(),yy.ravel()*asp]
    d,i=T.query(q,k=6,workers=2); dx=xx.ravel()[:,None]-p[i,0]; dy=yy.ravel()[:,None]-p[i,1]
    v=d*1.0+o[i]+g[i,0]*dx+g[i,1]*dy; b=v.argmin(1); a=np.arange(len(b)); s2=np.partition(v,1,1); edge=(s2[:,1]-s2[:,0]).reshape(h,w)
    dd=np.maximum(d[a,b],1e-3); nx=-(dx[a,b]/dd*.55+g[i[a,b],0]); ny=-(dy[a,b]/dd*.55+g[i[a,b],1])
    return nx.reshape(h,w).astype(np.float32),ny.reshape(h,w).astype(np.float32),edge.astype(np.float32)
def ice_tex(w,h,seed=2,cells=(26,110,420),L=(-.55,-.72,.62)):
    ds=1; N=np.zeros((h,w),np.float32); nx=N.copy(); ny=N.copy(); E=N.copy()
    for k,(c,am) in enumerate(zip(cells,(1.0,.62,.30))):
        a,b,e=facets(w,h,c,seed+k*7,.75,.9,.72); nx+=a*am; ny+=b*am; E+=np.exp(-e/(2.2 if k else 3.0))*am*(.8 if k<2 else .4)
    n=fbm(h,w,24,5,seed+50); gy,gx=np.gradient(cv2.GaussianBlur(n,(0,0),1.2)); nx+=-gx*20; ny+=-gy*20
    q=1/np.sqrt(nx*nx+ny*ny+1.1); l=np.array(L)/np.linalg.norm(L); lam=(nx*l[0]+ny*l[1]+1.05*l[2])*q
    return np.clip(lam*.62+.38,0,1),E,n
def ramp(x,cols,pos):
    c=np.array([[int(mp(h)[i:i+2],16) for i in (5,3,1)] for h in cols],np.float32); o=np.zeros((*x.shape,3),np.float32)
    for k in range(3): o[...,k]=np.interp(x,pos,c[:,k])
    return o
def mask_of(p,w,h):
    a,s,cv=surf(w,h); cv.drawPath(p,fill('#FFFFFF')); return a[...,3].astype(np.float32)/255
def berg(w=1080,h=1500,wl=330,seed=2):
    """returns premultiplied BGRA of the whole berg; wl = waterline row"""
    top=[(150,wl),(196,wl-52),(236,wl-96),(262,wl-150),(318,wl-186),(352,wl-238),(398,wl-300),(436,wl-292),(470,wl-246),(520,wl-226),(560,wl-262),(600,wl-236),(640,wl-168),(712,wl-140),(760,wl-88),(812,wl-60),(866,wl)]
    bot=[(938,wl+60),(985,wl+170),(960,wl+300),(1002,wl+430),(948,wl+560),(900,wl+700),(812,wl+812),(760,wl+930),(662,wl+1010),(596,wl+1105),(520,wl+1080),(452,wl+968),(372,wl+900),(300,wl+770),(214,wl+660),(168,wl+520),(96,wl+420),(120,wl+290),(62,wl+180),(104,wl+70)]
    r=np.random.RandomState(8); pts=[]; al=top+bot
    for i,(a,b) in enumerate(zip(al,al[1:]+al[:1])):
        pts.append(a); 
        for f in (.33,.66): pts.append((mix(a[0],b[0],f)+r.randn()*7,mix(a[1],b[1],f)+r.randn()*7))
    p=poly(pts,True); m=mask_of(p,w,h); lam,E,n=ice_tex(w,h,seed)
    dt=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); dome=np.clip(dt/150,0,1)**.6
    yy=np.arange(h,dtype=np.float32)[:,None]; xx=np.arange(w,dtype=np.float32)[None]
    side=np.clip(1.12-(xx/w)*.62,0,1.2)
    up=ramp(np.clip(lam*side*1.02+.10*(1-dome)-E*.05,0,1),['#231B5C','#4A3FA6','#8E82E4','#D5CEFF','#FFFFFF'],[0,.28,.52,.76,1])
    dn=np.clip((yy-wl)/(h-wl),0,1)
    lo=ramp(np.clip(lam*side*(1.0-.50*dn)+.14*(1-dome)*(1-dn),0,1),['#0C0834','#231C78','#4A41C4','#8C86FF','#DAD8FF'],[0,.26,.5,.76,1])
    lo=lo*(1-.72*dn[...,None]**1.15)+BG(46,14,14)*(.72*dn[...,None]**1.15)
    lo+=np.clip(E,0,1)[...,None]*BG(90,62,66)*(1-dn[...,None])*.55; up+=np.clip(E,0,1)[...,None]*BG(40,26,26)
    k=np.clip((yy-wl+3)/6,0,1)[...,None]*np.ones((1,w,1),np.float32); im=up*(1-k)+lo*k
    rim=np.clip(1-dt/9,0,1)*(m); im+=rim[...,None]*BG(255,200,205)*(.50*(1-k)+.30*k*(1-dn[...,None]))
    a=np.dstack([np.clip(im,0,255)*m[...,None],m*255]).astype(np.uint8); return a,p
if __name__=='__main__':
    import time; t=time.time(); a,p=berg(); print(time.time()-t); np.save('berg.npy',a)
    bg=np.zeros((*a.shape[:2],3),np.float32); bg[:]=(60,22,20); al=a[...,3:]/255.; cv2.imwrite('v.jpg',np.clip(a[...,:3]+bg*(1-al),0,255).astype(np.uint8),[1,92])
