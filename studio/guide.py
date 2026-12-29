"""What Claude reads before it writes a plan: the sentences with their numbers and seconds, the look of the skill, its kinds of pictures with their words"""
from .plan import *
def _slots(R):
    o=[]
    for k,(v,l) in R['slots'].items():
        if isinstance(v,list): lim=('%d to %d'%(l[1],l[2])+(', %d letters each'%l[0] if l[0]<40 else '')) if not isinstance(l,int) else str(l); o.append('"%s":%s (%s)'%(k,json.dumps(v,ensure_ascii=False),lim))
        else: o.append('"%s":"%s" (%s)'%(k,v,'%d letters'%l if isinstance(l,int) else l))
    return ', '.join(o)
def pictures(SK,him=True):
    t=[]
    for n,R in SK.PICS.items():
        if R.get('him') and not him: continue
        t.append('%-11s %s.\n            SEEN: %s.%s%s\n            %s'%(n,R['use'][0].upper()+R['use'][1:],R['like'],' Needs %.1f s.'%R['least'],' With the speaker.' if R['him'] else '',_slots(R) or 'no words'))
    if getattr(SK,'more',''): t.append(SK.more)
    if not him: t.append('(On the sheet refs.jpg stand also %s: they need the speaker.)'%', '.join(n for n,R in SK.PICS.items() if R.get('him')))
    return '\n'.join(t)
def brief(D,path,SK):
    W=D['words']; P_=parts(W); him=not D.get('faceless'); vo=os.path.basename(path); dur=D['dur']; tall=D['size'][1]>D['size'][0]
    t='SKILL %s (%s)\nLOOK, the same in every film: %s\nCOLOURS: %s\nGOOD FOR: %s\n'%(SK.name,SK.id,SK.look,SK.colours,SK.good)
    t+='\nSENTENCES (number, seconds, words)\n'+'\n'.join('%3d  %5.1f-%5.1f  %s'%(i+1,q[2],q[3],q[4]) for i,q in enumerate(P_))
    t+='\n\nTHE FILM: %.1f s, %s, %s.\n'%(dur,'9:16' if tall else '16:9','with the speaker: he is full on the film for the first 2 s and wherever no picture stands. Pictures stand on about two thirds of the time: %d to %d pictures; he should come back every 8 to 10 s'%(max(2,round(dur*.6/4.6)),max(3,round(dur*.78/3.7))) if him else 'faceless: pictures stand from the first to the last second, %d to %d of them; give every sentence to a picture (one picture may have two sentences)'%(max(2,round(dur/6.)),max(3,round(dur/4.))))
    if dur>70: t+='A long film: a kind of picture may stand a second time, with other words and at least 35 s later.\n'
    t+='\nTHE PICTURES of this skill, with their words as they are when you leave them out (LOOK AT skills/%s/refs%s.jpg)\n%s\n'%(SK.id,'' if tall else '-wide',pictures(SK,him))
    ex=json.dumps({'voice':vo,'skill':SK.id,'design':{'seed':1},'keys':['…'],'pictures':[{'s':'1' if not him else '2','pic':'…'}]},ensure_ascii=False); return t+'\nA PLAN: %s'%ex
