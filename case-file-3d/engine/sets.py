"""small sets for the made archive photographs. In film.py: def my_photo(): room(); figure(...); shoot((0, -4, 1.4), (0, 0, 1))"""
from .world import *
from .world import _wins
SHOT = {}; g_ = lambda v, r=.6, **k: M(f'g{v}{r}', (v, v, v), r, **k)
def shoot(pos, look, lens=40, tall=True, bright=0.0, blur_at=None, f=1.6):
    """the photographer: where the camera is, what it looks at; tall=False: a wide picture; bright = lighter (+) or darker (-); always the last line"""
    SHOT.update(pos=pos, look=look, lens=lens, tall=tall, bright=bright, foc=blur_at or look, f=f)
def room(wall=.36, floor=.22, light=-1, depth=0.1):
    """a floor, a wall behind, one soft lamp from the left (-1) or right (1)"""
    quad(14, 7, M('wl', (wall,) * 3, .8, noise=.25, nscale=2, bumps=.15), (0, depth, 3), UP); quad(14, 12, M('fl', (floor,) * 3, .35, noise=.5, nscale=3), (0, -5, 0)); lamp('SPOT', (2.8 * light, -3.4, 4.4), (0, 0, .8), 1300, .25, angle=46); lamp('AREA', (-3 * light, -4, 3), (0, 0, 1), 60, 2)
def open_air(sky=.62, ground=.30):
    """a pale sky, an open ground, soft daylight"""
    quad(120, 60, M('sk', (0, 0, 0), 1, em=.62, emcol=(sky,) * 3), (0, 40, 14), UP); quad(120, 90, M('gd', (ground,) * 3, .8, noise=.4, nscale=.8, bumps=.3, bscale=8), (0, 8, 0)); lamp('AREA', (-9, -7, 11), (0, 3, 1), 4200, 4)
def mist(y0=-2, y1=16, n=7, v=.55, a=.10):
    """thin veils one behind the other: distance"""
    for k in range(n):
        m = bpy.data.materials.new('veil'); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeBsdfTransparent'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (v, v, v, 1); x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = a; nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], nt.nodes['Material Output'].inputs['Surface']); quad(40, 16, m, (0, y0 + (y1 - y0) * k / n, 6), UP)
def man_with_hat(x=0, y=0, h=1.85, m=None):
    """a man in a long coat and a hat against the light (a flat dark shape: only from the front or the back)"""
    R_ = [(.0, 1.0), (.045, .998), (.066, .985), (.072, .962), (.108, .956), (.106, .946), (.070, .942), (.062, .905), (.046, .876), (.050, .858), (.105, .838), (.140, .812), (.158, .770), (.168, .690), (.176, .600), (.170, .520), (.166, .470), (.150, .462), (.142, .500), (.132, .560), (.126, .480), (.134, .380), (.142, .300), (.092, .292), (.088, .200), (.080, .060), (.100, .030), (.104, .004), (.040, .004), (.036, .060), (.022, .200), (.006, .290)]; P = np.array(R_ + [(-a, b) for a, b in R_[::-1][0:-1]]); q = []
    for k in range(len(P)): a, b, c = P[k - 1], P[k], P[(k + 1) % len(P)]; q += [tuple(b * .62 + a * .38), tuple(b * .92 + a * .04 + c * .04), tuple(b * .62 + c * .38)]
    return poly([(a * h, b * h) for a, b in q][::-1], .05, m or g_(.02), empty('m', (x, y, 0)))
def _frame(x, z, w, h, inner=None):
    fr = M('fr', (.30, .28, .24), .35, bumps=.6, bscale=30)
    for sx in (-1, 1): cube(.10, .09, h + .1, fr, None, (x + sx * w / 2, 0, z - h / 2 - .05), bv=.02)
    for sz in (-1, 1): cube(w + .2, .09, .10, fr, None, (x, 0, z + sz * h / 2 - .05), bv=.02)
    if inner: quad(w, h, inner, (x, .02, z), UP)
