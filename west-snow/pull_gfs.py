"""GFS upper air, first hours of each run, at the ten resorts: both of the map's snow ratios every 6 h (Open-Meteo Historical Forecast API, gfs_global)."""
import csv,datetime as dt,gzip,json,sys,time,urllib.parse,urllib.request,urllib.error
import numpy as np
sys.path.insert(0,'/home/user/storm-chaser/pipeline'); import app_maps as am
P={"Alta":(40.577,-111.638,9662),"Snowbird":(40.567,-111.655,9840),"Jackson Hole":(43.595,-110.87,9580),"Grand Targhee":(43.787,-110.934,8800),"Steamboat":(40.4595,-106.7745,9080),
   "Winter Park":(39.87293,-105.786,10350),"Arapahoe Basin":(39.6287,-105.87581,11500),"Copper Mountain":(39.47859,-106.16511,11250),"Aspen Snowmass":(39.19,-106.95,10610),"Aspen Highlands":(39.17,-106.86,11600)}
json.dump(P,open('resorts.json','w'))
names={"t":"temperature_{}hPa","wind":"wind_speed_{}hPa","z":"geopotential_height_{}hPa"}
def ask(q):
    for wait in (5,61,61,300,900,1800,None):
        try: return json.load(urllib.request.urlopen("https://historical-forecast-api.open-meteo.com/v1/forecast?"+urllib.parse.urlencode(q,safe=",:"),timeout=90))
        except urllib.error.HTTPError as e:
            m=e.read()[:120]; print(e.code,m,flush=True)
            if wait is None: raise
        except OSError as e: print(e,flush=True)
        time.sleep(wait or 0)
rows=[]
for s in (2024,2025,2023,2022,2021):
    got=ask({"latitude":",".join(str(v[0]) for v in P.values()),"longitude":",".join(str(v[1]) for v in P.values()),"models":"gfs_global","hourly":",".join(n.format(l) for n in names.values() for l in am.LEVELS),"wind_speed_unit":"ms","timezone":"GMT","start_date":f"{s}-10-31","end_date":f"{s+1}-05-01"})
    for (c,(la,lo,ft)),g in zip(P.items(),got):
        t,w,z=(np.array([g["hourly"][n.format(l)] for l in am.LEVELS],float)[:,::6] for n in names.values())
        for h in range(0,3000,250): pass
        u,k=am.ratios(t+273.15,w,z,np.full(t.shape[1],ft*.3048))
        # the same at 1,000 ft lower, to learn how the ratio changes with height
        u2,k2=am.ratios(t+273.15,w,z,np.full(t.shape[1],(ft-1640)*.3048))
        rows+=[[c,a,f"{x:.2f}",f"{y:.2f}",f"{x2:.2f}",f"{y2:.2f}"] for a,x,y,x2,y2 in zip(g["hourly"]["time"][::6],u,k,u2,k2)]
        print(s,c,g["latitude"],g["longitude"],t.shape[1],int(np.isnan(u).sum()),round(np.nanmean(u),1),flush=True)
    with gzip.open('gfs_ratio.csv.gz','wt',newline='') as f: csv.writer(f).writerows(rows)
