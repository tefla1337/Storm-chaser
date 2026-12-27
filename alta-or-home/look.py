"""3 of 3. The straight lines in research/alta_or_home.py (RATIO), from fit.npy: by mountain, and fitted on half the dates and read on the other half."""
import numpy as np
P=['STORM','CABTP','CO070','SCEC2','SMASS']; r=np.load('fit.npy'); n,pp,R,t4,t24,w4,w24,e,tg,sm,s5,s1=r.T
wet=pp>.1; d=np.arange(len(r))//5//4%2==0
for k,c in enumerate(P):
    m=wet&(n==k); print(c,'wet',m.sum(),'ratio by water %.1f, spread %.1f'%(np.average(R[m],weights=pp[m]),np.sqrt(np.cov(R[m],aweights=pp[m]))))
    for nm,X in (('ecmwf',[e,sm]),('gefs',[tg,s5,s1])):
        X=np.column_stack([np.ones(len(R)),*X])
        def f(q): sw=np.sqrt(pp[q]); return np.linalg.lstsq((X[q].T*sw).T,R[q]*sw,rcond=None)[0]
        b=f(m); o=f(m&d); q=m&~d; off=lambda b,q:(np.sqrt((pp*(X@b-R)**2)[q].sum()/pp[q].sum()),(pp*(X@b))[q].sum()/(pp*R)[q].sum())
        print(f'  ("{nm}", "{c}"): ({", ".join("%.4f"%x for x in b)}),   off by %.2f; other half %.2f, level %.3f'%(off(b,m)[0],*off(o,q)))