def empty_wall():
    room(.36, .22, -1); inn = [M(f'in{i}', (.10 + .06 * i,) * 3, .4, noise=.8, nscale=2.2 + i) for i in range(4)]; _frame(-2.1, 1.75, 1.25, 1.7, inn[0]); _frame(2.1, 1.75, 1.25, 1.7, inn[2]); quad(1.0, 1.35, M('clean', (.62,) * 3, .8), (0, .085, 1.75), UP); [wire([(x, .09, z), (x, -.08, z), (x, -.10, z + .06)], .014, g_(.02)) for x in (-.33, .33) for z in (1.25, 2.28)]; lamp('SPOT', (0, -3.2, 4.4), (0, 0, 1.6), 1200, .25, angle=36); shoot((-.35, -5.2, 1.5), (0, 0, 1.68), bright=.4)
def corridor():
    w = M('w', (.36,) * 3, .8, noise=.25, nscale=2); f = M('f', (.22,) * 3, .22, noise=.5, nscale=3); [quad(16, 4.2, w, (x, 4, 2), (math.pi / 2, 0, math.pi / 2)) for x in (-1.7, 1.7)]; quad(4, 18, f, (0, 4, 0)); quad(4, 18, w, (0, 4, 3.6)); quad(3.4, 4, M('win', (1, 1, 1), .5, em=5), (0, 10, 2), UP)
    for y in (0, 2.2, 4.4, 6.6): poly([(-1.7, 3.6), (-1.7, 2.4)] + [(-1.45 * math.cos(a), 2.3 + 1.0 * math.sin(a)) for a in np.linspace(0, math.pi, 24)] + [(1.7, 2.4), (1.7, 3.6)], .25, w, None, (0, y + 1.1, 0))
    man_with_hat(.15, 2.2); cube(.50, .08, .66, g_(.02), None, (-.33, 2.1, .52)); mist(3.2, 9.5, 5, .7, .09); shoot((-.3, -3.6, 1.25), (.05, 3, 1.35), 42)
def platform():
    quad(8, 30, M('pf', (.25,) * 3, .25, noise=.5, nscale=3), (-2.2, 8, 0)); tr = M('tr', (.05,) * 3, .3, noise=.4); cube(2.6, 24, 2.7, tr, None, (3.0, 10, .25), bv=.12); [cube(.03, .9, .75, M(f'wi{i}', (1, 1, 1), .4, em=2.2 if i % 3 else .1), None, (1.69, -.6 + i * 1.7, 1.65), bv=0) for i in range(9)]
    for i in range(5): wire([(-1.8, 1 + i * 3.4, 0), (-1.8, 1 + i * 3.4, 3.3)], .07, tr); lathe([(0, 0), (.17, .03), (.13, .16), (0, .2)], M('lp', (1, 1, 1), .4, em=14), None, (-1.0, 1 + i * 3.4, 2.95))
    cube(4.4, 24, .1, tr, None, (-1.6, 10, 3.35)); man_with_hat(.55, 1.7); cube(.52, .2, .36, g_(.02), None, (.96, 1.65, .42)); man_with_hat(-.55, 5.6, 1.8); man_with_hat(-1.1, 8.6, 1.75); quad(30, 14, M('fg', (1, 1, 1), 1, em=.8), (0, 26, 5), UP); lamp('AREA', (0, 24, 4), (0, 0, 1.5), 2600, 6); mist(2.5, 22, 8, .6, .09); shoot((-.35, -3.2, 1.35), (.35, 3, 1.5), 38, False)
