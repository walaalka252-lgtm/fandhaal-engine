"""3D Paper Animation: the paper world. Models, movements, camera, light. Every scene of film.py is built with the words of this file (references/words.md)."""
import bpy, bmesh, math, random, sys, os, time, json
import numpy as np
from mathutils import Vector, Matrix, Euler, noise as N
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter1d
from . import art
from .common import *
art.base()
TX = TEX + '/'; FT = font_path('anton'); UP = (math.pi / 2, 0, 0)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; C = S.collection
MC = {}; FC = {}; WAV = []; SMK = []; TOWN = []; rnd = random.Random(4)
def mat(name,tex=None,mode='UV',scale=1.0,col=None,rough=.88,tint=(1,1,1),bump=.15,ao=True,trans=0):
    k=(name,tex,mode,scale,tint)
    if k in MC: return MC[k]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    try: b.inputs['Specular IOR Level'].default_value=.18
    except Exception: pass
    if tex:
        i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(TX+tex+'.png',check_existing=True)
        tc=nt.nodes.new('ShaderNodeTexCoord')
        if mode=='BOX':
            i.projection='BOX'; i.projection_blend=.1; mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3
            at1=nt.nodes.new('ShaderNodeAttribute'); at1.attribute_name='lo'; nt.links.new(at1.outputs['Vector'],mp.inputs[0]); nt.links.new(mp.outputs[0],i.inputs[0])
        else: nt.links.new(tc.outputs['UV'],i.inputs[0])
        out=i.outputs[0]
    else:
        r=nt.nodes.new('ShaderNodeRGB'); r.outputs[0].default_value=(*col,1); out=r.outputs[0]
    def mul(a,fac,c):
        x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=fac
        nt.links.new(a,x.inputs[6]); 
        if isinstance(c,tuple): x.inputs[7].default_value=(*c,1)
        else: nt.links.new(c,x.inputs[7])
        return x.outputs[2]
    if tint!=(1,1,1): out=mul(out,1,tint)
    if ao:   # ink settles in the corners, like engraved print
        a=nt.nodes.new('ShaderNodeAmbientOcclusion'); a.samples=3; a.inputs['Distance'].default_value=.16
        cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.25; cr.color_ramp.elements[0].color=(.10,.065,.04,1); cr.color_ramp.elements[1].position=.92; cr.color_ramp.elements[1].color=(1,1,1,1)
        nt.links.new(a.outputs['AO'],cr.inputs[0]); out=mul(out,.85,cr.outputs[0])
    nt.links.new(out,b.inputs['Base Color'])
    if bump:
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=55; n.inputs['Detail'].default_value=3
        t2=nt.nodes.new('ShaderNodeTexCoord'); at2=nt.nodes.new('ShaderNodeAttribute'); at2.attribute_name='lo'; nt.links.new(at2.outputs['Vector'],n.inputs['Vector'])
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02
        nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    MC[k]=m; return m

KR=mat('kraft','kraft','BOX',.7); CR=mat('cream','cream','BOX',.7); GR=mat('grey','grey','BOX',.8); RD=mat('red','red','BOX',.6); PL=mat('planks','planks','BOX',.55); PLD=mat('planksD','planks','BOX',.8,tint=(.42,.36,.31)); PLL=mat('planksL','planksL','BOX',1.0)
FG=mat('fig','fig','BOX',1.3); FG2=mat('fig2','fig','BOX',1.3,tint=(1.5,1.4,1.25)); ST=mat('stone','stone','BOX',.75,tint=(.82,.72,.58)); SAIL=mat('sail','sail'); BLK=mat('blk','ink','BOX',.7,ao=False); STR=mat('string',col=(.26,.018,.012),ao=False,bump=0); ROPE=mat('rope',col=(.12,.08,.05),ao=False,bump=0); PIN=mat('pin',col=(.40,.012,.010),rough=.28,ao=False,bump=0); WH=mat('white','cream','BOX',.7,tint=(.93,.86,.74)); TEAL=mat('teal','teal','BOX',.5); FOAM=mat('foam','foam','BOX',.5); BLU=mat('blu','grey','BOX',.4,tint=(.95,1.12,1.18))
def obj(name,me,mats,par=None,loc=(0,0,0),rot=(0,0,0),sc=1):
    o=bpy.data.objects.new(name,me); C.objects.link(o)
    for m in (mats if isinstance(mats,(list,tuple)) else [mats]): me.materials.append(m)
    o.location=loc; o.rotation_euler=rot; o.scale=(sc,)*3 if not isinstance(sc,tuple) else sc
    if par: o.parent=par
    return o
def empty(name,loc=(0,0,0),rot=(0,0,0),par=None,sc=1):
    o=bpy.data.objects.new(name,None); C.objects.link(o); o.location=loc; o.rotation_euler=rot; o.scale=(sc,)*3; o.parent=par; return o
def meshof(v,f,uv=None,name='m'):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v],[],f); 
    if uv is not None:
        l=me.uv_layers.new(); 
        for p in me.polygons:
            for li,vi in zip(p.loop_indices,p.vertices): l.data[li].uv=uv[vi]
    me.update(); return me
def bevel(o,w=.012,seg=1,edge=None):
    m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'
    if edge: o.data.materials.append(edge); m.material=len(o.data.materials)-1
def smooth(o,ang=40):
    for p in o.data.polygons: p.use_smooth=True
    return o
def box(sx,sy,sz,m,par=None,loc=(0,0,0),rot=(0,0,0),bv=.012,edge=WH):
    x,y=sx/2,sy/2; v=[(-x,-y,0),(x,-y,0),(x,y,0),(-x,y,0),(-x,-y,sz),(x,-y,sz),(x,y,sz),(-x,y,sz)]
    f=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]
    me=meshof(v,f); l=me.uv_layers.new(); 
    for p in me.polygons:
        q=[(0,0),(1,0),(1,1),(0,1)]
        for li,u in zip(p.loop_indices,q): l.data[li].uv=u
    o=obj('box',me,m,par,loc,rot); 
    if bv: bevel(o,bv,1,edge)
    return o
def lathe(prof,m,par=None,loc=(0,0,0),rot=(0,0,0),n=24,sm=True):
    v=[];f=[]
    for r,z in prof:
        for i in range(n): a=2*math.pi*i/n; v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    f.append(tuple(range(n))[::-1]); f.append(tuple((len(prof)-1)*n+i for i in range(n)))
    o=obj('lathe',meshof(v,f),m,par,loc,rot)
    if sm:
        for p in o.data.polygons[:-2]: p.use_smooth=True
        try: o.data.set_sharp_from_angle(angle=math.radians(38))
        except Exception: pass
    return o
def wire(pts,r,m,par=None,smoothc=False):
    cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=2; cu.use_fill_caps=True
    if smoothc: s=cu.splines.new('NURBS'); s.use_endpoint_u=True; s.order_u=4
    else: s=cu.splines.new('POLY')
    s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new('wire',cu); C.objects.link(o); cu.materials.append(m); o.parent=par; return o
def poly(pts,t,m,par=None,loc=(0,0,0),rot=(0,0,0),edge=None,bv=.006,uvbox=None):
    """flat cut-out in the XZ plane with real thickness"""
    bm=bmesh.new(); vs=[bm.verts.new((x,0,z)) for x,z in pts]; f=bm.faces.new(vs); f.normal_update(); bmesh.ops.triangulate(bm,faces=[f],ngon_method="EAR_CLIP"); me=bpy.data.meshes.new('poly'); bm.to_mesh(me); bm.free()
    xs=[p[0] for p in pts]; zs=[p[1] for p in pts]; a,b,c,d=min(xs),max(xs),min(zs),max(zs); l=me.uv_layers.new()
    for lp in me.loops:
        co=me.vertices[lp.vertex_index].co; l.data[lp.index].uv=((co.x-a)/(b-a),(co.z-c)/(d-c))
    o=obj('poly',me,m,par,loc,rot); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=t; s.offset=0
    if edge: me.materials.append(edge); s.material_offset_rim=1
    return o
def torn(w,h,m,seed=0,nu=None,nv=None,jag=.05,crump=.03,curl=0.0,t=.012,edge=WH,par=None,loc=(0,0,0),rot=(0,0,0),edges='tblr',hill=0,freq=1.0):
    """a sheet of paper lying in XY, torn edges, creases, curl; rot it upright when needed"""
    nu=nu or max(8,min(260,int(w/.05))); nv=nv or max(6,min(200,int(h/.05))); r=np.random.default_rng(seed)
    def ed(n,L):
        x=np.linspace(0,L,n); q=np.array([N.fractal((float(a)*2.2+seed*7.3,seed*1.7,0),1.0,2.0,6) for a in x]); q+=r.standard_normal(n)*.12; return q*jag
    T,B,Lf,Rt=ed(nu,w),ed(nu,w)*1.0,ed(nv,h),ed(nv,h)
    H=np.zeros(nu)
    if hill: H=np.array([hill*(N.fractal((float(a)*.45+seed*3.1,1.5,seed),1.0,2.0,3)) for a in np.linspace(0,w,nu)])
    v=[];uv=[];f=[]
    for j in range(nv):
        q=j/(nv-1)
        for i in range(nu):
            p=i/(nu-1); x=-w/2+p*w; y=-h/2+q*h
            if 't' in edges: y+=(T[i]+H[i])*q**(1 if hill else 8)
            if 'b' in edges: y+=B[i]*(1-q)**8
            if 'l' in edges: x+=Lf[j]*(1-p)**12
            if 'r' in edges: x+=Rt[j]*p**12
            z=crump*N.fractal((x*1.3*freq+seed,y*1.3*freq,seed*.7),1.0,2.0,4)
            if curl: z+=curl*(max(0,abs(p-.5)*2-.55)/.45)**2+curl*.8*(max(0,abs(q-.5)*2-.6)/.4)**2
            v.append((x,y,z)); uv.append((p,(y+h/2)/h if not hill else min(1,(y+h/2)/h)))
    for j in range(nv-1):
        for i in range(nu-1): a=j*nu+i; f.append((a,a+1,a+nu+1,a+nu))
    o=obj('torn',meshof(v,f,uv),m,par,loc,rot); smooth(o); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=t; s.offset=-1
    o.data.materials.append(edge); s.material_offset_rim=1
    return o
def cloud(x,y,z,s,m,seed):
    r=random.Random(seed); n=5; pts=[]
    from math import pi
    cs=[(-1.6+i*.8,.42+.42*math.sin((i+.5)/n*pi)+r.uniform(-.08,.08),.55) for i in range(n)]
    for a in np.linspace(pi,0,90):
        dx,dz=math.cos(a),math.sin(a); best=.1
        for cx,cz,rr in cs:
            bq=dx*cx+dz*cz; dsc=bq*bq-(cx*cx+cz*cz-rr*rr)
            if dsc>0: best=max(best,bq+math.sqrt(dsc))
        pts.append((dx*best*s,dz*best*s))
    return poly(pts,.04,m,loc=(x,y,z),edge=WH)
def wave(x,y,w,m,seed):
    r=random.Random(seed); n=max(3,int(w/.34)); top=[]
    for i in range(n):
        a=w*i/n-w/2; q=w/n; hh=r.uniform(.07,.15)
        for u in np.linspace(0,1,7)[:-1]: top.append((a+q*u,.02+hh*(u**1.8 if u<.7 else .53*(1-(u-.7)/.3)**.6)))
    pts=[(-w/2,-.08)]+top+[(w/2,.02),(w/2,-.08)]
    o=poly(pts,.018,m,loc=(x,y,.03),rot=(-.25,0,0),edge=WH); WAV.append((o,x,seed)); return o
