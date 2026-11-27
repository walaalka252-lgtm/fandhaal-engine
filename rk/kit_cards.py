"""Red Kinetic Talk 2: glass heroes on black platforms, the black list card, grids, the white-and-red background
and the running red edge light. (From the fourth pass of the kit; the user's notes:)
- no letter-by-letter type animation;
- every element moves: 3D flips and sways, icons turn on a turntable, light sweeps, rising sparks;
- a red light runs around the edges of the cards (and of the speaker's corner window, in rk2.py);
- cards like the VEEPS reference (red panels with dark-red lines, repeated-word panels, black UI lists);
- glass-and-red icons like the two icon sheets (big ones on black platforms, small ones in the lists)."""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from . import draw as D
from .util import clamp, prog, ease_out_cubic, ease_in_cubic
from . import kit_ui as ui
from . import kit_glass as glass

over, put, text_sprite, tlen, cap_h, rr = ui.over, ui.put, ui.text_sprite, ui.tlen, ui.cap_h, ui.rr
eoc, eic, eio, eoq, back, lerp = ui.eoc, ui.eic, ui.eio, ui.eoq, ui.back, ui.lerp
RED, INK, WHITE = ui.RED, ui.INK, ui.WHITE
DARK_RED, PANEL_RED = ui.C('#5A0610'), ui.C('#E3162B')
CARD_BLACK, BORDER, SUB = ui.C('#0B0B0E'), ui.C('#24242A'), ui.C('#8C8F99')
GLOW = ui.C('#FF2436')
MONT = ui.FP['mont']

_MF = {}


def mont(size):
    k = int(round(size))
    if k not in _MF:
        _MF[k] = ImageFont.truetype(MONT, max(4, k))
    return _MF[k]


def eq(u):
    u = clamp(u)
    return 16 * u ** 5 if u < 0.5 else 1 - (-2 * u + 2) ** 5 / 2


