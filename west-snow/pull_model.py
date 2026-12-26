"""12-hour snow and water of ECMWF's 9 km run over the West, from NCAR d113001: each run's own first 12 hours."""
import concurrent.futures as cf, datetime as dt, sys, time, urllib.request
import numpy as np
B="https://tds.gdex.ucar.edu/thredds/dodsC/files/g/d113001/ec.oper.fc.sfc/{d:%Y%m}/ec.oper.fc.sfc.128_{v}.regn1280sc.{d:%Y%m%d}.nc.dods?{V}.{V}%5B0:1%5D%5B1%5D%5B567:839%5D%5B3336:3670%5D"
def one(a):
    d,v,V=a
    for k in range(8):
        try:
            b=urllib.request.urlopen(B.format(d=d,v=v,V=V),timeout=120).read(); i=b.index(b'\nData:\n')+7
            x=np.frombuffer(b[i+8:],'>f4',count=2*273*335).reshape(2,273,335)
            bad=(x>.3)|(x<-1e-4)                    # some of NCAR's files hold lone cells of exactly 2 m: each takes the middle of the cells around it
            if bad.any():
                if bad.sum()>400: raise ValueError(f"{bad.sum()} bad cells")
                p=np.pad(np.where(bad,np.nan,x),((0,0),(1,1),(1,1)),constant_values=np.nan)
                x=np.where(bad,np.nanmedian(np.stack([p[:,1+a:274+a,1+c:336+c] for a in (-1,0,1) for c in (-1,0,1)]),0),x); print('MENDED',d,v,int(bad.sum()),'cells; most after',round(float(x.max())*1000),'mm',flush=True)
            return (x*1000).astype('f2')            # mm: [00z run 0-12 h, 12z run 0-12 h]
        except Exception as e:
            err=e; time.sleep(3+5*k)
    print('FAILED',d,v,err,flush=True); return np.full((2,273,335),np.nan,'f2')
for s in (2024,2025,2023,2022,2021,2026):
    a=dt.date(s,10,31); n=(min(dt.date(s+1,4,30),dt.date(2026,12,22))-a).days+1; days=[a+dt.timedelta(k) for k in range(n)]
    for v,V in (("228_tp","TP"),("144_sf","SF")):
        t=time.time()
        with cf.ThreadPoolExecutor(4) as ex: r=np.stack(list(ex.map(one,[(d,v,V) for d in days])))
        np.save(f"{V}{s}.npy",r); print(s,V,r.shape,int(np.isnan(r[:,0,0,0]).sum()),round(time.time()-t),flush=True)
