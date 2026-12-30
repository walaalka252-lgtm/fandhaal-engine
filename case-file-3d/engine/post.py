"""Case File 3D: from key pictures to film: frames between, glowing lines in space, black bars, REC, typed words, the speaker, light sounds."""
import os, json, math, subprocess, time, glob, wave
import numpy as np, cv2
from numba import njit
from PIL import Image, ImageDraw, ImageFont
from . import between as B
from .common import *
cv2.setNumThreads(1)
def ss(a, b, t): x = min(1, max(0, (t - a) / (b - a))); return x * x * x * (x * (6 * x - 15) + 10)
@njit(cache=True, fastmath=True)
def draw(M, Z, P0, P1, R_, A, Rt, ct, f, cx, cy, tol):
    """glowing lines in space: true perspective, hidden behind nearer things"""
    h, w = Z.shape
    for n in range(len(P0)):
        a = np.zeros(3); b = np.zeros(3)
        for k in range(3):
            for j in range(3): a[k] += Rt[j, k] * (P0[n, j] - ct[j]); b[k] += Rt[j, k] * (P1[n, j] - ct[j])
        a[2] = -a[2]; b[2] = -b[2]
        if a[2] < .2 or b[2] < .2: continue
        ua, va, ub, vb = cx + f * a[0] / a[2], cy - f * a[1] / a[2], cx + f * b[0] / b[2], cy - f * b[1] / b[2]
        if max(ua, ub) < -20 or min(ua, ub) > w + 20 or max(va, vb) < -20 or min(va, vb) > h + 20: continue
        L2 = (ub - ua) ** 2 + (vb - va) ** 2 + 1e-9; m = f * R_[n] / min(a[2], b[2]) + 1.5
        for y in range(max(0, int(min(va, vb) - m)), min(h, int(max(va, vb) + m) + 2)):
            for x in range(max(0, int(min(ua, ub) - m)), min(w, int(max(ua, ub) + m) + 2)):
                t = min(1., max(0., ((x - ua) * (ub - ua) + (y - va) * (vb - va)) / L2)); z = 1 / ((1 - t) / a[2] + t / b[2]); d = math.hypot(x - ua - t * (ub - ua), y - va - t * (vb - va)); r = f * R_[n] / z; c = min(1., max(0., r - d + .5))
                if r < .5: c = max(0., 1 - d) * r * 2
                c *= A[n]
                if c > M[y, x] and z <= Z[y, x] * tol: M[y, x] = c
class Seg:
    def __init__(s): s.a = []; s.b = []; s.r = []; s.c = []
    def line(s, p, q, r, c=1.):
        if c > .01: s.a.append(p); s.b.append(q); s.r.append(r); s.c.append(c)
    def dot(s, p, r, c=1.): s.line(p, (p[0] + 1e-4, p[1], p[2]), r, c)
    def path(s, P, r, c=1.):
        for p, q in zip(P, P[1:]): s.line(p, q, r, c)
    def arr(s): return np.array(s.a, float).reshape(-1, 3), np.array(s.b, float).reshape(-1, 3), np.array(s.r, float), np.array(s.c, float)
