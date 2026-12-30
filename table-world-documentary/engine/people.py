# people.py - the statue people: one-colour figures that move slowly like real captures; clothing, poses, things in the hand, crowds
import cv2
from rigs import *; import wear
from wear import headtri, headwear, gown, ring, parasol, cane, reticule, _join
FPS=24
def _part(v,n,t,m,uv=None): return (np.asarray(v,np.float32),np.asarray(n,np.float32),np.asarray(t,np.int32),np.full(len(t),m,np.int32) if np.isscalar(m) else np.asarray(m,np.int32),uv)
def merge(ps):
    ps=[p for p in ps if p is not None]; c=0; T=[]
    for p in ps: T.append(p[3]+c); c+=len(p[0])
    return [np.concatenate([p[0] for p in ps]),np.concatenate([p[1] for p in ps]),np.concatenate([p[2] for p in ps]),np.concatenate(T),np.concatenate([p[4] for p in ps])]
def _tex(X,path):
    d=X.__dict__.setdefault('_paths',{})
    if path not in d: d[path]=X.add(path)
    return d[path]
TOP={'bf3':.905,'fa2':.925,'bf4':.945,'fa11':1.055,'cf1':.86}   # women whose own clothes get a long skirt from this height
_hw={}; _ts={}
def tess(tri):
    e=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]); u,i=np.unique(np.sort(e,1),axis=0,return_inverse=True); n=len(tri); i=i.reshape(-1); a,b,c=i[:n],i[n:2*n],i[2*n:]; return u,(tri,a,b,c)
def bulge(v,n,u,al=.62):
    p,q,a,b=v[u[:,0]],v[u[:,1]],n[u[:,0]],n[u[:,1]]; m=(p+q)/2; w=np.clip(((a*b).sum(1)-.25)/.5,0,1)[:,None]; d=(-((m-p)*a).sum(1,keepdims=True)*a-((m-q)*b).sum(1,keepdims=True)*b)/2; k=a+b; k/=np.linalg.norm(k,axis=1,keepdims=True)+1e-9; return m+al*w*d,k
