"""Evaluate the footage first: a short video (2:00 or less) or a long one, and where the speaker pauses.

  short (TikTok, Reels, Shorts): me full frame 4–6 s between two parts (and at the opening)
  long  (over 2:00, YouTube):    me full frame 10–30 s, so a long video does not get graphics every few seconds

In both, every part starts and ends in a pause of the speech (after a sentence or a phrase), never while a sentence
is still being said: the pause wins over the exact seconds. The video opens with the hook: a graphics part of about
2–3.5 s from frame 0 to the first pause (the main idea of the video in the template's strongest picture); the speaker's
first full-frame stretch comes right after it. The pauses come from the audio (voice activity: the
voice energy in 200–3500 Hz falls to the noise floor for 0.25 s or longer), checked against the gaps of the SRT.
Used by `auto` (the draft), `check` (the rules) and the renderer (the moves start in the pauses).
"""
import hashlib
import json
import os
import subprocess

import numpy as np

from . import media

LONG_AFTER = 120.0                                  # seconds: longer than 2:00 is a long video
SPEAKER = {'short': (4.0, 6.0), 'long': (10.0, 30.0)}
SLACK = {'short': (0.5, 1.5), 'long': (1.0, 5.0)}   # what check lets the pause bend the range by (below, above)
MIN_PAUSE = 0.25
SR, HOP = 16000, 0.02
HOOK = (1.5, 3.5)                                   # the hook ends in the first pause in this range …
HOOK_MAX = 4.5                                      # … and never runs longer than this
STOP = set('waa iyo oo ah ka ku u la in inuu inay inaad ayaa baa waxa waxaa waxay wuxuu waxaan waxaad ee kale haddii '
           'hadda marka markaad markii sida sidaas kaas taas tan kan wax qof aad uu ay aan ma mid laakiin sidoo kadib '
           'kuwa kuwaas halkan halkaas maxaa sababta dhab runtii aniga adiga isaga iyada annaga idinka iyaga '
           'the and a to of in is it that for on you i we they this with be are was have not but so if at as'.split())


def kind(dur):
    return 'long' if dur > LONG_AFTER else 'short'


def speaker_range(dur):
    return SPEAKER[kind(dur)]


