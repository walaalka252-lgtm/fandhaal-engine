"""Case File 3D: the pictures between two drawn ones. Every point goes to its true new place (camera and things), then haze, focus, film colour."""
import numpy as np, OpenEXR, cv2, math, os, json, sys, time
from numba import njit, prange
cv2.setNumThreads(1)
@njit(cache=True, fastmath=True)
def warp(X,Id,Mt,Rt,ct,f,cx,cy,H,W,zb,su,sv):
    """draws the picture's own surface (two small triangles for every four pixels) from the new camera"""
    h,w=Id.shape; U=np.empty((h,w),np.float32); V=np.empty((h,w),np.float32); Z=np.empty((h,w),np.float32)
    for i in range(h):
        for j in range(w):
            x,y,z=X[i,j,0],X[i,j,1],X[i,j,2]; k=Id[i,j]
            if k>0: M=Mt[k-1]; x,y,z=M[0,0]*x+M[0,1]*y+M[0,2]*z+M[0,3],M[1,0]*x+M[1,1]*y+M[1,2]*z+M[1,3],M[2,0]*x+M[2,1]*y+M[2,2]*z+M[2,3]
            x-=ct[0];y-=ct[1];z-=ct[2]; a=Rt[0,0]*x+Rt[1,0]*y+Rt[2,0]*z; b=Rt[0,1]*x+Rt[1,1]*y+Rt[2,1]*z; c=-(Rt[0,2]*x+Rt[1,2]*y+Rt[2,2]*z)
            if c<.05: Z[i,j]=-1; U[i,j]=0; V[i,j]=0
            else: Z[i,j]=c; U[i,j]=cx+f*a/c; V[i,j]=cy-f*b/c
    for i in range(h-1):
        for j in range(w-1):
            z0,z1,z2,z3=Z[i,j],Z[i,j+1],Z[i+1,j],Z[i+1,j+1]; mn=min(z0,z1,z2,z3); mx=max(z0,z1,z2,z3)
            if mn<0: continue
            k=Id[i,j]
            if Id[i,j+1]!=k or Id[i+1,j]!=k or Id[i+1,j+1]!=k or mx-mn>.045*mn: continue
            for t in range(2):
                if t==0: ua,va,za,ia,ja=U[i,j],V[i,j],z0,i,j; ub,vb,zc,ib,jb=U[i,j+1],V[i,j+1],z1,i,j+1; uc,vc,zd,ic,jc=U[i+1,j],V[i+1,j],z2,i+1,j
                else: ua,va,za,ia,ja=U[i+1,j+1],V[i+1,j+1],z3,i+1,j+1; ub,vb,zc,ib,jb=U[i+1,j],V[i+1,j],z2,i+1,j; uc,vc,zd,ic,jc=U[i,j+1],V[i,j+1],z1,i,j+1
                ar=(ub-ua)*(vc-va)-(uc-ua)*(vb-va)
                if ar<=1e-6: continue
                x0=max(0,int(math.ceil(min(ua,ub,uc)-1e-3))); x1=min(W-1,int(math.floor(max(ua,ub,uc)+1e-3))); y0=max(0,int(math.ceil(min(va,vb,vc)-1e-3))); y1=min(H-1,int(math.floor(max(va,vb,vc)+1e-3)))
                for y in range(y0,y1+1):
                    for x in range(x0,x1+1):
                        w1=((x-ua)*(vc-va)-(uc-ua)*(y-va))/ar; w2=((ub-ua)*(y-va)-(x-ua)*(vb-va))/ar; w0=1-w1-w2
                        if w0<-1e-3 or w1<-1e-3 or w2<-1e-3: continue
                        z=w0*za+w1*zc+w2*zd
                        if z<zb[y,x]: zb[y,x]=z; su[y,x]=w0*ja+w1*jb+w2*jc; sv[y,x]=w0*ia+w1*ib+w2*ic
    for i in range(h):      # the rims, one pixel wide, only where nothing nearer is
        for j in range(w):
            z=Z[i,j]
            if z<0: continue
            x=int(U[i,j]+.5); y=int(V[i,j]+.5)
            if 0<=x<W and 0<=y<H and z*1.004<zb[y,x] : 
                if zb[y,x]>1e8 or z<zb[y,x]*.93: zb[y,x]=z*1.002; su[y,x]=j; sv[y,x]=i
