# ground (1 m) and newest photo for one map. gp.py <name>
import sys,json,os,re,math,urllib.request,time,numpy as np,rasterio,concurrent.futures as cf
from rasterio.warp import reproject,Resampling,transform_bounds
from rasterio.transform import from_origin
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_MERGE_CONSECUTIVE_RANGES='YES',GDAL_HTTP_MAX_RETRY='8',GDAL_HTTP_RETRY_DELAY='1',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt')
n=sys.argv[1];a,b,c,d,sr=json.load(open('/root/w/sm/make/box.json'))[n];W,H=int(c-a),int(d-b);t0=time.time()
def J(u,q=None):
    for i in range(5):
        try:return json.loads(urllib.request.urlopen(urllib.request.Request(u,q,{'Content-Type':'application/json'}),timeout=60).read())
        except Exception as e:x=e;time.sleep(2)
    raise x
ll=transform_bounds(sr,4326,a,b,c,d);S='https://planetarycomputer.microsoft.com/api/'
F=J(S+'stac/v1/search',json.dumps(dict(collections=['naip'],bbox=ll,datetime='2022-01-01/2024-12-31',limit=30)).encode())['features'];F.sort(key=lambda f:f['properties']['datetime'],reverse=True)
yr=F[0]['properties']['datetime'][:4];F=[f for f in F if f['properties']['datetime'][:4]==yr];tok=J(S+'sas/v1/token/naip')['token']
k=max(1.45,H/4050,W/4050);w,h=round(W/k),round(H/k);P=np.zeros((4,h,w),'u1');tr=from_origin(a,d,W/w,H/h)
def ph(f):
    with rasterio.open('/vsicurl/'+f['assets']['image']['href']+'?'+tok,overview_level=1 if f['properties']['gsd']<.5 else 0) as r:
        o=np.zeros_like(P);reproject(rasterio.band(r,[1,2,3,4]),o,dst_transform=tr,dst_crs=sr,resampling=Resampling.bilinear);return o
with cf.ThreadPoolExecutor(4) as p:
    for o in p.map(ph,F):m=P.sum(0)==0;P[:,m]=o[:,m]
np.save(f'/root/w/all/{n}-photo.npy',P);print(n,'photo',[f['properties']['datetime'][:10] for f in F],(w,h),'empty %.4f'%(P.sum(0)==0).mean(),'%d s'%(time.time()-t0),flush=True)
old=np.load('/mnt/project-files/wind-loading/areas/terrain2m/'+n+('-z2b.npy' if n=='abasin' else '-z2.npy'));O=np.repeat(np.repeat(old,2,0),2,1)[:H,:W]
if n=='abasin':np.save(f'/root/w/all/{n}-z.npy',O);sys.exit() # finer tiles come from its own script
s3=json.load(open('/mnt/project-files/wind-loading/areas/s3.json'))[n];Y=lambda q:int(re.search(r'_[A-Z](\d\d)$',q[1])[1]);Z=np.full((H,W),np.nan,'f4')
def rd(r):
    with rasterio.open('/vsicurl/https://prd-tnm.s3.amazonaws.com/'+r[3]) as f:
        B=f.bounds;x0,x1=max(a,math.ceil(B.left)),min(c,math.floor(B.right));y0,y1=max(b,math.ceil(B.bottom)),min(d,math.floor(B.top))
        if x1<=x0 or y1<=y0:return
        v=f.read(1,window=rasterio.windows.from_bounds(x0,y0,x1,y1,f.transform),out_shape=(int(y1-y0),int(x1-x0)),resampling=Resampling.bilinear,masked=True).filled(np.nan).astype('f4');v[(v<500)|(v>5000)]=np.nan;return int(x0-a),int(d-y1),v
with cf.ThreadPoolExecutor(8) as p:
    for o in p.map(rd,sorted(s3,key=lambda r:-Y(r))):
        if o:x,y,v=o;q=Z[y:y+v.shape[0],x:x+v.shape[1]];m=np.isnan(q)&~np.isnan(v);q[m]=v[m]
g=np.isnan(Z);print(n,'ground gap %.4f'%g.mean(),'v 2 m p95 %.2f'%np.nanpercentile(abs(Z-O),95),'%d s'%(time.time()-t0));Z[g]=O[g];np.save(f'/root/w/all/{n}-z.npy',Z)
