"""Red Kinetic Talk 2: small drawing helpers (colours, easing, text sprites, rounded rectangles)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from . import draw as D
from .util import clamp, prog, ease_out_cubic, ease_in_cubic, hexrgb

FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'fonts') + os.sep
FP = {'b': FONTS + 'Inter-Bold.otf', 'sb': FONTS + 'Inter-SemiBold.otf', 'm': FONTS + 'Inter-Medium.otf',
      'xb': FONTS + 'Inter-ExtraBold.otf', 'mont': FONTS + 'Montserrat-ExtraBold.ttf'}


def C(h):
    return np.array(hexrgb(h), np.float32)


RED, RED_D, RED_SOFT = C('#E0182D'), C('#B80F22'), C('#FDE4E7')
INK, WHITE = C('#121216'), np.ones(3, np.float32)
GRAY, GRAY_L, LIGHT, TRACK, MAPC = C('#6C707D'), C('#A3A7B2'), C('#F3F4F7'), C('#E3E5EA'), C('#E9ECF1')


# ---------------------------------------------------------------- easing
def eoc(u):
    return ease_out_cubic(clamp(u))


def eic(u):
    return ease_in_cubic(clamp(u))


def eio(u):
    u = clamp(u)
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def eoq(u):
    return 1 - (1 - clamp(u)) ** 5


def back(u, k=1.6):
    u = clamp(u)
    v = u - 1
    return 1 + (k + 1) * v ** 3 + k * v ** 2


def lerp(a, b, u):
    return a + (b - a) * u


# ---------------------------------------------------------------- drawing basics
def over(dst, spr, x, y, op=1.0):
    """Premultiplied sprite over a frame (3 ch) or a sprite buffer (4 ch), with clipping."""
    if op <= 0.003:
        return
    H, W = dst.shape[:2]
    h, w = spr.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]
    if op < 0.999:
        s = s * op
    d = dst[y0:y1, x0:x1]
    d *= (1 - s[..., 3:4])
    d += s if dst.shape[2] == 4 else s[..., :3]


_FC, _TC = {}, {}


def font(key, size):
    k = (key, int(round(size)))
    if k not in _FC:
        _FC[k] = ImageFont.truetype(FP[key], max(4, int(round(size))))
    return _FC[k]


def tlen(text, key, size):
    return font(key, size).getlength(text)


def text_sprite(text, key, size, color):
    """(sprite, ox, oy, adv): the pen origin (left, baseline) sits at (ox, oy) inside the sprite."""
    k = (text, key, int(round(size)), tuple(np.round(color, 3)))
    if k in _TC:
        return _TC[k]
    f = font(key, size)
    asc, desc = f.getmetrics()
    pad = int(size * 0.25) + 2
    adv = f.getlength(text)
    im = Image.new('L', (max(1, int(adv) + 2 * pad), asc + desc + 2 * pad), 0)
    ImageDraw.Draw(im).text((pad, pad + asc), text, font=f, fill=255, anchor='ls')
    r = (D.to_sprite(np.asarray(im, np.float32) / 255.0, color), pad, pad + asc, adv)
    if len(_TC) > 4000:
        _TC.clear()
    _TC[k] = r
    return r


def put(dst, text, key, size, color, x, y, align='l', op=1.0):
    spr, ox, oy, adv = text_sprite(text, key, size, color)
    x -= adv / 2 if align == 'c' else adv if align == 'r' else 0
    over(dst, spr, x - ox, y - oy, op)
    return adv


def cap_h(key, size):
    b = font(key, size).getbbox('H')
    return b[3] - b[1]


_RR = {}


def rr(w, h, r, color, op=1.0):
    w, h = max(2, int(round(w))), max(2, int(round(h)))
    k = (w, h, int(r), tuple(np.round(color, 3)))
    if k not in _RR:
        if len(_RR) > 1500:
            _RR.clear()
        _RR[k] = D.to_sprite(D.rrect_alpha(w, h, max(1.0, min(r, w / 2, h / 2))), color)
    return _RR[k]