def ring(s, c, r, z, w, al, a0=0, a1=2 * math.pi, n=48): s.path([(c[0] + r * math.cos(a), c[1] + r * math.sin(a), z) for a in np.linspace(a0, a1, max(3, int(n * (a1 - a0) / 6.28)))], w, al)
def _target(s, l, T):
    c, t0, R, top = l['c'], l['t'], l['r'], l['high']; out = 1 - ss(l['until'], l['until'] + .8, T) if l.get('until') else 1; k = ss(t0, t0 + 1.1, T) * out
    if k <= 0: return
    r = R * (1 + 1.3 * (1 - k)); z = LZ + .035; ring(s, c, r, z, .016, k); q = T * .35
    for j in range(4): u = q + j * math.pi / 2 + (1 - k) * 2; s.line((c[0] + (r - .13) * math.cos(u), c[1] + (r - .13) * math.sin(u), z), (c[0] + (r + .17) * math.cos(u), c[1] + (r + .17) * math.sin(u), z), .016, k)
    for j in range(24): u = -q * .6 + j * math.pi / 12; ring(s, c, r + .27, z, .008, .75 * k, u, u + .13, 120)
    x = ((T - t0 - 1) % 2.6) / 2.6
    if T > t0 + 1: ring(s, c, r + .2 + 1.1 * x, z, .010, .7 * (1 - x) ** 1.5 * out)
    kk = ss(t0 + .7, t0 + 1.6, T) * out
    if top is not None and kk > 0:
        s.line((c[0], c[1], top - .02), (c[0], c[1], top + .38 * kk), .007, 1); a = .55 * math.sin(T * .9); o = (c[0], c[1], top + .38 + .17); v = (math.cos(a), math.sin(a)); s.path([(o[0] + v[0] * .16 * kk * math.cos(b), o[1] + v[1] * .16 * kk * math.cos(b), o[2] + .16 * kk * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 33)], .012, kk); s.dot(o, .045 * kk)
        for b in range(4): cb, sb = math.cos(b * math.pi / 2), math.sin(b * math.pi / 2); s.line((o[0] + v[0] * .10 * cb, o[1] + v[1] * .10 * cb, o[2] + .10 * sb), (o[0] + v[0] * .22 * cb, o[1] + v[1] * .22 * cb, o[2] + .22 * sb), .010, kk)
