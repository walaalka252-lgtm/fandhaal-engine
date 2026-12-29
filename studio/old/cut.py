"""the forward half of the old steamer cut open: lit cabins, boilers, cargo; water comes in room by room"""
from .vp import *
from .ship import hull_path,funnel,funband,FUN
BK=[269,258,243.5,229,212,194,176,157.5,139]   # bulkheads from the bow (m from the stern)
def cut_static(_S={}):
    """drawn once: sections of the forward half, warm cabins, boilers, cargo"""
    if 'cut' in _S: return _S['cut']
    S=7.7; w_,h_=1300,760; a,s,cv=surf(w_,h_); X0,Y0=-134*S,430; X=lambda x:X0+x*S; Yy=lambda y:Y0-y*S; R=np.random.RandomState(5)
    cv.save(); cv.translate(X0,Y0); cv.scale(S,-S); HP=hull_path(); cv.drawPath(HP,skia.Paint(AntiAlias=True,Shader=lin((0,19),(0,-10.5),['#2A2163','#191247','#0E0A2C']))); cv.clipPath(HP,True)
    dk=[-6.2,-2.6,1.0,4.1,7.2,10.2]
    for i in range(len(BK)-1):
        x1,x0=BK[i],BK[i+1]
        # hold / boiler space
        cv.drawRect(skia.Rect.MakeLTRB(x0+.25,-10.1,x1-.25,-2.8 if i<4 else 0.8),skia.Paint(Shader=lin((0,1),(0,-10),['#332878','#17103F'])))
        if i>=4:
            for k in range(3):
                cxb=x0+(x1-x0)*(k+.5)/3; cv.drawCircle(cxb,-6.6,2.55,fill('#0B0826')); cv.drawCircle(cxb,-6.6,2.55,stroke('#9A8CF0',.17,.8)); cv.drawCircle(cxb,-6.6,2.0,stroke('#6C5CD0',.10,.7))
                for q in (-.9,0,.9): cv.drawCircle(cxb+q,-7.7,.40,fill('#FF9A4A')); cv.drawCircle(cxb+q,-7.7,.95,fill('#FF7A2A',.35,MaskFilter=blurmask(.5),BlendMode=skia.BlendMode.kPlus))
                cv.drawLine(cxb,-4.0,cxb,.6,stroke('#6C5CD0',.55,.55))
        elif i>0:
            for k in range(9):
                bw,bh=1.5+R.rand()*1.6,1.1+R.rand()*1.2; bx_=x0+.6+R.rand()*(x1-x0-1.2-bw); lv=[-10.1,-6.1][k%2]; q=skia.Rect.MakeXYWH(bx_,lv,bw,bh); cv.drawRect(q,fill('#8A5A34' if k%3 else '#5C4FB0',.75)); cv.drawRect(q,stroke('#D9A46B' if k%3 else '#A99AF5',.07,.7)); cv.drawLine(bx_,lv,bx_+bw,lv+bh,stroke('#D9A46B',.05,.4))
    for j,(y0,y1) in enumerate(zip(dk[1:],dk[2:]+[13.2])):
        x=139.
        while x<264:
            wd=2.6+R.rand()*3.2
            if j<1 and x<212: x+=wd; continue
            on=R.rand()<(.74 if j>1 else .45); q=skia.Rect.MakeLTRB(x+.12,y0+.14,x+wd-.12,y1-.14)
            cv.drawRect(q,skia.Paint(Shader=lin((0,y1),(0,y0),[('#FFDFA6',.95),('#D98A4A',.62)]) if on else lin((0,y1),(0,y0),['#2B2166','#1A1348'])))
            if on:
                t_=R.randint(4); c_=fill('#5A2F2A',.85); b=y0+.14
                if t_==0: cv.drawRect(skia.Rect.MakeXYWH(x+.4,b,1.6,.55),c_); cv.drawRect(skia.Rect.MakeXYWH(x+.4,b,.14,1.05),c_)
                elif t_==1: cv.drawRect(skia.Rect.MakeXYWH(x+.7,b+.75,1.1,.13),c_); cv.drawRect(skia.Rect.MakeXYWH(x+1.18,b,.13,.8),c_)
                elif t_==2: cv.drawCircle(x+wd*.6,b+1.55,.24,c_); cv.drawRRect(rr(x+wd*.6-.32,b,.64,1.3,.25),c_)
            x+=wd
    for y in dk: cv.drawLine(130,y,270,y,stroke('#B3A6FF',.16,.8))
    for x in BK[1:]: cv.drawLine(x,-10.5,x,4.1 if x<250 else 7.2,stroke('#EDE6FF',.34,.95))
    cv.restore()
    cv.save(); cv.translate(X0,Y0); cv.scale(S,-S); cv.drawPath(HP,stroke('#EDE6FF',.34,.95))
    # deck houses, funnels, mast in the same line style
    for (x0,x1,y0,y1) in ((139,206.5,13.1,15.7),(139,205.5,15.7,18.7),(139,204,18.7,20.9),(170,203,20.9,23.2),(196,205.5,20.9,24)): cv.drawRect(skia.Rect.MakeLTRB(x0,y0,x1,y1),fill('#231B58')); 
    for y0,y1,xs,wd in ((13.6,15.3,np.arange(140,205,2.3),1.35),(16.2,18.2,np.arange(140,204,2.0),1.3),(21.5,22.7,np.arange(172,195,2.2),1.1),(22.0,23.4,np.arange(197,205,1.4),.95)):
        for x in xs: cv.drawRect(skia.Rect.MakeXYWH(float(x),y0,wd,y1-y0),fill('#FFD08A' if R.rand()<.86 else '#120D34',.95))
    for (x0,x1,y0,y1) in ((139,206.5,13.1,15.7),(139,205.5,15.7,18.7),(139,204,18.7,20.9),(170,203,20.9,23.2),(196,205.5,20.9,24)): cv.drawRect(skia.Rect.MakeLTRB(x0,y0,x1,y1),stroke('#EDE6FF',.2,.85))
    for x in FUN[2:]:
        cv.drawPath(funnel(x),skia.Paint(AntiAlias=True,Shader=lin((x-3.8,20),(x+3.8,20),['#3E2230','#B06B3C','#F0B06A','#9B5B3A','#3C2032'],[0,.3,.55,.8,1]))); cv.drawPath(funband(x,37.6,42.75),fill('#0B0820')); cv.drawPath(funnel(x),stroke('#EDE6FF',.2,.8))
    cv.drawLine(227,16.6,222.4,58,stroke('#CFC4FF',.42)); cv.drawLine(222.9,48,266,19,stroke('#A99AF5',.12,.8)); cv.drawLine(223,48,206,24,stroke('#A99AF5',.12,.8)); cv.restore()
    _S['cut']=(img(a),S,X0,Y0,w_,h_); return _S['cut']
