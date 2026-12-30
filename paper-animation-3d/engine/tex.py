"""Procedural paper art: textures for the sets and the printed art of every element (all uint8, OpenCV + PIL)."""
import math, os, random, re, io, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from .common import *

def R(seed): return random.Random(seed)

def noise(w, h, scale, seed, octaves=4, persist=.5):
    """smooth value noise in [0, 1] (float32)"""
    rs = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        gw, gh = max(2, int(w / scale) + 2), max(2, int(h / scale) + 2)
        g = rs.random((gh, gw), dtype=np.float32)
        out += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * amp
        tot += amp; amp *= persist; scale /= 2
    out /= tot
    return np.clip((out - out.min()) / max(1e-6, out.max() - out.min()), 0, 1)

def tint(img, rgb, k):
    return np.clip(img.astype(np.float32) * (1 - k) + np.array(rgb, np.float32) * k, 0, 255).astype(np.uint8)

def paper(w, h, base=PAPER, seed=1, grain=1.0, stains=1.0, edge=.22):
    """aged paper: fibre grain, soft blotches, darker edges"""
    rs = np.random.default_rng(seed)
    n1 = noise(w, h, max(w, h) / 3, seed, 4); n2 = noise(w, h, 18, seed + 1, 3)
    fib = rs.standard_normal((h, w)).astype(np.float32)
    fib = cv2.GaussianBlur(fib, (0, 0), sigmaX=2.2, sigmaY=.5)  # fibres run one way
    lum = 1.0 - .10 * stains * (n1 - .5) * 2 - .04 * grain * (n2 - .5) * 2 + .035 * grain * fib
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.minimum(np.minimum(xx, w - 1 - xx) / w, np.minimum(yy, h - 1 - yy) / h)
    lum *= 1 - edge * np.clip(1 - d / .12, 0, 1) ** 2
    img = np.array(base, np.float32)[None, None, :] * lum[..., None]
    # a few coffee/age spots
    if stains > 0:
        r = R(seed)
        for _ in range(int(3 * stains)):
            cx, cy, rad = r.random() * w, r.random() * h, (.03 + r.random() * .08) * max(w, h)
            m = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (rad * rad)))[..., None]
            img = img * (1 - .10 * m) + np.array((150, 110, 60), np.float32) * (.10 * m)
    return np.clip(img, 0, 255).astype(np.uint8)

# ---------------- print: pseudo text that looks like print but cannot be read ----------------
SYL = ['ka', 'ma', 'ra', 'ta', 'la', 'na', 'sa', 'da', 'ba', 'ga', 'ha', 'wa', 'ya', 'ki', 'mi', 'ri', 'ti', 'li', 'ni', 'si', 'du', 'mu', 'ru', 'tu', 'lo', 'no', 'so', 'do', 'be', 'ge', 'he', 'we', 'ye', 'an', 'en', 'ar', 'er', 'al', 'el', 'is', 'us', 'or', 'ox', 'qu', 'th', 'ch', 'sh']
def gib(r, n):
    return ' '.join(''.join(r.choice(SYL) for _ in range(r.randint(1, 4))) for _ in range(n))

_FC = {}
def F(name, size):
    k = (name, int(size))
    if k not in _FC:
        f = ImageFont.truetype(font_path(name), int(size))
        if name in ('oswald', 'playfair'):
            try: f.set_variation_by_axes([700])
            except Exception: pass
        _FC[k] = f
    return _FC[k]

def halftone(gray, cell=6, angle=45, ink=(30, 26, 22), paper_rgb=None, soft=.9):
    """gray uint8 (0 dark … 255 light) → dot screen; returns (alpha of ink 0..255)"""
    h, w = gray.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(angle); u = (xx * math.cos(a) + yy * math.sin(a)) / cell; v = (-xx * math.sin(a) + yy * math.cos(a)) / cell
    du = u - np.floor(u) - .5; dv = v - np.floor(v) - .5
    dist = np.sqrt(du * du + dv * dv) * 1.414  # 0 centre … 1 corner
    darkness = 1 - gray.astype(np.float32) / 255
    rad = np.sqrt(np.clip(darkness, 0, 1))
    edge = (rad - dist) * cell / max(.5, soft)
    return (np.clip(edge + .5, 0, 1) * 255).astype(np.uint8)