def palace():
    open_air(.62, .30); st = M('st', (.42,) * 3, .8, noise=.3, nscale=3); dk = g_(.03); e = empty('p', (0, 9, 0)); cube(17, 3, 4.2, st, e)
    for i in range(15): x = -7.7 + i * 1.1; cube(.18, .2, 3.7, st, e, (x - .5, -1.55, .1), bv=.03); poly([(-.27, 0)] + [(-.27 * math.cos(a), 1.25 + .3 * math.sin(a)) for a in np.linspace(0, math.pi, 14)] + [(.27, 0)], .06, dk, e, (x, -1.52, .12)); cube(.44, .06, .8, dk, e, (x, -1.52, 2.5), bv=0)
    for z in (1.95, 4.0): cube(17.3, 3.3, .16, st, e, (0, 0, z))
    for x in (-7, 0, 7): cube(3.0, 3.5, 5.0, st, e, (x, 0, 0)); lathe([(1.5, 5.0), (1.35, 5.6), (1.0, 6.3), (.35, 6.7), (0, 6.9)], g_(.10), e, (x, 0, 0), n=4 if x else 28)
    [man_with_hat(x, y, 1.0) for x, y in ((-2.4, 2), (-1.7, 2.3), (2.8, 3.2), (4.4, 1.4), (-5, 4), (.6, 5))]; shoot((-1.2, -6.0, 1.5), (0, 9, 2.7), 30, False, f=4)
def trunk_(): 
    room(.36, .20, -1, 1.6); t = trunk(0, 0, 1.0, 16); [o.__setattr__('rotation_euler', (-1.85, 0, 0)) for o, *_ in HINGE[t.name]]; shoot((1.0, -3.9, 2.1), (0, .1, .62), 40, False, .5)
def desk():
    room(.20, .12, -1, 1.4); w = M('wd', (.16,) * 3, .4, noise=.4); cube(3.4, 1.5, .08, w, None, (0, 0, .9)); [cube(1.1, .8, .012, cream, None, (q * .8, -.1 * q, .98 + .012 * abs(q)), (0, 0, .2 * q)) for q in (-1, 0, 1)]; lathe([(0, 0), (.22, 0), (.20, .05), (.03, .08), (.03, .75), (.05, .8)], g_(.05), None, (1.1, .3, .98)); lathe([(.34, 0), (.14, .28), (0, .3)], g_(.05), None, (1.0, .15, 1.72)); lamp('SPOT', (1.0, .15, 1.85), (.1, -.2, .98), 260, .1, angle=95); b = book(-.9, .15, .7, 12); b.location.z = .98; man_with_hat(-.25, 1.1, 1.9); shoot((.3, -3.6, 1.95), (0, 0, 1.15), 40, False, .5)
def harbour():
    open_air(.62, .12); quad(120, 90, M('sea_', (.16,) * 3, .22, noise=.4, nscale=1.4, bumps=.7, bscale=3), (0, 8, .01)); quad(12, 6, g_(.20), (0, -2.6, .15)); s = ship(.4, 7, 5.0, 8, 'steam'); s.location.z = -.05; d = ship(-4.6, 9, 3.6, -12, 'dhow'); d.location.z = -.05; [man_with_hat(x, y, 1.0).__class__ for x, y in ()]; [figure(x, y, 1.0, a, k, g_(.03)).__setattr__('location', (x, y, .15)) for x, y, a, k in ((-1.3, -.6, 10, 'man'), (-.7, -.4, 0, 'woman'), (1.7, -.9, -20, 'man'))]; mist(3, 20, 6, .62, .07); shoot((-.2, -5.6, 1.5), (.1, 5, 1.6), 34, False, f=4)
def street():
    open_air(.62, .28); [flat_house(sd * (1.75 + .25 * random.Random(i).random()), .5 + i * 1.7, 2.7, sd * -90, i * 3 + (sd > 0)) for i in range(6) for sd in (-1, 1)]; m = mosque(.3, 13, 3.0); [figure(x, y, .95, a, k, g_(.04)) for x, y, a, k in ((-.45, 1.4, 170, 'man'), (.35, 3.2, 10, 'woman'), (.7, 3.4, 0, 'child'), (-.3, 5.6, 20, 'man'), (.2, 7.8, 0, 'man'))]; mist(4, 18, 6, .62, .08); shoot((-.1, -3.0, 1.35), (.05, 5, 1.35), 34, f=4)
