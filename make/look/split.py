# USGS LAZ files -> only ground points and cliff candidates, in each map's own metres: sp/<map>-<file>.npz; the LAZ is deleted after
import json,os,glob,time,sys,numpy as np,laspy,scipy.ndimage as nd
from pyproj import Transformer,CRS
P={t['u'].split('/')[-1]:t['m'] for t in json.load(open('/root/w/plan-full.json')) if 'CONMGaps' in t['u']};B=json.load(open('/root/w/sm/make/box.json'));G={}
def gm(m):
    if m not in G:
        z=np.load(f'/root/w/all/{m}-z.npy').astype('f4');c=np.load(f'/root/w/all/{m}-can.npy',mmap_mode='r');gy,gx=np.gradient(nd.gaussian_filter(z,1));G[m]=(z,(np.hypot(gx,gy)>.6)&~nd.binary_dilation(np.asarray(c)>=2.5,iterations=3))
    return G[m]
def one(f):
    n=os.path.basename(f);A={}
    with laspy.open(f) as l:
        crs=l.header.parse_crs();h=CRS(crs.sub_crs_list[0]) if crs and crs.is_compound else crs;T={m:Transformer.from_crs(h,B[m][4],always_xy=True) for m,_ in P[n]};fz=None
        for p in l.chunk_iterator(6_000_000):
            c=np.asarray(p.classification);k=(c==2)|((c==1)&(np.asarray(p.return_number)==np.asarray(p.number_of_returns)));x,y,z,c=np.asarray(p.x)[k],np.asarray(p.y)[k],np.asarray(p.z)[k],c[k]
            for m,_ in P[n]:
                a,b,e,d,_=B[m];g,r=gm(m);H,W=g.shape;X,Y=T[m].transform(x,y);X=X-a;Y=d-Y;q=(X>=0)&(X<W)&(Y>=0)&(Y<H)
                if not q.any():continue
                X,Y,Z,C=X[q],Y[q],z[q],c[q];i,j=X.astype(int),Y.astype(int);zz=g[j,i]
                if fz is None:t=np.median(Z/zz);fz=.3048006096 if 3<t<3.6 else 1.
                Z=Z*fz;q=(C==2)|(r[j,i]&(abs(Z-zz)<6));A.setdefault(m,[]).append(np.c_[X[q],Y[q],Z[q],C[q]].astype('f4'))
    for m,v in A.items():
        v=np.concatenate(v);np.savez(f'/root/w/sp/{m}-{n[:-4]}.npz',a=v,b=[v[:,0].min(),v[:,1].min(),v[:,0].max(),v[:,1].max()]);print(n,m,len(v),'%.1f per m2'%(len(v)/max(1,np.ptp(v[:,0])*np.ptp(v[:,1]))),fz,flush=True)
    open('/root/w/sp/'+n+'.ok','w').close();os.remove(f)
while True:
    F=sorted(glob.glob('/root/w/laz2/*.laz'))
    if not F and 'DONE' in open('/root/w/getlaz.log').read():break
    for f in F:
        try:one(f)
        except Exception as e:print('FAIL',f,repr(e)[:200],flush=True);os.rename(f,f+'.bad')
    time.sleep(3)
print('DONE',flush=True)
