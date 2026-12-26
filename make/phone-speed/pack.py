# pack.py <maps folder>: <map>-h.bin (heights) and <map>-tr.bin (trees) from <map>-h.png and <map>-trees.bin. Same numbers to the last digit, about half the download. Rerun after either is redrawn
import numpy as np,glob,os,sys,gzip
from PIL import Image
z=lambda d:(lambda s:((s<<1)^(s>>15)).astype(np.int64)&65535)(((d+32768)&65535)-32768)
un=lambda q:(q>>1)^-(q&1)
two=lambda q:(q&255).astype(np.uint8).tobytes()+(q>>8).astype(np.uint8).tobytes()
A=B=0
for f in sorted(glob.glob(sys.argv[1]+'/*-h.png')):
    m=os.path.basename(f)[:-6]
    if '-t' in m:continue
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.int64);v=a[...,0]*256+a[...,1]
    r=v.copy();r[1:,1:]=v[1:,1:]-(v[1:,:-1]+v[:-1,1:]-v[:-1,:-1]);r[0,1:]=np.diff(v[0]);r[1:,0]=np.diff(v[:,0]);q=z(r)
    w=np.cumsum(np.cumsum(un(q),0),1)&65535;assert (w==v).all(),m
    h=two(q);open(f'{sys.argv[1]}/{m}-h.bin','wb').write(h)
    b=open(f'{sys.argv[1]}/{m}-trees.bin','rb').read();t=np.frombuffer(b,'<u2').reshape(-1,3).astype(np.int64)
    s=t[np.lexsort((t[:,1],t[:,0]//80,t[:,1]//2500,t[:,0]//2500))];d=z(np.diff(s[:,:2],axis=0,prepend=0))
    assert (np.cumsum(un(d),0)&65535==s[:,:2]).all()
    n=len(s);k=two(d[:,0])+two(d[:,1])+two(s[:,2]);open(f'{sys.argv[1]}/{m}-tr.bin','wb').write(k)
    g=lambda x:len(gzip.compress(x,6));o=os.path.getsize(f)+g(b);p=g(h)+g(k);A+=o;B+=p;print(f'{m:11s} {n:7d} trees  sent {o/1e6:.2f} -> {p/1e6:.2f} MB')
print(f'all {A/1e6:.2f} -> {B/1e6:.2f} MB')
