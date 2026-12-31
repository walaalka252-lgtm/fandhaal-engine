"""Drawn people with a real body: shoulders, elbows, wrists, five fingers, feet that stand still on the ground. Two arms are always to be seen.\nman() = somebody who stands and does something, Go = somebody who walks, bust() = from the chest up in a circle, desk() = at a table. Used by skills/flat-vector only."""
import skia, math, numpy as np
sin,cos,rad,deg=math.sin,math.cos,math.radians,math.degrees
def hexc(h,a=1.): h=h.lstrip('#'); return skia.Color(int(h[:2],16),int(h[2:4],16),int(h[4:6],16),int(255*max(0,min(1,a))))
def mix(a,b,k):
    a=a.lstrip('#');b=b.lstrip('#');return '#%02x%02x%02x'%tuple(int(round(int(a[i:i+2],16)*(1-k)+int(b[i:i+2],16)*k)) for i in(0,2,4))
def F(c,a=1.): return skia.Paint(Color=hexc(c,a),AntiAlias=True)
def S(c,w,a=1.): return skia.Paint(Color=hexc(c,a),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join)
def G(p0,p1,cs,pos=None):
    return skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([skia.Point(*p0),skia.Point(*p1)],[hexc(*c) if isinstance(c,tuple) else hexc(c) for c in cs],pos))
def ss(x): x=max(0.,min(1.,x)); return x*x*x*(x*(6*x-15)+10)
def lerp(a,b,k): return a+(b-a)*k
def kf(t,ks):
    """soft keys: [(t,v),...]"""
    if t<=ks[0][0]: return np.array(ks[0][1],float)
    for (a,u),(b,v) in zip(ks,ks[1:]):
        if t<=b: return np.array(u,float)+(np.array(v,float)-np.array(u,float))*ss((t-a)/(b-a))
    return np.array(ks[-1][1],float)
def spl(pts,closed=True,k=1.):
    """a soft outline through the points; a point (x,y,1) is a corner"""
    n=len(pts);q=skia.Path();q.moveTo(pts[0][0],pts[0][1])
    P=lambda i: np.array(pts[i%n][:2] if closed else pts[max(0,min(n-1,i))][:2],float)
    c=lambda i:(len(pts[i%n])>2 and pts[i%n][2])
    for i in range(n if closed else n-1):
        a,b=P(i),P(i+1)
        u=a+(0 if c(i) else (b-P(i-1))/6*k); v=b-(0 if c(i+1) else (P(i+2)-a)/6*k)
        q.cubicTo(*u,*v,*b)
    if closed:q.close()
    return q
def line3(a,b,c,r=.30,n=30):
    """shoulder, elbow, wrist as one soft line"""
    a,b,c=[np.array(p,float) for p in(a,b,c)];m1=b+(a-b)*r;m2=b+(c-b)*r;o=[]
    for i in range(n+1):o.append((a+(m1-a)*i/n,(i/n)*(1-r)))
    for i in range(1,n+1):
        s=i/n;o.append(((1-s)**2*m1+2*s*(1-s)*b+s*s*m2,1-r+2*r*s))
    for i in range(1,n+1):o.append((m2+(c-m2)*i/n,1+r+(1-r)*i/n))
    return np.array([p for p,_ in o]),np.array([s for _,s in o])
def tube(L,s0,s1,wf,cap0=True,cap1=True,bulge=None):
    P,u=L;m=(u>=s0-1e-6)&(u<=s1+1e-6);P=P[m];u=u[m]
    T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;N=np.stack([-T[:,1],T[:,0]],1)
    w=np.array([wf(x) for x in u])/2;a=P+N*w[:,None];b=P-N*w[:,None]
    q=skia.Path();q.moveTo(*a[0]);[q.lineTo(*p) for p in a[1:]]
    if cap1:
        r=w[-1];q.arcTo(r,r,0,skia.Path.kSmall_ArcSize,skia.PathDirection.kCCW,*b[-1]) if False else q.cubicTo(*(a[-1]+T[-1]*r*1.3),*(b[-1]+T[-1]*r*1.3),*b[-1])
    else:q.lineTo(*b[-1])
    [q.lineTo(*p) for p in b[::-1][1:]]
    if cap0:r=w[0];q.cubicTo(*(b[0]-T[0]*r*1.3),*(a[0]-T[0]*r*1.3),*a[0])
    q.close();return q
def ik(a,t,l1,l2,side):
    a=np.array(a,float);t=np.array(t,float);v=t-a;d=np.linalg.norm(v);M=(l1+l2)*.9985
    if d>M:t=a+v/d*M;v=t-a;d=M
    d=max(d,abs(l1-l2)+.5);x=(l1*l1-l2*l2+d*d)/(2*d);h=math.sqrt(max(0,l1*l1-x*x));e=v/d
    return a+e*x+np.array([-e[1],e[0]])*h*side,t
# hand: spread, first joint, second joint, index first joint, index second, thumb
HAND=dict(relax=(-1.5,20,34,13,30,6),open=(9,-6,4,-4,3,58),talk=(6,4,16,-2,6,52),point=(2,70,95,0,2,30),grip=(1,62,95,60,92,26),flat=(2,0,3,0,3,24),hold=(3,38,52,34,48,-44))
def hand(cv,p,ang,z,pose,skin,flip=1):
    """ang in degrees along the forearm; flip = the side of the thumb"""
    sp,c1,c2,i1,i2,th=pose;dk=mix(skin,'#1a0d08',.26)
    cv.save();cv.translate(*p);cv.rotate(ang);cv.scale(z,z*flip)
    def fing(b,a1,a2,L,w,col,edge):
        m=(b[0]+cos(rad(a1))*L*.5,b[1]+sin(rad(a1))*L*.5);e=(m[0]+cos(rad(a1+a2))*L*.5,m[1]+sin(rad(a1+a2))*L*.5)
        q=skia.Path();q.moveTo(*b);q.quadTo(*m,*e)
        if edge:cv.drawPath(q,S(dk,w+.42))
        cv.drawPath(q,S(col,w))
    # thumb behind, palm, fingers
    fing((1.7,-1.5),-th,th*.45,4.6,1.75,skin,False)
    cv.drawPath(spl([(-.8,-1.65),(1.6,-2.35),(4.6,-2.25),(5.2,0),(4.5,2.15),(1.5,2.0),(-.8,1.6)]),F(skin))
    for i,(y,L) in enumerate([(1.62,3.7),(.62,4.7),(-.45,5.0),(-1.5,4.6)]):
        a,b=(i1,i2) if i==3 else (c1,c2);k=(1.5-i);fing((4.3,y),a+k*sp,b,L,1.38,skin,i<3 and False)
    for i,y in enumerate((1.12,.08,-.98)):
        a=c1+(1.0-i)*sp;cv.drawLine(4.4,y,4.4+cos(rad(a))*1.9,y+sin(rad(a))*1.9,S(dk,.26,.65))
    if c1>45:fing((2.2,-1.2),18,40,4.4,1.7,skin,True)
    cv.restore()
