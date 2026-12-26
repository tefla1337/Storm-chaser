import io,time,urllib.request,zipfile,sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
for s in (2024,2025,2023,2022,2021):
    for m in (11,12,1,2,3,4):
        y=s if m>4 else s+1
        for k in range(5):
            try:
                t=time.time(); z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f"https://services.nacse.org/prism/data/get/us/800m/ppt/{y}{m:02d}",timeout=300).read()))
                n=[x for x in z.namelist() if x.endswith('.tif')][0]; im=Image.open(io.BytesIO(z.read(n))); g=im.tag_v2.get(33922),im.tag_v2.get(33550); a=np.array(im)
                # crop 50N to 31N, 125W to 102W
                w,nn,st=g[0][3],g[0][4],g[1][0]; j0,j1=round(max(0,(nn-50)/st)),round((nn-31)/st); i0,i1=round(max(0,(-125.5-w)/st)),round((-102-w)/st)
                c=np.where(a[j0:j1,i0:i1]<0,np.nan,a[j0:j1,i0:i1]).astype('f4'); np.savez_compressed(f"prism_{y}{m:02d}.npz",v=c.astype('f2'),n=nn-j0*st,w=w+i0*st,step=st)
                if m==11: open(f"stn_{y}{m:02d}.csv",'wb').write(z.read([x for x in z.namelist() if x.endswith('.stn.csv')][0]))
                print(y,m,a.shape,c.shape,g,round(float(np.nanmax(c))),round(time.time()-t,1),flush=True); break
            except Exception as e: print('retry',y,m,repr(e)[:200],flush=True); time.sleep(10)
        time.sleep(2)
