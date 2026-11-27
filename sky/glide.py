"""Sky Motion Reel look with a NEW, very smooth card motion ("soft glide"):
every card rises ~40 px out of a soft focus blur while it scales 0.92 -> 1 on an ease-out-quint curve (0.9 s),
its shadow settles under it, a faint light sheen sweeps across it as it lands, then it floats very gently.
Children follow 0.12-0.18 s later. Exits: a slow lift + blur + fade (0.5 s). No bounce, no overshoot."""
import math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw
from . import kit as K
from .kit import (clamp, lerp, ease_io_sine, ease_out_cubic, ease_in_cubic, ease_io_cubic, fill, paste, soft_shadow, roi,
                    rrect_alpha, circle_alpha, ring_alpha, T, text_at, sicon, grad_rrect, chip_sprite, shift_sub,
                    NAVY, ELECTRIC, WHITE, MUTED, ICE, BORDER, SHADOW, RED, CORN, BLUE, SKY, NEON, DEEP, INK0, GOLD,
                    F_HEAD, F_MED, F_HERO, F_SERIF, Hero)


def out_quint(x):
    x = clamp(x); return 1 - (1 - x) ** 5


def sstep(a, b, x):
    x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x)


def glide(t, t0, t_out=None, dur=0.9, rise=44.0, sc0=0.92, blur0=14.0, out=0.5):
    """(alpha, dy, scale, blur, land) of the soft-glide entrance / exit, or None when hidden.
    land = 0..1 progress used for the shadow and the sheen."""
    if t < t0: return None
    x = clamp((t - t0) / dur)
    e = out_quint(x)
    a = sstep(0, 0.55, x)
    dy = (1 - e) * rise
    s = sc0 + (1 - sc0) * e
    bl = blur0 * (1 - e) ** 2
    if t_out is not None and t > t_out:
        q = ease_io_sine(clamp((t - t_out) / out))
        if q >= 1: return None
        a *= 1 - q; dy -= 22 * q; s *= 1 + 0.03 * q; bl += 10 * q
    if a <= 0.003: return None
    return a, dy, s, bl, x


def float_dy(t, seed=0.0, amp=3.0):
    return amp * math.sin(t * 2 * math.pi / 5.0 + seed)


# ---------------- sprite compositing ----------------
def blit(dst, rgb, al, cx, cy, s=1.0, a=1.0, blur=0.0, rot=0.0, shadow=0.0, sh_dy=14, sh_sig=18):
    """Paste an RGB (uint8) + alpha (float) sprite centred at (cx, cy): scale, rotation, soft blur (premultiplied),
    blue-tinted soft shadow."""
    if a <= 0.003: return
    h, w = al.shape
    D = int(math.ceil(math.hypot(w, h) * max(s, 1.0))) + 8 + int(blur * 3)
    x0, y0 = int(math.floor(cx - D / 2)), int(math.floor(cy - D / 2))
    M = cv2.getRotationMatrix2D((w / 2, h / 2), -rot, s)
    M[0, 2] += (cx - x0) - w / 2
    M[1, 2] += (cy - y0) - h / 2
    A = cv2.warpAffine(al, M, (D, D), flags=cv2.INTER_LINEAR, borderValue=0)
    C = cv2.warpAffine(rgb.astype(np.float32) * al[..., None], M, (D, D), flags=cv2.INTER_LINEAR, borderValue=0)
    if blur > 0.4:
        A = cv2.GaussianBlur(A, (0, 0), blur); C = cv2.GaussianBlur(C, (0, 0), blur)
    if shadow > 0:
        soft_shadow(dst, A, x0, y0, dy=sh_dy, sigma=sh_sig, k=shadow * a, color=SHADOW)
    r = roi(dst, x0, y0, D, D)
    if r is None: return
    ds, ls = r
    aa = (A[ls] * a)[..., None]
    d = dst[ds].astype(np.float32)
    d = d * (1 - aa) + C[ls] * a
    dst[ds] = np.clip(d + 0.5, 0, 255).astype(np.uint8)


def sheen(rgb, al, p, strength=0.22):
    """A diagonal soft light band sweeping across a sprite (p 0..1), clipped by its alpha."""
    if p <= 0 or p >= 1: return rgb
    h, w = al.shape
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xs + ys * 0.6) / (w + h * 0.6)
    c = lerp(-0.25, 1.25, p)
    band = np.exp(-((u - c) / 0.09) ** 2) * strength * math.sin(math.pi * p)
    out = rgb.astype(np.float32)
    out += (255 - out) * (band * al)[..., None]
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def card_sprite(w, h, r=None, color=WHITE, border=True):
    w, h = int(round(w)), int(round(h))
    if r is None: r = min(w, h) * 0.13
    al = rrect_alpha(0, 0, w + 4, h + 4, (w + 4) / 2, (h + 4) / 2, w, h, r)
    rgb = np.empty((h + 4, w + 4, 3), np.uint8); rgb[:] = color
    if border:
        er = cv2.erode(al, np.ones((3, 3), np.uint8))
        fill(rgb, np.clip(al - er, 0, 1), BORDER, 0, 0, 0.9)
    return rgb, al


