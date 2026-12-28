#!/usr/bin/env python3
"""Fandhaal Mashiinnada: five film machines, one look each. READ README.md FIRST
python3 run.py doctor                                       installs what is missing (once)
python3 run.py listen VIDEO SRT -o films/my --machine 1..5 --format 9:16|16:9 --colours video|"#0E2A47, #F2C14E"|picture.jpg --sounds yes|no
python3 run.py words films/my                               the spoken words with their numbers, and what suits this talk
python3 run.py menu 1..5 [A|B]                              the scenes of the machine and their slots
python3 run.py art WORD [WORD]                              names of drawings (English words)
python3 run.py check films/my/a.json                        what is wrong with a plan
python3 run.py board films/my/a.json board1.jpg             the storyboard sheet for the person
python3 run.py still films/my/a.json out.jpg [3.4 6.7 …]    moments of the film (without seconds: one of every scene): LOOK AT them
python3 run.py full films/my/a.json out.jpg 6.7             one moment at full size
python3 run.py strip films/my/a.json out.jpg 6 9 [0.15]     from second 6 to 9, a small picture every 0.15 s: how it moves
python3 run.py motion films/my/a.json out.jpg               the whole film while it moves, on small pictures: LOOK AT them before every film
python3 run.py film films/my/a.json film.mp4 --budget 200   the finished film. While it prints RESUME run the same command again"""
import os, sys, json, subprocess, argparse, shutil, tempfile, time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'core')); VERSION=open(os.path.join(HERE,'VERSION')).read().strip(); BIN=os.path.join(HERE,'.bin'); os.environ['PATH']=os.environ.get('PATH','')+os.pathsep+BIN
def sh(*a,**k): return subprocess.run(a,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,**k)
def pip(*p):
    for x in (['--break-system-packages'],[],['--user']):
        r=sh(sys.executable,'-m','pip','install','-q',*x,*p)
        if r.returncode==0: return ''
    return r.stdout[-600:]
def get(url,to):
    import urllib.request
    for i in range(4):
        try:
            with urllib.request.urlopen(url,timeout=120) as r, open(to,'wb') as f: shutil.copyfileobj(r,f)
            return ''
        except Exception as e: err=str(e); time.sleep(2**i)
    return shutil.which('curl') and sh('curl','-fsSL','--retry','3',url,'-o',to).returncode==0 and '' or err
# ---------------------------------------------------------------- what is needed on this computer
def doctor():
    miss=[]
    for m,p in (('numpy','numpy'),('cv2','opencv-python-headless'),('PIL','Pillow'),('scipy','scipy'),('soundfile','soundfile'),('onnxruntime','onnxruntime'),('pocketsphinx','pocketsphinx')):
        if sh(sys.executable,'-c','import '+m).returncode: miss.append(p)
    if miss:
        print('installing '+' '.join(miss)); e=pip(*miss)
        for m,p in (('numpy','numpy'),('cv2','opencv-python-headless'),('PIL','Pillow'),('scipy','scipy'),('soundfile','soundfile'),('onnxruntime','onnxruntime')):
            if sh(sys.executable,'-c','import '+m).returncode: print('MISSING: %s\n%s'%(p,e)); return 1
        if sh(sys.executable,'-c','import pocketsphinx').returncode: print('note: without pocketsphinx the words are placed by the pauses (a little less exact)')
    if not(shutil.which('ffmpeg') and shutil.which('ffprobe')):
        os.makedirs(BIN,exist_ok=True); e=pip('static-ffmpeg'); r=sh(sys.executable,'-c','import static_ffmpeg.run as r;print("|".join(r.get_or_fetch_platform_executables_else_raise()))')
        if r.returncode==0:
            for q in r.stdout.strip().splitlines()[-1].split('|'):
                t=os.path.join(BIN,os.path.basename(q)); os.path.lexists(t) and os.remove(t); os.symlink(q,t)
        if not(shutil.which('ffmpeg') and shutil.which('ffprobe')): print('MISSING: ffmpeg and ffprobe\n'+(e or r.stdout[-300:])); return 1
    if not browser(): return 1
    print('OK: the machines (%s) are ready. Now read README.md'%VERSION); return 0
def tryit(gl):
    """does the browser that is here draw a page, and a page in three dimensions?"""
    code='''import sys;sys.path.insert(0,%r)
import chrome
p=chrome.Page('about:blank',320,240,gl=%r); r=p.eval("(()=>{const c=document.createElement('canvas'),g=%r?c.getContext('webgl2'):1;document.body.style.background='#f00';return g?'drawn':'none'})()"); b=p.shot(); p.close(); print(r if len(b)>500 else 'none')'''%(os.path.join(HERE,'core'),gl,int(gl))
    r=sh(sys.executable,'-c',code); return r.returncode==0 and 'drawn' in r.stdout,r.stdout[-500:]
