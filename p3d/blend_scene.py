"""Runs inside Blender's Python (the bpy module): builds one PAPER scene as a real 3D paper diorama and renders its layers
with Cycles: the set (plate + depth) and every element alone (its picture, then its shadow on the set).
usage: python blend_scene.py <scene.json> <best|good|draft> <deadline epoch seconds> [only-layer-index,...]"""
import bpy, bmesh, json, math, os, sys, time
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

SCENE_JSON, QUALITY = sys.argv[1], sys.argv[2]
DEADLINE = float(sys.argv[3]) if len(sys.argv) > 3 else 1e12
PLATE_ONLY = len(sys.argv) > 4 and sys.argv[4] == 'plate'
ONLY = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 and sys.argv[4] and not PLATE_ONLY else None
ENV = lambda k, d: float(os.environ.get(k, d))
S = json.load(open(SCENE_JSON)); WORK = os.path.dirname(os.path.abspath(SCENE_JSON))
OUT = os.path.join(WORK, 'layers_' + QUALITY); os.makedirs(OUT, exist_ok=True)
META = os.path.join(OUT, 'layers.json')
Q = {'best': dict(pct=100, ppct=70, plate=22, el=20, thr=.03), 'good': dict(pct=85, ppct=60, plate=14, el=12, thr=.04), 'draft': dict(pct=50, ppct=50, plate=8, el=6, thr=.06)}[QUALITY]
T0 = time.time()

def log(*a): print('[blender]', *a, flush=True)

# ---------------- scene ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
R = sc.render
R.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = Q['plate']; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = Q['thr']
sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 0
sc.cycles.volume_bounces = 0; sc.cycles.transparent_max_bounces = 8; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.cycles.blur_glossy = 1.0
R.use_persistent_data = True
R.resolution_x, R.resolution_y = S['plate']['W'], S['plate']['H']; R.resolution_percentage = Q['pct']
R.image_settings.file_format = 'PNG'; R.image_settings.compression = 15
sc.view_settings.view_transform = 'AgX'
MOODEXP = {'warm': -.45, 'cool': -.4, 'night': -.6, 'dim': -.8, 'red': -.5}
sc.view_settings.exposure = MOODEXP.get(S['mood'], -.15) + ENV('P3D_EXP', 0)
for look in ((os.environ.get('P3D_LOOK'),) if os.environ.get('P3D_LOOK') else ()) + ('AgX - Punchy', 'AgX - Medium High Contrast', 'None'):
    try: sc.view_settings.look = look; break
    except Exception: continue

C = S['cam']
cd = bpy.data.cameras.new('cam'); cd.lens = C['lens']; cd.sensor_width = 36; cd.sensor_fit = 'AUTO'; cd.clip_start = .05; cd.clip_end = 200
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = C['C']; cam.rotation_euler = C['euler']

SETC = bpy.data.collections.new('SET'); sc.collection.children.link(SETC)
ELC = bpy.data.collections.new('EL'); sc.collection.children.link(ELC)
def lc(name): return bpy.context.view_layer.layer_collection.children[name]

# ---------------- materials ----------------
_imgs = {}
def img(path, colorspace='sRGB'):
    if path not in _imgs:
        im = bpy.data.images.load(path); im.colorspace_settings.name = colorspace; _imgs[path] = im
    return _imgs[path]

def principled(name, rough=.86):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    for k in ('Specular IOR Level', 'Specular'):
        if k in b.inputs: b.inputs[k].default_value = .22; break
    return m, nt, b

def fibre(nt, b, scale=320, strength=.10):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 10
    try: n.inputs['Roughness'].default_value = .65
    except Exception: pass
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = .02
    nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])

def mat_image(name, path, rough=.84, alpha=True, bump=.09):
    m, nt, b = principled(name, rough)
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(path); t.interpolation = 'Linear'; t.extension = 'CLIP'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if alpha: nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    fibre(nt, b, strength=bump)
    return m

