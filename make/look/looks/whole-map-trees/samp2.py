import sys;W=int(sys.argv.pop());sys.argv=['x','0','1']
import numpy as np
src=open('all.py').read().split("if __name__")[0];exec(src)
from scipy.spatial import cKDTree
A=np.fromfile('/root/w/new3/altabird-trees.bin','<u2').reshape(-1,3)/10;TT=cKDTree(A[A[:,2]>6][:,:2])
g=np.load('/tmp/still.npy');d=TT.query(g[:,:2])[0];g=np.c_[g,d][d>3.4];n0=len(g);g=g[np.lexsort((g[:,0],g[:,1]//128))];m=-(-n0//3);g=g[W*m:(W+1)*m]
if W==0:print('of',n0)
OK=[]
for cnt,(x,y,h,dd) in enumerate(g):
    if cnt%50==0:print(cnt,len(OK),flush=True)
    x0,x1,y0,y1=x-7,x+7,y-7,y+7;q=transform_bounds(crs,3857,a+x0,d_-y1,a+x1,d_-y0) if 0 else transform_bounds(crs,3857,a+x0,4493730-y1,a+x1,4493730-y0)
    hh=(P0+KK[:,1]*SS<q[2])&(P0+(KK[:,1]+1)*SS>q[0])&(Q0+KK[:,2]*SS<q[3])&(Q0+(KK[:,2]+1)*SS>q[1]);d=4493730.0
    with cf.ThreadPoolExecutor(8) as p:L=list(p.map(rdc,[NM[z] for z in np.nonzero(hh)[0]]))
    P=np.concatenate(L);P=P[(abs(P[:,0]-x)<7)&(abs(P[:,1]-y)<7)]
    if len(P)<50:print(x,y,h,'NO DATA',len(P));continue
    G=P[P[:,3]==2];G=G if len(G)>5 else P;gz=np.median(G[np.argsort(np.hypot(G[:,0]-x,G[:,1]-y))[:8],2]);o=np.hypot(P[:,0]-x,P[:,1]-y)<2.5;v=P[o&(P[:,2]-gz>2)];e=v[:,2]-gz;c=o&(P[:,3]!=2)
    if len(v)>=100 and (v[:,5]>1).mean()>.7 and (np.histogram(e,8,(2,max(3,h)))[0]>0).mean()>.6 and .65*h<e.max()<1.35*h and TT.query([x,y])[0]>3.4:OK.append((x,y,min(h,e.max())))
    if 0:print('%.1f %.1f live %.1f near %.1f | pts>2m %d top %.1f multi %.2f fill %.2f relief %.1f'%(x,y,h,dd,len(v),e.max() if len(v) else 0,(v[:,5]>1).mean() if len(v) else 0,(np.histogram(e,8,(2,max(3,h)))[0]>0).mean() if len(v) else 0,np.ptp(G[:,2])),flush=True)

np.save('/tmp/ok%d.npy'%W,np.array(OK).reshape(-1,3));print('done',len(OK),'of',len(g))
