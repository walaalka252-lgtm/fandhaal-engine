"""A small driver for headless Chrome (DevTools protocol) with the Python standard library only."""
import os, sys, json, glob, time, base64, socket, struct, shutil, signal, atexit, tempfile, subprocess, urllib.request

def find():
    """the browser that is already here"""
    e=os.environ.get('MASHIIN_CHROME'); own=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'.chrome','chromium-headless')
    if e and os.path.exists(e): return e
    if os.path.exists(own) and os.access(own,os.X_OK): return own      # fetched by run.py doctor, because none was here or the one here cannot do it
    if os.environ.get('MASHIIN_FETCH'): return None
    for n in ('google-chrome','google-chrome-stable','chromium','chromium-browser','chrome','chrome-headless-shell','microsoft-edge'):
        p=shutil.which(n)
        if p: return p
    L=[]
    for r in ('/opt/pw-browsers','/ms-playwright',os.path.expanduser('~/.cache/ms-playwright'),os.path.expanduser('~/.cache/puppeteer'),'/root/.cache/ms-playwright'):
        for q in ('**/chrome-linux*/chrome','**/chrome-linux*/headless_shell','**/chrome-headless-shell','**/chrome'): L+=sorted(glob.glob(os.path.join(r,q),recursive=True),reverse=True)
    for p in L:
        if os.path.isfile(p) and os.access(p,os.X_OK): return p
    return None

class WS:
    """one websocket, client side"""
    def __init__(s,url):
        h=url.split('//',1)[1]; host,path=h.split('/',1); a,p=host.split(':'); s.s=socket.create_connection((a,int(p)),timeout=600); s.s.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
        k=base64.b64encode(os.urandom(16)).decode(); s.s.sendall(('GET /%s HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n'%(path,host,k)).encode())
        s.f=s.s.makefile('rb',buffering=1<<20)
        while s.f.readline() not in (b'\r\n',b''): pass
    def send(s,t):
        b=t.encode(); n=len(b); m=os.urandom(4); h=b'\x81'+(bytes([128|n]) if n<126 else b'\xfe'+struct.pack('>H',n) if n<65536 else b'\xff'+struct.pack('>Q',n))+m
        if n<4096: b=bytes(c^m[i&3] for i,c in enumerate(b))
        else:
            import numpy as np; x=np.frombuffer(b,np.uint8); b=(x^np.resize(np.frombuffer(m,np.uint8),n)).tobytes()
        s.s.sendall(h+b)
    def recv(s):
        out=[]
        while True:
            h=s.f.read(2)
            if len(h)<2: raise ConnectionError('the browser closed the connection')
            n=h[1]&127
            if n==126: n=struct.unpack('>H',s.f.read(2))[0]
            elif n==127: n=struct.unpack('>Q',s.f.read(8))[0]
            d=s.f.read(n); op=h[0]&15
            if op==8: raise ConnectionError('the browser closed the connection')
            if op in (9,10): continue
            out.append(d)
            if h[0]&128: return b''.join(out)

FLAGS=['--headless=new','--no-sandbox','--disable-gpu-sandbox','--hide-scrollbars','--mute-audio','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-sync','--disable-translate','--disable-component-update','--allow-file-access-from-files','--force-color-profile=srgb','--font-render-hinting=none','--disable-lcd-text','--disable-dev-shm-usage','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows','--force-device-scale-factor=1','--remote-allow-origins=*']
OPEN=[]
def shut():
    """nothing stays open when a page or the whole program fails"""
    for q in list(OPEN): q.close()
