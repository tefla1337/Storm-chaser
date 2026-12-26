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
import scipy.ndimage as nd
from scipy.spatial import cKDTree
sys.path.insert(0,'/root/w/kit');os.environ['MAPS']='/root/w/kitmaps/'
from findtrees import dline
O2='/root/w/h-trees/all2/';TR=np.fromfile('/root/w/ready/altabird-trees.bin','<u2').reshape(-1,3)/10.;D_=np.load('/tmp/allO.npz');KN=D_['O'][D_['k']][:,:3];TK=cKDTree(KN[:,:2])
far=TK.query(TR[:,:2])[0]>3;TR=TR[far&(TR[:,2]>5)]
if __name__=='__main__':
    w,n=int(sys.argv[1]),int(sys.argv[2]);J=[(i,j) for j in range(-(-5070//B)) for i in range(-(-6660//B))];m=-(-len(J)//n);J=J[w*m:(w+1)*m]
    J=[tuple(q) for q in json.load(open('/tmp/J.json'))][w::n]
    for i,j in J:
        f=f'{O2}{i}_{j}.npz'
        if os.path.exists(f):continue
        x0,x1,y0,y1=i*B-4,min((i+1)*B,6660)+4,j*B-4,min((j+1)*B,5070)+4;q=transform_bounds(crs,3857,a+x0,d-y1,a+x1,d-y0);h=(P0+KK[:,1]*SS<q[2])&(P0+(KK[:,1]+1)*SS>q[0])&(Q0+KK[:,2]*SS<q[3])&(Q0+(KK[:,2]+1)*SS>q[1]);k=[NM[z] for z in np.nonzero(h)[0]]
        old=TR[(TR[:,0]>=i*B)&(TR[:,0]<(i+1)*B)&(TR[:,1]>=j*B)&(TR[:,1]<(j+1)*B)]
        gx,gy=np.meshgrid(np.arange(x0,x1,16),np.arange(y0,y1,16));nl=dline('altabird',gx.ravel(),gy.ravel()).min()<72
        if not len(old) and not nl:np.savez(f,stay=np.zeros((0,3)),n=0,fl=np.zeros((0,3)));continue
        with cf.ThreadPoolExecutor(8) as p:L=list(p.map(rdc,k))
        L=[v[(v[:,0]>=x0)&(v[:,0]<x1)&(v[:,1]>=y0)&(v[:,1]<y1)] for v in L];P=np.concatenate(L).astype('f8') if L else np.zeros((0,6))
        if len(P)<2000:np.savez(f,stay=old,n=-1,fl=np.zeros((0,3)));continue
        t=cKDTree(P[:,:2]);st=[]
        for o in old:
            z=t.query_ball_point(o[:2],1.2)
            if len(z)>=20:
                zz=P[z,2]-np.percentile(P[z,2],1)
                if (np.histogram(zz,8,(0,o[2]))[0]>0).mean()>.85 and (P[z,5]>1).mean()>.7:st.append(o)
        fl=np.zeros((0,3))
        if nl:
            I=(P[:,0]-x0).astype(int);JJ=(P[:,1]-y0).astype(int);W,H=I.max()+1,JJ.max()+1;g=np.full((H,W),np.inf);np.minimum.at(g,(JJ,I),P[:,2]);g=nd.minimum_filter(g,3);g=np.where(np.isfinite(g),g,P[:,2].min());hh=P[:,2]-g[JJ,I];mid=np.zeros((H,W),int);v=(hh>1.5)&(hh<5);np.add.at(mid,(JJ[v],I[v]),1);mid=nd.maximum_filter(mid,3);v=np.nonzero((hh>6)&(hh<45)&(mid[JJ,I]==0))[0];v=v[dline('altabird',P[v,0],P[v,1])<60] if len(v) else v;fl=np.c_[P[v,:2],hh[v]]
        np.savez(f,stay=np.array(st).reshape(-1,3),n=len(old),fl=fl);print(i,j,len(old),len(st),len(fl),flush=True)
