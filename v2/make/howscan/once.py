# once.py : the 200 m square, each hit once. The open copy of the 2018 scan lists every hit twice at Alta and Snowbird; 2023's doesn't
import numpy as np
for a,b in(('p18','UA'),('p23','UB')):
    A=np.load(f'db/{a}.npy');A=A[(A[:,0]>=5800)&(A[:,0]<6000)&(A[:,1]>=1950)&(A[:,1]<2150)&~np.isin(A[:,3],[7,18])];_,i=np.unique(np.round(A[:,[0,1,2,7]],3),axis=0,return_index=True);U=A[np.sort(i)];print(a,len(A),'records',len(U),'hits');np.save(f'db/{b}.npy',U)
