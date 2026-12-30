# rigs.py - the skeletons, skins and movements of the people (Microsoft Rocketbox, MIT licence), kept in small files; no Blender needed.
# Axes: Y up, metres, a figure faces +Z.
import os, numpy as np, paths
from scene import *
_P=np.load(os.path.join(paths.DATA,'people.npz')); _M=np.load(os.path.join(paths.DATA,'moves.npz'))
_rig={}; _mesh={}; _clip={}; _topo={}
AVATARS=sorted({k.split('/')[0] for k in _P.files}); MOVES=sorted({k.split('/')[0] for k in _M.files if '/' in k})
_full=lambda n: n if n.startswith('Bip01') else 'Bip01 '+n
KEEP={'body':0,'head':1,'keffiyeh':2,'helmet':2,'equipment':3}   # which parts of a figure are shown (loose hair, badges and weapons stay out)
def _oct(e): e=e.astype(np.float32)/255*2-1; x,y=e.T; z=1-np.abs(x)-np.abs(y); t=np.maximum(-z,0); x=x+np.where(x>=0,-t,t); y=y+np.where(y>=0,-t,t); n=np.stack([x,y,z],1); return (n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)).astype(np.float64)
def matmap(av):   # part number of every material slot: 0 body, 1 head, 2 head cloth or helmet, 3 equipment, 9 hidden
    return np.array([next((v for k,v in KEEP.items() if k in str(m)),9) for m in _P[av+'/mats']])
def skel(av):
    """bone names (parents first), parent index, rest rotation and head position"""
    if av in _rig: return _rig[av]
    if '+' in av: _rig[av]=skel(av.split('+')[0]); return _rig[av]
    names=[_full(str(n)) for n in _P[av+'/names']]; par=[int(x) for x in _P[av+'/par']]; R=_P[av+'/R'].astype(float); P=_P[av+'/P'].astype(float); ix={n:i for i,n in enumerate(names)}; desc=[[] for _ in names]
    for i in range(len(names)):
        j=i
        while j>=0: desc[j].append(i); j=par[j]
    off=np.array([R[par[i]].T@(P[i]-P[par[i]]) if par[i]>=0 else P[i] for i in range(len(names))]); rel=np.array([R[par[i]].T@R[i] if par[i]>=0 else R[i] for i in range(len(names))])
    _rig[av]=dict(names=names,par=par,R=R,P=P,ix=ix,desc=[np.array(d) for d in desc],off=off,rel=rel); return _rig[av]
def mesh(av,ratio=1.):
    """rest vertices, normals, 4 weights a vertex, triangles, part number, class (0 body 1 arm 2 foot)"""
    ratio=1. if ratio>=1 else .5 if ratio>=.4 else .25; k=(av,ratio)
    if k in _mesh: return _mesh[k]
    if '+' in av:   # the body of the first with the head of the second
        a,b=[mesh(q,ratio) for q in av.split('+')]; SA,SB=[skel(q) for q in av.split('+')]; mp=np.array([SA['ix'].get(n,0) for n in SB['names']]); o={}
        ka,kb=a['mat']==0,b['mat']==1; ua,ia=np.unique(a['tri'][ka],return_inverse=True); ub,ib=np.unique(b['tri'][kb],return_inverse=True); ia=ia.reshape(-1,3); ib=ib.reshape(-1,3)
        for q in ('v','n','w','cls'): o[q]=np.concatenate([a[q][ua],b[q][ub]])
        o['idx']=np.concatenate([a['idx'][ua],mp[b['idx'][ub]]]); o['tri']=np.concatenate([ia,ib+len(ua)]).astype(np.int32); o['mat']=np.concatenate([np.zeros(len(ia),np.int32),np.ones(len(ib),np.int32)]); o['parts']=(ua,ub); _mesh[k]=o; return o
    g=lambda q: _P[f'{av}/{ratio}/{q}']; w=g('w').astype(float)/255; mm=matmap(av)
    _mesh[k]=dict(v=g('v').astype(float)/16000,n=_oct(g('n')),idx=g('idx').astype(np.int32),w=w/w.sum(1,keepdims=True),tri=g('tri').astype(np.int32),mat=mm[g('mat')].astype(np.int32),cls=g('cls').astype(np.int8)); return _mesh[k]
