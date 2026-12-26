# holes2.py <tag>...: open edges of a drawn surface that are not at the zone's or the square's edge
import sys,numpy as np,scipy.ndimage as nd
for t in sys.argv[1:]:
    z=np.load(f'raw/{t}-in.npz');ins,g=z['inside'],z['g'];q=np.load(f'raw/{t}-mesh.npz');V,F=q['V'],q['F'];e=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1);u,c=np.unique(e,axis=0,return_counts=True);b=u[c==1];P=V[b].mean(1);L=np.linalg.norm(V[b[:,0]]-V[b[:,1]],axis=1);d=nd.distance_transform_edt(ins)*.5;D=d[(P[:,1]*2).astype(int),(P[:,0]*2).astype(int)];W,H=g.shape[1]/2-60,g.shape[0]/2-60;k=(D>1.5)&(P[:,0]>61)&(P[:,1]>61)&(P[:,0]<W-1)&(P[:,1]<H-1);print(t,'open edge inside: %.0f m'%L[k].sum(),'of',round(L.sum()));Q=P[k]
    if len(Q):
        lo=nd.minimum_filter(g,17)[(Q[:,1]*2).astype(int),(Q[:,0]*2).astype(int)];hi=nd.maximum_filter(g,17)[(Q[:,1]*2).astype(int),(Q[:,0]*2).astype(int)];print(' below the low bound+1: %d, above the high bound-1: %d, of %d'%((Q[:,2]<lo-5).sum(),(Q[:,2]>hi+5).sum(),len(Q)));r=np.round(Q[:,:2]/10).astype(int);u,n=np.unique(r,axis=0,return_counts=True);o=np.argsort(-n)[:6];print(' where (m in square, z):',[(int(a*10-60),int(b*10-60),int(m)) for (a,b),m in zip(u[o],n[o])])
