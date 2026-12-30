"""A skill = one film's whole look, locked: its ground, light, camera, letters, turns, the way the speaker appears, and its own kinds of pictures.
Every skill is a folder skills/<id>/ with skill.py (the look and the pictures), SKILL.md (what Claude reads) and two sheets. A film uses exactly one skill."""
import os,sys,re,importlib.util
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(os.path.dirname(HERE),'skills')
ORDER=('miis-qorrax','warshadda','bandhig','taariikh-3d','miis-habeen','habeen-buluug','iftiin-oranji','bacaad-buluug','dhoobo-dahab','nalka-gudaha')
SIDE=('red-kinetic','apple-glass','sky-motion','orange-clay','flat-vector','studio-explainer')      # the six in which the speaker stays beside the drawing
class Skill:
    def __init__(s,id,name,fam,font,style='gold',accent=None,look='',good='',run=1,rs=.85,first=1.75,place=None,turn=None,into=None,back=None,colours='',**k):
        """fam: 2D, 2.5D or 3D. run = how many neighbouring pictures may share one place. turn = the turn between two places: (function, seconds).
        into = (function, seconds): the turn between the speaker and a place. colours = what the person's own colours change."""
        s.id,s.name,s.fam,s.font,s.style,s.accent,s.look,s.good,s.run,s.rs,s.first,s.place,s.turn,s.into,s.back,s.colours=id,name,fam,font if isinstance(font,tuple) else (font,font),style,accent,look,good,run,rs,first,place,turn,into,back,colours; s.PICS={}; s.__dict__.update(k)
    def pic(s,use,like='',least=2.5,snd=(),him=False,alone=False,group='',half=None,wide=None,place=None,wet=None,fam=None,live=False,**slots):
        """a kind of picture. use = for which sentences; like = what is seen; least = seconds it needs; snd = its sounds: (slot, sound, delay, dB) or a function (S,p,e,F);
        him = the speaker is in it; half, wide = half its breadth and height on a table (upright, across). slots: name=(default, letters) or name=([defaults],(letters,least,most))"""
        def f(fn): s.PICS[fn.__name__.rstrip('_')]=dict(fn=fn,fam=fam or s.fam,use=use,like=like,least=least,snd=snd,him=him,alone=alone,slots=slots,half=half,wide=wide,group=group,place=place,wet=wet,live=live); return fn
        return f
_L={}
def names(): return [q for q in ORDER+SIDE if os.path.exists(os.path.join(ROOT,q,'skill.py'))]
def find(x):
    """an id, a name as the person says it, or a number 1 to 10"""
    k=re.sub(r'[^a-z0-9]','',str(x).lower()); N=names()
    if k.isdigit() and 1<=int(k)<=len(ORDER) and ORDER[int(k)-1] in N: return ORDER[int(k)-1]
    c=[q for q in N if q.replace('-','')==k] or [q for q in N if k and (k in q.replace('-','') or q.replace('-','') in k)]
    if len(c)==1: return c[0]
    raise SystemExit('"skill": one of '+', '.join(N))
def load(x):
    id=find(x)
    if id not in _L:
        p=os.path.join(ROOT,id,'skill.py'); m=importlib.util.spec_from_file_location('skill_'+id.replace('-','_'),p); q=importlib.util.module_from_spec(m); sys.modules[m.name]=q; m.loader.exec_module(q); q.SK.mod=q; [setattr(q.SK,n,getattr(q,n)) for n in ('table','scene','tone','test') if hasattr(q,n)]; _L[id]=q.SK
    return _L[id]
def own(SK,path):
    """a file of your own beside the plan: it knows everything the skill knows and may add pictures with @pic(...)"""
    g=SK.mod.__dict__; exec(compile(open(path,encoding='utf8').read(),path,'exec'),g)
