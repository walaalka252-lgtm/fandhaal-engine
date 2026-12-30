#!/usr/bin/env python3
"""Case File 3D. Commands (P = the project folder):
  setup              what is needed (Blender's Python module, OpenCV, numba …)
  new P              a new project with a film.py to fill in
  pauses P           the pauses of the voice (cuts belong there)
  plan P             checks the times, builds every scene once, tells how long the film takes
  look P [n ...]     six pictures of every scene (or of the scenes n) on one sheet: work/look_n.jpg
  draft P            the whole film small and rough with voice: draft.mp4 and work/draft.jpg (a few minutes)
  render P [--minutes 9] [--fast]   draws the film; run it again until it says READY
  join P             the film with voice, sounds, words: film.mp4
  check P            jumps, length, a contact sheet of the finished film
"""
import sys, os, subprocess, time, shutil, glob, math
HERE = os.path.dirname(os.path.abspath(__file__))
def sh(*a, **k): return subprocess.run(a, **k)
def setup():
    miss = []
    for m, p in (('numpy', 'numpy'), ('scipy', 'scipy'), ('PIL', 'pillow'), ('cv2', 'opencv-python-headless'), ('numba', 'numba'), ('shapely', 'shapely'), ('OpenEXR', 'OpenEXR')):
        if sh(sys.executable, '-c', 'import ' + m, capture_output=True).returncode: miss.append(p)
    if sh(sys.executable, '-c', 'import bpy', capture_output=True).returncode: miss.append('bpy')
    if miss:
        print('installing', *miss, flush=True)
        for extra in (['--break-system-packages'], []):
            if not sh(sys.executable, '-m', 'pip', 'install', '-q', *extra, *miss).returncode: break
    r = sh(sys.executable, '-c', 'import bpy,cv2,scipy,numba,shapely,OpenEXR;print("Blender",bpy.app.version_string)', capture_output=True, text=True); f = shutil.which('ffmpeg')
    if r.returncode or not f:
        print('! not ready:', (r.stderr or '')[-400:], '' if f else 'ffmpeg is missing'); print(f'  this is Python {sys.version.split()[0]}. bpy needs the Python version it was made for (bpy 5.x: 3.13 or 3.11; bpy 4.x: 3.11): try python3.11 / python3.13 run.py setup and use that Python for all commands.'); sys.exit(1)
    print('ready ·', r.stdout.strip().split('\n')[-1], '·', os.cpu_count(), 'processor cores')
if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'): print(__doc__); sys.exit()
CMD = sys.argv[1]; ARGS = [a for i, a in enumerate(sys.argv[2:], 2) if not a.startswith('--') and sys.argv[i - 1] != '--minutes']
if CMD == 'setup': setup(); sys.exit()
P = os.path.abspath(ARGS[0] if ARGS else '.')
if CMD == 'new':
    os.makedirs(P, exist_ok=True); t = os.path.join(P, 'film.py')
    if not os.path.exists(t): shutil.copy(os.path.join(HERE, 'examples', 'start.py'), t)
    print('project:', P, '· put voice.m4a (or footage.mp4) and voice.srt into it, then write film.py'); sys.exit()
os.environ['CASE_PROJECT'] = P; os.environ['PYTHONPATH'] = HERE; os.environ.setdefault('NUMBA_CACHE_DIR', os.path.join(P, 'work', 'numba')); sys.path.insert(0, HERE); W = os.path.join(P, 'work'); os.makedirs(W, exist_ok=True)
from engine import film
def opt(n, d): return type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
def pauses(path):
    r = sh('ffmpeg', '-hide_banner', '-i', path, '-vn', '-af', 'silencedetect=noise=-32dB:d=0.18', '-f', 'null', '-', capture_output=True, text=True).stderr; a = [float(l.split('silence_start:')[1].split()[0]) for l in r.split('\n') if 'silence_start' in l]; b = [float(l.split('silence_end:')[1].split()[0]) for l in r.split('\n') if 'silence_end' in l]; return list(zip(a, b))