def mixrgb(nt, a, b):
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'
    ins = {i.identifier: i for i in m.inputs}; outs = {o.identifier: o for o in m.outputs}
    ins['A_Color'].default_value = a; ins['B_Color'].default_value = b
    fac = ins.get('Factor_Float') or m.inputs[0]
    return fac, outs['Result_Color']

def mat_color(name, rgb, rough=.85, bump=.12, scale=260):
    m, nt, b = principled(name, rough)
    lin = [((c / 255) ** 2.2) for c in rgb]
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 40; n.inputs['Detail'].default_value = 6
    mix = mixrgb(nt, (*lin, 1), (lin[0] * .78, lin[1] * .74, lin[2] * .7, 1))
    nt.links.new(n.outputs['Fac'], mix[0])
    nt.links.new(mix[1], b.inputs['Base Color'])
    fibre(nt, b, scale, bump)
    return m

def mat_cardboard(name='cardboard', rgb=(150, 112, 74)):
    m, nt, b = principled(name, .9)
    lin = [((c / 255) ** 2.2) for c in rgb]
    w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 60; w.wave_type = 'BANDS'
    try: w.bands_direction = 'Z'
    except Exception: pass
    mix = mixrgb(nt, (*lin, 1), (lin[0] * .7, lin[1] * .66, lin[2] * .6, 1))
    nt.links.new(w.outputs['Fac'], mix[0]); nt.links.new(mix[1], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25; nt.links.new(w.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

EDGE = mat_color('edge', (238, 230, 212), .9, .05)
BOARD = mat_cardboard()

# ---------------- the set ----------------
def plane(name, w, h, loc, rot, mat, sub=0, coll=SETC):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=max(1, sub), y_segments=max(1, int(sub * h / max(w, 1e-6))) if sub else 1, size=.5)
    for v in bm.verts: v.co.x *= w; v.co.y *= h
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x / w + .5, l.vert.co.y / h + .5)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    ob.location = loc; ob.rotation_euler = rot; ob.data.materials.append(mat)
    return ob

def displace(ob, strength=.02, scale=1.6):
    t = bpy.data.textures.new(ob.name + '_n', 'CLOUDS'); t.noise_scale = scale
    md = ob.modifiers.new('d', 'DISPLACE'); md.texture = t; md.strength = strength; md.mid_level = .5

g0, g1, gy0, gy1 = S['ground']; GW, GD = g1 - g0, gy1 - gy0
gm = mat_image('ground', S['tex']['ground'], .86, alpha=False, bump=.07)
ground = plane('ground', GW, GD, ((g0 + g1) / 2, (gy0 + gy1) / 2, 0), (0, 0, 0), gm, sub=90); displace(ground, .018, 1.4)
wm = mat_image('wall', S['tex']['wall'], .86, alpha=False, bump=.07)
wall = plane('wall', GW, S['wall_h'], ((g0 + g1) / 2, S['wall_y'], S['wall_h'] / 2), (math.radians(90), 0, 0), wm, sub=60); displace(wall, .012, 1.2)

def sheet(name, w, h, mat, curl=.25, seed=0, coll=SETC):
    import random as _r
    rr = _r.Random(seed); me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=18, y_segments=24, size=.5)
    side = rr.choice([(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1)]); amp = curl * rr.uniform(.4, 1.0)
    uv = bm.loops.layers.uv.new()
    for v in bm.verts:
        x, y = v.co.x, v.co.y
        d = (x * side[0] + y * side[1]) / (abs(side[0]) + abs(side[1]))          # -0.5 … 0.5 toward the lifted edge
        lift = max(0.0, d + .1) / .6
        v.co.z = amp * lift ** 2.4 * min(w, h) * .12 + .004 * math.sin(x * 9 + seed) * math.cos(y * 7)
        v.co.x = x * w; v.co.y = y * h
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x / w + .5, l.vert.co.y / h + .5)
    bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); coll.objects.link(ob); ob.data.materials.append(mat)
    return ob

