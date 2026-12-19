"""story.json: making it (init), the element catalog (els), checking it (check) and resolving times."""
import os, re, math, json
from .common import *

SETS = {
    'desk': 'aged newspaper sheets on a desk, a back wall of pinned newspaper pages (the default)',
    'wall': 'a wall of newspaper pages and torn posters, seen close (things pinned on it)',
    'map': 'a vintage paper world map on the ground (set "map": {"region": …}), newspaper wall behind',
    'blueprint': 'dark blue blueprint paper with a white grid (technology, plans, buildings, money machines)',
    'red': 'a burnt-red poster wall with halftone print, newspaper on the ground (danger, war, crisis, power)',
    'kraft': 'brown kraft paper and cardboard (work, trade, factories, everyday life)',
    'sea': 'layered blue-gray paper waves on the ground, a paper sky wall (ships, sea, travel)',
    'night': 'black paper night sky with cut-out stars and a paper moon, dark paper sea (night, danger, death)',
}
MOODS = {'warm': 'warm sepia key light (default)', 'cool': 'pale blue-gray light', 'night': 'dark blue night, moonlight',
         'dim': 'darker, ominous', 'red': 'warm light with a burnt-red glow'}
VIEWS = {'front': 'eye level a little above the desk (default)', 'low': 'low, close to the paper (heroic)',
         'high': 'high, looking down 40° (maps, documents on the desk)', 'top': 'almost straight down (maps, plans)'}
CAMS = {
    'static': 'a slow drift (almost still)', 'push-in': 'slow dolly toward the subject', 'pull-back': 'starts close, slowly pulls back',
    'truck-left': 'slides sideways to the left (strong parallax through the foreground)', 'truck-right': 'slides sideways to the right',
    'crane-up': 'rises', 'crane-down': 'lowers', 'tilt-up': 'tilts up', 'tilt-down': 'tilts down',
    'orbit-left': 'a slight orbit to the left around the subject', 'orbit-right': 'a slight orbit to the right',
    'whip-left': 'a fast whip-pan to the left (motion blur)', 'whip-right': 'a fast whip-pan to the right',
}
ANIMS = {
    'rise': 'hinges up from lying flat to standing (paper pop-up)', 'rise-digits': 'each character rises one after another (numbers)',
    'pop': 'pops 90 → 105 → 100 %', 'stamp': 'stamps down from above with a slap', 'slam': 'slams down hard (headlines)',
    'slide-left': 'slides in from the left', 'slide-right': 'slides in from the right', 'slide-up': 'slides up from below', 'slide-down': 'slides down from above',
    'drop': 'drops from above and settles', 'unfold': 'unfolds from a folded strip', 'grow': 'grows (bars, arrows)', 'draw': 'drawn on in burnt-red marker (circle, line, route)',
    'fade': 'fades in', 'none': 'there from the start',
}
OUTS = {'lift': 'lifts away upward', 'fade': 'fades out', 'fall': 'falls flat', 'slide-left': 'slides out left', 'slide-right': 'slides out right'}

