import os,json,numpy as np,rasterio
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt')
a,b,c,d,s=json.load(open('/root/w/sm/make/box.json'))[__import__('sys').argv[1]];X0,Y0=-7000,-7000;n=2000;o=np.zeros((n,n),'f4')
with rasterio.open('/vsicurl/https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n44w111/USGS_13_n44w111.tif') as r:reproject(rasterio.band(r,1),o,dst_transform=from_origin(a+X0,d-Y0,10,10),dst_crs=s,resampling=Resampling.bilinear)
np.savez('pts/dem-'+__import__('sys').argv[1]+'.npz',z=o,x0=X0,y0=Y0);print(o.min(),o.max())