def shoe(cv,A,pitch,col,sole='#FFFFFF',kind='shoe'):
    cv.save();cv.translate(*A);cv.rotate(pitch)
    if kind=='shoe':
        cv.drawPath(spl([(-3.6,-1.2),(-3.5,3.2,1),(9.0,3.2,1),(9.2,1.6),(7.0,-.1),(3.6,-1.4),(2.7,-3.2),(-3.0,-3.4)]),F(col))
        r=skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-3.7,2.7,9.6,4.6),.95,.95);cv.drawRRect(r,F(sole));cv.drawLine(3.3,-.9,4.6,.5,S(sole,.45,.9));cv.drawLine(4.7,-.5,5.8,.8,S(sole,.45,.9))
    else:
        cv.drawPath(spl([(-3.0,-1.2),(-3.2,4.5,1),(8.2,4.5,1),(8.0,2.8),(5.2,1.1),(3.0,-.6),(2.4,-3)]),F(col))
    cv.restore()
AH=4.6;HEEL=np.array([-3.4,AH]);BALL=np.array([6.0,AH])
def rot(v,a): a=rad(a);return np.array([v[0]*cos(a)-v[1]*sin(a),v[0]*sin(a)+v[1]*cos(a)])
def head(cv,look,z=1.,yaw=.7,talk=0.,blink=0.,brow=0.,smile=.5,gaze=0.):
    """origin: middle of the head; looks to +x for yaw>0"""
    sk=look['skin'];dk=mix(sk,'#1a0d08',.30);th=rad(yaw*56);X=lambda a,r=6.: r*sin(th+rad(a));ch=yaw*1.5;fem=look['kind'] in('w','g','old_w')
    face=spl([(-5.7,-3.5),(-3.4,-7.6),(1*yaw,-8.3),(3.9,-7.4),(5.8,-3.2),(5.75+max(0,yaw)*.15,.8),(4.2+ch*.55,5.2),(ch+1.6,8.0),(ch-1.6,8.0),(-4.2+ch*.55,5.2),(-5.75+min(0,yaw)*.15,.8)])
    if fem:
        c=look['scarf'];cs=mix(c,'#00264A',.20)
        cv.drawPath(spl([(-7.4,-1),(-6.6,-7.2),(-2.6,-10.3),(2.4,-10.4),(6.6,-7.4),(7.5,-1.2),(7.0,5),(6.6,11),(3,14.5),(-4.4,14.5),(-7.2,11),(-7.4,5)]),F(c))
        sd=-1 if yaw>0 else 1;q=spl([(sd*7.3,-3),(sd*6.9,3),(sd*6.9,10),(sd*4.2,13.5),(sd*4.9,6),(sd*5.4,0),(sd*5.6,-6)]);cv.drawPath(q,F(cs,.55))
        cv.save();cv.translate(yaw*1.55,.3);cv.scale(.86-.10*abs(yaw),.84);cv.drawPath(spl([(-6.0,-1),(-4.8,-6.2),(0,-8.2),(4.8,-6.2),(6.0,-1),(5.0,4.6),(1.6,8.2),(-1.6,8.2),(-5.0,4.6)]),F(mix(c,'#FFFFFF',.35)));cv.restore()
        cv.save();cv.translate(yaw*1.6,.5);cv.scale(.82-.10*abs(yaw),.80);face=spl([(-6,-1),(-4.7,-6),(0,-7.6),(4.7,-6),(6,-1),(4.8,4.6),(1.6,8.4),(-1.6,8.4),(-4.8,4.6)]);cv.drawPath(face,F(sk));cv.restore()
    else:
        e=-1 if yaw>0 else 1;ex=e*5.9*cos(th)
        cv.drawPath(face,F(sk))
        cv.save();cv.clipPath(face,skia.ClipOp.kIntersect,True)
        hx=ex*1.0;hc=look.get('hair','#1b1512')
        cv.drawPath(spl([(e*9,-9),(ex-e*1.6,-6),(ex-e*1.0,-1.6),(ex+e*.6,1),(e*9,1)]),F(hc))
        if look.get('beard'):
            bc=look['beard'];q=spl([(ex-e*.1,-.4,1),(ex-e*1.5,2.6),(X(0)+e*1.6,2.35),(X(0)-e*.6,2.2),(-e*8,3.0,1),(-e*8,10,1),(e*8,10,1),(e*8,-.4,1)]);cv.drawPath(q,F(bc))
        cv.restore()
        cv.drawPath(spl([(ex-1.25,-1.4),(ex,-2.5),(ex+1.25,-1.5),(ex+.8,1.0),(ex-.5,1.3)]),F(mix(sk,'#1a0d08',.08)));cv.drawLine(ex-.3,-1.2,ex+.25,.2,S(dk,.35,.8))
    # features
    fy=.35 if fem else 0.;R=4.3 if fem else 5.6
    for a in(-27,27):
        x=X(a+gaze*8,R);w=max(.25,cos(th+rad(a)))
        if cos(th+rad(a))<.12: continue
        h=1.18*(1-blink)
        if h<.25: cv.drawLine(x-.85*w,fy-.3,x+.85*w,fy-.3,S('#20130e',.42))
        else:
            r=skia.Rect.MakeXYWH(x-.70*w,fy-.3-h,1.40*w,2*h);cv.drawOval(r,F('#20130e'));w>.5 and cv.drawCircle(x+.2*w,fy-.3-h*.42,.24,F('#FFFFFF',.9))
            o=1 if a>0 else -1
            if fem and w>.45: cv.drawLine(x+o*.55*w,fy-.3-h*.6,x+o*1.25*w,fy-.3-h*.95,S('#20130e',.32))
        cv.drawPath(spl([(x-1.45*w*(.85 if fem else 1),fy-2.75-brow+(.35 if a<0 else -.05)),(x,fy-3.2-brow),(x+1.45*w,fy-2.75-brow+(.35 if a>0 else -.05))],False),S(look.get('brow','#20130e'),.40 if fem else .55))
    nx=X(0,R+.7);d=1 if yaw>=0 else -1
    q=skia.Path();q.moveTo(X(0,R-.6)-d*.1,fy-.9);q.quadTo(nx+d*.75,fy+1.3,nx+d*.55,fy+1.85);q.quadTo(nx,fy+2.4,nx-d*1.0,fy+2.05)
    if abs(yaw)>.55 and not fem: p=skia.Path(q);p.close();cv.drawPath(p,F(sk))
    cv.drawPath(q,S(dk,.42))
    mx=X(0,R-.5);my=fy+4.35;w=(1.75+.3*smile)*max(.55,cos(th))
    mc='#5a1f1a'
    if look.get('beard'): cv.drawPath(spl([(mx-w*1.05,my-.1),(mx,my-.75),(mx+w*1.05,my-.1),(mx,my+1.05+talk)]),F(mix(sk,'#7a3024',.35)))
    if talk>.08:
        o=1.9*talk;q=skia.Path();q.moveTo(mx-w*.85,my-.15);q.quadTo(mx,my-.25,mx+w*.85,my-.15);q.quadTo(mx+w*.5,my+o,mx,my+o);q.quadTo(mx-w*.5,my+o,mx-w*.85,my-.15);q.close();cv.drawPath(q,F(mc))
        cv.save();cv.clipPath(q,skia.ClipOp.kIntersect,True);cv.drawRect(skia.Rect.MakeXYWH(mx-w,my-.5,2*w,.75),F('#FFFFFF'));cv.restore()
    else:
        q=skia.Path();q.moveTo(mx-w,my-.2*smile);q.quadTo(mx,my+1.3*smile,mx+w,my-.2*smile);cv.drawPath(q,S(mc,.48))
    if not fem and look.get('cap'):
        c=look['cap'];q=spl([(-6.15,-3.7),(-5.9,-8.0),(-4.6,-9.7),(0,-10.4),(4.6,-9.7),(5.9,-8.0),(6.15,-3.7),(3.2,-3.1+.0),(0,-2.95),(-3.2,-3.1)]);cv.drawPath(q,F(c));cv.save();cv.clipPath(q,skia.ClipOp.kIntersect,True)
        e=-1 if yaw>0 else 1;cv.drawPath(spl([(e*7,-12),(e*2.7,-9),(e*2.9,-2),(e*7,-2)]),F(mix(c,'#0a3a66',.16)))
        for i in range(-4,6): x=X(i*22-8*yaw,6.2); (cos(th+rad(i*22-8*yaw))>0) and cv.drawPath(spl([(x-.8,-5.1),(x,-6.0),(x+.8,-5.1),(x,-4.2)],True,.2),F(look.get('cap2','#2F9BDF')))
        cv.drawLine(-6.4,-7.0,6.4,-7.0,S(look.get('cap2','#2F9BDF'),.35,.8));cv.restore()
    elif not fem:
        hc=look.get('hair','#1b1512');cv.drawPath(spl([(-6.1,-2.2),(-6.5,-6.2),(-4.2,-9.6),(.5,-10.6),(5.2,-9.2),(6.5,-5.8),(6.0,-3.0),(4.6,-5.2),(1,-5.9),(-3.2,-5.3),(-5.1,-3.6)]),F(hc))