# the elements: fields (with defaults) and an example
ELS = {
    'number': {'for': 'a year, a number, an amount, a short key word as big cardboard letters (≤ 10 characters)',
               'fields': {'text': '"1912"', 'color': 'cream | red | charcoal | newsprint (default cream)', 'font': 'anton | bebas | serif (default anton)', 'h': 'height, share of the frame height (default .32)', 'on': 'stand (default) | ground | wall'},
               'anim': 'rise-digits', 'ex': {'el': 'number', 'text': '1912', 'at': '@1912', 'pos': [0, -.55], 'anim': 'rise-digits'}},
    'label': {'for': 'a name, place or key words on a paper label (1–4 words)',
              'fields': {'text': '"MASABUMI HOSONO"', 'style': 'cream | red | black | newsprint (default cream)', 'font': 'oswald | serif | type (default oswald)', 'h': 'default .12', 'on': 'air (default) | wall | ground | stand', 'rot': 'tilt in degrees (default ±2)'},
              'anim': 'stamp', 'ex': {'el': 'label', 'text': 'MASABUMI HOSONO', 'at': '@Hosono', 'pos': [-.35, .25], 'anim': 'stamp'}},
    'tag': {'for': 'a small torn-paper tag under a label or beside a person (1–3 words)',
            'fields': {'text': '"JABAANIIS"', 'style': 'cream | red | black (default cream)', 'h': 'default .085', 'on': 'air (default) | wall | ground'},
            'anim': 'slide-left', 'ex': {'el': 'tag', 'text': 'JABAANIIS', 'at': '+0.6', 'pos': [-.35, .12]}},
    'headline': {'for': 'a bold headline that slams onto the lower part of the frame (1–4 words)',
                 'fields': {'text': '"TITANIC"', 'style': 'newsprint (default) | cream | red | black', 'font': 'serif (default) | anton', 'w': 'width, share of the frame width (default .52)', 'on': 'air (default, a placard in front) | wall | ground (lying on the desk)'},
                 'anim': 'slam', 'ex': {'el': 'headline', 'text': 'TITANIC', 'at': '@Titanic', 'pos': [0, -.62], 'anim': 'slam'}},
    'stamp': {'for': 'a rubber-stamp imprint in red ink (a verdict, a date, CONFIDENTIAL-style words, 1–2 words)',
              'fields': {'text': '"LA DIIDAY"', 'on': 'ground (default) | wall', 'w': 'default .22', 'rot': 'default -8'},
              'anim': 'stamp', 'ex': {'el': 'stamp', 'text': 'LA DIIDAY', 'at': '@diiday', 'pos': [.4, -.5]}},
    'figure': {'for': 'a person: an archival-style cutout (never a real face)',
               'fields': {'kind': 'man | woman | elder | child | worker | soldier | crowd (default man)', 'img': 'a photo of the person I gave you (optional: printed as a halftone archival cutout)', 'name': 'id to point at it', 'h': 'default .5', 'on': 'stand (default)', 'face': 'left | right (which way the silhouette looks)'},
               'anim': 'rise', 'ex': {'el': 'figure', 'id': 'hosono', 'kind': 'man', 'at': '@Masabumi', 'pos': [-.35, -.6], 'h': .55, 'anim': 'rise'}},
    'cutout': {'for': 'any object as a printed paper cutout: draw it yourself as a clean SVG silhouette with a few inner details (ship, building, gramophone, plane, car, oven, lifeboat…), or a picture I gave you',
               'fields': {'svg': '"<svg viewBox=…>…</svg>" (fill shapes; 2–4 colours of the palette)', 'img': 'path of a picture (optional)', 'tone': 'newsprint (default) | sepia | cream | red | charcoal | color (keep the SVG colours)', 'h': 'default .4', 'w': 'or a width', 'on': 'stand (default) | ground | wall | air'},
               'anim': 'slide-right', 'ex': {'el': 'cutout', 'id': 'ship', 'svg': '<svg viewBox="0 0 400 160"><path d="M10 100 L390 100 L360 150 L40 150Z" fill="#2b2622"/><rect x="120" y="40" width="30" height="60" fill="#a8381f"/></svg>', 'at': 5.5, 'pos': [.3, -.5], 'h': .35, 'anim': 'slide-right'}},
    'photo': {'for': 'an archival photo print with a white border (only a picture I gave you, or an SVG you draw)',
              'fields': {'img': 'path', 'svg': 'or an SVG', 'caption': 'typewriter caption (optional)', 'h': 'default .4', 'on': 'wall (default) | ground | stand | air'},
              'anim': 'drop', 'ex': {'el': 'photo', 'img': 'me.jpg', 'at': 2.0, 'pos': [.4, .2]}},
    'map': {'for': 'a paper map card: a region with countries in red, pins and a red route',
            'fields': {'region': '[lon1, lat1, lon2, lat2] or a list of country names', 'highlight': '["Japan"]', 'pins': '[{"name": "SOUTHAMPTON", "lon": -1.4, "lat": 50.9}]', 'route': '[[lon, lat], …] drawn in burnt red after the map arrives', 'w': 'default .55', 'on': 'ground (default) | wall | stand'},
            'anim': 'unfold', 'ex': {'el': 'map', 'region': [100, 20, 150, 50], 'highlight': ['Japan'], 'at': 3.0, 'pos': [.2, -.3], 'anim': 'unfold'}},
    'bars': {'for': 'a cardboard bar chart (2–6 bars) of numbers I say',
             'fields': {'values': '[2, 5, 9]', 'labels': '["2000", "2010", "2020"]', 'color': 'red | cream | charcoal (default red)', 'h': 'default .45'},
             'anim': 'grow', 'ex': {'el': 'bars', 'values': [2, 5, 9], 'labels': ['2000', '2010', '2020'], 'at': 1.0, 'pos': [.35, -.55]}},
    'arrow': {'for': 'a burnt-red cardboard arrow (growth, fall, direction)',
              'fields': {'dir': 'up | down | right | left (default up)', 'h': 'default .45'},
              'anim': 'grow', 'ex': {'el': 'arrow', 'dir': 'up', 'at': '@kor', 'pos': [.5, -.55]}},
    'coins': {'for': 'paper coins that drop and pile up (money, cost)', 'fields': {'count': 'default 9', 'h': 'pile size (default .18)'},
              'anim': 'drop', 'ex': {'el': 'coins', 'count': 9, 'at': '@lacag', 'pos': [-.2, -.65]}},
    'bills': {'for': 'paper money bills that flutter down', 'fields': {'count': 'default 8'}, 'anim': 'drop', 'ex': {'el': 'bills', 'count': 8, 'at': 4.0, 'pos': [.1, -.5]}},
    'boxes': {'for': 'cardboard blocks: buildings, server racks, houses, factories, crates (a row)',
              'fields': {'kind': 'building | rack | house | factory | tower | crate (default building)', 'count': 'default 3', 'h': 'default .4'},
              'anim': 'rise', 'ex': {'el': 'boxes', 'kind': 'rack', 'count': 4, 'at': 2.0, 'pos': [.35, -.5]}},
    'circle': {'for': 'a burnt-red marker circle drawn around something', 'fields': {'target': 'id of an item (or pos)', 'pad': 'default .15'},
               'anim': 'draw', 'ex': {'el': 'circle', 'target': 'hosono', 'at': 8.0}},
    'line': {'for': 'a burnt-red marker line: underline, cross out, check mark, an X, a route between two items or points',
             'fields': {'style': 'underline | cross | check | x | route (default underline)', 'target': 'id (underline, cross, check, x)', 'from': 'id or [x, y]', 'to': 'id or [x, y]'},
             'anim': 'draw', 'ex': {'el': 'line', 'style': 'cross', 'target': 'boat1', 'at': '@lama'}},
    'strips': {'for': 'torn newspaper strips very close to the camera (blurred foreground; parallax when the camera moves sideways)',
               'fields': {'side': 'left | right | both | bottom (default both)'}, 'anim': 'none', 'ex': {'el': 'strips', 'side': 'both', 'at': 0}},
}
DEF_ANIM = {k: v['anim'] for k, v in ELS.items()}
DEF_ON = {'number': 'stand', 'label': 'air', 'tag': 'air', 'headline': 'air', 'stamp': 'ground', 'figure': 'stand', 'cutout': 'stand',
          'photo': 'wall', 'map': 'ground', 'bars': 'stand', 'arrow': 'stand', 'coins': 'ground', 'bills': 'ground', 'boxes': 'stand',
          'circle': 'screen', 'line': 'screen', 'strips': 'screen'}
