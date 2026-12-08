"""Plan → frames. Layouts: full (the speaker full frame, a glass card beside the shoulder), side (16:9: the speaker moves
left into the light and a warm paper card slides in from the dark right side; 9:16: a paper panel slides down over the
top half and the speaker sits in the bottom half) and paper (graphics only on warm paper: the footage shrinks into a card
and a dot on one continuous zoom, and grows back the same way). Elements on the paper, hero words in the wide black
grotesque, Cloud Breath subtitles. Render in parts (resumable), stills, check, auto, catalog.
The video is evaluated first (pace.py): short (2:00 or less) → me full frame 4–6 s between the parts; long → 10–30 s.
The moves into and out of a part start in the pauses of my speech, never while a sentence is still being said."""
import hashlib
import json
import math
import os
import re
import shutil
import time

import numpy as np
import cv2
import random

from . import media, els, pace
from .kit import (paper, rrect_alpha, paste, fill, soft_shadow, lerp, clamp, ease_io_sine, ease_io_cubic, Lay, draw_heroes,
                  INK, WHITE, ORANGE)
from .subs import CloudSubs, parse_srt

VERSION = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'VERSION')).read().strip()
FPS = 30
FORMATS = {'9:16': (1080, 1920), '16:9': (1920, 1080)}
LAYOUTS = ('full', 'side', 'paper', 'pip')
LOOK_KEYS = ('pos', 'shape', 'in')
CHOICES = {                      # each part's look: two parts, two videos, two runs never come out alike
    'side': {'pos16': ['left', 'right'], 'pos9': ['bottom', 'top']},
    'paper': {'in': ['dot', 'wipe', 'blur']},
    'pip': {'pos16': ['bl', 'br', 'tl', 'tr'], 'pos9': ['bl', 'br', 'tl', 'tr'], 'shape': ['phone', 'tile', 'wide']},
}
FULL_MOVES = ('static', 'push', 'pull', 'drift')
TIME_KEYS = {'t', 't_goal', 't_card', 't_draw', 't_walk', 't_caption', 't_go', 't_sub', 't_pill', 't_x', 't_arrow', 't_chip',
             't_tag', 't_lines', 't_fill'}
SIDE_MOVE = 1.25
L0 = math.log(0.0015)


# ================================================================ times
def word_time(cues, word, after=0.0, lead=0.1):
    w = word.lower().strip()
    for (a, b, txt) in cues:
        if b < after:
            continue
        low = txt.lower()
        j = low.find(w)
        while j >= 0:
            t = a + (b - a) * j / max(1, len(low)) - lead
            if t >= after - 0.6:
                return t
            j = low.find(w, j + 1)
    return None


def resolve_time(v, cues, after, problems=None, where=''):
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str) and v.strip().startswith('@'):
        m = re.match(r'@(.+?)([+-]\d+(?:\.\d+)?)?$', v.strip())
        w, off = m.group(1).strip(), float(m.group(2) or 0)
        t = word_time(cues, w, after)
        if t is None:
            if problems is not None:
                problems.append('%s: the word "%s" is not in the SRT after %.1f s' % (where, w, after))
            return after
        return t + off
    raise ValueError('%s: a time must be seconds or "@word", not %r' % (where, v))


def resolve_el(el, cues, after, problems, where):
    if isinstance(el, list):
        return [resolve_el(x, cues, after, problems, where) for x in el]
    if not isinstance(el, dict):
        return el
    out = {}
    for k, v in el.items():
        if k in TIME_KEYS and v is not None:
            out[k] = resolve_time(v, cues, after, problems, where + '.' + k)
        elif k == 'items' and isinstance(v, list):
            out[k] = [resolve_el(x, cues, after, problems, where + '.items') if isinstance(x, dict) else x for x in v]
        else:
            out[k] = v
    return out


