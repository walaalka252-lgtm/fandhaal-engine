"""Hal-abuur Apple Glass Film engine kit: palette, fonts, easing, SDF shapes, compositing, mask-rise words, iOS-26 glass,
line icons, warm paper, white cards, soft entrances."""
import math, functools, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

# ---------------- palette ----------------
BG1 = np.array([243, 239, 231], np.float32)
BG2 = np.array([236, 230, 219], np.float32)
INK = (11, 11, 12)
INK2 = (29, 29, 31)
MUTED = (138, 134, 127)
WHITE = (255, 255, 255)
ORANGE = (240, 122, 42)
SURFACE = (255, 255, 255)

FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'fonts') + os.sep
F_HERO = FD + 'InterDisplay-Black.otf'
F_UI = FD + 'Inter-SemiBold.otf'
F_UI_M = FD + 'Inter-Medium.otf'
F_UI_B = FD + 'Inter-Bold.otf'
F_NUM = FD + 'InterDisplay-Bold.otf'
F_SUB = FD + 'Montserrat-SemiBold.ttf'


# ---------------- easing ----------------
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

def ease_io_sine(x):
    x = clamp(x); return -(math.cos(math.pi * x) - 1) / 2

def ease_out_cubic(x):
    x = clamp(x); return 1 - (1 - x) ** 3

def ease_in_cubic(x):
    x = clamp(x); return x ** 3

def ease_io_cubic(x):
    x = clamp(x); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2

def spring(t, f=2.1, z=0.62):
    """Underdamped spring 0→1 (small overshoot); t in seconds since start."""
    if t <= 0: return 0.0
    w = 2 * math.pi * f
    wd = w * math.sqrt(1 - z * z)
    return 1 - math.exp(-z * w * t) * (math.cos(wd * t) + (z * w / wd) * math.sin(wd * t))

def lerp(a, b, x):
    return a + (b - a) * x


# ---------------- SDF shapes (antialiased alpha on a local grid) ----------------
def _grid(x0, y0, w, h):
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    return xs + x0 + 0.5, ys + y0 + 0.5

def rrect_alpha(x0, y0, w, h, cx, cy, rw, rh, r):
    """Alpha of a rounded rect (centre cx,cy, size rw×rh, radius r) sampled on the integer box (x0,y0,w,h)."""
    X, Y = _grid(x0, y0, w, h)
    r = max(0.0, min(r, rw / 2, rh / 2))
    qx = np.abs(X - cx) - (rw / 2 - r)
    qy = np.abs(Y - cy) - (rh / 2 - r)
    d = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - r
    return np.clip(0.5 - d, 0, 1)

def circle_alpha(x0, y0, w, h, cx, cy, rad):
    X, Y = _grid(x0, y0, w, h)
    d = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2) - rad
    return np.clip(0.5 - d, 0, 1)

def ring_alpha(x0, y0, w, h, cx, cy, rad, width):
    X, Y = _grid(x0, y0, w, h)
    d = np.abs(np.sqrt((X - cx) ** 2 + (Y - cy) ** 2) - rad) - width / 2
    return np.clip(0.5 - d, 0, 1)


# ---------------- compositing ----------------
def roi(dst, x0, y0, w, h):
    """Clip a box to dst; returns (dst slice, local slice offsets) or None."""
    H, W = dst.shape[:2]
    a, b = max(0, x0), max(0, y0)
    c, d = min(W, x0 + w), min(H, y0 + h)
    if c <= a or d <= b: return None
    return (slice(b, d), slice(a, c)), (slice(b - y0, d - y0), slice(a - x0, c - x0))

def fill(dst, alpha, color, x0, y0, opacity=1.0):
    """Blend a flat colour into dst (uint8 HxWx3) through alpha (float hxw) placed at x0,y0."""
    if alpha is None or opacity <= 0: return
    h, w = alpha.shape
    r = roi(dst, int(x0), int(y0), w, h)
    if r is None: return
    (ds, ls) = r
    a = alpha[ls] * opacity
    if a.max() <= 0: return
    d = dst[ds].astype(np.float32)
    c = np.array(color, np.float32)
    d += (c - d) * a[..., None]
    dst[ds] = np.clip(d + 0.5, 0, 255).astype(np.uint8)

def paste(dst, rgb, alpha, x0, y0, opacity=1.0):
    h, w = alpha.shape
    r = roi(dst, int(x0), int(y0), w, h)
    if r is None: return
    (ds, ls) = r
    a = (alpha[ls] * opacity)[..., None]
    d = dst[ds].astype(np.float32)
    d += (rgb[ls].astype(np.float32) - d) * a
    dst[ds] = np.clip(d + 0.5, 0, 255).astype(np.uint8)

