# merge.py <map> out_folder box1.npz pts1.npz [box2.npz pts2.npz ...] : the map's tree list with the trees in each box (findtrees.py's output) replaced, 6 m in from the box edges. Writes <map>-trees.bin, <map>-tr.bin and says what changed
import sys
from common import *
from scipy.spatial import cKDTree
from findtrees import dline
def packed(T):   # the page's own packing, same as make/phone-speed/pack.py
    t=np.round(T*10).astype(np.int64);s=t[np.lexsort((t[:,1],t[:,0]//80,t[:,1]//2500,t[:,0]//2500))];z=lambda d:(lambda q:((q<<1)^(q>>15)).astype(np.int64)&65535)(((d+32768)&65535)-32768);two=lambda q:(q&255).astype('u1').tobytes()+(q>>8).astype('u1').tobytes();d=z(np.diff(s[:,:2],axis=0,prepend=0));return two(d[:,0])+two(d[:,1])+two(s[:,2])
def merge(m,pairs,edge=6):
    T=trees(m);gone=np.zeros(len(T),bool);N=[];used=[]
    for bf,pf in pairs:
        D=np.load(bf);b=D['b'];K=D['K']
        def q(A):
            r=(A[:,0]>=b[0]+edge)&(A[:,0]<b[1]-edge)&(A[:,1]>=b[2]+edge)&(A[:,1]<b[3]-edge)
            for u in used:r&=~((A[:,0]>=u[0])&(A[:,0]<u[1])&(A[:,1]>=u[2])&(A[:,1]<u[3]))
            return r
        o=q(T)&~gone;K=K[q(K)];used.append((b[0]+edge,b[1]-edge,b[2]+edge,b[3]-edge));old=T[o];gone|=o;E=np.load(pf);P=np.concatenate([E[k] for k in E.files]);P=P[~np.isin(P[:,3],[7,18])];t=cKDTree(P[:,:2]);k2=cKDTree(K[:,:2]) if len(K) else None
        stay=[]   # an old tree with nothing new within 3 m stays if its whole height is full of returns
        for a in old[(old[:,2]>5)&(dline(m,old[:,0],old[:,1])>6)]:
            if k2 is not None and k2.query(a[:2])[0]<=3:continue
            i=t.query_ball_point(a[:2],1.2)
            if len(i)>=20:zz=P[i,2]-np.percentile(P[i,2],1);(np.histogram(zz,8,(0,a[2]))[0]>0).mean()>.85 and (P[i,5]>1).mean()>.7 and stay.append(a)
        N+=[K]+([np.array(stay)] if stay else []);print(bf,'was',len(old),'now',len(K)+len(stay),'of them old ones kept',len(stay))
    N=np.concatenate(N);N=N[np.argsort(-N[:,2])];kill={max(i,j) for i,j in cKDTree(N[:,:2]).query_pairs(1.2)};N=np.delete(N,sorted(kill),0);print('doubles taken out',len(kill));return np.r_[T[~gone],N],len(T)
if __name__=='__main__':
    m,out,a=sys.argv[1],sys.argv[2],sys.argv[3:];os.makedirs(out,exist_ok=True);A,n=merge(m,list(zip(a[::2],a[1::2])));A=np.round(A*10)/10;np.round(A*10).astype('<u2').tofile(f'{out}/{m}-trees.bin');open(f'{out}/{m}-tr.bin','wb').write(packed(A));print(m,n,'->',len(A))
