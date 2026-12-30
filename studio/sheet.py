"""python3 -m studio.sheet SKILL OUT.jpg [9:16|16:9] [names …] [--at .6 .93] [--voice FILE.mp4] : every kind of picture of a skill, drawn once.
For the ones who build and check the skills; the sheets skills/<id>/refs.jpg are made with it. A made-up voice of seven seconds stands behind each picture."""
import sys,os,json,tempfile,re
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(HERE))
LOOK={'fam':[],'lamp':[],'Lb':.24,'L10':.1,'L90':.5,'chroma':0.,'red':None}
def voice(d,tall,face,dur=7.,words=None,name='my.json'):
    """a made-up voice: words of .4 s"""
    W=words or [{'w':'erey%d'%i+('.' if i==13 else ''),'a':.35+i*.42,'b':.35+i*.42+.36,'c':0} for i in range(int((dur-1.)/.42))]; D=dict(video=face or '',colours='footage',dur=dur,fps=30,size=[1080,1920] if tall else [1920,1080],seed=0,words=W,pauses=[],cues=[],look=LOOK,env=[0.]*int(dur*30))
    if not face: D['faceless']=True
    else: D['face']=[.35,.17,.65,.52] if tall else [.43,.14,.57,.46]
    p=os.path.join(d,name); json.dump(D,open(p,'w')); return p
def one(a):
    try: return one_(a)
    except (Exception,SystemExit) as e:
        import traceback,numpy as np; L=[q for q in traceback.format_exc().split('\n') if 'line ' in q and ('skills' in q or 'studio' in q)]; sk,n,tall,at,*_=a; return n,[np.zeros((1920,1080,3) if tall else (1080,1920,3),np.uint8) for _ in at],['ERROR %s: %s | %s'%(type(e).__name__,str(e)[:160],' < '.join(re.sub(r'.*/(\w[\w.-]*)", line (\d+), in (\w+)',r'\1:\2 \3',q.strip()) for q in L[-3:][::-1]))]
def one_(a):
    sk,n,tall,at,rs,face,over,seed=a; import cv2; cv2.setNumThreads(1); from roll import load
    from studio.skill import load as L; R=L(sk).PICS[n]
    with tempfile.TemporaryDirectory() as d:
        voice(d,tall,face if (R['him'] or over.get('_face')) else None,max(7.,R['least']+3.)); o={k:v for k,v in over.items() if k[0]!='_'}; P=dict(voice='my.json',skill=sk,design=dict(over.get('_design') or {},seed=seed),keys=[],pictures=[dict(s='1-%d'%over.get('_to',2),pic=n,**o)]); p=os.path.join(d,'a.json'); json.dump(P,open(p,'w'),ensure_ascii=False)
        try: F=load(p).F
        except SystemExit:
            P['pictures'][0]['s']='1'; json.dump(P,open(p,'w'),ensure_ascii=False); F=load(p).F
        if rs: F.rs=rs
        q=F.pics[0]; o=[]; F.CAPS=[[(w,0.,F.dur,i==2) for i,w in enumerate(('halkan waa sadarka' if tall else 'halkan waa sadarka qoraalka oo dhan').split())]] if over.get('_subs') else []; F._win=None
        for k in at: t=q.t0+k*(q.end-q.t0); o.append(F.frame(int(round(t*F.fps))))
        return n,o,F.warn
def main():
    import cv2,numpy as np; from multiprocessing import get_context; a=sys.argv[1:]; opt=lambda k,n:[a.pop(a.index(k)+1) for _ in range(n)]+([a.remove(k)] and []) if k in a else None
    at=opt('--at',2); face=opt('--voice',1); rs=opt('--rs',1); seed=opt('--seed',1); w=opt('--w',1); sp='--speaker' in a; sp and a.remove('--speaker'); su='--subs' in a; su and a.remove('--subs'); sk,out=a[:2]; tall='16:9' not in a; N=[x for x in a[2:] if ':' not in x]; at=[float(x) for x in at] if at else [.60,.94]; from studio.skill import load as L; from studio.skill import find
    sk=find(sk); S=L(sk); N=N or list(S.PICS); face=face[0] if face else os.path.join(os.path.dirname(HERE),'assets','stand','tall.mp4' if tall else 'wide.mp4'); N=[n for n in N if not S.PICS[n]['him'] or os.path.exists(face)]
    with get_context('spawn').Pool(max(1,min(2,os.cpu_count() or 1,int(os.sysconf('SC_AVPHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')/1.8e9))),maxtasksperchild=4) as P: O=P.map(one,[(sk,n,tall,at,float(rs[0]) if rs else None,face,dict(**(dict(_face=1) if sp else {}),**(dict(_subs=1) if su else {})),int(seed[0]) if seed else 1) for n in N],chunksize=1)
    w=int(w[0]) if w else (270 if tall else 480); h=int(w*(1920/1080 if tall else 1080/1920)); C=[]
    for n,f,wr in O:
        q=np.hstack([cv2.resize(x,(w,h),interpolation=cv2.INTER_AREA) for x in f]); b=np.full((26,q.shape[1],3),24,np.uint8); cv2.putText(b,n,(8,18),0,.52,(235,235,235),1,cv2.LINE_AA); C.append(np.vstack([b,q])); [print('%s: %s'%(n,x)) for x in wr]
    c=4 if tall else 2; C+=[np.zeros_like(C[0])]*((-len(C))%c); cv2.imwrite(out,np.vstack([np.hstack(C[i:i+c]) for i in range(0,len(C),c)]),[1,86]); print('LOOK AT',out)
if __name__=='__main__': main()
