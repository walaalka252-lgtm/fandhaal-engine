"""Light sounds under the voice: each belongs to something seen and lands on its frame. The voice stays as it is. No music."""
import os, sys, json, math
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
# how loud each sound is against the kit (dB) and how much of it is heard (seconds)
LEVEL=dict(air=-3,**{'data-run':-7,'pop-soft':-3,'pop-small':-4,'card-slide':-3,'tick':-3,'pencil-line':-4,'pen-draw':-6,'mark':-3,'paper':-2,'tape':-5,'page':-4,'tear':-7,'glow':-6,'stamp':-1,'thud':-2,'type':-7,'clock':-9,'coins':-6,'coin':-6,'scan':-9,'ring':-8,'whoosh':-5,'swish':-3})
def mix(D,events,out,log=print):
    import soundkit as K, soundfile as sf
    from scipy import signal
    v=K.voice_of(D['video']); n=int(D['dur']*K.SR); v=np.vstack([v,np.zeros((max(0,n-len(v)),2),np.float32)])[:n]; L0=K.lufs(v); mute=not np.isfinite(L0) or L0<-50; S=K.Sound(D['dur'],-15. if mute else L0,D['W'],seed=D['seed']%9999); N=json.load(open(os.path.join(K.KIT,'sounds.json'),encoding='utf8'))['names']; last={}; used=0
    for t,name,db,x,rate in sorted(events):
        ids=N.get(name)
        if t<.05 or t>D['dur']-.15 or not ids: continue
        if t-last.get(name,-9)<.09 or sum(1 for q in last.values() if t-q<.05)>1: continue      # never two at once, never a rattle
        last[name]=t; g=LEVEL.get(name,-3)+db; X=None if x is None else max(0,min(D['W'],x))
        if name=='air': d=max(.7,min(1.5,rate*1.35)); S.air(max(0,t-d*.45),t+d*.55,db=g); used+=1; continue
        i=ids[int(S.r.randint(0,len(ids)))]; S(i,t,db=g,x=X,rate=rate*(1+(S.r.rand()-.5)*.07),heavy=True); used+=1
    y=S.layer(v); z=v+y; sf.write(out,np.clip(z,-1,1),K.SR,subtype='FLOAT'); Lv,Ly=K.lufs(v),K.lufs(y); log('sounds: %d, %s'%(used,'the source itself has no sound: the effects stand alone' if mute else '%.0f dB under the voice'%(Lv-Ly))); return out
