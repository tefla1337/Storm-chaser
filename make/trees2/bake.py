"""bake.py <kind> <out.npz> [px per cell w] [spp]: views from several heights. Channels, all multiplied by coverage so they shrink correctly:
N,S,K = needles, snow, bark times the open sky (and snow glow from below) they see; A = coverage; F,R,B,L = sunlight reaching it with a low sun in front, right, behind, left"""
import sys,numpy as np,time
import trimesh_free as tf
from models import KINDS
EL=[0,18,36,55,78]
name,out=sys.argv[1],sys.argv[2]; CW=int(sys.argv[3]) if len(sys.argv)>3 else 160; CHS=[384,384,320,256,192] if name not in('krumm','shrub') else [192,192,160,128,96]; k=CW/160; spp=int(sys.argv[4]) if len(sys.argv)>4 else 12
els=[int(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 else range(5)
mk,H=[(b,c) for a,b,c in KINDS if a==name][0]; t0=time.time(); V,T,M,TN=mk(); print(name,len(T),'triangles',round(time.time()-t0,1),'s',flush=True)
sc=tf.Scene(V,T); rng=np.random.default_rng(5); P=V.reshape(-1,3,3); gn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); gn/=np.maximum(np.linalg.norm(gn,axis=1,keepdims=True),1e-12)
# smooth normals for the snow, by averaging triangles that share a corner
vn=np.zeros_like(P); sn=M==1
if sn.any():
    key=np.round(P[sn].reshape(-1,3)*2000).astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); w=np.repeat(gn[sn],3,0); acc=np.zeros((inv.max()+1,3)); np.add.at(acc,inv,w); acc/=np.maximum(np.linalg.norm(acc,axis=1,keepdims=True),1e-9); vn[sn]=acc[inv].reshape(-1,3,3)
# lumpy snow surface that the tree stands in
gx=np.random.default_rng(3).normal(size=(12,4)); 
def ground(x,z):
    g=0
    for a in gx: g=g+a[0]*np.sin(a[1]*1.6*x+a[2]*1.6*z+a[3]*5)
    return .05*g*min(1,H/8)+.02
def cosdirs(n,N):
    u=rng.random((n,2)); r=np.sqrt(u[:,0]); t=6.2832*u[:,1]; h=np.where(np.abs(N[:,1:2])<.9,[[0,1,0]],[[1,0,0]]); a=np.cross(N,h); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(N,a); return a*(r*np.cos(t))[:,None]+b*(r*np.sin(t))[:,None]+N*np.sqrt(1-u[:,:1])
up=V[V[:,1]>0]; res={}
for ei in els:
    e=np.radians(EL[ei]); f=np.array([0,np.sin(e),np.cos(e)]); X=np.array([1.,0,0]); U=np.cross(f,X)
    x=up@X; y=up@U; ch=int(CHS[ei]*k); m=3
    x0,x1=np.percentile(x,[.02,99.98]); y0,y1=y.min(),y.max(); y0=min(y0,-.12*np.cos(e)); sx=(x1-x0)/(CW-2*m); sy=(y1-y0)/(ch-2*m); x0-=m*sx;x1+=m*sx;y0-=m*sy;y1+=m*sy
    acc=np.zeros((ch*CW,8)); 
    for s in range(spp):
        jx,jy=(s%4+rng.random(ch*CW))/4,((s*.618)%1+rng.random(ch*CW)*.25)%1
        gx_,gy_=np.meshgrid(np.arange(CW),np.arange(ch)); px=x0+(gx_.ravel()+jx)/CW*(x1-x0); py=y1-(gy_.ravel()+jy)/ch*(y1-y0); O=px[:,None]*X+py[:,None]*U+f*60
        t,tri=sc.hit(O,-f[None]*np.ones((len(O),1))); h=tri>=0; Q=O-f*t[:,None]; h&=Q[:,1]>ground(Q[:,0],Q[:,2]); i=np.nonzero(h)[0]; tr=tri[i]; q=Q[i]; mt=M[tr]; n=gn[tr].copy()
        w=mt==1
        if w.any():
            a,b,c=P[tr[w],0],P[tr[w],1],P[tr[w],2]; v0,v1,v2=b-a,c-a,q[w]-a; d00=(v0*v0).sum(1);d01=(v0*v1).sum(1);d11=(v1*v1).sum(1);d20=(v2*v0).sum(1);d21=(v2*v1).sum(1); de=np.maximum(d00*d11-d01*d01,1e-18); vv=(d11*d20-d01*d21)/de; ww=(d00*d21-d01*d20)/de; N3=vn[tr[w]]; nn=N3[:,0]*(1-vv-ww)[:,None]+N3[:,1]*vv[:,None]+N3[:,2]*ww[:,None]; n[w]=nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
        n*=np.where((n@f)<0,-1,1)[:,None]; nd=mt==0; n[nd]=n[nd]*.6+f*.3+np.array([0,.35,0]); n/=np.linalg.norm(n,axis=1,keepdims=True); q=q+n*.012
        # sky and ground light
        G=np.zeros(len(i)); K=6
        for _ in range(K):
            d=cosdirs(len(i),n); o=sc.blocked(q,d,60.); G+=np.where(o,.05+.13*w,np.where(d[:,1]>0,.62+.55*d[:,1],.36))
        G/=K
        # low sun from four sides
        sun=np.zeros((len(i),4))
        for j,a0 in enumerate([0,90,180,270]):
            for _ in range(3):
                a=np.radians(a0+(rng.random(len(i))-.5)*80); el=np.radians(8+20*rng.random(len(i))); d=(np.sin(a)*np.cos(el))[:,None]*X+np.sin(el)[:,None]*np.array([0,1,0])+(np.cos(a)*np.cos(el))[:,None]*np.array([0,0,1.]); c=(n*d).sum(1); 
                tl=np.where(nd,.22*np.clip(-c,0,1),0); c=np.clip(c,0,1); c=np.where(w,.85*c+.15*np.clip(c+.4,0,1.2),c); vis=~sc.blocked(q,d,60.); sun[:,j]+=vis*(c+tl)+np.where(vis,0,.10*w)
        sun/=3; tn=TN[tr]
        acc[i,0]+=nd*G*tn; acc[i,1]+=w*G; acc[i,2]+=(mt==2)*G*tn*.5; acc[i,3]+=1
        alb=np.where(w,1.,np.where(nd,.16*tn,.30*tn)); acc[i,4:]+=sun*alb[:,None]
    a=(acc/spp).reshape(ch,CW,8).astype(np.float32); res[f'e{ei}']=a; res[f'b{ei}']=np.array([x0,x1,y0,y1])/H; print(name,EL[ei],round(time.time()-t0,1),'s cover',round(float(a[...,3].mean()),2),flush=True)
np.savez_compressed(out,H=H,**res)
