import json,csv,sys,datetime as dt,statistics as st
alta={r["date"]:(float(r["new_snow"] or 0),float(r["new_water"] or 0)) for r in csv.DictReader(open(sys.argv[1]))}
H={}
for s in json.load(open(sys.argv[2])):
    for d in s["data"]:
        if d["stationElement"]["elementCode"]=="PREC":
            H={dt.datetime.strptime(v["date"],"%Y-%m-%d %H:%M"):v.get("value") for v in d["values"]}
def at(t):  # median of t-1..t+1 (PST), damps 0.1" jitter
    v=[H.get(t+dt.timedelta(hours=k)) for k in (-1,0,1)]; v=[x for x in v if x is not None]
    return st.median(v) if v else None
def acc(a,b):
    x,y=at(a),at(b); return None if x is None or y is None else max(0,round(y-x,2))
# PST = MST - 1 h. 04 MST = 03 PST.
C={"A: 00-00 PST D (SNOTEL day)":lambda D:(dt.datetime.combine(D,dt.time(0)),dt.datetime.combine(D+dt.timedelta(1),dt.time(0))),
   "B: 24h ending 04 MST D":lambda D:(dt.datetime.combine(D-dt.timedelta(1),dt.time(3)),dt.datetime.combine(D,dt.time(3))),
   "C: 24h ending 04 MST D+1":lambda D:(dt.datetime.combine(D,dt.time(3)),dt.datetime.combine(D+dt.timedelta(1),dt.time(3)))}
lo,hi=dt.date.fromisoformat(sys.argv[3]),dt.date.fromisoformat(sys.argv[4])
rows=[];D=lo
while D<=hi:
    a=alta.get(D.isoformat())
    r=[D.isoformat(),a[1] if a else None]+[acc(*f(D)) for f in C.values()]
    if a is not None and None not in r[2:]: rows.append(r)
    D+=dt.timedelta(1)
print("| Alta date D | Alta water | "+" | ".join(C)+" |"); print("|"+"---|"*(2+len(C)))
for r in rows:
    if r[1]>=0.15 or max(r[2:])>=0.2: print("| "+" | ".join(str(x) for x in r)+" |")
# scores over all days
import math
for i,name in enumerate(C):
    xs=[r[1] for r in rows]; ys=[r[2+i] for r in rows]
    mx,my=st.mean(xs),st.mean(ys)
    cov=sum((x-mx)*(y-my) for x,y in zip(xs,ys)); r_=cov/math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    mae=st.mean(abs(x-y) for x,y in zip(xs,ys))
    wet=[(x,y) for x,y in zip(xs,ys) if x>=0.15]
    hit=sum(1 for x,y in wet if y>=0.5*x)
    print(f"{name:30s} n={len(rows)} r={r_:.2f} MAE={mae:.2f}  Alta wet days (>=0.15) where SNOTEL >= half of Alta: {hit}/{len(wet)}")