SKIRT=dict(long=dict(top=.95,bot=.045,hem=(.200,.235),fold=.020,nf=11),robe=dict(top=1.26,bot=.075,hem=(.185,.215),fold=.013,nf=9),sarong=dict(top=.99,bot=.115,hem=(.165,.178),fold=.009,nf=5),narrow=dict(top=.95,bot=.06,hem=(.175,.195),fold=.012,nf=8),short=dict(top=1.05,bot=.52,hem=(.20,.215),fold=.016,nf=9))
class Per:
    """a person. av: figure (see ROLES), clip_/f0: movement and the frame it starts from, mat: colour ('hos' hero, 'man','man2','woman'),
    pos, yaw (0 looks to +z, pi/2 to +x), rate: speed of the movement against real life (.16-.30 looks like a statue that breathes; walkers .20-.30)
    hat, stache, skirt (name in SKIRT or a dict), over: list of 'shawl','cloak','sash'; edit(p,i) bends the pose, props(p,i) puts things in the hand"""
    def __init__(s,M,X,av,clip_,f0,mat='man',pos=(0,0,0),yaw=0.,rate=.22,hat=None,ratio=1.,nmap=None,edit=None,props=None,scale=1.,seed=0,stache=None,sash=None,tilt=(0,0),lod=None,top=None,skirt=None,over=()):
        s.M,s.av,s.clip,s.f0,s.rate,s.pos,s.yaw,s.ratio,s.edit,s.props,s.scale,s.seed=M,av,clip_,f0,rate,np.array(pos,float),yaw,ratio,edit,props,scale,seed; s.matn=mat; nmap=(ratio>=1) if nmap is None else nmap; B,H_=(av.split('+')*2)[:2] if '+' in av else (av,av); s.fem=B in TOP; kid=B[0]=='c'; s.lod=(0 if ratio>=1 else 1 if ratio>=.45 else 2) if lod is None else lod; s.over=tuple(over); s.skirt=SKIRT[skirt] if isinstance(skirt,str) else skirt
        if nmap:
            s.tp=topo(av); tb,th=_tex(X,relief(B,0)),_tex(X,relief(H_,1)); k0=f'{mat}_{av}_'; tx=_tex(X,relief(B,2)) if os.path.exists(relief(B,2)) else -1
            if k0+'b' not in M.n:
                b=M.a[M[mat]]; M.add(k0+'b',b[0],b[1],b[2],b[3],ntex=tb,p=(1,1,0,0),type=8); M.add(k0+'h',b[0],b[1],b[2],b[3],ntex=th,p=(1,1,0,0),type=8); M.add(k0+'x',b[0],b[1],b[2],b[3],ntex=tx,p=(1,1,0,0),type=8); M.add(k0+'e',b[0],b[1],b[2],b[3],type=8)
            k=s.tp['mat']<4
            if s.fem and not kid: q=headtri(av)['keep']; k=k.copy(); i=np.where(s.tp['mat']==1)[0]; k[i[~q]]=False
            s.tri=s.tp['tri'][k]; s.tm=np.array([M[k0+q] for q in 'bhxe'])[s.tp['mat'][k]]; s.uv=s.tp['uv']; s.src=s.tp['src']; key=(av,s.fem and not kid)
            if key not in _ts:
                u,(t,a,b,c)=tess(s.tri); o=len(s.src); _ts[key]=(u,np.concatenate([np.stack(q,1) for q in ((t[:,0],a+o,c+o),(a+o,t[:,1],b+o),(c+o,b+o,t[:,2]),(a+o,b+o,c+o))]).astype(np.int32),np.concatenate([s.uv,(s.uv[u[:,0]]+s.uv[u[:,1]])/2]).astype(np.float32))
            s.ts=_ts[key]; s.tm=np.tile(s.tm,4)
        else:
            m=mesh(av,ratio); k=m['mat']<4
            if s.fem and not kid: c=headtri(av)['c']; q=m['v'][m['tri']].mean(1); k=k&~((m['mat']==1)&(q[:,2]<c[2]-.135)&(q[:,1]<c[1]+.10))
            s.tri=m['tri'][k]; s.tm=np.full(k.sum(),M[mat],np.int32); s.uv=None; s.src=None
        kk=(H_,B[0]=='c',hat,s.fem and not kid,s.lod,seed if s.fem else seed%4,tilt,stache if s.lod<2 else None)
        if kk not in _hw: _hw[kk]=headwear(av,hat,hair=s.fem and not kid,lod=s.lod,seed=kk[5],tilt=tilt,stache=kk[7])
        S=skel(av); s.hw=_hw[kk]; s.ho=S['P'][S['ix']['Bip01 Head']]; s.top=top or TOP.get(B); s.kid=kid; s.sash=sash; s.nw=None
        if B in ('fa11','bf4') and s.lod<2:
            if ('nw',H_) not in _hw: _hw[('nw',H_)]=wear.collar(av)
            s.nw=_hw[('nw',H_)]; s.no=S['P'][S['ix']['Bip01 Neck']]
        p=Pose(av,clip_,f0); s.base=p.pos('Pelvis')*[1,0,1]
    def pose(s,i):
        p=Pose(s.av,s.clip,s.f0+i/FPS*30*s.rate); p.move(-s.base)
        if s.edit: s.edit(p,i)
        return p
    def where(s,i): p=s.pose(i).pos('Pelvis')*[1,0,1]*s.scale; return p@rotY(s.yaw).T+s.pos   # the place on the ground at frame i
    def at(s,i):
        p=s.pose(i); v0,n0=p.skin(s.ratio); v,n=(v0,n0) if s.src is None else (v0[s.src],n0[s.src]); mt=s.M[s.matn]; parts=[]
        if s.src is None: parts=[_part(v,n,s.tri,s.tm,s.uv)]
        else: m_,k_=bulge(v,n,s.ts[0]); parts=[_part(np.concatenate([v,m_]),np.concatenate([n,k_]),s.ts[1],s.tm,s.ts[2])]
        if s.hw is not None: h=p.i('Head'); D=p.R[h]@p.S['R'][h].T; parts.append(_part((s.hw[0]-s.ho)@D.T+p.P[h],s.hw[1]@D.T,s.hw[2],mt))
        if s.nw is not None: h=p.i('Neck'); D=p.R[h]@p.S['R'][h].T; parts.append(_part((s.nw[0]-s.no)@D.T+p.P[h],s.nw[1]@D.T,s.nw[2],mt))
        off=p.pos('Pelvis')*[1,0,1]+np.array([0,getattr(p,'y0',0.),0]); c=mesh(s.av,s.ratio)['cls']; L=s.lod; ns=dict(nr=(22,14,9)[L],na=(72,44,28)[L])
        if s.skirt: parts.append(_part(*gown(v0,off,c,seed=s.seed,**{**ns,**s.skirt,'nf':min(s.skirt.get('nf',11),(99,99,7)[L])}),mt))
        elif s.fem:
            kw=dict(top=s.top,seed=s.seed,nf=(13,12,9)[L],**ns); kw.update(dict(bot=.32,hem=(.20,.215),fold=.018) if s.kid else {}); parts.append(_part(*gown(v0,off,c,**kw),mt))
        if (s.fem and s.kid) or s.sash or 'sash' in s.over: q=ring(v0,off,c,(s.top or 1.0)+.01 if s.sash is None else s.sash,.05,.010,(40,28,18)[L]); parts+= [_part(*q,mt)] if q else []
        if 'shawl' in s.over: parts.append(_part(*wear.shawl(v0,c,p,'L' if s.seed%2==0 else 'R',seed=s.seed,na=(11,9,6)[L]),mt))
        if 'cloak' in s.over: parts.append(_part(*wear.cloak(v0,c,off,seed=s.seed,nr=(24,18,13)[L],na=(56,40,24)[L],p=p),mt))
        if s.props: parts+=[_part(*q) if len(q)==5 else _part(q[0],q[1],q[2],mt) for q in s.props(p,i)]
        Ry=rotY(s.yaw); V=[];N=[];T=[];K=[];U=[];o=0
        for a in parts: V.append(a[0]*s.scale@Ry.T+s.pos); N.append(a[1]@Ry.T); T.append(a[2]+o); K.append(a[3]); U.append(a[4] if a[4] is not None else np.zeros((len(a[0]),2),np.float32)); o+=len(a[0])
        return [np.concatenate(z).astype(t) for z,t in ((V,np.float32),(N,np.float32),(U,np.float32),(T,np.int32),(K,np.int32))]
