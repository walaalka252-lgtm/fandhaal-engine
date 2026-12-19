"""Where everything goes in 3D: the camera of a scene, the set, and every element (with its printed art).
Writes scene.json for the Blender builder and the compositor. Pure Python (numpy, OpenCV, PIL)."""
import math, os, json
import numpy as np, cv2
from PIL import ImageFont
from .common import *
from . import tex

GROUND = (-9.0, 9.0, -10.0, 3.2)        # x0, x1, y0, y1 of the ground; the wall stands at y1
WALL_Y = 3.2; WALL_H = 8.0
VIEWS = {   # camera position, look-at point, lens (mm, 36 mm sensor)
    'front': ((0, -7.8, 2.5), (0, .6, .95), 32),
    'low': ((0, -7.0, 1.15), (0, .9, .95), 32),
    'high': ((0, -5.2, 5.6), (0, .6, .1), 32),
    'top': ((0, -1.0, 8.8), (0, 0, 0), 30),
}
OS = 1.15   # the plate is rendered 15 % bigger on every side than the frame: room for camera moves

def v3(x): return np.array(x, np.float64)
def nrm(x): return x / max(1e-9, np.linalg.norm(x))

class Cam:
    def __init__(self, C, L, lens, W, H):
        self.C = v3(C); self.f = nrm(v3(L) - self.C)
        self.r = nrm(np.cross(self.f, v3((0, 0, 1)))); self.u = np.cross(self.r, self.f)
        self.lens, self.W, self.H = lens, W, H
        self.fpx = lens / 36.0 * max(W, H)
    def proj(self, P):
        d = v3(P) - self.C; z = float(d @ self.f)
        return np.array((self.W / 2 + self.fpx * float(d @ self.r) / z, self.H / 2 - self.fpx * float(d @ self.u) / z)), z
    def ray(self, px, py):
        return nrm(self.f + ((px - self.W / 2) / self.fpx) * self.r - ((py - self.H / 2) / self.fpx) * self.u)
    def screen(self, x, y):
        """pos [-1..1, -1..1] (y up) on the FRAME → pixel on the frame"""
        return (x + 1) / 2 * self.W, (1 - y) / 2 * self.H
    def euler(self):
        """Blender camera rotation (XYZ euler) from the basis: camera X = right, Y = up, Z = back"""
        M = np.stack([self.r, self.u, -self.f], axis=1)
        sy = math.sqrt(M[0, 0] ** 2 + M[1, 0] ** 2)
        if sy > 1e-6: return (math.atan2(M[2, 1], M[2, 2]), math.atan2(-M[2, 0], sy), math.atan2(M[1, 0], M[0, 0]))
        return (math.atan2(-M[1, 2], M[1, 1]), math.atan2(-M[2, 0], sy), 0.0)
    def dict(self):
        return {'C': self.C.tolist(), 'f': self.f.tolist(), 'r': self.r.tolist(), 'u': self.u.tolist(), 'lens': self.lens, 'W': self.W, 'H': self.H, 'fpx': self.fpx, 'euler': list(self.euler())}

def hit_ground(cam, d):
    if d[2] >= -1e-4: return None
    t = -cam.C[2] / d[2]; return cam.C + d * t
def hit_wall(cam, d):
    if d[1] <= 1e-4: return None
    t = (WALL_Y - .02 - cam.C[1]) / d[1]; return cam.C + d * t

def size_world(cam, frac, axis, dist):
    """a share of the frame height (axis 'h') or width ('w') → world units at that distance"""
    return frac * (cam.H if axis == 'h' else cam.W) * dist / cam.fpx

def facing(cam, P):
    """unit vectors of a card that stands at P and faces the camera (right, up=Z, normal toward the camera)"""
    to = cam.C - P; to[2] = 0; n = nrm(to) if np.linalg.norm(to) > 1e-6 else v3((0, -1, 0))
    right = nrm(np.cross(v3((0, 0, 1)), n)); return right, v3((0, 0, 1)), n