def browser():
    import chrome
    if chrome.find():
        a,e=tryit(False); b,e2=tryit(True) if a else (False,'')
        if a and b: return True
        print('the browser that is here does not work for this (%s): fetching another one'%(e if not a else e2).strip().replace('\n',' ')[-160:])
    # Chromium as a package of npm: the registry can be reached from nearly every sandbox
    d=os.path.join(HERE,'.chrome'); shutil.rmtree(d,ignore_errors=True); os.makedirs(d); t=os.path.join(d,'c.tgz'); print('fetching Chromium (about 65 MB) …'); e=get('https://registry.npmjs.org/@sparticuz/chromium/-/chromium-%s.tgz'%CHROMIUM,t) if os.uname().machine in('x86_64','amd64') else 'no Chromium of ours for '+os.uname().machine
    if e: print('MISSING: Chrome. '+e+'\nIs the network closed? README, section 1'); return False
    import tarfile
    with tarfile.open(t) as z: z.extractall(d,[m for m in z.getmembers() if m.name.startswith('package/bin/') and '..' not in m.name])
    os.remove(t); b=os.path.join(d,'package','bin')
    if not unbr(os.path.join(b,'chromium.br'),os.path.join(d,'chromium-headless')): return False
    for n in ('swiftshader.tar.br','fonts.tar.br','al2023.tar.br'):
        p=os.path.join(b,n)
        if os.path.exists(p):
            q=os.path.join(d,n[:-3]); to=d if n[0]=='s' else os.path.join(d,n.split('.')[0])
            if unbr(p,q):
                with tarfile.open(q) as z: z.extractall(to)
                os.remove(q)
    os.chmod(os.path.join(d,'chromium-headless'),0o755); shutil.rmtree(os.path.join(d,'package')); a,e=tryit(True)
    if not a: open(os.path.join(d,'uselibs'),'w').close(); a,e=tryit(True)
    if not a: print('MISSING: the browser does not start: '+e); return False
    return True
CHROMIUM='158.0.1'
def unbr(a,b):
    if shutil.which('node') and sh('node','-e','const z=require("zlib"),f=require("fs");require("stream").pipeline(f.createReadStream(process.argv[1]),z.createBrotliDecompress(),f.createWriteStream(process.argv[2]),e=>process.exit(e?1:0))',a,b).returncode==0: return True
    if sh(sys.executable,'-c','import brotli').returncode: pip('brotli')
    r=sh(sys.executable,'-c','import brotli,sys;d=brotli.Decompressor();o=open(sys.argv[2],"wb")\nwith open(sys.argv[1],"rb") as f:\n  while True:\n    b=f.read(1<<20)\n    if not b: break\n    o.write(d.process(b))',a,b)
    if r.returncode: print('MISSING: brotli\n'+r.stdout[-300:])
    return r.returncode==0
# ---------------------------------------------------------------- the commands
def yes(v):
    v=str(v or '').strip().lower(); return True if v in('yes','haa','haa kuwo fudud','ka kuwo fudud','light','1','true') else False if v in('no','maya','0','false','none') else None