PAGES = S['tex'].get('pages') or []
if PAGES:
    import random as _r
    rr = _r.Random(S['seed'])
    pm = [mat_image('page%d' % k, p, .88, alpha=True, bump=.08) for k, p in enumerate(PAGES)]
    # the desk shows between the sheets: dark old board
    ground.data.materials[0] = mat_color('desk', (96, 74, 54), .8, .15, 120) if S['set'] != 'map' else ground.data.materials[0]
    if S['set'] != 'map':
        k = 0
        for gy in (-2.6, -.6, 1.4):
            for gx in (-6.4, -3.3, -.2, 2.9, 6.0):
                ob = sheet('gs%d' % k, 3.3, 4.5, pm[k % len(pm)], .22, S['seed'] + k)
                ob.location = (gx + rr.uniform(-.5, .5), gy + rr.uniform(-.4, .4), .006 + .004 * k); ob.rotation_euler = (0, 0, math.radians(rr.uniform(-10, 10) + (90 if k % 4 == 3 else 0))); k += 1
    wall.data.materials[0] = mat_color('board', (70, 56, 44), .85, .12, 90) if S['set'] not in ('red',) else wall.data.materials[0]
    if S['set'] != 'red':
        k = 0
        for wz in (1.5, 4.6):
            for wx in (-6.8, -3.6, -.4, 2.8, 6.0):
                ob = sheet('ws%d' % k, 3.3, 4.4, pm[(k + 2) % len(pm)], .12, S['seed'] + 50 + k)
                ob.location = (wx + rr.uniform(-.35, .35), S['wall_y'] - .02 - .005 * k, wz + rr.uniform(-.3, .3)); ob.rotation_euler = (math.radians(90), math.radians(rr.uniform(-6, 6)), 0); k += 1

def waves(dark=False):
    cols = [(120, 140, 150), (136, 156, 164), (150, 170, 176), (166, 184, 188), (182, 196, 198)] if not dark else [(40, 50, 62), (50, 62, 76), (60, 74, 88), (72, 86, 100), (84, 98, 112)]
    for k in range(5):
        y = S['wall_y'] - .6 - k * 1.25; amp = .28 + .05 * k; base = .55 + .1 * (4 - k)
        me = bpy.data.meshes.new('wave%d' % k); bm = bmesh.new(); n = 140; xs = [g0 + GW * i / (n - 1) for i in range(n)]
        top = [bm.verts.new((x, 0, base + amp * (math.sin(x * 1.7 + k * 1.3) * .6 + math.sin(x * 3.1 + k) * .25))) for x in xs]
        bot = [bm.verts.new((x, 0, 0)) for x in xs]
        for i in range(n - 1): bm.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new('wave%d' % k, me); SETC.objects.link(ob); ob.location = (0, y, 0)
        ob.data.materials.append(mat_color('wave%d' % k, cols[k], .9, .1))
        sd = ob.modifiers.new('s', 'SOLIDIFY'); sd.thickness = .02
if S['set'] in ('sea', 'night'): waves(S['set'] == 'night')

# ---------------- light ----------------
def area(name, loc, target, energy, size, rgb):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = rgb
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
    d = Vector(target) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return ob
