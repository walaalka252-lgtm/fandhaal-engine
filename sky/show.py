"""Plan -> frames for the Sky Motion Reel engine.

Layouts (the way the speaker appears, measured from the creator's CapCut mockup):
  full      the speaker full frame (re-framed for the format, never stretched)
  box       the speaker shrinks into a rounded box beside the graphics (white border, soft blue shadow) and grows back;
            the shrink / grow curve is the mockup's (fast middle, long settle, 1.35 s)
  graphics  graphics only: the footage crossfades to the sky scene (0.55 s) and back, the voice goes on
Each beat has a theme (sky, light, paper, dark, accent), Sky captions (2-5 words, one *accent* word) and one element
that shows what is said, every motion on its word. Subtitles: CapCut Wave in (mostly) and Catch up. Voice only, -14 LUFS.
The video is evaluated first (pace.py): short (2:00 or less) -> me full frame 4-6 s between the parts; long -> 10-30 s.
The moves into and out of a part start in the pauses of my speech, never while a sentence is still being said.
"""
import hashlib
import json
import math
import os
import re
import time

import numpy as np
import cv2
import random

from . import media, els, bg, pace
from . import kit as K
from .glide import (clamp, lerp, sstep, ease_io_sine, ease_io_cubic, caption, rrect_alpha, soft_shadow, fill, roi, T, F_HEAD,
                    WHITE, NAVY, ELECTRIC, NEON, SHADOW, sticker as glide_sticker)
from .subs import WaveSubs, parse_srt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION = open(os.path.join(HERE, 'VERSION')).read().strip()
FPS = 30
FORMATS = {'16:9': (1920, 1080), '9:16': (1080, 1920)}
LAYOUTS = ('full', 'box', 'graphics')
THEMES = ('sky', 'light', 'paper', 'dark', 'accent')
THEME_TEXT = {'sky': (WHITE, NAVY, 0.28), 'light': (NAVY, ELECTRIC, 0.0), 'paper': (NAVY, ELECTRIC, 0.0), 'dark': (WHITE, NEON, 0.0),
              'accent': (WHITE, NAVY, 0.22)}
THEME_NUM = {'sky': WHITE, 'light': ELECTRIC, 'paper': ELECTRIC, 'dark': WHITE, 'accent': WHITE}
INK = {'sky': 1.0, 'light': 1.0, 'paper': 1.0, 'dark': 0.0, 'accent': 0.0}
TS, TX, BG_TR = 1.35, 0.9, 0.6
# box name -> (box rect, corner radius, zoom on the speaker, face height in the box, graphics region beside it)
BOXES = {
    '16:9': {'low': ((1214, 660, 1896, 1042), 89, 1.30, 0.40, (60, 110, 1170, 900)),
             'right': ((1408, 282, 1888, 824), 143, 1.25, 0.38, (60, 110, 1370, 900)),
             'corner': ((1444, 642, 1920, 1080), 137, 1.35, 0.42, (60, 110, 1400, 900)),
             'lowleft': ((24, 660, 706, 1042), 89, 1.30, 0.40, (750, 110, 1860, 900)),
             'left': ((32, 282, 512, 824), 143, 1.25, 0.38, (550, 110, 1860, 900)),
             'cornerl': ((0, 642, 476, 1080), 137, 1.35, 0.42, (520, 110, 1860, 900)),
             'halfr': ((990, 70, 1870, 1010), 64, 1.15, 0.38, (60, 110, 950, 900)),
             'halfl': ((50, 70, 930, 1010), 64, 1.15, 0.38, (970, 110, 1860, 900))},
    '9:16': {'low': ((70, 990, 1010, 1519), 70, 1.15, 0.40, (60, 150, 1020, 940)),
             'top': ((70, 150, 1010, 679), 70, 1.15, 0.40, (60, 740, 1020, 1520)),
             'corner': ((560, 990, 1040, 1530), 110, 1.25, 0.40, (60, 170, 1020, 940)),
             'cornerl': ((40, 990, 520, 1530), 110, 1.25, 0.40, (60, 170, 1020, 940)),
             'cornert': ((560, 150, 1040, 690), 110, 1.25, 0.40, (60, 760, 1020, 1520))},
}
BOX_ORDER = {'16:9': ['low', 'right', 'corner'], '9:16': ['low', 'top', 'corner']}
LOOK_KEYS = ('box', 'in')
CHOICES = {                      # each part's look: two parts, two videos, two runs never come out alike
    'box': {'box16': ['low', 'right', 'corner', 'lowleft', 'left', 'cornerl', 'halfr', 'halfl'],
            'box9': ['low', 'top', 'corner', 'cornerl', 'cornert'], 'in': ['shrink', 'float']},
    'graphics': {'in': ['fade', 'cloud', 'zoom']},
}
FULL_MOVES = ('static', 'push', 'pull', 'drift')
GFX_REGION = {'16:9': (160, 110, 1760, 900), '9:16': (60, 220, 1020, 1500)}
SUB_Y = {'16:9': 958, '9:16': 1640}
SUB_PX = {'16:9': (40, 1000), '9:16': (50, 900)}
CAP = {'16:9': (66, 80, 170), '9:16': (62, 110, 220)}       # caption px, caption centre below the region top, caption band
CLOUDS = {'16:9': {'box': [(0.04, 0.16, 0.34), (0.06, 0.52, 0.30), (0.98, 0.10, 0.40), (1.0, 0.48, 0.36)],
                   'graphics': [(0.035, 0.16, 0.30), (0.05, 0.84, 0.28), (0.98, 0.18, 0.40), (1.0, 0.74, 0.38)]},
          '9:16': {'box': [(0.025, 0.22, 0.56), (0.04, 0.84, 0.46), (0.985, 0.24, 0.62), (1.0, 0.80, 0.52)],
                   'graphics': [(0.025, 0.22, 0.56), (0.04, 0.84, 0.46), (0.985, 0.24, 0.62), (1.0, 0.80, 0.52)]}}
