# every laser return in a box with its time, from the open USGS copy: fetch1.py map scan x0 x1 y0 y1 out
import sys
from common import *
import laspy
from pyproj import Transformer
from rasterio.warp import transform_bounds
m,n,x0,x1,y0,y1,out=sys.argv[1:8];x0,x1,y0,y1=map(float,(x0,x1,y0,y1));sv=SCAN[m][int(n)];a,b,c,d,crs=BOX[m]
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
    l=laspy.read(io.BytesIO(get(sv+'/ept-data/'+k+'.laz')));X,Y=T.transform(np.asarray(l.x),np.asarray(l.y));u=X-a;v=d-Y;o=(u>=x0)&(u<x1)&(v>=y0)&(v<y1)
    return np.c_[u,v,np.asarray(l.z),np.asarray(l.classification),np.asarray(l.return_number),np.asarray(l.number_of_returns),np.asarray(l.intensity),np.asarray(l.gps_time),np.asarray(l.point_source_id),np.asarray(l.scan_angle_rank)][o].astype('f8')
with cf.ThreadPoolExecutor(12) as p:O=[o for o in p.map(rd,K) if len(o)]
A=np.concatenate(O);A=A[np.argsort(A[:,7],kind='stable')];np.save(out,A);print(len(K),A.shape,E.get('srs',{}).get('horizontal'))
import collections
print('class',collections.Counter(A[:,3].astype(int)),'returns',collections.Counter(A[:,5].astype(int)),'lines',{int(s):(int((A[:,8]==s).sum()),float(A[A[:,8]==s,7].min()),float(A[A[:,8]==s,7].max())) for s in np.unique(A[:,8])})
