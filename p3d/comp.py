"""The compositor: animates the rendered layers of a PAPER scene into frames (2.5D: every layer keeps its 3D card, the camera
moves with true parallax, stop-motion paper animation at 12 fps, depth of field, burnt-red marker ink, grain).
Also the fast preview backend (no Blender): the same layers drawn from the printed art."""
import math, os, json, random, subprocess
import numpy as np, cv2
from .common import *
from . import tex

def ease_out(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def ease_io(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def back_out(x, k=1.7): x = min(1, max(0, x)); x -= 1; return 1 + (k + 1) * x ** 3 + k * x ** 2
def bounce(x):
    x = min(1, max(0, x))
    if x < .6: return (x / .6) ** 2
    y = (x - .6) / .4; return 1 - .12 * math.sin(math.pi * y) * (1 - y)

ANIM_DUR = {'rise': .55, 'rise-digits': .5, 'pop': .38, 'stamp': .2, 'slam': .24, 'slide-left': .55, 'slide-right': .55, 'slide-up': .5, 'slide-down': .5,
            'drop': .5, 'unfold': .55, 'grow': .65, 'fade': .45, 'none': 0, 'draw': .7}
CAMV = {   # camera offset at the end of a move, in the base camera frame (right, up, forward) + yaw, pitch (deg)
    'static': (.06, 0, .05, 0, 0), 'push-in': (0, 0, 1.0, 0, 0), 'pull-back': (0, 0, -1.0, 0, 0), 'truck-left': (-.9, 0, 0, 0, 0), 'truck-right': (.9, 0, 0, 0, 0),
    'crane-up': (0, .7, 0, 0, -2.5), 'crane-down': (0, -.6, 0, 0, 2.0), 'tilt-up': (0, 0, 0, 0, 3.5), 'tilt-down': (0, 0, 0, 0, -3.5),
    'orbit-left': (-.8, 0, .1, -4.0, 0), 'orbit-right': (.8, 0, .1, 4.0, 0), 'whip-left': (-1.3, 0, 0, -3, 0), 'whip-right': (1.3, 0, 0, 3, 0),
}
STOP = 12.0   # stop-motion steps per second

class Scene:
    def __init__(self, work, quality, draft=False, fps=25):
        self.work = work; self.S = jload(os.path.join(work, 'scene.json')); S = self.S
        self.fps = fps; self.dur = S['dur']
        self.W, self.H = S['frame']['W'], S['frame']['H']; self.ox, self.oy = S['frame']['ox'], S['frame']['oy']
        self.PW, self.PH = S['plate']['W'], S['plate']['H']
        c = S['cam']; self.C = np.array(c['C']); self.f = np.array(c['f']); self.r = np.array(c['r']); self.u = np.array(c['u']); self.fpx = c['fpx']
        self.draft = draft
        self.load(quality)
        self.cam_path()
        self.focus_init()
        self.rng = random.Random(S['seed'])
        self.vig = self.vignette(); self.grains = [self.grain(i) for i in range(6)]
        self.strips = self.make_strips()

    # ---------- the layers ----------
    def load(self, quality):
        S = self.S; d = os.path.join(self.work, 'layers_' + quality); meta = os.path.join(d, 'layers.json')
        if not self.draft and os.path.exists(meta) and jload(meta).get('done'):
            M = jload(meta); pct = M.get('pct', 100) / 100
            def up(im, rect):
                x0, y0, x1, y1 = rect
                if (im.shape[1], im.shape[0]) == (x1 - x0, y1 - y0): return im
                return cv2.resize(im, (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC if im.shape[1] < x1 - x0 else cv2.INTER_AREA)
            self.plate = cv2.cvtColor(cv2.imread(os.path.join(d, 'plate.png'), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
            if self.plate.shape[:2] != (self.PH, self.PW): self.plate = cv2.resize(self.plate, (self.PW, self.PH), interpolation=cv2.INTER_CUBIC)
            dep = cv2.imread(os.path.join(d, 'depth.png'), cv2.IMREAD_UNCHANGED).astype(np.float32)
            if dep.ndim == 3: dep = dep[..., 0]
            self.depth = cv2.resize(dep / 65535 * 100, (self.PW // 4, self.PH // 4), interpolation=cv2.INTER_AREA)
            self.L = []
            for i, ly in enumerate(S['layers']):
                m = M['layers'].get(str(i))
                if not m or m.get('skip'): continue
                o = cv2.imread(os.path.join(d, m['obj']), cv2.IMREAD_UNCHANGED); o = cv2.cvtColor(o, cv2.COLOR_BGRA2RGBA)
                o = up(o, m['rect'])
                sh = None
                if m.get('shadow'):
                    s_ = cv2.imread(os.path.join(d, m['shadow']['file']), cv2.IMREAD_UNCHANGED); s_ = cv2.cvtColor(s_, cv2.COLOR_BGRA2RGBA); s_ = up(s_, m['shadow']['rect'])
                    a_ = s_[..., 3].astype(np.float32); a_ = np.clip((a_ - 10) * 1.06, 0, 255)
                    hh, ww = a_.shape; fe = max(4, min(hh, ww) // 10)
                    ry = np.clip(np.minimum(np.arange(hh), hh - 1 - np.arange(hh)) / fe, 0, 1); rx = np.clip(np.minimum(np.arange(ww), ww - 1 - np.arange(ww)) / fe, 0, 1)
                    s_[..., 3] = (a_ * ry[:, None] * rx[None, :]).astype(np.uint8); s_[..., :3] = 0
                    sh = (s_, m['shadow']['rect'])
                elif ly['on'] == 'air' and ly['kind'] != 'decal':
                    sh = self.drop_shadow(o, m['rect'])
                self.L.append(dict(ly, img=o, rect=m['rect'], sh=sh, idx=i))
        else:
            self.draft_layers()

    def drop_shadow(self, img, rect, off=(.035, .05), blur=.03, k=.42):
        h, w = img.shape[:2]; pad = int(max(h, w) * .12) + 4
        a = cv2.copyMakeBorder(img[..., 3], pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
        a = cv2.GaussianBlur(a, (0, 0), max(2, max(h, w) * blur)).astype(np.float32) * k
        dx, dy = int(w * off[0]) + 2, int(h * off[1]) + 2
        s_ = np.zeros(a.shape + (4,), np.uint8); s_[..., 3] = np.roll(np.roll(a, dy, 0), dx, 1).astype(np.uint8)
        return (s_, [rect[0] - pad, rect[1] - pad, rect[2] + pad, rect[3] + pad])

    def proj(self, P, cam=None):
        C, f, r, u = cam or (self.C, self.f, self.r, self.u)
        d = np.asarray(P, np.float64) - C; z = d @ f
        return np.stack([self.PW / 2 + self.fpx * (d @ r) / z, self.PH / 2 - self.fpx * (d @ u) / z], -1), z

    def draft_layers(self):
        """no Blender: the set and every element drawn from their printed art (a fast, flatter look)"""
        S = self.S; gx0, gx1, gy0, gy1 = S['ground']; wy, wh = S['wall_y'], S['wall_h']
        plate = np.zeros((self.PH, self.PW, 3), np.float32)
        def quad_warp(img, corners3d):
            pts, z = self.proj(np.array(corners3d))
            h, w = img.shape[:2]; src = np.float32([[0, h], [w, h], [w, 0], [0, 0]])
            M = cv2.getPerspectiveTransform(src, np.float32(pts))
            return cv2.warpPerspective(img, M, (self.PW, self.PH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        g = cv2.cvtColor(cv2.imread(S['tex']['ground']), cv2.COLOR_BGR2RGB); w_ = cv2.cvtColor(cv2.imread(S['tex']['wall']), cv2.COLOR_BGR2RGB)
        # the parts of the ground in front of the camera only (a big quad behind the camera breaks the warp)
        y_near = max(gy0, self.C[1] + 1.0)
        frac = (y_near - gy0) / (gy1 - gy0); gh = g.shape[0]; gcut = g[: int(gh * (1 - frac)) + 1]
        plate += quad_warp(gcut, [[gx0, y_near, 0], [gx1, y_near, 0], [gx1, gy1, 0], [gx0, gy1, 0]]).astype(np.float32)
        wl = quad_warp(w_, [[gx0, wy, 0], [gx1, wy, 0], [gx1, wy, wh], [gx0, wy, wh]]).astype(np.float32)
        wm = (wl.sum(-1) > 0)[..., None]; plate = np.where(wm, wl, plate)
        # light: a warm pool from the upper left, darker edges
        yy, xx = np.mgrid[0:self.PH, 0:self.PW].astype(np.float32)
        light = 1.05 - .55 * np.sqrt(((xx - self.PW * .38) / self.PW) ** 2 + ((yy - self.PH * .35) / self.PH) ** 2)
        tint = np.array({'warm': (1.0, .93, .82), 'cool': (.9, .95, 1.0), 'night': (.55, .62, .8), 'dim': (.8, .74, .66), 'red': (1.0, .86, .78)}.get(S['mood'], (1, .93, .82)), np.float32)
        if S['set'] in ('sea', 'night'):
            cols = [(120, 140, 150), (136, 156, 164), (150, 170, 176), (166, 184, 188), (182, 196, 198)] if S['set'] == 'sea' else [(40, 50, 62), (50, 62, 76), (60, 74, 88), (72, 86, 100), (84, 98, 112)]
            xs_w = np.linspace(gx0, gx1, 160)
            for k in range(5):
                yk = wy - .6 - k * 1.25; amp = .28 + .05 * k; base_z = .55 + .1 * (4 - k)
                top = np.stack([xs_w, np.full_like(xs_w, yk), base_z + amp * (np.sin(xs_w * 1.7 + k * 1.3) * .6 + np.sin(xs_w * 3.1 + k) * .25)], 1)
                bot = np.stack([xs_w, np.full_like(xs_w, yk), np.zeros_like(xs_w)], 1)
                pt, zt = self.proj(top); pb, zb = self.proj(bot)
                poly = np.vstack([pt, pb[::-1]]).astype(np.float32)
                m = np.zeros((self.PH, self.PW), np.uint8); cv2.fillPoly(m, [np.int32(poly * 4)], 255, cv2.LINE_AA, shift=2)
                col = np.array(cols[k], np.float32); band = (m.astype(np.float32) / 255)[..., None]
                sh = cv2.GaussianBlur(np.roll(m, -8, 0), (0, 0), 9).astype(np.float32)[..., None] / 255
                plate = plate * (1 - .35 * sh * (1 - band)) * (1 - band) + col * band * (.92 + .08 * np.random.default_rng(k).random((self.PH, self.PW, 1)).astype(np.float32))
                cv2.polylines(plate, [np.int32(pt * 4)], False, tuple(float(min(255, c * 1.25)) for c in cols[k]), 3, cv2.LINE_AA, shift=2)
        self.plate = np.clip(plate * light[..., None] * tint, 0, 255).astype(np.uint8)
        # depth: from the ground / wall geometry
        P = np.stack([xx[::4, ::4], yy[::4, ::4]], -1).reshape(-1, 2)
        dirs = self.f[None, :] + ((P[:, 0:1] - self.PW / 2) / self.fpx) * self.r[None, :] - ((P[:, 1:2] - self.PH / 2) / self.fpx) * self.u[None, :]
        dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
        tg = np.where(dirs[:, 2] < -1e-4, -self.C[2] / np.minimum(dirs[:, 2], -1e-4), 1e9); tw = np.where(dirs[:, 1] > 1e-4, (wy - self.C[1]) / np.maximum(dirs[:, 1], 1e-4), 1e9)
        self.depth = np.minimum(np.minimum(tg, tw), 60).reshape(xx[::4, ::4].shape).astype(np.float32)
        self.L = []
        L = np.array([-4.6, -6.2, 7.4]); kd = np.array([0, .5, .6]) - L; kd /= np.linalg.norm(kd)
        for i, ly in enumerate(S['layers']):
            art = self.draft_art(ly)
            if art is None: continue
            full = quad_warp(art, ly['corners'])
            a = full[..., 3]; ys, xs = np.where(a > 4)
            if not len(xs): continue
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            o = full[y0:y1, x0:x1].copy()
            # thickness: a darker copy just behind
            if ly['kind'] in ('text3d', 'box', 'bar', 'arrow'):
                sh2 = np.roll(np.roll(o, 4, 0), 3, 1).copy(); sh2[..., :3] = (sh2[..., :3] * .45).astype(np.uint8)
                al = o[..., 3:4].astype(np.float32) / 255; o2 = o.copy(); o2[..., :3] = (o[..., :3] * al + sh2[..., :3] * (1 - al)).astype(np.uint8); o2[..., 3] = np.maximum(o[..., 3], sh2[..., 3]); o = o2
            sh = None
            if ly['on'] == 'air' and ly['kind'] != 'decal':
                sh = self.drop_shadow(o, [int(x0), int(y0), int(x1), int(y1)])
            elif ly['kind'] != 'decal':
                # the shadow: the outline pushed along the light on the ground, soft
                cs = np.array(ly['corners'])
                if ly['on'] in ('stand', 'air') and not ly.get('flat'):
                    top = cs[2:4]; base = cs[0:2]
                    ground_pts = []
                    for p in cs:
                        t = -p[2] / kd[2] if kd[2] < -1e-3 else 0; ground_pts.append(p + kd * t)
                    sq = np.array([ground_pts[0], ground_pts[1], ground_pts[2], ground_pts[3]])
                    sm = quad_warp(art, sq)
                else:
                    off = np.array([.08, .05, 0]) * ly['h']
                    sm = quad_warp(art, cs + off)
                far = ly['on'] == 'air'
                sa = cv2.GaussianBlur(sm[..., 3], (0, 0), 22 if far else 7) * (.45 if far else 1.0)
                ys2, xs2 = np.where(sa > 3)
                if len(xs2):
                    sx0, sx1, sy0, sy1 = xs2.min(), xs2.max() + 1, ys2.min(), ys2.max() + 1
                    simg = np.zeros((sy1 - sy0, sx1 - sx0, 4), np.uint8); simg[..., :3] = (20, 14, 8); simg[..., 3] = (sa[sy0:sy1, sx0:sx1] * .55).astype(np.uint8)
                    sh = (simg, [int(sx0), int(sy0), int(sx1), int(sy1)])
            self.L.append(dict(ly, img=o, rect=[int(x0), int(y0), int(x1), int(y1)], sh=sh, idx=i))

    def draft_art(self, ly):
        k = ly['kind']
        if ly.get('art') and k in ('card', 'cutout', 'decal', 'box', 'coin', 'bill'):
            a = cv2.imread(ly['art'], cv2.IMREAD_UNCHANGED)
            if a is None: return None
            a = cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA) if a.shape[2] == 4 else cv2.cvtColor(cv2.cvtColor(a, cv2.COLOR_BGR2RGB), cv2.COLOR_RGB2RGBA)
            if k == 'coin':
                h, w = a.shape[:2]; m = np.zeros((h, w), np.uint8); cv2.circle(m, (w // 2, h // 2), w // 2 - 1, 255, -1, cv2.LINE_AA); a[..., 3] = m
            return a
        if k == 'text3d':
            from PIL import Image, ImageDraw
            col = {'cream': (236, 226, 204), 'red': (164, 48, 28), 'charcoal': (44, 40, 37), 'newsprint': (214, 202, 176)}.get(ly.get('color', 'cream'), (236, 226, 204))
            H = 600; f = tex.F(ly.get('font', 'anton'), H); b = f.getbbox(ly['text']); W = max(8, b[2] - b[0]); hh = b[3] - b[1]
            im = Image.new('RGBA', (W + 8, hh + 8), (0, 0, 0, 0)); ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), ly['text'], font=f, fill=col + (255,))
            a = np.array(im); pp = tex.paper(a.shape[1], a.shape[0], col, 3, grain=.8, stains=.6, edge=0); a[..., :3] = pp
            return a
        if k == 'bar':
            col = {'cream': (236, 226, 204), 'red': (164, 48, 28), 'charcoal': (44, 40, 37)}.get(ly.get('color', 'red'), (164, 48, 28))
            h = max(8, int(300 * ly['h'] / max(1e-6, ly['w']))); a = np.zeros((h, 300, 4), np.uint8); a[..., :3] = tex.paper(300, h, col, 2, grain=.8, stains=.4, edge=.1); a[..., 3] = 255; return a
        if k == 'arrow':
            w, h = 400, int(400 * ly['h'] / max(1e-6, ly['w'])); a = np.zeros((h, w, 4), np.uint8); a[..., :3] = tex.paper(w, h, (170, 44, 26), 2)
            pts = np.array([(-.22, -.5), (.22, -.5), (.22, .12), (.5, .12), (0, .5), (-.5, .12), (-.22, .12)])
            dr = ly.get('dir', 'up')
            if dr == 'down': pts[:, 1] *= -1
            if dr in ('left', 'right'): pts = np.stack([pts[:, 1] * (1 if dr == 'right' else -1), pts[:, 0]], 1)
            m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32(np.stack([(pts[:, 0] + .5) * w, (.5 - pts[:, 1]) * h], 1))], 255, cv2.LINE_AA); a[..., 3] = m; return a
        return None

    # ---------- the camera ----------
    def cam_path(self):
        steps = self.S['steps']; L = self.dur; keys = [(0.0, np.zeros(5))]
        for i, st in enumerate(steps):
            t0 = st['t']; t1 = steps[i + 1]['t'] if i + 1 < len(steps) else L
            if st['cam'] in ('whip-left', 'whip-right'): t1 = min(t1, t0 + .4)
            v = np.array(CAMV.get(st['cam'], CAMV['static']), np.float64) * st.get('amt', 1) * min(1.0, max(.35, (t1 - t0) / 3.5)) ** .5
            keys.append((t0, keys[-1][1])); keys.append((t1, keys[-1][1] + v))
        self.keys = keys
        # keep the move inside the plate: shift it so it never goes behind the start, then scale it to the margin
        allk = np.array([k[1] for k in keys])
        self.cshift = np.array([(allk[:, 0].max() + allk[:, 0].min()) / 2, (allk[:, 1].max() + allk[:, 1].min()) / 2, min(0, allk[:, 2].min()), 0, 0])
        dmin = float(np.percentile(self.depth, 2)) if self.depth.size else 4.0
        mx = self.ox * .8; worst = 0
        for k in allk:
            o = k - self.cshift
            sx = abs(o[0]) * self.fpx / dmin + abs(math.tan(math.radians(o[3]))) * self.fpx
            sy = abs(o[1]) * self.fpx / dmin + abs(math.tan(math.radians(o[4]))) * self.fpx
            sz = max(0, -o[2]) / dmin * max(self.W, self.H) / 2
            worst = max(worst, sx / mx, sy / (self.oy * .8), sz / mx)
        self.cscale = 1.0 if worst <= 1 else 1.0 / worst

    def cam_at(self, t):
        ks = self.keys; o = ks[-1][1]
        for i in range(1, len(ks)):
            if t <= ks[i][0]:
                a, b = ks[i - 1], ks[i]; u = 0 if b[0] <= a[0] else ease_io((t - a[0]) / (b[0] - a[0])); o = a[1] + (b[1] - a[1]) * u; break
        o = (o - self.cshift) * self.cscale
        C = self.C + o[0] * self.r + o[1] * self.u + o[2] * self.f
        return C, o[3], o[4]

    def project_cam(self, P, cam):
        C, yaw, pitch = cam
        pts, z = self.proj(P, (C, self.f, self.r, self.u))
        pts = pts + np.array([-self.fpx * math.tan(math.radians(yaw)), self.fpx * math.tan(math.radians(pitch))])
        return pts, z

    # ---------- focus ----------
    def focus_init(self):
        S = self.S; heroes = []
        for ly in self.L:
            if ly['el'] in ('number', 'figure', 'cutout', 'map', 'bars', 'boxes', 'photo', 'arrow'): heroes.append((ly['t'] + ly.get('delay', 0), ly['depth'], ly.get('id')))
        heroes.sort()
        ids = {ly.get('id'): ly['depth'] for ly in self.L if ly.get('id')}
        ev = [(0.0, heroes[0][1] if heroes else 7.0)]
        for t, d, _ in heroes[1:]: ev.append((t, d))
        for st in S['steps']:
            if st.get('focus') in ids: ev.append((st['t'], ids[st['focus']]))
        ev.sort(); self.fev = ev
        self.ap = {'high': .035, 'top': .03}.get(S['view'], .05)
        self.pcache = {}

    def focus_at(self, t):
        ev = self.fev; d = ev[0][1]
        for i in range(1, len(ev)):
            if t >= ev[i][0]: u = ease_io((t - ev[i][0]) / .6); d = ev[i - 1][1] + (ev[i][1] - ev[i - 1][1]) * u if u < 1 else ev[i][1]
        return d

    def coc(self, d, df): return self.ap * self.fpx * abs(d - df) / max(1e-3, d * df)

    def plate_dof(self, df):
        key = round(df * 4) / 4
        if key in self.pcache: return self.pcache[key]
        if not hasattr(self, 'levels'):
            p = self.plate; sm = cv2.resize(p, (self.PW // 2, self.PH // 2), interpolation=cv2.INTER_AREA)
            self.levels = [p.astype(np.float32)] + [cv2.resize(cv2.GaussianBlur(sm, (0, 0), s), (self.PW, self.PH), interpolation=cv2.INTER_LINEAR).astype(np.float32) for s in (1.4, 3.2, 6.5)]
            self.lsig = [0, 2.8, 6.4, 13]
        c = self.ap * self.fpx * np.abs(self.depth - key) / np.maximum(1e-3, self.depth * key) / 2
        c = cv2.resize(c, (self.PW, self.PH), interpolation=cv2.INTER_LINEAR)
        out = np.zeros_like(self.levels[0]); wsum = np.zeros(c.shape, np.float32)
        for k, s in enumerate(self.lsig):
            lo = self.lsig[k - 1] if k else -1; hi = self.lsig[k + 1] if k + 1 < len(self.lsig) else 1e9
            w = np.where(c <= s, np.clip((c - lo) / max(1e-3, s - lo), 0, 1) if k else 1.0, np.clip((hi - c) / max(1e-3, hi - s), 0, 1))
            w = w.astype(np.float32); out += self.levels[k] * w[..., None]; wsum += w
        res = np.clip(out / np.maximum(1e-3, wsum)[..., None], 0, 255).astype(np.uint8)
        if len(self.pcache) > 6: self.pcache.pop(next(iter(self.pcache)))
        self.pcache[key] = res; return res

    # ---------- animation of one layer at time t ----------
    def state(self, ly, t):
        """→ (visible, corners3d (4x3), alpha, shadow alpha, shadow screen offset (dx, dy), shake px)"""
        t0 = ly['t'] + ly.get('delay', 0); an = ly['anim']; D = ANIM_DUR.get(an, .5)
        tq = math.floor(t * STOP) / STOP           # stop-motion steps
        if an != 'none' and tq < t0: return None
        e = 1.0 if an == 'none' or D <= 0 else min(1.0, (tq - t0) / D)
        cs = np.array(ly['corners'], np.float64); r = np.array(ly['right']); u = np.array(ly['up']); n = np.array(ly['normal'])
        bl, br, tr, tl = cs; base_mid = (bl + br) / 2; ctr = cs.mean(0); h = ly['h']; w = ly['w']
        a = 1.0; sa = 1.0; shake = 0.0; off = np.zeros(3)
        if an in ('rise', 'rise-digits') and e < 1:
            th = (1 - back_out(e, 1.2)) * math.pi / 2
            top_dir = u * math.cos(th) + n * math.sin(th)
            tl2 = bl + top_dir * h; tr2 = br + top_dir * h; cs = np.array([bl, br, tr2, tl2]); sa = e ** 1.5
        elif an in ('grow',) and e < 1:
            k = max(.02, back_out(e, 1.3)); cs = np.array([bl, br, br + u * h * k, bl + u * h * k]); sa = e
        elif an == 'unfold' and e < 1:
            k = max(.02, ease_out(e)); m = (bl + tl) / 2 if ly['on'] in ('ground', 'wall') else bl
            if ly['on'] in ('ground', 'wall'):
                cm = ctr; cs = np.array([cm + (p - cm) * np.array([1, 1, 1]) * 1 for p in cs]); cs = np.array([cm + r * ((p - cm) @ r) + u * ((p - cm) @ u) * k + n * ((p - cm) @ n) for p in np.array(ly['corners'])])
            else: cs = np.array([bl, br, br + u * h * k, bl + u * h * k])
            sa = e
        elif an == 'pop' and e < 1:
            k = .9 + .15 * math.sin(math.pi * min(1, e * 1.25)) if e > .0 else .9
            k = (k if e < .8 else 1 + .05 * (1 - (e - .8) / .2)) * min(1, .2 + e * 3)
            piv = base_mid if ly['on'] == 'stand' else ctr; cs = piv + (cs - piv) * k; a = min(1, e * 4); sa = a
        elif an in ('stamp', 'slam') and e < 1:
            big = 1.35 if an == 'stamp' else 1.65; k = big - (big - 1) * ease_out(e)
            cs = ctr + (cs - ctr) * k + n * (1 - e) * h * .8; a = min(1, e * 3); sa = e ** 2
        elif an.startswith('slide') and e < 1:
            dirv = {'slide-left': -r, 'slide-right': r, 'slide-up': -u if ly['on'] != 'ground' else -u, 'slide-down': u}[an]
            dist = (w if an in ('slide-left', 'slide-right') else h) * 1.6 + (1.2 if an in ('slide-left', 'slide-right') else .6) * h
            off = dirv * dist * (1 - back_out(e, 1.1)); cs = cs + off
        elif an == 'drop' and e < 1:
            z = (1 - bounce(e)) * h * 2.2; off = np.array([0, 0, z]) if ly['on'] in ('stand', 'ground') else u * z; cs = cs + off; sa = .3 + .7 * e; a = min(1, e * 5)
        elif an == 'fade' and e < 1:
            a = ease_io(e); sa = a
        if an in ('stamp', 'slam') and 0 < tq - (t0 + D) < .16: shake = (2.5 if an == 'stamp' else 5.0) * (1 - (tq - t0 - D) / .16)
        # leaving
        tu = ly.get('tu')
        if tu and tq >= tu:
            x = min(1, (tq - tu) / .4); out = ly.get('out') or 'fade'
            if x >= 1: return None
            if out == 'lift': cs = cs + np.array([0, 0, 1]) * h * 1.5 * ease_io(x); a *= 1 - x; sa *= 1 - x
            elif out in ('slide-left', 'slide-right'): cs = cs + (r if out == 'slide-right' else -r) * (w * 2 + 2) * ease_io(x)
            elif out == 'fall': th = ease_io(x) * math.pi / 2; td = u * math.cos(th) + n * math.sin(th); cs = np.array([bl, br, br + td * h, bl + td * h]); sa *= 1 - x
            else: a *= 1 - x; sa *= 1 - x
        # stop-motion jitter: a tiny hand-made wobble on each step while it moves, rarely when still
        step = int(t * STOP); rr = random.Random(ly['idx'] * 7919 + step)
        moving = an != 'none' and t0 <= tq <= t0 + D + .1
        j = (.006 if moving else (.0015 if step % 7 == 0 else 0)) * h
        if j: cs = cs + (r * rr.uniform(-1, 1) + u * rr.uniform(-1, 1)) * j
        return cs, a, sa, off, shake

    # ---------- frames ----------
    def vignette(self):
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        d = np.sqrt(((xx - self.W / 2) / (self.W * .62)) ** 2 + ((yy - self.H / 2) / (self.H * .62)) ** 2)
        v = np.clip(1 - .5 * np.clip(d - .45, 0, 1.2) ** 1.5, .42, 1).astype(np.float32)[..., None]
        v = v * np.array([1.0, .96, .875], np.float32)[None, None, :]     # a warm sepia grade
        return np.clip(v * 255, 0, 255).astype(np.uint8)

    def grain(self, i):
        g = np.random.default_rng(100 + i).standard_normal((self.H // 2, self.W // 2)).astype(np.float32)
        g = cv2.resize(cv2.GaussianBlur(g, (0, 0), .7), (self.W, self.H)) * 4.0
        gp = cv2.merge([np.clip(g, 0, 255).astype(np.uint8)] * 3); gn = cv2.merge([np.clip(-g, 0, 255).astype(np.uint8)] * 3)
        return gp, gn

    def make_strips(self):
        side = None
        for o in self.S['overlays']:
            if o['el'] == 'strips': side = o.get('side', 'both')
        if not side: return []
        out = []; r = random.Random(self.S['seed'])
        sides = ['left', 'right'] if side == 'both' else [side]
        for k, sd in enumerate(sides):
            art = tex.strip_art(420, 1500, self.S['seed'] + k)
            if sd == 'bottom': art = cv2.rotate(art, cv2.ROTATE_90_CLOCKWISE)
            art = cv2.GaussianBlur(art, (0, 0), 6)
            art[..., :3] = (art[..., :3].astype(np.float32) * .62 + np.array((60, 44, 26), np.float32) * .25).clip(0, 255).astype(np.uint8)   # warm, in the shadow near the lens
            out.append({'img': art, 'side': sd, 'depth': 3.4, 'rot': r.uniform(-8, 8)})
        return out

    def frame(self, t):
        cam = self.cam_at(t); C, yaw, pitch = cam
        df = self.focus_at(t)
        plate = self.plate_dof(df)
        # the set: depth-aware parallax (a coarse map, then remap)
        g = 8; gw, gh = self.W // g + 2, self.H // g + 2
        xs = (np.arange(gw) * g + self.ox).astype(np.float32); ys = (np.arange(gh) * g + self.oy).astype(np.float32)
        X, Y = np.meshgrid(xs, ys)
        D = cv2.resize(self.depth, (self.PW, self.PH), interpolation=cv2.INTER_LINEAR) if not hasattr(self, 'Dfull') else self.Dfull
        self.Dfull = D
        Dg = D[np.clip(Y.astype(int), 0, self.PH - 1), np.clip(X.astype(int), 0, self.PW - 1)]
        dirs = self.f[None, None, :] + ((X - self.PW / 2) / self.fpx)[..., None] * self.r[None, None, :] - ((Y - self.PH / 2) / self.fpx)[..., None] * self.u[None, None, :]
        dirs = dirs / np.linalg.norm(dirs, axis=2, keepdims=True)
        P = self.C[None, None, :] + dirs * Dg[..., None]
        pp, _ = self.project_cam(P.reshape(-1, 3), cam); pp = pp.reshape(gh, gw, 2)
        mx = (X - (pp[..., 0] - X)).astype(np.float32); my = (Y - (pp[..., 1] - Y)).astype(np.float32)
        mx = cv2.resize(mx, (gw * g, gh * g), interpolation=cv2.INTER_LINEAR)[:self.H, :self.W]; my = cv2.resize(my, (gw * g, gh * g), interpolation=cv2.INTER_LINEAR)[:self.H, :self.W]
        m1, m2 = cv2.convertMaps(mx, my, cv2.CV_16SC2)
        out = cv2.remap(plate, m1, m2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # the layers: flat ones first, then the shadows, then the standing ones from far to near
        S = []
        for ly in self.L:
            st = self.state(ly, t)
            if st: S.append((ly, st))
        shake = max([s[1][4] for s in S] + [0])
        flat = [s for s in S if s[0]['on'] in ('ground', 'wall') or s[0].get('flat')]
        rest = [s for s in S if s not in flat]
        for ly, st in sorted(flat, key=lambda s: -s[0]['depth']): self.put(out, ly, st, cam, df, shadow=False)
        for ly, st in S:
            if ly.get('sh') and not (ly['on'] in ('ground', 'wall') or ly.get('flat')): self.put_shadow(out, ly, st, cam)
        for ly, st in sorted(flat, key=lambda s: -s[0]['depth']):
            if ly.get('sh') and ly.get('flat'): self.put_shadow(out, ly, st, cam)
        for ly, st in sorted(rest, key=lambda s: -s[0]['depth']): self.put(out, ly, st, cam, df, shadow=False)
        self.overlays(out, t, cam, S)
        self.put_strips(out, cam)
        # grade: vignette, flicker, grain, a hand-held shake on slams
        fl = 1 + .012 * math.sin(int(t * STOP) * 2.1)
        o8 = cv2.multiply(out, self.vig, scale=fl / 255.0)
        gp, gn = self.grains[int(t * STOP) % len(self.grains)]
        o8 = cv2.subtract(cv2.add(o8, gp), gn)
        if shake > .3:
            rr = random.Random(int(t * 100)); M = np.float32([[1, 0, rr.uniform(-shake, shake)], [0, 1, rr.uniform(-shake, shake)]])
            o8 = cv2.warpAffine(o8, M, (self.W, self.H), borderMode=cv2.BORDER_REFLECT)
        st0 = [s for s in self.S['steps'] if s['cam'] in ('whip-left', 'whip-right') and s['t'] <= t < s['t'] + .4]
        if st0:
            k = int(18 * math.sin(math.pi * (t - st0[0]['t']) / .4)) | 1
            if k > 2: o8 = cv2.blur(o8, (k, 1))
        return o8

    def homog(self, ly, cs, cam):
        pts, z = self.project_cam(cs, cam)
        if (z <= .1).any(): return None, None
        x0, y0, x1, y1 = ly['rect']; img = ly['img']
        # the layer image covers its rect in plate space; its 3D card covers the card corners projected by the base camera
        base, _ = self.proj(np.array(ly['corners']))
        Hb = cv2.getPerspectiveTransform(np.float32(base), np.float32(pts))
        T = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]], np.float64)
        F = np.array([[1, 0, -self.ox], [0, 1, -self.oy], [0, 0, 1]], np.float64)
        return F @ Hb @ T, pts

    def blur_layer(self, ly, sig):
        key = round(sig * 2) / 2
        if key < .6: return ly['img']
        c = ly.setdefault('_blur', {})
        if key not in c:
            if len(c) > 4: c.pop(next(iter(c)))
            im = ly['img']; pad = int(key * 3) + 2
            im2 = cv2.copyMakeBorder(im, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
            pm = im2.astype(np.float32); a = pm[..., 3:4] / 255; pm[..., :3] *= a
            pm = cv2.GaussianBlur(pm, (0, 0), key); a2 = np.maximum(pm[..., 3:4] / 255, 1e-4)
            o = np.dstack([np.clip(pm[..., :3] / a2, 0, 255), pm[..., 3]]).astype(np.uint8)
            c[key] = (o, pad)
        return c[key]

    def put(self, out, ly, st, cam, df, shadow=False):
        cs, a, sa, off, shake = st
        M, pts = self.homog(ly, cs, cam)
        if M is None: return
        sig = self.coc(ly['depth'], df) / 2
        b = self.blur_layer(ly, sig)
        img, pad = (b if isinstance(b, tuple) else (b, 0))
        if pad: M = M @ np.array([[1, 0, -pad], [0, 1, -pad], [0, 0, 1]], np.float64)
        self.blit(out, img, M, a)

    def put_shadow(self, out, ly, st, cam):
        cs, a, sa, off, shake = st
        if sa <= .01 or not ly.get('sh'): return
        simg, rect = ly['sh']
        # the shadow moves with the element's slide/drop offset, projected on the ground
        base_c = np.array(ly['corners']).mean(0); p0, _ = self.project_cam(base_c[None], cam); p1, _ = self.project_cam((base_c + np.array([off[0], off[1], 0]))[None], cam)
        cs0 = np.array(ly['corners']); pts0, _ = self.project_cam(cs0, cam); basep, _ = self.proj(cs0)
        Hb = cv2.getPerspectiveTransform(np.float32(basep), np.float32(pts0))
        # use only the translation/scale part of the camera move for the shadow (it lies on the set)
        T = np.array([[1, 0, rect[0]], [0, 1, rect[1]], [0, 0, 1]], np.float64); F = np.array([[1, 0, -self.ox + (p1 - p0)[0, 0]], [0, 1, -self.oy + (p1 - p0)[0, 1]], [0, 0, 1]], np.float64)
        self.blit(out, simg, F @ Hb @ T, sa, mult=True)

    def blit(self, out, img, M, alpha, mult=False):
        h, w = img.shape[:2]
        c = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], np.float64) @ M.T
        if (c[:, 2] <= 1e-6).any(): return
        c = c[:, :2] / c[:, 2:3]
        x0, y0 = max(0, int(math.floor(c[:, 0].min()))), max(0, int(math.floor(c[:, 1].min())))
        x1, y1 = min(self.W, int(math.ceil(c[:, 0].max())) + 1), min(self.H, int(math.ceil(c[:, 1].max())) + 1)
        if x1 <= x0 or y1 <= y0 or (x1 - x0) * (y1 - y0) > self.W * self.H * 4: return
        Mr = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]], np.float64) @ M
        wimg = cv2.warpPerspective(img, Mr, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        self.mix(out[y0:y1, x0:x1], wimg, alpha, mult)

    @staticmethod
    def mix(roi, rgba, alpha=1.0, mult=False):
        a = rgba[..., 3]
        if alpha < .999: a = cv2.multiply(a, np.full_like(a, 255), scale=alpha / 255.0)
        if mult:
            k = cv2.subtract(np.full_like(a, 255), cv2.multiply(a, np.full_like(a, 255), scale=.82 / 255.0))
            roi[:] = cv2.multiply(roi, cv2.merge([k, k, k]), scale=1 / 255.0); return
        a3 = cv2.merge([a, a, a])
        roi[:] = cv2.add(cv2.multiply(roi, cv2.subtract(np.full_like(a3, 255), a3), scale=1 / 255.0), cv2.multiply(rgba[..., :3], a3, scale=1 / 255.0))

    def target_box(self, it_id, S, cam):
        for ly, st in S:
            if ly.get('id') == it_id or (it_id is not None and self.S['ids'].get(it_id) == ly['item']):
                pts, _ = self.project_cam(st[0], cam); pts = pts - np.array([self.ox, self.oy])
                return pts
        return None

    def overlays(self, out, t, cam, S):
        for o in self.S['overlays']:
            el = o['el']
            if el == 'strips': continue
            t0 = o['t']; e = (t - t0) / ANIM_DUR['draw']
            if e < 0: continue
            e = min(1, math.floor(e * STOP * .7 * ANIM_DUR['draw'] * 2) / (STOP * .7 * ANIM_DUR['draw'] * 2)) if e < 1 else 1
            tu = o.get('tu'); fade = 1.0
            if tu and t >= tu: fade = max(0, 1 - (t - tu) / .4)
            if fade <= 0: continue
            pts = None
            groups = []
            if o.get('target') is not None:
                groups = [self.target_box(o['target'], S, cam)]
                # a number has a layer per character: all of its layers
                idx = self.S['ids'].get(o['target'])
                if idx is not None:
                    allp = [self.project_cam(st[0], cam)[0] - np.array([self.ox, self.oy]) for ly, st in S if ly['item'] == idx]
                    if allp: groups = [np.concatenate(allp)]
            if groups and groups[0] is not None: pts = groups[0]
            elif o.get('pos'): px = (o['pos'][0] + 1) / 2 * self.W; py = (1 - o['pos'][1]) / 2 * self.H; s = self.H * .12; pts = np.array([[px - s, py - s], [px + s, py + s]])
            style = o.get('style', 'underline') if el == 'line' else 'circle'
            if el == 'line' and style == 'route':
                a_ = self.anchor(o.get('from'), S, cam); b_ = self.anchor(o.get('to'), S, cam)
                if a_ is None or b_ is None: continue
                mid = (a_ + b_) / 2 + np.array([0, -abs(b_[0] - a_[0]) * .25]); path = [a_ * (1 - k) ** 2 + mid * 2 * k * (1 - k) + b_ * k * k for k in np.linspace(0, 1, 40)]
                self.ink(out, np.array(path), e, fade, dashed=True); continue
            if pts is None: continue
            x0, y0 = pts.min(0); x1, y1 = pts.max(0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; pad = float(o.get('pad', .15))
            rx, ry = (x1 - x0) / 2 * (1 + pad) + 10, (y1 - y0) / 2 * (1 + pad) + 10
            if style == 'circle':
                ang = np.linspace(-1.75, -1.75 + 2 * math.pi * 1.08, 90); jit = 1 + .03 * np.sin(ang * 3.3)
                path = np.stack([cx + rx * np.cos(ang) * jit, cy + ry * np.sin(ang) * jit * .98], 1)
            elif style == 'underline': path = np.array([[x0 - 10, y1 + 18], [x1 + 10, y1 + 12]])
            elif style == 'cross': path = np.array([[x0 - 8, y1], [x1 + 8, y0]])
            elif style == 'x':
                self.ink(out, np.array([[x0, y0], [x1, y1]]), min(1, e * 2), fade); path = np.array([[x1, y0], [x0, y1]]); e = max(0, e * 2 - 1)
            elif style == 'check': path = np.array([[x0, cy], [cx - (x1 - x0) * .1, y1], [x1, y0]])
            else: path = np.array([[x0, y1 + 14], [x1, y1 + 14]])
            self.ink(out, path, e, fade)
        # map routes
        for ly, st in S:
            if not ly.get('route_uv'): continue
            t0 = ly['t'] + ANIM_DUR.get(ly['anim'], .5) + .2; e = min(1, max(0, (t - t0) / 1.4))
            if e <= 0: continue
            cs = st[0]; uv = np.array(ly['route_uv'])
            bl, br, tr, tl = cs
            P = [tl + (tr - tl) * u + (bl - tl) * v for u, v in uv]
            pts, _ = self.project_cam(np.array(P), cam); pts = pts - np.array([self.ox, self.oy])
            dense = []
            for i in range(len(pts) - 1):
                for k in np.linspace(0, 1, 12, endpoint=False): dense.append(pts[i] * (1 - k) + pts[i + 1] * k)
            dense.append(pts[-1]); self.ink(out, np.array(dense), e, 1, dashed=False, width=.006)

    def anchor(self, ref, S, cam):
        if isinstance(ref, (list, tuple)): return np.array([(ref[0] + 1) / 2 * self.W, (1 - ref[1]) / 2 * self.H])
        b = self.target_box(ref, S, cam)
        return None if b is None else b.mean(0)

    def ink(self, out, path, e, fade, dashed=False, width=.0085):
        if e <= 0 or len(path) < 2: return
        seg = np.linalg.norm(np.diff(path, axis=0), axis=1); L = seg.sum(); want = L * e; acc = 0; pts = [path[0]]
        for i, s in enumerate(seg):
            if acc + s >= want: pts.append(path[i] + (path[i + 1] - path[i]) * ((want - acc) / max(1e-6, s))); break
            acc += s; pts.append(path[i + 1])
        pts = np.array(pts)
        lw = max(3, int(self.H * width)); x0, y0 = np.floor(pts.min(0) - lw * 3).astype(int); x1, y1 = np.ceil(pts.max(0) + lw * 3).astype(int)
        x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(self.W, x1), min(self.H, y1)
        if x1 <= x0 or y1 <= y0: return
        m = np.zeros((y1 - y0, x1 - x0), np.uint8); q = (pts - np.array([x0, y0])) * 4
        if dashed:
            for i in range(0, len(q) - 1, 2): cv2.line(m, tuple(np.int32(q[i])), tuple(np.int32(q[i + 1])), 255, lw, cv2.LINE_AA, shift=2)
        else: cv2.polylines(m, [np.int32(q)], False, 255, lw, cv2.LINE_AA, shift=2)
        if not hasattr(self, '_inkn'): self._inkn = (tex.noise(1024, 1024, 6, 11, 2) * 255).astype(np.uint8)
        nz = self._inkn[(y0 % 512):(y0 % 512) + (y1 - y0), (x0 % 512):(x0 % 512) + (x1 - x0)]
        if nz.shape != m.shape: nz = cv2.resize(self._inkn, (x1 - x0, y1 - y0))
        a = cv2.multiply(m, cv2.add(np.full_like(nz, 199), cv2.multiply(nz, np.full_like(nz, 255), scale=56 / 65025.0)), scale=(fade * .92) / 255.0)
        ink = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); ink[..., 0], ink[..., 1], ink[..., 2], ink[..., 3] = 150, 34, 18, a
        self.mix(out[y0:y1, x0:x1], ink)

    def put_strips(self, out, cam):
        if not self.strips: return
        C, yaw, pitch = cam; d = C - self.C; dx = d @ self.r; dz = d @ self.f
        for s in self.strips:
            if 'big' not in s:
                img = s['img']; h, w = img.shape[:2]; sc = self.H * 1.2 / h
                M = cv2.getRotationMatrix2D((w / 2, h / 2), s['rot'], sc); cw, ch = int(w * sc * 1.25) + 4, int(h * sc * 1.05) + 4
                M[0, 2] += cw / 2 - w / 2; M[1, 2] += ch / 2 - h / 2
                s['big'] = cv2.warpAffine(img, M, (cw, ch), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            big = s['big']; bh, bw = big.shape[:2]
            shift = max(-self.W * .1, min(self.W * .1, -dx * self.fpx / s['depth']))
            cx = (-self.W * .03 if s['side'] == 'left' else self.W * 1.03 if s['side'] == 'right' else self.W / 2) + shift
            cy = self.H * .55 if s['side'] != 'bottom' else self.H * 1.02
            x0, y0 = int(cx - bw / 2), int(cy - bh / 2)
            xs, ys, xe, ye = max(0, x0), max(0, y0), min(self.W, x0 + bw), min(self.H, y0 + bh)
            if xe <= xs or ye <= ys: continue
            self.mix(out[ys:ye, xs:xe], big[ys - y0:ye - y0, xs - x0:xe - x0], .96)
        return
        for s in self.strips:
            img = s['img']; h, w = img.shape[:2]
            sc = self.H * 1.2 / h * (1 + dz / max(.5, s['depth']) * .35)
            shift = -dx * self.fpx / s['depth'] - self.fpx * math.tan(math.radians(yaw)) * 0
            shift = max(-self.W * .1, min(self.W * .1, shift))
            if s['side'] == 'left': cx = -self.W * .03 + shift
            elif s['side'] == 'right': cx = self.W * 1.03 + shift
            else: cx = self.W / 2 + shift
            cy = self.H * .55 if s['side'] != 'bottom' else self.H * 1.02
            M = cv2.getRotationMatrix2D((w / 2, h / 2), s['rot'], sc); M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
            M3 = np.vstack([M, [0, 0, 1]])
            self.blit(out, img, M3, .96)

def write_video(scene, path, fps=25, n=None, preset='veryfast', crf=18, t0=0.0):
    n = n or int(round(scene.dur * fps))
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{scene.W}x{scene.H}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', preset, '-crf', str(crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(scene.frame(t0 + k / fps).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: die('ffmpeg failed writing ' + path)
    return n
