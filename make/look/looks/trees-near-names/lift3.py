import numpy as np,glob,scipy.ndimage as nd
R=[]
for f in glob.glob('/tmp/lg-*.npz')+glob.glob('/tmp/lf-*.npz'):
    D=np.load(f);P=np.concatenate([D['s0'],D['s1']]);P=P[~np.isin(P[:,3],[7,18])]
    if len(P)<99:continue
    x0,y0=P[:,0].min(),P[:,1].min();i=(P[:,0]-x0).astype(int);j=(P[:,1]-y0).astype(int);W,H=i.max()+1,j.max()+1
    g=np.full((H,W),np.inf);np.minimum.at(g,(j,i),P[:,2]);g=nd.minimum_filter(g,3);g=np.where(np.isfinite(g),g,np.nanmin(P[:,2]));h=P[:,2]-g[j,i];v=(h>6.5)&(h<40)
    mid=np.zeros((H,W),int);m=(h>2)&(h<6);np.add.at(mid,(j[m],i[m]),1);mid=nd.maximum_filter(mid,3);k=v&(mid[j,i]==0);R.append(np.c_[P[k,0],P[k,1],h[k]]);print(f,len(P),int(k.sum()),flush=True)
np.save('/tmp/liftpts.npy',np.concatenate(R))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
o=np.concatenate(R);f=plt.figure(figsize=(18,7));r=o[:,1]-(1492+(o[:,0]-4801)*.5);plt.scatter(o[:,0],r,c=o[:,2],s=4,cmap='jet',vmin=7,vmax=22);plt.plot([4801,5794,6097,6154],[0,1979-1492-993*.5,2128-1492-1296*.5,2156-1492-1353*.5],'b');plt.grid();plt.xticks(range(4800,6200,50));plt.ylim(-42,50);plt.tight_layout();plt.savefig('lift.png',dpi=70)
