# textures and grids for the Sierra scene
import os,sys;os.environ['MAPS']='maps/';os.environ['WORK']='work/'
from common import *
import rasterio
from rasterio.warp import reproject,Resampling,transform_bounds
from rasterio.transform import from_origin
X0,X1,Y0,Y1=1120,1760,3320,3960
a,b,c,d,crs=BOX['copper'];ll=transform_bounds(crs,4326,a+X0,d-Y1,a+X1,d-Y0);S='https://planetarycomputer.microsoft.com/api/'
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MULTIRANGE='YES')
J=lambda u,q=None:json.loads(urllib.request.urlopen(urllib.request.Request(u,q,{'Content-Type':'application/json'}),timeout=60).read())
F=J(S+'stac/v1/search',json.dumps(dict(collections=['naip'],bbox=ll,datetime='2023-01-01/2023-12-31',limit=10)).encode())['features'];tok=J(S+'sas/v1/token/naip')['token']
W=H=1280;P=np.zeros((4,H,W),'u1')
for f in F:
    print(f['id'],f['properties']['datetime'])
    with rasterio.open('/vsicurl/'+f['assets']['image']['href']+'?'+tok) as r:
        o=np.zeros_like(P);reproject(rasterio.band(r,[1,2,3,4]),o,dst_transform=from_origin(a+X0,d-Y0,(X1-X0)/W,(Y1-Y0)/H),dst_crs=crs,resampling=Resampling.bilinear);m=P.sum(0)==0;P[:,m]=o[:,m]
np.save('naip.npy',P);Image.fromarray(P[:3].transpose(1,2,0)).save('naip.png')
# national 10 m heights, on the same box
u='/vsicurl/https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n40w107/USGS_13_n40w107.tif'
with rasterio.open(u) as r:
    o=np.zeros((65,65),'f4');reproject(rasterio.band(r,1),o,dst_transform=from_origin(a+X0-5,d-Y0+5,10,10),dst_crs=crs,resampling=Resampling.bilinear);np.save('dem10.npy',o);print('dem10',o.min(),o.max())
