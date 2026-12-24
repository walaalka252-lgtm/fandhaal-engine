"""Big words and small labels on a picture, and a thin line from a word to its thing.
write(S,draw): S = a World, a Place or a Drawn; draw(cv,t,at) paints on the finished picture; at((x,y,z)) = the pixel where a point of the space (or of the surface) is seen now, so that words go with their things."""
from .design import *
def word(cv,txt,font,size,x,y,t,t0,col,align='l',track=0.,out=None,shade=.5,ink='#03060B',step=.030,d=.95):
    """a large word that comes out of the haze, letter by letter, from second t0 (y = the line it stands on). Below it a soft dark, so that it can be read on anything. out=(second, seconds): it goes"""
    if t<t0: return
    shade>0 and kin(cv,txt,font,size,x,y+size*.02,t,t0,lambda a:fill(ink,a*shade,MaskFilter=bmask(size*.13)),align,track,step,d,'blur',out); kin(cv,txt,font,size,x,y,t,t0,col,align,track,step,d,'blur',out)
def label(cv,txt,x,y,t,t0,col,size=30,font='hanken-grotesk-700',align='l',track=.24,out=None):
    """a small line in capitals above or below the large word"""
    lab(cv,txt.upper(),font,size,x,y,t,t0,col,align,track,out)
def leader(cv,x0,y0,x1,y1,k,col,w=2.4,r=6.5):
    """a thin line from a thing (a ring at x0,y0) to its word, k 0..1"""
    if k<=0: return
    cv.drawCircle(x0,y0,r*min(1,k*2.5),stroke(col,w)); cv.drawCircle(x0,y0,r*.40*min(1,k*2.5),fill(col)); d=max(1.,math.hypot(x1-x0,y1-y0)); a=(r+1)/d; q=a+(1-a)*k; cv.drawLine(x0+(x1-x0)*a,y0+(y1-y0)*a,x0+(x1-x0)*q,y0+(y1-y0)*q,stroke(col,w,.95))
def onto(im,draw):
    a=np.ascontiguousarray(np.dstack([np.clip(im,0,255).astype(np.uint8),np.full(im.shape[:2],255,np.uint8)])); sf,cv=on(a); draw(cv); sf.flushAndSubmit(); return a[...,:3]
def write(S,draw):
    if hasattr(S,'proj'): S.over=lambda im,e,t:onto(im,lambda cv:draw(cv,t,lambda p:tuple(float(v) for v in S.proj(e,[p])[0][0])))
    elif hasattr(S,'paint'): f=S.paint; S.paint=lambda t:onto(f(t),lambda cv:draw(cv,t,lambda p:p))
    else: S.over=lambda x,c,t:onto(x,lambda cv:draw(cv,t,lambda p:tuple(float(v) for v in S.project(c,[tuple(p)+(0.,)*(3-len(p))])[0][0]))).astype(np.float32)
    return S
