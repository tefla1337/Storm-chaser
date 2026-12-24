# tree heights for one map from the open AWS copy of a survey. ept.py <map> <0|1> <survey> <group> <groups>
import sys,json,io,time,urllib.request,concurrent.futures as cf,numpy as np,laspy
from pyproj import Transformer
from rasterio.warp import transform_bounds
m,i,sv,g,G=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]);R='https://s3-us-west-2.amazonaws.com/usgs-lidar-public/'+sv+'/'
def get(u):
    for k in range(7):
        try:return urllib.request.urlopen(R+u,timeout=60).read()
        except Exception as e:x=e;time.sleep(1+2*k)
    raise x
E=json.loads(get('ept.json'));a,b,c,d,s=json.load(open('/root/w/sm/make/box.json'))[m];z=np.load(f'/root/w/all/{m}-z.npy',mmap_mode='r');H,W=z.shape
bx=transform_bounds(s,3857,a,b,c,d,densify_pts=21);x0,y0,_,x1,_,_=E['bounds'];S=x1-x0;dmax=0
while S/E['span']/2**dmax>float(sys.argv[6])*1.3:dmax+=1   # web-mercator metres run about 1.3 x true here
hit=lambda D,X,Y:x0+X*S/2**D<bx[2] and x0+(X+1)*S/2**D>bx[0] and y0+Y*S/2**D<bx[3] and y0+(Y+1)*S/2**D>bx[1]
todo=['0-0-0-0'];N={}
with cf.ThreadPoolExecutor(16) as p:
    while todo:
        nx=[]
        for h in p.map(lambda k:json.loads(get('ept-hierarchy/'+k+'.json')),todo):
            for k,v in h.items():
                D,X,Y,_=map(int,k.split('-'))
                if D>dmax or not hit(D,X,Y):continue
                if v==-1:nx.append(k)
                elif v>0:N[k]=v
        todo=[k for k in nx]
K=sorted(N)[g::G];A=np.zeros((H,W),'u2');T=Transformer.from_crs(3857,s,always_xy=True);n=[0,0];t0=time.time()
def rd(k):return laspy.read(io.BytesIO(get('ept-data/'+k+'.laz')))
with cf.ThreadPoolExecutor(12) as p:
    for q in range(0,len(K),48):
        for l in p.map(rd,K[q:q+48]):
            c_=np.asarray(l.classification);e=np.isin(c_,[1,3,4,5]);X,Y=T.transform(np.asarray(l.x)[e],np.asarray(l.y)[e]);I=np.floor(X-a).astype(int);J=np.floor(d-Y).astype(int);ok=(I>=0)&(I<W)&(J>=0)&(J<H);n[0]+=len(c_)
            if not ok.any():continue
            I,J=I[ok],J[ok];h=np.asarray(l.z)[e][ok]-z[J.min():J.max()+1,I.min():I.max()+1][J-J.min(),I-I.min()];w=(h>1.5)&(h<50);n[1]+=int(w.sum());np.maximum.at(A,(J[w],I[w]),np.round(h[w]*10).astype('u2'))
np.savez_compressed(f'/root/w/pc/{m}_{i}_ept{g}.npz',a=A,p=[0,0]);print(m,sv,'group',g,'nodes',len(K),'depth',dmax,'points %.0fM'%(n[0]/1e6),'tree points %.0fM'%(n[1]/1e6),'%d s'%(time.time()-t0),flush=True)
