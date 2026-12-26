# mk.py: the map's tree list with the boxes round the named spots, and the Supreme lift's corridor, replaced. Overlapping boxes: first one wins
import numpy as np
from cls import keep,dline
from scipy.spatial import cKDTree
F='/root/w/sm/maps/altabird-trees.bin';T=np.fromfile(F,'<u2').reshape(-1,3)/10;N=[];used=[];gone=np.zeros(len(T),bool)
for k in('sup','fz','baldy','dog','cec','kong2','l1','l2','l3','l4'):
    D=np.load(f'/tmp/tr-{k}.npz');b=D['b'];O=D['O'];K=O[keep(O,k)];m=0 if k[0]=='l' else 6
    def q(A):
        r=(A[:,0]>=b[0]+m)&(A[:,0]<b[1]-m)&(A[:,1]>=b[2]+m)&(A[:,1]<b[3]-m)
        for u in used:r&=~((A[:,0]>=u[0])&(A[:,0]<u[1])&(A[:,1]>=u[2])&(A[:,1]<u[3]))
        return r&((dline(A[:,0],A[:,1])<60) if k[0]=='l' else True)
    o=q(T);K=K[q(K)];used.append((b[0]+m,b[1]-m,b[2]+m,b[3]-m)) if k[0]!='l' else 0
    d,_=cKDTree(K[:,:2]).query(T[o][:,:2]);e,_=cKDTree(T[o][:,:2]).query(K[:,:2]);gone|=o;N.append(K[:,:3])
    print(k,'was',o.sum(),'now',len(K),'old with none within 3 m',int((d>3).sum()),'new over 16 ft with no old within 3 m',int(((e>3)&(K[:,2]>5)).sum()),flush=True)
N=np.concatenate(N)
# an old tree nothing new stands near stays if its whole height is filled with returns and it isn't a chair or tower of Supreme
P=np.concatenate([np.load(f+'.npz')[s] for f in('sup','fz','baldy','dog','cec','kong2','l1','l2','l3','l4') for s in('s0','s1')]);P=P[~np.isin(P[:,3],[7,18])];kp=cKDTree(P[:,:2]);O=T[gone];O=O[(cKDTree(N[:,:2]).query(O[:,:2])[0]>3)&(O[:,2]>5)&(dline(O[:,0],O[:,1])>6)];b=[]
for o in O:
    i=kp.query_ball_point(o[:2],1.2)
    if len(i)>=20:
        zz=P[i,2]-np.percentile(P[i,2],1);b.append((np.histogram(zz,8,(0,o[2]))[0]>0).mean()>.85 and (P[i,5]>1).mean()>.7)
    else:b.append(False)
print('old ones kept',sum(b));N=np.r_[N,O[np.array(b)]];N=N[np.argsort(-N[:,2])];tk=cKDTree(N[:,:2]);kill=set()
for i,j in tk.query_pairs(1.2):kill.add(max(i,j))   # the taller of two within 4 ft
N=np.delete(N,sorted(kill),0);print('doubles out',len(kill))
A=np.r_[T[~gone],N];np.round(A*10).astype('<u2').tofile('/root/w/h-trees/altabird-trees.bin');print(len(T),'->',len(A))
