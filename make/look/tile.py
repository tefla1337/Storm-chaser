# one point tile -> 1 m tree heights on each map it touches; then the tile is deleted
import sys,os,json,numpy as np,laspy
from pyproj import Transformer,CRS
f=sys.argv[1];ms=json.loads(sys.argv[2]);k=os.path.basename(f).rsplit('.',1)[0];B=json.load(open('/root/w/sm/make/box.json'));G={m:np.load(f'/root/w/all/{m}-z.npy',mmap_mode='r') for m,_ in ms}
with laspy.open(f) as l:
    crs=l.header.parse_crs();h2=CRS(crs.sub_crs_list[0]) if crs and crs.is_compound else crs;A={};fac=None;cl={}
    T={m:Transformer.from_crs(h2,B[m][4],always_xy=True) for m,_ in ms}
    for p in l.chunk_iterator(4_000_000):
        c=np.asarray(p.classification);x,y,z=np.asarray(p.x),np.asarray(p.y),np.asarray(p.z)
        for q,w in zip(*np.unique(c,return_counts=True)):cl[int(q)]=cl.get(int(q),0)+int(w)
        for m,i in ms:
            a,b,cc,d,_=B[m];g=G[m];H,W=g.shape;X,Y=T[m].transform(x,y);I=np.floor(X-a).astype(np.int64);J=np.floor(d-Y).astype(np.int64);ok=(I>=0)&(I<W)&(J>=0)&(J<H)
            if not ok.any():continue
            if fac is None:
                e=ok&(c==2)
                if e.sum()<50:e=ok
                r=np.median(z[e]/np.asarray(g[J[e][:200000].min():J[e][:200000].max()+1,I[e][:200000].min():I[e][:200000].max()+1])[J[e][:200000]-J[e][:200000].min(),I[e][:200000]-I[e][:200000].min()] if e.sum()<=200000 else z[e][:200000]/np.array(g[J[e][:200000].min():J[e][:200000].max()+1,I[e][:200000].min():I[e][:200000].max()+1])[J[e][:200000]-J[e][:200000].min(),I[e][:200000]-I[e][:200000].min()]);fac=.3048006096 if 3<r<3.6 else 1.
            v=ok&np.isin(c,[1,3,4,5]);iv,jv,zv=I[v],J[v],z[v]*fac
            if not len(iv):continue
            j0,i0=jv.min(),iv.min();gg=np.asarray(g[j0:jv.max()+1,i0:iv.max()+1]);hh=zv-gg[jv-j0,iv-i0];s=(hh>1.5)&(hh<50)
            if m not in A:A[m]=np.zeros((H,W),'u2')
            np.maximum.at(A[m],(jv[s],iv[s]),np.round(hh[s]*10).astype('u2'))
for m,i in ms:
    if m in A:
        r=np.flatnonzero(A[m].any(1));q=np.flatnonzero(A[m].any(0))
        if len(r):np.savez_compressed(f'/root/w/pc/{m}_{i}_{k}.npz',a=A[m][r[0]:r[-1]+1,q[0]:q[-1]+1],p=[q[0],r[0]])
open('/root/w/pc/'+k+'.ok','w').write(f'{fac} {cl}');os.remove(f)
