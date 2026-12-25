# ground every 0.5 m from raw laser points for a patch. Rock with no trees keeps its unclassified last returns, which the survey's own ground filter throws away on cliffs.
import numpy as np,time,scipy.ndimage as nd
from scipy.interpolate import LinearNDInterpolator
X0,Y0,X1,Y1=2000,700,3350,2900;A=np.concatenate([np.load('ew/o.npz')['a']]);z=np.load('all/abasin-z.npy');can=np.load('all/abasin-can.npy')
wood=nd.binary_dilation(can>=2.5,iterations=4);sm=nd.gaussian_filter(z,1);gy,gx=np.gradient(sm);sl=np.degrees(np.arctan(np.hypot(gx,gy)))
i,j=A[:,0].astype(int).clip(0,3349),A[:,1].astype(int).clip(0,3809);last=A[:,4]==A[:,5];dz=A[:,2]-z[j,i]
k=(A[:,3]==2)|((A[:,3]==1)&last&~wood[j,i]&(sl[j,i]>32)&(abs(dz)<6));P=A[k];print('ground',int((A[:,3]==2).sum()),'plus rock',int(k.sum()-(A[:,3]==2).sum()))
# one point per 0.5 m cell: the mean. Then drop lone spikes against the median of the cells around
ci=((P[:,0]-X0)*2).astype(int);cj=((P[:,1]-Y0)*2).astype(int);W,H=(X1-X0)*2,(Y1-Y0)*2;id=cj*W+ci;n=np.bincount(id,minlength=W*H);f=lambda v:np.bincount(id,v,W*H)/np.maximum(n,1)
x,y,h=f(P[:,0]),f(P[:,1]),f(P[:,2]);q=n>0;t=time.time();I=np.nonzero(q)[0];print('filled 0.5 m cells %.2f'%q.mean())
out=np.full((H,W),np.nan,'f4');T=400
for a in range(0,H,T):
    for b in range(0,W,T):
        r=np.zeros((H,W),bool);r[max(0,a-24):a+T+24,max(0,b-24):b+T+24]=1;s=np.nonzero(q&r.ravel())[0];L=LinearNDInterpolator(np.c_[x[s],y[s]],h[s]);yy,xx=np.mgrid[a:min(a+T,H),b:min(b+T,W)];out[a:a+T,b:b+T]=L(X0+xx/2+.25,Y0+yy/2+.25)
zz=nd.zoom(z[Y0:Y1,X0:X1],2,order=1,grid_mode=True,mode='nearest');g=np.isnan(out);out[g]=zz[g];m=nd.median_filter(out,5);b=abs(out-m)>1.2;out[b]=m[b];print('gap %.4f spikes %.4f %d s'%(g.mean(),b.mean(),time.time()-t),'fine v map pct',np.percentile(out-zz,[5,50,95]).round(2))
np.save('ew/f.npy',out)
