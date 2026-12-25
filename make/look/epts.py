# all points of one survey in a box, to npz. epts.py <map> <survey> <x0> <y0> <x1> <y1> <out>
import sys,json,io,time,urllib.request,concurrent.futures as cf,numpy as np,laspy
from pyproj import Transformer
from rasterio.warp import transform_bounds
m,sv=sys.argv[1:3];X0,Y0,X1,Y1=map(float,sys.argv[3:7]);R='https://s3-us-west-2.amazonaws.com/usgs-lidar-public/'+sv+'/'
def get(u):
    for k in range(7):
        try:return urllib.request.urlopen(R+u,timeout=60).read()
        except Exception as e:x=e;time.sleep(1+2*k)
    raise x
E=json.loads(get('ept.json'));a,b,c,d,s=json.load(open('/root/w/sm/make/box.json'))[m];bx=transform_bounds(s,3857,a+X0,d-Y1,a+X1,d-Y0);x0,y0,_,x1,_,_=E['bounds'];S=x1-x0
hit=lambda D,X,Y:x0+X*S/2**D<bx[2] and x0+(X+1)*S/2**D>bx[0] and y0+Y*S/2**D<bx[3] and y0+(Y+1)*S/2**D>bx[1]
todo=['0-0-0-0'];N={}
with cf.ThreadPoolExecutor(16) as p:
    while todo:
        nx=[]
        for h in p.map(lambda k:json.loads(get('ept-hierarchy/'+k+'.json')),todo):
            for k,v in h.items():
                D,X,Y,_=map(int,k.split('-'))
                if hit(D,X,Y):
                    if v==-1:nx.append(k)
                    elif v>0:N[k]=v
        todo=nx
    T=Transformer.from_crs(3857,s,always_xy=True);o=[]
    for l in p.map(lambda k:laspy.read(io.BytesIO(get('ept-data/'+k+'.laz'))),N):
        X,Y=T.transform(np.asarray(l.x),np.asarray(l.y));X-=a;Y=d-Y;q=(X>=X0)&(X<X1)&(Y>=Y0)&(Y<Y1);o.append(np.c_[X[q],Y[q],np.asarray(l.z)[q],np.asarray(l.classification)[q],np.asarray(l.return_number)[q],np.asarray(l.number_of_returns)[q]].astype('f4'))
A=np.concatenate(o);np.savez(sys.argv[7],a=A);ar=(X1-X0)*(Y1-Y0);print(sv,len(N),'nodes',len(A),'points','%.1f per m2'%(len(A)/ar),'ground %.1f'%((A[:,3]==2).sum()/ar),'classes',{int(k):int(v) for k,v in zip(*np.unique(A[:,3],return_counts=True))})
