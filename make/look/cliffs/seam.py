# seam.py <map>: how well neighbouring squares' faces meet: distance from one square's last half meter to the other's surface
import sys,glob,re,numpy as np
from embreex import rtcore_scene as rs
from scipy.spatial import cKDTree
m=sys.argv[1];L={}
for f in glob.glob(f'raw/{m}-?_?-mesh.npz'):i,j=map(int,re.search(r'-(\d)_(\d)-',f).groups());z=np.load(f);L[i,j]=(z['V']+[i*768-60,j*768-60,0],z['F'])
A=[]
for(i,j),(V,F) in L.items():
    for di,dj in((1,0),(0,1)):
        if (i+di,j+dj) not in L:continue
        W,G=L[i+di,j+dj];ax=0 if di else 1;e=(i+1)*768 if di else (j+1)*768
        def samp(V,F):
            T=V[F[np.abs(V[F][:,:,ax]-e).min(1)<3]];r=np.random.default_rng(0);k=np.repeat(np.arange(len(T)),60);a=np.sort(r.random((len(k),2)),1);b=np.c_[a[:,0],a[:,1]-a[:,0],1-a[:,1]];P=np.einsum('na,nad->nd',b,T[k]);return P[np.abs(P[:,ax]-e)<.3]
        p,q=samp(V,F),samp(W,G)
        if len(p)<50 or len(q)<50:continue
        d=cKDTree(q).query(p)[0];A.append(d);print((i,j),'-',(i+di,j+dj),len(p),'cm: half %.0f, 90%% %.0f, 98%% %.0f, over 0.5 m %.1f%%'%(*np.percentile(d*100,[50,90,98]),(d>.5).mean()*100))
d=np.concatenate(A);print('all',np.percentile(d*100,[50,90,98]).round(),(d>.5).mean())
