# corr.py <map> <survey> : every laser hit within 14 m of each lift's mapped line, from the open copy on AWS -> pts/<map>-<survey>.npz
import sys,json,io,re,time,urllib.request,concurrent.futures as cf,numpy as np,laspy
from pyproj import Transformer
m,sv=sys.argv[1:3];only=sys.argv[3:];R='https://s3-us-west-2.amazonaws.com/usgs-lidar-public/'+sv+'/';W=14.
def get(u):
    for k in range(7):
        try:return urllib.request.urlopen(R+u,timeout=60).read()
        except Exception as e:x=e;time.sleep(1+2*k)
    raise x
MAPS=__import__('os').path.abspath(__file__+'/../../..')+'/';a,b,c,d,crs=json.load(open(MAPS+'make/box.json'))[m]
low=lambda l:re.search(r'surface|carpet|rope.?tow|magic',l[2]+' '+l[0],re.I)
L=[(l[0],np.array([float(v) for v in re.findall(r'-?[\d.]+',l[1])]).reshape(-1,2)) for l in json.load(open(MAPS+'maps/data.json'))[m]['lifts'] if not low(l) and (not only or l[0] in only)]
def off(P,Q):   # distance from points to a line of segments
    o=np.full(len(P),1e9)
    for p,q in zip(Q,Q[1:]):v=q-p;t=np.clip(((P-p)@v)/max(v@v,1e-9),0,1);o=np.minimum(o,np.hypot(*(P-p-t[:,None]*v).T))
    return o
def dense(Q):
    o=[]
    for p,q in zip(Q,Q[1:]):n=max(1,int(np.hypot(*(q-p))/8));o.append(p+(q-p)*np.linspace(0,1,n,endpoint=False)[:,None])
    return np.r_[np.concatenate(o),Q[-1:]]
E=json.loads(get('ept.json'));x0,y0,_,x1,_,_=E['bounds'];S=x1-x0;F=Transformer.from_crs(crs,3857,always_xy=True);T=Transformer.from_crs(3857,crs,always_xy=True)
D=np.concatenate([dense(q) for _,q in L]);wx,wy=F.transform(a+D[:,0],d-D[:,1]);pad=(W+4)*1.35
def hit(k):
    n,X,Y,_=map(int,k.split('-'));s=S/2**n;return bool(((wx>x0+X*s-pad)&(wx<x0+(X+1)*s+pad)&(wy>y0+Y*s-pad)&(wy<y0+(Y+1)*s+pad)).any())
def rd(k):
    l=laspy.read(io.BytesIO(get('ept-data/'+k+'.laz')));X,Y=T.transform(np.asarray(l.x),np.asarray(l.y));P=np.c_[X-a,d-Y];z=np.asarray(l.z);o=[]
    A=np.c_[P,z,np.asarray(l.classification),np.asarray(l.return_number),np.asarray(l.number_of_returns),np.asarray(l.gps_time)];lo,hi=P.min(0)-W,P.max(0)+W
    for i,(_,q) in enumerate(L):
        if (q.max(0)<lo).any() or (q.min(0)>hi).any():continue
        w=off(P,q)<W
        if w.any():o.append(np.c_[A[w],np.full(w.sum(),i)])
    return np.concatenate(o) if o else None
t0=time.time();todo=['0-0-0-0'];N=[]
with cf.ThreadPoolExecutor(24) as p:
    while todo:
        nx=[]
        for h in p.map(lambda k:json.loads(get('ept-hierarchy/'+k+'.json')),todo):
            for k,v in h.items():
                if v and hit(k):(nx if v==-1 else N).append(k)
        todo=nx
    print(m,sv,len(N),'nodes','%d s'%(time.time()-t0),flush=True);O=[o for o in p.map(rd,N) if o is not None]
A=np.concatenate(O) if O else np.zeros((0,8));A=A[~np.isin(A[:,3],[7,18])];_,i=np.unique(np.round(A[:,[0,1,2,6,7]],3),axis=0,return_index=True);A=A[i]   # each hit once: the 2018 Alta copy lists every hit twice
np.savez(f'pts/{m}-{sv}.npz',a=A,names=np.array([n for n,_ in L]));print(m,sv,len(A),{n:int((A[:,7]==i).sum()) for i,(n,_) in enumerate(L)},'%d s'%(time.time()-t0),flush=True)