def pchip(xs, ys):
    """Monotone cubic through the keys with flat ends (Fritsch–Carlson)."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    h = np.diff(xs)
    d = np.diff(ys) / h
    m = np.zeros_like(ys)
    for k in range(1, len(xs) - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])

    def f(x):
        x = min(max(x, xs[0]), xs[-1])
        k = int(min(max(np.searchsorted(xs, x, side='right') - 1, 0), len(xs) - 2))
        t = (x - xs[k]) / h[k]
        return ((2 * t ** 3 - 3 * t ** 2 + 1) * ys[k] + (t ** 3 - 2 * t ** 2 + t) * h[k] * m[k]
                + (-2 * t ** 3 + 3 * t ** 2) * ys[k + 1] + (t ** 3 - t ** 2) * h[k] * m[k + 1])
    return f


_ERFC = np.vectorize(math.erfc)


def smoothstep(a, b, x):
    x = clamp((x - a) / (b - a))
    return x * x * (3 - 2 * x)


# ================================================================ plan
def load_plan(path):
    with open(path) as f:
        plan = json.load(f)
    base = os.path.dirname(os.path.abspath(path))
    for k in ('video', 'srt'):
        if plan.get(k) and not os.path.isabs(plan[k]):
            p = os.path.join(base, plan[k])
            if os.path.exists(p) or not os.path.exists(plan[k]):
                plan[k] = p
    plan['_dir'] = base
    return plan


class Show:
    def __init__(self, plan, info=None):
        self.plan = plan
        self.info = info or media.probe(plan['video'])
        self.dur = self.info['dur']
        self.fmt = plan.get('format') or ('9:16' if self.info['h'] >= self.info['w'] else '16:9')
        if self.fmt not in FORMATS:
            self.fmt = '9:16'
        self.W, self.H = FORMATS[self.fmt]
        self.cues = []
        if plan.get('srt') and os.path.exists(plan['srt']):
            self.cues = parse_srt(open(plan['srt'], encoding='utf-8', errors='replace').read())
        try:                                   # where I pause: the moves start there (pace.py)
            self.pauses = pace.find_pauses(plan['video'], self.cues, self.dur, plan.get('_dir'))
        except Exception:
            self.pauses = []
        self.problems = []
        self.beats = []
        for n, b in enumerate(plan.get('beats', [])):
            where = 'beat %d' % (n + 1)
            try:
                at = resolve_time(b.get('at', 0), self.cues, 0.0, self.problems, where + '.at')
                end = resolve_time(b.get('end', at + 3), self.cues, at, self.problems, where + '.end')
            except Exception as e:
                self.problems.append(str(e))
                continue
            lay = b.get('layout', 'side')
            if lay not in LAYOUTS:
                self.problems.append('%s: layout must be full, side, paper or pip (not %r)' % (where, lay))
                lay = 'side'
            el = resolve_el(b.get('el') or {}, self.cues, at, self.problems, where + '.el')
            obj = els.make(el, at, end)
            if obj is None and b.get('el'):
                self.problems.append('%s: unknown element kind %r' % (where, (b.get('el') or {}).get('kind')))
            heroes = []
            for h in b.get('hero') or []:
                if isinstance(h, str):
                    h = [at + 0.3, h]
                try:
                    ht = resolve_time(h[0], self.cues, at, self.problems, where + '.hero')
                except Exception as e:
                    self.problems.append(str(e))
                    continue
                col = ORANGE if (len(h) > 2 and str(h[2]).lower() in ('orange', 'accent')) else INK
                heroes.append((ht, str(h[1]).upper(), col))
            look = {k: b[k] for k in LOOK_KEYS if k in b}
            self.beats.append({'id': n, 'at': at, 'end': end, 'layout': lay, 'el': obj, 'spec': el, 'hero': heroes, 'look': look})
        self.beats.sort(key=lambda b: b['at'])
        self.make_parts()

    def make_parts(self):
        self.parts = []
        cur = None
        for b in self.beats:
            if b['layout'] == 'full':
                cur = None
                continue
            if cur and cur['layout'] == b['layout'] and b['at'] - cur['b'] < 1.2:
                cur['beats'].append(b)
                cur['b'] = max(cur['b'], b['end'])
            else:
                cur = {'layout': b['layout'], 'a': b['at'], 'b': b['end'], 'beats': [b], 'look': dict(b['look'])}
                self.parts.append(cur)
        for p in self.parts:
            p['a0'], p['b0'] = p['a'], p['b']          # the words of the part (check); the moves may start in the pauses
        D = self.dur
        starts = []
        for k, p in enumerate(self.parts):
            nxt = self.parts[k + 1] if k + 1 < len(self.parts) else None
            p['next'] = (nxt['a'] - (0.30 if nxt['layout'] == 'side' else 0.0)) if nxt else None
        for p in self.parts:
            a, b = p['a'], p['b']
            q = pace.before(self.pauses, a) if self.pauses else None
            r = pace.after(self.pauses, b) if self.pauses else None
            if p['layout'] in ('side', 'pip'):
                p['in0'] = a - 0.30 if a > 0.6 else None
                p['out0'] = b - 0.45 if b < D - 1.0 else None
                if p['in0'] is not None and q and p['in0'] < q[0]:        # in when I stop speaking, not during my last words
                    p['in0'] = q[0]
                if p['out0'] is not None and r and p['out0'] < r[0]:      # out when I stop again
                    p['out0'] = min(r[0], D - SIDE_MOVE)
                if p['out0'] is not None and p['next'] is not None:
                    p['out0'] = min(p['out0'], p['next'] - SIDE_MOVE)
                if p['out0'] is not None:
                    self.hold_last(p, p['out0'] - (b - 0.45))
                p['span'] = (p['in0'] if p['in0'] is not None else -1.0, (p['out0'] + SIDE_MOVE) if p['out0'] is not None else D + 1)
            else:
                if r and b - 0.30 < r[0]:                                   # the paper opens back when I stop speaking
                    b = r[0] + 0.30
                if p['next'] is not None:
                    b = min(b, p['next'] - 1.0)
                self.hold_last(p, b - p['b0'])
                p['shrink'] = pchip([a - 0.10, a, a + 0.58, a + 1.12, a + 1.22], [0, 0, math.log(0.36), L0, L0]) if a > 0.4 else None
                p['expand'] = pchip([b - 0.30, b - 0.20, b + 0.35, b + 0.97, b + 1.07], [L0, L0, math.log(0.36), 0, 0]) if b < D - 1.1 else None
                p['b'] = b
                p['span'] = (a if p['shrink'] else -1.0, (b + 0.97) if p['expand'] else D + 1)
        rng = random.Random(int(self.plan.get('seed', 0)) * 11 + 5)      # a camera move per full-frame stretch
        self.cam = (rng.uniform(16, 24), rng.uniform(0, 6.28), rng.uniform(20, 30), rng.uniform(0, 6.28))
        edges = [0.0] + [x for p in self.parts for x in p['span']] + [D]
        self.full = []
        prev = None
        for a0, b0 in zip(edges[::2], edges[1::2]):
            mv = rng.choice([m for m in FULL_MOVES if m != prev])
            self.full.append((mv, a0, b0))
            prev = mv

    def full_move(self, t):
        for mv, a, b in getattr(self, 'full', []):
            if a - 0.05 <= t <= b + 0.05:
                return mv, a, b
        return 'static', 0.0, 1.0

    def hold_last(self, p, d):
        """The move out was carried into my pause by d s: the last card and hero word stay on until it starts."""
        if d <= 0.02:
            return
        b = p['beats'][-1]
        b['end_draw'] = b['end'] + d
        if b['el'] is not None:
            b['el'] = els.make(b['spec'], b['at'], b['end_draw'])

    def part_at(self, t):
        for p in self.parts:
            if p['span'][0] <= t < p['span'][1]:
                return p
        return None

    def side_e(self, p, t):
        e = 1.0
        if p['in0'] is not None:
            e = min(e, ease_io_sine((t - p['in0']) / SIDE_MOVE))
        if p['out0'] is not None:
            e = min(e, 1 - ease_io_sine((t - p['out0']) / SIDE_MOVE))
        return clamp(e)

    def sounds(self):
        s = []
        for p in self.parts:
            if p['layout'] in ('side', 'pip'):
                if p['in0'] is not None: s.append((p['in0'] + 0.1, 'whoosh', 1.0))
                if p['out0'] is not None: s.append((p['out0'] + 0.1, 'whoosh', 0.9))
            else:
                if p['shrink']: s.append((p['a'], 'whoosh', 1.0))
                if p['expand']: s.append((p['b'] - 0.1, 'whoosh', 0.9))
        for b in self.beats:
            for (ht, _, _) in b['hero']:
                s.append((ht + 0.05, 'pop', 1.0))
            if b['el'] is not None:
                t0 = b['spec'].get('t', b['at'] + 0.1) if b['layout'] == 'full' else b['at'] + 0.15
                s.append((float(t0), 'tap', 0.9))
        return s


# ================================================================ face track
def face_track(path, info, work, sw, sh, log=print):
    tj = os.path.join(work, 'track.json')
    try:
        from .track import Track
        if os.path.exists(tj):
            tr = Track.load(tj)
        else:
            log('analysing the face…')
            tr = Track.analyze(path, info, fps=6.0, log=lambda *a: None, use_mask=False)
            tr.save(tj)
        f = tr.face
        cx, cy, fw = (f[:, 0] + f[:, 2]) / 2, (f[:, 1] + f[:, 3]) / 2, (f[:, 2] - f[:, 0])
        ok = np.isfinite(cx) & np.isfinite(cy) & np.isfinite(fw)
        if ok.sum() == 0:
            raise ValueError('no face')
        t, cx, cy, fw = tr.t[ok], cx[ok], cy[ok], fw[ok]
    except Exception as e:
        log('face: not found (%s); the camera keeps the centre' % e)
        t, cx, cy, fw = np.array([0.0]), np.array([0.5]), np.array([0.38]), np.array([0.25])
    n = int(info['dur'] * FPS) + 2
    tt = np.arange(n) / FPS
    k = 31
    ker = np.ones(k) / k
    sm = lambda v: np.convolve(np.pad(v, k // 2, mode='edge'), ker, 'valid')
    return sm(np.interp(tt, t, cx)) * sw, sm(np.interp(tt, t, cy)) * sh, sm(np.interp(tt, t, fw)) * sw


# ================================================================ one frame
class Renderer:
    def __init__(self, show, work, log=print):
        self.show = show
        info = show.info
        sc = min(1.0, 1920.0 / max(info['w'], info['h']))
        self.sw, self.sh = int(round(info['w'] * sc / 2)) * 2, int(round(info['h'] * sc / 2)) * 2
        self.W, self.H = show.W, show.H
        self.fx, self.fy, self.fw = face_track(show.plan['video'], info, work, self.sw, self.sh, log)
        keys = [k.lower() for k in (show.plan.get('keys') or show.plan.get('red') or [])]
        cap = show.plan.get('captions', True)
        self.subs = CloudSubs(show.cues, 34 if show.fmt == '16:9' else 46, 900 if show.fmt == '16:9' else 940, keys) if cap else None
        self.sub_y = self.H * 0.882
        W, H = self.W, self.H
        if show.fmt == '16:9':
            self.L_paper = Lay((110, 90, 1700, 800))
            hx, hs = 0.52 * W, 0.117 * W
            self.card_left = hx + 0.35 * hs
            self.cw, self.ch, self.ctop = int(W - 56 - self.card_left), int(H - 140), 70
            self.card_al = rrect_alpha(0, 0, self.cw, self.ch, self.cw / 2, self.ch / 2, self.cw, self.ch, 40)
            self.L_card = Lay((46, 40, self.cw - 92, self.ch - 80))
        else:
            self.L_paper = Lay((70, 230, 940, 1300))
            self.L_panel = Lay((60, 50, 960, 860))
            self.panel_al = rrect_alpha(0, 0, W, 960, W / 2, 430, W, 1060, 44)

    # ---------- camera ----------
    def face(self, i):
        i = min(max(0, i), len(self.fx) - 1)
        fx, fy = self.fx[i], self.fy[i]
        mx, my = getattr(self, '_mir', (False, False))
        return (self.sw - fx if mx else fx), (self.sh - fy if my else fy), max(8.0, self.fw[i])

    def full_map(self, i):
        W, H, sw, sh = self.W, self.H, self.sw, self.sh
        fx, fy, fw = self.face(i)
        P, ph, P2, ph2 = self.show.cam                # one slow continuous camera breath: no jumps at the joins
        t_ = i / FPS
        z, dr = 1.035 + 0.035 * math.sin(2 * math.pi * t_ / P + ph), 0.012 * math.sin(2 * math.pi * t_ / P2 + ph2)
        mx, my = getattr(self, '_mir', (False, False))
        if mx:
            dr = -dr                                  # the mirrored source: the same drift seen from the other side
        s = max(W / sw, H / sh) * z
        tx = min(0.0, max(W - sw * s, W / 2 + dr * W - fx * s))
        ty = min(0.0, max(H - sh * s, H * 0.40 - fy * s))
        return s, tx, ty

    def view(self, src, M, region=None):
        """The footage under the map (s, tx, ty) into an output-size frame (black outside the footage)."""
        s, tx, ty = M
        A = np.float32([[s, 0, tx], [0, s, ty]])
        return cv2.warpAffine(src, A, (self.W, self.H), flags=cv2.INTER_CUBIC if s > 1.05 else cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))

    def side16(self, src, i, e):
        W, H = self.W, self.H
        s, tx, ty = self.full_map(i)
        fx, fy, fw = self.face(i)
        tx_side = min(0.0, 0.30 * W - fx * s)
        fr = self.view(src, (s, lerp(tx, tx_side, e), ty))
        xc = lerp(W + 70.0, 0.52 * W, e)
        sg = lerp(40.0, 0.117 * W, e)
        x0 = int(max(0, xc - 4 * sg))
        if x0 < W:
            xs = np.arange(x0, W, dtype=np.float64) + 0.5
            m = (0.5 * _ERFC((xs - xc) / (sg * math.sqrt(2)))).astype(np.float32)
            fr[:, x0:] = (fr[:, x0:].astype(np.float32) * m[None, :, None] + 0.5).astype(np.uint8)
        return fr, xc + 0.35 * sg

    def split9(self, src, i, e):
        W, H, sw, sh = self.W, self.H, self.sw, self.sh
        s0, tx0, ty0 = self.full_map(i)
        fx, fy, fw = self.face(i)
        vt = 960.0 * e
        vh = H - vt
        s_reg = max(W / sw, vh / sh)
        s_split = max(max(W / sw, 960.0 / sh), min(0.30 * W / fw, 2.5 * s0))
        s = max(s_reg, lerp(s0, s_split, e))
        fyo = lerp(fy * s0 + ty0, vt + 0.47 * vh, e)
        tx = min(0.0, max(W - sw * s, W / 2 - fx * s))
        ty = min(vt, max(H - sh * s, fyo - fy * s))
        A = np.float32([[s, 0, tx], [0, s, ty - vt]])
        out = np.zeros((H, W, 3), np.uint8)
        vhi = int(round(vh))
        if vhi > 0:
            out[H - vhi:] = cv2.warpAffine(src, np.float32([[s, 0, tx], [0, s, ty - (H - vhi)]]), (W, vhi),
                                           flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return out

    def face_box(self, i, M):
        s, tx, ty = M
        fx, fy, fw = self.face(i)
        cx, cy, w = fx * s + tx, fy * s + ty, fw * s
        return (cx - w * 0.75, cy - w * 0.95, cx + w * 0.75, cy + w * 0.85)

    # ---------- parts ----------
    def draw_beats(self, dst, L, p, t):
        for b in p['beats']:
            end = b.get('end_draw', b['end'])
            if b['at'] - 0.15 <= t <= end + 0.7:
                if b['hero']:
                    draw_heroes(dst, L, [(h[0], h[1], h[2]) for h in b['hero']], t, end=end - 0.34)
                if b['el'] is not None and b['el'].graphic_ok:
                    b['el'].draw(dst, L, t)

    def full_cards(self, fr, i, t, M):
        fmt = self.show.fmt
        W, H = self.W, self.H
        for b in self.show.beats:
            if b['layout'] != 'full' or b['el'] is None or not b['el'].full_ok:
                continue
            if not (b['at'] - 0.1 <= t <= b['end'] + 0.5):
                continue
            el = b['el']
            h0 = 172.0 if fmt == '16:9' else 196.0
            m = 92 if fmt == '16:9' else 44
            w, h = el.size_full(h0)
            maxw = 640 if fmt == '16:9' else W - 2 * m
            if w > maxw:
                h *= maxw / w
                w = maxw
            side = str(b['spec'].get('side', 'R')).upper()[:1]
            cx = m + w / 2 if side == 'L' else W - m - w / 2
            cy = H * (0.52 if fmt == '16:9' else 0.61)
            fb = self.face_box(i, M)
            if cx - w / 2 < fb[2] and cx + w / 2 > fb[0] and cy - h / 2 < fb[3] and cy + h / 2 > fb[1]:
                cy = min(H * 0.80 - h / 2, fb[3] + h / 2 + 30)
            el.draw_full(fr, cx, cy, w, h, t)

    def card_geom(self, curve, t):
        W, H = self.W, self.H
        S = math.exp(float(curve(t)))
        wr, hr = W * S, H * S
        d = min(wr, hr)
        if d < 2.5:
            return None
        k = smoothstep(26, 140, d)
        w, h = lerp(d, wr, k), lerp(d, hr, k)
        R = 30.0 if self.show.fmt == '16:9' else 36.0
        r = lerp(d / 2, min(R * clamp((1 - S) / 0.3), d / 2), k)
        return (W / 2, H / 2, w, h, r, 1 - smoothstep(48, 170, d))

    def draw_card(self, frame, content, geom):
        cx, cy, w, h, r, ink = geom
        x0, y0 = int(math.floor(cx - w / 2)) - 1, int(math.floor(cy - h / 2)) - 1
        bw, bh = int(math.ceil(w)) + 3, int(math.ceil(h)) + 3
        al = rrect_alpha(x0, y0, bw, bh, cx, cy, w, h, r)
        if ink < 1:
            Hc, Wc = content.shape[:2]
            sx, sy = w / Wc, h / Hc
            A = np.float32([[sx, 0, (cx - w / 2) - x0], [0, sy, (cy - h / 2) - y0]])
            img = cv2.warpAffine(content, A, (bw, bh), flags=cv2.INTER_AREA if sx < 0.7 else cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            if ink > 0:
                img += (np.array(INK, np.float32) - img) * ink
            img = np.clip(img, 0, 255).astype(np.uint8)
            if w < frame.shape[1] * 0.9:
                soft_shadow(frame, al, x0, y0, dy=max(3, h * 0.03), sigma=max(4, min(w, h) * 0.05), k=0.16)
            paste(frame, img, al, x0, y0)
        else:
            fill(frame, al, INK, x0, y0)
        if w < frame.shape[1] * 0.9 and ink < 0.6:
            er = cv2.erode(al, np.ones((3, 3), np.uint8))
            yy = np.linspace(0, 1, bh, dtype=np.float32)[:, None]
            fill(frame, np.clip(al - er, 0, 1) * (0.85 - 0.5 * yy), WHITE, x0, y0)
        return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

    # ---------- pip: me in a glass-framed window floating on the paper ----------
    def pip_rect(self, look):
        W, H = self.W, self.H
        shape, pos = look.get('shape', 'phone'), look.get('pos', 'bl')
        if self.show.fmt == '16:9':
            w, h = {'phone': (420, 740), 'tile': (560, 560), 'wide': (720, 440)}[shape]
            x = 80 if pos[1] == 'l' else W - 80 - w
            y = (H - h) / 2 if shape == 'phone' else (80 if pos[0] == 't' else H - 80 - h)
        else:
            w, h = {'phone': (440, 760), 'tile': (560, 560), 'wide': (900, 560)}[shape]
            x = 60 if pos[1] == 'l' else W - 60 - w
            if shape == 'wide':
                x = (W - w) / 2
            y = 120 if pos[0] == 't' else H - 300 - h
        return float(x), float(y), float(w), float(h)

    def pip(self, src, i, t, p):
        W, H = self.W, self.H
        look = p['look']
        e = self.show.side_e(p, t)
        x, y, w, h = self.pip_rect(look)
        fr = paper(W, H).copy()
        if self.show.fmt == '16:9':
            if x < W / 2:
                L = Lay((x + w + 80, 100, W - (x + w + 80) - 90, H - 260))
                sub_x = x + w + 80 + (W - (x + w + 80) - 90) / 2
            else:
                L = Lay((90, 100, x - 170, H - 260))
                sub_x = 90 + (x - 170) / 2
        else:
            if y > H / 2:
                L = Lay((60, 110, W - 120, y - 200))
            else:
                L = Lay((60, y + h + 60, W - 120, H - (y + h + 60) - 300))
            sub_x = W / 2
        self.draw_beats(fr, L, p, t)
        M = self.full_map(i)
        fx, fy, fw = self.face(i)
        s, tx, ty = M
        # the window's own view: my face in its middle, a little closer than full frame
        sp = max(w / self.sw, h / self.sh) * 1.25
        cxf, cyf = fx * s + tx, fy * s + ty
        # geometry from the full frame (e = 0) to the window (e = 1)
        gx, gy = lerp(0, x, e), lerp(0, y, e)
        gw, gh = lerp(W, w, e), lerp(H, h, e)
        ss = lerp(s, sp, e)
        ox = lerp(tx, x + w / 2 - fx * sp, e) - gx
        oy = lerp(ty, y + h * 0.42 - fy * sp, e) - gy
        bw, bh = max(8, int(round(gw))), max(8, int(round(gh)))
        ox = min(0.0, max(bw - self.sw * ss, ox))
        oy = min(0.0, max(bh - self.sh * ss, oy))
        view = cv2.warpAffine(src, np.float32([[ss, 0, ox], [0, ss, oy]]), (bw, bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        r = lerp(0.0, 44.0 if look.get('shape') != 'tile' else 60.0, min(1.0, e * 1.4))
        x0, y0 = int(round(gx)), int(round(gy))
        al = rrect_alpha(x0, y0, bw, bh, x0 + bw / 2, y0 + bh / 2, bw, bh, r)
        if e < 1:                                       # the paper comes in around me as I shrink into the window
            a = clamp(e * 1.6)
            full = self.view(src, M)
            fr = (fr.astype(np.float32) * a + full.astype(np.float32) * (1 - a)).astype(np.uint8)
        soft_shadow(fr, al, x0, y0, dy=max(4, bh * 0.03), sigma=max(6, min(bw, bh) * 0.05), k=0.22 * e)
        paste(fr, view, al, x0, y0)
        if e > 0.3:                                     # an iOS glass rim: a thin bright edge, brighter on top
            er = cv2.erode(al, np.ones((5, 5), np.uint8))
            yy = np.linspace(0, 1, bh, dtype=np.float32)[:, None]
            fill(fr, np.clip(al - er, 0, 1) * (0.95 - 0.55 * yy) * clamp((e - 0.3) / 0.5), WHITE, x0, y0)
        if self.show.fmt != '16:9':
            self.sub_y_now = (y - 70) if y > H / 2 else min(H * 0.88, y + h + 90 + 0.0) if False else H * 0.882
        return fr, lerp(W / 2, sub_x, e), clamp(e * 1.4)

    def frame(self, src, i):
        show = self.show
        t = i / FPS
        W, H = self.W, self.H
        p = show.part_at(t)
        sub_x, ink = W / 2, 0.0
        if p is not None and p['layout'] == 'paper':
            fr = paper(W, H).copy()
            self.draw_beats(fr, self.L_paper, p, t)
            curve = None
            if p['shrink'] and t <= p['a'] + 1.25:
                curve = p['shrink']
            elif p['expand'] and t >= p['b'] - 0.35:
                curve = p['expand']
            ink = 1.0
            style = p['look'].get('in', 'dot')
            if curve is not None and style != 'dot':
                if curve is p['shrink']:
                    u = clamp((t - p['a'] + 0.05) / 1.1)
                else:
                    u = 1 - clamp((t - p['b'] + 0.3) / 1.2)
                u = u * u * (3 - 2 * u)
                if u < 0.999:
                    M = self.full_map(i)
                    view = self.view(src, M)
                    if style == 'blur':
                        k = 1 + 2 * int(2 + 22 * u)
                        v = cv2.GaussianBlur(view, (k, k), 0)
                        z = 1 + 0.06 * u
                        v = cv2.warpAffine(v, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
                        a = sstep_np(0.25, 1.0, u)
                        fr = (fr.astype(np.float32) * a + v.astype(np.float32) * (1 - a)).astype(np.uint8)
                    else:                                  # wipe: the paper sweeps in with a soft edge, left to right
                        X = np.arange(W, dtype=np.float32)[None, :] + np.arange(H, dtype=np.float32)[:, None] * 0.25
                        edge = -0.25 * H - 160 + (W + 0.25 * H + 320) * u
                        a = np.clip((edge - X) / 160.0, 0, 1)[..., None]
                        fr = (fr.astype(np.float32) * a + view.astype(np.float32) * (1 - a)).astype(np.uint8)
                    ink = u
                curve = None
            if curve is not None:
                geom = self.card_geom(curve, t)
                if geom is not None:
                    M = self.full_map(i)
                    view = self.view(src, M) if show.fmt == '16:9' or True else None
                    self.full_cards(view, i, t, M)
                    rect = self.draw_card(fr, view, geom)
                    x0, y0, x1, y1 = rect
                    ix = max(0, min(x1, sub_x + 300) - max(x0, sub_x - 300))
                    iy = max(0, min(y1, self.sub_y + 22) - max(y0, self.sub_y - 22))
                    ink = 1.0 - ix * iy / (600 * 44)
        elif p is not None and p['layout'] == 'pip':
            fr, sub_x, ink = self.pip(src, i, t, p)
        elif p is not None and p['layout'] == 'side':
            e = show.side_e(p, t)
            pos = p['look'].get('pos')
            if show.fmt == '16:9':
                mir = pos == 'right'                  # the speaker on the right, the paper card from the dark left
                self._mir = (mir, False)
                fr, left = self.side16(np.ascontiguousarray(src[:, ::-1]) if mir else src, i, e)
                self._mir = (False, False)
                if mir:
                    fr = np.ascontiguousarray(fr[:, ::-1])
                    left = W - left - self.cw
                canvas = paper(self.cw, self.ch).copy()
                self.draw_beats(canvas, self.L_card, p, t)
                paste(fr, canvas, self.card_al, int(round(left)), self.ctop)
                sub_x = lerp(W / 2, (W - (self.card_left - 40) / 2) if mir else (self.card_left - 40) / 2, e)
            else:
                top = pos == 'top'                    # the speaker on top, the paper panel rising from below
                self._mir = (False, top)
                fr = self.split9(np.ascontiguousarray(src[::-1]) if top else src, i, e)
                self._mir = (False, False)
                canvas = paper(W, 960).copy()
                self.draw_beats(canvas, self.L_panel, p, t)
                if top:
                    fr = np.ascontiguousarray(fr[::-1])
                    yi = int(round(H - 960.0 * e))
                    al = self.panel_al[::-1]
                    soft_shadow(fr, al, 0, yi, dy=-8, sigma=16, k=0.30)
                    paste(fr, canvas, np.ascontiguousarray(al), 0, yi)
                    self.sub_y_now = H * 0.40
                else:
                    yi = int(round(960.0 * e - 960.0))
                    soft_shadow(fr, self.panel_al, 0, yi, dy=8, sigma=16, k=0.30)
                    paste(fr, canvas, self.panel_al, 0, yi)
        else:
            M = self.full_map(i)
            fr = self.view(src, M)
            self.full_cards(fr, i, t, M)
        if self.subs is not None:
            sy = getattr(self, 'sub_y_now', None) or self.sub_y
            self.subs.draw(fr, t, sub_x, sy, ink)
        self.sub_y_now = None
        return fr


def sstep_np(a, b, x):
    u = clamp((x - a) / max(1e-6, b - a))
    return u * u * (3 - 2 * u)


# ================================================================ commands
def plan_hash(plan):
    return hashlib.sha1((VERSION + json.dumps(plan, sort_keys=True)).encode()).hexdigest()[:16]


def render(plan_path, out, budget=None, part_s=6.0, log=print):
    from . import audio
    plan = load_plan(plan_path)
    show = Show(plan)
    for p in show.problems:
        log('warning: ' + p)
    work = out + '.agfwork'
    os.makedirs(work, exist_ok=True)
    stp = os.path.join(work, 'state.json')
    h = plan_hash(plan)
    st = {'hash': h, 'done': []}
    if os.path.exists(stp):
        try:
            old = json.load(open(stp))
            if old.get('hash') == h:
                st = old
        except Exception:
            pass
    json.dump(st, open(stp, 'w'))
    t_start = time.time()
    R = Renderer(show, work, log)
    N = int(show.dur * FPS)
    P = max(30, int(part_s * FPS))
    parts = [(a, min(N, a + P)) for a in range(0, N, P)]
    for k, (a, b) in enumerate(parts):
        name = 'part_%03d.mp4' % k
        if name in st['done'] and os.path.exists(os.path.join(work, name)):
            continue
        if budget and time.time() - t_start > budget:
            log('RESUME: %d of %d parts done; run the same command again' % (len(st['done']), len(parts)))
            return False
        rd = media.Reader(plan['video'], R.sw, R.sh, FPS, t0=a / FPS, t1=b / FPS)
        wr = media.Writer(os.path.join(work, name + '.tmp.mp4'), show.W, show.H, FPS, crf=17)
        for i in range(a, b):
            wr.write(R.frame(rd.read(), i))
        rd.close()
        wr.close()
        os.replace(os.path.join(work, name + '.tmp.mp4'), os.path.join(work, name))
        st['done'].append(name)
        json.dump(st, open(stp, 'w'))
        log('part %d/%d (%.0f s)' % (k + 1, len(parts), time.time() - t_start))
    lst = os.path.join(work, 'parts.txt')
    with open(lst, 'w') as f:
        for k in range(len(parts)):
            f.write("file 'part_%03d.mp4'\n" % k)
    vid = os.path.join(work, 'video.mp4')
    media.run([media.FFMPEG, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', vid])
    wav = os.path.join(work, 'mix.wav')
    audio.build(plan['video'], show.sounds(), show.dur, wav, work, log=log, sfx_on=plan.get('sfx', False),
                voice=bool(show.info.get('audio')))
    media.run([media.FFMPEG, '-v', 'error', '-y', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
               '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out])
    log('DONE: ' + out)
    return True


def stills(plan_path, out_dir, at=None, log=print):
    plan = load_plan(plan_path)
    show = Show(plan)
    for p in show.problems:
        log('warning: ' + p)
    os.makedirs(out_dir, exist_ok=True)
    work = os.path.join(out_dir, '.work')
    os.makedirs(work, exist_ok=True)
    R = Renderer(show, work, log)
    times = [round(b['at'] + 0.7 * (b['end'] - b['at']), 2) for b in show.beats]
    times += [float(x) for x in (at or [])]
    times = sorted(set(min(show.dur - 0.05, max(0.0, x)) for x in times))
    paths = []
    for t in times:
        i = int(round(t * FPS))
        rd = media.Reader(plan['video'], R.sw, R.sh, FPS, t0=i / FPS, t1=i / FPS + 2.0 / FPS)
        fr = R.frame(rd.read(), i)
        rd.close()
        p = os.path.join(out_dir, 'still_%07.2f.jpg' % t)
        cv2.imwrite(p, cv2.cvtColor(fr, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
        paths.append((t, p))
    if paths:
        tw = 480 if show.fmt == '16:9' else 270
        cols = 4 if show.fmt == '16:9' else 6
        ims = []
        for t, p in paths:
            im = cv2.imread(p)
            im = cv2.resize(im, (tw, int(im.shape[0] * tw / im.shape[1])), interpolation=cv2.INTER_AREA)
            cv2.putText(im, '%.2f' % t, (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (40, 40, 220), 2)
            ims.append(im)
        while len(ims) % cols:
            ims.append(np.zeros_like(ims[0]))
        rows = [np.hstack(ims[r:r + cols]) for r in range(0, len(ims), cols)]
        cv2.imwrite(os.path.join(out_dir, 'sheet.jpg'), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
    log('%d stills in %s (sheet.jpg)' % (len(paths), out_dir))
    return [p for _, p in paths]


def _times(spec):
    out = []
    for k, v in spec.items():
        if k in TIME_KEYS and isinstance(v, (int, float)):
            out.append((k, v))
        if k == 'items' and isinstance(v, list):
            for x in v:
                if isinstance(x, dict) and isinstance(x.get('t'), (int, float)):
                    out.append(('items.t', x['t']))
    return out


def check(plan_path, log=print):
    plan = load_plan(plan_path)
    show = Show(plan)
    probs = list(show.problems)
    prev = None
    for b in show.beats:
        n = b['id'] + 1
        if b['end'] - b['at'] < 1.2:
            probs.append('beat %d: %.1f s is too short (1.2 s at least)' % (n, b['end'] - b['at']))
        if b['at'] < 0 or b['end'] > show.dur + 0.5:
            probs.append('beat %d: outside the video (0–%.1f s)' % (n, show.dur))
        if prev and b['at'] < prev['end'] - 0.05:
            probs.append('beat %d starts before beat %d ends' % (n, prev['id'] + 1))
        el = b['el']
        if el is None:
            probs.append('beat %d: no element ("el")' % n)
        elif b['layout'] == 'full' and not el.full_ok:
            probs.append('beat %d: in the full layout use card, compare or routecard (not %s)' % (n, el.kind))
        elif b['layout'] != 'full' and not el.graphic_ok:
            probs.append('beat %d: %s is only for the full layout' % (n, el.kind))
        if b['layout'] == 'full' and b['hero']:
            probs.append('beat %d: no hero words in the full layout (the cards say it)' % n)
        for k, v in _times(b['spec']):
            if not (b['at'] - 0.3 <= v <= b['end'] + 0.1):
                probs.append('beat %d: %s = %.2f s is outside the beat (%.2f–%.2f)' % (n, k, v, b['at'], b['end']))
        for (ht, txt, _) in b['hero']:
            if not (b['at'] - 0.3 <= ht <= b['end'] - 0.5):
                probs.append('beat %d: hero "%s" at %.2f s is outside the beat' % (n, txt, ht))
            if len(txt) > 12:
                probs.append('beat %d: hero "%s" is long (12 letters at most reads best)' % (n, txt))
        for key in ('icon', 'card_icon', 'badge', 'pill_icon'):
            ic = b['spec'].get(key)
            if ic and ic not in els.ICONS:
                probs.append('beat %d: unknown icon %r (icons: %s)' % (n, ic, ', '.join(els.ICONS)))
        for it in b['spec'].get('items') or []:
            if isinstance(it, dict) and it.get('icon') and it['icon'] not in els.ICONS:
                probs.append('beat %d: unknown icon %r' % (n, it['icon']))
        prev = b
    ps = show.parts
    for k in range(1, len(ps)):
        gap = ps[k]['a'] - ps[k - 1]['b']
        if gap < 1.6:
            probs.append('parts at %.1f s and %.1f s: leave about 2 s of full frame between them (now %.1f s)' % (ps[k - 1]['a'], ps[k]['a'], gap))
    log(pace.describe(show.dur, len(show.pauses)))
    probs += pace.check(show.dur, [(p['a0'], p['b0']) for p in ps], show.pauses, show.cues)
    for b in show.beats:
        if b['layout'] == 'full':
            for p in ps:
                if p['layout'] == 'paper' and (0 <= b['at'] - p['b'] < 1.0):
                    probs.append('beat %d starts while the paper part before it is still opening (wait 1 s)' % (b['id'] + 1))
    for p in probs:
        log('- ' + p)
    log('ok' if not probs else '%d problem(s)' % len(probs))
    return probs


STOP = set('waa iyo oo ah ka ku u la in inuu inay inaad ayaa baa waxa waxaa waxay wuxuu ee kale haddii hadda marka '
           'si sida aad uu ay ma mid kaas taas waxaan the a an and of to is are in on for that this it you we they i '
           'with be was were he she his her its our your their as at by from or but not so if then than very just'.split())


def key_word(text):
    ws = [re.sub(r'[^\w\']', '', w) for w in text.split()]
    ws = [w for w in ws if len(w) > 2 and w.lower() not in STOP]
    return max(ws, key=len) if ws else (text.split()[0] if text.split() else 'IDEA')


def pick_look(rng, lay, fmt, used):
    ch = CHOICES.get(lay, {})
    opts = [{}]
    for k, vals in (('pos', ch.get('pos16' if fmt == '16:9' else 'pos9')), ('shape', ch.get('shape')), ('in', ch.get('in'))):
        if vals:
            opts = [dict(o, **{k: v}) for o in opts for v in vals]
    fresh = [o for o in opts if (lay, tuple(sorted(o.items()))) not in used] or opts
    o = rng.choice(fresh)
    used.add((lay, tuple(sorted(o.items()))))
    return o


def auto(video, srt, out, fmt='9:16', log=print, seed=None):
    """A first storyboard, different for every video. The video is evaluated first: short or long (the full-frame
    lengths) and where I pause. A seed (from the words and the length, or --seed) then picks this video's own structure:
    how it opens (paper, the paper card beside me, me in a glass window on the paper, or me full with a glass card), the
    order of the layouts (side, paper, pip; never the same twice in a row) and each part's look (which side, which
    corner and shape, how the paper comes in: dot, wipe or blur), and a camera move for each full-frame stretch."""
    info = media.probe(video)
    srt_text = open(srt, encoding='utf-8', errors='replace').read()
    cues = parse_srt(srt_text)
    dur = info['dur']
    if seed is None:
        seed = int(hashlib.sha1(('%s|%.2f' % (srt_text, dur)).encode()).hexdigest()[:8], 16)
    rng = random.Random(seed)
    base = os.path.dirname(os.path.abspath(out))
    pauses = pace.find_pauses(video, cues, dur, base)
    pace.write_txt(os.path.join(base, 'pauses.txt'), pauses, dur)
    log(pace.describe(dur, len(pauses)))
    used = set()
    beats = []
    parts = pace.draft_parts(dur, pauses, cues, part=(4.5, 10.0))
    opening = rng.choice(['paper', 'side', 'pip', 'full'])
    if parts and parts[0][0] == 0:                 # the hook: from frame 0 to the first pause, its own way each video
        h = parts.pop(0)[1]
        mw = pace.main_word(cues)
        first = ' '.join(c[2] for c in cues if c[0] < h)
        hb = {'at': 0.0, 'end': h, 'layout': opening, 'hook': True,
              'el': {'kind': 'card', 'icon': 'check', 'title': mw.capitalize(), 'sub': ' '.join(first.split()[:6])}}
        if opening != 'full':
            hb['hero'] = [[0.3, mw[:12]]]
        else:
            hb['el']['t'] = 0.3
            hb['el']['side'] = rng.choice(['L', 'R'])
        hb.update(pick_look(rng, opening, fmt, used))
        beats.append(hb)
    last = beats[-1]['layout'] if beats else None
    for k, (a, b) in enumerate(parts):
        lay = rng.choice([x for x in ('side', 'paper', 'pip', 'side', 'paper') if x != last])
        look = pick_look(rng, lay, fmt, used)
        for (s0, e, txt) in pace.phrases(cues, a, b):
            ws = txt.split()
            kw = key_word(' '.join(ws[:max(1, int(len(ws) * 0.6 + 0.5))]))     # said early in the beat, so its moment falls inside it
            el = {'kind': 'card', 'icon': 'check', 'title': kw.capitalize(), 'sub': ' '.join(txt.split()[:6])}
            bt = {'at': s0, 'end': e, 'layout': lay, 'hero': [['@' + kw.lower(), kw.upper()]], 'el': el, 'say': txt}
            bt.update(look)
            beats.append(bt)
        last = lay
    plan = {'video': os.path.relpath(os.path.abspath(video), base), 'srt': os.path.relpath(os.path.abspath(srt), base), 'format': fmt, 'captions': True,
            'seed': seed, 'keys': [], 'beats': beats}
    with open(out, 'w') as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
    log('seed %d → opening: %s; parts: %s' % (seed, opening, ' → '.join('%s(%s)' % (b['layout'], ','.join(str(b[k]) for k in LOOK_KEYS if k in b))
                                                                  for n, b in enumerate(beats) if n == 0 or b['layout'] != beats[n - 1]['layout'])))
    log('wrote %s: %d beats; the pauses are in pauses.txt (placeholders: replace every element with the one that shows what is said; '
        'keep the layouts and looks auto chose: they are what makes this video its own)' % (out, len(beats)))


def catalog():
    lines = ['Layouts: full (speaker full frame; el = card, compare or routecard beside the shoulder; no hero words),',
             '         side (16:9: paper card on the right, the speaker moves left; 9:16: paper panel on the top half),',
             '         paper (graphics only on warm paper; the footage zooms into a dot and back).',
             'Beat: {"at", "end", "layout", "hero": [["@word", "WORD"], ["@word2", "20+", "orange"]], "el": {...}}', '',
             'Elements:']
    for kind, lay, what, ex in els.CATALOG:
        lines.append('  %-9s (%s) %s' % (kind, lay, what))
        lines.append('            ' + ex)
    lines += ['', 'Icons: ' + ', '.join(els.ICONS)]
    return '\n'.join(lines)