DEF_SIZE = {'number': ('h', .32), 'label': ('h', .12), 'tag': ('h', .085), 'headline': ('w', .52), 'stamp': ('w', .22), 'figure': ('h', .5),
            'cutout': ('h', .4), 'photo': ('h', .4), 'map': ('w', .55), 'bars': ('h', .45), 'arrow': ('h', .45), 'coins': ('h', .18),
            'bills': ('h', .2), 'boxes': ('h', .4)}
DEF_POS = {'number': [0, -.55], 'label': [0, .3], 'tag': [0, .15], 'headline': [0, -.62], 'stamp': [.4, -.55], 'figure': [-.3, -.6],
           'cutout': [.3, -.55], 'photo': [.35, .25], 'map': [0, -.35], 'bars': [.35, -.6], 'arrow': [.45, -.6], 'coins': [-.2, -.7],
           'bills': [0, -.55], 'boxes': [.35, -.55]}

def els_text():
    L = ['Fandhaal Paper 3D engine ' + VERSION + ': what a PAPER scene is made of.', '',
         'scene = {"set": …, "mood": …, "view": …, "steps": [{"at": 0, "cam": "pull-back"}, …], "items": [ … ], "transition": "sweep"}',
         'Times ("at"): seconds from the start of the scene, "@word" (the moment I say that word in this scene; "@word+0.3"), or "+0.6" (after the item before).',
         'Places ("pos"): [x, y] on the frame, x from -1 (left) to 1 (right), y from -1 (bottom) to 1 (top). For things that stand, pos is where they touch the ground.',
         'Sizes: "h" = height as a share of the frame height, "w" = width as a share of the frame width.', '',
         'SETS: ' + '; '.join(f'{k} = {v}' for k, v in SETS.items()), '',
         'MOODS: ' + '; '.join(f'{k} = {v}' for k, v in MOODS.items()), '',
         'VIEWS (the camera of the scene): ' + '; '.join(f'{k} = {v}' for k, v in VIEWS.items()), '',
         'CAMERA MOVES (steps[].cam, one per step; "amt": 0.5–2 to make it smaller or bigger; "focus": an item id): ' + '; '.join(f'{k} = {v}' for k, v in CAMS.items()), '',
         'ANIMATIONS (items[].anim): ' + '; '.join(f'{k} = {v}' for k, v in ANIMS.items()),
         'Leaving (optional): "until": time, "out": ' + ' | '.join(OUTS), '',
         'TRANSITION to the next part: sweep (a newspaper sheet sweeps across, default) | curtain (a black paper sheet slides down) | fold | cut', '',
         'ELEMENTS (items[].el):']
    for k, v in ELS.items():
        L.append(f'- {k}: {v["for"]}. Default anim: {v["anim"]}.')
        for f, d in v['fields'].items(): L.append(f'    {f}: {d}')
        L.append('    example: ' + json.dumps(v['ex'], ensure_ascii=False))
    L += ['', 'Every item may also have: "id" (to point at it), "rot" (tilt in degrees), "z" (for "on": "air": 0 = near the camera … 1 = at the wall).',
          'Rules: 2–4 labels per scene, Somali, from my words; the main subject big and clear; 3–7 items per scene; something new every 2–3 s.',
          'A full scene example:',
          json.dumps({'set': 'desk', 'mood': 'warm', 'view': 'front', 'steps': [{'at': 0, 'cam': 'pull-back'}, {'at': 2.5, 'cam': 'truck-left'}, {'at': 8, 'cam': 'push-in', 'focus': 'hosono'}],
                      'items': [ELS['number']['ex'], ELS['figure']['ex'], ELS['label']['ex'], ELS['tag']['ex'], {'el': 'strips', 'side': 'both', 'at': 0},
                                {'el': 'circle', 'target': 'hosono', 'at': '@Titanic-1'}, ELS['headline']['ex']], 'transition': 'sweep'}, ensure_ascii=False)]
    return '\n'.join(L)

