# tiles.py <map> : same as corr.py for the 2024 scan that is only on USGS's own server (Highlands, Steamboat); a tile is read, cut to the lifts' strips and dropped
import sys,json,io,re,os,time,urllib.request,concurrent.futures as cf,numpy as np,laspy
sys.argv=[sys.argv[0]]+sys.argv[1:];m=sys.argv[1];W=14.;MAPS=__import__('os').path.abspath(__file__+'/../../..')+'/';a,b,c,d,crs=json.load(open(MAPS+'make/box.json'))[m]
low=lambda l:re.search(r'surface|carpet|rope.?tow|magic',l[2]+' '+l[0],re.I)
L=[(l[0],np.array([float(v) for v in re.findall(r'-?[\d.]+',l[1])]).reshape(-1,2)) for l in json.load(open(MAPS+'maps/data.json'))[m]['lifts'] if not low(l)]
def off(P,Q):
    o=np.full(len(P),1e9)
    for p,q in zip(Q,Q[1:]):v=q-p;t=np.clip(((P-p)@v)/max(v@v,1e-9),0,1);o=np.minimum(o,np.hypot(*(P-p-t[:,None]*v).T))
    return o
def dense(Q):return np.concatenate([p+(q-p)*np.linspace(0,1,max(2,int(np.hypot(*(q-p))/8)))[:,None] for p,q in zip(Q,Q[1:])])
D=np.concatenate([dense(q) for _,q in L]);net=cf.ThreadPoolExecutor(24);C=8<<20
def rng(u,o,e):
    for i in range(9):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':f'bytes={o}-{e}'}),timeout=60);return r.read(),r.headers.get('Content-Range')
        except Exception as x:time.sleep(20*(i+1) if '429' in str(x) else 1+i)
    raise Exception('range '+u)
def one(t):
    u=t['u'];f=f'tl/{m}-'+os.path.basename(u)+'.npy'
    if os.path.exists(f):return np.load(f)
    h,_=rng(u,0,374);import struct;xM,xm,yM,ym=struct.unpack('<4d',h[179:211]);X,Y=a+D[:,0],d-D[:,1]
    if not ((X>xm-W)&(X<xM+W)&(Y>ym-W)&(Y<yM+W)).any():return None
    s=t['s'];b_=b''.join(r[0] for r in net.map(lambda q:rng(u,q,min(q+C,s)-1),range(0,s,C)));o=[];n=0
    with laspy.open(io.BytesIO(b_)) as F:
        for l in F.chunk_iterator(4_000_000):
            P=np.c_[np.asarray(l.x)-a,d-np.asarray(l.y)];n+=len(P);lo,hi=P.min(0)-W,P.max(0)+W;A=np.c_[P,np.asarray(l.z),np.asarray(l.classification),np.asarray(l.return_number),np.asarray(l.number_of_returns),np.asarray(l.gps_time)]
            for i,(_,q) in enumerate(L):
                k=np.where(((P>q.min(0)-W)&(P<q.max(0)+W)).all(1))[0]
                if not len(k):continue
                k=k[off(P[k],q)<W];o.append(np.c_[A[k],np.full(len(k),i)])
    r=np.concatenate(o) if o else np.zeros((0,8));np.save(f,r);print(os.path.basename(u),s>>20,'MB',n,len(r),flush=True);return r
os.makedirs('tl',exist_ok=True);T=[t for t in json.load(open(MAPS+'make/look/plan.json')) if 'CONMGaps' in t['u'] and any(q[0]==m for q in t['m'])]
with cf.ThreadPoolExecutor(3) as p:O=[r for r in p.map(one,T) if r is not None]
A=np.concatenate(O);A=A[~np.isin(A[:,3],[7,18])];np.savez(f'pts/{m}-CONMGaps24.npz',a=A,names=np.array([n for n,_ in L]));print(m,len(A),{n:int((A[:,7]==i).sum()) for i,(n,_) in enumerate(L)})
