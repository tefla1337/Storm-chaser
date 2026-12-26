# run.py <map>:<i,j> ... : each square's points (one side by side), then its surface and light, one square at a time
import sys,os,subprocess as sp,threading as th,queue,time
W='/root/w';os.chdir(W);q1=queue.Queue(2);O='cb2';os.makedirs(O,exist_ok=True)
def go(n,m,s,args,**e):
    t=time.time();r=sp.run(['python3',f'scripts/{n}.py',m,s,*args],env={**os.environ,**e},stdout=open(f'log/{m}-{s}-{n}.txt','w'),stderr=sp.STDOUT);print(time.strftime('%H:%M:%S'),n,m,s,'ok' if r.returncode==0 else 'FAILED',int(time.time()-t),flush=True);return r.returncode==0
def a():
    for x in sys.argv[1:]:
        m,s=x.split(':');t=f'{m}-{s.replace(",","_")}'
        if os.path.exists(f'{O}/{m}-t{s.replace(",","_")}-cliff.bin'):continue
        if go('b1',m,s,[],NUMBA_NUM_THREADS='2',OMP_NUM_THREADS='2') and not os.path.exists(f'q/{t}.none'):q1.put((m,s))
    q1.put(None)
def b():
    while (x:=q1.get()):
        m,s=x
        if go('b2',m,s,[],DEPTH='11',TH='4') and go('b4',m,s,[O]):
            t=f'raw/{m}-{s.replace(",","_")}';os.remove(t+'-full.npz');os.remove(t+'-in.npz')
T=[th.Thread(target=f) for f in(a,b)];[t.start() for t in T];[t.join() for t in T];print('DONE',flush=True)
