# 10 m ground with 6 km of margin, so ridges outside the map still cast shade
import json,os,math,numpy as np,rasterio
from rasterio.warp import reproject,Resampling,transform_bounds
from rasterio.transform import from_origin
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='6',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt')
for n,(a,b,c,d,s) in json.load(open('/root/w/sm/make/box.json')).items():
    m=6000;W,H=round((c-a+2*m)/10),round((d-b+2*m)/10);z=np.full((H,W),np.nan,'f4');x0,y0,x1,y1=transform_bounds(s,4326,a-m,b-m,c+m,d+m)
    for la in range(math.ceil(y0),math.ceil(y1)+1):
        for lo in range(math.floor(-x1)+0,math.floor(-x0)+2):
            t='n%02dw%03d'%(la,lo)
            if -lo>x1 or -lo+1<x0:continue
            with rasterio.open(f'/vsicurl/https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/{t}/USGS_13_{t}.tif') as f:
                v=np.full_like(z,np.nan);reproject(rasterio.band(f,1),v,dst_transform=from_origin(a-m,d+m,10,10),dst_crs=s,dst_nodata=np.nan,resampling=Resampling.bilinear);k=np.isnan(z);z[k]=v[k]
    g=np.load('/root/w/full/z.npy' if n=='copper' else f'/root/w/all/{n}-z.npy',mmap_mode='r')[5::10,5::10];q=z[600:600+g.shape[0],600:600+g.shape[1]];print(n,z.shape,'gap',np.isnan(z).mean(),'v fine median %.2f p95 %.1f'%(np.median(q-g),np.percentile(abs(q-g),95)),flush=True);np.save(f'/root/w/all/{n}-wide.npy',z)
