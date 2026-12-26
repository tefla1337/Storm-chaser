import sys;sys.path.insert(0,'/root/w/src');import numpy as np,scipy.ndimage as nd,json;from newsnow import *
z=np.load('/tmp/lcc-work.npz');g,sn,D=z['g'],z['sn'],z['D'];op=z['op']&(D>.5);B,f,w=bands(g);np.savez('/tmp/bands.npz',B=np.array(B,'f4'),f=f,w=w)
W=g.shape[1];sb=np.zeros(g.shape,bool);sb[:,:6000]=1;k=op&sb;k[1::2]=0;k[:,1::2]=0;y=(sn)[k];d=D[k];b=[q[k] for q in B];fk,wk=f[k],w[k];print('cells',len(y))
ai=np.interp(fk,FE,np.arange(len(FE)));bi=np.interp(wk,WE,np.arange(len(WE)));i0=np.minimum(ai.astype(int),len(FE)-2);j0=np.minimum(bi.astype(int),len(WE)-2);u=ai-i0;v=bi-j0;n=len(FE)*len(WE)
import scipy.sparse as sp,scipy.sparse.linalg as sla
rows=np.arange(len(y));A=sum(sp.csr_matrix((q,(rows,(i0+p)*len(WE)+j0+r)),shape=(len(y),n)) for p,r,q in((0,0,(1-u)*(1-v)),(1,0,u*(1-v)),(0,1,(1-u)*v),(1,1,u*v)))
# smoothness between neighbouring entries, so empty corners follow their neighbours
idx=np.arange(n).reshape(len(FE),len(WE));P=[(a,b) for a,b in zip(idx[1:].ravel(),idx[:-1].ravel())]+[(a,b) for a,b in zip(idx[:,1:].ravel(),idx[:,:-1].ravel())];R=sp.csr_matrix((np.r_[np.ones(len(P)),-np.ones(len(P))],(np.r_[range(len(P)),range(len(P))],np.array(P).T.ravel())),shape=(len(P),n));AD=sp.diags(d)@A;RR=R.T@R*200
best=[]
for mult in(0,1):
    for c in(.6,.8,1.,1.2,1.5,2.):
        r=fill(b,d,c)
        M=AD if not mult else sp.diags(d+r)@A;t=y-(r if not mult else 0);T=sla.spsolve((M.T@M+RR).tocsc(),M.T@t);e=t-M@T;best.append((float(np.mean(e**2)),mult,c,T));print('fill also thinned' if mult else 'fill whole',c,'squared miss %.4f'%best[-1][0],flush=True)
e,mult,c,T=min(best,key=lambda q:q[0]);T=T.reshape(len(FE),len(WE)).clip(.02,1.3);print('picked',mult,c);cnt=np.asarray(A.sum(0)).reshape(T.shape).astype(int);print('wide',WE);[print(int(FE[i]),T[i].round(2),cnt[i]) for i in range(len(FE))];np.savez('/root/w/newrule.npz',T=T,c=c,mult=mult)