UA,FA=15.6,14.4;TH,SH=24.6,23.6
def person(cv,look,x,y,s,d=1,hip=(0,-51.),lean=0.,bend=0.,fN=None,fF=None,aN=None,aF=None,yaw=.75,tilt=0.,nod=0.,talk=0.,blink=0.,brow=0.,smile=.5,turn=.3,breath=0.,shr=(0.,0.),sit=False,prop=None,front=None,gaze=0.,kside=1):
    """x,y ground in the world, s = px for 1/100 of the height. fN,fF ankle x,y,pitch (local). aN,aF: ('a',angle from hanging forward,bend,hand,[wrist]) or ('t',x,y,hand,wrist angle)"""
    fem=look['kind'] in('w','g','old_w');cv.save();cv.translate(x,y);cv.scale(s*d,s)
    hx,hy=hip;sk=look['skin'];top=look['top'];tds=mix(top,'#00264A',.17);tdk=mix(top,'#001d3a',.34);bot=look['bot'];bds=mix(bot,'#00142b',.24)
    Tm=lambda px,py:np.array([hx,hy])+rot((px,py-(breath*.5 if py<-20 else 0)),lean+bend*max(0.,(-py-8)/24.))
    w=.84+.16*turn;SY=-29.
    shN=Tm(-1.4-6.4*turn+shr[0],SY+.9);shF=Tm(2.0+6.4*turn+shr[1],SY+.9)
    body=[skia.Path()];fore=[]
    def arm(sh,a,near):
        c=top if near else tds;skk=sk if near else mix(sk,'#1a0d08',.16)
        if a[0]=='a':
            g=rad(a[1]);e=sh+np.array([sin(g),cos(g)])*UA;g2=rad(a[1]+a[2]);wr=e+np.array([sin(g2),cos(g2)])*FA;pose=a[3];wa=a[4] if len(a)>4 else 0
        else:
            e,wr=ik(sh,(a[1],a[2]),UA,FA,(a[5] if len(a)>5 else 1));pose=a[3];wa=a[4]
        L=line3(sh,e,wr,.26);W=lambda u:(lerp(7.6,6.0,u) if u<1 else lerp(6.0,3.5,(u-1)))
        fa=deg(math.atan2(wr[1]-e[1],wr[0]-e[0]))
        fl=(a[6] if len(a)>6 else 1)
        if near:
            cv.save();cv.clipPath(body[0],skia.ClipOp.kIntersect,True);cv.translate(-.9,1.0);cv.drawPath(tube(L,0,1.95,lambda u:W(u)+1.6),F(tdk,.34));cv.restore()
        hw=lambda:hand(cv,wr+rot((.5,0),fa),fa+wa,.92 if look['kind']!='g' else .88,pose,skk,fl)
        if look.get('sleeve')=='short':
            hw();cv.drawPath(tube(L,.62,2,lambda u:W(u)*.86,True,True),F(skk))
            q=tube(L,0,.80,lambda u:W(u)+1.5+u*.8,True,False);cv.drawPath(q,F(c));P,u=L;i=int(np.argmin(abs(u-.80)));T=P[i]-P[i-2];T/=np.linalg.norm(T);N=np.array([-T[1],T[0]])*4.3;cv.drawLine(*(P[i]-N-T*1.1),*(P[i]+N-T*1.1),S(tdk,.4,.55))
        else:
            hw();sw=lambda u:W(u)+1.0+max(0,u-1)*2.0;cv.drawPath(tube(L,0,1.95,sw,True,False),F(c))
            P,u=L;i=int(np.argmin(abs(u-1.92)));T=P[i]-P[i-3];T/=np.linalg.norm(T);N=np.array([-T[1],T[0]])*2.9;cv.drawLine(*(P[i]-N),*(P[i]+N),S(tdk,.55,.5))
        if near:fore.append((L,W,hw,c))
        # the fold at the elbow
        v1=(sh-e)/np.linalg.norm(sh-e);v2=(wr-e)/np.linalg.norm(wr-e);b=v1+v2;n=np.linalg.norm(b)
        if n>.55 and look.get('sleeve')!='short':b/=n;p=e+b*2.6;cv.drawPath(spl([p+b*.8,p+v1*.6-b*.5,p+v1*1.6-b*2.2],False),S(tdk,.42,.55))
        return wr,fa+wa,e
    def leg(f,near,hh):
        c=bot if near else bds;A=np.array(f[:2],float);k,A2=ik(hh,A,TH,SH,-kside)
        shoe(cv,A2,f[2],look['shoe'] if near else mix(look['shoe'],'#000814',.30),look.get('sole','#FFFFFF') if near else mix(look.get('sole','#FFFFFF'),'#00264A',.18),'shoe' if not fem else 'flat')
        L=line3(hh,k,A2,.22)
        if fem:
            cv.drawPath(tube(L,0,1.93 if sit else 1.93,lambda u:lerp(15.5,13.5,u) if u<1 else lerp(13.5,14.5,u-1),True,False),F(c))
        else:
            cv.drawPath(tube(L,0,1.97,lambda u:lerp(12.2,8.9,u) if u<1 else lerp(8.9,6.6,u-1),True,False),F(c))
            v1=(hh-k)/np.linalg.norm(hh-k);v2=(A2-k)/np.linalg.norm(A2-k);b=v1+v2;n=np.linalg.norm(b)
            if n>.35:b/=n;p=k+b*2.4;cv.drawPath(spl([p+b*2.,p+v1*1.4,p+v1*4.2-b*.4],False),S(mix(bot,'#000814',.45),.42,.65))
            P,u=L;i=int(np.argmin(abs(u-1.86)));T=P[i]-P[i-3];T/=np.linalg.norm(T);N=np.array([-T[1],T[0]])*3.1;cv.drawLine(*(P[i]-N),*(P[i]+N),S(mix(bot,'#000814',.4),.4,.55))
        return k,A2
    hN=np.array([hx-.8,hy+.5]);hF=np.array([hx+1.4,hy+.5])
    if prop and prop.get('back'):prop['back'](cv)
    resF=arm(shF,aF,False) if aF else None
    if fem and not sit:                         # a long skirt that lives from the two feet
        for f,n in((fF,0),(fN,1)):shoe(cv,f[:2],f[2],look['shoe'] if n else mix(look['shoe'],'#000814',.3),kind='flat')
        l=min(fN[0],fF[0])-6.0;r=max(fN[0],fF[0])+6.6;hm=-5.2;lag=look.get('lag',0.);kn=max(hx+7.5,(hx+r)/2+2.5)
        q=spl([(hx-6.4,hy-9),(hx-8.6,hy+4),(min(hx-8.6,(hx+l)/2-1.5),(hy+hm)/2),(l-lag,hm-1.2),(l+1.5-lag,hm+.6),((l+r)/2,hm+1.5),(r-1.5-lag*.4,hm+.4),(r-lag*.4,hm-1.4),(kn,(hy+hm)/2-2),(hx+8.2,hy+3),(hx+6.2,hy-9)]);cv.drawPath(q,F(bot))
        cv.save();cv.clipPath(q,skia.ClipOp.kIntersect,True);cv.drawPath(spl([(hx-1,hy-8),(hx-3,hy+15),((l+r)/2-3,hm+4),(l-9,hm+4),(hx-14,hy)]),F(bds,.55));cv.restore()
        for a,b in((.35,.40),(.68,.70)):cv.drawPath(spl([(hx+lerp(-5,6,a),hy+8),(hx+lerp(-6,8,a),hy+22),(lerp(l,r,b)-lag*.6,hm-.6)],False),S(mix(bot,'#00142b',.4),.42,.5))
    else:
        leg(fF,False,hF);k,_=leg(fN,True,hN)
        if fem and sit:pass
    # the body
    if fem:B=[(-8.2,3),(-7.4,-8),(-9.6,-20),(-9.0,-27.5),(-4,-31.5),(4,-31.5),(9.0,-27.5),(9.2,-20),(7.4,-8),(8.0,3)]
    else:B=[(-9.6,8.6,1),(-8.9,-8),(-10.3,-20),(-9.9,-27),(-6.6,-30.3),(-2.6,-31.8),(2.8,-31.8),(6.8,-30.3),(10.0,-27),(10.2,-19),(9.0,-6),(9.6,8.2,1)]
    if sit:B=[(px,min(py,5.),*r) for px,py,*r in B]
    q=spl([(*Tm(p[0]*w,p[1]),*p[2:]) for p in B]);
    body[0]=q;nk=Tm(.6+1.6*turn*0,-31.);hc=nk+rot((1.5,-11.4),lean+bend+nod*.4)
    if not fem:cv.drawPath(tube(line3(Tm(0,-28),nk,hc+np.array([-.4,4.5])),0,2,lambda u:6.0),F(mix(sk,'#1a0d08',.17)))
    cv.drawPath(q,F(top));cv.save();cv.clipPath(q,skia.ClipOp.kIntersect,True)
    cv.drawPath(spl([Tm(-14,-34),Tm(-5.4*w,-31),Tm(-6.6*w,-16),Tm(-5.0*w,10),Tm(-15,12)]),F(tds,.55));cv.restore()
    if not fem:
        cv.drawPath(spl([Tm(-3.3,-31.9),Tm(.4+turn,-28.6),Tm(3.9,-31.7),Tm(3.2,-33.4),Tm(-2.4,-33.6)]),F(look.get('collar',mix(top,'#FFFFFF',.5))))
        a=1.0+3.0*turn;cv.drawPath(spl([Tm(a,-28.6),Tm(a+.6,-16),Tm(a+.4,-2 if not sit else -4)],False),S(tdk,.42,.5));[cv.drawCircle(*Tm(a+.9,yy),.42,F(tdk,.6)) for yy in(-25,-19,-13)]
        pass
    else:
        pass
    if front:front(cv,Tm)
    def headd():
        cv.save();cv.translate(*hc);cv.rotate(lean*.35+tilt+nod);cv.scale(look.get('hz',1.06),look.get('hz',1.06));head(cv,look,1,yaw,talk,blink,brow,smile,gaze);cv.restore()
    def drape():
        c=look['scarf'];cs=mix(c,'#00264A',.20);cl=mix(c,'#00264A',.36)
        q=spl([hc+np.array([-6.6,5]),Tm(-10.2*w,-27),Tm(-11.3*w,-19),Tm(-7.6*w,-13.2),Tm(1.5,-10.6),Tm(8.6*w,-14.8),Tm(10.9*w,-21),Tm(9.2*w,-28),hc+np.array([6.4,6.5]),hc+np.array([0,9])]);cv.drawPath(q,F(c))
        cv.save();cv.clipPath(q,skia.ClipOp.kIntersect,True);cv.drawPath(spl([hc+np.array([-9,2]),hc+np.array([-3.6,9]),Tm(-5.6*w,-22),Tm(-4.6*w,-10),Tm(-16,-8),Tm(-16,-30)]),F(cs,.6));cv.restore()
        cv.drawPath(spl([hc+np.array([5.2,8.6]),Tm(1.5,-26.5),Tm(-5.6*w,-21.5),Tm(-8.6*w,-19)],False),S(cl,.46,.55));cv.drawPath(spl([hc+np.array([5.6,10.4]),Tm(4.4,-22.5),Tm(-1.0,-15.5)],False),S(cl,.46,.5))
    ov=False
    if aN and aN[0]=='t':ov=ik(shN,(aN[1],aN[2]),UA,FA,(aN[5] if len(aN)>5 else 1))[0][1]<shN[1]-1.5
    if fem:
        r=arm(shN,aN,True) if aN else None;drape();ov or headd()
        if fore:
            L,W,hw,c=fore[0];hw();cv.drawPath(tube(L,.8,1.95,lambda u:W(u)+1.0+max(0,u-1)*2.0,True,False),F(c));sc=look['scarf'];sq=tube(L,.06,1.0,lambda u:8.8+u*2.8,True,True);cv.save();cv.translate(.5,1.1);cv.drawPath(sq,F(mix(sc,'#00264A',.34)));cv.restore();cv.drawPath(sq,F(mix(sc,'#00264A',.04)));P,u=L;i=int(np.argmin(abs(u-1.92)));T=P[i]-P[i-3];T/=np.linalg.norm(T);N=np.array([-T[1],T[0]])*2.9;cv.drawLine(*(P[i]-N),*(P[i]+N),S(tdk,.55,.5))
        ov and headd()
    elif ov:r=arm(shN,aN,True);headd()
    else:
        headd();r=arm(shN,aN,True) if aN else None
    if prop and prop.get('near') and r:prop['near'](cv,*r)
    if prop and prop.get('far') and resF:prop['far'](cv,*resF)
    cv.restore();return dict(near=r,far=resF)