TIME_KEYS = {'t', 't2', 't_walk', 'walk_end', 't_flag', 't_go', 't_fill', 'fill_end', 't_done', 'sparkle'}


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
    """Times inside an element ("@word" or seconds) -> seconds."""
    R = lambda v, k: resolve_time(v, cues, after, problems, where + '.' + k)
    out = {}
    for k, v in (el or {}).items():
        try:
            if k in TIME_KEYS and v is not None:
                out[k] = R(v, k)
            elif k in ('a', 'b') and isinstance(v, list):
                out[k] = list(v[:2]) + ([R(v[2], k)] if len(v) > 2 else [])
            elif k == 'badge' and isinstance(v, list) and len(v) >= 2:
                out[k] = [v[0], R(v[1], k)] + list(v[2:])
            elif k == 'pins' and isinstance(v, list):
                out[k] = [R(x, k) for x in v]
            elif k == 'items' and isinstance(v, list):
                its = []
                for it in v:
                    it = dict(it) if isinstance(it, dict) else {'label': str(it)}
                    if 't' in it:
                        it['t'] = R(it['t'], 'items.t')
                    if isinstance(it.get('badge'), list) and len(it['badge']) >= 2:
                        it['badge'] = [it['badge'][0], R(it['badge'][1], 'items.badge')] + list(it['badge'][2:])
                    its.append(it)
                out[k] = its
            else:
                out[k] = v
        except Exception as e:
            problems.append(str(e))
    return out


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


def shrink_curve(u):
    """The mockup's box move: ease-in to an inflection at 38 %, then a long ease-out."""
    u = clamp(u)
    m, a = 0.38, 0.5
    if u < m:
        return a * (u / m) ** 1.8
    return 1 - (1 - a) * ((1 - u) / (1 - m)) ** 3.0


