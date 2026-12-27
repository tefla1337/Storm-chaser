"""1 of 3. 720 GEFS fields at pressure levels over Alta and Colorado (30 dates a winter, 2020 to 2025; noaa-gefs-pds, 0.5 degree) -> levels.pkl here. Forecasts only. Needs eccodes, requests; about 3 minutes.
As research-data our-start/levels.py, with a wider box and 400 mb, which A-Basin's stake plus 2,400 m needs."""
import requests,eccodes as ec,numpy as np,datetime as dt,concurrent.futures as cf,threading,pickle
L=threading.local()
def S():
    if not hasattr(L,'s'): L.s=requests.Session()
    return L.s
def get(u,h=None):
    for k in range(5):
        try:
            r=S().get(u,headers=h or {},timeout=120)
            if r.status_code in (200,206): return r
            if r.status_code==404: return None
        except requests.RequestException: pass
    return None
def msgs(url,want):
    r=get(url+'.idx')
    if r is None: return {}
    idx=r.text.splitlines(); pos=[int(l.split(':')[1]) for l in idx]+[None]; out={}
    for i,l in enumerate(idx):
        k=':'.join(l.split(':')[3:5])
        if k in want:
            b=get(url,{'Range':f'bytes={pos[i]}-{pos[i+1]-1 if pos[i+1] else ""}'})
            if b is None: continue
            h=ec.codes_new_from_message(b.content); nj,ni=ec.codes_get(h,'Nj'),ec.codes_get(h,'Ni')
            v=ec.codes_get_values(h).reshape(nj,ni); ec.codes_release(h)
            out[k]=v[int((90-45)*2):int((90-37)*2)+1, int((360-112)*2):int((360-103)*2)+1].copy()   # 45..37 N, 112..103 W
    return out
A={f'{v}:{p} mb' for v in ('HGT','TMP','UGRD','VGRD') for p in (850,700,500)}|{'PRES:surface','APCP:surface','UGRD:400 mb','VGRD:400 mb'}
B={f'{v}:{p} mb' for v in ('HGT','TMP','UGRD','VGRD') for p in (600,)}|{'HGT:400 mb','TMP:400 mb'}
def one(a):
    d,h,m=a; b=f'https://noaa-gefs-pds.s3.amazonaws.com/gefs.{d:%Y%m%d}/00/atmos/'
    return a,{**msgs(b+f'pgrb2ap5/{m}.t00z.pgrb2a.0p50.f{h:03d}',A),**msgs(b+f'pgrb2bp5/{m}.t00z.pgrb2b.0p50.f{h:03d}',B)}
jobs=[]; rng=np.random.default_rng(4)
for s in range(2020,2026):
    for k in rng.choice(150,30,replace=False):
        d=dt.date(s,11,14)+dt.timedelta(days=int(k))
        jobs+=[(d,int(h),str(m)) for h,m in zip(rng.choice(np.arange(54,223,6),4,replace=False),rng.choice(['gec00','gep03','gep11','gep20'],4))]
def some(part):
    with cf.ThreadPoolExecutor(24) as p: return list(p.map(one,part))
if __name__=='__main__':
    out=[]
    with cf.ProcessPoolExecutor(4) as pool:
        for got in pool.map(some,[jobs[i::8] for i in range(8)]):
            for a,x in got:
                if len(x)==len(A)+len(B): out.append((a,x))
                else: print('missing',a,len(x),sorted((A|B)-set(x))[:3],flush=True)
    pickle.dump(out,open('levels.pkl','wb')); print(len(out),'of',len(jobs))