def hull(L,B,H,m,par,rake=.28,uvm=True,st=34,rows=10,sheer=.35,full=2.4):
    v=[];uv=[];f=[]
    for i in range(st):
        s=i/(st-1); u=2*s-1; b=B*(1-abs(u)**full)**.75; top=H*(1+sheer*abs(u)**2.2*(1.25 if u>0 else .9))
        for sd in (-1,1):
            for j in range(rows):
                q=j/(rows-1); wd=b*(q**.42)*(.86+.14*q); x=u*L/2*(1-rake*(1-q)*abs(u)**3); v.append((x,sd*max(wd,.004),q*top)); uv.append((s,q))
    for i in range(st-1):
        for sd in (0,1):
            for j in range(rows-1):
                a=(i*2+sd)*rows+j; b2=((i+1)*2+sd)*rows+j; q=(a,b2,b2+1,a+1); f.append(q if sd==0 else q[::-1])
    # deck
    dk=len(v)
    for i in range(st):
        s=i/(st-1);u=2*s-1;b=B*(1-abs(u)**full)**.75*.97; top=H*(1+sheer*abs(u)**2.2*(1.25 if u>0 else .9))-.10*H/.55
        v+= [(u*L/2*.985,-b,top),(u*L/2*.985,b,top)]; uv+=[(s,0),(s,1)]
    nf=len(f)
    for i in range(st-1): a=dk+2*i; f.append((a,a+2,a+3,a+1))
    o=obj('hull',meshof(v,f,uv),[m,PLL],par); smooth(o)
    for p in o.data.polygons[nf:]: p.material_index=1; p.use_smooth=False
    def rail(q): 
        out=[]
        for sd in (-1,1):
            out.append([(( 2*i/(st-1)-1)*L/2, sd*B*(1-abs(2*i/(st-1)-1)**full)**.75, H*(1+sheer*abs(2*i/(st-1)-1)**2.2*(1.25 if i*2>st-1 else .9))+q) for i in range(st)])
        return out
    return o,rail
def dhow(x,y,rz,s,seed):
    e=empty('dhow',(x,y,.02),(0,0,rz),sc=s); h,rail=hull(1.15,.17,.2,PLD if seed%3==0 else PL,e,sheer=.55,full=2.0,st=22,rows=7)
    for q in rail(0): wire(q,.011,WH,e)
    wire([(.02,0,.1),(.08,0,1.0)],.014,PLD,e)
    a=Vector((.62,0,.30)); b=Vector((-.42,.02,1.32)); wire([a,b],.011,PLD,e)
    c=Vector((-.5,.10,.33)); v=[];uv=[];f=[];n=12
    for i in range(n+1):
        for j in range(n+1):
            p=i/n;q=j/n; e1=a.lerp(b,p); e2=a.lerp(c,p); P=e1.lerp(e2,q); P.y+=-.20*math.sin(math.pi*q)*p*1.1-.04*p; v.append(P);uv.append((p,1-q))
    for i in range(n):
        for j in range(n): k=i*(n+1)+j; f.append((k,k+1,k+n+2,k+n+1))
    sl=smooth(obj('sail',meshof(v,f,uv),SAIL,e)); so=sl.modifiers.new('s','SOLIDIFY'); so.thickness=.012
    wire([b,(-.5,0,.28)],.004,ROPE,e); wire([(.08,0,1.0),(.55,0,.28)],.004,ROPE,e)
    return e
def blob(parts,m,par,vox=.012):
    """parts: ('s',center,(rx,ry,rz)) | ('c',a,b,r1,r2); fused into one carved shape"""
    bm=bmesh.new()
    for p in parts:
        if p[0]=='s':
            g=bmesh.ops.create_uvsphere(bm,u_segments=14,v_segments=10,radius=1); M=Matrix.Translation(p[1])@Matrix.Diagonal((*p[2],1)); bmesh.ops.transform(bm,matrix=M,verts=g['verts'])
        else:
            a,b=Vector(p[1]),Vector(p[2]); d=b-a; g=bmesh.ops.create_cone(bm,cap_ends=True,segments=14,radius1=p[3],radius2=p[4],depth=d.length); M=Matrix.Translation((a+b)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); bmesh.ops.transform(bm,matrix=M,verts=g['verts'])
    me=bpy.data.meshes.new('blob'); bm.to_mesh(me); bm.free(); o=obj('blob',me,m,par); rm=o.modifiers.new('r','REMESH'); rm.mode='VOXEL'; rm.voxel_size=vox; rm.use_smooth_shade=True
    sm=o.modifiers.new('sm','SMOOTH'); sm.iterations=2; sm.factor=.5
    dg=bpy.context.evaluated_depsgraph_get(); me2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me2
    return o
def person(x,y,z,rz,s=1,kind='man',pose='stand',par=None,m=None):
    k=(kind,pose); e=empty('p',(x,y,z),(0,0,rz),par,s*1.12)
    if k not in FC:
        sk=[('s',(0,-.004,.432),(.023,.027,.032)),('c',(0,0,.36),(0,0,.42),.013,.013)]; lo=[]; up=[]; hd=[]
        if kind=='man':
            sk+=[('c',(-.024,.012,.12),(-.027,.022,.015),.013,.010),('c',(.024,-.014,.12),(.028,-.03,.015),.013,.010),('s',(-.027,.010,.010),(.012,.024,.009)),('s',(.028,-.042,.010),(.012,.024,.009))]
            lo+=[('c',(0,0,.075),(0,0,.235),.052,.040)]; up+=[('c',(0,0,.215),(0,0,.33),.043,.050),('s',(0,0,.340),(.055,.031,.026)),('c',(-.045,-.02,.345),(.04,-.028,.23),.016,.016)]
            hd+=[('s',(0,.004,.462),(.031,.034,.014)),('s',(.004,.004,.472),(.024,.026,.012))]
        else:
            lo+=[('c',(0,0,.0),(0,0,.24),.078,.044)]; up+=[('s',(0,.012,.445),(.030,.030,.032)),('c',(0,.012,.43),(0,.006,.33),.030,.062),('c',(0,.0,.34),(0,.0,.20),.062,.055)]
        for sd in (-1,1):
            sh=(sd*.053,0,.342)
            if pose=='carry': a,b=(sd*.082,-.005,.41),(sd*.062,-.005,.50)
            elif pose=='wave' and sd>0: a,b=(.098,-.01,.40),(.090,-.015,.50)
            elif pose=='staff' and sd>0: a,b=(.075,-.02,.27),(.092,-.065,.31)
            else: a,b=(sd*.070,.006,.265),(sd*.062,-.028,.195)
            up.append(('c',sh,a,.018,.015)); sk+=[('c',a,b,.012,.009),('s',b,(.012,.012,.014))]
        if pose=='carry': lo.append(('s',(0,0,.525),(.10,.055,.042)))
        if pose=='staff': sk.append(('c',(.094,-.068,0),(.094,-.068,.47),.006,.006))
        FC[k]=[]
        for q,pp in enumerate((sk,lo,up,hd)):
            if pp: o=blob(pp,FG,None,.006); FC[k].append((q,o.data)); bpy.data.objects.remove(o)
    c1=rnd.choice(CLO); c2=rnd.choice([c for c in CLO if c is not c1])
    for q,me in FC[k]:
        o=bpy.data.objects.new('per',me); C.objects.link(o); o.parent=e; o.material_slots[0].link='OBJECT'; o.material_slots[0].material=(SKIN,c1,c2 if kind=='man' else c1,CLO[0])[q]
    return e
def camel(x,y,rz,s,load=True):
    e=empty('camel',(x,y,.06),(0,0,rz),None,s)
    if 'camel' not in FC:
        P=[('s',(0,0,.50),(.25,.115,.13)),('s',(-.02,0,.63),(.13,.075,.12)),('c',(.20,0,.50),(.36,0,.50),.075,.052),('c',(.35,0,.48),(.43,0,.74),.052,.036),('s',(.475,0,.765),(.075,.034,.036)),('s',(.53,0,.75),(.03,.026,.024)),('s',(.435,.026,.80),(.011,.008,.02)),('s',(.435,-.026,.80),(.011,.008,.02)),('c',(-.24,0,.52),(-.29,0,.30),.014,.012)]
        for lx,fx in ((.17,.03),(-.18,-.02)):
            for sy,g in ((-.065,.035),(.065,-.035)):
                P+=[('c',(lx,sy,.46),(lx+g*.6,sy,.24),.048,.024),('s',(lx+g*.6,sy,.24),(.027,.027,.027)),('c',(lx+g*.6,sy,.24),(lx+g,sy,.03),.022,.018),('s',(lx+g+.01,sy,.018),(.034,.026,.018))]
        o=blob(P,FG2,None,.011); FC['camel']=o.data; bpy.data.objects.remove(o)
    o=bpy.data.objects.new('cam',FC['camel']); C.objects.link(o); o.parent=e
    if load:
        for sd in (-1,1): sack(e,(-.02,sd*.15,.40),.85)
        box(.28,.24,.03,RD,e,(-.02,0,.64),bv=.008,edge=WH)
    return e
def sack(par,loc,s=1,rz=0,m=KR):
    e=empty('sack',loc,(0,0,rz),par,s)
    if 'sack' not in FC:
        o=blob([('s',(0,0,.085),(.095,.075,.085)),('s',(0,0,.03),(.10,.08,.035)),('c',(0,0,.15),(0,0,.20),.045,.018),('c',(0,0,.20),(0,0,.24),.018,.04)],KR,None,.011); FC['sack']=o.data; bpy.data.objects.remove(o)
    o=bpy.data.objects.new('sk',FC['sack']); C.objects.link(o); o.parent=e
    wire([(.02*math.cos(a)*1.25,.02*math.sin(a)*1.25,.201) for a in np.linspace(0,6.3,14)],.005,STR,e); return e
def sheep(x,y,rz,s=1):
    e=empty('sheep',(x,y,.055),(0,0,rz),None,s)
    if 'sheepb' not in FC:
        q=random.Random(2); P=[('s',(0,0,.17),(.125,.072,.075))]+[('s',(q.uniform(-.1,.1),q.uniform(-.055,.055),.17+q.uniform(-.03,.06)),(.036,)*3) for _ in range(26)]+[('s',(-.14,0,.15),(.035,.03,.045))]
        for lx in (.075,-.075):
            for sy in (-.04,.04): P.append(('c',(lx,sy,.13),(lx,sy,0),.016,.012))
        o=blob(P,WH,None,.0095); FC['sheepb']=o.data; bpy.data.objects.remove(o)
        o=blob([('c',(.08,0,.20),(.15,0,.25),.043,.036),('s',(.18,0,.25),(.05,.028,.031)),('s',(.15,.04,.255),(.012,.026,.01)),('s',(.15,-.04,.255),(.012,.026,.01))],BLK,None,.007); FC['sheeph']=o.data; bpy.data.objects.remove(o)
    for k in ('sheepb','sheeph'): o=bpy.data.objects.new(k,FC[k]); C.objects.link(o); o.parent=e
    return e
def barrel(x,y,s=1,z=.06):
    e=empty('bar',(x,y,z),(0,0,rnd.uniform(0,3)),None,s); lathe([(.085,0),(.108,.07),(.113,.12),(.108,.17),(.085,.24)],PL,e)
    for q in (.05,.19): wire([(.1045*math.cos(a),.1045*math.sin(a),q) for a in np.linspace(0,2*math.pi,25)],.006,BLK,e)
    return e
def crate(x,y,s,rz=0,z=.06):
    e=empty('cr',(x,y,z),(0,0,rz),None,s); box(.3,.22,.2,PLL,e); 
    for sx in (-.14,.14): box(.03,.235,.21,PLD,e,(sx,0,-.003),bv=.004)
    return e
def spiral(m,par,loc,s,turn=2.1,w=.34,flip=1):
    v=[];f=[];n=80
    for i in range(n+1):
        a=i/n*turn*2*math.pi; rr=.10+.9*(i/n)**1.05; ww=w*(.22+.78*(i/n))*(1 if i<n-10 else max(.05,(n-i)/10)); dp=.28*(i/n)
        for q in (rr-ww/2,rr+ww/2): v.append((flip*q*math.cos(a),dp+.05*math.sin(a*2),q*math.sin(a)))
    for i in range(n): f.append((2*i,2*i+1,2*i+3,2*i+2))
    o=smooth(obj('spiral',meshof(v,f),m,par,loc,(0,0,0),s)); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.03; return o
