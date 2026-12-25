import json,os,urllib.request,numpy as np,rasterio
from rasterio.warp import reproject,Resampling,transform_bounds
from rasterio.transform import from_origin
from PIL import Image
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt',GDAL_HTTP_MULTIRANGE='YES')
a,b,c,d,s=json.load(open('/root/w/sm/make/box.json'))['abasin'];X0,Y0,X1,Y1=2000,960,3120,2560;ll=transform_bounds(s,4326,a+X0,d-Y1,a+X1,d-Y0);S='https://planetarycomputer.microsoft.com/api/'
J=lambda u,q=None:json.loads(urllib.request.urlopen(urllib.request.Request(u,q,{'Content-Type':'application/json'}),timeout=60).read())
F=J(S+'stac/v1/search',json.dumps(dict(collections=['naip'],bbox=ll,datetime='2023-01-01/2023-12-31',limit=10)).encode())['features'];tok=J(S+'sas/v1/token/naip')['token'];W,H=1867,2667;P=np.zeros((3,H,W),'u1')
for f in F:
    with rasterio.open('/vsicurl/'+f['assets']['image']['href']+'?'+tok) as r:
        o=np.zeros_like(P);reproject(rasterio.band(r,[1,2,3]),o,dst_transform=from_origin(a+X0,d-Y0,(X1-X0)/W,(Y1-Y0)/H),dst_crs=s,resampling=Resampling.average);m=P.sum(0)==0;P[:,m]=o[:,m]
print(len(F),(P.sum(0)==0).mean());Image.fromarray(P.transpose(1,2,0)).save('/root/w/fp/abasin-ew-photo.jpg',quality=80)
