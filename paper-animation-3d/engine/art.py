"""3D Paper Animation: the paper art (textures). base() draws the common papers once per project; the rest is drawn when a scene asks for it."""
from . import tex as T
from .common import *
import numpy as np, cv2, math, random, os
from PIL import Image, ImageDraw, ImageFont
def sv(n, a):
    os.makedirs(TEX, exist_ok=True); p = os.path.join(TEX, n + '.png'); Image.fromarray(np.asarray(a).astype(np.uint8)).save(p + '.tmp.png', compress_level=1); os.replace(p + '.tmp.png', p)
def has(n): return os.path.exists(os.path.join(TEX, n + '.png'))
INK=(58,44,32)
def crease(a,seed,k=.10):
    h,w=a.shape[:2]; r=np.random.default_rng(seed); L=np.zeros((h,w),np.float32)
    for f in (1/3,2/3):
        x=int(w*f); L[:,x-2:x+1]+=1; L[:,x+1:x+4]-=1.2
    y=h//2; L[y-2:y+1]+=1; L[y+1:y+4]-=1.2
    L=cv2.GaussianBlur(L,(0,0),2)
    n=T.noise(w,h,w/9,seed,5); g=cv2.Sobel(n,cv2.CV_32F,1,1,ksize=5)
    return np.clip(a.astype(np.float32)*(1+k*L[...,None]*1.3+np.clip(g*2.2,-.07,.07)[...,None]),0,255)
def chart(w,h,landmask,seed,ppu):
    sea=T.paper(w,h,(146,184,180),seed,stains=.8,edge=.05).astype(np.float32)
    land=T.paper(w,h,(226,204,160),seed+1,stains=1.2,edge=.05).astype(np.float32)
    L=cv2.GaussianBlur(landmask,(0,0),1.2).astype(np.float32)[...,None]/255
    # coastal water-lining, like engraved charts
    dist=cv2.distanceTransform(255-landmask,cv2.DIST_L2,5)/ppu
    ln=np.zeros((h,w),np.float32)
    for i in range(9):
        d0=.05+.055*i*(1+i*.10); ln+=np.exp(-((dist-d0)*ppu/1.3)**2)*(.6-.055*i)
    sea=sea*(1-.55*ln[...,None])+np.array((58,92,96))*(.55*ln[...,None])
    sea*= (1-.10*np.exp(-dist/.5))[...,None]
    di=cv2.distanceTransform(landmask,cv2.DIST_L2,5)/ppu
    tint=np.exp(-di/.16)[...,None]*.55*(di>0)[...,None]
    land=land*(1-tint)+np.array((206,128,84))*tint
    a=sea*(1-L)+land*L
    e=(cv2.morphologyEx(landmask,cv2.MORPH_GRADIENT,np.ones((5,5),np.uint8))>0)
    a[e]=np.array(INK)
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(im); r=random.Random(seed)
    for x in np.arange(ppu*.7,w,ppu*2.3): d.line((x,0,x,h),fill=(104,92,72),width=2)
    for y in np.arange(ppu*.9,h,ppu*2.3): d.line((0,y,w,y),fill=(104,92,72),width=2)
    # rhumb lines
    for cx,cy in ((w*.32,h*.42),(w*.8,h*.2)):
        for k in range(16):
            t=k*math.pi/8+.1; d.line((cx,cy,cx+math.cos(t)*w,cy+math.sin(t)*w),fill=(122,124,106),width=1)
    def onland(x,y): x,y=int(x),int(y); return 0<=x<w and 0<=y<h and landmask[y,x]>0
    for _ in range(170):   # roads & rivers
        x,y=r.uniform(0,w),r.uniform(0,h); t=r.uniform(0,6.28); pts=[]
        for _ in range(r.randint(15,60)):
            if not onland(x,y): break
            pts.append((x,y)); t+=r.gauss(0,.35); x+=math.cos(t)*ppu*.07; y+=math.sin(t)*ppu*.07
        if len(pts)>5: d.line(pts,fill=r.choice([(150,82,54),(120,96,66),(98,120,116),(176,104,70)]),width=r.choice([2,2,3]))
    for _ in range(260):
        x,y=r.uniform(0,w),r.uniform(0,h)
        if onland(x,y):
            q=r.random()
            if q<.45:
                d.ellipse((x-4,y-4,x+4,y+4),outline=INK,width=2); d.text((x+8,y-9),T.gib(r,1).capitalize()[:8],font=T.F('serif-r',int(ppu*r.choice([.07,.08,.1]))),fill=INK)
            else:  # hachured hills
                for k in range(7):
                    xx=x+k*ppu*.03; hh=ppu*.09*math.sin((k+1)/8*3.14); d.line((xx,y,xx-ppu*.02,y+hh),fill=(120,98,70),width=2)
        elif r.random()<.7: d.text((x,y),str(r.randint(3,98)),font=T.F('serif-r',int(ppu*.07)),fill=(84,104,102))
    for (tx,ty,s) in [(r.uniform(.1,.8)*w,r.uniform(.1,.9)*h,r.choice([.16,.22])) for _ in range(9)]:
        d.text((tx,ty),'  '.join(T.gib(r,1).upper()[:7]),font=T.F('serif-r',int(ppu*s)),fill=(92,74,54))
    a=np.array(im).astype(np.float32)
    b=int(ppu*.12); 
    im=Image.fromarray(a.astype(np.uint8)); d=ImageDraw.Draw(im)
    for q,ww in ((b,5),(b*1.6,2)): d.rectangle((q,q,w-q,h-q),outline=INK,width=ww)
    return crease(np.array(im),seed)