def mmss(t):
    t = int(round(max(0.0, t)))
    return '%d:%02d' % (t // 60, t % 60)


def main_word(cues):
    """The word the video is about (the content word said most often): the hook's placeholder title."""
    n = {}
    for (a, b, txt) in cues:
        for w in txt.split():
            w = w.strip('.,!?;:"\'()…').lower()
            if len(w) >= 4 and w not in STOP and not w.isdigit():
                n[w] = n.get(w, 0) + 1
    return max(n, key=lambda w: (n[w], len(w))).upper() if n else 'HADAFKA'


def hook_end(pauses, cues):
    """Where the hook ends: the first pause after about 1.5–3.5 s (a sentence end first), else the end of my first line."""
    stops = [(p[0], p[2]) for p in pauses if p[0] > 0.3]
    t = _pick(stops, HOOK[0], HOOK[1], 2.6, (0.5, 1.0)) if stops else None
    if t is None and cues and cues[0][1] <= HOOK_MAX:
        t = cues[0][1]
    return round(t, 2) if t else None


def describe(dur, n_pauses=None):
    k = kind(dur)
    lo, hi = SPEAKER[k]
    s = '%s video with my face (%s, %s 2:00): a 2–3.5 s hook, then me full frame %g–%g s after it and between two parts; ' \
        'every part starts and ends in a pause of my speech' % (k.upper(), mmss(dur), 'over' if k == 'long' else 'not over', lo, hi)
    if n_pauses is not None:
        s += ' (%d pauses found)' % n_pauses
    return s


# ---------------------------------------------------------------- pauses
def _audio(video):
    cmd = [media.FFMPEG, '-v', 'error', '-i', video, '-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-']
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0 or not r.stdout:
        return None
    return np.frombuffer(r.stdout, np.int16)


def _voiced(x):
    """Per 20 ms frame: True where someone speaks. Energy in 200–3500 Hz against the clip's own floor and level."""
    n = int(SR * HOP)
    m = len(x) // n
    if m < 10:
        return None
    win = np.hanning(n).astype(np.float32)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    band = (f >= 200) & (f <= 3500)
    e = np.empty(m, np.float32)
    for i in range(0, m, 8000):                      # in blocks: a 30-minute video stays light on memory
        fr = x[i * n:min(m, i + 8000) * n].astype(np.float32).reshape(-1, n) / 32768.0
        sp = np.abs(np.fft.rfft(fr * win, axis=1)) ** 2
        e[i:i + len(fr)] = 10 * np.log10(sp[:, band].sum(axis=1) + 1e-10)
    if m >= 3:                                        # a 3-frame median: one loud click is not speech
        e = np.median(np.stack([e, np.roll(e, 1), np.roll(e, -1)]), axis=0)
    lo, hi = np.percentile(e, 10), np.percentile(e, 95)
    if hi - lo < 8.0:                                 # no clear speech against the floor (music, noise): no audio pauses
        return None
    return e > lo + 0.3 * (hi - lo)


def _runs(voiced, dur):
    out = []
    m = len(voiced)
    i = 0
    while i < m:
        if voiced[i]:
            i += 1
            continue
        j = i
        while j < m and not voiced[j]:
            j += 1
        a, b = i * HOP, min(dur, j * HOP)
        if b - a >= MIN_PAUSE:
            out.append([round(a, 2), round(b, 2)])
        i = j
    return out


def _cue_gaps(cues, dur):
    out = []
    if cues and cues[0][0] >= MIN_PAUSE:
        out.append([0.0, round(cues[0][0], 2)])
    for c, d in zip(cues, cues[1:]):
        if d[0] - c[1] >= 0.12:
            out.append([round(c[1], 2), round(d[0], 2)])
    if cues and dur - cues[-1][1] >= MIN_PAUSE:
        out.append([round(cues[-1][1], 2), round(dur, 2)])
    return out


def _strong(p, cues):
    """A sentence end: a long pause, the end of an SRT line, or a line that ends with . ? ! …"""
    if p[1] - p[0] >= 0.6:
        return 1
    for (a, b, txt) in cues:
        if p[0] - 0.45 <= b <= p[1] + 0.2:
            return 1
    return 0


def find_pauses(video, cues, dur, cache_dir=None):
    """[[start, end, strong], …]: where I stop speaking (start) and start again (end). Cached next to the plan."""
    key = None
    if cache_dir:
        try:
            st = os.stat(video)
            key = hashlib.sha1(('%s|%d|%d|%d' % (os.path.abspath(video), st.st_size, int(st.st_mtime), len(cues))).encode()).hexdigest()[:12]
            cf = os.path.join(cache_dir, '.pauses-%s.json' % key)
            if os.path.exists(cf):
                with open(cf) as f:
                    return json.load(f)
        except Exception:
            key = None
    ps, src = None, 'srt'
    try:
        x = _audio(video)
        v = _voiced(x) if x is not None else None
        if v is not None:
            ps, src = _runs(v, dur), 'audio'
    except Exception:
        ps = None
    if ps is None:
        ps = _cue_gaps(cues, dur)
    ps = [p + [_strong(p, cues)] for p in ps]
    if key:
        try:
            with open(os.path.join(cache_dir, '.pauses-%s.json' % key), 'w') as f:
                json.dump(ps, f)
        except Exception:
            pass
    return ps


def write_txt(path, pauses, dur):
    lines = ['# Pauses in my speech (%s, %s video). A part starts at the END of a pause (where I speak again)' % (mmss(dur), kind(dur)),
             '# and ends at the START of a pause (where I stop). * = the end of a sentence (prefer these).',
             '# start    end      length']
    for a, b, s in pauses:
        lines.append('%8.2f %8.2f %6.2f %s' % (a, b, b - a, '*' if s else ''))
    with open(path, 'w') as f:
        f.write('\n'.join(lines) + '\n')


def before(pauses, t, early=0.45, late=0.25):
    """The pause that ends where a part starts at t (t is the first word after it, or inside it)."""
    best = None
    for p in pauses:
        if p[0] - 0.05 <= t <= p[1] + late or abs(p[1] - t) <= early:
            if best is None or abs(p[1] - t) < abs(best[1] - t):
                best = p
    return best


def after(pauses, t, early=0.25, late=0.45):
    """The pause that starts where a part ends at t (t is the last word before it, or inside it)."""
    best = None
    for p in pauses:
        if p[0] - early <= t <= p[1] + 0.05 or abs(p[0] - t) <= late:
            if best is None or abs(p[0] - t) < abs(best[0] - t):
                best = p
    return best


def speaking_at(pauses, t, edge):
    """True if t falls while I speak (not in a pause and not at its edge) — for a part start (edge 'a') or end ('b')."""
    if not pauses:
        return False
    if edge == 'a':
        return not any(p[0] - 0.05 <= t <= p[1] + 0.3 for p in pauses)
    return not any(p[0] - 0.3 <= t <= p[1] + 0.05 for p in pauses)


# ---------------------------------------------------------------- draft
def _pick(cands, lo, hi, target, slack):
    """A pause time inside [lo, hi] (a sentence end first, closest to target); else the nearest one just outside."""
    inside = [c for c in cands if lo <= c[0] <= hi]
    if inside:
        return min(inside, key=lambda c: (-c[1], abs(c[0] - target)))[0]
    near = [c for c in cands if lo - slack[0] <= c[0] <= hi + slack[1]]
    if near:
        return min(near, key=lambda c: min(abs(c[0] - lo), abs(c[0] - hi)) - 0.3 * c[1])[0]
    return None


def draft_parts(dur, pauses, cues, part=(4.5, 10.0), hook=True):
    """The graphics parts [(a, b)] of a draft: the hook from 0 s to the first pause, then me full frame for the speaker
    range after it and between two parts, each part from the end of a pause (a: I speak again) to the start of a later
    pause (b: I stop). The first part returned is the hook (it starts at 0)."""
    k = kind(dur)
    lo, hi = SPEAKER[k]
    slack = (SLACK[k][0], max(SLACK[k][1], 3.0))
    if not cues:
        return []
    speech_end = cues[-1][1]
    starts = [(p[1], p[2]) for p in pauses if p[1] < speech_end - 1.0]       # a part may start where I speak again
    stops = [(p[0], p[2]) for p in pauses]                                   # and end where I stop
    if not starts:                                                           # no pauses at all: the SRT lines
        starts = [(c[0], 1) for c in cues]
        stops = [(c[1], 1) for c in cues]
    parts, t = [], 0.0
    h = hook_end(pauses, cues) if hook else None
    if h:
        parts.append((0.0, h))
        t = h
    while True:
        a = _pick([s for s in starts if s[0] > t + 0.5], t + lo, t + hi, t + (lo + hi) / 2, slack)
        if a is None or a > speech_end - part[0] * 0.8:
            break
        b = _pick([s for s in stops if s[0] > a + 1.5], a + part[0], a + part[1], a + (part[0] + part[1]) / 2, (1.5, 2.5))
        if b is None:
            b = min(speech_end, a + part[1])
        parts.append((round(a, 2), round(b, 2)))
        t = b
    return parts


def phrases(cues, a, b, max_len=6.0, min_len=1.6):
    """The SRT lines inside one part, cut into phrases of 1.6–6 s (one beat each); the first starts at a, the last ends at b."""
    out = []
    for (s, e, txt) in cues:
        if e <= a + 0.15 or s >= b - 0.15:
            continue
        s, e = max(s, a), min(e, b)
        words = txt.split()
        n = max(1, int(round((e - s) / 4.5)))
        per = max(1, -(-len(words) // n))
        for k in range(0, len(words), per):
            s1 = s + (e - s) * k / max(1, len(words))
            e1 = s + (e - s) * min(len(words), k + per) / max(1, len(words))
            out.append([round(s1, 2), round(e1, 2), ' '.join(words[k:k + per])])
    merged = []
    for p in out:
        if merged and (p[1] - merged[-1][0] <= max_len and (merged[-1][1] - merged[-1][0] < min_len or p[1] - p[0] < min_len)):
            merged[-1][1] = p[1]
            merged[-1][2] += ' ' + p[2]
        else:
            merged.append(p)
    if merged:
        merged[0][0] = round(a, 2)
        merged[-1][1] = round(b, 2)
        if len(merged) > 1 and merged[-1][1] - merged[-1][0] < min_len:          # a short tail joins the beat before it
            merged[-2][1] = merged[-1][1]
            merged[-2][2] += ' ' + merged[-1][2]
            merged.pop()
    return merged


# ---------------------------------------------------------------- check
def check(dur, parts, pauses, cues=None, hook=True):
    """Problems with the rhythm: no hook or a long one, me full frame outside the range, a part that starts or ends
    while I speak. parts: [(a, b)] = the first beat's `at` and the last beat's `end` of every part, in order; a part
    that starts at 0 s is the hook."""
    k = kind(dur)
    lo, hi = SPEAKER[k]
    s0, s1 = SLACK[k]
    probs = []
    starts = [p[1] for p in pauses]
    stops = [p[0] for p in pauses]

    def offer(xs, x0, x1):
        c = [x for x in xs if x0 <= x <= x1]
        return ', '.join('%.2f' % x for x in c[:4]) if c else None

    speech_end = cues[-1][1] if cues else dur
    prev_b = 0.0
    hooked = bool(parts) and parts[0][0] < 0.4
    if hooked:
        a, b = parts[0]
        if b - a > HOOK_MAX:
            o = offer(stops, HOOK[0], HOOK[1])
            probs.append('the hook lasts %.1f s: keep it about 2–3.5 s, from 0 s to the first pause%s' % (b - a, ' (' + o + ' s)' if o else ''))
        if pauses and b < speech_end - 0.3 and speaking_at(pauses, b, 'b'):
            o = offer(stops, b - 2.0, b + 2.0)
            probs.append('the hook ends at %.1f s while I am speaking: end it where I stop%s' % (b, ' (' + o + ' s)' if o else ''))
        prev_b = b
    elif hook and speech_end > HOOK_MAX + 2:
        o = offer(stops, HOOK[0], HOOK[1])
        probs.append('no hook: open the video with a 2–3.5 s graphics part from 0 s to the first pause%s: the main idea of the '
                     'video in the template\'s strongest picture, so the first seconds catch the eye' % (' (' + o + ' s)' if o else ''))
    for i, (a, b) in enumerate(parts):
        if hooked and i == 0:
            continue
        gap = a - prev_b
        first = i == (1 if hooked else 0)
        where = ('the start (after the hook)' if hooked else 'the opening') if first else 'between the parts at %.1f s and %.1f s' % (parts[i - 1][0], a)
        if gap < lo - s0 or gap > hi + s1:
            o = offer(starts, prev_b + lo, prev_b + hi)
            probs.append('me full frame %.1f s at %s: in this %s video leave %g–%g s (start the part at the end of a pause%s)'
                         % (gap, where, k.upper(), lo, hi, ': ' + o + ' s' if o else ''))
        if pauses and speaking_at(pauses, a, 'a'):
            o = offer(starts, a - 3.0, a + 3.0)
            probs.append('the part at %.1f s starts while I am speaking: start it where I speak again after a pause%s'
                         % (a, ' (' + o + ' s)' if o else ''))
        if pauses and b < speech_end - 0.3 and speaking_at(pauses, b, 'b'):
            o = offer(stops, b - 3.0, b + 3.0)
            probs.append('the part at %.1f s ends at %.1f s while I am speaking: end it where I stop, at the start of a pause%s'
                         % (a, b, ' (' + o + ' s)' if o else ''))
        prev_b = b
    tail = speech_end - prev_b
    if parts and tail > hi + s1 + 2.0:
        o = offer(starts, prev_b + lo, prev_b + hi)
        probs.append('me full frame %.1f s after the last part (from %.1f s): in this %s video bring a part in after %g–%g s%s'
                     % (tail, prev_b, k.upper(), lo, hi, ' (pauses: ' + o + ' s)' if o else ''))
    if len(parts) - (1 if hooked else 0) <= 0 and speech_end > hi + s1:
        probs.append('no graphics part after the hook: in this %s video a part comes after %g–%g s of me full frame' % (k.upper(), lo, hi))
    return probs
