"""Strokes, arcs, discs, rings and bezier paths."""
import math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw
from .base import *


def pop(t, t0, t_out=None, f=2.3, z=0.6):
    s = spring(t - t0, f=f, z=z) if t >= t0 else 0.0
    if t_out is not None and t > t_out:
        s *= 1 - ease_in_cubic((t - t_out) / 0.3)
    return max(0.0, s)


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