def newspaper(w, h, seed=1, base=NEWS, cols=None, photos=True, head=True, ink=(46, 40, 34)):
    """a page of an old newspaper (unreadable print), RGB"""
    r = R(seed)
    img = Image.fromarray(paper(w, h, base, seed, grain=.8, stains=.8, edge=.15))
    d = ImageDraw.Draw(img)
    s = w / 1600
    m = int(40 * s); y = m
    if head:
        fs = int(110 * s); txt = gib(r, 2).upper()[:14]
        d.text((w / 2, y), txt, font=F('serif', fs), fill=ink, anchor='mt'); y += int(fs * 1.15)
        d.line((m, y, w - m, y), fill=ink, width=max(2, int(5 * s))); y += int(8 * s)
        d.text((m, y), gib(r, 4).upper(), font=F('serif-r', int(18 * s)), fill=ink); y += int(30 * s)
        d.line((m, y, w - m, y), fill=ink, width=max(1, int(2 * s))); y += int(16 * s)
    cols = cols or r.choice([4, 5, 6]); cw = (w - 2 * m) / cols
    body = F('serif-r', max(8, int(15 * s))); lh = int(19 * s) or 9
    for c in range(cols):
        x0 = int(m + c * cw + 8 * s); x1 = int(m + (c + 1) * cw - 8 * s); yy = y
        if c: d.line((x0 - int(8 * s), y, x0 - int(8 * s), h - m), fill=ink, width=max(1, int(1.2 * s)))
        while yy < h - m - lh:
            k = r.random()
            if k < .07 and yy < h - m - 160 * s:      # headline block
                hs = int(r.choice([34, 42, 52]) * s); t = gib(r, r.randint(1, 3)).upper()
                wd = d.textlength(t, font=F('serif', hs))
                if wd > x1 - x0: hs = int(hs * (x1 - x0) / wd)
                d.text((x0, yy), t, font=F('serif', max(8, hs)), fill=ink); yy += int(hs * 1.3)
            elif k < .12 and photos and yy < h - m - 260 * s:   # halftone photo
                ph = int(r.uniform(150, 260) * s); pw = x1 - x0
                g = fake_photo(pw, ph, r.randint(0, 99999))
                dots = halftone(g, cell=max(3, int(5 * s)))
                tile = np.array(img.crop((x0, yy, x0 + pw, yy + ph))).astype(np.float32)
                al = dots.astype(np.float32)[..., None] / 255
                tile = tile * (1 - al * .85) + np.array(ink, np.float32) * al * .85
                img.paste(Image.fromarray(tile.astype(np.uint8)), (x0, yy))
                d = ImageDraw.Draw(img); yy += ph + int(10 * s)
                d.text((x0, yy), gib(r, 5), font=F('serif-r', max(7, int(12 * s))), fill=ink); yy += int(22 * s)
            else:
                t = gib(r, 14); line = ''
                for wd in t.split():
                    if d.textlength(line + ' ' + wd, font=body) > x1 - x0: break
                    line = (line + ' ' + wd).strip()
                d.text((x0, yy), line, font=body, fill=ink); yy += lh
                if r.random() < .08: yy += lh // 2
    a = np.array(img).astype(np.float32)
    # print unevenness and age
    n = noise(w, h, 90 * s + 1, seed + 7, 3)[..., None]
    a = a * (1 - .06 * n) + 8 * (n - .5)
    return np.clip(a, 0, 255).astype(np.uint8)

def torn_alpha(w, h, seed=1, jag=None, sides='tblr'):
    """an alpha mask with torn edges (255 inside)"""
    r = np.random.default_rng(seed); jag = jag or max(3, int(min(w, h) * .05))
    m = np.zeros((h, w), np.uint8)
    def edge(n):
        v = np.cumsum(r.standard_normal(n)); v = cv2.GaussianBlur(v.reshape(1, -1).astype(np.float32), (0, 0), 2).ravel()
        v += r.standard_normal(n) * .6
        v = (v - v.min()) / max(1e-6, v.max() - v.min()); return v
    top = edge(w) * jag if 't' in sides else np.zeros(w); bot = edge(w) * jag if 'b' in sides else np.zeros(w)
    lef = edge(h) * jag if 'l' in sides else np.zeros(h); rig = edge(h) * jag if 'r' in sides else np.zeros(h)
    pts = [(x, top[x]) for x in range(0, w, 2)] + [(w - 1 - rig[y], y) for y in range(0, h, 2)] + [(x, h - 1 - bot[x]) for x in range(w - 1, -1, -2)] + [(lef[y], y) for y in range(h - 1, -1, -2)]
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255, lineType=cv2.LINE_AA)
    return m

def rgba(rgb, a):
    return np.dstack([rgb, a]).astype(np.uint8)

def white_border(rgba_img, px, color=(240, 234, 220)):
    """a thin off-white cut edge around an RGBA cutout (the scissors line)"""
    a = rgba_img[..., 3]; pad = px + 4
    img = cv2.copyMakeBorder(rgba_img, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    a = img[..., 3]
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1, 2 * px + 1))
    big = cv2.dilate((a > 40).astype(np.uint8) * 255, k)
    big = cv2.GaussianBlur(big, (0, 0), .8)
    base = np.zeros_like(img); base[..., :3] = color; base[..., 3] = big
    fa = img[..., 3:4].astype(np.float32) / 255
    out = base.astype(np.float32); out[..., :3] = img[..., :3] * fa + base[..., :3] * (1 - fa)
    out[..., 3] = np.maximum(big, img[..., 3])
    return out.astype(np.uint8)

def crop_alpha(img, pad=2):
    ys, xs = np.where(img[..., 3] > 8)
    if not len(xs): return img
    x0, x1, y0, y1 = max(0, xs.min() - pad), min(img.shape[1], xs.max() + pad + 1), max(0, ys.min() - pad), min(img.shape[0], ys.max() + pad + 1)
    return img[y0:y1, x0:x1]

def distress(img, seed, k=.25):
    """worn print: speckles where the ink did not take"""
    h, w = img.shape[:2]
    n = noise(w, h, 6, seed, 2); n2 = noise(w, h, 40, seed + 3, 3)
    hole = ((n * .7 + n2 * .3) > 1 - k * .5).astype(np.float32)
    return hole

# ---------------- labels, tags, headlines, stamps ----------------
STYLES = {'cream': (CREAM, INK), 'red': ((176, 58, 34), (246, 238, 222)), 'black': ((30, 27, 24), (243, 234, 214)), 'newsprint': (NEWS, INK)}
def label_art(text, style='cream', font='oswald', hpx=150, seed=1, torn=True, pad=.42):
    bg, fg = STYLES.get(style, STYLES['cream'])
    f = F(font, int(hpx * .62)); r = R(seed)
    tmp = ImageDraw.Draw(Image.new('L', (8, 8))); tw = tmp.textlength(text, font=f)
    W = int(tw + hpx * pad * 2); H = int(hpx)
    card = paper(W, H, bg, seed, grain=.7, stains=.4, edge=.08)
    if style == 'newsprint':
        card = newspaper(W, H, seed, head=False, photos=False); card = tint(card, NEWS, .35)
    im = Image.fromarray(card); d = ImageDraw.Draw(im)
    d.text((W / 2, H / 2 + hpx * .02), text, font=f, fill=fg, anchor='mm')
    a = np.array(im)
    hole = distress(a, seed + 5, .25)[..., None]
    a = (a.astype(np.float32) * (1 - .12 * hole) + np.array(bg, np.float32) * .12 * hole).astype(np.uint8)
    al = torn_alpha(W, H, seed, jag=max(3, int(H * .07))) if torn else np.full((H, W), 255, np.uint8)
    out = rgba(a, al)
    if torn and style != 'black':   # the white fibres of a torn edge
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)); inner = cv2.erode(al, k, iterations=2)
        rim = ((al > 0) & (inner < 128))[..., None]
        out[..., :3] = np.where(rim, np.clip(out[..., :3].astype(np.int16) + 26, 0, 255), out[..., :3]).astype(np.uint8)
    return out

