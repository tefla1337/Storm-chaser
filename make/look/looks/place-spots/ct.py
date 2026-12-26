import sys;sys.path.insert(0,'/home/user/w/s')
import os;os.environ.setdefault('MAPS','/home/user/w/maps/')
from common import *
from scipy.optimize import least_squares
import itertools
Z=heights('copper');H=np.array(Z[::2,::2]);z=lambda x,y:float(H[int(y),int(x)])
CX,CY=595,397
def pj(q,P):
    x,y,zc,yaw,pit,rol,f=q;P=np.asarray(P,float);a=np.radians(yaw);p=np.radians(pit);r=np.radians(rol);d=P-[x,y,zc];E,N,U=d[:,0],-d[:,1],d[:,2]
    fw=E*np.sin(a)+N*np.cos(a);rt=E*np.cos(a)-N*np.sin(a);F=fw*np.cos(p)+U*np.sin(p);u=U*np.cos(p)-fw*np.sin(p);F=np.maximum(F,1)
    X=f*rt/F;Y=-f*u/F;return np.c_[CX+X*np.cos(r)-Y*np.sin(r),CY+X*np.sin(r)+Y*np.cos(r)]
def fit(P,U,S,seeds,f0=1050,sf=150):
    best=None
    for s in seeds:
        fu=lambda q:np.r_[((pj(q,P)-U)/np.array(S)[:,None]).ravel(),(q[6]-f0)/sf,q[5]/3]
        o=least_squares(fu,s,x_scale=[50,50,20,5,3,2,100],loss='soft_l1',max_nfev=60)
        if best is None or o.cost<best.cost:best=o
    return best
J=(-905,5595,4026);K=(-2245,5245,3864);K2=(-4455,5645,3872)
if __name__=='__main__':
    U={'J':(370,277),'K':(760,390),'A':(555,605),'B':(617,590),'C':(272,550),'D':(350,545),'E':(430,556)}
    R=lambda x,y:(x,y,z(x,y)+1)
    cand=[(804,4385),(817,4392),(714,4484),(677,4535),(786,4420),(725,4470),(754,4629),(791,4604),(733,4587),(840,4555),(956,4409),(975,4384),(720,4650)]
    seeds=[(cx,cy,3780,232,-5,0,1050) for cx,cy in((1050,4250),(950,4350),(1000,4450),(1100,4350))]
    res=[]
    for A,B in itertools.permutations(cand,2):
        if np.hypot(A[0]-B[0],A[1]-B[1])>45:continue
        for C in cand:
            if C in(A,B):continue
            for KK in(K,K2):
                P=[J,KK,R(*A),R(*B),R(*C)];o=fit(P,np.array([U[k] for k in 'JKABD']),[4,6,8,8,14],seeds[:2]);res.append((o.cost,A,B,C,KK[0],o.x.round(1).tolist()))
    for r in sorted(res,key=lambda r:r[0])[:14]:print(round(r[0],2),*r[1:])
