from .vp import *
def portrait_people(cv,x0,y,k,seed=0,lit=(0,0),boat_w=430):
    pass
def woman(cv,x,y,s,hat=0,col='#1A1440',rim='#FFC98A',ra=.0,face=1,shawl=True):
    """Edwardian woman, head and shoulders, seated behind the gunwale. (x,y)=gunwale, s=scale (px per head)"""
    cv.save(); cv.translate(x,y); cv.scale(s*face,s)
    B=skia.Path(); B.moveTo(-1.12,.5); B.cubicTo(-1.15,-.55,-.92,-1.05,-.38,-1.22); B.lineTo(-.20,-1.45); B.lineTo(.20,-1.45); B.lineTo(.38,-1.22); B.cubicTo(.92,-1.05,1.15,-.55,1.12,.5); B.close()
    Hd=skia.Path(); Hd.addOval(skia.Rect.MakeLTRB(-.42,-2.38,.42,-1.30))
    Ht=skia.Path()
    if hat==0: Ht.addOval(skia.Rect.MakeLTRB(-1.18,-2.42,1.10,-1.98)); Ht.addRoundRect(skia.Rect.MakeLTRB(-.56,-2.92,.52,-2.18),.36,.36); Ht.addOval(skia.Rect.MakeLTRB(-.95,-2.95,-.15,-2.35))
    elif hat==1: Ht.addOval(skia.Rect.MakeLTRB(-.92,-2.36,.98,-2.02)); Ht.addRoundRect(skia.Rect.MakeLTRB(-.50,-2.84,.50,-2.14),.30,.30); Ht.addCircle(.46,-2.62,.27); Ht.addCircle(.16,-2.78,.22)
    else: Ht.addOval(skia.Rect.MakeLTRB(-.62,-2.66,.62,-1.50)); Ht.addOval(skia.Rect.MakeLTRB(-.30,-2.95,.30,-2.40))
    a=skia.Op(B,Hd,skia.PathOp.kUnion_PathOp); a=skia.Op(a,Ht,skia.PathOp.kUnion_PathOp) if a else B
    cv.drawPath(a,fill(col))
    if ra>0:
        cv.save(); cv.clipPath(a,True); cv.drawPath(a,skia.Paint(AntiAlias=True,Shader=lin((-1.3,-1.6),(1.2,-1.0),[(rim,.0),(rim,.10*ra),(rim,.95*ra)],[0,.45,1])))
        cv.drawOval(skia.Rect.MakeLTRB(-.36,-2.16,.40,-1.32),fill(cmix('#6B3A2C','#D9925E',.75,ra*.95))); cv.drawPath(Ht,fill(cmix(col if isinstance(col,str) else '#1A1440','#7A4C8C',.55,ra*.9)))
        cv.drawPath(a,stroke(rim,.13,.85*ra)); cv.restore()
    cv.restore()
def child(cv,x,y,s,kind=0,col='#1A1440',rim='#FFC98A',ra=.0):
    cv.save(); cv.translate(x,y); cv.scale(s,s)
    B=skia.Path(); B.moveTo(-.74,.5); B.cubicTo(-.78,-.35,-.60,-.74,-.24,-.86); B.lineTo(.24,-.86); B.cubicTo(.60,-.74,.78,-.35,.74,.5); B.close()
    Hd=skia.Path(); Hd.addOval(skia.Rect.MakeLTRB(-.39,-1.74,.39,-.84)); Ht=skia.Path()
    if kind==0: Ht.addOval(skia.Rect.MakeLTRB(-.46,-1.92,.46,-1.36)); Ht.addOval(skia.Rect.MakeLTRB(.10,-1.60,.62,-1.44))
    else: Ht.addOval(skia.Rect.MakeLTRB(-.50,-1.90,.50,-1.18)); Ht.addOval(skia.Rect.MakeLTRB(-.62,-1.52,-.30,-.80)); Ht.addOval(skia.Rect.MakeLTRB(.30,-1.52,.62,-.80)); Ht.addCircle(.0,-1.92,.17)
    a=skia.Op(skia.Op(B,Hd,skia.PathOp.kUnion_PathOp),Ht,skia.PathOp.kUnion_PathOp); cv.drawPath(a,fill(col))
    if ra>0:
        cv.save(); cv.clipPath(a,True); cv.drawPath(a,skia.Paint(AntiAlias=True,Shader=lin((-.9,-1.2),(.9,-.8),[(rim,.0),(rim,.12*ra),(rim,.95*ra)],[0,.45,1])))
        cv.drawOval(skia.Rect.MakeLTRB(-.32,-1.50,.36,-.88),fill(cmix('#6B3A2C','#E0A06C',.8,ra*.95))); cv.drawPath(a,stroke(rim,.12,.85*ra)); cv.restore()
    cv.restore()