# ---- walking: the feet stand still on the ground, everything else follows from them
class Walk:
    def __init__(W,falls,s,sw=.80,lift=5.,fps=240,end=16.,t0=-1.5,floor=None):
        """falls: (t,x,y,flat) one foot after the other, world px"""
        W.s=s;W.f=falls;W.c=lambda u:0. if floor is None else -.8*deg(math.atan((floor(u-4*s)-floor(u+4*s))/(8*s)));W.t0=t0;W.fps=fps;T=np.arange(t0,end,1/fps);W.T=T;n=len(T);W.foot=np.zeros((2,n,3))
        for side in(0,1):
            fl=[(i,f) for i,f in enumerate(falls) if i%2==side]
            for j,t in enumerate(T):
                W.foot[side,j]=W._foot(t,fl,falls,sw,lift)
        from scipy.interpolate import PchipInterpolator as PI
        from scipy.ndimage import gaussian_filter1d as g
        tt=[falls[0][0]-1]+[(falls[i][0]) for i in range(1,len(falls))]+[falls[-1][0]+.45];xx=[(falls[0][1]+falls[1][1])/2]+[(falls[i][1]+falls[i-1][1])/2 for i in range(1,len(falls))]
        xx+= [xx[-1]];W.x=g(PI(tt,xx,extrapolate=True)(np.clip(T,tt[0],tt[-1])),.055*fps)
        L=(TH+SH)*.996*s;y=np.full(n,-1e9)
        for sd in(0,1):
            A=W.foot[sd];dx=A[:,0]-W.x;y=np.maximum(y,A[:,1]-np.sqrt(np.maximum((L*.35)**2,L*L-dx*dx)))
        h_=g(y,.060*fps);W.hy=g(np.maximum(h_,y),.030*fps)+.004*L
        W.vx=np.gradient(W.x)*fps
    def _foot(W,t,fl,al,sw,lift):
        s=W.s
        def stand(i,f,t):      # the ankle while this foot carries
            nx=al[i+1][0] if i+1<len(al) else 1e9;p=0.
            if t<f[0]+.14 and not f[3]:p=-20*(1-ss((t-f[0])/.14))
            if i+2<len(al):
                q=nx-f[0];t1=nx-.40*q;t2=al[i+2][0]-(al[i+2][0]-nx)*sw
                if t>t1:p=max(p,0)+(24*((t-t1)/(nx-t1))**1.7 if t<nx else 24+34*min(1.,(t-nx)/max(.01,t2-nx)))
            c=W.c(f[1]);p=(max(0.,p) if abs(c)>2 else p);pv=HEEL if p<0 else BALL;p+=c;A=np.array([f[1],f[2]])/s+(pv-np.array([0,AH]))-rot(pv,p) ;return np.array([A[0]*s,A[1]*s,p])
        for (i,f),(k,g) in zip(fl,fl[1:]):
            T0=g[0]-(g[0]-al[i+1][0])*sw       # leaves the ground
            if t<T0:return stand(i,f,t)
            if t<g[0]:
                a=stand(i,f,T0);b=stand(k,g,g[0]);u=(t-T0)/(g[0]-T0);e=u*u*(3-2*u);up=g[2]<f[2]-1
                X=lerp(a[0],b[0],e if not up else ss(u*.98+.01));yy=lerp(a[1],b[1],ss(min(1,u*(1.3 if abs(W.c(f[1]))>2 else 1.55))) if up else e)-(lift+(5 if up else 0))*s*sin(math.pi*u)**1.2;p=lerp(a[2],b[2],ss(min(1,u*1.12)))
                return np.array([X,yy,p])
        i,f=fl[-1];return stand(i,f,t)
    def at(W,t):
        j=(t-W.t0)*W.fps;j=max(0,min(len(W.T)-2,j));i=int(j);k=j-i;I=lambda a:a[i]*(1-k)+a[i+1]*k
        return I(W.x),I(W.hy),I(W.foot[0]),I(W.foot[1]),I(W.vx)