MOOD = S['mood']
key_rgb = {'warm': (1, .84, .64), 'cool': (.86, .92, 1), 'night': (.62, .72, 1), 'dim': (1, .82, .62), 'red': (1, .78, .58)}[MOOD]
key_e = {'warm': 3400, 'cool': 3000, 'night': 1300, 'dim': 1900, 'red': 3000}[MOOD] * ENV('P3D_KEY', 1)
KEY = Vector((-4.6, -6.2, 7.4)) if MOOD != 'night' else Vector((5.5, -3.0, 7.0))
ks = bpy.data.lights.new('key', 'SPOT'); ks.energy = key_e * 3.2; ks.color = key_rgb; ks.spot_size = math.radians(48); ks.spot_blend = .8; ks.shadow_soft_size = .9
ko = bpy.data.objects.new('key', ks); sc.collection.objects.link(ko); ko.location = KEY; ko.rotation_euler = (Vector((.4, .8, .5)) - KEY).to_track_quat('-Z', 'Y').to_euler()
area('wallwash', (3.5, -2.0, 6.5), (-1.5, S['wall_y'], 3.0), key_e * .22, 4, key_rgb)
area('fill', (6.5, -6.0, 3.5), (0, 0, 1), {'night': 90, 'dim': 160}.get(MOOD, 260) * ENV('P3D_FILL', 1), 7, (.72, .82, 1) if MOOD != 'cool' else (1, .9, .78))
area('rim', (1.5, 2.6, 5.5), (0, -1.5, .8), {'red': 900, 'night': 300}.get(MOOD, 600), 2.5, (1, .3, .18) if MOOD == 'red' else key_rgb)
w = bpy.data.worlds.new('w'); w.use_nodes = True; sc.world = w
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = {'night': (.02, .03, .06, 1)}.get(MOOD, (.07, .055, .04, 1)); bg.inputs['Strength'].default_value = {'night': .3, 'dim': .25}.get(MOOD, .4) * ENV('P3D_WORLD', 1)

# ---------------- elements ----------------
def place_obj(ob, ly, center=None):
    r, u, n = Vector(ly['right']), Vector(ly['up']), Vector(ly['normal'])
    M = Matrix(((r.x, u.x, n.x), (r.y, u.y, n.y), (r.z, u.z, n.z))).to_4x4()
    ob.matrix_world = Matrix.Translation(Vector(center or ly['center'])) @ M