# ---------------------------------------------------------------- hands and bends (use them inside edit(p,i))
FN=[f'Finger{i}{j}' for i in range(5) for j in ('','1','2')]
def grip(p,side='R',f=300,name='m_hold_bag_idle',curl=0.):   # fingers closed as in the capture of somebody holding a bag
    o=Pose(p.av,name,f); h=p.i(side+' Hand'); D=p.R[h]@o.R[o.i(side+' Hand')].T
    for b in FN: i=p.i(f'{side} {b}'); p.R[i]=D@o.R[i]
    if curl:
        ax=p.R[h]@np.array([0,0,1.])
        for b in FN[3:]: i=p.i(f'{side} {b}'); p.R[i]=axis(ax,curl*(1+.6*(len(b)>7)))@p.R[i]
    p.refk(f'{side} Hand'); return p
def gripc(p,side='R'): return np.mean([p.pos(f'{side} Finger{k}1') for k in (1,2,3)],0)
def aimhand(p,side,d,palm):   # point the hand along d with the palm facing `palm`
    h=p.pos(f'{side} Hand'); d0=p.pos(f'{side} Finger2')-h; a=p.pos(f'{side} Finger1')-h; b=p.pos(f'{side} Finger4')-h; n0=np.cross(a,b)*(1 if side=='R' else -1)
    def fr(x,n): x=np.asarray(x,float); x=x/np.linalg.norm(x); n=np.asarray(n,float); n=n-x*(n@x); n/=np.linalg.norm(n); return np.stack([x,n,np.cross(x,n)],1)
    p.turn(f'{side} Hand',fr(d,palm)@fr(d0,n0).T); return p
