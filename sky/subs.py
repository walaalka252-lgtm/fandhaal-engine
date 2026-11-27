"""Subtitles with the two CapCut 'In' animations the user picked (measured frame by frame from the screen recordings):

Wave in  - letters arrive left to right; each letter fades in from below, swings a little above the line and
           settles (a damped wave travelling along the words).
Catch up - the words drop in from above, each later word starting higher and a beat later, and they all
           land together with a soft damped settle (they 'catch up' with each other).

Mostly Wave in, sometimes Catch up (lines with names / numbers and every fifth line)."""
import re, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import os
from .glide import fill, clamp, sstep, WHITE, NAVY, NEON, ELECTRIC, INK0

MONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'fonts', 'Montserrat-SemiBold.ttf')


def mfont(px):
    return ImageFont.truetype(MONT, int(px))

def parse_srt(text):
    txt = text.replace('\r', '').lstrip('\ufeff')
    cues = []
    for block in re.split(r'\n\s*\n', txt.strip()):
        lines = [l for l in block.split('\n') if l.strip()]
        for k, l in enumerate(lines):
            m = re.match(r'(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)', l)
            if m:
                g = [int(x) for x in m.groups()]
                cues.append((g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000,
                             ' '.join(lines[k + 1:]).strip()))
                break
    return cues

def is_key(word, keys):
    w = word.lower().strip('.,!?;:"\'()')
    return any(w == k or (len(k) >= 4 and w.startswith(k)) for k in keys)


class Chunk:
    pass