LEV=[(48.10,2.2,3.6),(48.35,3.0,2.2),(48.75,3.1,1.3),(49.25,3.1,.2),(49.85,3.0,-1.4),(50.45,3.0,-4.2)]   # start, seconds, level (m) for the first six compartments
def cut_scene(cv,k_,t,dm_=1.,zoom=1.):
    """k_ = how full of water she is (0..1), dm_ = the slits glow, zoom 0..1; the sea level is y=430 of a picture 1300 wide. -> point (metres) to picture"""
    im,S,X0,Y0,w_,h_=cut_static(); dv=SOFT(clamp(k_)); an=2.1*dv; z=1.0; cv.save(); cx_,cy_=X0+190*S,Y0-1*S; zk=1+.30*zoom; zx,zy=X0+262*S,Y0-6; cv.save(); cv.translate(zx,zy); cv.scale(zk,zk); cv.translate(-zx,-zy)
    cv.save(); cv.translate(cx_,cy_); cv.rotate(an); cv.translate(-cx_,-cy_+10*dv); cv.drawImage(im,0,0,CUB)
    cv.save(); cv.translate(X0,Y0); cv.scale(S,-S); cv.clipPath(hull_path(),True)
    for i,(t0,d,lv) in enumerate(LEV):
        t0=(t0-48.1)/6.; d=d/6.+.12; k=SOFT(clamp((k_*1.12-t0)/d))
        if k<=0: continue
        x1,x0=BK[i],BK[i+1]; y=mix(-10.4,lv,k); sl=math.tan(math.radians(an)); p=skia.Path(); p.moveTo(x0+.17,-10.6); n=16
        for j in range(n+1): x=mix(x0+.17,x1-.17,j/n); p.lineTo(x,y+(x-(x0+x1)/2)*sl+.13*math.sin(x*1.9+t*3.1)*min(1,k*4)+.08*math.sin(x*3.7-t*2.3))
        p.lineTo(x1-.17,-10.6); p.close(); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((0,y),(0,-10.5),[('#D6E2FF',.96),('#7F9BFF',.93),('#3F4FF0',.93),('#2A2AC8',.95)],[0,.10,.45,1])))
        tp=skia.Path(); 
        for j in range(n+1): x=mix(x0+.17,x1-.17,j/n); yy=y+(x-(x0+x1)/2)*sl+.13*math.sin(x*1.9+t*3.1)*min(1,k*4)+.08*math.sin(x*3.7-t*2.3); (tp.moveTo if j==0 else tp.lineTo)(x,yy)
        cv.drawPath(tp,stroke('#9FB4FF',1.1,.55,MaskFilter=blurmask(.5),BlendMode=skia.BlendMode.kPlus)); cv.drawPath(tp,stroke('#FFFFFF',.26,.98)); r=np.random.RandomState(i+3)
        for b in range(9):
            q=(r.rand()+t*(.22+.2*r.rand()))%1; bx_=mix(x0+.8,x1-.8,r.rand())+.25*math.sin(t*2+b); by_=mix(-10.2,y-.3,q); by_<y-.4 and cv.drawCircle(bx_,by_,.10+.16*r.rand(),stroke('#E9ECFF',.07,.75))
        # inflow through the thin opening
        fl=min(1,k*8)*(1-clamp((k-.86)/.14)); ox=(x0+x1)/2+1.2; oy=-4.4
        if fl>0:
            for q in range(3): pp=skia.Path(); pp.moveTo(ox,oy); pp.quadTo(ox-1.6-q*.7,oy+.1,ox-2.2-q*.9+.2*math.sin(t*9+q),max(y,-10.3)); cv.drawPath(pp,stroke('#DDE2FF',.30-.07*q,.75*fl))
    cv.restore()
    # the damage: thin slits low on the side, hardly visible at first
    hd=1.
    for i in range(6):
        x1,x0=BK[i],BK[i+1]; q0=X0+(mix(x0,x1,.18))*S; q1=X0+mix(x0,x1,.86)*S; yq=Y0+4.4*S; k=clamp(dm_*1.4-i*.07)
        if k>0: cv.drawLine(q1,yq,mix(q1,q0,k),yq+1.5*math.sin(i*2.1),stroke('#FFB65C',2.6,.95*hd)); cv.drawLine(q1,yq,mix(q1,q0,k),yq+1.5*math.sin(i*2.1),stroke('#FF8A3A',11,.45*hd,MaskFilter=blurmask(6),BlendMode=skia.BlendMode.kPlus))
    cv.restore()
    # sea level across the frame
    wy=Y0; p=skia.Path()
    for i in range(131): x=i*10-60; y=wy+2.4*math.sin(x*.02+t*1.4)+1.6*math.sin(x*.046-t); (p.moveTo if i==0 else p.lineTo)(x,y)
    q=skia.Path(p); q.lineTo(1300,wy+420); q.lineTo(-60,wy+420); q.close(); cv.drawPath(q,skia.Paint(AntiAlias=True,Shader=lin((0,wy),(0,wy+400),[('#5B46E8',.34),('#3A2AB8',.26),('#0A0730',0)],[0,.35,1])))
    cv.drawPath(p,stroke('#E9E2FF',2.6,.8)); cv.drawPath(p,stroke('#A98BFF',12,.4,MaskFilter=blurmask(8),BlendMode=skia.BlendMode.kPlus))
    cv.restore()
    return lambda x,y:(zx+(X0+x*S-zx)*zk,zy+(Y0-y*S-zy)*zk)