def fingers(p,side,name,f):
    o=Pose(p.av,name,f); h=p.i(side+' Hand'); D=p.R[h]@o.R[o.i(side+' Hand')].T
    for b in FN: i=p.i(f'{side} {b}'); p.R[i]=D@o.R[i]
    p.refk(f'{side} Hand'); return p
def bend(p,a,bones=('Spine','Spine1','Spine2')):   # forward bow, spread over the back
    for b in bones: p.turn(b,axis((1,0,0),a/len(bones)))
    return p
def nod(p,a): p.turn('Neck',axis((1,0,0),a*.45)); p.turn('Head',axis((1,0,0),a*.55)); return p
def look(p,yaw,pitch=0.): p.turn('Spine2',rotY(yaw*.12)); p.turn('Neck',rotY(yaw*.38)); p.turn('Head',rotY(yaw*.50)@axis((1,0,0),pitch)); return p
def reach(p,side,target,pole=None,hand=None,palm=(0,-1,0)):   # the wrist goes to a place given in the figure's own space (metres, it faces +z)
    s=p.pos(f'{side} UpperArm'); sx=-1. if side=='R' else 1.; p.ik(side,np.asarray(target,float),s+np.array([sx*.4,-.35,-.25]) if pole is None else pole)
    if hand is not None: aimhand(p,side,hand,palm)
    return p
def legik(p,side,target):
    U,F,H=[p.i(f'{side} {b}') for b in ('Thigh','Calf','Foot')]; o,e,h=p.P[U].copy(),p.P[F].copy(),p.P[H].copy(); t=np.asarray(target,float); a=np.linalg.norm(e-o); b=np.linalg.norm(h-e); d=t-o; L=min(np.linalg.norm(d),(a+b)*.998); d/=np.linalg.norm(d); t=o+d*L; ca=(a*a+L*L-b*b)/(2*a*L)
    po=e-o+np.array([0,0,.25]); po=po-d*(po@d); po/=np.linalg.norm(po)+1e-9; e2=o+d*(a*ca)+po*(a*np.sqrt(max(0,1-ca*ca))); R0=p.R[H].copy(); p.turn(f'{side} Thigh',_between(e-o,e2-o)); p.turn(f'{side} Calf',_between(p.P[H]-p.P[F],t-p.P[F])); p.turn(f'{side} Foot',R0@p.R[H].T); return p
from rigs import _between
def carry(case,side='R',lean=.05,swing=.05,arm=.30,out=.115,drop=.05,f=300):   # edit + props: a heavy case pulls the arm down and the body leans the other way
    sx=-1. if side=='R' else 1.; st={}
    def edit(p,i):
        p.turn('Spine',axis((0,0,1),lean*.45*sx)); p.turn('Spine1',axis((0,0,1),lean*.35*sx)); p.turn('Neck',axis((0,0,1),-lean*.5*sx)); p.turn(f'{side} Clavicle',axis((0,0,1),-drop*sx)); o=p.pos(f'{side} UpperArm'); w=p.pos(f'{side} Hand'); L=np.linalg.norm(p.pos(f'{side} Forearm')-o)+np.linalg.norm(w-p.pos(f'{side} Forearm')); z=(w[2]-o[2])*arm; st['z']=z; p.ik(side,o+np.array([sx*out,-np.sqrt(max(.01,(L*.992)**2-out**2-z*z)),z+.012]),o+np.array([sx*.25,-.3,-.6])); grip(p,side,f)
    def props(p,i): a=np.clip(-st.get('z',0)*swing*20,-.12,.12); r=axis((1,0,0),a); c=gripc(p,side)+np.array([0,.012,0]); return [(case[0]@r.T+c,case[1]@r.T,case[3],case[4],None)]
    return edit,props
