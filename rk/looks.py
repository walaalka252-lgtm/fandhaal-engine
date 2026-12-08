"""Red Kinetic Talk 3: the speaker's many looks.

Every part (a run of beats with one layout) carries its own look, so two parts, two videos or two runs of the same
video never come out alike:

  side    the speaker beside a white panel     pos: left|right (16:9) / top|bottom (9:16)   in: push|wipe
  window  the speaker in a window               pos: bl|br|tl|tr   shape: round|circle|pill   in: shrink|pop|slide
  white   graphics only                         in: fade|iris|swipe
  cutout  the speaker cut out, standing on the white field beside the graphics   pos: left|right (16:9; 9:16: below)
  title   the speaker full, dimmed, big kinetic words over him (el: {"kind": "title", "text": "...", "red": [...]})

Between the parts the speaker is full frame, with a camera move per stretch (static, slow push, slow pull, drift)."""
import math
import numpy as np
import cv2

from . import draw as D
from . import kit_cards as cards
from .util import clamp, ease_out_cubic

LAYOUTS = ('side', 'window', 'white', 'frame', 'glass')
DUR = {'side': 1.25, 'window': 0.9, 'white': 0.7, 'frame': 1.0, 'glass': 0.85}
LOOK_KEYS = ('pos', 'shape', 'in')
CHOICES = {
    'side': {'pos16': ['left', 'right'], 'pos9': ['top', 'bottom'], 'in': ['push', 'wipe']},
    'window': {'pos16': ['bl', 'br', 'tl', 'tr'], 'pos9': ['bl', 'br', 'tl', 'tr'], 'shape': ['round', 'circle', 'pill'],
               'in': ['shrink', 'pop', 'slide']},
    'white': {'in': ['fade', 'iris', 'swipe']},
    'frame': {'pos16': ['left', 'right'], 'pos9': ['top', 'bottom'], 'in': ['shrink', 'tilt']},
    'glass': {'in': ['slide', 'rise']},
}
FULL_MOVES = ('static', 'push', 'pull', 'drift')
RED = np.array([0.89, 0.086, 0.17], np.float32)


def sstep(e0, e1, x):
    u = clamp((x - e0) / max(1e-6, e1 - e0))
    return u * u * (3 - 2 * u)


