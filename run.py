#!/usr/bin/env python3
"""Fandhaal Editor 2: ten skills, and six in which the speaker stays beside the drawing; each one the whole look of one film. READ README.md AND skills/YOUR-SKILL/SKILL.md FIRST
python3 run.py doctor                                  installs what is missing
python3 run.py skills                                  the skills: name, look, what each is good for
python3 run.py clean VIDEO SRT -o clean.mp4            cuts eem/umm, repeated takes, long pauses -> clean.mp4 + clean.srt
python3 run.py listen VIDEO SRT --skill miis-qorrax -o films/my.json --format 9:16|16:9 --colours own|footage|"#0B3D2E, #F2C14E"
python3 run.py brief films/my.json                     the sentences with their seconds and the pictures of the skill with their words
python3 run.py check films/a.json                      what is wrong with a plan (CHANGE ...)
python3 run.py see films/a.json out.jpg [1 3 ...]      every picture of a plan, in the middle and at its end: LOOK at them
python3 run.py strip films/a.json out.jpg 6 11 0.2     the film from second 6 to 11, a small picture every 0.2 s: how it moves
python3 run.py full films/a.json out.jpg 36.0          one moment at full size
python3 run.py motion films/a.json                     the whole film as a small quick draft, looked at WHILE IT MOVES
python3 run.py roll films/a.json final.mp4 --budget 240   draws the film (run it again while it prints RESUME), then checks it
python3 run.py sound films/a.json final.mp4 final-sound.mp4   the same film with its small sounds
python3 run.py verify films/a.json final.mp4"""
import os, sys, json, subprocess, argparse, shutil
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); VERSION=open(os.path.join(HERE,'VERSION')).read().strip()
def sh(*a): return subprocess.run(a,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
def doctor():
    from vpf.__main__ import doctor as d
    if d(): return 1
    for n,c in (('light','light'),('raster','raster'),('lumec','lume')):
        so=os.path.join(HERE,'studio',n+'.so'); c=os.path.join(HERE,'studio',c+'.c')
        if not build(n,so,c): return 1
    print('OK: Editor 2 (%s) is ready. Now read README.md, then skills/<your skill>/SKILL.md'%VERSION); return 0
def build(n,so,c):
    def ok():
        try: import ctypes; ctypes.CDLL(so); return sh(sys.executable,'-c','import sys;sys.path.insert(0,%r);import studio.%s as s;getattr(s,"smoke",int)()'%(HERE,dict(light='stage',raster='world',lumec='lume')[n])).returncode==0
        except Exception: return False
    if not ok():
        cc=['gcc'] if shutil.which('gcc') else ['clang'] if shutil.which('clang') else None
        if cc is None:
            import platform
            for q in ('v3','v2'):
                p=os.path.join(HERE,'studio','pre','%s-%s-%s.so'%(n,platform.machine(),q))
                if os.path.exists(p):
                    shutil.copy(p,so)
                    if ok(): return True
            sh(sys.executable,'-m','pip','install','-q','--break-system-packages','ziglang'); cc=[sys.executable,'-m','ziglang','cc']
        r=sh(*cc,'-O3','-ffast-math','-funroll-loops','-march=native','-shared','-fPIC',c,'-o',so,'-lm')
        if r.returncode or not ok(): print('MISSING: a C compiler for studio/%s.c\n'%n+r.stdout[-400:]); return False
    return True
def skills(o=None):
    from studio import skill as K
    for i,q in enumerate(K.ORDER+K.SIDE):
        if q in K.names(): S=K.load(q); i==len(K.ORDER) and print('\nthe speaker stays beside the drawing:'); print('%2d  %-15s %s\n    look: %s\n    good for: %s\n    %d kinds of pictures'%(i+1,q,S.name,S.look,S.good,len(S.PICS)))
    return 0
def listen(o):
    """the plan file of a film: words with their times, pauses, colours, his face. No scenes: those are yours"""
    import vpf.__main__ as M; from vpf import plan as Pl
    import json as _j; from vpf.media import FFPROBE; q=_j.loads(subprocess.run([FFPROBE,'-v','error','-print_format','json','-show_streams',o.video],stdout=subprocess.PIPE,text=True).stdout or '{}').get('streams',[]); see=[v for v in q if v.get('codec_type')=='video' and not (v.get('disposition') or {}).get('attached_pic') and v.get('codec_name') not in ('mjpeg','png')]
    if not any(v.get('codec_type')=='audio' for v in q): raise SystemExit('there is no voice in '+o.video)
    tint=o.colours if o.colours in('own','footage') or '#' in o.colours else ''
    from studio import skill as K; sk=K.find(o.skill)      # stops here when there is no such skill
    if o.colours=='own': o.colours='footage'
    if not see and not o.faceless: o.faceless=True; print('ONLY A VOICE: this will be a faceless film, a place must stand at every moment')      # his rule of 24 Dec: a voice -> faceless, footage -> with the speaker
    keep={}; Pl.auto,a=(lambda D,w,s:(D.setdefault('world',''),D.setdefault('seed',0),D.setdefault('parts',[]))),Pl.auto; o.world=o.seed=o.mode=None
    try: M.auto(o)
    finally: Pl.auto=a
    base=os.path.dirname(os.path.abspath(o.out)); D=json.load(open(o.out,encoding='utf8')); D.update(json.load(open(os.path.join(base,D['data']),encoding='utf8'))); [D.pop(k,None) for k in ('data','parts','world','captions','key','fix','type')]; D['skill']=sk; D['tint']=tint or D.get('colours') or 'own'; D['colours']='footage'; json.dump(D,open(o.out,'w',encoding='utf8'),ensure_ascii=False); os.remove(os.path.splitext(o.out)[0]+'.data.json'); print('NOW: python3 run.py brief '+o.out); return 0
def brief(o):
    from studio import guide,skill as K; D=json.load(open(o.plan,encoding='utf8'))
    if o.skill: D['skill']=K.find(o.skill); json.dump(D,open(o.plan,'w',encoding='utf8'),ensure_ascii=False)
    print(guide.brief(D,o.plan,K.load(D.get('skill') or ''))); return 0
def see(o):
    from see import main as m; sys.argv=['see.py',o.film,o.out]+[str(x) for x in o.at]; m(); return 0
def check(o):
    from roll import load; F=load(o.film).F
    if not o.quick:
        for q in F.shots: F.stage(q)
    [print('CHANGE  ',q) for q in F.warn]; print('OK: %d pictures'%len(F.pics) if not F.warn else '%d things to change'%len(F.warn)); return 0
def moving(F,mp4,sheet_):
    """the film while it moves: the ways as they are written and as they look"""
    import motion; W=motion.ways(F); r=motion.report(mp4,None if F.faceless else F.SRC); motion.show(r,mp4); bad=motion.judge(F,W,r); motion.sheet(r,W,sheet_); print('\n'.join('NOT READY  '+b for b in bad) or 'MOTION OK: now look at the sheet yourself, row by row'); return 1 if bad else 0
def draft(o):
    os.environ['HAL_DRAFT']='1'; os.environ['E1_SIZE']='.42'; os.environ['HAL_STEP']='2'; out=os.path.splitext(o.film)[0]+'-draft.mp4'; r=subprocess.run([sys.executable,os.path.join(HERE,'roll.py'),o.film,out]+(['--budget',str(o.budget)] if o.budget else []),stdout=subprocess.PIPE,text=True)
    if 'DONE' not in r.stdout: print(r.stdout[-300:]); return r.returncode
    from roll import load; return moving(load(o.film).F,out,os.path.splitext(o.film)[0]+'-ways.jpg')
def verify(film,out):
    from roll import load
    F=load(film).F; import vpf.__main__ as M,types; M.plan=lambda p:dict(F.D,video=F.SRC); M.verify(types.SimpleNamespace(plan='',out=out)); return moving(F,out,os.path.splitext(out)[0]+'-ways.jpg')
def main():
    A=argparse.ArgumentParser(prog='run.py',description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); S=A.add_subparsers(dest='c',required=True); S.add_parser('doctor'); S.add_parser('skills')
    q=S.add_parser('clean'); q.add_argument('video'); q.add_argument('srt'); q.add_argument('-o','--out',default='clean.mp4')
    q=S.add_parser('listen'); q.add_argument('video'); q.add_argument('srt'); q.add_argument('--skill',required=True); q.add_argument('-o','--out',default='films/my.json'); q.add_argument('--format',default='siiwad'); q.add_argument('--colours',default='own'); q.add_argument('--faceless',action='store_true')
    q=S.add_parser('full'); q.add_argument('film'); q.add_argument('out'); q.add_argument('at',nargs='+',type=float)
    q=S.add_parser('roll'); q.add_argument('film'); q.add_argument('out'); q.add_argument('--budget',type=float,default=0); q.add_argument('--quick',action='store_true'); q.add_argument('--jobs',type=int,default=0)
    q=S.add_parser('brief'); q.add_argument('plan'); q.add_argument('--skill',default=''); q=S.add_parser('check'); q.add_argument('film'); q.add_argument('--quick',action='store_true'); q=S.add_parser('strip'); q.add_argument('film'); q.add_argument('out'); q.add_argument('a',type=float); q.add_argument('b',type=float); q.add_argument('step',type=float,nargs='?',default=.2)
    q=S.add_parser('see'); q.add_argument('film'); q.add_argument('out'); q.add_argument('at',nargs='*',type=int); q=S.add_parser('verify'); q.add_argument('film'); q.add_argument('out'); q=S.add_parser('sound'); q.add_argument('film'); q.add_argument('video'); q.add_argument('out'); q=S.add_parser('motion'); q.add_argument('film'); q.add_argument('--budget',type=float,default=0); o=A.parse_args()
    if o.c=='doctor': return doctor()
    if o.c=='skills': return skills()
    if o.c=='brief': return brief(o)
    if o.c=='check': return check(o)
    if o.c=='see': return see(o)
    if o.c=='strip': os.environ['HAL_DRAFT']='1'; from roll import strip; return strip(o.film,o.out,o.a,o.b,o.step)
    if o.c=='clean': from vpf.clean import clean; from vpf.words import parse; clean(o.video,parse(open(o.srt,encoding='utf8',errors='replace').read()),o.out); return 0
    if o.c=='listen': return listen(o)
    if o.c=='sound': return subprocess.call([sys.executable,os.path.join(HERE,'sound.py'),'mix',o.film,o.video,o.out])
    if o.c=='motion': return draft(o)
    if o.c=='full':
        import cv2; from roll import load; F=load(o.film)
        for i,t in enumerate(o.at): p=o.out if len(o.at)==1 else '%s-%g.jpg'%(os.path.splitext(o.out)[0],t); cv2.imwrite(p,F.frame(int(round(t*F.F.fps))),[1,92]); print('LOOK AT',p)
        return 0
    if o.c=='roll':
        a=[sys.executable,os.path.join(HERE,'roll.py'),o.film,o.out]+(['--budget',str(o.budget)] if o.budget else [])+(['--jobs',str(o.jobs)] if o.jobs else [])+(['--quick'] if o.quick else []); r=subprocess.run(a,stdout=subprocess.PIPE,text=True); print(r.stdout); return verify(o.film,o.out) if 'DONE' in r.stdout else r.returncode
    return verify(o.film,o.out)
if __name__=='__main__': sys.exit(main())
