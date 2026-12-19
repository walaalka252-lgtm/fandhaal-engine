"""Paper sound effects (synthesized, on every paper move) and the final join: the speaker's parts with subtitles, the paper
scenes (rendered here or clips from an AI video model), the owner's 10 slow transitions (p3d/trans.py, no sound),
the voice untouched, light paper sound effects under it."""
import math, os, json, random, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from .common import *
from . import tex

SR = 48000
_rng = np.random.default_rng(7)
def _env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def _bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def _noise(n): return _rng.standard_normal(n)
def sfx(kind):
    """paper and foley sounds only (no music, no voice)"""
    if kind == 'whoosh':
        n = int(.55 * SR); t = np.arange(n) / SR; x = _noise(n); out = np.zeros(n)
        for i, (lo, hi) in enumerate([(300, 900), (700, 1800), (1500, 3500)]): out += _bp(x, lo, hi) * np.sin(np.pi * np.clip(t / .55, 0, 1)) ** (2 + i)
        return out * .9
    if kind == 'flick': n = int(.12 * SR); return _bp(_noise(n), 1800, 9000) * _env(n, .003, .025) * .9
    if kind == 'flip':
        n = int(.35 * SR); t = np.arange(n) / SR; x = _bp(_noise(n), 900, 7000); am = .5 + .5 * np.sin(2 * np.pi * 38 * t) ** 2
        return x * am * np.sin(np.pi * t / .35) ** 1.5 * .7
    if kind == 'fold':
        n = int(.3 * SR); x = _bp(_noise(n), 500, 5000); g = np.convolve((_rng.random(n) < .004).astype(float), np.exp(-np.arange(300) / 40), 'same')
        return x * (.25 + g) * _env(n, .02, .12) * .8
    if kind == 'tear':
        n = int(.6 * SR); x = _bp(_noise(n), 700, 6000); g = np.convolve((_rng.random(n) < .01).astype(float), np.exp(-np.arange(200) / 30), 'same')
        return x * (.3 + g) * _env(n, .05, .3) * .9
    if kind == 'pop':
        n = int(.12 * SR); t = np.arange(n) / SR; f = 420 * np.exp(-t * 30) + 160
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, .002, .04) + _bp(_noise(n), 2000, 6000) * _env(n, .001, .01) * .4) * .8
    if kind in ('click', 'tick'):
        n = int(.05 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 2400 * t) * _env(n, .0005, .006) + _bp(_noise(n), 3000, 9000) * _env(n, .0005, .004)) * (.55 if kind == 'click' else .35)
    if kind == 'slap':
        n = int(.25 * SR); t = np.arange(n) / SR
        return (_bp(_noise(n), 300, 5000) * _env(n, .001, .035) + np.sin(2 * np.pi * 95 * t) * _env(n, .002, .07) * .8) * .95
    if kind == 'thump':
        n = int(.8 * SR); t = np.arange(n) / SR; f = 95 * np.exp(-t * 4) + 42
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, .003, .22) + _bp(_noise(n), 100, 1200) * _env(n, .001, .03) * .5
    if kind == 'scratch':
        n = int(.55 * SR); t = np.arange(n) / SR; x = _bp(_noise(n), 2500, 8000); am = .4 + .6 * np.abs(np.sin(2 * np.pi * 7 * t))
        return x * am * np.sin(np.pi * t / .55) ** .7 * .35
    if kind == 'rustle':
        n = int(1.2 * SR); t = np.arange(n) / SR; x = _bp(_noise(n), 600, 6000); g = np.convolve((_rng.random(n) < .002).astype(float), np.exp(-np.arange(400) / 60), 'same')
        return x * (.15 + g) * np.sin(np.pi * t / 1.2) ** 2 * .5
    return np.zeros(10)

EV = {'rise': [('fold', 0, .8), ('flick', .42, .7)], 'pop': [('pop', 0, .9)], 'stamp': [('slap', .17, 1.0)], 'slam': [('slap', .2, 1.0), ('thump', .2, .8)],
      'slide-left': [('whoosh', -.05, .45), ('fold', .4, .4)], 'slide-right': [('whoosh', -.05, .45), ('fold', .4, .4)], 'slide-up': [('whoosh', -.05, .4)], 'slide-down': [('whoosh', -.05, .4)],
      'drop': [('slap', .3, .55)], 'unfold': [('fold', 0, .8), ('flip', .15, .5)], 'grow': [('fold', 0, .6), ('click', .5, .6)], 'draw': [('scratch', 0, .9)], 'fade': [], 'none': []}

