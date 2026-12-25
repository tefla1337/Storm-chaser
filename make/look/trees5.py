# Drop trees that the finest ground shows standing on a cliff face. trees5.py <map> <folder with <map>-trees.bin> : rewrites that file
# Run runs5.py <map> first (it leaves the 1 m ground made from the squares in /tmp). Dropped: ground steeper than 58 degrees over about 5 m, or its drop within 3 m is more than 0.8 of the tree's height
import sys,numpy as np,scipy.ndimage as nd
m,o=sys.argv[1:];g=np.load(f'/tmp/r5-{m}.npz')['g'];H,W=g.shape;T=np.fromfile(f'/root/w/sm/maps/{m}-trees.bin','<u2').reshape(-1,3);t=T/10;i=t[:,0].astype(int).clip(0,W-1);j=t[:,1].astype(int).clip(0,H-1)
gy,gx=np.gradient(nd.gaussian_filter(g,2));s=np.degrees(np.arctan(np.hypot(gx,gy)))[j,i];d=(nd.maximum_filter(g,7)-nd.minimum_filter(g,7))[j,i]
x=(s>58)|(d>.8*t[:,2])&(s>45);T[~x].astype('<u2').tofile(f'{o}/{m}-trees.bin');print(m,len(T),'trees, dropped',int(x.sum()),'tallest dropped',t[x,2].max() if x.any() else 0)
