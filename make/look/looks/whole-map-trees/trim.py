# trim.py: the independent check's fixes. Adds tall trees whose lower trunk the laser barely saw, drops what the file can't hold, cars on lots and roads, and three false trees at Snowbird Center
import json,re
from matplotlib.path import Path
from findtrees import dline as lines
O=D['O'];h,n,mr,fl,th,rel,pro=O[:,2],O[:,3],O[:,4],O[:,5],O[:,6],O[:,7],O[:,8]
TALL=O[(~D['k'])&(h>8)&(h<50)&(fl>=.3)&(fl<.6)&(mr>.7)&(th>.6)&(n>=40)&((rel<4.5)|(pro>=2))][:,:3];TALL=TALL[lines('altabird',TALL[:,0],TALL[:,1])>8]
MAXX=6553.   # x is stored in tenths of a metre in 16 bits: beyond this it wraps round to the west edge
R=json.load(open('/root/w/ready/data.json'))['altabird']
def polys(s):
    o=[]
    for q in re.split('(?=M)',s):
        p=[tuple(map(float,v)) for v in re.findall(r'(-?[\d.]+) (-?[\d.]+)',q)]
        if len(p)>1:o.append(p)
    return o
def cars(A):   # short things on lots and beside the highway with no tall tree within 8 m
    m=np.zeros(len(A),bool)
    for l in R['lots']:
        w=np.zeros(len(A),bool)
        for p in polys(l[1]):w^=Path(p).contains_points(A[:,:2])
        m|=w
    L=[]
    for r in R['roads']:
        for p in polys(r[1]):
            for a,b in zip(p,p[1:]):
                k=max(2,int(np.hypot(b[0]-a[0],b[1]-a[1])));L.append(np.c_[np.linspace(a[0],b[0],k),np.linspace(a[1],b[1],k)])
    m|=cKDTree(np.concatenate(L)).query(A[:,:2])[0]<7
    t=A[A[:,2]>=6];d=cKDTree(t[:,:2]).query(A[:,:2])[0];return m&(A[:,2]<4.6)&(d>8)
BAD=np.array([(1597.2,1236.2),(1653.8,1241.8),(1582.2,1230.8)])
