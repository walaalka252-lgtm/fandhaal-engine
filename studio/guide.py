"""What Claude reads before it writes a plan: the sentences with their numbers, two designs for this voice, the ready pictures with their words"""
from .plan import *
from .film import Colours
KIND_SAY={'2D':'drawn pictures','2.5D':'things on a table seen from above, real light and shadow','3D':'places in space','2D+3D':'both ways in one film','2.5D+3D':'both ways in one film'}
def _slots(R):
    o=[]
    for k,(v,l) in R['slots'].items():
        if isinstance(v,list): lim=('%d to %d'%(l[1],l[2])+(', %d letters each'%l[0] if l[0]<40 else '')) if not isinstance(l,int) else str(l); o.append('"%s":%s (%s)'%(k,json.dumps(v,ensure_ascii=False),lim))
        else: o.append('"%s":"%s" (%s)'%(k,v,'%d letters'%l if isinstance(l,int) else l))
    return ', '.join(o)
def pictures(fams,him=True):
    PI=load_all(); t=[]
    for n,R in PI.items():
        if R['fam'] not in fams or (R.get('him') and not him): continue
        t.append('%-11s %s.%s\n            %s'%(n,R['use'][0].upper()+R['use'][1:],' Needs %.1f s.'%R['least'],_slots(R) or 'no words'))
    if '3D' in fams: from .goob import THING_SAY; t.append('THINGS for "thing": '+THING_SAY)
    if not him: t.append('(In refs/pictures-….jpg stand also %s: they need the speaker, not for a voice alone.)'%', '.join(n for n,R in PI.items() if R['fam'] in fams and R.get('him')))
    if '2.5D' in fams or '2D' in fams: t.append('PLACES: Somali towns, capitals, countries, Afrika, Aasiya, Yurub, Carabta … by name; any other place as ["name", longitude, latitude].')
    return '\n'.join(t)
def designs(D,k):
    """two designs of this kind that are far from each other, others for every voice"""
    c=D.get('colours','footage'); C=Colours(D['look'],None if c=='footage' else c); sd=seed_of(D); L=list(LETTERS); o=[]
    from .dusha import SKIN_SAY
    try: from .goob import SET_SAY
    except ImportError: SET_SAY={}
    try: from .sawir import TONE_SAY
    except ImportError: TONE_SAY={}
    free=D.get('faceless') and c=='footage'
    sk=[('dek','marmar'),('maro','dek'),('marmar','miis')] if C.light and not free else [('miis','ciid'),('alwaax','miis'),('ciid','alwaax')] if not free else [('dek','ciid'),('alwaax','marmar'),('miis','dek'),('maro','ciid'),('marmar','miis')]
    st=[('muuqaal','geedo'),('geedo','muuqaal')] if C.light and not free else [('habeen','muuqaal'),('muuqaal','habeen'),('habeen','geedo')]
    from .goob import chroma_,_hue
    cold=170<C.h1<320; blue=chroma_(C.second)>.045 and 200<_hue(C.second)<300; tn=[('subax','habeen'),('neon','subax')] if C.light and not free else [('habeen','dab'),('neon','subax'),('dab','habeen'),('subax','neon')] if free else [('neon','habeen'),('habeen','neon')] if cold else ([('dab','habeen'),('habeen','dab'),('neon','habeen')] if blue else [('dab','neon'),('neon','dab')])
    pal=[(['#0B2A4A','#F2B25C','#E9DFC8'],['#4A1F2B','#F0C48A','#D9573F']),(['#0F3D3A','#F4C95D','#EFE3C8'],['#23264F','#F28C5B','#F3E2D0']),(['#3B2A20','#E9B872','#7FA39A'],['#12324F','#8FD3E8','#F4B860']),(['#1E3B2C','#E7C27D','#C8553D'],['#3A1F4D','#F2A65A','#F3E3EE'])][sd%4]
    for i in (0,1):
        q={}; 
        if '2.5D' in k: q['skin']=sk[sd%len(sk)][i]
        if '3D' in k.split('+'): q['set']=st[sd%len(st)][i]
        if '2D' in k.split('+') and TONE_SAY: q['tone']=tn[(sd//3)%len(tn)][i]
        q['letters']=L[(sd+i*3)%len(L)]; q['seed']=1+i
        if free: q['colours']=pal[i]
        o.append((q,' + '.join(x for x in (SKIN_SAY.get(q.get('skin'),''),SET_SAY.get(q.get('set'),''),TONE_SAY.get(q.get('tone'),'')) if x)))
    return o
def fams_of(k): return [q for q in k.split('+')]
def brief(D,path,k):
    W=D['words']; P_=parts(W); him=not D.get('faceless'); n=len(P_); t='SENTENCES (number, seconds, words)\n'+'\n'.join('%3d  %5.1f-%5.1f  %s'%(i+1,q[2],q[3],q[4]) for i,q in enumerate(P_)); vo=os.path.basename(path); dur=D['dur']; t+='\n\nTHE FILM: %.1f s, %s, %s.\n'%(dur,'9:16' if D['size'][1]>D['size'][0] else '16:9','with the speaker: he is full on the film for the first 2 s and wherever no picture stands. Pictures stand on about two thirds of the time: %d to %d pictures'%(max(3,round(dur*.6/4.6)),max(4,round(dur*.78/3.7))) if him else 'faceless: pictures stand from the first to the last second, %d to %d of them; give every sentence to a picture (one picture may have two sentences)'%(max(3,round(dur/6.5)),max(4,round(dur/4.2))))
    if dur>100: t+=' A long film: a picture may stand a second time, with other words and at least a minute later.'
    A,B=designs(D,k); ex=json.dumps({'voice':vo,'design':A[0],'keys':['…'],'pictures':[{'s':'2','pic':'…'}]},ensure_ascii=False)
    t+='\nKIND %s: %s\nTwo designs for this voice. Plan a: "design":%s\n                              %s\n                           Plan b: "design":%s\n                              %s\n'%(k,KIND_SAY[k],json.dumps(A[0],ensure_ascii=False),A[1],json.dumps(B[0],ensure_ascii=False),B[1])
    t+='\nTHE READY PICTURES of this kind, with their words as they are when you leave them out%s\n%s\n'%(' (look at '+', '.join('refs/pictures-%s.jpg'%f for f in fams_of(k))+')',pictures(fams_of(k),him)); t+='\nA PLAN: %s'%ex; return t
