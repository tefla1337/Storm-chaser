# Pairs of areas where the live wind score and the hollows trial order the snow the other way round. python3 -I pairs.py <live data.json> <trial data.json>
import json,sys
L,T=[json.load(open(p)) for p in sys.argv[1:3]];K='N NE E SE S SW W NW'.split()
for m in L:
    a={x['n']:x['w'] for x in L[m]['areas']};b={x['n']:x['w'] for x in T[m]['areas']};assert set(a)==set(b),m
    for k in(5,6,7):
        best=[]
        for i in a:
            for j in a:
                u=a[i][k]-a[j][k];v=b[j][k]-b[i][k]
                if u>=.2 and v>=.2: best.append((min(u,v),i,j,a[i][k],a[j][k],b[i][k],b[j][k]))
        best.sort(reverse=True)
        for s,i,j,*z in best[:2]: print(f"| {L[m]['name']} | {K[k]} | {i} ({z[0]:+.2f} v {z[2]:+.2f}) | {j} ({z[1]:+.2f} v {z[3]:+.2f}) |")
        if not best: print(f"| {L[m]['name']} | {K[k]} | none | |")
