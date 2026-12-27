import sys,glob,numpy as np,laspy
from want import want,B
import multiprocessing as mp
m,out=sys.argv[1:3];fs=sys.argv[3:];W=want(m);a,b,c,d,crs=B[m]
def rd(f):
    P=[];C=[]
    with laspy.open(f) as l:
        for q in l.chunk_iterator(4_000_000):
            u=np.asarray(q.x)-a;v=d-np.asarray(q.y);i=(u//8).astype(int);j=(v//8).astype(int);o=(i>=0)&(j>=0)&(i<W.shape[1])&(j<W.shape[0]);o[o]=W[j[o],i[o]]
            o&=~np.asarray(q.withheld).astype(bool)
            if o.any():P.append(np.c_[u,v,np.asarray(q.z)][o].astype('f4'));C.append(np.c_[np.asarray(q.classification),np.asarray(q.return_number),np.asarray(q.number_of_returns)][o].astype('u1'))
    return (np.concatenate(P),np.concatenate(C)) if P else None
if __name__=='__main__':
    print(m,crs)
    with mp.Pool(2) as p:O=[x for x in p.imap(rd,fs) if x]
    p=np.concatenate([o[0] for o in O]);c=np.concatenate([o[1] for o in O]);np.savez(out,p=p,c=c);print(m,len(p)/1e6,np.unique(c[:,0],return_counts=True))
