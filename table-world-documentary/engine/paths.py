# paths.py - where the skill keeps its things, and the four small C++ libraries (compiled for this machine, or the ready ones that ship with the skill)
import os, sys, ctypes, subprocess, shutil
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); DATA=os.path.join(ROOT,'data')
CACHE=os.environ.get('TW_CACHE') or os.path.join(os.path.expanduser('~'),'.cache','table-world'); os.makedirs(os.path.join(CACHE,'lib'),exist_ok=True)
SRC=dict(rast=('rast.cpp',),vol=('vol.cpp',),dof2=('dof2.cpp',),lux=('lux.cpp','lux1.h','lux2.h','ras.h','bvh.h','smoke.h'))
def _flags():
    try: return open('/proc/cpuinfo').read().split('flags',1)[1].split('\n',1)[0]
    except Exception: return ''
def build(force=False):
    """compile for this machine; quietly keeps the shipped libraries when there is no compiler"""
    ok=True
    for n,f in SRC.items():
        o=os.path.join(CACHE,'lib',n+'.so'); s=os.path.join(HERE,'cpp',f[0])
        if os.path.exists(o) and not force and os.path.getmtime(o)>=max(os.path.getmtime(os.path.join(HERE,'cpp',q)) for q in f): continue
        if not shutil.which('g++'): return False
        r=subprocess.run(['g++','-O3','-march=native','-ffast-math','-std=c++17','-shared','-fPIC','-pthread',s,'-o',o+'.t'],capture_output=True,text=True)
        if r.returncode: ok=False; print('compiler:',r.stderr[-300:]); continue
        os.replace(o+'.t',o)
    return ok
def lib(n):
    o=os.path.join(CACHE,'lib',n+'.so'); v3=all(k in _flags() for k in (' avx2',' fma',' bmi2'))
    for p in (o,os.path.join(HERE,'lib',f'{n}_{"v3" if v3 else "v2"}.so'),os.path.join(HERE,'lib',f'{n}_v2.so')):
        if os.path.exists(p):
            try: return ctypes.CDLL(p)
            except OSError: continue
    raise SystemExit('No renderer library: install g++ (apt-get install g++) and run: python3 make.py setup')
def font(n): return os.path.join(DATA,'fonts',n+'.ttf')