# ================================================================ the ones who live in it
CO='#FF7A59';WH='#FFFFFF';DK='#0B2E52'
class Cols:
    """the colours of the film from the tone of the skill"""
    def __init__(s,T): s.BL,s.LB,s.NV,s.SD=T.bd,T.b,T.bn,T.sd;s.CO,s.WH,s.DK=CO,WH,DK;s.LT=mix(s.LB,WH,.80);s.PB=mix(s.LB,WH,.45);s.SL=mix(s.SD,WH,.55);s.all=(s.LB,s.SD,s.CO,s.NV,s.PB,s.BL)
SKN=('#8A5636','#6F4229','#9C6643','#7C4A2E')
KINDS=('nin','gabadh','hooyo','oday','ayeeyo','wiil','gabadh_yar')
def look(K,kind='nin',v=0):
    """who = nin gabadh hooyo oday ayeeyo wiil gabadh_yar; v = another person of the same kind"""
    v=int(v);sk=SKN[(v*3+sum(map(ord,kind)))%4]
    if kind=='oday':L=dict(kind='m',skin=sk,top=(WH,K.SL)[v%2],bot=(K.NV,DK)[v%2],shoe=DK,cap=WH,cap2=('#E0A23C',K.LB)[v%2],beard='#D9DEE4',brow='#B9C0C8',collar='#D9E9F6')
    elif kind=='ayeeyo':L=dict(kind='old_w',skin=sk,top=(K.SD,K.PB)[v%2],bot=(K.SD,K.PB)[v%2],shoe=DK,scarf=('#F7FAFD',K.NV)[v%2])
    elif kind=='wiil':L=dict(kind='m',skin=sk,top=(K.SD,CO,K.PB)[v%3],bot=(K.NV,DK,K.BL)[v%3],shoe=DK,hair='#1b1512',sleeve='short',hz=1.24,kid=1)
    elif kind=='gabadh_yar':a=((K.LB,CO),(K.BL,K.SD),(CO,K.NV))[v%3];L=dict(kind='g',skin=sk,top=a[0],bot=a[0],shoe=K.NV,scarf=a[1],hz=1.24,kid=1)
    elif kind in('hooyo','gabadh'):
        a=((K.BL,K.BL,K.SD),(mix(K.LB,WH,.86),mix(K.LB,WH,.86),K.SD),(WH,K.BL,CO),(K.LB,K.NV,K.NV),(K.SD,K.SD,K.BL),(CO,CO,K.SL))[(v+(3 if kind=='gabadh' else 0))%6];L=dict(kind='w',skin=sk,top=a[0],bot=a[1],shoe=DK,scarf=a[2])
    else:
        L=(dict(top=WH,bot=K.NV,cap=WH,cap2=K.LB,beard='#241712',collar='#D9E9F6'),dict(top=K.LB,bot='#17324F',hair='#1b1512',sleeve='short',sole=WH),dict(top=CO,bot=K.NV,hair='#1b1512',sleeve='short'),dict(top=K.SD,bot=K.NV,cap=WH,cap2='#E0A23C',beard='#241712',sleeve='short',collar=K.SL),dict(top=K.BL,bot=DK,hair='#1b1512',beard='#241712',collar=K.PB))[v%5];L.update(kind='m',skin=sk,shoe=DK)
    return L