if CMD == 'pauses':
    v = next((x for x in sorted(glob.glob(P + '/voice.*') + glob.glob(P + '/footage.*')) if not x.endswith('.srt')), None)
    if not v: sys.exit('no voice.* or footage.* in the project')
    print(' '.join(f'{(a + b) / 2:.2f}({b - a:.2f})' for a, b in pauses(v))); print('length', round(film.length(v), 2)); sys.exit()
F = film.load(); SC = [s for s in F.scenes if s.kind == 'scene']; FAST = '--fast' in sys.argv or (CMD != 'draft' and os.path.exists(W + '/fast')); CORES = os.cpu_count() or 2
MODE = dict(full=((720, 1120) if F.portrait else (1280, 536), 8, 1.0), fast=((576, 896) if F.portrait else (960, 402), 6, 1.5), draft=((324, 504) if F.portrait else (576, 242), 4, 2.0), look=((432, 672) if F.portrait else (768, 322), 6, 1.0))
def stage(s, d, mode, what, end=1e18):
    (w, h), spp, gap = MODE[mode]; p = subprocess.Popen([sys.executable, '-W', 'ignore', '-m', 'engine.stage', str(s.no), d, str(w), str(h), str(spp), what, str(end), str(gap)], cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); tail = []; n = 0
    for l in p.stdout:
        tail.append(l)
        if l.startswith('!') or ' s a picture' in l or 'could not be made' in l: print('  ' + l.rstrip(), flush=True)
        if l.startswith('KEYS'): n = int(l.split()[1])
    if p.wait(): print(''.join(x for x in tail[-16:] if 'WARNING' not in x)); sys.exit(f'scene {s.no + 1} did not work: correct film.py')
    return n
def pick(): return [s for s in SC if len(ARGS) < 2 or str(s.no + 1) in ARGS[1:]]
rng = lambda s: (round(s.t0 * 24), round(s.t1 * 24) if s is not F.scenes[-1] else round(F.dur * 24))
def folder(s, mode): return f'{W}/keys_{s.no + 1}_{film.key(F, s)}_{mode}'
def cutkey(): import hashlib; return hashlib.sha1(repr([[(s.kind, s.t0, s.t1) for s in F.scenes], {k: v for k, v in F.set.items() if k not in ('sounds',)}, F.cues]).encode()).hexdigest()[:8]
def jobs(mode, end):
    J = []; ck = cutkey(); os.makedirs(W + '/parts', exist_ok=True)
    for s in F.scenes:
        a, b = rng(s); d = folder(s, mode) if s.kind == 'scene' else ''; q = os.path.basename(d) if d else f'person_{s.no + 1}'
        for i in range(a, b, 120): J.append((s.kind, d, i, min(b, i + 120), f'{W}/parts/{q}_{ck}_{i}.mp4', end))
    return J
def draw(mode, end):
    for s in SC:
        d = folder(s, mode); import json; k = d + '/keys.json'
        if not (os.path.exists(k) and os.path.exists(d + '/path.npz') and all(os.path.exists(f'{d}/{i:05d}.exr') for i in json.load(open(k)))):
            if time.time() > end - 25: return False
            print(f'scene {s.no + 1}: pictures', flush=True); stage(s, d, mode, 'keys', end)
            if not all(os.path.exists(f'{d}/{i:05d}.exr') for i in json.load(open(k))): return False
    J = jobs(mode, end); todo = [j for j in J if not os.path.exists(j[4])]
    if todo and time.time() < end - 20:
        print(f'{len(J) - len(todo)} of {len(J)} pieces of film ready', flush=True)
        import json
        json.dump(todo, open(W + '/jobs.json', 'w')); n = max(1, min(CORES, 8, len(todo))); ps = [subprocess.Popen([sys.executable, '-W', 'ignore', '-m', 'engine.post', W + '/jobs.json', str(k), str(n)], cwd=HERE, stderr=open(f'{W}/err_{k}.txt', 'w')) for k in range(n)]
        if any([p.wait() for p in ps]): sys.exit('a piece of film did not work:\n' + ''.join(open(f'{W}/err_{k}.txt').read()[-900:] for k in range(n)))
        print(f'{sum(os.path.exists(j[4]) for j in J)} of {len(J)} pieces of film ready', flush=True)
    return all(os.path.exists(j[4]) for j in J)
