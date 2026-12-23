# 2 m terrain for each map crop from USGS 1 m laser-scan tiles (cloud files, only the crop is read); newest survey first, gaps filled from older ones, then the 10 m grid
import json,sys,re,os,time,numpy as np,rasterio,tifffile,scipy.ndimage as nd,concurrent.futures as cf
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MULTIRANGE='YES',GDAL_HTTP_MERGE_CONSECUTIVE_RANGES='YES',GDAL_HTTP_MAX_RETRY='5',GDAL_HTTP_RETRY_DELAY='1',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',VSI_CACHE='TRUE')
if os.path.exists('/root/.ccr/ca-bundle.crt'):os.environ['CURL_CA_BUNDLE']='/root/.ccr/ca-bundle.crt'
S=json.load(open('s3.json'));B=json.load(open('box.json'));M=json.load(open('meta.json'));k=2
yr=lambda p:int(re.search(r'_[A-Z](\d\d)$',p)[1])
for n in sys.argv[1:]:
    t0=time.time();a,b,c,d,sr=B[n];W,H=round((c-a)/k),round((d-b)/k);Z=np.full((H,W),np.nan,'f4');src={}
    def rd(r):
        with rasterio.open('/vsicurl/https://prd-tnm.s3.amazonaws.com/'+r[3]) as f:
            l,bt,rt,tp=f.bounds;x0,x1=max(a,np.ceil(l/k)*k),min(c,np.floor(rt/k)*k);y0,y1=max(b,np.ceil(bt/k)*k),min(d,np.floor(tp/k)*k)
            if x1<=x0 or y1<=y0:return None
            v=f.read(1,window=from_bounds(x0,y0,x1,y1,f.transform),out_shape=(round((y1-y0)/k),round((x1-x0)/k)),resampling=Resampling.bilinear,masked=True).filled(np.nan).astype('f4')
            v[(v<500)|(v>5000)]=np.nan;return r[1],round((x0-a)/k),round((d-y1)/k),v
    rs=sorted(S[n],key=lambda r:-yr(r[1]))
    with cf.ThreadPoolExecutor(3) as p:
        for o in p.map(rd,rs):
            if not o:continue
            s,i,j,v=o;q=Z[j:j+v.shape[0],i:i+v.shape[1]];m=np.isnan(q)&~np.isnan(v);q[m]=v[m];src[s]=src.get(s,0)+m.mean()*m.size/Z.size
    X0,Y0,nx,ny,_=M[n];g=tifffile.imread(n+'-dem.tif').astype('f4');jj,ii=np.mgrid[0:H,0:W].astype('f4');G=nd.map_coordinates(g,[(Y0-d+(jj+.5)*k)/10-.5,(a-X0+(ii+.5)*k)/10-.5],order=1,mode='nearest')
    gap=np.isnan(Z);df=(Z-G)[~gap];
    if gap.any() and (~gap).any():
        dist,ix=nd.distance_transform_edt(gap,return_indices=True);off=nd.gaussian_filter(np.where(gap,0,np.nan_to_num(Z-G)),3);w=np.clip(1-dist/25,0,1);Z=np.where(gap,G+w*(Z-G)[ix[0],ix[1]],Z)
    elif gap.any():Z=G
    np.save(n+'-z2.npy',Z.astype('f4'));print(n,Z.shape,f'covered {1-gap.mean():.1%}',{s:f'{v:.0%}' for s,v in src.items() if v>.001},'vs 10 m: median %.2f, p95 abs %.1f m'%(np.median(df),np.percentile(abs(df),95)) if df.size else '',round(time.time()-t0),'s',flush=True)