def blink(t,ph): u=(t+ph)%3.4;return max(0.,1-abs(u-.12)/.085) if u<.24 else 0.
def talk(t,a,b,ph=0): return ss((t-a)/.15)*ss((b-t)/.2)*(.42+.38*sin(t*17+ph)+.20*sin(t*27.3+ph*2)) if a<t<b else 0.
RN,RF=np.array([-4.5,-50.5]),np.array([12.5,-55.])
def _to(q,rest,sh,x,y,s,d):
    """q=(k,X,Y,hand,wrist): the hand goes k (0..1) of the way from rest to the place X,Y of the picture"""
    if not q or q[0]<=.001:return ('t',*rest,HAND['relax'],6,1)
    k,X,Y,h=q[:4];wa=q[4] if len(q)>4 else 0;v=np.array([(X-x)/(s*d),(Y-y)/s])-sh;n=np.linalg.norm(v)
    if n>27.8:v*=27.8/n
    p=rest+(sh+v-rest)*k;p[0]+=3.*math.sin(math.pi*min(1.,max(0.,k)));up=ss((-v[1]-3)/9)
    if up>.001:
        r0=rest-sh;a0=math.atan2(r0[0],r0[1]);a1=math.atan2(v[0],v[1]);a1=a1-2*math.pi if a1>0 and v[0]<-1 else a1;aa=a0+(a1-a0)*k;rr=np.linalg.norm(r0)*(1-k)+np.linalg.norm(v)*k;p=p*(1-up)+(sh+np.array([sin(aa),cos(aa)])*rr)*up
    H=np.array(HAND['relax'],float);return ('t',*p,tuple(H+(np.array(HAND[h],float)-H)*min(1.,max(0.,k*1.25-.1))),6+(wa-6)*k,q[5] if len(q)>5 else 1,q[5] if len(q)>5 else 1)
