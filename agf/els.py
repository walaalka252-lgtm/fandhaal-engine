"""The elements: each one is a picture of what is said, built from white cards, iOS-26 glass, line icons and one clear
sentence in the speaker's words. Every part arrives softly (fade + rise + gentle scale, staggered) and leaves the same way.

Graphics elements (layouts side / paper): compass, route, gauge, people, tiles, stamp, warn, photo, idea, clock, steps,
long, card, compare.  Beside the speaker (layout full): card, compare, routecard."""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw
from .kit import *

ICONS = ['compass', 'bulb', 'bolt', 'check', 'x', 'warning', 'flag', 'pin', 'person', 'coins', 'trophy', 'book',
         'briefcase', 'star', 'badge', 'crown', 'clock', 'fork', 'wallet', 'arrow', 'down', 'ff', 'dot']


class El:
    kind = ''
    full_ok = False        # may be used in the full layout (beside the speaker)
    graphic_ok = True      # may be used in the side / paper layouts
    def __init__(self, spec, at, end):
        self.s = spec
        self.at, self.end = float(at), float(end)
        self.t_out = self.end - 0.32

    def tm(self, key, default):
        v = self.s.get(key)
        return float(v) if isinstance(v, (int, float)) else float(default)

    def txt(self, key, default=''):
        v = self.s.get(key, default)
        return '' if v is None else str(v)

    def pair(self, key, default=('', '')):
        v = self.s.get(key) or default
        if isinstance(v, str):
            return v, ''
        return (str(v[0]) if len(v) > 0 else ''), (str(v[1]) if len(v) > 1 and v[1] else '')


def card_at(dst, g, u, v, w, h, t, t0, t_out, icon_name, title, sub, chip_bg=INK, glassy=False):
    """Info card in unit coordinates; widened (never narrowed) to fit its text."""
    if not title:
        return
    W = max(g.S(w), info_w(g.S(h), title, sub or None))
    x, y = g.P(u, v)
    info_card(dst, x, y, W, g.S(h), t, t0, t_out, icon_name, title, sub or None, glassy=glassy, chip_bg=chip_bg)


