# RULE-10.md, part 1. Needs /tmp/w laid out as score4.py expects (ext-, tcc-, prediction files, WindNinja runs in wn/o).
import sys,csv,json,numpy as np;sys.path[:0]=['/tmp/w/wn','/tmp/w']
from concurrent.futures import ProcessPoolExecutor
import score,score4
from scipy.stats import rankdata
F=score4.F;R=range(0,360,45)
def fit(v,X):b=np.linalg.lstsq(X,v,rcond=None)[0];return v-X@b
def cor(q,ix,sun):   # partial rank correlation of T,S,M with depth
    r=lambda k:rankdata(q[k][ix]);X=np.column_stack([np.ones(len(ix)),r('elev'),r('slope')]+([r('sun')] if sun else []))
    Y=fit(np.column_stack([r('y'),r('T'),r('S'),r('M')]),X);return np.corrcoef(Y.T)[0,1:]
def prep(n):
    G=score.grid('/tmp/w/aso2019.tif');w=score4.weights(n);d0=dict(np.load(f'/tmp/w/ext-{n}.npz'));ok=d0['ok'];W=np.zeros(16)
    for i,x in enumerate(w):t=i*10/22.5;a=int(t);f=t-a;W[a%16]+=x*(1-f);W[(a+1)%16]+=x*f
    S=[score4.one((n,k))[2] if W[k]>0 else 0 for k in range(16)];A=sum(W[k]*S[k] for k in range(16));B=A/A[ok].std()/2+d0['rot0']/d0['rot0'][ok].std()/2;o={}
    for lab,Q in(('T',None),('S',A),('M',B)):
        m=d0 if Q is None else {**d0,**{f'rot{r}':Q for r in R}};pm=dict(np.load('/tmp/w/prediction-2019.npz')) if Q is None else {f'rot{r}':Q[440:715,120:620] for r in R}
        score.Z=lambda f,m=m,pm=pm:m if f.startswith('ext') else pm if f.startswith('pred') else np.load(f)
        c=score.cells(n,main=n=='copper',G=G);k=(c['ok']>=.5)&c['full']&np.isfinite(c['y']);o[lab]=c[0][k]
        for v in('elev','slope','sun','y','r','c'):o[v]=c[v][k]
    np.savez(f'/tmp/w/cells-{n}.npz',**o);return n,[round(float(x),2) for x in W],o
def boot(a):
    n,km,seed=a;q=dict(np.load(f'/tmp/w/cells-{n}.npz'));b=q['r']//(20*km)*10000+q['c']//(20*km);u,inv=np.unique(b,return_inverse=True);g=[np.flatnonzero(inv==i) for i in range(len(u))];z=np.random.default_rng(seed)
    out=[]
    for _ in range(1000):
        ix=np.concatenate([g[i] for i in z.integers(0,len(u),len(u))]);out.append([cor(q,ix,1),cor(q,ix,0)])
    return n,km,len(u),np.array(out)
if __name__=='__main__':
    E={'copper':[.31,.28,.31,.31,.26,.30],'breck':[.21,.42,.32,.17,.40,.29],'abasin':[.01,.18,.10,.13,.26,.22]};P={}
    with ProcessPoolExecutor(3) as p:
        for n,W,o in p.map(prep,F):
            i=np.arange(len(o['y']));c=np.r_[cor(o,i,0),cor(o,i,1)];P[n]=[c[3:],c[:3]];print(n,len(i),'cells; T S M',c[:3].round(3),'after sun',c[3:].round(3),'max gap to result4',abs(c-E[n]).max().round(3))
            if abs(c-E[n]).max()>.0101:print('  DOES NOT REPRODUCE')
    pr=(('M-T',2,0),('S-T',1,0),('S-M',1,2))
    with ProcessPoolExecutor(4) as p:B={(n,km):(k,o) for n,km,k,o in p.map(boot,[(n,km,1) for km in(1,2) for n in F])}
    for s,lab in enumerate(('after elevation, slope, sun (main)','after elevation, slope')):
        print('##',lab)
        for nm,i,j in pr:
            for km in(1,2):
                D={n:B[n,km][1][:,s,i]-B[n,km][1][:,s,j] for n in F};d={n:P[n][s][i]-P[n][s][j] for n in F}
                f=lambda x:'[%+.2f, %+.2f]'%tuple(np.quantile(x,[.05,.95]))
                print(nm,f'{km} km:',*[f'{n} {d[n]:+.2f} {f(D[n])} ({B[n,km][0]} sq);' for n in F],'MEAN %+.3f'%np.mean(list(d.values())),f(np.mean(list(D.values()),0)),'| without',*[f'{n}: {np.mean([d[m] for m in F if m!=n]):+.2f} {f(np.mean([D[m] for m in F if m!=n],0))}' for n in F])
