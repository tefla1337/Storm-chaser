# tr.py: single trees again from every laser return, in boxes round the named spots. Keeps trees on cliff edges, drops lift cables and chairs.
import numpy as np,scipy.ndimage as nd,sys,json
from scipy.interpolate import griddata
from scipy.spatial import cKDTree
R=.5
def trees(P,x0,x1,y0,y1,dbg=False):
    W,H=int((x1-x0)/R),int((y1-y0)/R);P=P[~np.isin(P[:,3],[7,18])];ix=lambda Q:(((Q[:,1]-y0)/R).astype(int).clip(0,H-1),((Q[:,0]-x0)/R).astype(int).clip(0,W-1))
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
if __name__=='__main__':
    B=dict(sup=(5820,6040,1920,2130),fz=(1990,2230,2830,3130),baldy=(2460,2840,2220,2540),dog=(3120,3440,2430,2720),cec=(4230,4500,2450,2700),kong2=(1100,1300,3600,3800),l1=(4800,5030,1450,1680),l2=(5030,5260,1560,1810),l3=(5260,5490,1700,1920),l4=(5490,5820,1810,2070))
    B={k:v for k,v in B.items() if not sys.argv[1:] or k in sys.argv[1:]}
    from concurrent.futures import ProcessPoolExecutor as E
    def go(k):
        D=np.load(k+'.npz');O,z,top=trees(np.concatenate([D['s0'],D['s1']]),*B[k]);np.savez(f'/tmp/tr-{k}.npz',O=O,z=z,top=top,b=B[k]);return k,len(O)
    import builtins;builtins.go=go
    with E(3) as p:
        for r in p.map(go,B):print(r,flush=True)
