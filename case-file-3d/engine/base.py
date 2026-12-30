"""Case File 3D: the tools under everything: shapes, materials, movement (Blender)."""
import bpy, bmesh, math, random, os, json, time
import numpy as np
from mathutils import Vector, Matrix
UP = (math.pi / 2, 0, 0)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; C = S.collection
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
def box(sx,sy,sz,m,par=None,loc=(0,0,0),rot=(0,0,0),bv=.012,edge=None):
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
            ms=[q.material for q in o.material_slots] or [bpy.data.materials[0]]; mp=[]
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
# movement: every mover has a base place; the movements are added on it
MOV = {}; ANIM = []; EVENTS = []
def mover(o): MOV.setdefault(o, None); return o
def ss(a, b, t): x = min(1, max(0, (t - a) / (b - a))); return x * x * x * (x * (6 * x - 15) + 10)
def _add(o, fn): mover(o); ANIM.append((o, fn)); return o
def _ev(t, kind, x=0, n=1): EVENTS.append(dict(t=round(float(t), 3), kind=kind, x=round(float(x), 2), n=n))
