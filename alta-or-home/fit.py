"""2 of 3. python3 fit.py REPO: Utah's snow ratio on levels.pkl's real levels beside what dynamical.org's archives hold for the same fields -> fit.npy here. Forecasts only."""
import pickle,numpy as np,sys,json,urllib.request
sys.path[:0]=[sys.argv[1]+'/pipeline',sys.argv[1]+'/research']
import app_maps as am, ens_archive as ea, alta_or_home as h, our_start as o
from concurrent.futures import ThreadPoolExecutor
import xarray as xr, icechunk
S=pickle.load(open('levels.pkl','rb'))
la5=np.arange(45,36.99,-.5); lo5=np.arange(-112,-102.99,.5); P=list(h.HOME)
def pt(f,p,la,lo): return sum(w*f[...,i,j] for i,j,w in ea.corners(*p,la,lo))
with urllib.request.urlopen(f"https://stac.dynamical.org/{ea.IDS['gefs']}/collection.json", timeout=60) as r: href=json.load(r)["assets"]["icechunk-https"]["href"]
g=xr.open_zarr(icechunk.Repository.open(icechunk.http_storage(href)).readonly_session("main").store,chunks=None).sel(**h.BOX).transpose("init_time","lead_time","ensemble_member","latitude","longitude")
V=['geopotential_height_500hpa','pressure_surface','wind_u_100m','wind_v_100m']
oro=np.loadtxt('gefs_ground_co.csv',delimiter=','); la=g.latitude.values; lo=g.longitude.values
def arch(a):
    d,k,m=a; x=g[V].sel(init_time=np.datetime64(d.isoformat()),lead_time=np.timedelta64(k,'h')).isel(ensemble_member=int(m[-2:])); return [x[v].values.astype(float) for v in V]
with ThreadPoolExecutor(12) as p: A=list(p.map(arch,[a for a,_ in S]))
rows=[]
def fine(z):
    zi=np.array([np.interp(lo,lo5,row) for row in z]); return np.array([np.interp(-la,-la5,zi[:,k]) for k in range(len(lo))]).T
for (a,x),(z5,ps,u1,v1) in zip(S,A):
    mid=(fine(x['HGT:500 mb'])+fine(x['HGT:850 mb']))/2
    for n,c in enumerate(P):
        p=h.POINT[c]; lv=lambda v:np.array([pt(x[f'{v}:{q} mb'],p,la5,lo5) for q in (700,600,500,400)])
        t,z,sp=lv('TMP'),lv('HGT'),np.hypot(lv('UGRD'),lv('VGRD')); gr=am.STAKE[c]*.3048
        at=[float(am.at_height(v[:,None],z[:,None],gr+up)[0]) for v in (t,sp) for up in (400,2400)]
        R=am.UTAH[0]+sum(q*b for q,b in zip(am.UTAH[1:],at))
        e=pt(o.layer(x['HGT:500 mb'],x['HGT:850 mb'],850/500),p,la5,lo5); tg=pt(o.layer(z5,oro,ps/50000),p,la,lo)
        rows.append((n,pt(x['APCP:surface'],p,la5,lo5),R,*at,e,tg,h.balanced(mid,la,lo,p),h.balanced(z5,la,lo,p),np.hypot(pt(u1,p,la,lo),pt(v1,p,la,lo))))
np.save('fit.npy',np.array(rows,float)); print(len(rows))