def shift_sub(a, dx, dy):
    """Sub-pixel translate a float image (bilinear) - used for smooth slow motion."""
    if abs(dx) < 1e-3 and abs(dy) < 1e-3: return a
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(a, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

def scale_sprite(a, s, interp=cv2.INTER_LINEAR):
    """Scale a sprite (alpha HxW or rgb) about its centre into the SAME canvas size."""
    h, w = a.shape[:2]
    M = np.float32([[s, 0, (1 - s) * w / 2], [0, s, (1 - s) * h / 2]])
    return cv2.warpAffine(a, M, (w, h), flags=interp, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

def soft_shadow(dst, alpha, x0, y0, dy=10, sigma=14, k=0.12, color=INK):
    """Soft drop shadow under a shape (allowed for cards/words: 'solid colours with a soft shadow')."""
    if k <= 0: return
    pad = int(sigma * 2.5) + int(abs(dy))
    h, w = alpha.shape
    big = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    big[pad:pad + h, pad:pad + w] = alpha
    big = cv2.GaussianBlur(big, (0, 0), sigma)
    fill(dst, big, color, x0 - pad, y0 - pad + dy, k)


# ---------------- text ----------------
@functools.lru_cache(maxsize=64)
def font(path, px):
    return ImageFont.truetype(path, int(px))

def text_sprite(text, path, px, stretch=1.0, tracking=0.0, ss=2):
    """Alpha sprite (float32) of a single line + baseline/ascent info."""
    f = font(path, px * ss)
    asc, desc = f.getmetrics()
    W = int(f.getlength(text) + abs(tracking) * ss * len(text) + px * ss) + 4
    H = asc + desc + 4
    im = Image.new('L', (W, H), 0)
    dr = ImageDraw.Draw(im)
    x = 2.0
    for ch in text:
        dr.text((x, 2), ch, font=f, fill=255)
        x += f.getlength(ch) + tracking * ss
    a = np.asarray(im, np.float32) / 255
    xs = np.where(a.max(0) > 0)[0]
    if len(xs) == 0:
        return np.zeros((max(1, H // ss), 1), np.float32), asc / ss
    a = a[:, max(0, xs[0] - 2): xs[-1] + 3]
    h2 = a.shape[0] // ss
    w2 = max(1, int(round(a.shape[1] / ss * stretch)))
    a = cv2.resize(a, (w2, h2), interpolation=cv2.INTER_AREA)
    return a, (asc + 2) / ss

class HeroWord:
    """Very wide black grotesque (Inter Display Black ×1.32, tracking −1.5%), letters rise from a mask line on a spring."""
    def __init__(self, text, px, stretch=1.32, path=F_HERO):
        self.text = text
        self.px = px
        f = font(path, px * 2)
        asc, desc = f.getmetrics()
        track = -0.015 * px
        self.letters = []          # (alpha sprite, x offset)
        x = 0.0
        self.cap = None
        for ch in text:
            if ch == ' ':
                x += f.getlength(' ') / 2 * stretch + track
                continue
            im = Image.new('L', (int(f.getlength(ch) + px * 2) + 8, asc + desc + 8), 0)
            ImageDraw.Draw(im).text((4, 4), ch, font=f, fill=255)
            a = np.asarray(im, np.float32) / 255
            h2 = a.shape[0] // 2
            w2 = max(1, int(round(a.shape[1] / 2 * stretch)))
            a = cv2.resize(a, (w2, h2), interpolation=cv2.INTER_AREA)
            self.letters.append((a, x - 2 * stretch))
            x += f.getlength(ch) / 2 * stretch + track
        self.w = x - track
        self.h = (asc + desc + 8) // 2
        self.base = (asc + 4) / 2               # baseline y inside the sprite
        # tight vertical extent of the ink (caps): top of letters
        allm = np.zeros((self.h, int(self.w) + 40), np.float32)
        for a, ox in self.letters:
            xo = int(ox) + 10
            allm[:a.shape[0], xo:xo + a.shape[1]] = np.maximum(allm[:a.shape[0], xo:xo + a.shape[1]], a[:, :allm.shape[1] - xo])
        rows = np.where(allm.max(1) > 0.2)[0]
        self.top = rows[0] if len(rows) else 0
        self.bot = rows[-1] if len(rows) else self.h
        self.ink_h = self.bot - self.top

    @staticmethod
    def fit(text, max_w, max_h, stretch=1.32):
        probe = HeroWord(text, 100, stretch)
        s = min(max_w / max(1, probe.w), max_h / max(1, probe.ink_h))
        return HeroWord(text, max(12, int(100 * s)), stretch)

    def draw(self, dst, x, y, t, t_in, t_out=None, color=INK, stagger=0.055, opacity=1.0, rise=1.0):
        """x,y = top-left of the ink box (cap top). Letters rise from below the mask line (bottom of the ink box)."""
        if t < t_in: return
        n = len(self.letters)
        PT = 24                                      # headroom for the spring overshoot
        clip_y = PT + self.bot + 2                   # mask line just under the letters
        H = self.h
        layer = np.zeros((H + 4 + PT, int(self.w) + 40), np.float32)
        anyv = False
        for i, (a, ox) in enumerate(self.letters):
            p = spring(t - (t_in + i * stagger), f=2.0, z=0.7)
            off = (1 - p) * (self.ink_h + 12) * rise
            if t_out is not None and t > t_out:
                q = ease_in_cubic((t - t_out - i * stagger * 0.6) / 0.32)
                off += q * (self.ink_h + 14)
            if off >= self.ink_h + 10: continue
            la = clamp((t - (t_in + i * stagger)) / 0.28)
            if t_out is not None and t > t_out:
                la *= 1 - clamp((t - t_out - i * stagger * 0.6) / 0.30)
            if la <= 0: continue
            off = max(off, -PT + 1)
            yi = int(math.floor(off)); fr = off - yi
            xo = int(round(ox)) + 10
            hh, ww = a.shape
            ww = min(ww, layer.shape[1] - xo)
            for (yy, wgt) in ((yi, 1 - fr), (yi + 1, fr)):
                if wgt <= 0: continue
                y0 = PT + yy
                y1 = min(layer.shape[0], y0 + hh)
                if y1 <= y0: continue
                layer[y0:y1, xo:xo + ww] += a[:y1 - y0, :ww] * wgt * la
            anyv = True
        if not anyv: return
        layer[clip_y:] = 0
        layer = np.clip(layer, 0, 1)
        fill(dst, layer, color, x - 10, y - self.top - PT, opacity)


class UIText:
    def __init__(self, text, px, path=F_UI, tracking=0.0):
        self.a, self.base = text_sprite(text, path, px, 1.0, tracking)
        self.w, self.h = self.a.shape[1], self.a.shape[0]
        rows = np.where(self.a.max(1) > 0.25)[0]
        self.top = rows[0] if len(rows) else 0
        self.bot = rows[-1] if len(rows) else self.h


def ui_rise(dst, txt, x, y, t, t_in, t_out=None, color=INK, opacity=1.0):
    """Small UI label rising from its own mask line (word-level)."""
    if t < t_in: return
    p = spring(t - t_in, f=2.2, z=0.75)
    off = (1 - p) * (txt.bot - txt.top + 8)
    if t_out is not None and t > t_out:
        off += ease_in_cubic((t - t_out) / 0.28) * (txt.bot - txt.top + 10)
    a = shift_sub(txt.a, 0, off)
    a[txt.bot + 2:] = 0
    fill(dst, a, color, x, y - txt.top, opacity)


# ---------------- iOS-26 glass (no blur) ----------------
def glass(dst, alpha, x0, y0, mag=1.16, tint=0.16, darken=0.0, rim=1.0, shadow=0.10, top_band=0.30, bot_band=0.12, center=None, opacity=1.0):
    """Glass inside `alpha` (float, placed at x0,y0): magnified pixels behind (×mag about the shape centre), white tint,
    bright top band, dark bottom band, 1.5 px white rim brighter at the top. Returns nothing (draws into dst)."""
    h, w = alpha.shape
    if opacity <= 0.003: return
    if shadow > 0:
        soft_shadow(dst, alpha, x0, y0, dy=max(4, h * 0.04), sigma=max(6, min(h, w) * 0.06), k=shadow * opacity)
    r = roi(dst, x0, y0, w, h)
    if r is None: return
    ys = np.where(alpha.max(1) > 0.5)[0]
    xs = np.where(alpha.max(0) > 0.5)[0]
    if len(ys) == 0: return
    top, bot = ys[0], ys[-1]
    if center is None:
        cx, cy = (xs[0] + xs[-1]) / 2, (top + bot) / 2
    else:
        cx, cy = center
    # local copy of what is behind (padded with edge replicate)
    H, W = dst.shape[:2]
    gx0, gy0 = max(0, x0), max(0, y0)
    patch = np.zeros((h, w, 3), np.float32)
    (ds, ls) = r
    patch[ls] = dst[ds].astype(np.float32)
    M = np.float32([[1 / mag, 0, cx - cx / mag], [0, 1 / mag, cy - cy / mag]])
    g = cv2.warpAffine(patch, M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    if darken > 0:
        g *= (1 - darken)
    g += (255 - g) * tint
    yy = (np.arange(h, dtype=np.float32) - top) / max(1, bot - top)
    tb = np.clip(1 - yy / 0.20, 0, 1) ** 2 * top_band
    bb = np.clip(1 - (1 - yy) / 0.22, 0, 1) ** 2 * bot_band
    g += (255 - g) * tb[:, None, None]
    g *= (1 - bb)[:, None, None]
    a = alpha[..., None] * opacity
    out = patch + (g - patch) * a
    # rim: ring = alpha − eroded alpha
    er = cv2.erode(alpha, np.ones((3, 3), np.uint8), iterations=1)
    ring = np.clip(alpha - er, 0, 1) * rim
    rim_a = ring * (0.95 - 0.55 * np.clip(yy, 0, 1))[:, None] * opacity
    out += (255 - out) * rim_a[..., None]
    dst[ds] = np.clip(out[ls] + 0.5, 0, 255).astype(np.uint8)


def glass_rrect(dst, cx, cy, w, h, r, **kw):
    x0, y0 = int(cx - w / 2) - 2, int(cy - h / 2) - 2
    al = rrect_alpha(x0, y0, int(w) + 5, int(h) + 5, cx, cy, w, h, r)
    glass(dst, al, x0, y0, **kw)
    return al, x0, y0

def glass_circle(dst, cx, cy, rad, **kw):
    x0, y0 = int(cx - rad) - 2, int(cy - rad) - 2
    al = circle_alpha(x0, y0, int(2 * rad) + 5, int(2 * rad) + 5, cx, cy, rad)
    glass(dst, al, x0, y0, **kw)
    return al, x0, y0


# ---------------- icons (line icons, ink) ----------------
@functools.lru_cache(maxsize=256)
def icon(name, S, lw=None):
    """Alpha (S×S float32) of a simple stroked icon."""
    K = 4
    Z = S * K
    lw = int((lw or max(2.0, S * 0.085)) * K)
    im = Image.new('L', (Z, Z), 0)
    d = ImageDraw.Draw(im)
    def P(x, y): return (x * Z, y * Z)
    def line(pts, width=lw):
        d.line([P(*p) for p in pts], fill=255, width=width, joint='curve')
        for p in (pts[0], pts[-1]):
            x, y = P(*p); r = width / 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    def circ(cx, cy, r, width=lw, fillc=None):
        x, y = P(cx, cy); rr = r * Z
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=255, width=width, fill=fillc)
    def disc(cx, cy, r):
        x, y = P(cx, cy); rr = r * Z
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=255)
    def rrect(x0, y0, x1, y1, r, width=lw, fillc=None):
        d.rounded_rectangle([*P(x0, y0), *P(x1, y1)], radius=r * Z, outline=255, width=width, fill=fillc)
    if name == 'person':
        circ(0.5, 0.33, 0.15)
        d.arc([*P(0.2, 0.58), *P(0.8, 1.18)], 180, 360, fill=255, width=lw)
    elif name == 'coins':
        for k, y in enumerate((0.72, 0.56, 0.40)):
            d.ellipse([*P(0.2, y - 0.09), *P(0.8, y + 0.09)], outline=255, width=lw)
        circ(0.5, 0.24, 0.0)
    elif name == 'trophy':
        d.arc([*P(0.28, 0.0), *P(0.72, 0.62)], 0, 180, fill=255, width=lw)
        line([(0.28, 0.16), (0.72, 0.16)])
        line([(0.28, 0.16), (0.28, 0.31)]); line([(0.72, 0.16), (0.72, 0.31)])
        d.arc([*P(0.12, 0.16), *P(0.32, 0.42)], 90, 270, fill=255, width=lw)
        d.arc([*P(0.68, 0.16), *P(0.88, 0.42)], 270, 90, fill=255, width=lw)
        line([(0.5, 0.62), (0.5, 0.78)]); line([(0.32, 0.84), (0.68, 0.84)])
    elif name == 'book':
        line([(0.5, 0.26), (0.5, 0.84)])
        line([(0.5, 0.26), (0.14, 0.18), (0.14, 0.76), (0.5, 0.84), (0.86, 0.76), (0.86, 0.18), (0.5, 0.26)])
    elif name == 'briefcase':
        rrect(0.12, 0.32, 0.88, 0.82, 0.08)
        d.rounded_rectangle([*P(0.36, 0.16), *P(0.64, 0.33)], radius=0.05 * Z, outline=255, width=lw)
        line([(0.12, 0.52), (0.88, 0.52)])
    elif name == 'warning':
        line([(0.5, 0.12), (0.9, 0.84), (0.1, 0.84), (0.5, 0.12)])
        line([(0.5, 0.38), (0.5, 0.6)]); disc(0.5, 0.72, lw / Z * 0.75)
    elif name == 'x':
        line([(0.22, 0.22), (0.78, 0.78)]); line([(0.78, 0.22), (0.22, 0.78)])
    elif name == 'check':
        line([(0.18, 0.54), (0.42, 0.76), (0.84, 0.28)])
    elif name == 'star':
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            r = 0.42 if k % 2 == 0 else 0.18
            pts.append((0.5 + r * math.cos(a), 0.54 + r * math.sin(a)))
        line(pts + [pts[0]])
    elif name == 'badge':
        rrect(0.14, 0.2, 0.86, 0.8, 0.1)
        circ(0.36, 0.44, 0.08)
        line([(0.56, 0.42), (0.74, 0.42)]); line([(0.56, 0.58), (0.7, 0.58)])
        d.arc([*P(0.22, 0.56), *P(0.5, 0.82)], 180, 360, fill=255, width=lw)
    elif name == 'crown':
        line([(0.14, 0.74), (0.14, 0.3), (0.34, 0.52), (0.5, 0.24), (0.66, 0.52), (0.86, 0.3), (0.86, 0.74), (0.14, 0.74)])
    elif name == 'bulb':
        d.arc([*P(0.24, 0.1), *P(0.76, 0.62)], 140, 400, fill=255, width=lw)
        line([(0.38, 0.6), (0.38, 0.7), (0.62, 0.7), (0.62, 0.6)])
        line([(0.4, 0.82), (0.6, 0.82)])
    elif name == 'clock':
        circ(0.5, 0.5, 0.38)
        line([(0.5, 0.5), (0.5, 0.28)]); line([(0.5, 0.5), (0.66, 0.6)])
    elif name == 'flag':
        line([(0.26, 0.9), (0.26, 0.12)])
        d.polygon([P(0.26, 0.12), P(0.8, 0.24), P(0.26, 0.42)], fill=255)
    elif name == 'pin':
        d.pieslice([*P(0.22, 0.08), *P(0.78, 0.64)], 150, 390, fill=255)
        d.polygon([P(0.27, 0.48), P(0.5, 0.92), P(0.73, 0.48)], fill=255)
        x, y = P(0.5, 0.36); rr = 0.1 * Z
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=0)
    elif name == 'fork':
        line([(0.5, 0.9), (0.5, 0.52)]); line([(0.5, 0.52), (0.2, 0.16)]); line([(0.5, 0.52), (0.8, 0.16)])
        line([(0.2, 0.16), (0.2, 0.32)]); line([(0.2, 0.16), (0.36, 0.16)])
    elif name == 'arrow':
        line([(0.16, 0.5), (0.84, 0.5)]); line([(0.6, 0.26), (0.84, 0.5), (0.6, 0.74)])
    elif name == 'down':
        line([(0.5, 0.14), (0.5, 0.84)]); line([(0.26, 0.6), (0.5, 0.84), (0.74, 0.6)])
    elif name == 'wallet':
        rrect(0.12, 0.26, 0.88, 0.8, 0.1)
        rrect(0.58, 0.44, 0.88, 0.62, 0.05)
        line([(0.2, 0.26), (0.66, 0.14), (0.72, 0.26)])
    elif name == 'bolt':
        d.polygon([P(0.56, 0.06), P(0.2, 0.56), P(0.46, 0.56), P(0.4, 0.94), P(0.8, 0.42), P(0.54, 0.42)], fill=255)
    elif name == 'compass':
        circ(0.5, 0.5, 0.4)
        d.polygon([P(0.5, 0.16), P(0.6, 0.5), P(0.5, 0.84), P(0.4, 0.5)], fill=255)
    elif name == 'dot':
        disc(0.5, 0.5, 0.22)
    elif name == 'ff':
        d.polygon([P(0.12, 0.22), P(0.5, 0.5), P(0.12, 0.78)], fill=255)
        d.polygon([P(0.5, 0.22), P(0.88, 0.5), P(0.5, 0.78)], fill=255)
    a = np.asarray(im, np.float32) / 255
    return cv2.resize(a, (S, S), interpolation=cv2.INTER_AREA)


# ---------------- paper ----------------
@functools.lru_cache(maxsize=8)
def paper(w, h, seed=3):
    g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    im = BG1[None, None, :] * (1 - g) + BG2[None, None, :] * g
    im = np.repeat(im, w, axis=1)
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1.1, (h, w, 1)).astype(np.float32)
    im = im + n
    return np.clip(im + 0.5, 0, 255).astype(np.uint8)

@functools.lru_cache(maxsize=16)
def dot_grid(w, h, step, r=1.6):
    """Alpha of a faint dot grid (what the glass magnifies on paper)."""
    a = np.zeros((h, w), np.float32)
    ox, oy = (w % step) / 2, (h % step) / 2
    for y in np.arange(oy + step / 2, h, step):
        for x in np.arange(ox + step / 2, w, step):
            cv2.circle(a, (int(x * 4), int(y * 4)), int(r * 4), 1.0, -1, lineType=cv2.LINE_AA, shift=2)
    # soft vignette so the grid fades at the edges
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = np.clip(1.25 - np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2), 0, 1)
    return a * v


# ---------------- procedural photo: a long road at golden hour ----------------
@functools.lru_cache(maxsize=4)
def road_photo(W=1400, H=900, seed=7):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    hz = H * 0.50
    # sky
    top = np.array([128, 160, 196], np.float32); mid = np.array([236, 196, 160], np.float32); low = np.array([250, 214, 164], np.float32)
    s = np.clip(yy / hz, 0, 1)[..., None]
    sky = top * (1 - s) ** 1.4 + mid * (1 - (1 - s) ** 1.4)
    sky = sky * (1 - s ** 6) + low * s ** 6
    # sun + soft halo (it is part of the photo)
    sx, sy = W * 0.5, hz - H * 0.035
    dsun = np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2)
    halo = np.exp(-(dsun / (W * 0.16)) ** 2)[..., None]
    sky = sky + (np.array([255, 236, 200], np.float32) - sky) * halo * 0.65
    sky = np.where((dsun < W * 0.032)[..., None], np.array([255, 245, 222], np.float32), sky)
    img = sky
    # distant hills (two layers)
    xs = np.arange(W, dtype=np.float32)
    def ridge(base, amp, freqs, ph):
        r = np.zeros(W, np.float32)
        for f, a, p in zip(freqs, amp, ph):
            r += a * np.sin(xs / W * f * 2 * np.pi + p)
        return base + r
    for base, amp, col in ((hz - H * 0.05, (H * 0.02, H * 0.012, H * 0.006), (196, 158, 138)),
                           (hz - H * 0.015, (H * 0.014, H * 0.008, H * 0.004), (168, 128, 106))):
        rr = ridge(base, amp, (1.3, 3.1, 7.7), rng.uniform(0, 6, 3))
        m = (yy > rr[None, :])[..., None]
        img = np.where(m, np.array(col, np.float32), img)
    # ground
    g = np.clip((yy - hz) / (H - hz), 0, 1)[..., None]
    ground = np.array([214, 178, 128], np.float32) * (1 - g) + np.array([150, 108, 72], np.float32) * g
    img = np.where((yy >= hz)[..., None], ground, img)
    # road (perspective trapezoid to the vanishing point)
    vx = W * 0.5
    t = np.clip((yy - hz) / (H - hz), 0, 1)
    half = 2 + t * W * 0.42
    road = (np.abs(xx - vx) < half) & (yy >= hz)
    rc = np.array([118, 104, 96], np.float32) * (1 - t[..., None]) + np.array([58, 54, 54], np.float32) * t[..., None]
    img = np.where(road[..., None], rc, img)
    # edge lines + dashed centre line (dashes shrink with distance)
    edge = road & (np.abs(np.abs(xx - vx) - half * 0.92) < (0.6 + t * 4))
    img = np.where(edge[..., None], np.array([236, 222, 200], np.float32), img)
    zz = 1.0 / np.maximum(t, 0.02)                       # depth
    dash = (np.mod(zz * 1.6, 2.0) < 1.0) & (np.abs(xx - vx) < (0.4 + t * 7)) & (yy > hz + 2)
    img = np.where(dash[..., None], np.array([250, 238, 214], np.float32), img)
    # warm grade + gentle grain
    img = img * np.array([1.03, 1.0, 0.94], np.float32)
    img += rng.normal(0, 2.0, img.shape).astype(np.float32)
    img = cv2.GaussianBlur(img, (0, 0), 0.6)
    return np.clip(img, 0, 255).astype(np.uint8)


