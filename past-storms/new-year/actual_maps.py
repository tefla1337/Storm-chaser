import sys,json,datetime as dt,re,numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,"/home/user/storm-chaser/research")
import past_storms as s
r=json.load(open("out/like.json"))
def z500(day):
    """12z of day, 12 hours into that day's control run."""
    u=(f"{s.REF}/{day:%Y}/{day:%Y%m%d}00/c00/Days%3A1-10/hgt_pres_abv700mb_{day:%Y%m%d}00_c00.grib2" if day.year<2020 else f"{s.OPS}/gefs.{day:%Y%m%d}/00/atmos/pgrb2ap5/gec00.t00z.pgrb2a.0p50.f012")
    rows=[x.split(":") for x in s.get(u+".idx").decode().strip().splitlines()]
    for n,x in enumerate(rows):
        if x[3]=="HGT" and x[4]=="500 mb" and x[5]=="12 hour fcst": return s.value(s.get(u,(int(x[1]),int(rows[n+1][1])-1)),"z")/10
days=sorted({dt.date.fromisoformat(m["run"])+k*s.D1 for p in ("CLN",) for m in r["places"][p]["matches"] for k in range(3,8)})
with ThreadPoolExecutor(6) as ex: got=dict(zip(days,ex.map(lambda d:z500(d),days)))
for m in r["places"]["CLN"]["matches"]:
    m["real"]=[np.round(got[dt.date.fromisoformat(m["run"])+k*s.D1],1).tolist() for k in range(3,8)]
json.dump(r,open("out/like2.json","w"))
