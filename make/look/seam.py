# Steamboat only: the 2024 scan stops along a slanted line down the middle of the ski area and the 2020 files used for trees started up to 25 m farther east, leaving a strip with no trees.
# Fill it from the 2020 scan's open cloud copy. seam.py -> all/steamboat-can.npy (old one kept as -can0.npy) and work file seam-trees.npy (x, y, height m)
import sys,json,io,glob,os,time,urllib.request,concurrent.futures as cf,numpy as np,laspy,scipy.ndimage as nd
from pyproj import Transformer
from rasterio.warp import transform_bounds
from PIL import Image,ImageDraw
m='steamboat';R='https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CO_NWCO_2_2020/';a,b,c,d,crs=json.load(open('/root/w/sm/make/box.json'))[m];f0=f'/root/w/all/{m}-can0.npy'
if not os.path.exists(f0):os.rename(f'/root/w/all/{m}-can.npy',f0)
C=np.load(f0);z=np.load(f'/root/w/all/{m}-z.npy');H,W=z.shape
def get(u):
    for k in range(7):
        try:return urllib.request.urlopen(R+u,timeout=60).read()
        except Exception as e:x=e;time.sleep(1+2*k)
    raise x
e=np.zeros(H)
for f in glob.glob(f'/root/w/sp/{m}-*.npz'):
    A=np.load(f)
    if A['b'][2]<2900:continue
    A=A['a'];j=A[:,1].astype(int).clip(0,H-1);np.maximum.at(e,j,A[:,0])
e=nd.median_filter(nd.maximum_filter1d(e,9),31);print('2024 scan ends at x',[int(e[k]) for k in range(0,H,600)])
E=json.loads(get('ept.json'));x0,y0,_,x1,_,_=E['bounds'];S=x1-x0;Q=[transform_bounds(crs,3857,a+e[k:k+200].min()-5,d-min(H,k+200),a+e[k:k+200].max()+55,d-k) for k in range(0,H,200)]
hit=lambda D,X,Y:any(x0+X*S/2**D<q[2] and x0+(X+1)*S/2**D>q[0] and y0+Y*S/2**D<q[3] and y0+(Y+1)*S/2**D>q[1] for q in Q)
P=cf.ThreadPoolExecutor(16);todo=['0-0-0-0'];K=[]
while todo:
    nx=[]
    for h in P.map(lambda k:json.loads(get('ept-hierarchy/'+k+'.json')),todo):
        for k,v in h.items():
            D,X,Y,_=map(int,k.split('-'))
            if hit(D,X,Y):
                if v==-1:nx.append(k)
                elif v>0:K.append(k)
    todo=nx
K=sorted(set(K));print(len(K),'pieces',flush=True);T=Transformer.from_crs(3857,crs,always_xy=True);A=np.zeros((H,W),'f4');seen=np.zeros((H,W),bool)
def rd(k):
    l=laspy.read(io.BytesIO(get('ept-data/'+k+'.laz')));X,Y=T.transform(np.asarray(l.x),np.asarray(l.y));I=np.floor(X-a).astype(int);J=np.floor(d-Y).astype(int);q=(I>=0)&(I<W)&(J>=0)&(J<H);q[q]=(I[q]>e[J[q]]-6)&(I[q]<e[J[q]]+55);return I[q],J[q],np.asarray(l.z)[q]-z[J[q],I[q]],np.asarray(l.classification)[q]
for I,J,h,cl in P.map(rd,K):
    seen[J,I]=1;u=np.isin(cl,[1,3,4,5])&(h>1.5)&(h<45);np.maximum.at(A,(J[u],I[u]),h[u])
D=json.load(open('/root/w/sm/maps/data.json'))[m]
def mask(paths,w,fill=False):
    im=Image.new('1',(W,H));dr=ImageDraw.Draw(im)
    for p in paths:
        for q in p.split('M')[1:]:
            L=[tuple(map(float,v.replace('Z','').split(' '))) for v in q.split('L')];dr.line(L,fill=1,width=w)
            if fill and len(L)>2:dr.polygon(L,fill=1)
    return np.array(im)
A[mask([l[1] for l in D['lifts']],18)|mask([r[1] for r in D['roads']],12)|mask([r[1] for r in D['lots']],4,True)]=0
xx=np.arange(W)[None];N=(xx>e[:,None]-6)&(xx<e[:,None]+55)
# the empty strip: from the 2024 edge to where the older tree map starts again (rows judged together, 40 at a time)
cov=nd.uniform_filter1d((C>1.5).astype('f4'),61,axis=0);cn=nd.uniform_filter1d((A>1.5).astype('f4'),61,axis=0);G=N&(cov<.02)&(cn>.05);G=nd.binary_opening(G,np.ones((9,2)));G=nd.binary_dilation(G,iterations=2)&N&(C==0)
O=np.where(G,A,C);np.save(f'/root/w/all/{m}-can.npy',O.astype('f4'));s=nd.gaussian_filter(O,.7);j,i=np.nonzero((s==nd.maximum_filter(s,5))&(O>2.5)&G);t=np.c_[i+.5,j+.5,O[j,i]];old=np.fromfile(f'/root/w/sm/maps/{m}-trees.bin','<u2').reshape(-1,3)/10
from scipy.spatial import cKDTree
t=t[cKDTree(old[:,:2]).query(t[:,:2])[0]>2];np.save('/root/w/seam-trees.npy',t);print('strip',int(G.sum()),'m2, widest',int(G.sum(1).max()),'m; trees added',len(t),'middle height %.0f ft'%(np.median(t[:,2])*3.28))
x0,y0=3000,3900;Image.fromarray(np.clip(np.hstack([C[y0:y0+800,x0:x0+800],O[y0:y0+800,x0:x0+800]])*10,0,255).astype('u1')).save('/root/w/shots/seam.jpg')
