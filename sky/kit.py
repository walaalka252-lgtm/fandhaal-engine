"""Sky Motion Reel kit (test on the user's mockup).

Palette and type from the Sky Motion style bible: navy #04044A text, electric #1951FC accent, sky #00A4FF,
cornflower #3781FC, neon #00E7FF, ice #CBE9FD, white. Inter Display ExtraBold 800 (-4 %) for one hero word,
Plus Jakarta Sans SemiBold 600 (-1.5 %) for everything else, one Instrument Serif Italic accent word.
Backgrounds: sky (drifting soft clouds + sparkles), light wash, dark (ink void + neon planet rim).
Elements: white UI cards with blue-tinted shadows, glossy icon chips, sticker pills, search pill, notification,
tiles, white-bordered photo cards; hero caption styles pop / rise / slam / mask / track / scramble / sweep."""
import os, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from .base import (clamp, lerp, ease_io_sine, ease_out_cubic, ease_in_cubic, ease_io_cubic, spring,
                 rrect_alpha, circle_alpha, ring_alpha, roi, fill, paste, shift_sub, soft_shadow, font, text_sprite, icon)
from .shapes import stroke, arc, disc, ring, bezier, path_point

# ---------------- palette ----------------
INK0 = (2, 2, 26)
NAVY = (4, 4, 74)
ROYAL = (0, 6, 117)
DEEP = (3, 25, 91)
BLUE = (11, 44, 177)
ELECTRIC = (25, 81, 252)
CORN = (55, 129, 252)
SKY = (0, 164, 255)
NEON = (0, 231, 255)
ICE = (203, 233, 253)
WHITE = (255, 255, 255)
RED = (255, 59, 78)
GOLD = (255, 201, 60)
MUTED = (92, 108, 150)
BORDER = (214, 232, 250)
SHADOW = (3, 25, 91)

FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'fonts') + os.sep
F_HERO = FD + 'InterDisplay-ExtraBold.otf'
F_HEAD = FD + 'PlusJakartaSans-SemiBold.ttf'
F_MED = FD + 'PlusJakartaSans-Medium.ttf'
F_SERIF = FD + 'InstrumentSerif-Italic.ttf'


# ---------------- easing ----------------
def out_expo(x):
    x = clamp(x); return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)

def out_back(x, s=1.7):
    x = clamp(x) - 1; return x * x * ((s + 1) * x + s) + 1

def smoothstep(a, b, x):
    x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x)

def ap(t, t0, t_out=None, dur=0.6, rise=22.0, sc0=0.92, out=0.30):
    """(opacity, dy, scale) of an element that eases in (fade + rise + gentle scale, out-cubic, no bounce)
    and leaves with a blur-and-lift feel (fade + lift). None when hidden."""
    if t < t0: return None
    p = ease_out_cubic((t - t0) / dur)
    a = clamp((t - t0) / (dur * 0.6))
    dy = (1 - p) * rise
    s = sc0 + (1 - sc0) * p
    if t_out is not None and t > t_out:
        q = ease_in_cubic((t - t_out) / out)
        if q >= 1: return None
        a *= 1 - q; dy -= q * rise * 0.9; s *= 1 + 0.03 * q
    if a <= 0.004: return None
    return a, dy, s


# ---------------- backgrounds ----------------
def _vgrad(H, W, stops):
    ys = (np.arange(H, dtype=np.float32) + 0.5) / H
    out = np.zeros((H, 3), np.float32)
    for (a0, c0), (a1, c1) in zip(stops, stops[1:]):
        m = (ys >= a0) & (ys <= a1)
        u = ((ys[m] - a0) / max(1e-6, a1 - a0))[:, None]
        out[m] = np.array(c0, np.float32) * (1 - u) + np.array(c1, np.float32) * u
    return np.repeat(out[:, None, :], W, axis=1)


