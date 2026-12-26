# b3.py <tag of the -h build> : exact distance from held-back points to the drawn cliffs, and to today's ground without its snow (the bare half-meter ground)
import sys,numpy as np,json
from scipy.spatial import cKDTree
from trimesh.triangles import closest_point
def rep(n,V,F,X,S):
    c=V[F].mean(1);d,i=cKDTree(c).query(X,40,workers=4);p=closest_point(V[F[i.ravel()]],np.repeat(X,40,0));e=np.linalg.norm(p-np.repeat(X,40,0),axis=1).reshape(-1,40).min(1);o=[(int(((S>=a)&(S<b)).sum()),*np.round(np.percentile(e[(S>=a)&(S<b)],[50,90])*100,1).tolist()) if ((S>=a)&(S<b)).sum()>20 else None for a,b in((45,55),(55,65),(65,75),(75,90))];print(f'{n:16}',len(F),o,'all 50/90/98%%: %.0f %.0f %.0f cm'%tuple(np.percentile(e,[50,90,98])*100),flush=True);return e
if __name__=='__main__':
    for tag in sys.argv[1:]:
        h=np.load(f"q/{tag.split('@')[0]}-hold.npz");X,S=h['X'],h['s'];z=np.load(f'raw/{tag.replace("@","")}-in.npz');g=z['g'];W,H=g.shape[1]/2-60,g.shape[0]/2-60;k=(h['on']>0)&(X[:,0]>61)&(X[:,1]>61)&(X[:,0]<W-1)&(X[:,1]<H-1);X=X[k];S=S[k];r=np.random.default_rng(0).choice(len(X),min(len(X),20000),False);X=X[r];S=S[r]
        q=np.load(f'raw/{tag.replace("@","")}-mesh.npz');rep(tag,q['V'],q['F'],X,S)
        if '@' not in tag:
            h_,w_=g.shape;import scipy.ndimage as nd;ins=nd.binary_dilation(z['inside'],iterations=3);yy,xx=np.mgrid[:h_,:w_];k=(np.arange(h_-1)[:,None]*w_+np.arange(w_-1))[ins[:-1,:-1]];rep('ground today',np.c_[xx.ravel()*.5+.25,yy.ravel()*.5+.25,g.ravel()].astype('f8'),np.r_[np.c_[k,k+w_,k+1],np.c_[k+1,k+w_,k+w_+1]],X,S)