def ship(x,y,rz,s,main=True):
    e=empty('ship',(x,y,-.05),(0,0,rz),None,s); hm=mat('hull','hull',tint=(.60,.50,.42))
    hu,rail=hull(4.6,.62,.92,hm,e,st=64,rows=16,sheer=.34,full=2.9,rake=.10)
    for q in rail(.0): wire(q,.026,PLD,e)
    for z in (.10,.19):
        for q in rail(z): wire(q,.007,CR,e)
    for q in rail(0):
        for p in q[2:-2:2]: wire([p,(p[0],p[1],p[2]+.19)],.006,CR,e)
    d=.86
    wb=mat('wall','planksL','BOX',1.2,tint=(.95,.92,.86))
    def house(sx,sy,sz,lx,z,win,m=wb):
        o=box(sx,sy,sz,m,e,(lx,0,z)); 
        for k in range(win):
            wx=lx-sx/2+(k+.5)*sx/win
            for sd in (-1,1):
                box(sx/win*.62,.015,sz*.40,WH,e,(wx,sd*(sy/2+.004),z+sz*.38),bv=0); box(sx/win*.44,.02,sz*.29,BLK,e,(wx,sd*(sy/2+.008),z+sz*.435),bv=0)
        for sd in (-1,1):
            for k in range(3):
                wy=(k-1)*sy*.3; box(.02,sy*.2,sz*.3,BLK,e,(lx+sd*(sx/2+.004),wy,z+sz*.42),bv=0)
        box(sx+.10,sy+.10,.035,PLD,e,(lx,0,z+sz)); return o
    house(1.7,.74,.34,-.15,d,7); house(.72,.58,.32,.35,d+.375,4); box(.9,.62,.03,WH,e,(.35,0,d+.375+.355))
    house(.6,.6,.28,-1.55,d+.1,3)
    for lx,rr,h in ((-.22,.155,1.05),(-.72,.10,.5)):
        fm=mat('funnel','grey','BOX',1.6,tint=(.75,.68,.6)); z0=d+.375
        lathe([(rr*1.12,0),(rr*1.12,.06),(rr,.07),(rr,h*.66)],fm,e,(lx,0,z0)); lathe([(rr*1.03,h*.66),(rr*1.03,h*.72)],WH,e,(lx,0,z0)); lathe([(rr*1.01,h*.72),(rr*1.01,h),(rr*.86,h),(rr*.86,h*.9)],BLK,e,(lx,0,z0))
        for a in (1,2.4,4,5.3): wire([(lx+rr*math.cos(a),rr*math.sin(a),z0+h*.6),(lx+.42*math.cos(a),.32*math.sin(a),z0+.02)],.004,ROPE,e)
    for lx,h in ((1.25,2.35),(-1.12,2.1)):
        lathe([(.036,0),(.03,h*.6),(.018,h)],PLD,e,(lx,0,d)); 
        box(.05,.95,.04,PLD,e,(lx,0,d+h*.62),bv=.006); box(.05,.62,.035,PLD,e,(lx,0,d+h*.8),bv=.006)
        lathe([(.07,0),(.12,.11),(.105,.11),(.06,.02)],PL,e,(lx,0,d+h*.68))
        for sd in (-1,1):   # shrouds with ratlines
            a0=[Vector((lx-.24+.16*k,sd*.54,d+.12)) for k in range(4)]; tp=Vector((lx,sd*.03,d+h*.62))
            for q in a0: wire([q,tp],.0055,ROPE,e)
            for k in range(1,10): wire([a0[0].lerp(tp,k/11),a0[3].lerp(tp,k/11)],.004,ROPE,e)
        wire([(lx,0,d+h),(2.25 if lx>0 else -2.2,0,1.25)],.0055,ROPE,e)
        poly([(0,0),(-.34,.03),(-.30,.10),(-.35,.18),(0,.2)],.01,RD,e,(lx,0,d+h-.22))
    wire([(1.25,0,d+2.3),(.1,0,d+1.95),(-1.12,0,d+2.05)],.0055,ROPE,e,True)
    wire([(2.2,0,1.16),(2.95,0,1.5)],.028,PLD,e); wire([(2.9,0,1.48),(1.25,0,d+1.6)],.0055,ROPE,e)
    # cargo derrick, boats, anchor
    wire([(1.2,0,d+.25),(2.0,-.3,d+1.05)],.016,PLD,e); wire([(2.0,-.3,d+1.05),(1.25,0,d+1.6)],.004,ROPE,e)
    for sd in (-1,1):
        q=empty('boat',(-.35,sd*.50,d+.44),(0,0,0),e,.42); hull(1.3,.17,.2,CR,q,st=16,rows=6,sheer=.3,full=2.2)
    an=empty('anc',(1.72,-.44,.60),(.0,0,.45),e,1); wire([(0,0,.16),(0,0,-.22)],.02,BLK,an); wire([(.15*math.sin(a),0,-.10-.13*math.cos(a)) for a in np.linspace(-1.4,1.4,12)],.021,BLK,an); wire([(-.09,0,.09),(.09,0,.09)],.014,BLK,an); wire([(.035*math.cos(a),0,.19+.035*math.sin(a)) for a in np.linspace(0,6.3,14)],.009,BLK,an); wire([(0,0,.22),(.02,.03,.42)],.010,BLK,an)
    if main:
        person(1.75,-.12,d+.06,.2,1.0,'man','wave',e); person(-1.95,.0,d+.12,-.3,1.0,'man','stand',e); person(.85,-.35,d,.1,.95,'man','staff',e); person(1.0,.2,d,.5,.95,'man','stand',e); person(.42,-.1,d+.375+.385,0,.85,'man','stand',e)
    gm=[GR,mat('grey2','grey','BOX',.8,tint=(1.35,1.32,1.28)),mat('grey3','grey','BOX',.8,tint=(.6,.58,.55))]
    for k in range(6):
        o=spiral(gm[k%3],e,(-.22,0,d+1.6),.3,flip=1 if k%2 else -1); SMK.append((o,k/6,s))
    # white water at the hull
    for k in range(9): 
        o=wave(0,0,rnd.uniform(.6,.95),FOAM if k%3 else TEAL,700+k); WAV.pop(); o.parent=e; o.location=(-2.1+k*.52,-.60*(1-abs((-2.1+k*.52)/2.4)**3)-.05,.08)
    return e
def parapet(e,w,dp,h,m=ST):
    n=int(w/.13)
    for k in range(n):
        for sd in (-1,1): box(.07,.05,.075,m,e,(-w/2+(k+.5)*w/n,sd*(dp/2-.02),h),bv=.005)
def building(x,y,w,dp,h,tx,rz=0,crn=True,t0=0):
    e=empty('bld',(x,y,.05),(0,0,rz)); f=mat(tx,tx,tint=(.80,.70,.57)); o=box(w,dp,h,[f],e,bv=.012)
    o.data.materials.append(ST); 
    o.data.polygons[4].material_index=o.data.materials.find(ST.name) if hasattr(o.data.materials,'find') else 2
    box(w+.09,dp+.09,.05,CR,e,(0,0,h-.02)); box(w+.07,dp+.07,.07,ST,e,(0,0,0))
    for sx in (-1,1): box(.07,.07,h,ST,e,(sx*(w/2),-dp/2,0),bv=.008)
    parapet(e,w,dp,h+.03); TOWN.append((e,t0)); return e
def dome(x,y,z,r,par):
    lathe([(r*.94,0),(r*.94,.12*r/.5)],ST,par,(x,y,z)); lathe([(r*math.cos(a)*(1+.05*math.sin(a*2)),.12*r/.5+r*1.08*math.sin(a)) for a in np.linspace(0,1.52,16)],DM,par,(x,y,z),n=32)
    for k in range(12): t=k*math.pi/6; wire([(x+r*1.01*math.cos(a)*(1+.05*math.sin(a*2))*math.cos(t),y+r*1.01*math.cos(a)*(1+.05*math.sin(a*2))*math.sin(t),z+.12*r/.5+r*1.085*math.sin(a)) for a in np.linspace(0,1.5,12)],.007*r/.4,CR,par)
    lathe([(.012,0),(.03*r/.4,.05),(.012,.10),(.022*r/.4,.14),(.004,.26)],BLK,par,(x,y,z+.12*r/.5+r*1.07))
def palm(x,y,s,sd):
    e=empty('palm',(x,y,.05),(0,0,sd),None,s); r=random.Random(sd); lathe([(.05,0),(.035,.4),(.03,.95)],PLD,e,rot=(.06,.05,0)); 
    for k in range(9):
        a=k*2*math.pi/9; v=[];f=[];n=10
        for i in range(n+1):
            p=i/n; rr=.6*p; z=.95+.22*math.sin(p*2.2)-.42*p*p; ww=.075*math.sin(math.pi*min(1,p*.92+.06))*(1 if i%2 else .6)
            for sg in (-1,1): v.append((rr*math.cos(a)-sg*ww*math.sin(a),rr*math.sin(a)+sg*ww*math.cos(a),z-(.03)))
        for i in range(n): f.append((2*i,2*i+1,2*i+3,2*i+2))
        o=obj('leaf',meshof(v,f),mat('leaf','teal','BOX',.8,tint=(.75,.42,.22)),e); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.008
    TOWN.append((e,.3+.15*(sd%6))); return e
def cut(mask,px,ext,m,par,loc,face=None):
    import cv2
    cs,hi=cv2.findContours(mask,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); cu=bpy.data.curves.new('cut','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=ext
    for c in cs:
        if len(c)<12: continue
        c=cv2.approxPolyDP(c,.9,True)[:,0,:]; sp=cu.splines.new('POLY'); sp.points.add(len(c)-1); sp.use_cyclic_u=True
        for p,q in zip(sp.points,c): p.co=(q[0]/px,-q[1]/px,0,1)
    o=bpy.data.objects.new('t',cu); C.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    o=obj('let',me,m,par,loc,UP); o.data.materials.clear(); o.data.materials.append(m)
    if face:
        o.data.materials.append(face)
        for p in o.data.polygons: p.material_index=1 if abs(p.normal.z)>.9 else 0
    return o
def word(text,h,gap,loc,rz,seed):
    import cv2
    from PIL import Image,ImageDraw,ImageFont
    root=empty('word',loc,(0,0,rz)); px=420; fs=int(h*px*1.0); f=ImageFont.truetype(FT,fs); xs=0; L=[]; bd=int(.052*px)
    kel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*bd+1,)*2)
    for i,ch in enumerate(text):
        b=f.getbbox(ch); im=Image.new('L',(b[2]-b[0]+4*bd,int(fs*1.6)),0); ImageDraw.Draw(im).text((2*bd-b[0],0),ch,font=f,fill=255); m=(np.array(im)>127).astype(np.uint8)*255
        ys=np.where(f.getmask('B') and m.any(1))[0]; base=f.getmetrics()[0]
        g=cv2.dilate(m,kel); g=cv2.GaussianBlur(g,(0,0),3); g=(g>127).astype(np.uint8)*255; w=(b[2]-b[0]+2*bd)/px
        cs,_=cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); g2=g.copy()
        if ch in 'EARBQ':   # keep the counters open only where they are big
            pass
        e=empty('L',(0,0,0),par=root); z=(base+bd)/px; x=-bd/px
        cut(g,px,.055,KR,e,(x,0,z),CR); cut(g,px,.010,RD,e,(x+.035,.088,z+.03)); cut(m,px,.010,mat('inkw','ink','BOX',.55,ao=False),e,(x,-.062,z))
        L.append((e,xs,i)); xs+=w+gap
    for e,x,i in L: e.location.x=x-xs/2
    return root,[(e,i) for e,x,i in L]
def card(tx,w,h,seed,loc,rz,strings=True,pin=False):
    piv=empty('cardp',(loc[0],loc[1],loc[2]+(3.4 if strings else h/2)),(0,0,rz)); z=-(3.4 if strings else h/2)
    torn(w,h,mat(tx,tx,ao=False),seed,int(w/.022),int(h/.03),jag=.05,crump=.035,curl=.05,t=.022,par=piv,loc=(0,0,z),rot=UP)
    if strings:
        for sx in (-.36,.36): wire([(sx*w,-.03,z+h*.40),(sx*w*.93,-.02,z+h*.62),(sx*w*.8,0,3.0)],.013,STR,piv); lathe([(.0,0),(.045,.0),(.05,.03),(.03,.05),(.028,.09),(.05,.115),(.045,.14),(.0,.15)],PIN,piv,(sx*w,-.02,z+h*.40),UP)
    return piv
