#!/usr/bin/env python3
"""3D Paper Animation. Commands (P = the project folder):
  setup              what is needed (Blender's Python module, OpenCV …)
  new P              a new project with a film.py to fill in
  pauses P           the pauses of the voice (cuts belong there)
  plan P             checks the times, tells how long the film takes to draw
  look P [n]         five pictures of every scene (or of scene n) on one sheet: work/look_n.jpg
  motion P [n]       the whole scene small, as a strip, with the speed of the camera: work/motion_n.jpg
  render P [--minutes 9] [--fast]   draws the film; run it again until it says READY
  join P             the film with voice, sounds, subtitles: film.mp4
                     (render P --draft and join P --draft: the whole film quick and rough, to see the timing with the voice)
  check P            jumps, length, a contact sheet of the finished film
"""
import sys, os, subprocess, time, json, shutil, glob, math
HERE = os.path.dirname(os.path.abspath(__file__))
def sh(*a, **k): return subprocess.run(a, **k)
def setup():
    miss = []
    for m, p in (('numpy', 'numpy'), ('scipy', 'scipy'), ('PIL', 'pillow'), ('cv2', 'opencv-python-headless')):
        try: __import__(m)
        except Exception: miss.append(p)
    if sh(sys.executable, '-c', 'import bpy', capture_output=True).returncode: miss.append('bpy')
    if miss:
        print('installing', *miss, flush=True)
        for extra in (['--break-system-packages'], []):
            if not sh(sys.executable, '-m', 'pip', 'install', '-q', *extra, *miss).returncode: break
    r = sh(sys.executable, '-c', 'import bpy,cv2,scipy;print("Blender",bpy.app.version_string)', capture_output=True, text=True); f = shutil.which('ffmpeg')
    if r.returncode or not f:
        print('! not ready:', (r.stderr or '')[-400:], '' if f else 'ffmpeg is missing'); print(f'  this is Python {sys.version.split()[0]}. bpy needs the Python version it was made for (bpy 5.x: 3.13 or 3.11; bpy 4.x: 3.11): try python3.11 / python3.13 -m pip install bpy and start run.py with that Python.'); sys.exit(1)
    print('ready ·', r.stdout.strip(), '·', os.cpu_count(), 'processor cores')
if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'): print(__doc__); sys.exit()
CMD = sys.argv[1]; ARGS = [a for a in sys.argv[2:] if not a.startswith('--')]
if CMD == 'setup': setup(); sys.exit()
P = os.path.abspath(ARGS[0] if ARGS else '.')
if CMD == 'new':
    os.makedirs(P, exist_ok=True); t = os.path.join(P, 'film.py')
    if not os.path.exists(t): shutil.copy(os.path.join(HERE, 'examples', 'start.py'), t)
    print('project:', P, '· put voice.m4a (or the video) and voice.srt into it, then write film.py'); sys.exit()
os.environ['PAPER_PROJECT'] = P; os.environ['PYTHONPATH'] = HERE; sys.path.insert(0, HERE); W = os.path.join(P, 'work'); os.makedirs(W, exist_ok=True)
from engine import film
from engine.common import srt
def opt(n, d):
    return type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
def pauses(path):
    r = sh('ffmpeg', '-hide_banner', '-i', path, '-vn', '-af', 'silencedetect=noise=-32dB:d=0.18', '-f', 'null', '-', capture_output=True, text=True).stderr; a = [float(l.split('silence_start:')[1].split()[0]) for l in r.split('\n') if 'silence_start' in l]; b = [float(l.split('silence_end:')[1].split()[0]) for l in r.split('\n') if 'silence_end' in l]; return list(zip(a, b))
if CMD == 'pauses':
    v = next((x for x in sorted(glob.glob(P + '/voice.*') + glob.glob(P + '/footage.*')) if not x.endswith('.srt')), None)
    if not v: sys.exit('no voice.* or footage.* in the project')
    print(' '.join(f'{(a + b) / 2:.2f}({b - a:.2f})' for a, b in pauses(v))); print('length', round(film.length(v), 2)); sys.exit()
