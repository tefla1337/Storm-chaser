# pts.py x0 x1 y0 y1 out.npz [survey ...]: every laser return in a box of the Alta/Snowbird map (map metres, y south), from the open AWS copy
import sys,json,io,time,urllib.request,concurrent.futures as cf,numpy as np,laspy
from pyproj import Transformer
from rasterio.warp import transform_bounds
x0,x1,y0,y1=map(float,sys.argv[1:5]);SV=sys.argv[6:] or ['USGS_LPC_UT_Central_QL1_B1_2018_LAS_2019','NV_USFSR4_2_D23'];a,b,c,d,crs=442800.0,4488660.0,449460.0,4493730.0,26912
def get(u):
    for k in range(6):
        try:return urllib.request.urlopen('https://s3-us-west-2.amazonaws.com/usgs-lidar-public/'+u,timeout=60).read()
        except Exception as e:x=e;time.sleep(1+2*k)
    raise x
R={}
for n,sv in enumerate(SV):
    E=json.loads(get(sv+'/ept.json'));B=transform_bounds(crs,3857,a+x0,d-y1,a+x1,d-y0);P,Q,_,P1,_,_=E['bounds'];S=P1-P
    def hit(D,X,Y):s=S/2**D;return P+X*s<B[2] and P+(X+1)*s>B[0] and Q+Y*s<B[3] and Q+(Y+1)*s>B[1]
    todo=['0-0-0-0'];K=[]
    while todo:
        k0=todo.pop()
        for k,v in json.loads(get(sv+'/ept-hierarchy/'+k0+'.json')).items():
            D,X,Y,_=map(int,k.split('-'))
            if v and hit(D,X,Y):(todo if v==-1 else K).append(k)
    T=Transformer.from_crs(3857,crs,always_xy=True)
    def rd(k):
        l=laspy.read(io.BytesIO(get(sv+'/ept-data/'+k+'.laz')));X,Y=T.transform(np.asarray(l.x),np.asarray(l.y));u=X-a;v=d-Y;o=(u>=x0)&(u<x1)&(v>=y0)&(v<y1);return np.c_[u,v,np.asarray(l.z),np.asarray(l.classification),np.asarray(l.return_number),np.asarray(l.number_of_returns),np.asarray(l.intensity)][o].astype('f4')
    with cf.ThreadPoolExecutor(12) as p:O=[o for o in p.map(rd,K) if len(o)]
    R['s%d'%n]=np.concatenate(O) if O else np.zeros((0,7),'f4');print(sv,len(K),len(R['s%d'%n]),flush=True)
np.savez_compressed(sys.argv[5],**R)