def scene_events(S):
    """the sound cues of one PAPER scene (times from its start)"""
    out = []
    for ly in S['layers']:
        t0 = ly['t'] + ly.get('delay', 0)
        an = ly['anim']
        if an == 'rise-digits' or (an == 'rise' and ly['kind'] == 'text3d'): out += [('flick', t0 + .38, .8), ('fold', t0, .4)]
        elif ly['kind'] == 'coin' and an == 'drop': out.append(('click', t0 + .3, .7))
        elif ly['kind'] == 'bill': out.append(('flip', t0 + .1, .35))
        else: out += [(k, t0 + d, v) for k, d, v in EV.get(an, [])]
    for o in S['overlays']:
        if o['el'] in ('circle', 'line'): out.append(('scratch', o['t'], .9))
    for ly in S['layers']:
        if ly.get('route_uv'): out.append(('scratch', ly['t'] + .9, .7))
    for st in S['steps']:
        if st['cam'] in ('whip-left', 'whip-right'): out.append(('whoosh', st['t'], .9))
    out.append(('rustle', .1, .35))
    # one sound per item: drop near duplicates of the same kind
    out.sort(key=lambda x: x[1]); keep = []
    for e in out:
        if keep and keep[-1][0] == e[0] and e[1] - keep[-1][1] < .08: continue
        keep.append(e)
    return keep