# ---------------------------------------------------------------- graphics elements
class Compass(El):
    kind = 'compass'
    def draw(self, dst, L, t):
        g = G(L, t, (1.30, 1.56))
        at, to = self.at, self.t_out
        cx, cy = g.P(0, -0.21)
        rs = ap(t, at + 0.15, to, dur=0.8, rise=0, sc0=0.9)
        if rs:
            a, _, s = rs
            for rr in (0.505, 0.565):
                ring(dst, cx, cy, g.S(rr) * s, max(1.2, g.S(0.004)), INK, 0.12 * a)
            for k in range(48):
                an = math.radians(k * 7.5)
                r1, r2 = g.S(0.47) * s, g.S(0.495 if k % 6 else 0.525) * s
                stroke(dst, [(cx + r1 * math.cos(an), cy + r1 * math.sin(an)), (cx + r2 * math.cos(an), cy + r2 * math.sin(an))],
                       max(1.5, g.S(0.006)), INK, opacity=0.35 * a, ss=2)
        st = ap(t, at + 0.30, to, dur=0.7, rise=0, sc0=0.88)
        t_goal = self.tm('t_goal', at + 2.0)
        if st:
            a, _, s = st
            R = g.S(0.44) * s
            glass_circle(dst, cx, cy, R, mag=1.30, tint=0.18, shadow=0.14, opacity=a)
            disc(dst, cx, cy - R * 0.80 - g.S(0.005), g.S(0.016), ORANGE, a)
            ta = math.radians(-48)
            fx, fy = cx + g.S(0.27) * math.cos(ta) * s, cy + g.S(0.27) * math.sin(ta) * s
            fa = ap(t, at + 0.6, to, dur=0.5, rise=0, sc0=0.6)
            if fa:
                icon_at(dst, 'flag', fx + g.S(0.02), fy - g.S(0.02), g.S(0.10) * fa[2], ORANGE, 1.0, fa[0])
            if t > t_goal:
                q = clamp((t - t_goal) / 0.8)
                ring(dst, fx, fy, g.S(0.05 + 0.08 * ease_out_cubic(q)), max(2, g.S(0.008)), ORANGE, (1 - q) * a)
            ang = -200 + 152 * ease_io_cubic((t - at - 0.6) / 1.1) + 2.0 * math.sin(t * 1.6) * clamp(t - at - 1.8)
            an = math.radians(ang)
            L1, W1 = g.S(0.25) * s, g.S(0.045) * s
            tip = (cx + L1 * math.cos(an), cy + L1 * math.sin(an))
            tail = (cx - L1 * 0.55 * math.cos(an), cy - L1 * 0.55 * math.sin(an))
            px_, py_ = -math.sin(an) * W1, math.cos(an) * W1
            pts = [tip, (cx + px_, cy + py_), tail, (cx - px_, cy - py_)]
            x0, y0 = int(min(p[0] for p in pts)) - 4, int(min(p[1] for p in pts)) - 4
            x1, y1 = int(max(p[0] for p in pts)) + 5, int(max(p[1] for p in pts)) + 5
            im = Image.new('L', ((x1 - x0) * 3, (y1 - y0) * 3), 0)
            ImageDraw.Draw(im).polygon([((p[0] - x0) * 3, (p[1] - y0) * 3) for p in pts], fill=255)
            al = cv2.resize(np.asarray(im, np.float32) / 255, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
            fill(dst, al, INK, x0, y0, a)
            disc(dst, cx, cy, g.S(0.028) * s, WHITE, a)
            ring(dst, cx, cy, g.S(0.028) * s, max(1.5, g.S(0.007)), INK, a)
            goal = self.txt('goal')
            if goal:
                lx, ly = cx + g.S(0.60) * math.cos(ta), cy + g.S(0.60) * math.sin(ta)
                label(dst, goal, g.S(0.055), lx - g.S(0.02), ly - g.S(0.05), t, t_goal, to, ORANGE, F_UI_B, 'center')
        title, sub = self.pair('card')
        card_at(dst, g, 0, 0.60, 1.28, 0.30, t, self.tm('t_card', at + 2.4), to, self.txt('icon', 'compass'), title, sub)


class Route(El):
    kind = 'route'
    def draw(self, dst, L, t):
        g = G(L, t, (1.56, 1.20))
        at, to = self.at, self.t_out
        st = ap(t, at + 0.05, to, dur=0.7, rise=30)
        if st is None:
            return
        a, dy, s = st
        cw, ch = g.S(1.52) * s, g.S(0.92) * s
        cx, cy = g.P(0, -0.12)
        cy += dy
        surface(dst, cx, cy, cw, ch, g.S(0.07), a)
        dg = dot_grid(max(8, int(cw * 0.92)), max(8, int(ch * 0.86)), max(10, int(g.S(0.06))), r=max(1.0, g.S(0.006)))
        fill(dst, dg, MUTED, int(cx - cw * 0.46), int(cy - ch * 0.43), 0.40 * a)
        def Q(u, v): return (cx + g.S(u) * s, cy + g.S(v) * s)
        p = [Q(-0.58, 0.28), Q(-0.25, 0.42), Q(-0.30, -0.16), Q(0.02, -0.04)]
        q = [Q(0.02, -0.04), Q(0.30, 0.08), Q(0.22, -0.36), Q(0.52, -0.22)]
        pts = np.vstack([bezier(*p), bezier(*q)[1:]])
        t_draw = self.tm('t_draw', at + 0.6)
        stroke(dst, pts, max(3, g.S(0.022)), INK, ease_io_sine((t - t_draw) / 1.9), a)
        sx, sy = Q(-0.58, 0.28)
        disc(dst, sx, sy, g.S(0.034), INK, a)
        if self.txt('start'):
            label(dst, self.txt('start'), g.S(0.058), sx, sy + g.S(0.085), t, at + 0.5, to, INK, F_UI_B, 'center', a)
        t_goal = self.tm('t_goal', t_draw + 1.6)
        fa = ap(t, t_goal, to, dur=0.5, rise=12, sc0=0.7)
        ex, ey = Q(0.52, -0.22)
        if fa:
            icon_at(dst, 'pin', ex, ey - g.S(0.07) + fa[1], g.S(0.16) * fa[2], ORANGE, 1.0, fa[0])
            if self.txt('goal'):
                label(dst, self.txt('goal'), g.S(0.058), ex - g.S(0.11), ey - g.S(0.07), t, t_goal + 0.15, to, INK, F_UI_B, 'right', a)
        t_walk = self.tm('t_walk', t_draw + 2.0)
        if t > t_walk - 0.15:
            wf = ease_io_sine((t - t_walk) / max(0.8, min(3.0, self.end - t_walk - 0.4)))
            wx, wy = path_point(pts, wf * 0.985)
            wa = ap(t, t_walk - 0.15, to, dur=0.5, rise=0, sc0=0.7)
            if wa:
                glass_circle(dst, wx, wy, g.S(0.075) * wa[2], mag=1.35, tint=0.25, shadow=0.16, opacity=wa[0])
                icon_at(dst, 'person', wx, wy + g.S(0.004), g.S(0.085), INK, 1.0, wa[0])
        if self.txt('caption'):
            lx, ly = g.P(0, 0.52)
            label(dst, self.txt('caption'), g.S(0.062), lx, ly, t, self.tm('t_caption', t_goal + 0.8), to, INK, F_UI, 'center')


class Gauge(El):
    kind = 'gauge'
    def draw(self, dst, L, t):
        g = G(L, t, (1.42, 1.20))
        at, to = self.at, self.t_out
        st = ap(t, at, to, dur=0.7, rise=30)
        if st is None:
            return
        a, dy, s = st
        cx, cy = g.P(0, 0.14)
        cy += dy
        cw, ch = g.S(1.30) * s, g.S(0.78) * s
        surface(dst, cx, cy, cw, ch, g.S(0.08), a)
        R = g.S(0.38) * s
        gy = cy + g.S(0.16)
        arc(dst, cx, gy, R, g.S(0.05), 180, 360, INK, 0.10 * a)
        target = 0.96 if self.txt('mode', 'fast') != 'slow' else 0.18
        v = ease_io_cubic((t - self.tm('t_go', at + 0.5)) / 1.0) * target
        arc(dst, cx, gy, R, g.S(0.05), 180, 180 + 180 * v, ORANGE, a)
        for k in range(11):
            an = math.radians(180 + k * 18)
            r1, r2 = R - g.S(0.07), R - g.S(0.10 if k % 5 else 0.12)
            stroke(dst, [(cx + r1 * math.cos(an), gy + r1 * math.sin(an)), (cx + r2 * math.cos(an), gy + r2 * math.sin(an))],
                   max(1.5, g.S(0.009)), INK, opacity=0.55 * a, ss=2)
        an = math.radians(180 + 180 * v)
        stroke(dst, [(cx, gy), (cx + (R - g.S(0.12)) * math.cos(an), gy + (R - g.S(0.12)) * math.sin(an))], max(3, g.S(0.022)), INK, 1.0, a)
        disc(dst, cx, gy, g.S(0.04), INK, a)
        label(dst, self.txt('left', 'Tartiib'), g.S(0.05), cx - R, gy + g.S(0.07), t, at + 0.25, to,
              ORANGE if target < 0.5 else MUTED, F_UI_B if target < 0.5 else F_UI, 'center')
        label(dst, self.txt('right', 'Degdeg'), g.S(0.05), cx + R, gy + g.S(0.07), t, at + 0.35, to,
              ORANGE if target >= 0.5 else MUTED, F_UI_B if target >= 0.5 else F_UI, 'center')
        if self.txt('title'):
            label(dst, self.txt('title'), g.S(0.05), cx, cy - ch / 2 + g.S(0.08), t, at + 0.3, to, INK, F_UI, 'center')
        title, sub = self.pair('card')
        card_at(dst, g, 0, -0.42, 1.22, 0.28, t, self.tm('t_card', at + 2.2), to, self.txt('card_icon', 'warning'), title, sub, chip_bg=ORANGE)


class People(El):
    kind = 'people'
    def draw(self, dst, L, t):
        g = G(L, t, (1.66, 0.96))
        at, to = self.at, self.t_out
        ages = [str(x) for x in (self.s.get('ages') or [])][:5]
        n = len(ages) if ages else int(self.s.get('count', 5))
        n = max(2, min(5, n))
        mid = (n - 1) / 2
        for k in range(n):
            st = ap(t, at + 0.10 + k * 0.10, to, dur=0.6, rise=18, sc0=0.8)
            if st is None:
                continue
            a, dy, s = st
            big = 1.18 if abs(k - mid) < 0.6 else 1.0
            x, y = g.P((k - mid) * 0.32, -0.16 - (0.03 if big > 1 else 0))
            y += dy
            glass_circle(dst, x, y, g.S(0.13) * big * s, mag=1.3, tint=0.30, shadow=0.14, opacity=a)
            icon_at(dst, 'person', x, y, g.S(0.145) * big, INK, 1.0, a)
            if ages:
                label(dst, ages[k], g.S(0.06), x, y + g.S(0.22), t, at + 0.25 + k * 0.10, to, INK, F_UI_B, 'center')
        la = ap(t, at + 0.6, to)
        if la:
            stroke(dst, [g.P(-0.78, 0.17), g.P(0.78, 0.17)], max(2, g.S(0.008)), INK, ease_io_sine((t - at - 0.6) / 0.8), 0.3 * la[0])
        if self.txt('caption'):
            lx, ly = g.P(0, 0.30)
            label(dst, self.txt('caption'), g.S(0.058), lx, ly, t, self.tm('t_caption', at + 0.8), to, INK, F_UI, 'center')
        if self.txt('sub'):
            lx, ly = g.P(0, 0.40)
            label(dst, self.txt('sub'), g.S(0.052), lx, ly, t, self.tm('t_sub', at + 1.6), to, ORANGE, F_UI_B, 'center')


class Tiles(El):
    kind = 'tiles'
    def draw(self, dst, L, t):
        items = (self.s.get('items') or [])[:4]
        if not items:
            return
        g = G(L, t, (1.50, 1.36) if len(items) > 2 else (1.50, 0.95))
        to = self.t_out
        times = [self.tm_item(it, k) for k, it in enumerate(items)]
        act = -1
        for k, tk in enumerate(times):
            if t >= tk:
                act = k
        tw, th, gap = 0.70, 0.50, 0.05
        hi = bool(self.s.get('highlight'))
        badge = self.s.get('badge')
        y_top = -0.10 if len(items) > 2 else -0.22
        for k, it in enumerate(items):
            r, c = divmod(k, 2)
            ncol = 2 if len(items) > 1 else 1
            x, y = g.P((c - (ncol - 1) / 2) * (tw + gap), y_top + (r - (0.5 if len(items) > 2 else 0)) * (th + gap))
            st = ap(t, times[k], to, dur=0.6, rise=20, sc0=0.9)
            if st is None:
                continue
            a, dy, s = st
            y += dy
            w_, h_ = g.S(tw) * s, g.S(th) * s
            surface(dst, x, y, w_, h_, g.S(0.07), a)
            colr = ORANGE if (hi and k == act) else INK
            icon_at(dst, it.get('icon', 'star'), x, y - h_ * 0.12, h_ * 0.40, colr, 1.0, a)
            label(dst, str(it.get('label', '')), g.S(0.075), x, y + h_ * 0.29, t, times[k] + 0.12, to, INK, F_UI, 'center')
            if badge:
                ba = ap(t, times[k] + 0.2, to, dur=0.4, rise=0, sc0=0.6)
                if ba:
                    bx, by = x + w_ / 2 - g.S(0.07), y - h_ / 2 + g.S(0.07)
                    disc(dst, bx, by, g.S(0.042) * ba[2], ORANGE, ba[0])
                    icon_at(dst, badge, bx, by, g.S(0.05), WHITE, 1.0, ba[0])
            if k == act and a > 0.9:
                rrect_stroke(dst, x, y, w_ + g.S(0.04), h_ + g.S(0.04), g.S(0.09), max(2.5, g.S(0.011)), ORANGE if hi else INK,
                             ease_io_sine((t - times[k] - 0.1) / 0.6))
        lx, ly = g.P(0, 0.60 if len(items) > 2 else 0.36)
        if self.txt('caption'):
            label(dst, self.txt('caption'), g.S(0.064), lx, ly, t, self.tm('t_caption', times[0] + 0.2), to, INK, F_UI, 'center')
        elif self.txt('pill'):
            pill(dst, lx, ly, self.txt('pill'), max(18, int(g.S(0.062))), t, self.tm('t_pill', times[0] + 0.1), to, self.txt('pill_icon', 'flag'))

    def tm_item(self, it, k):
        v = it.get('t')
        return float(v) if isinstance(v, (int, float)) else self.at + 0.2 + 0.6 * k


class Stamp(El):
    kind = 'stamp'
    def draw(self, dst, L, t):
        g = G(L, t, (1.30, 1.14))
        at, to = self.at, self.t_out
        st = ap(t, at + 0.1, to, dur=0.6, rise=20, sc0=0.9)
        if st:
            a, dy, s = st
            x, y = g.P(0, -0.17)
            y += dy
            surface(dst, x, y, g.S(0.62) * s, g.S(0.62) * s, g.S(0.12), a)
            icon_at(dst, self.txt('icon', 'coins'), x, y, g.S(0.32), INK, 1.0, a)
            t_x = self.tm('t_x', at + 1.2)
            d = g.S(0.34)
            stroke(dst, [(x - d, y - d), (x + d, y + d)], max(4, g.S(0.04)), ORANGE, ease_io_sine((t - t_x) / 0.35), a)
            stroke(dst, [(x + d, y - d), (x - d, y + d)], max(4, g.S(0.04)), ORANGE, ease_io_sine((t - t_x - 0.25) / 0.35), a)
        title, sub = self.pair('card')
        card_at(dst, g, 0, 0.40, 1.22, 0.30, t, self.tm('t_card', at + 0.4), to, self.txt('icon', 'coins'), title, sub, chip_bg=ORANGE)


class Warn(El):
    kind = 'warn'
    def draw(self, dst, L, t):
        g = G(L, t, (1.30, 1.20))
        at, to = self.at, self.t_out
        x, y = g.P(0, -0.22)
        st = ap(t, at + 0.1, to, dur=0.6, rise=-30, sc0=0.9)
        if st:
            a, dy, s = st
            surface(dst, x, y + dy, g.S(0.56) * s, g.S(0.56) * s, g.S(0.12), a)
            icon_at(dst, self.txt('icon', 'warning'), x, y + dy - g.S(0.01), g.S(0.30), INK, 1.0, a)
        t_arrow = self.tm('t_arrow', at + 1.0)
        da = ap(t, t_arrow, to, dur=0.5, rise=-16, sc0=0.8)
        if da:
            q = t - t_arrow
            bob = math.sin(q * 3.0) * g.S(0.015) * math.exp(-q * 0.8)
            icon_at(dst, 'down', x, y + g.S(0.38) + da[1] + bob, g.S(0.13), ORANGE, 1.0, da[0])
        title, sub = self.pair('card')
        card_at(dst, g, 0, 0.44, 1.22, 0.30, t, self.tm('t_card', at + 0.7), to, self.txt('icon', 'warning'), title, sub)


class Photo(El):
    kind = 'photo'
    def draw(self, dst, L, t):
        g = G(L, t, (1.52, 1.02))
        at, to = self.at, self.t_out
        st = ap(t, at, to, dur=0.7, rise=26, sc0=0.95)
        if st is None:
            return
        a, dy, s = st
        cw, ch = g.S(1.50), g.S(0.98)
        cx, cy = g.P(0, 0)
        cy += dy
        key = (int(cw), int(ch))
        if getattr(self, '_k', None) != key:
            self._k = key
            self._ph = cv2.resize(road_photo(), key, interpolation=cv2.INTER_AREA)
            self._al = rrect_alpha(0, 0, key[0], key[1], key[0] / 2, key[1] / 2, key[0], key[1], g.S(0.07))
        soft_shadow(dst, self._al, int(cx - cw / 2), int(cy - ch / 2), dy=g.S(0.03), sigma=g.S(0.05), k=0.12 * a)
        paste(dst, self._ph, self._al, int(cx - cw / 2), int(cy - ch / 2), a)
        f = ease_io_sine((t - at - 0.9) / max(1.5, self.end - at - 1.2))
        hz = cy - ch / 2 + ch * 0.50
        py = lerp(cy + ch * 0.36, hz + ch * 0.06, f)
        sc = lerp(1.0, 0.35, f)
        disc(dst, cx, py, g.S(0.03) * sc, WHITE, a)
        ring(dst, cx, py, g.S(0.03) * sc, max(1.5, g.S(0.006)), INK, a)
        chip_txt = self.txt('chip')
        if chip_txt:
            t_chip = self.tm('t_chip', at + 0.8)
            bs = ap(t, t_chip, to, dur=0.6, rise=18, sc0=0.92)
            if bs:
                ba, bdy, bsc = bs
                bx, by = cx, cy - ch * 0.33 + bdy
                bw, bh = cw * 0.86 * bsc, g.S(0.19) * bsc
                glass_rrect(dst, bx, by, bw, bh, bh / 2, mag=1.25, tint=0.66, shadow=0.14, opacity=ba)
                chip(dst, bx - bw / 2 + bh * 0.55, by, bh * 0.62, 'check', ORANGE, WHITE, ba)
                label(dst, chip_txt, bh * 0.32, bx - bw / 2 + bh * 1.0, by, t, t_chip + 0.12, to, INK, F_UI)
                if self.txt('tag'):
                    label(dst, self.txt('tag'), bh * 0.27, bx + bw / 2 - bh * 0.45, by, t, self.tm('t_tag', t_chip + 1.5), to, ORANGE, F_UI_B, 'right')


class Idea(El):
    kind = 'idea'
    def draw(self, dst, L, t):
        g = G(L, t, (1.36, 1.20))
        at, to = self.at, self.t_out
        x, y = g.P(0, -0.16)
        st = ap(t, at + 0.1, to, dur=0.7, rise=0, sc0=0.85)
        if st:
            a, _, s = st
            glass_circle(dst, x, y, g.S(0.30) * s, mag=1.3, tint=0.26, shadow=0.14, opacity=a)
            icon_at(dst, self.txt('icon', 'bulb'), x, y, g.S(0.27), INK, 1.0, a)
            f = ease_out_cubic((t - at - 0.5) / 0.7)
            if f > 0:
                for k in range(8):
                    an = math.radians(-90 + k * 45)
                    r1, r2 = g.S(0.36), g.S(0.36 + 0.08 * f)
                    stroke(dst, [(x + r1 * math.cos(an), y + r1 * math.sin(an)), (x + r2 * math.cos(an), y + r2 * math.sin(an))],
                           max(2.5, g.S(0.015)), ORANGE if k % 2 == 0 else INK, 1.0, 0.9 * a)
        title, sub = self.pair('card')
        card_at(dst, g, 0, 0.44, 1.30, 0.30, t, self.tm('t_card', at + 0.9), to, self.txt('icon', 'bulb'), title, sub)


class Clock(El):
    kind = 'clock'
    def draw(self, dst, L, t):
        g = G(L, t, (1.20, 1.38))
        at, to = self.at, self.t_out
        x, y = g.P(0, -0.16)
        st = ap(t, at + 0.1, to, dur=0.7, rise=0, sc0=0.88)
        if st:
            a, _, s = st
            R = g.S(0.42) * s
            arc(dst, x, y, R + g.S(0.07), g.S(0.035), 0, 360, INK, 0.08 * a)
            fr = ease_io_sine((t - at - 0.3) / max(1.0, self.end - at - 0.6))
            arc(dst, x, y, R + g.S(0.07), g.S(0.035), -90, -90 + 360 * fr, ORANGE, a)
            glass_circle(dst, x, y, R, mag=1.15, tint=0.30, shadow=0.14, opacity=a)
            for k in range(12):
                an = math.radians(k * 30)
                r1, r2 = R * 0.82, R * (0.70 if k % 3 == 0 else 0.76)
                stroke(dst, [(x + r1 * math.cos(an), y + r1 * math.sin(an)), (x + r2 * math.cos(an), y + r2 * math.sin(an))],
                       max(2, g.S(0.012)), INK, opacity=0.8 * a, ss=2)
            am = math.radians(-90 + (t - at) * 70)
            ah = math.radians(-90 + 120 + (t - at) * 6)
            stroke(dst, [(x, y), (x + R * 0.58 * math.cos(am), y + R * 0.58 * math.sin(am))], max(2.5, g.S(0.016)), INK, 1.0, a)
            stroke(dst, [(x, y), (x + R * 0.40 * math.cos(ah), y + R * 0.40 * math.sin(ah))], max(3.5, g.S(0.024)), INK, 1.0, a)
            disc(dst, x, y, g.S(0.025), ORANGE, a)
        lines = [str(l) for l in (self.s.get('lines') or [])][:2]
        t_pill = self.tm('t_pill', 1e9) if self.txt('pill') else 1e9
        line_out = min(to, t_pill - 0.3)
        t_lines = self.tm('t_lines', at + 0.4)
        for k, ln in enumerate(lines):
            lx, ly = g.P(0, 0.47 + 0.10 * k)
            label(dst, ln, g.S(0.068), lx, ly, t, t_lines + 0.12 * k, line_out, INK if k == 0 else MUTED, F_UI, 'center')
        if self.txt('pill'):
            lx, ly = g.P(0, 0.52)
            pill(dst, lx, ly, self.txt('pill'), max(18, int(g.S(0.07))), t, t_pill, to, 'clock')


class Steps(El):
    kind = 'steps'
    def draw(self, dst, L, t):
        g = G(L, t, (1.50, 0.86))
        at, to = self.at, self.t_out
        st = ap(t, at, to, dur=0.7, rise=26, sc0=0.95)
        if st is None:
            return
        a, dy, s = st
        steps = [str(x) for x in (self.s.get('steps') or ['Bilow', 'Dadaal', 'Sabar', 'Waqti', 'Guul'])][:5]
        n = max(2, len(steps))
        cx, cy = g.P(0, 0)
        cy += dy
        cw, ch = g.S(1.46), g.S(0.76)
        surface(dst, cx, cy, cw, ch, g.S(0.08), a)
        if self.txt('title'):
            label(dst, self.txt('title'), g.S(0.085), cx - cw * 0.40, cy - ch * 0.27, t, at + 0.15, to, INK, F_UI_B)
        t_fill = self.tm('t_fill', at + 0.5)
        dur = float(self.s.get('dur') or max(1.2, self.end - t_fill - 0.8))
        f = ease_io_sine((t - t_fill) / dur)
        tx0, tx1 = cx - cw * 0.40, cx + cw * 0.40
        ty = cy + ch * 0.06
        stroke(dst, [(tx0, ty), (tx1, ty)], max(6, g.S(0.05)), INK, 1.0, 0.10 * a)
        if f > 0:
            stroke(dst, [(tx0, ty), (lerp(tx0, tx1, f), ty)], max(6, g.S(0.05)), ORANGE, 1.0, a)
        for k in range(len(steps)):
            mx = lerp(tx0, tx1, k / (n - 1))
            on = f >= k / (n - 1) - 1e-3
            disc(dst, mx, ty, g.S(0.036), ORANGE if on else WHITE, a)
            ring(dst, mx, ty, g.S(0.036), max(1.5, g.S(0.008)), INK, 0.9 * a)
            label(dst, steps[k], g.S(0.05), mx, ty + g.S(0.11), t, at + 0.25 + 0.06 * k, to, INK if on else MUTED, F_UI, 'center')
        cs = ap(t, t_fill + dur + 0.05, to, dur=0.5, rise=0, sc0=0.6)
        if cs:
            chip(dst, cx + cw * 0.37, cy - ch * 0.27, g.S(0.13) * cs[2], 'check', ORANGE, WHITE, cs[0])


class Long(El):
    kind = 'long'
    CTRL = [(-0.62, 0.30), (-0.40, 0.34), (-0.36, -0.06), (-0.12, -0.10), (0.10, -0.14), (0.02, 0.28), (0.26, 0.26),
            (0.50, 0.24), (0.36, -0.30), (0.60, -0.30)]
    def draw(self, dst, L, t):
        g = G(L, t, (1.56, 1.20))
        at, to = self.at, self.t_out
        st = ap(t, at + 0.05, to, dur=0.7, rise=26, sc0=0.95)
        if st is None:
            return
        a, dy, s = st
        cw, ch = g.S(1.52), g.S(0.92)
        cx, cy = g.P(0, -0.13)
        cy += dy
        surface(dst, cx, cy, cw, ch, g.S(0.07), a)
        dg = dot_grid(int(cw * 0.92), int(ch * 0.86), max(10, int(g.S(0.06))), r=max(1.0, g.S(0.006)))
        fill(dst, dg, MUTED, int(cx - cw * 0.46), int(cy - ch * 0.43), 0.40 * a)
        if not hasattr(self, '_rel'):
            P = [np.array(c) for c in self.CTRL]
            self._rel = np.vstack([bezier(*P[k:k + 4], n=40) for k in range(0, len(P) - 3, 3)])
        pts = np.array([(cx + g.S(u), cy + g.S(v)) for u, v in self._rel])
        t_draw = self.tm('t_draw', at + 0.4)
        dur = float(self.s.get('dur') or max(1.5, min(3.6, self.end - t_draw - 1.0)))
        f = ease_io_sine((t - t_draw) / dur)
        stroke(dst, pts, max(3, g.S(0.02)), INK, f, a)
        labels = [str(x) for x in (self.s.get('labels') or [])][:4]
        marks = [k / max(1, len(labels)) for k in range(len(labels))] if labels else [0.0, 0.25, 0.5, 0.75]
        for k, m in enumerate(marks):
            p = path_point(pts, m)
            sa = ap(t, t_draw - 0.05 + dur * m, to, dur=0.4, rise=0, sc0=0.6)
            if sa is None:
                continue
            disc(dst, p[0], p[1], g.S(0.03) * sa[2], ORANGE if f >= m else WHITE, sa[0])
            ring(dst, p[0], p[1], g.S(0.03) * sa[2], max(1.5, g.S(0.007)), INK, sa[0])
            if labels:
                label(dst, labels[k], g.S(0.048), p[0], p[1] - g.S(0.075), t, t_draw + dur * m, to, MUTED, F_UI, 'center')
        t_goal = self.tm('t_goal', t_draw + dur)
        fa = ap(t, t_goal, to, dur=0.5, rise=10, sc0=0.7)
        if fa:
            ex, ey = pts[-1]
            icon_at(dst, 'flag', ex + g.S(0.03), ey - g.S(0.07) + fa[1], g.S(0.15) * fa[2], ORANGE, 1.0, fa[0])
            if self.txt('goal'):
                label(dst, self.txt('goal'), g.S(0.058), ex - g.S(0.07), ey - g.S(0.10), t, t_goal + 0.1, to, INK, F_UI_B, 'right')
        if self.txt('pill'):
            lx, ly = g.P(0, 0.52)
            pill(dst, lx, ly, self.txt('pill'), max(18, int(g.S(0.062))), t, self.tm('t_pill', t_draw + 1.2), to, self.txt('pill_icon', 'check'))


class Card(El):
    """One clear sentence on a card. In side / paper: big, centred. In full: a glass card beside the speaker's shoulder."""
    kind = 'card'
    full_ok = True
    def draw(self, dst, L, t):
        g = G(L, t, (1.40, 0.60))
        title, sub = self.txt('title'), self.txt('sub')
        x, y = g.P(0, 0)
        h = g.S(0.34)
        w = max(g.S(1.30), info_w(h, title, sub or None))
        w = min(w, L.vis[2])
        info_card(dst, x, y, w, h, t, self.tm('t', self.at + 0.1), self.t_out, self.txt('icon', 'check'), title, sub or None,
                  chip_bg=ORANGE if self.s.get('accent') else INK)

    def size_full(self, h):
        return info_w(h, self.txt('title'), self.txt('sub') or None), h

    def draw_full(self, dst, cx, cy, w, h, t):
        info_card(dst, cx, cy, w, h, t, self.tm('t', self.at + 0.05), self.end - 0.40, self.txt('icon', 'check'),
                  self.txt('title'), self.txt('sub') or None, glassy=True, tint=0.82,
                  chip_bg=ORANGE if (self.s.get('accent') or self.txt('icon') in ('bolt', 'x', 'warning')) else INK)


class Compare(El):
    """Two rows: the wrong way (orange ✕) and the right way (✓)."""
    kind = 'compare'
    full_ok = True
    def rows(self):
        rows = self.s.get('rows') or [['x', 'Jid qaldan', 'Degdeg'], ['check', 'Jid sax', 'Tartiib']]
        return [(str(r[0]), str(r[1]), str(r[2]) if len(r) > 2 else '') for r in rows[:2]]

    def size_full(self, h):
        h = h * 1.22
        rows = self.rows()
        a = max(T(r[1], h * 0.17, F_UI).w for r in rows)
        b = max(T(r[2], h * 0.15, F_UI_B).w for r in rows) if any(r[2] for r in rows) else 0
        return h * 0.54 + a + h * 0.40 + b + h * 0.16, h

    def draw_full(self, dst, cx, cy, w, h, t, glassy=True):
        t0, t_out = self.tm('t', self.at + 0.05), self.end - 0.40
        st = ap(t, t0, t_out)
        if st is None:
            return
        a, dy, s = st
        yy = cy + dy
        if glassy:
            glass_rrect(dst, cx, yy, w * s, h * s, h * 0.18 * s, mag=1.18, tint=0.82, shadow=0.16, opacity=a)
        else:
            surface(dst, cx, yy, w * s, h * s, h * 0.18 * s, a)
        for r, (ic, l1, l2) in enumerate(self.rows()):
            col = ORANGE if r == 0 else INK
            ry = yy + (r - 0.5) * h * 0.46
            lx = cx - w / 2 + h * 0.14
            ca = ap(t, t0 + 0.12 + 0.1 * r, t_out, dur=0.5, rise=0, sc0=0.8)
            if ca:
                chip(dst, lx + h * 0.15, ry, h * 0.30 * ca[2], ic, col, WHITE, ca[0])
            label(dst, l1, h * 0.17, lx + h * 0.40, ry, t, t0 + 0.18 + 0.1 * r, t_out, INK, F_UI)
            if l2:
                label(dst, l2, h * 0.15, cx + w / 2 - h * 0.16, ry, t, t0 + 0.26 + 0.1 * r, t_out, col if r == 0 else MUTED, F_UI_B, 'right')

    def draw(self, dst, L, t):
        g = G(L, t, (1.40, 0.70))
        w, h = self.size_full(g.S(0.36))
        x, y = g.P(0, 0)
        self.draw_full(dst, x, y, min(max(w, g.S(1.2)), L.vis[2]), h, t, glassy=False)


class RouteCard(El):
    """Beside the speaker: a small route that runs into a warning, a title and a line."""
    kind = 'routecard'
    full_ok = True
    graphic_ok = False
    def size_full(self, h):
        return h * 1.18 + max(T(self.txt('title'), h * 0.17, F_UI).w, T(self.txt('sub'), h * 0.135, F_UI_M).w) + h * 0.22, h

    def draw_full(self, dst, cx, cy, w, h, t):
        t0, t_out = self.tm('t', self.at + 0.05), self.end - 0.40
        st = ap(t, t0, t_out)
        if st is None:
            return
        a, dy, s = st
        yy = cy + dy
        glass_rrect(dst, cx, yy, w * s, h * s, h * 0.18 * s, mag=1.18, tint=0.82, shadow=0.16, opacity=a)
        x0, x1 = cx - w / 2 + h * 0.16, cx - w / 2 + h * 0.95
        y0, y1 = yy + h * 0.22, yy - h * 0.22
        pts = bezier((x0, y0), (x0 + h * 0.45, y0 + h * 0.05), (x1 - h * 0.45, y1 - h * 0.05), (x1, y1), n=40)
        stroke(dst, pts, max(3, h * 0.035), INK, ease_io_sine((t - t0 - 0.25) / 1.2), a)
        disc(dst, x0, y0, h * 0.05, INK, a)
        wa = ap(t, t0 + 1.35, t_out, dur=0.5, rise=0, sc0=0.6)
        if wa:
            chip(dst, x1, y1, h * 0.28 * wa[2], self.txt('icon', 'warning'), ORANGE, WHITE, wa[0])
        tx = cx - w / 2 + h * 1.18
        label(dst, self.txt('title'), h * 0.17, tx, yy - h * 0.13, t, t0 + 0.18, t_out, INK, F_UI)
        label(dst, self.txt('sub'), h * 0.135, tx, yy + h * 0.15, t, t0 + 0.28, t_out, MUTED, F_UI_M)

    def draw(self, dst, L, t):
        pass


KINDS = {c.kind: c for c in (Compass, Route, Gauge, People, Tiles, Stamp, Warn, Photo, Idea, Clock, Steps, Long, Card, Compare, RouteCard)}


def make(spec, at, end):
    k = (spec or {}).get('kind')
    if k not in KINDS:
        return None
    return KINDS[k](spec, at, end)


CATALOG = [
    ('compass', 'side/paper', 'direction, knowing where you are going, a goal to aim at',
     '{"kind": "compass", "goal": "Hadafkaaga", "t_goal": "@hadafkayga", "card": ["Jihada ayaa ka muhiimsan", "xawaaraha aad ku socoto"], "t_card": "@degdega"}'),
    ('route', 'side/paper', 'a person walking a road toward a goal',
     '{"kind": "route", "start": "Adiga", "goal": "Hadafka", "caption": "Qof jid ku socda oo hadaf hiigsanaya", "t_draw": "@socdo", "t_goal": "@hiigsanayo", "t_caption": "@gaaro"}'),
    ('gauge', 'side/paper', 'speed: wanting it fast (mode fast) or going slowly (mode slow), with an optional warning card',
     '{"kind": "gauge", "title": "Xawaaraha", "left": "Tartiib", "right": "Degdeg", "mode": "fast", "t_go": "@degdeg", "card": ["Inaad wax degdeg ku hesho", "Waa dhibaato weyn"], "t_card": "@nasiib"}'),
    ('people', 'side/paper', 'people, the youth, everyone, an age group',
     '{"kind": "people", "ages": ["20", "22", "25", "27", "29"], "caption": "Dhibaatada ugu weyn ee dhalinyarada maanta", "t_caption": "@dhalinyarada", "sub": "Da\'da 20–29 jir", "t_sub": "@labatameeyada"}'),
    ('tiles', 'side/paper', '2–4 things (wants, goals, a list); badge "bolt" when they want them fast, highlight for one-by-one',
     '{"kind": "tiles", "items": [{"icon": "trophy", "label": "Guul", "t": "@guul"}, {"icon": "coins", "label": "Lacag", "t": "@lacag"}], "caption": "Qof walba si degdeg ah ayuu u rabaa", "badge": "bolt"}'),
    ('stamp', 'side/paper', 'a wrong or forbidden thing: its icon gets an orange ✕, with a card that names it',
     '{"kind": "stamp", "icon": "coins", "t_x": "@xaaraan", "card": ["Kasab xaaraan", "Lacag aan xalaal ahayn"], "t_card": "@kasab"}'),
    ('warn', 'side/paper', 'a danger, falling into something bad',
     '{"kind": "warn", "t_arrow": "@dhacdid", "card": ["Waxyaabo dambi ah", "Inaad ku dhacdo"], "t_card": "@dambi"}'),
    ('photo', 'side/paper', 'the right road (a long road at golden hour) with a glass chip on it',
     '{"kind": "photo", "chip": "Dariiqa saxda", "t_chip": "@saxda", "tag": "Si tartiib ah", "t_tag": "@tartiib"}'),
    ('idea', 'side/paper', 'understand, learn, an insight',
     '{"kind": "idea", "card": ["Fahan arrintan", "Inta aad da\'yar tahay"], "t_card": "@fahamtid"}'),
    ('clock', 'side/paper', 'it takes time, patience',
     '{"kind": "clock", "lines": ["Wax walba oo wanaagsan", "waqti ayay qaataan"], "t_lines": "@waqti", "pill": "Sabar yeelo", "t_pill": "@sabar"}'),
    ('steps', 'side/paper', 'a path of steps to success, progress',
     '{"kind": "steps", "title": "Jidka guusha", "steps": ["Bilow", "Dadaal", "Sabar", "Waqti", "Guul"], "t_fill": "@rabtid"}'),
    ('long', 'side/paper', 'a long road, it takes years, the sign of the right way',
     '{"kind": "long", "labels": ["Sano 1", "Sano 2", "Sano 3", "Sano 4"], "goal": "Hadaf", "pill": "Calaamadda dariiqa saxda", "t_pill": "@saxda"}'),
    ('card', 'any', 'one clear sentence (title + one line); in full it sits beside the shoulder',
     '{"kind": "card", "icon": "check", "title": "Ka wanaagsan", "sub": "Qof dariiqa saxda ku socda", "t": "@wanaagsan", "side": "R"}'),
    ('compare', 'any', 'the wrong way against the right way (two rows)',
     '{"kind": "compare", "rows": [["x", "Jid qaldan", "Degdeg"], ["check", "Jid sax", "Tartiib"]], "t": "@qaldan", "side": "R"}'),
    ('routecard', 'full', 'beside the speaker: where a choice leads (a small route into a warning)',
     '{"kind": "routecard", "title": "Wuxuu kugu horseedi karaa", "sub": "Masiir qaldan · Go\'aan qaldan", "t": "@horseedi", "side": "R"}'),
]
