# a small driver for an invisible Chrome: no packages needed
import socket,os,base64,struct,json,subprocess,time,urllib.request,tempfile,shutil
class Tab:
    def __init__(s,port,w=1280,h=900,dpr=1,phone=0):
        u=json.load(urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{port}/json/new?about:blank',method='PUT'))); s.id=u['id']; s.port=port; path=u['webSocketDebuggerUrl'].split(str(port),1)[1]
        s.k=socket.create_connection(('127.0.0.1',port)); s.k.sendall(f'GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\nSec-WebSocket-Version: 13\r\n\r\n'.encode()); b=b''
        while b'\r\n\r\n' not in b: b+=s.k.recv(1)
        s.n=0; s.err=[]; s.bad=[]
        for m in('Page','Runtime','Log','Network'): s(m+'.enable')
        s('Emulation.setDeviceMetricsOverride',width=w,height=h,deviceScaleFactor=dpr,mobile=bool(phone)); 
        if phone: s('Emulation.setTouchEmulationEnabled',enabled=True)
    def rx(s,n):
        b=b''
        while len(b)<n: c=s.k.recv(n-len(b)); assert c,'closed'; b+=c
        return b
    def frame(s):
        out=b''
        while 1:
            a,l=s.rx(2); l&=127
            if l==126: l=struct.unpack('>H',s.rx(2))[0]
            elif l==127: l=struct.unpack('>Q',s.rx(8))[0]
            out+=s.rx(l)
            if a&128: return json.loads(out)
    def send(s,m,**p):
        s.n+=1; d=json.dumps({'id':s.n,'method':m,'params':p}).encode(); k=os.urandom(4); L=len(d); h=b'\x81'+(bytes([128|L]) if L<126 else b'\xfe'+struct.pack('>H',L) if L<65536 else b'\xff'+struct.pack('>Q',L)); s.k.sendall(h+k+bytes(c^k[i%4] for i,c in enumerate(d)))
    def __call__(s,m,**p):
        s.send(m,**p)
        while 1:
            r=s.frame()
            if r.get('id')==s.n:
                if 'error' in r: raise RuntimeError(r['error'])
                return r['result']
            if r.get('method')=='Runtime.exceptionThrown': e=r['params']['exceptionDetails']; s.err.append(e.get('exception',{}).get('description',e['text'])[:300])
            if r.get('method')=='Runtime.consoleAPICalled' and r['params']['type']=='error': s.err.append(str(r['params']['args'])[:300])
            if r.get('method')=='Network.responseReceived' and r['params']['response']['status']>=400: s.bad.append(r['params']['response']['url'])
    def js(s,x):
        r=s('Runtime.evaluate',expression=x,awaitPromise=True,returnByValue=True)
        if 'exceptionDetails' in r: raise RuntimeError(r['exceptionDetails'].get('exception',{}).get('description','?')[:500])
        return r['result'].get('value')
    def go(s,u): s.err=[]; s.bad=[]; s('Page.navigate',url=u)
    def till(s,x,t=60):
        t0=time.time()
        while time.time()-t0<t:
            try:
                if s.js('!!('+x+')'): return round(time.time()-t0,2)
            except RuntimeError: pass
            time.sleep(.05)
        raise TimeoutError(x)
    def shot(s,f): open(f,'wb').write(base64.b64decode(s('Page.captureScreenshot',format='jpeg',quality=85)['data']))
    def close(s): urllib.request.urlopen(f'http://127.0.0.1:{s.port}/json/close/{s.id}'); s.k.close()
class Chrome:
    def __enter__(s,port=9377):
        s.d=tempfile.mkdtemp(prefix='sc-chrome'); s.port=port
        s.p=subprocess.Popen(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new',f'--remote-debugging-port={port}','--remote-allow-origins=*','--user-data-dir='+s.d,'--no-first-run','--disable-extensions','--disable-background-networking','--hide-scrollbars','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for _ in range(100):
            try: urllib.request.urlopen(f'http://127.0.0.1:{port}/json/version'); return s
            except OSError: time.sleep(.1)
        raise SystemExit('Chrome did not start')
    def tab(s,**k): return Tab(s.port,**k)
    def __exit__(s,*a): subprocess.run(['taskkill','/PID',str(s.p.pid),'/T','/F'],capture_output=True); time.sleep(1); shutil.rmtree(s.d,ignore_errors=True)