_HC = {}
def hero(text, mw, mh):
    k = (text, int(mw), int(mh))
    if k not in _HC:
        _HC[k] = HeroWord.fit(text, mw, mh)
    return _HC[k]



# ---------------- low-level drawing helpers ----------------
def stroke(dst, pts, width, color, frac=1.0, opacity=1.0, ss=3):
    """Polyline drawn up to `frac` of its length (strokes draw themselves), round caps."""
    if frac <= 0 or len(pts) < 2: return
    P = np.array(pts, np.float64)
    seg = np.sqrt(((P[1:] - P[:-1]) ** 2).sum(1))
    L = seg.sum() * min(1.0, frac)
    out = [P[0]]
    acc = 0.0
    for k in range(len(seg)):
        if acc + seg[k] >= L:
            r = (L - acc) / max(seg[k], 1e-6)
            out.append(P[k] + (P[k + 1] - P[k]) * r)
            break
        out.append(P[k + 1]); acc += seg[k]
    Q = np.array(out)
    pad = width + 4
    x0, y0 = int(Q[:, 0].min() - pad), int(Q[:, 1].min() - pad)
    x1, y1 = int(Q[:, 0].max() + pad), int(Q[:, 1].max() + pad)
    w, h = x1 - x0, y1 - y0
    im = Image.new('L', (w * ss, h * ss), 0)
    d = ImageDraw.Draw(im)
    pts2 = [((x - x0) * ss, (y - y0) * ss) for x, y in Q]
    d.line(pts2, fill=255, width=int(width * ss), joint='curve')
    for (x, y) in (pts2[0], pts2[-1]):
        r = width * ss / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    a = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    fill(dst, a, color, x0, y0, opacity)
    return Q[-1]