def join(mode, out):
    import json
    from engine import post
    J = jobs(mode, 0); miss = [j for j in J if not os.path.exists(j[4])]
    if miss: sys.exit(f'{len(miss)} of {len(J)} pieces are missing: run render until READY')
    open(W + '/list.txt', 'w').write(''.join(f"file '{j[4]}'\n" for j in J)); ev = [e for s in SC for e in json.load(open(folder(s, mode) + '/events.json'))]; au = [F.voice] if F.voice else []
    if F.set['sounds']: post.sounds(ev, F.dur, W + '/sounds.wav'); au.append(W + '/sounds.wav')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', W + '/list.txt'] + [x for a in au for x in ('-i', a)]
    if len(au) == 2: cmd += ['-filter_complex', '[1:a]aresample=48000,apad[v];[2:a]anull[s];[v][s]amix=2:duration=longest:normalize=0,alimiter=limit=.95[a]', '-map', '0:v', '-map', '[a]']
    elif au: cmd += ['-map', '0:v', '-map', '1:a']
    tmp = out[:-4] + '.part.mp4'; r = sh(*cmd, '-t', f'{F.dur:.3f}', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp)
    if r.returncode: sys.exit('ffmpeg could not write the film')
    os.replace(tmp, out); print(os.path.basename(out), round(os.path.getsize(out) / 1e6, 1), 'MB')
