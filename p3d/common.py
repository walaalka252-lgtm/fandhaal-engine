"""Fandhaal Paper 3D engine: shared helpers (paths, media probing, SRT, words, times)."""
import json, os, re, subprocess, sys, hashlib, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'assets')
FONTS = os.path.join(ASSETS, 'fonts')
VERSION = open(os.path.join(ROOT, 'VERSION')).read().strip() if os.path.exists(os.path.join(ROOT, 'VERSION')) else '1.0.0'

FONT = {
    'anton': 'Anton-Regular.ttf', 'bebas': 'BebasNeue-Regular.ttf', 'oswald': 'Oswald.ttf',
    'serif': 'OldStandard-Bold.ttf', 'serif-r': 'OldStandard-Regular.ttf', 'playfair': 'PlayfairDisplay.ttf',
    'type': 'SpecialElite-Regular.ttf', 'courier': 'CourierPrime-Bold.ttf',
}
def font_path(name):
    return os.path.join(FONTS, FONT.get(name, FONT['anton']))

# palette of the style (sRGB)
CREAM = (243, 234, 214); PAPER = (226, 214, 188); NEWS = (214, 202, 176); INK = (31, 26, 21)
RED = (168, 56, 31); RED_D = (122, 36, 20); CHAR = (38, 34, 31); SEPIA = (111, 90, 63); KRAFT = (176, 140, 98)
SEA = (126, 146, 156); NIGHT = (22, 24, 30)

def log(*a):
    print(*a, flush=True)

def die(msg, code=2):
    print('ERROR: ' + msg, flush=True)
    sys.exit(code)

def jload(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)

def jsave(p, o, indent=1):
    tmp = p + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(o, f, ensure_ascii=False, indent=indent)
    os.replace(tmp, p)

def sha(o, n=14):
    s = o if isinstance(o, str) else json.dumps(o, sort_keys=True, ensure_ascii=False)
    return hashlib.sha1(s.encode('utf-8')).hexdigest()[:n]

def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)

def probe(path):
    """duration (s), has video, width, height, fps, has audio"""
    try:
        out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height,avg_frame_rate:stream_tags=rotate:stream_side_data=rotation',
                              '-of', 'json', path], capture_output=True, text=True, check=True).stdout
    except Exception as e:
        die(f'cannot read {path}: {e}')
    d = json.loads(out)
    dur = float(d.get('format', {}).get('duration') or 0)
    v = next((s for s in d.get('streams', []) if s.get('codec_type') == 'video' and s.get('width')), None)
    a = any(s.get('codec_type') == 'audio' for s in d.get('streams', []))
    w = h = 0; fps = 25.0
    if v:
        w, h = int(v['width']), int(v['height'])
        rot = 0
        try: rot = int(float((v.get('tags') or {}).get('rotate', 0)))
        except Exception: rot = 0
        for sd in v.get('side_data_list', []) or []:
            if 'rotation' in sd:
                try: rot = int(float(sd['rotation']))
                except Exception: pass
        if abs(rot) % 180 == 90: w, h = h, w
        try:
            n, dd = v.get('avg_frame_rate', '25/1').split('/'); fps = float(n) / float(dd) if float(dd) else 25.0
        except Exception: fps = 25.0
    # cover art in audio files is a "video" stream with one frame: treat as audio
    if v and dur and fps < 1: v = None
    return {'dur': dur, 'video': bool(v), 'w': w, 'h': h, 'fps': fps, 'audio': a}

# ---------------- SRT ----------------
TC = re.compile(r'(?:(\d{1,3}):)?(\d{1,2}):(\d{1,2})[,.](\d{1,3})')
def _sec(m):
    ms = (m.group(4) + '00')[:3]
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(ms) / 1000.0

def parse_srt(text):
    cues = []
    for block in re.split(r'\n\s*\n', text.replace('\r', '').strip()):
        lines = [l for l in block.split('\n') if l.strip()]
        for i, l in enumerate(lines):
            if '-->' in l:
                a, b = l.split('-->', 1)
                ma, mb = TC.search(a), TC.search(b)
                if not ma or not mb: break
                txt = ' '.join(re.sub(r'<[^>]+>|\{\\[^}]*\}', '', x).strip() for x in lines[i + 1:]).strip()
                if txt: cues.append({'s': _sec(ma), 'e': _sec(mb), 'text': re.sub(r'\s+', ' ', txt)})
                break
    cues.sort(key=lambda c: c['s'])
    return cues

def srt_tc(t):
    ms = int(round(max(0, t) * 1000))
    return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms % 3600000 // 60000, ms % 60000 // 1000, ms % 1000)

def words_of(cues):
    """word times spread over each cue by length (a cue's words share its time)"""
    out = []
    for c in cues:
        ws = c['text'].split()
        if not ws: continue
        span = max(.05, c['e'] - c['s']); tot = sum(len(w) + 1 for w in ws); t = c['s']
        for w in ws:
            d = span * (len(w) + 1) / tot
            out.append({'w': w, 's': round(t, 3), 'e': round(t + d * .92, 3)})
            t += d
    return out

def words_refined(cues, pauses):
    """word times spread over the SPEECH inside each cue (the real pauses of the voice are skipped), so a word's time is
    close to when it is said; a cue that starts or ends inside a pause is moved to the speech"""
    if not pauses: return words_of(cues)
    out = []
    for c in cues:
        ws = c['text'].split()
        if not ws: continue
        s0, e0 = c['s'], c['e']
        for a, b in pauses:
            if a <= s0 < b and b < e0 - .1: s0 = b
            if a < e0 <= b and a > s0 + .1: e0 = a
        speech = []; t = s0
        for a, b in pauses:
            if b <= s0 or a >= e0: continue
            if a > t: speech.append((t, a))
            t = max(t, b)
        if t < e0: speech.append((t, e0))
        speech = [(a, b) for a, b in speech if b - a > .02] or [(s0, max(s0 + .05, e0))]
        tot_t = sum(b - a for a, b in speech); tot = sum(len(w) + 1 for w in ws)
        k = 0; used = 0.0
        def at(x):
            """speech time x (from the cue start) → clock time"""
            acc = 0.0
            for a, b in speech:
                if x <= acc + (b - a): return a + (x - acc)
                acc += b - a
            return speech[-1][1]
        for w in ws:
            d = tot_t * (len(w) + 1) / tot
            out.append({'w': w, 's': round(at(used), 3), 'e': round(at(used + d * .92), 3)})
            used += d
    return out

def norm(w):
    w = unicodedata.normalize('NFKD', w.lower())
    w = ''.join(ch for ch in w if not unicodedata.combining(ch))
    return re.sub(r"[^\w']+", '', w).replace('_', '')

def mmss(t):
    t = max(0, t); m = int(t // 60); s = t - m * 60
    return '%02d:%05.2f' % (m, s)
