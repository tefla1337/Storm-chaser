import csv,sys,datetime as dt
from collections import defaultdict
alta={r["date"]:(float(r["new_snow"] or 0),float(r["new_water"] or 0)) for r in csv.DictReader(open(sys.argv[1]))}
h=list(csv.reader(open(sys.argv[2])))[1:]
obs={}
for t,s,w in h:
    obs[dt.datetime.strptime(t,"%Y-%m-%d %H")]=(float(s),float(w))
# candidate groupings for alta date D (all times LST, period-start stamps)
cands={
 "D04+D16 (04 D -> 04 D+1)":lambda D:[dt.datetime.combine(D,dt.time(4)),dt.datetime.combine(D,dt.time(16))],
 "D-1 16+D04 (16 D-1 -> 16 D)":lambda D:[dt.datetime.combine(D-dt.timedelta(1),dt.time(16)),dt.datetime.combine(D,dt.time(4))],
 "D-1 04+D-1 16 (04 D-1 -> 04 D)":lambda D:[dt.datetime.combine(D-dt.timedelta(1),dt.time(4)),dt.datetime.combine(D-dt.timedelta(1),dt.time(16))],
 "D+1 04+D+1 16 (04 D+1 -> 04 D+2)":lambda D:[dt.datetime.combine(D+dt.timedelta(1),dt.time(4)),dt.datetime.combine(D+dt.timedelta(1),dt.time(16))],
}
days=[dt.date.fromisoformat(d) for d in alta if dt.date(2023,10,2)<=dt.date.fromisoformat(d)<=dt.date(2024,4,28)]
for name,f in cands.items():
    ns=nw=n=0; ws=0
    for D in days:
        ks=f(D)
        if any(k not in obs for k in ks): continue
        s=sum(obs[k][0] for k in ks); w=sum(obs[k][1] for k in ks)
        a=alta[D.isoformat()]
        if a[0]==0 and s==0 and a[1]==0 and w==0: continue
        n+=1; ns+= abs(a[0]-s)<0.01; nw+= abs(a[1]-w)<0.005
    print(f"{name:40s} nonzero days {n:3d}  snow exact {ns:3d}  water exact {nw:3d}")
