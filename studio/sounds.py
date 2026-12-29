"""The sounds of a film: every kind of picture names its own (see the skill), and when they are heard. e = the seconds of the events of a picture"""
def sounds(S,M):
    F=M.F; E=F.events(); T25=F.fam=='2.5D'
    for p in F.pics:
        e=E.get(str(p.i),{}); q=p.R.get('snd') or ()
        if T25 and p.t0>.3: S.air(p.t0+.05,p.t0+1.55,db=-9.)
        try:
            if callable(q): q(S,p,e,F); continue
            for k,name,d,db in q:
                v=e.get(k)
                if v is None: v=p.t0+1.1 if k in('*','start') else None
                if v is None: continue
                n=p.o.get(k); L=v if isinstance(v,list) else [v]
                for i,t in enumerate(L):
                    if t+d>=F.dur-.2: continue
                    x=n[i] if isinstance(n,list) and i<len(n) else n
                    if name.startswith('writing') and 'tick' not in name: S(name,t+d,db=db,cut=min(1.5,.35+.09*len(str(x or 'erey'))))
                    elif name.startswith('time-clock'): S(name,t+d,db=db,cut=1.8)
                    else: S(name,t+d,db=db)
        except (KeyError,TypeError,IndexError) as x: print('no sound for %s: %s'%(p.n,x))
