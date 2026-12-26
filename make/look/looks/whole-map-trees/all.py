# all.py <worker> <workers> : the tree finder of tr.py over the whole Alta/Snowbird map in 256 m blocks, 2018 survey only, nothing kept but the candidates (/root/w/h-trees/all/<i>_<j>.npy) and points that hang free (cables)
import sys,json,io,os,time,urllib.request,concurrent.futures as cf,numpy as np,laspy
from pyproj import Transformer
from rasterio.warp import transform_bounds
from tr import trees
sv='USGS_LPC_UT_Central_QL1_B1_2018_LAS_2019';a,b,c,d,crs=442800.0,4488660.0,449460.0,4493730.0,26912;O='/root/w/h-trees/all/';os.makedirs(O,exist_ok=True);B=256;MG=8
def get(u):
    for k in range(6):
        try:return urllib.request.urlopen('https://s3-us-west-2.amazonaws.com/usgs-lidar-public/'+u,timeout=60).read()
        except Exception as e:x=e;time.sleep(1+2*k)
    raise x
E=json.loads(get(sv+'/ept.json'));P0,Q0,_,P1,_,_=E['bounds'];S=P1-P0;HC='/tmp/hier.json'
if not os.path.exists(HC):
    bx=transform_bounds(crs,3857,a,b,c,d);hit=lambda D,X,Y,q:(lambda s:P0+X*s<q[2] and P0+(X+1)*s>q[0] and Q0+Y*s<q[3] and Q0+(Y+1)*s>q[1])(S/2**D);todo=['0-0-0-0'];K={}
    with cf.ThreadPoolExecutor(16) as p:
        while todo:
            nx=[]
            for h in p.map(lambda k:json.loads(get(sv+'/ept-hierarchy/'+k+'.json')),todo):
                for k,v in h.items():
                    D,X,Y,_=map(int,k.split('-'))
                    if v and hit(D,X,Y,bx):(nx.append(k) if v==-1 else K.__setitem__(k,v))
            todo=nx
    json.dump(K,open(HC+'.p','w'));os.rename(HC+'.p',HC)
K=json.load(open(HC));KK=np.array([list(map(int,k.split('-')))[:3] for k in K]);NM=list(K);SS=S/2.**KK[:,0]
if len(sys.argv)<3:print('nodes',len(K),'points %.0fM'%(sum(K.values())/1e6));sys.exit()
T=Transformer.from_crs(3857,crs,always_xy=True)
def rd(k):
    l=laspy.read(io.BytesIO(get(sv+'/ept-data/'+k+'.laz')));cl=np.asarray(l.classification);o=~np.isin(cl,[7,18]);X,Y=T.transform(np.asarray(l.x)[o],np.asarray(l.y)[o]);return np.c_[X-a,d-Y,np.asarray(l.z)[o],cl[o],np.asarray(l.return_number)[o],np.asarray(l.number_of_returns)[o]].astype('f4')
from functools import lru_cache
rdc=lru_cache(24)(rd)
if __name__=='__main__':
    w,n=int(sys.argv[1]),int(sys.argv[2]);J=[(i,j) for j in range(-(-5070//B)) for i in range(-(-6660//B))]
    if len(sys.argv)>3:J=[tuple(map(int,x.split(','))) for x in sys.argv[3:]]
    else:m=-(-len(J)//n);J=J[w*m:(w+1)*m]
    for i,j in J:
        f=f'{O}{i}_{j}.npz'
        if os.path.exists(f):continue
        t0=time.time();x0,x1,y0,y1=i*B-MG,min((i+1)*B,6660)+MG,j*B-MG,min((j+1)*B,5070)+MG;q=transform_bounds(crs,3857,a+x0,d-y1,a+x1,d-y0);h=(P0+KK[:,1]*SS<q[2])&(P0+(KK[:,1]+1)*SS>q[0])&(Q0+KK[:,2]*SS<q[3])&(Q0+(KK[:,2]+1)*SS>q[1]);k=[NM[z] for z in np.nonzero(h)[0]]
        with cf.ThreadPoolExecutor(8) as p:L=list(p.map(rdc,k))
        L=[v[(v[:,0]>=x0)&(v[:,0]<x1)&(v[:,1]>=y0)&(v[:,1]<y1)] for v in L];P=np.concatenate(L) if L else np.zeros((0,6),'f4');t1=time.time()
        if len(P)<2000 or (P[:,3]==2).sum()<500:np.savez(f,O=np.zeros((0,9)),n=len(P));continue
        try:A,z,top=trees(P,x0,x1,y0,y1)
        except Exception as e:print(i,j,'ERR',e,flush=True);continue
        s=(A[:,0]>=i*B)&(A[:,0]<(i+1)*B)&(A[:,1]>=j*B)&(A[:,1]<(j+1)*B) if len(A) else [];np.savez(f,O=A[s] if len(A) else np.zeros((0,9)),n=len(P));print(i,j,len(P),int(np.sum(s)),'%.0f+%.0fs'%(t1-t0,time.time()-t1),flush=True)
