"""Clean the footage before the edit, like a careful human editor:

  fillers     eem, umm, hmm … (a long steady sound with no word in it), found on the audio and guided by the SRT
  repeats     a sentence said twice (the earlier, failed take goes; the last take stays), and restart remarks
              such as "aan ku celiyo", "ii raali ahaw", "maya maya", "sorry"
  silences    a pause longer than 0.8 s inside the speech is shortened to about 0.45 s; at most 0.3 s before the
              first word and 0.6 s after the last

Every cut sits in a pause (never inside a word) and lands on the video's frame grid, so picture and voice stay in sync;
the voice gets 12 ms fades at each cut (no clicks). At a cut the picture alternates a small punch-in (100% / 106%,
never more often than every 2.5 s), so a jump looks intentional. When unsure, it keeps.

python3 run.py clean VIDEO SRT [-o clean.mp4] [--no-punch]  →  clean.mp4, clean.srt (re-timed), cuts.txt (what went)
"""
import difflib
import os
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from . import media, pace

LONG_GAP, KEEP_GAP, LEAD, TAIL = 0.8, 0.45, 0.3, 0.6
FILLER_GAP = 0.18            # the silence left where a filler was
MIN_KEEP = 0.3               # never a kept piece shorter than this (no flashes)
PUNCH, PUNCH_EVERY = 1.06, 2.5
FILLER = re.compile(r"^(e{2,}m*|e+m{1,}|e+h{1,}|u+m{1,}|u+h+m*|h+m{1,}|m{2,}|a{2,}h+|e{3,}|erm|uhm)$")
RESTART = ('aan ku celiyo', 'aan dib u celiyo', 'aan dib u bilaabo', 'aan mar kale bilaabo', 'ii raali ahaw', 'ii raalli ahaw',
           'raali iga ahaw', 'raalli iga ahaw', 'maya maya', 'sorry', 'let me start again', 'let me redo', 'start again')


def words(t):
    return [w for w in re.sub(r"[^\w']+", ' ', t.lower()).split() if w]


def is_filler(w):
    return bool(FILLER.match(w))