# ================================================================ the show
class Show:
    def __init__(self, plan, info=None):
        self.plan = plan
        self.info = info or media.probe(plan['video'])
        self.dur = self.info['dur']
        self.fmt = plan.get('format') or ('9:16' if self.info['h'] > self.info['w'] else '16:9')
        if self.fmt not in FORMATS:
            self.fmt = '16:9'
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
            lay = b.get('layout', 'graphics')
            if lay not in LAYOUTS:
                self.problems.append('%s: layout must be full, box or graphics (not %r)' % (where, lay))
                lay = 'graphics'
            theme = b.get('theme') or 'sky'
            if theme not in THEMES:
                self.problems.append('%s: theme must be sky, light, paper, dark or accent (not %r)' % (where, theme))
                theme = 'sky'
            caps = []
            cv = b.get('caption')
            if isinstance(cv, str):
                cv = [[b.get('t_caption', at + 0.25), cv]]
            for c in cv or []:
                try:
                    caps.append((resolve_time(c[0], self.cues, at, self.problems, where + '.caption'), str(c[1])))
                except Exception as e:
                    self.problems.append(str(e))
            caps.sort()
            el = resolve_el(b.get('el') or {}, self.cues, at, self.problems, where + '.el')
            if el and el.get('kind') not in els.KINDS:
                self.problems.append('%s: unknown element kind %r (kinds: %s)' % (where, el.get('kind'), ', '.join(els.KINDS)))
                el = {}
            stk = None
            sv = b.get('sticker')
            if sv:
                try:
                    stk = (str(sv[0]), sv[1] if len(sv) > 1 and sv[1] else None,
                           resolve_time(sv[2], self.cues, at, self.problems, where + '.sticker') if len(sv) > 2 else at + 1.0,
                           sv[3] if len(sv) > 3 and sv[3] in ('tr', 'tl', 'br', 'bl', 'b') else None)
                except Exception as e:
                    self.problems.append(str(e))
            self.beats.append({'id': n, 'at': at, 'end': end, 'layout': lay, 'theme': theme, 'caps': caps, 'el': el, 'spec': b,
                               'sticker': stk, 'box': b.get('box'), 'in': b.get('in')})
        self.beats.sort(key=lambda x: x['at'])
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
                cur = {'layout': b['layout'], 'a': b['at'], 'b': b['end'], 'beats': [b], 'style': b.get('in')}
                self.parts.append(cur)
        for j, p in enumerate(self.parts):              # the moves start in my pauses, never during my words
            p['a0'], p['b0'] = p['a'], p['b']
            if not self.pauses:
                continue
            lo = self.parts[j - 1]['b'] + 0.3 if j else 0.0
            q = pace.before(self.pauses, p['a'])
            if q and lo <= q[0] < p['a'] and p['a'] - q[0] < 1.5:
                p['a'] = q[0]
            r = pace.after(self.pauses, p['b'])
            if r:
                hi = (self.parts[j + 1]['a'] - 0.3) if j + 1 < len(self.parts) else self.dur
                p['b'] = max(p['b'], min(r[0] + (TS if p['layout'] == 'box' else TX), hi))
        k = 0
        names = BOXES[self.fmt]
        for p in self.parts:
            p['in'] = p['a'] > 0.4
            p['out'] = p['b'] < self.dur - 0.3
            if p['layout'] == 'box':
                want = p['beats'][0].get('box')
                if want in ('right',) and self.fmt == '9:16':
                    want = 'corner'
                if want in ('top',) and self.fmt == '16:9':
                    want = 'right'
                p['box'] = want if want in names else BOX_ORDER[self.fmt][k % 3]
                k += 1
                p['region'] = names[p['box']][4]
            else:
                p['region'] = GFX_REGION[self.fmt]
            last = len(p['beats']) - 1
            for j, b in enumerate(p['beats']):
                b['region'] = p['region']
                b['t_in0'] = b['at'] + 0.3
                if j == 0 and p['layout'] == 'box' and p['in']:
                    b['t_in0'] = max(b['t_in0'], p['a'] + 0.75)
                b['t_out'] = b['end'] - 0.45
                if j == last and p['out']:
                    t_end = p['b'] - (TS - 0.15 if p['layout'] == 'box' else TX)
                    # the part was carried into my pause: the last card stays until the box grows back (not an empty box)
                    b['t_out'] = t_end if p['b'] > p['b0'] + 0.05 else min(b['t_out'], t_end)
                b['part'] = p
        rng = random.Random(int(self.plan.get('seed', 0)) * 13 + 7)      # a camera move per full-frame stretch
        self.cam = (rng.uniform(16, 24), rng.uniform(0, 6.28), rng.uniform(20, 30), rng.uniform(0, 6.28))
        edges = [0.0] + [x for p in self.parts for x in (p['a'], p['b'])] + [self.dur]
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

    def part_at(self, t):
        for p in self.parts:
            if p['a'] <= t < p['b']:
                return p
        return None

    def e_box(self, p, t):
        e = 1.0
        if p['in']:
            e = min(e, shrink_curve((t - p['a']) / TS))
        if p['out']:
            e = min(e, shrink_curve((p['b'] - t) / TS))
        return e

    def o_gfx(self, p, t):
        o = 1.0
        if p['in']:
            o = min(o, ease_io_sine((t - p['a']) / TX))
        if p['out']:
            o = min(o, ease_io_sine((p['b'] - t) / TX))
        return o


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
        log('face: not found (%s); the framing keeps the centre' % e)
        t, cx, cy, fw = np.array([0.0]), np.array([0.5]), np.array([0.38]), np.array([0.22])
    n = int(info['dur'] * FPS) + 2
    tt = np.arange(n) / FPS
    k = 31
    ker = np.ones(k) / k
    sm = lambda v: np.convolve(np.pad(v, k // 2, mode='edge'), ker, 'valid')
    return sm(np.interp(tt, t, cx)) * sw, sm(np.interp(tt, t, cy)) * sh, sm(np.interp(tt, t, fw)) * sw


# ================================================================ frames
class Renderer:
    def __init__(self, show, work, log=print):
        self.show = show
        info = show.info
        sc = min(1.0, 1920.0 / max(info['w'], info['h']))
        self.sw, self.sh = int(round(info['w'] * sc / 2)) * 2, int(round(info['h'] * sc / 2)) * 2
        self.W, self.H = show.W, show.H
        self.fx, self.fy, self.fw = face_track(show.plan['video'], info, work, self.sw, self.sh, log)
        fmt = show.fmt
        cap = show.plan.get('captions', True)
        px, mw = SUB_PX[fmt]
        self.subs = WaveSubs(show.cues, px, mw, show.plan.get('keys') or [], show.plan.get('catch') or [], 6) if cap else None
        self.sub_y = SUB_Y[fmt]
        W, H = self.W, self.H
        self.sky = {k: K.SkyBG(W, H, seed=41 if k == 'box' else 43, layout=v) for k, v in CLOUDS[fmt].items()}
        self.dark = K.DarkBG(W, H)
        self.light = K.light_bg(W, H)
        self.flip = K.Flip(W, H)
        self._bg = {}
        for p in show.parts:        # the part's face (a steady framing inside the box)
            if p['layout'] == 'box':
                i0, i1 = int(p['a'] * FPS), max(int(p['a'] * FPS) + 1, int(p['b'] * FPS))
                i1 = min(i1, len(self.fx))
                p['face'] = (float(np.median(self.fx[i0:i1])), float(np.median(self.fy[i0:i1])), float(np.median(self.fw[i0:i1])))

    # ---------- footage ----------
    def face(self, i):
        i = min(max(0, i), len(self.fx) - 1)
        return self.fx[i], self.fy[i], max(8.0, self.fw[i])

    def full_map(self, i):
        W, H, sw, sh = self.W, self.H, self.sw, self.sh
        fx, fy, fw = self.face(i)
        P, ph, P2, ph2 = self.show.cam                # one slow continuous camera breath: no jumps at the joins
        t_ = i / FPS
        z, dr = 1.035 + 0.035 * math.sin(2 * math.pi * t_ / P + ph), 0.012 * math.sin(2 * math.pi * t_ / P2 + ph2)
        s = max(W / sw, H / sh) * z
        tx = min(0.0, max(W - sw * s, W / 2 + dr * W - fx * s))
        ty = min(0.0, max(H - sh * s, H * 0.40 - fy * s))
        return s, tx, ty

    def view(self, src, M):
        s, tx, ty = M
        if abs(tx) < 0.5 and abs(ty) < 0.5 and abs(self.sw * s - self.W) < 1 and abs(self.sh * s - self.H) < 1:
            return cv2.resize(src, (self.W, self.H), interpolation=cv2.INTER_CUBIC if s > 1.01 else cv2.INTER_AREA)
        A = np.float32([[s, 0, tx], [0, s, ty]])
        return cv2.warpAffine(src, A, (self.W, self.H), flags=cv2.INTER_CUBIC if s > 1.05 else cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_REPLICATE)

    def box_geom(self, p, e, i):
        """Mask rect, radius and footage map (s, tx, ty) of the box at progress e (0 = full frame, 1 = the box)."""
        W, H, sw, sh = self.W, self.H, self.sw, self.sh
        (bx0, by0, bx1, by1), R, Z, fyf, _ = BOXES[self.show.fmt][p['box']]
        bw, bh = bx1 - bx0, by1 - by0
        fxm, fym, fwm = p['face']
        cover_b = max(bw / sw, bh / sh)
        s1 = cover_b * Z
        if fwm * s1 > 0.36 * bw:
            s1 = max(cover_b, 0.36 * bw / fwm)
        elif fwm * s1 < 0.16 * bw:
            s1 = 0.16 * bw / fwm
        Zeff = s1 / cover_b
        r = [e * bx0, e * by0, W + e * (bx1 - W), H + e * (by1 - H)]
        cover = max((r[2] - r[0]) / sw, (r[3] - r[1]) / sh)
        s = cover * (1 + (Zeff - 1) * e)
        s0, tx0, ty0 = self.full_map(i)
        fxc, fyc, _ = self.face(i)
        fx, fy = lerp(fxc, fxm, e), lerp(fyc, fym, e)
        px = lerp(s0 * fxc + tx0, bx0 + bw / 2, e)
        py = lerp(s0 * fyc + ty0, by0 + bh * fyf, e)
        tx, ty = px - s * fx, py - s * fy
        tx = max(min(tx, r[0]), r[2] - s * sw)
        ty = max(min(ty, r[1]), r[3] - s * sh)
        return r, R * sstep(0.25, 0.85, e), (s, tx, ty)

    def put_speaker(self, G, src, r, rad, M):
        """The speaker in a rounded box over the graphics: soft blue shadow, thin white border, the footage inside."""
        W = self.W
        x0, y0, x1, y1 = r
        s, ox, oy = M
        bw = 7.0
        cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        rad = max(0.0, min(rad, w / 2, h / 2))
        X0, Y0 = int(math.floor(x0 - bw)) - 2, int(math.floor(y0 - bw)) - 2
        BW_, BH_ = int(math.ceil(w + 2 * bw)) + 5, int(math.ceil(h + 2 * bw)) + 5
        outer = rrect_alpha(X0, Y0, BW_, BH_, cx, cy, w + 2 * bw, h + 2 * bw, rad + bw)
        if w < W * 0.97:
            soft_shadow(G, outer, X0, Y0, dy=14, sigma=26, k=0.30, color=SHADOW)
            fill(G, outer, WHITE, X0, Y0)
        inner = rrect_alpha(X0, Y0, BW_, BH_, cx, cy, w - 3, h - 3, max(0.0, rad - 1.5))
        if s < 0.985:
            pw, ph = max(2, int(round(self.sw * s))), max(2, int(round(self.sh * s)))
            pre = cv2.resize(src, (pw, ph), interpolation=cv2.INTER_AREA)
            A = np.float32([[1, 0, ox - X0], [0, 1, oy - Y0]])
        else:
            pre = src
            A = np.float32([[s, 0, ox - X0], [0, s, oy - Y0]])
        foot = cv2.warpAffine(pre, A, (BW_, BH_), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        rr = roi(G, X0, Y0, BW_, BH_)
        if rr is None:
            return
        ds, ls = rr
        a = inner[ls][..., None]
        g = G[ds].astype(np.float32)
        G[ds] = np.clip(g * (1 - a) + foot[ls].astype(np.float32) * a + 0.5, 0, 255).astype(np.uint8)

    # ---------- graphics ----------
    def theme_bg(self, theme, t, layout, beat_at):
        k = (theme, layout, round(t, 4))
        if k in self._bg:
            return self._bg[k]
        if len(self._bg) > 8:
            self._bg.clear()
        W, H = self.W, self.H
        if theme == 'sky':
            im = self.sky[layout].render(t)
        elif theme == 'light':
            im = self.light
        elif theme == 'dark':
            im = self.dark.render(t, clamp((t - beat_at) / 0.9))
        elif theme == 'accent':
            im = bg.accent(W, H, t)
        else:
            im = bg.paper(W, H, t)
        self._bg[k] = im
        return im

    def draw_beat(self, G, b, t):
        x0, y0, x1, y1 = b['region']
        fmt = self.show.fmt
        cpx, coff, cband = CAP[fmt]
        base, acc, sh = THEME_TEXT[b['theme']]
        el = b['el']
        rw, rh = x1 - x0, y1 - y0
        cx = (x0 + x1) / 2
        caps = b['caps']
        t_out = b['t_out']
        if not el:                                   # a statement: the captions alone, big, in the middle
            u = min(rw / 1.6, rh) / 620.0
            for k, (tc, txt) in enumerate(caps):
                to = caps[k + 1][0] - 0.40 if k + 1 < len(caps) else t_out
                px = self.fit_px(txt, 100 * u, rw * 0.92)
                caption(G, txt, cx, (y0 + y1) / 2, px, t, tc, to, base, acc, sh)
            return
        ay0 = y0 + (cband if caps else 0)
        aw, ah = rw, y1 - ay0
        acx, acy = cx, (ay0 + y1) / 2
        u = clamp(min(aw / 1.6, ah) / 620.0, 0.6, 1.25)
        for k, (tc, txt) in enumerate(caps):
            to = caps[k + 1][0] - 0.40 if k + 1 < len(caps) else t_out
            px = self.fit_px(txt, cpx * (0.94 if b['layout'] == 'box' else 1.0), rw * 0.92)
            caption(G, txt, cx, y0 + coff, px, t, tc, to, base, acc, sh)
        kind = el.get('kind')
        t_in = float(el.get('t', b['t_in0']))
        if kind == 'hero':
            ew, eh = els.el_hero(G, t, el, acx, acy, u, aw, ah, t_in, t_out, THEME_NUM[b['theme']])
        elif kind == 'counter':
            ew, eh = els.el_counter(G, t, el, acx, acy, u, aw, ah, t_in, t_out, THEME_NUM[b['theme']],
                                    (205, 225, 255) if b['theme'] in ('dark', 'accent', 'sky') else K.MUTED)
        else:
            ew, eh = els.KINDS[kind](G, t, el, acx, acy, u, aw, ah, t_in, t_out)
        if b['sticker']:
            text, icon, ts, pos = b['sticker']
            if pos is None:
                pos = 'b' if kind in ('stars', 'hero', 'counter', 'search', 'notify') else ('bl' if el.get('badge') else 'tr')
            dx = {'tr': 0.36, 'br': 0.36, 'tl': -0.36, 'bl': -0.36, 'b': 0.0}[pos] * ew
            dy = (-eh * 0.5 - 8 * u) if pos in ('tr', 'tl') else (eh * 0.5 + (40 if pos == 'b' else 8) * u)
            sx = min(x1 - 140 * u, max(x0 + 140 * u, acx + dx))
            sy = min(y1 - 30 * u, max(ay0 + 30 * u, acy + dy))
            glide_sticker(G, text, 44 * u, sx, sy, t, ts, t_out, icon_name=icon, rot=5 if b['id'] % 2 else -4, seed=2.0 + b['id'])

    @staticmethod
    def fit_px(text, px, maxw):
        words = text.replace('*', '').split()
        w = sum(T(x, px, F_HEAD).w for x in words) + px * 0.28 * max(0, len(words) - 1)
        return px if w <= maxw else px * maxw / w

    def graphics(self, t, p):
        beats = p['beats']
        cur = 0
        for n, b in enumerate(beats):
            if t >= b['at']:
                cur = n
        b = beats[cur]
        lay = p['layout']
        G = self.theme_bg(b['theme'], t, lay, b['at'])
        ink = INK[b['theme']]
        if cur > 0 and t < b['at'] + BG_TR and beats[cur - 1]['theme'] != b['theme']:
            pb = beats[cur - 1]
            prev = self.theme_bg(pb['theme'], t, lay, pb['at'])
            q = (t - b['at']) / BG_TR
            if 'dark' in (pb['theme'], b['theme']):
                G = self.flip.mix(prev, G, q)
            else:
                e = ease_io_cubic(q)
                G = (prev.astype(np.float32) * (1 - e) + G.astype(np.float32) * e + 0.5).astype(np.uint8)
            ink = lerp(INK[pb['theme']], INK[b['theme']], ease_io_cubic(q))
        G = G.copy()
        for bb in beats:
            if bb['at'] - 0.05 <= t <= max(bb['end'], bb.get('t_out', bb['end'])) + 0.7:
                self.draw_beat(G, bb, t)
        return G, ink

    def frame(self, src, i):
        show = self.show
        t = i / FPS
        W, H = self.W, self.H
        p = show.part_at(t)
        sub_x, ink = W / 2, 0.0
        if p is None:
            fr = self.view(src, self.full_map(i))
        elif p['layout'] == 'graphics':
            o = show.o_gfx(p, t)
            G, ink_g = self.graphics(t, p)
            if o >= 0.999:
                fr, ink = G, ink_g
            else:
                v = self.view(src, self.full_map(i))
                style = p.get('style') or 'fade'
                if style == 'cloud':                   # clouds roll up from below and carry the sky in
                    key = ('cloudx', W, H)
                    if key not in self._bg:
                        x = np.arange(W, dtype=np.float32)
                        self._bg[key] = (60 * np.abs(np.sin(x / 150.0)) + 40 * np.abs(np.sin(x / 83.0 + 1.3)))[None, :]
                    yy = (H - np.arange(H, dtype=np.float32))[:, None]
                    edge = o * (H + 420) - 160 + self._bg[key]
                    a = np.clip((edge - yy) / 150.0, 0, 1)[..., None]
                elif style == 'zoom':                  # the footage pushes in and opens onto the sky
                    z = 1 + 0.25 * o
                    v = cv2.warpAffine(v, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * 0.42 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
                    a = sstep(0.15, 0.9, o)
                else:
                    a = o
                fr = np.clip(v.astype(np.float32) * (1 - a) + G.astype(np.float32) * a + 0.5, 0, 255).astype(np.uint8)
                ink = ink_g * sstep(0.45, 0.70, o)
        else:
            e = show.e_box(p, t)
            if e < 0.001:
                fr = self.view(src, self.full_map(i))
            else:
                G, ink_g = self.graphics(t, p)
                if (p.get('style') or 'shrink') == 'float' and ((p['in'] and t - p['a'] < 1.8) or (p['out'] and p['b'] - t < 1.8)):
                    # the box floats up from below to its place (a soft overshoot) while my full frame fades to the sky
                    r, rad, M = self.box_geom(p, 1.0, i)
                    FL = 1.8                                  # slow: 1.8 s from the first fade to the box at rest
                    q = clamp((t - p['a']) / FL) if (p['in'] and t - p['a'] < FL) else clamp((p['b'] - t) / FL)
                    u = clamp((q - 0.2) / 0.8)
                    u2 = ease_io_sine(u)
                    dy = (1 - u2) * (H - r[1] + 60)
                    e = sstep(0.0, 0.45, q) * 0.999
                    r = [r[0], r[1] + dy, r[2], r[3] + dy]
                    M = (M[0], M[1], M[2] + dy)
                    if u > 0.001:
                        self.put_speaker(G, src, r, rad, M)
                    af = 1 - sstep(0.0, 0.5, e)
                    if af > 0.001:
                        v = self.view(src, self.full_map(i))
                        G = np.clip(G.astype(np.float32) * (1 - af) + v.astype(np.float32) * af + 0.5, 0, 255).astype(np.uint8)
                else:
                    r, rad, M = self.box_geom(p, e, i)
                    self.put_speaker(G, src, r, rad, M)
                fr = G
                x0, y0, x1, y1 = r
                k = W / 1920.0
                if show.fmt == '16:9' and y1 > self.sub_y - 30 and x0 > W * 0.3:
                    sub_x = lerp(W / 2, max(W * 0.22, x0 / 2), sstep(W * 0.31, W * 0.57, x0))
                elif show.fmt == '16:9' and y1 > self.sub_y - 30 and x1 < W * 0.7:
                    sub_x = lerp(W / 2, min(W * 0.78, (x1 + W) / 2), sstep(W * 0.69, W * 0.43, x1))
                cov_y = clamp((y1 - (self.sub_y - 33)) / 65.0) * clamp(((self.sub_y + 32) - y0) / 65.0)
                cov_x = clamp((x1 - (sub_x - 300 * k)) / (600 * k)) * clamp(((sub_x + 300 * k) - x0) / (600 * k))
                ink = ink_g * (1 - sstep(0.3, 0.6, cov_x * cov_y))
        if self.subs is not None:
            self.subs.draw(fr, t, sub_x, self.sub_y, ink)
        return fr


# ================================================================ commands
def plan_hash(plan):
    return hashlib.sha1((VERSION + json.dumps(plan, sort_keys=True)).encode()).hexdigest()[:16]


def render(plan_path, out, budget=None, part_s=6.0, log=print):
    from . import audio
    plan = load_plan(plan_path)
    show = Show(plan)
    for p in show.problems:
        log('warning: ' + p)
    work = out + '.skywork'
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
    wav = os.path.join(work, 'voice.wav')
    if show.info.get('audio') and audio.master(plan['video'], wav, show.dur, log=log):
        media.run([media.FFMPEG, '-v', 'error', '-y', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                   '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.3f' % (N / FPS), '-movflags', '+faststart', out])
    else:
        media.run([media.FFMPEG, '-v', 'error', '-y', '-i', vid, '-c', 'copy', '-movflags', '+faststart', out])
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


def _el_times(el):
    out = []
    for k, v in el.items():
        if k in TIME_KEYS and isinstance(v, (int, float)):
            out.append((k, v))
        if k in ('a', 'b') and isinstance(v, list) and len(v) > 2 and isinstance(v[2], (int, float)):
            out.append((k, v[2]))
        if k == 'badge' and isinstance(v, list) and len(v) > 1 and isinstance(v[1], (int, float)):
            out.append((k, v[1]))
        if k == 'pins' and isinstance(v, list):
            out += [('pins', x) for x in v if isinstance(x, (int, float))]
        if k == 'items' and isinstance(v, list):
            out += [('items.t', x['t']) for x in v if isinstance(x, dict) and isinstance(x.get('t'), (int, float))]
    return out


def _icons(el):
    out = []
    for k in ('icon',):
        if el.get(k):
            out.append(el[k])
    for k in ('a', 'b'):
        if isinstance(el.get(k), list) and el[k] and el[k][0]:
            out.append(el[k][0])
    if isinstance(el.get('badge'), list) and el['badge']:
        out.append(el['badge'][0])
    for it in el.get('items') or []:
        if isinstance(it, dict):
            if it.get('icon'):
                out.append(it['icon'])
            if isinstance(it.get('badge'), list) and it['badge']:
                out.append(it['badge'][0])
    for r in el.get('rows') or []:
        if isinstance(r, list) and r:
            out.append(r[0])
    if el.get('mark'):
        out.append(el['mark'])
    return out


def check(plan_path, log=print):
    plan = load_plan(plan_path)
    show = Show(plan)
    probs = list(show.problems)
    prev = None
    darks = 0
    for b in show.beats:
        n = b['id'] + 1
        if b['end'] - b['at'] < 1.2:
            probs.append('beat %d: %.1f s is too short (1.2 s at least)' % (n, b['end'] - b['at']))
        if b['at'] < 0 or b['end'] > show.dur + 0.5:
            probs.append('beat %d: outside the video (0–%.1f s)' % (n, show.dur))
        if prev and b['at'] < prev['end'] - 0.05:
            probs.append('beat %d starts before beat %d ends' % (n, prev['id'] + 1))
        if b['layout'] == 'full':
            if b['el'] or b['caps']:
                probs.append('beat %d: the full layout shows only me and the subtitles (no caption or element)' % n)
        else:
            if not b['el'] and not b['caps']:
                probs.append('beat %d: nothing to show (give it an "el" or a "caption")' % n)
            for (tc, txt) in b['caps']:
                if not (b['at'] - 0.3 <= tc <= b['end'] - 0.4):
                    probs.append('beat %d: caption "%s" at %.2f s is outside the beat' % (n, txt, tc))
                nw = len(txt.replace('*', '').split())
                if nw > 5:
                    probs.append('beat %d: caption "%s" has %d words (2–5 read best)' % (n, txt, nw))
            for k, v in _el_times(b['el']):
                if not (b['at'] - 0.3 <= v <= b['end'] + 0.1):
                    probs.append('beat %d: %s = %.2f s is outside the beat (%.2f–%.2f)' % (n, k, v, b['at'], b['end']))
            for ic in _icons(b['el']):
                if ic not in els.ICONS:
                    probs.append('beat %d: unknown icon %r (icons: %s)' % (n, ic, ', '.join(els.ICONS)))
            if b['theme'] == 'dark':
                darks += 1
            if b['el'].get('kind') in ('hero', 'counter') and b['theme'] not in ('accent', 'dark', 'sky', 'light', 'paper'):
                pass
        prev = b
    if darks > 3:
        probs.append('%d dark beats: keep the dark theme for 1–3 contrast moments' % darks)
    ps = show.parts
    for k in range(1, len(ps)):
        gap = ps[k]['a'] - ps[k - 1]['b']
        if gap < 1.4:
            probs.append('parts at %.1f s and %.1f s: leave about 2 s of me full frame between them (now %.1f s)' % (ps[k - 1]['a'], ps[k]['a'], gap))
    log(pace.describe(show.dur, len(show.pauses)))
    probs += pace.check(show.dur, [(p['a0'], p['b0']) for p in ps], show.pauses, show.cues)
    for p in ps:
        if p['layout'] == 'box' and p['b'] - p['a'] < 3.0:
            probs.append('box part at %.1f s is %.1f s long (3 s at least: the box needs 1.35 s to move in and out)' % (p['a'], p['b'] - p['a']))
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
    for k, vals in (('box', ch.get('box16' if fmt == '16:9' else 'box9')), ('in', ch.get('in'))):
        if vals:
            opts = [dict(o, **{k: v}) for o in opts for v in vals]
    fresh = [o for o in opts if (lay, tuple(sorted(o.items()))) not in used] or opts
    o = rng.choice(fresh)
    used.add((lay, tuple(sorted(o.items()))))
    return o


def auto(video, srt, out, fmt='16:9', log=print, seed=None):
    """A first storyboard, different for every video. The video is evaluated first: short or long (the full-frame
    lengths) and where I pause. A seed (from the words and the length, or --seed) then picks this video's own structure:
    how it opens (the sky, or me already in a box), the order of the layouts (box and graphics, never the same look
    twice), where the box sits (8 places in 16:9, 5 in 9:16, the big half-screen boxes included), how it comes in
    (shrink or float up), how the sky comes in (fade, rolling clouds or a push-in), the themes, and a camera move for
    each full-frame stretch."""
    srt_text = open(srt, encoding='utf-8', errors='replace').read()
    cues = parse_srt(srt_text)
    dur = media.probe(video)['dur']
    if seed is None:
        seed = int(hashlib.sha1(('%s|%.2f' % (srt_text, dur)).encode()).hexdigest()[:8], 16)
    rng = random.Random(seed)
    base = os.path.dirname(os.path.abspath(out))
    pauses = pace.find_pauses(video, cues, dur, base)
    pace.write_txt(os.path.join(base, 'pauses.txt'), pauses, dur)
    log(pace.describe(dur, len(pauses)))
    used = set()
    beats = []
    themes = ['sky', 'light', 'paper', 'sky', 'light']
    rng.shuffle(themes)
    n = 0
    parts = pace.draft_parts(dur, pauses, cues, part=(4.5, 10.0))
    opening = rng.choice(['graphics', 'box'])
    if parts and parts[0][0] == 0:                 # the hook: from frame 0 to the first pause, its own way each video
        h = parts.pop(0)[1]
        mw = pace.main_word(cues).capitalize()
        hb = {'at': 0.0, 'end': h, 'layout': opening, 'theme': 'sky', 'hook': True,
              'caption': [[0.3, '*' + mw + '*']], 'el': {'kind': 'card', 'icon': 'check', 'label': mw, 't': 0.4}}
        hb.update(pick_look(rng, opening, fmt, used))
        beats.append(hb)
    last = beats[-1]['layout'] if beats else None
    for k, (a, b) in enumerate(parts):
        lay = rng.choice(['box', 'graphics', 'box']) if last is None else ('graphics' if last == 'box' and rng.random() < 0.6 else 'box' if last == 'graphics' else rng.choice(['box', 'graphics']))
        look = pick_look(rng, lay, fmt, used)
        for (s0, e, txt) in pace.phrases(cues, a, b):
            ws = txt.split()
            kw = key_word(' '.join(ws[:max(1, int(len(ws) * 0.6 + 0.5))]))     # said early in the beat, so its moment falls inside it
            bt = {'at': s0, 'end': e, 'layout': lay, 'theme': themes[n % len(themes)],
                  'caption': [['@' + kw.lower(), '*' + kw.capitalize() + '*']],
                  'el': {'kind': 'card', 'icon': 'check', 'label': kw.capitalize(), 't': '@' + kw.lower()}, 'say': txt}
            bt.update(look)
            beats.append(bt)
            n += 1
        last = lay
    plan = {'video': os.path.relpath(os.path.abspath(video), base), 'srt': os.path.relpath(os.path.abspath(srt), base),
            'format': fmt, 'captions': True, 'seed': seed, 'keys': [], 'catch': [], 'beats': beats}
    with open(out, 'w') as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
    log('seed %d → opening: %s; parts: %s' % (seed, opening, ' → '.join('%s(%s)' % (b['layout'], ','.join(str(b[k]) for k in LOOK_KEYS if k in b))
                                                                  for m, b in enumerate(beats) if m == 0 or b['layout'] != beats[m - 1]['layout'])))
    log('wrote %s: %d beats; the pauses are in pauses.txt (placeholders: replace every caption and element with what is said; '
        'keep the layouts and looks auto chose: they are what makes this video its own)' % (out, len(beats)))


def catalog():
    lines = ['Layouts (the way I appear): full (me full frame, subtitles only), box (me in a rounded box beside the graphics;',
             '         "box": low / right / corner / lowleft / left / cornerl / halfr / halfl in 16:9, low / top / corner / cornerl / cornert in 9:16;',
             '         "in": shrink / float (the box floats up from below)),',
             '         graphics (graphics only; "in": fade / cloud (clouds roll up) / zoom (the footage pushes in onto the sky)).',
             'Themes: sky (blue sky, clouds; hooks, journeys), light (white UI wash; cards, lists), paper (white with ice blobs;',
             '        statements), dark (ink with a glowing planet rim; 1-3 contrast moments), accent (electric blue; one number).',
             'Beat: {"at", "end", "layout", "theme", "caption": [["@word", "Two to *five* words"]], "el": {...},',
             '       "sticker": ["Hadafka", "flag", "@word", "tr"]}   (sticker corner tr / tl / br / bl / b; no "el": the captions alone,',
             '       big, as a statement)', '',
             'Elements:']
    for kind, what, ex in els.CATALOG:
        lines.append('  %-9s %s' % (kind, what))
        lines.append('            ' + ex)
    lines += ['', 'Icons: ' + ', '.join(els.ICONS)]
    return '\n'.join(lines)
