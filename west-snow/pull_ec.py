"""ECMWF's own upper air, first hours of each run, at the ten resorts: the four 0.25 degree points the map blends, the map's code, every 6 h."""
import csv,gzip,sys,pathlib,numpy as np
sys.path.insert(0,'/home/user/storm-chaser/research'); import west_correction as w, single_run_snow as s
am=w.am; box=am.TRACK; names={"t":"temperature_{}hPa","wind":"wind_speed_{}hPa","z":"geopotential_height_{}hPa"}; rows=[]
for a,b in (("2024-10-31","2025-05-01"),("2025-10-31","2026-05-01"),("2024-02-10","2024-05-01"),("2026-10-31","2026-12-23")):
    for r,(la,lo,ft,_) in w.RESORTS.items():
        x,y=am.spot({"lat":la,"lon":lo},box); i,j=int(x),int(y)
        c=[(box["n"]-(j+q)*box["step"],box["w"]+(i+p)*box["step"]) for q in (0,1) for p in (0,1)]
        got=s.ask(s.PAST,{"latitude":",".join(str(p[0]) for p in c),"longitude":",".join(str(p[1]) for p in c),"models":"ecmwf_ifs025","cell_selection":"nearest","hourly":",".join(n.format(l) for n in names.values() for l in am.LEVELS),"wind_speed_unit":"ms","timezone":"GMT","start_date":a,"end_date":b})
        assert [(g["latitude"],g["longitude"]) for g in got]==c,r
        f={k:np.array([[g["hourly"][n.format(l)] for l in am.LEVELS] for g in got],float)[:,:,::6] for k,n in names.items()}
        q=np.array([(1-(y-j))*(1-(x-i)),(1-(y-j))*(x-i),(y-j)*(1-(x-i)),(y-j)*(x-i)]); t,u,z=(np.tensordot(q,f[k],1) for k in names); n=t.shape[1]
        hi=am.ratios(t+273.15,u,z,np.full(n,ft*.3048)); low=am.ratios(t+273.15,u,z,np.full(n,(ft-1640)*.3048))
        rows+=[[r,k,*(f"{v:.2f}" for v in p)] for k,*p in zip(got[0]["hourly"]["time"][::6],*hi,*low)]; print(a,r,n,int(np.isnan(hi[0]).sum()),flush=True)
        with gzip.open('ec_ratio.part','wt',newline='') as h: csv.writer(h).writerows(rows)
pathlib.Path('ec_ratio.part').replace('ec_ratio.csv.gz'); print('done')
