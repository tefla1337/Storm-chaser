# dist.py <map>:<i_j> ... : how far the lighter rock lies from the computer version, in inches (MAPS=the maps folder)
import sys,numpy as np;sys.argv_=sys.argv
from lite import *
from scipy.spatial import cKDTree
def d(mk,f):
    m0,k=mk
    h,b,P,C,I=read(V+f'{m0}-t{k}-cliff.bin');h2,_,Q,C2,J=read(f);s=h['st'];r=np.random.default_rng(0)
    t=J.astype(int);A,B,D=Q[t[:,0]]*s,Q[t[:,1]]*s,Q[t[:,2]]*s;ar=np.linalg.norm(np.cross(B-A,D-A),axis=1)/2;m=1200000;i=r.choice(len(t),m,p=ar/ar.sum());u=r.random((m,2));w=u.sum(1)>1;u[w]=1-u[w];S=A[i]+(B-A)[i]*u[:,:1]+(D-A)[i]*u[:,1:];N=np.cross(B-A,D-A);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    keep=np.zeros(len(P),bool);tr=cKDTree(S);X=P*s;_,near=cKDTree(Q*s).query(X,1);x=X[r.choice(len(X),min(30000,len(X)),False)];dd,j=tr.query(x,4);pd=np.abs(((x[:,None]-S[j])*N[i[j]]).sum(2)).min(1);pd=pd[dd[:,0]<1.5];return np.percentile(pd,[50,90,99])*39.37
if __name__=='__main__':
    for a in sys.argv[1:]:m0,k=a.split(':');print(a,'inches off, half / 90% / 99%',d((m0,k),V+f'{m0}-t{k}-rock3.bin').round(1),flush=True)