def headline_art(text, style='newsprint', font='serif', wpx=900, seed=1):
    bg, fg = STYLES.get(style, STYLES['newsprint'])
    fs = 200; f = F(font, fs); tmp = ImageDraw.Draw(Image.new('L', (8, 8)))
    tw = tmp.textlength(text, font=f); s = wpx * .86 / tw; fs = max(20, int(fs * s)); f = F(font, fs)
    W = int(wpx); H = int(fs * 1.55)
    base = newspaper(W, H, seed, head=False, photos=False, cols=3) if style == 'newsprint' else paper(W, H, bg, seed, grain=.7, stains=.4, edge=.06)
    if style == 'newsprint': base = tint(base, (232, 222, 198), .55)
    im = Image.fromarray(base); d = ImageDraw.Draw(im)
    d.line((W * .04, H * .1, W * .96, H * .1), fill=fg, width=max(2, H // 40)); d.line((W * .04, H * .9, W * .96, H * .9), fill=fg, width=max(2, H // 40))
    d.text((W / 2, H / 2), text, font=f, fill=fg, anchor='mm')
    a = np.array(im); hole = distress(a, seed + 2, .2)[..., None]
    a = (a.astype(np.float32) * (1 - .15 * hole) + np.array(bg, np.float32) * .15 * hole).astype(np.uint8)
    return rgba(a, torn_alpha(W, H, seed, jag=max(4, int(H * .06))))

def stamp_art(text, wpx=500, seed=1, color=(170, 40, 28)):
    fs = 200; f = F('anton', fs); tmp = ImageDraw.Draw(Image.new('L', (8, 8)))
    tw = tmp.textlength(text, font=f); s = wpx * .78 / tw; fs = max(16, int(fs * s)); f = F('anton', fs)
    W = int(wpx); H = int(fs * 1.6)
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); lw = max(3, H // 14)
    d.rounded_rectangle((lw, lw, W - lw, H - lw), radius=H // 8, outline=255, width=lw)
    d.text((W / 2, H / 2), text, font=f, fill=255, anchor='mm')
    a = np.array(m).astype(np.float32) / 255
    hole = distress(np.zeros((H, W, 3), np.uint8), seed, .55)
    a = a * (1 - .75 * hole) * (0.75 + .25 * noise(W, H, 30, seed + 1, 2))
    rgb = np.zeros((H, W, 3), np.uint8); rgb[:] = color
    return rgba(rgb, (np.clip(a, 0, 1) * 235).astype(np.uint8))

# ---------------- people: archival-style paper cutouts (never a real face) ----------------
def _figure_mask(kind, H, face='right', seed=1):
    """grayscale figure drawn as a paper doll: returns L (shading) and alpha"""
    W = int(H * .62); im = Image.new('L', (W, H), 0); sh = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im); s = H / 1000; cx = W / 2
    def P(pts): return [(cx + x * s, y * s) for x, y in pts]
    k = kind
    if k == 'child': s *= .8; d = ImageDraw.Draw(im)
    hx, hy, hr = 0, 120, 62
    if k == 'woman':
        d.polygon(P([(-70, 95), (-62, 40), (-30, 8), (30, 8), (62, 40), (72, 110), (110, 290), (60, 300), (-60, 300), (-110, 290)]), fill=255)  # headscarf
        d.polygon(P([(-118, 280), (118, 280), (150, 960), (-150, 960)]), fill=255)   # long dress
        d.ellipse([cx - 44 * s, 70 * s, cx + 44 * s, 175 * s], fill=255)
        d.polygon(P([(-140, 330), (-185, 640), (-150, 650), (-110, 360)]), fill=255); d.polygon(P([(140, 330), (185, 640), (150, 650), (110, 360)]), fill=255)
        d.polygon(P([(-80, 960), (-10, 960), (-14, 990), (-86, 990)]), fill=255); d.polygon(P([(10, 960), (80, 960), (86, 990), (14, 990)]), fill=255)
    else:
        top = 0
        if k == 'soldier': d.chord([cx - 78 * s, 30 * s, cx + 78 * s, 170 * s], 180, 360, fill=255); d.rectangle([cx - 82 * s, 96 * s, cx + 82 * s, 108 * s], fill=255)
        elif k == 'worker': d.chord([cx - 70 * s, 50 * s, cx + 70 * s, 150 * s], 180, 360, fill=255); d.polygon(P([(10, 100), (120, 100), (110, 118), (10, 118)]), fill=255)
        elif k in ('man', 'elder'): d.polygon(P([(-58, 72), (58, 72), (50, 20), (-50, 20)]), fill=255); d.ellipse([cx - 95 * s, 64 * s, cx + 95 * s, 84 * s], fill=255)  # hat
        d.ellipse([cx - hr * s, (hy - hr) * s, cx + hr * s, (hy + hr) * s], fill=255)                    # head
        d.polygon(P([(-28, 170), (28, 170), (32, 215), (-32, 215)]), fill=255)                           # neck
        sw = 150 if k != 'child' else 120
        d.polygon(P([(-sw, 230), (sw, 230), (sw - 12, 560), (-sw + 12, 560)]), fill=255)              # torso / jacket
        d.ellipse([cx - sw * s, 205 * s, cx + sw * s, 290 * s], fill=255)                                 # shoulders
        d.polygon(P([(-sw - 2, 250), (-sw - 50, 560), (-sw - 14, 575), (-sw + 30, 300)]), fill=255)     # arms
        d.polygon(P([(sw + 2, 250), (sw + 50, 560), (sw + 14, 575), (sw - 30, 300)]), fill=255)
        d.polygon(P([(-sw + 14, 540), (-8, 540), (-14, 960), (-96, 960)]), fill=255)                     # legs
        d.polygon(P([(8, 540), (sw - 14, 540), (96, 960), (14, 960)]), fill=255)
        d.polygon(P([(-104, 950), (-6, 950), (-4, 992), (-124, 992)]), fill=255)                         # shoes
        d.polygon(P([(6, 950), (104, 950), (124, 992), (4, 992)]), fill=255)
        if k == 'elder':
            d.line([cx + 190 * s, 520 * s, cx + 215 * s, 995 * s], fill=255, width=int(14 * s) + 1); d.ellipse([cx - 40 * s, 150 * s, cx + 40 * s, 235 * s], fill=255)  # cane, beard
        if k == 'worker':
            d.line([cx - 200 * s, 300 * s, cx - 150 * s, 980 * s], fill=255, width=int(16 * s) + 1); d.polygon(P([(-185, 930), (-120, 925), (-130, 1000), (-190, 1000)]), fill=255)
    a = np.array(im)
    # shading: light from the upper left, darker jacket, lighter face / shirt
    sd = ImageDraw.Draw(sh)
    sd.rectangle([0, 0, W, H], fill=150)
    if k == 'woman': sd.polygon(P([(-118, 280), (118, 280), (150, 960), (-150, 960)]), fill=95); sd.ellipse([cx - 44 * s, 70 * s, cx + 44 * s, 175 * s], fill=200)
    else:
        sd.ellipse([cx - hr * s, (hy - hr) * s, cx + hr * s, (hy + hr) * s], fill=205)
        sd.polygon(P([(-150, 230), (150, 230), (138, 560), (-138, 560)]), fill=70 if k in ('man', 'elder') else 110)
        if k in ('man', 'elder'): sd.polygon(P([(-32, 215), (32, 215), (0, 380)]), fill=215); sd.polygon(P([(-8, 225), (8, 225), (12, 360), (0, 380), (-12, 360)]), fill=40)
        sd.polygon(P([(-136, 540), (136, 540), (96, 960), (-96, 960)]), fill=60)
    g = np.array(sh).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = g * (1.12 - .35 * xx / W) * (1.05 - .15 * yy / H)
    g = cv2.GaussianBlur(np.clip(g, 0, 255), (0, 0), 6 * s + .1)
    if face == 'left': a = a[:, ::-1]; g = g[:, ::-1]
    return np.clip(g, 0, 255).astype(np.uint8), a

def archival(gray, seed=1, cell=None, sepia=True):
    """a gray picture → printed archival look (halftone dots, grain, sepia tint) → RGB"""
    h, w = gray.shape; cell = cell or max(3, int(min(w, h) / 140))
    g = cv2.normalize(gray, None, 15, 240, cv2.NORM_MINMAX)
    dots = halftone(g, cell=cell, angle=45).astype(np.float32) / 255
    paper_rgb = np.array((232, 222, 200) if sepia else (236, 236, 232), np.float32); ink = np.array((48, 38, 30) if sepia else (28, 28, 28), np.float32)
    base = paper(w, h, tuple(int(x) for x in paper_rgb), seed, grain=.6, stains=.5, edge=.05).astype(np.float32)
    tone = (g.astype(np.float32) / 255)[..., None]
    out = base * (.55 + .45 * tone) * (1 - dots[..., None] * .75) + ink * dots[..., None] * .75 * (1 - .45 * tone)
    return np.clip(out, 0, 255).astype(np.uint8)

def figure_art(kind='man', hpx=900, face='right', seed=1, img=None):
    if img:
        return image_cutout(img, hpx, 'newsprint', seed)
    if kind == 'crowd':
        r = R(seed); W = int(hpx * 1.6); canvas = np.zeros((hpx, W, 4), np.uint8)
        kinds = ['man', 'woman', 'elder', 'man', 'woman', 'child', 'worker']; r.shuffle(kinds)
        for i in range(7):
            row = 0 if i < 3 else 1; hh = int(hpx * (.78 if row == 0 else .95)); g, a = _figure_mask(kinds[i], hh, r.choice(['left', 'right']), seed + i)
            fig = rgba(archival(g, seed + i), a)
            x = int((i if row == 0 else i - 3) * W / (3.6 if row == 0 else 4.4) + (W * .12 if row == 0 else 0) + r.randint(-20, 20)); y = hpx - hh
            fw = fig.shape[1]; x = max(0, min(W - fw, x))
            al = fig[..., 3:4].astype(np.float32) / 255
            canvas[y:y + hh, x:x + fw, :3] = (fig[..., :3] * al + canvas[y:y + hh, x:x + fw, :3] * (1 - al)).astype(np.uint8)
            canvas[y:y + hh, x:x + fw, 3] = np.maximum(canvas[y:y + hh, x:x + fw, 3], fig[..., 3])
        return crop_alpha(white_border(canvas, max(4, hpx // 90)))
    g, a = _figure_mask(kind, hpx, face, seed)
    return crop_alpha(white_border(rgba(archival(g, seed), a), max(4, hpx // 90)))

# ---------------- any object: an SVG Claude draws, or a picture ----------------
def svg_rgba(svg, hpx):
    import cairosvg
    m = re.search(r'viewBox\s*=\s*"([\d.\-\s,]+)"', svg)
    if m:
        vb = [float(x) for x in re.split(r'[\s,]+', m.group(1).strip())]; vw, vh = vb[2], vb[3]
    else:
        mw, mh = re.search(r'width\s*=\s*"([\d.]+)', svg), re.search(r'height\s*=\s*"([\d.]+)', svg)
        vw, vh = (float(mw.group(1)) if mw else 400), (float(mh.group(1)) if mh else 400)
    sc = hpx / max(1, vh)
    png = cairosvg.svg2png(bytestring=svg.encode('utf-8'), output_width=int(vw * sc), output_height=int(vh * sc))
    return np.array(Image.open(io.BytesIO(png)).convert('RGBA'))

TONES = {'newsprint': None, 'sepia': None, 'cream': CREAM, 'red': (168, 56, 31), 'charcoal': (40, 36, 33)}
def toned(rgba_img, tone, seed):
    rgb, a = rgba_img[..., :3], rgba_img[..., 3]
    if tone == 'color':
        base = rgb.astype(np.float32); h, w = a.shape
        grain = paper(w, h, (255, 255, 255), seed, grain=.9, stains=.3, edge=0).astype(np.float32) / 255
        dots = halftone(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), cell=max(3, min(w, h) // 160)).astype(np.float32)[..., None] / 255
        out = base * (.86 + .14 * grain) * (1 - .18 * dots)
        return rgba(np.clip(out, 0, 255).astype(np.uint8), a)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    if tone in ('newsprint', 'sepia', None):
        return rgba(archival(gray, seed, sepia=(tone != 'newsprint')), a)
    col = np.array(TONES.get(tone, CREAM), np.float32); h, w = a.shape
    shade = (gray.astype(np.float32) / 255)[..., None]
    base = paper(w, h, tuple(int(x) for x in col), seed, grain=.8, stains=.4, edge=0).astype(np.float32)
    dots = halftone(gray, cell=max(3, min(w, h) // 160)).astype(np.float32)[..., None] / 255
    out = base * (.62 + .38 * shade) * (1 - .35 * dots)
    return rgba(np.clip(out, 0, 255).astype(np.uint8), a)

def image_cutout(path, hpx, tone='newsprint', seed=1, border=True):
    im = Image.open(path).convert('RGBA'); w, h = im.size; s = hpx / h
    im = im.resize((max(1, int(w * s)), int(hpx)), Image.LANCZOS); a = np.array(im)
    if a[..., 3].min() > 250:   # a photo without transparency: keep it as a rectangle print
        a[..., 3] = 255
    out = toned(a, tone, seed)
    return crop_alpha(white_border(out, max(4, hpx // 90))) if border else out

def cutout_art(svg=None, img=None, hpx=700, tone='newsprint', seed=1):
    if img: return image_cutout(img, hpx, tone, seed)
    a = svg_rgba(svg, hpx)
    if a[..., 3].max() == 0: raise ValueError('the SVG draws nothing')
    return crop_alpha(white_border(toned(a, tone, seed), max(4, hpx // 100)))

def photo_art(svg=None, img=None, hpx=700, seed=1, caption=None):
    inner = svg_rgba(svg, int(hpx * .82)) if svg else np.array(Image.open(img).convert('RGBA').resize((int(Image.open(img).size[0] * hpx * .82 / Image.open(img).size[1]), int(hpx * .82)), Image.LANCZOS))
    inner[..., 3] = 255
    pic = archival(cv2.cvtColor(inner[..., :3], cv2.COLOR_RGB2GRAY), seed)
    ph, pw = pic.shape[:2]; b = int(hpx * .05); capH = int(hpx * .1) if caption else 0
    W, H = pw + 2 * b, ph + 2 * b + capH
    card = paper(W, H, (238, 232, 216), seed, grain=.6, stains=.5, edge=.08)
    card[b:b + ph, b:b + pw] = pic
    im = Image.fromarray(card)
    if caption: ImageDraw.Draw(im).text((W / 2, b + ph + capH * .55), caption.upper(), font=F('type', int(capH * .5)), fill=INK, anchor='mm')
    return rgba(np.array(im), np.full((H, W), 255, np.uint8))

# ---------------- maps ----------------
_W = None
def world():
    global _W
    if _W is None: _W = jload(os.path.join(ASSETS, 'world.json'))
    return _W

def region_of(region):
    if isinstance(region, (list, tuple)) and len(region) == 4 and all(isinstance(x, (int, float)) for x in region):
        return [float(x) for x in region]
    names = [region] if isinstance(region, str) else list(region or [])
    xs, ys = [], []
    for c in world():
        if any(norm(n) in (norm(c['n']), norm(c['a3'] or '')) for n in names):
            for poly in c['p']:
                for x, y in poly[0]: xs.append(x); ys.append(y)
    if not xs: return [-170, -58, 180, 80]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); px, py = (x1 - x0) * .35 + 3, (y1 - y0) * .35 + 3
    return [x0 - px, y0 - py, x1 + px, y1 + py]

def map_art(region=None, highlight=(), pins=(), wpx=1400, seed=1, aspect=None):
    lon0, lat0, lon1, lat1 = region_of(region) if region else [-170, -58, 180, 80]
    mid = math.cos(math.radians((lat0 + lat1) / 2))
    span_x, span_y = (lon1 - lon0) * mid, (lat1 - lat0)
    asp = aspect or max(.5, min(2.2, span_x / max(1e-3, span_y)))
    # widen the region to the card's aspect
    if span_x / span_y < asp: d = (asp * span_y / mid - (lon1 - lon0)) / 2; lon0 -= d; lon1 += d
    else: d = ((lon1 - lon0) * mid / asp - span_y) / 2; lat0 -= d; lat1 += d
    W = int(wpx); H = int(wpx / asp)
    def P(lon, lat): return ((lon - lon0) / (lon1 - lon0) * W, (lat1 - lat) / (lat1 - lat0) * H)
    sea = paper(W, H, (176, 182, 172), seed, grain=.8, stains=.9, edge=.18)
    im = Image.fromarray(sea); d = ImageDraw.Draw(im)
    for yy in range(0, H, max(4, H // 160)):   # engraved sea lines
        d.line((0, yy, W, yy), fill=(150, 160, 152), width=1)
    land = Image.new('L', (W, H), 0); dl = ImageDraw.Draw(land); hl = Image.new('L', (W, H), 0); dh = ImageDraw.Draw(hl)
    hset = {norm(x) for x in (highlight or [])}
    for c in world():
        on = norm(c['n']) in hset or norm(c['a3'] or '') in hset
        for poly in c['p']:
            ring = [P(x, y) for x, y in poly[0]]
            if len(ring) > 2:
                dl.polygon(ring, fill=255)
                if on: dh.polygon(ring, fill=255)
    land_rgb = paper(W, H, (222, 204, 164), seed + 3, grain=.7, stains=.8, edge=0)
    L = np.array(land).astype(np.float32)[..., None] / 255
    arr = np.array(im).astype(np.float32) * (1 - L) + land_rgb.astype(np.float32) * L
    Hm = cv2.GaussianBlur(np.array(hl), (0, 0), 1.2).astype(np.float32)[..., None] / 255
    arr = arr * (1 - .62 * Hm) + np.array(RED, np.float32) * .62 * Hm
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for c in world():   # borders and coasts in brown ink
        for poly in c['p']:
            ring = [P(x, y) for x, y in poly[0]]
            if len(ring) > 2: d.line(ring + [ring[0]], fill=(96, 72, 46), width=max(1, W // 900))
    step = 10 if (lon1 - lon0) > 60 else 5 if (lon1 - lon0) > 20 else 2
    for lo in range(int(math.floor(lon0 / step) * step), int(lon1) + 1, step):
        x, _ = P(lo, 0); d.line((x, 0, x, H), fill=(120, 100, 76), width=1)
    for la in range(int(math.floor(lat0 / step) * step), int(lat1) + 1, step):
        _, y = P(0, la); d.line((0, y, W, y), fill=(120, 100, 76), width=1)
    pin_uv = []
    for p in pins or []:
        x, y = P(float(p.get('lon', 0)), float(p.get('lat', 0))); r = max(6, W // 90)
        d.ellipse((x - r, y - r, x + r, y + r), fill=RED, outline=(80, 20, 10), width=2)
        if p.get('name'):
            fs = max(14, W // 34); t = str(p['name']).upper(); tw = d.textlength(t, font=F('oswald', fs))
            tx = x + r * 1.6 if x + r * 1.6 + tw < W else x - r * 1.6 - tw
            d.rectangle((tx - 6, y - fs * .7, tx + tw + 6, y + fs * .7), fill=(240, 232, 214)); d.text((tx, y), t, font=F('oswald', fs), fill=INK, anchor='lm')
        pin_uv.append((x / W, y / H))
    arr = np.array(im)
    out = rgba(arr, torn_alpha(W, H, seed, jag=max(4, int(min(W, H) * .02))))
    return out, (lon0, lat0, lon1, lat1)

def lonlat_uv(bbox, lon, lat):
    lon0, lat0, lon1, lat1 = bbox
    return ((lon - lon0) / (lon1 - lon0), (lat1 - lat) / (lat1 - lat0))

# ---------------- foreground strips ----------------
def strip_art(wpx=600, hpx=1600, seed=1):
    n = newspaper(wpx, hpx, seed, head=False)
    return rgba(n, torn_alpha(wpx, hpx, seed, jag=max(8, wpx // 14)))

# ---------------- the sets: textures for the ground and the wall ----------------
def collage(w, h, seed, n=7, tone=NEWS):
    """overlapping newspaper pages, slightly turned, torn edges"""
    r = R(seed)
    base = paper(w, h, (120, 102, 80), seed, grain=.5, stains=.3, edge=.0)   # what shows between the sheets (dark desk)
    canvas = base.astype(np.float32)
    for i in range(n):
        pw = int(w * r.uniform(.38, .62)); ph = int(pw * r.uniform(1.15, 1.45))
        pg = newspaper(pw, ph, seed * 31 + i, base=tone)
        al = torn_alpha(pw, ph, seed + i * 7, jag=max(6, pw // 60))
        ang = r.uniform(-9, 9); M = cv2.getRotationMatrix2D((pw / 2, ph / 2), ang, 1.0)
        cx, cy = r.uniform(.12, .88) * w, r.uniform(.12, .88) * h
        if i < 4: cx, cy = (i % 2 + .5) * w / 2 + r.uniform(-.08, .08) * w, (i // 2 + .5) * h / 2 + r.uniform(-.08, .08) * h
        M[0, 2] += cx - pw / 2; M[1, 2] += cy - ph / 2
        pgw = cv2.warpAffine(pg, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        alw = cv2.warpAffine(al, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32)[..., None] / 255
        sh = cv2.GaussianBlur(alw[..., 0], (0, 0), max(2, w / 300))[..., None]   # soft shadow under each sheet
        canvas = canvas * (1 - .35 * sh) * (1 - alw) + pgw.astype(np.float32) * alw
    return np.clip(canvas, 0, 255).astype(np.uint8)

def blueprint(w, h, seed):
    base = paper(w, h, (34, 58, 92), seed, grain=.6, stains=.5, edge=.2)
    im = Image.fromarray(base); d = ImageDraw.Draw(im); r = R(seed)
    g = max(16, w // 64)
    for x in range(0, w, g): d.line((x, 0, x, h), fill=(70, 98, 136), width=1)
    for y in range(0, h, g): d.line((0, y, w, y), fill=(70, 98, 136), width=1)
    for _ in range(18):
        x, y, s = r.uniform(0, w), r.uniform(0, h), r.uniform(.05, .2) * w
        k = r.random()
        if k < .4: d.rectangle((x, y, x + s, y + s * r.uniform(.4, 1)), outline=(214, 226, 240), width=max(1, w // 700))
        elif k < .7: d.ellipse((x, y, x + s, y + s), outline=(214, 226, 240), width=max(1, w // 700))
        else: d.line((x, y, x + s, y + r.uniform(-s, s)), fill=(214, 226, 240), width=max(1, w // 700))
        d.text((x, y - 18), gib(r, 2).upper(), font=F('courier', max(10, w // 90)), fill=(200, 214, 232))
    return np.array(im)

def red_poster(w, h, seed):
    base = paper(w, h, (150, 42, 26), seed, grain=.8, stains=.8, edge=.18)
    g = (noise(w, h, w / 3, seed + 2, 3) * 180 + 50).astype(np.uint8)
    dots = halftone(g, cell=max(6, w // 160)).astype(np.float32)[..., None] / 255
    out = base.astype(np.float32) * (1 - .35 * dots)
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); r = R(seed)
    d.text((w * .06, h * .08), gib(r, 1).upper()[:7], font=F('anton', int(h * .32)), fill=(124, 30, 18))
    return np.array(im)

def sky(w, h, seed, night=False):
    if night:
        base = paper(w, h, (24, 26, 34), seed, grain=.5, stains=.3, edge=.25); im = Image.fromarray(base); d = ImageDraw.Draw(im); r = R(seed)
        for _ in range(int(w * h / 9000)):
            x, y, s = r.uniform(0, w), r.uniform(0, h * .85), r.choice([1.5, 2, 2.5, 3, 4]) * w / 1600
            d.polygon([(x, y - 3 * s), (x + s, y - s), (x + 3 * s, y), (x + s, y + s), (x, y + 3 * s), (x - s, y + s), (x - 3 * s, y), (x - s, y - s)], fill=(236, 228, 206))
        mx, my, mr = w * .78, h * .22, h * .09
        d.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=(232, 224, 200)); d.ellipse((mx - mr * .55, my - mr * 1.05, mx + mr * 1.3, my + mr * .9), fill=(24, 26, 34))
        return np.array(im)
    base = paper(w, h, (206, 210, 204), seed, grain=.6, stains=.5, edge=.2); im = Image.fromarray(base); d = ImageDraw.Draw(im); r = R(seed)
    for _ in range(6):
        x, y, s = r.uniform(0, w), r.uniform(.05, .5) * h, r.uniform(.08, .16) * w
        for k in range(4): d.ellipse((x + k * s * .4, y - (k % 2) * s * .25, x + k * s * .4 + s * .6, y + s * .35), fill=(238, 236, 228))
    return np.array(im)

def set_textures(name, seed, ground_px=(3072, 2304), wall_px=(3584, 1792), map_spec=None):
    """→ {'ground': RGB, 'wall': RGB}"""
    gw, gh = ground_px; ww, wh = wall_px
    if name == 'blueprint': return {'ground': blueprint(gw, gh, seed), 'wall': blueprint(ww, wh, seed + 1)}
    if name == 'red': return {'ground': collage(gw, gh, seed, 8), 'wall': red_poster(ww, wh, seed + 1)}
    if name == 'kraft': return {'ground': paper(gw, gh, KRAFT, seed, grain=1.2, stains=1.2), 'wall': tint(collage(ww, wh, seed + 1, 6), KRAFT, .35)}
    if name == 'map':
        m, _ = map_art((map_spec or {}).get('region'), (map_spec or {}).get('highlight', ()), (), gw, seed, aspect=gw / gh)
        return {'ground': m[..., :3], 'wall': collage(ww, wh, seed + 1, 6)}
    if name == 'sea': return {'ground': paper(gw, gh, (128, 146, 154), seed, grain=1, stains=.6), 'wall': sky(ww, wh, seed + 1)}
    if name == 'night': return {'ground': paper(gw, gh, (52, 62, 74), seed, grain=1, stains=.4, edge=.3), 'wall': sky(ww, wh, seed + 1, night=True)}
    return {'ground': collage(gw, gh, seed, 8), 'wall': collage(ww, wh, seed + 1, 6)}

def save_png(path, arr):
    Image.fromarray(arr).save(path, compress_level=1)


def contours(rgba_img, max_pts=420):
    """the outline(s) of a cutout, normalised 0..1 (x right, y down), for real cut geometry"""
    a = rgba_img[..., 3]; h, w = a.shape
    m = (a > 110).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = []
    area_min = .002 * w * h
    for c in sorted(cs, key=cv2.contourArea, reverse=True):
        if cv2.contourArea(c) < area_min: continue
        eps = .0012 * cv2.arcLength(c, True)
        ap = cv2.approxPolyDP(c, eps, True)
        while len(ap) > max_pts: eps *= 1.4; ap = cv2.approxPolyDP(c, eps, True)
        if len(ap) >= 3: out.append([[round(float(x) / w, 5), round(float(y) / h, 5)] for x, y in ap[:, 0, :]])
        if len(out) >= 12: break
    return out

def box_front(kind, w=600, h=900, seed=1):
    """the printed front of a cardboard block"""
    r = R(seed)
    if kind == 'rack':
        base = paper(w, h, (44, 42, 40), seed, grain=.8, stains=.3, edge=.12); im = Image.fromarray(base); d = ImageDraw.Draw(im)
        m = int(w * .08); rows = 11; rh = (h - 2 * m) / rows
        for k in range(rows):
            y = m + k * rh; d.rectangle((m, y + rh * .12, w - m, y + rh * .88), fill=(22, 21, 20), outline=(90, 86, 80), width=2)
            for j in range(9): d.rectangle((m + 10 + j * (w - 2 * m - 20) / 9, y + rh * .3, m + 10 + j * (w - 2 * m - 20) / 9 + (w - 2 * m) / 14, y + rh * .7), fill=(70, 68, 64))
            d.ellipse((w - m - 22, y + rh * .4, w - m - 12, y + rh * .6), fill=(200, 70, 40) if r.random() < .5 else (210, 200, 160))
        return np.array(im)
    if kind == 'crate':
        base = paper(w, h, (170, 128, 82), seed, grain=1.2, stains=.8); im = Image.fromarray(base); d = ImageDraw.Draw(im)
        for k in range(1, 5): d.line((0, h * k / 5, w, h * k / 5), fill=(110, 78, 46), width=max(2, h // 120))
        d.line((0, 0, w, h), fill=(120, 86, 50), width=max(4, w // 30)); d.rectangle((2, 2, w - 3, h - 3), outline=(100, 70, 40), width=max(4, w // 30))
        return np.array(im)
    col = {'building': (206, 194, 168), 'tower': (196, 186, 164), 'house': (214, 196, 160), 'factory': (180, 164, 140)}.get(kind, (206, 194, 168))
    base = paper(w, h, col, seed, grain=.9, stains=.8, edge=.1); im = Image.fromarray(base); d = ImageDraw.Draw(im)
    cols = 4 if kind != 'house' else 2; rows = max(2, int(h / w * cols * (1.2 if kind != 'house' else .8)))
    mx, my = w * .12, h * .08
    for i in range(cols):
        for j in range(rows):
            x0 = mx + i * (w - 2 * mx) / cols + 6; y0 = my + j * (h - 2 * my) / rows + 6
            x1 = x0 + (w - 2 * mx) / cols - 16; y1 = y0 + (h - 2 * my) / rows * .62
            d.rectangle((x0, y0, x1, y1), fill=(54, 46, 38) if r.random() < .75 else (226, 196, 120))
    if kind in ('house', 'factory'): d.rectangle((w * .4, h * .7, w * .6, h), fill=(70, 50, 36))
    return np.array(im)

def bill_art(w=900, h=420, seed=1):
    base = paper(w, h, (184, 196, 170), seed, grain=.8, stains=.6, edge=.05); im = Image.fromarray(base); d = ImageDraw.Draw(im)
    ink = (60, 84, 64); lw = max(2, w // 200)
    d.rectangle((w * .03, h * .06, w * .97, h * .94), outline=ink, width=lw * 2); d.rectangle((w * .06, h * .12, w * .94, h * .88), outline=ink, width=lw)
    d.ellipse((w * .36, h * .18, w * .64, h * .82), outline=ink, width=lw * 2)
    for k in range(12): d.ellipse((w * .4 + k, h * .25 + k, w * .6 - k, h * .75 - k), outline=(80, 104, 84), width=1)
    d.text((w * .14, h * .5), '100', font=F('serif', int(h * .26)), fill=ink, anchor='mm'); d.text((w * .86, h * .5), '100', font=F('serif', int(h * .26)), fill=ink, anchor='mm')
    return np.array(im)

def coin_art(px=512, seed=1, symbol='$'):
    base = paper(px, px, (205, 186, 140), seed, grain=.9, stains=.5, edge=0); im = Image.fromarray(base); d = ImageDraw.Draw(im)
    d.ellipse((px * .06, px * .06, px * .94, px * .94), outline=(120, 96, 60), width=max(3, px // 40))
    d.ellipse((px * .14, px * .14, px * .86, px * .86), outline=(140, 116, 76), width=max(2, px // 90))
    if symbol: d.text((px / 2, px / 2), symbol, font=F('anton', int(px * .5)), fill=(110, 86, 52), anchor='mm')
    return np.array(im)


def fake_photo(w, h, seed):
    """a small archival-looking picture: a sky, a horizon and silhouettes (people, buildings, a ship) → gray uint8"""
    r = R(seed); rs = np.random.default_rng(seed)
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    hz = r.uniform(.45, .7)
    sky = 200 - 60 * yy; ground = 120 - 40 * (yy - hz)
    g = np.where(yy < hz, sky, ground) * np.ones((1, w), np.float32)
    g += (noise(w, h, max(w, h) / 3, seed, 3) - .5) * 50
    im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    k = r.random()
    if k < .35:   # buildings
        x = 0
        while x < w:
            bw = r.uniform(.08, .2) * w; bh = r.uniform(.15, .5) * h
            d.rectangle((x, hz * h - bh, x + bw, hz * h + 2), fill=r.randint(30, 80))
            for j in range(int(bh / (h * .06))):
                for i in range(int(bw / (w * .04))):
                    if r.random() < .6: d.rectangle((x + 3 + i * w * .04, hz * h - bh + 4 + j * h * .06, x + 3 + i * w * .04 + w * .015, hz * h - bh + 4 + j * h * .06 + h * .025), fill=r.randint(120, 190))
            x += bw + r.uniform(0, .03) * w
    elif k < .55:   # a ship
        cx = w * r.uniform(.3, .7); L = w * r.uniform(.5, .8); y0 = hz * h
        d.polygon([(cx - L / 2, y0 - h * .08), (cx + L / 2, y0 - h * .08), (cx + L * .42, y0 + h * .06), (cx - L * .42, y0 + h * .06)], fill=35)
        d.rectangle((cx - L * .3, y0 - h * .16, cx + L * .3, y0 - h * .08), fill=70)
        for i in range(r.randint(2, 4)): d.rectangle((cx - L * .2 + i * L * .13, y0 - h * .34, cx - L * .2 + i * L * .13 + L * .05, y0 - h * .16), fill=40)
    else:           # people
        n = r.randint(1, 6)
        for i in range(n):
            ph = int(h * r.uniform(.45, .8)); m = _figure_mask(r.choice(['man', 'woman', 'elder', 'man', 'worker']), ph, r.choice(['left', 'right']), seed + i)
            sh_, al = m; fw = sh_.shape[1]; x = int(w * (i + .5) / n - fw / 2 + r.uniform(-.05, .05) * w); y = int(hz * h + h * .25 - ph)
            fig = Image.fromarray((sh_.astype(np.float32) * .45).astype(np.uint8)); im.paste(fig, (x, y), Image.fromarray(al))
    a = np.array(im).astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), max(.6, w / 260))
    a += rs.standard_normal(a.shape).astype(np.float32) * 9
    return np.clip(a, 0, 255).astype(np.uint8)

def page(w, h, seed, base=NEWS):
    """one newspaper page as RGBA with torn edges (for real sheets in Blender)"""
    pg = newspaper(w, h, seed, base=base)
    return rgba(pg, torn_alpha(w, h, seed, jag=max(6, w // 70)))
