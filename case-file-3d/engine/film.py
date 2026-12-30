"""film.py of the project: FILM (settings), the scenes and their times."""
import os, sys, subprocess, json, hashlib, re, math, random
from .common import *
class Scene:
    def __init__(s, kind, t0, t1, fn=None): s.kind, s.t0, s.t1, s.fn = kind, float(t0), float(t1), fn
class Film: pass
def length(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip()
    try: return float(r)
    except ValueError: return 0.
WORDS = None
def say(text, after=0.0):
    """the second when these words are said (first time after `after`)"""
    global WORDS
    if WORDS is None: WORDS = words(os.path.join(PROJECT, 'voice.srt'))
    q = [norm(x) for x in str(text).split()]
    for i, (t, w) in enumerate(WORDS):
        if t >= after - .01 and all(i + k < len(WORDS) and norm(WORDS[i + k][1]).startswith(q[k]) for k in range(len(q))): return round(t, 2)
    raise SystemExit(f'say("{text}"): these words are not in voice.srt after {after} s')
def run(src, g):
    L = []; g.update(say=say, math=math, random=random, scene=lambda t0, t1, fn: L.append(Scene('scene', t0, t1, fn)), person=lambda t0, t1: L.append(Scene('person', t0, t1)), __name__='film'); exec(compile(src, 'film.py', 'exec'), g)
    for i, s in enumerate(L): s.no = i
    return L
def load():
    F = Film(); F.src = open(os.path.join(PROJECT, 'film.py'), encoding='utf-8').read(); g = {}; F.scenes = run(F.src, g); F.set = dict(aspect='16:9', voice='voice.m4a', footage=None, sounds=True, subtitles=True, hud='', theme='navy', red=[]); F.set.update(g.get('FILM', {}))
    V = os.path.join(PROJECT, F.set['footage'] or F.set['voice']); F.voice = V if os.path.exists(V) else None; F.cues = srt(os.path.join(PROJECT, 'voice.srt')); F.dur = (length(V) if F.voice else 0) or (F.cues[-1][1] + .4 if F.cues else (F.scenes[-1].t1 if F.scenes else 0)); F.portrait = F.set['aspect'] == '9:16'; return F
def body(F, name):
    m = re.search(r'^def ' + re.escape(name) + r'\b.*?(?=^[^\s#]|\Z)', F.src, re.S | re.M); return m.group(0) if m else ''
def key(F, s):
    """changes when the scene has to be drawn again"""
    b = body(F, s.fn.__name__); more = [body(F, n) for n in re.findall(r'^def (\w+)', F.src, re.M) if n != s.fn.__name__ and re.search(r'\b' + n + r'\b', b)]
    return hashlib.sha1(json.dumps([b, more, s.t0, s.t1, F.set['aspect'], F.set['theme']]).encode()).hexdigest()[:10]
