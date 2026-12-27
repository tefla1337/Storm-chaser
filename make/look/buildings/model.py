# Roof shapes from laser points. solve(points xyz, ground height fn, outline or None, thin) -> list of flat faces in map metres
import numpy as np, shapely
from shapely.geometry import Polygon, MultiPolygon, box
from shapely import affinity
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from rasterio.features import shapes, rasterize
def fit(P):
    c=P.mean(0);u,s,v=np.linalg.svd(P-c,full_matrices=False);n=v[2];n=n if n[2]>0 else -n
    return n,float(n@c)
def planes(P,thin):
    K=min(12 if not thin else 8,len(P)-1);t=cKDTree(P[:,:2] if False else P);d,ii=t.query(P,k=K);Q=P[ii]-P[ii].mean(1,keepdims=True);ev,vec=np.linalg.eigh(np.einsum('nki,nkj->nij',Q,Q).astype('f8'));N=vec[:,:,0];N*=np.sign(N[:,2:3]+1e-9);rough=np.sqrt(np.maximum(ev[:,0]/K,0))
    lab=np.full(len(P),-1);tol=.22 if thin else .16;ca=np.cos(np.radians(16 if thin else 13));out=[];R=2.6 if thin else 1.0;nb=t.query_ball_point(P,R,workers=2);mn=10 if thin else 25
    for s in np.argsort(rough):
        if lab[s]>=0 or rough[s]>.12:continue
        n,o=N[s],float(N[s]@P[s]);me=[s];lab[s]=len(out);st=[s];nxt=20
        while st:
            a=st.pop()
            for b in nb[a]:
                if lab[b]<0 and abs(n@P[b]-o)<tol and (N[b]@n>ca or rough[b]>.10):
                    lab[b]=len(out);me.append(b);st.append(b)
            if len(me)>=nxt:n,o=fit(P[me]);nxt=int(len(me)*1.6)
        if len(me)<mn:lab[me]=-2;continue
        n,o=fit(P[me])
        if n[2]<.35:lab[me]=-2;continue
        out.append((n,o))
    # join faces that lie in the same plane
    lab[lab==-2]=-1
    return out,lab
def angle(outline,P,F,lab):
    # main direction: the outline's longest sides, else the tightest box
    if outline is not None:
        W={}
        for G in getattr(outline,'geoms',[outline]):
            c=np.array(G.exterior.coords);e=np.diff(c,axis=0)
            for x,y in e:W.setdefault(round(np.degrees(np.arctan2(y,x))%90/3),[]).append((np.hypot(x,y),np.degrees(np.arctan2(y,x))%90))
        k=max(W,key=lambda k:sum(a for a,_ in W[k]));return float(np.average([b for _,b in W[k]],weights=[a for a,_ in W[k]]))
    best=None
    for a in range(0,90,2):
        r=np.radians(a);u=P[:,0]*np.cos(r)+P[:,1]*np.sin(r);v=-P[:,0]*np.sin(r)+P[:,1]*np.cos(r);A=np.prod([np.subtract(*np.percentile(q,[98.5,1.5])) for q in(u,v)])
        if best is None or A<best[0]:best=(A,a)
    return best[1]
