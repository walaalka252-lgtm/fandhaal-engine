"""python3 srt.py FILM.py OUT.srt: every word of the film as a subtitle file, in the same lines as in the picture (short lines are joined)"""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
def cues(F,wide=44,least=1.1):
    o=[]; i=0
    for ln in F.SPEC:
        T=[]; a=F.words[i]['a']
        for k in ln.split():
            n=1
            if '*' in k: k,n=k.split('*'); n=int(n)
            T.append(k.replace('_','').replace('[','').replace(']','').replace('~',' ')); i+=n
        b=F.words[i-1]['b']; t=' '.join(T)
        if o and (b-o[-1][0]<5.2) and len(o[-1][2])+1+len(t)<=wide and o[-1][2][-1] not in '.?!' and a-o[-1][1]<.55 and (o[-1][1]-o[-1][0]<1.7 or b-a<least): o[-1][1]=b; o[-1][2]+=' '+t
        else: o.append([a,b,t])
    for p,q in zip(o,o[1:]): p[1]=min(max(p[1]+.12,p[0]+least),q[0]-.02)
    return o
def write(F,p):
    f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000); open(p,'w',encoding='utf8').write('\n'.join('%d\n%s --> %s\n%s\n'%(i+1,f(a),f(b),t) for i,(a,b,t) in enumerate(cues(F))))
if __name__=='__main__':
    from roll import load
    write(load(sys.argv[1]).F,sys.argv[2]); print(open(sys.argv[2],encoding='utf8').read())
