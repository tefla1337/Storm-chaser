import json,sys,datetime as dt
from collections import defaultdict
def load(f):
    out={}
    for st in json.load(open(f)):
        for d in st["data"]:
            out[(st["stationTriplet"],d["stationElement"]["elementCode"])]={v["date"]:v.get("value") for v in d["values"]}
    return out
D=load(sys.argv[1]); H=load(sys.argv[2])
for key in D:
    if key not in H: continue
    d=D[key]; h=H[key]
    score=defaultdict(int); n=0
    for day,val in d.items():
        if val is None: continue
        day0=dt.date.fromisoformat(day)
        # only informative days: the hourly value changes during the 48h window around
        vals=[h.get((dt.datetime.combine(day0,dt.time())+dt.timedelta(hours=k)).strftime("%Y-%m-%d %H:%M")) for k in range(-24,25)]
        if len(set(v for v in vals if v is not None))<2: continue
        n+=1
        for k in range(-24,25):
            t=(dt.datetime.combine(day0,dt.time())+dt.timedelta(hours=k)).strftime("%Y-%m-%d %H:%M")
            if h.get(t)==val: score[k]+=1
    best=sorted(score.items(),key=lambda x:-x[1])[:6]
    print(key,"informative days",n,"hour offset (rel. 00:00 of the daily date, station time) -> matches:",best)
