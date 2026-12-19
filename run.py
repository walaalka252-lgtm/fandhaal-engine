#!/usr/bin/env python3
"""Fandhaal Paper 3D engine: Al Vox-style 3D paper documentaries, built in Blender (Cycles) from a story file.

  python3 run.py doctor                                   check / install what it needs (Blender's Python module bpy)
  python3 run.py pauses <voice-or-video>                  the real pauses in the voice (where a cut can go)
  python3 run.py words <voice-or-video> <srt> [--from 12.4 --to 23]   when each word is said (the pauses taken into account)
  python3 run.py sheet <clip> [--every 0.25] [-o sheet.jpg]  the frames of a clip with their times (find when each label appears)
  python3 run.py init <voice-or-video> <srt> --plan plan.txt -o story.json   (borders move into the real pauses; --no-snap)
  python3 run.py els                                      the sets, camera moves, animations and elements
  python3 run.py check story.json
  python3 run.py stills story.json -o stills [--draft] [--scenes 1,2] [--at 1.5,4.0]
  python3 run.py render story.json -o out.mp4 [--budget 540] [--quality best|good|draft] [--draft]
  python3 run.py join story.json --clips clips -o out.mp4 [--mute 3,5 | --silent] [--sync sync.json]   (clips made with an AI video model;
      sync.json = {"3": [[clip s, voice s], ...]}: that moment of scene 3's clip lands on that moment of the voice)
"""
import argparse, os, sys, json, time, shutil, subprocess, glob, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p3d.common import *

HOME = os.path.expanduser('~/.p3d'); VENV = os.path.join(HOME, 'venv')
# the scene caches change when the layout / art / Blender code changes
CODE_SIG = sha(''.join(open(os.path.join(ROOT, 'p3d', f), encoding='utf-8').read() for f in ('layout.py', 'tex.py', 'story.py', 'blend_scene.py')))
def bpy_python():
    for c in (os.environ.get('P3D_BPY'), os.path.join(VENV, 'bin', 'python')):
        if c and os.path.exists(c):
            r = subprocess.run([c, '-c', 'import bpy;print(bpy.app.version_string)'], capture_output=True, text=True, timeout=180)
            if r.returncode == 0: return c, r.stdout.strip().splitlines()[-1]
    return None, None

def pip_install(pkgs):
    for extra in (['--break-system-packages'], [], ['--user', '--break-system-packages'], ['--user']):
        r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q'] + extra + pkgs, capture_output=True, text=True)
        if r.returncode == 0: return True
    return False

def doctor(args):
    ok = True
    for tool in ('ffmpeg', 'ffprobe'):
        if not shutil.which(tool): log(f'MISSING {tool}: install it (apt-get install -y ffmpeg)'); ok = False
    need = []
    for mod, pkg in (('numpy', 'numpy'), ('cv2', 'opencv-python-headless'), ('PIL', 'pillow'), ('cairosvg', 'cairosvg')):
        try: __import__(mod)
        except Exception: need.append(pkg)
    if need:
        log('installing ' + ' '.join(need) + ' …')
        if not pip_install(need): log('could not install: ' + ' '.join(need)); ok = False
    py, ver = bpy_python()
    if not py and not args.no_blender:
        log('installing Blender (the bpy module, Python 3.11; about 400 MB, a few minutes) …')
        os.makedirs(HOME, exist_ok=True); err = ''
        try:
            p311 = shutil.which('python3.11')
            if p311:
                subprocess.run([p311, '-m', 'venv', VENV], check=True, capture_output=True)
                subprocess.run([os.path.join(VENV, 'bin', 'python'), '-m', 'pip', 'install', '-q', 'bpy', 'numpy'], check=True, capture_output=True, timeout=1800)
            else:
                if not shutil.which('uv'): pip_install(['uv'])
                uv = shutil.which('uv') or os.path.expanduser('~/.local/bin/uv')
                subprocess.run([uv, 'python', 'install', '3.11'], check=True, capture_output=True, timeout=900)
                subprocess.run([uv, 'venv', '-q', '-p', '3.11', VENV], check=True, capture_output=True)
                subprocess.run([uv, 'pip', 'install', '-q', '-p', os.path.join(VENV, 'bin', 'python'), 'bpy', 'numpy'], check=True, capture_output=True, timeout=1800)
        except subprocess.CalledProcessError as e:
            err = ((e.stderr or b'').decode('utf-8', 'replace') if isinstance(e.stderr, (bytes, bytearray)) else str(e.stderr or ''))[-400:]
        except Exception as e:
            err = str(e)[-400:]
        py, ver = bpy_python()
        if not py:
            # a common reason: missing system libraries for Blender
            r = subprocess.run([os.path.join(VENV, 'bin', 'python'), '-c', 'import bpy'], capture_output=True, text=True) if os.path.exists(os.path.join(VENV, 'bin', 'python')) else None
            msg = (r.stderr.strip().splitlines()[-1] if r and r.stderr.strip() else err.strip().splitlines()[-1] if err.strip() else 'unknown')
            log('BLENDER MISSING: ' + msg)
            if 'lib' in msg and '.so' in msg:
                log('  try: apt-get install -y libxrender1 libxi6 libxkbcommon0 libsm6 libxxf86vm1 libxfixes3 libgl1 libegl1 && python3 run.py doctor')
            log('  (join works without Blender; render then uses the fast paper backend: --draft)')
    if py: log(f'BLENDER OK ({ver}) · {py}')
    log(f'Fandhaal Paper 3D engine {VERSION} · ' + ('READY' if ok else 'NOT READY'))
    return 0 if ok else 1

