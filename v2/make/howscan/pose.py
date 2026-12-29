import os,sys;os.environ['MAPS']='maps/';os.environ['WORK']='work/'

from common import *
from scipy.optimize import least_squares
from concurrent.futures import ProcessPoolExecutor as Ex
Z=heights('copper');z=lambda x,y:float(Z[int(y*2),int(x*2)])
g=lambda x,y,u=1.:(x,y,z(x,y)+u)
# name, map point, pixel in the 1193 x 672 still at 0:14.6, how sharply it can be read (pixels)
L=[('tower 5',g(1391,3700),(567,175),4),('tower 6',g(1476,3592),(574,146),4),('bottom station',g(1744,3254,4),(580,95),6),('station roof',(1430,3377,3560),(385,98),12),('left forest edge',g(1351,3691,2),(485,172),7),('tree clump',g(1449,3599),(551,154),6),('big trees',g(1346.5,3793.5,3),(945,300),22)]
P=np.array([l[1] for l in L]);U=np.array([l[2] for l in L],float);S=np.array([l[3] for l in L],float);C0=(596.5,336)
def pr(q,P):   # x y z yaw pitch roll f k ; yaw clockwise from north, y runs south
    x,y,zc,yaw,pit,rol,f,k=q;a,p,r=np.radians([yaw,pit,rol]);d=np.asarray(P,float)-[x,y,zc];E,N,H=d[:,0],-d[:,1],d[:,2]
    fw=E*np.sin(a)+N*np.cos(a);rt=E*np.cos(a)-N*np.sin(a);F=np.maximum(fw*np.cos(p)+H*np.sin(p),.05);up=H*np.cos(p)-fw*np.sin(p)
    X,Y=rt/F,-up/F;R=np.hypot(X,Y);th=np.arctan(R);s=(1-k)+k*th/np.maximum(R,1e-6);X,Y=X*s,Y*s   # k: 0 a plain lens, 1 a fisheye
    return np.c_[C0[0]+f*(X*np.cos(r)-Y*np.sin(r)),C0[1]+f*(X*np.sin(r)+Y*np.cos(r))]
def one(c):
    x,y=c;b=None
    def fu(v):return np.r_[((pr([x,y,z(x,y)+v[0],*v[1:]],P)-U)/S[:,None]).ravel(),(v[0]-2.2)/.7,v[3]/5]
    for f0 in(420,560):
        o=least_squares(fu,[2,40,-22,0,f0,.7],x_scale=[1,5,5,3,50,.2],loss='soft_l1',bounds=([.8,5,-60,-20,280,.3],[6,90,10,20,900,1.]))
        if b is None or o.cost<b[0]:b=(o.cost,o.x)
    q=[x,y,z(x,y)+b[1][0],*b[1][1:]];e=np.hypot(*(pr(q,P)-U).T);return x,y,b[0],float(np.sqrt((e**2).mean())),q
if __name__=='__main__':
    C=[(float(x),float(y)) for x in range(1290,1380,4) for y in range(3750,3840,4)]
    with Ex(4) as p:R=list(p.map(one,C,chunksize=8))
    R.sort(key=lambda r:r[2]);[print(r[0],r[1],round(r[2],2),'rms px',round(r[3],1),np.round(r[4],2).tolist()) for r in R[:8]]
    for c in((1322,3797),(1326,3794),(1343,3790),(1347,3787)):
        r=one(c);print(c,round(r[2],2),round(r[3],1))
    json.dump([[r[0],r[1],round(r[2],2),round(r[3],1)] for r in R],open('heat.json','w'))
    q=R[0][4];[print(l[0],l[2],n.round().tolist()) for l,n in zip(L,pr(q,P))]
    print('bush at',pr(q,[g(1326.6,3794,1.),g(1326.6,3794,0)]).round());json.dump(q,open('pose.json','w'))