def lifeboat(cv,cx,y,w,wom=0.,chd=0.,lantern=1.0,tilt=0.0,t=0.):
    """clinker lifeboat seen from the side with women and children aboard; y = gunwale"""
    cv.save(); cv.translate(cx,y); cv.rotate(tilt); s=w/430.; cv.scale(s,s)
    back='#141035'
    ppl=[('w',-150,0,33),('c',-108,0,33),('w',-64,1,34),('w',-8,2,33),('c',34,1,33),('w',78,0,34),('c',122,0,32),('w',160,1,31)]
    for k,(kd,x,h,z) in enumerate(ppl):
        b=math.sin(t*1.1+k*1.7)*.9
        if kd=='w': woman(cv,x,6+b-(8 if abs(x)>120 else 0),z,h,back,ra=wom,face=-1 if x>90 else 1)
        else: child(cv,x,8+b-(6 if abs(x)>120 else 0),z*.96,h,back,ra=chd)
    H_=skia.Path(); H_.moveTo(-215,-22); H_.cubicTo(-150,4,150,4,215,-22); H_.cubicTo(214,26,196,72,150,84); H_.lineTo(-150,84); H_.cubicTo(-196,72,-214,26,-215,-22); H_.close()
    cv.drawPath(H_,skia.Paint(AntiAlias=True,Shader=lin((-215,0),(215,30),['#5A4FA8','#B9AEF4','#F1E8FF'],[0,.55,1])))
    cv.save(); cv.clipPath(H_,True); cv.drawPath(H_,skia.Paint(AntiAlias=True,Shader=lin((0,-10),(0,90),[('#0B0820',.0),('#0B0820',.62)])))
    for i in range(1,7):
        yy=i*14; cv.drawPath(spline([(-216,-22+yy*1.0),(-100,-2+yy),(0,2+yy),(100,-2+yy),(216,-22+yy)]),stroke('#2A2268',2.2,.75)); cv.drawPath(spline([(-216,-19.6+yy),(-100,.4+yy),(0,4.4+yy),(100,.4+yy),(216,-19.6+yy)]),stroke('#FFFFFF',1.0,.22))
    cv.restore(); cv.drawPath(spline([(-215,-22),(-100,-3),(0,1),(100,-3),(215,-22)]),stroke('#FFFFFF',5,.95)); cv.drawPath(H_,stroke('#EDE6FF',1.4,.6))
    for i in range(9):  # grab line
        a=-190+i*47.5; f=lambda x:-22+21*max(0,1-(x/215)**2)**.9
        cv.drawPath(spline([(a,f(a)+12),(a+12,f(a)+25),(a+24,f(a+24)+28),(a+36,f(a+36)+25),(a+47.5,f(min(214,a+47.5))+12)]),stroke('#E8B261',2.0,.85))
    if lantern>0:
        lx,ly=206,-62; cv.drawLine(lx,-24,lx,ly-6,stroke('#8F86D6',3)); fl=.92+.08*math.sin(t*7.3)*math.sin(t*3.1)
        cv.drawCircle(lx,ly-14,230,skia.Paint(Shader=rad((lx,ly-14),230,[('#FFB45A',.62*lantern*fl),('#FF8A3A',.18*lantern),('#FF7A2A',0)],[0,.35,1]),BlendMode=skia.BlendMode.kScreen))
        cv.drawRRect(rr(lx-9,ly-28,18,26,5),fill('#FFE2A8')); cv.drawRRect(rr(lx-9,ly-28,18,26,5),stroke('#3A2A5A',2.4)); cv.drawPath(spline([(lx-7,ly-28),(lx,ly-40),(lx+7,ly-28)]),stroke('#B9AEF4',2.4))
    cv.restore()