def topo(av):
    """the full skin split along the seams of its relief map: source vertex, uv, triangles, part number"""
    if av in _topo: return _topo[av]
    if '+' in av:
        ua,ub=mesh(av,1.)['parts']; c=0; S=[];U=[];T=[];K=[]
        for q,(nm,m,u) in enumerate(((av.split('+')[0],0,ua),(av.split('+')[1],1,ub))):
            t=topo(nm); k=t['mat']==m; w,i=np.unique(t['tri'][k],return_inverse=True); S.append(np.searchsorted(u,t['src'][w])+(len(ua) if q else 0)); U.append(t['uv'][w]); T.append(i.reshape(-1,3)+c); K.append(np.full(k.sum(),m,np.int32)); c+=len(w)
        _topo[av]=dict(src=np.concatenate(S),uv=np.concatenate(U),tri=np.concatenate(T).astype(np.int32),mat=np.concatenate(K)); return _topo[av]
    _topo[av]=dict(src=_P[av+'/src'].astype(np.int64),uv=_P[av+'/uv'].astype(np.float32)/65535,tri=_P[av+'/ttri'].astype(np.int32),mat=matmap(av)[_P[av+'/tmat']].astype(np.int32)); return _topo[av]
def relief(av,part): return os.path.join(paths.DATA,'normals',f'{av}_{"bhx"[min(part,2)]}.jpg')
def q_of(R):
    """rotation matrices -> quaternions (vectorised)"""
    R=np.asarray(R); s=R.shape[:-2]; m=R.reshape(-1,3,3); K=np.empty((len(m),4,4)); a,b,c=m[:,0,0],m[:,1,1],m[:,2,2]
    K[:,0,0]=a-b-c;K[:,1,1]=b-a-c;K[:,2,2]=c-a-b;K[:,3,3]=a+b+c; K[:,0,1]=K[:,1,0]=m[:,0,1]+m[:,1,0];K[:,0,2]=K[:,2,0]=m[:,0,2]+m[:,2,0];K[:,1,2]=K[:,2,1]=m[:,1,2]+m[:,2,1]
    K[:,0,3]=K[:,3,0]=m[:,2,1]-m[:,1,2];K[:,1,3]=K[:,3,1]=m[:,0,2]-m[:,2,0];K[:,2,3]=K[:,3,2]=m[:,1,0]-m[:,0,1]
    w,V=np.linalg.eigh(K); return V[:,:,3].reshape(s+(4,))
def R_of(q):
    q=q/np.linalg.norm(q,axis=-1,keepdims=True); x,y,z,w=np.moveaxis(q,-1,0)
    return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def clip(name):
    """a capture: world rotation of every bone (quaternion) and pelvis place; frame numbers are those of the original (30 a second)"""
    if name in _clip: return _clip[name]
    if name+'/q' not in _M.files: raise KeyError(f'no movement {name}; there are: '+' '.join(MOVES))
    q=np.cumsum(_M[name+'/q'].astype(np.int32),0).astype(float)/32000; q/=np.linalg.norm(q,axis=-1,keepdims=True); a,st,n=[int(x) for x in _M[name+'/i']]; nm=_M[name+'/names'] if name+'/names' in _M.files else _M['names']; p=_M[name+'/p'].astype(float)
    _clip[name]=dict(q=q,p=p,ix={_full(str(x)):i for i,x in enumerate(nm)},a=a,st=st,n=n,way=('walk' in name or 'run' in name)); return _clip[name]
def at_clip(c,f):
    """rotations and pelvis at capture frame f; walks go on and on, everything else swings back and forth"""
    n=len(c['q']); u=(f-c['a'])/c['st']
    if c['way']: P=n-1; k=np.floor(u/P); u=u-k*P; return _cub(c['q'],u,P),_cub(c['p'],u)+k*(c['p'][P]-c['p'][0])*[1,0,1]
    L=n-1.; u=abs(u)%(2*L); u=2*L-u if u>L else u; return _cub(c['q'],u),_cub(c['p'],u)
def _cub(a,f,loop=0):
    n=len(a); i=int(np.floor(f)); u=f-i; g=(lambda k:k%loop) if loop else (lambda k:min(max(k,0),n-1)); p0,p1,p2,p3=[a[g(i+d)] for d in (-1,0,1,2)]
    if loop: p0,p2,p3=[q*np.where((q*p1).sum(-1,keepdims=True)<0,-1.,1.) for q in (p0,p2,p3)]
    return p1+.5*u*(p2-p0+u*(2*p0-5*p1+4*p2-p3+u*(3*(p1-p2)+p3-p0)))