# ---------------------------------------------------------------- the sound, frame by frame
def frames(x):
    """Per 20 ms (40 ms windows): speech energy (dB, 200–3500 Hz), voiced or not, and how much the sound's colour
    changes (flux of 24 band energies, 200–4000 Hz; low = one steady sound, like "eeee")."""
    n, hop = int(pace.SR * 0.04), int(pace.SR * pace.HOP)
    m = max(0, (len(x) - n) // hop)
    win = np.hanning(n).astype(np.float32)
    f = np.fft.rfftfreq(n, 1.0 / pace.SR)
    band = (f >= 200) & (f <= 3500)
    edges = np.geomspace(200, 4000, 25)
    groups = [(f >= edges[i]) & (f < edges[i + 1]) for i in range(24)]
    e = np.empty(m, np.float32)
    B = np.empty((m, 24), np.float32)
    for i in range(0, m, 4000):
        k = min(m, i + 4000)
        idx = np.arange(i, k)[:, None] * hop + np.arange(n)[None, :]
        fr = x[idx].astype(np.float32) / 32768.0
        sp = np.abs(np.fft.rfft(fr * win, axis=1)) ** 2
        e[i:k] = 10 * np.log10(sp[:, band].sum(axis=1) + 1e-10)
        for g, sel in enumerate(groups):
            B[i:k, g] = 10 * np.log10(sp[:, sel].sum(axis=1) + 1e-8)
    L = B - B.mean(axis=1, keepdims=True)
    flux = np.r_[0.0, np.abs(np.diff(L, axis=0)).mean(axis=1)].astype(np.float32) if m else np.zeros(0, np.float32)
    if not m:
        return e, np.zeros(0, bool), flux
    lo, hi = np.percentile(e, 10), np.percentile(e, 95)
    voiced = e > lo + 0.3 * (hi - lo) if hi - lo >= 8.0 else np.zeros(m, bool)
    return e, voiced, flux


def runs(voiced, gap=3):
    """Voiced stretches [(i0, i1)] in frames, split where the voice stops for `gap` frames or more."""
    out, i, m = [], 0, len(voiced)
    while i < m:
        if not voiced[i]:
            i += 1
            continue
        j, quiet = i, 0
        while j < m and quiet < gap:
            quiet = quiet + 1 if not voiced[j] else 0
            j += 1
        out.append((i, j - quiet))
        i = j
    return out


# ---------------------------------------------------------------- what to cut
def find_cuts(video, cues, dur, cache_dir=None):
    """[(a, b, why, text)] in seconds of the original footage, sorted, not overlapping."""
    x = pace._audio(video)
    pauses = pace.find_pauses(video, cues, dur, cache_dir)
    cuts, notes = [], []
    if x is None:
        return [], ['no audio: nothing cut']
    e, voiced, flux = frames(x)
    R = runs(voiced)
    if not R:
        return [], ['no clear speech: nothing cut']
    H = pace.HOP
    on0, off1 = R[0][0] * H, R[-1][1] * H
    # silences
    if on0 > LEAD + 0.1:
        cuts.append((0.0, on0 - LEAD, 'silence', 'before the first word'))
    if dur - off1 > TAIL + 0.1:
        cuts.append((off1 + TAIL, dur, 'silence', 'after the last word'))
    for (p0, p1, _) in pauses:
        if p0 > on0 + 0.05 and p1 < off1 - 0.05 and p1 - p0 > LONG_GAP:
            cuts.append((p0 + KEEP_GAP / 2, p1 - KEEP_GAP / 2, 'silence', '%.1f s pause' % (p1 - p0)))
    # fillers: a voiced stretch with one steady colour and a flat loudness (a word has syllables: it changes)
    long_runs = [(i0, i1) for (i0, i1) in R if (i1 - i0) * H >= 0.28]
    ref = float(np.median([np.median(flux[i0 + 2:i1 - 2]) for (i0, i1) in long_runs])) if long_runs else 0.0
    cand = []
    for k, (i0, i1) in enumerate(R):
        d = (i1 - i0) * H
        if not (0.28 <= d <= 1.6) or ref <= 0:
            continue
        core = slice(i0 + 2, i1 - 2) if i1 - i0 > 6 else slice(i0, i1)
        steady = float(np.median(flux[core])) / ref
        spread = float(np.percentile(e[core], 90) - np.percentile(e[core], 10))
        g0 = (i0 - R[k - 1][1]) * H if k else i0 * H
        g1 = (R[k + 1][0] - i1) * H if k + 1 < len(R) else dur - i1 * H
        cand.append({'a': i0 * H, 'b': i1 * H, 'd': d, 'steady': steady, 'spread': spread, 'g0': g0, 'g1': g1, 'k': k})
    taken = set()
    for (ca, cb, txt) in cues:
        nf = sum(1 for w in words(txt) if is_filler(w))
        if not nf:
            continue
        near = sorted((c for c in cand if c['a'] < cb + 0.6 and c['b'] > ca - 0.6 and c['k'] not in taken
                       and c['steady'] < 0.8 and c['spread'] < 4.5), key=lambda c: c['steady'] + c['spread'] / 10)
        for c in near[:nf]:
            taken.add(c['k'])
    for c in cand:                                # with no word for it in the SRT: only a clear, isolated, long steady sound
        if c['k'] not in taken and c['d'] >= 0.45 and c['steady'] < 0.68 and c['spread'] < 3.0 and c['g0'] >= 0.15 and c['g1'] >= 0.15:
            taken.add(c['k'])
    for c in cand:
        if c['k'] not in taken:
            continue
        left = min(c['g0'], 0.6) - FILLER_GAP / 2 if c['g0'] > FILLER_GAP else 0.0
        right = min(c['g1'], 0.6) - FILLER_GAP / 2 if c['g1'] > FILLER_GAP else 0.0
        cuts.append((c['a'] - max(0.01, left), c['b'] + max(0.01, right), 'filler', '%.2f s steady sound' % c['d']))
    # repeats and restart remarks
    starts = [p[1] for p in pauses]

    def onset(t):
        c = [s for s in starts if abs(s - t) <= 1.2]
        return min(c, key=lambda s: abs(s - t)) if c else None

    W = [words(c[2]) for c in cues]
    drop = set()
    for i in range(len(cues) - 1):
        A = [w for w in W[i] if not is_filler(w)]
        rest = ' '.join(W[i])
        if len(A) <= 8 and any(r in rest for r in RESTART):
            drop.add(i)
            if i > 0 and i + 1 < len(cues) and similar(W[i - 1], W[i + 1]):
                drop.add(i - 1)
            continue
        j = i + 1
        if j in drop:
            j += 1
        if j < len(cues) and similar(A, [w for w in W[j] if not is_filler(w)]):
            drop.add(i)
    for i in sorted(drop):
        j = i + 1
        while j in drop:
            j += 1
        a = onset(cues[i][0])
        b = onset(cues[j][0]) if j < len(cues) else None
        if a is not None and b is not None and b > a + 0.2:
            cuts.append((a, b, 'repeat', cues[i][2]))
        else:
            notes.append('possible repeat at %.1f s not cut (no clear pause): "%s"' % (cues[i][0], cues[i][2]))
    return merge(cuts, dur), notes


def similar(A, B):
    """A is a failed take of B: B starts with most of A, or the two are nearly the same sentence."""
    if len(A) < 3 or not B:
        return False
    m = 0
    for x, y in zip(A, B):
        if x != y:
            break
        m += 1
    if m >= max(3, int(0.6 * len(A) + 0.5)):
        return True
    return len(B) >= 0.6 * len(A) and difflib.SequenceMatcher(None, A, B).ratio() >= 0.75


def merge(cuts, dur):
    cuts = sorted((max(0.0, a), min(dur, b), w, t) for (a, b, w, t) in cuts if b - a >= 0.12)
    out = []
    for c in cuts:
        if out and c[0] <= out[-1][1] + 0.05:
            p = out[-1]
            out[-1] = (p[0], max(p[1], c[1]), p[2] if p[2] == c[2] else p[2] + '+' + c[2], p[3] if p[2] == 'repeat' else c[3])
        else:
            out.append(c)
    keep, prev = [], 0.0                          # never leave a kept piece shorter than MIN_KEEP between two cuts
    for c in out:
        if keep and c[0] - prev < MIN_KEEP:
            p = keep[-1]
            keep[-1] = (p[0], c[1], p[2], p[3])
        else:
            keep.append(c)
        prev = keep[-1][1]
    return keep


# ---------------------------------------------------------------- the cleaned file
def keeps(cuts, dur, fps):
    grid = lambda t: round(round(t * fps) / fps, 6)
    out, t = [], 0.0
    for (a, b, _, _) in cuts:
        if grid(a) - grid(t) >= 1.0 / fps:
            out.append((grid(t), grid(a)))
        t = b
    if grid(dur) - grid(t) >= 1.0 / fps:
        out.append((grid(t), grid(dur)))
    return out


def remap(t, K):
    """A time of the original footage → the cleaned footage; a time inside a cut lands on the cut."""
    acc = 0.0
    for (a, b) in K:
        if t < a:
            return acc
        if t <= b:
            return acc + (t - a)
        acc += b - a
    return acc


def write_srt(cues, K, path):
    def tc(x):
        ms = int(round(max(0.0, x) * 1000))
        return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
    out = []
    for (a, b, txt) in cues:
        ws = [w for w in txt.split() if not is_filler(w.strip('.,!?;:"\'()…').lower())]
        a2, b2 = remap(a, K), remap(b, K)
        if not ws or b2 - a2 < 0.15:            # a filler line, or a line that was cut (a failed take)
            continue
        out.append((a2, max(b2, a2 + 0.3), ' '.join(ws)))
    with open(path, 'w', encoding='utf-8') as f:
        for i, (a, b, txt) in enumerate(out):
            f.write('%d\n%s --> %s\n%s\n\n' % (i + 1, tc(a), tc(b), txt))
    return len(out)


def color_args(video, info):
    """Keep the footage's colour signalling (and 10 bit for HDR / 10-bit phone video), so the edit reads it as before."""
    r = subprocess.run([media.FFPROBE, '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=color_primaries,color_transfer,color_space', '-of', 'default=nw=1', video],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    tags = dict(l.split('=', 1) for l in r.stdout.splitlines() if '=' in l)
    args = []
    for k, opt in (('color_primaries', '-color_primaries'), ('color_transfer', '-color_trc'), ('color_space', '-colorspace')):
        if tags.get(k) and tags[k] != 'unknown':
            args += [opt, tags[k]]
    deep = '10' in str(info.get('pix_fmt') or '') or info.get('hdr')
    return args + ['-pix_fmt', 'yuv420p10le' if deep else 'yuv420p']


def render(video, K, out, info, punch=False, log=print):
    fps = info.get('fps') or 30.0
    W, H = info['w'], info['h']
    work = tempfile.mkdtemp(prefix='fclean-')
    col = color_args(video, info)
    zoom, last = [], -9.0
    t_out = 0.0
    for i, (a, b) in enumerate(K):
        z = zoom[-1] if zoom else 1.0
        if i and punch and t_out - last >= PUNCH_EVERY:
            z = PUNCH if z == 1.0 else 1.0
            last = t_out
        zoom.append(z)
        t_out += b - a

    def seg(i):
        a, b = K[i]
        d = b - a
        vf = ['scale=%d:%d:flags=lanczos,crop=%d:%d' % (int(W * zoom[i] / 2) * 2, int(H * zoom[i] / 2) * 2, W, H)] if zoom[i] != 1.0 else []
        vf.append('fps=%g' % fps)
        fo = max(0.0, d - 0.012)
        af = 'afade=t=in:d=0.012,afade=t=out:st=%.4f:d=0.012' % fo
        p = os.path.join(work, 's%05d.mkv' % i)
        cmd = [media.FFMPEG, '-v', 'error', '-y', '-ss', '%.6f' % a, '-i', video, '-t', '%.6f' % d, '-map', '0:v:0', '-map', '0:a:0?',
               '-vf', ','.join(vf), '-af', af, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16'] + col + [
               '-frames:v', str(max(1, int(round(d * fps)))), '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', p]
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if r.returncode != 0:
            raise RuntimeError('segment %d failed: %s' % (i, r.stderr.decode(errors='replace')[:300]))
        return p
    with ThreadPoolExecutor(max_workers=max(1, min(4, os.cpu_count() or 2))) as ex:
        paths = list(ex.map(seg, range(len(K))))
    lst = os.path.join(work, 'list.txt')
    with open(lst, 'w') as f:
        for p in paths:
            f.write("file '%s'\n" % p)
    cmd = [media.FFMPEG, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
           '-movflags', '+faststart', out]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    shutil.rmtree(work, ignore_errors=True)
    if r.returncode != 0:
        raise RuntimeError('joining the pieces failed: ' + r.stderr.decode(errors='replace')[:300])
    return sum(1 for i in range(1, len(zoom)) if zoom[i] != zoom[i - 1])


def clean(video, cues, out, punch=False, log=print):
    info = media.probe(video)
    dur = float(info['dur'])
    base = os.path.dirname(os.path.abspath(out)) or '.'
    cuts, notes = find_cuts(video, cues, dur, base)
    stem = os.path.splitext(out)[0]
    rep = [('# What was cut from %s (%s → see below). Times are of the original footage.' % (os.path.basename(video), pace.mmss(dur)))]
    for (a, b, why, txt) in cuts:
        rep.append('%8.2f %8.2f  %-15s %s' % (a, b, why, txt))
    rep += ['# ' + n for n in notes]
    if not cuts:
        shutil.copyfile(video, out)
        write_srt(cues, [(0.0, dur)], stem + '.srt')
        with open(os.path.join(base, 'cuts.txt'), 'w') as f:
            f.write('\n'.join(rep + ['# nothing to cut: the footage is used as it is']) + '\n')
        log('clean: nothing to cut; %s is the footage as it is, %s.srt its SRT' % (out, stem))
        return out
    fps = info.get('fps') or 30.0
    K = keeps(cuts, dur, fps)
    flips = render(video, K, out, info, punch=punch, log=log)
    n = write_srt(cues, K, stem + '.srt')
    new = sum(b - a for (a, b) in K)
    kinds = {}
    for c in cuts:
        for w in c[2].split('+'):
            kinds[w] = kinds.get(w, 0) + 1
    words_ = {'silence': 'long pauses', 'filler': 'fillers (eem, umm …)', 'repeat': 'repeated takes / restarts'}
    summary = 'removed %.1f s (%s → %s): %s; %d punch-ins' % (dur - new, pace.mmss(dur), pace.mmss(new),
                                                            ', '.join('%d %s' % (v, words_.get(k, k)) for k, v in sorted(kinds.items())), flips)
    with open(os.path.join(base, 'cuts.txt'), 'w') as f:
        f.write('\n'.join(rep + ['# ' + summary]) + '\n')
    log('clean: ' + summary)
    log('wrote %s and %s.srt (%d lines, re-timed); cuts.txt lists every cut. Use these two files for the edit.' % (out, stem, n))
    return out
