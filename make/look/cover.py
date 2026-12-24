# share of USFS-forest-like (dark, green) photo cells that hold no tree, by 500 m block, to find survey gaps
import numpy as np,json,sys,os
B=json.load(open('/root/w/sm/make/box.json'))
for m in sys.argv[1:]:
    a,b,c,d,_=B[m];t=np.fromfile(f'/root/w/out/{m}-trees.bin','u2').reshape(-1,3)/10;W,H=c-a,d-b
    n=np.histogram2d(t[:,1],t[:,0],[np.arange(0,H+500,500),np.arange(0,W+500,500)])[0].astype(int);print(m,len(t));print(n)
