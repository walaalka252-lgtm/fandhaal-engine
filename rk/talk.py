"""Red Kinetic Talk 2: the edit itself.

The speaker is full frame, or beside a white side panel that slides in (the speaker centred in his part), or in a
rounded corner window with a red light running round its edge, or gone for a while (graphics only). In the white
part animated UI elements show what is being said (black cards with a running red edge, glass-and-red icons on
black platforms: a balance, a speedometer, a route to a goal, ranking bars, people, stamps, a 3D road, a timeline,
a rising chart, a long road, lists, grids), on a white field with soft red light. Subtitles: CapCut "Pastel Typing"
in Inter ExtraBold Italic, key words red.

plan.json gives the beats: {"at", "end", "layout": side|window|white, "el": {element}}; between the beats the
speaker is full frame. Times inside an element may be seconds or "@word" (when that word is said).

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

from . import media
from . import pace
from . import draw as D
from .util import clamp, prog, ease_out_cubic, ease_in_out_sine, hexrgb
from . import kit_cards as cards
from . import kit_els as els
from . import kit_glass as glass
from . import looks as L
import random

VERSION = '3.0.0'
FPS = 30
FORMATS = {'9:16': (1080, 1920), '16:9': (1920, 1080)}
LAYOUTS = L.LAYOUTS
DUR = L.DUR
ICONS = ['nav', 'bolt', 'pin', 'road', 'clock', 'hourglass', 'chart', 'dollar', 'star', 'heart', 'users', 'user_check',
         'shield', 'warn', 'ban', 'lock', 'book', 'gear', 'doc', 'chat', 'bulb']
TIME_KEYS = {'t', 't_in', 't_out', 't_go', 't_road', 't_goal', 't_reach', 't_hot', 't_tag', 't_age', 't_all', 't_label',
             't_icon', 't_draw', 't_big', 't_fill', 't_chip'}
RAMP = 230


def col(h):
    return np.array(hexrgb(h), np.float32)


INK, WHITE = col('#1A1A1A'), np.ones(3, np.float32)
RED, RED_L = col('#E0182D'), col('#FF4A52')
LAV_LIGHT, PINK_LIGHT = col('#C9C2EC'), col('#F6B6C1')
LAV, PINK, PASTEL_RED = col('#BBA8F8'), col('#F7B2E0'), col('#FF9DB0')


def sstep(e0, e1, x):
    if x <= e0:
        return 0.0
    if x >= e1:
        return 1.0
    u = (x - e0) / (e1 - e0)
    return u * u * (3 - 2 * u)


def eio(u):
    u = clamp(u)
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def lerp(a, b, u):
    return a + (b - a) * u


# ================================================================ SRT and word times
def parse_srt(text):
    cues = []
    for block in re.split(r'\n\s*\n', text.replace('\r', '').strip()):
        lines = [l.strip() for l in block.strip().splitlines() if l.strip()]
        tl = next((l for l in lines if '-->' in l), None)
        if not tl:
            continue
        a, b = [s.strip() for s in tl.split('-->')]

        def sec(s):
            s = s.split()[0].replace(',', '.')
            p = s.split(':')
            while len(p) < 3:
                p.insert(0, '0')
            return int(p[0]) * 3600 + int(p[1]) * 60 + float(p[2])
        words = re.sub(r'<[^>]+>', '', ' '.join(lines[lines.index(tl) + 1:])).strip()
        if words:
            cues.append({'start': sec(a), 'end': sec(b), 'text': re.sub(r'\s+', ' ', words)})
    return cues


def word_time(cues, word, after=0.0, lead=0.1):
    """When `word` (or words) is said: the first cue ending after `after` that holds it, its time inside the cue
    estimated from the letters before it."""
    w = word.lower().strip()
    for c in cues:
        if c['end'] < after:
            continue
        txt = c['text'].lower()
        j = txt.find(w)
        while j >= 0:
            t = c['start'] + (c['end'] - c['start']) * j / max(1, len(txt)) - lead
            if t >= after - 0.6:
                return t
            j = txt.find(w, j + 1)
    return None


def resolve_time(v, cues, after, problems=None, where=''):
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str) and v.startswith('@'):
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
    """Copy of an element with every time resolved to seconds."""
    if isinstance(el, list):
        return [resolve_el(x, cues, after, problems, where) for x in el]
    if not isinstance(el, dict):
        return el
    out = {}
    for k, v in el.items():
        if k in TIME_KEYS and v is not None:
            out[k] = resolve_time(v, cues, after, problems, where + '.' + k)
        elif k == 'kicker' and isinstance(v, (list, tuple)) and len(v) == 2:
            out[k] = (str(v[0]), resolve_time(v[1], cues, after, problems, where + '.kicker'))
        elif k in ('left', 'right') and isinstance(v, dict):
            out[k] = resolve_el(v, cues, after, problems, where + '.' + k)
        elif k in ('parts', 'items', 'rows') and isinstance(v, list):
            out[k] = [resolve_el(x, cues, after, problems, where + '.' + k) if isinstance(x, dict) else x for x in v]
        elif k == 'chips' and isinstance(v, dict):
            out[k] = {kk: tuple(vv) if isinstance(vv, list) else vv for kk, vv in v.items()}
        elif k in ('float', 'bgfloat') and isinstance(v, list):
            out[k] = [tuple(x) for x in v]
        elif k == 'age' and isinstance(v, list):
            out[k] = tuple(v)
        else:
            out[k] = v
    return out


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
    """Everything the render needs, worked out once from the plan: cues, beats with times, layout periods."""

    def __init__(self, plan, info=None):
        self.plan = plan
        self.fmt = plan.get('format', '9:16')
        if self.fmt not in FORMATS:
            raise ValueError('format must be 9:16 or 16:9')
        self.W, self.H = FORMATS[self.fmt]
        self.info = info or media.probe(plan['video'])
        self.dur = float(self.info['dur'])
        with open(plan['srt'], encoding='utf-8-sig') as f:
            self.cues = parse_srt(f.read())
        self.tcues = [(c['start'], c['end'], c['text']) for c in self.cues]
        try:                                   # where I pause: the moves start there (pace.py)
            self.pauses = pace.find_pauses(plan['video'], self.tcues, self.dur, plan.get('_dir'))
        except Exception:
            self.pauses = []
        self.problems = []
        beats = []
        for i, b in enumerate(plan.get('beats', [])):
            at = resolve_time(b['at'], self.cues, 0.0, self.problems, 'beat %d at' % (i + 1))
            end = resolve_time(b['end'], self.cues, at, self.problems, 'beat %d end' % (i + 1))
            lay = b.get('layout', 'window')
            if lay not in LAYOUTS:
                self.problems.append('beat %d: layout must be one of %s (not %r)' % (i + 1, ', '.join(LAYOUTS), lay))
                lay = 'window'
            el = resolve_el(b.get('el') or {}, self.cues, at - 0.5, self.problems, 'beat %d' % (i + 1))
            el['t1'] = end
            if lay == 'title':
                el['_times'] = []
                after = max(0.0, at - 0.3)
                for w in str(el.get('text', '')).split():
                    tw = word_time(self.cues, ' ' + w.strip('.,!?').lower() + ' ', after) or word_time(self.cues, w.strip('.,!?').lower(), after)
                    ok = tw is not None and tw < end and (not el['_times'] or el['_times'][-1] is None or tw > el['_times'][-1] + 0.05)
                    el['_times'].append(tw if ok else None)
                    if ok:
                        after = tw + 0.12
            look = {k: b[k] for k in L.LOOK_KEYS if k in b}
            beats.append({'id': i, 'at': at, 'end': end, 'layout': lay, 'el': el, 'look': look})
        beats.sort(key=lambda x: x['at'])
        self.beats = beats
        self.periods = self.make_periods()
        prev = None
        for b in beats:
            p = b['period']
            b['vis'] = max(b['at'] - 0.05, p['o0'] + 0.45 * (p['o1'] - p['o0']))
            if prev is not None and prev['period'] is p:          # one card leaves before the next one comes
                b['vis'] = max(b['vis'], prev['end'] + 0.32)
            prev = b
        self.red = set(w.lower() for w in plan.get('red', []))
        self.chunks = chunk_cues(self.cues, self.red)

    def make_periods(self):
        P = []
        for b in self.beats:
            if P and P[-1]['layout'] == b['layout'] and b['at'] - P[-1]['end'] < 1.2:
                P[-1]['end'] = max(P[-1]['end'], b['end'])
                P[-1]['beats'].append(b)
            else:
                P.append({'layout': b['layout'], 'start': b['at'], 'end': b['end'], 'beats': [b], 'look': dict(b['look'])})
            b['period'] = P[-1]
        for p in P:
            d = DUR[p['layout']]
            p['din'] = p['dout'] = d
        for a, b in zip(P, P[1:]):                    # two layouts too close: shorten their moves to fit the gap
            gap = b['start'] - a['end']
            need = 0.9 * a['dout'] + 0.8 * b['din']
            if gap < need:
                k = max(0.0, gap) / need
                a['dout'] = max(0.3, a['dout'] * k)
                b['din'] = max(0.3, b['din'] * k)
        for p in P:
            p['o0'], p['o1'] = p['start'] - 0.8 * p['din'], p['start'] + 0.2 * p['din']
            p['c0'], p['c1'] = p['end'] - 0.1 * p['dout'], p['end'] + 0.9 * p['dout']
            q = pace.before(self.pauses, p['start']) if self.pauses else None
            if q and p['o0'] < q[0]:            # the move in starts when I stop speaking, never during my last words
                p['o0'] = q[0]
                p['o1'] = max(p['o1'], p['o0'] + p['din'])
            r = pace.after(self.pauses, p['end']) if self.pauses else None
            if r and p['c0'] < r[0]:            # and the move back starts when I stop again
                d = r[0] - p['c0']
                p['c0'] += d
                p['c1'] += d
            if p['start'] < 0.3:                # the hook: in from the very first frame
                p['o0'] = p['o1'] = -0.01
                if p['layout'] == 'glass':       # the glass panel slides in over the first second, I glide aside
                    p['o0'], p['o1'] = 0.0, 0.9
        for a, b in zip(P, P[1:]):
            if b['o0'] < a['c1']:
                mid = (a['c1'] + b['o0']) / 2
                a['c1'], b['o0'] = min(a['c1'], mid), max(b['o0'], mid)
                a['c0'] = min(a['c0'], a['c1'] - 0.3)
                b['o1'] = max(b['o1'], b['o0'] + 0.3)
        # the full-frame stretches: one camera move each (seeded, so each video gets its own)
        rng = random.Random(int(self.plan.get('seed', 0)) * 7 + 3)
        self.cam = (rng.uniform(16, 24), rng.uniform(0, 6.28), rng.uniform(20, 30), rng.uniform(0, 6.28))
        edges = [0.0] + [x for p in P for x in (p['o0'], p['c1'])] + [self.dur]
        self.full = []
        prev = None
        for a, b in zip(edges[::2], edges[1::2]):
            mv = self.plan.get('full_moves', {}).get(str(len(self.full))) or rng.choice([m for m in L.FULL_MOVES if m != prev])
            self.full.append((mv, a, b))
            prev = mv
        return P

    def full_move(self, t):
        for mv, a, b in getattr(self, 'full', []):
            if a - 0.05 <= t <= b + 0.05:
                return mv, a, b
        return 'static', 0.0, 1.0

    def state(self, t):
        """(layout or 'full', e 0..1, period)."""
        for p in self.periods:
            if p['o0'] <= t <= p['c1']:
                if t < p['o1']:
                    e = eio((t - p['o0']) / max(1e-6, p['o1'] - p['o0']))
                elif t <= p['c0']:
                    e = 1.0
                else:
                    e = 1 - eio((t - p['c0']) / max(1e-6, p['c1'] - p['c0']))
                return p['layout'], e, p
        return 'full', 0.0, None


# ================================================================ subtitles (CapCut Pastel Typing)
def chunk_cues(cues, red, max_chars=36):
    out = []
    for k, c in enumerate(cues):
        words, total = c['text'].split(), len(c['text'])
        n = max(1, math.ceil(total / max_chars))
        chunks, cur = [], []
        for w in words:
            cand = ' '.join(cur + [w])
            if cur and len(cand) > total / n + 5 and len(chunks) < n - 1:
                chunks.append(' '.join(cur))
                cur = [w]
            else:
                cur.append(w)
        chunks.append(' '.join(cur))
        lens = [len(x) + 1 for x in chunks]
        tot, acc, dur = sum(lens), 0, c['end'] - c['start']
        for txt in chunks:
            s = c['start'] + dur * acc / tot
            acc += len(txt) + 1
            out.append({'start': s, 'end': c['start'] + dur * acc / tot, 'text': txt, 'red': red})
    for k, c in enumerate(out):
        nxt = out[k + 1]['start'] if k + 1 < len(out) else 1e9
        c['hold'] = min(nxt, c['end'] + 0.6)
    return out


class Pastel:
    """Each letter pops in (small → big → its size) in a pastel tint and settles to its colour; red key words.
    On white: ink letters. On the video: pastel letters that turn white once the line is typed, soft shadow."""

    def __init__(self, chunks, size):
        self.chunks, self.size = chunks, size
        self.gc, self.lc = {}, {}

    def glyph(self, ch, sc):
        b = int(round(sc * 20))
        key = (ch, b)
        if key in self.gc:
            return self.gc[key]
        if (ch, 20) not in self.gc:
            T = D.Text(ch, 'xb_i', self.size)
            x0, y0, x1, y1 = T.bbox
            self.gc[(ch, 20)] = (np.ascontiguousarray(T.alpha[y0:y1, x0:x1]),
                                 T.left + T.adv * 0.5 + self.size * 0.05 - x0, T.base - T.cap * 0.3 - y0)
        a, ax, ay = self.gc[(ch, 20)]
        if b != 20:
            s = b / 20.0
            h, w = a.shape
            nw, nh = max(1, int(round(w * s))), max(1, int(round(h * s)))
            a2 = cv2.resize(a, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
            self.gc[key] = (np.clip(a2, 0, 1), ax * nw / w, ay * nh / h)
        return self.gc[key]

    def layout(self, k, max_w):
        key = (k, int(max_w))
        if key in self.lc:
            return self.lc[key]
        c = self.chunks[k]
        lines = D.wrap(c['text'], 'xb_i', self.size, max_w, max_lines=3)
        if len(lines) == 2:
            ws = c['text'].split()
            best = None
            for cut in range(1, len(ws)):
                a, b = ' '.join(ws[:cut]), ' '.join(ws[cut:])
                wa, wb = D.measure(a, 'xb_i', self.size), D.measure(b, 'xb_i', self.size)
                if max(wa, wb) <= max_w and (best is None or max(wa, wb) < best[0]):
                    best = (max(wa, wb), [a, b])
            if best:
                lines = best[1]
        out, n0 = [], 0
        for ln in lines:
            T = D.Text(ln, 'xb_i', self.size)
            flags = np.zeros(len(ln), bool)
            for m in re.finditer(r"[\w']+", ln):
                if m.group(0).lower() in c['red']:
                    flags[m.start():m.end()] = True
            out.append({'line': ln, 'xs': list(T.xs), 'adv': T.adv, 'n0': n0, 'red': flags})
            n0 += len(ln)
        self.lc[key] = (out, n0)
        return out, n0

    def active(self, t):
        for k, c in enumerate(self.chunks):
            if c['start'] - 0.01 <= t < c['hold']:
                return k
        return None

    def draw(self, frame, t, cx, base_y, max_w, w_ink):
        k = self.active(t)
        if k is None:
            return
        c = self.chunks[k]
        lines, N = self.layout(k, max_w)
        type_dur = min(0.92 * (c['end'] - c['start']), N * 0.058)
        t_done = c['start'] + type_dur
        out_a = 1.0 - prog(t, c['hold'] - 0.1, 0.1)
        v = sstep(t_done + 0.05, t_done + 0.45, t)
        S = self.size
        lh = S * 1.22
        nl = len(lines)
        for li, Ln in enumerate(lines):
            yb = base_y - (nl - 1 - li) * lh
            padx, top = int(S * 0.9), int(S * 1.7)
            buf = np.zeros((int(top + S * 0.8), int(Ln['adv'] + 2 * padx), 4), np.float32)
            for q, ch in enumerate(Ln['line']):
                idx = Ln['n0'] + q
                dt = t - (c['start'] + idx / max(1, N) * type_dur)
                if dt < 0:
                    break
                if ch == ' ':
                    continue
                if dt < 0.035:
                    sc = 0.4 + 1.15 * ease_out_cubic(dt / 0.035)
                elif dt < 0.11:
                    sc = 1.55 - 0.55 * ease_in_out_sine((dt - 0.035) / 0.075)
                else:
                    sc = 1.0
                op = 0.35 + 0.65 * clamp(dt / 0.06)
                u = sstep(0.02, 0.24, dt)
                if Ln['red'][q]:
                    cl = PINK_LIGHT * (1 - u) + RED * u
                    cd = PASTEL_RED * (1 - v) + RED_L * v
                else:
                    mix = 0.5 + 0.5 * math.sin(idx * 0.55)
                    cl = LAV_LIGHT * (1 - u) + INK * u
                    cd = (LAV * (1 - mix) + PINK * mix) * (1 - v) + WHITE * v
                cc = cl * w_ink + cd * (1 - w_ink)
                a, ax, ay = self.glyph(ch, sc)
                nx = Ln['xs'][q + 1] if q + 1 < len(Ln['xs']) else Ln['adv']
                gx = padx + Ln['xs'][q] + (nx - Ln['xs'][q]) * 0.5 + S * 0.05
                gy = top - S * 0.727 * 0.3
                D.blend_spr(buf, D.to_sprite(a * op, cc), gx - ax, gy - ay)
            x = cx - Ln['adv'] / 2 - padx
            y = yb - top
            if w_ink < 0.98:
                sh = cv2.GaussianBlur(buf[..., 3], (0, 0), S * 0.13) * (0.62 * (1 - w_ink))
                D.blend(frame, np.concatenate([np.zeros(sh.shape + (3,), np.float32), sh[..., None]], axis=2), x, y + S * 0.06, op=out_a)
            D.blend(frame, buf, x, y, op=out_a)


# ================================================================ the speaker (camera maps)
def cover(sw, sh, region, face, target, zoom=1.0):
    """Scale + offset so the source covers `region` (x, y, w, h), its face as near `target` as the edges allow."""
    x, y, w, h = region
    s = max(w / sw, h / sh) * zoom
    return fit(sw, sh, region, s, target[0] - face[0] * s, target[1] - face[1] * s)


def fit(sw, sh, region, s, ox, oy):
    x, y, w, h = region
    ox = max(min(ox, x), x + w - sw * s)
    oy = max(min(oy, y), y + h - sh * s)
    return s, ox, oy


def blend_map(m0, m1, e, face, sw, sh, region):
    """Between two camera maps: the scale and the face's place on screen move together."""
    s = lerp(m0[0], m1[0], e)
    fx = lerp(face[0] * m0[0] + m0[1], face[0] * m1[0] + m1[1], e)
    fy = lerp(face[1] * m0[0] + m0[2], face[1] * m1[0] + m1[2], e)
    return fit(sw, sh, region, s, fx - face[0] * s, fy - face[1] * s)


