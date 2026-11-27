"""The Sky elements: white UI cards and simple pictures of what is said. Every card glides in softly on its spoken word
(rise out of a soft blur, scale 0.92 -> 1, shadow settles, a light sheen passes, then a slow float) and leaves the same
way. Each draw function gets the element spec (times already in seconds), the centre and size of its area and a unit
scale u (1.0 = a 1600 x 620 area), and returns the element's box (w, h) so a sticker can sit on its corner."""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw
from .glide import *
from . import kit as K

XRED = ((255, 120, 132), RED)
TONES = {'blue': (CORN, ELECTRIC), 'red': XRED, 'sky': (SKY, ELECTRIC), 'navy': (BLUE, NAVY)}
BADGE_TONE = {'x': XRED, 'warning': XRED}
ICONS = ['compass', 'gauge', 'road', 'flag', 'pin', 'person', 'trophy', 'coins', 'wallet', 'book', 'briefcase', 'star', 'badge',
         'crown', 'heart', 'bulb', 'clock', 'hourglass', 'steps', 'target', 'bolt', 'check', 'x', 'warning', 'play', 'search',
         'arrow', 'arrow_up', 'down', 'fork', 'ff', 'dot']


def tone(name, default=(CORN, ELECTRIC)):
    return TONES.get(name, default) if isinstance(name, str) else default


# ---------------- sprite helpers ----------------
def padded(rgb, al, P):
    return np.pad(rgb, ((P, P), (P, P), (0, 0)), mode='edge'), np.pad(al, ((P, P), (P, P)))


def pop(t, t_in, dur=0.5):
    """(scale, alpha) of a badge that grows in softly (no overshoot)."""
    p = clamp((t - t_in) / dur)
    return 0.55 + 0.45 * out_quint(p), sstep(0, 0.5, p)


def put_chip(rgb, al, cx, cy, size, icon, cols=(CORN, ELECTRIC), a=1.0, ic=WHITE, ring=True):
    """A glossy icon chip drawn INTO a sprite (it moves with its card); widens the sprite alpha."""
    if a <= 0.003 or size < 6:
        return
    S = max(8, int(round(size)))
    crgb, cal = chip_sprite(S, icon, cols[0], cols[1], ic)
    x0, y0 = int(round(cx - crgb.shape[1] / 2)), int(round(cy - crgb.shape[0] / 2))
    if ring:
        ra = circle_alpha(0, 0, crgb.shape[1] + 12, crgb.shape[0] + 12, (crgb.shape[1] + 12) / 2, (crgb.shape[0] + 12) / 2, S / 2 + 5)
        fill(rgb, ra, WHITE, x0 - 6, y0 - 6, a)
        r = roi(al, x0 - 6, y0 - 6, ra.shape[1], ra.shape[0])
        if r:
            ds, ls = r
            al[ds] = np.maximum(al[ds], ra[ls] * a)
    paste(rgb, crgb, cal, x0, y0, a)
    r = roi(al, x0, y0, cal.shape[1], cal.shape[0])
    if r:
        ds, ls = r
        al[ds] = np.maximum(al[ds], cal[ls] * a)


def badge_list(spec):
    """'badge': ["x", t] or ["crown", t, "red"] -> [(t, icon, cols)]"""
    b = spec.get('badge')
    if not b:
        return []
    icon, t = b[0], float(b[1])
    cols = tone(b[2]) if len(b) > 2 else BADGE_TONE.get(icon, (CORN, ELECTRIC))
    return [(t, icon, cols)]


def icon_card(dst, t, cx, cy, S, icon, title, t_in, t_out, cols=(CORN, ELECTRIC), seed=0.0, rot=0.0, badges=(), title_px=None):
    """Square-ish white card: a big glossy icon chip and a title; badges pop on its top-right corner on their word."""
    st = glide(t, t_in, t_out)
    S = int(round(S))
    h = int(round(S * 1.12))
    if st is None:
        return S, h
    rgb, al = card_sprite(S, h, S * 0.2)
    c = (S + 4) / 2
    chip_on(rgb, c, 2 + h * 0.41, S * 0.48, icon, cols)
    text_at(rgb, title, title_px or max(14, S * 0.14), c, 2 + h * 0.82, NAVY, F_HEAD, 'center')
    if badges:
        P = int(S * 0.16)
        rgb, al = padded(rgb, al, P)
        for (tb, ic, bc) in badges:
            if t < tb:
                continue
            s_, a_ = pop(t, tb)
            put_chip(rgb, al, P + c + S * 0.42, P + 2 + h * 0.07, S * 0.27 * s_, ic, bc, a_)
    draw_el(dst, rgb, al, cx, cy, st, seed, t, rot=rot)
    return S, h