def hullside(cv,off,tilt=0.0,t=0.0,seed=6,S=30.):
    """towering plated side of the ship. off = vertical scroll in px (0 = boat deck in view)"""
    cv.save(); cv.translate(W/2,H/2); cv.rotate(tilt); cv.translate(-W/2,-H/2); R=np.random.RandomState(seed); x0,x1=-220,W+220
    Y=lambda y:y-off
    # night above deck
    # superstructure
    def band(y0,y1,c0,c1): cv.drawRect(skia.Rect.MakeLTRB(x0,Y(y0),x1,Y(y1)),skia.Paint(Shader=lin((0,Y(y0)),(0,Y(y1)),[c0,c1])))
    band(330,700,'#8F83DA','#5A4EA8'); band(700,1010,'#8478CE','#40368A'); band(1010,3600,'#231B52','#0C0922')
    cv.drawRect(skia.Rect.MakeLTRB(x0,Y(322),x1,Y(338)),fill('#F1EAFF')); cv.drawRect(skia.Rect.MakeLTRB(x0,Y(694),x1,Y(708)),fill('#E4DBFF')); cv.drawRect(skia.Rect.MakeLTRB(x0,Y(1000),x1,Y(1020)),fill('#F1EAFF')); cv.drawRect(skia.Rect.MakeLTRB(x0,Y(1048),x1,Y(1056)),fill('#E8B261',.9))
    for x in range(x0,x1,26): cv.drawLine(x,Y(262),x,Y(324),stroke('#B9AEF4',2.6,.75))
    for y in (262,284,304): cv.drawLine(x0,Y(y),x1,Y(y),stroke('#D9D0FF',3.0 if y==262 else 1.8,.8))
    def lamp(p,on,round_=False):
        if on:
            cv.drawPath(p,fill('#FFB860',.30,MaskFilter=blurmask(16),BlendMode=skia.BlendMode.kPlus)); b=p.getBounds(); cv.drawPath(p,skia.Paint(AntiAlias=True,Shader=lin((0,b.top()),(0,b.bottom()),['#FFF0CC','#FFC172'])))
        else: cv.drawPath(p,fill('#15103A'))
    for i,x in enumerate(range(-160,W+200,150)):
        p=skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x,Y(400),104,216),10,10); on=R.rand()<.86; lamp(p,on); cv.drawPath(p,stroke('#E9E2FF',5,.9)); cv.drawLine(x+52,Y(400),x+52,Y(616),stroke('#5A4EA8',4)); cv.drawLine(x,Y(480),x+104,Y(480),stroke('#5A4EA8',4))
    for i,x in enumerate(range(-120,W+200,116)):
        p=skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x,Y(772),58,132),8,8); on=R.rand()<.8; lamp(p,on); cv.drawPath(p,stroke('#D9D0FF',4,.9))
    # hull plates, rivets, portholes
    for k in range(12):
        y=1056+k*212; cv.drawLine(x0,Y(y),x1,Y(y),stroke('#6A5CCB',2.0,.42)); cv.drawLine(x0,Y(y+3),x1,Y(y+3),stroke('#05040F',3.0,.55))
        if -40<Y(y)<H+40:
            for x in range(x0,x1,17): cv.drawCircle(x,Y(y+13),2.1,fill('#8478CE',.40)); cv.drawCircle(x,Y(y-10),2.1,fill('#8478CE',.30))
        for j in range(5):
            x=-140+j*330+(k%2)*165; cv.drawLine(x,Y(y),x,Y(y+212),stroke('#05040F',2.4,.5)); cv.drawLine(x+2.4,Y(y),x+2.4,Y(y+212),stroke('#6A5CCB',1.4,.35))
    for k in range(9):
        y=1056+108+k*212
        for i,x in enumerate(range(-100,W+160,196)):
            if (i*7+k*3)%8==0 or Y(y)<-90 or Y(y)>H+90: R.rand(); continue
            r=31; on=R.rand()<max(.25,.86-.10*k); q=skia.Path(); q.addCircle(x+(k%2)*60,Y(y),r-7); cv.drawCircle(x+(k%2)*60,Y(y),r+3,fill('#0A0720')); lamp(q,on); cv.drawCircle(x+(k%2)*60,Y(y),r-3,stroke('#9A8EE6' if on else '#5A4EA8',6)); cv.drawArc(skia.Rect.MakeXYWH(x+(k%2)*60-r+3,Y(y)-r+3,2*r-6,2*r-6),200,110,False,stroke('#F1EAFF',2.4,.7))
    cv.restore()
if __name__=='__main__':
    o=[]
    for off,by,wm,ch,tl in ((0,640,0,0,0),(700,900,.5,0,-2),(1500,1050,1,1,-4)):
        a,s,cv=surf(); cv.clear(C('#0D0A2A')); hullside(cv,off,tl)
        for x in (330,750): cv.drawLine(x,-10,x,by-14,stroke('#F0D9A8',5)); cv.drawLine(x+3,-10,x+3,by-14,stroke('#5A3A2A',2,.6))
        lifeboat(cv,540,by,760,wm,ch,1,0,1.); o.append(cv2.resize(a[...,:3],None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA))
    cv2.imwrite('v2.jpg',np.hstack(o),[1,92])