def inhand(geo,side='R',tilt=(0,0),f=300):   # edit + props: a stick, sunshade or bag; geo = (v,n,t) with the grip at the origin
    def edit(p,i): grip(p,side,f)
    def props(p,i): R=axis((1,0,0),tilt[0])@axis((0,0,1),tilt[1]); return [(geo[0]@R.T+gripc(p,side),geo[1]@R.T,geo[2])]
    return edit,props
def hold(q,side='R',tilt=(0,0),f=300):   # edit + props: any finished arrays (from Geo.pack()) in the hand, the grip at the origin
    def edit(p,i): grip(p,side,f)
    def props(p,i): R=axis((1,0,0),tilt[0])@axis((0,0,1),tilt[1]); return [(q[0]@R.T+gripc(p,side),q[1]@R.T,q[3],q[4],None)]
    return edit,props
def both(*E):   # several edits, or several props, as one
    E=[e for e in E if e]; return lambda p,i: [e(p,i) for e in E]
# ---------------------------------------------------------------- moments of the captures that stand well: (movement, first frame, last start)
POSE=dict(
 stand=dict(m=[('m_gestic_listen_relaxed_01',440,610),('m_idle_waiting_01',430,600),('m_gestic_thoughtful_01',90,300),('m_idle_neutral_07',240,300),('m_idle_look_around_02',36,70),('m_idle_waiting_02',800,850),('m_gestic_listen_neutral_02',100,240),('m_idle_look_around_03',20,110),('m_gestic_listen_relaxed_01',150,330)],
            f=[('f_gestic_listen_relaxed_01',470,500),('f_idle_waiting_01',600,640),('f_gestic_thoughtful_01',60,180),('f_gestic_listen_neutral_02',190,330),('f_idle_look_around_01',40,90),('f_idle_neutral_05',290,440)]),
 calm=dict(m=[('m_idle_breathe_02',30,60)],f=[('f_idle_breathe_01',20,60)]),
 talk=dict(m=[('m_gestic_talk_neutral_02',560,600),('m_gestic_talk_relaxed_01',530,690),('m_gestic_talk_relaxed_01',160,200),('m_gestic_presentation_right_01',300,340),('m_gestic_talk_neutral_02',230,262)],f=[('f_gestic_talk_neutral_02',240,370),('f_gestic_talk_relaxed_01',140,170),('f_gestic_listen_relaxed_01',150,290)]),
 angry=dict(m=[('m_gestic_talk_angry_01',40,200),('m_gestic_talk_excited_01',40,200)],f=[('f_gestic_talk_neutral_02',240,370)]),
 speech=dict(m=[('m_moderate_01',40,220),('m_gestic_talk_self_assured_01',40,220),('m_gestic_presentation_right_01',300,340)],f=[('f_gestic_talk_neutral_02',240,370)]),
 sad=dict(m=[('m_gestic_listen_sad_01',40,240),('m_gestic_talk_sad_01',40,200)],f=[('f_gestic_listen_sad_01',40,220),('f_gestic_talk_sad_01',40,200)]),
 wave=dict(m=[('m_wave_01',18,46),('m_wave_01',26,50),('m_wave_02',30,120),('m_wave_02',96,130)],f=[('f_wave_01',42,72),('f_wave_02',40,120),('f_wave_02',150,175)]),
 cheer=dict(m=[('m_cheer_01',10,80),('m_cheer_02',10,80),('m_claphands_01',20,80)],f=[('f_wave_02',40,120)]),
 nervous=dict(m=[('m_idle_nervous_01',30,200)],f=[('f_idle_nervous_01',30,200)]),
 sit=dict(m=[('m_sit_chair_idle_neutral_01',20,200),('m_sit_table_breathe_01',20,200),('m_sit_table_idle_neutral_02',20,130),('m_sit_chair_idle_relaxed_01',20,200)],f=[('f_sit_chair_idle_neutral_01',20,200),('f_sit_chair_idle_relaxed_01',20,200)]),
 desk=dict(m=[('m_sit_table_idle_neutral_02',20,130),('m_sit_table_breathe_01',20,200)],f=[('m_sit_table_idle_neutral_02',20,130),('m_sit_table_breathe_01',20,200)]),   # hands on a table
 sit_think=dict(m=[('m_sit_table_gestic_thoughtful',40,120),('m_sit_chair_gestic_thoughtful',40,120)],f=[('f_sit_chair_idle_neutral_01',20,200)]),
 crouch=dict(m=[('m_crouch_idle',20,120),('m_crouch_gestic',30,120)],f=[('f_crouch_idle',20,120)]),
 walk=dict(m=[('m_walk_neutral',0,32),('m_walk_slow_01',0,40),('m_walk_stroll_01',0,40)],f=[('f_walk_slow_02',0,40),('f_walk_slow_01',0,40)]),
 hurry=dict(m=[('m_walk_fast_01',0,26)],f=[('f_walk_fast_01',0,26)]),
 run=dict(m=[('m_run_neutral',0,20),('m_run_slow_01',0,24)],f=[('f_run_slow_01',0,20)]),
 hurt=dict(m=[('f_walk_injured',0,40)],f=[('f_walk_injured',0,40)]),
 phone=dict(m=[('m_cell_phone_talk_01',40,240)],f=[('f_cell_phone_talk_01',40,240)]),
 write=dict(m=[('m_documents_note',100,200)],f=[('m_documents_note',100,200)]),
 read=dict(m=[('m_documents_check',40,200),('m_newspaper_arm_idle',40,200)],f=[('m_documents_check',40,200)]),
 work=dict(m=[('m_work_table',60,200),('m_work_mid',40,200)],f=[('m_work_table',60,200)]))
