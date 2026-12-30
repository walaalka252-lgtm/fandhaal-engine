"""builds ONE scene of film.py and draws its key pictures. python3 -m engine.stage <no> <folder> <w> <h> <spp> <keys|times 1,2,3> <end time> <gap factor>"""
import sys, os, json, time
from . import film
def main():
    no = int(sys.argv[1]); d = sys.argv[2]; w, h, spp = map(int, sys.argv[3:6]); what = sys.argv[6]; end = float(sys.argv[7]); gap = float(sys.argv[8]); F = film.load(); sc = F.scenes[no]; t0, t1 = sc.t0, sc.t1
    from . import world as W
    import numpy as np
    W.FILM_[0] = F; W.PORTRAIT[0] = F.portrait; W.T01[:] = [t0, t1]; W.NOW[0] = F.set['theme'] if F.set['theme'] in W.THEME else 'navy'; g = {k: v for k, v in vars(W).items() if not k.startswith('_')}; g['PORTRAIT'] = F.portrait; L = film.run(F.src, g); L[no].fn(); W.finish(t0, t1); H = W.bake(); a, b = round(t0 * 24) - 1, round(t1 * 24) + 1; cams = []; mats = []; foc = []
    for i in range(a, b + 1): foc.append(W.state(i / 24)); cams.append(np.array(W.cam.matrix_world)); mats.append([np.array(o.matrix_world) for o in H])
    os.makedirs(d, exist_ok=True); cams = np.array(cams); foc = np.array(foc); mats = np.array(mats).reshape(len(cams), len(H), 4, 4); ix = {o.name: k for k, o in enumerate(H)}
    for l in W.LINES:
        for q in ('a', 'b'):
            if isinstance(l.get(q), dict) and 'o' in l[q]: l[q]['i'] = ix[l[q].pop('o')]
    json.dump(dict(lines=W.LINES, dark=W.DARK[0], theme=W.NOW[0], t0=t0, t1=t1), open(d + '/lines.json', 'w')); json.dump([e for e in W.EVENTS if t0 - .2 < e['t'] < t1], open(d + '/events.json', 'w')); np.savez(d + '/path.tmp.npz', cams=cams, mats=mats, foc=foc, a=a, b=b, lens=W.cd.lens, wh=(w, h)); os.replace(d + '/path.tmp.npz', d + '/path.npz')
    # what cannot be read, and how fast the camera is
    f = W.cd.lens / 36; asp = h / w
    def pr(i, p): c = cams[i]; q = c[:3, :3].T @ (np.asarray(p) - c[:3, 3]); return (f * q[0] / max(.05, -q[2]), f * q[1] / max(.05, -q[2]), -q[2])
    for q in W.SEEN:
        k = ix.get(q['o'].name); best = 9
        for T in np.arange(q['t'], min(t1 - .2, q['t'] + 1.6), .2):
            i = min(len(cams) - 1, max(0, round(T * 24) - a)); M = mats[i, k] if k is not None else np.array(q['o'].matrix_world); P = [pr(i, (M @ np.array([q.get('dx', 0) + sx * q['w'] / 2, 0, q['base'] + z * q['h'], 1]))[:3]) for sx in (-1, 1) for z in (0, 1)]; best = min(best, max(max(abs(x) - .5, abs(y) - asp / 2) if z > .1 else 1 for x, y, z in P))
        if best > .012: print(f'!  scene {no + 1}: "{q["name"]}" (up at {q["t"]:.1f} s) is {min(100, best * 100):.0f}% outside the picture while it has to be read: camera back, or move it', flush=True)
        if q['t'] > t1 - .8: print(f'!  scene {no + 1}: "{q["name"]}" is ready at {q["t"]:.1f} s but the scene ends at {t1}: earlier, or a longer scene', flush=True)
    v = np.linalg.norm(np.diff(cams[:, :3, 3], axis=0), axis=1) * 24; px = []
    for i in range(0, len(cams) - 13, 6): p = cams[i][:3, 3] - cams[i][:3, 2] * foc[i]; x, y, z = pr(i + 12, p); px.append(math_hyp(x, y) * 2)
    if px and max(px) > .62: i = px.index(max(px)) * 6; print(f'!  scene {no + 1}: the camera is too fast at {t0 + i / 24:.1f} s ({max(px) * 100:.0f}% of the picture in a second): more time or a shorter way', flush=True)
    if len(v) and np.percentile(v, 10) < .06: print(f'!  scene {no + 1}: the camera almost stands still at {t0 + int(np.argmin(v)) / 24:.1f} s: it must always move', flush=True)
    low = cams[:, 2, 3].min()
    if low < .45: print(f'!  scene {no + 1}: the camera goes down to z = {low:.2f}: stay above .6', flush=True)
    if what != 'keys': K = [min(b, max(a, round(float(t) * 24))) for t in what.split(',')]
    else:
        st = max(6, round(24 * gap)); K = set(range(a, b, st)) | {b}
        for x, y, s in W.BUSY: s = max(4, round(s * (gap if s >= 12 else 1))); K |= {i for i in range(round(x * 24), round(y * 24) + 1) if i % s == 0} | {round(y * 24)}
        K = sorted(i for i in K if a <= i <= b); q = [K[0]]
        for i in K[1:-1]:
            if i - q[-1] >= (4 if any(x * 24 - 4 <= i <= y * 24 + 4 and s < 12 for x, y, s in W.BUSY) else 8): q.append(i)
        X = {i for t in W.SHARP for i in (int(t * 24), int(t * 24) + 7) if a < i < b}; K = sorted(X | {i for i in q + [K[-1]] if all(abs(i - x) > 3 for x in X) or i in (a, b)}); json.dump(K, open(d + '/keys.json', 'w'))
    if what == 'keys' and end < 0: print('KEYS', len(K)); return
    for n, i in enumerate(K):
        p = f'{d}/{i:05d}.exr'
        if os.path.exists(p): continue
        if time.time() > end: print('TIME', flush=True); return
        q = time.time(); W.state(i / 24); W.exr(p, w, h, spp, i % 997)
        if n % 10 == 0: print(f'{n + 1}/{len(K)} ({time.time() - q:.1f} s a picture)', flush=True)
    print('DONE')
def math_hyp(x, y): return (x * x + y * y) ** .5
main()
