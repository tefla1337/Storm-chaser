# findtrees.py <map> pts.npz x0 x1 y0 y1 out.npz [sparse] : single trees from every laser return in a box. K = kept (x, y, height), O = all candidates. "sparse" for scans under about 5 pulses per m2 (A-Basin, Copper)
import sys
from common import *
import scipy.ndimage as nd
from scipy.interpolate import griddata
from scipy.spatial import cKDTree
R=.5
def find(P,x0,x1,y0,y1):
    W,H=int((x1-x0)/R),int((y1-y0)/R);P=P[~np.isin(P[:,3],[7,18])&(P[:,0]>=x0)&(P[:,0]<x1)&(P[:,1]>=y0)&(P[:,1]<y1)];ix=lambda Q:(((Q[:,1]-y0)/R).astype(int).clip(0,H-1),((Q[:,0]-x0)/R).astype(int).clip(0,W-1))
    G=P[P[:,3]==2];s=np.full((H,W),np.inf);np.minimum.at(s,ix(G),G[:,2]);j,i=np.nonzero(np.isfinite(s));yy,xx=np.mgrid[:H,:W];z=griddata((j,i),s[j,i],(yy,xx),'linear');m=np.isnan(z);z[m]=griddata((j,i),s[j,i],(yy[m],xx[m]),'nearest')
    h=P[:,2]-nd.map_coordinates(z,[(P[:,1]-y0)/R-.5,(P[:,0]-x0)/R-.5],order=1,mode='nearest');Q=P[(h>1.2)&(h<50)];h=h[(h>1.2)&(h<50)]
    top=np.zeros((H,W));np.maximum.at(top,ix(Q),h);T=nd.gaussian_filter(top,.8)
    # crown tops: highest within a radius that grows with height
    c=[]
    for w in(5,7):
        M=(T==nd.maximum_filter(T,w))&(T>1.2);jj,ii=np.nonzero(M);hh=nd.maximum_filter(top,3)[jj,ii];lo,hi={5:(2,7),7:(7,60)}[w];k=(hh>=lo)&(hh<hi);c+=[(a,b,e) for a,b,e in zip(ii[k],jj[k],hh[k])]
    c=np.array(c);X=np.c_[x0+(c[:,0]+.5)*R,y0+(c[:,1]+.5)*R];ht=c[:,2]
    t=cKDTree(Q[:,:2]);rel=nd.maximum_filter(z,9)-nd.minimum_filter(z,9);O=[]
    for (x,y),e,b,a in zip(X,ht,c[:,0].astype(int),c[:,1].astype(int)):
        n=t.query_ball_point((x,y),max(1.2,min(2.5,e*.14)));n=np.array(n)
        hs=h[n];mr=float((Q[n,5]>1).mean());bins=np.histogram(hs[hs<=e+.3],bins=max(3,int(e/1.5)),range=(1.2,max(e,2.4)))[0];fill=float((bins>0).mean())
        # how flat the points lie: rock faces are thin sheets, crowns are clouds
        r=4;A0,B0=max(0,a-r),max(0,b-r);zz=z[A0:a+r+1,B0:b+r+1];mx=zz.max()-z[a,b];X_,Y_=x,y;E_=e
        if rel[a,b]>4.5 and np.percentile(hs,8)>max(2.2,.6*mx) and mx>2:   # rooted on the lip, its crown hanging over the drop: stand it on the lip
            jj_,ii_=np.nonzero(zz>zz.max()-.25*mx);dd=np.hypot(ii_+B0-b,jj_+A0-a);m_=dd.argmin();X_,Y_=x0+(ii_[m_]+B0+.5)*R,y0+(jj_[m_]+A0+.5)*R;E_=e+z[a,b]-zz[jj_[m_],ii_[m_]]
        if E_==e and rel[a,b]>6:E_=e-mx/2   # on a face the ground under a crown is anyone's guess: halfway between its lowest and highest
        U=Q[n,:3]-Q[n,:3].mean(0);w=np.sqrt(np.linalg.eigvalsh(U.T@U/len(n)).clip(0)) if len(n)>5 else np.array([0,1,1]);O.append((X_,Y_,E_,len(n),mr,fill,w[0],rel[a,b],e-mx))
    return np.array(O),z,top
def dline(m,x,y):   # distance to the nearest lift line: cables and chairs read as trees. The mapped line can be 150 ft off, so check it against the ropes first (cables.py)
    r=np.full(len(x),1e9)
    for n,segs in lines(m,'lifts'):
        for L in segs:
            for a,b in zip(L,L[1:]):
                v=b-a;t=np.clip(((x-a[0])*v[0]+(y-a[1])*v[1])/max(v@v,1e-9),0,1);r=np.minimum(r,np.hypot(x-a[0]-t*v[0],y-a[1]-t*v[1]))
    return r
def keep(O,near,sparse=False):
    x,y,h,n,mr,fill,th,rel,pro=O.T;gentle=rel<4.5
    if sparse:ok=(n>=3)&(h>=1.5)&np.where(gentle,True,((mr>.3)|(fill>=.6))&(th>=.25)&(pro>=1.5))
    else:ok=(fill>=.6)&(n>=8)&(h>=2.5)&np.where(gentle,(mr>.35)|(h>4),(((mr>=.72)&(th>=.42))|((mr>=.8)&(fill>=.95)&(th>=.27)))&(pro>=2.))
    return ok&~((near<4.5)&(h>4.5))
if __name__=='__main__':
    m=sys.argv[1];b=list(map(float,sys.argv[3:7]));D=np.load(sys.argv[2]);P=np.concatenate([D[k] for k in D.files]);O,z,top=find(P,*b);k=keep(O,dline(m,O[:,0],O[:,1]),'sparse' in sys.argv);np.savez(sys.argv[7],O=O,K=O[k][:,:3],b=b)
    T=trees(m);T=T[(T[:,0]>=b[0])&(T[:,0]<b[1])&(T[:,1]>=b[2])&(T[:,1]<b[3])];K=O[k];d=cKDTree(K[:,:2]).query(T[:,:2])[0] if len(T) and len(K) else np.zeros(0);e=cKDTree(T[:,:2]).query(K[:,:2])[0] if len(T) and len(K) else np.zeros(0)
    print(m,'candidates',len(O),'kept',len(K),'on the map now',len(T),'| on the map with nothing found within 3 m',int((d>3).sum()),'| found with nothing on the map within 3 m',int((e>3).sum()),'of them under 8 ft',int(((e>3)&(K[:,2]<2.44)).sum()))
