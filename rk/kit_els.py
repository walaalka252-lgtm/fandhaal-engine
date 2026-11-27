"""Red Kinetic Talk v2 kit, fifth pass (the user's notes on v5): no red paper with words on it, many more
elements, each one moving. Every idea becomes a black UI card (like the VEEPS reference) with glass-and-red
icons and a red light running round its edge: a balance that tips, a speedometer, a route that draws itself to
a pin, ranking bars, avatars that pop in, stamps that slam down, a 3D road, a timeline, a rising chart, a long
road. Small glass icons float round the cards."""
import math
import numpy as np
import cv2
from . import draw as D
from .util import clamp, prog
from . import kit_ui as ui
from . import kit_cards as ui2
from . import kit_glass as glass

over, put, text_sprite, tlen, rr, cap_h = ui.over, ui.put, ui.text_sprite, ui.tlen, ui.rr, ui.cap_h
eoc, eic, eio, eoq, back, lerp = ui.eoc, ui.eic, ui.eio, ui.eoq, ui.back, ui.lerp
C = ui.C
RED, WHITE, INK = ui.RED, ui.WHITE, ui.INK
GLOW, CARD, BORDER, SUB = ui2.GLOW, ui2.CARD_BLACK, ui2.BORDER, ui2.SUB
D1, D2, D3, D4, D5 = C('#141419'), C('#1D1D23'), C('#2A2A32'), C('#3A3A44'), C('#5A5A66')
LIGHT = C('#ECECF1')
place3d, wrap_glow = ui2.place3d, ui2.wrap_glow


# ================================================================ helpers
def spring(x, w=12.0, z=6.0):
    """0 → 1 with an overshoot and a damped wobble; x = seconds since the push."""
    if x <= 0:
        return 0.0
    return 1.0 - math.exp(-z * x) * math.cos(w * x)