def arc(dst, cx, cy, r, width, a0, a1, color, opacity=1.0, ss=3):
    """Arc from angle a0 to a1 (degrees, 0 = right, clockwise like PIL)."""
    if a1 - a0 <= 0.2: return
    pad = int(r + width + 4)
    x0, y0 = int(cx - pad), int(cy - pad)
    w = h = 2 * pad
    im = Image.new('L', (w * ss, h * ss), 0)
    d = ImageDraw.Draw(im)
    c = pad * ss
    rr = r * ss
    d.arc([c - rr, c - rr, c + rr, c + rr], a0, a1, fill=255, width=int(width * ss))
    # round caps
    for a in (a0, a1):
        x = c + rr * math.cos(math.radians(a)) - (width * ss / 2) * 0
        y = c + rr * math.sin(math.radians(a))
        rad = width * ss / 2
        xm = c + (rr - width * ss / 2) * math.cos(math.radians(a))
        ym = c + (rr - width * ss / 2) * math.sin(math.radians(a))
        d.ellipse([xm - rad, ym - rad, xm + rad, ym + rad], fill=255)
    a = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    fill(dst, a, color, x0 + (cx - int(cx)), y0, opacity)

def disc(dst, cx, cy, r, color, opacity=1.0):
    x0, y0 = int(cx - r) - 2, int(cy - r) - 2
    a = circle_alpha(x0, y0, int(2 * r) + 5, int(2 * r) + 5, cx, cy, r)
    fill(dst, a, color, x0, y0, opacity)