def draw_el(dst, rgb, al, cx, cy, st, seed=0.0, t=0.0, shadow=0.22, do_sheen=True, rot=0.0, float_amp=3.0):
    """Draw a sprite with a glide state (from glide())."""
    if st is None: return
    a, dy, s, bl, land = st
    if do_sheen:
        rgb = sheen(rgb, al, clamp((land - 0.35) / 0.6))
    h = al.shape[0]
    blit(dst, rgb, al, cx, cy + dy + float_dy(t, seed, float_amp), s, a, bl, rot,
         shadow=shadow * sstep(0.2, 1, land), sh_dy=max(8, h * 0.06) * (0.5 + 0.5 * land), sh_sig=max(12, h * 0.08))


# ---------------- text ----------------
def parse_accent(text):
    """'a *b c* d' -> [(a, False), (b, True), (c, True), (d, False)]"""
    res, acc = [], False
    for tok in text.split(' '):
        if not tok: continue
        start = tok.startswith('*'); end = tok.endswith('*') and len(tok) > 1
        if start: acc = True
        res.append((tok.strip('*'), acc))
        if end: acc = False
    return res


def caption(dst, text, cx, cy, px, t, t_in, t_out=None, base=WHITE, accent=NAVY, shadow=0.0, stagger=0.09, path=F_HEAD):
    """Sky headline: words blur in and rise one after another (smooth), centred at (cx, cy)."""
    if t < t_in: return
    words = parse_accent(text)
    sp = px * 0.28
    items = [(w, a, T(w, px, path)) for w, a in words]
    total = sum(it[2].w for it in items) + sp * (len(items) - 1)
    x = cx - total / 2
    for k, (w, a, tt) in enumerate(items):
        st = glide(t, t_in + k * stagger, t_out, dur=0.7, rise=px * 0.55, sc0=1.0, blur0=px * 0.12, out=0.4)
        if st is not None:
            al, dy, s, bl, land = st
            img = tt.a
            yb = cy - (tt.top + tt.bot) / 2 + dy
            yi = math.floor(yb)
            img = shift_sub(np.pad(img, ((2, 2), (2, 2))), 0, yb - yi)
            if bl > 0.4: img = cv2.GaussianBlur(img, (0, 0), bl)
            if shadow > 0:
                soft_shadow(dst, img, int(round(x)) - 2, yi - 2, dy=max(2, px * 0.05), sigma=max(3, px * 0.08), k=shadow * al, color=SHADOW)
            fill(dst, img, accent if a else base, int(round(x)) - 2, yi - 2, al)
        x += tt.w + sp


def hero(dst, text, cx, cy, max_w, max_h, t, t_in, t_out=None, color=WHITE, style='rise', shadow=0.30, glow=None):
    """One hero word / number in Inter Display ExtraBold 800, smooth letter rise (or track)."""
    h = Hero.fit(text, max_w, max_h)
    h.draw(dst, cx, cy - h.ink_h / 2, t, t_in, t_out, style, color, shadow, glow, 'center')


def pill(text, px, bg=WHITE, fg=NAVY, icon_name=None, icon_col=ELECTRIC, c2=None):
    rgb, al = K.pill_sprite(text, int(px), bg, fg, icon_name, icon_col, F_HEAD, c2)
    return rgb.copy(), al


def sticker(dst, text, px, cx, cy, t, t_in, t_out=None, bg=WHITE, fg=NAVY, icon_name=None, icon_col=ELECTRIC, c2=None, rot=-4.0, seed=1.0):
    st = glide(t, t_in, t_out, dur=0.75, rise=px * 0.9, sc0=0.86, blur0=8, out=0.4)
    if st is None: return
    rgb, al = pill(text, px, bg, fg, icon_name, icon_col, c2)
    draw_el(dst, rgb, al, cx, cy, st, seed, t, shadow=0.20, rot=rot + 1.2 * math.sin(t * 1.3 + seed), float_amp=2.0)


