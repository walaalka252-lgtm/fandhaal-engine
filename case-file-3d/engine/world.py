"""Case File 3D: the world. A dark raised map (or a dark table), models, photographs that stand up, glowing red lines, one flying camera.
Every scene of film.py is built with the words of this file (references/words.md)."""
from .base import *
from .base import _add, _ev
from .common import *
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter1d
import sys, subprocess, hashlib
from . import film as _film
PORTRAIT = [False]; T01 = [0., 10.]; CAMK = []; SEEN = []; LINES = []; GLOWS = []; SHARP = []; EXTRA = []; PINS = []; DARK = [None]; NOW = ['navy']; SCALE = [None]; BUSY = []; _n = [0]
THEME = dict(navy=dict(sea=(.010, .020, .042), land=(.052, .080, .128), stud=(.15, .20, .29), sky=(.010, .019, .040), light=(.66, .82, 1)),
             sepia=dict(sea=(.030, .019, .010), land=(.118, .078, .042), stud=(.27, .19, .11), sky=(.028, .018, .010), light=(1, .86, .66)),
             teal=dict(sea=(.006, .026, .028), land=(.030, .096, .098), stud=(.10, .24, .23), sky=(.006, .024, .026), light=(.62, 1, .94)))
# ================================================================ materials
def M(name, col=(.5, .5, .5), rough=.5, metal=0, em=0, emcol=None, noise=0, nscale=6, bumps=0, bscale=40, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if em or emcol: b.inputs['Emission Color'].default_value = (*(emcol or col), 1); b.inputs['Emission Strength'].default_value = em
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if noise:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = nscale; n.inputs['Detail'].default_value = 7; r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*[c * (1 - noise) for c in col], 1); r.color_ramp.elements[1].color = (*[min(1, c * (1 + noise)) for c in col], 1); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7
        nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
    if bumps:
        n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = bscale; n2.inputs['Detail'].default_value = 4; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bumps; bp.inputs['Distance'].default_value = .03; nt.links.new(tc.outputs['Object'], n2.inputs['Vector']); nt.links.new(n2.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
def picture(path):
    m = bpy.data.materials.new('pic'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(path, check_existing=True); nt.links.new(i.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .45; b.inputs['Coat Weight'].default_value = .15; return m
model = M('model', (.50, .56, .66), .42, noise=.08); dark = M('dark', (.10, .14, .21), .45); steel = M('steel', (.42, .47, .55), .28, metal=.9); cream = M('cream', (.80, .76, .66), .7, noise=.06, nscale=9, bumps=.05, bscale=60); ink = M('ink', (.02, .025, .04), .6); pale = M('pale', (.72, .78, .88), .5); drumm = M('drum', (.016, .026, .050), .34, metal=.35, noise=.2)
red = M('red', (.62, .015, .028), .5, em=.22, emcol=(.75, .012, .03)); lamp_ = M('lampw', (.8, .85, 1), .5, em=2.2, emcol=(.72, .84, 1)); warm = M('warm', (1, .72, .42), .5, em=1.8, emcol=(1, .60, .28)); leather = M('leather', (.17, .075, .04), .4, noise=.4, nscale=7, bumps=.2, coat=.3); brass = M('brass', (.62, .45, .20), .3, metal=.9); lettr = M('letters', (.80, .86, .95), .45, em=.28, emcol=(.70, .80, 1)); green = M('green', (.10, .20, .15), .7, noise=.3); black = M('black', (.012, .014, .02), .35)
def quad(w, h, m, loc=(0, 0, 0), rot=(0, 0, 0), par=None): return obj('q', meshof([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)]), m, par, loc, rot)
def cube(w, d, h, m, par=None, loc=(0, 0, 0), rot=(0, 0, 0), bv=.006): return box(w, d, h, m, par, loc, rot, bv, None)
def text3(s, h, loc=(0, 0, 0), rot=UP, m=None, ext=.01, font_='cp', par=None, al='CENTER', bv=0, gap=1.0):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = str(s); cu.font = bpy.data.fonts.load(font(font_), check_existing=True); cu.size = h; cu.extrude = ext; cu.align_x = al; cu.align_y = 'CENTER'; cu.space_character = gap; cu.bevel_depth = bv; o = bpy.data.objects.new('t', cu); C.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return obj('text', me, m or pale, par, loc, rot)
def width(o): x = [v.co.x for v in o.data.vertices]; return max(x) - min(x) if x else .1
def lamp(kind, loc, tgt, e, sz=1, col=(1, 1, 1), angle=40, blend=.7, par=None):
    l = bpy.data.lights.new('L', kind); l.energy = e; l.color = col
    if kind == 'AREA': l.size = sz
    elif kind == 'SPOT': l.spot_size = math.radians(angle); l.spot_blend = blend; l.shadow_soft_size = sz
    else: l.shadow_soft_size = sz
    o = bpy.data.objects.new('L', l); C.objects.link(o); o.location = loc; o.parent = par
    if tgt is not None: o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def glow(m, fn): GLOWS.append((m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] if hasattr(m, 'node_tree') else m, fn)); return m
def busy(t0, t1, step=12): BUSY.append((float(t0), float(t1), step))
def seen(name, o, t, w, h, base=0): SEEN.append(dict(name=name, o=o, t=float(t), w=w, h=h, base=base))
# ================================================================ movements (they add up)
def rise(o, t, d=1.1, deep=None):
    """comes up out of the map at t"""
    k = deep or o.get('top', .8) + .1
    def f(o, T): a = ss(t, t + d, T); o.location.z -= k * (1 - a); g = 1 if a > .0005 else .001; o.scale = [q * g for q in o.scale]
    _ev(t, 'rise', o.location.x); busy(t, t + d); return _add(o, f)
def sink(o, t, d=1.0):
    """goes back into the map at t"""
    k = o.get('top', .8) + .25
    def f(o, T): a = ss(t, t + d, T); o.location.z -= k * a; g = 1 if a < .9995 else .001; o.scale = [q * g for q in o.scale]
    busy(t, t + d); return _add(o, f)
def glide(o, t0, t1, dx=0, dy=0, dz=0, turn=0):
    """from its place to another, soft at both ends"""
    def f(o, T): a = ss(t0, t1, T); o.location.x += dx * a; o.location.y += dy * a; o.location.z += dz * a; o.rotation_euler.z += math.radians(turn) * a
    busy(t0, t1); return _add(o, f)
def spin(o, deg=12):
    """turns slowly all the time"""
    return _add(o, lambda o, T: setattr(o.rotation_euler, 'z', o.rotation_euler.z + math.radians(deg) * (T - T01[0])))
def tip(o, t0, t1, deg, axis='x'):
    """leans or swings by deg degrees round its axis (x, y or z)"""
    def f(o, T): setattr(o.rotation_euler, axis, getattr(o.rotation_euler, axis) + math.radians(deg) * ss(t0, t1, T))
    busy(t0, t1); return _add(o, f)
def open_(o, t, d=1.8):
    """opens a trunk, a folder, a door, a safe or a book at t"""
    for h, deg, ax in HINGE.get(o.name, []): tip(h, t, t + d, deg, ax)
    if o.name in INNER: glow(INNER[o.name], lambda T: 5 * ss(t + .5, t + d, T)); l = lamp('POINT', (0, 0, o.get('top', .5) * 1.05), None, 0, .1, (1, .55, .22), par=o); GLOWS.append((l.data, lambda T: 26 * ss(t + .4, t + d + .2, T)))
    _ev(t, 'open', o.location.x); return o
HINGE = {}; INNER = {}
# ================================================================ the ground
def _studs(gx, gy, keep):
    v = []; f = []; a6 = [(math.cos(k * math.pi / 3) * .036, math.sin(k * math.pi / 3) * .036) for k in range(6)]
    for x, y in zip(gx[keep], gy[keep]):
        n = len(v); v += [(x + a, y + b, LZ) for a, b in a6] + [(x + a * .8, y + b * .8, LZ + .022) for a, b in a6]; f += [tuple(range(n + 6, n + 12))] + [(n + k, n + (k + 1) % 6, n + 6 + (k + 1) % 6, n + 6 + k) for k in range(6)]
    if v: obj('studs', meshof(v, f), GROUND['stud'])
GROUND = {}; FREE = []   # FREE: circles without studs (under models)
def _base():
    c = THEME[NOW[0]]; GROUND.update(sea=M('sea', c['sea'], .30, noise=.35, nscale=.35), land=M('land', c['land'], .62, noise=.22, nscale=1.3, bumps=.10, bscale=9), stud=M('stud', c['stud'], .5)); quad(160, 110, GROUND['sea'], (0, 6, 0)); quad(220, 70, M('sky', (0, 0, 0), 1, em=1, emcol=c['sky']), (0, 48, 24), UP)
def _plates(polys):
    for p in polys:
        cu = bpy.data.curves.new('l', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = LZ / 2; cu.bevel_depth = .008
        for r in [p.exterior, *p.interiors]:
            q = np.array(r.coords)[:-1]
            if len(q) < 4: continue
            sp = cu.splines.new('POLY'); sp.points.add(len(q) - 1); sp.points.foreach_set('co', np.c_[q, np.zeros(len(q)), np.ones(len(q))].astype(np.float32).ravel()); sp.use_cyclic_u = True
        o = bpy.data.objects.new('l', cu); C.objects.link(o); cu.materials.append(GROUND['land']); o.location = (0, 0, LZ / 2)
def world_map(lon0, lat0, lon1, lat1, width=13):
    """the real map: the part between these corners is `width` units wide with its middle at (0, 0), north = away from the camera. Returns P(lon, lat) -> (x, y)"""
    from shapely.geometry import Polygon, box as bx
    from shapely.ops import unary_union
    from shapely import contains_xy, transform
    lc, ac = (lon0 + lon1) / 2, (lat0 + lat1) / 2; kx = math.cos(math.radians(ac)); s = width / max(.5, (lon1 - lon0) * kx); s = min(s, 11 / max(.4, (lat1 - lat0))) if width == 13 else s
    P = lambda lon, lat: ((lon - lc) * kx * s, (lat - ac) * s); SCALE[0] = s; d = json.load(open(os.path.join(ASSETS, 'land-50m.json'))); sc, tr = d['transform']['scale'], d['transform']['translate']; A = [np.cumsum(np.array(a), 0) * sc + tr for a in d['arcs']]
    wx, wy = 21 / kx / s, 24 / s; win = bx(lc - wx, max(-80, ac - 13 / s), lc + wx, min(84, ac + wy))
    def ring(r):
        o = []
        for k in r: q = A[k] if k >= 0 else A[~k][::-1]; o += list(q if not o else q[1:])
        return o
    L = []; g = d['objects']['land']
    for q in g.get('geometries', [g]):
        for pl in (q['arcs'] if q['type'] == 'MultiPolygon' else [q['arcs']]):
            R = [ring(r) for r in pl]
            if len(R[0]) < 4: continue
            b = np.array(R[0])
            if b[:, 0].max() < win.bounds[0] or b[:, 0].min() > win.bounds[2] or b[:, 1].max() < win.bounds[1] or b[:, 1].min() > win.bounds[3]: continue
            L.append(Polygon(R[0], [r for r in R[1:] if len(r) > 3]).buffer(0).intersection(win))
    u = unary_union([p for p in L if not p.is_empty]) if L else None; G = [p for p in (u.geoms if hasattr(u, 'geoms') else [u]) if p is not None and p.geom_type == 'Polygon' and not p.is_empty]; G = [transform(p, lambda a: np.stack(P(a[:, 0], a[:, 1]), 1)).simplify(.012) for p in G]; G = [p for p in G if p.geom_type == 'Polygon' and p.area > .008]
    _base(); _plates(G); g = .235; gx, gy = np.meshgrid(np.arange(-16, 17, g), np.arange(-11, 17, g * .866)); gx = gx + (np.arange(gx.shape[0])[:, None] % 2) * g / 2; gx, gy = gx.ravel(), gy.ravel(); keep = np.zeros(len(gx), bool)
    for p in G:
        q = p.buffer(-.05)
        if not q.is_empty: keep |= contains_xy(q, gx, gy)
    EXTRA.append(lambda: _studs(gx, gy, keep & _open(gx, gy)))
    for p in G: LINES.append(dict(k='rim', rings=[np.round(np.array(r.coords), 4).tolist() for r in [p.exterior, *p.interiors]]))
    st = next(q for q in (.1, .25, .5, 1, 2, 5, 10, 15, 30) if q * s >= 1.4 or q == 30); _grid([P(lo, 0)[0] for lo in np.arange(math.floor((lc - wx) / st) * st, lc + wx, st)], [P(0, la)[1] for la in np.arange(math.floor((ac - 13 / s) / st) * st, ac + wy, st)]); return P
def _open(gx, gy):
    k = np.ones(len(gx), bool)
    for x, y, r in FREE: k &= np.hypot(gx - x, gy - y) > r
    return k
def _grid(xs, ys): LINES.append(dict(k='grid', xs=[round(float(x), 3) for x in xs if -22 < x < 22], ys=[round(float(y), 3) for y in ys if -13 < y < 24]))
def dark_table(w=15, d=11):
    """no map: a dark raised table with a lit edge, for ideas, work, money, lessons, things without a place"""
    from shapely.geometry import box as bx
    _base(); p = bx(-w / 2 + .5, -3.2 + .5, w / 2 - .5, d - 3.2 - .5).buffer(.5, quad_segs=8); _plates([p]); LINES.append(dict(k='rim', rings=[np.round(np.array(p.exterior.coords), 4).tolist()])); g = .235; gx, gy = np.meshgrid(np.arange(-w / 2 + .25, w / 2 - .2, g), np.arange(-3.0, d - 3.4, g * .866)); gx = gx + (np.arange(gx.shape[0])[:, None] % 2) * g / 2; gx, gy = gx.ravel(), gy.ravel(); EXTRA.append(lambda: _studs(gx, gy, _open(gx, gy) & (gx < w / 2 - .2))); _grid(np.arange(-20, 21, 2), np.arange(-12, 24, 2)); return lambda x, y: (x, y)
# ================================================================ words and numbers
def letters(s, x, y, t, h=.34, turn=0, z=LZ, until=None):
    """block letters that stand up out of the map: a place, a name, a year, a price"""
    e = empty('nm', (x, y, z), (0, 0, math.radians(turn))); o = text3(str(s).upper(), h, (0, 0, h * .40), UP, lettr, h * .10, 'jb', e, bv=h * .012, gap=1.12); e['top'] = h; w = width(o); FREE.append((x, y, min(w / 2, .6))); rise(e, t, 1.0, h * 1.35); seen(str(s), e, t + 1.0, w, h * .9)
    if until: sink(e, until)
    return e
def year(n, t, x=0, y=-3.0, z=4.2, start=None, until=None):
    """the big turning drums: a year or a number (2 to 5 figures) that stops at t. Best as the opening: the camera looks at it at height z, then dives under it. The map stays dark until then"""
    s = str(n); st = str(start if start is not None else max(0, int(n) - 37)).zfill(len(s)); Rd = .78; t0 = T01[0]; DARK[0] = t; root = []
    for k, c in enumerate(s):
        a = int(st[k]); b = int(c); turns = [0, 1, 1, 2, 2][min(4, k + 5 - len(s))]; b += 10 * turns + (10 if b < a and not turns else 0); b = a if (k == 0 and st[0] == s[0]) else b; t1 = max(t0 + .8, t - .55 * (len(s) - 1 - k))
        e = empty('drum', (x + (k - (len(s) - 1) / 2) * 1.12, y, z)); lathe([(0, -.49), (Rd - .05, -.49), (Rd, -.46), (Rd, .46), (Rd - .05, .49), (0, .49)], drumm, e, rot=(0, math.pi / 2, 0), n=60)
        for q in (-1, 1): lathe([(Rd + .004, -.012), (Rd + .016, -.012), (Rd + .016, .012), (Rd + .004, .012)], steel, e, (q * .455, 0, 0), (0, math.pi / 2, 0), n=60)
        for d in range(10): text3(str(d), .86, (0, -Rd + .012, 0), UP, pale, .020, 'cr', empty('h', par=e, rot=(-d * math.pi / 5, 0, 0)), bv=.004)
        def f(o, T, a=a, b=b, t1=t1): q = min(1, max(0, (T - t0 - .1) / (t1 - t0 - .1))); o.rotation_euler = ((a + (b - a) * (1 - (1 - q) ** 2.6)) * math.pi / 5, 0, 0); o.location.z = z + (9 * ss(until, until + 1.4, T) if until else 0)
        _add(e, f); root.append(e)
        if b != a: _ev(t1, 'tick', (k - 1.5))
    busy(t0, t, 4); W_ = len(s) * 1.12; seen(s, root[len(s) // 2], t, W_ * .9, .9, -.45); SEEN[-1]['dx'] = -.56 if len(s) % 2 == 0 else 0
    for dx, dy, dz, e_, c in ((-1.6, -3.6, 2.6, 200, (.80, .90, 1)), (3, 2.4, 2.2, 330, (.45, .68, 1))): l = lamp('AREA', (x + dx, y + dy, z + dz), (x, y, z), 0, 1.3, c); GLOWS.append((l.data, lambda T, e_=e_: e_ * ss(t0, t0 + .9, T) * (1 - (ss(until, until + 1, T) if until else 0))))
    LINES.append(dict(k='rails', c=[x, y, z], x0=W_ / 2 + .3, t0=t - 2, t1=until or 1e9)); return root
# ================================================================ photographs
def _photo(src):
    """a picture as a black-and-white archive photograph: a file of the user, 'footage@12.5', a made one (references/words.md), 'model:clock', or a function of film.py that ends with shoot(...)"""
    os.makedirs(WORK + '/ph', exist_ok=True); name = src if isinstance(src, str) else src.__name__
    if isinstance(src, str) and os.path.exists(os.path.join(PROJECT, src)): code = 'file:' + src; h = str(os.path.getmtime(os.path.join(PROJECT, src)))
    elif isinstance(src, str) and src.startswith('footage@'): code = src; h = ''
    else: code = 'set:' + name; h = '' if isinstance(src, str) else _film.body(FILM_[0], name)
    p = f"{WORK}/ph/{hashlib.sha1((code + h + '1').encode()).hexdigest()[:12]}.png"
    if not os.path.exists(p):
        r = subprocess.run([sys.executable, '-W', 'ignore', '-m', 'engine.shots', code, p], cwd=ROOT, capture_output=True, text=True)
        if not os.path.exists(p): raise SystemExit(f'the photograph {name!r} could not be made:\n' + (r.stdout + r.stderr)[-900:])
    from PIL import Image
    with Image.open(p) as im: return p, im.size[0] / im.size[1]
FILM_ = [None]
def photo(src, x, y, t, caption='', h=1.3, turn=0, link=True):
    """a photograph in a cream frame stands up out of the map at t; a glowing red thread runs from the photograph before it (link=False: no thread)"""
    p, asp = _photo(src); a = math.radians(turn); e = empty('pol', (x, y, LZ + .02), (-.10, 0, a)); w = h * asp; m = .055 * h + .03; b = .20 * h; W_, H_ = w + 2 * m, h + m + b
    cube(W_, .028, H_, cream, e, (0, 0, .06)); quad(w, h, picture(p), (0, -.0155, .06 + b + h / 2), UP, e)
    if caption:
        o = text3(caption, b * .55, (0, -.0165, .06 + b * .56), UP, ink, .0006, 'cp', e); q = width(o)
        if q > w * .98: o.scale = (w * .98 / q,) * 3
    cube(W_ * .5, .16, .06, dark, e, (0, 0, 0), bv=.01); [cube(.05, .07, .075, steel, e, (q * W_ * .2, 0, .02)) for q in (-1, 1)]; e['top'] = H_
    def f(o, T): o.rotation_euler.x -= 1.52 * (1 - settle(t, 1.5, T)); k = max(.001, ss(t - .25, t + .35, T)); o.scale = (k, k, k)
    _add(e, f); _ev(t, 'photo', x); busy(t - .2, t + 1.3); seen(caption or 'photo', e, t + 1.5, W_, H_); PINS.append((e, H_, t, link)); FREE.append((x, y - .2, .35)); e['h'] = h; e['b'] = b; return e
def stamp(ph, s, t, turn=9, z=.62):
    """a red rubber stamp comes down on a photograph (or on a folder, a note) at t"""
    H_ = ph['top']; h = min(.27, H_ * .16); e = empty('st', (0, -.045, H_ * z), (0, 0, 0), ph); q = empty('q', par=e, rot=(0, -math.radians(turn), 0)); o = text3(str(s).upper(), h, (0, 0, 0), UP, red, .006, 'jb', q); w = width(o) + h * .7; H = h * 1.45
    for dz in (-1, 1): cube(w, .012, h * .10, red, q, (0, 0, dz * H / 2 - h * .05), bv=0)
    for dx in (-1, 1): cube(h * .10, .012, H, red, q, (dx * w / 2, 0, -H / 2), bv=0)
    def f(o, T): k = min(1, max(0, (T - t) / .26)); g = .001 if T < t else 1 + 1.5 * (1 - k) ** 2; o.scale = (g, g, g); o.location.y -= .9 * (1 - k) ** 2
    _add(e, f); _ev(t + .2, 'stamp', ph.location.x); SHARP.append(t); busy(t, t + .4, 6); return e
def note(lines, x, y, t, h=1.05, turn=0, head=''):
    """a typed index card: 1 to 5 short lines of what is said"""
    lines = [lines] if isinstance(lines, str) else list(lines); e = empty('note', (x, y, LZ + .02), (-.10, 0, math.radians(turn))); fs = h / (len(lines) + (1.6 if head else .9)) * .62; T_ = [(head.upper(), 'jb', red)] * bool(head) + [(l, 'cp', ink) for l in lines]; O = []
    for i, (l, fo, m) in enumerate(T_): O.append(text3(l, fs, (0, -.018, .06 + h - fs * (1.25 + 1.55 * i)), UP, m, .0006, fo, e, al='LEFT'))
    w = max(width(o) for o in O) + fs * 2.2; cube(w, .026, h, cream, e, (0, 0, .06))
    for o in O: o.location.x = -w / 2 + fs * 1.1
    cube(w * .5, .16, .06, dark, e); e['top'] = h + .06
    def f(o, T): o.rotation_euler.x -= 1.52 * (1 - settle(t, 1.5, T)); k = max(.001, ss(t - .25, t + .35, T)); o.scale = (k, k, k)
    _add(e, f); _ev(t, 'photo', x); busy(t - .2, t + 1.3); seen(lines[0], e, t + 1.5, w, h); FREE.append((x, y - .2, .35)); return e
# ================================================================ glowing red lines
def target(x, y, t, r=.85, high=None, until=None):
    """the red target that closes round a place at t, and the mark that stands over it (high = its foot; None = no mark)"""
    LINES.append(dict(k='target', c=[x, y], t=float(t), r=r, high=high, until=until)); _ev(t + .9, 'lock', x)
    for k in range(3): a = k * 2.1 + .6; l = lamp('POINT', (x + r * 1.1 * math.cos(a), y + r * 1.1 * math.sin(a), LZ + .12), None, 0, .10, (1, .008, .012)); GLOWS.append((l.data, lambda T: 3.2 * ss(t, t + 1, T) * (1 - (ss(until, until + 1, T) if until else 0))))
    FREE.append((x, y, r * .98))
def place(name, x, y, t, what=None, h=.34, r=.85):
    """a place of the map: target, model (rises 0.6 s before t) and its name in block letters in front"""
    if what is not None: what.location.x, what.location.y = x, y; SPOT.get(what.name, [0, 0])[:2] = [x, y]; rise(what, t - .6, 1.4)
    target(x, y, t, r, LZ + (what['top'] if what is not None else .15) + .08); return letters(name, x, y - r * 1.18, t + .4, h) if name else None
def _curve(p, n=400):
    p = np.array(p, float)
    if len(p) == 2: p = np.array([p[0], (p[0] + p[1]) / 2 + np.array([-(p[1] - p[0])[1], (p[1] - p[0])[0]]) * .06, p[1]])
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; c = CubicSpline(u, p, bc_type='natural')(np.linspace(0, u[-1], 2000)); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; g = np.linspace(0, q[-1], n); return np.stack([np.interp(g, q, c[:, k]) for k in (0, 1)], 1), q[-1]
def route(pts, t0, t1, rider=None, z=LZ, track=False, lead=.55):
    """a glowing red dashed way over the map; rider = a train, ship, car, plane or person (or a list: the wagons after the engine) that travels on it from t0 to t1. track=True lays rails. Over the sea z=.02. Returns at(t) -> (x, y) of the front, for the camera"""
    c, L = _curve(pts); on = lambda s: np.array([np.interp(min(max(s, 0), L) / L * 399, np.arange(400), c[:, k]) for k in (0, 1)]); R = [] if rider is None else (rider if isinstance(rider, (list, tuple)) else [rider]); D = []; d = 0
    for i, r in enumerate(R): l = r.get('long', .5) * r.scale.x; D.append(d + l / 2); d += l + .05
    s0 = min(L * .5, d + .05) if R else 0; fly = R and R[0].get('fly', 0)
    def head(T): a = min(1, max(0, (T - t0) / max(.1, t1 - t0))); a = a * a * (3 - 2 * a) * .55 + a * .45; return s0 + (L - (.0 if not R else .12) - s0) * a
    for r, q in zip(R, D):
        def f(o, T, q=q):
            s = head(T) - q; a, b = on(s - .02), on(s + .02); p = on(s); u = (b - a) / max(1e-6, np.hypot(*(b - a))); o.location.x, o.location.y = p; o.location.z = z + .028 + o.location.z * 0 + (fly * math.sin(math.pi * min(1, max(0, s / L))) if fly else 0); o.rotation_euler.z = math.atan2(u[1], u[0])
        ANIM.insert(0, (r, f)); mover(r); rise(r, max(T01[0] - .5, t0 - 1.0), 1.0, .62)
    tt = np.arange(t0 - 1.5, t1 + 1.6, 1 / 12); LINES.append(dict(k='route', pts=np.round(c[::4], 4).tolist(), L=float(L), t0=float(t0), t1=float(t1), z=z + .045, tt=np.round(tt, 3).tolist(), ss=[round(min(L, head(T) + (lead if R else 0)), 4) for T in tt])); busy(t0 - .8, t1, 12)
    if track:
        for s_ in (-1, 1): wire([(p[0] - s_ * .055 * n[1], p[1] + s_ * .055 * n[0], z + .02) for p, n in ((c[k], (lambda d: d / np.hypot(*d))(c[min(k + 1, 399)] - c[max(k - 1, 0)])) for k in range(0, 400, 4))], .009, steel)
        for k in range(int(L / .13)): p, p2 = on(k * .13), on(k * .13 + .02); cube(.03, .19, .018, dark, None, (p[0], p[1], z), (0, 0, math.atan2(*(p2 - p)[::-1])), bv=0)
    FREE.extend((p[0], p[1], .17) for p in c[::8]); rl = empty('rl'); l = lamp('POINT', (0, 0, 0), None, 0, .10, (1, .008, .012), par=rl); GLOWS.append((l.data, lambda T: 9 * ss(t0 - .3, t0 + .5, T) * (1 - ss(t1 - .3, t1 + .5, T)))); _add(rl, lambda o, T: setattr(o, 'location', (*on(head(T) + .25), z + .22))); _ev(t0, 'go', c[0][0]); return lambda T: tuple(on(head(T)))
def thread(a, b, t):
    """a glowing red thread between two things (their tops) or points (x, y, z), from t on"""
    LINES.append(dict(k='thread', a=_pin(a), b=_pin(b), t=float(t)))
def _pin(o): return dict(o=o.name, p=[0, -.15, o['top'] - .045]) if hasattr(o, 'location') else dict(p=list(map(float, o)))
def dots(n, x, y, t0, t1, lost=0, t2=None, cols=None, wide=3.6, z=.45):
    """an upright wall of glowing points that counts n between t0 and t1; then `lost` of them turn red (from t2 on, 1.5 s)"""
    cols = cols or max(5, int(round(math.sqrt(n * 2.4)))); rows = math.ceil(n / cols); g = wide / cols; LINES.append(dict(k='dots', n=int(n), lost=int(lost), c=[x, y, z], cols=cols, g=g, rows=rows, t0=float(t0), t1=float(t1), t2=float(t2 if t2 is not None else t1 + .5))); _ev(t0, 'count', x, 1); e = empty('dots', (x, y, 0)); seen(f'{n} points', e, t1, wide, rows * g, z); return rows * g + z
# ================================================================ models: every one returns an object; rise(...) or place(...) brings it up
def _new(kind, x, y, s, turn, top, long=None, r=None):
    _n[0] += 1; e = empty(f'{kind}{_n[0]}', (x, y, LZ), (0, 0, math.radians(turn)), sc=s); e['top'] = top * s
    if long: e['long'] = long
    if r: q = [x, y, r * s]; FREE.append(q); SPOT[e.name] = q
    return mover(e)
SPOT = {}
def cyl(r, h, m, par, loc=(0, 0, 0), rot=(0, 0, 0), n=24, r2=None): return lathe([(0, 0), (r, 0), (r if r2 is None else r2, h), (0, h)], m, par, loc, rot, n)
def museum(x=0, y=0, s=1, turn=0):
    """a palace with columns: museum, court, bank, parliament, university"""
    e = _new('museum', x, y, s, turn, .73, r=.75); [cube(1.10 - .08 * k, .66 - .08 * k, .035, model, e, (0, 0, .035 * k), bv=.004) for k in range(3)]; cube(.84, .40, .36, dark, e, (0, .03, .105)); [lathe([(.036, 0), (.030, .03), (.026, .05), (.024, .33), (.036, .36), (.036, .38)], model, e, (-.38 + k * .152, -.20, .105), n=16) for k in range(6)]; cube(.92, .52, .05, model, e, (0, 0, .475))
    obj('ped', meshof([(-.47, -.26, .525), (.47, -.26, .525), (0, -.26, .72), (-.47, .26, .525), (.47, .26, .525), (0, .26, .72)], [(0, 1, 2), (5, 4, 3), (1, 4, 5, 2), (3, 0, 2, 5), (0, 3, 4, 1)]), model, e); cube(.12, .02, .24, warm, e, (0, -.175, .105), bv=0)
    for q in (-1, 1): cube(.34, .30, .24, model, e, (q * .60, .06, 0)); [cube(.05, .01, .09, warm, e, (q * .60 + z * .1, -.096, .09), bv=0) for z in (-1, 0, 1)]
    return e
def _wins(e, w, d, h, nx, nz, z0=.12, lit=.6, seed=1):
    r = random.Random(seed)
    for a in range(nx):
        for b in range(nz): cube(w / nx * .45, .012, h / nz * .42, warm if r.random() < lit else dark, e, ((a + .5) / nx * w - w / 2, -d / 2 - .003, z0 + (h - z0) * (b + .28) / nz), bv=0)
def house(x=0, y=0, s=1, turn=0):
    """a small house with a gable roof and lit windows"""
    e = _new('house', x, y, s, turn, .66, r=.45); cube(.62, .46, .36, model, e); obj('roof', meshof([(-.36, -.28, .36), (.36, -.28, .36), (.36, .28, .36), (-.36, .28, .36), (-.36, 0, .62), (.36, 0, .62)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)]), dark, e); cube(.10, .014, .20, dark, e, (0, -.232, 0), bv=0); [cube(.10, .014, .10, warm, e, (q * .19, -.232, .14), bv=0) for q in (-1, 1)]; cube(.07, .07, .2, model, e, (.2, .1, .45)); return e
def flat_house(x=0, y=0, s=1, turn=0, seed=1):
    """a house of East Africa, Arabia or an old town: flat roof with a low wall"""
    r = random.Random(seed); h = .42 + .22 * r.random(); e = _new('flat', x, y, s, turn, h + .06, r=.42); cube(.60, .50, h, model, e); [cube(.62, .03, .05, model, e, (0, q * .25, h), bv=0) for q in (-1, 1)]; [cube(.03, .5, .05, model, e, (q * .30, 0, h), bv=0) for q in (-1, 1)]; cube(.10, .014, .20, dark, e, (-.1, -.252, 0), bv=0); [cube(.07, .014, .09, warm, e, (q, -.252, h * .62), bv=0) for q in (-.2, .05, .2)]; return e
def town(pts, t, s=.9, seed=1, kind='flat'):
    """houses that come up one after the other from t: [(x, y), ...]; kind = flat | gable | tall"""
    out = []
    for i, (x, y) in enumerate(pts): q = random.Random(seed * 31 + i); o = {'flat': lambda: flat_house(x, y, s * q.uniform(.85, 1.15), q.uniform(-14, 14), seed * 7 + i), 'gable': lambda: house(x, y, s * q.uniform(.85, 1.1), q.uniform(-14, 14)), 'tall': lambda: block(x, y, s * .8, q.uniform(-6, 6), q.randint(5, 10), seed * 7 + i)}[kind](); rise(o, t + .16 * i, 1.0); out.append(o)
    return out
def block(x=0, y=0, s=1, turn=0, floors=7, seed=1):
    """a tall building of today: office, ministry, hotel, bank"""
    h = .16 * floors + .1; e = _new('block', x, y, s, turn, h + .05, r=.42); cube(.56, .46, h, model, e); _wins(e, .52, .46, h, 4, floors, .06, .6, seed); cube(.3, .2, .05, dark, e, (0, 0, h)); return e
def mosque(x=0, y=0, s=1, turn=0):
    """a mosque: dome and minaret"""
    e = _new('mosque', x, y, s, turn, 1.45, r=.6); cube(.80, .60, .36, model, e); lathe([(.25, 0), (.27, .06), (.27, .14), (.21, .27), (.10, .35), (0, .39)], model, e, (0, 0, .36), n=32); lathe([(.006, 0), (.006, .12), (0, .13)], brass, e, (0, 0, .74), n=8); lathe([(.07, 0), (.062, .85), (.085, .87), (.085, .92), (.05, .93), (.05, 1.10), (.06, 1.12), (.03, 1.24), (0, 1.34)], model, e, (.52, .15, 0), n=20)
    for q in (-1, 0, 1): poly([(-.06, 0), (.06, 0), (.06, .15)] + [(.06 * math.cos(a), .15 + .07 * math.sin(a)) for a in np.linspace(.3, math.pi - .3, 7)] + [(-.06, .15)], .02, warm if q == 0 else dark, e, (q * .24, -.30, .03))
    return e
def tower(x=0, y=0, s=1, turn=0):
    """a round stone tower: fort, lighthouse, prison"""
    e = _new('tower', x, y, s, turn, 1.02, r=.4); lathe([(.30, 0), (.25, .75), (.30, .80), (.30, .92), (.24, .92), (.24, .84), (0, .84)], model, e, n=32); [cube(.07, .05, .08, model, e, (.27 * math.cos(a), .27 * math.sin(a), .92), (0, 0, a + math.pi / 2)) for a in np.arange(0, 6.2, .628)]; [cube(.05, .03, .12, warm if z > .4 else dark, e, (0, -.27 + (.02 if z > .4 else -.02), z), bv=0) for z in (.06, .5)]; return e
def factory(x=0, y=0, s=1, turn=0):
    """a factory with two chimneys: work, industry"""
    e = _new('factory', x, y, s, turn, .98, r=.65); cube(1.0, .5, .34, model, e); [obj('saw', meshof([(-.16, -.25, 0), (.16, -.25, 0), (.16, .25, 0), (-.16, .25, 0), (-.16, -.25, .16), (-.16, .25, .16)], [(0, 1, 4), (3, 5, 2), (1, 2, 5, 4), (0, 4, 5, 3)]), dark, e, (-.33 + k * .33, 0, .34)) for k in range(3)]; [cyl(.055, .58, model, e, (.25 + q * .17, .12, .36), r2=.042) for q in (0, 1)]; _wins(e, .9, .5, .34, 6, 1, .06, .8); return e
def _wheels(e, xs, r=.035, w=.062): [lathe([(0, 0), (r, 0), (r, .012), (0, .012)], steel, e, (x, q * w + (.006 if q < 0 else -.006), r + .02), UP, n=16) for x in xs for q in (-1, 1)]
def train(n=2, s=1.35):
    """a steam engine with n wagons, for route(..., rider=train(2), track=True)"""
    e = _new('loco', 0, 0, s, 0, .32, .55); cube(.50, .13, .03, dark, e, (0, 0, .055), bv=.004); lathe([(0, 0), (.055, .0), (.062, .012), (.062, .30), (0, .30)], model, e, (.245, 0, .155), (0, -math.pi / 2, 0), n=28); cube(.15, .145, .17, model, e, (-.16, 0, .085)); cube(.19, .17, .018, dark, e, (-.16, 0, .255), bv=.004); lathe([(.018, 0), (.018, .06), (.028, .085), (.028, .095), (0, .095)], dark, e, (.18, 0, .21), n=16); lathe([(.024, 0), (.020, .03), (0, .042)], brass, e, (.06, 0, .212), n=16); lathe([(0, 0), (.018, 0), (.018, .02), (0, .022)], lamp_, e, (.25, 0, .165), (0, math.pi / 2, 0), n=16); [lathe([(.063, 0), (.066, 0), (.066, .012), (.063, .012)], brass, e, (x, 0, .155), (0, math.pi / 2, 0), n=28) for x in (-.02, .09, .2)]; _wheels(e, (-.17, -.06, .05, .16)); L = [e]
    for _ in range(n): e = _new('wagon', 0, 0, s, 0, .26, .54); cube(.52, .135, .03, dark, e, (0, 0, .055), bv=.004); cube(.50, .14, .13, model, e, (0, 0, .085)); lathe([(0, 0), (.076, 0), (.076, .51), (0, .51)], dark, e, (.255, 0, .185), (0, -math.pi / 2, 0), n=24); [cube(.055, .146, .055, warm, e, (-.20 + k * .1, 0, .125), bv=0) for k in range(5)]; _wheels(e, (-.19, -.11, .11, .19)); L.append(e)
    return L
def _hull(e, L, B, H, m, z=0):
    xs = np.linspace(-1, 1, 15); v = []; f = []
    for x in xs: b = B / 2 * (1 - max(0, x) ** 2.6) * (1 - .35 * max(0, -x) ** 3); sh = .22 * H * x * x; v += [(x * L / 2, -b * .55, z), (x * L / 2 * 1.03, -b, z + H + sh), (x * L / 2 * 1.03, b, z + H + sh), (x * L / 2, b * .55, z)]
    for i in range(14): a = i * 4; f += [(a + k, a + 4 + k, a + 4 + (k + 1) % 4, a + (k + 1) % 4) for k in range(4)]
    f += [(0, 1, 2, 3), (59, 58, 57, 56)]; return obj('hull', meshof(v, f), m, e)
def ship(x=0, y=0, s=1, turn=0, kind='steam'):
    """kind = steam (a steamship) | cargo (containers) | dhow (one slanting sail)"""
    e = _new('ship', x, y, s, turn, {'steam': .75, 'cargo': .55, 'dhow': 1.05}[kind], 1.25)
    if kind == 'dhow':
        _hull(e, 1.0, .30, .16, leather); cyl(.014, .95, model, e, (.05, 0, .1), n=10); sl = [(-.52, .22), (.50, .16), (.02, 1.02)]; v = []; f = []
        for i in range(9):
            for j in range(9): a, b = i / 8, j / 8; p = np.array(sl[0]) * (1 - a) * (1 - b) + np.array(sl[1]) * a * (1 - b) + np.array(sl[2]) * b; v.append((p[0], -.20 * math.sin(math.pi * a) * (1 - b) ** .5 * math.sin(math.pi * min(1, b + .25)), p[1]))
        for i in range(8):
            for j in range(8): k = i * 9 + j; f.append((k, k + 9, k + 10, k + 1))
        smooth(obj('sail', meshof(v, f), cream, e)); return e
    _hull(e, 1.25, .30, .17, dark); _hull(e, 1.27, .305, .02, red, .035)
    if kind == 'cargo':
        r = random.Random(4); cube(.16, .24, .26, model, e, (-.45, 0, .18)); [cube(.15, .07, .062, [model, red, dark, steel][r.randrange(4)], e, (-.24 + i * .16, -.08 + j * .08, .19 + k * .065), bv=0) for i in range(5) for j in range(3) for k in range(r.randint(2, 4))]; return e
    cube(.74, .20, .08, model, e, (-.03, 0, .19)); cube(.52, .17, .07, model, e, (-.05, 0, .27)); [cube(.025, .204, .025, warm, e, (-.36 + k * .06, 0, .215), bv=0) for k in range(12)]; [lathe([(.042, 0), (.038, .24), (.030, .24), (0, .2)], red if q else red, e, (-.19 + q * .17, 0, .34), (0, -.10, 0), n=20) for q in range(3)]; [cyl(.007, .5, steel, e, (q, 0, .2), n=8) for q in (-.42, .42)]; return e
def car(x=0, y=0, s=1, turn=0, kind='car'):
    """kind = car | truck | bus"""
    e = _new('car', x, y, s, turn, {'car': .24, 'truck': .36, 'bus': .36}[kind], {'car': .5, 'truck': .78, 'bus': .8}[kind]); L = {'car': .5, 'truck': .78, 'bus': .8}[kind]
    if kind == 'car': poly([(-.25, .06), (.25, .06), (.25, .13), (.14, .15), (.07, .22), (-.13, .22), (-.20, .15), (-.25, .14)], .20, model, e); poly([(.12, .15), (.06, .21), (-.12, .21), (-.17, .15)], .204, dark, e)
    elif kind == 'bus': cube(.8, .22, .26, model, e, (0, 0, .07)); [cube(.085, .226, .09, warm, e, (-.32 + k * .115, 0, .19), bv=0) for k in range(6)]
    else: cube(.52, .24, .24, model, e, (-.13, 0, .10)); cube(.20, .22, .22, dark, e, (.27, 0, .07)); cube(.02, .18, .08, steel, e, (.365, 0, .18), bv=0)
    [cube(.012, .035, .03, lamp_, e, (L / 2, q * .07, .10), bv=0) for q in (-1, 1)]; _wheels(e, (-L * .3, L * .3), .05, .10); return e
def plane(x=0, y=0, s=1, turn=0, high=1.3):
    """an aeroplane; on a route it flies in a bow, `high` units above the map in the middle"""
    e = _new('plane', x, y, s, turn, .3, .9); e['fly'] = high; lathe([(0, 0), (.03, .02), (.055, .10), (.058, .55), (.03, .82), (.01, .90), (0, .90)], model, e, (.45, 0, .12), (0, -math.pi / 2, 0), n=24); [obj('wing', meshof([(.12, 0, 0), (-.10, 0, 0), (-.26, q * .52, .03), (-.18, q * .52, .03), (.12, 0, .016), (-.10, 0, .016), (-.26, q * .52, .036), (-.18, q * .52, .036)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7)]), dark, e, (.05, 0, .10)) for q in (-1, 1)]; [cyl(.026, .11, steel, e, (.09, q * .2, .085), (0, -math.pi / 2, 0), n=16) for q in (-1, 1)]; poly([(-.30, .15), (-.43, .32), (-.36, .32), (-.20, .16)], .014, red, e); [obj('tw', meshof([(-.32, 0, .15), (-.42, 0, .15), (-.47, q * .17, .16), (-.41, q * .17, .16)], [(0, 1, 2, 3)]), dark, e) for q in (-1, 1)]; [cube(.02, .118, .02, lamp_, e, (-.22 + k * .06, 0, .13), bv=0) for k in range(9)]; return e
def figure(x=0, y=0, s=1, turn=0, kind='man', m=None):
    """a standing figure without a face, about .9 high: kind = man | hat (long coat and hat, old times) | woman (long dress and headscarf) | child"""
    h = .9 * s * (.68 if kind == 'child' else 1); e = _new('person', x, y, 1, turn, h, .25, .22); m = m or model; k = h
    if kind == 'woman': lathe([(.0, 0), (.17, 0), (.155, .20), (.125, .48), (.115, .62), (.125, .70), (.10, .79), (.075, .83), (.082, .90), (.070, .965), (.03, .995), (0, 1.0)], m, e, n=28).scale = (k, k * .72, k)
    else:
        lathe([(.0, .30), (.115, .30), (.105, .52), (.125, .70), (.120, .78), (.05, .835), (.035, .86), (0, .86)] if kind != 'hat' else [(0, .20), (.15, .20), (.125, .50), (.135, .72), (.125, .79), (.05, .84), (.035, .86), (0, .86)], m, e, n=28).scale = (k, k * .62, k); [lathe([(0, 0), (.040, 0), (.048, .34), (0, .34)], m, e, (q * .052 * k, 0, 0), n=14).__setattr__('scale', (k, k, k)) for q in (-1, 1)]; [lathe([(0, 0), (.028, .01), (.034, .36), (0, .38)], m, e, (q * .122 * k, 0, .42 * k), (0, -q * .03, 0), n=12).__setattr__('scale', (k, k, k)) for q in (-1, 1)]; lathe([(0, .845), (.045, .87), (.056, .92), (.048, .97), (.02, .997), (0, 1.0)], m, e, n=20).scale = (k, k, k)
        if kind == 'hat': lathe([(0, .955), (.10, .955), (.10, .965), (.062, .97), (.058, 1.03), (0, 1.04)], m, e, n=24).scale = (k, k, k)
    return e
def crowd(pts, t, s=.75, seed=3, women=.4):
    """people who come up one after the other from t: [(x, y), ...]"""
    r = random.Random(seed); out = []
    for i, (x, y) in enumerate(pts): o = figure(x, y, s * r.uniform(.92, 1.05), r.uniform(-40, 40), 'woman' if r.random() < women else 'man', [dark, model, steel][r.randrange(2)]); rise(o, t + .09 * i, .9); out.append(o)
    return out
def trunk(x=0, y=0, s=.52, turn=16):
    """a leather trunk; open_(o, t) lifts the lid and light comes out"""
    e = _new('trunk', x, y, s, turn, .82, r=1.1); cube(2.0, 1.05, .05, leather, e); [cube(2.0, .05, .70, leather, e, (0, q * .52, 0)) for q in (-1, 1)]; [cube(.05, 1.05, .70, leather, e, (q * .98, 0, 0)) for q in (-1, 1)]; [cube(.14, .04, .2, brass, e, (q, -.555, .42)) for q in (-.65, .65)]; [cube(.06, .03, .70, brass, e, (q, -.555, 0)) for q in (-.35, .35)]; w = M('inner', (1, .62, .28), .5, emcol=(1, .50, .18)); cube(1.8, .9, .02, w, e, (0, 0, .30), bv=0); H = empty(e.name + 'lid', (0, .53, .71), par=e); cube(2.04, 1.08, .09, leather, H, (0, -.53, 0)); [cube(.06, 1.10, .10, brass, H, (q, -.53, .0)) for q in (-.35, .35)]; HINGE[e.name] = [(H, -106, 'x')]; INNER[e.name] = w; return e
def folder(x=0, y=0, s=1, turn=0, title=''):
    """a case folder lying on the map with papers in it, title on its cover; open_(o, t)"""
    k = M('manila', (.50, .36, .18), .75, noise=.1, bumps=.06); e = _new('folder', x, y, s, turn, .14, r=.8); cube(1.5, 1.1, .02, k, e); [cube(1.36, .96, .008, cream, e, (.01 * (i % 3), .01 * (i % 2), .022 + .009 * i), (0, 0, .012 * (i % 3 - 1)), bv=0) for i in range(6)]; [cube(.9 - .25 * (i % 3), .02, .002, ink, e, (-.15, .32 - i * .11, .078), bv=0) for i in range(6)]; H = empty(e.name + 'c', (-.75, 0, .082), par=e); cube(1.5, 1.1, .016, k, H, (.75, 0, 0)); cube(.36, .10, .016, k, H, (1.1, .59, 0))
    if title: o = text3(title.upper(), .15, (.75, 0, .018), (0, 0, 0), ink, .001, 'jb', H); w = width(o); o.scale = (min(1, 1.25 / w),) * 3
    HINGE[e.name] = [(H, -168, 'y')]; return e
def book(x=0, y=0, s=1, turn=0):
    """an open book"""
    e = _new('book', x, y, s, turn, .16, r=.7); cube(1.34, .92, .02, leather, e)
    for q in (-1, 1): v = [(q * a * .64, b * .43, .02 + .09 * math.sin(math.pi * min(1, a * 1.1 + .06)) ** .6 * (1 - a * .55)) for a in np.linspace(0, 1, 12) for b in (-1, 1)]; smooth(obj('pg', meshof(v, [((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if q < 0 else (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)) for i in range(11)]), cream, e)); [cube(.42 - .1 * (j % 3), .014, .002, ink, e, (q * .33, .30 - j * .095, .108), (0, q * .05, 0), bv=0) for j in range(7)]
    return e
def clock(x=0, y=0, s=1, turn=0, t0=None, t1=None, hours=3):
    """a round standing clock; its hands run `hours` hours between t0 and t1"""
    e = _new('clock', x, y, s, turn, 1.12, r=.45); lathe([(0, 0), (.52, 0), (.55, .03), (.55, .10), (.50, .10), (.50, .06), (0, .06)], steel, e, (0, .05, .57), UP, n=56); lathe([(0, 0), (.50, 0), (.50, .004), (0, .004)], pale, e, (0, -.01, .57), UP, n=56); [cube(.018 if k % 3 else .034, .008, .07, ink, empty('h', (0, -.018, .57), (0, k * math.pi / 6, 0), e), (0, 0, .39), bv=0) for k in range(12)]; cube(.44, .26, .05, dark, e)
    for L, w, m, k in ((.27, .034, ink, 1 / 12), (.40, .022, ink, 1), (.43, .010, red, 0)):
        h = empty(f'{e.name}h{L}', (0, -.03 - L * .02, .57), (0, .6 if k < .5 else 0, 0), e); cube(w, .008, L, m, h, (0, 0, -.05), bv=0)
        if t0 is not None: sp = hours * 2 * math.pi * k if k else math.pi / 30 * (t1 - t0); _add(h, lambda o, T, sp=sp, k=k: setattr(o.rotation_euler, 'y', o.rotation_euler.y + sp * (ss(t0, t1, T) if k else min(1, max(0, (T - t0) / (t1 - t0))))))
    if t0 is not None: busy(t0, t1, 12)
    return e
def coins(x=0, y=0, s=1, n=9, stacks=3, seed=2):
    """stacks of coins"""
    r = random.Random(seed); e = _new('coins', x, y, s, 0, n * .042 + .03, r=.4)
    for k in range(stacks):
        a = k * 2.1; q = max(2, int(n * (1 - .32 * k)))
        for i in range(q): lathe([(0, 0), (.145, 0), (.15, .006), (.15, .030), (.145, .036), (0, .036)], brass, e, (.20 * math.cos(a) * (stacks > 1) + r.uniform(-.01, .01), .19 * math.sin(a) * (stacks > 1) + r.uniform(-.01, .01), i * .040), n=28)
    return e
def bars(values, x, y, t, names=(), wide=.5, high=1.7, gap=.18, last_red=True):
    """standing columns that grow one after the other: numbers that are said"""
    mx = max(values); out = []
    for i, v in enumerate(values):
        h = max(.05, high * v / mx); px = x + (i - (len(values) - 1) / 2) * (wide + gap); e = _new('bar', px, y, 1, 0, h, r=wide * .6); cube(wide, wide * .7, h, red if last_red and i == len(values) - 1 else model, e); rise(e, t + .45 * i, 1.3, h + .05)
        if i < len(names): letters(names[i], px, y - wide * .8, t + .45 * i + .4, min(.2, wide * 1.3 / max(1, len(str(names[i]))) / .7))
        out.append(e)
    return out
def scales(x=0, y=0, s=1, turn=0, t0=None, t1=None, deg=14):
    """a pair of scales: justice, a choice; tips by deg between t0 and t1"""
    e = _new('scales', x, y, s, turn, 1.1, r=.4); lathe([(0, 0), (.22, 0), (.22, .04), (.05, .07), (.025, .12), (.022, 1.0), (.04, 1.03), (0, 1.07)], brass, e, n=24); b = empty(e.name + 'b', (0, 0, .96), par=e); cube(1.0, .03, .035, brass, b, (0, 0, -.017))
    for q in (-1, 1): p = empty(f'{e.name}p{q}', (q * .48, 0, 0), par=b); [wire([(0, 0, 0), (.17 * math.cos(a), .17 * math.sin(a), -.42)], .005, steel, p) for a in (.5, 2.6, 4.7)]; lathe([(0, -.46), (.10, -.455), (.19, -.42), (.185, -.415), (0, -.445)], brass, p, n=28); (t0 is not None) and _add(p, lambda o, T: setattr(o.rotation_euler, 'y', o.rotation_euler.y - math.radians(deg) * ss(t0, t1, T)))
    if t0 is not None: tip(b, t0, t1, deg, 'y')
    return e
def gavel(x=0, y=0, s=1, turn=-25, t=None):
    """the hammer of a judge; strikes at t"""
    e = _new('gavel', x, y, s, turn, .5, r=.6); lathe([(0, 0), (.24, 0), (.24, .05), (.21, .08), (0, .08)], leather, e, n=32); h = empty(e.name + 'h', (.75, 0, .13), (0, .35, 0), e); cyl(.026, .75, leather, h, (0, 0, .07), (0, -math.pi / 2, 0), n=16); lathe([(0, -.19), (.10, -.19), (.11, -.15), (.085, -.10), (.085, .10), (.11, .15), (.10, .19), (0, .19)], leather, h, (-.74, 0, .07), n=28)
    if t is not None: _add(h, lambda o, T: setattr(o.rotation_euler, 'y', o.rotation_euler.y - .38 * ss(t - .28, t, T) + .06 * ss(t + .05, t + .5, T))); _ev(t, 'stamp', x); busy(t - .3, t + .5, 6)
    return e
def lock(x=0, y=0, s=1, turn=0, t=None):
    """a padlock; opens at t"""
    e = _new('lock', x, y, s, turn, .98, r=.4); cube(.62, .24, .52, brass, e, bv=.03); sh = empty(e.name + 's', (0, 0, .5), par=e); wire([(-.20, 0, -.1), (-.20, 0, .20)] + [(-.20 * math.cos(a), 0, .20 + .20 * math.sin(a)) for a in np.linspace(0, math.pi, 14)] + [(.20, 0, .20), (.20, 0, .02 if t else -.1)], .045, steel, sh); cyl(.055, .02, black, e, (0, -.12, .28), UP, n=20); cube(.03, .02, .13, black, e, (0, -.122, .13), bv=0)
    if t is not None: _add(sh, lambda o, T: setattr(o.location, 'z', o.location.z + .14 * ss(t, t + .6, T))); busy(t, t + .7); _ev(t, 'open', x)
    return e
def phone(x=0, y=0, s=1, turn=0, text='', image=None):
    """a standing phone with a lit screen: a picture (image=path) or a short word on it"""
    e = _new('phone', x, y, s, turn, 1.2, r=.4); cube(.58, .05, 1.16, black, e, (0, 0, .03), bv=.03); w = M('screen', (.02, .03, .06), .3, em=.9, emcol=(.10, .20, .42)); quad(.52, 1.06, picture(os.path.join(PROJECT, image)) if image else w, (0, -.027, .61), UP, e); cube(.36, .24, .04, dark, e)
    if text: o = text3(text, .16, (0, -.03, .66), UP, lettr, .002, 'jb', e); o.scale = (min(1, .46 / width(o)),) * 3
    return e
def laptop(x=0, y=0, s=1, turn=0, text=''):
    """an open laptop with a lit screen"""
    e = _new('laptop', x, y, s, turn, .75, r=.55); cube(1.0, .66, .03, steel, e); [cube(.055, .045, .008, black, e, (-.40 + a * .073, .18 - b * .085, .03), bv=0) for a in range(12) for b in range(4)]; H = empty('h', (0, .32, .03), (-.24, 0, 0), e); cube(1.0, .03, .66, steel, H); quad(.92, .58, M('screen', (.02, .03, .06), .3, em=.9, emcol=(.10, .20, .42)), (0, -.017, .34), UP, H)
    if text: o = text3(text, .15, (0, -.02, .34), UP, lettr, .002, 'jb', H); o.scale = (min(1, .8 / width(o)),) * 3
    return e
def photo_camera(x=0, y=0, s=1, turn=0):
    """an old photo camera"""
    e = _new('cam', x, y, s, turn, .62, r=.4); cube(.72, .28, .44, leather, e); cube(.72, .28, .05, steel, e, (0, 0, .44)); lathe([(0, 0), (.17, 0), (.17, .10), (.15, .10), (.15, .22), (.13, .22), (.11, .16), (0, .16)], steel, e, (0, -.14, .23), UP, n=36); lathe([(0, 0), (.11, 0), (.09, .02), (0, .03)], black, e, (0, -.30, .23), UP, n=28); cube(.16, .1, .06, black, e, (0, 0, .49)); cyl(.04, .04, brass, e, (.25, 0, .49), n=20); return e
def bulb(x=0, y=0, s=1, turn=0, t=None):
    """a light bulb; comes on at t (an idea, electricity)"""
    e = _new('bulb', x, y, s, turn, 1.0, r=.35); g = M('glass', (1, .86, .62), .2, em=.05, emcol=(1, .66, .32)); lathe([(0, 0), (.16, 0), (.16, .05), (.10, .07), (.10, .27), (.12, .30)], steel, e, n=28); lathe([(.10, .29), (.13, .36), (.25, .55), (.27, .68), (.22, .84), (.12, .94), (0, .97)], g, e, n=36); l = lamp('POINT', (0, 0, 1.1), None, 0, .2, (1, .66, .34), par=e); glow(g, lambda T: .05 + 2.6 * (1 if t is None else ss(t, t + .7, T))); GLOWS.append((l.data, lambda T: 40 * (1 if t is None else ss(t, t + .7, T)))); return e
def tree(x=0, y=0, s=1, turn=0, kind='tree'):
    """kind = tree | palm | acacia"""
    e = _new('tree', x, y, s, turn, 1.0, r=.3)
    if kind == 'palm':
        wire([(0, 0, 0), (.04, 0, .35), (.10, 0, .65), (.18, 0, .88)], .028, leather, e, True)
        for k in range(9): a = k * .698; v = []; f = []; [v.extend([(q * .42 * math.cos(a) - w * math.sin(a), q * .42 * math.sin(a) + w * math.cos(a), .10 * math.sin(q * 2.2) - .20 * q * q) for w in (-.045 * math.sin(math.pi * (q * .9 + .08)), .045 * math.sin(math.pi * (q * .9 + .08)))]) for q in np.linspace(0, 1, 8)]; f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(7)]; obj('leaf', meshof(v, f), green, e, (.18, 0, .88))
    elif kind == 'acacia': wire([(0, 0, 0), (.02, 0, .5)], .035, leather, e); [wire([(.02, 0, .45), (q * .3, .1 * q, .78)], .016, leather, e) for q in (-1, .2, 1)]; [lathe([(0, 0), (.30, .02), (.38, .07), (.22, .12), (0, .14)], green, e, (q * .26, .08 * q, .76 + .03 * abs(q)), n=20) for q in (-1, .1, 1)]
    else: cyl(.035, .4, leather, e, n=12); [lathe([(0, 0), (.15, .02), (.24, .12), (.25, .22), (.16, .36), (0, .42)], green, e, p, n=20) for p in ((0, 0, .34), (.14, .05, .42), (-.13, -.04, .46), (0, .02, .56))]
    return e
def mountain(x=0, y=0, s=1, turn=0, seed=1, snow=True):
    """a mountain"""
    from mathutils import noise as N
    e = _new('mount', x, y, s, turn, 1.0, r=.95); n = 44; v = []; f = []; h = []
    for j in range(n):
        for i in range(n): a, b = i / (n - 1) * 2 - 1, j / (n - 1) * 2 - 1; r = math.hypot(a, b); k = max(0, 1 - r) ** 1.15; q = k * (1 + .55 * N.fractal((a * 2.2 + seed, b * 2.2, seed), 1, 2, 5)); v.append((a, b, max(-.02, q))); h.append(q)
    top = max(h); v = [(a, b, c / top) for a, b, c in v]
    for j in range(n - 1):
        for i in range(n - 1): k = j * n + i; f.append((k, k + 1, k + n + 1, k + n))
    o = obj('mt', meshof(v, f), [model, pale], e)
    for p in o.data.polygons: p.material_index = 1 if snow and p.center.z > .70 else 0
    return e
def door(x=0, y=0, s=1, turn=0):
    """a door in its frame, light behind it; open_(o, t)"""
    e = _new('door', x, y, s, turn, 1.35, r=.5); [cube(.09, .14, 1.3, model, e, (q * .42, 0, 0)) for q in (-1, 1)]; cube(.93, .14, .09, model, e, (0, 0, 1.26)); w = M('inner', (1, .7, .4), .5, emcol=(1, .60, .28)); quad(.78, 1.26, w, (0, .06, .63), UP, e); H = empty(e.name + 'd', (-.37, -.02, 0), par=e); cube(.75, .05, 1.25, dark, H, (.375, 0, 0)); [cube(.50, .02, .42, model, H, (.375, -.03, z)) for z in (.12, .70)]; lathe([(0, 0), (.03, 0), (.035, .04), (0, .06)], brass, H, (.68, -.03, .62), UP, n=16); HINGE[e.name] = [(H, -100, 'z')]; INNER[e.name] = w; return e
def ladder(x=0, y=0, s=1, turn=0, lean=14):
    """a ladder: effort, steps"""
    e = _new('ladder', x, y, s, turn, 1.6, r=.35); H = empty('h', (0, 0, 0), (-math.radians(lean), 0, 0), e); [cube(.05, .05, 1.6, model, H, (q * .2, 0, 0)) for q in (-1, 1)]; [cube(.4, .03, .03, steel, H, (0, 0, .15 + k * .19)) for k in range(8)]; return e
def hourglass(x=0, y=0, s=1, turn=0):
    """a sand glass: time runs out"""
    e = _new('hour', x, y, s, turn, 1.0, r=.35); [lathe([(0, 0), (.27, 0), (.27, .05), (0, .05)], brass, e, (0, 0, z), n=32) for z in (0, .92)]; [cyl(.016, .9, brass, e, (.23 * math.cos(a), .23 * math.sin(a), .03), n=10) for a in (.5, 2.6, 4.7)]; lathe([(0, .05), (.20, .06), (.20, .22), (.06, .42), (.018, .48), (.018, .50), (.06, .56), (.20, .76), (.20, .91), (0, .92)], M('gl', (.55, .66, .8), .1, coat=.6), e, n=32); lathe([(0, .055), (.205, .06), (.205, .12), (.08, .26), (0, .30)], M('sand', (.95, .66, .30), .8, em=.5, emcol=(1, .6, .25)), e, n=28); return e
def cup(x=0, y=0, s=1, turn=0):
    """a trophy: victory, success"""
    e = _new('cup', x, y, s, turn, 1.0, r=.35); cube(.36, .36, .16, leather, e); lathe([(.14, .16), (.14, .19), (.04, .25), (.03, .40), (.08, .46), (.23, .62), (.27, .80), (.27, .97), (.25, .97), (.24, .80), (0, .55)], brass, e, n=36); [wire([(q * .26, 0, .90)] + [(q * (.26 + .15 * math.sin(a)), 0, .76 + .14 * math.cos(a)) for a in np.linspace(0, math.pi, 10)] + [(q * .22, 0, .62)], .02, brass, e) for q in (-1, 1)]; return e
def envelope(x=0, y=0, s=1, turn=0):
    """a standing letter with a red seal"""
    e = _new('env', x, y, s, turn, .72, r=.45); cube(1.0, .04, .66, cream, e, (0, 0, .04)); [wire([(q * .48, -.022, .67), (0, -.024, .36)], .006, dark, e) for q in (-1, 1)]; lathe([(0, 0), (.09, 0), (.085, .02), (0, .025)], red, e, (0, -.022, .36), UP, n=24); cube(.5, .16, .05, dark, e); return e
def flagpole(x=0, y=0, s=1, turn=0, m=None):
    """a flag on a pole (plain red; no real flags are drawn)"""
    e = _new('flag', x, y, s, turn, 1.3, r=.2); cyl(.018, 1.3, steel, e, n=12); v = [(.02 + a * .62, .05 * math.sin(a * 7) * a, .84 + b * .40) for a in np.linspace(0, 1, 16) for b in (0, 1)]; smooth(obj('fl', meshof(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(15)]), m or red, e)); return e
# ================================================================ camera, light, end
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); C.objects.link(cam); S.camera = cam; cd.sensor_fit = 'HORIZONTAL'
def camera(keys, lens=None):
    """one flight without a stop: [(t, (x, y, z) where the camera is, (x, y, z) what it looks at), ...]; begin before the scene and end after it"""
    CAMK[:] = sorted([(float(t), *map(float, p), *map(float, q)) for t, p, q, *_ in keys]); cd.lens = lens or (50 if PORTRAIT[0] else 34)
