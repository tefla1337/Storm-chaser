#!/usr/bin/env python3
"""Asked after PLAN section 61 was read: are the storms that passed north the weak ones? Usage: north.py REPO/research RUNS DATA MAPS.npz"""
import sys,pathlib,numpy as np
sys.path.insert(0,sys.argv[1]); import how_far_south as h
p = h.past; R, D = (pathlib.Path(x) for x in sys.argv[2:4]); L = p.load(R); C = p.came(D, L)['CLN']; L = L['CLN']
T,G=({d:sum(v[i]) for d,v in C.items() if v[i] is not None} for i in (0,1))
m=np.load(sys.argv[4]); Z=dict(zip(m['days'],m['z']))
X=[(d,h.center([Z[str(d+k*h.D1)] for k in range(3,8)])[0],T[d]-np.median([T[k] for k in s]),(T[d]<8)-np.mean([T[k]<8 for k in s]),G.get(d,np.nan)-np.mean([G[k] for k in s if k in G]),h.center([Z[str(d+k*h.D1)] for k in range(3,8)])[1]) for d,s,_ in p.matched(L,set(T))]
w=[h.W(x[0]) for x in X]; la=np.array([x[1] for x in X])
for i,n in ((2,'snow'),(3,'under8'),(4,'good')):
    a=np.array([x[i] for x in X],float); ok=~np.isnan(a); print(n,'north 39 less rest',h.apart(a[ok],(la>=39)[ok],[k for k,o in zip(w,ok) if o]))
T_=np.array([x[2] for x in X])
F={d:x["z"] for d,x in p.saved(R)}
lf=np.array([h.center(F[x[0]])[0] for x in X]); print("by the forecast map, north 39 less rest", h.apart(T_,lf>=39,w), "good", h.apart(np.nan_to_num([x[4] for x in X])[[not np.isnan(x[4]) for x in X]],(lf>=39)[[not np.isnan(x[4]) for x in X]],[k for k,x in zip(w,X) if not np.isnan(x[4])]))
for cut in (36,37.5,39,41,43): print(cut,(la>=cut).sum(),h.apart(T_,la>=cut,w))
print("south 31 less rest", h.apart(T_, la < 31, w), "31 to 39 less rest", h.apart(T_, (la >= 31) & (la < 39), w))
print("runs under 8 inches: north 39", sum(x[1] >= 39 for x in X if T[x[0]] < 8), "34 to 39", sum(34 <= x[1] < 39 for x in X if T[x[0]] < 8), "south 34", sum(x[1] < 34 for x in X if T[x[0]] < 8))