# ---------------- illustrations ----------------
@functools.lru_cache(maxsize=16)
def thumb_sprite(w, h, seed, c1, c2):
    """A video thumbnail in a white border: sky gradient, a soft cloud, a white play button."""
    b = max(6, int(w * 0.03))
    W_, H_ = w + 2 * b, h + 2 * b
    rgb = np.empty((H_ + 4, W_ + 4, 3), np.uint8); rgb[:] = WHITE
    al = rrect_alpha(0, 0, W_ + 4, H_ + 4, (W_ + 4) / 2, (H_ + 4) / 2, W_, H_, W_ * 0.07)
    pic, _ = grad_rrect(w, h, 0, c1, c2, 0.25)
    pic = pic[2:2 + h, 2:2 + w].copy()
    crgb, cal = K.cloud_sprite(int(w * 0.6), int(w * 0.6 * 0.4), 300 + seed, 9, 1.4)
    x0, y0 = int(w * (0.05 + 0.3 * (seed % 2))), int(h * 0.08)
    r = roi(pic, x0, y0, cal.shape[1], cal.shape[0])
    if r:
        ds, ls = r
        sub = pic[ds].astype(np.float32)
        sub = sub * (1 - cal[ls][..., None] * 0.85) + crgb[ls] * cal[ls][..., None] * 0.85
        pic[ds] = np.clip(sub + 0.5, 0, 255).astype(np.uint8)
    R = h * 0.17
    cx, cy = w / 2, h * 0.55
    a = circle_alpha(0, 0, w, h, cx, cy, R)
    soft_shadow(pic, a, 0, 0, dy=R * 0.12, sigma=R * 0.25, k=0.25, color=DEEP)
    fill(pic, a, WHITE, 0, 0)
    tri = Image.new('L', (w * 3, h * 3), 0)
    ImageDraw.Draw(tri).polygon([((cx - R * 0.32) * 3, (cy - R * 0.42) * 3), ((cx - R * 0.32) * 3, (cy + R * 0.42) * 3), ((cx + R * 0.48) * 3, cy * 3)], fill=255)
    ta = cv2.resize(np.asarray(tri, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    fill(pic, ta, ELECTRIC, 0, 0)
    pa = rrect_alpha(0, 0, w, h, w / 2, h / 2, w, h, w * 0.05)
    sub = rgb[2 + b:2 + b + h, 2 + b:2 + b + w].astype(np.float32)
    sub += (pic.astype(np.float32) - sub) * pa[..., None]
    rgb[2 + b:2 + b + h, 2 + b:2 + b + w] = np.clip(sub + 0.5, 0, 255).astype(np.uint8)
    return rgb, al


@functools.lru_cache(maxsize=4)
def globe_alpha(R):
    """Line drawing of a globe (meridians + parallels) as an alpha sprite."""
    S = 2 * R + 8
    K_ = 3
    im = Image.new('L', (S * K_, S * K_), 0)
    d = ImageDraw.Draw(im)
    c = S * K_ / 2; rr = R * K_
    lw = max(2, int(R * 0.022 * K_))
    d.ellipse([c - rr, c - rr, c + rr, c + rr], outline=255, width=lw)
    for f in (0.35, 0.72):
        d.ellipse([c - rr * f, c - rr, c + rr * f, c + rr], outline=150, width=lw)
    d.line([(c, c - rr), (c, c + rr)], fill=150, width=lw)
    for yy in (-0.5, 0.0, 0.5):
        y = c + rr * yy; hw = rr * math.sqrt(1 - yy * yy)
        d.line([(c - hw, y), (c + hw, y)], fill=150, width=lw)
    a = cv2.resize(np.asarray(im, np.float32) / 255, (S, S), interpolation=cv2.INTER_AREA)
    return a


def progress(dst, x0, y, w, h, f, color=ELECTRIC, track=(226, 238, 252), a=1.0):
    al = rrect_alpha(int(x0) - 1, int(y - h / 2) - 1, int(w) + 3, int(h) + 3, x0 + w / 2, y, w, h, h / 2)
    fill(dst, al, track, int(x0) - 1, int(y - h / 2) - 1, a)
    if f > 0.002:
        fw = max(h, w * f)
        al2 = rrect_alpha(int(x0) - 1, int(y - h / 2) - 1, int(fw) + 3, int(h) + 3, x0 + fw / 2, y, fw, h, h / 2)
        fill(dst, al2, color, int(x0) - 1, int(y - h / 2) - 1, a)


def chip_on(dst, cx, cy, size, name, cols=(CORN, ELECTRIC), ic=WHITE, a=1.0):
    S = max(8, int(round(size)))
    rgb, al = chip_sprite(S, name, cols[0], cols[1], ic)
    x0, y0 = int(round(cx - rgb.shape[1] / 2)), int(round(cy - rgb.shape[0] / 2))
    paste(dst, rgb, al, x0, y0, a)