def check(f, sheet):
    import cv2, numpy as np
    c = cv2.VideoCapture(f); p = None; o = []; g = []; i = 0; n = int(c.get(7)); ps = {j for s in F.scenes if s.kind == 'person' for j in range(*rng(s))}; bar = 120 if F.portrait else 138
    while 1:
        k, a = c.read()
        if not k: break
        if i % max(1, n // 30) == 0: g.append(cv2.resize(a, (270, 480) if F.portrait else (480, 270)))
        a = cv2.resize(a[bar + 40:-bar], (320, 180), interpolation=cv2.INTER_AREA).astype(float)
        if p is not None: o.append(np.abs(a - p).mean())
        p = a; i += 1
    o = np.array(o); j = []
    for k in range(3, len(o) - 3):
        m = np.median(o[k - 3:k + 4])
        if o[k] > max(4.5, 2.4 * m) and k + 1 not in ps: j.append(round((k + 1) / 24, 2))
    q = 8 if F.portrait else 5
    while len(g) % q: g.append(np.zeros_like(g[0]))
    cv2.imwrite(sheet, np.vstack([np.hstack(g[k:k + q]) for k in range(0, len(g), q)])); L = film.length(f); st = [k for k in range(20, len(o) - 20) if o[k] < .02 and k + 1 not in ps]; print(f'length {L:.2f} s (voice {F.dur:.2f}) · jumps in the scenes: {j or "none"} · frozen pictures: {len(st)} · {os.path.relpath(sheet, P)}'); print('good' if not j and not st and abs(L - F.dur) < .2 else '! look at these seconds and correct them')
if CMD == 'plan':
    ok = True; e = 0; ps = pauses(F.voice) if F.voice else []
    def bad(m):
        global ok
        ok = False; print('! ' + m)
    if not F.scenes: bad('film.py has no scene(...) lines')
    if not F.voice: print('! there is no voice yet: the film is as long as the last scene')
    for i, s in enumerate(F.scenes):
        d = s.t1 - s.t0; print(f'{i + 1}. {s.t0:6.2f}-{s.t1:6.2f}  {d:5.1f} s  {s.kind}{" · " + s.fn.__name__ if s.fn else ""}')
        if abs(s.t0 - e) > .05: bad(f'scene {i + 1} begins at {s.t0}, the one before ends at {e}')
        if s.kind == 'scene' and not 6 <= d <= 45: bad(f'scene {i + 1}: a scene lasts 6 to 45 seconds')
        if s.kind == 'person' and not F.set['footage']: bad('person(...) needs FILM["footage"]')
        if i and ps and not any(a - .12 <= s.t0 <= b + .12 for a, b in ps): n = min(ps, key=lambda q: abs((q[0] + q[1]) / 2 - s.t0)); bad(f'the cut at {s.t0} is not in a pause of the voice; the next pause is at {(n[0] + n[1]) / 2:.2f}')
        e = s.t1
    if F.scenes and abs(e - F.dur) > .15: bad(f'the film ends at {e}, the voice at {F.dur:.2f}: the last scene must end at {F.dur:.2f}')
    names = [s.fn.__name__ for s in SC]
    if len(set(names)) < len(names): bad('the same scene is used twice: every scene has its own world')
    K = {'full': 0, 'fast': 0}; fr = sum(b - a for a, b in map(rng, F.scenes))
    for s in SC: K['full'] += stage(s, f'{W}/plan_{s.no + 1}', 'full', 'keys', -1)
    m = (K['full'] * 10.5 + fr * .4) * 2 / CORES / 60; q = (K['full'] * .72 * 5.6 + fr * .36) * 2 / CORES / 60; print(f'{K["full"]} pictures to draw, {fr} frames to compute on {CORES} cores: about {m:.0f} minutes in full quality, about {q:.0f} with --fast'); print('the plan is good' if ok else 'correct the lines with ! and run plan again')
elif CMD == 'look':
    import cv2, numpy as np
    from engine import post
    for s in pick():
        d = f'{W}/look_{s.no + 1}'; shutil.rmtree(d, ignore_errors=True); D = s.t1 - s.t0; ts = [s.t0 + D * k for k in (.06, .24, .42, .60, .78, .95)]; print(f'scene {s.no + 1}', flush=True); stage(s, d, 'look', ','.join(f'{t:.3f}' for t in ts)); lk = post.Look(F); lk.cuts = []; im = []
        for f in sorted(glob.glob(d + '/*.exr')): i = int(os.path.basename(f)[:5]); m = post.Maker(F, d, lk, [i]); a = m.one(i, False); im.append(cv2.resize(a, (432, 768) if F.portrait else (960, 540), interpolation=cv2.INTER_AREA))
        n = 6 if F.portrait else 2; cv2.imwrite(f'{W}/look_{s.no + 1}.jpg', np.vstack([np.hstack(im[k:k + n]) for k in range(0, 6, n)]), [1, 90]); shutil.rmtree(d, ignore_errors=True); print(f'  work/look_{s.no + 1}.jpg')
elif CMD == 'draft':
    if draw('draft', time.time() + 60 * opt('--minutes', 9.0) - 20): join('draft', P + '/draft.mp4'); check(P + '/draft.mp4', W + '/draft.jpg')
    else: print('NOT READY: run draft again, it goes on where it stopped')
elif CMD == 'render':
    if FAST: open(W + '/fast', 'w').close()
    print('READY: run join' if draw('fast' if FAST else 'full', time.time() + 60 * opt('--minutes', 9.0) - 40) else 'NOT READY: run the same command again, it goes on where it stopped')
elif CMD == 'join': join('fast' if FAST else 'full', P + '/film.mp4')
elif CMD == 'check': check(P + '/film.mp4', W + '/film.jpg')
else: print(__doc__)
