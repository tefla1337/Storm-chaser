# the table once more around the final shape part, Snowbird only
import sys;sys.path.insert(0,'/root/w/src');import numpy as np,multiprocessing as mp,scipy.sparse as sp,scipy.sparse.linalg as sla;from newsnow import *
g,sn,D,op=[np.load(f'/tmp/w-{k}.npy',mmap_mode='r') for k in('g','sn','D','op')];Df=np.load('/tmp/r-Df.npy',mmap_mode='r');H,W=g.shape;W0=6000;n=len(FE)*len(WE)
def go(a):
    y0,y1,x0,x1=a;p=150;Y,Z,U,V=max(0,y0-p),min(H,y1+p),max(0,x0-p),min(W,x1+p);q=np.array(g[Y:Z,U:V]);d=np.array(Df[Y:Z,U:V]);d=np.where(d>0,d,1.9).astype('f4');B,f,w=bands(q);r=fill2(q,B,d);k=np.zeros(q.shape,bool);k[y0-Y:y1-Y:2,x0-U:x1-U:2]=1;k&=np.asarray(op[Y:Z,U:V])&(np.asarray(D[Y:Z,U:V])>.5)
    y=np.asarray(sn[Y:Z,U:V])[k];h=np.maximum((d+r)[k],0);ai=np.interp(f[k],FE,np.arange(len(FE)));bi=np.interp(w[k],WE,np.arange(len(WE)));i0=np.minimum(ai.astype(int),len(FE)-2);j0=np.minimum(bi.astype(int),len(WE)-2);u=ai-i0;v=bi-j0;R=np.arange(len(y))
    M=sp.diags(h)@sum(sp.csr_matrix((c,(R,(i0+s)*len(WE)+j0+t)),shape=(len(y),n)) for s,t,c in((0,0,(1-u)*(1-v)),(1,0,u*(1-v)),(0,1,(1-u)*v),(1,1,u*v)));return (M.T@M).toarray(),M.T@y,len(y)
if __name__=='__main__':
    J=[(y,min(y+1200,H),x,min(x+1200,W0)) for y in range(0,H,1200) for x in range(0,W0,1200)];J=[j for j in J if op[j[0]:j[1],j[2]:j[3]].any()]
    with mp.Pool(4) as p:o=p.map(go,J)
    A=sum(q[0] for q in o);b=sum(q[1] for q in o);idx=np.arange(n).reshape(len(FE),len(WE));P=np.r_[np.c_[idx[1:].ravel(),idx[:-1].ravel()],np.c_[idx[:,1:].ravel(),idx[:,:-1].ravel()]];S=np.zeros((len(P),n));S[range(len(P)),P[:,0]]=1;S[range(len(P)),P[:,1]]=-1
    T=np.linalg.solve(A+S.T@S*200,b).reshape(len(FE),len(WE));raw=T.copy()
    # flat ground: plowed roads and lots pull it down, benches with drifts up. Neither is drawn
    T[:2,:3]=1;T=T.clip(.02,1.15);np.savez('/root/w/newrule2.npz',T=T);print(sum(q[2] for q in o),'cells');print('wide',WE);[print(int(FE[i]),raw[i].round(2)) for i in range(len(FE))]