def solve(P,outline,thin,res=.25,tol=.45,minpart=2.5):
    if len(P)<12:return None
    F,lab=planes(P,thin)
    if not F:return None
    a=angle(outline,P[lab>=0],F,lab);o=P[:,:2].mean(0);r=np.radians(a);C,S=np.cos(r),np.sin(r)
    U=np.c_[(P[:,0]-o[0])*C+(P[:,1]-o[1])*S,-(P[:,0]-o[0])*S+(P[:,1]-o[1])*C];lo=U.min(0)-2;w,h=((U.max(0)+2-lo)/res).astype(int)+1
    G=np.zeros((h,w),bool);ij=((U-lo)/res).astype(int);good=lab>=0;G[ij[good,1],ij[good,0]]=1;rad=int(round((1.35 if thin else .75)/res))
    y,x=np.ogrid[-rad:rad+1,-rad:rad+1];D=np.ones((2*rad+1,2*rad+1),bool);pad=np.pad(G,rad+2);M=nd.binary_erosion(nd.binary_dilation(pad,D),D)[rad+2:-rad-2,rad+2:-rad-2];M=nd.binary_fill_holes(M)
    op=np.ones((7,7),bool) if len(yy0:=np.nonzero(M)[0])*res*res<40 else np.ones((9,9),bool);M2=nd.binary_opening(M,op);M=M2 if M2.sum()>.5*M.sum() else M
    if thin and outline is not None:   # few points: trust the outline, moved onto the points
        pass
    yy,xx=np.nonzero(M)
    if len(yy)<20:return None
    c=np.c_[(xx+.5)*res+lo[0],(yy+.5)*res+lo[1]];t=cKDTree(U[good]);d,ii=t.query(c,k=min(7,good.sum()));L=lab[good][ii];wgt=1/(d+.15);best=np.zeros(len(c),int);bw=np.zeros(len(c))
    for f in range(len(F)):
        s=(wgt*(L==f)).sum(1);q=s>bw;best[q]=f;bw[q]=s[q]
    A=np.full((h,w),-1);A[yy,xx]=best
    for _ in range(2):    # calm the edges between faces
        cnt=np.stack([nd.uniform_filter((A==f).astype('f4'),5) for f in range(len(F))]);A=np.where(M,cnt.argmax(0),-1)
    # small scraps join their neighbor
    for f in range(len(F)):
        l,n=nd.label(A==f)
        if n:
            s=nd.sum(np.ones_like(l),l,range(1,n+1))*res*res
            for k,q in enumerate(s,1):
                if q<minpart:
                    m=l==k;ring=nd.binary_dilation(m,iterations=2)&~m&(A>=0)
                    A[m]=np.bincount(A[ring]).argmax() if ring.any() else -1
    polys=[];fs=[]
    for g,v in shapes(A.astype('i2'),mask=A>=0,connectivity=4):
        p=Polygon(g['coordinates'][0],g['coordinates'][1:])
        if p.area*res*res<1.2:continue
        polys.append(p);fs.append(int(v))
    if not polys:return None
    try:q=shapely.coverage_simplify(polys,(1.2 if thin else .8)/res,simplify_boundary=True)
    except Exception:q=polys
    out=[]
    zc=[np.percentile(P[lab==f,2],[1,99]) for f in range(len(F))]
    for p,f in zip(q,fs):
        if p.is_empty or not p.is_valid or p.area*res*res<1:continue
        n,off=F[f];back=lambda c:np.c_[(c[:,0]*res+lo[0])*C-(c[:,1]*res+lo[1])*S+o[0],(c[:,0]*res+lo[0])*S+(c[:,1]*res+lo[1])*C+o[1]]
        rings=[]
        for ri,rg in enumerate([p.exterior,*p.interiors]):
            if ri and Polygon(rg).area*res*res<3:continue
            xy=back(np.array(rg.coords)[:-1]);z=(off-n[0]*xy[:,0]-n[1]*xy[:,1])/n[2];rings.append(np.c_[xy,np.clip(z,zc[f][0]-.5,zc[f][1]+.5)])
        out.append(dict(f=f,n=n.tolist(),rings=rings))
    # one height where two faces share a corner and nearly agree
    V=np.concatenate([r for q in out for r in q['rings']]) if out else np.zeros((0,3))
    if len(V):
        t=cKDTree(V[:,:2]);Z=V[:,2].copy()
        for i,nbh in enumerate(t.query_ball_point(V[:,:2],.05)):
            zz=V[nbh,2];k=abs(zz-V[i,2])<.9;Z[i]=zz[k].mean()
        a0=0
        for q in out:
            for r in q['rings']:r[:,2]=Z[a0:a0+len(r)];a0+=len(r)
    # misfit of the points against the finished roof
    return out