def finish(t0, t1):
    for f in EXTRA: f()
    c = THEME[NOW[0]]['light']; d = DARK[0]; up = (lambda T: 1.) if d is None else (lambda T: .10 + .90 * ss(d - .2, d + 3.0, T)); K = lamp('AREA', (-9, 13, 10), (0, 0, 0), 0, 7, c); K2 = lamp('AREA', (8, -9, 9), (0, 0, 0), 0, 6, c); GLOWS.extend([(K.data, lambda T: 1700 * up(T)), (K2.data, lambda T: 1050 * up(T))])
    if len(CAMK) < 2: raise SystemExit('the scene has no camera([...])')
    Kc = np.array(CAMK); tt = np.arange(t0 - .9, t1 + .9, 1 / 48); q = np.clip(tt, Kc[0, 0], Kc[-1, 0]); P = (.5 * CubicSpline(Kc[:, 0], Kc[:, 1:], bc_type='natural')(q) + .5 * PchipInterpolator(Kc[:, 0], Kc[:, 1:])(q)) if len(Kc) > 2 else PchipInterpolator(Kc[:, 0], Kc[:, 1:])(q); P = gaussian_filter1d(P, sigma=20, axis=0, mode='nearest'); CAMP.update(tt=tt, P=P)
    ey = empty('eye'); q = lamp('SPOT', (0, 0, 0), None, 0, .25, (1, .91, .80), 46, .8, par=ey); off = Vector((-1.6, -4.0, 5.9)); q.rotation_euler = (-off).to_track_quat('-Z', 'Y').to_euler(); GLOWS.append((q.data, lambda T: 1150 * up(T))); S1 = gaussian_filter1d(P[:, 3:5], sigma=30, axis=0, mode='nearest'); _add(ey, lambda o, T: setattr(o, 'location', (float(np.interp(T, tt, S1[:, 0])) + off.x, float(np.interp(T, tt, S1[:, 1])) + off.y, .5 + off.z)))
    last = None
    for e, H, t, link in sorted(PINS, key=lambda z: z[2]):
        LINES.append(dict(k='pin', a=_pin(e), t=t + 1.0))
        if link and last is not None: LINES.append(dict(k='thread', a=_pin(last), b=_pin(e), t=t + 1.1))
        last = e if link else last
