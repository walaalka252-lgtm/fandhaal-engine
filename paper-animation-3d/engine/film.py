"""film.py of the project: FILM (settings), the scenes and their times."""
import os, sys, subprocess, json, hashlib, inspect
from .common import *
class Scene:
    def __init__(s, kind, t0, t1, fn=None): s.kind, s.t0, s.t1, s.fn = kind, float(t0), float(t1), fn; s.cut_in = s.cut_out = None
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
        if t >= after - .01 and all(i + k < len(WORDS) and (norm(WORDS[i + k][1]).startswith(q[k]) or q[k] == norm(WORDS[i + k][1])) for k in range(len(q))): return round(t, 2)
    raise SystemExit(f'say("{text}"): these words are not in voice.srt after {after} s')
def load():
    src = open(os.path.join(PROJECT, 'film.py'), encoding='utf-8').read(); F = Film(); L = []; g = {}
    g.update(say=say, paper=lambda t0, t1, fn: L.append(Scene('paper', t0, t1, fn)), person=lambda t0, t1: L.append(Scene('person', t0, t1)), __name__='film'); import math, random; g.update(math=math, random=random)
    exec(compile(src, 'film.py', 'exec'), g); F.set = dict(aspect='16:9', voice='voice.m4a', footage=None, sounds=True, subtitles=True); F.set.update(g.get('FILM', {})); F.g = g; F.scenes = L; F.src = src
    V = os.path.join(PROJECT, F.set['footage'] or F.set['voice']); F.voice = V if os.path.exists(V) else None; c = srt(os.path.join(PROJECT, 'voice.srt')); F.dur = (length(V) if F.voice else 0) or (c[-1][1] + .4 if c else (L[-1].t1 if L else 0)); F.cues = c
    for i, s in enumerate(L):
        s.no = i
        if s.kind == 'paper':
            if i and L[i - 1].kind == 'paper': s.cut_in = i
            if i + 1 < len(L) and L[i + 1].kind == 'paper': s.cut_out = i + 1
    F.portrait = F.set['aspect'] == '9:16'
    def run_scene(sc, P):
        for k, v in vars(P).items():
            if not k.startswith('_') and k not in ('say',): g.setdefault(k, v) if k in g.get('__own__', ()) else g.__setitem__(k, v)
        own = {}; exec(compile(src, 'film.py', 'exec'), own_env(g, own)); sc2 = own['scenes'][sc.no]; sc2.fn()
    def own_env(base, own):
        e = dict(base); own['scenes'] = []; e['paper'] = lambda t0, t1, fn: own['scenes'].append(Scene('paper', t0, t1, fn)); e['person'] = lambda t0, t1: own['scenes'].append(Scene('person', t0, t1)); return e
    F.run_scene = run_scene; return F
def key(F, s):
    """changes when the scene has to be drawn again"""
    try: body = inspect.getsource(s.fn)
    except Exception: body = ''
    import re, textwrap
    m = re.search(r'^def ' + re.escape(s.fn.__name__) + r'\b.*?(?=^\S|\Z)', F.src, re.S | re.M); body = m.group(0) if m else F.src
    return hashlib.sha1(json.dumps([body, s.t0, s.t1, s.cut_in, s.cut_out, F.set['aspect']]).encode()).hexdigest()[:10]
