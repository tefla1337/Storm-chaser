# final.py: the whole map's trees. Boxes already redone (mk.py) and Supreme's corridor stay as they are; elsewhere the new list (all.py) plus old trees that are really full of returns (all2.py)
import sys,os,glob;sys.path.insert(0,'/root/w/kit');os.environ['MAPS']='/root/w/kitmaps/'
import numpy as np
from scipy.spatial import cKDTree
import merge;from cls import dline as sup
T=np.fromfile('/root/w/ready/altabird-trees.bin','<u2').reshape(-1,3)/10
B=dict(sup=(5820,6040,1920,2130),fz=(1990,2230,2830,3130),baldy=(2460,2840,2220,2540),dog=(3120,3440,2430,2720),cec=(4230,4500,2450,2700),kong2=(1100,1300,3600,3800))
def done(A):
    r=sup(A[:,0],A[:,1])<60
    r&=(A[:,0]>4801-40)
    for b in B.values():r|=(A[:,0]>=b[0]+6)&(A[:,0]<b[1]-6)&(A[:,1]>=b[2]+6)&(A[:,1]<b[3]-6)
    return r
D=np.load('/tmp/allO.npz');K=D['O'][D['k']][:,:3];S=[];emp=[]
for f in glob.glob('all2/*.npz'):
    q=np.load(f)
    if len(q['stay']):S.append(q['stay'][q['stay'][:,0]>107] if int(q['n'])==-1 else q['stay'])   # no laser points there: the west strip's old trees are ones from the east edge, wrapped round
for f in glob.glob('all/*.npz'):
    q=np.load(f)
    if int(q['n'])<2000:emp.append(tuple(map(int,os.path.basename(f)[:-4].split('_'))))
exec(open('/root/w/h-trees/trim.py').read())
S=np.concatenate(S);em=np.array([(int(a//256),int(b//256)) in set(emp) for a,b in T[:,:2]]);old=T[done(T)|(em&(T[:,0]>107))];old=np.r_[old,(lambda q:q[done(q)&~((q[:,0]>4761)&(sup(q[:,0],q[:,1])<60))&(cKDTree(old[:,:2]).query(q[:,:2])[0]>3)])(TALL)];TL=TALL[~done(TALL)];TL=TL[cKDTree(K[:,:2]).query(TL[:,:2])[0]>2.2];K=K[~done(K)];S=S[~done(S)]
LST=np.concatenate([np.load(f'/root/w/h-trees/last{w}.npy') for w in range(3)]) if os.path.exists('/root/w/h-trees/last2.npy') else np.zeros((0,3));q=np.r_[K,S,TL];q=q[q[:,2]>6];LST=LST[(cKDTree(q[:,:2]).query(LST[:,:2])[0]>4)&~done(LST)] if len(LST) else LST;print('last tall ones put back (samp2.py)',len(LST))
N=np.r_[K,S,TL,LST];N=N[np.argsort(-N[:,2])];kill={max(i,j) for i,j in cKDTree(N[:,:2]).query_pairs(1.2)};N=np.delete(N,sorted(kill),0);d=cKDTree(old[:,:2]).query(N[:,:2])[0];N=N[d>1.2]
A=np.r_[old,N];A=A[(A[:,0]>=0)&(A[:,1]>=0)&(A[:,0]<MAXX)&(A[:,1]<5070)];A=A[cKDTree(BAD).query(A[:,:2])[0]>1.5];c=cars(A);print('tall added',len(TL),'in the named boxes',len(old)-(done(T)|(em&(T[:,0]>107))).sum(),'cars out',c.sum());A=A[~c];A=np.round(A*10)/10
o=sys.argv[1];np.round(A*10).astype('<u2').tofile(o+'altabird-trees.bin');open(o+'altabird-tr.bin','wb').write(merge.packed(A));print(len(T),'->',len(A),'kept as is',len(old),'old added back',len(S),'doubles',len(kill),'over 13 ft',int((A[:,2]>=4).sum()),'live over 13 ft',int((T[:,2]>=4).sum()),'empty blocks',len(emp))