def area(loc,tgt,e,sz,col):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=sz; l.color=col; o=bpy.data.objects.new('a',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def settle(a,d,t):   # smooth arrival with one tiny soft overshoot
    x=(t-a)/d
    if x<=0: return 0
    if x>=1.6: return 1
    return 1-math.exp(-4.6*x)*(math.cos(5.0*x)+.92*math.sin(5.0*x)) if x<1.6 else 1
def freeze(keep):
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); done={}
    heads={}
    for o in list(bpy.data.objects):
        if o.type not in ('MESH','CURVE'): continue
        h=o
        while h and h not in keep: h=h.parent
        heads.setdefault(h,[]).append(o)
    for h,L in heads.items():
        mats=[]; V=[];Fc=[];UV=[];MI=[];SMO=[]; n0=0
        inv=(h.matrix_world.inverted() if h else Matrix())
        BX=[]
        for o in L:
            ev=o.evaluated_get(dg); me=ev.to_mesh(); M=inv@o.matrix_world; nv=len(me.vertices)
            if nv==0: continue
            co=np.empty(nv*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); A=np.array(M); V.append(co@A[:3,:3].T+A[:3,3]); BX.append(V[-1]+np.array([(len(BX)*.377)%3,(len(BX)*.713)%3,(len(BX)*.191)%3],np.float32)*(1 if h not in (None,) or o.type=='CURVE' else 0)+(0 if h is None else (len(done)*.531)%4))
            me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3)
            if np.linalg.det(A[:3,:3])<0: t=t[:,::-1]
            Fc.append(t+n0); n0+=nv
            lt=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',lt)
            if me.uv_layers.active: u=np.empty(len(me.loops)*2,np.float32); me.uv_layers.active.data.foreach_get('uv',u); u=u.reshape(-1,2)[lt]
            else: u=np.zeros((len(lt),2),np.float32)
            UV.append(u); mi=np.empty(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get('material_index',mi)
            ms=[q.material for q in o.material_slots] or [KR]; mp=[]
            for q in ms:
                if q not in mats: mats.append(q)
                mp.append(mats.index(q))
            MI.append(np.array(mp)[np.clip(mi,0,len(mp)-1)]); sm=np.empty(len(me.polygons),bool); me.polygons.foreach_get('use_smooth',sm); pi=np.empty(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get('polygon_index',pi)
            sm=sm if o.type=='MESH' else np.ones_like(sm); SMO.append(sm[pi]); ev.to_mesh_clear()
        V=np.concatenate(V);Fc=np.concatenate(Fc);UV=np.concatenate(UV);MI=np.concatenate(MI);SMO=np.concatenate(SMO);BX=np.concatenate(BX)
        me=bpy.data.meshes.new('J'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(len(Fc)*3); me.loops.foreach_set('vertex_index',Fc.astype(np.int32).ravel()); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start',np.arange(0,len(Fc)*3,3,dtype=np.int32))
        l=me.uv_layers.new(); l.data.foreach_set('uv',UV.astype(np.float32).ravel()); me.update()
        for q in mats: me.materials.append(q)
        me.polygons.foreach_set('material_index',MI.astype(np.int32)); me.polygons.foreach_set('use_smooth',SMO)
        at_=me.attributes.new('lo','FLOAT_VECTOR','POINT'); at_.data.foreach_set('vector',BX.astype(np.float32).ravel())
        me.update()
        try: me.set_sharp_from_angle(angle=math.radians(50))
        except Exception: pass
        done[h]=(me,L)
    for h,(me,L) in done.items():
        if h is None or h.type=='EMPTY' :
            o=bpy.data.objects.new('J',me); C.objects.link(o); o.parent=h
            for q in L: bpy.data.objects.remove(q)
        else:
            h.modifiers.clear(); h.data=me
            for q in L:
                if q is not h: bpy.data.objects.remove(q)

# ================================================================ papers, stuffs
NW = [mat(f'news{i}', f'news{i}', ao=False) for i in range(4)]; LT = [mat(f'let{i}', f'letter{i}', ao=False) for i in range(4)]; PH = [mat(f'ph{i}', f'photo{i}', ao=False) for i in range(4)]
DM = mat('dome', 'stone', 'BOX', 1.3, tint=(.84, .73, .58)); LEA = mat('leather', 'leather', 'BOX', .5); PGE = mat('pageedge', 'pageedge', 'BOX', .6)
SE = [mat(f'sea{i}', f'sea{i}', 'BOX', .4, ao=False) for i in (1, 2, 3)]; NAV = mat('navy', 'navy', 'BOX', .4); NAV2 = mat('nv2', 'navy', 'BOX', .4, tint=(1.5, 1.4, 1.3))
CLT = [mat(f'cl{i}', f'cl{i}', 'BOX', .9) for i in range(4)]; WOOD = mat('desk2', 'planks', 'BOX', .22, tint=(.30, .22, .16)); GOLD = mat('gold', 'kraft', 'BOX', .9, tint=(1.35, 1.05, .55), rough=.5)
WHT = mat('robe', 'cream', 'BOX', 1.5, tint=(.98, .92, .80)); FST = mat('stoneW', 'stone', 'BOX', .75, tint=(1.02, .94, .80)); INKM = mat('inkw', 'ink', 'BOX', .55, ao=False)
SKIN = mat('skin', 'fig', 'BOX', 1.3, tint=(.62, .50, .42)); SKIN_LIGHT = mat('skinl', 'cream', 'BOX', 1.3, tint=(.88, .66, .50))
CLO = [mat('c1', 'cream', 'BOX', 1.5, tint=(.80, .70, .55)), mat('c2', 'kraft', 'BOX', 1.5, tint=(.75, .65, .55)), mat('c3', 'grey', 'BOX', 1.5, tint=(.62, .55, .48)), mat('c4', 'red', 'BOX', 1.5, tint=(.75, .72, .7)), mat('c5', 'news1', 'BOX', 2.2, tint=(.85, .76, .62))]
OLIVE = mat('olive', 'teal', 'BOX', .8, tint=(.75, .62, .34)); GLOW = bpy.data.materials.new('glow'); GLOW.use_nodes = True; _g = GLOW.node_tree.nodes['Principled BSDF']; _g.inputs['Emission Color'].default_value = (1, .55, .18, 1); _g.inputs['Emission Strength'].default_value = 7
GLOW2 = GLOW.copy(); GLOW2.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .52, .20, 1); GLOW2.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .9
PAPER = dict(kraft=KR, cream=CR, grey=GR, red=RD, wood=PL, darkwood=PLD, lightwood=PLL, stone=ST, white=WHT, teal=TEAL, foam=FOAM, blue=BLU, navy=NAV, gold=GOLD, leather=LEA, ink=BLK, olive=OLIVE, sea=SE[1],
             **{f'news{i}': NW[i] for i in range(4)}, **{f'letter{i}': LT[i] for i in range(4)}, **{f'cloth{i}': CLT[i] for i in range(4)})
def stuff(m): return PAPER[m] if isinstance(m, str) else m
# ================================================================ movement: every mover has a base place; the movements are added on it
MOV = {}; ANIM = []; EVENTS = []; SEEN = []; CAMK = []; LIGHT = ['day']; SWEEP = {}
def mover(o):
    MOV.setdefault(o, None); return o
def ss(a, b, t): x = min(1, max(0, (t - a) / (b - a))); return x * x * x * (x * (6 * x - 15) + 10)
def _add(o, fn): mover(o); ANIM.append((o, fn)); return o
def _ev(t, kind, x=0, n=1): EVENTS.append(dict(t=round(float(t), 3), kind=kind, x=round(float(x), 2), n=n))
def rise(o, t, d=1.0):
    """lies flat on the table and stands up at t"""
    def f(o, T): a = settle(t, d, T); o.rotation_euler.x += (1 - a) * 1.5; o.location.z -= .09 * (1 - min(1, a)); g = 1 if a > .02 else .001; o.scale = [q * g for q in o.scale]
    _ev(t, 'rise', o.location.x); return _add(o, f)
def pop(o, t, d=1.2):
    """grows out of the paper like a pop-up book at t"""
    def f(o, T): o.scale.z *= max(.004, settle(t, d, T)); g = 1 if T > t else .001; o.scale.x *= g; o.scale.y *= g
    _ev(t, 'rise', o.location.x); return _add(o, f)
def come(o, t, d=.9):
    """small things: grow softly into place at t"""
    def f(o, T): a = max(.001, settle(t, d, T)); o.scale = [q * a for q in o.scale]
    _ev(t, 'tap', o.location.x); return _add(o, f)
def lower(o, t, d=1.35, high=4.2, until=None):
    """comes down from above on its strings at t (and goes up again at until)"""
    def f(o, T):
        dt = max(0, T - t - .8); o.location.z += high * (1 - ss(t, t + d, T)) + (high * ss(until, until + 2, T) if until else 0); o.rotation_euler.y += .05 * math.sin(2.1 * dt) * math.exp(-.45 * dt) + .010 * math.sin(T * 1.1 + o.location.x); o.rotation_euler.x += .025 * math.sin(T * 1.4 + o.location.x)
    _ev(t, 'slide', o.location.x); return _add(o, f)
def drift(o, vx=0, vy=0, t0=0, rock=.0, bob=.0):
    """moves slowly all the time (units a second); t0 = the moment when it is on the place where you put it; rock and bob for boats"""
    k = len(ANIM) * 1.3
    def f(o, T): o.location.x += vx * (T - t0); o.location.y += vy * (T - t0); o.location.z += bob * math.sin(T * 1.5 + k); o.rotation_euler.x += rock * math.sin(T * 1.35 + k); o.rotation_euler.y += rock * .9 * math.sin(T * 1.6 + k * 1.7)
    return _add(o, f)
def glide(o, t0, t1, dx=0, dy=0, dz=0, turn=0):
    """from its place to a new place between t0 and t1, soft at both ends; turn in degrees"""
    def f(o, T): a = ss(t0, t1, T); o.location.x += dx * a; o.location.y += dy * a; o.location.z += dz * a; o.rotation_euler.z += math.radians(turn) * a
    _ev(t0, 'slide', o.location.x); return _add(o, f)
def tip(o, t0, t1, deg, axis='y'):
    """tilts by deg degrees (a scale, a lid, a door: axis x, y or z)"""
    def f(o, T): setattr(o.rotation_euler, axis, getattr(o.rotation_euler, axis) + math.radians(deg) * ss(t0, t1, T))
    return _add(o, f)
def walk(o, v=.1, t0=0):
    """a person or an animal walks into the direction it looks: v units a second"""
    k = len(ANIM); a = o.rotation_euler.z; cx, cy = (math.cos(a), math.sin(a)) if o.name.startswith(('camel', 'sheep')) else (math.sin(a), -math.cos(a))
    def f(o, T): o.location.x += cx * v * (T - t0); o.location.y += cy * v * (T - t0); o.location.z += .010 * abs(math.sin(T * 2.8 + k)); o.rotation_euler.y += .022 * math.sin(T * 2.8 + k)
    return _add(o, f)
def live(o, a=1.0):
    """breathes a little, so nobody stands frozen"""
    k = len(ANIM) * 2.1
    def f(o, T): o.rotation_euler.x += .018 * a * math.sin(T * 1.6 + k); o.rotation_euler.y += .026 * a * math.sin(T * 1.3 + k * 2)
    return _add(o, f)
def spin(o, deg=20, axis='z'):
    def f(o, T): setattr(o.rotation_euler, axis, getattr(o.rotation_euler, axis) + math.radians(deg) * T)
    return _add(o, f)
def route(pts, t0, t1, rider=None, dash=True, z=.035):
    """a burnt-red dashed way is laid over the map from t0 to t1; the rider (a boat, a car, a person) goes at its tip"""
    P = np.array(pts, float); dd = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; LEN = dd[-1]; rs = PchipInterpolator(dd, P); go = lambda T: LEN * (ss(t0, t1, T) * .55 + .45 * min(1, max(0, (T - t0) / (t1 - t0))))
    if dash:
        n = max(6, int(LEN / .22))
        for k in range(n):
            s = LEN * (k + .5) / n; p = rs(s); q = rs(min(LEN, s + .02)) - rs(max(0, s - .02)); e = empty('dash', (p[0], p[1], z), (0, 0, math.atan2(q[1], q[0]))); box(LEN / n * .62, .055, .022, RD, e, bv=.004)
            def f(o, T, s=s): a = min(1, max(0, (go(T) - s - .05) / .22)); a = a * a * (3 - 2 * a); o.scale = [max(.001, a)] * 3; o.location.z += .2 * a * (1 - a)
            _add(e, f)
        _ev(t0, 'ticks', 0, n); EVENTS[-1]['to'] = t1
    if rider:
        def g(o, T): s = go(T); p = rs(s); q = rs(min(LEN, s + .12)) - rs(max(0, s - .12)); o.location.x, o.location.y = p[0], p[1]; o.rotation_euler.z = math.atan2(q[1], q[0]); k = ss(t0 - .7, t0, T); o.scale = [w * max(.001, k) for w in o.scale]
        _add(rider, g)
# ================================================================ words in the picture
def _seen(name, o, t, w, h, base=0): SEEN.append(dict(name=name, o=o, t=float(t), w=w, h=h, base=base))
def title(text, x, y, t, h=.8, z=.03, turn=0, step=.17):
    """big die-cut letters that stand up one by one: a name, a year, a number. Returns their width"""
    root, L = word(str(text).upper(), h, .035, (x, y, z), math.radians(turn), 1)
    for e, i in L: rise(e, t + step * i)
    xs = [(v.co.x + e.location.x) for e, i in L for c in e.children for v in c.data.vertices]; w = max(xs) - min(xs); _seen(str(text), root, t + step * len(L) + .7, w, h * .95); return w
def _lab(lines, w, kraft):
    lines = [l.upper() for l in ([lines] if isinstance(lines, str) else lines)]; n = len(lines); h = w * (.36 if n == 1 else .60); tx = art.label_tex(lines, 1200, int(1200 * h / w), kraft, len(lines[0]) + n); return tx, h
def label(lines, x, y, z, t, w=1.4, turn=0, kraft=False, until=None):
    """a torn paper with one or two lines that comes down on two red strings; z = its middle"""
    tx, h = _lab(lines, w, kraft); o = card(tx, w, h, 500 + len(tx), (x, y, z), math.radians(turn)); lower(o, t, until=until); _seen(' / '.join([lines] if isinstance(lines, str) else lines), o, t + 1.5, w, h, -3.4 - h / 2); return o
def flag(text, x, y, t, w=.85, z=.03, high=.72):
    """a small paper on a stick, pinned on a place of the map"""
    tx, h = _lab(text, w, False); e = empty('flag', (x, y, z)); wire([(0, .02, 0), (0, .02, high + .10)], .014, PLD, e); torn(w, h, mat(tx, tx, ao=False), len(tx), int(w / .02), int(h / .025), jag=.035, crump=.03, curl=.04, t=.02, par=e, loc=(0, -.01, high), rot=UP); lathe([(0, 0), (.035, 0), (.04, .025), (.02, .05), (0, .055)], PIN, e, (0, -.02, high + .08), UP); come(e, t); _seen(text, e, t + 1.0, w, h, high - h / 2); return e
# ================================================================ the stage
def quad(w, h, m, loc, rot=(0, 0, 0)): return obj('q', meshof([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)]), m, None, loc, rot)
def table(m='darkwood', z=-.12): return quad(70, 44, WOOD if m == 'darkwood' else mat('t_' + m, 'deskA' if m == 'newspaper' else {'kraft': 'kraft', 'cream': 'cream'}.get(m, 'planks'), 'UV' if m == 'newspaper' else 'BOX', .22, tint=(.62, .56, .5), ao=False), (0, 5, z))
def wall(kind='letters', y=10.5, x0=-15, x1=15, seed=2, n=60):
    """the wall far behind: letters | newspapers | photos | maps | night | plain"""
    if kind == 'night': return quad(44, 20, mat('night', 'night', ao=False), (0, y, 5.4), UP)
    r = random.Random(seed); quad(x1 - x0 + 40, 26, mat('backing', 'cream', 'BOX', .16, tint=(.72, .60, .44), ao=False), ((x0 + x1) / 2, y + .3, 6), UP)
    if kind == 'plain': return
    pool = dict(letters=LT * 3 + PH[1:3], newspapers=NW * 3 + PH, photos=PH * 2 + NW + LT, maps=LT * 2)[kind]
    if kind == 'maps': art.map_tex('wm0', 25, -5, 65, 35, .3, 71, 150); art.map_tex('wm1', -10, 20, 45, 55, .3, 72, 150); pool = pool + [mat('wm0', 'wm0', ao=False), mat('wm1', 'wm1', ao=False)] * 3
    for i in range(n): m = r.choice(pool); b = r.uniform(1.5, 2.5); w, h = (b, b * 1.35) if m in LT + NW else (b * 1.35, b); torn(w, h, m, int(seed * 50 + i), 30, 34, curl=-.12, crump=.03, loc=(x0 + (i * 4.7) % (x1 - x0) + r.uniform(-.4, .4), y - .022 * (i % 12), .4 + (i * 2.37) % 7.4), rot=(math.pi / 2, 0, r.uniform(-.14, .14)))
def map_sheet(lon0, lat0, lon1, lat1, width=16, x=0, y=2):
    """a chart of a real part of the world on the table (north = back). Returns P(lon, lat) -> (x, y) on the table"""
    k = width / (lon1 - lon0); H = (lat1 - lat0) * k; n = f'map_{lon0}_{lat0}_{lon1}_{lat1}'.replace('-', 'm').replace('.', 'p'); art.map_tex(n, lon0, lat0, lon1, lat1, k); torn(width, H, mat(n, n, ao=False), 61, 230, 230, jag=.10, crump=.035, loc=(x, y, 0), t=.03)
    return lambda lo, la: (x + (lo - lon0) * k - width / 2, y + (la - lat0) * k - H / 2)
def shore(coast=None, w=18, h=13, x=0, y=1, seed=53):
    """an invented place seen as a chart: sea left, land right; coast = [(y, x), ...] from front to back; None = only land"""
    n = f'shore{seed}'; art.coast_tex(n, w, h, coast, seed); torn(w, h, mat(n, n, ao=False), seed, 240, 180, jag=.12, crump=.03, loc=(x, y, 0), t=.03)
def bz(u): return .12 + .24 * (1 - math.exp(-abs(u) * 3.2))
BOOK_Z = .35
def open_book(coast=((-3.5, -2.5), (0, -1.5), (3.5, -.3)), seed=55):
    """a big open book (10.4 x 7); things stand on it at z = BOOK_Z. coast=None: only land"""
    n = f'book{seed}'; art.coast_tex(n, 10.4, 7, coast, seed, 220, 'book'); v = []; uv = []; f = []; nu, nv = 150, 70
    for j in range(nv):
        for i in range(nu): X = -5.2 + 10.4 * i / (nu - 1); Y = -3.2 + 7 * j / (nv - 1); v.append((X, Y, bz(X) + .010 * N.fractal((X * 1.2, Y * 1.2, 3), 1, 2, 3))); uv.append((i / (nu - 1), j / (nv - 1)))
    for j in range(nv - 1):
        for i in range(nu - 1): a = j * nu + i; f.append((a, a + 1, a + nu + 1, a + nu))
    smooth(obj('book', meshof(v, f, uv), mat(n, n, ao=False))); v = []; f = []
    for sd, Y in ((-1, -3.2), (1, 3.8)):
        k0 = len(v)
        for i in range(90): X = -5.2 + 10.4 * i / 89; v += [(X, Y, bz(X) - .004), (X * 1.012, Y + sd * .05, -.30)]
        for i in range(89): f.append((k0 + 2 * i, k0 + 2 * i + 1, k0 + 2 * i + 3, k0 + 2 * i + 2))
    for X in (-5.2, 5.2): k0 = len(v); v += [(X, -3.2, bz(X) - .004), (X, 3.8, bz(X) - .004), (X * 1.012, 3.85, -.30), (X * 1.012, -3.25, -.30)]; f.append((k0, k0 + 1, k0 + 2, k0 + 3))
    obj('block', meshof(v, f), PGE); box(11.1, 7.6, .09, LEA, None, (0, .3, -.40), edge=LEA); table(z=-.42)
def sheets(pts, seed=1, z=.06):
    """loose old papers on the table: [(x, y, turn in degrees)]"""
    for i, (x, y, a) in enumerate(pts): torn(2.3, 3.0, (LT + NW)[(i + seed) % 8], 640 + seed * 20 + i, 50, 60, curl=.17, crump=.05, loc=(x, y, z + .015 * i), rot=(0, 0, math.radians(a)))
def edge(x, y, high, w=3, seed=1, paper='letter0'):
    """a torn strip standing close to the camera, out of focus: gives depth. high = its height"""
    torn(w, high + .3, stuff(paper), 700 + seed, int(w / .025), 30, jag=.08, crump=.16, loc=(x, y, (high + .3) / 2 - .28), rot=(math.pi / 2 + .18, 0, .05 * math.sin(seed * 7)), hill=high * .32, edges='tlr')
def hills(y=7.5, paper='letter1', high=1.6, x0=-13, x1=13, seed=9):
    n = max(1, round((x1 - x0) / 11))
    for k in range(n): torn((x1 - x0) / n + 1, high, stuff(paper), 200 + seed + k, 190, 24, jag=.14, crump=.10, loc=(x0 + (k + .5) * (x1 - x0) / n, y, high * .3), rot=(math.pi / 2 - .12, 0, 0), hill=high * .35, edges='t')
def clouds(y=6.2, xs=(-5, -1.5, 2.5, 6), size=1.2, z=.6, papers=('blue', 'cream'), move=.04):
    for i, x in enumerate(xs): drift(cloud(x, y + .4 * (i % 2), z, size * (1 + .15 * (i % 3)), stuff(papers[i % len(papers)]), i + 3), move * (1 if i % 2 else -1), 0, 10)
def hang(kind, x, y, z, size=.2, paper='gold'):
    """on a thread from above: star | moon | sun | heart | drop | leaf"""
    st = lambda n, r: [((1 if k % 2 == 0 else r) * math.sin(k * math.pi / n), (1 if k % 2 == 0 else r) * math.cos(k * math.pi / n)) for k in range(2 * n)]
    if kind == 'moon': sh = [(math.cos(a), math.sin(a)) for a in np.linspace(1.115, 2 * math.pi - 1.115, 40)] + [(.5 + .9 * math.cos(a), .9 * math.sin(a)) for a in np.linspace(2 * math.pi - 1.64, 1.64, 30)]
    elif kind == 'sun': sh = st(14, .74)
    elif kind == 'heart': sh = [(.062 * 16 * math.sin(a) ** 3, .062 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, 6.2, 60)]
    elif kind in ('drop', 'leaf'): sh = [(.62 * math.sin(a) * math.sin(a / 2) ** 1.5, -math.cos(a) * -1) for a in np.linspace(0, 6.2, 50)]
    else: sh = st(5, .42)
    e = empty('hang', (x, y, z + 3)); wire([(0, .01, -3 + size * .5), (0, .01, 3)], .007, CR, e); poly([(a * size, b * size - 3) for a, b in sh], .035, stuff(paper), e, edge=WH); k = len(ANIM)
    def f(o, T): o.rotation_euler.y += .035 * math.sin(T * .9 + k * 1.7); o.rotation_euler.z += .16 * math.sin(T * .6 + k)
    return _add(e, f)
def night_sky(y=8.6):
    wall('night', y); hang('moon', 2.0, 5.3, 3.5, .66, WHT)
    for i, (x, yy, z, s) in enumerate([(-3.2, 4.6, 3.3, .20), (-1.9, 5.4, 2.7, .13), (-.4, 5.6, 3.7, .17), (.9, 4.9, 3.0, .11), (3.6, 4.7, 3.0, .19), (4.7, 5.2, 3.8, .14), (-4.6, 5.2, 2.6, .15), (5.6, 4.8, 2.7, .12)]): hang('star', x, yy, z, s, GOLD if i % 2 else WHT)
    clouds(6.6, (-4.2, -1.2, 2.4, 5.4, 8), 1.3, .85, (NAV, NAV2), .05)
def ripples(x0, x1, y0, y1, n=20, z=.03, seed=3):
    """small paper waves on a chart's sea"""
    r = random.Random(seed)
    for i in range(n):
        o = wave(r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(.4, 1.0), r.choice([TEAL, TEAL, FOAM]), 400 + seed * 50 + i); o.location.z = z
        def f(o, T, k=i): o.location.x += .09 * math.sin(T * 1.15 + k * 1.7); o.location.z += .018 * math.sin(T * 1.7 + k)
        _add(o, f)
def rolling_sea(papers=None, rows=((-2.5, .36), (-1.75, .33), (-1.05, .30), (-.35, .28), (1.05, .32), (1.8, .36), (2.7, .42), (3.7, .48), (4.8, .55)), w=17):
    """rows of big curling waves cut from paper, foam on each crest, rolling against each other; a ship lies at y = .45"""
    papers = [stuff(p) for p in (papers or SE)]; quad(60, 30, papers[0], (0, 4, -.35)); prof = [(0, .04), (.12, .10), (.26, .26), (.40, .52), (.52, .80), (.62, .97), (.72, 1.02), (.82, .97), (.90, .84), (.935, .70), (.90, .66), (.84, .72), (.77, .70), (.73, .58), (.735, .40), (.79, .22), (.89, .09)]
    for i, (y, h0) in enumerate(rows):
        r = random.Random(900 + i); e = empty('swell', (0, y, 0), (-.10, 0, 0)); q = .86 * h0 / .26; n = int(w / q); top = []
        for j in range(n):
            hh = h0 * r.uniform(.85, 1.2); top += [(-w / 2 + (j + u) * q, v * hh) for u, v in prof]
        xe = -w / 2 + n * q; poly([(-w / 2, -.6)] + top + [(xe, .04 * h0), (xe, -.6)], .04, papers[i % len(papers)], e, edge=WH)
        for j in range(n): a = [(-w / 2 + (j + u) * q, v * h0 * .95) for u, v in prof[2:9]]; b = [(x + .05 * q * (1 - k / 9), z - .17 * h0 * math.sin((k + .6) / 7.2 * math.pi)) for k, (x, z) in enumerate(a)]; poly(a + b[::-1], .014, FOAM, e, (0, -.035, 0), edge=WH)
        def f(o, T, k=i, y=y): o.location.x += (1 if k % 2 else -1) * .34 * math.sin(T * .85 + k * .9); o.location.z += .055 * math.sin(T * 1.25 + k * 1.4) + (-.02 if y < 0 else .03)
        _add(e, f)
# ================================================================ things (every one returns an object that the movements take)
def at(o, z): o.location.z = z; return o
def someone(x, y, look=0, s=1.0, kind='man', pose='stand', z=.03, robe=False, light=False, clothes=None, par=None):
    """a small person. look: 0 = to the camera, 90 = right, -90 = left, 180 = away. kind man | woman (covered); pose stand | wave | carry | staff; robe = long white dress; light = fair skin; clothes = (lower, upper) stuffs"""
    e = person(x, y, z, math.radians(look), s, kind, pose, par)
    for o in e.children:
        m = o.material_slots[0].material
        if light and m is SKIN: o.material_slots[0].material = SKIN_LIGHT
        if robe and m is not SKIN: o.material_slots[0].material = WHT
    if clothes and not robe:
        low, up = [stuff(c) for c in clothes]; k = 0
        for o in e.children:
            if o.material_slots[0].material not in (SKIN, SKIN_LIGHT) and k < 2: o.material_slots[0].material = (low, up)[k]; k += 1
    return e if par else live(e)
def crowd(pts, z=.03, s=.92, seed=5, women=.35):
    r = random.Random(seed); return [someone(x, y, r.uniform(-60, 60), s * r.uniform(.94, 1.06), 'woman' if r.random() < women else 'man', r.choice(['stand', 'stand', 'carry', 'staff', 'wave']) , z) for x, y in pts]
def boat(x, y, look=0, s=1, seed=1, z=.02, crew=0):
    """a small dhow (look: 0 = to the right)"""
    e = dhow(0, 0, 0, s, seed); r = empty('boat', (x, y, z), (0, 0, math.radians(look))); e.parent = r
    for k in range(crew): person(.33 - .3 * k, .01, .17, .4, .60, 'man', ('staff', 'wave', 'stand')[k % 3], e)
    return drift(r, 0, 0, 0, .040, .012)
def sail(e, a, b, c, belly=.2, m=None):
    a, b, c = Vector(a), Vector(b), Vector(c); v = []; uv = []; f = []; n = 14
    for i in range(n + 1):
        for j in range(n + 1): p = i / n; q = j / n; P = a.lerp(b, p).lerp(a.lerp(c, p), q); P.y += -belly * math.sin(math.pi * q) * p * 1.1 - .04 * p; v.append(P); uv.append((p, 1 - q))
    for i in range(n):
        for j in range(n): k = i * (n + 1) + j; f.append((k, k + 1, k + n + 2, k + n + 1))
    s = smooth(obj('sail', meshof(v, f, uv), m or SAIL, e)); so = s.modifiers.new('s', 'SOLIDIFY'); so.thickness = .014; wire([a, b], .018, PLD, e)
def big_dhow(x=0, y=.45, look=0, s=1, z=.05, lamp=False, traveller=True):
    """a large sailing dhow with two sails and a crew (2.7 long, 2.4 high); lamp = a burning lantern (for the night)"""
    HD = empty('bigdhow', (x, y, z), (0, 0, math.radians(look)), None, s); hh, rail = hull(2.7, .36, .52, mat('hullD', 'planks', 'UV', tint=(.62, .47, .36)), HD, sheer=.62, full=2.1, st=54, rows=14, rake=.22)
    for q in rail(0): wire(q, .020, WH, HD)
    for q in rail(-.10): wire([(a, b * 1.02, c) for a, b, c in q], .012, RD, HD)
    for q in rail(.10): wire(q[4:-4], .007, CR, HD)
    for q in rail(0):
        for p in q[4:-4:3]: wire([p, (p[0], p[1], p[2] + .10)], .007, CR, HD)
    wire([(.18, 0, .35), (.34, 0, 2.0)], .030, PLD, HD); wire([(-.75, 0, .45), (-.66, 0, 1.45)], .022, PLD, HD); sail(HD, (1.42, 0, .72), (-.62, .02, 2.42), (-.52, .14, .80), .42); sail(HD, (-.18, 0, .82), (-1.28, .02, 1.72), (-1.22, .12, .86), .24)
    for a, b in (((.34, 0, 2.0), (1.38, 0, .80)), ((.34, 0, 2.0), (-1.36, 0, .86)), ((-.62, .02, 2.42), (-.95, .1, .72)), ((-.66, 0, 1.45), (-1.40, 0, .86)), ((.34, 0, 1.95), (.1, .34, .62)), ((.34, 0, 1.95), (.1, -.34, .62)), ((.34, 0, 1.95), (.4, -.34, .62))): wire([a, b], .006, ROPE, HD)
    box(.62, .50, .24, PL, HD, (-1.0, 0, .52)); box(.70, .58, .03, PLD, HD, (-1.0, 0, .76))
    for dx in (-.18, .05, .24): box(.10, .02, .11, BLK, HD, (-1.0 + dx, -.255, .59), bv=0)
    if traveller: someone(.92, -.10, 20, 1.15, 'man', 'staff', .50, True, par=HD)
    for a, b, c, rz, p in ((.55, .08, .44, 60, 'stand'), (.05, -.16, .42, -20, 'carry'), (-.35, .10, .42, 30, 'stand'), (-1.12, -.06, .79, 150, 'wave'), (-.55, -.16, .43, 10, 'stand')): person(a, b, c, math.radians(rz), 1.02, 'man', p, HD)
    if lamp: lathe([(.0, 0), (.05, .0), (.06, .05), (.045, .12), (0, .12)], GLOW, HD, (-1.42, -.12, 1.12)); lathe([(.055, .12), (.065, .13), (.0, .19)], BLK, HD, (-1.42, -.12, 1.12)); wire([(-1.38, 0, .80), (-1.42, -.02, 1.32), (-1.42, -.12, 1.30)], .010, PLD, HD); candle_light(HD, (-1.42, -.22, 1.17), 26)
    return drift(HD, 0, 0, 0, .047, .05)
def steamship(x=0, y=.55, look=0, s=.8, crew=True):
    """a steamship with masts, funnels and paper smoke (4.6 long, 3.2 high before s)"""
    e = ship(x, y, math.radians(look), s, crew); mover(e)
    for o, ph, q in SMK[-6:]:
        def f(o, T, ph=ph): u = (T * .115 + ph) % 1; g = ss(0, .35, u) * (1 - ss(.86, 1, u)); o.scale = (max(.001, g * (.13 + .34 * u)),) * 3; o.location = (-.22 - .95 * u ** 1.2, .05 * math.sin(u * 9), 2.315 + 1.55 * u); o.rotation_euler = (0, u * 2.4 + ph * 4, .25 * math.sin(ph * 9))
        _add(o, f)
    return drift(e, 0, 0, 0, .010, .012)
def smoke(x, y, z, s=1.0, n=5):
    """curls of grey paper smoke that rise (a chimney, a fire, incense)"""
    for k in range(n):
        o = spiral((GR, mat('grey2', 'grey', 'BOX', .8, tint=(1.35, 1.32, 1.28)))[k % 2], None, (x, y, z), .3, flip=1 if k % 2 else -1)
        def f(o, T, ph=k / n): u = (T * .12 + ph) % 1; g = ss(0, .35, u) * (1 - ss(.84, 1, u)); o.scale = (max(.001, s * g * (.12 + .30 * u)),) * 3; o.location.x -= s * .5 * u ** 1.2; o.location.z += s * 1.5 * u; o.rotation_euler = (0, u * 2.4 + ph * 4, .2)
        _add(o, f)
def house(x, y, w=1.1, d=.9, h=1.2, face=1, turn=0, z=.03):
    """a stone house, flat roof with battlements; face 0 = wide with arches, 1 = three floors, 2 = low arcade, 3 = tower house"""
    e = building(x, y, w, d, h, f'fac{face}', math.radians(turn)); return mover(at(e, z))
def mosque(x, y, s=1, z=.03):
    q = empty('mosque', (x, y, z), sc=s); f0 = mat('fac0', 'fac0', tint=(.80, .70, .57)); box(1.7, 1.4, .95, f0, q); parapet(q, 1.7, 1.4, .96); box(1.8, 1.5, .05, CR, q, (0, 0, .93)); box(.62, .2, 1.2, ST, q, (0, -.74, 0)); arch = [(-.2, 0)] + [(-.2 * math.cos(a), .62 + .30 * math.sin(a) ** .85) for a in np.linspace(0, math.pi, 20)] + [(.2, 0)]
    poly([(a * 1.28, b * 1.09) for a, b in arch], .03, CR, q, (0, -.845, 0)); poly(arch, .03, BLK, q, (0, -.856, 0)); dome(0, .1, .97, .5, q); [dome(sx, -.5, .97, .17, q) for sx in (-.65, .65)]
    mn = empty('min', (-1.12, -.45, 0), par=q); box(.42, .42, 1.0, ST, mn); box(.5, .5, .05, CR, mn, (0, 0, 1.0)); lathe([(.165, 1.05), (.15, 1.85), (.23, 1.93), (.23, 2.0), (.12, 2.0), (.11, 2.4), (.17, 2.46), (.17, 2.51), (.10, 2.51), (.115, 2.58), (.09, 2.7), (.02, 2.86), (.006, 3.05)], DM, mn, n=16); return mover(q)
def round_tower(x, y, s=1, z=.03):
    mn = empty('tower', (x, y, z), sc=s); lathe([(.36, 0), (.34, .05), (.30, .10), (.25, 1.55), (.285, 1.60), (.285, 1.67), (.24, 1.67), (.225, 2.0), (.26, 2.05), (.26, 2.11), (.20, 2.11), (.19, 2.28), (.12, 2.42), (.0, 2.50)], FST, mn, n=30)
    for k in range(10): a = k * math.pi / 5; box(.05, .03, .17, BLK, mn, (.236 * math.cos(a), .236 * math.sin(a), 1.76), (0, 0, a + math.pi / 2), bv=0)
    return mover(mn)
def town(pts, t, z=.03, seed=1, span=1.4):
    """houses that pop up one after the other from t on: [(x, y)]"""
    r = random.Random(seed)
    for i, (x, y) in enumerate(pts): f = r.choice([0, 1, 3, 1, 2]); w, h = {0: (1.4, 1.0), 1: (1.05, 1.5), 2: (1.2, .62), 3: (.95, 1.6)}[f]; pop(house(x, y, w * r.uniform(.9, 1.1), .85, h * r.uniform(.85, 1.15), f, r.uniform(-8, 8), z), t + span * i / max(1, len(pts)))
def modern_block(x, y, w=1, d=.9, h=2.4, z=.03, paper='grey'):
    """a tall building of today: rows of windows"""
    e = empty('block', (x, y, z)); box(w, d, h, stuff(paper), e); nx, nz = max(2, int(w / .2)), max(3, int(h / .24))
    for i in range(nx):
        for j in range(nz): box(w / nx * .58, .02, h / nz * .52, BLK if (i * 7 + j * 3) % 5 else GOLD, e, (-w / 2 + (i + .5) * w / nx, -d / 2 - .004, h * (j + .28) / nz), bv=0)
    box(w + .06, d + .06, .05, CR, e, (0, 0, h)); return mover(e)
def palm_tree(x, y, s=.9, z=.03): e = palm(x, y, s, int(abs(x * 13 + y * 7)) + 1); return mover(at(e, z))
def tree(x, y, s=1, z=.03, paper='olive'):
    e = empty('tree', (x, y, z), sc=s); lathe([(.07, 0), (.045, .3), (.035, .7)], PLD, e)
    for k in range(3): a = k * math.pi / 3; poly([(.42 * math.cos(b) * (1 + .13 * math.sin(b * 7 + k)), .92 + .40 * math.sin(b) * (1 + .13 * math.sin(b * 5 + k))) for b in np.linspace(0, 6.2, 60)], .02, stuff(paper), e, rot=(0, 0, a), edge=WH)
    return mover(e)
def mountain(x, y, r=.9, h=1.0, paper='letter0', seed=3, z=.02):
    v = []; f = []; uv = []; nr, na = 16, 44
    for i in range(nr):
        q = i / (nr - 1)
        for j in range(na): a = 2 * math.pi * j / na; rr = r * q * (1 + .22 * N.fractal((math.cos(a) * 1.3 + seed, math.sin(a) * 1.3, seed), 1, 2, 3)); X, Y = rr * math.cos(a), rr * math.sin(a); zz = h * (1 - q) ** 1.15 + h * .34 * N.fractal((X * 3 + seed, Y * 3, seed * 2.3), 1, 2, 4) * math.sin(math.pi * min(1, q * .95 + .05)); v.append((X, Y, max(zz, -.03) if q < 1 else -.03)); uv.append((.5 + X / r * .4, .5 + Y / r * .4))
    for i in range(nr - 1):
        for j in range(na): f.append((i * na + j, (i + 1) * na + j, (i + 1) * na + (j + 1) % na, i * na + (j + 1) % na))
    return mover(obj('mount', meshof(v, f, uv), stuff(paper), None, (x, y, z)))
def tent(x, y, s=.9, turn=0, paper='cloth1', z=.02):
    e = empty('tent', (x, y, z), (0, 0, math.radians(turn)), None, s); v = [(-.4, -.3, 0), (.4, -.3, 0), (.4, .3, 0), (-.4, .3, 0), (-.28, 0, .45), (.28, 0, .45)]; o = obj('tent', meshof(v, [(0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3)]), stuff(paper), e); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .012; [wire([(q, 0, 0), (q, 0, .52)], .012, PLD, e) for q in (-.3, .28)]; return mover(e)
def a_camel(x, y, look=180, s=1, z=.03, load=True): return mover(at(camel(x, y, math.radians(look), s, load), z))
def a_sheep(x, y, look=180, s=1, z=.03): return mover(at(sheep(x, y, math.radians(look), s), z))
def a_barrel(x, y, s=1, z=.03): return mover(barrel(x, y, s, z))
def a_crate(x, y, s=1, turn=0, z=.03): return mover(crate(x, y, s, math.radians(turn), z))
def a_sack(x, y, s=1.2, z=.03): return mover(sack(None, (x, y, z), s, x))
def books(x, y, n=4, turn=0, z=-.05, seed=1):
    r = random.Random(seed); root = empty('books', (x, y, z), (0, 0, math.radians(turn))); zz = 0
    for i in range(n):
        w, d, h = r.uniform(1.3, 1.7), r.uniform(.95, 1.15), r.uniform(.2, .34); e = empty('bk', (r.uniform(-.06, .06), 0, zz), (0, 0, r.uniform(-.22, .22)), root); c = r.choice([LEA, mat('lea2', 'leather', 'BOX', .5, tint=(.55, .75, .7)), mat('lea3', 'leather', 'BOX', .5, tint=(1.3, 1.5, 1.1))]); box(w, d, .03, c, e, edge=c); box(w - .07, d - .07, h - .06, PGE, e, (0, 0, .03), bv=.004); box(w, d, .03, c, e, (0, 0, h - .03), edge=c); box(w, .03, h, c, e, (0, d / 2 - .01, 0), edge=c); zz += h
    return mover(root)
def _star(R0, r0, n): return [((R0 if k % 2 == 0 else r0) * math.sin(k * math.pi / n), (R0 if k % 2 == 0 else r0) * math.cos(k * math.pi / n)) for k in range(2 * n)]
def compass(x, y, s=1, z=.05):
    cp = empty('compass', (x, y, z), (-math.pi / 2, 0, 0), None, s); poly(_star(.62, .20, 8), .03, CR, cp, edge=WH); poly(_star(.60, .13, 4), .03, RD, cp, (0, -.035, 0), edge=WH); poly([(.72 * math.cos(a), .72 * math.sin(a)) for a in np.linspace(0, 6.283, 50)[:-1]], .02, KR, cp, (0, .03, 0), edge=WH); return mover(cp)
def coins(x, y, n=8, r=.16, z=.03, stack=True):
    """a stack (or a loose handful) of paper coins"""
    e = empty('coins', (x, y, z)); q = random.Random(int(abs(x * 31 + y * 17)) + n)
    for i in range(n):
        a = (q.uniform(-.02, .02), q.uniform(-.02, .02), i * .036) if stack else (q.uniform(-.5, .5), q.uniform(-.3, .3), .01 * i); c = empty('coin', a, (0 if stack else q.uniform(-.08, .08), 0, q.uniform(0, 3)), e); lathe([(r * .94, 0), (r, .008), (r, .026), (r * .94, .034)], GOLD, c, n=30); lathe([(r * .72, .030), (r * .72, .037), (r * .64, .039), (r * .62, .036), (0, .036)], KR, c, n=30)
    return mover(e)
def banknotes(x, y, n=5, z=.03, turn=0):
    e = empty('notes', (x, y, z), (0, 0, math.radians(turn))); q = random.Random(n)
    for i in range(n): k = empty('note', (q.uniform(-.04, .04), q.uniform(-.04, .04), .022 * i), (0, 0, q.uniform(-.2, .2)), e); torn(.9, .42, OLIVE, 30 + i, 30, 16, jag=.004, crump=.02, curl=.05, t=.008, par=k); lathe([(.12, .012), (.12, .02), (.0, .02)], CR, k, n=24)
    return mover(e)
def clock(x, y, s=1, t0=0, t1=8, hours=3, z=.03):
    """a standing paper clock; its hands turn by `hours` between t0 and t1"""
    e = empty('clock', (x, y, z + .62 * s), sc=s); c = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 6.283, 61)[:-1]]; poly([(a * .62, b * .62) for a, b in c], .10, PLD, e, edge=PLD); poly([(a * .55, b * .55) for a, b in c], .03, CR, e, (0, -.07, 0), edge=WH)
    for k in range(12): a = k * math.pi / 6; box(.03 if k % 3 else .05, .02, .10, BLK, e, (.45 * math.sin(a) - .05 * math.sin(a), -.095, .45 * math.cos(a) - .05 * math.cos(a)), (0, a, 0), bv=0)
    for L, w, k, m in ((.26, .05, 1, BLK), (.40, .035, 12, RD)):
        h = empty('hand', (0, -.11 - .015 * (k > 1), 0), (0, 1.0, 0), e); box(w, .015, L, m, h, bv=0); mover(h)
        def f(o, T, k=k): o.rotation_euler.y += 2 * math.pi / 12 * hours * k * ss(t0, t1, T)
        ANIM.append((h, f))
    box(.7, .24, .06, PLD, e, (0, 0, -.66)); return mover(e)