class Pose:
    def __init__(s,av,name=None,f=0.):
        S=s.S=skel(av); s.av=av; nb=len(S['names']); s.R=np.empty((nb,3,3)); s.P=np.empty((nb,3)); c=clip(name) if name else None
        if c: q,pel=at_clip(c,f); q=R_of(q); pel=pel*(S['P'][S['ix']['Bip01 Pelvis']][1]/(.923 if name.startswith('f_') else .895))
        for i,nm in enumerate(S['names']):
            p=S['par'][i]; j=c['ix'].get(nm) if c else None; s.R[i]=q[j] if j is not None else (s.R[p]@S['rel'][i] if p>=0 else S['R'][i])
            s.P[i]=(s.P[p]+s.R[p]@S['off'][i]) if p>=0 else S['P'][i]
            if c and (p<0 or nm=='Bip01 Pelvis'): s.P[i]=pel
    def i(s,b): return s.S['ix'][b if b.startswith('Bip01') else 'Bip01 '+b]
    def pos(s,b): return s.P[s.i(b)].copy()
    def turn(s,b,Rd,about=None):
        """rotate bone b and everything below it by the world rotation Rd"""
        i=s.i(b); d=s.S['desc'][i]; o=s.P[i].copy() if about is None else np.asarray(about,float); s.R[d]=Rd@s.R[d]; s.P[d]=o+(s.P[d]-o)@Rd.T; return s
    def move(s,v): s.P=s.P+np.asarray(v,float); return s
    def mixin(s,other,bones,w):
        """blend the listed bones towards another pose (rotations relative to the chest), keep the hierarchy intact"""
        T=s.i('Spine2') if 'Bip01 Spine2' in s.S['ix'] else s.i('Spine1'); K=s.R[T]@other.R[T].T
        for b in bones:
            if ('Bip01 '+b) not in s.S['ix']: continue
            i=s.i(b); a=q_of(s.R[i]); c=q_of(K@other.R[i]); c=c if a@c>=0 else -c; s.R[i]=R_of(a*(1-w)+c*w)
        s.refk(); return s
    def refk(s,root='Spine1'):
        for i in s.S['desc'][s.i(root)][1:]: p=s.S['par'][i]; s.P[i]=s.P[p]+s.R[p]@s.S['off'][i]
    def ik(s,side,target,pole,hand=None,w=1.):
        """put the wrist of side 'L'/'R' on target; the elbow points towards pole; hand = optional world rotation of the hand"""
        U,F,H=[s.i(f'{side} {b}') for b in ('UpperArm','Forearm','Hand')]; o,e,h=s.P[U].copy(),s.P[F].copy(),s.P[H].copy(); t=h+(np.asarray(target,float)-h)*w; a=np.linalg.norm(e-o); b=np.linalg.norm(h-e); d=t-o; L=np.linalg.norm(d); L=min(L,(a+b)*.999); d=d/np.linalg.norm(d); t=o+d*L
        ca=(a*a+L*L-b*b)/(2*a*L); po=np.asarray(pole,float)-o; po=po-d*(po@d); po/=np.linalg.norm(po)+1e-9; e2=o+d*(a*ca)+po*(a*np.sqrt(max(0,1-ca*ca)))
        s.turn(f'{side} UpperArm',_between(e-o,e2-o)); s.turn(f'{side} Forearm',_between(s.P[H]-s.P[F],t-s.P[F]))
        if hand is not None: s.turn(f'{side} Hand',np.asarray(hand)@s.R[H].T)
        return s
    def skin(s,ratio=1.):
        m=mesh(s.av,ratio); D=s.R@np.transpose(s.S['R'],(0,2,1)); t=s.P-np.einsum('nij,nj->ni',D,s.S['P']); A=np.concatenate([D.reshape(-1,9),t],1); B=(m['w'][:,:,None]*A[m['idx']]).sum(1); Q=B[:,:9].reshape(-1,3,3)
        v=np.einsum('nij,nj->ni',Q,m['v'])+B[:,9:]; n=np.einsum('nij,nj->ni',Q,m['n']); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; return v,n
def _between(a,b):
    """smallest rotation that takes direction a to direction b"""
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b
    if c<-.9999: return -np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def axis(a,ang):
    a=np.asarray(a,float); a/=np.linalg.norm(a); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(ang)*K+(1-np.cos(ang))*K@K