@njit(cache=True, fastmath=True)
def mix(A,B,za,zb,s,out,zo):
    H,W=za.shape
    for y in range(H):
        for x in range(W):
            a,b=za[y,x],zb[y,x]
            if a>1e8 and b>1e8: zo[y,x]=-1; continue
            if a>1e8 or b<a*.992: ka=0.
            elif b>1e8 or a<b*.992: ka=1.
            else: ka=1-s
            zo[y,x]=min(a,b)
            for c in range(3): out[y,x,c]=A[y,x,c]*ka+B[y,x,c]*(1-ka)
@njit(cache=True, fastmath=True, parallel=False)
def focus(I,Z,foc,ap,mx,out,TX,TY,TR):
    """depth of field: near things spread over far ones, not the other way"""
    H,W=Z.shape; n=len(TX); C=np.empty((H,W),np.float32)
    for y in range(H):
        for x in range(W): C[y,x]=min(mx,abs(ap*(1/foc-1/Z[y,x])))
    M=np.empty((H//8+1,W//8+1),np.float32); M[:]=0
    for y in range(H):
        for x in range(W): M[y//8,x//8]=max(M[y//8,x//8],C[y,x])
    for y in range(H):
        for x in range(W):
            c0=C[y,x]; r=c0; by,bx=y//8,x//8
            for q in range(-2,3):
                for p in range(-2,3):
                    yy,xx=by+q,bx+p
                    if 0<=yy<M.shape[0] and 0<=xx<M.shape[1]: r=max(r,min(M[yy,xx],(abs(q)+abs(p))*8+M[yy,xx] if False else M[yy,xx]))
            if r<.6: out[y,x]=I[y,x]; continue
            a0=a1=a2=0.; w=0.; z0=Z[y,x]
            for k in range(n):
                d=r*TR[k]; xx=int(x+r*TX[k]+.5); yy=int(y+r*TY[k]+.5)
                if xx<0 or yy<0 or xx>=W or yy>=H: continue
                c=C[yy,xx]
                if Z[yy,xx]>z0*1.02 : c=min(c,c0)
                q=min(1.,max(0.,c-d+1.))/(1.+c*c*.6)
                if q>0: a0+=I[yy,xx,0]*q; a1+=I[yy,xx,1]*q; a2+=I[yy,xx,2]*q; w+=q
            if w<1e-4: out[y,x]=I[y,x]
            else: out[y,x,0]=a0/w; out[y,x,1]=a1/w; out[y,x,2]=a2/w
n=61; g=(math.sqrt(5)-1)*math.pi; TR=np.sqrt((np.arange(n)+.0)/(n-1)).astype(np.float32); TX=(TR*np.cos(np.arange(n)*g)).astype(np.float32); TY=(TR*np.sin(np.arange(n)*g)).astype(np.float32)
A1=np.array([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]],np.float32); A2=np.linalg.inv(A1).astype(np.float32)
def film(I,exp=.38,power=1.5,sat=1.16):
    x=np.maximum(I*2**exp,1e-10)@A1.T; x=np.clip((np.log2(np.maximum(x,1e-10))+12.47393)/16.5,0,1).astype(np.float32); x2=x*x; x4=x2*x2; x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232; x=np.maximum(x,0)**power; l=(x@np.array([.2126,.7152,.0722],np.float32))[...,None]; x=l+(x-l)*sat; return np.clip(x@A2.T,0,1)
class Key:
    def __init__(s,p):
        f=OpenEXR.File(p); c={}
        for q in f.parts: c.update({k:v.pixels for k,v in q.channels.items()})
        s.C=np.ascontiguousarray(c['ViewLayer.Combined'][...,:3]).astype(np.float32); s.X=np.stack([c[f'ViewLayer.Position.{a}'] for a in 'XYZ'],-1).astype(np.float32); s.I=np.ascontiguousarray(c['ViewLayer.Object Index.X']).astype(np.int32)
class Scene:
    def __init__(s, d, haze):
        q = dict(np.load(d + '/path.npz')); s.cams = q['cams']; s.mats = q['mats']; s.foc = q['foc']; s.a = int(q['a']); s.b = int(q['b']); s.lens = float(q['lens']); s.W, s.H = (int(v) for v in q['wh']); s.d = d; s.keys = sorted(int(f[:5]) for f in os.listdir(d) if f.endswith('.exr') and f[:5].lstrip('-').isdigit() and len(f) == 9); s.K = {}; s.haze = haze
    def key(s, i):
        if i not in s.K:
            for k in list(s.K):
                if k < i - 60 or k > i + 60: del s.K[k]
            s.K[i] = Key(f'{s.d}/{i:05d}.exr')
        return s.K[i]
    def one(s, k, i):
        q = s.key(k); H, W = s.H, s.W; Mt = (s.mats[i - s.a] @ np.linalg.pinv(s.mats[k - s.a])).astype(np.float32) if len(s.mats[0]) else np.zeros((1, 4, 4), np.float32); c = s.cams[i - s.a]; z = np.full((H, W), 1e9, np.float32); u = np.zeros((H, W), np.float32); v = np.zeros((H, W), np.float32); warp(q.X, q.I, Mt, c[:3, :3].astype(np.float32), c[:3, 3].astype(np.float32), s.lens / 36 * W, (W - 1) / 2, (H - 1) / 2, H, W, z, u, v); return cv2.remap(q.C, u, v, cv2.INTER_CUBIC), z
    def frame(s, i, ap=6., mx=11):
        """colour picture (8 bit) and depth of frame i"""
        ka = max(k for k in s.keys if k <= i); kb = min(k for k in s.keys if k >= i); A, za = s.one(ka, i)
        if kb != ka: B, zb = s.one(kb, i); o = np.empty_like(A); z = np.empty_like(za); mix(A, B, za, zb, (i - ka) / (kb - ka), o, z)
        else: o, z = A, np.where(za > 1e8, -1, za).astype(np.float32)
        h = (z < 0).astype(np.uint8); s.holes = float(h.mean())
        if h.any():
            o = np.where(h[..., None] > 0, 0, o).astype(np.float32); z = z.copy()     # what no picture has seen is empty, never left as it was in the memory
            for n in (9, 33, 129, 513):         # small gaps from their near neighbours, larger ones from farther away
                m = (z > 0).astype(np.float32); w = cv2.blur(m, (n, n)); ok = (m == 0) & (w > .02)
                if ok.any(): f = cv2.blur(o * m[..., None], (n, n)); zz = cv2.blur(z * m, (n, n)); o[ok] = f[ok] / w[ok][:, None]; z[ok] = np.maximum(zz[ok] / w[ok], .2)
                if (z > 0).all(): break
        W = o.shape[1]; o = np.maximum(np.nan_to_num(o, nan=0., posinf=30., neginf=0.), 0); den, col = s.haze(i / 24); t = np.exp(-z * den)[..., None]; o = (o * t + np.array(col, np.float32) * (1 - t)).astype(np.float32); q = np.empty_like(o); focus(np.minimum(o, 30), z, float(s.foc[i - s.a]), ap * s.lens / 36 * 3.9 * W / 1280, mx * W / 1280, q, TX, TY, TR); gl = cv2.GaussianBlur(np.maximum(cv2.resize(q, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA) - 1.1, 0), (0, 0), 7 * W / 1280); q += .10 * cv2.resize(gl, (q.shape[1], q.shape[0])); return (film(q)[..., ::-1] * 255).astype(np.uint8), z