RATE=dict(walk=(.20,.28),hurry=(.24,.30),run=(.26,.32),hurt=(.20,.26))
# ---------------------------------------------------------------- who they are: figures and clothes by role; [m]en and [f] women
W1912=['picture','cartwheel','straw','toque']
ROLES=dict(
 khamiis=dict(sex='m',av=['ma15','ma15','ma15+ma18','ma15+ma12'],hat=['','','kufi','kufi'],over=[(),('shawl',)]),                       # Somali / Muslim man: long shirt, cap
 robe=dict(sex='m',av=['ma15','ma15+ma12','ma15+bm1','ma15+ma14'],hat=['turban','turban','kufi','turban'],skirt='robe',over=[(),('shawl',),('sash',),('cloak','sash')],stache=[None,None,'chevron']),   # old times: ankle-long robe, turban
 thobe=dict(sex='m',av=['ma21','ma19'],hat=['']),
 macawiis=dict(sex='m',av=['ma14+ma12','ma08+ma15','ma14+ma15','ma08+ma12','ma14+ma18'],hat=['','','','kufi'],skirt='sarong',over=[('shawl',),(),('shawl',)]),
 king=dict(sex='m',av=['ma15'],hat=['turban'],skirt='robe',over=[('cloak','sash')]),
 monarch=dict(sex='m',av=['mm3+bm3','mm3+ma14'],hat=['crown'],over=[('cloak',)],stache=['chevron','brush']),
 jilbab=dict(sex='f',av=['fa10'],hat=['']),
 hijab=dict(sex='f',av=['fa6','fa2+fa6','bf3+fa6'],hat=[''],skirt='long'),
 girl=dict(sex='f',av=['cf2'],hat=[''],skirt=dict(top=.80,bot=.06,hem=(.165,.19),fold=.014,nf=9),scale=(.78,.98)),
 boy=dict(sex='m',av=['cm2','cm1'],hat=['','kufi'],scale=(.78,.98)),
 suit=dict(sex='m',av=['bm1','bm3','bm5','bm2','bm4'],hat=['']),
 modern=dict(sex='m',av=['ma08','ma14','ma12','ma08+ma12','ma14+ma18','ma12+bm5'],hat=['']),
 worker=dict(sex='m',av=['ma14+ma12','ma08','ma14'],hat=['cap','','cap']),
 soldier=dict(sex='m',av=['sm02','sm02+ma12','sm02+ma08'],hat=['','','helmet']),
 soldier_old=dict(sex='m',av=['sm02+bm1','sm02+ma14','sm02+bm5'],hat=['helmet','brodie','helmet'],stache=[None,'brush','chevron']),
 officer=dict(sex='m',av=['pm1','pm1+bm1'],pair=True,hat=['','peaked'],stache=[None,'chevron']),
 police=dict(sex='m',av=['po1'],hat=['']),
 man1912=dict(sex='m',av=['mm3+bm1','mm3+bm3','bm3','bm5','bm4','mm3+bm5','bm1','mm3+bm4','bm4+bm1','mm3+bm3'],hat=['bowler','top','bowler','cap','cap','homburg','bowler','bowler','cap','homburg'],pair=True,stache=[None,'chevron','handlebar','brush']),
 woman1912=dict(sex='f',av=['bf3+fa2','fa11+bf4','fa2+fa11','bf3+bf4','bf4+fa2'],hat=W1912),
 cowboy=dict(sex='m',av=['ma08+bm1','ma14','ma08+bm5'],hat=['cowboy'],stache=[None,'handlebar','chevron']))
