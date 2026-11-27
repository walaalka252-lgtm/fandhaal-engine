"""Glass-and-red 3D-look icons (the user's two icon references): a red layer behind a frosted-glass layer, red
details, soft red glow; big ones stand on a black glossy platform with a red light around its foot."""
import math
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ENG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'fonts') + os.sep


def C(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


RED_T, RED_B, RED = C('#FF4A4F'), C('#B5001A'), C('#E3162B')
WHITE = np.ones(3, np.float32)


def mask(S, fn, ss=4):
    """Anti-aliased mask (S×S) from a PIL drawing in unit coordinates: fn(draw, N) with N = S*ss."""
    N = int(S * ss)
    im = Image.new('L', (N, N), 0)
    fn(ImageDraw.Draw(im), N)
    return np.asarray(im.resize((int(S), int(S)), Image.LANCZOS), np.float32) / 255.0


def erode(m, k):
    k = max(1, int(round(k)))
    return cv2.erode(m, np.ones((2 * k + 1, 2 * k + 1), np.uint8))


def blur(m, s):
    return cv2.GaussianBlur(m, (0, 0), max(0.5, s))


def vgrad(S, a, b):
    """(S, S, 3) vertical gradient a (top) → b (bottom)."""
    y = np.linspace(0, 1, int(S), dtype=np.float32)[:, None, None]
    return np.broadcast_to(a * (1 - y) + b * y, (int(S), int(S), 3)).copy()


def over(dst, src):
    """premultiplied src over premultiplied dst (same size)."""
    dst[...] = src + dst * (1 - src[..., 3:4])


def layer(rgb, a):
    return np.concatenate([rgb * a[..., None], a[..., None]], axis=2).astype(np.float32)


def red_layer(m, S):
    """Solid glossy red with a top highlight and a darker lower rim."""
    rgb = vgrad(S, RED_T, RED_B)
    y = np.linspace(0, 1, int(S), dtype=np.float32)[:, None]
    inner = erode(m, S * 0.02)
    rim = np.clip(m - inner, 0, 1)
    shade = 1 - 0.28 * rim * (y > 0.45)
    rgb *= shade[..., None]
    hi = blur(np.clip(inner - np.roll(inner, int(S * 0.05), axis=0), 0, 1), S * 0.012) * 0.45
    rgb = rgb * (1 - hi[..., None]) + WHITE * hi[..., None]
    return layer(rgb, m)


def glass_layer(m, S, under, tint=0.0):
    """Frosted glass over `under` (premultiplied (S,S,4)): blurred, milky, bright rim, soft top light."""
    ua = under[..., 3:4]
    ub = blur(under[..., :3], S * 0.035) if ua.max() > 0 else under[..., :3]
    uab = blur(under[..., 3], S * 0.035)[..., None]
    y = np.linspace(0, 1, int(S), dtype=np.float32)[:, None]
    milk = 0.42 - 0.2 * y                           # whiter at the top
    base = ub * 0.92 + C('#F4F1F2') * (1 - uab)     # what shows through: the red behind, else a pale backdrop
    rgb = base * (1 - milk[..., None]) + WHITE * milk[..., None]
    if tint:
        rgb = rgb * (1 - tint) + (RED_T * 0.6 + WHITE * 0.4) * tint
    a = m * (0.58 + 0.3 * uab[..., 0] + 0.12 * (1 - y))
    inner = erode(m, S * 0.012)
    rim = np.clip(m - inner, 0, 1)
    ra = rim * (0.95 - 0.55 * y)
    rgb = rgb * (1 - ra[..., None]) + WHITE * ra[..., None]
    a = np.maximum(a, rim * (0.9 - 0.4 * y))
    lower = np.clip(inner - np.roll(inner, -int(S * 0.025), axis=0), 0, 1) * (y > 0.5)
    rgb = rgb * (1 - 0.25 * lower[..., None])
    spec = blur(np.clip(erode(m, S * 0.06) - np.roll(erode(m, S * 0.06), int(S * 0.09), axis=0), 0, 1), S * 0.03) * 0.35 * (y < 0.5)
    rgb = rgb * (1 - spec[..., None]) + WHITE * spec[..., None]
    return layer(np.clip(rgb, 0, 1), np.clip(a, 0, 1))


def shift(m, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(m, M, (m.shape[1], m.shape[0]))


# ---------------------------------------------------------------- shapes (unit coordinates)
def P(N, *pts):
    return [(x * N, y * N) for x, y in pts]


def rrect(d, N, x0, y0, x1, y1, r):
    d.rounded_rectangle([x0 * N, y0 * N, x1 * N, y1 * N], radius=r * N, fill=255)


def stroke(d, N, pts, w):
    q = P(N, *pts)
    d.line(q, fill=255, width=int(w * N), joint='curve')
    for x, y in (q[0], q[-1]):
        d.ellipse([x - w * N / 2, y - w * N / 2, x + w * N / 2, y + w * N / 2], fill=255)


def shield(d, N, s=1.0, ox=0.0, oy=0.0):
    pts = [(0.5, 0.08), (0.85, 0.2), (0.82, 0.55), (0.5, 0.92), (0.18, 0.55), (0.15, 0.2)]
    c = (0.5, 0.5)
    q = [((x - c[0]) * s + c[0] + ox, (y - c[1]) * s + c[1] + oy) for x, y in pts]
    d.polygon(P(N, *q), fill=255)


def person(d, N, ox=0.0, oy=0.0, s=1.0):
    d.ellipse([(0.36 * s + ox) * N, (0.12 * s + oy) * N, (0.64 * s + ox) * N, (0.4 * s + oy) * N], fill=255)
    d.chord([(0.16 * s + ox) * N, (0.46 * s + oy) * N, (0.84 * s + ox) * N, (1.14 * s + oy) * N], 180, 360, fill=255)


def bubble(d, N, x0, y0, x1, y1):
    rrect(d, N, x0, y0, x1, y1, 0.07)
    d.polygon(P(N, (x0 + 0.1, y1 - 0.02), (x0 + 0.1, y1 + 0.12), (x0 + 0.24, y1 - 0.02)), fill=255)


def heart(d, N, ox=0.0, oy=0.0):
    d.ellipse([(0.12 + ox) * N, (0.2 + oy) * N, (0.52 + ox) * N, (0.6 + oy) * N], fill=255)
    d.ellipse([(0.48 + ox) * N, (0.2 + oy) * N, (0.88 + ox) * N, (0.6 + oy) * N], fill=255)
    d.polygon(P(N, (0.14 + ox, 0.47 + oy), (0.5 + ox, 0.86 + oy), (0.86 + ox, 0.47 + oy), (0.5 + ox, 0.38 + oy)), fill=255)


def star(d, N, ox=0.0, oy=0.0):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 0.42 if i % 2 == 0 else 0.19
        pts.append((0.5 + ox + r * math.cos(a), 0.53 + oy + r * math.sin(a)))
    d.polygon(P(N, *pts), fill=255)


def gear(d, N):
    c, R, r = 0.5 * N, 0.4 * N, 0.31 * N
    pts = []
    for i in range(8):
        a0 = i * math.pi / 4
        for da, rad in ((-0.2, r), (-0.13, R), (0.13, R), (0.2, r)):
            pts.append((c + rad * math.cos(a0 + da), c + rad * math.sin(a0 + da)))
    d.polygon(pts, fill=255)
    d.ellipse([c - r * 1.02, c - r * 1.02, c + r * 1.02, c + r * 1.02], fill=255)
    d.ellipse([c - 0.13 * N, c - 0.13 * N, c + 0.13 * N, c + 0.13 * N], fill=0)


def compose(kind, S):
    """(red premult layer, glass mask, details [(mask, colour)], tint) for an icon of size S."""
    E = lambda fn: mask(S, fn)
    red_m = np.zeros((S, S), np.float32)
    glass_m = np.zeros((S, S), np.float32)
    det, tint = [], 0.0
    if kind == 'shield':
        red_m = E(lambda d, N: shield(d, N, 1.0, 0.05, -0.04))
        glass_m = E(lambda d, N: shield(d, N, 1.0, -0.02, 0.02))
        det.append((E(lambda d, N: stroke(d, N, [(0.33, 0.5), (0.46, 0.63), (0.68, 0.38)], 0.065)), RED))
    elif kind == 'chat':
        red_m = E(lambda d, N: bubble(d, N, 0.24, 0.1, 0.92, 0.6))
        glass_m = E(lambda d, N: bubble(d, N, 0.08, 0.24, 0.78, 0.74))
        det.append((E(lambda d, N: stroke(d, N, [(0.28, 0.5), (0.39, 0.61), (0.58, 0.4)], 0.06)), RED))
    elif kind == 'users':
        red_m = E(lambda d, N: person(d, N, 0.16, -0.04, 0.82))
        glass_m = E(lambda d, N: person(d, N, -0.08, 0.04, 0.86))
    elif kind == 'user_check':
        glass_m = E(lambda d, N: person(d, N, -0.06, 0.0, 0.92))
        red_m = E(lambda d, N: d.ellipse([0.54 * N, 0.54 * N, 0.92 * N, 0.92 * N], fill=255))
        det.append((E(lambda d, N: stroke(d, N, [(0.63, 0.73), (0.7, 0.8), (0.83, 0.66)], 0.05)), WHITE))
    elif kind == 'clock':
        glass_m = E(lambda d, N: d.ellipse([0.1 * N, 0.1 * N, 0.9 * N, 0.9 * N], fill=255))
        red_m = E(lambda d, N: d.arc([0.03 * N, 0.03 * N, 0.97 * N, 0.97 * N], 200, 330, fill=255, width=int(0.09 * N)))
        det.append((E(lambda d, N: stroke(d, N, [(0.5, 0.26), (0.5, 0.52), (0.67, 0.62)], 0.065)), RED))
    elif kind == 'pin':
        glass_m = E(lambda d, N: (d.ellipse([0.2 * N, 0.06 * N, 0.8 * N, 0.66 * N], fill=255),
                                  d.polygon(P(N, (0.24, 0.48), (0.5, 0.95), (0.76, 0.48)), fill=255)))
        red_m = E(lambda d, N: d.ellipse([0.36 * N, 0.22 * N, 0.64 * N, 0.5 * N], fill=255))
    elif kind == 'dollar':
        glass_m = E(lambda d, N: d.ellipse([0.08 * N, 0.08 * N, 0.92 * N, 0.92 * N], outline=255, width=int(0.13 * N)))
        red_m = E(lambda d, N: d.arc([0.08 * N, 0.08 * N, 0.92 * N, 0.92 * N], -90, 160, fill=255, width=int(0.13 * N)))
        f = ImageFont.truetype(ENG + 'Inter-ExtraBold.otf', int(S * 4 * 0.44))
        det.append((E(lambda d, N: d.text((0.5 * N, 0.52 * N), '$', font=f, fill=255, anchor='mm')), RED))
    elif kind == 'star':
        red_m = E(lambda d, N: star(d, N, 0.05, -0.04))
        glass_m = E(lambda d, N: star(d, N, -0.02, 0.03))
    elif kind == 'heart':
        red_m = E(lambda d, N: heart(d, N, 0.05, -0.05))
        glass_m = E(lambda d, N: heart(d, N, -0.02, 0.03))
    elif kind == 'doc':
        glass_m = E(lambda d, N: d.polygon(P(N, (0.18, 0.06), (0.64, 0.06), (0.84, 0.26), (0.84, 0.94), (0.18, 0.94)), fill=255))
        det.append((E(lambda d, N: [rrect(d, N, 0.3, y, x, y + 0.06, 0.03) for y, x in ((0.36, 0.72), (0.52, 0.72), (0.68, 0.58))]), RED))
        red_m = E(lambda d, N: d.polygon(P(N, (0.64, 0.06), (0.84, 0.26), (0.64, 0.26)), fill=255))
    elif kind == 'gear':
        glass_m = E(gear)
        tint = 0.5
    elif kind == 'chart':
        glass_m = E(lambda d, N: rrect(d, N, 0.08, 0.14, 0.92, 0.86, 0.06))
        det.append((E(lambda d, N: [rrect(d, N, x, y, x + 0.1, 0.74, 0.02) for x, y in ((0.24, 0.56), (0.4, 0.44), (0.56, 0.32), (0.72, 0.22))]), RED))
    elif kind == 'warn':
        red_m = E(lambda d, N: d.polygon(P(N, (0.55, 0.04), (0.96, 0.8), (0.14, 0.8)), fill=255))
        glass_m = E(lambda d, N: d.polygon(P(N, (0.46, 0.14), (0.88, 0.92), (0.04, 0.92)), fill=255))
        det.append((E(lambda d, N: (rrect(d, N, 0.42, 0.4, 0.5, 0.68, 0.03), d.ellipse([0.42 * N, 0.73 * N, 0.5 * N, 0.81 * N], fill=255))), RED))
    elif kind == 'ban':
        glass_m = E(lambda d, N: d.ellipse([0.08 * N, 0.08 * N, 0.92 * N, 0.92 * N], fill=255))
        red_m = E(lambda d, N: d.ellipse([0.08 * N, 0.08 * N, 0.92 * N, 0.92 * N], outline=255, width=int(0.1 * N)))
        det.append((E(lambda d, N: stroke(d, N, [(0.26, 0.26), (0.74, 0.74)], 0.1)), RED))
    elif kind == 'lock':
        glass_m = E(lambda d, N: rrect(d, N, 0.16, 0.42, 0.84, 0.92, 0.08))
        red_m = E(lambda d, N: d.arc([0.28 * N, 0.08 * N, 0.72 * N, 0.62 * N], 180, 360, fill=255, width=int(0.09 * N)))
        red_m = np.maximum(red_m, E(lambda d, N: (rrect(d, N, 0.24, 0.32, 0.33, 0.46, 0.02), rrect(d, N, 0.67, 0.32, 0.76, 0.46, 0.02))))
        det.append((E(lambda d, N: d.ellipse([0.42 * N, 0.58 * N, 0.58 * N, 0.74 * N], fill=255)), RED))
    elif kind == 'nav':
        glass_m = E(lambda d, N: d.ellipse([0.06 * N, 0.06 * N, 0.94 * N, 0.94 * N], fill=255))
        det.append((E(lambda d, N: d.polygon(P(N, (0.24, 0.5), (0.76, 0.26), (0.54, 0.78), (0.48, 0.54)), fill=255)), RED))
    elif kind == 'book':
        red_m = E(lambda d, N: rrect(d, N, 0.22, 0.12, 0.86, 0.82, 0.05))
        glass_m = E(lambda d, N: rrect(d, N, 0.12, 0.2, 0.76, 0.9, 0.05))
        det.append((E(lambda d, N: [rrect(d, N, 0.24, y, 0.64, y + 0.05, 0.025) for y in (0.4, 0.52, 0.64)]), RED))
    elif kind == 'hourglass':
        glass_m = E(lambda d, N: (d.polygon(P(N, (0.24, 0.12), (0.76, 0.12), (0.56, 0.5), (0.76, 0.88), (0.24, 0.88), (0.44, 0.5)), fill=255)))
        red_m = E(lambda d, N: (d.polygon(P(N, (0.33, 0.25), (0.67, 0.25), (0.52, 0.45), (0.48, 0.45)), fill=255),
                                d.polygon(P(N, (0.5, 0.6), (0.68, 0.84), (0.32, 0.84)), fill=255)))
        det.append((E(lambda d, N: (rrect(d, N, 0.16, 0.06, 0.84, 0.13, 0.03), rrect(d, N, 0.16, 0.87, 0.84, 0.94, 0.03))), RED))
    elif kind == 'road':
        glass_m = E(lambda d, N: rrect(d, N, 0.08, 0.08, 0.92, 0.92, 0.12))
        det.append((E(lambda d, N: stroke(d, N, [(0.24, 0.78), (0.42, 0.78), (0.5, 0.62), (0.4, 0.46), (0.52, 0.34), (0.7, 0.3)], 0.07)), RED))
        red_m = E(lambda d, N: (d.ellipse([0.62 * N, 0.12 * N, 0.82 * N, 0.32 * N], fill=255),
                                d.polygon(P(N, (0.64, 0.26), (0.72, 0.42), (0.8, 0.26)), fill=255)))
    elif kind == 'bolt':
        red_m = E(lambda d, N: d.polygon(P(N, (0.62, 0.02), (0.24, 0.52), (0.48, 0.52), (0.4, 0.96), (0.82, 0.4), (0.57, 0.4)), fill=255))
        glass_m = E(lambda d, N: d.polygon(P(N, (0.55, 0.08), (0.18, 0.56), (0.42, 0.56), (0.34, 0.98), (0.74, 0.46), (0.5, 0.46)), fill=255))
    elif kind == 'bulb':
        glass_m = E(lambda d, N: (d.ellipse([0.2 * N, 0.06 * N, 0.8 * N, 0.66 * N], fill=255), rrect(d, N, 0.36, 0.56, 0.64, 0.78, 0.04)))
        red_m = E(lambda d, N: (rrect(d, N, 0.36, 0.8, 0.64, 0.86, 0.02), rrect(d, N, 0.39, 0.88, 0.61, 0.94, 0.02)))
        det.append((E(lambda d, N: stroke(d, N, [(0.42, 0.56), (0.42, 0.42), (0.5, 0.34), (0.58, 0.42), (0.58, 0.56)], 0.05)), RED))
    return red_m, glass_m, det, tint


_ICON = {}


def icon(kind, S, glow=True):
    """Premultiplied RGBA sprite (S+pad) of the glass icon."""
    k = (kind, int(S), glow)
    if k in _ICON:
        return _ICON[k]
    S = int(S)
    red_m, glass_m, det, tint = compose(kind, S)
    out = np.zeros((S, S, 4), np.float32)
    red = red_layer(red_m, S) if red_m.max() > 0 else np.zeros((S, S, 4), np.float32)
    over(out, red)
    if glass_m.max() > 0:
        g = glass_layer(glass_m, S, out, tint)
        over(out, g)
    for m, c in det:
        dl = layer(np.broadcast_to(c, (S, S, 3)).copy(), m)
        hi = np.clip(shift(m, -S * 0.006, -S * 0.006) - m, 0, 1) * 0.6
        over(out, layer(np.broadcast_to(WHITE, (S, S, 3)).copy(), hi))
        over(out, dl)
    pad = int(S * 0.25)
    big = np.zeros((S + 2 * pad, S + 2 * pad, 4), np.float32)
    if glow:
        a = blur(np.pad(np.maximum(red_m, glass_m * 0.5), pad), S * 0.06) * 0.35
        big[...] = layer(np.broadcast_to(RED, a.shape + (3,)).copy(), a)
        shadow = blur(np.pad(np.maximum(red_m, glass_m), pad), S * 0.03) * 0.18
        sh = layer(np.zeros(a.shape + (3,), np.float32), shift(shadow, 0, S * 0.03))
        over(big, sh)
    tmp = np.zeros_like(big)
    tmp[pad:pad + S, pad:pad + S] = out
    over(big, tmp)
    _ICON[k] = big
    return big


_PLAT = {}


def platform(W):
    """Black glossy disc seen from above at an angle, red light around its foot. Returns (back, front, cx, cy_top, hole_y)."""
    W = int(W)
    if W in _PLAT:
        return _PLAT[W]
    H = int(W * 0.62)
    rx, ry = W * 0.42, W * 0.135
    cx, ty = W / 2, H * 0.36            # top face centre
    side = W * 0.11
    ss = 3

    def el(cx_, cy_, rx_, ry_):
        def fn(d, N):
            k = N / W
            d.ellipse([(cx_ - rx_) * k, (cy_ - ry_) * k, (cx_ + rx_) * k, (cy_ + ry_) * k], fill=255)
        return fn

    def M(fn):
        N = W * ss
        im = Image.new('L', (N, int(H * ss)), 0)
        fn(ImageDraw.Draw(im), N)
        return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255.0
    top = M(el(cx, ty, rx, ry))
    bot = M(el(cx, ty + side, rx, ry))
    body = M(lambda d, N: d.rectangle([(cx - rx) * N / W, ty * N / W, (cx + rx) * N / W, (ty + side) * N / W], fill=255))
    body = np.maximum(np.maximum(body, bot), top)
    hole = M(el(cx, ty - ry * 0.05, rx * 0.64, ry * 0.62))
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    x = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
    # side: black with a red light band toward the foot, brightest in front
    sideband = np.clip(body - top, 0, 1)
    yy = (np.arange(H, dtype=np.float32)[:, None] - ty) / side
    glow_band = (np.clip((yy - 0.45) / 0.55, 0, 1) ** 1.6) * (1 - 0.6 * np.abs(x) ** 2) * sideband
    rgb = np.zeros((H, W, 3), np.float32) + C('#0C0C0F')
    rgb = rgb * (1 - glow_band[..., None]) + C('#FF1F33') * glow_band[..., None] * 0.95
    seg = np.zeros((H, W), np.float32)
    for sx in (-0.42, 0.0, 0.42):
        seg += np.exp(-((x - sx) / 0.008) ** 2) * sideband
    rgb *= (1 - 0.6 * np.clip(seg, 0, 1))[..., None]
    # top face: dark glossy gradient, light back rim
    tf = top
    y3 = (y * 2.2).clip(0, 1)[..., None]
    tgrad = C('#2B2B31') * (1 - y3) + C('#0A0A0C') * y3
    rgb = rgb * (1 - tf[..., None]) + tgrad * tf[..., None]
    rim = np.clip(top - erode(top, W * 0.006), 0, 1) * (y < (ty / H))
    rgb = rgb * (1 - 0.6 * rim[..., None]) + C('#6A6A72') * 0.6 * rim[..., None]
    # the hole
    hgrad = C('#050506')
    rgb = rgb * (1 - hole[..., None]) + hgrad * hole[..., None]
    hole_rim = np.clip(hole - erode(hole, W * 0.006), 0, 1) * (y > (ty / H))
    rgb = rgb * (1 - 0.5 * hole_rim[..., None]) + C('#FF2B3D') * 0.5 * hole_rim[..., None]
    a = body
    back = layer(rgb, a)
    # bloom under the disc
    gl = blur(M(el(cx, ty + side * 0.9, rx * 1.02, ry * 1.1)), W * 0.05) * 0.75
    bloom = layer(np.broadcast_to(C('#FF2236'), (H, W, 3)).copy(), gl)
    sh = layer(np.zeros((H, W, 3), np.float32), blur(M(el(cx, ty + side + ry * 0.4, rx * 0.95, ry * 0.8)), W * 0.04) * 0.35)
    base = np.zeros((H, W, 4), np.float32)
    over(base, sh)
    over(base, bloom)
    over(base, back)
    # front lip: the part of the top face in front of the hole, drawn over the icon's foot
    ex = np.minimum(np.arange(W, dtype=np.float32), np.arange(W, dtype=np.float32)[::-1]) / (0.1 * W)
    ey = np.minimum(np.arange(H, dtype=np.float32), np.arange(H, dtype=np.float32)[::-1]) / (0.1 * H)
    edge = np.clip(np.minimum(ex[None, :], ey[:, None]), 0, 1)
    base *= (edge * edge * (3 - 2 * edge))[..., None]       # the red bloom fades out before the sprite's border
    front_lip = np.clip(top - hole, 0, 1) * (y > (ty / H))
    front = layer(rgb, front_lip)
    _PLAT[W] = (base, front, cx, ty, ty - ry * 0.05)
    return _PLAT[W]