def calendar(text, x, y, t, s=1, z=.03):
    """a block calendar page with a big number or a short word (its leaf comes at t)"""
    e = empty('cal', (x, y, z), sc=s); box(1.0, .16, 1.1, CR, e); box(1.04, .20, .2, RD, e, (0, 0, .98)); [lathe([(.03, 0), (.03, .16)], BLK, e, (q, 0, 1.12)) for q in (-.28, .28)]; tx = art.label_tex([str(text).upper()], 900, 780, False, 7); torn(.92, .80, mat(tx, tx, ao=False), 77, 40, 34, jag=.006, crump=.02, t=.012, par=e, loc=(0, -.10, .52), rot=UP); rise(e, t); _seen(str(text), e, t + 1.2, .92 * s, .8 * s, .12 * s); return e
def balance(x, y, t0, t1, deg=14, s=1, z=.03):
    """a pair of scales; the beam tips by deg between t0 and t1 (positive: the right side goes down)"""
    e = empty('scale', (x, y, z), sc=s); lathe([(.34, 0), (.34, .05), (.06, .10), (.04, 1.35), (.06, 1.40), (0, 1.46)], PLD, e); b = empty('beam', (0, 0, 1.30), par=e); box(1.7, .06, .06, PL, b, (0, 0, -.03)); mover(b); ANIM.append((b, lambda o, T: setattr(o.rotation_euler, 'y', o.rotation_euler.y + math.radians(deg) * ss(t0, t1, T))))
    for sx in (-1, 1):
        p = empty('pan', (sx * .82, 0, 1.30), par=e); mover(p); [wire([(0, 0, 0), (.26 * math.cos(a), .26 * math.sin(a), -.62)], .006, ROPE, p) for a in (0, 2.1, 4.2)]; lathe([(.05, -.70), (.24, -.66), (.30, -.62), (.28, -.62), (.05, -.67)], GOLD, p, n=30); ANIM.append((p, lambda o, T, sx=sx: (setattr(o.location, 'z', o.location.z - sx * .82 * math.sin(math.radians(deg)) * ss(t0, t1, T)))))
    return mover(e)