class Lines:
    def __init__(s, d, sc):
        s.J = json.load(open(d + '/lines.json')); s.sc = sc; s.L = s.J['lines']; P = Seg(); G = Seg()
        for l in s.L:
            if l['k'] == 'rim':
                for r in l['rings']: P.path([(x, y, LZ + .004) for x, y in r], .0085)
            elif l['k'] == 'grid':
                for x in l['xs']: G.path([(x, y, .006) for y in np.arange(-13, 25, 1.)], .005)
                for y in l['ys']: G.path([(x, y, .006) for x in np.arange(-22, 23, 1.)], .005)
        e = lambda q: np.clip(1 - (np.hypot(q[:, 0], q[:, 1] - .5) - 10) / 9, 0, 1); a = P.arr(); g = G.arr(); s.still = (*a[:3], e(a[0])), (*g[:3], e(g[0]) * .30); d_ = s.J['dark']; s.t0 = s.J['t0']; s.kc = (lambda T: .18 + .82 * ss(d_ - .6, d_ + 1.6, T)) if d_ is not None else (lambda T: 1.)
    def pin(s, p, T):
        if 'i' not in p: return np.array(p['p'], float)
        i = min(max(T * 24 - s.sc.a, 0), len(s.sc.mats) - 1); a = int(i); f = i - a; b = min(a + 1, len(s.sc.mats) - 1); return ((s.sc.mats[a, p['i']] * (1 - f) + s.sc.mats[b, p['i']] * f) @ np.array([*p['p'], 1.]))[:3]
    def red(s, T):
        g = Seg()
        for l in s.L:
            k = l['k']
            if k == 'target': _target(g, l, T)
            elif k == 'pin':
                c = ss(l['t'], l['t'] + .4, T)
                if c > 0: g.dot(tuple(s.pin(l['a'], T)), .036 * c)
            elif k == 'thread':
                c = ss(l['t'], l['t'] + 1.0, T)
                if c > 0: a, b = s.pin(l['a'], T), s.pin(l['b'], T); n = np.linalg.norm(b - a); g.path([tuple(a * (1 - u) + b * u - np.array([0, 0, .20 * min(n, 3) * u * (1 - u)])) for u in np.linspace(0, c, 18)], .0095)
            elif k == 'route':
                if T < l['t0'] - 1.3: continue
                P = np.array(l['pts']); u = np.linspace(0, l['L'], len(P)); on = lambda q: (float(np.interp(q, u, P[:, 0])), float(np.interp(q, u, P[:, 1])), l['z']); e = float(np.interp(T, l['tt'], l['ss'])) * ss(l['t0'] - 1.3, l['t0'] + .1, T); j = 0
                while j * .2 < e: a = j * .2; g.line(on(a), on(min(a + .135, e)), .021); j += 1
                c = 1 - ss(l['t1'] - .3, l['t1'] + .3, T); c > 0 and g.dot(on(e), .05, c)
            elif k == 'dots':
                n = int(l['n'] * ss(l['t0'], l['t1'], T) + .5); q = int(l['lost'] * ss(l['t2'], l['t2'] + 1.5, T) + .5)
                for j in range(n - q, n): g.dot(s._dp(l, j), min(.045, l['g'] * .24))
        return g.arr()
    def _dp(s, l, j): return (l['c'][0] + (j % l['cols'] - (l['cols'] - 1) / 2) * l['g'], l['c'][1], l['c'][2] + (l['rows'] - 1 - j // l['cols']) * l['g'])
    def pale(s, T):
        g = Seg()
        for l in s.L:
            if l['k'] == 'rails':
                k = ss(l['t0'], l['t0'] + 1.6, T) * (1 - ss(l['t1'] - .6, l['t1'] + .4, T)); c = l['c']; k > 0 and [g.line((c[0] + q * l['x0'], c[1], c[2]), (c[0] + q * (l['x0'] + 4.2 * k), c[1], c[2]), .010, .9 * k) for q in (-1, 1)]
            elif l['k'] == 'dots':
                n = int(l['n'] * ss(l['t0'], l['t1'], T) + .5); q = int(l['lost'] * ss(l['t2'], l['t2'] + 1.5, T) + .5); [g.dot(s._dp(l, j), min(.036, l['g'] * .20), .95) for j in range(n - q)]
        return g.arr()
    def cam(s, T):
        i = min(max(T * 24 - s.sc.a, 0), len(s.sc.cams) - 1); a = int(i); f = i - a; b = min(a + 1, len(s.sc.cams) - 1); C = s.sc.cams[a] * (1 - f) + s.sc.cams[b] * f; U, _, V = np.linalg.svd(C[:3, :3]); return U @ V, C[:3, 3]
    def put(s, im, Z, T, sub=3):
        H, W = im.shape[:2]; Z = cv2.resize(Z, (W, H), interpolation=cv2.INTER_NEAREST); Z = np.where(Z < 0, 1e9, Z).astype(np.float32); R = np.zeros((H, W), np.float32); P = np.zeros((H, W), np.float32); f = s.sc.lens / 36 * W; k = s.kc(T); q = W / 1920
        for j in range(sub):
            t = T + (j - (sub - 1) / 2) / sub * .5 / 24; r, c = s.cam(t); a = (r, c, f, (W - 1) / 2, (H - 1) / 2, 1.02); m = np.zeros((H, W), np.float32); draw(m, Z, *s.red(t), *a); R += m / sub; m = np.zeros((H, W), np.float32)
            for S in s.still: draw(m, Z, S[0], S[1], S[2], S[3] * k, *a)
            draw(m, Z, *s.pale(t), *a); P += m / sub
        def glow(m, a): z = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA); o = sum(cv2.GaussianBlur(z, (0, 0), max(.6, g * q)) * w for g, w in a); return cv2.resize(o, (W, H))
        pc = np.array({'sepia': (150, 205, 255), 'teal': (214, 240, 175)}.get(s.J['theme'], (255, 214, 168)), np.float32); add = (P * .62 + glow(P, ((1.5, .35), (6, .35))))[..., None] * pc; im = 255 - (255 - im) * (255 - np.minimum(add, 255)) / 255
        g = glow(R, ((1.6, .85), (6, .95), (20, 1.1)))[..., None] * np.array((38, 22, 235), np.float32); im = 255 - (255 - im) * (255 - np.minimum(g, 255)) / 255; return im * (1 - R[..., None]) + np.array((92, 88, 255), np.float32) * R[..., None]
# ---------------------------------------------------------------- words on the black bar, REC
RED = (232, 58, 66); PALE = (214, 224, 238)
class Look:
    def __init__(s, F, draft=False):
        s.F = F; s.W, s.H, s.bar = sizes(F.portrait); s.PW, s.PH = s.W, s.H - 2 * s.bar; k = min(s.W, s.H) / 1080; s.f1 = ImageFont.truetype(font('jb'), int(21 * k)); s.f2 = ImageFont.truetype(font('jb'), int((44 if F.portrait else 38) * k)); W, H = s.PW, s.PH; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); s.V = (1 - .62 * np.clip((np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) - .45) / .95, 0, 1) ** 1.6)[..., None].astype(np.float32); r = np.random.default_rng(1); s.G = [cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), .8)[..., None] * 3.0 for _ in range(7)]; s.sub = s._subs() if F.set['subtitles'] else []
        s.hud = str(F.set['hud']); w = int(W * 1.7); g = np.linspace(0, 1, w, dtype=np.float32); l = 6 + 22 * np.exp(-((g - .12) / .05) ** 2) + 16 * np.exp(-((g - .55) / .10) ** 2) + 30 * np.exp(-((g - .90) / .025) ** 2); s.PA = np.repeat(l[None, :, None], H, 0) * np.array([1.15, 1.0, .86], np.float32); al = np.ones((H, w), np.float32); e = int(W * .10); al[:, :e] = np.linspace(0, 1, e); al[:, -e:] = np.linspace(1, 0, e); s.PL = (al * al * (3 - 2 * al))[..., None]
        s.cuts = [b.t0 for a, b in zip(F.scenes, F.scenes[1:])]
    def _subs(s):
        reds = {norm(x) for x in s.F.set['red']}; mx = s.W * (.80 if s.F.portrait else .62); W = []; out = []
        for a, b, t in s.F.cues:
            ws = t.split(); n = sum(len(w) + 1 for w in ws) or 1; k = 0
            for w in ws: q = a + (b - a) * k / n; k += len(w) + 1; W.append((q, a + (b - a) * k / n, w))
        g = []; S = []
        for i, w in enumerate(W):       # sentences first, then every long one in equal lines: no lonely last word
            if g and (g[-1][2][-1] in '.?!…' and (len(g) > 2 or w[0] - g[-1][1] > .25) or w[0] - g[-1][1] > .7): S.append(g); g = []
            g.append(w)
        if g: S.append(g)
        ln = lambda q: s.f2.getlength(' '.join(x[2] for x in q))
        for g in S:
            n = math.ceil(ln(g) / mx)
            while g:
                k = len(g)
                if n > 1:
                    aim = ln(g) / n; k = 1
                    while k < len(g) and ln(g[:k + 1]) <= mx and (ln(g[:k]) < aim * .92 or ln(g[k:]) > (n - 1) * mx): k += 1
                elif ln(g) > mx:
                    while k > 1 and ln(g[:k]) > mx: k -= 1
                out.append(g[:k]); g = g[k:]; n = max(1, n - 1)
        L = []
        for i, g in enumerate(out): e = min(out[i + 1][0][0], g[-1][1] + 1.2) if i + 1 < len(out) else g[-1][1] + 1.0; L.append((g[0][0], e, g, [norm(w[2]) in reds or (not reds and any(c.isdigit() for c in w[2])) for w in g]))
        return L
    def words(s, im, T, person):
        """typed words (on the lower bar in 16:9, over the picture in 9:16); REC and the file number only over the scenes"""
        o = Image.new('RGBA', (s.W, s.H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); any_ = False; m = int(s.W * .023)
        if not person:
            any_ = True; y = s.bar + int(26 * min(s.W, s.H) / 1080); f = int(T * 24 + .01); q = f'REC {f // 86400:02d}:{f // 1440 % 60:02d}:{f // 24 % 60:02d}:{f % 24:02d}'; w = d.textlength(q, font=s.f1); d.text((s.W - m - w, y), q, font=s.f1, fill=PALE + (170,)); T % 1 < .6 and d.ellipse((s.W - m - w - 30, y + 6, s.W - m - w - 14, y + 22), fill=RED + (255,)); s.hud and d.text((m, y), s.hud.upper(), font=s.f1, fill=PALE + (170,))
        c = next((x for x in s.sub if x[0] <= T < x[1]), None)
        if c:
            any_ = True; a, e, g, rd = c; full = ' '.join(x[2] for x in g); x = (s.W - d.textlength(full, font=s.f2)) / 2; h = s.f2.size; y = s.H - s.bar + (s.bar - h) / 2 - h * .15 if not s.F.portrait else s.H * .735; al = int(255 * (1 - ss(e - .25, e, T)))
            for (t0, t1, w), r in zip(g, rd):
                n = len(w) if T >= t1 else int(math.ceil(len(w) * max(0, (T - t0) / max(.05, min(.35, t1 - t0))))); n = min(len(w), n)
                if T < t0: break
                d.text((x, y), w[:n], font=s.f2, fill=(RED if r else (240, 243, 248)) + (al,)); x += d.textlength(w[:n] if n < len(w) else w + ' ', font=s.f2)
            d.rectangle((x + 2, y + h * .12, x + 2 + h * .42, y + h * 1.12), fill=RED + (al if T * 2 % 1 < .6 or T < g[-1][1] else 0,))
        if not any_: return im
        A = np.asarray(o).astype(np.float32); sh = cv2.GaussianBlur(A[..., 3], (0, 0), 7)[..., None] / 255; q = A[..., 3:] / 255; return (im * (1 - .55 * sh)) * (1 - q) + A[..., 2::-1] * q
    def wipe(s, a, i):
        """a dark steel post passes the lens at every cut"""
        for n, c in enumerate(s.cuts):
            x = i - round(c * 24)
            if abs(x + .5) < 16:
                w = s.PA.shape[1]; W = s.PW; x0 = int(W / 2 + (1 if n % 2 else -1) * 1.36 * (x + .5) / 16 * W - w / 2); l, r = max(0, x0), min(W, x0 + w)
                if r > l: A = s.PL[:, l - x0:r - x0]; a[:, l:r] = a[:, l:r] * (1 - A) + s.PA[:, l - x0:r - x0] * A
        return a
    def finish(s, a, i, person=False):
        N = round(s.F.dur * 24); a = s.wipe(a, i); k = (ss(0, 14, i) if not (person and i < 14) else 1) * (1 - ss(N - 16, N - 2, i) if not person else 1); a = a * k + s.G[(i * 4) % 7]; o = np.zeros((s.H, s.W, 3), np.float32); o[s.bar:s.H - s.bar] = a; return np.clip(s.words(o, i / 24, person), 0, 255).astype(np.uint8)
    def person(s, im, i):
        """the speaker: cool, dark, almost without colour"""
        a = im.astype(np.float32); l = (a @ np.array([.114, .587, .299], np.float32))[..., None]; a = l + (a - l) * .28; x = np.clip(a / 255, 0, 1); x = x * .55 + .45 * x * x * (3 - 2 * x); x = x * np.array([1.05, 1.0, .965], np.float32) * .96; return s.finish(x * 255 * (.35 + .65 * s.V), i, True)
class Maker:
    def __init__(s, F, d, look, keys=None):
        s.L = look; s.J = json.load(open(d + '/lines.json')); dk = s.J['dark']; c = np.array({'sepia': (.050, .031, .016), 'teal': (.010, .042, .043)}.get(s.J['theme'], (.013, .026, .055))); hz = lambda t: (.034, tuple(c * (1 if dk is None else .35 + .65 * ss(dk - .4, dk + 3, t)))); s.sc = B.Scene(d, hz)
        if keys: s.sc.keys = keys
        s.lin = Lines(d, s.sc); s.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s.dis.setFinestScale(1); s.last = None
    def base(s, i):
        if s.last is None or s.last[0] != i: s.last = (i, *s.sc.frame(i))
        return s.last[1], s.last[2]
    def one(s, i, blur=True):
        im, Z = s.base(i); g = lambda a: cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); h, w = im.shape[:2]
        if blur and i + 1 <= s.sc.b:
            n = s.base(i + 1)[0]; f = cv2.GaussianBlur(s.dis.calc(g(im), g(n), None), (0, 0), 2); gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); a = np.mean([cv2.remap(im, gx - f[..., 0] * np.float32(q), gy - f[..., 1] * np.float32(q), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) for q in np.linspace(-.25, .25, 7)], 0).astype(np.float32)
        else: a = im.astype(np.float32)
        a = cv2.resize(a, (s.L.PW, s.L.PH), interpolation=cv2.INTER_LANCZOS4); a += .35 * (a - cv2.GaussianBlur(a, (0, 0), 1.5)); a = s.lin.put(a, Z, i / 24); return s.L.finish(a * s.L.V, i)
