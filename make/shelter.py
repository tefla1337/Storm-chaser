# How much wind a spot keeps behind higher ground (RULE-9.md). shelter(Z, cell size m, direction the wind comes from) -> share 0.35 to 1
import numpy as np
from scipy.ndimage import map_coordinates
def sx(Z,c,a,h=10,near=40,far=500):
    I,J=np.mgrid[:Z.shape[0],:Z.shape[1]].astype(float);L=[]
    for q in(a-15,a,a+15):
        t=np.radians(q);m=np.full(Z.shape,-90.)
        for d in np.arange(near,far+1,20):
            z=map_coordinates(Z,[I-np.cos(t)*d/c,J+np.sin(t)*d/c],order=1,mode='nearest');m=np.maximum(m,np.degrees(np.arctan((z-Z-h)/d)))
        L.append(m)
    return np.median(L,0)
def shelter(Z,c,a):return np.interp(sx(Z,c,a),[5,25],[1,.35])
