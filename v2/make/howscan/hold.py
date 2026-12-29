# hold.py : does the doubled 2018 scan flatter the held-back check of the 3D rock? The cliffs3d/v2 build (b1, b2, b3) on this one 200 m square, twice:
# "as built" every record on its own (a held-back 2018 hit can have its twin in the build), "clean" each hit once
import sys,numpy as np,scipy.ndimage as nd,pymeshlab as ml,fast_simplification as fs,trimesh
from scipy.spatial import cKDTree
from prep import *
g=bare();c8=lambda a,x,y:mc(a,[(y-Y0)*2,(x-X0)*2],order=1,mode='nearest');gy,gx=np.gradient(nd.gaussian_filter(g,1.2),.5);sl=np.degrees(np.arctan(np.hypot(gx,gy)));gy2,gx2=np.gradient(nd.gaussian_filter(g,2),.5)
T=np.load('db/t-f2172add.npy');wood=np.zeros(g.shape,bool);j,i=((T[:,1]-Y0)*2).astype(int),((T[:,0]-X0)*2).astype(int);k=(j>=0)&(i>=0)&(j<g.shape[0])&(i<g.shape[1]);wood[j[k],i[k]]=1;wood=nd.distance_transform_edt(~wood)*.5<3
zone=nd.distance_transform_edt(~((sl>50)&~wood))*.5<1.5;zone[:12]=zone[-12:]=0;zone[:,:12]=zone[:,-12:]=0
import time;T0=time.time();say=lambda *a:print('  %3.0fs'%(time.time()-T0),*a,flush=True)
def run(twin,seed=1):
    A=np.load('db/UA.npy');A=np.r_[A,A] if twin else A;B=np.load('db/UB.npy');w=c8(nd.binary_dilation(sl>58,iterations=2).astype('f4'),B[:,0],B[:,1])>.5;P=np.r_[A,B[w]]
    P=P[(P[:,4]==P[:,5])&(c8(nd.binary_dilation(zone,iterations=4).astype('f4'),P[:,0],P[:,1])>.5)];nx,ny=c8(gx2,P[:,0],P[:,1]),c8(gy2,P[:,0],P[:,1]);nl=np.sqrt(nx**2+ny**2+1);dn=(P[:,2]-c8(g,P[:,0],P[:,1]))/nl
    k=(np.abs(dn)<1.5)&~((P[:,3]!=2)&(dn>.35)&(np.hypot(nx,ny)<1.19))&~((P[:,3]!=2)&(c8(wood.astype('f4'),P[:,0],P[:,1])>.5));P,nx,ny,nl=P[k],nx[k],ny[k],nl[k];X=np.c_[P[:,0]-X0,P[:,1]-Y0,P[:,2]-3000];ref=np.c_[-nx,-ny,np.ones(len(nx))]/nl[:,None]
    r=np.random.default_rng(seed).random(len(X))<.1;H=X[r];X=X[~r];ref=ref[~r]
    D,I=cKDTree(X).query(X,16,workers=4);Q=X[I]-X[I].mean(1,keepdims=True);w,U=np.linalg.eigh(np.einsum('nai,naj->nij',Q,Q));N=U[:,:,0];N*=np.sign((N*ref).sum(1))[:,None];f=np.abs(((X[I[:,1:]].mean(1)-X)*N).sum(1));k=(f<.45)&(D[:,8]<np.where(c8(sl,X[:,0]+X0,X[:,1]+Y0)>62,2.6,1.6));X,N=X[k],N[k]
    hv=np.zeros(g.shape,bool);hv[(X[:,1]*2).astype(int),(X[:,0]*2).astype(int)]=1;far=nd.distance_transform_edt(~hv)*.5;ring=(nd.distance_transform_edt(~zone)*.5<7)&~zone;j,i=np.nonzero(ring|(zone&(far>1.6)&(sl<62)));c=np.c_[i*.5,j*.5,g[j,i]-3000];n=np.c_[-gx[j,i],-gy[j,i],np.ones(len(i))];n/=np.linalg.norm(n,axis=1)[:,None]
    say('points',len(X));s=ml.MeshSet();s.add_mesh(ml.Mesh(vertex_matrix=np.r_[X,c],v_normals_matrix=np.r_[N,n]));s.generate_surface_reconstruction_screened_poisson(depth=9,samplespernode=1.5,pointweight=6,iters=8,threads=1,preclean=False);m=s.current_mesh();V,F=m.vertex_matrix(),m.face_matrix();c=V[F].mean(1);j,i=np.clip((c[:,1]*2).astype(int),0,400),np.clip((c[:,0]*2).astype(int),0,400);F=F[zone[j,i]&(np.abs(c[:,2]+3000-g[j,i])<14)]
    say('faces',len(F));x=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,1]]-V[F[:,0]]);ar=np.linalg.norm(x,axis=1).sum()/2;u=np.unique(F);q=np.full(len(V),-1);q[u]=np.arange(len(u));v,f=fs.simplify(V[u].astype('f4'),q[F],target_count=min(int(ar*4),len(F)-1),agg=7)
    k=(c8(sl,H[:,0]+X0,H[:,1]+Y0)>50)&(c8(nd.binary_erosion(zone,iterations=2).astype('f4'),H[:,0]+X0,H[:,1]+Y0)>.5);H=H[k];R=v[f];_,I=cKDTree(R.mean(1)).query(H,24,workers=4);C=trimesh.triangles.closest_point(R[I.ravel()],np.repeat(H,24,0));d=np.linalg.norm(C-np.repeat(H,24,0),axis=1).reshape(-1,24).min(1);z=np.abs(H[:,2]+3000-c8(g,H[:,0]+X0,H[:,1]+Y0))
    print('as built' if twin else 'clean',f'seed {seed}: faces {ar:.0f} m2, {len(H)} held back; half within {np.median(d)*39.37:.1f} in, 9 in 10 within {np.percentile(d,90)*39.37:.1f} in; ground, up and down, 9 in 10 {np.percentile(z,90)*39.37:.0f} in',flush=True)
from concurrent.futures import ProcessPoolExecutor as E
if __name__=='__main__':
    [run(int(sys.argv[1]),k) for k in range(1,6)]