class WaveSubs:
    def __init__(self, cues, px, max_w, keys=(), catch=(), catch_every=6, start_at=0.0, max_words=6):
        self.px = px
        keys = [k.lower() for k in (keys or [])]
        CATCH_ = [c.lower() for c in (catch or [])]
        self.f = mfont(px * 2)
        self.chunks = []
        for ci, (t0, t1, text) in enumerate(cues):
            words = text.split()
            n = max(1, int(np.ceil(len(words) / max_words)))
            while True:
                groups = [g for g in np.array_split(np.arange(len(words)), n) if len(g)]
                lines = [' '.join(words[g[0]:g[-1] + 1]) for g in groups]
                if max(self.f.getlength(l) / 2 for l in lines) <= max_w or n >= len(words): break
                n += 1
            total = sum(len(l) for l in lines)
            tt = t0
            for g, l in zip(groups, lines):
                dur = (t1 - t0) * len(l) / total
                c = Chunk()
                c.t0, c.t1, c.text = tt, tt + dur, l
                c.keys = [is_key(w, keys) for w in words[g[0]:g[-1] + 1]]
                tt += dur
                if c.t0 < start_at - 0.05: continue
                self._render(c)
                self.chunks.append(c)
        for k, c in enumerate(self.chunks):
            nxt = self.chunks[k + 1].t0 if k + 1 < len(self.chunks) else 1e9
            c.t_end = nxt if nxt - c.t1 < 0.7 else c.t1 + 0.35
            low = c.text.lower()
            c.mode = 'catch' if (any(is_key(w, CATCH_) for w in low.split()) or (catch_every and k % catch_every == 2)) else 'wave'
            nl = max(1, sum(1 for ch in c.text if ch != ' '))
            c.d = min(0.032, 0.62 * max(0.4, c.t1 - c.t0) / nl)

    def _render(self, c):
        f = self.f
        asc, desc = f.getmetrics()
        H = asc + desc + 8
        c.glyphs = []
        flags, widx = [], []
        for wi, w in enumerate(c.text.split(' ')):
            flags += [c.keys[wi]] * len(w); widx += [wi] * len(w)
            flags.append(False); widx.append(wi)
        x = 8.0
        rank = 0
        for i, ch in enumerate(c.text):
            adv = f.getlength(c.text[:i + 1]) - f.getlength(c.text[:i])
            if ch != ' ':
                im = Image.new('L', (int(adv) + 24, H), 0)
                ImageDraw.Draw(im).text((8, 4), ch, font=f, fill=255)
                a = np.asarray(im, np.float32) / 255
                a = cv2.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA)
                c.glyphs.append((rank, int(round(x / 2)) - 4, a, flags[i], widx[i]))
                rank += 1
            x += adv
        c.w = int(np.ceil(x / 2)) + 8
        c.h = H // 2
        c.nw = len(c.text.split(' '))

    def active(self, t):
        for c in self.chunks:
            if c.t0 - 0.02 <= t < c.t_end:
                return c
        return None

    def _offset(self, c, g, tau):
        """(dy, dx, alpha) of one glyph at time tau since the chunk start."""
        rank, gx, a, key, wi = g
        px = self.px
        if c.mode == 'wave':
            u = tau - rank * c.d
            if u <= 0: return None
            dy = 0.45 * px * math.exp(-3.2 * u) * math.cos(2 * math.pi * 1.4 * u)
            return dy, 0.0, sstep(0, 0.16, u)
        u = tau - wi * 0.075
        if u <= 0: return None
        B = px * (1.0 + 0.28 * min(wi, 4))
        dy = -B * math.exp(-4.6 * u) * math.cos(2 * math.pi * 1.9 * u)
        dx = 0.10 * px * wi * math.exp(-6 * u)
        return dy, dx, sstep(0, 0.12, u)

    def draw(self, dst, t, cx, cy, ink=0.0):
        """ink: 0 = white with a soft shadow (footage, dark / accent graphics), 1 = navy (light graphics)."""
        c = self.active(t)
        if c is None: return
        tau = t - c.t0
        pad = int(self.px * 2.6)
        LW, LH = c.w + 2 * pad, c.h + 2 * pad
        S = np.zeros((LH, LW), np.float32); Kk = np.zeros_like(S)
        for g in c.glyphs:
            o = self._offset(c, g, tau)
            if o is None: continue
            dy, dx, al = o
            a = g[2]
            x = pad + g[1] + dx; y = pad + dy
            xi, yi = math.floor(x), math.floor(y)
            fx, fy = x - xi, y - yi
            if fx > 0.02 or fy > 0.02:
                M = np.float32([[1, 0, fx], [0, 1, fy]])
                a = cv2.warpAffine(np.pad(a, ((0, 2), (0, 2))), M, (a.shape[1] + 2, a.shape[0] + 2), flags=cv2.INTER_LINEAR)
            hh, ww = a.shape
            y0, x0 = max(0, yi), max(0, xi)
            y1, x1 = min(LH, yi + hh), min(LW, xi + ww)
            if y1 <= y0 or x1 <= x0: continue
            sub = a[y0 - yi:y1 - yi, x0 - xi:x1 - xi] * al
            S[y0:y1, x0:x1] += sub
            if g[3]: Kk[y0:y1, x0:x1] += sub
        S = np.clip(S, 0, 1); Kk = np.clip(Kk, 0, 1)
        op = 1.0
        if t > c.t_end - 0.12:
            op = clamp((c.t_end - t) / 0.12)
        x0 = int(round(cx - c.w / 2 - pad)); y0 = int(round(cy - c.h / 2 - pad))
        base = tuple(int(round(WHITE[j] * (1 - ink) + NAVY[j] * ink)) for j in range(3))
        keyc = tuple(int(round(NEON[j] * (1 - ink) + ELECTRIC[j] * ink)) for j in range(3))
        if ink < 1:
            sh = cv2.GaussianBlur(S, (0, 0), max(2.0, self.px * 0.11))
            fill(dst, np.clip(sh * 1.5, 0, 1), INK0, x0, y0 + max(1, int(self.px * 0.07)), 0.55 * (1 - ink) * op)
        fill(dst, np.clip(S - Kk, 0, 1), base, x0, y0, op)
        if Kk.max() > 0:
            fill(dst, Kk, keyc, x0, y0, op)
