# the newest NAIP photo of a whole map at 1 m, for roof colors
import sys,json,urllib.request,urllib.parse,numpy as np,rasterio
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
from pyproj import Transformer
from near import B,D
m=sys.argv[1];a,b,c,d,s=B[m];w,h=int(D[m]['w']),int(D[m]['h']);T=Transformer.from_crs(s,4326,always_xy=True);u=[T.transform(x,y) for x in(a,a+w) for y in(d,d-h)]
bb=[min(p[0] for p in u),min(p[1] for p in u),max(p[0] for p in u),max(p[1] for p in u)]
r=json.load(urllib.request.urlopen(f'https://planetarycomputer.microsoft.com/api/stac/v1/search?collections=naip&bbox={",".join(map(str,bb))}&limit=60&datetime=2023-01-01/2026-12-31',timeout=60))
O=np.zeros((3,h,w),'u1');ids=[]
for f in sorted(r['features'],key=lambda f:f['properties']['datetime']):
    q=json.load(urllib.request.urlopen('https://planetarycomputer.microsoft.com/api/sas/v1/sign?href='+urllib.parse.quote(f['assets']['image']['href']),timeout=60))['href'];ids.append(f['id'])
    with rasterio.open(q,overview_level=(1 if m not in('altabird','jackson') else 0)) as src:
        t=np.zeros_like(O)
        for k in range(3):reproject(rasterio.band(src,k+1),t[k],dst_transform=from_origin(a,d,1,1),dst_crs=f'EPSG:{s}',resampling=Resampling.average,num_threads=2)
    n=t.any(0);O[:,n]=t[:,n]
np.save(f'col_{m}.npy',O);print(m,ids,(O.any(0)).mean())
