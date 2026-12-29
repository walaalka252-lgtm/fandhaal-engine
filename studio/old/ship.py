from .vp import *
LSHIP=269.0
def _sheer(x):   # top of dark hull (m above waterline), x from stern
    return 12.4+3.3*((x-118)/150.0)**2*(1.0 if x>118 else .62)
def hull_path():
    p=skia.Path()
    # keel aft -> forefoot -> stem -> forecastle -> well -> mid sheer -> aft well -> poop -> counter stern
    p.moveTo(17,-10.5); p.lineTo(252,-10.5); p.cubicTo(259,-10.5,264.5,-8.5,266.2,-3); p.cubicTo(267.2,1,268.4,9,269,18.9)
    p.cubicTo(252,17.6,238,17.0,223.5,16.6); p.lineTo(223,_sheer(223)-1.6)
    p.cubicTo(216,_sheer(216)-1.9,211,_sheer(211)-1.7,207.5,_sheer(207)-1.5); p.lineTo(207,_sheer(207))
    for x in range(205,50,-6): p.lineTo(x,_sheer(x))
    p.lineTo(50,_sheer(50)); p.lineTo(49.5,_sheer(49)-1.5); p.lineTo(34,_sheer(34)-1.3); p.lineTo(33.5,15.6)
    p.cubicTo(20,16.0,9,16.5,.2,17.2); p.cubicTo(-.6,13.5,.6,10.5,3.4,8.0); p.cubicTo(6.5,5.4,10.5,3.4,12.6,.2); p.cubicTo(14.0,-3,14.6,-7,17,-10.5); p.close()
    return p
FUN=[82.,117.,152.5,187.]   # centres (4th … 1st), base y=20.6
def funnel(x,y0=20.4,y1=42.6,w=7.3,rake=.166):
    p=skia.Path(); dx=-(y1-y0)*rake; b=w/2
    p.moveTo(x-b,y0); p.lineTo(x-b+dx,y1); p.cubicTo(x-b+dx+1.2,y1+.75,x+b+dx-1.2,y1+.75,x+b+dx,y1); p.lineTo(x+b,y0); p.close(); return p
def funband(x,ya,yb,y0=20.4,w=7.3,rake=.166):
    b=w/2; f=lambda y:-(y-y0)*rake
    return poly([(x-b+f(ya),ya),(x-b+f(yb),yb),(x+b+f(yb),yb),(x+b+f(ya),ya)],True)