def enc(path, W, H, small=0):
    v = 'format=yuv420p' if not small else f'scale={small}:-2,format=yuv420p'; return subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -vf {v} -c:v libx264 -crf 17 -preset medium -g 48 -threads 1 {path}'.split(), stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
def part(job):
    """frames i0..i1 of a scene (or of the speaker) as one small film"""
    kind, d, i0, i1, out, end = job
    if os.path.exists(out): return out
    if time.time() > end: return None
    from . import film
    F = film.load(); L = Look(F); tmp = f'{out[:-4]}.{os.getpid()}.part.mp4'; p = enc(tmp, L.W, L.H)
    if kind == 'scene':
        m = Maker(F, d, L)
        for i in range(i0, i1): p.stdin.write(m.one(i).tobytes())
    else:
        r = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{i0 / 24:.4f}', '-i', F.voice, '-frames:v', str(i1 - i0), '-vf', f'fps=24,scale={L.PW}:{L.PH}:force_original_aspect_ratio=increase,crop={L.PW}:{L.PH}:(iw-ow)/2:(ih-oh)*{.5 if F.portrait else .30},setsar=1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE); last = np.zeros((L.PH, L.PW, 3), np.uint8)
        for i in range(i0, i1):
            q = r.stdout.read(L.PW * L.PH * 3)
            if len(q) == L.PW * L.PH * 3: last = np.frombuffer(q, np.uint8).reshape(L.PH, L.PW, 3)
            p.stdin.write(L.person(last, i).tobytes())
        r.kill()
    p.stdin.close(); p.wait()
    if p.returncode: raise SystemExit('ffmpeg could not write ' + out)
    os.replace(tmp, out); return out
