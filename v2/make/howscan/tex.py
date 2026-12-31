# Diving Board's summer photo from the open NAIP copy, 0.2 m a dot
import sys;sys.path.insert(0,'.')
from common import *
import rasterio
from rasterio.warp import reproject,Resampling,transform_bounds
from rasterio.transform import from_origin
X0,X1,Y0,Y1=5800,6000,1950,2150;a,b,c,d,crs=BOX['altabird'];ll=transform_bounds(crs,4326,a+X0,d-Y1,a+X1,d-Y0);S='https://planetarycomputer.microsoft.com/api/'
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MULTIRANGE='YES')
J=lambda u,q=None:json.loads(urllib.request.urlopen(urllib.request.Request(u,q,{'Content-Type':'application/json'}),timeout=60).read())
F=J(S+'stac/v1/search',json.dumps(dict(collections=['naip'],bbox=ll,datetime='2018-01-01/2025-12-31',limit=20)).encode())['features']
for f in F:print(f['id'],f['properties']['datetime'],f['properties'].get('gsd'))
tok=J(S+'sas/v1/token/naip')['token'];yr=sorted({f['properties']['datetime'][:4] for f in F})[-1];print(yr);P=np.zeros((4,1000,1000),'u1')
for f in F:
    if f['properties']['datetime'][:4]!=yr:continue
    with rasterio.open('/vsicurl/'+f['assets']['image']['href']+'?'+tok) as r:
        o=np.zeros_like(P);reproject(rasterio.band(r,[1,2,3,4]),o,dst_transform=from_origin(a+X0,d-Y0,.2,.2),dst_crs=crs,resampling=Resampling.bilinear);m=P.sum(0)==0;P[:,m]=o[:,m]
np.save('db/naip.npy',P);Image.fromarray(P[:3].transpose(1,2,0)).save('db/naip.png')