def cmd_init(a):
    from p3d import story
    story.init(a.source, a.srt, a.plan, a.out, a.format, True if a.face else (False if a.voice else None), a.person, a.anim, a.title, not a.no_snap)

def cmd_words(a):
    from p3d import story
    cues = parse_srt(open(a.srt, encoding='utf-8', errors='replace').read())
    P, lv = story.pauses(a.source, .06)
    ws = words_refined(cues, P) if P else words_of(cues)
    lo = a.__dict__.get('from') or 0.0; hi = a.to if a.to is not None else 1e9
    ws = [w for w in ws if lo - .05 <= w['s'] <= hi]
    if a.json:
        with open(a.json, 'w', encoding='utf-8') as f: json.dump(ws, f, ensure_ascii=False, indent=0)
    print(f'{len(ws)} words' + (' (times from the speech between the real pauses)' if P else ' (no audio: times spread over each SRT line)'))
    for w in ws: print(f'{mmss(w["s"])}  {w["s"]:8.2f}  {w["w"]}')
    return 0

def cmd_sheet(a):
    import cv2, numpy as np
    from p3d.join import probe
    d = probe(a.clip)['dur'] or 0
    if not d: print('cannot read the clip'); return 1
    ev = max(.1, a.every); ts = [round(i * ev, 2) for i in range(int(d / ev) + 1) if i * ev <= d - .02]
    ims = []
    for t in ts:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', a.clip, '-frames:v', '1', '-vf', 'scale=360:360:force_original_aspect_ratio=decrease', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
        im = cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR) if r.stdout else None
        if im is None: continue
        cv2.rectangle(im, (0, 0), (96, 30), (255, 255, 255), -1); cv2.putText(im, f'{t:.2f}s', (5, 22), cv2.FONT_HERSHEY_SIMPLEX, .65, (0, 0, 200), 2)
        ims.append(im)
    if not ims: print('no frames'); return 1
    h = max(i.shape[0] for i in ims); w = max(i.shape[1] for i in ims)
    ims = [cv2.copyMakeBorder(i, 0, h - i.shape[0], 0, w - i.shape[1], cv2.BORDER_CONSTANT, value=(0, 0, 0)) for i in ims]
    cols = 8 if w < h else 6
    while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
    sheet = np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)])
    cv2.imwrite(a.out, sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(f'{a.out}: {len(ts)} frames, every {ev:.2f} s, of {d:.2f} s')
    return 0

def cmd_pauses(a):
    from p3d import story
    P, lv = story.pauses(a.source, a.min)
    if lv is None: print('no audio (or too short)'); return 1
    print(f'{len(P)} pauses of {a.min:.2f} s or more in {mmss(lv["dur"])} · voice {lv["speech_db"]} dB, floor {lv["floor_db"]} dB, threshold {lv["threshold_db"]} dB')
    for x, y in P: print(f'{mmss(x)} – {mmss(y)}  ({y - x:.2f} s)')
    return 0

def cmd_els(a):
    from p3d import story
    print(story.els_text())

def cmd_check(a):
    from p3d import story
    probs, warn, st = story.check(a.story)
    for w in warn: print('WARN  ' + w)
    for p in probs: print('FIX   ' + p)
    n = len([p for p in st['parts'] if p['kind'] == 'paper'])
    print(('OK: ' if not probs else f'{len(probs)} to fix · ') + f'{len(st["parts"])} parts, {n} PAPER scenes, {len(warn)} warnings')
    return 1 if probs else 0

def workdir(path):
    d = os.path.splitext(os.path.abspath(path))[0] + '_work'; os.makedirs(d, exist_ok=True); return d

def frame_size(st): return (1080, 1920) if st['format'] == '9:16' else (1920, 1080)

def prepare(st, idx, p, work, quality):
    """layout of one PAPER scene → work/sNN/scene.json (cached on the scene's content)"""
    from p3d import story, layout
    sc, probs = story.norm_scene(p, st['_words'], st['format'])
    W, H = frame_size(st)
    d = os.path.join(work, 's%02d' % p['n']); os.makedirs(d, exist_ok=True)
    sig = sha([sc, W, H, p['at'], p['end'], VERSION, CODE_SIG])
    sj = os.path.join(d, 'scene.json')
    if os.path.exists(sj) and jload(sj).get('sig') == sig: return d, jload(sj)
    for q in ('best', 'good', 'draft'): shutil.rmtree(os.path.join(d, 'layers_' + q), ignore_errors=True)
    for f in glob.glob(os.path.join(d, 'art_*.png')): os.remove(f)
    S = layout.plan_scene(st, p, sc, d, W, H, quality)
    S['sig'] = sig; jsave(sj, S)
    return d, S

def blender_layers(d, quality, deadline, only=None):
    py, _ = bpy_python()
    if not py: return 'noblender'
    cmd = [py, os.path.join(ROOT, 'p3d', 'blend_scene.py'), os.path.join(d, 'scene.json'), quality, str(deadline)] + ([only] if only else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode == 3: return 'budget'
    if r.returncode != 0:
        tail = '\n'.join((r.stdout + r.stderr).strip().splitlines()[-12:]); log('Blender stopped:\n' + tail); return 'error'
    return 'ok'

def scene_video(d, quality, draft, path, fps):
    from p3d import comp
    sc = comp.Scene(d, quality, draft=draft, fps=fps)
    comp.write_video(sc, path, fps)
    return sc

def cmd_stills(a):
    from p3d import story, comp
    import numpy as np, cv2
    st = story.load(a.story); work = workdir(a.story); os.makedirs(a.out, exist_ok=True)
    want = [int(x) for x in a.scenes.split(',')] if a.scenes else None
    q = 'draft' if a.draft else st.get('quality', 'best')
    tiles = []
    for i, p in enumerate(st['parts']):
        if p['kind'] != 'paper' or (want and p['n'] not in want): continue
        d, S = prepare(st, i, p, work, q)
        if not a.draft:
            r = blender_layers(d, q, (time.time() + a.budget - 20) if a.budget else time.time() + 3600)
            if r == 'budget': print(f'RESUME: scene {p["n"]} is still rendering · run the same command again (finished layers are kept)'); return 0
            if r != 'ok': log(f'scene {p["n"]}: Blender {r}: the fast paper look is shown')
        sc = comp.Scene(d, q, draft=a.draft or not os.path.exists(os.path.join(d, 'layers_' + q, 'layers.json')))
        L = p['end'] - p['at']
        ts = [float(x) for x in a.at.split(',')] if a.at else [L * .35, L * .7, L - .15]
        for t in ts:
            f = sc.frame(min(L - .04, max(0, t)))
            fn = os.path.join(a.out, f'scene{p["n"]:02d}_{t:05.2f}.jpg'); cv2.imwrite(fn, cv2.cvtColor(f, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
            th = cv2.resize(f, (640, int(640 * f.shape[0] / f.shape[1])))
            cv2.putText(th, f'{p["n"]} @ {t:.1f}s', (12, 34), cv2.FONT_HERSHEY_SIMPLEX, .9, (255, 255, 255), 3, cv2.LINE_AA); cv2.putText(th, f'{p["n"]} @ {t:.1f}s', (12, 34), cv2.FONT_HERSHEY_SIMPLEX, .9, (168, 56, 31), 1, cv2.LINE_AA)
            tiles.append(th)
    if tiles:
        cols = 3; rows = [np.hstack(tiles[i:i + cols] + [np.zeros_like(tiles[0])] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
        sheet = np.vstack(rows); cv2.imwrite(os.path.join(a.out, 'sheet.jpg'), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 86])
        log(f'{len(tiles)} stills · {os.path.join(a.out, "sheet.jpg")}')

def cmd_render(a):
    from p3d import story, join as J
    t0 = time.time(); budget = a.budget or 1e9; deadline = t0 + budget - 25
    st = story.load(a.story); work = workdir(a.story); status = os.path.join(work, 'status.json')
    probs, warn, _ = story.check(a.story)
    if probs:
        for p in probs: print('FIX   ' + p)
        die('fix story.json first (python3 run.py check story.json)', 1)
    q = 'draft' if a.draft else (a.quality or st.get('quality', 'best'))
    fps = int(st.get('fps', 25)); W, H = frame_size(st)
    py, ver = bpy_python(); draft = a.draft or not py
    if not py and not a.draft: log('Blender is not installed (python3 run.py doctor): using the fast paper backend')
    papers = [(i, p) for i, p in enumerate(st['parts']) if p['kind'] == 'paper']
    os.makedirs(os.path.join(work, 'parts'), exist_ok=True)
    stat = jload(status) if os.path.exists(status) else {}
    videos, events = {}, {}
    from p3d import join as J2
    for i, p in papers:
        d, S = prepare(st, i, p, work, q)
        vid = os.path.join(work, 'parts', f'scene-{p["n"]:02d}{"-draft" if draft else ""}.mp4')
        key = S['sig'] + q + str(draft)
        events[i] = J2.scene_events(S)
        if os.path.exists(vid) and stat.get(vid) == key: videos[i] = vid; continue
        if not draft:
            if time.time() > deadline - 30: print(f'RESUME: {len(videos)}/{len(papers)} scenes done · run the same command again'); return 0
            ts = time.time(); r = blender_layers(d, q, deadline)
            if r == 'budget': print(f'RESUME: scene {p["n"]} is half rendered ({len(videos)}/{len(papers)} done) · run the same command again'); return 0
            if r != 'ok': log(f'scene {p["n"]}: Blender {r}: this scene uses the fast paper backend')
            done_b = r == 'ok'
            if not stat.get('eta') and done_b:
                took = time.time() - ts; left = took * (len(papers) - len(videos) - 1)
                stat['eta'] = round(left / 60); jsave(status, stat)
                print(f'ESTIMATE: about {max(1, round((took * (len(papers) - len(videos))) / 60))} min for the {len(papers) - len(videos)} scenes left (first scene: {round(took)} s)')
        if time.time() > deadline - 20: print(f'RESUME: {len(videos)}/{len(papers)} scenes done · run the same command again'); return 0
        use_draft = draft or not os.path.exists(os.path.join(d, 'layers_' + q, 'layers.json')) or not jload(os.path.join(d, 'layers_' + q, 'layers.json')).get('done')
        scene_video(d, q, use_draft, vid, fps)
        stat[vid] = key; jsave(status, stat); videos[i] = vid
        log(f'scene {p["n"]}/{len(papers)} ready · {vid}')
    if time.time() > deadline - 60 and budget < 1e8: print(f'RESUME: all {len(papers)} scenes done, joining next · run the same command again'); return 0
    out = a.out
    J.join(st, videos, out, clip_audio_ok=False, sfx_events=events)
    i = probe(out); print(f'DONE: {out} · {i["dur"]:.2f} s · {W}x{H} · {fps} fps')
    return 0

def cmd_join(a):
    from p3d import story, join as J
    st = story.load(a.story)
    papers = [(i, p) for i, p in enumerate(st['parts']) if p['kind'] == 'paper']
    videos = {}; miss = []
    for i, p in papers:
        c = None
        for pat in (f'scene-{p["n"]:02d}.*', f'scene{p["n"]:02d}.*', f'scene-{p["n"]}.*', f'{p["n"]:02d}.*'):
            hits = sorted(glob.glob(os.path.join(a.clips, pat)))
            if hits: c = hits[0]; break
        if c: videos[i] = c
        else: miss.append(p['n'])
    if miss: log('no clip for PAPER scene(s): ' + ', '.join(map(str, miss)) + ' (they show plain paper)')
    mute = [int(x) for x in a.mute.split(',')] if a.mute else []
    sync = {}
    if a.sync:
        raw = json.load(open(a.sync, encoding='utf-8'))
        raw = raw.get('scenes', raw) if isinstance(raw, dict) else {}
        for k, v in raw.items():
            try: sync[int(str(k).strip().lstrip('sceneSCENE -'))] = [(float(x[0]), float(x[1])) for x in v]
            except Exception: log(f'sync: cannot read scene {k!r}')
    J.join(st, videos, a.out, clip_audio_ok=not getattr(a, 'silent', False), sfx_events=None, mute=[] if getattr(a, 'silent', False) else mute, sync=sync)
    i = probe(a.out); print(f'DONE: {a.out} · {i["dur"]:.2f} s')

def main():
    ap = argparse.ArgumentParser(description='Fandhaal Paper 3D engine'); sp = ap.add_subparsers(dest='cmd')
    d = sp.add_parser('doctor'); d.add_argument('--no-blender', action='store_true')
    i = sp.add_parser('init'); i.add_argument('source'); i.add_argument('srt'); i.add_argument('--plan'); i.add_argument('-o', '--out', default='story.json')
    i.add_argument('--format', choices=['16:9', '9:16']); i.add_argument('--face', action='store_true'); i.add_argument('--voice', action='store_true')
    i.add_argument('--person', type=float, default=10); i.add_argument('--anim', type=float); i.add_argument('--title'); i.add_argument('--no-snap', action='store_true')
    pz = sp.add_parser('pauses'); pz.add_argument('source'); pz.add_argument('--min', type=float, default=.18)
    wd = sp.add_parser('words'); wd.add_argument('source'); wd.add_argument('srt'); wd.add_argument('--from', type=float, default=0.0); wd.add_argument('--to', type=float); wd.add_argument('--json')
    sh = sp.add_parser('sheet'); sh.add_argument('clip'); sh.add_argument('--every', type=float, default=.25); sh.add_argument('-o', '--out', default='sheet.jpg')
    sp.add_parser('els')
    c = sp.add_parser('check'); c.add_argument('story')
    s = sp.add_parser('stills'); s.add_argument('story'); s.add_argument('-o', '--out', default='stills'); s.add_argument('--draft', action='store_true'); s.add_argument('--scenes'); s.add_argument('--at'); s.add_argument('--budget', type=float)
    r = sp.add_parser('render'); r.add_argument('story'); r.add_argument('-o', '--out', default='paper-3d.mp4'); r.add_argument('--budget', type=float); r.add_argument('--quality', choices=['best', 'good', 'draft']); r.add_argument('--draft', action='store_true')
    j = sp.add_parser('join'); j.add_argument('story'); j.add_argument('--clips', required=True); j.add_argument('-o', '--out', default='paper-3d.mp4'); j.add_argument('--mute'); j.add_argument('--silent', action='store_true', help='only the voice: no clip sound, no paper hits'); j.add_argument('--sync')
    a = ap.parse_args()
    f = {'doctor': doctor, 'pauses': cmd_pauses, 'words': cmd_words, 'sheet': cmd_sheet, 'init': cmd_init, 'els': cmd_els, 'check': cmd_check, 'stills': cmd_stills, 'render': cmd_render, 'join': cmd_join}.get(a.cmd)
    if not f: ap.print_help(); return 2
    return f(a) or 0

if __name__ == '__main__':
    sys.exit(main())
