# where the ground shows in midwinter: share of clear Sentinel-2 passes Jan 20 to Feb 20, 2018 on, with no snow, 10 m grid. winter-passes.py <map> ; writes s2/<map>.npz
import sys,json,os,urllib.request,numpy as np,rasterio,concurrent.futures as cf
from rasterio.warp import transform_bounds,reproject,Resampling
from rasterio.transform import from_origin
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='5')
m=sys.argv[1];a,b,c,d,crs=json.load(open('/root/w/sm/make/box.json'))[m];W,H=round((c-a)/10),round((d-b)/10);S='https://planetarycomputer.microsoft.com/api/'
J=lambda u,q=None:json.loads(urllib.request.urlopen(urllib.request.Request(u,q,{'Content-Type':'application/json'}),timeout=60).read())
ll=transform_bounds(crs,4326,a,b,c,d);F=[]
def yr(y):return J(S+'stac/v1/search',json.dumps(dict(collections=['sentinel-2-l2a'],bbox=ll,datetime=f'{y}-01-20/{y}-02-20',limit=50,query={'eo:cloud_cover':{'lt':25}})).encode())['features']
with cf.ThreadPoolExecutor(5) as p:F=[f for q in p.map(yr,range(2018,2027)) for f in q]
tok=J(S+'sas/v1/token/sentinel-2-l2a')['token'];D={}
for f in sorted(F,key=lambda f:f['id'],reverse=True):D.setdefault(f['properties']['datetime'][:10],{}).setdefault(f['properties']['s2:mgrs_tile'],f)
L=list(D.values());print(len(F),len(L),flush=True)   # one entry a day; neighbouring tiles of the same day fill each other's edges
def one(fs):
    R=[tile(f) for f in fs.values()];d,v,s=R[0]
    for _,v2,s2 in R[1:]:k=s==0;v[:,k]=v2[:,k];s[k]=s2[k]
    return d,v,s
def tile(f):
    o={}
    for n in('B02','B03','B04','B11','SCL'):
        q=np.zeros((H,W),'f4')
        with rasterio.open('/vsicurl/'+f['assets'][n]['href']+'?'+tok) as r:reproject(rasterio.band(r,1),q,dst_transform=from_origin(a,d,10,10),dst_crs=crs,resampling=Resampling.nearest if n=='SCL' else Resampling.bilinear)
        o[n]=q
    of=1000 if f['properties']['datetime']>='2022-01-25' else 0
    v=np.stack([np.clip((o[n]-of)/1e4,0,2) for n in('B02','B03','B04','B11')]);return f['properties']['datetime'][:10],v.astype('f4'),o['SCL'].astype('u1')
R=[]
with cf.ThreadPoolExecutor(10) as p:
    for x in [p.submit(one,f) for f in L]:
        try:
            r=x.result();ok=(r[2]>0).mean();cl=np.isin(r[2],[3,8,9,10]).mean()
            if ok>.98:R.append(r);print(r[0],'cloud %.2f'%cl,flush=True)
        except Exception as e:print('FAIL',repr(e)[:100],flush=True)
np.savez(f's2/{m}.npz',d=[r[0] for r in R],v=np.stack([r[1] for r in R]),s=np.stack([r[2] for r in R]))