# ---------------- the plan ----------------
PART_RE = re.compile(r'PART\s+(\d+)\D+?(\d+):(\d+(?:[.,]\d+)?)\s*[\u2013\u2014\-]+\s*(\d+):(\d+(?:[.,]\d+)?)(.*)$')
def parse_plan(text):
    parts = []
    for line in text.replace('\r', '').split('\n'):
        m = PART_RE.search(line)
        if not m: continue
        a = int(m.group(2)) * 60 + float(m.group(3).replace(',', '.')); b = int(m.group(4)) * 60 + float(m.group(5).replace(',', '.'))
        rest = m.group(6).upper()
        if 'PERSON' in rest: parts.append({'kind': 'person', 'at': round(a, 3), 'end': round(b, 3)})
        elif 'PAPER' in rest:
            cm = re.search(r'CLIP\s+(\d+)', rest)
            parts.append({'kind': 'paper', 'at': round(a, 3), 'end': round(b, 3), 'clip': int(cm.group(1)) if cm else int(math.ceil(b - a - .3))})
    return parts

def _borders(words):
    out = []
    for i in range(len(words) - 1):
        w, n = words[i], words[i + 1]; gap = n['s'] - w['e']
        end = re.search(r'[.!?\u061f\u2026]["\')\]]*$', w['w']); comma = re.search(r'[,;:]["\')\]]*$', w['w'])
        out.append(((w['e'] + n['s']) / 2 if gap > 0 else n['s'], (3 if end else 1.3 if comma else 0) + min(2.2, max(0, gap) * 3)))
    return out