def poly_mesh(name, polys, w, h):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    for poly in polys:
        vs = [bm.verts.new(((x - .5) * w, (.5 - y) * h, 0)) for x, y in poly]
        try: f = bm.faces.new(vs)
        except ValueError: continue
        for l in f.loops: l[uv].uv = (l.vert.co.x / w + .5, l.vert.co.y / h + .5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
    bm.to_mesh(me); bm.free(); return me

def solidify(ob, t, offset=-1):
    if t <= 0: return
    md = ob.modifiers.new('s', 'SOLIDIFY'); md.thickness = t; md.offset = offset; md.use_rim = True; md.material_offset_rim = 1
    md2 = ob.modifiers.new('b', 'BEVEL'); md2.width = min(t * .3, .004); md2.segments = 1; md2.limit_method = 'ANGLE'

COLORS = {'cream': (236, 226, 204), 'red': (164, 48, 28), 'charcoal': (44, 40, 37), 'newsprint': (214, 202, 176)}
def build(ly, i):
    k = ly['kind']; nm = 'L%02d' % i
    if k in ('card', 'cutout', 'decal'):
        me = poly_mesh(nm, ly['poly'], ly['w'], ly['h']); ob = bpy.data.objects.new(nm, me); ELC.objects.link(ob)
        # the cut outline is real geometry: only decals need the picture's transparency (it costs render time)
        ob.data.materials.append(mat_image(nm, ly['art'], .82 if k != 'decal' else .7, alpha=(k == 'decal'), bump=.06 if k == 'decal' else .09)); ob.data.materials.append(EDGE)
        if k == 'decal': ob.visible_shadow = False
        else: solidify(ob, max(.006, ly['thick']), 1 if ly['on'] == 'ground' else -1)
        place_obj(ob, ly); return ob
    if k == 'text3d':
        cu = bpy.data.curves.new(nm, 'FONT'); cu.body = ly['text']
        cu.font = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'fonts', {'anton': 'Anton-Regular.ttf', 'bebas': 'BebasNeue-Regular.ttf', 'serif': 'OldStandard-Bold.ttf', 'oswald': 'Oswald.ttf'}.get(ly['font'], 'Anton-Regular.ttf')), check_existing=True)
        cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 1.0; cu.extrude = .08; cu.bevel_depth = .006; cu.bevel_resolution = 1; cu.resolution_u = 6
        tmp = bpy.data.objects.new(nm + 't', cu); ELC.objects.link(tmp)
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); bpy.data.objects.remove(tmp); bpy.data.curves.remove(cu)
        xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
        if not xs: return None
        cx, cy, cz = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2; hh = max(ys) - min(ys) or 1
        s = ly['h'] / hh; t = ly['thick'] / max(1e-6, (max(zs) - min(zs)))
        bm = bmesh.new(); bm.from_mesh(me)
        zr = max(1e-6, max(zs) - min(zs))
        for v in bm.verts: v.co.x = (v.co.x - cx) * s; v.co.y = (v.co.y - cy) * s; v.co.z = (v.co.z - cz) * ly['thick'] / zr
        uv = bm.loops.layers.uv.new(); W = (max(xs) - min(xs)) * s or 1
        bm.normal_update()
        for f in bm.faces:
            f.material_index = 0 if abs(f.normal.z) > .7 else 1
            for l in f.loops: l[uv].uv = (l.vert.co.x / W + .5, l.vert.co.y / ly['h'] + .5)
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(nm, me); ELC.objects.link(ob)
        col = ly.get('color', 'cream')
        front = mat_image(nm + 'f', S['tex']['wall'], .8, alpha=False) if col == 'newsprint' else mat_color(nm + 'f', COLORS.get(col, COLORS['cream']), .82, .1)
        ob.data.materials.append(front); ob.data.materials.append(BOARD)
        place_obj(ob, ly, Vector(ly['center']) + Vector(ly['normal']) * ly['thick'] * (.5 if ly['on'] == 'ground' else -.5)); return ob
    if k in ('bar', 'box', 'arrow'):
        bm = bmesh.new()
        if k == 'arrow':
            w, h = ly['w'], ly['h']; d = ly['dir']
            pts = [(-.22, -.5), (.22, -.5), (.22, .12), (.5, .12), (0, .5), (-.5, .12), (-.22, .12)]
            if d == 'down': pts = [(x, -y) for x, y in pts]
            if d in ('right', 'left'): pts = [(y if d == 'right' else -y, x) for x, y in pts]
            vs = [bm.verts.new((x * w, y * h, 0)) for x, y in pts]; bm.faces.new(vs)
            me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(nm, me); ELC.objects.link(ob)
            ob.data.materials.append(mat_color(nm, (170, 44, 26), .8, .12)); ob.data.materials.append(BOARD); solidify(ob, ly['thick'], -1)
            place_obj(ob, ly); return ob
        w, h, t = ly['w'], ly['h'], ly['thick']
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts: v.co.x *= w; v.co.y *= h; v.co.z = (v.co.z - .5) * t   # front face at z=0 (toward the camera)
        uv = bm.loops.layers.uv.new(); bm.normal_update()
        for f in bm.faces:
            f.material_index = 0 if f.normal.z > .7 else 1
            for l in f.loops: l[uv].uv = (l.vert.co.x / w + .5, l.vert.co.y / h + .5)
        if k == 'box' and ly.get('box') == 'house':
            a = bm.verts.new((-w * .55, h / 2, .02)); b_ = bm.verts.new((w * .55, h / 2, .02)); c = bm.verts.new((0, h / 2 + w * .45, .02 - t / 2))
            a2 = bm.verts.new((-w * .55, h / 2, -t - .02)); b2 = bm.verts.new((w * .55, h / 2, -t - .02))
            bm.faces.new((a, b_, c)); bm.faces.new((b_, b2, c)); bm.faces.new((a2, a, c)); bm.faces.new((b2, a2, c))
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(nm, me); ELC.objects.link(ob)
        if k == 'bar': front = mat_color(nm, COLORS.get(ly.get('color', 'red'), COLORS['red']), .8, .12)
        else: front = mat_image(nm, ly['art'], .84, alpha=False)
        ob.data.materials.append(front); ob.data.materials.append(mat_color(nm + 's', (52, 48, 44) if ly.get('box') == 'rack' else (186, 160, 124), .88, .1))
        bv = ob.modifiers.new('b', 'BEVEL'); bv.width = min(w, h) * .02; bv.segments = 2
        if k == 'box' and ly.get('box') == 'factory':
            cy = bpy.data.meshes.new(nm + 'c'); bm2 = bmesh.new(); bmesh.ops.create_cone(bm2, cap_ends=True, segments=16, radius1=w * .1, radius2=w * .08, depth=h * .5)
            for v in bm2.verts: v.co.z += 0; v.co.x, v.co.y, v.co.z = v.co.x + w * .25, v.co.z + h * .5 + h * .25, v.co.y - t / 2
            bm2.to_mesh(cy); bm2.free(); oc = bpy.data.objects.new(nm + 'c', cy); ELC.objects.link(oc); oc.data.materials.append(mat_color(nm + 'cc', (120, 96, 70)))
            oc.parent = ob
        place_obj(ob, ly); return ob
    if k in ('coin', 'bill'):
        bm = bmesh.new(); w, h = ly['w'], ly['h']
        if k == 'coin':
            bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=w / 2)
        else:
            bmesh.ops.create_grid(bm, x_segments=12, y_segments=4, size=.5)
            for v in bm.verts: v.co.x *= w; v.co.y *= h; v.co.z = .03 * w * math.sin(v.co.x / w * 3.1)
        uv = bm.loops.layers.uv.new()
        for f in bm.faces:
            for l in f.loops: l[uv].uv = (l.vert.co.x / w + .5, l.vert.co.y / h + .5)
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(nm, me); ELC.objects.link(ob)
        ob.data.materials.append(mat_image(nm, ly['art'], .7 if k == 'coin' else .85, alpha=False)); ob.data.materials.append(mat_color(nm + 'e', (150, 126, 84) if k == 'coin' else (170, 180, 160)))
        solidify(ob, ly['thick'], 1)
        r, u, n = Vector(ly['right']), Vector(ly['up']), Vector(ly['normal'])
        M = Matrix(((r.x, u.x, n.x), (r.y, u.y, n.y), (r.z, u.z, n.z))).to_4x4()
        rot = Matrix.Rotation(math.radians(ly.get('spin', 0)), 4, 'Z') @ Matrix.Rotation(math.radians(ly.get('tilt', 0)), 4, 'X')
        ob.matrix_world = Matrix.Translation(Vector(ly['center'])) @ M @ rot
        return ob
    return None