def text_aspect(text, font):
    f = ImageFont.truetype(font_path(font), 200)
    b = f.getbbox(text); return (b[2] - b[0]) / max(1, (b[3] - b[1]))

def glyph_boxes(text, font):
    """the x-extent of each character of the text set in the font (relative to the full width), for per-character layers"""
    f = ImageFont.truetype(font_path(font), 400); out = []; x = 0
    full = f.getbbox(text); W = full[2] - full[0]
    for i, ch in enumerate(text):
        x0 = f.getlength(text[:i]); x1 = f.getlength(text[:i + 1])
        out.append(((x0 - full[0]) / W, (x1 - full[0]) / W))
    return out

def plan_scene(story, part, sc, work, Wout, Hout, quality='best'):
    """→ scene dict (written to work/scene.json) with the camera, set, lights and layers"""
    os.makedirs(work, exist_ok=True)
    view = sc.get('view', 'front'); C, L, lens = VIEWS.get(view, VIEWS['front'])
    tall = Hout > Wout
    if tall: C = (C[0], C[1] - 1.2, C[2] + .3)
    cam = Cam(C, L, lens, Wout, Hout)
    pw, ph = int(round(Wout * OS / 2) * 2), int(round(Hout * OS / 2) * 2)
    ox, oy = (pw - Wout) / 2, (ph - Hout) / 2
    pcam = Cam(C, L, lens / OS, pw, ph)       # same pixel scale, a wider view
    seed = int(sha([story.get('title'), (part.get('n') or 0) % 3, sc.get('set')], 6), 16) % 100000
    S = {'n': part.get('n'), 'dur': part['end'] - part['at'], 'set': sc['set'], 'mood': sc['mood'], 'view': view, 'seed': seed,
         'cam': pcam.dict(), 'frame': {'W': Wout, 'H': Hout, 'ox': ox, 'oy': oy}, 'plate': {'W': pw, 'H': ph},
         'ground': GROUND, 'wall_y': WALL_Y, 'wall_h': WALL_H, 'steps': sc['steps'], 'transition': sc.get('transition', 'sweep'), 'layers': [], 'overlays': []}
    # set textures (cached by set + seed + map)
    key = sha([sc['set'], seed, sc.get('map'), tall])
    tdir = os.path.join(os.path.dirname(work), '_sets'); os.makedirs(tdir, exist_ok=True)
    gpath, wpath = os.path.join(tdir, key + '_ground.png'), os.path.join(tdir, key + '_wall.png')
    if not (os.path.exists(gpath) and os.path.exists(wpath)):
        T = tex.set_textures(sc['set'], seed, map_spec=sc.get('map'))
        tex.save_png(gpath, T['ground']); tex.save_png(wpath, T['wall'])
    S['tex'] = {'ground': gpath, 'wall': wpath}
    S['plate_key'] = sha([key, view, sc['mood'], pw, ph, VERSION])
    # real sheets: newspaper pages lying on the desk / pinned on the wall (sets made of newspaper)
    pages = []
    if sc['set'] in ('desk', 'wall', 'map', 'red', 'kraft'):
        for k in range(9):
            pp = os.path.join(tdir, f'{key}_page{k}.png')
            if not os.path.exists(pp): tex.save_png(pp, tex.page(1200, 1640, seed * 7 + k, NEWS if k % 3 else (222, 210, 182)))
            pages.append(pp)
    S['tex']['pages'] = pages
    byid = {}
    for it in sc['items']:
        lays = place(cam, pcam, ox, oy, it, work, seed + it['i'] * 17, story)
        for k, ly in enumerate(lays):
            ly['item'] = it['i']; ly['sub'] = k; ly['nsub'] = len(lays)
            S['layers'].append(ly)
        if it.get('id'): byid[it['id']] = it['i']
        if it['el'] in ('circle', 'line', 'strips'): S['overlays'].append(dict(it))
    S['ids'] = byid
    S['items'] = [{k: v for k, v in it.items() if k not in ('svg',)} for it in sc['items']]
    jsave(os.path.join(work, 'scene.json'), S)
    return S