def cast(M,X,role,pose='stand',at=(0,0,0),yaw=0.,color=None,seed=0,ratio=1.,rate=None,**k):
    """one person by role and pose, e.g. cast(M,X,'khamiis','talk',(1,0,2),yaw=1.2,color='hos'); anything of Per can be given by name"""
    r=np.random.default_rng(seed*7919+13); R=ROLES[role]; j=int(r.integers(len(R['av']))); av=k.pop('av',R['av'][j]); hat_=k.pop('hat',R['hat'][j%len(R['hat'])] if R.get('pair') else R['hat'][int(r.integers(len(R['hat'])))]) or None
    L=POSE[pose][R['sex']]; c,a,b=L[int(r.integers(len(L)))]; f0=k.pop('f0',r.uniform(a,b)); c=k.pop('clip',c); lo,hi=RATE.get(pose,(.16,.28)); o=dict(hat=hat_,seed=int(r.integers(6)),scale=k.pop('scale',r.uniform(*R.get('scale',(.95,1.01)))))
    if R.get('skirt') and pose!='crouch': o['skirt']=R['skirt']
    if R.get('over') and pose!='crouch': o['over']=R['over'][int(r.integers(len(R['over'])))]
    if R.get('stache'): o['stache']=R['stache'][int(r.integers(len(R['stache'])))]
    o.update(k); mat=color or ('woman' if R['sex']=='f' else 'man' if r.random()<.72 else 'man2'); return Per(M,X,av,c,f0,mat,at,yaw,r.uniform(lo,hi) if rate is None else rate,ratio=ratio,**o)
def spread(rng,n,area,gap=.8,keep=()):   # n places inside area (x0,x1,z0,z1) or a function (rng)->(x,z), never nearer than gap; keep: places (x,z,radius) that stay free
    P=[]; f=area if callable(area) else (lambda r: (r.uniform(area[0],area[1]),r.uniform(area[2],area[3])))
    for _ in range(n*60):
        if len(P)>=n: break
        x,z=f(rng)
        if all((x-a)**2+(z-b)**2>gap*gap for a,b in P) and all((x-a)**2+(z-b)**2>r*r for a,b,r in keep): P.append((x,z))
    return P
