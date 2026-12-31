# green.py : how many of our trees have a green crown beside them in the summer photo, against random spots (NDVI = near infrared against red)
import numpy as np
from prep import *
a=np.load('db/naip.npy').astype('f4');v=(a[3]-a[0])/np.maximum(a[3]+a[0],1);px=200/v.shape[1];print(a.shape,px,'m a pixel')
from scipy.ndimage import maximum_filter
T=np.load('db/t-f2172add.npy')[:,:2]-[X0,Y0];R=np.random.default_rng(1).random((40000,2))*200
for r in(1,2):
    k=np.arange(-int(r/px)-1,int(r/px)+2);y,x=np.meshgrid(k,k,indexing='ij');m=maximum_filter(v,footprint=np.hypot(x,y)*px<=r)
    for t in(.15,.2,.25,.3):f=lambda P:(m[np.clip((P[:,1]/px).astype(int),0,v.shape[0]-1),np.clip((P[:,0]/px).astype(int),0,v.shape[1]-1)]>t).mean();print('within',r,'m, over',t,'trees %.0f%%'%(100*f(T)),'random %.0f%%'%(100*f(R)))