CAMP = {}
_bg = None
def bake():
    """joins the shapes; returns the moving things"""
    MV = set(MOV); names = {o: o.name for o in MV}; freeze(MV); bpy.context.view_layer.update(); H = list(MOV)
    for o in H: MOV[o] = (o.location.copy(), o.rotation_euler.copy(), Vector(o.scale))
    for k, o in enumerate(H):
        for c in [o] + list(o.children):
            if c.type == 'MESH' and (c is o or c not in MV): c.pass_index = k + 1
    return H
def state(t):
    p = [float(np.interp(t, CAMP['tt'], CAMP['P'][:, k])) for k in range(6)]; cam.location = p[:3]; tg = Vector(p[3:6]); cam.rotation_euler = (tg - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for o, b in MOV.items(): o.location, o.rotation_euler, o.scale = b
    for o, f in ANIM: f(o, t)
    for l, f in GLOWS:
        if hasattr(l, 'default_value'): l.default_value = f(t)
        else: l.energy = f(t)
    bpy.context.view_layer.update(); return (tg - cam.location).length
R = S.render; R.engine = 'CYCLES'; cy = S.cycles; cy.device = 'CPU'; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 4; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 3; cy.use_light_tree = True; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.denoising_prefilter = 'FAST'; R.use_persistent_data = True
W = bpy.data.worlds.new('W'); S.world = W; W.use_nodes = True
def exr(path, w, h, spp, seed=0):
    # drawn a little wider than the film picture, so that the moved picture has no empty edge
    b = W.node_tree.nodes['Background']; b.inputs[0].default_value = (.05, .09, .17, 1); b.inputs[1].default_value = .10; v = S.view_layers[0]; v.use_pass_position = True; v.use_pass_object_index = True; w2, h2 = round(w * 1.06 / 2) * 2, round(h * 1.06 / 2) * 2; R.resolution_x, R.resolution_y = w2, h2; ln = cd.lens; cd.lens = ln * w / w2; cy.samples = spp; cy.seed = seed
    i = R.image_settings
    if hasattr(i, 'media_type'): i.media_type = 'MULTI_LAYER_IMAGE'
    i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '32'; i.exr_codec = 'ZIPS'; tmp = path[:-4] + '.part.exr'; R.filepath = tmp; bpy.ops.render.render(write_still=True); cd.lens = ln; os.replace(tmp, path)
new_model = _new