# ---------------------------------------------------------------- sounds: few, soft, never under every movement
def sounds(ev, dur, path):
    import scipy.signal as sg
    SR = 48000; n = int(dur * SR) + 1; out = np.zeros((n, 2)); r = np.random.default_rng(3); bp = lambda x, a, b: sg.sosfiltfilt(sg.butter(2, [a, b], 'band', fs=SR, output='sos'), x)
    def add(t, x, g, pan=0):
        i = int(max(0, t) * SR); x = x[:max(0, n - i)]
        if len(x): out[i:i + len(x), 0] += x * g * (1 - pan) ** .5; out[i:i + len(x), 1] += x * g * (1 + pan) ** .5
    def tap(f, d=.10): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * t * (1 - .5 * t)) * np.exp(-t * 60) * .8 + bp(r.standard_normal(len(t)), 400, 2600) * np.exp(-t * 110) * .5
    def air(d): m = int(d * SR); return bp(r.standard_normal(m), 350, 1500) * np.sin(np.pi * np.linspace(0, 1, m)) ** 2
    last = -9
    for e in sorted(ev, key=lambda e: e['t']):
        t, k, p = e['t'], e['kind'], max(-.4, min(.4, e['x'] / 8))
        if k == 'stamp': add(t, tap(170, .12), .050, p); last = t
        elif k == 'tick': add(t, tap(520, .04), .022, p)
        elif k in ('photo', 'open') and t - last > 2.2: add(t, air(.9), .010, p); add(t + .62, tap(330, .07), .013, p); last = t     # never two close together
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
if __name__ == '__main__':
    import sys
    J = json.load(open(sys.argv[1])); k, n = int(sys.argv[2]), int(sys.argv[3])
    for j in J[k::n]: part(j)
