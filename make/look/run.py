# download with many small ranges, hand each finished tile to a worker, stop after argv[1] seconds; safe to run again
import json,os,sys,time,threading,subprocess,urllib.request,concurrent.futures as cf
END=time.time()+float(sys.argv[1]);C=8<<20;D='/root/w/pts/';L=threading.Lock()
key=lambda t:t['u'].split('/')[-1].rsplit('.',1)[0];Q=[t for t in json.load(open('/root/w/plan.json')) if not os.path.exists('/root/w/pc/'+key(t)+'.ok')];print('to do',len(Q),flush=True)
got=[0];t0=time.time();fail=[]
work=cf.ThreadPoolExecutor(3);net=cf.ThreadPoolExecutor(48);slots=threading.Semaphore(8)
def rng(u,o,e):
    for i in range(8):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':f'bytes={o}-{e}'}),timeout=60).read()
            if len(b)==e-o+1:
                with L:got[0]+=len(b)
                return o,b
        except Exception as x:time.sleep(20*(i+1) if '429' in str(x) else 1+i)
    raise Exception('range')
def proc(t,f):
    try:
        r=subprocess.run([sys.executable,'/root/w/src/tile.py',f,json.dumps(t['m'])],capture_output=True,text=True)
        if r.returncode:fail.append(key(t));print('FAIL',key(t),r.stderr[-300:],flush=True)
    finally:slots.release()
def one(t):
    f=D+key(t)+'.laz'
    try:
        if not os.path.exists(f):
            s=int(urllib.request.urlopen(urllib.request.Request(t['u'],method='HEAD'),timeout=60).headers['Content-Length'])
            with open(f+'.p','wb') as h:
                h.truncate(s)
                for x in cf.as_completed([net.submit(rng,t['u'],o,min(o+C,s)-1) for o in range(0,s,C)]):o,b=x.result();h.seek(o);h.write(b)
            os.rename(f+'.p',f)
        work.submit(proc,t,f)
    except Exception as e:print('FAIL dl',key(t),e,flush=True);slots.release()
th=[]
for t in Q:
    slots.acquire()
    if time.time()>END:slots.release();break
    x=threading.Thread(target=one,args=(t,));x.start();th.append(x)
[x.join() for x in th];work.shutdown();print('%.1f GB in %d s'%(got[0]/1e9,time.time()-t0),'left',sum(not os.path.exists('/root/w/pc/'+key(t)+'.ok') for t in Q),flush=True)
