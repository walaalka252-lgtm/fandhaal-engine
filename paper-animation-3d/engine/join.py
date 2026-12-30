"""the finished film: colour, motion blur, soft cuts, the speaker with subtitles, voice and light paper sounds"""
import cv2, numpy as np, subprocess, os, json, glob, wave
from PIL import Image, ImageDraw, ImageFont
from . import tex as T
from .common import *
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1); gr = lambda a: cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
def flow(a, b): return cv2.GaussianBlur(dis.calc(gr(a), gr(b), None), (0, 0), 2)
def blur(a, f, n=9):
    h, w = a.shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); o = 0
    for s in np.linspace(-.25, .25, n): s = np.float32(s); o = o + cv2.remap(a, gx - f[..., 0] * s, gy - f[..., 1] * s, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return np.clip(o / n, 0, 255).astype(np.uint8)
class Grade:
    def __init__(s, W, H):
        s.W, s.H = W, H; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2); s.V = (1 - .50 * np.clip((d - .55) / .85, 0, 1) ** 1.7)[..., None]; r = np.random.default_rng(1); s.G = [cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), .8)[..., None] * 4.2 for _ in range(7)]
    def __call__(s, im, i):
        a = cv2.resize(im, (s.W, s.H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32); a += .45 * (a - cv2.GaussianBlur(a, (0, 0), 1.5)); l = (a @ np.array([.114, .587, .299], np.float32))[..., None]; a = l + (a - l) * .78; x = np.clip(a / 255, 0, 1) ** 1.10; x = x * .94 + .06 * x * x * (3 - 2 * x); x = x * np.array([1.03, 1.0, .975], np.float32) + np.array([.010, .008, .010], np.float32); return np.clip(x * 255 * s.V + s.G[(i * 4) % 7] * (.5 + .5 * (1 - l / 255)), 0, 255).astype(np.uint8)
def subs(cues, W, H):
    """the words of the speaker on a strip of cream paper, the spoken word in brick red"""
    fs = int(min(W, H) * .046); f = ImageFont.truetype(font_path('serif'), fs); out = []; mx = int(W * (.84 if H > W else .62))
    for a, b, t in cues:
        ws = t.split(); n = sum(len(w) + 1 for w in ws) or 1; k = 0; g = []; full = f.getlength(t); lim = min(mx, full / max(1, int(np.ceil(full / mx))) + fs * 1.6)
        for w in ws:
            q = (a + (b - a) * k / n, w); k += len(w) + 1
            if g and f.getlength(' '.join(x[1] for x in g) + ' ' + w) > lim: out.append(g); g = []
            g.append(q)
        if g: out.append(g)
    L = []
    for i, g in enumerate(out):
        e = min(out[i + 1][0][0], g[-1][0] + 2.4) if i + 1 < len(out) else g[-1][0] + 2.0; w = int(f.getlength(' '.join(x[1] for x in g))) + int(fs * 1.7); h = int(fs * 1.95); card = T.paper(w, h, (232, 218, 188), 7 + i, stains=.6, edge=.1); al = T.torn_alpha(w, h, 5 + i, max(3, fs // 9)); L.append((g[0][0], e, g, card, al))
    def draw(im, t):
        q = next((x for x in L if x[0] <= t < x[1]), None)
        if not q: return im
        a, e, g, card, al = q; c = Image.fromarray(card.copy()); d = ImageDraw.Draw(c); x = fs * .85; now = max([k for k, y in enumerate(g) if y[0] <= t] or [0])
        for k, (_, w) in enumerate(g): d.text((x, card.shape[0] / 2), w, font=f, fill=(158, 42, 28) if k == now else (36, 29, 24), anchor='lm'); x += f.getlength(w + ' ')
        k = min(1, (t - a) / .22) * min(1, (e - t) / .16 + .01); h, w = al.shape; x0 = (W - w) // 2; y0 = int(H * (.76 if H > W else .84)) - h // 2; A = (al.astype(np.float32) / 255 * max(0, k))[..., None]; z = im[y0:y0 + h, x0:x0 + w].astype(np.float32); sh = cv2.GaussianBlur(A[..., 0], (0, 0), 5)[..., None] * .35; im[y0:y0 + h, x0:x0 + w] = (z * (1 - sh) * (1 - A) + np.array(c)[..., ::-1].astype(np.float32) * A).astype(np.uint8); return im
    return draw
def page(W, H):
    w, h = int(W * 1.9), int(H * 1.12); a = cv2.GaussianBlur(cv2.resize(T.newspaper(1500, int(1500 * h / w), 77, head=False), (w, h)), (0, 0), W / 190)[..., ::-1].astype(np.float32) * np.array([.90, 1.0, 1.10], np.float32); al = cv2.GaussianBlur(T.torn_alpha(w, h, 9, w // 60, 'lr'), (0, 0), W / 240).astype(np.float32)[..., None] / 255; g = np.linspace(.80, 1.02, w)[None, :, None]; return np.clip(a * g * .98, 0, 255).astype(np.float32), al
def lay(im, pg, x):
    a, al = pg; H, W = im.shape[:2]; h, w = al.shape[:2]; x0 = int(W / 2 + x * W - w / 2); y0 = -(h - H) // 2; l, r = max(0, x0), min(W, x0 + w)
    if r <= l: return im
    A = al[y0 * -1:y0 * -1 + H, l - x0:r - x0]; im = im.copy(); im[:, l:r] = (im[:, l:r].astype(np.float32) * (1 - A) + a[y0 * -1:y0 * -1 + H, l - x0:r - x0] * A).astype(np.uint8); return im
def sounds(ev, cuts, dur, path):
    import scipy.signal as sg
    SR = 48000; n = int(dur * SR); out = np.zeros((n, 2)); r = np.random.default_rng(3); bp = lambda x, a, b: sg.sosfiltfilt(sg.butter(2, [a, b], 'band', fs=SR, output='sos'), x)
    def add(t, x, g, pan=0):
        i = int(t * SR); x = x[:max(0, n - i)]
        if i >= 0 and len(x): out[i:i + len(x), 0] += x * g * (1 - pan) ** .5; out[i:i + len(x), 1] += x * g * (1 + pan) ** .5
    def rustle(d, lo=1200, hi=7000, dens=60):
        m = int(d * SR); e = np.zeros(m)
        for _ in range(int(dens * d)): c = int(r.random() * m * .9); l = int(r.uniform(.004, .03) * SR); q = np.exp(-np.arange(l * 4) / l) * r.uniform(.2, 1); e[c:c + len(q)] += q[:m - c]
        return bp(r.standard_normal(m), lo, hi) * sg.sosfiltfilt(sg.butter(1, 120, fs=SR, output='sos'), e) * np.sin(np.pi * np.linspace(0, 1, m)) ** .7
    def tap(f=200, d=.10): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * t * (1 - .6 * t)) * np.exp(-t * 55) * .7 + bp(r.standard_normal(len(t)), 500, 3800) * np.exp(-t * 95) * .9
    def slide(d): m = int(d * SR); return bp(r.standard_normal(m), 500, 2600) * np.sin(np.pi * np.linspace(0, 1, m)) ** 2
    for e in ev:
        t, k, p = e['t'], e['kind'], max(-.6, min(.6, e['x'] / 6))
        if k == 'rise': add(t, rustle(.5), .09, p); add(t + .52, tap(180 + 60 * r.random()), .12, p)
        elif k == 'tap': add(t, rustle(.35), .06, p); add(t + .4, tap(330, .07), .07, p)
        elif k == 'slide': add(t, slide(1.0), .05, p); add(t + 1.05, tap(300, .08), .07, p); add(t + 1.1, rustle(.5), .05, p)
        elif k == 'ticks':
            for i in range(min(60, e['n'])): add(t + (e['to'] - t) * i / e['n'], tap(520, .03), .016, 0)
    for c in cuts: add(c - .55, rustle(1.2, 700, 5000, 110), .12)
    m = np.abs(out).max(); out *= .30 / max(m, .02); w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()
def make(F, PS, folders, WK, P):
    W, H = (1080, 1920) if F.portrait else (1920, 1080); N = round(F.dur * 24); g = Grade(W, H); sub = subs(F.cues, W, H) if F.set['subtitles'] else (lambda im, t: im); pg = page(W, H); ends = {s.no: (round(s.t0 * 24), round(s.t1 * 24)) for s in F.scenes}; have = {}
    for s in PS:
        a, b = ends[s.no]
        if len(glob.glob(folders[s.no] + '/*[0-9].jpg')) < b - a: raise SystemExit(f'scene {s.no + 1} is not finished: run render until READY')
    rd = lambda s, i: cv2.imread(f'{folders[s.no]}/{min(max(i, ends[s.no][0]), ends[s.no][1] - 1):05d}.jpg'); ev = [e for s in PS if os.path.exists(f'{WK}/events_{s.no}.json') for e in json.load(open(f'{WK}/events_{s.no}.json')) if s.t0 - .5 < e['t'] < s.t1]; cuts = [b.t0 for a, b in zip(F.scenes, F.scenes[1:])]
    tmp = WK + '/film.part.mp4'; cmd = f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i -'.split(); au = []
    if F.voice: au.append(F.voice)
    if F.set['sounds']: sounds(ev, cuts, F.dur, WK + '/sounds.wav'); au.append(WK + '/sounds.wav')
    for x in au: cmd += ['-i', x]
    if len(au) == 2: cmd += ['-filter_complex', '[1:a]aresample=48000,apad[v];[2:a]volume=0.55[s];[v][s]amix=2:duration=longest:normalize=0,alimiter=limit=.95[a]', '-map', '0:v', '-map', '[a]']
    elif au: cmd += ['-map', '0:v', '-map', '1:a']
    p = subprocess.Popen(cmd + ['-t', f'{F.dur:.3f}', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '14M', '-bufsize', '28M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE); foot = None; fl = None; q = 5; SL = F.scenes
    def person_frames(s):
        a, b = ends[s.no]; r = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a / 24:.4f}', '-i', F.voice, '-frames:v', str(b - a), '-vf', f'fps=24,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE); last = None
        while 1:
            d = r.stdout.read(W * H * 3)
            if len(d) < W * H * 3: break
            last = np.frombuffer(d, np.uint8).reshape(H, W, 3); yield last
        while last is not None: yield last
    for s in SL:
        a, b = ends[s.no]; b = N if s is SL[-1] else b; it = person_frames(s) if s.kind == 'person' else None; pv = SL[s.no - 1] if s.no else None; nx = SL[s.no + 1] if s.no + 1 < len(SL) else None
        for i in range(a, b):
            if it: im = sub(next(it).copy(), i / 24)
            else:
                e = ends[s.no][1]; im = rd(s, i)
                if i + 1 < e: fl = flow(im, rd(s, i + 1))
                im = blur(im, fl) if fl is not None else im
                for c, o in ((a, pv), (e, nx)):          # paper to paper: both pictures are covered by a sheet here, one melts into the other
                    if o is not None and o.kind == 'paper' and c - q <= i < c + q: k = (i - (c - q) + .5) / (2 * q); k = k * k * (3 - 2 * k); z = rd(o, c + 1 if i < c else c - 2); im = (im * (1 - k) + z * k if i < c else im * k + z * (1 - k)).clip(0, 255).astype(np.uint8)
                im = g(im, i)
            for c, o in ((a, pv), (b, nx)):              # person to paper and back: a page of newspaper goes across
                if o is not None and 'person' in (s.kind, o.kind) and abs(i - c) < 14: x = (i - c + .5) / 14; im = lay(im, pg, -1.45 * x * (1 if (s.no if c == a else s.no + 1) % 2 else -1))
            p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit('ffmpeg could not write the film')
    os.replace(tmp, P + '/film.mp4'); print('film.mp4', round(os.path.getsize(P + '/film.mp4') / 1e6, 1), 'MB')
