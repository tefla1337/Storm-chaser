import subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor as E
from scipy.spatial import cKDTree
C=[(4801,1492),(4830,1512),(4980,1580),(5200,1688),(5400,1786),(5600,1884),(5790,1980),(5850,2015),(6060,2115),(6150,2158)]
def go(c):
    f=f'/tmp/lf-{c[0]}.npz';r=subprocess.run(['python3','pts.py',*map(str,(c[0]-28,c[0]+28,c[1]-32,c[1]+32)),f],capture_output=True,text=True)
    D=np.load(f);P=np.concatenate([D['s0'],D['s1']]);P=P[P[:,3]!=7];P=P[P[:,3]!=18];G=P[P[:,3]==2];tg=cKDTree(G[:,:2]);d,i=tg.query(P[:,:2],k=4);h=P[:,2]-G[i,2].mean(1);v=(h>5)&(h<45);t=cKDTree(P[:,:2]);o=[]
    for p,a in zip(P[v],h[v]):
        n=np.array(t.query_ball_point(p[:2],1.3));b=(P[n,2]<p[2]-1.5)&(h[n]>1.5)
        if not b.any():o.append((p[0],p[1],a))
    return c,np.array(o)
with E(5) as p:
    for c,o in p.map(go,C):
        print(c,len(o));
        if len(o):
            k=np.unique((o/[1.5,1.5,3]).astype(int),axis=0,return_index=True)[1];print('   ',' '.join('%.1f,%.1f(%.0f)'%tuple(q) for q in o[np.sort(k)][:40]))
