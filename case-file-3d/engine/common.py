"""Case File 3D: paths, words of the SRT."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ASSETS = os.path.join(ROOT, 'assets')
PROJECT = os.path.abspath(os.environ.get('CASE_PROJECT', '.')); WORK = os.path.join(PROJECT, 'work'); LZ = .10
def font(n): return os.path.join(ASSETS, 'fonts', n + '.ttf')
def norm(s): return re.sub(r'[^a-z0-9]+', '', str(s).lower())
def srt(path):
    if not os.path.exists(path): return []
    tm = lambda s: sum(float(x) * k for x, k in zip(s.replace(',', '.').split(':'), (3600, 60, 1))); out = []
    for b in re.split(r'\n\s*\n', open(path, encoding='utf-8-sig').read().replace('\r', '')):
        m = re.search(r'(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)[^\n]*\n(.*)', b, re.S)
        if m: out.append((tm(m[1]), tm(m[2]), re.sub(r'\s+', ' ', m[3]).strip()))
    return out
def words(path):
    out = []
    for a, b, t in srt(path):
        ws = t.split(); n = sum(len(w) + 1 for w in ws) or 1; k = 0
        for w in ws: out.append((a + (b - a) * k / n, w)); k += len(w) + 1
    return out
def sizes(portrait):
    """film W, H, black bar above and below, width and height of the picture itself"""
    return (1080, 1920, 120) if portrait else (1920, 1080, 138)
