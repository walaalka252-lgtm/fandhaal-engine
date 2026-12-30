"""3D Paper Animation: paths, colours, SRT."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ASSETS = os.path.join(ROOT, 'assets'); FONTS = os.path.join(ASSETS, 'fonts')
PROJECT = os.path.abspath(os.environ.get('PAPER_PROJECT', '.')); TEX = os.path.join(PROJECT, 'work', 'tex')
FONT = {'anton': 'Anton-Regular.ttf', 'serif': 'OldStandard-Bold.ttf', 'serif-r': 'OldStandard-Regular.ttf', 'type': 'SpecialElite-Regular.ttf'}
def font_path(n): return os.path.join(FONTS, FONT.get(n, FONT['anton']))
CREAM = (243, 234, 214); PAPER = (226, 214, 188); NEWS = (214, 202, 176); INK = (31, 26, 21)
RED = (168, 56, 31); KRAFT = (176, 140, 98); SEPIA = (111, 90, 63)
def jload(p):
    with open(p, encoding='utf-8') as f: return json.load(f)
def norm(s): return re.sub(r'[^a-z0-9]+', '', str(s).lower())
def srt(path):
    """[(start, end, text)]"""
    if not os.path.exists(path): return []
    tm = lambda s: sum(float(x) * k for x, k in zip(s.replace(',', '.').split(':'), (3600, 60, 1))); out = []
    for b in re.split(r'\n\s*\n', open(path, encoding='utf-8-sig').read().replace('\r', '')):
        m = re.search(r'(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)[^\n]*\n(.*)', b, re.S)
        if m: out.append((tm(m[1]), tm(m[2]), re.sub(r'\s+', ' ', m[3]).strip()))
    return out
def words(path):
    """[(time, word)]: each word of the SRT with its time, by the length of the words inside its line"""
    out = []
    for a, b, t in srt(path):
        ws = t.split(); n = sum(len(w) + 1 for w in ws) or 1; k = 0
        for w in ws: out.append((a + (b - a) * k / n, w)); k += len(w) + 1
    return out
