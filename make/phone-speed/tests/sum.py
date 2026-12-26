import json,sys,statistics as s
r={}
for l in open(sys.argv[1]):
    if l[0]!='{':print(l.strip());continue
    d=json.loads(l);r.setdefault(d['map'],[]).append(d)
K='view trees cpuL block cpu gap95 gap99 gapmax show50 show95 load mb0 mb'.split()
print(f"{sys.argv[1][6:-6]:12s}"+''.join(f'{k:>16s}' for k in K))
for m,a in r.items():
    print(f'{m:12s}'+''.join(f"{s.median(x[k] for x in a):9.5g}±{(max(x[k] for x in a)-min(x[k] for x in a))/2:<6.3g}" for k in K),len(a),[x['sq'] for x in a],[e for x in a for e in x['err']][:2])
