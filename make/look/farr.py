# distant shadows for one map, every hour, on a 2 m grid (0-255), plus the broad shade of hollows and woods. farr.py <map>
import sys,math,numpy as np,scipy.ndimage as nd
m=sys.argv[1];s=open('/root/w/src/lit2.py').read();sys.argv=['x',m];exec(s[:s.index("for a in sys.argv[2:]")])
np.save(f'/root/w/farr/{m}-ao.npy',ao[:H//2*2,:W//2*2].reshape(H//2,2,W//2,2).mean((1,3)).astype('f2'))
z2=z[:H//2*2,:W//2*2].reshape(H//2,2,W//2,2).mean((1,3));wd=np.load(D+'-wide.npy');q=z[:H//10*10,:W//10*10].reshape(H//10,10,W//10,10).mean((1,3));wd[600:600+q.shape[0],600:600+q.shape[1]]=q
for h in range(8,16):
    az,al=sun(h+.5);far=sh(wd,wd,10,40,6500,az,al,8)[600:600+q.shape[0],600:600+q.shape[1]];far=np.minimum(nd.zoom(far,5,order=1,grid_mode=True,mode='nearest'),1);o=np.minimum(far,sh(z2,z2,2,44,900,az,al,3)[:far.shape[0],:far.shape[1]]);np.save(f'/root/w/farr/{m}-{h}.npy',(o*255).astype('u1'))
print(m,'done')