def ring(dst, cx, cy, r, width, color, opacity=1.0):
    x0, y0 = int(cx - r - width) - 2, int(cy - r - width) - 2
    s = int(2 * (r + width)) + 5
    a = ring_alpha(x0, y0, s, s, cx, cy, r, width)
    fill(dst, a, color, x0, y0, opacity)

def rrect_fill(dst, cx, cy, w, h, r, color, opacity=1.0, shadow=0.0):
    x0, y0 = int(cx - w / 2) - 2, int(cy - h / 2) - 2
    a = rrect_alpha(x0, y0, int(w) + 5, int(h) + 5, cx, cy, w, h, r)
    if shadow > 0:
        soft_shadow(dst, a, x0, y0, dy=max(4, h * 0.035), sigma=max(8, min(w, h) * 0.06), k=shadow)
    fill(dst, a, color, x0, y0, opacity)
    return a, x0, y0

def rrect_stroke(dst, cx, cy, w, h, r, width, color, frac=1.0, opacity=1.0):
    """Rounded-rect outline that draws itself (starts top-left, clockwise)."""
    pts = []
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    def corner(cxp, cyp, a0):
        for k in range(9):
            a = math.radians(a0 + k * 90 / 8)
            pts.append((cxp + r * math.cos(a), cyp + r * math.sin(a)))
    pts.append((x0 + r, y0))
    pts.append((x1 - r, y0)); corner(x1 - r, y0 + r, -90)
    pts.append((x1, y1 - r)); corner(x1 - r, y1 - r, 0)
    pts.append((x0 + r, y1)); corner(x0 + r, y1 - r, 90)
    pts.append((x0, y0 + r)); corner(x0 + r, y0 + r, 180)
    stroke(dst, pts, width, color, frac, opacity)

