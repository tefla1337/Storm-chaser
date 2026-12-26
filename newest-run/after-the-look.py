import sys,pathlib; sys.path.insert(0,'pipeline')  # run from the repo root; the argument is a checkout of research-data. Written after the result was seen
import run_score as rs, numpy as np, collections
t,_=rs.load(pathlib.Path(sys.argv[1]))
for w in rs.WINDOWS:
    rows=[]; dr=rs.block_draws(t,(w,),2000,1)
    for reg,ps in rs.REGIONS.items():
        by=collections.defaultdict(list)
        for p in ps:
            r=t[p,w]; f=rs.factor(r)[0]; n=rs.newest(r)*f; e=rs.earlier(r)*f
            for i in np.flatnonzero((abs(n-e)>=rs.GAP)&(np.maximum(n,e)>=rs.RATIO*np.minimum(n,e))): by[r.time[i]].append((n[i],e[i],r.y[i],r.season[i],r.block[i]))
        for x in rs.first_votes(by):
            v=np.array(by[x],float); rows.append(v.mean(0))
    a=np.array(rows)
    for up in (1,0):
        q=a[(a[:,0]>a[:,1])==bool(up)]; W=np.array([dr[int(s),int(b)] for s,b in q[:,3:]])
        fr=((q[:,2]-q[:,1])@W)/((q[:,0]-q[:,1])@W)
        print(w,'up' if up else 'down',len(q),'newest %.2f earlier %.2f fell %.2f'%tuple(q[:,:3].mean(0)),'share of jump that held %.2f'%((q[:,2]-q[:,1]).sum()/(q[:,0]-q[:,1]).sum()),np.round(np.percentile(fr,[2.5,97.5]),2))