def draw_ship(S=12.0,pad=(14,10,66,14),lit=1.0,style='night',seed=3,under=True):
    """returns BGRA premultiplied array, (x0,y0) pixel of stern/waterline. pad: left,right,top,bottom in metres"""
    l,r,t,b=pad; w=int((LSHIP+l+r)*S); h=int((t+b)*S); a,s,cv=surf(w,h)
    cv.translate(l*S,t*S); cv.scale(S,-S); R=np.random.RandomState(seed); px=1/S
    ink=style=='ink'
    HP=hull_path()
    # ---- masts & rigging (behind)
    rk=.11; fm=(227,14.5,60); mm=(46,12,58)
    top=lambda m:(m[0]-(m[2]-m[1])*rk,m[2])
    rc='#2B2350' if ink else '#8F86D6'; ra=.9 if ink else .55
    wl=max(.06,.75*px)
    for (x,y,c,q) in [(top(fm)[0]+3.4,44,*(top(mm)[0]+2.4,42))]: pass
    F,M=top(fm),top(mm)
    for d in (0,1.1): cv.drawPath(spline([(F[0]+.6,F[1]-5-d),((F[0]+M[0])/2,(F[1]+M[1])/2-9-d),(M[0]+.6,M[1]-5-d)]),stroke(rc,wl,ra*.6))
    for q in [(266,19),(250,17.4)]: cv.drawLine(F[0]+.4,F[1]-8,q[0],q[1],stroke(rc,wl,ra*.7))
    for q in [(214,14),(206,21.5),(199,21.5)]: cv.drawLine(F[0]+1.2,F[1]-14,q[0],q[1],stroke(rc,wl,ra*.6))
    for q in [(4,17),(18,16)]: cv.drawLine(M[0]+.4,M[1]-7,q[0],q[1],stroke(rc,wl,ra*.7))
    for q in [(58,16),(66,19)]: cv.drawLine(M[0]+1,M[1]-12,q[0],q[1],stroke(rc,wl,ra*.6))
    for m in (fm,mm):
        tp=top(m); mp=poly([(m[0]-.55,m[1]),(tp[0]-.16,tp[1]),(tp[0]+.16,tp[1]),(m[0]+.55,m[1])],True)
        cv.drawPath(mp,fill('#2B2350' if ink else '#6E5A8E')); 
        if not ink: cv.drawLine(m[0]+.35,m[1],tp[0]+.1,tp[1],stroke('#CFC4FF',max(.12,px*.8),.7))
    cn=(m0:=fm)[0]-(33-14.5)*rk
    cv.drawRoundRect(skia.Rect.MakeLTRB(cn-1.0,31.5,cn+1.0,34),.3,.3,fill('#2B2350' if ink else '#8E7FC0'))   # crow's nest
    # ---- funnels
    for i,x in enumerate(FUN):
        fp=funnel(x)
        if ink:
            cv.drawPath(fp,fill('#F1E7D0')); cv.drawPath(fp,stroke('#2B2350',max(.14,px)))
            for k in np.linspace(-.42,.30,9)**1: 
                cv.drawLine(x+k*7.3,20.6,x+k*7.3-(38-20.6)*.166,38,stroke('#2B2350',.12,.25+.5*max(0,-k)))
            cv.drawPath(funband(x,38,42.6),fill('#2B2350'))
        else:
            cv.drawPath(fp,skia.Paint(AntiAlias=True,Shader=lin((x-3.8,20),(x+3.8,20),['#3E2230','#B06B3C','#F0B06A','#9B5B3A','#3C2032'],[0,.3,.55,.8,1])))
            cv.drawPath(fp,skia.Paint(AntiAlias=True,Shader=lin((x,20),(x,39),[('#0B0820',.0),('#0B0820',.38)])))
            cv.drawPath(funband(x,37.6,42.75),skia.Paint(AntiAlias=True,Shader=lin((x-7,40),(x+1,40),['#07060B','#2A2350','#0B0916'],[0,.62,1])))
            cv.drawLine(x-3.65-3.7,42.7,x+3.65-3.7,42.7,stroke('#A99AF5',max(.16,px),.8))
            for ys in (25.5,31): cv.drawPath(funband(x,ys,ys+.22),fill('#1B1030',.5))
        for sx in (-1,1):     # guy wires
            for k,yy in ((1,35),(2,28)): cv.drawLine(x+sx*3.6-(yy-20.4)*.166,yy,x+sx*(6.8+k*1.6),20.6,stroke(rc,wl*.8,ra*.45))
        cv.drawLine(x+3.0-1.2,22,x+3.0-3.4,41.5,stroke('#2B2350' if ink else '#D9A46B',.2,.6))
    # ---- superstructure
    def slab(x0,x1,y0,y1,c0,c1,off=0):
        p=skia.Path(); xs=np.linspace(x0,x1,24); sh=lambda x:_sheer(x)-12.4
        p.moveTo(x0,y0+sh(x0)*off); 
        for x in xs: p.lineTo(x,y1+sh(x)*off)
        for x in xs[::-1]: p.lineTo(x,y0+sh(x)*off)
        p.close()
        if ink: cv.drawPath(p,fill('#F6EEDB')); cv.drawPath(p,stroke('#2B2350',max(.12,px*.8)))
        else: cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((0,y1),(0,y0),[c0,c1])))
        return p
    A_=('#A79CE6','#463C86'); 
    slab(66,205.5,18.6,20.9,'#8478C4','#322A66',.9)        # boat deck houses
    slab(170,204,20.7,23.2,'#9A8EDB','#3E3478',.9)         # officers' quarters
    slab(196,206.8,21.0,24.0,'#B4A9F0','#4C4192',.9)       # bridge
    slab(140,164,20.6,22.4,'#7C70BC','#322A66',.9); slab(104,130,20.6,22.2,'#7C70BC','#322A66',.9); slab(70,94,20.6,22.2,'#7C70BC','#322A66',.9)
    slab(55,206.5,15.6,18.7,*A_,1); slab(50.5,207.5,12.2,15.7,'#9287D4','#3A3174',1)
    lc=('#2B2350' if ink else '#E9E2FF')
    for yy,x0,x1 in ((18.7,55,207),(15.7,50.5,207.5),(20.9,66,205)):
        q=poly([(x,yy+(_sheer(x)-12.4)*(1 if yy<20 else .9)) for x in np.linspace(x0,x1,30)]); cv.drawPath(q,stroke(lc,max(.16,px*.8),.85 if not ink else .9))
    # ---- hull
    if ink:
        cv.drawPath(HP,fill('#F1E7D0')); cv.save(); cv.clipPath(HP,True)
        for k in range(-11,20): 
            yy=k*.82; dens=.5+.5*clamp((9-yy)/16)
            cv.drawPath(poly([(x,yy+(_sheer(x)-12.4)*.75*clamp((yy+6)/16)) for x in range(-2,272,6)]),stroke('#2B2350',.12+.30*dens))
        cv.restore(); cv.drawPath(HP,stroke('#2B2350',max(.2,px*1.2)))
    else:
        cv.drawPath(HP,skia.Paint(AntiAlias=True,Shader=lin((0,18),(0,-10.5),['#2C2558','#171233','#0C0A1C','#1B0D22'],[0,.35,.66,1])))
        cv.save(); cv.clipPath(HP,True)
        cv.drawPath(poly([(x,_sheer(x)*.0+0) for x in (-5,275)]),stroke('#6A2B3C',.4,.7))
        for yy in (2.2,5,7.8,10.4): cv.drawPath(poly([(x,yy+(_sheer(x)-12.4)*.8) for x in range(-2,272,8)]),stroke('#5A50A0',.07,.35))
        cv.restore()
        cv.drawPath(HP,stroke('#7D6FE0',max(.12,px*.7),.55))
        for off,c,wd,al in ((.0,'#F3EBFF',.28,.9),(-.75,'#E8B261',.16,.9)):   # white rail line, gold sheer stripe
            for x0,x1,f in ((50,207,0),(34,49.5,-1.35),(207.5,223,-1.75)):
                cv.drawPath(poly([(x,_sheer(x)+f+off) for x in np.linspace(x0,x1,20)]),stroke(c,max(wd,px*.7),al*.8))
        cv.drawPath(spline([(223.5,16.5),(240,17.0),(256,17.9),(268.6,18.8)]),stroke('#F3EBFF',max(.28,px*.7),.75)); cv.drawPath(spline([(33.5,15.5),(20,15.9),(9,16.4),(.4,17.1)]),stroke('#F3EBFF',max(.28,px*.7),.75))
        cv.drawPath(spline([(223.5,15.7),(240,16.2),(256,17.1),(268.4,18.0)]),stroke('#E8B261',max(.16,px*.6),.75)); cv.drawPath(spline([(33.5,14.7),(20,15.1),(9,15.6),(.6,16.3)]),stroke('#E8B261',max(.16,px*.6),.75))
    # ---- lifeboats
    for g in ((70,4),(166,4)):
        for k in range(g[1]):
            x=g[0]+k*9.6; y=20.9+(_sheer(x)-12.4)*.9
            bp=skia.Path(); bp.moveTo(x,y+1.7); bp.quadTo(x+.5,y+.1,x+2,y); bp.lineTo(x+6.6,y); bp.quadTo(x+8.1,y+.1,x+8.6,y+1.8); bp.quadTo(x+4.3,y+1.2,x,y+1.7); bp.close()
            cv.drawPath(bp,fill('#FBF5E6' if ink else '#CFC6FA')); cv.drawPath(bp,stroke('#2B2350',max(.1,px*.6),.9 if ink else .5))
            for q in (1.2,7.4): cv.drawPath(spline([(x+q,y-1),(x+q,y+2.4),(x+q+.7,y+3.2)]),stroke('#2B2350' if ink else '#B9AEF2',.16,.9))
    # ---- windows
    wc='#2B2350' if ink else '#FFD79A'
    lights=[]
    def win(x,y,w_,h_,on=.8,round_=False):
        o=R.rand()<on
        if ink: 
            c=fill('#2B2350',.9 if o else .55)
        else: c=fill(cmix('#FFC674','#FFF0CF',R.rand())) if o and lit else fill('#120E28',.85)
        if round_: cv.drawCircle(x,y,w_/2,c)
        else: cv.drawRect(skia.Rect.MakeXYWH(x-w_/2,y-h_/2,w_,h_),c)
        if o: lights.append((x,y,w_*h_))
    sh=lambda x:_sheer(x)-12.4
    for x in np.arange(130,203,1.55): win(x,17.2+sh(x),1.05,1.35,.93)
    for x in np.arange(58,128,3.1): win(x,17.05+sh(x),2.55,1.7,.96)
    for x in np.arange(54,205,2.05): win(x,13.9+sh(x),.95 if int(x)%3 else 1.35,1.15,.84)
    for x in np.arange(173,203,2.2): win(x,22.0+sh(x)*.9,.9,.8,.6)
    for x in np.arange(197.5,206,1.25): win(x,22.9+sh(x)*.9,.85,1.0,.9)
    for x in list(np.arange(107,129,2.4))+list(np.arange(143,163,2.4))+list(np.arange(73,93,2.4)): win(x,21.4+sh(x)*.9,.9,.7,.7)
    for yy,x0,x1,st,on in ((10.2,24,252,2.35,.86),(7.4,30,247,2.9,.76),(4.7,40,240,3.5,.68),(2.3,64,226,4.6,.5)):
        for x in np.arange(x0,x1,st):
            if (int(x*1.7)%9)==0: continue
            win(x+R.rand()*.3,yy+sh(x)*.82,.62,.62,on,True)
    if not ink: # anchor, name plate marks
        cv.drawCircle(258.5,12.6,.55,fill('#07060B')); cv.drawPath(poly([(258.5,12.4),(258.6,10.9)]),stroke('#8F86D6',.25,.8)); cv.drawPath(spline([(257.7,11.3),(258.6,10.6),(259.5,11.3)]),stroke('#8F86D6',.25,.8))
        for x,y,c in ((fm[0]-(41-14.5)*rk,41,'#FFFFFF'),): lights.append((x,y,3)); cv.drawCircle(x,y,.4,fill('#FFFFFF'))
    s.flushAndSubmit() if hasattr(s,'flushAndSubmit') else None
    return a,(l*S,t*S),lights
if __name__=='__main__':
    import time; t=time.time(); a,o,l=draw_ship(12); print(a.shape,o,len(l),time.time()-t)
    bg=np.zeros((*a.shape[:2],3),np.float32); bg[:]=(46,20,26); al=a[...,3:]/255.; im=a[...,:3]+bg*(1-al); cv2.imwrite('ship_n.png',im)
    a,o,l=draw_ship(12,style='ink'); bg[:]=(208,231,241); al=a[...,3:]/255.; cv2.imwrite('ship_i.png',a[...,:3]+bg*(1-al))