def ladder(x, y, h=2.2, s=1, z=.03, lean=12):
    e = empty('ladder', (x, y, z), (-math.radians(lean), 0, 0), None, s); [box(.05, .05, h, PLL, e, (q, 0, 0)) for q in (-.22, .22)]; [box(.44, .035, .035, PL, e, (0, 0, .18 + k * .24)) for k in range(int((h - .2) / .24))]; return mover(e)
def door(x, y, t0, t1, s=1, z=.03, deg=-75):
    """a door in a frame that opens between t0 and t1, warm light behind it"""
    e = empty('door', (x, y, z), sc=s); [box(.12, .2, 2.0, ST, e, (q, 0, 0)) for q in (-.56, .56)]; box(1.24, .2, .14, ST, e, (0, 0, 1.98)); box(1.0, .02, 1.96, GLOW2, e, (0, .12, 0), bv=0); h = empty('leaf', (-.5, -.04, 0), par=e); box(1.0, .06, 1.94, PL, h, (.5, 0, .02)); lathe([(.0, 0), (.035, 0), (.04, .03), (0, .05)], GOLD, h, (.88, -.03, .95), UP); mover(h); ANIM.append((h, lambda o, T: setattr(o.rotation_euler, 'z', o.rotation_euler.z + math.radians(deg) * ss(t0, t1, T)))); return mover(e)