def warp(src, m, w, h):
    s, ox, oy = m
    A = np.float32([[s, 0, ox], [0, s, oy]])
    return cv2.warpAffine(src, A, (max(1, int(w)), max(1, int(h))), flags=cv2.INTER_CUBIC if s > 1.02 else cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_REPLICATE)


_SH = {}


def paste_rounded(dst, src, x, y, r, shadow=0.0):
    h, w = src.shape[:2]
    x, y = int(round(x)), int(round(y))
    if w < 4 or h < 4:
        return
    if shadow > 0.01:
        key = (w // 8, h // 8, int(r) // 8)
        if key not in _SH:
            if len(_SH) > 300:
                _SH.clear()
            sm = D.rrect_alpha(max(8, w // 4), max(8, h // 4), max(1, r / 4))
            sm = cv2.GaussianBlur(np.pad(sm, 14), (0, 0), 6)
            _SH[key] = cv2.resize(sm, (w + 112, h + 112))
        sh = _SH[key] * shadow
        D.blend(dst, np.concatenate([np.zeros(sh.shape + (3,), np.float32), sh[..., None]], axis=2), x - 56, y - 56 + 24)
    a = D.rrect_alpha(w, h, max(1, r))
    D.blend(dst, np.concatenate([src * a[..., None], a[..., None]], axis=2), x, y)


# ================================================================ face track
def face_track(path, info, work, log=print):
    """Smoothed face centre (source px of the decode size) per output frame."""
    tj = os.path.join(work, 'track.json')
    try:
        from .track import Track
        if os.path.exists(tj):
            tr = Track.load(tj)
        else:
            log('analysing the face…')
            tr = Track.analyze(path, info, fps=6.0, log=lambda *a: None, use_mask=False)
            tr.save(tj)
        t = tr.t
        f = tr.face
        cx, cy = (f[:, 0] + f[:, 2]) / 2, (f[:, 1] + f[:, 3]) / 2
        ok = np.isfinite(cx) & np.isfinite(cy)
        if ok.sum() == 0:
            raise ValueError('no face')
        t, cx, cy = t[ok], cx[ok], cy[ok]
    except Exception as e:
        log('face: not found (%s); the camera keeps the centre' % e)
        t, cx, cy = np.array([0.0]), np.array([0.5]), np.array([0.4])
    n = int(info['dur'] * FPS) + 2
    tt = np.arange(n) / FPS
    fx, fy = np.interp(tt, t, cx), np.interp(tt, t, cy)
    k = 31                                      # about a second: the camera moves with the speaker, never jitters
    ker = np.ones(k) / k
    sm = lambda v: np.convolve(np.pad(v, k // 2, mode='edge'), ker, 'valid')
    return sm(fx), sm(fy)


# ================================================================ one frame
class Renderer(L.Looks):
    def __init__(self, show, work, log=print):
        self.S, self.work, self.log = show, work, log
        W, H = show.W, show.H
        iw, ih = show.info['w'], show.info['h']
        k = min(1.0, 1920.0 / max(iw, ih))
        self.sw, self.sh = int(round(iw * k / 2)) * 2, int(round(ih * k / 2)) * 2
        self.fx, self.fy = face_track(show.plan['video'], show.info, work, log)
        self.subs = Pastel(show.chunks, 54 if show.fmt == '16:9' else 64)
        self.cache = {}
        if show.fmt == '16:9':
            self.x_side = 900.0
            self.win = (40.0, H - 40.0 - 420.0, 630.0, 420.0)
        else:
            self.win = (40.0, H - 80.0 - 400.0, 600.0, 400.0)
        self.sub_w = []
        for c in show.chunks:
            ws = []
            for i in range(int(c['start'] * FPS), int(c['hold'] * FPS) + 1, 3):
                lay, e, p = show.state(i / FPS)
                ws.append(self.sub_spot2(lay, e, p)[2])
            self.sub_w.append(max(480, min(ws)) if ws else 1400)

    # -- where the subtitles go: (centre x, baseline, max width, ink 0..1)
    def sub_spot(self, lay, e):
        W, H = self.S.W, self.S.H
        if self.S.fmt == '16:9':
            if lay == 'side':
                cl = self.x_side
                return lerp(960, (cl + 1920) / 2 + 10, e), 990, (1920 - cl - 140) if e > 0.25 else 1400, sstep(0.45, 0.85, e)
            if lay == 'window':
                pr = self.win[0] + self.win[2]
                return lerp(960, (pr + 1920) / 2, e), 990, (1920 - pr - 140) if e > 0.25 else 1400, sstep(0.45, 0.85, e)
            if lay == 'white':
                return 960, 990, 1400, e
            return 960, 990, 1400, 0.0
        if lay == 'side':
            return W / 2, lerp(1560, 1790, e), 960, sstep(0.2, 0.45, e)
        if lay == 'window':
            return W / 2, lerp(1560, self.win[1] - 60, e), 960, sstep(0.45, 0.85, e)
        if lay == 'white':
            return W / 2, lerp(1560, 1640, e), 960, e
        return W / 2, 1560, 960, 0.0

    def chunk_w(self, t):
        for k, c in enumerate(self.S.chunks):
            if c['start'] - 0.01 <= t < c['hold']:
                return self.sub_w[k]
        return 1400

    # -- the graphics
    def draw_beats(self, frame, t, reg, g):
        if reg is None or g <= 0.01:
            return
        cx, cy = (reg[0] + reg[2]) / 2, (reg[1] + reg[3]) / 2
        size = (reg[2] - reg[0], reg[3] - reg[1])
        fmt = '16' if self.S.fmt == '16:9' else '9'
        for b in self.S.beats:
            if not (b['at'] - 0.9 <= t <= b['end'] + 0.5):
                continue
            if b['layout'] == 'title':
                continue
            key = (b['id'], int(size[0]), int(size[1]))
            if key not in self.cache:
                if len(self.cache) > 40:
                    self.cache.clear()
                self.cache[key] = els.make(dict(b['el']), size[0], size[1], fmt)
            self.cache[key].draw(frame, t, cx, cy, g, b['vis'], b['end'])

    def frame(self, src_u8, i):
        """src_u8: the decoded source frame (sh, sw, 3) uint8 → output frame (H, W, 3) uint8."""
        S = self.S
        W, H = S.W, S.H
        t = i / FPS
        lay, e, p = S.state(t)
        M = src_u8.astype(np.float32) * (1 / 255.0)
        face = (self.fx[min(i, len(self.fx) - 1)] * self.sw, self.fy[min(i, len(self.fy) - 1)] * self.sh)
        full_reg = (0, 0, W, H)
        z, drift = self.full_zoom(t)
        m_full = cover(self.sw, self.sh, full_reg, face, (W / 2 + drift * W, H * (0.42 if W > H else 0.40)), zoom=z)
        if lay == 'full' or e <= 0.0005:
            out = warp(M, m_full, W, H)
        else:
            out = self.compose(M, t, lay, e, face, m_full, p)
        cx, by, mw, ink = self.sub_spot2(lay, e, p)
        if lay == 'title':
            ink = 0.0
        if S.plan.get('captions', True):
            self.subs.draw(out, t, cx, by, self.chunk_w(t), ink)
        return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)

    def frame16(self, M, t, lay, e, face, m_full):
        W, H = 1920, 1080
        if lay == 'side':
            xs_ = self.x_side
            xp = (W + RAMP) - (W + RAMP - xs_) * e
            dx = xp - xs_
            f = cards.background(t, W, H, dx=dx)
            self.draw_beats(f, t, (xs_ + 70 + dx, 130, 1860 + dx, 845), sstep(0.0, 0.55, e))
            vis_w = min(W, xp)
            m_side = cover(self.sw, self.sh, (0, 0, xs_, H), face, ((xs_ - RAMP / 2) / 2, H * 0.42), zoom=1.15)
            m = blend_map(m_full, m_side, e, face, self.sw, self.sh, (0, 0, vis_w, H))
            clean = int(min(W, math.ceil(xp)))
            if clean > 0:
                spk = warp(M, m, clean, H)
                xs = np.arange(clean, dtype=np.float32)
                rp = np.clip((xp - xs) / RAMP, 0, 1)
                rp = (rp * rp * (3 - 2 * rp))[None, :, None]
                f[:, :clean] = f[:, :clean] * (1 - rp) + spk * rp
            return f
        f = cards.background(t, W, H)
        if lay == 'window':
            wx, wy, ww, wh = self.win
            self.draw_beats(f, t, (110, 80, 1810, wy - 40), e)
            rect = (lerp(0, wx, e), lerp(0, wy, e), lerp(W, ww, e), lerp(H, wh, e))
            x, y, w, h = [int(round(v)) for v in rect]
            m_win = cover(self.sw, self.sh, (wx, wy, ww, wh), face, (wx + ww / 2, wy + wh * 0.46))
            m = blend_map(m_full, m_win, e, face, self.sw, self.sh, (x, y, w, h))
            spk = warp(M, (m[0], m[1] - x, m[2] - y), w, h)
            r = 0.3 * wh * sstep(0.0, 0.5, e)
            paste_rounded(f, spk, x, y, r, shadow=0.16 * e)
            cards.window_glow(f, x, y, w, h, r, t, strength=sstep(0.2, 0.9, e))
            return f
        # white: the speaker steps back and fades, the graphics take the frame
        self.draw_beats(f, t, (160, 130, 1760, 860), 1.0)
        if e < 0.999:
            m_back = (m_full[0] * 0.94, m_full[1] + W * 0.03 * m_full[0], m_full[2] + H * 0.03 * m_full[0])
            m = (lerp(m_full[0], m_back[0], e), lerp(m_full[1], m_back[1], e), lerp(m_full[2], m_back[2], e))
            spk = warp(M, m, W, H)
            a = 1 - e
            f = f * (1 - a) + spk * a
        return f

    def frame9(self, M, t, lay, e, face, m_full):
        W, H = 1080, 1920
        f = cards.background(t, W, H)
        if lay == 'side':
            yp = H - 960 * e
            self.draw_beats(f, t, (60, yp + 60, 1020, yp + 620), sstep(0.0, 0.55, e))
            hs = int(min(H, yp + 120))
            m_side = cover(self.sw, self.sh, (0, 0, W, 1080), face, (W / 2, 1080 * 0.45), zoom=1.35)
            m = blend_map(m_full, m_side, e, face, self.sw, self.sh, (0, 0, W, hs))
            part = warp(M, m, W, hs)
            if hs < H:
                fd = np.clip((hs - np.arange(hs, dtype=np.float32)) / 240.0, 0, 1)
                fd = (fd * fd * (3 - 2 * fd))[:, None, None]
                f[:hs] = f[:hs] * (1 - fd) + part * fd
            else:
                f[:hs] = part
            return f
        if lay == 'window':
            wx, wy, ww, wh = self.win
            self.draw_beats(f, t, (60, 120, 1020, wy - 250), e)
            rect = (lerp(0, wx, e), lerp(0, wy, e), lerp(W, ww, e), lerp(H, wh, e))
            x, y, w, h = [int(round(v)) for v in rect]
            m_win = cover(self.sw, self.sh, (wx, wy, ww, wh), face, (wx + ww / 2, wy + wh * 0.46))
            m = blend_map(m_full, m_win, e, face, self.sw, self.sh, (x, y, w, h))
            spk = warp(M, (m[0], m[1] - x, m[2] - y), w, h)
            r = 0.3 * wh * sstep(0.0, 0.5, e)
            paste_rounded(f, spk, x, y, r, shadow=0.16 * e)
            cards.window_glow(f, x, y, w, h, r, t, strength=sstep(0.2, 0.9, e))
            return f
        self.draw_beats(f, t, (60, 260, 1020, 1460), 1.0)
        if e < 0.999:
            m_back = (m_full[0] * 0.94, m_full[1] + W * 0.03 * m_full[0], m_full[2] + H * 0.03 * m_full[0])
            m = (lerp(m_full[0], m_back[0], e), lerp(m_full[1], m_back[1], e), lerp(m_full[2], m_back[2], e))
            spk = warp(M, m, W, H)
            a = 1 - e
            f = f * (1 - a) + spk * a
        return f


# ================================================================ commands
def plan_hash(plan):
    return hashlib.sha1((VERSION + json.dumps(plan, sort_keys=True)).encode()).hexdigest()[:16]


def render(plan_path, out, budget=None, part_s=6.0, log=print):
    plan = load_plan(plan_path)
    show = Show(plan)
    for p in show.problems:
        log('warning: ' + p)
    work = out + '.rkwork'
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
        wr = media.Writer(os.path.join(work, name + '.tmp.mp4'), show.W, show.H, FPS)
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
    if show.info.get('audio'):
        wav, norm = os.path.join(work, 'voice.wav'), os.path.join(work, 'voice_norm.wav')
        media.extract_audio(plan['video'], wav)
        try:
            from .audio import loudnorm
            loudnorm(wav, norm)
        except Exception:
            norm = wav
        media.run([media.FFMPEG, '-v', 'error', '-y', '-i', vid, '-i', norm, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                   '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out])
    else:
        shutil.copy(vid, out)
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
    times = []
    for b in show.beats:
        times.append(round(b['at'] + 0.62 * (b['end'] - b['at']), 2))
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


def check(plan_path, log=print):
    plan = load_plan(plan_path)
    show = Show(plan)
    probs = list(show.problems)
    prev = None
    for b in show.beats:
        n = b['id'] + 1
        if b['end'] - b['at'] < 1.2:
            probs.append('beat %d: %.1f s is too short to read (1.2 s at least)' % (n, b['end'] - b['at']))
        if b['at'] < 0 or b['end'] > show.dur + 0.5:
            probs.append('beat %d: outside the video (0–%.1f s)' % (n, show.dur))
        if prev and b['at'] < prev['end'] - 0.05:
            probs.append('beat %d starts before beat %d ends' % (n, prev['id'] + 1))
        el = b['el']

        def times(x, path=''):
            if isinstance(x, dict):
                for k, v in x.items():
                    if k in TIME_KEYS and isinstance(v, (int, float)):
                        yield path + k, float(v)
                    elif k == 'kicker' and isinstance(v, tuple):
                        yield path + 'kicker', float(v[1])
                    else:
                        yield from times(v, path + k + '.')
            elif isinstance(x, (list, tuple)):
                for j, v in enumerate(x):
                    yield from times(v, path)
        for k, v in times(el):
            if k.endswith('t_out') or k.endswith('t_in'):
                continue
            if v > b['end'] - 0.25 or v < b['at'] - 1.0:
                probs.append('beat %d: %s is at %.2f s, outside the beat (%.2f–%.2f s): move the beat or pick another word'
                             % (n, k, v, b['at'], b['end']))
        if b['layout'] == 'title':
            if not str(el.get('text', '')).strip():
                probs.append('beat %d: a title beat needs "el": {"kind": "title", "text": "..."}' % n)
            prev = b
            continue
        try:
            els.make(dict(el), 960, 560, '9')
        except Exception as e:
            probs.append('beat %d: the element does not build (%s: %s)' % (n, type(e).__name__, e))
        for ic in re.findall(r"'icon': '(\w+)'|\('(\w+)', -?[\d.]+, -?[\d.]+, \d+\)", repr(el)):
            for x in ic:
                if x and x not in ICONS:
                    probs.append('beat %d: no icon "%s" (icons: %s)' % (n, x, ', '.join(ICONS)))
        prev = b
    for a, b in zip(show.periods, show.periods[1:]):
        if b['start'] - a['end'] < 0.6:
            probs.append('%s at %.1f s and %s at %.1f s are too close; leave at least 0.6 s of full frame between two layouts (or use one layout)'
                         % (a['layout'], a['end'], b['layout'], b['start']))
    log(pace.describe(show.dur, len(show.pauses)))
    probs += pace.check(show.dur, [(p['start'], p['end']) for p in show.periods], show.pauses, show.tcues)
    if not probs:
        log('OK: %d beats, %d layout periods, %.1f s' % (len(show.beats), len(show.periods), show.dur))
    for p in probs:
        log('- ' + p)
    return probs


STOP = set('waa iyo oo ah ka ku u la in inuu inay inaad ayaa baa waxa waxaa waxay wuxuu ee kale haddii hadda marka '
           'sida sidaas kaas taas tan kan wax qof aad uu ay aan ma mid ka mid the and a to of in is it that for on you i we'.split())


def key_word(text):
    ws = [w.strip('.,!?;:"\'()') for w in text.split()]
    ws = [w for w in ws if w and w.lower() not in STOP]
    return (max(ws, key=len) if ws else (text.split() or ['…'])[0]).upper()


def seed_of(srt_text, dur):
    return int(hashlib.sha1(('%s|%.2f' % (srt_text, dur)).encode()).hexdigest()[:8], 16)


def pick_look(rng, lay, fmt, used):
    """A look for a part that the parts before it in this video have not used yet, if there is one."""
    ch = L.CHOICES.get(lay, {})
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
    lengths) and where I pause. Then a seed (from the words and the length, or --seed) picks this video's own
    structure: how it opens (graphics, kinetic title over me, me in a window, me cut out, me beside the panel), the
    order of the layouts (side, window, white, frame, glass, never the same twice in a row), and each part's look
    (which side, which corner, which window shape, how it comes in), and the camera move of each full-frame stretch.
    Then you rewrite every element to show what is said (run.py els)."""
    info = media.probe(video)
    with open(srt, encoding='utf-8-sig') as f:
        srt_text = f.read()
    cues = parse_srt(srt_text)
    dur = info['dur']
    if seed is None:
        seed = seed_of(srt_text, dur)
    rng = random.Random(seed)
    tc = [(c['start'], c['end'], c['text']) for c in cues]
    base = os.path.dirname(os.path.abspath(out)) or '.'
    pauses = pace.find_pauses(video, tc, dur, base)
    pace.write_txt(os.path.join(base, 'pauses.txt'), pauses, dur)
    log(pace.describe(dur, len(pauses)))
    used = set()
    beats = []
    parts = pace.draft_parts(dur, pauses, tc, part=(4.5, 10.0))
    opening = rng.choice(['white', 'window', 'frame', 'glass', 'side'])
    if parts and parts[0][0] == 0:                 # the hook: from frame 0 to the first pause, its own way each video
        h = parts.pop(0)[1]
        said = ' '.join(c[2] for c in tc if c[0] < h)
        hb = {'at': 0.0, 'end': h, 'layout': opening, 'hook': True}
        hb.update(pick_look(rng, opening, fmt, used))
        if opening == 'title':
            words = [w.strip('.,!?') for w in said.split()][:6]
            hb['el'] = {'kind': 'title', 'text': ' '.join(words), 'red': [pace.main_word(tc).lower()]}
        else:
            hb['el'] = {'kind': 'hero', 'icon': 'star', 'label': pace.main_word(tc)}
        hb['say'] = 'HOOK (' + opening + '): the main idea of the video in the strongest picture; ' + said
        beats.append(hb)
    pool = ['side', 'window', 'white', 'frame', 'glass']
    last = beats[-1]['layout'] if beats else None
    for k, (a, b) in enumerate(parts):
        cand = [x for x in pool if x != last]
        if k == len(parts) - 1:
            cand = [x for x in cand if x != 'title'] or cand
        lay = rng.choice(cand)
        look = pick_look(rng, lay, fmt, used)
        ph = pace.phrases(tc, a, b)
        if lay == 'title':                          # a title part holds one phrase; the rest of the part goes full
            ph = ph[:1]
        for (s, e, txt) in ph:
            if lay == 'title':
                el = {'kind': 'title', 'text': ' '.join(txt.split()[:6]), 'red': [key_word(txt).lower()]}
            else:
                el = {'kind': 'hero', 'icon': 'star', 'label': key_word(txt)}
            bt = {'at': s, 'end': e, 'layout': lay, 'el': el, 'say': txt}
            bt.update(look)
            beats.append(bt)
        last = lay
    plan = {'video': os.path.relpath(video, base),
            'srt': os.path.relpath(srt, base), 'seed': seed,
            'format': fmt, 'captions': True,
            'red': sorted(set((b['el'].get('label') or '').lower() for b in beats if b['el'].get('label')))[:40], 'beats': beats}
    with open(out, 'w') as f:
        json.dump(plan, f, indent=1, ensure_ascii=False)
    log('seed %d → opening: %s; parts: %s' % (seed, opening, ' → '.join(
        '%s(%s)' % (b['layout'], ','.join(str(b.get(k)) for k in L.LOOK_KEYS if b.get(k))) for b in beats
        if b is beats[0] or b['layout'] != beats[beats.index(b) - 1]['layout'])))
    log('wrote %s: %d beats (%.1f s of video); the pauses are in pauses.txt. Now rewrite every "el" to show what is said '
        '(python3 run.py els). Keep the layouts and looks auto chose: they are what makes this video its own.'
        % (out, len(beats), dur))
    return plan


CATALOG = [
    ('hero', 'one idea, a name or a single key word', '{"kind": "hero", "icon": "nav", "label": "JIHADA", "kicker": ["Inaad ogaatid", "@ogaatid"], "t_label": "@jihada"}',
     'a big glass icon rises spinning onto a black platform; label (1–3 words) and a small kicker line above'),
    ('balance', 'A matters more than B, comparing two things', '{"kind": "balance", "title": "Ka muhiimsan", "left": {"icon": "nav", "label": "JIHADA", "t": "@jihada"}, "right": {"icon": "bolt", "label": "DEGDEG", "t": "@degdega"}}',
     'a balance: each icon drops onto its pan on its word, the beam tips: the left one is the heavier (the more important)'),
    ('gauge', 'speed, hurry, slow and steady, a level', '{"kind": "gauge", "title": "Haddii uu rabo", "label": "DEGDEG", "sub": "Inuu ku helo", "mode": "fast", "t_go": "@degdeg"}',
     'a speedometer; mode fast: the needle flies into the red and shakes; mode slow: it creeps in the low part; icon (optional)'),
    ('route', 'a road, a way to a goal, reaching it', '{"kind": "route", "title": "Tusaale", "t_road": "@dariiq", "t_goal": "@hiigsanayo", "t_reach": "@gaaro", "chips": {"road": ["DARIIQ", null], "goal": ["HADAF", null], "reach": ["GAARID", "shield"]}}',
     'a dark map: the route draws itself, a walker follows it to a pin that drops in; chips on their words'),
    ('rank', 'the biggest problem, the number one, a top list', '{"kind": "rank", "title": "Dhibaatooyinka", "label": "Degdeg", "icon": "bolt", "tag": "UGU WAAWEYN", "t_hot": "@dhibaatooyinka", "t_tag": "@ugu waaweyn"}',
     'ranking bars: #1 is the named thing (red bar), the others are grey placeholders; a tag pops beside #1'),
    ('people', 'people, the youth, everyone, an age group', '{"kind": "people", "ptitle": "Dhalinyarada maanta", "ptitle2": "Qof walba wuxuu rabaa", "t_age": "@labatameeyada", "age": [20, 29], "t_all": "@qof walba"}',
     'ten avatars pop in; t_age: an age slider (age = [from, to]); t_all: every avatar gets a small badge, the title changes'),
    ('stamp', 'wrong things, forbidden, mistakes to avoid', '{"kind": "stamp", "title": "Jid qaldan", "rows": [{"icon": "dollar", "title": "Kasab xaaraan", "sub": "Inaad samaysid", "t": "@xaaraan"}]}',
     'rows slide in; on its word each one is struck through and a red ✕ stamp slams down (the card shakes); 1–3 rows'),
    ('list', 'a list of things (2–5)', '{"kind": "list", "title": "Si dhaqso ah", "bars": true, "rows": [{"icon": "chart", "title": "Guul", "sub": "Inuu guul ku gaaro", "t": "@guul"}]}',
     'the black list card: rows slide in on their words, icons turn in; bars: true adds a bar that rushes to 100 %'),
    ('grid', 'several things side by side (2–4)', '{"kind": "grid", "items": [{"icon": "dollar", "label": "HANTI", "t": "@hanti"}, {"icon": "star", "label": "SUMCAD", "t": "@sumcad"}]}',
     'glass heroes in a grid, each on its word'),
    ('road', 'walking the right way, a journey, going slowly', '{"kind": "road", "title": "Qof ku socda", "chip": "DARIIQA SAXDA AH", "t_chip": "@saxda", "walker": "user_check"}',
     'a 3D road to a glowing pin on the horizon, someone walking it slowly; a chip on its word'),
    ('progress', 'it takes time, step by step, days passing', '{"kind": "progress", "title": "Wax walba oo wanaagsan", "big": "WAQTI AYAY QAATAAN", "t_big": "@waqti", "days": 90, "unit": "MAALMOOD"}',
     'a timeline fills slowly, milestones light up, a day counter climbs, a star waits at the end'),
    ('chart', 'success, growth, results', '{"kind": "chart", "title": "Haddii aad rabtid", "chip": "GUUL", "t_draw": "@rabtid", "dur": 2.8}',
     'a line chart rises with small dips (slowly, step by step), its head glows, a chip pops at the top'),
    ('distance', 'long, far, a long road', '{"kind": "distance", "title": "Dariiqa saxda ah", "big": "DHEER", "walker": "user_check"}',
     'a road scrolls by with km posts, the counter climbs: the road is long'),
    ('combo', 'two elements side by side (or stacked in 9:16)', '{"kind": "combo", "parts": [{"kind": "hero", "icon": "warn", "label": "DHIBAATO", "w": 0.38}, {"kind": "rank", "...": "...", "w": 0.62}]}',
     'parts share the space by w; a part may have t_in / t_out'),
    ('seq', 'one place, one element after another', '{"kind": "seq", "items": [{"kind": "hero", "...": "...", "t_out": "@tartiib-0.6"}, {"kind": "gauge", "...": "...", "t_in": "@tartiib-0.2"}]}',
     'each item has its own t_in / t_out; also used to add floating icons to an element: [{"kind": "deco", "float": [...]}, element]'),
]


def catalog():
    lines = ['Red Kinetic Talk 2 elements (the "el" of a beat). Times: seconds or "@word" / "@word+0.3".',
             'Layouts: "side" (white panel beside the speaker, one or two beats), "window" (speaker in the corner, 2–4 beats in a row),',
             '"white" (graphics only, 1–2 beats). Leave 2–4 s of full frame between two layout periods.',
             'Icons: ' + ', '.join(ICONS) + '.',
             'Any card element may carry floating glass icons: "float": [["pin", 0.97, -0.92, 96]] (kind, x and y in card half-sizes,',
             'size; corners only, not the top-left where the title is) and "bgfloat": [["bolt", -1.05, 0.7, 220]] (big, soft, behind).', '']
    for k, use, ex, what in CATALOG:
        lines += ['%s — for %s' % (k, use), '  ' + what, '  ' + ex, '']
    return '\n'.join(lines)