# ================================================================ 3D, light, sparks
def place3d(frame, spr, cx, cy, scale=1.0, rx=0.0, ry=0.0, op=1.0, persp=1700.0):
    """Draw a sprite as a flat card turned in 3D: rx tilts it back/forward, ry turns it left/right (degrees)."""
    if op <= 0.003 or scale <= 0.001:
        return
    h, w = spr.shape[:2]
    if abs(rx) < 0.05 and abs(ry) < 0.05:
        D.place(frame, spr, cx, cy, scale=scale, op=op)
        return
    hw, hh = w * scale / 2, h * scale / 2
    a, b = math.radians(rx), math.radians(ry)
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    dst = []
    for x, y in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)):
        x1, z1 = x * cb, x * sb
        y1, z2 = y * ca - z1 * sa, y * sa + z1 * ca
        f = persp / max(200.0, persp + z2)
        dst.append((cx + x1 * f, cy + y1 * f))
    dst = np.float32(dst)
    H_, W_ = frame.shape[:2]
    bx0, by0 = max(0, int(np.floor(dst[:, 0].min()))), max(0, int(np.floor(dst[:, 1].min())))
    bx1, by1 = min(W_, int(np.ceil(dst[:, 0].max()))), min(H_, int(np.ceil(dst[:, 1].max())))
    if bx1 - bx0 < 2 or by1 - by0 < 2:
        return
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), dst - np.float32([bx0, by0]))
    out = cv2.warpPerspective(spr, M, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    over(frame, out, bx0, by0, op)


_GL = {}


def run_glow(w, h, r, phase, pad=26, th=3.0, strength=1.0):
    """A red light running around a rounded rectangle (two bright spots chasing each other), with its soft glow.
    Returns a premultiplied sprite of size (h + 2 pad, w + 2 pad)."""
    w, h = int(w), int(h)
    k = (w, h, int(r), pad, round(th, 1))
    if k not in _GL:
        if len(_GL) > 60:
            _GL.clear()
        W, H = w + 2 * pad, h + 2 * pad
        ring = np.zeros((H, W), np.float32)
        ring[pad:pad + h, pad:pad + w] = np.clip(D.rrect_alpha(w, h, r) - D.rrect_alpha(w, h, r, inset=th), 0, 1)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ang = np.arctan2((yy - H / 2) / max(1, H), (xx - W / 2) / max(1, W))
        _GL[k] = (ring, ang)
    ring, ang = _GL[k]
    c1 = np.clip(np.cos(ang - phase), 0, 1) ** 6
    c2 = np.clip(np.cos(ang - phase - math.pi), 0, 1) ** 6
    inten = 0.22 + 0.78 * (c1 + c2)
    core = ring * inten
    sm = cv2.resize(core, (max(1, core.shape[1] // 2), max(1, core.shape[0] // 2)), interpolation=cv2.INTER_AREA)
    gl = cv2.resize(cv2.GaussianBlur(sm, (0, 0), max(1.0, pad / 5)), (core.shape[1], core.shape[0]), interpolation=cv2.INTER_LINEAR)
    a = np.clip((core + gl * 3.2) * strength, 0, 1)
    hot = np.clip(core * (c1 + c2) * 1.2, 0, 1)[..., None]
    rgb = GLOW * (1 - 0.55 * hot) + WHITE * 0.55 * hot
    return np.concatenate([rgb * a[..., None], a[..., None]], axis=2).astype(np.float32)


def sweep(spr, t, period=2.4, width=0.16, strength=0.55):
    """A diagonal light band slides across the sprite's opaque parts every `period` seconds."""
    h, w = spr.shape[:2]
    u = (t % period) / period * 1.8 - 0.4
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = (xx / w + yy / h * 0.6) / 1.6 - u
    band = np.exp(-(d / width) ** 2) * strength
    a = spr[..., 3]
    out = spr.copy()
    out[..., :3] = np.minimum(a[..., None], out[..., :3] + (band * a)[..., None])
    return out


_SPARK = {}


def spark(d):
    d = max(4, int(d))
    if d not in _SPARK:
        yy, xx = np.mgrid[0:d, 0:d].astype(np.float32)
        r = np.hypot(xx - d / 2, yy - d / 2) / (d / 2)
        a = np.clip(1 - r, 0, 1) ** 2.2
        core = np.clip(1 - r * 2.5, 0, 1)[..., None]
        rgb = GLOW * (1 - core) + WHITE * core
        _SPARK[d] = np.concatenate([rgb * a[..., None], a[..., None]], axis=2).astype(np.float32)
    return _SPARK[d]


def sparks(frame, t, t0, cx, cy, wspan, height, size, n=9, op=1.0, seed=0):
    """Small red sparks rising and fading above (cx, cy)."""
    if t < t0:
        return
    for i in range(n):
        ph = ((t - t0) * 0.55 + i / n + seed * 0.13) % 1.0
        x = cx + (((i * 0.618 + seed * 0.37) % 1.0) - 0.5) * wspan + math.sin((t + i) * 2.1) * wspan * 0.05
        y = cy - ph * height
        a = math.sin(ph * math.pi) * op * clamp((t - t0) * 2)
        D.place(frame, spark(size * (0.6 + 0.6 * ((i * 0.37) % 1.0))), x, y, op=a)


def wrap_glow(buf, p, w, h, r, t, strength=1.0, th=3.0):
    """Paint the running red edge light around a card that sits inside `buf` at (p, p) with size w × h."""
    pad = int(min(p, 30))
    g = run_glow(w, h, r, t * 2.1, pad=pad, th=th, strength=strength)
    over(buf, g, p - pad, p - pad)


# ================================================================ cards
class ListCard:
    """A black card that flips in in 3D and sways; small caps title; rows slide in one after another, their glass
    icons turning in; a red light runs around its edge."""

    def __init__(self, sp, rw, rh, fmt):
        self.sp = sp
        n = len(sp['rows'])
        self.u = min(rw * 0.9 / 600, rh * 0.9 / (120 + 118 * n))
        u = self.u
        self.W, self.H = int(600 * u), int((120 + 118 * n) * u)
        self.P = 30
        spr = np.zeros((self.H + 2 * self.P, self.W + 2 * self.P, 4), np.float32)
        over(spr, rr(self.W, self.H, 30 * u, CARD_BLACK), self.P, self.P)
        ring = np.clip(D.rrect_alpha(self.W, self.H, 30 * u) - D.rrect_alpha(self.W, self.H, 30 * u, inset=1.5), 0, 1)
        over(spr, D.to_sprite(ring, BORDER), self.P, self.P)
        self.base = spr
        self.icons = [glass.icon(r['icon'], int(84 * u), glow=False) for r in sp['rows']]

    def draw(self, frame, t, cx, cy, g, vis, t_end):
        u, P = self.u, self.P
        vis = max(vis, min(r['t'] for r in self.sp['rows']) - 0.55)
        a = prog(t, vis, 0.6)
        b = prog(t, t_end, 0.38)
        if a <= 0 or b >= 1:
            return
        buf = self.base.copy()
        title = self.sp.get('title')
        if title:
            ta = eoc(prog(t, vis + 0.15, 0.35))
            spr, ox, oy, adv = text_sprite(title.upper(), 'sb', 19 * u, WHITE)
            over(buf, spr, P + 44 * u - ox, P + 64 * u - oy + (1 - ta) * 10 * u, 0.75 * ta)
            over(buf, rr(max(2, 60 * u * ta), 4 * u, 2 * u, GLOW), P + 44 * u, P + 78 * u, ta)
        rows = self.sp['rows']
        drift = -prog(t, vis, max(1.0, t_end - vis)) * 8 * u
        times = [max(r['t'], vis + 0.2) for r in rows]
        for i, (r, ic) in enumerate(zip(rows, self.icons)):
            ra = prog(t, times[i], 0.5)
            if ra <= 0:
                continue
            e = eoq(ra)
            nxt = times[i + 1] if i + 1 < len(rows) else 1e9
            dim = 1 - 0.35 * prog(t, nxt, 0.3)
            out_i = eic(prog(t, t_end - 0.05 + i * 0.05, 0.22))
            op = clamp(ra * 2) * dim * (1 - out_i)
            y = P + (104 + 118 * i) * u + drift
            xoff = (1 - e) * 60 * u
            if dim > 0.99:      # the row being said: a soft red bar behind it
                over(buf, rr(max(4, (self.W - 48 * u) * e), 100 * u, 22 * u, ui.C('#2A0A10')), P + 24 * u, y - 4 * u, 0.9 * op)
                over(buf, rr(5 * u, 64 * u, 2.5 * u, GLOW), P + 26 * u, y + 14 * u, op)
            turn = math.cos((1 - e) * math.pi * 1.5)          # the icon turns in on its axis
            isz = ic.shape[1]
            icw = max(2, int(isz * abs(turn)))
            ics = cv2.resize(ic, (icw, ic.shape[0]), interpolation=cv2.INTER_AREA)
            over(buf, ics, P + 30 * u - isz * 0.12 + (isz - icw) / 2 + xoff, y - ic.shape[0] * 0.12 + 4 * u, op)
            put(buf, r['title'], 'sb', 30 * u, WHITE, P + 140 * u + xoff, y + 46 * u, 'l', op)
            put(buf, r['sub'], 'm', 22 * u, SUB, P + 140 * u + xoff * 1.3, y + 80 * u, 'l', op)
            if self.sp.get('bars'):              # a thin bar that rushes to full: he wants it all, fast
                bx, bw = P + 372 * u + xoff, 170 * u
                over(buf, rr(bw, 8 * u, 4 * u, ui.C('#2A2A32')), bx, y + 38 * u, op)
                fe = eoc(prog(t, times[i] + 0.2, 0.42))
                if fe > 0:
                    fw = max(8 * u, bw * fe)
                    gm = np.zeros((int(8 * u) + 30, int(fw) + 30), np.float32)
                    gm[15:15 + int(8 * u), 15:15 + int(fw)] = 1
                    sm = cv2.resize(gm, (max(1, gm.shape[1] // 2), max(1, gm.shape[0] // 2)), interpolation=cv2.INTER_AREA)
                    gl = cv2.resize(cv2.GaussianBlur(sm, (0, 0), max(1.0, 3 * u)), (gm.shape[1], gm.shape[0]))
                    over(buf, D.to_sprite(np.clip(gl * 1.4, 0, 1).astype(np.float32), GLOW), bx - 15, y + 38 * u - 15, op)
                    over(buf, rr(fw, 8 * u, 4 * u, GLOW), bx, y + 38 * u, op)
                    pc = int(round(100 * fe))
                    put(buf, f'{pc}%', 'b', 17 * u, WHITE if fe >= 1 else SUB, bx + bw, y + 74 * u, 'r', op)
        wrap_glow(buf, P, self.W, self.H, 30 * u, t, clamp(a * 2), th=2.5)
        ea, eb = back(a, 1.15), eic(b)
        rx = 70 * (1 - ea) - 60 * eb + 2.5 * math.sin((t - vis) * 0.9)
        ry = 18 * (1 - ea) + 5 * math.sin((t - vis) * 0.7 + 0.5)
        place3d(frame, buf, cx, cy + (1 - ea) * 30 * u, scale=0.96 + 0.04 * ea, rx=rx, ry=ry, op=clamp(a * 3) * (1 - eb) * g)


class Hero:
    """A big glass icon on a black platform: the platform swings up, the icon rises spinning, then keeps turning
    gently on its turntable and floating, light sweeps over it, red sparks rise; a label comes up."""

    def __init__(self, sp, rw, rh, fmt):
        self.sp = sp
        lab, kick = sp.get('label'), sp.get('kicker')
        lh = 0.16 if lab else 0.0
        kh = 0.09 if kick else 0.0
        self.Wp = int(min(rw * 0.78, rh * (1 - lh - kh) * 1.12))
        self.base, self.front, self.pcx, self.pty, self.hy = glass.platform(self.Wp)
        self.S = int(self.Wp * 0.56)
        self.icon = glass.icon(sp['icon'], self.S)
        self.ls = min(self.Wp * 0.15, rw * 0.9 / max(1, tlen(lab, 'b', 100)) * 100) if lab else 0
        self.lab, self.kick, self.rh, self.kh = lab, kick, rh, kh
        if lab:
            f = mont(self.ls)
            im = Image.new('L', (int(f.getlength(lab)) + 20, int(self.ls * 1.5)), 0)
            ImageDraw.Draw(im).text((10, 0), lab, font=f, fill=255)
            self.lab_spr = D.to_sprite(np.asarray(im, np.float32) / 255.0, INK)

    def draw(self, frame, t, cx, cy, g, vis, t_end):
        sp = self.sp
        a = prog(t, vis, 0.55)
        b = eic(prog(t, t_end, 0.35))
        if a <= 0 or b >= 1:
            return
        bh = self.base.shape[0]
        H = bh + self.S * 0.62 + (self.ls * 1.6 if self.lab else 0) + self.rh * self.kh
        top = cy - H / 2
        if self.kick:
            ka = eoc(prog(t, max(self.kick[1], vis), 0.35))
            spr, ox, oy, adv = text_sprite(self.kick[0].upper(), 'sb', max(16, self.rh * 0.035), INK)
            over(frame, spr, cx - adv / 2 - ox, top + self.rh * self.kh * 0.6 - oy + (1 - ka) * 10, 0.7 * ka * (1 - b) * g)
        py = top + self.rh * self.kh + self.S * 0.62
        ea = back(a, 1.3)
        op = clamp(a * 2.5) * (1 - b) * g
        sc = (0.75 + 0.25 * ea) * (1 - 0.1 * b)
        prx = 60 * (1 - ea) + 50 * b             # the platform swings up from lying flat
        place3d(frame, self.base, cx, py + bh / 2, scale=sc, rx=prx, op=op)
        ti = max(sp.get('t_icon', vis), vis) + 0.15
        ia = prog(t, ti, 0.9)
        if ia > 0:
            e = eoq(ia)
            hole_y = py + bh / 2 + (self.hy - bh / 2) * sc
            bob = math.sin((t - ti) * 2.6) * self.S * 0.03
            rise = (1 - e) * self.S * 0.45 + b * self.S * 0.3
            ry = (1 - e) * 540 + 22 * math.sin((t - ti) * 1.3) * e
            rx = 8 * math.sin((t - ti) * 0.9) * e
            ic = sweep(self.icon, t - ti + 0.6, 2.6) if ia >= 1 else self.icon
            sparks(frame, t, ti + 0.3, cx, hole_y, self.Wp * 0.45, self.S * 1.1, max(6, self.S * 0.05), 8, 0.85 * op, seed=int(self.S) % 7)
            place3d(frame, ic, cx, hole_y - 0.42 * self.S * sc + rise + bob, scale=sc, rx=rx, ry=ry, op=clamp(ia * 3) * (1 - b) * g)
            place3d(frame, self.front, cx, py + bh / 2, scale=sc, rx=prx, op=op)
        if self.lab:
            la = eoq(prog(t, max(sp.get('t_label', vis + 0.35), vis + 0.35), 0.5))
            if la > 0:
                place3d(frame, self.lab_spr, cx, py + bh * 0.95 + self.ls * 0.9 + (1 - la) * 18, rx=-80 * (1 - la), op=clamp(la * 2) * (1 - b) * g)


class HeroGrid:
    def __init__(self, sp, rw, rh, fmt):
        items = sp['items']
        n = len(items)
        best = None
        for cols in range(1, n + 1):
            rows = math.ceil(n / cols)
            cw, ch = rw / cols, rh / rows
            Wp = min(cw * 0.86, ch * 0.78 / 0.95)
            if best is None or Wp > best[0]:
                best = (Wp, cols, rows, cw, ch)
        self.Wp, self.cols, self.rows, self.cw, self.ch = best
        self.subs = [(Hero(dict(icon=it['icon'], label=it['label'], t_icon=it['t'], t_label=it['t'] + 0.25), self.cw, self.ch, fmt), it['t'])
                     for it in items]

    def draw(self, frame, t, cx, cy, g, vis, t_end):
        for i, (h, ti) in enumerate(self.subs):
            r, c = divmod(i, self.cols)
            h.draw(frame, t, cx + (c - (self.cols - 1) / 2) * self.cw, cy + (r - (self.rows - 1) / 2) * self.ch, g, max(vis, ti - 0.2), t_end)


class Combo2:
    def __init__(self, sp, rw, rh, fmt):
        parts = sp['parts']
        ws = [p.get('w', 1.0 / len(parts)) for p in parts]
        tot = sum(ws)
        self.side = (rw > rh * 1.3) and not sp.get('stack', False)
        self.subs, off = [], 0.0
        for p, w in zip(parts, ws):
            f = w / tot
            if self.side:
                sw, sh, ox, oy = rw * f, rh, -rw / 2 + (off + f / 2) * rw, 0.0
            else:
                sw, sh, ox, oy = rw, rh * f, 0.0, -rh / 2 + (off + f / 2) * rh
            off += f
            q = dict(p)
            q.setdefault('t1', sp['t1'])
            self.subs.append((make(q, sw, sh, fmt), ox, oy, p))

    def draw(self, frame, t, cx, cy, g, vis, t_end):
        for c, ox, oy, p in self.subs:
            c.draw(frame, t, cx + ox, cy + oy, g, max(vis, p.get('t_in', vis)), min(t_end, p.get('t_out', t_end)))


KINDS = {'list': ListCard, 'hero': Hero, 'grid': HeroGrid, 'combo': Combo2}


def make(sp, rw, rh, fmt):
    return KINDS[sp['kind']](sp, rw, rh, fmt)


# ================================================================ background and the speaker window's edge
def background(t, W, H, dx=0.0):
    """White and red mixed: a white field with soft red light pooled in two corners and a faint pink drift.
    dx slides the field right (the side panel carries it in and out)."""
    w, h = max(8, W // 8), max(8, H // 8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = xx / w - dx / W, yy / h
    asp = W / H
    tall = H > W
    img = np.ones((h, w, 3), np.float32)
    blobs = [((0.96 if not tall else 0.98) + 0.03 * math.sin(t * 0.37), 0.04 + 0.04 * math.cos(t * 0.31), 0.62 if not tall else 0.75, 0.66, ui.C('#E3162B')),
             (0.02 + 0.03 * math.cos(t * 0.33), (0.98 if not tall else 0.99) + 0.03 * math.sin(t * 0.27), 0.5 if not tall else 0.62, 0.5, ui.C('#E3162B')),
             (0.6 + 0.08 * math.sin(t * 0.19), 0.5 + 0.08 * math.cos(t * 0.23), 0.42, 0.16, ui.C('#FF7A88'))]
    for bx, by, r, a, c in blobs:
        dx = (x - bx) * (asp if not tall else 1.0)
        dy = (y - by) * (1.0 if not tall else 1 / asp)
        m = (a * np.exp(-(dx * dx + dy * dy) / (r * r) * 2.4))[..., None]
        img = img * (1 - m) + c * m
    return cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)


def window_glow(frame, x, y, w, h, r, t, strength=1.0):
    """The running red light around the speaker's corner window."""
    pad = 28
    g = run_glow(w, h, max(1, r), t * 2.1 + 0.8, pad=pad, th=3.5, strength=strength)
    over(frame, g, x - pad, y - pad)