def bars(values, x, y, t, w=.55, gap=.2, high=1.8, z=.03, papers=('grey', 'grey', 'red'), names=()):
    """paper columns that grow one after the other from t: values = the numbers that are said; names = small papers on them"""
    m = max(values); n = len(values)
    for i, q in enumerate(values):
        e = empty('bar', (x + (i - (n - 1) / 2) * (w + gap), y, z)); hh = max(.08, high * q / m); box(w, w * .8, hh, stuff(papers[min(i, len(papers) - 1)]), e); pop(e, t + .5 * i, 1.4)
        if i < len(names): tx, lh = _lab(names[i], w * 1.1, False); torn(w * 1.1, lh, mat(tx, tx, ao=False), 90 + i, 34, 16, jag=.02, crump=.02, t=.014, par=e, loc=(0, -w * .4 - .03, max(lh * .6, hh - lh * .7)), rot=UP); _seen(names[i], e, t + .5 * i + 1.6, w * 1.1, lh, max(0, hh - lh * 1.2))
def arrow(x, y, z, t, w=1.2, deg=0, paper='red'):
    """a thick paper arrow that points to the right (deg turns it: 90 = up, 180 = left)"""
    e = empty('arrow', (x, y, z), (0, -math.radians(deg), 0)); poly([(-w / 2, -.10), (w * .18, -.10), (w * .18, -.24), (w / 2, 0), (w * .18, .24), (w * .18, .10), (-w / 2, .10)], .06, stuff(paper), e, edge=WH); return come(e, t)