@functools.lru_cache(maxsize=48)
def cloud_sprite(w, h, seed, n=18, rs=1.0):
    """One soft cumulus cluster (flat, lightly shaded base): rgb float32 h×w×3 and alpha float32 h×w."""
    lw, lh = max(24, w // 2), max(10, h // 2)
    ys, xs = np.mgrid[0:lh, 0:lw].astype(np.float32)
    X = xs / lw; Y = ys / lw
    asp = lh / lw
    rng = np.random.default_rng(seed)
    field = np.zeros_like(X); shade = np.zeros_like(X)
    base = asp * 0.86
    for k in range(n):
        u = rng.uniform(-1, 1)
        px = 0.5 + u * 0.33
        r = rng.uniform(0.085, 0.14) * (1.3 - 0.6 * abs(u)) * rs
        py = base - r * rng.uniform(0.3, 1.05)
        g = np.exp(-(((X - px) ** 2) + ((Y - py) ** 2)) / (r * r) * 1.3)
        g = g * np.clip((base - Y) / 0.018 + 1, 0, 1)
        field = np.maximum(field, g)
        shade = np.maximum(shade, g * np.clip((Y - (py - r * 0.2)) / (r * 1.4), 0, 1))
    cov = np.clip((field - 0.40) * 6.0, 0, 1)
    sh = shade * cov
    cov = cv2.resize(cov, (w, h), interpolation=cv2.INTER_CUBIC)
    sh = cv2.resize(sh, (w, h), interpolation=cv2.INTER_CUBIC)
    k = max(0.8, w / 900)
    cov = np.clip(cv2.GaussianBlur(np.clip(cov, 0, 1), (0, 0), k), 0, 1)
    sh = np.clip(cv2.GaussianBlur(sh, (0, 0), k), 0, 1)
    white = np.array([255, 255, 255], np.float32); tint = np.array([205, 228, 250], np.float32)
    rgb = white[None, None] * (1 - sh[..., None] * 0.55) + tint[None, None] * (sh[..., None] * 0.55)
    return np.ascontiguousarray(rgb, np.float32), (cov * 0.97).astype(np.float32)


class SkyBG:
    """Saturated blue sky (cornflower -> sky -> pale horizon), soft drifting clouds and twinkling sparkle dots."""
    def __init__(self, W, H, seed=1, n=4, density=1.0, layout=None):
        self.W, self.H = W, H
        g = _vgrad(H, W, [(0, CORN), (0.55, SKY), (1.0, (191, 230, 255))])
        ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
        d2 = ((xs / W - 0.2) ** 2 + ((ys - 0.1 * H) / W) ** 2) / 0.25
        g += np.exp(-d2 * 2.5)[..., None] * (0.12 * 255)
        self.base = np.clip(g, 0, 255).astype(np.float32)
        rng = np.random.default_rng(seed)
        S = min(W, H)
        self.clouds = []
        slots = [(0.02, 0.12), (0.84, 0.97), (0.06, 0.14), (0.90, 1.02), (0.0, 0.08)]
        if layout is not None:
            for c, (yc, xf, wf) in enumerate(layout):
                cw = int(W * wf); ch = int(cw * 0.40)
                rgb, al = cloud_sprite(cw, ch, seed * 10 + c)
                spd = rng.uniform(8, 13) * S / 1080 * (1 if c % 2 else -1)
                self.clouds.append(dict(rgb=rgb, al=al, x=xf * W - cw / 2, y=yc * H - ch * 0.62, spd=spd, w=cw, h=ch))
            n = 0
        for c in range(n):
            if W > H:
                cw = int(W * rng.uniform(0.36, 0.52) * density)
            else:
                cw = int(W * rng.uniform(0.62, 0.86) * density)
            ch = int(cw * 0.40)
            rgb, al = cloud_sprite(cw, ch, seed * 10 + c)
            lo, hi = slots[c % len(slots)]
            y = rng.uniform(lo, hi) * H - ch * 0.62
            x = ((0.62 if c % 2 == 0 else 0.08) + rng.uniform(-0.12, 0.12) + (c // 2) * 0.47) % 1.1 * W - cw * 0.3
            spd = rng.uniform(9, 16) * S / 1080 * (1 if c % 2 else -1)
            self.clouds.append(dict(rgb=rgb, al=al, x=x, y=y, spd=spd, w=cw, h=ch))
        self.spark = [(rng.uniform(0, 1), rng.uniform(0.12, 0.92), 2.4 + (i % 3) * 1.5, rng.uniform(0, 6.28)) for i in range(10)]

    def render(self, t):
        img = self.base.copy()
        W, H = self.W, self.H
        for c in self.clouds:
            span = W + c['w']
            x = (c['x'] + c['spd'] * t + c['w']) % span - c['w']
            xi = math.floor(x); fx = x - xi
            yi = int(round(c['y']))
            al, rgb = c['al'], c['rgb']
            if fx > 1e-3:
                M = np.float32([[1, 0, fx], [0, 1, 0]])
                al = cv2.warpAffine(al, M, (al.shape[1] + 1, al.shape[0]), flags=cv2.INTER_LINEAR)
                rgb = cv2.warpAffine(rgb, M, (rgb.shape[1] + 1, rgb.shape[0]), flags=cv2.INTER_LINEAR)
            r = roi(img, xi, yi, al.shape[1], al.shape[0])
            if r is None: continue
            ds, ls = r
            a = al[ls][..., None]
            img[ds] = img[ds] * (1 - a) + rgb[ls] * a
        S = min(W, H) / 1080
        for (sx, sy, rr, ph) in self.spark:
            x = (sx * W + t * 12 * S * (1 + int(ph) % 3)) % W
            y = sy * H + math.sin(t * 1.3 + ph) * 6 * S
            rad = rr * S * (0.7 + 0.3 * math.sin(t * 2 + ph))
            x0, y0 = int(x - rad) - 2, int(y - rad) - 2; n = int(2 * rad) + 5
            a = circle_alpha(x0, y0, n, n, x, y, rad)
            r2 = roi(img, x0, y0, n, n)
            if r2:
                ds, ls = r2
                img[ds] += (255 - img[ds]) * (a[ls][..., None] * 0.9)
        return np.clip(img + 0.5, 0, 255).astype(np.uint8)


class DarkBG:
    """Ink-navy void with a glowing neon / electric planet rim rising from below (breathes 90 <-> 100 %)."""
    def __init__(self, W, H, seed=3):
        self.W, self.H = W, H
        E = int(H * 0.30)
        self.E = E
        HH = H + E
        lw, lh = W, HH
        ys, xs = np.mgrid[0:lh, 0:lw].astype(np.float32)
        X = xs / lw; Y = ys / lw
        asp_f = H / W                                   # aspect of the visible frame
        top_off = E / W                                 # extra rows on top (in width units)
        base = np.array(INK0, np.float32) / 255
        img = np.ones((lh, lw, 3), np.float32) * base
        rng = np.random.default_rng(seed)
        for i in range(2):
            cx = rng.uniform(0.2, 0.8); cy = top_off + rng.uniform(0.1, 0.45) * asp_f
            a = np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / 0.09)[..., None] * 0.24
            img = img * (1 - a) + (np.array(ROYAL, np.float32) / 255) * a
        R = 0.62 if asp_f > 1 else 0.75
        cy = top_off + asp_f + R * (0.72 if asp_f > 1 else 0.80)
        d = np.sqrt((X - 0.5) ** 2 + (Y - cy) ** 2) - R
        neon = np.array(SKY, np.float32) / 255
        elec = np.array(ELECTRIC, np.float32) / 255
        rim = np.exp(-(d / 0.012) ** 2) * 1.2 + np.exp(-(d / 0.05) ** 2) * 0.55 + np.exp(-(np.maximum(d, 0) / 0.22) ** 2) * 0.35
        inside = (d < 0) * np.exp(-(-d / 0.12) ** 2) * 0.45
        mix = np.clip(1 - np.maximum(d, 0) / 0.1, 0, 1)[..., None]
        col = neon * mix + elec * (1 - mix)
        Rl = col * rim[..., None] + elec * inside[..., None]
        body = (d < -0.004)[..., None]
        base_eff = np.where(body, img * 0.75, img)
        R_eff = np.where(body, Rl * 0.25, Rl)
        self.base = np.clip(base_eff * 255, 0, 255).astype(np.float32)
        self.rim = np.clip(R_eff * 255, 0, 400).astype(np.float32)
        self.base_top = (np.array(INK0, np.float32))

    def render(self, t, rise=1.0):
        """rise: 0 = planet still below the frame, 1 = in place."""
        sh = int(round((1 - ease_out_cubic(rise)) * self.E))
        r0 = self.E - sh
        pulse = 0.9 + 0.1 * math.sin(t * math.pi)
        img = self.base[r0:r0 + self.H] + self.rim[r0:r0 + self.H] * pulse
        return np.clip(img + 0.5, 0, 255).astype(np.uint8)


@functools.lru_cache(maxsize=8)
def light_bg(W, H):
    g = _vgrad(H, W, [(0, (255, 255, 255)), (0.5, (244, 249, 255)), (0.82, (225, 240, 255)), (1.0, ICE)])
    return np.clip(g + 0.5, 0, 255).astype(np.uint8)


class Flip:
    """Mode flip (dark <-> bright) without any blank frame: the new mode rises from the bottom behind a big
    arc edge (like the planet rim) with a thin neon line on the edge."""
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.C = 0.9 * max(W, H)
        ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
        self.D = np.sqrt((xs - W / 2) ** 2 + (ys - (H + self.C)) ** 2)
        self.R1 = math.sqrt((W / 2) ** 2 + (H + self.C) ** 2) + 0.06 * max(W, H)
        self.f = 0.05 * min(W, H)

    def mix(self, A, B, p):
        """A = old frame, B = new frame (uint8); p in 0..1."""
        if p <= 0: return A
        if p >= 1: return B
        q = ease_io_cubic(p)
        R = lerp(self.C - self.f, self.R1, q)
        m = np.clip((R - self.D) / self.f, 0, 1)
        out = A.astype(np.float32) * (1 - m[..., None]) + B.astype(np.float32) * m[..., None]
        line = np.exp(-((self.D - (R - self.f * 0.5)) / (self.f * 0.18)) ** 2)
        out += (np.array(NEON, np.float32) - out) * (line[..., None] * 0.65)
        return np.clip(out + 0.5, 0, 255).astype(np.uint8)


# ---------------- text ----------------
class Txt:
    def __init__(self, text, px, path=F_HEAD, track=-0.015):
        self.a, self.base = text_sprite(text, path, px, 1.0, track * px)
        self.w, self.h = self.a.shape[1], self.a.shape[0]
        rows = np.where(self.a.max(1) > 0.25)[0]
        self.top = rows[0] if len(rows) else 0
        self.bot = rows[-1] if len(rows) else self.h

_TC = {}
def T(text, px, path=F_HEAD, track=-0.015):
    k = (text, int(round(px)), path, track)
    if k not in _TC:
        _TC[k] = Txt(text, max(8, int(round(px))), path, track)
    return _TC[k]


def text_at(dst, text, px, x, y, color=NAVY, path=F_HEAD, align='left', opacity=1.0, shadow=0.0):
    """Static text; x = left / centre / right anchor, y = vertical middle of the ink."""
    tt = T(text, px, path)
    xx = x if align == 'left' else (x - tt.w / 2 if align == 'center' else x - tt.w)
    yy = y - (tt.top + tt.bot) / 2
    if shadow > 0:
        soft_shadow(dst, tt.a, int(round(xx)), int(round(yy)), dy=max(2, px * 0.06), sigma=max(2, px * 0.09), k=shadow * opacity, color=SHADOW)
    fill(dst, tt.a, color, int(round(xx)), int(round(yy)), opacity)
    return tt


def label(dst, text, px, x, y, t, t0, t_out=None, color=NAVY, path=F_HEAD, align='left', a_mul=1.0, shadow=0.0):
    """Text that blurs in and rises a few px (and lifts out)."""
    st = ap(t, t0, t_out, dur=0.5, rise=max(6.0, px * 0.45), sc0=1.0, out=0.28)
    if st is None: return
    a, dy, _ = st
    tt = T(text, px, path)
    xx = x if align == 'left' else (x - tt.w / 2 if align == 'center' else x - tt.w)
    yb = y - (tt.top + tt.bot) / 2 + dy
    yi = math.floor(yb)
    img = shift_sub(tt.a, 0, yb - yi) if abs(yb - yi) > 0.05 else tt.a
    bl = (1 - clamp((t - t0) / 0.35)) * px * 0.08
    if bl > 0.3:
        img = cv2.GaussianBlur(img, (0, 0), bl)
    if shadow > 0:
        soft_shadow(dst, img, int(round(xx)), yi, dy=max(2, px * 0.06), sigma=max(2, px * 0.09), k=shadow * a * a_mul, color=SHADOW)
    fill(dst, img, color, int(round(xx)), yi, a * a_mul)


# ---------------- hero word with Sky caption styles ----------------
_GL = {}
def _glyph(path, px, ch):
    k = (path, px, ch)
    if k not in _GL:
        f = font(path, px * 2)
        asc, desc = f.getmetrics()
        im = Image.new('L', (int(f.getlength(ch) + px * 1.2) + 8, asc + desc + 8), 0)
        ImageDraw.Draw(im).text((4, 4), ch, font=f, fill=255)
        a = np.asarray(im, np.float32) / 255
        a = cv2.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA)
        _GL[k] = a
    return _GL[k]

SCR = 'ABDEGHKMNQRSXZ0123456789#%&'


class Hero:
    """One punch word in Inter Display ExtraBold 800, tracking -4 %."""
    def __init__(self, text, px, path=F_HERO, track=-0.04):
        self.text, self.px, self.path = text, int(px), path
        f = font(path, self.px * 2)
        asc, desc = f.getmetrics()
        tr = track * self.px
        self.letters = []
        x = 0.0
        for ch in text:
            if ch == ' ':
                x += f.getlength(' ') / 2 + tr; continue
            self.letters.append((_glyph(path, self.px, ch), x - 2, ch, f.getlength(ch) / 2))
            x += f.getlength(ch) / 2 + tr
        self.w = x - tr
        self.h = (asc + desc + 8) // 2
        allm = np.zeros((self.h + 2, int(self.w) + 60), np.float32)
        for a, ox, _, _ in self.letters:
            xo = int(ox) + 20
            hh, ww = a.shape
            ww = min(ww, allm.shape[1] - xo)
            allm[:hh, xo:xo + ww] = np.maximum(allm[:hh, xo:xo + ww], a[:, :ww])
        rows = np.where(allm.max(1) > 0.2)[0]
        cols = np.where(allm.max(0) > 0.2)[0]
        self.top = rows[0] if len(rows) else 0
        self.bot = rows[-1] if len(rows) else self.h
        self.ink_h = self.bot - self.top
        self.ink_x0 = (cols[0] - 20) if len(cols) else 0
        self.ink_x1 = (cols[-1] - 20) if len(cols) else self.w
        self.ink_w = self.ink_x1 - self.ink_x0

    @staticmethod
    def fit(text, max_w, max_h):
        probe = _hero_probe(text)
        s = min(max_w / max(1, probe.ink_w), max_h / max(1, probe.ink_h))
        return _hero(text, max(14, int(100 * s)))

    def _layer(self, t, t_in, style):
        """Float alpha layer of the word (pad P around the sprite box) + word-level (scale, blur, alpha)."""
        P = int(self.px * 0.6)
        LH, LW = self.h + 2 * P, int(self.w) + 2 * P + 20
        L = np.zeros((LH, LW), np.float32)
        dt = t - t_in
        n = len(self.letters)
        cxw = (self.ink_x0 + self.ink_x1) / 2
        ws, wb, wa = 1.0, 0.0, 1.0
        if style == 'slam':
            p = out_expo(dt / 0.45)
            ws = lerp(1.9, 1.0, p); wb = (1 - p) * 0.10 * self.px; wa = clamp(dt / 0.12)
        for i, (a, ox, ch, adv) in enumerate(self.letters):
            dx = dy = 0.0; s = 1.0; bl = 0.0; la = 1.0; g = a
            if style == 'pop':
                p = clamp((dt - i * 0.045) / 0.45)
                if p <= 0: continue
                s = 0.3 + 0.7 * out_back(p, 1.9); la = clamp(p * 3)
            elif style == 'rise':
                u = dt - i * 0.055
                if u <= 0: continue
                p = ease_out_cubic(u / 0.6); dy = (1 - p) * 0.5 * self.ink_h; bl = (1 - p) * 0.09 * self.px; la = clamp(u / 0.35)
            elif style == 'mask':
                u = dt - i * 0.05
                if u <= 0: continue
                p = spring(u, f=2.0, z=0.74); dy = (1 - p) * (self.ink_h + 14); la = clamp(u / 0.25)
            elif style == 'track':
                p = out_expo(dt / 0.8)
                if dt <= 0: continue
                cx_i = ox + 2 + adv / 2
                dx = (cx_i - cxw) * 0.6 * (1 - p); la = clamp(dt / 0.3); bl = (1 - p) * 0.05 * self.px
            elif style == 'sweep':
                if dt <= 0: continue
                a0 = clamp(dt / 0.2) * 0.28
                a1 = clamp((dt - 0.22 - i * 0.06) / 0.28)
                la = a0 + (1 - a0) * a1
            elif style == 'scramble':
                u = dt - i * 0.03
                if u <= 0: continue
                la = clamp(u / 0.15)
                dy = (1 - ease_out_cubic(u / 0.3)) * 0.22 * self.ink_h
                if dt < 0.2 + i * 0.075 and ch.strip():
                    k = int(t * 18) * 7 + i * 13
                    g = _glyph(self.path, self.px, SCR[k % len(SCR)])
            x = ox + P + 10 + dx
            y = P + dy
            if s != 1.0 or bl > 0.3:
                hh, ww = g.shape
                ccx, ccy = ww / 2, self.top + self.ink_h / 2
                M = np.float32([[s, 0, (1 - s) * ccx], [0, s, (1 - s) * ccy]])
                g = cv2.warpAffine(g, M, (ww, hh), flags=cv2.INTER_LINEAR)
                if bl > 0.3:
                    g = cv2.GaussianBlur(g, (0, 0), bl)
            xi, yi = math.floor(x), math.floor(y)
            fx, fy = x - xi, y - yi
            if fx > 0.02 or fy > 0.02:
                g = shift_sub(np.pad(g, ((0, 1), (0, 1))), fx, fy)
            hh, ww = g.shape
            r = roi(L, xi, yi, ww, hh)
            if r is None: continue
            ds, ls = r
            L[ds] += g[ls] * la
        if style == 'mask':
            L[P + self.bot + 2:] = 0
        return np.clip(L, 0, 1), P, ws, wb, wa

    def draw(self, dst, x, y, t, t_in, t_out=None, style='rise', color=WHITE, shadow=0.34, glow=None, align='center'):
        """x: centre (or left edge) of the ink; y: cap top of the ink."""
        if t < t_in: return
        L, P, ws, wb, wa = self._layer(t, t_in, style)
        dy_w = 0.0
        if t_out is not None and t > t_out:
            q = ease_in_cubic((t - t_out) / 0.28)
            if q >= 1: return
            wa *= 1 - q; dy_w = -q * 0.30 * self.ink_h; wb = max(wb, q * 0.05 * self.px); ws *= 1 + 0.04 * q
        if wa <= 0.004: return
        LH, LW = L.shape
        cxl = P + 10 + (self.ink_x0 + self.ink_x1) / 2
        cyl = P + self.top + self.ink_h / 2
        if ws != 1.0:
            M = np.float32([[ws, 0, (1 - ws) * cxl], [0, ws, (1 - ws) * cyl]])
            L = cv2.warpAffine(L, M, (LW, LH), flags=cv2.INTER_LINEAR)
        if wb > 0.3:
            L = cv2.GaussianBlur(L, (0, 0), wb)
        ox = x - cxl if align == 'center' else x - (P + 10 + self.ink_x0)
        oy = y - (P + self.top) + dy_w
        xi, yi = math.floor(ox), math.floor(oy)
        if ox - xi > 0.02 or oy - yi > 0.02:
            L = shift_sub(L, ox - xi, oy - yi)
        if glow is not None:
            g = cv2.GaussianBlur(L, (0, 0), self.px * 0.12)
            fill(dst, np.clip(g * 1.4, 0, 1), glow, xi, yi, 0.55 * wa)
        if shadow > 0:
            soft_shadow(dst, L, xi, yi, dy=max(2, self.px * 0.045), sigma=max(3, self.px * 0.07), k=shadow * wa, color=SHADOW)
        fill(dst, L, color, xi, yi, wa)


@functools.lru_cache(maxsize=64)
def _hero_probe(text):
    return Hero(text, 100)

@functools.lru_cache(maxsize=128)
def _hero(text, px):
    return Hero(text, px)


# ---------------- layout ----------------
class Lay:
    def __init__(self, box):
        x, y, w, h = box
        self.box = box
        self.wide = w / h > 1.45
        if self.wide:
            self.hero = (x, y + h * 0.30, w * 0.40, h * 0.24)
            self.vis = (x + w * 0.43, y, w * 0.57, h)
        else:
            self.hero = (x + w * 0.05, y, w * 0.90, h * 0.13)
            self.vis = (x, y + h * 0.17, w, h * 0.83)
        vx, vy, vw, vh = self.vis
        self.cx, self.cy = vx + vw / 2, vy + vh / 2

    def fit(self, wu, hu):
        vx, vy, vw, vh = self.vis
        return min(vw / wu, vh / hu)


class G:
    """Unit geometry of one visual (aspect wu×hu units) fitted into the visual box."""
    def __init__(self, L, aspect):
        self.u = L.fit(*aspect)
        self.cx, self.cy = L.cx, L.cy
    def P(self, u, v):
        return (self.cx + u * self.u, self.cy + v * self.u)
    def S(self, l):
        return l * self.u


def draw_heroes(dst, L, words, t, end=None, color=WHITE, shadow=0.34, glow=None):
    """words = [(t_in, TEXT, style)]; each leaves 0.3 s before the next one (or at `end`)."""
    hx, hy, hw_, hh_ = L.hero
    for k, w in enumerate(words):
        t_in, text, style = w[0], w[1], w[2]
        t_out = words[k + 1][0] - 0.30 if k + 1 < len(words) else end
        if t < t_in or (t_out is not None and t > t_out + 0.3): continue
        hwd = Hero.fit(text, hw_, hh_)
        if L.wide:
            x = hx; al = 'left'
        else:
            x = hx + hw_ / 2; al = 'center'
        y = hy + (hh_ - hwd.ink_h) / 2
        hwd.draw(dst, x, y, t, t_in, t_out, style, color, shadow, glow, al)


# ---------------- extra icons ----------------
@functools.lru_cache(maxsize=512)
def sicon(name, S):
    """AGF line icons plus search, arrow_up, play, target, heart, road, gauge, hourglass, steps."""
    extra = ('search', 'arrow_up', 'play', 'target', 'heart', 'road', 'gauge', 'hourglass', 'steps')
    if name not in extra:
        return icon(name, S)
    K = 4
    Z = S * K
    lw = int(max(2.0, S * 0.09) * K)
    im = Image.new('L', (Z, Z), 0)
    d = ImageDraw.Draw(im)
    def P(x, y): return (x * Z, y * Z)
    def cap(x, y, w=lw):
        X, Y = P(x, y); r = w / 2; d.ellipse([X - r, Y - r, X + r, Y + r], fill=255)
    def line(pts, w=lw):
        d.line([P(*p) for p in pts], fill=255, width=w, joint='curve')
        cap(*pts[0], w); cap(*pts[-1], w)
    if name == 'search':
        d.ellipse([*P(0.14, 0.14), *P(0.64, 0.64)], outline=255, width=lw)
        line([(0.60, 0.60), (0.85, 0.85)], int(lw * 1.15))
    elif name == 'arrow_up':
        line([(0.5, 0.82), (0.5, 0.2)])
        line([(0.25, 0.44), (0.5, 0.19), (0.75, 0.44)])
    elif name == 'play':
        d.polygon([P(0.30, 0.18), P(0.30, 0.82), P(0.82, 0.5)], fill=255)
    elif name == 'target':
        for r in (0.40, 0.26):
            d.ellipse([*P(0.5 - r, 0.5 - r), *P(0.5 + r, 0.5 + r)], outline=255, width=lw)
        d.ellipse([*P(0.41, 0.41), *P(0.59, 0.59)], fill=255)
    elif name == 'heart':
        d.ellipse([*P(0.08, 0.16), *P(0.54, 0.62)], fill=255)
        d.ellipse([*P(0.46, 0.16), *P(0.92, 0.62)], fill=255)
        d.polygon([P(0.11, 0.48), P(0.89, 0.48), P(0.5, 0.88)], fill=255)
    elif name == 'road':
        line([(0.30, 0.88), (0.44, 0.14)]); line([(0.70, 0.88), (0.56, 0.14)])
        line([(0.5, 0.74), (0.5, 0.62)]); line([(0.5, 0.44), (0.5, 0.36)])
    elif name == 'gauge':
        d.arc([*P(0.1, 0.18), *P(0.9, 0.98)], 180, 360, fill=255, width=lw)
        line([(0.5, 0.58), (0.74, 0.36)])
        cap(0.5, 0.58, int(lw * 2))
    elif name == 'hourglass':
        line([(0.26, 0.12), (0.74, 0.12)]); line([(0.26, 0.88), (0.74, 0.88)])
        line([(0.32, 0.14), (0.68, 0.86)]); line([(0.68, 0.14), (0.32, 0.86)])
    elif name == 'steps':
        line([(0.12, 0.84), (0.36, 0.84), (0.36, 0.62), (0.6, 0.62), (0.6, 0.4), (0.84, 0.4), (0.84, 0.16)])
    a = np.asarray(im, np.float32) / 255
    return cv2.resize(a, (S, S), interpolation=cv2.INTER_AREA)


# ---------------- surfaces ----------------
def card(dst, cx, cy, w, h, r=None, a=1.0, color=WHITE, shadow=0.20, border=True):
    """White rounded UI card with a soft blue-tinted shadow and a hairline ice border."""
    if r is None: r = min(w, h) * 0.14
    x0, y0 = int(cx - w / 2) - 2, int(cy - h / 2) - 2
    al = rrect_alpha(x0, y0, int(w) + 5, int(h) + 5, cx, cy, w, h, r)
    if shadow > 0:
        soft_shadow(dst, al, x0, y0, dy=max(5, h * 0.06), sigma=max(9, min(w, h) * 0.09), k=shadow * a, color=SHADOW)
    fill(dst, al, color, x0, y0, a)
    if border:
        er = cv2.erode(al, np.ones((3, 3), np.uint8))
        fill(dst, np.clip(al - er, 0, 1), BORDER, x0, y0, 0.9 * a)
    return al, x0, y0


def grad_rrect(w, h, r, c1, c2, gloss=0.20):
    """RGB uint8 + alpha of a rounded rect with a vertical gradient c1 -> c2 and a soft top gloss."""
    W_, H_ = int(math.ceil(w)) + 4, int(math.ceil(h)) + 4
    al = rrect_alpha(0, 0, W_, H_, W_ / 2, H_ / 2, w, h, r)
    g = _vgrad(H_, W_, [(0, c1), (1, c2)])
    if gloss > 0:
        ys, xs = np.mgrid[0:H_, 0:W_].astype(np.float32)
        e = np.exp(-(((xs - W_ * 0.35) / (W_ * 0.55)) ** 2 + ((ys - H_ * 0.05) / (H_ * 0.42)) ** 2) * 2.2)
        g += (255 - g) * (e[..., None] * gloss)
    return np.clip(g + 0.5, 0, 255).astype(np.uint8), al


@functools.lru_cache(maxsize=512)
def chip_sprite(S, name, c1, c2, ic=WHITE, frac=0.56):
    rgb, al = grad_rrect(S, S, S * 0.30, c1, c2, 0.22)
    isz = max(6, int(round(S * frac)))
    ia = sicon(name, isz)
    o = (rgb.shape[0] - isz) // 2
    sub = rgb[o:o + isz, o:o + isz].astype(np.float32)
    sub += (np.array(ic, np.float32) - sub) * ia[..., None]
    rgb[o:o + isz, o:o + isz] = np.clip(sub + 0.5, 0, 255).astype(np.uint8)
    return rgb, al


def chip(dst, cx, cy, size, name, a=1.0, cols=(CORN, ELECTRIC), shadow=0.22, ic=WHITE):
    S = max(8, int(round(size)))
    rgb, al = chip_sprite(S, name, cols[0], cols[1], ic)
    x0, y0 = int(round(cx - rgb.shape[1] / 2)), int(round(cy - rgb.shape[0] / 2))
    if shadow > 0:
        soft_shadow(dst, al, x0, y0, dy=max(3, S * 0.08), sigma=max(4, S * 0.10), k=shadow * a, color=SHADOW)
    paste(dst, rgb, al, x0, y0, a)


# ---------------- sprites with rotation (stickers, photo cards) ----------------
def put_sprite(dst, rgb, al, cx, cy, s=1.0, rot=0.0, a=1.0, shadow=0.0, sh_dy=8, sh_sig=10):
    """Paste an RGB+alpha sprite centred at (cx, cy), scaled by s and rotated by rot degrees (sub-pixel)."""
    if a <= 0.004 or s <= 0.01: return
    h, w = al.shape
    D = int(math.ceil(math.hypot(w, h) * s)) + 6
    x0, y0 = int(math.floor(cx - D / 2)), int(math.floor(cy - D / 2))
    M = cv2.getRotationMatrix2D((w / 2, h / 2), -rot, s)
    M[0, 2] += (cx - x0) - w / 2
    M[1, 2] += (cy - y0) - h / 2
    A = cv2.warpAffine(al, M, (D, D), flags=cv2.INTER_LINEAR, borderValue=0)
    C = cv2.warpAffine(rgb, M, (D, D), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if shadow > 0:
        soft_shadow(dst, A, x0, y0, dy=sh_dy, sigma=sh_sig, k=shadow * a, color=SHADOW)
    paste(dst, C, A, x0, y0, a)


@functools.lru_cache(maxsize=128)
def pill_sprite(text, px, bg=WHITE, fg=NAVY, icon_name=None, icon_col=ELECTRIC, path=F_HEAD, c2=None):
    tt = T(text, px, path)
    iw = int(px * 1.25) if icon_name else 0
    h = int(round(px * 2.1))
    w = int(round(tt.w + iw + px * 1.7))
    if c2 is None:
        al = rrect_alpha(0, 0, w + 4, h + 4, (w + 4) / 2, (h + 4) / 2, w, h, h / 2)
        rgb = np.empty((h + 4, w + 4, 3), np.uint8); rgb[:] = bg
    else:
        rgb, al = grad_rrect(w, h, h / 2, bg, c2, 0.18)
    x = 2 + px * 0.85
    if icon_name:
        isz = int(px * 1.0)
        ia = sicon(icon_name, isz)
        yy = (h + 4 - isz) // 2
        sub = rgb[yy:yy + isz, int(x):int(x) + isz].astype(np.float32)
        sub += (np.array(icon_col, np.float32) - sub) * ia[..., None]
        rgb[yy:yy + isz, int(x):int(x) + isz] = np.clip(sub + 0.5, 0, 255).astype(np.uint8)
        x += iw
    ty = int(round((h + 4) / 2 - (tt.top + tt.bot) / 2))
    tmp = rgb.copy()
    fill(tmp, tt.a, fg, int(round(x)), ty)
    return tmp, al


def sticker(dst, cx, cy, text, px, t, t0, t_out=None, rot=-6.0, bg=WHITE, fg=NAVY, icon_name=None, icon_col=ELECTRIC, c2=None, wob=2.0):
    """Sticker / pill: pops from 30 % with an overshoot, then wobbles ±2°; leaves with a quick lift."""
    if t < t0: return
    p = clamp((t - t0) / 0.42)
    s = 0.3 + 0.7 * out_back(p, 1.6)
    a = clamp(p * 3)
    dy = 0.0
    if t_out is not None and t > t_out:
        q = ease_in_cubic((t - t_out) / 0.28)
        if q >= 1: return
        a *= 1 - q; s *= 1 - 0.12 * q; dy = -q * px * 0.8
    rgb, al = pill_sprite(text, int(px), bg, fg, icon_name, icon_col, F_HEAD, c2)
    r = rot + wob * math.sin(t * 2.1 + cx * 0.013)
    put_sprite(dst, rgb, al, cx, cy + dy, s, r, a, shadow=0.22, sh_dy=max(3, px * 0.18), sh_sig=max(4, px * 0.3))


def pill_w(text, px, icon_name=None):
    tt = T(text, int(px))
    return tt.w + (int(px * 1.25) if icon_name else 0) + px * 1.7 + 4


# ---------------- UI pieces ----------------
def info_card(dst, cx, cy, w, h, t, t0, t_out, icon_name, title, sub=None, cols=(CORN, ELECTRIC), drift=True):
    """White card: glossy icon chip + title (navy) + one-line explanation (muted)."""
    st = ap(t, t0, t_out, dur=0.6, rise=h * 0.14, sc0=0.9)
    if st is None: return
    a, dy, s = st
    yy = cy + dy + (math.sin(t * 1.15 + cx * 0.01) * h * 0.012 if drift else 0)
    W_, H_ = w * s, h * s
    card(dst, cx, yy, W_, H_, H_ * 0.26, a)
    pad = h * 0.20
    cs = h * 0.56
    icx = cx - W_ / 2 + pad + cs / 2
    ca = ap(t, t0 + 0.12, t_out, dur=0.5, rise=0, sc0=0.8)
    if ca:
        chip(dst, icx, yy, cs * ca[2], icon_name, ca[0], cols)
    tx = icx + cs / 2 + h * 0.17
    if sub:
        label(dst, title, h * 0.235, tx, yy - h * 0.135, t, t0 + 0.18, t_out, NAVY, F_HEAD)
        label(dst, sub, h * 0.175, tx, yy + h * 0.165, t, t0 + 0.26, t_out, MUTED, F_MED)
    else:
        label(dst, title, h * 0.28, tx, yy, t, t0 + 0.18, t_out, NAVY, F_HEAD)


def info_w(h, title, sub=None):
    tw = T(title, h * (0.235 if sub else 0.28), F_HEAD).w
    sw = T(sub, h * 0.175, F_MED).w if sub else 0
    return h * 0.20 + h * 0.56 + h * 0.17 + max(tw, sw) + h * 0.30


@functools.lru_cache(maxsize=4)
def cursor_sprite(h):
    K = 4
    im = Image.new('RGBA', (int(h * 0.8) * K, h * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(0.08, 0.04), (0.08, 0.80), (0.27, 0.62), (0.40, 0.93), (0.52, 0.88), (0.39, 0.58), (0.66, 0.58)]
    P = [(x * h * K, y * h * K) for x, y in pts]
    d.polygon(P, fill=(255, 255, 255, 255), outline=(4, 4, 74, 255), width=int(h * 0.06 * K))
    im = im.resize((int(h * 0.8), h), Image.LANCZOS)
    a = np.asarray(im, np.float32)
    return np.ascontiguousarray(a[..., :3].astype(np.uint8)), a[..., 3] / 255


def search_pill(dst, cx, cy, w, h, t, t0, text, t_out=None, cps=16.0, send=True):
    """White search pill: grows, the text types with a caret, the send button pops, a cursor taps it."""
    if t < t0: return
    grow = out_expo((t - t0) / 0.55)
    a = clamp(grow * 2.5)
    t_typed = t0 + 0.45 + len(text) / cps
    t_click = t_typed + 0.35
    dy = 0.0
    if t_out is not None and t > t_out:
        q = ease_in_cubic((t - t_out) / 0.3)
        if q >= 1: return
        a *= 1 - q; dy = -q * h * 0.3
    squeeze = 1 - 0.05 * math.sin(math.pi * clamp((t - t_click) / 0.25)) if send else 1.0
    ww = lerp(h, w, grow) * squeeze
    yy = cy + dy
    card(dst, cx, yy, ww, h, h / 2, a, shadow=0.22)
    x0 = cx - ww / 2
    if grow > 0.5:
        icon_at_col(dst, 'search', x0 + h * 0.52, yy, h * 0.42, MUTED, a)
    n = int(clamp((t - t0 - 0.45) * cps / max(1, len(text))) * len(text))
    if n and grow > 0.6:
        tt = T(text[:n], h * 0.36, F_MED)
        tx = x0 + h * 0.92
        fill(dst, tt.a, NAVY, int(round(tx)), int(round(yy - (tt.top + tt.bot) / 2)), a)
        if n < len(text) or int(t / 0.5) % 2 == 0:
            cw = max(2, h * 0.035)
            x1 = tx + tt.w + h * 0.04
            al = rrect_alpha(int(x1) - 1, int(yy - h * 0.2) - 1, int(cw) + 3, int(h * 0.4) + 3, x1 + cw / 2, yy, cw, h * 0.4, cw / 2)
            fill(dst, al, ELECTRIC, int(x1) - 1, int(yy - h * 0.2) - 1, a)
    if send and grow > 0.9:
        bp = clamp((t - (t_typed - 0.1)) / 0.35)
        if bp > 0:
            bs = h * 0.62 * (0.3 + 0.7 * out_back(bp, 1.8))
            bx = cx + ww / 2 - h * 0.19 - h * 0.31
            chip(dst, bx, yy, bs, 'arrow_up', a * clamp(bp * 3), (ELECTRIC, NAVY), shadow=0.0)
        cp = ease_out_cubic((t - (t_click - 0.7)) / 0.6); lp = ease_in_cubic((t - (t_click + 0.35)) / 0.5)
        if cp > 0 and lp < 1:
            bx = cx + ww / 2 - h * 0.5
            x = lerp(bx + h * 0.9, bx, cp) + lp * h * 0.8
            y = lerp(yy + h * 1.0, yy, cp) + lp * h * 0.9
            press = 1 - 0.15 * math.sin(math.pi * clamp((t - t_click) / 0.2))
            crgb, cal = cursor_sprite(int(h * 0.42))
            put_sprite(dst, crgb, cal, x + h * 0.12, y + h * 0.2, press, 0, a * (1 - lp), shadow=0.2, sh_dy=3, sh_sig=4)


def icon_at_col(dst, name, cx, cy, size, color, opacity=1.0):
    S = max(6, int(round(size)))
    a = sicon(name, S)
    fill(dst, a, color, int(round(cx - S / 2)), int(round(cy - S / 2)), opacity)


def notify(dst, cx, cy, w, h, t, t0, name, when, msg, t_out=None, cps=22.0, reply=None, reply_px=None):
    """Navy notification card: drops in from above, the message types in, an optional reply pill pops."""
    if t < t0: return
    p = clamp((t - t0) / 0.6)
    e = out_back(p, 1.25)
    a = clamp(p * 2.2)
    yy = lerp(cy - h * 1.3, cy, e)
    if t_out is not None and t > t_out:
        q = ease_in_cubic((t - t_out) / 0.3)
        if q >= 1: return
        a *= 1 - q; yy -= q * h * 0.35
    al, x0, y0 = card(dst, cx, yy, w, h, h * 0.24, a, color=(10, 14, 64), shadow=0.30, border=False)
    av = h * 0.46
    ax = cx - w / 2 + h * 0.18 + av / 2
    chip(dst, ax, yy, av, 'person', a, (CORN, ELECTRIC), shadow=0.0)
    tx = ax + av / 2 + h * 0.16
    text_at(dst, name, h * 0.19, tx, yy - h * 0.15, WHITE, F_HEAD, 'left', a)
    text_at(dst, when, h * 0.13, cx + w / 2 - h * 0.2, yy - h * 0.15, (150, 170, 220), F_MED, 'right', a)
    n = int(clamp((t - t0 - 0.35) * cps / max(1, len(msg))) * len(msg))
    if n:
        text_at(dst, msg[:n], h * 0.17, tx, yy + h * 0.15, ICE, F_MED, 'left', a)
    if reply:
        tr = t0 + 0.6 + len(msg) / cps
        rp = reply_px or h * 0.15
        rw = pill_w(reply, rp, 'play')
        sticker(dst, cx + w / 2 - rw / 2 - h * 0.05, yy + h * 0.78, reply, rp, t, tr, t_out, rot=-3, bg=ELECTRIC, fg=WHITE,
                icon_name='play', icon_col=WHITE, c2=BLUE)


def tile(dst, cx, cy, size, icon_name, text, t, t0, t_out=None, cols=(CORN, ELECTRIC), focus=0.0, dim=0.0):
    """Keyword tile: gradient rounded square, glossy white icon, white label; pops in (scale 0.6 -> 1)."""
    if t < t0: return
    p = clamp((t - t0) / 0.5)
    s = 0.62 + 0.38 * out_back(p, 1.5)
    a = clamp(p * 2.5)
    dy = 0.0
    if t_out is not None and t > t_out:
        q = ease_in_cubic((t - t_out) / 0.28)
        if q >= 1: return
        a *= 1 - q; dy = -q * size * 0.15
    s *= 1 + 0.07 * focus
    a *= 1 - 0.55 * dim
    S = size * s
    yy = cy + dy
    rgb, al = grad_rrect(S, S, S * 0.24, cols[0], cols[1], 0.22)
    x0, y0 = int(round(cx - rgb.shape[1] / 2)), int(round(yy - rgb.shape[0] / 2))
    soft_shadow(dst, al, x0, y0, dy=max(4, S * 0.06), sigma=max(6, S * 0.08), k=0.22 * a, color=SHADOW)
    paste(dst, rgb, al, x0, y0, a)
    icon_at_col(dst, icon_name, cx, yy - S * 0.10, S * 0.40, WHITE, a)
    text_at(dst, text, size * 0.15, cx, yy + S * 0.29, WHITE, F_HEAD, 'center', a)
    if focus > 0:
        x0b, y0b = int(cx - S / 2 - 12), int(yy - S / 2 - 12)
        o = rrect_alpha(x0b, y0b, int(S) + 25, int(S) + 25, cx, yy, S + 14, S + 14, S * 0.27)
        i_ = rrect_alpha(x0b, y0b, int(S) + 25, int(S) + 25, cx, yy, S + 5, S + 5, S * 0.25)
        fill(dst, np.clip(o - i_, 0, 1), NEON, x0b, y0b, a * focus)


# ---------------- illustrations ----------------
def _ridge(W, base, amp, freqs, ph):
    xs = np.arange(W, dtype=np.float32)
    r = np.zeros(W, np.float32)
    for f, a, p in zip(freqs, amp, ph):
        r += a * np.sin(xs / W * f * 2 * np.pi + p)
    return base + r


@functools.lru_cache(maxsize=4)
def sky_road(W=900, H=640, seed=5):
    """Stylised blue road picture: sky + clouds, layered blue hills, an ice-white plain and a navy road
    with white dashes running to the horizon (a long road toward a goal)."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    hz = H * 0.50
    img = _vgrad(H, W, [(0, CORN), (0.48, SKY), (0.52, (190, 228, 255)), (1.0, (190, 228, 255))]).copy()
    for k, (cw, cy0) in enumerate(((int(W * 0.50), H * 0.07), (int(W * 0.34), H * 0.25))):
        rgb, al = cloud_sprite(cw, int(cw * 0.42), 900 + k, 9, 1.45)
        x0 = int(W * (0.04 if k == 0 else 0.62)); y0 = int(cy0)
        r = roi(img, x0, y0, cw, al.shape[0])
        if r:
            ds, ls = r
            img[ds] = img[ds] * (1 - al[ls][..., None]) + rgb[ls] * al[ls][..., None]
    for base, amp, col in ((hz - H * 0.07, (H * 0.03, H * 0.016, H * 0.008), (122, 172, 250)),
                           (hz - H * 0.025, (H * 0.02, H * 0.01, H * 0.005), (64, 120, 238))):
        rr = _ridge(W, base, amp, (1.3, 3.1, 7.7), rng.uniform(0, 6, 3))
        m = (yy > rr[None, :]) & (yy < hz + 2)
        img = np.where(m[..., None], np.array(col, np.float32), img)
    g = np.clip((yy - hz) / (H - hz), 0, 1)[..., None]
    ground = np.array([226, 241, 255], np.float32) * (1 - g) + np.array([168, 208, 246], np.float32) * g
    img = np.where((yy >= hz)[..., None], ground, img)
    vx = W * 0.5
    tt = np.clip((yy - hz) / (H - hz), 0, 1)
    half = 1.5 + tt * W * 0.40
    road = (np.abs(xx - vx) < half) & (yy >= hz)
    rc = np.array([40, 52, 120], np.float32) * (1 - tt[..., None]) + np.array(NAVY, np.float32) * tt[..., None]
    img = np.where(road[..., None], rc, img)
    edge = road & (np.abs(np.abs(xx - vx) - half * 0.93) < (0.6 + tt * 3.5))
    img = np.where(edge[..., None], np.array([230, 240, 255], np.float32), img)
    zz = 1.0 / np.maximum(tt, 0.02)
    dash = road & (np.abs(xx - vx) < (0.5 + tt * 7)) & (np.sin(zz * 1.25) > 0.15) & (yy > hz + 3)
    img = np.where(dash[..., None], np.array([255, 255, 255], np.float32), img)
    img = cv2.GaussianBlur(img, (0, 0), 0.6)
    return np.clip(img + 0.5, 0, 255).astype(np.uint8)


@functools.lru_cache(maxsize=32)
def photo_sprite(kind, w, h, seed=0):
    """White-bordered rounded photo card (rgb uint8 + alpha). kind: 'road' or ('grad', icon, c1, c2)."""
    b = max(6, int(round(w * 0.035)))
    W_, H_ = w + 2 * b, h + 2 * b
    rgb = np.empty((H_ + 4, W_ + 4, 3), np.uint8); rgb[:] = WHITE
    al = rrect_alpha(0, 0, W_ + 4, H_ + 4, (W_ + 4) / 2, (H_ + 4) / 2, W_, H_, W_ * 0.075)
    if kind == 'road':
        pic = sky_road(w, h, 5 + seed)
    else:
        _, ic, c1, c2 = kind
        pic, _ = grad_rrect(w, h, 0, c1, c2, 0.25)
        pic = pic[2:2 + h, 2:2 + w].copy()
        isz = int(min(w, h) * 0.46)
        ia = sicon(ic, isz)
        x0, y0 = (w - isz) // 2, (h - isz) // 2 - int(h * 0.02)
        sh = cv2.GaussianBlur(ia, (0, 0), isz * 0.05)
        fill(pic, np.clip(sh * 0.9, 0, 1), DEEP, x0, y0 + int(isz * 0.05), 0.35)
        fill(pic, ia, WHITE, x0, y0)
    pa = rrect_alpha(0, 0, w, h, w / 2, h / 2, w, h, w * 0.055)
    sub = rgb[2 + b:2 + b + h, 2 + b:2 + b + w].astype(np.float32)
    sub += (pic.astype(np.float32) - sub) * pa[..., None]
    rgb[2 + b:2 + b + h, 2 + b:2 + b + w] = np.clip(sub + 0.5, 0, 255).astype(np.uint8)
    return rgb, al


def photo_card(dst, kind, cx, cy, w, h, t, t0, t_out=None, rot=-5.0, seed=0, fly=0.55):
    """A tilted photo card flies up from below and settles (out-expo, scale 0.8 -> 1), then hover-drifts."""
    if t < t0: return None
    p = out_expo((t - t0) / 0.7)
    a = clamp((t - t0) / 0.25)
    dy = (1 - p) * h * fly + math.sin(t * 1.2 + cx * 0.01) * h * 0.008
    s = lerp(0.82, 1.0, ease_out_cubic((t - t0) / 0.6))
    r = rot * lerp(2.0, 1.0, p)
    if t_out is not None and t > t_out:
        q = ease_in_cubic((t - t_out) / 0.3)
        if q >= 1: return None
        a *= 1 - q; dy -= q * h * 0.12; s *= 1 + 0.03 * q
    rgb, al = photo_sprite(kind, int(w), int(h), seed)
    put_sprite(dst, rgb, al, cx, cy + dy, s, r, a, shadow=0.26, sh_dy=max(6, h * 0.05), sh_sig=max(8, h * 0.06))
    return (cx, cy + dy, s, r)