def plan_of(words, dur, face, P=10, A=None):
    """the same plan as the website (mg/paper3d.js segments)"""
    A = max(5, min(15, A or (15 if face else 10))); P = max(3, min(60, P))
    B = _borders(words); segs = []; t = 0; kind = 'person' if face else 'paper'
    def pick(lo, hi, want):
        best, bv = None, -1e9
        for bt, sc in B:
            if bt < lo or bt > hi: continue
            v = sc * 1.7 - abs(bt - want) * .3
            if v > bv: bv, best = v, bt
        return best
    while t < dur - .05:
        ln = P if kind == 'person' else A
        lo = t + (max(2.5, ln - 3) if kind == 'person' else max(4.5, ln - (6 if face else 3.5)))
        hi = t + (ln + 3 if kind == 'person' else min(15, ln + (0 if face else 2)))
        if dur <= hi: end = dur
        else:
            end = pick(lo, hi, t + ln)
            if end is None: end = min(dur, t + ln)
        segs.append({'kind': kind, 'at': t, 'end': end}); t = end
        if face: kind = 'paper' if kind == 'person' else 'person'
    if len(segs) >= 2:
        last, prev = segs[-1], segs[-2]
        if last['end'] - last['at'] < (3.5 if last['kind'] == 'paper' else 2.5) and (prev['kind'] == 'person' or prev['end'] - prev['at'] + last['end'] - last['at'] <= 15):
            prev['end'] = last['end']; segs.pop()
    for s in segs:
        s['at'] = round(s['at'], 3); s['end'] = round(s['end'], 3)
        if s['kind'] == 'paper': s['clip'] = int(max(3, min(15, math.ceil(s['end'] - s['at'] - .3))))
    return segs

# ---------------- the real pauses in the voice ----------------
def pauses(src, min_len=.18):
    """the silences between words, from the audio level (no transcript): [(start, end)] in seconds, and the levels"""
    import numpy as np, subprocess
    sr = 16000
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vn', '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True)
    x = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768 if r.returncode == 0 else np.zeros(0, np.float32)
    hop, win = sr // 100, sr // 50
    n = (len(x) - win) // hop
    if n < 50: return [], None
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    rms = np.sqrt((x[idx] ** 2).mean(1) + 1e-10)
    db = 20 * np.log10(rms + 1e-6)
    db = np.median(np.stack([db, np.roll(db, 1), np.roll(db, -1)]), 0)
    floor, speech = float(np.percentile(db, 8)), float(np.percentile(db, 92))
    thr = min(speech - 14, floor + max(7, .38 * (speech - floor)))
    quiet = db < thr
    out = []; i = 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            a, b = i * hop / sr + win / sr / 2, j * hop / sr + win / sr / 2
            if out and a - out[-1][1] < .06: out[-1] = (out[-1][0], b)
            else: out.append((a, b))
            i = j
        else: i += 1
    dur = len(x) / sr
    out = [(round(a, 3), round(min(b, dur), 3)) for a, b in out if b - a >= min_len]
    return out, {'floor_db': round(floor, 1), 'speech_db': round(speech, 1), 'threshold_db': round(thr, 1), 'dur': round(dur, 3)}

def snap(parts, P, reach=1.0):
    """move every border between two parts into the nearest real pause: a pause of 0.18 s or more up to `reach` s away,
    else a short breath (0.06 s or more) up to 0.6 s away; → messages"""
    msgs = []
    tiers = ([(a, b) for a, b in P if b - a >= .18], reach), ([(a, b) for a, b in P if b - a >= .06], .6)
    for i in range(1, len(parts)):
        t = parts[i]['at']; lo = parts[i - 1]['at'] + 2.0; hi = parts[i]['end'] - 2.0
        best = None
        for cand, rr in tiers:
            for a, b in cand:
                if b < t - rr or a > t + rr: continue
                x = a + min((b - a) / 2, .45)
                if not (lo <= x <= hi): continue
                d = abs(x - t) - .5 * min(.6, b - a)
                if best is None or d < best[0]: best = (d, x, a, b)
            if best: break
        if best:
            x = round(best[1], 3)
            if abs(x - t) >= .03: msgs.append(f'border {i}/{i + 1}: {mmss(t)} → {mmss(x)} (pause {mmss(best[2])}–{mmss(best[3])})')
            parts[i - 1]['end'] = x; parts[i]['at'] = x
        else:
            msgs.append(f'WARN border {i}/{i + 1} at {mmss(t)}: no pause within {reach:.1f} s (a cut inside a word? check the plan)')
    for p in parts:
        if p['kind'] == 'paper': p['clip'] = int(max(3, min(30, math.ceil(p['end'] - p['at'] - .3))))
    return msgs