def car(x, y, look=0, s=1, paper='red', z=.03):
    """a small old car (0 = to the right)"""
    e = empty('car', (x, y, z), (0, 0, math.radians(look)), None, s); m = stuff(paper); side = [(-.62, .14), (.62, .14), (.64, .34), (.36, .38), (.22, .60), (-.26, .60), (-.42, .38), (-.64, .36)]; poly(side, .44, m, e, edge=m, bv=0); poly([(-.35, .38), (.30, .38), (.18, .56), (-.23, .56)], .455, BLK, e, edge=BLK)
    for wx in (-.38, .38):
        for sy in (-.23, .23): lathe([(.0, 0), (.13, 0), (.13, .06), (.0, .06)], BLK, e, (wx, sy + .03, .13), UP, n=20); lathe([(.0, 0), (.06, 0), (.06, .07), (0, .07)], CR, e, (wx, sy + .035, .13), UP, n=16)
    [lathe([(0, 0), (.05, 0), (.05, .02), (0, .02)], GOLD, e, (.64, q, .27), (0, math.pi / 2, 0), n=14) for q in (-.13, .13)]; return mover(e)
def paper_plane(x, y, z, s=1, look=0):
    e = empty('plane', (x, y, z), (0, 0, math.radians(look)), None, s); v = [(.6, 0, 0), (-.5, -.42, .06), (-.42, -.06, .02), (-.46, 0, -.16), (-.42, .06, .02), (-.5, .42, .06)]; o = obj('pp', meshof(v, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]), LT[0], e); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .010; return drift(e, 0, 0, 0, .05, .04)
def envelope(x, y, s=1, z=.05, turn=0):
    e = empty('env', (x, y, z), (0, 0, math.radians(turn)), None, s); torn(1.4, .9, KR, 45, 40, 28, jag=.004, crump=.02, t=.02, par=e); poly([(-.68, .44), (.68, .44), (0, -.08)], .02, CR, e, (0, 0, .035), (-math.pi / 2, 0, 0), edge=WH); lathe([(.13, 0), (.14, .02), (.10, .035), (0, .035)], RD, e, (0, .06, .05)); return mover(e)
def cloth_roll(x, y, L=.8, r=.10, paper='cloth1', turn=0, z=.03):
    e = empty('roll', (x, y, z), (0, 0, math.radians(turn))); lathe([(r * .95, 0), (r, .012), (r, L - .012), (r * .95, L)], stuff(paper), e, (-L / 2, 0, r), (0, math.pi / 2, 0))
    for sx in (-1, 1): wire([(sx * (L / 2 + .002), r * (.15 + .8 * a / 14) * math.cos(a), r + r * (.15 + .8 * a / 14) * math.sin(a)) for a in np.linspace(0, 14, 70)], .005, BLK, e)
    return mover(e)
def _cutout(mask, tx, h, e):
    import cv2
    H, W = mask.shape; k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(H * .018) * 2 + 1,) * 2); g = cv2.morphologyEx((mask > 110).astype(np.uint8) * 255, cv2.MORPH_CLOSE, k); g = cv2.GaussianBlur(cv2.dilate(g, k), (0, 0), 2); cs, _ = cv2.findContours((g > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea); c = cv2.approxPolyDP(c, .0012 * cv2.arcLength(c, True), True)[:, 0, :]; q = h / H; pts = [((a - W / 2) * q, (H - b) * q) for a, b in c][::-1]
    return pts, W * q
def cutout(path, x, y, t, h=1.8, z=.0, turn=0):
    """a person or thing of the user (PNG with a transparent background) as an old printed cut-out with a white rim and a red paper behind it; stands up at t"""
    n = 'cut_' + norm(os.path.basename(path)); p = path if os.path.isabs(path) else os.path.join(PROJECT, path); _, al, asp = art.picture_tex(n, p, True); e = empty('cutout', (x, y, z), (0, 0, math.radians(turn))); pts, w = _cutout(al, n, h, e); H, W = al.shape; xs = [a for a, _ in pts]; zs = [b for _, b in pts]
    # the picture where the person is, cream paper on the rim: one picture, painted once
    from PIL import Image; import cv2
    im = np.array(Image.open(TX + n + '.png').convert('RGB')).astype(np.float32); m = cv2.GaussianBlur((al > 110).astype(np.float32), (0, 0), 1.2)[..., None]; art.sv(n + '_p', im * m + np.array((236, 226, 202)) * (1 - m)); o = poly(pts, .03, mat(n + '_p', n + '_p', ao=False), e, edge=WH)
    for lp in o.data.loops: co = o.data.vertices[lp.vertex_index].co; o.data.uv_layers[0].data[lp.index].uv = (co.x / w + .5, co.z / h)
    poly([(a + .05, b + .02) for a, b in pts], .02, RD, e, (0, .05, 0), edge=RD); rise(e, t); return e
def photo(path, x, y, t, w=1.6, z=.03, turn=0, standing=True):
    """a picture of the user as an old print on card; stands (or lies) on the table from t on"""
    n = 'pic_' + norm(os.path.basename(path)); p = path if os.path.isabs(path) else os.path.join(PROJECT, path); _, _, asp = art.picture_tex(n, p); h = w / asp; e = empty('photo', (x, y, z), (0, 0, math.radians(turn))); torn(w, h, mat(n, n, ao=False), 12, 60, 50, jag=.012, crump=.02, curl=.04, t=.02, par=e, loc=(0, 0, h / 2) if standing else (0, 0, .03), rot=(UP[0] - .08, 0, 0) if standing else (0, 0, 0)); (rise if standing else come)(e, t); return e
LAMPS = []
def candle_light(par, loc, e=20):
    pl = bpy.data.lights.new('lan', 'POINT'); pl.color = (1, .50, .18); pl.shadow_soft_size = .05; pl.energy = e; o = bpy.data.objects.new('lan', pl); C.objects.link(o); o.parent = par; o.location = loc; LAMPS.append((pl, e)); return o
# ================================================================ light and camera
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; _bg = W.node_tree.nodes['Background']
LOOKS = dict(  # key place, power, size, colour; fill power, colour; back power, colour; sky colour, power
    left=((-6.0, -4.4, 5.0), 1550, 1.2, (1, .77, .52), 75, (.80, .88, 1), 420, (1, .79, .54), (1, .80, .58), .09),
    right=((5.6, -4.0, 5.2), 1500, 1.3, (1, .74, .46), 70, (.80, .88, 1), 380, (1, .76, .48), (1, .80, .58), .09),
    evening=((-6.6, -2.0, 3.0), 1500, .9, (1, .58, .30), 80, (.62, .74, 1), 300, (1, .60, .36), (.9, .66, .55), .08),
    cold=((-5.0, -4.0, 6.0), 1350, 1.6, (.86, .92, 1), 110, (.85, .92, 1), 380, (.84, .90, 1), (.7, .82, 1), .12),
    night=((2.2, 4.6, 6.6), 1150, 1.0, (.72, .84, 1.0), 420, (1, .70, .46), 260, (.55, .72, 1), (.45, .62, 1), .10))
LOOKS['day'] = LOOKS['left']
def light(name): LIGHT[0] = name
def camera(keys):
    """[(time, (x, y, z), (look at x, y, z), sharp on (x, y, z) or None)]: one slow, unbroken move. Times in seconds of the film"""
    CAMK[:] = [(k[0], *k[1], *k[2], *((k[3] if len(k) > 3 and k[3] else k[2]))) for k in keys]
KEY = area((0, 0, 9), (0, 0, 0), 1500, 1.3, (1, .76, .50)); FIL = area((0, 0, 9), (0, 0, 0), 70, 7, (.80, .88, 1.0)); BCK = area((0, 0, 9), (0, 0, 0), 380, 3, (1, .76, .48))
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); C.objects.link(cam); S.camera = cam; cd.lens = 36; cd.dof.use_dof = True; cd.dof.aperture_fstop = .29; cd.dof.aperture_blades = 0; cd.clip_start = .05; cd.clip_end = 200
PATHK = {}
def finish(t0, t1, before, after, portrait):
    """called once after the scene is built: the covering paper at the cuts, the camera path, everything merged"""
    if portrait: cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.lens = 30
    for side, on, sd, c0 in (('in', before, 1, t0), ('out', after, 1, t1)):
        if on is not None:
            e = empty('sweep', (9, 0, -.62)); e.parent = cam; sg = 1 if on % 2 else -1; torn(1.9, 1.15 if portrait else .62, (LT[2], LT[0], KR, SE[1])[on % 4], 690 + on, 150, 90 if portrait else 60, jag=.05, crump=.05, t=.004, par=e, edges='tblr'); mover(e); SWEEP[e] = (c0, sg)
    if len(CAMK) < 2: raise SystemExit('the scene has no camera([...]) with at least two keys')
    K = np.array(sorted(CAMK), float); tt = np.arange(t0 - .8, t1 + .8, 1 / 48); q = np.clip(tt, K[0, 0], K[-1, 0]); P = (.4 * CubicSpline(K[:, 0], K[:, 1:], bc_type='natural')(q) + .6 * PchipInterpolator(K[:, 0], K[:, 1:])(q)) if len(K) > 2 else np.array([K[0, 1:] + (K[1, 1:] - K[0, 1:]) * ss(K[0, 0], K[1, 0], x) for x in q])
    PATHK['t'] = tt; PATHK['p'] = gaussian_filter1d(P, sigma=16, axis=0); freeze(set(MOV)); bpy.context.view_layer.update()
    for o in list(MOV): MOV[o] = (o.location.copy(), o.rotation_euler.copy(), Vector(o.scale))
def state(t):
    p = np.array([np.interp(t, PATHK['t'], PATHK['p'][:, k]) for k in range(9)]); cam.location = p[:3]; tg = Vector(p[3:6]); cam.rotation_euler = (tg - cam.location).to_track_quat('-Z', 'Y').to_euler(); fw = (tg - cam.location).normalized(); cd.dof.focus_distance = max(.6, (Vector(p[6:9]) - cam.location).dot(fw)); c = tg.x
    L = LOOKS[LIGHT[0]]; nt = LIGHT[0] == 'night'
    for o, off, g, e, col in ((KEY, L[0], (c, .4, .2), L[1], L[3]), (FIL, (5, -7, 6) if not nt else (-4.5, -6, 3.0), (c, 0, .3), L[4], L[5]), (BCK, (2.5, 3.2, 7.8), (c, 8.5, 2.6), L[6], L[7])): o.location = (c + off[0], off[1], off[2]); o.rotation_euler = (Vector(g) - o.location).to_track_quat('-Z', 'Y').to_euler(); o.data.energy = e; o.data.color = col
    KEY.data.size = L[2]; _bg.inputs[0].default_value = (*L[8], 1); _bg.inputs[1].default_value = L[9]
    for pl, e in LAMPS: pl.energy = e * (1 + .11 * math.sin(t * 7) + .07 * math.sin(t * 11.3))
    for o, b in MOV.items(): o.location = b[0]; o.rotation_euler = b[1]; o.scale = b[2]
    for o, fn in ANIM: fn(o, t)
    for e, (c0, sg) in SWEEP.items(): x = (t - c0) / .95; e.location = (-sg * 1.60 * x, 0, -.62) if abs(x) < 1 else (9, 0, -.62); e.rotation_euler = (.10, 0, .08 * sg - .10 * x)
def cut_words(t1):
    """words that are not fully in the picture when they have to be read"""
    from bpy_extras.object_utils import world_to_camera_view as wv
    out = []
    for q in SEEN:
        best = 9
        for T in np.arange(q['t'], min(t1 - .3, q['t'] + 1.6), .3):
            state(float(T)); bpy.context.view_layer.update(); M = q['o'].matrix_world; pts = [wv(S, cam, M @ Vector((sx * q['w'] / 2, 0, q['base'] + k * q['h']))) for sx in (-1, 1) for k in (0, 1)]; best = min(best, max([max(-p.x, p.x - 1, -p.y, p.y - 1) for p in pts] + [0 if all(p.z > 0 for p in pts) else 1]))
        if best > .0: out.append((q['name'], round(q['t'], 1), round(float(best) * 100) if best < 5 else 100))
    return out
# ================================================================ renderer
R=S.render; R.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.06; cy.max_bounces=3; cy.diffuse_bounces=2; cy.glossy_bounces=1; cy.transparent_max_bounces=2; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=3; cy.use_light_tree=False
R.use_persistent_data=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - High Contrast'; S.view_settings.exposure=.30
R.image_settings.file_format='JPEG'; R.image_settings.quality=96
def shot(t,path,w,h,spp):
    state(t); R.resolution_x=w; R.resolution_y=h; cy.samples=spp; cy.seed=int(round(t*24)); tmp=path[:-4]+'.part.jpg'; R.filepath=tmp; bpy.ops.render.render(write_still=True); os.replace(tmp,path)