def people():
    open_air(.55, .25); r = random.Random(5); [figure(-3.4 + i * .62 + r.uniform(-.1, .1), .3 + j * .75 + r.uniform(-.12, .12), r.uniform(.92, 1.05), r.uniform(-25, 25), 'woman' if r.random() < .4 else 'man', g_(.03 + .10 * r.random())) for j in range(8) for i in range(12)]; mist(1.5, 9, 6, .55, .10); shoot((-.4, -3.6, 1.65), (0, 2, .85), 38, False)
def dunes():
    open_air(.70, .42); [lathe([(0, .9), (.6, .8), (1.6, .42), (2.6, .1), (3.2, 0), (3.2, -.1)], M('du', (.50,) * 3, .9, bumps=.2, bscale=16), None, (x, y, 0), n=48).__setattr__('scale', (1.6, 1, s)) for x, y, s in ((-3, 4, 1.2), (3.6, 6, 1.6), (-1, 10, 2.2), (6, 12, 2))]; [tree(x, y, 1.9, 40 * x, 'acacia') for x, y in ((1.9, 2.4), (-2.6, 1.6))]; figure(.1, .6, 1, 170, 'man', g_(.03)); shoot((0, -4.2, 1.35), (0, 4, 1.3), 34, False, f=4)
def portrait():
    room(.40, .2, 1, 1.2); quad(1.7, 2.3, M('bk', (.55,) * 3, .9, em=.25), (0, 1.0, 1.7), UP); man_with_hat(0, 0, 1.95); shoot((0, -2.6, 1.6), (0, 0, 1.52), 55)
SETS = dict(empty_wall=empty_wall, corridor=corridor, platform=platform, palace=palace, trunk=trunk_, desk=desk, harbour=harbour, street=street, people=people, dunes=dunes, portrait=portrait)
def one(call):
    """'model:clock' or 'model:ship(kind="dhow")': the model alone, as a photograph"""
    room(.34, .24, -1, 1.7); o = eval(call if '(' in call else call + '()', dict(globals())); o = o[0] if isinstance(o, list) else o; h = o.get('top', 1) / o.scale.z; k = 1.5 / max(h, .9); o.location = (0, 0, 0); o.scale = (k * o.scale.x,) * 3 if o.scale.x != 1 else (k,) * 3; o.rotation_euler.z += .3; H = h * o.scale.z
    if o.name in HINGE and o.name.startswith(('trunk',)): [setattr(q, 'rotation_euler', (-1.85, 0, 0)) for q, *_ in HINGE[o.name]]
    shoot((.5, -4.6, 1.2 + H * .4), (0, 0, H * .48), 42, H > 1.3, .3)
def render(path):
    for l, f in GLOWS:
        try: v = f(1e6)
        except Exception: continue
        if hasattr(l, 'default_value'): l.default_value = min(v, 3)
        else: l.energy = v
    for o in MOV:
        if not o.parent and abs(o.location.z - LZ) < 1e-6: o.location.z = 0
    q = SHOT; cam.location = q['pos']; cam.rotation_euler = (Vector(q['look']) - Vector(q['pos'])).to_track_quat('-Z', 'Y').to_euler(); cd.lens = q['lens']; cd.dof.use_dof = True; cd.dof.aperture_fstop = q['f']; fw = (Vector(q['look']) - Vector(q['pos'])).normalized(); cd.dof.focus_distance = (Vector(q['foc']) - Vector(q['pos'])).dot(fw); W.node_tree.nodes['Background'].inputs[0].default_value = (.05, .05, .05, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .3; cy.transparent_max_bounces = 16; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = q['bright']; R.resolution_x, R.resolution_y = (768, 960) if q['tall'] else (960, 768); cy.samples = 32; cy.use_light_tree = True; i = R.image_settings
    if hasattr(i, 'media_type'): i.media_type = 'IMAGE'
    i.file_format = 'JPEG'; i.quality = 95; R.filepath = path; bpy.ops.render.render(write_still=True)