def init(src, srt, plan_txt, out, fmt=None, face=None, P=10, A=None, title=None, do_snap=True):
    info = probe(src)
    cues = parse_srt(open(srt, encoding='utf-8', errors='replace').read()) if srt and os.path.exists(srt) else []
    if not cues: die('the SRT has no cues: ' + str(srt))
    words = words_of(cues)
    dur = info['dur'] or (cues[-1]['e'] + .3)
    is_face = info['video'] if face is None else face
    parts = parse_plan(open(plan_txt, encoding='utf-8').read()) if plan_txt and os.path.exists(plan_txt) else []
    if not parts: parts = plan_of(words, dur, is_face, P, A); log(f'plan: made from the SRT ({len(parts)} parts)')
    else: log(f'plan: {len(parts)} parts from {plan_txt}')
    # the parts cover the whole file
    parts[0]['at'] = 0.0; parts[-1]['end'] = round(dur, 3)
    for i in range(1, len(parts)): parts[i]['at'] = parts[i - 1]['end']
    if do_snap and len(parts) > 1 and info.get('audio'):
        P_, lv = pauses(src, .06)
        if P_:
            for m in snap(parts, P_): log(m)
            log(f'borders checked against {len(P_)} real pauses in the voice')
    if not fmt: fmt = '9:16' if (info['video'] and info['h'] > info['w']) else '16:9'
    k = 0
    for p in parts:
        ws = [w for w in words if p['at'] - .05 <= w['s'] < p['end'] - .05]
        p['say'] = ' '.join(w['w'] for w in ws)
        if p['kind'] == 'paper':
            k += 1; p['n'] = k
            p['scene'] = {'set': 'desk', 'mood': 'warm', 'view': 'front', 'steps': [{'at': 0, 'cam': 'pull-back'}], 'items': [], 'transition': 'sweep'}
    story = {'engine': 'p3d/1', 'title': title or os.path.splitext(os.path.basename(src))[0].replace('_', ' ').upper(), 'format': fmt, 'fps': 25,
             'source': os.path.abspath(src), 'kind': 'face' if is_face else 'voice', 'srt': os.path.abspath(srt), 'dur': round(dur, 3),
             'subs': {'person': True, 'paper': False}, 'quality': 'best', 'parts': parts}
    jsave(out, story)
    log(f'{out}: {len(parts)} parts, {k} PAPER scenes to fill ("scene": set, steps, items). Next: python3 {os.path.relpath(os.path.join(ROOT, "run.py"))} els')
    return story

# ---------------- times ----------------
def resolve_at(v, part, words, prev, name='at'):
    """→ seconds from the start of the part"""
    a, b = part['at'], part['end']
    if v is None: return prev if prev is not None else 0.0, None
    if isinstance(v, (int, float)): return float(v), None
    s = str(v).strip()
    m = re.match(r'^\+\s*([\d.]+)$', s)
    if m: return (prev or 0.0) + float(m.group(1)), None
    m = re.match(r'^@(.+?)(?:\s*([+-]\s*[\d.]+))?$', s)
    if m:
        key = [norm(x) for x in m.group(1).split() if norm(x)]; off = float(m.group(2).replace(' ', '')) if m.group(2) else 0.0
        ws = [w for w in words if a - .05 <= w['s'] < b - .05]
        for i, w in enumerate(ws):
            if key and norm(w['w']).startswith(key[0]) and all(i + j < len(ws) and norm(ws[i + j]['w']).startswith(key[j]) for j in range(1, len(key))):
                return round(w['s'] - a + off, 3), None
        return (prev or 0.0) + .8, f'{name} "{s}": I do not say "{m.group(1)}" in this part'
    try: return float(s), None
    except ValueError: return (prev or 0.0), f'{name} "{s}" is not a time'

