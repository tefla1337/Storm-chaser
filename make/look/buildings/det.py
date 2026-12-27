# find roofs in the laser points: flat-ish patches 2 m or more up, single returns; compare with OSM. det.py <map>
import sys,numpy as np,json
from near import *
from scipy import ndimage as nd
from scipy.interpolate import griddata
from scipy.spatial import cKDTree
import shapely
m=sys.argv[1];thin=m in('copper','abasin');q=np.load(f'pts/{m}.npz');p,c=q['p'],q['c'];ok=~np.isin(c[:,0],[7,18]);p,c=p[ok],c[ok]
if thin and False:pass
g=p[c[:,0]==2];tg=cKDTree(g[:,:2]);s=p[(c[:,2]==1)&(c[:,0]!=2)|(c[:,0]==6)]
dd,ii=tg.query(s[:,:2],k=6,workers=4);w=1/(dd+.3)**2;gz=(g[ii,2]*w).sum(1)/w.sum(1);h=s[:,2]-gz;k=(h>1.8)&(h<40);s,h,dd=s[k],h[k],dd[k]
t=cKDTree(s[:,:2]);r=1.6 if thin else 1.1
K=10;d2,i2=t.query(s[:,:2],k=K,workers=4);P=s[i2]-s[i2].mean(1,keepdims=True)
Cv=np.einsum('nki,nkj->nij',P,P)/K;ev,vec=np.linalg.eigh(Cv.astype('f8'));rough=np.sqrt(np.maximum(ev[:,0],0));nz=abs(vec[:,2,0]);fl=(rough<.09)&(nz>.55)&(d2[:,-1]<(3.4 if thin else 1.8))
s,h=s[fl],h[fl];res=1. if thin else .5;W,H=int(D[m]['w']/res)+2,int(D[m]['h']/res)+2;G=np.zeros((H,W),bool);G[(s[:,1]/res).astype(int),(s[:,0]/res).astype(int)]=1
Z=np.zeros((H,W),'f4');np.maximum.at(Z,((s[:,1]/res).astype(int),(s[:,0]/res).astype(int)),h)
C=nd.binary_closing(G,iterations=2);C=nd.binary_opening(C,iterations=1 if thin else 2);L,n=nd.label(C);O=load(m);U=shapely.STRtree([o[3] for o in O]);R=ln(m,'runs').union(ln(m,'lifts'));out=[]
for a,sl in enumerate(nd.find_objects(L),1):
    M=L[sl]==a;A=M.sum()*res**2
    if A<14:continue
    y,x=np.nonzero(M);x=(x+sl[1].start+.5)*res;y=(y+sl[0].start+.5)*res;cx,cy=x.mean(),y.mean();pt=shapely.points(x,y);ins=0
    b=shapely.box(x.min()-3,y.min()-3,x.max()+3,y.max()+3);near_=U.query(b);best=None
    for j in near_:
        f=shapely.contains(O[j][3].buffer(2),pt).mean()
        if f>ins:ins,best=f,O[j]
    zz=Z[sl][M];zz=zz[zz>0]
    out.append((ins,A,cx,cy,float(np.median(zz)) if len(zz) else 0,best[0] if best else None,Point(cx,cy).distance(R)))
json.dump([list(map(lambda v:v if isinstance(v,str) or v is None else float(v),o)) for o in out],open(f'pts/{m}-roofs.json','w'))
hit={o[5] for o in out if o[0]>.3};print(m,'roofs',len(out),'without outline:');
for o in sorted(out,key=lambda o:-o[1]):
    if o[0]<.3:print('  %5.0f m2 at %d,%d up %.1f run %d'%(o[1],o[2],o[3],o[4],o[6]))
print(' outlines with no roof:',[(o[0],o[1],'%d,%d'%(o[3].centroid.x,o[3].centroid.y),int(o[3].area)) for o in O if o[0] not in hit and o[3].distance(R)<80 and o[3].area>12])