# ---------------- rendering ----------------
def px_of(co):
    v = world_to_camera_view(sc, cam, Vector(co)); return v.x * S['plate']['W'], (1 - v.y) * S['plate']['H'], v.z

def rect_of(pts, pad):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
    W, H = S['plate']['W'], S['plate']['H']
    x0, y0 = max(0, int(x0)), max(0, int(y0)); x1, y1 = min(W, int(math.ceil(x1))), min(H, int(math.ceil(y1)))
    return [x0, y0, x1, y1] if x1 - x0 > 4 and y1 - y0 > 4 else None

def render(path, rect=None, transparent=False, samples=None):
    R.film_transparent = transparent
    sc.cycles.samples = samples or Q['plate']
    if rect:
        W, H = S['plate']['W'], S['plate']['H']; x0, y0, x1, y1 = rect
        R.use_border = True; R.use_crop_to_border = True
        R.border_min_x, R.border_max_x = x0 / W, x1 / W; R.border_min_y, R.border_max_y = 1 - y1 / H, 1 - y0 / H
    else: R.use_border = False
    R.image_settings.color_mode = 'RGBA' if transparent else 'RGB'; R.image_settings.color_depth = '8'
    R.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t

meta = json.load(open(META)) if os.path.exists(META) else {'plate': None, 'depth': None, 'layers': {}, 'times': []}
def save(): json.dump(meta, open(META + '.tmp', 'w'), indent=1); os.replace(META + '.tmp', META)
def left(): return DEADLINE - time.time()