def listen(o):
    import listen as L
    if o.machine not in (1,2,3,4,5): raise SystemExit('--machine 1 to 5')
    s=yes(o.sounds)
    if s is None: raise SystemExit('ASK the person first (README, section 0): sound effects, yes (light ones) or no?  --sounds yes|no')
    if not o.format: raise SystemExit('ASK the person first (README, section 0): 9:16 or 16:9?')
    if not o.colours: raise SystemExit('ASK the person first (README, section 0): the colours from the video, or will they send them?')
    D=L.listen(o.video,o.srt,o.out,o.format.replace('x',':'),o.colours,machine=o.machine); D['sounds']=s; json.dump(D,open(os.path.join(o.out,'film.json'),'w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); print(); return words(o.out)
def words(d,again=0):
    import listen as L,tools; D=json.load(open(os.path.join(d,'film.json'),encoding='utf8')); print(L.show(D)); c=D.get('col',{}).get('hues',[]); print('\nCOLOURS  '+(' '.join(D['user'])+' (sent by the person)' if D.get('user') else 'from the video: '+', '.join('hue %d°'%q['h'] for q in c) if c else 'the look has its own (the footage has no clear colour)')+'   ·   SOUNDS '+('light' if D.get('sounds') else 'none'))
    print('\nONLY FOR THIS TALK (another talk gets other scenes, so no two films look alike):\n'+tools.lead(D,again)+'\n  and at least two drawings or one scene that exist in this film only (README, section 4)')
    print('\nDrawing the film takes about %d minutes.\nNOW: python3 run.py menu %d%s, then write %s/a.json (look A) and %s/b.json (look B)'%(max(1,round(tools.minutes(D)+.4)),D['machine'],' --format 16:9' if D.get('wide') else '',d,d)); return 0
def main():
    A=argparse.ArgumentParser(prog='run.py',description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); S=A.add_subparsers(dest='c',required=True); S.add_parser('doctor')
    q=S.add_parser('listen'); q.add_argument('video'); q.add_argument('srt'); q.add_argument('-o','--out',default='films/my'); q.add_argument('--machine',type=int,default=0); q.add_argument('--format',default=''); q.add_argument('--colours','--colors',default=''); q.add_argument('--sounds',default='')
    q=S.add_parser('words'); q.add_argument('dir'); q.add_argument('--again',type=int,default=0); q=S.add_parser('menu'); q.add_argument('machine',type=int); q.add_argument('look',nargs='?',default=''); q.add_argument('--format',default=''); q=S.add_parser('art'); q.add_argument('word',nargs='+')
    q=S.add_parser('check'); q.add_argument('plan',nargs='+'); q=S.add_parser('board'); q.add_argument('plan'); q.add_argument('out'); q.add_argument('--no',type=int,default=0)
    q=S.add_parser('still'); q.add_argument('plan'); q.add_argument('out'); q.add_argument('at',nargs='*',type=float); q=S.add_parser('full'); q.add_argument('plan'); q.add_argument('out'); q.add_argument('at',type=float)
    q=S.add_parser('strip'); q.add_argument('plan'); q.add_argument('out'); q.add_argument('a',type=float); q.add_argument('b',type=float); q.add_argument('step',type=float,nargs='?',default=.15)
    q=S.add_parser('motion'); q.add_argument('plan'); q.add_argument('out',nargs='?',default=''); q.add_argument('--from',dest='a',type=float,default=0); q.add_argument('--to',dest='b',type=float,default=0)
    q=S.add_parser('film'); q.add_argument('plan'); q.add_argument('out'); q.add_argument('--budget',type=float,default=0); q.add_argument('--sounds',default=''); q.add_argument('--jobs',type=int,default=0); q.add_argument('--anyway',action='store_true')
    o=A.parse_args(); c=o.c
    if c=='doctor': return doctor()
    if c=='listen': return listen(o)
    if c=='words': return words(o.dir,o.again)
    if c=='menu': import menu; print(menu.show(o.machine,o.look,o.format.replace('x',':')=='16:9' and o.machine==1)); return 0
    import render,tools
    if c=='art':
        for w in o.word: print('%s: %s'%(w,'  '.join(render.find_art([w])) or 'nothing. Try another English word, or draw it yourself'))
        return 0
    if c=='check':
        bad=0
        for p in o.plan: L=tools.check(p); bad+=len(L); print('%s\n%s'%(p,'\n'.join('  '+x for x in L) or '  OK'))
        return 1 if bad else 0
    if c=='board': P=tools.board(o.plan,o.out,o.no); print('%s: %s'%(o.out,', '.join('%d %s %.1fs'%x for x in P))); return 0
    if c=='still': s,T,bad=render.stills(o.plan,o.at or None,o.out); print(o.out+'\n'+'\n'.join(str(b) for b in bad)); return 0
    if c=='full':
        f=render.Film(o.plan).open(); a,b=f.frames_at([o.at]); render.take(f.D,f.d,a|{min(f.D['nf'],int(round(t*30))+1) for t in json.loads(f.P.eval('JSON.stringify(needs().z)'))},b|{min(f.D['nf'],int(round(t*30))+1) for t in json.loads(f.P.eval('JSON.stringify(needs().y)'))},log=lambda *x:0); open(o.out,'wb').write(f.at(o.at)); f.close(); print(o.out); return 0
    if c=='strip': render.strip(o.plan,o.a,o.b,o.step,o.out); print(o.out); return 0
    if c=='motion': F,L=tools.motion(o.plan,o.out or os.path.splitext(o.plan)[0]+'-motion.jpg',o.a,o.b or None); print('LOOK AT: '+' '.join(F)+'\n'+('\n'.join('  '+x for x in L) or '  nothing stands still, nothing is empty')); return 0
    if c=='film':
        D,L,d=render.read(o.plan); s=yes(o.sounds); s=D.get('sounds',False) if s is None else s; t=os.path.join(d,'.ok-'+os.path.basename(o.plan)); import hashlib; k=hashlib.sha1(open(o.plan,'rb').read()).hexdigest()
        if not o.anyway and not(os.path.exists(t) and open(t).read()==k):
            bad=[x for x in tools.check(o.plan) if x.split()[0] not in('FEW','VARIETY')]
            if bad: print('NOT DRAWN: the plan is not right yet (python3 run.py check %s)\n%s'%(o.plan,'\n'.join('  '+x for x in bad))); return 1
            open(t,'w').write(k)
        if render.film(o.plan,o.out,o.budget,o.jobs,sound=s): q=os.path.splitext(o.out)[0]+'-look.jpg'; print('%s\nLOOK AT: %s'%(tools.look(o.out,q),q))
        return 0
if __name__=='__main__':
    try: import signal; signal.signal(signal.SIGPIPE,signal.SIG_DFL)      # `| head` may close the pipe early
    except Exception: pass
    sys.exit(main() or 0)
