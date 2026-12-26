import sys,pathlib; sys.path.insert(0,'pipeline')  # run from the repo root; the argument is a checkout of research-data. Written after the result was seen
# The app's side of it: the same storms and gains with no gauge correction.
import run_score as rs, numpy as np
t,_=rs.load(pathlib.Path(sys.argv[1]))
rs.factor=lambda r,base=None,weight=None: np.ones((1 if weight is None else len(weight),len(r.y)))
for w in rs.WINDOWS:
    dr=rs.block_draws(t,(w,),2000,1); v=rs.redraw(t,w,dr)
    print(w,'all rows, raw gain %.1f%%'%(100*rs.score(t,w)),'95%%: %.1f to %.1f'%tuple(100*x for x in rs.pct(v,2.5,97.5)),
          'model over gauge, by region:',' '.join('%s %.2f'%(k,np.mean([t[p,w].f[:,:3].mean(1).sum()/t[p,w].y.sum() for p in ps])) for k,ps in rs.REGIONS.items()))