SHARED = os.path.join(os.path.dirname(WORK), '_plates'); os.makedirs(SHARED, exist_ok=True)
PK = (S['plate_key'] + '_' + QUALITY) if S.get('plate_key') else ''
import shutil as _sh
if PK and not os.path.exists(os.path.join(OUT, 'plate.png')) and os.path.exists(os.path.join(SHARED, PK + '_plate.png')) and os.path.exists(os.path.join(SHARED, PK + '_depth.png')):
    _sh.copy(os.path.join(SHARED, PK + '_plate.png'), os.path.join(OUT, 'plate.png')); _sh.copy(os.path.join(SHARED, PK + '_depth.png'), os.path.join(OUT, 'depth.png'))
    meta['plate'] = 'plate.png'; meta['depth'] = 'depth.png'; meta['depth_scale'] = .5; meta['times'].append(['plate', 0.0]); save(); log('plate: shared')
if not meta['plate'] or not os.path.exists(os.path.join(OUT, 'plate.png')):
    lc('EL').exclude = True; R.resolution_percentage = Q['ppct']
    dt = render(os.path.join(OUT, 'plate.png'), None, False, Q['plate']); R.resolution_percentage = Q['pct']
    meta['plate'] = 'plate.png'; meta['times'].append(['plate', round(dt, 1)]); save(); log('plate', round(dt, 1), 's')
    lc('EL').exclude = False
if not meta['depth'] or not os.path.exists(os.path.join(OUT, 'depth.png')):
    dm = bpy.data.materials.new('depth'); dm.use_nodes = True; nt = dm.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); cdn = nt.nodes.new('ShaderNodeCameraData'); mth = nt.nodes.new('ShaderNodeMath'); mth.operation = 'DIVIDE'; mth.inputs[1].default_value = 100.0
    nt.links.new(cdn.outputs['View Distance'], mth.inputs[0]); nt.links.new(mth.outputs[0], e.inputs['Strength']); e.inputs['Color'].default_value = (1, 1, 1, 1); nt.links.new(e.outputs[0], o.inputs['Surface'])
    vl = bpy.context.view_layer; vl.material_override = dm; lc('EL').exclude = True
    vt, lk, ex = sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0
    dn = sc.cycles.use_denoising; sc.cycles.use_denoising = False; pct = R.resolution_percentage; R.resolution_percentage = 50
    R.image_settings.color_depth = '16'; R.image_settings.color_mode = 'BW'; R.film_transparent = False; R.use_border = False
    R.filepath = os.path.join(OUT, 'depth.png'); sc.cycles.samples = 1; bpy.ops.render.render(write_still=True)
    vl.material_override = None; lc('EL').exclude = False; sc.view_settings.view_transform = vt; sc.view_settings.look = lk; sc.view_settings.exposure = ex
    sc.cycles.use_denoising = dn; R.resolution_percentage = pct
    meta['depth'] = 'depth.png'; meta['depth_scale'] = .5; save(); log('depth')
    if PK:
        _sh.copy(os.path.join(OUT, 'plate.png'), os.path.join(SHARED, PK + '_plate.png')); _sh.copy(os.path.join(OUT, 'depth.png'), os.path.join(SHARED, PK + '_depth.png'))

