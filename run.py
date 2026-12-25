#!/usr/bin/env python3
"""Fandhaal Editor 2: every sentence gets its own picture, made for it. READ README.md FIRST
python3 run.py doctor                                  installs what is missing
python3 run.py clean VIDEO SRT -o clean.mp4            cuts eem/umm, repeated takes, long pauses -> clean.mp4 + clean.srt
python3 run.py listen VIDEO SRT -o films/my.json --format 9:16|16:9|1:1|4:5|siiwad --colours footage|own|"#0B3D2E, #F2C14E"|picture.jpg --kind 2D|2.5D|3D|2D+3D|2.5D+3D
python3 run.py brief films/my.json                     the sentences with their seconds, the colours, the kind
python3 run.py card films/my.json --look laydh|kor|goob|claude   the look of the two storyboards, drawn from this person's own voice
python3 run.py things [WORD]                           everything the studio can make, with its settings
python3 run.py still films/my.py out.jpg 3.4 6.7 ...   draws those moments: LOOK AT them
python3 run.py full films/my.py out.jpg 36.0           one moment at full size
python3 run.py strip films/my.py out.jpg 6 11 0.2      the film from second 6 to 11, a small picture every 0.2 s: how it moves
python3 run.py check films/my.py                       things before the face, too short subtitles, used-up habits
python3 run.py roll films/my.py final.mp4 --budget 240 draws the film (run it again while it prints RESUME), then checks it
python3 run.py verify films/my.py final.mp4
python3 run.py words a.srt b.srt [c.srt] -o voice.srt  two or three transcriptions of one voice against each other: which words are not sure
python3 run.py motion films/my.py                      the whole film as a small quick draft, looked at WHILE IT MOVES: before every roll"""
import os, sys, json, subprocess, argparse, shutil
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); VERSION=open(os.path.join(HERE,'VERSION')).read().strip()
def sh(*a): return subprocess.run(a,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
def doctor():
    from vpf.__main__ import doctor as d
    if d(): return 1
    for n,c in (('light','light'),('raster','raster'),('lumec','lume')):
        so=os.path.join(HERE,'studio',n+'.so'); c=os.path.join(HERE,'studio',c+'.c')
        if not build(n,so,c): return 1
    print('OK: Editor 2 (%s) is ready. Now read README.md'%VERSION); return 0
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
KINDS={      # the person chooses the kind of film (his rule of 24 Dec). The same five words everywhere: on the card, on the storyboard, in the plan
 '2D':'drawn pictures made of light, lettering and one large thing; a spoken word may become the picture. The camera slides and draws nearer, it never goes in. NOT a building, not a room with furniture. Kits: draw, letters, people, cutaway, design, models/2D. No place in space.',
 '2.5D':'things on a surface seen from above, a real lamp, real shadows; the camera glides over them. Kits: Place (stage, props, papers, sea, sand, shop), shore, strand, above. No place in space.',
 '3D':'places in space: the camera goes in, things show another side, people live there. Kits: world, kit, sets, skins, folk, ships, night, earth, fleet, herd, clay. Never empty, never poor.',
 '2D+3D':'one design, two ways of making it. 3D for the sentences that have a place or a body, 2D for thoughts, measures, maps, time.',
 '2.5D+3D':'one design, two ways of making it. 3D for the sentences that have a place or a body, the surface from above for what is laid out, compared, counted, travelled.'}
MIXED='  both halves share the colours, the letters, the lamp and the things; at least two sentences each way, never one after the other without a reason; the way from one into the other belongs to the picture:\n  the drawn ship gets depth and we go in, the small thing on the map grows and we stand beside it.'
def kind(v):
    k=(v or '').upper().replace(' ','').replace('&','+').replace('IYO','+').replace(',','+').replace('3D+2D','2D+3D').replace('3D+2.5D','2.5D+3D')
    if k and k not in KINDS: raise SystemExit('--kind is one of: '+' | '.join(KINDS))
    return k
def listen(o):
    """the plan file of a film: words with their times, pauses, colours, his face. No scenes: those are yours"""
    if o.colours in('own','storyboard'): o.colours='footage'      # every storyboard brings its own colours, written into its film file
    import vpf.__main__ as M; from vpf import plan as Pl
    import json as _j; from vpf.media import FFPROBE; q=_j.loads(subprocess.run([FFPROBE,'-v','error','-print_format','json','-show_streams',o.video],stdout=subprocess.PIPE,text=True).stdout or '{}').get('streams',[]); see=[v for v in q if v.get('codec_type')=='video' and not (v.get('disposition') or {}).get('attached_pic') and v.get('codec_name') not in ('mjpeg','png')]
    if not any(v.get('codec_type')=='audio' for v in q): raise SystemExit('there is no voice in '+o.video)
    if not see and not o.faceless: o.faceless=True; print('ONLY A VOICE: this will be a faceless film, a place must stand at every moment')      # his rule of 24 Dec: a voice -> faceless, footage -> with the speaker
    keep={}; Pl.auto,a=(lambda D,w,s:(D.setdefault('world',''),D.setdefault('seed',0),D.setdefault('parts',[]))),Pl.auto; o.world=o.seed=o.mode=None
    try: M.auto(o)
    finally: Pl.auto=a
    base=os.path.dirname(os.path.abspath(o.out)); D=json.load(open(o.out,encoding='utf8')); D.update(json.load(open(os.path.join(base,D['data']),encoding='utf8'))); [D.pop(k,None) for k in ('data','parts','world','captions','key','fix','type')]; D['kind']=kind(o.kind); json.dump(D,open(o.out,'w',encoding='utf8'),ensure_ascii=False); os.remove(os.path.splitext(o.out)[0]+'.data.json'); print('NOW: python3 run.py brief '+o.out); return 0
def brief(o):
    """the sentences with their seconds, the colours, the kind. The ideas are yours"""
    from studio import hand; from studio.film import Colours; D=json.load(open(o.plan,encoding='utf8')); c=D.get('colours','footage'); col=Colours(D['look'],None if c=='footage' else c)
    if o.kind: D['kind']=kind(o.kind); json.dump(D,open(o.plan,'w',encoding='utf8'),ensure_ascii=False)
    k=D.get('kind') or ''; print('THE SENTENCES (seconds)'); print('\n'.join('  %6.2f - %6.2f  %s'%q for q in hand.sentences(D['words'])))
    print('\nCOLOURS (%s): F.col.%s'%('measured in the footage' if c=='footage' else 'as a beginning; a storyboard may have its own' if D.get('faceless') else 'sent',col.show().replace(' | ','\n                              F.col.')))
    print('\nKIND: '+(k+' = '+KINDS[k]+('\n'+MIXED if '+' in k else '') if k else 'the look comes from the card: python3 run.py card '+o.plan+' --look laydh|kor|goob|claude   (ASK the person first, README section 0)'))
    print("""
NOW, before any code, write films/NOTES.md (README, section 2):
  what changes between the beginning and the end of this talk
  the card of each storyboard (run.py card), then five ideas for it, each in one sentence: a world, a law, a turn
  the table:  seconds | what is meant (the verb) | the picture | what happens, on which word | which word or number stands on which thing | what is left from the picture before%s"""%('' if D.get('faceless') else ' | where is the speaker')); return 0
def card(o):
    """two design cards from the voice itself"""
    from studio import looks; from studio.film import Colours; D=json.load(open(o.plan,encoding='utf8')); k=(o.look or D.get('looks') or '').lower().replace(' ','')
    if not k or any(q not in looks.SAID for q in k.split('+')): raise SystemExit('ASK the person (README, section 0), then --look laydh | kor | goob | claude')
    k='+'.join(looks.SAID[q] for q in k.split('+')[:2]); D['looks']=k; D['kind']=looks.KIND.get(k,''); D['again']=D.get('again',0)+1 if o.again else D.get('again',0); D['print']=D.get('print') or looks.voice_print(D); c=D.get('colours','footage'); light=Colours(D['look'],None if c=='footage' else c).light
    C=looks.cards(D['print'],k,light,D['again'],bool(D.get('faceless'))); D['cards']=C; json.dump(D,open(o.plan,'w',encoding='utf8'),ensure_ascii=False); looks.show(C); return 0
def check(o):
    from studio import hand; from roll import load; src=open(o.film,encoding='utf8').read(); n=0; q=src.count('word(cv')+src.count('label(cv')
    M=load(o.film); F=M.F; k_=getattr(F,'kind',None) or F.D.get('kind',''); most=max(4,int(F.dur/5)) if k_=='2D' else 2
    if q>most: n+=1; print('HEADLINES  letters are written over the pictures %d times: put them on things (a label, a gate, a counter, a card) or leave them to the subtitle'%q)
    A=F.D.get('hand'); import motion; W_=motion.judge(F,motion.ways(F)); n+=len(W_); [print('WAY        '+b) for b in W_]
    for q in F.shots:
        S=F.stage(q); w=q['wet']
        if hasattr(S,'blocked') and not(w[0] and w[1]):
            for t in ([q['a']] if not w[0] and not q['frm'] and q['a']>0 else [])+([q['b']-.05] if not w[1] and not q['into'] and q['b']<F.dur else []):
                [f(t) for f in S.ticks]; b=S.blocked()
                if b: n+=1; print('IN FRONT OF HIS FACE  when the film %s his picture at %.1f s, things stand between the camera and it: %s'%('leaves' if t<(q['a']+q['b'])/2 else 'reaches',t,' '.join('(%.1f, %.1f, %.1f)'%p for p in b[:5])))
    from studio.draw import tw; c=[]
    for L,q in zip(F.CAPS,F.windows()):      # every line and above all its last word must stand long enough
        if isinstance(L,float): continue
        a,b=q; last=b-.10-(max(a,L[-1][1]-.05)+.12); wd=sum(tw(k,F.f1,62 if F.tall else 58,-.005) for k,*_ in L)+17*(len(L)-1)
        if last<.22 or b-a<.60: c.append('TOO SHORT  "%s" at %.1f s: its last word stands %.2f s. Join it with the next line'%(' '.join(k for k,*_ in L),a,max(0,last)))
        if wd>F.W*.86: c.append('TOO LONG   "%s" at %.1f s: it is made smaller to fit. Divide it'%(' '.join(k for k,*_ in L),a))
    n+=len(c); [print(q) for q in c[:12]]
    if F.faceless:      # nobody to go back to: there must be a place at every moment
        z=0.; g=[]
        for q in F.shots: q['a']>z+.02 and g.append((z,q['a'])); z=max(z,q['b'])
        F.dur>z+.05 and g.append((z,F.dur)); n+=len(g); [print('EMPTY      from %.2f to %.2f s: a faceless film needs a place at every moment'%q) for q in g]
    e=[q for q in F.shots if q['b']-q['a']<1.2]; n+=len(e); [print('TOO SHORT  the place at %.1f s is seen %.1f s'%(q['a'],q['b']-q['a'])) for q in e]; print('OK' if not n else ''); return 0
def things(words):
    import inspect,re; from studio import more,sea,sand,papers,props,film,stage,shop,world,skins,sets,turns,kit,draw,people,folk,ships,pen
    seen=set(); skip=('smoke','V','bl','pyr','place_','sides','lay','edge','pathmask','on','redo','Item','W_','Cut','fn','printed_')
    for M in (draw,pen,people,folk,ships,world,skins,sets,kit,turns,film,props,more,papers,sea,sand,shop):
        L=[]; bare=[]
        for n,f in vars(M).items():
            if n.startswith('_') or n in seen or n in skip or not callable(f) or getattr(f,'__module__','')!=M.__name__: continue
            d=' '.join((inspect.getdoc(f) or '').split())
            try: g=str(inspect.signature(f))
            except Exception: g='(…)'
            g=re.sub(r"'(#\w+)'",r'\1',g)
            if not d:
                if M in (world,skins,sets,kit,draw,people,folk): seen.add(n); bare.append(n+g)
                continue
            seen.add(n); t='  %s%s\n      %s'%(n,g,d)
            if not words or any(w.lower() in t.lower() for w in words): L.append(t)
        bare=[b for b in bare if not words or any(w.lower() in b.lower() for w in words)]
        if L or bare: print('--- studio/%s.py'%M.__name__.split('.')[-1]); L and print('\n'.join(L)); bare and print('  '+'\n  '.join(bare))
        if M is world and (not words or 'world' in ' '.join(words).lower()):
            print('  -- World(film,…): S.')
            for n,f in vars(world.World).items():
                if not n.startswith('_') and callable(f) and n not in('eye','proj','corners','full_','picture','front','blocked'): print('  S.%s%s%s'%(n,str(inspect.signature(f)).replace('(s, ','(').replace('(s)','()'),'\n      '+' '.join(inspect.getdoc(f).split()) if inspect.getdoc(f) else ''))
    return 0
def words(o):
    from words2 import vote; return vote(o.srt,o.out)
def moving(F,film,mp4,sheet_):
    """the film while it moves: the ways as they are written and as they look"""
    import motion; W=motion.ways(F); r=motion.report(mp4,None if F.faceless else F.SRC); motion.show(r,mp4); bad=motion.judge(F,W,r); motion.sheet(r,W,sheet_); print('\n'.join('NOT READY  '+b for b in bad) or 'MOTION OK: now look at the sheet yourself, row by row'); return 1 if bad else 0
def draft(o):
    os.environ['HAL_DRAFT']='1'; os.environ['E1_SIZE']='.5'; out=os.path.splitext(o.film)[0]+'-draft.mp4'; r=subprocess.run([sys.executable,os.path.join(HERE,'roll.py'),o.film,out]+(['--budget',str(o.budget)] if o.budget else []),stdout=subprocess.PIPE,text=True)
    if 'DONE' not in r.stdout: print(r.stdout[-300:]); return r.returncode
    from roll import load; return moving(load(o.film).F,o.film,out,os.path.splitext(o.film)[0]+'-ways.jpg')
def verify(film,out):
    from roll import load
    F=load(film); import vpf.__main__ as M,types; M.plan=lambda p:dict(F.F.D,video=F.SRC); M.verify(types.SimpleNamespace(plan='',out=out)); return moving(F.F,film,out,os.path.splitext(out)[0]+'-ways.jpg')
def main():
    A=argparse.ArgumentParser(prog='run.py',description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); S=A.add_subparsers(dest='c',required=True); S.add_parser('doctor'); q=S.add_parser('things'); q.add_argument('word',nargs='*')
    q=S.add_parser('clean'); q.add_argument('video'); q.add_argument('srt'); q.add_argument('-o','--out',default='clean.mp4')
    q=S.add_parser('listen'); q.add_argument('video'); q.add_argument('srt'); q.add_argument('-o','--out',default='films/my.json'); q.add_argument('--format',default='siiwad'); q.add_argument('--colours',default='footage'); q.add_argument('--faceless',action='store_true'); q.add_argument('--kind',default='')
    for n in ('still','full'): q=S.add_parser(n); q.add_argument('film'); q.add_argument('out'); q.add_argument('at',nargs='+',type=float)
    q=S.add_parser('roll'); q.add_argument('film'); q.add_argument('out'); q.add_argument('--budget',type=float,default=0); q.add_argument('--quick',action='store_true'); q.add_argument('--jobs',type=int,default=0)
    q=S.add_parser('brief'); q.add_argument('plan'); q.add_argument('--kind',default=''); q.add_argument('--again',action='store_true'); q=S.add_parser('check'); q.add_argument('film'); q=S.add_parser('strip'); q.add_argument('film'); q.add_argument('out'); q.add_argument('a',type=float); q.add_argument('b',type=float); q.add_argument('step',type=float,nargs='?',default=.2)
    q=S.add_parser('card'); q.add_argument('plan'); q.add_argument('--look',default=''); q.add_argument('--again',action='store_true'); q=S.add_parser('words'); q.add_argument('srt',nargs='+'); q.add_argument('-o','--out',default='voice.srt'); q=S.add_parser('motion'); q.add_argument('film'); q.add_argument('--budget',type=float,default=0); q=S.add_parser('verify'); q.add_argument('film'); q.add_argument('out'); o=A.parse_args()
    if o.c=='doctor': return doctor()
    if o.c=='words': return words(o)
    if o.c=='card': return card(o)
    if o.c=='motion': return draft(o)
    if o.c=='things': return things(o.word)
    if o.c=='brief': return brief(o)
    if o.c=='check': return check(o)
    if o.c=='strip': os.environ['HAL_DRAFT']='1'; from roll import strip; return strip(o.film,o.out,o.a,o.b,o.step)
    if o.c=='clean': from vpf.clean import clean; from vpf.words import parse; clean(o.video,parse(open(o.srt,encoding='utf8',errors='replace').read()),o.out); return 0
    if o.c=='listen': return listen(o)
    if o.c=='still': return subprocess.call([sys.executable,o.film,o.out]+[str(t) for t in o.at])
    if o.c=='full':
        import cv2; from roll import load; F=load(o.film)
        for i,t in enumerate(o.at): p=o.out if len(o.at)==1 else '%s-%g.jpg'%(os.path.splitext(o.out)[0],t); cv2.imwrite(p,F.frame(int(round(t*F.F.fps))),[1,92]); print('LOOK AT',p)
        return 0
    if o.c=='roll':
        a=[sys.executable,os.path.join(HERE,'roll.py'),o.film,o.out]+(['--budget',str(o.budget)] if o.budget else [])+(['--jobs',str(o.jobs)] if o.jobs else [])+(['--quick'] if o.quick else []); r=subprocess.run(a,stdout=subprocess.PIPE,text=True); print(r.stdout); return verify(o.film,o.out) if 'DONE' in r.stdout else r.returncode
    return verify(o.film,o.out)
if __name__=='__main__': sys.exit(main())