def _shade(cv,x,y,w,a=.15):cv.drawOval(skia.Rect.MakeLTRB(x-w,y-w*.12,x+w,y+w*.13),F('#0A4A80',a))
def man(cv,L,x,y,h,t,d=1,n=None,f=None,ph=0.,yaw=.68,nod=0.,tilt=0.,say=0.,smile=.75,lean=0.,bend=1.5,turn=.5,near=None,far=None,crouch=0.,shade=True,al=1.,gaze=0.):
    """somebody who stands: feet at x,y, h pixels high, d 1 looks right. n, f = the near and the far hand (see _to); near, far = what the hand holds: a function (cv, wrist, angle, elbow) in his own units (1/104 of h)"""
    s=h/104.;fem=L['kind'] in('w','g','old_w');hy=(-51. if fem else -52.3)+crouch
    if shade:_shade(cv,x,y,h*.17)
    sn=np.array([-1.4-6.4*turn,hy-28.]);sf=np.array([2.+6.4*turn,hy-28.])
    return person(cv,L,x,y,s,d,hip=(-crouch*.25,hy),lean=lean+.9*sin(t*1.1+ph),bend=bend,fN=(-6.2,-4.6,0),fF=(6.2,-4.6,0),aN=_to(n,RN+np.array([.8*sin(t*1.2+ph),0]),sn,x,y,s,d),aF=_to(f,RF+np.array([.7*sin(t*1.4+ph),.8*sin(t*1.7+ph)]),sf,x,y,s,d),yaw=yaw,tilt=tilt+1.4*sin(t*.9+ph),nod=nod+1.5*sin(t*1.6+ph),talk=say,blink=blink(t,ph),smile=smile,turn=turn,breath=.8*sin(t*1.8+ph),prop=dict(near=near,far=far),gaze=gaze)
class Go:
    """somebody who walks from x0 to x1 between the seconds t0 and t1 and then stands there. floor(x) = the height of the ground"""
    def __init__(G,x0,x1,y,h,t0,t1,floor=None,on=False):
        G.d=1 if x1>=x0 else -1;s=G.s=h/104.;a,b=x0*G.d,x1*G.d;D=b-a;fy=(lambda u:floor(u*G.d)) if floor else (lambda u:y);n=max(1,int(round(max((t1-t0)/.56,D/(40*s)))));G.sl=abs(fy(b)-fy(a))/max(1.,D);n=max(n,min(int((t1-t0)/.38),int(round(D/(40*s)*(1+1.1*G.sl)))));dt=(t1-t0)/n;q=6.2*s;f=[(t0-1.4,a-q,fy(a-q),0),(t0-.7,a+q,fy(a+q),0)] if not on else [(t0-dt,a+q-D/n,y,0),(t0,a+q,y,0)]
        for j in range(1,n+1):u=a+q+D*j/n;f.append((t0+dt*j,u,fy(u),0))
        f.append((t1+.42,b-q,fy(b-q),0));G.W=Walk(f,s,sw=.84,lift=4.5,fps=120,end=t1+1.6,t0=t0-1.2,floor=fy if floor else None);G.t0,G.t1=t0,t1;G.h=h;G.fy=fy
    def x(G,t):return G.W.at(t)[0]*G.d
    def draw(G,cv,L,t,n=None,f=None,ph=0.,near=None,far=None,shade=True,**k):
        W,s,d=G.W,G.s,G.d;x,hy,fa,fb,v=W.at(t);fem=L['kind'] in('w','g','old_w');y=max(fa[1],fb[1])+4.6*s if False else 0.;go=ss((t-G.t0+.1)/.4)*ss((G.t1+.35-t)/.5);st=1-go
        def p(i,dt):q=W.at(t-dt);return (q[2+i][0]-q[0])/s
        A,B=[sum(p(i,.03+.04*j) for j in range(4))/4 for i in(0,1)];ar=lambda v,far:(1.18*v if v>0 else (2.05 if far else 1.10)*v)+2.;el=lambda v:11+.95*max(0.,v+6)
        sN,sF=ar(B,0)*go,ar(A,1)*go;bN,bF=el(B),el(A)
        tu=.18+.32*st;Yb=G.fy(x) if hasattr(G,'fy') else G.y;hl=(hy-Yb)/s;w=lambda sh,a,b:sh+np.array([sin(rad(a))*UA+sin(rad(a+b))*FA,cos(rad(a))*UA+cos(rad(a+b))*FA])
        sn=np.array([-1.4-6.4*tu,hl-28.]);sf=np.array([2.+6.4*tu,hl-28.]);rn=w(sn,sN,bN)*go+(sn+np.array([2.,28.]))*st;rf=w(sf,sF,bF)*go+(sf+np.array([5.5,24.]))*st
        X=x*d;cv.save()
        if d<0:cv.scale(-1,1)
        m=lambda q:None if not q else (q[0],q[1]*d,*q[2:]);lo=lambda f:((f[0]-x)/s,(f[1]-Yb)/s,f[2])
        if shade:_shade(cv,x,max(fa[1],fb[1])+4.6*s,s*17)
        kw=dict(yaw=.75,smile=.7);kw.update(k);say=kw.pop('say',0.);nod=kw.pop('nod',0.);tilt=kw.pop('tilt',0.);r=person(cv,dict(L,lag=(1.6+1.0*sin(t*5.4))*go),x,Yb,s,1,hip=(0,hl),lean=(3.0*go+st*.9*sin(t*1.1+ph))*.7+12*getattr(G,'sl',0.)*go,bend=2.*go+1.5*st,fN=lo(fa),fF=lo(fb),aN=_to(m(n),rn,sn,x,Yb,s,1),aF=_to(m(f),rf,sf,x,Yb,s,1),blink=blink(t,ph),turn=tu,shr=(A*.06*go,-A*.06*go),talk=say,nod=nod+1.4*sin(t*1.6+ph)*st,tilt=tilt,breath=.8*sin(t*1.8+ph)*st,prop=dict(near=near,far=far),**kw)
        cv.restore();return X
def circ(x,y,r):q=skia.Path();q.addCircle(x,y,max(.01,r));return q
def RR(x,y,w,h,r):q=skia.Path();q.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,max(.01,w),max(.01,h)),r,r));return q
def soft(cv,q,dy=16,b=16,a=.18):
    p=F('#003A70',a);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,b));cv.save();cv.translate(dy*.4,dy);cv.drawPath(q,p);cv.restore()
def pop(t,a,d=.85,c=.85):
    u=max(0.,min(1.,(t-a)/d));u=u*u*(3-2*u)*.35+u*.65;return 1+(c+1)*(u-1)**3+c*(u-1)**2
def ringseg(cv,x,y,r0,r1,a0,a1,c):
    if a1-a0<.4 or r1<1:return
    w=r1-r0;r=(r0+r1)/2;p=S(c,w);p.setStrokeCap(skia.Paint.kButt_Cap);cv.drawArc(skia.Rect.MakeLTRB(x-r,y-r,x+r,y+r),a0,a1-a0,False,p)
def trim(q,a,b):
    m=skia.PathMeasure(q,False);o=skia.Path();L=m.getLength();m.getSegment(L*a,L*b,o,True);return o