def icon_at(dst, name, cx, cy, size, color=INK, scale=1.0, opacity=1.0):
    S = max(6, int(round(size * scale)))
    a = icon(name, S)
    fill(dst, a, color, int(round(cx - S / 2)), int(round(cy - S / 2)), opacity)

def bezier(p0, p1, p2, p3, n=48):
    t = np.linspace(0, 1, n)[:, None]
    P = [np.array(p) for p in (p0, p1, p2, p3)]
    return ((1 - t) ** 3) * P[0] + 3 * ((1 - t) ** 2) * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3]

def path_point(pts, frac):
    P = np.array(pts, np.float64)
    seg = np.sqrt(((P[1:] - P[:-1]) ** 2).sum(1))
    L = seg.sum() * clamp(frac)
    acc = 0.0
    for k in range(len(seg)):
        if acc + seg[k] >= L:
            r = (L - acc) / max(seg[k], 1e-6)
            return P[k] + (P[k + 1] - P[k]) * r
        acc += seg[k]
    return P[-1]


_TC = {}
def T(text, px, path=F_UI):
    k = (text, int(px), path)
    if k not in _TC:
        _TC[k] = UIText(text, max(8, int(px)), path)
    return _TC[k]

def text_at(dst, text, px, x, y, color=INK, path=F_UI, align='left', opacity=1.0, valign='middle'):
    """Static UI text; x,y = anchor (left/centre/right), y = vertical middle of the ink."""
    tt = T(text, px, path)
    xx = x if align == 'left' else (x - tt.w / 2 if align == 'center' else x - tt.w)
    yy = y - (tt.top + tt.bot) / 2 if valign == 'middle' else y - tt.top
    fill(dst, tt.a, color, int(round(xx)), int(round(yy)), opacity)
    return tt