def place4(dst, spr, cx, cy, scale=1.0, rot=0.0, op=1.0):
    """A premultiplied sprite centred at (cx, cy), scaled and turned (degrees, clockwise), onto a 3/4-channel buffer."""
    if op <= 0.003 or scale <= 0.002:
        return
    h, w = spr.shape[:2]
    if abs(scale - 1) < 1e-3 and abs(rot) < 0.05:
        over(dst, spr, cx - w / 2, cy - h / 2, op)
        return
    r = math.radians(rot)
    c, s = math.cos(r) * scale, math.sin(r) * scale
    L = np.array([[c, -s], [s, c]])
    pts = (np.array([[0, 0], [w, 0], [0, h], [w, h]], np.float64) - [w / 2, h / 2]) @ L.T + [cx, cy]
    x0, y0 = int(math.floor(pts[:, 0].min())) - 1, int(math.floor(pts[:, 1].min())) - 1
    x1, y1 = int(math.ceil(pts[:, 0].max())) + 1, int(math.ceil(pts[:, 1].max())) + 1
    t = np.array([cx - x0, cy - y0]) - L @ np.array([w / 2, h / 2])
    M = np.hstack([L, t[:, None]]).astype(np.float64)
    out = cv2.warpAffine(spr, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    over(dst, out, x0, y0, op)


class Mask:
    """Antialiased drawing (OpenCV, supersampled) into an alpha mask h × w; coordinates in px of the mask."""

    def __init__(self, h, w, ss=2):
        self.h, self.w, self.ss = int(h), int(w), ss
        self.m = np.zeros((self.h * ss, self.w * ss), np.uint8)

    def _p(self, x, y):
        return (int(round(x * self.ss * 16)), int(round(y * self.ss * 16)))

    def _t(self, th):
        return max(1, int(round(th * self.ss)))

    def line(self, p0, p1, th, v=255):
        cv2.line(self.m, self._p(*p0), self._p(*p1), v, self._t(th), cv2.LINE_AA, 4)
        return self

    def poly(self, pts, th=None, v=255, closed=False):
        a = np.int32([[round(x * self.ss * 16), round(y * self.ss * 16)] for x, y in pts])
        if len(a) < 2:
            return self
        if th is None:
            cv2.fillPoly(self.m, [a], v, cv2.LINE_AA, 4)
        else:
            cv2.polylines(self.m, [a], closed, v, self._t(th), cv2.LINE_AA, 4)
        return self

    def circle(self, c, r, th=None, v=255):
        cv2.circle(self.m, self._p(*c), max(1, int(round(r * self.ss * 16))), v, -1 if th is None else self._t(th), cv2.LINE_AA, 4)
        return self

    def arc(self, c, r, a0, a1, th, v=255):
        R = max(1, int(round(r * self.ss * 16)))
        if a1 - a0 > 0.2:
            cv2.ellipse(self.m, self._p(*c), (R, R), 0, a0, a1, v, self._t(th), cv2.LINE_AA, 4)
        return self

    def ellipse(self, c, ax, ay, a0=0, a1=360, th=None, v=255):
        cv2.ellipse(self.m, self._p(*c), (max(1, int(round(ax * self.ss * 16))), max(1, int(round(ay * self.ss * 16)))), 0, a0, a1, v,
                    -1 if th is None else self._t(th), cv2.LINE_AA, 4)
        return self

    def get(self):
        if self.ss == 1:
            return self.m.astype(np.float32) / 255.0
        return cv2.resize(self.m, (self.w, self.h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0


def tint(m, col, a=1.0):
    return D.to_sprite(np.clip(m * a, 0, 1).astype(np.float32), col)


def glow_spr(m, sigma, col=GLOW, k=1.0):
    sm = cv2.resize(m, (max(1, m.shape[1] // 2), max(1, m.shape[0] // 2)), interpolation=cv2.INTER_AREA)
    g = cv2.resize(cv2.GaussianBlur(sm, (0, 0), max(0.8, sigma / 2)), (m.shape[1], m.shape[0]), interpolation=cv2.INTER_LINEAR)
    return D.to_sprite(np.clip(g * k, 0, 1).astype(np.float32), col)


_CH = {}


def chip(text, size, fill, col=WHITE, key='b', icon=None):
    """A pill with a word (and a small glass icon at its left)."""
    k = (text, int(round(size)), tuple(np.round(fill, 3)), tuple(np.round(col, 3)), key, icon)
    if k not in _CH:
        if len(_CH) > 600:
            _CH.clear()
        spr, ox, oy, adv = text_sprite(text, key, size, col)
        h = int(size * 2.0)
        isz = int(size * 1.35)
        icw = int(size * 1.6) if icon else 0
        w = int(adv + size * 1.3 + icw)
        out = rr(w, h, h / 2, fill).copy()
        x = size * 0.65
        if icon:
            ic = glass.icon(icon, isz, glow=False)
            over(out, ic, x + isz / 2 - ic.shape[1] / 2 - size * 0.1, h / 2 - ic.shape[0] / 2)
            x += icw
        over(out, spr, x - ox, (h + cap_h(key, size)) / 2 - oy)
        _CH[k] = out
    return _CH[k]


def label_spr(text, key, size, col):
    spr, ox, oy, adv = text_sprite(text, key, size, col)
    return spr, ox, oy, adv


def path_pts(wp, n=360):
    """Catmull-Rom through the waypoints: dense points and their cumulative length (0..1)."""
    wp = np.asarray(wp, np.float64)
    P = np.vstack([wp[0] * 2 - wp[1], wp, wp[-1] * 2 - wp[-2]])
    out = []
    seg = len(wp) - 1
    per = max(4, n // seg)
    for i in range(seg):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for k in range(per):
            s = k / per
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (-p0 + 3 * p1 - 3 * p2 + p3) * s ** 3))
    out.append(wp[-1])
    pts = np.array(out)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    return pts, d / d[-1]


def at_frac(pts, cum, f):
    f = clamp(f)
    i = int(np.searchsorted(cum, f))
    if i <= 0:
        return pts[0], 0
    if i >= len(cum):
        return pts[-1], len(cum) - 1
    u = (f - cum[i - 1]) / max(1e-9, cum[i] - cum[i - 1])
    return pts[i - 1] + (pts[i] - pts[i - 1]) * u, i


def burst(buf, t, t0, x, y, rad, n=10, size=10, op=1.0, seed=0):
    """Red sparks flying out of a point (a landing, a goal reached)."""
    x_ = t - t0
    if x_ <= 0 or x_ > 0.9:
        return
    for i in range(n):
        ang = (i / n + seed * 0.13) * math.tau + 0.3 * math.sin(i * 1.7)
        dist = rad * eoc(x_ / 0.9) * (0.7 + 0.3 * ((i * 0.618) % 1))
        a = (1 - x_ / 0.9) * op
        place4(buf, ui2.spark(size * (0.7 + 0.5 * ((i * 0.37) % 1))), x + math.cos(ang) * dist, y + math.sin(ang) * dist, op=a)


def sparks4(buf, t, t0, cx, cy, wspan, height, size, n=9, op=1.0, seed=0):
    """Small red sparks rising and fading above (cx, cy), onto a card buffer."""
    if t < t0:
        return
    for i in range(n):
        ph = ((t - t0) * 0.55 + i / n + seed * 0.13) % 1.0
        x = cx + (((i * 0.618 + seed * 0.37) % 1.0) - 0.5) * wspan + math.sin((t + i) * 2.1) * wspan * 0.05
        y = cy - ph * height
        a = math.sin(ph * math.pi) * op * clamp((t - t0) * 2)
        place4(buf, ui2.spark(size * (0.6 + 0.6 * ((i * 0.37) % 1.0))), x, y, op=a)


def ring_pulse(buf, t, t0, x, y, r0, r1, th, period=1.1, op=1.0, col=GLOW):
    """Rings spreading out from a point, again and again."""
    if t < t0:
        return
    for k in range(2):
        ph = ((t - t0) / period + k * 0.5) % 1.0
        r = r0 + (r1 - r0) * eoc(ph)
        a = (1 - ph) * op * clamp((t - t0) * 3)
        if a < 0.02:
            continue
        S = int(2 * r + 4 * th + 4)
        m = Mask(S, S).circle((S / 2, S / 2), r, th=th).get()
        over(buf, tint(m, col, a), x - S / 2, y - S / 2)


_AV = {}


def avatar(r):
    """A round avatar: a soft grey person on dark glass, with a thin light ring."""
    r = int(r)
    if r not in _AV:
        S = 2 * r + 6
        c = S / 2
        disc = Mask(S, S).circle((c, c), r).get()
        base = tint(disc, D3)
        person = Mask(S, S)
        person.circle((c, c - 0.2 * r), 0.33 * r)
        person.ellipse((c, c + 0.68 * r), 0.62 * r, 0.46 * r)
        pm = person.get() * disc
        over(base, tint(pm, C('#C9CAD2')), 0, 0)
        ring = Mask(S, S).circle((c, c), r - 1, th=2.2).get()
        over(base, tint(ring, C('#55555F')), 0, 0)
        hi = Mask(S, S).arc((c, c), r - 3, 200, 300, 2.0).get()
        over(base, tint(hi, WHITE, 0.35), 0, 0)
        _AV[r] = base
    return _AV[r]


# ================================================================ floating glass icons
def make_floats(spec, u, blur=False):
    out = []
    for i, (kind, fx, fy, S) in enumerate(spec):
        ic = glass.icon(kind, int(S * u))
        if blur:
            pad = int(S * u * 0.12)
            ic = D.gblur(np.pad(ic, ((pad, pad), (pad, pad), (0, 0))), max(1.0, S * u * 0.035))
        out.append((ic, fx, fy, i))
    return out


def draw_floats(frame, t, cx, cy, hw, hh, floats, vis, eb, g, u, back_=False):
    """Glass icons round an element: each pops in turning, bobs and keeps turning a little."""
    for ic, fx, fy, i in floats:
        fa = prog(t, vis + (0.25 if back_ else 0.45) + 0.18 * i, 0.6 if back_ else 0.55)
        if fa <= 0:
            continue
        bob = math.sin((t - vis) * (1.3 if back_ else 2.0) + i * 1.9) * (14 if back_ else 9) * u
        drift = math.sin((t - vis) * 0.5 + i) * (10 if back_ else 0) * u
        x = cx + fx * hw + drift
        y = cy + fy * hh + bob
        sc = (0.7 + 0.3 * eoq(fa)) if back_ else back(fa, 1.6)
        op = clamp(fa * 3) * (1 - eb) * g * (0.75 if back_ else 1.0)
        place3d(frame, ic if back_ or fa < 1 else ui2.sweep(ic, t + i * 0.7, 2.8), x, y, scale=sc,
                rx=8 * math.sin((t - vis) * 1.1 + i), ry=(1 - eoq(fa)) * (90 if back_ else 300) + 25 * math.sin((t - vis) * 1.3 + i * 2.1), op=op)


class Deco:
    """Only floating glass icons, round a region (to sit with an element that has none of its own)."""

    def __init__(self, sp, rw, rh, fmt):
        self.sp, self.hw, self.hh = sp, rw * 0.45, rh * 0.45
        self.u = min(rw / 900.0, rh / 600.0) if fmt == '16' else min(rw / 700.0, rh / 700.0)
        self.u = max(0.6, min(1.3, self.u))
        self.front = make_floats(sp.get('float', []), self.u)
        self.back = make_floats(sp.get('bgfloat', []), self.u, blur=True)

    def draw(self, frame, t, cx, cy, g, vis, t_end):
        b = eic(prog(t, t_end, 0.38))
        if t < vis or b >= 1:
            return
        draw_floats(frame, t, cx, cy, self.hw, self.hh, self.back, vis, b, g, self.u, True)
        draw_floats(frame, t, cx, cy, self.hw, self.hh, self.front, vis, b, g, self.u)


# ================================================================ the card base
class Card:
    """A black card with a thin border; it flips in in 3D, sways, a red light runs round its edge; subclasses
    paint what moves inside it. Small glass icons can float round it (sp['float'])."""
    BW, BH, R = 640, 420, 30

    def __init__(self, sp, rw, rh, fmt):
        self.sp, self.fmt = sp, fmt
        k = sp.get('fill', 0.9)
        self.u = u = min(rw * k / self.BW, rh * k / self.BH)
        self.W, self.H = int(self.BW * u), int(self.BH * u)
        self.P = 30
        spr = np.zeros((self.H + 2 * self.P, self.W + 2 * self.P, 4), np.float32)
        over(spr, rr(self.W, self.H, self.R * u, CARD), self.P, self.P)
        ring = np.clip(D.rrect_alpha(self.W, self.H, self.R * u) - D.rrect_alpha(self.W, self.H, self.R * u, inset=1.5), 0, 1)
        over(spr, D.to_sprite(ring, BORDER), self.P, self.P)
        self.base = spr
        self.floats = make_floats(sp.get('float', []), u)
        self.bgfloats = make_floats(sp.get('bgfloat', []), u, blur=True)
        self.setup()

    def setup(self):
        pass

    def t_vis(self, vis):
        return vis

    def shake(self, t):
        return 0.0

    def paint(self, buf, t, vis, t_end, a):
        pass

    def title(self, buf, t, vis, text, op=1.0):
        u, P = self.u, self.P
        ta = eoc(prog(t, vis + 0.15, 0.35)) * op
        if ta <= 0.01:
            return
        spr, ox, oy, adv = text_sprite(text.upper(), 'sb', 19 * u, WHITE)
        over(buf, spr, P + 40 * u - ox, P + 52 * u - oy + (1 - ta) * 10 * u, 0.75 * ta)
        over(buf, rr(max(2, 56 * u * ta), 4 * u, 2 * u, GLOW), P + 40 * u, P + 64 * u, ta)

    def draw(self, frame, t, cx, cy, g, vis, t_end):
        vis = self.t_vis(vis)
        a = prog(t, vis, 0.6)
        b = prog(t, t_end, 0.38)
        if a <= 0 or b >= 1:
            return
        buf = self.base.copy()
        tt = self.sp.get('title')
        if tt:
            self.title(buf, t, vis, tt)
        self.paint(buf, t, vis, t_end, a)
        wrap_glow(buf, self.P, self.W, self.H, self.R * self.u, t, clamp(a * 2), th=2.5)
        ea, eb = back(a, 1.15), eic(b)
        op = clamp(a * 3) * (1 - eb) * g
        draw_floats(frame, t, cx, cy, self.W / 2, self.H / 2, self.bgfloats, vis, eb, g, self.u, True)
        if self.sp.get('enter') == 'turn':
            rx = 4 * (1 - ea) - 50 * eb + 2.0 * math.sin((t - vis) * 0.9)
            ry = -75 * (1 - ea) + 5 * math.sin((t - vis) * 0.7 + 0.5)
        else:
            rx = 70 * (1 - ea) - 60 * eb + 2.5 * math.sin((t - vis) * 0.9)
            ry = 18 * (1 - ea) + 5 * math.sin((t - vis) * 0.7 + 0.5)
        place3d(frame, buf, cx + self.shake(t), cy + (1 - ea) * 30 * self.u, scale=0.96 + 0.04 * ea, rx=rx, ry=ry, op=op)
        draw_floats(frame, t, cx, cy, self.W / 2, self.H / 2, self.floats, vis, eb, g, self.u)


# ================================================================ a balance: direction weighs more than speed
class Balance(Card):
    BW, BH = 720, 520

    def setup(self):
        u, W, H, sp = self.u, self.W, self.H, self.sp
        self.px, self.py = W / 2, 200 * u                       # pivot, card-local
        self.Lh, self.drop = 240 * u, 118 * u
        bw, bh = int(2 * self.Lh + 44 * u), max(4, int(16 * u))
        beam = rr(bw, bh, bh / 2, LIGHT).copy()
        over(beam, rr(int(2 * self.Lh), max(2, int(3 * u)), 1.5 * u, GLOW), 22 * u, bh / 2 - 1.5 * u)
        self.beam = beam
        base_y = H - 52 * u
        m = Mask(H, W).poly([(W / 2 - 13 * u, self.py), (W / 2 + 13 * u, self.py), (W / 2 + 64 * u, base_y), (W / 2 - 64 * u, base_y)])
        stand = tint(m.get(), D3)
        m2 = Mask(H, W).poly([(W / 2 - 13 * u, self.py), (W / 2 - 3 * u, self.py), (W / 2 - 24 * u, base_y), (W / 2 - 64 * u, base_y)])
        over(stand, tint(m2.get(), D4), 0, 0)
        over(stand, rr(250 * u, 18 * u, 9 * u, D4), W / 2 - 125 * u, base_y - 6 * u)
        self.stand = stand
        pw, ph = int(196 * u), int(48 * u)
        self.pw = pw
        pm = Mask(ph + 8, pw + 8).ellipse((pw / 2 + 4, 8 * u), pw / 2, ph - 10 * u, 0, 180).get()
        pan = tint(pm, D3)
        over(pan, tint(Mask(ph + 8, pw + 8).ellipse((pw / 2 + 4, 8 * u), pw / 2, 7 * u).get(), D5), 0, 0)
        over(pan, tint(Mask(ph + 8, pw + 8).ellipse((pw / 2 + 4, 8 * u), pw / 2, 7 * u, th=2.2 * u).get(), GLOW), 0, 0)
        self.pan = pan
        self.ic = [glass.icon(sp['left']['icon'], int(120 * u)), glass.icon(sp['right']['icon'], int(120 * u))]
        self.ch = [chip(sp['left']['label'], 24 * u, RED), chip(sp['right']['label'], 24 * u, D4)]
        S = int(48 * u)
        self.hub = tint(Mask(S, S).circle((S / 2, S / 2), 18 * u).get(), LIGHT)
        dot = Mask(S, S).circle((S / 2, S / 2), 7.5 * u).get()
        self.hub_dot = tint(dot, GLOW)
        self.hub_glow = glow_spr(np.pad(dot, S // 2), 7 * u, GLOW, 2.2)

    def paint(self, buf, t, vis, t_end, a):
        u, P, sp = self.u, self.P, self.sp
        tl = max(vis + 0.45, sp['left'].get('t', 0))
        tr = max(tl + 0.6, sp['right']['t'])
        th = 12.5 * spring(t - tl - 0.12, 9, 4.5) - 3.8 * spring(t - tr - 0.12, 11, 5)
        th += 0.8 * math.sin((t - vis) * 1.5) * clamp(t - tl)
        r = math.radians(th)
        over(buf, self.stand, P, P)
        ends = [(self.px - self.Lh * math.cos(r), self.py + self.Lh * math.sin(r)),
                (self.px + self.Lh * math.cos(r), self.py - self.Lh * math.sin(r))]
        strings = Mask(self.H, self.W)
        pans = []
        for k, (ex, ey) in enumerate(ends):
            tk = tl if k == 0 else tr
            x = t - tk - 0.12
            sw = math.radians(7) * math.sin(x * 7) * math.exp(-2.4 * x) if x > 0 else 0.0
            sw += math.radians(1.2) * math.sin((t - vis) * 1.7 + k)
            pcx, pcy = ex + math.sin(sw) * self.drop, ey + math.cos(sw) * self.drop
            strings.line((ex, ey), (pcx - self.pw * 0.45, pcy), 2.2 * u).line((ex, ey), (pcx + self.pw * 0.45, pcy), 2.2 * u)
            pans.append((pcx, pcy, tk))
        over(buf, tint(strings.get(), D5), P, P)
        place4(buf, self.beam, P + self.px, P + self.py, rot=-th)
        over(buf, self.hub_glow, P + self.px - self.hub_glow.shape[1] / 2, P + self.py - self.hub_glow.shape[0] / 2, 0.6 + 0.4 * math.sin(t * 3))
        over(buf, self.hub, P + self.px - self.hub.shape[1] / 2, P + self.py - self.hub.shape[0] / 2)
        over(buf, self.hub_dot, P + self.px - self.hub_dot.shape[1] / 2, P + self.py - self.hub_dot.shape[0] / 2)
        for k, (pcx, pcy, tk) in enumerate(pans):
            over(buf, self.pan, P + pcx - self.pan.shape[1] / 2, P + pcy - 8 * u - 4)
        for k, (pcx, pcy, tk) in enumerate(pans):
            f = (t - (tk - 0.3)) / 0.42
            if f <= 0:
                continue
            if f < 1:
                yoff = -(1 - f * f) * 300 * u
            else:
                x = t - tk - 0.12
                yoff = -abs(math.sin(x * 9)) * 24 * u * math.exp(-x * 6)
            ic = self.ic[k]
            iy = pcy - 50 * u + yoff
            ici = ui2.sweep(ic, t + k, 2.6) if f > 1.5 else ic
            place4(buf, ici, P + pcx, P + iy, op=clamp(f * 4))
            burst(buf, t, tk + 0.12, P + pcx, P + pcy - 10 * u, 110 * u, n=9, size=12 * u, seed=k)
            la = back(prog(t, tk + 0.05, 0.4), 1.6)
            if la > 0:
                chs = self.ch[k]
                place4(buf, chs, P + pcx, P + pcy + 52 * u, scale=la, op=clamp(la * 2))
        sparks4(buf, t, tl + 0.5, P + pans[0][0], P + pans[0][1] - 40 * u, 120 * u, 170 * u, max(6, 12 * u), 7, 0.9, seed=3)


# ================================================================ a speedometer
class Gauge(Card):
    BW, BH = 600, 500

    def setup(self):
        u, W, H = self.u, self.W, self.H
        self.cx, self.cy, self.R, self.th = W / 2, 312 * u, 196 * u, 26 * u
        m = Mask(H, W).arc((self.cx, self.cy), self.R, 180, 360, self.th)
        track = tint(m.get(), D3)
        fast = self.sp.get('mode', 'fast') == 'fast'
        zone = Mask(H, W).arc((self.cx, self.cy), self.R, 306 if fast else 180, 360 if fast else 228, self.th).get()
        over(track, tint(zone, C('#4A1218') if fast else C('#3C3C46')), 0, 0)
        ticks = Mask(H, W)
        for k in range(21):
            ang = math.radians(180 + 9 * k)
            r1 = self.R - self.th / 2 - 10 * u
            r0 = r1 - (24 * u if k % 5 == 0 else 12 * u)
            ticks.line((self.cx + r0 * math.cos(ang), self.cy + r0 * math.sin(ang)), (self.cx + r1 * math.cos(ang), self.cy + r1 * math.sin(ang)),
                       (3.4 if k % 5 == 0 else 1.8) * u)
        over(track, tint(ticks.get(), D5), 0, 0)
        self.track = track
        self.icon = glass.icon(self.sp.get('icon', 'bolt'), int(92 * u))
        S = int(70 * u)
        self.hub = tint(Mask(S, S).circle((S / 2, S / 2), 24 * u).get(), LIGHT)
        self.hub_dot = tint(Mask(S, S).circle((S / 2, S / 2), 9 * u).get(), GLOW)
        self.lab = label_spr(self.sp['label'], 'xb', 56 * u, WHITE)
        self.sub = label_spr(self.sp.get('sub', ''), 'm', 22 * u, SUB) if self.sp.get('sub') else None
        rng = np.random.RandomState(7)
        self.streaks = [(rng.uniform(80, 470), rng.uniform(90, 300), rng.uniform(0, 1)) for _ in range(9)]

    def value(self, t, vis):
        tg = max(vis + 0.35, self.sp.get('t_go', vis + 0.35))
        if self.sp.get('mode', 'fast') == 'fast':
            v = 0.06 + 0.86 * spring(t - tg, 10, 4.2)
            v += 0.012 * math.sin(t * 57) * clamp((t - tg - 0.5) * 2) + 0.008 * math.sin(t * 31)
        else:
            v = 0.04 + 0.2 * eio(prog(t, tg, 2.6)) + 0.006 * math.sin(t * 2.3)
        return clamp(v, 0, 1.06), tg

    def paint(self, buf, t, vis, t_end, a):
        u, P = self.u, self.P
        fast = self.sp.get('mode', 'fast') == 'fast'
        v, tg = self.value(t, vis)
        if fast and t > tg:                       # motion streaks across the card
            sm = Mask(self.H, self.W, ss=1)
            for x0, y0, ph in self.streaks:
                x = (x0 - ((t - tg) * 900 + ph * 600) % 700) * u
                sm.line((x, y0 * u), (x + 120 * u, y0 * u), 2.2 * u)
            over(buf, tint(sm.get(), D3, 0.9 * clamp((t - tg) * 2)), P, P)
        over(buf, self.track, P, P)
        ang = 180 + 180 * v
        col = GLOW if fast else LIGHT
        fm = Mask(self.H, self.W).arc((self.cx, self.cy), self.R, 180, min(360, ang), self.th).get()
        over(buf, glow_spr(fm, 10 * u, GLOW, 1.2 if fast else 0.5), P, P)
        over(buf, tint(fm, col), P, P)
        ra = math.radians(ang)
        tip = self.R - 34 * u
        nm = Mask(self.H, self.W)
        nx, ny = math.cos(ra), math.sin(ra)
        px_, py_ = -ny, nx
        cx, cy = self.cx, self.cy
        nm.poly([(cx + px_ * 10 * u - nx * 26 * u, cy + py_ * 10 * u - ny * 26 * u), (cx + nx * tip + px_ * 1.6 * u, cy + ny * tip + py_ * 1.6 * u),
                 (cx + nx * tip - px_ * 1.6 * u, cy + ny * tip - py_ * 1.6 * u), (cx - px_ * 10 * u - nx * 26 * u, cy - py_ * 10 * u - ny * 26 * u)])
        nmm = nm.get()
        over(buf, glow_spr(nmm, 6 * u, GLOW, 0.8), P, P)
        over(buf, tint(nmm, WHITE), P, P)
        over(buf, self.hub, P + cx - self.hub.shape[1] / 2, P + cy - self.hub.shape[0] / 2)
        over(buf, self.hub_dot, P + cx - self.hub_dot.shape[1] / 2, P + cy - self.hub_dot.shape[0] / 2)
        la = eoq(prog(t, tg - 0.1, 0.45))
        spr, ox, oy, adv = self.lab
        over(buf, spr, P + cx - adv / 2 - ox, P + cy + 100 * u - oy + (1 - la) * 20 * u, la)
        if self.sub:
            spr, ox, oy, adv = self.sub
            over(buf, spr, P + cx - adv / 2 - ox, P + cy + 140 * u - oy, la * 0.9)
        ia = back(prog(t, tg - 0.2, 0.5), 1.7)
        if ia > 0:
            place4(buf, ui2.sweep(self.icon, t, 2.2) if ia >= 1 else self.icon, P + self.W - 78 * u, P + 82 * u + math.sin(t * 3.1) * 6 * u,
                   scale=ia, rot=8 * math.sin(t * 2.4), op=clamp(ia * 2))


# ================================================================ a route drawing itself to the goal
class Route(Card):
    BW, BH = 900, 460

    def setup(self):
        u, W, H = self.u, self.W, self.H
        g = Mask(H, W, ss=1)
        step = 56 * u
        x = 34 * u
        while x < W - 20 * u:
            g.line((x, 84 * u), (x, H - 24 * u), max(1.0, 1.2 * u))
            x += step
        y = 96 * u
        while y < H - 20 * u:
            g.line((24 * u, y), (W - 24 * u, y), max(1.0, 1.2 * u))
            y += step
        self.grid = tint(g.get(), D2)
        wp = [(96, 372), (210, 380), (290, 300), (330, 214), (440, 186), (540, 262), (630, 318), (720, 250), (770, 172), (800, 160)]
        self.pts, self.cum = path_pts(np.array(wp, np.float64) * u)
        self.pin = glass.icon('pin', int(120 * u))
        self.start = glass.icon(self.sp.get('start_icon', 'users'), int(78 * u))
        S = int(64 * u)
        self.walker = tint(Mask(S, S).circle((S / 2, S / 2), 11 * u).get(), WHITE)
        self.walker_ring = tint(Mask(S, S).circle((S / 2, S / 2), 19 * u, th=4 * u).get(), GLOW)
        self.chips = {k: chip(v, 22 * u, RED if k == 'goal' else D4, icon=ic) for k, (v, ic) in self.sp['chips'].items()}

    def paint(self, buf, t, vis, t_end, a):
        u, P, sp = self.u, self.P, self.sp
        tr, tg, tre = sp['t_road'], sp['t_goal'], sp['t_reach']
        over(buf, self.grid, P, P, clamp(a * 2))
        pd = eoc(prog(t, max(vis + 0.2, tr - 0.2), 1.1))
        if pd > 0:
            dm = Mask(self.H, self.W)
            n = 46
            for k in range(n):
                f0, f1 = k / n, (k + 0.55) / n
                if f0 > pd:
                    break
                i0 = int(np.searchsorted(self.cum, f0))
                i1 = int(np.searchsorted(self.cum, min(f1, pd)))
                if i1 > i0:
                    dm.poly(self.pts[i0:i1 + 1], th=4 * u)
            over(buf, tint(dm.get(), D5), P, P)
        pw = eio(prog(t, tg - 0.2, max(0.6, tre - tg + 0.2)))
        if pw > 0:
            (wx, wy), i = at_frac(self.pts, self.cum, pw)
            sm = Mask(self.H, self.W).poly(np.vstack([self.pts[:i], [[wx, wy]]]), th=7 * u).get()
            over(buf, glow_spr(sm, 8 * u, GLOW, 1.5), P, P)
            over(buf, tint(sm, GLOW), P, P)
        sa = back(prog(t, vis + 0.3, 0.45), 1.6)
        x0, y0 = self.pts[0]
        if sa > 0:
            place4(buf, self.start, P + x0, P + y0 - 36 * u + math.sin(t * 2.6) * 4 * u, scale=sa, op=clamp(sa * 2))
        ga = prog(t, tg - 0.35, 0.47)
        gx, gy = self.pts[-1]
        if ga > 0:
            if ga < 1:
                yoff = -(1 - ga * ga) * 260 * u
            else:
                x = t - tg - 0.12
                yoff = -abs(math.sin(x * 9)) * 20 * u * math.exp(-x * 5)
            ring_pulse(buf, t, tg + 0.1, P + gx, P + gy + 4 * u, 14 * u, 70 * u, 3 * u, 1.2, 0.8)
            place4(buf, ui2.sweep(self.pin, t, 2.5) if ga >= 1 else self.pin, P + gx, P + gy - 52 * u + yoff, op=clamp(ga * 4))
        if pw > 0:
            (wx, wy), _ = at_frac(self.pts, self.cum, pw)
            pul = 1 + 0.15 * math.sin(t * 6)
            place4(buf, self.walker_ring, P + wx, P + wy, scale=pul)
            place4(buf, self.walker, P + wx, P + wy)
        burst(buf, t, tre, P + gx, P + gy - 20 * u, 150 * u, n=12, size=13 * u)
        for k, (tk, x, y) in (('road', (tr, x0 + 40 * u, y0 + 46 * u)), ('goal', (tg + 0.1, gx - 125 * u, gy - 52 * u)),
                              ('reach', (tre + 0.1, gx - 120 * u, gy + 70 * u))):
            if k not in self.chips:
                continue
            ca = back(prog(t, tk, 0.45), 1.6)
            if ca > 0:
                c = self.chips[k]
                place4(buf, c, P + clamp(x, c.shape[1] / 2 + 20 * u, self.W - c.shape[1] / 2 - 20 * u), P + y, scale=ca, op=clamp(ca * 2))


# ================================================================ ranking bars: the biggest problem
class Rank(Card):
    BW, BH = 660, 470

    def setup(self):
        u = self.u
        self.hot_icon = glass.icon(self.sp.get('icon', 'bolt'), int(64 * u), glow=False)
        self.lab = label_spr(self.sp['label'], 'sb', 30 * u, WHITE)
        self.tag = chip(self.sp.get('tag', 'UGU WAAWEYN'), 18 * u, RED)

    def paint(self, buf, t, vis, t_end, a):
        u, P, sp, W = self.u, self.P, self.sp, self.W
        vals = sp.get('vals', [1.0, 0.72, 0.55, 0.38])
        th = max(vis + 0.3, sp.get('t_hot', vis + 0.3))
        for i, v in enumerate(vals):
            ti = th if i == 0 else vis + 0.45 + 0.14 * i
            ra = prog(t, ti, 0.5)
            if ra <= 0:
                continue
            e = eoq(ra)
            y = P + (118 + 86 * i) * u
            xo = (1 - e) * 50 * u
            op = clamp(ra * 2.5)
            bc = RED if i == 0 else D3
            S = int(44 * u)
            badge = tint(Mask(S, S).circle((S / 2, S / 2), 20 * u).get(), bc)
            over(buf, badge, P + 38 * u + xo, y - 4 * u, op)
            put(buf, str(i + 1), 'b', 20 * u, WHITE, P + 38 * u + S / 2 + xo, y + S / 2 + 3 * u, 'c', op)
            x_l = P + 100 * u + xo
            if i == 0:
                spr, ox, oy, adv = self.lab
                over(buf, spr, x_l - ox, y + 30 * u - oy, op)
                place4(buf, self.hot_icon, x_l + adv + 30 * u, y + 18 * u + math.sin(t * 3) * 3 * u, rot=10 * math.sin(t * 2.2), op=op)
                tga = back(prog(t, max(ti + 0.4, sp.get('t_tag', ti + 0.6)), 0.45), 1.8)
                if tga > 0:
                    place4(buf, self.tag, x_l + adv + 80 * u + self.tag.shape[1] / 2, y + 18 * u, scale=tga, op=clamp(tga * 2))
            else:
                over(buf, rr(130 * u * (1.2 - 0.15 * i), 14 * u, 7 * u, D3), x_l, y + 12 * u, op)
            bw = W - 140 * u
            over(buf, rr(bw, 12 * u, 6 * u, D2), x_l, y + 46 * u, op)
            fe = back(prog(t, ti + 0.15, 0.7), 1.2)
            if fe > 0:
                fw = max(12 * u, bw * v * fe)
                bar = rr(fw, 12 * u, 6 * u, GLOW if i == 0 else D5)
                if i == 0:
                    gm = np.zeros((int(12 * u) + 40, int(fw) + 40), np.float32)
                    gm[20:20 + int(12 * u), 20:20 + int(fw)] = 1
                    over(buf, glow_spr(gm, 8 * u, GLOW, 1.4), x_l - 20, y + 46 * u - 20, op)
                    bar = ui2.sweep(bar, t, 1.8, 0.2, 0.6)
                over(buf, bar, x_l, y + 46 * u, op)


# ================================================================ people: avatars pop in
class People(Card):
    BW, BH = 700, 480

    def setup(self):
        u = self.u
        self.r = 40 * u
        self.av = avatar(self.r)
        S = int(34 * u)
        bd = tint(Mask(S, S).circle((S / 2, S / 2), 15 * u).get(), GLOW)
        b = glass.icon('bolt', int(24 * u), glow=False)
        over(bd, b, S / 2 - b.shape[1] / 2, S / 2 - b.shape[0] / 2)
        self.badge = bd
        self.n = self.sp.get('n', 10)

    def paint(self, buf, t, vis, t_end, a):
        u, P, sp, W = self.u, self.P, self.sp, self.W
        t_all = sp.get('t_all')
        k = prog(t, t_all - 0.15, 0.3) if t_all else 0.0
        if sp.get('ptitle'):
            self.title(buf, t, vis, sp['ptitle'], 1 - k)
        if k > 0 and sp.get('ptitle2'):
            self.title(buf, t, vis, sp['ptitle2'], k)
        cols = 5
        for i in range(self.n):
            r_, c_ = divmod(i, cols)
            x = P + W / 2 + (c_ - 2) * 116 * u
            y = P + 150 * u + r_ * 120 * u
            ti = vis + 0.3 + 0.07 * i
            pa = back(prog(t, ti, 0.45), 1.7)
            if pa <= 0:
                continue
            bump = 0.0
            if t_all and t > t_all + 0.04 * i:
                x_ = t - t_all - 0.04 * i
                bump = 0.12 * math.sin(min(x_, 0.35) / 0.35 * math.pi)
            bob = math.sin((t - vis) * 2.2 + i * 0.9) * 4 * u
            place4(buf, self.av, x, y + bob, scale=pa * (1 + bump), op=clamp(pa * 2))
            if t_all:
                ba = back(prog(t, t_all + 0.04 * i, 0.35), 1.9)
                if ba > 0:
                    place4(buf, self.badge, x + self.r * 0.72, y - self.r * 0.72 + bob, scale=ba, op=clamp(ba * 2))
        ta = sp.get('t_age')
        if ta:
            sa = prog(t, ta - 0.2, 0.6)
            if sa > 0:
                e = eoq(sa)
                y = P + 418 * u
                x0, x1 = P + 70 * u, P + W - 70 * u
                over(buf, rr(x1 - x0, 10 * u, 5 * u, D3), x0, y - 5 * u, clamp(sa * 3))
                lo, hi = sp.get('age', (20, 29))
                f = lambda v: x0 + (x1 - x0) * (v - 10) / 50.0
                c = (f(lo) + f(hi)) / 2
                xl, xh = lerp(c, f(lo), e), lerp(c, f(hi), e)
                over(buf, rr(max(4, xh - xl), 10 * u, 5 * u, GLOW), xl, y - 5 * u)
                S = int(30 * u)
                hd = tint(Mask(S, S).circle((S / 2, S / 2), 12 * u).get(), WHITE)
                for xv, val in ((xl, lo), (xh, hi)):
                    over(buf, hd, xv - S / 2, y - S / 2)
                    put(buf, str(val), 'b', 20 * u, WHITE, xv, y - 22 * u, 'c', e)
                for v in (10, 60):
                    put(buf, str(v), 'm', 17 * u, SUB, f(v), y + 36 * u, 'c', clamp(sa * 2) * 0.8)


# ================================================================ stamps on the wrong things
class Stamp(Card):
    BW, BH = 660, 440

    def setup(self):
        u = self.u
        self.icons = [glass.icon(r['icon'], int(80 * u), glow=False) for r in self.sp['rows']]
        self.labs = [label_spr(r['title'], 'sb', 34 * u, WHITE) for r in self.sp['rows']]
        self.subs = [label_spr(r.get('sub', ''), 'm', 20 * u, SUB) for r in self.sp['rows']]
        S = int(100 * u)
        m = Mask(S, S).circle((S / 2, S / 2), 40 * u, th=7 * u)
        k = 17 * u
        m.line((S / 2 - k, S / 2 - k), (S / 2 + k, S / 2 + k), 9 * u).line((S / 2 + k, S / 2 - k), (S / 2 - k, S / 2 + k), 9 * u)
        mm = m.get()
        st = glow_spr(np.pad(mm, 20), 6 * u, GLOW, 0.9)
        over(st, tint(np.pad(mm, 20), GLOW), 0, 0)
        self.stamp = st

    def times(self):
        return [r['t'] for r in self.sp['rows']]

    def shake(self, t):
        s = 0.0
        for ts in self.times():
            x = t - ts - 0.18
            if x > 0:
                s += 10 * self.u * math.exp(-x * 12) * math.sin(x * 75)
        return s

    def paint(self, buf, t, vis, t_end, a):
        u, P, W = self.u, self.P, self.W
        rows = self.sp['rows']
        for i, (r, ic, lab, sub) in enumerate(zip(rows, self.icons, self.labs, self.subs)):
            ti = max(vis + 0.25 + 0.2 * i, min(r['t'] - 0.9, vis + 0.5 + 0.35 * i))     # never a long empty card
            ra = prog(t, ti, 0.5)
            if ra <= 0:
                continue
            e = eoq(ra)
            y = P + (150 + 140 * i) * u
            xo = (1 - e) * 60 * u
            op = clamp(ra * 2.5)
            over(buf, rr(W - 60 * u, 112 * u, 22 * u, D1), P + 30 * u, y - 56 * u, op)
            place4(buf, ic, P + 86 * u + xo, y, op=op)
            spr, ox, oy, adv = lab
            over(buf, spr, P + 150 * u + xo - ox, y + 4 * u - oy, op)
            if r.get('sub'):
                s2, ox2, oy2, adv2 = sub
                over(buf, s2, P + 150 * u + xo - ox2, y + 38 * u - oy2, op * 0.9)
            ts = r['t']
            sk = eoc(prog(t, ts + 0.1, 0.28))
            if sk > 0:
                lw = adv * sk
                over(buf, rr(max(4, lw), 6 * u, 3 * u, GLOW), P + 146 * u, y - 8 * u)
            sa = prog(t, ts - 0.05, 0.25)
            if sa > 0:
                sc = 1 + 1.3 * (1 - eoq(sa))
                place4(buf, self.stamp, P + W - 92 * u, y, scale=sc, rot=-14 + 10 * (1 - sa), op=clamp(sa * 3))
                burst(buf, t, ts + 0.18, P + W - 92 * u, y, 90 * u, n=8, size=10 * u, seed=i)


# ================================================================ a 3D road, someone walking it slowly
class Road3D(Card):
    BW, BH = 860, 620

    def setup(self):
        u, W, H = self.u, self.W, self.H
        self.vx, self.vy = W / 2, 150 * u
        self.by = H - 26 * u
        self.hw0, self.hw1 = 7 * u, 340 * u
        L, R = (self.vx - self.hw0, self.vy), (self.vx + self.hw0, self.vy)
        BL, BR = (self.vx - self.hw1, self.by), (self.vx + self.hw1, self.by)
        rm = Mask(H, W).poly([L, R, BR, BL]).get()
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        shade = np.clip((yy * H - self.vy) / max(1, self.by - self.vy), 0, 1)
        col = D1[None, None, :] * (1 - shade[..., None]) + D3[None, None, :] * shade[..., None]
        road = np.concatenate([col * rm[..., None], rm[..., None]], axis=2).astype(np.float32)
        gm = Mask(H, W)
        for k in range(-6, 7):
            if k == 0:
                continue
            gm.line((self.vx, self.vy), (self.vx + k * 230 * u, self.by + 80 * u), 1.4 * u)
        for s in (0.18, 0.36, 0.58, 0.82):
            y = self.vy + (self.by - self.vy) * s * s
            gm.line((20 * u, y), (W - 20 * u, y), 1.2 * u)
        ground = tint(gm.get() * (1 - rm) * np.clip((yy * H - self.vy) / (self.by - self.vy), 0, 1), D3)
        em = Mask(H, W).line(L, BL, 3.5 * u).line(R, BR, 3.5 * u).get()
        hz = np.zeros((H, W), np.float32)
        hz[max(0, int(self.vy) - 2):int(self.vy) + 2, int(40 * u):int(W - 40 * u)] = 1
        self.static = np.zeros((H, W, 4), np.float32)
        over(self.static, ground, 0, 0)
        over(self.static, glow_spr(hz, 22 * u, GLOW, 0.9), 0, 0)
        over(self.static, road, 0, 0)
        over(self.static, glow_spr(em, 7 * u, GLOW, 1.3), 0, 0)
        over(self.static, tint(em, GLOW), 0, 0)
        self.pin = glass.icon('pin', int(96 * u))
        self.person = glass.icon(self.sp.get('walker', 'users'), int(110 * u))
        self.chip = chip(self.sp['chip'], 24 * u, RED, icon='shield') if self.sp.get('chip') else None

    def ys(self, s):
        return self.vy + (self.by - self.vy) * s * s, self.hw0 + (self.hw1 - self.hw0) * s * s

    def paint(self, buf, t, vis, t_end, a):
        u, P, sp = self.u, self.P, self.sp
        over(buf, self.static, P, P, clamp(a * 2))
        dm = Mask(self.H, self.W)
        n, speed = 9, sp.get('speed', 0.09)
        for k in range(n):
            s0 = (k / n + (t - vis) * speed) % 1.0
            s1 = min(1.0, s0 + 0.045)
            y0, w0 = self.ys(s0)
            y1, w1 = self.ys(s1)
            if y1 - y0 < 0.5:
                continue
            k0, k1 = w0 * 0.035, w1 * 0.035
            dm.poly([(self.vx - k0, y0), (self.vx + k0, y0), (self.vx + k1, y1), (self.vx - k1, y1)])
        over(buf, tint(dm.get(), LIGHT, 0.85), P, P)
        pa = back(prog(t, vis + 0.4, 0.5), 1.6)
        if pa > 0:
            place4(buf, ui2.sweep(self.pin, t, 2.7) if pa >= 1 else self.pin, P + self.vx, P + self.vy - 44 * u + math.sin(t * 2.2) * 4 * u,
                   scale=pa, op=clamp(pa * 2))
            ring_pulse(buf, t, vis + 0.6, P + self.vx, P + self.vy, 8 * u, 60 * u, 2.5 * u, 1.4, 0.7)
        wa = prog(t, vis + 0.5, 0.6)
        if wa > 0:
            s = 0.84 - 0.2 * clamp((t - vis - 0.5) / max(1.0, t_end - vis - 0.5))
            y, w = self.ys(s)
            sc = 0.55 + 0.6 * s
            step = abs(math.sin((t - vis) * 3.0))
            sh = Mask(int(60 * u), int(160 * u)).ellipse((80 * u, 30 * u), 60 * u * sc, 12 * u * sc).get()
            over(buf, tint(sh, C('#000000'), 0.5 * clamp(wa * 2)), P + self.vx - 80 * u, P + y - 30 * u + 26 * u * sc)
            place4(buf, self.person, P + self.vx, P + y - 50 * u * sc - step * 8 * u * sc, scale=sc * eoq(wa), op=clamp(wa * 2))
        if self.chip is not None:
            ca = back(prog(t, sp.get('t_chip', vis + 0.8), 0.5), 1.6)
            if ca > 0:
                place4(buf, self.chip, P + self.W / 2, P + self.H - 70 * u, scale=ca, op=clamp(ca * 2))


# ================================================================ a timeline that fills slowly
class Progress(Card):
    BW, BH = 720, 420

    def setup(self):
        u = self.u
        self.big = label_spr(self.sp['big'], 'xb', 40 * u, WHITE)
        self.star = glass.icon(self.sp.get('end_icon', 'star'), int(84 * u))

    def paint(self, buf, t, vis, t_end, a):
        u, P, sp, W = self.u, self.P, self.sp, self.W
        tb = max(vis + 0.3, sp.get('t_big', vis + 0.3))
        ba = eoq(prog(t, tb, 0.5))
        spr, ox, oy, adv = self.big
        over(buf, spr, P + 40 * u - ox, P + 150 * u - oy + (1 - ba) * 24 * u, ba)
        y = P + 290 * u
        x0, x1 = P + 56 * u, P + W - 110 * u
        over(buf, rr(x1 - x0, 14 * u, 7 * u, D3), x0, y - 7 * u, clamp(a * 2))
        tf = max(vis + 0.4, sp.get('t_fill', vis + 0.4))
        p = eio(prog(t, tf, max(1.0, t_end - tf - 0.35)))
        marks = (0.25, 0.5, 0.75)
        S = int(40 * u)
        for f in marks:
            xm = x0 + (x1 - x0) * f
            on = p >= f
            col = GLOW if on else D4
            over(buf, tint(Mask(S, S).circle((S / 2, S / 2), 10 * u).get(), col), xm - S / 2, y - S / 2)
            if on:
                ring_pulse(buf, t, tf + f * max(1.0, t_end - tf - 0.35) * 0.9, xm, y, 10 * u, 30 * u, 2.2 * u, 0.9, 0.6)
        if p > 0:
            fw = max(14 * u, (x1 - x0) * p)
            gm = np.zeros((int(14 * u) + 40, int(fw) + 40), np.float32)
            gm[20:20 + int(14 * u), 20:20 + int(fw)] = 1
            over(buf, glow_spr(gm, 9 * u, GLOW, 1.3), x0 - 20, y - 7 * u - 20)
            over(buf, ui2.sweep(rr(fw, 14 * u, 7 * u, GLOW), t, 1.9, 0.2, 0.5), x0, y - 7 * u)
            hx = x0 + fw
            over(buf, tint(Mask(S, S).circle((S / 2, S / 2), 13 * u).get(), WHITE), hx - S / 2, y - S / 2)
            n = int(round(1 + p * (sp.get('days', 90) - 1)))
            c = chip(f"{n} {sp.get('unit', 'MAALMOOD')}", 18 * u, D4)
            over(buf, c, clamp(hx - c.shape[1] / 2, P + 20 * u, P + W - c.shape[1] - 20 * u), y - 64 * u)
        sa = back(prog(t, tf + max(1.0, t_end - tf - 0.35) * 0.96, 0.5), 1.8)
        place4(buf, ui2.sweep(self.star, t, 2.4) if sa >= 1 else self.star, x1 + 52 * u, y + math.sin(t * 2.5) * 4 * u, scale=max(0.0, 0.55 + 0.45 * sa),
               op=0.35 + 0.65 * clamp(sa * 2))


# ================================================================ a chart that rises
class LineChart(Card):
    BW, BH = 720, 470

    def setup(self):
        u, W, H = self.u, self.W, self.H
        self.x0, self.x1, self.y0, self.y1 = 60 * u, W - 60 * u, 112 * u, H - 62 * u
        g = Mask(H, W, ss=1)
        for k in range(5):
            y = self.y0 + (self.y1 - self.y0) * k / 4
            g.line((self.x0, y), (self.x1, y), max(1.0, 1.3 * u))
        self.grid = tint(g.get(), D2)
        self.vals = self.sp.get('vals', [0.06, 0.13, 0.1, 0.22, 0.3, 0.26, 0.43, 0.55, 0.52, 0.74, 0.93])
        n = len(self.vals)
        self.P_ = np.array([(self.x0 + (self.x1 - self.x0) * i / (n - 1), self.y1 - (self.y1 - self.y0) * v) for i, v in enumerate(self.vals)])
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        self.fade = np.clip(1 - (yy * H - self.y0) / (self.y1 - self.y0), 0, 1) * 0.45
        S = int(48 * u)
        self.head = tint(Mask(S, S).circle((S / 2, S / 2), 10 * u).get(), WHITE)
        self.chip = chip(self.sp['chip'], 24 * u, RED, icon=self.sp.get('chip_icon', 'chart')) if self.sp.get('chip') else None
        self.icon = glass.icon(self.sp.get('icon', 'star'), int(70 * u))

    def paint(self, buf, t, vis, t_end, a):
        u, P, sp = self.u, self.P, self.sp
        over(buf, self.grid, P, P, clamp(a * 2))
        td = max(vis + 0.35, sp.get('t_draw', vis + 0.35))
        p = eio(prog(t, td, sp.get('dur', 2.2)))
        if p <= 0:
            return
        n = len(self.vals)
        f = p * (n - 1)
        i = int(f)
        pts = self.P_[:i + 1]
        if i < n - 1:
            pts = np.vstack([pts, self.P_[i] + (self.P_[i + 1] - self.P_[i]) * (f - i)])
        area = Mask(self.H, self.W).poly(np.vstack([pts, [[pts[-1][0], self.y1], [self.x0, self.y1]]])).get()
        over(buf, D.to_sprite((area * self.fade).astype(np.float32), GLOW), P, P)
        lm = Mask(self.H, self.W).poly(pts, th=6 * u).get()
        over(buf, glow_spr(lm, 8 * u, GLOW, 1.5), P, P)
        over(buf, tint(lm, GLOW), P, P)
        hx, hy = pts[-1]
        ring_pulse(buf, t, td + 0.2, P + hx, P + hy, 10 * u, 34 * u, 2.5 * u, 0.8, 0.8)
        over(buf, self.head, P + hx - self.head.shape[1] / 2, P + hy - self.head.shape[0] / 2)
        if self.chip is not None:
            ca = back(prog(t, td + sp.get('dur', 2.2) - 0.1, 0.5), 1.7)
            if ca > 0:
                place4(buf, self.chip, P + clamp(hx - 40 * u, self.chip.shape[1] / 2 + 20 * u, self.W - self.chip.shape[1] / 2 - 10 * u),
                       P + hy - 56 * u, scale=ca, op=clamp(ca * 2))
                burst(buf, t, td + sp.get('dur', 2.2), P + hx, P + hy, 110 * u, n=10, size=12 * u)


# ================================================================ a long road
class Distance(Card):
    BW, BH = 760, 380

    def setup(self):
        u = self.u
        self.big = label_spr(self.sp['big'], 'xb', 60 * u, WHITE)
        self.flag = glass.icon('pin', int(46 * u), glow=False)
        self.walker = glass.icon(self.sp.get('walker', 'users'), int(84 * u))

    def paint(self, buf, t, vis, t_end, a):
        u, P, W, sp = self.u, self.P, self.W, self.sp
        la = eoq(prog(t, vis + 0.2, 0.5))
        spr, ox, oy, adv = self.big
        over(buf, spr, P + 40 * u - ox, P + 140 * u - oy + (1 - la) * 20 * u, la)
        y = P + 262 * u
        over(buf, rr(W - 40 * u, 64 * u, 14 * u, D2), P + 20 * u, y - 32 * u, clamp(a * 2))
        sp_px = 300 * u
        off = ((t - vis) * sp_px) % (60 * u)
        dm = Mask(int(10 * u) + 2, int(W))
        x = -off
        while x < W:
            dm.line((x, 5 * u), (x + 30 * u, 5 * u), 4 * u)
            x += 60 * u
        over(buf, tint(dm.get(), LIGHT, 0.7), P, y - 5 * u)
        gap = 190 * u
        dist = (t - vis) * sp_px
        k0 = int(dist // gap)
        for k in range(k0, k0 + 6):
            xp = P + 160 * u + k * gap - dist + gap * 2
            if xp < P + 20 * u or xp > P + W - 20 * u:
                continue
            over(buf, rr(5 * u, 70 * u, 2 * u, D5), xp, y - 100 * u)
            over(buf, self.flag, xp - self.flag.shape[1] / 2 + 2 * u, y - 128 * u - self.flag.shape[0] / 2)
            put(buf, f"{(k + 1) * 5} KM", 'b', 16 * u, SUB, xp + 10 * u, y - 82 * u, 'l')
        km = int(5 + (t - vis) * 37)
        c = chip(f"{km} KM", 22 * u, RED)
        over(buf, c, P + W - c.shape[1] - 36 * u, P + 100 * u)
        step = abs(math.sin((t - vis) * 5))
        place4(buf, self.walker, P + 130 * u, y - 30 * u - step * 8 * u)


# ================================================================ ListCard with speed bars, a slot that changes
class Seq:
    """Several elements in one place, one after another (each with its own t_in / t_out)."""

    def __init__(self, sp, rw, rh, fmt):
        self.subs = []
        for p in sp['items']:
            q = dict(p)
            q.setdefault('t1', sp['t1'])
            self.subs.append((make(q, rw, rh, fmt), q))

    def draw(self, frame, t, cx, cy, g, vis, t_end):
        for c, p in self.subs:
            c.draw(frame, t, cx, cy, g, max(vis, p.get('t_in', vis)), min(t_end, p.get('t_out', t_end)))


class Combo3(ui2.Combo2):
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


KINDS = {'deco': Deco, 'hero': ui2.Hero, 'grid': ui2.HeroGrid, 'list': ui2.ListCard, 'combo': Combo3, 'seq': Seq,
         'balance': Balance, 'gauge': Gauge, 'route': Route, 'rank': Rank, 'people': People, 'stamp': Stamp,
         'road': Road3D, 'progress': Progress, 'chart': LineChart, 'distance': Distance}


def make(sp, rw, rh, fmt):
    return KINDS[sp['kind']](sp, rw, rh, fmt)