def bust(cv,x,y,R,L,d,t,ph=0.,k=1.,say=0.,yaw=.62,n=None,f=None,nod=0.,smile=.8,z=1.,near=None,far=None,tilt=0.,brow=0.):
    """from the chest up, in a circle of the radius R; the hands go to places of the picture like in man()"""
    s=R*.062*z;kid=L.get('kid');yy=y-.12*R+(94-(5 if kid else 0))*s+(1-k)*R*2.1;sn=np.array([-6.5,-79.]);sf=np.array([7.1,-79.])
    person(cv,L,x,yy,s,d,hip=(0,-51),lean=1.2*sin(t*1.1+ph),bend=1.5,fN=(-6,-4.6,0),fF=(6,-4.6,0),aN=_to(n,RN,sn,x,yy,s,d),aF=_to(f,RF,sf,x,yy,s,d),yaw=yaw,tilt=tilt+2.2*sin(t*.9+ph),nod=nod+1.5*sin(t*1.7+ph),blink=blink(t,ph),smile=smile,talk=say,turn=.8,breath=.8*sin(t*1.8+ph),prop=dict(near=near,far=far),gaze=.3*sin(t*.7+ph),brow=brow)
def disc(cv,x,y,R,c,k,fn=None,t=0.,arcs=(),ca=DK,sh=.12):
    """a circle; what fn paints may stand out above it but not below. arcs = (from, how long, second)"""
    if k<=.01:return
    r=R*k;sh and soft(cv,circ(x,y,r),r*.06,r*.07+1,sh);cv.drawPath(circ(x,y,r),F(c))
    for i,(a,l,g) in enumerate(arcs):
        u=ss((t-g)/1.);rr=r+R*(.075+.05*i)
        if u>.02:cv.drawArc(skia.Rect.MakeLTRB(x-rr,y-rr,x+rr,y+rr),a+7*sin(t*1.1+i),l*u,False,S(ca,max(3.,R*.018)))
    if fn:
        q=skia.Op(circ(x,y,r),(lambda p:(p.addRect(skia.Rect.MakeLTRB(x-r,y-4*r,x+r,y)),p)[1])(skia.Path()),skia.kUnion_PathOp);cv.save();cv.clipPath(q,skia.ClipOp.kIntersect,True);fn(cv);cv.restore()
def leafp(cv,x,y,L,a,c,wd=.30):
    cv.save();cv.translate(x,y);cv.rotate(a);cv.drawPath(spl([(0,0,1),(-L*wd,-L*.38),(-L*wd*.8,-L*.76),(0,-L,1),(L*wd*.8,-L*.76),(L*wd,-L*.38)]),F(c));k=mix(c,WH,.30);cv.drawLine(0,0,0,-L*.90,S(k,L*.014))
    for i in range(1,5):yy=-L*(.14+.15*i);[cv.drawLine(0,yy,j*L*wd*.62,yy-L*.12,S(k,L*.010)) for j in(-1,1)]
    cv.restore()
def acacia(cv,x,y,h,c,t,ph=0.,tr='#5C3B1E',k=1.):
    if k<=.02:return
    h=h*k;sw=sin(t*.9+ph)*h*.006
    for w,top in((.030,(-.16,-.72)),(.030,(.17,-.76)),(.022,(.02,-.80))):
        q=skia.Path();q.moveTo(x-h*w,y);q.cubicTo(x-h*w*.6,y-h*.3,x+h*top[0]*.3,y-h*.42,x+h*top[0]+sw,y+h*top[1]);q.lineTo(x+h*top[0]+h*.018+sw,y+h*top[1]);q.cubicTo(x+h*top[0]*.3+h*.03,y-h*.40,x+h*w*.6,y-h*.25,x+h*w,y);q.close();cv.drawPath(q,F(tr))
    for ox,oy,a,b,cc in((-.26,-.72,.36,.085,mix(c,'#002B52',.25)),(.24,-.77,.40,.09,mix(c,'#002B52',.12)),(0,-.86,.44,.10,c)):
        X=x+ox*h+sw*2;Y=y+oy*h;cv.drawPath(spl([(X-a*h,Y+b*h*.35),(X-a*h*.7,Y-b*h*.6),(X-a*h*.2,Y-b*h*1.0),(X+a*h*.35,Y-b*h*.9),(X+a*h*.8,Y-b*h*.4),(X+a*h,Y+b*h*.4),(X+a*h*.4,Y+b*h*.62),(X-a*h*.3,Y+b*h*.60)]),F(cc))
def laptop(cv,x,y,s,c=DK,dot='#FFC869'):
    P=lambda a,b:(x+a*s,y+b*s);cv.drawPath(spl([(*P(12,0),1),(*P(42,0),1),(*P(42,-1.3),1),(*P(12,-1.3),1)],True,.1),F(mix(c,WH,.35)));cv.drawPath(spl([(*P(23,-1.2),1),P(29.5,-19.5),P(31,-20.6),P(54,-20.6),P(55,-19.5),(*P(48.5,-1.2),1)],True,.35),F(c));cv.drawPath(spl([(*P(48.5,-1.2),1),P(55,-19.5),P(56.2,-19.5),(*P(49.8,-1.2),1)],True,.2),F(mix(c,WH,.3)));cv.drawCircle(*P(39.5,-11),1.5*s,F(dot))
def desk(cv,L,x,y,s,t,ph=0.,say=0.,wave=None,yaw=.72,work=1.,nod=0.,smile=.75):
    """somebody sits at a table whose top is 39 s above y and writes on a laptop; both hands work. wave=(from,to): he lifts the far hand and explains"""
    k1=1.1*sin(t*7+ph)*work;k2=1.1*sin(t*7.9+ph+2)*work;H=np.array(HAND['hold'],float);aN=('t',18.5,-41.8+min(0,k1),HAND['hold'],6,1);aF=('t',26,-42.5+min(0,k2),HAND['hold'],4,1)
    if wave:w=ss((t-wave[0])/.7)*ss((wave[1]-t)/.7);aF=('t',lerp(26,30,w)+3*w*sin(t*3.1),lerp(-42.5,-63,w)+2.4*w*sin(t*2.3),tuple(H+(np.array(HAND['open'],float)-H)*w),lerp(4,-34,w),1)
    person(cv,L,x,y,s,1,hip=(0,-28.5),sit=True,lean=2+sin(t*1.2+ph),bend=6,fN=(20,-4.6,0),fF=(26,-4.6,0),aN=aN,aF=aF,yaw=yaw,nod=nod+1.5*sin(t*1.6+ph),blink=blink(t,ph),smile=smile,talk=say,turn=.55,breath=.8*sin(t*1.8+ph))