F = film.load(); PS = [s for s in F.scenes if s.kind == 'paper']; full = (720, 1280) if F.portrait else (1280, 720); DRAFT = '--draft' in sys.argv; FAST = '--fast' in sys.argv or os.path.exists(W + '/fast'); size = tuple(int(x * (.3 if DRAFT else .75)) // 2 * 2 for x in full) if FAST or DRAFT else full; SPP = 3 if DRAFT else 4 if FAST else 5
def stage(no, *a, quiet=True):
    p = subprocess.Popen([sys.executable, '-W', 'ignore', '-m', 'engine.stage', str(no), *map(str, a)], cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); tail = []
    for l in p.stdout:
        tail.append(l)
        if l.startswith(('!', 'TIME')) or ' s a picture' in l: print('  ' + l.rstrip(), flush=True)
    if p.wait(): print(''.join(tail[-14:])); sys.exit(f'scene {no + 1} did not work: correct film.py')
    return ''.join(tail)
def pick(): return [s for s in PS if len(ARGS) < 2 or str(s.no + 1) in ARGS[1:]]
def folder(s): return f'frames_{s.no + 1}_{film.key(F, s)}_{size[0]}'
rng = lambda s: (round(s.t0 * 24), round(s.t1 * 24))
if CMD == 'plan':
    ok = True; e = 0; ps = pauses(F.voice) if F.voice else []
    def bad(m):
        global ok
        ok = False; print('! ' + m)
    if not F.scenes: bad('film.py has no paper(...) lines')
    for i, s in enumerate(F.scenes):
        d = s.t1 - s.t0; print(f'{i + 1}. {s.t0:6.2f}-{s.t1:6.2f}  {d:5.1f} s  {s.kind}{" · " + s.fn.__name__ if s.fn else ""}')
        if abs(s.t0 - e) > .05: bad(f'scene {i + 1} begins at {s.t0}, the one before ends at {e}')
        if s.kind == 'paper' and not 4 <= d <= 22: bad(f'scene {i + 1}: a paper scene lasts 4 to 22 seconds')
        if s.kind == 'person' and not F.set['footage']: bad('person(...) needs FILM["footage"]')
        if i and ps and not any(a - .12 <= s.t0 <= b + .12 for a, b in ps):
            n = min(ps, key=lambda q: abs((q[0] + q[1]) / 2 - s.t0)); bad(f'the cut at {s.t0} is not in a pause of the voice; the next pause is at {(n[0] + n[1]) / 2:.2f}')
        e = s.t1
    if F.scenes and abs(e - F.dur) > .15: bad(f'the film ends at {e}, the voice at {F.dur:.2f}: the last scene must end at {F.dur:.2f}')
    names = [s.fn.__name__ for s in PS]
    if len(set(names)) < len(names): bad('the same scene is used twice: every scene has its own picture')
    n = sum(b - a for a, b in map(rng, PS)); c = os.cpu_count() or 2; q = n * 10.5 * 2 / c / 60
    print(f'{n} pictures to draw on {c} cores: about {q:.0f} minutes ({q / 60:.1f} hours) in full quality, about {q * .52:.0f} minutes with --fast'); print('the plan is good' if ok else 'correct the lines with ! and run plan again')
elif CMD == 'look':
    for s in pick():
        d = s.t1 - s.t0; ts = [s.t0 + d * k for k in (.08, .3, .5, .72, .92)]; k = f'st_{s.no + 1}'; shutil.rmtree(f'{W}/{k}', ignore_errors=True); os.makedirs(f'{W}/{k}'); wh = (360, 640) if F.portrait else (800, 450); print(f'scene {s.no + 1}', flush=True); stage(s.no, 'stills', *wh, 6, ','.join(f'{t:.2f}' for t in ts), k); fs = sorted(glob.glob(f'{W}/{k}/*.jpg')); import cv2, numpy as np; im = [cv2.imread(f) for f in fs]
        if F.portrait: a = np.hstack(im)
        else: a = np.vstack([np.hstack(im[:2]), np.hstack(im[2:4]), np.hstack([im[4], np.zeros_like(im[4])])])
        cv2.imwrite(f'{W}/look_{s.no + 1}.jpg', a); print(f'  work/look_{s.no + 1}.jpg')
elif CMD == 'motion':
    import cv2, numpy as np
    for s in pick():
        k = f'mo_{s.no + 1}'; shutil.rmtree(f'{W}/{k}', ignore_errors=True); os.makedirs(f'{W}/{k}'); wh = (216, 384) if F.portrait else (384, 216); a, b = rng(s); print(f'scene {s.no + 1}', flush=True); stage(s.no, 'frames', *wh, 2, a, b, k, time.time() + 1e6, 6); fs = sorted(glob.glob(f'{W}/{k}/*.jpg')); im = [cv2.imread(f) for f in fs]; v = []
        for p, q in zip(im, im[1:]): f = cv2.calcOpticalFlowFarneback(cv2.cvtColor(p, 6), cv2.cvtColor(q, 6), None, .5, 4, 31, 3, 5, 1.1, 0); v.append(float(np.median(np.hypot(f[..., 0], f[..., 1]))) * 4 / wh[0])
        im = im[::2]; n = 8 if F.portrait else 5
        while len(im) % n: im.append(np.zeros_like(im[0]))
        cv2.imwrite(f'{W}/motion_{s.no + 1}.jpg', np.vstack([np.hstack(im[i:i + n]) for i in range(0, len(im), n)])); m = max(v[3:-3] or [0]); print(f'  work/motion_{s.no + 1}.jpg · the camera crosses at most {m * 100:.0f}% of the picture in a second' + ('  ! too fast: more time between two camera keys, or keys nearer together' if m > .55 else '') + ('  ! it stands still: the camera must always move' if m < .015 else ''))
elif CMD == 'render':
    if FAST and not DRAFT: open(W + '/fast', 'w').close()
    end = time.time() + 60 * opt('--minutes', 9.0) - 45; tot = done = 0
    for s in PS:
        a, b = rng(s); k = folder(s); os.makedirs(f'{W}/{k}', exist_ok=True)
        for f in glob.glob(f'{W}/{k}/*.part.jpg'): os.remove(f)
        if time.time() < end - 40 and len(glob.glob(f'{W}/{k}/*.jpg')) < b - a: print(f'scene {s.no + 1}', flush=True); stage(s.no, 'frames', *size, SPP, a, b, k, end)
        tot += b - a; done += len(glob.glob(f'{W}/{k}/*.jpg'))
    print(f'{done} of {tot} pictures ({100 * done / max(1, tot):.0f}%)'); print(('READY: run join' + (' --draft' if DRAFT else '')) if done == tot else 'NOT READY: run the same command again, it goes on where it stopped')
elif CMD == 'join':
    from engine import join
    join.make(F, PS, {s.no: f'{W}/{folder(s)}' for s in PS}, W, P)
elif CMD == 'check':
    import cv2, numpy as np
    f = P + '/film.mp4'; c = cv2.VideoCapture(f); p = None; o = []; g = []; i = 0; n = int(c.get(7))
    while 1:
        k, a = c.read()
        if not k: break
        if i % max(1, n // 24) == 0: g.append(cv2.resize(a, (270, 480) if a.shape[0] > a.shape[1] else (480, 270)))
        a = cv2.resize(a, (320, 180)).astype(float)
        if p is not None: o.append(np.abs(a - p).mean())
        p = a; i += 1
    o = np.array(o); r = o[1:-1] / np.maximum(.8, (o[:-2] + o[2:]) / 2); j = [round((k + 1) / 24, 2) for k in np.where((r > 2.2) & (o[1:-1] > 6))[0]]; q = 8 if g[0].shape[0] > g[0].shape[1] else 5
    while len(g) % q: g.append(np.zeros_like(g[0]))
    cv2.imwrite(W + '/film.jpg', np.vstack([np.hstack(g[k:k + q]) for k in range(0, len(g), q)])); still = int((o < .05).sum()); L = film.length(f)
    print(f'length {L:.2f} s (voice {F.dur:.2f}) · jumps: {j or "none"} · frozen pictures: {still} · work/film.jpg'); print('good' if not j and abs(L - F.dur) < .2 else '! correct this')
else: print(__doc__)