def card_corners(center, right, up, w, h):
    c = v3(center); return [(c - right * w / 2 - up * h / 2).tolist(), (c + right * w / 2 - up * h / 2).tolist(),
                            (c + right * w / 2 + up * h / 2).tolist(), (c - right * w / 2 + up * h / 2).tolist()]   # bl, br, tr, tl

def place(cam, pcam, ox, oy, it, work, seed, story):
    """one item → its layers. Every layer: kind, art (png), world card (center, right, up, w, h, corners), depth, on, anim…"""
    el = it['el']; on = it.get('on'); x, y = it.get('pos', [0, 0])
    if el in ('circle', 'line', 'strips'): return []
    px, py = cam.screen(x, y); d = cam.ray(px, py)
    if on == 'wall': P = hit_wall(cam, d)
    elif on in ('stand', 'ground'): P = hit_ground(cam, d) if d[2] < -.02 else None
    else: P = None
    if P is None or on == 'air':
        z = float(it.get('z', .3 if el in ('headline', 'label', 'tag') else .45)); far = WALL_Y - cam.C[1]
        dist = 2.2 + z * (far - 1.0)
        P = cam.C + d * dist; on = 'air' if on not in ('wall',) else on
    P = v3(P)
    _, dist = cam.proj(P)
    rot = float(it.get('rot', {'headline': -2.5, 'label': 1.5 if (it['i'] % 2) else -1.5, 'tag': -2 if (it['i'] % 2) else 2}.get(el, 0)))
    base = {'el': el, 'on': on, 'anim': it['anim'], 't': it['t'], 'tu': it.get('tu'), 'out': it.get('out'), 'id': it.get('id'), 'rot': rot}
    def hw(default_axis):
        if 'w' in it: return 'w', float(it['w'])
        if 'h' in it: return 'h', float(it['h'])
        return default_axis, .3
    def art_file(name, arr):
        p = os.path.join(work, f'art_{it["i"]:02d}_{name}.png'); tex.save_png(p, arr); return p
    def card(arr, axis_frac, kind='card', thick=.012, extra=None):
        ah, aw = arr.shape[:2]; asp = aw / ah
        axis, frac = axis_frac
        size = size_world(cam, frac, axis, dist)
        if axis == 'h': h = size; w = h * asp
        else: w = size; h = w / asp
        if on == 'ground':
            right = nrm(cam.r * v3((1, 1, 0))); fwd = np.cross(v3((0, 0, 1)), right); up = fwd    # lying flat, its top away from the camera
            center = P + v3((0, 0, .004 + .002 * (it['i'] % 5)))
            if rot: a = math.radians(rot); right, up = right * math.cos(a) + up * math.sin(a), -right * math.sin(a) + up * math.cos(a)
            normal = v3((0, 0, 1))
        elif on == 'wall':
            right = v3((1, 0, 0)); up = v3((0, 0, 1)); center = P + v3((0, 0, 0)); normal = v3((0, -1, 0))
            if rot: a = math.radians(rot); right, up = right * math.cos(a) + up * math.sin(a), -right * math.sin(a) + up * math.cos(a)
        elif on == 'stand':
            right, up, normal = facing(cam, P); center = P + up * h / 2
            if rot: center = center  # standing things stay upright
        else:   # air: faces the camera
            right = cam.r.copy(); up = cam.u.copy(); normal = -cam.f; center = P
            if rot: a = math.radians(rot); right, up = right * math.cos(a) + up * math.sin(a), -right * math.sin(a) + up * math.cos(a)
        ly = dict(base, kind=kind, art=art_file(kind if not extra else extra, arr), w=w, h=h, center=v3(center).tolist(), right=v3(right).tolist(), up=v3(up).tolist(),
                  normal=v3(normal).tolist(), thick=thick * h, corners=card_corners(center, right, up, w, h), poly=tex.contours(arr) if kind != 'decal' else [[[0, 0], [1, 0], [1, 1], [0, 1]]])
        ly['depth'] = float(cam.proj(center)[1])
        return ly
    q = it
    if el == 'label':
        return [card(tex.label_art(q['text'], q.get('style', 'cream'), q.get('font', 'oswald'), 240, seed), hw('h'), thick=.03)]
    if el == 'tag':
        return [card(tex.label_art(q['text'], q.get('style', 'cream'), q.get('font', 'type'), 200, seed, pad=.32), hw('h'), thick=.03)]
    if el == 'headline':
        return [card(tex.headline_art(q['text'], q.get('style', 'newsprint'), q.get('font', 'serif'), 1600, seed), hw('w'), thick=.02)]
    if el == 'stamp':
        ly = card(tex.stamp_art(q['text'], 900, seed), hw('w'), kind='decal', thick=0)
        return [ly]
    if el == 'figure':
        arr = tex.figure_art(q.get('kind', 'man'), 1100, q.get('face', 'right'), seed, q.get('img'))
        return [card(arr, hw('h'), kind='cutout', thick=.01)]
    if el == 'cutout':
        arr = tex.cutout_art(q.get('svg'), q.get('img'), 1000, q.get('tone', 'newsprint'), seed)
        return [card(arr, hw('h'), kind='cutout', thick=.012)]
    if el == 'photo':
        arr = tex.photo_art(q.get('svg'), q.get('img'), 1000, seed, q.get('caption'))
        return [card(arr, hw('h'), kind='card', thick=.008)]
    if el == 'map':
        m, bbox = tex.map_art(q.get('region'), q.get('highlight', ()), q.get('pins', ()), 1800, seed)
        ly = card(m, hw('w'), kind='card', thick=.006)
        ly['map_bbox'] = list(bbox)
        if q.get('route'): ly['route_uv'] = [list(tex.lonlat_uv(bbox, float(a), float(b))) for a, b in q['route']]
        return [ly]
    # solid things: the world box they fill, built in Blender (one layer per part)
    axis, frac = hw('h')
    if el == 'number':
        txt = q['text']; font = q.get('font', 'anton'); asp = text_aspect(txt, font)
        if axis == 'w': Wd = size_world(cam, frac, 'w', dist); H = Wd / asp
        else: H = size_world(cam, frac, 'h', dist); Wd = H * asp
        right, up, normal = facing(cam, P) if on != 'wall' else (v3((1, 0, 0)), v3((0, 0, 1)), v3((0, -1, 0)))
        if on == 'ground': right = nrm(cam.r * v3((1, 1, 0))); up = np.cross(v3((0, 0, 1)), right); normal = v3((0, 0, 1))
        gb = glyph_boxes(txt, font); out = []
        per = it['anim'] in ('rise-digits',) and len(txt) > 1
        groups = [(i, a, b) for i, (a, b) in enumerate(gb) if txt[i].strip()] if per else [(0, 0.0, 1.0)]
        for k, (gi, a, b) in enumerate(groups):
            cx = (a + b) / 2 - .5; cw = (b - a) * Wd
            center = P + right * cx * Wd + (up * H / 2 if on in ('stand', 'air') else v3((0, 0, .01)))
            if on == 'ground': center = P + right * cx * Wd + up * 0 + v3((0, 0, .01))
            ly = dict(base, kind='text3d', text=txt if not per else txt[gi], full=txt, font=font, color=q.get('color', 'cream'), char=gi if per else None,
                      w=cw, h=H, center=v3(center).tolist(), right=v3(right).tolist(), up=v3(up).tolist(), normal=v3(normal).tolist(),
                      thick=H * .16, origin=v3(P).tolist(), full_w=Wd, x0=a, x1=b, corners=card_corners(center, right, up, cw, H))
            ly['depth'] = float(cam.proj(center)[1]); ly['delay'] = k * .16
            out.append(ly)
        return out
    right, up, normal = facing(cam, P)
    H = size_world(cam, frac, 'h' if axis == 'h' else 'w', dist)
    out = []
    if el == 'bars':
        vals = [max(0.0, float(v)) for v in (q.get('values') or [3, 5, 8])][:6]; mx = max(vals) or 1; n = len(vals)
        bw = H * .32; gap = bw * .45; tot = n * bw + (n - 1) * gap
        labels = q.get('labels') or []
        for k, v in enumerate(vals):
            hh = max(H * .06, H * v / mx); cx = -tot / 2 + bw / 2 + k * (bw + gap)
            center = P + right * cx + up * hh / 2
            ly = dict(base, kind='bar', color=q.get('color', 'red'), label=str(labels[k]) if k < len(labels) else '', w=bw, h=hh, center=v3(center).tolist(), right=right.tolist(), up=up.tolist(),
                      normal=normal.tolist(), thick=bw * .8, corners=card_corners(center, right, up, bw, hh), delay=k * .22)
            ly['depth'] = float(cam.proj(center)[1]); out.append(ly)
        return out
    if el == 'arrow':
        dr = q.get('dir', 'up'); w = H * .55
        if dr in ('right', 'left'): w, hh = H, H * .55
        else: hh = H
        center = P + up * hh / 2
        ly = dict(base, kind='arrow', dir=dr, w=w, h=hh, center=v3(center).tolist(), right=right.tolist(), up=up.tolist(), normal=normal.tolist(), thick=min(w, hh) * .18, corners=card_corners(center, right, up, w, hh))
        ly['depth'] = float(cam.proj(center)[1]); return [ly]
    if el == 'boxes':
        n = max(1, min(8, int(q.get('count', 3)))); kind = q.get('kind', 'building'); r = tex.R(seed)
        bw = H * (.42 if kind != 'rack' else .36); gap = bw * .35; tot = n * bw + (n - 1) * gap
        for k in range(n):
            hh = H * (r.uniform(.7, 1.0) if kind in ('building', 'tower') else 1.0 if kind == 'rack' else r.uniform(.45, .6))
            cx = -tot / 2 + bw / 2 + k * (bw + gap); dz = (k % 2) * bw * .5
            center = P + right * cx + up * hh / 2 - normal * dz
            fa = art_file(f'box{k}', tex.box_front(kind, 600, int(600 * hh / bw), seed + k))
            ly = dict(base, kind='box', box=kind, art=fa, w=bw, h=hh, center=v3(center).tolist(), right=right.tolist(), up=up.tolist(), normal=normal.tolist(), thick=bw * .8,
                      corners=card_corners(center, right, up, bw, hh), delay=k * .18, seed=seed + k)
            ly['depth'] = float(cam.proj(center)[1]); out.append(ly)
        return out
    if el in ('coins', 'bills'):
        n = max(1, min(14, int(q.get('count', 9 if el == 'coins' else 8)))); r = tex.R(seed)
        cw = H * (.5 if el == 'coins' else 1.1)
        for k in range(n):
            off = right * r.uniform(-1.2, 1.2) * cw + nrm(np.cross(v3((0, 0, 1)), right)) * r.uniform(-.6, .9) * cw
            hz = (k // 4) * cw * .08 if el == 'coins' else 0
            center = P + off + v3((0, 0, hz + .02))
            sz = cw * (1 if el == 'coins' else 1)
            fa = art_file(('coin' if el == 'coins' else 'bill') + str(k % 3), tex.coin_art(512, seed + k, q.get('symbol', '$')) if el == 'coins' else tex.bill_art(900, 420, seed + k))
            ly = dict(base, kind='coin' if el == 'coins' else 'bill', art=fa, w=sz, h=sz * (1 if el == 'coins' else .45), center=v3(center).tolist(), right=right.tolist(),
                      up=nrm(np.cross(v3((0, 0, 1)), right)).tolist(), normal=[0, 0, 1], thick=sz * .08, flat=True, spin=r.uniform(-40, 40), tilt=r.uniform(0, 35) if el == 'coins' else r.uniform(-15, 15),
                      delay=k * (.12 if el == 'coins' else .2), seed=seed + k)
            ly['corners'] = card_corners(center, v3(ly['right']), v3(ly['up']), ly['w'], ly['h'])
            ly['depth'] = float(cam.proj(center)[1]); out.append(ly)
        return out
    return out
