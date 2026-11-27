"""CapCut 'Cloud Breath' subtitles: the line builds left to right letter by letter; the newest letters come in light and
sharp and a soft blurred 'breath' of the next letters runs just ahead of them. One small line (at most 6 words), the key
words in the accent orange; white with a soft shadow on the footage, ink on the paper."""
import re
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from .kit import fill, ORANGE, INK, WHITE, clamp, F_SUB


def parse_srt(text):
    text = text.replace('\r', '').lstrip('﻿')
    cues = []
    for block in re.split(r'\n\s*\n', text.strip()):
        lines = [l for l in block.split('\n') if l.strip()]
        for k, l in enumerate(lines):
            m = re.match(r'(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)', l.strip())
            if m:
                g = [int(x) for x in m.groups()]
                t0 = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
                t1 = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
                txt = ' '.join(lines[k + 1:]).strip()
                if txt:
                    cues.append((t0, t1, txt))
                break
    return cues


class Chunk:
    pass


class CloudSubs:
    def __init__(self, cues, px, max_w, keys=(), max_words=6):
        self.px = px
        self.f = ImageFont.truetype(F_SUB, int(px * 2))
        keys = [k.lower() for k in keys]
        self.chunks = []
        for (t0, t1, text) in cues:
            words = text.split()
            if not words:
                continue
            n = max(1, int(np.ceil(len(words) / max_words)))
            while True:
                groups = [g for g in np.array_split(np.arange(len(words)), n) if len(g)]
                lines = [' '.join(words[g[0]:g[-1] + 1]) for g in groups]
                if max(self.f.getlength(l) / 2 for l in lines) <= max_w or n >= len(words):
                    break
                n += 1
            total = sum(len(l) for l in lines)
            tt = t0
            for g, l in zip(groups, lines):
                dur = (t1 - t0) * len(l) / total
                c = Chunk()
                c.t0, c.t1, c.text = tt, tt + dur, l
                c.keys = [any(re.sub(r'[^\w\']', '', w.lower()).startswith(k) for k in keys) if keys else False
                          for w in words[g[0]:g[-1] + 1]]
                tt += dur
                self._render(c)
                self.chunks.append(c)
        for k, c in enumerate(self.chunks):
            nxt = self.chunks[k + 1].t0 if k + 1 < len(self.chunks) else 1e9
            c.t_end = nxt if nxt - c.t1 < 0.7 else c.t1 + 0.35
            c.rate = max(17.0, len(c.text) / max(0.25, 0.72 * (c.t1 - c.t0)))

    def _render(self, c):
        f = self.f
        asc, desc = f.getmetrics()
        H = asc + desc + 8
        c.glyphs = []
        flags = []
        for wi, w in enumerate(c.text.split(' ')):
            flags += [c.keys[wi] if wi < len(c.keys) else False] * len(w)
            flags.append(False)
        x = 8.0
        for i, ch in enumerate(c.text):
            adv = f.getlength(c.text[:i + 1]) - f.getlength(c.text[:i])
            if ch != ' ':
                im = Image.new('L', (int(adv) + 24, H), 0)
                ImageDraw.Draw(im).text((8, 4), ch, font=f, fill=255)
                a = np.asarray(im, np.float32) / 255
                a = cv2.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA)
                c.glyphs.append((i, int(round(x / 2)) - 4, a, flags[i] if i < len(flags) else False))
            x += adv
        c.w = int(np.ceil(x / 2)) + 8
        c.h = H // 2
        c.n = len(c.text)

    def active(self, t):
        for c in self.chunks:
            if c.t0 - 0.02 <= t < c.t_end:
                return c
        return None

    def draw(self, dst, t, cx, cy, ink=0.0):
        """ink: 0 = white text with a soft shadow and a thin dark edge (footage), 1 = ink text (paper)."""
        c = self.active(t)
        if c is None:
            return
        f = (t - c.t0) * c.rate
        pad = int(self.px * 1.2)
        LW, LH = c.w + 2 * pad, c.h + 2 * pad
        S = np.zeros((LH, LW), np.float32)
        K = np.zeros_like(S)
        C = np.zeros_like(S)
        for (i, gx, a, key) in c.glyphs:
            ai = clamp((f - i) / 1.7) ** 0.9
            wi = 0.0
            if f < c.n + 3 and i >= f - 1.5:
                wi = 0.62 * np.exp(-((i - f - 0.6) / 1.5) ** 2)
            if ai <= 0 and wi <= 0.01:
                continue
            y0, x0 = pad, pad + gx
            sl = (slice(y0, y0 + a.shape[0]), slice(x0, x0 + a.shape[1]))
            if ai > 0:
                S[sl] += a * ai
                if key:
                    K[sl] += a * ai
            if wi > 0.01:
                C[sl] += a * wi
        if C.max() > 0:
            C = np.clip(cv2.GaussianBlur(C, (0, 0), self.px * 0.34) * 2.4, 0, 0.5)
        S = np.clip(S, 0, 1)
        K = np.clip(K, 0, 1)
        op = clamp((c.t_end - t) / 0.12) if t > c.t_end - 0.12 else 1.0
        x0 = int(round(cx - c.w / 2 - pad))
        y0 = int(round(cy - c.h / 2 - pad))
        base = tuple(int(round(WHITE[j] * (1 - ink) + INK[j] * ink)) for j in range(3))
        if ink < 1:
            sh = cv2.GaussianBlur(S, (0, 0), max(2.0, self.px * 0.10))
            fill(dst, np.clip(sh * 1.6, 0, 1), (0, 0, 0), x0, y0 + max(1, int(self.px * 0.06)), 0.55 * (1 - ink) * op)
            fill(dst, cv2.dilate(S, np.ones((3, 3), np.uint8)), (0, 0, 0), x0, y0, 0.42 * (1 - ink) * op)
        if C.max() > 0:
            fill(dst, C, base, x0, y0, op)
        fill(dst, np.clip(S - K, 0, 1), base, x0, y0, op)
        if K.max() > 0:
            fill(dst, K, ORANGE, x0, y0, op)
