"""After the reading of PLAN section 42; descriptions only. python3 early_after.py REPO/research DATA"""
import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pathlib, early_winter as e, chase_bar as c
D=pathlib.Path(sys.argv[2]); stake,old,k,air=e.load(D); ws=e.airy(air,e.OLD); O=e.trips(old,air,ws)[0]; N=e.trips(stake,air,e.NEW)[0]
def gap(h,key,n=10000):
    W=sorted(h); f=lambda w,a,b:[y[key] is False for *_,z in e.big({w:h[w]},a,b) for y in z]
    E=np.array([[len(v),sum(v)] for w in W for v in [f(w,c.FIRST,e.EARLY)]]); L=np.array([[len(v),sum(v)] for w in W for v in [f(w,e.EARLY,(4,11))]])
    p=np.random.default_rng(c.SEED).integers(0,len(W),(n,len(W))); s=lambda z:z[...,1].sum(-1)/np.maximum(z[...,0].sum(-1),1)
    return [round(100*float(x)) for x in (s(E),s(L),s(E)-s(L),*np.quantile(s(E[p])-s(L[p]),(.05,.95)))]
for n,h in (("older",O),("newer, stake",N)):
    print(n,{q:gap(h,q) for q in ("Calm","Light")})
for md in ((12,25),(1,1),(1,10),(1,14),(2,1),(2,15),(3,1)):
    f=e.whole(old,ws); w=e.waited({y:O[y] for y in f},md); print("older, none before",c.md_name(md),round(w[1],2),"against",round(w[0],2),[round(x,2) for x in w[2]],[int(x) for x in w[3]])
allw={**O,**N}; d=e.drop(allw); print("all 66 winters, seen and unseen: early",round(e.well(e.big(allw,c.FIRST,e.EARLY)),2),len(e.big(allw,c.FIRST,e.EARLY)),"later",round(e.well(e.big(allw,e.EARLY,(4,11))),2),len(e.big(allw,e.EARLY,(4,11))),[round(100*x) for x in d])