def norm_scene(part, words, fmt):
    """fill the defaults and resolve every time; returns (scene, problems)"""
    sc = dict(part.get('scene') or {}); probs = []
    L = part['end'] - part['at']
    sc.setdefault('set', 'desk'); sc.setdefault('mood', 'warm'); sc.setdefault('view', 'front'); sc.setdefault('transition', 'sweep')
    if sc['set'] not in SETS: probs.append(f'set "{sc["set"]}" is not one of: {", ".join(SETS)}'); sc['set'] = 'desk'
    if sc['mood'] not in MOODS: probs.append(f'mood "{sc["mood"]}" is not one of: {", ".join(MOODS)}'); sc['mood'] = 'warm'
    if sc['view'] not in VIEWS: probs.append(f'view "{sc["view"]}" is not one of: {", ".join(VIEWS)}'); sc['view'] = 'front'
    steps = []; prev = 0.0
    for i, st in enumerate(sc.get('steps') or [{'at': 0, 'cam': 'static'}]):
        st = dict(st); t, p = resolve_at(st.get('at', prev if i else 0), part, words, prev, f'step {i + 1}')
        if p: probs.append(p)
        st['t'] = max(0.0, min(L - .2, t)); prev = st['t']
        if st.get('cam', 'static') not in CAMS: probs.append(f'step {i + 1}: camera move "{st.get("cam")}" is not one of: {", ".join(CAMS)}'); st['cam'] = 'static'
        st.setdefault('cam', 'static'); st['amt'] = float(st.get('amt', 1) or 1)
        steps.append(st)
    steps.sort(key=lambda s: s['t'])
    if steps and steps[0]['t'] > .01: steps.insert(0, {'t': 0.0, 'cam': 'static', 'amt': 1})
    sc['steps'] = steps
    items = []; prev = 0.0; ids = set()
    for i, it in enumerate(sc.get('items') or []):
        it = dict(it); el = it.get('el')
        nm = f'item {i + 1} ({el or "?"}' + (f' "{it.get("text")}"' if it.get('text') else '') + ')'
        if el not in ELS: probs.append(f'{nm}: "el" must be one of: {", ".join(ELS)}'); continue
        t, p = resolve_at(it.get('at', prev), part, words, prev, nm + ' at')
        if p: probs.append(p)
        it['t'] = max(0.0, min(L - .3, t)); prev = it['t']
        if 'until' in it:
            u, p = resolve_at(it['until'], part, words, it['t'], nm + ' until')
            if p: probs.append(p)
            it['tu'] = max(it['t'] + .4, min(L, u))
        it.setdefault('anim', DEF_ANIM[el])
        if it['anim'] not in ANIMS: probs.append(f'{nm}: anim "{it["anim"]}" is not one of: {", ".join(ANIMS)}'); it['anim'] = DEF_ANIM[el]
        it.setdefault('on', DEF_ON[el])
        if el in DEF_SIZE:
            k, v = DEF_SIZE[el]
            if 'h' not in it and 'w' not in it: it[k] = v
        if el in DEF_POS: it.setdefault('pos', list(DEF_POS[el]))
        if 'pos' in it:
            try: it['pos'] = [max(-1.3, min(1.3, float(it['pos'][0]))), max(-1.3, min(1.3, float(it['pos'][1])))]
            except Exception: probs.append(f'{nm}: pos must be [x, y]'); it['pos'] = list(DEF_POS.get(el, [0, 0]))
        if el in ('number', 'label', 'tag', 'headline', 'stamp'):
            txt = str(it.get('text') or '').strip()
            if not txt: probs.append(f'{nm}: needs "text"'); continue
            it['text'] = txt.upper() if el != 'number' else txt
            if el != 'number' and len(txt.split()) > 4: probs.append(f'{nm}: {len(txt.split())} words: keep labels to 1–4 words')
            if len(txt) > (10 if el == 'number' else 26): probs.append(f'{nm}: "{txt}" is long ({len(txt)} characters): shorten it')
            pw = [norm(x) for x in (part.get('say') or ' '.join(w['w'] for w in words if part['at'] - .05 <= w['s'] < part['end'] - .05)).split()]
            for w in re.findall(r"[\w']+", txt):
                k = norm(w)
                # Somali words change their endings: the same stem (first 5 letters, or the whole short word) counts as said
                if len(k) > 2 and not k.isdigit() and not any(x.startswith(k[:5]) or k.startswith(x[:5]) and len(x) >= 4 for x in pw):
                    probs.append(f'{nm}: "{w}" is not in my words of this part (keep labels to what I say)'); break
        if el in ('cutout', 'photo') and not (it.get('svg') or it.get('img')):
            probs.append(f'{nm}: needs "svg" (draw it) or "img"'); continue
        if it.get('img') and not os.path.exists(it['img']): probs.append(f'{nm}: picture not found: {it["img"]}'); it.pop('img')
        if el == 'circle' and not (it.get('target') or it.get('pos')): probs.append(f'{nm}: needs "target" or "pos"')
        if it.get('id'):
            if it['id'] in ids: probs.append(f'{nm}: id "{it["id"]}" is used twice')
            ids.add(it['id'])
        it['i'] = i
        items.append(it)
    for it in items:
        for k in ('target', 'from', 'to'):
            if isinstance(it.get(k), str) and it[k] not in ids: probs.append(f'item {it["i"] + 1} ({it["el"]}): {k} "{it[k]}" is not the id of an item')
    sc['items'] = items
    if not items: probs.append('no items: the scene is empty')
    return sc, probs

