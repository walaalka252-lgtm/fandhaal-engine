"""Command line: python3 run.py <command> …   (or: python3 -m sky <command> …)

  doctor                                    check ffmpeg, OpenCV (face model), fonts
  clean VIDEO SRT [-o clean.mp4] [--no-punch]  first: cuts fillers (eem, umm), repeated takes and long
                                            pauses → clean.mp4 + clean.srt (re-timed) + cuts.txt; edit those
  auto VIDEO SRT [-o plan.json] [--format 16:9|9:16]
                                            evaluates the video (SHORT or LONG, the pauses → pauses.txt), then a first
                                            storyboard: the parts on the pauses, one beat per phrase
  els                                       every element, what it is for and its fields
  check plan.json                           problems in a plan
  stills plan.json [--at 1.5,3.2] [-o stills]   still frames (the beats + --at) and stills/sheet.jpg
  render plan.json -o out.mp4 [--budget 240]    render (resumable: run again after RESUME)
"""
import argparse
import os
import sys
import time


def log(*a):
    print(*a, flush=True)


def main(argv=None):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap = argparse.ArgumentParser(prog='sky', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd')
    ap.add_argument('args', nargs='*')
    ap.add_argument('-o', '--out')
    ap.add_argument('--format', default=None)
    ap.add_argument('--at', default=None)
    ap.add_argument('--budget', type=float, default=None)
    ap.add_argument('--chunk', type=float, default=6.0)
    ap.add_argument('--no-punch', action='store_true')
    ap.add_argument('--punch', action='store_true')   # the 100/106% punch-in at the cuts: off by default since 15 Dec
    ap.add_argument('--seed', type=int, default=None)
    a = ap.parse_args(argv)
    if a.cmd == 'doctor':
        return doctor()
    from sky import show, media
    if a.cmd == 'els':
        log(show.catalog())
        return 0
    if a.cmd == 'clean':
        if len(a.args) < 2:
            ap.error('clean VIDEO SRT')
        from sky import clean as C, pace
        video, srt = a.args[0], a.args[1]
        cues = [(c[0], c[1], c[2]) for c in _cues(srt)]
        C.clean(video, cues, a.out or 'clean.mp4', punch=a.punch and not a.no_punch, log=log)
        return 0
    if a.cmd == 'auto':
        if len(a.args) < 2:
            ap.error('auto VIDEO SRT')
        video, srt = a.args[0], a.args[1]
        info = media.probe(video)
        fmt = a.format or ('9:16' if info['h'] > info['w'] else '16:9')
        show.auto(video, srt, a.out or 'plan.json', fmt, log=log, seed=a.seed)
        return 0
    if a.cmd == 'check':
        probs = show.check(a.args[0], log=log)
        return 1 if probs else 0
    if a.cmd == 'stills':
        at = [x for x in (a.at or '').split(',') if x.strip()]
        t0 = time.time()
        show.stills(a.args[0], a.out or 'stills', at, log=log)
        log('time %.0f s' % (time.time() - t0))
        return 0
    if a.cmd == 'render':
        t0 = time.time()
        ok = show.render(a.args[0], a.out or 'edit.mp4', budget=a.budget, part_s=a.chunk, log=log)
        log('time %.0f s' % (time.time() - t0))
        return 0 if ok else 3
    ap.error('unknown command ' + a.cmd)


def _cues(srt):
    """(start, end, text) of every SRT line, with the engine's own parser."""
    txt = open(srt, encoding='utf-8-sig', errors='replace').read()
    try:
        from sky.talk import parse_srt
        return [(c['start'], c['end'], c['text']) for c in parse_srt(txt)]
    except ImportError:
        from sky.subs import parse_srt
        return parse_srt(txt)


def doctor():
    from sky import media
    ok = True
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    log('Hal-abuur Sky Motion Reel engine', open(os.path.join(here, 'VERSION')).read().strip())
    log('python', sys.version.split()[0])
    log('ffmpeg:', 'ok' if media.have_ffmpeg() else 'MISSING (install ffmpeg)')
    ok &= media.have_ffmpeg()
    try:
        import cv2
        import numpy as np
        log('opencv', cv2.__version__)
        from sky.vision import FaceDetector
        FaceDetector().detect(np.zeros((512, 288, 3), np.uint8) + 128)
        log('face model: ok (OpenCV DNN TFLite)')
    except Exception as e:
        log('face model: NOT available (%s). Fix: pip install -U opencv-python-headless' % e)
        log('  without it the engine still renders; the framing keeps the centre of the frame')
    try:
        from PIL import Image  # noqa
        log('pillow ok')
    except Exception as e:
        log('pillow MISSING', e)
        ok = False
    fd = os.path.join(here, 'assets', 'fonts')
    need = ['PlusJakartaSans-SemiBold.ttf', 'PlusJakartaSans-Medium.ttf', 'InterDisplay-ExtraBold.otf', 'InstrumentSerif-Italic.ttf', 'Montserrat-SemiBold.ttf']
    miss = [f for f in need if not os.path.exists(os.path.join(fd, f))]
    log('fonts:', 'ok' if not miss else 'missing ' + ', '.join(miss))
    ok &= not miss
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