def crowd(M,X,n,area,roles=(('khamiis',.5),('macawiis',.2),('jilbab',.3)),poses=(('stand',.7),('talk',.3)),face=None,eye=None,seed=1,gap=.8,keep=(),y=0.,near=9.,mid=22.,wild=.5):
    """a crowd: roles and poses with their shares; face: a point (x,z) everybody looks at, a yaw, or None (small groups turned to each other); eye: the camera, so that far people get simple skins"""
    rng=np.random.default_rng(seed); o=[]; P=spread(rng,n,area,gap,keep); rw=np.array([w for _,w in roles],float); pw=np.array([w for _,w in poses],float); C=[P[int(rng.integers(len(P)))] for _ in range(max(1,n//4))] if P else []
    for k,(x,z) in enumerate(P):
        d=9e9 if eye is None else float(np.hypot(x-eye[0],z-eye[2])); ra=1. if d<near else .5 if d<mid else .25; ra=ra if eye is not None else .5; ro=roles[rng.choice(len(roles),p=rw/rw.sum())][0]; ps=poses[rng.choice(len(poses),p=pw/pw.sum())][0]
        if face is None: c=min(C,key=lambda q:(q[0]-x)**2+(q[1]-z)**2 if (q[0]-x)**2+(q[1]-z)**2>.01 else 9e9); yw=np.arctan2(c[0]-x,c[1]-z)
        elif np.isscalar(face): yw=face
        else: yw=np.arctan2(face[0]-x,face[1]-z)
        q=cast(M,X,ro,ps,(x,y(x,z) if callable(y) else y,z),yw+rng.uniform(-wild,wild),seed=seed*1000+k,ratio=ra); q.far=d>mid; o.append(q)
    return o
def suitcase(M,w=.60,h=.40,d=.17,mat='leather'):
    g=Geo(M); y0=-.075-h; g.box(d,h,w,mat,0,y0+h/2,0)
    for z in (-.30*w,.30*w): g.box(d+.014,h+.014,.036,'leather2',0,y0+h/2,z)
    for sy in (0,1):
        for sz in (-1,1): g.box(d+.012,.055,.055,'leather2',0,y0+(h-.045)*sy+.0225,sz*(w/2-.024))
    g.box(d+.004,.008,w+.004,'leather2',0,y0+h*.70,0); [g.box(.02,.045,.035,'brass',d/2+.004,y0+h*.72,z) for z in (-.18,.18)]; g.tube([(0,y0+h,-.075),(0,-.035,-.070),(0,-.008,-.045),(0,-.004,0),(0,-.008,.045),(0,-.035,.070),(0,y0+h,.075)],[.010,.011,.013,.014,.013,.011,.010],'leather2',8); return g.pack()
def paperinhand(M,w=.21,h=.29,mat='blank'):   # a sheet held in front, for 'read'
    g=Geo(M); u=np.linspace(-1,1,7); X=np.array([[(x*w/2,y*h/2+h*.36,.018*x*x+.022) for x in u] for y in np.linspace(-1,1,5)]); g.grid(X,mat); return g.pack()
def held_lantern(M,k=1.15,on=True):   # a lantern that hangs from the hand
    from sets import lantern
    g=Geo(M); lantern(g,0,-.33*k,0,k,'lampw' if on else 'headl'); return g.pack()
def held_book(M,mat='cl1',w=.17,h=.24,t=.035): g=Geo(M); g.box(t,h,w,mat,0,-.02,.03); g.box(t*.8,h-.012,w-.01,'blank',0,-.02,.038); return g.pack()
def held_staff(M,L=1.55,mat='beam'): g=Geo(M); g.tube([(0,.42,0),(0,0,0),(0,.42-L,0)],[.016,.018,.014],mat,8); return g.pack()