def chip_el(dst, t, cx, cy, size, icon, t_in, t_out, cols=(CORN, ELECTRIC), seed=0.0):
    st = glide(t, t_in, t_out, dur=0.8, rise=size * 0.35, sc0=0.8, blur0=8)
    if st is None:
        return
    S = int(size + 16)
    rgb = np.full((S, S, 3), 255, np.uint8)
    al = np.zeros((S, S), np.float32)
    put_chip(rgb, al, S / 2, S / 2, size, icon, cols)
    draw_el(dst, rgb, al, cx, cy, st, seed, t, shadow=0.18, do_sheen=False, float_amp=2.5)


def _arc_alpha(w, h, cx, cy, R, a0, a1, width):
    S = 3
    im = Image.new('L', (w * S, h * S), 0)
    ImageDraw.Draw(im).arc([(cx - R) * S, (cy - R) * S, (cx + R) * S, (cy + R) * S], a0, a1, fill=255, width=int(width * S))
    return cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)


def fitw(want, avail):
    return min(want, avail)


# ---------------- the elements ----------------
def el_card(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    S = fitw(400 * u, ah * 0.72 / 1.12)
    w, h = icon_card(dst, t, cx, cy, S, sp.get('icon', 'check'), sp.get('label', ''), t_in, t_out, tone(sp.get('tone')), seed=0.8,
                     badges=badge_list(sp))
    if sp.get('sparkle') is not None:
        ts = float(sp['sparkle'])
        for k, (dx, dy) in enumerate(((-0.67, -0.37), (0.70, -0.12), (0.56, 0.52))):
            chip_el(dst, t, cx + dx * S, cy + dy * S, 80 * u, 'star', ts + 0.2 * k, t_out, seed=1.0 + k)
    return w, h


def el_duo(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    a, b = sp.get('a') or ['check', '', t_in], sp.get('b') or ['x', '', t_in + 1]
    S1 = fitw(360 * u, min(aw * 0.40, ah * 0.75 / 1.12))
    S2 = S1 * 0.89
    gap = S1 * 0.62
    ta, tb = float(a[2]) if len(a) > 2 else t_in, float(b[2]) if len(b) > 2 else t_in + 1.0
    icon_card(dst, t, cx - gap, cy - S1 * 0.03, S1, a[0], a[1], ta, t_out, seed=0.3, badges=badge_list(sp))
    icon_card(dst, t, cx + gap, cy + S1 * 0.03, S2, b[0], b[1], tb, t_out, seed=1.1)
    return gap * 2 + S1, S1 * 1.12


def el_tiles(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    items = (sp.get('items') or [])[:4]
    n = len(items)
    if n == 0:
        return 0, 0
    if n <= 3:
        S = fitw((300 if n == 2 else 260) * u, min(aw / (n * 1.18), ah * 0.8 / 1.12))
        xs = [cx + (k - (n - 1) / 2) * S * 1.18 for k in range(n)]
        ys = [cy] * n
    else:
        S = fitw(250 * u, min(aw / 2.4, ah / 2.42))
        xs = [cx + (-0.59 if k % 2 == 0 else 0.59) * S for k in range(4)]
        ys = [cy + (-0.585 if k < 2 else 0.585) * S * 1.12 for k in range(4)]
    for k, it in enumerate(items):
        icon_card(dst, t, xs[k], ys[k], S, it.get('icon', 'star'), it.get('label', ''), float(it.get('t', t_in + 0.4 * k)), t_out,
                  tone(it.get('tone')), seed=0.6 * k, title_px=S * 0.145, badges=badge_list(it))
    if n <= 3:
        return S * 1.18 * n, S * 1.12
    return S * 2.2, S * 2.3


def el_rows(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    items = (sp.get('items') or [])[:5]
    n = len(items)
    if n == 0:
        return 0, 0
    h = fitw(122 * u, ah / (n * 1.2))
    gap = h * 0.18
    w = fitw(700 * u, aw * 0.9)
    mark = sp.get('mark')
    mcol = RED if mark == 'x' else ELECTRIC
    for i, it in enumerate(items):
        st = glide(t, float(it.get('t', t_in + 0.3 * i)), t_out)
        if st is None:
            continue
        rgb, al = card_sprite(w, h, h * 0.21)
        th = h * 0.62
        cxx = 2 + h * 0.2 + th / 2
        chip_on(rgb, cxx, 2 + h / 2, th, it.get('icon', 'check'), tone(it.get('tone')))
        x = cxx + th / 2 + h * 0.2
        if it.get('sub'):
            text_at(rgb, it.get('label', ''), h * 0.26, x, 2 + h * 0.37, NAVY, F_HEAD)
            text_at(rgb, it['sub'], h * 0.19, x, 2 + h * 0.68, MUTED, F_MED)
        else:
            text_at(rgb, it.get('label', ''), h * 0.29, x, 2 + h / 2, NAVY, F_HEAD)
        m = it.get('mark', mark)
        if m:
            K.icon_at_col(rgb, m, 2 + w - h * 0.45, 2 + h / 2, h * 0.34, RED if m == 'x' else mcol)
        yy = cy + (i - (n - 1) / 2) * (h + gap)
        draw_el(dst, rgb, al, cx, yy, st, 1.3 + i, t, shadow=0.20, float_amp=2.0)
    return w, n * (h + gap)


def walker_on(rgb, al, x, y, size, a=1.0):
    K.disc(rgb, x, y, size * 0.34, (20, 40, 110), 0.25 * a)
    put_chip(rgb, al, x, y - size * 0.62, size, 'person', (SKY, ELECTRIC), a)


def el_road(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    """The sky-road photo card: a road to the horizon; a person walks it (fast or slowly) toward the goal flag."""
    w = fitw(960 * u, aw * 0.92)
    h = fitw(w * 0.54, ah * 0.86)
    w, h = int(w), int(h)
    st = glide(t, t_in, t_out, dur=1.0, rise=60 * u, sc0=0.9, blur0=16)
    if st is None:
        return w, h
    rgb, al = K.photo_sprite('road', w, h, int(sp.get('seed', 0)))
    P = int(min(w, h) * 0.14)
    rgb, al = padded(rgb, al, P)
    b = max(6, int(round(w * 0.035)))
    ox, oy = P + 2 + b, P + 2 + b
    hz, vx = h * 0.50, w * 0.5
    if sp.get('t_flag') is not None and t >= float(sp['t_flag']):
        s_, a_ = pop(t, float(sp['t_flag']))
        put_chip(rgb, al, ox + vx, oy + hz - h * 0.09, h * 0.13 * s_, 'flag', (CORN, ELECTRIC), a_)
    if sp.get('t_walk') is not None:
        t0 = float(sp['t_walk'])
        t1 = float(sp.get('walk_end', t0 + 3.0))
        pace = sp.get('pace', 'walk')
        d1 = {'slow': 0.55, 'fast': 0.20, 'far': 0.10}.get(pace, 0.12)
        d = lerp(0.92, d1, ease_io_sine(clamp((t - t0) / max(0.3, t1 - t0))))
        y = oy + hz + d * (h - hz)
        walker_on(rgb, al, ox + vx, y, h * (0.06 + 0.20 * d))
    for (tb, ic, bc) in badge_list(sp):
        if t < tb:
            continue
        s_, a_ = pop(t, tb)
        put_chip(rgb, al, P + 2 + (w + 2 * b) * 0.97, P + 2 + (h + 2 * b) * 0.02, h * 0.22 * s_, ic, bc, a_)
    draw_el(dst, rgb, al, cx, cy, st, 0.4 + int(sp.get('seed', 0)), t, shadow=0.26, rot=float(sp.get('rot', -2.0)))
    return w + 2 * b, h + 2 * b


def el_gauge(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    w = int(fitw(720 * u, aw * 0.8))
    h = int(fitw(w * 0.70, ah * 0.85))
    st = glide(t, t_in, t_out)
    if st is None:
        return w, h
    rgb, al = card_sprite(w, h, 40 * u)
    W_, H_ = w + 4, h + 4
    gcx, gcy, R = W_ / 2, 2 + h * 0.66, min(w * 0.33, h * 0.52)
    lw = R * 0.16
    fill(rgb, _arc_alpha(W_, H_, gcx, gcy, R, 180, 360, lw), (226, 238, 252), 0, 0)
    tg = float(sp.get('t_go', t_in + 0.3))
    f = float(sp.get('level', 0.94)) * out_quint((t - tg) / 1.2) if t > tg else 0.0
    ang = 180 + 180 * f
    if f > 0.01:
        fill(rgb, _arc_alpha(W_, H_, gcx, gcy, R, 180, ang, lw), ELECTRIC, 0, 0)
    for k in range(7):
        q = math.radians(180 + 30 * k)
        K.stroke(rgb, [(gcx + math.cos(q) * (R - lw * 1.1), gcy + math.sin(q) * (R - lw * 1.1)),
                       (gcx + math.cos(q) * (R - lw * 1.9), gcy + math.sin(q) * (R - lw * 1.9))], max(2, lw * 0.22), MUTED, 1.0, 0.7)
    q = math.radians(ang)
    K.stroke(rgb, [(gcx, gcy), (gcx + math.cos(q) * R * 0.8, gcy + math.sin(q) * R * 0.8)], max(4, lw * 0.5), NAVY, 1.0, 1.0)
    K.disc(rgb, gcx, gcy, lw * 0.75, NAVY, 1.0)
    K.disc(rgb, gcx, gcy, lw * 0.30, WHITE, 1.0)
    chip_on(rgb, gcx, 2 + h * 0.86, h * 0.13, sp.get('icon', 'bolt'), (CORN, ELECTRIC))
    draw_el(dst, rgb, al, cx, cy, st, 1.7, t)
    return w, h


def el_time(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    S = int(fitw(480 * u, min(aw * 0.6, ah * 0.85)))
    st = glide(t, t_in, t_out)
    if st is None:
        return S, S
    rgb, al = card_sprite(S, S, 40 * u)
    c = (S + 4) / 2
    chip_on(rgb, c, 2 + S * 0.40, S * 0.46, sp.get('icon', 'hourglass'), (CORN, ELECTRIC))
    f0 = float(sp.get('t_fill', t_in + 0.25))
    f1 = float(sp.get('fill_end', f0 + 2.5))
    progress(rgb, c - S * 0.34, 2 + S * 0.82, S * 0.68, S * 0.055, ease_io_sine(clamp((t - f0) / max(0.3, f1 - f0))), ELECTRIC)
    draw_el(dst, rgb, al, cx, cy, st, 2.3, t)
    return S, S


def el_stars(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    n = int(sp.get('n', 3))
    S = fitw(150 * u, aw / (n * 1.45))
    for k in range(n):
        chip_el(dst, t, cx + (k - (n - 1) / 2) * S * 1.37, cy - (S * 0.16 if k == n // 2 and n % 2 else 0), S,
                sp.get('icon', 'star'), t_in + 0.25 * k, t_out, seed=0.7 * k)
    return S * 1.37 * n, S


def el_hero(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out, color=WHITE):
    hero(dst, str(sp.get('text', '')), cx, cy, aw * 0.8, min(ah * 0.62, 320 * u), t, t_in, t_out, color, 'rise', 0.30)
    return aw * 0.6, min(ah * 0.6, 300 * u)


def el_search(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    """White search pill: widens in, the question types with a caret, the send button fades in, a cursor taps it."""
    w, h = fitw(860 * u, aw * 0.92), 118 * u
    text = str(sp.get('text', ''))
    cps = float(sp.get('cps', 18.0))
    st = glide(t, t_in, t_out, dur=0.85, rise=30 * u, sc0=0.95, blur0=10)
    if st is None:
        return w, h
    a, dy, s, bl, land = st
    grow = out_quint((t - t_in) / 0.9)
    ww = lerp(h * 1.6, w, grow)
    t_typed = t_in + 0.55 + len(text) / cps
    t_click = t_typed + 0.45
    rgb, al = card_sprite(ww, h, h / 2)
    K.icon_at_col(rgb, 'search', 2 + h * 0.52, 2 + h / 2, h * 0.40, MUTED)
    n = int(clamp((t - t_in - 0.55) * cps / max(1, len(text))) * len(text))
    if n and grow > 0.5:
        tt = T(text[:n], h * 0.34, F_MED)
        tx = 2 + h * 0.92
        maxw = ww - h * 2.0
        img = tt.a[:, :int(max(1, min(tt.w, maxw)))]
        fill(rgb, img, NAVY, int(round(tx)), int(round(2 + h / 2 - (tt.top + tt.bot) / 2)))
        if n < len(text) or int(t / 0.5) % 2 == 0:
            cw = max(2, h * 0.035)
            x1 = tx + min(tt.w, maxw) + h * 0.04
            ca = rrect_alpha(int(x1) - 1, int(2 + h * 0.3) - 1, int(cw) + 3, int(h * 0.4) + 3, x1 + cw / 2, 2 + h / 2, cw, h * 0.4, cw / 2)
            fill(rgb, ca, ELECTRIC, int(x1) - 1, int(2 + h * 0.3) - 1)
    bp = sstep(t_typed - 0.15, t_typed + 0.35, t)
    if bp > 0 and grow > 0.9:
        squeeze = 1 - 0.08 * math.sin(math.pi * clamp((t - t_click) / 0.35))
        chip_on(rgb, 2 + ww - h * 0.5, 2 + h / 2, h * 0.62 * (0.85 + 0.15 * bp) * squeeze, 'arrow_up', (ELECTRIC, NAVY), WHITE, bp)
    draw_el(dst, rgb, al, cx, cy, st, 2.1, t, shadow=0.22)
    cp = out_quint((t - (t_click - 0.8)) / 0.75)
    lp = sstep(t_click + 0.4, t_click + 1.0, t)
    if cp > 0 and lp < 1:
        bx = cx + ww / 2 - h * 0.5
        x = lerp(bx + h * 1.1, bx, cp) + lp * h * 0.7
        y = lerp(cy + h * 1.2, cy, cp) + lp * h * 0.8 + dy
        press = 1 - 0.12 * math.sin(math.pi * clamp((t - t_click) / 0.3))
        crgb, cal = K.cursor_sprite(int(h * 0.42))
        blit(dst, crgb, cal, x + h * 0.12, y + h * 0.2, press, a * (1 - lp) * sstep(0, 0.3, cp), shadow=0.2, sh_dy=3, sh_sig=4)
    return w, h


def el_notify(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    w, h = fitw(780 * u, aw * 0.92), 190 * u
    st = glide(t, t_in, t_out, dur=0.9, rise=-46 * u, sc0=0.95, blur0=12)
    if st is None:
        return w, h
    rgb, al = card_sprite(w, h, h * 0.24, (10, 14, 64), border=False)
    av = h * 0.46
    ax = 2 + h * 0.18 + av / 2
    chip_on(rgb, ax, 2 + h / 2, av, sp.get('icon', 'person'), (CORN, ELECTRIC))
    tx = ax + av / 2 + h * 0.16
    text_at(rgb, str(sp.get('name', '')), h * 0.18, tx, 2 + h * 0.36, WHITE, F_HEAD)
    text_at(rgb, str(sp.get('when', '')), h * 0.13, 2 + w - h * 0.2, 2 + h * 0.36, (150, 170, 220), F_MED, 'right')
    msg = str(sp.get('msg', ''))
    n = int(clamp((t - t_in - 0.5) * 34.0 / max(1, len(msg))) * len(msg))
    if n:
        text_at(rgb, msg[:n], h * 0.16, tx, 2 + h * 0.66, ICE, F_MED)
    draw_el(dst, rgb, al, cx, cy, st, 0.9, t, shadow=0.30, do_sheen=False)
    return w, h


def el_compare(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    """Two rows: the wrong way (red x) against the right way (blue tick, highlighted on its word)."""
    rows = (sp.get('rows') or [])[:2]
    w = fitw(760 * u, aw * 0.9)
    h = fitw(132 * u, ah / 2.6)
    gap = h * 0.24
    t2 = float(sp.get('t2', t_in + 1.2))
    for i, r in enumerate(rows):
        mark, title, sub = (list(r) + ['', '', ''])[:3]
        ti = t_in if i == 0 else t2
        st = glide(t, ti, t_out)
        if st is None:
            continue
        rgb, al = card_sprite(w, h, h * 0.22)
        hp = sstep(ti + 0.3, ti + 0.8, t) if (i == 1 and mark != 'x') else 0.0
        if hp > 0:
            fill(rgb, al, ELECTRIC, 0, 0, hp)
        th = h * 0.60
        cxx = 2 + h * 0.22 + th / 2
        cols = XRED if mark == 'x' else ((CORN, ELECTRIC) if hp < 0.5 else (WHITE, ICE))
        chip_on(rgb, cxx, 2 + h / 2, th, mark or 'check', cols, WHITE if hp < 0.5 else ELECTRIC)
        tc = tuple(int(lerp(NAVY[j], WHITE[j], hp)) for j in range(3))
        sc = tuple(int(lerp(MUTED[j], ICE[j], hp)) for j in range(3))
        x = cxx + th / 2 + h * 0.22
        text_at(rgb, str(title), h * 0.27, x, 2 + h * (0.38 if sub else 0.5), tc, F_HEAD)
        if sub:
            text_at(rgb, str(sub), h * 0.2, x, 2 + h * 0.70, sc, F_MED)
        yy = cy + (i - 0.5) * (h + gap)
        draw_el(dst, rgb, al, cx, yy, st, 1.1 + i, t, shadow=0.2, float_amp=2.0)
    return w, 2 * h + gap


def label_card(dst, t, cx, cy, text, px, t_in, t_out, icon_name=None, seed=0.0):
    tt = T(text, px, F_HEAD)
    iw = px * 1.5 if icon_name else 0
    w, h = tt.w + iw + px * 1.6, px * 2.4
    st = glide(t, t_in, t_out)
    if st is None:
        return w, h
    rgb, al = card_sprite(w, h, h * 0.3)
    x = 2 + px * 0.8
    if icon_name:
        chip_on(rgb, x + px * 0.55, 2 + h / 2, px * 1.1, icon_name, (CORN, ELECTRIC))
        x += iw
    text_at(rgb, text, px, x, 2 + h / 2, NAVY, F_HEAD)
    draw_el(dst, rgb, al, cx, cy, st, seed, t)
    return w, h


def arrow(dst, p0, p1, t, t0, dur=0.8, color=ELECTRIC, width=6, bend=-0.25):
    f = out_quint((t - t0) / dur)
    if f <= 0:
        return
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -(y1 - y0), (x1 - x0)
    c = (mx + nx * bend, my + ny * bend)
    pts = [((1 - v) ** 2 * x0 + 2 * (1 - v) * v * c[0] + v * v * x1, (1 - v) ** 2 * y0 + 2 * (1 - v) * v * c[1] + v * v * y1)
           for v in np.linspace(0, 1, 40)]
    K.stroke(dst, pts, width, color, f, 1.0)
    if f > 0.97:
        dx, dy = pts[-1][0] - pts[-4][0], pts[-1][1] - pts[-4][1]
        L = math.hypot(dx, dy) or 1
        ux, uy = dx / L, dy / L
        s = width * 3.2
        K.stroke(dst, [(x1 - ux * s - uy * s * 0.7, y1 - uy * s + ux * s * 0.7), (x1, y1), (x1 - ux * s + uy * s * 0.7, y1 - uy * s - ux * s * 0.7)],
                 width, color, 1.0, 1.0)


def el_flow(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    """One thing leads to another: two label cards and a curved arrow that draws between them."""
    a, b = sp.get('a') or ['check', 'A', t_in], sp.get('b') or ['check', 'B', t_in + 1]
    ta, tb = float(a[2]) if len(a) > 2 else t_in, float(b[2]) if len(b) > 2 else t_in + 1.0
    px = 62 * u
    dx = min(aw * 0.30, 340 * u)
    wa, _ = label_card(dst, t, cx - dx, cy, str(a[1]), px, ta, t_out, a[0] or None, 0.5)
    wb, _ = label_card(dst, t, cx + dx, cy, str(b[1]), px, tb, t_out, b[0] or None, 1.5)
    if t < (t_out or 1e9) + 0.2:
        arrow(dst, (cx - dx + wa / 2 + 18 * u, cy - 40 * u), (cx + dx - wb / 2 - 18 * u, cy - 40 * u), t, ta + 0.35, 0.7,
              ELECTRIC, max(4, 7 * u), -0.22)
    return dx * 2 + wb, px * 2.4


def el_counter(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out, color=ELECTRIC, sub=MUTED):
    """A number that counts up (Inter Display), with a label under it."""
    st = glide(t, t_in, t_out, dur=0.7, rise=30 * u, sc0=0.95, blur0=10)
    if st is None:
        return aw * 0.5, 260 * u
    a, dy, s, bl, land = st
    raw = str(sp.get('value', '100'))
    digits = ''.join(ch for ch in raw if ch.isdigit())
    target = int(digits) if digits else 0
    p = out_quint((t - t_in) / float(sp.get('dur', 1.2)))
    v = int(round(target * p))
    txt = ('{:,}'.format(v) if ',' in raw else str(v)) if digits else raw
    pre, suf = raw[:len(raw) - len(raw.lstrip('$€£+-'))], raw[len(raw.rstrip('%+kKmM')):] if digits else ''
    txt = pre + txt + suf
    px = min(200 * u, aw * 0.8 / max(1, len(txt) * 0.55))
    tt = T(txt, px, F_HERO, -0.04)
    img = tt.a if bl < 0.4 else cv2.GaussianBlur(tt.a, (0, 0), bl)
    fill(dst, img, color, int(cx - tt.w / 2), int(cy - px * 0.2 - (tt.top + tt.bot) / 2 + dy), a)
    if sp.get('label'):
        tl = T(str(sp['label']), 48 * u, F_HEAD)
        fill(dst, tl.a, sub, int(cx - tl.w / 2), int(cy + px * 0.55 - (tl.top + tl.bot) / 2 + dy), a)
    return tt.w, px * 1.6


def el_thumbs(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    """A fan of three video thumbnails (content, videos, uploads)."""
    w = int(fitw(400 * u, aw * 0.30))
    h = int(w * 0.5625)
    cols = [(CORN, ELECTRIC), (SKY, CORN), (ELECTRIC, BLUE)]
    for k, (dx, dy, rot) in enumerate(((-0.68, 0.15, -7), (0, 0, 3), (0.68, 0.17, 8))):
        st = glide(t, t_in + 0.22 * k, t_out, dur=0.95, rise=60 * u, sc0=0.88, blur0=16)
        if st is None:
            continue
        rgb, al = thumb_sprite(w, h, k, cols[k][0], cols[k][1])
        draw_el(dst, rgb, al, cx + dx * w, cy + dy * h, st, 4.0 + k, t, shadow=0.26, rot=rot * lerp(0.2, 1.0, out_quint(st[4])))
    return w * 2.4, h * 1.4


def el_globe(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    """A globe card; pins drop onto it on their words (countries, the world, everywhere)."""
    H_ = int(fitw(470 * u, ah * 0.9))
    W_ = int(H_ * 1.1)
    R = int(H_ * 0.40)
    st = glide(t, t_in, t_out)
    if st is None:
        return W_, H_
    rgb, al = card_sprite(W_, H_, 40 * u)
    ga = globe_alpha(R)
    fill(rgb, ga, CORN, int((W_ + 4) / 2 - ga.shape[1] / 2), int((H_ + 4) / 2 - ga.shape[0] / 2))
    spots = [(-0.45, -0.25), (0.3, -0.45), (0.15, 0.1), (-0.2, 0.45), (0.55, 0.3), (-0.6, 0.15), (0.05, -0.1), (0.4, 0.55)]
    for k, tp in enumerate(sp.get('pins') or [t_in + 0.6 + 0.5 * j for j in range(4)]):
        uu, vv = spots[k % len(spots)]
        p = out_quint((t - float(tp)) / 0.6)
        if p <= 0:
            continue
        px_, py_ = (W_ + 4) / 2 + uu * R, (H_ + 4) / 2 + vv * R
        K.disc(rgb, px_, py_ + 4, 16 * p * u, (200, 215, 240), 0.6 * p)
        K.icon_at_col(rgb, 'pin', px_, py_ - 14 * p * u, 44 * u * (0.7 + 0.3 * p), ELECTRIC, p)
    draw_el(dst, rgb, al, cx, cy, st, 8.0, t)
    return W_, H_


def el_progress(dst, t, sp, cx, cy, u, aw, ah, t_in, t_out):
    """A progress card: an icon, a label, a bar that fills on its words and a tick when it is reached."""
    W_, H_ = int(fitw(880 * u, aw * 0.92)), int(250 * u)
    st = glide(t, t_in, t_out)
    if st is None:
        return W_, H_
    rgb, al = card_sprite(W_, H_, 36 * u)
    chip_on(rgb, 2 + 80 * u, 2 + H_ / 2, 76 * u, sp.get('icon', 'play'), (CORN, ELECTRIC))
    text_at(rgb, str(sp.get('label', '')), 32 * u, 2 + 140 * u, 2 + H_ * 0.35, NAVY, F_HEAD)
    f0 = float(sp.get('t_fill', t_in + 0.3))
    f1 = float(sp.get('fill_end', f0 + 1.8))
    progress(rgb, 2 + 140 * u, 2 + H_ * 0.6, W_ - 290 * u, 20 * u, ease_io_sine(clamp((t - f0) / max(0.3, f1 - f0))), ELECTRIC)
    td = sp.get('t_done')
    done = sstep(float(td), float(td) + 0.3, t) if td is not None else 0.0
    chip_on(rgb, 2 + W_ - 80 * u, 2 + H_ / 2, 78 * u, 'check' if done > 0.5 else sp.get('end_icon', 'flag'),
            (CORN, ELECTRIC) if done < 0.5 else (SKY, CORN))
    draw_el(dst, rgb, al, cx, cy, st, 9.0, t)
    return W_, H_


KINDS = {'card': el_card, 'duo': el_duo, 'tiles': el_tiles, 'rows': el_rows, 'road': el_road, 'gauge': el_gauge, 'time': el_time,
         'stars': el_stars, 'hero': el_hero, 'search': el_search, 'notify': el_notify, 'compare': el_compare, 'flow': el_flow,
         'counter': el_counter, 'thumbs': el_thumbs, 'globe': el_globe, 'progress': el_progress}

CATALOG = [
    ('card', 'one thing, a statement, a result: a big icon card; "badge" pops on its corner on a word ("x" = wrong, "check" = right); "sparkle" adds stars',
     '{"kind": "card", "icon": "trophy", "label": "Guul", "t": "@guul", "sparkle": "@guul+0.4"}'),
    ('duo', 'two things side by side (this vs that); the badge goes on the first',
     '{"kind": "duo", "a": ["compass", "Jihada", "@jihada"], "b": ["gauge", "Degdeg", "@degdega"], "badge": ["crown", "@muhiimsan"]}'),
    ('tiles', '2-4 things in a row or a 2x2 grid (goals, wants, parts)',
     '{"kind": "tiles", "items": [{"icon": "wallet", "label": "Hanti", "t": "@hanti"}, {"icon": "star", "label": "Sumcad", "t": "@sumcad"}]}'),
    ('rows', '2-5 list rows (a list, steps, options); "mark": "bolt" / "check" / "x" on the right',
     '{"kind": "rows", "items": [{"icon": "trophy", "label": "Guul", "t": "@guul"}, {"icon": "coins", "label": "Lacag", "t": "@lacag"}], "mark": "bolt"}'),
    ('road', 'a way, a journey, a goal: a road to the horizon, a person walks it ("pace": "fast" / "slow"), the goal flag pops; "badge": ["x" or "check", t]',
     '{"kind": "road", "t": "@dariiq", "t_walk": "@socdo", "walk_end": "@gaaro", "t_flag": "@hiigsanayo"}'),
    ('gauge', 'speed, wanting it fast, pressure: a gauge whose needle swings up on the word',
     '{"kind": "gauge", "t": "@rabo", "t_go": "@degdeg", "level": 0.94}'),
    ('time', 'time, patience, waiting: an hourglass card whose bar fills slowly',
     '{"kind": "time", "t": "@waqti", "t_fill": "@waqti", "fill_end": "@sabar"}'),
    ('stars', 'good things, quality, a rating: three stars arrive one by one',
     '{"kind": "stars", "t": "@wanaagsan"}'),
    ('hero', 'one number or one short word, huge (Inter Display); best on the accent or dark theme',
     '{"kind": "hero", "text": "20+", "t": "@labatameeyada"}'),
    ('search', 'a question people ask: a search pill types it, a cursor taps send',
     '{"kind": "search", "text": "Goorma ayaan gaarayaa?", "t": "@goorma"}'),
    ('notify', 'a message, an email, a notification drops in',
     '{"kind": "notify", "name": "Email cusub", "when": "hadda", "msg": "Fariin ayaa kuu timid", "t": "@emails"}'),
    ('compare', 'the wrong way against the right way: two rows, x and tick (the right one lights up)',
     '{"kind": "compare", "rows": [["x", "Jid qaldan", "Degdeg"], ["check", "Jid sax", "Tartiib"]], "t": "@qaldan", "t2": "@saxda"}'),
    ('flow', 'one thing leads to / becomes another: two label cards and an arrow',
     '{"kind": "flow", "a": ["", "Google", "@google"], "b": ["play", "YouTube", "@youtube"]}'),
    ('counter', 'a number that counts up with a label (views, money, people)',
     '{"kind": "counter", "value": "10,000", "label": "views", "t": "@10,000"}'),
    ('thumbs', 'videos, content, uploads: a fan of three video thumbnails',
     '{"kind": "thumbs", "t": "@content"}'),
    ('globe', 'countries, the world, everywhere: a globe card, pins drop on their words',
     '{"kind": "globe", "t": "@wadamada", "pins": ["@waddamo", "@daray"]}'),
    ('progress', 'progress toward a target: a bar fills, a tick when it is reached',
     '{"kind": "progress", "icon": "play", "label": "Views", "t": "@views", "fill_end": "@furmayay", "t_done": "@furmayay"}'),
]
