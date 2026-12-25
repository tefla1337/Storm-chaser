# clear winter Sentinel-2 scenes on each map's 10 m grid: red and near-infrared
import json,urllib.request,sys,os,numpy as np,rasterio
from rasterio.vrt import WarpedVRT
from rasterio.transform import from_origin
from rasterio.warp import transform_bounds,Resampling
from concurrent.futures import ThreadPoolExecutor as P
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt' if os.path.exists('/root/.ccr/ca-bundle.crt') else os.path.expanduser('~/.ccr/ca-bundle.crt'),GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_TIMEOUT='40')
B=json.load(open('/home/user/tefla1337/storm-chaser/make/box.json'));S='https://planetarycomputer.microsoft.com/api/'
J=lambda u,q=None:json.loads(urllib.request.urlopen(urllib.request.Request(u,json.dumps(q).encode() if q else None,{'Content-Type':'application/json'}),timeout=60).read())
tok=J(S+'sas/v1/token/sentinel-2-l2a')['token']
def go(m):
    a,b,c,d,e=B[m];bb=transform_bounds(e,4326,a,b,c,d);w,h=int((c-a)//10),int((d-b)//10);T=from_origin(a,d,10,10)
    F=[]
    for y in(2023,2024,2025,2026):
        F+=J(S+'stac/v1/search',dict(collections=['sentinel-2-l2a'],bbox=bb,datetime=f'{y-1}-10-14/{y-1}-11-08',limit=100,query={'eo:cloud_cover':{'lt':25}}))['features']
    F=[f for f in F if f['geometry']];F.sort(key=lambda f:f['properties']['eo:cloud_cover']);seen={};
    for f in F:
        t=f['properties']['datetime'][:10]
        g=f['bbox']
        if t not in seen and g[0]<=bb[0] and g[1]<=bb[1] and g[2]>=bb[2] and g[3]>=bb[3]:seen[t]=f
        if len(seen)>=9:break
    def rd(f):
        try:
            o=[]
            for k in('B04','B08','SCL'):
                with rasterio.open('/vsicurl/'+f['assets'][k]['href']+'?'+tok) as r,WarpedVRT(r,crs=e,transform=T,width=w,height=h,resampling=Resampling.nearest if k=='SCL' else Resampling.average) as v:o.append(v.read(1))
            return f['properties']['datetime'][:10],np.stack(o)
        except Exception as x:print(m,f['id'][:40],str(x)[:120]);return None
    with P(7) as p:R=[r for r in p.map(rd,seen.values()) if r]
    np.savez_compressed(f'/home/user/w/fall-{m}.npz',d=[r[0] for r in R],a=np.stack([r[1] for r in R]));print(m,len(R),flush=True)
with P(4) as p:list(p.map(go,sys.argv[1:]))