def eio(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def back_out(u, k=1.6):
    u = clamp(u) - 1
    return 1 + u * u * ((k + 1) * u + k)


def flip_map(m, sw, W):
    """A camera map for the mirrored source, drawn mirrored: x' = W - x."""
    s, ox, oy = m
    return s, W - ox - sw * s, oy


# ------------------------------------------------------------------ kinetic title (the 'title' layout)
class Title:
    """Big words slam in one by one over the dimmed speaker, key words red, then they all leave together."""

    def __init__(self, el, W, H, fmt):
        self.words = [w for w in str(el.get('text', '')).split() if w]
        self.red = set(x.lower().strip('.,!?') for x in el.get('red', []))
        self.times = el.get('_times') or []
        self.W, self.H = W, H
        big = 150 if fmt == '16:9' else 132
        n = len(self.words)
        if n > 4:
            big = int(big * 0.78)
        self.size = big
        self.spr = []
        for w in self.words:
            T = D.Text(w.upper(), 'xb_i', big)
            x0, y0, x1, y1 = T.bbox
            a = np.ascontiguousarray(T.alpha[y0:y1, x0:x1])
            col = RED if w.lower().strip('.,!?') in self.red else np.array([1, 1, 1], np.float32)
            self.spr.append(D.shadow(D.to_sprite(a, col), blur=14, dy=8, alpha=0.5)[0])
        maxw = W * (0.84 if fmt == '16:9' else 0.88)
        self.lines, cur, cw = [], [], 0.0
        gap = big * 0.28
        for k, s in enumerate(self.spr):
            w = s.shape[1]
            if cur and cw + gap + w > maxw:
                self.lines.append((cur, cw))
                cur, cw = [], 0.0
            cw = cw + (gap if cur else 0) + w
            cur.append(k)
        if cur:
            self.lines.append((cur, cw))
        self.gap = gap

    def draw(self, frame, t, t0, t1, op):
        if not self.words or op <= 0.01:
            return
        n = len(self.words)
        ts = list(self.times) + [None] * n
        lh = self.size * 1.12
        y0 = self.H * (0.44 if self.H > self.W else 0.46) - (len(self.lines) - 1) * lh / 2
        out = 1 - sstep(t1 - 0.25, t1 + 0.1, t)
        for li, (ks, cw) in enumerate(self.lines):
            x = self.W / 2 - cw / 2
            cy = y0 + li * lh
            for k in ks:
                s = self.spr[k]
                tk = ts[k] if ts[k] is not None else t0 + 0.12 + k * min(0.32, (t1 - t0 - 0.5) / max(1, n))
                dt = t - tk
                w = s.shape[1]
                if dt >= 0:
                    u = clamp(dt / 0.22)
                    sc = 1.7 - 0.7 * ease_out_cubic(u)
                    a = clamp(dt / 0.08) * out * op
                    D.place(frame, s, x + w / 2, cy, scale=sc, op=a, mb=(1 - u) * 6)
                x += w + self.gap


# ------------------------------------------------------------------ the composer
class Looks:
    """Mixed into the Renderer: draws one frame of any layout with the part's look."""

    def look_of(self, p):
        lk = dict(p.get('look') or {})
        lay = p['layout']
        fmt16 = self.S.fmt == '16:9'
        ch = CHOICES.get(lay, {})
        pos = ch.get('pos16' if fmt16 else 'pos9')
        if pos and lk.get('pos') not in pos:
            lk['pos'] = pos[0]
        for k in ('shape', 'in'):
            if k in ch and lk.get(k) not in ch[k]:
                lk[k] = ch[k][0]
        return lk

    # where the window sits for this look
    def win_rect(self, lk):
        W, H = self.S.W, self.S.H
        pos, shape = lk.get('pos', 'bl'), lk.get('shape', 'round')
        if self.S.fmt == '16:9':
            ww, wh = 630.0, 420.0
            if shape == 'circle':
                ww = wh = 440.0
            elif shape == 'pill':
                ww, wh = 560.0, 360.0
            x = 40.0 if pos[1] == 'l' else W - 40.0 - ww
            y = 40.0 if pos[0] == 't' else H - 40.0 - wh
        else:
            ww, wh = 600.0, 400.0
            if shape == 'circle':
                ww = wh = 470.0
            elif shape == 'pill':
                ww, wh = 620.0, 380.0
            x = 40.0 if pos[1] == 'l' else W - 40.0 - ww
            y = 90.0 if pos[0] == 't' else H - 80.0 - wh
        return x, y, ww, wh

    def win_graphics(self, lk):
        W, H = self.S.W, self.S.H
        x, y, w, h = self.win_rect(lk)
        if self.S.fmt == '16:9':
            if lk.get('pos', 'bl')[1] == 'l':
                return (x + w + 60, 110, 1860, 880)
            return (60, 110, x - 60, 880)
        if lk.get('pos', 'bl')[0] == 'b':
            return (60, 120, 1020, y - 250)
        return (60, y + h + 70, 1020, 1560)

    def win_radius(self, lk, w, h):
        shape = lk.get('shape', 'round')
        if shape == 'circle':
            return min(w, h) / 2
        if shape == 'pill':
            return min(w, h) / 2
        return 0.3 * h

    # subtitles for any layout: (centre x, baseline, max width, ink)
    def sub_spot2(self, lay, e, p):
        W, H = self.S.W, self.S.H
        if lay == 'full' or p is None:
            return (960, 990, 1400, 0.0) if self.S.fmt == '16:9' else (W / 2, 1560, 960, 0.0)
        lk = self.look_of(p)
        ink = sstep(0.45, 0.85, e)
        if lay == 'frame':
            fr = self.frame_rect(lk)
            if self.S.fmt == '16:9':
                if lk.get('pos') == 'left':
                    return lerp(960, (fr[0] + fr[2] + 1920) / 2, e), 990, (1920 - fr[0] - fr[2] - 140) if e > 0.25 else 1400, ink
                return lerp(960, fr[0] / 2, e), 990, (fr[0] - 140) if e > 0.25 else 1400, ink
            if lk.get('pos') == 'top':
                return W / 2, lerp(1560, 1800, e), 960, ink
            return W / 2, lerp(1560, fr[1] - 50, e), 960, ink
        if lay == 'glass':
            g = self.glass_rect(lk, face=None)
            return (g[0] + g[2] / 2, g[1] + g[3] - 70, g[2] - 120, ink) if self.S.fmt == '16:9' else (W / 2, g[1] + g[3] - 80, 960, ink)
        if self.S.fmt == '16:9':
            if lay == 'side':
                left = lk.get('pos') == 'left'
                cl = self.x_side
                if left:
                    return lerp(960, (cl + 1920) / 2 + 10, e), 990, (1920 - cl - 140) if e > 0.25 else 1400, ink
                return lerp(960, (1920 - cl) / 2 - 10, e), 990, (1920 - cl - 140) if e > 0.25 else 1400, ink
            if lay == 'window':
                x, y, w, h = self.win_rect(lk)
                if lk['pos'][1] == 'l':
                    return lerp(960, (x + w + 1920) / 2, e), 990, (1920 - x - w - 140) if e > 0.25 else 1400, ink
                return lerp(960, x / 2, e), 990, (x - 140) if e > 0.25 else 1400, ink
            if lay == 'white':
                return 960, 990, 1400, e
            return 960, 990, 1400, 0.0              # title: the words are the picture, subtitles stay as on video
        if lay == 'side':
            if lk.get('pos') == 'bottom':
                return W / 2, lerp(1560, 240, e), 960, sstep(0.2, 0.45, e)
            return W / 2, lerp(1560, 1790, e), 960, sstep(0.2, 0.45, e)
        if lay == 'window':
            x, y, w, h = self.win_rect(lk)
            if lk['pos'][0] == 'b':
                return W / 2, lerp(1560, y - 60, e), 960, ink
            return W / 2, lerp(1560, 1790, e), 960, ink
        if lay == 'cutout':
            return W / 2, lerp(1560, 1010, e), 960, ink
        if lay == 'white':
            return W / 2, lerp(1560, 1640, e), 960, e
        return W / 2, 1560, 960, 0.0

    # full-frame camera: a move per stretch between two parts
    def full_zoom(self, t):
        """One slow, continuous camera breath over the whole video (no jumps at the joins, never fast): its period,
        phase and drift come from the seed, so each video gets its own."""
        P, ph, P2, ph2 = self.S.cam
        z = 1.035 + 0.035 * math.sin(2 * math.pi * t / P + ph)
        return z, 0.012 * math.sin(2 * math.pi * t / P2 + ph2)

    # ---------------------------------------------------------------- the frame
    def compose(self, M, t, lay, e, face, m_full, p):
        W, H = self.S.W, self.S.H
        lk = self.look_of(p)
        f = cards.background(t, W, H)
        if lay == 'title':
            return self.c_title(M, t, e, p, m_full, face)
        if lay == 'side':
            return self.c_side(M, t, e, face, m_full, lk)
        if lay == 'window':
            return self.c_window(f, M, t, e, face, m_full, lk)
        if lay == 'frame':
            return self.c_frame(f, M, t, e, face, m_full, lk)
        if lay == 'glass':
            return self.c_glass(M, t, e, face, m_full, lk)
        return self.c_white(f, M, t, e, m_full, lk)

    def graphics_region(self, lay, lk, dx=0.0):
        W, H = self.S.W, self.S.H
        if self.S.fmt == '16:9':
            if lay == 'side':
                xs = self.x_side
                if lk.get('pos') == 'right':
                    return (60 + dx, 130, W - xs - 70 + dx, 845)
                return (xs + 70 + dx, 130, 1860 + dx, 845)
            if lay == 'window':
                return self.win_graphics(lk)
            return (160, 130, 1760, 860)
        if lay == 'window':
            return self.win_graphics(lk)
        return (60, 260, 1020, 1460)

    def c_title(self, M, t, e, p, m_full, face):
        W, H = self.S.W, self.S.H
        z = 1.0 + 0.06 * e
        s, ox, oy = m_full
        fx, fy = face[0] * s + ox, face[1] * s + oy
        m = (s * z, fx - face[0] * s * z, fy - face[1] * s * z)
        from .talk import fit, warp
        m = fit(self.sw, self.sh, (0, 0, W, H), m[0], m[1], m[2])
        out = warp(M, m, W, H)
        dim = 0.42 * e
        out = out * (1 - dim) + np.array([0.08, 0.0, 0.02], np.float32) * dim
        for b in p['beats']:
            if b['at'] - 0.3 <= t <= b['end'] + 0.3:
                key = ('title', b['id'])
                if key not in self.cache:
                    self.cache[key] = Title(b['el'], W, H, self.S.fmt)
                self.cache[key].draw(out, t, b['at'], b['end'], e)
        return out

    def c_side(self, M, t, e, face, m_full, lk):
        from .talk import cover, blend_map, warp, RAMP
        W, H = self.S.W, self.S.H
        wipe = lk.get('in') == 'wipe'
        if self.S.fmt == '16:9':
            right = lk.get('pos') == 'right'
            xs_ = self.x_side
            xp = (W + RAMP) - (W + RAMP - xs_) * e
            dx = 0.0 if wipe else (xp - xs_) * (-1 if right else 1)
            f = cards.background(t, W, H, dx=dx)
            ge = sstep(0.0, 0.55, e) if not wipe else sstep(0.35, 0.9, e)
            self.draw_beats(f, t, self.graphics_region('side', lk, dx), ge)
            Mi = M[:, ::-1] if right else M
            fc = (self.sw - face[0], face[1]) if right else face
            mf = flip_map(m_full, self.sw, W) if right else m_full
            m_side = cover(self.sw, self.sh, (0, 0, xs_, H), fc, ((xs_ - RAMP / 2) / 2, H * 0.42), zoom=1.15)
            vis_w = min(W, xp)
            m = blend_map(mf, m_side, e, fc, self.sw, self.sh, (0, 0, vis_w, H))
            clean = int(min(W, math.ceil(xp + (0.4 * H if wipe else 0))))
            if clean <= 0:
                return f
            spk = warp(np.ascontiguousarray(Mi), m, clean, H)
            xs = np.arange(clean, dtype=np.float32)[None, :]
            if wipe:
                ys = np.arange(H, dtype=np.float32)[:, None]
                edge = xp + (ys / H - 0.5) * 0.5 * H * (1 - e * 0.6)
                rp = np.clip((edge - xs) / 60.0, 0, 1)
            else:
                rp = np.clip((xp - xs) / RAMP, 0, 1)
                rp = np.repeat(rp, H, axis=0)
            rp = (rp * rp * (3 - 2 * rp))[..., None]
            if right:
                spk, rp = spk[:, ::-1], rp[:, ::-1]
                f[:, W - clean:] = f[:, W - clean:] * (1 - rp) + spk * rp
            else:
                f[:, :clean] = f[:, :clean] * (1 - rp) + spk * rp
            return f
        # 9:16: the speaker on top (white comes up from below) or below (white comes down from above)
        f = cards.background(t, W, H)
        bottom = lk.get('pos') == 'bottom'
        Mi = M[::-1] if bottom else M
        fc = (face[0], self.sh - face[1]) if bottom else face
        mf = (m_full[0], m_full[1], H - m_full[2] - self.sh * m_full[0]) if bottom else m_full
        yp = H - 960 * e
        greg = (60, 1920 - (yp + 620), 1020, 1920 - (yp + 60)) if bottom else (60, yp + 60, 1020, yp + 620)
        self.draw_beats(f, t, greg, sstep(0.0, 0.55, e) if not wipe else sstep(0.35, 0.9, e))
        hs = int(min(H, yp + 120))
        tgt = (W / 2, 1080 * (0.55 if bottom else 0.45))
        m_side = cover(self.sw, self.sh, (0, 0, W, 1080), fc, tgt, zoom=1.35)
        m = blend_map(mf, m_side, e, fc, self.sw, self.sh, (0, 0, W, hs))
        part = warp(np.ascontiguousarray(Mi), m, W, hs)
        if hs < H:
            ys = np.arange(hs, dtype=np.float32)[:, None]
            if wipe:
                xs = np.arange(W, dtype=np.float32)[None, :]
                edge = hs - 120 + (xs / W - 0.5) * 0.35 * W * (1 - 0.6 * e)
                fd = np.clip((edge - ys) / 50.0, 0, 1)
            else:
                fd = np.repeat(np.clip((hs - ys) / 240.0, 0, 1), W, axis=1)
            fd = (fd * fd * (3 - 2 * fd))[..., None]
        else:
            fd = np.ones((hs, W, 1), np.float32)
        if bottom:
            part, fd = part[::-1], fd[::-1]
            f[H - hs:] = f[H - hs:] * (1 - fd) + part * fd
        else:
            f[:hs] = f[:hs] * (1 - fd) + part * fd
        return f

    def c_window(self, f, M, t, e, face, m_full, lk):
        from .talk import cover, blend_map, warp, paste_rounded
        W, H = self.S.W, self.S.H
        wx, wy, ww, wh = self.win_rect(lk)
        style = lk.get('in', 'shrink')
        self.draw_beats(f, t, self.win_graphics(lk), e if style == 'shrink' else sstep(0.3, 1.0, e))
        m_win = cover(self.sw, self.sh, (wx, wy, ww, wh), face, (wx + ww / 2, wy + wh * 0.46))
        R = self.win_radius(lk, ww, wh)
        if style == 'shrink':
            rect = (lerp(0, wx, e), lerp(0, wy, e), lerp(W, ww, e), lerp(H, wh, e))
            x, y, w, h = [int(round(v)) for v in rect]
            m = blend_map(m_full, m_win, e, face, self.sw, self.sh, (x, y, w, h))
            r = R * sstep(0.0, 0.6, e) * (h / wh)
            spk = warp(M, (m[0], m[1] - x, m[2] - y), w, h)
            paste_rounded(f, spk, x, y, min(r, min(w, h) / 2), shadow=0.16 * e)
            cards.window_glow(f, x, y, w, h, min(r, min(w, h) / 2), t, strength=sstep(0.2, 0.9, e))
            return f
        # pop / slide: the full speaker gives way to the white, the window arrives on its own
        a_full = 1 - sstep(0.0, 0.45, e)
        if style == 'pop':
            u = sstep(0.3, 1.0, e)
            sc = max(0.02, back_out(u, 1.9)) if u < 1 else 1.0
            w, h = max(8, int(ww * sc)), max(8, int(wh * sc))
            x, y = int(wx + ww / 2 - w / 2), int(wy + wh / 2 - h / 2)
            m = (m_win[0] * sc, wx + ww / 2 + (m_win[1] - wx - ww / 2) * sc, wy + wh / 2 + (m_win[2] - wy - wh / 2) * sc)
            vis = u > 0.001
        else:
            u = sstep(0.25, 1.0, e)
            off = (1 - ease_out_cubic(u))
            dxo = (-(wx + ww + 60) if lk['pos'][1] == 'l' else (W - wx + 60)) * off
            w, h, x, y = int(ww), int(wh), int(wx + dxo), int(wy)
            m = (m_win[0], m_win[1] + dxo, m_win[2])
            vis = u > 0.001
        if vis:
            spk = warp(M, (m[0], m[1] - x, m[2] - y), w, h)
            r = R * w / ww
            paste_rounded(f, spk, x, y, min(r, min(w, h) / 2), shadow=0.16 * min(1, u * 1.5))
            cards.window_glow(f, x, y, w, h, min(r, min(w, h) / 2), t, strength=sstep(0.5, 1.0, u))
        if a_full > 0.001:
            full = warp(M, m_full, W, H)
            f = f * (1 - a_full) + full * a_full
        return f

    def c_white(self, f, M, t, e, m_full, lk):
        from .talk import warp
        W, H = self.S.W, self.S.H
        style = lk.get('in', 'fade')
        self.draw_beats(f, t, self.graphics_region('white', lk), 1.0 if style == 'fade' else sstep(0.2, 0.9, e))
        if e >= 0.999:
            return f
        m_back = (m_full[0] * 0.94, m_full[1] + W * 0.03 * m_full[0], m_full[2] + H * 0.03 * m_full[0])
        m = (lerp(m_full[0], m_back[0], e), lerp(m_full[1], m_back[1], e), lerp(m_full[2], m_back[2], e))
        spk = warp(M, m, W, H)
        if style == 'fade':
            a = 1 - e
            return f * (1 - a) + spk * a
        if style == 'iris':
            rmax = math.hypot(W, H) / 2 + 40
            key = ('iris', W, H)
            if key not in self.cache:
                yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
                self.cache[key] = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2)
            d = self.cache[key]
            a = np.clip((d - rmax * e) / 40.0, 0, 1)[..., None]
        else:                                        # swipe: a soft diagonal edge crosses the frame
            key = ('swipe', W, H)
            if key not in self.cache:
                yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
                self.cache[key] = xx + yy * 0.35
            d = self.cache[key]
            edge = -0.35 * H - 120 + (W + 0.7 * H + 240) * e
            a = np.clip((d - edge) / 120.0, 0, 1)[..., None]
        return f * (1 - a) + spk * a

    # the cut-out speaker standing on the white field
    def seg_alpha(self, M, t):
        k = int(round(t * 30))
        if getattr(self, '_seg_k', None) == k:
            return self._seg_a
        if not hasattr(self, '_seg'):
            from .vision import Segmenter
            self._seg = Segmenter(landscape=self.sw > self.sh)
        if getattr(self, '_seg_k', None) is None or k != self._seg_k + 1:
            self._seg.reset()
        rgb = (np.clip(M, 0, 1) * 255).astype(np.uint8)
        try:
            a = self._seg.alpha(rgb, temporal=True, work=360)
        except Exception:
            a = np.ones(M.shape[:2], np.float32)
        self._seg_k, self._seg_a = k, a
        return a

    def c_cutout(self, f, M, t, e, face, m_full, lk):
        from .talk import cover, blend_map, warp
        W, H = self.S.W, self.S.H
        A = self.seg_alpha(M, t)
        self.draw_beats(f, t, self.graphics_region('cutout', lk), sstep(0.35, 1.0, e))
        if self.S.fmt == '16:9':
            right = lk.get('pos') == 'right'
            xs_ = self.x_side
            cx = W - xs_ / 2 + 40 if right else xs_ / 2 - 40
            m_cut = cover(self.sw, self.sh, (0, 0, W, H), face, (cx, H * 0.36), zoom=0.92)
            m_cut = (m_cut[0], cx - face[0] * m_cut[0], H * 0.36 - face[1] * m_cut[0])
        else:
            m_cut = cover(self.sw, self.sh, (0, 0, W, H), face, (W / 2, 1290), zoom=0.62)
            m_cut = (m_cut[0], W / 2 - face[0] * m_cut[0], 1290 - face[1] * m_cut[0])
        need = (H + 30 - (m_cut[2] + face[1] * m_cut[0])) / max(1.0, self.sh - face[1])   # he stands on the bottom edge
        if need > m_cut[0]:                       # move him down until his body reaches the bottom (no hard cut)
            sc = min(need, m_cut[0] * 1.12)
            fx_t = face[0] * m_cut[0] + m_cut[1]
            fy_t = H + 30 - (self.sh - face[1]) * sc
            m_cut = (sc, fx_t - face[0] * sc, fy_t - face[1] * sc)
        s = lerp(m_full[0], m_cut[0], e)
        fx = lerp(face[0] * m_full[0] + m_full[1], face[0] * m_cut[0] + m_cut[1], e)
        fy = lerp(face[1] * m_full[0] + m_full[2], face[1] * m_cut[0] + m_cut[2], e)
        m = (s, fx - face[0] * s, fy - face[1] * s)
        spk = warp(M, m, W, H)
        Aw = cv2.warpAffine(A, np.float32([[m[0], 0, m[1]], [0, m[0], m[2]]]), (W, H), flags=cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        Aw = np.clip((Aw - 0.3) / 0.45, 0, 1)
        Aw = Aw * Aw * (3 - 2 * Aw)
        # the person's own bottom edge fades so he stands on the field, not cut by the frame
        if e > 0.01:
            sh = cv2.GaussianBlur(cv2.resize(Aw, (W // 4, H // 4)), (0, 0), 6)
            sh = cv2.resize(sh, (W, H))
            sh = np.roll(sh, (int(H * 0.012), int(W * 0.01)), axis=(0, 1)) * 0.28 * e
            f = f * (1 - sh[..., None])
        bgv = 1 - sstep(0.0, 0.7, e)                 # the room around him fades into the white field
        base = f * (1 - bgv) + spk * bgv
        a = Aw[..., None]
        out = base * (1 - a) + spk * a
        if e > 0.3:                                 # a thin red light on his outline
            edge = cv2.GaussianBlur(Aw, (0, 0), 2.2) - cv2.GaussianBlur(Aw, (0, 0), 0.8)
            edge = np.clip(edge * 2.4, 0, 1)[..., None] * sstep(0.3, 1.0, e) * 0.55
            out = out * (1 - edge) + RED * edge
        return out


    # ---------------------------------------------------------------- frame: me in a big rounded frame beside the graphics
    def frame_rect(self, lk):
        W, H = self.S.W, self.S.H
        if self.S.fmt == '16:9':
            w, h = 800.0, 860.0
            x = 70.0 if lk.get('pos') == 'left' else W - 70.0 - w
            return x, (H - h) / 2 - 20, w, h
        w, h = 960.0, 820.0
        y = 110.0 if lk.get('pos') == 'top' else H - 110.0 - h
        return 60.0, y, w, h

    def c_frame(self, f, M, t, e, face, m_full, lk):
        from .talk import cover, blend_map, warp, paste_rounded
        W, H = self.S.W, self.S.H
        fx, fy, fw, fh = self.frame_rect(lk)
        if self.S.fmt == '16:9':
            greg = (fx + fw + 70, 130, 1860, 860) if lk.get('pos') == 'left' else (60, 130, fx - 70, 860)
        else:
            greg = (60, fy + fh + 60, 1020, 1640) if lk.get('pos') == 'top' else (60, 120, 1020, fy - 200)
        self.draw_beats(f, t, greg, sstep(0.25, 1.0, e))
        rect = (lerp(0, fx, e), lerp(0, fy, e), lerp(W, fw, e), lerp(H, fh, e))
        x, y, w, h = [int(round(v)) for v in rect]
        m_fr = cover(self.sw, self.sh, (fx, fy, fw, fh), face, (fx + fw / 2, fy + fh * 0.4), zoom=1.05)
        m = blend_map(m_full, m_fr, e, face, self.sw, self.sh, (x, y, w, h))
        spk = warp(M, (m[0], m[1] - x, m[2] - y), w, h)
        r = 46 * sstep(0.0, 0.6, e)
        if lk.get('in') == 'tilt' and 0.02 < e < 0.995:          # the frame turns in on its way, then lies flat
            ang = math.sin(math.pi * e) * (5 if lk.get('pos') in ('left', 'top') else -5)
            buf = np.zeros((h, w, 4), np.float32)
            a = D.rrect_alpha(w, h, max(1, r))
            buf[..., :3] = spk * a[..., None]
            buf[..., 3] = a
            D.place(f, D.shadow(buf, blur=18, dy=14, alpha=0.25 * e)[0], x + w / 2, y + h / 2 + 7, rot=ang)
        else:
            paste_rounded(f, spk, x, y, r, shadow=0.2 * e)
            cards.window_glow(f, x, y, w, h, max(1, r), t, strength=sstep(0.3, 1.0, e) * 0.8)
        return f

    # ---------------------------------------------------------------- glass: I stay full, a frosted panel opposite my face
    def glass_rect(self, lk, face=None):
        W, H = self.S.W, self.S.H
        if self.S.fmt == '16:9':
            left = self._glass_left if hasattr(self, '_glass_left') else True
            w = 760.0
            return (50.0 if left else W - 50.0 - w), 50.0, w, H - 100.0
        return 40.0, H * 0.47, W - 80.0, H * 0.53 - 50

    def c_glass(self, M, t, e, face, m_full, lk):
        from .talk import warp, paste_rounded, cover, blend_map
        W, H = self.S.W, self.S.H
        fxs = face[0] * m_full[0] + m_full[1]
        if self.S.fmt == '16:9':
            self._glass_left = fxs > W * 0.45        # the panel goes on the side away from my face
            tx = W * 0.71 if self._glass_left else W * 0.29
            sc = max(W / self.sw, H / self.sh) * 1.08
            oy = min(0.0, max(H - self.sh * sc, H * 0.42 - face[1] * sc))
            m_to = (sc, tx - face[0] * sc, oy)          # free on the panel side: the panel and the shade cover it
            u = eio(e)
            ss = lerp(m_full[0], m_to[0], u)
            fxo = lerp(face[0] * m_full[0] + m_full[1], face[0] * m_to[0] + m_to[1], u)
            fyo = lerp(face[1] * m_full[0] + m_full[2], face[1] * m_to[0] + m_to[2], u)
            m_full = (ss, fxo - face[0] * ss, min(0.0, max(H - self.sh * ss, fyo - face[1] * ss)))
        else:
            m_to = cover(self.sw, self.sh, (0, 0, W, H), face, (W / 2, H * 0.24), zoom=1.0)
            m_full = blend_map(m_full, m_to, ease_out_cubic(e), face, self.sw, self.sh, (0, 0, W, H))
        out = warp(M, m_full, W, H)
        # a soft dark shade on the panel's side, under the card
        key = ('gshade', W, H, self.S.fmt == '16:9' and self._glass_left)
        if key not in self.cache:
            if self.S.fmt == '16:9':
                xx = np.arange(W, dtype=np.float32) / W
                g = np.clip(1 - xx / 0.8, 0, 1) ** 0.7 if self._glass_left else np.clip((xx - 0.2) / 0.8, 0, 1) ** 0.7
                g = (g * g * (3 - 2 * g))[None, :, None]
            else:
                yy = np.arange(H, dtype=np.float32) / H
                g = np.clip((yy - 0.38) / 0.62, 0, 1)
                g = (g * g * (3 - 2 * g))[:, None, None]
            self.cache[key] = g
        out = out * (1 - 0.72 * e * self.cache[key])
        gx, gy, gw, gh = self.glass_rect(lk)
        u = ease_out_cubic(sstep(0.0, 1.0, e))
        if lk.get('in') == 'rise':
            dx, dy = 0.0, (H - gy + 40) * (1 - u)
        else:
            dx = (-(gx + gw + 40) if (self.S.fmt == '16:9' and self._glass_left) else (W - gx + 40)) * (1 - u)
            dy = 0.0
            if self.S.fmt != '16:9':
                dx, dy = 0.0, (H - gy + 40) * (1 - u)
        x, y, w, h = int(gx + dx), int(gy + dy), int(gw), int(gh)
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x1 - x0 < 8 or y1 - y0 < 8:
            return out
        small = cv2.resize(out, (W // 6, H // 6), interpolation=cv2.INTER_AREA)
        bl = cv2.resize(cv2.GaussianBlur(small, (0, 0), 6), (W, H), interpolation=cv2.INTER_LINEAR)
        panel = bl[y0:y1, x0:x1] * 0.22 + np.array([1.0, 0.97, 0.97], np.float32) * 0.78
        pw = np.zeros((h, w, 3), np.float32) + np.array([1.0, 0.97, 0.97], np.float32)
        pw[y0 - y:y1 - y, x0 - x:x1 - x] = panel
        f = out.copy()
        paste_rounded(f, pw, x, y, 44, shadow=0.22 * e)
        cards.window_glow(f, x, y, w, h, 44, t, strength=sstep(0.4, 1.0, e) * 0.7)
        self.draw_beats(f, t, (x + 50, y + 60, x + w - 50, y + h - 150), sstep(0.35, 1.0, e))
        return f