def text_rise(dst, text, px, x, y, t, t_in, t_out=None, color=INK, path=F_UI, align='left'):
    tt = T(text, px, path)
    xx = x if align == 'left' else (x - tt.w / 2 if align == 'center' else x - tt.w)
    ui_rise(dst, tt, int(round(xx)), int(round(y - (tt.top + tt.bot) / 2)), t, t_in, t_out, color)
    return tt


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
            self.vis = (x, y + h * 0.165, w, h * 0.835)
        vx, vy, vw, vh = self.vis
        self.cx, self.cy = vx + vw / 2, vy + vh / 2

    def fit(self, wu, hu):
        vx, vy, vw, vh = self.vis
        return min(vw / wu, vh / hu)


class G:
    """Unit geometry of one visual fitted to the box (aspect wu×hu), with slide-in and exit."""
    def __init__(self, L, t, aspect, enter=None, exit=None):
        self.u = L.fit(*aspect)
        dx = 0.0
        if enter is not None:
            dx += (1 - ease_out_cubic((t - enter) / 0.7)) * (L.vis[2] * 0.5 + self.u * aspect[0] / 2 + 60)
        if exit is not None and t > exit:
            q = ease_in_cubic((t - exit) / 0.45)
            if L.wide:
                self.u *= max(0.0, 1 - q)
            else:
                dx -= q * (L.vis[0] + L.vis[2] / 2 + self.u * aspect[0] / 2 + 60)
        self.cx = L.cx + dx
        self.cy = L.cy
    def P(self, u, v):
        return (self.cx + u * self.u, self.cy + v * self.u)
    def S(self, l):
        return l * self.u


def draw_heroes(dst, L, words, t, end=None, color=INK):
    hx, hy, hw_, hh_ = L.hero
    for k, w in enumerate(words):
        t_in, text = w[0], w[1]
        col = w[2] if len(w) > 2 else color
        t_out = words[k + 1][0] - 0.30 if k + 1 < len(words) else end
        if t < t_in or (t_out is not None and t > t_out + 0.9): continue
        hwd = hero(text, hw_, hh_)
        x = hx if L.wide else hx + (hw_ - hwd.w) / 2
        y = hy + (hh_ - hwd.ink_h) / 2
        hwd.draw(dst, int(round(x)), int(round(y)), t, t_in, t_out, color=col)



# ---------------- soft entrances ----------------
def ap(t, t0, t_out=None, dur=0.6, rise=22.0, sc0=0.94, out=0.42):
    """(opacity, dy, scale) of an element that fades + rises + scales in, and fades + sinks out. None when hidden."""
    if t < t0: return None
    p = ease_out_cubic((t - t0) / dur)
    a = clamp((t - t0) / (dur * 0.65))
    dy = (1 - p) * rise
    s = sc0 + (1 - sc0) * p
    if t_out is not None and t > t_out:
        q = ease_io_cubic((t - t_out) / out)
        if q >= 1: return None
        a *= 1 - q; dy += q * rise * 0.6; s *= 1 - 0.04 * q
    if a <= 0.004: return None
    return a, dy, s


