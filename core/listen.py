"""What is in the footage: the words with their seconds, the pauses, the face, the colours. One film.json for the page."""
import os, re, json, math, hashlib, subprocess, sys
import numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
SIZES={'9:16':(1080,1920),'16:9':(1920,1080)}
def sh(*a): return subprocess.run(a,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
def probe(p):
    r=json.loads(sh('ffprobe','-v','error','-print_format','json','-show_streams','-show_format',p).stdout or '{}'); S=r.get('streams',[])
    v=next((s for s in S if s.get('codec_type')=='video' and not (s.get('disposition') or {}).get('attached_pic') and s.get('codec_name') not in('mjpeg','png')),None); a=any(s.get('codec_type')=='audio' for s in S)
    d=float(r.get('format',{}).get('duration') or 0)
    if not v: return dict(video=False,audio=a,dur=d)
    w,h=int(v['width']),int(v['height']); rot=0
    for q in v.get('side_data_list') or []: rot=int(float(q.get('rotation',rot)))
    rot=int(float((v.get('tags') or {}).get('rotate',rot)))
    if abs(rot)%180==90: w,h=h,w
    n,q=((v.get('avg_frame_rate') or '30/1').split('/')+['1'])[:2]; fr=float(n)/float(q) if float(q or 0) else 30.
    return dict(video=True,audio=a,dur=min(d,float(v.get('duration') or d) or d) or d,w=w,h=h,hdr=v.get('color_transfer') in('arib-std-b67','smpte2084'),codec=v.get('codec_name'),fps=fr)
VF='2'
def vf(I,w,h,fps):
    """the filter that gives every frame its size, its rate and ordinary colours"""
    f=['fps=%g'%fps,'scale=%d:%d:flags=lanczos'%(w,h)]
    if I.get('hdr'):
        if 'zscale' in sh('ffmpeg','-hide_banner','-filters').stdout: f+=['zscale=t=linear:npl=203','format=gbrpf32le','zscale=p=bt709','tonemap=mobius:desat=0','zscale=t=bt709:m=bt709:r=tv','format=yuv420p']
        else: f+=['eq=contrast=1.12:saturation=1.35:gamma=.95']
    return ','.join(f)
def light(video,I,D,out,log):
    """heavy footage of a phone (4K, HDR, HEVC, 60 frames) is made light once, in pieces of 20 seconds: a run that was stopped goes on with the next piece"""
    see=os.path.join(out,'src.mp4'); mark=os.path.join(out,'.src'); sig='%s %d %s'%(os.path.abspath(video),os.path.getsize(video),VF)
    if os.path.exists(see) and os.path.exists(mark) and open(mark).read()==sig: return see
    q=os.path.join(out,'.light'); g=os.path.join(q,'sig')
    if not(os.path.exists(g) and open(g).read()==sig): import shutil; shutil.rmtree(q,ignore_errors=True); os.makedirs(q); open(g,'w').write(sig)
    n=max(1,math.ceil(I['dur']/20-1e-6)); log('making the footage light (%dx%d, %.0f frames a second%s): %d pieces. If this is stopped, run the same command again'%(I['w'],I['h'],I['fps'],', HDR' if I['hdr'] else '',n))
    for k in range(n):
        p=os.path.join(q,'%04d.mp4'%k)
        if os.path.exists(p): continue
        x=sh('ffmpeg','-v','error','-y','-skip_loop_filter','all' if max(I['w'],I['h'])>2000 else 'default','-ss','%d'%(k*20),'-t','20.2','-i',video,'-an','-vf',vf(I,D['sw'],D['sh'],30)+',format=yuv420p','-frames:v','600','-c:v','libx264','-preset','veryfast','-crf','15','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','30000',p+'.part.mp4')
        if x.returncode or not os.path.exists(p+'.part.mp4'): raise SystemExit('ffmpeg cannot read this video: '+x.stderr[-400:])
        os.replace(p+'.part.mp4',p)
    l=os.path.join(q,'l.txt'); open(l,'w').write(''.join("file '%04d.mp4'\n"%k for k in range(n))); x=sh('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',l,'-c','copy',see)
    if x.returncode: raise SystemExit('ffmpeg: '+x.stderr[-400:])
    open(mark,'w').write(sig); import shutil; shutil.rmtree(q,ignore_errors=True); return see
# ---------------------------------------------------------------- colour (oklch)
def lch(rgb):
    x=rgb.astype(np.float64)/255.; x=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
    l=np.cbrt(x@[.4122214708,.5363325363,.0514459929]); m=np.cbrt(x@[.2119034982,.6806995451,.1073969566]); s=np.cbrt(x@[.0883024619,.2817188376,.6299787005])
    L=.2104542553*l+.7936177850*m-.0040720468*s; a=1.9779984951*l-2.4285922050*m+.4505937099*s; b=.0259040371*l+.7827717662*m-.8086757660*s
    return np.stack([L,np.hypot(a,b),np.degrees(np.arctan2(b,a))%360],-1)
NAMES={'madow':'#0B0D12','cad':'#F6F4EF','caddaan':'#F6F4EF','casaan':'#D8362F','cas':'#D8362F','guduud':'#D8362F','buluug':'#1E5FD8','buluuga':'#1E5FD8','cagaar':'#1F9D55','jaalle':'#F4C430','huruud':'#F4C430','dahab':'#D9A441','dahabi':'#D9A441','oranji':'#F0782A','orange':'#F0782A','bunni':'#7A4A28','guwaax':'#7C4DFF','violet':'#7C4DFF','basali':'#7C4DFF','casuus':'#F06CA8','pink':'#F06CA8','cawl':'#7D8590','firfircoon':'#39D98A',
 'black':'#0B0D12','white':'#F6F4EF','red':'#D8362F','blue':'#1E5FD8','green':'#1F9D55','yellow':'#F4C430','gold':'#D9A441','brown':'#7A4A28','purple':'#7C4DFF','grey':'#7D8590','gray':'#7D8590','teal':'#1AA39A','mint':'#36F0C0','cream':'#F3E9D6','navy':'#0E2A47'}
def sent(txt):
    """colours the person sent: hex codes, names (Somali or English), or a picture"""
    txt=txt.strip()
    if os.path.exists(txt):
        im=cv2.cvtColor(cv2.imread(txt),cv2.COLOR_BGR2RGB); im=cv2.resize(im,(160,max(8,160*im.shape[0]//im.shape[1])),interpolation=cv2.INTER_AREA).reshape(-1,3).astype(np.float32)
        _,lb,c=cv2.kmeans(im,5,None,(3,30,.5),3,cv2.KMEANS_PP_CENTERS); n=np.bincount(lb.ravel(),minlength=5); q=lch(c); o=np.argsort(-(n/n.sum())**.5*(.05+q[:,1])); return ['#%02X%02X%02X'%tuple(int(v) for v in c[i]) for i in o]
    o=[]
    for t in re.findall(r'#[0-9A-Fa-f]{6}|#[0-9A-Fa-f]{3}\b|[A-Za-z]+',txt):
        if t[0]=='#': o.append(('#'+''.join(c*2 for c in t[1:]) if len(t)==4 else t).upper())
        elif t.lower() in NAMES: o.append(NAMES[t.lower()])
    if not o: raise SystemExit('No colour in %r. Give hex codes (#0E2A47,#F2C14E), names (buluug, dahab) or a picture.'%txt)
    return o
def colours(frames,masks):
    """hue and strength of the room, the clothes and the lamps, never of the skin"""
    P=[];Wt=[];B=[]
    for f,m in zip(frames,masks):
        s=cv2.resize(f,(160,max(8,160*f.shape[0]//f.shape[1])),interpolation=cv2.INTER_AREA); q=lch(s.reshape(-1,3)); m=cv2.resize(m,(s.shape[1],s.shape[0])).ravel()
        skin=(m>.3)&(q[:,2]>20)&(q[:,2]<85)&(q[:,1]>.02)&(q[:,1]<.17); P.append(q); Wt.append(np.where(skin,0,np.where(m>.5,.5,1.))); B.append(m<.2)
    q=np.concatenate(P); w=np.concatenate(Wt); b=np.concatenate(B); L,C,h=q.T; v=w*np.clip((C-.018)/.05,0,1)*np.clip((L-.12)/.2,0,1); H=np.bincount((h//5).astype(int)%72,v,72); K=np.exp(-(np.arange(-7,8)/2.6)**2); s=np.convolve(np.r_[H[-7:],H,H[:7]],K,'valid'); out=[]
    top=s.max() if len(s) else 0
    while len(out)<3 and s.max()>.10*top and top>w.sum()*.004:
        i=int(np.argmax(s)); c=i*5+2.5; d=np.abs((h-c+180)%360-180)<24; ww=v*d; hh=math.degrees(math.atan2((np.sin(np.radians(h))*ww).sum(),(np.cos(np.radians(h))*ww).sum()))%360; o=np.argsort(C[d]); cs=np.cumsum(ww[d][o]); c85=float(np.interp(.85*cs[-1],cs,C[d][o])); out.append(dict(h=round(hh,1),c=round(c85,3),share=round(float(s[i]/max(1e-9,H.sum()*K.sum())*10),3)))
        for j in range(72):
            if abs((j*5-i*5+180)%360-180)<45: s[j]=0
    Lb=float(np.median(L[b])) if b.any() else .3
    return dict(hues=out,dark=round(Lb,3),chroma=round(float((w*C).sum()/max(1e-9,w.sum())),4))
# ---------------------------------------------------------------- the person
def person(video,I,fps=5.):
    """the face every fifth of a second, smoothed; good moments for a still"""
    from vision import FaceDetector,Segmenter
    w,h=I['w'],I['h']; k=640./max(w,h); sw,sh_=max(2,int(w*k)//2*2),max(2,int(h*k)//2*2); fd=FaceDetector(); sg=Segmenter(sw>sh_)
    p=subprocess.Popen(['ffmpeg','-v','error','-i',video,'-an','-vf',vf(I,sw,sh_,fps),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE); T=[];F=[];keep=[];n=0; last=None
    while True:
        b=p.stdout.read(sw*sh_*3)
        if len(b)<sw*sh_*3: break
        f=np.frombuffer(b,np.uint8).reshape(sh_,sw,3); d=fd.detect(f); g=cv2.cvtColor(f,cv2.COLOR_RGB2GRAY).astype(np.float32); mv=float(np.abs(g-last).mean()) if last is not None else 9.; last=g
        if d: x0,y0,x1,y1=d['box']; e=(d['eyes'][0][1]+d['eyes'][1][1])/2; mo=d['mouth'][1]; F.append((n/fps,(x0+x1)/2/sw,(y0+y1)/2/sh_,(y1-y0)/sh_,d['score'],mv,(mo-e)/max(1.,y1-y0)))
        if n%max(1,int(I['dur']*fps/14))==0: keep.append(f.copy())
        n+=1
    p.stdout.close(); p.wait(); N=max(1,n); M=[sg.alpha(f,temporal=False,work=270) for f in keep]; col=colours(keep,M)
    if len(F)<max(3,N*.12): return dict(face=None,colours=col,n=N)
    A=np.array(F); t=np.arange(0,I['dur']+.2,.2); hgt=float(np.median(A[:,3])); s=1.0; g=np.exp(-((t[:,None]-A[None,:,0])/s)**2/2)+1e-9; g/=g.sum(1,keepdims=True); X=g@A[:,1]; Y=g@A[:,2]
    q=A[:,4]-A[:,5]/12-np.abs(A[:,6]-np.median(A[:,6]))*3; st=[]      # sure of the face, little motion, a quiet mouth
    for i in np.argsort(-q):
        if all(abs(A[i,0]-u)>max(.7,I['dur']/16) for u in st): st.append(round(float(A[i,0]),2))
        if len(st)==10: break
    m=np.mean([cv2.resize(x,(64,64)) for x in M],0); fx,fy=float(np.median(A[:,1])),float(np.median(A[:,2])); body=float((m[int(min(63,(fy+hgt*.9)*64)):]>.5).mean()) if fy+hgt<.98 else 0.
    return dict(face=dict(dt=.2,x=[round(float(v),4) for v in X],y=[round(float(v),4) for v in Y],h=round(hgt,4)),stills=st,colours=col,body=round(body,3),n=N)
def sentences(W):
    """[(first word, last word)] at full stops and pauses"""
    o=[];a=0
    for i,w in enumerate(W):
        gap=W[i+1]['a']-w['b'] if i+1<len(W) else 9.; n=i-a+1
        if gap>9-1e-6 or re.search(r'[.!?…]$',w['w']) or (gap>.42 and n>2) or (n>=11 and (gap>.16 or re.search(r'[,;:]$',w['w']))) or n>=16: o.append((a,i)); a=i+1
    return o
def listen(video,srt,out,fmt,cols,name=None,machine=1,log=print):
    import words as Wd; I=probe(video)
    if not I['audio']: raise SystemExit('There is no voice in '+video)
    if fmt not in SIZES: raise SystemExit('--format 9:16 or 16:9 (ASK the person first)')
    W,H=SIZES[fmt]; os.makedirs(out,exist_ok=True); cues=Wd.parse(open(srt,encoding='utf8',errors='replace').read())
    if not cues: raise SystemExit('No lines found in '+srt)
    ws,dur=Wd.timed(video,cues,log); dur=min(dur,I['dur'] or dur); ws=[w for w in ws if w['a']<dur-.05]; cnt={}
    for w in ws: cnt[Wd.norm(w['w'])]=cnt.get(Wd.norm(w['w']),0)+1
    D=dict(v=1,machine=machine,name=name or os.path.basename(out),video=os.path.abspath(video),srt=os.path.abspath(srt),format=fmt,W=W,H=H,fps=30,dur=round(dur,3),nf=int(dur*30),hdr=bool(I.get('hdr')))
    D['words']=[[w['w'],w['a'],w['b'],round(Wd.weight(w['w'],cnt),2)] for w in ws]; D['sentences']=sentences(ws)
    if I['video']:
        k=min(1.,1920./max(I['w'],I['h'])); D['sw'],D['sh']=int(I['w']*k)//2*2,int(I['h']*k)//2*2; see=video
        if I['hdr'] or I['codec']!='h264' or max(I['w'],I['h'])>1920 or I['fps']>31:      # heavy footage of a phone: once made light, then everything is quick
            see=light(video,I,D,out,log)
            I=dict(I,w=D['sw'],h=D['sh'],hdr=False); D['hdr']=False; D['src']=os.path.abspath(see)
        log('looking at the face and the colours …'); q=person(see,I); D.update(face=q['face'],stills=q.get('stills',[]),col=q['colours'],body=q.get('body',0))
    if machine==3 and (not I['video'] or not D.get('face')): raise SystemExit('NO PERSON  machine 3 lives from the one who speaks: his words stand on him and behind him. Tell the person: "Mashiin 3 wuxuu u baahan yahay muuqaal qofka hadlaya uu ka muuqdo. Codka keligiis waxaan ku samayn karaa Mashiin 1, 2, 4 ama 5: midkee?"')
    if not I['video'] or not D.get('face'): D['faceless']=True; D.setdefault('col',dict(hues=[],dark=.2,chroma=0)); D['face']=None; D['stills']=[]
    if machine==1 and fmt=='16:9': D['wide']=1; D['rate']=60 if dur<=150 else 30
    if machine==1 and fmt=='9:16' and D.get('face'): D['lit']=1; D['rate']=60 if dur<=100 else 30
    D['user']=sent(cols) if cols and cols not in('video','muuqaal','footage') else []; D['seed']=int(hashlib.sha1((' '.join(w['w'] for w in ws)+'%d'%machine).encode()).hexdigest()[:7],16)
    if machine in (2,4) and D.get('face'): D['lit']={2:'film',4:'plain'}[machine]; D['rate']=60 if dur<=100 else 30
    if machine==2 and D['user']: U=[lch(np.array([[int(c[i:i+2],16) for i in (1,3,5)]]))[0] for c in D['user']]; U=[u for u in U if u[1]>.04]; D['hue']=round(float(U[0][2]),1) if U else 196.
    if machine in (3,5) and D.get('face'):      # a room of one colour: the one that was sent, or the one of the footage that lies nearest to the look
        t={3:42.,5:24.}[machine]; U=[lch(np.array([[int(c[i:i+2],16) for i in (1,3,5)]]))[0] for c in D['user']]; U=[u for u in U if u[1]>.04]; hd=lambda a,b:abs((a-b+180)%360-180); F=sorted((q['h'] for q in D['col']['hues']),key=lambda h:hd(h,t)); D['hue']=round(float(U[0][2]) if U else t+(((F[0]-t+180)%360-180)*{3:.30,5:.12}[machine] if F and hd(F[0],t)<50 else 0),1); D['lit']='room'; D['room']={3:(.30,1.,1.),5:(.14,.60,1.)}[machine]; D['rate']=60 if dur<=100 else 30
    json.dump(D,open(os.path.join(out,'film.json'),'w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); return D
def show(D):
    """the text for the one who writes the plan: every sentence with its seconds, every word with its number"""
    W=D['words']; o=['FILM  %s  %.1f s  %s  machine %d%s'%(D['format'],D['dur'],'%d sentences'%len(D['sentences']),D['machine'],'  ONLY A VOICE' if D.get('faceless') else '')]
    for a,b in D['sentences']: o.append('%6.2f-%6.2f  '%(W[a][1],W[b][2])+' '.join('%d:%s'%(i,W[i][0]) for i in range(a,b+1)))
    return '\n'.join(o)
