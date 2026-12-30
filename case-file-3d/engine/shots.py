"""the archive photographs: a picture of the user, a frame of the footage, a small set built here, or a function of film.py. Always black and white, with grain. python3 -m engine.shots <kind:name> <file.png>"""
import sys, os, subprocess
from .common import *
def grade(src, dst, tall=None):
    import cv2, numpy as np
    a = cv2.imread(src)
    if a is None: raise SystemExit('cannot open ' + src)
    h, w = a.shape[:2]; k = 1200 / max(h, w); a = cv2.resize(a, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; h, w = g.shape
    if w / h > 1.5: q = int(h * 1.5); g = g[:, (w - q) // 2:(w - q) // 2 + q]
    if h / w > 1.35: q = int(w * 1.35); g = g[int((h - q) * .35):int((h - q) * .35) + q]
    h, w = g.shape; g = cv2.GaussianBlur(g, (0, 0), 1.0); lo, hi = np.percentile(g, (1, 99.3)); g = np.clip((g - lo) / max(.05, hi - lo), 0, 1); g = g * .75 + .25 * g * g * (3 - 2 * g); r = np.random.default_rng(2); n = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), 1.0) * 2; g = np.clip(g * .90 + .05 + n * .045, 0, 1); yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; g = (g * (1 - .35 * np.clip(xx ** 2 + yy ** 2 - .7, 0, 1))).astype(np.float32); b = int(.02 * w); p = np.full((h + 2 * b, w + 2 * b, 3), (.80, .86, .89), np.float32); p[b:-b, b:-b] = np.stack([g * .95, g * .985, g], -1); cv2.imwrite(dst, (p * 255).astype(np.uint8))
def main():
    code, out = sys.argv[1], sys.argv[2]; kind, _, name = code.partition(':'); tmp = out[:-4] + '.tmp.jpg'
    if code.startswith('footage@'):
        from . import film
        F = film.load(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', code[8:], '-i', F.voice, '-frames:v', '1', '-q:v', '2', tmp]); grade(tmp, out); os.remove(tmp); return
    if kind == 'file': grade(os.path.join(PROJECT, name), out); return
    from . import world as w, sets
    from . import film
    g = dict(vars(w)); g.update({k: v for k, v in vars(sets).items() if not k.startswith('_')})
    if name.startswith('model:'): sets.one(name[6:])
    elif name in sets.SETS: sets.SETS[name]()
    else:
        F = film.load(); env = dict(g); film.run(F.src, env)
        if name not in env: raise SystemExit(f'no picture, set or function with the name {name!r}; sets: ' + ', '.join(sets.SETS))
        env[name]()
    sets.render(tmp); grade(tmp, out); os.remove(tmp)
if __name__ == '__main__': main()