def surface(dst, cx, cy, w, h, r, a=1.0, color=SURFACE, shadow=0.11, border=0.07):
    x0, y0 = int(cx - w / 2) - 2, int(cy - h / 2) - 2
    al = rrect_alpha(x0, y0, int(w) + 5, int(h) + 5, cx, cy, w, h, r)
    soft_shadow(dst, al, x0, y0, dy=max(4, h * 0.05), sigma=max(8, min(w, h) * 0.08), k=shadow * a)
    fill(dst, al, color, x0, y0, a)
    if border > 0:
        er = cv2.erode(al, np.ones((3, 3), np.uint8))
        fill(dst, np.clip(al - er, 0, 1), INK, x0, y0, border * a)
    return al, x0, y0


def chip(dst, cx, cy, size, name, bg=INK, fg=WHITE, a=1.0):
    x0, y0 = int(cx - size / 2) - 2, int(cy - size / 2) - 2
    al = rrect_alpha(x0, y0, int(size) + 5, int(size) + 5, cx, cy, size, size, size * 0.27)
    fill(dst, al, bg, x0, y0, a)
    icon_at(dst, name, cx, cy, size * 0.60, fg, 1.0, a)


def label(dst, text, px, x, y, t, t0, t_out=None, color=INK, path=F_UI, align='left', a_mul=1.0):
    """Text that fades + rises 10 px into place (and sinks out)."""
    st = ap(t, t0, t_out, dur=0.5, rise=max(6.0, px * 0.45), sc0=1.0, out=0.35)
    if st is None: return
    a, dy, _ = st
    tt = T(text, px, path)
    xx = x if align == 'left' else (x - tt.w / 2 if align == 'center' else x - tt.w)
    yy = y - (tt.top + tt.bot) / 2 + dy
    if abs(dy - round(dy)) > 0.05:
        img = shift_sub(tt.a, 0, dy - math.floor(dy)); yy = y - (tt.top + tt.bot) / 2 + math.floor(dy)
    else:
        img = tt.a
    fill(dst, img, color, int(round(xx)), int(round(yy)), a * a_mul)


def info_card(dst, cx, cy, w, h, t, t0, t_out, icon_name, title, sub=None, glassy=False, chip_bg=INK, tint=0.80):
    """Card with an icon chip, a title and a one-line explanation (white on paper, glass on footage)."""
    st = ap(t, t0, t_out)
    if st is None: return
    a, dy, s = st
    W_, H_ = w * s, h * s
    yy = cy + dy
    if glassy:
        glass_rrect(dst, cx, yy, W_, H_, H_ * 0.26, mag=1.18, tint=tint, shadow=0.16, opacity=a)
    else:
        surface(dst, cx, yy, W_, H_, H_ * 0.26, a)
    pad = h * 0.20
    cs = h * 0.54
    icx = cx - W_ / 2 + pad + cs / 2
    ca = ap(t, t0 + 0.12, t_out, dur=0.5, rise=0, sc0=0.8)
    if ca:
        chip(dst, icx, yy, cs * ca[2], icon_name, chip_bg, WHITE, ca[0])
    tx = icx + cs / 2 + h * 0.17
    if sub:
        label(dst, title, h * 0.24, tx, yy - h * 0.13, t, t0 + 0.18, t_out, INK, F_UI)
        label(dst, sub, h * 0.185, tx, yy + h * 0.17, t, t0 + 0.26, t_out, MUTED, F_UI_M)
    else:
        label(dst, title, h * 0.28, tx, yy, t, t0 + 0.18, t_out, INK, F_UI)


def info_w(h, title, sub=None):
    tw = T(title, h * (0.24 if sub else 0.28), F_UI).w
    sw = T(sub, h * 0.185, F_UI_M).w if sub else 0
    return h * 0.20 + h * 0.54 + h * 0.17 + max(tw, sw) + h * 0.32


def pill(dst, cx, cy, text, px, t, t0, t_out=None, icon_name=None, dark=True):
    st = ap(t, t0, t_out, dur=0.55, rise=16)
    if st is None: return
    a, dy, s = st
    tt = T(text, px, F_UI)
    iw = px * 1.25 if icon_name else 0
    w = (tt.w + iw + px * 1.9) * s
    h = px * 2.05 * s
    yy = cy + dy
    if dark:
        x0, y0 = int(cx - w / 2) - 2, int(yy - h / 2) - 2
        al = rrect_alpha(x0, y0, int(w) + 5, int(h) + 5, cx, yy, w, h, h / 2)
        soft_shadow(dst, al, x0, y0, dy=5, sigma=9, k=0.14 * a)
        fill(dst, al, INK, x0, y0, a)
        tc = WHITE
    else:
        surface(dst, cx, yy, w, h, h / 2, a)
        tc = INK
    x = cx - (tt.w + iw) / 2
    if icon_name:
        icon_at(dst, icon_name, x + px * 0.45, yy, px * 0.95, ORANGE, 1.0, a)
        x += iw
    label(dst, text, px, x, yy, t, t0 + 0.12, t_out, tc, F_UI)


