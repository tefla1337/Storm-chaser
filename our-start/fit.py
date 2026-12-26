"""2 of 3. python3 fit.py REPO: the snow ratio on levels.pkl's real levels beside what dynamical.org's archives hold for the same fields -> fit.npy here. Forecasts only. Needs xarray, icechunk."""
import pickle,numpy as np,sys,json,urllib.request
sys.path[:0]=[sys.argv[1]+'/pipeline',sys.argv[1]+'/research']
import app_maps as am, climb15 as c15, ens_archive as ea
from concurrent.futures import ThreadPoolExecutor
import xarray as xr, icechunk
S=pickle.load(open('levels.pkl','rb'))
P={'CLN':(40.577,-111.638),'JHRV':(43.587,-110.871)}; K={'CLN':'CLN','JHRV':'689:WY:SNTL'}
la5=np.arange(45,38.99,-.5); lo5=np.arange(-112,-108.99,.5)
def pt(f,p,la,lo): return sum(w*f[...,i,j] for i,j,w in ea.corners(*p,la,lo))
with urllib.request.urlopen(f"https://stac.dynamical.org/{ea.IDS['gefs']}/collection.json", timeout=60) as r: href=json.load(r)["assets"]["icechunk-https"]["href"]
g=xr.open_zarr(icechunk.Repository.open(icechunk.http_storage(href)).readonly_session("main").store,chunks=None).sel(latitude=slice(45,39.25),longitude=slice(-112,-109.25)).transpose("init_time","lead_time","ensemble_member","latitude","longitude")
V=['geopotential_height_500hpa','pressure_surface','wind_u_100m','wind_v_100m']
oro=np.loadtxt(sys.argv[1]+'/research/gefs_ground.csv',delimiter=','); la=g.latitude.values; lo=g.longitude.values
def arch(a):
    d,h,m=a; x=g[V].sel(init_time=np.datetime64(d.isoformat()),lead_time=np.timedelta64(h,'h')).isel(ensemble_member=int(m[-2:])); return [x[v].values.astype(float) for v in V]
with ThreadPoolExecutor(12) as p: A=list(p.map(arch,[a for a,_ in S]))
RG=287.05/9.80665; rows=[]
def fine(z):
    zi=np.array([np.interp(lo,lo5,row) for row in z]); return np.array([np.interp(-la,-la5,zi[:,k]) for k in range(len(lo))]).T
for (a,x),(z5,ps,u1,v1) in zip(S,A):
    w5,w8=c15.wind(fine(x['HGT:500 mb']),la,lo),c15.wind(fine(x['HGT:850 mb']),la,lo); wg=c15.wind(z5,la,lo)
    for c,p in P.items():
        lv=lambda v:np.array([pt(x[f'{v}:{q} mb'],p,la5,lo5) for q in (700,600,500)])
        t,z,sp=lv('TMP'),lv('HGT'),np.hypot(lv('UGRD'),lv('VGRD')); gr=am.STAKE[c]*.3048
        at=[float(am.at_height(v[:,None],z[:,None],gr+up)[0]) for v in (t,sp) for up in (400,2400)]
        R=am.UTAH[0]+sum(q*b for q,b in zip(am.UTAH[1:],at)); k=K[c]
        e=(pt(x['HGT:500 mb'],p,la5,lo5)-pt(x['HGT:850 mb'],p,la5,lo5))/RG/np.log(850/500)
        tg=pt((z5-oro)/RG/np.log(ps/50000),p,la,lo)
        rows.append((c=='CLN',pt(x['APCP:surface'],p,la5,lo5),R,*at,e,tg,*w5[k],*w8[k],*wg[k],pt(u1,p,la,lo),pt(v1,p,la,lo)))
np.save('fit.npy',np.array(rows,float))