def load(path):
    st = jload(path)
    if not isinstance(st.get('parts'), list) or not st['parts']: die('story.json has no "parts"')
    st.setdefault('fps', 25); st.setdefault('format', '16:9'); st.setdefault('quality', 'best'); st.setdefault('subs', {'person': True, 'paper': False})
    base = os.path.dirname(os.path.abspath(path))
    for k in ('source', 'srt'):
        if st.get(k) and not os.path.isabs(st[k]): st[k] = os.path.join(base, st[k])
    cues = parse_srt(open(st['srt'], encoding='utf-8', errors='replace').read()) if st.get('srt') and os.path.exists(st['srt']) else []
    st['_words'] = words_of(cues); st['_cues'] = cues; st['_base'] = base
    if cues and st.get('source') and os.path.exists(st['source']) and st.get('refine_words', True):
        try:
            P_, lv = pauses(st['source'], .06)
            if P_: st['_words'] = words_refined(cues, P_)
        except Exception: pass
    for p in st['parts']:
        if p.get('kind') == 'paper':
            for it in (p.get('scene') or {}).get('items') or []:
                if it.get('img') and not os.path.isabs(it['img']): it['img'] = os.path.join(base, it['img'])
    return st

def check(path):
    st = load(path); probs = []; warn = []
    if not st.get('source') or not os.path.exists(st['source']): probs.append(f'source not found: {st.get("source")}')
    if not st['_cues']: probs.append(f'SRT not found or empty: {st.get("srt")}')
    if st['format'] not in ('16:9', '9:16'): probs.append('format must be "16:9" or "9:16"')
    t = 0.0
    for i, p in enumerate(st['parts']):
        if abs(p['at'] - t) > .05: probs.append(f'part {i + 1} starts at {p["at"]}, the part before ends at {t}')
        if p['end'] <= p['at']: probs.append(f'part {i + 1} ends before it starts')
        t = p['end']
        if p.get('kind') == 'paper':
            sc, pr = norm_scene(p, st['_words'], st['format'])
            for x in pr: (warn if ('not in my words' in x or 'long' in x) else probs).append(f'PAPER SCENE {p.get("n", "?")}: {x}')
            n = len([it for it in sc['items'] if it['el'] in ('label', 'tag', 'headline', 'stamp')])
            if n > 5: warn.append(f'PAPER SCENE {p.get("n")}: {n} labels: 2–4 read better')
            if len(sc['items']) > 10: warn.append(f'PAPER SCENE {p.get("n")}: {len(sc["items"])} items: crowded')
            hero = [it for it in sc['items'] if it['el'] in ('number', 'figure', 'cutout', 'map', 'bars', 'boxes', 'photo', 'arrow', 'coins')]
            if not hero: warn.append(f'PAPER SCENE {p.get("n")}: no main subject (number, figure, cutout, map, bars, boxes…): only labels')
    return probs, warn, st
