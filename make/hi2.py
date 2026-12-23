# Copper and A-Basin from the 2016 Central/Western Colorado laser scan (state-plane tiles), over whatever hi.py already found
import json,sys,os,time,math,urllib.request,urllib.error,numpy as np,rasterio,tifffile,scipy.ndimage as nd,concurrent.futures as cf
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
from pyproj import Transformer
B=json.load(open('box.json'));M=json.load(open('meta.json'));k=2
U='https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/OPR/Projects/CO_Central_and_WesternCO_2016_A16/CO_Central_Western_2016/TIFF/USGS_OPR_CO_Central_and_WesternCO_2016_A16_LD%d%d.tif'
def dl(t):
    f='opr/%d_%d.tif'%t
    if os.path.exists(f):return f
    for i in range(4):
        try:
            v=urllib.request.urlopen(U%t,timeout=30).read();open(f,'wb').write(v);return f
        except urllib.error.HTTPError as e:
            if e.code in(403,404):return None
        except Exception:time.sleep(1)
for n in sys.argv[1:]:
    t0=time.time();a,b,c,d,sr=B[n];W,H=round((c-a)/k),round((d-b)/k);T=Transformer.from_crs(sr,2232,always_xy=True)
    P=[T.transform(x,y) for x in(a,(a+c)/2,c) for y in(b,(b+d)/2,d)];e0,e1=min(p[0] for p in P)/1000,max(p[0] for p in P)/1000;n0,n1=min(p[1] for p in P)/1000,max(p[1] for p in P)/1000
    # tile grid: eastings 2805+3i, northings 1590+3j (thousand feet)
    ts=[(i,j) for i in range(2805-3*400,3300,3) if i+3>e0-3 and i<e1+3 for j in range(1590-3*300,2000,3) if j+3>n0-3 and j<n1+3]
    with cf.ThreadPoolExecutor(8) as p:fs=[f for f in p.map(dl,ts) if f]
    Z=np.full((H,W),np.nan,'f4');tr=from_origin(a,d,k,k)
    if not fs:print(n,'no tiles',ts[:3],ts[-1]);continue
    with rasterio.open(fs[0]) as f:print(n,len(fs),'of',len(ts),'tiles',f.crs.to_string()[:60],f.res,f.shape,f.bounds,f.nodata)
    for q in fs:
        with rasterio.open(q) as f:
            v=np.full((H,W),np.nan,'f4');s=f.read(1).astype('f4');s[(s<=0)|(s>20000)]=np.nan
            reproject(s,v,src_transform=f.transform,src_crs=f.crs,dst_transform=tr,dst_crs=f'EPSG:{sr}',src_nodata=np.nan,dst_nodata=np.nan,resampling=Resampling.bilinear);m=np.isnan(Z)&~np.isnan(v);Z[m]=v[m]
    X0,Y0,nx,ny,_=M[n];g=tifffile.imread(n+'-dem.tif').astype('f4');jj,ii=np.mgrid[0:H,0:W].astype('f4');G=nd.map_coordinates(g,[(Y0-d+(jj+.5)*k)/10-.5,(a-X0+(ii+.5)*k)/10-.5],order=1,mode='nearest')
    r=np.nanmedian(Z/G)
    if 3<r<3.6:Z=Z*0.3048006096
    gap=np.isnan(Z);df=(Z-G)[~gap];print(n,'covered %.1f%%'%(100*(1-gap.mean())),'ratio %.3f'%r,'vs 10 m: median %.2f p95 %.1f'%(np.median(df),np.percentile(abs(df),95)))
    old=np.load(n+'-z2.npy')
    if gap.any():
        dist,ix=nd.distance_transform_edt(gap,return_indices=True);w=np.clip(1-dist/25,0,1);Z=np.where(gap,old+w*(Z-old)[ix[0],ix[1]],Z)
    np.save(n+'-z2b.npy',Z.astype('f4'));print(n,round(time.time()-t0),'s')
