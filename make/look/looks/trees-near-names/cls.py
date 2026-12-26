import numpy as np
L=np.array([(4801,1492),(5249,1765.3),(6154,2156)],float)   # Supreme's real ropes, measured
def dline(x,y):
    r=np.full(len(x),1e9)
    for a,b in zip(L,L[1:]):
        v=b-a;t=np.clip(((x-a[0])*v[0]+(y-a[1])*v[1])/(v@v),0,1);r=np.minimum(r,np.hypot(x-a[0]-t*v[0],y-a[1]-t*v[1]))
    return r
def keep(O,k):
    x,y,h,n,mr,fill,th,rel,pro=O.T
    ok=(fill>=.6)&(n>=8)&(h>=2.5);gentle=rel<4.5
    ok&=np.where(gentle,(mr>.35)|(h>4),(((mr>=.72)&(th>=.42))|((mr>=.8)&(fill>=.95)&(th>=.27)))&(pro>=2.)&(h>=2.5))
    return ok&~((dline(x,y)<4.5)&(h>4.5))
