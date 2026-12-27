import sys,json,io,time,urllib.request,concurrent.futures as cf,numpy as np,laspy
from pyproj import Transformer
from rasterio.warp import transform_bounds
from want import B
from near import *
from rasterio.features import rasterize
def want(m):
    w,h=D[m]["w"],D[m]["h"];return rasterize([(Point(4380,4519).buffer(60),1)],out_shape=(h//8+2,w//8+2),transform=(8,0,0,0,8,0),all_touched=True).astype(bool)
m,sv,out=sys.argv[1:4];R='https://s3-us-west-2.amazonaws.com/usgs-lidar-public/'+sv+'/'
def get(u):
    for k in range(6):
        try:return urllib.request.urlopen(R+u,timeout=60).read()
        except Exception as e:x=e;time.sleep(1+2*k)
    raise x
W=want(m);a,b,c,d,crs=B[m];E=json.loads(get('ept.json'));P,Q,_,P1,_,_=E['bounds'];S=P1-P;t0=time.time()
jj,ii=np.nonzero(W);uu=np.concatenate([a+ii*8+o for o in(0,2.7,5.3,8) for _ in range(4)]);vv=np.concatenate([d-jj*8-o for _ in range(4) for o in(0,2.7,5.3,8)])
mx,my=Transformer.from_crs(crs,3857,always_xy=True).transform(uu,vv);HS={}
def hit(D,X,Y):
    if D not in HS:
        s=S/2**D;HS[D]=set(np.unique(np.floor((mx-P)/s).astype('i8')*2**24+np.floor((my-Q)/s).astype('i8')).tolist())
    return X*2**24+Y in HS[D]
todo=['0-0-0-0'];K=[]
with cf.ThreadPoolExecutor(24) as p:
    while todo:
        nx=[]
        for h in p.map(lambda k:json.loads(get('ept-hierarchy/'+k+'.json')),todo):
            for k,v in h.items():
                D,X,Y,_=map(int,k.split('-'))
                if v and hit(D,X,Y):(nx if v==-1 else K).append(k)
        todo=nx
    print(m,sv,'nodes',len(K),'%ds'%(time.time()-t0),flush=True);T=Transformer.from_crs(3857,crs,always_xy=True)
    def rd(k):
        l=laspy.read(io.BytesIO(get('ept-data/'+k+'.laz')));X,Y=T.transform(np.asarray(l.x),np.asarray(l.y));u=X-a;v=d-Y;i=(u//8).astype(int);j=(v//8).astype(int)
        o=(i>=0)&(j>=0)&(i<W.shape[1])&(j<W.shape[0]);o[o]=W[j[o],i[o]]
        return np.c_[u,v,np.asarray(l.z)][o].astype('f4'),np.c_[np.asarray(l.classification),np.asarray(l.return_number),np.asarray(l.number_of_returns)][o].astype('u1')
    O=[]
    fs=[p.submit(rd,k) for k in K]
    for f in fs:
        q=f.result()
        if len(q[0]):O.append(q)
np.savez(out,p=np.concatenate([o[0] for o in O]),c=np.concatenate([o[1] for o in O]));print(m,'points %.1fM'%(sum(len(o[0]) for o in O)/1e6),'%ds'%(time.time()-t0))
