# WindNinja 3.13 from conda writes zeros in its last step after a momentum run (its reading of output.raw fails), so grid output.raw here: grid.py <run folder>
import sys,glob,os,numpy as np
from scipy.interpolate import LinearNDInterpolator
d=sys.argv[1];r=np.loadtxt(glob.glob(d+'/NINJAFOAM*/output.raw')[0],delimiter=',',skiprows=1);v0=glob.glob(d+'/*_vel.asc')[0]
L=open(v0).read().split('\n')[:6];H={l.split()[0].lower():float(l.split()[1]) for l in L};nx,ny,c=int(H['ncols']),int(H['nrows']),H['cellsize']
X,Y=np.meshgrid(H['xllcorner']+(np.arange(nx)+.5)*c,H['yllcorner']+(ny-np.arange(ny)-.5)*c)
from scipy.spatial import cKDTree
P=r[:,:2];f=LinearNDInterpolator(P,r[:,3:5]);g=f(X,Y);b=np.isnan(g[...,0]);g[b]=r[cKDTree(P).query(np.c_[X[b],Y[b]])[1],3:5];s=np.hypot(g[...,0],g[...,1])
for p,q in((v0,s),(v0.replace('_vel','_ang'),np.degrees(np.arctan2(-g[...,0],-g[...,1]))%360)):open(p,'w').write('\n'.join(L)+'\n'+'\n'.join(' '.join('%.3f'%x for x in row) for row in q)+'\n')
print(os.path.basename(os.path.dirname(d.rstrip('/'))),os.path.basename(d.rstrip('/')),'wind mean %.1f max %.1f'%(s.mean(),s.max()),'filled at the edge',int(b.sum()),'OK' if 2<s.mean()<15 else 'BAD')