atexit.register(shut)
try: signal.signal(signal.SIGTERM,lambda *_: sys.exit(143))
except ValueError: pass
class Page:
    """a page of a given size. P.eval(js) waits for promises; P.shot() gives JPEG or PNG bytes"""
    def __init__(s,url,w,h,gl=False,extra=()):
        exe=find()
        if not exe: raise SystemExit('MISSING: Chrome. Run: python3 run.py doctor')
        s.dir=tempfile.mkdtemp(prefix='mashiin-'); s.w,s.h=w,h
        head=[f for f in FLAGS if not(f=='--headless=new' and ('headless' in os.path.basename(exe) or os.environ.get('MASHIIN_OLD')))]
        if '--headless=new' not in head: head=['--headless']+head
        fl=head+(['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-compositing','--disable-gpu-rasterization','--disable-accelerated-2d-canvas'] if gl else ['--disable-gpu'])+list(extra)
        env=dict(os.environ); lb=os.path.join(os.path.dirname(exe),'al2023','lib')
        if os.path.exists(os.path.join(os.path.dirname(exe),'uselibs')): env['LD_LIBRARY_PATH']=os.pathsep.join(x for x in (env.get('LD_LIBRARY_PATH',''),lb) if x)      # a small computer without these libraries
        s.p=subprocess.Popen([exe]+fl+['--user-data-dir='+s.dir,'--remote-debugging-port=0','--window-size=%d,%d'%(w,h),'about:blank'],stdout=subprocess.DEVNULL,stderr=open(os.path.join(s.dir,'err'),'w'),env=env)
        OPEN.append(s)
        f=os.path.join(s.dir,'DevToolsActivePort'); t=time.time()
        while not (os.path.exists(f) and os.path.getsize(f)>5):
            if s.p.poll() is not None or time.time()-t>60: raise SystemExit('the browser did not start: '+open(os.path.join(s.dir,'err')).read()[-600:])
            time.sleep(.05)
        port=open(f).read().split()[0]; op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        T=[q for q in json.loads(op.open('http://127.0.0.1:%s/json/list'%port,timeout=20).read()) if q['type']=='page']
        s.ws=WS(T[0]['webSocketDebuggerUrl']); s.n=0; s.log=[]; s.call('Page.enable'); s.call('Runtime.enable')
        s.call('Emulation.setDeviceMetricsOverride',width=w,height=h,deviceScaleFactor=1,mobile=False); s.go(url)
    def call(s,m,**k):
        s.n+=1; n=s.n; s.ws.send(json.dumps({'id':n,'method':m,'params':k}))
        while True:
            r=json.loads(s.ws.recv())
            if r.get('id')==n:
                if 'error' in r: raise RuntimeError(m+': '+str(r['error']))
                return r.get('result',{})
            s.event(r)
    def event(s,r):
        if r.get('method')=='Runtime.exceptionThrown': e=r['params']['exceptionDetails']; s.log.append((e.get('exception') or {}).get('description') or e.get('text'))
        elif r.get('method')=='Runtime.consoleAPICalled' and r['params'].get('type') in('error','assert'): s.log.append(' '.join(str(a.get('value',a.get('description',''))) for a in r['params']['args']))
        elif r.get('method')=='Page.loadEventFired': s.loaded=True
    def go(s,url):
        s.loaded=False; s.call('Page.navigate',url=url)
        while not s.loaded: s.event(json.loads(s.ws.recv()))
    def eval(s,js):
        r=s.call('Runtime.evaluate',expression=js,awaitPromise=True,returnByValue=True)
        if 'exceptionDetails' in r: e=r['exceptionDetails']; raise RuntimeError('in the page: '+((e.get('exception') or {}).get('description') or e.get('text',''))[:900])
        return r['result'].get('value')
    def shot(s,q=95,png=False,clip=None):
        k=dict(format='png' if png else 'jpeg',optimizeForSpeed=True)
        if not png: k['quality']=q
        if clip: k['clip']=dict(x=clip[0],y=clip[1],width=clip[2],height=clip[3],scale=clip[4] if len(clip)>4 else 1)
        return base64.b64decode(s.call('Page.captureScreenshot',**k)['data'])
    def close(s):
        if s in OPEN: OPEN.remove(s)
        try: s.ws.s.close()
        except Exception: pass
        s.p.kill(); s.p.wait(); shutil.rmtree(s.dir,ignore_errors=True)
