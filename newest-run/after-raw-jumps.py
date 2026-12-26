import sys,pathlib; sys.path.insert(0,'pipeline')
# The same first jumps, picked with the correction, their raw amounts.
import run_score as rs, numpy as np, collections
t,_=rs.load(pathlib.Path(sys.argv[1]))
for w in rs.WINDOWS:
    by_side=collections.defaultdict(list); dr=rs.block_draws(t,(w,),2000,1)
    for reg,ps in rs.REGIONS.items():
        by=collections.defaultdict(list)
        for p in ps:
            r=t[p,w]; f=rs.factor(r)[0]; n=rs.newest(r); e=rs.earlier(r); a=rs.average(3)(r)
            for i in np.flatnonzero((abs(n-e)*f>=rs.GAP)&(np.maximum(n,e)>=rs.RATIO*np.minimum(n,e))): by[r.time[i]].append((n[i],e[i],r.y[i],abs(n[i]-r.y[i]),abs(a[i]-r.y[i]),r.season[i],r.block[i]))
        for x in rs.first_votes(by): v=np.array(by[x],float).mean(0); by_side[v[0]>v[1]].append(v)
    for up in (True,False):
        q=np.array(by_side[up]); W=np.array([dr[int(s),int(b)] for s,b in q[:,5:]]); d=((q[:,3]-q[:,4])@W)/W.sum(0)
        print(w,'up' if up else 'down',len(q),'raw: before %.2f newest %.2f fell %.2f; miss newest %.2f average %.2f'%tuple(q[:,[1,0,2,3,4]].mean(0)),'difference 95%%: %+.2f to %+.2f'%tuple(np.percentile(d,[2.5,97.5])))