if PLATE_ONLY: meta['done'] = False; save(); sys.exit(0)
key_dir = (Vector((0, .5, .6)) - KEY).normalized()
def shadow_pts(ob):
    pts = []
    for c in ob.bound_box:
        w = ob.matrix_world @ Vector(c); pts.append(px_of(w)[:2])
        d = key_dir
        if d.z < -1e-3:
            t = -w.z / d.z; g = w + d * t
            if g.y > S['wall_y']: t2 = (S['wall_y'] - w.y) / d.y if d.y > 1e-4 else t; g = w + d * t2
            pts.append(px_of(g)[:2])
    return pts

for i, ly in enumerate(S['layers']):
    if ONLY is not None and i not in ONLY: continue
    keyi = str(i)
    if keyi in meta['layers'] and os.path.exists(os.path.join(OUT, meta['layers'][keyi]['obj'])): continue
    est = max([t for n, t in meta['times'] if n != 'plate'] or [20]) * 2.2 + 6
    if left() < est: log('BUDGET'); save(); sys.exit(3)
    ob = build(ly, i)
    if ob is None: meta['layers'][keyi] = {'skip': True, 'obj': ''}; save(); continue
    bpy.context.view_layer.update()
    obj_pts = [px_of(ob.matrix_world @ Vector(c))[:2] for c in ob.bound_box]
    for ch in ob.children: obj_pts += [px_of(ch.matrix_world @ Vector(c))[:2] for c in ch.bound_box]
    size = max(max(p[0] for p in obj_pts) - min(p[0] for p in obj_pts), max(p[1] for p in obj_pts) - min(p[1] for p in obj_pts))
    r_obj = rect_of(obj_pts, 6 + size * .03)
    if not r_obj: meta['layers'][keyi] = {'skip': True, 'obj': ''}; save(); bpy.data.objects.remove(ob); continue
    # 1 · the element alone (the set is a holdout: it lights it and hides nothing)
    lc('SET').holdout = True
    t1 = render(os.path.join(OUT, f'l{i:02d}.png'), r_obj, True, Q['el'])
    lc('SET').holdout = False
    # 2 · its shadow on the set (the element is invisible to the camera, the set catches the shadow)
    sh = None; t2 = 0
    if ly['kind'] != 'decal' and ly['on'] != 'air':
        for o in SETC.objects: o.is_shadow_catcher = True
        ob.visible_camera = False
        for ch in ob.children: ch.visible_camera = False
        r_sh = rect_of(shadow_pts(ob) + obj_pts, 10 + size * .12)
        if r_sh and r_obj:   # keep the shadow region near the element (contact shadows matter, far ones are faint)
            ox0, oy0, ox1, oy1 = r_obj; m = int(size * .35)
            r_sh = [max(r_sh[0], ox0 - m), max(r_sh[1], oy0 - m // 3), min(r_sh[2], ox1 + m), min(r_sh[3], oy1 + m)]
        if r_sh and r_sh[2] - r_sh[0] > 4 and r_sh[3] - r_sh[1] > 4:
            # soft shadows: half the pixels and few samples are enough (the compositor scales it back)
            R.resolution_percentage = max(25, Q['pct'] // 2)
            t2 = render(os.path.join(OUT, f's{i:02d}.png'), r_sh, True, 4); sh = {'file': f's{i:02d}.png', 'rect': r_sh}
            R.resolution_percentage = Q['pct']
        for o in SETC.objects: o.is_shadow_catcher = False
    meta['layers'][keyi] = {'obj': f'l{i:02d}.png', 'rect': r_obj, 'shadow': sh}
    meta['times'].append([keyi, round(t1 + t2, 1)]); save(); log(f'layer {i + 1}/{len(S["layers"])} {ly["kind"]} {round(t1 + t2, 1)} s')
    for ch in list(ob.children): bpy.data.objects.remove(ch)
    bpy.data.objects.remove(ob)
meta['done'] = True; meta['pct'] = Q['pct']; save(); log('DONE', round(time.time() - T0, 1), 's')
