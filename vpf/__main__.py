"""python3 run.py doctor | clean VIDEO SRT | auto VIDEO SRT | scenes | find WORD | check | stills | render | verify"""
import argparse, json, math, os, subprocess, sys, time
VERSION='1.0.0'
def sh(*a): return subprocess.run(a,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
def doctor():
    need=[('numpy','numpy'),('cv2','opencv-python-headless'),('scipy','scipy'),('skia','skia-python'),('uharfbuzz','uharfbuzz'),('pocketsphinx','pocketsphinx')]; bad=[]
    for m,p in need:
        try: __import__(m)
        except Exception:
            print('installing',p); r=sh(sys.executable,'-m','pip','install','-q','--break-system-packages',p)
            if r.returncode: r=sh(sys.executable,'-m','pip','install','-q',p)
            if r.returncode and m!='pocketsphinx': bad.append(p); print(r.stdout[-400:])
    if sh('ffmpeg','-version').returncode: bad.append('ffmpeg')
    if bad: print('MISSING:',', '.join(bad)); return 1
    from . import g
    if g._L is None:
        a=os.path.join(g.AS,'silk'); r=sh('gcc','-O3','-ffast-math','-shared','-fPIC','-o',a+'.so',a+'.c','-lm'); g._L=g._lib(); print('light renderer:','built' if g._L else 'python (slower)')
    print('OK: hal-vpf %s, %d drawings, 8 worlds, %d processors'%(VERSION,len(__import__('vpf.shapes',fromlist=['x']).icons()),os.cpu_count() or 1)); return 0
def load(p): return json.load(open(p,encoding='utf8'))
def save(D,p):
    """the plan stays readable: one beat per line"""
    q=dict(D); parts=q.pop('parts',[]); hid={k:q.pop(k) for k in('words','pauses','cues','look','env') if k in q}; aux=os.path.splitext(p)[0]+'.data.json'; json.dump(hid,open(aux,'w',encoding='utf8'),ensure_ascii=False); L=['{']+[' %s: %s,'%(json.dumps(k),json.dumps(v,ensure_ascii=False)) for k,v in q.items()]+[' "data": %s,'%json.dumps(os.path.basename(aux)),' "parts": [']
    for i,x in enumerate(parts): h={k:v for k,v in x.items() if k!='beats'}; L.append('  {%s, "beats": ['%json.dumps(h,ensure_ascii=False)[1:-1]); L+=['   '+json.dumps(b,ensure_ascii=False)+(',' if j+1<len(x['beats']) else '') for j,b in enumerate(x['beats'])]; L.append('  ]}'+(',' if i+1<len(parts) else ''))
    open(p,'w',encoding='utf8').write('\n'.join(L+[' ]','}'])+'\n')
def plan(p):
    D=load(p); 
    if 'data' in D: D.update(load(os.path.join(os.path.dirname(os.path.abspath(p)),D['data'])))
    fx=D.get('fix') or {}
    for a,b in fx.items():        # words heard wrongly, put right for the screen
        A,B=a.split(),b.split(); from .words import norm; W=D['words']; i=0
        while i<=len(W)-len(A):
            if [norm(w['w']) for w in W[i:i+len(A)]]==[norm(x) for x in A]: t0,t1=W[i]['a'],W[i+len(A)-1]['b']; n=len(B); W[i:i+len(A)]=[dict(w=x,a=round(t0+(t1-t0)*j/n,2),b=round(t0+(t1-t0)*(j+1)/n,2),c=W[i]['c']) for j,x in enumerate(B)]; i+=n
            else: i+=1
    return D
def auto(o):
    from . import look,words as Wo,pace,media,plan as Pl; from .g import np; t=time.time(); base=os.path.dirname(os.path.abspath(o.out)) or '.'; cues=Wo.parse(open(o.srt,encoding='utf8',errors='replace').read()); W,sd=Wo.timed(o.video,cues); D=dict(video=os.path.abspath(o.video),colours=o.colours,captions=True)
    if o.faceless: D.update(faceless=True,dur=round(sd,3),fps=30); m=None; face=None; fmt={'9:16':(1080,1920),'16:9':(1920,1080),'1:1':(1080,1080),'4:5':(1080,1350)}.get(o.format,(1080,1920)); lk=dict(fam=[],lamp=[],Lb=.24,L10=.1,L90=.5,chroma=.0,red=None)
    else:
        i=media.probe(o.video); f=i['fps'] or 30; f=f if f<=30.6 else f/2 if f<=61 else 30; D.update(dur=round(i['dur'],3),fps=round(f,3) if abs(f-round(f))>.01 else int(round(f))); fmt={'9:16':(1080,1920),'16:9':(1920,1080),'1:1':(1080,1080),'4:5':(1080,1350)}.get(o.format) or ((1080,1920) if i['h']>i['w']*1.2 else (1920,1080)); fr=look.grab(o.video); M,face=look.people(fr); lk=look.measure(fr,M); D['face']=[round(v,3) for v in face] if face else None
    if o.faceless and o.colours=='footage':       # no picture to measure: the words choose one of these
        import hashlib; C=['#0A2A4A, #F2B25C','#0C3B33, #F0C767','#2A1238, #FF9E7A','#3A0F14, #F4C38A','#10233B, #6FD0E8','#2B1B10, #F5B45A','#0E3340, #F28B6B','#1C1C3C, #C9A6FF','#143020, #BFE36B','#331326, #F3A6C0']; D['colours']=C[int(hashlib.sha1(' '.join(w['w'] for w in W).encode()).hexdigest()[8:12],16)%len(C)]
    D.update(size=list(fmt),look=lk,words=W,cues=[list(c) for c in cues],pauses=pace.find_pauses(o.video,cues,D['dur']))
    if o.mode: D['mode']=o.mode
    if o.faceless: e=Wo.envelope(Wo.sound(o.video)); D['env']=[round(e(k/25),3) for k in range(int(sd*25)+2)]
    Pl.auto(D,o.world,o.seed); save(D,o.out); P_=look.Pal(lk,None if D['colours']=='footage' else D['colours'],D.get('mode')); P_.swatch(os.path.join(base,'colours.jpg')); print('%s video, %.1f s, %s; world: %s; colours: %s (%s ground)'%(pace.kind(D['dur']).upper(),D['dur'],'%dx%d'%fmt,D['world'],'measured in the footage' if D['colours']=='footage' else D['colours'],P_.mode)); print('words with their times:'); L=[]
    for w in W: L.append('%.2f %s'%(w['a'],w['w']))
    print(' | '.join(L)); print('pauses:',' '.join('%.2f-%.2f%s'%(a,b,'*' if s else '') for a,b,s in D['pauses'])); print('wrote %s (%.0f s). Rewrite its beats, then: check, stills, render'%(o.out,time.time()-t))
def film(o): from .film import Film; return Film(plan(o.plan),os.path.dirname(os.path.abspath(o.plan)) or '.')
def boxes(F,t):
    """texts that touch each other or leave the frame"""
    from .g import G; F.w.log=[]; F.still(t); L=F.w.log; F.w.log=None; o=[]; q=F.part_at(t)
    for a in L:
        if a[1]<18*G.S or a[3]>G.W-18*G.S or a[2]<18*G.S or a[4]>G.H-18*G.S: o.append('"%s" leaves the frame'%a[0])
        if a[5]<27*G.S: o.append('"%s" is small (%d px)'%(a[0],a[5]))
    for i,a in enumerate(L):
        for b in L[i+1:]:
            x=min(a[3],b[3])-max(a[1],b[1]); y=min(a[4],b[4])-max(a[2],b[2])
            if x>6*G.S and y>.30*min(a[4]-a[2],b[4]-b[2]): o.append('"%s" and "%s" overlap'%(a[0],b[0]))
        if q and q.slot:
            s=q.slot; x=min(a[3],s.x1)-max(a[1],s.x); y=min(a[4],s.y1)-max(a[2],s.y)
            if x>10*G.S and y>10*G.S: o.append('"%s" runs into his picture'%a[0])
    return sorted(set(o))
def check(o,quiet=False):
    from . import plan as Pl; D=plan(o.plan); P=Pl.check(D); F=film(o); n=0
    for i,q in enumerate(F.parts):
        for j,b in enumerate(q.beats):
            for t in (b.t0+(b.t1-b.t0)*.62,max(b.t0,b.t1-.12)):
                for m in boxes(F,t): P.append('part %d beat %d (%s, %.1f s): %s'%(i+1,j+1,b.d['scene'],t,m))
    P=list(dict.fromkeys(P)); print('\n'.join('- '+p for p in P) if P else 'plan is good'); return P
def stills(o):
    from .g import cv2,np; F=film(o); ts=[1.2] if not F.faceless else []; os.makedirs(o.out,exist_ok=True)
    for q in F.parts: ts+= [q.t0+.55]+[max(b.t0+.6,b.t1-.15) for b in q.beats]
    ts=[float(x) for x in o.at.split(',')] if o.at else ts; S=[]; w=360 if F.d['size'][1]>F.d['size'][0] else 600
    for t in ts: a=F.still(t); cv2.imwrite(os.path.join(o.out,'%06.2f.jpg'%t),a,[1,92]); a=cv2.resize(a,(w,int(w*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(a,'%.1f'%t,(8,24),0,.7,(0,0,0),4); cv2.putText(a,'%.1f'%t,(8,24),0,.7,(255,255,255),2); S.append(a)
    c=6 if w==360 else 4; S+=[np.zeros_like(S[0])]*((-len(S))%c); cv2.imwrite(os.path.join(o.out,'sheet.jpg'),np.vstack([np.hstack(S[i:i+c]) for i in range(0,len(S),c)]),[1,88]); print('LOOK AT %s/sheet.jpg (%d stills)'%(o.out,len(ts)))
def render(o):
    from .film import segment; import multiprocessing as mp; D=plan(o.plan); base=os.path.dirname(os.path.abspath(o.plan)) or '.'; n=int(round(D['dur']*D['fps'])); wd=os.path.splitext(o.out)[0]+'.work'; os.makedirs(wd,exist_ok=True); st=max(30,int(D['fps']*5)); import hashlib; me=os.path.dirname(os.path.abspath(__file__)); tag=hashlib.sha1(json.dumps(D,sort_keys=True).encode()+b''.join(open(os.path.join(me,x),'rb').read() for x in sorted(os.listdir(me)) if x.endswith('.py'))).hexdigest()[:8]; J=[]
    for i,a in enumerate(range(0,n,st)): p=os.path.join(wd,'%s-%04d.mp4'%(tag,i)); J.append((D,base,a,min(n,a+st),p,o.crf))
    todo=[j for j in J if not os.path.exists(j[4])]; t=time.time(); k=max(1,min(o.jobs or os.cpu_count() or 1,8)); done=len(J)-len(todo); print('%d of %d pieces to render, %d at a time'%(len(todo),len(J),k),flush=True); stop=False
    with mp.get_context('spawn').Pool(k,maxtasksperchild=6) as P:
        R=[]; q=list(todo)
        while q or R:
            while q and len(R)<k and not stop: R.append(P.apply_async(segment,(q.pop(0),)))
            for r in R[:]:
                if r.ready(): r.get(); R.remove(r); done+=1; print('  %d/%d  %.0f s'%(done,len(J),time.time()-t),flush=True)
            if o.budget and time.time()-t>o.budget and q: stop=True
            if stop and not R: break
            time.sleep(.15)
    if done<len(J): print('RESUME: run the same command again (%d of %d pieces ready)'%(done,len(J))); return 0
    ls=os.path.join(wd,'list.txt'); open(ls,'w').write(''.join("file '%s'\n"%os.path.basename(j[4]) for j in J)); src=D['video']; ac=sh('ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=codec_name','-of','csv=p=0',src).stdout.strip(); cmd=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',ls,'-i',src,'-map','0:v','-map','1:a?','-c:v','copy']+(['-c:a','copy'] if ac=='aac' else ['-c:a','aac','-b:a','192k'])+['-movflags','+faststart',o.out]; r=subprocess.run(cmd,stderr=subprocess.PIPE,text=True)
    if r.returncode: print(r.stderr[-600:]); return 1
    print('DONE: %s (%.0f s)'%(o.out,time.time()-t)); return verify(o)
def verify(o):
    """the finished file against the footage: length, frames, sound, flashes, empty frames"""
    from .g import cv2,np; from . import words as Wo; D=plan(o.plan); n=int(round(D['dur']*D['fps'])); c=cv2.VideoCapture(o.out); p=None; d=[]; dark=[]; i=0
    while True:
        ok,f=c.read()
        if not ok: break
        g=cv2.resize(f,(120,int(120*f.shape[0]/f.shape[1])),interpolation=cv2.INTER_AREA).astype(np.float32); d.append(0. if p is None else float(np.abs(g-p).mean())); g.std()<1.2 and dark.append(i); p=g; i+=1
    d=np.array(d); J=[k for k in range(1,len(d)) if d[k]>6 and d[k]>3.0*np.median(d[max(1,k-4):k+5])]; a,b=Wo.sound(D['video']),Wo.sound(o.out); m=min(len(a),len(b)); q=0; lag=0
    if m:      # the same voice, and at the same moment (some footage sound, HE-AAC, is read with an offset of a few hundredths)
        a,b=a[:m].astype(np.float32),b[:m].astype(np.float32); z=1<<int(np.ceil(np.log2(2*m))); x=np.fft.irfft(np.fft.rfft(a,z)*np.conj(np.fft.rfft(b,z)),z); lag=int(np.argmax(np.abs(x))); q=float(np.abs(x[lag])/max(1e-9,float(np.sqrt((a.astype(float)**2).sum()*(b.astype(float)**2).sum())))); lag=(lag-z if lag>z/2 else lag)/Wo.SR
    s=cv2.VideoCapture(D['video']); own=[]      # cuts that were in the footage already
    for k in J:
        s.set(1,max(0,k-1)); u,A=s.read(); v,B=s.read()
        if u and v: A,B=[cv2.resize(w,(120,120),interpolation=cv2.INTER_AREA).astype(np.float32) for w in (A,B)]; own.append(bool(np.abs(A-B).mean()>6))
        else: own.append(False)
    ok_=q>.98 and abs(lag)<.045; print('frames %d of %d %s | sound %s (%.4f) | sudden changes: %s | empty frames: %s'%(i,n,'OK' if abs(i-n)<=1 else 'WRONG',('OK' if abs(lag)<.002 else 'OK, offset %+.0f ms'%(lag*1000)) if ok_ or not m else 'WRONG',q,', '.join('%.2f s%s'%(k/D['fps'],' (a cut of the footage)' if w_ else '') for k,w_ in zip(J,own)) or 'none',', '.join('%.2f'%(k/D['fps']) for k in dark[:6]) or 'none')); return 0
def scenes_():
    from .scenes import SCENES
    for k,f in SCENES.items(): print('%-10s %s'%(k,' '.join((f.__doc__ or '').split())))
def main():
    A=argparse.ArgumentParser(prog='run.py'); S=A.add_subparsers(dest='c',required=True); S.add_parser('doctor'); S.add_parser('scenes'); q=S.add_parser('find'); q.add_argument('word',nargs='+'); q=S.add_parser('clean'); q.add_argument('video'); q.add_argument('srt'); q.add_argument('-o','--out',default='clean.mp4')
    q=S.add_parser('auto'); q.add_argument('video'); q.add_argument('srt'); q.add_argument('-o','--out',default='plan.json'); q.add_argument('--format',default='siiwad'); q.add_argument('--colours',default='footage'); q.add_argument('--world'); q.add_argument('--seed',type=int); q.add_argument('--mode',choices=['dark','light']); q.add_argument('--faceless',action='store_true')
    for n in('check','stills','render','verify'): q=S.add_parser(n); q.add_argument('plan'); q.add_argument('-o','--out',default={'stills':'stills'}.get(n,'final.mp4')); q.add_argument('--at'); q.add_argument('--budget',type=float,default=0); q.add_argument('--jobs',type=int,default=0); q.add_argument('--crf',type=int,default=20)
    o=A.parse_args()
    if o.c=='doctor': return doctor()
    if o.c=='scenes': return scenes_()
    if o.c=='find': from .shapes import find; [print('%s: %s'%(w,', '.join(find(w)))) for w in o.word]; return 0
    if o.c=='clean': from .clean import clean; from .words import parse; clean(o.video,parse(open(o.srt,encoding='utf8',errors='replace').read()),o.out); return 0
    return {'auto':auto,'check':check,'stills':stills,'render':render,'verify':verify}[o.c](o) and 0
if __name__=='__main__': sys.exit(main())
