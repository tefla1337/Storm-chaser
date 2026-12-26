# bare ground with its 60 m margin again, from the saved squares, for the light scripts
import sys,json,numpy as np;sys.path.insert(0,'/mnt/project-files/sharper-terrain/desktop-ground');import multiprocessing as mp
from lib import ground,TL
def unwrap(m,k,g):
    # the saved squares wrap round at 655.36 m above their lowest point (two Highlands squares, 0_4 and 0_5): put it back, from the 1 m ground
    z=np.load(f'/root/w/all/{m}-z.npy',mmap_mode='r');y=np.clip(np.arange(g.shape[0])//2+k[1]*768-60,0,z.shape[0]-1);x=np.clip(np.arange(g.shape[1])//2+k[0]*768-60,0,z.shape[1]-1);d=np.asarray(z[y[0]:y[-1]+1,x[0]:x[-1]+1])[np.ix_(y-y[0],x-x[0])]-g;n=np.rint(d/655.36)
    if n.any():print(m,k,'put back',int((n!=0).sum()),flush=True);g=(g+n*655.36).astype('f4')
    return g
def f(a):
    m,k=a
    g=ground(m,*k);g=unwrap(m,k,g);n=f'/root/w/gd/{m}-{k[0]}_{k[1]}';np.save(n+'.npy',g);np.save(n+'-dn.npy',np.zeros((4,4),'u1'));json.dump([] if m in('highlands','snowmass') else [['bushes',0]],open(n+'.json','w'))
if __name__=='__main__':
    with mp.Pool(4) as p:p.map(f,[(m,k) for m in sys.argv[1:] for k in TL(m)])