def decode_pcm(path, a=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', path] + (['-t', f'{dur:.3f}'] if dur else []) + ['-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-']
    r = subprocess.run(cmd, capture_output=True)
    return np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768 if r.returncode == 0 else np.zeros(0, np.float32)

def write_wav(path, x):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

def sound_bed(story, parts_events, clip_audio, dur, path, sfx_level=.22, clip_gain=.14):
    """sound effects (and the clips' own sounds) on one track, placed under the voice"""
    N = int((dur + 1) * SR); mix = np.zeros(N, np.float32); cache = {}
    for (a, evs) in parts_events:
        for k, t, v in evs:
            s = cache.setdefault(k, sfx(k)); i = int(max(0, a + t) * SR)
            if i >= N: continue
            e = min(N, i + len(s)); mix[i:e] += s[:e - i] * v
    if mix.any(): mix = mix / max(1e-6, np.percentile(np.abs(mix[mix != 0]), 99.7)) * sfx_level
    for (a, b, pcm) in clip_audio:
        if not len(pcm): continue
        n = min(len(pcm), int((b - a) * SR)); seg = pcm[:n].copy()
        f = min(n // 2, int(.08 * SR))
        if f > 0: seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        i = int(a * SR); e = min(N, i + n); mix[i:e] += seg[:e - i] * clip_gain / max(.05, float(np.percentile(np.abs(seg), 99.5)) or 1) * .5
    write_wav(path, mix)

# ---------------- subtitles: a cream paper strip, the word being said in burnt red ----------------
SUBFONT = os.path.join(FONTS, 'Montserrat-ExtraBold.ttf')
def sub_lines(words, fmt):
    maxC = 24 if fmt == '9:16' else 34; maxW = 4 if fmt == '9:16' else 6; lines = []; cur = None
    for i, w in enumerate(words):
        pv = words[i - 1] if i else None
        if not cur or len(cur['txt']) + len(w['w']) + 1 > maxC or len(cur['ws']) >= maxW or (pv and (w['s'] - pv['e'] > .5 or pv['w'][-1:] in '.!?,')):
            cur = {'ws': [], 'txt': ''}; lines.append(cur)
        cur['ws'].append(w); cur['txt'] += (' ' if cur['txt'] else '') + w['w']
    for l in lines: l['s'] = l['ws'][0]['s']; l['e'] = l['ws'][-1]['e']
    for i, l in enumerate(lines):
        nx = lines[i + 1] if i + 1 < len(lines) else None
        l['hide'] = min(l['e'] + .45, nx['s'] - .02 if nx else l['e'] + .45)
    return lines

class Subs:
    def __init__(self, words, W, H, fmt):
        self.W, self.H = W, H; self.lines = sub_lines(words, fmt); self.cache = {}
        s = min(W, H) / 1080; self.size = int((62 if H > W else 58) * s); self.cy = H * (.8 if H > W else .86)
        self.starts = [l['s'] for l in self.lines]
    def strip(self, k, on):
        key = (k, on)
        if key in self.cache: return self.cache[key]
        l = self.lines[k]; size = self.size; f = ImageFont.truetype(SUBFONT, size)
        d0 = ImageDraw.Draw(Image.new('L', (4, 4))); sp = d0.textlength(' ', font=f)
        ws = [d0.textlength(w['w'], font=f) for w in l['ws']]; tot = sum(ws) + sp * (len(ws) - 1)
        if tot > self.W * .84:
            size = int(size * self.W * .84 / tot); f = ImageFont.truetype(SUBFONT, size); sp = d0.textlength(' ', font=f); ws = [d0.textlength(w['w'], font=f) for w in l['ws']]; tot = sum(ws) + sp * (len(ws) - 1)
        padX = size * .55; hh = int(size * 1.55); Wd = int(tot + padX * 2) + 2
        card = tex.rgba(tex.paper(Wd, hh, (243, 234, 214), 3 + k, grain=.6, stains=.3, edge=.05), tex.torn_alpha(Wd, hh, k + 3, jag=max(3, int(size * .14))))
        im = Image.fromarray(card); d = ImageDraw.Draw(im); x = padX
        for i, w in enumerate(l['ws']):
            d.text((x, hh / 2 + size * .05), w['w'], font=f, fill=(168, 56, 31) if i == on else (31, 26, 21), anchor='lm'); x += ws[i] + sp
        a = np.array(im)
        # a soft shadow under the strip
        pad = int(size * .5); big = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
        sh = cv2.GaussianBlur(big[..., 3], (0, 0), size * .25); sh = np.roll(sh, int(size * .1), 0)
        out = np.zeros_like(big); out[..., 3] = (sh * .45).astype(np.uint8)
        al = big[..., 3:4].astype(np.float32) / 255
        out[..., :3] = (big[..., :3] * al).astype(np.uint8); out[..., 3] = np.maximum(out[..., 3], big[..., 3])
        M = cv2.getRotationMatrix2D((out.shape[1] / 2, out.shape[0] / 2), .7, 1.0); out = cv2.warpAffine(out, M, (out.shape[1], out.shape[0]))
        self.cache[key] = out; return out
    def draw(self, frame, t):
        import bisect
        k = bisect.bisect_right(self.starts, t + .05) - 1
        if k < 0: return
        l = self.lines[k]
        if t > l['hide']: return
        on = -1
        for i, w in enumerate(l['ws']):
            nx = l['ws'][i + 1]['s'] if i + 1 < len(l['ws']) else w['e'] + .3
            if w['s'] - .03 <= t < max(w['e'], nx) - .01: on = i
        a = min(1, (t - (l['s'] - .05)) / .12) * (1 - min(1, max(0, (t - (l['hide'] - .12)) / .12)))
        img = self.strip(k, on); h, w = img.shape[:2]; x0 = int(self.W / 2 - w / 2); y0 = int(self.cy - h / 2)
        x1, y1 = min(self.W, x0 + w), min(self.H, y0 + h); xs, ys = max(0, x0), max(0, y0)
        if x1 <= xs or y1 <= ys: return
        sub = img[ys - y0:y1 - y0, xs - x0:x1 - x0]; al = sub[..., 3:4].astype(np.float32) / 255 * a
        roi = frame[ys:y1, xs:x1]; roi[:] = (roi * (1 - al) + sub[..., :3] * al).astype(np.uint8)

# ---------------- wipes ----------------
class Wipes:
    def __init__(self, W, H, seed=3):
        self.W, self.H = W, H
        sw = int(W * 1.25); self.sheet = tex.rgba(tex.newspaper(sw // 2, int(H * 1.1) // 2, seed, head=False), tex.torn_alpha(sw // 2, int(H * 1.1) // 2, seed, jag=max(8, H // 30)))
        self.sheet = cv2.resize(self.sheet, (sw, int(H * 1.1)), interpolation=cv2.INTER_LINEAR)
        self.black = tex.rgba(tex.paper(W, int(H * 1.15), (26, 24, 22), seed, grain=.8, stains=.3, edge=.1), tex.torn_alpha(W, int(H * 1.15), seed + 1, jag=max(8, H // 40), sides='b'))
    def draw(self, frame, u, kind):
        """u from 0 to 1 across the wipe; the cut happens at u = 0.5 (under the sheet)"""
        e = u * u * (3 - 2 * u)
        if kind == 'curtain':
            img = self.black; h = img.shape[0]; y = int(-h + e * (self.H + h) * 1.0) if u < .5 else int((e - .5) * 2 * (self.H + h) * .0 + (self.H - h) + (e - .5) * 2 * (h))
            y = int(-h + min(1, e * 2) * h) if u < .5 else int((e - .5) * 2 * self.H)
            self.blit(frame, img, 0, y, 1.0)
        else:
            img = self.sheet; w = img.shape[1]; x = int(-w + e * (self.W + w))
            sh = np.zeros_like(img); sh[..., 3] = cv2.GaussianBlur(img[..., 3], (0, 0), self.H * .03); self.blit(frame, sh, x - int(self.H * .02), int(-self.H * .05), .45)
            self.blit(frame, img, x, int(-self.H * .05), 1.0)
    def blit(self, frame, img, x, y, a):
        h, w = img.shape[:2]; x0, y0 = max(0, x), max(0, y); x1, y1 = min(self.W, x + w), min(self.H, y + h)
        if x1 <= x0 or y1 <= y0: return
        sub = img[y0 - y:y1 - y, x0 - x:x1 - x]; al = sub[..., 3:4].astype(np.float32) / 255 * a
        roi = frame[y0:y1, x0:x1]; roi[:] = (roi * (1 - al) + sub[..., :3] * al).astype(np.uint8)

# ---------------- frames from a video ----------------
class Reader:
    """reads a video as RGB frames of W×H at fps (cover-cropped), from second a, n frames; holds the last frame.
    remap = (segments [(c0, c1, speed)], hold0): play those pieces of the clip at those speeds, after holding its first frame hold0 s"""
    def __init__(self, path, W, H, fps, a=0.0, n=None, speed=1.0, remap=None):
        self.W, self.H, self.n = W, H, n; self.last = None; self.k = 0
        tail = f'fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},format=rgb24'
        if remap:
            segs, hold0 = remap; K = len(segs)
            fc = f'[0:v]split={K}' + ''.join(f'[s{i}]' for i in range(K)) + ';' if K > 1 else '[0:v]null[s0];'
            for i, (c0, c1, sp) in enumerate(segs):
                fc += f'[s{i}]trim=start={c0:.4f}:end={c1:.4f},setpts=(PTS-STARTPTS)/{sp:.5f}[v{i}];'
            fc += ''.join(f'[v{i}]' for i in range(K)) + f'concat=n={K}:v=1:a=0[c];[c]'
            fc += (f'tpad=start_duration={hold0:.4f}:start_mode=clone,' if hold0 > .01 else '') + tail + '[o]'
            cmd = ['ffmpeg', '-v', 'error', '-i', path, '-an', '-filter_complex', fc, '-map', '[o]', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        else:
            vf = (f'setpts=PTS/{speed:.5f},' if abs(speed - 1) > 1e-3 else '') + tail
            cmd = ['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', path, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=W * H * 3 * 4)
    def read(self):
        b = self.p.stdout.read(self.W * self.H * 3) if self.p else b''
        if len(b) == self.W * self.H * 3: self.last = np.frombuffer(b, np.uint8).reshape(self.H, self.W, 3).copy()
        self.k += 1
        return self.last.copy() if self.last is not None else np.zeros((self.H, self.W, 3), np.uint8)
    def close(self):
        if self.p:
            try: self.p.stdout.close(); self.p.kill()
            except Exception: pass
            self.p = None

def sync_plan(anchors, D, win, lo=.75, hi=1.33):
    """anchors [(clip time, time in the window)]: the moment of the clip that must show at that moment of the voice.
    → (segments [(c0, c1, speed)], hold0, errors): before the first anchor the clip plays at its own speed (its start is cut)
    or a little slower (≥ lo) after a held first frame; between anchors at the speed that lands each one (lo–hi);
    after the last one at its own speed. errors = how far each later anchor still is from its moment (s)"""
    A = sorted((min(max(0.0, float(c)), D), min(max(0.0, float(t)), win)) for c, t in anchors)
    B = []
    for c, t in A:
        if B and (c <= B[-1][0] + .1 or t <= B[-1][1] + .1): continue
        B.append((c, t))
    if not B: return [(0.0, D, 1.0)], 0.0, []
    segs = []; hold0 = 0.0; errs = []
    c1, t1 = B[0]
    if c1 >= t1:
        if t1 > .01: segs.append((c1 - t1, c1, 1.0))
    else:
        sp = c1 / t1 if t1 > 0 else 1.0
        if sp >= lo: segs.append((0.0, c1, sp))
        else:
            if c1 > .01: segs.append((0.0, c1, lo))
            hold0 = t1 - c1 / lo
    cur = t1
    for (ca, ta), (cb, tb) in zip(B, B[1:]):
        dc, dt = cb - ca, tb - cur
        sp = min(hi, max(lo, dc / dt if dt > .01 else hi))
        segs.append((ca, cb, sp)); cur = cur + dc / sp; errs.append(round(cur - tb, 2))
    if B[-1][0] < D - .02:
        rc, rw = D - B[-1][0], win - cur
        # the clip would end before its window: play its end a little slower (≥ 0.85×) instead of freezing it
        segs.append((B[-1][0], D, max(.85, rc / rw) if rw > rc + .05 else 1.0))
    if not segs: segs = [(0.0, D, 1.0)]
    return segs, hold0, errs

def decode_pcm_remap(path, segs, hold0, dur):
    """the clip's sound, cut and stretched like its picture (sync_plan), mono at SR"""
    K = len(segs)
    fc = f'[0:a]asplit={K}' + ''.join(f'[s{i}]' for i in range(K)) + ';' if K > 1 else '[0:a]anull[s0];'
    for i, (c0, c1, sp) in enumerate(segs):
        fc += f'[s{i}]atrim=start={c0:.4f}:end={c1:.4f},asetpts=PTS-STARTPTS,atempo={sp:.5f}[a{i}];'
    fc += ''.join(f'[a{i}]' for i in range(K)) + f'concat=n={K}:v=0:a=1[c];[c]' + (f'adelay={int(hold0 * 1000)}:all=1,' if hold0 > .01 else '') + f'aresample={SR},aformat=channel_layouts=mono[o]'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-filter_complex', fc, '-map', '[o]', '-t', f'{dur:.3f}', '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy() if r.returncode == 0 else np.zeros(0, np.float32)

def clip_fit(clip, win):
    """how a clip fills its window: cut a longer clip; slow a slightly short one (≥ 0.9×); else hold its last frame"""
    d = probe(clip)['dur'] or win
    if d >= win - .04: return 1.0
    if d >= win * .9: return d / win
    return 1.0

def join(story, videos, out, clip_audio_ok=None, sfx_events=None, budget_end=None, mute=(), sync=None):
    """story parts → one MP4. videos: {part index: path of the paper video (rendered scene or AI clip)}.
    sync: {PAPER scene number: [(clip time, voice time)]}: every such moment of the clip lands on that moment of the voice"""
    W, H = (1080, 1920) if story['format'] == '9:16' else (1920, 1080)
    fps = int(story.get('fps', 25)); dur = float(story.get('dur') or probe(story['source'])['dur'])
    N = int(round(dur * fps)); src = story['source']; info = probe(src)
    words = story['_words']; subs = Subs(words, W, H, story['format'])
    parts = story['parts']; sub_on = story.get('subs') or {}
    face = Reader(src, W, H, fps, 0.0) if info['video'] else None
    plates = {}; remaps = {}; sync = sync or {}; ANC = {}; DUR = {}
    for i, p in enumerate(parts):
        if p['kind'] == 'paper' and i in videos:
            sp = clip_fit(videos[i], p['end'] - p['at'])
            plates[i] = (videos[i], sp)
            DUR[i] = probe(videos[i])['dur'] or (p['end'] - p['at'])
            an = sync.get(p.get('n')) or sync.get(str(p.get('n')))
            ANC[i] = [(float(c), float(t) - p['at']) for c, t in an] if an else []
    # seamless cuts between two paper clips: find where the end of A and the start of B match (same move, frame hidden)
    from . import match as M
    MATCH = {}
    def clip_at(i, w):
        """the clip time that shows w s into part i (its anchors so far)"""
        if not ANC[i]: return w * plates[i][1]
        segs, hold0, _ = sync_plan(ANC[i], DUR[i], parts[i]['end'] - parts[i]['at'])
        t = hold0; c = segs[0][0]
        if w <= t: return segs[0][0]
        for c0, c1, sp_ in segs:
            d = (c1 - c0) / sp_
            if w <= t + d: return c0 + (w - t) * sp_
            t += d; c = c1
        return c + (w - t)
    for j in range(len(parts) - 1):
        a_, b_ = parts[j], parts[j + 1]
        if a_['kind'] != 'paper' or b_['kind'] != 'paper' or j not in plates or j + 1 not in plates: continue
        if (a_.get('scene') or {}).get('transition', '') in ('ui_card_open', 'dynamic_arc', 'echo_shift', 'red_white_bars', 'fade_scan', 'heat_flash', 'vignette_blend', 'page_turning', 'spaceship_beam', 'black_fade'): continue
        wa = a_['end'] - a_['at']; ca = clip_at(j, wa)
        try:
            r = M.best_cut(videos[j], max(0.0, ca - 1.0), min(DUR[j], ca + 1.4), videos[j + 1], 0.0, min(1.5, DUR[j + 1]), fps)
        except Exception as e:
            r = None; log(f'cut {j + 1}: could not measure the motion ({e})')
        if not r: continue
        ANC[j] = [x for x in ANC[j] if x[0] < r['ca'] - .15] + [(r['ca'], wa)]
        ANC[j + 1] = [(r['cb'], 0.0)] + [x for x in ANC[j + 1] if x[0] > r['cb'] + .15]
        MATCH[j] = r
        log(f'cut {j + 1}: A at {r["ca"]:.2f} s → B at {r["cb"]:.2f} s, move ({r["v"][0]:+.2f}, {r["v"][1]:+.2f})' + (' — the two moves do not match well' if r['match'] > 1.0 else ''))
    for i in plates:
        if ANC.get(i):
            p = parts[i]
            segs, hold0, errs = sync_plan(ANC[i], DUR[i], p['end'] - p['at'])
            remaps[i] = (segs, hold0)
            log(f'scene {p.get("n")}: {len(ANC[i])} moment(s) placed' + (f' (still off: {", ".join(f"{e:+.2f} s" for e in errs if abs(e) >= .15)})' if any(abs(e) >= .15 for e in errs) else ''))
    tmpv = out + '.video.mp4'
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '14M', '-bufsize', '28M', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmpv], stdin=subprocess.PIPE)
    from . import trans as TR
    tz = TR.T(W, H)
    bounds = [p['at'] for p in parts[1:]]
    paper_bg = tex.paper(W // 2, H // 2, (226, 214, 188), 5); paper_bg = cv2.resize(paper_bg, (W, H))
    # one of the owner's 10 transitions at every PERSON <-> PAPER change, varied, slow (about 1.2-1.5 s), never a sound
    tr = []
    for j, b in enumerate(bounds):
        a_, b_ = parts[j], parts[j + 1]
        want = (a_.get('scene') or {}).get('transition', '') if a_['kind'] == 'paper' else ''
        # two PAPER scenes: the camera transition is inside the clips (the end of one runs into the start of the next) -> a straight cut
        if a_['kind'] == b_['kind'] and want not in TR.NAMES:
            r = MATCH.get(j)
            tr.append(('_match', .26 if r['match'] > 1.0 else .16, b, r['v']) if r else None); continue
        name = want if want in TR.NAMES else (TR.ALIAS.get(want) or TR.pick(j, seed=len(parts)))
        if tr and tr[-1] and tr[-1][0] == name: name = TR.pick(j + 3, seed=len(parts))
        h = min(TR.HALF[name], (a_['end'] - a_['at']) / 2 - .05, (b_['end'] - b_['at']) / 2 - .05)
        tr.append((name, max(.25, h), b))
    log('transitions: ' + ', '.join((('matched cut' if x[0] == '_match' else x[0]) if x else 'cut') for x in tr))
    readers = {}
    def paper_frame(i, t):
        p_ = parts[i]
        if i not in readers:
            v = plates.get(i)
            readers[i] = [Reader(v[0], W, H, fps, 0.0, speed=v[1], remap=remaps.get(i)) if v else None, None]
        r = readers[i]
        if r[0] is None: return paper_bg.copy()
        j = max(0, int(round((t - p_['at']) * fps)))
        while r[1] is None or r[0].k <= j: r[1] = r[0].read()
        return r[1].copy()
    def part_frame(i, t, ff):
        p_ = parts[i]
        if p_['kind'] == 'person':
            fr = ff.copy() if ff is not None else paper_bg.copy()
            if sub_on.get('person', True): subs.draw(fr, t)
        else:
            fr = paper_frame(i, t)
            if sub_on.get('paper'): subs.draw(fr, t)
        return fr
    for k in range(N):
        t = k / fps
        pi = 0
        while pi + 1 < len(parts) and t >= parts[pi + 1]['at'] - 1e-6: pi += 1
        ff = face.read() if face else None
        fr = None
        for j, x in enumerate(tr):
            if x and x[2] - x[1] <= t < x[2] + x[1]:
                pp = (t - (x[2] - x[1])) / (2 * x[1])
                fr = M.blend(part_frame(j, t, ff), part_frame(j + 1, t, ff), pp, x[3]) if x[0] == '_match' else tz.draw(x[0], part_frame(j, t, ff), part_frame(j + 1, t, ff), pp); break
        if fr is None: fr = part_frame(pi, t, ff)
        for i in list(readers):
            if t > parts[i]['end'] + 1.0 and readers[i][0]: readers[i][0].close(); readers[i][0] = None; readers[i][1] = paper_bg
        enc.stdin.write(np.ascontiguousarray(fr).tobytes())
    for r in readers.values():
        if r[0]: r[0].close()
    if face: face.close()
    enc.stdin.close(); enc.wait()
    if enc.returncode: die('ffmpeg failed while joining')
    # the sound: my voice untouched + the paper sound effects (and the clips' own effects) under it
    pe = []; ca = []
    for i, p in enumerate(parts):
        if p['kind'] != 'paper': continue
        if sfx_events and i in sfx_events: pe.append((p['at'], sfx_events[i]))
        an = sync.get(p.get('n')) or sync.get(str(p.get('n')))
        if i in plates and clip_audio_ok and (p.get('n') not in mute):
            v, sp = plates[i]
            if probe(v)['audio']:
                pcm = decode_pcm_remap(v, *remaps[i], p['end'] - p['at']) if i in remaps else decode_pcm(v, 0, (p['end'] - p['at']) * sp)
                ca.append((p['at'], p['end'], pcm))
        elif an and p.get('n') in mute:
            # the clip's sound is left out (music or a voice in it): a paper hit on every synced moment instead
            pe.append((0.0, [('slap', float(t) - .02, .3) for c, t in an] + [('fold', float(t) - .25, .25) for c, t in an]))
    bed = out + '.sfx.wav'
    sound_bed(story, pe, ca, dur, bed)   # the transitions have no sound
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', tmpv, '-i', src, '-i', bed, '-filter_complex',
           '[1:a]aresample=48000,aformat=channel_layouts=mono[v];[2:a]aresample=48000,highpass=f=140,acompressor=threshold=-30dB:ratio=8:attack=1:release=100:knee=4[s];[v][s]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97:level=false[a]',
           '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-shortest', '-movflags', '+faststart', out]
    if not info['audio']:
        cmd = ['ffmpeg', '-y', '-v', 'error', '-i', tmpv, '-i', bed, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out]
    subprocess.run(cmd, check=True)
    for f in (tmpv, bed):
        try: os.remove(f)
        except Exception: pass
    return out