def label(name,lines,w,h,base,cols,seed,fnt='anton'):
    a=T.paper(w,h,base,seed,stains=1,edge=.2,grain=1.3); im=Image.fromarray(a); d=ImageDraw.Draw(im); n=len(lines)
    for i,t in enumerate(lines):
        fs=int(h/n*.66); f=T.F(fnt,fs)
        while d.textlength(t,font=f)>w*.84: fs-=4; f=T.F(fnt,fs)
        d.text((w/2,h*(i+.5)/n+ (h*.02 if n>1 and i==0 else 0)),t,font=f,fill=cols[i],anchor='mm')
    b=np.array(im).astype(np.float32); q=T.noise(w,h,6,seed+1,2)*.65+T.noise(w,h,50,seed+2,3)*.35; k=np.clip((q-.7)*12,0,1)[...,None]
    sv(name,b*(1-k*.75)+a*k*.75)

def base():
    if has('ready'): return
    for i in range(4): sv(f'news{i}',crease(T.newspaper(1500,2000,40+i),i,.08))
    sv('deskA',T.collage(3200,2000,7,9))
    def letter(w,h,seed):
        a=T.paper(w,h,random.Random(seed).choice([(222,204,166),(208,186,144),(230,214,180)]),seed,stains=1.6,edge=.35); im=Image.fromarray(a); d=ImageDraw.Draw(im); r=random.Random(seed)
        y=h*.1
        while y<h*.88:
            if r.random()<.1: y+=h*.04; continue
            x=w*.09; X=w*r.uniform(.75,.92); pts=[]
            while x<X:
                if r.random()<.12: 
                    if len(pts)>2: d.line(pts,fill=(70,50,36),width=3)
                    pts=[]; x+=w*.018
                pts.append((x,y+r.gauss(0,h*.0045)-(h*.012 if r.random()<.14 else 0))); x+=w*.0055
            if len(pts)>2: d.line(pts,fill=(70,50,36),width=3)
            y+=h*.034
        if r.random()<.6:
            cx,cy=w*.76,h*.15
            for q in (.075,.06): d.ellipse((cx-w*q,cy-w*q,cx+w*q,cy+w*q),outline=(140,70,52),width=4)
        return crease(np.array(im),seed,.09)
    for i in range(4): sv(f'letter{i}',letter(1100,1500,60+i))
    def photo(w,h,seed):
        g=T.fake_photo(w,h,seed); dots=T.halftone(g,6).astype(np.float32)[...,None]/255
        a=T.paper(w,h,(214,196,160),seed).astype(np.float32); a=a*(1-.9*dots)+np.array((40,33,27))*.9*dots
        return cv2.copyMakeBorder(a.astype(np.uint8),36,36,36,36,cv2.BORDER_CONSTANT,value=(222,208,178))
    for i,s in enumerate((3,8,12,21)): sv(f'photo{i}',photo(900,640,s))
    # engraved planks (tile)
    def planks(w,h,seed,rows,base=(168,140,104),dark=.9,red=False):
        a=T.paper(w,h,base,seed,edge=0,stains=1.2).astype(np.float32); r=random.Random(seed)
        im=Image.fromarray(a.astype(np.uint8)); d=ImageDraw.Draw(im); rh=h/rows
        if red: d.rectangle((0,h*.74,w,h),fill=(112,46,34)); d.line((0,h*.74,w,h*.74),fill=(216,196,158),width=7)
        for i in range(rows):
            y=i*rh
            for k in range(26):  # grain
                yy=y+r.uniform(.08,.95)*rh; x=r.uniform(-.1,1)*w; L=r.uniform(.03,.3)*w
                pts=[(x+j*L/8,yy+r.gauss(0,1.1)) for j in range(9)]; d.line(pts,fill=(84,62,44),width=r.choice([1,1,2]))
            for k in range(7): d.line((0,y+k*rh*.035,w,y+k*rh*.035),fill=(62-k*0+k*8,46+k*7,34+k*6),width=2)
            x=r.uniform(0,.2)*w
            while x<w:
                d.line((x,y,x,y+rh),fill=(44,32,24),width=4)
                for q in (.3,.7):
                    for s in (-9,9): d.ellipse((x+s-2,y+q*rh-2,x+s+2,y+q*rh+2),fill=(40,30,22))
                x+=r.uniform(.16,.3)*w
        return np.array(im)
    hs=planks(3000,760,5,12,red=True); im=Image.fromarray(hs); d=ImageDraw.Draw(im)
    for k in range(13):
        x=360+k*185; y=300
        d.ellipse((x-30,y-30,x+30,y+30),fill=(206,184,144),outline=(34,26,20),width=5); d.ellipse((x-19,y-19,x+19,y+19),fill=(30,24,20)); d.arc((x-12,y-12,x+12,y+12),180,270,fill=(200,186,150),width=3)
    a=np.array(im).astype(np.float32); sh=np.linspace(0,1,3000); v=np.linspace(0,1,760)[:,None]
    a*= (.62+.42*np.clip(np.minimum(sh,1-sh)*5,0,1)*(1.05-.35*v))[...,None]
    sv('hull',np.clip(a,0,255)); sv('planks',planks(1024,1024,9,9,base=(192,162,120))); sv('planksL',planks(1024,1024,19,7,base=(206,182,142)))
    # masonry facade variants with arches
    def facade(w,h,seed,floors,cols,base=(222,206,172),door=True):
        a=T.paper(w,h,base,seed,edge=.12,stains=1); im=Image.fromarray(a); d=ImageDraw.Draw(im); r=random.Random(seed); bh=34
        for j in range(h//bh+1):
            d.line((0,j*bh,w,j*bh),fill=(164,142,108),width=2); x=-r.uniform(0,60)
            while x<w: d.line((x,j*bh,x,j*bh+bh),fill=(164,142,108),width=2); x+=r.uniform(50,96)
            for _ in range(3):
                x=r.uniform(0,w)
                for k in range(6): d.line((x+k*6,j*bh+5,x+k*6-9,j*bh+bh-5),fill=(146,122,90),width=1)
        fh=h/floors
        def arch(cx,by,aw,ah,fr):
            def shape(q,c):
                d.rectangle((cx-aw/2-q,by-ah+aw/2,cx+aw/2+q,by),fill=c); d.polygon([(cx-aw/2-q,by-ah+aw/2+1)]+[(cx-(aw/2+q)*math.cos(t),by-ah+aw/2-(aw*.62+q)*math.sin(t)**.9) for t in np.linspace(0,math.pi,24)],fill=c)
            shape(fr,(92,70,50)); shape(fr-4,(236,222,190)); shape(4,(60,44,32)); shape(0,(38,29,23))
            if ah<fh*.62:
                for k in range(1,4): x=cx-aw/2+k*aw/4; d.line((x,by-ah*.75,x,by),fill=(150,118,82),width=3)
                for k in range(1,5): y=by-k*ah/6; d.line((cx-aw/2,y,cx+aw/2,y),fill=(150,118,82),width=3)
        for f in range(floors):
            by=h-f*fh
            for c in range(cols):
                cx=(c+.5)*w/cols
                if f==0: arch(cx,by,w/cols*.5,fh*.78,13)
                else: arch(cx,by-fh*.2,w/cols*.36,fh*.5,11)
            if f: 
                for k,c in enumerate(((92,70,50),(238,224,194),(238,224,194),(120,94,66))): d.line((0,by+k*6,w,by+k*6),fill=c,width=6)
        a=np.array(im).astype(np.float32)*(.86+.18*T.noise(w,h,200,seed,4))[...,None]
        return np.clip(a,0,255)
    sv('fac0',facade(1200,800,1,2,4)); sv('fac1',facade(900,1200,2,3,3,(214,190,148))); sv('fac2',facade(1400,560,3,1,5,(228,214,184))); sv('fac3',facade(800,800,4,2,2,(202,176,136)))
    def stone(seed,base):
        a=facade(1024,1024,seed,1,1,base); return a
    im=Image.fromarray(T.paper(1024,1024,(224,208,174),77,edge=0)); d=ImageDraw.Draw(im); r=random.Random(3)
    for j in range(24):
        y=j*43; d.line((0,y,1024,y),fill=(158,134,100),width=3); x=-r.uniform(0,60)
        while x<1024: d.line((x,y,x,y+43),fill=(158,134,100),width=3); x+=r.uniform(60,110)
        for _ in range(4):
            x=r.uniform(0,1000)
            for k in range(8): d.line((x+k*6,y+5,x+k*6-10,y+38),fill=(142,118,86),width=1)
    sv('stone',np.array(im))
    sv('kraft',T.paper(1024,1024,(176,136,90),5,grain=1.6,edge=0)); sv('cream',T.paper(1024,1024,(228,212,178),6,grain=1.4,edge=0)); sv('grey',T.paper(1024,1024,(138,132,122),8,grain=1.6,edge=0)); sv('fig',T.paper(512,512,(104,82,62),9,grain=2.2,edge=0))
    sv('sail',np.clip(T.paper(1024,1024,(226,212,182),12,edge=.1).astype(np.float32)*(1-.12*(np.arange(1024)%128<4))[None,:,None],0,255))
    sv('teal',T.paper(1024,512,(120,164,162),14,edge=0)); sv('foam',T.paper(1024,512,(204,218,204),15,edge=0))
    sv('red',T.paper(1024,1024,(158,42,28),16,grain=1.8,edge=0))
    ik=T.paper(1400,1000,(38,32,27),17,grain=1.8,edge=0).astype(np.float32); n=T.noise(1400,1000,7,18,2)*.62+T.noise(1400,1000,60,19,4)*.38; hole=np.clip((n-.70)*14,0,1)[...,None]
    sv('ink',ik*(1-hole)+np.array((206,186,148))*hole)

    pg=T.paper(1024,512,(214,194,154),61,edge=0).astype(np.float32); r=np.random.default_rng(4)
    for y in range(0,512,5): pg[y:y+2]*=r.uniform(.55,.85)
    sv('pageedge',pg); le=T.paper(1024,1024,(96,44,28),62,grain=2,edge=0,stains=2).astype(np.float32); sv('leather',np.clip(le*(.75+.5*T.noise(1024,1024,14,63,3))[...,None],0,255))
    # night
    w,h=3600,1800; a=T.paper(w,h,(38,54,76),64,stains=1.2,grain=1.4,edge=.2); im=Image.fromarray(a); d=ImageDraw.Draw(im); r=random.Random(9)
    for _ in range(420): x,y,s=r.uniform(0,w),r.uniform(0,h),r.choice([2,3,3,4,6]); d.ellipse((x-s,y-s,x+s,y+s),fill=(216,204,170))
    for _ in range(16):
        x,y=r.uniform(0,w),r.uniform(0,h*.8); pts=[(x,y)]
        for _ in range(r.randint(3,6)): x+=r.uniform(-150,190); y+=r.uniform(-120,120); pts.append((x,y))
        d.line(pts,fill=(150,156,150),width=3)
        for x,y in pts: d.ellipse((x-9,y-9,x+9,y+9),fill=(228,214,176))
    for cx,cy,R0 in ((900,700,420),(2600,900,560)):
        for k in (1,.96,.7,.4): d.ellipse((cx-R0*k,cy-R0*k,cx+R0*k,cy+R0*k),outline=(112,124,132),width=3)
        for k in range(24): t=k*math.pi/12; d.line((cx+R0*.7*math.cos(t),cy+R0*.7*math.sin(t),cx+R0*math.cos(t),cy+R0*math.sin(t)),fill=(112,124,132),width=2)
    sv('night',np.array(im))
    def flat(n,c,s): sv(n,T.paper(1024,512,c,s,edge=0,grain=1.6))
    flat('sea1',(34,58,82),71); flat('sea2',(52,88,108),72); flat('sea3',(84,126,136),73); flat('navy',(56,72,96),74)
    def cloth(n,bg,cols,s):
        im=Image.fromarray(T.paper(1024,1024,bg,s,edge=0,grain=1.2)); d=ImageDraw.Draw(im); y=0; r=random.Random(s)
        while y<1024:
            c=r.choice(cols); hh=r.choice([10,18,34,60]); d.rectangle((0,y,1024,y+hh),fill=c); y+=hh+r.choice([14,26,48])
            if r.random()<.5:
                for x in range(0,1024,40): d.polygon([(x,y),(x+20,y-14),(x+40,y),(x+20,y+14)],fill=r.choice(cols))
                y+=26
        a=np.array(im).astype(np.float32); w1=(np.arange(1024)%6<3); a*=(1-.10*w1)[None,:,None]; a*=(1-.10*w1)[:,None,None]; sv(n,a)
    cloth('cl0',(222,206,170),[(150,44,30),(60,46,36)],81); cloth('cl1',(150,46,32),[(226,206,166),(60,40,32),(206,150,70)],82); cloth('cl2',(52,74,98),[(222,206,170),(176,120,60)],83); cloth('cl3',(204,160,92),[(120,40,28),(70,52,38)],84)

    sv('ready',np.zeros((4,4,3)))
D = (36, 29, 24); RR = (150, 38, 26)
def label_tex(lines, wpx, hpx, kraft=False, seed=1):
    n = 'lab_' + norm('_'.join(lines))[:40] + f'_{wpx}x{hpx}{int(kraft)}'
    if not has(n): label(n, lines, wpx, hpx, (206, 170, 118) if kraft else (226, 208, 170), [D] + [RR] * (len(lines) - 1), seed)
    return n
def land_mask(lon0, lat0, w, h, ppu, k, x0, y1):
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    for c in T.world():
        for poly in c['p']:
            ring = [(((lo - lon0) * k - x0) * ppu, (y1 - (la - lat0) * k) * ppu) for lo, la in poly[0]]
            if len(ring) > 2: d.polygon(ring, fill=255)
    m = np.array(m); n = T.noise(w, h, 36, 5, 3); b = cv2.GaussianBlur(m, (0, 0), 4).astype(np.float32) / 255
    return ((b + (n - .5) * .3) > .5).astype(np.uint8) * 255
def map_tex(name, lon0, lat0, lon1, lat1, k, seed=51, ppu=190):
    """an old chart of a real part of the world, k = table units per degree"""
    W, H = (lon1 - lon0) * k, (lat1 - lat0) * k; ppu = min(ppu, 3900 / max(W, H))
    if not has(name): sv(name, chart(int(W * ppu), int(H * ppu), land_mask(lon0, lat0, int(W * ppu), int(H * ppu), ppu, k, 0, H), seed, ppu))
def coast_tex(name, W, H, coast, seed=53, ppu=200, frame=None):
    """an invented shore: coast = [(y, x)] from the front to the back, sea on the left, land on the right; no coast: only land"""
    if has(name): return
    ppu = min(ppu, 3900 / max(W, H)); w, h = int(W * ppu), int(H * ppu); yy = np.linspace(H / 2, -H / 2, h)[:, None]; xx = np.linspace(-W / 2, W / 2, w)[None, :]
    if coast:
        ys, xs = zip(*sorted(coast)); co = np.interp(yy[:, 0], ys, xs)[:, None]; n = T.noise(w, h, 200, seed + 5, 5); m = ((xx + (n - .5) * 1.1) > co).astype(np.uint8) * 255
    else: m = np.full((h, w), 255, np.uint8)
    a = chart(w, h, m, seed, ppu)
    if frame == 'book':
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for p0, p1 in ((60, w // 2 - 70), (w // 2 + 70, w - 60)):
            for q, ww, c in ((0, 7, (120, 40, 28)), (16, 3, (58, 44, 32)), (44, 3, (58, 44, 32)), (56, 6, (120, 40, 28))): d.rectangle((p0 + q, 60 + q, p1 - q, h - 60 - q), outline=c, width=ww)
            for x in range(p0 + 24, p1 - 30, 34):
                for y in (92, h - 98): d.polygon([(x + 8, y - 9), (x + 17, y), (x + 8, y + 9), (x - 1, y)], fill=(150, 60, 40))
        u = np.abs(np.linspace(-W / 2, W / 2, w)); a = np.array(im).astype(np.float32) * (1 - .55 * np.exp(-u / .16) - .15 * np.exp(-u / .7))[None, :, None]
    sv(name, np.clip(a, 0, 255))
def picture_tex(name, path, cut=False):
    """a picture of the user as an old halftone print (cut: a PNG with transparency becomes a cut-out figure); returns width/height"""
    im = Image.open(path).convert('RGBA'); s = 1300 / max(im.size); im = im.resize((max(2, int(im.size[0] * s)), max(2, int(im.size[1] * s))), Image.LANCZOS)
    a = np.array(im); g = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2GRAY); g = cv2.createCLAHE(2.2, (6, 6)).apply(g); g = np.clip((g.astype(np.float32) - 128) * 1.15 + 134, 0, 255).astype(np.uint8)
    dots = T.halftone(g, 5).astype(np.float32)[..., None] / 255; h, w = g.shape; pp = T.paper(w, h, (222, 204, 168), 5, edge=0 if cut else .15).astype(np.float32); tone = pp * (.52 + .48 * g[..., None] / 255)
    out = tone * (1 - .62 * dots) + np.array((38, 31, 26)) * .62 * dots
    if cut: return sv(name, out), a[..., 3], w / h
    out = cv2.copyMakeBorder(np.clip(out, 0, 255).astype(np.uint8), 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(226, 212, 182)); sv(name, out); return None, None, (w + 80) / (h + 80)
